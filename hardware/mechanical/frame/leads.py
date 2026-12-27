#!/usr/bin/env python3
"""The leads of GEMs-v0's charging branch in the chest and of its pre-charge branch in the pelvis, each in one drawn way.

    python3 leads.py            each lead's length and tightest bend, and what it comes nearest to: another lead, the parts it is fixed among

Six leads of 2.5 mm2, 3.0 mm across, the kind the charging inlet's maker puts on it; its sheet lets a single one bend to twice its
diameter, once. leads.csv holds the points of each, found as the shortest way on a grid of 2 mm and then bent as little as the room and
that radius allow, clear of the arms and legs over their travel and of the way the arms' cores need from their cables' ends into the board's
plugs, which are not drawn. All of it is fixed to the chest or to the pelvis. Their stiffness is left out, and
so are the coils' wires, the inlet's four signal wires and the jaws of the receptacles round the relays' tabs. Needs numpy, the check scipy too.
"""
import argparse
import csv
import functools
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np

ACROSS, LEAST = 3.0, 2.0                 # mm; diameters to a bend's inner side, for a single lead that is laid once
AWAY = 7.0                               # mm at each end left out against the parts, where it leaves one and enters another
# What is pressed on the leads' ends, as round pieces: a flag receptacle's barrel beside each tab, a ring lug's under each of the contactor's screws
BARRELS = (("charging, relay plus, receptacle", "torso", (114.4, 100.7, 1390.2), (114.4, 100.7, 1383.5)), ("charging, relay minus, receptacle", "torso", (114.4, 100.7, 1412.8), (114.4, 100.7, 1419.3)),
           ("pre-charge, relay plus, receptacle", "pelvis", (85.4, 52.3, 1054.0), (85.4, 59.0, 1054.0)), ("pre-charge, relay minus, receptacle", "pelvis", (85.4, 29.7, 1054.0), (85.4, 23.0, 1054.0)),
           ("pre-charge, contactor, pack side, lug", "pelvis", (96.5, 9.8, 1027.1), (96.5, 17.2, 1034.5)), ("pre-charge, contactor, motors' side, lug", "pelvis", (96.5, -17.4, 1022.9), (96.5, -26.5, 1022.5)))


@functools.lru_cache(None)
def lines():
    """Every lead: its name, its link, its points."""
    with open(pathlib.Path(__file__).with_name("leads.csv"), newline="") as h:
        return [(e["lead"], e["link"], np.array([[float(v) for v in p.split("/")] for p in e["points_mm"].split()])) for e in csv.DictReader(h)]


def pieces():
    """As short round pieces for the frame: name, link, ends, radius."""
    for n, link, x in lines():
        x = np.concatenate([x[:-1:2], x[-1:]])
        for j, (a, b) in enumerate(zip(x, x[1:])):
            yield "harness, lead, %s, %d" % (n, j + 1), link, tuple(map(float, a)), tuple(map(float, b)), ACROSS / 2
    for n, link, a, b in BARRELS:
        yield "harness, lead, " + n, link, a, b, 2.2


def cores_of_the_arms():
    """The arms' four power cables from where shoulder.py ends them to the plugs on the front power board, as thick as whole cables: name, ends, radius."""
    import shoulder
    for side, i, c in shoulder.FEED:
        if i < 2:
            x, y, z = c[-1]
            way = [np.array(v) for v in ((x, y, z), (x, y - 0.4, z - 3), (x, y - 3.6, z - 7.5), (x, y - 7.6, z - 10))]
            for a, b in zip(way, way[1:]):
                yield "%s arm's cores, %s" % (side, shoulder.CARRY[i]), a, b, shoulder.D[i] / 2


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    import cores
    import frame as f
    body = f.Body()
    at, bad, fine = body.at({}), 0, []
    print("lead                                           length   least bend to its inner side, diameters   nearest")
    for n, link, x in lines():
        y, r = cores.smooth(x)
        length = np.linalg.norm(np.diff(x, axis=0), axis=1).sum()
        s = np.concatenate([[0], np.linalg.norm(np.diff(y, axis=0), axis=1).cumsum()])
        z = y[(s > min(AWAY, s[-1] / 3)) & (s < s[-1] - min(AWAY, s[-1] / 3))][::3]
        near = []
        for p, (c, t), d in zip(body.parts, at, body.data):
            if not p["name"].startswith("harness, lead, " + n) and np.linalg.norm(z - c, axis=1).min() < d[4] + 6:
                near.append((float(f.distance(d[2], (z - c) @ t).min()) - ACROSS / 2, p["name"]))
        for c, a, b, half in cores_of_the_arms() if link == "torso" else ():
            t = np.clip((z - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            d = float(np.linalg.norm(z - a - t[:, None] * (b - a), axis=1).min()) - half - ACROSS / 2
            if d < 6:
                near.append((d, c))
        k = (r - ACROSS / 2) / ACROSS
        near = sorted(near)[:2]
        bad += k < LEAST - 0.02 or bool(near) and near[0][0] < 0
        fine.append(length)
        print("  %-44s %4.0f     %4.1f     %s" % (n, length, k, "; ".join("%.1f mm %s" % e for e in near)))
    print("in all %.2f m, %.0f g at the 26 g/m their maker gives" % (sum(fine) / 1000, sum(fine) * 0.026))
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
