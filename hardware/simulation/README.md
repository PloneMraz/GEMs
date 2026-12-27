# GEMs-v0 in simulation

GEMs-v0, the root [version](../../versions/README.md) of the body, declared in one file and run through its tasks in a simulated world. What it must do is in [`spec/`](../../spec/README.md); this page says what of that the simulation shows, and on what assumptions. Until 2026-12-24 this was called the simulation prototype.

[![GEMs-v0 running its tasks in simulation](media/gems-v0.webp)](media/gems-v0.webm)

*Simulation. The [film](media/gems-v0.webm) shows the first sixteen tasks on an earlier body, 1.65 m tall, with a trunk of three segments, before the joints had friction and torque an error of 10%. The dark drums are the bought joint modules at their places; the coloured shapes are the simulation's segments, not a design of the outer form.*

> [!IMPORTANT] **This is a paper design.** Nothing here has been built. A task done in this simulation says that the body, as declared, can do it with sensors as good as assumed here and a controller that knows its declared masses. It does not say that a built one would.

## What it has to do, and does so far

Moving, interacting and a few basic activities ([spec 01](../../spec/01-architecture.md#application-frame)). The four activities below are Plone's examples of basic work (2026-12-24), not a closed list.

| It has to | Now, in simulation | Still missing |
|---|---|---|
| **Move** | Stands, squats, takes a push, catches itself by a step most of the time, walks at 0.40 and 0.71 m/s, falls and ends lying still | **Catching itself by one step every time**; catching itself while walking or carrying, turning, stairs, rising from the floor |
| **Interact** | Takes a push; senses its joints, its chest's motion and its soles | Sight, hearing, speech, touch at the hands: none is in the model |
| **Grasp** | Closes the fingers of its [Linker Hand O6](../../spec/02-structure-and-motion.md#hands-and-fine-work) round a handle and [holds it by them alone](#how-it-holds-things) | Reaching for a thing and picking it up: the handle is put in the open hand. Anything without a handle. Feeling what it holds |
| **Carry** | Its most, [6 kg in one hand and 12 in two](../../spec/02-structure-and-motion.md#load-cases): lifts 6 kg to arm's length; walks at 0.40 m/s with a 6 kg bag in one hand, or in each; walks with a 12 kg box [held low](#carried-low); squats, and walks, with a 12 kg crate raised in both | Catching itself with a load; setting it down |
| **Read** | No: the model has no camera | A camera and lens that resolve print at reading distance, light, and holding the page or the gaze still. The body brings the image; the Main Controller reads it |
| **Write** | No | Holding a pen, the pen's force on the paper, and how finely the arm places its tip, the modules' backlash included |

No figure is set yet for reading and writing: size of print, distance, size of letters, error of the pen's tip.

## What it is made of

1.75 m and 77.9 kg: structure 23.4, joint modules 31.9, fixed mass 15.3, pack 4.9, cover 2.5, as [spec 02.5](../../spec/02-structure-and-motion.md#25-mass-envelope) states them. The modules are those of [spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation). They hold every check of [`actuator_sizing.py`](../electrical/actuator_sizing.py) with this version's demands, and still hold at 5% over the body's mass. How it differs from GEMs-v1 is in [that version's page](../../versions/v1/README.md).

The hip and its [bearings](../mechanical/modules/README.md#bearings-2026-12-24), with what is open there, are the same in both versions. The hip's limits in the model are the declared ones, 120° of flexion and 50 of extension; no task or fall went past 99 and 26, before the joints had friction.

## Files

| File | Contents |
|---|---|
| [`body.py`](body.py) | The body: the masses and modules that [`actuator_sizing.py`](../electrical/actuator_sizing.py) and [`gems_budget.py`](../../scripts/gems_budget.py) declare for GEMs-v0, placed where the [frame](../mechanical/frame/README.md) puts them, with its contacts. Generates the model and audits it. Standard library only |
| [`gems-v0.xml`](gems-v0.xml) | Generated MuJoCo model. Do not hand-edit |
| [`senses.py`](senses.py) | The sensors with their errors, and the estimate of the body's motion made from them |
| [`hands.py`](hands.py) | The hands: their motors and gears, what they hold, and one hand by itself on a bar. Needs `mujoco`, `numpy` |
| [`hand/`](hand/README.md) | The hand's model, its maker's, under Apache-2.0 |
| [`simulate.py`](simulate.py) | The tasks and the controller that drives them. Needs `mujoco`, `numpy`, `scipy` |
| [`locks.py`](locks.py) | Which joints need a lock for the body to stay on one knee with its motors off. Needs `mujoco`, `numpy`, `scipy` |
| [`results.csv`](results.csv) | Generated: per task and joint, the peak and RMS torque and the speed, against the module's |
| [`falls.csv`](falls.csv) | Generated: how fast head, trunk and hands met the floor, bracing and with dead motors |
| [`media/`](media/) | The film, and a still from it |

```bash
python3 hardware/simulation/body.py --check      # audit the declaration and the model
python3 hardware/simulation/simulate.py               # run every task, a few minutes
python3 hardware/simulation/simulate.py walk          # run one
python3 hardware/simulation/hands.py                  # what one hand holds
python3 hardware/simulation/locks.py                  # which joints need a lock, a minute
```

## What it does

**The body is that of the [frame](../mechanical/frame/README.md) since 2026-12-25** ([plan D-23](../../plan/PLAN.md#3-decisions-that-block-everything-else)): 1.75 m, one waist joint, slimmer arms, the foot forward of the ankle, 85 mm behind it and 166 ahead (Plone, the same day; [why](../mechanical/frame/README.md#the-heel)), 12 cells in each thigh. This section's first table, `results.csv`, `falls.csv`, the falls' first table, the recovery steps' table and the locks are of that body. The controller is the one tuned for 1.65 m; only where the feet land and the postures for falling and kneeling were set again. **What is said to be from sweeps, from other draws or before the joints had friction is of earlier bodies, and so is the film.**

In the tabled run fourteen of the fifteen tasks are done, **the step forward is not**, taking two, and all three falls end lying still (MuJoCo 4.0.1, 2026-12-26: run again after moved fans, the current sensor in the chest and trunk yaw's limit of 80° had changed the model; every task ended as the day before, and no figure of the table moved by more than 4 points; the last two of the fifteen were added after that, and the others came out the same to the last digit; on 2026-12-27, after the relays and the computers' boxes had moved in the model by their makers' sizes, all of them were run again: every one was done, the step forward too, in one step, and nothing passed a module's peak; the same day the charging relay moved into the chest, 45 g, and of all of them, run once more, only the step forward was not done, for it took two; and once more after the contactor and the pre-charge resistor were drawn at their true shapes, with the same outcome. The [three bars in the pelvis](../mechanical/frame/README.md#the-pelvis-three-bars), added after that, about 0.15 kg with their leads, are not in the model, and a run with them drawn gave the same to the last digit. Those runs are not the table's: what one step does [differs from draw to draw](#how-it-catches-itself)). The three right-hand columns are the joint that came nearest its module's limit. A task fails if the body falls, if any joint turns faster than its module can at 40.8 V, or if anything but a sole touches something, the hand and what it holds aside, and the thighs that strike a box held low. One with a load also fails if the handle moves 20 mm in the hand. The three that ask for a recovery step fail if it takes more than one.

| Task | Peak torque | RMS over continuous torque | Speed |
|---|---|---|---|
| Stand still | knee 14% | knee 36% | — |
| 6 kg in one hand, raised to arm's length, held, lowered | elbow 40% | trunk roll 79% | wrist yaw 22% |
| Squat 0.30 m with a 12 kg crate, and up | elbow 33% | elbow 84% | knee 9% |
| Standing, 200 N forward on the chest for 0.1 s | ankle pitch 28% | knee 34% | neck pitch 21% |
| Standing, 250 N sideways for 0.1 s | ankle roll 44% | trunk roll 46% | ankle roll 29% |
| Standing, a sudden 0.6 m/s forward: **not done, it took two steps** | hip roll 71% | ankle roll 44% | neck pitch 69% |
| Standing, a sudden 0.6 m/s backward | **hip pitch, hip yaw 100%** | hip pitch 78% | hip yaw 94% |
| Standing, a sudden 0.5 m/s sideways | **hip pitch 100%** | trunk roll 82% | trunk yaw 95% |
| Walk 16 steps at 0.40 m/s, stop | ankle roll 58% | knee 55% | knee 36% |
| The same walk, 80 N sideways for 0.1 s | hip yaw 63% | knee 55% | knee 39% |
| Walk 16 steps at 0.71 m/s, stop | hip yaw 93% | hip pitch 77% | knee 64% |
| Walk at 0.40 m/s, a 6 kg bag in the left hand | ankle roll 59% | knee 60% | knee 36% |
| Walk at 0.39 m/s, a 12 kg crate in both hands, raised | ankle roll 63% | elbow 87% | knee 33% |
| Walk at 0.41 m/s, a 6 kg bag in each hand | ankle roll 64% | knee 64% | knee 38% |
| Walk at 0.38 m/s, a 12 kg box held low | ankle roll 63% | hip pitch 62% | knee 31% |

**The limits the [waist's cables](../mechanical/frame/README.md#the-waists-cables) set are not met** in any of the eighteen: trunk yaw turns at most 22° of its 80, and bent forward beyond 45°, which only the falls backward and sideways do, the trunk leans left at most 5° of the 15 allowed there. That is one draw each.

**The crate is held with the forearms raised** since 2026-12-25 (Plone), a posture for a minute or two since the day after; [carrying is done low](#carried-low). On level forearms it asked the elbow 28.3 to 28.6 Nm RMS of the 25 it can give without end; [now 19 to 22](#how-it-holds-things).

**Modelled since 2026-12-24 with what the chosen parts bring**: friction in every joint, torque off by up to 10% since no joint measures it ([below](#what-it-senses)), the force sensors in the feet and an allowance for the fourteen joint locks, 0.24 kg at each large module and 0.05 at each small one, 2.4 in all. Since the locks, the inertial unit and the feet's sensors have [their places in the frame](../mechanical/frame/README.md#the-parts-placed-last), they weigh there in the simulation too, and so do the calves' two fans; the router is where it was turned to on the same day, and trunk roll stops at 20°; this section's first table, the recovery steps, the falls' first table and the locks were run again on that body, the six draws of the other tasks were not. The same was run once more with the slimmer [wrist](../mechanical/frame/README.md#the-wrist), DAMIAO's module at wrist pitch and 60° and 80° of travel, the locks too. That module's losses and inertia are not published; it has the EC-A4310's.

The errors of the sensors, the masses, the torques and the friction are drawn from a seed. `results.csv` is one draw. The three that ask for a recovery step were run with sixty draws and are [not all done](#how-it-catches-itself). Fast walking, the squat and the walk with the crate were done in six draws of six, the walks with two bags and with the box in eight of eight, the other tasks in three of three. On the foot as first drawn for this body, 56 mm behind the ankle, fast walking fell in three of six.

**Where it stops without a step**, from sweeps of 2026-12-24 on the 1.65 m body, not in `results.csv`. Each push lasts 0.1 s, on the chest:

| | Held in every draw | Held in some | Never held |
|---|---|---|---|
| Standing, forward (3 draws) | 225 N | — | 250 N |
| Standing, backward (3 draws) | 325 N, the most tried | — | — |
| Standing, to the left (3 draws) | 250 N | 300 N, 2 of 3 | 325 N |
| Walking at 0.40 m/s (3 draws) | 80 N to either side | 120 N: 2 of 3 to the left, 1 of 3 to the right | — |

- These limits are 0.27 m/s forward, 0.39 backward and 0.30 sideways as sudden changes of velocity. Pushed harder while it stands, it [steps](#how-it-catches-itself). While it walks it does not: it only places its next step further, and at 120 N it falls when that is not enough.
- **Delay.** From a reading to its torque takes 4 ms here. In one draw, before the joints had friction, standing against 200 N, walking and fast walking were all done at 10 ms, the reflex deadline of [`firmware/`](../../firmware/ARCHITECTURE.md); at 13, fast walking fell, and the other two were still done.
- Steps of 0.50 m at 0.6 s, tried before the sensors were modelled, turn the knee past its module's speed.

**Hip yaw is what fast walking runs short of.** Without arm swing, steps of 0.40 m at 0.6 s take the whole 75 Nm of its module, and longer ones fall; swinging the arms against the legs brings them back. Steps of 0.40 m at 0.5 s, with the arms swinging, reach 84 to 96% of the 75 Nm for a moment. This is this controller's gait, with flat feet and the pelvis held square, so it is a reason to look again and not a finding against the module.

## What it senses

The controller reads the sensors and nothing else of the simulated world. The body's own picture of itself is the declared one, while in the world every link weighs up to 5% more or less, with its centre up to 5 mm off, and every module gives up to 10% more or less than it was asked, since [no joint has a torque sensor](../../spec/05-sensing.md#55-proprioception-is-mandatory). The inertial unit and the force sensors in the feet were chosen on 2026-12-24 ([spec 05.3](../../spec/05-sensing.md#53-channels)); the figures below are still those of comparable parts, or assumptions, and none is better than what the makers of the chosen parts state, where they state one. The feet carry the sensors' 0.19 kg each.

| Reading, every 1 ms | Error | Where it comes from |
|---|---|---|
| Joint angle, 31 | fixed, within ±0.1°; noise 0.01° | ENCOS manual V3.13: position error under 0.1°, limited by the encoder. The noise is assumed |
| Joint speed, 31 | noise 0.02 rad/s | Assumed |
| Turning rate, in the chest | 0.014 °/s/√Hz; fixed, within ±1 °/s, averaged out over 1 s of standing held still | [Bosch BMI088 flyer](https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmi088-fl000.pdf). [Xsens' MTi-630](https://www.xsens.com/hubfs/MTi%20product%20leaflet_07022025_MTi-630.pdf), the chosen unit, has half the noise |
| Acceleration, in the chest | 230 µg/√Hz; fixed, within what tilts level by 0.2° on each axis | Noise from the same flyer, the worse of Bosch's two figures (its product page has 175); 0.2° is the roll and pitch accuracy of the MTi-630 |
| Force under each sole | up to 5% in scale; noise 5 N | Assumed. The chosen sensor, SRI's M3564F, states 1% nonlinearity and hysteresis and 3% crosstalk; its board resolves 1/5000 of the range, 1 N |
| Delay | 4 ms: 1 to acquire, 2 for the balance loop, 1 for the drive | The first two from [`firmware/`](../../firmware/ARCHITECTURE.md); the drive's is assumed |

A Kalman filter carries the chest's motion on the inertial unit and corrects it by the feet that stand, after [Bloesch et al., RSS 2012](https://www.roboticsproceedings.org/rss08/p03.pdf). In the tabled run tilt stays within 0.4° of the truth in every task with neither a fall nor a recovery step, and the speed of the pelvis within 0.14 m/s; in the recovery steps they are off by up to 1.0° and, for a moment as a foot lands, 0.59 m/s. Where the body is on the floor drifts, as it must without eyes: up to 67 mm after 4.2 m, and 93 mm after the two steps of the one forward.

**Friction in the joints.** Each reducer keeps some of its module's torque: 1.1 to 10.7 Nm by module, [read out of ENCOS's tables](../electrical/README.md#6o-torque-from-the-motors-current--d-17-2026-12-24), and 4.7 assumed at trunk roll, of which nothing is known. In the world each joint loses half as much or half again as that, by chance. The controller gives back half of the declared loss, the way the joint turns.

- **Giving back too much is worse than too little.** At 80%, a wrist whose loss happened to be half the declared one trembled at up to 32 rpm while the body stood still, and no task failed for it. So the controller gives back no more than the least a joint may lose. Were each module's loss measured, it could give back more, and that is why the spec asks for a [calibration](../../spec/05-sensing.md#55-proprioception-is-mandatory).
- **What it cost, on the 1.65 m body.** Catching itself backward, which one step did in ten draws of ten before, now takes a second in some; the rest of the tasks are done. The backward step was set to land 30 mm further out than before, the arms to move 6° wider in a recovery step, and the bag and the dumbbell to hang 3° further from the leg, since fingers and loads had touched it.

Before the joints had friction, with the gyro, the accelerometer or the sole sensors dead, or every encoder 3° off, the same walk fell.

## What it touches

Segments, module drums and held loads collide with one another and with the floor, but for parts that share a joint.

**What the contact found.** The first run with it, on 2026-12-24, showed the ankle pitch drum brushing the floor in four of the eight tasks: it stood on the ankle's axis with 4 mm under it. The same day the module moved into the calf, in both versions, and drives the ankle by a [1:1 parallelogram](../mechanical/modules/README.md#ankle-2026-12-24); in the tabled runs nothing but the soles now touches anything. The linkage is ideal in the model: no rod, no play, no friction of its own.

## How it holds things

The hands are the maker's own model of the Linker Hand O6, with its six motors to a hand and the worm gears that do not turn back. What they hold is a body by itself, which only the fingers, the palm and friction keep from falling. Before a run begins the thing is kept in place while the open hand closes on its handle, and is then let go.

The table is of the body before D-23. On this one the tabled run moved the dumbbell 4.9 mm; the bag moved 0.3 to 0.9 mm over three draws, and the crate 0.4 to 1.9 over six of each task.

| Held | How | Moved in the hand, over six draws |
|---|---|---|
| 6 kg dumbbell, raised to arm's length | one hand; the forearm turns the palm down on the way | 4.4–5.1 mm |
| 12 kg crate, squatting | both palms under its two level handles, forearms level then, raised now | 0.4–0.6 mm |
| 12 kg crate, walking | the same | 0.4–0.7 mm |
| 6 kg bag, walking | hanging in the bent fingers of one hand | 0.2–1.1 mm |

- **The forearms are raised 50° and the hands bent back to level** (Plone, 2026-12-25), so that the load stands 28 cm from the elbow and not 38. The crate, 24 cm deep, already stood close to the chest and comes no nearer; it stands higher, its handles at the height of the shoulders. The upper arms reach 26° forward so that the raised forearms clear the chest, and 15° more in the squat. Over six draws of each task the elbow gives 19 to 22 Nm RMS, shoulder pitch 31 to 33 of its 50, and trunk pitch 64 to 84 of its 100, where it gave 52 to 59 before.
- **The handles have to stay level.** With the arms spread by 8° to clear the chest, or the hands 7° out of level, the crate slid out of the hands. The wrist's 90° of turning allows no spreading of the arms with raised forearms, which is why they reach forward instead.
- **How hard it grips is the weakest figure here.** The hand's manual gives 25 N at a fingertip, and 70 for the five fingers together. In this model the first would press a bar with 312 to 492 N, so the two do not agree, and the lower is taken: 63 N round the 32 mm handles used here. A bar held so slides along itself at 79 N, 1.3 times the weight of 6 kg, and is pulled out of the bent fingers at 186, 3.2 times.
- **Friction is taken as 0.5**, between hand and handle; the maker's model has 4, and nothing measured was found. Before the joints had friction, at 0.4 every task was still done, but the 6 kg dumbbell slid 18 mm of the 20 allowed. At 0.3 the crate still held, while the dumbbell slid 27 mm and the bag 21, which count as dropped: 6 kg leaves little to spare in one hand.
- **A handle that stands upright is held by friction alone, and that is not enough to count on.** The crate was first given upright handles, between palms that faced each other: walking, it slid more than 20 mm in three draws of six, and at a friction of 0.4 always. A 5 kg dumbbell held with the thumb up slid 17 mm of the 20 allowed. The crate was then of 10 kg. So the palms go under the load, or the fingers hang it.
- **The thumb goes across before the hand closes.** Swung in from the side afterwards, it struck what stood beside the handle and pushed the load out of the palm.
- **A bag in one hand is limited by the trunk, not by the hand.** It bends the trunk sideways, and trunk roll's module gives 16 Nm continuously. With 10 kg, the load first tried, it was asked for 33.5 Nm upright and 20 leaning 9° away; leaning 11° the bag or the hand struck the thigh. So the most is 6 kg (Plone, 2026-12-24). On that body it asked 12.3 to 14.6 Nm RMS of the 16. On this one, whose waist and shoulders stand differently, it asks 24 upright, about 4 on the mean leaning 9°, and 7.6 to 9.1 RMS walking so; 10 kg would ask 17 on the mean, still too much. Raising 6 kg to arm's length asks 12.6. How much is left rests on a friction nobody has published.
- **Not shown:** reaching for a thing, finding it, and picking it up from a table or the floor; anything without a 32 mm handle; what the touch sensors would tell. A slow creep of the load, up to about 0.7 mm/s, is the solver's and not the hand's.

### Carried low

The everyday way to carry 12 kg (Plone, 2026-12-26), eight draws of each, all done:

| | Two bags of 6 kg, one in each hand | A 12 kg box before the thighs |
|---|---|---|
| Posture | arms hanging, spread by 14°, the trunk upright | arms 28° forward, elbows bent 30°, the hands level under handles at the box's sides |
| Speed | 0.41 m/s | 0.38 m/s |
| Moved in the hand | 0.3–0.7 mm | 1.3–6.1 mm |
| Elbow, RMS of 25 Nm | 4–5 | 11–14 |
| Shoulder | roll, 12–13 of 25 | pitch, 24–26 of 50 |
| Trunk pitch, RMS of 100 Nm | 7–10 | 53–58 |
| Trunk roll, RMS of 16 Nm | 4–9 | 5–10 |

- **Two bags balance each other**, so the trunk need not lean as it does with one. Spread by 10° or less, a bag met a leg.
- **The box does not rest against the body, the thighs strike it**: at 296 to 381 N at the most, 6 to 9% of the time. In a draft with steps of 0.20 m in place of 0.30, 0.26 m/s, it was 180 to 262. With the elbows bent 60° nothing touched, but the elbow gave 20 Nm. The solver's bodies are rigid, so the forces are rough. A gait that spares the box is the controller's work.
- **The box**, 24 cm deep, 20 high and 23 wide, is made up, and so are its handles, which run forward at its sides. With the elbows quite straight, or a single bag of 12 kg in both hands, nothing was tried.
- What it does to the modules' heat is in [electrical §6p](../electrical/README.md#6p-gems-v0s-heat-and-its-fans--d-18-2026-12-25).

## How it catches itself

[Spec 02.6](../../spec/02-structure-and-motion.md#motion-envelope) asks that one step catch a sudden change of velocity of 0.6 m/s forward or backward, or 0.5 sideways. The body steps when the point it is toppling over has left its soles by 30 mm. The foot on that side goes where the point will be when the foot lands, a little further forward or outward, reckoned again every 2 ms on the way. The arms move out from the thighs, by 40° within 0.15 s: slower than that, or less far, a finger is struck by the thigh of a leg stepping sideways. After a step forward or backward the other foot is drawn up beside the first; after one sideways the body stays standing wide.

| Sudden change of velocity, 0.1 s on the chest | Caught by one step | The others | Step | Foot down, from the push | Knee, fastest |
|---|---|---|---|---|---|
| 0.6 m/s forward | 50 of 60 | 6 by more steps, **4 fell** | 0.39–0.50 m | 0.36–0.43 s | 73 rpm, 117 in one that fell |
| 0.6 m/s backward | 50 of 60 | 5 by more steps, 1 with ankle roll faster than its module turns, **4 fell** | 0.44–0.60 m | 0.31–0.44 s | 104 rpm |
| 0.5 m/s to the left | 56 of 60 | 3 by more steps, 1 with trunk yaw faster than its module turns, none fell | 0.43–0.45 m | 0.30–0.33 s | 74 rpm |

- **The pack's limit costs nothing here.** The counts are those with [the whole body's current held to 139 A](#what-the-pack-gives); before three of the CAN bridges moved from the pelvis to the chest they were 52, 46 and 51, with it and without. How far and when the foot lands was read before that, and without it.
- **The requirement, one step every time, is not met to any side**, and this is still worse than the body before D-23, which caught itself by one step in 19, 19 and 20 of 20 and never fell. What changed since is the foot's place, the trunk with one joint, the lighter arms, and the mass.
- **The heel was the worst of it.** With 56 mm of it behind the ankle, as the foot was first drawn, one step was enough backward in 2 of 20 and the body fell in 10; Plone then moved the foot 29 mm back ([the heel](../mechanical/frame/README.md#the-heel)). On that foot forward gave 16 of 20 and sideways 15. What still fails forward and sideways has another cause, not found.
- **Twenty draws are too few to tell small changes apart.** On this foot, two bodies that differ only by some tens of grams in where the joint locks' allowance sits caught themselves backward in 17 and in 14 of the same twenty. So the table was run with sixty, and the older counts of twenty, here and on [the heel](../mechanical/frame/README.md#the-heel), are to be read with that in mind: 2 of 20 against 50 of 60 is a difference, 14 against 17 is not. Before the locks and the other last parts were given their places the sixty gave 52, 47 and 52, with 3, 9 and 1 falls, before the calves had fans 50, 48 and 55, with 5, 7 and none, before the router was turned 52, 45 and 51, with 7, 5 and 2, before three CAN bridges of 15 g each moved into the chest 52, 46 and 51, with 7, 5 and 2, and before the slimmer wrist 52, 47 and 50, with 6, 4 and 2: no difference that sixty draws can show. After the charging relay moved into the chest on 2026-12-27 forward gave 50 by one step and 4 falls, against 54 and 4 on the body just before it in the same sixty draws, and 53 and 5 after the contactor was drawn at its true shape; the other two were not run. Since the trunk's fans moved on 2026-12-26 the sixty had not been run before that: no mass changed, and the pelvis' inertia grew by 1%, the chest's by 0.4.
- **Backward it holds up to 0.5 m/s**: at 0.2 and 0.3 without a step, at 0.4 and 0.5 by one step, in six draws of six each.
- To the right was not run. How the arms, the trunk or a quicker step could help is the controller's, which comes after the parts (Plone).

Everything below is from the body before D-23, most of it at 1.65 m:

- **At 1.65 m it was worse backward**: 13 of 20, the other seven by a second or a third step, two of them with a knee past its module's 104.6 rpm. Forward it was 18 of 20 there too, though ten draws had first shown ten; twenty are the least to judge by. The taller body topples more slowly, but whether that is the whole reason was not looked into. Before the joints had friction one step did it in ten of ten. A step landing 20 or 40 mm further out did it in 14 and 17 of 20, but fell once in each, so it was not taken. This is open: a better controller, a measured friction, or less asked.
- **Below that**, at 0.2 and 0.4 m/s, it stayed up in all 32 runs, four draws to each side; at 0.4 to the left one took a second step, and to the right in one hip yaw turned faster than its module.
- **Beyond, there is little left.** Forward at 0.7 m/s it took two or three steps, and one draw of four fell; at 0.8 all four fell. Backward one of four fell at 0.7 and all four at 0.8. Sideways 0.6 was held by one step in six of eight draws and by two in the others; at 0.7 four of eight fell.
- **Diagonally**, to the left, eight draws each: at 0.5 m/s none fell, forward or backward. At 0.6 three of eight fell forward, and four backward.

The rest of this section is from before the joints had friction:

- **A shorter push of the same strength**, 0.05 s, and a reading 10 ms late did not make it fall, four draws to each side. But at 0.05 s a push forward or backward threw the neck past its module's speed, and in both cases a finger touched a thigh in two of the four sideways runs. A push spread over 0.2 or 0.3 s is easier.
- **With the pack low**, 35 and 30 V, it did not fall either, but the neck, and at 30 V the knee, turned faster than their modules can. The model lets a joint coast past its module's top speed, so catching itself below 35 V is not shown.
- **When the step is not enough** the body braces, but later than in the falls below. At 1.0 m/s forward the head struck at 0.7 and 0.3 m/s against 5.4 and 4.8 limp; at 0.8 forward it struck at 3.7 and 4.1 against 4.1 and 4.1, so there bracing hardly helped. Two draws each.
- **Not simulated:** a push while walking or squatting, or with a load in the hands.

**What the step asks of the joints.** Its landing loads the leg harder than walking does: up to 2.4 kN under the sole, against 1.0 in the slow walk and 1.8 in the fast, on the 1.65 m body; not measured again. Sole and floor are rigid here, so the peaks are rough. Sideways, hip pitch's module was bent by 305 to 325 Nm, more than the 300 its own bearing is rated for; the [bearings' page](../mechanical/modules/README.md#bearings-2026-12-24) takes that up.

**Backward, the ankle's travel is what limits.** The ankle bends up by 30° and no more, so with the knee bent the toes hang and strike first, which in a first version loaded ankle roll's bearings to within 1.2 times their rating. The body now lifts that foot higher and sinks less.

## How it falls

In the falls here the body does not try to step, to test the fall by itself. The body takes a fall as certain when the point it is toppling over leaves the soles by 50 mm while it stands, or its plan by 160 mm while it walks, or when the chest leans 30°. It then folds into a posture for the side it falls to, holds it 1.5 s and lets go over 1 s, so that it ends lying with no torque at all, as [spec 07.3](../../spec/07-firmware-and-software.md) asks. Each fall is watched to 9 s, 8.5 from the push. The postures were found by trial in this simulation.

How fast each part met the floor, m/s, against the same push with the motors dead from the moment the fall was noticed:

| Pushed over | Head | Trunk | Hands |
|---|---|---|---|
| Forward, 350 N | **0.00** against 2.70 | 0.00 against 0.00 | 2.66 against 1.65 |
| Backward, 400 N | **0.14** against 5.43 | 0.29 against 4.85 | 2.53 against 2.57 |
| Sideways, 450 N | **0.00** against 0.91 | 0.35 against 0.00 | 0.85 against 2.00 |

**That is one draw. Over sixty to each side the head is mostly spared, not always** (2026-12-25), with the current held to [what the pack gives](#what-the-pack-gives):

| Pushed over | Draws | The head struck in | At, m/s | Trunk, median and most | Hands |
|---|---|---|---|---|---|
| Forward | 60 | **none** | — | 0.46, 0.81 | 2.6–2.8 |
| Backward | 60 | **6** | 0.01, 0.01, 0.09, 0.09, 0.11, 0.14 | 0.29, 0.56 | 2.4–2.6 |
| Sideways | 60 | **1** | 1.20 | 0.41, 1.38 | 0.6–2.3 |
| Forward, limp | 20 | 13 | up to 4.23 | 0, 0 | 0–2.1 |
| Backward, limp | 20 | 20 | up to 7.31 | 3.21, 5.21 | 2.6–4.0 |
| Sideways, limp | 20 | 16 | up to 2.20 | 0.72, 2.85 | 1.9–3.0 |

- **Before the slimmer wrist**, on the same draws, the head struck once forward, at 0.14, four times backward, at up to 0.72, and once sideways, at 0.73. Wrist pitch now gives 27 Nm and not 36, and uses all of it in falls. The falls limp and those pushed harder or less hard are of the bodies before.
- **With the pack empty**, 30 V, sixty draws each: the head never struck forward or sideways, and in six draws backward, at up to 0.14.
- **Pushed 0.85 and 1.2 times as hard**, ten draws each: never forward; backward in two of ten, at up to 1.29, and in one, at 0.12; sideways in none and in one, at 0.58.
- Two draws of the 180, one forward and one backward, still moved at 9 s. All the others lay still with no torque.
- Limp, how the body ends is chance: now and then it sinks onto both knees and stays there.
- The chest holds 24 of the cells and each thigh 12, and what such a blow does to them is not known.

**In all falls run before this, the joints trembled**, some 50 times a second (found on 2026-12-25). The controller held a light joint as stiffly as a heavy one, and its answer comes 4 ms late, 6 with its own step. Now each joint is held by the inertia it turns. The arms then gave way under the body and the head struck forward in 8 of 10, so the postures for falling forward and to the side were searched again, on draws other than those above; the one for backward is unchanged. The trunk now meets the floor sideways at 0.4 m/s in place of 2.7.

**Not run again on this body:** diagonal falls, falls while walking. What follows is of the 1.65 m body and its postures.

On the 1.65 m body, four further draws, with pushes from 0.9 to 1.15 of these, pushed straight to each side: the head struck at 0–2.27 against 2.62–4.23 forward, and backward and to either side not at all, against 1.87–5.31 and 0.94–4.47. Fifteen of the sixteen ended lying still; one, pushed backward, still moved at 9 s. The postures were searched on the first layout of 2026-12-24, before the ankle and hip modules, the trunk roll module and the pack moved, and not again. The rest is not solved:

- **Forward, the head struck there**, and how hard depends on small things. Over the tabled run and the four draws it is 0 to 2.3. Changes of a few millimetres in the layout, the change of hands and the friction have moved the tabled run alone between 0.48 and 1.62, and with an earlier layout the worst draw was 2.60. No one of these figures stands for the design.
- **Forward, the body can come to rest on its arms and slip off them later.** Before the pack moved, the tabled run lay nearly still from the fourth second, and just after the sixth the right arm slipped and the pelvis shifted by 3 cm. The falls were watched to 6.5 s until this showed.
- **Diagonally forward**, before the joints had friction, bracing did not protect it: 0.1–2.8 over eight falls, against 0.4–4.0 limp.
- **Pushed over while walking**, also before, bracing did little better than going limp. Over four pushes sideways the head struck at 3.0, 2.2, 0.2 and 0.3 m/s against 0.9, 3.6, 0 and 2.4; forward, at 2.1, 1.2, 2.0 and 0 against 2.6, 3.7, 0.3 and 0. In the last, neither head, trunk nor hands met the floor, braced or limp.
- **The hands take the blow**, at 0.6 to 2.8 m/s over the sixty draws to each side; on the 1.65 m body up to 3.7 in the four draws, 4.8 in earlier ones, and 6.1 after a step that was not enough. Nothing read says that the Linker Hand O6 survives it, and its worm gears do not give way.

These are speeds and not forces: the simulated bodies are rigid, without the impact protectors, so its forces would mean nothing. The floor also spins the wrists and the neck past their modules' speed.

### What the pack gives

**The controller holds the whole body's current to 139 A** (Plone, 2026-12-25), what the pack gives for 30 s at 3C, the 12 and 24 V rails counted at their most, 520 W. What a module draws is reckoned from its output and its losses in ENCOS's tables ([electrical §6h](../electrical/README.md#6h-walking-heat-by-speed-and-the-hip-roll-lever--m-11-2026-11-24)); trunk roll's, which SEmotor does not state, are taken from the EC-A4315-P2-36. Where the sum is too high, the hardest worked joints give way first.

| | Largest mean over 1 s | Highest | Over 139 A |
|---|---|---|---|
| Standing, walking, squatting, lifting, carrying | — | 85 A, the fast walk | never |
| Falling forward | 36 A | 105 A | never |
| Falling backward | 57 A | 200 A | in 3 draws of 60, 8 ms in all at the most |
| Falling sideways | 53 A | 197 A | in every draw, 56 ms in all at the most |
| Catching itself by a step | 64 A | 195 A | in 22 draws of 180, 104 ms in all at the most |

- **What still goes over does so in pulses**, 34 ms long at the most in the falls: a joint turns faster than the controller, 4 ms behind, believes. Without the limit the peak sideways was 283 A. At 30 V falls to every side can go over, 222 A at the most, up to 68 ms in all. Whether the cells, the fuses and the thighs' battery management bear such pulses, their makers do not say.
- **The limit makes no fall worse**: on the same twenty draws the head struck once forward, once backward and never sideways with it and without it.
- The tasks without a fall or a recovery step come out the same to the last digit, since they never reach it.
- The bus is held at 40.8 V: the pack's own sag under load is not modelled.

## How it stays down with its motors off

[The stop command](../../spec/07-firmware-and-software.md#78-the-stop-command) locks the joints before it cuts the motors. **Fourteen joints have a lock** (Plone, 2026-12-25; twelve before): trunk pitch and roll, and every joint of both legs. [`locks.py`](locks.py) sets the body down on its right knee, left foot flat and out to the side, the trunk leaning 19° forward, locks some of its joints and lets the others turn freely; the modules' own friction would help and is not counted, being an estimate. The posture is kept if pelvis and head end within 20 mm of where they were 6 s before.

| Locked | Floor friction 0.8, 0.5, 0.3 |
|---|---|
| None | falls |
| 5: trunk pitch and roll, both hip pitches, the kneeling knee | falls at each |
| 10: trunk pitch and roll, hips, knees | lost at each |
| 12: those and the ankles' pitch | kept at each, 13 mm |
| **14: every leg joint** | **kept at each, 1 mm** |
| 31: every joint | kept at each, 1 mm |

The posture was searched again on 2026-12-25, for the foot moved back and then for fourteen locks, some 2200 tried in all. The rear foot is laid back on the floor, and the centre of mass is 0.60 m up, 82 mm inside the edge of what it stands on.

**No body kneels exactly so.** With every joint of legs and trunk off its angle by chance, 1° of standard deviation, the legs press against each other through the floor and the locks have to hold that too. So before the locks close **the legs let go of it**: over 3 s the controller shares the weight anew between the contacts, so that no module gives more of its peak than it must, counting on a friction of 0.3, each motor off by up to 10%. Forty-five draws, a third at each friction, others than those the posture was chosen on:

| Locked | Before the locks close | Kept | Largest torque on a lock, median | Largest of all |
|---|---|---|---|---|
| 12 | legs held stiffly | 43 of 45 | 136 Nm | 275 Nm, a knee |
| 12 | legs let go | 42 of 45 | 125 Nm | 251 Nm, a knee |
| 14 | legs held stiffly | 45 of 45 | 78 Nm | 152 Nm, an ankle's pitch |
| **14** | **legs let go** | **45 of 45** | **74 Nm** | **101 Nm, a knee** |

- **What each lock holds** at the most, with fourteen and the legs let go: the knees 101 Nm, hip pitch 46, trunk pitch 53, hip roll 39, hip yaw 33, ankle pitch 32, ankle roll 20, trunk roll 17. On the bodies before it, which differ by where a few hundred grams sit, the knees were asked 96 to 104. In 48 other draws, before that, at a friction of 0.8 and 0.3, a knee was asked up to 124.
- **It has to kneel to within about a degree.** With 2° of standard deviation 37 of 48 draws were kept, with 3° 13 of 24.
- **It takes little push.** A steady force at the chest topples it at more than 70 N forward, 160 backward, 100 to the right and 60 to the left, and locking every joint adds nothing. The body locked standing takes 70, 40, 60 and 60. Being low makes the fall shorter, not the body steadier. A hand on the floor is to be looked for with the descent.
- **Not shown:** the descent; a lock's play and give, and the blow when it closes; the other knee, taken as the mirror image. How the load is shared between the locks follows from the floor and the locks being equally stiff here.

## What is estimated

| Quantity | Where it comes from | What that costs |
|---|---|---|
| Modules: mass, torque, speed, place | Makers' sheets and the [module layout](../mechanical/modules/README.md) | The best part of the model. The speed is scaled from 48 to 40.8 V |
| What a module draws from the bus | Rows of ENCOS's tables of stalls and slow ramps; trunk roll's assumed | Measured on a bench, one unit each, up to 100 °C; no sag of the pack |
| Torque against speed | A straight line from the peak at rest to nothing at top speed | No maker's curve is used |
| Rotor inertia | ENCOS manual V3.13; trunk roll's is assumed, its sheet gives none | — |
| Structure | 30% of the body, spread by human segment fractions, as solids | An estimate: no structure is designed |
| Fixed mass | 15.3 kg, part figures and allowances, listed in `body.py` | Not shown to be enough: the [bottom-up count](../bom/README.md#the-fixed-mass-bottom-up-2026-11-23) has blanks |
| Friction in the joints | Reckoned from ENCOS's tables; trunk roll's assumed | It is the same at every load, speed and temperature, which no reducer's is. Heat is not modelled |
| Friction of the sole | Assumed | — |
| The parallelograms of hip roll and ankle pitch | Taken as ideal | None is designed; both linkages and their bearings are laid out |

The fingers of one hand do not touch one another in the model, and the outer dimensions of the things held are made up. The encoders read the joint itself: the backlash of the reducers, 10 to 20 arcmin in the ENCOS manual, is not modelled.

**The controller is a test driver, not GEMs' controller.** It knows the declared masses, the held load included, and when each foot is meant to land. The Main Controller is out of this repository's scope ([spec 00](../../spec/00-scope-and-criteria.md)), and the balance loop of [`firmware/`](../../firmware/ARCHITECTURE.md) is still to be written.

## What is missing for a complete GEMs-v0

Senses, contact between limbs and falls were added on 2026-12-24.

1. Catching itself by one step every time. Catching itself while walking or carrying, turning, stairs and uneven floor, rising from the floor. Falls diagonally, while walking, and after a step that was not enough.
2. Reaching for things and picking them up, in a simulated room that has them; a camera that reads, a pen that writes.
3. Heat and charge: how warm the modules get, and the pack running down.
4. The outer form, from the [concept](../design/concept/README.md), once every part has its place.
