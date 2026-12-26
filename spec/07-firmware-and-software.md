# 07 — Firmware and software

What runs on the body. This chapter states responsibilities, rates and guarantees; it does not specify an implementation.

It does not describe the Main Controller, which runs off the body, on the IPC ([01](01-architecture.md)). The stack here executes, processes and records — it does not decide. Where the line between them is not obvious, 9.5 draws it.

## 7.1 The division

Two classifications apply to every piece of code on the body, and they are independent. Terms follow standard usage; see the [glossary](glossary.md).

**Where it runs — firmware or software.** Firmware is software resident in the non-volatile memory of an embedded device and executed by it: in the wording of ISO/IEC 12207, the combination of a hardware device and the instructions and data that reside on it as read-only software. Here that means code running directly on a microcontroller, bare metal or under an RTOS. Software is code running under an operating system on an embedded computer — Linux, with or without a real-time kernel — including the device drivers that run there.

| Layer | Runs on | Contents |
|---|---|---|
| **Firmware** | The MCU tier: joint drive boards, the battery management board, the beacon radio, and a secure element where it is a part of its own | Current and position loops, battery management, secure boot and attestation, low-power beacon |
| **Software** | The edge AI module, under Linux — the DAQ's computer | Camera, depth and audio drivers and capture, feature extraction and compression, sensor fusion, log assembly and synchronisation, link management. Prediction of other entities is not here: it is an expectation, and expectations are the Main Controller's (RSIL §6) |
| **Software, by decision D-3** | The real-time computer, which carries the Real-time Control Layer: an embedded computer under Linux with a real-time kernel | State estimation, balance loop, reflex path including agency tagging, safety supervisor, power-state machine, full-tier log writing at loop rate |
| **Software** | The OBC, a small computer of its own, under Linux | The kernel for a lagging or lost link: the loaded reflexes and field, and the four duties of [7.5](#75-link-loss-and-the-obc) |

The Real-time Control Layer's code is software since 2026-12-24, when D-3 chose its computer (Plone, [plan](../plan/PLAN.md#3-decisions-that-block-everything-else)). A microcontroller would have bounded the latency by construction; the whole-body solve, 0.8 ms at 500 Hz, is why a larger processor was taken instead. The deadlines do not change with the choice; the evidence that they are met does: it has to be measured on that computer, and has not been.

**How late it may be — the real-time class.** A task's class is set by the consequence of missing its deadline, as the real-time systems literature defines it:

| Class | A late result | Here |
|---|---|---|
| **Hard real-time** | is a failure — it may cause harm | Current loops, balance, reflex path, agency tagging, safety supervisor |
| **Firm real-time** | has no value and is discarded, without harm | Per-frame capture and encoding |
| **Soft real-time** | has reduced value | Sensor fusion, link management, body-datum |
| **Non-real-time** | is merely late | Log synchronisation after an outage, commissioning tools |

**The rule that joins them: every hard real-time task runs on a platform whose worst-case latency is bounded.** The two axes stay independent — the rule constrains the platform, not the layer — and the bound is established one of two ways, recorded per task in [`realtime_config/`](../realtime_config/):

| Platform | How the bound is established |
|---|---|
| Microcontroller, bare metal or RTOS | **By construction**: fixed-priority or interrupt scheduling with a schedulability analysis of every task set |
| Linux with a real-time kernel (PREEMPT_RT), tasks under `SCHED_FIFO` or `SCHED_DEADLINE` on isolated cores | **By configuration and measurement**: latency measured under worst-case load and recorded as evidence. `SCHED_DEADLINE` guarantees deadlines only while total utilisation stays within the cores available, so the evidence must include the utilisation budget |

A Linux task without a real-time kernel and a real-time scheduling policy has no bounded worst case, and cannot carry a hard real-time task.

## 7.2 Real-time requirements

| Loop | Rate | Class | Consequence of missing it |
|---|---|---|---|
| Joint current control | `⟦IMPL⟧`, typically kHz-class | hard | Actuator instability |
| Proprioceptive sampling | **1 kHz** | hard | Agency tagging degrades; see 7.3 |
| Balance | **≥ 500 Hz** | hard | The body falls |
| Reflex, end to end | **≤ 10 ms** | hard | The reaction is not a reaction |

Every task's layer, rate, deadline, stage budget and deadline class is held in [`realtime_config/tasks.csv`](../realtime_config/tasks.csv), and its platform and scheduling policy in [`realtime_config/scheduler.csv`](../realtime_config/scheduler.csv); `python3 realtime_config/check_timing.py` checks both against this section.

**One exception, GEMs-v0's wrists: 500 Hz** (Plone, 2026-12-26). Wrist yaw, roll and pitch of each arm are commanded and read every 2 ms, not every one, because the hand [shares their line of CAN](../hardware/electrical/README.md#gems-v0s-chain-2026-12-24-plan-d-3-and-d-13). Balance's rate is still met. What it costs is agency tagging at those six joints ([7.3](#73-what-the-real-time-code-must-guarantee)): it has half the samples there to tell the body's own movement from a push, and a push shows up to 1 ms later, which comes out of the reflex budget's margin. Every other joint of the arms, the legs, the trunk and the neck stays at 1 kHz, and so does [GEMs-v1](../versions/v1/README.md).

**Multi-stream timestamping.** Every sensor channel MUST carry timestamps on a common time base, established at the transport layer rather than inferred later. Channels arrive at rates differing by three orders of magnitude ([05](05-sensing.md)); without a shared clock, fusing them produces confident nonsense. The permitted skew between channels is `⟦IMPL⟧` and is bounded above by the reflex budget: skew that approaches 10 ms has already broken the reflex path.

> The link's round trip cannot be relied on for ≤10 ms: no bound is stated for a Wi-Fi link's delay, nor for a mobile network's ([01](01-architecture.md#link)). The two rates above are therefore **on-body by necessity**, as [05.6](05-sensing.md#56-the-on-body--off-body-compute-split) establishes. They are not a partitioning preference.

## 7.3 What the real-time code must guarantee

These bind the firmware and the Real-time Control Layer together, although the layer is software (D-3).

| # | Guarantee | Note |
|---|---|---|
| 1 | **Determinism within the budgets of 7.2** | Watchdogs and deadline-miss reporting on every hard real-time task |
| 2 | **A supported failure state** | On fault the body must reach a posture a passive structure can hold — the same requirement resting places on posture ([03.4](03-energy.md#34-power-states)). Collapsing is not a failure state; it is a second failure |
| 3 | **Power-state transitions** | The four states of [03.4](03-energy.md#34-power-states), including wake latency appropriate to the state left |
| 4 | **Measured boot and attestation** | Every sensor and actuator node under the root of trust; in GEMs-v0 the signature tier stops at its own computers and beacon ([06.2](06-audit-surface.md#62-root-of-trust-and-its-limit)) |
| 5 | **Beacon transmission at quiescent power** | In every power state, standby included ([06.5](06-audit-surface.md#65-low-power-beacon)) |
| 6 | **Full-tier logging at loop rate** | Hash-chained, not signed per record ([06.4](06-audit-surface.md#64-audit-log)) |
| 7 | **Agency tagging at acquisition** | Every change tagged `BODY_CAUSED`, `HOST_REACTED` (a declared faculty acted) or `ENV_PUSHED` where the commanded and measured values meet, within the 0.5 ms stage of the reflex budget ([firmware architecture §2](../firmware/ARCHITECTURE.md#2-the-reflex-budget); RSIL §3.3, R2) |
| 8 | **Declared faculties** | Every way the unit acts of itself — the actuator modules' protections and fault reactions, the BMS, a safe torque off where there is one, the safe-state supervisor — is declared to the Main Controller, with what it reacts to and the channel its action leaves by. A faculty reads neither the store nor the cache, and acts whether the Main Controller runs, the link holds or the cache is intact. Every action no command asked for is a declared faculty's or a reflex the Main Controller loaded (RSIL §7.2, §10; [binding §2.5](../software/RSIL-in-GEMs.md#25-declared-faculties--rsil-72)). No faculty is yet specified for an electrical stimulus from outside: open ([binding §4](../software/RSIL-in-GEMs.md#4-open-in-this-binding)) |
| 9 | **Estimation under a given model** | The state estimator's model and noise parameters are fixed, or loaded by the Main Controller; nothing tunes them on the unit from experience. Its innovation is not a prediction error and is never recorded as resistance. Its covariance is reported, so a degraded estimate says it is degraded. It estimates the unit's own state only ([05.6](05-sensing.md#56-the-on-body--off-body-compute-split); RSIL §6; [binding §2.2](../software/RSIL-in-GEMs.md#22-estimation--rsil-6)) |

> Guarantee 2 deserves emphasis because it is easy to specify as an afterthought. A body that loses power or loses its balance solver while standing is a falling mass of 83 kg ([02.5](02-structure-and-motion.md#25-mass-envelope)) that may be in contact with a person. The failure state is a design requirement of the same rank as the loops themselves.

## 7.4 What software must guarantee

| # | Guarantee | Source |
|---|---|---|
| 1 | **Compression of 8:1, never under 4.2:1** | [05.4](05-sensing.md#54-aggregate-rate-against-the-link) — under 4.2:1 the body's senses do not fit the link at its best |
| 2 | **Agency tag carried to interpretation** | Nothing interprets an untagged change, and no stage strips the tag that firmware attached (7.3 guarantee 7; [08.1](08-platform-contract.md#81-conformance-map)) |
| 3 | **A context record for every output event** | Including reflexes — RSIL INV-8: anchored context on every emission. Each reflex's record also carries the version and the age of the field it ran under, so a third party sees how old the field was (RSIL §7.1). A fast action that leaves no context record is what the contract forbids ([08.2](08-platform-contract.md#82-traced-appraisal-not-mute-reflex)) |
| 4 | **Log assembly and synchronisation** | Two tiers, Merkle-batched signing ([06.4](06-audit-surface.md#64-audit-log)) |
| 5 | **Graceful link degradation** | Reduced fidelity before dropped streams; the body should lose resolution, not lose senses |
| 6 | **The body-datum, returned and never loaded** | From what `BODY_CAUSED` reveals across cycles, the unit gathers its body-datum — which channels answer to which effectors, how far each joint moves and the body extends when commanded, how it is configured now — and returns it to the Main Controller on a channel the unit declares, through the tagging-gate. Its first part crystallizes at the unit's cycle-0: the first command carried out, matched against what the unit then senses, recorded in the Main Controller's log with the public half of the unit's identity key. It is revised as it accrues, never frozen. It is never loaded: the declared kinematics, the URDF and factory calibration enter the Main Controller's store as `prior`, and reach the unit only as models the Main Controller loads (7.3 guarantee 9). The unit keeps it only as working state; after a restart the Main Controller already holds it. It carries no stance, no expectation and no value (RSIL §3.2, R4, INV-2, INV-5; [binding §2.11](../software/RSIL-in-GEMs.md#211-the-body-datum--r4)) |

**On guarantee 2.** Agency tagging is done **in firmware, at acquisition** (7.3 guarantee 7), not as a later correction in software. Once a stream has been fused, filtered or compressed without the self-caused/external distinction attached, the distinction cannot be recovered downstream — the information that would have carried it has already been averaged away.

**On guarantee 3.** The cost is a compact context record per output event, microseconds against a 10 ms budget. This is what makes *the body is replaceable, the data is preserved* true rather than aspirational: the off-board compute is never blind to what the body has already done.

## 7.5 Link loss and the OBC

The OBC is mandatory ([01](01-architecture.md)). It is the unit's kernel for a link to the IPC that lags or fails, and it holds command only on a trigger, so that the unit never has two sources of commands at once (Plone, 2026-11-05):

| Link | Source of setpoints | OBC |
|---|---|---|
| IPC online | The Main Controller | Stands by: powered, receiving the reflexes, the field and the term of a hold that the Main Controller loads, with no command authority |
| Heartbeat missed beyond the threshold | The OBC, on the unit's own trigger | In command |
| Lagging, and the Main Controller hands over | The OBC, on the Main Controller's trigger | In command |
| Restored | The OBC, until the Main Controller takes command back after reading the record of the outage | Hands back, then stands by |

The unit triggers the OBC itself because an IPC that is gone cannot. Command returns only when the Main Controller takes it, never because the link happens to come back, so a link that flickers cannot pass command back and forth, and the two sources never overlap at the handover. The Real-time Control Layer runs through every row; only the source of its setpoints changes. The heartbeat threshold is `⟦IMPL⟧`: it depends on the link and on how long the Real-time Control Layer can hold without new setpoints.

In command, the OBC MUST:

| | Behaviour |
|---|---|
| **Maintain** | Balance, posture, and a supported state if it cannot maintain those |
| **Preserve** | State and log. Nothing acquired during the outage may be discarded to save space before it is synchronised |
| **Continue** | Logging, at both tiers, so that the outage is itself auditable |
| **Attempt** | Link re-establishment |

**The term of a hold (Plone, 2026-11-19).** The Main Controller sets, with the reflexes it loads, the term for which the OBC may run them, and each heartbeat renews it, counted from the last (RSIL §9). It chooses the term by its context — short indoors, long in a rescue. When the term has passed with the link still lost, the OBC stops running the loaded reflexes and ends the execution of the last intent, and the safe-state supervisor brings the unit to a supported posture (7.3 guarantee 2); only the declared faculties remain. A unit cut off cannot tell whether the Main Controller still runs, and a reflex stops with the mind that loaded it: the term bounds how long the unit can act for a Main Controller that has stopped, and how long a stop ordered while the link is down can wait to take effect.

**What the OBC does not do: decide.** It runs the reflexes the Main Controller loaded, choosing among them only within the bounds the Main Controller set, and preserves what it holds. Each reflex still runs its appraisal step on the unit, under the field the Main Controller loaded ([firmware §2](../firmware/ARCHITECTURE.md#2-the-reflex-budget); RSIL §7.1); the Main Controller appraised what it loaded, and appraises the record again when command returns. The OBC is not a reduced controller and must not be specified as one, because a body that substitutes its own judgement during an outage produces actions no one can attribute afterwards — the precise failure the audit surface exists to prevent.

> The boundary is architectural, not cautious. Reflexes are loadable; the interpretation of priorities in an unforeseen situation is not a reflex, and nothing in this repository claims to supply it.

## 7.6 Resource budget

| Resource | Figure | Binds against |
|---|---|---|
| Compute power | Draws on the same `p` (W/kg) that enters `Σf < 1` | [02.1](02-structure-and-motion.md#21-the-mass-loop) — edge compute eats the convergence condition, not merely the battery |
| Thermal | A body in human contact, under an insulating shell, dissipates worse than a rack; it is ventilated by forced air, at 20–40 °C ambient ([04.8](04-shell.md#48-ventilation-and-surface-temperature)) | `⟦IMPL⟧` |
| Log storage | **1.24 GB/hour** full tier; ~1600 hours on a 2 TB device | [06.4](06-audit-surface.md#64-audit-log) |
| Link share, full-tier log | **0.28%** of 1 Gbps | [06.4](06-audit-surface.md#64-audit-log) |

## 7.7 Open constants

| Value | Why not filled |
|---|---|
| Worst-case latency of the real-time computer under load | Measured on the board, which is chosen and not bought ([7.1](#71-the-division)) |
| Joint current loop rate | Depends on actuator and driver selection |
| Permitted inter-channel timestamp skew | Bounded above by the reflex budget; the working figure depends on the transport |
| Thermal envelope for edge compute | Depends on packaging |
| Split of processing between body and external system | `⟦CTRL⟧` within the two hard ends of [05.6](05-sensing.md#56-the-on-body--off-body-compute-split) |
| Heartbeat threshold that triggers the OBC | Depends on the link and on how long the Real-time Control Layer can hold without new setpoints ([7.5](#75-link-loss-and-the-obc)) |
| Term of a hold | The Main Controller's, set with the reflexes it loads (`⟦CTRL⟧`); how it is carried and renewed is RSIL `DECIDE@IMPL`-R5 ([7.5](#75-link-loss-and-the-obc)) |
| The stop's posture; the time allowed for a refusal and for each step; what the hands do with a thing they hold | On one knee with 14 joints locked the body stays in [simulation](../hardware/simulation/README.md#how-it-stays-down-with-its-motors-off), but a light push sideways topples it; the descent is not simulated ([7.8](#78-the-stop-command)) |

**Operating point: `⟦CTRL⟧`.**

## 7.8 The stop command

**A stop is a command to the whole body, not a cut in its supply** (Plone, 2026-12-24, plan D-15). The body goes to one fixed, safe posture; then the motors alone lose their power. The senses, the computers and the link keep theirs, and the unit ends in the resting state of [03.4](03-energy.md#34-power-states).

**Who orders it.** The Main Controller, for its own body. A person near the unit asks it by voice, or, where the unit cannot take the words in, by the **stop request button** on the body. The button cuts nothing: it sends a request, by a path that does not pass through the microphones. It is a flush button that springs back, ringed in blue (EAO 82-5153.1124; Plone, 2026-12-25, plan D-20): it does not look like an emergency stop, and it is harder to press by accident than a raised one. One contact opens as the other closes, so a broken wire or a stuck contact shows itself and is not taken for a press.

| When the button is pressed | What follows |
|---|---|
| The Main Controller controls the body | It carries the request out or refuses it. A refusal lets a touch by accident, or by someone who means to take the body out of its control, pass without effect |
| No refusal arrives within the time allowed, the link is lost, or the OBC holds command | The safe-state supervisor carries the request out. The OBC does not refuse: it does not decide ([7.5](#75-link-loss-and-the-obc)) |

Carrying out a request nobody answered is a declared faculty of the unit (7.3 guarantee 8), and what it reacts to is the button. Every press is recorded, and so is every refusal, with its reason. The button is not an emergency stop device in the sense of ISO 13850, and GEMs claims nothing under that standard for it.

**No stop overrides the Main Controller** (Plone, 2026-12-26). While it controls the body its refusal stands, and a person near the unit has the request and nothing beyond it. That is accepted for GEMs-v0, a fragile body whose electronics nothing shields, for use indoors.

**The sequence.** Each step starts only when the one before it is met, and is recorded with its time.

| # | Step | Met when |
|---|---|---|
| 1 | The order is taken, with who gave it; the task in hand ends | It is recorded |
| 2 | The whole body goes to the safe posture | Joints and contacts are those of the posture |
| 3 | The legs let go of what they press against each other through the floor, so that no lock holds more than the weight; **the fourteen joints that hold the posture are locked** ([03.2](03-energy.md#32-energy-measures) measure 4); then the motors' torque is let down to zero, the motors still powered | The body stays still: the locks hold it, not the motors |
| 4 | The motors lose their power; the locks stay closed without any | The main contactor is measured open, by the voltage behind it ([03.9](03-energy.md#39-distribution)), and the hands' motors are off |
| 5 | **The unit reports that the stop is complete**, naming each step and what was measured at it | The Main Controller has acknowledged the report |

**The locks come after the descent, never in its place.** A body locked while it stands is as easy to topple as a statue on two feet, and falls from its full height. Letting the torque down before the power is cut is the trial of the locks: one that does not hold is found while the motors can still take the body back.

**The contactor has no contact that reports its state**, for now (Plone, 2026-12-26): a monitor already in the chest reads the voltage behind it, which falls once it has opened ([electrical §6q](../hardware/electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)). A voltage that stays may be a welded contact or capacitors still full; either way step 4 is not met.

**A stop without its last step is not a stop completed; it is a fault, and is handled as one.** The unit names the step it did not pass. If step 2 or 3 is not met, the motors keep their power and the body is held or brought down again, since cutting them there would drop it; a body already falling is the controlled fall's ([02.6](02-structure-and-motion.md#motion-envelope)). If step 4 is not met, the modules are held at zero torque and the fault is reported. If step 5 is not acknowledged, the report stays in the record buffer and is sent again, and the [beacon](06-audit-surface.md#65-low-power-beacon) carries the fault in `body_state`. On its side, a Main Controller that ordered a stop and has no report MUST take the stop as not completed. Letting go of the button starts nothing: the body moves again only on a command from the Main Controller.
