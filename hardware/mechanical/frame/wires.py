#!/usr/bin/env python3
"""The harness of GEMs-v0: the cables that cross each joint, and the loop they hang in.

    python3 wires.py            what the cables carry, each loop's radius, what stands nearest to it, and what it
                                meets while a joint next to it goes through its travel

A loop lies flat, its cables in a row, so that it is one cable thick. Beside a hinge it lies in a plane across the
joint's axis; round a joint that turns along the limb it lies on a cylinder about that axis, and is solved as if
unrolled. Its shape at each angle is the one of least bending energy for its length and its two clamps; stiffness out
of the plane, weight and the cables' own set are left out. Needs numpy.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse
import concurrent.futures as cf
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import frame as f

# igus chainflex, US catalogue 2022: cores x mm2, greatest diameter mm, kg/km, least bending radius in diameters: moving all the time, now and then, clamped
CABLES = {
    "CF9-25-04": ("4 x 2.5", 8.5, 151, 5.0, 4.0, 3.0), "CF9-15-04": ("4 x 1.5", 7.5, 92, 5.0, 4.0, 3.0), "CF9-15-02": ("2 x 1.5", 6.5, 56, 5.0, 4.0, 3.0),
    "CF9-07-04": ("4 x 0.75", 6.0, 55, 5.0, 4.0, 3.0), "CF9-05-04": ("4 x 0.5", 5.5, 39, 5.0, 4.0, 3.0), "CF98-02-04": ("4 x 0.25", 5.5, 36, 4.0, 4.0, 4.0),
    "CFBUS-LB-040": ("4 x 0.25, screened, 100 ohm", 7.0, 50, 7.5, 6.0, 4.0),
    "RM205-AWG28-4C": ("4 x 0.1", 3.8, 16.7, 5.0, 5.0, 5.0),      # Dyden's page, read 2026-12-25: 361 ohm/km, bends to 19 mm, 1.2 A a core at 40 C
    "RM205-AWG22-4C": ("4 x 0.3", 5.1, 36.1, 27 / 5.1, 27 / 5.1, 27 / 5.1), "RM205-AWG24-4C": ("4 x 0.2", 4.5, 25.8, 23 / 4.5, 23 / 4.5, 23 / 4.5),      # the same page, read 2026-12-26: bend to 27 and 23 mm
    "RM205-SBX-AWG28-2P": ("2 x 2 x 0.1, screened", 5.4, 30.2, 5.0, 5.0, 4.0),      # the same page; bends to 27 mm; its impedance is not printed, and that it may bend tighter clamped is assumed as of igus's bus cable
    "RM205-SBX-AWG30-4P": ("4 x 2 x 0.05, screened", 5.7, 32.5, 29 / 5.7, 29 / 5.7, 29 / 5.7),      # the same page, read 2026-12-26; bends to 29 mm; four pairs, which gigabit Ethernet needs; no impedance printed
}
AMPS = {0.25: 5, 0.5: 10, 0.75: 14, 1.5: 21, 2.5: 30}        # its table 1, two or three loaded cores at 30 C
HOT, FOUR = 0.82, 0.75                                       # at 50 C; five loaded cores, taken for four
THIN = {a: i * math.sqrt((105 - 50) / (105 - 40)) for a, i in ((0.1, 1.2), (0.2, 2.4), (0.3, 3.4))}      # the Dyden's at 50 C, rated for 105; that several lie side by side is not counted
RHO, HEAT = 0.0190, 3.45                                     # copper at 50 C, ohm mm2/m; J/(cm3 K)
OHM = {"RM205-AWG28-4C": 0.361 * 1.12, "RM205-AWG24-4C": 0.1221 * 1.12, "RM205-AWG22-4C": 0.0692 * 1.12}                       # ohm/m, where the maker prints it: taken as at 20 C, brought to 50 C as copper

# What crosses each joint, in the order the cables lie in the row
P4, P15, P2, P7, S5, C, W, T = "CF9-25-04", "CF9-15-04", "CF9-15-02", "CF9-07-04", "CF9-05-04", "CF98-02-04", "RM205-AWG28-4C", "RM205-SBX-AWG28-2P"
G, M3, M2 = "RM205-SBX-AWG30-4P", "RM205-AWG22-4C", "RM205-AWG24-4C"
BUNDLES = {
    "leg, to the thigh": (C, P4, S5, C),                     # motors and the thigh's string; 24 V and the locks; four lines of CAN: two of the joints, the foot's, the thigh's BMS
    "leg, past the knee": (C, P2, S5),
    "leg, to the foot": (S5, C),
    "arm": (M3, M2, W),                                      # motors; the hand's 24 V; two lines of CAN, a pair each: roll, yaw and elbow; the wrist and the hand (hardware/electrical 5; Plone, 2026-12-26); the arm has no locks
    "wrist": (W, W, W, W),                                   # sixteen thin cores: six for the last two motors, six for the hand's 24 V, a pair of CAN for each
    "wrist, to the hand": (W, W),                            # the hand's eight
    "waist, inner row": (C, S5, T, P15, P15),                # two rows of five through trunk roll and trunk pitch (waist.py); three power cables in all, three of CAN,
    "waist, outer row": (C, C, S5, S5, P15),                 # three for 24 and 5 V and the coils, one thin one for EtherCAT
}


def need(bundle):
    """The least radius of the row's middle line, so that every cable keeps its own: moving all the time, now and then."""
    d = [CABLES[c][1] for c in BUNDLES[bundle]]
    w, at, out = sum(d), 0.0, [0.0, 0.0]
    for c, x in zip(BUNDLES[bundle], d):
        off = abs(at + x / 2 - w / 2)
        at += x
        out = [max(out[k], off + CABLES[c][3 + k] * x) for k in (0, 1)]
    return w, max(d), out[0], out[1]


# The loops. at: a point of the joint's axis; a, b: the parent's and the child's clamp in the loop's plane - across, along, tilt in
# deg from straight along - at rest; L: length, mm; plane: where it lies on the axis, or r and side, the cylinder and where on it, deg;
# turn: which way a positive angle takes the child; up -1: the parent is below; also: a second joint and where it stands while this one turns.
_K, _A, _E, _W = (0, 90, f.KNEE_Z), (0, 90, f.ANKLE_Z), (0, 170, f.ELBOW_Z), (0, 0, f.TRUNK_PITCH_Z)
LOOPS = {
    # The hip's three lie behind the joint, where the raised thigh does not come, one leading on to the next; the last keeps to the
    # thigh's outer side, so that the body does not sit on it.
    "hip roll": dict(joint="hip_roll", child="hip_roll", axis="x", at=f.HIP, turn=1, bundle="leg, to the thigh", a=(-62, 53.5, 4.5), b=(45.5, -13.2, 110), L=142.5, plane=-97),
    "hip pitch": dict(joint="hip_pitch", child="hip_pitch", axis="y", at=f.HIP, turn=-1, bundle="leg, to the thigh", a=(-22.59, 5.7, 55.83), b=(-2.2, -113.1, -46.2), L=143.95, plane=172.9),
    "hip yaw": dict(joint="hip_yaw", child="thigh", at=(0, 90, 770), r=82.95, side=92.63, turn=1, bundle="leg, to the thigh", a=(0, 33.36, 46.2), b=(1.4, -98.2, -32.5), L=163.1),
    "knee": dict(joint="knee", child="shank", axis="y", at=_K, turn=-1, bundle="leg, past the knee", a=(13, 121, 46), b=(-3, -35, -16), L=181, plane=146),
    "ankle pitch": dict(joint="ankle_pitch", child="ankle", axis="y", at=_A, turn=-1, bundle="leg, to the foot", a=(-8, 66, -26), b=(20, -15, 50), L=95, plane=125),
    "ankle roll": dict(joint="ankle_roll", child="foot", axis="x", at=_A, turn=1, bundle="leg, to the foot", a=(-25, 19, 340), b=(35, -4, 521), L=104, plane=-58, also={"ankle_pitch": (-30, 0, 50)}),
    # The waist's ten cables lie in two rows behind and beside it, one over the other, and go on as one to trunk yaw (Plone, 2026-12-26; waist.py)
    **{"trunk roll, " + n: dict(joint="trunk_roll", child="waist_roll", axis="x", at=(0, 0, f.TRUNK_ROLL_Z), turn=-1, up=-1, bundle="waist, %s row" % n, a=(-1.7, 30.03, -3.97), b=(-35.87, -99.2, -73.29), L=146.11, plane=p)
       for n, p in (("inner", -86.0), ("outer", -93.7))},
    **{"trunk pitch, " + n: dict(joint="trunk_pitch", child="waist_pitch", axis="y", at=_W, turn=1, up=-1, bundle="waist, %s row" % n, a=(-59.46, 12.76, 92.15), b=(38.09, -19.64, 78.87), L=104.23, plane=p)
       for n, p in (("inner", -92.5), ("outer", -100.2))},
    # The arm's three cables, from the shoulder's loop before the joint to the elbow's beside it, in one drawn way with what lies between
    # (Plone, 2026-12-26; shoulder.py). They differ in thickness, so each is measured where it lies: order says on which side the thick one is.
    "shoulder roll": dict(joint="shoulder_roll", child="arm_roll", axis="x", at=f.SHOULDER, turn=1, bundle="arm", a=(-17.58, 32.17, 52.38), b=(-6, -105.97, 66.12), L=157.57, plane=47.4, order=-1, travel=(-13, 180)),
    "shoulder yaw": dict(joint="shoulder_yaw", child="upper_arm", at=(0, 170, 1300), r=42.62, side=81.6, turn=1, bundle="arm", a=(4.217, 20.99, 124.64), b=(-4.217, -40.2, -45), L=207.39, order=-1),
    # The three of the wrist follow
    # one another: yaw ends where pitch begins, pitch lies on the free rear face of its module, and a fixed bend leads on to roll, behind the hand.
    "elbow": dict(joint="elbow", child="forearm", axis="y", at=_E, turn=-1, bundle="arm", a=(22.63, 93.22, 4.11), b=(-35.75, -29.26, -20.04), L=143.58, plane=212, order=1),
    "wrist yaw": dict(joint="wrist_yaw", child="wrist_yaw", at=(0, 170, 1000), r=34.82, side=-90, turn=1, bundle="wrist", a=(-42, 73.28, 93.33), b=(15.67, -27.4, 11), L=155.44),
    "wrist pitch": dict(joint="wrist_pitch", child="wrist_pitch", axis="y", at=(0, 170, f.WRIST_PITCH_Z), turn=-1, bundle="wrist", a=(15.15, 38.6, 11), b=(-23.97, -24.98, -68.19), L=78.64, plane=138.65),
    "wrist roll": dict(joint="wrist_roll", child="hand", axis="x", at=(0, 170, f.WRIST_ROLL_Z), turn=1, bundle="wrist, to the hand", a=(-11.73, 26.8, 88.63), b=(-19.24, -55.59, -65.32), L=129.87, plane=-42),
}
LOOPS["hip roll, right"] = {**LOOPS["hip roll"], "mirror": True}        # on the pelvis, whose parts differ from side to side; the other loops of the limbs are drawn on both
WALK = {"hip_roll": (-5, 8), "hip_pitch": (-45, 35), "hip_yaw": (-5, 5), "knee": (0, 75), "ankle_pitch": (-30, 26), "ankle_roll": (-8, 8), "trunk_roll": (-10, 10),
        "trunk_pitch": (-5, 20), "shoulder_yaw": (-10, 10), "elbow": (-75, 10), "wrist_yaw": (-10, 10), "wrist_pitch": (-10, 10), "wrist_roll": (-10, 10), "shoulder_roll": (0, 20)}

# -- the shape of a loop -----------------------------------------------------------------
N, K = 60, 8
S = (np.arange(N) + 0.5) / N
B = np.array([np.sin(k * np.pi * S) for k in range(1, K + 1)])
DB = np.array([k * np.pi * np.cos(k * np.pi * S) for k in range(1, K + 1)])
STIFF = np.array([(k * np.pi) ** 2 / 2 for k in range(1, K + 1)])


def bend(p0, h0, p1, h1, length, b, lam):
    """Least bending energy from p0 heading h0 to p1 heading h1: the heading is a straight line in the arc plus K sines."""
    d = (np.asarray(p1) - p0) / length
    for _ in range(40):
        h = h0 + (h1 - h0) * S + b @ B
        c, s = np.cos(h), np.sin(h)
        j = np.stack([-(s * B).mean(1), (c * B).mean(1)])
        hess = np.diag(STIFF) - ((lam[0] * c + lam[1] * s) * B) @ B.T / N
        r = np.concatenate([STIFF * b + lam @ j, [c.mean() - d[0], s.mean() - d[1]]])
        try:
            x = np.linalg.solve(np.block([[hess, j.T], [j, np.zeros((2, 2))]]), -r)
        except np.linalg.LinAlgError:
            return None
        n = np.abs(x[:K]).max()
        g = min(1.0, 0.6 / n) if n else 1.0
        b, lam = b + g * x[:K], lam + g * x[K:]
        if n < 1e-6:
            h = h0 + (h1 - h0) * S + b @ B
            line = np.array(p0, float)[:, None] + np.stack([np.cos(h), np.sin(h)]).cumsum(1) * length / N
            return b, lam, length / np.abs(h1 - h0 + b @ DB).max(), line, (h1 - h0 + b @ DB) / length
    return None


def shape(o, n=13):
    """The loop at n angles over the joint's travel: angles, least radii, lines in its own plane (across, along; the parent's clamp above)."""
    return bent(o, n)[:3]


def bent(o, n=13):
    """The same, and how sharply the middle line turns at every point, 1/mm, to which side."""
    (x0, z0, t0), (x1, z1, t1), length = o["a"], o["b"], o["L"]
    ang = np.linspace(*o.get("travel", f.LIMITS[o["joint"]]), n)
    m = int(np.argmin(np.abs(ang)))
    down, best = -math.pi / 2, None
    for seed in (1.5, -1.5):
        got = {}
        for run in (range(m, n), range(m - 1, -1, -1)):
            b, lam = (np.eye(K)[1] * seed, np.zeros(2)) if m not in got else got[m][:2]
            for i in run:
                a = math.radians(ang[i]) * o["turn"]
                if "r" in o:
                    p, h = (x1 + o["r"] * a, z1), down + math.radians(t1)
                else:
                    p = (math.cos(a) * x1 - math.sin(a) * z1, math.sin(a) * x1 + math.cos(a) * z1)
                    h = down + math.radians(t1) + a
                q = bend((x0, z0), down + math.radians(t0), p, h, length, b, lam)
                if q is None:
                    break
                b, lam = q[:2]
                got[i] = q
        if len(got) == n and (best is None or min(q[2] for q in got.values()) > best[1].min()):
            best = ang, np.array([got[i][2] for i in range(n)]), np.stack([got[i][3] for i in range(n)]), np.stack([got[i][4] for i in range(n)])
    return best


def offsets(bundle):
    """How far each cable of a row lies from its middle line, mm."""
    d = np.array([CABLES[c][1] for c in BUNDLES[bundle]])
    return d.cumsum() - d / 2 - d.sum() / 2


def each(o, sh):
    """Each cable's own least radius over the loop's travel, and what it asks."""
    k, off = sh[3][None], (offsets(o["bundle"]) * o["order"])[:, None, None]
    return (1 / np.abs(k / np.maximum(1 - k * off, 0.05)).max((1, 2))), np.array([CABLES[c][1] * CABLES[c][3] for c in BUNDLES[o["bundle"]]])


def place(o, line, w=0.0):
    """Points of the loop, w beside its middle line, where the parent stands at rest."""
    u, v = line
    if w:
        t = np.gradient(line, axis=1)
        t /= np.hypot(*t)
        u, v = u - t[1] * w, v + t[0] * w
    c, s = o["at"], o.get("up", 1)
    if "r" in o:
        g = u / o["r"] + math.radians(o["side"])
        return np.stack([c[0] + o["r"] * np.cos(g), c[1] + o["r"] * np.sin(g), c[2] + s * v], 1)
    if o["axis"] == "z":
        return np.stack([c[0] + u, c[1] + v, np.full_like(u, o["plane"])], 1)
    if o["axis"] == "y":
        return np.stack([c[0] + u, np.full_like(u, o["plane"]), c[2] + s * v], 1)
    return np.stack([np.full_like(u, o["plane"]), (c[1] + u) * (-1 if o.get("mirror") else 1), c[2] + s * v], 1)


def _cable(p):
    """Cables, and the clamps a loop of the waist's begins and ends in, which waist.py checks."""
    return p["cat"] in ("harness", "loop") or p["name"].startswith("cable clamp")


def near(o, sh, body, n=4):
    """The least distance from the row to any part over the joint's travel, the part, the angle."""
    w, d = need(o["bundle"])[:2]
    par = (f.TREE.get(o["child"]) or f.SIDE.get(o["child"]))[0]
    out = (1e9, "", 0.0)
    also = [{k: float(v)} for k, w_ in o.get("also", {}).items() for v in w_] or [{}]
    for a, line, more in ((a, line, m) for a, line in zip(sh[0], sh[2]) for m in also):
        q = {**f.REST, **f.CLEAR.get(o["joint"], {}), **more, o["joint"]: float(a)}
        t, at = f.pose(q)[par], body.at(q)
        x = np.concatenate([place(o, line[:, ::3], e) for e in np.linspace(d / 2 - w / 2, w / 2 - d / 2, n)])
        x = x @ t[:3, :3].T + t[:3, 3]
        c = x.mean(0)
        r = np.linalg.norm(x - c, axis=1).max()
        for (o_, ax), p, dat in zip(at, body.parts, body.data):
            if _cable(p) or p["side"] == "r" and f.SIDE.get(o["child"]) and o["joint"] != "hip_roll" and p["link"] not in ("pelvis", "torso"):
                continue
            if np.linalg.norm(o_ - c) > r + dat[4] + min(out[0], 60):
                continue
            g = f.distance(dat[2], (x - o_) @ ax).min() - d / 2
            if g < out[0]:
                out = (float(g), p["name"], float(a))
    return out


# Amperes a core has to carry: the largest mean over a steady task of the simulation, the largest over 1 s, the largest at any
# moment, falls among them, all at 30 V; a string's are its share of the pack's 139 A; the cable, its loaded cores, the way there, m
LOADS = {
    "leg to the thigh: motors": (P4, 18.9, 28.8, 110, 4, 0.55), "leg to the thigh: string": (P4, 12.7, 35, 35, 4, 0.80),
    "leg past the knee: motors": (P2, 2.4, 9.4, 46, 2, 0.60), "ankle roll": (S5, 1.0, 5.0, 23, 2, 0.35),
    "arm: motors": (M3, 2.5 / 2, 26.3 / 2, 68 / 2, 4, 1.32), "arm: the hand": (M2, 3.0 / 2, 3.0 / 2, 3.0 / 2, 4, 1.29),      # two cores each way; the right arm's, the longer
    "wrist: its last two motors": (W, 0.32 / 3, 6.0 / 3, 36.7 / 3, 4, 0.30), "wrist: the hand": (W, 1.0, 1.0, 1.0, 4, 0.30),      # three cores each way
    "waist, three cables: chest's string": (P15, 8.0 / 3, 52 / 3, 52 / 3, 4, 1.0), "waist, three cables: motors up": (P15, 7.0 / 3, 40.4 / 3, 145 / 3, 4, 1.0),
}


ON = {"wrist yaw", "wrist pitch"}, {"hip pitch", "hip yaw"}   # one row, the second begins where the first ends


def posed(q, body, n=4):
    """Every loop bent as in the posture q, left side and trunk: what each comes nearest to, parts and other loops, mm."""
    at, t, rows, out = body.at(q), f.pose(q), [], []
    for name, o in LOOPS.items():
        ang, _, lines = shape(o, 25)
        w, d = need(o["bundle"])[:2]
        line = lines[int(np.argmin(np.abs(ang - q.get(o["joint"], 0.0))))]
        m = t[(f.TREE.get(o["child"]) or f.SIDE.get(o["child"]))[0]]
        x = np.concatenate([place(o, line, e) for e in np.linspace(d / 2 - w / 2, w / 2 - d / 2, n)])
        rows.append((name, x @ m[:3, :3].T + m[:3, 3], d))
    for i, (name, x, d) in enumerate(rows):
        got = [(f.distance(dat[2], (x - c) @ ax).min() - d / 2, p["name"]) for (c, ax), p, dat in zip(at, body.parts, body.data) if not _cable(p)]
        got += [(np.linalg.norm(x[:, None] - y[None], axis=2).min() - (d + e) / 2, "loop, " + k) for j, (k, y, e) in enumerate(rows) if j != i and {name, k} not in ON]
        out.append((*min(got), name))
    return min(out)


def meet(body, at, tol=0.5):
    """Whether two parts of different links meet, cables left out, the left limbs moving alone: the right ones only mirror them."""
    c, r = np.array([o for o, _ in at]), np.array([d[4] for d in body.data])
    use = [i for i, p in enumerate(body.parts) if p["cat"] not in ("harness", "loop") and p["side"] != "r"]
    for n, i in enumerate(use):
        a, rest = body.parts[i], np.array(use[n + 1:], int)
        for j in rest[np.linalg.norm(c[rest] - c[i], axis=1) < r[rest] + r[i]]:
            b = body.parts[j]
            if a["link"] == b["link"] or f.touching(a, b):
                continue
            if body.gap(i, j, at, 1.0) < -tol:
                return True
    return False


def beside(n):
    """The joints next to the loop n."""
    tree, link = {**f.TREE, **f.SIDE}, LOOPS[n]["child"]
    par = tree[link][0]
    return list(dict.fromkeys(v[1] for l, v in tree.items() if v and (l == par or v[0] == link) and v[1] != LOOPS[n]["joint"]))


def swept(n, j, pts=4, step=10):
    """The loop n over its own travel while the joint j next to it goes through the whole of its own: every part it cuts while no
    two parts meet, how deep at the worst, and from which angle of j to which."""
    body = f.Body()
    o = LOOPS[n]
    link, w, d = o["child"], *need(o["bundle"])[:2]
    tree = {**f.TREE, **f.SIDE}
    par = tree[link][0]
    other = "" if link not in f.SIDE else "l" if o.get("mirror") else "r"
    sh, out, clear = shape(o, 13), {}, {}
    lo, hi = f.ROLL if j == "shoulder_roll" else f.LIMITS[j]
    for end in np.linspace(lo, hi, math.ceil((hi - lo) / step) + 1):
        for a, line in zip(sh[0], sh[2]):
            q = {**f.REST, **f.CLEAR.get(j, {}), **f.CLEAR.get(o["joint"], {}), j: float(end), o["joint"]: float(a)}
            t, at = f.pose(q)[par], body.at(q)
            x = np.concatenate([place(o, line[:, ::3], e) for e in np.linspace(d / 2 - w / 2, w / 2 - d / 2, pts)]) @ t[:3, :3].T + t[:3, 3]
            c = x.mean(0)
            r = np.linalg.norm(x - c, axis=1).max()
            for (o_, ax), p, dat in zip(at, body.parts, body.data):
                if _cable(p) or other and p["side"] == other or np.linalg.norm(o_ - c) > r + dat[4] + d:
                    continue
                g = f.distance(dat[2], (x - o_) @ ax).min() - d / 2
                if g >= 0:
                    continue
                if (end, a) not in clear:                    # where the parts themselves already meet, the body does not get to
                    clear[end, a] = not meet(body, at)
                if clear[end, a]:
                    k = out.setdefault(p["name"], [0.0, 0.0, 0.0, float(end), float(end)])
                    k[3:] = min(k[3], end), max(k[4], end)
                    if g < k[0]:
                        k[:3] = float(g), float(a), float(end)
    return sorted((*v, k) for k, v in out.items())


HIPS = "hip roll", "hip pitch", "hip yaw"


def raised(q, pts=4):
    """The hip's loops and the rows between them with all three of its joints turned at once, by q: what each comes nearest to, mm;
    nothing where two parts of the body meet already."""
    body = f.Body()
    q = {**f.REST, "shoulder_roll": 60.0, **q}
    at, t = body.at(q), f.pose(q)
    if meet(body, at):
        return None
    rows = []
    solid = [i for i, p in enumerate(body.parts) if p["cat"] not in ("harness", "loop")]
    for n in HIPS:
        o = LOOPS[n]
        ang, _, lines = shape(o, 16)
        w, d = need(o["bundle"])[:2]
        m = t[(f.TREE.get(o["child"]) or f.SIDE.get(o["child"]))[0]]
        line = lines[int(np.argmin(np.abs(ang - q[o["joint"]])))]
        rows.append((n, np.concatenate([place(o, line, e) for e in np.linspace(d / 2 - w / 2, w / 2 - d / 2, pts)]) @ m[:3, :3].T + m[:3, 3], d))
    for n, link, line, wide, row in bends():
        if link in ("hip_roll", "hip_pitch"):
            w, d = need(row)[:2]
            wide = np.broadcast_to(wide, (len(line) - 1, 3)) / np.linalg.norm(wide, axis=-1, keepdims=True)
            x = np.concatenate([a + (b - a) * u + g * e for a, b, g in zip(line, line[1:], wide) for u in (0, 0.33, 0.67, 1) for e in np.linspace(d / 2 - w / 2, w / 2 - d / 2, pts)[:, None]]).reshape(-1, 3)
            rows.append((n, x @ t[link][:3, :3].T + t[link][:3, 3], d))
    for k, (c, line) in enumerate(pelvis()):
        rows += [("pelvis, %s, cable %d" % (side, k + 1), line[line[:, 0] <= first][::3] * (1, -1 if side == "right" else 1, 1), CABLES[c][1]) for side, first in FROM.items()]
    out = {}
    for n, x, d in rows:
        c = x.mean(0)
        r = np.linalg.norm(x - c, axis=1).max()
        out[n] = min((float(f.distance(body.data[i][2], (x - at[i][0]) @ at[i][1]).min() - d / 2), body.parts[i]["name"]) for i in solid
                     if (body.parts[i]["side"] != "r" or n.startswith("pelvis")) and np.linalg.norm(at[i][0] - c) < r + body.data[i][4] + 40)
    return out


# The clamped rows between two loops whose way is known: link, the loop that ends there, the loop that begins, the row
# The lead of the chest's string (Plone, 2026-12-26): Lapp's OELFLEX HEAT 180 SiF, one core of 10 mm2; its maker's bend: one at an end of
# the core, 3 diameters, else 6. From the fuse's upper bolt through the current sensor, the hole in the chest's right side plate, to the power
# board; two cubics, by their control points, after the lug's 22 mm
LEAD = dict(across=6.6, lug=((95.5, -101.3, 1318.6), (96.3, -101.3, 1340.6)), end=(30.5, -60.0, 1340.2), hole=10.0,
            curve=(((96.3, -101.3, 1340.6), (96.3, -101.3, 1356.3), (80.5, -99.3, 1365.2), (67.8, -97.4, 1361.3)),
                   ((67.8, -97.4, 1361.3), (54.46, -95.41, 1357.2), (30.5, -98.2, 1340.2), (30.5, -69.0, 1340.2))))


RUNS = {"thigh": ("thigh", "hip yaw", "knee", "leg, to the thigh"), "calf": ("shank", "knee", (-6, 146, 290), "leg, past the knee"),       # outside the ankle module's crank, then in to the ankle
        "calf, lower": ("shank", (-6, 146, 290), "ankle pitch", "leg, past the knee")}


def clamp(n, end):
    """Where a loop's clamp stands at rest."""
    o = LOOPS[n]
    return place(o, np.array(o[end][:2], float)[:, None])[0]


def _arc(p, d, e, r, n=5):
    """A quarter turn of radius r from p, heading d, to heading e."""
    a = np.linspace(0, math.pi / 2, n)[:, None]
    return p + r * np.sin(a) * d + r * (1 - np.cos(a)) * e


BEND = 19.5                  # mm: the hand's two cables, bent flat behind the roll module
SPLICE = ((-39.0, 159.5, 1065.3), (-21.0, 183.5, 1081.3))      # where the arm's cables pass into the wrist's thinner ones; its size is assumed


# The leg's row between hip roll's loop and hip pitch's: flat round the rear corner of the hip roll link, below its rod, then on edge
# up and over to the next clamp. Radii of the two bends, mm; how steeply it climbs at the corner's end and halfway, deg; how far out it lies.
CORNER, EDGE, CLIMB, OUT = 35.0, 37.5, (20.0, 22.8), 82.9
JOIN = 2.63                  # deg: from hip pitch's loop the row bends inward by this, at the corner's radius, to hip yaw's


def corner():
    """That row: its middle line, and for each piece the way it is wide in."""
    o, r = LOOPS["hip pitch"], LOOPS["hip roll"]
    t0, tm, t1 = (math.radians(v) for v in (*CLIMB, o["a"][2] - 90))
    x0 = r["plane"] + CORNER
    run = (o["a"][0] - x0 - EDGE * (2 * math.sin(tm) - math.sin(t0) - math.sin(t1))) / math.cos(tm)
    z0 = o["a"][1] - EDGE * (math.cos(t0) + math.cos(t1) - 2 * math.cos(tm)) - run * math.sin(tm)
    al = np.linspace(0, math.pi / 2, 9)
    flat = np.stack([x0 - CORNER * np.cos(al), OUT - CORNER + CORNER * np.sin(al), z0 - math.tan(t0) * CORNER * (math.pi / 2 - al)], 1)
    line = [(r["plane"], r["b"][0], flat[0, 2] - math.tan(t0) * (OUT - CORNER - r["b"][0])), *flat]
    for h0, h1, way in ((t0, tm, 1), (tm, t1, -1)):
        x, _, z = line[-1]
        line += [(x + EDGE * way * (math.sin(h) - math.sin(h0)), OUT, z + EDGE * way * (math.cos(h0) - math.cos(h))) for h in np.linspace(h0, h1, 9)[1 if way < 0 else 8:]]
        if way > 0:
            line.append((line[-1][0] + run * math.cos(tm), OUT, line[-1][2] + run * math.sin(tm)))
    line = np.array(line)
    mid = np.concatenate([[0.0], (al[1:] + al[:-1]) / 2, np.full(len(line) - 10, math.pi / 2)])
    return line + f.HIP, np.cross(np.diff(line, axis=0), np.stack([-np.cos(mid), np.sin(mid), 0 * mid], 1))


# In the pelvis the four cables run two over two, tied, 15 mm square, over the frame from the contactor to the rear, and there each bends
# down into its place in the flat row behind the hip. Knots of the bundle's middle, mm from the hip's joint; the bend at the rear, its
# radius; the last stretch, in which the cables first go apart and then down into the row, and the part of it each takes; each cable, its
# place in the bundle (across, up) and in the row.
OVER = dict(x=(-58.3, -44, -22, 2, 24, 48), y=(-66.4, -66.6, -68.6, -60.8, -52.1, -49.6), z=(107.5, 108.7, 107.5, 100.5, 92.1, 87.3), r=38.7, spread=63.6, part=0.8,
            row=((C, -4.0, -6.6, -9.75), (P4, -2.3, 2.1, -2.75), (S5, 5.2, 2.9, 4.25), (C, 4.5, -5.5, 9.75)))
FROM = {"left": 48.0, "right": 34.0}     # mm: where the drawn part begins; the pre-charge resistor stands before the right one, and its way past it to the contactor is not known


def smooth(k, v, x):
    """A cubic through the knots, level at both ends."""
    k, v = np.array(k, float), np.array(v, float)
    h, n = np.diff(k), len(k)
    m, r = np.eye(n), np.zeros(n)
    for i in range(1, n - 1):
        m[i, i - 1:i + 2] = 1 / h[i - 1], 2 / h[i - 1] + 2 / h[i], 1 / h[i]
        r[i] = 3 * ((v[i] - v[i - 1]) / h[i - 1] ** 2 + (v[i + 1] - v[i]) / h[i] ** 2)
    g = np.linalg.solve(m, r)
    i = np.clip(np.searchsorted(k, x, side="right") - 1, 0, n - 2)
    t = (x - k[i]) / h[i]
    return v[i] * (1 + 2 * t) * (1 - t) ** 2 + v[i + 1] * t * t * (3 - 2 * t) + h[i] * (g[i] * t * (1 - t) ** 2 - g[i + 1] * t * t * (1 - t))


def pelvis(n=281, cut=True):
    """The four cables over the pelvis on the left: each one's core count, and its middle line from the contactor to hip roll's loop."""
    a, plane, r = LOOPS["hip roll"]["a"], LOOPS["hip roll"]["plane"], OVER["r"]
    x = np.linspace(OVER["x"][-1], OVER["x"][0], 170)
    y, z = (smooth(OVER["x"], OVER[k], x) for k in "yz")
    al, fall = np.linspace(0, math.pi / 2, 50)[1:], np.linspace(0, 1, 30)[1:]
    line = np.concatenate([np.stack([x, y, z], 1), np.stack([x[-1] - r * np.sin(al), 0 * al + y[-1], z[-1] - r * (1 - np.cos(al))], 1),
                           np.stack([0 * fall + plane, 0 * fall + y[-1], z[-1] - r - (z[-1] - r - a[1]) * fall], 1)])
    at = np.concatenate([[0.0], np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()])
    s = np.linspace(0, at[-1], n)
    line = np.stack([np.interp(s, at, line[:, i]) for i in range(3)], 1)
    go = np.gradient(line, axis=0)
    go /= np.linalg.norm(go, axis=1)[:, None]
    side = np.array([0, 1.0, 0]) - go[:, 1:2] * go
    side /= np.linalg.norm(side, axis=1)[:, None]
    top = np.cross(side, go)
    u = (s - s[-1]) / OVER["spread"] + 1
    ease = lambda v: np.where(v < 0.5, 2 * np.clip(v, 0, 1) ** 2, 1 - 2 * (1 - np.clip(v, 0, 1)) ** 2)[:, None]
    out, down = ease(u / OVER["part"]), ease((u - 1) / OVER["part"] + 1)         # so that no cable passes through another
    for c, across, up, row in OVER["row"]:
        q = line + side * (across * (1 - out) + (a[0] + row - y[-1]) * out) + top * up * (1 - down) + f.HIP
        yield c, q[(q[:, 0] < -80) & (q[:, 2] <= 983.3)] if c == P4 and cut else q         # the power cable ends under the bars (bars.py)


def bundle():
    """How near the pelvis' cables come to each other, mm, and the least radius of each against what its maker asks where it does not move often."""
    rows = [(CABLES[c][1], CABLES[c][4], q) for c, q in pelvis()]
    gap = min(np.linalg.norm(a[2][:, None] - b[2][None], axis=2).min() - (a[0] + b[0]) / 2 for i, a in enumerate(rows) for b in rows[:i])
    rad = []
    for d, k, q in rows:
        ds = np.linalg.norm(np.gradient(q, axis=0), axis=1)[:, None]
        bent = np.linalg.norm(np.gradient(np.gradient(q, axis=0) / ds, axis=0) / ds, axis=1)
        rad.append("%.0f of %.0f" % (1 / np.convolve(bent, np.ones(5) / 5, "same")[4:-4].max(), k * d))
    return gap, ", ".join(rad)


def lead(n=39):
    """The middle line of the chest string's lead, from its lug to the power board, and its least radius."""
    t = np.linspace(0, 1, n + 1)[:, None]
    p = [(1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d for a, b, c, d in np.array(LEAD["curve"])]
    x = np.concatenate([p[0], p[1][1:], [LEAD["end"]]])
    # the radius from the curves' own derivatives, their ends too: circles through the sampled points missed the tightest place, at a curve's end
    t, side, r = np.linspace(0, 1, 2001)[:, None], lambda q: np.linalg.norm(q, axis=1), []
    for a, b, c, d in np.array(LEAD["curve"]):
        v = 3 * ((1 - t) ** 2 * (b - a) + 2 * t * (1 - t) * (c - b) + t ** 2 * (d - c))
        w = 6 * ((1 - t) * (c - 2 * b + a) + t * (d - 2 * c + b))
        r.append((side(v) ** 3 / np.maximum(side(np.cross(v, w)), 1e-9)).min())
    return x, float(min(r))


def cables():
    """The pelvis' cables as short round pieces, for the frame: name, ends, radius."""
    for side, first in FROM.items():
        for k, (c, line) in enumerate(pelvis()):
            line = line[line[:, 0] <= first][::-1][::14][::-1]
            for i, (a, b) in enumerate(zip(line, line[1:])):
                m = (1, -1 if side == "right" else 1, 1)
                yield "harness, pelvis %s, cable %d, %d" % (side, k + 1, i + 1), tuple(map(float, a * m)), tuple(map(float, b * m)), CABLES[c][1] / 2


def bends():
    """The ways between two loops, clamped, so that they do not bend: name, link, the row's middle line, the way it is wide in, the row."""
    o = LOOPS["hip pitch"]
    line, wide = corner()
    yield "hip roll to hip pitch", "hip_roll", line, wide, o["bundle"]
    a = np.radians(np.linspace(0, JOIN, 5))
    z = o["b"][1] - CORNER * a * math.tan(math.radians(90 + o["b"][2]))
    yield "hip pitch to hip yaw", "hip_pitch", np.stack([o["b"][0] - CORNER * np.sin(a), o["plane"] - f.HIP[1] - CORNER * (1 - np.cos(a)), z], 1) + f.HIP, (0.0, 0.0, 1.0), o["bundle"]
    y, p, r = (LOOPS[n] for n in ("wrist yaw", "wrist pitch", "wrist roll"))
    g = y["a"][0] / y["r"] + math.radians(y["side"])
    to = np.array([y["at"][0] + y["r"] * math.cos(g), y["at"][1] + y["r"] * math.sin(g), y["at"][2] + y["a"][1]])
    yield "splice to wrist yaw", "forearm", np.array([to + np.array([-math.sin(g), math.cos(g), 0]) * (SPLICE[0][1] - to[1]) / math.cos(g), to]), (0.0, 0.0, 1.0), y["bundle"]
    h = math.radians(p["b"][2] - 90)
    d = np.array([math.cos(h), 0.0, math.sin(h)])
    at = np.array([p["b"][0], p["plane"], p["at"][2] + p["b"][1]])
    yield "bend behind the wrist", "wrist_pitch", _arc(at, d, np.array([0, 1.0, 0]), BEND), (-d[2], 0.0, d[0]), r["bundle"]


def drawn(pieces=7):
    """Every loop and row at rest as flat pieces: name, link, ends, width, thickness, the direction it is thin in, whether it is a loop."""
    for n, (link, a, b, row) in RUNS.items():
        a, b = clamp(a, "b") if isinstance(a, str) else np.array(a, float), clamp(b, "a") if isinstance(b, str) else np.array(b, float)
        yield "harness, " + n, link, tuple(map(float, a)), tuple(map(float, b)), *need(row)[:2], (1.0, 0.0, 0.0) if link == "pelvis" else (0.0, 1.0, 0.0), False
    for n, link, line, wide, row in bends():
        for i, (a, b, w) in enumerate(zip(line, line[1:], np.cross(np.diff(line, axis=0), wide))):
            yield "harness, %s %d" % (n, i + 1), link, tuple(map(float, a)), tuple(map(float, b)), *need(row)[:2], tuple(map(float, w)), False
    for n, o in LOOPS.items():
        if "order" in o:                     # shoulder.py draws the arm's, cable by cable
            continue
        ang, _, lines = shape(o, 13)
        p = place(o, lines[int(np.argmin(np.abs(ang)))])
        p = p[np.linspace(0, len(p) - 1, pieces + 1).round().astype(int)]
        w, t = need(o["bundle"])[:2]
        par = (f.TREE.get(o["child"]) or f.SIDE.get(o["child"]))[0]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            m = (a + b) / 2 - o["at"]
            thin = (m[0], m[1], 0.0) if "r" in o else (0.0, 1.0, 0.0) if o["axis"] == "y" else (1.0, 0.0, 0.0)
            yield "loop, %s %d" % (n, i + 1), par, tuple(map(float, a)), tuple(map(float, b)), w, t, tuple(map(float, thin)), True


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[1]).parse_args()
    print("what a core carries            mm2   allowed at 50 C, steady | over 1 s, warms | at the peak, lost there and back")
    bad = 0
    for n, (c, steady, one, top, cores, way) in LOADS.items():
        a = float(CABLES[c][0].split("x")[1].split(",")[0])
        ohm = OHM.get(c, RHO / a)
        most = AMPS[a] * HOT * (FOUR if cores > 3 else 1) if a in AMPS else THIN[a]
        print("  %-34s %4.2f  %5.1f A, asked %5.1f | %5.1f A, %4.1f K | %5.1f A, %4.2f V%s" % (n, a, most, steady, one, one ** 2 * ohm / a / HEAT, top, 2 * top * way * ohm, "" if steady <= most else "   over"))
    a, b, m = 18.9, 12.7, AMPS[2.5] * HOT * FOUR
    print("  the leg's cable as a whole gives off %.0f%% of the heat it may (%.1f A in two cores, %.1f in two)" % (100 * (a * a + b * b) / 2 / m ** 2, a, b))
    print("rows of cables                  wide  thick  least radius: moving all the time, now and then")
    for n in BUNDLES:
        print("  %-28s %5.1f  %4.1f  %4.0f %4.0f mm   %.2f kg/m" % (n, *need(n), sum(CABLES[c][2] for c in BUNDLES[n]) / 1000))
    print("loops                 length  least radius walking / asked, anywhere / asked   nearest part, at")
    with cf.ProcessPoolExecutor(12) as pool:
        for n, t, touch in pool.map(_loop, LOOPS):
            print(t)
            bad += touch
        print("each loop over its travel, a joint next to it through the whole of its own: what it cuts while the parts are clear of each other")
        todo = [(n, j) for n in LOOPS for j in beside(n)]
        cuts = dict(zip(todo, pool.map(swept, *zip(*todo))))
        for n in LOOPS:
            print("  %-20s %s" % (n, ", ".join(beside(n)) + ": " + ("" if any(cuts[n, j] for j in beside(n)) else "clear")))
            for j in beside(n):
                for g, a, end, lo, hi, who in cuts[n, j]:
                    print("      %5.1f mm into %s, at %.0f deg with %s at %.0f; from %.0f to %.0f of it" % (-g, who, a, j, end, lo, hi))
        print("the hip's three joints turned at once: the nearest to anything")
        grid = [dict(hip_roll=float(r), hip_pitch=float(p_), hip_yaw=float(y)) for r in range(-30, 46, 15) for p_ in range(-120, 51, 10) for y in (-45, 0, 45)]
        found = [(q, x) for q, x in zip(grid, pool.map(raised, grid, chunksize=4)) if x]
        print("  %d of %d postures are clear of the body itself" % (len(found), len(grid)))
        print("  the pelvis' four cables: %.1f mm between the nearest two; least radius, of what each asks: %s" % bundle())
        bad += bundle()[0] < -0.2
        for n in found[0][1]:
            q, (g, who) = min(((q, x[n]) for q, x in found), key=lambda v: v[1][0])
            print("  %-24s %5.1f mm, %s, at roll %.0f, pitch %.0f, yaw %.0f" % (n, g, who, *q.values()))
            bad += g < 0
        print("all loops at once, bent as in a posture: the nearest to anything")
        body = f.Body()
        for n, q in {"standing": f.REST, **f.POSTURES}.items():
            d, who, loop = posed(q, body)
            print("  %-32s %5.1f mm, %s / %s" % (n, d, loop, who))
            bad += d < 0
    kg = sum((2 if f.SIDE.get(o["child"]) and o["joint"] != "hip_roll" else 1) * o["L"] / 1e6 * sum(CABLES[c][2] for c in BUNDLES[o["bundle"]]) for o in LOOPS.values())
    x, r = lead()
    print("the chest string's lead: %.0f mm from lug to board, least radius %.0f of %.0f mm" % (np.linalg.norm(np.diff(x, axis=0), axis=1).sum(), r, 3 * LEAD["across"]))
    bad += r < 3 * LEAD["across"]
    print("the loops' cables alone: %.2f kg" % kg)
    print("the waist's ten cables, through trunk yaw among the rest: waist.py, their cores in the chest: cores.py; the neck's ten, through both its joints: neck.py; the arm's three, whole: shoulder.py")
    return bad


def _loop(n):
    o = LOOPS[n]
    sh = bent(o, 25)
    r = need(o["bundle"])[2:]
    if "order" in o:
        got, asked = each(o, sh)
        d, who, at = near(o, sh, f.Body())
        return n, "  %-20s %4d   each cable by itself, %s of %s   %4.1f mm, %s, %.0f deg" % (n, o["L"], "/".join("%.1f" % v for v in got), "/".join("%.0f" % v for v in asked), d, who, at), int(d < 0 or (got < asked).any())
    lo, hi = WALK[o["joint"]]
    walk = sh[1][(sh[0] >= lo) & (sh[0] <= hi)].min()
    ok = np.concatenate([sh[0][sh[1] >= r[1] - 0.5], [math.nan]])
    d, who, at = near(o, sh, f.Body())
    out = "" if sh[1].min() >= r[1] - 0.5 else "; kept from %.0f to %.0f of %d..%d deg" % (np.nanmin(ok), np.nanmax(ok), *f.LIMITS[o["joint"]])
    return n, "  %-20s %4d   %3.0f /%3.0f  %3.0f /%3.0f   %4.1f mm, %s, %.0f deg%s" % (n, o["L"], walk, r[0], sh[1].min(), r[1], d, who, at, out), int(d < 0)


if __name__ == "__main__":
    sys.exit(int(main() > 0))
