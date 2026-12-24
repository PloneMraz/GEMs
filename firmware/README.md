# Firmware

Code that runs directly on the body's microcontrollers, bare metal or under an RTOS — joint drive boards, the battery management board, the secure element, the beacon radio — as [spec 07.1](../spec/07-firmware-and-software.md#71-the-division) defines firmware. The Real-time Control Layer is not among it since 2026-12-24: it is software, on a computer under Linux with a real-time kernel ([plan D-3](../plan/PLAN.md#3-decisions-that-block-everything-else)). Its architecture stays in this folder, with the deadlines it shares with the firmware. The joint drive boards, inside the bought actuator modules, and the battery management board are bought, and their firmware is the manufacturer's: what GEMs writes for them is configuration ([plan F-3, F-9](../plan/firmware.md)). Which of its tasks are hard, firm or soft real-time is decided in [`../realtime_config/`](../realtime_config/), not here.

| Document | Contents | Status |
|---|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Modules and the deadline each carries, the reflex budget split across stages, and the firmware/software interface | ✅ |
| Source | — | 🔜 *waiting a target* |
| Reference models | Executable specifications the ports are checked against — in [`../reference/`](../reference/) | ✅ |

## Why there is no source yet

Firmware is written against a processor, a bus and a set of drivers. The bus is chosen — EtherCAT for the joint chain, CAN FD for distributed sensing — and so is the perception compute, in [`../hardware/electrical/`](../hardware/electrical/). The real-time computer, for the 500 Hz balance loop and the 10 ms reflex path, was chosen on 2026-12-24 (D-3), and its code is software. What is left as firmware to write here runs on the secure element and the beacon radio, and **neither is chosen** (D-7). The specification's `⟦IMPL⟧` constants (joint current loop rate, permitted timestamp skew, thermal envelope) depend on the drive electronics and on parts that are not bought.

Source written before that would be inventing the target, which is the one thing this repository does not do. What *can* be written without a target is the architecture: which module carries which deadline, how the 10 ms reflex budget is divided, and what crosses the line into software. That is [`ARCHITECTURE.md`](ARCHITECTURE.md).

## What must be decided before source

| Decision | Blocks |
|---|---|
| Latency of the real-time computer, measured under load | The evidence for every hard deadline of the Real-time Control Layer |
| Bus topology | Timestamp skew budget, loop rates |
| Actuator driver interface | Current loop, joint telemetry format |
| Secure element part | Attestation agent, signing throughput |
| Low-power radio part | Beacon duty cycle |

Each of these is an `⟦IMPL⟧` in [spec 09](../spec/09-open-constants.md) — open because it depends on choices not yet made, not because it was overlooked. The work that follows from them, module by module, is listed in [`../plan/firmware.md`](../plan/firmware.md); the parts that do not depend on a target can be written now and run in simulation.
