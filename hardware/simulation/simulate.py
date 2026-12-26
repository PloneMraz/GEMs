#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Run GEMs-v0 through its tasks and record what the joints were asked.

    pip install "mujoco>=4" numpy scipy
    python3 hardware/simulation/simulate.py                 # every task; writes results.csv, falls.csv
    python3 hardware/simulation/simulate.py walk            # one task, writes nothing
    MUJOCO_GL=egl python3 hardware/simulation/simulate.py --video media/x.webm   # films it; needs ffmpeg and Pillow

The controller is a test driver, not GEMs' controller and not its firmware. It
knows the world only through senses.py: encoders, one inertial unit and the
force under each sole, with their errors, late. Its picture of the body is the
declared one, while the body in the world weighs up to 5% more or less in every
part, gives up to 10% more or less torque than it was asked, and loses some of
it in every joint, half as much or half again as declared. Every 2 ms it finds the joint accelerations and the sole forces that best
meet the task, forces that can only push and stay inside the friction of the
sole, and sends the torques; a module never gives more than its peak, less as
it turns faster, and all together never ask the pack for more than it gives.
Pushed off its feet it takes a step; when it finds itself falling it stops
balancing and braces.

Limbs, modules and what the hands hold touch one another and the floor. A task
in which anything but a sole has touched something is not done, falls apart, and
but for the thighs of a body walking with a box held low before them. A
load is held by the fingers alone (hands.py): one that has moved 20 mm in the
hand is dropped.
"""
import argparse
import concurrent.futures
import csv
import math
import os
import pathlib
import subprocess
import sys
import tempfile
from collections import deque

os.environ.setdefault("OMP_NUM_THREADS", "1")       # tasks run side by side, one core each

import mujoco
import numpy as np
from scipy.optimize import nnls

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import body as pt  # noqa: E402
import hands  # noqa: E402
import senses  # noqa: E402

G = 9.81
CTRL_DT = 0.002
MU = 0.6                    # friction the controller lets itself use; the floor has more
DELAY = 0.004               # s from a reading to the torque it leads to: 1 ms to acquire (firmware/ARCHITECTURE.md),
                            # 2 for the balance loop, 1 for the drive to answer (assumed)
MASS_ERR, PLACE_ERR = 0.05, 0.005   # how far a link's mass and centre (m) may be from the declared (assumed)
# No joint has a torque sensor (spec 05.5): a module gives the torque its current
# stands for, off by as much as this, and its reducer keeps some of it (body.LOSS).
TORQUE_ERR = 0.10           # ENCOS's tables: 2 to 6% of peak off a smooth curve, and 5% between units
LOSS_ERR = 0.5              # how far a joint's own loss may be from the declared (assumed)
MADE_UP, SLOW = 0.5, 0.1    # the share of the loss the controller adds back, and rad/s below which it adds less.
                            # More than a joint really loses sets it trembling at rest, so no more than the least it may lose
TRUNK_W = 0.5               # how firmly the trunk keeps straight, against 1.5 for the arms: low enough to lean when asked
SEED = 1                    # draws the errors; the same seed gives the same run
BUS = pt.asz.BUS_V[1]       # nominal pack voltage; the modules' speeds are the sheets' at 48 V
PACK_A = 3 * 11.6 * pt.CELLS_P    # A, the most the pack gives, for 30 s: 3 C (hardware/electrical 6n)
RAILS_W = 230 / 0.89 + 24 * 9.9 / 0.91      # W, the most the 12 and 24 V rails take before the motors (spec 03.9)
CAP = True                  # the controller holds the whole body's current to what the pack gives


def smooth(s):
    """0 to 1 with zero speed and acceleration at both ends: value, first, second derivative."""
    if s <= 0:
        return 0.0, 0.0, 0.0
    if s >= 1:
        return 1.0, 0.0, 0.0
    return s**3 * (10 - 15 * s + 6 * s * s), 30 * s * s * (1 - s)**2, 60 * s * (1 - s) * (1 - 2 * s)


def log3(R):
    """Rotation vector of a rotation matrix."""
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, R.ravel())
    v = np.zeros(3)
    mujoco.mju_quat2Vel(v, q, 1.0)
    return v


class Body:
    """The model, its reduced coordinates (coupled joints count as one) and its modules."""

    def __init__(self, payload=()):
        spec = mujoco.MjSpec.from_file(str(pt.OUT))
        for hand, kg, at, half in payload:
            spec.body(hand).add_geom(name="load_" + hand, type=mujoco.mjtGeom.mjGEOM_BOX, size=half, pos=at, mass=kg,
                                     contype=2, conaffinity=3, rgba=[0.75, 0.2, 0.15, 1])
        # a geom's mass only counts where the inertial is not given: add it by hand
        self.m = m = spec.compile()
        for hand, kg, at, half in payload:
            b = m.body(hand).id
            m0, c0 = m.body_mass[b], m.body_ipos[b].copy()
            R = np.zeros(9)
            mujoco.mju_quat2Mat(R, m.body_iquat[b])
            R = R.reshape(3, 3)
            I0 = R @ np.diag(m.body_inertia[b]) @ R.T
            c1, M = np.array(at, float), m0 + kg
            c = (m0 * c0 + kg * c1) / M
            sh = lambda d: np.dot(d, d) * np.eye(3) - np.outer(d, d)
            h = np.array(half) * 2
            I1 = kg / 12 * np.diag([h[1]**2 + h[2]**2, h[0]**2 + h[2]**2, h[0]**2 + h[1]**2])
            I = I0 + m0 * sh(c0 - c) + I1 + kg * sh(c1 - c)
            w, V = np.linalg.eigh(I)
            if np.linalg.det(V) < 0:
                V[:, 0] *= -1
            q = np.zeros(4)
            mujoco.mju_mat2Quat(q, V.ravel())
            m.body_mass[b], m.body_ipos[b], m.body_iquat[b], m.body_inertia[b] = M, c, q, w
        d = mujoco.MjData(m)
        if payload:
            mujoco.mj_setConst(m, d)
        self.names = [m.actuator(i).name for i in range(m.nu)]
        self.S = np.zeros((m.nv, 6 + m.nu))
        self.S[:6, :6] = np.eye(6)
        self.qadr, self.dadr = [], []
        for i, n in enumerate(self.names):
            j = m.joint(n)
            self.qadr.append(j.qposadr[0])
            self.dadr.append(j.dofadr[0])
            self.S[j.dofadr[0], 6 + i] = 1
        for e in range(m.neq):
            j1, j2 = m.eq_obj1id[e], m.eq_obj2id[e]
            self.S[m.jnt_dofadr[j1], 6 + self.names.index(m.joint(j2).name)] = 1
        self.gear = m.actuator_gear[:, 0].copy()
        rows = [pt.asz.module(pt.base(n)) for n in self.names]
        self.module = [r[1] for r in rows]
        self.peak = np.array([r[2] for r in rows])
        self.loss = np.array([pt.LOSS[r[1]] for r in rows])
        self.cont = np.array([r[3] for r in rows])
        self.wmax = np.array([r[4] for r in rows]) * BUS / pt.asz.SHEET_V * 2 * math.pi / 60
        tables = [pt.STALL_W[x] for x in self.module]       # W at rest over torque, on one even grid per joint
        self.over = np.array([x[2] for x in tables])
        self.stall = np.array([[np.interp(t, x[0], x[1]) if t <= x[0][-1] else x[1][-1] * (t / x[0][-1])**2 for t in np.linspace(0, p, 65)]
                               for x, p in zip(tables, self.peak)])
        self.mass = float(m.body_subtreemass[1])
        self.lo, self.hi = (np.array([m.joint(n).range[k] for n in self.names]) for k in (0, 1))

    def world(self, seed, hold=None):
        """The same body as the world has it: the hands with their fingers, every
        link's mass and centre a little off, and what the hands are to hold.
        `hold` takes the world's spec and the draw."""
        r, n = np.random.default_rng(1000 + seed), self.m.nbody
        spec = mujoco.MjSpec.from_file(str(pt.OUT))
        for s in "lr":
            h = spec.body(s + "_hand")
            spec.delete(spec.geom(s + "_hand"))
            h.add_geom(name=s + "_hand", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.038, 0.02, hands.MOUNT / 2], pos=[0, 0, -hands.MOUNT / 2],
                       contype=2, conaffinity=3, friction=[pt.SOLE_FRICTION, 0.005, 0.0001], rgba=[0.65, 0.33, 0.1, 1])
            hands.attach(spec, s + "_hand", s, hands.MOUNT)
            h.mass = kg = h.mass - hands.KG          # the mount and what else the wrist carries
            h.ipos, h.fullinertia = [0, 0, -hands.MOUNT / 2], [*(kg / 12 * np.array([0.04**2 + hands.MOUNT**2, 0.076**2 + hands.MOUNT**2, 0.076**2 + 0.04**2])), 0, 0, 0]
            for x in list(spec.excludes):           # the hand's own housing sits where the wrist's neighbour did
                for one, two in ((x.bodyname1, x.bodyname2), (x.bodyname2, x.bodyname1)):
                    if one == s + "_hand":
                        spec.add_exclude(bodyname1="%s_%sh_hand_base_link" % (s, s), bodyname2=two)
        e, at = 1 + r.uniform(-MASS_ERR, MASS_ERR, n), r.uniform(-PLACE_ERR, PLACE_ERR, (n - 1, 3))
        gain = 1 + r.uniform(-TORQUE_ERR, TORQUE_ERR, self.m.nu)
        loss = 1 + r.uniform(-LOSS_ERR, LOSS_ERR, self.m.nu)
        if hold:
            hold(spec, r)
        m = spec.compile()
        for i in range(1, n):
            b = m.body(self.m.body(i).name).id
            m.body_mass[b] *= e[i]
            m.body_inertia[b] *= e[i]
            m.body_ipos[b] += at[i - 1] * (m.body_mass[b] > 0.1)
        mujoco.mj_setConst(m, mujoco.MjData(m))
        # where this body's coordinates are among the world's
        self.wq, self.wv = np.zeros(self.m.nq, int), np.zeros(self.m.nv, int)
        for j in range(self.m.njnt):
            a, b = self.m.joint(j), m.joint(self.m.joint(j).name)
            for mine, its, k in ((self.wq, b.qposadr[0], a.qposadr[0]), (self.wv, b.dofadr[0], a.dofadr[0])):
                w = (7 if mine is self.wq else 6) if a.type[0] == mujoco.mjtJoint.mjJNT_FREE else 1
                mine[k:k + w] = np.arange(its, its + w)
        self.wdadr = self.wv[self.dadr]
        m.dof_frictionloss[self.wdadr] *= loss
        assert [m.actuator(i).name for i in range(self.m.nu)] == self.names
        return m, gain

    def limit(self, tau, w):
        """What the modules can give: peak at rest, falling in a straight line to
        nothing at the top speed; braking keeps the peak. No maker's curve is used."""
        drive = self.peak * np.clip(1 - np.abs(w) / self.wmax, 0, 1)
        cap = np.where(tau * w > 0, drive, self.peak)
        return np.clip(tau, -cap, cap)

    def amps(self, tau, w):
        """What the modules draw from the bus, A, less what braking joints give back.
        `tau` is the torque their current stands for; along its last axis, the joints."""
        x = np.minimum(np.abs(tau) / self.peak, 1.0) * 64
        i = np.minimum(x.astype(int), 63)
        j = np.arange(len(self.peak))
        rest = self.stall[j, i] + (x - i) * (self.stall[j, i + 1] - self.stall[j, i])
        out = tau * w
        return (rest + out + self.over * np.abs(out)).sum(axis=-1) / BUS

    def share(self, tau, w):
        """The torques the pack can feed: the hardest worked joints give way first,
        all to one share of their peak, since a module's loss grows with the square."""
        most = PACK_A - RAILS_W / BUS
        if not CAP or self.amps(tau, w) <= most:
            return tau
        level = np.linspace(1, 0, 101)[:, None] * self.peak
        tries = np.clip(tau, -level, level)
        return tries[np.argmax(self.amps(tries, w) <= most)]


POSE = {"l_shoulder_roll": 0.12, "r_shoulder_roll": -0.12, "l_elbow": -0.35, "r_elbow": -0.35}
FOOT = pt.gu.SEG["foot"]
SOLE = np.array([FOOT["d"], FOOT["w"]])
# The foot stands forward of the ankle (plan D-23), so the controller tells heel
# from toe. What it calls a foot's place is a point level with the ankle and AHEAD
# of it, m, over which it would have the body stand and step: near the sole's
# middle, which lies 41 mm ahead of the ankle.
# Found by trial in this simulation. BEHIND and BEFORE: from there to the sole's
# corners, back right and front left.
AHEAD = 0.035
PLACE = np.array([AHEAD, 0.0, 0.0])
BEHIND = np.array([pt.gu.seg_centre("foot")[0] - FOOT["d"] / 2 - AHEAD, -FOOT["w"] / 2])
BEFORE = BEHIND + SOLE
# When a fall is taken as certain, and the posture it is met in. Found by trial in this simulation.
LOST, LOST_WALKING, LOST_STEPPED, TILTED = 0.05, 0.16, 0.12, 0.5
TIPPED = 0.02               # rad, a sole no longer flat
BRACE_IN, BRACE_HOLD, BRACE_OUT = 0.30, 1.5, 1.0       # s: into the posture, held, let go
BRACE_KP, BRACE_KD = 400.0, 48.0    # Nm/rad and Nm s/rad, the most a joint is held with
STEADY = 0.35               # a joint's damping, over its inertia, times the 6 ms its answer is late: near 1 and above, it trembles
MIRRORED = ("hip_roll", "hip_yaw", "ankle_roll", "shoulder_roll", "shoulder_yaw", "wrist_roll")
BRACE = {                   # rad; what is not named goes to zero
    "front": {"trunk_pitch": 0.49, "hip_pitch": -0.71, "knee": 0.57, "ankle_pitch": 0.27,
              "shoulder_pitch": -2.18, "shoulder_roll": 0.16, "elbow": 0.11, "neck_pitch": -0.66},
    "back": {"trunk_pitch": 0.90, "hip_pitch": -1.20, "knee": 1.50, "ankle_pitch": -0.30, "hip_roll": 0.10,
             "shoulder_pitch": 0.60, "shoulder_roll": 0.30, "elbow": -0.40, "neck_pitch": 0.50},
    "left": {"trunk_pitch": -0.38, "hip_pitch": -1.99, "knee": 1.54, "ankle_pitch": -0.56, "hip_roll": 0.0,
             "shoulder_pitch": -0.49, "shoulder_roll": 0.03, "elbow": -1.66, "neck_pitch": 0.47},
}
BRACE["right"] = BRACE["left"]          # mirrored where it is used


class Run:
    """One run. `m`, `d` are the body's own picture of itself, all that the
    controller and the plans read; `wm`, `wd` are the world, which only the
    sensors, the push, the film and the log read."""

    def __init__(self, seconds, payload=(), thing=None, pose=None, drop=0.045, seed=None, delay=None, brace=True, falls=False):
        self.b = b = Body(payload)
        self.seed = SEED if seed is None else seed
        self.late = round(((DELAY if delay is None else delay) - senses.DT) / senses.DT)
        self.falls, self.can_brace = falls, brace
        self.m, self.T = b.m, seconds
        self.m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT     # its picture feels no floor
        self.d = mujoco.MjData(self.m)
        self.pose = np.zeros(len(b.names))
        for k, v in {**POSE, **(pose or {})}.items():
            self.pose[b.names.index(k)] = v
        self.d.qpos[b.qadr] = self.pose
        self.crouch(drop)
        self.feet = ["l_foot", "r_foot"]
        self.corners = np.array([[AHEAD + x, y, -FOOT["h"]] for x in (BEHIND[0], BEFORE[0]) for y in (BEHIND[1], BEFORE[1])])
        self.Si = np.linalg.pinv(b.S)
        self.stance = {"l_foot": True, "r_foot": True}
        self.log, self.err = [], []
        self.com0 = self.d.subtree_com[1].copy()
        self.foot0 = {n: self.spot(n) for n in self.feet}
        self.ref = dict(com=self.com0.copy(), dcom=np.zeros(3), ddcom=np.zeros(3), pose=self.pose.copy(),
                        dpose=np.zeros(len(b.names)), swing=None, lean=0.0, bow=0.0, side=0.0)
        self.kcom, self.dcom = np.array([16.0, 16.0, 60.0]), np.array([8.0, 8.0, 15.0])
        self.omega = math.sqrt(G / self.com0[2])
        self.zmp_ref = None
        self.fallen = self.bracing = None
        self.catch = None           # the recovery step, once one is taken
        self.wm, self.gain = b.world(self.seed, thing and (lambda spec, r: self.put(spec, r, *thing)))
        self.floor = self.wm.geom("floor").id
        self.sole = np.isin(np.arange(self.wm.ngeom), [self.wm.geom(n).id for n in self.feet])
        self.touched, self.hits, self.touching = {}, {}, set()
        self.wd = mujoco.MjData(self.wm)
        self.wd.qpos[b.wq] = self.d.qpos
        mujoco.mj_forward(self.wm, self.wd)
        self.hands = {s: hands.Hand(self.wm, s) for s in "lr"}
        for h in self.hands.values():
            self.wd.qpos[h.q] = h.s
        self.hand_of = np.array([dict(l_lh_="l", r_rh_="r").get(self.wm.body(i).name[:5], self.wm.body(i).name[0] if self.wm.body(i).name in ("l_hand", "r_hand") else "")
                                 for i in range(self.wm.nbody)])
        self.holding, self.slip = "", 0.0
        self.knocks = []            # N, how hard the thighs strike a box, every millisecond
        if thing:
            self.take(thing, "lr" if thing[0] in ("crate", "bags", "box") else "l")
        self.senses = senses.Senses(self.wm, b.names, self.seed)
        z = self.senses.read(self.wd, self.wd.qpos, self.wd.qvel)
        R = self.wd.site("imu").xmat.reshape(3, 3).copy()
        self.est = senses.Estimator(self.m, b.S, z["q"], self.d.qpos[:3].copy(), self.senses.start_up(R))

    def put(self, spec, r, kind, kg):
        """The thing, its handle where the left hand's grip is, a little off the mass the body takes it to have."""
        at = {s: self.d.body(s + "_hand").xpos + self.d.body(s + "_hand").xmat.reshape(3, 3) @ hands.grip(s) for s in "lr"}
        R = {s: self.d.body(s + "_hand").xmat.reshape(3, 3) for s in "lr"}
        if kind == "bags":          # one in each hand
            for s in "lr":
                hands.thing(spec, "bag", kg / 2 * (1 + r.uniform(-MASS_ERR, MASS_ERR)), at[s], R[s], None, "thing_" + s)
        else:
            hands.thing(spec, kind, kg * (1 + r.uniform(-MASS_ERR, MASS_ERR)), at["l"], R["l"], at["r"])

    def take(self, thing, by):
        """The hands close on it before the run begins, the body held still; the
        thing is kept in place until they have, and is then theirs alone."""
        m, d, b = self.wm, self.wd, self.b
        self.holding, self.kind = by, thing[0]
        names = ["thing_l", "thing_r"] if self.kind == "bags" else ["thing"]
        self.things = [m.body(n).id for n in names]
        for s in by:
            self.hands[s].open(d)
        q0 = d.qpos.copy()
        x0, back = d.xpos[self.things].copy(), np.array([1, -1, -1, -1]) * d.xquat[self.things]
        dof = np.concatenate([m.joint(n).dofadr[0] + np.arange(6) for n in names])
        m.dof_damping[dof] = ([400] * 3 + [4] * 3) * len(names)
        rotor = m.dof_armature[b.wv].copy()
        m.dof_armature[b.wv] = 1e6          # a body too heavy to move, so that its arms bear the thing's weight meanwhile
        turn = np.zeros(3)
        for k in range(round(1000 * (hands.HELD + hands.LEFT))):
            t = k * m.opt.timestep
            for s in by:
                self.hands[s].close(t / 2.0)
                self.hands[s].step(d, m.opt.timestep)
            d.xfrc_applied[:] = 0
            if t < hands.HELD:
                for i, x, b0 in zip(self.things, x0, back):
                    q = np.zeros(4)
                    mujoco.mju_mulQuat(q, d.xquat[i], b0)
                    mujoco.mju_quat2Vel(turn, q, 1.0)
                    d.xfrc_applied[i] = np.append(20000 * (x - d.xpos[i]) + [0, 0, m.body_mass[i] * G], -200 * turn)
            else:
                m.dof_damping[dof] = 0
            mujoco.mj_step(m, d)
            d.qpos[b.wq], d.qvel[b.wv] = q0[b.wq], 0
        m.dof_armature[b.wv] = rotor
        d.time = 0
        mujoco.mj_forward(m, d)
        self.where0 = self.where()

    def where(self):
        """The held handles in the hands that hold them, m."""
        d, out = self.wd, []
        for s in self.holding:
            g = d.geom("handle_" + s if self.kind == "bags" else "handle" if self.holding == "l" else "handle+1" if s == "l" else "handle-1").xpos
            h = d.body(s + "_hand")
            out.append(h.xmat.reshape(3, 3).T @ (g - h.xpos))
        return np.array(out)

    def crouch(self, drop):
        """Bend the knees until the pelvis is `drop` lower, soles flat on the floor,
        and lean the legs until the centre of mass is over the feet's places."""
        L, z0, lean = pt.gu.SEG["thigh"]["h"], self.d.qpos[2], 0.0
        a = math.acos(1 - drop / (2 * L))
        for _ in range(6):
            for s in "lr":
                for j, v in (("hip_pitch", lean - a), ("knee", 2 * a), ("ankle_pitch", -a - lean)):
                    self.d.qpos[self.m.joint(s + "_" + j).qposadr[0]] = v
                    self.pose[self.b.names.index(s + "_" + j)] = v
            self.d.qpos[2] = z0 - 2 * L * (1 - math.cos(a) * math.cos(lean))
            mujoco.mj_forward(self.m, self.d)
            lean += (self.spot("l_foot")[0] - self.d.subtree_com[1][0]) / (2 * L)

    def spot(self, foot):
        """Where a foot is: PLACE on it."""
        x = self.d.body(foot)
        return x.xpos + x.xmat.reshape(3, 3) @ PLACE

    # -- one control step --------------------------------------------------
    def control(self):
        m, d, b, r, S = self.m, self.d, self.b, self.ref, self.b.S
        n = S.shape[1]
        v = self.Si @ d.qvel
        M = np.zeros((m.nv, m.nv))
        mujoco.mj_fullM(m, d, M)
        M = S.T @ M @ S
        h = S.T @ (d.qfrc_bias - d.qfrc_passive)
        A, y = [], []

        def task(J, acc, w):
            A.append(J * np.reshape(w, (-1, 1)) if np.ndim(w) else J * w)
            y.append(np.asarray(acc) * w)

        jp, jr = np.zeros((3, m.nv)), np.zeros((3, m.nv))
        # the centre of mass: sideways through the sole's centre of pressure, upward by a spring
        mujoco.mj_jacSubtreeCom(m, d, jp, 1)
        Jc = jp @ S
        com, vcom = d.subtree_com[1].copy(), Jc @ v
        if self.zmp_ref is None:
            acc = r["ddcom"] + self.kcom * (r["com"] - com) + self.dcom * (r["dcom"] - vcom)
        else:
            xi = com[:2] + vcom[:2] / self.omega
            z = self.zmp_ref + 1.9 * (xi - r["dcm"])
            z = self.clip_support(z)
            acc = np.append(self.omega**2 * (com[:2] - z), r["ddcom"][2] + 60 * (r["com"][2] - com[2]) + 15 * (r["dcom"][2] - vcom[2]))
        if self.catch:
            acc = acc - sum(m.body_mass[i] * self.turning(d.xipos[i], i)[0] for i in range(1, m.nbody)) / b.mass
        task(Jc, acc, np.array([10.0, 10.0, 10.0]))
        # pelvis and chest upright, facing the way the walk faces
        for link, kp, kd, w, lean, side in (("pelvis", 120, 22, 4.0, r["bow"], 0.0), ("torso", 100, 20, 3.0, r["lean"], r["side"])):
            mujoco.mj_jacBody(m, d, jp, jr, m.body(link).id)
            J = jr @ S
            R = d.body(link).xmat.reshape(3, 3)
            c, s = math.cos(lean), math.sin(lean)
            want = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
            if side:                # to its right, as people lean away from a load on the left
                c, s = math.cos(side), math.sin(side)
                want = want @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
            task(J, kp * log3(want @ R.T) - kd * (J @ v), w)
        gens, cols = [], []
        for name in self.feet:
            bid = m.body(name).id
            at = self.spot(name)
            mujoco.mj_jac(m, d, jp, jr, at, bid)
            Jp, Jr = jp @ S, jr @ S
            R = d.body(name).xmat.reshape(3, 3)
            if self.stance[name]:
                corners, tilt = self.corners, log3(R)
                if self.catch and np.linalg.norm(tilt[:2]) > TIPPED:    # up on an edge: it bears there, and comes back down
                    z = (self.corners @ R.T)[:, 2]
                    corners = self.corners[z < z.min() + 0.004]
                    mujoco.mj_jac(m, d, jp, None, d.xpos[bid] + R @ corners.mean(axis=0), bid)
                    Jp = jp @ S
                    task(Jp, -25 * (Jp @ v), 30.0)
                    task(Jr, -40 * np.append(tilt[:2], 0) - 12 * (Jr @ v), 3.0)
                else:
                    task(np.vstack([Jp, Jr]), -25 * np.concatenate([Jp @ v, Jr @ v]), 30.0)
                for c in corners:
                    p = d.xpos[bid] + R @ (c * np.array([0.92, 0.92, 1]))
                    mujoco.mj_jac(m, d, jp, None, p, bid)
                    Jk = jp @ S
                    for g in ((MU, 0, 1), (-MU, 0, 1), (0, MU, 1), (0, -MU, 1)):
                        cols.append(Jk.T @ (np.array(g) / math.sqrt(2)))
            else:
                p, dp, ddp = r["swing"]
                cp, cr = self.turning(at, bid) if self.catch else (0, 0)
                task(Jp, ddp + 400 * (p - at) + 40 * (dp - Jp @ v) - cp, 12.0)
                task(Jr, -400 * log3(R) - 40 * (Jr @ v) - cr, 6.0)
        # posture: everything else near its pose
        q = d.qpos[b.qadr]
        P = np.zeros((n - 6, n))
        P[:, 6:] = np.eye(n - 6)
        wp = np.array([0.15 if "hip" in j or "knee" in j or "ankle" in j else TRUNK_W if "trunk" in j else 1.5 for j in b.names])
        task(P, 80 * (r["pose"] - q) + 18 * (r["dpose"] - v[6:]), wp)
        A = np.vstack(A)
        y = np.concatenate(y)
        B = np.array(cols).T                         # generalised force per unit of each push
        # the floating base has no motor: M_b a - B_b f = -h_b, held by a heavy weight
        W = 1.0
        top = np.hstack([M[:6] * W, -B[:6] * W])
        full = np.vstack([top, np.hstack([A, np.zeros((len(A), B.shape[1]))]),
                          np.hstack([np.zeros((B.shape[1], n)), 2e-3 * np.eye(B.shape[1])])])
        rhs = np.concatenate([-h[:6] * W, y, np.zeros(B.shape[1])])
        Q, Rq = np.linalg.qr(full[:, :n])
        rest = full[:, n:] - Q @ (Q.T @ full[:, n:])
        f_, _ = nnls(rest, rhs - Q @ (Q.T @ rhs), maxiter=400)
        a = np.linalg.solve(Rq, Q.T @ (rhs - full[:, n:] @ f_))
        tau = (M @ a + h - B @ f_)[6:] / b.gear       # at the module's output
        w = v[6:] * b.gear
        tau = tau + MADE_UP * b.loss * np.tanh(w / SLOW)      # what the reducer will keep, given back the way the joint turns
        return b.share(b.limit(tau, w), w)

    def turning(self, point, body):
        """Acceleration a point of the body has by turning alone, no joint speeding
        up: some 10 m/s2 at the foot of a leg swung to catch a fall."""
        jp, jr = np.zeros((3, self.m.nv)), np.zeros((3, self.m.nv))
        mujoco.mj_jacDot(self.m, self.d, jp, jr, point, body)
        return jp @ self.d.qvel, jr @ self.d.qvel

    def clip_support(self, z):
        """Keep a wanted centre of pressure inside the soles that stand."""
        pts = [self.spot(n)[:2] for n in self.feet if self.stance[n]]
        if self.catch:                      # one foot far from the other: along the line between them, not the box round both
            c = pts[0] + np.linspace(0, 1, 21)[:, None] * (pts[-1] - pts[0])
            near = np.clip(z, c + 0.88 * BEHIND, c + 0.88 * BEFORE)
            return near[np.argmin(np.linalg.norm(near - z, axis=1))]
        lo = np.min(pts, axis=0) + 0.88 * BEHIND
        hi = np.max(pts, axis=0) + 0.88 * BEFORE
        return np.clip(z, lo, hi)

    def falling(self):
        """Past saving, as far as the body can tell: which way, or None. While it
        stands, the point it is toppling over is well outside the soles; while it
        walks, far from where the step wants it; or the chest is far from upright."""
        d = self.d
        xi = d.subtree_com[1][:2] + self.vcom()[:2] / self.omega
        off, most = xi - (self.clip_support(xi) if self.zmp_ref is None else self.ref["dcm"]), LOST if self.zmp_ref is None else LOST_WALKING
        if self.catch:                      # the foot in the air is on its way there; once down, it has it or not
            off, most = (xi - self.clip_support(xi)) * self.catch.down, LOST_STEPPED
        tilt = d.body("torso").xmat.reshape(3, 3)[:2, 2]
        self.off = max(getattr(self, "off", 0.0), float(np.linalg.norm(off)))
        if np.linalg.norm(off) > most or np.linalg.norm(tilt) > TILTED:
            return off + tilt
        return None

    def vcom(self):
        J = np.zeros((3, self.m.nv))
        mujoco.mj_jacSubtreeCom(self.m, self.d, J, 1)
        return J @ self.d.qvel

    def firmness(self):
        """How stiffly each joint is held in a fall, by the inertia it turns when all
        others are free: held as the big joints are, the light ones tremble at 50 Hz."""
        b, M = self.b, np.zeros((self.m.nv, self.m.nv))
        mujoco.mj_fullM(self.m, self.d, M)
        inertia = 1 / np.diag(np.linalg.inv(b.S.T @ M @ b.S))[6:]
        rate = STEADY / (DELAY + CTRL_DT)
        most = np.minimum(b.peak * b.gear * 2.5, BRACE_KP)
        return np.minimum(most, inertia * (rate / 1.4)**2), np.minimum(most * BRACE_KD / BRACE_KP, inertia * rate)

    def brace(self, t):
        """Fold toward the floor on the side it falls to, then let go: down is
        only safe if the body lies there with no torque at all (spec 07.3)."""
        t0, way, q0 = self.bracing
        b, d = self.b, self.d
        q, dq = d.qpos[b.qadr], d.qvel[b.dadr]
        x, y = way @ d.body("pelvis").xmat.reshape(3, 3)[:2, :2]
        kind = "front" if x > 2 * abs(y) else "back" if -x > 0.5 * abs(y) else "left" if y > 0 else "right"
        want = np.zeros(len(b.names))
        for j, v in BRACE[kind].items():
            for n in ([j] if j in b.names else ["l_" + j, "r_" + j]):
                want[b.names.index(n)] = -v if n[0] == "r" and n[2:] in MIRRORED else v
        want = np.clip(want, b.lo + 0.03, b.hi - 0.03)
        s = smooth((t - t0) / BRACE_IN)[0]
        hold = 1 - smooth((t - t0 - BRACE_HOLD) / BRACE_OUT)[0]     # to no torque at all
        kp, kd = self.grip
        tau = hold * (kp * (q0 + (want - q0) * s - q) - kd * dq) / b.gear
        return b.share(b.limit(tau, dq * b.gear), dq * b.gear)

    def feel(self, t, v):
        """Note what touches what in the world besides sole and floor, and how fast it struck."""
        m, d = self.wm, self.wd
        now, geoms, knock, push = set(), d.contact.geom, 0.0, np.zeros(6)
        for c in np.flatnonzero(~(self.sole[geoms].any(axis=1) & (geoms == self.floor).any(axis=1))):
            g = geoms[c]
            one, two = m.geom_bodyid[g]
            if self.hand_of[one] and self.hand_of[one] == self.hand_of[two]:
                continue                    # a hand's own fingers
            held = self.holding and [i for i in self.things if i in (one, two)]
            if held and self.hand_of[one + two - held[0]] in tuple(self.holding):
                continue                    # what it holds
            if held and self.kind == "box" and m.body(one + two - held[0]).name in ("l_thigh", "r_thigh"):
                mujoco.mj_contactForce(m, d, c, push)
                knock += push[0]
                continue                    # a box held low, struck by the thighs in step
            one, two = sorted((m.geom(g[0]).name, m.geom(g[1]).name), key=lambda n: n != "floor")
            now.add((one, two))
            self.touched.setdefault((one, two), t)
            if one == "floor" and (one, two) not in self.touching:
                bid = m.geom_bodyid[m.geom(two).id]
                J = np.zeros((3, m.nv))
                mujoco.mj_jac(m, d, J, None, d.contact.pos[c], bid)
                k = m.body(bid).name
                self.hits[k] = max(self.hits.get(k, 0.0), -float(J[2] @ v))
        self.touching = now
        self.knocks.append(knock)

    def go(self, plan, push=None, video=None):
        m, d, b, wm, wd = self.m, self.d, self.b, self.wm, self.wd
        every = round(CTRL_DT / wm.opt.timestep)
        frames = Film(wm, *video) if video else None
        mujoco.mj_forward(m, d)
        cmd = self.control()                # what holds it as the run begins
        sent = deque()
        for k in range(round(self.T / wm.opt.timestep)):
            t = k * wm.opt.timestep
            if k:
                self.est.step(z)
            if k % every == 0:
                if k:
                    self.est.write(d)
                    mujoco.mj_forward(m, d)
                if self.bracing is None:
                    plan(self, t)
                    way = self.falling()
                    if way is not None and self.can_brace is not None:
                        self.bracing = (t, way, d.qpos[b.qadr].copy())
                        self.grip = self.firmness()
                if self.bracing is None:
                    tau = self.control()
                else:
                    tau = self.brace(t) if self.can_brace else np.zeros(len(b.names))
                sent.append((k + self.late, tau))
            while sent and sent[0][0] <= k:
                cmd = sent.popleft()[1]
            w = wd.qvel[b.wdadr] * b.gear
            wd.ctrl[:len(cmd)] = tau = b.limit(cmd * self.gain, w)
            for h in self.hands.values():
                h.step(wd, wm.opt.timestep)
            if k % every == 0:
                self.log.append(np.concatenate([[t], wd.qpos[:3], wd.subtree_com[1], tau, w]))
                self.err.append(self.error())
                if self.holding:
                    self.slip = max(self.slip, float(np.linalg.norm(self.where() - self.where0, axis=1).max()))
                up = wd.body("torso").xmat.reshape(3, 3)[2, 2]
                if self.fallen is None and (up < 0.5 or wd.qpos[2] < 0.35):
                    self.fallen = t
                    if not self.falls:
                        break
            wd.xfrc_applied[:] = 0
            if push and push[0] <= t < push[0] + push[1]:
                wd.xfrc_applied[wm.body("torso").id, :3] = push[2]
            q, v = wd.qpos.copy(), wd.qvel.copy()
            mujoco.mj_step(wm, wd)
            z = self.senses.read(wd, q, v)  # as things stood when the step began: 1 ms old when used
            self.feel(t, v)
            if frames and wd.time * 30 >= frames.n:
                frames.shoot(wd)
        if frames:
            frames.close()
        self.log, self.err = np.array(self.log), np.array(self.err)
        return self

    def error(self):
        """How wrong the estimate is: tilt (rad), speed of the pelvis (m/s), place (m)."""
        d, w = self.d, self.wd
        A, B = (x.body("pelvis").xmat.reshape(3, 3) for x in (d, w))
        return [np.linalg.norm(A[2] - B[2]), np.linalg.norm(d.qvel[:3] - w.qvel[:3]), np.linalg.norm(d.qpos[:3] - w.qpos[:3])]


class Film:
    def __init__(self, m, path, text):
        from PIL import ImageFont
        self.text, self.font = text, ImageFont.load_default(26)
        self.r = mujoco.Renderer(m, 720, 960)
        self.c = mujoco.MjvCamera()
        self.c.distance, self.c.elevation, self.c.azimuth = 3.3, -12, 125
        self.n = 0
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x720", "-r", "30",
                                   "-i", "-", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-deadline", "realtime", "-cpu-used", "6", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    def shoot(self, d):
        self.c.lookat[:] = [d.qpos[0], d.qpos[1], 0.85]
        self.r.update_scene(d, self.c)
        from PIL import Image, ImageDraw
        im = Image.fromarray(self.r.render())
        ImageDraw.Draw(im).text((28, 24), self.text, font=self.font, fill=(30, 34, 40))
        self.p.stdin.write(im.tobytes())
        self.n += 1

    def close(self):
        self.p.stdin.close()
        self.p.wait()


# -- the tasks --------------------------------------------------------------
def stand(**k):
    return Run(6.0).go(lambda r, t: None, **k)


def push(force=(0, 0, 0), **k):
    return Run(6.0).go(Catch(), push=(1.0, 0.1, np.array(force, float)), **k)


def kick(change, **k):
    """A push on the chest for 0.1 s that would change the whole body's velocity by `change`, m/s."""
    r = Run(5.0)
    return r.go(Catch(), push=(1.0, 0.1, np.array(change, float) * r.b.mass / 0.1), **k)


def fall(force=(0, 0, 0), brace=True, **k):
    """A push too strong to stand against, and what becomes of the body. With
    `brace` false the motors go dead where the fall is noticed, to compare. It
    does not step: these are falls by themselves, not of a step that failed.
    Watched to 9 s: a body at rest on its arms may still slip off them."""
    return Run(9.0, brace=brace, falls=True).go(lambda r, t: None, push=(0.5, 0.1, np.array(force, float)), **k)


def move_pose(r, start, targets, t, t0, dt):
    s, ds, _ = smooth((t - t0) / dt)
    for j, q in targets.items():
        i = r.b.names.index(j)
        r.ref["pose"][i] = start[i] + (q - start[i]) * s
        r.ref["dpose"][i] = (q - start[i]) * ds / dt


YAW = math.pi / 2 - 0.02
# The crate: forearms FOLD above level and the hands bent back to level, palms up,
# which brings the load's lever at the elbow from 0.38 m to 0.28. The upper arms
# reach forward so that the forearms clear the chest. Found by trial.
FOLD, FORWARD = math.radians(50), math.radians(26)
HUG = {s + "_" + j: v for s in "lr" for j, v in (("shoulder_pitch", -FORWARD), ("elbow", FORWARD - math.pi / 2 - FOLD), ("shoulder_roll", 0.0))}
HUG.update(l_wrist_yaw=YAW, r_wrist_yaw=-YAW, l_wrist_roll=FOLD, r_wrist_roll=-FOLD)
# A load in one hand: the trunk leans SIDE away from it, which spares trunk roll; the arms make up for it, the bag clear of the thigh
SIDE = 0.15
HANG = {"l_shoulder_pitch": 0.0, "l_shoulder_roll": 0.30 - SIDE, "l_elbow": 0.0, "r_shoulder_roll": -0.12 - SIDE}
# The everyday way with 12 kg (Plone, 2026-12-26): a bag in each hand, the arms hanging, spread enough that no bag meets a leg;
# or a box low before the thighs, the arms LOW forward and the elbows bent by BENT, the hands level under its handles
PAIR = {"l_shoulder_pitch": 0.0, "r_shoulder_pitch": 0.0, "l_shoulder_roll": 0.25, "r_shoulder_roll": -0.25, "l_elbow": 0.0, "r_elbow": 0.0}
LOW, BENT = math.radians(28), math.radians(30)
CARRY = {s + "_" + j: v for s in "lr" for j, v in (("shoulder_pitch", -LOW), ("elbow", -BENT), ("wrist_pitch", LOW + BENT))}
CARRY.update(l_shoulder_roll=0.05, r_shoulder_roll=-0.05)


def held(kg, by):
    """What the body takes itself to carry: the load as a lump at each handle."""
    return [(s + "_hand", kg / len(by), hands.grip(s), [0.05, 0.05, 0.05]) for s in by]


def lift(**k):
    """6 kg in the left hand: raised to arm's length, level, held 2 s, lowered.
    The forearm turns the palm down on the way, so that the handle does not
    stand upright, where friction alone would hold it."""
    r = Run(9.0, payload=held(pt.PAYLOAD_KG, "l"), thing=("dumbbell", pt.PAYLOAD_KG), pose={"l_shoulder_roll": 0.17})     # clear of the thigh
    start, out = r.pose.copy(), {"l_shoulder_pitch": -math.pi / 2, "l_shoulder_roll": 0.0, "l_elbow": 0.0, "l_wrist_yaw": -YAW}
    back = {j: start[r.b.names.index(j)] for j in out}

    def plan(r, t):
        if t < 4.5:
            move_pose(r, start, out, t, 1.0, 2.0)
        else:
            if not hasattr(r, "top"):
                r.top = r.ref["pose"].copy()
            move_pose(r, r.top, back, t, 5.0, 2.0)
    return r.go(plan, **k)


REACH = math.radians(15)     # how much further forward the arms go as the squat leans the chest
LEAN, BOW = 0.30, 0.30      # rad at the bottom of the squat: how far chest and pelvis lean forward, the trunk straight; found by trial


def squat(**k):
    """12 kg held in front, 6 on each hand; down 0.30 m, 3 s there, up. The body
    bows from the hips as people do, or its weight would fall behind the ankles,
    whose travel ends at 30 deg."""
    r = Run(11.0, payload=held(pt.HUG_KG, "lr"), thing=("crate", pt.HUG_KG), pose=HUG)
    r.ref["com"][:2] = r.foot0["l_foot"][0], 0.0
    r.ref["com"][0] += 0.01
    z0 = r.com0[2]

    def plan(r, t):
        s1, v1, a1 = smooth((t - 1.0) / 2.5)
        s2, v2, a2 = smooth((t - 6.5) / 2.5)
        r.ref["com"][2] = z0 - 0.30 * (s1 - s2)
        r.ref["dcom"][2] = -0.30 * (v1 - v2) / 2.5
        r.ref["ddcom"][2] = -0.30 * (a1 - a2) / 2.5**2
        r.ref["lean"], r.ref["bow"] = LEAN * (s1 - s2), BOW * (s1 - s2)
        for s in "lr":              # the elbows give back what the trunk leans: the crate stays level, off the thighs
            for j, by in ("elbow", REACH - LEAN), ("shoulder_pitch", -REACH):       # and the shoulders reach forward, the crate off the chest
                k = r.b.names.index(s + "_" + j)
                r.ref["pose"][k], r.ref["dpose"][k] = r.pose[k] + by * (s1 - s2), by * (v1 - v2) / 2.5
    return r.go(plan, **k)


class Walk:
    """Steps at a set place and time. The centre of mass follows the divergent
    component of motion computed back from the last step; a step lands further
    where that component has run ahead of its plan. The arms swing against the
    legs, which takes the legs' turning moment off hip yaw."""
    SIDE = 0.15             # m, how far a step may land to the side of its plan
    ARMS = 0.9              # shoulder pitch over the leg's lead, rad/m

    def __init__(self, length, period, double, count, lift=0.05, wait=1.0):
        self.L, self.T, self.D, self.N, self.h, self.t0 = length, period, double, count, lift, wait
        self.ready = False

    def setup(self, r):
        y = {n: r.foot0[n][1] for n in r.feet}
        x0 = r.foot0["l_foot"][0]
        # support foot of each step, and where the swing foot lands
        self.sup, self.land = [], []
        pos = {n: np.array([x0, y[n]]) for n in r.feet}
        side = 0
        for i in range(self.N):
            s, w = r.feet[1 - side], r.feet[side]       # the right foot stands first
            step = 0.0 if i == self.N - 1 else self.L
            tgt = np.array([pos[s][0] + step, y[w]])
            self.sup.append((s, pos[s].copy()))
            self.land.append((w, pos[w].copy(), tgt))
            pos[w] = tgt
            side = 1 - side
        self.end = np.mean([pos[n] for n in r.feet], axis=0)
        w0 = r.omega
        e = math.exp(-w0 * self.T)
        self.xi = [None] * (self.N + 1)
        self.xi[self.N] = self.end.copy()
        for i in range(self.N - 1, -1, -1):
            z = self.sup[i][1]
            self.xi[i] = z + (self.xi[i + 1] - z) * e
        self.start = r.com0[:2].copy()
        self.shift = np.zeros(2)
        self.moved = {}
        self.ready = True

    def __call__(self, r, t):
        if not self.ready:
            self.setup(r)
        w0, ref = r.omega, r.ref
        r.zmp_ref = self.start.copy()
        ref["dcm"] = self.start.copy()
        ref["com"][2] = r.com0[2] - r.foot0["l_foot"][2] + np.mean([r.spot(n)[2] for n in r.feet if r.stance[n]])
        tau = t - self.t0
        for n in r.feet:
            r.stance[n] = True
        if tau < 0:
            # lean toward the first support, so that the first step starts where the plan does
            s, ds, _ = smooth((tau + 0.9) / 0.9)
            ref["dcm"] = self.start + (self.xi[0] - self.start) * s
            r.zmp_ref = ref["dcm"] - (self.xi[0] - self.start) * ds / 0.9 / w0
            return
        i = int(tau / self.T)
        if i >= self.N:
            s = math.exp(-3 * (tau - self.N * self.T))
            c = np.mean([r.spot(n)[:2] for n in r.feet], axis=0)
            ref["dcm"] = c
            r.zmp_ref = c
            return
        ph = tau - i * self.T
        for s in "lr".replace(r.holding or "-", ""):
            k = r.b.names.index(s + "_shoulder_pitch")
            lead = r.d.body(s + "_foot").xpos[0] - r.d.body("pelvis").xpos[0]
            ref["pose"][k] = r.pose[k] + self.ARMS * lead
        sup, z = self.sup[i]
        z = r.spot(sup)[:2]
        drift = z - self.sup[i][1]
        ref["dcm"] = z + (self.xi[i] - self.sup[i][1]) * math.exp(w0 * ph)
        r.zmp_ref = z
        sw, a, b = self.land[i]
        if ph < self.D:
            return
        s0 = (ph - self.D) / (self.T - self.D)
        foot = r.spot(sw)
        if i not in self.moved:
            self.moved[i] = foot.copy()
        a = self.moved[i]
        # where the divergent component will be when this step ends
        xi = r.d.subtree_com[1][:2] + r.vcom()[:2] / w0
        err = (xi - ref["dcm"]) * math.exp(w0 * (self.T - ph) * 0.6)
        if s0 < 0.75:
            goal = b + drift + np.clip(err, [-0.12, -self.SIDE], [0.12, self.SIDE])
            out = 1 if sw[0] == "l" else -1
            goal[1] = out * max(out * goal[1], out * z[1] + 0.13)      # soles 95 mm wide do not cross
            self.goal = goal if s0 < 0.02 else self.goal + 0.05 * (goal - self.goal)
        r.stance[sw] = False
        T = self.T - self.D
        s, ds, dds = smooth(s0)
        p, dp, ddp = np.zeros(3), np.zeros(3), np.zeros(3)
        p[:2] = a[:2] + (self.goal - a[:2]) * s
        dp[:2], ddp[:2] = (self.goal - a[:2]) * ds / T, (self.goal - a[:2]) * dds / T**2
        u = math.sin(math.pi * s0)
        p[2] = r.spot(sup)[2] + self.h * u * u - 0.004 * s0
        dp[2] = self.h * math.pi / T * math.sin(2 * math.pi * s0)
        ddp[2] = 2 * self.h * (math.pi / T)**2 * math.cos(2 * math.pi * s0)
        ref["swing"] = (p, dp, ddp)


class Catch:
    """Stand, and step when standing will not do: when the point the body is
    toppling over has left the soles. The foot goes where that point will be
    when it lands, reckoned again every 2 ms on the way. Once the body is over
    that foot, the other is drawn up beside it. `steps` counts the steps taken
    to catch the body, not the drawing up."""
    LEAVES = 0.03           # m outside the soles, when a step begins
    # Of a step: s in the air; m the foot rises; m it lands further out than where
    # the body heads, which drifts that way while the other foot is drawn up; m the
    # body sinks to reach. Backward the foot rises more and the body sinks less:
    # with the knee bent the ankle's travel leaves the toes hanging, and they
    # strike first. Sinking less still, the knee turns faster.
    AHEAD, BACK, ASIDE = (0.33, 0.04, 0.03, 0.04), (0.33, 0.06, 0.03, 0.02), (0.24, 0.04, 0.03, 0.04)
    DRAW = (0.40, 0.04, 0.0, 0.0)
    REACH, WIDE, NARROW = 0.60, 0.62, 0.16      # m from the standing foot: lengthwise; sideways, most and least
    ARMS, ARMS_IN = 0.70, 0.15      # rad, shoulder roll, and s to get there: hands clear of the thighs
    OVER = 0.6              # of the sole's half: the body is over the foot
    LATE, SINK = 0.08, 0.4  # s past its time a foot may still be on its way down, and m/s it then goes down at

    def __init__(self, **k):
        self.__dict__.update(k)
        self.air = self.kind = None
        self.steps, self.t0, self.log = 0, -9.0, []

    @property
    def down(self):
        return self.air is None

    def lift(self, r, t, foot, kind, how):
        self.air, self.on = foot, r.feet[1 - r.feet.index(foot)]
        self.kind, self.t0, (self.T, self.up, self.out, self.drop) = kind, t, how
        self.a = r.spot(foot)
        self.way = np.array([self.a[:2], np.zeros(2), np.zeros(2)])
        self.z1 = r.ref["com"][2]
        if r.catch is None:
            self.z0, self.pose, self.width = self.z1, r.ref["pose"].copy(), abs(r.foot0["l_foot"][1] - r.foot0["r_foot"][1])
            self.first = t
            r.catch = self
        self.steps += kind == "catch"
        r.stance[foot] = False

    def __call__(self, r, t):
        d, w0, ref = r.d, r.omega, r.ref
        xi = d.subtree_com[1][:2] + r.vcom()[:2] / w0
        at = {n: r.spot(n)[:2] for n in r.feet}
        if self.air is None:
            off = xi - r.clip_support(xi)
            if np.linalg.norm(off) > self.LEAVES and t - self.t0 > (0.05 if r.catch else 0):
                side = abs(off[1]) / np.linalg.norm(off)
                lean = "l_foot" if xi[1] > np.mean([at[n][1] for n in r.feet]) else "r_foot"
                far = max(r.feet, key=lambda n: abs(xi[0] - at[n][0]))
                apart = abs(at["l_foot"][0] - at["r_foot"][0]) > 0.05
                self.lift(r, t, far if apart and side < 0.7 else lean, "catch",
                          np.array(self.AHEAD if off[0] > 0 else self.BACK) * (1 - side) + np.array(self.ASIDE) * side)
            elif r.catch is None:
                return
            elif self.kind == "catch":
                c = at[self.last]
                r.zmp_ref = ref["dcm"] = c
                if t - self.t0 > 0.05 and np.all((xi - c > self.OVER * BEHIND) & (xi - c < self.OVER * BEFORE)):
                    self.lift(r, t, next(n for n in r.feet if n != self.last), "draw", self.DRAW)
            else:
                r.zmp_ref = ref["dcm"] = np.mean(list(at.values()), axis=0)
        s = smooth((t - self.first) / self.ARMS_IN)[0]
        for k, g in (("l_shoulder_roll", 1), ("r_shoulder_roll", -1)):
            i = r.b.names.index(k)
            ref["pose"][i] = self.pose[i] + (g * self.ARMS - self.pose[i]) * s
        if self.air is None:
            return
        ph = t - self.t0
        if ph > 0.6 * self.T and r.est.on[r.feet.index(self.air)] or ph > self.T + self.LATE:
            self.log.append((self.kind, self.air[0], t, r.spot(self.air) - self.a, xi - at[self.air]))
            r.stance[self.air] = True
            self.last, self.air, self.t0 = self.air, None, t
            r.zmp_ref = ref["dcm"] = at[self.last]
            return
        left, s0 = max(self.T - ph, 0.0), min(ph / self.T, 1.0)
        foot = r.spot(self.on)
        foot[2] += FOOT["h"] + (r.corners @ d.body(self.on).xmat.reshape(3, 3).T)[:, 2].min()     # of a flat foot on the same floor
        out = 1 if self.air[0] == "l" else -1
        r.zmp_ref = ref["dcm"] = foot[:2]
        z = r.clip_support(xi)
        if self.kind == "draw" and np.linalg.norm(xi - z) > self.LEAVES:    # not over it after all
            self.kind = "catch"
            self.steps += 1
        if left > 0.05:
            if self.kind == "draw":
                g = foot[:2] + [0, out * self.width]
            else:                           # push from the edge of the standing sole till it lands
                g = z + (xi - z) * math.exp(w0 * left) + [0, out * self.out]
            self.goal = np.array([np.clip(g[0], foot[0] - self.REACH, foot[0] + self.REACH),
                                  foot[1] + out * np.clip(out * (g[1] - foot[1]), self.NARROW, self.WIDE)])
        # the smoothest way from where the foot is meant to be now to rest at the goal
        x, v, a = self.way
        left = max(left, CTRL_DT)
        e, dv, da = self.goal - x - v * left - a * left**2 / 2, -v - a * left, -a
        c3 = (10 * e - 4 * dv * left + da * left**2 / 2) / left**3
        c4 = (-15 * e + 7 * dv * left - da * left**2) / left**4
        c5 = (6 * e - 3 * dv * left + da * left**2 / 2) / left**5
        h = min(CTRL_DT, left)
        self.way = np.array([x + v * h + a * h**2 / 2 + c3 * h**3 + c4 * h**4 + c5 * h**5,
                             v + a * h + 3 * c3 * h**2 + 4 * c4 * h**3 + 5 * c5 * h**4,
                             a + 6 * c3 * h + 12 * c4 * h**2 + 20 * c5 * h**3])
        up, k = math.sin(math.pi * s0), math.pi / self.T
        z = foot[2] + (self.a[2] - foot[2]) * (1 - smooth(s0)[0]) + self.up * up * up - 0.004 * s0
        ref["swing"] = (np.append(self.way[0], z),
                        np.append(self.way[1], self.up * k * math.sin(2 * math.pi * s0)),
                        np.append(self.way[2], 2 * self.up * k * k * math.cos(2 * math.pi * s0)))
        if ph > self.T:                     # not there yet: on down till it is felt
            ref["swing"] = (np.append(self.goal, foot[2] - 0.004 - self.SINK * (ph - self.T)), np.array([0, 0, -self.SINK]), np.zeros(3))
        sink = self.z0 - self.drop - self.z1
        s, ds, dds = smooth(s0)
        ref["com"][2], ref["dcom"][2], ref["ddcom"][2] = self.z1 + sink * s, sink * ds / self.T, sink * dds / self.T**2


def walk(length=0.30, period=0.70, double=0.12, count=16, push=None, drop=0.045, load=None, pose=None, side=0.0, **k):
    """`load`: (thing, kg, by which hands); a hand that holds does not swing."""
    more = dict(payload=held(load[1], load[2]), thing=load[:2], pose=pose) if load else {}
    r = Run(1.0 + period * count + 2.0, drop=drop, **more)
    steps = Walk(length, period, double, count)

    def plan(r, t):
        r.ref["side"] = side * smooth(t / 0.8)[0]
        steps(r, t)
    return r.go(plan, push=push, **k)


TASKS = {
    "stand": (stand, "Stand still, 6 s"),
    "lift": (lift, "6 kg in one hand, raised to arm's length, held, lowered"),
    "squat": (squat, "Squat 0.30 m with a 12 kg crate, 3 s, and up"),
    "push_front": (lambda **k: push((200, 0, 0), **k), "Standing, 200 N forward on the chest for 0.1 s"),
    "push_side": (lambda **k: push((0, 250, 0), **k), "Standing, 250 N sideways on the chest for 0.1 s"),
    "catch_front": (lambda **k: kick((0.6, 0, 0), **k), "Standing, a sudden 0.6 m/s forward, caught by a step"),
    "catch_back": (lambda **k: kick((-0.6, 0, 0), **k), "Standing, a sudden 0.6 m/s backward, caught by a step"),
    "catch_side": (lambda **k: kick((0, 0.5, 0), **k), "Standing, a sudden 0.5 m/s sideways, caught by a step"),
    "walk": (walk, "Walk 16 steps of 0.30 m, 0.7 s each, stop"),
    "walk_push": (lambda **k: walk(push=(4.0, 0.1, np.array([0.0, 80.0, 0.0])), **k), "The same walk, 80 N sideways for 0.1 s"),
    "walk_fast": (lambda **k: walk(0.40, 0.50, 0.10, 16, drop=0.07, **k), "Walk 16 steps of 0.40 m, two a second, stop"),
    "walk_bag": (lambda **k: walk(load=("bag", pt.BAG_KG, "l"), pose=HANG, side=SIDE, **k), "The slow walk, a 6 kg bag hanging from the left hand"),
    "walk_crate": (lambda **k: walk(load=("crate", pt.HUG_KG, "lr"), pose=HUG, **k), "The slow walk, a 12 kg crate held by its two handles"),
    "walk_bags": (lambda **k: walk(load=("bags", 2 * pt.BAG_KG, "lr"), pose=PAIR, **k), "The slow walk, a 6 kg bag hanging from each hand"),
    "walk_box": (lambda **k: walk(load=("box", pt.HUG_KG, "lr"), pose=CARRY, **k), "The slow walk, a 12 kg box held low before the thighs"),
    "fall_front": (lambda **k: fall((350, 0, 0), **k), "Pushed over forward, 350 N for 0.1 s"),
    "fall_back": (lambda **k: fall((-400, 0, 0), **k), "Pushed over backward, 400 N for 0.1 s"),
    "fall_side": (lambda **k: fall((0, 450, 0), **k), "Pushed over sideways, 450 N for 0.1 s"),
}
DROPPED = 0.020             # m: a handle that has moved this far in the hand is not held
FALLS = [n for n in TASKS if n.startswith("fall")]
TRUNK = ("pelvis", "waist", "torso")
STILL = 0.5                 # rad/s (or m/s): slower than this in every joint at the end is lying still


def strikes(r):
    """Fastest speed at which head, trunk and hands met the floor, m/s; and whether it lies still."""
    top = lambda *n: max((r.hits.get(x, 0.0) for x in n), default=0.0)
    return top("head"), top(*TRUNK), top(*(n for n in r.hits if n[:5] in ("l_lh_", "r_rh_", "l_han", "r_han"))), float(np.abs(r.wd.qvel).max()) < STILL


def at_rest(r):
    """When the last joint slowed below STILL for good, s."""
    fast = np.flatnonzero(np.abs(r.log[:, 7 + len(r.b.names):]).max(axis=1) >= STILL)
    return r.log[fast[-1], 0] if len(fast) else 0.0


def report(name, r):
    b, L = r.b, r.log
    n = len(b.names)
    t, com, tau, w = L[:, 0], L[:, 4:7], L[:, 7:7 + n], L[:, 7 + n:]
    use = np.abs(tau) / b.peak
    power = np.clip(tau * w, 0, None).sum(axis=1)
    fast = [x for i, x in enumerate(b.names) if np.abs(w[:, i]).max() > b.wmax[i]]
    touched = list(r.touched)
    if name in FALLS:                           # the floor may spin a joint faster than its motor could
        ok = r.bracing is not None and strikes(r)[3]
        out = ["\n%s: %s" % (name, "down and still, no torque" if ok else "FAILED, not down and still")]
        if r.bracing is not None:
            out.append("  known as a fall %.2f s after the push began; %s; no joint faster than %.1f rad/s from %.2f s after it" % (
                r.bracing[0] - 0.5, "down %.2f s later" % (r.fallen - r.bracing[0]) if r.fallen else "never down", STILL, at_rest(r) - r.bracing[0]))
        if fast:
            out.append("  turned faster than their modules: " + ", ".join(fast))
    else:                                       # a joint turned faster than its module can is not a pass, nor is a knock
        steps = r.catch.steps if r.catch else 0
        ok = r.fallen is None and not fast and not touched and r.bracing is None and steps == name.startswith("catch") and r.slip < DROPPED
        out = ["\n%s: %s" % (name, "done" if ok else "FELL at %.2f s" % r.fallen if r.fallen else "GAVE UP at %.2f s" % r.bracing[0] if r.bracing
                             else "FAILED, touched: " + ", ".join("/".join(x) for x in touched) if touched else "FAILED, faster than the module turns: " + ", ".join(fast) if fast
                             else "FAILED, it slipped %.0f mm in the hand" % (1000 * r.slip) if r.slip >= DROPPED
                             else "FAILED, %d steps to catch itself" % steps)]
        for kind, foot, t1, far, _ in r.catch.log if r.catch else ():
            out.append("  %s: %s foot down %.2f s after the push began, %.2f m forward and %.2f m to the left of where it stood" % (
                "caught itself" if kind == "catch" else "drew up the other", dict(l="left", r="right")[foot], t1 - 1.0, far[0], far[1]))
    if r.holding:
        out.append("  what it holds moved at most %.1f mm in the hand" % (1000 * r.slip))
    if r.holding and r.kind == "box":
        out.append("  the thighs struck it with at most %.0f N, and touched it %.0f%% of the time" % (max(r.knocks), 100 * np.mean(np.array(r.knocks) > 1)))
    out.append("  the estimate was off by at most %.2f deg in tilt and %.2f m/s, and by %.0f mm in place at the end" % (
        math.degrees(r.err[:, 0].max()), r.err[:, 1].max(), 1000 * r.err[-1, 2]))
    out.append("  centre of mass moved %.2f m forward, %+.2f m sideways; joint power, peak %.0f W, mean %.0f W" % (
        com[-1, 0] - com[0, 0], com[-1, 1] - com[0, 1], power.max(), power.mean()))
    v = com[len(com) // 3:2 * len(com) // 3, 0]
    if abs(v[-1] - v[0]) > 0.5:
        out.append("  speed over the middle third %.2f m/s" % ((v[-1] - v[0]) / (len(v) * CTRL_DT)))
    rows = []
    for g in dict.fromkeys(pt.base(x) for x in b.names):
        ix = [i for i, x in enumerate(b.names) if pt.base(x) == g]
        pk = np.abs(tau[:, ix]).max()
        rms = np.sqrt((tau[:, ix]**2).mean(axis=0)).max()
        rows.append((name, "yes" if ok else "no", g, b.module[ix[0]], pk, b.peak[ix[0]], rms, b.cont[ix[0]],
                     np.abs(w[:, ix]).max() * 30 / math.pi, b.wmax[ix[0]] * 30 / math.pi, use[:, ix].max()))
    for x in sorted(rows, key=lambda x: -x[-1])[:6]:
        out.append("  %-15s peak %5.0f of %3.0f Nm   rms %5.1f of %3.0f   speed %5.1f of %5.1f rpm" % (x[2], x[4], x[5], x[6], x[7], x[8], x[9]))
    return ok, rows, "\n".join(out)


def one(name, video=None):
    text = TASKS[name][1]
    r = TASKS[name][0](video=(video, text) if video else None)
    ok, rows, out = report(name, r)
    falls = []
    if name in FALLS:                           # and the same push with dead motors
        limp = TASKS[name][0](brace=False)
        for how, x in (("braced", r), ("limp", limp)):
            a = strikes(x)
            falls.append((name, how) + tuple("%.2f" % v for v in a[:3]) + ("yes" if a[3] else "no",))
            out += "\n  %-7s met the floor at: head %.2f, trunk %.2f, hands %.2f m/s" % ((how,) + a[:3])
        ok = ok and strikes(r)[0] < strikes(limp)[0]
    return ok, rows, out, falls


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run GEMs-v0")
    ap.add_argument("task", nargs="?", choices=list(TASKS), help="one task; without it, all of them, and results.csv and falls.csv are written")
    ap.add_argument("--video", help="film to this .webm")
    a = ap.parse_args(argv)
    names = [a.task] if a.task else list(TASKS)
    good, rows, falls = True, [], []
    with tempfile.TemporaryDirectory() as tmp:
        clips = [str(pathlib.Path(tmp) / (n + ".webm")) if a.video else None for n in names]
        with concurrent.futures.ProcessPoolExecutor(min(len(names), max(1, (os.cpu_count() or 2) // 2))) as pool:
            for ok, x, text, y in pool.map(one, names, clips):
                print(text)
                good, rows, falls = good and ok, rows + x, falls + y
        if a.video:
            lst = pathlib.Path(tmp) / "list.txt"
            lst.write_text("".join("file '%s'\n" % c for c in clips))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", a.video], check=True)
    if not a.task:
        with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as fh:
            c = csv.writer(fh, lineterminator="\n")
            c.writerow(["task", "done", "joint", "module", "peak_nm", "module_peak_nm", "rms_nm", "module_continuous_nm", "speed_rpm", "module_rpm_at_40v8"])
            for x in rows:
                c.writerow(x[:4] + tuple("%.1f" % v for v in x[4:10]))
        with open(HERE / "falls.csv", "w", newline="", encoding="utf-8") as fh:
            c = csv.writer(fh, lineterminator="\n")
            c.writerow(["task", "how", "head_m_s", "trunk_m_s", "hands_m_s", "still_at_the_end"])
            c.writerows(falls)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
