# GEMs-v1 in CAD

GEMs-v1's joint modules and pack, drawn and laid out by the scripts of [`hardware/mechanical/modules/`](../../../hardware/mechanical/modules/README.md), whose page tells how they are made, what is read and what is illustration, and why each module is where it is. This page has what differs from GEMs-v0 **as it was until 2026-12-25**, when both had one layout; GEMs-v0's [frame](../../../hardware/mechanical/frame/README.md) has since changed its trunk, arms and ankle (plan D-23), and GEMs-v1's has not.

| File | Contents |
|---|---|
| `gems-modules.step` | Generated — the nine modules, each as its body, cover and output, in millimetres |
| `gems-module-layout.step` | Generated — the 31 module envelopes in place, with the leg's linkages and bearings, illustration |
| [`layout.csv`](layout.csv) | Generated — where each module sits, how far it stands outside the segment envelopes, how far its joint turns before two modules touch |
| [`pack.csv`](pack.csv), `gems-pack.step` | Generated — the 60 cells in place, and 3 mm walls round their blocks, illustration |

```bash
python3 hardware/mechanical/modules/generate_modules.py --version v1
python3 hardware/mechanical/modules/bearings.py --version v1
python3 hardware/mechanical/modules/pack_fit.py --version v1
```

## What differs

| | GEMs-v0 before D-23 | GEMs-v1 |
|---|---|---|
| Knee | Φ124 × 85 mm, 25 mm outside its segments | Φ170 × 73 mm, 41 outside |
| Ankle pitch | EC-A10020-P2-24, Φ124 × 85 | RMD-X12-P20-320, the same envelope and place |
| Trunk yaw | Φ56 × 69.5 | Φ88 × 67.5 |
| Trunk roll | its front at 104 mm from the middle, 4 outside | at 120 mm, 20 outside |
| Pack | 48 cells, the back at −130 mm | 60 cells, 40 above and 20 below, the back at −150 mm |

The other modules, the linkages and the bearings are the same parts at the same places, and the same joints are stopped by two modules at the same angles.

## Loads

| | GEMs-v0 before D-23 | GEMs-v1 | Rated, static |
|---|---|---|---|
| The ground's force, running | 2.21 kN, an upper bound: it does not run | 2.73 kN | |
| Hip roll's bearings, on one | 3.19 kN | 3.45 | 6.55 |
| Hip pitch's ring, equivalent | 12.07 kN | 13.06 | 27.7 |
| Hip yaw's ring, equivalent | 9.89 kN | 10.12 | 24.3 |
| Ankle pitch's bearings, on one | 1.98 kN | 2.25 | 4.30 |
| Ankle roll's bearings, on one | 4.53 kN | 4.73 | 7.80 |
| The knee module's own bearing, mean runner and highest | 174, 235 Nm | 199, 274 Nm | 300 Nm |
| Hip pitch's own bearing, had it no ring | 237, 271 Nm; up to 324 in its recovery step | 293, 334 Nm | 300 Nm |
| The module's own bearing, [as joined](../../../hardware/mechanical/modules/README.md#how-a-module-is-joined-to-its-joint-2026-12-24): hip pitch, hip yaw, ankle roll | 71, 17, 40% | 78, 17, 41% | of its rating |
| Hip roll's rods, each, at the joint's torque: mid-travel, ends | 1.13, 1.43 kN at 102 Nm | 1.97, 2.48 at 177 | |
| The ankle's rods, the same | 1.29, 1.68 kN at 116 Nm | 2.35, 3.06 at 212 | |
| The thigh's arm, sideways | 126 MPa at 257 Nm; 165 at 336 in its recovery step | 156 at 318 | |

## The pack, 2026-11-24

At 12 W/kg GEMs-v1 asks 2.46 kWh; **12 SA03 cells in series and 5 in parallel, 60 cells**, give 2.42 kWh, 1.97 h, in 6.1 kg ([electrical §6n](../../../hardware/electrical/README.md#6n-the-bus-12-in-series--2026-11-24)). The back is at x = −150 mm, a trunk 250 mm deep before the shell. There the symmetric fill holds 46 and 28 cells, so 87% of the upper box and 71% of the lower are used, 81% of both. Turned alone, the joints keep the modules 5.5 mm or more from the cells, but for the elbow, 2.3 mm with the arm 32° inward across the body, where no arm gets.
