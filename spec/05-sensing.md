# 05 — Sensing

GEMs-v0 senses what moving, interacting and doing basic work need: it sees, hears, feels its own body and feels with its hands and soles. Later versions add senses; what each adds is declared there ([GEMs-v1](../versions/v1/spec/05-sensing.md)).

## 5.1 What it is for

| Experience | Channels |
|---|---|
| **Moving** | Joint angles and speeds, the inertial unit, joint torque, the force under each sole |
| **Interacting** — with people and things | Sight, hearing, speech, touch at the hands, pushes felt through the joints |
| **Basic work** — grasping, carrying, reading, writing | Sight fine enough for print, touch at the fingertips, wrist torque |

## 5.3 Channels

| Channel | Anchor configuration | Raw rate | Note |
|---|---|---|---|
| Stereo vision | 2 × 4K, 30 fps, 12 bit | **5.97 Gbps** | No camera chosen |
| Depth | 300k points/s | 0.04 Gbps | LiDAR or depth camera; not chosen |
| Microphone array | 16 ch, 48 kHz, 24 bit | 0.02 Gbps | |
| Voice | loudspeaker | — | Synthesis is the Main Controller's |
| Proprioception | 41 joints × 4 channels + inertial unit, 1 kHz | 0.006 Gbps | **Must not be cut**: 5.5 |
| Touch at the hands | bought three-axis taxel modules ([04.6](04-shell.md#46-touch)) | negligible | |
| Force under each sole | — | negligible | No sensor looked up: open |
| Temperature of modules and contact surfaces | — | negligible | |

The chain that keeps the body upright uses the inertial unit, the encoders and the soles alone; it has been run in simulation on the errors of comparable parts ([`senses.py`](../hardware/simulation/senses.py)).

**Reading.** Through a lens 90° wide, a 4K camera gives about 4.8 pixels per millimetre at 0.4 m, so 10-point print, its small letters some 1.8 mm high, spans 8 to 9 pixels. Whether that is enough is not sourced; a narrower lens or a closer page gives more. The lens, the distance and the smallest print are open.

## 5.4 Aggregate rate against the link

All channels together are **6.0 Gbps raw, nearly all of it sight**, against a link of 8 Gbps at ideal short range ([01](01-architecture.md#link)). The raw stream would fit the link's best figure and no worse one, so the unit still compresses, **at least 2 : 1**, before it sends.

## 5.5 Proprioception is mandatory

Joint encoders, inertial unit and torque sensing, dense enough to distinguish **"I just moved"** from **"something moved me"**. This is the cheapest channel on the list and the one that cannot be omitted:

- **Experience.** A touch from another person must be cleanly separable from the body's own motion, or the experience being acquired is corrupted at source.
- **The platform contract.** Every change must be classified as self-caused or not *before* it is interpreted ([08](08-platform-contract.md)).

The same hardware serves a third purpose in [06.3](06-audit-surface.md#63-three-tiers-of-attestation).

## 5.6 The on-body / off-body compute split

What is split here is **processing, not decision**. Deciding is the Main Controller's, off the body ([01](01-architecture.md)); the dial sets how much of the processing — compression, feature extraction, fusion — runs on the unit. It has two hard ends and a soft middle.

**What must be on the body:**

| Constraint | Figure |
|---|---|
| Minimum compression | **2 : 1** (5.4) |
| Balance loop | **≥ 500 Hz** |
| Fast reaction loop | **≤ 10 ms** |
| Context record for every output event (RSIL INV-8) | per event ([08.2](08-platform-contract.md#82-traced-appraisal-not-mute-reflex)) |

Link round-trip is ~1 ms at ideal short range, but at kilometre range with beam tracking it cannot be relied on for ≤10 ms. **Balance and reflex are therefore on-body because there is no alternative.**

**What must not be on the body:**

| Constraint | Content |
|---|---|
| Losing a unit loses its state | Its own state and its unsynchronised record, never memory ([01](01-architecture.md)) |
| Power | Edge compute draws on the same `p` that enters the convergence condition `Σf < 1` ([02.1](02-structure-and-motion.md#21-the-mass-loop)) |
| Heat | A body in human contact dissipates worse than a rack, and its contact surfaces are held to limits ([04.8](04-shell.md#48-ventilation-and-surface-temperature)) |
| Memory and world model | Off-body by architectural definition, not by capacity |

The middle — feature extraction, compression, detection, reconstruction of the space around the body — is `⟦CTRL⟧`, adjustable per mission. Predicting other agents is not in the middle: it is an expectation, and expectations are the Main Controller's (RSIL §6). The unit estimates only its own state.

**Spatial data is the unit’s to acquire; the map is not.** The unit senses the space around it and reconstructs it over a bounded window — depth from the stereo pair, points from the depth sensor, occupancy around the body and within reach of its hands — and returns it to the Main Controller. A map kept beyond the window is part of the world model, built on the Main Controller (RSIL §8.6). The same reconstruction serves the unit’s own execution: the ground a foot lands on, the space a hand reaches through ([binding §2.4](../software/RSIL-in-GEMs.md#24-execution--rsil-75)).

**Operating point: `⟦CTRL⟧`.**
