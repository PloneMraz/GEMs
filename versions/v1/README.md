# GEMs-v1

An upgrade of [GEMs-v0](../../spec/README.md), made by raising its specification. This page says what is raised and what follows; four chapters state it in full. What is not mentioned here is GEMs-v0's.

## What is raised

| | GEMs-v0 | GEMs-v1 | Chapter |
|---|---|---|---|
| Protection | impact protectors under a 2 mm plastic cover | impact protectors under an armour shell: stab, spike and handgun rounds, everyday impact | [02.4](spec/02-structure-and-motion.md#24-protection), [04.2](spec/04-shell.md#42-armour-shell) |
| Fire | no requirement | a flame-resistant textile and a declared limit at the shell | [04.4](spec/04-shell.md#44-fire-resistance) |
| One hand, arm level | 5 kg | 15 kg | [02.6](spec/02-structure-and-motion.md#load-cases) |
| Two hands, against the chest | 10 kg | 20 kg | [02.6](spec/02-structure-and-motion.md#load-cases) |
| Fastest gait | walking, 1.0 m/s | running, 2.5 m/s for 60 s | [02.6](spec/02-structure-and-motion.md#motion-envelope) |
| Touch | hands, soles, and pushes felt through the joints | a bought tactile skin over the body | [04.3](spec/04-shell.md#43-outer-layer-tactile-skin-and-textile) |
| Senses | sight, depth, hearing, touch at the hands | thermal sight, smell, taste, radio sensing, and a moving face with them | [05.3](spec/05-sensing.md#53-channels) |
| Raw data | 6.0 Gbps | 16 Gbps and more, so at least 8 : 1 compression | [05.4](spec/05-sensing.md#54-aggregate-rate-against-the-link) |
| Pack | 48 cells, 1.93 kWh | 60 cells, 2.42 kWh | [03.1](spec/03-energy.md#31-source) |
| Charging | by cable | by dock | [03.5](spec/03-energy.md#35-dock) |
| Rest | motors off on a support | sleep in tiers, for months or years | [03.3](spec/03-energy.md#33-tiered-sleep) |

## What follows

| | GEMs-v0 | GEMs-v1 |
|---|---|---|
| Body | 82.9 kg | 102.3 kg |
| Fixed mass | 15 kg | 20 kg |
| Cover or shell | 2.2 kg | 7.8 kg |
| Free-running time | 1.94 h | 1.97 h |
| Knee | 147 Nm, EC-A10020-P2-24 | 285 Nm, EC-A13715-P1-12.67 |
| Ankle pitch | 116 Nm, EC-A10020-P2-24 | 212 Nm, RMD-X12-P20-320 |
| Trunk yaw | EC-A4315-P2-36 | EC-A6416-P2-25 |

The other joints have the same modules in both.

**In the shared chapters** the raise adds little: the beacon has to survive sleep as well ([06.5](../../spec/06-audit-surface.md#65-low-power-beacon)); contact force is measured at the skin and not only estimated at the joints, and the vibration of the cardiac co-regulation module is logged as a contact with a person ([06.6](../../spec/06-audit-surface.md#66-contact-amplitude)); the software captures the radio, smell and thermal channels too, and compresses at 8 : 1 ([07.4](../../spec/07-firmware-and-software.md#74-what-software-must-guarantee)); a fall is of 102 kg.

## Chapters

| Chapter | What it raises |
|---|---|
| [02 — Structure and motion](spec/02-structure-and-motion.md) | Armour, loads, running, and the mass and modules that follow |
| [03 — Energy](spec/03-energy.md) | Pack, dock, sleep |
| [04 — Shell](spec/04-shell.md) | Armour shell, tactile skin, textile against flame, ventilation at this body's heat |
| [05 — Sensing](spec/05-sensing.md) | The senses added, the tactile layout, the data rate |

## Application frame

The groups of capability this version works through, as they were declared before the versions were split. GEMs-v0's own frame is in [01](../../spec/01-architecture.md#application-frame).

| Group | Level |
|---|---|
| **1 — Sensing and experience acquisition** | **Primary axis.** At or above human. Only the extreme surveillance end is trimmed |
| **2 — Technical manipulation** | Daily tasks and moderate precision, on static objects. Industrial force is out; so is lifting, carrying or dragging a person ([02.6](spec/02-structure-and-motion.md#load-cases)) |
| **3 — Harsh environments** | **An [upgrade](../upgrades.md#civil-rescue-in-fires-and-water)** past this version (2026-11-24): civil rescue in house fires and ordinary-depth water is not in it, since with the robotics of today an independent author cannot build a body that serves it. It works mainly indoors, and limits rain, water and direct contact with strong heat ([04.8](spec/04-shell.md#48-ventilation-and-surface-temperature)). Vacuum, radiation, deep sea and foundry work are out |
| **4 — Interaction and presence** | **Core.** Safe human contact, social presence |
| **5 — Durability** | One material standard covering everyday physical impact: strikes, knives, vehicle contact, handgun rounds, training impact |

**Where group 1 is trimmed:** everything that enriches direct physical experience is kept. What is reduced is the extreme through-obstacle reconnaissance end. **One deliberate exception:** RF and Wi-Fi sensing keeps its full capability at the hardware level. What it is used for is `⟦CTRL⟧`.

## Open constants

Those only this version needs; the rest are in [09](../../spec/09-open-constants.md).

| Value | Where | Bounded by, or why not filled |
|---|---|---|
| Protection level and coverage | [02.4](spec/02-structure-and-motion.md#24-protection) | The mass loop; each kilogram costs `γ` kg |
| Supercapacitor fitted or not | [03.1](spec/03-energy.md#31-source) | Determines whether peak power is actuator-limited or source-limited |
| Sleep depth and schedule | [03.3](spec/03-energy.md#33-tiered-sleep) | Depth against wake latency |
| Charging method and timing | [03.5](spec/03-energy.md#35-dock) | — |
| Use made of spatial RF sensing | [the frame](#application-frame), [05.3](spec/05-sensing.md#53-channels) | Capability retained in full at the hardware level |
| Fire: the temperature reaching the armour shell's face through the textile, against its UHMWPE's ≤ 70 °C | [04.4](spec/04-shell.md#44-fire-resistance) | The textile's data sheet gives no heat-transfer figure; the armour shell has no fire standard of its own (2026-11-22). Fires as a mission, and NFPA 1970, are on the upgrade path with group 3 since 2026-11-24 ([upgrades](../upgrades.md#civil-rescue-in-fires-and-water)) |
| RAM retention and root-of-trust clock power | [03.6](spec/03-energy.md#36-quiescent-power-and-the-sleep-ceiling) | Depends on the parts chosen. Immaterial against self-discharge |
| Full-CSI spatial sensing power | [03.6](spec/03-energy.md#36-quiescent-power-and-the-sleep-ceiling) | The one floor term that matters; depends on implementation |
| Exact self-discharge rate | [03.6](spec/03-energy.md#36-quiescent-power-and-the-sleep-ceiling) | Depends on the chemistry chosen. **The order of magnitude and the dominant term are established**, which is what the sleep ceiling needs |
| Ventilation: the module fans, the fans' operating points, the filters' replacement interval, the modules' winding-to-housing resistance, protection against water | [04.8](spec/04-shell.md#48-ventilation-and-surface-temperature) | The flows are set by the thermal network: 83 and 98 CFM on people's gait, 87 and 142 on the robot's, the stress case the fans are sized for (electrical §6i–§6m); the X12's time under load has no maker's data; the fan and filter have candidates; noise (≤ 57 dB(A) at 1 m) and slot area (~16 × 10 cm each end) decided 2026-11-24; water is the author's, for discussion; the resistance is ENCOS's to give or a module's to measure |
| Areal density of the foam padding and the tactile skin | [04.5](spec/04-shell.md#45-the-three-layer-division) | The foam's thickness waits for plan M-8; the fall protectors are read, 1.10 kg as a set (2026-11-23); the skin's vendor states no mass. The textile's is read (0.20 kg/m²); the armour shell's is held at 7.5 kg/m², against 7.22 for the hybrid as data sheets give it |
| Motion envelope: walking's cadence and step-length ranges, the rest after running, the duration of stairs, squat depth, the temperature reserve kept for standing up, the disturbance on stairs, fall height | [02.6](spec/02-structure-and-motion.md#motion-envelope) | Wait for sources, simulation and the modules' thermal data (plan D-2). Which motions are declared is the author's choice, row by row; running and balance recovery were declared on 2026-11-22, walking's top speed, 1.0 m/s, on 2026-11-23, its sustained speed, 0.5 m/s, and 10 min at the top on 2026-11-24, what a fall must protect, provisionally, the same day (spec 04.1), and the static holds, squat and one-knee kneel on 2026-11-24 |
