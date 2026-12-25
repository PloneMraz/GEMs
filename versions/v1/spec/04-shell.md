# GEMs-v1: 04 — Shell

> What GEMs-v1 raises: the cover becomes an armour shell, a tactile skin lies on it, and over both comes a textile that resists flame, which GEMs-v0 does without. Section numbers are those of [the root specification](../../../spec/04-shell.md); a figure here is GEMs-v1's. "The baseline" and "the reference" mean GEMs-v1.

The shell is set at what robotics can build today (2026-11-22): every layer is bought, or is integration GEMs designs and a bought service makes ([`CLAUDE.md`](../../../CLAUDE.md) §2). It has **three layers**, inside out — impact padding, an armour shell, and an outer layer of tactile skin under textile — and all three enter the same mass loop as everything else on the body. What is demonstrated only in the laboratory is not in it: it waits on the [upgrade path](../../upgrades.md), which replaces a layer outright when the technology can meet it, and the baseline reserves no place for it.

Sources are numbered as in [`hardware/mechanical`](../../../hardware/mechanical/README.md#6-references).

## 4.1 Impact padding

The protectors are [GEMs-v0's](../../../spec/04-shell.md#41-impact-padding), 1.10 kg as a set. What changes is the body that falls on them: 102.3 kg, under a hard shell. Whether a 50 J test stands for that is not shown either (plan M-8). The alternate at the limbs is D3O Ghost L2, 11 mm, 120 g at knee and elbow and 110 g at shoulder and hip [36]: 1.26 kg with the same back protector.

**Kneeling (2026-11-24).** The body kneels to work on one knee by preference ([02.6](02-structure-and-motion.md#static-holds)), so a knee's pad, the textile and any skin over it also carry a static load: about 700–760 N with no load in the hands and 820–890 N with 20 kg as computed at 107 kg of body, up to the whole body's 1.00 kN, 1.20 kN with 20 kg, for minutes at a time, over the knee module's Φ170 mm. The protectors are certified for impact, and their sheets give no static load: what carries it — the protector, a pad of its own or a hard cap on the structure beside the module — is `⟦IMPL⟧`, plan M-8.

The protectors are made to be worn by people; holding them on this body — in pockets of the textile, as garments hold them, or on GEMs' own fixings — is integration, for plan M-8. At the joints, where the armour shell stops (4.3), the limb protectors lie under the textile; the back protector lies under the armour shell's back panel.

**At pinch points, and between the shell and hot modules: foam.** A bought candidate, Rogers PORON XRD, comes in five densities, specific gravity 0.14–0.40 — **0.14–0.40 kg/m² per millimetre** of thickness [14]. GEMs-v0 has another since 2026-12-25, a silicone that bears 200 °C ([plan D-20](../../../plan/PLAN.md#3-decisions-that-block-everything-else)); which one GEMs-v1 takes is not decided. XRD's figures are typical values, and the data sheet says it should not be used to create a specification. Its thickness and the area it covers, and therefore its mass, are `⟦IMPL⟧` until plan M-8 sets them.

The padding also stands between the armour shell and anything hot. The shell's limit is set by its UHMWPE, not its aramid (4.2): UHMWPE fibre melts at 144–152 °C, and its recommended continuous use temperature is **70 °C or lower** [29] — a Dyneema figure, read for the same polymer until the vendor of SJ100-240H states its own — while the laminate is pressed at 125–135 °C [24]. The modules of [electrical §6e](../../../hardware/electrical/README.md) reach 100 °C in the thermal test read there, above that limit, so the padding must keep the shell below 70 °C where it lies over a hot module; the thickness that takes is `⟦IMPL⟧` until plan M-8 sets it. The limb protectors sit over the knee, elbow, shoulder and hip modules, and their data sheets state no upper service temperature and no conductivity, only "consistent performance across a wide range of temperatures" [35]: whether they can lie on a module at 100 °C, or need a gap or a layer under them, is `⟦IMPL⟧`, with the motors' cooling (plan M-11), since what keeps heat from the shell also keeps it in the motor.

## 4.2 Armour shell

Armour and shell are **one layer** (2026-11-22): a hybrid laminate moulded per body segment in one part. Plies of ultra-high-molecular-weight polyethylene (UHMWPE) take the handgun threat; aramid plies, co-moulded with them, take the spike, since no data for pressed UHMWPE against a spike has been found. The layer carries the group 5 protection of [02.4](02-structure-and-motion.md#24-protection) — NIJ HG2, the level NIJ 0123.00 names in place of IIIA [17], with NIJ 0115.00 spike level 1 — and gives the body its form under the textile. UHMWPE is chosen for mobility and mass. **TM** as a material and a process; the moulding is GEMs' drawing, made by an armour manufacturer (plan M-7).

| | Figure | Source |
|---|---|---|
| UHMWPE cross-ply for hard plates, Sinofibra SJ100-240H: NIJ 0101.06 IIIA, 9 mm and .44 Magnum, 24 plies; hot press or mould at 125–135 °C, 8–15 MPa | **5.80 kg/m²** — typical values from the vendor's own laboratory | [24] |
| Spike plies, aramid: NIJ 0115.00 spike level 1, as a bought soft panel | **1.42 kg/m²**, 2.0 mm | [16] |
| **The hybrid shell**, the two co-moulded | **7.22 kg/m²**, before surface finish and the cost of curvature | — |
| The mass loop | **7.5 kg/m²**, held (2026-11-22); 4% over the hybrid | [02.4](02-structure-and-motion.md#24-protection) |
| *For comparison:* bought hard plate, 100% polyethylene, IIIA and special threats (5.7×28 mm, 7.62×25 mm among them) stand-alone, 8.9 mm | 7.2–9.1 kg/m², a lower bound — computed from listed sizes and weights | [15] |
| *For comparison:* soft UHMWPE cross-ply, Sinofibra SJ400-130S, IIIA; soft multi-threat package, IIIA + spike 3 | 2.90–3.25 kg/m²; 7.03 kg/m² | [25]; [16] |

**Ply order** (2026-11-23): the aramid plies on the outer face, the UHMWPE behind them. Against ballistic impact the studies read agree that UHMWPE does best at the rear and aramid at the front: woven soft fabrics at 340 m/s [30]; epoxy laminates against a 1.1 g fragment-simulating projectile, where aramid in front raised the ballistic limit by 7.07% and the specific energy absorbed by 13.65% over all-aramid, against 1.91% and 3.55% with UHMWPE in front [31]; TPU laminates faced with aramid and backed with UHMWPE against a 4 g steel sphere at 615 m/s [32]. Only the direction carries over: in those laminates aramid is most of the mass, where here UHMWPE is (5.80 of 7.22 kg/m²); the matrix is epoxy or TPU; the projectiles are not the HG2 rounds; and at 620 m/s the order effect in [30] was less pronounced or absent. Against the spike no study of this laminate was found. A patent puts stiff, resin-impregnated aramid layers in front of spike-resistant textile and reports that the reverse order cuts spike resistance significantly [33]; with a metal plate inside an aramid pack, a knife was resisted best with the plate in the middle and least with it at the rear [34]. Whether this order holds spike level 1 is for the moulder to test to NIJ 0115.00 (plan M-7).

**Heat, by material.** The aramid plies are para-aramid — Twaron Microflex in the spike panel read [16] — with no melting point and decomposition above 500 °C; the maker advises short peaks below 250 °C and long-term exposure below 100 °C to keep its strength [28]. The UHMWPE plies are the layer's limit: ≤ 70 °C continuous, melting at 144–152 °C [29]. Para-aramid conducts heat poorly [28], so plies on the outer face slow the heat reaching the UHMWPE; by how much is `⟦IMPL⟧`, since no conductivity figure was read.

A moulded shell of GEMs' own form is **tested to** the standard, not certified: NIJ keeps a list of compliant armour models [18], and a body's own panel set will not be one of them.

## 4.3 Outer layer: tactile skin and textile

**Tactile skin.** A large-area tactile skin lies on the armour shell, under the textile, over the body outside the hands and face. A bought candidate, Ensuring Technology's HexSkin [20]: up to 1.23 m² and 34,300 sensing points per cluster — **~2.8 points/cm²** — at **60 Hz**, normal force 0–50 N per point, under 1% of full scale, 1.75 mm thick, biaxially stretchable, with edge computing and CAN FD out. Two clusters cover the ~1.55 m² ordinary region of [05.2](05-sensing.md#52-tactile-layout), ~43,000 points. That meets what [06.6](../../../spec/06-audit-surface.md#66-contact-amplitude) asks — contact force and duration over every human-contact surface — and falls short of the density and rate of 05.2, which stay the requirement and go to the [upgrade path](../../upgrades.md). The vendor states no mass, no price and no date of sale: mass is `⟦IMPL⟧`, and the part is a candidate.

The skin lies under the textile and on the hard shell because the alternatives each lose something: over a rigid panel it would be the outermost layer and the first thing struck, cut or burned; under one, a rigid panel would spread a touch before it reached the skin, and how finely the touch could still be located has not been checked.

**Textile.** The outermost layer is an aramid textile, removable, over the whole body. Meta-aramid fibre has no melting point and shrinks 0.4% in dry air at 177 °C over 30 minutes [26]. A bought candidate, TenCate's Nomex Advance Truecolor AV 9400 [27]: an outer-shell fabric of Nomex, Kevlar and an anti-static fibre, **200 g/m²**, herringbone double weave, compliant with EN ISO 15025 flame spread before and after five launderings, ≤ 2% shrinkage at 180 °C (ISO 17493), certified to EN 469 for firefighting; indicative values. At the joints the armour shell stops and the textile carries on over the padding, as a Figure patent places "a different textile" between the moving parts of joints so that motion is not restricted [13]; whether the skin, which stretches, crosses the joints too is for plan M-8. The colour is fixed — dyed or printed. The fabric's flame resistance is set by 4.4.

## 4.4 Fire resistance

**The baseline does not enter fires** (2026-11-24). Civil rescue in house fires, group 3 of [01](../../../spec/01-architecture.md), is on the [upgrade path](../../upgrades.md#civil-rescue-in-fires-and-water), and with it the outer protective garment and NFPA 1970, the firefighting standard the textile was held to until then. What stays is a shell that does not feed a flame indoors: the textile flame-resistant, the layers under it shielded.

| Layer | Anchor | Status |
|---|---|---|
| Outer textile | **EN ISO 15025** limited flame spread, which the candidate fabric meets before and after five launderings [27] | The baseline's requirement since 2026-11-24. The candidate is also certified to EN 469, the European firefighting standard [27]. NFPA 1970 (2025), the requirement until that date [19], moves with group 3 to the upgrade path |
| Armour shell | No fire standard of its own (2026-11-22): it lies under the textile. What bounds it is its UHMWPE, ≤ 70 °C continuous and melting at 144–152 °C [29]; the aramid plies, on its outer face, keep their strength to 250 °C in short peaks [28] (4.2) | — |
| Tactile skin | Shielded by the textile | — |

## 4.5 The three-layer division

| Layer | Function | Maturity | Areal density |
|---|---|---|---|
| **Impact padding** | Falls, by certified protectors at knees, elbows, shoulders, hips and back; pinch points and the heat break between the shell and the modules, by foam | TM | Protectors 1.10 kg as a set [35][37]; foam 0.14–0.40 kg/m² per mm [14], thickness `⟦IMPL⟧` |
| **Armour shell** | Group 5 protection and the body's form | TM | 7.5 kg/m² in the loop; 7.22 for the hybrid [24][16] |
| **Outer layer** | Contact force over the body; textile cover and colour; flame resistance | TM | Textile 0.20 kg/m² [27], ~0.32 kg over 1.6 m²; skin `⟦IMPL⟧` |

> **This connects straight back to the mass loop.** All three layers are **non-scaling mass**: they enter `m_ext` and are **multiplied by `γ`**. The armour shell is the armour term of [02.5](02-structure-and-motion.md#25-mass-envelope), 7.8 kg at 65% coverage. The padding, the tactile skin and the textile sit in its fixed mass, 15–25 kg, `⟦IMPL⟧`, where "shell" stands. Each of their kilograms costs `γ` kg of body, as the armour's does.

## 4.6 Touch at the hands and face

**Hands.** Bought three-axis taxel modules, with this version's hand, still to be chosen (D-6). XELA's uSkin [21]: a curved fingertip, uSCu, of 30 taxels at ~6.5 mm, 71 Hz, screwed to the finger; flat patches, uSPa44, 16 taxels at 4.7 mm, 133 Hz; uSPa46, 24 taxels at 7.25 mm, 83 Hz — **~2–4.5 points/cm²**. The fine region of [05.2](05-sensing.md#52-tactile-layout) asks ~300/cm² at 1 kHz: **OPEN** against it. Ensuring Technology claims 361 sensels per cm² at 1000 Hz for its Tacta hand sensor in a press release [22]; with a data sheet it would close the gap.

**Face.** On the [upgrade path](../../upgrades.md).

The hands carry their sensors at the surface, where the rule of 4.3 — sensors under the textile — cannot hold. That is a gap of this baseline, recorded here.

## 4.7 Upgrade path

What is demonstrated only in the laboratory, and the missions this body does not serve, are [upgrades past GEMs-v1](../../upgrades.md).

## 4.8 Ventilation and surface temperature

**Decided 2026-11-24 (Plone).** The body is ventilated: forced air enters through slots, passes the hot modules and leaves through slots, as Unitree's G1 does with "a localized forced air-cooling system", fans with an intake and an exhaust [41]. No liquid loop. The thermal design of plan M-11 works to this section.

**Operating environment.** Ambient **20–40 °C**; the thermal design is simulated at **30–35 °C**. **Mainly indoors** (2026-11-24): rain, standing in or wading through water, and direct contact with strong heat sources are to be limited. The G1 is run at 0–40 °C, is neither waterproof nor dustproof, and is not to be run in rain or dust [41].

**Dust: filters on every slot, and maintenance** (2026-11-24). A filter layer, bought media, covers each intake and exhaust slot behind the textile mesh, replaceable from outside when the textile cover comes off (4.3). Its pressure drop enters the sizing of the fans, and as it loads with dust the flow falls: the firmware sees it as fan power or speed rising against module temperature, and calls for service. A maintenance procedure goes with it — the slots and filters checked clear before use, as the G1's checklist checks its fan's intake and exhaust [41], and the filters replaced at an interval set from the media's data and the dust of the space, `⟦IMPL⟧`.

**Water: open**, for discussion — splashes and spills indoors, since rescue in water is on the [upgrade path](../../upgrades.md#civil-rescue-in-fires-and-water) with group 3 of [01](../../../spec/01-architecture.md) (2026-11-24).

**Why not the surface alone.** On the simulated robot's gait the joints give off about 0.6 kW walking at 0.5 m/s and 1.1 kW at 1.0 m/s; on people's, about 0.53 and 0.66 kW ([§6j](../../../hardware/electrical/README.md#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)) [electrical §6h](../../../hardware/electrical/README.md#6h-walking-heat-by-speed-and-the-hip-roll-lever--m-11-2026-11-24). Through the skin of 1.60 m² by radiation, 4.5 W/m²K, and natural convection, 3.4 W/m²K [43], 0.7 kW would need the outer surface some 56 K above ambient standing and about 39 K walking at 0.5 m/s, before the padding adds 4.5–6.6 K per millimetre; the shell is an insulator, and its UHMWPE stops at 70 °C (4.1). So the heat leaves by its own path.

**Surface temperature.**

| Surface | Limit | Source |
|---|---|---|
| Every surface a person may touch for more than a minute | **48 °C**, mandatory | IEC 62368-1 TS1, after ISO 13732-1:2006, as UL's brief tabulates it [40] |
| Other surfaces | By the contact time expected there: 51 °C metal, 60 °C plastic for 10 s to 1 min; 60 and 77 °C for 1 to 10 s; 70 and 94 °C under 1 s | [40] |
| Palms and the front of the trunk | **≤ 36 °C**, or no more than 2 K above ambient when ambient is above 34 °C — a comfort target, inside the mandatory 48 °C | Plone, 2026-11-24 |
| Any surface above its limit | Marked with the hot-surface warning sign, ISO 7010 W017 [42]; the standard itself not read | — |

TS1 covers heat by contact, not hot air blown on a person [40]. Air cannot cool a surface below the air that cools it, so the comfort target is met by placement: no heat source and no duct behind the front of the trunk, its inner face insulated from the airflow, the hands' own heat (D-6) away from the palm.

**The airflow.** One main path, with local loops where the main path cannot reach:
- **Intake** at the flanks of the pelvis, just above the hip joints, louvred openings with about 16 × 10 cm of filter each (2026-11-24, below), so that the air reaches the six hip modules — on the robot's gait the largest source, about 460 W at 1.0 m/s; on people's about 190 W [electrical §6h](../../../hardware/electrical/README.md#6h-walking-heat-by-speed-and-the-hip-roll-lever--m-11-2026-11-24) — without crossing a joint. Fans at the intake pull it in.
- **Through the trunk** along the spine, in a duct that follows the three coupled segments (D-9), behind the trunk, not under its front.
- **Exhaust** at the upper back, either side of the spine near the neck, louvred openings with about 16 × 10 cm of filter each, with fans pushing out. The louvres turn the air rearward and down, not up past the head: the head carries cameras and a thermal IR camera, and the plan's pack location already points the exhaust away from the face and head sensors.
- **At each hot module**, a shroud around its housing and a fan that drives its heat into the stream. Bought modules are plain housings; bolt-on fins depend on their makers' mounting faces, not yet read.
- **Knees and ankles**, about 470 W of 1.1 kW at 1.0 m/s on the robot's gait and 340 of 660 on people's, where the ankle pitch is the hottest joint, lie below the intake: local loops, fans and slots of their own in the leg.
- **The pack and the edge computer** are in a cool branch of their own, not downstream of the hips: air that has passed the hips is 10–15 K above ambient, and the cells keep a lower window than the motors.

With the air allowed to rise 15 K, the joints and the edge computer together need about **80 CFM at 0.5 m/s and 140 at 1.0 m/s** on the robot's gait (air at 1.2 kg/m³ and 1005 J/kg·K; slightly more at 35 °C). On a plain housing, forced air transfers 25–250 W/m²K [44]; at hip pitch, 115 W on 0.057 m² needs the housing 8–80 K above the air, so the shrouds matter.

**Through the armour.** A slot is a hole in the armour shell (4.2) and in the coverage of 02.4. Slots are louvred and overlapped — a labyrinth, no straight line through — as the pack's openings already are (the plan's pack location). The textile over a slot is an open mesh that still meets 4.4; the tactile skin (4.3) does not cover slots; the padding hugs the hardware where it is cool and leaves channels where the air must pass (4.1).

**Not cooling the intake.** Taking 10 K off 140 CFM is about 800 W of cooling, of the order of the heat itself: by evaporation it needs water carried and brings damp air in; thermoelectrically it costs about as much power again, rejected downstream. The intake air is the coolest air the body has; the hottest modules come first in it. A cold store — a phase-change pack recharged at the dock — is an option for the 10 min at 1.0 m/s and for the front of the trunk, `⟦IMPL⟧` until a sourced material and mass are found (plan M-11).

**Sized by the thermal network** (2026-11-24). On people's gait, the basis since that date ([electrical §6j](../../../hardware/electrical/README.md#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)): about **83 CFM** in all at 0.5 m/s and **98 CFM** at 1.0 m/s at the 102.3 kg reference point ([electrical §6m](../../../hardware/electrical/README.md#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24)); the hips, knee and ankle roll need no cooling better than their makers' benches (0.5–0.8×, 0.9 at 40 °C), and the ankle pitch's X12, 99–107 W each and at 91% of its rated torque, is the hottest joint and has no bench figure. On the simulated robot's gait, the stress case ([electrical §6i](../../../hardware/electrical/README.md#6i-thermal-network-of-the-ventilated-body--m-11-2026-11-24)): about 87 and 142 CFM, and hip pitch, the left hip roll and the left knee 1.5–1.8 times better than their benches — whether forced air could give that turns on the modules' winding-to-housing resistance, which their makers do not publish. The fans are sized for the stress case, 142 CFM: the leg modules hold that gait's torque, so a body that walks so must not overheat for want of air.

**Bought candidates.** Fan: Delta FFB0948VH-F00, axial, 48 V, 81.97 CFM at zero pressure, 80 Pa at zero flow, 8.16 W, 48.2 dB(A) at 1 m, 128 g, −10 to +60 °C [45]; about seven of them — two at the intake, two at the exhaust, one per lower leg, one for the computer — about 57 W, which adds to `p`, and 0.9 kg. Filter: Emcel's flame-retardant foam, 5 mm 45 PPI, UL94 V-0, about 12 Pa at 1 m/s, 65% arrestance, to be replaced when its drop has risen by 65 Pa [46]. **Slot area, decided 2026-11-24 (Plone):** the filters run at about 1 m/s face velocity, so the slots carry about 0.14 m² of filter in all — 0.033 m² at each end of the main path, **about 16 × 10 cm at each pelvis flank and at each exhaust beside the spine**, and the legs' and the computer's slots sized to their flows in the same way. Smaller slots would raise the face velocity and the pressure the fans must give. The 65 Pa a loaded filter may add is close to the whole of the candidate fan's 80 Pa, so the replacement interval is set by what the fans can push, shorter than the filter maker's.

**Noise, decided 2026-11-24 (Plone): at most 57 dB(A) at 1 m** from all the fans together at full flow, the 1.0 m/s case — what seven of the candidate fans give in free field, 48.2 + 10·log₁₀ 7, before ducts and louvres change it. At 0.5 m/s about 60% of the flow is needed and the fans run slower; the candidate's specification gives no figure at lower speed, so no lower figure is declared.

`⟦IMPL⟧` here: the module fans, inside the noise limit; the fans' P–Q curves and the louvres' and ducts' pressure drop; the filters' replacement interval; the modules' winding-to-housing resistance; the protection against water.
