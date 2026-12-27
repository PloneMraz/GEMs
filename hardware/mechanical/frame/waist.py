#!/usr/bin/env python3
"""The ten cables of GEMs-v0's waist, from the pelvis to the chest's front power board, in one drawn way.

    python3 waist.py            each cable's length and tightest bends, and what the whole way comes nearest to, posture by posture

They hang in trunk roll's loop behind the waist and in trunk pitch's at its right, in two layers of five (wires.py's LOOPS), go round the
belly to the front, and pass trunk yaw as a U that rolls along the waist's left side, three layers deep, its lower run clamped to the waist
and its upper to the chest. From the chest's clamps they turn up through a slot in the floor to the board. The loops are bent as wires.py
bends them; the U's two runs are circles about the yaw axis and its bend a half circle, which rolls half as far as the chest turns. The
cables' weight, stiffness and set are left out. Needs numpy.
"""
import argparse
import concurrent.futures as cf
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cores
import frame as f
import wires as w
from wires import C, P15, S5, T

LAYERS = 78.4, 86.6, 94.8                # mm from the yaw axis: each layer of the U stands on a cylinder of its own, 0.7 mm between two for a wall of 0.4
TOP = 1263.0                             # the outermost cable's upper run; within a layer the cables share the bend's centre
LOW, HIGH = (24.0, 33.0, 34.0), (33.0, 33.5, 37.0)         # deg from straight ahead, to the left: the clamps on the waist, and on the chest at rest
OUTER = 37.5, 39.4, 37.5                 # mm: the outermost cable's bend; the middle layer holds four cables

# Each cable: type, its layer in the U and the radius of its bend there; its row in the two loops, 0 the inner, and its place in the row; then
# the three clamped ways, each by its headings at both ends and eight points the curve goes through, mm: on the waist between the two
# loops, on the waist's upper part from trunk pitch's loop round the belly to the U, on the chest from the U to the board.
CABLES = (
    (P15, 0, 37.50, 0, 4,
     ((0.000, -0.943, 0.331), (1.000, 0.000, -0.013),
      (-86.00, -39.59, 1179.84), (-86.12, -48.98, 1181.10), (-86.19, -58.79, 1179.58), (-84.90, -68.49, 1179.54), (-81.71, -77.66, 1179.17), (-75.63, -85.27, 1179.32), (-67.47, -90.62, 1179.30), (-57.95, -92.50, 1179.24)),
     ((0.977, 0.000, 0.213), (-0.418, 0.908, 0.000),
      (40.53, -92.50, 1211.94), (55.80, -87.90, 1212.92), (69.60, -68.50, 1207.16), (75.06, -48.75, 1201.56), (75.41, -29.49, 1196.63), (69.85, -8.30, 1192.95), (73.46, 12.45, 1189.86), (71.62, 31.89, 1188.00)),
     ((0.556, -0.831, 0.000), (0.000, 0.000, 1.000),
      (65.75, 42.70, 1263.00), (69.49, 34.51, 1264.02), (70.64, 26.12, 1267.32), (70.23, 19.30, 1273.25), (68.81, 15.19, 1281.21), (67.25, 13.58, 1290.12), (65.77, 11.73, 1298.95), (64.80, 11.01, 1308.00))),
    (S5, 0, 31.00, 1, 3,
     ((0.000, -0.943, 0.333), (1.000, 0.000, -0.013),
      (-93.70, -37.27, 1186.92), (-93.71, -49.08, 1188.90), (-93.38, -61.08, 1188.30), (-92.43, -72.95, 1186.99), (-88.32, -84.15, 1186.71), (-80.00, -92.79, 1186.70), (-69.71, -98.87, 1186.69), (-57.81, -100.20, 1186.68)),
     ((0.977, 0.000, 0.214), (-0.418, 0.908, 0.000),
      (39.01, -100.20, 1219.23), (61.69, -96.37, 1221.55), (76.92, -80.21, 1217.15), (81.35, -58.43, 1210.33), (77.53, -35.91, 1205.66), (72.08, -13.75, 1200.84), (71.89, 9.03, 1196.95), (71.62, 31.89, 1194.50)),
     ((0.556, -0.831, 0.000), (0.000, 0.000, 1.000),
      (65.75, 42.70, 1256.50), (69.86, 33.13, 1257.43), (72.15, 23.75, 1261.33), (72.50, 15.59, 1267.85), (72.27, 10.33, 1276.86), (71.76, 7.95, 1287.03), (71.23, 7.97, 1297.51), (71.10, 8.11, 1308.00))),
    (C, 0, 25.50, 1, 0,
     ((0.000, -0.942, 0.336), (1.000, 0.000, -0.014),
      (-93.70, -32.14, 1202.61), (-93.64, -44.48, 1204.89), (-93.27, -57.06, 1204.68), (-92.10, -69.53, 1203.45), (-88.58, -81.53, 1203.10), (-80.38, -90.95, 1203.18), (-69.72, -97.55, 1203.21), (-57.48, -100.20, 1203.18)),
     ((0.977, 0.000, 0.214), (-0.418, 0.908, 0.000),
      (35.65, -100.20, 1235.39), (57.22, -92.33, 1238.08), (72.32, -74.50, 1236.56), (81.75, -53.28, 1233.31), (77.64, -31.41, 1226.95), (71.25, -10.33, 1218.83), (73.86, 9.52, 1205.87), (71.62, 31.89, 1200.00)),
     ((0.556, -0.831, 0.000), (0.000, 0.000, 1.000),
      (65.75, 42.70, 1251.00), (69.84, 32.21, 1251.83), (69.96, 21.80, 1256.23), (67.82, 14.36, 1264.43), (66.63, 10.52, 1275.02), (65.69, 7.34, 1285.90), (64.69, 4.20, 1296.79), (64.06, 2.27, 1308.00))),
    (P15, 1, 39.40, 0, 3,
     ((0.000, -0.943, 0.333), (1.000, 0.000, -0.013),
      (-86.00, -37.26, 1186.97), (-85.12, -47.00, 1188.59), (-83.86, -56.88, 1187.73), (-84.07, -66.91, 1187.18), (-81.43, -76.57, 1186.79), (-75.72, -84.79, 1186.86), (-67.55, -90.51, 1186.83), (-57.81, -92.50, 1186.73)),
     ((0.977, 0.000, 0.214), (-0.554, 0.832, 0.000),
      (39.00, -92.50, 1219.28), (58.29, -84.54, 1220.57), (67.76, -59.34, 1213.72), (67.02, -41.58, 1197.41), (64.38, -20.98, 1186.01), (65.10, 2.40, 1177.94), (76.97, 30.44, 1182.02), (72.63, 47.17, 1184.20)),
     ((0.571, -0.821, 0.000), (0.000, 0.000, 1.000),
      (72.21, 47.80, 1263.00), (76.19, 39.77, 1264.16), (77.69, 31.71, 1267.80), (77.18, 25.07, 1273.87), (75.75, 20.82, 1281.75), (74.15, 17.92, 1290.23), (72.97, 15.78, 1298.94), (72.62, 15.33, 1308.00))),
    (S5, 1, 32.90, 1, 2,
     ((0.000, -0.943, 0.334), (1.000, 0.000, -0.013),
      (-93.70, -35.56, 1192.15), (-94.81, -47.51, 1194.25), (-94.63, -59.84, 1193.85), (-93.39, -71.99, 1192.57), (-88.65, -83.23, 1192.22), (-80.10, -91.93, 1192.16), (-69.73, -98.41, 1192.20), (-57.70, -100.20, 1192.18)),
     ((0.977, 0.000, 0.214), (-0.554, 0.832, 0.000),
      (37.89, -100.20, 1224.62), (60.02, -90.98, 1227.21), (69.15, -68.37, 1223.83), (73.47, -45.14, 1217.51), (75.00, -22.21, 1208.98), (76.00, 0.93, 1201.04), (79.12, 24.14, 1193.86), (72.63, 47.17, 1190.70)),
     ((0.571, -0.821, 0.000), (0.000, 0.000, 1.000),
      (72.21, 47.80, 1256.50), (75.82, 38.23, 1257.67), (76.49, 28.60, 1261.87), (77.86, 20.92, 1268.61), (78.14, 15.45, 1277.42), (77.56, 12.40, 1287.37), (76.95, 10.47, 1297.59), (76.72, 9.85, 1308.00))),
    (T, 1, 27.45, 0, 2,
     ((0.000, -0.942, 0.334), (1.000, 0.000, -0.013),
      (-86.00, -35.25, 1193.10), (-85.08, -45.39, 1195.00), (-84.42, -55.67, 1194.62), (-84.01, -65.88, 1193.79), (-81.94, -75.87, 1193.30), (-76.22, -84.38, 1193.32), (-67.67, -90.30, 1193.31), (-57.68, -92.50, 1193.18)),
     ((0.977, 0.000, 0.214), (-0.554, 0.832, 0.000),
      (37.69, -92.50, 1225.60), (57.58, -82.94, 1228.85), (65.81, -61.28, 1226.50), (70.92, -39.46, 1220.55), (73.94, -17.45, 1214.07), (78.30, 3.87, 1206.36), (79.94, 25.74, 1199.24), (72.63, 47.17, 1196.15)),
     ((0.571, -0.821, 0.000), (0.000, 0.000, 1.000),
      (72.21, 47.80, 1251.05), (76.84, 37.16, 1252.35), (78.41, 26.51, 1257.04), (78.33, 17.00, 1263.88), (78.23, 10.90, 1273.86), (78.15, 7.13, 1285.03), (78.05, 4.11, 1296.42), (77.97, 2.04, 1308.00))),
    (C, 1, 22.00, 1, 1,
     ((0.000, -0.942, 0.335), (1.000, 0.000, -0.013),
      (-93.70, -33.85, 1197.38), (-92.82, -45.93, 1199.50), (-92.35, -58.25, 1199.05), (-91.32, -70.46, 1197.79), (-87.58, -82.14, 1197.58), (-79.96, -91.69, 1197.70), (-69.72, -98.39, 1197.72), (-57.59, -100.20, 1197.68)),
     ((0.977, 0.000, 0.214), (-0.554, 0.832, 0.000),
      (36.77, -100.20, 1230.00), (58.12, -90.26, 1232.57), (69.71, -69.01, 1229.89), (77.31, -46.37, 1225.25), (79.08, -22.85, 1219.01), (79.06, 1.17, 1213.16), (78.67, 24.33, 1206.31), (72.63, 47.17, 1201.60)),
     ((0.571, -0.821, 0.000), (0.000, 0.000, 1.000),
      (72.21, 47.80, 1245.60), (77.50, 36.48, 1246.54), (80.72, 25.57, 1251.88), (83.10, 16.21, 1259.95), (83.78, 9.79, 1270.71), (83.85, 6.61, 1282.90), (83.65, 4.90, 1295.40), (83.54, 4.26, 1308.00))),
    (P15, 2, 37.50, 1, 4,
     ((0.000, -0.943, 0.332), (1.000, 0.000, -0.013),
      (-93.70, -39.29, 1180.74), (-93.76, -50.77, 1182.41), (-93.63, -62.38, 1181.58), (-92.26, -73.88, 1180.37), (-87.59, -84.47, 1180.22), (-79.44, -92.75, 1180.18), (-69.43, -98.61, 1180.18), (-57.93, -100.20, 1180.19)),
     ((0.977, 0.000, 0.213), (-0.568, 0.823, 0.000),
      (40.33, -100.20, 1212.87), (63.17, -90.89, 1215.74), (74.68, -66.19, 1215.60), (83.22, -41.06, 1217.20), (86.43, -15.25, 1219.08), (85.14, 10.43, 1214.26), (86.57, 30.76, 1197.49), (78.59, 53.01, 1188.00)),
     ((0.618, -0.786, 0.000), (0.000, 0.000, 1.000),
      (75.71, 57.05, 1263.00), (80.49, 49.15, 1264.51), (82.88, 40.89, 1268.54), (83.19, 32.84, 1273.55), (82.74, 26.88, 1280.85), (81.04, 23.72, 1289.55), (78.68, 22.80, 1298.66), (77.33, 22.82, 1308.00))),
    (S5, 2, 31.00, 0, 1,
     ((0.000, -0.942, 0.335), (1.000, 0.000, -0.013),
      (-86.00, -33.56, 1198.28), (-86.10, -44.03, 1200.30), (-85.73, -54.83, 1200.12), (-85.03, -65.51, 1199.21), (-82.99, -76.00, 1198.68), (-77.02, -84.78, 1198.74), (-68.08, -90.71, 1198.84), (-57.57, -92.50, 1198.63)),
     ((0.977, 0.000, 0.214), (-0.568, 0.823, 0.000),
      (36.58, -92.50, 1230.93), (57.25, -78.71, 1235.27), (66.19, -54.68, 1235.48), (76.96, -31.54, 1232.71), (86.18, -7.98, 1228.57), (92.18, 15.99, 1222.28), (92.67, 34.63, 1204.47), (78.59, 53.01, 1194.50)),
     ((0.618, -0.786, 0.000), (0.000, 0.000, 1.000),
      (75.71, 57.05, 1256.50), (80.40, 47.11, 1257.87), (82.42, 36.52, 1260.89), (83.19, 26.78, 1266.01), (83.00, 20.55, 1275.23), (81.93, 17.28, 1285.88), (80.84, 15.24, 1296.84), (80.43, 14.32, 1308.00))),
    (C, 2, 25.50, 0, 0,
     ((0.000, -0.942, 0.336), (1.000, 0.000, -0.014),
      (-86.00, -31.85, 1203.51), (-85.70, -42.39, 1205.70), (-84.97, -53.13, 1206.24), (-83.83, -63.86, 1206.02), (-81.78, -74.44, 1205.89), (-76.38, -83.67, 1205.65), (-67.88, -90.19, 1204.91), (-57.47, -92.50, 1204.13)),
     ((0.977, 0.000, 0.214), (-0.568, 0.823, 0.000),
      (35.46, -92.50, 1236.32), (58.25, -83.78, 1240.56), (69.29, -61.01, 1239.28), (78.14, -36.88, 1237.84), (85.48, -12.54, 1234.97), (85.12, 11.36, 1228.38), (86.73, 30.45, 1210.46), (78.59, 53.01, 1200.00)),
     ((0.618, -0.786, 0.000), (0.000, 0.000, 1.000),
      (75.71, 57.05, 1251.00), (81.08, 45.84, 1251.26), (83.29, 34.09, 1254.73), (84.16, 23.56, 1261.35), (83.88, 15.92, 1271.12), (83.97, 12.48, 1283.12), (84.00, 10.76, 1295.51), (84.01, 10.08, 1308.00))),
)
WAYS = ("waist_roll", 5), ("waist_pitch", 6), ("torso", 7)       # what each is clamped to
REACH = f.LIMITS["trunk_yaw"][1]


def curve(way, n=7, bend=False):
    """A clamped way: the cubic spline through its points that leaves and arrives in its headings, n points between two; or its curvature, 1/mm."""
    k, (a, b) = np.array(way[2:]), np.array(way[:2])
    h = np.linalg.norm(np.diff(k, axis=0), axis=1)
    m, y = np.eye(len(k)), np.concatenate([[a], np.zeros((len(k) - 2, 3)), [b]])
    for i in range(1, len(k) - 1):                             # the headings at the points between, by equal curvature on both sides
        m[i, i - 1:i + 2] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        y[i] = 3 * (h[i] / h[i - 1] * (k[i] - k[i - 1]) + h[i - 1] / h[i] * (k[i + 1] - k[i]))
    t, s, out = np.linalg.solve(m, y), np.linspace(0, 1, n + 1)[:, None], []
    for i, l in enumerate(h):
        p, q, u, v = k[i], k[i + 1], t[i] * l, t[i + 1] * l
        c, d = 3 * (q - p) - 2 * u - v, 2 * (p - q) + u + v
        if bend:
            x, z = u + 2 * c * s + 3 * d * s ** 2, 2 * c + 6 * d * s
            out.append(np.linalg.norm(np.cross(x, z), axis=1) / np.linalg.norm(x, axis=1) ** 3)
        else:
            out.append((p + u * s + c * s ** 2 + d * s ** 3)[:None if i == len(h) - 1 else -1])
    return np.concatenate(out)


def to_board(c, n=10):
    """The way from the U to the board, as far as the jacket goes: from there the cores part (cores.py)."""
    x = curve(c[7], n)
    i = int(np.argmax(x[:, 2] > cores.START))
    a, b = x[i - 1], x[i]
    return np.concatenate([x[:i], [a + (b - a) * (cores.START - a[2]) / (b[2] - a[2])]])


def apex(layer, yaw):
    """Where the U's bend begins, deg."""
    return HIGH[layer] + 1 + REACH / 2 + yaw / 2


def rolling(c, yaw, step=4.0):
    """A cable of the U with the chest turned by yaw, seen from the waist: the lower run, the bend, the upper run to the chest's clamp."""
    layer, r = c[1], c[2]
    g, mid = LAYERS[layer], TOP - OUTER[layer]
    k = math.degrees(1 / g)
    a, end = apex(layer, yaw), HIGH[layer] + yaw
    low, b = np.append(np.arange(LOW[layer], a, step * k), a), np.linspace(-math.pi / 2, math.pi / 2, max(6, int(math.pi * r / step)))[1:]
    up = np.append(np.arange(a, end, -step * k)[1:], end)
    t = np.radians(np.concatenate([low, a + r * np.cos(b) * k, up]))
    return np.stack([g * np.cos(t), g * np.sin(t), np.concatenate([0 * low + mid - r, mid + r * np.sin(b), 0 * up + mid + r])], 1)


def slots(row):
    """How far each cable of a loop's row lies from its middle line, mm."""
    d = [w.CABLES[c][1] for c in w.BUNDLES["waist, inner row" if row == 0 else "waist, outer row"]]
    return [sum(d[:i]) + d[i] / 2 - sum(d) / 2 for i in range(len(d))]


SHAPES = {}


def loop(joint, row, place, angle):
    """A cable's line in trunk roll's or trunk pitch's loop."""
    o = w.LOOPS["%s, %s" % (joint, "inner" if row == 0 else "outer")]
    if joint not in SHAPES:
        SHAPES[joint] = w.shape(o, 91)
    ang, _, line = SHAPES[joint]
    # the rows lie the same way up in both; the pitch loop is seen from the other side
    # trunk roll's row counts from its other end, so its slots are mirrored too: until 2026-12-27 the order was turned round and the widths were not
    x = -slots(row)[4 - place] if joint == "trunk roll" else slots(row)[place]
    return w.place(o, line[int(np.argmin(np.abs(ang - angle)))], x)


def whole(q):
    """Every cable's way in the posture q: stretch, points and radii, in the world."""
    t, out = f.pose(q), {}
    to = lambda x, link: x @ t[link][:3, :3].T + t[link][:3, 3]
    for n, j, link, sign in (("trunk roll's loop", "trunk roll", "pelvis", 4), ("trunk pitch's loop", "trunk pitch", "waist_roll", 0)):
        out[n] = [to(loop(j, c[3], abs(sign - c[4]), q.get(j.replace(" ", "_"), 0.0)), link) for c in CABLES]
    for n, (link, k) in zip(("behind the waist", "round the belly", "up to the board"), WAYS):
        out[n] = [to(to_board(c) if k == 7 else curve(c[k], 10), link) for c in CABLES]
    out["the U"] = [to(rolling(c, q.get("trunk_yaw", 0.0)), "waist_pitch") for c in CABLES]
    r = [w.CABLES[c[0]][1] / 2 for c in CABLES]
    return {n: (np.concatenate(v), np.concatenate([np.full(len(x), a) for x, a in zip(v, r)])) for n, v in out.items()}


ORDER = "trunk roll's loop", "behind the waist", "trunk pitch's loop", "round the belly", "the U", "up to the board"


def allowed(q):
    """The body leans left no further than f.LEAN's while bent far forward."""
    far, left = f.LEAN
    return q.get("trunk_pitch", 0) <= far or q.get("trunk_roll", 0) >= left


# The stretch each clamp holds; at a loop's or the U's ends the cables lie in the clamp's own face, so the last 5 mm there are left out.
HELD = {"cable clamp 1": "trunk roll's loop", "cable clamp 2": "behind the waist", "cable clamp 3": "behind the waist", "cable clamp 4": "round the belly",
        "cable clamp 5": "round the belly", "cable clamp 6": "up to the board", "cable clamp 7": "up to the board"}


def at_ends(x, far=5.0):
    """Which points of a stretch, one cable after another, lie within `far` along it of a cable's end."""
    out = []
    for y in np.split(x, np.flatnonzero(np.linalg.norm(np.diff(x, axis=0), axis=1) > 10) + 1):
        s = np.concatenate([[0], np.linalg.norm(np.diff(y, axis=0), axis=1).cumsum()])
        out.append((s < far) | (s[-1] - s < far))
    return np.concatenate(out)


def holding(body, at, lines):
    """What the cables come nearest to of the trays and clamps, but for the clamp that holds them."""
    got, ends = [], {n: at_ends(x) for n, (x, _) in lines.items() if "loop" in n or n == "the U"}
    for i, p in enumerate(body.parts):
        if p["cat"] != "tray" or not p["name"].startswith(("cable tray", "cable clamp")):
            continue
        for n, (x, r) in lines.items():
            if HELD.get(p["name"].split(",")[0]) == n:
                continue
            near = np.linalg.norm(x - at[i][0], axis=1) < body.data[i][4] + 12
            if p["name"].startswith("cable clamp") and n in ends:
                near &= ~ends[n]
            if near.any():
                got.append((float((f.distance(body.data[i][2], (x[near] - at[i][0]) @ at[i][1]) - r[near]).min()), n, p["name"]))
    return got


def beside(body, at):
    """What the trays and clamps come nearest to, of the parts that move against them."""
    got, c, r = [], np.array([o for o, _ in at]), np.array([d[4] for d in body.data])
    for i, p in enumerate(body.parts):
        if p["cat"] != "tray" or not p["name"].startswith(("cable tray", "cable clamp")):
            continue
        for j in np.flatnonzero(np.linalg.norm(c - c[i], axis=1) < r + r[i] + 3):
            o = body.parts[j]
            if o["link"] != p["link"] and o["cat"] not in ("harness", "loop") and (o["cat"] != "tray" or j > i):
                g = body.gap(i, j, at, 3.0)
                if g < 3:
                    got.append((g, p["name"], o["name"]))
    return got


def nearest(q):
    """What each stretch comes nearest to in the posture q: room in mm, the stretch, the part or the other stretch."""
    body = _body()
    at, lines = body.at(q), whole(q)
    got, own = holding(body, at, lines) + beside(body, at), np.array([p["cat"] in ("harness", "loop", "tray") for p in body.parts])
    mid, size = np.array([o for o, _ in at]), np.array([d[4] for d in body.data])
    for n, (x, r) in lines.items():
        c = x.mean(0)
        far = np.linalg.norm(x - c, axis=1).max()
        for i in np.flatnonzero(~own & (np.linalg.norm(mid - c, axis=1) <= far + size + 8)):
            near = np.linalg.norm(x - mid[i], axis=1) < size[i] + 12
            if near.any():
                got.append((float((f.distance(body.data[i][2], (x[near] - mid[i]) @ at[i][1]) - r[near]).min()), n, body.parts[i]["name"]))
    for i, a in enumerate(ORDER):
        for b in ORDER[i + 2:]:                      # but for the stretch it goes on into
            (x, r), (y, s) = (tuple(v[::3] for v in lines[k]) for k in (a, b))
            got.append((float((np.linalg.norm(x[:, None] - y[None], axis=2) - r[:, None] - s[None]).min()), a, b))
    return [(*v, q) for v in got]


_B = []


def _body():
    if not _B:
        _B.append(f.Body())
    return _B[0]


def postures():
    """The trunk's three joints together, the arms out of the way; the arms and hips against an upright and a bent trunk; the frame's postures."""
    q = [dict(f.REST, shoulder_roll=45.0, trunk_pitch=float(p), trunk_roll=float(r), trunk_yaw=float(y)) for p in range(-30, 61, 5) for r in (-20, f.LEAN[1], 0, 20) for y in (-REACH, 0, REACH)]
    q += [dict(f.REST, shoulder_roll=45.0, trunk_pitch=float(p), trunk_roll=float(r), trunk_yaw=float(y)) for p in (-30, 0, 30, 45, 60) for r in (-20, f.LEAN[1], 20) for y in range(-60, 61, 20)]
    q += [dict(f.REST, shoulder_roll=float(a), shoulder_pitch=float(s), trunk_pitch=float(p), trunk_roll=float(r), trunk_yaw=float(y)) for a in (0, 7, 20) for s in (-60, -20, 20) for p in (0, 30) for r in (-20, 20) for y in (-40, 0, 40)]
    q += [dict(f.REST, shoulder_roll=45.0, hip_roll=float(a), hip_pitch=float(s), trunk_pitch=float(p), trunk_roll=float(r)) for a in (-10, 0, 30) for s in (-100, -45, 0, 20) for p in (0, 30) for r in (-20, 20)]
    return [x for x in q + [dict(f.REST, **v) for v in f.POSTURES.values()] if allowed(x)]


def length(c):
    """Of one cable, mm: the loops, the clamped ways, the U."""
    run = lambda x: float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())
    return [w.LOOPS["trunk roll, inner"]["L"], run(curve(c[5])), w.LOOPS["trunk pitch, inner"]["L"], run(curve(c[6])), run(rolling(c, 0.0, 1.0)), run(to_board(c))]


# -- for the frame -----------------------------------------------------------------------
def thinned(x, sag=0.6):
    """Fewer points, none of those left out further than sag from the straight pieces."""
    keep, i = [0], 0
    while i < len(x) - 1:
        j = i + 1
        while j < len(x) - 1:
            d = x[j + 1] - x[i]
            off = x[i + 1:j + 1] - x[i]
            if np.linalg.norm(off - np.outer(off @ d / (d @ d), d), axis=1).max() > sag:
                break
            j += 1
        keep.append(j)
        i = j
    return x[keep]


def pieces():
    """The clamped ways and the U at rest as short round pieces: name, link, ends, radius, whether it moves, type."""
    for i, c in enumerate(CABLES):
        r = w.CABLES[c[0]][1] / 2
        ways = [("harness, waist, " + n, link, to_board(c, 7) if k == 7 else curve(c[k]), False) for n, (link, k) in zip(("behind", "belly", "to the board"), WAYS)]
        for n, link, x, moves in ways + [("loop, trunk yaw", "waist_pitch", rolling(c, 0.0), True)]:
            x = thinned(x)
            for j, (a, b) in enumerate(zip(x, x[1:])):
                yield "%s, cable %d, %d" % (n, i + 1, j + 1), link, tuple(map(float, a)), tuple(map(float, b)), r, moves, c[0]


# The trays of the U: shelves under its lower run and walls between its layers on the waist, ceilings and walls on the chest. Each: link,
# from and to in deg, height of the middle, width across, thickness; the outer shelf begins past where trunk pitch brings hip roll's lock.
LOW_Z = [TOP - 2 * r - 3.75 for r in OUTER]
SHELF, WALL = 1.2, 0.4                   # the walls are spring sheet of stainless steel (Plone, 2026-12-27)
WALLS = [(a + b) / 2 for a, b in zip(LAYERS, LAYERS[1:])]


def ring(name, link, r0, r1, a0, a1, z0, z1):
    """An arc about the yaw axis between two radii, two angles in deg and two heights, in flat pieces of 7 deg."""
    t, r = np.radians(np.linspace(a0, a1, math.ceil((a1 - a0) / 7.0) + 1)), (r0 + r1) / 2
    for j, (u, v) in enumerate(zip(t, t[1:])):
        p, q = ((r * math.cos(k), r * math.sin(k), (z0 + z1) / 2) for k in (u, v))
        yield name + (", %d" % (j + 1) if len(t) > 2 else ""), link, p, q, r1 - r0, z1 - z0, (0.0, 0.0, 1.0)


def block(name, link, lo, hi, turn=0.0, about=(0.0, 0.0, 0.0)):
    """A box from lo to hi, turned by `turn` rad about x through `about`."""
    c, s = math.cos(turn), math.sin(turn)
    y, z = ((lo[i] + hi[i]) / 2 - about[i] for i in (1, 2))
    p, q = ((float(x), about[1] + c * y - s * z, about[2] + s * y + c * z) for x in (lo[0], hi[0]))
    yield name, link, p, q, float(hi[1] - lo[1]), float(hi[2] - lo[2]), (0.0, -s, c)


def holders():
    """What the shelves, ceilings and walls stand on, and the seven clamps at the ends of the ways (Plone, 2026-12-27), as trays() gives them.
    Printed in PA 12; the clamps are in two halves, drawn as one, and their screws are not drawn."""
    base, top, lower, upper = min(LOW_Z) - 0.1 - SHELF, TOP + 3.75 + 0.35 + SHELF, "cable tray, lower, ", "cable tray, upper, "
    # on the waist, screwed to the outer face of the arm at trunk pitch's output
    yield from ring(lower + "base", "waist_pitch", 72.6, 98.6, 70, 118, base - 1.8, base)
    yield from ring(lower + "base at the front", "waist_pitch", 74.6, 90.4, 34, 46, base - 1.8, base)
    yield from ring(lower + "inner wall", "waist_pitch", 72.6, 74.1, 52, 118, base, 1240.0)
    yield from ring(lower + "lip", "waist_pitch", 98.85, 99.9, 80, 118, 1182.75, 1190.0)
    for i, x in enumerate((-20, 0, 20)):
        yield from block(lower + "rib %d" % (i + 1), "waist_pitch", (x - 1.5, 55, 1184), (x + 1.5, 71 if x else 73, 1232))
    yield from block(lower + "pad", "waist_pitch", (-26, 52, 1184), (26, 55, 1232))
    # on the chest, screwed up into its floor
    yield from ring(upper + "lip", "torso", 98.8, 100.0, HIGH[2], 118, 1259.0, top)
    yield from ring(upper + "pad at the front", "torso", 74.6, 90.4, 38, 47, top, 1277.0)
    yield from ring(upper + "flange", "torso", 67.0, 74.6, 57, 120, top - 1.4, 1275.0)
    for i, a in enumerate((57, 112)):
        yield from ring(upper + "flange, boss %d" % (i + 1), "torso", 67.0, 74.6, a, a + 8, 1275.0, 1277.0)
    # the clamps: 1 and 2 before and after trunk roll's loop, 3 and 4 before and after trunk pitch's, 5 and 6 at the U's ends, 7 under the board.
    # Outside the cables 3 and 4 have only a strap of 0.6 mm, for the right arm
    n = "cable clamp %d"
    yield from block(n % 1, "pelvis", (-100.5, -21.5, 1054), (-79, 16, 1064))
    yield from block(n % 1 + ", foot", "pelvis", (-79, -14, 1050), (-60, 14, 1064))
    yield from block(n % 2, "waist_roll", (-100.5, -43.6, 1172.8), (-79, -35.6, 1212.2), -0.337, (0.0, -35.3, 1192.5))
    yield from block(n % 2 + ", foot", "waist_roll", (-79, -46, 1178), (-74, -32, 1203))
    yield from block(n % 3, "waist_roll", (-66.3, -104, 1174), (-58.3, -85.8, 1208.5))
    yield from block(n % 3 + ", strap", "waist_roll", (-66.3, -104.6, 1174), (-58.3, -104, 1208.5))
    yield from block(n % 3 + ", foot", "waist_roll", (-66.3, -85.8, 1178), (-50, -68, 1205))
    h, m = np.array([0.977, 0.0, 0.214]), np.array([37.9, -94.9, 1224.4])
    for k, y, thick in (("", 0.0, 18.2), (", strap", -9.4, 0.6)):
        a, b = (m + (0.0, y, 0.0) + u * h for u in (0.4, 8.4))
        yield n % 4 + k, "waist_pitch", tuple(map(float, a)), tuple(map(float, b)), 35.5, thick, (0.0, 1.0, 0.0)
    yield from block(n % 4 + ", foot", "waist_pitch", (26, -85.7, 1208), (44, -80, 1230))
    for k, r0, r1, a0, a1, z in (("inner", 73.0, 82.3, 17.0, 23.8, 1181.0), ("middle", 82.5, 90.6, 26.0, 32.8, 1179.0), ("outer", 90.6, 99.4, 26.0, 32.8, 1182.6)):
        yield from ring(n % 5 + ", %s layer" % k, "waist_pitch", r0, r1, a0, a1, z, 1207.0)
    yield from ring(n % 5 + ", foot", "waist_pitch", 80.0, 90.4, 20, 34, base - 1.6, base + 0.8)
    for k, r0, r1, z in (("inner", 73.0, 82.3, 1246.6), ("middle", 82.3, 90.6, 1241.7), ("outer", 90.6, 100.0, 1246.6)):
        yield from ring(n % 6 + ", %s layer" % k, "torso", r0, r1, 27.0, 32.8, z, 1277.0)
    yield from block(n % 7, "torso", (58, -3, 1283), (87.8, 38, 1291))


def trays():
    """Flat pieces of 9 deg, the walls' of 5, and what holds them: name, link, ends, width, thickness, the way they are thin in."""
    yield from holders()
    out = []
    for i, r in enumerate(LAYERS):
        out.append(("shelf %d" % (i + 1), "waist_pitch", r, max(LOW[i], (30.0, 0.0, 50.0)[i]), HIGH[i] + REACH + 1, LOW_Z[i] - 0.1 - SHELF / 2, 7.6, SHELF))
        out.append(("ceiling %d" % (i + 1), "torso", r, HIGH[i], HIGH[i] + REACH + 1, TOP + 3.75 + 0.35 + SHELF / 2, 7.6, SHELF))
    for i, r in enumerate(WALLS):
        out.append(("lower wall %d" % (i + 1), "waist_pitch", r, LOW[1], 128.0, 1212.0, 56.0, WALL))
        out.append(("upper wall %d" % (i + 1), "torso", r, HIGH[1] + 1.5, 111.0, 1255.25, 23.5, WALL))       # no further back: turned 80 deg it meets clamp 2 and the cables behind the waist
    for n, link, r, a, b, z, wide, thick in out:
        t = np.radians(np.linspace(a, b, math.ceil((b - a) / (5.0 if thick == WALL else 9.0)) + 1))
        for j, (u, v) in enumerate(zip(t, t[1:])):
            p, q = ((r * math.cos(k), r * math.sin(k), z) for k in (u, v))
            m = (u + v) / 2
            yield "cable tray, %s, %d" % (n, j + 1), link, p, q, wide, thick, (0.0, 0.0, 1.0) if thick == SHELF else (math.cos(m), math.sin(m), 0.0)


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    bad = 0
    print("cable         length, mm: roll's loop, behind, pitch's loop, belly, U, up = all   least radius clamped / asked, in the U / asked")
    for i, c in enumerate(CABLES):
        d, moving, fixed = (w.CABLES[c[0]][k] for k in (1, 3, 5))
        l, r = length(c), 1 / max(curve(c[k], 40, True).max() for _, k in WAYS)
        print("  %2d %-18s %s = %3.0f   %4.1f / %4.1f   %4.1f / %4.1f" % (i + 1, c[0], " ".join("%3.0f" % v for v in l), sum(l), r, fixed * d, c[2], moving * d))
        bad += r < 0.995 * fixed * d or c[2] < moving * d - 0.01
    power = [sum(length(c)) for c in CABLES if c[0] == P15]
    print("  the three power cables: %.2f m on the mean; all ten: %.2f kg" % (sum(power) / 3e3, sum(sum(length(c)) / 1e6 * w.CABLES[c[0]][2] for c in CABLES)))
    print("  between two cables of the clamped ways, at the least: " + ", ".join("%s %.1f mm" % (link, min(
        np.linalg.norm(curve(a[k])[:, None] - curve(b[k])[None], axis=2).min() - (w.CABLES[a[0]][1] + w.CABLES[b[0]][1]) / 2 for i, a in enumerate(CABLES) for b in CABLES[:i])) for link, k in WAYS))
    todo = postures()
    with cf.ProcessPoolExecutor(10) as pool:
        got = sorted((v for x in pool.map(nearest, todo, chunksize=6) for v in x), key=lambda v: v[0])
    first = {}
    for v in got:
        first.setdefault(tuple(n.rstrip("0123456789").rstrip(", ") if n.startswith("cable tray") else n for n in v[1:3]), v)       # a tray's pieces as one
    print("the nearest over %d postures, trunk yaw to %d deg each way, the left lean to %d deg where the trunk bends beyond %d:" % (len(todo), REACH, -f.LEAN[1], f.LEAN[0]))
    for g, a, b, q in list(first.values())[:16]:
        print("  %5.1f mm  %s / %s, at %s" % (g, a, b, ", ".join("%s %.0f" % (k.replace("_", " "), v) for k, v in q.items() if v and k != "shoulder_roll") or "rest"))
    return bad + (got[0][0] < 0)


if __name__ == "__main__":
    sys.exit(int(main() > 0))
