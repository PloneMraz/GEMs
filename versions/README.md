# Versions

GEMs comes in versions, from a basic body to a more capable one (Plone, 2026-12-24). Each asks more of the body than the one before.

| Version | What it is for | Where it is declared | State |
|---|---|---|---|
| **GEMs-0** | The basic body: it moves, and does a few everyday things, such as grasping, carrying, reading, writing | [`gems-0/`](gems-0/README.md), as what differs from GEMs-1 | Runs in simulation: stands, squats, lifts, walks, falls. Grasping, reading and writing are not modelled |
| **GEMs-1** | The higher body: it meets more requirements — armour, heavier loads, running, touch over the whole body | [`spec/`](../spec/README.md), and the design at one point of it in [`hardware/`](../hardware/README.md) | On paper: parts partly selected, CAD begun |
| **Upgrades** | Ideas past GEMs-1. One gets a version number only when it is taken in | [Below](#upgrades-past-gems-1), each in the chapter that states it | Recorded; no place is reserved for them |

None of them has been built.

**GEMs-1 is the body the documents called "the reference design" or "the reference" until 2026-12-24**, and "the baseline" in the shell's chapter; where those words remain, they mean GEMs-1. GEMs-0 was "the simulation prototype". A version is a design; a unit, GEMs01 or GEMs02 in the [glossary](../spec/glossary.md), is one body with an identity of its own.

## What separates them

| | GEMs-0 | GEMs-1 |
|---|---|---|
| Height, joints | 1.65 m, 31 | the same |
| Body | 82.9 kg | 102.3 kg |
| Gait the legs are sized to | walking | running at 2.5 m/s |
| One hand, arm level | 5 kg | 15 kg |
| Two hands, against the chest | 10 kg | 20 kg |
| Protection | impact protectors under a 2 mm plastic cover | impact protectors under an armour shell |
| Touch over the body | none | a bought tactile skin |
| Pack | 48 cells, 1.93 kWh, 1.94 h | 60 cells, 2.42 kWh, 1.97 h |

The two share one skeleton, one catalogue of joint modules and one hip, so a change to those in `hardware/` changes both. What holds for every version is the [invariant pillar](../spec/01-architecture.md#the-invariant-pillar-the-controller-is-off-the-body): the controller is off the body.

**Open: which of GEMs-1's other requirements GEMs-0 keeps.** The specification was written for GEMs-1 and has not been gone through chapter by chapter for GEMs-0: smell, taste, radio sensing, the face, the audit surface, the dock and sleep are undecided there.

## Upgrades past GEMs-1

| Idea | Stated in |
|---|---|
| Skin that heals itself | [spec 04.7](../spec/04-shell.md#self-healing-skin) |
| Stiffness that changes on command | [spec 04.7](../spec/04-shell.md#programmable-stiffness) |
| Colour that changes | [spec 04.7](../spec/04-shell.md#colour) |
| Touch over the whole body at the density of spec 05.2, and touch in the face | [spec 04.7](../spec/04-shell.md#whole-body-touch-at-the-density-of-052), [04.6](../spec/04-shell.md#46-touch-at-the-hands-and-face) |
| Padding that stiffens under impact | [spec 04.7](../spec/04-shell.md#responsive-padding) |
| Rescue in house fires and in water | [spec 04.7](../spec/04-shell.md#civil-rescue-in-fires-and-water) |
| A shell that takes a fire itself | [spec 04.7](../spec/04-shell.md#fighting-fire-directly) |
| Wheels under the feet, an open study | [plan R-1](../plan/PLAN.md#r--open-research) |

An upgrade is a later revision, not a part added to a finished body: taking one in means running the [mass loop](../spec/02-structure-and-motion.md#21-the-mass-loop) again.
