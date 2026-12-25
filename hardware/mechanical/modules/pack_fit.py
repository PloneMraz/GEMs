#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Room for GEMs-v1's battery pack: how many catalogue pouch cells fit in each part of
the trunk, around the joint modules of layout.csv (plan M-2, D-5).

    python3 hardware/mechanical/modules/pack_fit.py            # needs numpy
    python3 hardware/mechanical/modules/pack_fit.py --layout   # write pack.csv: the pack, cell by cell
    python3 hardware/mechanical/modules/pack_fit.py --turn     # the joints turned, the pack against the modules

It reads and writes versions/v1/cad/. GEMs-v0's pack is placed in ../frame, 24
cells in the chest and 12 in each thigh (plan D-23).

Cells are boxes at their largest printed tolerance with 0.5 mm between faces, laid
by a greedy lattice in free space 2 mm fine. Nothing is kept for walls, terminals,
cooling, compression, a crush zone or a vent, so a real pack holds less; the fill
is not optimal either, so a better lattice holds somewhat more. 4 mm is kept
from every module, 10 from hip pitch, which turns, 18 from the trunk's own,
which turn against the segment, and the circle the neck pitch module sweeps.
"""

import argparse
import itertools
import math
import os
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ap = argparse.ArgumentParser(description="room for the battery pack")
ap.add_argument("--version", choices=("v1",), default="v1")
ap.add_argument("--layout", action="store_true", help="write pack.csv")
ap.add_argument("--turn", action="store_true", help="the joints turned, the pack against the modules")
ARGS = ap.parse_args()
os.environ["GEMS_MODULES_VERSION"] = ARGS.version      # before generate_modules is read
import generate_modules as g  # noqa: E402

S = 2.0
# Amprius product catalogue, Q4 2026: length, width, thickness at 30% charge
# with their tolerances, mm; Wh typical; g
CELLS = {"SA147 (preliminary)": (58.0, 51.0, 5.9 + 0.5, 15.0, 33.6),
         "SA03": (139.6, 54.0, 6.57 + 0.5, 40.26, 102.0)}
# The trunk's three segments, mm above the pelvis: where lumbar ends, lower thoracic ends, the torso ends.
Z1, Z2, Z3 = (1000 * sum(g.gu.SEG[k]["h"] for k in g.gu.TRUNK[:n]) for n in (1, 2, 3))
PELVIS = 1000 * g.gu.SEG["pelvis"]["h"]
ZONES = [  # name, x from, x to, half width, z from, z to, mm in the URDF frame
    ("upper torso, back to -100", -100, 40, 124, Z2 + 20, Z3 - 6),
    ("upper torso, back to -125", -125, 40, 124, Z2 + 20, Z3 - 6),
    ("upper torso, back to -150", -150, 40, 124, Z2 + 20, Z3 - 6),
    ("upper torso, back to -180", -180, 40, 124, Z2 + 20, Z3 - 6),
    ("lower thoracic, back to -125", -125, 100, 155, Z1 + 15, Z2 - 15),
    ("lumbar, back to -125", -125, 100, 155, 15, Z1 - 15),
    ("pelvis, back to -125", -125, 85, 135, 5 - PELVIS, -8),
]


def free(x0, x1, yh, z0, z1, rows):
    X, Y, Z = (np.arange(a + S / 2, b, S) for a, b in ((x0, x1), (-yh, yh), (z0, z1)))
    p = np.stack(np.meshgrid(X, Y, Z, indexing="ij"), -1)
    ok = np.ones(p.shape[:3], bool)
    for m in rows:
        n = m["name"]
        if any(k in n for k in ("knee", "ankle", "wrist", "elbow")):
            continue
        c, d, r, h = g.cyl(m)
        e = 18.0 if n.startswith("trunk") else 10.0 if n.endswith("hip_pitch") else 4.0
        w = p - np.array(c)
        t = (w * np.array(d)).sum(-1)
        rad = np.sqrt(np.maximum(0, (w ** 2).sum(-1) - t * t))
        ok &= ~((np.abs(t) < h / 2 + e) & (rad < r + e))
    # the neck pitch module, turning with neck yaw about the z axis
    ok &= ~((p[..., 2] > Z3 - 32.0) & (np.hypot(p[..., 0], p[..., 1]) < 52.0))
    return ok


# The pack (spec 03.1, plan M-2): SA03 cells in two boxes, eight of the twelve
# groups in the upper back and four below, 3 mm of wall on every side, the left
# half mirrored: name, zone, cells. The back is a choice: GEMs-v1's at -150 mm
# (2026-11-24); GEMs-v0's, a fifth fewer cells, at -130, where the boxes are filled no tighter.
BACK, CELLS_P = {"v0": -130, "v1": -150}[ARGS.version], g.AT["parallel"]
PACK = [("upper", (BACK, -20, 124, Z2 + 20, Z3 - 6), 8 * CELLS_P), ("lower", (BACK, 40, 155, Z1 + 12, Z2 - 12), 4 * CELLS_P)]
WALL = 3.0


def fill(ok, dims, org=None):
    """The most cells a greedy lattice holds; with `org`, their centres and sizes."""
    best, where = 0, []
    orient = sorted(set(itertools.permutations(dims)))
    for order in itertools.product(orient, repeat=2):
        o, n, at = ok.copy(), 0, []
        for dm in order:
            k = [int(np.ceil(v / S)) for v in dm]
            for x in range(o.shape[0] - k[0] + 1):
                col = o[x:x + k[0]].all(0)
                for y in range(o.shape[1] - k[1] + 1):
                    strip = col[y:y + k[1]].all(0)
                    z = 0
                    while z + k[2] <= o.shape[2]:
                        if strip[z:z + k[2]].all():
                            o[x:x + k[0], y:y + k[1], z:z + k[2]] = False
                            col[y:y + k[1], z:z + k[2]] = False
                            strip[z:z + k[2]] = False
                            n += 1
                            at.append(((x, y, z), k, dm))
                            z += k[2]
                        else:
                            z += 1
        if n > best:
            best, where = n, at
    if org is None:
        return best
    return [(tuple(org[i] + S * (p[i] + k[i] / 2) for i in range(3)), dm) for p, k, dm in where]


def layout(rows):
    out = []
    for name, (x0, x1, yh, z0, z1), n in PACK:
        ok = free(x0 + WALL, x1 - WALL, yh - WALL, z0 + WALL, z1 - WALL, rows)
        a, b, t = CELLS["SA03"][:3]
        at = fill(ok[:, ok.shape[1] // 2:, :], (a, b, t), (x0 + WALL, 0.0, z0 + WALL))
        print("%s: %d of %d cells placed" % (name, n, 2 * len(at)))
        # from the back forward, so that the room left is toward the modules
        at.sort(key=lambda c: (round(c[0][0] - c[1][0] / 2, 1), round(abs(c[0][1]), 1), c[0][2]))
        out += [(name, (c[0], s * c[1], c[2]), d) for c, d in at[:n // 2] for s in (1, -1)]
    return out


def turned(joint):
    """The least distance, mm, from a cell to a module of another link, `joint`
    turned alone through its mechanical travel in steps of 2 degrees, and
    where: the pack's boxes turn with the segments that hold them."""
    robot, joints, rows = g.place()
    lim = next([float(j.find("limit").get(k)) for k in ("lower", "upper")] for j in robot.findall("joint") if j.get("name") == joint)
    share = sum(1 for k in joints.values() if k["mimic"] == joint) + 1
    pts, link = [], []
    for box, c, d in g.pack_cells():
        n = [max(2, int(v / 6) + 2) for v in d]
        q = np.stack(np.meshgrid(*[np.linspace(a - b / 2, a + b / 2, k) for a, b, k in zip(c, d, n)], indexing="ij"), -1).reshape(-1, 3)
        q = q[((np.abs(q - np.array(c)) * 2 - np.array(d)) > -1e-6).any(1)]
        pts.append(q)
        link += [{"upper": "torso", "lower": "spine_thoracic"}[box]] * len(q)
    pts, link = np.concatenate(pts), np.array(link)
    best = (1e9, "", 0.0)
    for a in np.linspace(lim[0], lim[1], max(3, int(math.degrees(lim[1] - lim[0]) * share / 2) + 1)):
        pose = g.fk(joints, {joint: float(a)})
        p = np.empty_like(pts)
        for l in ("torso", "spine_thoracic"):
            r, t = pose[l]
            p[link == l] = pts[link == l] @ np.array(r).T + np.array(t)
        for m in rows:
            c, d, r, h = g.posed(m, pose)
            w = p - np.array(c)
            t = w @ np.array(d)
            rad = np.sqrt(np.maximum(0, (w * w).sum(1) - t * t)) - r
            z = np.abs(t) - h / 2
            v = float((np.hypot(np.maximum(rad, 0), np.maximum(z, 0)) + np.minimum(np.maximum(rad, z), 0)).min())
            best = min(best, (v, m["name"], math.degrees(a) * share))
    return joint, best


def zone_row(z):
    name, x0, x1, yh, z0, z1 = z
    ok = free(x0, x1, yh, z0, z1, g.place()[2])
    cells = []
    for c, (a, b, t, wh, gm) in CELLS.items():
        n = fill(ok, (a, b, t))
        cells.append("%s: %d cells, %.2f kWh" % (c, n, n * wh / 1000))
    return "%-30s free %.1f L   %s" % (name, ok.sum() * S ** 3 / 1e6, "; ".join(cells))


def main():
    rows = g.place()[2]
    if ARGS.turn:
        names = ["trunk_yaw", "trunk_pitch", "trunk_roll", "neck_yaw", "neck_pitch"] + ["l_" + j for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "hip_pitch", "hip_roll", "hip_yaw")]
        with ProcessPoolExecutor() as ex:
            res = list(ex.map(turned, names))
        for j, (v, m, a) in res:
            print("%-16s least %5.1f mm, to %s at %.0f deg" % (j, v, m, a))
        short = [j for j, b in res if b[0] < WALL]
        print("a cell comes within %.0f mm of a module: %s" % (WALL, ", ".join(short) or "never"))
        return 0        # a report: a pose past where two modules already meet counts here too
    if ARGS.layout:
        text = "box,x_mm,y_mm,z_mm,dx_mm,dy_mm,dz_mm\n" + "".join(
            "%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f\n" % ((n,) + c + d) for n, c, d in layout(rows))
        (g.DATA / "pack.csv").write_text(text, encoding="utf-8")
        return 0
    with ProcessPoolExecutor() as ex:
        for line in ex.map(zone_row, ZONES):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
