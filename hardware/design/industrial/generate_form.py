# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""GEMs-v0's outer form, first study (plan ID-2): the concept's lines over the real parts.

    python3 hardware/mechanical/modules/generate_modules.py --mesh MESHDIR
    blender -b --factory-startup -P hardware/design/industrial/generate_form.py -- MESHDIR OUT.blend

The parts set the size and the concept sets the lines (Plone, 2026-12-25). Two
things are joined into one smooth surface: a body drawn as cross-sections after
the concept, and a rounded block round every part, MARGIN larger than the part.
So the surface goes out wherever a part needs it, and no part can stick out.

It is one closed surface in one pose. It is not a drawing of the cover: the
lines on it show where panels could part, and nothing here moves.
"""
import json
import math
import pathlib
import struct
import sys

import numpy as np

MARGIN = 6.0        # mm from a part to the surface: 1.8 of cover, 3.18 of foam (spec 04.1, 04.2), 1 to spare
STEP = 2.5          # mm, the grid
FLOOR = 1016.0      # mm, the URDF's origin above the floor
ARM_OUT = 10.0      # deg the arms stand out from the body, so that wrist and hip keep apart
HIP_Y, ARM_Y, SHOULDER_Z = 90.0, 190.0, 1351.0
COVER_KG_M2 = 1.18 * 1.8        # spec 04.2: 1.18 g/cm3, 1.8 mm

# Cross-sections after the concept: height, half-width, front, back, exponent (2 an
# ellipse, more a rounder rectangle), middle in y, middle in x.
TRUNK = [
    (812, 45, 70, 78, 2.2, 0, 0), (845, 98, 88, 98, 2.4, 0, 0), (880, 142, 97, 110, 2.6, 0, 0), (915, 161, 99, 116, 2.7, 0, 0),
    (960, 159, 96, 112, 2.6, 0, 0), (1000, 152, 91, 102, 2.5, 0, 0), (1040, 141, 87, 95, 2.5, 0, 0), (1090, 121, 86, 97, 2.3, 0, 0),
    (1125, 126, 92, 118, 2.5, 0, 0), (1170, 138, 106, 136, 2.8, 0, 0), (1235, 141, 121, 149, 3.0, 0, 0), (1290, 138, 116, 151, 3.0, 0, 0),
    (1350, 134, 96, 150, 3.0, 0, 0), (1400, 126, 74, 146, 3.0, 0, 0), (1426, 92, 52, 118, 2.5, 0, 0), (1448, 54, 42, 70, 2.1, 0, 0)]
LEG = [
    (935, 66, 82, 94, 2.4, 93, 0), (866, 75, 92, 108, 2.4, 92, 0), (800, 76, 93, 99, 2.3, 91, 0), (740, 72, 91, 91, 2.3, 90, 0),
    (650, 63, 85, 80, 2.4, 90, 0), (560, 55, 77, 73, 2.7, 90, 0), (466, 53, 74, 72, 3.4, 90, 0), (410, 54, 71, 82, 3.2, 91, 0),
    (350, 56, 68, 86, 3.2, 91, 0), (266, 55, 66, 78, 3.4, 91, 0), (200, 52, 57, 64, 3.4, 91, 0), (130, 50, 52, 54, 3.4, 91, 0), (22, 48, 56, 56, 3.2, 91, 0)]
ARM = [
    (1412, 50, 44, 44, 2.2, 190, 0), (1351, 64, 55, 55, 2.3, 190, 0), (1257, 59, 60, 60, 2.2, 190, 0), (1180, 50, 55, 55, 2.2, 190, 0),
    (1110, 43, 54, 53, 2.4, 190, 0), (1051, 38, 57, 56, 3.0, 190, 0), (990, 42, 54, 51, 2.4, 190, 0), (920, 39, 43, 41, 2.3, 190, 0),
    (857, 40, 35, 34, 3.0, 190, 0), (801, 33, 40, 40, 3.0, 190, 0), (758, 29, 37, 37, 2.6, 190, 0)]
NECK = [(1425, 62, 50, 62, 2.1, 0, 0), (1450, 47, 40, 46, 2.1, 0, 0), (1480, 44, 36, 42, 2.1, 0, 0), (1510, 42, 34, 44, 2.1, 0, -4), (1540, 42, 34, 44, 2.1, 0, -4)]
JAW = [(1454, 21, 18, 26, 2.0, 0, 54), (1468, 34, 26, 50, 2.1, 0, 52), (1490, 50, 44, 70, 2.1, 0, 38), (1520, 63, 68, 78, 2.1, 0, 17), (1560, 72, 85, 86, 2.1, 0, 1), (1590, 72, 85, 86, 2.1, 0, 0)]
# The foot, along x: half-width, height. 250 long, the ankle over its middle, as in the URDF
FOOT = [(-125, 30, 44), (-95, 40, 60), (-50, 43, 74), (0, 45, 78), (45, 46, 70), (80, 47, 52), (108, 43, 36), (125, 32, 27)]
EYE_Z, EYE_Y = 1538.0, 31.0
CAMERA, CAMERA_Z = (124.0, 29.0), 1592.0      # the depth camera's face, spec 05.3, over the brow


# -- parts ---------------------------------------------------------------------

def stl(path):
    b = path.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    if len(b) == 84 + 50 * n:
        return np.frombuffer(b[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3, 3).astype(float)
    return np.array([[float(x) for x in s.split()[1:]] for s in b.decode().splitlines() if s.strip().startswith("vertex")]).reshape(-1, 3, 3)


def turn_to(out):
    """The rotation that takes +z to `out`."""
    a, b = np.array([0.0, 0, 1]), np.array(out, float)
    v, c = np.cross(a, b), a @ b
    if c < -0.999:
        return np.diag([1.0, -1.0, -1.0])
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def load_parts(folder):
    """name -> triangles, in mm: x forward, y left, z up from the floor; and the layout."""
    lay = json.loads((folder / "layout.json").read_text())
    up = np.array([0.0, 0, FLOOR])
    parts = {}
    for m in lay["modules"]:
        t = np.concatenate([stl(p) for p in sorted(folder.glob(m["module"] + "__*.stl"))])
        parts[m["name"]] = t @ turn_to(m["out"]).T + np.array(m["centre"]) + up
    for p in sorted(folder.glob("linkage-*.stl")):
        parts[p.stem[8:]] = stl(p) + up
    f = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    for i, w in enumerate(lay["walls"]):
        c = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * np.array(w["size"]) + np.array(w["centre"]) + up
        parts["pack_%d" % i] = c[f]
    return parts, lay


def of_arm(name):
    return any(k in name for k in ("shoulder_roll", "shoulder_yaw", "elbow", "wrist"))


# -- fields: below 0 inside, about mm ------------------------------------------

def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


class Loft:
    """Superellipse sections along z, drawn smooth."""
    def __init__(self, rows, soft=14.0):
        r = np.array(sorted(rows), float)
        self.lo, self.hi = r[0, 0], r[-1, 0]
        z = np.arange(self.lo - 60, self.hi + 61, 1.0)
        w = np.exp(-0.5 * (np.arange(-40, 41) / soft) ** 2)
        w /= w.sum()
        self.z = z
        self.c = [np.convolve(np.pad(np.interp(z, r[:, 0], r[:, i]), 40, mode="edge"), w, "valid") for i in range(1, 7)]
        self.most = 1.0

    def fit(self, p, reach=34, soft=20.0):
        """Widen the sections, in long curves, until the points p lie MARGIN inside:
        front and back first, then the sides for what the corners still ask."""
        z = p[:, 2]
        at = np.clip((z - self.z[0]).round().astype(int), 0, len(self.z) - 1)
        n, cy, cx = (np.interp(z, self.z, c) for c in self.c[3:])
        u, v = p[:, 0] - cx, p[:, 1] - cy
        u, v = u + MARGIN * np.sign(u), v + MARGIN * np.sign(v)

        def grow(c, need):
            s = c.copy()
            np.maximum.at(s, at, need)
            s = np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(s / c, reach, mode="edge"), 2 * reach + 1).max(1), 1)
            w = np.exp(-0.5 * (np.arange(-72, 73) / soft) ** 2)
            return c * np.convolve(np.pad(s, 72, mode="edge"), w / w.sum(), "valid")
        was = self.c[0]
        self.c[1] = grow(self.c[1], np.where(u > 0, u, 0) * 1.13)
        self.c[2] = grow(self.c[2], np.where(u < 0, -u, 0) * 1.13)
        d = np.abs(u) / np.where(u > 0, np.interp(z, self.z, self.c[1]), np.interp(z, self.z, self.c[2]))
        self.c[0] = grow(was, np.abs(v) / (1 - np.minimum(d, 0.97) ** n) ** (1 / n))
        self.most = float((self.c[0] / was).max())
        return self

    def __call__(self, x, y, z, k=24.0):
        a, f, b, n, cy, cx = (np.interp(z, self.z, c).astype("f4") for c in self.c)
        u, v = x - cx + 0.02, y - cy + 0.02            # off the axis itself, where 0/0 would open a hole
        rho = (np.abs(v / a) ** n + np.abs(np.where(u > 0, u / f, u / b)) ** n) ** (1 / n)
        r = np.hypot(u, v)
        d = r - r / np.maximum(rho, 1e-4)
        return smax(smax(d, z - self.hi, k), self.lo - z, k)


def rbox(x, y, z, lo, hi, r):
    c, s = (np.array(lo) + hi) / 2, (np.array(hi) - lo) / 2 - r
    q = [np.abs(v - cc) - ss for v, cc, ss in zip((x, y, z), c, s)]
    return np.sqrt(sum(np.maximum(i, 0) ** 2 for i in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def rcyl(x, y, z, c, axis, half, rad, r):
    p = [x - c[0], y - c[1], z - c[2]]
    h = np.abs(p.pop(axis)) - (half - r)
    d = np.hypot(*p) - (rad - r)
    return np.hypot(np.maximum(h, 0), np.maximum(d, 0)) + np.minimum(np.maximum(h, d), 0) - r


def ellipsoid(x, y, z, c, r):
    u = [(p - q) / s for p, q, s in zip((x, y, z), c, r)]
    k0 = np.sqrt(sum(i * i for i in u))
    k1 = np.sqrt(sum((i / s) ** 2 for i, s in zip(u, r)))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def swing(y, z, back=False):
    """Into the frame of an arm that hangs straight down, from the pose drawn; or back."""
    a = math.radians(ARM_OUT) * (1 if back else -1)
    u, v = y - ARM_Y, z - SHOULDER_Z
    return ARM_Y + u * math.cos(a) - v * math.sin(a), SHOULDER_Z + u * math.sin(a) + v * math.cos(a)


def foot(x, y, z):
    r = np.array(FOOT, float)
    w, t = np.interp(x, r[:, 0], r[:, 1]), np.interp(x, r[:, 0], r[:, 2])
    v = y - HIP_Y + 0.02
    rho = (np.abs(v / w) ** 2.6 + np.abs(np.maximum(z, 0) / t) ** 2.6) ** (1 / 2.6)
    q = np.hypot(v, z)
    d = q - q / np.maximum(rho, 1e-4)
    return smax(smax(smax(d, x - r[-1, 0], 34), r[0, 0] - x, 34), -z, 6)


def round_part(name, tri, mod):
    """A part's rounded block, MARGIN larger all round: (box of it, field)."""
    p = tri.reshape(-1, 3)
    lo, hi = p.min(0) - MARGIN, p.max(0) + MARGIN
    if mod:
        ax = int(np.argmax(np.abs(mod["out"])))
        c, half = (lo + hi) / 2, (hi - lo)[ax] / 2
        rad = max((hi - lo)[i] / 2 for i in range(3) if i != ax)
        r = 20.0 if name.startswith(("l_shoulder", "l_hip_roll", "trunk")) else 6.0
        g = (r - 6.0) * (1 - 0.5 ** 0.5)          # a rounder edge has to stand further off to hold the same corner
        return lo - g, hi + g, lambda x, y, z: rcyl(x, y, z, c, ax, half + g, rad + g, r)
    r = 34.0 if name.startswith("pack") else 6.0
    r = min(r, (hi - lo).min() / 2 - 1)
    g = max(r - 6.0, 0) * (1 - 3 ** -0.5)
    lo, hi = lo - g, hi + g
    return lo, hi, lambda x, y, z: rbox(x, y, z, lo, hi, r)


def body(parts, lay):
    """The field on the left half of the grid, y from 0."""
    xs, ys, zs = np.arange(-190, 200, STEP), np.arange(-5 * STEP, 420, STEP), np.arange(-4 * STEP, 1670, STEP)
    mods = {m["name"]: m for m in lay["modules"]}
    shape = (len(xs), len(ys), len(zs))
    big = np.full(shape, 60.0, "f4")

    def add(field, lo, hi, fn, k, arm=False):
        """Join fn to field over the part of the grid it can reach."""
        lo, hi = np.array(lo, float) - k - 8, np.array(hi, float) + k + 8
        if arm:
            c = np.array([swing(y, z, True) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
            lo[1:], hi[1:] = c.min(0), c.max(0)
        i, j, m = (slice(max(int(np.searchsorted(g, a)), 0), int(np.searchsorted(g, b)) + 1) for g, a, b in zip((xs, ys, zs), lo, hi))
        if min(len(xs[i]), len(ys[j]), len(zs[m])) == 0:
            return
        x, y, z = np.meshgrid(xs[i].astype("f4"), ys[j].astype("f4"), zs[m].astype("f4"), indexing="ij", sparse=True)
        if arm:
            y, z = swing(y, z)
        field[i, j, m] = smin(field[i, j, m], fn(x, y, z).astype("f4"), k)

    trunk, limb = big.copy(), big.copy()

    def points(keep, near):
        q = np.concatenate([v.reshape(-1, 3) for k, v in parts.items() if k.startswith("l_") and keep(k)])
        e = np.concatenate([(v + np.roll(v, 1, 1)).reshape(-1, 3) / 2 for k, v in parts.items() if k.startswith("l_") and keep(k)])
        q = np.concatenate([q, e])
        return q[(q[:, 2] > near[0]) & (q[:, 2] < near[1])]
    t, l, a, n, jw = Loft(TRUNK), Loft(LEG), Loft(ARM), Loft(NECK), Loft(JAW, 8.0)
    l.fit(points(lambda k: not of_arm(k) and "shoulder" not in k, (22, 790)))
    a.fit(points(of_arm, (760, 1412)))
    print("@@ widened over the concept's section: leg %.2f, arm %.2f" % (l.most, a.most))
    add(trunk, (-160, -5, 800), (130, 170, 1470), t, 1)
    add(trunk, (-125, -5, 15), (125, 185, 960), l, 34)
    add(trunk, (-130, -5, 0), (130, 160, 90), foot, 40)
    add(trunk, (-70, -5, 1410), (60, 70, 1560), n, 30)
    head = big.copy()
    add(head, (-100, -5, 1470), (100, 90, 1655), lambda x, y, z: ellipsoid(x, y, z, (-3, 0, 1567), (90, 74, 83)), 1)
    add(head, (-100, -5, 1440), (110, 90, 1610), lambda x, y, z: jw(x, y, z, 12.0), 26)
    add(head, (60, -5, 1480), (110, 20, 1540), lambda x, y, z: ellipsoid(x, y, z, (83, 0, 1511), (10, 7, 15)), 15)
    trunk = smin(trunk, head, 12)
    add(limb, (-75, 120, 760), (75, 260, 1425), a, 1, True)
    for name, tri in parts.items():
        if name.startswith("r_"):
            continue
        q = tri.reshape(-1, 3)[:, 2]
        if (of_arm(name) and q.max() < 1300) or (not of_arm(name) and q.max() < 790):
            continue                            # the leg's and the arm's sections already hold it
        lo, hi, fn = round_part(name, tri, mods.get(name))
        if hi[1] < -6 * STEP:
            continue
        add(limb if of_arm(name) else trunk, lo, hi, fn, 60 if name.startswith("pack") else 26, of_arm(name))
    # At the shoulder arm and trunk flow together; below the armpit they stay apart.
    k = np.interp(zs, (1250, 1330), (2.0, 46.0)).astype("f4")[None, None, :]
    free = zs < 1200
    return (xs, ys, zs), smin(trunk, limb, k), 2 * float(np.maximum(trunk, limb)[:, :, free].min())


# -- lines ---------------------------------------------------------------------

def lines(p):
    """Signed distances, mm, to where panels part, by vertex: joints and seams."""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    ay, az = swing(y, z)
    arm = (az < 1300) & (ay > 128) & (y > 0.5 * (150 + 0.14 * (1351 - z)))
    front = np.clip(x / 60 + 0.5, 0, 1)
    out = {}

    def put(name, s, off):
        """off: 0 where the line runs, growing past its ends, where it fades."""
        out[name] = np.sign(s) * np.sqrt(s * s + (12 * np.maximum(off, 0)) ** 2) + (s == 0) * 1e-3
    A, T = np.where(arm, 0, 99.0), np.where(arm, 99.0, 0)
    # trunk and hips
    hip = z - (front * (808 + 0.92 * np.maximum(y - 14, 0)) + (1 - front) * (800 + 0.55 * np.maximum(y - 14, 0)))
    pel = z - (front * (948 + 108 * (y / 130) ** 1.7) + (1 - front) * (1018 + 38 * (y / 130) ** 2))
    rib = z - (front * (1136 + 22 * (y / 130) ** 2) + (1 - front) * (1126 + 32 * (y / 130) ** 2))
    chest = z - (front * (1192 + 40 * (y / 130) ** 2) + (1 - front) * 1232)
    put("j1", np.where(z > 760, hip, 99), np.maximum(T, 12 - y))
    put("j2", np.where(z > 990, np.where(z > 1094, rib, pel), pel), T)
    put("j3", np.where(z > 1300, y - (133 + 0.10 * (z - 1351)), chest), np.where(z > 1300, 0, T))
    # legs and arms: rings
    kneecap = (np.sqrt(((y - 90) / 41) ** 2 + ((z - 470) / np.where(z > 470, 78, 66)) ** 2) - 1) * 41
    put("j4", np.where(arm, az - (1051 + 0.35 * x), kneecap), np.where(arm, 0, np.maximum(0, 200 - z) + np.maximum(0, z - 640)))
    put("j5", np.where(arm, az - 905, np.where(z > 60, z - 122, 60)), np.where(arm, 0, np.maximum(0, z - 300)))
    put("j6", np.where(arm, az - (1212 + 0.25 * (ay - 190)), np.where(z > 1380, z - (1470 + 0.18 * x), z - 94)), np.where(arm, 0, np.where((z > 1380) & (x > 34), 99, np.maximum(0, np.where(z > 1380, 0, z - 110)))))
    # seams
    put("s1", np.where(z > 1000, p[:, 1], y - 90), np.where(z > 1000, np.where(x > 0, np.maximum(1040 - z, z - 1150), np.where(z > 1480, 0, 99)), np.where(x < 0, np.maximum(z - 380, 150 - z), 99)) + np.where(arm, 99, 0))
    put("s2", y - np.where(z > 1090, 26 + 0.10 * (z - 1090) * (z < 1400), 62), np.where(x < -20, np.maximum(1060 - z, z - 1400), 99) + np.where(arm, 99, 0))
    put("s3", z - (690 + 0.10 * (y - 90)), np.where((z < 760) & (z > 620) & ~arm, 0, 99))
    side = (y - (88 + 0.33 * (z - 1040)))
    put("s4", side, np.where((x > 0) & ~arm, np.maximum(1030 - z, z - 1190), 99))
    put("s5", np.where(z < 800, y - (112 - 0.28 * (z - 700)), 99), np.where(~arm & (x > 0), np.maximum(560 - z, z - 850), 99))
    return out


def zones(p):
    """Signed, below 0 inside: the camera's dark window, the eyes and what rims them, the ankle's ring."""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    up = z > 1460
    q = np.hypot(np.maximum(y - (CAMERA[0] / 2 - 8), 0), np.maximum(np.abs(z - CAMERA_Z) - (CAMERA[1] / 2 - 8), 0)) - 14
    e = lambda w, h: (np.sqrt(((y - EYE_Y) / w) ** 2 + ((z - EYE_Z - 0.14 * (y - EYE_Y)) / h) ** 2) - 1) * h
    return {"band": np.where(up & (x > 0), q, 60), "eye": np.where(up & (x > 30), e(12.5, 5.5), 60),
            "lid": np.where(up & (x > 30), e(16.0, 7.8), 60), "ankle": np.where(z < 160, np.abs(z - 108) - 13, 60)}


# -- Blender -------------------------------------------------------------------

def to_blender(p):
    """x forward, y left, mm -> the front toward -Y, m."""
    return np.stack([p[..., 1], -p[..., 0], p[..., 2]], -1) * 0.001


def main():
    import bpy
    import openvdb
    from mathutils.bvhtree import BVHTree
    a = sys.argv[sys.argv.index("--") + 1:]
    folder, out = pathlib.Path(a[0]), pathlib.Path(a[1])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    parts, lay = load_parts(folder)
    (xs, ys, zs), half, gap = body(parts, lay)
    j0 = 5                                              # the column at y = 0
    full = np.concatenate([half[:, :j0:-1], half[:, j0:]], 1)
    g = openvdb.FloatGrid(60.0)
    g.copyFromArray(np.ascontiguousarray(full))
    got = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    pts, quads = got[0], got[-1]
    p = pts * STEP + np.array([xs[0], -ys[-1], zs[0]])
    p[:, 2] = np.maximum(p[:, 2], 0.0)
    me = bpy.data.meshes.new("form")
    v = to_blender(p)
    me.from_pydata(v.tolist(), [], quads.tolist())
    me.update()
    for n, s in {**lines(p), **zones(p)}.items():
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", s.astype("f4"))
    me.shade_smooth()
    ob = bpy.data.objects.new("form", me)
    bpy.context.scene.collection.objects.link(ob)
    area = sum(f.area for f in me.polygons)
    col = bpy.data.collections.new("parts")
    bpy.context.scene.collection.children.link(col)
    tree = BVHTree.FromPolygons(v.tolist(), quads.tolist())
    least = {}
    for name, tri in parts.items():
        q = tri.copy()
        if of_arm(name):
            s = 1 if name.startswith("l_") else -1
            y, z = swing(q[..., 1] * s, q[..., 2], True)
            q[..., 1], q[..., 2] = y * s, z
        w = to_blender(q)
        m = bpy.data.meshes.new(name)
        m.from_pydata(w.reshape(-1, 3).tolist(), [], np.arange(len(w) * 3).reshape(-1, 3).tolist())
        col.objects.link(bpy.data.objects.new(name, m))
        u = np.unique(np.round(w.reshape(-1, 3), 4), axis=0)
        d = []
        for c in u[:: max(1, len(u) // 400)]:
            loc, nor, _, dist = tree.find_nearest(c.tolist())
            d.append(dist * 1000 * (1 if (loc - type(loc)(c.tolist())).dot(nor) >= 0 else -1))
        least[name] = min(d)
    # one closed surface: every edge between two faces, every face reached from the first
    ed = np.sort(np.stack([quads, np.roll(quads, -1, 1)], -1).reshape(-1, 2), 1)
    _, count = np.unique(ed, axis=0, return_counts=True)
    lab = np.arange(len(p))
    while True:
        a, b = lab[ed[:, 0]], lab[ed[:, 1]]
        if (a == b).all():
            break
        m = np.minimum(a, b)
        np.minimum.at(lab, a, m)
        np.minimum.at(lab, b, m)
        lab = lab[lab]
    ids, at = np.unique(lab, return_inverse=True)
    pieces = len(ids)
    for k in np.argsort(np.bincount(at))[:-1][:4]:
        print("@@ a loose piece at x %.0f y %.0f z %.0f, %d vertices" % (*p[at == k].mean(0), (at == k).sum()))
    print("@@ edges not between two faces %d, pieces %d" % ((count != 2).sum(), pieces))
    worst = sorted(least.items(), key=lambda i: i[1])[:8]
    print("@@ vertices %d, faces %d" % (len(p), len(quads)))
    print("@@ size mm: across %.0f, deep %.0f, high %.0f" % tuple(np.ptp(p, 0)[[1, 0, 2]]))
    print("@@ skin %.2f m2, cover over all of it %.2f kg" % (area, area * COVER_KG_M2))
    print("@@ arm to body, arms %.0f deg out: about %.0f mm" % (ARM_OUT, gap))
    print("@@ least from a part to the surface, mm:", ", ".join("%s %.1f" % i for i in worst))
    for n, z in (("shoulders", 1351), ("ribs", 1200), ("waist", 1080), ("hips", 900), ("thigh", 700), ("knee", 466), ("calf", 266), ("ankle", 128), ("neck", 1475)):
        q = p[(np.abs(p[:, 2] - z) < 2)]
        if n in ("ribs", "waist", "hips"):
            q = q[np.abs(q[:, 1]) < (168 if n == "hips" else 158)]
        if n in ("thigh", "knee", "calf", "ankle"):
            q = q[(q[:, 1] > 0) & (q[:, 1] < 168)]
        if len(q):
            print("@@ %-10s z %4d  across %4.0f  deep %4.0f" % (n, z, np.ptp(q[:, 1]), np.ptp(q[:, 0])))
    if worst[0][1] < MARGIN - 1.0:
        sys.exit("a part comes closer than %.0f mm to the surface: %s" % (MARGIN - 1, worst[0]))
    if pieces != 1 or (count != 2).any():
        sys.exit("the surface is not one closed piece")
    bpy.ops.wm.save_as_mainfile(filepath=str(out))


if __name__ == "__main__":
    main()
