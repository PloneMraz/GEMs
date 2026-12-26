#!/usr/bin/env python3
"""The arm's three cables of GEMs-v0, from the chest's power board and CAN bridges to the splice in the forearm, in one drawn way.

    python3 shoulder.py         each cable's tightest bend, clamped and in the loops, and what the whole way comes nearest to over the
                                postures of the shoulder and the elbow, on both sides

At shoulder pitch the cables roll: they lie flat round the module's barrel, one run held by the chest, the other by the shoulder link, and
the U between the two travels half as far as the arm turns. From the barrel's top they leave forward, hang in shoulder roll's loop
before the joint, go round the upper arm's front to its outer side, hang in shoulder yaw's and the elbow's loops, which wires.py bends,
and end at the splice. In the chest the right arm's two power cables cross to the left, where the board's edge is free: on the right the
battery management's current sensor stands there. Two guides hold the U. Weight, set, friction and twist are left out. Needs numpy.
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
import neck
import wires as w

ROW = w.BUNDLES["arm"]                                       # motors, the hand's 24 V, two lines of CAN
CARRY = "motors", "the hand", "CAN"
D = np.array([w.CABLES[c][1] for c in ROW])
ASK = np.array([w.CABLES[c][1] * w.CABLES[c][3] for c in ROW])

# Round shoulder pitch's barrel. Angles go from straight down through the front, deg; radii of the three middle lines; where across the
# body each run lies, the chest's and the arm's; where the chest's run leaves the barrel, left and right; where the arm's does, the arm hanging.
AXIS = f.SHOULDER[2]
BARREL = 62.3 + D / 2
CHEST, ARM = (71.7, 76.6, 80.9), (136.9, 132.0, 127.8)
LEAVE, OFF = {"left": 150.0, "right": 160.0}, 155.0
FOOT = 337.0                 # the U's foot with the arm raised to the back, -180 deg

# The clamped ways, by their curves' control points at rest, mm: name, link, the three cables
WAYS = (
    ("off the barrel", "shoulder", (
        ((27.41, 136.90, 1463.77), (29.48, 136.90, 1462.81), (33.09, 137.32, 1460.85), (37.05, 138.61, 1458.11), (40.41, 140.58, 1455.09), (42.80, 142.63, 1452.50), (44.74, 144.97, 1449.86), (46.36, 147.90, 1446.84), (47.20, 150.81, 1444.18), (47.40, 153.14, 1441.86), (47.40, 154.96, 1440.46)),
        ((27.28, 132.00, 1463.50), (29.56, 132.00, 1462.44), (33.06, 132.20, 1460.09), (36.80, 133.43, 1456.91), (40.12, 135.59, 1453.23), (42.79, 138.54, 1449.26), (44.80, 141.33, 1445.63), (45.87, 144.29, 1442.86), (46.74, 146.14, 1440.98), (47.40, 150.04, 1438.19), (47.40, 152.03, 1436.66)),
        ((27.13, 127.80, 1463.18), (29.58, 127.80, 1462.04), (32.66, 127.45, 1459.68), (37.34, 128.88, 1455.39), (40.16, 131.55, 1450.87), (42.21, 134.83, 1446.66), (44.21, 137.59, 1442.47), (45.95, 140.40, 1439.25), (47.04, 144.16, 1436.40), (47.40, 147.35, 1435.02), (47.40, 149.49, 1433.37)),
    )),
    ("round the upper arm", "arm_roll", (
        ((47.40, 165.68, 1302.82), (47.40, 169.62, 1301.08), (46.75, 177.25, 1299.45), (42.92, 186.89, 1299.55), (36.61, 195.35, 1303.29), (29.66, 200.72, 1308.17), (24.69, 204.15, 1311.81), (18.43, 207.90, 1315.86), (13.37, 210.55, 1319.87), (7.91, 212.03, 1321.95), (4.38, 212.39, 1324.40)),
        ((47.40, 163.74, 1298.43), (47.40, 167.88, 1296.60), (45.25, 174.77, 1294.03), (41.01, 184.27, 1294.64), (33.37, 191.39, 1299.27), (28.15, 196.37, 1302.65), (21.70, 201.78, 1306.72), (15.42, 206.71, 1310.92), (10.43, 210.12, 1313.86), (5.39, 212.44, 1317.88), (1.66, 212.59, 1320.45)),
        ((47.40, 162.06, 1294.64), (47.40, 166.37, 1292.73), (44.79, 171.72, 1288.97), (39.43, 183.58, 1290.05), (33.06, 189.24, 1294.54), (26.04, 195.94, 1298.48), (19.85, 200.97, 1301.94), (14.05, 205.87, 1305.99), (7.14, 211.01, 1308.77), (3.18, 212.68, 1314.36), (-0.70, 212.61, 1317.04)),
    )),
    ("along the upper arm", "upper_arm", (
        ((7.49, 211.96, 1256.87), (8.93, 211.70, 1255.40), (11.01, 211.40, 1252.77), (12.52, 211.43, 1250.28), (13.64, 211.45, 1248.34), (15.12, 211.56, 1245.42), (16.33, 211.74, 1242.35), (16.93, 211.82, 1240.53), (17.72, 211.97, 1238.21), (18.34, 212.01, 1234.99), (18.49, 212.01, 1232.92)),
        ((10.81, 211.23, 1260.26), (12.40, 210.81, 1258.61), (15.61, 210.54, 1255.62), (17.57, 210.68, 1252.92), (18.98, 210.77, 1250.89), (20.70, 211.01, 1247.74), (21.86, 211.32, 1244.39), (22.23, 211.47, 1242.60), (22.90, 211.70, 1239.98), (23.11, 212.01, 1235.60), (23.28, 212.01, 1233.26)),
        ((13.62, 210.39, 1263.20), (15.34, 209.80, 1261.38), (18.05, 209.28, 1259.70), (21.75, 209.37, 1255.60), (23.30, 209.71, 1253.12), (25.52, 210.27, 1249.44), (26.61, 210.79, 1246.02), (27.22, 211.10, 1243.58), (27.77, 211.72, 1238.95), (27.23, 212.01, 1236.13), (27.42, 212.01, 1233.56)),
    )),
    ("to the splice", "forearm", (
        ((-39.65, 212.01, 1112.16), (-40.92, 212.01, 1108.67), (-42.09, 212.63, 1104.95), (-42.78, 213.26, 1098.55), (-41.89, 212.35, 1090.50), (-40.30, 209.81, 1083.78), (-38.63, 205.94, 1078.17), (-36.58, 200.37, 1073.23), (-35.23, 193.53, 1069.96), (-34.40, 187.21, 1069.00), (-34.40, 183.50, 1069.00)),
        ((-35.14, 212.01, 1110.52), (-36.38, 212.01, 1107.12), (-37.56, 210.87, 1101.34), (-36.49, 209.83, 1095.31), (-35.85, 208.96, 1091.67), (-34.27, 207.38, 1085.47), (-32.38, 204.58, 1079.67), (-30.81, 199.58, 1073.98), (-29.54, 193.17, 1070.41), (-29.60, 187.12, 1069.00), (-29.60, 183.50, 1069.00)),
        ((-31.24, 212.01, 1109.10), (-32.45, 212.01, 1105.77), (-32.83, 211.88, 1099.93), (-31.78, 209.72, 1094.43), (-30.70, 207.95, 1089.78), (-29.15, 205.47, 1084.49), (-27.51, 202.68, 1079.73), (-25.75, 198.83, 1074.18), (-24.61, 192.34, 1070.40), (-25.40, 187.04, 1069.00), (-25.40, 183.50, 1069.00)),
    )),
)
# From the barrel into the chest: side, which cable, control points
FEED = (
    ("left", 0, ((32.42, 71.70, 1461.16), (35.94, 71.70, 1459.13), (61.94, 73.36, 1444.78), (69.27, 81.01, 1433.11), (73.03, 82.30, 1423.47), (74.64, 81.88, 1417.23), (75.60, 80.70, 1410.43), (75.38, 76.48, 1399.29), (73.89, 73.26, 1388.56), (74.39, 71.44, 1376.53), (74.87, 68.78, 1365.47), (75.79, 65.12, 1354.20), (76.00, 63.60, 1346.06), (76.00, 63.60, 1342.00))),
    ("left", 1, ((32.27, 76.60, 1460.90), (35.84, 76.60, 1458.84), (51.26, 77.71, 1451.98), (58.05, 81.76, 1443.14), (63.58, 80.71, 1431.49), (64.31, 78.03, 1422.28), (66.58, 74.55, 1411.02), (68.91, 71.73, 1400.46), (71.66, 68.85, 1389.42), (74.75, 66.11, 1378.42), (78.37, 64.42, 1366.32), (80.85, 63.68, 1354.37), (81.30, 63.60, 1346.12), (81.30, 63.60, 1342.00))),
    ("right", 0, ((22.18, -71.70, 1465.94), (29.54, -71.70, 1463.26), (56.60, -77.47, 1456.50), (73.84, -65.80, 1448.32), (83.79, -49.50, 1444.35), (80.86, -19.73, 1441.63), (76.35, 0.81, 1441.33), (72.43, 22.73, 1437.81), (67.07, 42.26, 1432.53), (64.93, 65.14, 1416.29), (63.85, 68.03, 1387.97), (64.70, 67.06, 1365.14), (64.90, 63.60, 1349.83), (64.90, 63.60, 1342.00))),
    ("right", 1, ((22.08, -76.60, 1465.66), (29.49, -76.60, 1462.96), (42.09, -80.30, 1465.37), (69.56, -71.82, 1460.37), (75.86, -38.54, 1449.27), (71.56, -20.93, 1445.46), (70.04, 3.90, 1439.77), (70.89, 22.79, 1430.93), (72.61, 53.41, 1426.81), (69.84, 67.85, 1407.27), (68.72, 63.14, 1381.99), (69.64, 63.80, 1363.38), (70.20, 63.60, 1349.89), (70.20, 63.60, 1342.00))),
    ("left", 2, ((32.10, 80.90, 1460.60), (37.70, 80.90, 1457.36), (52.40, 84.16, 1454.88), (71.19, 72.53, 1446.66), (76.67, 59.21, 1435.87), (87.36, 46.77, 1426.17), (96.25, 35.77, 1417.77), (106.20, 24.38, 1409.18), (115.24, 13.78, 1401.21), (124.96, 2.41, 1392.77), (131.24, -7.77, 1383.49), (131.20, -21.45, 1367.70), (131.50, -26.80, 1356.47), (131.50, -26.80, 1350.00))),
    ("right", 2, ((21.96, -80.90, 1465.33), (27.03, -80.90, 1463.48), (43.44, -83.16, 1461.42), (54.74, -81.90, 1451.31), (63.75, -73.16, 1442.25), (75.22, -66.53, 1432.37), (85.74, -60.59, 1423.83), (97.58, -54.60, 1414.51), (108.94, -48.72, 1405.55), (120.29, -42.95, 1396.61), (131.59, -36.13, 1385.41), (131.33, -30.61, 1367.04), (131.50, -32.20, 1355.40), (131.50, -32.20, 1350.00))),
)
KF = np.r_[[0.0] * 3, np.linspace(0, 1, 12), [1.0] * 3]      # the knots of the chest's curves, of degree 3
LOOPS = "shoulder roll", "shoulder yaw", "elbow"

# The guides: a shroud over each run, 1.5 mm thick, and under the arm's run, which lies beyond the barrel's end, a drum on three spokes
# from the shoulder link's hub. Inner radius, thickness; across the body from and to; the arm's from which angle to which on its own link.
SHROUD, DRUM = (68.0, 1.5), (60.6, 1.4)
OVER, OUTER, ROUND = (69.6, 103.0), (125.0, 140.5), (157.0, 292.0)
SPOKES = 190.0, 225.0, 260.0


# The U between two parallel strands: least bending, so its two sides are h apart and its tip reaches over; from its foot, for h = EY[-1]
_T = np.linspace(0, math.pi, 801)
_M = (_T[1:] + _T[:-1]) / 2
EX, EY = (np.concatenate([[0.0], (g(_M) * np.diff(_T) / np.sqrt(np.sin(_M))).cumsum()]) for g in (np.cos, np.sin))


def rolled(i, pitch, start):
    """Cable i round the barrel, in the chest's own axes, from where it leaves toward the board, over the U, to where the arm's run leaves."""
    r, run, end = BARREL[i], (ARM[i] - CHEST[i]) / EY[-1], OFF - pitch
    foot = (end + FOOT * 2 - (OFF + 180)) / 2
    there, back = np.arange(start, foot, 3.0), np.arange(foot, end, -3.0)[1:]
    a = np.radians(np.concatenate([there, foot + np.degrees(EX[::16] * run / r), back, [end]]))
    y = np.concatenate([np.full(len(there), CHEST[i]), CHEST[i] + EY[::16] * run, np.full(len(back) + 1, ARM[i])])
    return np.stack([r * np.sin(a), y, AXIS - r * np.cos(a)], 1)


def tightest(i):
    """The U's least radius, at its tip."""
    return (ARM[i] - CHEST[i]) / EY[-1]


def curve(c, k=0, n=61):
    c = np.array(c)
    deg, knots = (4, neck.KNOTS) if len(c) == neck.NC else (3, KF)
    return neck.basis(np.linspace(0, 1, n), k, deg, knots) @ c


def radius(c, n=2001):
    v, a = curve(c, 1, n), curve(c, 2, n)
    return float((np.linalg.norm(v, axis=1) ** 3 / np.maximum(np.linalg.norm(np.cross(v, a), axis=1), 1e-9)).min())


_BENT = {}


def loop(name, i, deg):
    """Cable i in one of the arm's loops, the joint at deg, where the loop's parent stands at rest."""
    o = w.LOOPS[name]
    if name not in _BENT:
        _BENT[name] = w.shape(o, 49)
    ang, _, lines = _BENT[name]
    j = int(np.clip(np.searchsorted(ang, deg), 1, len(ang) - 1))
    u = (deg - ang[j - 1]) / (ang[j] - ang[j - 1])
    return w.place(o, lines[j - 1] * (1 - u) + lines[j] * u, w.offsets("arm")[i] * o["order"])


PARTS = "the U", "off the barrel", "shoulder roll's loop", "round the upper arm", "shoulder yaw's loop", "along the upper arm", "the elbow's loop", "to the splice"


def arm(q, start=LEAVE["left"]):
    """The left arm's three cables in the posture q: for each, its eight stretches and their links, the points still in the links' own places at rest."""
    p = {**f.REST, **q}
    bent = [[loop(n, i, p.get(w.LOOPS[n]["joint"], 0.0)) for n in LOOPS] for i in range(3)]
    fixed = [[curve(c[i]) for _, _, c in WAYS] for i in range(3)]
    links = "torso", "shoulder", "shoulder", "arm_roll", "arm_roll", "upper_arm", "upper_arm", "forearm"
    return [list(zip(links, (rolled(i, p.get("shoulder_pitch", 0.0), start), a, x, b, y, c, z, d))) for i, ((a, b, c, d), (x, y, z)) in enumerate(zip(fixed, bent))]


def guides():
    """The two guides as flat pieces of 9 deg, the chest's on both sides, the arm's on the left: name, link, ends, width, thickness, the way they are thin in."""
    def ring(name, link, side, r, t, y, a, b):
        g = np.radians(np.linspace(a, b, math.ceil((b - a) / 9.0) + 1))
        for j, (u, v) in enumerate(zip(g, g[1:])):
            p, q = (((r + t / 2) * math.sin(k), side * (y[0] + y[1]) / 2, AXIS - (r + t / 2) * math.cos(k)) for k in (u, v))
            yield "cable guide, %s, %d" % (name, j + 1), link, p, q, y[1] - y[0], t, (math.sin((u + v) / 2), 0.0, -math.cos((u + v) / 2))
    yield from ring("chest, left", "torso", 1, *SHROUD, OVER, LEAVE["left"], FOOT + 1)
    yield from ring("chest, right", "torso", -1, *SHROUD, OVER, LEAVE["right"], FOOT + 1)
    yield from ring("arm, shroud", "shoulder", 1, *SHROUD, OUTER, *ROUND)
    yield from ring("arm, drum", "shoulder", 1, *DRUM, OUTER, *ROUND)
    for a in SPOKES:
        g = math.radians(a)
        p, q = ((r * math.sin(g), 132.6, AXIS - r * math.cos(g)) for r in (23.1, 60.3))
        yield "cable guide, arm, spoke at %.0f" % a, "shoulder", p, q, 12.0, 3.0, (0.0, 1.0, 0.0)


def pieces():
    """The cables at rest as short round pieces, the chest's on both sides, the arm's on the left: name, link, ends, radius, whether it moves, type."""
    import waist
    for side, i, c in FEED:
        yield from _cut("harness, %s arm's cables in the chest, %s" % (side, CARRY[i]), "torso", waist.thinned(curve(c, 0, 121), 0.3), i, False)
    for i in range(3):
        for side, start in LEAVE.items():
            yield from _cut("loop, shoulder pitch, %s, %s" % (side, CARRY[i]), "torso", waist.thinned(rolled(i, 0.0, start)) * (1, 1 if side == "left" else -1, 1), i, True)
        rest = arm({"shoulder_roll": 0.0})[i]
        for name, (link, x), (_, before) in zip(PARTS[1:], rest[1:], rest):
            moves, x = "loop" in name, np.concatenate([before[-1:], x])
            yield from _cut("%s, %s" % ("loop, " + LOOPS[("shoulder roll's loop", "shoulder yaw's loop", "the elbow's loop").index(name)] if moves else "harness, arm, " + name, CARRY[i]), link, waist.thinned(x), i, moves)


def _cut(name, link, x, i, moves):
    for j, (p, q) in enumerate(zip(x, x[1:])):
        yield "%s, %d" % (name, j + 1), link, tuple(map(float, p)), tuple(map(float, q)), D[i] / 2, moves, ROW[i]


# -- the check ---------------------------------------------------------------------------
STATE = {}


def scene():
    """The body, which of its parts the cables are held against, and the chest's cables, once for each process."""
    if not STATE:
        b = f.Body()
        own = lambda p: p["name"].startswith(("harness, arm, ", "loop, shoulder", "loop, elbow", "harness, left arm", "harness, right arm"))
        rows = ("harness, thigh", "harness, calf", "harness, pelvis", "loop, hip", "loop, knee", "loop, ankle", "loop, wrist", "harness, hip", "harness, bend behind the wrist", "harness, splice to wrist yaw")
        use = [i for i, p in enumerate(b.parts) if not own(p) and not p["name"].startswith(rows) and not (p["cat"] == "harness" and p.get("note")
               and "chest string" not in p["name"]) and p["link"] not in ("foot", "ankle", "shank")]
        x = [curve(c, 0, 121)[::2] for _, _, c in FEED]
        STATE.update(body=b, use=use, feed=np.concatenate(x), of=np.repeat(np.arange(len(FEED)), [len(v) for v in x]), thick=np.array([D[i] for _, i, _ in FEED]))
    return STATE


def posture(q):
    """What the arm's and the chest's cables come nearest to in the posture q, both arms alike: distance, what, which cable, the part;
    nothing where the body meets itself already."""
    s = scene()
    b, feed, of, thick = s["body"], s["feed"], s["of"], s["thick"]
    at, t, out, rows, own = b.at({**f.REST, **q}), f.pose({**f.REST, **q}), [], [], []
    for i, c in enumerate(arm(q)):
        for k, (link, x) in enumerate(c):
            x = x[::2] if "loop" in PARTS[k] else x
            rows.append(x @ t[link][:3, :3].T + t[link][:3, 3])
            own += [(i, k)] * len(x)
    left, own = np.concatenate(rows), np.array(own)
    half, ft = D[own[:, 0]] / 2, thick[of] / 2
    name = lambda n: "%s, %s" % (FEED[n][0] + " arm in the chest", CARRY[FEED[n][1]])
    for i in s["use"]:
        p, (c, r), (_, _, shape, _, far) = b.parts[i], at[i], b.data[i]
        for side, m in (("left", 1), ("right", -1)):
            if p["side"] == ("r" if m > 0 else "l"):
                continue
            x = left * (1, m, 1)
            n = np.linalg.norm(x - c, axis=1) < far + 10
            if n.any():
                g = f.distance(shape, (x[n] - c) @ r) - half[n]
                if p["name"].startswith("shoulder pitch") or p["name"].startswith("cable guide"):          # the U lies on the barrel and between its guides, 0.3 mm free
                    g = np.where(own[n][:, 1] == 0, np.maximum(g, 0.3), g)
                j = int(g.argmin())
                out.append((float(g[j]), "%s arm, %s" % (side, PARTS[own[n][j][1]]), CARRY[own[n][j][0]], p["name"]))
        n = np.linalg.norm(feed - c, axis=1) < far + 10
        if n.any():
            g = f.distance(shape, (feed[n] - c) @ r) - ft[n]
            j = int(g.argmin())
            out.append((float(g[j]), name(of[n][j]), "", p["name"]))
    y, o, h = left[::2], own[::2], half[::2]
    g = np.linalg.norm(y[:, None] - y[None], axis=2) - h[:, None] - h[None]
    g[np.abs(o[:, 1][:, None] - o[:, 1][None]) < 2] = 99                  # the next stretch leads on from this one
    i, j = np.unravel_index(g.argmin(), g.shape)
    out.append((float(g[i, j]), "arm, " + PARTS[o[i][1]], CARRY[o[i][0]], "cable, " + PARTS[o[j][1]]))
    for side, m in (("left", 1), ("right", -1)):
        x = y * (1, m, 1)
        g = np.linalg.norm(x[:, None] - feed[None], axis=2) - h[:, None] - ft[None]
        g[(o[:, 1] == 0)[:, None] & np.array([FEED[n][0] == side for n in of])[None] & (np.linalg.norm(x[:, None] - feed[None], axis=2) < 25)] = 99      # where one leads on to the other
        i, j = np.unravel_index(g.argmin(), g.shape)
        out.append((float(g[i, j]), "%s arm, %s" % (side, PARTS[o[i][1]]), CARRY[o[i][0]], "cable, " + name(of[j])))
    out = [v for v in out if v[0] < 3]
    if out and min(out)[0] < 0:
        solid = [i for i, p in enumerate(b.parts) if p["cat"] != "tray"]
        if w.meet(f.Body([b.parts[i] for i in solid]), [at[i] for i in solid]):
            return q, None
    return q, out


def postures():
    return [dict(shoulder_pitch=float(p), shoulder_roll=float(r), shoulder_yaw=float(y), elbow=float(e)) for p in (-180, -155, -130, -105, -80, -55, -30, -5, 20, 45, 70)
            for r in (f.ROLL[0], 0, 7, 30, 60, 90, 130, f.ROLL[1]) for y in (-90, 0, 90) for e in (-150, -75, 0, 30, 50)]


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    bad = 0
    print("least radius / asked, mm      " + "   ".join("%-10s" % c for c in CARRY))
    rows = [("the U round the barrel", [tightest(i) for i in range(3)])] + [("clamped, " + n, [radius(x) for x in c]) for n, _, c in WAYS]
    rows += [("loop, " + n, w.each(w.LOOPS[n], w.bent(w.LOOPS[n], 25))[0]) for n in LOOPS]
    rows += [("clamped, %s arm in the chest" % s, [radius(next(c for a, k, c in FEED if (a, k) == (s, i))) for i in range(3)]) for s in LEAVE]
    for n, r in rows:
        print("  %-28s" % n + "   ".join("%4.1f /%3.0f " % v for v in zip(r, ASK)))
        bad += (np.array(r) < ASK).any()
    got = arm({"shoulder_roll": 0.0})
    join = max(np.linalg.norm(a[1][-1] - b[1][0]) for c in got for a, b in zip(c, c[1:]))
    print("  the largest step between two stretches, sampled: %.1f mm" % join)
    run = lambda x: np.linalg.norm(np.diff(x, axis=0), axis=1).sum()
    for s, start in LEAVE.items():
        long = [sum(run(x) for _, x in arm({}, start)[i]) + run(next(curve(c, 0, 121) for a, k, c in FEED if (a, k) == (s, i))) for i in range(3)]
        print("  %s arm, from the board or the bridges to the splice: %s m, %.0f g" % (s, " / ".join("%.2f" % (v / 1e3) for v in long), sum(v * w.CABLES[c][2] for v, c in zip(long, ROW)) / 1e3))
    todo = postures()
    with cf.ProcessPoolExecutor(min(16, os.cpu_count())) as pool:
        res = list(pool.map(posture, todo, chunksize=8))
    ok = [(v, q) for q, o in res if o is not None for v in o]
    print("over %d postures, %d of them clear of the body itself, shoulder roll from %.0f to %.0f deg, the nearest:" % (len(todo), sum(o is not None for _, o in res), *f.ROLL))
    first = {}
    for v, q in sorted(ok, key=lambda e: e[0][0]):
        first.setdefault((v[1].split(" arm, ")[-1] if " arm, " in v[1] else v[1], v[3].split(",")[0]), (v, q))
    for v, q in list(first.values())[:16]:
        print("  %5.1f mm  %s%s / %s, at pitch %.0f, roll %.0f, yaw %.0f, elbow %.0f" % (v[0], v[1], ", " + v[2] if v[2] else "", v[3], *q.values()))
    inside = [v for v, q in ok if v[0] < 0 and "in the chest" in v[1] and v[3].startswith("hand")]
    if inside:
        print("  the hand among them reaches into the chest, where its cover will be: %d" % len(inside))
    return bad + sum(v[0] < 0 for v, _ in ok) - len(inside)


if __name__ == "__main__":
    sys.exit(int(main() > 0))
