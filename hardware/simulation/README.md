# GEMs-v0 in simulation

GEMs-v0, the root [version](../../versions/README.md) of the body, declared in one file and run through its tasks in a simulated world. What it must do is in [`spec/`](../../spec/README.md); this page says what of that the simulation shows, and on what assumptions. Until 2026-12-24 this was called the simulation prototype.

[![GEMs-v0 running its tasks in simulation](media/gems-v0.webp)](media/gems-v0.webm)

*Simulation. The [film](media/gems-v0.webm) shows all fourteen tasks. The dark drums are the bought joint modules at their places; the coloured shapes are the simulation's segments, not a design of the outer form.*

> [!IMPORTANT] **This is a paper design.** Nothing here has been built. A task done in this simulation says that the body, as declared, can do it with sensors as good as assumed here and a controller that knows its declared masses. It does not say that a built one would.

## What it has to do, and does so far

Moving, interacting and a few basic activities ([spec 01](../../spec/01-architecture.md#application-frame)). The four activities below are Plone's examples of basic work (2026-12-24), not a closed list.

| It has to | Now, in simulation | Still missing |
|---|---|---|
| **Move** | Stands, squats, takes a push, catches itself by a step, walks at 0.43 and 0.75 m/s, falls and ends lying still | Catching itself while walking or carrying, turning, stairs, rising from the floor |
| **Interact** | Takes a push; senses its joints, its chest's motion and its soles | Sight, hearing, speech, touch at the hands: none is in the model |
| **Grasp** | No: each hand is one rigid piece, of the length and mass of the hand chosen on 2026-12-24, the [Linker Hand O6](../../spec/02-structure-and-motion.md#hands-and-fine-work) | Its fingers and their grip in the model |
| **Carry** | Standing, lifts 5 kg to arm's length in one hand; squats with 10 kg at the chest. The loads are fixed to the hands | Loads held by grip, and walking with them |
| **Read** | No: the model has no camera | A camera and lens that resolve print at reading distance, light, and holding the page or the gaze still. The body brings the image; the Main Controller reads it |
| **Write** | No | Holding a pen, the pen's force on the paper, and how finely the arm places its tip, the modules' backlash included |

No figure is set yet for reading and writing: size of print, distance, size of letters, error of the pen's tip.

## What it is made of

82.9 kg: structure 24.9, joint modules 35.9, fixed mass 15.0, pack 4.9, cover 2.2, as [spec 02.5](../../spec/02-structure-and-motion.md#25-mass-envelope) states them. The modules are those of [spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation). They hold every check of [`actuator_sizing.py`](../electrical/actuator_sizing.py) with this version's demands, and still hold at 5% over the body's mass. How it differs from GEMs-v1 is in [that version's page](../../versions/v1/README.md).

The hip and its [bearings](../mechanical/modules/README.md#bearings-2026-12-24), with what is open there, are the same in both versions. The hip's limits in the model are the declared ones, 120° of flexion and 50 of extension; no task or fall goes past 97 and 18.

## Files

| File | Contents |
|---|---|
| [`body.py`](body.py) | The body: the masses and modules that [`actuator_sizing.py`](../electrical/actuator_sizing.py) and [`gems_budget.py`](../../scripts/gems_budget.py) declare for GEMs-v0, placed on the skeleton, with its contacts. Generates the model and audits it. Standard library only |
| [`gems-v0.xml`](gems-v0.xml) | Generated MuJoCo model. Do not hand-edit |
| [`senses.py`](senses.py) | The sensors with their errors, and the estimate of the body's motion made from them |
| [`simulate.py`](simulate.py) | The tasks and the controller that drives them. Needs `mujoco`, `numpy`, `scipy` |
| [`results.csv`](results.csv) | Generated: per task and joint, the peak and RMS torque and the speed, against the module's |
| [`falls.csv`](falls.csv) | Generated: how fast head, trunk and hands met the floor, bracing and with dead motors |
| [`media/`](media/) | The film, and a still from it |

```bash
python3 hardware/simulation/body.py --check      # audit the declaration and the model
python3 hardware/simulation/simulate.py               # run every task, under a minute
python3 hardware/simulation/simulate.py walk          # run one
```

## What it does

All eleven tasks are done, and all three falls end lying still (MuJoCo 4.0.1, 2026-12-24). The three right-hand columns are the joint that came nearest its module's limit. A task fails if the body falls, if any joint turns faster than its module can at 40.8 V, or if anything but a sole touches something; the three that ask for a recovery step fail if it takes more than one.

| Task | Peak torque | RMS over continuous torque | Speed |
|---|---|---|---|
| Stand still | knee 21% | knee 43% | — |
| 5 kg in one hand, raised to arm's length, held, lowered | shoulder pitch 38% | shoulder pitch 68% | shoulder pitch 12% |
| Squat 0.30 m with 10 kg at the chest, and up | knee 36% | trunk pitch 74% | knee 9% |
| Standing, 200 N forward on the chest for 0.1 s | ankle roll 27% | knee 40% | neck pitch 37% |
| Standing, 250 N sideways for 0.1 s | ankle roll 44% | knee 49% | ankle roll 27% |
| Standing, a sudden 0.6 m/s forward | hip yaw 95% | knee 50% | neck pitch 91% |
| Standing, a sudden 0.6 m/s backward | hip pitch 99% | knee 65% | neck pitch 89% |
| Standing, a sudden 0.5 m/s sideways | hip yaw 100% | knee 85% | ankle roll 78% |
| Walk 16 steps at 0.43 m/s, stop | hip yaw 70% | knee 63% | knee 38% |
| The same walk, 80 N sideways for 0.1 s | hip yaw 70% | knee 63% | knee 38% |
| Walk 16 steps at 0.75 m/s, stop | hip yaw 100% | knee 80% | knee 85% |

The errors of the sensors, the masses and the torques are drawn from a seed. `results.csv` is one draw. The three that ask for a recovery step were also done with nine others, and the seven besides them and standing still with two.

**What was run with the new hands.** On 2026-12-24 the hands became those of the Linker Hand O6: 0.37 kg each where 0.79 had been allowed, and 209 mm from the wrist to the fingertips where 110 had been. The tables of tasks, of recovery steps and of falls on this page, with their other draws, were run again. The sweeps for where it stops, the limits beyond one step, the further draws of the falls, the loads a landing puts on the sole and on hip pitch's bearing, and the film were made with the shorter, heavier hands, and have not been.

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

The controller reads the sensors and nothing else of the simulated world. The body's own picture of itself is the declared one, while in the world every link weighs up to 5% more or less, with its centre up to 5 mm off, and every module gives up to 2% more or less than it was asked. **No sensor of the body has been chosen** ([BOM](../bom/README.md): GEM-13030, GEM-16040, GEM-17040); these are figures of comparable parts, or assumptions.

| Reading, every 1 ms | Error | Where it comes from |
|---|---|---|
| Joint angle, 31 | fixed, within ±0.1°; noise 0.01° | ENCOS manual V3.13: position error under 0.1°, limited by the encoder. The noise is assumed |
| Joint speed, 31 | noise 0.02 rad/s | Assumed |
| Turning rate, in the chest | 0.014 °/s/√Hz; fixed, within ±1 °/s, averaged out over 1 s of standing held still | [Bosch BMI088 flyer](https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmi088-fl000.pdf). [Xsens' MTi-630](https://www.xsens.com/hubfs/MTi%20product%20leaflet_07022025_MTi-630.pdf) has half the noise |
| Acceleration, in the chest | 230 µg/√Hz; fixed, within what tilts level by 0.2° on each axis | Noise from the same flyer, the worse of Bosch's two figures (its product page has 175); 0.2° is the roll and pitch accuracy of the MTi-630 |
| Force under each sole | up to 5% in scale; noise 5 N | Assumed; no comparable part looked up |
| Delay | 4 ms: 1 to acquire, 2 for the balance loop, 1 for the drive | The first two from [`firmware/`](../../firmware/ARCHITECTURE.md); the drive's is assumed |

A Kalman filter carries the chest's motion on the inertial unit and corrects it by the feet that stand, after [Bloesch et al., RSS 2012](https://www.roboticsproceedings.org/rss08/p03.pdf). Tilt stays within 0.7° of the truth in every task that is not a fall, and the speed of the pelvis within 0.17 m/s, 0.41 for a moment as a foot lands from a recovery step. Where the body is on the floor drifts, as it must without eyes: 42 mm after 4.5 m, 118 mm after 5.7 m. With the gyro, the accelerometer or the sole sensors dead, or every encoder 3° off, the same walk falls.

## What it touches

Segments, module drums and held loads collide with one another and with the floor, but for parts that share a joint. The skeleton draws the trunk as one box 320 mm wide, inside which the hanging upper arms would stand; GEMs-v0's two lower trunk segments are 250 mm wide.

**What the contact found.** The first run with it, on 2026-12-24, showed the ankle pitch drum brushing the floor in four of the eight tasks: it stood on the ankle's axis with 4 mm under it. The same day the module moved into the calf, in both versions, and drives the ankle by a [1:1 parallelogram](../mechanical/modules/README.md#ankle-2026-12-24); in the tasks nothing but the soles now touches anything. The linkage is ideal in the model: no rod, no play, no friction of its own.

## How it catches itself

[Spec 02.6](../../spec/02-structure-and-motion.md#motion-envelope) asks that one step catch a sudden change of velocity of 0.6 m/s forward or backward, or 0.5 sideways. The body steps when the point it is toppling over has left its soles by 30 mm. The foot on that side goes where the point will be when the foot lands, reckoned again every 2 ms on the way. The arms move out from the thighs, by 32° within 0.15 s: slower than that, the longer hand is struck by the thigh of a leg stepping sideways. After a step forward or backward the other foot is drawn up beside the first; after one sideways the body stays standing wide.

| Sudden change of velocity, 0.1 s on the chest | Caught by one step | Step | Foot down, from the push | Knee, fastest |
|---|---|---|---|---|
| 0.6 m/s forward, 497 N | 10 of 10 draws | 0.49–0.54 m | 0.37–0.42 s | 85 rpm |
| 0.6 m/s backward | 10 of 10 | 0.40–0.48 m | 0.33–0.34 s | 86 rpm |
| 0.5 m/s to the left, to the right, 414 N | 10 of 10 each | 0.42–0.44 m | 0.26–0.27 s | 78 rpm |

- **Below that** it stayed up at every level tried, from 0.2 m/s in steps of 0.1, four draws each.
- **Beyond, there is little left.** Forward at 0.7 m/s it needed more than one step or fell; at 0.8 it always fell. Backward it stayed up at 0.8, but three draws of four took a second step. Sideways 0.6 was held in all eight draws, 0.7 in four of eight.
- **Diagonally**, 0.5 m/s was held forward and backward, to the left; at 0.6 one of four fell forward and three of four backward.
- **A shorter push of the same strength**, 0.05 s, and a reading 10 ms late did not make it fall, four draws to each side. But at 0.05 s the push itself threw the neck past its module's speed, and in some of these runs a hand touched a thigh or a second step was taken. A push spread over 0.2 or 0.3 s is easier.
- **With the pack low**, 35 and 30 V, it did not fall either, but the neck, and at 30 V the knee, turned faster than their modules can. The model lets a joint coast past its module's top speed, so catching itself below 35 V is not shown.
- **When the step is not enough** the body braces, but later than in the falls below. At 1.0 m/s forward the head struck at 0.8 and 1.9 m/s against 3.0 and 5.1 limp; at 0.8 forward it struck at 3.9 and 4.0 against 3.2 and 4.0, so there bracing did not help. Two draws each.
- **Not simulated:** a push while walking or squatting, or with a load in the hands.

**What the step asks of the joints.** Its landing loads the leg harder than walking does: up to 2.2 kN under the sole, against 1.0 walking at 0.43 m/s and 1.8 at 0.75. Sole and floor are rigid here, so the peaks are rough. Sideways, hip pitch's module is bent by 306 to 324 Nm, more than the 300 its own bearing is rated for; the [bearings' page](../mechanical/modules/README.md#bearings-2026-12-24) takes that up.

**Backward, the ankle's travel is what limits.** The ankle bends up by 30° and no more, so with the knee bent the toes hang and strike first, which in a first version loaded ankle roll's bearings to within 1.2 times their rating. The body now lifts that foot higher and sinks less.

## How it falls

In the falls here the body does not try to step, to test the fall by itself. The body takes a fall as certain when the point it is toppling over leaves the soles by 50 mm while it stands, or its plan by 160 mm while it walks, or when the chest leans 30°. It then folds into a posture for the side it falls to, holds it 1.5 s and lets go over 1 s, so that it ends lying with no torque at all, as [spec 07.3](../../spec/07-firmware-and-software.md) asks. Each fall is watched to 9 s, 8.5 from the push. The postures were found by trial in this simulation.

How fast each part met the floor, m/s, against the same push with the motors dead from the moment the fall was noticed:

| Pushed over | Head | Trunk | Hands |
|---|---|---|---|
| Forward, 350 N | **0.48** against 3.32 | 0.16 against 0.00 | 2.16 against 1.17 |
| Backward, 400 N | **0.00** against 1.89 | 0.58 against 1.94 | 2.83 against 1.52 |
| Sideways, 450 N | **0.26** against 1.68 | 0.00 against 1.09 | 2.17 against 2.12 |

Four further draws, with pushes from 0.9 to 1.15 of these, held up when pushed straight forward, backward or to either side: the head struck at 0.85–1.67 against 2.42–3.21 forward, 0 against 1.86–2.14 backward, and 0.10–0.43 against 0.22–1.24 to either side, where the braced trunk never struck. In one of the sixteen, to the left, a joint still turned at 0.58 rad/s at the end. The postures were searched on the first layout of 2026-12-24, before the ankle and hip modules, the trunk roll module and the pack moved, and not again. The rest is not solved:

- **Forward, the head still strikes**, and how hard depends on small things. Moving the hip's modules by 12 mm took the tabled run from 1.62 to 0.62, and moving trunk roll's by 16 and the pack by 11 to 17 took it to 1.57; the hands' new length and mass took it to 0.48. Before trunk roll's module and the pack moved, the worst draw was 2.60. No one of these figures stands for the design.
- **Forward, the body can come to rest on its arms and slip off them later.** Before the pack moved, the tabled run lay nearly still from the fourth second, and just after the sixth the right arm slipped and the pelvis shifted by 3 cm. The falls were watched to 6.5 s until this showed.
- **Diagonally forward** bracing does not protect it: 1.0–2.9 over eight falls, against 0.9–3.6 limp.
- **Pushed over while walking**, sideways, bracing did no better than going limp. Forward it did: over four pushes the head struck at 0.8, 1.6, 0.2 and 0 m/s against 2.2, 5.3, 1.7 and 0. In the last, neither head, trunk nor hands met the floor, braced or limp.
- **The hands take the blow**, at 2.2 to 2.8 m/s in these three falls and up to 5.0 in the others. Nothing read says that the Linker Hand O6 survives it, and its worm gears do not give way.

These are speeds and not forces: the simulated bodies are rigid, without the impact protectors, so its forces would mean nothing. The floor also spins the wrists and the neck past their modules' speed.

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

The hands are one rigid piece each, a box without its thumb, and a load is fixed to them. The encoders read the joint itself: the backlash of the reducers, 10 to 20 arcmin in the ENCOS manual, is not modelled.

**The controller is a test driver, not GEMs' controller.** It knows the declared masses, the held load included, and when each foot is meant to land. The Main Controller is out of this repository's scope ([spec 00](../../spec/00-scope-and-criteria.md)), and the balance loop of [`firmware/`](../../firmware/ARCHITECTURE.md) is still to be written.

## What is missing for a complete GEMs-v0

Senses, contact between limbs and falls were added on 2026-12-24.

1. Catching itself while walking or carrying, turning, stairs and uneven floor, rising from the floor. Falls diagonally, while walking, and after a step that was not enough.
2. The fingers of the hands, and grip; a camera that reads, a pen that writes, and a simulated room with things in it.
3. Heat and charge: the modules' losses, and the pack running down.
4. The outer form, from the [concept](../design/concept/README.md).
