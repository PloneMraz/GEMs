# Simulation prototype

A lower-spec variant of the GEMs body, made to be complete and to run in a simulated world. The reference body of [`spec/`](../../spec/) and [`hardware/`](../../hardware/) stays the goal and is not changed by anything here.

[![The prototype running its tasks in simulation](media/gems-sim.webp)](media/gems-sim.webm)

*Simulation. The [film](media/gems-sim.webm) shows all eight tasks. The dark drums are the bought joint modules at their places; the coloured shapes are the simulation's segments, not a design of the outer form.*

> [!IMPORTANT] **This is a paper design.** Nothing here has been built. A task done in this simulation says that the body, as declared, can do it with a controller that knows everything about it. It does not say that a built one would.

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
| [`simulate.py`](simulate.py) | The tasks and the controller that drives them. Needs `mujoco`, `numpy`, `scipy` |
| [`results.csv`](results.csv) | Generated: per task and joint, the peak and RMS torque and the speed, against the module's |
| [`media/`](media/) | The film, and a still from it |

```bash
python3 variants/sim-prototype/prototype.py --check      # audit the declaration and the model
python3 variants/sim-prototype/simulate.py               # run every task, about half a minute
python3 variants/sim-prototype/simulate.py walk          # run one
```

## What it does

All eight tasks are done (MuJoCo 4.0.1, 2026-12-24). The three right-hand columns are the joint that came nearest its module's limit. A task fails if the body falls or if any joint turns faster than its module can at 40.8 V.

| Task | Peak torque | RMS over continuous torque | Speed |
|---|---|---|---|
| Stand still | knee 13% | knee 41% | — |
| 5 kg in one hand, raised to arm's length, held, lowered | shoulder pitch 35% | shoulder pitch 69% | shoulder pitch 12% |
| Squat 0.30 m with 10 kg at the chest, and up | knee 30% | knee 73% | knee 9% |
| Standing, 200 N forward on the chest for 0.1 s | ankle pitch 14% | knee 39% | neck pitch 35% |
| Standing, 250 N sideways for 0.1 s | ankle roll 42% | knee 48% | ankle roll 23% |
| Walk 16 steps at 0.42 m/s, stop | knee 47% | knee 66% | knee 37% |
| The same walk, 80 N sideways for 0.1 s | ankle roll 51% | knee 66% | knee 37% |
| Walk 16 steps at 0.75 m/s, stop | hip yaw 77% | knee 85% | knee 77% |

**Where it stops**, from a sweep on the same day, not in `results.csv`:

- Standing, it takes 225 N forward for 0.1 s and falls at 250; 300 N sideways and falls at 325. It does not step to catch itself.
- Walking at 0.42 m/s, it takes 120 N to either side, the most tried in both directions; at 150 N it fell to one side.
- Steps of 0.50 m at 0.6 s, with the legs nearly straight, turn the knee past its module's speed: that walk stays up and is not counted.

**Hip yaw is what fast walking runs short of.** Without arm swing, steps of 0.40 m at 0.6 s take the whole 75 Nm of its module, and longer ones fall; swinging the arms against the legs brings them back. This is this controller's gait, with flat feet and the pelvis held square, so it is a reason to look again and not a finding against the module.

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

The limbs do not collide with one another in the model; only the floor is felt. The hands are one rigid piece each, and a load is fixed to them.

**The controller is a test driver, not GEMs' controller.** It reads the simulator's true state, with no sensor, delay or noise, and knows every mass, the held load included. The Main Controller is out of this repository's scope ([spec 00](../../spec/00-scope-and-criteria.md)), and the balance loop of [`firmware/`](../../firmware/ARCHITECTURE.md) is still to be written.

## What is missing for a complete prototype

1. Senses: joint, inertial and sole-force readings with noise and delay, and the controller fed from them alone.
2. Limbs that collide, and a fall that ends in a safe posture.
3. A step to catch itself, turning, stairs and uneven floor, rising from the floor.
4. Hands that grip, and a simulated room with things in it.
5. Heat and charge: the modules' losses, and the pack running down.
6. The outer form, from the [concept](../../hardware/design/concept/README.md).
