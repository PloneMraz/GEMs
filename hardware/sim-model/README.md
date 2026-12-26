# Simulation model

A URDF of the GEMs body, generated from the declared kinematic configuration, at GEMs-v0's mass. It has GEMs-v0's one waist joint, arm and foot since 2026-12-25 ([plan D-23](../../plan/PLAN.md#3-decisions-that-block-everything-else)); GEMs-v1 keeps its spine of three coupled segments, which its CAD takes from this script and [`raised.py`](../../versions/v1/raised.py); no URDF of it is kept.

| File | Contents |
|---|---|
| [`generate_urdf.py`](generate_urdf.py) | The generator, and the audit that holds the model to the declaration |
| `gems.urdf` | Generated output — 32 links, 31 joints, all actuated, one box or cylinder for each segment. Do not hand-edit |
| [`generate_looks.py`](generate_looks.py) | Dresses the same body in the shapes it is drawn with: [the two looks](#two-looks-without-the-shell-and-with-it). Needs numpy |
| `gems-frame.urdf`, `meshes/frame/` | Generated output — the body without its shell, every part of [the frame](../mechanical/frame/README.md) in its place, and hands whose fingers move. Do not hand-edit |
| [`meshes/hand/`](meshes/hand/README.md) | The Linker Hand O6's own shape, its maker's work under Apache-2.0, made light by [`reduce_hand.py`](reduce_hand.py) |
| `hand-shapes.json` | The hand's joint angles open, as a fist and round a 32 mm handle, written by [`hands.py --shapes`](../simulation/hands.py) |

```bash
python3 hardware/sim-model/generate_urdf.py            # write gems.urdf
python3 hardware/sim-model/generate_urdf.py --check    # audit only
python3 hardware/sim-model/generate_urdf.py --mass 82.4 --out X.urdf   # the same body at another mass
python3 hardware/sim-model/generate_looks.py           # write gems-frame.urdf and its meshes; --check compares only
```

Python 3; `generate_urdf.py` needs the standard library only.

## Two looks: without the shell and with it

`gems.urdf` is made to be computed with, and draws each segment as one block. To look at, Plone asked for two more (2026-12-26):

| File | Shows | State |
|---|---|---|
| `gems-frame.urdf` | The body without its shell: the solids of [`gems-frame.step`](../mechanical/frame/gems-frame.step), coloured by kind, turning with the joints; the two boxes that stand for the hands there are the hands themselves here | here |
| `gems-shell.urdf` | The body in its shell | waits for the shell ([plan M-8, ID-2 and ID-7](../../plan/PLAN.md)) |

The body underneath is the same: joints, limits, masses and collision shapes are those of `gems.urdf`, and the script checks it. It also puts all 31 joints in 40 random postures and compares where every part stands with [`frame.py`](../mechanical/frame/frame.py).

- **The hands have fingers.** Each is the Linker Hand O6 in its [maker's shape](meshes/hand/README.md), on the joints of its [maker's model](../simulation/hand/README.md): six driven joints a hand, so 43 in all, and five more that follow them through `<mimic>`. `hands.py --check` compares where every finger part stands with the simulation. In `hand-shapes.json`, the fist and the hand round a handle are where the fingers came to rest in the simulation. They show the hand's shape; what it can hold is on the [simulation's page](../simulation/README.md#how-it-holds-things).
- **Ten joints more, none of them driven.** The cranks and rods of hip roll and ankle pitch are links of one gram that follow their joint through `<mimic>`. A program that ignores `<mimic>` leaves them standing still or loose; use `gems.urdf` there.
- **Cables do not bend.** Each piece moves with the link it is fixed to, in the shape it has standing.
- **Meshes** are STL in metres, one file for each link and kind of part, named by a path relative to the URDF. Keep `meshes/` beside it. Modules are their envelopes, and plates and brackets illustration, as in the frame.

## Generated, not written

The model is produced from [`../kinematics.md`](../kinematics.md) rather than authored beside it. A hand-written URDF is a second declaration of the same facts, and two declarations drift: the file says 0.74 m reach, the document says something else, and nobody notices until a controller is tuned against the wrong one.

The audit closes that loop. It recomputes the model's own properties and compares them to the declaration:

```
  core DOF             31         expected 31         ok
  one waist joint      True       expected True       ok
  mech covers soft     True       expected True       ok
  total mass kg        77.9       expected 77.93      ok
  reach m              0.741      expected 0.741      ok
  standing height m    1.75       expected 1.75       ok
  drawn height m       1.75       expected 1.75       ok
  drawn segments       16         expected 16         ok
  torso above waist    True       expected True       ok
  feet point forward   True       expected True       ok
  joints move as named True       expected True       ok
```

The first three check the structure: 31 actuated joints, the trunk's three axes at one waist joint, and mechanical travel at least as wide as the soft limit everywhere. The next three add up declared figures. The next four measure the geometry actually written — the boxes and cylinders a viewer draws in the zero pose — because a model can have every length right and still draw the torso below the waist. The last drives each limb joint to its limits, on both sides, and checks by forward kinematics that it moves the way its name says: the elbow brings the hand forward, the knee folds the shin back, abduction carries a limb outward, and the larger half of each asymmetric range points the way the human one does. Those asymmetries are checked against the soft limits — the human profile — not against the mechanical travel, which is wider by design.

A mismatch exits non-zero. If the declaration changes, regenerate; if the generator disagrees with the declaration, one of them is wrong and the audit says which figure.

## What is estimated — which is most of it

No mechanical design exists, so nothing here is derived from one.

| Quantity | Where it comes from | What that costs |
|---|---|---|
| **Segment masses** | Anthropometric fractions for a human of the same height | A robot is not a human. Actuators concentrate mass at joints and the battery sits in the torso, so the real distribution differs — the torso fraction here is understated |
| **Inertia tensors** | Solid cylinders for limbs, boxes for torso, pelvis, head, feet | Real segments are shells around voids. The tensors are the right order and the wrong number |
| **Joint limits** | Two tiers ([kinematics §1.5](../kinematics.md#15-range-of-motion-mechanism-not-biology)): `<limit>` is the mechanical-travel **target**, `<safety_controller>` the human range as the default soft profile | The travel actually achieved is `⟦IMPL⟧` until the mechanical design; the soft limits' gains are placeholders |
| **Segment radii and widths** | Proportion, not structure | Nothing has been sized to carry a load |

Segment **lengths**, **joint count** and **arrangement** are the exceptions: those are declared, not estimated.

### What the model is therefore good for

Reach and workspace, self-collision geometry, gait topology, controller bring-up, and anything that depends on *where the joints are*.

### What it is not good for

Impact, precise torque prediction, energy per step, or any claim about stability margins — all of which depend on true inertia. Those wait for `hardware/mechanical/`, and using this model for them would produce confident numbers about a body that does not exist.

## Model notes

**The links between the axes of one joint carry 1 g each.** URDF gives every joint a child link, so a three-axis shoulder needs two massless links between the torso and the upper arm, and the waist needs two. Some tools reject exactly-zero mass, so they carry a gram. They carry no geometry: each segment is drawn once, on the link that holds its mass.

**Axes follow the URDF convention** — x forward, y left, z up. The zero pose stands upright with arms at the sides and palms facing the thighs; the torso and head extend upward from their joints, every other segment hangs below its own. Joint angles follow the right-hand rule about each axis, so flexion that carries a limb forward is negative, and roll and yaw limits are mirrored between the left and right sides.

**Colours are for telling parts apart,** not a surface finish: left limbs are orange, right limbs blue, alternating light and dark along each limb, with the pelvis, torso and head in greys. Shading is the viewer's, not the file's.

**The trunk turns at one waist joint** ([plan D-23](../../plan/PLAN.md#3-decisions-that-block-everything-else)): lateral bend, then pitch, then yaw, each driven by its own actuator, with nothing coupled. Lateral bend stops at 20° to each side, where the frame stops it ([kinematics §1.5](../kinematics.md#15-range-of-motion-mechanism-not-biology)). GEMs-v1's coupled spine is in [kinematics §1.4](../kinematics.md#14-the-trunk-is-a-spine-not-a-waist).

**The root is `pelvis`,** floating. Attach it to a world frame in whatever simulator you use; the model does not assume one.

**Hands are one rigid link each**, a box of the length and width of GEMs-v0's hand held open, without its thumb ([kinematics §1.2](../kinematics.md#12-hands-and-why-they-are-counted-apart)). The fingers are left to the [maker's own model](https://github.com/linker-bot/linker-sim-assets), so `gems.urdf` carries the core 31 DOF; `gems-frame.urdf` has them, [to look at](#two-looks-without-the-shell-and-with-it).
