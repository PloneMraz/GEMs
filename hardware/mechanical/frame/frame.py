#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs-v0's frame, part by part: where each module, bearing, rod, computer, fan and
cell sits, what holds it, and how far each joint turns before two parts touch
(plan M-2, decision D-23).

    python3 hardware/mechanical/frame/frame.py            # what overlaps at rest, each joint's clear travel; needs numpy
    python3 hardware/mechanical/frame/frame.py --outline  # and how far the frame stands out of the concept's outline

Millimetres above the floor: x forward, y to the left, z up, feet flat, arms
hanging straight. Left side; the right is its mirror. generate_frame.py builds
the same list in FreeCAD.

Modules, bearings, rods, cells and computers have their makers' sizes; a size
marked "assumed" has none. Plates, tubes and brackets are illustration: they show
where the structure can pass, not parts to make. No shell is here.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "modules"), str(HERE.parents[1] / "electrical"), str(HERE.parents[2] / "scripts")]
import bearings as br  # noqa: E402
br.place("v0")

BOX, CYL, TUBE, BAR = "box", "cyl", "tube", "bar"

# -- the joints' places --------------------------------------------------------
HIP = (0.0, 90.0, 918.0)
KNEE_Z, ANKLE_Z = 494.0, 70.0
SHOULDER = (0.0, 170.0, 1405.0)
LEAD_HOLE = (30.5, 1340.2, 10.0)     # through the right chest side plate, for the lead of the chest's string: x, z, across (wires.LEAD)
SLOT = (61.0, 88.0), (-0.5, 35.5)    # in the chest's floor, for the waist's cables: x, y (waist.py)
ELBOW_Z = 1140.0
WRIST_PITCH_Z, WRIST_ROLL_Z = 934.0, 875.0
TRUNK_ROLL_Z, TRUNK_PITCH_Z = 1092.0, 1204.0
NECK_PITCH_Z = 1590.0
FINGERTIP_Z = WRIST_ROLL_Z - 34.0 - 177.0        # the O6 below its mount

# -- the ankle's linkage: one rod behind the leg -----------------------------------
# SKF SA 10 C: eye 30 across, 9 wide, 18.3 kN static, tilt 12 deg. Half of the
# static rating under a load that reverses, as SKF permits for the SA 8 C (catalogue read
# 2026-12-25, tables of rod ends).
EYE_W, EYE_D, ROD_R, STUD_R, STUD = 9.0, 30.0, 9.8, 5.0, 38.0      # the rod's half-width; the rod end's thread, and how far from the eye's middle the rod begins
ROD_KN = 18.3 / 2
ANKLE_R = 41.0
CALF_MODULE = (0.0, 345.0)                       # x, z of the ankle pitch module's axis on the straight leg
ANKLE_MID = 10.0                                 # deg, the middle of the ankle's travel: the arm square to the rod
ANKLE_PLANES = (63.0, 5.5)                       # y of the rod's two eyes from the leg's middle

HIP_SPACER = 3.5            # under the eyes of hip roll's rods: the rod, 15 across its corners, is wider than the eye and would meet the roll link

LIMITS = {  # deg; signs of the left side in the URDF
    "hip_roll": (-30, 45), "hip_pitch": (-120, 50), "hip_yaw": (-45, 45), "knee": (-60, 140),
    "ankle_pitch": (-30, 50), "ankle_roll": (-20, 20),
    "shoulder_pitch": (-180, 70), "shoulder_roll": (-40, 180), "shoulder_yaw": (-90, 90), "elbow": (-150, 50),
    "wrist_yaw": (-90, 90), "wrist_pitch": (-60, 60), "wrist_roll": (-80, 80),
    "trunk_roll": (-20, 20), "trunk_pitch": (-30, 60), "trunk_yaw": (-80, 80), "neck_yaw": (-75, 75), "neck_pitch": (-40, 40),
}
LEAN = 45, -15              # deg: bent forward beyond the first, the trunk leans left no further than the second, or its cables meet hip roll's lock (Plone, 2026-12-26)
ROLL = -6, 170              # deg: how far shoulder roll goes, in and out, before the arm's cables meet something; the parts alone allow 8 in on the left, 10 on the right, and 180 out (Plone, 2026-12-26)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# link: parent, joint, a point of its axis, axis
TREE = {
    "pelvis": None,
    "waist_roll": ("pelvis", "trunk_roll", (0, 0, TRUNK_ROLL_Z), X),
    "waist_pitch": ("waist_roll", "trunk_pitch", (0, 0, TRUNK_PITCH_Z), Y),
    "torso": ("waist_pitch", "trunk_yaw", (0, 0, 0), Z),
    "neck": ("torso", "neck_yaw", (0, 0, 0), Z),
    "head": ("neck", "neck_pitch", (0, 0, NECK_PITCH_Z), Y),
}
SIDE = {
    "hip_roll": ("pelvis", "hip_roll", HIP, X),
    "hip_pitch": ("hip_roll", "hip_pitch", HIP, Y),
    "thigh": ("hip_pitch", "hip_yaw", HIP, Z),
    "shank": ("thigh", "knee", (0, 90, KNEE_Z), Y),
    "ankle": ("shank", "ankle_pitch", (0, 90, ANKLE_Z), Y),
    "foot": ("ankle", "ankle_roll", (0, 90, ANKLE_Z), X),
    "ankle_crank": ("shank", "ankle_pitch", (CALF_MODULE[0], 90, CALF_MODULE[1]), Y),
    "shoulder": ("torso", "shoulder_pitch", SHOULDER, Y),
    "arm_roll": ("shoulder", "shoulder_roll", SHOULDER, X),
    "upper_arm": ("arm_roll", "shoulder_yaw", SHOULDER, Z),
    "forearm": ("upper_arm", "elbow", (0, 170, ELBOW_Z), Y),
    "wrist_yaw": ("forearm", "wrist_yaw", SHOULDER, Z),
    "wrist_pitch": ("wrist_yaw", "wrist_pitch", (0, 170, WRIST_PITCH_Z), Y),
    "hand": ("wrist_pitch", "wrist_roll", (0, 170, WRIST_ROLL_Z), X),
}


def pin(r, deg):
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


# A rod moves without turning: it follows its lower pin round the joint.
# link: parent, joint, the joint's place, axis, the pin from it
RODS = {
    "ankle_rod": ("shank", "ankle_pitch", (0, 90, ANKLE_Z), Y, (pin(ANKLE_R, 180 + ANKLE_MID)[0], 0, pin(ANKLE_R, 180 + ANKLE_MID)[1])),
    "hip_rod_a": ("pelvis", "hip_roll", HIP, X, None),
    "hip_rod_b": ("pelvis", "hip_roll", HIP, X, None),
}
for _n, (_y, _z) in zip(("hip_rod_a", "hip_rod_b"), br.rod_eyes(0)):
    RODS[_n] = RODS[_n][:4] + ((0, _y, _z),)
SIDE["hip_crank"] = ("pelvis", "hip_roll", tuple(a + b for a, b in zip(HIP, br.ROLL_MODULE)), X)

PARTS = []


def add(name, link, cat, kind, *d, **k):
    """cat: module, bearing, rod, crank, plate, cell, box, fan, sensor, pad, tray."""
    PARTS.append(dict(name=name, link=link, cat=cat, kind=kind, d=d, **k))


def cyl(name, link, cat, ax, lo, hi, r, c, **k):
    """A cylinder along axis 0, 1 or 2 from lo to hi; c is its centre in the other two."""
    add(name, link, cat, CYL, ax, float(lo), float(hi), float(r), c, **k)


def tube(name, link, cat, ax, lo, hi, r, ri, c, **k):
    add(name, link, cat, TUBE, ax, float(lo), float(hi), float(r), float(ri), c, **k)


def box(name, link, cat, lo, hi, turn=0.0, about=None, **k):
    """A box from lo to hi, turned `turn` rad about x through `about`."""
    add(name, link, cat, BOX, tuple(map(float, lo)), tuple(map(float, hi)), turn, about, **k)


def bar(name, link, cat, a, b, w, t, **k):
    """A flat bar between two points, w wide along x and t thick; ends square."""
    add(name, link, cat, BAR, tuple(map(float, a)), tuple(map(float, b)), float(w), float(t), **k)


def module(name, link, typ, ax, centre, out, lock=0.0):
    """A joint module: its type, the axis it lies along, its middle, which way its output faces, and
    the length kept for a lock behind it."""
    od, l = SIZE[typ]
    c = [centre[i] for i in range(3) if i != ax]
    lo, hi = SLIM.get(typ, ((0, 0), (0, 0)))
    if out < 0:
        lo, hi = hi, lo
    a, b = centre[ax] - l / 2, centre[ax] + l / 2
    cyl(name, link, "module", ax, a + lo[0], b - hi[0], od / 2, tuple(c), typ=typ, centre=centre, out=out)
    for n, p, q, e in (("lower end", a, a + lo[0], lo), ("upper end", b - hi[0], b, hi)):
        if e[0]:
            cyl(name + ", " + n, link, "module", ax, p, q, e[1], tuple(c), end=True)
    if lock:
        r = max(lo[1], hi[1]) if typ == "EC-A10020-P2-24" else od / 2
        cyl(name + " lock", link, "lock", ax, *((a - lock, a) if out > 0 else (b, b + lock)), r, tuple(c), note=LOCK_NOTE)


# No maker prints the size of a module with a brake that fits here. Two that print both lengths for modules of 110 to
# 120 mm add 20 to 23 mm; for one of 56 to 78 mm there is no figure, and the 20 is carried over.
LOCK, LOCK_NOTE = 20.0, "assumed size"
SIZE = {"EC-A10020-P2-24": (124.0, 85.0), "EC-A10020-P1-12": (124.0, 60.0), "EC-A4315-P2-36": (56.0, 69.5), "EC-A4310-P2-36": (56.0, 60.5), "DM-J4340-2EC": (57.0, 53.3),
        "EC-A3814-H14-107": (53.0, 78.5), "SEAF70A16NG02": (78.0, 65.0)}


# Where a module is slimmer than its envelope, read off its maker's drawing by
# generate_modules.py: length and radius of the rear end, and of the output's.
SLIM = {"EC-A10020-P2-24": ((15.5, 50.0), (3.5, 50.0)), "EC-A10020-P1-12": ((9.5, 40.0), (7.0, 43.0)), "DM-J4340-2EC": ((0, 0), (1.05, 17.5))}


def ring(name, link, ax, lo, typ, c, house=0.0):
    """A bearing, and round it `house` mm of the part that holds it."""
    d, od, w = (br.BEARINGS.get(typ) or br.RINGS[typ])[:3]
    tube(name, link, "bearing", ax, lo, lo + w, od / 2 + house, d / 2, c, typ=typ)
    return lo + w


def leg():
    hy, hz = HIP[1], HIP[2]
    # hip: bearings.py's own shapes
    who = {"pelvis": "pelvis", "roll link": "hip_roll", "thigh": "hip_pitch"}
    cat = lambda n: "bearing" if n.endswith(("bearing", "ring")) else "plate"
    for n, link, kind, d in br.hip_parts():
        if kind == br.BOX:
            lo, hi, t = d
            box("hip " + n, who[link], cat(n), tuple(a + b for a, b in zip(lo, HIP)), tuple(a + b for a, b in zip(hi, HIP)), t, HIP)
        else:
            ax, lo, hi, r, c = d
            o = [HIP[i] for i in range(3) if i != ax]
            inner = {"pitch ring": br.RINGS[br.PITCH][0] / 2, "yaw ring": br.RINGS[br.YAW][0] / 2}.get(n, br.BEARINGS[br.HIP][0] / 2 if "bearing" in n else None)
            a = (ax, lo + HIP[ax], hi + HIP[ax], r)
            typ = {"pitch ring": br.PITCH, "yaw ring": br.YAW}.get(n, br.HIP)
            if inner:
                tube("hip " + n, who[link], cat(n), *a, inner, (o[0] + c[0], o[1] + c[1]), typ=typ)
            else:
                cyl("hip " + n, who[link], cat(n), *a, (o[0] + c[0], o[1] + c[1]))
    for s, x in (("front", br.LAYER - 8), ("rear", -br.HIP_X)):
        cyl("hip roll shaft " + s, "hip_roll", "plate", 0, x, x + br.BEARINGS[br.HIP][2] + 8, 12.4, (hy, hz))
    module("hip pitch", "hip_roll", "EC-A10020-P2-24", 1, (0, hy + br.PITCH_IN, hz), 1, br.LOCK)
    rm = tuple(a + b for a, b in zip(HIP, br.ROLL_MODULE))
    module("hip roll", "pelvis", "EC-A10020-P2-24", 0, rm, -1, LOCK)
    module("hip yaw", "hip_pitch", "EC-A4315-P2-36", 2, (0, hy, hz - br.R0 - br.LOCK_YAW - br.YAW_L / 2), -1, br.LOCK_YAW)
    tube("hip yaw sleeve", "hip_pitch", "plate", 2, hz + br.YAW_OUT + 6, hz - br.R0 - 2, br.SLEEVE[1], br.SLEEVE[0], (0, hy))
    xe = -(br.LAYER + HIP_SPACER + br.EYE_W / 2)
    for n, (y, z) in zip("ab", br.rod_eyes(0)):
        for lk, o in (("hip_rod_" + n, HIP), ("hip_rod_" + n, rm)):
            cyl("hip rod %s eye" % n, lk, "rod", 0, xe - br.EYE_W / 2, xe + br.EYE_W / 2, br.EYE_D / 2, (o[1] + y, o[2] + z))
        add("hip rod " + n, "hip_rod_" + n, "rod", "rod", (xe, hy + y, hz + z), (xe, rm[1] + y, rm[2] + z), br.ROD_ACROSS / 2, 30.0)
        add("hip rod %s threads" % n, "hip_rod_" + n, "rod", "rod", (xe, hy + y, hz + z), (xe, rm[1] + y, rm[2] + z), 4.0, 11.0)
    a = br.tilt() - math.radians(br.ROLL_MID)
    box("hip crank", "hip_crank", "crank", (-br.WEB[1], rm[1] - br.ARM - 12.5, rm[2] - 12.5), (-br.WEB[0], rm[1] + br.ARM + 12.5, rm[2] + 12.5), a, (0, rm[1], rm[2]))

    # thigh
    top = hz + br.YAW_TOP - br.RINGS[br.YAW][2] - 2.0          # under the yaw ring
    y = lambda v: hy + v
    cyl("yaw coupling", "thigh", "plate", 2, top - 1, hz + br.YAW_OUT - 1, 26.5, (0, hy))
    box("thigh flange", "thigh", "plate", (-25, y(-52), top - 9), (68, y(52), top - 1.5))
    box("thigh plate, rear", "thigh", "plate", (-25, y(-51), KNEE_Z + 63), (-20, y(51), top - 9))
    for n, u, v in (("inner", -52, -42), ("outer", 42, 52)):
        box("thigh rail, " + n, "thigh", "plate", (44, y(u), KNEE_Z + 63), (68, y(v), top - 9))
    box("thigh floor", "thigh", "plate", (-25, y(-52), KNEE_Z + 63), (68, y(52), KNEE_Z + 68))
    tube("knee housing plate", "thigh", "plate", 1, y(-34), y(-27.2), 62, 50.5, (0, KNEE_Z))     # on the module's rear bolts, round its slimmer end
    box("knee housing plate, root", "thigh", "plate", (-25, y(-34), KNEE_Z + 58), (50, y(-27.2), KNEE_Z + 63))
    box("fan, thigh", "thigh", "fan", (44, y(-40), KNEE_Z + 74), (69, y(40), KNEE_Z + 154), typ="fan 80 x 80 x 25")
    # the thigh's own string: its battery management on the rails' front, over the fan, which takes its heat; its fuse behind it
    box("BMS, thigh", "thigh", "box", (69, y(-47.5), KNEE_Z + 155.5), (78, y(47.5), KNEE_Z + 220.5), typ="Tiny BMS s516 30 A")
    # lying across, bolted to a plate that insulates, between the rails, which carry a film before its blades (Plone, 2026-12-26)
    S, z = dict(typ="MDC08B50B"), KNEE_Z
    box("fuse, thigh", "thigh", "box", (51, y(-19), z + 160), (61.2, y(19), z + 182.6), **S)
    for n, u, v, w, k in (("inner", -40.6, -19, -42, -31), ("outer", 19, 40.6, 41.5, 31)):
        box("fuse, thigh, blade " + n, "thigh", "box", (55, y(u), z + 161), (57.6, y(v), z + 181.6), **S)
        box("fuse, thigh, bolt " + n, "thigh", "box", (57.6, y(k - 6.5), z + 165), (65, y(k + 6.5), z + 178), note="assumed size")
        box("fuse, thigh, film " + n, "thigh", "box", (51, y(w), z + 157), (66, y(w + 0.5), z + 186), note="assumed size")
    box("fuse, thigh, carrier", "thigh", "plate", (46, y(-42), z + 157), (51, y(42), z + 186), note="assumed size")
    block("pack, thigh", "thigh", (-18.5, y(-51), KNEE_Z + 68.2), (1, 2, 0), 12, END + 0.5, closed=False)       # the thigh's floor and flange close its ends
    module("knee", "thigh", "EC-A10020-P2-24", 1, (0, hy, KNEE_Z), 1, LOCK)

    # shank
    cx, cz = CALF_MODULE
    cyl("knee hub", "shank", "plate", 1, y(43.5), y(51), 34, (0, KNEE_Z))
    box("shank arm", "shank", "plate", (-10, y(43.5), 412), (34, y(51), KNEE_Z))
    box("shank bridge", "shank", "plate", (4, y(-37), 412), (34, y(51), 419))
    tube("calf housing plate", "shank", "plate", 1, y(-37), y(-31.2), 62, 50.5, (cx, cz))
    box("calf housing plate, head", "shank", "plate", (4, y(-37), cz + 55), (48, y(-31.2), 419))
    module("ankle pitch", "shank", "EC-A10020-P2-24", 1, (cx, y(-4), cz), 1, LOCK)
    box("shank flange", "shank", "plate", (-20, y(-37), 270), (48, y(20), 277))
    box("calf housing plate, foot", "shank", "plate", (-10, y(-37), 270), (48, y(-31.2), 295))
    box("shank tube", "shank", "plate", (-20, y(-17), 146), (8, y(17), 270))
    box("fan, calf", "shank", "fan", (24, y(-30), 188), (49, y(50), 268), typ="fan 80 x 80 x 25")     # before the shank, under the module: no air passes the knee. 10 mm outward: flush with the ankle inside, no wider than the rod outside
    # What holds it: two strips of aluminium, 12 x 2.5 mm, behind its frame's lower and upper holes, each on two feet screwed to the shank tube (Plone, 2026-12-26)
    for n, z in (("lower", 192.25), ("upper", 263.75)):
        box("fan bracket, calf, " + n, "shank", "plate", (21.3, y(-30), z - 6), (23.8, y(50), z + 6))
        for t in (-14.5, 12):
            box("fan bracket, calf, %s, foot %+d" % (n, t), "shank", "plate", (8.1, y(t), z - 6), (21.3, y(t + 2.5), z + 6))
    for s in (1, -1):
        box("ankle fork %+d" % s, "shank", "plate", (-17, y(min(s * 17, s * 29)), 95), (1, y(max(s * 17, s * 29)), 146))
        ring("ankle bearing %+d" % s, "shank", 1, y(17 if s > 0 else -29), "6005", (0, ANKLE_Z), 2)
        cyl("ankle shaft %+d" % s, "ankle", "plate", 1, y(min(s * 15, s * 29)), y(max(s * 15, s * 29)), 12.4, (0, ANKLE_Z))
    ax, az = pin(ANKLE_R, 180 + ANKLE_MID)
    up, dn = ANKLE_PLANES
    cyl("ankle crank, disc on the output", "ankle_crank", "crank", 1, y(39), y(45), 31, (cx, cz))
    bar("ankle crank arm", "ankle_crank", "crank", (cx, y(42), cz), (cx + ax, y(42), cz + az), 24, 6, across=True)
    cyl("ankle crank pin", "ankle_crank", "crank", 1, y(42), y(up + 4.5), 5, (cx + ax, cz + az))
    cyl("ankle rod eye, top", "ankle_rod", "rod", 1, y(up) - EYE_W / 2, y(up) + EYE_W / 2, EYE_D / 2, (cx + ax, cz + az))
    cyl("ankle rod eye, foot", "ankle_rod", "rod", 1, y(dn) - EYE_W / 2, y(dn) + EYE_W / 2, EYE_D / 2, (ax, ANKLE_Z + az))
    lo, hi = (ax, y(dn), ANKLE_Z + az), (cx + ax, y(up), cz + az)
    add("ankle rod", "ankle_rod", "rod", "rod", lo, hi, ROD_R, STUD)
    add("ankle rod's threads", "ankle_rod", "rod", "rod", lo, hi, STUD_R, 13.0)

    # ankle and foot
    box("ankle block", "ankle", "plate", (-14, y(-15), 56), (14, y(15), 84))
    bar("ankle lever", "ankle", "crank", (0, y(-3), ANKLE_Z), (ax, y(-3), ANKLE_Z + az), 24, 8, across=True)
    cyl("ankle pin", "ankle", "crank", 1, y(-5.5), y(dn + 4.5), 5, (ax, ANKLE_Z + az))
    box("ankle roll hub", "ankle", "plate", (14, y(-14), 56), (26.3, y(14), 84))
    cyl("ankle roll flange", "ankle", "plate", 0, 26.3, 28, 29.5, (hy, ANKLE_Z))
    ring("ankle roll ring", "foot", 0, 28.5, br.YAW, (hy, ANKLE_Z), 3)
    cyl("ankle roll coupling", "ankle", "plate", 0, 28, 42.5, 26.5, (hy, ANKLE_Z))
    module("ankle roll", "foot", "EC-A4315-P2-36", 0, (43.0 + 34.75, hy, ANKLE_Z), -1, LOCK)
    tube("ankle roll sleeve", "foot", "plate", 0, 44, 113, 31, 28.5, (hy, ANKLE_Z))
    box("ring foot", "foot", "plate", (28.5, y(-40), 22), (41.5, y(40), 26))
    box("module foot, front", "foot", "plate", (100, y(-28), 22), (112, y(28), 41))
    box("module foot, rear", "foot", "plate", (46, y(-28), 22), (56, y(28), 41))
    # the force sensor between the two: all that the ground gives the foot goes through it
    box("foot carrier", "foot", "plate", (-4, y(-40), 18.2), (112, y(40), 22))
    cyl("foot force sensor", "foot", "sensor", 2, 9, 18.2, 32.5, (30, hy), typ="M3564F")
    box("sole plate", "foot", "plate", (-85, y(-45), 3), (166, y(45), 9))
    for s in (1, -1):
        box("sole rail %+d" % s, "foot", "plate", (-85, y(min(s * 38, s * 45)), 9), (166, y(max(s * 38, s * 45)), 17))
    cyl("foot sensor board", "foot", "sensor", 2, 9.5, 22.8, 27, (-55, hy), typ="M8123B2")


def arm():
    sy, sz = SHOULDER[1], SHOULDER[2]
    y = lambda v: sy + v
    module("shoulder pitch", "torso", "EC-A10020-P1-12", 1, (0, y(-70), sz), 1)
    cyl("shoulder hub", "shoulder", "plate", 1, y(-39), y(-31.5), 23, (0, sz))
    tube("shoulder roll sleeve", "shoulder", "plate", 0, -34, 28, 31, 28.5, (sy, sz))
    module("shoulder roll", "shoulder", "EC-A4315-P2-36", 0, (0, sy, sz), 1)
    cyl("shoulder roll journal", "shoulder", "plate", 0, -46, -35, 12.4, (sy, sz))
    ring("shoulder roll bearing", "arm_roll", 0, -46, "61905", (sy, sz), 3)
    b0, b1 = sz - 34.5, sz - 40.0
    box("shoulder yoke, front", "arm_roll", "plate", (36, y(-20), b1), (42, y(20), sz + 20))
    box("shoulder yoke, rear", "arm_roll", "plate", (-46, y(-16), b1), (-37, y(16), sz - 20))
    box("shoulder yoke, top of the arm", "arm_roll", "plate", (-46, y(-20), b1), (42, y(20), b0))
    ym = b1 - 1.0 - 34.75
    module("shoulder yaw", "arm_roll", "EC-A4315-P2-36", 2, (0, sy, ym), -1)
    yo = ym - 34.75
    for n, x in (("front", 28.5), ("rear", -32.5)):
        box("upper arm rail, " + n, "arm_roll", "plate", (x, y(-14), yo - 10), (x + 4, y(16), b1))
    tube("upper arm sleeve", "arm_roll", "plate", 2, yo - 32, yo - 6, 31, 28.5, (0, sy))
    tube("upper arm collar", "arm_roll", "plate", 2, yo - 8, yo - 4, 32.5, 28.5, (0, sy))
    ring("shoulder yaw bearing", "arm_roll", 2, yo - 32, "61905", (0, sy), 7.5)
    cyl("shoulder yaw shaft", "upper_arm", "plate", 2, yo - 34, yo - 0.5, 12.4, (0, sy))
    cyl("upper arm tube", "upper_arm", "plate", 2, ELBOW_Z + 31, yo - 34, 22, (0, sy))
    ec = -3.0
    module("elbow", "upper_arm", "EC-A4315-P2-36", 1, (0, y(ec), ELBOW_Z), 1)
    tube("elbow sleeve", "upper_arm", "plate", 1, y(ec - 34), y(ec + 28), 31, 28.5, (0, ELBOW_Z))
    eo = ec + 34.75
    cyl("elbow hub", "forearm", "plate", 1, y(eo + 1), y(eo + 6), 20, (0, ELBOW_Z))
    box("forearm arm", "forearm", "plate", (-16, y(eo + 1), 1042), (16, y(eo + 6), ELBOW_Z))
    wy = 968.0
    module("wrist yaw", "forearm", "EC-A4310-P2-36", 2, (0, sy, wy + 30.25), -1)
    box("forearm top", "forearm", "plate", (-16, y(-20), 1031), (16, y(eo + 6), 1042))
    tube("forearm sleeve", "forearm", "plate", 2, wy + 6, 1031, 31, 28.5, (0, sy))
    cyl("wrist hub", "wrist_yaw", "plate", 2, 962.8, wy - 0.5, 18, (0, sy))
    # Wrist pitch, slim (Plone, 2026-12-25): the module hangs in a strap 1 mm thick, screwed to a cradle over it, and by two of
    # its front screws. So its rear face is free, and the cables lie flat on it. The strap leaves 8 mm at the rear for the plug.
    zp, zr = WRIST_PITCH_Z, WRIST_ROLL_Z
    a, b = -28.65, 24.65                                    # the module's ends, from the middle of the forearm
    module("wrist pitch", "wrist_yaw", "DM-J4340-2EC", 1, (0, y((a + b) / 2), zp), 1)
    tube("wrist strap", "wrist_yaw", "plate", 1, y(a + 8), y(b - 3), 29.5, 28.5, (0, zp))
    for n, x0, x1, x2 in (("front", 19, 26, 34), ("rear", -19, -26, -34)):
        box("wrist cradle, " + n, "wrist_yaw", "plate", (min(x0, x1), y(a + 8), zp + 24.5), (max(x0, x1), y(b - 3), zp + 28.8))
        box("wrist cradle, strap's end, " + n, "wrist_yaw", "plate", (min(x1, x2), y(a + 8), zp + 22), (max(x1, x2), y(b - 6), zp + 28.8))
    box("wrist cradle, at the output", "wrist_yaw", "plate", (-18, y(b + 0.1), zp + 22.6), (18, y(b + 4), zp + 28.8))
    cyl("wrist arm, on the output", "wrist_pitch", "plate", 1, y(b + 0.1), y(b + 4), 20, (0, zp))
    box("wrist arm", "wrist_pitch", "plate", (-22, y(b + 0.1), zr + 13.9), (22, y(b + 4), zp))
    box("wrist arm, front edge", "wrist_pitch", "plate", (21, y(b + 0.1), zr + 14.5), (29.8, y(b + 4), zr + 42))
    box("wrist arm, corner", "wrist_pitch", "plate", (14, y(21.8), zr + 22), (29.8, y(b + 4), zr + 28.8))
    box("wrist roll plate, ear", "wrist_pitch", "plate", (25.6, y(2), zr + 14.5), (29.8, y(b + 4), zr + 28.5))
    tube("wrist roll plate", "wrist_pitch", "plate", 0, 25.6, 29.8, 28, 17.8, (sy, zr))
    module("wrist roll", "wrist_pitch", "EC-A4310-P2-36", 0, (0, sy, WRIST_ROLL_Z), 1)
    m = WRIST_ROLL_Z - 34.0
    box("hand mount, front", "hand", "plate", (31.3, y(-18), m), (36, y(18), WRIST_ROLL_Z + 12))
    box("hand mount", "hand", "plate", (-22, y(-18), m), (36, y(18), m + 5))
    box("hand", "hand", "box", (-38, y(-20), m - 177), (38, y(20), m), typ="Linker Hand O6", note="its envelope held open, without the thumb")


def trunk():
    # pelvis
    module("trunk roll", "pelvis", "SEAF70A16NG02", 0, (56.5, 0, TRUNK_ROLL_Z), -1, LOCK)
    ring("waist roll bearing, front", "pelvis", 0, 4, "61905", (0, TRUNK_ROLL_Z), 2)
    ring("waist roll bearing, rear", "pelvis", 0, -60, "61905", (0, TRUNK_ROLL_Z), 2)
    cyl("waist roll hub", "waist_roll", "plate", 0, 21, 23.5, 30, (0, TRUNK_ROLL_Z))
    cyl("waist roll shaft", "waist_roll", "plate", 0, -74, 21, 12.4, (0, TRUNK_ROLL_Z))
    box("pelvis plate, front", "pelvis", "plate", (24, -27, 993), (30, 27, 1050))
    box("pelvis web, front", "pelvis", "plate", (4, -14, 993), (13, 14, 1068))
    box("pelvis web, rear", "pelvis", "plate", (-60, -14, 993), (-51, 14, 1068))
    # waist: the pitch module 2 mm to the left, so that the trunk leans about as far either way with the lock at its right end
    o, e = 2.0, LOCK
    box("waist back plate, foot", "waist_roll", "plate", (-74, -17, 1076), (-67, 17, 1140))
    box("waist back plate", "waist_roll", "plate", (-74, o - 50 - e, 1140), (-67, o + 42, 1232))
    module("trunk pitch", "waist_roll", "EC-A10020-P2-24", 1, (0, o, TRUNK_PITCH_Z), 1, LOCK)
    box("waist ear, rear", "waist_roll", "plate", (-74, o - 50 - e, 1170), (40, o - 43.5 - e, 1232))
    cyl("trunk pitch journal", "waist_roll", "plate", 1, o - 61 - e, o - 50 - e, 12.4, (0, TRUNK_PITCH_Z))
    ring("trunk pitch bearing", "waist_pitch", 1, o - 61 - e, "61905", (0, TRUNK_PITCH_Z), 4)
    box("waist arm, output", "waist_pitch", "plate", (-26, o + 43.5, 1178), (26, o + 50, 1275))
    # this arm and the top plate's end over it 36 mm wide, 52 and 68 before, so that the cables going up into the chest pass them (Plone, 2026-12-26)
    box("waist arm, bearing", "waist_pitch", "plate", (-18, o - 61 - e, 1228), (18, o - 52 - e, 1275))
    box("waist arm, bearing's sides", "waist_pitch", "plate", (-26, o - 67 - e, 1182), (26, o - 62 - e, 1230))
    box("waist arm, bearing's sides, neck", "waist_pitch", "plate", (-18, o - 67 - e, 1230), (18, o - 62 - e, 1275))
    box("waist top plate", "waist_pitch", "plate", (-34, -55, 1268), (34, o + 50, 1275))
    box("waist top plate, right end", "waist_pitch", "plate", (-18, o - 67 - e, 1268), (18, -55, 1275))
    # yaw
    module("trunk yaw", "waist_pitch", "EC-A4315-P2-36", 2, (0, 0, 1276 + 34.75), 1)
    tube("trunk yaw sleeve", "waist_pitch", "plate", 2, 1275, 1292, 34.8, 28.5, (0, 0))
    ring("trunk yaw ring", "torso", 2, 1277, br.PITCH, (0, 0), 4)
    cyl("trunk yaw hub", "torso", "plate", 2, 1346, 1350, 26, (0, 0))
    # chest
    # in the front of the floor a slot of 27 x 36 mm, for the waist's ten cables (Plone, 2026-12-26)
    (x0, x1), (y0, y1) = SLOT
    box("chest floor, front", "torso", "plate", (54, -69, 1277), (90, y0, 1283))
    box("chest floor, front, left of the slot", "torso", "plate", (54, y1, 1277), (90, 69, 1283))
    box("chest floor, front, behind the slot", "torso", "plate", (54, y0, 1277), (x0, y1, 1283))
    box("chest floor, front, before the slot", "torso", "plate", (x1, y0, 1277), (90, y1, 1283))
    box("chest floor, rear", "torso", "plate", (-64, -69, 1277), (-54, 69, 1283))
    for s in (1, -1):
        box("chest floor, side %+d" % s, "torso", "plate", (-64, min(s * 54, s * 69), 1277), (78, max(s * 54, s * 69), 1283))
        box("chest side plate %+d" % s, "torso", "plate", (-60, min(s * 64, s * 69), 1283), (60, max(s * 64, s * 69), 1477), hole=LEAD_HOLE if s < 0 else None)
    # a tongue of the floor, under the BMS, for the foot of the chest fuse's carrier (Plone, 2026-12-26)
    box("chest floor, tongue", "torso", "plate", (90, -69, 1277), (118, -57, 1283))
    box("chest floor, tongue's end", "torso", "plate", (104.6, -91, 1277), (118, -69, 1283))
    # its top plate, cut out in three places for the neck's cables (neck.py): a slot on each side of the compute module and a notch at the rear
    box("chest top plate", "torso", "plate", (-38.5, -45.5, 1471), (62, 45.5, 1477))
    for s, (a, b) in ((1, (-17, 25)), (-1, (-12.5, 31))):
        side = lambda n, x0, x1, y0, y1: box("chest top plate, side %+d, %s" % (s, n), "torso", "plate", (x0, min(s * y0, s * y1), 1471), (x1, max(s * y0, s * y1), 1477))
        side("behind the slot", -45, a, 45.5, 69)
        side("before the slot", b, 62, 45.5, 69)
        side("beside the slot", a, b, 60, 69)
        side("beside the notch", -45, -38.5, 12, 45.5)
    box("chest yaw bridge", "torso", "plate", (-60, -64, 1346), (60, 64, 1350))
    # neck
    module("neck yaw", "torso", "EC-A3814-H14-107", 2, (0, 0, 1479 + 39.25), 1)
    tube("neck sleeve", "torso", "plate", 2, 1477, 1535, 30, 27, (0, 0))
    cyl("neck hub", "neck", "plate", 2, 1558.5, 1562, 18, (0, 0))
    module("neck pitch", "neck", "EC-A3814-H14-107", 1, (0, 0, NECK_PITCH_Z), 1)
    # its lower outer corner cut off, where the neck's cables pass (neck.py)
    box("neck cradle", "neck", "plate", (-16, -39.5, 1559), (16, 32, 1562.5))
    box("neck cradle, corner", "neck", "plate", (-16, -44.2, 1560.3), (16, -37.2, 1563.8), -math.pi / 4, (0, -40.7, 1562.05))
    box("neck cradle, end", "neck", "plate", (-16, -44, 1564), (16, -40, 1600))
    # head
    box("head arm", "head", "plate", (-18, 40, 1578), (18, 45, 1630))
    # the microphones' flat cable, 13 wide: from their core board up through a slot in the head's floor, between the real-time PC and the depth camera, and round the router
    for i, (x, z) in enumerate((((57.4, 74), (1624.1, 1624.6)), ((57.4, 57.9), (1624.6, 1680)), ((57.9, 83), (1679.5, 1680)), ((82.5, 83), (1680, 1727)), ((62, 82.5), (1726.5, 1727)))):
        box("harness, microphones' flat cable, %d" % (i + 1), "head", "harness", (x[0], -6.5, z[0]), (x[1], 6.5, z[1]))
    for n, lo, hi in (("", (-60, -52), (56.4, 52)), (", front", (58.9, -52), (100, 52)), (", left of the slot", (56.4, 8), (58.9, 52)), (", right of the slot", (56.4, -52), (58.9, -8))):
        box("head floor" + n, "head", "plate", (*lo, 1625), (*hi, 1630))       # no wider than the real-time PC on it: the neck's cables rise past both its sides


# -- the pack ---------------------------------------------------------------------------
# Amprius SA03, 139.0 x 52.5 x 6.32 mm at 30% charge; in the pack 139.6 x 54.0 on a pitch of 8 (pack.csv's); walls of 3 mm
CELL, PITCH, WALL = (139.6, 54.0, 7.07), 8.0, 3.0
END = 8.0                                # the cells have both terminals at one end: the room kept there for tabs, bars and film, assumed
BLOCKS = []


def block(name, link, lo, axes, n, end, closed=True):
    """n cells in a walled box from `lo`; axes: along which of x, y, z they are stacked, long, wide; end: the room at the terminals, below 0
    where they are at the low end; closed: with walls of its own at both ends, not between two plates of the frame."""
    d = [0.0, 0.0, 0.0]
    st, ln, wd = axes
    d[st], d[ln], d[wd] = n * PITCH + 2 * WALL, CELL[0] + 2 * WALL * closed + abs(end), CELL[1] + 2 * WALL
    box(name, link, "pack", lo, tuple(a + b for a, b in zip(lo, d)), typ="%d SA03 cells" % n, cells=n)
    BLOCKS.append(dict(name=name, link=link, lo=lo, size=tuple(d), axes=axes, n=n, shift=-end / 2))


# -- the harness -------------------------------------------------------------------------
# The cables, their rows and the loops beside the joints are in wires.py, which also checks each loop through its
# joint's travel. Drawn here: the loops at rest, and the clamped runs whose way is known or was assumed before:
# those of the chest and the foot, 8 mm in radius and 4, stand for rows not laid out. The waist's are in waist.py, the neck's in neck.py.
RUNS = {
    "foot": ("foot", (50, 126, 33), (98, 126, 33), 4),
    "chest": ("torso", (0, 45, 1294), (0, 45, 1342), 8),
}


def harness():
    import bars
    import junction
    import leads
    import neck
    import shoulder
    import waist
    import wires
    for n, (link, a, b, r) in RUNS.items():
        add("harness, " + n, link, "harness", "rod", tuple(map(float, a)), tuple(map(float, b)), float(r), 0.0, note="assumed size")
    box("harness, splice box in the forearm", "forearm", "harness", *wires.SPLICE, note="assumed size")
    for n, a, b, r in wires.cables():
        add(n, "pelvis", "harness", "rod", a, b, r, 0.0)
    # the chest string's lead, from the fuse through the current sensor and the side plate's hole to the power board
    line = wires.lead()[0]
    line = [*line[:-2:6], *line[-2:]]
    add("harness, chest string's lug", "torso", "harness", "rod", *wires.LEAD["lug"], 4.5, 0.0, note="assumed size")
    for i, (a, b) in enumerate(zip(line, line[1:])):
        add("harness, chest string's lead %d" % (i + 1), "torso", "harness", "rod", tuple(map(float, a)), tuple(map(float, b)), wires.LEAD["across"] / 2, 0.0, typ="HEAT 180 SiF 1 x 10")
    # between the pack's boxes in the chest (Plone, 2026-12-26), at their rear, where the cells' terminals are. From minus to plus: the middle
    # box's seven pairs, the left box's two and one cell of the third, whose other stands in the right box, then the right's two. So the whole
    # current goes from the middle to the left, and half of it on each of the two wires across
    s = lambda n, lo, hi: box("harness, chest string's " + n, "torso", "harness", lo, hi, note="assumed size")
    s("plus, strap", (-68.5, -110, 1272), (101.5, -98, 1274.5))
    s("plus, strap, front", (89.1, -100, 1274.5), (101.5, -98, 1284))
    s("plus, strap, rear", (-71, -110, 1272), (-68.5, -98, 1290))
    s("minus, strap", (-62.8, -46, 1334), (-60.2, -34, 1352))
    s("link, middle to left", (-71, 46, 1363), (-68.5, 78, 1375))
    s("link, middle to left, down", (-71, 66, 1325), (-68.5, 78, 1363))
    for i, z in enumerate((1349.6, 1344.8)):
        ends = [(-65.0, t * (72.0 + 5 * i), z) for t in (-1, 1)]
        for n, a, b in (("", *ends), (", right", ends[0], (*ends[0][:2], 1335.5)), (", left", ends[1], (*ends[1][:2], 1335.5))):
            add("harness, chest string's link, across %d%s" % (i + 1, n), "torso", "harness", "rod", a, b, 2.1, 0.0, typ="4 mm2", note="assumed size")
    for n, link, a, b, w, t, thin, loop in wires.drawn():
        add(n, link, "loop" if loop else "harness", BAR, a, b, w, t, thin=thin)
    for n, link, a, b, r, moves, typ in (*waist.pieces(), *waist.cores.pieces()):
        add(n, link, "loop" if moves else "harness", "rod", a, b, r, 0.0, typ=typ)
    for n, link, a, b, r in leads.pieces():
        add(n, link, "harness", "rod", a, b, r, 0.0, typ="FLRY-B 2.5" if r < 2 else "", note="" if r < 2 else "assumed size")
    for n, a, b, r, typ in bars.pieces():
        add(n, "pelvis", "harness", "rod", a, b, r, 0.0, typ=typ)
    for n, a, b, r, typ in junction.pieces():
        add(n, "pelvis", "harness", "rod", a, b, r, 0.0, typ=typ)
    for n, link, a, b, r, moves, typ in (*neck.pieces(), *shoulder.pieces()):
        add(n, link, "loop" if moves else "harness", "rod", a, b, r, 0.0, typ=typ)
    for n, link, a, b, w, t, thin in (*waist.trays(), *shoulder.guides()):
        add(n, link, "tray", BAR, a, b, w, t, thin=thin, note="assumed size")


def strip(name, link, length, w, z, a, b, cx, front, typ, p=2.4):
    """A flat antenna lying along the inside of a cover, its middle at the front or the back: chords of
    20 mm round an oval of half-axes a, b about (cx, 0), its width up."""
    def at(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return cx + a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)
    run = []
    for s in (1, -1):
        mid = 0.0 if front else 180.0
        got, k, left = [at(mid)], mid, length / 2
        while left > 0.5:
            k += s * 0.25
            d = math.dist(at(k), got[-1])
            if d >= min(20.0, left):
                left -= d
                got.append(at(k))
        run = got[::-1] if s > 0 else run + got[1:]
    for q, (u, v) in enumerate(zip(run, run[1:])):
        add("antenna, %s %d" % (name, q + 1), link, "antenna", BAR, (*u, z), (*v, z), w, 0.4, upright=True, typ=typ)


def antennas():
    """The router's (Plone, 2026-12-25): two of Taoglas's FXUB85, one mobile antenna each, and its FXP523, three for
    Wi-Fi on one strip. The first asks for about 20 mm from metal. The head is full of metal at the router's height, so
    they lie in the chest's cover, above the shoulders' axis, one before and one behind. Two mobile sockets and the
    one for satellites stay empty."""
    strip("mobile, front", "torso", 163.8, 21.0, 1470.0, 88.0, 138.0, 0.0, True, "FXUB85")
    strip("mobile, back", "torso", 163.8, 21.0, 1470.0, 88.0, 138.0, 0.0, False, "FXUB85")
    strip("Wi-Fi", "head", 80.0, 20.0, 1598.0, 78.0, 70.0, 31.0, False, "FXP523")


LUGS = (66.5, 78.5), (23.5, 47.0)       # the cut in the front power board for the lugs of the waist's cores for the motors, x and y
NOTCH = (61.5, 86.0), (1.0, 20.5)       # the notch in its front edge, for the waist's thin cores
CONNECTORS = ("A", 79.8), ("B", 66.1), ("C", 52.4)       # the chest string's three on the monitors' board, their middles along x


def power_board():
    """In two parts (Plone, 2026-12-26). The rear one stands, with the two converters behind it and their fins in the air just before the
    fans; the front one lies over the ends of the waist's cables. The two converters, their heat sinks, the relays, the regulators and the capacitors at their
    makers' sizes, but where `note` says assumed."""
    A = "assumed size"
    b = lambda n, lo, hi, **k: box("power board, " + n, "torso", "box", lo, hi, **k)
    b("rear", (-35.1, -58.2, 1293), (-33.5, 62, 1344), note=A)
    b("rear, 12 V converter", (-49.5, -59.2, 1294), (-35.1, -0.8, 1330.8), typ="MPQ0125V3NBMC")
    b("rear, 24 V converter", (-47.8, 0.2, 1294), (-35.1, 62, 1334.2), typ="200QBW4_4824S2.25-HS")
    b("rear, 12 V converter's heat sink", (-60.9, -58.95, 1294), (-49.5, -1.05, 1330.8), typ="547-45AB")
    b("rear, 24 V converter's heat sink", (-62.8, 0.2, 1294), (-47.8, 62, 1334.2), typ="200QBW4_4824S2.25-HS")
    # the pins come through the board; the 12 V converter's are trimmed to 0.5 mm, for the monitors stand right before them
    b("rear, 12 V converter's pins, in", (-33.5, -56.2, 1302), (-33, -54.6, 1323), note=A)
    b("rear, 12 V converter's pins, out", (-33.5, -5.4, 1302), (-33, -3.8, 1323), note=A)
    b("rear, 24 V converter's pins", (-33.5, 4, 1296), (-30.5, 58, 1332), note=A)
    b("rear, minus strap's terminal", (-60.2, -46, 1335), (-35.1, -34, 1341), note=A)
    for n, z in (("12", 1294), ("24", 1310.5)):
        b("rear, input capacitor, %s V" % n, (-30.5, 36.5, z), (-14.5, 61.5, z + 16), typ="220 uF, 100 V")
    b("rear, output capacitor, 12 V", (-30.5, 24.3, 1327.5), (-22.5, 35.8, 1335.5), typ="ULR477M1CF1A")
    b("rear, output capacitor, 24 V", (-30.5, 24, 1316), (-20.5, 36.5, 1326), typ="220 uF, 35 V")
    b("bar between the two", (-33.5, 57.5, 1340.5), (36, 61.5, 1343.5), note=A)
    # cut out where the lugs of the motors' cores and the 28 thin cores come up from below (Plone, 2026-12-27)
    (x0, x1), (y0, y1) = LUGS
    (u0, _), (v0, v1) = NOTCH
    for n, lo, hi in (("", (36, -59.4), (86, v0)), (", behind the notch", (36, v0), (u0, v1)), (", between the cuts", (36, v1), (86, y0)), (", left end", (36, y1), (86, 60)),
                      (", before the lugs", (x1, y0), (86, y1)), (", behind the lugs", (36, y0), (x0, y1))):
        b("front" + n, (*lo, 1318.4), (*hi, 1320), note=A)
    for s, x, k in (("plus", 62.5, 1), ("minus", 82.5, -1)):
        side = lambda u, v: sorted((x + k * u, x + k * v))
        for i in range(3):
            y = y0 + 3.5 + 8 * i
            b("front, waist's %s terminal %d" % (s, i + 1), (x - 3.5, y - 3.5, 1320), (x + 3.5, y + 3.5, 1330.4), note=A)       # its screw's head counted
            for n, (u, v), w, z in (("", side(-3, 7.5), 3, 1327), (", barrel", side(4.5, 8.5), 2, 1316)):
                b("front, waist's %s lug %d%s" % (s, i + 1, n), (u, y - w, z), (v, y + w, 1328), note=A)
    # on top, the cores coming down into them: rows of two contacts 3 mm apart, no two plugs alike
    for n, x, y, rows in (("24 and 5 V", 72.7, -3, 6), ("CAN", 81.6, -3, 7), ("EtherCAT", 72.7, -27, 2)):
        b("front, waist's plug, " + n, (x - 4.4, y - 3 * (rows - 1) - 7.2, 1320), (x + 4.4, y, 1340), note=A)
    # a copper bar, bolted to the monitors' board's terminal behind it, which takes the lead's lug on its arm
    b("front, plus lead's terminal", (36, -57.4, 1320), (46, -51, 1334), note=A)
    b("front, plus lead's terminal, head", (36, -57.4, 1334), (46, -54, 1344), note=A)
    b("front, plus lead's terminal, arm", (27, -59.4, 1336.5), (36, -51, 1343.5), note=A)
    b("front, plus lead's terminal, screw", (37.5, -54, 1336), (44.5, -50.6, 1343), note=A)
    # eight blade fuses for what hangs on the pack and for the edge module, ten small ones for the rest of the 12 and 24 V; which branch has which is a count of our own
    for i in range(8):
        y = -49.5 + 7.1 * i
        b("front, fuse %d, holder" % (i + 1), (38, y, 1320), (54, y + 6.73, 1327.4), typ="Keystone 3568")
        b("front, fuse %d" % (i + 1), (40.55, y + 1.47, 1327.4), (51.45, y + 5.27, 1336.2), typ="0997")
    for i in range(6):
        x, y = 38 + 5.4 * (i % 3), 8 + 11 * (i // 3)
        b("front, small fuse %d" % (i + 1), (x, y, 1320), (x + 5.03, y + 10.62, 1324.24), typ="154 OMNI-BLOK")
    b("front, small fuse 7", (38, 30.4, 1320), (48.62, 35.43, 1324.24), typ="154 OMNI-BLOK")
    for i in range(3):          # under the board
        b("front, small fuse %d" % (i + 8), (38 + 5.4 * i, 8, 1314.16), (43.03 + 5.4 * i, 18.62, 1318.4), typ="154 OMNI-BLOK")
    for n, y in (("discharge", 38.3), ("charge", 46.8)):
        b("front, relay, " + n, (38, y, 1320), (58.5, y + 7.2, 1335.3), typ="G5NB-1A-E")
    for n, y in (("bridges", -58), ("OBC", -38)):
        b("front, 5 V, " + n, (39, y, 1310.4), (56.8, y + 17.8, 1318.4), typ="D24V22F5")
    b("front, coil driver", (40, -14, 1316.9), (46, -8, 1318.4), typ="TPS274160B", note=A)
    b("front, always-on 3.3 V", (48, -14, 1316.4), (54, -8, 1318.4), typ="TPSM365R3", note=A)
    b("front, plugs", (56, -57, 1320), (68, -1.5, 1332), note=A)
    # where the charging branch comes onto the board, on its underside: on top the cores of the arms' cables are in the way. Its plus goes on to the fuse
    b("front, tongue", (38, 60, 1318.4), (62, 62.5, 1320), note=A)
    for n, x in (("plus", 44), ("minus", 57.5)):
        b("front, charging %s terminal" % n, (x - 3.5, 55.1, 1308), (x + 3.5, 62.1, 1318.4), note=A)
        b("front, charging %s lug" % n, (x - 3, 55.6, 1310.4), (x + 7.5, 61.6, 1311.4), note=A)
        b("front, charging %s lug, barrel" % n, (x + 4.5, 56.6, 1302.9), (x + 8.5, 60.6, 1310.4), note=A)
    b("front, arms' plugs", (62.5, 52, 1320), (83.6, 60, 1332), note=A)


def compute():
    """The edge module on its carrier: the carrier and its plugs from its maker's model, the module 15.29 high on standoffs of 4.2."""
    c = lambda n, x, y, z, **k: box("compute module, " + n, "torso", "box", (x[0], y[0], z[0]), (x[1], y[1], z[1]), **k)
    x0, z0 = 40.5, 1427.0        # the carrier's front edge and its underside
    e = lambda a, b: (x0 - b, x0 - a)        # its maker's model counts from the edge with the tall plugs
    c("carrier", e(0, 108), (-46, 46), (z0, z0 + 2), typ="AGX302")
    for n, (a, b), (u, v), h in (("power plug", (-3.6, 16.3), (-35.8, -21.6), 13.4), ("network plugs", (-1.5, 11.3), (-15.8, 18.4), 11.8), ("plug, left", (36.6, 58.5), (35.3, 42), 10.7),
                                 ("plugs, rear left", (94.96, 109.3), (16, 35.5), 8.2), ("plug, rear right", (96, 109.3), (-35.2, -22.8), 8.2)):
        c(n, e(a, b), (u, v), (z0 - h, z0), typ="AGX302")
    c("Jetson T5000", e(4, 104), (-43.5, 43.5), (z0 + 6.2, z0 + 21.5), typ="Jetson T5000")
    c("heat sink", e(3.6, 104.4), (-43.5, 43.5), (z0 + 21.5, z0 + 41.5), typ="ATS-NVP-3739-C1-R0")


def guide():
    """Sheet that sends the computers' air across the heat sink (Plone, 2026-12-27), whose fins run from left to right, inferred from its
    maker's picture: in by the channel on the left, through the fins, out by the one on the right, and under the carrier back to the fan.
    4 cm2 stay open round the fins; the slot of the neck's cables on the right has to be closed by a brush, which is not drawn."""
    g = lambda n, x, y, z: box("air guide, " + n, "torso", "duct", (x[0], y[0], z[0]), (x[1], y[1], z[1]))
    lo, up, top, low = (1411.7, 1426.5), (1429.3, 1471), 1471, 1359.5
    g("under the carrier, left", (-64, 22), (43.5, 45), lo)
    g("under the carrier, front", (20.5, 22), (-46.1, 43.5), lo)
    g("under the carrier, right", (22, 37), (-47.6, -46.1), lo)
    g("right channel, front", (37, 38.5), (-64, -46.1), (1411.7, top))
    g("right channel, front, by the sink", (37, 38.5), (-46.1, -43.5), up)
    g("right channel, front, beside the pack", (37, 38.5), (-64, -59.2), (low, 1411.7))
    g("left channel, rear", (-65.4, -63.9), (43.5, 62.5), up)
    g("left channel, rear, below", (-65.4, -64), (45, 62.5), lo)
    g("left channel, rear, by the carrier", (-65.4, -64), (46.1, 62.5), (1426.5, 1429.3))
    g("left channel, rear, beside the pack", (-65.4, -63.9), (59.2, 62.5), (low, 1411.7))
    for n, s in (("left", 1), ("right", -1)):
        side = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        for part, z in (((", below the link", (low, 1362.5)), ("", (1375.5, top))) if s > 0 else (("", (low, top)),)):  # the chest string's link passes on the left
            g("fan's chamber, " + n + part, (-69.5, -60), side(62.5, 64), z)
            g("fan's chamber, rear " + n + part, (-71, -69.5), side(40.2, 64), (z[0], min(z[1], 1440.2)))
    g("fan's chamber, rear, above", (-71, -69.5), (-64, 64), (1440.2, top))
    g("lid", (-71, -50), (-64, 64), (top, top + 1.5))
    g("lid, left", (-50, -45.2), (8, 64), (top, top + 1.5))
    g("lid, right", (-50, -45.2), (-64, -13), (top, top + 1.5))
    g("right channel, floor", (-64, 37), (-64, -59.2), (1404, 1405.5))
    for n, lo, hi in (("over the fins, left", (-63.9, 40, 1468.6), (36.9, 43.5, 1471)), ("over the fins, front", (33.5, -43.5, 1468.6), (36.9, 40, 1471)),
                      ("under the module, left", (-63, 40.5, 1429.1), (36.9, 43.4, 1433.1)), ("under the module, front", (33.5, -43.4, 1429.1), (36.9, 40.5, 1433.1))):
        box("air guide, foam strip " + n, "torso", "duct", lo, hi)


def rack():
    """What holds the contactor, its relays, the resistor and the two bridges: a shelf on the keel, and a
    tray on the left of it and an upright with a smaller shelf on the right (Plone, 2026-12-27). A band round trunk roll's module touched the waist's cables. Screws not drawn."""
    p = lambda n, x, y, z: box("rack, " + n, "pelvis", "plate", (x[0], y[0], z[0]), (x[1], y[1], z[1]))
    p("shelf", (51, 86), (-47, 27.3), (1000, 1003))
    p("shelf, rear", (33, 51), (-31, 31), (1000, 1003))      # no wider: the legs' cables pass on both sides
    p("shelf, front", (86, 100), (-24, 18), (1000, 1003))
    p("shelf, spacer on the keel", (36, 85), (-10, 10), (993, 1000))
    p("shelf, foot", (30, 33), (-27, 27), (1000, 1030))
    p("web, left", (48.6, 86), (25, 27.3), (1003, 1040))
    p("tray, relay", (48.6, 95), (27.3, 55), (1015, 1017.5))     # the left leg's cables pass under it
    p("upright, right", (51, 86), (-49.2, -47), (1000, 1052))
    p("upper shelf, right", (51, 91), (-108.5, -47), (1052, 1054.5))      # 5 mm further forward since the bridges' plugs are drawn


def relay(name, link, at, way):
    """Omron's G9EJ-1-E as its maker draws it: 44 along its flange, 27 across, 31 high and 11 more for the four tabs. `way` says along which axes these three lie, a capital the
    other way along it: the three have to be right-handed, or it is drawn as its own mirror image. + is the contact's tab at 5.8, - the one at 21.2."""
    def b(n, lo, hi):
        lo, hi = zip(*((s - v, s - u) if a.isupper() else (u, v) for u, v, a, s in zip(lo, hi, way, (44, 27, 42))))
        q = {a: (at["xyz".index(a)] + lo[i], at["xyz".index(a)] + hi[i]) for i, a in enumerate(way.lower())}
        box(name + n, link, "box", tuple(q[a][0] for a in "xyz"), tuple(q[a][1] for a in "xyz"), typ="G9EJ-1-E")
    b("", (6.5, 0, 0), (37.5, 27, 31))
    b(", flange -", (0, 9.5, 1), (6.5, 17.5, 3))
    b(", flange +", (37.5, 9.5, 1), (44, 17.5, 3))
    for v in (5.8, 21.2):
        b(", tab, contact %d" % v, (9.2, v - 3.15, 31), (10, v + 3.15, 42))
        b(", tab, coil %d" % v, (27.35, v - 0.4, 31), (33.65, v + 0.4, 42))


def contactor():
    """Altran's ALEV100-CN as its maker draws it: a cylinder 39.9 across and 52.5 high on a flange 53.85 wide, two M5 terminals 17.8 apart on top.
    It lies on its side, the terminals to the front, its flange screwed to a plate that stands on the shelf."""
    y, z, S = -3.0, 1023.2, dict(typ="ALEV100-CN")
    cyl("contactor", "pelvis", "box", 0, 42, 94.5, 19.95, (y, z), **S)
    for n, k in (("left", 1), ("right", -1)):
        box("contactor, flange, " + n, "pelvis", "box", (42, min(y + 19.95 * k, y + 26.93 * k), z - 7), (49.6, max(y + 19.95 * k, y + 26.93 * k), z + 7), **S)
    box("contactor, coil's leads", "pelvis", "box", (94.5, y - 4, z + 11), (100, y + 4, z + 19), **S)
    for n, k in (("pack", 1), ("motors", -1)):
        cyl("contactor, screw, " + n, "pelvis", "box", 0, 94.5, 102, 5, (y + 8.9 * k, z), note="M5 with its washers and a lug's ring under it, assumed 7.5 high")
    box("rack, contactor's plate", "pelvis", "plate", (39, y - 25, 1003), (42, y + 25, 1041))


def boxes():
    """The pack in the chest, computers, power parts, fans, the head's contents. The makers' sizes, but where `note` says assumed."""
    block("pack, chest middle", "torso", (-60.5 - END, -59, 1352), (1, 0, 2), 14, -END)
    for s in (1, -1):
        block("pack, chest side %+d" % s, "torso", (-60 - END, 69.5 if s > 0 else -115.5, 1275.5), (1, 0, 2), 5, -END)
    T, H, V, A = "torso", "head", "pelvis", "assumed size"
    box("BMS", T, "box", (88, -90.5, 1283), (126, 90.5, 1385), typ="Orion Jr 2")
    # the chest's front has two forms, left and right, as the concept draws it, and is hollow between them (Plone, 2026-12-25)
    box("OBC and carrier", T, "box", (128.5, 35.5, 1303), (153.5, 90.5, 1371), typ="CM5-DUAL-ETH-MINI", note="68 x 55 mm; its height assumed")
    box("network switch", T, "box", (130, -22.5, 1312), (148, 22.5, 1357), note=A)       # joins the OBC and the Jetson, so that one line goes up to the head (Plone, 2026-12-26)
    for i in range(3):
        box("CAN bridges, chest, %d" % (i + 1), T, "box", (127 + 10.2 * i, -83, 1305), (136.19 + 10.2 * i, -43, 1369), typ="EtherCAT to CAN")
    compute()
    guide()
    rack()
    power_board()
    for s in (1, -1):
        # 15 mm behind the power board, 11 behind the chest's floor: 10 nearer, they shut four fifths of the fan's ring (hardware/electrical 6p)
        box("fan, upper back %+d" % s, T, "fan", (-100, min(s * 2, s * 82), 1276), (-75, max(s * 2, s * 82), 1356), typ="fan 80 x 80 x 25")
        # apart, to leave the hips' cables the room between them
        box("fan, pelvis %+d" % s, V, "fan", (-116.5, min(s * 44, s * 124), 975), (-91.5, max(s * 44, s * 124), 1055), typ="fan 80 x 80 x 25")
    box("fan, computers", T, "fan", (-95, -40, 1360), (-70, 40, 1440), typ="fan 80 x 80 x 25")
    contactor()
    relay("relay, pre-charge", V, (51, 27.5, 1017.5), "XYz")
    # beside the inlet, on its way to the front power board: in the pelvis the waist would have had to carry the charging current twice
    relay("relay, charging", T, (80, 64, 1388), "Xzy")
    box("relay, charging, bracket", T, "plate", (86, 62, 1385), (118, 64, 1415))
    for n, x in (("-", (80, 86)), ("+", (118, 124))):
        box("relay, charging, bracket's ear " + n, T, "plate", (x[0], 62, 1395), (x[1], 64, 1407))
    box("relay, charging, bracket's foot", T, "plate", (88, 64, 1385), (118, 90, 1387))      # on the BMS; how it is held there is assumed
    box("resistor, pre-charge", V, "box", (40, -46.5, 1008), (89.1, -31.7, 1036), typ="HS50 3R3")
    for n, x in (("rear", (28.3, 40)), ("front", (89.1, 100.8))):          # 72.5 over both ends; how high and how wide these are is assumed
        box("resistor, pre-charge, %s end" % n, V, "box", (x[0], -41, 1019), (x[1], -37, 1025), typ="HS50 3R3")
    for i in range(2):
        box("CAN bridges, pelvis, %d" % (i + 1), V, "box", (51, -108.5, 1056.5 + 12.2 * i), (91, -44.5, 1065.69 + 12.2 * i), typ="EtherCAT to CAN")
    box("real-time PC", H, "box", (-45.8, -50.8, 1632), (55.8, 50.8, 1677.15), typ="UPN-ADLNI3-A10-1664")
    # its sockets are on the two long faces: the network's to the front, the antennas' to the back; 5 mm under it for flat cables
    box("router", H, "box", (-13.5, -65.2, 1682.5), (81.5, 65.2, 1725.1), typ="RUTC50")
    box("router, antenna sockets", H, "box", (-21.9, -56, 1688.5), (-13.5, 56, 1720.5), typ="RUTC50")
    box("depth camera", H, "sensor", (60, -62, 1632), (89, 62, 1668), typ="Gemini 335Lg")
    box("reading camera", H, "sensor", (76, -40, 1606), (85.67, 40, 1621), typ="See3CAM_130E", note="its lens not counted")
    cyl("microphones", H, "sensor", 2, 1728.5, 1731.5, 36.25, (30, 0), typ="reSpeaker Flex, circular")
    box("microphones' core board", H, "sensor", (20, -35.25, 1611.5), (74.2, 35.25, 1623.7), typ="reSpeaker Flex, core board")
    cyl("loudspeaker", H, "sensor", 2, 1580, 1603, 20, (80, 0), typ="CE40-4")
    box("IMU", T, "sensor", (32, -15.75, 1477), (60, 15.75, 1490), typ="MTi-630")
    cyl("stop request button", T, "sensor", 0, 52, 85.5, 11, (0, 1425), typ="82-5153.1124")
    box("charging inlet", T, "box", (90, 101.5, 1296), (118.5, 120.3, 1324.5), typ="C003-B1")       # 11 mm behind it for its wires to turn
    # on the chest string's own lead: the ring round it, the block with the electronics inward, the plug up; its width along the lead 24
    S = dict(typ="CS134200", note="LEM DHAB S/134's drawing, taken for the same part")
    tube("current sensor, ring", T, "box", 0, 62, 86, 21.75, 10.77, (-102, 1361), **S)
    box("current sensor, block", T, "box", (62, -83, 1344), (86, -61.75, 1387.75), **S)
    box("current sensor, plug", T, "box", (66, -87.5, 1387.75), (82, -71, 1407.75), **S)
    cyl("current sensor, lug", T, "box", 0, 65, 83, 5, (-110.5, 1387.75), **S)
    # the chest string's fuse, on end before the right-hand box of the pack, bolted by M6 to a plate that insulates (Plone, 2026-12-26)
    S = dict(typ="MF75B-4")
    box("fuse, chest", T, "box", (86.6, -114.4, 1285.2), (104.4, -96.1, 1310.8), **S)
    box("fuse, chest, upper blade", T, "box", (89.1, -98, 1310.8), (101.9, -96, 1325.8), **S)
    box("fuse, chest, lower blade", T, "box", (89.1, -98, 1270.2), (101.9, -96, 1285.2), **S)
    box("fuse, chest, carrier", T, "plate", (86.5, -96, 1268), (104.5, -91, 1328), note=A)
    box("fuse, chest, carrier's foot", T, "plate", (104.5, -96, 1272), (118, -91, 1294), note=A)
    # seven bought monitors of current and voltage, on end beside trunk yaw's module, soldered by copper strips to one connecting board against
    # the chest's right wall, which also carries the cores' currents on to the two power boards (Plone, 2026-12-26)
    S = dict(typ="CAN-L4-BM")
    y0, y1 = -62.5, -60.9
    for n, lo, hi in (("", (-36.5, 1296), (35.5, 1336)), (", rear corner", (-36.5, 1336), (-20, 1344.5)), (", front end", (35.5, 1284), (86.9, 1332)), (", front corner", (35.7, 1332), (48, 1344.5))):
        box("monitor board" + n, T, "box", (lo[0], y0, lo[1]), (hi[0], y1, hi[1]), note=A)
    # the chest string's six cores plug into it, and two M4 joints take the 52 A of the joined ones on to the power boards (Plone, 2026-12-27)
    for n, x in CONNECTORS:
        box("monitor board, connector " + n, T, "box", (x - 6.65, y1, 1284.05), (x + 6.65, y1 + 27.2, 1301.15), typ="LCB30")
    for n, x in (("front", 36), ("rear", -33)):
        box("monitor board, terminal, " + n, T, "box", (x, y1, 1334.5), (x + 10, y1 + 3.5, 1344.5), typ="74650094R")
    for n, lo, hi in (("foot", (-33.5, -57.4, 1334.5), (-23, -55.4, 1344)), ("leg", (-33.5, -55.4, 1334.5), (-31.5, -34, 1344)),
                      ("screw", (-31.5, -55.4, 1336), (-24.5, -52, 1343)), ("bolt", (-31.5, -43.5, 1335.5), (-28, -36.5, 1342.5))):
        box("monitor board, rear bar, " + n, T, "box", lo, hi, note=A)       # bent copper, 10 x 2, to the bolt of the minus strap's terminal
    for i, n in enumerate(["waist minus %d" % k for k in (3, 2, 1)] + ["waist plus %d" % k for k in (3, 2, 1)] + ["behind the contactor"]):
        x = -32.5 + 10 * i
        box("monitor, " + n, T, "box", (x, -59.5, 1296), (x + 3, -37.5, 1326), **S)
        for k, z in (("lower", 1298), ("upper", 1318)):
            box("monitor, %s, strip, %s" % (n, k), T, "box", (x + 3, -60.9, z), (x + 3.8, -52, z + 6), note=A)
        box("monitor, %s, plug" % n, T, "box", (x + 3, -48, 1326), (x + 7, -40, 1334), note=A)
    box("monitors' foot", T, "plate", (-32.4, -60.8, 1292.5), (35.5, -37.5, 1296), note=A)
    box("partition between the two air paths", T, "duct", (-101, -64, 1356.8), (-69.5, 64, 1359.2))
    antennas()
    harness()



# The seat (Plone, 2026-12-26): BISCO HT-800, the thickest sheet its maker lists; the pads' half length along x and their width.
FOAM, PAD_X, PAD_Y = 12.7, 44.0, (46.0, 134.0)
SADDLE = 3.0, 848.7                      # mm: its plate, and how high its underside stands


def seat():
    """Four pads of foam, each with a small gap before what it guards. Two under the hip pitch modules, on the hip roll link, so that
    they do not swing with the thigh: seated, they are the lowest there is. Two behind the hips, on a bar at the end of the pelvis'
    keel: lying or leaning back, they come before the pelvis' fans."""
    (t, z), (y0, y1), x = SADDLE, PAD_Y, 57.0
    top = z + t
    box("seat saddle", "hip_roll", "plate", (-x, y0, z), (x, y1, top))
    for n, s in (("front", 1), ("rear", -1)):
        lo = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        for m, (a, b), zz in (("step", lo(x - t, x), (top, 861)), ("shelf", lo(x, 72), (858, 861)), ("cheek", lo(65, 72), (861, HIP[2] - 35))):
            box("seat saddle, %s %s" % (m, n), "hip_roll", "plate", (a, y0, zz[0]), (b, y1, zz[1]))
    box("seat pad, lower", "hip_roll", "pad", (-PAD_X, y0, z - FOAM), (PAD_X, y1, z), typ="HT-800, 12.7 mm")
    box("seat bar", "pelvis", "plate", (-109.3, -48, 926), (-104.3, 48, 966))
    box("seat bar, stem", "pelvis", "plate", (-104.3, -6, 926), (-85, 6, 966))
    for n, s in (("left", 1), ("right", -1)):
        y = sorted((s * 48, s * 118))
        box("seat bar, " + n, "pelvis", "plate", (-109.3, y[0], 915), (-104.3, y[1], 971))
        box("seat pad, upper " + n, "pelvis", "pad", (-109.3 - FOAM, y[0], 915), (-109.3, y[1], 971), typ="HT-800, 12.7 mm")


def everything():
    if not PARTS:
        trunk()
        leg()
        arm()
        boxes()
        import bars
        bars.place(sys.modules[__name__])
        import junction
        junction.place(sys.modules[__name__])
        seat()
    out = []
    for p in PARTS:
        if p["link"] in SIDE or p["link"] in RODS or p["link"] == "pelvis" and p["name"].startswith("hip ") or p["name"].startswith("shoulder pitch"):
            out += [dict(p, side="l"), dict(p, side="r")]
        else:
            out.append(dict(p, side=""))
    return out


# -- the concept's outline ---------------------------------------------------------------
# Read off the turnaround (hardware/design/concept) at 1.75 m with the foot set flat:
# height above the floor: across, front to back, mm. By eye for the trunk, by threshold elsewhere.
CONCEPT = {
    "leg": {102: (56, 78), 134: (54, 75), 165: (56, 78), 196: (64, 80), 227: (70, 86), 259: (78, 94), 290: (87, 103), 321: (96, 108), 353: (102, 112), 384: (102, 114),
            415: (98, 111), 446: (94, 108), 478: (91, 108), 509: (93, 112), 540: (99, 112), 572: (103, 115), 603: (108, 120), 634: (115, 129), 665: (124, 141), 697: (133, 152), 728: (144, 162), 759: (153, 169)},
    "trunk": {938: (349, 205), 995: (311, 203), 1033: (284, 192), 1072: (251, 176), 1110: (223, 160), 1157: (179, 145), 1225: (211, 190), 1275: (230, 205), 1340: (269, 239), 1397: (265, 194), 1436: (274, 144)},
    "neck": {1483: (106, 97), 1508: (78, 91), 1533: (77, 90)},
    "head": {1583: (120, 169), 1596: (152, 167), 1621: (163, 170), 1646: (153, 191), 1683: (155, 183)},
}
ARM_DRAWN = {SHOULDER[2] - 120: (66, 83), ELBOW_Z: (75, 65), WRIST_PITCH_Z + 65: (62, 62), WRIST_PITCH_Z: (50, 52)}      # upper arm, elbow, forearm, wrist; by eye
SHOULDERS_DRAWN = 367
COVER = 5.0               # mm a side, the shell of 1.8 and the foam of 3.18 over it


def between(d, z):
    k = sorted(d)
    z = min(max(z, k[0]), k[-1])
    i = max(j for j in range(len(k) - 1) if k[j] <= z)
    t = (z - k[i]) / (k[i + 1] - k[i])
    return tuple(a + (b - a) * t for a, b in zip(d[k[i]], d[k[i + 1]]))


def outline(b):
    """Region, height, the frame with its cover across and front to back, the drawing's, and the part furthest out each way."""
    np = _np()
    w = b.at({})
    region = lambda l: "leg" if l in ("thigh", "shank", "knee", "ankle", "ankle_crank", "ankle_rod", "hip_pitch") else "head" if l == "head" else "neck" if l == "neck" else "arm" if l in ARM_LINKS else "trunk"
    pts = {}
    for i, p in enumerate(b.parts):
        if p["side"] == "r" and region(p["link"]) in ("leg", "arm"):
            continue
        c, a = w[i]
        q = b.data[i][3] @ a.T + c
        g = "neck" if p["name"].startswith("neck") and p["link"] != "head" and "pitch" not in p["name"] and "cradle" not in p["name"] else region(p["link"])
        for g in ("neck", "head") if p["name"].startswith("loop, neck") else (g,):        # the neck's cables pass both
            pts.setdefault(g, []).append((q, np.full(len(q), i)))
    out = []
    q, n = (np.concatenate(v) for v in zip(*pts["arm"]))
    for z, c in ARM_DRAWN.items():
        k = np.abs(q[:, 2] - z) <= 12
        e = [(q[k][:, a].max() - q[k][:, a].min() + 2 * COVER) for a in (1, 0)]
        f = [b.parts[int(n[k][int(fn(q[k][:, a]))])]["name"] for a in (1, 0) for fn in (np.argmin, np.argmax)]
        out.append(("arm", z, e, c, f, (q[k][:, 0].min(), q[k][:, 0].max(), q[k][:, 1].min(), q[k][:, 1].max())))
    k = q[:, 2] > SHOULDER[2] - 40
    wide = 2 * q[k][:, 1].max() + 2 * COVER
    shoulders = "  shoulders %.0f across, drawn %d: x%.2f" % (wide, SHOULDERS_DRAWN, wide / SHOULDERS_DRAWN)
    for g, t in CONCEPT.items():
        q, n = (np.concatenate(v) for v in zip(*pts[g]))
        for z in range(int(min(t)), int(max(t)) + 1, 20):
            k = np.abs(q[:, 2] - z) <= 10
            if not k.any():
                continue
            e = [(q[k][:, a].max() - q[k][:, a].min() + 2 * COVER) for a in (1, 0)]
            f = [b.parts[int(n[k][int(fn(q[k][:, a]))])]["name"] for a in (1, 0) for fn in (np.argmin, np.argmax)]
            out.append((g, z, e, between(t, z), f, (q[k][:, 0].min(), q[k][:, 0].max(), q[k][:, 1].min(), q[k][:, 1].max())))
    return shoulders, out


# where the cover is the duct: heights, and the most air asked there, m3/s (hardware/electrical 6p)
AIR = {"trunk": (940, 1341, 1.44 / 60.0), "leg": (180, 413, 0.24 / 60.0)}


def air(b, where="trunk", step=3.0):
    """The cover is the duct, the trunk's of the main path and the calf's of its own fan: at each height, cm2 left open between the parts inside
    an oval as wide and as deep as the drawing or the frame, whichever is more, and the air's mean speed, m/s."""
    np = _np()
    w = b.at(REST)
    ext = {z: x for g, z, _, _, _, x in outline(b)[1] if g == where}
    lo, hi, flow = AIR[where]
    out = []
    for z in sorted({*range(lo, hi, 4), *([1319] if where == "trunk" else [])}):       # close enough together not to step over a plate, but the front power board
        x0, x1, y0, y1 = ext[min(ext, key=lambda k: abs(k - z))]
        across, deep = between(CONCEPT[where], z)
        cy = 0.0 if where == "trunk" else (y0 + y1) / 2
        ry, rx = max(across / 2 - COVER, y1 - cy, cy - y0), max(deep / 2 - COVER, (x1 - x0) / 2)
        cx = (x0 + x1) / 2
        gx, gy = np.meshgrid(np.arange(cx - rx, cx + rx, step), np.arange(cy - ry, cy + ry, step))
        p = np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, float(z))], 1)
        p = p[(np.abs((p[:, 0] - cx) / rx) ** 2.6 + np.abs((p[:, 1] - cy) / ry) ** 2.6) <= 1]
        free = np.ones(len(p), bool)
        for i, q in enumerate(b.parts):
            if q["link"] not in ARM_LINKS:
                c, r = w[i]
                free &= distance(b.data[i][2], (p - c) @ r) > 0
        a = free.sum() * step * step / 100.0
        out.append((z, a, flow / (a / 1e4)))
    return out


# -- how the links move ------------------------------------------------------------

def _np():
    import numpy as np
    return np


def turn(axis, deg):
    np = _np()
    a = math.radians(deg)
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def pose(q):
    """Link -> 4x4, for the left side's links and the trunk's, q in deg by joint."""
    np = _np()
    out = {"pelvis": np.eye(4)}

    def get(n):
        if n in out:
            return out[n]
        if n in RODS:
            par, j, o, ax, p = RODS[n]
            m = np.eye(4)
            m[:3, 3] = turn(ax, q.get(j, 0)) @ np.array(p, float) - p
        else:
            par, j, o, ax = (TREE.get(n) or SIDE.get(n))
            r = turn(ax, q.get(j, 0))
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = r, np.array(o, float) - r @ np.array(o, float)
        out[n] = get(par) @ m
        return out[n]
    for n in (*TREE, *SIDE, *RODS):
        get(n)
    return out


def frame_of(p):
    """A part's own axes: origin, 3x3 whose columns are they, and in them its half sizes or radii."""
    np = _np()
    k, d = p["kind"], p["d"]
    if k == BOX:
        lo, hi, t, about = d
        c = (np.array(lo) + hi) / 2
        r = np.eye(3)
        if t:
            r = turn(X, math.degrees(t))
            c = np.array(about) + r @ (c - about)
        return c, r, ("box", (np.array(hi) - lo) / 2)
    if k in (CYL, TUBE):
        ax, lo, hi, r = d[:4]
        c = list(d[-1])
        c.insert(ax, (lo + hi) / 2)
        m = np.eye(3)[:, [(ax + 1) % 3, (ax + 2) % 3, ax]]
        return np.array(c, float), m, ("cyl", r, (hi - lo) / 2, d[4] if k == TUBE else 0.0)
    a, b = np.array(d[0], float), np.array(d[1], float)
    v, l = b - a, np.linalg.norm(b - a)
    z = v / l
    if k == "rod":
        x = np.cross(z, [0, 1.0, 0] if abs(z[1]) < 0.9 else [1.0, 0, 0])
        x /= np.linalg.norm(x)
        return (a + b) / 2, np.stack([x, np.cross(z, x), z], 1), ("cyl", d[2], l / 2 - d[3], 0.0)
    w, t = d[2], d[3]
    if p.get("across"):                 # a crank arm, thin along y, rounded ends read as square ones
        y = np.array([0, 1.0, 0])
        x = np.cross(y, z)
        return (a + b) / 2, np.stack([x, y, z], 1), ("box", np.array([w / 2, t / 2, l / 2 + w / 2 * 0.8]))
    if p.get("thin"):                   # a row of cables, flat
        x = np.cross(p["thin"], z)
        x /= np.linalg.norm(x)
        return (a + b) / 2, np.stack([x, np.cross(z, x), z], 1), ("box", np.array([w / 2, t / 2, l / 2]))
    if p.get("upright"):                # a strip lying along a wall, its width up
        x = np.array([0, 0, 1.0])
        return (a + b) / 2, np.stack([x, np.cross(z, x), z], 1), ("box", np.array([w / 2, t / 2, l / 2]))
    x = np.array([1.0, 0, 0]) - z[0] * z
    x /= np.linalg.norm(x)
    return (a + b) / 2, np.stack([x, np.cross(z, x), z], 1), ("box", np.array([w / 2, t / 2, l / 2]))


def distance(s, p):
    """From the points p, in the part's own axes, to it; negative inside."""
    np = _np()
    if s[0] == "box":
        q = np.abs(p) - s[1]
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
    _, r, h, ri = s
    rad = np.hypot(p[:, 0], p[:, 1])
    q = np.maximum(rad - r, ri - rad) if ri else rad - r
    z = np.abs(p[:, 2]) - h
    return np.hypot(np.maximum(q, 0), np.maximum(z, 0)) + np.minimum(np.maximum(q, z), 0)


def surface(s, st=5.0):
    np = _np()
    if s[0] == "box":
        g = [np.linspace(-v, v, max(2, int(2 * v / st) + 2)) for v in s[1]]
        p = np.array(np.meshgrid(*g)).reshape(3, -1).T
        return p[(np.abs(np.abs(p) - s[1]) < 1e-9).any(1)]
    _, r, h, ri = s
    n = max(16, int(2 * math.pi * r / st))
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    zs = np.linspace(-h, h, max(2, int(2 * h / st) + 2))
    rows = [(z, r) for z in zs] + [(z, q) for z in (-h, h) for q in np.arange(ri, r, st)] + ([(z, ri) for z in zs] if ri else [])
    return np.concatenate([np.stack([q * np.cos(a), q * np.sin(a), np.full(n, z)], 1) for z, q in rows])


def mirrored(parts):
    """The parts of the trunk's middle from the other side: with them the left limbs' travel is the right ones'."""
    f = lambda v: (v[0], -v[1], v[2])
    out = []
    for p in parts:
        if not p["side"]:
            k, d = p["kind"], p["d"]
            if k == BOX:
                (x0, y0, z0), (x1, y1, z1), t, about = d
                d = ((x0, -y1, z0), (x1, -y0, z1), -t, about and f(about))
            elif k in (CYL, TUBE):
                ax, lo, hi = d[:3]
                (u, v) = d[-1]
                d = (ax, *((-hi, -lo) if ax == 1 else (lo, hi)), *d[3:-1], (-u, v) if ax == 0 else (u, -v) if ax == 2 else (u, v))
            else:
                d = (f(d[0]), f(d[1]), *d[2:])
            p = dict(p, d=d, **({"thin": f(p["thin"])} if p.get("thin") else {}))
        out.append(p)
    return out


class Body:
    """Every part once per side, ready to be posed."""

    def __init__(self, parts=None):
        np = _np()
        self.parts = parts or everything()
        self.data = []
        for p in self.parts:
            c, r, s = frame_of(p)
            v = s[1] if s[0] == "box" else np.array([s[1], s[1], s[2]])
            self.data.append((c, r, s, surface(s), float(np.linalg.norm(v))))

    def at(self, ql, qr=None):
        """World origin and axes of every part; the right side is the mirror of its own pose."""
        np = _np()
        m = np.diag([1.0, -1, 1])
        pl = pose(ql)
        tr = pl["torso"]
        pr = pose({**(ql if qr is None else qr), **{k: 0 for k in ("trunk_roll", "trunk_pitch", "trunk_yaw")}})
        out = []
        for p, (c, r, *_ ) in zip(self.parts, self.data):
            if p["side"] != "r":
                t = pl[p["link"]]
                out.append((t[:3, :3] @ c + t[:3, 3], t[:3, :3] @ r))
            else:
                t = pr[p["link"]]
                o, a = m @ (t[:3, :3] @ c + t[:3, 3]), m @ t[:3, :3] @ r
                if p["link"] == "torso" or p["link"] in ARM_LINKS:
                    o, a = tr[:3, :3] @ o + tr[:3, 3], tr[:3, :3] @ a
                out.append((o, a))
        return out

    def gap(self, i, j, w, stop=1e9):
        """The least distance between two posed parts, by points of each surface on the other."""
        (ci, ri), (cj, rj) = w[i], w[j]
        np = _np()
        if np.linalg.norm(ci - cj) > self.data[i][4] + self.data[j][4] + stop:
            return 1e9
        a = distance(self.data[j][2], (self.data[i][3] @ ri.T + ci - cj) @ rj).min()
        b = distance(self.data[i][2], (self.data[j][3] @ rj.T + cj - ci) @ ri).min()
        return float(min(a, b))


ARM_LINKS = ("shoulder", "arm_roll", "upper_arm", "forearm", "wrist_yaw", "wrist_pitch", "hand")
FIT = ("shaft", "journal", "coupling", "pin", "hub", "disc")       # parts that sit in a bearing, an eye or a bolted joint and are meant to touch


JUNCTION = "connecting board, pelvis", "plug, hip roll", "plug, trunk roll", "harness, junction"


def touching(a, b):
    """Pairs that are one joint: a shaft in its bearing, a pin in its eye, parts of one bracket."""
    na, nb = a["name"], b["name"]
    if a["side"] and b["side"] and a["side"] != b["side"]:
        return False
    if {a["cat"], b["cat"]} == {"lock", "module"} and (na + " lock" == nb.split(",")[0] or nb + " lock" == na or na.split(",")[0] + " lock" == nb or nb.split(",")[0] + " lock" == na):
        return True
    if a["cat"] == b["cat"] == "harness" and a["link"] == b["link"]:       # one row, in pieces
        return True
    if a["cat"] == b["cat"] == "tray" and a["link"] == b["link"] or any(p.startswith("harness, waist") and q.startswith(("cable tray", "cable clamp")) for p, q in ((na, nb), (nb, na))):       # trays and clamps are in pieces too; what they are to the cables they hold, waist.py checks
        return True
    if any(na.startswith(k) and nb.startswith(k) for k in ("fuse, chest", "fuse, thigh", "monitor", "power board")):       # a fuse bolted to its carrier, the monitors on their board, what the power board carries
        return True
    x, y = (na, nb) if na.startswith("harness, chest string's") else (nb, na)
    if x.startswith("harness, chest string's"):       # it ends at the fuse, the pack and the board, and passes the side plate through its hole
        if y.startswith("fuse, chest") or y == "chest side plate -1" or y.startswith("power board, front, plus lead") or ("strap" in x or "link" in x) and y.startswith(("pack, chest", "power board, rear")):
            return True
    if a["cat"] == b["cat"] == "antenna" or na.startswith("current sensor") and nb.startswith("current sensor") or {na, nb} == {"hip yaw lock", "hip bridge"}:       # the bridge is bored through for the module, and so for its lock
        return True
    if na.startswith(JUNCTION) and nb.startswith(JUNCTION):                # plugged and screwed together; junction.py checks the cores against each other and the rest
        return True
    if na.startswith(("harness, junction, feed", "bars, lug, feed")) and nb.startswith(("harness, junction, feed", "bars, lug, feed")):
        return True
    if na.startswith("bars, ") and nb.startswith("bars, "):       # bolted together; bars.py checks what has to stand apart
        return True
    if "contactor" in (na, nb)[na.startswith("bars, lug")] and "contactor" in (na, nb)[nb.startswith("bars, lug")]:       # on the contactor's own screws
        return True
    if na.startswith("seat") and nb.startswith("seat") and a["link"] == b["link"]:       # a pad glued to its plate
        return True
    if a["link"] == b["link"]:
        return a["cat"] == b["cat"] == "module" and na.split(",")[0] == nb.split(",")[0] or {a["cat"], b["cat"]} <= {"plate", "crank", "bearing", "module"} and ("plate" in (a["cat"], b["cat"]) or "crank" in (a["cat"], b["cat"])) or a["cat"] == b["cat"] == "rod"
    pair = lambda x, y: (x in na and y in nb) or (x in nb and y in na)
    return pair("pin", "eye") or pair("shaft", "bearing") or pair("shaft", "bracket") or pair("journal", "bearing")


def clashes(body, w, tol=0.5, moved=None):
    out = []
    n = len(body.parts)
    np = _np()
    c, r = np.array([o for o, _ in w]), np.array([d[4] for d in body.data])
    for i in range(n):
        for j in i + 1 + np.flatnonzero(np.linalg.norm(c[i + 1:] - c[i], axis=1) <= r[i + 1:] + r[i] + 1.0):       # the others stand too far apart to meet
            a, b = body.parts[i], body.parts[j]
            if moved is not None and moved[i] == moved[j]:
                continue
            if a["side"] == b["side"] == "r" and moved is not None:
                continue
            if "loop" in (a["cat"], b["cat"]) or touching(a, b):        # wires.py checks the loops, bent as they are
                continue
            g = body.gap(i, j, w, 1.0)
            if g < -tol:
                out.append((round(g, 1), a["side"] + " " + a["name"], b["side"] + " " + b["name"]))
    return sorted(out)


REST = {"shoulder_roll": 7.0}         # the arms hang a little out, as the concept draws them


# Where the other joints stand while one turns, so that a limb is not stopped by the body beside it.
CLEAR = {"hip_roll": {"hip_roll": 30.0, "shoulder_roll": 60.0}, "hip_yaw": {"hip_roll": 20.0, "shoulder_roll": 45.0}, "hip_pitch": {"shoulder_roll": 45.0},
         "wrist_roll": {"shoulder_roll": 45.0}, "wrist_yaw": {"shoulder_roll": 45.0}, "wrist_pitch": {"shoulder_roll": 45.0},
         "shoulder_yaw": {"shoulder_roll": 45.0}, "shoulder_roll": {"shoulder_pitch": -60.0}, "trunk_roll": {"shoulder_roll": 45.0}, "trunk_yaw": {"shoulder_roll": 45.0}, "trunk_pitch": {"shoulder_roll": 45.0}}


def travel(body, joint, base=None, step=5):
    """How far one joint turns from rest before two parts touch, both ways, and which."""
    base = dict(REST, **(CLEAR.get(joint, {}) if base is None else base))
    lo, hi = LIMITS[joint]
    par = {**TREE, **SIDE, **{k: v[:4] for k, v in RODS.items()}}

    def moves(link):
        while link and link != "pelvis":
            if par[link][1] == joint:
                return True
            link = par[link][0]
        return False
    trunk_joint = joint in {v[1] for v in TREE.values() if v}
    mv = []
    for p in body.parts:
        m = moves(p["link"])
        if p["side"] == "r" and not trunk_joint:
            m = False
        mv.append(p["link"] if m and False else m)
    # parts of the same moving set never change place, but links driven by one joint through two bodies do
    key = []
    for p, m in zip(body.parts, mv):
        if not m:
            key.append("still")
        elif p["link"] in RODS or p["link"].endswith("crank"):
            key.append(p["link"])
        else:
            key.append("moves")
    out = []
    for end, way in ((lo, -1), (hi, 1)):
        res = (end, "")
        q0 = base.get(joint, 0)
        a = q0
        while (a - end) * way < 0:
            a = max(min(a + way * step, max(lo, hi)), min(lo, hi))
            q = dict(base, **{joint: a})
            c = clashes(body, body.at(q, base if not trunk_joint else q), moved=key)
            if c:
                res = (a - way * step, "%s / %s (%.1f)" % (c[0][1], c[0][2], c[0][0]))
                break
        out.append(res)
    return out


def loads():
    """What the parts this frame adds carry: key, name, kN or Nm asked, rated, the least ratio wanted."""
    import gems_budget as gb
    asz = gb.sizing("v0")
    kg = asz.REF_MASS
    need = {r[0]: r[2] for r in asz.torque_table(kg)}
    ground = kg * br.G * br.GRF_BW / 1000.0
    c, m = math.cos(math.radians(40.0)), math.cos(0.0)
    rod = need["ankle_pitch"] / ANKLE_R / c
    mid = need["ankle_pitch"] / ANKLE_R / m
    arm_f = (ANKLE_PLANES[0] - 38.5)                       # mm from the calf module's output to the rod
    b = lambda n: (br.BEARINGS.get(n) or br.RINGS.get(n))[3]
    dp = lambda n: br.RINGS[n][4]
    one = lambda f, nm, a, l: f * a / l + nm / l            # two bearings l mm apart, the force a from the far one
    # seated, the thighs level and the feet on the floor: the body's middle 142 mm before the hips, the feet 424
    sat = kg * br.G * (1 - 142.0 / (HIP[2] - KNEE_Z)) / 2
    long, wide = 130.0, PAD_Y[1] - PAD_Y[0]
    # the right chest side plate, 120 x 5 mm, held below the hole; the shoulder pitch module 65 mm above the lead's hole pushes it with all
    # ENCOS prints for like modules, 6.76 kN and 300 Nm at once, the moment shared by the two plates 133 mm apart; at a round hole's rim three times the pull and four times the shear
    up = SHOULDER[2] - LEAD_HOLE[1]
    pull = 6760.0 * up / (5 * 120.0 ** 2 / 6) * LEAD_HOLE[0] / 60.0 + 300e3 / 133.0 / (5 * 120.0)
    rim = 3 * pull + 4 * 1.5 * 6760.0 / (5 * 120.0)
    return [
        ("seat_foam", "seated: the lower pad's foam, kPa, against its 67 at 25%", sat / (2 * PAD_X * wide) * 1000, 67.0, 1.5),
        ("seat_saddle", "seated: the saddle in bending, 6061-T6, MPa", sat * long / 8 / (wide * SADDLE[0] ** 2 / 6), 276.0, 3.0),
        ("seat_bar", "leaning back with 200 N on one upper pad: its bar in bending, MPa", 200 * 83.0 / (40 * 5.0 ** 2 / 6), 276.0, 2.0),
        ("chest_hole", "chest side plate at the lead's hole, the shoulder at its most, MPa", rim, 276.0, 2.0),
        ("ankle_rod", "ankle rod end SA 10 C, at the ends of the travel, kN", rod, ROD_KN, 1.0),
        ("ankle_pitch", "ankle pitch's bearing 6005: ground, rod, ankle roll, kN", (ground + mid) / 2 + need["ankle_roll"] / 46.0, b("6005"), 1.5),
        ("calf", "calf module's own bearing, force and bending as shares", mid / 6.76 + mid * arm_f / 300.0, 1.0, 1.0),
        ("calf_end", "the same at the ends of the travel", rod / 6.76 + rod * arm_f / 300.0, 1.0, 1.0),
        ("ankle_roll", "ankle roll's ring RB6013: ground, ankle pitch, kN", ground + 2 * need["ankle_pitch"] / dp("RB6013"), b("RB6013"), 2.0),
        ("trunk_roll", "waist roll's bearing 61905: trunk pitch, 45 kg above, kN", one(45 * br.G / 1000, need["trunk_pitch"], 40, 64), b("61905"), 1.5),
        ("trunk_yaw", "waist yaw's ring RB7013: trunk pitch and roll, kN", 2 * math.hypot(need["trunk_pitch"], need["trunk_roll"]) / dp("RB7013") + 0.45, b("RB7013"), 2.0),
        ("shoulder_roll", "shoulder roll's bearing 61905: shoulder pitch, kN", need["shoulder_pitch"] / 64, b("61905"), 1.5),
        ("shoulder_yaw", "shoulder yaw module's own, 1.89 kN: shoulder roll over 40 mm", need["shoulder_roll"] / 40, 1.89, 1.0),
        ("elbow", "elbow module's own bearing, bending, Nm", need["elbow"], 28.0, 1.0),
    ]


# Postures the simulated body takes, deg: what one joint at a time does not show.
POSTURES = {
    "deep squat": dict(hip_pitch=-115, knee=140, ankle_pitch=-25, trunk_pitch=30, shoulder_pitch=-60, shoulder_roll=15),
    "sitting": dict(hip_pitch=-90, knee=90, shoulder_pitch=-20, shoulder_roll=20, elbow=-60),
    "a crate before the chest": dict(shoulder_pitch=-35, shoulder_roll=5, shoulder_yaw=-15, elbow=-70, trunk_pitch=-5),
    "hands together before the chest": dict(shoulder_pitch=-45, shoulder_roll=0, shoulder_yaw=-10, elbow=-80),
    "reaching up": dict(shoulder_pitch=-170, shoulder_roll=10),
    "leaning and turning": dict(trunk_roll=20, trunk_pitch=20, trunk_yaw=45, shoulder_roll=30),
    "legs apart": dict(hip_roll=30, hip_pitch=-60, knee=60, shoulder_roll=40),
}


def _one(joint, right=False):
    return travel(Body(mirrored(everything())) if right else Body(), joint)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--joints", nargs="*", help="only these")
    ap.add_argument("--loads", action="store_true", help="what the added bearings and the rod carry")
    ap.add_argument("--air", action="store_true", help="the room between the trunk's and the calf's parts for the cooling air")
    ap.add_argument("--outline", action="store_true", help="the frame against the concept's outline")
    a = ap.parse_args()
    b = Body()
    if a.air:
        for g in AIR:
            rows = air(b, g)
            print({"trunk": "the trunk", "leg": "a calf"}[g])
            for k in range(0, len(rows), 10):
                print("  %4d to %4d mm: at least %4.0f cm2 open, at %d; %.1f m/s" % (rows[k][0], rows[min(k + 9, len(rows) - 1)][0], *(lambda r: (r[1], r[0], r[2]))(min(rows[k:k + 10], key=lambda r: r[1]))))
        return
    if a.outline:
        print("the frame with %.0f mm of cover a side, over the drawing's: across, front to back" % COVER)
        wide, found = outline(b)
        print(wide)
        for g, z_, e, c, f, x in found:
            print("  %-6s %5d  %3.0f x %3.0f  drawn %3.0f x %3.0f  x%.2f x%.2f  %s / %s | %s / %s  x %.0f..%.0f y %.0f..%.0f" % (g, z_, *e, *c, e[0] / c[0], e[1] / c[1], *f, *x))
        return
    w = b.at(REST)
    z = clashes(b, w)
    print("%d parts; overlaps at rest: %d" % (len(b.parts), len(z)))
    for c in z:
        print("  %6.1f  %-36s %s" % c)
    for n, q in POSTURES.items():
        z = clashes(b, b.at(q))
        print("  %-32s %s" % (n, "clear" if not z else "%d overlaps, worst %.1f: %s / %s" % (len(z), *z[0])))
    if a.loads:
        for _, n, x, y, k in loads():
            print("  %-62s %6.2f of %6.2f  %.2f times, %.1f wanted%s" % (n, x, y, y / x, k, "" if y / x >= k else "   SHORT"))
        return
    js = a.joints if a.joints is not None else list(LIMITS)
    import concurrent.futures as cf
    limb = {v[1] for v in SIDE.values()}                # turned on both sides, for the trunk's parts are not the same on each
    todo = [(j, r) for j in js for r in ((False, True) if j in limb else (False,))]
    with cf.ProcessPoolExecutor(min(12, len(todo) or 1)) as pool:
        found = list(pool.map(_one, *zip(*todo))) if todo else []
    for (j, right), ((lo, wl), (hi, wh)) in zip(todo, found):
        print("  %-22s asked %4d..%4d  clear %4d..%4d  %s" % (j + (", right" if right else ""), *LIMITS[j], lo, hi, "; ".join(x for x in (wl, wh) if x)))


if __name__ == "__main__":
    main()
