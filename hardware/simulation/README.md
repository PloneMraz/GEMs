# GEMs-v0 in simulation

GEMs-v0, the root [version](../../versions/README.md) of the body, declared in one file and run through its tasks in a simulated world. What it must do is in [`spec/`](../../spec/README.md); this page says what of that the simulation shows, and on what assumptions. Until 2026-12-24 this was called the simulation prototype.

[![GEMs-v0 running its tasks in simulation](media/gems-v0.webp)](media/gems-v0.webm)

*Simulation. The [film](media/gems-v0.webm) shows all sixteen tasks. The dark drums are the bought joint modules at their places; the coloured shapes are the simulation's segments, not a design of the outer form.*

> [!IMPORTANT] **This is a paper design.** Nothing here has been built. A task done in this simulation says that the body, as declared, can do it with sensors as good as assumed here and a controller that knows its declared masses. It does not say that a built one would.

## What it has to do, and does so far

Moving, interacting and a few basic activities ([spec 01](../../spec/01-architecture.md#application-frame)). The four activities below are Plone's examples of basic work (2026-12-24), not a closed list.

| It has to | Now, in simulation | Still missing |
|---|---|---|
| **Move** | Stands, squats, takes a push, catches itself by a step, walks at 0.43 and 0.75 m/s, falls and ends lying still | Catching itself while walking or carrying, turning, stairs, rising from the floor |
| **Interact** | Takes a push; senses its joints, its chest's motion and its soles | Sight, hearing, speech, touch at the hands: none is in the model |
| **Grasp** | Closes the fingers of its [Linker Hand O6](../../spec/02-structure-and-motion.md#hands-and-fine-work) round a handle and [holds it by them alone](#how-it-holds-things) | Reaching for a thing and picking it up: the handle is put in the open hand. Anything without a handle. Feeling what it holds |
| **Carry** | Its most, [6 kg in one hand and 12 in two](../../spec/02-structure-and-motion.md#load-cases): lifts 6 kg to arm's length; walks at 0.43 m/s with a 6 kg bag in one hand; squats, and walks, with a 12 kg crate in both | Catching itself with a load; setting it down |
| **Read** | No: the model has no camera | A camera and lens that resolve print at reading distance, light, and holding the page or the gaze still. The body brings the image; the Main Controller reads it |
| **Write** | No | Holding a pen, the pen's force on the paper, and how finely the arm places its tip, the modules' backlash included |

No figure is set yet for reading and writing: size of print, distance, size of letters, error of the pen's tip.

## What it is made of

82.9 kg: structure 24.9, joint modules 35.9, fixed mass 15.0, pack 4.9, cover 2.2, as [spec 02.5](../../spec/02-structure-and-motion.md#25-mass-envelope) states them. The modules are those of [spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation). They hold every check of [`actuator_sizing.py`](../electrical/actuator_sizing.py) with this version's demands, and still hold at 5% over the body's mass. How it differs from GEMs-v1 is in [that version's page](../../versions/v1/README.md).

The hip and its [bearings](../mechanical/modules/README.md#bearings-2026-12-24), with what is open there, are the same in both versions. The hip's limits in the model are the declared ones, 120° of flexion and 50 of extension; no task or fall goes past 99 and 26.

## Files

| File | Contents |
|---|---|
| [`body.py`](body.py) | The body: the masses and modules that [`actuator_sizing.py`](../electrical/actuator_sizing.py) and [`gems_budget.py`](../../scripts/gems_budget.py) declare for GEMs-v0, placed on the skeleton, with its contacts. Generates the model and audits it. Standard library only |
| [`gems-v0.xml`](gems-v0.xml) | Generated MuJoCo model. Do not hand-edit |
| [`senses.py`](senses.py) | The sensors with their errors, and the estimate of the body's motion made from them |
| [`hands.py`](hands.py) | The hands: their motors and gears, what they hold, and one hand by itself on a bar. Needs `mujoco`, `numpy` |
| [`hand/`](hand/README.md) | The hand's model, its maker's, under Apache-2.0 |
| [`simulate.py`](simulate.py) | The tasks and the controller that drives them. Needs `mujoco`, `numpy`, `scipy` |
| [`locks.py`](locks.py) | Which joints need a lock for the body to stay on one knee with its motors off. Needs `mujoco`, `numpy` |
| [`results.csv`](results.csv) | Generated: per task and joint, the peak and RMS torque and the speed, against the module's |
| [`falls.csv`](falls.csv) | Generated: how fast head, trunk and hands met the floor, bracing and with dead motors |
| [`media/`](media/) | The film, and a still from it |

```bash
python3 hardware/simulation/body.py --check      # audit the declaration and the model
python3 hardware/simulation/simulate.py               # run every task, two minutes
python3 hardware/simulation/simulate.py walk          # run one
python3 hardware/simulation/hands.py                  # what one hand holds
python3 hardware/simulation/locks.py                  # which joints need a lock, 15 seconds
```

## What it does

All thirteen tasks are done, and all three falls end lying still (MuJoCo 4.0.1, 2026-12-24). The three right-hand columns are the joint that came nearest its module's limit. A task fails if the body falls, if any joint turns faster than its module can at 40.8 V, or if anything but a sole touches something, the hand and what it holds aside. One with a load also fails if the handle moves 20 mm in the hand. The three that ask for a recovery step fail if it takes more than one.

| Task | Peak torque | RMS over continuous torque | Speed |
|---|---|---|---|
| Stand still | knee 21% | knee 43% | — |
| 6 kg in one hand, raised to arm's length, held, lowered | shoulder pitch 43% | shoulder pitch 76% | wrist yaw 35% |
| Squat 0.30 m with a 12 kg crate, and up | knee 47% | knee 90% | hip pitch 10% |
| Standing, 200 N forward on the chest for 0.1 s | ankle roll 27% | knee 40% | neck pitch 37% |
| Standing, 250 N sideways for 0.1 s | ankle roll 44% | knee 49% | ankle roll 27% |
| Standing, a sudden 0.6 m/s forward | hip yaw 94% | knee 50% | neck pitch 91% |
| Standing, a sudden 0.6 m/s backward | hip pitch 99% | knee 66% | neck pitch 89% |
| Standing, a sudden 0.5 m/s sideways | hip yaw 100% | knee 78% | ankle roll 78% |
| Walk 16 steps at 0.43 m/s, stop | hip yaw 70% | knee 63% | knee 38% |
| The same walk, 80 N sideways for 0.1 s | hip yaw 70% | knee 63% | knee 38% |
| Walk 16 steps at 0.75 m/s, stop | hip yaw 100% | knee 80% | knee 84% |
| Walk at 0.43 m/s, a 6 kg bag in the left hand | hip yaw 78% | knee 68% | knee 37% |
| Walk at 0.43 m/s, a 12 kg crate in both hands | hip yaw 77% | elbow 65% | knee 39% |

The errors of the sensors, the masses and the torques are drawn from a seed. `results.csv` is one draw. The three that ask for a recovery step were also done with nine others, the four with a load with five, and the pushes and walks without one with two.

**Where it stops without a step**, from sweeps on the same day, not in `results.csv`. Each push lasts 0.1 s, on the chest:

| | Held in every draw | Held in some | Never held |
|---|---|---|---|
| Standing, forward (3 draws) | 200 N | 225 N, 1 of 3 | 250 N |
| Standing, backward (3 draws) | 300 N | — | 325 N |
| Standing, to the left (3 draws) | 250 N | 300 N, 2 of 3 | 325 N |
| Walking at 0.43 m/s (2 draws) | 80 N to either side, 120 N to the right | — | 120 N to the left |

- These limits are 0.24 m/s forward, 0.36 backward and 0.30 sideways as sudden changes of velocity. Pushed harder while it stands, it [steps](#how-it-catches-itself). While it walks it does not: it only places its next step further.
- **Delay.** From a reading to its torque takes 4 ms here. In one draw, standing against 200 N, walking and fast walking were all done at 10 ms, the reflex deadline of [`firmware/`](../../firmware/ARCHITECTURE.md); at 13, fast walking fell, and the other two were still done.
- Steps of 0.50 m at 0.6 s, tried before the sensors were modelled, turn the knee past its module's speed.

**Hip yaw is what fast walking runs short of.** Without arm swing, steps of 0.40 m at 0.6 s take the whole 75 Nm of its module, and longer ones fall; swinging the arms against the legs brings them back. With the sensors, steps of 0.40 m at 0.5 s reach the whole 75 Nm for a moment even with the arms swinging. This is this controller's gait, with flat feet and the pelvis held square, so it is a reason to look again and not a finding against the module.

## What it senses

The controller reads the sensors and nothing else of the simulated world. The body's own picture of itself is the declared one, while in the world every link weighs up to 5% more or less, with its centre up to 5 mm off, and every module gives up to 2% more or less than it was asked. The inertial unit and the force sensors in the feet were chosen after these runs, on 2026-12-24 ([spec 05.3](../../spec/05-sensing.md#53-channels)); the figures below are those of comparable parts, or assumptions, and none is better than what the makers of the chosen parts state, where they state one. The feet do not yet carry the sensors' 0.19 kg each.

| Reading, every 1 ms | Error | Where it comes from |
|---|---|---|
| Joint angle, 31 | fixed, within ±0.1°; noise 0.01° | ENCOS manual V3.13: position error under 0.1°, limited by the encoder. The noise is assumed |
| Joint speed, 31 | noise 0.02 rad/s | Assumed |
| Turning rate, in the chest | 0.014 °/s/√Hz; fixed, within ±1 °/s, averaged out over 1 s of standing held still | [Bosch BMI088 flyer](https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmi088-fl000.pdf). [Xsens' MTi-630](https://www.xsens.com/hubfs/MTi%20product%20leaflet_07022025_MTi-630.pdf), the chosen unit, has half the noise |
| Acceleration, in the chest | 230 µg/√Hz; fixed, within what tilts level by 0.2° on each axis | Noise from the same flyer, the worse of Bosch's two figures (its product page has 175); 0.2° is the roll and pitch accuracy of the MTi-630 |
| Force under each sole | up to 5% in scale; noise 5 N | Assumed. The chosen sensor, SRI's M3564F, states 1% nonlinearity and hysteresis and 3% crosstalk; its board resolves 1/5000 of the range, 1 N |
| Delay | 4 ms: 1 to acquire, 2 for the balance loop, 1 for the drive | The first two from [`firmware/`](../../firmware/ARCHITECTURE.md); the drive's is assumed |

A Kalman filter carries the chest's motion on the inertial unit and corrects it by the feet that stand, after [Bloesch et al., RSS 2012](https://www.roboticsproceedings.org/rss08/p03.pdf). Tilt stays within 0.7° of the truth in every task that is not a fall, and the speed of the pelvis within 0.17 m/s, 0.41 for a moment as a foot lands from a recovery step. Where the body is on the floor drifts, as it must without eyes: 42 mm after 4.5 m, 118 mm after 5.7 m. With the gyro, the accelerometer or the sole sensors dead, or every encoder 3° off, the same walk falls.

## What it touches

Segments, module drums and held loads collide with one another and with the floor, but for parts that share a joint. The skeleton draws the trunk as one box 320 mm wide, inside which the hanging upper arms would stand; GEMs-v0's two lower trunk segments are 250 mm wide.

**What the contact found.** The first run with it, on 2026-12-24, showed the ankle pitch drum brushing the floor in four of the eight tasks: it stood on the ankle's axis with 4 mm under it. The same day the module moved into the calf, in both versions, and drives the ankle by a [1:1 parallelogram](../mechanical/modules/README.md#ankle-2026-12-24); in the tasks nothing but the soles now touches anything. The linkage is ideal in the model: no rod, no play, no friction of its own.

## How it holds things

The hands are the maker's own model of the Linker Hand O6, with its six motors to a hand and the worm gears that do not turn back. What they hold is a body by itself, which only the fingers, the palm and friction keep from falling. Before a run begins the thing is kept in place while the open hand closes on its handle, and is then let go.

| Held | How | Moved in the hand, over six draws |
|---|---|---|
| 6 kg dumbbell, raised to arm's length | one hand; the forearm turns the palm down on the way | 5.8–9.8 mm |
| 12 kg crate, squatting | both palms under its two level handles, forearms level | 0.7–2.1 mm |
| 12 kg crate, walking | the same | 0.9–2.7 mm |
| 6 kg bag, walking | hanging in the bent fingers of one hand | 0.5–1.2 mm |

- **How hard it grips is the weakest figure here.** The hand's manual gives 25 N at a fingertip, and 70 for the five fingers together. In this model the first would press a bar with 312 to 492 N, so the two do not agree, and the lower is taken: 63 N round the 32 mm handles used here. A bar held so slides along itself at 79 N, 1.3 times the weight of 6 kg, and is pulled out of the bent fingers at 186, 3.2 times.
- **Friction is taken as 0.5**, between hand and handle; the maker's model has 4, and nothing measured was found. At 0.4 every task is still done, but the 6 kg dumbbell slides 18 mm of the 20 allowed. At 0.3 the crate still holds, while the dumbbell slides 27 mm and the bag 21, which count as dropped: 6 kg leaves little to spare in one hand.
- **A handle that stands upright is held by friction alone, and that is not enough to count on.** The crate was first given upright handles, between palms that faced each other: walking, it slid more than 20 mm in three draws of six, and at a friction of 0.4 always. A 5 kg dumbbell held with the thumb up slid 17 mm of the 20 allowed. The crate was then of 10 kg. So the palms go under the load, or the fingers hang it.
- **The thumb goes across before the hand closes.** Swung in from the side afterwards, it struck what stood beside the handle and pushed the load out of the palm.
- **A bag in one hand is limited by the trunk, not by the hand.** It bends the trunk sideways, and trunk roll's module gives 16 Nm continuously. With 10 kg, the load first tried, it was asked for 33.5 Nm upright and 20 leaning 9° away; leaning 11° the bag or the hand struck the thigh. So the most is 6 kg (Plone, 2026-12-24): 21 Nm upright, and leaning 9°, as in the task, 9.4 to 11.5 RMS over the six draws. It takes a lean of about 5° to come under 16.
- **Not shown:** reaching for a thing, finding it, and picking it up from a table or the floor; anything without a 32 mm handle; what the touch sensors would tell. A slow creep of the load, up to about 0.7 mm/s, is the solver's and not the hand's.

## How it catches itself

[Spec 02.6](../../spec/02-structure-and-motion.md#motion-envelope) asks that one step catch a sudden change of velocity of 0.6 m/s forward or backward, or 0.5 sideways. The body steps when the point it is toppling over has left its soles by 30 mm. The foot on that side goes where the point will be when the foot lands, reckoned again every 2 ms on the way. The arms move out from the thighs, by 34° within 0.15 s: slower than that, or less far, a finger is struck by the thigh of a leg stepping sideways. After a step forward or backward the other foot is drawn up beside the first; after one sideways the body stays standing wide.

| Sudden change of velocity, 0.1 s on the chest | Caught by one step | Step | Foot down, from the push | Knee, fastest |
|---|---|---|---|---|
| 0.6 m/s forward, 497 N | 10 of 10 draws | 0.49–0.55 m | 0.37–0.42 s | 84 rpm |
| 0.6 m/s backward | 10 of 10 | 0.40–0.48 m | 0.33–0.34 s | 85 rpm |
| 0.5 m/s to the left, to the right, 414 N | 10 of 10 each | 0.42–0.44 m | 0.26–0.27 s | 78 rpm |

- **Below that**, at 0.2 and 0.4 m/s, it stayed up in all 64 runs, eight draws to each side.
- **Beyond, there is little left.** Forward at 0.7 m/s it took two to four steps, and one draw of four fell; at 0.8 all four fell. Backward one of four fell at 0.7 and one at 0.8, where the rest took two steps. Sideways 0.6 was held by one step in all eight draws; at 0.7 six of eight stayed up, with two or three.
- **Diagonally**, to the left, eight draws each: 0.5 m/s was held forward and backward. At 0.6 it was held forward, three times only by a third step, and backward three of eight fell.
- **A shorter push of the same strength**, 0.05 s, and a reading 10 ms late did not make it fall, four draws to each side. But at 0.05 s a push forward or backward threw the neck past its module's speed, and in both cases a finger touched a thigh in two of the four sideways runs. A push spread over 0.2 or 0.3 s is easier.
- **With the pack low**, 35 and 30 V, it did not fall either, but the neck, and at 30 V the knee, turned faster than their modules can. The model lets a joint coast past its module's top speed, so catching itself below 35 V is not shown.
- **When the step is not enough** the body braces, but later than in the falls below. At 1.0 m/s forward the head struck at 0.7 and 0.3 m/s against 5.4 and 4.8 limp; at 0.8 forward it struck at 3.7 and 4.1 against 4.1 and 4.1, so there bracing hardly helped. Two draws each.
- **Not simulated:** a push while walking or squatting, or with a load in the hands.

**What the step asks of the joints.** Its landing loads the leg harder than walking does: up to 2.4 kN under the sole, against 1.0 walking at 0.43 m/s and 1.8 at 0.75. Sole and floor are rigid here, so the peaks are rough. Sideways, hip pitch's module is bent by 305 to 325 Nm, more than the 300 its own bearing is rated for; the [bearings' page](../mechanical/modules/README.md#bearings-2026-12-24) takes that up.

**Backward, the ankle's travel is what limits.** The ankle bends up by 30° and no more, so with the knee bent the toes hang and strike first, which in a first version loaded ankle roll's bearings to within 1.2 times their rating. The body now lifts that foot higher and sinks less.

## How it falls

In the falls here the body does not try to step, to test the fall by itself. The body takes a fall as certain when the point it is toppling over leaves the soles by 50 mm while it stands, or its plan by 160 mm while it walks, or when the chest leans 30°. It then folds into a posture for the side it falls to, holds it 1.5 s and lets go over 1 s, so that it ends lying with no torque at all, as [spec 07.3](../../spec/07-firmware-and-software.md) asks. Each fall is watched to 9 s, 8.5 from the push. The postures were found by trial in this simulation.

How fast each part met the floor, m/s, against the same push with the motors dead from the moment the fall was noticed:

| Pushed over | Head | Trunk | Hands |
|---|---|---|---|
| Forward, 350 N | **1.59** against 2.64 | 0.99 against 0.00 | 2.11 against 1.18 |
| Backward, 400 N | **0.00** against 1.97 | 0.56 against 2.20 | 3.27 against 1.42 |
| Sideways, 450 N | **0.29** against 0.30 | 0.00 against 0.28 | 3.44 against 2.78 |

Four further draws, with pushes from 0.9 to 1.15 of these, pushed straight to each side: the head struck at 0.50–1.26 against 1.66–3.10 forward, and backward not at all in three, at 1.46 in the fourth, against 1.42–2.54. To either side it struck at 0.17–0.35 against 0–1.10; there bracing spares the trunk, which never struck, more than the head. All sixteen ended lying still. The postures were searched on the first layout of 2026-12-24, before the ankle and hip modules, the trunk roll module and the pack moved, and not again. The rest is not solved:

- **Forward, the head still strikes**, and how hard depends on small things. Over the tabled run and the four draws it is 0.5 to 1.6. Changes of a few millimetres in the layout, and the change of hands, have moved the tabled run alone between 0.48 and 1.62, and with an earlier layout the worst draw was 2.60. No one of these figures stands for the design.
- **Forward, the body can come to rest on its arms and slip off them later.** Before the pack moved, the tabled run lay nearly still from the fourth second, and just after the sixth the right arm slipped and the pelvis shifted by 3 cm. The falls were watched to 6.5 s until this showed.
- **Diagonally forward** bracing does not protect it: 0.1–2.8 over eight falls, against 0.4–4.0 limp.
- **Pushed over while walking**, bracing did little better than going limp. Over four pushes sideways the head struck at 3.0, 2.2, 0.2 and 0.3 m/s against 0.9, 3.6, 0 and 2.4; forward, at 2.1, 1.2, 2.0 and 0 against 2.6, 3.7, 0.3 and 0. In the last, neither head, trunk nor hands met the floor, braced or limp.
- **The hands take the blow**, at 2.1 to 3.4 m/s in these three falls, up to 4.8 in the others, and 6.1 after a step that was not enough. Nothing read says that the Linker Hand O6 survives it, and its worm gears do not give way.

These are speeds and not forces: the simulated bodies are rigid, without the impact protectors, so its forces would mean nothing. The floor also spins the wrists and the neck past their modules' speed.

## How it stays down with its motors off

[The stop command](../../spec/07-firmware-and-software.md#78-the-stop-command) locks the joints before it cuts the motors. [`locks.py`](locks.py) sets the body down on its right knee, left foot flat, the trunk upright, locks some of its joints and lets the others turn freely; the modules' own friction would help and is not counted. The posture is kept if pelvis and head end within 20 mm of where they were 6 s before.

| Locked | Floor friction 0.8, 0.5, 0.3 |
|---|---|
| None | falls |
| 5: trunk pitch and roll, both hip pitches, the kneeling knee | falls at each |
| 10: trunk pitch and roll, hips, knees | falls at each |
| **12: those and the ankles' pitch** | **kept at each, 5 mm** |
| 14: every leg joint | kept at each, 2 mm |
| 31: every joint | kept at each, 2 mm |

- **What each lock holds**, with twelve: up to 127 Nm at the kneeling knee, 108 and 94 at the hip pitches, 90 at trunk pitch, the rest under 75.
- **It takes little push.** A steady force at the chest topples it at more than 160 N forward, 70 backward, 60 to the right and only 20 to the left, over the raised knee's side; with every joint locked, 160, 130, 60 and 40. The body locked standing takes 60 each way. Being low makes the fall shorter, not the body steadier. A wider or lower posture, or a hand on the floor, is to be looked for with the descent.
- **Not shown:** the descent; a lock's play and give, and the blow when it closes; the other knee, taken as the mirror image. How the load is shared between the locks follows from the floor and the locks being equally stiff here.

## What is estimated

| Quantity | Where it comes from | What that costs |
|---|---|---|
| Modules: mass, torque, speed, place | Makers' sheets and the [module layout](../mechanical/modules/README.md) | The best part of the model. The speed is scaled from 48 to 40.8 V |
| Torque against speed | A straight line from the peak at rest to nothing at top speed | No maker's curve is used |
| Rotor inertia | ENCOS manual V3.13; trunk roll's is assumed, its sheet gives none | — |
| Structure | 30% of the body, spread by human segment fractions, as solids | An estimate: no structure is designed |
| Fixed mass | 15 kg, part figures and allowances, listed in `body.py` | Not shown to be enough: the [bottom-up count](../bom/README.md#the-fixed-mass-bottom-up-2026-11-23) has blanks |
| Friction in the joints, friction of the sole | Assumed | Reducer losses and heat are not modelled |
| The parallelograms of hip roll and ankle pitch, the coupling of the trunk | Taken as ideal | None is designed; both linkages and their bearings are laid out |

The fingers of one hand do not touch one another in the model, and the outer dimensions of the things held are made up. The encoders read the joint itself: the backlash of the reducers, 10 to 20 arcmin in the ENCOS manual, is not modelled.

**The controller is a test driver, not GEMs' controller.** It knows the declared masses, the held load included, and when each foot is meant to land. The Main Controller is out of this repository's scope ([spec 00](../../spec/00-scope-and-criteria.md)), and the balance loop of [`firmware/`](../../firmware/ARCHITECTURE.md) is still to be written.

## What is missing for a complete GEMs-v0

Senses, contact between limbs and falls were added on 2026-12-24.

1. Catching itself while walking or carrying, turning, stairs and uneven floor, rising from the floor. Falls diagonally, while walking, and after a step that was not enough.
2. Reaching for things and picking them up, in a simulated room that has them; a camera that reads, a pen that writes.
3. Heat and charge: the modules' losses, and the pack running down.
4. The outer form, from the [concept](../design/concept/README.md).
