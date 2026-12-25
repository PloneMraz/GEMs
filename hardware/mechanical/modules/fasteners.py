#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The screws and pins at each bought module's faces, against its peak torque:
plan M-3, D-18.

    python3 hardware/mechanical/modules/fasteners.py

A bolted face passes torque by the friction its screws press out of it. Where
that is less than the module's peak, the rest has to go through pins. The holes
are generate_modules.py's, read off the makers' drawings; the peaks are
actuator_sizing.py's.

The preload is VDI 2230's: 90% of the yield strength under tension and the
thread's torsion together, friction 0.12 in the thread. MU between the faces is
an assumption, and nothing is taken off for settling, for the spread of a torque
wrench, or for what the makers' threads bear, which they do not state.
"""

from __future__ import annotations

import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "electrical"))
import generate_modules as gm  # noqa: E402

MU, MU_THREAD = 0.15, 0.12
PITCH = {3: 0.5, 4: 0.7, 5: 0.8}            # mm, coarse thread
YIELD = {"10.9": 940.0, "12.9": 1100.0}     # MPa
CLASS = "12.9"                              # chosen, plan D-18
# Holes the drawings give a diameter, not a thread, by module: (face, diameter).
# Read as pin holes: they are held to 0.01 mm, and the manual names the like
# holes in the EC-A3814's front face so (销孔).
PLAIN = {"EC-A10020-P2-24": ("out", 6.0, 5.0), "EC-A4315-P2-36": ("out", 4.0, 3.0), "EC-A4310-P2-36": ("out", 4.0, 3.0), "DM-J4340-2EC": ("out", 4.0, 3.0),
         "EC-A3814-H14-107": ("out", 4.0, 4.3)}


def preload(d, grade=CLASS):
    """Newtons in one screw of diameter d mm."""
    p = PITCH[d]
    d2, d3 = d - 0.6495 * p, d - 1.2269 * p
    d0 = (d2 + d3) / 2
    twist = 1.5 * d2 / d0 * (p / (math.pi * d2) + 1.155 * MU_THREAD)
    return 0.9 * YIELD[grade] * math.pi / 4 * d0 ** 2 / math.sqrt(1 + 3 * twist ** 2)


def screws(model):
    """[(face, count, M, circle mm)] of a module's threaded holes."""
    return [(f, n, int(d), pcd) for f, n, pcd, d, depth, _ in gm.MODULES[model]["holes"] if PLAIN.get(model) != (f, d, depth)]


def pins(model):
    """(count, diameter, depth, circle) of the output's pin holes, or None."""
    for f, n, pcd, d, depth, _ in gm.MODULES[model]["holes"]:
        if PLAIN.get(model) == (f, d, depth):
            return n, d, depth, pcd
    return None


def share(face, peak, grade=CLASS):
    """Of the peak torque, Nm, what friction under one face's screws holds."""
    _, n, d, pcd = face
    return MU * n * preload(d, grade) * pcd / 2000 / peak


def main():
    import actuator_sizing as sz
    models = {}
    for joint in sz.JOINT_MODULE:
        maker, model, peak = sz.module(joint)[:3]
        models.setdefault((model, peak), []).append(joint)
    print("Preload, class %s: %s" % (CLASS, ", ".join("M%d %.1f kN" % (d, preload(d) / 1000) for d in PITCH)))
    for (model, peak), joints in models.items():
        print("\n%s, %g Nm: %s" % (model, peak, ", ".join(j.replace("_", " ") for j in joints)))
        if not gm.MODULES[model]["holes"]:
            print("  no holes printed on its sheet")
            continue
        for face in screws(model):
            s = share(face, peak)
            print("  %-5s %2d x M%d on %5.1f mm: friction holds %3.0f%% (%.0f%% in class 10.9)%s" % (
                face + (100 * s, 100 * share(face, peak, "10.9"), "" if s >= 1 else "  short")))
        p = pins(model)
        if p:
            n, d, depth, pcd = p
            left = max(0.0, 1 - min(share(f, peak) for f in screws(model) if f[0] == "out"))
            for what, torque in (("the rest", left * peak), ("all of it", peak)):
                force = torque / (n * pcd / 2000)
                print("  pins  %d x %g mm, %g deep, on %g mm: %s is %.2f kN each, %.0f MPa in shear, %.0f on the hole" % (
                    n, d, depth, pcd, what, force / 1000, force / (math.pi / 4 * d * d), force / (d * depth)))


if __name__ == "__main__":
    main()
