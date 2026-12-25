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

**The foot stands forward of the ankle**, 85 mm behind it and 166 ahead. The concept draws less heel, 56 mm, which did not [hold the body](#the-heel); so the heel stands out 29 mm further than drawn. Until 2026-12-25 the ankle stood over the foot's middle. A slim ankle needs it: ankle roll's module lies ahead of the joint, in the instep. The instep is 100 mm high there, fuller than drawn.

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

**The foot was then moved 29 mm back** (Plone, the same day), from 56 mm behind the ankle and 195 ahead to 85 and 166, its length kept. On the first, pushed backward at 0.6 m/s in [simulation](../../simulation/README.md#how-it-catches-itself), the body caught itself by one step in 2 draws of 20 and fell in 10; on the second in 17, and fell in 2; in sixty draws, 47 and 9. Why is [below](#the-heel).

## The heel

Looked into on 2026-12-25, at Plone's request: how a robot's heel can look like a person's and still hold the body. **Plone then chose 85 mm behind the ankle and 166 ahead**; this section says from what.

**How far feet reach behind the ankle.** The robots' are measured by us on the shapes in the models that [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) publishes, commit `0b8773a`: the part of the foot within 4 mm of a flat floor, against the axis of ankle pitch. The people's are from the markers of 51 people standing, in Fukuchi et al.'s [walking dataset](https://doi.org/10.7717/peerj.4640), the length of the foot reckoned from the ball of the foot by ANSUR II's proportion.

| Foot | Behind the ankle | Ahead | Behind, of the whole |
|---|---|---|---|
| **People**, 102 feet | 58 ± 6 mm, to the marker on the heel | — | **22%** |
| **GEMs-v0** | 85 | 166 | **34%** |
| GEMs-v0, first drawn | 56 | 195 | 22% |
| Unitree H1, the foot's outline | 65 | 175 | 27% |
| Apptronik Apollo | 56 | 161 | 26% |
| PNDbotics Adam Lite | 72 | 170 | 30% |
| Unitree G1 | 66 | 142 | 32% |
| Fourier N1 | 70 | 136 | 34% |
| Booster T1 | 102 | 122 | 45% |
| PAL TALOS | 111 | 100 | 53% |

H1's sole touches the floor from 53 mm behind the ankle, 23%, its heel being rounded. **So the heel first drawn was a person's, and robots mostly take a longer one.** People do not hold themselves by the heel either: in [Fujimoto et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3735801) young adults could bring the pressure under their feet only 3.7% of the foot's length behind the ankle, and 65% ahead of it.

**What other designs do besides**: a rounded heel, softened by a slit or a damper, takes the blow of the step and rolls the foot forward ([Mithra](https://www.mdpi.com/2313-7673/10/10/675), which names LOLA's heel damper too). That serves walking. Mithra's authors found that the foot's shape did little for leaning, 3° backward for theirs. A toe joint helps forward, not backward.

**The same body on other feet**, in simulation, nothing else changed; the controller and the errors drawn are the same. Pushed backward at 0.6 m/s, one step enough; then the other tasks over the first twelve draws:

| Behind, ahead, mm | Backward | Fell | Forward | Sideways | Fast walk |
|---|---|---|---|---|---|
| 56, 195, as first drawn | 2 of 20 | 10 | 10 of 12 | 8 of 12 | 3 of 6 |
| 75, 180 | 12 of 20 | 4 | 11 of 12 | 8 of 12 | 8 of 12 |
| 85, 175 | 17 of 20 | 1 | 11 of 12 | 8 of 12 | 12 of 12 |
| **85, 166**, as long as the first: **chosen** | **17 of 20** | 2 | 10 of 12 | 9 of 12 | 12 of 12 |
| 100, 195 | 8 of 12 | 4 | 6 of 6 | 2 of 6 | 6 of 6 |

- **The heel is the cause of most of what was lost with D-23**, backward and in the fast walk. About 30 mm more behind the ankle brings most of it back; at 100 mm it was no better. With a dozen draws or two a difference of two or three means nothing.
- **Sideways it changes nothing**, so what was lost there comes from elsewhere.
- **The foot did not grow**: it moved 29 mm back under the ankle. The roll module in the instep ends 113 mm ahead of the ankle and still fits. A heel of 85 mm is 34% of the foot, as in the N1, and stands out behind the calf by that much more than the concept draws.
- **What it cost.** The posture for falling forward and the one for kneeling had to be [searched again](../../simulation/README.md#how-it-falls). The squat with 12 kg asks the knee 110 Nm, 98 before, by the [sizing table](../../electrical/README.md): with the toes shorter the body leans less far forward over them.
- **Not run**: a rounded heel, which touches the floor over less than its outline.

## Open

- The wrist, and the calf at its module, stand furthest outside the drawing.
- The elbow's own bearing, 0.6% over its rating at the peak, reckoned with the lighter wrists: accepted as it is, or given a second bearing.
- Not placed: the 14 joint locks, none chosen; the stop request button; the charging inlet; the inertial unit; the BMS's current sensor; the antennas; harness, ducts and filters. The air for the calf's module has to cross the knee from a fan in the thigh.
- Bolted joints, screws and pins of the new modules; the structure itself.
- A pack in three places: its wiring through the hip's joints, its fuses, how the BMS sees it, and what a fall on the thigh does to the cells.
