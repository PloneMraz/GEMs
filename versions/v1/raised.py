# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
What GEMs-v1 raises over GEMs-v0, as the tools read it.

The tools hold GEMs-v0's figures. For GEMs-v1 they take the values below in
their place and run the same arithmetic, so the two versions cannot drift
apart. A value not listed is GEMs-v0's.

    python3 hardware/electrical/actuator_sizing.py --version v1
    python3 scripts/gems_budget.py --version v1
    python3 hardware/bom/build_bom.py            # writes both versions

SIZING goes to hardware/electrical/actuator_sizing.py, POINT to
scripts/gems_budget.py, SKELETON to hardware/sim-model/generate_urdf.py; the
bill of materials reads the first two.

Height is the one figure here that is not raised. GEMs-v0 has been 1.75 m since
2026-12-25 (plan D-22); GEMs-v1 was reckoned at 1.65 m and keeps it until its
mass and modules are reckoned again at 1.75.
"""

SIZING = {
    "HEIGHT": 1.65, "UPPER_ARM": 0.30, "FOREARM": 0.25,     # m
    "LENGTHS": {"TRUNK_FRAC": 0.536, "TRUNK_COM": 0.2857, "TRUNK_AHEAD": 0.0, "SHOULDER_HEIGHT": 0.335,
                "BAG_OUT": 0.31, "BAG_UP": 0.23, "BAG_ARMS": 0.33, "ROLL_ARM": 0.079,
                "THIGH": 0.40, "SHANK": 0.40, "HEEL": 0.125, "TOE": 0.125, "UPPER_ABOVE_HIP": 0.4357, "SHOULDER_ABOVE_HIP": 0.485},
    "REF_MASS": 102.3,          # the point of D-8 (2 h, 65% armour, 1.65 m), scripts/gems_budget.py; checked there

    # The joints that take a stronger module than GEMs-v0's.
    "JOINT_MODULE": {"knee": "EC-A13715-P1-12.67", "ankle_pitch": "RMD-X12-P20-320", "trunk_yaw": "EC-A6416-P2-25",
                     # and those of its arms, GEMs-v0's own until 2026-12-25 (plan D-23), for 15 kg in one hand
                     "shoulder_roll": "EC-A10020-P1-12", "shoulder_yaw": "EC-A8116-P1-18", "elbow": "EC-A8116-P1-18",
                     "wrist_yaw": "EC-A3814-H14-107", "wrist_pitch": "EC-A3814-H14-107", "wrist_roll": "EC-A3814-H14-107"},

    "ARM_RATIO_MAX": {"shoulder_roll": 15, "shoulder_yaw": 18, "elbow": 18},    # Plone, 2026-11-24 (hardware/electrical §6k)
    "PLANETARY_WRIST": (),

    # Arm payload, decided 2026-09-26 (hardware/electrical §6b), and the load
    # of two hands against the chest.
    "PAYLOAD_KG": 15.0,
    "PAYLOAD_ROLL_KG": 11.0,
    "SHOULDER_YAW_NM": 60.0,
    # GEMs-v1's hand is not chosen (plan D-6) and its lever stays the assumed one.
    # With GEMs-v0's hand, 0.110 m, 15 kg would ask wrist pitch more than its 20 Nm.
    "WRIST_TO_GRIP": 0.06,
    "HUG_KG": 20.0,
    "SHELF_KG": 5.0,
    "BAG_KG": 20.0,             # hanging from one hand; proposed, and more than trunk roll's module holds for long
    "BAG_STATUS": "proposed",

    # Peak torque, Nm per kg of body: running at 2.5 m/s (Fukuchi et al.).
    "PER_KG": {
        "hip_roll": 1.73,       # abduction peak (hardware/electrical §6g), 2026-11-23
        "knee": 2.79,           # stance peak (§6e; spec 02.6 row 5), 2026-11-23
        "ankle_pitch": 2.07,    # §6e, 2026-11-23
    },
    # RMS moment of running at 2.5 m/s, Nm per kg of body (§6e, Fukuchi et
    # al., participants 1-35, each one's cycle-averaged curve), for row 5's 60 s,
    # against HOLD_60S where the module has it and its continuous torque elsewhere.
    # Sagittal (Z) since 2026-11-23; hip roll and ankle roll from the frontal axis
    # (X, abduction/adduction) and hip yaw from the transverse (Y), added
    # 2026-11-23 (§6g). Trunk, arms, wrists, neck: no figure.
    "RUN_RMS": {"hip_pitch": 0.56, "knee": 0.96, "ankle_pitch": 0.77,
                "hip_roll": 0.65, "hip_yaw": 0.11, "ankle_roll": 0.08},
    # Output rpm (§6e): the knee's 11 rad/s in running, hip pitch's 7.4 rad/s
    # (the hip's highest in running at 2.5 m/s).
    "MIN_RPM": {"knee": 105.0, "hip_pitch": 71.0},
    # What else the knee's speed must reach, not sized to: 9.4 rad/s in balance
    # recovery and 6.9 walking at 1.0 m/s (§6e).
    "OTHER_RPM": [("knee", "balance recovery", 89.8), ("knee", "walking at 1.0 m/s", 65.9)],
}

POINT = {
    "height": 1.65,             # m
    "endurance": 2.0,           # h, free-running with a dock (D-8, 2026-09-26)
    "parallel": 5,              # 12 in series, 5 in parallel (D-4, 2026-11-24)
    "coverage": 0.65,           # armour, share of the skin area (D-8)
    "areal": 7.5,               # kg/m2 of armour shell, held at 7.5 (2026-11-22)
    "fixed": 20.0,              # kg
    "c_rate": 5.0,              # what the budget prices the pack's burst at
}

# The 1.65 m body, m, and the trunk of three coupled segments (plan D-9):
# GEMs-v0's own until 2026-12-25 (plan D-22 and D-23).
SKELETON = {
    "SEG": {
        "pelvis": dict(w=0.28, d=0.17, h=0.15),
        "spine_lumbar": dict(kind="box", w=0.32, d=0.20, h=0.11), "spine_thoracic": dict(kind="box", w=0.32, d=0.20, h=0.11),
        "torso": dict(w=0.32, d=0.20, h=0.21, at=(0.0, 0.0)),
        "head": dict(w=0.15, d=0.18, h=0.21, at=(0.0, 0.0)), "upper_arm": dict(r=0.045, h=0.30), "forearm": dict(r=0.038, h=0.25),
        "hand": dict(h=0.209),
        "thigh": dict(r=0.058, h=0.40), "shank": dict(r=0.047, h=0.40), "foot": dict(w=0.095, d=0.25, h=0.066, at=(0.0, 0.0)),
    },
    # the coupled trunk's lateral bend: the human range, and a target, provisional; GEMs-v0's frame stops at 20 deg,
    # and its cables stop yaw at 80
    # and the wrist its own range: no cable has been drawn in it
    "LIM": {"trunk_roll": (-0.52, 0.52), "wrist_pitch": (-1.22, 1.22), "wrist_roll": (-1.57, 1.57)}, "MECH": {"trunk_roll": (-0.79, 0.79), "trunk_yaw": (-1.57, 1.57)},
    "TRUNK": ("spine_lumbar", "spine_thoracic", "torso"), "WAIST": None, "NECK_PITCH": 0.0,
    "SHOULDER_WIDTH": 0.38, "SHOULDER_DROP": 0.095, "WRIST_OFFSET": 0.056, "DECLARED_REACH": 0.76, "DECLARED_HEIGHT": 1.65,
}
