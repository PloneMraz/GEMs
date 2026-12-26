# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs-v0's hands in the simulated world: two Linker Hand O6 (spec 02.6, plan
D-6), on their maker's model in hand/, each finger driven by a motor through a
worm gear that holds with no torque.

    python3 hardware/simulation/hands.py            # one hand by itself: what it holds
    python3 hardware/simulation/hands.py --shapes   # write ../sim-model/hand-shapes.json: the hand open, as a fist, round a handle
    python3 hardware/simulation/hands.py --check    # the same angles again, and the hands of gems-frame.urdf where this file has them

The motor is the maker's "geared-shaft-v2" (docs/asset-reference.md of
linker-bot/linker-sim-assets), with two changes. How hard it closes comes from
the hand's manual: 70 N for the five fingers together. And the motor's own drag
sets how fast a finger runs, not how hard it presses once it stands still.
"""
import json
import math
import pathlib
import sys

import mujoco
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SIDE = {"l": "left", "r": "right"}
FRICTION = 0.5                  # of the hand on what it holds; assumed, the maker's model has 4
SHARE = 0.12                    # of the fingertips' torque that a grip gets. The manual gives 25 N at a fingertip and 70 for the five
#   fingers together; with the first, this model presses a bar with 312 to 492. With this share it is 63 N round the 32 mm of
#   every handle here (more round thicker bars: `python3 hands.py`)
# In the order of the model's actuators: thumb yaw, thumb pitch, the four fingers.
TIPS = np.array([3.0, 3.5, 2.7, 2.7, 2.7, 2.7])     # Nm. A tip's force times what it moves by when the motor turns:
#   a finger 25 N x (74 mm + 0.89 x 38), the thumb 20 N x (91 + 1.86 x 46); thumb yaw is the maker's
FREE = np.array([3.0, 5, 5, 5, 5, 5])                 # Nm, the maker's budget: how fast an unloaded finger runs is still by it
STIFF = 600.0                   # Nm/rad of shaft error             } hand/motor.yaml
OUT_DAMP = np.array([20.0, 40, 40, 40, 40, 40])     # Nm s/rad      }
VISCOUS = np.array([20.0, 20, 4.2, 4.2, 4.2, 4.2])  # Nm s/rad      }
SPEED = 1.0                     # rad/s of the shaft                }
INERTIA = np.array([0.09, 0.15, 0.15, 0.15, 0.15, 0.15])          # }
# Open to take a handle: the thumb already across, or it would strike what the handle is on and push it away
OPEN, FIST = np.array([1.25, 0, 0, 0, 0, 0]), np.array([1.25, 0.58, 1.6, 1.6, 1.6, 1.6])
REST = np.array([0.0, 0.1, 0.35, 0.35, 0.35, 0.35])


def attach(spec, body, side, at):
    """Hang the hand from `body` of `spec`, its face `at` m below, fingers down, palm inward.
    Its parts touch the floor, the body and what it holds, but not one another."""
    o6 = mujoco.MjSpec.from_file(str(HERE / "hand" / ("o6_%s.xml" % SIDE[side])))
    for g in o6.geoms:
        g.contype, g.conaffinity, g.friction, g.rgba = 4, 3, [FRICTION, 0.005, 0.0001], [0.30, 0.32, 0.35, 1]
        g.group, g.name = 1, g.parent.name
    for k in ("timestep", "integrator", "cone", "impratio", "iterations"):
        setattr(o6.option, k, getattr(spec.option, k))      # the world's own solver settings, not the hand's
    o6.njmax = o6.nconmax = -1
    for b in o6.bodies:
        b.gravcomp = 0          # their weight is the arm's to carry
    s = 1 if side == "l" else -1
    # the hand's z, toward the fingertips, is down; its x, out of the palm, is toward the body
    R = np.array([[0, -s, 0], [-s, 0, 0], [0, 0, -1.0]])
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, R.ravel())
    f = (spec.body(body) if body else spec.worldbody).add_frame(pos=[0, 0, -at], quat=q)
    f.attach_body(o6.worldbody.first_body(), side + "_", "")


class Hand:
    """One hand's six motors. `want` is where the shafts are sent; they stop where
    their budget is spent, and nothing the fingers feel turns them back."""

    def __init__(self, m, side):
        self.act = np.array([i for i in range(m.nu) if m.actuator(i).name.startswith("%s_%sh_" % (side, side))])
        j = m.actuator_trnid[self.act, 0]
        self.q, self.v, self.lo, self.hi = m.jnt_qposadr[j], m.jnt_dofadr[j], *m.jnt_range[j].T
        self.kp, self.kv = m.actuator_gainprm[self.act, 0], -m.actuator_biasprm[self.act, 2]
        self.cap = m.jnt_actfrcrange[j, 1]
        self.loss = m.dof_damping[self.v] + self.kv - OUT_DAMP
        for e in range(m.neq):          # the joint a finger's joint pulls along
            k = np.flatnonzero(m.eq_obj2id[e] == j)
            if len(k) and m.eq_type[e] == mujoco.mjtEq.mjEQ_JOINT:
                self.loss[k[0]] += m.dof_damping[m.jnt_dofadr[m.eq_obj1id[e]]] * m.eq_data[e, 1]**2
        self.budget = TIPS * SHARE
        self.want, self.s, self.w = REST.copy(), REST.copy(), np.zeros(6)

    def step(self, d, dt):
        q, dq, kp = d.qpos[self.q], d.qvel[self.v], self.kp
        e = np.clip(self.want, self.lo, self.hi) - self.s
        way = np.sign(e)
        run = np.minimum(STIFF * np.abs(e), FREE)
        T = np.minimum(run, self.budget + (VISCOUS + self.loss) * np.abs(self.w))    # its own drag comes on top of what it presses with
        spring = way * kp * (self.s - q)
        credit = np.minimum(way * dq, np.maximum(way * self.w, 0))
        loaded = (T - spring + (OUT_DAMP + kp * dt) * credit) / (VISCOUS + OUT_DAMP + kp * dt)
        free = np.minimum(SPEED, run / (VISCOUS + self.loss))
        spin = np.maximum(way * self.w, 0) + dt * np.maximum(run - np.maximum(spring, 0), 0) / INERTIA
        speed = np.minimum.reduce([loaded, free, spin, np.abs(e) / dt])
        speed = np.where((spring >= T) | (speed < 0), 0, speed)
        self.w = way * speed
        self.s = self.s + self.w * dt
        to = self.s + OUT_DAMP / kp * self.w
        f = kp * (to - q) - self.kv * dq
        d.ctrl[self.act] = np.where(np.abs(f) > self.cap - 1, q + (self.kv * dq + np.clip(f, 1 - self.cap, self.cap - 1)) / kp, to)

    def close(self, s):
        """Fingers first, then the thumb: s from 0 to 1."""
        k = np.clip(np.array([1, (s - 0.6) / 0.4, *[s / 0.8] * 4]), 0, 1)
        self.want = OPEN + k * (FIST - OPEN)

    def open(self, d):
        self.s = self.want = OPEN.copy()
        d.qpos[self.q] = OPEN


# -- what the hands hold -----------------------------------------------------
BAR = 0.016                     # m, radius of every handle here
FACE = 0.0145                   # m, the palm's face from the hand's axis
MOUNT = 0.034                   # m, the hand's face below the wrist's roll axis
KG = 0.370                      # of one hand, without what its touch sensors add (spec 02.6)


def grip(side):
    """Where a handle's centre lies in the hand's link, m."""
    return np.array([0, (-1 if side == "l" else 1) * (FACE + BAR), -(MOUNT + 0.078)])


def thing(spec, kind, kg, at, R, other, name="thing"):
    """Something with a handle, free in the world: its handle's centre at `at`,
    `R` the axes of the hand that holds it. A bag and a crate start plumb. A crate
    has a level handle sticking out at each side, the second at `other`, and is
    borne from below. A box hangs between the two hands, its handles running
    forward at its sides. The mass is all in the body of the thing."""
    R = np.array(R)
    if kind == "box":
        R, at, w = np.eye(3), (np.asarray(at) + other) / 2, abs(at[1] - other[1]) / 2
    elif kind != "dumbbell":
        R[:, 1] = np.cross([0, 0, 1], R[:, 0])
        R[:, 1] /= np.linalg.norm(R[:, 1])
        R[:, 2] = np.cross(R[:, 0], R[:, 1])
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, R.ravel())
    b = spec.worldbody.add_body(name=name, pos=at, quat=q)
    b.add_freejoint(name=name)
    mark = name[len("thing"):]
    box, rod = mujoco.mjtGeom.mjGEOM_BOX, mujoco.mjtGeom.mjGEOM_CYLINDER
    along = [math.sqrt(0.5), 0, math.sqrt(0.5), 0]

    def add(name, kind, size, pos, mass=0.0, quat=(1, 0, 0, 0)):
        b.add_geom(name=name + mark, type=kind, size=size, pos=pos, quat=quat, mass=mass, friction=[FRICTION, 0.005, 0.0001], condim=4,
                   contype=2, conaffinity=3, rgba=[0.75, 0.2, 0.15, 1])
    if kind == "dumbbell":              # steel: two discs of 90 mm, far enough out that the hand holds the handle and not they the hand
        add("handle", rod, [BAR, 0.085, 0], [0, 0, 0], 0.0, along)
        for k in (-1, 1):
            add("disc%+d" % k, rod, [0.045, kg / 2 / (7850 * math.pi * 0.045**2) / 2, 0], [k * 0.11, 0, 0], kg / 2, along)
    elif kind == "bag":
        add("handle", rod, [BAR, 0.065, 0], [0, 0, 0], 0.0, along)
        for k in (-1, 1):
            add("strap%+d" % k, box, [0.005, 0.01, 0.055], [k * 0.07, 0, -0.055])
        add("bag", box, [0.17, 0.045, 0.13], [0, 0, -0.24], kg)
    elif kind == "box":                 # 24 cm deep and 20 high, its handles 50 mm above its middle
        for k in (1, -1):
            add("handle%+d" % k, rod, [BAR, 0.065, 0], [0, k * w, 0], 0.0, along)
            for e in (1, -1):
                add("post%+d%+d" % (k, e), box, [0.005, 0.028, 0.012], [e * 0.07, k * (w - 0.028), 0])
        add("box", box, [0.12, w - 0.056, 0.10], [0, 0, -0.05], kg)
    else:                               # crate, its handles 50 mm above its middle
        x = float((np.asarray(other) - at) @ R[:, 0])
        for k, c in ((1, 0.0), (-1, x)):
            add("handle%+d" % k, rod, [BAR, 0.065, 0], [c, 0, 0], 0.0, along)
        add("crate", box, [abs(x) / 2 - 0.065, 0.12, 0.10], [x / 2, 0, -0.05], kg)


# -- the hand by itself ------------------------------------------------------
HELD, LEFT = 4.0, 1.0           # s: a thing is kept in place till the hand has closed; then left to it before anything is asked
SETTLED = 6.0                   # s, before the pull begins


def bench(radius, way, most=600.0, mu=FRICTION, share=SHARE):
    """A hand held still closes on a round bar, which is then pulled harder and
    harder: along itself ("slip") or toward the fingertips ("hook"). The load, N,
    at which the bar has moved 10 mm, or `most`; how hard the fingers and the thumb
    press on it, N, the palm's answer not counted; and how far it had moved by
    itself once it was let go, mm."""
    spec = mujoco.MjSpec()
    spec.option.timestep, spec.option.integrator = 0.001, mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    spec.option.cone, spec.option.impratio, spec.option.gravity = mujoco.mjtCone.mjCONE_ELLIPTIC, 10, [0, 0, 0]
    attach(spec, None, "l", 0.0)
    for g in spec.geoms:
        g.friction = [mu, 0.005, 0.0001]
    at = np.array([0, -(0.0145 + radius), -0.078])
    b = spec.worldbody.add_body(name="bar", pos=at)
    b.add_freejoint()
    b.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[radius, 0.10, 0], quat=[math.sqrt(0.5), 0, math.sqrt(0.5), 0], mass=0.3,
               friction=[mu, 0.005, 0.0001], condim=4, contype=1, conaffinity=2)
    m = spec.compile()
    d, hand, bar = mujoco.MjData(m), Hand(m, "l"), m.body("bar").id
    palm = m.body("l_lh_hand_base_link").id
    hand.open(d)
    hand.budget = TIPS * share
    x0, f, pull = None, np.zeros(6), np.array([1.0, 0, 0] if way == "slip" else [0, 0, -1.0])
    free = m.dof_damping[-6:].copy()
    m.dof_damping[-6:] = [40, 40, 40, 0.1, 0.1, 0.1]
    for k in range(14000):
        t = k * 0.001
        if k == round(HELD * 1000):
            m.dof_damping[-6:] = free
        hand.close(t / 2.0)
        hand.step(d, 0.001)
        d.xfrc_applied[bar] = 0
        if t < HELD:
            turn = np.zeros(3)
            mujoco.mju_quat2Vel(turn, d.xquat[bar], 1.0)
            d.xfrc_applied[bar, :3] = 2000 * (at - d.xpos[bar])
            d.xfrc_applied[bar, 3:] = -5 * turn
            x1 = d.xpos[bar].copy()
        if t >= SETTLED:
            if x0 is None:
                x0, grip = d.xpos[bar].copy(), 0.0
                for c in range(d.ncon):
                    mujoco.mj_contactForce(m, d, c, f)
                    pair = m.geom_bodyid[d.contact.geom[c]]
                    grip += f[0] * (bar in pair and palm not in pair)
            load = most * (t - SETTLED) / (14 - SETTLED)
            d.xfrc_applied[bar, :3] = pull * load
            if (d.xpos[bar] - x0) @ pull > 0.010:
                break
        mujoco.mj_step(m, d)
    return load, grip, 1000 * float(np.linalg.norm(x0 - x1))


def shape(radius=None):
    """The left hand closed on a bar, held still in the palm and then let go, or on nothing: the six
    motors' joints, rad, and the bar's centre from the hand's face, m. With nothing in it the fingers
    stop at one another and at the palm, which they do not feel elsewhere in this file."""
    spec = mujoco.MjSpec()
    spec.option.timestep, spec.option.integrator = 0.001, mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    spec.option.cone, spec.option.impratio, spec.option.gravity = mujoco.mjtCone.mjCONE_ELLIPTIC, 10, [0, 0, 0]
    attach(spec, None, "l", 0.0)
    if radius:
        at = np.array([0, -(FACE + radius), -0.078])
        b = spec.worldbody.add_body(name="bar", pos=at)
        b.add_freejoint()
        b.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[radius, 0.10, 0], quat=[math.sqrt(0.5), 0, math.sqrt(0.5), 0], mass=0.3,
                   friction=[FRICTION, 0.005, 0.0001], condim=4, contype=1, conaffinity=2)
    else:
        for g in spec.geoms:
            g.contype = g.conaffinity = 1
    m = spec.compile()
    d, hand = mujoco.MjData(m), Hand(m, "l")
    hand.open(d)
    if radius:
        bar, free = m.body("bar").id, m.dof_damping[-6:].copy()
        m.dof_damping[-6:] = [40, 40, 40, 0.1, 0.1, 0.1]
    for k in range(round(1000 * SETTLED)):
        t = k * 0.001
        hand.close(t / 2.0)
        hand.step(d, 0.001)
        if radius:
            d.xfrc_applied[bar] = 0
            if t < HELD:
                turn = np.zeros(3)
                mujoco.mju_quat2Vel(turn, d.xquat[bar], 1.0)
                d.xfrc_applied[bar] = [*(2000 * (at - d.xpos[bar])), *(-5 * turn)]
            elif k == round(HELD * 1000):
                m.dof_damping[-6:] = free
        mujoco.mj_step(m, d)
    return d.qpos[hand.q].copy(), d.xpos[bar].copy() if radius else None


def shapes():
    """The hand's shapes to look at, for the URDF without the shell: angles by joint, the same on both sides."""
    names = "thumb_cmc_yaw", "thumb_cmc_pitch", "index_mcp_pitch", "middle_mcp_pitch", "ring_mcp_pitch", "pinky_mcp_pitch"

    def named(q):
        return {n: round(max(float(v), 0.0), 3) for n, v in zip(names, q)}
    q, bar = shape(BAR)
    out = {"open": named(np.zeros(6)), "fist": named(shape()[0]), "handle": named(q),
           "handle_radius_m": BAR, "handle_centre_in_left_hand_link_m": [round(float(v), 4) for v in bar - [0, 0, MOUNT]]}
    return json.dumps(out, indent=1) + "\n"


def drawn():
    """How far any part of the two hands of gems-frame.urdf stands from where `attach` puts it, mm, over random shapes of the hand."""
    look = mujoco.MjSpec.from_file(str(HERE.parent / "sim-model" / "gems-frame.urdf"))
    look.compiler.fusestatic = False
    seen = look.compile()
    a, worst, rng = mujoco.MjData(seen), 0.0, np.random.default_rng(1)
    for side in "lr":
        spec = mujoco.MjSpec()
        spec.worldbody.add_body(name="wrist", mass=1, inertia=[1, 1, 1])
        attach(spec, "wrist", side, MOUNT)
        m = spec.compile()
        d = mujoco.MjData(m)
        for _ in range(50):
            for j in range(m.njnt):
                if m.jnt(j).name.endswith(("cmc_yaw", "cmc_pitch", "mcp_pitch")):
                    d.qpos[m.jnt_qposadr[j]] = rng.uniform(*m.jnt_range[j])
            for e in range(m.neq):
                d.qpos[m.jnt_qposadr[m.eq_obj1id[e]]] = m.eq_data[e, 1] * d.qpos[m.jnt_qposadr[m.eq_obj2id[e]]]
            for j in range(m.njnt):
                a.qpos[seen.joint(m.jnt(j).name[2:]).qposadr] = d.qpos[m.jnt_qposadr[j]]
            mujoco.mj_kinematics(m, d)
            mujoco.mj_kinematics(seen, a)
            wrist = a.body(side + "_hand")
            W = wrist.xmat.reshape(3, 3)
            for b in range(m.nbody):
                if "h_" in m.body(b).name:
                    p = a.body(m.body(b).name[2:])
                    here = W.T @ np.c_[p.xpos - wrist.xpos, p.xmat.reshape(3, 3)]
                    worst = max(worst, np.abs(here - np.c_[d.xpos[b], d.xmat[b].reshape(3, 3)]).max() * 1000)
    return worst


if __name__ == "__main__" and {"--shapes", "--check"} & set(sys.argv):
    at, new, bad = HERE.parent / "sim-model" / "hand-shapes.json", shapes(), False
    if "--check" in sys.argv:
        off = drawn()
        same = at.exists() and at.read_text(encoding="utf-8") == new
        print("hand-shapes.json %s\nthe hands of gems-frame.urdf: %.3f mm off this file's, at most 0.05: %s" % ("ok" if same else "is out of date - run hands.py --shapes", off, "ok" if off <= 0.05 else "MISMATCH"))
        bad = not same or off > 0.05
    else:
        at.write_text(new, encoding="utf-8")
        print("Wrote %s\n%s" % (at.name, new))
    sys.exit(int(bad))
elif __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    bars = (0.0125, 0.016, 0.02, 0.025, 0.03)
    with ProcessPoolExecutor(4) as pool:
        slip, hook = pool.map(bench, bars, ["slip"] * 5), pool.map(bench, bars, ["hook"] * 5)
        for r, a, b in zip(bars, slip, hook):
            print("bar of %2.0f mm: slides along itself at %3.0f N, out of the fingers at %3.0f N; the fingers press with %3.0f N in all; settled %.1f mm" % (2000 * r, a[0], b[0], a[1], a[2]))
