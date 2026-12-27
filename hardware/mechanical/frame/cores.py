#!/usr/bin/env python3
"""The forty cores of GEMs-v0's waist cables above their last clamp, in one drawn way to the chest's boards.

    python3 cores.py            each core's length and tightest bend, and what they come nearest to: each other, and the chest's parts

Twelve cores of 1.5 mm2: the chest string's six to three connectors on the monitors' board, the motors' six to screw terminals on the front
power board. Twenty-eight thin ones, up through a notch in that board's edge and over into three plugs on top of it. waist-cores.csv holds
the points of each, 1.25 mm apart, found by a relaxation that kept them apart, off the parts and out of bends too tight. All of it is fixed
to the chest, so nothing here moves. Each bend is reckoned twice: by circles through the points, and by a smooth curve through them. Their
stiffness is left out, and real cores will not lie so exactly. Needs numpy, the check scipy too.
"""
import argparse
import csv
import functools
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np

START = 1291.5                           # mm above the floor: where the cables' jackets end, just over the last clamp
LEAST = 2.0                              # diameters to a bend's inner side: EN 50565-1 for a careful bend, 4 for ordinary laying (hardware/electrical 6q)
AWAY = 5.0                               # mm at a core's start and end left out against the parts, where it leaves its cable and enters its contact


@functools.lru_cache(None)
def lines():
    """Every core: its cable, where it goes, its diameter, its points."""
    out = []
    with open(pathlib.Path(__file__).with_name("waist-cores.csv"), newline="") as h:
        for e in csv.DictReader(h):
            out.append((int(e["cable"]), e["core_to"], float(e["across_mm"]), np.array([[float(v) for v in p.split("/")] for p in e["points_mm"].split()])))
    return out


def pieces():
    """As short round pieces for the frame: name, link, ends, radius, whether it moves, type."""
    import waist
    for cable, to, d, x in lines():
        x = waist.thinned(x, 0.4)
        for j, (a, b) in enumerate(zip(x, x[1:])):
            yield "harness, waist, cable %d's core to %s, %d" % (cable, to, j + 1), "torso", tuple(map(float, a)), tuple(map(float, b)), d / 2, False, waist.CABLES[cable - 1][0]


def circles(x):
    """The least radius, by circles through every other point."""
    a, b, c = x[:-4], x[2:-2], x[4:]
    n = lambda v: np.linalg.norm(v, axis=1)
    return float((n(b - a) * n(c - b) * n(c - a) / (2 * n(np.cross(b - a, c - b)) + 1e-12)).min())


def smooth(x):
    """A cubic spline through the points, a point each 0.1 mm, and its least radius over 1.5 mm of it."""
    from scipy.interpolate import make_interp_spline
    s = np.concatenate([[0], np.linalg.norm(np.diff(x, axis=0), axis=1).cumsum()])
    q, t = make_interp_spline(s, x, k=3), np.arange(0, s[-1], 0.1)
    a, b = q(t, 1), q(t, 2)
    k = np.linalg.norm(np.cross(a, b), axis=1) / np.linalg.norm(a, axis=1) ** 3
    return q(t), 1 / float(np.convolve(k, np.ones(15) / 15, "same")[10:-10].max())


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    from scipy.spatial import cKDTree
    import frame as f
    import waist
    import wires as w
    body = f.Body()
    at, all_ = body.at({}), lines()
    fine = [smooth(x) for *_, x in all_]
    # where each cable's jacket ends, against where its cores begin, drawn spread a little already
    off = max(max(np.linalg.norm(x[0] - waist.to_board(waist.CABLES[c - 1], 40)[-1]) + d / 2 - w.CABLES[waist.CABLES[c - 1][0]][1] / 2 for c, _, d, x in all_), 0.0)
    count = [sum(e[0] == i + 1 for e in all_) for i in range(len(waist.CABLES))]
    print("%d cores, four to each of %d cables: %s; at their start they stand out of the jacket by %.1f mm" % (len(all_), len(count), set(count) == {4}, off))
    print("cable, core to                    mm across  length   least bend to its inner side, diameters: by circles, by the curve")
    bends = []
    for (c, to, d, x), (y, r) in zip(all_, fine):
        one = [(v - d / 2) / d for v in (circles(x), r)]
        bends.append((min(one), to))
        print("  %2d  %-28s %3.1f     %4.0f     %4.1f %4.1f" % (c, to, d, np.linalg.norm(np.diff(x, axis=0), axis=1).sum(), *one))
    trees, near = [cKDTree(y) for y, _ in fine], []
    for i, (_, a, d, _) in enumerate(all_):
        for j in range(i):
            near.append((float(trees[j].query(fine[i][0][80:])[0].min()) - (d + all_[j][2]) / 2, a, all_[j][1]))      # past the first 8 mm, where they part
    # the clamp under them holds their cables; a lug belongs to the core it is pressed on
    parts, n = [], int(AWAY / 0.1)
    for p, (c, r), s in zip(body.parts, at, body.data):
        if p["cat"] in ("harness", "loop", "tray"):
            continue
        for (_, to, d, _), (y, _) in zip(all_, fine):
            z = y[n:-n]
            if np.linalg.norm(z - c, axis=1).min() < s[4] + 4:
                parts.append((float(f.distance(s[2], (z - c) @ r).min()) - d / 2, to, p["name"]))
    print("the tightest: " + "; ".join("%.2f %s" % v for v in sorted(bends)[:4]))
    print("the nearest cores: " + "; ".join("%.2f mm %s / %s" % v for v in sorted(near)[:4]))
    print("the nearest parts: " + "; ".join("%.2f mm %s / %s" % v for v in sorted(parts)[:5]))
    print("the highest: %.1f mm above the floor" % max(y[:, 2].max() + d / 2 for (_, _, d, _), (y, _) in zip(all_, fine)))
    return int(min(bends)[0] < LEAST or min(near)[0] < 0 or min(parts)[0] < 0 or set(count) != {4} or off > 1)


if __name__ == "__main__":
    sys.exit(main())
