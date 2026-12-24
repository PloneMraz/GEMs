#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The leg's bearings: where they sit, what they carry, and how far the hip still
turns round them.

    python3 hardware/mechanical/modules/bearings.py     # the loads and the hip's clear travel; exits 1 if short; needs numpy
    python3 hardware/mechanical/modules/bearings.py --version v1

A module on its own axis brings a bearing with it; a module that stands off its
axis, as hip roll's and ankle pitch's do, does not, and each of these two axes
is carried on both sides. The modules of hip pitch, hip yaw and ankle roll sit on
their axes, but their own bearing is rated at or below what the leg puts through
it: hip pitch and hip yaw have a crossed-roller ring at the module's output,
ankle roll a bearing before the module and one behind it (Plone, 2026-12-24). The bearings are bought. The shapes round them are
illustration: what they have to clear, not parts to make.

Everything is in millimetres, left side, from the joint's centre: x forward, y
outward, z up. generate_modules.py imports this file for the places, the shapes
and the loads; the travel, which needs numpy, is checked only here.
"""

from __future__ import annotations

import argparse
import math

# Deep groove ball bearings, SKF: bore, outside diameter, width, mm; basic static
# load rating, kN. A comparable each, not a choice.
BEARINGS = {"6005": (25.0, 47.0, 12.0, 6.55), "61905": (25.0, 42.0, 9.0, 4.3), "6205": (25.0, 52.0, 15.0, 7.8)}
HIP, ANKLE, FOOT = "6005", "61905", "6205"
# Crossed-roller ring, THK: the same, and the rollers' pitch circle, mm. One ring
# takes thrust, radial load and moment together.
RINGS = {"RB6013": (60.0, 90.0, 13.0, 24.3, 74.0), "RB7013": (70.0, 100.0, 13.0, 27.7, 84.0)}
YAW, PITCH = "RB6013", "RB7013"
MARGIN, RING_MARGIN = 1.5, 2.0      # least rating over load: ball bearings under peak loads; THK's lower limit under impact
# What ENCOS rates the bearing inside a module for, where the leg still hangs on
# it: radial or axial load, kN, and bending, Nm (manual V3.13); and the output
# face from the module's middle, mm.
OWN = {"EC-A10020-P2-24": (6.76, 300.0, 42.5), "EC-A13715-P1-12.67": (6.76, 300.0, 36.5)}
# Peak moment about the fore-and-aft axis running at 2.5 m/s, Nm per kg of body,
# the mean of the 31 runners' own cycle-averaged peaks, and the highest runner's:
# the same dataset as GRF_BW, the right leg, the larger of the two.
FRONTAL = {"hip_pitch": (1.73, 2.13), "knee": (0.97, 1.70)}
HOUSING = 4.0             # mm of housing round a bearing, illustration
RUN = 1.0                 # mm between a turning plate and the bearing beside it
GAP = 3.0                 # mm between other parts, as in generate_modules.py
ARM, EYE_W, EYE_D, ROD_D = 45.0, 8.0, 25.0, 10.0      # the linkage, as in generate_modules.py

# The highest vertical force under one foot in Fukuchi, Fukuchi and Duarte's
# running dataset (doi:10.7717/peerj.3298), the 31 trials at 2.5 m/s, in body
# weights: 2.72 in the hardest single step; the runners' own medians run up to
# 2.61, their median 2.33.
GRF_BW = 2.72
G = 9.81

# -- the hip, x along the roll axis ------------------------------------------
DRUM_R, DRUM_L = 62.0, 85.0                 # the hip pitch module, along y; hip roll's is the same type
PITCH_IN = -12.0                            # its middle, inward of the hip's, to make room for the ring at its output
FACE = PITCH_IN + DRUM_L / 2                # its output face
DRUM_BODY = (-27.0, 39.0)                   # a drum's full diameter, from its middle toward the output; the ends are slimmer
RING = (FACE + 1.0, FACE + 1.0 + RINGS[PITCH][2])      # the ring at its output, y from, to
RING_R = RINGS[PITCH][1] / 2 + HOUSING
WEB = (DRUM_R + GAP, DRUM_R + GAP + 7.0)    # the roll link's plates, before and behind the drum
LAYER = WEB[1] + RUN                        # where the bearings begin
HIP_X = LAYER + BEARINGS[HIP][2]            # where they end
HIP_R = BEARINGS[HIP][1] / 2 + HOUSING
HALF = 22.0                                 # half the height of the front bracket
NECK_R, NECK_Z = 40.0, 170.0                # the thigh's half-width down to this depth; its envelope of 58 below
# What turns with the thigh keeps this far from the pitch axis where it passes
# the bearings, forward and back, so that they fit inside its sweep, up to the
# end of hip roll's travel, 45 deg, where the front bracket stands tilted in it.
R0 = math.ceil((math.hypot(HIP_X, max(HIP_R, (HALF + NECK_R) * math.sqrt(0.5))) + GAP) * 2) / 2
ROLL_MODULE = (-(WEB[1] - 7.0 - DRUM_L / 2), -12.0, 138.0)       # hip roll's module from the hip's centre, output to the rear
# The thigh's arm lies on the ring at the pitch module's output. It meets hip roll's outer
# crank and rod before the end of the extension; outside the rods it would clear
# them and cut 12 mm into the wrist of an arm hanging straight down.
PITCH_ARM, PITCH_ARM_X = (RING[1] + RUN, RING[1] + RUN + 12.0), (-25.0, 60.0)      # y from, to; x from, to: wider forward, where nothing stops it
HIP_TRAVEL = (120.0, 50.0)                  # deg of flexion and extension declared, the URDF's
KEEL = (78.0, 102.0)                        # y inward from the hip: a plate between the two hips, 24 thick
PELVIS_Z = 75.0                             # the pelvis envelope's underside
ROLL_MID = 7.5                              # deg, the middle of hip roll's travel, where the arms are square to the rods

# -- the ankle, y along the pitch axis ---------------------------------------
FOOT_R = 28.0                               # the ankle roll module
CRANK_IN = 34.5                             # the crank plate's inner face, generate_modules.py's
ANKLE_R = BEARINGS[ANKLE][1] / 2 + HOUSING
ANKLE_B = BEARINGS[ANKLE][2]
ANKLE_OUT = CRANK_IN + 8.0 + RUN            # the outer bearing's inner face, in the rods' layer
ANKLE_IN = FOOT_R + GAP + 7.0 + RUN         # the inner one's, mirrored in y
STRUT = 18.0                                # half the shank's strut between the rods

# -- hip yaw, z along its axis, from the hip's centre ------------------------
YAW_R, YAW_L = 28.0, 69.5                   # its module, the same type as ankle roll's
YAW_OUT = -(R0 + YAW_L)                     # its output face, downward
YAW_TOP = YAW_OUT - 3.0                     # the ring's upper face, under the hub's flange
YAW_RING_R = RINGS[YAW][1] / 2 + HOUSING
SLEEVE = (28.5, 31.0)                       # the tube round the module, inner and outer radius

# -- ankle roll, x along its axis, from the ankle's centre -------------------
FOOT_B = BEARINGS[FOOT][2]
FOOT_FRONT = YAW_L / 2 + 6.0 + RUN          # inner face of the bearing before the module, past the hub on its output
FOOT_REAR = YAW_L / 2 + RUN                 # of the one behind it, mirrored in x
FOOT_BR = BEARINGS[FOOT][1] / 2 + HOUSING

BOX, CYL = "box", "cyl"


def tilt():
    """Angle of the hip's rods from the vertical, rad, positive inward."""
    return math.atan2(-ROLL_MODULE[1], ROLL_MODULE[2])


def hip_parts():
    """name, carried by, shape. A box is (lo, hi, turn about x in rad); a cylinder
    (axis 0..2, from, to, radius, centre in the other two)."""
    x0, x1 = LAYER, HIP_X
    t = tilt()
    y0, y1 = PITCH_IN - DRUM_L / 2, RING[1] - 2.0          # the link: inner plate on the module's rear, outer plate round the ring
    return [
        ("rear bearing", "pelvis", CYL, (0, -x1, -x0, HIP_R, (0.0, 0.0))),
        ("front bearing", "pelvis", CYL, (0, x0, x1, HIP_R, (0.0, 0.0))),
        ("rear bracket", "pelvis", BOX, ((-x1, -19.0, 0.0), (-x0, 19.0, PELVIS_Z), t)),
        ("front bracket", "pelvis", BOX, ((x0, -KEEL[0], -HALF), (x1, 0.0, HALF), 0.0)),
        ("keel", "pelvis", BOX, ((-x1, -KEEL[1], -HIP_R), (x1, -KEEL[0], PELVIS_Z), 0.0)),
        ("front plate", "roll link", BOX, ((WEB[0], y0 - 8.0, -35.0), (WEB[1], y1, 35.0), 0.0)),
        ("rear plate", "roll link", BOX, ((-WEB[1], y0 - 8.0, -35.0), (-WEB[0], y1, 35.0), 0.0)),
        ("crank plate", "roll link", BOX, ((-WEB[1], -ARM - EYE_D / 2, -EYE_D / 2), (-WEB[0], ARM + EYE_D / 2, EYE_D / 2), t - math.radians(ROLL_MID))),
        ("inner plate", "roll link", BOX, ((-WEB[0], y0 - 8.0, -35.0), (WEB[0], y0, 35.0), 0.0)),
        ("outer plate", "roll link", BOX, ((-WEB[0], RING[0], -35.0), (WEB[0], y1, 35.0), 0.0)),
        ("pitch ring", "roll link", CYL, (1, RING[0], RING[1], RING_R, (0.0, 0.0))),
        ("arm head", "thigh", CYL, (1, PITCH_ARM[0], PITCH_ARM[1], 30.0, (0.0, 0.0))),
        ("arm", "thigh", BOX, ((PITCH_ARM_X[0], PITCH_ARM[0], -R0 - 20.0), (PITCH_ARM_X[1], PITCH_ARM[1], 0.0), 0.0)),
        ("bridge", "thigh", BOX, ((-SLEEVE[1], 0.0, -R0 - 20.0), (SLEEVE[1], PITCH_ARM[0], -R0), 0.0)),
        ("yaw ring", "thigh", CYL, (2, YAW_TOP - RINGS[YAW][2] - 2.0, YAW_OUT + 2.0, YAW_RING_R, (0.0, 0.0))),
    ]


def rod_eyes(roll_deg):
    """The rods' lower eyes in y and z, hip roll turned: ((y, z), (y, z))."""
    a = tilt() + math.radians(roll_deg - ROLL_MID)
    return tuple((s * ARM * math.cos(a), s * ARM * math.sin(a)) for s in (1, -1))


def bar_stress(nm, depth, thick):
    """MPa at the edge of a solid bar in bending, for a first look."""
    return nm * 6000.0 / (thick * depth ** 2)


def hip_load(kg, pitch_nm):
    """kN on one bearing: half of the ground force, and the pitch module's torque,
    which the roll link hands on as a pair of forces over the bearings' distance."""
    span = (LAYER + HIP_X) / 1000.0
    return kg * G * GRF_BW / 2000.0, pitch_nm / span / 1000.0


def ankle_load(kg, roll_nm):
    """The same at the ankle, where the torque is the roll module's."""
    a, b = ANKLE_IN + ANKLE_B / 2, ANKLE_OUT + ANKLE_B / 2
    return kg * G * GRF_BW / 1000.0 * max(a, b) / (a + b), roll_nm / (a + b)


def foot_load(kg, pitch_nm):
    """One of ankle roll's two bearings, where the torque is ankle pitch's: it
    crosses the roll axis as bending."""
    a, b = FOOT_REAR + FOOT_B / 2, FOOT_FRONT + FOOT_B / 2
    return kg * G * GRF_BW / 1000.0 * max(a, b) / (a + b), pitch_nm / (a + b)


def yaw_load(kg, nm):
    """Hip yaw's ring, kN of static equivalent load by THK's formula,
    P0 = Fr + 2 M / dp + 0.44 Fa: the ground's force along the axis, and `nm`
    across it. The ground's horizontal force is left out."""
    return 0.44 * kg * G * GRF_BW / 1000.0, 2.0 * nm / RINGS[YAW][4]


def pitch_load(kg, nm):
    """Hip pitch's ring, by the same formula: the ground's force across the axis,
    and as bending hip roll's torque `nm` with that force times the ring's
    distance from the leg's middle, on the inner side of which it passes."""
    f = kg * G * GRF_BW / 1000.0
    return f, 2.0 * (nm + f * sum(RING) / 2) / RINGS[PITCH][4]


def own_load(joint, module, kg):
    """What the leg asks of a module's own bearing: kN, and Nm of bending at its
    output face, the mean runner's and the highest's: the frontal moment and the
    ground's force, which passes the leg on the inner side, times the face's
    distance from the leg's middle."""
    f = kg * G * GRF_BW / 1000.0
    return (f,) + tuple(m * kg + f * OWN[module][2] for m in FRONTAL[joint])


def ankle_gaps(travel_deg):
    """mm at the ankle: the outer housing off the rods' eyes and off the rods, the
    strut off the eyes, `travel_deg` being half of the ankle's travel, either way of
    square."""
    c = ARM * math.cos(math.radians(travel_deg))
    return ARM - EYE_D / 2 - ANKLE_R, c - ROD_D / 2 - ANKLE_R, c - EYE_D / 2 - STRUT


# -- the hip's travel round its bearings, sampled --------------------------------

def _sd(np, p, kind, d):
    """Distance of the points p from a shape, negative inside."""
    if kind == BOX:
        lo, hi, t = d
        if t:
            c, s = math.cos(t), math.sin(t)
            p = np.stack([p[:, 0], c * p[:, 1] + s * p[:, 2], -s * p[:, 1] + c * p[:, 2]], 1)
        q = np.abs(p - (np.array(lo) + hi) / 2) - (np.array(hi) - lo) / 2
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
    ax, lo, hi, r, c = d
    o = [i for i in range(3) if i != ax]
    q = np.hypot(p[:, o[0]] - c[0], p[:, o[1]] - c[1]) - r
    z = np.abs(p[:, ax] - (lo + hi) / 2) - (hi - lo) / 2
    return np.hypot(np.maximum(q, 0), np.maximum(z, 0)) + np.minimum(np.maximum(q, z), 0)


def _surface(np, kind, d, st=5.0):
    if kind == BOX:
        lo, hi, t = d
        g = [np.linspace(a, b, max(2, int((b - a) / st) + 2)) for a, b in zip(lo, hi)]
        p = np.array(np.meshgrid(*g)).reshape(3, -1).T
        p = p[((np.abs(p - lo) < 1e-9) | (np.abs(p - hi) < 1e-9)).any(1)]
        c, s = math.cos(t), math.sin(t)
        return np.stack([p[:, 0], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]], 1)
    ax, lo, hi, r, c = d
    a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    rings = [(z, r) for z in np.linspace(lo, hi, max(2, int((hi - lo) / st) + 2))] + [(z, q) for z in (lo, hi) for q in np.arange(0, r, st)]
    o = [i for i in range(3) if i != ax]
    out = np.zeros((len(rings), 72, 3))
    for k, (z, q) in enumerate(rings):
        out[k, :, ax], out[k, :, o[0]], out[k, :, o[1]] = z, c[0] + q * np.cos(a), c[1] + q * np.sin(a)
    return out.reshape(-1, 3)


def _rods(np, p, roll):
    """Distance from the two rods and their lower eyes."""
    y1, z1 = ROLL_MODULE[1], ROLL_MODULE[2]
    best = 1e9
    for y, z in rod_eyes(roll):
        q = p - np.array([-(LAYER + EYE_W / 2), y, z])
        eye = np.hypot(np.maximum(np.hypot(q[:, 1], q[:, 2]) - EYE_D / 2, 0), np.maximum(np.abs(q[:, 0]) - EYE_W / 2, 0)).min()
        t = np.clip((q[:, 1] * y1 + q[:, 2] * z1) / (y1 * y1 + z1 * z1), 0, 1)
        rod = (np.sqrt(q[:, 0] ** 2 + (q[:, 1] - t * y1) ** 2 + (q[:, 2] - t * z1) ** 2) - ROD_D / 2).min()
        best = min(best, eye, rod)
    return float(best)


def _roll(np, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _pitch(np, flex):
    c, s = math.cos(math.radians(-flex)), math.sin(math.radians(-flex))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def thigh_parts():
    return [("thigh, upper", "thigh", CYL, (2, -NECK_Z, -R0, NECK_R, (0.0, 0.0))), ("thigh", "thigh", CYL, (2, -330.0, -NECK_Z, 58.0, (0.0, 0.0)))]


def roll_gap(rolls=range(-30, 46, 5)):
    """The least distance, mm, between what turns with hip roll only — the pitch
    module, the link, the rods — and what stands in the pelvis, the bearings' own
    running faces, RUN apart, left out: of the two modules, and of all else."""
    import numpy as np
    (a, b), c = DRUM_BODY, PITCH_IN
    fixed = [(n, k, d) for n, by, k, d in hip_parts() if by == "pelvis"]
    fixed += [("roll module", CYL, (0, ROLL_MODULE[0] - b, ROLL_MODULE[0] - a, DRUM_R, ROLL_MODULE[1:]))]
    moving = [(n, k, d) for n, by, k, d in hip_parts() if by == "roll link"] + [("pitch module", CYL, (1, c + a, c + b, DRUM_R, (0.0, 0.0))), ("pitch module's cover", CYL, (1, c - DRUM_L / 2, c + a, 50.0, (0.0, 0.0)))]
    best, two = (1e9, ""), (1e9, "")
    for rho in rolls:
        for n, k, d in moving:
            p = _surface(np, k, d) @ _roll(np, rho).T
            for m, kk, dd in fixed:
                if n in ("front plate", "rear plate", "crank plate") and m in ("rear bearing", "front bearing", "rear bracket", "front bracket"):
                    continue
                v = (float(_sd(np, p, kk, dd).min()), "%s / %s at %d" % (n, m, rho))
                if n == "pitch module" and m == "roll module":
                    two = min(two, v)
                else:
                    best = min(best, v)
        for m, kk, dd in fixed[:-1]:
            best = min(best, (_rods(np, _surface(np, kk, dd), rho), "rods / %s at %d" % (m, rho)))
    return two, best


def hip_travel(rolls=(-30, -20, -10, 0, 10, 20, 30, 45), flex=120.0, ext=60.0, step=2.5):
    """For each roll angle, how far the hip flexes and extends before the thigh or
    its arm comes within GAP of the bearings, their brackets, the keel, the roll
    link or the rods: roll -> ((flexion, what stops it), (extension, what))."""
    import numpy as np
    moving = [(n, _surface(np, k, d)) for n, by, k, d in hip_parts() + thigh_parts() if by == "thigh"]
    fixed = [(n, k, d) for n, by, k, d in hip_parts() if by == "pelvis"]
    link = [(n, k, d) for n, by, k, d in hip_parts() if by == "roll link"]
    out = {}
    for rho in rolls:
        m = _roll(np, rho)

        def hit(f):
            for n, pts in moving:
                own = pts @ _pitch(np, f).T
                p = own @ m.T
                for q, kinds in ((p, fixed), (own, link)):
                    for b, k, d in kinds:
                        if b == "pitch ring" and n in ("arm", "arm head"):      # RUN apart, face to face
                            continue
                        if _sd(np, q, k, d).min() < GAP - 0.05:
                            return "%s / %s" % (n, b)
                if _rods(np, p, rho) < GAP - 0.05:
                    return n + " / rods"
            return ""

        res = []
        for sgn, end in ((1, flex), (-1, ext)):
            a, why = 0.0, hit(0.0)
            while not why and a < end:
                why = hit(sgn * (a + step))
                a += 0 if why else step
            res.append((a, why))
        out[rho] = tuple(res)
    return out


def report():
    """Print the hip's clear travel; 1 if a gap is short or, with the leg neither
    in nor out, the hip does not reach the whole of its declared travel."""
    two, (gap, pair) = roll_gap()
    print("  the thigh passes hip roll's bearings from %.1f mm below the hip" % R0)
    print("  least gap at the roll link %.1f mm, %s; between the two modules %.1f, %s" % (gap, pair, two[0], two[1]))
    t = hip_travel()
    for r, (f, e) in t.items():
        print("    hip roll %4d deg: flexion %5.1f, extension %4.1f   %s" % (r, f[0], e[0], "; ".join(x for x in (f[1], e[1]) if x)))
    good = min(gap, two[0]) >= GAP - 0.05 and t[0][0][0] >= HIP_TRAVEL[0] and t[0][1][0] >= HIP_TRAVEL[1]
    if not good:
        print("MISMATCH hip roll's bearings: a gap under %.0f mm, or the hip stopped at zero roll" % GAP)
    return 0 if good else 1


def loads(asz):
    """axis, bearing, rated kN, load kN, least margin, for each bearing: the
    ground's peak force together with the neighbouring module's peak torque."""
    kg = asz.REF_MASS
    peak = lambda n: asz.MODULE_CATALOGUE[asz.JOINT_MODULE[n]][2]
    return [("hip roll", "SKF " + HIP, BEARINGS[HIP][3], sum(hip_load(kg, peak("hip_pitch"))), MARGIN),
            ("hip pitch", "THK " + PITCH, RINGS[PITCH][3], sum(pitch_load(kg, peak("hip_roll"))), RING_MARGIN),
            ("hip yaw", "THK " + YAW, RINGS[YAW][3], sum(yaw_load(kg, max(peak("hip_pitch"), peak("hip_roll")))), RING_MARGIN),
            ("ankle pitch", "SKF " + ANKLE, BEARINGS[ANKLE][3], sum(ankle_load(kg, peak("ankle_roll"))), MARGIN),
            ("ankle roll", "SKF " + FOOT, BEARINGS[FOOT][3], sum(foot_load(kg, peak("ankle_pitch"))), MARGIN)]


def main():
    import pathlib
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "electrical"))
    from actuator_sizing import load as sizing
    ap = argparse.ArgumentParser(description="the leg's bearings")
    ap.add_argument("--version", choices=("v0", "v1"), default="v0")
    version = ap.parse_args().version
    asz = sizing(version)
    print("Bearings, GEMs-%s, %.1f kg" % (version, asz.REF_MASS))
    kg, bad = asz.REF_MASS, False
    peak = lambda n: asz.MODULE_CATALOGUE[asz.JOINT_MODULE[n]][2]
    for what, name, rated, kn, least in loads(asz):
        bad |= rated < least * kn
        print("  %-12s %-10s %5.2f kN, rated %5.2f static, %.1f times, at least %.1f" % (what, name, kn, rated, rated / kn, least))
    for j in ("knee",):
        m = asz.JOINT_MODULE[j]
        f, mean, high = own_load(j, m, kg)
        print("  %-12s %s's own bearing: %.2f of %.2f kN; bending %.0f of %.0f Nm, %.0f for the highest runner" % (j.replace("_", " "), m, f, OWN[m][0], mean, OWN[m][1], high))
    kn = sum(hip_load(kg, peak("hip_pitch")))
    f = kg * G * GRF_BW / 1000.0
    side = FRONTAL["hip_pitch"][0] * kg + f * sum(PITCH_ARM) / 2
    w, th = PITCH_ARM_X[1] - PITCH_ARM_X[0], PITCH_ARM[1] - PITCH_ARM[0]
    ro, ri = SLEEVE[1], SLEEVE[0]
    print("  bending, solid sections, static, MPa: front bracket %.0f at the keel; the thigh's arm %.0f sideways at %.0f Nm and %.0f fore and aft at %.0f; hip yaw's sleeve %.0f"
          % (bar_stress(kn * KEEL[0], 2 * HALF, HIP_X - LAYER), bar_stress(side, th, w), side, bar_stress(peak("hip_pitch"), w, th), peak("hip_pitch"),
             peak("hip_pitch") * 4000.0 * ro / (math.pi * (ro ** 4 - ri ** 4))))
    if bad:
        print("MISMATCH a bearing under its least margin")
    return max(int(bad), report())


if __name__ == "__main__":
    raise SystemExit(main())
