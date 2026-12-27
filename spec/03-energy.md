# 03 — Energy

GEMs-v0 carries one battery pack, charges by cable, and rests with its motors off.

## 3.1 Source

**The cell** (Plone, 2026-11-24, plan D-5): Amprius SA03, a silicon-anode pouch with a liquid electrolyte, 400 Wh/kg at C/5 and 395 by its 40.26 Wh over 102 g, 1C continuous and 3C for 30 s, 300 cycles to 80% at +0.3C/−1C full depth, 700 to 90% at 70% depth, UN 38.3 and IEC 62133 ([electrical §3](../hardware/electrical/README.md#3-power)).

**The pack**: 48 cells, 12 in series and 4 in parallel — 40.8 V nominal, 30.0 empty, 50.4 full, **1.93 kWh**, 4.9 kg of cells. At 12 W/kg it runs the 77.9 kg body **2.07 h**.

**Solid-state is preferred, not required** (Plone, 2026-11-05), since a solid electrolyte has no liquid to leak or burn beside a person; none is on sale at this density. Where the cell is not solid-state the pack carries the safety it does not: a crush zone between cover and cells, and a venting path away from the head ([plan, pack location](../plan/PLAN.md#pack-location-decided)). The abuse test the pack must pass is `⟦IMPL⟧`.

**The pack is fixed in the unit**: replaced in service, not during operation.

## 3.2 Energy measures

| # | Measure | Mechanism | Effect |
|---|---|---|---|
| 1 | **State-dependent gating** | Actuators tense only when needed; full-rate sensing only on attended channels; compute clocks down when still | The strongest: draw varies ~1:8 between idle and peak |
| 2 | **Regeneration on deceleration** | Recover on limb lowering and braking | up to **~30%** *(sourced)* |
| 3 | **Resting posture** | The body sits, lies or leans on something that carries it, and the motors let go | Removes the cost of standing still |
| 4 | **Mechanical joint locks** | Joints locked at their angle, closed without power, and the motors let go | Removes the cost of holding a low posture, and holds the body when [the stop command](07-firmware-and-software.md#78-the-stop-command) takes the motors' power |

**The locks** were in the specification before GEMs-v0 was cut from it, and were left out of this version by mistake until 2026-12-24 (Plone). The joints need them because they turn further than a person's: the knee goes 60° past straight, so nothing in the leg stops it there ([kinematics 1.5](../hardware/kinematics.md#15-range-of-motion-mechanism-not-biology)). Which joints, and what is on sale: [mechanical §2](../hardware/mechanical/README.md#joint-locks-2026-12-24).

## 3.4 Power states

| State | Source | Actuators | Sensing |
|---|---|---|---|
| **Active** | Battery | Running | Full, under gating |
| **Resting** | Battery | Off, the body on a support that carries it | On, as the controller asks |
| **Charging** | Cable | Off, the body on a support | On, as the controller asks: nothing draws from the pack |
| **Standby** | Battery | Off, the body on a support | Off, but for the [beacon](06-audit-surface.md#65-low-power-beacon), which also listens for the order to wake, on a rail that is always on and takes about 0.1 mW itself |

**Waking.** GEMs-v0 has no wake-up receiver of its own (Plone, 2026-12-25, plan D-19): the beacon's radio accepts a connection after it transmits, and takes the order there. The order is signed by the Main Controller and cannot be used twice; anything else is dropped and recorded. In standby the beacon holds the 12 and 24 V converters off, for with nothing connected the first takes up to 500 mA and the second 100 to 200; off, the first still takes up to 100 mA, about 4 W, the most its maker gives ([electrical §3](../hardware/electrical/README.md#gems-v0s-power-2026-12-24-plan-d-14)). The beacon lets go of them to wake the body, the 12 V one being set once to start when let go. A beacon that dies lets go of them too, so its failure wakes the body and does not lock it asleep.

Motors go off only where a passive structure carries the body: resting is not available while standing unaided. Sleep for months or years, and what bounds it, belongs to [GEMs-v1](../versions/v1/spec/03-energy.md#33-tiered-sleep).

## 3.5 Charging

By **cable**, the body seated or lying. At the 0.3C its cell's cycle life is stated for, a full charge draws about 0.6 kW and takes a little over three hours. The charger is a Delta-Q IC650 for 48 V, run by the battery management over CAN: at most 13.5 A, under the 15 A the cells take, so about 3.5 hours or more. The cable holds to the body by magnets and pulls away at about 20 N, so a tug does not drag the body; its connector is not made to be joined live, and its contacts stay dead until the battery management closes the charging relay (Plone, 2026-12-24, plan D-14). A small 12 V supply from the same mains tells the battery management that the cable is in. It sits [on the chest's left side](../hardware/mechanical/frame/README.md#the-parts-placed-last), 1.31 m up. A dock is a later version's ([GEMs-v1](../versions/v1/spec/03-energy.md#35-dock)).

## 3.8 Hard constraints

**No configuration yields unlimited energy in free-running mode.** It is a finite budget, stretched by the measures above and refilled by the cable. How the time is spent is `⟦CTRL⟧`, within the ceiling of [02.3](02-structure-and-motion.md#23-the-endurance-ceiling).

## 3.9 Distribution

**The computers and sensors take their power before the main contactor, the motors behind it** (Plone, 2026-12-24, plan D-14). Opening the contactor takes the power from every joint module while the body still senses, records and reports. The hands are fed before it, on the 24 V rail, and are switched off by command. A standing body whose motors lose power falls, so the contactor opens only at the fourth of the five steps of [the stop command](07-firmware-and-software.md#78-the-stop-command), when the ground carries the body.

**The pack is three strings**, 24 cells in the chest and 12 in each thigh, each with its own battery management and its own fuse (Plone, 2026-12-25), since the chest's allows one string only ([electrical §6q](../hardware/electrical/README.md#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)). The controller holds the whole body's current to the 139 A the pack gives; in simulation only falls to the side and some recovery steps pass it, in pulses of tens of milliseconds ([simulation](../hardware/simulation/README.md#what-the-pack-gives)).

| Rail | Feeds | At most |
|---|---|---|
| Pack, 30.0–50.4 V, behind the contactor | The 31 joint modules | 46 A continuously, 139 A for 30 s |
| 12 V | The edge module, the real-time computer, the depth camera, the microphones' board, the network switch, the 5 V rail | about 230 W, the switch not counted, of the converter's 300 |
| 24 V | The two hands, the boards of the feet's force sensors, the coils of the contactor and relays, the router, the nine fans | 8.4 A, the converter's, and 7 for long, by its temperature (Plone, 2026-12-26); the controller holds the two hands to 4.8 A together (Plone, 2026-12-26) |
| 5 V, two converters | One for the five CAN bridges, one for the OBC | 1.75 A; the OBC about 0.9 A typically, its most not read |
| 3.3 V, always on | The beacon, which is the wake-up receiver too | about 0.1 mW with no load |

The parts and what decided them are in [electrical §3](../hardware/electrical/README.md#gems-v0s-power-2026-12-24-plan-d-14).
