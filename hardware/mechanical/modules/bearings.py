#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The bearings of the two axes a linkage drives, hip roll and ankle pitch: where
they sit, what they carry, and how far the hip still turns round them.

    python3 hardware/mechanical/modules/bearings.py     # the loads and the hip's clear travel; exits 1 if short; needs numpy

A module on its own axis brings a bearing with it; a module that stands off its
axis does not. Each of these two axes is carried on both sides (Plone,
2026-12-24). The bearings are bought. The shapes round them are illustration:
what they have to clear, not parts to make.

Everything is in millimetres, left side, from the joint's centre: x forward, y
outward, z up. generate_modules.py imports this file for the places, the shapes
and the loads; the travel, which needs numpy, is checked only here.
"""

from __future__ import annotations

import math

# Deep groove ball bearings, SKF: bore, outside diameter, width, mm; basic static
# load rating, kN. A comparable each, not a choice.
BEARINGS = {"6005": (25.0, 47.0, 12.0, 6.55), "61905": (25.0, 42.0, 9.0, 4.3)}
HIP, ANKLE = "6005", "61905"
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
DRUM_BODY = (-27.0, 39.0)                   # its full diameter, from the middle toward the output; the ends are slimmer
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
ROLL_MODULE = (-(WEB[1] - 7.0 - DRUM_L / 2), -16.0, 136.0)       # hip roll's module from the hip's centre, output to the rear
# The thigh's arm lies on the pitch module's output. It meets hip roll's outer
# crank and rod before the end of the extension; outside the rods it would clear
# them and cut 12 mm into the wrist of an arm hanging straight down.
PITCH_ARM, PITCH_ARM_W = (DRUM_L / 2, DRUM_L / 2 + 12.0), 25.0      # y from, to; half its width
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

BOX, CYL = "box", "cyl"


def tilt():
    """Angle of the hip's rods from the vertical, rad, positive inward."""
    return math.atan2(-ROLL_MODULE[1], ROLL_MODULE[2])


def hip_parts():
    """name, carried by, shape. A box is (lo, hi, turn about x in rad); a cylinder
    (axis 0..2, from, to, radius, centre in the other two)."""
    x0, x1 = LAYER, HIP_X
    t = tilt()
    return [
        ("rear bearing", "pelvis", CYL, (0, -x1, -x0, HIP_R, (0.0, 0.0))),
        ("front bearing", "pelvis", CYL, (0, x0, x1, HIP_R, (0.0, 0.0))),
        ("rear bracket", "pelvis", BOX, ((-x1, -19.0, 0.0), (-x0, 19.0, PELVIS_Z), t)),
        ("front bracket", "pelvis", BOX, ((x0, -KEEL[0], -HALF), (x1, 0.0, HALF), 0.0)),
        ("keel", "pelvis", BOX, ((-x1, -KEEL[1], -HIP_R), (x1, -KEEL[0], PELVIS_Z), 0.0)),
        ("front plate", "roll link", BOX, ((WEB[0], -53.5, -35.0), (WEB[1], 39.0, 35.0), 0.0)),
        ("rear plate", "roll link", BOX, ((-WEB[1], -53.5, -35.0), (-WEB[0], 39.0, 35.0), 0.0)),
        ("crank plate", "roll link", BOX, ((-WEB[1], -ARM - EYE_D / 2, -EYE_D / 2), (-WEB[0], ARM + EYE_D / 2, EYE_D / 2), t - math.radians(ROLL_MID))),
        ("inner plate", "roll link", BOX, ((-WEB[0], -53.5, -45.0), (WEB[0], -45.5, 45.0), 0.0)),
        ("arm head", "thigh", CYL, (1, PITCH_ARM[0], PITCH_ARM[1], 30.0, (0.0, 0.0))),
        ("arm", "thigh", BOX, ((-PITCH_ARM_W, PITCH_ARM[0], -R0 - 20.0), (PITCH_ARM_W, PITCH_ARM[1], 0.0), 0.0)),
        ("bridge", "thigh", BOX, ((-PITCH_ARM_W, 31.0, -R0 - 20.0), (PITCH_ARM_W, PITCH_ARM[0], -R0), 0.0)),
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
    a, b = DRUM_BODY
    fixed = [(n, k, d) for n, by, k, d in hip_parts() if by == "pelvis"]
    fixed += [("roll module", CYL, (0, ROLL_MODULE[0] - b, ROLL_MODULE[0] - a, DRUM_R, ROLL_MODULE[1:]))]
    moving = [(n, k, d) for n, by, k, d in hip_parts() if by == "roll link"] + [("pitch module", CYL, (1, a, b, DRUM_R, (0.0, 0.0)))]
    best, two = (1e9, ""), (1e9, "")
    for rho in rolls:
        for n, k, d in moving:
            p = _surface(np, k, d) @ _roll(np, rho).T
            for m, kk, dd in fixed:
                if n.endswith("plate") and n != "inner plate" and m in ("rear bearing", "front bearing", "rear bracket", "front bracket"):
                    continue
                v = (float(_sd(np, p, kk, dd).min()), "%s / %s at %d" % (n, m, rho))
                if n == "pitch module" and m == "roll module":
                    two = min(two, v)
                else:
                    best = min(best, v)
        for m, kk, dd in fixed[:-1]:
            best = min(best, (_rods(np, _surface(np, kk, dd), rho), "rods / %s at %d" % (m, rho)))
    return two, best


def hip_travel(rolls=(-30, -20, -10, 0, 10, 20, 30, 45), flex=120.0, ext=90.0, step=2.5):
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
    in nor out, the hip does not flex to 120 deg or extend past a person's 30."""
    two, (gap, pair) = roll_gap()
    print("  the thigh passes hip roll's bearings from %.1f mm below the hip" % R0)
    print("  least gap at the roll link %.1f mm, %s; between the two modules %.1f, %s" % (gap, pair, two[0], two[1]))
    t = hip_travel()
    for r, (f, e) in t.items():
        print("    hip roll %4d deg: flexion %5.1f, extension %4.1f   %s" % (r, f[0], e[0], "; ".join(x for x in (f[1], e[1]) if x)))
    good = gap >= GAP - 0.05 and two[0] > 0 and t[0][0][0] >= 120.0 and t[0][1][0] >= 30.0
    if not good:
        print("MISMATCH hip roll's bearings: a gap under %.0f mm, or the hip stopped at zero roll" % GAP)
    return 0 if good else 1


def main():
    import pathlib
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "electrical"))
    import actuator_sizing as asz
    peak = lambda n: asz.MODULE_CATALOGUE[asz.JOINT_MODULE[n]][2]
    for what, name, (a, b) in (("hip roll", HIP, hip_load(asz.REF_MASS, peak("hip_pitch"))), ("ankle pitch", ANKLE, ankle_load(asz.REF_MASS, peak("ankle_roll")))):
        print("  %-12s SKF %-6s ground %.2f kN + module's torque %.2f = %.2f kN, rated %.2f static, %.1f times" % (what, name, a, b, a + b, BEARINGS[name][3], BEARINGS[name][3] / (a + b)))
    kn = sum(hip_load(asz.REF_MASS, peak("hip_pitch")))
    print("  bending, solid bars, static: front bracket %.0f MPa at the keel, the thigh's arm %.0f at the pitch module's %.0f Nm"
          % (bar_stress(kn * KEEL[0], 2 * HALF, HIP_X - LAYER), bar_stress(peak("hip_pitch"), 2 * PITCH_ARM_W, PITCH_ARM[1] - PITCH_ARM[0]), peak("hip_pitch")))
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
