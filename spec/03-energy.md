# 03 — Energy

GEMs-v0 carries one battery pack, charges by cable, and rests with its motors off.

## 3.1 Source

**The cell** (Plone, 2026-11-24, plan D-5): Amprius SA03, a silicon-anode pouch with a liquid electrolyte, 400 Wh/kg at C/5 and 395 by its 40.26 Wh over 102 g, 1C continuous and 3C for 30 s, 300 cycles to 80% at +0.3C/−1C full depth, 700 to 90% at 70% depth, UN 38.3 and IEC 62133 ([electrical §3](../hardware/electrical/README.md#3-power)).

**The pack**: 48 cells, 12 in series and 4 in parallel — 40.8 V nominal, 30.0 empty, 50.4 full, **1.93 kWh**, 4.9 kg of cells. At 12 W/kg it runs the 82.9 kg body **1.94 h**.

**Solid-state is preferred, not required** (Plone, 2026-11-05), since a solid electrolyte has no liquid to leak or burn beside a person; none is on sale at this density. Where the cell is not solid-state the pack carries the safety it does not: a crush zone between cover and cells, and a venting path away from the head ([plan, pack location](../plan/PLAN.md#pack-location-decided)). The abuse test the pack must pass is `⟦IMPL⟧`.

**The pack is fixed in the unit**: replaced in service, not during operation.

## 3.2 Energy measures

| # | Measure | Mechanism | Effect |
|---|---|---|---|
| 1 | **State-dependent gating** | Actuators tense only when needed; full-rate sensing only on attended channels; compute clocks down when still | The strongest: draw varies ~1:8 between idle and peak |
| 2 | **Regeneration on deceleration** | Recover on limb lowering and braking | up to **~30%** *(sourced)* |
| 3 | **Resting posture** | The body sits, lies or leans on something that carries it, and the motors let go | Removes the cost of standing still |

## 3.4 Power states

| State | Source | Actuators | Sensing |
|---|---|---|---|
| **Active** | Battery | Running | Full, under gating |
| **Resting** | Battery | Off, the body on a support that carries it | On, as the controller asks |
| **Charging** | Cable | Off, the body on a support | On, as the controller asks: nothing draws from the pack |
| **Standby** | Battery | Off, the body on a support | Off, but for the wake-up receiver and the [beacon](06-audit-surface.md#65-low-power-beacon) |

Motors go off only where a passive structure carries the body: resting is not available while standing unaided. Sleep for months or years, and what bounds it, belongs to [GEMs-v1](../versions/v1/spec/03-energy.md#33-tiered-sleep).

## 3.5 Charging

By **cable**, the body seated or lying. At the 0.3C its cell's cycle life is stated for, a full charge draws about 0.6 kW and takes a little over three hours. The charger, the connector and where it sits on the body are not chosen: open. A dock is a later version's ([GEMs-v1](../versions/v1/spec/03-energy.md#35-dock)).

## 3.8 Hard constraints

**No configuration yields unlimited energy in free-running mode.** It is a finite budget, stretched by the measures above and refilled by the cable. How the time is spent is `⟦CTRL⟧`, within the ceiling of [02.3](02-structure-and-motion.md#23-the-endurance-ceiling).
