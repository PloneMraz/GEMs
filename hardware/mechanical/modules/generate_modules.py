#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The joint modules in CAD, and where GEMs-v1's sit: plan M-1 and M-2.

    python3 hardware/mechanical/modules/generate_modules.py            # GEMs-v0's modules: build, audit, write gems-modules.step
    python3 hardware/mechanical/modules/generate_modules.py --check    # build and audit, write nothing
    python3 hardware/mechanical/modules/generate_modules.py --mesh DIR # also write one STL per module part
    python3 hardware/mechanical/modules/generate_modules.py --version v1   # GEMs-v1's modules, layout and pack, written to versions/v1/cad/

MODULES are the modules that spec 02.6 declares, GEMs-v0's and those that
GEMs-v1 raises, drawn from their makers' installation drawings. A figure marked M is read off the drawing, where it is
printed; one marked S is scaled from the drawing, where it is not, and is
illustration. SEmotor's sheet prints the envelope only.

Where GEMs-v0's stand is in ../frame since 2026-12-25 (plan D-23), with every
other part; the layout here is GEMs-v1's.

LAYOUT is a first layout, not a design: each module lies on its joint's own
axis line and slides along it until it clears its neighbours, with 3 mm between
them; hip roll and ankle pitch stand off their axis and drive it by a 1:1
linkage, and carry the leg on bearings of their own, which bearings.py places and
checks. Linkages, bearings and what holds them are drawn as illustration; there
is no other structure. What it is for is the clash report: which modules fit the
segment envelopes, how far each joint turns alone before two modules touch, and
whether the leg's modules keep off the sole and the thigh.

The geometry is built by FreeCAD (1.1); run under python3, the script runs
itself again under FreeCAD's console executable, as ../skeleton does.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in ("hardware/sim-model", "hardware/electrical", "hardware/mechanical/skeleton", "scripts"):
    sys.path.insert(0, str(REPO / p))
sys.path.insert(0, str(HERE))

import bearings as br  # noqa: E402
import gems_budget as gb  # noqa: E402
import generate_skeleton as gs  # noqa: E402
import generate_urdf  # noqa: E402

# The version drawn. It passes through the environment, as the mode does.
ENV_VERSION = "GEMS_MODULES_VERSION"
VERSION = os.environ.get(ENV_VERSION, "v0")
asz, AT, gu = gb.sizing(VERSION), gb.point(VERSION), generate_urdf.load(VERSION)
DATA = HERE if VERSION == "v0" else REPO / "versions" / VERSION / "cad"      # what is generated, and pack.csv

GAP = 3.0                 # mm between neighbouring modules, a choice
ENV_MODE, ENV_OUT, ENV_MESH = "GEMS_MODULES_MODE", "GEMS_MODULES_OUT", "GEMS_MODULES_MESH"
STEP_MODULES, STEP_LAYOUT, CSV_LAYOUT = "gems-modules.step", "gems-module-layout.step", "layout.csv"
STEP_PACK, CSV_PACK = "gems-pack.step", "pack.csv"
WALL = 3.0                # mm of pack wall, illustration

# Each module along its axis, z = 0 at the rear face, output at the top.
# cap, body, boss, output: (diameter, z from, z to); flats: width across the
# cap's flats; fins: (z from, z to, count, depth); holes: (face, count,
# pitch circle, diameter, depth, first angle deg); bore: through hole.
# Every diameter and length is printed on the drawing (M) but those listed in
# "scaled" (S).
MODULES = {
    "EC-A10020-P2-24": dict(
        maker="ENCOS", source="manual V3.13 §7.1", od=124.0, length=85.0,
        cap=(100.0, 0.0, 15.5), flats=94.0, body=(124.0, 15.5, 81.5), boss=(100.0, 81.5, 83.5), output=(62.0, 83.5, 85.0),
        fins=(27.0, 71.0, 15, 1.2), bore=8.0,
        holes=[("front", 10, 116.5, 4.0, 12.0, 0.0), ("out", 6, 50.0, 5.0, 12.0, 0.0), ("out", 3, 35.0, 6.0, 5.0, 30.0), ("rear", 8, 116.5, 4.0, 10.0, 22.5)],
        scaled="fins; angles of the bolt circles"),
    "EC-A13715-P1-12.67": dict(
        maker="ENCOS", source="manual V3.13 §9.1", od=170.0, length=73.0,
        cap=(100.0, 0.0, 11.5), flats=90.0, rear=(130.0, 11.5, 14.5), body=(170.0, 14.5, 59.5), boss=(124.0, 59.5, 68.0),
        ring=(95.0, 68.0, 69.3), output=(70.0, 69.3, 73.0), fins=(32.0, 56.0, 9, 1.5), bore=0.0,
        holes=[("front", 12, 155.0, 4.0, 21.0, 15.0), ("out", 3, 57.4, 6.0, 3.7, 30.0), ("out", 3, 40.0, 5.0, 3.7, 90.0), ("rear", 20, 155.0, 4.0, 15.0, 0.0)],
        scaled="fins; angles of the bolt circles; hole depths in the output disc, cut short"),
    "EC-A8116-P1-18": dict(
        maker="ENCOS", source="manual V3.13 §7.1", od=105.0, length=57.0,
        cap=(85.0, 0.0, 2.0), flats=None, body=(105.0, 2.0, 53.5), boss=(85.0, 53.5, 55.5), output=(60.0, 55.5, 57.0),
        fins=(24.0, 36.0, 5, 1.5), bore=0.0,
        holes=[("front", 8, 97.0, 4.0, 5.5, 22.5), ("out", 6, 50.0, 4.0, 8.5, 15.0), ("rear", 8, 97.0, 4.0, 17.5, 22.5)],
        scaled="fins; angles of the bolt circles"),
    "EC-A10020-P1-12": dict(
        maker="ENCOS", source="manual V3.13 §8.1", od=124.0, length=60.0,
        cap=(80.0, 0.0, 9.5), flats=72.0, body=(124.0, 9.5, 53.0), boss=(86.0, 53.0, 59.0), output=(47.0, 59.0, 60.0),
        fins=(23.0, 49.0, 9, 1.3), bore=0.0,
        holes=[("front", 12, 116.0, 4.0, 10.0, 15.0), ("out", 3, 38.0, 4.0, 10.0, 10.0), ("rear", 12, 116.0, 4.0, 10.0, 7.09)],
        scaled="fins; angles of the bolt circles; the output's 38 mm pitch circle"),
    "EC-A4315-P2-36": dict(
        maker="ENCOS", source="manual V3.13 §3.1", od=56.0, length=69.5,
        cap=None, flats=None, body=(56.0, 0.0, 64.5), waist=(54.5, 20.0, 47.0), boss=None, output=(35.0, 64.5, 69.5),
        fins=None, bore=0.0,
        holes=[("front", 6, 49.0, 3.0, 10.0, 60.0), ("out", 6, 26.0, 3.0, 10.0, 0.0), ("out", 3, 26.0, 4.0, 3.0, 30.0)],
        scaled="the waist's ends; angles of the bolt circles"),
    "EC-A4310-P2-36": dict(
        maker="ENCOS", source="manual V3.13 §2.1", od=56.0, length=60.5,
        cap=None, flats=None, body=(56.0, 0.0, 55.5), waist=(54.5, 19.5, 38.0), boss=None, output=(35.0, 55.5, 60.5),
        fins=None, bore=0.0,
        holes=[("front", 6, 49.0, 3.0, 10.0, 60.0), ("out", 6, 26.0, 3.0, 10.0, 0.0), ("out", 3, 26.0, 4.0, 3.0, 30.0)],
        scaled="the waist; angles of the bolt circles"),
    "DM-J4340-2EC": dict(
        maker="DAMIAO", source="selection manual, 2025-06-30, p. 11", od=57.0, length=53.3,
        cap=None, flats=None, body=(57.0, 0.0, 52.25), boss=None, output=(35.0, 52.25, 53.3),
        fins=None, bore=0.0,
        holes=[("front", 6, 50.0, 3.0, 5.0, 0.0), ("out", 6, 27.0, 3.0, 6.0, 0.0), ("out", 3, 24.0, 4.0, 3.0, 30.0), ("rear", 4, 38.0, 3.0, 4.0, 45.0)],
        scaled="angles of the bolt circles; the depth of the output's pin holes, which is not printed; left out: two 3 mm pin holes in the front face, the plug at the side of the rear end"),
    "EC-A6416-P2-25": dict(
        maker="ENCOS", source="manual V3.13 §5.1", od=88.0, length=67.5,
        cap=(70.8, 0.0, 11.5), flats=68.0, body=(88.0, 11.5, 58.5), boss=(68.0, 58.5, 63.5), output=(45.0, 63.5, 67.5),
        fins=(27.0, 51.0, 10, 1.2), bore=0.0,
        holes=[("front", 8, 80.0, 4.0, 7.5, 22.5), ("out", 6, 35.0, 4.0, 8.0, 0.0), ("rear", 8, 80.0, 4.0, 22.0, 22.5)],
        scaled="fins; angles of the output's holes"),
    "EC-A3814-H14-107": dict(
        maker="ENCOS", source="manual V3.13 §1.1 (harmonic)", od=53.0, length=78.5,
        cap=None, flats=None, body=(53.0, 0.0, 75.5), boss=None, output=(33.0, 75.5, 78.5),
        fins=(28.0, 49.0, 8, 1.0), bore=8.0,
        holes=[("front", 8, 47.0, 3.0, 12.5, 0.0), ("out", 6, 17.0, 4.0, 23.45, 30.0), ("out", 6, 24.0, 4.0, 4.3, 0.0)],
        scaled="fins"),
    "RMD-X12-P20-320": dict(
        maker="MyActuator", source="XV4 sheet 2026-04-16", od=124.0, length=85.0,
        cap=(47.0, 0.0, 4.5), flats=None, body=(124.0, 4.5, 69.5), boss=(109.0, 69.5, 82.0), output=(85.0, 82.0, 85.0),
        fins=None, slots=(14, 4.0, 1.5, 22.0, 69.5), bore=12.6,
        holes=[("front", 16, 116.5, 4.0, 8.0, 0.0), ("out", 12, 72.0, 5.0, 9.0, 0.0)],
        scaled="the rear hub's 47 mm; the side slots"),
    "SEAF70A16NG02": dict(
        maker="SEmotor", source="SETZ70 sheet", od=78.0, length=65.0,
        cap=None, flats=None, body=(78.0, 0.0, 61.0), boss=None, output=(50.0, 61.0, 65.0),
        fins=None, bore=0.0, holes=[], scaled="everything but the envelope, 78 x 65 mm"),
}

# GEMs-v1's layout. Where each module's centre lies, in its joint's axis line: offset along the
# joint axis from the joint origin, mm; the direction its output faces along the
# axis (+1, -1); the URDF link its housing is fixed to; and, for a trunk axis
# spread over three coupled segments, the segment joint it drives. Left side;
# the right is its mirror. "why" is the reason for the place.
L = lambda n: MODULES[asz.JOINT_MODULE[n]]["length"] / 2.0
R = lambda n: MODULES[asz.JOINT_MODULE[n]]["od"] / 2.0


USED = sorted(set(asz.JOINT_MODULE.values()))


def layout_rules():
    return {
        "hip_pitch": (br.PITCH_IN, "out", "hip_roll_link", "on the hip, 12 mm inward for the bearing at its output"),
        "hip_roll": (0.0, -1, "pelvis", "above the hip pitch module, in the pelvis, by a parallelogram behind the hip"),
        "hip_yaw": (-(br.R0 + L("hip_yaw")), -1, "hip_pitch_link", "in the thigh, below the sweep past hip roll's bearings"),
        "knee": (0.0, "out", "thigh", "centred on the knee"),
        "ankle_pitch": (0.0, "out", "shank", "in the calf, 200 mm above the ankle, by a parallelogram"),
        "ankle_roll": (0.0, 1, "ankle_pitch_link", "centred on the ankle"),
        "shoulder_roll": (0.0, 1, "shoulder_pitch_link", "centred on the shoulder"),
        "shoulder_pitch": (-(R("shoulder_roll") + GAP + L("shoulder_pitch")), "out", "torso", "inboard, in the torso"),
        "shoulder_yaw": (-(R("shoulder_roll") + GAP + L("shoulder_yaw")), -1, "shoulder_roll_link", "below it, in the upper arm"),
        "elbow": (0.0, "out", "upper_arm", "centred on the elbow"),
        "wrist_pitch": (0.0, "out", "wrist_yaw_link", "centred on the wrist"),
        "wrist_yaw": (R("wrist_pitch") + GAP + L("wrist_yaw"), -1, "forearm", "above it, in the forearm"),
        "wrist_roll": (0.0, 1, "wrist_pitch_link", "centred on the wrist roll axis, below wrist pitch"),
        "trunk_pitch": (0.0, 1, "trunk_pitch_2_link", "on the middle segment's axis"),
        "trunk_yaw": (0.0, 1, "spine_thoracic", "on the upper segment's axis"),
        "trunk_roll": (R("trunk_yaw") + 11.0 + L("trunk_roll"), 1, "trunk_pitch_3_link", "on the upper segment's axis, in front of trunk yaw, 11 mm off for trunk pitch"),
        "neck_pitch": (0.0, 1, "neck_yaw_link", "centred on the neck"),
        "neck_yaw": (-(R("neck_pitch") + GAP + L("neck_yaw")), 1, "torso", "below it, in the torso"),
    }


DRIVES = {"trunk_pitch": "trunk_pitch_2", "trunk_yaw": "trunk_yaw_3", "trunk_roll": "trunk_roll_3"}      # the coupled segment joint the module sits on
# Off their joint's axis, parallel to it: the module's centre in the URDF frame,
# mm, left side. Each drives its axis through a parallelogram of rods, whose
# travel is the joint's own and whose ratio is 1.
#
# Ankle pitch (Plone, 2026-12-24): on the axis, 70 mm above the floor (66 when this was settled), a drum of
# 124 mm leaves 8 mm for the sole. Its height in the calf is bounded from below
# by the foot, turned to the end of its travel, and from above by the thigh, the
# knee fully bent. It stands 8 mm inboard, so that drum and rods lie evenly
# about the ankle.
#
# Hip roll: its rods run behind the hip, on either side of the rear bearing's
# bracket, so the module stands as far back as its crank does (bearings.py).
HIP = (0.0, gu.HIP_WIDTH * 500, -gu.SEG["pelvis"]["h"] * 1000)
ANKLE_Z = HIP[2] - (gu.SEG["thigh"]["h"] + gu.SEG["shank"]["h"]) * 1000
REMOTE = {"hip_roll": tuple(a + b for a, b in zip(HIP, br.ROLL_MODULE)), "ankle_pitch": (0.0, HIP[1] - 8.0, ANKLE_Z + 200.0)}

# The ankle's linkage: two rods at the ends of a crank on the module's output and
# one on the ankle. A crank arm of ARM mm (a choice); the arms square to the rods
# at the middle of the travel; a rod end's eye as SKF's SA 8 C, 8 mm wide and 25
# across; a crank plate as thick as the eye is wide (illustration).
ARM, EYE_W, EYE_D, ROD_D, PLATE = br.ARM, br.EYE_W, br.EYE_D, br.ROD_D, 8.0      # the rod's 10 mm is illustration: the one chosen is 13 across flats (bearings.py, ROD_ACROSS)
SOLE_MIN = 15.0           # mm kept under the lowest module for the sole and its sensing, a choice


def ankle_travel():
    """Ankle pitch's mechanical travel, rad, as the URDF's <limit> has it."""
    return gu.MECH.get("ankle_pitch", gu.LIM["ankle_pitch"])


def ankle_linkage(joints, rows, side):
    """The rods' plane (y), the crank arms' angle at the zero pose (rad) and the
    ends of the two rods: ((top, bottom), (top, bottom)), mm."""
    s = 1.0 if side == "l_" else -1.0
    m = next(r for r in rows if r["name"] == side + "ankle_pitch")
    j = joints[side + "ankle_pitch"]
    y = m["centre"][1] + s * (MODULES[m["module"]]["length"] / 2 + PLATE + EYE_W / 2)
    lo, hi = ankle_travel()
    a = -(lo + hi) / 2
    ends = []
    for k in (1, -1):
        dx, dz = k * ARM * math.cos(a), -k * ARM * math.sin(a)
        ends.append(tuple((c[0] + dx, y, c[2] + dz) for c in (m["centre"], j["origin"])))
    return y, a, ends


def rod_force(nm, deg):
    """kN in each of the two rods, one pushing and one pulling, `deg` from square."""
    return nm / (2 * ARM * math.cos(math.radians(deg)))


def leg_clearances(robot, joints, rows):
    """What the module check does not see, for the left leg, mm: the lowest point
    of the shank's and the ankle's modules above the sole's plane, over the
    ankle's travel; the calf module off the thigh's envelope, the knee fully bent;
    the ankle's rods off the ankle roll module beside them and off the knee's drum,
    which is round about the axis they turn on; and how high above the sole the
    foot's edges may stand under the rods and the ankle's bearings, the foot rolled
    to its limit."""
    lim = {j.get("name"): tuple(float(j.find("limit").get(k)) for k in ("lower", "upper")) for j in robot.findall("joint")}
    pos = {m["name"]: m for m in rows}
    foot = gu.SEG["foot"]
    low = 1e9
    for p in (*lim["l_ankle_pitch"], 0.0):
        for r in (*lim["l_ankle_roll"], 0.0):
            pose = fk(joints, {"l_ankle_pitch": p, "l_ankle_roll": r})
            f, t = pose["l_foot"]
            for n in ("l_ankle_pitch", "l_ankle_roll"):
                for q in _points(*posed(pos[n], pose)):
                    z = sum(f[i][2] * (q[i] - t[i]) for i in range(3))      # height in the foot's own frame
                    low = min(low, z - joints["l_ankle_roll"]["origin"][2] + foot["h"] * 1000)
    pose = fk(joints, {"l_knee": lim["l_knee"][1]})
    hip, knee = joints["l_hip_pitch"]["origin"], joints["l_knee"]["origin"]
    thigh = min((math.hypot(q[0] - hip[0], q[1] - hip[1]) for q in _points(*posed(pos["l_ankle_pitch"], pose)) if q[2] > knee[2]), default=1e9) - gu.SEG["thigh"]["r"] * 1000
    y, a, ends = ankle_linkage(joints, rows, "l_")
    od = lambda n: MODULES[pos[n]["module"]]["od"] / 2
    beside = min(y - EYE_W / 2 - pos["l_ankle_roll"]["centre"][1] - od("l_ankle_roll"),
                 math.dist(pos["l_ankle_pitch"]["centre"][::2], knee[::2]) - ARM - EYE_D / 2 - od("l_knee"))
    eye = min(min(e[1][2] for e in ends) - joints["l_ankle_pitch"]["origin"][2] - EYE_D / 2, -br.ANKLE_R) - GAP
    roll = lim["l_ankle_roll"][1]
    edge = (eye - foot["w"] * 500 * math.sin(roll)) / math.cos(roll) + foot["h"] * 1000
    return low, thigh, beside, edge


def place():
    """31 modules: name, module, centre (mm, URDF frame), output direction
    (unit vector), housing link, joint axis line."""
    robot = gu.build(asz.REF_MASS)
    joints = {j["name"]: j for j in gs.skeleton(robot)[0]}
    rows = []
    for base, (off, face, link, why) in layout_rules().items():
        sided = ("l_" + base) in joints
        for side in (("l_", "r_") if sided else ("",)):
            name = side + base
            j = joints[DRIVES.get(base, name)]
            a, sgn = j["axis"], 1.0
            o = off
            if side == "r_" and a[1]:             # axes along y mirror
                sgn = -1.0
                o = -off
            out = (1.0 if side != "r_" else -1.0) if face == "out" else float(face)
            if face == "out" and not sided:
                out = 1.0
            c = tuple(p + o * v for p, v in zip(j["origin"], a))
            if base in REMOTE:
                c = tuple(v * (-1.0 if side == "r_" and k == 1 else 1.0) for k, v in enumerate(REMOTE[base]))
            d = tuple(out * v for v in a)
            rows.append(dict(name=name, joint=j["name"], module=asz.JOINT_MODULE[base], centre=c, out=d,
                             link=(side + link) if (side + link) in {x["child"] for x in joints.values()} | {"pelvis"} else link,
                             origin=j["origin"], axis=a, why=why, remote=base in REMOTE))
    return robot, joints, rows


# -- clashes, in plain Python ------------------------------------------------

def _rot(axis, ang):
    x, y, z = axis
    c, s = math.cos(ang), math.sin(ang)
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def _mul(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def _about(p, o, axis, ang):
    d = _mul(_rot(axis, ang), tuple(a - b for a, b in zip(p, o)))
    return tuple(a + b for a, b in zip(d, o))


def _points(c, d, r, h, n=36, m=7):
    ref = (1.0, 0, 0) if abs(d[0]) < 0.9 else (0, 1.0, 0)
    u = (d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0])
    k = math.sqrt(sum(x * x for x in u))
    u = tuple(x / k for x in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    pts = []
    for i in range(m):
        z = -h / 2 + h * i / (m - 1)
        for rr in ((r,) if 0 < i < m - 1 else (r, r * 0.75, r * 0.5, r * 0.25, 0.0)):
            for q in range(n if rr else 1):
                a = 2 * math.pi * q / n
                pts.append(tuple(c[k] + d[k] * z + rr * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
    return pts


def _inside(p, c, d, r, h, tol=0.5):
    w = tuple(a - b for a, b in zip(p, c))
    z = sum(a * b for a, b in zip(w, d))
    if abs(z) > h / 2 - tol:
        return False
    return sum(x * x for x in w) - z * z < (r - tol) ** 2


def overlap(a, b):
    """True when the envelopes of two posed modules overlap by more than 0.5 mm."""
    for p, q in ((a, b), (b, a)):
        ca, da, ra, ha = p
        cb, db, rb, hb = q
        if sum((x - y) ** 2 for x, y in zip(ca, cb)) > (math.hypot(ra, ha / 2) + math.hypot(rb, hb / 2)) ** 2:
            return False
        if any(_inside(x, cb, db, rb, hb) for x in _points(ca, da, ra, ha)):
            return True
    return False


def fk(joints, angles):
    """Pose of every link with `angles` (radians) at the actuated joints, the
    coupled ones following: link -> (rotation rows, translation mm) that carries a
    zero-pose point to its posed place."""
    pose = {"pelvis": (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0))}
    todo = list(joints.values())
    while todo:
        rest = []
        for j in todo:
            if j["parent"] not in pose:
                rest.append(j)
                continue
            m, t = pose[j["parent"]]
            q = angles.get(j["mimic"] or j["name"], 0.0)
            r = _rot(j["axis"], q)
            o = j["origin"]
            # x -> M (R (x - o) + o) + t
            mr = tuple(tuple(sum(m[i][k] * r[k][c] for k in range(3)) for c in range(3)) for i in range(3))
            d = tuple(a - b for a, b in zip(o, _mul(r, o)))
            pose[j["child"]] = (mr, tuple(a + b for a, b in zip(_mul(m, d), t)))
        todo = rest
    return pose


def posed(m, pose):
    c, d, r, h = cyl(m)
    mat, t = pose[m["link"]]
    return (tuple(a + b for a, b in zip(_mul(mat, c), t)), _mul(mat, d), r, h)


def cyl(m):
    d = MODULES[m["module"]]
    return (m["centre"], m["out"], d["od"] / 2.0, d["length"])


ACCEPTED = set()


def travel_report(robot, joints, rows, step_deg=2.0):
    """For each actuated joint turned alone from the zero pose — a trunk axis with
    the two segments coupled to it — the angles within its mechanical travel
    where no two module envelopes overlap, and the pair that stops it. The
    modules only: no segment, no structure, no rod."""
    limits = {j.get("name"): tuple(math.degrees(float(j.find("limit").get(k))) for k in ("lower", "upper")) for j in robot.findall("joint")}
    rep = {}
    for j in joints.values():
        if j["mimic"]:
            continue
        share = sum(1 for k in joints.values() if k["mimic"] == j["name"]) + 1
        lo, hi = (v * share for v in limits[j["name"]])
        zero, res = fk(joints, {}), []
        for end in (lo, hi):
            ang, hit = 0.0, ""
            while abs(ang) < abs(end) - 1e-9:
                nxt = max(end, ang - step_deg) if end < 0 else min(end, ang + step_deg)
                pose = fk(joints, {j["name"]: math.radians(nxt) / share})
                P = [(m, posed(m, pose)) for m in rows]
                moved = {m["name"] for m in rows if pose[m["link"]] != zero[m["link"]]}
                for x, (a, pa) in enumerate(P):
                    for b, pb in P[x + 1:]:
                        if (a["name"] in moved or b["name"] in moved) and pose[a["link"]] != pose[b["link"]] and overlap(pa, pb):
                            hit = "%s / %s" % (a["name"], b["name"])
                            break
                    if hit:
                        break
                if hit:
                    break
                ang = nxt
            res.append((ang, hit))
        rep[j["name"]] = (lo, hi, res[0], res[1])
    return rep


def protrusion(robot, rows):
    """How far each module's envelope stands out of every segment envelope of the
    zero pose: the largest distance from a point of its surface to the union
    of the segment envelopes, mm, and the point's direction."""
    env = gs.skeleton(robot)[1]
    out = {}
    for m in rows:
        worst, where = 0.0, None
        for p in _points(*cyl(m)):
            best = 1e9
            for e in env:
                d = [p[i] - e["centre"][i] for i in range(3)]
                if e["kind"] == "box":
                    g = [max(0.0, abs(d[i]) - e["size"][i] / 2) for i in range(3)]
                    v = math.sqrt(sum(x * x for x in g))
                else:
                    v = math.hypot(max(0.0, math.hypot(d[0], d[1]) - e["r"]), max(0.0, abs(d[2]) - e["h"] / 2))
                best = min(best, v)
            if best > worst:
                worst, where = best, p
        out[m["name"]] = (worst, where)
    return out


def zero_clashes(rows):
    return [(a["name"], b["name"]) for i, a in enumerate(rows) for b in rows[i + 1:] if overlap(cyl(a), cyl(b))]


def layout_csv(robot, joints, rows, rep, pro):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["joint", "module", "x_mm", "y_mm", "z_mm", "output_x", "output_y", "output_z", "housing_link", "place",
                "outside_segments_mm", "travel_lower_deg", "travel_upper_deg", "clear_lower_deg", "clear_upper_deg", "stopped_by"])
    for m in rows:
        t = rep.get(m["name"])
        w.writerow([m["name"], m["module"]] + ["%.2f" % (v + 0.0) for v in m["centre"]] + ["%d" % round(v) for v in m["out"]]
                   + [m["link"], m["why"], "%.1f" % pro[m["name"]][0]]
                   + (["%.0f" % t[0], "%.0f" % t[1], "%.0f" % t[2][0], "%.0f" % t[3][0], "; ".join(sorted({x for x in (t[2][1], t[3][1]) if x}))] if t else ["", "", "", "", ""]))
    return f.getvalue()


def pack_cells():
    """The reference pack's cells, from pack.csv (pack_fit.py --layout): box, centre, size."""
    with open(DATA / CSV_PACK, encoding="utf-8") as f:
        return [(r["box"], tuple(float(r[k]) for k in ("x_mm", "y_mm", "z_mm")), tuple(float(r[k]) for k in ("dx_mm", "dy_mm", "dz_mm")))
                for r in csv.DictReader(f)]


def pack_blocks(cells):
    """The pack's blocks, each the bounding box of cells that lie alike: name,
    centre, size. The walls drawn are WALL outside them."""
    groups = {}
    for box, c, d in cells:
        side = 0 if box == "upper" or d[1] > 20 else (1 if c[1] > 0 else -1)
        groups.setdefault((box, "" if box == "upper" else d, side), []).append((c, d))
    out = []
    for (box, _, side), m in sorted(groups.items(), key=str):
        lo = [min(c[k] - d[k] / 2 for c, d in m) for k in range(3)]
        hi = [max(c[k] + d[k] / 2 for c, d in m) for k in range(3)]
        out.append((box, tuple((a + b) / 2 for a, b in zip(lo, hi)), tuple(b - a for a, b in zip(lo, hi))))
    return out


def cell_clashes(cells, rows):
    """(cells that overlap another cell, cells a module's envelope enters)"""
    a = sum(1 for i, (_, c, d) in enumerate(cells) for _, e, f in cells[i + 1:] if all(abs(c[k] - e[k]) < (d[k] + f[k]) / 2 - 0.6 for k in range(3)))
    b = set()
    for i, (_, c, d) in enumerate(cells):
        n = [max(2, int(v / 4) + 1) for v in d]
        pts = [tuple(c[k] - d[k] / 2 + d[k] * q[k] / (n[k] - 1) for k in range(3)) for q in
               ((x, y, z) for x in range(n[0]) for y in range(n[1]) for z in range(n[2]))]
        if any(_inside(p, *cyl(m), tol=0.0) for m in rows for p in pts):
            b.add(i)
    return a, len(b)


# -- the FreeCAD side --------------------------------------------------------

def solids(name):
    """The module's solids, axis +Z, centred on its envelope's middle: dict part -> shape."""
    import FreeCAD as App
    import Part
    V = App.Vector
    d = MODULES[name]
    cy = lambda t: Part.makeCylinder(t[0] / 2.0, t[2] - t[1], V(0, 0, t[1]))
    body = cy(d["body"])
    if d.get("waist"):
        w = d["waist"]
        body = body.cut(Part.makeCylinder(d["body"][0] / 2 + 1, w[2] - w[1], V(0, 0, w[1])).cut(cy(w)))
    if d.get("rear"):
        body = body.fuse(cy(d["rear"]))
    if d.get("boss"):
        body = body.fuse(cy(d["boss"]))
    if d["fins"]:
        z0, z1, n, dep = d["fins"]
        pitch = (z1 - z0) / n
        ro = d["body"][0] / 2
        for k in range(n):
            z = z0 + pitch * (k + 0.25)
            body = body.cut(Part.makeCylinder(ro + 1, pitch * 0.5, V(0, 0, z)).cut(Part.makeCylinder(ro - dep, pitch * 0.5, V(0, 0, z))))
    if d.get("slots"):
        n, wd, dep, z0, z1 = d["slots"]
        ro = d["body"][0] / 2
        for k in range(n):
            b = Part.makeBox(dep + 1, wd, z1 - z0 - 6, V(ro - dep, -wd / 2, z0 + 3))
            b.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * k / n)
            body = body.cut(b)
    parts = {"body": body}
    if d.get("cap"):
        cap = cy(d["cap"])
        if d["flats"]:
            f = d["flats"]
            cap = cap.common(Part.makeBox(f, 400, 400, V(-f / 2, -200, -200)))
        parts["cap"] = cap
    o = cy(d["output"])
    if d.get("ring"):
        parts["body"] = parts["body"].fuse(cy(d["ring"]))
    parts["output"] = o
    top = {"front": d["body"][2], "out": d["output"][2], "rear": d["body"][1]}
    for face, n, pcd, dia, dep, a0 in d["holes"]:
        for k in range(n):
            a = math.radians(a0 + 360.0 * k / n)
            x, y = pcd / 2 * math.cos(a), pcd / 2 * math.sin(a)
            z = top[face]
            h = Part.makeCylinder(dia / 2, dep + 0.2, V(x, y, z - dep if face != "rear" else z - 0.2))
            for key in (("output", "body") if face == "out" else ("body",)):
                parts[key] = parts[key].cut(h)
    if d["bore"]:
        b = Part.makeCylinder(d["bore"] / 2, d["length"] + 2, V(0, 0, -1))
        parts = {k: s.cut(b) for k, s in parts.items()}
    for s in parts.values():
        s.translate(V(0, 0, -d["length"] / 2))
    return parts


def envelope(name):
    import FreeCAD as App
    import Part
    d = MODULES[name]
    return Part.makeCylinder(d["od"] / 2, d["length"], App.Vector(0, 0, -d["length"] / 2))


def placement(m):
    import FreeCAD as App
    V = App.Vector
    return App.Placement(V(*m["centre"]), App.Rotation(V(0, 0, 1), V(*m["out"])))


def linkage_solids(joints, rows):
    """The ankle's two rods and two cranks each side, illustration: (name, shape)."""
    import FreeCAD as App
    import Part
    V = App.Vector
    out = []
    for side in ("l_", "r_"):
        y, a, ends = ankle_linkage(joints, rows, side)
        s = 1.0 if side == "l_" else -1.0
        ax = V(0, 1, 0)
        for k, (top, bot) in enumerate(ends):
            rod = Part.makeCylinder(ROD_D / 2, (V(*top) - V(*bot)).Length, V(*bot), V(*top) - V(*bot))
            for e in (top, bot):
                rod = rod.fuse(Part.makeCylinder(EYE_D / 2, EYE_W, V(e[0], y - EYE_W / 2, e[2]), ax))
            out.append(("%sankle_rod_%s" % (side, "front" if k == 0 else "rear"), rod))
        for what, i in (("module", 0), ("ankle", 1)):
            p, q = V(*ends[0][i]), V(*ends[1][i])
            y0 = min(y - s * EYE_W / 2, y - s * (EYE_W / 2 + PLATE))
            c = (p + q) * 0.5
            bar = Part.makeBox((p - q).Length, PLATE, EYE_D, V(-(p - q).Length / 2, 0, -EYE_D / 2))
            for x in (-1, 1):
                bar = bar.fuse(Part.makeCylinder(EYE_D / 2, PLATE, V(x * (p - q).Length / 2, 0, 0), ax))
            bar.Placement = App.Placement(V(c.x, y0, c.z), App.Rotation(ax, math.degrees(a)))
            out.append(("%sankle_crank_%s" % (side, what), bar))
    return out


def carrier_solids():
    """Hip roll's linkage, the bearings of the hip and the ankle and what holds
    them, both sides, illustration: (name, shape)."""
    import FreeCAD as App
    import Part
    V = App.Vector
    axes = (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1))

    def shape(kind, d):
        if kind == br.BOX:
            lo, hi, t = d
            s = Part.makeBox(*(b - a for a, b in zip(lo, hi)), V(*lo))
            s.rotate(V(0, 0, 0), axes[0], math.degrees(t))
            return s
        ax, lo, hi, r, c = d
        at = [c[0], c[1]]
        at.insert(ax, lo)
        return Part.makeCylinder(r, hi - lo, V(*at), axes[ax])

    def ring(ax, lo, name):
        d, od, w = br.BEARINGS[name][:3]
        return shape(br.CYL, (ax, lo, lo + w, od / 2, (0, 0))).cut(shape(br.CYL, (ax, lo - 1, lo + w + 1, d / 2, (0, 0))))

    def bar(a, b, ax, lo, w):
        """A crank plate between two eyes, across `ax`."""
        s = Part.makeCylinder(EYE_D / 2, w, a + axes[ax] * lo, axes[ax]).fuse(Part.makeCylinder(EYE_D / 2, w, b + axes[ax] * lo, axes[ax]))
        u = (b - a).normalize()
        n = axes[ax].cross(u) * (EYE_D / 2)
        q = [a - n, b - n, b + n, a + n]
        return s.fuse(Part.Face(Part.makePolygon([v + axes[ax] * lo for v in q + q[:1]])).extrude(axes[ax] * w))

    hip = {n: (by, shape(k, d)) for n, by, k, d in br.hip_parts()}
    b, w = br.LAYER, br.BEARINGS[br.HIP][2]
    left = {}
    for end, lo in (("rear", -b - w), ("front", b)):
        hole = shape(br.CYL, (0, lo - 1, lo + w + 1, br.BEARINGS[br.HIP][1] / 2, (0, 0)))
        left["hip_bearing_" + end] = ring(0, lo, br.HIP)
        left["hip_bracket_" + end] = hip[end + " bearing"][1].fuse(hip[end + " bracket"][1]).cut(hole)
    link = hip["front plate"][1].fuse(hip["rear plate"][1]).fuse(hip["inner plate"][1])
    for s in (1, -1):
        link = link.fuse(shape(br.CYL, (0, min(s * br.WEB[1], s * br.HIP_X), max(s * br.WEB[1], s * br.HIP_X), br.BEARINGS[br.HIP][0] / 2, (0, 0))))
    eyes = [V(0, y, z) for y, z in br.rod_eyes(0.0)]
    up = V(0, *br.ROLL_MODULE[1:])
    left["hip_crank_module"] = bar(eyes[0] + up, eyes[1] + up, 0, -br.WEB[1], br.WEB[1] - br.WEB[0])
    x = -(b + EYE_W / 2)
    for n, e in zip(("outer", "inner"), eyes):
        rod = Part.makeCylinder(ROD_D / 2, up.Length, e + V(x, 0, 0), up)
        for q in (e, e + up):
            rod = rod.fuse(Part.makeCylinder(EYE_D / 2, EYE_W, q + V(x - EYE_W / 2, 0, 0), axes[0]))
        left["hip_rod_" + n] = rod
    tube = lambda z0, z1, ro, ri: shape(br.CYL, (2, z0, z1, ro, (0, 0))).cut(shape(br.CYL, (2, z0 - 1, z1 + 1, ri, (0, 0))))
    def coupling(ax, at):
        """The two discs between an output and what it turns: "at" takes a distance
        from the output face along the axis to a coordinate."""
        b, a, t = br.DISC
        cy = lambda z0, z1, r: shape(br.CYL, (ax, min(at(z0), at(z1)), max(at(z0), at(z1)), r, (0, 0)))
        z0, z1 = br.DISC_AT
        s = cy(0, z0 + 1.0, b).fuse(cy(z1 - 3.0, z1 + 0.5, b))
        for z in br.DISC_AT:
            s = s.fuse(cy(z - t / 2, z + t / 2, a + 0.5))
        s = s.fuse(cy(z0 - t / 2, z1 + t / 2, br.DISC_RIM).cut(cy(z0 - 1, z1 + 1, a)))
        return s, cy(z1 + 0.5, br.COUPLING, b)

    d, od, w = br.RINGS[br.YAW][:3]
    top, low = br.YAW_TOP, br.YAW_TOP - w
    ri, ro = br.SLEEVE
    sleeve = tube(br.YAW_OUT + 2.0, -br.R0, ro, ri).cut(shape(br.BOX, ((-40.0, -14.0, br.YAW_OUT + 12.0), (40.0, 14.0, -br.R0 - 24.0), 0.0)))      # open before and behind, to show the module
    flange = tube(low - 2.0, br.YAW_OUT + 2.0, br.YAW_RING_R, ri).cut(shape(br.CYL, (2, low - 3.0, top, od / 2, (0, 0))))
    flange = flange.fuse(tube(br.YAW_OUT + 2.0, br.YAW_OUT + 5.0, ro, 18.0))      # under the housing's front face, on its six M3
    d, od, w = br.RINGS[br.PITCH][:3]
    link = link.fuse(hip["outer plate"][1]).fuse(hip["pitch ring"][1]).cut(shape(br.CYL, (1, br.RING[0] - 1, br.RING[1] + 1, od / 2, (0, 0))))
    t, wide, _ = br.TAB
    hold = shape(br.CYL, (1, br.FRONT, br.FRONT + t, br.DRUM_R, (0, 0))).fuse(shape(br.BOX, ((-br.WEB[1], br.FRONT, -wide / 2), (br.WEB[1], br.FRONT + t, wide / 2), 0.0)))
    left["hip_holding_plate"] = hold = hold.cut(shape(br.CYL, (1, br.FRONT - 1, br.FRONT + t + 1, 50.5, (0, 0))))
    left["hip_link"] = link.fuse(bar(eyes[0], eyes[1], 0, -br.WEB[1], br.WEB[1] - br.WEB[0])).cut(hold)
    left["pitch_bearing_ring"] = shape(br.CYL, (1, br.RING[0], br.RING[1], od / 2, (0, 0))).cut(shape(br.CYL, (1, br.RING[0] - 1, br.RING[1] + 1, d / 2, (0, 0))))
    left["hip_arm"] = shape(br.CYL, (1, br.FACE, br.PITCH_ARM[0], d / 2, (0, 0))).fuse(hip["arm head"][1]).fuse(hip["arm"][1]).fuse(hip["bridge"][1].cut(shape(br.CYL, (2, -br.R0 - 21.0, -br.R0 + 1.0, ri, (0, 0))))).fuse(sleeve).fuse(flange)
    d, od = br.RINGS[br.YAW][:2]
    left["yaw_bearing_ring"] = tube(low, top, od / 2, d / 2)
    left["yaw_coupling"], turned = coupling(2, lambda z: br.YAW_OUT - z)
    left["yaw_hub"] = tube(low - 3.0, top, d / 2, br.DISC_RIM + 0.5).fuse(shape(br.CYL, (2, br.YAW_OUT - br.COUPLING, br.YAW_OUT - br.DISC_AT[1] - 0.5, d / 2, (0, 0)))).fuse(turned).fuse(tube(low - 9.0, low - 3.0, 40.0, d / 2 - 8.0))
    out = {n: s.translated(V(*HIP)) for n, s in left.items()}

    r, w = br.ANKLE_R, br.ANKLE_B
    at = V(0, HIP[1], ANKLE_Z)
    foot = {}
    for n, lo in (("outer", br.ANKLE_OUT), ("inner", -br.ANKLE_IN - w)):
        hole = shape(br.CYL, (1, lo - 1, lo + w + 1, br.BEARINGS[br.ANKLE][1] / 2, (0, 0)))
        foot["ankle_bearing_" + n] = ring(1, lo, br.ANKLE)
        foot["ankle_strut_" + n] = shape(br.CYL, (1, lo, lo + w, r, (0, 0))).fuse(shape(br.BOX, ((-br.STRUT, lo, 0), (br.STRUT, lo + w, 120.0), 0.0))).cut(hole)
    i0 = br.ANKLE_IN - br.RUN
    bore = br.BEARINGS[br.ANKLE][0] / 2
    foot["ankle_link"] = shape(br.CYL, (1, -i0, -i0 + 7.0, r, (0, 0))).fuse(shape(br.CYL, (1, -br.ANKLE_IN - w, -i0, bore, (0, 0)))).fuse(
        shape(br.CYL, (1, br.CRANK_IN, br.ANKLE_OUT + w, bore, (0, 0))))
    d, od, w = br.BEARINGS[br.FOOT][:3]
    x0, x1 = br.FOOT_FRONT, br.FOOT_REAR
    for y0, y1 in ((-i0, -i0 + 7.0), (br.CRANK_IN, br.CRANK_IN + 7.0)):
        foot["ankle_link"] = foot["ankle_link"].fuse(shape(br.BOX, ((-x1 - w, y0, -12.0), (x0 + w, y1, 12.0), 0.0)))
    for n, lo in (("front", x0), ("rear", -x1 - w)):
        hole = shape(br.CYL, (0, lo - 1, lo + w + 1, od / 2, (0, 0)))
        foot["foot_bearing_" + n] = ring(0, lo, br.FOOT)
        foot["ankle_link"] = foot["ankle_link"].fuse(shape(br.CYL, (0, lo, lo + w, br.FOOT_BR, (0, 0))).fuse(shape(br.BOX, ((lo, -i0, -12.0), (lo + w, br.CRANK_IN + 7.0, 12.0), 0.0)))).cut(hole)
    face = br.YAW_L / 2 - 5.0          # the housing's front face, held there by its six M3
    foot["ankle_link"] = foot["ankle_link"].fuse(shape(br.CYL, (0, face, face + 3.0, br.FOOT_R, (0, 0))).fuse(shape(br.BOX, ((face, -i0, -12.0), (face + 3.0, br.CRANK_IN + 7.0, 12.0), 0.0))).cut(shape(br.CYL, (0, face - 1, face + 4.0, 18.0, (0, 0)))))
    foot["foot_coupling"], turned = coupling(0, lambda z: br.YAW_L / 2 + z)
    front, rear = x0 + w + br.RUN, -x1 - w - br.RUN
    yoke = shape(br.BOX, ((rear - 10.0, -20.0, -50.0), (front + 10.0, 20.0, -40.0), 0.0))
    for a, b in ((front, front + 10.0), (rear - 10.0, rear)):
        yoke = yoke.fuse(shape(br.BOX, ((a, -20.0, -50.0), (b, 20.0, 0.0), 0.0))).fuse(shape(br.CYL, (0, a, b, 20.0, (0, 0))))
    foot["foot_yoke"] = yoke.fuse(turned).fuse(shape(br.CYL, (0, br.YAW_L / 2 + br.COUPLING - 1.0, front, d / 2, (0, 0)))).fuse(shape(br.CYL, (0, rear, -x1, d / 2, (0, 0))))
    out.update({n: s.translated(at) for n, s in foot.items()})
    res = []
    for n, s in out.items():
        res += [("l_" + n, s), ("r_" + n, s.mirror(V(0, 0, 0), V(0, 1, 0)))]
    keel = hip["keel"][1].translated(V(*HIP))
    return res + [("hip_keel", keel)]


def set_header(path, title):
    p = pathlib.Path(path)
    t = p.read_text(encoding="ascii")
    head, sep, body = t.partition("ENDSEC;")
    head = head.replace("FILE_NAME('Open CASCADE Shape Model'", "FILE_NAME('%s'" % title, 1).replace("('Author')", "('%s')" % gs.STEP_AUTHOR, 1)
    if gs.STEP_AUTHOR not in head:
        raise RuntimeError("STEP header not in the expected form")
    p.write_text(head + sep + body, encoding="ascii", newline="")


def drawn_modules(ok):
    """The modules in use as solids, held to their sheets' envelopes."""
    import FreeCAD as App
    size_ok = all(tuple(float(v) for v in asz.MODULE_CATALOGUE[n][6].split(" x ")) == (MODULES[n]["od"], MODULES[n]["length"]) for n in USED)
    ok("envelopes = spec 02.6", size_ok, True, size_ok)
    parts, bb_ok, valid = {n: solids(n) for n in USED}, True, True
    for n, ps in parts.items():
        d = MODULES[n]
        bb = App.BoundBox()
        for s in ps.values():
            valid = valid and s.isValid() and len(s.Solids) >= 1
            bb.add(s.BoundBox)
        bb_ok = bb_ok and abs(bb.XLength - d["od"]) < 0.05 and abs(bb.ZLength - d["length"]) < 1e-3 and abs(bb.ZMin + d["length"] / 2) < 1e-3
    ok("solids valid", valid, True, valid)
    ok("solids = envelopes", bb_ok, True, bb_ok)
    return parts


def write_modules(doc, parts, out):
    """gems-modules.step: the modules in a row."""
    import FreeCAD as App
    import Import
    objs, x = [], 0.0
    for n in USED:
        x += MODULES[n]["od"] / 2 + 15
        for part, s in parts[n].items():
            o = doc.addObject("Part::Feature", (n + "_" + part).replace("-", "_").replace(".", "_"))
            t = s.copy()
            t.Placement = App.Placement(App.Vector(x, 0, 0), App.Rotation()).multiply(t.Placement)
            o.Shape = t
            o.Label = n + " " + part
            objs.append(o)
        x += MODULES[n]["od"] / 2 + 15
    Import.export(objs, str(out / STEP_MODULES))
    set_header(out / STEP_MODULES, "gems-modules")


def mesh_modules(parts, md):
    import MeshPart
    for n, ps in parts.items():
        for part, s in ps.items():
            MeshPart.meshFromShape(Shape=s, LinearDeflection=0.12, AngularDeflection=0.35).write(str(md / ("%s__%s.stl" % (n, part))))


def modules_only(mode, out, mesh, checks, ok):
    """GEMs-v0: the modules alone. Where they stand is ../frame's."""
    import FreeCAD as App
    parts = drawn_modules(ok)
    for label, got, want, good in checks:
        print("  %-26s %-10s expected %-10s %s" % (label, got, want, "ok" if good else "MISMATCH"))
    print("  modules: " + ", ".join(USED))
    if not all(c[3] for c in checks):
        return 1
    if mode == "check":
        print("Checked; nothing written.")
        return 0
    write_modules(App.newDocument("gems_modules"), parts, out)
    if mesh:
        md = pathlib.Path(mesh)
        md.mkdir(parents=True, exist_ok=True)
        mesh_modules(parts, md)
    print("Wrote %s (%d bytes)" % (STEP_MODULES, (out / STEP_MODULES).stat().st_size))
    return 0


def build(mode, out, mesh):
    import FreeCAD as App
    import Import
    import MeshPart
    import Part
    V = App.Vector
    checks = []
    ok = lambda label, got, want, good: checks.append((label, got, want, bool(good)))
    if VERSION == "v0":
        return modules_only(mode, pathlib.Path(out), mesh, checks, ok)
    robot, joints, rows = place()

    # 1. the data: modules are spec 02.6's, at their sheets' envelope
    used = {m["module"] for m in rows}
    ok("modules in use", len(used), len(USED), used == set(USED))
    ok("modules placed", len(rows), 31, len(rows) == 31)
    off = max(math.sqrt(max(0.0, sum((c - o) ** 2 for c, o in zip(m["centre"], m["origin"])) - sum((c - o) * a for c, o, a in zip(m["centre"], m["origin"], m["axis"])) ** 2)) for m in rows if not m["remote"])
    ok("on their joint's axis mm", round(off, 6), 0.0, off < 1e-6)
    z = zero_clashes(rows)
    ok("overlaps, zero pose", len(z), 0, not z)
    low, thigh, beside, edge = leg_clearances(robot, joints, rows)
    ok("leg modules off the sole", "%.1f" % low, ">= %.0f mm" % SOLE_MIN, low >= SOLE_MIN)
    ok("calf module off the thigh", "%.1f" % thigh, ">= %.0f mm" % GAP, thigh >= GAP)
    ok("ankle rods off modules", "%.1f" % beside, ">= %.0f mm" % GAP, beside >= GAP)
    off = max(abs(a - b) for a, b in zip(joints["l_hip_roll"]["origin"], HIP))
    ok("hip = bearings.py's", round(off, 3), 0.0, off < 1e-6)
    cr = next(m for m in rows if m["name"] == "l_ankle_pitch")
    off = abs(cr["centre"][1] + MODULES[cr["module"]]["length"] / 2 - joints["l_ankle_pitch"]["origin"][1] - br.CRANK_IN)
    ok("ankle crank = bearings.py's", round(off, 3), 0.0, off < 1e-6)
    hang = min(m["centre"][1] - MODULES[m["module"]]["length" if m["out"][1] else "od"] / 2 for m in rows if m["name"] in ("l_elbow", "l_wrist_yaw", "l_wrist_pitch", "l_wrist_roll")) - HIP[1] - br.PITCH_ARM[1]
    ok("thigh's arm off the wrist", "%.1f" % hang, ">= %.0f mm" % GAP, hang >= GAP)
    gaps = br.ankle_gaps(math.degrees(ankle_travel()[1] - ankle_travel()[0]) / 2)
    ok("ankle bearing off the eyes", "%.1f" % min(gaps[0], gaps[2]), ">= %.0f mm" % GAP, min(gaps[0], gaps[2]) >= GAP)
    ok("ankle bearing off the rods", "%.1f" % gaps[1], ">= %.1f mm" % br.ROD_GAP, gaps[1] >= br.ROD_GAP)     # across the corners of the one chosen
    for what, _, rated, kn, least in br.loads(asz, VERSION):
        ok("%s bearing, kN" % what, "%.2f" % kn, "<= %.2f" % (rated / least), kn * least <= rated)
    lim = [math.degrees(v) for v in gu.MECH["hip_pitch"]]
    ok("hip travel = bearings.py's", "%.0f..%.0f" % tuple(lim), "-%.0f..%.0f" % br.HIP_TRAVEL, max(abs(lim[0] + br.HIP_TRAVEL[0]), abs(lim[1] - br.HIP_TRAVEL[1])) < 0.5)
    sole = gu.SEG["foot"]["h"] * 1000 - br.FOOT_BR
    ok("ankle roll's off the sole", "%.1f" % sole, ">= %.0f mm" % SOLE_MIN, sole >= SOLE_MIN)
    m = MODULES[asz.JOINT_MODULE["hip_yaw"]]
    ok("yaw, foot modules = its", (m["od"] / 2, m["length"]), (br.YAW_R, br.YAW_L), (m["od"] / 2, m["length"]) == (br.YAW_R, br.YAW_L) and asz.JOINT_MODULE["hip_yaw"] == asz.JOINT_MODULE["ankle_roll"])

    # 2. the solids, against the data
    parts = drawn_modules(ok)
    # 3. mirror
    pos = {m["name"]: m for m in rows}
    mir = all(abs(pos[n]["centre"][1] + pos["r" + n[1:]]["centre"][1]) < 1e-9 and abs(pos[n]["centre"][0] - pos["r" + n[1:]]["centre"][0]) < 1e-9 for n in pos if n.startswith("l_"))
    ok("right mirrors left", mir, True, mir)

    # 4. the pack
    cells = pack_cells()
    need = asz.REF_MASS * gb.P_REF * AT["endurance"] / 1000.0
    kwh = len(cells) * gb.CELL_WH / 1000.0
    ok("cells", len(cells), gb.PACK_SERIES * AT["parallel"], len(cells) == gb.PACK_SERIES * AT["parallel"])
    ok("cells per box / parallel", sorted({sum(1 for b, _, _ in cells if b == n) % AT["parallel"] for n in ("upper", "lower")}), [0],
       all(sum(1 for b, _, _ in cells if b == n) % AT["parallel"] == 0 for n in ("upper", "lower")))
    ok("pack endurance h", "%.2f" % (kwh / need * AT["endurance"]), "%.2f - 2%%" % AT["endurance"], kwh >= 0.98 * need)
    cc, cm = cell_clashes(cells, rows)
    ok("cells on cells", cc, 0, cc == 0)
    ok("cells in modules", cm, 0, cm == 0)
    blocks = pack_blocks(cells)
    walls = [(b, c, tuple(v + 2 * WALL for v in d)) for b, c, d in blocks]
    ok("walls in modules", cell_clashes(walls, rows)[1], 0, cell_clashes(walls, rows)[1] == 0)
    sym = sorted((round(c[0], 2), round(abs(c[1]), 2), round(c[2], 2)) for _, c, _ in cells)
    ok("pack mirrored", all(sym.count(v) % 2 == 0 for v in sym), True, all(sym.count(v) % 2 == 0 for v in sym))

    rep = travel_report(robot, joints, rows)
    pro = protrusion(robot, rows)
    text = layout_csv(robot, joints, rows, rep, pro)
    for label, got, want, good in checks:
        print("  %-26s %-10s expected %-10s %s" % (label, got, want, "ok" if good else "MISMATCH"))
    if z:
        print("  overlapping:", z)
    short = [(n, t) for n, t in rep.items() if t[2][1] or t[3][1]]
    print("  joints whose travel two modules stop: %d of %d" % (len(short), len(rep)))
    for n, (lo, hi, a, b) in short:
        if n.startswith("r_"):
            continue
        print("    %-16s travel %4.0f..%4.0f deg, clear %4.0f..%4.0f   %s" % (n, lo, hi, a[0], b[0], "; ".join(x for x in {a[1], b[1]} if x)))
    half = math.degrees(ankle_travel()[1] - ankle_travel()[0]) / 2
    need = next(t for n, _, t, _ in asz.torque_table(asz.REF_MASS) if n == "ankle_pitch")
    peak = asz.MODULE_CATALOGUE[asz.JOINT_MODULE["ankle_pitch"]][2]
    print("  ankle rods: %.2f kN each at %.0f Nm, %.2f at the ends of the travel (%.0f deg off square); %.2f and %.2f at the module's %.0f Nm"
          % (rod_force(need, 0), need, rod_force(need, half), half, rod_force(peak, 0), rod_force(peak, half), peak))
    print("  the foot's edges under them and the ankle's bearings may stand %.0f mm above the floor" % edge)
    print("  furthest outside the segment envelopes, mm:")
    for n, (v, p) in sorted(pro.items(), key=lambda x: -x[1][0]):
        if v > 0.5 and not n.startswith("r_"):
            print("    %-16s %5.1f  at (%.0f, %.0f, %.0f)" % ((n, v) + p))
    if not all(c[3] for c in checks):
        return 1
    if mode == "check":
        have = (DATA / CSV_LAYOUT)
        if not have.exists() or have.read_text(encoding="utf-8") != text:
            print("MISMATCH layout.csv is out of date — run generate_modules.py")
            return 1
        print("Checked; nothing written.")
        return 0

    doc = App.newDocument("gems_modules")
    out = pathlib.Path(out)
    turn = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), gs.CAD_TURN_DEG))
    write_modules(doc, parts, out)
    objs = []
    for m in rows:
        o = doc.addObject("Part::Feature", "module_" + m["name"])
        s = envelope(m["module"])
        s.Placement = turn.multiply(placement(m))
        o.Shape = s
        o.Label = "%s %s" % (m["name"], m["module"])
        objs.append(o)
    for n, s in linkage_solids(joints, rows) + carrier_solids():
        o = doc.addObject("Part::Feature", n)
        s.Placement = turn.multiply(s.Placement)
        o.Shape = s
        o.Label = n.replace("_", " ") + ", illustration"
        objs.append(o)
    Import.export(objs, str(out / STEP_LAYOUT))
    set_header(out / STEP_LAYOUT, "gems-module-layout")
    objs = []
    for i, (box, c, d) in enumerate(cells):
        o = doc.addObject("Part::Feature", "cell_%02d" % i)
        s = Part.makeBox(d[0], d[1], d[2], V(*(c[k] - d[k] / 2 for k in range(3))))
        s.Placement = turn.multiply(s.Placement)
        o.Shape = s
        o.Label = "SA03 %s %02d" % (box, i)
        objs.append(o)
    for n, (box, c, d) in enumerate(blocks):
        o = doc.addObject("Part::Feature", "wall_%d" % n)
        outer = Part.makeBox(*(v + 2 * WALL for v in d), V(*(c[k] - d[k] / 2 - WALL for k in range(3))))
        s = outer.cut(Part.makeBox(*d, V(*(c[k] - d[k] / 2 for k in range(3)))))
        s.Placement = turn.multiply(s.Placement)
        o.Shape = s
        o.Label = "pack wall, %s, illustration" % box
        objs.append(o)
    Import.export(objs, str(out / STEP_PACK))
    set_header(out / STEP_PACK, "gems-pack")
    (out / CSV_LAYOUT).write_text(text, encoding="utf-8", newline="")
    if mesh:
        md = pathlib.Path(mesh)
        md.mkdir(parents=True, exist_ok=True)
        mesh_modules(parts, md)
        for n, s in linkage_solids(joints, rows) + carrier_solids():
            MeshPart.meshFromShape(Shape=s, LinearDeflection=0.12, AngularDeflection=0.35).write(str(md / ("linkage-%s.stl" % n)))
        segs = [dict(e, centre=list(e["centre"])) for e in gs.skeleton(robot)[1]]
        (md / "layout.json").write_text(json.dumps(dict(
            modules=[dict(name=m["name"], module=m["module"], centre=m["centre"], out=m["out"], link=m["link"]) for m in rows], segments=segs, cells=[dict(box=b, centre=c, size=d) for b, c, d in cells], walls=[dict(box=b, centre=c, size=d) for b, c, d in walls],
            outside={k: v[0] for k, v in pro.items()})), encoding="utf-8")
    for f in (STEP_MODULES, STEP_LAYOUT, STEP_PACK, CSV_LAYOUT):
        print("Wrote %s (%d bytes)" % (f, (out / f).stat().st_size))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true", help="build and audit, write nothing")
    ap.add_argument("--version", choices=asz.VERSIONS, default="v0", help="GEMs-v0, or GEMs-v1 with its raised modules")
    ap.add_argument("--mesh", default="", help="also write STL meshes and layout.json to this directory")
    ap.add_argument("--freecadcmd", default=os.environ.get("FREECADCMD", ""))
    a = ap.parse_args()
    exe = a.freecadcmd or shutil.which("freecadcmd") or shutil.which("freecad.cmd")
    if not exe:
        sys.exit("FreeCAD's console executable not found; pass --freecadcmd")
    env = dict(os.environ, **{ENV_MODE: "check" if a.check else "write", ENV_VERSION: a.version,
                               ENV_OUT: str(HERE if a.version == "v0" else REPO / "versions" / a.version / "cad"), ENV_MESH: str(pathlib.Path(a.mesh).resolve()) if a.mesh else ""})
    r = subprocess.run([exe, str(pathlib.Path(__file__).resolve())], env=env, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("  ", "Wrote", "Checked", "MISMATCH", "GEMS_", "Traceback"))]
    print("Joint modules, GEMs-%s" % a.version)
    print("\n".join(l for l in lines if not l.startswith("GEMS_")))
    rc = next((int(l.split("=")[1]) for l in lines if l.startswith("GEMS_MODULES_RC=")), 1)
    if rc:
        sys.stderr.write(r.stderr[-3000:])
    return rc


if __name__ == "__main__" and not os.environ.get(ENV_MODE):
    sys.exit(main())
elif os.environ.get(ENV_MODE):
    try:
        _rc = build(os.environ[ENV_MODE], os.environ[ENV_OUT], os.environ[ENV_MESH])
    except Exception:
        import traceback
        traceback.print_exc()
        _rc = 1
    print("GEMS_MODULES_RC=%d" % _rc)
    sys.stdout.flush()
    os._exit(_rc)
