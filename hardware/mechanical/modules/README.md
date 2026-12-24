# Joint modules in CAD

The nine joint modules [spec 02.6](../../../spec/02-structure-and-motion.md#the-basis-matters-as-much-as-the-number) declares, drawn from their makers' installation drawings, and a first layout of all 31 on the body — plan [M-1 and M-2](../../../plan/PLAN.md#m--mechanical), 2026-11-24.

![The 31 joint modules on the segment envelopes](media/gems-modules-whole.webp)

| File | Contents |
|---|---|
| [`generate_modules.py`](generate_modules.py) | The modules' dimensions, the layout, the generator in FreeCAD, and the audit |
| `gems-modules.step` | Generated — the nine modules, each as its body, cover and output, in millimetres |
| `gems-module-layout.step` | Generated — the 31 module envelopes in place and the ankles' linkages, illustration, facing FreeCAD's *Front* as the [skeleton](../skeleton/README.md#two-frames-one-rotation) does |
| [`layout.csv`](layout.csv) | Generated — where each module sits, how far it stands outside the segment envelopes, how far its joint turns before two modules touch |
| [`render_modules.py`](render_modules.py) | The Blender scene behind the files of `media/` |
| [`pack_fit.py`](pack_fit.py), [`pack.csv`](pack.csv) | How many pouch cells fit in each part of the trunk around the modules, and the reference pack cell by cell; needs numpy |
| `gems-pack.step` | Generated — the 60 cells of the reference pack in place, and 3 mm walls round their blocks, illustration |
| `media/` | `gems-module-layout.glb`, for a viewer on the web; a turntable in WEBM; six stills in WebP |

```bash
python3 hardware/mechanical/modules/generate_modules.py          # build, audit, write
python3 hardware/mechanical/modules/generate_modules.py --check  # build and audit, write nothing
```

Needs FreeCAD 1.1, as the skeleton does. `gems-modules.step` is a drawing of bought parts for layout, not a manufacturing file, and not the makers' own CAD, which was not obtained.

## What is read, and what is not

Diameters, lengths, bolt counts, pitch circles and thread depths are read off the installation drawings: the ENCOS manual V3.13 and MyActuator's XV4 sheet, [electrical refs 35 and 34](../../electrical/README.md#7-references). What the drawings do not print is scaled from them and is illustration: the cooling fins, the angles of the bolt circles, and what each entry of `MODULES` names under `scaled`. SEmotor's sheet prints only the envelope, Φ78 × 65 mm, so everything else of the trunk roll module is illustration. The connectors, the cables and the screws are not drawn.

**The layout is not a design.** Each module lies on its joint's own axis and slides along it until it clears its neighbours, but for hip roll and ankle pitch, which stand above theirs and drive them by a parallelogram of rods; the ankle's is drawn, as illustration, the hip's is not. The trunk's three sit on the axes of different coupled segments. There is no bearing and no structure; what a layout this plain is good for is showing what fits.

## Wrist, hip and shoulder, 2026-11-24

The first layout of the day, every module driving its own axis directly, did not fit at three places. Each is changed (Plone):

- **Wrist.** Three Φ53 × 78.5 mm modules cannot share one point: wrist roll stood 69 mm out in front and left 6° of bend toward it. **The pitch axis is now 56 mm above the roll axis** ([kinematics §2](../../kinematics.md#2-reach-and-segment-lengths)), one diameter and the gap, so each axis carries its module, pitch and roll across the limb, yaw along it. The price is that the three axes no longer meet: the arm's inverse kinematics loses the closed form a spherical wrist gives and is solved numerically. Wrist pitch's lever to the grip grows from 60 to 116 mm: 15 kg held level asks it 18.0 Nm, hand and roll module included, within the 20 Nm it is declared at and the 7′00″ its stall table holds that for.
- **Hip roll.** Behind the hip, it stood 90 mm out of the pelvis, and the URDF's thigh, 116 mm across, would have touched it at 7° of extension, against a declared target of 90; the module check alone had said 28, because it does not move the segments. **It is now in the pelvis, above the hip pitch module**, and drives the roll axis, 136 mm below, by a parallelogram whose ratio is 1: for 185 Nm, two rods on 45 mm cranks carry about 2.1 kN each at the middle of the travel and 2.9 at 45°. The rods and rod ends are to be bought, the cranks are GEMs' own integration; none is drawn.
- **Shoulder.** The joint stood level with the base of the neck, 1.446 m up, and its modules 62 mm above the torso. Women of 1.63–1.67 m in [ANSUR II](https://www.openlab.psu.edu/ansur2/) have the acromion at 1.353 m (442 of 1986; the female file). **The shoulders are now at 1.35 m** ([kinematics §2](../../kinematics.md#2-reach-and-segment-lengths)); nothing stands above the torso or beside the head, and the wrist hangs at 0.80 m, where the same file has 0.805. Reach overhead drops by 95 mm.

The trunk's modules were rearranged to make room: pitch on the middle segment's axis, yaw and roll on the upper's.

## Ankle, 2026-12-24

**The ankle pitch module is in the calf, 200 mm above its axis** (Plone, 2026-12-24). On the axis, 66 mm above the floor, a drum of Φ124 left 4 mm for the sole: with the ankle rolled and pitched to the ends of its travel it stood 7 mm through the sole, and with the foot flat it met the floor once the shank leaned about 6° to the side. The check of modules against modules could not see it; the [simulation prototype](../../../variants/sim-prototype/README.md#what-it-touches), whose modules touch the floor, did.

![The knee, calf and ankle modules, with the ankle's linkage](media/gems-modules-leg.webp)

- **The height** has room between about 100 mm, where the foot turned 50° down would meet the drum, and 210 mm, where the thigh would with the knee bent to 140°. At 200 it keeps 9 mm from the thigh's envelope, and most of its mass is nearer the knee.
- **The linkage** is a parallelogram of ratio 1, so torque, speed and travel are the module's own: two rods, one pushing while the other pulls, on 45 mm crank arms that stand square to the rods at the middle of the travel, 10° of toes down. At the joint's 212 Nm each rod carries 2.35 kN, 3.06 at the ends of the travel; at the module's 320 Nm peak, 3.56 and 4.63.
- **Rod ends are bought.** [SKF's SA 8 C](https://assets.rs-online.com/v1677241697/Datasheets/bbbf5a2d91917b2734320b5c7900561b.pdf), M8, maintenance-free, 30 g, is rated 12.9 kN static, 2.8 times the largest of these; it is a comparable, not a choice. Wear and fatigue under a load that reverses at every step are not checked.
- **Ankle roll moves to the middle of the ankle**, where the drum was, with 38 mm under it at every angle of the foot. It no longer stands out behind the heel.
- **The width** is 101 mm at the ankle, drum and linkage lying evenly about it: the module stands 8 mm inboard and the rods run outside. A person's ankle is 69 across.

What it costs, and what is open: the bearings of the ankle's own axis, which now carries the body without the module's; play in four rod ends on top of the reducer's; the structure of the shank, which has to pass the drum; and **the foot's outer edge, which may stand no higher than 24 mm above the floor under the rods**, or it meets them when the foot rolls 20°. The URDF draws the foot as a box 66 mm high.

## What it shows

In the zero pose no two modules overlap. Turned alone, **two modules stop 5 of the 31 joints** before the end of their mechanical travel, against 18 of 28 in the first layout, which did not check the trunk:

- **Hip roll** (both): inward 6°, where the two calf modules meet, and outward 22°, where the hip pitch module meets the wrist of an arm hanging straight down. Without the arms and the other leg its whole travel is clear.
- **Shoulder roll** (both): the same wrist against the same hip, an arm hanging straight down cannot turn inward.
- **Trunk bend**: 2° for the hanging arms, and **21° without them, where hip roll meets trunk pitch** — below the 30° of the human range and the 45 that is the provisional target. This one is the layout's, and open.

Outside the segment envelopes:

| Module | Outside, mm | Against women of 1.63–1.67 m (ANSUR II, means) |
|---|---|---|
| Shoulder roll | 54, at the side | modules 504 mm across; shoulder breadth over the deltoids 452 |
| Knee, Φ170 | 41 | lower thigh 129 mm across, calf 120 |
| Ankle pitch, in the calf | 33, at its inner corners | calf 120 mm across |
| Trunk roll | 20, in front | chest depth 249, the module's front at 120 mm from the middle |
| Elbow, Φ105 | 19 | upper arm 98 mm across, forearm 85 |
| Hip pitch | 14 | hip breadth 356; the modules 265 |
| Wrist pitch / roll, shoulder yaw | 9 / 9 / 8 | wrist 50 mm across |

Part of each figure is the URDF's, whose segments are thinner than a person's: a thigh of 116 mm where the file's circumference gives 197 at the top, a shank of 94 against 120. The widths across are circumference over π. What is wide in itself is the shoulder, the knee, and the ankle with its linkage.

The check turns one joint at a time, in steps of 2°, with plain cylinders for the modules and nothing else of the body — no segment, no rod, no pack — so a clear figure is not a promise. For the leg three checks go further since 2026-12-24, and stop the generator if they fail: the shank's and the ankle's modules against the sole, 15 mm kept, over the ankle's travel; the calf module against the thigh, the knee fully bent; the ankle's rods against the modules beside them. The arms, the hips and the trunk have none like them. The shoulder pitch modules stand where the battery pack lies, in the upper back; how the pack goes round them is [below](#the-reference-pack-2026-11-24).

## Room for the pack

Where cells fit around the modules, counted by [`pack_fit.py`](pack_fit.py) with the two pouch cells nearest the durable tier in Amprius's Q4 2026 catalogue ([electrical §3](../../electrical/README.md#3-power)).

| Part of the trunk, back at x | Free | SA147, preliminary | SA03 |
|---|---|---|---|
| Upper torso, −100 mm, the envelope | 4.1 L | 99 cells, 1.49 kWh | 33, 1.33 kWh |
| Upper torso, −125 | 5.3 L | 164, 2.46 | 41, 1.65 |
| Upper torso, −150 | 6.4 L | 192, 2.88 | 54, 2.17 |
| Upper torso, −180 | 7.8 L | 261, 3.92 | 78, 3.14 |
| Lower thoracic, −125 | 4.2 L | 128, 1.92 | 36, 1.45 |
| Lumbar, −125 | 4.1 L | 107, 1.60 | 26, 1.05 |
| Pelvis, −125 | 4.9 L | 133, 2.00 | 29, 1.17 |

Cells are boxes at their largest tolerance with 0.5 mm between faces. Nothing is kept for terminals, compression, cooling, the crush zone or the vent path, so a real pack holds less; how much less is not sourced. The fill is a greedy one, so a better lattice holds somewhat more.

## The reference pack, 2026-11-24

At 12 W/kg the reference asks 2.46 kWh; **12 SA03 cells in series and 5 in parallel, 60 cells**, give 2.42 kWh, 1.97 h, in 6.1 kg ([electrical §6n](../../electrical/README.md#6n-the-bus-12-in-series--2026-11-24)). **40 are in the upper back, eight of the twelve groups, and 20 in the lower thoracic segment, four** (Plone: not in the pelvis), so each box holds whole groups; the left half is mirrored, with 3 mm of wall on every side, cell by cell in [`pack.csv`](pack.csv).

- **The back is at x = −150 mm**, a trunk 250 mm deep before the shell, where women of 1.63–1.67 m have a chest of 249 mm (206–297, 5th to 95th percentile) and a waist of 214 (169–276) in ANSUR II. There the symmetric fill holds 46 and 28 cells, so 87% of the upper box and 71% of the lower are used, 81% of both; the earlier estimate of 72% was at −125 mm without walls, symmetry or the neck's sweep.
- **The audit**: 60 cells, whole groups in each box, none overlapping, neither a cell nor a wall inside a module, left mirroring right. Turned alone, the trunk, the neck, the shoulder and the hip clear the cells through their whole travel with 3 mm kept.
- **What is not drawn**: terminals and busbars; the 15 PSI of compression the maker recommends; cooling; the crush zone and the vent path, down and away from the body; the cable between the two boxes, across the trunk's coupled joint. The walls are illustration. **Whether the room left is enough for all that is not shown.**
- **The compute, the converters and the battery management, 181 × 102 × 38 mm, are not placed.**
