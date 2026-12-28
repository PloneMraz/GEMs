# GEMs-v0's frame

![The frame from the front, the side, the back and three-quarters, with the concept's outline as blue rings](media/gems-frame-views.webp)

Every part GEMs-v0 carries inside, in its place, before any shell is drawn (Plone, 2026-12-25; plan D-21 and [D-23](../../../plan/PLAN.md#3-decisions-that-block-everything-else)): 31 joint modules, the bearings and the linkages, 48 cells, the computers and power parts, nine fans, the sensors, room for the 14 joint locks (red), the antennas (yellow), the seat's four pads (green) and the harness with its loops (black). The blue rings are the concept's outline at 1.75 m, its foot set flat.

> **What this is, and what it is not yet.** It is a layout, checked for what overlaps and how far each joint turns. The URDF, the sizing of the modules, the simulation and the bill of materials follow it since 2026-12-25. Plates, tubes and brackets are illustration: they show where the structure can pass, not parts to make, and none has been reckoned for strength but what holds [the wrist](#the-wrist) and [the seat's pads](#the-seat), by hand formulas.

| File | Contents |
|---|---|
| [`frame.py`](frame.py) | The list of parts, the joints, the checks: `python3 frame.py`, `--loads`, `--outline`, `--air`. Needs numpy |
| [`wires.py`](wires.py) | The harness: what its cables carry, each loop's bending radius and what stands nearest to it. Needs numpy |
| [`waist.py`](waist.py) | The waist's ten cables in one drawn way, from the pelvis to the chest's power board: lengths, radii, and what they come nearest to in 480 postures. Needs numpy |
| [`cores.py`](cores.py), [`waist-cores.csv`](waist-cores.csv) | Those cables' forty cores past the last clamp, to the chest's boards: where each runs, how tightly it bends, what it comes nearest to. The check needs scipy too |
| [`leads.py`](leads.py), [`leads.csv`](leads.csv) | The charging branch's three leads in the chest and the pre-charge branch's three in the pelvis: the same. The check needs scipy too |
| [`bars.py`](bars.py), [`bars.csv`](bars.csv) | The three copper bars behind the pelvis, and the ways of the waist's and the legs' power cores to them and of two leads to the contactor: the same. The check needs scipy too |
| [`junction.py`](junction.py), [`junction.csv`](junction.csv) | The connecting board in the pelvis, where the thin cores of the waist and the legs end and the modules of hip roll and trunk roll take their current: its places and its cores' ways, the same. The check needs scipy too |
| [`neck.py`](neck.py) | The neck's ten cables, from the chest to the head: the same, in 81 postures of the neck. The check needs scipy too |
| [`shoulder.py`](shoulder.py) | The arm's three cables, from the chest to the splice in the forearm, and the two guides at the shoulder: the same, in 1,320 postures of the arm. Needs numpy |
| [`generate_frame.py`](generate_frame.py) | Builds the list in FreeCAD, checks the solids against each other again, writes the two files below |
| [`gems-frame.step`](gems-frame.step) | The frame in CAD, 3,616 solids, most of them cables in short straight pieces, modules as their envelopes |
| [`frame.csv`](frame.csv) | Where each part stands, millimetres above the floor, and its size |
| [`render_frame.py`](render_frame.py) | The pictures, in Blender |

The same frame in DXF, from the front, the left and the back, with its dimensions and joint axes: [technical drawings](../technical-drawings/README.md). They are drawn again whenever `gems-frame.step` changes.

## What Plone decided, and what came of it

| Decided 2026-12-25 (D-23) | In the CAD |
|---|---|
| One waist joint in place of three coupled segments | Roll in the pelvis' front at 1.092 m, pitch at 1.204, yaw under a rigid chest. The trunk leans 25° to one side and 20° to the other, of 45 declared, 30 and 25 before the locks were given room; it bends and turns all it is asked |
| EC-A4315-P2-36 at shoulder roll, shoulder yaw and elbow | Shoulders 412 mm across with the cover, 537 before, 367 drawn |
| EC-A4310-P2-36 at wrist yaw and roll, DAMIAO's DM-J4340-2EC at wrist pitch; wrist pitch 60° each way and wrist roll 80 | [72 mm across](#the-wrist) with the cover, cables counted; 82 with ENCOS's module at pitch and no cables; 50 drawn |
| Upper arm 265 mm long | Shoulder to fingertip 0.741 m |
| Ankle pitch's module higher in the calf, one rod behind the leg | 275 mm above the ankle, 200 before. Ankle 68 mm across with the cover, 111 before, 56 drawn; 77 since the harness has its loops |
| Knee module up in the thigh, with rods | **Did not work out; it stays on the knee** (Plone), see below |

**Why the knee keeps its module.** Its 200° of travel need two rods a quarter turn apart, each in a layer of its own, and a rod has to run parallel to its cranks or it meets them as it passes the middle. So the knee has to be as wide as the crank at the module: about 1.3 times the drawing. With the module on the knee it was 1.13 times as wide and 1.23 as deep before the lock, with no rods, no second pair of bearings, and all its travel.

## The wrist

![The left forearm and wrist from behind: the cables go from the splice box in the forearm down the wrist's inner side, flat behind the pitch module, and round behind the roll module to the hand](media/gems-frame-wrist.webp)

With an ENCOS module at wrist pitch and the cables laid past it, the wrist came to 93 mm across. Plone asked for about 70, and approved what follows (2026-12-25). It is **72 mm across and 69 deep** at the pitch axis, cover and cables counted.

- **A shorter module**: DAMIAO's DM-J4340-2EC, 53.3 mm long against 60.5.
- **Its rear face is left free for the cables.** It hangs in a strap 1 mm thick, screwed to a cradle over it, and by two of the screws in its front face; nothing stands behind it. The row of cables lies flat there, 0.8 mm off.
- **Thinner cables**: four Dyden RM205 in one row, 15.2 mm wide and 3.8 thick, from the forearm on ([electrical §6q](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)).
- **Less travel**: wrist pitch 60° each way, 70 before, and wrist roll 80, 90 before. Past that no loop kept its radius.

**Strength, by hand formulas**, for 7075-T6 and screws of class 12.9. The strap at 2 kN a side holds 54 Nm by friction and the two screws in the face 33, where the joint asks 20 and the module gives 27 at its peak. The arm from pitch to roll, 44 × 4 mm, sees 78 MPa at the most the simulated tasks ask of wrist roll, 9.1 Nm, and 307 at the 36 its module can give. No fatigue, no blow of a fall on the hand.

**Not known**: what the DM-J4340's own bearing carries, its play and its losses, which its maker does not print; where its plug goes, at the rear end's side, for which 8 mm are left beside the strap.

## What it holds

![The chest from the front](media/gems-frame-chest.webp)

![The chest and the waist from behind](media/gems-frame-back.webp)

- **All 48 cells**, 24 in the chest and 12 in each thigh, where the knee's module left a bay free. In the chest alone, with walls, brackets and electronics counted, only 24 go in. Fewer cells would not only shorten the run: at the 3C the cell may give for 30 s, four in parallel make 142 A, against a peak of 139 A, and two would make 71.
- **Both terminals of a cell are at one end**, by its maker's drawing, so each box keeps room there for the tabs and the bars that join them (Plone, 2026-12-26): 8 mm at the rear of the three in the chest, whose fan for the computers moved 4 mm back for it, and 8.5 at the top of the thigh's. That one has no walls of its own at its ends: the thigh's floor and flange close it, each behind a film that insulates. What tabs and bars take is not published, and the 8 mm are *assumed*.
- **The chest's 12 pairs do not divide evenly over three boxes**: seven in the middle, and five cells at each side, which are two pairs and one cell of a pair that is split between left and right.
- **In the chest:** the BMS, the edge module on its carrier with [its heat sink and air guide](#the-boxes-at-their-makers-sizes), the OBC, three of the five CAN bridges, the power board in two parts, seven monitors of current and voltage, the charging relay, three fans at the back.
- **In the pelvis:** the contactor, the pre-charge relay and its resistor and the other two CAN bridges, all on [one rack](#the-boxes-at-their-makers-sizes), and two fans at the rear, 88 mm apart, with the hips' cables between them.
- **In the head:** the router, the real-time PC, both cameras, the microphones and their core board, the loudspeaker. Neck pitch sits at the height of the ears and neck yaw inside the neck.
- **In each thigh:** 12 cells, a fan for the knee, and before the cells the battery management and the fuse of that string (Plone, 2026-12-25; [electrical §6q](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)).
- **In each calf:** the ankle pitch module and [its own fan](#the-parts-placed-last), before the shank and under the module.

**The chest's front has two forms, left and right**, as the concept draws it, 71 mm apart (Plone, 2026-12-25); in the hollow between them stands only a small network switch, 45 × 45 × 18 mm *assumed* (Plone, 2026-12-26). Before, one box 109 mm wide stood in the middle. In the left stands the OBC, on a smaller carrier: Waveshare's [CM5-DUAL-ETH-MINI](https://www.waveshare.com/cm5-dual-eth-mini.htm), 68 × 55 mm, where the one chosen first is 109 × 91.5. In the right stand the bridges of the arms and the neck, which so are nearer to their joints. The left one reaches 154 mm ahead of the trunk's axis, as the one box did, and the right one 157 since the bridges stand at their maker's size (2026-12-27); a rounded cover over them would reach about 165 to 172, where 151 is drawn. Nothing hot stands there: the converters stay at the back.

Sizes marked *assumed* in `frame.csv` have no source: the height of the OBC's carrier, the network switch, the power board's two circuit boards with their plugs and terminals.

## The boxes at their makers' sizes

![Left, the edge module in the chest from behind on the right, its lid left out: blue the air guide, yellow its foam, white the heat sink, light green the module, dark green the carrier, under them the pack; right, the rack in the pelvis from the front left: blue the rack, red the contactor, orange the pre-charge relay, grey the resistor, bright red the three leads between them, green the two CAN bridges](media/gems-frame-guide.webp)

Until 2026-12-27 several boxes stood in the frame at sizes of our own guess. Their makers' figures were looked up that day, and the parts drawn again (Plone):

| Part | Size, mm | Source |
|---|---|---|
| Edge module's carrier, AGX302 | 108 × 92, 113 long with its plugs, which reach 13.4 below it | Its maker's CAD model |
| Jetson T5000 | 100 × 87 × 15.3, from 6.2 over the carrier's underside | NVIDIA's data sheet and design guide, the standoff of 4.2 mm by a search excerpt |
| Its heat sink, [ATS-NVP-3739-C1-R0](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8458/ATS-NVA-3752-C2-R0-Datasheet.pdf) | 100.8 × 87 × 20 | Its maker's table |
| CAN bridge | 64 × 40 × 9.2 | ENCOS's manual, p. 123 |
| Contactor | 39.9 across and 52.5 long, 58 with its coil's leads; its flange 53.9 wide; two M5 screws 17.8 apart on its end | Altran's data sheet, rev. K, p. 5; the screws' height is assumed |
| Relays, Omron's G9EJ-1-E | 44 × 27 × 31, and 42 with its tabs | [Its maker's data sheet](../../electrical/README.md#gems-v0s-power-2026-12-24-plan-d-14) |
| Fuses of the branches: Littelfuse's MINI 58V in Keystone's 3568 holder, *candidates* | holder 16 × 6.7 × 7.4, fuse 10.9 × 3.8 and 8.8 above its blades | [Both makers'](../../electrical/README.md#gems-v0s-power-2026-12-24-plan-d-14) sheets; that the fuse sits down on the holder is assumed |
| Small fuses in their holders, Littelfuse's OMNI-BLOK, a *candidate* | 10.6 × 5 × 4.2 | The same |
| 12 V converter's output capacitor, X-CON's ULR477M1CF1A, a *candidate* | 8 across, 11.5 long | The same |
| Pre-charge resistor | 49.1 × 28 × 14.8, and 72.5 long with its two ends | [RS](https://uk.rs-online.com/web/p/chassis-mount-resistors/0160893) and [a data sheet at Mouser](https://www.mouser.com/datasheet/2/303/HS_Datasheet3-779273.pdf), as a search excerpted them; how thick its ends are is assumed |
| Real-time PC with its own heat sink | 101.6 × 101.6 × 45.2 | AAEON's data sheet |
| Microphones | board 72.5 across, 3 thick; core board 70.5 × 54.2 × 12.2, which was not in the frame before | Seeed's CAD models |
| Loudspeaker | 40 across, 23 deep, faces down | Dayton Audio's sheet |
| Reading camera, without its lens | 80 × 15 × 9.7, turned by 90° since | Sellers' pages |

**Not one of the coolers first looked at fits.** Connect Tech's own, XHG332, is 106 mm high, where the chest leaves 60 for carrier, module and cooler together. ATS's with a blower is 28.6 and would cut 6 mm into the chest's top plate, and at 58.1 dB it alone is louder than [all fans together may be](../../../spec/04-shell.md#48-ventilation-and-surface-temperature). So a passive one of 20 mm was chosen (Plone), in the air of the computers' fan.

**A guide leads the air across it.** Its fins run from left to right as it lies here, which is inferred from its maker's press picture and stated nowhere: if they run the other way, the guide has to be drawn again. The air comes from the front along the left side plate, passes the fins, goes down on the right and back under the carrier to the fan, which stands lower than the fins. Round the fins about 4 cm² stay open by our own count on a grid of 1.5 mm. **The slot in the top plate through which the neck's cables pass on the right would add 6**: a brush has to close it, for which none is chosen or drawn. What this cools, and the filter it asks for, is in [electrical §6p](../../electrical/README.md#the-edge-modules-heat-sink-2026-12-27). The guide weighs about 33 g in plastic of 1.5 mm. *Assumed*: its thickness and its foam.

**A rack in the pelvis** holds the contactor, the pre-charge relay, the resistor and two bridges: a shelf on the keel between the hips, with a plate on end to which the contactor is bolted, lying, its two screws to the front, since on end it finds no room under trunk roll's module; with an upright on the right that carries a smaller shelf and, on the left, a tray for the relay, 12 mm above the shelf, so that two of the left leg's cables pass under it with 2.5 mm and more to spare; the shelf's rear end is cut back on both sides for the legs' cables. All of it is aluminium of 2.2 to 3 mm, about 0.13 kg by our own reckoning. A band round trunk roll's module was tried first and touched the waist's cables. The relays chosen before, Littelfuse's DCNHF20, are about 78 × 50 mm and 37 to 48 high, and a search over all the room the joints leave free found no place for two. *Assumed*: the plates' thickness; the screws are not drawn.

![Left, the chest's left side from the front, the pack left out: green the BMS, orange the charging relay on it, blue its bracket, red the charging inlet and the leads to plus, black the one to minus and, thicker, the left arm's cables; right, the front power board from above: orange the eight blade fuses, violet the small ones](media/gems-frame-charge.webp)

**The charging relay stands in the chest** since the same day (Plone), lying on the BMS on the left, 6 cm above the charging inlet. This page had it in the pelvis, which could not have been wired: the inlet is in the chest, and none of [the waist's ten cables](#the-waists-cables) has a core for the charging current. Both relays had also been drawn without their four tabs, 11 mm, so the charging relay's would have run into the shelf above it. Its bracket, about 10 g of aluminium, stands up to 14 mm before what stood there, 1.41 m up and on the left only; how it is held on the BMS is *assumed*.

![The charging branch from the front and below, the BMS left out: orange the charging relay, blue its bracket, red the charging inlet, red and black its three leads, green the front power board with the two terminals on its underside, thick and black the arms' cables](media/gems-frame-leads.webp)

**Six leads join them** (Plone, 2026-12-27; [`leads.py`](leads.py)), one core of 2.5 mm² each, 3.0 mm across, the kind Rosenberger puts on the inlet, 0.61 m and 16 g in all:

| Lead | Length, mm | Tightest bend, diameters | Nearest |
|---|---|---|---|
| Charging, inlet to the relay | 75 | 2.2 | 0.8 mm, the BMS |
| Charging, relay to the front power board, plus | 223 | 2.2 | 0.5 mm, the arms' plugs |
| Charging, inlet to the front power board, minus | 135 | 2.1 | 0.2 mm, the BMS |
| Pre-charge, contactor to the relay | 72 | 2.3 | 4.8 mm |
| Pre-charge, relay to the resistor | 92 | 3.0 | 0.9 mm, the rack |
| Pre-charge, resistor to the contactor | 11 | straight | 2.0 mm |

- [Rosenberger's sheet](https://products.rosenberger.com/_ocassets/db/C003-B1-XXX-Y_DB.pdf) lets a single wire bend to twice its diameter, measured here to the inner side. What stands near is fixed as they are, and no joint sweeps through them.
- **The charging branch's two terminals are under the front power board**, at its left end. On top the cores of the arms' four power cables come down to their plugs. A first way crossed just there; since these cores are not drawn, only [the arms' own check](#the-arms-cables) showed it. `leads.py` now keeps the way of those cores free. The plus goes on in copper to its fuse of 20 A in the row; that copper is not drawn.
- **What it asked of the body**: the inlet stands 7.5 mm further out, to 120 mm from the middle, for behind it only 3.5 mm were left, and a wire needs 11 to turn. The left arm's parts alone now reach 8° inward, 13 before; the arm's cables stop it at 6 all the same.
- **When it is put together** the two leads are screwed to the board before the board goes in.

**What this page had wrong until then** (found 2026-12-27): the contactor was a box of 58 × 46.2 × 52.5 mm, its drawing misread, where 46.2 is the distance between its two mounting holes and the other two are both heights; the charging relay was drawn as its own mirror image; and the cables of the waist and the legs were said to start at the contactor, while nothing in the pelvis joined them to it. Since later the same day [three bars](#the-pelvis-three-bars) do.

*Assumed*: the sizes of the receptacles' and lugs' barrels, the receptacles after [a seller's page](https://www.steckerladen.de/Terminals-and-Splices/Terminals-uninsulated/AMP-FASTON/Disconnects-6-3mm/Female-Flag-Receptacles-Type-A-6-3x0-8mm-1-5-2-5mm-tinned::7468.html), as a search excerpted it; the terminals' outline; where the wires leave the inlet's back, and that they may bend right at it. Left out: the leads' stiffness.

**The branches' fuses** stand in a row on the front power board, eight blade fuses for what hangs on the pack and for the edge module and ten small ones for the other branches of 12 and 24 V, three of these under the board, where they can be changed only with the board out. The box that stood there before held twelve holders of the size at the most. The 12 V converter's output capacitor stands 29 mm from its pins, 46 before; its maker wants it close.

**The microphones' flat cable** goes from the core board under the head's floor up through a slot in it, 2.5 × 16 mm, between the real-time PC and the depth camera, round the front of the router and onto the disc: about 164 mm of its 200. The router stands 5.5 mm higher for the real-time PC.

**What is left**: of the plugs at the carrier's front only the outermost has room past the stop request button, 7 mm from it; the plugs of the chest's three bridges, the wires of the charging relay's coil and the inlet's four signal wires are not drawn; [what the connecting board leaves open](#the-connecting-board); the real-time PC and the router, in the head, have no way for their air drawn.

## The pelvis' three bars

![Left, the bars from behind: red the pack's plus, orange the motors' plus, black the common minus, violet the clamp of the waist's cables over them, grey the legs' cables under them, blue the bracket on the keel; right, from above and behind: the two leads to the contactor, past the pre-charge relay and its resistor](media/gems-frame-bars.webp)

**The waist's and the legs' power cables meet at three copper bars** behind the pelvis (Plone, 2026-12-27; [`bars.py`](bars.py)), between its two fans, under the clamp where the waist's cables come down and over the place where the legs' come up. Each is 10 × 3 mm, bare; the pack's plus and the motors' plus stand side by side, the common minus 13.5 mm lower and 10 further back. Together they weigh 35 g.

| Bar | From the waist | From each leg | To the contactor |
|---|---|---|---|
| The pack's plus, left | the chest string's three plus cores | the thigh string's plus | a lead of 10 mm², 196 mm |
| The motors' plus, right | three cores up to the chest | the leg's motors | a lead of 10 mm², 228 mm |
| The common minus | six cores, in two lugs | two cores in one lug | none |

- **The jackets end** 1 mm under the waist's clamp and at 0.98 m on the legs' cables. The 20 cores go on alone, 20 to 56 mm each, bent to at least 2.0 diameters, measured to the inner side as [the waist's cores in the chest](#the-waists-cables) are. The two leads are the chest string's kind of wire, Lapp's ÖLFLEX HEAT 180 SiF, and bend to 3.2 diameters, measured to their middle, where its maker asks 3 for one bend at an end and 6 elsewhere; they have more than one tight bend.
- **The lugs** are Klauke's, *candidates*, drawn at [its catalogue's](https://astat.pl/katalogi/KLAUKE-Katalog_ogolny.pdf) sizes: 93R4, 93R5, 95R4 and 95R5 on the cores, 42R5, angled by 90°, and 2R5 on the leads. What they carry is in [electrical §6q](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25).
- **It adds nothing to the body's depth.** The nuts reach 114 mm behind the hips' axis, 6 to 9 behind the drawn outline there, where the fans beside them already reach 116.5 and the seat's pads below 122. No joint sweeps through any of it. The room before the contactor, 104 to 126 mm ahead of the axis, was not needed.
- **It is crowded.** Some cores stand less than 0.1 mm apart as drawn, so real ones will lie against each other. Bare copper of two bars comes no nearer than 2.0 mm, between a nut and a lug's barrel; sleeves over the barrels are to be fitted and are not drawn.
- **A cap of insulation, 0.5 mm, lies over the upper edge of the motors' bar** and of its lead's lug, for three cores of the waist pass right above it. No core comes nearer than 0.8 mm to bare copper of another side, and there the cap is between. `bars.py` asks for that 0.8, a figure of our own.
- **The rack's shelf is narrower at its front**, 42 mm for 59, to let the two leads down past it.

**The waist's other seven cables cannot turn forward under their clamp with their jackets on**, for 24 and 5 V, CAN and EtherCAT, with the bars there or without: there they would bend to 11 to 19 mm, where their makers ask 16 to 22. With the jackets cut at the clamp, as in the chest, a bundle of four cores each finds a way over the bars' plate and past the pelvis' rear web, bent to 8 mm. So they are cut there, and their 28 cores go on to [the connecting board](#the-connecting-board).

**What `waist.py` had wrong until then**: in trunk roll's loop it counted each row's cables from the other end without turning their widths round, so that two cables of 7.5 mm lay 5.5 mm apart, 2 mm into each other, and each cable's end stood up to 4 mm off the stretch it goes on into. Now they join exactly. The rows as wholes were right, and what they come nearest to is unchanged.

**And `bars.py`, for some hours of the same day**: a core of the pack's plus lay 0.13 mm above the bare motors' bar. Worn through there, it would have passed the contactor by. The check asked only whether anything touched, not which side the copper belongs to; now it asks both.

*Assumed*: the cores' diameters, 2.6 mm at 1.5 mm² and 3.2 at 2.5; the tongues of the lugs, twice their barrel's wall; the bracket on the keel's end, 3 mm of aluminium, the plate of insulation, 3 mm, its spacers, and the studs pressed into the bars. *Not drawn*: a cover over the live copper toward the back.

**The leads' 10 mm² is by our own reckoning.** The contactor's maker gives 100 A steady and 200 A for 3 minutes and names [no size of wire](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf); [Gigavac's GL100](https://dc-components.com/wp-content/uploads/GIGAVAC-GL100-DC-Contactor.pdf), also of 100 A, is rated with AWG 3, 27 mm². At our 40.6 A a lead of 10 mm² gives off 3.1 W a metre, where 27 mm² at 100 A gives 7.1, and the contact at most 1.3 W by its maker's 80 mV at 100 A, a sixth of what it gives at its rating.

### The connecting board

![The connecting board, green, from behind on the left and from behind on the right: the waist's cores, green CAN, yellow 24 and 5 V and the coils', blue EtherCAT; orange and black the feeds from the bars and the cores to the three modules; pink the pelvis' fans'; turquoise the edge guards on the pelvis' two webs and the cap over the motors' bar; violet the waist's clamp](media/gems-frame-junction.webp)

**The thin cores of the waist and the legs end on a board that joins wires and does nothing else** (Plone, 2026-12-27 and 28; [`junction.py`](junction.py)), 50 × 64.5 × 1.6 mm, on end over the keel between the pelvis' two webs. The CAN bridges, the coils of the pre-charge relay and the contactor and the pelvis' two fans hang on it as well, and it feeds the modules of trunk roll and both hip rolls, whose current comes from the bars. 98 cores in all.

| At the board | Cores | From, to |
|---|---|---|
| Plug, left, 16 contacts | cables 3, 7 and 10, CAN, 0.25 mm²; cable 9, 24 and 5 V and the coils', 0.5 mm² | the waist's clamp, 66 to 78 mm |
| Plug, right, 12 contacts | cables 2 and 5, 24 and 5 V and the coils', 0.5 mm²; cable 6, EtherCAT, 0.1 mm² | the same, 70 to 89 mm |
| Two screw terminals, M3 | plus and minus, 2.5 mm² | the bars, 98 and 91 mm |
| Three sockets XT30PW(2+2) on its upper edge | two for power and CAN for each module: 1.0 mm² for a hip roll, 1.5 for trunk roll | the hip rolls, 35 to 41 mm; trunk roll, 86 to 98 |
| A plug on each side, 12 contacts | that leg's cables 1 and 4, CAN, 0.25 mm²; cable 3, 24 V and the locks', 0.5 mm² | the ends of the legs' jackets beside the board, 36 to 56 mm |
| Plug, right, 16 contacts, 2 mm apart | 5 V, two lines of CAN and EtherCAT to each bridge, 0.13 mm² | the bridges, 81 to 150 mm; from one bridge to the other, 19 to 25 |
| Plug, left, 4 contacts | the coils of the pre-charge relay, 0.5 mm², and of the contactor, 0.33 | 70 to 75 and 130 to 134 mm |
| A plug on each side, 4 contacts | a fan's 24 V, speed and pulses, 0.13 mm² | 123 to 128 mm |

![The same board without the bars: left, from behind on the left, violet the coils' leads to the pre-charge relay and the contactor; right, from behind on the right, the two CAN bridges with yellow 5 V, green CAN and blue EtherCAT; grey the legs' jackets, pink the fans' leads, red the fuse behind the right leg's plug](media/gems-frame-board.webp)

- **The waist's two plugs differ in size**, so neither goes into the other's place; the legs' two are alike, and so are the fans', one on each side of the board. The XT30's outlines are Amass's; a *candidate*, for ENCOS names that kind for its modules.
- **A fuse of 30 A stands on the board** (Plone, 2026-12-28), on its right side behind that leg's plug, between the plus terminal and all that the board feeds from the bars; [why it is that one](../../electrical/README.md#the-fuse-of-the-pelvis-connecting-board-2026-12-28). It does not guard the 98 mm of lead before it, and it stands behind the right leg's cables, where it is hard to change.
- **The bridges' sockets stand where ENCOS's manual draws them** ([electrical 35](../../electrical/README.md#7-references), p. 123): eight of CAN, two of 5 V and two of EtherCAT, all [JST's GH](https://static.chipdip.ru/lib/522/DOC041522456.pdf) with four contacts. That plug takes cores of AWG 26 to 30 with 0.76 to 1.0 mm of insulation, so the waist's and the legs' 0.25 mm² cannot go into it, and leads of 0.13 lie between. The two bridges and their shelf stand 5 mm further forward for the plugs.
- **The legs' jackets end beside the board**; until 2026-12-28 they were drawn on forward under the rack, whose room is free now.
- **The contactor's coil leads** come 3 mm further forward than what stood foremost there, to 105 mm ahead of the hips' axis. They have no polarity by [the maker's sheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf).
- **The cores bend** to at least 2.0 diameters, measured to the inner side, as at the bars.
- **Edge guards of plastic, 1 mm, stand on the upright edges of both webs**, where the cores go round. Before them, and before the ways were sought again, 23 cores passed within 0.5 mm of a bare edge. Now every core keeps 1.2 mm or more from the webs, 0.6 from the hip roll modules and their locks and 1.1 from trunk roll's. The contactor's two leads as good as rest on the rear web's guards.
- **What the modules draw, in simulation at an empty pack's 30 V**: a hip roll 1.4 A steady, 9.0 over a second, 56 at a peak, in the step that catches the body after a push backward; trunk roll 0.8, 5.6 and 36; all three together 2.4, 16 and 80. The cores bear that. **The plug's sheet does not**: 15 A steady and [30 A for a minute](https://www.lcsc.com/datasheet/C19268030.pdf), and ENCOS gives 30 A as the peak. A hip roll passes 30 A for 28 ms in all in the worst of the runs. Nothing read says what so short a pulse does.
- **A hip roll's module has two sockets**, one on each flat of its rear cap by ENCOS's drawing, either in or out by its debugging manual. The board feeds the inner one.

*Assumed*: the board, its plugs but the XT30s and the GHs, and its terminals; the diameters of the cores; how far a plug stands out of its socket, 2.5 mm; the guards' and the cap's profile, for which no part is chosen; **the way trunk roll's lead leaves its module**, 58 mm ahead of the hips' axis on the right, for SEmotor's sheet names neither plug nor bus. *Open*: its two cores of 1.5 mm², since the XT30's sheet lists wire to AWG 16 only, 1.31 mm²; the EtherCAT pairs' order from one bridge to the other; the line to the thighs' battery management, which branches at the board, and is to be tried. *Not drawn*: the leads of hip roll's and trunk roll's locks, for no lock is chosen.

## The parts placed last

Placed on 2026-12-25 at Plone's word, so that the shell is drawn round everything.

**The fourteen joint locks take 20 mm behind each module.** No maker prints the size of a module with a brake that fits here. Two that print both lengths for modules of 110 to 120 mm add 20 to 23 mm ([mechanical §2](../README.md#joint-locks-2026-12-24)); for one of 56 to 78 mm there is no figure, and the 20 is carried over. All fourteen lengths are *assumed*. The nine large ones are drawn 100 mm across, as the modules' slimmer rear end; as thick as the module, 124, hip roll's would cut 10 mm into trunk roll's module and hip pitch's would touch the plate between the legs.

| Lock | Room | What it moved |
|---|---|---|
| Hip pitch | 20 mm | The module 16 mm outward, the hips' plates with it, 327 mm across, so that the arms have to hang at least 4° out, 2 before, and hang 7: the two locks face each other between the legs, where only 4 mm were free. The plate between them is 20 mm thick, 24 before |
| Hip roll | 20 mm | The module 9 mm outward and 8 up, clear of the hip and of trunk roll's module |
| **Hip yaw** | **12 mm** | The module 12 mm down, onto the pack in the thigh: **8 short of the 20** |
| Knee, ankle pitch | 20 mm | Inward; between the knees stay 55 mm, between the calves 47 |
| Ankle roll | 20 mm | Forward: the instep is 133 mm long before the ankle, of 166 |
| Trunk pitch | 20 mm | The bearing and its arms to the right, the axis 10 mm up, which gives back 5° of leaning. Shoulders, neck and head stay |
| Trunk roll | 20 mm | Forward, 109 mm before the body's middle |

**The other parts:**

| Part | Where | Its size |
|---|---|---|
| Stop request button | On the breastbone, 1.425 m up, flush | EAO's drawing |
| Charging inlet | On the chest's left side, low, 1.31 m up, before the arm: free whether the body sits or lies on its back | Rosenberger's drawing, 28.5 mm square, 18.8 deep; 11 mm behind it for its wires to turn |
| Inertial unit | On the chest's top plate, before the neck | Xsens' |
| Force sensor of the foot, and its board | The sensor between two plates, 30 mm before the ankle, so that all the foot carries goes through it; the board in the heel. Before, a layer 4.5 mm thick stood for both | Sunrise Instruments' |
| Current sensor of the BMS | In the chest, on the right, behind the BMS and over the pack at that side, 1.361 m up: round the lead of the chest's own string, which passes it from front to back (Plone, 2026-12-26); in the pelvis before, where it would have [counted wrong](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25). 1.8 to 2 mm are left round it | LEM's drawing of the [DHAB S/134](https://www.lem.com/sites/default/files/products_datasheets/dhab_s_134.pdf), 62 × 53.5 × 24 mm without its plug: that it is the part the BMS's maker sells as CS134200 is inferred from the number and the two ranges, not stated. |
| Fuse of the chest's string, and its lead | On the right at the chest's front, on end before the pack's right-hand box, so that only a short copper strap lies before the fuse. The lead goes from its upper end through the current sensor, back and inward under the shoulder pitch module, and through a hole of 10 mm in the chest's right side plate to the power board (Plone, 2026-12-26) | The maker's outlines, [chosen here](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25). The lead bends to 20.3 mm at the tightest, and its maker allows 19.8 for one bend at its end. Its way and the hole, 30.5 mm before the shoulder's axis, were set again on 2026-12-26 (Plone): the first way bent to 17.8 mm over about 1 mm, which a check at too few points had missed. The least room: 0.5 mm from the fuse's plate to the BMS, 1.0 from the fuse to the pack, 1.4 from the lead to the pack. The plate that insulates, the lug and the straps are *assumed*. The plate has a foot, bolted to a tongue of the chest's floor under the BMS (Plone, 2026-12-26) |
| Links between the pack's three boxes in the chest | At their rear, before the fans. A copper strap from the middle box to the left one carries the whole 70 A; two wires of 4 mm² cross under the middle box from left to right with half of it each; from the right box the plus goes under that box to the fuse, and from the middle one the minus goes down to the rear power board (Plone, 2026-12-26) | *Assumed*: straps 12 × 2.5 mm, wires 4.2 mm across |
| Power board, in two parts | The rear one stands across the chest, with the two converters side by side behind it, their heat sinks in the air just before the upper back's fans, 14.1 and 12.2 mm from them, and the capacitors before it on the left. The front one lies over the ends of the waist's cables, 1.32 m up, with the fuses, the two small relays, the plugs and the [ends of the waist's motor and thin cores](#the-waists-cables) on it and the 5 V converters, the coils' driver and the 3.3 V regulator under it. A copper bar joins the two on the left (Plone, 2026-12-26) | The makers': the [converters](../../electrical/README.md#gems-v0s-power-2026-12-24-plan-d-14), their heat sinks (Plone, 2026-12-26), the 5 V ones, the relays, [the fuses](#the-boxes-at-their-makers-sizes), the capacitors, the input ones 16 × 25 mm. *Assumed*: the two circuit boards, the plugs, the terminals, the bar under the string's lead. The 12 V converter's pins are trimmed to 0.5 mm, since the monitors stand 1 mm before that board |
| Seven monitors of current and voltage | In the chest's floor, on end in a row to the right of trunk yaw's module, between the two halves of the power board, 1.29 to 1.34 m up, soldered to one connecting board, 1.6 mm thick, that stands against the chest's right side plate, with a printed foot under them (Plone, 2026-12-26). Since 2026-12-27 (Plone) that board runs on to the front below the front power board, 123 mm long in all, takes the chest string's six cores in three connectors there, and is bolted to both halves of the power board ([how](#the-waists-cables); [what they show](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)) | A dealer's: 30 × 22 × 3 mm, one every 10 mm, without the two ears, which may be cut off. Amass's sheet: the connectors, 17.1 × 13.3 mm and 30.4 deep when plugged. The board stands 1.5 mm off the side plate, which is to be covered with film, 2.7 off the rear power board, 1.7 off the 12 V converter behind that, 1.5 off the front one, 1.0 above the chest's floor and 0.9 off the chest string's lead; this page said 1.4 for the rear one until 2026-12-27. *Assumed*: the board, its copper strips, the foot, 8 mm above for the plug, the bent copper bar to the rear board |
| Antennas | Two for mobile, one across the top of the chest before and one behind, 1.47 m up, 17 and 19 mm from the nearest metal; three for Wi-Fi on one strip behind the head, 12 mm from neck pitch's module and 6 from the harness (Plone, 2026-12-25) | Taoglas's [FXUB85](https://www.taoglas.com/datasheets/FXUB85.07.0150C.pdf), 164 × 21 mm, which asks for typically 20 mm from a ground, and [FXP523](https://www.taoglas.com/datasheets/FXP523.A.07.A.001.pdf), 80 × 20. In the head, at the router's height, there is no such distance |
| Router | In the head, above the real-time PC, its network sockets to the front and its antenna sockets to the back since 2026-12-25; before, they faced the head's sides, 25 mm from the cover | Teltonika's drawing: 130.4 mm across, 42.6 high, 95 deep and 103.4 with the sockets |
| Battery management and fuse of each thigh's string | At the front of the thigh, before its cells, 9 mm thick and 95 across; the fuse behind it, lying across on a plate that insulates, between the two rails (Plone, 2026-12-26) | Enepaq's; Mersen's outline, 81 mm over the blades by its maker's page. 1.4 mm are left from each blade to the aluminium rail, so the rails carry a film; the film, the plate and the bolts are *assumed* |
| Harness | On the thigh, the calf and into the hip, flat rows of cables; through the [waist](#the-waists-cables) and the [neck](#the-necks-cables) each cable by itself; in the foot and the chest a run 8 and 16 mm thick | The rows and the cables from the makers' figures; the other runs *assumed* |

**Between two links the harness hangs in a loop**: see [the next section](#the-harness-at-the-joints).

**The trunk needs no duct.** Its cover is one: between the parts at least 100 cm² stay open at every height from the pelvis to the chest, the least 1.29 m up, beside the chest string's three connectors, 101 at the chest's floor, where the tongue for the fuse's carrier takes 9 of them, under the BMS, and 109 at the waist, beside its cables; the 1.44 m³/min asked there passes at up to 2.4 m/s (`--air`). **The two fans at the upper back stand 10 mm further back since 2026-12-26** (Plone), 12 mm and more behind the power board, whose converters' heat sinks now fill its last 11 to 15 mm: before, the board and the chest's plates shut four fifths of each fan's ring from 5 mm away, which would have taken [most of the pressure there is](../../electrical/README.md#6p-gems-v0s-heat-and-its-fans--d-18-2026-12-25). It makes the chest 10 mm deeper. One sheet parts the main path from the computers' branch, which the chest's own plates close, with [a guide](#the-boxes-at-their-makers-sizes) in it since 2026-12-27. Covers' gaps, and the turns between, are not reckoned.

**Each calf has a fan of its own** (Plone, 2026-12-25). The leg's one fan stood in the thigh, and no way was found for its air past the knee: the module fills the joint from side to side, a hose behind it is pinched as the knee bends, one before it stands out of the knee. So the thigh's fan now serves the knee, and a second of the same kind stands in the calf, before the shank and under the ankle pitch module, 2 mm below the plate that carries it. It draws in at the shin; its air goes round the shank and up past the module, and is to leave behind, below the knee. The cover is the duct here too: at least 14 cm² stay open beside the module, where the 0.24 m³/min asked at most passes at 2.8 m/s, and 16 mm are left behind the fan. The calf is 90 to 106 mm wide there where 60 to 79 are drawn; the fan stands 10 mm outward of the leg's middle, so that inside it is flush with the ankle and outside hardly passes the rod. The shank's tube was set 6 mm back to let the fan stand less far out at the shin, still 7 to 14 mm before the drawn front; 10 mm would have cost the ankle 5° of its 50. Two strips of aluminium, 12 × 2.5 mm, hold it behind the lower and the upper holes of its frame, each on two feet screwed to the shank's tube (Plone, 2026-12-26): by hand calculation about 43 MPa at 50 g. They leave 36 cm² open round the fan, where the air passes at 1.1 m/s. The ankle roll module, in the instep, gets none of this air.

## The harness at the joints

The cables are chosen by what they carry ([electrical §6q](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)) and lie side by side in a flat row, 11 to 33 mm wide and one cable thick. Across a joint the row hangs in a loop between two clamps. [`wires.py`](wires.py) bends each loop over the joint's travel, looks for the tightest place, and measures how near it comes to every other part (2026-12-25).

![The hips from behind: the cables come down between the two fans, hang in a loop behind each hip, go round its outer corner and down the thigh's outer side; green, the seat's pads](media/gems-frame-hips.webp)

**All eighteen kinds of joint have their cables drawn through** since 2026-12-26; at trunk roll and trunk pitch the cables lie in two rows, one over the other, and at trunk yaw they [roll along the waist](#the-waists-cables); the neck's two joints share [one way](#the-necks-cables), and at shoulder pitch the cables [roll round the module](#the-arms-cables), neither in this table:

| Loop | Length | Least radius while walking, of what its cables ask | Over the whole travel, of what they ask now and then | Nearest part |
|---|---|---|---|---|
| Hip roll, one on each side of the pelvis | 143 mm | 50 of 45 mm | 39 of 37 | 3.0 mm |
| Hip pitch | 144 | 48 of 45 | 37 of 37 | 5.2 |
| Hip yaw | 163 | 46 of 45 | 37 of 37 | 2.0 |
| Knee | 181 | 60 of 34 | 30 of 28 | 0.8 |
| Ankle pitch | 95 | 34 of 30 | 34 of 25 | 3.2 |
| Ankle roll, behind the heel, at every angle of ankle pitch | 104 | 30 of 30 | 27 of 25 | 2.6 |
| Trunk roll, two rows | 146 | 50 of 49 | 50 of 42 | 8.2 |
| Trunk pitch, two rows on the right | 104 | 49 of 49 | 42 of 42 | 3.8 |
| Trunk yaw, three layers on the left | 194–258 | each cable at its own, 22 to 39 mm, at every angle | the same | 1.0 |
| Shoulder roll, before the joint | 157 | each cable at its own, 28, 32 and 28 of 27, 23 and 19 mm | the same | 2.8 |
| Shoulder yaw, on the upper arm's outer side | 207 | the same, 29, 24 and 20 | the same | 2.0 |
| Elbow | 143 | the same, 28, 24 and 20 | the same | 1.7 |
| Wrist yaw | 155 | 33 of 25 | 25 of 25 | 1.9 |
| Wrist pitch, on the module's rear face | 79 | 26 of 25 | 25 of 25 | 0.8 |
| Wrist roll, behind the hand | 130 | 32 of 21 | 22 of 21 | 2.1 |

- **The leg's cables pass behind the hip** (Plone, 2026-12-26), from the pelvis to the thigh in one drawn way: the power cable from [the bars](#the-pelvis-three-bars) since 2026-12-27, the other three from [the connecting board](#the-connecting-board) since 2026-12-28. They spread and bend down between the two fans, which stand 42 mm further out for it. Behind the hip they lie flat in hip roll's loop, go round the rear corner of the hip roll link under its rod, and on into hip pitch's loop on the outer side and, almost straight, hip yaw's below it. In front there was no way: the raised thigh sweeps all that lies more than 99 mm before the joint.
- **They are tried with the hip's three joints turned at once**, 324 postures, of which 306 are clear of the body itself: nothing meets the cables, and the least room is 1.7 mm, to hip roll's rod. **Hip pitch keeps its radius over all its travel**, a deep squat among it; the loop before kept it only to 85° of flexion.
- **Hip yaw's loop keeps to the thigh's outer side** (Plone, 2026-12-26). As first drawn the same day it hung behind the thigh, 90 mm from the hip's axis, and a seated body would have rested on it. Now it is 57 mm from the axis with the thigh level and the foot straight ahead, and [the seat's pads](#the-seat) touch first. The thigh's top is slimmer for it.
- **Several loops pass a part at less than a millimetre.** That is clear on paper and too little for a real one, whose cables sag and are not all alike.
- **A neighbouring joint can bring a part into a loop.** So each loop is also tried while every joint next to it goes through the whole of its travel, in steps of 10°, one limb moving alone. Until 2026-12-25 the neighbours were tried only at the ends, where two parts often meet already; that hid that the raised thigh cut into hip roll's loop, up to 7.5 mm deep, before it was moved behind the hip. One is left where the cables meet a part and the parts do not meet each other: wrist yaw's, in the last half degree of the elbow's 150, 0.8 mm. Shoulder yaw's old loop met the charging inlet and the right pack box as the arm swung inward; the new one is clear as far as [shoulder roll now goes](#how-far-the-joints-turn).
- **The loops make the limbs thicker**: the elbow, the thigh's top, the knee and the ankle [stand further outside the drawing](#against-the-concepts-outline) than before.
- **The cables cannot go through the middle of the modules** (makers' drawings, 2026-12-25). Of the modules chosen for the shoulder, the neck, trunk yaw, the wrist and ankle roll, only the neck's, EC-A3814-H14-107, has a hole, 8 mm wide: one cable, where eight or more cross. No hole is drawn in EC-A4315-P2-36, EC-A4310-P2-36, EC-A10020-P1-12 or DM-J4340-2EC. ENCOS's hollow planetary modules have holes of 4 to 14 mm; the 14 mm one is 88 mm across where the present one is 56. A straight cable would also have to twist with the joint: igus allows its CF9 cables 90° either way over a metre, which over a module 60 to 80 mm long is 5 to 7°, and all these joints but the ankle's turn 40° or more.
- **Wound round the axis like a clock's spring, the cables were tried at the shoulder** (2026-12-25), and are not drawn: the upper arm, drawn inward, sweeps through the room such a coil needs. They [roll round the module's barrel](#the-arms-cables) instead.
- **A flat slip ring stays a candidate for shoulder pitch** (Plone, 2026-12-25), not drawn and, since a way was found, not needed: a ring that passes the current through sliding contacts, so that no cable has to bend. JARCH's [JSR-PS108-14S](https://www.throughboreslipring.com/sale-10900191-ultra-thin-pcb-slip-ring-14-circuits.html) is 5 mm thick, with a bore of 108 mm and 14 circuits of 10 A. Its maker does not print the outside diameter, the life of this model, what a circuit bears in pulses, or whether CAN passes.
- The loops' shape leaves out the cables' weight, their stiffness out of the plane and the set they take.

## The waist's cables

![The waist from the front left, the arms left out: the cables come round the belly from the right, roll along the waist's left side and turn up through the slot in the chest's floor; red power, yellow 24 and 5 V and the coils, blue EtherCAT, green CAN, light blue the trays, violet the clamps](media/gems-frame-waist.webp)

![The waist from behind and the right: the two rows of trunk roll's loop, and trunk pitch's beside the module, both in black; the thin blue rings, here as above, are the concept's outline](media/gems-frame-waistback.webp)

**Ten cables go up in one drawn way** (Plone, 2026-12-26; [`waist.py`](waist.py)), from the pelvis to the chest's front power board: three for power, three for 24 and 5 V and the locks' coils, three for CAN and one for EtherCAT. In two rows of five they hang in trunk roll's loop behind the waist, turn its right rear corner, hang in trunk pitch's loop at the right and go round the belly to the front. Past trunk yaw they roll: three layers deep they lie along the waist's left side, the lower run clamped to the waist and the upper to the chest, and the bend between them travels half as far as the chest turns. From there they rise through a slot in the chest's floor to the last clamp, where their jackets end and [their cores part](#the-waists-cables). Each is 0.75 to 0.83 m long as drawn, its cores 30 to 111 mm more; all ten weigh 0.42 kg without them.

**What it asked of the body** (Plone, the same day):

- **Trunk yaw turns 80° each way**, 90 before. At 90 the cables going up into the chest cut 8 mm into the arm that holds trunk pitch's bearing.
- **Bent forward more than 45°, the trunk leans left no further than 15°**, 20 otherwise: there hip roll's lock comes up into the cables. It is a [limitation of the body](../../../spec/02-structure-and-motion.md#26-actuation-and-manipulation), which no single joint's limit shows.
- **All the cables of trunk pitch hang on the right**, in two rows; before, half hung on the left, where the cables now roll.
- **The arm at trunk pitch's bearing is 36 mm wide above 1.23 m**, 52 before, and the top plate's end over it as wide. By a hand formula it sees 32 MPa.
- **A slot of 27 × 36 mm in the front of the chest's floor.** By our own plate model the floor sees 94 MPa at the worst with the slot and 91 without, as drawn, with 144 Nm of trunk pitch and 79 of roll together, against 276; not a fall.
- **The EtherCAT cable is thinner here**, 5.4 mm for 7: Dyden's RM205 with two screened pairs, a [candidate](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25).

**What stands near.** In 480 postures of the trunk, the arms and the hips nothing meets the cables, the trays or the clamps. The least room is 0.1 mm, between the cables and their own trays and from a shelf to hip roll's module with the trunk bent 60° and leaning 15° left; next come 0.2 from the cables to trunk roll's module. Side by side in the clamped ways the cables touch.

**The arms can reach them: a limitation of this body** (Plone, 2026-12-27; [spec 02.6](../../../spec/02-structure-and-motion.md#26-actuation-and-manipulation)). This page said on 2026-12-26 that of 2,016 postures of arm and trunk one met the cables, by 0.3 mm. That was tried too coarsely: with the trunk leaning back 30° and turned 80°, the arm close to the body, an elbow comes 18 mm into the cables behind the waist, though no other part meets. An elbow stays clear of them where both of these hold:

- **Beside and behind the body neither upper arm goes inward of straight down**: from 25° forward to all the way back. Further forward the 6° inward [stay](#the-arms-cables).
- **While the trunk leans back more than 15° and is turned more than 45°, both upper arms stay at least 8° outward.** At rest they hang 7° out.

Tried over 15 million postures, 12,600 of each arm with 595 of the trunk, in steps of 5 to 30°, first by distances on a grid of 5 mm and then exactly where something came near. With the forearm not turned inward the arms meet the cables or clamps in 19,365 of them where the body is clear of itself, all outside these two bounds; inside them in none, nor in 10,583 more taken at random. The least room is 0.6 mm, at 8° outward, to the first clamp. Every posture commanded in the [simulation](../../simulation/README.md) lies inside them.

**A hand can still reach the waist** (found the same day). With the upper arm drawn back 8 to 59°, the elbow bent 110 to 138° and the forearm turned 7 to 24° inward, the wrist goes under the chest into the cables, up to 25 mm, and holding the upper arm outward, tried to 25°, does not stop it. It is a body touching its own waist, which the cover will stand before. The waist with its cables, clamps and cover is to be read as one solid part of the body.

**The radii** are what the makers ask, sampled finely: 5 diameters, for CAN 4, in the bend at trunk yaw and in the loops while the body walks; 4 to 5 in the loops at the ends of the travel; 3 to 4 where a cable is clamped. That the EtherCAT cable bears 4 there is *assumed*, as igus prints it for its own bus cable's fixed run. In the clamped ways most cables lie right at the limit, with nothing to spare.

**The trays** keep the layers apart as they roll: a shelf under each, a ceiling over it and two walls between (Plone, 2026-12-27). The shelves stand on a lower tray, screwed to the outer face of the arm at trunk pitch's output, and the ceilings hang in an upper one, screwed up into the chest's floor. Both are printed in PA 12, HP's flame-retardant 3D HR PA 12 FR, a [candidate](../../bom/avl.csv) for the cover too, which by its data sheet reaches V-0 only from 2.5 mm, more than these parts have. The walls are sheets of stainless spring steel, 0.4 mm thick: by a hand formula, held at one edge and stopped at 150 g in a fall, aluminium of 0.5 mm would see 274 MPa of its 190, and the steel sees 429, so it has to be a hard grade; none is chosen. The chest's walls end 111° round to the left, 128 before: turned 80° they cut 3 mm into the cables behind the waist, which no check had tried until 2026-12-27.

**Seven clamps** hold the cables, one at each end of a loop, of the U and under the board, each in two printed halves drawn as one. The third and the fourth, on the right, have only a strap of 0.6 mm outside the cables, for the arm passes there. All the printed parts together weigh about 0.11 kg and the steel walls 0.07. *Assumed*: the screws, which are not drawn, and how the jackets wear on the trays.

**At the board the cables part** (Plone, 2026-12-27; [`cores.py`](cores.py)). Past the last clamp all forty cores are drawn:

![The forty cores in the chest from the front left, the pack, the battery management and the boxes before it left out: they fan out over the violet clamp, red the power cores, six of them to the three connectors on the left and six to the terminals on the right; yellow 24 and 5 V, green CAN and blue EtherCAT rise through the notch and turn over into their plugs; black on the right the charging branch's leads](media/gems-frame-cores.webp)

- **The chest string's six**, one plus and one minus from each power cable, plug straight into the monitors' board, by three of Amass's LCB30, one to a cable: two poles, shaped so that they go in one way only, held by a latch. They no longer cross the front power board. Until then they were to end on it, and beside the cut for their lugs its copper was 7.5 mm wide: by our own estimate, at 26 A a core for 30 s with one cable lost and air of 50 °C, it would have warmed by 24 to 35 K with terminals soldered on its face and by 47 to 69 with pins through the board. What is left there, the motors' cores, warms it by 4 to 6.
- **The motors' six** go to M3 screw terminals on top of the front power board, through angled lugs that come up through a cut of 12 × 23.5 mm.
- **The 28 thin ones** rise through a notch of 24.5 × 19.5 mm in that board's front edge and turn over into three plugs on top of it, contacts 3 mm apart: 2 × 6 for 24 and 5 V, 2 × 7 with one row empty for CAN, 2 × 2 for EtherCAT, so that none goes into another's place. With the plugs under the board no way was found that did not bend some cores too tightly.
- **Two bolted joints of M4 carry the joined 52 A on** from the monitors' board: at its front end a copper bar on the front power board, which also takes the string's plus lead, at its rear a bent bar of 10 × 2 mm to the bolt of the minus strap.

**The tightest core bends to 2.07 times its own diameter**, measured to the inner side of the bend, reckoned in two ways. EN 50565-1 asks 4 for ordinary laying and 2 for a careful bend, as two sheets of single cores [print it](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25); nothing was found from the cable's own maker for its cores. They are fixed at both ends and bend once, when they are laid. Between two cores 0.08 mm are left at the least, and 0.19 to the pack's middle box over the loops of the thin ones: that shows there is room, and is not a pattern to lay them by, since real cores do not lie so exactly.

*Assumed*: the cores' diameters, 2.6, 1.8, 1.7 and 1.1 mm, from the cables' own; the plugs' height of 20 mm; the M3 terminals' outline, 7 × 7 mm, their 50 A, read on dealers' pages only, and the lugs. The M4 terminals' width and height are from their maker's page, their drawing not opened. **What it asks when it is put together:** first the string's three connectors, then the front power board, then the three thin plugs, then the pack's middle box and the BMS, which so have to come out before a thin plug can; the pins of the rearmost connector, which has the side plate behind it, are cut to 0.5 mm; the monitors' board is live as long as the pack is joined to it. The two joints tie three boards together rigidly, and what a fall does to them is not reckoned.

**It fills the waist.** The cables with their trays and clamps stand 100 mm out on the left and 105 on the right, where the concept draws 94 to 99 half across: with the cover the waist is 1.14 times as wide as drawn at 1.18 m and 1.02 at 1.22, inside the drawing before. Round the parts, cover counted, it measures about 68 cm at its fullest, 1.20 m up, where 61 are drawn and 58 were before; **Plone accepted that** (2026-12-26). At its narrowest, 1.16 m up, it measures 49 cm; Plone allows up to 55 there if the parts come to need the room (2026-12-26).

## The neck's cables

![The neck from the front right and from behind on the left, the arms left out: red 12 and 24 V, blue the network on the left and EtherCAT on the right, green the thin cables of four cores, violet the depth camera, white the two mobile antennas, yellow neck pitch's motor; the thin blue rings are the concept's outline](media/gems-frame-neck.webp)

**Ten cables, drawn whole and checked together** (Plone, 2026-12-26; [`neck.py`](neck.py)). Eight go up to the head, four in a flat row on each side of the neck, close to the axis neck pitch turns about, where the head's turning and nodding moves their ends least. Two end at neck pitch's own module and go up behind the neck, so that only neck yaw moves them.

| Where | Cable | Type | Length, mm | Least radius, of what is asked, mm |
|---|---|---|---|---|
| Left | 12 and 24 V for the head | CF9, 4 × 0.75 mm² | 223 | 36 of 30 |
| Left | Network | Dyden RM205, four screened pairs | 221 | 38 of 29 |
| Left | Stop request button | Dyden RM205, 4 × 0.1 mm² | 224 | 28 of 19 |
| Left | Mobile antenna, one | coaxial, 1.4 mm | 218 | 15 of 7, *assumed* |
| Right | Depth camera | coaxial, 2.8 mm | 222 | 48 of 42 |
| Right | The joints' EtherCAT | Dyden RM205, two screened pairs | 225 | 40 of 27 |
| Right | Inertial unit | Dyden RM205, 4 × 0.1 mm² | 226 | 28 of 19 |
| Right | Mobile antenna, the other | coaxial, 1.4 mm | 222 | 27 of 7, *assumed* |
| Behind | Neck pitch's motor | CF9, 4 × 0.5 mm² | 118 | 34 of 27.5 |
| Behind | Neck pitch's CAN | Dyden RM205, 4 × 0.1 mm² | 120 | 34 of 19 |

**How it was checked.** Each cable hangs free between two clamps and takes the shape of least bending for its length, off the parts, off the other nine and inside the neck's cover. From upright the neck is turned step by step to 75° of yaw and 40° of pitch each way, 81 postures. The cables touch each other and the parts beside them lightly, by 0.3 mm at most in the reckoning. The cables' weight, their set, friction and their twist, up to 75° over the free length, are left out.

**What it asked of the body** (Plone, the same day):

- **The neck is thicker than drawn.** Over a cover of 5 mm that all its postures fit into, it measures 34 cm round at its foot and 36.5 under the chin, where about 27 are drawn. **Plone accepted that.** Less travel does not make it slimmer, and with 2 mm less room on the right the depth camera's cable bends too tightly.
- **The lower clamps stand in the chest**, 1.44 m up, in the 18 mm between the compute module and the chest's side plates: with clamps on the top plate the cables were too short for what the head's turn takes. The top plate has a slot on each side for it, 42 × 14.5 and 43.5 × 14.5 mm, and a notch at the rear.
- **The head's floor is 104 mm wide**, 124 before, no wider than the real-time PC on it, and the lower outer corner of neck pitch's cradle is cut off.
- **The reading camera and the microphones' board plug into the real-time PC in the head**, not into the edge module in the chest: no way was found through the neck for a USB 3 cable, whose slimmest found asks for a radius of about 50 mm, by a search excerpt. What they cost the real-time loop is [to be measured](../../electrical/README.md#gems-v0s-links-and-keys-2026-12-24-plan-d-7-and-d-16).
- **A small network switch stands in the hollow between the chest's two forms**, so that the OBC and the edge module share one line to the head.

**Open.** The ways below the lower clamps and past the upper ones; the clamps' shape; the cables' twist and wear; the top plate's strength with the slots; the impedance of the thin network and EtherCAT cables, which their maker does not print; the bending radius of the antennas' leads.

## The arm's cables

![The left shoulder from the front and from behind: three cables lie round the shoulder pitch module between two guides, hang in a loop before the joint, go round the upper arm to its outer side and down past the elbow; in the chest the right arm's two power cables cross to the left; red the motors, yellow the hand's 24 V, green CAN, light blue the guides, yellow bands the mobile antennas](media/gems-frame-shoulder.webp)

**Three cables an arm, drawn whole** (Plone, 2026-12-26; [`shoulder.py`](shoulder.py)), from the chest's power board and CAN bridges to the splice in the forearm: 1.2 to 1.3 m, 94 g on the left and 101 on the right. They are thinner than the three before, because the thicker ones found no way: Dyden's RM205 with cores of 0.3, 0.2 and 0.1 mm² for the motors, the hand's 24 V and two lines of CAN, 5.1, 4.5 and 3.8 mm across ([electrical §6q](../../electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)). They keep their order all the way, so none crosses another.

- **At shoulder pitch they roll.** Side by side they lie round the module's barrel, one run held by the chest and the other by the shoulder link, 20 mm outward of the first cable and more; the U between the two travels half as far as the arm turns, over all 250°.
- **From the barrel's top they go forward** and hang in one loop before shoulder roll, go round the upper arm's front to its outer side, hang in shoulder yaw's loop and the elbow's, and end behind the forearm. The splice box moved 3 mm inward for the last bend.
- **In the chest all four power cables come down at the left end of the front power board.** On the right the current sensor stands in the way, so the right arm's two cross before the pack, over its front edge. The two CAN cables go over the BMS and down beside the CAN bridges, in the hollow between the chest's two forms.
- **Two guides hold the U**: a shroud on the chest's side plate over the inner run, and on the shoulder link a channel for the outer run, which lies beyond the barrel's end. Walls of 1.5 mm, about 11 g each in a printed polyamide; the material, their strength, and how they open to let the cables in are open.

**The radii**, sampled finely, are 27.2, 23.1 and 19.6 mm in the U, where the makers ask 27, 23 and 19, and at least 3% more than asked everywhere else. The loops were reckoned a second time in another way, as a chain of 100 links: the least radii agree within 2%, the lines within 1.4 mm.

**What stands near.** In 1,320 postures of shoulder and elbow, of which 1,254 are clear of the body itself, nothing meets the cables on either side but a hand reaching into the hollow of the chest, where the cover will be. The least room is 0.2 mm, to the chest's side plates, along which the inner run lies, and 0.3 to the barrel and the guides, as drawn; 0.5 at the forearm, to hip roll.

**What it asked of the body** (Plone, the same day):

- **Shoulder roll goes from 6° inward to 170° outward.** Further in, the forearm's cables meet the router with the arm overhead, or the right elbow's loop the waist's cables with the arm drawn back; further out, shoulder yaw's loop meets the guide. The parts alone allow 8° in on the left, 10 on the right, and 180 out. It is a [limitation of the body](../../../spec/02-structure-and-motion.md#26-actuation-and-manipulation), narrower than the travel the joint is declared with.
- **The upper arm is thicker below the shoulder and thinner above the elbow.** With a cover of 5 mm it measures 31.3 cm round at 1.325 m up, where it was 26.1, and 22.2 at 1.25, where it was 25.6. **Plone accepted that.** The shoulders stay 412 mm across.
- **The chest's upper front stands further out**, up to 1.28 times the drawn depth at 1.42 m, 1.14 before, where the CAN cables go over the BMS; it stays inside the straight line from the chest's front to the antennas.

**Open.** The CAN cable has four cores, so two lines, and the hand [shares the wrist's](../../electrical/README.md#gems-v0s-chain-2026-12-24-plan-d-3-and-d-13) (Plone, 2026-12-26), which is to be tried; so are the two lines side by side, unscreened. The clamps, the plugs at the board, whose size is *assumed*, and at the bridges; twist, wear, weight and stiffness, all left out; the guides.

## The seat

Plone asked on 2026-12-26 for the space at the buttocks: light damping pads and a small gap. There are four, of the silicone foam already chosen for the pinch points, BISCO HT-800, in the thickest sheet its maker lists, 12.7 mm.

| | Lower, two | Upper, two |
|---|---|---|
| Where | Under the hip pitch module, on the hip roll link, so that they do not swing with the thigh | Behind the hip, under the pelvis' fans |
| Size | 88 × 88 mm | 70 × 56 mm |
| Held by | A saddle of 3 mm sheet, screwed to the link's front and rear plates | A bar 5 mm thick, on the end of the pelvis' keel |
| Gap before what it guards | 4 mm to the module | 2 mm to the cables below, about 20 above |
| Task | The body sits on them | Leaning back or lying, they touch before the fans |

**Seated with the thighs level**, the lower pads are the lowest there is, 82 mm under the hip's axis. The saddle follows at 69, the hip pitch and knee modules at 62, hip yaw's cables at 57. No part and no cable meets the pads or what holds them in any of the hip's 306 clear postures, and no joint lost travel.

**What they carry, by hand formulas** (`--loads`). The feet on the floor, the arms bent, the body's middle stands 142 mm before the hips and the feet 424, so each lower pad bears 254 N: 33 kPa, half of the 67 its data sheet gives as the foam's compression force deflection. The saddle sees 31 MPa, and the upper pads' bar 100 with 200 N on one pad, against 276, the handbook's yield of 6061-T6. The 200 N are assumed.

**It is a seat, not a protector.** By our own estimate the foam takes up a drop of about 1 cm; a harder one goes through it into the saddle. The pads weigh 0.10 kg and what holds them about 0.56, in aluminium; both sit inside the allowances for foam and structure, so the body's 77.9 kg do not change. The upper pads stand 5.5 mm behind the fans, which leaves their air that much of a way when the body leans on a wall.

## Against the concept's outline

With 5 mm of cover a side:

| | Across | Front to back |
|---|---|---|
| Shoulders | 1.12 | |
| Chest | 0.94–1.07 | 0.97–1.28, 1.24 before the arm's cables, 1.22 before the computers' fan moved back; 1.11–1.21 at the upper back's fans, 1.07–1.17 before they moved back |
| Hips, at the joint | up to 1.04, 1.07 before the cables went behind | 1.17; 1.07 at the seat's upper pads, 1.04 before them |
| Hips, above the joint | up to 1.28, 1.17 before the locks | up to 1.30 |
| Waist | up to 1.14, inside before [its cables](#the-waists-cables) went round it | up to 1.43, 1.35 before the cables lay in two rows behind it, 1.28 before the harness |
| Upper arm, below the shoulder | 1.31, 1.14 before [the arm's cables](#the-arms-cables) were drawn | 1.26, 1.05 before |
| Elbow | 1.23, 1.14 before the harness | 1.11, 1.24 with the elbow's loop before |
| Forearm | 1.25, 1.17 before | 1.16 |
| Wrist | 1.44, 1.64 before | 1.33, 1.42 before |
| Thigh, above the knee | up to 1.19 | inside |
| Thigh, at its top | up to 1.21; 1.25 for a few hours, with the loop behind the thigh, 1.18 before | inside |
| **Knee** | 1.44, 1.35 before the harness, 1.13 before the locks | 1.23 |
| **Calf, at its module** | 1.41–1.56, 1.22–1.34 before | 1.23 |
| Calf, at its fan | 1.28–1.49, 1.12–1.34 before it | 1.15–1.38 |
| Ankle | 1.37–1.45, 1.21–1.34 before the harness | 1.32 |
| Head | inside | inside |
| Neck, upright | up to 1.30, inside before [its cables](#the-necks-cables) | inside; more round all postures, see there |

**The foot stands forward of the ankle**, 85 mm behind it and 166 ahead. The concept draws less heel, 56 mm, which did not [hold the body](#the-heel); so the heel stands out 29 mm further than drawn. Until 2026-12-25 the ankle stood over the foot's middle. A slim ankle needs it: ankle roll's module lies ahead of the joint, in the instep. The instep is 100 mm high there, fuller than drawn, and with the lock it reaches to 33 mm from the toe's end.

## How far the joints turn

One joint at a time, the others out of its way, in steps of 5°, everything in the frame against everything else, the limbs' joints on both sides, since the trunk's parts are not the same left and right. All reach what is declared but one:

| Joint | Declared | Clear | What stops it |
|---|---|---|---|
| Shoulder roll, inward, with the arm raised 60° forward | −40° | left −8°, right −10° by steps of 1° | on the left the charging inlet, −13° before it moved out for its wires on 2026-12-27; on the right the BMS's current sensor, −13° before it stood there. [The arm's cables](#the-arms-cables) allow −6° at every posture, and 170° outward of the 180 declared (Plone, 2026-12-26) |

**Trunk roll is declared ±20°** since 2026-12-25 (Plone), 30 and at most 45 before. The frame is clear to 25° one way and 20 the other, where the trunk pitch module and its lock meet the hip roll modules; 30 would take 5 mm more room one way and 10 the other. In [simulation](../../simulation/README.md) catching a push from the side takes 12° of it and a bag in one hand 10°.

**Trunk yaw is declared ±80°** since 2026-12-26 (Plone), 90 before, and the trunk leans left only 15° while it is bent forward more than 45°: [the waist's cables](#the-waists-cables) stop both.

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
| **Elbow module's own**, bending | 28.1 Nm | 28 Nm | **1.00** | 1 |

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
- **The foot did not grow**: it moved 29 mm back under the ankle. The roll module in the instep ends 113 mm ahead of the ankle, 133 with its lock, and still fits. A heel of 85 mm is 34% of the foot, as in the N1, and stands out behind the calf by that much more than the concept draws.
- **What it cost.** The posture for falling forward and the one for kneeling had to be [searched again](../../simulation/README.md#how-it-falls). The squat with 12 kg asks the knee 110 Nm, 98 before, by the [sizing table](../../electrical/README.md): with the toes shorter the body leans less far forward over them.
- **Not run**: a rounded heel, which touches the floor over less than its outline.

## Open

- **The calf at its module, the wrist and the knee stand furthest outside the drawing**, and at the calf and the knee it is the locks: whether they stay so wide depends on what a brake really adds.
- The elbow's own bearing, 0.4% over its rating at the peak, reckoned with the lighter wrists: accepted as it is, or given a second bearing.
- [The wrist](#the-wrist): its pitch module's bearing, play and losses; the splice box in the forearm, whose size is assumed.
- The calf's fan: the slots in front of the shin and below the knee, which are the shell's.
- The hand's mount: its front wall was widened from 28 to 36 mm and is asked for in 7075-T6 (Plone, 2026-12-26). By hand calculation it carries 204 MPa at wrist pitch's 27 Nm peak and 312 with wrist yaw's 36 Nm at once, against 503. The peaks are the modules' own; a fall on the hand is not in it, nor fatigue, and it has no shop drawing.
- The joint locks' part, and with it their real length; hip yaw's has 12 mm.
- **The room at the router's sockets.** Inside an oval as wide and deep as drawn, with a cover of 5 mm, 38 to 42 mm are free behind the middle antenna sockets and 20 behind the outer ones; 30 to 36 before the network sockets and about 15 before the power socket. Its maker keeps 45 and 30. The outer ones need angled plugs, and the power plug's fit is not shown.
- What the antennas give so close to metal. The mobile antennas' cables, 500 mm, need 370 to 430 from the chest to the router with the neck at its furthest, so 70 at least are left; 218 and 222 of them now lie in [the neck's way](#the-necks-cables), and the rest, down to the strips and up to the sockets, is not drawn.
- [The arm's cables](#the-arms-cables): two lines of CAN in one unscreened cable, the hand sharing the wrist's, the clamps and plugs, twist and wear, the guides' material and strength; and the rows between two loops that are not drawn.
- [The neck's cables](#the-necks-cables): what lies beyond their clamps, twist and wear, the top plate with its slots, the thin cables' impedance.
- Whether the current sensor is the part whose drawing was taken; the sizes assumed for [the links between the pack's boxes and the fuses' carriers](#the-parts-placed-last); what the cells' terminals and their bars really take of the room kept for them; what a fall does to the two bolted joints between the monitors' board and the power board's halves; that board's plugs, copper and filter chokes, and its eighteen branches, a count of our own, fourteen until 2026-12-27; the film behind the monitors' board and the one between them and the 12 V converter's pins, 0.5 mm away, and the wire that brings CAN and 5 V to the monitors' plugs.
- [The waist's cables](#the-waists-cables): the grade of the trays' steel walls, the cables' wear on the trays, the screws; the terminals' and plugs' makers' drawings; whether forty real cores lie in the room drawn for them; the thin EtherCAT cable's impedance; [the arms' reach to them](#the-waists-cables), a limitation of the body as it stands; what [the connecting board](#the-connecting-board) in the pelvis leaves open; the chest's floor in a fall, now that it has a slot.
- **The chest's fuse in a fall, and the hole beside it, by hand formulas** (2026-12-26). The side plate at the lead's hole sees 135 MPa of the 276 of 6061-T6, 2.05 times where 2.0 is wanted, with the shoulder pitch module pushing it with 6.76 kN and 300 Nm at once; ENCOS prints these for like modules and none for this one (`--loads`). In a limp fall the trunk strikes at 4.9 m/s; stopped in 8 mm, which is assumed, that is 150 g, and the 60 g of fuse, lug and lead's end pull with 89 N: 40 MPa in the carrier, where a laminate of glass and epoxy, G10/FR4, [bears 310 across its length](https://indico.cern.ch/event/568427/contributions/2336556/attachments/1366767/2070787/8667K43_Properties_4.pdf). Whether the fuse itself bears 150 g its maker does not say in what was read.
- The seat: how hard the body may sit down, the air of the pelvis' fans while it leans back or lies, what glues the foam, and the cover over the pads, which is the shell's.
- Not placed: the slots and their filters, which are the shell's.
- **The head's boxes have square corners.** Inside an oval as wide and deep as drawn, the router's would stand out by about 3% of its width and the real-time PC's, whose size is assumed, by 8; the plate under them did by a third before it was narrowed on 2026-12-26, and it can be cut round.
- Bolted joints, screws and pins of the new modules; the structure itself.
- A pack in three places: what a fall on the thigh does to the cells, and to the battery management before them.
