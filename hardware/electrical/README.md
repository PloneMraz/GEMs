# Electrical

Component selection against the specification. Every figure below is sourced; §7 lists the references.

| File | Contents |
|---|---|
| [`actuator_sizing.py`](actuator_sizing.py) | Sizes every joint from its peak torque, checks its bought module and reports the resulting `f_act`: GEMs-v0 by default, GEMs-v1 with `--version v1` |

**How to read this page.** The sources, the makers' sheets and the method hold for every [version](../../versions/README.md). The derivations of §1 and §6 to §6n, dated 2026-09-22 to 2026-11-24, were made for GEMs-v1: "the reference point", "the reference" and "spec 02" to "spec 05" there mean GEMs-v1 and its chapters, and its loads. What GEMs-v0 takes from them is next.

## GEMs-v0's modules — 2026-12-24

The joints, their torques and their modules are in [spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation). They come from the same per-kilogram figures as GEMs-v1's, less running: the knee asks 1.77 Nm/kg (§6c), hip roll 1.23 and ankle pitch 1.40, the figures held before running entered on 2026-11-23. The body is 1.75 m tall since 2026-12-25 (plan D-22), so these figures per kilogram, set on 1.65 m, are multiplied by 1.75/1.65: a moment is a weight times a lever. It weighs 77.9 kg, and the load is at most 6 kg in one hand and 12 kg in two. The knee and ankle pitch then take the hip's EC-A10020-P2-24, and trunk yaw hip yaw's EC-A4315-P2-36. **Since 2026-12-25 the arms are slimmer** (Plone, [plan D-23](../../plan/PLAN.md#3-decisions-that-block-everything-else)): EC-A4315-P2-36 at shoulder roll, shoulder yaw and elbow, EC-A4310-P2-36 at wrist yaw and roll, DAMIAO's DM-J4340-2EC at wrist pitch; the body was 83.7 kg before. Seven models of module in all, against nine.

**What decides each module**, run against the 13 modules of the catalogue, the lighter ones first:

| Joints | What the next lighter modules miss |
|---|---|
| Hip pitch, hip roll, knee, ankle pitch | Walking's RMS, 61 to 68 Nm, on the robot's gait and at ankle pitch on people's: SEmotor's SETZ90CI-1FG has 60 continuous. At the knee and hip pitch its maker also gives no time for the squat |
| Trunk pitch | The lift, 54 Nm for 10 s: no time from the makers of the lighter ones |
| Trunk roll | Peak: 79 Nm against the EC-A4315's 75 |
| Shoulder pitch | The holds: SEmotor gives no time for any |
| Hip yaw, ankle roll, trunk yaw, shoulder roll and yaw, elbow, wrists, neck | They already have the lightest that fits their reducer class or torque |

The set holds up to 95.6 kg of body by its peaks and RMS. **The nearest limits are now the arm's**: shoulder yaw's 30 Nm for 10 s, 95 s on the maker's bench, the elbow's 28 Nm for 10 s, 132 s, and 12 kg carried in both hands, which in simulation asks the elbow 19 to 22 Nm RMS against 25 continuous with the forearms raised, 28 with them level, and 11 to 14 held low, the everyday way ([spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation)). The squat with 12 kg asks the knee 110 Nm for 30 s, 152 s on the bench. The knee is held to 89.8 rpm, the speed a simulated robot used against a 1.0 m/s push (§6e); GEMs-v0's own [recovery step](../simulation/README.md#how-it-catches-itself) against 0.6 m/s takes up to 73 forward, 74 sideways and 104 backward where one step is enough. The 89.8 needs at least 35.0 V, so in the last part of the discharge, down to 30 V, it is not reached; 104 needs 40.6 V. The level does not choose the leg modules: walking's RMS does, as the table says.

**The heat and the airflow** of §6h to §6j are for bodies of 98 to 107 kg; GEMs-v0's are in [§6p](#6p-gems-v0s-heat-and-its-fans--d-18-2026-12-25). **The module of wrist yaw and roll**, from the same manual: 36 Nm peak, 12 rated, 89 rpm with its sheet at 24 V and 48 V supported, 0.382 kg, Φ56 × 60.5 mm, 10 arcmin of play, 1.89 kN and 28 Nm on its own bearing.

**Wrist pitch's module is DAMIAO's DM-J4340-2EC** since 2026-12-25 (Plone), for its length: 27 Nm peak, 9 rated at 36 rpm, 100 rpm unloaded, 40:1, 0.362 kg, Φ57 × 53.3 mm with a boss of 1 mm on its output, 24 to 48 V, 2.5 A rated and 9 at the peak, CAN or CAN FD, two encoders [71]. The joint asks 20 Nm at most. Its maker does not print how long it holds a torque, its play, its losses, its rotor's inertia, or what its bearing carries; its curve ends at about 17 Nm. The simulation gives it the EC-A4310's losses and inertia, an assumption. By peak and rated torque, speed and mass it would do at wrist yaw and roll too; it was not looked into there.

---

## 1. The actuator finding — raised, and resolved

> **Resolved by option A on 2026-09-22.** The specification then declared **75–90 Nm/kg peak, on a peak-torque-over-module-mass basis**, and states the basis explicitly. **Revised 2026-09-26 to 80–90 Nm/kg** when the trunk was re-sized from measured human strength and gained a lateral-bend axis (§6a). **The arm payload came down to 15 kg the same day (§6b)**, which took `f_act` at 80 Nm/kg from 0.34 to 0.30; the floor stayed at 80. **Revised again 2026-11-23**, when the knee and ankle were sized to running (§6e): 133 Nm/kg for legs and trunk, the figure of RMD-X12-P20-320, and 80 for arms, wrists and neck ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#the-basis-matters-as-much-as-the-number)). **Replaced the same day by a module declared at each joint** (§6f): the densities are now derived from the bought modules, 110 and 58 Nm/kg at 98.2 kg, 100 and 58 at 105.6 kg when walking's RMS and the hip's frontal plane entered the check (§6g), 97 and 59 at 107.0 kg when static holds did (§6k), and 93 and 59 at 102.3 kg (§6m). `spec/` and this document agree again; the record below is kept because the reasoning is what justifies a figure at the top of the commercial band. Note that the §1 tables below were computed with the whole of `f_act` treated as scaling with body mass; §6b explains why only the leg and trunk part does.

Sizing the declared 30 joints against published torque densities did not reproduce the actuator mass fraction the specification assumed. Tool output as run on 2026-09-22, before the correction:

```
Nm/kg    mass kg    f_act    source
  22.0      155.2     1.19   integrated state of the art, whole-actuator
  33.0      103.5     0.80   the figure spec 02.6 uses
  36.0       94.8     0.73   top of the range spec 02.6 declares
  52.0       65.7     0.51   commercial QDD module, 8:1 planetary
  88.7       38.5     0.30   commercial hollow-shaft planetary module, peak
```

[Spec 02.2](../../versions/v1/spec/02-structure-and-motion.md#22-the-four-coefficients) assumes `f_act` between **0.25 and 0.35**. [Spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#26-actuation-and-manipulation) declared, at that time, actuator specific torque of **30–36 Nm/kg**, and sized its own worked example at 33.

**Those two figures were not compatible.** At 33 Nm/kg the actuators weigh 80% of the body, `Σf` exceeds 1 before a single cell of battery is fitted, and the coupled loop does not converge at any endurance — not at four hours, not at two.

Both figures in that paragraph have since been corrected; they are quoted here as they stood when the contradiction was found.

### It is not the arms

Halving the per-arm payload from 30 kg to 15 kg takes the total from 3414 Nm to 3000 Nm: `f_act` falls from 0.80 to 0.70. The legs carry 1905 Nm of the total, and leg torque is set by body mass, not by what the hands hold.

### A lighter body is worse, not better

| Body | Total torque | `f_act` at 33 Nm/kg |
|---|---|---|
| 70 kg | 2396 Nm | **1.04** |
| 90 kg | 2735 Nm | 0.92 |
| 110 kg | 3075 Nm | 0.85 |
| 130 kg | 3414 Nm | 0.80 |

Leg and waist torque scale with mass; wrist, neck and arm torques do not. Shed mass and the fixed torques dominate a smaller budget. **There is no lighter version of this body that closes at 33 Nm/kg.**

### What does close

The lowest density that puts `f_act` inside the assumed range is **75 Nm/kg**, and only the best commercially claimed module reaches it. At a mainstream QDD module's 52 Nm/kg, `f_act` = 0.51 and the loop is already marginal:

| `f_act` | 2 h | 4 h |
|---|---|---|
| 0.30 — assumed | γ = 3.2 | γ = 4.5 |
| 0.51 — at 52 Nm/kg | γ = 9.9 | γ = 81.8 |
| 0.80 — at 33 Nm/kg | **diverges** | **diverges** |

This was a decision for the author, not something to be silently patched. The options as put are kept at §6, with the one taken marked.

---

## 2. Actuators

**Selection: quasi-direct drive, hollow-shaft planetary, at the top of the commercial torque-density band.** Nothing lower closes the mass loop.

| Property | Figure | Source |
|---|---|---|
| Commercial QDD module, 8:1 planetary | **52 Nm/kg**, 9 arcmin backlash | CubeMars AKE80-8 [1] |
| Commercial hollow-shaft planetary, 16:1 | **88.7 Nm/kg** peak — 78 Nm peak, 26 Nm rated, 879 g; 78 / 0.879 = 88.7. The 85 Nm quoted here until 2026-09-26 was the end of the torque curve, see §6b | CubeMars AKH70-16 [1][22] |
| The same motor at 48:1 | **159 Nm/kg** peak — 222 Nm peak, 74 Nm rated, 1396 g, three-stage planetary; output ±5 rad/s against ±13 rad/s at 16:1 [23] | CubeMars AKH70-48 [26], search excerpts; page not readable from here |
| Highest commercial claim, series | up to **36 Nm/kg** | ZHR-H series [3] |
| Integrated SOTA, whole-actuator | **18–22 Nm/kg** — axial flux, cycloidal QDD, hybrid housing, hollow titanium shaft, phase-change cooling | [3] |
| Design floor for hip and knee | **> 30 Nm/kg** peak | [3] |
| Industrial servo, for contrast | 5–10 Nm/kg | [3] |
| QDD reduction ratios | **6:1 to 15:1**, against 50:1–120:1 industrial | [2] |
| QDD mass saving | **40–60%** against high-ratio gearboxes | [2] |

> **The two families of number.** A module advertised at 88.7 Nm/kg quotes peak torque over motor-plus-gearbox mass; an integrated figure of 18–22 Nm/kg counts housing, cooling and wiring as well. They differ by a factor of four and both are honest. The sizing script prints both so the gap cannot be read past.

**Why QDD and not harmonic drive.** [Spec 01](../../spec/01-architecture.md#application-frame) puts safe human contact at the core of the application frame. High-ratio harmonic drives are effectively non-backdrivable: a stalled arm cannot yield, so contact force is whatever the controller commands and nothing mechanical limits it. QDD at 6:1–15:1 stays backdrivable, which makes compliance a property of the mechanism rather than a promise made by software. That is a specification-driven reason, not a preference.

## 3. Power

| Property | Figure | Source |
|---|---|---|
| Silicon-anode pouch, in the catalogue with certifications | **400 Wh/kg**, 875 Wh/L at C/5 — SA03, 40.26 Wh, 102 g, 139 × 52.5 × 6.32 mm; 1C continuous, 3C for 30 s; 300 cycles to 80% at +0.3C/−1C, full depth; 15 PSI compression recommended | Amprius [4], Q4 2026 |
| Silicon-anode pouch, **preliminary** | **445 Wh/kg**, 955 Wh/L at C/10 — SA147, 15 Wh, 33.6 g, 56.5 × 49.5 × 5.6 mm; 1C continuous and pulse; 300 cycles at 0.2C, 200 at 1C; no compression | Amprius [4], Q4 2026 |
| Silicon-anode, the maker's platform claim | up to 500 Wh/kg and 1150 Wh/L, no cell named | Amprius [4], Q4 2026 |
| Solid-state pouch, stack level | **465 Wh/kg**, 1400 Wh/L | SOLiTHOR [5] |
| Semi-solid pouch, validated | ~347 Wh/kg | [6] |
| All-solid-state pouch for robots | mass production targeted 2027, robots first | Samsung SDI [6] |
| Rate capability demonstrated | 80% retention after 400 cycles at 4C | QuantumScape [6] |

> **The durable tier's density can be bought; its preferred chemistry cannot yet.** [Spec 03.1](../../versions/v1/spec/03-energy.md#31-source) declares 400–500 Wh/kg, solid-state preferred but not required (Plone, 2026-11-05). At 400 Wh/kg the cell on sale is silicon-anode with a liquid electrolyte (Amprius [4]); the 450 Wh/kg and 1150 Wh/L that stood here as one cell until 2026-11-24 are not in the maker's Q4 2026 catalogue, whose nearest cell is preliminary at 445 and 955; solid-state at that density is at validated stack level, not a product (SOLiTHOR [5]), and Samsung SDI targets mass production in 2027 [6]. So under present technology the tier is filled by silicon-anode, and the pack carries the safety a solid electrolyte would. The catalogue gives cycle life, 300 cycles or fewer at these densities, and no abuse-test result beyond UN 38.3 and IEC 62133.
>
> **Decided 2026-11-24 (Plone): SA03 is the reference cell**, and the loop holds its 395 Wh/kg, 40.26 Wh over 102 g, in place of 450 ([§6m](#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24)).
>
> **The rate trade the specification asserts is confirmed.** The literature frames it as a straight choice between high C-rate and high energy density [7], which is the mechanism behind [spec 02.7](../../versions/v1/spec/02-structure-and-motion.md#27-peak-power-is-limited-by-the-source-not-the-actuators): choosing the ceiling pack widens the peak-power shortfall rather than closing it.

### GEMs-v0's power (2026-12-24, plan D-14)

*Completed on 2026-12-25 with the current sensor, the coils' driver, the pre-charge resistor and the charger's 12 V supply (plan D-19).*

The pack is 12 cells in series and 4 in parallel, 30.0 to 50.4 V, 46 A continuously and 139 A for 30 s. In [simulation](../simulation/README.md) the joints' mechanical power, which `simulate.py` prints for each task, peaks at 0.23 kW in walking, 1.0 in the fast walk, 2.3 in a recovery step and 3.0 in a fall, 73 A at 40.8 V; the heat in the windings comes on top and is not counted there. With it, the controller holds the whole body to the pack's 139 A ([§6q](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)).

**The pack is three strings** since its cells are in three places: 12S2P in the chest and 12S1P in each thigh. Each has its own battery management and its own fuse (Plone, 2026-12-25). The makers' rule behind it: the Orion Jr 2 takes one string only, and strings are never left in parallel without a way to part them [44][67].

```
thigh string ─ fuse ─ its BMS, with its own switches ─┐   (one in each thigh)
chest string ─ fuse ─┬────────────────────────────────┘
                     │
                     ├─ BMS, always-on 3.3 V
                     ├─ 12 V ─ computers, cameras, microphones ─ 5 V ─ CAN bridges, OBC
                     ├─ 24 V ─ hands, foot sensors, coils, router, fans
                     ├─ contactor (pre-charge relay and resistor beside it) ─ 31 joint modules
                     └─ fuse, 20 A ─ charging relay ─ inlet ┄ cable ┄ charger
```

| Part | Chosen | What decided it |
|---|---|---|
| Battery management, the chest's string | Orion Jr 2 with CAN | 1–16 cells; 1.1 W at work, about 0.1 shut down; its maker publishes the charger's configuration [44][45] |
| Battery management, each thigh's string | *Candidate*: Enepaq Tiny BMS s516, 30 A | 95 × 65 × 9 mm, 4–16 cells, switches built in, CAN: beside its cells, so that no sense wire crosses the hip. 30 A continuously, 60 A at peak, for how long is not said [68] |
| Contactor | Altran ALEV100-CN | 100 A, 200 A for 3 minutes, current both ways, 0.19 kg. Its 24 V coil: the 48 V one closes from 38.4 V, and the pack falls to 30 [46] |
| Current sensor | Orion BMS CS134200, ±200 A, for the Jr 2 | The BMS counts charge only with its maker's Hall sensor. Its maker asks for 10% over the peak: 153 A against 139 [59]. By its number and its two ranges it is taken for LEM's DHAB S/134, 82 g [73]; its seller does not say so |
| Coils' driver | TI TPS274160B, and 2 × Omron G5NB-1A-E DC24 | The BMS's outputs carry 0.175 A and the contactor's coil takes 0.25. Four channels, 5–36 V, inputs from 2 V, the current of each coil read back, a clamp for the coil when it is let go [60]; how they are joined is below |
| Pre-charge resistor | Arcol HS50, 50 W, 3.3 Ω | 15.3 A at the first moment from a full pack; the relay's sheet gives 25 A into capacitors, 100,000 times [96]; the value is held, not final |
| Pre-charge and charging relays | 2 × Omron G9EJ-1-E-UVD DC24 (Plone, 2026-12-27); Littelfuse's DCNHF20NH24-Q before | 15 A for long, where the charger gives 13.5 at the most, 30 for 20 s; −40 to 70 °C; 45 g; coil 50 mA [96]. Littelfuse's carries 20 A both ways, but [the pelvis has no place for two](../mechanical/frame/README.md#the-boxes-at-their-makers-sizes). Its polarity is [no obstacle](#gems-v0s-relays-and-the-branches-fuses-2026-12-27) |
| Fuse of the charging branch | 20 A (Plone, 2026-12-27); Littelfuse's MINI 58V, 0997020, the *candidate* | Without it only the chest's 75 A guarded a short at the inlet. Breaks 1000 A at 58 V DC [97]; the pack gives at least 0.84 kA, with no upper bound known |
| Fuse, each thigh's string | Mersen MDC08B50B, 50 A (Plone, 2026-12-26); Littelfuse's JLLN040 the candidate before [69] | Carries the string's 35 A for 30 s, breaks 10 kA at 80 V DC, and surely breaks what an empty string gives at the least, 125 A ([§6q](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)) [77] |
| Fuse, the chest's string | Mersen MF75B-4, 75 A (Plone, 2026-12-26); Littelfuse's JLLN125 before | Carries the string's 70 A for 30 s, breaks 20 kA at 100 V DC, and surely breaks what an empty string gives at the least, 250 A ([§6q](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)). The pack's short circuit is at least 0.84 kA — 50.4 V over 60 mΩ, the most the cells' maker allows [4] — with no upper bound known |
| Monitors of current and voltage | 7 × Matek CAN-L4-BM (Plone, 2026-12-26) | 0–85 V, 150 A, over CAN; six show a broken core in the waist, one the voltage behind the contactor ([§6q](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)) [81] |
| 12 V | Murata MPQ0125V3NBMC (Plone, 2026-12-26); XP Power's QSB30048S12 before | 18–75 V in, 25 A, 93.5%, isolated, so that a failed switch does not put the pack on the computers' rail; 58.4 × 36.8 × 14.4 mm, 80 g [86] |
| 24 V | Gaptec 200QBW4_4824S2.25-HS (Plone, 2026-12-26); XP Power's QSB30048S24 before | 18–75 V in, 8.4 A, 91%, isolated; 61.8 × 40.2 × 27.7 mm and 114 g with its maker's heat sink [87]. **Held to 7 A for long** (Plone) |
| Heat sink of the 12 V one | Wakefield 547-45AB (Plone, 2026-12-26) | 57.9 × 36.8 × 11.4 mm, 2.1 K/W at 300 ft/min, 1.5 m/s [89]; its slots fit the converter's four M3 threads, into which a screw may go 2.8 mm [86], so not its kit's M3 × 8 |
| 5 V | 2 × Pololu D24V22F5 | From the 12 V rail, 2.5 A each: one for the bridges and the seven monitors, 1.82 A; one for the OBC, whose carrier takes 5 V only since 2026-12-25 (Plone), about 0.9 A typically, its most not read |
| Always-on 3.3 V | TI TPSM365R3 | 3–65 V in, 4 µA with no load at 24 V [48] |
| Charger | Delta-Q IC650, 48 V, CAN | Up to 72 V and 13.5 A, starts from any voltage the pack can have, IP66, 2.4 kg [49]. Mean Well's NPB-750-48 charges only from 42 V and comes set to 57.6 |
| Inlet and cable | Rosenberger RoPD C003-B1 and C003-03 | 25 A, 60 V, magnetic, four signal contacts: CAN and the 12 V that tells the BMS it is charging [50] |
| That 12 V | Mean Well NGE12E12-P1J | A plug-in supply, 12 V 1 A, insulated class II, beside the charger; the SGA12 before it is discontinued [61] |

**How the coils are driven.** The BMS's discharge output pulls one Omron relay, whose coil takes 8.3 mA; that relay feeds the driver, and the real-time computer switches the driver's channels for the contactor and the pre-charge relay. Either of the two letting go opens the contactor. The BMS's charge safety output pulls the second Omron relay, which feeds the charging relay without the real-time computer: an empty pack, from which the BMS allows no discharge, must still charge. The current in the contactor's coil shows that it is ordered closed, not that its contact is.

**Pre-charging.** No maker of the modules states their input capacitance. At 1000 µF each, an assumption, the 31 hold 31 mF: through 3.3 Ω they fill in about 0.5 s, and 39 J goes into the resistor. For scale, a user of another motor drive, the ODrive S1, is told 328 µF [63]. The modules' own current while idle is not stated either: the lightest rows of ENCOS's tables [35] add up to at most about 1.7 A, which would leave some 6 V across the resistor when the contactor closes. A shorted bus would put 0.77 kW into it, so the real-time computer gives up after a set time. The resistor's data sheet, with the overload it bears, could not be read. **Its wiring and the charging branch's** is six leads of 2.5 mm², [drawn in the frame](../mechanical/frame/README.md#the-boxes-at-their-makers-sizes) since 2026-12-27 (Plone).

#### GEMs-v0's relays and the branches' fuses (2026-12-27)

**The relays' polarity.** Their maker's data sheet [96] promises the full switching figures for one direction only, and says what is left in the other: 15 A broken at 400 V DC, a thousand times at the least, eight times the voltage here. So each is wired for the current it has to carry: the pre-charge relay's plus to the pack, the charging relay's plus to the inlet. What comes back is small: into the pre-charge resistor when the joints are driven from outside, and into a charger that is switched off.
- **Their coils** ask for a varistor, or a diode and a Zener diode; a diode alone slows the contact. The pre-charge relay's is let go by the driver, which has a clamp of its own; the charging relay's is not, so it needs one, which is not chosen.
- **In a fall** an open contact may close for a moment: from 98 m/s², about 10 g, in one direction, where a closed one holds to 490. The charging relay would then put the pack's voltage on the inlet's bare contacts for that moment, at most 50.4 V.
- **Looked at and left**: Omron's G5PZ-1A-X [98], which has no polarity, carries 20 A, weighs 15 g and bears 85 °C. It exists only for a circuit board, and its sheet warns that a load of capacitors may shorten its life without giving a figure.

**The branches' fuses**, all *candidates*:

| Branches, by our own count | Fuse | What decided it |
|---|---|---|
| Eight: the 12 and 24 V converters, the BMS with the 3.3 V, the charging, the motors of either arm and of the neck, at the pack's voltage; the edge module at 12 V, 10.8 A at 130 W. A ninth stands on [the pelvis' connecting board](#the-fuse-of-the-pelvis-connecting-board-2026-12-28) | Littelfuse MINI 58V, 2 to 30 A, in Keystone's 3568 holder, 30 A | 58 V DC, breaks 1000 A; 135% of its rating melts it in 0.75 to 600 s, 200% in 0.15 to 5 [97][99] |
| Ten: the other branches of 12 and 24 V | Littelfuse 154 OMNI-BLOK, up to 10 A | 125 V, 10.6 × 5 × 4.2 mm, changed without soldering [100] |

Whether the fuse of a shorted 12 V branch melts before the converter latches off, and all three computers with it, is not known: the converter's limit is not set, and may be set to 40 A at the most [86]. The 12 V converter's output capacitor has a *candidate* too, X-CON's ULR477M1CF1A, 470 µF, 16 V, 11 mΩ, 8 × 11.5 mm [101], of the series its maker names.

**Why the converters changed** (Plone, 2026-12-26). XP Power's two are half bricks, 57.9 × 61.0 × 12.7 mm without their heat sinks [47], and the room for the power board is 52 mm high. It had stood in the frame as a box of assumed size, which hid it. Two quarter bricks stand side by side there, just before the upper back's fans ([the frame](../mechanical/frame/README.md#the-parts-placed-last)).

- **The 24 V rail has 8.4 A for a need of about 9.6** if all peaks at once: the hands 3 A each, the feet's boards 0.5, the router 0.84, the fans 1.9, the contactor's coil and the small relays 0.3. So the controller holds the two hands to 4.8 A together (Plone). A hand takes 0.1 A at rest, 0.4 on average moving with no load and 3 at most, by its seller's table [88]; whether the first holds for a hand that grips is not said, though its worm gears need no current to hold. The pre-charge and charging relays take 50 mA each [96], within that 0.3. Past 110 to 150% of its current the converter shuts down and tries again by itself [87], with the router and the fans on it.
- **Their heat** is about 16 W at 230 W of 12 V, where the half brick shed 28, and 20 W at 200 W of 24 V. With the heat sinks chosen, in air at 50 °C, by our own estimate from Wakefield's figure:

  | Air at the fins | 12 V, 230 W | 24 V, 5.5 A | 24 V, 7 A | 24 V, 8.4 A |
  |---|---|---|---|---|
  | 1 m/s | 93 °C | 80 | 90 | 103 |
  | **1.5 m/s** | **85 °C** | **76** | **85** | **95** |
  | 2 m/s | 81 °C | 73 | 82 | 91 |

  Murata allows 100 at the base plate for long [86]; Gaptec's may shut down from 95 [87]. So **the 24 V rail gives 7 A for long** (Plone, 2026-12-26) and its 8.4 only for moments: 7 is what the rest of the rail and one hand at its full 3 A ask, 6.6, and a little more. The estimate made before the heat sinks were chosen, 80 °C for both at full load, was too low for the 24 V one. How fast the air really passes the fins is not known. The Wakefield part was out of stock, 16 weeks to make.
- **The 12 V converter latches off** after a short circuit, and starts again only when its control pin or its input is cycled [86]. All three computers hang on it, so the beacon is what can bring them back.

**Standby.** Switched on with nothing connected, the 12 V converter takes up to 500 mA and the 24 V one 100 to 200; the control pin brings that to at most 100 mA, about 4 W, and to 2 to 10 mA [86][87]. The beacon holds both pins ([spec 03.4](../../spec/03-energy.md#34-power-states)). Gaptec's is off when held low and on when left open. Murata's comes the other way round; over PMBus it is set once, before the board is fitted, to start when left open, and keeps that without power [86]; the command asks for a password, which its data sheet does not print. Without this step a dead beacon would leave the computers off.

**Looked at and left**, for the whole pack: Enepaq's Tiny BMS switches 50 A continuously and 150 A for under 10 s. Its smaller version is the candidate for a thigh's string since 2026-12-25. RoboteQ's BMS1060 does the BMS's, contactor's and charging relay's work in 0.25 kg, but a seller marks its current version as not for new designs.

#### The fuse of the pelvis' connecting board (2026-12-28)

**The feed of 2.5 mm² to the modules of trunk roll and the hip rolls has a fuse of its own, 30 A** (Plone, 2026-12-28), Littelfuse's 0997030 [97] in Keystone's 3568 [99], on [the connecting board](../mechanical/frame/README.md#the-connecting-board). Before, nothing nearer than the strings' three fuses, 75, 50 and 50 A, guarded it: they let some 175 A pass between them, which by our own estimate warms that core by 27 K a second.

The three modules' currents are those of the 16 tasks of the [simulation](../simulation/README.md) at an empty pack's 30 V. The worst is the step that catches the body after a push backward: 37 A RMS over 0.15 s. Against the current that may melt each fuse in the same time, by the least of its maker's melting times:

| Fuse | Worst use |
|---|---|
| **30 A** | **0.62** |
| 25 A | 0.74 |
| 20 A | 0.93 |
| 15 A | 1.23 |

- **0.62 is a little over the 0.60 asked for the [strings' fuses](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25)**, another maker's rule for its own kind. 30 A is the largest of the series and of the holder.
- **A long overload**: at 135% of its rating, 40.5 A, it may hold for up to ten minutes. By our own estimate the feed is then 15 K warmer than its ends and a hip roll's 1.0 mm² 17 K. Trunk roll's cores, more than twice as long, would be 92 K warmer at 1.0 mm² and are 41 at 1.5, which they have for that reason (Plone, 2026-12-28).
- **A short**: an empty pack gives at least 500 A by its cells' greatest resistance, a full one 840, and the fuse melts in 1.6 to 4.5 ms, while the feed warms by 1 K. It breaks up to 1000 A.
- What it leaves unguarded: the 98 mm of feed between the bar and the board, and each module's lead singly.

**Open.** At [the three bars](../mechanical/frame/README.md#the-pelvis-three-bars) that join the waist's and the legs' cables to the contactor: a cover over the live copper; the contactor's maker names no size of wire [46], and 10 mm² is [by our own reckoning](../mechanical/frame/README.md#the-pelvis-three-bars). At [the connecting board](../mechanical/frame/README.md#the-connecting-board): the 98 mm of feed before its [fuse](#the-fuse-of-the-pelvis-connecting-board-2026-12-28), which only the strings' fuses guard. The pre-charge resistor's value, by measurement. What reads the driver's current, an analog signal, and whether its clamp bears the energy of the contactor's coil, whose inductance is not published. What keeps the 24 V rail on for the charging relay while a resting or empty body charges. How soon the voltage behind the contactor shows it open, which the last step but one of [the stop command](../../spec/07-firmware-and-software.md#78-the-stop-command) needs: a [monitor](#6q-gems-v0s-wires-and-its-three-strings--e-12-d-14-2026-12-25) reads it since 2026-12-26 (Plone). The contactor's maker sells it with an auxiliary contact too, rated from 100 mA at 8 V [46]; the version chosen has none. Where braking energy goes when the pack is full. What the 12 V converter really takes when switched off, of which its maker gives only the most. The part that clamps the charging relay's coil, and whether a branch's fuse melts before the 12 V converter [latches off](#gems-v0s-relays-and-the-branches-fuses-2026-12-27).

## 4. Compute

| Property | Figure | Source |
|---|---|---|
| Edge module | NVIDIA Jetson AGX Thor | [8] |
| AI throughput | up to 2070 FP4 TFLOPS, 7.5× AGX Orin | [8][9] |
| Power | **40–130 W**, 3.5× the efficiency of AGX Orin | [8][9] |
| Memory | 128 GB | [9] |
| Interconnect | PCIe Gen 5, Blackwell architecture | [9] |

**Against the specification** (GEMs-v1's; GEMs-v0's raw stream is 4.2 Gbps, and asks for 8 : 1, never under 4.2 : 1, [spec 05.4](../../spec/05-sensing.md#54-aggregate-rate-against-the-link)). At 130 W on a 130 kg body this is **1 W/kg** — between 4% and 10% of the 10–25 W/kg motion budget of [spec 02.2](../../versions/v1/spec/02-structure-and-motion.md#22-the-four-coefficients). Edge compute is affordable in the power budget; what it is not is free, and [spec 05.6](../../versions/v1/spec/05-sensing.md#56-the-on-body--off-body-compute-split) states why that matters.

The compression duty is **≥2:1 and realistically 8:1** of 15.8 Gbps raw ([spec 05.4](../../versions/v1/spec/05-sensing.md#54-aggregate-rate-against-the-link)) — about 2 GB/s of sensor data processed in real time. Whether this part meets it is a measurement, not a datasheet reading, and it stays open until measured.

## 5. Bus

**Selection: EtherCAT for the joint chain, CAN FD for distributed sensing.**

| Property | Figure | Source |
|---|---|---|
| EtherCAT in humanoids | 1 kHz (RoboSimian, Hydra, ARMAR-6) | [10] |
| | 2 kHz (Atlas, LOLA) | [10] |
| | **4 kHz** dual-channel (TOCABI) | [10] |
| CAN FD | 64-byte data field, faster data phase, CAN arbitration retained | [11] |
| Common practice | hybrid: EtherCAT for high-performance joints, CAN FD for distributed controllers | [11] |

> Boston Dynamics moved from CAN in Petman to EtherCAT in Atlas [10]. The balance loop needs **≥500 Hz** ([spec 07.2](../../spec/07-firmware-and-software.md#72-real-time-requirements)) and joint current loops need kHz-class service; EtherCAT at a demonstrated 2–4 kHz clears both with margin, and CAN FD does not.
>
> **This also bears on the timestamp requirement.** EtherCAT distributed clocks give the shared time base [spec 07.2](../../spec/07-firmware-and-software.md#72-real-time-requirements) demands, rather than leaving skew to be inferred later.

### GEMs-v0's chain (2026-12-24, plan D-3 and D-13)

The joint modules of ENCOS speak CAN at 1 Mbps, so ENCOS's own bridge joins them to EtherCAT: one module drives six motors on two CAN channels at up to 1000 Hz ([35], p. 123). Thirty of the 31 joints hang on them, 28 ENCOS's and, since 2026-12-25, wrist pitch's two of DAMIAO's; five bridges take exactly thirty, with none to spare. The maker calls the bridge transparent, so it should pass another maker's frames as well; that is inferred, not tried.

| EtherCAT subdevice | Joints |
|---|---|
| Bridge 1, bridge 2 | a leg each: six |
| Bridge 3, bridge 4 | an arm each: the six beyond shoulder pitch |
| Bridge 5 | shoulder pitch of each arm, whose module stands in the chest, trunk pitch and yaw, neck yaw and pitch |

**The bridge's sockets** are drawn in its maker's manual ([35], p. 123): four for each of its two CAN channels, two for 5 V, two for EtherCAT, in and out, all of the kind GH1.25, JST's [104]. In the pelvis its leads go to [the connecting board](../mechanical/frame/README.md#the-connecting-board); the three bridges in the chest have none drawn yet.

**The feet's force sensors speak CAN, not EtherCAT** (2026-12-25). Their boards, M8123B2, have both by their maker's catalogue. EtherCAT's cable was the one of the leg's that bends least, 42 mm where the others need 22 to 34, and it alone made the loops at the hip, the knee and the ankle stand out of the body. Each board has a CAN line of its own; three frames of eight bytes carry six values of 32 bits, 0.41 ms of each at 1 Mbps. Which computer reads the line, and that the board gives 1 kHz on it, are open.

**Three joints to a channel is what 1 kHz allows.** A command and a reply, each a CAN frame of eight bytes, 135 bits with the most stuffing, take 0.27 ms: three joints 0.81 ms, and a whole arm on one channel 1.9 ms.

**The hand shares the wrist's line of CAN** (Plone, 2026-12-26). Six joints beyond shoulder pitch would take two channels and the hand a third, but the [cable drawn along the arm](../mechanical/frame/README.md#the-arms-cables) has four cores, a pair for each of two; a cable of six would be thicker and stiffer, and its way through the shoulder would have to be found again.

| Line of an arm | On it | Each millisecond |
|---|---|---|
| First | shoulder roll, shoulder yaw, elbow | all three, at 1 kHz |
| Second | wrist yaw, wrist roll, wrist pitch at 500 Hz; the hand | three frames sent, the most the bridge does ([35], p. 123): the wrist's three take three of every six, the hand has the other three |

- **They speak alike, by their makers' papers.** ENCOS's modules, DAMIAO's DM-J4340 and the hand all use standard CAN frames at 1 Mbps [80][84][85]. ENCOS's take addresses 1 to 0x7FF, the last kept for settings; DAMIAO's address and that of its answers are set by its tool, the latter being 0 as delivered; the hand's is 0x27 on the right and 0x28 on the left. With the wrist's at 1 to 3 and DAMIAO's answers at 0x13, none is used twice, and the wrist's pass before the hand's when two want the line at once.
- **The hand's joints fit easily, its full touch image does not surely.** One frame sets its six joints and one asks for them. For touch the maker's code asks one finger at a time and gets twelve frames back, about 1.6 ms of the line. Five fingers take about 9 ms of it, where the wrist leaves some 0.6 of every millisecond: at 20 images a second about 17% of the line. But the bridge has room for three answers a millisecond on each channel, so twelve in a row may be lost in it unless it holds them back, which its maker does not say. One value a finger, which the hand gives too, is one frame.
- **Against the spec: proprioception is asked at [1 kHz](../../spec/07-firmware-and-software.md#72-real-time-requirements), and these three joints an arm would be read at 500 Hz.** Balance asks for 500 at least, and is met. **GEMs-v0's wrists are let off it** (Plone, the same day); what that costs is said there.
- Not tried, any of it: that the bridge passes the hand's and DAMIAO's frames, which its maker's word "transparent" (透传) implies; and the line itself, with its branches in the forearm and its two ends closed.

**Open.** Trunk roll's module is SEmotor's, and the pages read name no bus for it: that joint is not reached yet. The inertial unit can go to a serial port of the real-time computer; that it carries 1 kHz there is not checked. The hands take CAN or RS-485, and go by CAN through the arms' bridges since 2026-12-26, so the real-time computer sends their frames, whoever decides what the hand does.

**Power.** The real-time computer draws 26–35 W typically, the OBC about 5 and the router at most 20: together up to about 0.7 W per kilogram of body, which the estimate of `p` ([§6m](#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24)) did not count.

### GEMs-v0's links and keys (2026-12-24, plan D-7 and D-16)

| Part | Chosen | What decided it |
|---|---|---|
| Uplink and fallback | Teltonika RUTC50, order code RUTC50 21****: Wi-Fi 6, 2402 Mbps at 5 GHz, and 5G, 550–900 Mbps up at best, in one box | It changes from Wi-Fi to the mobile network by itself; five gigabit ports; 452 g, 130 × 43 × 103 mm; −40 to 75 °C; at most 20.2 W [51] |
| Mobile antennas, two | Taoglas FXUB85, 500 mm cable, SMA (Plone, 2026-12-25) | 617–5925 MHz in one flexible strip, 164 × 21 mm; mean efficiency 69% at 617–960 MHz, 62–65% to 2690, 80% at 3300–5000; the cable reaches from the chest to the head without a joint [64] |
| Wi-Fi antennas, three on one strip | Taoglas FXP523, with three short adapters from U.FL to RP-SMA (Plone, 2026-12-25) | One strip of 80 × 20 mm for all three sockets; mean efficiency 33–45% at 2.4 GHz, 53–60% at 5 [65] |
| Secure element | The TPM 2.0 on the real-time computer's board | Already there, on the computer that keeps the log [52] |
| Beacon | Raytac AN54LQ-15, chip antenna | nRF54L15: keys kept in a unit of their own, a clock that runs while the rest is off; certified, 13.7 × 9.5 mm, with a demo board to measure on [53][54] |

**Its supply.** The router takes 9–50 V and the full pack is 50.4, so it is not fed from the pack. It takes the 24 V rail, which has the more room: about 8 A of 12.5 with it, 9.9 with the nine fans since 2026-12-25.

**How the computers are joined** (changed on 2026-12-26, Plone, so that fewer cables cross [the neck](../mechanical/frame/README.md#the-necks-cables)). The edge module and the OBC, both in the chest, meet at a small network switch there, and one line goes from it up to the router's switch in the head, where the real-time computer has a port of its own; before, each of the three took a port of the router. The real-time computer's other port is the joints' EtherCAT. The OBC so reaches the real-time computer when the edge module fails. When the router, the switch or the line between them fails, the real-time computer is cut from both sources of commands, and its supervisor brings the body to a supported posture ([spec 07.3](../../spec/07-firmware-and-software.md#73-what-the-real-time-code-must-guarantee)); a second way, by a serial port or a network adapter on USB, is open, and would be one more cable through the neck.

**The switch is a candidate only**: BotBlox's GigaBlox Nano, a board of about 25 mm square with four gigabit ports; its own supply boards take 5.1 to 60 V. That is from [dealers' and maker's pages as a search excerpted them](https://amphenol-aerospace.com/products/gigablox-nano); the maker's page could not be opened, and its mass and height are not known.

**The reading camera and the microphones' board are on the real-time computer's USB** (Plone, 2026-12-26), since both stand beside it in the head and the edge module does not. It has three USB 3.2 ports. It passes the picture and the sound on over the network; it does not look at them. **Open:** what this traffic costs the balance loop's timing, to be measured under load on this board; if it costs too much, they need another computer in the head or another way down.

**The tunnel ends at the body's computers, not at the router.** The router can make encrypted tunnels of its own, but its firmware is its maker's; what crosses it is already encrypted under the body's key.

**Left.** 60 GHz: no module found gives the 8 Gbps this version named before; it is GEMs-v1's. A radio card inside a computer is lighter, but it gives no switch, and the link would fall with that computer.

**Five of the router's eight antenna sockets are used** (Plone, 2026-12-25): three for Wi-Fi and two for the mobile network. Four mobile strips do not all keep the 20 mm from metal that their maker asks. The satellite socket is empty because GEMs-v0 works indoors. Two mobile antennas in place of four lower what the fallback can carry; by how much is not known.

**Open.** What the Wi-Fi carries inside a building and its delay; which two of the four mobile sockets to use: on the RUTX50 a post on the maker's forum names the first and the last for sending on every band [66], and for the RUTC50 nothing was found; what the antennas give inside the body, and what 500 mm of thin cable loses; the cables' mass; whether the router's own processor, two cores at 1.3 GHz, passes 1 Gbps.

## 6. The decision

The finding of §1 had no technical answer — three options, trading against each other. They are kept here because a design that does not record what it turned down cannot explain itself later.

| Option | What it costs | |
|---|---|---|
| **A — Raise the declared torque density to ≥75 Nm/kg** | Commits the design to the top of the commercial market. Part availability narrows sharply and there is no margin left to trade away | **✅ taken** |
| **B — Accept a higher `f_act`** | At 52 Nm/kg, `f_act` = 0.51: γ = 9.9 at two hours and 81.8 at four. Endurance collapses below two hours and the mass envelope of spec 02.5 becomes wrong | rejected |
| **C — Reduce what the body must do** | Lower peak torque means less payload, gentler gait, less dynamic recovery. The legs dominate, so this means a body that walks rather than one that catches itself | rejected on 2026-09-22 — **reopened and taken in part on 2026-09-26** for the arms only, see §6b: the 30 kg payload it was weighed against was a stress test, not the specification's group 2 capability |

### What option A committed the design to

**75–90 Nm/kg peak, over module mass — 80–90 since 2026-09-26; on 2026-11-23, 133 for legs and trunk and 80 for arms, wrists and neck; since the same day no density, a bought module at each joint (§6f), which gives 110 and 58, then 100 and 58 (§6g).** Only a handful of commercial modules reach it — the hollow-shaft planetary at 88.7 Nm/kg is at the very top of what is claimed, and a mainstream 52 Nm/kg module does not qualify. Supply is thin and will stay thin.

**The specification now states the basis**, which is the part that actually prevents a repeat. The original error was not only a wrong number: 30–36 Nm/kg is a reasonable figure *on the integrated basis*, and it was being used as if it were peak-over-module. A density with no basis attached is a number waiting to be misread.

**The two bands are now one constraint.** 80–90 Nm/kg mapped onto `f_act` 0.30–0.34 then; at the densities declared on 2026-11-23 `f_act` was 0.27 at 82 kg, and with the bought modules of §6f it was 0.33 at 98.2 kg, 0.35 at 105.6 kg with §6g's checks and 0.351 at 107.0 kg with §6k's, the band's top raised to 0.36 the same day ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#what-the-two-figures-give)), each derivable from the other, and `scripts/gems_budget.py --check` holds them together — including the actuator-mass column, which it did not cover before and which is exactly where this drift hid.

## 6a. Trunk lateral-bend torque — research, 2026-09-26

Decision D-9 added a lateral-bend axis to the trunk ([kinematics §1.4](../kinematics.md#14-the-trunk-is-a-spine-not-a-waist)). It has no torque figure yet. Two things were found, and one was not.

**What the trunk figures already in the table rest on.** Nothing. The waist rows — trunk pitch 1.54 Nm/kg (200 Nm at 130 kg) and trunk yaw 0.77 Nm/kg — had no source in §7; they were assumed when the table was written. The source found for lateral bend below covers all three axes, and has replaced both.

**Human trunk torque per kilogram, all three axes — Pan et al. 2025 [14] (open access at the DOI; its licence is CC BY-NC-ND, so it is cited, not vendored).** 122 asymptomatic adults, 61 male (24.5 ± 2.3 y, 73.4 ± 15.0 kg, 175.6 ± 6.8 cm) and 61 female; Bionix Sim3 Pro dynamometer; median peak torque, normalised to body weight:

| Axis | Isometric, male | Isometric, female | Isokinetic 15°/s, male | Isokinetic 15°/s, female |
|---|---|---|---|---|
| Extension (trunk pitch) | **1.74 Nm/kg** | 1.63 | 0.69 | 1.40 |
| Flexion | 1.15 | 1.05 | 0.58 | 0.93 |
| **Lateral bending, left / right (trunk roll)** | **0.95 / 0.91** | 1.00 / 0.86 | 0.47 / 0.46 | 0.88 / 0.78 |
| Axial rotation, left / right (trunk yaw) | **0.74 / 0.64** | 0.66 / 0.66 | 0.35 / 0.40 | 0.43 / 0.53 |

Sex differences vanish once normalised (P > 0.05), so the male isometric column is used as the figure. The isokinetic values are lower because the device's slow constant-velocity protocol is not a peak-effort condition; they are not a dynamic peak. Lateral bending is **0.55 × extension**.

**Cross-check, two engineered waists and one robot URDF:**

| Source | Roll : pitch | Note |
|---|---|---|
| 3-DOF coupled tendon-driven humanoid waist, *Advanced Robotics* 2023 [15]; full specification repeated in the same group's 2025 paper [19] | 0.50 | Designed pitch : roll : yaw = 4 : 2 : 1, realised as 87.0 / 53.0 / 22.2 Nm static from three RMD X8 Pro actuators of 13.0 Nm nominal each. ROM pitch −30…60°, roll ±30°, yaw ±90°. Sized for a torso surrogate of **10 kg at 0.2 m** — a ~20 Nm gravitational moment — so the absolute figures are for a light upper body; only the ratio transfers |
| Flexinoid tensegrity spine, *Scientific Reports* 2025 [18] | — | No torque figures for pitch or roll; actuators are 1.89 N·m servos with elastic assistance. Its value is as a mechanism reference — see kinematics §1.4 |
| Unitree G1 URDF, 29-DOF [16] | 1.0 | waist_roll = waist_pitch = 35 Nm, waist_yaw 88 Nm, robot 35.1 kg. An outlier: G1's pitch and roll travel only ±30°, both sized far below its yaw |

Human strength and a waist engineered to match human balance agree at **about 0.5–0.55**. The G1 ratio is set by its small-travel design, not by need.

**Decision, 2026-09-26: option B, floor 80.** All three trunk axes take the male isometric figures of [14]; the declared density floor of spec 02.6 moves from 75 to 80 Nm/kg — 80 rather than the computed 78 so that the next figure sized does not break the band again, and because 80 is the density the shoulder-torque table of spec 02.6 already used. The band narrows to 80–90: the design stands 10 Nm/kg, not 15, below the top of the commercial market. The options as they were weighed, at the 130 kg point:

| | Pitch | Roll | Yaw | Σ torque | `f_act` at 75 | at 80 | at 88.7 | Density for `f_act` ≤ 0.35 |
|---|---|---|---|---|---|---|---|---|
| Today, no roll | 200 | — | 100 | 3414 Nm | 0.350 | 0.328 | 0.296 | 75.0 |
| **A** — add roll at 0.95 Nm/kg, keep the assumed pitch and yaw | 200 | 124 | 100 | 3537 Nm | 0.363 | 0.340 | 0.307 | **77.7** |
| **B** — all three trunk axes from [14]: 1.74 / 0.95 / 0.74 Nm/kg | 226 | 124 | 96 | 3560 Nm | 0.365 | 0.342 | 0.309 | **78.2** |

Either option moves the floor of the declared density band (spec 02.6) from 75 to about 78 Nm/kg; B also replaces two unsourced constants with sourced ones. B was taken.

**What was not found:** a dynamic lateral trunk moment during the motions the axis is for — twisting to protect the body in a fall, righting from the ground. Isometric strength is a floor on capability, not a peak dynamic demand. Asymmetric-lifting biomechanics report lateral bending moments at L5/S1 rising with task asymmetry [17], but no peak figure was obtained.

## 6b. Arm payload and the two parts of `f_act` — 2026-09-26

**What was found.** The shoulder rows were sized for 30 kg in one hand at 0.70 m, the fingertip, and shoulder roll for 22 kg at the same lever, with the arm's own weight left out. 30 kg one-handed with the arm straight out is above what a strong human does; it was a stress test that had drifted into the table, and spec 02.6 described it only as "loads in the tens of kilograms at short to medium reach". The lever was also wrong in kind: a held object's weight acts at the grip centre, about 0.06 m beyond the wrist, not at the fingertip.

**Decision: 15 kg in one hand, arm straight and horizontal, load at the grip centre; shoulder roll 11 kg in the same posture abducted.** Sized at the grip centre — 0.64 m from the shoulder, 0.32 m from the elbow ([kinematics §2](../kinematics.md#2-reach-and-segment-lengths)) — with the arm's own weight added: the joint modules distal to each joint, weighed at the floor density from their own torque in the same table, plus allowances of 0.8 kg upper-arm structure, 0.6 kg forearm structure and 0.6 kg hand that are `⟦IMPL⟧` until CAD exists.

| Joint | Before | Payload now | Self-weight | Peak now |
|---|---|---|---|---|
| Shoulder pitch | 206 Nm | 94 | 15 | **109 Nm** |
| Shoulder roll | 151 Nm | 69 | 15 | **84 Nm** |
| Elbow | 112 Nm | 47 | 5 | **52 Nm** |

The total falls from 3560 to **3112 Nm**; `f_act` at 80 Nm/kg from 0.34 to **0.30**; the arithmetic would now allow a floor of 68 Nm/kg. **The floor stays at 80**: the margin is kept for D-1 on the knee, for a dynamic trunk figure above the isometric one, and for the continuous-torque question below.

**The two parts of `f_act`.** The finding of §1 that "a lighter body is worse" and its option C were argued with the whole actuator mass treated as a fraction of the body. It is not. Leg and trunk torque scales with body mass — 18.09 Nm per kilogram of body, 2352 Nm at 130 kg — so those actuators are a true fraction, `f_act_s` = 0.226 at 80 Nm/kg. Arm, wrist and neck torque is fixed by payload and geometry — 760 Nm, **9.5 kg** of actuator at 80 Nm/kg — and is non-scaling mass, which belongs in `m_ext` of the loop beside armour and sensors. `scripts/gems_budget.py` now takes the torque density and carries the split; with it the 4-hour point comes out at 129.3 kg and γ = 3.38, where the lumped model said 129.5 kg and γ = 4.5. The body mass is the same because the fixed part was hiding inside the 0.30; the growth factor is lower because the arms do not grow with the armour. Consequences, at the same operating point and 15 kg payload:

| Change | Body | Hip pitch | `f_act` |
|---|---|---|---|
| Reference of that morning, 4 h, 65% armour, 450 Wh/kg, 1.75 m | 129 kg | 227 Nm | 0.30 |
| Pack at 900 Wh/kg | 99 kg | 175 Nm | 0.32 |
| No armour, skin only | 99 kg | 175 Nm | 0.32 |
| Both | 76 kg | 134 Nm | 0.35 |
| **D-8 as decided that evening: 2 h with a dock, 65% armour, 1.65 m** | **96 kg** | **170 Nm** | **0.32** |

A lighter body lowers every leg and trunk module's torque and the peak power the pack must supply, and raises `f_act` slightly because the fixed part is divided by less body. At 30 kg payload the last row would be 0.39, outside the band: the payload decision is what lets the body get lighter. No row brings the hip under the 78 Nm of the one qualifying module, so D-2 is not settled by mass.

**Where the ceiling is, on three bases.** The density band is at the top of the market, and the market is not the ceiling:

| Tier | Figure | Basis |
|---|---|---|
| Physics | Torque is rotor volume × air-gap shear stress, and shear stress in electric machinery runs from a few kPa in small machines to about 100 kPa in very large, well-cooled ones [20]. A joint-sized motor sits at the low end; the reducer multiplies torque at the cost of its own mass | Bound, not a figure |
| Laboratory | **64.2 Nm/kg** peak — cycloidal quasi-direct drive, 89.9 Nm peak, 37.5 Nm continuous, Zhu et al. 2024 [21]; 1.40 kg by division, the paper's own mass figure not read | Peak over module mass |
| Market | **78 Nm peak, 26 Nm rated, 879 g** in the one module found at or above the floor, CubeMars AKH70-16 [22]: 78 / 0.879 = 88.7 Nm/kg, the figure the band's top rests on | Peak over module mass, as claimed |

The laboratory record is below the market claim, which is the usual sign that the two are not on the same basis: the laboratory figure is a full module with its housing, the market figure a compact planetary module at 16:1 whose 879 g the datasheet does not break down. **Resolved 2026-09-26 by the author from the specification summary of the CubeMars page**: peak torque is **78 Nm**, not the 85 Nm the search excerpts and reseller listings carried, and 78 / 0.879 = 88.74 Nm/kg exactly. The three figures are consistent, and the module is 7 Nm smaller than this document assumed until then — hip yaw, at 81 Nm, and shoulder roll, at 84 Nm, moved above it. The page's torque–speed curve at 48 VDC runs to 85 Nm, which is where the 85 figure came from; at that end the module turns at about 53 rpm and puts out about 470 W, so its **peak specific power is about 0.53 kW/kg**, against the 3–5 kW/kg spec 02.6 declares — an open finding for spec 02.7, where the actuator side of the peak-power comparison rests on that band. The module's interface is dual CAN, not EtherCAT. Price on the page: USD 598.90, recorded in the AVL as the first verified price.

**From the manufacturer's documents, read 2026-09-26** (supplied by the author; copyrighted, so cited and not vendored — [23][24][25]):

| Item | Figure | Source |
|---|---|---|
| Torque coefficient at the output, AKH70-16 | 2.8334 Nm/A; force-control ranges ±13 rad/s, ±110 Nm | [23] §4.2 |
| Torque coefficient at the output, AKH70-48 | 8.8123 Nm/A; ranges ±5 rad/s, ±280 Nm | [23] §4.2 |
| Drive board for both, AK70-4820-2D-A3 | 48 V rated, 18–52 V; **20 A rms rated, 60 A peak**; CAN 1 Mbps; −20…65 °C ambient, 100 °C board limit; 21-bit inner and 15-bit outer encoder; ≤1 W standby | [24] §1.1 |
| Envelope | Ø90 × 60.5 mm, Ø42 output boss, Ø7 through bore; housing mount 12 × M3 on Ø81; output face 6 × M4, 8 × M2.5, 4 × Ø3 dowels | [25] |
| AKH70-48 specification table, as far as the page shows it | 48:1, 21 pole pairs; **74 Nm rated at 28 rpm and 6 A DC** (≈ 217 W mechanical); back-drive torque 2.22 Nm; backlash 12 arcmin; NTC temperature sensor (MF51B103F3950); bearing ratings C 5680 N, C₀ 8680 N; 65 dB at 65 cm; 1396 g. The peak-torque, inertia, motor-constant and time-constant cells were blank in the copy read | [26], screenshot supplied by the author |
| Peak torque duration, thermal time constant | **not stated in any of the three documents, nor on the page.** A search engine's generated answer offering "under 0.5 s", "0.5–2 s" and "over 2 s" phases was seen and is not evidence: no CubeMars document read here gives those figures | — |

So 78 Nm at 2.83 Nm/A is 27.5 A, inside the board's 60 A peak, and the manual's ±110 Nm command range is the drive's limit, not the motor's rating. The thermal question of the previous paragraph stays open: the documents give rated and peak, not how long peak may be held.

**Torque density is a ratio choice.** The AKH70-48 is the same motor and drive behind a three-stage 48:1 reducer: 222 Nm peak, 74 Nm rated, 1396 g, **159 Nm/kg** [26] — 1.8 times the density this document called the top of the market, bought with output speed: ±5 rad/s against ±13 rad/s. Against the 130 kg table of that morning, at 48:1 every leg and trunk joint was covered except hip pitch and knee at 230 Nm (short by 8) and trunk pitch at 226 (short by 4); at the 96 kg reference point of D-8, decided that evening, every joint is covered, hip pitch and knee at 170 Nm with 29 kg of carry capacity to spare. What is not known is whether ~5 rad/s at the output is enough for gait and for catching a fall; that is the measurement D-2 now turns on, and the sizing table gains a speed column when it exists.

**Load cases and carry capacity.** Decision D-11 of the same day limits the declared loads to static objects and puts a held load onto the leg and trunk rows ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#load-cases)). The sizing script prints the case table and the mass the legs can carry against this module's 222 Nm peak and 74 Nm rated torque; at the old 4-hour point the body alone exceeded the peak, at the 2-hour, 1.65 m reference point of D-8 29 kg is left for the hands.

**In-house design is not an option.** By the author's rule of 2026-09-26, revised 2026-11-05 ([`CLAUDE.md`](../../CLAUDE.md) §2), GEMs designs the system and buys its components: no part that performs a function the market sells — an actuator, a reducer, a drive board — may be proposed as something to build rather than buy. The "design them" branch of D-2 is withdrawn; what remains is which bought module, at which ratio, and how several combine.

**The continuous-torque gap.** Every figure in the sizing table is a peak, and the density band is peak over module mass. The rated figures are 26 of 78 Nm for the market module and 37.5 of 89.9 Nm for the laboratory one — about a third. A joint that must hold its peak for longer than the module's thermal time constant is sized by the rated figure, at roughly three times the mass. Which joints those are — the trunk holding a lift, the shoulder holding the declared 15 kg — is not decided here, and is the third reason the floor stays at 80 rather than falling to 68.

## 6c. Knee torque — D-1, 2026-11-21

**What was assumed.** The sizing table set the knee equal to hip pitch, 1.77 Nm per kilogram of body — 170 Nm at the 96 kg reference point — with no source of its own.

**What the gait data say.** Peak internal knee extension moment in healthy adults, normalised by body mass, as tabulated from the primary studies by Zhang et al. [27]:

| Task | Peak extension moment | Studies | Highest |
|---|---|---|---|
| Level walking | 0.13–0.95 Nm/kg, first stance peak | 11 | 0.95 |
| Stair ascent | 0.45–1.41 Nm/kg | 7 | 1.41 — McFadyen and Winter, 3 subjects, 22 cm riser |
| Stair descent | 0.37–1.62 Nm/kg, second stance peak | 7 | 1.62 — the same study; 1.35 at a 17 cm riser (Riener et al., 10 subjects) |
| Rising from a seat | 0.62–2.19 Nm/kg | 9 | 2.19 from one subject (Wu et al.); the other eight 0.62–1.29, and 1.14 is the highest from more than one subject |
| Running — not declared when this was checked; listed in the [motion envelope](../../versions/v1/spec/02-structure-and-motion.md#motion-envelope) on 2026-11-22, figures open | 1.16–2.57 Nm/kg | 5 | — |

**What it settles.** 1.77 Nm/kg covers every walking, stair and seat figure in the review but the single-subject 2.19: 9% above the highest stair figure, and 56% above the highest sit-to-stand figure measured on more than one subject. Rising from a seat is a declared task — the dock is a seat (DK-2). The figure stands, now with a source; nothing in the mass loop changes.

**What it does not settle.** No figure was obtained for rising from a deep squat or from the floor — which the knee's declared range ([kinematics §1.5](../kinematics.md#15-range-of-motion-mechanism-not-biology): 140° human, 200° mechanical) and recovery from a fall imply — nor for landing from a step or a drop; both are dynamic events. The figures are human, produced by human movement strategies, and a body that moves differently loads its knee differently. Those are why the 80 Nm/kg floor keeps its margin (§6b).

**Against human strength.** Šarabon et al. [28] pooled 411 studies of maximal isometric knee extension: adult men 2.92–3.45 Nm/kg at mid-range knee angle, adult women 2.08–2.74, older men 1.74–2.16 (pooled 95% confidence intervals). At 1.77 the knee has the strength of an older man: enough for the declared tasks, not a young adult's reserve.

**Two misreadings in [12].** Its walking knee moment, "0.46–1.27 Nm/kg", is Zhang et al.'s peak-to-peak range of the moment over the gait cycle, not a peak. Its knee extension moment of "3.0–3.4 Nm/kg … during the lift phase" of floor-to-waist lifting cites Šarabon et al., whose figures are maximal isometric strength, not a moment measured while lifting. Neither figure is used here. The hip row, which cites [12] and [13] together, was re-traced on 2026-11-22: neither carries its 100–150 Nm (§6d).

## 6d. Actuator candidates — D-2, 2026-11-22

**What D-2 turns on.** At the 96.2 kg reference point the AVL's module, CubeMars AKH70-48, covers every leg and trunk torque, but its output runs to about 5 rad/s (§6b). Torque does not settle D-2; speed does.

**What speed the knee needs.** Normative data from 36 healthy adults (Mentiplay et al. 2018, tabulated by Banky et al. [29]): mean peak knee angular velocity in swing is 219 °/s (3.8 rad/s) at 0.40–0.59 m/s and 384 °/s (6.7 rad/s) at 1.40–1.60 m/s, with ±1.96 SD at the faster speed spanning 294–474 °/s (5.1–8.3 rad/s); ankle dorsiflexion in swing reaches 214 °/s (3.7 rad/s) at that speed. The hip is slower: 2.3 rad/s, with a 97 Nm (1.3 Nm/kg) peak, for a 75 kg human walking at 1.6 m/s (Yu et al. [30], citing their own source). The knee sets the speed. Its two demands do not coincide — peak torque in stance at low speed, peak speed in swing at low torque — so a module must reach both corners of its torque–speed curve, not both at once. A simulated Unitree G1 reaches 16.6 rad/s at knee and hip pitch in fast walking [31]; the G1 is a 1.3 m robot, whose shorter leg turns faster at the same walking speed, so the figure bounds nothing for GEMs and is kept as a robot's reference only.

**Walking's top speed is declared at 1.0 m/s (2026-11-23).** The [motion envelope](../../versions/v1/spec/02-structure-and-motion.md#motion-envelope) of spec 02.6 lists walking as a region of cadence and step length, with running beside it; when this section was written every figure was open (2026-11-22), and the knee's speed requirement was part of D-2. At 1.0 m/s the simulated robot of §6e asked the knee for 6.7–6.9 rad/s. For human walking: 6.7 rad/s mean and 8.3 rad/s at the upper bound for ordinary walking at 1.4–1.6 m/s, 3.8 rad/s for a slow 0.5 m/s.

**The AVL's module does not reach it.** AKH70-48 at ±5 rad/s is below the mean knee swing speed of ordinary walking, in the lower tail of its spread. AKH70-16 has the speed, ±13 rad/s, and 78 of the 170 Nm.

**Candidates for hip pitch, knee and trunk pitch (170, 170 and 167 Nm).** Found through an open actuator dataset [32] — 565 module variants, a secondary source with one maintainer — and each figure below read from the manufacturer's datasheet as the dataset copies it:

| Module | Reducer | Peak / rated torque | Output speed | Mass | Nm/kg | Bus | Supply | Source |
|---|---|---|---|---|---|---|---|---|
| CubeMars AKE90-8 | planetary 8:1, quasi-direct drive | 170 / 55 Nm at 120 rpm | 210 rpm no-load = 22.0 rad/s | 1400 g | 121 | CAN | 48 V | [33] |
| MyActuator RMD-X12-P20-320 | planetary 20:1 | 320 / 85 Nm at 100 rpm | 125 rpm no-load = 13.1 rad/s | 2.4 kg | 133 | EtherCAT, CAN, RS-485 | 48 V | [34] |
| ENCOS EC-A10020-P2-24 | planetary 24:1 | 330 / 100 Nm at 115 rpm | 123 rpm peak = 12.9 rad/s | 2172–2211 g | 149–152 | CAN (CAN FD) | 48 V | [35] §7.2 |
| PHYBOT PhyArc 102 | cycloidal 25:1 | 244 / 60 Nm at 100 rpm | 124.2 rpm no-load = 13.0 rad/s | 1.0 kg | 244 | Ethernet and CAN FD, own protocol | 72 V (24–72 V) | [36] |
| CubeMars AKH70-48, the AVL's, for contrast | planetary 48:1 | 222 / 74 Nm at 28 rpm | ±5 rad/s command range | 1396 g | 159 | CAN | 48 V | [23][26] |

The speeds are on the basis each datasheet gives — no-load, peak, or command range — and are not one basis.

**What the table says.**
- Every candidate is above the 80 Nm/kg floor, so none strains the mass loop. At 1.77 Nm per kilogram of body and load, the capacity left for a load is 0 kg for AKE90-8 (170 Nm is the knee's figure exactly), about 42 kg for PhyArc 102, and 85–90 kg for the X12 and the ENCOS module.
- Rated torque is 25–33% of peak in every row, so the continuous-torque gap of §6b stands. ENCOS is the one manufacturer found that publishes temperature-rise curves ([35] §8.5 for its P1-12, §7.5–7.6 for the P2-24; read in §6e), the kind of data that gap needs.
- The reducer conflict D-2 names can be settled by a bought module either way. `hardware/mechanical` §2 asked for cycloidal reducers at hip and knee — revised on 2026-11-22 to cycloidal or planetary, not strain-wave, since its reason rules out strain-wave gears only — and cycloidal modules are on sale — PhyArc here, LeadShine's HRV2 at 120–160 Nm in the dataset with no speed given; MyActuator's own cycloidal line, CEM, stops at 45 Nm [37]. The planetary rows are what the electrical selection assumed. Only the 8:1 row keeps the backdrivability that §2 argues for the arms; the others are 20:1 to 25:1.
- Only MyActuator offers EtherCAT on the module; the others need the CAN-to-EtherCAT bridge of plan E-5. PhyArc wants 72 V and the rest 48 V, which ties the choice to D-4.

**Since 2026-11-23** a bought module is declared at each joint (§6f, spec 02.6) and the reference point is 102.3 kg (§6m), 107.0 kg at 20 W/kg and 450 Wh/kg (§6k), 105.6 kg before static holds entered the check (§6g), 98.2 kg before walking's RMS entered the check; earlier that day the legs and trunk were declared at 133 Nm/kg, the X12's figure, at 82.3 kg. The torques in this section are at the 96.2 kg point of its date: AKE90-8 at 121 Nm/kg falls below the declaration; ENCOS, PhyArc and the AKH70-48 are above it.

**The direction, picked 2026-11-23 (Plone), and superseded the same day by §6f,** which keeps the P2-24 only at the ankle pitch and as an alternate elsewhere. ENCOS EC-A10020-P2-24 is the main candidate for hip pitch, knee and trunk pitch, with the RMD-X12-P20-320 and PhyArc 102 as alternates, ranked in that order in the [AVL](../bom/avl.csv); the AKH70-48 rows at those three joints are dropped, since at ±5 rad/s it does not reach the knee's 6.7–6.9 rad/s in walking at 1.0 m/s. None is procured, and no price or availability outside China has been read. The three modules' keep-outs, Φ124 × 85 mm on each joint's axis, are in the [CAD skeleton](../mechanical/skeleton/) (plan M-1).

**PhyArc 102 at 48 V.** Its sheet [36] gives 72 V as the rated voltage and 24–72 V as the supply range, and every speed at the rated voltage; it has no figure at 48 V. Scaled by voltage, as a motor's no-load speed scales with its back-EMF, 124.2 rpm becomes about 83 rpm, 8.7 rad/s — an estimate, not the manufacturer's: above the knee's speed in walking at 1.0 m/s, below the 11–12 rad/s of running. On a 48 V bus it is not a knee module for running; it stays an alternate for a 72 V bus (D-4).

**The other joint classes, matched (2026-11-23).** Each joint's torque at the 82 kg point of `actuator_sizing.py`, against the reducer class of [mechanical §2](../mechanical/README.md#2-reducers-by-joint-class) — legs and trunk not strain-wave, shoulder and elbow QDD planetary 6:1–15:1, wrist and neck harmonic — at 48 V, with the knee at 11 rad/s or more for running (§6e), hip pitch at 7.4 rad/s or more (the hip's highest in running at 2.5 m/s, §6e) and ankle pitch at 3.7 rad/s or more (walking, above; no figure for running). The lightest module that meets each, among the 565 of the dataset [32], against the mass the declared density allows at that joint. ENCOS's figures were read from its manual [35]; the other makers' are the dataset's, and only SEmotor's were checked against its sheet:

| Joint | Needs | Allowed at 133 or 80 Nm/kg | Lightest ENCOS | Lightest of any maker |
|---|---|---|---|---|
| hip pitch ×2 | 145 Nm | 1.09 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | SEmotor SETZ70CI-1GA, 156 Nm, 0.90 kg |
| hip roll ×2 | 101 Nm | 0.76 kg | EC-A6416-P2-25, 120 Nm, 0.81 kg | SEmotor SEAF70A16NG02, 104 Nm, 0.80 kg |
| hip yaw ×2 | 51 Nm | 0.38 kg | EC-A4315-P2-36, 75 Nm, 0.48 kg | the same |
| knee ×2 | 229 Nm | 1.72 kg | EC-A10020-P2-24, 330 Nm, 2.19 kg | the same |
| ankle pitch ×2 | 170 Nm | 1.28 kg | EC-A10020-P2-24, 330 Nm, 2.19 kg | SEmotor SETZ70CI-1HA, 227.5 Nm, 1.05 kg |
| ankle roll ×2 | 44 Nm | 0.33 kg | EC-A4315-P2-36, 75 Nm, 0.48 kg | the same |
| trunk pitch | 143 Nm | 1.07 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | SEmotor SETZ70CI-1GA, 156 Nm, 0.90 kg |
| trunk roll | 78 Nm | 0.59 kg | EC-A6416-P2-25, 120 Nm, 0.81 kg | DAMIAO DM-J6248P-2EC, 97 Nm, 0.63 kg |
| trunk yaw | 61 Nm | 0.46 kg | EC-A4315-P2-36, 75 Nm, 0.48 kg | the same |
| shoulder pitch ×2 | 104 Nm | 1.30 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | Motorevo RR-PA-100-2012, 151 Nm, 1.26 kg |
| shoulder roll ×2 | 80 Nm | 1.00 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | HCFA Hu-GRS090N, 90 Nm, 0.93 kg |
| shoulder yaw ×2 | 60 Nm | 0.75 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | Motorevo RR-PA-100-1010, 63 Nm, 0.90 kg |
| elbow ×2 | 50 Nm | 0.62 kg | EC-A10020-P1-12, 150 Nm, 1.37 kg | SEmotor SETZ70CI-1DA, 58.5 Nm, 0.70 kg |
| wrist ×6 | 20 Nm | 0.25 kg | EC-A3814-H14-107, 60 Nm, 0.43 kg | Xynova HR100-43-20, 20 Nm, 0.24 kg |
| neck ×2 | 15 Nm | 0.19 kg | EC-A3814-H14-107, 60 Nm, 0.43 kg | Xynova HR100-43-20, 20 Nm, 0.24 kg |
| **31 joints** | | **22.5 kg** | **32.2 kg** | **23.3 kg** |

**What the match says: the declared density is a module's, not the joints'.** 133 Nm/kg is the X12's own peak over its own mass; the loop turns it into a mass at each joint as torque over density, as if a module came in every size at that density. Bought modules come in steps, and a joint's module carries the torque of the next step up: the knee's 229 Nm is carried by a 330 Nm module, so the knee is 2.19 kg where the loop allows 1.72. No ENCOS module is inside its joint's allowance at any joint. Of any maker, only SEmotor's are, at hip pitch, trunk pitch and ankle pitch — the least checked modules of the table, below — and the five smaller leg and trunk joints, hip roll and yaw, ankle roll, trunk roll and yaw, have none: their lightest modules are 5–46% over. At 80 Nm/kg the arms are inside at shoulder pitch, shoulder roll and the wrists, and over at shoulder yaw, the elbow and the neck. With bought modules in place of the declared density, and the loop run again until the modules and the body agree:

| Modules | Body | Actuators | `f_act` | Pack | Knee RMS in running |
|---|---|---|---|---|---|
| Declared densities (spec 02.6) | 82.3 kg | 22.5 kg | 0.27 | 3.29 kWh | 79 Nm |
| ENCOS at the knee, the lightest of any maker elsewhere | 83.7 kg | 23.3 kg | 0.28 | 3.35 kWh | 80 Nm |
| ENCOS P2-24 at hip pitch, knee and trunk pitch, as picked; the lightest of any maker elsewhere | 90.0 kg | 27.2 kg | 0.30 | 3.60 kWh | 86 Nm |
| ENCOS at every joint | 103.2 kg | 35.3 kg | 0.34 | 4.13 kWh | 99 Nm |

Every row converges and stays inside the `f_act` band of spec 02.2. The knee's RMS is 0.96 Nm/kg of body (§6e); ENCOS's bench takes 80 Nm from 30 to 100 °C in 56 s and 85 Nm in 46 s at 6.0 rad/s, so running's 60 s is short again in every row but the declared one: by about 4 s at 83.7 kg, by more at 90 kg, and at 103 kg far beyond the bench's last row.

**The lightest row is the least checked.** Its hip pitch, trunk pitch and ankle modules are SEmotor's SETZ70CI series, whose sheet ([32], `datasheets/24_小象SEmotor.pdf`) gives a continuous stall torque of 24 Nm against the 156 Nm peak of the -1GA and 35 Nm against 227.5 Nm for the -1HA, and limits the peak to 1 s or less (its note 3). That a 1 s peak at 15% continuous serves a hip in gait has not been checked; the dataset carries neither figure. The DAMIAO, Motorevo, HCFA and Xynova figures are the dataset's alone, and the Xynova wrist module meets 20 Nm with no margin. Only ENCOS publishes the temperature-rise curves that a duration needs.

**Closed the same day (§6f).** The author chose to declare the module at each joint rather than a density (Plone, 2026-11-23). The lightest rows of the table above did not survive their sheets: the dataset's figures are not the makers', and the makers' sheets say less than the dataset implies. §6f reads them, sets the rule a module must pass, and gives the set the loop now carries.

**Two open points of D-1, re-checked.** No figure was found for the knee moment of rising from a deep squat or the floor; it stays open. The hip row's 100–150 Nm at 70 kg is not in [12], whose hip figures are 0.5–1.0 Nm/kg in walking, nor in [13], which is qualitative and cites a 53 Nm module as its example: the 1.77 Nm/kg it scales to stands as an assumption, above the 1.3 Nm/kg of [30].

## 6e. Running and balance recovery — D-2, 2026-11-22

**Why these two.** The [motion envelope](../../versions/v1/spec/02-structure-and-motion.md#motion-envelope) of spec 02.6 lists running (row 5) and balance recovery (row 7) beside walking, and names them as the rows most likely to size the leg modules. This section gathers the figures for both; it declares none of them.

**Running: what the human knee and hip do.** Computed here from the public dataset of Fukuchi et al. [41] — treadmill running at 2.5, 3.5 and 4.5 m/s, 39 participants, 70.5 ± 8.9 kg, 175.8 ± 7.1 cm. Its processed curves are each participant's average over more than 30 cycles, at 101 points of the gait cycle; flexion is the angle about Z, moments are internal and per kilogram. The cycle time, which the processed curves do not carry, was taken from the treadmill's vertical force two independent ways: foot strikes at 20 N, the paper's threshold, after a 10 Hz low-pass and with 50 ms below threshold required; and the force's autocorrelation. A trial was kept only when the two agreed within 5%; 19 of 101 were not. The cadence of the trials kept, 80.5, 87.0 and 94.1 strides per minute for participants 1–28, is within 3% of the paper's own (80.8, 85.7, 91.7, as read through a summary of its Table 4). The moments of participants 36–39 are in a unit that is neither Nm/kg nor Nm and were left out.

| Speed | Trials | Cycle | Knee peak angular velocity | Hip peak angular velocity | Knee peak extension moment | Hip peak moment | Knee range |
|---|---|---|---|---|---|---|---|
| 2.5 m/s | 28 | 0.75 s | 10.9 ± 0.9 rad/s, highest 12.6 | 5.3 ± 0.7, highest 7.4 | 2.79 Nm/kg, highest 3.50 | 1.12, highest 1.46 | 84° |
| 3.5 m/s | 32 | 0.70 s | 12.7 ± 1.1, highest 15.8 | 7.3 ± 0.9, highest 10.1 | 3.08, highest 4.06 | 1.52, highest 2.03 | 97° |
| 4.5 m/s | 22 | 0.65 s | 14.1 ± 1.2, highest 16.6 | 9.4 ± 1.0, highest 11.6 | 3.28, highest 4.17 | 1.84, highest 2.38 | 106° |

Peaks taken from cycle-averaged curves are lower than the peaks of single cycles, so these are, if anything, low.

Schache et al. [39], overground at four speeds, 8 participants, 73.0 ± 8.6 kg, Table 1:

| Speed | Knee extension, midstance | Hip extension, initial stance | Hip flexion, initial swing | Ankle plantarflexion, midstance |
|---|---|---|---|---|
| 3.50 m/s | 3.12 Nm/kg | 2.02 | 1.09 | 2.94 |
| 5.02 m/s | 3.52 | 2.95 | 1.69 | 3.55 |
| 6.97 m/s | 3.59 | 3.18 | 2.59 | 3.77 |
| 8.95 m/s | 3.55 | 4.09 | 4.30 | 4.00 |

The two studies agree at the knee — 3.08 and 3.12 Nm/kg at 3.5 m/s, different people, different laboratories — and not at the hip, 1.52 against 2.02. The cycle averaging above, and treadmill against track, are two differences between them; which accounts for the gap was not checked. Above 5 m/s the knee's stance moment levels off while the hip's swing moments keep rising [39].

**What running asks of a GEMs module, at the 96.2 kg reference point.** The knee's stance moment is 268 Nm at 2.5 m/s and 296–300 Nm at 3.5 m/s, against 170 Nm at 1.77 Nm/kg — the figure the legs are sized to, set for walking, stairs and rising from a seat (§6c). Against the candidates of §6d:

- ENCOS EC-A10020-P2-24 (330 Nm, 12.9 rad/s peak) and RMD-X12-P20-320 (320 Nm, 13.1 rad/s no-load) carry the torque of running to about 3.5 m/s. Their speed covers the human knee's mean at 2.5 m/s, 10.9 rad/s, at 84% of the figure each datasheet gives, and does not cover 3.5 m/s. Those figures are peak or no-load, not speed under the load of a stride.
- AKE90-8 has the speed, 22.0 rad/s, and 170 Nm, which is walking's figure, not running's. PhyArc 102, at 244 Nm and 13.0 rad/s no-load at 72 V, falls short of running's torque.
- No candidate found covers both the torque and the speed of the human knee at 3.5 m/s.

The figures are human, and a human runner flexes the knee 84–106° in swing, which is what sets its speed. A robot can run with a straighter leg; Oli, walking at 0.5–1.25 m/s in the simulation below, used 13–42° of knee range. No figure for a running robot's knee speed was obtained.

**How long running can last.** A peak says what a joint does once; for how long it can keep doing it depends on its RMS torque over the stride against its continuous rating, since a motor heats with the square of its current. From the same dataset [41], participants 1–35, one leg, sagittal plane:

| Speed | Knee RMS moment (peak) | Hip RMS (peak) | Ankle RMS (peak) | Mean positive power, both legs | Mean absolute power, both legs |
|---|---|---|---|---|---|
| 2.5 m/s | 0.96 Nm/kg (2.81) | 0.56 (1.11) | 0.77 (2.07) | 3.9 W/kg | 8.2 W/kg |
| 3.5 m/s | 1.04 (3.12) | 0.78 (1.48) | 0.80 (2.28) | 5.6 | 11.8 |
| 4.5 m/s | 1.09 (3.31) | 0.99 (1.75) | 0.79 (2.35) | 7.9 | 16.4 |

At the 96.2 kg reference point and 2.5 m/s:
- **Heat sets the ceiling.** The knee's RMS is 92 Nm, against the continuous rating of ENCOS EC-A10020-P2-24, 100 Nm, and of RMD-X12-P20-320, 85 Nm [35][34] — at or over it, and the ratings are the datasheets' conditions, not a sealed body's (plan M-11). How long either module can hold it is read from a temperature-rise curve; for the P2-24 those are in [35] §7.5–7.6, read below.
- **Energy does not.** The legs' mechanical power is 375 W positive and 790 W in absolute value, of the order of 1 kW drawn. A human stores part of each stride in tendons, which a body without series-elastic elements does not, so the absolute figure is the closer of the two. Against the 3.9 kWh pack, a minute of running is small and an hour about a quarter of it; against the 12 kW the pack delivers at 3C ([spec 02.7](../../versions/v1/spec/02-structure-and-motion.md#27-peak-power-is-limited-by-the-source-not-the-actuators)), the draw is small.
- **The ankle is sized below running.** Its running peak, 2.07 Nm/kg, is 199 Nm, against the 134 Nm it is sized to at push-off in walking; Schache et al. give 2.94 Nm/kg at 3.5 m/s [39].

**Decided 2026-11-22 (Plone):** running is declared to 2.5 m/s, to keep pace with a person or leave a hazard, for 60 s at that speed and then a rest whose length waits for the thermal data; faster running is `OPEN` with its requirement; the disturbance balance recovery must withstand is a sudden change of the body's velocity of 1.0 m/s forward or backward or 0.5 m/s sideways, standing or walking ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#motion-envelope)).

**Balance recovery: human.** Pijnappels et al. [40] tripped 12 young adults walking at 1.61 m/s. The recovery step was slower in time, not faster: swing 0.67 s against 0.44 s in normal walking, stride 1.83 m against 1.66 m (Table 1). The paper gives no joint angular velocity. Joint moments attributed to this paper by a search excerpt are not in it and are not used. No human figure for joint speed in a recovery step was found.

**Balance recovery: a robot.** LimX's published Oli policy [38] was run in MuJoCo, 1 ms step, on the serial-joint model of its description at commit 4c0a3c7 (52.55 kg), with its walking controller's observation, history, 100 Hz policy and 1 kHz PD reproduced from humanoid-rl-deploy-python at 592e6f0, and its torque limits; the heading was held by a yaw command, as an operator holds it. Its training configuration at humanoid-rl-isaaclab b5e8323 commands 1.0 m/s forward at most and pushes the base by setting its velocity, up to ±1.0 m/s forward and ±0.5 m/s sideways. A push of that kind was applied, and the leg peaks compared over the 2 s before and after it:

| Condition | Push | Knee | Hip pitch | Ankle pitch | Knee torque | Recovered |
|---|---|---|---|---|---|---|
| Walking 0.5 m/s, no push | — | 3.8 rad/s | — | — | 60 Nm | — |
| Walking 1.0 m/s, no push | — | 6.7–6.9 | 2.4–2.6 | 3.4–3.6 | 87–90 | — |
| Walking, command 1.39 m/s (reached 1.25) | — | 9.4–9.5 | 3.9 | 4.0 | 106 | — |
| Standing | 1.0 m/s forward | 4.8 | 3.6 | 4.8 | 73 | yes |
| Standing | 1.5 m/s forward | 6.0 | 4.6 | 7.0 | 85 | yes |
| Standing | 1.0 m/s backward | 9.4 | 4.0 | 9.1 | 133, the limit | yes |
| Standing | 1.5 m/s backward | 12.4 | 5.3 | 11.1 | 133, the limit | yes |
| Standing | 0.5 m/s to the left | 4.3 | 1.5 | 2.9 | 93 | yes |
| Standing | 0.5 m/s to the right | 0.3 | 0.2 | 0.4 | 35 | yes |
| Walking 1.0 m/s | 1.0 or 1.5 m/s forward or back, 0.5 m/s to either side | 7.2–8.2 | 2.8–4.3 | 3.3–7.2 | 94–133 | yes, all six |

A backward push from standing asked the knee for more speed than walking at 1.0 m/s did — 9.4 rad/s at the training range's edge, 12.4 rad/s beyond it — and ran its torque into the limit, so what the policy would have used without the limit is not known: 133 Nm on 52.55 kg is 2.5 Nm/kg, which at 96.2 kg is 243 Nm. Pushes while walking raised the knee's peak by 7–22% over walking alone. The hip roll joint also reached its limit.

**What this measurement is not.** It is a simulation without a motor model — no speed limit, no torque–speed curve — with ideal serial ankles in place of Oli's push-rod linkage; the full model with the linkage could not be run correctly here. LimX's own files disagree on the knee's speed limit: 5 rad/s in the URDF, 12 rad/s in the training configuration. The gait it produced is asymmetric — the two knees differ, and a push to one side drew far less response than a push to the other — for a reason not found. Oli is 52.55 kg against GEMs' 96.2 kg at the same height, so angular speeds carry over and torques do not. The figures are a robot's in simulation, not a measurement on hardware. The analysis scripts are not in this repository yet.

**What it says for D-2.**
- Balance recovery may set the knee's speed rather than walking does: in the robot, 9–12 rad/s after a backward push from standing, against 7 rad/s walking at 1.0 m/s. The disturbance GEMs must withstand (row 7) decides which.
- Running roughly doubles the knee's torque over the figure the legs are sized to, 3.1 Nm/kg against 1.77 at 3.5 m/s, and asks 11–13 rad/s of it if it runs as a human does. That changes the mass loop, not only the module.
- No bought module found meets human-like running at 3.5 m/s at both corners. ENCOS and X12 are at the edge of both at 2.5 m/s. Under [`CLAUDE.md`](../../CLAUDE.md) §2, a running speed no module meets is `OPEN` with its requirement, not a module designed here.
- Together, rows 5 and 7 ask the knee module for at least 270 Nm peak, at least 11 rad/s at about 50 Nm (12 with margin) and 92 Nm RMS for 60 s, and the ankle for about 200 Nm.

**Against the datasheets.** ENCOS EC-A10020-P2-24, measured tables at 48 V [35] §7.2–7.6:
- **Speed under load: met.** It turns at 123.6 rpm, 12.9 rad/s, at 52.6 Nm, and holds 122.9 rpm to 112 Nm; it falls to 105 rpm at 123 Nm and 55 rpm at 132.5 Nm. The swing's 11–12 rad/s at about 50 Nm is covered.
- **Peak torque: claimed, not measured.** The stall table ends at 242 Nm, at 99.6 A phase current; the 330 Nm of the parameter table is at 140 A and is not among the measured rows. Running's 268 Nm stance peak lies between the two.
- **Duration: not met.** From 30 °C to 100 °C under a constant load at 57.5 rpm, 6.0 rad/s — near the knee's mean speed in running at 2.5 m/s, 5.2 rad/s, computed from [41] — the module takes 5′19″ at 60 Nm, 1′54″ at 70 Nm, 56″ at 80 Nm and 46″ at 85 Nm (§7.6). The knee's 92 Nm RMS is beyond the last row, so it reaches 100 °C in under 46 s, short of the 60 s row 5 declares. 60 s needs somewhat below 80 Nm RMS, which at 0.96 Nm/kg is a body under about 83 kg. At stall, with no speed, the same module takes 12′00″ at 90 Nm and 4′14″ at 100 Nm (§7.5): its rated 100 Nm is not a torque it holds for minutes. 100 °C is the test's end point, not a winding limit the manual states; the tests start at 30 °C, which a motor that has been walking is above; ambient and mounting are not stated.

RMD-X12-P20-320 [34] gives a stall table only — 150, 200, 250 and 300 Nm raise its temperature 13, 5, 7 and 43 °C in 10, 8, 7 and 3 s, not a monotonic series — and no load–speed or sustained data; its insulation is class F. Whether it holds 92 Nm for 60 s cannot be judged from it.

**The mass loop with running's figures — applied 2026-11-23, at the declared densities, and superseded the same day by the bought modules of §6f (98.2 kg).** With the knee at 2.79 Nm/kg and ankle pitch at 2.07, and the legs and trunk declared at 133 Nm/kg — the lower of the two modules that carry running's knee — with arms, wrists and neck at 80, the body is **82.3 kg**: actuators 22.5 kg, `f_act` 0.27, γ 2.22, pack 3.29 kWh, endurance ceiling 12.1 h. At 82.3 kg the knee asks 229 Nm peak and 79 Nm RMS, and ENCOS's bench takes 80 Nm from 30 to 100 °C at 6.0 rad/s in 56 s and 75 Nm in 78 s, so row 5's 60 s is at the edge rather than short; a sealed body is not the bench (plan M-11). What follows is the computation of 2026-11-22, kept as it was: with every joint at the then-declared 80 Nm/kg, `scripts/gems_budget.py` still converges, Sf 0.615 to 0.657, but the body goes from 96.2 to 108.0 kg: actuators 31.0 to 38.2 kg, `f_act` 0.32 to 0.35, the top of [spec 02.2](../../versions/v1/spec/02-structure-and-motion.md#22-the-four-coefficients)'s band, γ 2.60 to 2.92, pack 3.85 to 4.32 kWh, endurance ceiling 10.7 to 9.7 h. At 108 kg the knee asks 301 Nm peak and 104 Nm RMS, so the loop feeds back into the module it was meant to size. The loop weighs actuators at the declared 80 Nm/kg ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#26-actuation-and-manipulation)), while the candidates are 133–152 Nm/kg; the mass it adds is the declared basis's, not the candidates'. That is why the declaration was revised before the figures were applied.

## 6f. Modules declared at the joint — D-2, 2026-11-23

**Decided 2026-11-23 (Plone).** The actuator mass is declared at the joint, as the bought module that serves it, not as one torque density for a class of joints — the third of the ways §6d named for closing the gap between the declaration and the bought modules. With it, the rule below for which module the loop carries.

**The rank-1 rule.** A module is ranked first for a joint only if its maker's sheet gives all four: the peak torque and how long it is held — a stated limit, or a stall or constant-load temperature-rise table; a continuous torque; the speed at 48 V; the mass and the size. A module whose sheet lacks one of them, or whose figures come only from the dataset [32], can be an alternate, not the module the loop carries.

**Then it must meet its joint at the reference point**, as `actuator_sizing.py` checks: its peak at least the joint's torque; the reducer class of [mechanical §2](../mechanical/README.md#2-reducers-by-joint-class); at least 105 rpm at the knee, 71 at hip pitch and 35 at ankle pitch (§6e); and, at the three joints with a running figure — knee 0.96, hip pitch 0.56, ankle pitch 0.77 Nm/kg RMS (§6e) — that RMS for row 5's 60 s, against the torque the sheet's constant-load test holds for 60 s where it has one, interpolated between its rows, and against the continuous torque where it has none. The lightest module that passes is taken; between two of one mass, the higher peak.

**The sheets read**, each in full, from the dataset's `datasheets/` at commit b568703 [32]:

| Maker | Sheet | What it gives | Rule |
|---|---|---|---|
| ENCOS | `20_因克斯_ENCOS电机数据手册_V3.13.pdf` [35] | peak and rated torque, peak speed at 48 V, mass, size; for every module a stall and a constant-load temperature-rise table, 30 to 100 °C | passes |
| SEmotor | `24_小象SEmotor.pdf` | peak torque, held 1 s or less (its note 3); continuous stall torque; rated and maximum speed at 48 V; mass without leads, size; separate tables with its own drive (CI) and an Elmo drive | passes |
| MyActuator | `12_脉塔_XV4行星模组_260416.pdf` [34] | peak and rated torque, a stall temperature table, speed, mass (the X12, §6d) | passes |
| CubeMars | `25_酷德Cubemars.pdf` | peak and rated torque, no-load and rated speed, mass, size | no hold time |
| DAMIAO | `4_达妙_关节电机_20250630.pdf` | rated and peak torque, rated and no-load speed (J6248P: one figure, on a 24 V supply that takes 24–48 V), curves of efficiency and speed | no hold time |
| Motorevo | `13_泉智博_Motorevo机器人关节.pdf`, scanned | continuous and maximum output torque, mass, size, KV; "deeper parameters on request" | no output speed, no hold time |
| HCFA | `7_禾川_HuGRS模组.png` | rated and peak torque, rated and peak speed at 48 V, mass, size | no hold time |
| LeadShine | `9_雷赛_人形关节模组_202507.pdf`, scanned | rated torque, start-stop peak, rated speed at half the rated torque, 48 V | no hold time |
| Xynova | `17_曦诺未来_行星关节模组.png`, `…谐波关节模组.png` | peak and rated torque, 45 r/min no-load at 48 V, mass, size | no hold time |
| WEDALI | `16_伟达立_谐波关节模组.pdf` | rated, maximum average-load and peak torque, rated and peak speed, mass, size | no hold time |
| TC Drive | `15_同川精密_机器人关节模组_20250921 .pdf` | rated torque at 2000 rpm input, average-load and start-stop limits, peak, output speed | no hold time |
| Astrall | `18_璇玑动力_Astrall轴向磁通模组.png` | rated, maximum ±10%, no-load and rated speed, mass ±0.1 kg | no size, no hold time |
| ZDL (智动力) | `21_智动力_关节模组.docx` | rated torque, maximum acceleration torque, rated and no-load speed, size, mass; EtherCAT | no hold time |
| PHYBOT | `5_动易_PhyArc模组.png` [36] | its figures at 72 V | no speed at 48 V |

**What the sheets changed.** SEmotor's peak is a 1 s figure, and its continuous torque is 15–25% of it in the modules read here: the -1GA's 156 Nm over 24, the -1DA's 58.5 over 9. ENCOS's rated torque is not what a module holds under load: the EC-A6416-P2-25, rated 40 Nm, holds 30 Nm for 1′11″ and 35 for 34″ at 50 rpm; the EC-A10020-P2-24, rated 100, holds about 79 Nm for 60 s at 57.5 rpm. And one module read for this changes the knee: ENCOS EC-A13715-P1-12.67 — 320 Nm peak, 110 Nm rated, 135 rpm peak, 2695 g, Φ170 × 73 mm, 12.67:1 — holds 90 Nm for 7′21″, 100 for 5′01″ and 150 for 60 s at 59.5 rpm (manual §9.6), so it meets row 5's 60 s at the knee where the P2-24 does not.

**The set, at the 98.2 kg reference point** — superseded the same day by [§6g](#6g-walking-rms-and-the-frontal-plane--d-2-2026-11-23) at hip pitch, hip roll, ankle pitch and trunk yaw, and kept here as the step it was:

| Joint | Needs | Module | Peak / continuous | 60 s under load | Speed at 48 V | Mass |
|---|---|---|---|---|---|---|
| hip pitch ×2 | 174 Nm, 55 Nm RMS | SEmotor SETZ90CI-1FG | 240 / 60 Nm | — | 86.5 rpm | 1.60 kg |
| hip roll ×2 | 121 Nm | SEmotor SETZ70CI-1GA | 156 / 24 Nm | — | 116.5 rpm | 0.90 kg |
| hip yaw ×2 | 61 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 28 Nm | 117 rpm | 0.485 kg |
| knee ×2 | 274 Nm, 94 Nm RMS | ENCOS EC-A13715-P1-12.67 | 320 / 110 Nm | 150 Nm | 135 rpm | 2.695 kg |
| ankle pitch ×2 | 203 Nm, 76 Nm RMS | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 79 Nm | 123 rpm | 2.211 kg |
| ankle roll ×2 | 53 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 28 Nm | 117 rpm | 0.485 kg |
| trunk pitch | 171 Nm | SEmotor SETZ70CI-1HA | 227.5 / 35 Nm | — | 80 rpm | 1.05 kg |
| trunk roll | 93 Nm | SEmotor SEAF70A16NG02 | 104 / 16 Nm | — | 175 rpm | 0.80 kg |
| trunk yaw | 73 Nm | ENCOS EC-A4315-P2-36 | 75 / 25 Nm | 28 Nm | 117 rpm | 0.485 kg |
| shoulder pitch, roll, yaw ×2 | 108, 84, 60 Nm | ENCOS EC-A10020-P1-12 | 150 / 50 Nm | 55 Nm | 140 rpm | 1.373 kg |
| elbow ×2 | 51 Nm | SEmotor SETZ70CI-1DA | 58.5 / 9 Nm | — | 311 rpm | 0.70 kg |
| wrist ×6, neck ×2 | 20, 15 Nm | ENCOS EC-A3814-H14-107 | 60 / 20 Nm | — | 52 rpm | 0.434 kg |

The loop converged on **98.2 kg** from any start between 82 and 120 kg: modules 32.2 kg — 19.1 for legs and trunk, 13.1 for arms, wrists and neck — `f_act` 0.33, γ 2.40, pack 3.93 kWh, endurance ceiling 11.4 h. Peak over module mass comes out at 110 Nm/kg for legs and trunk and 58 for the rest, against the 133 and 80 declared earlier the same day. The set held to 101.4 kg of body, where trunk yaw's 75 Nm runs out, and ankle pitch's 60 s at 102.7 kg. Against the rows of §6d: with the continuous torque in place of the 60 s figure, the knee keeps the P2-24 and the body is 96.3 kg, but running's 60 s is short at the knee on its own bench; with the dataset's figures and no rule it was 83.7–90.0 kg.

**At the 4-hour point** the same rules take the P2-24 at hip pitch, the EC-A13715 at ankle pitch and, at the knee, the EC-A13720-P1-11.4 — 400 Nm peak, 120 Nm rated, 139 rpm peak, 3160 g, Φ170 × 84.5 mm, about 170 Nm for 60 s at 63 rpm (manual §10.6): the body is 122.7 kg, `f_act` 0.30, pack 9.8 kWh — corrected 2026-11-23: 4.91 kWh was written here, the 2-hour pack of that body, not the 4-hour one. `scripts/gems_budget.py` carries the 2-hour set's densities to every point and gives 125 kg there; spec 02.6 and 02.7 say which figure is which.

**What is not checked.**
- Static holds. The elbow's SEmotor holds 9 Nm continuously against the 51 Nm of the static payload of spec 02.6; trunk pitch's 35 Nm against a 171 Nm sized from human isometric strength; the shoulder's EC-A10020-P1-12 has a stall table that ends at 61.5 Nm for 5′18″, against 108 Nm. How long a static load is held is not declared (the motion envelope's held postures), and those picks stand on it. Declared, and both picks changed, on 2026-11-24 ([§6k](#6k-static-holds--d-2-2026-11-24)).
- RMS in walking, and at every joint other than knee, hip pitch and ankle pitch: no figure. Closed the same day by §6g.
- The sheets' conditions are a bench's: the ENCOS tests start at 30 °C and state no ambient or mounting; a sealed body is not the bench (plan M-11). SEmotor's figures are with its own drive.
- The bus: ENCOS is CAN and CAN FD, ZDL EtherCAT; the SEmotor pages read name none. The CAN-to-EtherCAT bridge of plan E-5 stands.
- Fit: the knee's module is Φ170 mm against the P2-24's 124. The skeleton's keep-outs at hip pitch, knee and trunk pitch carry the new modules ([skeleton](../mechanical/skeleton/)); where they sit along the axis is layout (plan M-2).
- Whether the dataset's copies are the makers' current sheets, price and availability outside China: not read. None is procured.

## 6g. Walking RMS and the frontal plane — D-2, 2026-11-23

**Decided 2026-11-23 (Plone).** Two checks join the module check of §6f: walking's RMS torque at every leg and trunk joint, against the module's continuous torque, since walking is held, not a 60 s burst; and the hip in the frontal plane in running, which sizes hip roll.

**Since 2026-11-24** the legs must hold people's walking as well ([§6j](#6j-walking-like-a-person--d-2-and-f-5-2026-11-24)); Oli's figures stay required, as the stress case, and serve the trunk alone.

**Why.** The joint heat of plan M-11, run on the set of §6f at 98.2 kg, compared each module's RMS in walking at 1.0 m/s with what its sheet holds continuously. Hip pitch's SEmotor SETZ90CI-1FG walked at 79–81 Nm RMS against its 60 Nm, 1.32–1.35 times; hip roll's SETZ70CI-1GA at 69–78 Nm against 24, 2.9–3.3 times. The walking figures are Oli's [38], a simulated robot with an asymmetric gait, so they were checked against people where people were measured: the running data of Fukuchi et al. [41] carry the hip's moment about all three axes, and the paper's convention puts flexion about Z, abduction and adduction about X, rotation about Y, as net internal moments per kilogram (read in full through Europe PMC, PMC5426356). At 2.5 m/s the hip's abduction moment is 0.65 Nm/kg RMS and 1.73 Nm/kg at its peak, 31 participants — 64 and 170 Nm at 98.2 kg, against the -1GA's 24 Nm continuous and 156 Nm peak. Hip roll had been sized at 1.23 Nm/kg.

**The figures**, Nm per kilogram of body, held in `actuator_sizing.py`:

| Joint | Walking 1.0 m/s, RMS (Oli, the larger side) | Running 2.5 m/s, RMS / peak (Fukuchi, axis) |
|---|---|---|
| Hip pitch | 0.824 | 0.56 / 1.11 (Z) |
| Hip roll | 0.796 | **0.65 / 1.73 (X)** |
| Hip yaw | 0.183 | 0.11 / 0.35 (Y) |
| Knee | 0.736 | 0.96 / 2.79 (Z, §6e) |
| Ankle pitch | 0.683 | 0.77 / 2.07 (Z) |
| Ankle roll | 0.183 | 0.08 / 0.22 (X) |
| Trunk pitch, roll, yaw | 0.127, 0.147, 0.224 | — |

Oli's torques are over the last 8 s of its walk at a commanded 1.0 m/s, divided by its 52.55 kg; the larger of left and right is taken, since the gait is not symmetric (the left knee 0.736, the right 0.564). The arms are left out: Oli's arm swing scales with Oli's arm, not with this body's. Running's figures are each participant's cycle-averaged curve, the method of `RUN_RMS` in §6e, which gives 2.07 at the ankle as declared. Hip roll is now sized to running's 1.73 Nm/kg peak; hip yaw's 0.35 and ankle roll's 0.22 lie below their declared 0.62 and 0.54.

**The set, at the 105.6 kg reference point** — the reference point until 2026-11-24, when [§6k](#6k-static-holds--d-2-2026-11-24) changed trunk pitch, shoulder yaw and the elbow and took it to 107.0 kg; kept here as the step it was. Four joints change from §6f:

| Joint | Needs | Module | Peak / continuous | 60 s under load | Mass |
|---|---|---|---|---|---|
| hip pitch ×2 | 187 Nm; RMS 59 running, 87 walking | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 79 Nm | 2.211 kg |
| hip roll ×2 | 183 Nm; RMS 69 running, 84 walking | ENCOS EC-A10020-P2-24 | 330 / 100 Nm | 79 Nm | 2.211 kg |
| ankle pitch ×2 | 219 Nm; RMS 81 running, 72 walking | MyActuator RMD-X12-P20-320 | 320 / 85 Nm | — | 2.40 kg |
| trunk yaw | 78 Nm; RMS 24 walking | ENCOS EC-A6416-P2-25 | 120 / 40 Nm | 31.5 Nm | 0.805 kg |

The other joints keep their modules of §6f, with their needs at 105.6 kg in spec 02.6. The RMD-X12-P20-320's size is read from its sheet's drawing, Φ124 ± 0.1 × 85 ± 0.5 mm [34]; the same sheet gives a line resistance of 0.12 Ω and a torque constant of 3.3 N·m/A, which the joint heat of plan M-11 can use. It is taken at the ankle because the P2-24's 79 Nm for 60 s falls short of running's 81 Nm RMS at this mass. The X12's sheet gives no time under load, so the check there is against its 85 Nm continuous torque, a weaker check than the P2-24 had: the rule rewards the sheet that says less.

The loop converges on **105.6 kg** from any start between 82 and 120 kg: modules 36.7 kg — 23.6 for legs and trunk, 13.1 for arms, wrists and neck — `f_act` 0.348, at the top of the 0.25–0.35 band of spec 02.2, γ 2.58, pack 4.22 kWh, endurance ceiling 10.7 h. Peak over module mass comes out at 100 Nm/kg for legs and trunk and 58 for the rest. The set holds to 108.8 kg of body, where trunk roll's 16 Nm continuous meets its walking RMS; its 104 Nm peak runs out at 109.5 kg, and ankle pitch's running RMS reaches the X12's 85 Nm at 110.4 kg.

**At the 4-hour point** the same rules give 132.7 kg, `f_act` 0.31, pack 10.6 kWh, with the EC-A13715-P1-12.67 at hip pitch, hip roll and ankle pitch, the EC-A13720-P1-11.4 at the knee, the EC-A6416-P2-25 at hip yaw, SEmotor SETZ90CI-1FG at trunk pitch and SETZ70CI-1GA at trunk roll. `scripts/gems_budget.py` carries the 2-hour set's densities to every point and gives 137 kg there.

**What it does not settle.**
- Walking's figures come from one simulated robot, not from people walking; no human walking data with the hip's three axes was read.
- ENCOS's own stall temperature-rise tables put what a module holds continuously below its rated torque: the EC-A4315-P2-36 holds 20 Nm, not its rated 25; the EC-A13715-P1-12.67 heats from 30 to 100 °C in 27′50″ at 80 Nm against its rated 110; the EC-A10020-P2-24 in 22′15″ at 80 against 100 [35]. The check uses the rated figure; at a stall these tables are the stricter.
- Heat: computed again on this set in §6h. The hip roll figure of the table above is scaled from Oli by mass alone; Oli's hips are 26 cm apart and GEMs' 18, so it is likely high (§6h).
- The rest of §6f's list stands: static holds (closed on 2026-11-24 in part, §6k), the bench's conditions, the bus, fit, the sheets' currency, price and availability.

## 6h. Walking heat by speed and the hip roll lever — M-11, 2026-11-24

*Computed on Oli's gait at 105.6 kg, the reference point of its day; §6k gives the totals at 107.0. On people's gait, the basis since 2026-11-24, see [§6j](#6j-walking-like-a-person--d-2-and-f-5-2026-11-24); this section stands as the stress case: the heat if the controller walks the way the simulated robot does.*

**Decided 2026-11-24 (Plone), on these figures:** walking is sustained at 0.5 m/s and held at its 1.0 m/s top for up to 10 min at a time (spec 02.6 row 1), both provisional until the cooling of plan M-11; the hip joints stay 0.18 m apart (kinematics §2); and the balance controller keeps hip roll's holding torque down by where it puts the centre of mass (plan F-5, `⟦CTRL⟧`).

**The joint heat.** For each ENCOS module, heat = L0(|τ|) + k·|τ·ω|, from its own tables in the manual [35]: L0, the bus input at zero speed, from the stall table, all of it heat; k from the slow-ramp table, the loss above L0 per watt of output, median over the rows at half the table's top speed or more (0.17 for the EC-A10020-P1-12, 0.23 for the EC-A6416-P2-25, 0.25 for the P2-24, 0.35 for the EC-A13715-P1-12.67). For the RMD-X12-P20-320 the sheet gives a line resistance of 0.12 Ω, Y-connected, and a torque constant of 3.3 N·m/A [34]: copper loss 1.5·R·(τ/K_t)², a floor, with the rest of the loss at its rated point (85 Nm, 100 rpm, 1000 W, 75%) as k·|τ·ω|, an estimate. SEmotor gives no resistance, efficiency or measured table, so trunk pitch, trunk roll and the elbows are not computed. The torques are Oli's [38], walking straight with the heading held, over the last 8 s, scaled from its 52.55 kg to 105.6 kg; its speeds as simulated.

**What a module holds without overheating, on its maker's bench.** No ENCOS module used here has a row marked sustainable except the EC-A4315-P2-36 (20 Nm at stall) and the EC-A3814-H14-107. A first-order model, ΔT = P·R·(1 − e^(−t/τ)) to 70 K, fitted to the two lowest rows of a table, estimates it: the EC-A4315-P2-36 at 41–43 W, between the 37.3 W its table holds and the 45.9 W it does not, which checks the method; the P2-24 at 65 W from its stall rows and 85 W from its constant-load rows; the EC-A13715-P1-12.67 at about 75 W from its stall rows (its load rows lie too far above to fit); the EC-A10020-P1-12 at about 94 W. These are estimates on a bench whose ambient and mounting the manual does not state, starting at 30 °C, without the shell. At one heat the stall rows reach 100 °C sooner than the load rows, by about 2× for the P2-24 and 10× for the EC-A6416-P2-25, so the figures carry that spread.

**By speed**, watts per joint, left and right:

| Speed | Hip pitch | Hip roll | Hip yaw | Knee | Ankle pitch (X12) | Ankle roll | All joints computed |
|---|---|---|---|---|---|---|---|
| 0.25 m/s | 25, 26 | 63, 43 | 29, 21 | 53, 33 | 16, 3 | **44**, 36 | ~0.44 kW |
| 0.5 m/s | 61, 56 | **65**, 50 | 29, 19 | **76**, 47 | 29, 14 | 31, 32 | ~0.59 kW |
| 0.75 m/s | **96, 87** | **79, 65** | 30, 24 | **112**, 59 | 53, 53 | 27, 34 | ~0.83 kW |
| 1.0 m/s | **115, 108** | **97, 76** | 40, 26 | **132, 85** | 85, 95 | 36, 34 | ~1.07 kW |

In bold, a joint at or above the low end of its module's estimated sustained heat: 65 W for the P2-24, 75 for the EC-A13715-P1-12.67, 41 for the EC-A4315-P2-36; the X12 has no such figure. 0.5 m/s is the fastest speed with every computed joint at or under it, and the left hip roll and knee are at it, with no margin; at 0.25 m/s the left ankle roll is over, since each foot stands alone longer. At 1.0 m/s, by the P2-24's constant-load rows, hip pitch reaches 100 °C in about 16 min on the left and 19 on the right, from 30 °C; the left knee in about 19 min by the EC-A13715's stall rows. The six hip modules give about 460 W at 1.0 m/s and 280 W at 0.5. Oli's gait is not symmetric, which is why left and right differ. A straight walk and the earlier one that drifted 13.6 m sideways at 1.0 m/s give the same hip roll, 85 and 84 Nm.

**Why hip roll does not fall with speed.** In single support, the rest of the body — all of it but the stance leg — hangs on the stance hip's roll axis. Logged in the simulation, its centre of mass sits 14.4 cm from that axis on average, 13.4–15.6 cm, at 0.5 and at 1.0 m/s alike: a static moment of about 61 Nm at Oli's scale, against an RMS of 41–52 Nm in the joint over single support, since the body also falls toward the stance leg. Two things set the lever: Oli's hip joints are 26 cm apart, and its whole-body centre of mass moves only about 0.8 cm toward the stance foot. GEMs' hips are 18 cm apart; with Oli's gait its lever would be about 10 cm, and its static moment some 28% smaller than Oli's scaled by mass, as §6g scales it — an estimate, not a simulation. So the walking figure §6g uses at hip roll is likely high, and it stays as the conservative figure: hip roll would still need the P2-24. Each centimetre the centre of mass moves toward the stance hip takes about 8.6 Nm off the static moment at 105.6 kg (87 kg above the stance leg, at Oli's mass fraction); what that costs in lateral motion, and what it does to the rest of the gait, needs a controller trained for this body.

**What it does not settle.**
- One simulated robot, one trained policy; no human walking data with the hip's three axes was read. Oli's policy takes only a speed command, so a gait with a different stance or weight shift could not be run.
- The benches' conditions, and the shell: the padding over the hip, knee and shoulder modules, and the protectors there, keep heat in (spec 04.1).
- The X12 has no usable temperature-rise data, so the ankle pitch's time to 100 °C is not known; SEmotor's trunk pitch, trunk roll and elbows have no heat at all, and the elbows walk at 1.00–1.02 times their 9 Nm continuous from the arm's swing, a load §6g's check leaves out.
- The cooling itself (plan M-11), which both walking figures now rest on.

## 6i. Thermal network of the ventilated body — M-11, 2026-11-24

*Run on Oli's gait at 105.6 kg — the stress case since 2026-11-24; at 107.0 kg, with trunk pitch and the arms counted, [§6k](#6k-static-holds--d-2-2026-11-24). On people's gait see [§6j](#6j-walking-like-a-person--d-2-and-f-5-2026-11-24).*

**What it answers.** The airflow of [spec 04.8](../../versions/v1/spec/04-shell.md#48-ventilation-and-surface-temperature), at 35 °C ambient and at 40, with the joint heat of §6h: how much air each branch needs, and how well the body must cool each module. The makers publish no resistance from winding to housing, so the network cannot predict a winding temperature. It states a requirement instead: R_req = (100 °C − T_air) / P, the resistance from the winding to the air at that module that keeps it at the bench's 100 °C end point, and sets it against the maker's bench, R_bench = 70 K / P_sus with P_sus the sustained heat of §6h, the bench taken at 30 °C.

**The paths.** The main path takes the hips, then trunk yaw, then the shoulders; each lower leg has its own loop (knee, ankle); the edge computer, 130 W, a cool branch. Air rises 15 K in a branch (10 K in the compute branch), and a module sees its zone's inlet plus half the zone's rise. The design case is the lower of two: walking at 0.5 m/s held, and 10 min at 1.0 m/s from the 0.5 m/s steady state, with the bench time constant of §6h's fits (an estimate).

| Branch | 0.5 m/s | 1.0 m/s |
|---|---|---|
| Main path: hips, trunk, shoulders | 336 W, 39 CFM | 586 W, 69 CFM |
| Left leg / right leg | 135 / 93 W, 16 / 11 CFM | 252 / 214 W, 30 / 25 CFM |
| Edge computer | 130 W, 23 CFM | 130 W, 23 CFM |
| **All** | **~89 CFM** | **~147 CFM** |

**Per module, at 35 °C**, the design resistance and how much better than its own bench the body must do:

| Module | Design R, K/W | Better than the bench by | h at the housing, at least |
|---|---|---|---|
| Hip pitch, left / right (P2-24) | 0.67 / 0.71 | **1.6× / 1.5×** | 26 / 24 W/m²K |
| Hip roll, left / right (P2-24) | 0.73 / 0.93 | **1.5× / 1.2×** | 24 / 19 W/m²K |
| Knee, left / right (EC-A13715) | 0.59 / 0.94 | **1.6×** / 1.0× | 20 / 13 W/m²K |
| Hip yaw, ankle roll (EC-A4315) | 1.5–2.3 | 0.7–1.1× | 25–39 W/m²K |
| Trunk yaw (EC-A6416) | 1.65 | 0.9× | 20 W/m²K |
| Shoulders (EC-A10020-P1-12) | 2.1–4.1 | 0.2–0.4× | 5–10 W/m²K |
| Ankle pitch (X12) | 0.60–0.68 | no bench figure | 26–29 W/m²K |

At 40 °C the largest factors — hip pitch, left hip roll, left knee — rise to 1.6–1.8×; right hip roll to 1.3×. The 10 min at 1.0 m/s sets the hips and knees, not the held 0.5 m/s. The coefficient in the last column is what the housing alone would need if all of R_req lay outside it — a floor, since the winding-to-housing resistance adds to it; it sits at the low end of forced convection in gases, 25–250 W/m²K (mechanical ref 44). **Whether air can meet the hips depends on that unpublished internal resistance**: if it is near 0.6 K/W, no flow of air reaches R_req at hip pitch, and the heat needs a conducted path into the structure as well. It is the first thing to ask of ENCOS, or to measure when a module is in hand.

**What it does not settle.** The bench's sustained heats and time constants are first-order estimates from two rows each; the bench's mounting and ambient are not stated; the pack's own heat is not known; the module fans at the shrouds are not chosen; the fans' operating points need P–Q curves that the candidate's specification does not give; the pressure drop of louvres and ducts is not known.

## 6j. Walking like a person — D-2 and F-5, 2026-11-24

**Decided 2026-11-24 (Plone).** People walking become the basis: the balance controller is asked for a gait whose RMS at each leg joint keeps within the 90th percentile of people at 1.0 m/s (plan F-5), and the leg modules must hold it. The simulated robot's gait stays as the stress case, and the modules must hold that too, since no controller yet walks this body like a person. For the trunk, where the human data stop at the pelvis, Oli's figures serve alone.

**The data.** Fukuchi, Fukuchi and Duarte's public dataset of walking [42], version 6: 51 people, 382 treadmill trials at eight speeds, 40–145% of each one's self-selected speed, the belt speed of each trial recorded in `WBDSinfo.csv`. Per trial, the cycle-averaged joint moments in Nm/kg, Cardan Z–X–Y — Z flexion and extension, X abduction and adduction, Y rotation, the hip's resolved in the pelvis — as the authors' Visual3D pipeline and script define them. Holding the rails was allowed and is recorded: 28 trials with the hands on them are left out, as are 45 where it is not recorded and 10 with values missing; 299 remain, 42 of them by 38 people at 0.9–1.1 m/s. With the unrecorded trials in, no 90th percentile at that speed moves by more than 4%. The larger side of each trial is taken, as for Oli.

| Joint | People, 0.4–0.6 m/s: mean (90th percentile) | People, 0.9–1.1 m/s: mean (90th percentile) | Oli, 1.0 m/s | Oli over the mean at 1.0 m/s |
|---|---|---|---|---|
| Hip pitch | 0.24 (0.32) | 0.33 (**0.400**) | 0.824 | 2.5× |
| Hip roll | 0.47 (0.53) | 0.48 (**0.536**) | 0.796 | 1.7× |
| Hip yaw | 0.10 (0.13) | 0.10 (**0.118**) | 0.183 | 1.9× |
| Knee | 0.25 (0.35) | 0.24 (**0.334**) | 0.736 | 3.0× |
| Ankle pitch | 0.63 (0.74) | 0.67 (**0.760**) | 0.683 | 1.0× |
| Ankle roll | 0.06 (0.10) | 0.09 (**0.124**) | 0.183 | 2.2× |

RMS, Nm/kg; the figures in bold are `WALK_RMS` in `actuator_sizing.py`, Oli's are `WALK_RMS_OLI`, and a leg module must hold the larger. The knee's 90th percentile is a little higher at 0.5 m/s than at 1.0, and neither is near its module's 110 Nm. People's hip roll is 0.47–0.48 at every speed from 0.5 to 1.2 m/s, the static moment of the body over the stance leg that §6h found in Oli. The ankle does not fall with speed either: at 0.5 m/s it is nearly what it is at 1.0.

**The set and the loop.** With both gaits required, the larger RMS at each joint, the set is that of §6g and the body **105.6 kg** (107.0 since §6k, the same day): the robot's figure is the larger at every leg joint but the ankle pitch, where people's, 80 Nm at 105.6 kg, stands against the X12's 85. The set holds to 108.8 kg, where trunk roll's 16 Nm continuous meets its walking RMS.

**What was tried.** On people's figures alone the rule of §6f takes the lighter SEmotor SETZ90CI-1FG at hip pitch and the body is 103.6 kg, 2.0 kg less (commit 4d98ce1, the same day). It was not kept: it does not hold the stress case, 85 Nm RMS against 60 continuous, which no airflow mends; a stand-up or step carries 32 kg against 75; running's RMS, 58 Nm, leaves it 3%; and its maker publishes no loss, so its heat could not be computed.

**Heat on people's gait**, per joint, the 90th percentile over the trials, at 105.6 kg: the ENCOS loss model of §6h, with the joint power of the dataset for the speed term — the hip's whole power cannot be divided among its axes and is charged to hip pitch, so hip roll and hip yaw carry their stall part only, a floor — and the X12's copper loss with its rated-point rest:

| Joint | 0.5 m/s | 1.0 m/s | Design R at 35 °C, against the bench |
|---|---|---|---|
| Hip pitch (P2-24) | 25 W | 37 W | 1.94 K/W, 0.55× |
| Hip roll (P2-24) | 43 W | 44 W | 1.39 K/W, 0.77× |
| Hip yaw (EC-A4315) | 18 W | 15 W | 3.36 K/W, 0.51× |
| Knee (EC-A13715) | 35 W | 39 W | 1.57 K/W, 0.59× |
| **Ankle pitch (X12)** | **105 W** | **114 W** | 0.51 K/W, no bench figure |
| Ankle roll (EC-A4315) | 13 W | 17 W | 3.42 K/W, 0.50× |

Below 1×, a module may be cooled less well than on its maker's bench; at 40 °C the factors are 0.55–0.85×. So the hips, knee and ankle roll ask for nothing better than their benches, where on Oli's gait hip pitch, left hip roll and left knee asked for 1.5–1.8× (§6i). **The ankle pitch is the joint to watch.** It walks at 78–80 Nm RMS, 94% of the X12's 85 Nm rated torque, at 0.5 m/s as at 1.0, and its copper loss alone is 101–106 W against 119 W at the rated torque. The sheet has no time under load, so whether 85 Nm is held is not known, and the one maker that publishes it, ENCOS, holds less than it rates (§6g). It is warmer here than on Oli's gait at 0.5 m/s, 29 W: a human gait relieves the knee and hip, not the ankle.

The network of §6i on these heats, with Oli's trunk and shoulders: about **85 CFM at 0.5 m/s and 100 at 1.0**, against 89 and 147 on Oli's gait, for which the fans are sized.

**What it does not settle.**
- The gait: a controller that walks this way on this body is plan F-5's to make. People's moments hold for a mass carried as theirs is; GEMs' modules sit heavier at the knee and ankle, which loads the swing. The dataset is barefoot, on a treadmill, and each curve is an average over cycles, slightly lower in RMS than a single one.
- The ankle pitch: the X12's time under load, its loss and its thermal resistance.
- Trunk pitch, trunk roll and the elbows: SEmotor publishes no loss. Trunk roll alone since §6k.
- The trunk and arms, still on Oli's figures or none.

## 6k. Static holds — D-2, 2026-11-24

**Decided 2026-11-24 (Plone).** A load is held as briefly as possible, at three levels ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#static-holds)): at most 2 s passing through full reach, at most 10 s picking up or setting down, and no declared limit where the load is close and the torque low. The 2 s and 10 s are design choices; no source gives them. This closes what §6f left open for the arms and trunk pitch; the knee, in a squat or a kneel, is in [§6l](#6l-squatting-and-kneeling--d-2-2026-11-24).

**Why shortening the hold was not enough.** SEmotor's sheet gives a peak held 1 s or less and a continuous torque, and nothing between. The elbow's SETZ70CI-1DA holds 9 Nm, of which the level forearm takes 6, so about 1 kg is left; two hands hugging 20 kg ask each elbow 25. Trunk pitch's SETZ70CI-1HA holds 35 Nm, and 20 kg hugged upright asks 59. Lifts and carries last longer than 1 s, so no maker's figure covers them.

**The loads.** Arm torques are those of §6b. Trunk pitch is a gravity moment, the trunk straight and leaning as a whole with the arms hanging, at the lowest of the three pitch axes: g · sin θ · (0.536 · M · 0.2857 m + load · 0.335 m), the shares and lengths of the URDF, whose mass fractions are a human's (Winter), with the shoulders at 1.35 m since 2026-11-24 ([kinematics §2](../kinematics.md#2-reach-and-segment-lengths)). At 107.0 kg and 30° with 15 kg it is 105 Nm; with the shoulders 95 mm higher, as first computed, 117. If the coupling shared the angle equally over the three axes, the actuator would see their mean, about a third less; the coupling is `⟦IMPL⟧`, so the larger figure stands. The check is `static_holds` in `actuator_sizing.py`, and the modules' times are ENCOS's stall tables, 30 to 100 °C on the bench [35], interpolated log-log:

| Joint | Level | Torque | Module | Held on its maker's bench |
|---|---|---|---|---|
| Elbow | 10 s: 15 kg, forearm level | 51 Nm | EC-A8116-P1-18 | 83 s |
| Shoulder pitch | 10 s: 15 kg, upper arm down, forearm level | 51 Nm | EC-A10020-P1-12 | 979 s |
| Shoulder yaw | 10 s: its declared torque | 60 Nm | EC-A8116-P1-18 | 15 s |
| Trunk pitch | 10 s: 15 kg in the hands, leaning 30° | 105 Nm | EC-A10020-P2-24 | 192 s |
| Elbow | held: 20 kg hugged, two hands | 25.4 Nm | EC-A8116-P1-18 | 483 s or more; 25 Nm is marked sustainable |
| Shoulder pitch | held: 20 kg hugged, two hands | 48 Nm | EC-A10020-P1-12 | 1133 s or more |
| Trunk pitch | held: 20 kg hugged, upright | 59 Nm | EC-A10020-P2-24 | 1335 s or more |
| Shoulder pitch, roll | 2 s: full reach | 108, 84 Nm | EC-A10020-P1-12 | **not in the table**, which ends at 61.5 Nm, 5′18″ |

**The modules.** The rule of §6f, the lightest that passes, with the 10 s hold added: the EC-A8116-P1-18 at the elbow and shoulder yaw — 130 Nm peak, 40 Nm rated, 140 rpm peak, 961 g, Φ105 × 57 mm, 18:1 (manual §7.2) — and the EC-A10020-P2-24 at trunk pitch. The lighter EC-A8112-P1-18 (868 g, 90 Nm peak) has a stall table that ends at 32 Nm. At the elbow the module is heavier than the SEmotor it replaces by 0.26 kg, and at shoulder yaw lighter than the EC-A10020-P1-12 by 0.41.

**The 18:1 exception (Plone).** The arm's reducers are 6:1–15:1 so that a person can push the arm back ([mechanical §2](../mechanical/README.md#2-reducers-by-joint-class)). What a person feels of the motor is its rotor inertia times the ratio squared: 189 kg·mm² at 18:1 is 0.061 kg·m², below the 0.070 of the shoulder's EC-A10020-P1-12 (485 kg·mm² at 12:1), both from the manual. The reducer's friction, the other part, is not published for either. The exception is for these two joints.

**The loop.** It converged on **107.0 kg**, at the 20 W/kg and 450 Wh/kg held until [§6m](#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24) the same day, when the body became 102.3 kg on the same modules: modules 37.6 kg — 24.8 for legs and trunk, 12.8 for arms, wrists and neck — `f_act` 0.351, γ 2.64, pack 4.28 kWh, endurance ceiling 10.5 h; peak over module mass 97 Nm/kg for legs and trunk, 59 for the rest. The set still holds to 108.8 kg, 1.8 kg above the reference point, where trunk roll's 16 Nm continuous meets its walking RMS. The ankle pitch walks at 81 Nm RMS and runs at 82, 96 and 97% of the X12's 85. A stand-up or step carries 74 kg. `f_act` passed the 0.35 that topped spec 02.2's band, which had no source; the author raised the top to 0.36 the same day. Without the exception at shoulder yaw the body is 108.4 kg and `f_act` 0.355; with no exception at all, the EC-A10020-P1-12 at both, 109.9 kg, and trunk roll takes the next module.

**At the 4-hour point** the same rules give 133.3 kg, `f_act` 0.31, pack 10.7 kWh, with the EC-A13715-P1-12.67 at hip pitch, hip roll and ankle pitch, the EC-A13720-P1-11.4 at the knee, the EC-A6416-P2-25 at hip yaw, the EC-A10020-P2-24 at trunk pitch and SEmotor SETZ70CI-1GA at trunk roll (136.0 kg with the shoulders 95 mm higher, as first computed). `scripts/gems_budget.py` carries the 2-hour set's densities and gives 140 kg there.

**Heat and air at 107.0 kg**, as §6j and §6i compute them, 0.5 / 1.0 m/s. On people's gait, per joint: hip pitch 25 / 37 W, hip roll 43 / 45, hip yaw 18 / 16, knee 36 / 40, ankle pitch 108 / 117, ankle roll 13 / 18; the factors against the bench 0.5–0.8× at 35 °C and up to 0.86× at 40. Trunk pitch, the elbows and shoulder yaw now have a maker's loss table: on Oli's gait trunk pitch gives off 8 / 9 W, an elbow 3 / 5 W and a shoulder yaw 1 W — small, since they carry little while walking. With them counted the body needs about **88 / 104 CFM** on people's gait, and **92 / 152 CFM** on Oli's, which the fans are sized for; the factors of §6i hold to within 0.1 at the hips and knees. The elbows, at 5.5–9.3 Nm RMS of arm swing, no longer walk at their module's continuous limit.

**GEMs-v0's arms, 36:1** (Plone, 2026-12-25, [plan D-23](../../plan/PLAN.md#3-decisions-that-block-everything-else)). By the same reasoning: the EC-A4315-P2-36's rotor at 36:1 is 0.032 kg·m² at the joint, less than half of the EC-A10020-P1-12's 0.070 at 12:1. So `actuator_sizing.py` lets a ratio over 15:1 through where that inertia is no larger than shoulder pitch's. The reducer keeps 1.1 Nm by §6o, against 3.3 at the EC-A10020-P1-12 and 1.5 at the EC-A8116-P1-18; whether a person can push the arm back as easily is for a bench to show.

**What it does not settle.**
- The 2 s at full reach: no figure at 108 or 84 Nm. To ask of ENCOS, or to measure.
- The hold under the shell, and from a module already warm: the tables are a bench's, from 30 °C, its mounting and ambient not stated. A module that turns under load holds for less: at 50 Nm the EC-A10020-P1-12 goes 18′53″ standing still and 1′27″ at 63.5 rpm.
- In a stall one phase may carry more than the others; where the bench's sensor sits is not stated.
- Shoulder yaw's 60 Nm, a declared figure with no source.
- The trunk's mass fractions and the coupling's share.
- The fit: the EC-A8116-P1-18 is Φ105 mm at the elbow, against a 90 mm upper arm and a 76 mm forearm in the URDF (plan M-2).

## 6l. Squatting and kneeling — D-2, 2026-11-24

**Decided 2026-11-24 (Plone).** The body squats and kneels to work for as long as the situation asks ([spec 02.6](../../versions/v1/spec/02-structure-and-motion.md#static-holds)). The controller picks the posture by the time expected and ends it on measured temperature, with a reserve for standing up. The hardware must hold a squat for at least 5 min with no load, the trunk leaning 30° at most, and 30 s with 20 kg hugged, leaning 10° at most — design choices, under half and a third of what the bench shows, since the body is not the bench. Kneeling is on one knee by preference, always, over both.

*At 107.0 kg; at 102.3 kg, the reference point since §6m, each torque is 4 to 5% lower.*

**The squat.** Planar, both legs alike, feet flat, the URDF's lengths and Winter's mass fractions, the shank to the ankle's 30°, the centre of mass 3 cm inside the heel and 6 inside the toe, the arms' mass at the shoulders; at each knee bend to 135° the lean and shank that ask least of the knee, and the worst bend of those, 115° (`squat` in `actuator_sizing.py`). Held on the makers' benches, from the stall tables:

| Squat | Knee (EC-A13715) | Hip pitch (P2-24) | Trunk pitch (P2-24) |
|---|---|---|---|
| No load, leaning 30° at most — 5 min asked | 100 Nm, 827 s | 61 Nm, 1335 s or more | 80 Nm, 1308 s |
| 20 kg hugged, leaning 10° at most — 30 s asked | 143 Nm, 100 s | 59 Nm, 1335 s or more | 97 Nm, 327 s |

With no load, leaning takes torque off the knee: at 10° at most, the same squat asks 142 Nm, 104 s. With 20 kg hugged it puts it on trunk pitch: at 15° the trunk asks 115 Nm, 101 s. So the lean allowed depends on the load, and the knee's module stays. The limit is the reference point's: at the 4-hour body, 133.3 kg, the squats ask the knee 125 and 178 Nm, which the EC-A13720-P1-11.4 holds for about 499 and 29 s, and trunk pitch 100 Nm, which the EC-A10020-P2-24 holds for 253 — short of 30 s and of 5 min — and at 30 kg of fixed mass, 130 kg, trunk pitch is at its edge, 311 s. These figures put the arms' mass at the shoulders; the first ones, of the same day, hung the arms along the leaning trunk and, in the script, set the shoulders 54 mm too low over the hip, which moved no check across its limit.

**Kneeling on one knee.** In three dimensions, on the URDF with Winter's fractions: the rear knee's axis 0.10 m above the ground (the module's 85 mm radius and padding, an assumption), the rear toes on the ground and the front foot flat; a few hundred postures sampled, and in each the contact forces, friction 0.4, chosen by linear programming so that the largest torque over its module's long hold is least. The figures are upper bounds of what the best posture asks. They were taken with the shoulders 95 mm higher; taken again at 1.35 m with as many postures, one knee and the rise with the toes pushing stay within the ranges below or 5% of them; both knees, taken again only with fewer postures, came to 26 Nm with 20 kg, and the rise without the toes was not taken again.

| Posture | Largest joint torque | On the knee(s) |
|---|---|---|
| One knee, no load | 22–26 Nm: both knees, the front hip pitch, the rear hip roll | 700–760 N on the one; front foot 230–260, rear toes 50–90 |
| One knee, 20 kg hugged | 34–38 Nm: front knee and hip pitch, rear hip roll; trunk pitch 31 | 820–890 N |
| Both knees, no load | under 5 Nm | about 460 N each |
| Both knees, 20 kg | 20 Nm | — |

Both knees asks less, and it is not preferred: standing up passes through one knee in any case, and from one knee it is one movement. What one knee costs is a contact load of nearly twice, which the knee's pad must carry ([spec 04.1](../../versions/v1/spec/04-shell.md#41-impact-padding)), and a torque every module holds without trouble.

**Standing up from one knee**, as a static, the rear knee just off the ground (0.12–0.18 m), which is the heaviest part:

| Rise | Front knee | Rear knee | Front hip pitch | On the ground |
|---|---|---|---|---|
| No load, rear toes pushing | 97–109 Nm | 91–102 Nm | 100–112 Nm | front foot 706–736 N, rear toes 313–344 |
| 20 kg hugged, rear toes pushing | 117–134 Nm | 105–137 Nm | 122–143 Nm | 822–871 N; 375–424 |
| No load, rear toes doing nothing | about 298 Nm | — | — | one foot carries all |
| 20 kg hugged, rear toes doing nothing | about 313 Nm | — | — | one foot carries all |

The last two are at the knee's 320 Nm peak before any acceleration, so the controller must keep the rear toes pushing. The first two leave more than half the peaks to the movement, whose dynamics are not computed.

**What it does not settle.**
- The dynamics of rising, from one knee, a deep squat or the floor, and no published figure for them (§6c); the temperature reserve kept for standing up.
- The ankle pitch in a squat carries up to about 60 Nm of the X12's 85 rated, with no stall table; the URDF's foot is 12.5 cm either side of the ankle, so the heel reaches further back than a person's.
- What the knee kneels on: the pad, the skin and the Φ170 mm module under it (plan M-8).
- The bench's conditions, as in §6k.

## 6m. Specific power, the cell and the modules' margin — 2026-11-24

**Decided 2026-11-24 (Plone):** the loop's specific power is **12 W/kg**, from 20; its cell is Amprius SA03 (§3), `e` = 395 Wh/kg, from 450; the endurance stays 2 h; the `f_act` band of spec 02.2 is no longer a check; and the module set must keep 5% of body mass in hand.

**Why 12.** 20 W/kg was a choice inside a sourced range, 300–1500 W for a walking humanoid. Two things put it high. Unitree's H2, 70 kg, is sold with 0.972 kWh and "about 3h" [43], 4.6 W/kg if its pack is emptied; its G1, 35 kg, with 13 cells in series of 9000 mAh and "about 2h" [43], about 6 W/kg at 3.6 V a cell. Neither page states the conditions. And this body's own walking, at 102.3 kg, comes out of the modules' loss tables (§6j, §6k): the joints' heat, the joints' mechanical work, 130 W of computer and 57 W of fans.

| Gait | 0.5 m/s | 1.0 m/s |
|---|---|---|
| People's, heat at the 90th percentile | 0.71–0.75 kW, **7.0–7.3 W/kg** | 0.86–0.92 kW, **8.4–9.0** |
| The simulated robot's | 0.75–0.85 kW, 7.3–8.3 | 1.22–1.49 kW, 11.9–14.6 |

Each pair is the mechanical work counted net, as if braking came back to the bus, and positive only, as if none did. Not counted: the sensors, the radios, the converters' losses, trunk roll's heat, the drives idling, standing and balancing between steps, and any work of the hands. So 12 leaves a third or more over people's walking, and not the robot's 1.0 m/s, which row 1 of the motion envelope limits to 10 min. **If the real figure is higher, the body walks for less time; nothing else moves.**

**The set and its margin.** With 12 W/kg and 395 Wh/kg the lightest set that passes is 101.2 kg — ankle pitch EC-A10020-P2-24 and trunk yaw EC-A4315-P2-36 — and holds only to 101.4, 0.2 kg more. The rule is now the lightest set whose joints still hold at 5% over the reference; the loop then closes on **102.3 kg** with the set of §6k unchanged, and any margin from 3 to 6% gives the same. It holds to 108.8 kg, 6.4% over. The 5% is a choice, with no source.

**The loop.** Modules 37.6 kg, `f_act` 0.368, Σf 0.60, γ 2.52, pack 2.46 kWh and 6.2 kg of cells, endurance ceiling 15.1 h, a stand-up carries 78 kg. The ankle pitch walks at 78 Nm RMS and runs at 79, 91 and 93% of the X12's 85. At 4 hours the same rules give 120.1 kg, pack 5.8 kWh, with the EC-A13715-P1-12.67 at hip pitch, hip roll and ankle pitch, the EC-A13720-P1-11.4 at the knee, the EC-A6416-P2-25 at hip yaw and trunk roll, and it holds §6l's squats.

**`f_act` is not a check.** At 102.3 kg the same modules are 0.368 of the body, past the 0.36 that topped the band, because the body is lighter; at 101.2 kg, with lighter modules, 0.365. The band had no source.

**Static holds at 102.3 kg** (`actuator_sizing.py`): trunk pitch 101 Nm in the lift, 234 s; the squat asks the knee 96 Nm with no load, 952 s, and 137 with 20 kg, 132 s; trunk pitch 77 Nm, 1335 s or more, and 96, 368 s.

**Heat and air at 102.3 kg**, as §6k: on people's gait, 0.5 / 1.0 m/s, hip pitch 24 / 35 W, hip roll 40 / 41, hip yaw 17 / 15, knee 34 / 38, ankle pitch 99 / 107, ankle roll 12 / 16, the factors against the bench 0.5–0.7× at 35 °C and up to 0.80× at 40; trunk pitch 7 / 9 W and an elbow 2 / 5 on Oli's. About **83 / 98 CFM** on people's gait and **87 / 142** on Oli's, for which the fans are sized.

**What the cell costs.** SA03 gives 1C continuously and 3C for 30 s, 2.4 and 7.1 kW on the pack of [§6n](#6n-the-bus-12-in-series--2026-11-24): running's about 1 kW lies within it, a jump's does not (spec 02.7). 300 cycles at full depth, and 15 PSI of compression the pack must give.

## 6n. The bus: 12 in series — 2026-11-24

**Decided 2026-11-24 (Plone), D-4: 12 SA03 cells in series, 5 in parallel**, 60 cells, 2.42 kWh, 6.1 kg. That is 1.6% under the 2.46 kWh the loop asks, 1.97 h at 12 W/kg instead of 2.

| | Empty, 2.5 V a cell | Nominal, 3.4 | Full, 4.2 |
|---|---|---|---|
| Bus | **30.0 V** | **40.8 V** | **50.4 V** |

59 Ah; 58 A continuously at 1C, 2.4 kW at nominal, and 174 A for 30 s at 3C, 7.1 kW; charge at C/3, 20 A, at most. Full, it stays under the 53 V the Delta fan takes and 5% over the 48 V the modules are rated at; the modules' own voltage limits are not printed in the sheets read. *Since 2026-12-26: ENCOS's modules work from 20 to 57 V, raise an alarm from 57 to 60 and may be damaged above it, by its debugging manual [80]; so 30.0 to 50.4 V is within them. The limits of trunk roll's and wrist pitch's modules, of other makers, were not found.* 14 in series, 47.6 V nominal, would have been 58.8 V full, past the fan.

**What it costs the joints: speed.** The sheets give a module's speed at 48 V. Scaled with the voltage — an estimate, since a motor's speed under load falls further — `actuator_sizing.py` checks each joint at 40.8 V and reports how far down each motion holds:

| Motion | Needs | At 40.8 V | Holds down to |
|---|---|---|---|
| Knee, running at 2.5 m/s | 105 rpm | 115 | **37.3 V**, 3.1 V a cell |
| Knee, balance recovery (§6e) | 90 rpm | 115 | **31.9 V**, 2.7 V a cell |
| Knee, walking at 1.0 m/s | 66 rpm | 115 | 23.4 V |
| Hip pitch, running | 71 rpm | 105 | 27.7 V |
| Ankle pitch, walking | 35 rpm | 106 | 13.4 V |

The knee's 12 rad/s with margin, 115 rpm, is met only at the nominal voltage and above. So **running ends at about 37 V and the pack is to be treated as empty at about 32 V**, where the knee can no longer make a recovery step at the speed §6e asks, and not at the cell's 30; what share of the energy lies under either depends on the discharge curve at the load, which was not read into the model. Walking holds to the end.

**The parts that follow.** Battery management: Orion Jr 2, 1 to 16 cells, 10–60 V supply, 181 × 102 × 38 mm and 0.21 kg, 150 mA of passive balancing, CAN 2.0B as an option [44], in place of the Orion BMS 2, which starts at 24 cells. The DC-DC candidates are for 48 V: Vicor's DCM3717 takes 40–60 V and so does not cover 30–50.4; the half-brick's range was not read. A converter for 30–50.4 V in was open until 2026-12-24, when GEMs-v0's were chosen ([§3](#gems-v0s-power-2026-12-24-plan-d-14)); GEMs-v1's loads on them are not reckoned. Pre-charge, contactor and fuse are sized to 58 A continuous and 174 A for 30 s, and the cable between the two boxes carries it across the trunk's coupled joint.

## 6o. Torque from the motors' current — D-17, 2026-12-24

GEMs-v0 has no torque sensor at its joints (Plone, [plan D-17](../../plan/PLAN.md#3-decisions-that-block-everything-else)). What it knows of a joint's torque is the phase current its module reports. ENCOS's manual prints, for each module, the torque measured at the output against that current, some 36 points at rest and as many turning [35]. From them, by our own reckoning:

| Module | Joints | Kept by the reducer | Torque off a smooth curve, RMS and most | The most measured |
|---|---|---|---|---|
| EC-A10020-P2-24 | hip pitch and roll, knee, ankle pitch, trunk pitch | **10.7 Nm** | 2.3 and 8.1 Nm | 242 Nm |
| EC-A10020-P1-12 | shoulder pitch | 3.3 Nm | 1.2 and 2.2 | 146 Nm |
| EC-A8116-P1-18 | none since D-23 | 1.5 Nm | 1.7 and 3.8 | 124 Nm |
| EC-A4315-P2-36 | hip yaw, ankle roll, trunk yaw, shoulder roll and yaw, elbow | 1.1 Nm | 0.9 and 3.2 | 67 Nm |
| EC-A4310-P2-36 | wrist yaw and roll | 0.9 Nm at rest | — | — |
| DM-J4340-2EC | wrist pitch | not published; 0.9 assumed | — | — |
| EC-A3814-H14-107 | neck | 4.4 Nm turning, 1 to 3 at rest | 1.1 and 2.9 | 46 Nm |
| SEAF70A16NG02 | trunk roll | not known; 4.7 assumed | — | — |

**How the loss was found.** Between about 3 and 35% of the most measured, torque grows in a straight line with current, but the line does not start from zero: the current it starts at, times its slope, is what never reaches the output. The table taken while turning gives nearly the same for the planetary modules at light load, 9.4 to 9.9 Nm for the EC-A10020-P2-24. It is an estimate from one module's figures, not something the maker states; the manual says others of the same kind differ by up to 5%. The makers' one torque constant is not enough: at the top of the range it is wrong by up to 40 Nm, presumably as the iron saturates.

**What it does to the body.** In [simulation](../simulation/README.md#what-it-senses) every joint has this loss, half as much or half again by chance, torque is off by up to 10%, and the controller gives back half of the declared loss. The body stands, squats, walks and carries in every draw. What it loses is margin: on the 1.65 m body, pushed backward at 0.6 m/s, it caught itself by one step in 13 draws of 20 and by a second or third in the others, without falling, where before it took one in ten of ten. Giving back 80% set a joint trembling whose loss was smaller than declared. So the measured loss of each module matters, and not only its torque constant.

**What it does to touch.** A push shows in the current only once it has overcome the friction of a joint it reaches: about 1.5 Nm over 0.36 m at the elbow, so 4 N at the hand; 6 N at the wrist end of the forearm; 22 N at the middle of the upper arm, by the shoulder's 3.3 Nm over 0.15 m; 31 N on the chest 0.35 m above trunk pitch. The errors of the declared masses come on top. A push on the trunk or a leg also shows under the soles, whose sensors resolve 1 N.

**Others do so too.** AthenaZero, a two-armed robot with low reduction, has no torque or force sensor and reckons torque from current [55]. A study of compliance at Stanford says the Unitree G1 has no force or joint torque sensors either; on an arm of about 10:1 it found the contact force from current with a mean error of 1.05 N [56]. GEMs-v0's reducers, 12:1 to 107:1, keep more than that arm's.

## 6p. GEMs-v0's heat and its fans — D-18, 2026-12-25

**The heat**, by the method of §6h to §6j at 78.0 kg, 0.1 more than the body weighs now, and 1.75 m, the torques of people's and Oli's gaits scaled by both, on ENCOS's tables [35]. Reckoned again on 2026-12-25 for the body and the modules of D-23; the wrists are taken with the EC-A4315's table. Trunk roll is not in it: SEmotor publishes no loss.

| Gait | All joints | Hips, trunk, shoulders | The hotter lower leg |
|---|---|---|---|
| People's, 0.5 m/s | 370 W | 178 W, 0.59 m³/min | 82 W, 0.27 m³/min |
| People's, 1.0 m/s | 479 W | 260 W, 0.86 | 92 W, 0.30 |
| Oli's, 0.5 m/s | 421 W | 252 W, 0.83 | 83 W, 0.28 |
| **Oli's, 1.0 m/s, the stress case** | 722 W | 429 W, **1.42** | 140 W, **0.46** |
| Our own simulated walk | 372 W | 172 W, 0.57 | 94 W, 0.31 |
| The same, 12 kg in both hands, forearms raised | 683 W | 418 W, 1.39 | 86 W, 0.28 |
| Our own fast walk, 0.71 m/s | 757 W | 433 W, 1.44 | 153 W, 0.51 |

The rows of our own walks were reckoned again when the foot was moved back, the same day; the fast one went from 0.63 to 0.71 m/s, and now asks slightly more air than the stress case, a little warmer at the fans' flow. The flow is for air that warms by 15 K. The computers' branch has about 190 W — the edge module 130, the real-time computer 35, the rest 25 — and asks **0.94 m³/min** at 10 K, where 23 CFM, 0.65, was counted before for the edge module alone. The converters' heat was counted in this branch until 2026-12-26, by mistake: they stand below the sheet that parts the two paths, in the main one. There they are the last thing before the fans, so their 36 W at most warm no module; in the stress case the air leaves 16 K warmer than it came, and not 15.

**Do the modules need fans of their own?** The test is §6i's: how much better than its maker's bench the body must cool each module, with the air at 35 °C, for the lower of 0.5 m/s held and 10 minutes at 1.0.

| Module | People's gait | Oli's gait | Oli's, at 40 °C |
|---|---|---|---|
| Hip pitch | 0.43× | 1.12× | 1.23× |
| Hip roll | 0.56× | 1.01× | 1.10× |
| Knee | 0.40× | 1.05× | 1.15× |
| Ankle pitch | 1.04×, 1.14 at 40 °C | 0.69× | 0.75× |
| Trunk yaw | 0.92× | 0.92× | 1.00× |
| Hip yaw, ankle roll | 0.35×, 0.33× | 0.72×, 0.64× | 0.79×, 0.70× |

**With 12 kg in both hands** each elbow gives off 44 W with the forearms raised, 67 with them level, where its maker's bench sustains 41. In air at 35 °C that asks 1.3 times the bench's cooling, and trunk pitch 1.2 times while walking so. The fans' path does not reach the elbow, so in warm air that carry is not without end: by our own rough reckoning, one thermal mass fitted to the elbow's stall table, 4 to 6 minutes at 30 to 35 °C.

**It is not how v0 carries by the day.** A box held low before the thighs, or a 6 kg bag in each hand with the arms hanging, is the normal way since 2026-12-26 (Plone), and the raised forearms are for a minute or two ([spec 02.6](../../spec/02-structure-and-motion.md#26-actuation-and-manipulation)). Over eight draws of [our own walk](../simulation/README.md), heat and what it asks of the bench's cooling in air at 35 °C:

| | All joints | Elbow | Trunk pitch | Hip pitch | Knee |
|---|---|---|---|---|---|
| No load, one draw | 372 W | 3 W, 0.1× | 8 W, 0.2× | 32 W, 0.6× | 57 W, 1.1× |
| A 6 kg bag in each hand | 441–493 W | 4–5 W, 0.1× | 6–7 W, 0.1× | 31–36 W, 0.6–0.7× | 60–80 W, **1.1–1.5×** |
| 12 kg box, held low | 528–589 W | 12–19 W, 0.4–0.6× | 42–50 W, 0.8–0.9× | 64–82 W, **1.2–1.5×** | 30–50 W, 0.6–0.9× |
| 12 kg crate, forearms raised, one draw | 683 W | 44 W, 1.3× | 66 W, 1.2× | 83 W, **1.6×** | 44 W, 0.8× |

So the arms and the trunk set no end to the everyday carry, and the elbow needs no cooling of its own. **The legs may, in warm air**: hip pitch or the knee asks up to 1.5 times the bench's cooling, against the 1.12 of the stress case above. Both stand in a fan's path, and all the joints together give off less than the stress case; whether that is enough is not measured. This is the test driver's gait, whose bent knee gives off 57 W with no load at all. Trunk roll's losses are not published.

The legs' and trunk's housings would need 7 to 34 W/m²K, 34 also on the 1.65 m body for which this was decided, the low end of forced convection in gases. **So there are none** (Plone, 2026-12-25): the branch fans blow on the modules through ducts. It is a reckoning, not a measurement, and rests on benches whose mounting and ambient are not stated.

**The fan** is Sanyo Denki's 9GA0824P4G001 [57], all nine: 80 × 80 × 25 mm, 24 V, 5.04 W, 110 g. Against the Delta that GEMs-v1 holds [mechanical ref 45](../mechanical/README.md#6-references) it gives 150 Pa and not 80, 45 dB(A) and not 48.2, and its maker prints its curve [58]:

| Flow through one fan, m³/min | 0.25 | 0.5 | 0.75 | 1.0 | 1.25 | 1.5 | 1.75 | 1.91 |
|---|---|---|---|---|---|---|---|---|
| Pressure at full speed, Pa, read off the graph | 127 | 105 | 85 | 82 | 70 | 53 | 25 | 0 |

- **Main path**: two fans side by side at each end, 0.71 m³/min each in the stress case, where one gives about 88 Pa. A clean filter takes about 8.5 at 0.71 m/s; a full one 65 more.
- **What stands before the fans** (2026-12-26), by an estimate and not a flow simulation: a potential flow through the trunk's cover on grids of 4 and 5 mm, the dynamic pressure at the narrowest place taken as lost. The upper back's fans stood 5 mm behind the power board and the chest's plates, which shut four fifths of their ring: 80 to 110 Pa of the 176 that two fans in a row give, so that with a full filter next to nothing was left for ducts and louvres. **10 mm further back it is about 20** (Plone). The pelvis' fans went 42 mm outward, for [the hips' cables](../mechanical/frame/README.md#the-harness-at-the-joints), at no cost: 4 Pa at the fan and not 3, and the air past the hip modules slightly faster, 1.4 m/s at hip roll and 0.44 at hip pitch.
- **Each leg has two**, since no air passes the knee ([the frame](../mechanical/frame/README.md#the-parts-placed-last); Plone, 2026-12-25): the thigh's fan for the knee, 70 W and 0.23 m³/min in the stress case, 0.33 in our own fast walk; the calf's for the ankle's two modules, 72 W and 0.24, and 69 W and 0.23 on people's gait, where they are the leg's hottest. Each gives over 120 Pa there, where the one fan for the whole leg gave 109 at 0.46.
- **Computers**: about 83 Pa at 0.94, reckoned before [the edge module's heat sink](#the-edge-modules-heat-sink-2026-12-27) was drawn, past which the fan gives about 0.5.
- **Noise**: 45 + 10·log₁₀ 9 = **54.5 dB(A)** at full speed, 53.5 with seven, under the 57 of spec 04.8.
- **Supply**: 45 W, 1.9 A, on the regulated 24 V rail before the contactor. A fan on the pack would slow down as it empties, and stop with the motors.

**What it does not settle.** The pressure that ducts and louvres take. What makes the PWM that sets the speed. **Ankle roll's module** stands in the instep, where neither of the leg's fans reaches; by the table above it needs 0.33 to 0.70 times its bench's cooling. **Bent knees**: our own test driver walks with them, and its knees need 1.06 to 1.20 times the bench's cooling, and in the fast walk 1.87, hip pitch then 2.59 and hip yaw 1.33; that is the controller's to better. **The elbow with 12 kg in warm air**, above.

### The edge module's heat sink (2026-12-27)

The edge module gives off up to 130 W and may not pass 80 °C at its plate. Its heat sink is ATS's ATS-NVP-3739-C1-R0 (Plone), passive, 20 mm high, 168 g [94], in the air of the computers' fan, which [a guide](../mechanical/frame/README.md#the-boxes-at-their-makers-sizes) leads across it. **By our own estimate, not a measurement or a flow simulation**, with 130 W and air of 40 °C at the slot:

| Filter at the computers' intake | Clean | Full, 65 Pa more at 0.71 m/s |
|---|---|---|
| 190 cm² | 76 °C | **80 °C**, nothing left |
| 128 cm² | 76 °C | 83 °C |
| 64 cm² | 77 °C | 92 °C |

- **So this intake needs a filter of at least 190 cm²**, which the cover has to give it (plan M-8), and the module has to slow itself down when it nears its limit. In cooler air it is as many degrees cooler.
- **How it was reckoned.** Laminar flow between 41 fins, counted on a picture as their thickness was; it gives 0.45, 0.32, 0.27, 0.23 and 0.21 K/W at 200 to 600 ft/min, where the maker's curve has 0.45, 0.32, 0.25, 0.21 and 0.18 [95]. 0.03 K/W for the joint to the module. The two side channels take about as much pressure as the fins, 30 to 46 Pa each; louvres 8 at 0.5 m³/min; the fan's curve from above.
- **The fan then gives about 0.5 m³/min, of which 0.28 passes the fins**; the rest goes through the 5 cm² left open round them, 4 by the drawing and 1 through a brush that is not chosen. With 7 cm² open the module is 1 to 2 K warmer.
- **The 0.94 m³/min asked above is no longer met.** It was for 190 W and 10 K; of these, the real-time computer's 35 are given off in the head, as the router's are, up to 20, and **no way for the head's air is drawn**. The pack's middle box now has moving air over its top and along its left, not on its right.

## 6q. GEMs-v0's wires and its three strings — E-12, D-14, 2026-12-25

The cables are in [`wires.py`](../mechanical/frame/wires.py), which prints the tables below; the loops at the joints are on [the frame's page](../mechanical/frame/README.md#the-harness-at-the-joints).

**What was reckoned.** The current of each bundle is the sum of what its modules draw in the [simulation](../simulation/README.md)'s tasks: the mechanical power, and the losses fitted to ENCOS's measured tables (§6o), over the bus voltage. Trunk roll's module has no published losses and stands with EC-A4315's. Each thigh's string gives a quarter of the pack's current. The cables are igus chainflex, whose maker states a bending radius, a life of 5 million cycles at it and an ampacity [70]; 50 °C inside the body is assumed, and four loaded cores take the maker's factor for five.

| Where | Cable | A core may carry | Asked, steadily | Over 1 s | At a peak, lost there and back |
|---|---|---|---|---|---|
| Hip, the leg's motors | CF9, 4 × 2.5 mm² | 18.4 A | **18.9**, fast walk, empty pack | 29 A, 0.7 K | 110 A, 0.9 V |
| Hip, the thigh's string | the same cable's other two | 18.4 A | 12.7 | 35 A for 30 s | 0.4 V |
| Past the knee | CF9, 2 × 1.5 mm² | 17.2 A | 2.4 | 9 A | 46 A, 0.7 V |
| Ankle roll | CF9, 4 × 0.5 mm² | 8.2 A | 1.0 | 5 A | 23 A, 0.6 V |
| Arm, motors | Dyden RM205, 4 × 0.3 mm², two cores each way | 3.1 A | 1.2 | 13 A in a fall, 13 K | 34 A, **7.0 V** |
| Arm, the hand's 24 V | Dyden RM205, 4 × 0.2 mm², two cores each way | 2.2 A | 1.5 | 1.5 A | 0.5 V |
| Wrist, its last two motors | Dyden RM205, 4 × 0.1 mm², three cores each way | 1.1 A | 0.1 | 2.0 A in a fall, 5 K | 12 A, 3.0 V |
| Wrist, the hand's 24 V | the same, three cores each way | 1.1 A | 1.0 | 1.0 A | 0.2 V |
| Waist | CF9, three of 4 × 1.5 mm² | 12.9 A each | 2.7 and 2.3 | 14 A each, 0.4 K | 48 A each, 1.2 V |

The hip's motor cores are asked 3% over, on the fast walk with the pack at its lowest; its four cores together give off 76% of the heat they may, so it stands. **From the forearm to the hand the cables are thinner** (Plone, 2026-12-25): four Dyden RM205 of four cores [72], 3.8 mm each, in one flat row, where three cables of 5.5 mm went before. Six of the sixteen cores carry the last two motors, six the hand's 24 V, two pairs CAN; past wrist roll two cables go on to the hand. They bend to 19 mm. Their maker prints 1.2 A a core at 40 °C and 361 Ω/km; at 50 °C we reckon 1.1 A, without counting that they lie side by side. That leaves the hand's supply a tenth to spare, and nothing says what pulses such cores stand. They meet the arm's own three in a splice box in the forearm, whose size, 18 × 24 × 16 mm, is assumed.

**The arm's cables are thinner too** (Plone, 2026-12-26): three RM205 with cores of 0.3, 0.2 and 0.1 mm² [72] where one CF9 of 0.75 and two CF98 went before, since those found [no way past the shoulder](../mechanical/frame/README.md#the-arms-cables). They are drawn whole, 1.2 to 1.3 m from the chest's board to the splice, and the voltage is reckoned over all of it; the 1.6 V this table gave before covered only 0.45 m. **At the 68 A of a fall's peak 7.0 V are lost there and back**, about a sixth of 40.8, at 50 °C and for the copper alone; at the 26 A of its second, 2.7. What the arm's modules still do at the lower voltage while it lasts is not reckoned. The maker prints nothing on pulses.

**The waist's EtherCAT cable is a thinner candidate** (Plone, 2026-12-26): Dyden's RM205 with two screened pairs of 0.1 mm² [72], 5.4 mm where igus's is 7, bent to 27 mm where that asks 53, without which [the way through the waist](../mechanical/frame/README.md#the-waists-cables) was not found. Its maker prints no impedance and does not call it a network cable: whether it carries 100 Mbit/s over a metre is to be tried.

CAN runs in CF98, 4 × 0.25 mm², and along the arm in RM205 of 0.1 mm², neither of them a bus cable: at 1 Mbps over a body's length that is taken to do, not shown.

**A fall stays within what the pack gives, but for pulses.** The body braces itself on up to 57 A as the mean of a second at 40.8 V, 77 at 30 V, and the controller holds the whole to 139 A; pushed over sideways it still passes that for up to 56 ms in all, at 197 A at the most, and 222 at 30 V; backward for 8 ms, at 200 ([simulation](../simulation/README.md#what-the-pack-gives)). The contactor is made for 200 A, each thigh's battery management for 60 at a peak, of which a quarter of such a pulse asks 49 to 56. **Corrected on 2026-12-25:** this section first gave 144 to 200 A as a second's mean in a fall. Most of that was the test controller trembling, not what a fall needs.

**The chest string's fuse and its lead** (Plone, 2026-12-26). The fuse is Mersen's MF75B-4, made for battery modules: 75 A, 100 V DC, 20 kA, 28 g, bolted down, so that it needs no holder but a plate that insulates [74]. The one before, 125 A, was chosen when it guarded all 48 cells.

| | 60 A | **75 A** | 100 A | Asked |
|---|---|---|---|---|
| 70 A for 30 s, of the current that melts it in that time, at 50 and 60 °C | 0.66, 0.70 | **0.54, 0.58** | 0.43, 0.46 | at most 0.60, several times a day [75] |
| 111 A for 56 ms, half of the worst pulse, at 50 °C | 0.55 | **0.44** | 0.33 | at most 0.60, less than twice a week [75] |
| Breaks surely from | 170 A | **210 A** | 280 A | under 250 A |

The melting currents are read off the maker's plotted curve and lowered by its curve for warm surroundings. The rule of 0.60 is another maker's, for its own fast fuses. The 250 A are an empty string's 30 V over its 120 mΩ, the most the cells' maker allows: cells whose resistance is lower give more. A larger fuse might melt there without surely putting out the arc.

The lead is one core of 10 mm², Lapp's ÖLFLEX HEAT 180 SiF, 6.6 mm across and good for 180 °C [76]. It runs from the fuse, which stands at the pack's right-hand box, through the current sensor and a hole in the chest's side plate to the power board, 130 mm from its lug ([the frame](../mechanical/frame/README.md#the-parts-placed-last)). By our own estimate it warms to 55 °C at the steady 23 A and to 58 after 70 A for 30 s, 50 °C round it. The sensor sits on it, so that the converters' 17 A, taken in the chest, are counted too.

**Each thigh string's fuse** (Plone, 2026-12-26) is Mersen's MDC08B50B, made for battery modules too: 50 A, 80 V DC, bolted down [77]. The candidate before, Littelfuse's JLLN040, had neither its melting curve nor its least breaking current read.
- The string's 35 A for 30 s are 0.40 of the 87 A that melt it in that time [78]; its maker prints no curve for warm surroundings, and with that of the chest's fuse it is 0.45 to 0.48, where at most 0.60 is asked. A quarter of the worst pulse, 56 A for 56 ms, is under a fifth of what melts it so fast.
- It surely breaks from 100 A, and an empty string gives at least 125: 30 V over 240 mΩ. The 50 A one of the chest fuse's series does so only from 140.
- It breaks up to 10 kA. What the rest of the pack can send to a short in the thigh passes the hip's cable, whose cores alone hold it to about 4 kA; the string's own cells would have to be under 0.42 mΩ each to give more than 10.
- It does not guard the hip's cores of 2.5 mm² against an overload, only against a short: it lets 85 A pass for 100 s, and the battery management cuts in before, at 60 A at a peak.

**Two guards for the waist's cables** (Plone, 2026-12-26), since the chest's fuse guards them only from about 135 A up, all three whole: there it melts before they reach 100 °C. Between 75 and 135 A they would reach it in one to four minutes.
- **The chest string is held to 70 A for 30 s**, in two parts, since the Orion Jr 2 has no limit with a time in it: its manual gives one continuous limit, where the larger Orion BMS 2 has a pulse limit and its length too [79]. So the BMS's limit is 70 A, without a time, and the controller, which reads the string's current from the BMS, keeps the 30 s. The controller's 139 A are the whole body's, and hold this string to 70 only while the three strings share evenly; the BMS sees the string's own current. Above its limit it lets the contactor open, if its output is set to enforce the limit, and it stays off until reset or until it is set to come back. It goes by the average current [79]; over how long, its maker does not print, so whether a fall's pulse passes, 111 A for 56 ms in this string, is not known.
- **A broken core is found by comparing the cables' currents**, each with the other two's (Plone, 2026-12-26). One core each way in each of the three cables carries the string's current. By our own estimate of their warming, 70 A for 30 s, of which 52 go down, bring the cores to 59 °C, with one cable lost to 70; with two lost the last reaches 146, past its 100, and is at 103 even at the cells' steady current, 23 A with 17 down. Neither the fuse nor the BMS sees that. The voltage lost along the waist, the first idea, is too little to go by. The cables are [drawn](../mechanical/frame/README.md#the-waists-cables) 0.79 m long and the string's cores 0.06 past them; with their other ends 1 m is reckoned, which is assumed, 0.45 until they were drawn:

| Lost there and back over 1 m, copper alone | Three cables | Two | One |
|---|---|---|---|
| At 17 A, what goes down of the cells' steady 23 | 0.14 V | 0.22 V | 0.43 V |
| At 52 A | 0.44 V | 0.66 V | 1.3 V |

At the steady current one lost cable changes 72 mV, and at 52 A 0.2 V.

**Seven monitors in the chest, Matek's CAN-L4-BM** (Plone, 2026-12-26; plan D-14). A bought board of 30 × 22 × 3 mm and 4 g that sends a current and a voltage over CAN: up to 85 V to 0.1%, 150 A continuously to 2%, 0.2 mΩ in the line, 10 mA at 5 V [81]. They stand [beside trunk yaw's module](../mechanical/frame/README.md#the-parts-placed-last).
- **Three on the string's plus cores and three on its minus cores**, since each core can break alone. At the steady 17 A each core carries 5.7 A; when one breaks it reads nothing and the other two 8.5. A joint that has gone bad shows before it breaks: 5 mΩ more in one core of 13 mΩ, copper alone, take about a fifth off its current, by our own estimate. A few broken strands do not show. The boards do not measure at the same instant, so averages over about a second are compared; two lost cables take longer than that to heat the third.
- **The seventh reads the voltage behind the contactor**, off the lead that brings the motors' current back up to the chest for the arms, so nothing is added in the pelvis. It tells when pre-charging has settled, and it is what the stop command has to show that the contactor has opened: the voltage then falls as the modules' capacitors empty, how fast is to be measured on the body. A voltage that stays may be a welded contact or capacitors still full.
- **On the CAN line of the battery managements**, at 500 kbps. Its firmware sends ten times a second [82], by our count seven frames each time: seven boards take about 16% of the line. All on one line must run at one speed; the Orion's can be set, that of the thighs' was not read.
- **One board joins them** (Plone, 2026-12-26), 1.6 mm thick against the chest's right wall, in place of a printed holder and twelve loose wires that would have had to bend sharply. It does nothing but connect. Since 2026-12-27 (Plone) the string's six cores [plug straight into it](../mechanical/frame/README.md#the-waists-cables), at its front end, by three two-pole connectors, Amass's LCB30, one to a cable; each core has a track of its own to its monitor, and past the monitors the three plus join on the way to the front power board, the three minus on the way to the rear one, where the chest string's plus lead and minus strap end. Two joints of M4 bolted through copper bars take the 52 A over.
  - The connector's sheet [91] gives 25 A for a rise of 40 K with wire of 2.08 mm², 32 for 55, 36 for 85, at most 1 mΩ a contact, −40 to 120 °C, UL 94 V-0. It lists no wire of 1.5 mm², which is what comes here. At 26 A that contact gives off at most 0.7 W. Amass's MR60 was looked at first: its plus and its minus plugs are alike, so they could be changed over, and it has no latch.
  - The bent bar to the rear board, 10 × 2 mm, carries 2.6 A/mm² at 52 A and warms by 1 K in 30 s, by our own estimate.
  - By our own estimate, IPC-2221 in still air: a core's track, 11 mm wide in copper of 70 µm, is 5.5 K warmer at 17 A and 14 at the 26 it takes with one cable lost; a joining plane, 36 mm in 105 µm, 24 K at 52 A if that lasted, where 30 s are asked.
  - The tracks add 1.4 to 1.6 mΩ to a plus core's 13 and 2.2 to 2.4 to a minus core's. Between the three of one side that is 0.2 mΩ apart, where it was 1.2 while the cores came over the front board, so the three carry nearly the same when whole; the rest goes when the first readings are taken as zero.
- **The motors' six cores are not watched.** They carry 7 A steadily between three, which one core bears; if one breaks, nothing tells.
- **The 5 V side has to share its ground with the pack's minus**, as the maker's diagram has it. The 12 V converter behind it is isolated, so the two are joined at one point, in the chest at the rear power board; what that takes from the isolation is to be looked at with the board that carries the converters.
- The maker's diagram has the board on the plus wire only. That it reads a minus core as well is inferred from its measuring chip, TI's INA239, which takes −0.3 to 85 V on the wire [83]: so these stand at the chest's end of the cables, where the minus is the boards' own ground.

**Three bars in the pelvis** (Plone, 2026-12-27) join the cables: the pack's plus takes the chest string's three plus cores from the waist and one from each leg, the motors' plus feeds both legs and the three cores up to the chest, and the common minus takes ten cores ([the frame](../mechanical/frame/README.md#the-pelvis-three-bars)). Between the first two stands the contactor, on two leads of 10 mm² of the chest string's kind [76], 196 and 228 mm. Each carries up to 40.6 A steadily and 122 A for 30 s: what comes down the waist, 17 and 52, and both thighs' strings, 11.8 and 35 each. By our own estimate the 30 s warm such a lead by 25 K and a bar by 3 if no heat leaves; steadily a lead sheds 3.1 W a metre. Lugs: Klauke's [102], *candidates*.

**Where the waist's cables end** (Plone, 2026-12-27): the chest string's six cores of 1.5 mm² at the monitors' board, by the three connectors above; the motors' six on M3 screw terminals and the 28 thin ones in three plugs, no two alike, both on the front power board ([the frame](../mechanical/frame/README.md#the-waists-cables)). All forty are drawn; the tightest bends to 2.07 times its diameter. EN 50565-1 asks 4 for ordinary laying and 2 for a careful bend up to 8 mm across, as Lapp's sheets for single cores print it [92]; nothing was found from igus for the cores of its cables. A push-in terminal, WAGO's 2061, was looked at first: it is rated 17.5 A and by UL 10 [90], where a core takes 26 A for 30 s with one cable lost. The terminals' 50 A are read on dealers' pages only.

**Two voltages read apart do not show it** (found 2026-12-26). The BMS adds up its cells' voltages, each to 5 mV or 0.25% [44][79]: 60 to 100 mV over twelve, about what the first lost cable changes at the steady current. ENCOS's modules answer on CAN with their position, speed, current, power and acceleration, and of the voltage give only a fault when it is too high or too low [80]; this section said before that they report it.

**Three ways to join the strings were weighed** (Plone chose the second, 2026-12-25). One battery management in the chest, with 13 sense wires over each hip: against its maker's rule. **One in each thigh**, beside its cells: four power cores and one CAN line cross the hip. All 48 cells in one string: the whole pack's 46 A, both ways, over each hip, in cores of 10 mm² and a cable of 16.5 mm that bends to 66 at the least.

**Open.**
- For the thigh's battery management: how long its 60 A may last, on which side its switch is, whether its maker lets packs stand in parallel, and what parts two strings of unequal voltage until they are level: closing a switch between them has nothing to limit the current.
- The waist's monitors: their maker's own sheet, not opened yet, only dealers' pages; the minus cores, tried on a board; the one point where the 5 V ground meets the pack's minus; the places of the monitors' pads, read off the maker's picture.
- The connectors of the chest string's cores: what they bear with wire of 1.5 mm², which their sheet does not list. They are not to be pulled while the pack is joined to the board, whose pins are live then.
- The screw terminals, M3 and M4 [93], and the thin plugs of the waist's cables: their makers' drawings, not opened; what a fall does to the two bolted joints between the three boards.
- Over how long the BMS averages the current before it lets the contactor open: to be asked of its maker, or measured.
- The wires that let the locks go: no lock is chosen, so their current is not known. They are given two cores.
- [The neck's ten cables](../mechanical/frame/README.md#the-necks-cables), drawn since 2026-12-26 but not in the table above: the head's 12 and 24 V go in one cable of 4 × 0.75 mm², whose cores may carry 8.6 A; the real-time computer's supply is rated 6 A and the router takes 0.85. What the loudspeaker's amplifier adds at its peaks is not reckoned.
- The neck's thin cables, candidates since 2026-12-26 (Plone), all of Dyden's RM205 [72]: two screened pairs of 0.1 mm², 5.4 mm, bent to 27, for EtherCAT, where igus's is 7 mm and 53; four screened pairs of 0.05 mm², 5.7 mm, bent to 29, for the network, since gigabit Ethernet needs four pairs and two carry 100 Mbit/s, less than the edge module sends up to the router; and four cores of 0.1 mm² for the stop request button, the inertial unit and neck pitch's CAN. Their maker prints no impedance and does not call them network cables: whether the line to the router holds a gigabit is to be tried.
- The wrist's cables: CAN in cores with no stated impedance, the pulses, and the splice box.
- **The hand on the wrist's line of CAN** ([§5](#gems-v0s-chain-2026-12-24-plan-d-3-and-d-13)), to be tried, and what the arm's modules do with 7 V lost in a fall's peak, above. A slip ring at shoulder pitch stays a [candidate](../mechanical/frame/README.md#the-harness-at-the-joints) (Plone, 2026-12-25), not needed since the cables have a way.
- Connectors. ENCOS's debugging manual names the modules' power plug, AMASS's XT30, 15 A continuously and 30 A at a peak [80]; Amass's sheet gives 30 A for a minute [103]. The EC-A10020-P2-24 has two sockets for power and CAN by its drawing [35]. **In the simulation a hip roll asks for more**, 56 A at a peak at 30 V, over 30 A for 28 ms in all, against 1.4 A steady (2026-12-27); trunk roll 36 A. What the plug bears for milliseconds is not known, and the other joints' modules are not reckoned. Trunk roll's cores are of 1.5 mm² since 2026-12-28, and the plug's sheet lists wire to AWG 16 only, 1.31 mm². SEmotor's sheet for trunk roll names no plug and no bus.
- The harness's mass: the loops alone are 0.6 kg; the rest has no length yet, and stays in the fixed mass's allowance.

## 7. References

| # | Source |
|---|---|
| 1 | [CubeMars — humanoid robot motors](https://www.cubemars.com/categorys/humanoid-robot-motor) |
| 2 | [Quasi-Direct Drive Joints: The Engineering Sweet Spot for Humanoid Robots](https://zanerobotics.substack.com/p/quasi-direct-drive-joints-the-engineering) |
| 3 | [Humanoid Robot Actuator Torque Density (Nm/kg): 2026 Engineering Guide](https://robotics.zhinno.com/blog/humanoid-robot-actuator-torque-density.html) |
| 4 | [Amprius Technologies — product catalogue](https://amprius.com/documents/Amprius_Product_Catalog.pdf), Q4 2026, read on 2026-11-24 |
| 5 | [SOLiTHOR — energy density milestone](https://www.solithor.com/en/news/1259/press-releases/solithor-achieves-key-energy-density-milestone-while-further-validating-alternative-pathway-to-manufacture-scalable-solid-state-batteries) |
| 6 | [Solid-State Batteries 2026: How the Technology Is Finally Reaching Commercial Use](https://to7motor.com/solid-state-batteries-2026-commercial-reality) |
| 7 | [High C-Rate or High Energy Density? Robot Battery Insights](https://www.grepow.com/blog/high-c-rate-vs-high-energy-density-robot-battery-insights-wrc-2026.html) |
| 8 | [NVIDIA Jetson Thor](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/) |
| 9 | [Jetson module comparison, Orin to AGX Thor](https://www.forecr.io/blogs/embedded-systems/nvidia-jetson-comparison) |
| 10 | [An EtherCAT-Based Real-Time Control System Architecture for Humanoid Robots](https://mediatum.ub.tum.de/doc/1394924/0185778354196.pdf) |
| 11 | [CAN vs EtherCAT vs RS-485 vs UART for robot motors and actuators](https://openelab.io/blogs/learn/can-vs-ethercat-vs-rs-485-vs-uart-for-robot-motors-and-actuators) |

Joint torque requirements used by the sizing script: ankle peak 1.4 Nm/kg at push-off and 2.5–3.5 W/kg push-off power from normative gait data; hip 100–150 Nm peak for a 70 kg humanoid during stair climbing and squat rise, scaled by mass — a figure attributed here to [12][13], which on re-reading neither gives (§6d): it stands as an assumption, above the 1.3 Nm/kg a walking human's hip reaches [30]. Knee was assumed equal to hip pitch; on 2026-11-21 that figure was checked against published gait data (D-1) and stands for the declared tasks — walking, stairs, rising from a seat — with what it does not cover stated in [§6c](#6c-knee-torque--d-1-2026-11-21) [27][28].

| # | Source |
|---|---|
| 12 | [Human-Level Actuation for Humanoids](https://arxiv.org/html/2511.06796) |
| 13 | [Selection guide for humanoid robot knee and hip joint motors](https://www.cubemars.com/how-to-choose-hip-and-knee-joint-motors-for-humanoid-robots.html) |
| 14 | Pan F., Cheng J., Kong C., Wang W., Lu S., [Sex-specific characteristics of the trunk muscle behaviors in an asymptomatic adult cohort](https://doi.org/10.1186/s40001-025-02742-w), *European Journal of Medical Research* 30:471, 2025 — open access, CC BY-NC-ND 4.0; not vendored |
| 15 | [A 3-DOF coupled tendon-driven humanoid waist](https://www.tandfonline.com/doi/abs/10.1080/01691864.2023.2289134), *Advanced Robotics* 37(23), 2023 |
| 16 | [Unitree G1 description, `g1_29dof.urdf`](https://github.com/unitreerobotics/unitree_ros/tree/master/robots/g1_description) — joint `<limit effort>` values read on 2026-09-26 |
| 17 | [The effects of lifting speed on the peak external forward bending, lateral bending, and twisting spine moments](https://www.tandfonline.com/doi/abs/10.1080/001401399185838), *Ergonomics* 42(1) |
| 19 | Wang Y., Chen P., Togo S., Yokoi H., Jiang Y., [A novel gravity compensation mechanism for orthogonal DoFs with coupled springs](https://doi.org/10.1016/j.mechmachtheory.2025.106220), *Mechanism and Machine Theory* 216:106220, 2025 — open access, CC BY-NC 4.0; not vendored. Table 1 restates the waist of [15]; §3.1 reports the wire-slack accuracy loss under load |
| 18 | Ali A. R., Abdullah H. S., [Development of a compliant spine mechanism for enhanced humanoid robotics locomotion](https://doi.org/10.1038/s41598-025-32165-w), *Scientific Reports* 15:44646, 2025 — open access, CC BY 4.0; copy in [`sources/`](sources/ali-2025-flexinoid-tensegrity-spine-sci-rep-15-44646.pdf) |
| 20 | MIT course notes, *Electric Machines: Electromagnetic Forces* — the shear-stress range and torque ∝ rotor volume × shear stress; quoted from search excerpts, the [copy found](https://www.scribd.com/document/62980862/MIT-Electric-Machines) was not readable from this environment |
| 21 | Zhu A., Tanaka Y., Rafeedi F., Hong D., [Cycloidal Quasi-Direct Drive Actuator Designs with Learning-based Torque Estimation for Legged Robotics](https://arxiv.org/abs/2410.16591), arXiv:2410.16591, 2024 — torque density up to 64.2 Nm/kg, 37.5 Nm continuous, 89.9 Nm peak; figures from the abstract as excerpted by search, the page not readable from this environment |
| 23 | CubeMars, *AK Series Product Manual V3.2.0 for AK 3.0 Robotic Actuator*, 2026-01-17 — §4.2 motor parameter table (KV, torque coefficient, speed and torque ranges), fault codes, CAN protocol; copyrighted, not vendored |
| 24 | CubeMars, *AK70-4820-2D-A3 Driver Manual V1.0.0*, 2026-04-29 — §1.1 driver specifications; copyrighted, not vendored |
| 25 | CubeMars, *AKH70-16 V1.0 KV41 Hollow Shaft Planetary Actuator 2D Drawing*, 2026-05-19 — proprietary, not vendored |
| 26 | [CubeMars AKH70-48 V1.0 KV41 hollow-shaft planetary actuator](https://www.cubemars.com/product/akh70-48-v-1-0-kv41-hollow-shaft-planetary-actuator.html) — 222 Nm peak, 74 Nm rated, 1396 g, 159 Nm/kg, 48:1 three-stage; from search excerpts of the page and reseller listings, the page not readable from this environment |
| 22 | [CubeMars AKH70-16 V1.0 KV41 hollow-shaft planetary actuator](https://www.cubemars.com/product/akh70-16-v-1-0-kv41-hollow-shaft-planetary-actuator.html) — Φ90 × 60.5 mm, 879 g, 7 mm bore, 26 Nm rated, **78 Nm peak**, 105 rpm no-load, 16:1, dual 21-bit encoders; from the specification summary of the product page as read by the author on 2026-09-26, the page itself not readable from this environment. Search excerpts and reseller listings quote 85 Nm peak; the 78 Nm figure is the one consistent with 879 g and 88.74 Nm/kg |
| 27 | Zhang L., Liu G., Han B., Wang Z., Yan Y., Ma J., Wei P., [Knee Joint Biomechanics in Physiological Conditions and How Pathologies Can Affect It: A Systematic Review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7160724/), *Applied Bionics and Biomechanics* 2020:7451683 — knee moment tables for walking, running, stairs and sit-to-stand |
| 28 | Šarabon N., Kozinc Ž., Perman M., [Establishing Reference Values for Isometric Knee Extension and Flexion Strength](https://doi.org/10.3389/fphys.2021.767941), *Frontiers in Physiology*, 2021 — meta-analysis, 411 studies, 13,893 participants |
| 29 | Banky M., Clark R.A., Mentiplay B.F., Olver J.H., Williams G., [Clinical spasticity assessment using the Modified Tardieu Scale does not reflect joint angular velocity or range of motion during walking](https://doi.org/10.2340/16501977-2777), *Journal of Rehabilitation Medicine* 53(1):jrm00137, 2021 — Table II, normative peak joint angular velocities by walking speed from Mentiplay et al., [Lower limb angular velocity during walking at various speeds](https://doi.org/10.1016/j.gaitpost.2018.06.162), *Gait & Posture*, 2018 |
| 30 | Yu S., Huang T.-H., Yang X., et al., [Quasi-Direct Drive Actuation for a Lightweight Hip Exoskeleton with High Backdrivability and High Bandwidth](https://arxiv.org/abs/2004.00467), 2020 — §I, hip peak torque and speed for a 75 kg human at 1.6 m/s, citing its reference [27] |
| 31 | Huang X., Dong J., Zhao H., [Task-Oriented Co-Design and Optimization of Geared Actuators for Robotic Applications](https://arxiv.org/abs/2609.22795), 2026 — §II-A, knee and hip-pitch torque–speed points of a simulated Unitree G1; a robot, not a human |
| 32 | [Dynamic Robot Joint Actuator Comparison](https://zj-motor.github.io/dynamic-robot-joint-actuators/), open dataset, [repository](https://github.com/zj-motor/dynamic-robot-joint-actuators) at commit b568703 (2026-08-04) — 565 variants with copies of manufacturers' datasheets; secondary, used to find candidates, not as their figures' source |
| 33 | CubeMars product datasheet, AKE90-8 page — the copy in [32], `datasheets/25_酷德Cubemars.pdf` |
| 34 | MyActuator, XV4 planetary module datasheet, 2026-04-16, RMD-X12-P20-320 table — the copy in [32], `datasheets/12_脉塔_XV4行星模组_260416.pdf` |
| 35 | ENCOS (Nanjing), motor data manual V3.13, §7 EC-A10020-P2-24, §8 EC-A10020-P1-12, the tables of measured data of every module (§6o) and p. 123, the EtherCAT to CAN module — the copy in [32], `datasheets/20_因克斯_ENCOS电机数据手册_V3.13.pdf` |
| 36 | PHYBOT, PhyArc series parameter sheet — the copy in [32], `datasheets/5_动易_PhyArc模组.png` |
| 37 | MyActuator, CEM cycloidal module datasheet, 2025-09-28 — the copy in [32], `datasheets/12_脉塔_CEM摆线模组_250928.pdf` |
| 38 | LimX Dynamics, Oli (HU_D04): [humanoid-description](https://github.com/limxdynamics/humanoid-description) at 4c0a3c7, [humanoid-rl-deploy-python](https://github.com/limxdynamics/humanoid-rl-deploy-python) at 592e6f0, [humanoid-rl-isaaclab](https://github.com/limxdynamics/humanoid-rl-isaaclab) at b5e8323 — Apache-2.0; model, published walking policy, training configuration; simulated here, not vendored |
| 39 | Schache A.G., Blanch P.D., Dorn T.W., Brown N.A.T., Rosemond D., Pandy M.G., [Effect of running speed on lower limb joint kinetics](https://doi.org/10.1249/MSS.0b013e3182084929), *Medicine & Science in Sports & Exercise* 43(7):1260–1271, 2011 — Table 1; copyrighted, not vendored |
| 40 | Pijnappels M., Bobbert M.F., van Dieën J.H., [Contribution of the support limb in control of angular momentum after tripping](https://doi.org/10.1016/j.jbiomech.2004.02.038), *Journal of Biomechanics* 37:1811–1818, 2004 — Table 1; not vendored |
| 41 | Fukuchi R.K., Fukuchi C.A., Duarte M., [A public dataset of running biomechanics and the effects of running speed on lower extremity kinematics and kinetics](https://doi.org/10.7717/peerj.3298), *PeerJ* 5:e3298, 2017; data [10.6084/m9.figshare.4543435](https://doi.org/10.6084/m9.figshare.4543435), version 5, CC BY 4.0 — processed and force files, checked against their MD5; not vendored |
| 42 | Fukuchi C.A., Fukuchi R.K., Duarte M., [A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals](https://doi.org/10.7717/peerj.4640), *PeerJ* 6:e4640, 2018 (read in full through Europe PMC, PMC5922232); data [10.6084/m9.figshare.5722711](https://doi.org/10.6084/m9.figshare.5722711) v6, CC BY 4.0: treadmill T01–T08 at 40–145% of self-selected speed; processed knt files, moments in Nm/kg, Cardan Z–X–Y (the authors' Visual3D pipeline `wbdsOvergroundDA.v3s` and script `wbdsExploratoryDA.m`) |
| 43 | Unitree Robotics, product pages: [H2](https://www.unitree.com/H2) — about 70 kg with battery, 15 Ah (0.972 kWh), maximum 75.6 V, battery life "About 3h"; [G1](https://www.unitree.com/g1) — about 35 kg, 13 string lithium battery, 9000 mAh, battery life "About 2h" — read on 2026-11-24; neither states the conditions. The 3.6 V a cell in §6m is an assumption |
| 44 | Ewert Energy Systems, [Orion Jr 2 specifications](https://www.orionbms.com/downloads/documents/orionjr2_specifications.pdf), read on 2026-11-24; [wiring manual](https://www.orionbms.com/manuals/pdf/jr2_wiring_manual.pdf), read on 2026-12-24 |
| 45 | Ewert Energy Systems, [Interfacing with Delta-Q IC Series Chargers](https://www.orionbms.com/?p=2825), read on 2026-12-24 |
| 46 | Altran Magnetics, [ALEV100 datasheet](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf), rev. K, 2025-02-05 |
| 47 | XP Power, [QSB300 datasheet](https://www.xppower.com/storage/portals/0/pdfs/SF_QSB300.pdf), read on 2026-12-24 |
| 48 | Texas Instruments, [TPSM365R3 datasheet](https://www.ti.com/lit/ds/symlink/tpsm365r3.pdf), read on 2026-12-24 |
| 49 | Delta-Q Technologies, [IC650 specification sheet](https://fullriverbattery.b-cdn.net/wp-content/uploads/deltaq-ic650-english.pdf), document 720-0011, 2015-11-24, a seller's copy |
| 50 | Rosenberger, [C003-B1](https://products.rosenberger.com/_ocassets/db/C003-B1-XXX-Y_DB.pdf) and [C003-03](https://products.rosenberger.com/_ocassets/db/C003-03-XXX-Y_DB.pdf) datasheets, read on 2026-12-24 |
| 51 | Teltonika Networks, [RUTC50](https://www.teltonika-networks.com/products/routers/rutc50), datasheet v1.33, 2026-03-02 |
| 52 | AAEON, [UP Squared Pro 7000 datasheet](https://up-board.org/images/UP-Squared-Pro-7000/UP-Squared-Pro-7000-datasheet.pdf), 2024-12-31 |
| 53 | Raytac, [AN54LQ and AN54LV series](https://www.raytac.com/product/ins.php?index_id=160), read on 2026-12-24; the module's size as excerpted by search |
| 54 | Nordic Semiconductor, [nRF54L15](https://www.nordicsemi.com/products/nrf54l15) and [KMU keys](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/kmu_guides/kmu_psa_crypto_api_prog_model.html), read as search excerpts on 2026-12-24: the pages refuse automated reading |
| 55 | Morgan et al., [AthenaZero: a low-inertia, bimanual robot for dynamic manipulation](https://arxiv.org/abs/2609.19194), 2026 |
| 56 | Shi et al., [Minimalist Compliance Control](https://www.roboticsproceedings.org/rss22/p123.pdf), RSS 2026 |
| 57 | Sanyo Denki, [San Ace 80, 9GA0824P4G001](https://products.sanyodenki.com/en/sanace/dc/dc-fan/9GA0824P4G001/), as read 2026-12-25: 21.6–26.4 V, 5.04 W, 1.91 m³/min = 67.4 CFM free, 150 Pa at no flow, 45 dB(A) at 1 m, 110 g, 60,000 h at 60 °C, −20 to +70 °C, speed by PWM |
| 58 | Sanyo Denki, *DC fan, 80 × 80 × 25 mm, San Ace 80 9GA type*, catalogue pages, [as kept by CERN](https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20%28converters%29/9GA0824P4J001-24VDC%20Axial%20Fan%2080x25-Sanyo%20Denki.pdf): pressure against flow, a graph for each model |
| 59 | Orion BMS, [*Selecting the right current sensor*](https://www.orionbms.com/manuals/pdf/selecting_current_sensor.pdf); the 200 A sensor for the Jr 2 [at a dealer](https://evolveelectrics.com/products/orion-02-bms-current-sensor), read as a search excerpt on 2026-12-25; its number, CS134200, in the maker's [*Orion Jr. 2 purchasing guide*](https://www.orionbms.com/manuals/pdf/jr2_purchasing_guide.pdf) |
| 60 | Texas Instruments, [TPS274160 datasheet](https://www.ti.com/lit/ds/symlink/tps274160.pdf); Omron G5NB-1A-E DC24, 8.3 mA at 24 V and 5 A at 30 V DC, by [a distributor's table](https://www.datasheets.com/omron/g5nb-1a-e-dc24), read as a search excerpt on 2026-12-25 |
| 61 | Mean Well, [NGE12 datasheet](https://www.meanwell.com/Upload/PDF/NGE12/NGE12-SPEC.PDF) |
| 62 | Fraunhofer IIS, [RFicient FH101RF factsheet](https://iis.fraunhofer.de/content/dam/iis/de/doc/sse/factsheets/factsheet-rficient-fh101rf.pdf): 433, 868/915 MHz and 2.4 GHz, under 3.5 µA, typically −75 dBm. Nordic states −96 dBm and 3.4 mA in reception for the beacon's nRF54L15 [54] |
| 63 | ODrive Community, [DC bus capacitance of the ODrive S1](https://discourse.odriverobotics.com/t/dc-bus-dc-link-capacitance-value-for-odrive-s1-needed-for-external-precharge-design/14449): a forum answer, not a data sheet, read as a search excerpt on 2026-12-25 |
| 64 | Taoglas, [FXUB85 datasheet](https://www.taoglas.com/datasheets/FXUB85.07.0150C.pdf), of the version with a 150 mm cable; the 500 mm one with SMA at [a seller](https://5gstore.com/product/21039_pylon_fxub85_600mhz-8ghz_flexible_pcb_antenna_500mm_137_micro_coax_black_smam.html), read on 2026-12-25 |
| 65 | Taoglas, [FXP523 datasheet](https://www.taoglas.com/datasheets/FXP523.A.07.A.001.pdf); Data Alliance, [U.FL to RP-SMA adapter](https://data-alliance.net/u-fl-male-to-rp-sma-male-right-angle-or-straight-1-inch-2-in-3-in-cable-adapter), read on 2026-12-25 |
| 66 | Teltonika Networks community, [RUTX50 antenna port](https://community.teltonika.lt/t/rutx50-antenna-port/7500): a forum answer, not a data sheet, read on 2026-12-25 |
| 67 | Ewert Energy Systems, [Strings, Parallel Cells, and Parallel Strings](https://www.orionbms.com/manuals/pdf/parallel_strings.pdf), read on 2026-12-25 |
| 68 | Enepaq, [Tiny BMS s516 datasheet](https://media.digikey.com/pdf/Data%20Sheets/UAB%20Enepaq/TinyBMSv2.1-30A.pdf), revision B, 2022-03-24 |
| 69 | Littelfuse, [JLLN series, Class T](https://littelfuse.com/products/fuses/industrial-power-fuses/class-t-fuses/jlln/jlln060.aspx), read as search excerpts on 2026-12-25 |
| 70 | igus, [chainflex catalogue, US edition, 2022](https://blog.igus.ca/wp-content/uploads/2024/04/US_CF2022_catalogue_US-size_screen.pdf): CF9, CF98 and CFBUS-LB, and its table of load-carrying capacity |
| 71 | DAMIAO (达妙), joint motor selection manual, 2025-06-30, p. 11, DM-J4340-2EC, 48 V — the copy in [32], `datasheets/4_达妙_关节电机_20250630.pdf` |
| 72 | Dyden, [Robotic cable RM205](https://en.dyden.co.jp/products/robotic-cable-rm205/), read on 2026-12-25 and 26 |
| 73 | LEM, [DHAB S/134 datasheet](https://www.lem.com/sites/default/files/products_datasheets/dhab_s_134.pdf): Hall effect, two ranges, the second ±200 A; 82 g; outline drawing |
| 74 | Mersen, [M-fuse MF 100VDC datasheet](https://us.mersen.com/sites/default/files/medias/PIM/files/DS-m-fuse-MF-100VDC-EN.pdf), DS-DCBMMF100-10-0325, read on 2026-12-26: series MF-B, ratings, least breaking currents, melting curves, warmth, outline |
| 75 | Cooper Bussmann, [high speed fuse application guide](https://assets.rs-online.com/v1699465952/Datasheets/e65cd74a1cb0b4c6feef03f134fb0206.pdf), read on 2026-12-26: overloads longer than 1 s up to 80, 70 or 60% of the melting current at that time, for less than once a month, less than twice a week, several times a day; under 1 s up to 70 and 60%, for the first two |
| 76 | Lapp, [ÖLFLEX HEAT 180 SiF](https://products.lappgroup.com/online-catalogue/power-and-control-cables/expanded-ambient-temperatures/silicone-single-cores/oelflex-heat-180-sif.html?format=pdf), read on 2026-12-26: 10 mm², 6.6 mm, −50 to 180 °C, 300/500 V; bends to 6 diameters fixed, 3 for one bend at the core's end |
| 77 | Mersen, [MDC08B datasheet](https://us.mersen.com/sites/default/files/medias/PIM/files/DS-MDC08B-DC-Distribution-Fuse-Mersen-EN.pdf) and [outline drawing](https://us.mersen.com/sites/default/files/medias/PIM/files/OUT-1209620.pdf), read on 2026-12-26: ratings, least breaking currents; the body 38 × 22.6 mm |
| 78 | Mersen, [average melting time-current curve CU-1209527](https://us.mersen.com/sites/default/files/medias/PIM/files/CU-1209527.pdf), revision C, 2024-02-23, read off the plot on 2026-12-26 |
| 79 | Ewert Energy Systems, [Orion Jr. 2 operation manual](https://www.orionbms.com/manuals/pdf/jr2_operational_manual.pdf), 2018-08-30: current limits, relay outputs; [*What's new*](https://www.orionbms.com/downloads/documents/jr2_whats_new.pdf): cell voltages to ±5 mV, the pack's voltage added up from them; [*Discharge or charge relay turns off too soon*](https://orionbms.com/?p=2357): the average current; [Orion BMS 2 operation manual](https://www.orionbms.com/manuals/pdf/orionbms2_operational_manual.pdf), 2018-01-09: pulse limits. All read on 2026-12-26 |
| 80 | ENCOS (Nanjing), debugging manual (调试技术手册) V1.19EAP, 2026-06-17, §3.4 supply voltage and plug, §9.3 what can be asked of a module, §10 its answers and faults: a copy in [lolcheng/motor_controller](https://github.com/lolcheng/motor_controller), `encos_ws/docs/vendor`, read on 2026-12-26 |
| 81 | Matek Systems, CAN-L4-BM: a dealer's page, [MyFPV Store](https://www.myfpvstore.com/fpv-electronics/matek-ap_periph-dronecan-digital-power-monitor/), and the maker's [wiring diagram](https://img-meps.mepsking.top/material/1/CAN-L4-BM-Wiring-1.webp) at another, read on 2026-12-26; the maker's own page could not be opened |
| 82 | ArduPilot, AP_Periph, [`battery.cpp`](https://github.com/ArduPilot/ardupilot/blob/master/Tools/AP_Periph/battery.cpp) and `Parameters.cpp`, read on 2026-12-26: one message every 100 ms; the bit rate can be set from 10 to 1000 kbps. The message, [1092.BatteryInfo](https://github.com/dronecan/DSDL/blob/master/uavcan/equipment/power/1092.BatteryInfo.uavcan) |
| 83 | Texas Instruments, [INA239 datasheet](https://www.ti.com/lit/ds/symlink/ina239.pdf), SLYS027A, read on 2026-12-26 |
| 84 | DAMIAO, [DM-J4340-2EC motor manual](https://f.foxtech.com/manual/DM-J4340-2EC.pdf), a dealer's copy, read on 2026-12-26: standard CAN frames at a fixed 1 Mbps, the frames' addresses |
| 85 | Linkerbot, [linker_hand_python_sdk](https://github.com/linkerbotai/linker_hand_python_sdk), at `305209e` of 2025-08-29, `linker_hand_api.py` and `linker_hand_o6_can.py`, read on 2026-12-26: 1 Mbps, addresses, joints, touch |
| 86 | Murata, [MPQ0125V3NBMC datasheet](https://pim.murata.com/asset/pim4/isolatedDCDCconverter/MPQ0125V3NBMC_PDF_ISOLATEDDCDCCONVERTER), A02.D01, read on 2026-12-26: ratings, control pin and command DDh, base plate, outline; price and lead time from [the distributor's page](https://www.digikey.com/en/products/detail/murata-power-solutions-inc/MPQ0125V3NBMC/22603360) |
| 87 | Gaptec, [200QBW4_2.25 datasheet](https://gaptec-electronic.com/datenblaetter/200QBW4_2.25.pdf), rev. 2017-1.0, read on 2026-12-26: ratings, control pin, over-temperature, outline, the versions -BP and -HS |
| 88 | OpenELAB, [Linker Hand O6](https://openelab.io/products/linker-hand-linkerbot-o6-11), the seller's table, saved on 2026-12-24: 24 V ±10%, static current 0.1 A, no-load average 0.4 A, maximum 3 A |
| 89 | Wakefield, [heat sinks for DC/DC converters](https://onlinecomponents.com/productfiles/mf-wf/dc_dc_converter_heat_sinks_50-52.pdf), a dealer's copy of the catalogue's pages, read on 2026-12-26; price and lead time from [the distributor's page](https://www.digikey.com/en/products/detail/wakefield-thermal-solutions/547-45AB/5068178) |
| 90 | WAGO, [2061-601/998-404 data sheet](https://www.wago.com/2061-601_998-404), 2021-12-28, read on 2026-12-26: a push-in terminal block for one core of 1.5 mm², its rated currents |
| 91 | Amass, [LC30 SPEC2](https://www.china-amass.net/uploads/Amass-LC30-SPEC2.pdf), version 2022V1, read on 2026-12-27: the LCB30's current by wire and temperature rise, contact, outline, order codes LCB30PB-M for a board and LCB30-F for a cable |
| 92 | Lapp, sheets of its H05V-K and H07V-K single cores in a dealer's catalogue, [page 207](https://sg.c.misumi-ec.com/book/LAP1_ENG_E01/pdf/0207.pdf) and [page 211](https://my.c.misumi-ec.com/book/LAP1_ENG_E01/pdf/0211.pdf), read on 2026-12-27: least bending radius by EN 50565-1 |
| 93 | Würth Elektronik, [WP-THRBU terminals with a through hole](https://www.we-online.com/en/components/products/WP-THRBU_THROUGH-HOLE), read on 2026-12-27: 74650094R, M4, 10 mm wide, 3.5 high, eight pins; its current, 85 A, only on dealers' pages |
| 94 | Advanced Thermal Solutions, [table of heat sinks for NVIDIA Jetson Thor](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8458/ATS-NVA-3752-C2-R0-Datasheet.pdf), in the data sheet of ATS-NVA-3752-C2-R0 at a distributor, read on 2026-12-27: sizes, masses, power, noise |
| 95 | Advanced Thermal Solutions, [ATS-NVP-3739-C1-R0 data sheet](https://www.qats.com/DataSheet/ATS-NVP-3739-C1-R0), thermal resistance against air speed, as a search excerpted it on 2026-12-27; the site refused to be read |
| 96 | Omron, [G9EJ-1-E data sheet](https://www.hobbielektronika.hu/forum/getfile.php?id=416308), J195-E1-06, at a third party, read on 2026-12-27: coil, contacts, polarity, capacitor load, shock, outline; the maker's own page refused to be read |
| 97 | Littelfuse, [MINI blade fuse rated 58 V](https://static.chipdip.ru/lib/602/DOC012602646.pdf), series 0997, at a distributor, read on 2026-12-27: ratings, breaking capacity, melting times, outline |
| 98 | Omron, [G5PZ-X data sheet](https://static.chipdip.ru/lib/907/DOC042907643.pdf), K339-E1-04, at a distributor, read on 2026-12-27 |
| 99 | Keystone, [catalogue page 42](https://www.keyelco.com/userAssets/file/M65p42.pdf), read on 2026-12-27: holder 3568 for mini blade fuses |
| 100 | Littelfuse, [154 series OMNI-BLOK](https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20%28converters%29/0154500DRT_Fuse_%28Littelfuse%29.pdf), revised 2020-09-16, a copy at CERN, read on 2026-12-27: ratings, outline |
| 101 | X-CON, [catalogue of polymer capacitors](https://static.chipdip.ru/lib/925/DOC012925292.pdf), series ULR, at a distributor, read on 2026-12-27 |
| 102 | Klauke, [general catalogue](https://astat.pl/katalogi/KLAUKE-Katalog_ogolny.pdf), at a distributor, read on 2026-12-27: outlines of its copper tube lugs for fine-stranded wire, 0.75 to 6 mm², and of the standard and the 90° type, 6 to 35 mm² |
| 103 | Amass, [XT30PW(2+2)-M specification](https://www.lcsc.com/datasheet/C19268030.pdf), at a distributor, read on 2026-12-27: 15 A, 30 A for a minute under 80 °C, 1.2 mΩ, −20 to 120 °C, 100 matings, outline; with that of the [XT30(2+2)-F](https://www.lcsc.com/datasheet/C19268028.pdf) |
| 104 | JST, [GH connector](https://static.chipdip.ru/lib/522/DOC041522456.pdf), 1.25 mm, at a distributor, read on 2026-12-27: outline, wire AWG 26 to 30 with insulation of 0.76 to 1.0 mm |
