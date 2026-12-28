#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Generate the bills of materials of every version of the body, and check them.

    python3 hardware/bom/build_bom.py            # write GEMs-v0's here, GEMs-v1's in versions/v1/bom/
    python3 hardware/bom/build_bom.py --check    # verify, write nothing

Three files carry the BOM, in the form hardware teams use:

  parts.csv   item master — one row per internal part number    GENERATED
  ebom.csv    product structure — parent, find number, child, qty GENERATED
  avl.csv     approved manufacturer list — who makes a part, at    HAND-KEPT
              what price, read from which page on which date

The structure is generated from the declared kinematics and the joint torque
table in hardware/electrical/actuator_sizing.py, so that a change to the joint
list cannot leave the BOM behind. Sourcing and prices are facts about the world,
not about the design, so they are kept by hand in avl.csv and never generated.

The versions share one item master of part numbers and one avl.csv. A part
that a version raises has a number of its own; one number is one part in every
version, though what is required of it may differ. An assembly keeps its number
and has each version's contents. The check holds the versions to that.

A blank is a record: it says a value has not been verified. The check refuses
half-claims — a price without its date and page, a selected part without a
manufacturer part number — because a number nobody can trace is worse than a
blank.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "electrical"))
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from gems_budget import F_STR, armour_mass, point, sizing, skin_area  # noqa: E402

PART_FIELDS = ["part_number", "rev", "description", "category", "make_buy",
               "uom", "unit_mass_kg", "mass_basis", "maturity", "design_level",
               "lifecycle", "spec_ref", "requirement", "notes"]
EBOM_FIELDS = ["parent", "find_no", "child", "qty", "qty_basis", "ref_des",
               "notes"]
AVL_FIELDS = ["part_number", "rank", "status", "manufacturer", "mpn",
              "supplier", "supplier_pn", "source_url", "unit_price", "currency",
              "price_qty", "price_date", "price_url", "notes"]

CATEGORIES = {"ASSY", "MFG", "OTS", "PCBA", "CABLE", "MATL", "SW", "CONS"}
# OPEN: nothing that can be bought meets the requirement, and by CLAUDE.md §2
# the gap is recorded, not filled with an in-house design.
MAKE_BUY = {"MAKE", "BUY", "OPEN"}
MATURITY = {"TM", "LAB"}
STATUS = {"SELECTED", "CANDIDATE"}
# UPG: an upgrade past GEMs-v1 (versions/upgrades.md). Kept in GEMs-v1's item
# master so the record survives, never placed in the structure: no version
# reserves a place for it (2026-11-22).
LIFECYCLE = {"CONCEPT", "UPG"}

# The module of each joint is declared at the joint (spec 02.6, 2026-11-23),
# held in actuator_sizing.py JOINT_MODULE: its mass is the maker's sheet's, and
# it is ranked first in avl.csv with the alternates. Only the leg and trunk
# density, derived from those modules, is quoted for a joint not yet sized.
SKIN_M2, FINE_CM2 = skin_area(point("v1")["height"]), 500    # GEMs-v1's skin area, and the fine region of GEMs-v1's spec 05.2
ORDINARY_CM2 = round(SKIN_M2 * 1e4 - FINE_CM2)
CELL_AH = 11.6             # what D-4 reckons the pack's current with (hardware/electrical 6n)
# One number is one part in every version: where a joint's module, or the parts
# of its axis (OWN_PARTS), differ between the versions, GEMs-v1's have the
# number 10 higher.
RAISE = 10
# Masses read for the rank-1 candidate of a part (hardware/bom/README.md, "The
# fixed mass, bottom-up", 2026-11-23): (kg, basis). Only a figure the maker or a
# seller states for that part; comparables stay in the README, not here.
SOURCED_MASS = {
    "GEM-11020": ("0.007", "e-con Systems See3CAM_130E, maker's page: 7 g, board only"),
    "GEM-11041": ("0.164", "Orbbec Gemini 335Lg, maker's page: 164 g"),
    "GEM-11080": ("0.045", "Dayton Audio CE40-4, maker's page as excerpted by search: 0.1 lb"),
    "GEM-11100": ("0.045", "Connect Tech JCB022 datasheet: 45 g, board only"),
    "GEM-13030": ("0.0089", "Xsens MTi-630 leaflet: 8.9 g"),
    "GEM-16040": ("0.19", "Sunrise Instruments M3564F, maker's catalogue: 0.19 kg, without its board"),
    "GEM-17040": ("0.19", "Sunrise Instruments M3564F, maker's catalogue: 0.19 kg, without its board"),
    "GEM-14940": ("0.37", "Linker Hand O6 manual V1.2: 370 g; what its touch sensors add is not stated"),
    "GEM-13152": ("0.045", "Omron G9EJ-1-E data sheet J195-E1-06: about 45 g"),
    "GEM-13195": ("0.13", "own reckoning from the drawn plates in aluminium, screws not counted"),
    "GEM-13196": ("0.010", "own reckoning from the drawn plates in aluminium, screws not counted"),
    "GEM-13197": ("0.055", "own reckoning from the drawn bars in copper, 35 g, bracket in aluminium and plate and spacers in glass-fibre laminate, studs and nuts not counted"),
    "GEM-13211": ("0.168", "ATS-NVP-3739-C1-R0, maker's table at a distributor: 168 g"),
    "GEM-13220": ("0.136", "Connect Tech AGX302, maker's page: 136 g, board only"),
    "GEM-13230": ("0.20", "AAEON UP Squared Pro 7000 datasheet, 2024-12-31: 0.20 kg net"),
    "GEM-13240": ("0.009", "Transcend MTE712P datasheet: 9 g"),
    "GEM-13270": ("0.0149", "ENCOS manual V3.13, EtherCAT to CAN module: 14.9 g"),
    "GEM-13120": ("0.21", "Orion Jr 2 specification: 7.6 oz, BMS only"),
    "GEM-13151": ("0.19", "Altran ALEV100 datasheet, rev. K: 0.19 kg"),
    "GEM-13161": ("0.080", "Murata MPQ0125V3NBMC datasheet: 80 g, without its heat sink"),
    "GEM-13162": ("0.114", "Gaptec 200QBW4_2.25 datasheet: 114 g with its maker's heat sink"),
    "GEM-13158": ("0.004", "Matek CAN-L4-BM, a dealer's page: 4 g"),
    "GEM-13163": ("0.0023", "Pololu D24V22F5, maker's page as excerpted by search: 2.3 g"),
    "GEM-13311": ("0.452", "Teltonika RUTC50 datasheet v1.33: 452 g, without its antennas"),
    "GEM-13312": ("0.0019", "Taoglas FXUB85 datasheet: 1.9 g, without its cable"),
    "GEM-13313": ("0.008", "Taoglas FXP523 datasheet: 8 g"),
    "GEM-13190": ("0.015", "Rosenberger C003-B1 datasheet: 15 g, connector only, without its wires"),
    "GEM-31010": ("2.4", "Delta-Q IC650 specification sheet 720-0011: 2.4 kg"),
    "GEM-13210": ("0.31", "NVIDIA Jetson T5000: a retailer's listed item weight; NVIDIA's datasheet DS-11945 states none"),
}

# -- joint table: stable index -> part-number block. Never renumber. -------
#    idx, joint, reducer class, placement
JOINTS = [
    (1, "hip_pitch", "cycloidal or planetary", "leg"), (2, "hip_roll", "cycloidal or planetary", "leg"),
    (3, "hip_yaw", "cycloidal or planetary", "leg"), (4, "knee", "cycloidal or planetary", "leg"),
    (5, "ankle_pitch", "unassigned", "leg"), (6, "ankle_roll", "unassigned", "leg"),
    (7, "trunk_pitch", "unassigned", "torso"), (8, "trunk_yaw", "unassigned", "torso"),
    (9, "shoulder_pitch", "planetary", "arm"), (10, "shoulder_roll", "planetary", "arm"),
    (11, "shoulder_yaw", "planetary", "arm"), (12, "elbow", "planetary", "arm"),
    (13, "wrist_yaw", "harmonic, or planetary in GEMs-v0", "arm"), (14, "wrist_pitch", "harmonic, or planetary in GEMs-v0", "arm"),
    (15, "wrist_roll", "harmonic, or planetary in GEMs-v0", "arm"), (16, "neck_yaw", "harmonic", "neck"),
    (17, "neck_pitch", "harmonic", "neck"),
    (18, "trunk_roll", "unassigned", "torso"),     # lateral bend, D-9
]
# A joint is a bought actuator module — motor, reducer, encoders and drive
# board are the manufacturer's (CLAUDE.md §2, 2026-11-05) — and what joins it
# to the body. Offsets 1-5 and 7 belonged to the in-house module withdrawn
# from D-2 and are not reused.
MODULE_CHILDREN = [
    # offset, description, category, make/buy, spec_ref
    (10, "Actuator module (motor, reducer, encoders, drive board)", "OTS", "BUY",
     "plan D-2; hardware/electrical 2"),
    (6, "Joint torque sensor", "OTS", "BUY", "spec 05.3; spec 06.6"),
    (8, "Adapter, module to structure, 7075-T6", "MFG", "MAKE", "hardware/mechanical 1"),
    (9, "Fastener set", "OTS", "BUY", "plan M-3"),
]
# Joints whose module stands off its axis and drives it by 1:1 rods: what the
# linkage adds, how many rods, the load each carries, the rod end, its mass and
# the rod with it screwed in; and the bearings an axis needs of its own, there
# and where the module's bearing is rated below the load: how many, their load,
# and the mass of the one it was checked with. The hip's are both versions'
# (hardware/mechanical/modules, bearings.py), and so is GEMs-v1's ankle; the rest
# of GEMs-v0's are in hardware/mechanical/frame (frame.py).
# Both reckon with running's ground force, which GEMs-v0, walking, does not reach.
SA8, SA10 = ("SKF SA 8 C, 30 g each", 0.030), ("SKF SA 10 C, 53 g each", 0.053)
LINKED = {
    "v0": {"hip_roll": (2, 45, "1.13 kN each at 102 Nm, 1.43 at the ends of the travel, 4.62 at the module's 330 Nm", SA8, "M8, 78 mm", "13 mm across flats"),
           "ankle_pitch": (1, 41, "2.82 kN at 116 Nm, 3.69 at the ends of the travel; the module held to 285 Nm by firmware, for its 330 would put 10.5 kN there", SA10, "M10, 205 mm", "17 mm across flats")},
    "v1": {"hip_roll": (2, 45, "1.97 kN each at 177 Nm, 2.48 at the ends of the travel, 4.62 at the module's 330 Nm", SA8, "M8, 78 mm", "13 mm across flats"),
           "ankle_pitch": (2, 45, "2.35 kN each at 212 Nm, 3.06 at the ends of the travel, 4.63 at the module's 320 Nm", SA8, "M8, 140 mm", "13 mm across flats")}}
_HIP = {"hip_roll": ("2", "%s kN static each, one before and one behind the hip", "0.078", "SKF 6005"),
        "hip_pitch": ("1", "crossed-roller ring at the module's output: %s kN static equivalent, the ground's force and hip roll's peak torque", "0.35", "THK RB7013"),
        "hip_yaw": ("1", "crossed-roller ring under the module: %s kN static equivalent, the ground's force and 330 Nm across the axis", "0.3", "THK RB6013")}
AXIS_BEARING = {
    "v0": {**_HIP,
           "ankle_pitch": ("2", "%s kN static each, one on either side of the ankle: the ground, the rod and ankle roll's torque", "0.078", "SKF 6005"),
           "ankle_roll": ("1", "crossed-roller ring behind the module: %s kN static equivalent, the ground's force and ankle pitch's torque", "0.3", "THK RB6013"),
           "trunk_roll": ("2", "%s kN static each, before and behind the module: 45 kg above and trunk pitch's torque", "0.045", "SKF 61905"),
           "trunk_pitch": ("1", "beside the module, across the waist from its output", "0.045", "SKF 61905"),
           "trunk_yaw": ("1", "crossed-roller ring under the chest: %s kN static equivalent, trunk pitch's and roll's torque", "0.35", "THK RB7013"),
           "shoulder_roll": ("1", "%s kN static, behind the module: shoulder pitch's torque", "0.045", "SKF 61905"),
           "shoulder_yaw": ("1", "above the module", "0.045", "SKF 61905")},
    "v1": {**_HIP,
           "ankle_pitch": ("2", "%s kN static each, one on either side of the ankle", "0.045", "SKF 61905"),
           "ankle_roll": ("2", "%s kN static each, one before and one behind the module", "0.13", "SKF 6205")}}
OWN_PARTS = {(j, off) for off, t in ((11, LINKED), (12, LINKED), (16, LINKED), (13, AXIS_BEARING)) for j in t["v1"] if t["v1"][j] != t["v0"].get(j) and j not in _HIP}
# What keeps a joint's load off the bearing inside its module (bearings.py, joins).
JOINED = {"hip_pitch": ("Holding plate, module housing", "1.5 mm steel, on the housing's ten front M4, clamped in the joint's link by two tabs; 330 Nm; the module set within 0.015 mm of the joint's axis"),
          "hip_yaw": ("Coupling, two steel discs", "75 Nm; discs of 0.3 mm, 9 mm apart; 53 mm across, 14.5 long with the flange"),
          "ankle_roll": ("Coupling, two steel discs", "75 Nm; discs of 0.3 mm, 9 mm apart; 53 mm across, 14.5 long with the flange")}
# Pins that carry what friction under the output's screws does not (fasteners.py,
# plan D-18): GEMs-v0's, by the module at the joint. GEMs-v1's joints are not
# checked yet.
SCREW_NOTE = "ISO 4762 socket head cap screws, class 12.9 (plan D-18); lengths from the CAD; the module makers state no tightening torque"
LINK_CHILDREN = [
    (11, "Crank set, 1:1 linkage", "MFG", "MAKE"),
    (12, "Rod end pair, right- and left-hand, 1:1 linkage", "OTS", "BUY"),
    (16, "Rod, tapped right- and left-hand, 1:1 linkage", "OTS", "BUY"),
]

# Software carried as virtual part numbers: each image is a child of the board
# it is programmed into, so a shipped body records which image it carries.
# BUY: the manufacturer's image, configured and its version recorded.
SOFTWARE = [
    # pn, description, parent boards, spec_ref, make/buy
    ("GEM-40010", "Firmware image, actuator module (the manufacturer's)", "actuator modules", "plan F-3", "BUY"),
    ("GEM-40020", "Software image, real-time computer: Linux with a real-time kernel, Real-time Control Layer", "GEM-13230", "plan D-3, F-0 to F-11", "MAKE"),
    ("GEM-40030", "Firmware image, battery management (the manufacturer's)", "GEM-13120", "plan F-9", "BUY"),
    ("GEM-40040", "Firmware image, beacon radio", "GEM-13330", "plan F-12", "MAKE"),
    ("GEM-40050", "Firmware image, secure element", "GEM-13350", "plan F-11", "MAKE"),
    ("GEM-40060", "Firmware image, tactile readout", "GEM-18080", "plan F-1; UPG", "MAKE"),
    ("GEM-40070", "Firmware image, shell field driver", "GEM-18090", "plan F-13; UPG", "MAKE"),
    ("GEM-40080", "OS image, edge AI module", "GEM-13200", "spec 07.1", "MAKE"),
    ("GEM-40090", "GEMs software stack, edge AI module", "GEM-13200", "plan S-0 to S-10", "MAKE"),
    ("GEM-40100", "Kernel image, on-board computer", "GEM-13260", "spec 07.5; plan F-14", "MAKE"),
]

# Manufacturing-only items: in the MBOM, never in the EBOM. GEM-50020, reducer
# grease, left with the in-house module: a bought module comes sealed.
# GEMs-v0's cover has no layers to bond, so it has no GEM-50040; its thermal pad
# lies under the converters only, not in a bolted face that carries torque by
# friction (plan D-18).
CONSUMABLES = [
    ("GEM-50010", "Threadlocker, medium strength", "ML"),
    ("GEM-50030", "Thermal interface material", "G"),
    ("GEM-50040", "Adhesive, shell layer bonding", "ML"),
    ("GEM-50050", "Cable ties", "SET"),
    ("GEM-50060", "Shipping crate and packaging", "SET"),
    ("GEM-50070", "Heat-shrink tubing, adhesive-lined", "SET"),
]


UPG_PARENTS = {"GEM-18080", "GEM-18090"}


# Parts only one version has, among those listed in tables below.
ONLY_V1 = {"GEM-13221", "GEM-13020", "GEM-13021", "GEM-13022", "GEM-13023", "GEM-11021", "GEM-11030", "GEM-11040", "GEM-11050", "GEM-11060", "GEM-11070", "GEM-11081", "GEM-11090", "GEM-13140", "GEM-13150", "GEM-13160", "GEM-13170", "GEM-13250", "GEM-13310", "GEM-13320", "GEM-13340", "GEM-13350", "GEM-40050", "GEM-50040"}
ONLY_V0 = {"GEM-19050", "GEM-13262", "GEM-13122", "GEM-13157", "GEM-13158", "GEM-13159", "GEM-11020", "GEM-11041", "GEM-11051", "GEM-11080", "GEM-13151", "GEM-13152", "GEM-13153", "GEM-13154", "GEM-13155", "GEM-13156",
           "GEM-13161", "GEM-13162", "GEM-13163", "GEM-13164", "GEM-13165", "GEM-13166", "GEM-13167", "GEM-13168", "GEM-13169", "GEM-13171", "GEM-13172", "GEM-13180", "GEM-13181", "GEM-13182", "GEM-13190", "GEM-13195", "GEM-13196", "GEM-13197", "GEM-13198", "GEM-13211", "GEM-13311",
           "GEM-13312", "GEM-13313", "GEM-13314"}


def fasteners():
    """hardware/mechanical/modules/fasteners.py: screws and pins at the modules' faces."""
    sys.path.insert(0, str(HERE.parent / "mechanical" / "modules"))
    import fasteners as f
    return f


def screw_text(fast, model):
    """The screws that a module's threaded holes take."""
    faces = {"front": "front", "out": "output", "rear": "rear"}
    got = ["%s %d x M%d" % (faces[f], n, d) for f, n, d, _ in fast.screws(model)]
    return "the module's holes: " + "; ".join(got) if got else "the maker's sheet prints no holes"


def bearing_loads(sz, version):
    """kN by joint: hardware/mechanical/modules/bearings.py at the version's body
    and modules; for GEMs-v0 with what hardware/mechanical/frame/frame.py adds."""
    sys.path[:0] = [str(HERE.parent / "mechanical" / d) for d in ("modules", "frame")]
    import bearings
    kn = {what.replace(" ", "_"): x for what, _, _, x, _ in bearings.loads(sz, version)}
    if version == "v0":
        import frame
        kn.update({k: x for k, _, x, _, _ in frame.loads()})
    return {k: "%.2f" % x for k, x in kn.items()}


def module_pn(idx):
    return "GEM-2%02d00" % idx


class Bom:
    def __init__(self):
        self.parts = {}
        self.lines = []
        self._find = defaultdict(int)

    def part(self, pn, desc, cat, mb, uom="EA", mass="", basis="", mat="TM",
             level="L0", ref="", req="", notes="", life="CONCEPT"):
        assert pn not in self.parts, pn
        self.parts[pn] = dict(part_number=pn, rev="A", description=desc,
                              category=cat, make_buy=mb, uom=uom,
                              unit_mass_kg=mass, mass_basis=basis, maturity=mat,
                              design_level=level, lifecycle=life,
                              spec_ref=ref, requirement=req, notes=notes)
        return pn

    def use(self, parent, child, qty="1", basis="", ref_des="", notes=""):
        self._find[parent] += 10
        self.lines.append(dict(parent=parent, find_no=str(self._find[parent]),
                               child=child, qty=qty, qty_basis=basis,
                               ref_des=ref_des, notes=notes))


def build(version="v0"):
    """The item master and the structure of one version. `v1` marks what
    GEMs-v1 raises over the root."""
    b, v1 = Bom(), version == "v1"
    root, sz, at = sizing("v0"), sizing(version), point(version)
    mass = sz.REF_MASS
    torque = {name: t for name, _, t, _ in sz.torque_table(mass)}
    fast = fasteners()
    bearing = bearing_loads(sz, version)
    raises = [n for n in sz.JOINT_MODULE if sz.JOINT_MODULE[n] != root.JOINT_MODULE[n]]
    for pn, d, parent, ref, mb in SOFTWARE:
        upg = parent in UPG_PARENTS
        if not v1 and (upg or pn in ONLY_V1):
            continue
        b.part(pn, d, "SW", mb, uom="EA", level="L0", ref=ref,
               notes=("Upgrade path: the board it runs on is UPG (versions/upgrades.md)" if upg else
                      "Virtual part: version recorded at programming. Nothing built yet."),
               life="UPG" if upg else "CONCEPT")
    for pn, d, uom in CONSUMABLES:
        if not v1 and pn in ONLY_V1:
            continue
        b.part(pn, d, "CONS", "BUY", uom=uom, level="L0", ref="MBOM only")

    # -- joints: one part number per joint type, shared left/right ---------
    for idx, name, red, _ in JOINTS:
        nm = torque[name]
        pn = module_pn(idx)
        b.part(pn, "Joint assembly, %s" % name.replace("_", " "), "ASSY", "MAKE",
               level="L1", ref="hardware/kinematics.md 1")
        for off, desc, cat, mb, ref in MODULE_CHILDREN:
            if off == 6 and not v1:     # GEMs-v0 takes torque from the modules' current (plan D-17)
                continue
            cpn = "GEM-2%02d%02d" % (idx, off + RAISE * (off == 10 and name in raises))
            kw = {}
            if off == 10:
                n = ("reducer class per hardware/mechanical 2: %s" % red if red != "unassigned" else
                     "no reducer class assigned in hardware/mechanical 2")
                if "planetary" not in red:
                    n += "; conflicts with the planetary module family of hardware/electrical 2"
                mk, model, peak, cont, rpm, kg = sz.module(name)[:6]
                kw = dict(mass="%.3f" % kg,
                          basis="datasheet: %s %s" % (mk, model),
                          level="L2", req="%.0f Nm peak at %.1f kg of body (spec 02.6)" % (nm, mass),
                          notes=("D-2: %s %s declared at this joint (spec 02.6), %g/%g Nm peak/continuous, "
                                 "%g rpm at 48 V; alternates in avl.csv; not procured; " % (mk, model, peak, cont, rpm)) + n)
            if off == 9 and not v1:
                kw = dict(req=screw_text(fast, sz.module(name)[1]), notes=SCREW_NOTE)
            b.part(cpn, "%s, %s%s" % (desc, name.replace("_", " "), ", for GEMs-v1's loads" if off == 10 and name in raises else ""), cat, mb,
                   uom="SET" if off == 9 else "EA", ref=ref, **kw)
            b.use(pn, cpn)
            if off == 10:
                b.use(cpn, "GEM-40010")
        pins = None if v1 else fast.pins(sz.module(name)[1])
        if pins:
            n, d, depth, pcd = pins
            b.use(pn, b.part("GEM-2%02d15" % idx, "Dowel pin, output, %s" % name.replace("_", " "), "OTS", "BUY",
                             ref="plan D-18; hardware/mechanical/modules", level="L1",
                             req="ISO 8734, hardened steel, %g mm; %g mm deep in the module's output, on %g mm; carries what the screws' friction does not at %g Nm" % (d, depth, pcd, sz.module(name)[2]),
                             notes="length and fit from the CAD" + ("; the maker does not print how deep the holes are, %g mm is taken" % depth if "pin holes, which is not printed" in fast.gm.MODULES[sz.module(name)[1]]["scaled"] else "")), str(n))
        own = lambda off: "GEM-2%02d%02d" % (idx, off + RAISE * (v1 and (name, off) in OWN_PARTS))
        tail = "%s%s" % (name.replace("_", " "), ", for GEMs-v1's loads" if v1 and name not in _HIP else "")
        where = "hardware/mechanical/" + ("modules" if v1 or name in _HIP else "frame")
        for off, desc, cat, mb in LINK_CHILDREN if name in LINKED[version] else ():
            rods, arm, load, (end, end_kg), rod, flats = LINKED[version][name]
            kw = {11: dict(req="arm %d mm, a choice" % arm),
                  12: dict(req="rods: " + load, mass="%.3f" % (2 * end_kg), basis="datasheet: " + end),
                  16: dict(req="%s; the rods' load, %s" % (rod, own(12)),
                           notes="%s; mass not stated by the maker" % flats)}[off]
            b.use(pn, b.part(own(off), "%s, %s" % (desc, tail), cat, mb,
                             uom="EA" if off == 16 else "SET", ref=where, **kw), "1" if off == 11 else str(rods))
        if name in AXIS_BEARING[version]:
            q, load, kg, model = AXIS_BEARING[version][name]
            b.use(pn, b.part(own(13), "Bearing, joint axis, %s" % tail, "OTS", "BUY",
                             ref=where, req=load % bearing[name] if "%s" in load else load, mass=kg, basis="datasheet: " + model), q)
        if name in JOINED:
            what, need = JOINED[name]
            b.use(pn, b.part("GEM-2%02d14" % idx, "%s, %s" % (what, name.replace("_", " ")), "MFG", "MAKE",
                             ref="hardware/mechanical/modules", req=need))

    # -- structure and sub-assemblies --------------------------------------
    S = lambda pn, d: b.part(pn, d, "MFG", "MAKE", level="L2",
                             ref="hardware/mechanical 1",
                             req="CFRP long members, 7075-T6 at joints",
                             notes="Section sizing IMPL; structure allowance %.1f kg in total (gems_budget, f_str 0.30)" % (F_STR * mass))

    top = b.part("GEM-10000", "GEMs-v1 body (2 h with dock, 65% armour, 1.65 m)" if v1 else
                 "GEMs-v0 body (%d cells, charged by cable, %.2f m)" % (at["cells"], at["height"]),
                 "ASSY", "MAKE", level="L1", ref="spec 02.5; protocol/conformance-record.md",
                 req="%.1f kg derived body mass" % mass)

    head = b.part("GEM-11000", "Head assembly", "ASSY", "MAKE", level="L1", ref="plan M-9")
    b.use(top, head)
    b.use(head, S("GEM-11010", "Head structure"))
    for pn, d, q, ref, req, mat in [
        ("GEM-11020", "Reading camera, 4K 30 fps, autofocus", "1", "spec 05.3; plan D-12", "sharp from 0.1 m; at least 4.8 px/mm at 0.4 m", "TM"),
        ("GEM-11021", "Camera module, 4K 30 fps 12 bit, optical zoom, multispectral", "2", "spec 05.3", "stereo pair", "TM"),
        ("GEM-11030", "Thermal IR camera, 640x480 30 fps 16 bit", "1", "spec 05.3", "", "TM"),
        ("GEM-11040", "LiDAR / depth sensor, 300k points/s", "1", "spec 05.3", "", "TM"),
        ("GEM-11041", "Depth camera with colour image", "1", "spec 05.3; plan D-12", "300k points/s; colour 1280x800", "TM"),
        ("GEM-11050", "Microphone, array element", "16", "spec 05.3", "16 ch, 48 kHz, 24 bit", "TM"),
        ("GEM-11051", "Microphone array, 4 channels, with voice processor and loudspeaker amplifier", "1", "spec 05.3; plan D-12", "speech at 16 kHz, its direction, echo cancelled", "TM"),
        ("GEM-11060", "Electronic nose", "1", "spec 05.3", "5-30 ppb per compound, 5-10 s", "TM"),
        ("GEM-11070", "Taste analyser, lab-on-chip", "1", "spec 05.3", "batch-wise", "LAB"),
        ("GEM-11080", "Loudspeaker", "1", "spec 05.3; plan D-12", "voice; 4 ohm, 10 W", "TM"),
        ("GEM-11081", "Speaker and ultrasonic emitter", "1", "spec 05.3", "", "TM"),
        ("GEM-11090", "Micro facial and pupil actuator set", "1", "spec 05.3; kinematics 1.6", "", "LAB"),
    ]:
        if pn in (ONLY_V0 if v1 else ONLY_V1):
            continue
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(head, b.part(pn, d, "OTS", "BUY" if mat == "TM" else "OPEN", mass=m, basis=mb_,
                           uom="SET" if pn == "GEM-11090" else "EA",
                           mat=mat, level="L1", ref=ref, req=req), q)
    b.use(head, b.part("GEM-11100", "Head sensor interface set", "OTS", "BUY", uom="SET",
                       mass=SOURCED_MASS["GEM-11100"][0], basis=SOURCED_MASS["GEM-11100"][1],
                       level="L0", ref="plan E-6",
                       notes="bought interface boards for the head sensors: which, IMPL (plan E-6)" + ("" if v1 else
                             "; OPEN: that the depth camera runs through the candidate is not confirmed (plan D-20)")))

    neck = b.part("GEM-12000", "Neck assembly", "ASSY", "MAKE", level="L1", ref="hardware/kinematics.md 1")
    b.use(top, neck)
    b.use(neck, module_pn(16))
    b.use(neck, module_pn(17))

    torso = b.part("GEM-13000", "Torso assembly", "ASSY", "MAKE", level="L1", ref="plan M-2")
    b.use(top, torso)
    b.use(torso, S("GEM-13010", "Pelvis structure"))
    if v1:
        b.use(torso, S("GEM-13020", "Torso structure, upper thorax"))
        b.use(torso, S("GEM-13021", "Spine segment structure, lumbar"))
        b.use(torso, S("GEM-13022", "Spine segment structure, lower thoracic"))
        b.use(torso, b.part("GEM-13023", "Spine coupling mechanism, three axes over three segments",
                            "MFG", "MAKE", uom="SET", level="L1",
                            ref="hardware/kinematics.md 1.4; plan D-9",
                            notes="Gearing, cable or elastic continuum element: IMPL"))
    else:       # one waist joint and a rigid chest (plan D-23)
        b.use(torso, S("GEM-13024", "Waist structure, between trunk roll and trunk yaw"))
        b.use(torso, S("GEM-13025", "Chest structure"))
    b.use(torso, module_pn(8))
    b.use(torso, module_pn(7))
    b.use(torso, module_pn(18))
    m, mb_ = SOURCED_MASS["GEM-13030"]
    b.use(torso, b.part("GEM-13030", "IMU, torso", "OTS", "BUY", mass=m, basis=mb_, level="L1",
                        ref="spec 05.3; plan D-12", req="1 kHz"),
          *(("", "count IMPL; at least 1") if v1 else ("1",)))

    b.use(torso, b.part("GEM-13040", "Joint lock", "OTS", "BUY", level="L0", ref="spec 03.2; spec 07.8; hardware/mechanical 2",
                        req="closed without power" + ("" if v1 else "; at the joint, kneeling with each joint 1 deg off, up to 104 Nm (knee), 56 (hip pitch), 53 (trunk pitch), 39 or less elsewhere"),
                        notes="OPEN: no part chosen; it belongs inside the joint module, and the modules declared are not sold with one; three modules that are, as candidates in avl.csv; GEMs-v0's frame keeps 20 mm of length for each, assumed, and 12 at hip yaw"),
          *(("", "which joints: IMPL") if v1 else ("14", "trunk pitch and roll; hip pitch, roll and yaw, knee, ankle pitch and roll of each leg")))

    power = b.part("GEM-13100", "Power assembly", "ASSY", "MAKE", level="L1", ref="plan E-2")
    b.use(torso, power)
    stack = b.part("GEM-13110", "Cell stack", "ASSY", "MAKE", mass="%.1f" % at["cells_kg"],
                   basis="cells only: %d x 102 g, %.2f kWh (Amprius SA03)" % (at["cells"], at["pack_kwh"]),
                   level="L2", ref="spec 03.1; hardware/electrical 3", req="400-500 Wh/kg")
    b.use(power, stack)
    b.use(stack, b.part("GEM-13111", "Cell, durable tier", "OTS", "BUY", level="L2",
                        ref="spec 03.1; hardware/electrical 3", req="400-500 Wh/kg",
                        notes="SA03, 12 in series and %d in parallel (D-4, D-5%s)" % (at["parallel"], ", 2026-11-24" if v1 else "; 2026-12-24")),
          str(at["cells"]) if not v1 else "", "%d: 12 in series, %d in parallel" % (at["cells"], at["parallel"]))
    for pn, d, cat, ref, req, n in [
        ("GEM-13120", "Battery management system", "OTS", "plan E-2", "monitoring, balancing, protection",
         "bought, configured (plan F-9); 12 cells in series (D-4)"),
        ("GEM-13121", "Current sensor of the BMS", "OTS", "plan E-2", "Hall effect, 200 A either way",
         "sold with the BMS by its maker, which asks for 10% over the peak; without it no state of charge; its maker prints neither mass nor size; in GEMs-v0 it sits on the chest string's own lead, drawn by LEM's DHAB S/134, 82 g, for which it is taken by its number and ranges: IMPL"),
        ("GEM-13122", "Battery management system, thigh string", "OTS", "plan D-14, E-2", "12 cells in series; 11.8 A continuous, 35 A for 30 s; switches the string off by itself; CAN",
         "one in each thigh, beside its 12 cells (Plone, 2026-12-25): the chest's allows one string only; OPEN: how long its peak may last, and whether its maker lets packs stand in parallel"),
        ("GEM-13130", "Pack enclosure", "MFG", "plan M-2", "", "" if v1 else
         "in three places: 24 cells in the chest, 12 in each thigh (plan D-23); three strings, each with its own management and fuse (hardware/electrical 6q); what a fall on a thigh does: IMPL"),
        ("GEM-13140", "Supercapacitor bank", "OTS", "spec 03.2 measure 3", "burst power", ""),
        ("GEM-13150", "Pre-charge, contactor and fuse set", "OTS", "plan E-2", "30.0-50.4 V; %.0f A continuous, %.0f A for 30 s (D-4)" % (CELL_AH * at["parallel"], 3 * CELL_AH * at["parallel"]), ""),
        ("GEM-13151", "Contactor, motor bus", "OTS", "plan D-14, E-2", "30.0-50.4 V; %.0f A continuous, %.0f A for 30 s; current both ways; 24 V coil" % (CELL_AH * at["parallel"], 3 * CELL_AH * at["parallel"]),
         "the motors are behind it, the computers and sensors before it"),
        ("GEM-13152", "Relay, pre-charge and charging", "OTS", "plan D-14, E-2", "60 V; 14 A; 24 V coil; what comes back is small (hardware/electrical 3)",
         "one closes first, through the resistor, in the pelvis; one joins the charging inlet to the pack, in the chest beside it (Plone, 2026-12-27); each wired for the current it has to carry, for its contacts have polarity"),
        ("GEM-13153", "Pre-charge resistor", "OTS", "plan D-19, E-2", "3.3 ohm, 50 W: 15.3 A at the first moment, where the relay's sheet gives 25 A into capacitors",
         "OPEN: its value is held until the input capacitance and idle current of the 31 joint modules are measured; no maker states them"),
        ("GEM-13154", "Fuse, chest string", "OTS", "plan D-14, E-2", "50.4 V DC; carries %.0f A for 30 s; breaks from the 250 A an empty string gives at the least to the short circuit of the whole pack" % (3 * CELL_AH * 2),
         "bolted to a plate that insulates, at the pack's right-hand box in the chest (Plone, 2026-12-26). The cells' maker gives at most 20 mOhm a cell: the whole pack at least 0.84 kA, no upper bound known"),
        ("GEM-13157", "Fuse, thigh string", "OTS", "plan D-14, E-2", "50.4 V DC; carries 35 A for 30 s; breaks from the 125 A an empty string gives at the least to the short circuit of the whole pack",
         "one in each thigh, before the string's battery management (Plone, 2026-12-25), bolted to a plate that insulates between the thigh's rails (Plone, 2026-12-26)"),
        ("GEM-13158", "Current and voltage monitor", "OTS", "plan D-14, E-2; plan F-9", "30.0-50.4 V on the wire; 17 A in a core at a peak, 52 A with two cables lost; CAN",
         "three on the plus cores and three on the minus cores that carry the chest string's current down the waist, to show a broken one; the seventh reads the voltage behind the contactor; in the chest, on one printed holder (Plone, 2026-12-26)"),
        ("GEM-13159", "Monitor connection board", "PCBA", "plan D-14, E-2", "about 123 x 61 x 1.6 mm, stepped; four copper layers, 70 and 105 um; 26 A in a core's track, 52 A in a joining plane",
         "carries the seven monitors of GEM-13158 against the chest's right wall and joins them to the power connection board (Plone, 2026-12-26); does nothing but connect (CLAUDE.md 2); takes the chest string's six cores in three connectors, GEM-13181, and is bolted to that board's two halves by GEM-13182 and copper bars (Plone, 2026-12-27; hardware/mechanical/frame)"),
        ("GEM-13155", "Coil driver", "OTS", "plan D-19, E-2; plan F-9", "24 V, 0.25 A to the contactor; the pre-charge relay",
         "switched by the real-time computer, fed through GEM-13156, so that both it and the BMS must allow; on the power connection board"),
        ("GEM-13156", "Relay, held by the BMS", "OTS", "plan D-19, E-2; plan F-9", "24 V coil, under the 0.175 A of the BMS's outputs; 0.25 A at 24 V",
         "one feeds the coil driver, one the charging relay, which an empty pack needs closed; on the power connection board"),
        ("GEM-13165", "Fuse, charging branch", "OTS", "plan D-14, E-2", "20 A, 50.4 V DC; breaks the short circuit of the whole pack",
         "between the pack and the charging relay (Plone, 2026-12-27); in a holder GEM-13167; the pack gives at least 0.84 kA, no upper bound known"),
        ("GEM-13166", "Fuse, branch, blade", "OTS", "plan D-14, E-4", "50.4 V DC, 2 to 30 A by the branch",
         "eight: the 12 and 24 V converters, the BMS with the 3.3 V, the motors of either arm and of the neck, the edge module at 12 V, 10.8 A; the eighth, 30 A, 0997030, on the connecting board GEM-13198 (Plone, 2026-12-28); ratings IMPL (plan E-4); OPEN: whether one melts before the 12 V converter latches off"),
        ("GEM-13167", "Fuse holder, blade", "OTS", "plan D-14, E-4", "30 A; for mini blade fuses; on a circuit board",
         "for GEM-13165 and GEM-13166; eight on the power connection board, one on GEM-13198"),
        ("GEM-13168", "Fuse and holder, small branch", "OTS", "plan D-14, E-4", "24 V DC, up to 10 A; changed without soldering",
         "the other branches of 12 and 24 V, by our own count; three lie under the board; ratings IMPL (plan E-4)"),
        ("GEM-13169", "Output capacitor, 12 V converter", "OTS", "plan D-14, E-4", "470 uF, 16 V, polymer; close to the converter's pins",
         "of the series the converter's maker names; 29 mm from its pins (hardware/mechanical/frame)"),
        ("GEM-13172", "Surge part, charging relay's coil", "OTS", "plan D-14, E-2", "24 V, 50 mA; a varistor, or a diode and a Zener diode",
         "OPEN: not chosen; a diode alone slows the relay's contact, by its maker's sheet"),
        ("GEM-13160", "DC-DC converter set, HV to logic rails", "OTS", "plan E-4", "HV to logic rails",
         "bought modules, one per rail: rails and count IMPL (plan E-4)"),
        ("GEM-13161", "DC-DC converter, 12 V", "OTS", "plan D-14, E-4", "30.0-50.4 V in; about 230 W at most",
         "the edge module, the real-time computer, the depth camera, the microphone board, the two 5 V converters; its control pin set once to start the converter when it is let go; at most 58.4 x 36.8 x 14.4 mm, cooled through its base plate by GEM-13164"),
        ("GEM-13162", "DC-DC converter, 24 V", "OTS", "plan D-14, E-4", "30.0-50.4 V in; 8.4 A, 7 for long; the two hands held to 4.8 A together by the controller",
         "two hands, 3 A each and 4.8 together (Plone, 2026-12-26); two boards of the sole sensors, 0.25 A each; the coils; the router, 20.2 W; the nine fans, 45 W; at most 61.8 x 40.2 x 27.7 mm with the heat sink its maker sells on it"),
        ("GEM-13163", "DC-DC converter, 5 V", "OTS", "plan D-14, E-4", "12 V in; 1.82 A for the bridges and the monitors, 0.9 A typically for the OBC",
         "one for the five CAN bridges, 0.35 A each, and the seven monitors of GEM-13158, 10 mA each, one for the OBC, whose carrier takes 5 V only; the OBC's most is not read"),
        ("GEM-13164", "Heat sink, converter", "OTS", "plan D-14, E-4", "about 2.1 K/W in air at 1.5 m/s, 16 W; at most 57.9 x 36.8 x 11.4 mm",
         "on the 12 V converter's base plate, before the upper back's fans, by its four M3 threads; screws that go no deeper than 2.8 mm into them; the 24 V converter comes with its own (hardware/mechanical/frame)"),
        ("GEM-13170", "Always-on rail regulator", "OTS", "spec 03.6", "tens of microwatts",
         "no bought part checked against the quiescent budget yet (2026-11-05)"),
        ("GEM-13171", "Always-on rail regulator, 3.3 V", "OTS", "spec 03.4; spec 06.5", "30.0-50.4 V in; about 0.1 mW with no load",
         "the beacon, which also takes the order to wake (plan D-19); on the power connection board"),
        ("GEM-13180", "Power connection board", "PCBA", "plan D-14, E-4", "carries the converters, the regulator, the capacitors their makers ask for and a fuse to each branch",
         "in two boards, one standing before the upper back's fans and one lying over the waist's cables (Plone, 2026-12-26; hardware/mechanical/frame); does nothing but connect (CLAUDE.md 2); its places drawn, its circuit not; takes the waist's six motor cores on M3 screw terminals and its 28 thin cores in three plugs with contacts 3 mm apart, no two alike (Plone, 2026-12-27), and the charging branch's two leads on M3 screw terminals on its underside (Plone, the same day), OPEN: these parts"),
        ("GEM-13181", "Connector pair, chest string's cores", "OTS", "plan D-14, E-2, E-12", "two poles that go in one way only, with a latch; 5.7 A steady, 26 A for 30 s with one cable lost; core of 1.5 mm2",
         "one to each of the waist's three power cables, on the monitors' board (Plone, 2026-12-27); OPEN: what it bears with 1.5 mm2, which its sheet does not list"),
        ("GEM-13182", "Screw terminal, M4", "OTS", "plan D-14, E-2", "52 A for 30 s, 17 A steady",
         "on the monitor connection board, one to each half of the power connection board (Plone, 2026-12-27); OPEN: its maker's drawing not opened, its current read on dealers' pages only"),
        ("GEM-13190", "Charging inlet", "OTS", "spec 03.5", "about %.0f A at 0.3C" % (0.3 * CELL_AH * at["parallel"]),
         "magnetic, two power and four signal contacts; its contacts are dead until the charging relay closes; on the chest's left side, low (hardware/mechanical/frame)"),
        ("GEM-13195", "Rack, contactor and pre-charge relay", "MFG", "plan D-14, M-2; hardware/mechanical/frame", "holds the contactor, the pre-charge relay and its resistor and two CAN bridges in the pelvis; clear of the waist's cables and the hips",
         "a shelf on the keel, a plate on end on it to which the contactor is bolted, lying, an upright on the right with a smaller shelf, a tray on the left for the relay, aluminium of 2.2 to 3 mm (Plone, 2026-12-27); screws not drawn"),
        ("GEM-13196", "Bracket, charging relay", "MFG", "plan D-14, M-2; hardware/mechanical/frame", "holds the charging relay by its two screws, on the BMS in the chest",
         "aluminium of 2 mm, two ears and a foot (Plone, 2026-12-27); OPEN: how it is held on the BMS"),
        ("GEM-13197", "Bus bar set, pelvis", "MFG", "plan D-14, E-12; hardware/mechanical/frame", "the pack's plus, the motors' plus and the common minus, 40.6 A steady, 122 A for 30 s; joins the power cables of the waist and the legs to the contactor and does nothing else",
         "three bars of copper 10 x 3 mm with pressed-in studs M4 and M5, on a plate of insulation on a bracket at the keel's rear end (Plone, 2026-12-27; bars.py); with a cap of insulation, 0.5 mm, over the motors' bar; OPEN: the plate's and the cap's material, a cover over the live copper"),
        ("GEM-13198", "Connecting board, pelvis", "PCBA", "plan D-14, E-12; hardware/mechanical/frame", "about 50 x 64.5 x 1.6 mm; 2.4 A steady, 16 A over a second, 80 A at a peak in simulation to three modules; 98 cores in all",
         "takes the waist's 28 thin cores in two plugs that differ in size, 16 and 12 contacts 3 mm apart, and feeds the modules of trunk roll and both hip rolls through three sockets XT30PW(2+2) (Plone, 2026-12-27; junction.py); six more plugs take the legs' thin cores, two bridges GEM-13270, the coils of the pre-charge relay and the contactor and the pelvis' two fans, and a fuse of 30 A, GEM-13166 in GEM-13167, guards what it feeds (Plone, 2026-12-28); does nothing but connect (CLAUDE.md 2); its places drawn, its circuit not; OPEN: the plugs, the two terminals M3"),
    ]:
        if pn in (ONLY_V0 if v1 else ONLY_V1):
            continue
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(power, b.part(pn, d, cat, "MAKE" if cat != "OTS" else "BUY",
                            uom="SET" if pn in ("GEM-13150", "GEM-13160") else "EA", level="L1",
                            mass=m, basis=mb_, ref=ref, req=req, notes=n), {"GEM-13166": "8", "GEM-13167": "9", "GEM-13168": "10"}[pn] if pn in ("GEM-13166", "GEM-13167", "GEM-13168") else "2" if pn in ("GEM-13122", "GEM-13152", "GEM-13156", "GEM-13157", "GEM-13163") else "3" if pn == "GEM-13181" else "2" if pn == "GEM-13182" else "7" if pn == "GEM-13158" else "1")

    compute = b.part("GEM-13200", "Compute assembly", "ASSY", "MAKE", level="L1", ref="plan E-5")
    b.use(torso, compute)
    for pn, d, cat, lvl, ref, req, n in [
        ("GEM-13210", "Edge AI module", "OTS", "L2", "hardware/electrical 4", "40-130 W, 128 GB", ""),
        ("GEM-13211", "Heat sink, edge module", "OTS", "L1", "plan D-13; hardware/electrical 6p", "130 W in air of 40 C with the module at 80 C at the most; at most 20 mm high; no fan of its own",
         "straight fins, in the air of the computers' fan by GEM-18550 (Plone, 2026-12-27). OPEN: which way the fins run, inferred from a picture; its curve read as a search excerpt only"),
        ("GEM-13220", "Edge module carrier board", "OTS", "L1", "plan D-13, E-5", "12 V; the head's interface board, " + ("two USB 3, " if v1 else "") + "three network ports",
         "92 x 108 mm; its place and cooling in the torso not drawn" if v1 else "92 x 108 mm, 113 with its plugs; of the plugs at its front only the outermost has room past the stop button"),
        ("GEM-13221", "USB breakout board of the carrier", "OTS", "L1", "plan D-13, E-5", "the carrier's second USB 3 port on a standard plug", ""),
        ("GEM-13230", "Real-time computer, EtherCAT master", "OTS", "L0", "spec 07.2; firmware/README",
         "balance 500 Hz, reflex 10 ms", "D-3, 2026-12-24: Linux with a real-time kernel. OPEN: its latency, measured under load on this board"),
        ("GEM-13262", "Network switch, chest", "OTS", "L1", "plan D-13; hardware/electrical 3", "gigabit, three ports at least; from 12 V; at most 45 x 45 x 18 mm",
         "joins the OBC and the edge module, so that one line crosses the neck (Plone, 2026-12-26). OPEN: a candidate only; its mass and height not known"),
        ("GEM-13270", "CAN to EtherCAT bridge", "OTS", "L0", "plan D-13, E-3; hardware/electrical 5", "six modules at 1 kHz, three to a CAN channel",
         "its latency counts in the 4.0 ms command stage" + ("" if v1 else ". OPEN: trunk roll's SEmotor module, whose bus is not known")),
        ("GEM-13240", "Audit log storage, 2 TB", "OTS", "L1", "spec 07.6", "~1600 h full tier; keeps what it was given when power fails", "in the real-time computer's M.2 slot; that it fits under the board not checked"),
        ("GEM-13250", "SDR front-end, 2 ch x 56 MHz", "OTS", "L1", "spec 05.3", "16 bit I/Q", ""),
        ("GEM-13260", "On-board computer (OBC), link-loss kernel", "OTS", "L0", "spec 07.5; plan D-13", "",
         "a small computer of its own, bought; stands by while the IPC is online; mass not found"),
        ("GEM-13280", "Stop request button", "OTS", "L0", "spec 07.8; plan D-15, D-20", "two contacts, one opening as the other closes, wired to the real-time computer apart from the microphones; cuts no power",
         "on the breastbone (hardware/mechanical/frame); not an emergency stop device in the sense of ISO 13850"),
        ("GEM-13261", "Carrier board of the OBC", "OTS", "L0", "spec 07.5; plan D-13", "two network ports; " + ("12 V" if v1 else "5 V; 68 x 55 mm, in the chest's left form"),
         "mass not found"),
    ]:
        if pn in (ONLY_V0 if v1 else ONLY_V1):
            continue
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(compute, b.part(pn, d, cat, "BUY" if cat == "OTS" else "MAKE", level=lvl,
                              mass=m, basis=mb_, ref=ref, req=req, notes=n),
              *(() if pn != "GEM-13270" else
                ("", "per CAN bus segment, IMPL (bus load at the balance rate)") if v1 else
                ("5", "30 joints, 28 ENCOS's and wrist pitch's two of DAMIAO's, six to a bridge (hardware/electrical 5)")))

    comms = b.part("GEM-13300", "Communications assembly", "ASSY", "MAKE", level="L1", ref="spec 01 Link")
    b.use(torso, comms)
    for pn, d, ref, req, lvl, n in [
        ("GEM-13310", "mmWave uplink radio, 60 GHz", "spec 01 Link", "~8 Gbps, ~1 ms PHY", "L1", ""),
        ("GEM-13311", "Router, Wi-Fi 6 uplink and 5G fallback", "spec 01 Link; plan D-16", "about 1 Gbps at best; 24 V, 20.2 W at most", "L1",
         "also the switch that joins the three computers; in the head; five of its eight antenna sockets are used"),
        ("GEM-13312", "Mobile antenna, flexible strip, 500 mm cable", "plan D-16; hardware/mechanical/frame", "617 to 5925 MHz; about 20 mm from metal; under plastic without metal in it or on it", "L1",
         "one inside the cover before the chest and one behind; two of the router's four mobile sockets stay empty"),
        ("GEM-13313", "Wi-Fi antenna, three on one flexible strip", "plan D-16; hardware/mechanical/frame", "2.4 and 5 GHz", "L1", "behind the head"),
        ("GEM-13314", "Coaxial adapter, U.FL male to RP-SMA male", "plan D-16", "", "L1", "from the Wi-Fi strip's three cables to the router's sockets"),
        ("GEM-13320", "Fallback link module, LEO / cellular", "spec 01 Link", "", "L1", ""),
        ("GEM-13330", "Low-power beacon radio", "spec 06.5; plan D-7", "quiescent power; RSIL C5", "L0", "on the power connection board; signs with a key of its own"),
        ("GEM-13340", "Spatial RF sensing front-end", "spec 05.3", "Wi-Fi / mmWave CSI", "L1", ""),
    ]:
        if pn in (ONLY_V0 if v1 else ONLY_V1):
            continue
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(comms, b.part(pn, d, "OTS", "BUY", level=lvl, mass=m, basis=mb_, ref=ref, req=req, notes=n),
              {"GEM-13312": "2", "GEM-13314": "3"}.get(pn, "1"))
    if v1:      # GEMs-v0 uses the TPM on its real-time computer, GEM-13230 (D-7)
        b.use(comms, b.part("GEM-13350", "Secure element", "OTS", "BUY", level="L0",
                            ref="spec 06.2; spec 06.3", notes="open in GEMs-v1 (D-7)"),
              "", "per node or per bus segment, IMPL")
        b.use(torso, b.part("GEM-13400", "Cardiac co-regulation module", "OTS", "BUY", level="L1",
                            ref="spec 05.3", req="vibration, warmth, rhythm; optional"),
              "1", "optional, not always-on")

    for side, arm_pn, leg_pn, hand_pn in (("left", "GEM-14000", "GEM-16000", "GEM-14900"),
                                          ("right", "GEM-15000", "GEM-17000", "GEM-15900")):
        arm = b.part(arm_pn, "Arm assembly, %s" % side, "ASSY", "MAKE", level="L1",
                     ref="hardware/kinematics.md 1")
        b.use(top, arm)
        o = 0 if side == "left" else 1000
        for idx in (9, 10, 11):
            b.use(arm, module_pn(idx))
        b.use(arm, S("GEM-%d" % (14010 + o), "Upper arm structure, %s" % side))
        b.use(arm, module_pn(12))
        b.use(arm, S("GEM-%d" % (14020 + o), "Forearm structure, %s" % side))
        for idx in (13, 14, 15):
            b.use(arm, module_pn(idx))
        hand = b.part(hand_pn, "Hand assembly, %s, %s" % (side, "5 DOF" if v1 else "6 actuated joints"), "ASSY", "MAKE", level="L1",
                      ref="hardware/kinematics.md 1.2", notes="minimum configuration; the hand not chosen (D-6)" if v1 else "D-6, 2026-12-24")
        b.use(arm, hand)
        if not v1:                              # a whole hand is bought: its fingers and touch sensors come in it
            m, mb_ = SOURCED_MASS["GEM-14940"]
            b.use(hand, b.part("GEM-%d" % (14940 + o), "Robot hand with touch sensors, %s" % side, "OTS", "BUY", mass=m, basis=mb_,
                               level="L2", ref="spec 02.6; spec 04.6; plan D-6",
                               req="%g kg in one hand, %g in two, walking too; three-axis force at the fingertips and palm" % (sz.PAYLOAD_KG, sz.HUG_KG),
                               notes="OPEN: which way and how finely its touch sensors measure; whether it survives a fall on it"))
            b.use(hand, b.part("GEM-%d" % (14950 + o), "Hand mount, wrist roll to hand, %s" % side, "MFG", "MAKE", level="L1",
                               ref="hardware/kinematics.md 2", req="holds the hand's face %g mm below the wrist roll axis" % (1000 * sz.HAND_MOUNT),
                               notes="to the hand: four M3 on a 20 mm square; to the module: EC-A4310's output, six M3 and three 4 mm pins on 26 mm "
                                     "(plan D-18); no bought adapter found; made by a service in 7075-T6, its front wall 36 mm wide and 4.7 thick: by hand calculation "
                                     "312 MPa at wrist pitch's and wrist yaw's peaks together, against 503; drawn as plain plates (hardware/mechanical/frame), no shop drawing yet"))
        else:
            b.use(hand, S("GEM-%d" % (14910 + o), "Hand structure, %s" % side))
            b.use(hand, b.part("GEM-%d" % (14920 + o), "Finger actuator, %s" % side, "OTS", "BUY",
                               level="L0", ref="hardware/kinematics.md 1.2", notes="torque not derived"), "5")
            b.use(hand, b.part("GEM-%d" % (14930 + o), "Hand tactile sensor set, %s" % side, "OTS",
                               "BUY", uom="SET", level="L1", ref="spec 04.6; spec 05.2",
                               req="~300/cm2 at 1 kHz (spec 05.2): OPEN against it",
                               notes="bought 3-axis taxel modules, ~2-4.5/cm2 at 71-133 Hz; count with D-6"))

        leg = b.part(leg_pn, "Leg assembly, %s" % side, "ASSY", "MAKE", level="L1",
                     ref="hardware/kinematics.md 1")
        b.use(top, leg)
        for idx in (2, 1, 3):
            b.use(leg, module_pn(idx))
        b.use(leg, S("GEM-%d" % (16010 + o), "Thigh structure, %s" % side))
        b.use(leg, module_pn(4))
        b.use(leg, S("GEM-%d" % (16020 + o), "Shank structure, %s" % side))
        b.use(leg, module_pn(5))
        b.use(leg, module_pn(6))
        b.use(leg, S("GEM-%d" % (16030 + o), "Foot structure, %s" % side))
        m, mb_ = SOURCED_MASS["GEM-%d" % (16040 + o)]
        b.use(leg, b.part("GEM-%d" % (16040 + o), "Force sensor under the ankle, six-axis, %s" % side, "OTS", "BUY",
                          mass=m, basis=mb_, level="L1", ref="spec 05.3; spec 06.6; plan D-12, F-4",
                          req="GEMs-v0: 2.5 kN down in a recovery step, in simulation, on the body before D-23",
                          notes="OPEN: the moment at its place in that step; between two plates, 30 mm before the ankle in GEMs-v0 (hardware/mechanical/frame)"))
        b.use(leg, b.part("GEM-%d" % (16041 + o), "Signal board of the foot's force sensor, %s" % side, "OTS", "BUY",
                          level="L0", ref="plan D-12, E-6", req="1 kHz or more, CAN or EtherCAT",
                          notes="mass not stated by the maker; in GEMs-v0's heel (hardware/mechanical/frame)"))

    shell = b.part("GEM-18000", "Shell and protection assembly", "ASSY", "MAKE", level="L1",
                   ref="spec 04; spec 02.4")
    b.use(top, shell)
    # Inside out: padding; GEMs-v0's plastic cover, or GEMs-v1's armour shell,
    # tactile skin and outer textile (spec 04). Every layer is bought or
    # GEMs-designed integration (CLAUDE.md §2).
    b.use(shell, b.part("GEM-18110", "Impact padding, foam, pinch points and heat break", "MATL", "BUY",
                        uom="M2", level="L2", ref="spec 04.1",
                        req="pinch points; " + ("armour shell <= 70 C over hot modules (spec 04.1)" if v1 else "heat break between cover and hot modules (spec 04.1)"),
                        notes="areal density IMPL: thickness not set; candidates in avl.csv" if v1 else "3.18 mm, 1.12 kg/m2 by the data sheet in avl.csv (plan D-20); the area is IMPL"),
          "", "coverage IMPL (plan M-8)")
    b.use(shell, b.part("GEM-18120", "Impact protector set, knees, elbows, shoulders, hips, back",
                        "OTS", "BUY", uom="SET", mass="1.10",
                        basis="maker's data sheets, typical: 4 x 106 g knee/elbow, 2 x 95 g shoulder, "
                              "2 x 75 g hip (D3O Diablo L2); 336 g back (D3O BP4 L1, size M)",
                        level="L2", ref="spec 04.1; spec 02.6 row %d" % (8 if v1 else 6),
                        req="EN 1621-1 Level 2 at the limbs, EN 1621-2 Level 1 at the back, "
                            "held provisionally (2026-11-23) until a fall model sizes the protection; at the knees "
                            "also one-knee kneeling, up to %.2f kN static (spec 04.1), no maker figure" % ((mass + sz.HUG_KG) * 9.81 / 1000),
                        notes="upper service temperature not stated by the maker, over modules to 100 C "
                              "(plan M-11); held on the body by GEMs integration (plan M-8); candidates in avl.csv"))
    if v1:
        b.use(shell, b.part("GEM-18010", "Armour shell, moulded hybrid laminate, UHMWPE and aramid spike plies",
                            "MFG", "BUY", uom="M2", mass="%.1f" % at["areal"],
                            basis="per m2, held at 7.5 (2026-11-22); data sheets give 5.80 UHMWPE + 1.42 aramid = 7.22",
                            level="L2", ref="spec 02.4; spec 04.2; hardware/mechanical 3",
                            req="NIJ HG2 (formerly IIIA) + NIJ 0115 spike level 1, tested to, not certified; "
                                "aramid plies outer, UHMWPE inner (spec 04.2); "
                                "no fire standard of its own, UHMWPE <= 70 C continuous (spec 04.4)",
                            notes="moulded per segment in one part by an armour manufacturer to the GEMs drawing (plan M-7); candidates in avl.csv"),
              "%.2f" % armour_mass(at["coverage"], 1.0, skin_area(at["height"])), "65%% of %.1f m2" % skin_area(at["height"]))
        b.use(shell, b.part("GEM-18140", "Tactile skin, large-area modules, body", "OTS", "BUY",
                            uom="M2", level="L1", ref="spec 04.3; spec 06.6",
                            req="contact force per point over the body (spec 06.6); "
                                "spec 05.2 density, ~20/cm2 at 1 kHz, is UPG",
                            notes="mass not stated by the vendor; candidates in avl.csv"),
              "%.2f" % (ORDINARY_CM2 / 1e4), "ordinary region of spec 05.2")
    else:
        b.use(shell, b.part("GEM-18015", "Plastic cover, 1.8 mm, per segment", "MFG", "BUY", uom="M2", mass="%.1f" % at["areal"],
                            basis="per m2: 1.8 mm at 1.18 g/cm3, Bayblend FR3010 data sheet",
                            level="L0", ref="spec 04.2",
                            req="keeps fingers out of the joints; UL 94 V-0 from 1.5 mm; kept off modules at up to 100 C, for it bends under load at 90 to 100",
                            notes="injection-moulded by a bought service to the GEMs drawing (plan D-19, M-8); not drawn; the material in avl.csv"),
              "%.2f" % armour_mass(at["coverage"], 1.0, skin_area(at["height"])), "65%% of %.1f m2" % skin_area(at["height"]))
        b.use(shell, b.part("GEM-18115", "Seat pads, silicone foam 12.7 mm, four", "MATL", "BUY", uom="M2", mass="4.47",
                            basis="per m2: 12.7 mm at 352 kg/m3, HT-800 data sheet",
                            level="L1", ref="spec 04.1; plan D-23",
                            req="seated, the body rests on them and on no cable or module; bear a module's 100 C beside them",
                            notes="cut to the frame's drawing (hardware/mechanical/frame): two of 88 x 88 mm under the hip pitch modules, two of 70 x 56 behind the hips; "
                                  "their saddles and bar belong to the structure; glue not chosen"),
              "0.0233", "two of 88 x 88 mm, two of 70 x 56")
    if v1:      # GEMs-v0's cover is its outermost surface (plan D-21)
        b.use(shell, b.part("GEM-18130", "Outer textile cover set, aramid fabric", "MFG", "MAKE",
                            uom="SET", mass="%.2f" % (0.200 * SKIN_M2),
                            basis="fabric only: 200 g/m2 over %.1f m2, seams and fastenings not counted" % SKIN_M2,
                            level="L2", ref="spec 04.3; spec 04.4",
                            req="fabric to EN ISO 15025 limited flame spread (spec 04.4; NFPA 1970 is UPG); removable; "
                                "joints in textile; colour fixed",
                            notes="patterned by GEMs on the surfaces of ID-2, sewn to drawing from bought "
                                  "fabric (plan M-8); candidate fabric in avl.csv meets EN ISO 15025 and holds EN 469"))

    # Ventilation (spec 04.8, 2026-11-24): forced air, no liquid. Flows from the
    # thermal network of hardware/electrical 6i at 35 C; fans and filters bought,
    # ducts and shrouds GEMs-designed integration (CLAUDE.md §2).
    vent = b.part("GEM-18500", "Ventilation sub-assembly, forced air", "ASSY", "MAKE", level="L1",
                  ref="spec 04.8; plan M-11")
    b.use(shell, vent)
    b.use(vent, b.part("GEM-18510", "Cooling fan, axial, 48 V", "OTS", "BUY", mass="0.128",
                       basis="candidate Delta FFB0948VH-F00, 128 g, maker's specification",
                       level="L1", ref="spec 04.8; hardware/electrical 6i",
                       req="~142 CFM in all at 1.0 m/s, ~87 at 0.5 m/s, against filters, louvres and ducts; "
                           "-10 to +60 C; all fans together <= 57 dB(A) at 1 m at full flow (spec 04.8)",
                       notes="count from the zones of spec 04.8, a first figure; module fans at the shrouds "
                             "not yet chosen; candidates in avl.csv") if v1 else
                b.part("GEM-18511", "Cooling fan, axial, 24 V, speed set by PWM", "OTS", "BUY", mass="0.110",
                       basis="Sanyo Denki 9GA0824P4G001, 110 g, maker's page",
                       level="L1", ref="spec 04.8; plan D-18; hardware/electrical 6p",
                       req="1.53 m3/min through the hips and trunk, 0.33 past a knee, 0.24 through a calf, 0.94 through the computers' branch; "
                           "all nine together <= 57 dB(A) at 1 m at full speed (spec 04.8)",
                       notes="D-18, 2026-12-25. No fans of the modules' own: ducts blow on them. OPEN: what sets the speed; "
                             "the ducts' and louvres' pressure drop"),
          "7" if v1 else "9", "2 intake, 2 exhaust, 1 per lower leg, 1 for the compute branch" if v1 else
          "2 intake, 2 exhaust, 1 in each thigh for the knee, 1 in each calf for the ankle, 1 for the compute branch")
    if not v1:
        b.use(vent, b.part("GEM-18540", "Fan bracket, calf", "MFG", "MAKE", level="L1", ref="hardware/mechanical/frame",
                           req="holds the calf's fan by its frame's holes to the shank's tube; screwed on, so that the fan comes off for cleaning",
                           notes="two strips of aluminium, 12 x 2.5 mm, each on two feet; by hand calculation about 43 MPa at 50 g"), "2", "1 per calf")
        b.use(vent, b.part("GEM-18550", "Air guide, edge module", "MFG", "MAKE", uom="SET", level="L1", ref="hardware/mechanical/frame; hardware/electrical 6p",
                           mass="0.033", basis="own reckoning from the drawn sheets, 1.5 mm of plastic at 1.2 g/cm3, foam not counted",
                           req="leads the computers' air across the heat sink GEM-13211 and back to the fan; at most about 5 cm2 open round the fins; flame retardant",
                           notes="sheets and four strips of foam (Plone, 2026-12-27); to be drawn again if the fins run the other way"))
        b.use(vent, b.part("GEM-18560", "Brush strip, slot of the neck's cables", "OTS", "BUY", level="L0", ref="hardware/mechanical/frame",
                           req="closes the right slot in the chest's top plate, 43.5 x 14.5 mm, round four moving cables, to about 1 cm2 open; does not wear them",
                           notes="OPEN: none chosen, not drawn; without it about 6 cm2 more stay open round the fins"))
    b.use(vent, b.part("GEM-18520", "Air filter media, slot filters", "MATL", "BUY", uom="M2",
                       level="L1", ref="spec 04.8",
                       req="on every intake and exhaust slot; flame retardant; ~1 m/s face velocity" + ("" if v1 else "; at the computers' intake at least 190 cm2 (hardware/electrical 6p)"),
                       notes="mass per m2 not stated by the candidate's maker; replacement interval IMPL "
                             "(maintenance, spec 04.8); candidates in avl.csv"),
          "0.14", "intake and exhaust of each branch at 1 m/s face velocity, 1.0 m/s walking")
    b.use(vent, b.part("GEM-18530", "Duct and module shroud set", "MFG", "MAKE", uom="SET",
                       level="L0", ref="spec 04.8; plan M-11",
                       req="spine duct along the coupled trunk segments; shrouds at the hip, knee and ankle modules" if v1 else
                           ("a sheet between the trunk's two air paths, whose duct is the cover (hardware/mechanical/frame); the flow led straight onto the hip, knee and ankle modules, which have no fans of their own (plan D-18)"),
                       notes="geometry from plan M-2 and M-11; drawn by GEMs, made by a bought service"))

    # Upgrades (versions/upgrades.md): in GEMs-v1's item master, not in the structure.
    for pn, d, cat, ref, req in [] if not v1 else [
        ("GEM-18020", "Sense-and-heal layer, e-skin and self-healing polymer", "MATL", "versions/upgrades.md", "600% stretch"),
        ("GEM-18030", "Variable-stiffness layer, MR / ER / jamming", "MATL", "versions/upgrades.md", "2-30x modulus, ms"),
        ("GEM-18050", "Electrochromic colour layer", "MATL", "versions/upgrades.md", "~1-5 s"),
        ("GEM-18060", "Tactile taxel, fine region (hands, face)", "OTS", "spec 05.2; versions/upgrades.md",
         "~%d at ~300/cm2 over ~%d cm2" % (FINE_CM2 * 300, FINE_CM2)),
        ("GEM-18070", "Tactile taxel, ordinary region", "OTS", "spec 05.2; versions/upgrades.md",
         "~%d at ~20/cm2 over ~%d cm2" % (ORDINARY_CM2 * 20, ORDINARY_CM2)),
        ("GEM-18080", "Tactile readout electronics", "OTS", "plan E-7; versions/upgrades.md",
         "~%d taxels" % (FINE_CM2 * 300 + ORDINARY_CM2 * 20)),
        ("GEM-18090", "Shell field driver (MR coils / ER HV / electrochromic)", "OTS", "plan E-10; versions/upgrades.md", ""),
    ]:
        b.part(pn, d, cat, "OPEN", uom="M2" if cat == "MATL" else "EA", mat="LAB",
               level="L0", ref=ref, req=req, life="UPG",
               notes="Upgrade path: not in the structure, no place reserved")

    harness = b.part("GEM-19000", "Harness assembly", "ASSY", "MAKE", level="L0", ref="plan E-12")
    b.use(top, harness)
    for pn, d in [("GEM-19010", "Joint bus cable set (EtherCAT, CAN segments)"),
                  ("GEM-19020", "CAN FD sensing bus cable set"),
                  ("GEM-19030", "HV power distribution cable set"),
                  ("GEM-19040", "Sensor link cable set (camera, LiDAR, audio)")]:
        b.use(harness, b.part(pn, d, "CABLE", "MAKE", uom="SET", level="L0",
                              ref="hardware/electrical 5",
                              notes="" if v1 or pn not in ("GEM-19010", "GEM-19030") else
                              "gauges and rows: hardware/electrical 6q, hardware/mechanical/frame/wires.py; the waist's way: waist.py, its cores in the chest: cores.py, the neck's: neck.py, the arm's: shoulder.py; lengths and connectors IMPL"))
    if not v1:
        b.use(harness, b.part("GEM-19060", "Cable tray and guide set, waist and shoulders", "MFG", "MAKE", uom="SET", level="L0", ref="plan D-23, E-12",
                              notes="shelves, ceilings and walls between the layers of cables that roll at trunk yaw (hardware/mechanical/frame/waist.py), "
                                    "their two trays and seven clamps, about 0.18 kg with the walls, "
                                    "two guides round each shoulder pitch module (shoulder.py); trays and clamps printed by a bought service, walls of stainless spring steel 0.4 mm; "
                                    "OPEN: the steel's grade, screws, wear, the guides' material"))
        b.use(harness, b.part("GEM-19070", "Lead set, charging and pre-charge branches", "CABLE", "MAKE", uom="SET", level="L0", ref="plan D-14, E-12",
                              mass="0.016", basis="0.61 m as drawn at 26 g/m, Rosenberger's C003-B1 sheet; receptacles and lugs not counted",
                              req="50.4 V; 13.5 A while charging, 15.3 A at the first moment of pre-charging; bends once to 2 diameters",
                              notes="six leads of one core of 2.5 mm2, FLRY-B, 3.0 mm across, 11 to 223 mm long (hardware/mechanical/frame/leads.py), with four flag receptacles 6.3 x 0.8 for the relays' tabs, two M5 and two M3 ring lugs; how they end at the inlet and the resistor: IMPL; "
                                    "OPEN: the receptacles' and lugs' makers; the coils' wires and the inlet's four signal wires, not drawn"))
        b.use(harness, b.part("GEM-19080", "Lead set, contactor to the bus bars", "CABLE", "MAKE", uom="SET", level="L0", ref="plan D-14, E-12",
                              mass="0.094", basis="0.42 m as drawn at 118 g/m, Lapp's page, and 44 g of lugs by Klauke's catalogue",
                              req="50.4 V; 40.6 A steady, 122 A for 30 s; bends to 3.2 diameters",
                              notes="two leads of one core of 10 mm2, 196 and 228 mm (hardware/mechanical/frame/bars.py), with the 14 lugs that join them and the cores of the waist's and the legs' power cables to the bars GEM-13197 and to the contactor; "
                                    "the contactor's maker names no size of wire; OPEN: sleeves over the lugs"))
        b.use(harness, b.part("GEM-19090", "Lead set, connecting board in the pelvis", "CABLE", "MAKE", uom="SET", level="L0", ref="plan D-14, E-12",
                              req="30.0-50.4 V; the feed 2.4 A steady, 16 A over a second, 80 A at a peak in simulation; a hip roll 1.4, 9.0 and 56 A",
                              notes="two cores of 2.5 mm2 from the bus bars GEM-13197 to the board GEM-13198, 98 and 91 mm, with two lugs 93R4 and two M3; from the board to each of three modules two cores of 1.0 mm2, 1.5 for trunk roll (Plone, 2026-12-28), and two of 0.25 for CAN, 35 to 98 mm (hardware/mechanical/frame/junction.py), with plugs XT30(2+2); to two bridges 20 cores of 0.13 mm2, 19 to 150 mm, with JST GH plugs GHR-04V-S; to two coils four, 0.5 and 0.33 mm2, 70 to 134 mm, two of them with flag receptacles 6.3 x 0.8; to two fans eight, 123 to 128 mm; "
                                    "OPEN: the cores' maker; the plug's 30 A against pulses of 56 A; 1.5 mm2 in that plug, whose sheet lists wire to AWG 16; trunk roll's plug, which its maker does not name"))
        b.use(harness, b.part("GEM-19065", "Edge guard set, pelvis webs", "OTS", "BUY", uom="SET", level="L0", ref="plan E-12",
                              req="over the upright edges of two plates 9 mm thick, four lengths of about 71 mm; wall about 1 mm, reaching back 4 mm; plastic, no metal inside",
                              notes="where the cores in the pelvis go round its two webs (Plone, 2026-12-27; hardware/mechanical/frame/junction.py); not chosen"))
        b.use(harness, b.part("GEM-19050", "Slip ring, shoulder pitch", "OTS", "BUY", level="L0", ref="plan D-23, E-12",
                              req="flat, about 5 mm thick, bore 92 mm or more; the arm's motors, 2.5 A steady, 26 A over 1 s, 68 A in pulses; 24 V 3 A; CAN at 1 Mbps; 250 deg either way",
                              notes="a candidate, not drawn, and not needed since 2026-12-26, when a way was found for the arm's cables round the module (hardware/mechanical/frame/shoulder.py)"), "2")

    if v1:
        ground = b.part("GEM-30000", "Dock, seat form, with charging contacts", "ASSY", "MAKE",
                      level="L1", ref="spec 03.5", notes="Ground equipment; not part of the body")
        b.use(ground, S("GEM-30010", "Dock structure"))
        b.use(ground, b.part("GEM-30020", "Charging contact set", "OTS", "BUY", uom="SET",
                           level="L1", ref="spec 03.5"))
        b.use(ground, b.part("GEM-30030", "Dock charger", "OTS", "BUY", level="L0",
                           ref="plan E-2", notes="bought; charges under the BMS's control"))
    else:
        ground = b.part("GEM-31000", "Charging set, by cable", "ASSY", "MAKE",
                        level="L1", ref="spec 03.5", notes="Ground equipment; not part of the body")
        b.use(ground, b.part("GEM-31010", "Charger, cable", "OTS", "BUY", level="L1", ref="spec 03.5; plan D-14",
                             mass=SOURCED_MASS["GEM-31010"][0], basis=SOURCED_MASS["GEM-31010"][1],
                             req="12 cells in series, to 50.4 V; about %.1f kW, the 0.3C the cell's life is stated for" % (0.3 * at["pack_kwh"]),
                             notes="charges under the BMS's control"))
        b.use(ground, b.part("GEM-31020", "Charging cable and plug", "OTS", "BUY", uom="SET", level="L1", ref="spec 03.5; plan D-14",
                             notes="with the inlet, GEM-13190"))
        b.use(ground, b.part("GEM-31030", "Supply, 12 V, for the BMS's charging input", "OTS", "BUY", level="L1", ref="spec 03.5; plan D-19",
                             req="12 V, 2 W; from the mains", notes="tells the BMS that it is charging, through a signal contact of the inlet"))

    for pn, _, parents, _, _ in SOFTWARE:
        if parents.startswith("GEM-") and parents not in UPG_PARENTS:
            if parents in b.parts:
                b.use(parents, pn)

    # structural fasteners per assembly, drawn from the CAD once it exists
    for pn, p in list(b.parts.items()):
        if p["category"] == "ASSY" and not pn.startswith("GEM-2") and pn != "GEM-13110":
            fpn = pn[:-2] + "99"
            b.use(pn, b.part(fpn, "Fastener set, %s" % ("body" if pn == top else p["description"].split(",")[0].lower()),
                             "OTS", "BUY", uom="SET", level="L0", ref="plan M-5",
                             notes="Contents from the CAD (plan M-1, M-5)"))
    return b, top, ground


# -- manufacturing BOM ------------------------------------------------------

MBOM_FIELDS = ["assembly", "op_no", "work_center", "operation", "consumes",
               "qty", "uom", "qty_basis", "notes"]
WORK_CENTERS = {
    "WC-EMS": "PCB assembly, external contract manufacturer",
    "WC-PROG": "Device programming",
    "WC-CELL": "Cell stack assembly, external specialist",
    "WC-HARN": "Harness manufacture, external",
    "WC-JNT": "Joint module assembly",
    "WC-SUB": "Sub-assembly",
    "WC-INT": "Final integration",
    "WC-CAL": "Calibration and end-of-line test",
    "WC-COM": "Commissioning: root of trust and attestation baselines",
    "WC-PACK": "Packaging",
}
AS_CONSUMED = "as consumed; figure set by the work instruction"


def build_mbom(b, roots):
    """Routings: the EBOM regrouped into build operations, plus the
    manufacturing-only items the EBOM never carries. Every EBOM line is
    consumed by exactly one operation of its parent's routing."""
    children = defaultdict(list)
    for l in b.lines:
        children[l["parent"]].append(l)
    ops = []

    def op(asm, wc, text, consumes="", qty="", basis="", notes=""):
        n = 10 * (1 + sum(o["assembly"] == asm for o in ops))
        uom = b.parts[consumes]["uom"] if consumes else ""
        ops.append(dict(assembly=asm, op_no=str(n), work_center=wc, operation=text,
                        consumes=consumes, qty=qty, uom=uom, qty_basis=basis, notes=notes))

    def line(asm, off_desc):
        for l in children[asm]:
            if b.parts[l["child"]]["description"].startswith(off_desc):
                return l
        raise KeyError((asm, off_desc))

    def program(asm, l):
        c = b.parts[l["child"]]
        verb = "Verify and configure" if c["make_buy"] == "BUY" else "Program"
        op(asm, "WC-PROG", "%s %s" % (verb, c["description"].lower()),
           l["child"], l["qty"], l["qty_basis"])

    v0 = "GEM-18511" in b.parts
    for asm in sorted(children):
        p = b.parts[asm]
        if asm.startswith("GEM-2") and p["category"] == "ASSY":          # joint
            name = p["description"].split(", ", 1)[1]
            steps = [("Adapter", "Prepare adapter", None),
                     ("Actuator module", "Mount actuator module to adapter, faces clean and dry" if v0 else
                      "Mount actuator module to adapter; thermal interface", None if v0 else "GEM-50030"),
                     ("Dowel pin", "Fit the pins into the output and what it turns", None),
                     ("Joint torque sensor", "Install joint torque sensor at the output", None),
                     ("Bearing, joint axis", "Press the axis's bearings into their brackets; fit the joint's link between them", None),
                     ("Holding plate", "Bolt the holding plate to the housing's front; set the module to the joint's axis, then clamp the tabs", None),
                     ("Coupling", "Bolt the coupling to the output, then to what it turns", None),
                     ("Crank set", "Fit cranks to the output and to the joint", None),
                     ("Rod end pair", "Screw a right- and a left-hand rod end into each rod; set both rods to one length", None),
                     ("Rod, tapped", "Fit the rods between the cranks; lock their nuts", None),
                     ("Fastener set", "Fasten and torque to drawing", "GEM-50010")]
            have = [b.parts[l["child"]]["description"] for l in children[asm]]
            steps = [x for x in steps if x[0] not in ("Dowel pin", "Bearing, joint axis", "Holding plate", "Coupling", "Crank set", "Rod end pair", "Rod, tapped", "Joint torque sensor") or any(d.startswith(x[0]) for d in have)]
            for key, text, cons in steps:
                l = line(asm, key)
                op(asm, "WC-JNT", text, l["child"], l["qty"], l["qty_basis"])
                if cons:
                    op(asm, "WC-JNT", "(consumable) %s" % b.parts[cons]["description"],
                       cons, "", AS_CONSUMED)
            op(asm, "WC-CAL", "Encoder zero offset and bus address, %s" % name)
            op(asm, "WC-CAL", "Joint torque sensor calibration" if any(d.startswith("Joint torque sensor") for d in have) else
               "Module's torque against its current, both ways and at rest, on a bench with a torque sensor; record its curve and its loss")
            op(asm, "WC-CAL", "End-of-line test: peak torque, backdrive, thermal")
            continue
        if p["category"] == "PCBA" and p["make_buy"] == "MAKE":
            op(asm, "WC-EMS", "Assemble board to its PCBA BOM (from schematic)")
            for l in children[asm]:
                program(asm, l)
            op(asm, "WC-CAL", "Board-level functional test")
            continue
        if p["category"] != "ASSY" and all(b.parts[l["child"]]["category"] == "SW"
                                           for l in children[asm]):     # bought part carrying software
            for l in children[asm]:
                program(asm, l)
            op(asm, "WC-CAL", "Functional test")
            continue
        if asm == "GEM-13110":
            for l in children[asm]:
                op(asm, "WC-CELL", "Build cell stack", l["child"], l["qty"], l["qty_basis"])
            op(asm, "WC-CAL", "Cell matching and stack acceptance test")
            continue
        wc = {"GEM-10000": "WC-INT", "GEM-19000": "WC-HARN"}.get(asm, "WC-SUB")
        for l in children[asm]:
            c = b.parts[l["child"]]
            if c["category"] == "SW":
                program(asm, l)
            elif c["uom"] == "M2":
                op(asm, wc, "Apply %s" % (c["description"][0].lower() + c["description"][1:]), l["child"], l["qty"],
                   l["qty_basis"])
            elif c["description"].startswith("Fastener set"):
                op(asm, wc, "Fasten and torque to drawing", l["child"], l["qty"], l["qty_basis"])
            else:
                op(asm, wc, "Install %s" % c["description"][0].lower() + c["description"][1:],
                   l["child"], l["qty"], l["qty_basis"])
        if asm == "GEM-13100" and v0:
            op(asm, wc, "(consumable) %s, under the converters" % b.parts["GEM-50030"]["description"],
               "GEM-50030", "", AS_CONSUMED)
        if asm == "GEM-18000" and not v0:
            op(asm, wc, "(consumable) %s" % b.parts["GEM-50040"]["description"],
               "GEM-50040", "", AS_CONSUMED)
        if asm == "GEM-19000":
            for cons in ("GEM-50050", "GEM-50070"):
                op(asm, wc, "(consumable) %s" % b.parts[cons]["description"], cons, "", AS_CONSUMED)
        if wc == "WC-SUB" or asm == "GEM-10000":
            op(asm, wc, "(consumable) %s" % b.parts["GEM-50010"]["description"],
               "GEM-50010", "", AS_CONSUMED)
        if asm == "GEM-10000":
            op(asm, "WC-COM", "Provision root-of-trust keys; record measured-boot baseline (spec 06.2)")
            op(asm, "WC-COM", "Baseline physical fingerprints for attestation tier 2 (spec 06.3)")
            op(asm, "WC-CAL", "Whole-body calibration: IMU, joint zero offsets, kinematics")
            op(asm, "WC-CAL", "End-of-line test: power states (spec 03.4), stand and balance, supported failure state (spec 07.3)")
    for r in roots:
        op(r, "WC-PACK", "Pack for shipment", "GEM-50060", "1")
    return ops


def check_mbom(b, ops):
    errs = []
    ebom = defaultdict(list)
    for l in b.lines:
        ebom[l["parent"]].append((l["child"], l["qty"]))
    mbom = defaultdict(list)
    for o in ops:
        if o["work_center"] not in WORK_CENTERS:
            errs.append("mbom: %s op %s: unknown work centre" % (o["assembly"], o["op_no"]))
        if o["consumes"] and o["consumes"] not in b.parts:
            errs.append("mbom: %s consumes unknown part %s" % (o["assembly"], o["consumes"]))
        elif o["consumes"] and b.parts[o["consumes"]]["category"] != "CONS":
            mbom[o["assembly"]].append((o["consumes"], o["qty"]))
    for asm in set(ebom) | set(mbom):
        if sorted(ebom[asm]) != sorted(mbom[asm]):
            errs.append("mbom: %s does not consume exactly its EBOM lines" % asm)
    return errs


# -- software BOM -------------------------------------------------------------

REPO = HERE.parent.parent
# Where a version's files go, and the way from there back to this directory.
OUT = {"v0": (HERE, ""), "v1": (REPO / "versions" / "v1" / "bom", "../../../hardware/bom/")}
# Two roles, kept apart. Reference implementations are the specifications the
# on-body code is checked against. Design tools produce and check the design;
# they are never part of the body, so CycloneDX scope "excluded" marks them.
REFERENCE, TOOL = "reference-implementation", "design-tool"
SBOM_SOURCES = [
    # path, CycloneDX type, role, description, depends on
    ("reference/audit_log.py", "library", REFERENCE, "Audit log: format, hash chain, Merkle batches, verifier", []),
    ("reference/agency.py", "library", REFERENCE, "Body differentiation by efference copy (RSIL R2): BODY_CAUSED, HOST_REACTED, ENV_PUSHED; golden model for the firmware port", ["reference/audit_log.py"]),
    ("versions/v1/raised.py", "library", TOOL, "What GEMs-v1 raises over GEMs-v0, as the tools read it", []),
    ("hardware/electrical/actuator_sizing.py", "application", TOOL, "Joint torque table and actuator sizing", ["versions/v1/raised.py"]),
    ("hardware/mechanical/modules/bearings.py", "application", TOOL, "Joint bearings: places, loads and clearances", ["hardware/electrical/actuator_sizing.py"]),
    ("hardware/mechanical/modules/generate_modules.py", "application", TOOL, "Joint modules, GEMs-v1's layout and generator in CAD (FreeCAD)", ["hardware/mechanical/modules/bearings.py", "scripts/gems_budget.py", "hardware/mechanical/skeleton/generate_skeleton.py", "hardware/sim-model/generate_urdf.py"]),
    ("hardware/mechanical/modules/fasteners.py", "application", TOOL, "Screws and pins at the modules' faces against their peak torque", ["hardware/mechanical/modules/generate_modules.py", "hardware/electrical/actuator_sizing.py"]),
    ("hardware/mechanical/frame/frame.py", "application", TOOL, "GEMs-v0's frame: parts, joints, clearances and loads", ["hardware/mechanical/frame/wires.py", "hardware/mechanical/frame/waist.py", "hardware/mechanical/modules/bearings.py", "scripts/gems_budget.py", "hardware/electrical/actuator_sizing.py"]),
    ("hardware/mechanical/frame/wires.py", "application", TOOL, "GEMs-v0's harness: cables, loops at the joints, what they clear", ["hardware/mechanical/frame/frame.py"]),
    ("hardware/mechanical/frame/waist.py", "application", TOOL, "GEMs-v0's waist cables: their way, lengths, radii, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/wires.py"]),
    ("hardware/mechanical/frame/cores.py", "application", TOOL, "GEMs-v0's waist cables: their cores in the chest, bends, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/waist.py", "hardware/mechanical/frame/wires.py"]),
    ("hardware/mechanical/frame/leads.py", "application", TOOL, "GEMs-v0's charging and pre-charge leads: their way, lengths, bends, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/cores.py", "hardware/mechanical/frame/shoulder.py"]),
    ("hardware/mechanical/frame/bars.py", "application", TOOL, "GEMs-v0's bus bars in the pelvis: places, the cores' and leads' ways, bends, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/cores.py", "hardware/mechanical/frame/waist.py"]),
    ("hardware/mechanical/frame/junction.py", "application", TOOL, "GEMs-v0's connecting board in the pelvis: places, its cores' ways, bends, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/bars.py", "hardware/mechanical/frame/cores.py", "hardware/mechanical/frame/waist.py"]),
    ("hardware/mechanical/frame/neck.py", "application", TOOL, "GEMs-v0's neck cables: their way, lengths, radii, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/wires.py"]),
    ("hardware/mechanical/frame/shoulder.py", "application", TOOL, "GEMs-v0's arm cables: their way, guides, lengths, radii, what they clear", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/frame/wires.py", "hardware/mechanical/frame/neck.py"]),
    ("hardware/mechanical/frame/generate_frame.py", "application", TOOL, "GEMs-v0's frame in CAD (FreeCAD)", ["hardware/mechanical/frame/frame.py", "hardware/mechanical/modules/generate_modules.py"]),
    ("hardware/mechanical/technical-drawings/generate_drawings.py", "application", TOOL, "GEMs-v0's technical drawings in DXF and SVG (FreeCAD, ezdxf)", ["hardware/mechanical/frame/frame.py"]),
    ("scripts/gems_budget.py", "application", TOOL, "Mass-energy-power budget model and spec check", ["hardware/electrical/actuator_sizing.py"]),
    ("protocol/assess.py", "application", TOOL, "Conformance assessment of the simulated body", ["reference/audit_log.py", "reference/agency.py", "scripts/gems_budget.py"]),
    ("hardware/sim-model/generate_urdf.py", "application", TOOL, "URDF generator and audit", ["hardware/electrical/actuator_sizing.py"]),
    ("hardware/sim-model/reduce_hand.py", "application", TOOL, "The bought hand's shape made light enough to show", []),
    ("hardware/sim-model/generate_looks.py", "application", TOOL, "URDF of GEMs-v0 with the frame's parts and the hands as meshes", ["hardware/sim-model/generate_urdf.py", "hardware/mechanical/frame/frame.py"]),
    ("hardware/mechanical/skeleton/generate_skeleton.py", "application", TOOL, "CAD skeleton generator (FreeCAD) and audit against the URDF", ["hardware/sim-model/generate_urdf.py"]),
    ("hardware/bom/build_bom.py", "application", TOOL, "EBOM, MBOM and SBOM generator and check", ["hardware/electrical/actuator_sizing.py", "scripts/gems_budget.py", "hardware/mechanical/modules/bearings.py", "hardware/mechanical/modules/fasteners.py", "hardware/mechanical/frame/frame.py"]),
    ("realtime_config/check_timing.py", "application", TOOL, "Timing table check against the specification and the firmware architecture", []),
]


def build_sbom(timestamp):
    import hashlib
    import json
    comps, deps = [], []
    py = {"type": "platform", "bom-ref": "cpython", "name": "CPython",
          "version": ">=3.10", "description": "Python interpreter; standard library only, no third-party packages",
          "licenses": [{"license": {"id": "PSF-2.0"}}]}
    for path, typ, role, desc, needs in SBOM_SOURCES:
        digest = hashlib.sha256((REPO / path).read_bytes()).hexdigest()
        comps.append({
            "type": typ, "bom-ref": path, "name": path, "version": "sha256:" + digest[:12],
            "description": desc,
            "supplier": {"name": "Plone Mraz"},
            "licenses": [{"license": {"id": "Apache-2.0"}}],
            "hashes": [{"alg": "SHA-256", "content": digest}],
            "scope": "excluded" if role == TOOL else "optional",
            "properties": [{"name": "gems:role", "value": role}],
        })
        deps.append({"ref": path, "dependsOn": needs + ["cpython"]})
    comps.append(py)
    deps.append({"ref": "cpython", "dependsOn": []})
    doc = {
        "$schema": "http://cyclonedx.org/schema/bom-1.7.schema.json",
        "bomFormat": "CycloneDX", "specVersion": "1.7", "version": 1,
        "metadata": {
            "timestamp": timestamp,
            "authors": [{"name": "Plone Mraz"}],
            "component": {"type": "application", "bom-ref": "gems", "name": "GEMs repository code: reference implementations and design tools",
                          "supplier": {"name": "Plone Mraz"},
                          "licenses": [{"license": {"id": "Apache-2.0"}}]},
        },
        "components": comps,
        "dependencies": [{"ref": "gems", "dependsOn": [c[0] for c in SBOM_SOURCES]}] + deps,
    }
    return json.dumps(doc, indent=2) + "\n"


def sbom_equal(a, b_text):
    import json
    x, y = json.loads(a), json.loads(b_text)
    x["metadata"].pop("timestamp", None)
    y["metadata"].pop("timestamp", None)
    return x == y


# -- serialisation ----------------------------------------------------------

def to_csv(fields, rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def read_csv(path, fields):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        if r.fieldnames != fields:
            raise SystemExit("%s: header must be %s" % (path.name, ",".join(fields)))
        return list(r)


# -- checks -------------------------------------------------------------------

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check_structure(b, roots, consumed=()):
    errs = []
    children = defaultdict(list)
    for l in b.lines:
        for k in ("parent", "child"):
            if l[k] not in b.parts:
                errs.append("ebom: %s %s is not in parts" % (k, l[k]))
        children[l["parent"]].append(l)
        if l["qty"] == "" and not l["qty_basis"]:
            errs.append("ebom: %s under %s has no qty and no basis" % (l["child"], l["parent"]))
    used = {l["child"] for l in b.lines} | set(roots) | set(consumed)
    placed = used | {l["parent"] for l in b.lines}
    for pn, p in b.parts.items():
        if p["lifecycle"] not in LIFECYCLE:
            errs.append("parts: %s has an unknown lifecycle" % pn)
        if p["lifecycle"] == "UPG":
            if pn in placed:
                errs.append("parts: %s is UPG and placed in the structure: no version reserves a place for it" % pn)
            continue
        if pn not in used:
            errs.append("parts: %s is not used by any assembly" % pn)
        if p["category"] not in CATEGORIES or p["maturity"] not in MATURITY:
            errs.append("parts: %s has an unknown category or maturity" % pn)
        if p["make_buy"] not in MAKE_BUY:
            errs.append("parts: %s: make_buy must be MAKE, BUY or OPEN" % pn)
        if p["maturity"] == "LAB" and p["make_buy"] == "MAKE":
            errs.append("parts: %s is LAB and MAKE: nothing to buy is OPEN, not made (CLAUDE.md §2)" % pn)
    # cycles
    state = {}

    def visit(pn):
        if state.get(pn) == 1:
            errs.append("ebom: cycle through %s" % pn)
            return
        if state.get(pn) == 2:
            return
        state[pn] = 1
        for l in children[pn]:
            visit(l["child"])
        state[pn] = 2
    for r in roots:
        visit(r)
    return errs, children


def check_versions(boms):
    """One part number is one part in every version: the same description,
    category, unit and mass. Assemblies have each version's contents."""
    errs, seen = [], {}
    for version, b in boms.items():
        for pn, p in b.parts.items():
            if p["category"] == "ASSY":
                continue
            key = [p[k] for k in ("description", "category", "make_buy", "uom", "unit_mass_kg", "mass_basis", "maturity")]
            if seen.setdefault(pn, (version, key))[1] != key:
                errs.append("parts: %s is not the same part in %s and %s" % (pn, seen[pn][0], version))
    return errs


def check_modules(b, avl):
    """The module declared at a joint is ranked first in avl.csv."""
    first = {a["part_number"]: a["mpn"] for a in avl if a["rank"] == "1"}
    return ["avl: %s is declared with %s, ranked first is %s" % (pn, p["mass_basis"], first.get(pn, "nothing"))
            for pn, p in b.parts.items() if p["description"].startswith("Actuator module")
            and not first.get(pn, "").startswith(p["mass_basis"].split()[-1])]


def check_avl(avl, parts):
    errs = []
    for i, a in enumerate(avl, start=2):
        w = "avl line %d (%s)" % (i, a["part_number"])
        p = parts.get(a["part_number"])
        if p is None:
            errs.append("%s: part number not in parts" % w)
            continue
        if a["status"] not in STATUS:
            errs.append("%s: status must be SELECTED or CANDIDATE" % w)
        if a["status"] == "SELECTED" and not (a["manufacturer"] and a["mpn"] and a["source_url"]):
            errs.append("%s: SELECTED needs manufacturer, mpn and source_url" % w)
        if p["maturity"] == "LAB" and a["mpn"]:
            errs.append("%s: a LAB part has no manufacturer part number" % w)
        price = [a[k] for k in ("unit_price", "currency", "price_qty", "price_date", "price_url")]
        if any(price) and not all(price):
            errs.append("%s: a price needs unit_price, currency, price_qty, price_date and price_url" % w)
        if a["price_date"] and not DATE_RE.match(a["price_date"]):
            errs.append("%s: price_date must be YYYY-MM-DD" % w)
    return errs


# -- views --------------------------------------------------------------------

def rollup(b, children, pn, qty_known=True):
    """Mass of one unit of pn: its own figure if it has one, else the sum of
    its children. Returns (kg, complete)."""
    p = b.parts[pn]
    if p["unit_mass_kg"]:
        return float(p["unit_mass_kg"]), True
    kg, complete = 0.0, bool(children[pn])
    for l in children[pn]:
        ckg, cc = rollup(b, children, l["child"])
        if l["qty"] == "":
            complete = False
            continue
        kg += ckg * float(l["qty"])
        complete = complete and cc
    return kg, complete


def indented(b, children, avl_by_pn, root):
    out = ["| Level | Find | Part number | Description | Qty | UoM | Cat | Maturity | Mass kg (unit) | AVL |",
           "|---|---|---|---|---|---|---|---|---|---|"]

    def walk(pn, level, find, qty):
        p = b.parts[pn]
        kg, ok = rollup(b, children, pn)
        mass = ("%.2f" % kg if ok else ("≥ %.2f" % kg if kg else "")) if (kg or ok) else ""
        a = avl_by_pn.get(pn, [])
        avl = ", ".join("%s %s" % (x["status"].lower(), x["mpn"] or x["manufacturer"]) for x in a)
        out.append("| %s | %s | `%s` | %s%s | %s | %s | %s | %s | %s | %s |" % (
            level, find, pn, "&nbsp;&nbsp;" * level, p["description"], qty or "—",
            p["uom"], p["category"], p["maturity"], mass, avl))
        for l in children[pn]:
            walk(l["child"], level + 1, l["find_no"], l["qty"])
    walk(root, 0, "", "1")
    return out


def summary(b, children, avl, top):
    avl = [a for a in avl if a["part_number"] in b.parts]
    budget = float(b.parts[top]["requirement"].split()[0])
    kg, complete = rollup(b, children, top)
    n = len(b.parts)
    cats = defaultdict(int)
    for p in b.parts.values():
        cats[p["category"]] += 1
    lab = sum(p["maturity"] == "LAB" for p in b.parts.values())
    opened = sum(p["make_buy"] == "OPEN" and p["lifecycle"] != "UPG" for p in b.parts.values())
    upg = sum(p["lifecycle"] == "UPG" for p in b.parts.values())
    massed = sum(bool(p["unit_mass_kg"]) for p in b.parts.values())
    sel = {a["part_number"] for a in avl if a["status"] == "SELECTED"}
    cand = {a["part_number"] for a in avl if a["status"] == "CANDIDATE"} - sel
    priced = {a["part_number"] for a in avl if a["unit_price"]}
    return [
        "| | |", "|---|---|",
        "| Part numbers | %d (%s) |" % (n, ", ".join("%s %d" % kv for kv in sorted(cats.items()))),
        "| LAB parts — no part number exists to give | %d |" % lab,
        "| Open parts — nothing on sale meets them, left open (CLAUDE.md §2) | %d |" % opened,
        "| Upgrade-path parts (`UPG`) — kept in the item master, not in the structure | %d |" % upg,
        "| Parts with a selected manufacturer part | %d |" % len(sel),
        "| Parts with candidates only | %d |" % len(cand),
        "| Parts with a verified price | %d |" % len(priced),
        "| Parts with a mass figure | %d |" % massed,
        "| Body mass rolled up from known figures | %.1f kg of a %.1f kg budget — %s |" % (
            kg, budget, "complete" if complete else "**incomplete**, blanks count as zero"),
    ]


def render_mbom(b, ops, version, at):
    md = ["# GEMs-%s manufacturing BOM — routings" % version, "",
          "Generated by [`build_bom.py`](" + at + "build_bom.py). Do not hand-edit; see "
          "[`README.md`](" + at + "README.md#mbom). Every EBOM line is consumed by exactly one "
          "operation of its parent's routing; the check fails otherwise.", "",
          "## Work centres", "", "| Code | Work centre |", "|---|---|"]
    md += ["| `%s` | %s |" % kv for kv in WORK_CENTERS.items()]
    by = defaultdict(list)
    for o in ops:
        by[o["assembly"]].append(o)
    for asm in sorted(by):
        md += ["", "## `%s` %s" % (asm, b.parts[asm]["description"]), "",
               "| Op | Work centre | Operation | Consumes | Qty | UoM |",
               "|---|---|---|---|---|---|"]
        for o in by[asm]:
            md.append("| %s | `%s` | %s | %s | %s | %s |" % (
                o["op_no"], o["work_center"], o["operation"],
                "`%s`" % o["consumes"] if o["consumes"] else "",
                o["qty"] or ("—" if o["consumes"] else ""), o["uom"]))
    return "\n".join(md) + "\n"


def render(b, top, ground, avl, ops, version, at):
    errs, children = check_structure(b, [top, ground], {o["consumes"] for o in ops if o["consumes"]})
    by_pn = defaultdict(list)
    for a in avl:
        by_pn[a["part_number"]].append(a)
    md = ["# GEMs-%s engineering BOM — indented view" % version, "",
          "Generated by [`build_bom.py`](" + at + "build_bom.py) from `parts.csv`, `ebom.csv` and "
          "[`avl.csv`](" + at + "avl.csv). Do not hand-edit; see [`README.md`](" + at + "README.md).", "",
          "## Summary", ""] + summary(b, children, avl, top) + [
          "", "## Body", ""] + indented(b, children, by_pn, top) + [
          "", "## Ground equipment", ""] + indented(b, children, by_pn, ground)
    if any(p["lifecycle"] == "UPG" for p in b.parts.values()):
        md += ["", "## Upgrade path — not in the structure", "",
               "Parts with lifecycle `UPG` ([upgrades](../../upgrades.md)): "
               "recorded so the requirement survives, placed in no assembly, so they carry no "
               "quantity and no mass.", "",
               "| Part number | Description | Cat | Maturity | Spec | Requirement |",
               "|---|---|---|---|---|---|"] + [
               "| `%s` | %s | %s | %s | %s | %s |" % (pn, p["description"], p["category"],
                                                     p["maturity"], p["spec_ref"], p["requirement"])
               for pn, p in sorted(b.parts.items()) if p["lifecycle"] == "UPG"]
    return errs, "\n".join(md) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true", help="verify, write nothing")
    a = ap.parse_args(argv)

    from datetime import datetime, timezone
    avl = read_csv(HERE / "avl.csv", AVL_FIELDS)
    errs, files, boms, said = [], {}, {}, []
    for version, (out, at) in OUT.items():
        b, top, ground = build(version)
        boms[version] = b
        ops = build_mbom(b, [top, ground])
        bad, md = render(b, top, ground, avl, ops, version, at)
        errs += ["%s %s" % (version, e) for e in bad + check_mbom(b, ops) + check_modules(b, avl)]
        files.update({out / "parts.csv": to_csv(PART_FIELDS, list(b.parts.values())),
                      out / "ebom.csv": to_csv(EBOM_FIELDS, b.lines), out / "EBOM.md": md,
                      out / "mbom.csv": to_csv(MBOM_FIELDS, ops), out / "MBOM.md": render_mbom(b, ops, version, at)})
        said += ["GEMs-%s" % version] + [l for l in summary(b, check_structure(b, [top, ground])[1], avl, top)
                                         if l.startswith("| ") and not l.startswith("| |")]
        said.append("MBOM: %d operations across %d routings\n" % (len(ops), len({o["assembly"] for o in ops})))
    errs += check_versions(boms)
    errs += check_avl(avl, {pn: p for b in boms.values() for pn, p in b.parts.items()})
    sbom = build_sbom(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    sbom_at = HERE / "sbom.cdx.json"
    sbom_ok = sbom_at.exists() and sbom_equal(sbom_at.read_text(encoding="utf-8"), sbom)

    if a.check:
        errs += ["%s is out of date — run build_bom.py" % p.relative_to(REPO) for p, text in files.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != text]
        if not sbom_ok:
            errs.append("sbom.cdx.json is out of date — run build_bom.py")
    for e in errs:
        print("ERROR " + e)
    if errs:
        return 1
    if not a.check:
        for p, text in files.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        if not sbom_ok:
            sbom_at.write_text(sbom, encoding="utf-8")
    print("\n".join(said))
    print("Checked; nothing written." if a.check else "Wrote parts.csv, ebom.csv, EBOM.md, mbom.csv, MBOM.md in %s, and sbom.cdx.json."
          % " and ".join(str(o.relative_to(REPO)) for o, _ in OUT.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
