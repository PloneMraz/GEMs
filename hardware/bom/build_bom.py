#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Generate the engineering BOM of the GEMs reference design, and check it.

    python3 hardware/bom/build_bom.py            # write parts.csv, ebom.csv, EBOM.md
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
from actuator_sizing import REF_MASS, JOINTS as SIZING_JOINTS, torque_table, module, densities  # noqa: E402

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
# UPG: on the upgrade path of spec 04.7, not in the baseline. Kept in the item
# master so the record survives, never placed in the structure: the baseline
# reserves no place for it (spec 04.7, 2026-11-22).
LIFECYCLE = {"CONCEPT", "UPG"}

# The module of each joint is declared at the joint (spec 02.6, 2026-11-23),
# held in actuator_sizing.py JOINT_MODULE: its mass is the maker's sheet's, and
# it is ranked first in avl.csv with the alternates. Only the leg and trunk
# density, derived from those modules, is quoted for a joint not yet sized.
LEG_DENSITY = densities()[0]
PACK_KWH, CELLS_KG = 2.42, 6.1            # 12 SA03 in series, 5 in parallel (D-4); gems_budget asks 2.46
ARMOUR_M2, ARMOUR_KG_M2 = 1.04, 7.5       # 65% of 1.6 m2; held at 7.5 (2026-11-22), see GEM-18010
SKIN_M2, FINE_CM2 = 1.60, 500             # skin area at 1.65 m and the fine region of spec 05.2
ORDINARY_CM2 = round(SKIN_M2 * 1e4 - FINE_CM2)
BODY_MASS_BUDGET = 102.3    # scripts/gems_budget.py at the D-8 point
# Masses read for the rank-1 candidate of a part (hardware/bom/README.md, "The
# fixed mass, bottom-up", 2026-11-23): (kg, basis). Only a figure the maker or a
# seller states for that part; comparables stay in the README, not here.
SOURCED_MASS = {
    "GEM-11100": ("0.045", "Connect Tech JCB022 datasheet: 45 g, board only"),
    "GEM-13120": ("0.21", "Orion Jr 2 specification: 7.6 oz, BMS only"),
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
    (13, "wrist_yaw", "harmonic", "arm"), (14, "wrist_pitch", "harmonic", "arm"),
    (15, "wrist_roll", "harmonic", "arm"), (16, "neck_yaw", "harmonic", "neck"),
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
# Joints whose module stands off its axis and drives it by a 1:1 parallelogram
# (hardware/mechanical/modules): what the linkage adds, and the load it carries;
# and the bearings an axis needs of its own (bearings.py), there and where the
# module's bearing is rated below the leg's load: how many, their load, and the
# mass of the one it was checked with.
LINKED = {"hip_roll": "1.97 kN each at 177 Nm on 45 mm cranks, 2.48 at the ends of the travel, 4.62 at the module's 330 Nm",
          "ankle_pitch": "2.35 kN each at 212 Nm on 45 mm cranks, 3.06 at the ends of the travel, 4.63 at the module's 320 Nm"}
AXIS_BEARING = {"hip_roll": ("2", "3.45 kN static each, one before and one behind the hip", "0.078", "SKF 6005"),
                "hip_pitch": ("1", "crossed-roller ring at the module's output: 13.06 kN static equivalent, of 2.73 kN across the axis and 434 Nm of bending", "0.35", "THK RB7013"),
                "hip_yaw": ("1", "crossed-roller ring under the module: 10.12 kN static equivalent, of 2.73 kN along the axis and 330 Nm across it", "0.3", "THK RB6013"),
                "ankle_pitch": ("2", "2.25 kN static each, one on either side of the ankle", "0.045", "SKF 61905"),
                "ankle_roll": ("2", "4.91 kN static each, one before and one behind the module", "0.13", "SKF 6205")}
LINK_CHILDREN = [
    (11, "Crank set, 1:1 linkage", "MFG", "MAKE", "1"),
    (12, "Rod with two rod ends, 1:1 linkage", "OTS", "BUY", "2"),
]

# Software carried as virtual part numbers: each image is a child of the board
# it is programmed into, so a shipped body records which image it carries.
# BUY: the manufacturer's image, configured and its version recorded.
SOFTWARE = [
    # pn, description, parent boards, spec_ref, make/buy
    ("GEM-40010", "Firmware image, actuator module (the manufacturer's)", "actuator modules", "plan F-3", "BUY"),
    ("GEM-40020", "Firmware image, real-time computer", "GEM-13230", "plan F-0 to F-11", "MAKE"),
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
CONSUMABLES = [
    ("GEM-50010", "Threadlocker, medium strength", "ML"),
    ("GEM-50030", "Thermal interface material", "G"),
    ("GEM-50040", "Adhesive, shell layer bonding", "ML"),
    ("GEM-50050", "Cable ties and heat-shrink", "SET"),
    ("GEM-50060", "Shipping crate and packaging", "SET"),
]


UPG_PARENTS = {"GEM-18080", "GEM-18090"}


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


def build():
    b = Bom()
    torque = {name: t for name, _, t, _ in torque_table(REF_MASS)}
    for pn, d, parent, ref, mb in SOFTWARE:
        upg = parent in UPG_PARENTS
        b.part(pn, d, "SW", mb, uom="EA", level="L0", ref=ref,
               notes=("Upgrade path: the board it runs on is UPG (spec 04.7)" if upg else
                      "Virtual part: version recorded at programming. Nothing built yet."),
               life="UPG" if upg else "CONCEPT")
    for pn, d, uom in CONSUMABLES:
        b.part(pn, d, "CONS", "BUY", uom=uom, level="L0", ref="MBOM only")

    # -- joints: one part number per joint type, shared left/right ---------
    for idx, name, red, _ in JOINTS:
        nm = torque.get(name)
        pn = module_pn(idx)
        b.part(pn, "Joint assembly, %s" % name.replace("_", " "), "ASSY", "MAKE",
               level="L1", ref="hardware/kinematics.md 1")
        for off, desc, cat, mb, ref in MODULE_CHILDREN:
            cpn = "GEM-2%02d%02d" % (idx, off)
            kw = {}
            if off == 10:
                n = ("reducer class per hardware/mechanical 2: %s" % red if red != "unassigned" else
                     "no reducer class assigned in hardware/mechanical 2")
                if "planetary" not in red:
                    n += "; conflicts with the planetary module family of hardware/electrical 2"
                if nm is None:            # declared, not yet sized
                    kw = dict(level="L1", req="torque not yet sized (D-9); >=%.0f Nm/kg over module mass" % LEG_DENSITY,
                              notes="Trunk lateral bend, added by D-9. No torque source yet; " + n)
                else:
                    mk, model, peak, cont, rpm, kg = module(name)[:6]
                    kw = dict(mass="%.3f" % kg,
                              basis="datasheet: %s %s" % (mk, model),
                              level="L2", req="%.0f Nm peak at %.1f kg of body (spec 02.6)" % (nm, REF_MASS),
                              notes=("D-2: %s %s declared at this joint (spec 02.6), %g/%g Nm peak/continuous, "
                                     "%g rpm at 48 V; alternates in avl.csv; not procured; " % (mk, model, peak, cont, rpm)) + n)
            b.part(cpn, "%s, %s" % (desc, name.replace("_", " ")), cat, mb,
                   uom="SET" if off == 9 else "EA", ref=ref, **kw)
            b.use(pn, cpn)
            if off == 10:
                b.use(cpn, "GEM-40010")
        for off, desc, cat, mb, q in LINK_CHILDREN if name in LINKED else ():
            kw = dict(req="rods: " + LINKED[name] if off == 12 else "arm 45 mm, a choice")
            b.use(pn, b.part("GEM-2%02d%02d" % (idx, off), "%s, %s" % (desc, name.replace("_", " ")), cat, mb,
                             uom="SET" if off == 11 else "EA", ref="hardware/mechanical/modules", **kw), q)
        if name in AXIS_BEARING:
            q, load, kg, model = AXIS_BEARING[name]
            b.use(pn, b.part("GEM-2%02d13" % idx, "Bearing, joint axis, %s" % name.replace("_", " "), "OTS", "BUY",
                             ref="hardware/mechanical/modules", req=load, mass=kg, basis="datasheet: " + model), q)

    # -- structure and sub-assemblies --------------------------------------
    S = lambda pn, d: b.part(pn, d, "MFG", "MAKE", level="L2",
                             ref="hardware/mechanical 1",
                             req="CFRP long members, 7075-T6 at joints",
                             notes="Section sizing IMPL; structure allowance 30.7 kg in total (gems_budget, f_str 0.30)")

    top = b.part("GEM-10000", "GEMs body, reference design A (2 h with dock, 65% armour, 1.65 m)",
                 "ASSY", "MAKE", level="L1", ref="spec 02.5; protocol/conformance-record.md",
                 req="%.1f kg derived body mass" % BODY_MASS_BUDGET)

    head = b.part("GEM-11000", "Head assembly", "ASSY", "MAKE", level="L1", ref="plan M-9")
    b.use(top, head)
    b.use(head, S("GEM-11010", "Head structure"))
    for pn, d, q, ref, req, mat in [
        ("GEM-11020", "Camera module, 4K 30 fps 12 bit", "2", "spec 05.3", "stereo pair; optical zoom, multispectral", "TM"),
        ("GEM-11030", "Thermal IR camera, 640x480 30 fps 16 bit", "1", "spec 05.3", "", "TM"),
        ("GEM-11040", "LiDAR / depth sensor, 300k points/s", "1", "spec 05.3", "", "TM"),
        ("GEM-11050", "Microphone, array element", "16", "spec 05.3", "16 ch, 48 kHz, 24 bit", "TM"),
        ("GEM-11060", "Electronic nose", "1", "spec 05.3", "5-30 ppb per compound, 5-10 s", "TM"),
        ("GEM-11070", "Taste analyser, lab-on-chip", "1", "spec 05.3", "batch-wise", "LAB"),
        ("GEM-11080", "Speaker and ultrasonic emitter", "1", "spec 05.3", "", "TM"),
        ("GEM-11090", "Micro facial and pupil actuator set", "1", "spec 05.3; kinematics 1.6", "", "LAB"),
    ]:
        b.use(head, b.part(pn, d, "OTS", "BUY" if mat == "TM" else "OPEN",
                           uom="SET" if pn == "GEM-11090" else "EA",
                           mat=mat, level="L1", ref=ref, req=req), q)
    b.use(head, b.part("GEM-11100", "Head sensor interface set", "OTS", "BUY", uom="SET",
                       mass=SOURCED_MASS["GEM-11100"][0], basis=SOURCED_MASS["GEM-11100"][1],
                       level="L0", ref="plan E-6",
                       notes="bought interface boards for the head sensors: which, IMPL (plan E-6)"))

    neck = b.part("GEM-12000", "Neck assembly", "ASSY", "MAKE", level="L1", ref="hardware/kinematics.md 1")
    b.use(top, neck)
    b.use(neck, module_pn(16))
    b.use(neck, module_pn(17))

    torso = b.part("GEM-13000", "Torso assembly", "ASSY", "MAKE", level="L1", ref="plan M-2")
    b.use(top, torso)
    b.use(torso, S("GEM-13010", "Pelvis structure"))
    b.use(torso, S("GEM-13020", "Torso structure, upper thorax"))
    b.use(torso, S("GEM-13021", "Spine segment structure, lumbar"))
    b.use(torso, S("GEM-13022", "Spine segment structure, lower thoracic"))
    b.use(torso, b.part("GEM-13023", "Spine coupling mechanism, three axes over three segments",
                        "MFG", "MAKE", uom="SET", level="L1",
                        ref="hardware/kinematics.md 1.4; plan D-9",
                        notes="Gearing, cable or elastic continuum element: IMPL"))
    b.use(torso, module_pn(8))
    b.use(torso, module_pn(7))
    b.use(torso, module_pn(18))
    b.use(torso, b.part("GEM-13030", "IMU, torso", "OTS", "BUY", level="L1",
                        ref="spec 05.3", req="1 kHz"), "", "count IMPL; at least 1")

    power = b.part("GEM-13100", "Power assembly", "ASSY", "MAKE", level="L1", ref="plan E-2")
    b.use(torso, power)
    stack = b.part("GEM-13110", "Cell stack", "ASSY", "MAKE", mass="%.1f" % CELLS_KG,
                   basis="cells only: 60 x 102 g, %.2f kWh (Amprius SA03)" % PACK_KWH,
                   level="L2", ref="spec 03.1; hardware/electrical 3", req="400-500 Wh/kg")
    b.use(power, stack)
    b.use(stack, b.part("GEM-13111", "Cell, durable tier", "OTS", "BUY", level="L2",
                        ref="spec 03.1; hardware/electrical 3", req="400-500 Wh/kg",
                        notes="SA03, 12 in series and 5 in parallel (D-4, D-5, 2026-11-24)"),
          "", "60: 12 in series, 5 in parallel")
    for pn, d, cat, ref, req, n in [
        ("GEM-13120", "Battery management system", "OTS", "plan E-2", "monitoring, balancing, protection",
         "bought, configured (plan F-9); 12 cells in series (D-4)"),
        ("GEM-13130", "Pack enclosure", "MFG", "plan M-2", "", ""),
        ("GEM-13140", "Supercapacitor bank", "OTS", "spec 03.2 measure 3", "burst power", ""),
        ("GEM-13150", "Pre-charge, contactor and fuse set", "OTS", "plan E-2", "30.0-50.4 V; 58 A continuous, 174 A for 30 s (D-4)", ""),
        ("GEM-13160", "DC-DC converter set, HV to logic rails", "OTS", "plan E-4", "HV to logic rails",
         "bought modules, one per rail: rails and count IMPL (plan E-4)"),
        ("GEM-13170", "Always-on rail regulator", "OTS", "spec 03.6", "tens of microwatts",
         "no bought part checked against the quiescent budget yet (2026-11-05)"),
    ]:
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(power, b.part(pn, d, cat, "MAKE" if cat != "OTS" else "BUY",
                            uom="SET" if pn in ("GEM-13150", "GEM-13160") else "EA", level="L1",
                            mass=m, basis=mb_, ref=ref, req=req, notes=n))

    compute = b.part("GEM-13200", "Compute assembly", "ASSY", "MAKE", level="L1", ref="plan E-5")
    b.use(torso, compute)
    for pn, d, cat, lvl, ref, req, n in [
        ("GEM-13210", "Edge AI module", "OTS", "L2", "hardware/electrical 4", "40-130 W, 128 GB", ""),
        ("GEM-13220", "Edge module carrier board", "OTS", "L1", "plan E-5", "",
         "bought; fit in the torso (mass, envelope, cooling) not checked"),
        ("GEM-13230", "Real-time computer, EtherCAT master", "OTS", "L0", "spec 07.2; firmware/README",
         "balance 500 Hz, reflex 10 ms", "D-3 open: which bought board; not the edge module"),
        ("GEM-13270", "CAN to EtherCAT bridge", "OTS", "L0", "plan E-3; hardware/electrical 5", "",
         "only while D-2's module speaks CAN; its latency counts in the 4.0 ms command stage"),
        ("GEM-13240", "Audit log storage, 2 TB", "OTS", "L1", "spec 07.6", "~1700 h full tier", ""),
        ("GEM-13250", "SDR front-end, 2 ch x 56 MHz", "OTS", "L1", "spec 05.3", "16 bit I/Q", ""),
        ("GEM-13260", "On-board computer (OBC), link-loss kernel", "OTS", "L0", "spec 07.5", "",
         "a small computer of its own, bought; stands by while the IPC is online"),
    ]:
        m, mb_ = SOURCED_MASS.get(pn, ("", ""))
        b.use(compute, b.part(pn, d, cat, "BUY" if cat == "OTS" else "MAKE", level=lvl,
                              mass=m, basis=mb_, ref=ref, req=req, notes=n),
              *(("", "per CAN bus segment, IMPL (bus load at the balance rate)")
                if pn == "GEM-13270" else ()))

    comms = b.part("GEM-13300", "Communications assembly", "ASSY", "MAKE", level="L1", ref="spec 01 Link")
    b.use(torso, comms)
    for pn, d, ref, req, lvl, n in [
        ("GEM-13310", "mmWave uplink radio, 60 GHz", "spec 01 Link", "~8 Gbps, ~1 ms PHY", "L1", ""),
        ("GEM-13320", "Fallback link module, LEO / cellular", "spec 01 Link", "", "L1", ""),
        ("GEM-13330", "Low-power beacon radio", "spec 06.5", "quiescent power; RSIL C5", "L0", "D-7 open"),
        ("GEM-13340", "Spatial RF sensing front-end", "spec 05.3", "Wi-Fi / mmWave CSI", "L1", ""),
    ]:
        b.use(comms, b.part(pn, d, "OTS", "BUY", level=lvl, ref=ref, req=req, notes=n))
    b.use(comms, b.part("GEM-13350", "Secure element", "OTS", "BUY", level="L0",
                        ref="spec 06.2; spec 06.3", notes="D-7 open"),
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
        hand = b.part(hand_pn, "Hand assembly, %s, 5 DOF" % side, "ASSY", "MAKE", level="L1",
                      ref="hardware/kinematics.md 1.2", notes="minimum configuration, D-6")
        b.use(arm, hand)
        b.use(hand, S("GEM-%d" % (14910 + o), "Hand structure, %s" % side))
        b.use(hand, b.part("GEM-%d" % (14920 + o), "Finger actuator, %s" % side, "OTS", "BUY",
                           level="L0", ref="hardware/kinematics.md 1.2",
                           notes="torque not derived"), "5")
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
        b.use(leg, b.part("GEM-%d" % (16040 + o), "Foot contact sensing, %s" % side, "OTS", "BUY",
                          level="L0", ref="spec 06.6; plan F-4"))

    shell = b.part("GEM-18000", "Shell and protection assembly", "ASSY", "MAKE", level="L1",
                   ref="spec 04; spec 02.4")
    b.use(top, shell)
    # Baseline, inside out (spec 04, 2026-11-22): padding, armour shell,
    # tactile skin, outer textile. Every layer is bought or GEMs-designed
    # integration (CLAUDE.md §2); what is LAB waits on the upgrade path.
    b.use(shell, b.part("GEM-18110", "Impact padding, foam, pinch points and heat break", "MATL", "BUY",
                        uom="M2", level="L2", ref="spec 04.1",
                        req="pinch points; armour shell <= 70 C over hot modules (spec 04.1)",
                        notes="areal density IMPL: thickness not set; candidates in avl.csv"),
          "", "coverage IMPL (plan M-8)")
    b.use(shell, b.part("GEM-18120", "Impact protector set, knees, elbows, shoulders, hips, back",
                        "OTS", "BUY", uom="SET", mass="1.10",
                        basis="maker's data sheets, typical: 4 x 106 g knee/elbow, 2 x 95 g shoulder, "
                              "2 x 75 g hip (D3O Diablo L2); 336 g back (D3O BP4 L1, size M)",
                        level="L2", ref="spec 04.1; spec 02.6 row 8",
                        req="EN 1621-1 Level 2 at the limbs, EN 1621-2 Level 1 at the back, "
                            "held provisionally (2026-11-23) until a fall model sizes the protection; at the knees "
                            "also one-knee kneeling, up to 1.20 kN static (2026-11-24, spec 04.1), no maker figure",
                        notes="upper service temperature not stated by the maker, over modules to 100 C "
                              "(plan M-11); held on the body by GEMs integration (plan M-8); candidates in avl.csv"))
    b.use(shell, b.part("GEM-18010", "Armour shell, moulded hybrid laminate, UHMWPE and aramid spike plies",
                        "MFG", "BUY", uom="M2", mass="%.1f" % ARMOUR_KG_M2,
                        basis="per m2, held at 7.5 (2026-11-22); data sheets give 5.80 UHMWPE + 1.42 aramid = 7.22",
                        level="L2", ref="spec 02.4; spec 04.2; hardware/mechanical 3",
                        req="NIJ HG2 (formerly IIIA) + NIJ 0115 spike level 1, tested to, not certified; "
                            "aramid plies outer, UHMWPE inner (spec 04.2); "
                            "no fire standard of its own, UHMWPE <= 70 C continuous (spec 04.4)",
                        notes="moulded per segment in one part by an armour manufacturer to the GEMs drawing (plan M-7); candidates in avl.csv"),
          "%.2f" % ARMOUR_M2, "65% of 1.6 m2")
    b.use(shell, b.part("GEM-18140", "Tactile skin, large-area modules, body", "OTS", "BUY",
                        uom="M2", level="L1", ref="spec 04.3; spec 06.6",
                        req="contact force per point over the body (spec 06.6); "
                            "spec 05.2 density, ~20/cm2 at 1 kHz, is UPG",
                        notes="mass not stated by the vendor; candidates in avl.csv"),
          "%.2f" % (ORDINARY_CM2 / 1e4), "ordinary region of spec 05.2")
    b.use(shell, b.part("GEM-18130", "Outer textile cover set, aramid fabric", "MFG", "MAKE",
                        uom="SET", mass="%.2f" % (0.200 * SKIN_M2),
                        basis="fabric only: 200 g/m2 over %.1f m2, seams and fastenings not counted" % SKIN_M2,
                        level="L2", ref="spec 04.3; spec 04.4",
                        req="fabric to EN ISO 15025 limited flame spread (spec 04.4; NFPA 1970 is UPG with spec 01 group 3); removable; "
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
                             "not yet chosen; candidates in avl.csv"),
          "7", "2 intake, 2 exhaust, 1 per lower leg, 1 for the compute branch")
    b.use(vent, b.part("GEM-18520", "Air filter media, slot filters", "MATL", "BUY", uom="M2",
                       level="L1", ref="spec 04.8",
                       req="on every intake and exhaust slot; flame retardant; ~1 m/s face velocity",
                       notes="mass per m2 not stated by the candidate's maker; replacement interval IMPL "
                             "(maintenance, spec 04.8); candidates in avl.csv"),
          "0.14", "intake and exhaust of each branch at 1 m/s face velocity, 1.0 m/s walking")
    b.use(vent, b.part("GEM-18530", "Duct and module shroud set", "MFG", "MAKE", uom="SET",
                       level="L0", ref="spec 04.8; plan M-11",
                       req="spine duct along the coupled trunk segments; shrouds at the hip, knee and ankle modules",
                       notes="geometry from plan M-2 and M-11; drawn by GEMs, made by a bought service"))

    # Upgrade path (spec 04.7): in the item master, not in the structure.
    for pn, d, cat, ref, req in [
        ("GEM-18020", "Sense-and-heal layer, e-skin and self-healing polymer", "MATL", "spec 04.7", "600% stretch"),
        ("GEM-18030", "Variable-stiffness layer, MR / ER / jamming", "MATL", "spec 04.7", "2-30x modulus, ms"),
        ("GEM-18050", "Electrochromic colour layer", "MATL", "spec 04.7", "~1-5 s"),
        ("GEM-18060", "Tactile taxel, fine region (hands, face)", "OTS", "spec 05.2; spec 04.7",
         "~%d at ~300/cm2 over ~%d cm2" % (FINE_CM2 * 300, FINE_CM2)),
        ("GEM-18070", "Tactile taxel, ordinary region", "OTS", "spec 05.2; spec 04.7",
         "~%d at ~20/cm2 over ~%d cm2" % (ORDINARY_CM2 * 20, ORDINARY_CM2)),
        ("GEM-18080", "Tactile readout electronics", "OTS", "plan E-7; spec 04.7",
         "~%d taxels" % (FINE_CM2 * 300 + ORDINARY_CM2 * 20)),
        ("GEM-18090", "Shell field driver (MR coils / ER HV / electrochromic)", "OTS", "plan E-10; spec 04.7", ""),
    ]:
        b.part(pn, d, cat, "OPEN", uom="M2" if cat == "MATL" else "EA", mat="LAB",
               level="L0", ref=ref, req=req, life="UPG",
               notes="Upgrade path: not in the baseline structure, no place reserved")

    harness = b.part("GEM-19000", "Harness assembly", "ASSY", "MAKE", level="L0", ref="plan E-12")
    b.use(top, harness)
    for pn, d in [("GEM-19010", "Joint bus cable set (EtherCAT, CAN segments)"),
                  ("GEM-19020", "CAN FD sensing bus cable set"),
                  ("GEM-19030", "HV power distribution cable set"),
                  ("GEM-19040", "Sensor link cable set (camera, LiDAR, audio)")]:
        b.use(harness, b.part(pn, d, "CABLE", "MAKE", uom="SET", level="L0",
                              ref="hardware/electrical 5"))

    dock = b.part("GEM-30000", "Dock, seat form, with charging contacts", "ASSY", "MAKE",
                  level="L1", ref="spec 03.5", notes="Ground equipment; not part of the body")
    b.use(dock, S("GEM-30010", "Dock structure"))
    b.use(dock, b.part("GEM-30020", "Charging contact set", "OTS", "BUY", uom="SET",
                       level="L1", ref="spec 03.5"))
    b.use(dock, b.part("GEM-30030", "Dock charger", "OTS", "BUY", level="L0",
                       ref="plan E-2", notes="bought; charges under the BMS's control"))

    for pn, _, parents, _, _ in SOFTWARE:
        if parents.startswith("GEM-") and parents not in UPG_PARENTS:
            b.use(parents, pn)

    # structural fasteners per assembly, drawn from the CAD once it exists
    for pn, p in list(b.parts.items()):
        if p["category"] == "ASSY" and not pn.startswith("GEM-2") and pn != "GEM-13110":
            fpn = pn[:-2] + "99"
            b.use(pn, b.part(fpn, "Fastener set, %s" % p["description"].split(",")[0].lower(),
                             "OTS", "BUY", uom="SET", level="L0", ref="plan M-5",
                             notes="Contents from the CAD (plan M-1, M-5)"))
    return b, top, dock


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

    for asm in sorted(children):
        p = b.parts[asm]
        if asm.startswith("GEM-2") and p["category"] == "ASSY":          # joint
            name = p["description"].split(", ", 1)[1]
            steps = [("Adapter", "Prepare adapter", None),
                     ("Actuator module", "Mount actuator module to adapter; thermal interface", "GEM-50030"),
                     ("Joint torque sensor", "Install joint torque sensor at the output", None),
                     ("Bearing, joint axis", "Press the axis's bearings into their brackets; fit the joint's link between them", None),
                     ("Crank set", "Fit cranks to the output and to the joint", None),
                     ("Rod with", "Fit rods between the cranks; set both to one length", None),
                     ("Fastener set", "Fasten and torque to drawing", "GEM-50010")]
            have = [b.parts[l["child"]]["description"] for l in children[asm]]
            steps = [x for x in steps if x[0] not in ("Bearing, joint axis", "Crank set", "Rod with") or any(d.startswith(x[0]) for d in have)]
            for key, text, cons in steps:
                l = line(asm, key)
                op(asm, "WC-JNT", text, l["child"], l["qty"], l["qty_basis"])
                if cons:
                    op(asm, "WC-JNT", "(consumable) %s" % b.parts[cons]["description"],
                       cons, "", AS_CONSUMED)
            op(asm, "WC-CAL", "Encoder zero offset and bus address, %s" % name)
            op(asm, "WC-CAL", "Joint torque sensor calibration")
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
        if asm == "GEM-18000":
            op(asm, wc, "(consumable) %s" % b.parts["GEM-50040"]["description"],
               "GEM-50040", "", AS_CONSUMED)
        if asm == "GEM-19000":
            op(asm, wc, "(consumable) %s" % b.parts["GEM-50050"]["description"],
               "GEM-50050", "", AS_CONSUMED)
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
# Two roles, kept apart. Reference implementations are the specifications the
# on-body code is checked against. Design tools produce and check the design;
# they are never part of the body, so CycloneDX scope "excluded" marks them.
REFERENCE, TOOL = "reference-implementation", "design-tool"
SBOM_SOURCES = [
    # path, CycloneDX type, role, description, depends on
    ("reference/audit_log.py", "library", REFERENCE, "Audit log: format, hash chain, Merkle batches, verifier", []),
    ("reference/agency.py", "library", REFERENCE, "Body differentiation by efference copy (RSIL R2): BODY_CAUSED, HOST_REACTED, ENV_PUSHED; golden model for the firmware port", ["reference/audit_log.py"]),
    ("hardware/electrical/actuator_sizing.py", "application", TOOL, "Joint torque table and actuator sizing", []),
    ("scripts/gems_budget.py", "application", TOOL, "Mass-energy-power budget model and spec check", ["hardware/electrical/actuator_sizing.py"]),
    ("protocol/assess.py", "application", TOOL, "Conformance assessment of the simulated body", ["reference/audit_log.py", "reference/agency.py", "scripts/gems_budget.py"]),
    ("hardware/sim-model/generate_urdf.py", "application", TOOL, "URDF generator and audit", []),
    ("hardware/mechanical/skeleton/generate_skeleton.py", "application", TOOL, "CAD skeleton generator (FreeCAD) and audit against the URDF", ["hardware/sim-model/generate_urdf.py"]),
    ("hardware/bom/build_bom.py", "application", TOOL, "EBOM, MBOM and SBOM generator and check", ["hardware/electrical/actuator_sizing.py"]),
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
                errs.append("parts: %s is UPG and placed in the structure: the baseline reserves no place (spec 04.7)" % pn)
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
            kg, BODY_MASS_BUDGET, "complete" if complete else "**incomplete**, blanks count as zero"),
    ]


def render_mbom(b, ops):
    md = ["# Manufacturing BOM — routings", "",
          "Generated by [`build_bom.py`](build_bom.py). Do not hand-edit; see "
          "[`README.md`](README.md#mbom). Every EBOM line is consumed by exactly one "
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


def render(b, top, dock, avl, ops=()):
    errs, children = check_structure(b, [top, dock], {o["consumes"] for o in ops if o["consumes"]})
    by_pn = defaultdict(list)
    for a in avl:
        by_pn[a["part_number"]].append(a)
    md = ["# Engineering BOM — indented view", "",
          "Generated by [`build_bom.py`](build_bom.py) from `parts.csv`, `ebom.csv` and "
          "`avl.csv`. Do not hand-edit; see [`README.md`](README.md).", "",
          "## Summary", ""] + summary(b, children, avl, top) + [
          "", "## Body", ""] + indented(b, children, by_pn, top) + [
          "", "## Ground equipment", ""] + indented(b, children, by_pn, dock) + [
          "", "## Upgrade path — not in the structure", "",
          "Parts with lifecycle `UPG` ([spec 04.7](../../spec/04-shell.md#47-upgrade-path)): "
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
    b, top, dock = build()
    ops = build_mbom(b, [top, dock])
    parts_csv = to_csv(PART_FIELDS, list(b.parts.values()))
    ebom_csv = to_csv(EBOM_FIELDS, b.lines)
    avl = read_csv(HERE / "avl.csv", AVL_FIELDS)
    errs, md = render(b, top, dock, avl, ops)
    errs += check_avl(avl, b.parts)
    errs += check_mbom(b, ops)
    sbom = build_sbom(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    files = {"parts.csv": parts_csv, "ebom.csv": ebom_csv, "EBOM.md": md,
             "mbom.csv": to_csv(MBOM_FIELDS, ops), "MBOM.md": render_mbom(b, ops)}
    if a.check:
        for name, text in files.items():
            p = HERE / name
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                errs.append("%s is out of date — run build_bom.py" % name)
        p = HERE / "sbom.cdx.json"
        if not p.exists() or not sbom_equal(p.read_text(encoding="utf-8"), sbom):
            errs.append("sbom.cdx.json is out of date — run build_bom.py")
    for e in errs:
        print("ERROR " + e)
    if errs:
        return 1
    if not a.check:
        for name, text in files.items():
            (HERE / name).write_text(text, encoding="utf-8")
        p = HERE / "sbom.cdx.json"
        if not p.exists() or not sbom_equal(p.read_text(encoding="utf-8"), sbom):
            p.write_text(sbom, encoding="utf-8")
    print("\n".join(l for l in summary(b, check_structure(b, [top, dock])[1], avl, top)
                    if l.startswith("| ") and not l.startswith("| |")))
    print("MBOM: %d operations across %d routings" % (len(ops), len({o["assembly"] for o in ops})))
    print("\n%s." % ("Checked; nothing written" if a.check else
                     "Wrote parts.csv, ebom.csv, EBOM.md, mbom.csv, MBOM.md, sbom.cdx.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
