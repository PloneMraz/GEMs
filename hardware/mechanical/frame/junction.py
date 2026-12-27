#!/usr/bin/env python3
"""GEMs-v0's connecting board in the pelvis: where the waist's seven thin cables end, and what feeds the modules of hip roll and trunk roll.

    python3 junction.py              each core's length and tightest bend, what it comes nearest to, and what the feeds carry

A bare board on end over the keel, between the pelvis' two webs: it joins wires and does nothing else. On its rear half two plugs take the waist's 28 cores, 16 and
12, so that neither goes into the other's place; on its top edge stand three XT30PW(2+2), one for each module, and the bars (bars.py) feed it by two cores of
2.5 mm2 on screw terminals. junction.csv holds the points of each core. All of it is fixed to the pelvis. The XT30's sizes are Amass's, from its drawings; what is not
from a maker's sheet says "assumed size". Needs numpy, the check scipy too.
"""
import argparse
import csv
import functools
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np

HALF = 0.8                                # mm, half the board's thickness
BOARD = (-48.5, 1.5), (996.0, 1060.5)     # x, z
PLUG = {1: (8, 1016.0), -1: (6, 1022.0)}  # side: columns, the lowest edge; two rows, contacts 3 mm apart, 2 mm of housing at each end
REAR, FRONT, ROWS = -33.0, -17.0, (3.0, 6.0)                       # where the plugs' cores leave them, their headers' front, the rows' distance from the board's middle
XT = {"hip roll, left": (1, -6.2), "hip roll, right": (-1, -6.2), "trunk roll": (-1, -22.7)}      # which face, middle across
XT_W, XT_T, XT_L = 15.5, 5.2, 12.53       # Amass's XT30PW(2+2)-M: across, thick, long
F_W, F_T, OUT, CUP = 12.3, 4.2, 2.5, 2.1  # its XT30(2+2)-F: across, thick; how far its housing stands out of the other, assumed; its solder cups
PINS = (-3.85, 1.15, 5.0, 5.0)            # along its length from the middle: the two power cups; the two signal contacts, side by side
ROLL = 87.0, 1064.0, 10.8, 37.0           # hip roll: middle across, height, the socket along x by ENCOS's drawing, the round of its end as drawn
SPLICE = 58.0, -35.0, 1048.5              # trunk roll's pair of plugs in its own lead: its rear end, middle; assumed, as is where that lead leaves the module
GUARD = 1.0, 4.0                          # the trim of plastic on the webs' upright edges: its wall, how far it reaches back on the web's two faces; assumed
WEBS = {"front": (4.0, 13.0), "rear": (-60.0, -51.0)}              # frame.py's: from and to along x; 14 to either side
STUD = -18.0, 1004.0                      # the two terminals M3 of the feeds: plus on the right face, minus on the left


def ends():
    """Where each core meets its plug: name, point, heading out of it."""
    for s, (n, z) in PLUG.items():
        for k in range(n):
            for j, y in enumerate(ROWS):
                yield ("left" if s > 0 else "right", k, j), np.array([REAR, s * y, z + 2 + 1.5 + 3 * k]), np.array([-1.0, 0, 0])


def cups(m, far):
    """The four contacts of a module's lead: at the board, or at the module (far)."""
    s, x = XT[m]
    out = []
    for k, u in enumerate(PINS):
        side = 0.0 if k < 2 else (1.0 if k == 2 else -1.0)
        if not far:
            out.append((np.array([x + u, s * (HALF + XT_T / 2) + side, BOARD[1][1] + OUT + (CUP if k < 2 else 0)]), np.array([0, 0, 1.0])))
        elif m == "trunk roll":
            out.append((np.array([SPLICE[0] - (CUP if k < 2 else 0), SPLICE[1] + side, SPLICE[2] + u]), np.array([-1.0, 0, 0])))
        else:
            out.append((np.array([ROLL[2] + side, s * (ROLL[3] - OUT - (CUP if k < 2 else 0)), ROLL[1] + u]), np.array([0, -s * 1.0, 0])))
    return out


def place(f):
    """All but the cores, for the frame."""
    S = dict(note="assumed size")
    (x0, x1), (z0, z1) = BOARD
    f.box("connecting board, pelvis", "pelvis", "box", (x0, -HALF, z0), (x1, HALF, z1), **S)
    for n, x in (("rear", -44.0), ("front", -3.0)):
        f.box("connecting board, pelvis, foot, " + n, "pelvis", "plate", (x - 4, -HALF - 6, 993.0), (x + 4, HALF + 6, z0), **S)
    for s, (n, z) in PLUG.items():
        a, b = sorted((s * HALF, s * 8.3))
        f.box("connecting board, pelvis, plug, " + ("left" if s > 0 else "right"), "pelvis", "box", (REAR, a, z), (FRONT, b, z + 3 * n + 4), **S)
        a, b = sorted((s * HALF, s * 3.3))
        f.box("connecting board, pelvis, terminal, " + ("minus" if s > 0 else "plus"), "pelvis", "box", (STUD[0] - 3.5, a, STUD[1] - 3.5), (STUD[0] + 3.5, b, STUD[1] + 3.5), typ="M3", **S)
        a, b = sorted((s * 3.3, s * 4.8))
        f.box("connecting board, pelvis, lug, " + ("minus" if s > 0 else "plus"), "pelvis", "harness", (STUD[0] - 5.5, a, STUD[1] - 3), (STUD[0] + 3, b, STUD[1] + 3), **S)
        f.add("connecting board, pelvis, lug, %s, barrel" % ("minus" if s > 0 else "plus"), "pelvis", "harness", "rod", (STUD[0] - 5.5, s * 5.4, STUD[1]), (STUD[0] - 10.5, s * 5.4, STUD[1]), 2.1, 0.0, **S)
    t, back = GUARD
    for n, (a, b) in WEBS.items():               # what the cores lean on where they go round a web
        for s, side in ((1, "left"), (-1, "right")):
            for k, x, y in (("edge", (a - t, b + t), (14, 14 + t)), ("face, rear", (a - t, a), (14 - back, 14)), ("face, front", (b, b + t), (14 - back, 14))):
                f.box("edge guard, web, %s, %s, %s" % (n, side, k), "pelvis", "plate", (x[0], min(s * y[0], s * y[1]), 996.0), (x[1], max(s * y[0], s * y[1]), 1046.5 if (n, k) == ("rear", "face, rear") else 1067.0), **S)      # the waist's clamp stands on that face above
    for m, (s, x) in XT.items():
        y = s * (HALF + XT_T / 2)
        f.box("connecting board, pelvis, socket, " + m, "pelvis", "box", (x - XT_W / 2, y - XT_T / 2, z1 - XT_L), (x + XT_W / 2, y + XT_T / 2, z1), typ="XT30PW(2+2)-M")
        f.box("plug, %s, at the board" % m, "pelvis", "harness", (x - F_W / 2, y - F_T / 2, z1), (x + F_W / 2, y + F_T / 2, z1 + OUT), typ="XT30(2+2)-F")
        if m != "trunk roll":
            a, b = sorted((s * ROLL[3], s * (ROLL[3] - OUT)))
            f.box("plug, %s, at the module" % m, "pelvis", "harness", (ROLL[2] - F_T / 2, a, ROLL[1] - F_W / 2), (ROLL[2] + F_T / 2, b, ROLL[1] + F_W / 2), typ="XT30(2+2)-F")
        else:
            f.box("plug, trunk roll, in its lead", "pelvis", "harness", (SPLICE[0], SPLICE[1] - XT_T / 2, SPLICE[2] - XT_W / 2), (SPLICE[0] + 20.0, SPLICE[1] + XT_T / 2, SPLICE[2] + XT_W / 2), typ="XT30(2+2)-F and -M", **S)


@functools.lru_cache(None)
def lines():
    """Every core: name, mm across, mm2, points."""
    p = pathlib.Path(__file__).with_name("junction.csv")
    if not p.exists():
        return []
    with open(p, newline="") as h:
        return [(e["core"], float(e["across_mm"]), float(e["mm2"]), np.array([[float(v) for v in q.split("/")] for q in e["points_mm"].split()])) for e in csv.DictReader(h)]


def pieces():
    """As short round pieces for the frame: name, ends, radius, type."""
    import waist
    for n, d, a, x in lines():
        x = waist.thinned(x, 0.4)
        for j, (p, q) in enumerate(zip(x, x[1:])):
            yield "harness, junction, %s, %d" % (n, j + 1), tuple(map(float, p)), tuple(map(float, q)), d / 2, "%g mm2" % a


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    from scipy.spatial import cKDTree
    import bars
    import cores
    import frame as f
    body, bad = f.Body(), 0
    at, own = body.at({}), lines()
    all_ = own + [("bars, " + n, *e) for n, *e in bars.lines()]
    fine = [cores.smooth(x) for *_, x in all_]
    trees = [cKDTree(y) for y, _ in fine]
    skip = int(bars.AWAY / 0.1)                 # what a core is crimped or soldered into, at its two ends
    print("%-24s mm2  length  least bend to its inner side, diameters   nearest core    nearest part" % "core")
    for i, (n, d, a, _) in enumerate(own):
        y, r = fine[i]
        z = y[skip:-skip]
        near = min((float(trees[j].query(y[80:-80])[0].min()) - (d + all_[j][1]) / 2, all_[j][0]) for j in range(len(all_)) if j != i)
        part = []
        for p, (c, t), s in zip(body.parts, at, body.data):
            if p["name"].startswith(("harness, junction", "harness, bars")) or np.linalg.norm(z - c, axis=1).min() > s[4] + 6:
                continue
            part.append((float((f.distance(s[2], (z - c) @ t) - d / 2).min()), p["name"]))
        part = min(part) if part else (9.9, "none within 6 mm")
        k = (r - d / 2) / d
        bad += k < bars.LEAST - 0.02 or near[0] < 0 or part[0] < 0
        print("  %-22s %4.2f  %4.0f    %4.1f    %5.2f mm %-26s %5.2f mm %s" % (n, a, len(y) / 10, k, *near, *part))
    RHO, HEAT = 0.0190, 3.45                    # as wires.py's
    for n, area, amps in (("the feed, 2.5 mm2, three modules", 2.5, (2.4, 16.0, 80.0)), ("a hip roll's core, 1.0 mm2", 1.0, (1.4, 9.0, 56.0)), ("trunk roll's core, 1.0 mm2", 1.0, (0.8, 5.6, 36.0))):
        print("%-34s %4.1f A steady %.2f W/m; %4.1f A for 1 s warms it by %.2f K if no heat leaves; peak %.0f A" % (n, amps[0], amps[0] ** 2 * RHO / area, amps[1], (amps[1] / area) ** 2 * RHO / HEAT, amps[2]))
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
