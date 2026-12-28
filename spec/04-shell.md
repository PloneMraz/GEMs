# 04 — Shell

GEMs-v0's shell protects the body from its own falls and protects people from its hot and moving parts. Every layer is bought, or is integration GEMs designs and a bought service makes ([`CLAUDE.md`](../CLAUDE.md) §2). Inside out: **impact padding and a plastic cover, which is the outermost surface**. It carries no armour, no tactile skin, no textile and no fire protection; those are what [GEMs-v1](../versions/v1/spec/04-shell.md) raises.

Sources are numbered as in [`hardware/mechanical`](../hardware/mechanical/README.md#6-references).

## 4.1 Impact padding

**Where a fall lands: certified protectors, held at EN 1621-1 Level 2** (provisional). In simulated falls of a 42 kg humanoid, damage "occurs mainly on the sides of the body" and high stress appears "near major joints, which tend to protrude and make early contact during a fall" [23]. **TM.**

| Zone | Bought | Anchor | Thickness | Mass |
|---|---|---|---|---|
| Knees, elbows (4) | D3O Diablo L2 elbow/knee, 227 × 144 mm [35] | EN 1621-1 Level 2 | 9.5 mm | 106 g each |
| Shoulders (2) | D3O Diablo L2 shoulder, 195 × 144 mm [35] | EN 1621-1 Level 2 | 9.5 mm | 95 g each |
| Hips (2) | D3O Diablo L2 hip, 178 × 130 mm [35] | EN 1621-1 Level 2 | 9.5 mm | 75 g each |
| Back (1) | D3O BP4 L1, size M, 496 × 259 mm [37] | EN 1621-2 Level 1 | 16 mm | 336 g |
| **The set** | | | | **1.10 kg** |

They are GEMs-v0's since 2026-12-25 (Plone, [plan D-20](../plan/PLAN.md#3-decisions-that-block-everything-else)); the level they are held at stays provisional until a fall model sizes it. Their maker states no highest temperature for them, and they lie over modules that reach 100 °C.

EN 1621-1 drops 5 kg onto the protector at no more than 50 J and passes Level 2 at a mean transmitted force under 20 kN [38][39] — read from a test house's summary, not from the standard. **Whether that stands for a fall of a 77.9 kg body is not shown.** In simulation the hands meet the floor at up to 4.0 m/s and the trunk at up to 2.6, and in straight falls the head hardly at all, with the postures found on 2026-12-25; on the 1.65 m body the head struck at up to 2.8 falling diagonally, which was not run again ([falls](../hardware/simulation/README.md#how-it-falls)); no force has been computed. **The chest now takes the blow of a forward fall, and it holds 24 cells**: what keeps them whole is open. **The head has no protector declared**: open.

**Kneeling.** The body works on one knee by preference ([02.6](02-structure-and-motion.md#static-holds)), so a knee's pad also carries a static load: up to the whole body's 0.76 kN, 0.88 with 12 kg. What carries it — the protector, a pad of its own or a cap on the structure — is `⟦IMPL⟧`, plan M-8.

**At pinch points, and between the cover and hot modules: foam**, Rogers BISCO HT-800, a silicone, **3.18 mm** thick, 1.12 kg/m² (Plone, 2026-12-25, plan D-20) [56]. It bears −55 to 200 °C and is UL 94 V-0. PORON XRD, the candidate before it, is a urethane; other PORON foams are held to 90 °C in continuous use [57], and a module's housing may reach 100. The area is `⟦IMPL⟧`.

**Under the seat: the same foam, 12.7 mm thick** (Plone, 2026-12-26). Two pads of 88 × 88 mm under the hips, on which the body sits, and two of 70 × 56 mm behind them, which touch before the pelvis' fans when it leans back or lies ([the seat](../hardware/mechanical/frame/README.md#the-seat)). Seated, each lower pad bears about 254 N, 33 kPa. They make sitting soft; they are no protector for a fall, and how hard the body may sit down is open.

**Foam alone does not make a safe surface.** By our own reckoning, with a module at 100 °C, a room at 40, foam and cover touching each other and the module, and 10 W/m²K outside, the plastic settles at about 80 to 83 °C: under the temperature at which it bends, and far over the 48 °C a hand may touch ([4.8](#48-ventilation-and-surface-temperature)). So the foam keeps parts apart where they must meet, and the air that flows between cover and module has to do the cooling.

## 4.2 Cover

A **1.8 mm plastic cover** gives the body its form and keeps fingers out of the joints. In the mass loop it is 2.5 kg: 1.18 g/cm³ over 1.17 m², 65% of a skin area of ~1.8 m².

**The plastic is Covestro's Bayblend FR3010** (Plone, 2026-12-25, [plan D-19](../plan/PLAN.md#3-decisions-that-block-everything-else)), a flame-retardant blend of polycarbonate and ABS, injection-moulded segment by segment by a bought service. Its maker states UL 94 V-0 from 1.5 mm up, so the cover's 1.8 mm is inside it; this version asks for no fire rating, and has one here ([mechanical ref 55](../hardware/mechanical/README.md#6-references)).

**It must not lie on a hot module.** It bends under load at 90 to 100 °C and softens at 108 to 110, and a module's housing may reach 100, so a gap or foam stands between them. How wide, the temperature it bears for years, whether it cracks in a fall, the drawing and the moulds, one for each shape, are open.

**Over the antennas it carries no metal**, neither in the plastic nor in the paint: they lie on its inside, across the top of the chest before and behind, and behind the head ([places](../hardware/mechanical/frame/README.md#the-parts-placed-last)).

## 4.3 Outer surface

**The cover is what is seen and touched.** GEMs-v0 has no textile over it (Plone, 2026-12-25, [plan D-21](../plan/PLAN.md#3-decisions-that-block-everything-else)): it has no skin that senses over the whole body for a textile to protect, and it does not go into harsh places. The textile comes with [GEMs-v1's skin](../versions/v1/spec/04-shell.md#43-outer-layer-tactile-skin-and-textile).

**The finished body is to look like the author's [concept art](../hardware/design/concept/README.md)** (Plone, 2026-12-25): a smooth, glossy white shell with thin panel lines, carried over the joints as well. The cover's size may change with the parts, its proportions may not, but for a little more width as long as the figure stays rather slender. The [frame](../hardware/mechanical/frame/README.md) is completed first and the cover drawn after it; the frame stands inside those proportions or up to a third outside, most at the wrist and the calf. It asks three things of the cover which it does not have yet:

- **It closes the joints itself.** The gaps between panels are to be too small for a finger, or closed another way, at every angle of the joint.
- **It covers more.** The mass loop counts 65% of the skin area. The whole of it would be about 3.8 kg in place of 2.5, and the body 79.9 kg in place of 78.0.
- **It holds the padding.** The protectors of 4.1 lie under the panels at the joints, and what holds them there is not drawn.

## 4.6 Touch

**Hands.** Asked: force in three axes at the fingertips and the palm. The hand chosen, the Linker Hand O6 ([02.6](02-structure-and-motion.md#hands-and-fine-work)), is bought with its maker's touch sensors at both. Neither the manual nor the seller says how many points they have, how fast they read, or whether they feel sideways force and not only pressure. The maker's own code of August 2025 reads an array of 12 × 6 points a finger, calls the palm not yet available, and has a request for sideways force, without saying which sensors answer it ([electrical ref 85](../hardware/electrical/README.md)): **open**, to be asked of the maker. If they feel pressure only, XELA's uSkin [21] is the part read that feels three axes — fingertips of 30 taxels at ~6.5 mm, 71 Hz; flat patches of 16 at 4.7 mm, 133 Hz — and whether it fits this hand is not known. **TM.**

**Everywhere else GEMs-v0 has no skin.** A touch on the arm, the trunk or the leg is known only through the torque it puts on the joints: that says something pushed and roughly how hard, not where, and a light touch is lost in friction. By the estimate of [electrical §6o](../hardware/electrical/README.md#6o-torque-from-the-motors-current--d-17-2026-12-24), the least that shows, friction alone counted, is about 5 N at the hand or the wrist, 20 N at the middle of the upper arm and 30 N at the chest. It is to be measured.

## 4.8 Ventilation and surface temperature

The body is ventilated: forced air enters through slots at the pelvis, passes the hot modules, and leaves at the upper back beside the spine, away from the head; the legs have local loops; the pack and the computer have a cool branch of their own. No liquid. The path was worked out for the heavier body ([GEMs-v1 04.8](../versions/v1/spec/04-shell.md#48-ventilation-and-surface-temperature)); the heat, the flow and the fans below are GEMs-v0's own ([electrical §6p](../hardware/electrical/README.md#6p-gems-v0s-heat-and-its-fans--d-18-2026-12-25)).

**Nine fans of one kind, and none of the modules' own** (Plone, 2026-12-25, [plan D-18](../plan/PLAN.md#3-decisions-that-block-everything-else)). Two draw in at the rear of the pelvis, two blow out at the upper back, one serves the computers, and each leg has two: one in the thigh for the knee, one in the calf for the ankle's modules, since no way was found for air past the knee ([the frame](../hardware/mechanical/frame/README.md#the-parts-placed-last)). There were seven until the calves were given theirs, the same day. In the trunk the cover is the duct, with one sheet between its two paths. The joints shed 479 W walking like people at 1.0 m/s and 722 on a robot's gait, the stress case, which asks 1.42 m³/min through the hips and trunk and 0.46 through a lower leg, half past the knee and half through the calf, for air that warms by 15 K; the computers' branch asks 0.94 for 10 K, and gets about 0.5 since the edge module's heat sink stands in it, which by our own estimate holds the module at 76 to 80 °C in air of 40 and asks for a filter of at least 190 cm² at that intake ([electrical §6p](../hardware/electrical/README.md#the-edge-modules-heat-sink-2026-12-27), 2026-12-27). The fans run from the regulated 24 V rail, before the main contactor, so they keep their speed as the pack empties and go on cooling after the motors are cut.

**The legs' four fans cannot be slowed** (found 2026-12-28): the cables that cross the hip have no core left for a fan's speed, so these four run at full speed whenever the 24 V rail is on. The pelvis' two have such a core, and one for their pulses. That a fan of this model runs at full speed with its speed lead open is read for others of its series only.

**Operating environment.** Ambient **20–40 °C**, indoors. No rain, no standing in water, no direct contact with strong heat. A replaceable filter behind each slot, checked before use.

**Water is to be kept away from it** (Plone, 2026-12-26). The cover has slots, and nothing under it is protected against water, so GEMs-v0 claims no IP rating, and carries a warning that says so.

| | |
|---|---|
| Taken to be harmless, not tested | Stepping on a wet patch; a damp cloth over the cover |
| To be kept from it | Splashes, spills, rain, washing, standing in water |
| Left to the drawing of the cover (plan M-8, M-11) | Slots shaped and placed so that drops running down the cover do not reach the electronics; where the warning stands |

**Surface temperature.**

| Surface | Limit | Source |
|---|---|---|
| Every surface a person may touch for more than a minute | **48 °C**, mandatory | IEC 62368-1 TS1, as UL's brief tabulates it [40] |
| Other surfaces | By the contact time expected there: 51 °C metal, 60 °C plastic for 10 s to 1 min; 60 and 77 °C for 1 to 10 s; 70 and 94 °C under 1 s | [40] |
| Palms and the front of the trunk | **≤ 36 °C**, or no more than 2 K above ambient when ambient is above 34 °C — a comfort target | Plone, 2026-11-24 |
| Any surface above its limit | Marked with ISO 7010 W017 [42] | — |

**Noise: at most 57 dB(A) at 1 m** from all the fans together (Plone, 2026-11-24). The nine chosen give 54.5 at full speed in free air, before ducts and louvres change it, and less when those that can be slowed run slower.

**Operating point: `⟦CTRL⟧`.**
