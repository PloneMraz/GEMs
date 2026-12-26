# Kinematic configuration

The specification declares envelopes; this declares a point on them. Joint count and reach are not capability ranges — a body has the joints it has — so they are fixed here rather than in `spec/`.

Everything below is a **declared configuration**, not a derived constraint. A different configuration satisfying the same envelopes is a different body, not a wrong one.

## 1. Degrees of freedom

| Group | DOF | Arrangement |
|---|---|---|
| **Legs** | **12** | 6 × 2 — hip roll, pitch, yaw; knee; ankle pitch, roll |
| **Arms** | **14** | 7 × 2 — shoulder pitch, roll, yaw; elbow; wrist yaw, pitch, roll |
| **Trunk** | **3** | lateral bend, pitch, yaw — one waist joint in GEMs-v0; in GEMs-v1 each spread over three coupled segments, one actuator per axis (see 1.4) |
| **Neck** | **2** | yaw, pitch |
| **Core total** | **31** | |
| **Hands** | **2 × 5 … 2 × 21** | declared separately — see 1.2 |

### 1.1 Why seven-DOF arms

Six DOF positions and orients an end effector. The seventh makes the arm redundant: the same hand pose is reachable through a range of elbow positions, so the arm can work around an obstacle, or around a person, without giving up the pose it is holding.

That redundancy is not a convenience here. Group 4 of [spec 01](../spec/01-architecture.md#application-frame) puts safe human contact at the core, and a non-redundant arm in contact with a person has exactly one way to hold a pose — if that way is blocked, it must break contact or force through.

Reference point: a real 1.2 m humanoid ships 5-DOF arms and 25 DOF total, with no hands. This configuration is a step up in exactly the places the application frame asks for.

### 1.2 Hands, and why they are counted apart

A human hand carries roughly 21 DOF. Two of them would nearly double the whole body's joint count, so hands are declared as their own tier with a range:

| Configuration | DOF per hand | Suits |
|---|---|---|
| **Minimum** | 5 | Grasp and release, coupled fingers, independent thumb |
| **Moderate** | 10–12 | Group 2 — daily manipulation and moderate precision |
| **Anthropomorphic** | up to 21 | Full human dexterity |

**GEMs-v0's hands are the minimum tier, bought: two Linker Hand O6** (Plone, 2026-12-24; plan D-6). Each has six actuated joints — two for the thumb, one for each finger — and five more that follow them by linkage. The fingers do not spread. What it was chosen for, and what about it is open, is in [spec 02.6](../spec/02-structure-and-motion.md#hands-and-fine-work).

For later versions, which one is fitted is `⟦CTRL⟧`. The hands are the single largest lever on total joint count, and a specification that folded them into one number would hide that.

### 1.3 The working figure

Budgets elsewhere in this repository use **43 joints**: the **core 31 plus GEMs-v0's hands (2 × 6)**, since 2026-12-24. Before the hand was chosen they used 41, with the least a hand can have (2 × 5).

| Configuration | Logged joints | Full-tier log rate |
|---|---|---|
| Core only | 31 | 248 kB/s · 2.0 Mbps · 0.89 GB/h |
| Core + minimum hands | 41 | 328 kB/s · 2.6 Mbps · 1.18 GB/h |
| **Core + GEMs-v0's hands** | **43** | **344 kB/s · 2.8 Mbps · 1.24 GB/h** |
| Core + anthropomorphic hands | 73 | 584 kB/s · 4.7 Mbps · 2.10 GB/h |

Even the largest configuration is **0.5%** of GEMs-v0's link of about 1 Gbps ([spec 01](../spec/01-architecture.md#link)). Joint count is not a bandwidth problem; it is a mass and reliability problem.

### 1.4 The trunk is a spine, not a waist

**This is GEMs-v1's trunk.** Since 2026-12-25 GEMs-v0 has one waist joint instead (Plone, [plan D-23](../plan/PLAN.md#3-decisions-that-block-everything-else)): lateral bend in the pelvis' front, 15 mm above the pelvis frame, pitch 112 mm higher, and yaw under a rigid chest, each with its own module on its own axis. It gives up the spine's spread of the motion for a trunk that can be laid out with bought parts and holds the pack, the computers and the fans in one chest. Everything below is the three-segment spine.

In a human the trunk does not turn at one joint. Rotation is spread over many vertebrae, most of it through the thoracic spine; the lumbar spine barely turns at all, its facet joints set against it ([Anatomy Standard](https://www.anatomystandard.com/biomechanics/spine/rom-of-spine.html)). A single yaw joint at the waist turns the body exactly where a human does not, and at large angles reads as a figure twisted at one seam.

**Decision D-9, 2026-09-26: a coupled multi-segment spine.** The trunk is three segments — lumbar, lower thoracic, and the upper thorax that carries the shoulders, the neck and the battery pack. Each of three axes — yaw, pitch and lateral bend — has **one actuator**, and a coupling mechanism (gearing, cable or an elastic continuum element; `⟦IMPL⟧`) spreads its motion over the three segments. The motion is distributed like a spine's; the actuator count is that of a three-axis waist.

Rejected: one actuator per segment per axis, the approach of musculoskeletal humanoids such as Kotaro and Kenshiro. It is the most flexible, but those designs report poor controllability and low load capacity, and nine trunk actuators would break the actuator mass budget (`f_act`).

**An implemented precedent for the coupling.** The Flexinoid spine (Ali and Abdullah, *Scientific Reports* 2025; [`electrical/sources/`](electrical/sources/)) is a five-vertebra tensegrity column — rigid struts, TPU cables, a spherical joint at each level — with pitch and roll driven by **two actuators in the lumbar region** through tendons and series elastic elements, the tensegrity transmitting the motion up the column. Per vertebra 25° flexion and ±10° lateral bend, ±30° lateral bend in total; unpowered it carries 15 kg passively. Two differences from this body: its yaw is a separate revolute joint at the shoulder mount, where here yaw is the third coupled axis; and its lateral range is a third of the 90° targeted here. It shows the mechanism class works at human scale, not that these figures do.

**A caution on cable coupling, from the same literature.** The 3-DOF tendon-driven waist of Wang et al. (*Advanced Robotics* 2023; specification restated in *Mech. Mach. Theory* 216:106220, 2025) couples three actuators through wires and pulleys. Under a 10 kg torso surrogate at 80°/s, wire slack put the path **63 mm** off the unloaded reference, and the authors added a spring gravity-compensation module to recover accuracy. For the coupling mechanism here — still `⟦IMPL⟧` — that is evidence against plain cable coupling at this body's trunk mass, and for either geared coupling or cable coupling with pretension and gravity compensation. Spring compensation of trunk pitch and roll also serves the energy measure of spec 03.2 (series elastic elements storing what gravity would otherwise cost).

The coupling ratio between segments is `⟦IMPL⟧`. The simulation model spreads each axis equally; the human distribution — most rotation thoracic, little lumbar — is the reference the mechanical design should move toward. The battery pack sits on the top segment, rigid with the shoulders, so the spine turns beneath it.

**Lateral bend is new with this decision.** It is sized, with the other two trunk axes, from measured human trunk strength per kilogram ([`electrical/`](electrical/README.md#6a-trunk-lateral-bend-torque--research-2026-09-26)): 0.95 Nm/kg, 79 Nm at GEMs-v0's 77.9 kg, its height counted, and 97 at GEMs-v1's 102.3 (91 Nm at the 96 kg point of that date).

### 1.5 Range of motion: mechanism, not biology

The body's joint limits are set by what the mechanism allows, not by human range of motion. Wider travel gives the real-time code more ways to turn the body before impact — the way animals twist to protect what is vulnerable — and fewer moments of being pinned at a limit exactly when a reaction is needed. Human range stays available as a **profile**, not as the mechanism.

| Tier | Where | Whose |
|---|---|---|
| **Mechanical travel** | URDF `<limit>` | The body's capability — declared here |
| **Soft limit** | URDF `<safety_controller>` | The operator's or controller's choice (`⟦CTRL⟧`). The model ships the human range as the default profile |

Design targets for mechanical travel, total range — decided 2026-09-26, to be revised by simulation and, if it happens, by assembly:

| Joint | Human range (soft default) | Mechanical target |
|---|---|---|
| Shoulder pitch | 240° | **250°** |
| Shoulder roll | 200° | **220°** |
| Elbow | 150° | **200°** — 50° past straight |
| Hip pitch | 150° | **170°** — 50° of extension; 90 until 2026-12-24, when [hip roll's bearings](mechanical/modules/README.md#bearings-2026-12-24) were found to stop it at 52 |
| Knee | 140° | **200°** — 60° past straight |
| Trunk yaw | 90° | GEMs-v0: **160°**, 80 to each side (Plone, 2026-12-26), 180 before: past that [the waist's cables](mechanical/frame/README.md#the-waists-cables) meet the frame. GEMs-v1: **180°**, spread over three segments (60° each) |
| Trunk lateral bend | 60° | GEMs-v0: **40°**, 20 to each side (Plone, 2026-12-25), the soft limit too: there trunk pitch's module [meets hip roll's](mechanical/frame/README.md#how-far-the-joints-turn), and no task simulated asks for more than 12 to a side; to the left only 15 while the trunk is bent forward more than 45° (Plone, 2026-12-26), for the waist's cables. GEMs-v1: **90°** — provisional, not sourced |
| Trunk pitch | 90° | 90° — no change proposed |
| Neck | 150° yaw, 80° pitch | unchanged: radar and Wi-Fi sensing cover what is behind |
| All others | human | equal to human until the mechanical design says otherwise |

Where flexion is already bounded by segments meeting — a forearm against an upper arm near 150° — the added travel is on the other side of straight.

**Locks are separate from limits.** A lock that holds a joint ([spec 03.2](../spec/03-energy.md#32-energy-measures), measure 4) engages at a chosen angle — the knee at 0° for standing, fourteen joints at the angles of the posture for [the stop command](../spec/07-firmware-and-software.md#78-the-stop-command) — and is independent of the mechanical travel beyond it. Two conditions follow from separating them: a lock whose release would let the joint pass straight must be **engaged without power** (spring-applied), since a knee that can pass 0° collapses if the lock opens on power loss; and it must carry the full static load path.

### 1.6 Not counted as joints

GEMs-v1's facial micro-actuators and pupil actuation ([spec 05.3](../versions/v1/spec/05-sensing.md#53-channels)) are not structural joints: they carry no load, need no torque sensing, and are not logged per-joint. They are declared with the sensing channels they serve.

## 2. Reach and segment lengths

For a ~1.75 m body (Plone, 2026-12-25, [plan D-22](../plan/PLAN.md#3-decisions-that-block-everything-else)), taken from ordinary human proportion and scaled by height. It was 1.65 m from 2026-09-26 (D-8), and GEMs-v1 is still reckoned there. The arm, the shoulders and the foot are those of [GEMs-v0's frame](mechanical/frame/README.md) (D-23); the legs are the 1.65 m body's times 1.75/1.65. [`raised.py`](../versions/v1/raised.py) holds GEMs-v1's lengths.

| Measure | Declared |
|---|---|
| Shoulder to fingertip | **~0.74 m** — with GEMs-v0's hand, 177 mm long |
| Shoulder to elbow | 0.265 m, 0.318 before D-23 |
| Elbow to wrist | ~0.265 m |
| Wrist roll to the hand's face | 0.034 m — the wrist roll module's radius of 28 mm and a plate, `⟦IMPL⟧`, drawn here and made by a service, no bought one being found (plan D-18): four M3 on a 20 mm square at the hand, by its manual |
| Wrist roll to grip centre | **0.112 m** — a handle of 25 to 40 mm settles 74 to 79 mm past the hand's face |
| Shoulder to grip centre | **0.64 m** — the lever a held object acts on |
| Elbow to grip centre | 0.38 m |
| Between the shoulder joints | 0.34 m |
| Shoulder height | **1.405 m** above the ground: 80% of the height, where the frame puts it. GEMs-v1's is 82% of its height, as since 2026-11-24, from women of 1.63–1.67 m in ANSUR II, whose acromion is at 1.353 m, the mean of 442 ([data](https://www.openlab.psu.edu/ansur2/)) |
| Wrist pitch to wrist roll | **0.059 m**, 0.056 in GEMs-v1, along the forearm, pitch above roll — since 2026-11-24, so that each axis has room for its own module ([modules](mechanical/modules/README.md#wrist-hip-and-shoulder-2026-11-24)); the three wrist axes no longer meet at one point, and the elbow-to-wrist 0.265 m is to the roll axis |
| Hip joint spacing | **0.18 m**, centre to centre — held as a constraint since 2026-11-24, and not widened with the height: hip roll's torque in walking grows with it ([electrical §6h](electrical/README.md#6h-walking-heat-by-speed-and-the-hip-roll-lever--m-11-2026-11-24)) |
| Hip to knee | ~0.424 m |
| Knee to ankle | ~0.424 m |
| Foot | 0.251 m, **0.085 behind the ankle and 0.166 ahead** (Plone, 2026-12-25, D-23): the heel is what [holds the body when it is pushed backward](mechanical/frame/README.md#the-heel). It was 0.056 and 0.195 for part of that day, and before it the ankle stood over the foot's middle |

The **0.74 m** figure is full reach. The arm-torque sizing of [spec 02.6](../spec/02-structure-and-motion.md#26-actuation-and-manipulation) uses the **0.64 m** grip-centre lever.

**The hand is longer than was assumed** (2026-12-24). Until the hand was chosen, the grip was put 0.06 m from the wrist and the fingertips 0.11, which made the lever 0.61 m and the reach 0.66 on the 1.65 m body. The Linker Hand O6 is 177 mm long, and it hangs below the wrist roll module, not at its centre. Where a handle settles was found by closing the hand on cylinders in [its maker's simulation model](https://github.com/linker-bot/linker-sim-assets); it was not measured on a hand. GEMs-v0's arm modules hold the longer lever with room to spare. GEMs-v1's wrist pitch would not: with 15 kg in this hand it would be asked about 26 Nm, and it holds 20. That version keeps the old 0.06 m, as an assumption, until its own hand is chosen.

## 3. What this configuration commits elsewhere

| Declared here | Consumed by |
|---|---|
| 43 logged joints | Full-tier log rate, [spec 06.4](../spec/06-audit-surface.md#64-audit-log) |
| 43 joints × 4 channels | Proprioception channel, [spec 05.3](../spec/05-sensing.md#53-channels) |
| Joint count and gearing | `f_act`, [spec 02.2](../spec/02-structure-and-motion.md#22-the-four-coefficients) — still `⟦IMPL⟧`, because count alone does not fix mass |
| 0.64 m shoulder-to-grip, 0.38 m elbow-to-grip | Arm torque, [spec 02.6](../spec/02-structure-and-motion.md#26-actuation-and-manipulation) |
| Joint count | Module count in [firmware](../firmware/ARCHITECTURE.md) |

> **Joint count does not fix `f_act`.** More joints means more actuators, but a joint's actuator is sized by the torque it carries, and an ankle carries nothing like a wrist. The actuator mass fraction stays `⟦IMPL⟧` until parts are chosen; what this document fixes is how many there are, not what they weigh.

## 4. Open

| `⟦IMPL⟧` | Depends on |
|---|---|
| Joint range of motion, per joint — the mechanical travel actually achieved, against the targets of 1.5 | Mechanical design |
| GEMs-v1's spine coupling mechanism and ratios | Mechanical design (D-9) |
| Reducer ratio, per joint | Actuator selection |
| Segment mass distribution | Structural design |
| Hand configuration fitted | `⟦CTRL⟧` — see 1.2 |
