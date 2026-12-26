# 09 — Open constants

Every value this specification cannot yet derive is left marked rather than filled with a guess. A specification that invents its own constants trades honesty for the appearance of completeness.

Two kinds of blank, and they are not the same:

- `⟦CTRL⟧` — **not ours to fill.** A decision belonging to whoever operates the body. Filling it here would be the body overruling its operator.
- `⟦IMPL⟧` — **not yet derivable.** A value that depends on choices not made, or on measurements not taken.

## ⟦CTRL⟧ — operator decisions

| Value | Where | Bounded by |
|---|---|---|
| Operating endurance | [03.8](03-energy.md#38-hard-constraints) | The ceiling `t_max` in [02.3](02-structure-and-motion.md#23-the-endurance-ceiling) |
| Compute split, body against external | [05.6](05-sensing.md#56-the-on-body--off-body-compute-split) | Two hard ends; the middle is adjustable |
| Log signing period, synchronisation frequency, flag tolerances | [06.7](06-audit-surface.md#67-hard-constraints) | — |
| Acceptable state loss when a body is lost | [01](01-architecture.md) | — |

## ⟦IMPL⟧ — not yet derivable

| Value | Where | Why not filled |
|---|---|---|
| `f_str` — structural mass fraction | [02.2](02-structure-and-motion.md#22-the-four-coefficients) | Depends on material choices not yet made; no structure is designed |
| Hands: how hard they grip and how slippery they are, what their touch sensors measure and weigh, their life, whether they survive a fall; letter size, pen-tip error and force; print size and distance for reading | [02.6](02-structure-and-motion.md#hands-and-fine-work), [05.3](05-sensing.md#53-channels) | Declared on 2026-12-24 as things GEMs-v0 does. The hand was chosen the same day (plan D-6); its maker's manual does not say |
| Ventilation: the pressure the ducts, louvres and filters take, and with it the fans' operating point and when a filter is due; what sets the fans' speed; whether the calf's fan reaches the ankle roll module in the instep, and whether it needs to; the modules' winding-to-housing resistance; trunk roll's heat; how the slots shed water, and what water the foot's sensor and its board bear | [04.8](04-shell.md#48-ventilation-and-surface-temperature) | Heat and flow computed, and the fans chosen, on 2026-12-25 (plan D-18); the ducts are not drawn, only what stands right before the trunk's fans is estimated, and the makers publish neither the resistance nor trunk roll's losses |
| How shoulder pitch and roll pass their modules' 150 Nm: the three M4 of the output hold about 43% by friction, and the drawing shows no pin holes, only slots; the holes of trunk roll's module | [02.6](02-structure-and-motion.md#26-actuation-and-manipulation) | Found on 2026-12-25 ([screws and pins](../hardware/mechanical/modules/README.md#screws-and-pins-2026-12-25)); ENCOS or a module in hand can tell |
| How the cover closes the joints without a textile, and how much of the body it covers; how the frame comes inside the concept's proportions; the gap between the cover and a hot module; the temperature the cover's plastic bears for years; whether it cracks in a fall; its moulds; the foam's area at pinch points and over hot modules; how hard the body may sit down on the seat's pads; whether the knee's protector bears kneeling, and how hot the protectors may get; a protector for the head | [04.1](04-shell.md#41-impact-padding), [04.2](04-shell.md#42-cover), [04.3](04-shell.md#43-outer-surface) | The textile was dropped on 2026-12-25 (plan D-21). The plastic, the foam and the protectors were chosen on 2026-12-25 (plan D-19, D-20); D3O states neither figure; the one insert for bump caps that was read answers to EN 812, about 12 J, and the head has no form yet; the rest waits for the drawing of the shell (plan M-8) |
| Wrist pitch's module: its play, its losses, the inertia of its rotor, what its bearing carries, how long it holds a torque, and whether it bears a full pack's 50.4 V, its range being 24 to 48 | [02.6](02-structure-and-motion.md#26-actuation-and-manipulation) | DAMIAO's DM-J4340-2EC since 2026-12-25 (plan D-23, [the wrist](../hardware/mechanical/frame/README.md#the-wrist)); its maker prints none of these; the simulation takes losses and inertia as the EC-A4310's |
| The leg's bearings and rods: wear under a small swing; when the ankle's rod ends are to be replaced; play in the rod ends; room for the rods, at the hip with the leg more than 40° out and at the ankle at the ends of its travel | [02.6](02-structure-and-motion.md#26-actuation-and-manipulation) | Chosen on 2026-12-25 (plan D-20, [rods and rod ends](../hardware/mechanical/modules/README.md#rods-and-rod-ends-2026-12-25)); the bearings' housings are not drawn |
| How light a touch on the arms and trunk the joints can feel; what each module's reducer keeps of its torque, and how that changes with heat, wear and load; trunk roll's, of which nothing is known | [04.6](04-shell.md#46-touch), [05.5](05-sensing.md#55-proprioception-is-mandatory) | Estimated from ENCOS's tables on 2026-12-24 (plan D-17); a bench has to measure it |
| The joint locks: which part, its mass, its power and its real length; what a lock that closes by itself does to a body that loses its power while it stands or walks | [03.2](03-energy.md#32-energy-measures) | Fourteen joints have one ([mechanical §2](../hardware/mechanical/README.md#joint-locks-2026-12-24)); the modules declared are not sold with one, and the makers of the three candidates do not publish what their brakes hold |
| The stop command: its posture, the time allowed for a refusal and for each step, how soon the voltage behind the main contactor shows it open, how the hands' motors are measured to be off, what the hands do with a thing they hold, what the motors do if the real-time computer hangs | [07.8](07-firmware-and-software.md#78-the-stop-command) | The sequence was set on 2026-12-24 (plan D-15); on one knee, locked, the body stays but takes little push sideways; the descent is not simulated yet |
| Power: whether cells, fuses and battery management bear pulses of up to 220 A for tens of milliseconds; for the battery management in each thigh, how long its peak may last, whether three may stand in parallel, and what levels strings of unequal voltage; whether the bridge passes the hand's frames on the wrist's line of CAN, which they share, and all of its touch; what the arm's modules still do with 7 V lost in their cable at a fall's peak; whether the waist's thin EtherCAT cable carries its signal; whether the monitors chosen for the waist's cables read their minus cores as well, and how soon the voltage behind the contactor shows it open; over how long the chest's battery management averages the current before it opens the contactor; where braking energy goes when the pack is full; the pre-charge resistor's value, held at 3.3 Ω until the joint modules' input capacitance and idle current are measured; what the 12 V converter draws while it is switched off, 100 mA at the most; what a hand draws while it grips, of the 3 A its seller gives as the most, how long it can hold a load, and what holding the two to 4.8 A together costs their grip; how fast the air passes the converters' heat sinks, and so whether the 24 V rail bears its 7 A for long; what keeps the 24 V rail on for the charging relay while a resting or empty body charges; what reads the coil driver's current | [03.5](03-energy.md#35-charging), [03.9](03-energy.md#39-distribution) | The parts were chosen on 2026-12-24 and 25 (plan D-14, D-19); the makers of the modules do not say |
| Motion envelope: walking backward and sideways, turning, stairs and slopes, whose figures are set and not simulated; how long stairs may last; balance recovery by one step every time, while walking or carrying, and below 35 V | [02.6](02-structure-and-motion.md#motion-envelope) | Wait for sources and simulation |
| Sensors: the depth camera on the Jetson T5000 through the head's interface board, for which no source was found on 2026-12-25, its own USB port being the fallback, which since 2026-12-26 would end at the real-time computer in the head; what the reading camera's and the microphones' traffic, on that computer's USB since the same day, costs the balance loop; the moment on the foot's force sensor in a recovery step; the size and mass of the microphones' board; where each sits in the head and foot | [05.3](05-sensing.md#53-channels) | Chosen on 2026-12-24 (plan D-12); the makers do not say, and neither the head nor the foot is drawn |
| Computers: which one reads the feet's force sensors, on CAN since 2026-12-25; the real-time computer's worst-case latency; the bus of trunk roll's module; the mass of the OBC, and the most current it takes at 5 V; a way from the OBC to the real-time computer that does not pass the router; whether their air is enough | [07.1](07-firmware-and-software.md#71-the-division), [07.5](07-firmware-and-software.md#75-link-loss-and-the-obc) | Chosen on 2026-12-24 (plan D-3, D-13); the makers do not say |
| Link: what the Wi-Fi carries inside a building and its delay; what the site's 5G carries up; what the antennas give inside the body, and whether two mobile ones of four serve every band | [01](01-architecture.md#link) | The router was chosen on 2026-12-24 (plan D-16); its maker states the radio's rate only; the antennas were chosen on 2026-12-25 and their [places](../hardware/mechanical/frame/README.md#the-parts-placed-last) are drawn; the efficiency their maker states is in free air or on plastic |
| Root of trust: how fast the TPM signs; the secure boot of the edge module and of the OBC; what the bought modules let a reader see of their firmware's version | [06.2](06-audit-surface.md#62-root-of-trust-and-its-limit) | Chosen on 2026-12-24 (plan D-7); to be measured, or not yet read |
| Fixed non-scaling mass (compute, sensors, hands, shell, harness) | [02.5](02-structure-and-motion.md#25-mass-envelope) | Depends on component selection |
| Merkle batch period for log signing | [06.4](06-audit-surface.md#64-audit-log) | Trades trace granularity against signing load |
| Durable-tier cycle life, discharge rate and pack abuse test | [03.1](03-energy.md#31-source) | Set when the cell is chosen (plan D-5). The density, `e`, is the one figure the mass loop needs, and it is established |
| What must survive the pack's removal in service | [03.1](03-energy.md#31-source) | The always-on rail sits in the power assembly as the bill of materials stands; depends on the power architecture (plan E-2, E-4) |
| Heartbeat threshold that triggers the OBC | [07.5](07-firmware-and-software.md#75-link-loss-and-the-obc) | Depends on the link and on how long the Real-time Control Layer can hold without new setpoints |

## What is deliberately *not* here

Some things are absent because they belong to no one in this repository:

| Absent | Whose |
|---|---|
| Any specification of the controller | Not this repository |
| The standard judging a body's conduct | A third party: the deploying or certifying party |
| Conformance test procedures | [`protocol/`](../protocol/) — v0.2 draft |

## Reading this chapter

A blank here is not an oversight and not a placeholder waiting for a plausible number. Constants that only a later version needs are listed with it ([GEMs-v1](../versions/v1/README.md#open-constants)).
