#!/usr/bin/env python3
"""The ten cables of GEMs-v0's neck, from the chest's top plate to the head, in one drawn way.

    python3 neck.py             each cable's tightest bend over the neck's whole travel, what it comes nearest to, and the neck's girth

Eight go up to the head, four on each side of the neck in one flat row, close to the axis neck pitch turns about: there the head's
turning and nodding moves their ends least. Two end on the neck itself, at neck pitch's module, and go up behind it, so only neck yaw
moves them. Between its clamps a cable hangs free and takes the shape of least bending for its length, kept off the frame's parts, off
the other cables and inside the neck's cover, which reaches from the chest's top plate to the chin; below it the eight pass through slots in
that plate, beside the compute module, to clamps in the chest. From upright the neck is turned step by step and the cables follow. Their weight, their
own set, friction and twist are left out. The drawing needs numpy; the check needs scipy too.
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
import wires as w

# Coaxial cables, whose makers' figures are not in wires.py: diameter, least bending radius while it moves, mm
COAX = {"GMSL2 coax": (2.8, 42.0),       # Orbbec's page of its FAKRA cables: 15 diameters while it moves
        "antenna coax": (1.4, 7.0)}      # the lead of Taoglas's FXUB85; 5 diameters, assumed

# Each cable: what it carries, its type, the link it ends on; the clamp in the chest: x, y, z, and how far it leans forward and to
# the left, rad; the clamp at its other end in that link's own axes at rest, the same; the length between the two, mm.
CABLES = (
    ("12 and 24 V", w.P7, "head", (-23.063, 56.456, 1440, 0.385, 0.095), (-8.407, 57.995, 1640, -0.274, -0.092), 222.9),
    ("network", w.G, "head", (-5.603, 60.007, 1440, 0.072, -0.137), (-1.179, 59.642, 1640, -0.362, 0.03), 221.2),
    ("stop button", w.W, "head", (-1.846, 54.356, 1440, 0.09, -0.07), (4.023, 59.642, 1640, -0.376, 0.094), 223.9),
    ("mobile antenna 1", "antenna coax", "head", (-12.269, 50.888, 1440, 0.172, -0.215), (-6.27, 51.206, 1640, -0.433, 0.029), 218.3),
    ("depth camera", "GMSL2 coax", "head", (-11.178, -57.874, 1440, 0.385, 0.123), (-6.478, -62.329, 1640, -0.41, -0.348), 221.8),
    ("EtherCAT", w.T, "head", (-6.022, -60.717, 1440, 0.339, 0.218), (-1.635, -62.358, 1640, -0.427, -0.31), 225),
    ("IMU", w.W, "head", (4.715, -59.034, 1440, 0.186, 0.233), (7.455, -62.358, 1640, -0.351, -0.338), 225.9),
    ("mobile antenna 2", "antenna coax", "head", (-16.692, -55.895, 1440, 0.297, 0.005), (-8.3, -59.624, 1640, -0.354, -0.055), 221.7),
    ("neck pitch's motor", w.S5, "neck", (-46, 2.928, 1474, 0.5, 0.563), (-32.099, -1.089, 1570, -0.138, -0.572), 118.5),
    ("neck pitch's CAN", w.W, "neck", (-44.519, -8.254, 1474, 0.344, 0.643), (-32.372, -10.044, 1570, -0.05, -0.655), 120.1),
)
# Their shapes at rest: each curve's control points between the two at either end, which the clamps set, mm
REST = (
    ((-13.46, 56.18, 1461.96), (-3.44, 49.40, 1482.74), (14.14, 41.23, 1507.98), (25.22, 35.95, 1538.23), (25.89, 42.57, 1570.98), (13.46, 57.07, 1597.53), (-0.29, 59.30, 1617.50)),
    ((-2.32, 55.57, 1463.14), (5.85, 47.85, 1484.26), (21.46, 36.66, 1509.41), (32.63, 32.88, 1539.72), (32.67, 38.77, 1571.96), (21.68, 50.66, 1599.72), (8.55, 57.08, 1618.45)),
    ((2.43, 52.32, 1463.61), (12.82, 47.80, 1485.21), (29.68, 35.06, 1509.41), (40.37, 29.51, 1540.20), (39.19, 33.65, 1573.12), (27.99, 46.04, 1601.16), (14.22, 55.37, 1618.54)),
    ((-8.52, 50.38, 1463.30), (5.01, 47.91, 1483.40), (13.20, 33.69, 1510.60), (20.94, 31.43, 1541.56), (22.37, 37.97, 1572.51), (19.46, 54.14, 1600.05), (2.72, 58.96, 1619.40)),
    ((-1.26, -54.42, 1461.35), (10.80, -49.04, 1481.08), (24.82, -41.69, 1508.68), (31.61, -37.72, 1540.03), (27.87, -39.60, 1572.20), (15.59, -46.88, 1600.89), (3.82, -54.71, 1619.97)),
    ((3.34, -55.16, 1461.57), (15.52, -48.27, 1481.16), (30.66, -39.28, 1508.20), (38.64, -35.03, 1539.88), (35.21, -37.91, 1572.66), (22.24, -46.64, 1601.26), (9.28, -55.11, 1619.73)),
    ((10.98, -53.54, 1462.79), (22.23, -48.34, 1483.75), (37.74, -35.54, 1509.21), (45.69, -28.60, 1540.78), (42.25, -31.29, 1573.89), (29.64, -42.40, 1602.14), (17.10, -53.68, 1619.48)),
    ((-8.37, -55.09, 1462.29), (4.59, -53.52, 1482.38), (21.54, -43.69, 1507.65), (28.61, -36.33, 1538.69), (24.44, -38.84, 1571.19), (13.28, -51.87, 1598.48), (-0.46, -55.95, 1617.78)),
    ((-39.74, 9.45, 1482.95), (-33.32, 17.13, 1490.70), (-26.10, 25.85, 1503.66), (-22.06, 29.08, 1520.55), (-22.68, 24.59, 1537.58), (-26.52, 14.83, 1551.15), (-29.86, 6.32, 1559.90)),
    ((-40.10, -0.32, 1483.15), (-35.62, 8.94, 1490.83), (-30.66, 19.36, 1503.94), (-27.65, 23.47, 1521.13), (-27.58, 18.73, 1538.40), (-29.68, 7.93, 1551.89), (-31.39, -1.62, 1560.29)),
)
COVER = {1: 53.0, -1: 55.0, 2: 49.0}        # mm from the yaw axis: how far out the neck's cover lets the cables lie, on the left, the right, behind
FOOT, TOP = 1478.0, 1572.0               # mm up: the neck's cover holds the cables in between the two; below is the chest, above the head

YAW, PITCH = 75.0, 40.0
NC = 11                                  # control points of a curve of degree 4
KNOTS = np.r_[[0.0] * 5, np.linspace(0, 1, NC - 3)[1:-1], [1.0] * 5]


def basis(u, k=0, deg=4, knots=KNOTS):
    """The B-splines' values, or their k-th derivatives, at u: one row for each u."""
    u = np.minimum(np.asarray(u, float), 1 - 1e-12)
    n = [np.where((knots[i] <= u) & (u < knots[i + 1]), 1.0, 0.0) for i in range(len(knots) - 1)]
    for d in range(1, deg + 1):
        out = []
        for i in range(len(n) - 1):
            a, b = knots[i + d] - knots[i], knots[i + d + 1] - knots[i + 1]
            if d > deg - k:              # the last k raisings are derivatives
                out.append(d * ((n[i] / a if a else 0.0) - (n[i + 1] / b if b else 0.0)))
            else:
                out.append(((u - knots[i]) / a * n[i] if a else 0.0) + ((knots[i + d + 1] - u) / b * n[i + 1] if b else 0.0))
        n = [np.broadcast_to(v, u.shape) for v in out]
    return np.stack(n, 1)


def size(c):
    """Diameter and least radius."""
    return COAX[c[1]] if c[1] in COAX else (w.CABLES[c[1]][1], w.CABLES[c[1]][1] * w.CABLES[c[1]][3])


def heading(a, b):
    return np.array([math.sin(a), math.sin(b) * math.cos(a), math.cos(a) * math.cos(b)])


def side(c):
    return 2 if c[2] == "neck" else 1 if c[3][1] > 0 else -1


def full(c, inner, t):
    """All control points of a cable, the link it ends on standing as t."""
    r = t[c[2]]
    a, b = np.array(c[3][:3]), r[:3, :3] @ np.array(c[4][:3]) + r[:3, 3]
    h = KNOTS[5] / 4 * c[5]
    return np.vstack([a, a + h * heading(*c[3][3:]), inner, b - h * r[:3, :3] @ heading(*c[4][3:]), b])


def pieces():
    """The cables at rest as short round pieces: name, link, ends, radius, whether it moves, type."""
    import waist
    t, a = f.pose({}), basis(np.linspace(0, 1, 61))
    for c, inner in zip(CABLES, REST):
        r = size(c)[0] / 2
        x = waist.thinned(a @ full(c, np.array(inner), t))
        for i, (p, q) in enumerate(zip(x, x[1:])):
            yield "loop, neck, %s, %d" % (c[0], i + 1), "torso", tuple(map(float, p)), tuple(map(float, q)), r, True, c[1]


# -- the check ---------------------------------------------------------------------------
GAP, OFF = 0.6, 0.8                      # mm the shapes try to keep between two cables, and to a part
NP = 49
A = [basis(np.linspace(0, 1, NP), k) for k in (0, 1, 2)]
W = np.r_[0.5, np.ones(NP - 2), 0.5] / (NP - 1)
THICK = {"head arm": -11.0, "neck cradle, end": 11.0}      # thin plates at the pitch module's ends, taken as solid inward, where the module is


class Way:
    """The parts round the neck and the cables among them."""

    def __init__(self):
        self.body = b = f.Body()
        rest = b.at({})
        self.use = []
        for i, p in enumerate(b.parts):
            if p["link"] in ("torso", "neck", "head") and p["cat"] not in ("harness", "loop", "tray"):
                s = b.data[i][2]
                e = np.abs(rest[i][1]) @ (np.array(s[1]) if s[0] == "box" else np.array([s[1], s[1], s[2]]))
                lo, hi = rest[i][0] - e, rest[i][0] + e
                if hi[2] > 1436 and lo[2] < 1680 and lo[0] < 60 and hi[0] > -70 and p["name"].split(",")[0] != "antenna" or p["name"].startswith("antenna, Wi-Fi"):
                    if p["name"].startswith(("shoulder", "router")):      # beyond the chest's side plates, and above the clamps
                        continue
                    self.use.append(i)
        self.names = [b.parts[i]["name"] for i in self.use]
        self.d = np.array([size(c)[0] for c in CABLES])
        self.need = np.array([size(c)[1] for c in CABLES])
        self.long = np.array([c[5] for c in CABLES], float)
        self.out = np.array([COVER[side(c)] for c in CABLES])
        self.own = np.repeat(np.arange(len(CABLES)), NP)
        self.far = np.where(self.own[:, None] < self.own[None], (self.d[self.own][:, None] + self.d[self.own][None]) / 2 + GAP, 0.0)
        self.free = np.tile(np.r_[0, 0, np.ones(NP - 4), 0, 0], len(CABLES))

    def scene(self, yaw, pitch):
        q = dict(neck_yaw=yaw, neck_pitch=pitch)
        at = self.body.at(q)
        got = []
        for i, n in zip(self.use, self.names):
            (c, r), s = at[i], self.body.data[i][2]
            if n in THICK:
                c, s = c + r @ np.array([0, THICK[n], 0]), ("box", np.array(s[1]) + [0, abs(THICK[n]), 0])
            got.append((c, r, s))
        return f.pose(q), got

    def room(self, x, parts):
        """From the points x to each part: distance, and which way is out."""
        d, g = [], []
        for c, r, s in parts:
            p = (x - c) @ r
            if s[0] == "box":
                q = np.abs(p) - s[1]
                o = np.maximum(q, 0)
                n = np.linalg.norm(o, axis=1)
                v = np.where((n > 0)[:, None], o / np.maximum(n, 1e-9)[:, None], np.eye(3)[q.argmax(1)]) * np.where(p < 0, -1, 1)
                n = np.where(n > 0, n, q.max(1))
            else:
                rad = np.maximum(np.hypot(p[:, 0], p[:, 1]), 1e-9)
                q = np.stack([rad - s[1], np.abs(p[:, 2]) - s[2]], 1)
                o = np.maximum(q, 0)
                n = np.linalg.norm(o, axis=1)
                k = np.where((n > 0)[:, None], o / np.maximum(n, 1e-9)[:, None], np.eye(2)[q.argmax(1)])
                v = np.stack([p[:, 0] / rad * k[:, 0], p[:, 1] / rad * k[:, 0], k[:, 1] * np.where(p[:, 2] < 0, -1, 1)], 1)
                n = np.where(n > 0, n, q.max(1))
            d.append(n)
            g.append(v @ r.T)
        return np.array(d), np.array(g)

    def points(self, inner, t):
        return np.array([full(c, x, t) for c, x in zip(CABLES, inner)])

    def solve(self, inner, scene, push, hold, steps):
        """The shapes of least bending in this posture, from those given."""
        from scipy.optimize import minimize
        t, parts = scene
        fixed = self.points(inner, t)
        half = self.d[self.own] / 2
        bend = 25 * (self.need / self.long ** 2) ** 2

        def energy(v):
            fixed[:, 2:-2] = v.reshape(-1, NC - 4, 3)
            x, dx, ddx = (np.einsum("uc,ncx->nux", a, fixed) for a in A)
            n = np.maximum(np.linalg.norm(dx, axis=2), 1e-9)
            e = n / self.long[:, None] - 1
            val = hold * (W * e ** 2).sum() + (bend[:, None] * W * (ddx ** 2).sum(2)).sum()
            gd, gb = (2 * hold * W * e / self.long[:, None] / n)[..., None] * dx, (2 * bend[:, None] * W)[..., None] * ddx
            p = x.reshape(-1, 3)
            d, g = self.room(p, parts)
            m = np.maximum(half + OFF - d, 0) * self.free
            val += push * (m ** 2).sum()
            gp = -2 * push * (m[..., None] * g).sum(0)
            rho = np.maximum(np.hypot(p[:, 0], p[:, 1]), 1e-9)
            up, down = np.clip((TOP - p[:, 2]) / 6, 0, 1), np.clip((p[:, 2] - FOOT) / 6, 0, 1)
            z = up * down
            m = np.maximum(rho - self.out[self.own] + half, 0)
            val += push * (z * m ** 2).sum()
            gp[:, :2] += (2 * push * z * m / rho)[:, None] * p[:, :2]
            gp[:, 2] += push * m ** 2 / 6 * (1.0 * ((down > 0) & (down < 1)) - 1.0 * ((up > 0) & (up < 1)))
            i, j = np.nonzero(((p ** 2).sum(1)[:, None] + (p ** 2).sum(1)[None] - 2 * p @ p.T < self.far ** 2) & (self.far > 0))
            if len(i):
                w = p[i] - p[j]
                n = np.maximum(np.linalg.norm(w, axis=1), 1e-6)
                m = self.far[i, j] - n
                val += push * (m ** 2).sum()
                w = (-2 * push * m / n)[:, None] * w
                np.add.at(gp, i, w)
                np.add.at(gp, j, -w)
            g = np.einsum("uc,nux->ncx", A[0], gp.reshape(x.shape)) + np.einsum("uc,nux->ncx", A[1], gd) + np.einsum("uc,nux->ncx", A[2], gb)
            return val, g[:, 2:-2].ravel()

        r = minimize(energy, np.asarray(inner).ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=steps, maxfun=2 * steps, maxcor=20))
        return r.x.reshape(-1, NC - 4, 3)

    def carried(self, inner, a, b):
        """The shapes taken along as the ends go from the posture a to b, each point by its share of the way."""
        u = ((np.arange(2, NC - 2) - 1) / (NC - 3))[:, None]
        return np.array([x + u * (full(c, x, b)[-1] - full(c, x, a)[-1]) for c, x in zip(CABLES, inner)])

    def measure(self, inner, scene):
        """Sampled finely, for each cable: least radius, room to the parts, which, to the other cables, how far out, how much longer than it is."""
        t, parts = scene
        u = np.linspace(0, 1, 161)
        x, dx, ddx = (np.einsum("uc,ncx->nux", basis(u, k), self.points(inner, t)) for k in (0, 1, 2))
        n = np.linalg.norm(dx, axis=2)
        out = []
        for i in range(len(CABLES)):
            r = (n[i] ** 3 / np.maximum(np.linalg.norm(np.cross(dx[i], ddx[i]), axis=1), 1e-9)).min()
            d = self.room(x[i, 6:-6], parts)[0].min(1) - self.d[i] / 2
            other = min((float(np.linalg.norm(x[i][:, None] - x[k][None], axis=2).min() - (self.d[i] + self.d[k]) / 2), CABLES[k][0]) for k in range(len(CABLES)) if k != i)
            low = x[i][(x[i][:, 2] < TOP - 6) & (x[i][:, 2] > FOOT + 6)]
            out.append((float(r), float(d.min()), self.names[int(d.argmin())], *other, float(np.hypot(low[:, 0], low[:, 1]).max() + self.d[i] / 2),
                        float(np.linalg.norm(np.diff(x[i], axis=0), axis=1).sum() / self.long[i] - 1)))
        return out, x


STEPS = 4


def branch(yaw, start, s):
    """The pitch angles to one side, s, at one angle of yaw: the cables' figures and lines."""
    way, out = Way(), []
    inner, old = start, way.scene(yaw, 0.0)
    for k in range(0 if s > 0 else 1, STEPS + 1):
        pitch = s * PITCH * k / STEPS
        new = way.scene(yaw, pitch)
        inner = way.solve(way.carried(inner, old[0], new[0]), new, 3.0, 5e3, 60)
        fine = way.solve(inner, new, 30.0, 1e5, 160)
        out.append(((yaw, pitch), *way.measure(fine, new)))
        old = new
    return out


def sweep():
    way = Way()
    turned = {0.0: np.array(REST)}
    for s in (1, -1):
        inner, old = turned[0.0], way.scene(0.0, 0.0)
        for k in range(1, STEPS + 1):
            new = way.scene(s * YAW * k / STEPS, 0.0)
            turned[s * YAW * k / STEPS] = inner = way.solve(way.carried(inner, old[0], new[0]), new, 3.0, 5e3, 60)
            old = new
    with cf.ProcessPoolExecutor(min(18, os.cpu_count())) as pool:
        return [v for x in pool.map(branch, *zip(*((y, x, s) for y, x in sorted(turned.items()) for s in (1, -1)))) for v in x]


def hull(p):
    """The convex outline round flat points."""
    p = sorted(set(map(tuple, np.round(p, 3))))
    turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out = []
    for run in (p, p[::-1]):
        k = []
        for v in run:
            while len(k) > 1 and turn(k[-2], k[-1], v) <= 0:
                k.pop()
            k.append(v)
        out += k[:-1]
    return np.array(out)


def girth(got, lo, hi, cover=5.0):
    """Round all the cables' places at a height, with the cover over them: mm round, deep, wide."""
    th = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    ring, p = np.stack([np.cos(th), np.sin(th)], 1), []
    for _, _, x in got:
        for c, line in zip(CABLES, x):
            v = line[(line[:, 2] >= lo) & (line[:, 2] < hi)][::3, :2]
            p.append((v[:, None] + ring[None] * (size(c)[0] / 2 + cover)).reshape(-1, 2))
    h = hull(np.concatenate(p))
    return np.linalg.norm(np.diff(np.vstack([h, h[:1]]), axis=0), axis=1).sum(), *np.ptp(h, axis=0)


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    got, bad = sweep(), 0
    print("over %d postures, neck yaw %.0f and neck pitch %.0f deg each way:" % (len(got), YAW, PITCH))
    print("cable                         type                 length  least radius / asked, at yaw, pitch   nearest part         nearest cable    longer by")
    for i, c in enumerate(CABLES):
        rows = [(q, m[i]) for q, m, _ in got]
        need = size(c)[1]
        q, r = min(((v[0], q) for q, v in rows))[::-1]
        part, cable = min((v[1], v[2]) for _, v in rows), min((v[3], v[4]) for _, v in rows)
        more = max((v[6] for _, v in rows), key=abs)
        print("  %-27s %-20s %4.0f mm   %5.1f / %4.1f  %4.0f %4.0f   %5.1f %-18s %5.1f %-18s %5.1f%%" % (c[0], c[1], c[5], r, need, *q, *part, *cable, 100 * more))
        bad += r < need or part[0] < -0.5 or cable[0] < -0.5
    for lo, hi in ((1484, 1500), (1500, 1520), (1520, 1545), (1545, 1570)):
        print("  %d to %d mm up: %.0f mm round, over a cover of 5 mm; %.0f deep, %.0f wide" % (lo, hi, *girth(got, lo, hi)))
    return bad


if __name__ == "__main__":
    sys.exit(int(main() > 0))
