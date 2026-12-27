# Firmware work

Module by module, from [`../firmware/ARCHITECTURE.md`](../firmware/ARCHITECTURE.md) down to the task. Levels L0–L5 are defined in [`README.md`](PLAN.md#levels-of-detail).

**What can start now.** Algorithms, state machines, protocol logic and their tests do not depend on a processor. They are written against a thin hardware abstraction and run on the host in software-in-the-loop (V-5). Drivers, board support and timing measurements need the board that D-3 chose on 2026-12-24, which is not bought.

**Scope.** Firmware as [spec 07.1](../spec/07-firmware-and-software.md#71-the-division) defines it — code running directly on a microcontroller — together with the Real-time Control Layer's modules (F-4 to F-10), which are software under a real-time Linux kernel since D-3 (2026-12-24). They are planned here all the same, because their deadlines, not their layer, decide how they are built. Capture drivers on the edge module are software and are listed in [`software.md`](software.md#s-9--capture-on-the-application-processor).

**One rule carried from the architecture.** Every module that carries a deadline reports its misses. Each task below that implements a timed loop includes the deadline monitor for it; it is not a separate task that can be skipped.

---

## F-0 — Platform

| Task | To | Waits for |
|---|---|---|
| Hardware abstraction layer: the interface every module is written against, with a host implementation for simulation | L4 | — |
| Real-time computer's system: Linux with a real-time kernel, isolated cores, a network port kept for EtherCAT | L4 | — |
| Scheduling: task set, cores, `SCHED_FIFO` or `SCHED_DEADLINE`, the utilisation budget | L4 | — |
| Worst-case latency under load, measured on the board and named as evidence in [`scheduler.csv`](../realtime_config/scheduler.csv) | L5 | The board |
| Deadline monitor and miss reporting, shared by every timed module | L4 | — |
| Watchdogs: per task and per board | L4 | — |
| Build system, host and target, reproducible | L4 | — |
| Bootloader and signed update, with rollback | L4 | — |

## F-1 — Sensor drivers

| Task | To | Waits for |
|---|---|---|
| Timestamp at source for every channel | L4 | F-2 |
| IMU driver, per IMU fitted | L4 | E-6 |
| Joint encoder readout, absolute and incremental | L4 | E-3 |
| Joint torque: in GEMs-v0 from each module's current by its own calibration curve (D-17); in GEMs-v1 from a sensor | L4 | E-3 |
| Tactile: configure and read the bought skin and hand modules over their buses; scan scheduling and event thresholds for a readout of the spec 05.2 density are `UPG` | L4 | E-7 |
| Per-channel health: dropout, saturation, stuck value | L4 | — |

## F-2 — Time base

| Task | To | Waits for |
|---|---|---|
| EtherCAT distributed-clock configuration and drift compensation | L4 | E-5 |
| Bridging the EtherCAT clock to CAN FD nodes and to the Jetson | L4 | E-1 |
| Skew measurement and reporting against the permitted skew (`⟦IMPL⟧`) | L5 | V-6 |
| **Closes C-15** in simulated form once V-6 runs it | L5 | V-6 |

## F-3 — Actuator integration (the module's firmware)

The drive board is inside each bought actuator module, and the firmware on it is the manufacturer's ([`CLAUDE.md`](../CLAUDE.md) §2). What GEMs writes is integration: it configures that firmware and drives it over the bus.

| Task | To | Waits for |
|---|---|---|
| Current loop: the module's own; its rate and gains read from the module's manual and configured (`⟦IMPL⟧`) | L4 | D-2 |
| Velocity, position and impedance behaviour from the control modes the module's firmware offers; whether it offers impedance control for compliant contact is read from its manual, and if not, the gap is recorded | L4 | D-2 |
| Commutation and encoder calibration, by the module's own procedure | L4 | D-2 |
| Protections: the module's overcurrent, overtemperature, overvoltage on regeneration and stall limits, set to this body's values | L4 | E-3 |
| Joint lock actuation and state (spec 03.2 measure 4) | L4 | M-3 |
| Bus protocol: the module's CAN messages through the bought bridge, or EtherCAT directly if D-2's module speaks it | L4 | E-3 |
| Telemetry for the full-tier log: commanded and measured current, position, velocity, torque, temperature | L4 | — |

## F-4 — State estimator

| Task | To | Waits for |
|---|---|---|
| Floating-base state estimation from IMU, joint kinematics and contact, at 1 kHz | L4 | — |
| Contact detection per foot and per hand | L4 | — |
| Pushes on the arms, trunk and legs told from joint torque, motion and the soles, with the error of an estimate stated (spec 04.6, 06.6) | L4 | F-3 |
| Covariance reporting, so that a degraded estimate says it is degraded (spec 07.3 guarantee 9) | L4 | — |
| Verified against the physics model's ground truth | L5 | V-5 |

## F-5 — Balance controller

| Task | To | Waits for |
|---|---|---|
| GEMs-v0's trunk kept from leaning left beyond 15° while it is bent forward more than 45°, 20 otherwise, and trunk yaw within 80° each way: past that hip roll's lock or the frame meets the waist's cables (D-23, Plone, 2026-12-26) ([the frame](../hardware/mechanical/frame/README.md#the-waists-cables)) | L4 | E-12 |
| GEMs-v0's upper arms kept off the waist's cables (D-23, Plone, 2026-12-27): beside and behind the body, shoulder pitch further back than 25° forward, neither inward of straight down; with the trunk leaning back more than 15° and turned more than 45°, both at least 8° outward ([the frame](../hardware/mechanical/frame/README.md#the-waists-cables)) | L4 | E-12 |
| GEMs-v0's arms kept out of its own waist (D-23, Plone, 2026-12-27): the waist with its cables, clamps and cover counts as one solid body, turning and bending with the trunk, and no part of an arm, wrist and hand included, is led into it; the two limits above stop the elbows only. Its shape is taken from the frame with 5 mm of cover until the shell is drawn; the distance kept, `⟦CTRL⟧` ([the frame](../hardware/mechanical/frame/README.md#the-waists-cables)) | L4 | E-12 |
| Balance at ≥ 500 Hz: centre-of-mass and ZMP regulation, whole-body torque distribution within joint limits | L4 | — |
| Making up for what each joint's reducer keeps, from its measured curve and the way it turns, without setting the joint trembling at rest (D-17) | L4 | F-3 |
| Step recovery — no command asks for the step, so it is declared: a faculty by a fixed law, or a reflex the Main Controller loads (RSIL §7.5; binding §2.4). Which, to be decided here | L4 | — |
| Motion intent interface from the edge software — intent, not commands (architecture §4) | L4 | — |
| Priority over the reflex path where they contend (architecture §3) | L4 | — |
| A human-like gait (2026-11-24): walking's RMS at each leg joint within people's 90th percentile at 1.0 m/s, the figures the modules are sized to — hip pitch 0.400, hip roll 0.536, hip yaw 0.118, knee 0.334, ankle pitch 0.760, ankle roll 0.124 Nm/kg ([electrical §6j](../hardware/electrical/README.md#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)); the knee near straight in stance. A gait like the simulated robot's is held by the leg modules but gives off up to 1.6 times the heat at 1.0 m/s, and the fans are sized for it | L4 | — |
| Static holds (2026-11-24, [spec 02.6](../spec/02-structure-and-motion.md#static-holds)): a load at full reach passed through in 2 s at most and drawn in close; picking up and setting down within 10 s, the trunk leaning at most 30° with 15 kg and the knees doing the rest; longer only close to the body, ended by measured motor temperature | L4 | — |
| Squat and kneel (2026-11-24, [spec 02.6](../spec/02-structure-and-motion.md#static-holds)): the posture chosen by the time expected — a squat for the short, one knee for the long, both knees only where one is not possible; ended by measured motor temperature with a reserve kept for standing up, its figure to be set here; rising from one knee with the rear toes pushing until it is up | L4 | — |
| Hip roll's holding torque in walking: the centre of mass shifted toward the stance hip, so that hip roll's RMS stays below what its module holds without overheating — each centimetre about 8.6 Nm of the static moment at the reference mass ([electrical §6h](../hardware/electrical/README.md#6h-walking-heat-by-speed-and-the-hip-roll-lever--m-11-2026-11-24)); how far, `⟦CTRL⟧` | L4 | — |
| Verified in simulation — standing, pushed, stepping (V-3) | L5 | V-1 |
| **Closes C-13** in simulated form when run on the emulated target (V-6) | L5 | V-6 |

## F-6 — Reflex path

| Task | To | Waits for |
|---|---|---|
| Stage pipeline with the budget of architecture §2 — acquisition 1.0, agency tagging 0.5, state assembly 2.0, reflex decision 1.0, command 4.0, log 0.05 ms | L4 | — |
| Per-stage timing instrumentation, so the split can be measured and moved | L4 | — |
| Loadable reflex set: format, signing, loading at runtime | L4 | — |
| Reflex decision: lookup against the loaded reflex set | L4 | — |
| The term of a hold, loaded with the reflex set and renewed by each heartbeat; reflexes stop when it passes (spec 07.5) | L4 | F-14 |
| Field version and age recorded in every reflex's anchored context (spec 07.4 guarantee 3; RSIL §7.1) | L4 | F-10 |
| Anchored context written for every reflex (spec 07.4 guarantee 3) | L4 | F-10 |
| **Closes C-14** in simulated form when measured end to end on V-6 | L5 | V-6 |

## F-7 — Agency tagging

| Task | To | Waits for |
|---|---|---|
| Port the efference-copy gate of [`reference/agency.py`](../reference/agency.py) to firmware, where commanded and measured values meet: `BODY_CAUSED`, `HOST_REACTED`, `ENV_PUSHED` | L4 | — |
| Take in the declared faculties' reports (F-3, F-8, F-9), and keep an undeclared one for the record without letting it explain a change | L4 | F-8 |
| Cross-check the port against the Python reference on the same recorded data | L5 | — |

## F-8 — Safe-state supervisor

| Task | To | Waits for |
|---|---|---|
| Fault taxonomy and the response to each, each response a declared faculty that reads neither the store nor the cache (spec 07.3 guarantee 8; RSIL §7.2) | L4 | — |
| Fall detection early enough to act on | L4 | F-4 |
| Controlled descent to a supported posture — must beat the fall | L4 | F-5 |
| The stop command: its five steps, each with the measurement that meets it; the stop request button read by both its contacts, which must disagree, a fault if they do not (D-20), its press passed up, and carried out when no refusal comes (spec 07.8, D-15) | L4 | F-5, E-2 |
| The posture a stop ends in, steady against a push with its joints locked, and the descent to it, found in simulation; the locks alone are in `hardware/simulation/locks.py` | L5 | F-5, V-4 |
| A stop not completed: the answer to each step not met, and the report repeated until acknowledged | L4 | S-5 |
| Power-loss behaviour: what the supercapacitor tier holds up, and for how long | L4 | E-2 |
| **Closes C-16** in simulated form (V-4) | L5 | V-1 |

## F-9 — Power state machine and BMS

| Task | To | Waits for |
|---|---|---|
| The four state levels of spec 03.4, and every transition with its wake latency | L4 | — |
| Tiered sleep with the always-on wake-up circuit, in GEMs-v0 the beacon's radio, on the always-on rail | L4 | E-4 |
| Battery management: configure the bought BMS — cell limits, balancing, protection thresholds — and read its state of charge, health and faults | L4 | D-5 |
| The waist's cables guarded (D-14, Plone, 2026-12-26): the chest string's BMS set to 70 A, the 30 s kept by the controller from the current the BMS reports, since the BMS has no limit with a time; a broken core reported when its current, averaged over about a second, falls away from the other two's, read by six Matek CAN-L4-BM monitors over CAN, DroneCAN's protocol, each with a node number of its own (Plone, 2026-12-26) ([electrical §6q](../hardware/electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)) | L4 | E-2, E-12 |
| Pre-charge and contactor sequencing: the real-time computer's work, since GEMs-v0's BMS has no pre-charge function (D-14); the contactor closes only while the BMS allows discharge, and after the voltage behind it has settled near the pack's, which a seventh of those monitors reads ten times a second (Plone, 2026-12-26), since ENCOS's modules do not report their bus voltage; the same reading shows the contactor open after a stop (D-15); pre-charge is given up after a time limit, to spare the resistor if the bus is shorted (D-19) | L4 | E-2 |
| Dock detection, and charge control through the BMS, which runs the bought charger | L4 | E-2 |
| State-dependent gating (spec 03.2 measure 1) — which actuators and channels run | L4 | — |

## F-10 — Log writer

| Task | To | Waits for |
|---|---|---|
| Port the record format and hash chain of [`reference/audit_log.py`](../reference/audit_log.py) to firmware at loop rate | L4 | — |
| Batch signing through the secure element, in GEMs-v0 the real-time computer's TPM; batch period from measured signing throughput | L4 | E-5 |
| Storage layout on the log device, which is a buffer: every record kept until the Main Controller has appended it and acknowledged it, never trimmed while records wait (architecture §5; RSIL §8.3) | L4 | E-5 |
| Behaviour when the buffer fills: the loaded reflexes stop, the declared faculties remain (RSIL §8.3) | L4 | F-6 |
| Byte-for-byte verification against the Python verifier | L5 | — |

## F-11 — Attestation agent

| Task | To | Waits for |
|---|---|---|
| Tier 1: measured boot and per-node signatures; in GEMs-v0 of its own computers and the beacon, since the bought modules run their makers' firmware (spec 06.2) | L4 | E-5 |
| Tier 2: physical fingerprint measurement on the unit, returned as records; the baseline and the comparison are off the unit (S-8; spec 06.3) | L4 | F-1 |
| Tier 3: active challenge — commanded motion checked against encoder, IMU and vision agreement | L4 | F-3, F-4 |
| **Closes C-11** in simulated form for tiers 2 and 3 | L5 | V-5 |

## F-12 — Low-power beacon

| Task | To | Waits for |
|---|---|---|
| Signed summary format at quiescent power: `loop_state`, `loop_state_age`, `body_state`, `log_root`, `alive` (spec 06.5) | L4 | — |
| Hold the loop's latest `loop_state` in always-on memory so it survives into sleep, carried byte for byte | L4 | E-4 |
| The beacon's own key, made in its chip and signed at commissioning by the body's (spec 06.2) | L4 | E-8 |
| The order to wake, taken on the beacon's radio (D-19): the connection, the Main Controller's signature, a count or nonce against replay, the record of what was refused; the converters' on/off lines held in standby | L4 | E-4, E-8 |
| Duty cycle against the quiescent-power budget of spec 03.6, the listening included | L4 | E-8 |
| Radio driver | L4 | E-8 |

## F-13 — Shell controllers

`UPG` (2026-11-22): the baseline shell has no actuated layer ([spec 04.7](../versions/upgrades.md)). The tasks stay recorded for the revision that brings one.

| Task | To | Waits for |
|---|---|---|
| Variable-stiffness field control, millisecond class | — | E-10 — `UPG` |
| Electrochromic colour control, second class | — | E-10 — `UPG` |

## F-14 — Link firmware

| Task | To | Waits for |
|---|---|---|
| The router's configuration and its version recorded: Wi-Fi uplink, 5G fallback, handover between them, the tunnel to the Main Controller (D-16) | L4 | E-8 |
| The delay and the loss of a handover, measured, against the heartbeat threshold (spec 07.5) | L5 | E-8 |
| 60 GHz radio bring-up and beam tracking interface — GEMs-v1 | L4 | E-8 |
| OBC: stand-by while the IPC is online, the two triggers (heartbeat missed, Main Controller hands over), and command given back only when the Main Controller takes it; in command, maintain, preserve, continue, attempt; never decide; at the end of the term, hand to the safe-state supervisor (spec 07.5) | L4 | F-8 |

## F-15 — Expressive actuators

| Task | To | Waits for |
|---|---|---|
| Facial action-unit control: per-unit position and speed within the ranges of ID-6, and blending of simultaneous units | L4 | ID-6 — **LAB** |
| Eye and pupil actuation, coordinated with neck gaze | L4 | ID-6 |
| Expression requests arrive as intent from the edge software, like motion (architecture §4); the real-time code bounds range and rate, it does not choose | L4 | — |
