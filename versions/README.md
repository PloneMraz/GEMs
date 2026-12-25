# Versions

**GEMs-v0 is the root.** Its specification is [`spec/`](../spec/README.md), and it is a basic one: what a body needs for the experience of moving, of interacting, and of a few basic activities. Every later version is an upgrade of it, made by raising the specification (Plone, 2026-12-24), step by step.

| Version | What it is for | Where it is declared | State |
|---|---|---|---|
| **GEMs-v0** | Moving, interacting, and a few basic activities: grasping, carrying, reading, writing | [`spec/`](../spec/README.md) | On paper. In [simulation](../hardware/simulation/README.md) it stands, squats, walks, holds a thing by its fingers and carries it, catches itself by a step when pushed while standing, and falls; reaching for things, reading and writing are not modelled |
| **GEMs-v1** | The same body asked for more: armour, heavier loads, running, touch over the whole body, more senses, a dock and long sleep | [`v1/`](v1/README.md): what it raises | On paper: parts partly selected, CAD begun |
| **Upgrades** | Ideas past GEMs-v1. One gets a version number only when it is taken in | [`upgrades.md`](upgrades.md) | Recorded; no place is reserved for them |

None of them has been built. A version is a design; a unit, GEMs01 or GEMs02 in the [glossary](../spec/glossary.md), is one body with an identity of its own.

## What holds in every version

- **The controller is off the body** ([01](../spec/01-architecture.md#the-invariant-pillar-the-controller-is-off-the-body)), and so are the [audit surface](../spec/06-audit-surface.md), what the [on-body code](../spec/07-firmware-and-software.md) must guarantee, and the [platform contract](../spec/08-platform-contract.md).
- **31 joints at the same places of the body**, one catalogue of joint modules and one hip. GEMs-v0's trunk turns at one waist joint since 2026-12-25 (plan D-23), GEMs-v1's still at three coupled segments. Its height is 1.75 m since 2026-12-25 (Plone, [plan D-22](../plan/PLAN.md#3-decisions-that-block-everything-else)); GEMs-v1's mass and modules were reckoned at 1.65 and have not been reckoned again, so its pages and tools still hold 1.65.
- **The mass loop** ([02.1](../spec/02-structure-and-motion.md#21-the-mass-loop)): raising the specification means running it again, never adding a part to a finished body.

## How a version is declared

A version states what it raises, from what to what, and what follows. What it does not mention is the root's. What the tools need of it is in the version's `raised.py`, so both versions run on one arithmetic. A chapter it raises has the root chapter's file name and section numbers, so the two can be read side by side.

## Where the move stands

Until 2026-12-24 the repository was written for GEMs-v1 alone, which its documents call "the reference design", "the reference" or "the baseline". `spec/` now speaks for GEMs-v0, and so do the tools: sizing, mass budget, bill of materials, URDF, CAD, simulation. For GEMs-v1 the same tools take the figures of [`v1/raised.py`](v1/raised.py) in their place. **Still GEMs-v1's: the reasoning in the documents of `hardware/`, and the [`plan/`](../plan/PLAN.md).**
