# 05 — Sensing

GEMs-v0 senses what moving, interacting and doing basic work need: it sees, hears, feels its own body and feels with its hands and soles. Later versions add senses; what each adds is declared there ([GEMs-v1](../versions/v1/spec/05-sensing.md)).

## 5.1 What it is for

| Experience | Channels |
|---|---|
| **Moving** | Joint angles and speeds, the inertial unit, joint torque from the motors' current, the force under each sole |
| **Interacting** — with people and things | Sight, hearing, speech, touch at the hands, pushes felt through the joints |
| **Basic work** — grasping, carrying, reading, writing | Sight fine enough for print, touch at the fingertips, wrist torque |

## 5.3 Channels

| Channel | Anchor configuration | Raw rate | Note |
|---|---|---|---|
| Sight around the body | colour, 1280 × 800, 60 fps, counted at 12 bit | 0.74 Gbps | From the depth camera, Orbbec Gemini 335Lg |
| Depth | 1280 × 800, 30 fps, counted at 16 bit; at least 300k points/s | 0.49 Gbps | The same camera, by stereo: 0.17–20 m, 90° × 65° |
| Reading | one 4K, 30 fps, counted at 12 bit, autofocus | **2.99 Gbps** | e-con Systems See3CAM_130E; it compresses this itself |
| Hearing | 4 microphones, 16 kHz, 16 bit | 0.001 Gbps | reSpeaker Flex XVF3800: finds where speech comes from and takes the unit's own voice out |
| Voice | loudspeaker, 10 W | — | Dayton Audio CE40-4, driven by the microphones' board. Synthesis is the Main Controller's |
| Proprioception | 43 joints × 4 channels + inertial unit, 1 kHz; the six of the wrists 500 Hz ([07.2](07-firmware-and-software.md#72-real-time-requirements)) | 0.006 Gbps | **Must not be cut**: 5.5. The inertial unit is an Xsens MTi-630 |
| Touch at the hands | the bought hand's own sensors ([04.6](04-shell.md#46-touch)) | negligible | |
| Force under each sole | six axes, up to 5 kN and 200 Nm, 1 kHz | negligible | Sunrise Instruments M3564F, one between ankle and sole, 30 mm before the ankle ([the frame](../hardware/mechanical/frame/README.md#the-parts-placed-last)) |
| Temperature of modules and contact surfaces | — | negligible | |

**The sensors were chosen on 2026-12-24** (Plone, [plan D-12](../plan/PLAN.md#3-decisions-that-block-everything-else)), all bought, for now: a better one replaces them if it turns up. Two things were given up for it.

- **No stereo pair in 4K.** The two 4K cameras for robots whose sheets were read have a fixed focus and run 4K at 15 and 22 frames a second, not 30; and by reckoning, a wide lens of fixed focus is not sharp both on a page and across a room. So one camera gives depth and a colour image of 1280 × 800, and another reads.
- **Four microphones, not sixteen.** They hear speech. At 16 kHz nothing above 8 kHz is heard, which music and the sounds around the body have. The array of sixteen found on sale is about 132 × 200 mm, too large for the head.

What is not known of them is in [09](09-open-constants.md).

The chain that keeps the body upright uses the inertial unit, the encoders and the soles alone; it has been run in simulation on the errors of comparable parts ([`senses.py`](../hardware/simulation/senses.py)).

**Reading.** The reading camera's lens is 61° wide and focuses from 0.1 m. If its 4K picture keeps the sensor's full width, it gives about 8.1 pixels per millimetre at 0.4 m, so 10-point print, its small letters some 1.8 mm high, spans 14 to 15 pixels. Whether that is enough is not sourced; a closer page gives more. The distance and the smallest print are open.

**Where they plug in** (Plone, 2026-12-26). The reading camera and the microphones' board are on the USB ports of the real-time computer, beside them in the head, which passes picture and sound on over the body's network; the depth camera's own line goes down to the edge module in the chest. A USB 3 cable has no way through [the neck](../hardware/mechanical/frame/README.md#the-necks-cables). What it costs the real-time loop is to be measured ([electrical §3](../hardware/electrical/README.md#gems-v0s-links-and-keys-2026-12-24-plan-d-7-and-d-16)).

## 5.4 Aggregate rate against the link

All channels together are **4.2 Gbps raw, nearly all of it sight**, against a link that carries about 1 Gbps at its best ([01](01-architecture.md#link)). The least the unit must compress is therefore **4.2 : 1**, and that fills the link with nothing to spare. The working figure is **8 : 1**, about 0.5 Gbps: half of the link's best. When the link gives less, resolution goes down before any sense is dropped ([07.4](07-firmware-and-software.md#74-what-software-must-guarantee)). What 8 : 1 costs the reading picture is not measured.

## 5.5 Proprioception is mandatory

Joint encoders, inertial unit and torque sensing, dense enough to distinguish **"I just moved"** from **"something moved me"**. This is the cheapest channel on the list and the one that cannot be omitted:

- **Experience.** A touch from another person must be cleanly separable from the body's own motion, or the experience being acquired is corrupted at source.
- **The platform contract.** Every change must be classified as self-caused or not *before* it is interpreted ([08](08-platform-contract.md)).

**GEMs-v0 has no torque sensor at its joints** (Plone, 2026-12-24, [plan D-17](../plan/PLAN.md#3-decisions-that-block-everything-else)): it takes the torque from the current each module reports. That asks for two things, and they are requirements:

- **Each module is calibrated on a bench before it is fitted**, its torque against its current, both ways and at rest. ENCOS says two of the same kind differ by up to 5%.
- **The controller makes up for what the reducer keeps**, estimated at 1 to 11 Nm by joint ([electrical §6o](../hardware/electrical/README.md#6o-torque-from-the-motors-current--d-17-2026-12-24)).

The controller must not give back more than a joint loses, or it trembles at rest. In [simulation](../hardware/simulation/README.md#what-it-senses), with losses known only to within half, the body does its tasks, but one step does not always catch it: in 50 to 56 draws of 60, by the side it is pushed to ([02.6](02-structure-and-motion.md#motion-envelope)). What is given up besides is the light touch ([04.6](04-shell.md#46-touch)). The choice is to be looked at again if the bench shows a loss that changes much with heat, wear or load, if the body does not stay up without better torque, or if a use needs a lighter touch than this. The sensors are [GEMs-v1](../versions/v1/README.md#what-is-raised)'s.

The same hardware serves a third purpose in [06.3](06-audit-surface.md#63-three-tiers-of-attestation).

## 5.6 The on-body / off-body compute split

What is split here is **processing, not decision**. Deciding is the Main Controller's, off the body ([01](01-architecture.md)); the dial sets how much of the processing — compression, feature extraction, fusion — runs on the unit. It has two hard ends and a soft middle.

**What must be on the body:**

| Constraint | Figure |
|---|---|
| Compression | **8 : 1**, never under 4.2 : 1 (5.4) |
| Balance loop | **≥ 500 Hz** |
| Fast reaction loop | **≤ 10 ms** |
| Context record for every output event (RSIL INV-8) | per event ([08.2](08-platform-contract.md#82-traced-appraisal-not-mute-reflex)) |

No bound is stated for the delay of a Wi-Fi link, and less for a mobile network's, so neither can be relied on for ≤10 ms. **Balance and reflex are therefore on-body because there is no alternative.**

**What must not be on the body:**

| Constraint | Content |
|---|---|
| Losing a unit loses its state | Its own state and its unsynchronised record, never memory ([01](01-architecture.md)) |
| Power | Edge compute draws on the same `p` that enters the convergence condition `Σf < 1` ([02.1](02-structure-and-motion.md#21-the-mass-loop)) |
| Heat | A body in human contact dissipates worse than a rack, and its contact surfaces are held to limits ([04.8](04-shell.md#48-ventilation-and-surface-temperature)) |
| Memory and world model | Off-body by architectural definition, not by capacity |

The middle — feature extraction, compression, detection, reconstruction of the space around the body — is `⟦CTRL⟧`, adjustable per mission. Predicting other agents is not in the middle: it is an expectation, and expectations are the Main Controller's (RSIL §6). The unit estimates only its own state.

**Spatial data is the unit’s to acquire; the map is not.** The unit senses the space around it and reconstructs it over a bounded window — depth and points from the depth camera, occupancy around the body and within reach of its hands — and returns it to the Main Controller. A map kept beyond the window is part of the world model, built on the Main Controller (RSIL §8.6). The same reconstruction serves the unit’s own execution: the ground a foot lands on, the space a hand reaches through ([binding §2.4](../software/RSIL-in-GEMs.md#24-execution--rsil-75)).

**Operating point: `⟦CTRL⟧`.**
