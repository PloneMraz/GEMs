# 06 — Audit surface

This chapter does not come from reducing an earlier ambition. It comes from the platform contract of [08](08-platform-contract.md): two requirements the body must satisfy, and two that an external processing specification explicitly declares **outside its own scope and belonging to the platform**.

## 6.1 Four demands, one surface

| Source | Demand | Why it binds |
|---|---|---|
| **Readable trace** | Everything the body does must leave a trace a third party can read — the commands it carried out, the reflexes it ran, the reactions of its faculties | Without it, success measured from outside cannot be measured at all |
| **Low-power trace** (RSIL C5) | The loop's own report that it is running weakly must be emittable, at quiescent power included | A closure condition, not a convenience |
| **Body integrity** | Sensor and actuator integrity must be verifiable | A recovery snapshot covers the system, not the body. A body compromised at sensor or actuator level re-infects a freshly clean system on the first cycle |
| **Contact amplitude** | Physical amplitude at human contact must be recorded | The cheapest way to provoke a strong response from a person can be to touch them |

The four have different origins and demand the same thing: **a plane that is checkable from outside, attached to the body, not self-reported by the part being checked.**

## 6.2 Root of trust, and its limit

A hardware root of trust: a secure element holding a non-exportable private key, measured boot hashing and signing the firmware of every sensor and actuator node, and a monotonic clock that cannot be wound back. Available technology: TPM 2.0, TrustZone-class trusted execution. **TM.**

**In GEMs-v0** (Plone, 2026-12-24, plan D-7) the secure element is the TPM 2.0 already on the real-time computer's board, an Infineon SLB9670. It holds the body's identity key and signs the log's batches; that computer is also the one that keeps the record. The beacon, which runs while the computers are off, signs with a key of its own, held in its chip; at commissioning the body's key signs the beacon's public half, so that a reader can trace one to the other.

**What the root of trust does not reach in GEMs-v0.** The joint modules, the hands, the battery management, the force sensors and the cameras are bought and run their makers' firmware, which GEMs neither writes nor signs; no way to measure it at boot was found. Tier 1 below therefore covers the real-time computer and the beacon; the edge module and the OBC join it by secure boots of their own, which have not been checked. The sensors and actuators themselves rest on tiers 2 and 3. [C-11](../protocol/conformance.md#73-c-11--integrity-attestation) asks for tiers 2 and 3 on every sensor and actuator, and for tier 1 on every node whose firmware GEMs builds or whose boot can be measured; the others are declared by name, with the version of their firmware (Plone, 2026-12-26). What is lost by it: firmware changed in a bought module is seen only if it changes how the module behaves, or the version it reports.

> **The limit is stated here rather than buried at the end:** a signature proves **firmware**, not **physics**. A sensor swapped for a different sensor running valid firmware passes the signature check. The root of trust is necessary and **not sufficient** — 6.3 exists because of exactly this gap.

## 6.3 Three tiers of attestation

| Tier | Mechanism | Catches | Maturity |
|---|---|---|---|
| **1. Signature** | Measured boot, per-node firmware signing — in GEMs-v0 on its own computers and beacon only ([6.2](#62-root-of-trust-and-its-limit)) | Modified firmware, foreign nodes | **TM** |
| **2. Physical fingerprint** | Every real sensor carries its own noise and offset signature — photosite noise floor, IMU zero bias, joint friction curve. Baselined at commissioning and held off the unit; deviation beyond tolerance raises a flag | Hardware swapped for hardware running valid firmware | **LAB/TM** — the same family as physically unclonable functions and sensor noise identification |
| **3. Active challenge and redundant cross-check** | Emit a known stimulus and check the response: an actuator turns a known angle and the encoder must report that angle; IMU, joint encoders and vision must agree within tolerance | A channel that is lying, even one that passes tiers 1 and 2 | **TM** |

**Where the tier 2 baseline is held (Plone, 2026-11-21).** The baseline is taken at commissioning by the commissioning tools (plan S-8) and held off the unit — in the Main Controller's log, and by the assessor; never on the unit. The unit measures its current signatures and returns them as records; the comparison is made off the unit. Should the unit check drift itself, the baseline may be loaded into its cache, signed by the Main Controller and never written by the unit (RSIL §8.1). A unit that wrote and kept its own baseline would hold a store of its own, which the contract forbids ([08.1](08-platform-contract.md#81-conformance-map), no record on the body), and a unit that judged its own drift is the party attestation exists not to trust. The baseline is the assessor's reference, not the body-datum: the body-datum is the Main Controller's, revised as the body changes ([07.4](07-firmware-and-software.md#74-what-software-must-guarantee) guarantee 6); a drift from the baseline is a flag.

> **Tier 3 is not new hardware.** [05.5](05-sensing.md#55-proprioception-is-mandatory) already requires proprioception dense enough to separate "I moved" from "something moved me." That machinery **is** the machinery that detects a lying channel: both are redundant comparison between command issued and quantity measured.
>
> **One set of hardware, two uses.** The proprioception requirement is justified on experience grounds alone; it carries body-integrity verification at no additional mass.

**Scope of the claim:** the three tiers support a conclusion of the form *"the sensor–actuator chain is consistent with itself as commissioned."* That is the examination the contract asks for. It is not, and must not be presented as, a guarantee against an adversary with physical access — see 6.6.

## 6.4 Audit log

Two tiers, matching the on-board / off-board split of [01](01-architecture.md). The anchored tier carries what RSIL calls the anchored context of each emission (spec 08.2):

| Tier | Content | Location | Rate |
|---|---|---|---|
| **Full** | Per joint: command, position, current, torque | The record buffer on the body, for forensics: every record kept until the Main Controller has appended it and said so, never overwritten while it waits ([01](01-architecture.md); RSIL §8.3) | Control-loop rate (≥500 Hz) |
| **Anchored** | Per emission: the anchored context, enough for a third party to re-appraise it | Synchronised off-body | Per event |

Budget:

- **Full tier:** 43 joints ([declared configuration](../hardware/kinematics.md)) × 4 channels × 4 bytes × 500 Hz ≈ **344 kB/s ≈ 2.8 Mbps ≈ 1.24 GB/hour**. Against a link of 1 Gbps: **0.28%**. On a 2 TB on-body SSD: ~1600 hours.
- **Anchored tier:** orders of magnitude smaller. A compact context record costs microseconds and does not threaten a 10 ms budget.

> **A signing constraint that is easy to specify wrongly.** A secure element signs on the order of tens to hundreds of signatures per second — it cannot sign 500 Hz × 40 channels. Therefore: **hash-chain at full rate** (hardware hashing runs at MB/s, with room to spare) and **sign a Merkle root per batch**. The batch period is `⟦IMPL⟧`; it trades trace granularity against signing load.

## 6.5 Low-power beacon

The beacon is the channel by which this body meets RSIL C5 (spec 08.1). It must run in every power state of [03.4](03-energy.md#34-power-states), standby included. Mechanism: a low-duty-cycle radio periodically emitting a signed summary.

**What "low power" means in C5.** DIL defines C5 (DIL §8.1), and RSIL has the body carry it (RSIL §5): *"Self-reports low power. The system emits a trace of “the loop is running weakly” — an observable behavioral/structural signal"*; and DIL limits it: C5 is *"NOT a criterion for detecting a dead loop"*. Low power there is the strength of the loop, not the charge of the battery. The body does not produce that report — the loop does, and the loop is not specified here ([README](../README.md#scope-boundary)). The body's obligation is to **carry** it, unaltered, including while it sleeps.

| Field | Written by | Content | Serves |
|---|---|---|---|
| `loop_state` | **The loop**, through the intent interface ([firmware architecture §4](../firmware/ARCHITECTURE.md#4-the-interface-to-the-edge-software)) | The loop's latest self-report, opaque to the body, carried byte for byte; `NONE` if the loop has never written one | **RSIL C5** |
| `loop_state_age` | The body | Time since `loop_state` was written, on the body's clock | C5 — a stale report must read as stale |
| `body_state` | The body | Power state ([03.4](03-energy.md#34-power-states)) and fault flags | Delegated watch in standby |
| `log_root` | The body | Merkle root of the latest sealed audit-log batch ([06.4](#64-audit-log)) | Ties the beacon to the record |
| `alive` | The body | The body is transmitting | Delegated watch — **not** C5 |

**What the beacon is not.** Its `alive` field says the *body* is transmitting. It does not say the loop is alive, and it cannot: a loop that has stopped outright sends no report, and silence is indistinguishable from a loop that never ran. RSIL places dead-loop detection in *"a stored behaviour-record outside the loop, read by a third party"*; here that is the audit log of 6.4, synchronised off-board, where a gap in the record is itself the evidence.

**The radio of GEMs-v0** (Plone, 2026-12-24, plan D-7) is a Raytac AN54LQ-15, a certified Bluetooth module on Nordic's nRF54L15. Nordic gives **4.8 mA at 0 dBm** while transmitting, and from **0.8 µA** with its clock running and the rest off, at 3 V. The estimate below was made on a common BLE SoC and stands for it: **4.6 mA at 0 dBm** while transmitting for a few milliseconds, **~1.5 µA** between. At a 1-second advertising interval the average lands in the **tens of µA** — **under one milliwatt**. *Sourced.*

> **This is effectively free in power terms.** Against hundreds to thousands of watts in motion, sub-milliwatt is rounding noise. **The low-power beacon is not an energy problem; it is a specification omission**, and this chapter closes it without touching the mass budget.
>
> Note the direction: this is a **transmit** path, distinct from the receive-side spatial sensing that stays awake in standby. Shared radio hardware is acceptable; conflated roles are not. In GEMs-v0 the beacon's radio also listens for the order to wake ([03.4](03-energy.md#34-power-states)): a second role, with its own message and its own check, that changes nothing in the summary it sends.

## 6.6 Contact amplitude

The division that applies here is the one from [00](00-scope-and-criteria.md): **declaring a measurable envelope is declaring capability, not cutting specification for ethical reasons.**

| Measured | Where | Why |
|---|---|---|
| Contact force and torque | At the hands, by taxels; elsewhere, estimated from the torque on the joints, itself read from the motors' current, since GEMs-v0 has neither skin nor joint torque sensors ([04.6](04-shell.md#46-touch), [05.5](05-sensing.md#55-proprioception-is-mandatory)). At the wrist end of the forearm the elbow's reading alone is off by about 7 N, 15 at worst; each record says that it is an estimate | The mechanical amplitude actually transmitted to a person |
| Surface temperature | Contact regions | The modules beneath run hot — up to 100 °C in the thermal test of [electrical §6e](../hardware/electrical/README.md) — and the shell does not regulate its own temperature; what a person touches is measured, not assumed, against the limits of [04.8](04-shell.md#48-ventilation-and-surface-temperature): 48 °C where touched for more than a minute, 36 °C as the comfort target at the palms and the front of the trunk |
| Contact duration and frequency | Whole body | A brief intervention is not a sustained one |

Every contact event enters the anchored tier of 6.4 with its measured amplitude.

> **What this does and does not achieve.** It makes the **contact** visible: how hard, how hot, for how long, how often — readable by a third party, independent of whether the party performing it noticed.
>
> **It does not make consent visible.** Whether a person is being steered toward a state they did not choose is not readable from physiological indices, and it is not readable from an amplitude log either. The hardware supplies the **trace**; the **standard against which the trace is judged** belongs to a third party. A deployment that supplies the body and not the standard has supplied half of what is required.

## 6.7 Hard constraints

| # | Constraint | Content |
|---|---|---|
| 1 | **Attestation does not prove physics** | The three tiers support *consistent with itself as commissioned*. An adversary with sufficient physical access and capability defeats it. This is a known limit of every attestation system, not a defect peculiar to this one |
| 2 | **An unsynchronised trace dies with the body** | The full tier lives on the body. Losing the body loses whatever has not synchronised — exactly the trade declared in [01](01-architecture.md). Synchronisation frequency is `⟦CTRL⟧` |
| 3 | **A trace is not a verdict** | This chapter supplies what is readable, not what is right |
| 4 | **Cheap in power, not in discipline** | Under a milliwatt (6.5); 0.28% of the link (6.4). The expensive part is the **design constraint**: every sensor and actuator node must sit under the root of trust from the start. Retrofitting it to a finished body is close to impossible. GEMs-v0, built of bought modules, does not meet it at tier 1 (6.2) |

**Operating point: `⟦CTRL⟧`.** Signing period, synchronisation frequency, flag tolerances — the controller chooses.
