#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Which joints of GEMs-v0 need a lock for the body to stay kneeling on one knee with its motors off?

    python3 hardware/simulation/locks.py            # needs mujoco, numpy and scipy, as simulate.py does

The body is set down on its right knee, its left foot flat, every joint held
by its motor, and left to settle. The legs, which press against each other through
the floor, then let go of that, the motors still on. Then the motors are off: a joint with a lock keeps its
angle, a joint without one turns freely. The modules' own friction would help
and is not counted: what is known of it is an estimate (body.LOSS). A posture is kept if the pelvis
and the head end within 20 mm of where they were 6 s before.

The descent to the posture is not here, nor a lock's play, its give or the
blow when it closes. The posture is also tried with every joint of legs and trunk
off its angle by chance, as a body that has just knelt would be, with and without
the legs letting go before the locks close. The rear leg's share of the load follows from the floor
and the locks all being equally stiff, which real ones are not.
"""
import argparse
import concurrent.futures
import os
import pathlib
import random

os.environ.setdefault("OMP_NUM_THREADS", "1")

import mujoco
import numpy as np
import scipy.optimize

MODEL = pathlib.Path(__file__).resolve().parent / "gems-v0.xml"
SETTLE, HOLD, KEPT = 2.0, 6.0, 0.020     # s, s, m
OFF, DRAWS = 1.0, 45                     # deg, one standard deviation of each joint of legs and trunk from its angle in the posture (assumed); draws
EASE, EVERY, FOLLOW = 3.0, 0.05, 0.5      # s: letting go, between two reckonings, for the spring to follow the joint
SPRING, DAMPER = 6.0, 0.3                # of the module's peak torque, per rad and per rad/s
TORQUE_OFF, ASSUMED = 0.10, 0.3          # a motor's error of torque (spec 05.3); the friction the legs count on
GIVE, SHUT = 0.015, 0.004                # s, time constants of a joint held by its motor, which gives a little, and by its lock (assumed)
# radians; what is not named is 0. The front foot flat, that leg out to the side, the
# rear foot laid back, the trunk leaning forward. Found by trial in this simulation,
# some 2200 postures drawn at random: the one best kept by the fourteen locks, for the
# torque it asks, when every joint of legs and trunk is off its angle by chance.
KNEEL = {"l_hip_pitch": -1.46, "l_hip_roll": 0.25, "l_knee": 1.96, "l_ankle_pitch": -0.50, "l_ankle_roll": -0.17,
         "r_hip_pitch": -0.21, "r_knee": 2.12, "r_ankle_pitch": -0.07, "trunk_pitch": 0.33,
         "l_shoulder_roll": 0.12, "r_shoulder_roll": -0.12, "l_elbow": -0.35, "r_elbow": -0.35}
GROUPS = {
    "neck": ["neck_yaw", "neck_pitch"],
    "arms": [s + j for s in ("l_", "r_") for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw", "wrist_pitch", "wrist_roll")],
    "trunk pitch": ["trunk_pitch"], "trunk roll": ["trunk_roll"], "trunk yaw": ["trunk_yaw"],
    **{"%s %s" % (side, j.replace("_", " ")): [p + j] for p, side in (("l_", "front"), ("r_", "rear"))
       for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")},
}


BEARING = [n for g in GROUPS if g.startswith(("trunk pitch", "trunk roll", "front", "rear")) for n in GROUPS[g]]


def kneel(free=(), friction=None, push=None, change=None, ease=True, seed=0):
    """Come to rest with every joint held at its angle by its motor, which gives a
    little, until the floor carries the body where it will. With `ease`, the legs
    and the trunk then let go of what they press against each other through the
    floor (`share`), each motor off by up to TORQUE_OFF by chance. Then lock every joint
    but those in `free` where it stands, the motors off, and wait. `push` is a
    steady force (N) at the torso from then on, world axes. Returns whether the
    posture is kept, how far pelvis and head moved, the largest torque on each lock, the floor's forces, the
    centre of mass and how far inside the support it is."""
    pose = {**KNEEL, **(change or {})}
    spec = mujoco.MjSpec.from_file(str(MODEL))
    names = [a.name for a in spec.actuators]
    for n in names:
        e = spec.add_equality(name="lock_" + n, type=mujoco.mjtEq.mjEQ_JOINT, name1=n)
        e.data[:5] = [pose.get(n, 0.0), 0, 0, 0, 0]
        e.solref = [GIVE, 1]
    m = spec.compile()
    m.dof_frictionloss[:] = 0
    if friction:
        m.geom_friction[:, 0] = friction
    d = mujoco.MjData(m)
    for j in range(1, m.njnt):
        n = m.joint(j).name
        d.qpos[m.jnt_qposadr[j]] = pose.get(n, 0.0)
    mujoco.mj_forward(m, d)
    d.qpos[2] -= min(lowest(m, d, g) for g in range(m.ngeom) if m.geom_contype[g] and m.geom_bodyid[g]) - 0.001
    lock = np.array([m.equality("lock_" + n).id for n in names])
    q = np.array([m.joint(n).qposadr[0] for n in names])

    def torques():
        eq = d.efc_type[:d.nefc] == mujoco.mjtConstraint.mjCNSTR_EQUALITY
        force = dict(zip(d.efc_id[:d.nefc][eq], d.efc_force[:d.nefc][eq]))
        return np.array([abs(force.get(e, 0.0)) for e in lock])

    for _ in range(int(SETTLE / m.opt.timestep)):
        mujoco.mj_step(m, d)
    if ease:
        let_go(m, d, names, q, lock, np.random.default_rng(seed))
    mark = [m.body(b).id for b in ("pelvis", "head")]
    at, com, margin, floor = d.xpos[mark].copy(), d.subtree_com[1].copy(), support(m, d), {}
    for i in range(d.ncon):
        c, f = d.contact[i], np.zeros(6)
        mujoco.mj_contactForce(m, d, i, f)
        if 0 in (c.geom1, c.geom2):
            g = m.geom(max(c.geom1, c.geom2)).name
            floor[g] = floor.get(g, 0.0) + float(f[0])
    m.eq_data[lock, 0], m.eq_solref[lock, 0] = d.qpos[q], SHUT
    d.eq_active[lock] = [n not in free for n in names]
    if push is not None:
        d.xfrc_applied[m.body("torso").id, :3] = push
    top = np.zeros(len(names))
    for k in range(int(HOLD / m.opt.timestep)):
        mujoco.mj_step(m, d)
        if k % 10 == 0:
            top = np.maximum(top, torques())
    moved = float(np.linalg.norm(d.xpos[mark] - at, axis=1).max())
    return moved <= KEPT, moved, dict(zip(names, map(float, top))), floor, com, margin


def share(m, d, held, peak):
    """The torques of the joints at dofs `held` that carry the body with the least of
    their modules' peaks: which part of the weight goes through which contact is
    free as long as each point only pushes and stays inside the friction ASSUMED."""
    points = [(c.pos.copy(), m.geom_bodyid[max(c.geom1, c.geom2)]) for c in d.contact if 0 in (c.geom1, c.geom2)]
    if not points:
        return None
    J = []
    for at, b in points:
        jac = np.zeros((3, m.nv))
        mujoco.mj_jac(m, d, jac, None, at, b)
        J.append(jac)
    J = np.concatenate(J)                               # torque = weight - J' force
    n, weight = len(J), d.qfrc_bias
    side = np.zeros((4 * len(points), n + 1))           # friction as a pyramid inside the cone
    for i in range(len(points)):
        for k, (a, s) in enumerate(((0, 1), (0, -1), (1, 1), (1, -1))):
            side[4 * i + k, [3 * i + a, 3 * i + 2]] = s, -ASSUMED / np.sqrt(2)
    up = np.hstack([-J[:, held].T, -peak[:, None]])
    down = np.hstack([J[:, held].T, -peak[:, None]])
    r = scipy.optimize.linprog(np.r_[np.full(n, 1e-7), 1.0], np.vstack([side, up, down]), np.r_[np.zeros(len(side)), -weight[held], weight[held]],
                               np.hstack([J[:, :6].T, np.zeros((6, 1))]), weight[:6], [(None, None), (None, None), (0, None)] * len(points) + [(0, None)])
    return weight[held] - J[:, held].T @ r.x[:n] if r.status == 0 else None


def let_go(m, d, names, q, lock, rng):
    """Hand legs and trunk from stiff holding to the torques of `share`, reckoned
    again every EVERY s, with a spring to an angle that follows the joint."""
    mine = [i for i, n in enumerate(names) if n in BEARING]
    held, lock = np.array([m.joint(names[i]).dofadr[0] for i in mine]), lock[mine]
    peak = np.array([m.actuator_ctrlrange[m.actuator(names[i]).id, 1] * m.actuator_gear[m.actuator(names[i]).id, 0] for i in mine])
    q, off = q[mine], 1 + rng.uniform(-TORQUE_OFF, TORQUE_OFF, len(mine))
    eq = d.efc_type[:d.nefc] == mujoco.mjtConstraint.mjCNSTR_EQUALITY
    now = dict(zip(d.efc_id[:d.nefc][eq], d.efc_force[:d.nefc][eq]))
    first = want = np.array([now.get(e, 0.0) for e in lock])
    goal, steps = d.qpos[q].copy(), int(EASE / m.opt.timestep)
    d.eq_active[lock] = 0
    for k in range(steps):
        if k % int(EVERY / m.opt.timestep) == 0:
            new = share(m, d, held, peak)
            want = want if new is None else new
        s = min(1.0, 2 * k / steps)                     # over the first half
        goal += (d.qpos[q] - goal) * m.opt.timestep / FOLLOW
        d.qfrc_applied[held] = ((1 - s) * first + s * want) * off + SPRING * peak * (goal - d.qpos[q]) - DAMPER * peak * d.qvel[held]
        mujoco.mj_step(m, d)
    d.qfrc_applied[held] = 0


def lowest(m, d, g):
    size, up = m.geom_size[g], np.abs(d.geom_xmat[g].reshape(3, 3)[2])
    kind = m.geom_type[g]
    if kind == mujoco.mjtGeom.mjGEOM_BOX:
        r = up @ size
    elif kind == mujoco.mjtGeom.mjGEOM_CAPSULE:
        r = size[0] + up[2] * size[1]
    else:
        r = size[0] * np.hypot(up[0], up[1]) + up[2] * size[1]
    return d.geom_xpos[g][2] - r


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def support(m, d):
    """How far inside the outline of what touches the floor the centre of mass falls, m."""
    p = np.array(sorted({(round(c.pos[0], 4), round(c.pos[1], 4)) for c in d.contact if 0 in (c.geom1, c.geom2)}))
    def half(q):
        h = []
        for x in q:
            while len(h) > 1 and cross(h[-1] - h[-2], x - h[-1]) <= 0:
                h.pop()
            h.append(x)
        return h[:-1]
    if len(p) < 3:
        return 0.0
    hull = np.array(half(p) + half(p[::-1]))
    c = d.subtree_com[1][:2]
    return min(float(cross(b - a, c - a) / np.linalg.norm(b - a)) for a, b in zip(hull, np.roll(hull, -1, 0)))


LEGS = [g for g in GROUPS if g.startswith(("front", "rear"))]
SETS = {
    "5: trunk pitch and roll, hip pitches, rear knee": ["trunk pitch", "trunk roll", "front hip pitch", "rear hip pitch", "rear knee"],
    "10: trunk pitch and roll, hips, knees": ["trunk pitch", "trunk roll"] + [g for g in LEGS if "ankle" not in g],
    "12: those and the ankles' pitch": ["trunk pitch", "trunk roll"] + [g for g in LEGS if not g.endswith("ankle roll")],
    "14: trunk pitch and roll, every leg joint": ["trunk pitch", "trunk roll"] + LEGS,
    "31: every joint": list(GROUPS),
}
WAYS = {"forward": (1, 0), "backward": (-1, 0), "left": (0, 1), "right": (0, -1)}


def without(locked):
    return [n for g in GROUPS if g not in locked for n in GROUPS[g]]


def one(job):
    return kneel(**job)


def tip(job):
    """The steady push at the torso, N, to the nearest 10 below, that the locked body takes."""
    (x, y), more = job
    lo, hi = 0, 25
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if kneel(push=[10.0 * mid * x, 10.0 * mid * y, 0], **more)[0] else (lo, mid)
    return 10 * lo


def errors():
    """The posture with its joints off by chance, DRAWS times."""
    rng = random.Random(2)              # not the draws the posture was chosen on
    off = [n for g in LEGS + ["trunk pitch", "trunk roll", "trunk yaw"] for n in GROUPS[g]]
    return [{n: KNEEL.get(n, 0.0) + np.radians(rng.gauss(0, OFF)) for n in off} for _ in range(DRAWS)]


def main():
    argparse.ArgumentParser(description=__doc__.split("\n\n")[0]).parse_args()
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, min(8, (os.cpu_count() or 2) // 2))) as ex:
        jobs = {"every joint locked": {}, "no joint locked": {"free": without([])}}
        jobs.update({"all but " + g: {"free": n} for g, n in GROUPS.items()})
        runs = {(k, f): {"free": without(g), "friction": f} for k, g in SETS.items() for f in (0.8, 0.5, 0.3)}
        stand = {"change": dict.fromkeys(KNEEL, 0.0)}
        pushes = {(k, w): (x, {"free": without(g)}) for k, g in list(SETS.items())[3:] for w, x in WAYS.items()}
        pushes.update({("standing, every joint locked", w): (x, stand) for w, x in WAYS.items()})
        near = [(k, z) for k in SETS if k.startswith(("12", "14")) for z in (False, True)]
        off = [{"free": without(SETS[k]), "friction": (0.8, 0.5, 0.3)[i % 3], "change": e, "ease": z, "seed": i} for k, z in near for i, e in enumerate(errors())]
        a, b, c, e = ex.map(one, jobs.values()), ex.map(one, runs.values()), ex.map(tip, pushes.values()), list(ex.map(one, off))
        got, tried, tipped = dict(zip(jobs, a)), dict(zip(runs, b)), dict(zip(pushes, c))
    kept, moved, top, floor, com, margin = got["every joint locked"]
    print("kneeling: centre of mass %.2f m up, %.0f mm inside what touches the floor" % (com[2], margin * 1000))
    print("the floor carries, N:", {g: round(f) for g, f in floor.items()})
    say = lambda r: "%s %5.0f mm" % ("kept" if r[0] else "LOST", r[1] * 1000)
    for k, r in got.items():
        print("  %-28s %s" % (k, say(r)))
    print("sets of locks, at floor friction 0.8, 0.5 and 0.3:")
    for k in SETS:
        print("  %-50s %s" % (k, " | ".join(say(tried[k, f]) for f in (0.8, 0.5, 0.3))))
    print("largest torque on each lock at 0.8 and 0.5, Nm, 14 locks:")
    k = list(SETS)[3]
    load = {n: max(tried[k, f][2][n] for f in (0.8, 0.5)) for g in SETS[k] for n in GROUPS[g]}
    print("  " + ", ".join("%s %.0f" % x for x in sorted(load.items(), key=lambda x: -x[1])))
    print("every joint of legs and trunk off by chance, %.0f deg of standard deviation, a third of the draws at each friction:" % OFF)
    for i, (k, z) in enumerate(near):
        r = [x for x in e[DRAWS * i:DRAWS * (i + 1)] if x[0]]
        most = sorted(max(x[2].values()) for x in r)
        by = {n: max(x[2][n] for x in r) for g in SETS[k] for n in GROUPS[g]}
        print("  %-50s kept %d of %d; largest torque, median %.0f, most %.0f Nm" % (k.split(":")[0] + " locks, the legs " + ("letting go first" if z else "held stiffly"), len(r), DRAWS, most[len(most) // 2], most[-1]))
        print("    " + ", ".join("%s %.0f" % x for x in sorted(by.items(), key=lambda x: -x[1])))
    print("steady push at the torso it takes, N:")
    for k in dict.fromkeys(k for k, _ in pushes):
        print("  %-50s %s" % (k, ", ".join("%s %d" % (w, tipped[k, w]) for w in WAYS)))


if __name__ == "__main__":
    main()
