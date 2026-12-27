#!/usr/bin/env python3
"""The three copper bars behind GEMs-v0's pelvis, where the waist's and the legs' power cables meet, and the cores' ways to them.

    python3 bars.py             each core's length and tightest bend, what it comes nearest to, and what the bars and leads carry

The pack's plus and the motors' plus stand side by side, left and right, one lead of 10 mm2 from each to the contactor; the common minus lies lower and further
back. All on a plate of insulation on a bracket at the end of the keel. bars.csv holds the points of each core, from its cable's jacket to its lug. All of it is
fixed to the pelvis. The lugs are Klauke's, their sizes from its catalogue; what is not from a maker's sheet says "assumed size". Needs numpy, the check scipy too.
"""
import argparse
import csv
import functools
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np

END = 983.0                              # mm above the floor: where the legs' power cables lose their jackets
START = 1053.0                           # and the waist's, under their clamp
APART = 0.8                              # mm at least from a core's insulation to bare copper of another side; our own figure
LEAST, AWAY = 2.0, 5.0                   # diameters to a bend's inner side, as cores.py's; mm at each end left out against the parts
# bar: contact face (its rear), its middle height, from and to across, mm; all 3 thick and 10 high, bare copper
T, M, B = "pack's plus", "motors' plus", "common minus"
BARS = {T: (-98.0, 1032.0, 8.0, 37.5), M: (-98.0, 1032.0, -37.5, -8.0), B: (-108.0, 1018.5, -36.5, 36.5)}
THICK, HIGH = 3.0, 10.0
# Klauke's lugs: b, d4, hole to the barrel's near end, hole to its far end (l - c1), c1; a tongue is taken as twice the barrel's wall
LUG = {"93R4": (7.5, 4.2, 5.0, 9.0, 4.0), "93R5": (8.5, 4.2, 5.5, 9.25, 4.75), "95R4": (9.5, 6.0, 5.5, 13.0, 5.0), "95R5": (9.5, 6.0, 6.0, 13.0, 6.0), "2R5": (12.0, 7.0, 7.5, 15.5, 6.5)}
TONGUE = {"93": 1.9, "95": 2.0, "2R": 2.5}
# every lug on a bar: bar, how far across its bolt, type, which way its barrel points in the bar's plane, deg from left (+y) towards up, how many tongues lie under it, whose
ON = ((T, 13.5, "93R4", -90.0, 0, "right leg, string +"), (T, 13.5, "95R4", 145.0, 1, "waist, string +"), (T, 31.5, "93R5", -90.0, 0, "left leg, string +"),
      (M, -13.5, "93R4", -90.0, 0, "left leg, motors +"), (M, -31.5, "93R5", -90.0, 0, "right leg, motors +"), (M, -31.5, "95R5", 35.0, 1, "waist, motors +"),
      (B, -14.0, "95R4", 90.0, 0, "waist, motors -"), (B, -3.4, "95R4", 90.0, 0, "waist, string -"), (B, 31.0, "95R4", -90.0, 0, "left leg, both -"), (B, -31.0, "95R4", -90.0, 0, "right leg, both -"),
      (M, -13.5, "93R4", -15.0, 1, "feed, motors +"), (B, 13.5, "93R4", -90.0, 0, "feed, common -"))          # to the pelvis' connecting board (junction.py)
MAIN = {T: (31.5, -1), M: (-31.5, 1)}    # the angled lug 42R5 on the bar's front: its bolt, and which way across its barrel stands
ANGLED = dict(b=12.0, d4=7.0, c1=6.5, l3=10.0, a=10.0, t=2.5)
LEAD = 6.6                               # mm across, Lapp's OELFLEX HEAT 180 SiF, one core of 10 mm2, as the chest string's


def way(deg):
    return np.array([0.0, math.cos(math.radians(deg)), math.sin(math.radians(deg))])


def lugs():
    """Each lug on a bar: whose, its type, its hole, the way it points, its barrel's ends, its tongue's faces."""
    for bar, y, typ, deg, under, who in ON:
        b, d4, near, far, c1 = LUG[typ]
        t = TONGUE[typ[:2]]
        x, u = BARS[bar][0] - 2.0 * under, way(deg)
        hole = np.array([0.0, y, BARS[bar][1]])
        axis = np.array([x - d4 / 2, 0, 0])
        yield who, typ, bar, hole, u, axis + hole + u * near, axis + hole + u * far, (x - t, x)


def mains():
    """The angled lugs on the bars' fronts: bar, hole, the barrel's axis from the tongue to its end."""
    for bar, (y, s) in MAIN.items():
        x, z = BARS[bar][0] + THICK, BARS[bar][1]
        c = y + s * (ANGLED["l3"] + ANGLED["d4"] / 2)
        yield bar, np.array([x, y, z]), np.array([x, c, z]), np.array([x + ANGLED["t"] + ANGLED["a"], c, z]), s


def place(f):
    """All but the cores, for the frame."""
    S = dict(note="assumed size")
    f.box("bars, bracket, foot", "pelvis", "plate", (-88, -9, 968), (-85, 9, 993), **S)
    f.box("bars, bracket, web", "pelvis", "plate", (-88, -9, 993), (-85, 9, 1030), **S)
    # the plate of insulation: a hole for each angled lug's barrel, and cut down in the middle, where the waist's other seven cables come over it
    lo, hi, low, top = 16.5 - 4.5, 16.5 + 4.5, 1021.0, 1039.5
    for n, y, z in (("middle", (-lo, lo), (1010.5, 1030.0)), ("left", (hi, 37.5), (low, top)), ("right", (-37.5, -hi), (low, top)), ("left, over", (lo, hi), (1037.0, top)), ("right, over", (-hi, -lo), (1037.0, top)),
                    ("left, under", (lo, hi), (low, 1027.0)), ("right, under", (-hi, -lo), (low, 1027.0))):
        f.box("bars, insulation, " + n, "pelvis", "plate", (-91, y[0], z[0]), (-88, y[1], z[1]), **S)
    # a cap over the upper edge of the motors' bar and of its lead's lug, 0.5 mm thick: three of the waist's cores, of the pack's plus and of the minus, pass right above
    for n, y, z in (("over the bar", (-13.0, -8.0), 1037.0), ("over the lug", (-20.0, -13.0), 1038.0)):
        f.box("bars, insulation, cap, " + n, "pelvis", "plate", (-98.0, y[0], z), (-91.0, y[1], z + 0.5), **S)
    for n, y in (("pack's plus", 10.0), ("motors' plus", -10.0)):
        f.box("bars, spacer, " + n, "pelvis", "plate", (-95, y - 2, 1022), (-91, y + 2, 1036), **S)
    f.box("bars, spacer, common minus", "pelvis", "plate", (-105.0, -5, 1014.0), (-91, 5, 1023.0), **S)
    for n, (x, z, a, b) in BARS.items():
        f.box("bars, " + n, "pelvis", "box", (x, a, z - HIGH / 2), (x + THICK, b, z + HIGH / 2), typ="Cu-ETP 10 x 3", **S)
    done = set()
    for who, typ, bar, hole, u, a, b, (x0, x1) in lugs():
        w, d4, near, far, c1 = LUG[typ]
        m = np.array([(x0 + x1) / 2, 0, 0]) + hole
        f.bar("bars, lug, %s, tongue" % who, "pelvis", "harness", m - u * c1, m + u * near, x1 - x0, w, typ=typ)
        f.add("bars, lug, %s, barrel" % who, "pelvis", "harness", "rod", tuple(map(float, a)), tuple(map(float, b)), d4 / 2, 0.0, typ=typ)
    for bar, y, *_ in ON:                # the studs pressed into the bars, with their nuts, by the greatest pile
        if (bar, y) in done:
            continue
        done.add((bar, y))
        n = sum(TONGUE[t[:2]] for b, v, t, *_ in ON if (b, v) == (bar, y))
        m5 = abs(y) == 31.5
        x, r = BARS[bar][0], 4.4 if m5 else 3.8
        f.cyl("bars, nut, %s, %+.1f" % (bar, y), "pelvis", "box", 0, x - n - (5.0 if m5 else 4.2), x - n, r, (y, BARS[bar][1]), typ="M5" if m5 else "M4", **S)
    A = ANGLED
    for bar, h, a, b, s in mains():
        f.box("bars, lug, %s, lead, tongue" % bar, "pelvis", "harness", (h[0], min(h[1] - s * A["c1"], a[1] + s * A["d4"] / 2), h[2] - A["b"] / 2), (h[0] + A["t"], max(h[1] - s * A["c1"], a[1] + s * A["d4"] / 2), h[2] + A["b"] / 2), typ="42R5")
        f.add("bars, lug, %s, lead, barrel" % bar, "pelvis", "harness", "rod", tuple(map(float, a + (A["t"], 0, 0))), tuple(map(float, b)), A["d4"] / 2, 0.0, typ="42R5")
        f.cyl("bars, nut, %s, lead" % bar, "pelvis", "box", 0, h[0] + A["t"], h[0] + A["t"] + 1.0, 4.4, (h[1], h[2]), typ="M5", **S)      # the stud's head is pressed in from this side
    for n, a, b in CONTACTOR:
        f.add("bars, lug, %s, contactor" % n, "pelvis", "harness", "rod", tuple(a), tuple(b), 3.5, 0.0, typ="2R5")


# the leads' lugs on the contactor's screws, turned down and out under the pre-charge relay's tray: the barrel's ends
def _down(y, s, deg=42.0, x=96.5):
    c, d = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return tuple((x, y + s * c * v, 1023.2 - d * v) for v in (7.5, 15.5))


CONTACTOR = (("pack's side", *_down(5.9, 1, 42.0)), ("motors' side", *_down(-11.9, -1, 48.0)))


@functools.lru_cache(None)
def lines():
    """Every core and lead: name, mm across, mm2, points."""
    p = pathlib.Path(__file__).with_name("bars.csv")
    if not p.exists():
        return []
    with open(p, newline="") as h:
        return [(e["core"], float(e["across_mm"]), float(e["mm2"]), np.array([[float(v) for v in q.split("/")] for q in e["points_mm"].split()])) for e in csv.DictReader(h)]


def pieces():
    """As short round pieces for the frame: name, ends, radius, type."""
    import waist
    for n, d, a, x in lines():
        x = waist.thinned(x, 0.1 if a == 10 else 0.4)         # the leads pass within half a millimetre of hip roll
        for j, (p, q) in enumerate(zip(x, x[1:])):
            yield "harness, bars, %s, %d" % (n, j + 1), tuple(map(float, p)), tuple(map(float, q)), d / 2, "HEAT 180 SiF 1 x 10" if a == 10 else "CF9-25-04" if a == 2.5 else "CF9-15-04"


def side(name):
    """Which bar a core or a piece of bare copper is joined to; "" for what is no copper of a bar."""
    if name.startswith(("bars, insulation", "bars, spacer", "bars, bracket")):
        return ""
    for w, _, bar, *_ in lugs():
        if name.startswith("bars, lug, " + w):
            return bar
    if "string +" in name or T in name or "pack's side" in name:
        return T
    if "motors +" in name or M in name or "motors' side" in name:
        return M
    return B if name.endswith((" -", ", minus")) or B in name else ""


def strangers(body, at, lines_):
    """How near each core's insulation comes to bare copper of another side: mm, core, copper. Worn through there it would short the pack or pass the contactor by."""
    import cores
    import frame as f
    out = []
    for n, d, _, x in lines_:
        y, _ = cores.smooth(x)
        for p, (c, t), s in zip(body.parts, at, body.data):
            if not p["name"].startswith("bars, ") or not side(p["name"]) or side(p["name"]) == side(n) or np.linalg.norm(y - c, axis=1).min() > s[4] + 6:
                continue
            out.append((float(f.distance(s[2], (y - c) @ t).min()) - d / 2, n, p["name"]))
    return sorted(out)


def main():
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    from scipy.spatial import cKDTree
    import cores
    import frame as f
    body, bad = f.Body(), 0
    at, all_ = body.at({}), lines()
    fine = [cores.smooth(x) for *_, x in all_]
    ends = {w: (a, b) for w, _, _, _, _, a, b, _ in lugs()}
    trees = [cKDTree(y) for y, _ in fine]
    print("%-38s mm2  length  least bend to its inner side, diameters   nearest core    nearest part" % "core")
    for i, (n, d, a, _) in enumerate(all_):
        y, r = fine[i]
        L = len(y)
        keep = slice(int(AWAY / 0.1), L - int(AWAY / 0.1))
        near = min((float((trees[j].query(y[80:-80])[0]).min()) - (d + all_[j][1]) / 2, all_[j][0]) for j in range(len(all_)) if j != i)
        own = "leg, both -" if n.endswith(" -") and "leg" in n else ""
        part, z = [], y[keep]
        for p, (c, t), s in zip(body.parts, at, body.data):
            if p["name"].startswith(("harness, bars", "harness, junction")) or np.linalg.norm(z - c, axis=1).min() > s[4] + 6:
                continue
            g = f.distance(s[2], (z - c) @ t) - d / 2
            part.append((float(g.min()), p["name"]))
        part = sorted(part)[:1] or [(9.9, "none within 6 mm")]
        k = (r - d / 2) / d
        bad += (r / d < 3.0 if a == 10 else k < LEAST - 0.02) or near[0] < 0 or part[0][0] < 0
        print("  %-36s %4.1f  %4.0f    %4.1f    %5.2f mm %-30s %5.2f mm %s" % (n, a, L / 10, k, *near, *part[0]))
    # copper of different bars, and what is bolted to them, apart from each other
    bare = {}
    for p, (c, t), s in zip(body.parts, at, body.data):
        for bar in (T, M, B):
            who = [w for w, _, b, *_ in lugs() if b == bar]
            if p["name"] == "bars, " + bar or p["name"].startswith(("bars, nut, " + bar, "bars, lug, %s, lead" % bar)) or any(p["name"].startswith("bars, lug, " + w) for w in who):
                bare.setdefault(bar, []).append((f.surface(s[2], 1.0) @ t.T + c, s[2], c, t, p["name"]))
    for a, b in ((T, M), (T, B), (M, B)):
        g = min((float(f.distance(s, (x - c) @ t).min()), n, m) for x, _, _, _, n in bare[a] for _, s, c, t, m in bare[b])
        print("bare copper, %s to %s: %.1f mm, %s / %s" % (a, b, *g))
        bad += g[0] < 2.0               # 50 V; the lugs are sleeved besides
    import junction
    for g, n, m in strangers(body, at, all_ + junction.lines())[:4]:
        print("a core to bare copper of another side: %.2f mm, %s / %s" % (g, n, m))
        bad += g < APART
    RHO, HEAT = 0.0190, 3.45             # as wires.py's
    for n, area, amps in (("a lead of 10 mm2", 10.0, (40.6, 122.0)), ("a bar of 10 x 3 mm", 30.0, (40.6, 122.0)), ("a waist core of 1.5", 1.5, (5.7, 17.4)), ("a leg core of 2.5", 2.5, (12.7, 35.0))):
        print("%-20s %5.1f A steady %.1f W/m; %5.0f A for 30 s warms it by %4.1f K if no heat leaves" % (n, amps[0], amps[0] ** 2 * RHO / area, amps[1], (amps[1] / area) ** 2 * RHO / HEAT * 30))
    print("copper: bars %.0f g, leads %.2f m" % (sum(THICK * HIGH * (b - a) for _, _, a, b in BARS.values()) * 0.00896, sum(len(y) for (y, _), e in zip(fine, all_) if e[2] == 10) / 1e4))
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
