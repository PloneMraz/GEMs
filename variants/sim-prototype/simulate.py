#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Run the simulation prototype through its tasks and record what the joints were asked.

    pip install "mujoco>=4" numpy scipy
    python3 variants/sim-prototype/simulate.py                 # every task; writes results.csv
    python3 variants/sim-prototype/simulate.py walk            # one task, writes nothing
    MUJOCO_GL=egl python3 variants/sim-prototype/simulate.py --video media/x.webm   # films it; needs ffmpeg and Pillow

The controller is a test driver, not GEMs' controller and not its firmware. It
reads the simulator's true state (no sensor, no delay, no noise) and knows every
mass, a held load included. Every 2 ms it finds the joint accelerations and the
sole forces that best meet the task, forces that can only push and stay inside
the friction of the sole, and sends the torques; a module never gives more than
its peak, less as it turns faster.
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

os.environ.setdefault("OMP_NUM_THREADS", "1")       # tasks run side by side, one core each

import mujoco
import numpy as np
from scipy.optimize import nnls

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prototype as pt  # noqa: E402

G = 9.81
CTRL_DT = 0.002
MU = 0.6                    # friction the controller lets itself use; the floor has more
BUS = pt.asz.BUS_V[1]       # nominal pack voltage; the modules' speeds are the sheets' at 48 V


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
    """The model, its reduced coordinates (a coupled trunk axis is one) and its modules."""

    def __init__(self, payload=()):
        spec = mujoco.MjSpec.from_file(str(pt.OUT))
        for hand, kg, at, half in payload:
            spec.body(hand).add_geom(name="load_" + hand, type=mujoco.mjtGeom.mjGEOM_BOX, size=half, pos=at, mass=kg,
                                     contype=0, conaffinity=0, rgba=[0.75, 0.2, 0.15, 1])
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
        self.cont = np.array([r[3] for r in rows])
        self.wmax = np.array([r[4] for r in rows]) * BUS / pt.asz.SHEET_V * 2 * math.pi / 60
        self.mass = float(m.body_subtreemass[1])
        self.lo, self.hi = (np.array([m.joint(n).range[k] for n in self.names]) for k in (0, 1))

    def limit(self, tau, w):
        """What the modules can give: peak at rest, falling in a straight line to
        nothing at the top speed; braking keeps the peak. No maker's curve is used."""
        drive = self.peak * np.clip(1 - np.abs(w) / self.wmax, 0, 1)
        cap = np.where(tau * w > 0, drive, self.peak)
        return np.clip(tau, -cap, cap)


POSE = {"l_shoulder_roll": 0.12, "r_shoulder_roll": -0.12, "l_elbow": -0.35, "r_elbow": -0.35}
FOOT = pt.gu.SEG["foot"]


class Run:
    def __init__(self, seconds, payload=(), pose=None, drop=0.045):
        self.b = b = Body(payload)
        self.m, self.T = b.m, seconds
        self.d = mujoco.MjData(self.m)
        self.pose = np.zeros(len(b.names))
        for k, v in {**POSE, **(pose or {})}.items():
            self.pose[b.names.index(k)] = v
        self.d.qpos[b.qadr] = self.pose
        self.crouch(drop)
        self.feet = ["l_foot", "r_foot"]
        self.corners = np.array([[x, y, -FOOT["h"]] for x in (-FOOT["d"] / 2, FOOT["d"] / 2) for y in (-FOOT["w"] / 2, FOOT["w"] / 2)])
        self.Si = np.linalg.pinv(b.S)
        self.stance = {"l_foot": True, "r_foot": True}
        self.log = []
        self.com0 = self.d.subtree_com[1].copy()
        self.foot0 = {n: self.d.body(n).xpos.copy() for n in self.feet}
        self.ref = dict(com=self.com0.copy(), dcom=np.zeros(3), ddcom=np.zeros(3), pose=self.pose.copy(),
                        dpose=np.zeros(len(b.names)), swing=None, lean=0.0)
        self.kcom, self.dcom = np.array([16.0, 16.0, 60.0]), np.array([8.0, 8.0, 15.0])
        self.omega = math.sqrt(G / self.com0[2])
        self.zmp_ref = None
        self.fallen = None

    def crouch(self, drop):
        """Bend the knees until the pelvis is `drop` lower, soles flat on the floor."""
        L = pt.gu.SEG["thigh"]["h"]
        a = math.acos(1 - drop / (2 * L))
        for s in "lr":
            for j, v in (("hip_pitch", -a), ("knee", 2 * a), ("ankle_pitch", -a)):
                self.d.qpos[self.m.joint(s + "_" + j).qposadr[0]] = v
                self.pose[self.b.names.index(s + "_" + j)] = v
        self.d.qpos[2] -= drop
        mujoco.mj_forward(self.m, self.d)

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
            acc = np.append(self.omega**2 * (com[:2] - z), 60 * (r["com"][2] - com[2]) + 15 * (r["dcom"][2] - vcom[2]))
        task(Jc, acc, np.array([10.0, 10.0, 10.0]))
        # pelvis and chest upright, facing the way the walk faces
        for link, kp, kd, w, lean in (("pelvis", 120, 22, 4.0, 0.0), ("torso", 100, 20, 3.0, r["lean"])):
            mujoco.mj_jacBody(m, d, jp, jr, m.body(link).id)
            J = jr @ S
            R = d.body(link).xmat.reshape(3, 3)
            c, s = math.cos(lean), math.sin(lean)
            want = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
            task(J, kp * log3(want @ R.T) - kd * (J @ v), w)
        gens, cols = [], []
        for name in self.feet:
            bid = m.body(name).id
            mujoco.mj_jacBody(m, d, jp, jr, bid)
            Jp, Jr = jp @ S, jr @ S
            R = d.body(name).xmat.reshape(3, 3)
            if self.stance[name]:
                task(np.vstack([Jp, Jr]), -25 * np.concatenate([Jp @ v, Jr @ v]), 30.0)
                for c in self.corners:
                    p = d.xpos[bid] + R @ (c * np.array([0.92, 0.92, 1]))
                    mujoco.mj_jac(m, d, jp, None, p, bid)
                    Jk = jp @ S
                    for g in ((MU, 0, 1), (-MU, 0, 1), (0, MU, 1), (0, -MU, 1)):
                        cols.append(Jk.T @ (np.array(g) / math.sqrt(2)))
            else:
                p, dp, ddp = r["swing"]
                task(Jp, ddp + 400 * (p - d.body(name).xpos) + 40 * (dp - Jp @ v), 12.0)
                task(Jr, -400 * log3(R) - 40 * (Jr @ v), 6.0)
        # posture: everything else near its pose
        q = d.qpos[b.qadr]
        P = np.zeros((n - 6, n))
        P[:, 6:] = np.eye(n - 6)
        wp = np.array([0.15 if "hip" in j or "knee" in j or "ankle" in j else 1.5 for j in b.names])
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
        tau = b.limit(tau, w)
        d.ctrl[:] = tau
        return tau, w

    def clip_support(self, z):
        """Keep a wanted centre of pressure inside the soles that stand."""
        pts = [self.d.body(n).xpos[:2] for n in self.feet if self.stance[n]]
        lo = np.min(pts, axis=0) - np.array([FOOT["d"] / 2, FOOT["w"] / 2]) * 0.88
        hi = np.max(pts, axis=0) + np.array([FOOT["d"] / 2, FOOT["w"] / 2]) * 0.88
        return np.clip(z, lo, hi)

    def go(self, plan, push=None, video=None):
        m, d = self.m, self.d
        every = round(CTRL_DT / m.opt.timestep)
        frames = Film(m, *video) if video else None
        steps = round(self.T / m.opt.timestep)
        for k in range(steps):
            t = d.time
            if k % every == 0:
                plan(self, t)
                mujoco.mj_forward(m, d)
                tau, w = self.control()
                self.log.append(np.concatenate([[t], d.qpos[:3], d.subtree_com[1], tau, w]))
                up = d.body("torso").xmat.reshape(3, 3)[2, 2]
                if up < 0.5 or d.qpos[2] < 0.35:
                    self.fallen = t
                    break
            d.xfrc_applied[:] = 0
            if push and push[0] <= t < push[0] + push[1]:
                d.xfrc_applied[m.body("torso").id, :3] = push[2]
            mujoco.mj_step(m, d)
            if frames and d.time * 30 >= frames.n:
                frames.shoot(d)
        if frames:
            frames.close()
        self.log = np.array(self.log)
        return self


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
    return Run(6.0).go(lambda r, t: None, push=(1.0, 0.1, np.array(force, float)), **k)


def move_pose(r, start, targets, t, t0, dt):
    s, ds, _ = smooth((t - t0) / dt)
    for j, q in targets.items():
        i = r.b.names.index(j)
        r.ref["pose"][i] = start[i] + (q - start[i]) * s
        r.ref["dpose"][i] = (q - start[i]) * ds / dt


def lift(**k):
    """5 kg in the left hand: raised to arm's length, level, held 2 s, lowered."""
    r = Run(9.0, payload=[("l_hand", pt.PAYLOAD_KG, [0, 0, -pt.asz.WRIST_TO_GRIP], [0.05, 0.05, 0.05])])
    start, out = r.pose.copy(), {"l_shoulder_pitch": -math.pi / 2, "l_shoulder_roll": 0.0, "l_elbow": 0.0}
    back = {j: start[r.b.names.index(j)] for j in out}

    def plan(r, t):
        if t < 4.5:
            move_pose(r, start, out, t, 1.0, 2.0)
        else:
            if not hasattr(r, "top"):
                r.top = r.ref["pose"].copy()
            move_pose(r, r.top, back, t, 5.0, 2.0)
    return r.go(plan, **k)


def squat(**k):
    """10 kg held to the chest, 5 in each hand; down 0.30 m, 3 s there, up."""
    hug = {"l_shoulder_pitch": -0.55, "r_shoulder_pitch": -0.55, "l_elbow": -1.75, "r_elbow": -1.75}
    kg = pt.HUG_KG / 2
    r = Run(11.0, payload=[(h, kg, [0, 0, -pt.asz.WRIST_TO_GRIP], [0.05, 0.05, 0.05]) for h in ("l_hand", "r_hand")], pose=hug)
    r.ref["com"][:2] = r.foot0["l_foot"][0], 0.0
    r.ref["com"][0] += 0.01
    z0 = r.com0[2]

    def plan(r, t):
        s1, v1, a1 = smooth((t - 1.0) / 2.5)
        s2, v2, a2 = smooth((t - 6.5) / 2.5)
        r.ref["com"][2] = z0 - 0.30 * (s1 - s2)
        r.ref["dcom"][2] = -0.30 * (v1 - v2) / 2.5
        r.ref["ddcom"][2] = -0.30 * (a1 - a2) / 2.5**2
        r.ref["lean"] = 0.30 * (s1 - s2)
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
        self.z = r.foot0["l_foot"][2]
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
        ref["com"][2] = r.com0[2]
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
            c = np.mean([r.d.body(n).xpos[:2] for n in r.feet], axis=0)
            ref["dcm"] = c
            r.zmp_ref = c
            return
        ph = tau - i * self.T
        for s in "lr":
            k = r.b.names.index(s + "_shoulder_pitch")
            lead = r.d.body(s + "_foot").xpos[0] - r.d.body("pelvis").xpos[0]
            ref["pose"][k] = r.pose[k] + self.ARMS * lead
        sup, z = self.sup[i]
        z = r.d.body(sup).xpos[:2].copy()
        drift = z - self.sup[i][1]
        ref["dcm"] = z + (self.xi[i] - self.sup[i][1]) * math.exp(w0 * ph)
        r.zmp_ref = z
        sw, a, b = self.land[i]
        if ph < self.D:
            return
        s0 = (ph - self.D) / (self.T - self.D)
        foot = r.d.body(sw).xpos
        if i not in self.moved:
            self.moved[i] = foot.copy()
        a = self.moved[i]
        # where the divergent component will be when this step ends
        com = r.d.subtree_com[1]
        J = np.zeros((3, r.m.nv))
        mujoco.mj_jacSubtreeCom(r.m, r.d, J, 1)
        xi = com[:2] + (J @ r.d.qvel)[:2] / w0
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
        p[2] = self.z + self.h * u * u - 0.004 * s0
        dp[2] = self.h * math.pi / T * math.sin(2 * math.pi * s0)
        ddp[2] = 2 * self.h * (math.pi / T)**2 * math.cos(2 * math.pi * s0)
        ref["swing"] = (p, dp, ddp)


def walk(length=0.30, period=0.70, double=0.12, count=16, push=None, drop=0.045, **k):
    r = Run(1.0 + period * count + 2.0, drop=drop)
    return r.go(Walk(length, period, double, count), push=push, **k)


TASKS = {
    "stand": (stand, "Stand still, 6 s"),
    "lift": (lift, "5 kg in one hand, raised to arm's length, held, lowered"),
    "squat": (squat, "Squat 0.30 m with 10 kg at the chest, 3 s, and up"),
    "push_front": (lambda **k: push((200, 0, 0), **k), "Standing, 200 N forward on the chest for 0.1 s"),
    "push_side": (lambda **k: push((0, 250, 0), **k), "Standing, 250 N sideways on the chest for 0.1 s"),
    "walk": (walk, "Walk 16 steps of 0.30 m, 0.7 s each, stop"),
    "walk_push": (lambda **k: walk(push=(4.0, 0.1, np.array([0.0, 80.0, 0.0])), **k), "The same walk, 80 N sideways for 0.1 s"),
    "walk_fast": (lambda **k: walk(0.40, 0.50, 0.10, 16, drop=0.07, **k), "Walk 16 steps of 0.40 m, two a second, stop"),
}


def report(name, r):
    b, L = r.b, r.log
    n = len(b.names)
    t, com, tau, w = L[:, 0], L[:, 4:7], L[:, 7:7 + n], L[:, 7 + n:]
    use = np.abs(tau) / b.peak
    power = np.clip(tau * w, 0, None).sum(axis=1)
    fast = [x for i, x in enumerate(b.names) if np.abs(w[:, i]).max() > b.wmax[i]]
    ok = r.fallen is None and not fast          # a joint turned faster than its module can is not a pass
    out = ["\n%s: %s" % (name, "done" if ok else "FELL at %.2f s" % r.fallen if r.fallen else "FAILED, faster than the module turns: " + ", ".join(fast))]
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
    return report(name, r)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the simulation prototype")
    ap.add_argument("task", nargs="?", choices=list(TASKS), help="one task; without it, all of them, and results.csv is written")
    ap.add_argument("--video", help="film to this .webm")
    a = ap.parse_args(argv)
    names = [a.task] if a.task else list(TASKS)
    good, rows = True, []
    with tempfile.TemporaryDirectory() as tmp:
        clips = [str(pathlib.Path(tmp) / (n + ".webm")) if a.video else None for n in names]
        with concurrent.futures.ProcessPoolExecutor(min(len(names), max(1, (os.cpu_count() or 2) // 2))) as pool:
            for ok, x, text in pool.map(one, names, clips):
                print(text)
                good, rows = good and ok, rows + x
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
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
