# Hardware

The body itself, as a design. The skeleton, the catalogue of joint modules and the hip are those of every [version](../versions/README.md).

**The rest of this directory still follows GEMs-v1**, whose raised specification is in [`versions/v1/`](../versions/v1/README.md), and is to be turned to GEMs-v0, the root of [`spec/`](../spec/README.md): the module sizing, the bill of materials, the URDF's masses and the CAD. Only [`simulation/`](simulation/README.md) is GEMs-v0's already. In these documents "the reference", "the reference design" and "spec 02" to "spec 05" mean GEMs-v1 and its chapters.

| Document | Contents | Status |
|---|---|---|
| [`kinematics.md`](kinematics.md) | Degrees of freedom, their arrangement, reach and segment lengths | ✅ |
| [`mechanical/`](mechanical/) | Material and mechanism selection, sourced. CAD begun: the skeleton of plan M-1, generated from the kinematics and audited against the URDF, in [`mechanical/skeleton/`](mechanical/skeleton/); the joint modules drawn and laid out in [`mechanical/modules/`](mechanical/modules/) | ◐ selection done, skeleton and module layout generated |
| [`electrical/`](electrical/) | Actuator, power, compute and bus selection, sourced, with joint-by-joint actuator sizing | ◐ selection done |
| [`sim-model/`](sim-model/) | URDF generated from the kinematics, with an audit that holds it to the declaration | ✅ |
| [`simulation/`](simulation/README.md) | GEMs-v0 declared, generated as a MuJoCo model and run through its tasks and falls | ◐ eight tasks and three falls done; grasping, reading, writing, catching itself and rising to come |
| [`design/`](design/) | How the body looks and what it can express: concept art now; industrial design and expression to follow (plan ID) | ◐ concept art |
| [`bom/`](bom/) | EBOM, MBOM and SBOM generated from the kinematics and checked against each other; approved manufacturer list with source and price where verified | ◐ 225 parts, one priced |

## Specification and design

The two are kept apart on purpose.

**The specification declares ranges**, because structure, actuation and energy sit on one coupled loop and fixing one figure fixes the rest — so it publishes the curve and leaves the point to whoever operates the body.

**This directory declares a point.** Joint count is not a range: a body has the joints it has. Reach is not a range: an arm is as long as it is. Those belong here, and they are stated as chosen, not derived.

A different configuration satisfying the same envelopes is a different body, not a wrong one.

## What was closed here

The joint count **40** and the reach **0.70 m** were load-bearing in three places — the proprioception channel, the full-tier log rate, and the shoulder torque table — before any chapter declared them. [`kinematics.md`](kinematics.md) declares them, and shows what the figure would be under the minimum and maximum hand configurations so that the choice is visible rather than buried.

## Why the rest waits

`hardware/mechanical/` and `hardware/electrical/` need parts: an actuator, a reducer, a structural alloy, a bus. Choosing them is design work, and none of the specification's `⟦IMPL⟧` constants that depend on them — actuator mass fraction, joint current loop rate, permitted timestamp skew, thermal envelope — can be closed before they are chosen.

[`sim-model/`](sim-model/) needed less, and is done: kinematics were declared, so the model is generated from them with estimated masses and inertias. It is good for reach, workspace and gait topology, and **not** good for impact or torque prediction — those need true inertia, which needs a mechanical design. The README there says which is which rather than leaving a user to find out.

**Why the simulation model lives under hardware rather than beside it.** It is not a model in its own right; it is a model *of* this body, and its inertias come from the mechanical design. Kept apart, the two drift and the simulation quietly starts lying about the thing it claims to represent. Kept adjacent, the coupling is visible and a change to one is an obvious prompt to check the other.
