# Simulation prototype

A lower-spec variant of the GEMs body, made to be complete and to run in a simulated world. The reference body of [`spec/`](../../spec/) and [`hardware/`](../../hardware/) stays the goal and is not changed by anything here.

[![The prototype running its tasks in simulation](media/gems-sim.webp)](media/gems-sim.webm)

*Simulation. The [film](media/gems-sim.webm) shows all eleven tasks. The dark drums are the bought joint modules at their places; the coloured shapes are the simulation's segments, not a design of the outer form.*

> [!IMPORTANT] **This is a paper design.** Nothing here has been built. A task done in this simulation says that the body, as declared, can do it with sensors as good as assumed here and a controller that knows its declared masses. It does not say that a built one would.

## What it asks for, and what it does not

Decided by Plone, 2026-12-24: no heavy lifting, no fire, no stab protection; a design on paper, as a separate variant, to operate in a simulated world. The figures that follow from that are choices.

| | Reference | Prototype |
|---|---|---|
| Height, joints | 1.65 m, 31 | the same |
| Body | 102.3 kg | **82.9 kg** |
| Protection | armour shell, 7.8 kg | a 2 mm plastic cover, 2.2 kg; the impact protectors stay |
| One hand, arm level | 15 kg | 5 kg |
| Two hands, against the chest | 20 kg | 10 kg |
| Gait the legs are sized to | running at 2.5 m/s | walking |
| Pack | 60 cells, 2.42 kWh, 1.97 h | 48 cells, 1.93 kWh, 1.94 h, at the same 12 W/kg |
| Fixed mass | 20 kg | 15 kg, the bottom of [spec 02.5](../../spec/02-structure-and-motion.md#25-mass-envelope)'s band; no whole-body tactile skin |

The modules are the reference's, all from its catalogue, but at three joints: the knee and ankle pitch take the hip's EC-A10020-P2-24, and trunk yaw the EC-A4315-P2-36. They hold every check of [`actuator_sizing.py`](../../hardware/electrical/actuator_sizing.py) with the variant's demands, and still hold at 5% over the body's mass. The hip is unchanged, so its open question, where the hip roll bearing goes, is shared with the reference.

## Files

| File | Contents |
|---|---|
| [`prototype.py`](prototype.py) | The declaration: what the variant asks for, its masses, its modules. Generates the model and audits it. Standard library only |
| [`gems-sim.xml`](gems-sim.xml) | Generated MuJoCo model. Do not hand-edit |
| [`senses.py`](senses.py) | The sensors with their errors, and the estimate of the body's motion made from them |
| [`simulate.py`](simulate.py) | The tasks and the controller that drives them. Needs `mujoco`, `numpy`, `scipy` |
| [`results.csv`](results.csv) | Generated: per task and joint, the peak and RMS torque and the speed, against the module's |
| [`falls.csv`](falls.csv) | Generated: how fast head, trunk and hands met the floor, bracing and with dead motors |
| [`media/`](media/) | The film, and a still from it |

```bash
python3 variants/sim-prototype/prototype.py --check      # audit the declaration and the model
python3 variants/sim-prototype/simulate.py               # run every task, under a minute
python3 variants/sim-prototype/simulate.py walk          # run one
```

## What it does

All eight tasks are done, and all three falls end lying still (MuJoCo 4.0.1, 2026-12-24). The three right-hand columns are the joint that came nearest its module's limit. A task fails if the body falls, if any joint turns faster than its module can at 40.8 V, or if anything but a sole touches something, the ankle drum below excepted.

| Task | Peak torque | RMS over continuous torque | Speed |
|---|---|---|---|
| Stand still | knee 21% | knee 42% | — |
| 5 kg in one hand, raised to arm's length, held, lowered | shoulder pitch 38% | shoulder pitch 68% | shoulder pitch 12% |
| Squat 0.30 m with 10 kg at the chest, and up | knee 36% | knee 73% | knee 9% |
| Standing, 200 N forward on the chest for 0.1 s | ankle roll 27% | knee 40% | neck pitch 37% |
| Standing, 250 N sideways for 0.1 s | ankle roll 45% | knee 49% | ankle roll 24% |
| Walk 16 steps at 0.43 m/s, stop | hip yaw 77% | knee 63% | knee 39% |
| The same walk, 80 N sideways for 0.1 s | hip yaw 77% | knee 63% | knee 39% |
| Walk 16 steps at 0.75 m/s, stop | hip yaw 100% | knee 82% | knee 86% |

The errors of the sensors, the masses and the torques are drawn from a seed. `results.csv` is one draw; the seven tasks beyond standing still were also done with two others.

**Where it stops**, from sweeps on the same day, not in `results.csv`. Each push lasts 0.1 s, on the chest:

| | Held in every draw | Held in some | Never held |
|---|---|---|---|
| Standing, forward (3 draws) | 200 N | 225 N, 2 of 3 | 250 N |
| Standing, backward (3 draws) | 250 N | 300 N, 1 of 3 | 325 N |
| Standing, to the left (3 draws) | 250 N | 300 N, 2 of 3; 325 N, 1 of 3 | not reached |
| Walking at 0.43 m/s (2 draws) | 80 N to either side, 120 N to the right | — | 120 N to the left |

- It does not step to catch itself.
- **Delay.** From a reading to its torque takes 4 ms here. In one draw, standing against 200 N, walking and fast walking were all done at 8 ms; at 10, the reflex deadline of [`firmware/`](../../firmware/ARCHITECTURE.md), fast walking turned a knee past its module's speed; at 13 fast walking fell, and the other two were still done.
- Steps of 0.50 m at 0.6 s, tried before the sensors were modelled, turn the knee past its module's speed.

**Hip yaw is what fast walking runs short of.** Without arm swing, steps of 0.40 m at 0.6 s take the whole 75 Nm of its module, and longer ones fall; swinging the arms against the legs brings them back. With the sensors, steps of 0.40 m at 0.5 s reach the whole 75 Nm for a moment even with the arms swinging. This is this controller's gait, with flat feet and the pelvis held square, so it is a reason to look again and not a finding against the module.

## What it senses

The controller reads the sensors and nothing else of the simulated world. The body's own picture of itself is the declared one, while in the world every link weighs up to 5% more or less, with its centre up to 5 mm off, and every module gives up to 2% more or less than it was asked. **No sensor of the body has been chosen** ([BOM](../../hardware/bom/README.md): GEM-13030, GEM-16040, GEM-17040); these are figures of comparable parts, or assumptions.

| Reading, every 1 ms | Error | Where it comes from |
|---|---|---|
| Joint angle, 31 | fixed, within ±0.1°; noise 0.01° | ENCOS manual V3.13: position error under 0.1°, limited by the encoder. The noise is assumed |
| Joint speed, 31 | noise 0.02 rad/s | Assumed |
| Turning rate, in the chest | 0.014 °/s/√Hz; fixed, within ±1 °/s, averaged out over 1 s of standing held still | [Bosch BMI088 flyer](https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmi088-fl000.pdf). [Xsens' MTi-630](https://www.xsens.com/hubfs/MTi%20product%20leaflet_07022025_MTi-630.pdf) has half the noise |
| Acceleration, in the chest | 230 µg/√Hz; fixed, within what tilts level by 0.2° on each axis | Noise from the same flyer, the worse of Bosch's two figures (its product page has 175); 0.2° is the roll and pitch accuracy of the MTi-630 |
| Force under each sole | up to 5% in scale; noise 5 N | Assumed; no comparable part looked up |
| Delay | 4 ms: 1 to acquire, 2 for the balance loop, 1 for the drive | The first two from [`firmware/`](../../firmware/ARCHITECTURE.md); the drive's is assumed |

A Kalman filter carries the chest's motion on the inertial unit and corrects it by the feet that stand, after [Bloesch et al., RSS 2012](https://www.roboticsproceedings.org/rss08/p03.pdf). Tilt stays within 0.7° of the truth in every task that is not a fall, and the speed of the pelvis within 0.17 m/s. Where the body is on the floor drifts, as it must without eyes: 41 mm after 4.5 m, 98 mm after 5.7 m. With the gyro dead, the sole sensors dead or every encoder 3° off, the same walk falls.

## What it touches

Segments, module drums and held loads collide with one another and with the floor, but for parts that share a joint. The skeleton draws the trunk as one box 320 mm wide, inside which the hanging upper arms would stand; the variant's two lower trunk segments are 250 mm wide.

**The ankle pitch drum has 4 mm of air under it.** It is 124 mm across and 85 long, centred on the ankle, 66 mm above the floor. That leaves 4 mm for the sole beneath it, and it meets the floor when the shank leans about 6° to the side, where ankle roll is declared to travel 20°. It brushed the floor in four of the eight tasks. The reference's RMD-X12-P20-320 has the same envelope and the same place, so the question is the reference's too, and is open.

## How it falls

The body takes a fall as certain when the point it is toppling over leaves the soles by 50 mm while it stands, or its plan by 160 mm while it walks, or when the chest leans 30°. It then folds into a posture for the side it falls to, holds it 1.5 s and lets go over 1 s, so that it ends lying with no torque at all: a posture that holds itself, as [spec 07.3](../../spec/07-firmware-and-software.md) asks. The postures were found by trial in this simulation.

How fast each part met the floor, m/s, against the same push with the motors dead from the moment the fall was noticed:

| Pushed over | Head | Trunk | Hands |
|---|---|---|---|
| Forward, 350 N | **1.03** against 2.94 | 0.00 against 0.00 | 2.47 against 1.94 |
| Backward, 400 N | **0.00** against 1.61 | 0.52 against 1.87 | 2.99 against 1.91 |
| Sideways, 450 N | **0.18** against 1.33 | 0.00 against 0.78 | 3.70 against 2.85 |

Four further draws, with pushes from 0.9 to 1.15 of these, held up forward (head 0.24–0.98 against 2.62–3.29) and backward (0 against 1.84–3.02). The rest is not solved:

- **To the side** the head struck at 0–0.56 against 0.36–2.58, in two of eight falls a little harder than limp, and the trunk struck harder in three of the four falls to the left, up to 2.46.
- **Diagonally forward** no posture tried protects the head: it struck at 1.0–3.1, and going limp was as often gentler.
- **Pushed sideways while walking**, bracing did no better than going limp.
- **The hands take the blow**, at 2.5 to 3.7 m/s. Nothing here says that an RH56 class hand survives it.

These are speeds and not forces: the simulated bodies are rigid, without the impact protectors, so its forces would mean nothing. The floor also spins the wrists and the neck past their modules' speed.

## What is estimated

| Quantity | Where it comes from | What that costs |
|---|---|---|
| Modules: mass, torque, speed, place | Makers' sheets and the [module layout](../../hardware/mechanical/modules/README.md) | The best part of the model. The speed is scaled from 48 to 40.8 V |
| Torque against speed | A straight line from the peak at rest to nothing at top speed | No maker's curve is used |
| Rotor inertia | ENCOS manual V3.13; trunk roll's is assumed, its sheet gives none | — |
| Structure | 30% of the body, spread by human segment fractions, as solids | An estimate: no structure is designed |
| Fixed mass | 15 kg, part figures and allowances, listed in `prototype.py` | Not shown to be enough: the [bottom-up count](../../hardware/bom/README.md#the-fixed-mass-bottom-up-2026-11-23) has blanks |
| Friction in the joints, friction of the sole | Assumed | Reducer losses and heat are not modelled |
| Hip roll's parallelogram, the coupling of the trunk | Taken as ideal | Neither is designed |

The hands are one rigid piece each, and a load is fixed to them. The encoders read the joint itself: the backlash of the reducers, 10 to 20 arcmin in the ENCOS manual, is not modelled.

**The controller is a test driver, not GEMs' controller.** It knows the declared masses, the held load included, and when each foot is meant to land. The Main Controller is out of this repository's scope ([spec 00](../../spec/00-scope-and-criteria.md)), and the balance loop of [`firmware/`](../../firmware/ARCHITECTURE.md) is still to be written.

## What is missing for a complete prototype

Senses, contact between limbs and falls were added on 2026-12-24.

1. A step to catch itself, turning, stairs and uneven floor, rising from the floor. Falls diagonally and while walking.
2. Hands that grip, and a simulated room with things in it.
3. Heat and charge: the modules' losses, and the pack running down.
4. The outer form, from the [concept](../../hardware/design/concept/README.md).
