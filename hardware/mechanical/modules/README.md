# Joint modules in CAD

The joint modules of GEMs-v0, seven models that [spec 02.6](../../../spec/02-structure-and-motion.md#26-actuation-and-manipulation) declares, drawn from their makers' installation drawings; the bearings of the legs, how a module is joined to its joint, and its screws — plan [M-1 and M-2](../../../plan/PLAN.md#m--mechanical).

> **Where the modules stand in GEMs-v0 is in the [frame](../frame/README.md) since 2026-12-25** ([plan D-23](../../../plan/PLAN.md#3-decisions-that-block-everything-else)). The first layout, of 2026-11-24, is told here as well: GEMs-v1 keeps it, and its files are in [that version's CAD](../../../versions/v1/cad/README.md). The hip was the same in both until the same day, when GEMs-v0's was given [room for the joint locks](../frame/README.md#the-parts-placed-last): its hip pitch module stands 16 mm further out than drawn on this page, its hip yaw module 12 lower, its hip roll module 9 further out and 8 higher. The loads and the travel below are of that hip; GEMs-v1's come with `--version v1`. The sections on the wrist, the ankle, what the layout shows and the pack are of that layout, on bodies of 1.65 and 1.75 m; the pictures are of the 1.65 m one. What is said here without naming a version holds for both.

![The 31 joint modules on the segment envelopes](media/gems-modules-whole.webp)

| File | Contents |
|---|---|
| [`generate_modules.py`](generate_modules.py) | The modules' dimensions, the layout, the generator in FreeCAD, and the audit |
| [`bearings.py`](bearings.py) | The leg's bearings, at the three axes of the hip and the two of the ankle: places, loads, the shapes round them, and how far the hip turns past them; the last needs numpy |
| [`fasteners.py`](fasteners.py) | The screws and pins at each module's faces against its peak torque |
| `gems-modules.step` | Generated — the seven modules, each as its body, cover and output, in millimetres |
| [`render_modules.py`](render_modules.py) | The Blender scene behind the files of `media/` |
| [`pack_fit.py`](pack_fit.py) | How many pouch cells fit in each part of the trunk around the modules, and the pack cell by cell; GEMs-v1's layout only; needs numpy |
| `media/` | Of the layout before the frame: `gems-module-layout.glb`, for a viewer on the web; a turntable in WEBM; eight stills in WebP |

```bash
python3 hardware/mechanical/modules/generate_modules.py          # build, audit, write
python3 hardware/mechanical/modules/generate_modules.py --check  # build and audit, write nothing
python3 hardware/mechanical/modules/bearings.py                  # the bearings' loads and the hip's travel; needs numpy
python3 hardware/mechanical/modules/fasteners.py                 # screws and pins; GEMs-v0 only
python3 hardware/mechanical/modules/pack_fit.py --version v1 --turn   # the joints turned, the pack against the modules; needs numpy
# the others take --version v1
```

Needs FreeCAD 1.1, as the skeleton does. `gems-modules.step` is a drawing of bought parts for layout, not a manufacturing file, and not the makers' own CAD, which was not obtained.

## What is read, and what is not

Diameters, lengths, bolt counts, pitch circles and thread depths are read off the installation drawings: the ENCOS manual V3.13, [electrical ref 35](../../electrical/README.md#7-references), and for GEMs-v1's ankle MyActuator's XV4 sheet, ref 34. What the drawings do not print is scaled from them and is illustration: the cooling fins, the angles of the bolt circles, and what each entry of `MODULES` names under `scaled`. SEmotor's sheet prints only the envelope, Φ78 × 65 mm, so everything else of the trunk roll module is illustration. The connectors, the cables and the screws are not drawn.

**The layout is not a design.** Each module lies on its joint's own axis and slides along it until it clears its neighbours, but for hip roll and ankle pitch, which stand above theirs and drive them by a parallelogram of rods. The trunk's three sit on the axes of different coupled segments. The two linkages, the leg's bearings and what holds them are drawn as illustration; there is no other structure. What a layout this plain is good for is showing what fits.

## Wrist, hip and shoulder, 2026-11-24

The first layout of the day, every module driving its own axis directly, did not fit at three places. Each is changed (Plone):

- **Wrist.** Three Φ53 × 78.5 mm modules cannot share one point: wrist roll stood 69 mm out in front and left 6° of bend toward it. **The pitch axis is now 56 mm above the roll axis** ([kinematics §2](../../kinematics.md#2-reach-and-segment-lengths)), one diameter and the gap, so each axis carries its module, pitch and roll across the limb, yaw along it. The price is that the three axes no longer meet: the arm's inverse kinematics loses the closed form a spherical wrist gives and is solved numerically. Wrist pitch's lever to the grip is 166 mm with GEMs-v0's hand (2026-12-24): 6 kg held level asks it 11.0 Nm, hand and roll module included, within the 20 Nm it is declared at and the 7′00″ its stall table holds that for. GEMs-v1's 15 kg asks 18.0 at the 116 mm assumed before a hand was chosen, and would ask 25.6 on this one.
- **Hip roll.** Behind the hip, it stood 90 mm out of the pelvis, and the URDF's thigh, 116 mm across, would have touched it at 7° of extension, against a declared target of 90 (50 since 2026-12-24); the module check alone had said 28, because it does not move the segments. **It is now in the pelvis, above the hip pitch module**, and drives the roll axis, 138 mm below, by a parallelogram whose ratio is 1: for 102 Nm, two rods on 45 mm cranks carry 1.13 kN each at the middle of the travel and 1.43 at its ends; at the module's 330 Nm peak, 3.67 and 4.62. The rods and rod ends are to be bought, the cranks are GEMs' own integration. Since 2026-12-24 the rods run behind the hip, and the module stands 22.5 mm further back, its output to the rear ([bearings](#bearings-2026-12-24)).
- **Shoulder.** The joint stood level with the base of the neck, 1.446 m up, and its modules 62 mm above the torso. Women of 1.63–1.67 m in [ANSUR II](https://www.openlab.psu.edu/ansur2/) have the acromion at 1.353 m (442 of 1986; the female file). **The shoulders are now at 1.35 m** ([kinematics §2](../../kinematics.md#2-reach-and-segment-lengths)); nothing stands above the torso or beside the head, and the wrist hangs at 0.80 m, where the same file has 0.805. Reach overhead drops by 95 mm.

The trunk's modules were rearranged to make room: pitch on the middle segment's axis, yaw and roll on the upper's.

## Ankle, 2026-12-24

**In GEMs-v0 this changed on 2026-12-25** ([plan D-23](../../../plan/PLAN.md#3-decisions-that-block-everything-else)): the module stands 275 mm above the ankle and drives it by one rod behind the leg, the pitch axis runs on 6005 bearings and ankle roll on one RB6013 ring ([frame](../frame/README.md#what-the-bearings-carry)). What follows is GEMs-v1's ankle, with the figures it had in GEMs-v0.

**The ankle pitch module is in the calf, 200 mm above its axis** (Plone, 2026-12-24). On the axis, 66 mm above the floor, a drum of Φ124 left 4 mm for the sole: with the ankle rolled and pitched to the ends of its travel it stood 7 mm through the sole, and with the foot flat it met the floor once the shank leaned about 6° to the side. The check of modules against modules could not see it; [GEMs-v0](../../simulation/README.md#what-it-touches), whose modules touch the floor, did.

![The knee, calf and ankle modules, with the ankle's linkage](media/gems-modules-leg.webp)

- **The height** has room between about 100 mm, where the foot turned 50° down would meet the drum, and 210 mm, where the thigh would with the knee bent to 140°. At 200 it keeps 9 mm from the thigh's envelope, and most of its mass is nearer the knee.
- **The linkage** is a parallelogram of ratio 1, so torque, speed and travel are the module's own: two rods, one pushing while the other pulls, on 45 mm crank arms that stand square to the rods at the middle of the travel, 10° of toes down. At the joint's 124 Nm each rod carries 1.38 kN, 1.80 at the ends of the travel; at the module's 330 Nm peak, 3.67 and 4.77.
- **Rods and rod ends are bought**, and chosen for GEMs-v0 on 2026-12-25 ([below](#rods-and-rod-ends-2026-12-25)).
- **Ankle roll moves to the middle of the ankle**, where the drum was, with 38 mm under it at every angle of the foot. It no longer stands out behind the heel.
- **The width** is 101 mm at the ankle, drum and linkage lying evenly about it: the module stands 8 mm inboard and the rods run outside. A person's ankle is 69 across.

What it costs, and what is open: play in four rod ends on top of the reducer's; the structure of the shank, which has to pass the drum; and **the foot's edges, which may stand no higher than 22 mm above the floor under the rods and the bearings**, or they meet them when the foot rolls 20°. The URDF draws the foot as a box 70 mm high.

## Bearings, 2026-12-24

A module on its own axis brings a bearing with it. Hip roll and ankle pitch are driven from a distance, so their axes need bearings of their own, and **each has one on both sides**. Hip yaw's and ankle roll's modules sit on their axes, but ENCOS rates the bearing inside them, an EC-A4315-P2-36, for 1.89 kN and 28 Nm (manual V3.13), and the bending there is many times that. **They have bearings of their own as well** (Plone, 2026-12-24). So has hip pitch, decided for GEMs-v1: there the bearing in its EC-A10020-P2-24, rated for 6.76 kN and 300 Nm, was asked 293 Nm by the mean runner and 334 by the highest.

**GEMs-v0 needs hip pitch's ring as well.** By the runners' sum, which has it run though it does not, the module's own bearing would be asked 237 Nm by the mean runner and 271 by the highest, of 300, which had left the ring in doubt. But in the [recovery step](../../simulation/README.md#how-it-catches-itself) sideways, simulated on 2026-12-24, it would be bent by 305 to 325 Nm in all eight runs looked at, mostly hip roll's torque.

![The hips from behind: hip roll's modules, rods, rear bearings and the keel between the legs](media/gems-modules-hipback.webp)

![The ankles: a bearing on either side of the ankle, one before and one behind the roll module](media/gems-modules-ankle.webp)

| Axis | Where | Load, static | Bearing | Rated | Margin, least asked |
|---|---|---|---|---|---|
| Hip roll | 79 mm before and behind the hip | 3.13 kN on one | SKF 6005, 25 × 47 × 12 mm | 6.55 kN | 2.1, 1.5 |
| Hip pitch | one ring at the module's output, 54 mm outward of the hip's middle | 12.61 kN equivalent | THK RB7013, crossed rollers, 70 × 100 × 13 mm | 27.7 kN | 2.2, 2.0 |
| Hip yaw | one ring under the module, 190 mm below the hip | 9.83 kN equivalent | THK RB6013, crossed rollers, 60 × 90 × 13 mm | 24.3 kN | 2.5, 2.0 |
| Ankle pitch, before D-23 | 43.5 mm inside and 48 mm outside the ankle | 1.99 kN on one | SKF 61905, 25 × 42 × 9 mm | 4.30 kN | 2.2, 1.5 |
| Ankle roll, before D-23 | 58 mm before and 43 mm behind the ankle | 4.54 kN on one | SKF 6205, 25 × 52 × 15 mm | 7.80 kN | 1.7, 1.5 |

The ankle's two rows are GEMs-v0's at 83.7 kg; its own are now in the [frame](../frame/README.md#what-the-bearings-carry).

**These five were chosen for GEMs-v0**, sealed on both sides (Plone, 2026-12-25, [plan D-20](../../../plan/PLAN.md#3-decisions-that-block-everything-else)): 6005-2RSH, RB7013UU, RB6013UU, 61905-2RS1 and 6205-2RSH. Since D-23 the frame uses the first four, the 6005 at the ankle's pitch axis too and the RB6013 at ankle roll; the 6205 is GEMs-v1's alone. **How long they last** is no question of rolling fatigue. In three of its simulated walks — at 0.5 m/s, faster, and with 12 kg in a crate — with each axis's torque read moment by moment, a ground force of 1.2 body weights throughout and a swing counted by its angle, the shortest rated life is about 880,000 h, at hip pitch. That reckoning does not cover the wear of a bearing that only trembles: hip roll swings 1 to 3° in those walks. Balls that never change places wear a groove, and no maker's figure for it was found.

**The load** is the ground's force at its highest in running, 2.72 body weights, 2.08 kN, together with the peak torque of the neighbouring module that crosses the axis: 330 Nm of hip roll at hip pitch and hip yaw, 75 Nm from ankle roll at ankle pitch, 330 from ankle pitch at ankle roll. GEMs-v0 does not run, so this is an upper bound for its gait, and the two peaks need not fall together. Its recovery step, on the 1.65 m body, was put to the same bearings moment by moment, sixteen runs: up to 2.4 kN under the sole, with the least margin at ankle roll, 1.6 times, stepping backward, and 2.0 or more at every other bearing added here. The knee, which turns on its module's own, was bent by up to 233 Nm of the 300 it is rated for, stepping sideways. Ankle roll was bent by up to 360 Nm for a moment, stepping backward, above the 330 taken here; its small module's own bearing, below, would go from 40% of its rating to 41. The 2.72 is the hardest single step in the 31 trials at 2.5 m/s of Fukuchi et al.'s [running dataset](https://doi.org/10.7717/peerj.3298), counted from the treadmill's vertical force; the runners' own medians reach 2.61. The ground's horizontal force is left out.

**The ratings and margins.** The 6005 is from [its sheet](https://cdn.shopify.com/s/files/1/0749/0302/8007/files/SKF_6005_specification.pdf), the 61905 and 6205 from a [page of SKF's catalogue](https://baa.vn/document/type-6-skf-bac-dan-cau-ranh-sau-don-day-d25-30mm-12079-catalog.pdf), the rings and their formula, `P0 = Fr + 2M/dp + 0.44 Fa`, from [THK's catalogue](https://cdn.shopify.com/s/files/1/1148/4670/files/Cross_Roller_Ring_-_Catalog.pdf). THK asks at least 2 to 3 under impact, and recommends 7 for long life, which this is far from. The 1.5 for ball bearings under peak loads, some permanent deformation accepted, is a [distributor's table](https://coolenbearings.com/tech/rolling-bearings/bearing-size/bearing-size-selection-based-static-load); it asks 2 where none is accepted, which ankle roll's 1.7 would not meet. A fall, and wear under a small swing that reverses at every step, are not checked.

**Around the hip:**

- **Hip roll's rear bearing hangs between the two rods.** The front one is held by a bracket from the middle, off a keel between the legs, 20 mm thick in GEMs-v0 and 24 in GEMs-v1: a bracket from above would stand in the way of the thigh.
- **The thigh starts lower.** So that it passes in front of and behind the bearings, nothing of it but its arm comes within 99 mm of the hip, and down to 166 mm it is no wider than 80. Hip yaw's module sits 34 mm lower for it, in a sleeve that carries the ring at its lower end; the ring's housing is 98 mm across, inside the thigh's envelope of 116.
- **The thigh hangs from the pitch module's output by an arm on the outer side**, 3 mm from the wrist of an arm hanging straight down. The hips are 295 mm across there, against 356 in ANSUR II. In GEMs-v0, since the locks were given room, 327 mm, and its arms have to hang at least 4° out; they do hang 7.
- **The ring takes 14 mm between the pitch module and that arm.** The module moved 12 mm inward for it and the arm 3 mm outward, which halved the gap to the wrist, from 6 mm. Hip roll's module moved 4 mm outward and 2 up, so that the two pass 3.3 mm apart, 1.7 before. How far the hip turns did not change.

**Around the ankle**, the width does not change. The foot is a yoke, hung on a bearing before the roll module and one behind it; their housings reach 30 mm below the ankle and leave 36 for the foot and its sole.

**In bending**, as solid sections under the static load: the front bracket sees 65 MPa, hip yaw's sleeve 49, and **the thigh's arm 135**, 85 × 12 mm carrying 275 Nm sideways, 119 and 242 before it moved out for the locks; the recovery step sideways puts up to 336 through it, about 165 MPa. No material is chosen and fatigue is not checked.

**How far the hip turns**, with 3 mm kept to the bearings, their brackets, the keel, the link and the rods, in steps of 2.5°:

| Leg out (+) or in (−) | Flexion, of 120° | Extension, of 50° |
|---|---|---|
| −30° | 50° | 60° |
| −20° to +20° | 120° | 60° |
| +30° | 110° | 60° |
| +45° | 102° | 60° |

Extension was not looked at past 60°. **In GEMs-v1 it stops at 52°**, where the thigh's arm meets hip roll's outer crank; GEMs-v0's arm passes outside it since the locks were given room. The declared target was 90 and is 50 since (Plone, 2026-12-24): with flexion 170° in all, against about 150 in a person ([kinematics](../../kinematics.md)). An arm outside the rods would reach 90, and cut 12 mm into the hanging wrist. In the simulation's tasks and falls the hip never extends past 26°.

**The knee's module still carries the leg on its own bearing**, asked at its output face for the ground's force and the frontal moment of running, 0.97 Nm/kg as the runners' mean, 1.70 the highest:

| Module | Rated | Asked, mean runner | Highest runner |
|---|---|---|---|
| Knee, EC-A10020-P2-24 | 6.76 kN, 300 Nm | 2.08 kN, 164 Nm | 221 Nm |

It holds.

## Rods and rod ends, 2026-12-25

Chosen by Plone, [plan D-20](../../../plan/PLAN.md#3-decisions-that-block-everything-else). Hip roll and ankle pitch have two rods a side, the same but for their length. **In GEMs-v0 the ankle has one rod instead since D-23**, about 205 mm long on M10 rod ends, SKF SA 10 C, asked 3.69 of the 9.15 kN permitted ([frame](../frame/README.md#what-the-bearings-carry)); how long those last was not reckoned.

| Part | Chosen for GEMs-v0 | What it says |
|---|---|---|
| Rod end, two to a rod | SKF SA 8 C with a right-hand thread, SAL 8 C with a left-hand one | 12.9 kN static, 5.85 dynamic, 30 g; under a load that reverses, half the static rating is permitted, **6.45 kN** ([SKF's catalogue](https://cdn.skfmediahub.skf.com/api/public/0901d19680154a05/pdf_preview_medium/0901d19680154a05_pdf_preview_medium.pdf), table 2) |
| Rod | MISUMI LBMFN8, 1045 steel, both ends tapped M8, one left-hand and one right-hand ([catalogue](https://us.misumi-ec.com/pdf/fa/2019/2019_US_3666.pdf)) | ordered in steps of 1 mm: 140 mm at the ankle, 78 at the hip, with 12 mm of each end screwed in; turning it sets the length |

- **Strength.** The largest load, at the module's 330 Nm and the end of the travel, is 4.78 kN at the ankle and 4.62 at the hip, about three quarters of what SKF permits. The simulated walks reach 1.21 and 1.43.
- **The ankle's rod ends wear out.** They have a sliding layer, not balls. By SKF's formula for it, with its factor for a load that reverses at every step, they last **3,400 to 9,000 h** of walking with the load weighted by the path it slides, and 740 to 1,700 h if the walk's highest load never let up. They are to be inspected and replaced; the interval is open. At the hip, which hardly swings, it is 60,000 h or more. SKF lets this layer carry 2.34 kN when the load reverses at that rate: the walks stay under it, GEMs-v1's running does not.
- **The rods are thicker than drawn**: 13 mm across their flats and 15 across their corners, against the 10 of the CAD. At the ankle, with the foot at the end of its travel, they pass the outer bearing's housing at 2.1 mm by a corner and 3.1 by a flat. At the hip, with the leg 45° out, the rod passes the rear bearing's housing at **0.7 mm** by a corner and 1.7 by a flat, 3.2 as drawn; up to 40° it keeps 3. Those housings are an illustration, and their drawing has to give the room.
- **Mass**, by our own reckoning: about 0.22 kg a rod with its ends and nuts at the ankle and 0.15 at the hip, 1.45 kg for the eight. It had not been counted.

## How a module is joined to its joint, 2026-12-24

At hip pitch, hip yaw and ankle roll two bearings sit on one axis, the joint's and the one inside the module. Bolted fast at both ends they share the load by their stiffness, and the module's is by no means the softer: at hip pitch it would take more of the bending than the ring put there to relieve it. So something between them has to give in every direction but the turning one.

![Sections through the three joints: a thin plate holds hip pitch's housing by its front; two thin discs stand between the output and what it turns at hip yaw and ankle roll](media/gems-modules-joining.webp)

- **Hip pitch: the housing is held by its front alone**, by a 1.5 mm steel plate on its ten M4, clamped in the roll link by a tab before and one behind. The plate stands 11 mm from the ring's middle, so when the ring tilts the housing tilts with it, and its rear is free. The output is bolted fast to the thigh's arm.
- **Hip yaw and ankle roll: two steel discs**, 0.3 mm thick and 9 mm apart, joined at their rims, between the output and what it turns. The housing is bolted fast. The coupling is the same part at both, 53 mm across and 14.5 long with the flange it turns. At hip yaw it fits inside the ring; at ankle roll it moved the front bearing 8.5 mm forward.

| Module | Rated | Bolted fast | As joined | On its bearing |
|---|---|---|---|---|
| Hip pitch, EC-A10020-P2-24 | 6.76 kN, 300 Nm | 154% | **72%** | 4.44 kN, 18 Nm |
| Hip yaw, EC-A4315-P2-36 | 1.89 kN, 28 Nm | 538% | **17%** | 0.16 kN, 3 Nm |
| Ankle roll, EC-A4315-P2-36 | 1.89 kN, 28 Nm | 598% | **33%** | 0.29 kN, 5 Nm |

The share is the force over its rating plus the bending over its own, under the same peak loads as the bearings' table. It is the worst over what is not known: the ring's seat may give twice as much again as the ring, the 3005 inside the small module may be twice as stiff as guessed, and the module's axis may run 0.015 mm off the joint's.

**That last figure is a requirement on assembly, and hip pitch is the one that needs it.** The bearings go in first, the module last, set to the joint's axis before its housing is clamped. At 83.7 kg of body, at 0.02 mm hip pitch was at 83%, and at 0.05 past its rating, at 152. The discs do better on that count, and still ask for it.

**The stiffnesses** are read off THK's diagrams for the rings (catalogue A18-18). ENCOS names the bearings inside its modules, a 9008 and a 3005. For the first, THK's RA9008 is taken, whose dynamic rating is the 6.76 kN that ENCOS prints; at 300 Nm THK's RA9008 is at half its static rating. The second is an estimate, scaled from a larger one. How stiff a bearing is across its axis is an estimate too.

**In the discs**, at the module's 75 Nm peak and the worst tilt: 146 MPa in shear and up to 404 in bending, at the inner edge. They add about 3.5 arc minutes of twist at that peak, against the 10 of play ENCOS gives the reducer. Spring steel stands that once. **Fatigue is not checked**, and the inner edge, where the disc is welded to its boss, is where it would start. The plate's tabs see 44 MPa.

**Made, not bought.** The plate and the coupling do nothing but join bought parts to this body, so they are drawn here, for a shop to cut and weld. A first search found no bought coupling for 75 Nm that could be confirmed to fit 53 × 14.5 mm; one that does would take its place. **Open besides:** the material; and in GEMs-v1 the joint torque sensor that its bill of materials puts at every output, for which no room is drawn.

## Screws and pins, 2026-12-25

A bolted face passes torque by the friction its screws press out of it. [`fasteners.py`](fasteners.py) sets that against each module's peak torque, with the holes of the makers' drawings (Plone, [plan D-18](../../../plan/PLAN.md#3-decisions-that-block-everything-else)). The screws are ISO 4762 socket head cap screws of class 12.9.

| Module | Peak | Screws at the output | Friction holds | Pins at the output | All the torque on the pins |
|---|---|---|---|---|---|
| EC-A10020-P2-24 | 330 Nm | 6 × M5 on 50 mm | 84% | 3 × 6 mm on 35 | 222 MPa in shear, 210 on the hole |
| EC-A4315-P2-36 | 75 Nm | 6 × M3 on 26 mm | 68% | 3 × 4 mm on 26 | 153 and 160 |
| EC-A4310-P2-36 | 36 Nm | 6 × M3 on 26 mm | 142% | 3 × 4 mm on 26 | 73 and 77 |
| DM-J4340-2EC | 27 Nm | 6 × M3 on 27 mm | 197% | 3 × 4 mm on 24, their depth not printed, 3 taken | 60 and 62 |
| EC-A3814-H14-107 | 60 Nm | 6 × M4 on 17 mm | 97% | 6 × 4 mm on 24 | 66 and 48 |
| EC-A8116-P1-18, GEMs-v1's | 130 Nm | 6 × M4 on 50 mm | 132% | none printed | — |
| EC-A10020-P1-12 | 150 Nm | 3 × M4 on 38 mm | **43%** | **none printed** | — |

**All but the last two get dowel pins**, ISO 8734, hardened. Their holes are held to 0.01 mm, and the manual names the like holes in the EC-A3814's front face pin holes. The last column is the worst case, the screws carrying nothing. What the module's output is made of, and so what its holes stand, is not published. **At the fixed faces**, front and rear, friction holds at least 129% at every module.

**Open: shoulder pitch.** The EC-A10020-P1-12's drawing shows three slots of 7 mm in the output and no pin holes. Whether the slots are meant to take the torque is not said; its 38 mm circle is scaled, not printed. Shoulder pitch itself asks 53 Nm or less in the declared load cases, under the 65 that friction holds; a fall is not counted. SEmotor's sheet for trunk roll prints no holes at all.

**No thermal pad or grease goes between these faces.** It would lower the friction that the table counts on. The heat leaves by the air instead ([spec 04.8](../../../spec/04-shell.md#48-ventilation-and-surface-temperature)).

**What the figures rest on.** The preload is VDI 2230's, 90% of yield with a friction of 0.12 in the thread, by our own code: 4.4 kN for M3, 7.6 for M4, 12.4 for M5. The 0.15 between the faces is assumed. Nothing is taken off for settling or for the spread of a torque wrench, and ENCOS states no tightening torque: the EC-A8116's front thread, 5.5 mm deep, may ask for less than class 12.9 allows, and has more than three times the friction it needs.

## What the first layout shows

*GEMs-v1's, and GEMs-v0's until D-23, as counted on GEMs-v0's 1.75 m body. How far GEMs-v0's joints turn now is in the [frame](../frame/README.md#how-far-the-joints-turn).*

In the zero pose no two modules overlap. Turned alone, **two modules stop 5 of the 31 joints** before the end of their mechanical travel, as in GEMs-v1, and against 18 of 28 in the first layout, which did not check the trunk:

- **Hip roll** (both): inward 6°, where the two calf modules meet, and outward 34°, where the hip yaw module meets the wrist of an arm hanging straight down. Without the arms and the other leg its whole travel is clear. With the thigh's arm counted, the hanging wrist is met at about 5°, 9 before the ring.
- **Shoulder roll** (both): the same wrist against the same hip, an arm hanging straight down cannot turn inward.
- **Trunk bend**: 6° for the hanging arms, and **22° without them, where hip roll meets trunk pitch** — below the 30° of the human range and the 45 that is the provisional target. This one is the layout's, and open.

Outside the segment envelopes:

| Module | Outside, mm | Against women of 1.63–1.67 m (ANSUR II, means), shorter than this body |
|---|---|---|
| Shoulder roll | 54, at the side | modules 527 mm across; shoulder breadth over the deltoids 452 |
| Ankle pitch, in the calf | 30, at its inner corners | calf 120 mm across |
| Knee, Φ124 × 85 | 22 | lower thigh 129 mm across, calf 120 |
| Elbow, Φ105 | 17 | upper arm 98 mm across, forearm 85 |
| Hip pitch | 19, toward the middle | hip breadth 356; the modules 241, the thighs' arms 295 |
| Wrist pitch / roll, shoulder yaw | 7 / 7 / 5 | wrist 50 mm across |

Part of each figure is the URDF's, whose segments are thinner than a person's: a thigh of 122 mm where the file's circumference gives 197 at the top, a shank of 100 against 120. The widths across are circumference over π. What is wide in itself is the shoulder and the ankle with its linkage.

**The knee is Φ124, within a person's lower thigh of 129**, where GEMs-v1's is 170; along its axis it is longer, 85 mm against 73. **Trunk roll sits 16 mm further back than GEMs-v1's**, behind a trunk yaw module of Φ56 instead of 88. It cannot come closer: at 7 mm off trunk yaw, the trunk would bend forward 41° before the two met, of 60; at 11 it bends the whole way.

The check turns one joint at a time, in steps of 2°, with plain cylinders for the modules and nothing else of the body — no segment, no pack, and rods and bearings only where said — so a clear figure is not a promise. For the leg three checks go further since 2026-12-24, and stop the generator if they fail: the shank's and the ankle's modules against the sole, 15 mm kept, over the ankle's travel; the calf module against the thigh, the knee fully bent; the ankle's rods against the ankle roll module beside them and the knee's drum, 100 mm off about the knee's axis. The hips have [`bearings.py`](bearings.py), run by itself. The arms and the trunk have none like them. The shoulder pitch modules stand where the battery pack lies, in the upper back; how the pack goes round them is [below](#the-pack-before-d-23).

## Room for the pack

Where cells fit around the modules, counted by [`pack_fit.py`](pack_fit.py) with the two pouch cells nearest the durable tier in Amprius's Q4 2026 catalogue ([electrical §3](../../electrical/README.md#3-power)).

| Part of the trunk, back at x | Free | SA147, preliminary | SA03 |
|---|---|---|---|
| Upper torso, −100 mm | 4.9 L | 125 cells, 1.88 kWh | 42, 1.69 kWh |
| Upper torso, −125 | 6.1 L | 190, 2.85 | 60, 2.42 |
| Upper torso, −150 | 7.4 L | 230, 3.45 | 72, 2.90 |
| Upper torso, −180 | 8.8 L | 293, 4.39 | 98, 3.95 |
| Lower thoracic, −125 | 4.7 L | 130, 1.95 | 38, 1.53 |
| Lumbar, −125 | 4.6 L | 127, 1.91 | 46, 1.85 |
| Pelvis, −125 | 5.2 L | 149, 2.23 | 49, 1.97 |

Cells are boxes at their largest tolerance with 0.5 mm between faces. Nothing is kept for terminals, compression, cooling, the crush zone or the vent path, so a real pack holds less; how much less is not sourced. The fill is a greedy one, so a better lattice holds somewhat more.

## The pack before D-23

*GEMs-v0's cells are now in the chest and the thighs ([frame](../frame/README.md#what-it-holds)); GEMs-v1's pack is on [its page](../../../versions/v1/cad/README.md#the-pack-2026-11-24).*

**12 SA03 cells in series and 4 in parallel, 48 cells**, 1.93 kWh in 4.9 kg, 1.92 h at 12 W/kg and 83.7 kg ([spec 03.1](../../../spec/03-energy.md#31-source)). **32 are in the upper back, eight of the twelve groups, and 16 in the lower thoracic segment, four**: the split, and keeping out of the pelvis, are Plone's (2026-11-24, for GEMs-v1's 60). Each box holds whole groups; the left half is mirrored, with 3 mm of wall on every side.

- **The back is at x = −130 mm**, 20 mm less than GEMs-v1's: a trunk 230 mm deep before the cover, where women of 1.63–1.67 m have a chest of 249 mm (206–297, 5th to 95th percentile) and a waist of 214 (169–276) in ANSUR II. There the symmetric fill holds 40 and 30 cells, so 80% of the upper box and 53% of the lower are used.
- **On the 1.65 m body one box did not hold it**: the upper back alone took 46 cells even at −150. At 1.75 m it takes 60 at −125, by a fill that is not mirrored, so the whole pack may go there and leave the waist: to be looked at in the packaging study.
- **The audit**: 48 cells, whole groups in each box, none overlapping, neither a cell nor a wall inside a module, left mirroring right. `pack_fit.py --turn` turns each joint of the trunk, the neck, the left arm down to the elbow and the left hip alone, in steps of 2°. The modules keep 3.5 mm or more from the cells, but for one pose: with the arm brought 32° inward across the body the elbow comes to 0.8 mm. No arm gets there: it would stand inside the trunk, and its wrist meets the hip at 2°.
- **What is not drawn**: terminals and busbars; the 15 PSI of compression the maker recommends; cooling; the crush zone and the vent path, down and away from the body; the cable between the two boxes, across the trunk's coupled joint. The walls are illustration. **Whether the room left is enough for all that is not shown.**
- **The compute, the converters and the battery management, 181 × 102 × 38 mm, are not placed.**
