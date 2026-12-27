#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs-v0, the root version of the GEMs body, declared here and generated as a
MuJoCo model.

The skeleton is every version's (hardware/kinematics.md, through
hardware/sim-model/generate_urdf.py). What GEMs-v0 asks of its joints, and
their modules, are in hardware/electrical/actuator_sizing.py; its pack, cover
and fixed mass in scripts/gems_budget.py. Here are what the fixed mass is made
of, where every mass sits (the places of the modules, the cells, the computers and
the fans from the frame, hardware/mechanical/frame/frame.csv), and the model.

    python3 hardware/simulation/body.py          # write gems-v0.xml
    python3 hardware/simulation/body.py --check  # audit, write nothing

Python 3, standard library only. Running the model needs MuJoCo: simulate.py.
"""
import argparse
import csv
import math
import pathlib
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "gems-v0.xml"


for _p in ("scripts", "hardware/electrical", "hardware/sim-model"):
    sys.path.insert(0, str(ROOT / _p))
import actuator_sizing as asz  # noqa: E402
import gems_budget as gb  # noqa: E402
import generate_urdf as gu  # noqa: E402

AT = gb.point("v0")
PAYLOAD_KG, HUG_KG, BAG_KG = asz.PAYLOAD_KG, asz.HUG_KG, asz.BAG_KG
F_STR, FIXED_KG, P_W_PER_KG = gb.F_STR, AT["fixed"], gb.P_REF
COVER_KG = gb.armour_mass(AT["coverage"], AT["areal"])      # a 1.8 mm plastic cover
CELLS_S, CELLS_P = gb.PACK_SERIES, AT["parallel"]

# The fixed mass. The first rows are figures of hardware/bom/README.md; those
# marked (a) are allowances.
FIXED = [
    # (what, kg, where: link or rule)
    ("cameras, depth sensor, interface; (a) the rest of the head", 1.20, "head"),
    ("hands, two Linker Hand O6 without what their touch sensors add", 0.74, "hands"),
    ("force sensors of the feet, 2 x 190 g", 0.38, "feet"),
    ("(a) joint locks, 14", 2.40, "locks"),
    ("impact protectors", 1.10, "segments"),
    ("fans, nine of 110 g", 0.99, "fans"),
    ("(a) ducts and heat sinks", 0.51, "torso"),        # 0.73 before the calves' two fans; the trunk's cover is its duct
    ("router 0.45, real-time computer 0.20", 0.65, "router, real-time PC"),
    ("contactor 0.19, two relays 0.09, CAN bridges 0.075: two of the five in the pelvis, three in the chest", 0.355, "contactor, relays, CAN bridges"),
    ("compute module and carrier 0.45, its heat sink 0.17, BMS 0.21, converters 0.23, IMU 0.01, (a) OBC, boards, fuse, the converters' heat sinks", 2.235, "torso"),
    ("(a) harness, foam, hand mounts, fasteners", 4.74, "segments"),
]

# Rotor inertia, kg mm2: ENCOS manual V3.13. SEmotor's sheet gives none, so
# trunk roll holds the figure of the ENCOS motor nearest its size (assumed); so
# does wrist pitch, whose maker, DAMIAO, gives none either.
ROTOR = {"EC-A4310-P2-36": 19.0, "EC-A4315-P2-36": 25.0, "EC-A10020-P1-12": 485.0,
         "EC-A10020-P2-24": 477.0, "EC-A3814-H14-107": 3.0, "SEAF70A16NG02": 62.0, "DM-J4340-2EC": 19.0}
DAMPING = 0.5           # Nm s/rad at the output; no maker publishes one (assumed)
# What a module's reducer and bearings keep of its torque, Nm at the output. No
# maker publishes it: read from the tables of measured torque against phase
# current in ENCOS's manual V3.13, as the torque the current's straight part
# promises less the torque measured. SEmotor's sheet has no such table, so trunk
# roll holds the largest share of peak found among the others, 4.5% (assumed).
# DAMIAO has none: wrist pitch holds the EC-A4310-P2-36's, as below (assumed).
LOSS = {"EC-A4310-P2-36": 0.9, "EC-A4315-P2-36": 1.1, "EC-A10020-P1-12": 3.3,
        "EC-A10020-P2-24": 10.7, "EC-A3814-H14-107": 4.4, "SEAF70A16NG02": 4.7, "DM-J4340-2EC": 0.9}
# What a module takes from the bus: at rest, W against Nm at the output, seven rows of the table of stalls in ENCOS's
# manual V3.13, and beyond its last with the square of the torque; turning, its output besides and this share of it.
# hardware/electrical 6h. SEmotor states neither, so trunk roll has the figures of the EC-A4315-P2-36 (assumed).
STALL_W = {
    "EC-A4310-P2-36": ((0, 0.8, 6.9, 14.2, 20.8, 27.6, 34.9, 41.6), (1.0, 1.0, 7.4, 30.7, 78.2, 116.2, 242.9, 464.2), 1.69),
    "EC-A4315-P2-36": ((0, 0.5, 10.7, 21.6, 33.6, 44.2, 56.1, 67.2), (2.4, 2.4, 12.5, 42.7, 105.6, 182.9, 418.6, 721.9), 0.21),
    "EC-A10020-P1-12": ((0, 1.0, 25.1, 47.2, 75.3, 98.3, 123.6, 146.0), (2.9, 2.9, 28.8, 93.6, 200.6, 379.7, 714.2, 1199.0), 0.17),
    "EC-A10020-P2-24": ((0, 1.2, 41.8, 79.7, 125.1, 159.9, 200.4, 242.4), (3.8, 3.8, 31.2, 81.1, 193.0, 306.2, 483.8, 805.9), 0.25),
    "EC-A3814-H14-107": ((0, 0.1, 7.5, 15.7, 23.2, 30.8, 38.1, 46.4), (1.4, 1.4, 5.3, 15.8, 36.0, 71.0, 129.6, 173.8), 0.85),
}
STALL_W["SEAF70A16NG02"] = STALL_W["EC-A4315-P2-36"]
STALL_W["DM-J4340-2EC"] = STALL_W["EC-A4310-P2-36"]
# The joints that a lock holds with the motors off (spec 03.2, locks.py)
LOCKED = ("trunk_pitch", "trunk_roll", "hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")
LOCK_SMALL = 0.05       # kg, of the locks' allowance: each of the five at hip yaw, ankle roll and trunk roll; the nine large ones share the rest
SOLE_FRICTION = 0.8     # dry rubber on a floor (assumed)

# The frame's links, as the URDF calls them.
FRAME_LINK = {"pelvis": "pelvis", "waist_roll": "waist", "waist_pitch": "trunk_pitch_link", "torso": "torso", "neck": "neck_yaw_link", "head": "head",
              "hip_roll": "hip_roll_link", "hip_pitch": "hip_pitch_link", "thigh": "thigh", "shank": "shank", "ankle": "ankle_pitch_link", "foot": "foot",
              "shoulder": "shoulder_pitch_link", "arm_roll": "shoulder_roll_link", "upper_arm": "upper_arm", "forearm": "forearm",
              "wrist_yaw": "wrist_yaw_link", "wrist_pitch": "wrist_pitch_link", "hand": "hand"}


def base(joint):
    return joint[2:] if joint[:2] in ("l_", "r_") else joint


def module_kg():
    return sum(n * asz.module(j)[5] for j, n, _, _ in asz.JOINTS)


PACK_KG = AT["cells_kg"]
PACK_WH = AT["pack_kwh"] * 1000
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


def drawn_parts(off):
    """The frame's modules, locks, cells, computers, sensors and fans, both sides: name, category,
    link, centre in the link's frame, size, all in m."""
    stand = sum(gu.SEG[k]["h"] for k in ("pelvis", "thigh", "shank", "foot"))
    out = []
    with open(ROOT / "hardware/mechanical/frame/frame.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["kind"] not in ("module", "lock", "pack", "box", "fan", "sensor"):
                continue
            size = [float(v) / 1000 for v in r["size_mm"].replace(" dia", "").split(" x ")]
            x, y, z = (float(r[k]) / 1000 for k in ("x_mm", "y_mm", "z_mm"))
            for p, s in ((("l_", 1), ("r_", -1)) if r["side"] == "each" else (("", 1),)):
                link = FRAME_LINK[r["link"]] if r["link"] == "pelvis" or not p or r["part"] == "shoulder pitch" else p + FRAME_LINK[r["link"]]
                out.append((p + r["part"], r["kind"], link, tuple(a - b for a, b in zip((x, s * y, z - stand), off[link])), size, r["type"]))
    return out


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
    frac.update({k: trunk * x for k, x in gu.trunk_shares().items()})
    total = sum(frac[s] for s in drawn.values())
    area = sum(seg_area(s) for s in drawn.values())
    by_rule = {}
    for what, kg, where in FIXED:
        by_rule[where] = by_rule.get(where, 0.0) + kg
    for link, seg in drawn.items():
        kind, size = seg_shape(seg)
        c = gu.seg_centre(seg)
        share = frac[seg] / total
        out.append((link, "structure", F_STR * BODY_KG * share, c, kind, size))
        out.append((link, "cover", COVER_KG * seg_area(seg) / area, c, kind, size))
        out.append((link, "protectors, harness", by_rule["segments"] * share, c, kind, size))
    out.append(("head", "sensors", by_rule["head"], gu.seg_centre("head"), *seg_shape("head")))
    for p in ("l_", "r_"):
        out.append((p + "hand", "hand", by_rule["hands"] / 2, gu.seg_centre("hand"), *seg_shape("hand")))
    out.append(("torso", "compute, power boards", by_rule["torso"], (0.03, 0.0, 0.14), "box", (0.15, 0.12, 0.16)))

    # what the frame shows in its place: the pack in the chest and the thighs, the fans, the computers
    frame = drawn_parts(off)
    cells = sum(int(t.split()[0]) for _, kind, _, _, _, t in frame if kind == "pack")
    if cells != CELLS_S * CELLS_P:
        raise SystemExit("frame.csv holds %d cells, the pack %d" % (cells, CELLS_S * CELLS_P))
    fans = sum(kind == "fan" for _, kind, *_ in frame)
    for name, kind, link, c, size, t in frame:
        if kind == "pack":
            out.append((link, "pack", PACK_KG * int(t.split()[0]) / cells, c, "box", size))
        elif kind == "fan":
            out.append((link, "fan", by_rule["fans"] / fans, c, "box", size))
        for what, kg in {"router": 0.45, "real-time PC": 0.20, "contactor": 0.19, "relay, charging": 0.045, "relay, pre-charge": 0.045,
                         "CAN bridges, pelvis, ": 0.015, "CAN bridges, chest, ": 0.015}.items():
            if name == what or (what.endswith(", ") and name.startswith(what)):
                out.append((link, name, kg, c, "box", size) if len(size) == 3 else (link, name, kg, c, "cyl", (size[0] / 2, size[1], 0)))      # the contactor, lying along x

        if name.endswith("foot force sensor"):
            out.append((link, "force sensor", by_rule["feet"] / 2, c, "cyl", (size[0] / 2, size[1], 2)))

    # the modules and the allowance for the fourteen locks, on the link that holds the housing
    dims = {}
    axes = {j.get("name"): [abs(int(v)) for v in j.find("axis").get("xyz").split()].index(1) for j in robot.findall("joint")}
    for name, kind, link, c, size, model in frame:
        if kind == "module":
            joint = name.replace(" ", "_")
            row = asz.module(base(joint))
            if row[1] != model:
                raise SystemExit("frame.csv has %s at %s, the sizing %s" % (model, joint, row[1]))
            out.append((link, joint, row[5], c, "cyl", (size[0] / 2, size[1], axes[joint])))
            dims[joint] = row
    locks = [f for f in frame if f[1] == "lock"]
    if {base(n[:-5].replace(" ", "_")) for n, *_ in locks} != set(LOCKED):
        raise SystemExit("frame.csv has locks at %s" % sorted(n for n, *_ in locks))
    for name, _, link, c, size, _ in locks:
        joint = name[:-5].replace(" ", "_")
        small = dims[joint][5] < 1.0     # a brake adds 0.02 to 0.15 kg to a module of 52 to 70 mm, 0.19 to 0.82 to one of 110 to 120 (hardware/mechanical 2)
        out.append((link, name, LOCK_SMALL if small else (by_rule["locks"] - 5 * LOCK_SMALL) / 9, c, "cyl", (size[0] / 2, size[1], axes[joint])))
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

    mj = ET.Element("mujoco", model="gems-v0")
    mj.append(ET.Comment(" Generated by hardware/simulation/body.py. Do not hand-edit. "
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
            je = ET.SubElement(el, "joint", name=name, type="hinge", axis=j.find("axis").get("xyz"),
                               range=f(float(lim.get("lower")), float(lim.get("upper"))), damping=f(DAMPING))
            if row:                      # rotor seen at the joint
                je.set("armature", f(ROTOR[row[1]] * 1e-6 * row[8] ** 2))
                je.set("frictionloss", f(LOSS[row[1]]))
        if link in by_link:
            m, c, t = lump(by_link[link])
        else:
            m, c, t = gu.DUMMY_MASS, (0, 0, 0), [gu.DUMMY_INERTIA] * 3 + [0, 0, 0]
        ET.SubElement(el, "inertial", pos=f(*c), mass=f(m), fullinertia=f(*t))
        seg = link[2:] if link[:2] in ("l_", "r_") else link
        if seg in gu.SEG:
            s = gu.SEG[seg]
            g = ET.SubElement(el, "geom", name=link, pos=f(*gu.seg_centre(seg)), rgba=f(*gu.colour(link, seg), 1),
                              friction=f(SOLE_FRICTION, 0.005, 0.0001), contype="2", conaffinity="3", group="1")
            if s["kind"] == "box":
                g.set("type", "box")
                g.set("size", f(s["d"] / 2, s["w"] / 2, s["h"] / 2))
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
            ET.SubElement(el, "site", name="imu", pos=f(*next(c for n, _, _, c, *_ in drawn_parts(offsets(robot)) if n == "IMU")), size="0.01")
        if seg == "foot":
            ET.SubElement(el, "site", name=link + "_sole", pos=f(gu.seg_centre("foot")[0], 0, -gu.SEG["foot"]["h"]), size="0.01")
            ET.SubElement(el, "site", name=link + "_pad", type="box", pos=f(gu.seg_centre("foot")[0], 0, -gu.SEG["foot"]["h"]), rgba="0 0 0 0",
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
        peak = asz.module(base(name))[2]
        ET.SubElement(act, "motor", name=name, joint=name, gear="1", ctrlrange=f(-peak, peak))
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
        ("coupled joints", len(mj.find("equality")), 0, len(mj.find("equality")) == 0),
        ("modules hold", bad or "all", "all", not bad),
        ("  and 5% heavier", over or "all", "all", not over),
        ("skeleton", all(c[3] for c in gu.audit(robot, round(BODY_KG, 4))), True, all(c[3] for c in gu.audit(robot, BODY_KG))),
    ], limit


def main(argv=None):
    ap = argparse.ArgumentParser(description="GEMs-v0")
    ap.add_argument("--check", action="store_true", help="audit, and hold gems-v0.xml to the declaration; write nothing")
    a = ap.parse_args(argv)
    mj, items = generate()
    text = "\n".join(l for l in minidom.parseString(ET.tostring(mj)).toprettyxml(indent="  ").split("\n") if l.strip()) + "\n"
    checks, limit = audit(mj, items)
    if a.check:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        checks.append(("gems-v0.xml current", same, True, same))
    print("GEMs-v0")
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
