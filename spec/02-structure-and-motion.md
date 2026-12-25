# 02 — Structure and motion

What GEMs-v0 weighs, how it is driven, and what it must be able to do. Structure, actuation and energy are one coupled loop: they cannot be specified separately.

> The figures of this chapter are recomputed by `python3 scripts/gems_budget.py --check` from the figures declared in the tools — the joints and their modules in [`actuator_sizing.py`](../hardware/electrical/actuator_sizing.py), the pack, cover and fixed mass in the script itself — and each must still appear here.

## 2.1 The mass loop

Body mass divides into two kinds:

- **Scaling mass** — structure, leg and trunk actuators, battery. The heavier the body, the more of each it needs, because they exist to carry and move that very mass.
- **Non-scaling mass** — compute, sensors, hands, arm actuators, cover, padding, harness. Their size is set by what the body is for, not by its mass.

With `m` the total mass and `m_ext` the non-scaling part:

```
m  =  f_str·m  +  f_act·m  +  f_bat·m  +  m_ext

     f_bat = p·t / e
     p = specific power in motion (W/kg)
     t = required free-running endurance (hours)
     e = battery energy density (Wh/kg)
```

Solving:

```
m  =  m_ext / (1 − Σf)      where  Σf = f_str + f_act + p·t/e
γ  =  1 / (1 − Σf)          — the growth factor
```

**Convergence condition: `Σf < 1`.** If the scaling terms sum to the whole body, nothing is left for sensors or hands, and no mass satisfies the system at any price.

`γ` reads directly as **the mass price of each kilogram of function**. For GEMs-v0 it is **2.7**: 1 kg added to the hands costs 2.7 kg of body. This is what every later version pays when it raises the specification, and why this one starts low.

## 2.2 The four coefficients

| Coefficient | GEMs-v0 | Status |
|---|---|---|
| `f_str` — structure | 0.30, of a range ~0.25–0.35 | `⟦IMPL⟧` — material and safety factor; no structure is designed |
| `f_act` — actuators | **0.276** for legs and trunk, the part that scales; the arms, wrists and neck are **12.8 kg** of non-scaling mass | Derived: the mass of the bought module at each joint ([2.6](#26-actuation-and-manipulation)) |
| `p` — specific power | **12 W/kg** in motion | An estimate, decided 2026-11-24. Commercial humanoids draw 300–1500 W walking *(sourced)*; the walking losses computed for GEMs come to about 7–9 W/kg, and 12–15 on a simulated robot's gait at 1.0 m/s ([electrical §6m](../hardware/electrical/README.md#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24)) |
| `e` — battery density | **395 Wh/kg** | A catalogue cell, Amprius SA03, 40.26 Wh over 102 g ([03.1](03-energy.md#31-source)) |

Modules come in steps. While the set of 2.6 still holds, a kilogram added to the body's function costs only 1.6 kg of body, since no module has to grow; the set holds up to 95.6 kg, and keeps its 5% margin up to 91.0. Past that, the price is `γ`.

## 2.3 The endurance ceiling

Setting `Σf = 1` and solving for `t`:

```
t_max  =  (1 − f_str − f_act) · e / p
```

With `f_act` its scaling part, `f_str` 0.30 and the cell of 2.2, no free-running body on this set of modules exists beyond **13.9 h** at 12 W/kg. The price is steep well before:

| `p` \ `t` | 2 h | 4 h | 6 h | 8 h |
|---|---|---|---|---|
| **12 W/kg** | 2.8 | 3.3 | 4.1 | 5.5 |
| 15 W/kg | 2.9 | 3.7 | 5.1 | 8.3 |

*`γ`, the kilograms of body each kilogram of function costs.* GEMs-v0 stands at the left end: 1.92 h. Longer endurance is `⟦CTRL⟧`, within this ceiling.

## 2.4 Protection

GEMs-v0 is protected against **its own falls and everyday knocks**, and nothing else: certified impact protectors where a fall lands, foam at pinch points, and a 1.8 mm plastic cover ([04](04-shell.md)). It is not protected against blades, bullets or fire; armour is what [GEMs-v1](../versions/v1/README.md) raises.

## 2.5 Mass envelope

| Part | Mass |
|---|---|
| Structure, 30% of the body | 25.1 kg |
| Joint modules, 31 | 35.9 kg |
| Fixed mass: compute, sensors, hands, padding, fans, harness | 15.3 kg |
| Pack, 48 cells | 4.9 kg |
| Plastic cover | 2.5 kg |
| **Body** | **83.7 kg** |

**The structure's share is a guess that height makes harder to keep.** 30% gave 24.9 kg at 1.65 m and gives 25.1 at 1.75, though the bones are longer. Were the structure to grow with the square of the height instead, it would be 29.8 kg and the body 88.4: the pack would then run it 1.82 h, and the knee would hold the squat with 12 kg for about 27 s of the 30 asked ([2.6](#static-holds)). So the structure is to stay near 25 kg when it is drawn, and the whole body near 85 (Plone, 2026-12-25, [plan D-22](../plan/PLAN.md#3-decisions-that-block-everything-else)).

**The fixed mass is an allowance.** It is listed part by part in [`body.py`](../hardware/simulation/body.py); about 10.2 kg of it rests on no part's figure — the joint locks, the harness, the foam, the boards, the ducts — so whether 15.3 kg is enough is not shown ([BOM](../hardware/bom/README.md#the-fixed-mass-bottom-up-2026-11-23)).

**Cross-check.** A real 1.2 m, 35 kg, 25-DOF humanoid scaled by the cube of height, `(1.75/1.2)³ = 3.10`, gives **~109 kg** at 1.75 m: above GEMs-v0's 83.7, by a road that assumes everything grows with the height, structure and modules too.

## 2.6 Actuation and manipulation

**Every actuator is bought** ([`CLAUDE.md`](../CLAUDE.md) §2), electric, and declared at its joint from its maker's sheet. None has been tested here. **TM.**

| Joint | Peak asked | RMS walking | Module | Peak / continuous | Speed at 48 V | Mass |
|---|---|---|---|---|---|---|
| Hip pitch ×2 | 157 Nm | 73 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Hip roll ×2 | 109 Nm | 71 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Hip yaw ×2 | 55 Nm | 16 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Knee ×2 | 157 Nm | 65 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Ankle pitch ×2 | 124 Nm | 67 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Ankle roll ×2 | 48 Nm | 16 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Trunk pitch | 154 Nm | 11 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Trunk roll | 84 Nm | 13 Nm | SEmotor SEAF70A16NG02 | 104 / 16 Nm | 175 rpm | 0.80 kg |
| Trunk yaw | 66 Nm | 20 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Shoulder pitch, roll ×2 | 61, 50 Nm | — | ENCOS EC-A10020-P1-12 | 150 / 50 Nm | 140 rpm | 1.373 kg |
| Shoulder yaw ×2 | 30 Nm | — | ENCOS EC-A8116-P1-18 | 130 / 40 Nm | 140 rpm | 0.961 kg |
| Elbow ×2 | 28 Nm | — | ENCOS EC-A8116-P1-18 | 130 / 40 Nm | 140 rpm | 0.961 kg |
| Wrist ×6, neck ×2 | 20, 15 Nm | — | ENCOS EC-A3814-H14-107 | 60 / 20 Nm | 52 rpm | 0.434 kg |

The leg figures are per kilogram of body: walking, stairs and rising ([electrical §6c](../hardware/electrical/README.md#6c-knee-torque--d-1-2026-11-21)); the trunk's are measured human strength ([§6a](../hardware/electrical/README.md#6a-trunk-lateral-bend-torque--research-2026-09-26)); the RMS is the larger of people's walking and a simulated robot's at 1.0 m/s ([§6j](../hardware/electrical/README.md#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)). A joint's moment is a weight times a lever, and the levers grow with the body, so since GEMs-v0 became 1.75 m tall these figures per kilogram are multiplied by 1.75/1.65: the walkers they come from are 1.67 m on average, and the robot's legs are as long as GEMs-v0's were at 1.65 to within 5%. The modules meet their joints at 83.7 kg and at 5% more.

**The arm modules are stronger than this version asks.** The shoulder takes 61 of 150 Nm and the elbow 28 of 130. They came from GEMs-v1's 15 kg. None of the 13 modules read is a lighter one that would do: each misses its joint's speed, torque or reducer class, or its maker gives no time for the holds below. A search for lighter modules among makers not yet read is open, and would take mass off this body.

### The basis matters as much as the number

Torque density is quoted on two incompatible bases, differing by a factor of four. **Peak torque over actuator module mass** — motor, gearbox and housing — is what module datasheets give, and what this specification uses. **Total integrated actuator mass**, counting cooling and wiring, yields 18–22 Nm/kg for the state of the art. A figure carried across from one basis to the other will size a body that cannot be built.

### Arm torque

**6 kg in one hand, arm straight and horizontal, load at the grip centre** — the posture of maximum gravitational moment. The lever is 0.69 m from the shoulder and 0.38 m from the elbow, with the hand chosen below ([kinematics](../hardware/kinematics.md#2-reach-and-segment-lengths)); abducted, 4.4 kg.

| Joint | Payload | Self-weight | Peak |
|---|---|---|---|
| Shoulder pitch | 41 | 20 | **61 Nm** |
| Shoulder roll | 30 | 20 | **50 Nm** |
| Elbow | 22 | 6 | **28 Nm** |

### Load cases

**At most 6 kg in one hand and 12 kg in two** (Plone, 2026-12-24).

**The declared loads are static objects.** Lifting, carrying or dragging a person is out of every version so far declared. Safe contact with people is not a load case and stays in: touching, steadying, walking beside.

| Case | kg | Shoulder | Elbow | Hip | Trunk pitch |
|---|---|---|---|---|---|
| One hand, arm straight and horizontal | 6 | 61 | 28 | 168 | 166 |
| Bag hanging from one hand, arm down | 6 | 20 | 6 | 168 | 166 |
| Object hugged to the chest, two hands | 12 | 38 | 18 | 180 | 177 |
| Stairs with a load held close, two hands | 12 | 29 | 12 | 180 | 177 |

All are declared but the stairs, which are proposed: climbing them with a load is not simulated.

**Why 6 kg in one hand.** A load hanging at one side bends the trunk sideways, and trunk roll's module gives 16 Nm continuously. 6 kg asks 21 Nm with the trunk upright, and 12 to 15 with the trunk leaning 9° away, which is how it is to be carried, a friction assumed for that joint included; 10 kg asked about 20 even so, before that friction was counted ([simulation](../hardware/simulation/README.md#how-it-holds-things)). Held in front in two hands, a load asks trunk roll for almost nothing.

### Hands and fine work

GEMs-v0 has to **grasp, carry, read and write** (Plone, 2026-12-24).

| Task | What it asks of the body | Figure |
|---|---|---|
| Grasp, carry | A bought hand of at least five actuated degrees of freedom, holding the loads above, walking too | **Linker Hand O6 with touch sensors** (Plone, 2026-12-24; plan D-6), below |
| Write | A pen held in the hand, its tip placed on paper with a known force | Letter size, tip error and force: open. The reducers' backlash is 10–20 arcmin in the ENCOS manual: at a lever of 0.69 m, one joint alone gives 2.0–4.0 mm at the grip, so writing needs the hand rested on the table or the backlash taken out. The hand only holds the pen; the arm moves it |
| Read | A camera that resolves the print, and the head and hand held still enough | [05.3](05-sensing.md#53-channels) |

**The hand.** One of five read, all on sale: BrainCo Revo2 Touch is the alternate; Linker Hand L6, Inspire RH56E2 and Unitree Dex5-1 were left out for their mass, their price or their load. From the [maker's manual V1.2](https://a.storyblok.com/f/298593/x/95fd9dee45/linker-hand-o6-20260409.pdf), unless said otherwise:

| | Linker Hand O6 | Against what is asked |
|---|---|---|
| Joints | 6 actuated, 5 that follow | at least 5 actuated |
| Mass, one hand | 0.37 kg, without what its touch sensors add | 0.6 kg allowed in the arm's sizing, its mount included |
| Load | 50 kg; [RobotShop](https://www.robotshop.com/products/robx-linker-hand-o6) lists 30 | 6 kg in one hand |
| Grip | 70 N; fingertips 25 N, thumb 20 N | 6 kg weighs 59 N. Held by friction alone, at an assumed coefficient of 0.5, that is 1.2 times what it takes. In simulation, closed round 32 mm handles at no more than those 70 N, it [holds and carries](../hardware/simulation/README.md#how-it-holds-things) the loads above, the stairs aside |
| Gear | worm: it holds with its motors off | the bag |
| Supply | 24–48 V | the bus reaches 50.4 V, so it needs a converter (plan E-4) |

Open: the friction between its fingers and what they hold, which is assumed; which way and how finely its touch sensors measure, and their mass ([04.6](04-shell.md#46-touch)); its life and its protection against dust and water; whether it survives a fall, since the hands meet the floor first and a worm gear does not give way; and writing, of which no example with this hand was found. On its maker's model the thumb, index and middle finger do close round a 9 mm pen, which is geometry and not writing. Its manual's 25 N at a fingertip and 70 for the whole hand do not agree on its maker's model, so the grip wants measuring.

### Static holds

A load is held as briefly as possible, and the body works low in two postures.

| Level | Posture | Held for |
|---|---|---|
| Pass through | 6 kg in one hand at full reach | **2 s at most**, then drawn in close to the body |
| Pick up, set down | the load close to the body, the trunk leaning at most 30° with 6 kg in the hands, lower than that by the knees | **10 s at most** |
| Hold | hugged, carried, standing at work | no declared limit; measured temperature ends it |
| Squat to work | both feet flat, the trunk leaning at most 30° with no load, 10° with 12 kg hugged | **at least 5 min with no load, 30 s with 12 kg** |
| Kneel to work | **on one knee, always preferred**; both only where one is not possible | no declared limit |

The times are design choices with no source. Each is held by its module on its maker's stall table; the nearest to its limit is the knee in the squat with 12 kg, 119 Nm, which the table allows for about 79 s. The tables are a bench's, not a body's under its cover.

### Motion envelope

The hardware is sized for the heaviest row. How a motion is carried out is the controller's choice.

| # | Motion | Kind | Declared | Duration | Status |
|---|---|---|---|---|---|
| 1 | Walking | commanded | **0.5 m/s sustained, up to 1.0 m/s**; cadence and step length open | 0.5 m/s for the operating endurance; 1.0 m/s for up to 10 min at a time | in simulation, 0.40 and 0.72 m/s |
| 2 | Walking backward and sideways, turning in place | commanded | open | short | not simulated |
| 3 | Stairs and slopes | commanded | open | open | torque covered; not simulated |
| 4 | Squatting, kneeling, rising from a seat and from the floor | commanded | depth open | as [Static holds](#static-holds) | a 0.30 m squat simulated; rising not |
| 5 | Balance recovery, by one recovery step | reflex | **a sudden change of velocity of 0.6 m/s forward or backward, 0.5 m/s sideways** (Plone, 2026-12-24) | momentary | in simulation, standing with empty hands: **held forward and sideways** by one step each time; **backward by one step in 13 draws of 20**, by more in the others, never falling. While walking or carrying, not simulated |
| 6 | Controlled fall, when recovery fails | reflex | knees, elbows, shoulders, hips and back protected ([04.1](04-shell.md#41-impact-padding)); fall height open | momentary | simulated forward, backward and sideways; the head still strikes forward |

Running and jumping are not in GEMs-v0. **Commanded and reflex are different kinds**: rows 1–4 can be capped, confined to a space and refused; rows 5 and 6 are not chosen, and the body must be able to do them during any other row.

**Why 0.6 m/s in row 5.** It is what one step may catch, by estimate; no source says how hard people push. Taken as an inverted pendulum with its centre of mass 0.96 m up, as in the simulation's model, and the margin the body has without a step, a foot that lands 0.3 to 0.4 s after the push must land this far away:

| Change of velocity | Forward | Backward | Sideways |
|---|---|---|---|
| 1.0 m/s, [GEMs-v1](../versions/v1/README.md)'s | 0.70–0.93 m | 0.64–0.83 m | — |
| **0.6 m/s** | 0.37–0.48 m | 0.31–0.38 m | — |
| **0.5 m/s** | — | — | 0.26–0.32 m |

The leg is 0.85 m long, and was 0.80 when the table was reckoned. The estimate leaves out the leg's own mass, the joints' speed and torque, and the time to notice the push.

**The simulated step very nearly confirms it** (2026-12-25, the body of 1.75 m, with friction in the joints and no torque sensors). In twenty draws of the errors to each side one step was enough 19 times forward, 19 backward and 20 to the left; the other two took a second, and none fell. The step is 0.47 to 0.54 m forward, 0.37 to 0.55 backward and 0.42 to 0.45 sideways, on the floor 0.26 to 0.43 s after the push began. On the 1.65 m body it had been 13 of 20 backward. There is little beyond: at 0.7 m/s forward that body took two or three steps, and one run of four fell. The knee turns at up to 84 rpm forward and sideways, and 93 in the draw that took a second step backward, against the 89.8 its module is held to and the 104.6 it can give. The 89.8 needs a pack above 35 V. The [simulation's page](../hardware/simulation/README.md#how-it-catches-itself) has the rest.

What the simulation did, and what it rests on, is in [`hardware/simulation/`](../hardware/simulation/README.md).

## 2.7 Peak power is limited by the source, not the actuators

The cell gives 1C continuously and 3C for 30 s: from this pack **1.9 kW and 5.8 kW**. At the 3–5 kW/kg their class is quoted at, the modules could take 108–180 kW. So the battery sets the body's peak power, and every claim about fast motion falls in that region. The fastest walk simulated took 1.0 kW at the joints at its peak, losses not counted.

## 2.8 Hard constraints

Function, endurance and stature draw on one budget and **cannot all be maximised**: function raises `m_ext`, multiplied by `γ`; endurance raises `f_bat`, and `γ` diverges at `t_max`; stature raises mass by the cube. A version that raises one of them has to close the loop again.

**Operating point: `⟦CTRL⟧`.**
