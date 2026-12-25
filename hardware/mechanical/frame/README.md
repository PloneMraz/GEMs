# GEMs-v0's frame

![The frame from the front, the side, the back and three-quarters, with the concept's outline as blue rings](media/gems-frame-views.webp)

Every part GEMs-v0 carries inside, in its place, before any shell is drawn (Plone, 2026-12-25; plan D-21 and [D-23](../../../plan/PLAN.md#3-decisions-that-block-everything-else)): 31 joint modules, the bearings and the linkages, 48 cells, the computers and power parts, seven fans, the head's sensors. The blue rings are the concept's outline at 1.75 m, its foot set flat.

> **What this is, and what it is not yet.** It is a layout, checked for what overlaps and how far each joint turns. The URDF, the sizing of the modules, the simulation and the bill of materials follow it since 2026-12-25. Plates, tubes and brackets are illustration: they show where the structure can pass, not parts to make, and none has been reckoned for strength.

| File | Contents |
|---|---|
| [`frame.py`](frame.py) | The list of parts, the joints, the checks: `python3 frame.py`, `--loads`, `--outline`. Needs numpy |
| [`generate_frame.py`](generate_frame.py) | Builds the list in FreeCAD, checks the solids against each other again, writes the two files below |
| [`gems-frame.step`](gems-frame.step) | The frame in CAD, 283 solids, modules as their envelopes |
| [`frame.csv`](frame.csv) | Where each part stands, millimetres above the floor, and its size |
| [`render_frame.py`](render_frame.py) | The pictures, in Blender |

## What Plone decided, and what came of it

| Decided 2026-12-25 (D-23) | In the CAD |
|---|---|
| One waist joint in place of three coupled segments | Roll in the pelvis' front at 1.092 m, pitch at 1.194, yaw under a rigid chest. The trunk leans 30° to one side and 25° to the other, 6 before, of 45 declared; it bends and turns all it is asked |
| EC-A4315-P2-36 at shoulder roll, shoulder yaw and elbow | Shoulders 412 mm across with the cover, 537 before, 367 drawn |
| EC-A4310-P2-36 at the wrist | 82 mm across with the cover, about 88 before, 50 drawn: still the part furthest from the drawing |
| Upper arm 265 mm long | Shoulder to fingertip 0.741 m |
| Ankle pitch's module higher in the calf, one rod behind the leg | 275 mm above the ankle, 200 before. Ankle 68 mm across with the cover, 111 before, 56 drawn |
| Knee module up in the thigh, with rods | **Did not work out; it stays on the knee** (Plone), see below |

**Why the knee keeps its module.** Its 200° of travel need two rods a quarter turn apart, each in a layer of its own, and a rod has to run parallel to its cranks or it meets them as it passes the middle. So the knee has to be as wide as the crank at the module: about 1.3 times the drawing. With the module on the knee it is 1.13 times as wide and 1.23 as deep, with no rods, no second pair of bearings, and all its travel.

## What it holds

![The chest from the front](media/gems-frame-chest.webp)

![The chest and the waist from behind](media/gems-frame-back.webp)

- **All 48 cells**, 24 in the chest and 12 in each thigh, where the knee's module left a bay free. In the chest alone, with walls, brackets and electronics counted, only 24 go in. Fewer cells would not only shorten the run: at the 3C the cell may give for 30 s, four in parallel make 142 A, against a peak of 139 A, and two would make 71.
- **In the chest:** the BMS, the compute module, the OBC, the power board in two parts, three fans at the back.
- **In the pelvis:** the contactor and relays, the CAN bridges, two fans at the rear.
- **In the head:** the router, the real-time PC, both cameras, the microphones, the loudspeaker. Neck pitch sits at the height of the ears and neck yaw inside the neck.
- **In each thigh:** 12 cells and the leg's fan, which had been meant for the calf.

Sizes marked *assumed* in `frame.csv` have no source: the carriers of the compute module and the OBC, the real-time PC, the power board, the contactor with its relays, the bridges, the reading camera, the microphones' board, the loudspeaker.

## Against the concept's outline

With 5 mm of cover a side:

| | Across | Front to back |
|---|---|---|
| Shoulders | 1.12 | |
| Chest | 0.94–1.04 | 0.97–1.23 |
| Hips, above the joint | up to 1.17 | up to 1.27 |
| Waist | inside | up to 1.15 |
| Upper arm, elbow, forearm | 1.14–1.16 | 0.90–1.16 |
| Wrist | 1.64 | 1.42 |
| Thigh, above the knee | up to 1.12 | inside |
| Knee | 1.13 | 1.23 |
| Calf, at its module | 1.23–1.35 | 1.21 |
| Ankle | 1.21–1.34 | 1.31 |
| Head, neck | inside | inside |

**The foot stands forward of the ankle**, 56 mm behind it and 195 ahead, as the concept draws it. Until 2026-12-25 the ankle stood over the foot's middle. A slim ankle needs it: ankle roll's module lies ahead of the joint, in the instep. The instep is 100 mm high there, fuller than drawn.

## How far the joints turn

One joint at a time, the others out of its way, in steps of 5°, everything in the frame against everything else. All reach what is declared but two:

| Joint | Declared | Clear | What stops it |
|---|---|---|---|
| Shoulder roll, inward | −40° | −13° | the upper arm against the shoulder pitch module in the chest |
| Trunk roll | ±45° | −30 to 25° | the trunk pitch module against the hip roll modules |

Seven postures are clear too: a deep squat, sitting, a crate held before the chest, the hands together before the chest, reaching up, leaning and turning, the legs apart.

## What the bearings carry

Peaks of the sizing table, the ground at 2.72 body weights as in [`../modules/`](../modules/README.md#bearings-2026-12-24):

| | Asked | Rated | Ratio | Wanted |
|---|---|---|---|---|
| Ankle rod end, SKF SA 10 C | 3.69 kN | 9.15 kN, half its static rating | 2.5 | 1 |
| Ankle pitch, SKF 6005, was 61905 | 3.42 kN | 6.55 kN | 1.9 | 1.5 |
| **Ankle pitch module's own**, the rod pulling on it from one side | force and bending as shares of ENCOS's ratings, added: 0.85 at the ends of the travel | 1 | **1.18** | 1 |
| Ankle roll, one RB6013 ring | 5.21 kN | 24.3 kN | 4.7 | 2 |
| Waist roll, 61905 | 2.53 kN | 4.30 kN | 1.7 | 1.5 |
| Waist yaw, RB7013 | 4.35 kN | 27.7 kN | 6.4 | 2 |
| Shoulder roll, 61905 | 0.82 kN | 4.30 kN | 5.2 | 1.5 |
| Shoulder yaw module's own | 1.07 kN | 1.89 kN | 1.8 | 1 |
| **Elbow module's own**, bending | 28.2 Nm | 28 Nm | **0.99** | 1 |

**One rod costs what two did not**: a pair pushes and pulls and leaves no force on the module, a single one hangs on it. The module's peak of 330 Nm would put 10.5 kN on the rod end at the ends of the travel, so the firmware has to hold ankle pitch to about 285 Nm. The sizing table asks 116.

![The leg](media/gems-frame-leg.webp)

## Settled the same day

Plone approved three things the CAD had raised (2026-12-25): **24 of the 48 cells in the thighs**, 12 in each; **the knee's module on the knee**; **the foot forward of the ankle**.

**What the foot costs.** In [simulation](../../simulation/README.md#how-it-catches-itself) the body pushed backward at 0.6 m/s now catches itself by one step in 2 draws of 20 and falls in 10, where the body before it managed 19. The foot is the likeliest cause, not a proven one.

## Open

- The wrist, and the calf at its module, stand furthest outside the drawing.
- The elbow's own bearing, 0.6% over its rating at the peak, reckoned with the lighter wrists: accepted as it is, or given a second bearing.
- Not placed: the 12 joint locks, none chosen; the stop request button; the charging inlet; the inertial unit; the BMS's current sensor; the antennas; harness, ducts and filters. The air for the calf's module has to cross the knee from a fan in the thigh.
- Bolted joints, screws and pins of the new modules; the structure itself.
- A pack in three places: its wiring through the hip's joints, its fuses, how the BMS sees it, and what a fall on the thigh does to the cells.
