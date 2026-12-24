# Upgrades past GEMs-v1

Ideas already in the design that no version takes in yet, `UPG` in the plan and the bill of materials. One gets a version number when it is taken in.

An upgrade is not a module added to or taken off the body; it is a later revision that replaces a layer outright when the technology can meet it.

> **Taking one in means running the [mass loop](../spec/02-structure-and-motion.md#21-the-mass-loop) again with the components current at the time** — shell, pack and actuators together — because science and engineering do not advance one point at a time. If the loop closes, the upgrade is a new operating point; if it does not, the shortfall is paid in operating time or load margin — `⟦CTRL⟧`. No version reserves a place for any of them.

## Self-healing skin

Graphene–PEDOT:PSS polymer: heals in **seconds**, stretches to ~**600%**, and senses pressure, temperature and pH. **LAB**, published 2025. *Sourced.* It would be skin and sensor at once, feeding [05](v1/spec/05-sensing.md) directly.

## Programmable stiffness

| Mechanism | Modulus range | Speed | Maturity |
|---|---|---|---|
| **Magnetorheological** — fluid or elastomer | **2–30×** at ~1000 mT | **milliseconds** | **LAB/TM** |
| **Electrorheological** | **~16×** (stiffness 64 → 1065 mN·mm⁻¹, >1500% variation) | **tens of ms** | **LAB** |
| **Jamming** (granular or layer) | large, up to ~two orders | tens to hundreds of ms | **LAB** |
| **Shape-memory polymer** (thermal) | large | **seconds to minutes** | **TM** |
| **Piezoelectric / magnetostrictive** | small amplitude | **sub-millisecond** | **TM** |

*Sourced.* A real material changes **stiffness within a finite range**; it does not change state of matter. Magnetorheological operation needs ~1000 mT, and generating that across a large volume takes heavy coils, power and heat: **variable stiffness is a local capability, not a whole-body one.**

## Colour

| Axis | Reality | Maturity |
|---|---|---|
| **Colour** — electrochromic | **~1–5 seconds** typical; best large-area ~0.8 s to colour, 4.2 s to bleach. **Slows as area grows** | **LAB/TM** *(sourced)* |
| **Texture** | Limited — surface microstructure only, no rearrangement of matter | **LAB in part** |

> **Three response classes, and they must not be merged.** Stiffness changes in **milliseconds**; colour changes in **seconds**; shape changes through mechanical folding. A specification that folds all three into "morphing" promises a speed only one of them delivers.

**Volume-preserving morphing** is reduced to predefined folding and jointed mechanisms; solid matter does not rearrange on demand. **Mass-changing morphing is not achievable** and is not specified.

## Whole-body touch at the density of 05.2

Touch in the face goes with it ([GEMs-v1 04.6](v1/spec/04-shell.md#46-touch-at-the-hands-and-face)).

The layout of [GEMs-v1 05.2](v1/spec/05-sensing.md#52-tactile-layout) — ~300/cm² at the hands and face, ~20/cm² elsewhere, 1 kHz, ~460,000 points — and the readout it needs (plan E-7). Nothing on sale reaches it: the tactile skin of [GEMs-v1](v1/spec/04-shell.md#43-outer-layer-tactile-skin-and-textile) has about a seventh of the density at a seventeenth of the rate.

## Responsive padding

A non-Newtonian, fluid-based material that stays compliant in ordinary interaction and stiffens under impact; on a 42 kg humanoid it let the robot take repeated falls, from 3 m among them, without damage [23]. **LAB**, 2026; the abstract gives no thickness or mass.

## Civil rescue in fires and water

Group 3 of [GEMs-v1's frame](v1/README.md#application-frame), moved here on 2026-11-24 (Plone): rescue in house fires and in ordinary-depth water. With the robotics of today an independent author cannot build a body that serves it. What it would ask of the body, as far as this specification has met it:
- **Fire.** An outer protective garment over the shell, its textile to NFPA 1970 (2025), the standard for structural firefighting ensembles — an average char length of no more than 100 mm, an average afterflame of no more than 2.0 s, no melting or dripping [19] — and the body calling for support rather than fighting the fire. The garment covers the [ventilation slots](v1/spec/04-shell.md#48-ventilation-and-surface-temperature), so cooling stops while it is on: the time in a fire is the time the modules can store their heat. The temperature reaching the armour shell's face through the textile is not known: the fabric's data sheet gives flame spread and shrinkage, not heat transfer [27].
- **Water.** A ventilated body takes water in through its slots; wading needs protection against water that no version declares.

## Fighting fire directly

A shell that takes a fire itself, rather than through an outer garment (civil rescue above).

## Wheels under the feet

An open study, [plan R-1](../plan/PLAN.md#r--open-research): powered wheels let down for long travel on flat ground.
