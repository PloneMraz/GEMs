# GEMs platform specification

This is the body's side of GEMs: what it consists of, what it can do, and what each capability costs. It does not specify the controller that operates the body (see [Scope boundary](../README.md#scope-boundary)).

These chapters are the specification of **GEMs-v0, the root version**: a basic one, for the experience of moving, of interacting, and of a few basic activities. Later versions raise it step by step, and say what they raise in [`versions/`](../versions/README.md); GEMs-v1 is the first.

Structure, actuation and energy sit on one coupled loop, so fixing any single figure fixes the rest. The specification states the loop, the requirements, and the body that closes it; how the body is used is chosen by whoever runs it, not here.

## Chapters

| # | Chapter | Site group | Contents |
|---|---|---|---|
| 00 | [Scope and acceptance criteria](00-scope-and-criteria.md) | overview | What must be true of anything in this specification, and the notation |
| 01 | [Architecture](01-architecture.md) | overview | The invariant pillar, and the application frame it serves |
| 02 | [Structure and motion](02-structure-and-motion.md) | hardware | Mass loop, convergence condition, protection, the module at each joint, loads, hands and fine work, static holds, motion envelope |
| 03 | [Energy](03-energy.md) | hardware | Cell and pack, energy measures, power states, charging by cable, power rails |
| 04 | [Shell](04-shell.md) | hardware | Impact padding, plastic cover, textile, touch at the hands, and ventilation with the limits on surface temperature |
| 05 | [Sensing](05-sensing.md) | hardware | The channels and what each is for, aggregate rate, and the on-body/off-body compute split |
| 06 | [Audit surface](06-audit-surface.md) | hardware | Attestation, audit log, low-power beacon, contact amplitude |
| 07 | [Firmware and software](07-firmware-and-software.md) | software | What runs on the body: responsibilities, rates, guarantees, link-loss behaviour, and the stop command |
| 08 | [Platform contract](08-platform-contract.md) | protocols | What an external processing loop requires of a body, and where this body supplies it |
| 09 | [Open constants](09-open-constants.md) | resources | Values deliberately left unfilled, and why |
| — | [Glossary](glossary.md) | resources | Technical terms, their standard sources, and repository terms still to review |

## Reading order

Chapters 00 and 01 set the terms; read them first. Chapters 02, 03 and 05 are mutually dependent — mass determines power, power determines endurance, endurance determines mass — and each states where it hands off to the others. Chapter 07 states what the on-body stack must do; chapter 08 is the one to read if you are checking this body against an external specification rather than building it.

> [!NOTE] **Nothing specified here has been built.** There is no money behind this work to buy parts with, so every figure in these chapters is derived or cited and none is measured on hardware. See the [repository README](../README.md) for what that does and does not mean.

## Status

All ten chapters are written; 02 to 05 were written anew for GEMs-v0 on 2026-12-24. Section numbers that a chapter skips belong to subjects only a later version raises. What is still open is in [09](09-open-constants.md).

The conformance protocol that turns chapter 08 from a map into a test lives in [`../protocol/`](../protocol/), in draft at v0.2, together with an assessment of this repository's simulated body against it.
