#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The URDFs that show GEMs-v0 as it is drawn: gems.urdf's body with meshes to look at.

    python3 hardware/sim-model/generate_looks.py            # write gems-frame.urdf and meshes/frame/
    python3 hardware/sim-model/generate_looks.py --check    # build, audit, compare with the files, write nothing

Two looks are asked for (Plone, 2026-12-26): without the shell and with it.

  frame   every part of ../mechanical/frame/frame.py, the same solids as
          gems-frame.step: modules as their envelopes, plates as illustration
  shell   waits for the shell (plan M-8, ID-2); it will be a second entry of LOOKS

Masses, joints, limits and collision shapes are those of generate_urdf.py; only
<visual> differs, one STL file for each link and kind of part, in metres and in
the link's own axes. The cranks and rods that drive the hips' roll and the
ankles' pitch are links of a gram here, on joints that follow their master
through <mimic>: a crank turns with its joint, and a rod turns back on the crank
by as much, so it moves without turning. The loops of cable keep the shape they
have in the standing body.

The hands are the maker's own shape, the Linker Hand O6 (Apache-2.0, made light by
reduce_hand.py into meshes/hand/), on the joints of its maker's model, placed as
../simulation/hands.py attaches it: six driven joints a hand, and five more that
follow them. Their links weigh a gram each, since the hand's mass is in the hand's
link already. hand-shapes.json holds the hand's angles open, as a fist and round a
handle, by the simulation. Needs numpy.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import struct
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mechanical" / "frame")]
import frame as fr  # noqa: E402
import generate_urdf as gu  # noqa: E402

MM = 1e-3
BASE = fr.HIP[2] + 1000 * gu.seg_length("pelvis")       # the pelvis link's origin above the floor, mm
SAG = 0.1                                                # mm: how far a facet may cut into a round part
# the frame's links -> the URDF's; the rest have the same name, with _link where they carry no segment
LINK = {"waist_roll": "waist", "waist_pitch": "trunk_pitch_link", "neck": "neck_yaw_link", "shoulder": "shoulder_pitch_link", "arm_roll": "shoulder_roll_link", "ankle": "ankle_pitch_link"}
LINK.update({k: k + "_link" for k in ("hip_roll", "hip_pitch", "wrist_yaw", "wrist_pitch", "ankle_crank", "ankle_rod", "hip_crank", "hip_rod_a", "hip_rod_b")})
# kind of part: the kinds of frame.py in it, colour (linear, as in render_frame.py)
KINDS = {
    "module": (("module",), (.10, .115, .135)), "structure": (("plate",), (.62, .65, .69)), "bearing": (("bearing",), (.85, .87, .90)),
    "linkage": (("rod", "crank"), (.80, .42, .10)), "lock": (("lock",), (.72, .10, .08)), "pack": (("pack",), (.90, .55, .10)),
    "board": (("box",), (.05, .32, .24)), "fan": (("fan",), (.16, .30, .60)), "sensor": (("sensor",), (.45, .12, .40)),
    "antenna": (("antenna",), (.90, .75, .10)), "duct": (("duct",), (.35, .60, .75)), "cable": (("harness", "loop"), (.03, .03, .03)),
    "tray": (("tray",), (.55, .72, .82)), "pad": (("pad",), (.10, .50, .28)),
}
KIND = {c: k for k, (cats, _) in KINDS.items() for c in cats}
HAND = HERE.parent / "simulation" / "hand"                # the maker's model of the O6
MOUNT = 0.034                                            # m, the hand's face below the wrist's roll axis, as in ../simulation/hands.py
TIPS = {"thumb_cmc_yaw": 3.0, "thumb_cmc_pitch": 3.5}    # Nm, of the fingertips' force by the hand's manual, as there; a finger 2.7
HAND_COLOURS = {"blue": (59, 86, 135), "black": (28, 29, 32), "dark": (48, 51, 55), "grey": (102, 106, 110)}      # the maker's palette, sRGB
srgb = lambda v: 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055


# -- shapes: triangles in a part's own axes, seen from outside anticlockwise -----

def strip(a, b):
    """Triangles between two closed rings of as many points."""
    c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
    return np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])


def box(h, bore=None):
    x, y, z = h
    if bore is None:
        f = []
        for k in range(3):
            u, v = (k + 1) % 3, (k + 2) % 3
            for s in (-1, 1):
                q = np.zeros((4, 3))
                q[:, k] = s * h[k]
                q[:, u] = np.array([-1, 1, 1, -1]) * h[u]
                q[:, v] = np.array([-1, -1, 1, 1]) * h[v] * s
                f += [q[[0, 1, 2]], q[[0, 2, 3]]]
        return np.array(f)
    cx, cz, r = bore                                     # a hole along y
    corner = [math.atan2(b * z - cz, a * x - cx) for a in (-1, 1) for b in (-1, 1)]
    t = np.unique(np.concatenate([np.linspace(-math.pi, math.pi, 32, endpoint=False), corner]))
    c, s = np.cos(t), np.sin(t)
    with np.errstate(divide="ignore"):
        k = np.minimum(np.where(c > 0, (x - cx) / c, np.where(c < 0, (-x - cx) / c, np.inf)), np.where(s > 0, (z - cz) / s, np.where(s < 0, (-z - cz) / s, np.inf)))
    ring = lambda q, w: np.stack([cx + q * c, np.full(len(t), w), cz + q * s], 1)
    o0, o1, i0, i1 = ring(k, -y), ring(k, y), ring(r, -y), ring(r, y)
    return np.concatenate([strip(o1, o0), strip(i0, i1), strip(o0, i0), strip(i1, o1)])


def cylinder(r, h, ri):
    n = 4 * max(3, min(14, math.ceil(math.pi * math.sqrt(r / 2 / SAG) / 4)))
    a = np.arange(n) * 2 * math.pi / n
    ring = lambda q, w: np.stack([q * np.cos(a), q * np.sin(a), np.full(n, w)], 1)
    lo, hi = ring(r, -h), ring(r, h)
    if ri:
        ilo, ihi = ring(ri, -h), ring(ri, h)
        return np.concatenate([strip(lo, hi), strip(ihi, ilo), strip(hi, ihi), strip(ilo, lo)])
    fan = lambda g: np.stack([np.repeat(g[:1], n - 2, 0), g[1:-1], g[2:]], 1)
    return np.concatenate([strip(lo, hi), fan(hi), fan(lo[::-1])])


def volume(t):
    return float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)


def frame_parts():
    """Every solid of gems-frame.step in the standing body with its arms straight down: the part, triangles in mm above the floor."""
    body = fr.Body()
    out = []
    for p, (c, r), d in zip(body.parts, body.at({}), body.data):
        if p.get("end") or p["name"] == "hand":          # the hand's envelope: the hand itself is there instead
            continue
        s = d[2]
        if p["cat"] == "module":                         # the envelope, from end to end, as generate_frame.py has it
            od, l = fr.SIZE[p["typ"]]
            s = ("cyl", od / 2, l / 2, 0.0)
            c = c + r[:, 2] * (p["centre"][p["d"][0]] - (p["d"][1] + p["d"][2]) / 2)
        if s[0] == "box":
            h = p.get("hole")
            t = box(s[1], (h[0] - d[0][0], h[1] - d[0][2], h[2] / 2) if h else None)
        else:
            t = cylinder(*s[1:])
        t = t @ r.T + c
        out.append((p, t if np.linalg.det(r) > 0 else t[:, ::-1]))
    return body, out


# -- the robot --------------------------------------------------------------------

def linkages(robot):
    """The cranks and rods, as links that follow their joint."""
    joint = {j.get("name"): j for j in robot.findall("joint")}

    def follow(name, parent, xyz, master, sign):
        gu.add_dummy(robot, name + "_link")
        j = ET.SubElement(robot, "joint", name=name, type="revolute")
        ET.SubElement(j, "parent", link=parent)
        ET.SubElement(j, "child", link=name + "_link")
        ET.SubElement(j, "origin", xyz="%.6f %.6f %.6f" % tuple(v * MM + 0.0 for v in xyz), rpy="0 0 0")
        ET.SubElement(j, "axis", xyz=joint[master].find("axis").get("xyz"))
        m = joint[master].find("limit")
        ends = sorted(sign * float(m.get(k)) for k in ("lower", "upper"))
        ET.SubElement(j, "limit", lower="%.4f" % ends[0], upper="%.4f" % ends[1], effort=m.get("effort"), velocity=m.get("velocity"))
        ET.SubElement(j, "mimic", joint=master, multiplier="%d" % sign, offset="0")

    for p, s in (("l_", 1), ("r_", -1)):
        flip = lambda v: (v[0], s * v[1], v[2])
        x, z = fr.CALF_MODULE
        follow(p + "ankle_crank", p + "shank", (x, 0, z - fr.KNEE_Z), p + "ankle_pitch", 1)
        follow(p + "ankle_rod", p + "ankle_crank_link", flip(fr.RODS["ankle_rod"][4]), p + "ankle_pitch", -1)
        c = fr.SIDE["hip_crank"][2]
        follow(p + "hip_crank", "pelvis", flip((c[0], c[1], c[2] - BASE)), p + "hip_roll", 1)
        for r in ("hip_rod_a", "hip_rod_b"):
            follow(p + r, p + "hip_crank_link", flip(fr.RODS[r][4]), p + "hip_roll", -1)


def rpy(w, x, y, z):
    """A quaternion as the URDF's roll, pitch, yaw."""
    return math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)), math.asin(max(-1, min(1, 2 * (w * y - z * x)))), math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def hand(robot, side):
    """The O6 on one wrist, with its maker's names, joints and limits."""
    model = ET.parse(HAND / ("o6_%s.xml" % {"l": "left", "r": "right"}[side])).getroot()
    part = json.loads((HERE / "meshes" / "hand" / "parts.json").read_text(encoding="utf-8"))
    ratio = {}
    for e in model.find("equality").findall("joint"):    # joint1 = ratio x joint2
        c = [float(v) for v in e.get("polycoef").split()]
        assert not any(c[:1] + c[2:]), e.get("joint1")
        ratio[e.get("joint1")] = (e.get("joint2"), c[1])

    def hang(b, parent, xyz, turn):
        name, j = b.get("name"), b.find("joint")
        gu.add_dummy(robot, name)
        link = robot.findall("link")[-1]
        for colour, file in part[name].items():
            v = ET.SubElement(link, "visual")
            ET.SubElement(v, "origin", xyz="0 0 0", rpy="0 0 0")
            ET.SubElement(ET.SubElement(v, "geometry"), "mesh", filename="meshes/hand/" + file)
            ET.SubElement(ET.SubElement(v, "material", name="hand_" + colour), "color", rgba="%.3f %.3f %.3f 1" % tuple(c / 255 for c in HAND_COLOURS[colour]))
        out = ET.SubElement(robot, "joint", name=name + "_mount" if j is None else j.get("name"), type="fixed" if j is None else "revolute")
        ET.SubElement(out, "parent", link=parent)
        ET.SubElement(out, "child", link=name)
        ET.SubElement(out, "origin", xyz=xyz, rpy="%.6f %.6f %.6f" % tuple(v + 0.0 for v in turn))
        if j is not None:
            ET.SubElement(out, "axis", xyz="%d %d %d" % tuple(float(v) for v in j.get("axis").split()))
            lo, hi = j.get("range").split()
            master, k = ratio.get(j.get("name"), (None, 1.0))
            ET.SubElement(out, "limit", lower=lo, upper=hi, effort="%.1f" % (0 if master else TIPS.get(j.get("name")[3:], 2.7)), velocity="%.2f" % k)
            if master:
                ET.SubElement(out, "mimic", joint=master, multiplier="%g" % k, offset="0")
        for c in b.findall("body"):
            hang(c, name, c.get("pos"), rpy(*(float(v) for v in c.get("quat").split())))

    # fingers down, the palm toward the body
    hang(model.find("worldbody").find("body"), side + "_hand", "0 0 %g" % -MOUNT, (math.pi, 0, -math.pi / 2 if side == "l" else math.pi / 2))


def poses(robot, q):
    """Link -> 4x4 in metres, the pelvis at the origin; q in radians by the driven joints' names."""
    out = {"pelvis": np.eye(4)}
    for j in robot.findall("joint"):
        m = j.find("mimic")
        a = q.get(j.get("name"), 0.0) if m is None else float(m.get("multiplier")) * q.get(m.get("joint"), 0.0)
        t = np.eye(4)
        for axis, turn in zip(np.eye(3)[::-1], [float(v) for v in j.find("origin").get("rpy").split()][::-1]):
            t[:3, :3] = t[:3, :3] @ np.array(gu._rot([float(v) for v in axis], turn))
        if a:
            t[:3, :3] = t[:3, :3] @ np.array(gu._rot([float(v) for v in j.find("axis").get("xyz").split()], a))
        t[:3, 3] = gu._xyz(j.find("origin"))
        out[j.find("child").get("link")] = out[j.find("parent").get("link")] @ t
    return out


def urdf_link(p):
    k = LINK.get(p["link"], p["link"])
    return ("%s_%s" % (p["side"], k)) if p["link"] in fr.SIDE or p["link"] in fr.RODS else k


def dress(look, parts):
    """The robot with one look's meshes as its <visual>: the robot, and the files."""
    robot = gu.build(gu.REF_MASS)
    robot[0].text = (" Generated by hardware/sim-model/generate_looks.py. Do not hand-edit. The body of gems.urdf - its joints, limits, masses and collision "
                     "shapes - with meshes of %s to look at. " % LOOKS[look][1])
    linkages(robot)
    zero = poses(robot, {})
    group = {}
    for p, t in parts:
        o = zero[urdf_link(p)][:3, 3]
        group.setdefault((urdf_link(p), KIND[p["cat"]]), []).append((t - (0, 0, BASE)) * MM - o)
    files = {}
    for link in robot.findall("link"):
        for v in link.findall("visual"):
            link.remove(v)
        at = [c.tag for c in link].index("inertial") + 1
        for k in KINDS:
            if (link.get("name"), k) not in group:
                continue
            name = "meshes/%s/%s-%s.stl" % (look, link.get("name"), k)
            files[name] = np.concatenate(group[link.get("name"), k])
            v = ET.Element("visual")
            ET.SubElement(v, "origin", xyz="0 0 0", rpy="0 0 0")
            ET.SubElement(ET.SubElement(v, "geometry"), "mesh", filename=name)
            m = ET.SubElement(v, "material", name=k)
            ET.SubElement(m, "color", rgba="%.3f %.3f %.3f 1" % tuple(map(srgb, KINDS[k][1])))
            link.insert(at, v)
            at += 1
    for side in "lr":
        hand(robot, side)
    return robot, files


def stl(t):
    t = t.astype("<f4")
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    a = np.zeros(len(t), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    a["n"], a["v"] = n, t
    return b"GEMs-v0, Huynh Mai Phuc (Plone Mraz), CERN-OHL-S-2.0".ljust(80) + struct.pack("<I", len(t)) + a.tobytes()


def audit(robot, files, body, parts):
    plain = gu.build(gu.REF_MASS)
    bare = lambda r: {e.get("name"): [ET.tostring(c) for c in e if c.tag != "visual"] for e in r if e.tag in ("link", "joint")}
    a, b = bare(plain), bare(robot)
    driven = [j for j in robot.findall("joint") if j.find("mimic") is None]
    fingers = [j for j in driven if j.get("name")[1:3] == "h_" and j.get("type") == "revolute"]
    driven = [j for j in driven if j.get("type") == "revolute" and j not in fingers]
    out = [("driven joints of the body", len(driven), 31, len(driven) == 31), ("and of the two hands", len(fingers), 12, len(fingers) == 12), ("same body as gems.urdf", all(b.get(k) == v for k, v in a.items()), True, all(b.get(k) == v for k, v in a.items())),
           ("solids besides the hands", len(parts), 2095, len(parts) == 2095)]
    shown = {m.get("filename") for m in robot.iter("mesh")} - set(files)
    kept = {"meshes/hand/" + f.name for f in (HERE / "meshes" / "hand").glob("*.stl")}
    out.append(("the hands' own files", len(kept), len(shown), shown == kept))
    n = sum(len(t) for t in files.values())
    out.append(("triangles in the files", n, sum(len(t) for _, t in parts), n == sum(len(t) for _, t in parts)))
    bad = sum(volume(t - t.mean((0, 1))) <= 0 for _, t in parts)
    out.append(("solids inside out", bad, 0, not bad))
    # every part where the frame puts it, in postures drawn at random over the whole travel of all joints
    rng, worst = np.random.default_rng(1), 0.0
    zero, at0 = poses(robot, {}), body.at({})
    for _ in range(40):
        ql, qr, q = {}, {}, {}
        for j in driven:
            n, lim = j.get("name"), j.find("limit")
            v = q[n] = rng.uniform(float(lim.get("lower")), float(lim.get("upper")))
            v = math.degrees(v)
            if n[:2] == "r_":
                qr[n[2:]] = v if j.find("axis").get("xyz") == gu.Y else -v
            else:
                ql[n[2:] if n[:2] == "l_" else n] = v
        now = poses(robot, q)
        for p, (c0, r0), (c, r) in zip(body.parts, at0, body.at(ql, qr)):
            m = now[urdf_link(p)] @ np.linalg.inv(zero[urdf_link(p)])
            c0 = (c0 - (0, 0, BASE)) * MM
            worst = max(worst, np.abs(m[:3, :3] @ c0 + m[:3, 3] - (c - (0, 0, BASE)) * MM).max() * 1000, np.abs(m[:3, :3] @ r0 - r).max() * 100)
    out.append(("off the frame, 40 postures", "%.3f mm" % worst, "0.05 mm", worst <= 0.05))
    return out


LOOKS = {"frame": (frame_parts, "every part inside it, without the shell")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true", help="build and compare, write nothing")
    a = ap.parse_args()
    rc = 0
    for look, (source, _) in LOOKS.items():
        body, parts = source()
        robot, files = dress(look, parts)
        print("gems-%s.urdf" % look)
        for name, got, want, ok in audit(robot, files, body, parts):
            print("  %-28s %-10s expected %-10s %s" % (name, got, want, "ok" if ok else "MISMATCH"))
            rc |= not ok
        if rc:
            return 1
        xml = "\n".join(x for x in minidom.parseString(ET.tostring(robot)).toprettyxml(indent="  ").split("\n") if x.strip()) + "\n"
        new = {"gems-%s.urdf" % look: xml.encode(), **{k: stl(t) for k, t in files.items()}}
        there = {str(f.relative_to(HERE)) for f in (HERE / "meshes" / look).glob("*.stl")}
        stale = there - set(new)
        if a.check:
            old = [k for k, v in new.items() if not (HERE / k).exists() or (HERE / k).read_bytes() != v]
            for k in old + sorted(stale):
                print("MISMATCH %s is out of date - run generate_looks.py" % k)
            rc |= bool(old or stale)
            continue
        (HERE / "meshes" / look).mkdir(parents=True, exist_ok=True)
        for k, v in new.items():
            (HERE / k).write_bytes(v)
        for k in stale:
            (HERE / k).unlink()
        print("Wrote gems-%s.urdf and %d meshes, %.1f MB" % (look, len(files), sum(map(len, new.values())) / 1e6))
    if a.check and not rc:
        print("Checked; nothing written.")
    return int(rc)


if __name__ == "__main__":
    sys.exit(main())
