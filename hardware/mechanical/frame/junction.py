#!/usr/bin/env python3
"""GEMs-v0's connecting board in the pelvis: where the thin cables of the waist and the legs end, and what feeds the modules of hip roll and trunk roll.

    python3 junction.py              each core's length and tightest bend, what it comes nearest to, and what the feeds carry

A bare board on end over the keel, between the pelvis' two webs: it joins wires and does nothing else. On its rear half two plugs take the waist's 28 cores, 16 and
12, so that neither goes into the other's place; on its top edge stand three XT30PW(2+2), one for each module, and the bars (bars.py) feed it by two cores of
2.5 mm2 on screw terminals, the plus through a fuse of 30 A. Six plugs stand out sideways: the legs' thin cables, the coils of the relay and the contactor, the two
CAN bridges, the pelvis' two fans. junction.csv holds the points of each core. All of it is fixed to the pelvis. The XT30's sizes are Amass's, the bridges' plugs JST's
and their places ENCOS's, the fuse and its holder their makers'; what is not from a maker's sheet says "assumed size". Needs numpy, the check scipy too.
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
# The plugs that stand out sideways, their cores leaving them outward: face, middle across, lowest edge, columns, rows, contacts apart
PLUGS = {"left leg": (1, -8.0, 1008.0, 2, 6, 3.0), "right leg": (-1, -8.0, 1008.0, 2, 6, 3.0), "coils": (1, -8.0, 1031.0, 2, 2, 3.0), "bridges": (-1, -8.0, 1030.6, 2, 8, 2.0),
         "left fan": (1, -8.0, 997.0, 2, 2, 3.0), "right fan": (-1, -8.0, 997.0, 2, 2, 3.0)}
TALL = 16.0                               # how far they stand out, as the waist's two are long
BRIDGE = (51.0, 91.0), (-108.5, -44.5), (1065.69, 1077.89)         # frame.py's: x, y, the upper faces of the two
GH_W, GH_T, GH_OUT, GH_UP = 8.25, 4.25, 2.9, 2.2                   # JST's GH: across four contacts, thick, what a plug stands out of its socket; the socket's middle under the box's top, read off ENCOS's picture
STUD = -18.0, 1004.0                      # the two terminals M3 of the feeds: plus on the right face, minus on the left
FUSE = -46.0, 1009.0                      # the feeds' fuse, 30 A: its holder's rear lower corner, x and z
USED = ("CAN1", 0), ("CAN2", 0), ("5V", 1), ("PHY", 0), ("PHY", 1)               # the sockets taken at each bridge
COILS = {"+": 48.7, "-": 33.3}            # the pre-charge relay's two tabs, across


def ends():
    """Where each core meets its plug: name, point, heading out of it."""
    for s, (n, z) in PLUG.items():
        for k in range(n):
            for j, y in enumerate(ROWS):
                yield ("left" if s > 0 else "right", k, j), np.array([REAR, s * y, z + 2 + 1.5 + 3 * k]), np.array([-1.0, 0, 0])


def seats(n):
    """The contacts of a plug that stands out sideways: points, by column and row."""
    s, x, z, c, r, d = PLUGS[n]
    e = (3.5 if d > 2.5 else 1.5)
    return {(i, k): np.array([x + (i - (c - 1) / 2) * d, s * (HALF + TALL), z + e + d * k]) for i in range(c) for k in range(r)}, np.array([0, s * 1.0, 0])


def bridge(i, what):
    """A socket's four contacts at bridge i, 0 the lower: 'CAN1', 'CAN2' (their k-th of four), '5V' or 'PHY' (k-th of two), by ENCOS's drawing: points, heading out."""
    what, k = what
    (x0, x1), (y0, y1), z = BRIDGE[0], BRIDGE[1], BRIDGE[2][i] - GH_UP
    u = (np.arange(4) - 1.5) * 1.25
    if what in ("CAN1", "CAN2"):
        s = 1 if what == "CAN1" else -1
        return [np.array([(x1 if s > 0 else x0) + s * GH_OUT, y1 - (15.9, 26.4, 37.1, 47.9)[k] - v, z]) for v in u], np.array([s * 1.0, 0, 0])
    s = 1 if what == "5V" else -1
    return [np.array([x1 - (13.3, 27.0)[k] - v, (y1 if s > 0 else y0) + s * GH_OUT, z]) for v in u], np.array([0, s * 1.0, 0])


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
    for n, (s, x, z, c, r, d) in PLUGS.items():
        w, e = ((c - 1) * d + (7 if d > 2.5 else 4)) / 2, (r - 1) * d + (7 if d > 2.5 else 3)
        y = sorted((s * HALF, s * (HALF + TALL)))
        f.box("connecting board, pelvis, plug, " + n, "pelvis", "box", (x - w, y[0], z), (x + w, y[1], z + e), **S)
    for i in range(2):
        for w in USED:
            p, h = bridge(i, w)
            m, half = sum(p) / 4, np.array([GH_W / 2 if h[1] else GH_OUT / 2, GH_OUT / 2 if h[1] else GH_W / 2, GH_T / 2])
            m = m - h * GH_OUT / 2
            if (i, w) != (1, ("PHY", 1)):              # the chain of EtherCAT ends there
                f.box("connecting board, pelvis, bridge %d's plug, %s" % (i + 1, w[0] + (" %d" % w[1] if w[0] == "PHY" else "")), "pelvis", "harness", tuple(map(float, m - half)), tuple(map(float, m + half)), typ="GHR-04V-S")
    (x, z), y = FUSE, HALF                      # it guards the plus from here on; it stands out over the right face
    f.box("connecting board, pelvis, fuse holder", "pelvis", "box", (x, -y - 7.4, z), (x + 16.0, -y, z + 6.73), typ="Keystone 3568")
    f.box("connecting board, pelvis, fuse", "pelvis", "box", (x + 2.55, -y - 16.2, z + 1.47), (x + 13.45, -y - 7.4, z + 5.27), typ="0997030")
    for n, y in COILS.items():
        f.add("connecting board, pelvis, receptacle, relay's coil " + n, "pelvis", "harness", "rod", (60.9, y, 1054.0), (54.2, y, 1054.0), 2.2, 0.0, **S)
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
    print("%-28s mm2  length  least bend to its inner side, diameters   nearest core    nearest part" % "core")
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
        print("  %-26s %4.2f  %4.0f    %4.1f    %5.2f mm %-26s %5.2f mm %s" % (n, a, len(y) / 10, k, *near, *part))
    print("%d cores" % len(own))
    RHO, HEAT = 0.0190, 3.45                    # as wires.py's
    for n, area, amps in (("the feed, 2.5 mm2, three modules", 2.5, (2.4, 16.0, 80.0)), ("a hip roll's core, 1.0 mm2", 1.0, (1.4, 9.0, 56.0)), ("trunk roll's core, 1.5 mm2", 1.5, (0.8, 5.6, 36.0))):
        print("%-34s %4.1f A steady %.2f W/m; %4.1f A for 1 s warms it by %.2f K if no heat leaves; peak %.0f A" % (n, amps[0], amps[0] ** 2 * RHO / area, amps[1], (amps[1] / area) ** 2 * RHO / HEAT, amps[2]))
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
