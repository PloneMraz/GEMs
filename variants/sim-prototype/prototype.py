#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The simulation prototype: a lower-spec variant of the GEMs body, declared here
and generated as a MuJoCo model.

The skeleton is the reference body's (hardware/kinematics.md, through
hardware/sim-model/generate_urdf.py) and so are the modules' figures
(hardware/electrical/actuator_sizing.py) and places
(hardware/mechanical/modules/layout.csv). What differs is declared below.

    python3 variants/sim-prototype/prototype.py          # write gems-sim.xml
    python3 variants/sim-prototype/prototype.py --check  # audit, write nothing

Python 3, standard library only. Running the model needs MuJoCo: simulate.py.
"""
import argparse
import csv
import importlib.util
import math
import pathlib
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "gems-sim.xml"


def _load(name, rel):
    """A private copy of a repository module: changing it here changes nothing there."""
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s)
    sys.path.insert(0, str((ROOT / rel).parent))
    try:
        s.loader.exec_module(m)
    finally:
        sys.path.pop(0)
    return m


gu = _load("proto_urdf", "hardware/sim-model/generate_urdf.py")
asz = _load("proto_sizing", "hardware/electrical/actuator_sizing.py")

# -- what the variant asks for (Plone, 2026-12-24) --------------------------
# No heavy lifting, no fire, no stab or ballistic armour; the body lives in a
# simulated world. Every figure here is a choice, not a source.
PAYLOAD_KG, PAYLOAD_ROLL_KG = 5.0, 3.7      # one hand at full reach; abducted, in the reference's 15:11 ratio
HUG_KG = 10.0                               # two hands, against the chest
SHOULDER_YAW_NM = 30.0                      # the forearm level and turned out with 5 kg asks 21
# Walking only. The per-kilogram peaks are those actuator_sizing.py records as
# held before running at 2.5 m/s entered the sizing on 2026-11-23.
WALK_ONLY = {"hip_roll": 1.23, "knee": 1.77, "ankle_pitch": 1.40}
MIN_RPM = {"knee": 89.8, "ankle_pitch": 35.0}   # balance recovery; walking

# Modules: the reference set, but for three joints that carry less. All are in
# the reference's catalogue, so nothing new has to be read or drawn.
CHANGED = {"knee": "EC-A10020-P2-24", "ankle_pitch": "EC-A10020-P2-24", "trunk_yaw": "EC-A4315-P2-36"}

F_STR = 0.30                                # structure over body, spec 02.2, unchanged
COVER_KG = 1.60 * 0.65 * 2.1                # a 2 mm plastic cover (1.05 g/cm3) over the area the armour held
CELLS_S, CELLS_P, CELL_KG, CELL_WH = 12, 4, 0.102, 40.26    # Amprius SA03, as the reference; four in parallel, not five
P_W_PER_KG = 12.0

# The fixed mass, 15 kg: the bottom of spec 02.5's band. The first rows are
# figures of hardware/bom/README.md; those marked (a) are allowances.
FIXED = [
    # (what, kg, where: link or rule)
    ("cameras, thermal camera, LiDAR, interface; (a) the rest of the head", 1.20, "head"),
    ("hands, Inspire RH56E2 class", 1.58, "hands"),
    ("joint torque sensors, 31 x 110 g", 3.41, "modules"),
    ("impact protectors", 1.10, "segments"),
    ("textile", 0.32, "segments"),
    ("fans 0.90, (a) ducts and heat sinks", 1.50, "torso"),
    ("compute 0.31, BMS 0.21, one DC-DC 0.11, (a) boards, radios, IMU, storage", 2.50, "torso"),
    ("(a) harness, foam, fasteners", 3.39, "segments"),
]
FIXED_KG = 15.0

# Rotor inertia, kg mm2: ENCOS manual V3.13. SEmotor's sheet gives none, so
# trunk roll holds the figure of the ENCOS motor nearest its size (assumed).
ROTOR = {"EC-A4315-P2-36": 25.0, "EC-A8116-P1-18": 189.0, "EC-A10020-P1-12": 485.0,
         "EC-A10020-P2-24": 477.0, "EC-A3814-H14-107": 3.0, "SEAF70A16NG02": 62.0}
DAMPING = 0.5           # Nm s/rad at the output; no maker publishes one (assumed)
SOLE_FRICTION = 0.8     # dry rubber on a floor (assumed)
TRUNK_SEGMENTS = 3
IMU_AT = (0.0, 0.0, 0.10)   # in the chest, as the BOM's GEM-13030; the place is a choice


# The skeleton draws the trunk as one box 320 mm wide, which the hanging upper
# arms (inner face at 137.5 mm) would stand inside. Where the arms hang, the
# variant's trunk is narrower; its mass and inertia keep the skeleton's box.
WAIST_W = 0.25
NARROW = ("spine_lumbar", "spine_thoracic")


def configure():
    """Put the variant's demands into the private copy of the sizing."""
    asz.PAYLOAD_KG, asz.PAYLOAD_ROLL_KG, asz.HUG_KG = PAYLOAD_KG, PAYLOAD_ROLL_KG, HUG_KG
    asz.SQUATS = [(0.0, 30.0, 300.0), (HUG_KG, 10.0, 30.0)]
    rows = []
    for n, c, basis, v in asz.JOINTS:
        if n in ("shoulder_pitch", "elbow"):
            v = (v[0], PAYLOAD_KG)
        elif n == "shoulder_roll":
            v = (v[0], PAYLOAD_ROLL_KG)
        elif n == "shoulder_yaw":
            v = SHOULDER_YAW_NM
        rows.append((n, c, basis, WALK_ONLY.get(n, v)))
    asz.JOINTS = rows
    asz.JOINT_MODULE.update(CHANGED)
    asz.RUN_RMS.clear()
    asz.MIN_RPM.clear()
    asz.MIN_RPM.update(MIN_RPM)


configure()


def base(joint):
    return joint[2:] if joint[:2] in ("l_", "r_") else joint


def module_kg():
    return sum(n * asz.module(j)[5] for j, n, _, _ in asz.JOINTS)


PACK_KG = CELLS_S * CELLS_P * CELL_KG
PACK_WH = CELLS_S * CELLS_P * CELL_WH
BODY_KG = (COVER_KG + FIXED_KG + PACK_KG + module_kg()) / (1.0 - F_STR)
ENDURANCE_H = PACK_WH / (P_W_PER_KG * BODY_KG)


# -- masses in place --------------------------------------------------------
def offsets(robot):
    """Zero-pose origin of every link in the pelvis frame, m."""
    off = {"pelvis": (0.0, 0.0, 0.0)}
    for j in robot.findall("joint"):
        o = gu._xyz(j.find("origin"))
        off[j.find("child").get("link")] = tuple(a + b for a, b in zip(off[j.find("parent").get("link")], o))
    return off


def solid(kind, size, m):
    """Diagonal inertia of a solid about its own centre. box: full x, y, z;
    cyl: radius, length, axis index."""
    if kind == "box":
        x, y, z = size
        return [m * (y * y + z * z) / 12, m * (x * x + z * z) / 12, m * (x * x + y * y) / 12]
    r, h, ax = size
    i = [m * (3 * r * r + h * h) / 12] * 3
    i[ax] = m * r * r / 2
    return i


def seg_shape(seg):
    s = gu.SEG[seg]
    return ("box", (s["d"], s["w"], s["h"])) if s["kind"] == "box" else ("cyl", (s["r"], s["h"], 2))


def seg_area(seg):
    s = gu.SEG[seg]
    if s["kind"] == "cyl":
        return 2 * math.pi * s["r"] * s["h"]
    return 2 * (s["w"] + s["d"]) * s["h"]


def parts():
    """Every mass of the body: (link, name, kg, centre in the link frame m, shape, size)."""
    robot = gu.build(BODY_KG)
    off = offsets(robot)
    out = []
    drawn = {l.get("name"): (l.get("name")[2:] if l.get("name")[:2] in ("l_", "r_") else l.get("name"))
             for l in robot.findall("link") if l.find("visual") is not None}
    frac = dict(gu.MASS_FRAC)
    trunk = frac.pop("torso")
    for k in gu.TRUNK:
        frac[k] = trunk * gu.SEG[k]["h"] / gu.TRUNK_HEIGHT
    total = sum(frac[s] for s in drawn.values())
    area = sum(seg_area(s) for s in drawn.values())
    by_rule = {}
    for what, kg, where in FIXED:
        by_rule[where] = by_rule.get(where, 0.0) + kg
    for link, seg in drawn.items():
        kind, size = seg_shape(seg)
        c = (0.0, 0.0, gu.seg_centre_z(seg))
        share = frac[seg] / total
        out.append((link, "structure", F_STR * BODY_KG * share, c, kind, size))
        out.append((link, "cover", COVER_KG * seg_area(seg) / area, c, kind, size))
        out.append((link, "protectors, textile, harness", by_rule["segments"] * share, c, kind, size))
    out.append(("head", "sensors", by_rule["head"], (0.0, 0.0, gu.seg_centre_z("head")), *seg_shape("head")))
    for p in ("l_", "r_"):
        out.append((p + "hand", "hand", by_rule["hands"] / 2, (0.0, 0.0, gu.seg_centre_z("hand")), *seg_shape("hand")))
    out.append(("torso", "compute, power boards, fans", by_rule["torso"], (0.03, 0.0, 0.08), "box", (0.08, 0.20, 0.14)))

    # the pack where the reference holds it: two thirds in the upper back
    boxes = {}
    with open(ROOT / "hardware/mechanical/modules/pack.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            boxes.setdefault(r["box"], []).append([float(r[k]) / 1000 for k in ("x_mm", "y_mm", "z_mm")])
    for box, link, share, size in (("upper", "torso", 2 / 3, (0.06, 0.22, 0.14)), ("lower", "spine_thoracic", 1 / 3, (0.06, 0.16, 0.10))):
        c = [sum(x[k] for x in boxes[box]) / len(boxes[box]) for k in range(3)]
        out.append((link, "pack", PACK_KG * share, tuple(a - b for a, b in zip(c, off[link])), "box", size))

    # the modules, each with its torque sensor, on the link that holds its housing
    sensor = by_rule["modules"] / 31
    dims = {}
    with open(ROOT / "hardware/mechanical/modules/layout.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            row = asz.module(base(r["joint"]))
            d, h = (float(v) / 1000 for v in row[6].split("x"))
            axis = [abs(int(float(r["output_" + a]))) for a in "xyz"].index(1)
            c = tuple(float(r[k]) / 1000 - o for k, o in zip(("x_mm", "y_mm", "z_mm"), off[r["housing_link"]]))
            out.append((r["housing_link"], r["joint"], row[5] + sensor, c, "cyl", (d / 2, h, axis)))
            dims[r["joint"]] = row
    return robot, out, dims


def lump(items):
    """Mass, centre and inertia (ixx iyy izz ixy ixz iyz) of a link's parts."""
    m = sum(i[2] for i in items)
    c = [sum(i[2] * i[3][k] for i in items) / m for k in range(3)]
    t = [0.0] * 6
    for _, _, kg, p, kind, size in items:
        i = solid(kind, size, kg)
        x, y, z = (p[k] - c[k] for k in range(3))
        t[0] += i[0] + kg * (y * y + z * z)
        t[1] += i[1] + kg * (x * x + z * z)
        t[2] += i[2] + kg * (x * x + y * y)
        t[3] -= kg * x * y
        t[4] -= kg * x * z
        t[5] -= kg * y * z
    return m, c, t


# -- the model --------------------------------------------------------------
def f(*v):
    return " ".join("%.6g" % x for x in v)


def generate():
    robot, items, dims = parts()
    by_link = {}
    for i in items:
        by_link.setdefault(i[0], []).append(i)
    joints = {j.find("child").get("link"): j for j in robot.findall("joint")}
    kids = {}
    for j in robot.findall("joint"):
        kids.setdefault(j.find("parent").get("link"), []).append(j.find("child").get("link"))

    mj = ET.Element("mujoco", model="gems-sim-prototype")
    mj.append(ET.Comment(" Generated by variants/sim-prototype/prototype.py. Do not hand-edit. "
                         "A paper design: masses are parts' figures and allowances, structure is an estimate. "))
    ET.SubElement(mj, "compiler", angle="radian", autolimits="true")
    ET.SubElement(mj, "option", timestep="0.001", integrator="implicitfast", cone="elliptic", impratio="10")
    v = ET.SubElement(mj, "visual")
    ET.SubElement(v, "global", offwidth="1280", offheight="960")
    ET.SubElement(v, "headlight", ambient="0.55 0.55 0.55", diffuse="0.5 0.5 0.5")
    a = ET.SubElement(mj, "asset")
    ET.SubElement(a, "texture", name="grid", type="2d", builtin="checker", rgb1="0.82 0.84 0.86", rgb2="0.74 0.76 0.79", width="256", height="256")
    ET.SubElement(a, "texture", name="sky", type="skybox", builtin="gradient", rgb1="0.93 0.95 0.97", rgb2="0.70 0.76 0.82", width="64", height="64")
    ET.SubElement(a, "material", name="floor", texture="grid", texrepeat="20 20", reflectance="0")
    w = ET.SubElement(mj, "worldbody")
    ET.SubElement(w, "light", type="directional", pos="1 -2 4", dir="-0.2 0.4 -1", diffuse="0.45 0.45 0.45", castshadow="true")
    ET.SubElement(w, "geom", name="floor", type="plane", size="20 20 0.1", material="floor",
                  friction=f(SOLE_FRICTION, 0.005, 0.0001), contype="1", conaffinity="2")
    stand = gu.SEG["pelvis"]["h"] + gu.SEG["thigh"]["h"] + gu.SEG["shank"]["h"] + gu.SEG["foot"]["h"]

    def add(parent_el, link):
        el = ET.SubElement(parent_el, "body", name=link)
        if link == "pelvis":
            el.set("pos", f(0, 0, stand))
            ET.SubElement(el, "freejoint", name="root")
        else:
            j = joints[link]
            el.set("pos", f(*gu._xyz(j.find("origin"))))
            lim, name = j.find("limit"), j.get("name")
            row = asz.module(base(name)) if j.find("mimic") is None else None
            k = TRUNK_SEGMENTS if name in dims and name.startswith("trunk") else 1
            je = ET.SubElement(el, "joint", name=name, type="hinge", axis=j.find("axis").get("xyz"),
                               range=f(float(lim.get("lower")), float(lim.get("upper"))), damping=f(DAMPING * k * k))
            if row:                      # rotor seen at the joint; a coupled trunk axis turns three segments
                je.set("armature", f(ROTOR[row[1]] * 1e-6 * row[8] ** 2 * k * k))
        if link in by_link:
            m, c, t = lump(by_link[link])
        else:
            m, c, t = gu.DUMMY_MASS, (0, 0, 0), [gu.DUMMY_INERTIA] * 3 + [0, 0, 0]
        ET.SubElement(el, "inertial", pos=f(*c), mass=f(m), fullinertia=f(*t))
        seg = link[2:] if link[:2] in ("l_", "r_") else link
        if seg in gu.SEG:
            s = gu.SEG[seg]
            g = ET.SubElement(el, "geom", name=link, pos=f(0, 0, gu.seg_centre_z(seg)), rgba=f(*gu.colour(link, seg), 1),
                              friction=f(SOLE_FRICTION, 0.005, 0.0001), contype="2", conaffinity="3", group="1")
            if s["kind"] == "box":
                g.set("type", "box")
                g.set("size", f(s["d"] / 2, (WAIST_W if seg in NARROW else s["w"]) / 2, s["h"] / 2))
            else:
                g.set("type", "capsule")
                g.set("size", f(s["r"], max(s["h"] / 2 - s["r"], 0.01)))
        for _, name, _, c, kind, size in by_link.get(link, []):
            if name in dims:             # the module as drawn
                e = [0.0, 0.0, 0.0]
                e[size[2]] = size[1] / 2
                ET.SubElement(el, "geom", name="module_" + name, type="cylinder", size=f(size[0]),
                              fromto=f(*(a - b for a, b in zip(c, e)), *(a + b for a, b in zip(c, e))),
                              rgba="0.18 0.19 0.21 1", friction=f(SOLE_FRICTION, 0.005, 0.0001), contype="2", conaffinity="3", group="2")
        if link == "torso":
            ET.SubElement(el, "site", name="imu", pos=f(*IMU_AT), size="0.01")
        if seg == "foot":
            ET.SubElement(el, "site", name=link + "_sole", pos=f(0, 0, -gu.SEG["foot"]["h"]), size="0.01")
            ET.SubElement(el, "site", name=link + "_pad", type="box", pos=f(0, 0, -gu.SEG["foot"]["h"]), rgba="0 0 0 0",
                          size=f(gu.SEG["foot"]["d"] / 2 + 0.01, gu.SEG["foot"]["w"] / 2 + 0.01, 0.01))
        if seg == "hand":
            ET.SubElement(el, "site", name=link + "_grip", pos=f(0, 0, -asz.WRIST_TO_GRIP), size="0.01")
        for c in kids.get(link, []):
            add(el, c)

    add(w, "pelvis")
    con = ET.SubElement(mj, "contact")
    for one, two in neighbours(kids, {l for l in by_link}):
        ET.SubElement(con, "exclude", body1=one, body2=two)
    sen = ET.SubElement(mj, "sensor")
    ET.SubElement(sen, "gyro", name="gyro", site="imu")
    ET.SubElement(sen, "accelerometer", name="accel", site="imu")
    for p in ("l_", "r_"):
        ET.SubElement(sen, "touch", name=p + "sole_force", site=p + "foot_pad")
    eq = ET.SubElement(mj, "equality")
    act = ET.SubElement(mj, "actuator")
    for j in robot.findall("joint"):
        name, mim = j.get("name"), j.find("mimic")
        if mim is not None:
            ET.SubElement(eq, "joint", joint1=name, joint2=mim.get("joint"), polycoef="0 1 0 0 0", solref="0.004 1")
            continue
        k = TRUNK_SEGMENTS if name.startswith("trunk") else 1
        peak = asz.module(base(name))[2]
        ET.SubElement(act, "motor", name=name, joint=name, gear=f(k), ctrlrange=f(-peak, peak))
    return mj, items


def neighbours(kids, bodies):
    """Pairs of bodies that share a joint and so are never checked against each
    other: no drawn segment lies between them on the way from one to the other."""
    up = {c: p for p, cs in kids.items() for c in cs}
    drawn = lambda l: (l[2:] if l[:2] in ("l_", "r_") else l) in gu.SEG

    def line(l):
        out = [l]
        while out[-1] in up:
            out.append(up[out[-1]])
        return out
    names, out = sorted(bodies), []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            la, lb = line(a), line(b)
            top = next(x for x in la if x in lb)
            between = la[1:la.index(top) + 1] + lb[1:lb.index(top)] if a != top else lb[1:lb.index(top)]
            if b == top:
                between = la[1:la.index(top)]
            if not any(drawn(x) for x in between):
                out.append((a, b))
    return out


def audit(mj, items):
    robot = gu.build(BODY_KG)
    bad, limit = asz.module_check(BODY_KG)
    over, _ = asz.module_check(BODY_KG * (1 + asz.MARGIN))
    mass = sum(float(i.get("mass")) for i in mj.iter("inertial"))
    fixed = sum(kg for _, kg, _ in FIXED)
    return [
        ("body kg", round(mass, 1), round(BODY_KG, 1), abs(mass - BODY_KG) < 0.05),
        ("fixed mass kg", round(fixed, 2), FIXED_KG, abs(fixed - FIXED_KG) < 1e-6),
        ("actuated joints", len(mj.find("actuator")), 31, len(mj.find("actuator")) == 31),
        ("coupled trunk joints", len(mj.find("equality")), 6, len(mj.find("equality")) == 6),
        ("modules hold", bad or "all", "all", not bad),
        ("  and 5% heavier", over or "all", "all", not over),
        ("skeleton", all(c[3] for c in gu.audit(robot, round(BODY_KG, 4))), True, all(c[3] for c in gu.audit(robot, BODY_KG))),
    ], limit


def main(argv=None):
    ap = argparse.ArgumentParser(description="GEMs simulation prototype")
    ap.add_argument("--check", action="store_true", help="audit, and hold gems-sim.xml to the declaration; write nothing")
    a = ap.parse_args(argv)
    mj, items = generate()
    text = "\n".join(l for l in minidom.parseString(ET.tostring(mj)).toprettyxml(indent="  ").split("\n") if l.strip()) + "\n"
    checks, limit = audit(mj, items)
    if a.check:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        checks.append(("gems-sim.xml current", same, True, same))
    print("Simulation prototype")
    print("=" * 60)
    for name, kg in (("structure", F_STR * BODY_KG), ("modules", module_kg()), ("fixed", FIXED_KG), ("pack", PACK_KG), ("cover", COVER_KG), ("body", BODY_KG)):
        print("  %-10s %6.1f kg" % (name, kg))
    print("  pack %d cells, %.2f kWh, %.2f h at %.0f W/kg; the modules hold up to %.1f kg" % (CELLS_S * CELLS_P, PACK_WH / 1000, ENDURANCE_H, P_W_PER_KG, limit))
    for name, got, want, ok in checks:
        print("  %-24s %-10s expected %-10s %s" % (name, got, want, "ok" if ok else "MISMATCH"))
    if not all(c[3] for c in checks):
        return 1
    if not a.check:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print("Wrote %s" % OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
