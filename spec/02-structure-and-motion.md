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

`γ` reads directly as **the mass price of each kilogram of function**. For GEMs-v0 it is **2.9**: 1 kg added to the hands costs 2.9 kg of body. This is what every later version pays when it raises the specification, and why this one starts low.

## 2.2 The four coefficients

| Coefficient | GEMs-v0 | Status |
|---|---|---|
| `f_str` — structure | 0.30, of a range ~0.25–0.35 | `⟦IMPL⟧` — material and safety factor; no structure is designed |
| `f_act` — actuators | **0.297** for legs and trunk, the part that scales; the arms, wrists and neck are **8.8 kg** of non-scaling mass | Derived: the mass of the bought module at each joint ([2.6](#26-actuation-and-manipulation)) |
| `p` — specific power | **12 W/kg** in motion | An estimate, decided 2026-11-24. Commercial humanoids draw 300–1500 W walking *(sourced)*; the walking losses computed for GEMs come to about 7–9 W/kg, and 12–15 on a simulated robot's gait at 1.0 m/s ([electrical §6m](../hardware/electrical/README.md#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24)) |
| `e` — battery density | **395 Wh/kg** | A catalogue cell, Amprius SA03, 40.26 Wh over 102 g ([03.1](03-energy.md#31-source)) |

Modules come in steps. While the set of 2.6 still holds, a kilogram added to the body's function costs only 1.6 kg of body, since no module has to grow; the set holds up to 95.6 kg, and keeps its 5% margin up to 91.0. Past that, the price is `γ`.

## 2.3 The endurance ceiling

Setting `Σf = 1` and solving for `t`:

```
t_max  =  (1 − f_str − f_act) · e / p
```

With `f_act` its scaling part, `f_str` 0.30 and the cell of 2.2, no free-running body on this set of modules exists beyond **13.3 h** at 12 W/kg. The price is steep well before:

| `p` \ `t` | 2 h | 4 h | 6 h | 8 h |
|---|---|---|---|---|
| **12 W/kg** | 2.9 | 3.5 | 4.5 | 6.2 |
| 15 W/kg | 3.1 | 4.0 | 5.7 | 10.1 |

*`γ`, the kilograms of body each kilogram of function costs.* GEMs-v0 stands at the left end: 2.07 h. Longer endurance is `⟦CTRL⟧`, within this ceiling.

## 2.4 Protection

GEMs-v0 is protected against **its own falls and everyday knocks**, and nothing else: certified impact protectors where a fall lands, foam at pinch points, and a 1.8 mm plastic cover ([04](04-shell.md)). It is not protected against blades, bullets or fire; armour is what [GEMs-v1](../versions/v1/README.md) raises.

## 2.5 Mass envelope

| Part | Mass |
|---|---|
| Structure, 30% of the body | 23.4 kg |
| Joint modules, 31 | 31.9 kg |
| Fixed mass: compute, sensors, hands, padding, fans, harness | 15.3 kg |
| Pack, 48 cells | 4.9 kg |
| Plastic cover | 2.5 kg |
| **Body** | **77.9 kg** |

It was 83.7 kg until 2026-12-25, when the slimmer arm and wrist modules of the frame ([plan D-23](../plan/PLAN.md#3-decisions-that-block-everything-else)) took off 4.0 kg, and the structure's share of it 1.7.

**The structure's share is a guess that height makes harder to keep.** 30% gave 24.9 kg at 1.65 m and gives 23.4 now, though the bones are longer. Were the structure to grow with the square of the height instead, it would be 27.8 kg and the body 82.4: the pack would then run it 1.95 h, and every module would still do. The structure is to stay near 25 kg when it is drawn, and the whole body near 85 at most (Plone, 2026-12-25, set when the body was reckoned at 83.7 kg; [plan D-22](../plan/PLAN.md#3-decisions-that-block-everything-else)).

**The fixed mass is an allowance.** It is listed part by part in [`body.py`](../hardware/simulation/body.py); about 10.0 kg of it rests on no part's figure — the joint locks, the harness, the foam, the boards, the ducts — so whether 15.3 kg is enough is not shown ([BOM](../hardware/bom/README.md#the-fixed-mass-bottom-up-2026-11-23)).

**Cross-check.** A real 1.2 m, 35 kg, 25-DOF humanoid scaled by the cube of height, `(1.75/1.2)³ = 3.10`, gives **~109 kg** at 1.75 m: above GEMs-v0's 77.9, by a road that assumes everything grows with the height, structure and modules too.

## 2.6 Actuation and manipulation

**Every actuator is bought** ([`CLAUDE.md`](../CLAUDE.md) §2), electric, and declared at its joint from its maker's sheet. None has been tested here. **TM.**

| Joint | Peak asked | RMS walking | Module | Peak / continuous | Speed at 48 V | Mass |
|---|---|---|---|---|---|---|
| Hip pitch ×2 | 146 Nm | 68 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Hip roll ×2 | 102 Nm | 66 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Hip yaw ×2 | 51 Nm | 15 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Knee ×2 | 146 Nm | 61 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Ankle pitch ×2 | 116 Nm | 63 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Ankle roll ×2 | 45 Nm | 15 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Trunk pitch | 144 Nm | 10 Nm | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 123 rpm | 2.211 kg |
| Trunk roll | 79 Nm | 12 Nm | SEmotor SEAF70A16NG02 | 104 / 16 Nm | 175 rpm | 0.80 kg |
| Trunk yaw | 61 Nm | 19 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Shoulder pitch ×2 | 53 Nm | — | ENCOS EC-A10020-P1-12 | 150 / 50 Nm | 140 rpm | 1.373 kg |
| Shoulder roll, yaw ×2 | 43, 30 Nm | — | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Elbow ×2 | 28 Nm | — | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 117 rpm | 0.485 kg |
| Wrist yaw, roll ×2 | 20 Nm | — | ENCOS EC-A4310-P2-36 | 36 / 12 Nm | 89 rpm, its sheet at 24 V | 0.382 kg |
| Wrist pitch ×2 | 20 Nm | — | DAMIAO DM-J4340-2EC | 27 / 9 Nm | 100 rpm, unloaded | 0.362 kg |
| Neck ×2 | 15 Nm | — | ENCOS EC-A3814-H14-107 | 60 / 20 Nm | 52 rpm | 0.434 kg |

The leg figures are per kilogram of body: walking, stairs and rising ([electrical §6c](../hardware/electrical/README.md#6c-knee-torque--d-1-2026-11-21)); the trunk's are measured human strength ([§6a](../hardware/electrical/README.md#6a-trunk-lateral-bend-torque--research-2026-09-26)); the RMS is the larger of people's walking and a simulated robot's at 1.0 m/s ([§6j](../hardware/electrical/README.md#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)). A joint's moment is a weight times a lever, and the levers grow with the body, so since GEMs-v0 became 1.75 m tall these figures per kilogram are multiplied by 1.75/1.65: the walkers they come from are 1.67 m on average, and the robot's legs are as long as GEMs-v0's were at 1.65 to within 5%. The modules meet their joints at 77.9 kg and at 5% more.

**The arm modules are slimmer since 2026-12-25** (Plone, [plan D-23](../plan/PLAN.md#3-decisions-that-block-everything-else)), so that the arm fits the concept's outline; until then they were GEMs-v1's, sized for 15 kg. Their reducers are 36:1, over the 15:1 set for an arm a person can push back; they are allowed because the motor's inertia felt at the joint, 0.032 kg·m², is below the 0.070 of the shoulder pitch module ([electrical §6k](../hardware/electrical/README.md#6k-static-holds--d-2-2026-11-24)). ENCOS's wrist module turns with 10 arcmin of play, 0.3 mm at the grip.

**The wrist is slimmer still since the same day** (Plone): wrist pitch has DAMIAO's DM-J4340-2EC, 7 mm shorter, and bends **60° each way**; wrist roll turns **80° each way**. They were 70 and 90, and the difference is what the cables' loops need to pass there ([the frame](../hardware/mechanical/frame/README.md#the-wrist)). In [simulation](../hardware/simulation/README.md) no task asks wrist pitch for more than 13 of its 27 Nm. Its maker prints no play, no losses, no rating of its bearing, and 24 to 48 V of supply, where a full pack stands at 50.4: open.

**Limitations of this body: how far its cables let the trunk and the shoulders go** (Plone, 2026-12-26). Past these angles a part meets the cables, or the cables a part; the second and the third are narrower than the travel the joints are declared with, so the limits of single joints do not show them:

- **Trunk yaw turns 80° each way**, 90 before: beyond, the frame cuts into the [cables of the waist](../hardware/mechanical/frame/README.md#the-waists-cables).
- **Bent forward more than 45°, the trunk leans left no further than 15°**, 20 otherwise: beyond, hip roll's lock comes up into the same cables.
- **Shoulder roll goes 6° inward and 170° outward**: beyond, [the arm's cables](../hardware/mechanical/frame/README.md#the-arms-cables) meet the router, the waist's cables or a cable guide.

**A limitation of this body: its arms can reach the cables round its own waist** (Plone, 2026-12-27). Within the travel each joint has by itself, an elbow, a forearm, a wrist or a hand can press into the [waist's cables](../hardware/mechanical/frame/README.md#the-waists-cables), though no other part of the body stops it, and the limits of single joints do not show it:

- **An elbow**, up to 18 mm, where an upper arm beside or behind the body goes inward of straight down, or where the trunk leans back more than 15° and is turned more than 45° with an upper arm less than 8° outward. Outside these postures no elbow was found to reach them.
- **A forearm, a wrist or a hand**, up to 25 mm, with the upper arm drawn back, the elbow bent 110 to 138° and the forearm turned 7 to 24° inward, even with the upper arm 25° outward, the most tried. The ranges come from postures taken at random, so their edges may lie a little wider.

The waist with its cables, clamps and cover is therefore to be read as one solid part of the body, turning and bending with the trunk.

**What it costs at the elbow.** 12 kg on level forearms asked each elbow 28 to 29 Nm in [simulation](../hardware/simulation/README.md#how-it-holds-things), above the module's 25 Nm continuous. So **a load in two hands that has to be up is held with the forearms raised about 50° and the hands level under it**, before the chest (Plone, 2026-12-25): the elbow then holds 19 to 22 Nm, 28 cm from the load. The load itself comes no nearer the body: the crate simulated, 24 cm deep, already stood close to the chest. It is held 0.40 m ahead of the shoulders, not the 0.30 of the load case below, and shoulder pitch gives 31 to 33 Nm of 50 for it, trunk pitch 65 to 84 of 100. The former elbow module had 40 Nm. It is a posture for a minute or two, over an obstacle or onto a table (Plone, 2026-12-26); by our own reckoning the elbow bears it for 4 to 6 minutes in air at 30 to 35 °C. **Open**: what a crate held so high hides from the cameras.

**The everyday way to carry is low** (Plone, 2026-12-26), as people do: a bag in each hand with the arms hanging, or a box before the thighs with the arms nearly straight, 28° forward, the elbows bent 30°. In [simulation](../hardware/simulation/README.md#carried-low) two bags of 6 kg ask the elbow 4 to 5 Nm RMS and shoulder roll 12 to 13, both of 25, with the trunk upright; a box of 12 kg asks the elbow 11 to 14 of 25, shoulder pitch 24 to 26 of 50 and trunk pitch 53 to 58 of 100. **Open**: the thighs strike the box as they swing, at up to 380 N, so it does not yet rest against the body, and the gait that spares it is the controller's; how long the hands hold, which their maker does not say; hip pitch's and the knee's heat with 12 kg in warm air ([electrical §6p](../hardware/electrical/README.md#6p-gems-v0s-heat-and-its-fans--d-18-2026-12-25)). One bag of 12 kg would have to hang from both hands, 6 kg being the most for one, and was not tried.

### The basis matters as much as the number

Torque density is quoted on two incompatible bases, differing by a factor of four. **Peak torque over actuator module mass** — motor, gearbox and housing — is what module datasheets give, and what this specification uses. **Total integrated actuator mass**, counting cooling and wiring, yields 18–22 Nm/kg for the state of the art. A figure carried across from one basis to the other will size a body that cannot be built.

### Arm torque

**6 kg in one hand, arm straight and horizontal, load at the grip centre** — the posture of maximum gravitational moment. The lever is 0.64 m from the shoulder and 0.38 m from the elbow, with the hand chosen below ([kinematics](../hardware/kinematics.md#2-reach-and-segment-lengths)); abducted, 4.4 kg.

| Joint | Payload | Self-weight | Peak |
|---|---|---|---|
| Shoulder pitch | 38 | 15 | **53 Nm** |
| Shoulder roll | 28 | 15 | **43 Nm** |
| Elbow | 22 | 6 | **28 Nm** |

### Load cases

**At most 6 kg in one hand and 12 kg in two** (Plone, 2026-12-24).

**The declared loads are static objects.** Lifting, carrying or dragging a person is out of every version so far declared. Safe contact with people is not a load case and stays in: touching, steadying, walking beside.

| Case | kg | Shoulder | Elbow | Hip | Trunk pitch |
|---|---|---|---|---|---|
| One hand, arm straight and horizontal | 6 | 53 | 28 | 158 | 155 |
| Bag hanging from one hand, arm down | 6 | 15 | 6 | 158 | 155 |
| Object hugged to the chest, two hands | 12 | 33 | 18 | 169 | 166 |
| Stairs with a load held close, two hands | 12 | 24 | 12 | 169 | 166 |

All are declared but the stairs, which are proposed: climbing them with a load is not simulated.

**Why 6 kg in one hand.** A load hanging at one side bends the trunk sideways, and trunk roll's module gives 16 Nm continuously. 6 kg asks 24 Nm with the trunk upright, and 4 on the mean with the trunk leaning 9° away, which is how it is to be carried; walking so, 9 RMS ([simulation](../hardware/simulation/README.md#how-it-holds-things)). The limit was set on the body before D-23, whose trunk asked 12 to 15 there. 10 kg at the same lean still asks 17, over the 16, so the limit stands. Held in front in two hands, a load asks trunk roll for almost nothing.

### Hands and fine work

GEMs-v0 has to **grasp, carry, read and write** (Plone, 2026-12-24).

| Task | What it asks of the body | Figure |
|---|---|---|
| Grasp, carry | A bought hand of at least five actuated degrees of freedom, holding the loads above, walking too | **Linker Hand O6 with touch sensors** (Plone, 2026-12-24; plan D-6), below |
| Write | A pen held in the hand, its tip placed on paper with a known force | Letter size, tip error and force: open. The reducers' backlash is 10–20 arcmin in the ENCOS manual: at a lever of 0.64 m, one joint alone gives 1.9–3.7 mm at the grip, so writing needs the hand rested on the table or the backlash taken out. The hand only holds the pen; the arm moves it |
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
| Raised | 12 kg before the chest, forearms raised | **1 to 2 min** (Plone, 2026-12-26) |
| Hold | carried low, a bag in each hand or a box before the thighs; standing at work | no declared limit; measured temperature ends it |
| Squat to work | both feet flat, the trunk leaning at most 30° with no load, 10° with 12 kg hugged | **at least 5 min with no load, 30 s with 12 kg** |
| Kneel to work | **on one knee, always preferred**; both only where one is not possible | no declared limit |

The times are design choices with no source. Each is held by its module on its maker's stall table: the lift asks shoulder yaw 30 Nm for 10 s, which the table allows for 95 s, and the elbow 28 Nm, 132 s; the squat with 12 kg asks the knee 110 Nm for 30 s, 152 s. The 2 s at full reach ask shoulder roll 43 Nm, beyond the end of its module's table, though within its peak of 75. The tables are a bench's, not a body's under its cover.

### Motion envelope

The hardware is sized for the heaviest row. How a motion is carried out is the controller's choice.

| # | Motion | Kind | Declared | Duration | Status |
|---|---|---|---|---|---|
| 1 | Walking | commanded | **0.5 m/s sustained, up to 0.7 m/s**; steps to 0.40 m, up to 120 a minute | 0.5 m/s for the operating endurance; 0.7 m/s for up to 10 min at a time | in simulation, 0.40 m/s, and 0.71 in six draws of six |
| 2 | Walking backward and sideways, turning in place | commanded | up to 0.3 m/s; turning up to 45° a second | short | not simulated |
| 3 | Stairs and slopes | commanded | risers up to 180 mm, one stair at a time with both feet brought onto it, a hand on the rail; slopes up to 5° | open | torque covered; not simulated |
| 4 | Squatting, kneeling, rising from a seat and from the floor | commanded | the hips lowered by up to 0.30 m in a squat | as [Static holds](#static-holds) | the 0.30 m squat simulated; rising not |
| 5 | Balance recovery, by one recovery step | reflex | **a sudden change of velocity of 0.6 m/s forward or backward, 0.5 m/s sideways** (Plone, 2026-12-24) | momentary | in simulation, standing with empty hands, by one step: **forward in 50 draws of 60, sideways in 56, backward in 50; not met every time.** It fell in 4, none and 4. Backward it holds 0.5 m/s. While walking or carrying, not simulated |
| 6 | Controlled fall, when recovery fails | reflex | knees, elbows, shoulders, hips and back protected ([04.1](04-shell.md#41-impact-padding)); from its own standing height onto a level floor, not down stairs or from a step | momentary | simulated forward, backward and sideways, sixty draws each: the head is spared in every fall forward, touches the floor at up to 0.14 m/s in 6 backward, and strikes at 1.2 m/s in 1 sideways |

**The level is that of ordinary activity** (Plone, 2026-12-26): walking about, squatting moderately, light work. Nothing of high intensity is asked of GEMs-v0, nor would its parts carry it. Running and jumping are not in it. The figures of rows 1 to 4 and the fall's height were set at that level (Plone, 2026-12-26). The top speed, the steps and the squat are what the simulation has done; the others are design choices with no source, still to be simulated. The top was 1.0 m/s before, which no tabled run of the simulation reached; the modules stay sized to walking at 1.0. With a hand on the rail, no load is carried in both hands on stairs until climbing with one is simulated. **Commanded and reflex are different kinds**: rows 1–4 can be capped, confined to a space and refused; rows 5 and 6 are not chosen, and the body must be able to do them during any other row.

**Why 0.6 m/s in row 5.** It is what one step may catch, by estimate; no source says how hard people push. Taken as an inverted pendulum with its centre of mass 0.96 m up, as in the simulation's model of the body before D-23, and the margin the body has without a step, a foot that lands 0.3 to 0.4 s after the push must land this far away:

| Change of velocity | Forward | Backward | Sideways |
|---|---|---|---|
| 1.0 m/s, [GEMs-v1](../versions/v1/README.md)'s | 0.70–0.93 m | 0.64–0.83 m | — |
| **0.6 m/s** | 0.37–0.48 m | 0.31–0.38 m | — |
| **0.5 m/s** | — | — | 0.26–0.32 m |

The leg is 0.85 m long, and was 0.80 when the table was reckoned. The estimate leaves out the leg's own mass, the joints' speed and torque, and the time to notice the push.

**The simulated step does not confirm it for the body of D-23** (2026-12-25). In sixty draws of the errors to each side one step was enough 50 times forward, 56 to the left and 50 backward; the body fell in four, none and four, and in nearly all the rest took more steps. The step is 0.39 to 0.50 m forward, 0.44 to 0.60 backward and 0.43 to 0.45 sideways, on the floor 0.30 to 0.44 s after the push began. The body before it, as tall, with its foot evenly about the ankle, did 19, 19 and 20 of 20 and never fell. The foot reaches 85 mm behind the ankle and 166 ahead (Plone, 2026-12-25, [plan D-23](../plan/PLAN.md#3-decisions-that-block-everything-else)); with the 56 mm first drawn, one step was enough backward only twice in 20 ([the heel](../hardware/mechanical/frame/README.md#the-heel)). Backward 0.5 m/s is held by one step in six draws of six. The knee turns at up to 104 rpm backward, just inside the 104.6 its module gives at 40.8 V, and above the 89.8 it was sized to, which need a pack above 35 V. **Open**: whether the figure is to change, or a better controller does it every time. The [simulation's page](../hardware/simulation/README.md#how-it-catches-itself) has the rest.

What the simulation did, and what it rests on, is in [`hardware/simulation/`](../hardware/simulation/README.md).

## 2.7 Peak power is limited by the source, not the actuators

The cell gives 1C continuously and 3C for 30 s: from this pack **1.9 kW and 5.8 kW**. At the 3–5 kW/kg their class is quoted at, the modules could take 96–160 kW. So the battery sets the body's peak power, and every claim about fast motion falls in that region. The fastest walk simulated took 0.7 kW at the joints at its peak, losses not counted.

## 2.8 Hard constraints

Function, endurance and stature draw on one budget and **cannot all be maximised**: function raises `m_ext`, multiplied by `γ`; endurance raises `f_bat`, and `γ` diverges at `t_max`; stature raises mass by the cube. A version that raises one of them has to close the loop again.

**Operating point: `⟦CTRL⟧`.**
