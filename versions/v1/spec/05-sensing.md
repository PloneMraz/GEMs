# GEMs-v1: 05 — Sensing

> What GEMs-v1 raises: touch over the whole body, sight in stereo 4K, sixteen microphones, thermal sight, smell, taste, radio sensing, a moving face. Section numbers are those of [the root specification](../../../spec/05-sensing.md); a figure here is GEMs-v1's. "The baseline" and "the reference" mean GEMs-v1.

This is the primary axis: the body exists to acquire physical experience. Quantifying it forces a question that a single multiplier cannot answer.

## 5.1 "× human" is not one number — it is five axes

"As sensitive as human skin, times N" decomposes into five independent quantities, and they do not all move together:

| Axis | Human | Can it exceed human |
|---|---|---|
| **Point density** | ~241 mechanoreceptors/cm² at the fingertip *(sourced)* | **No** — see below |
| **Sensitivity threshold** | — | **Yes**, substantially |
| **Temporal bandwidth** | Pacinian corpuscles to ~500 Hz | **Yes** — piezoelectric sensors reach tens of kHz ⇒ **20–100×** |
| **Dynamic range** | finite, saturates early | **Yes** |
| **Simultaneous modalities** | pressure, vibration, temperature, pain | **Yes** — the self-healing skin on the upgrade path ([04.7](../../upgrades.md)) also senses pH |

**Density is blocked twice, independently:**

1. **Fabrication.** The densest published e-skin array reaches **~347 elements/cm²** *(sourced)* — roughly **level with human skin**, not above it. A 100× density means 24,100/cm², about **69× beyond anything yet built**.
2. **Bandwidth.** Even if it could be built: 24,100/cm² over 1.6 m² is **386 million points**. At 1 kHz and 12 bits that is **~4,600 Gbps of tactile data alone** — **580×** the 8 Gbps link of [this version](../README.md#what-is-raised). No compression ratio rescues that.

**Declared tactile capability:** density **level with human skin** in the fine regions (hands, face), thinning across the torso; **20–100× human in temporal bandwidth**; above human in sensitivity threshold, dynamic range, and number of simultaneously measured quantities.

**What the baseline meets of it** ([04.3](04-shell.md#43-outer-layer-tactile-skin-and-textile), [04.6](04-shell.md#46-touch-at-the-hands-and-face), 2026-11-22): contact force over the body, from a bought large-area skin at ~2.8 points/cm² and 60 Hz; three-axis force at the hands, from bought modules at ~2–4.5 points/cm². The declaration stays the requirement. The density and rate below are not met by anything on sale: the hands are **OPEN** against them, and the rest of the body and the face are `UPG`.

## 5.2 Tactile layout

Uniform whole-body density is wasteful — human skin is not uniform either.

| Region | Area | Density | Points |
|---|---|---|---|
| Fine — hands, face | ~500 cm² | ~300/cm² *(near the fabrication ceiling)* | ~150,000 |
| Ordinary — remainder | ~15,500 cm² | ~20/cm² | ~310,000 |
| **Total** | 1.6 m² | — | **~460,000** |

At 1 kHz and 12 bits: **5.5 Gbps** raw — two thirds of the link, from one channel. This is the requirement; the baseline's skin, ~43,000 points at 60 Hz, sends a small fraction of it. (1.8 m², ~500,000 points and 6.0 Gbps until the height came to 1.65 m on 2026-09-26.)

## 5.3 Channels

| Channel | Anchor configuration | Raw rate | Note |
|---|---|---|---|
| Stereo vision | 2 × 4K, 30 fps, 12 bit | **5.97 Gbps** | Optical zoom, multispectral, thermal IR retained |
| Thermal IR | 640×480, 30 fps, 16 bit | 0.15 Gbps | |
| LiDAR / depth | 300k points/s | 0.04 Gbps | |
| Microphone array | 16 ch, 48 kHz, 24 bit | 0.02 Gbps | High-sensitivity, directional |
| Proprioception | 43 joints × 4 channels + IMU, 1 kHz | 0.006 Gbps | With GEMs-v0's hands, until this version's are chosen. Joint count declared at [`hardware/kinematics.md`](../../../hardware/kinematics.md). Cheapest channel, and the one that **must not be cut** — see 5.5 |
| SDR / multi-band RF | 2 ch × 56 MHz I/Q, 16 bit | **3.58 Gbps** | |
| Spatial RF sensing | Wi-Fi / mmWave CSI | modest | Retained at full hardware capability; use is `⟦CTRL⟧` |
| Olfaction (e-nose) | — | negligible | **5–30 ppb** achieved per compound *(sourced)*; 5–10 s response |
| Taste (lab-on-chip) | — | negligible | Slow, batch-wise |
| Trajectory prediction | ~1.5 s horizon | — | Computer vision plus human trajectory prediction. **TM**. The prediction is an expectation of another entity and runs on the Main Controller; the unit supplies the detections (RSIL §6) |
| Voice and ultrasound | — | — | Synthesis plus ultrasonic emission. **TM** |
| Biological response | pupil, expression | — | Micro facial actuators and microfluidics. **TM/LAB** |
| Cardiac co-regulation | vibration, warmth, rhythm | — | **Optional module, not always-on.** Instrumented per [06.6](../../../spec/06-audit-surface.md#66-contact-amplitude) |

> **On olfaction.** Parts-per-billion thresholds **are** achieved. What has to be reduced is not sensitivity but **sensitivity × breadth of compounds × speed simultaneously**: a sensor reaching 5 ppb for one compound takes 5–10 seconds, and no array reaches ppb across hundreds of compounds in real time.

## 5.4 Aggregate rate against the link

| Configuration | Vision | Tactile | SDR | **Total** | Minimum compression |
|---|---|---|---|---|---|
| **A — conservative** (4K30, 460k points) | 5.97 | 5.52 | 3.58 | **15.1 Gbps** | **2 : 1** |
| **B — moderate** (8K60, 1M points, 4-ch SDR) | 47.8 | 12.0 | 7.17 | **67.2 Gbps** | **8 : 1** |
| **C — 100× density** | 47.8 | 5,206 | 7.17 | **5,261 Gbps** | 658 : 1 — *excluded* |

Available link: **8 Gbps**, the 60 GHz one [this version asks for](../README.md#what-is-raised).

> The on-board / off-board split of [01](../../../spec/01-architecture.md) is not a design preference. **It falls short by 2× in the most conservative configuration and by 8× in a sensible one.** On-body processing is arithmetic, not taste.

## 5.5 Proprioception is mandatory

Unchanged from [GEMs-v0](../../../spec/05-sensing.md#55-proprioception-is-mandatory).

## 5.6 The on-body / off-body compute split

Unchanged from [GEMs-v0](../../../spec/05-sensing.md#56-the-on-body--off-body-compute-split), but for what the compression answers to: about 8 : 1 in both, there against a link of about 1 Gbps, here against the 60 GHz link of [GEMs-v1](../README.md#what-is-raised) (5.4). Wi-Fi and mmWave sensing (5.3) add the presence and motion of people to the space the unit reconstructs; its geometry does not rest on them.

**Operating point: `⟦CTRL⟧`.**
