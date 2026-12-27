# Bills of materials

The three bills of materials of GEMs-v0, the root [version](../../versions/README.md), in the form hardware teams use. GEMs-v1's are written by the same script into [`versions/v1/bom/`](../../versions/v1/bom/EBOM.md); there, "spec 02" to "spec 05" are [its own chapters](../../versions/v1/README.md#chapters).

- **EBOM** — engineering BOM: the product as designed, a multi-level structure.
- **MBOM** — manufacturing BOM: the same parts regrouped into routings — build operations at work centres — plus the consumables the design never shows.
- **SBOM** — software BOM, in two senses the industry uses side by side: software images carried as virtual part numbers in the EBOM, so a shipped body records what it runs; and a machine-readable component inventory in CycloneDX, for supply-chain security.

**To read them, open [`EBOM.md`](EBOM.md) and [`MBOM.md`](MBOM.md).** The CSV and JSON files are the data; those pages are generated from them.

| File | Contents | Kept by |
|---|---|---|
| [`parts.csv`](parts.csv) | Item master — one row per internal part number, software and consumables included | generated |
| [`ebom.csv`](ebom.csv) | Product structure — parent, find number, child, quantity | generated |
| [`mbom.csv`](mbom.csv) | Routings — assembly, operation, work centre, what each operation consumes | generated |
| [`sbom.cdx.json`](sbom.cdx.json) | Software components, hashes, licences and dependencies, CycloneDX 1.7 | generated |
| [`avl.csv`](avl.csv) | Approved manufacturer list, one for both versions — manufacturer, part number, source, price, date | **by hand** |
| [`EBOM.md`](EBOM.md), [`MBOM.md`](MBOM.md) | Readable views, with mass roll-up and sourcing status | generated |
| [`build_bom.py`](build_bom.py) | Generates all of the above, for both versions, from one definition, and checks them against each other | — |

```bash
python3 hardware/bom/build_bom.py            # regenerate
python3 hardware/bom/build_bom.py --check    # verify only; non-zero on any error
```

Python 3, standard library only. This is work package B of [`plan/`](../../plan/PLAN.md#b--bill-of-materials-and-cost).

---

## Why this shape

A flat list of what the specification names is a requirements list, not a BOM. Industry practice, and the open humanoid projects that publish theirs, converge on a few features, and each one is here for a reason.

| Practice | Here | Why |
|---|---|---|
| **Multi-level, indented structure** with parent–child relations [1][2][3] | Body → assemblies (head, neck, torso, arms, hands, legs, shell, harness) → joint modules and sub-assemblies → components | A change to one sub-assembly touches only its branch, and a part used in several places — a joint module in both arms — is defined once |
| **EBOM distinct from MBOM** [4][5] | This is the EBOM: organised as the product is designed. The MBOM — assembly order, tooling, process steps — follows the CAD | Nothing has been assembled; an MBOM now would be invented |
| **Stable, non-intelligent internal part numbers** [1][6] | `GEM-nnnnn`, revision `A`. Numbers are allocated in blocks for readability only and carry no meaning to be parsed | The internal number is the key everything else references; it must survive a change of supplier |
| **Manufacturer part numbers and alternates in an AVL**, not in the structure [1][6] | `avl.csv`, one row per manufacturer candidate, ranked, `SELECTED` or `CANDIDATE` | Sourcing changes without the design changing |
| **Procurement type, lifecycle, unit of measure** [1] | `make_buy`, `lifecycle`, `uom` | |
| **Manufactured, off-the-shelf and electrical kept apart** [7] | `category`: ASSY, MFG, OTS, PCBA, CABLE, MATL | They are sourced, costed and reviewed differently |
| **Mass per line** [8] | `unit_mass_kg` with its basis, rolled up in `EBOM.md` | On this body, mass is the governing variable: every kilogram costs γ kilograms (spec 02.1) |
| **PCBA BOMs with reference designators, footprint, value, DNP** [9][10] | A board the design makes is a part here; its own BOM comes from its schematic and joins this structure then. By [`CLAUDE.md`](../../CLAUDE.md) §2 the only such board is one that does nothing but connect; two are in the structure today, both GEMs-v0's, the power connection board (`GEM-13180`), whose parts have their places since 2026-12-26, and the monitor connection board (`GEM-13159`); neither's circuit is drawn: every board that performs a function is bought | "Down to each capacitor" lives in those PCBA BOMs, and they cannot exist before the schematics |
| **MBOM derived from the EBOM and validated back against it** [11][12] | Every EBOM line is consumed by exactly one operation of its parent's routing, with the same quantity; the check fails otherwise | An MBOM that drifts from the EBOM builds a different product from the one designed |
| **Consumables, tooling and packaging in the MBOM only** [11][12] | Category `CONS`: threadlocker, thermal interface material, adhesive, cable ties, packaging | They are needed to build the body and are not part of its design |
| **Software as virtual part numbers** | Category `SW`: each firmware image is a child of the board it is programmed into; the edge module's OS and software stack are children of the compute assembly | A body leaves the line with a recorded software configuration, and an update is a revision |
| **SBOM in a standard format** [13][14] | CycloneDX 1.7, validated against the official schema. SPDX (ISO/IEC 5962:2021) is the other accepted format | The EU Cyber Resilience Act requires a machine-readable SBOM for products with digital elements from 11 December 2027 [15]; CISA published updated minimum elements in 2026 [14] |
| **Generated from one source** [8] | Structure generated from the kinematics and the torque table of `hardware/electrical/actuator_sizing.py` | A joint added to the declaration appears in the BOM, or the check fails |

## Columns

**`parts.csv`** — `part_number`, `rev`, `description`, `category`, `make_buy` (MAKE, BUY, or OPEN: nothing on sale meets the requirement, and the gap is left open rather than filled with an in-house design, [`CLAUDE.md`](../../CLAUDE.md) §2), `uom` (EA, SET, M2), `unit_mass_kg` and `mass_basis`, `maturity` (TM or LAB, as in [spec 00](../../spec/00-scope-and-criteria.md)), `design_level` (L0–L5, as in [`plan/`](../../plan/PLAN.md#levels-of-detail)), `lifecycle` (`CONCEPT` until a design is released; `UPG` for a part of an [upgrade](../../versions/upgrades.md) past GEMs-v1, kept in GEMs-v1's item master and placed in no assembly), `spec_ref`, `requirement`, `notes`.

**`ebom.csv`** — `parent`, `find_no` (10, 20, 30… per parent), `child`, `qty`, `qty_basis` (required when `qty` is empty), `ref_des` (for PCBA lines, once they exist), `notes`.

**`avl.csv`** — `part_number`, `rank`, `status`, `manufacturer`, `mpn`, `supplier`, `supplier_pn`, `source_url`, `unit_price`, `currency`, `price_qty` (the order quantity the price is for), `price_date`, `price_url`, `notes`.

## Rules the check enforces

- Every part is used by an assembly, every line points at a part, and the structure has no cycles. A `UPG` part is the exception, and the reverse: it is used by none, since no version reserves a place for it; [GEMs-v1's `EBOM.md`](../../versions/v1/bom/EBOM.md) lists those parts apart.
- An empty quantity carries a basis saying why it is empty.
- A price carries all of its currency, order quantity, date and page. A price that cannot be re-checked is refused.
- A `SELECTED` AVL entry carries a manufacturer, a manufacturer part number and a source.
- A **LAB** part carries no manufacturer part number: none exists to give.
- `make_buy` is MAKE, BUY or OPEN, and a **LAB** part is never MAKE: what cannot be bought is OPEN.
- **One number is one part in every version**: the same description, unit and mass, though each version may require something else of it. A part that a version raises has a number of its own — the knee's module is `GEM-20410` in GEMs-v0 and `GEM-20420` in GEMs-v1. An assembly keeps its number and has each version's contents.
- The module declared at a joint is ranked first in `avl.csv`.
- The generated files match what the generator produces now.

## MBOM

Routings are generated for every assembly and every part that carries software. Leaf parts — machined, composite and bought-in — have no routing here; theirs is fabrication to drawing, and belongs with the drawing.

| Work centre | Covers |
|---|---|
| `WC-EMS` | PCB assembly at an external contract manufacturer, to each board's own PCBA BOM |
| `WC-PROG` | Programming every firmware image GEMs writes and installing the edge module's images; verifying and configuring the manufacturer's image in a bought part |
| `WC-CELL` | Cell stack assembly at an external specialist |
| `WC-HARN` | Harness manufacture, external |
| `WC-JNT` | Joint assembly — the bought actuator module on its adapter, in GEMs-v1 the torque sensor at its output, fasteners |
| `WC-SUB`, `WC-INT` | Sub-assembly and final integration |
| `WC-CAL` | Calibration and end-of-line test: encoder zero offsets and bus addresses, torque against current for each module (GEMs-v0) or torque sensors (GEMs-v1), whole-body kinematics, power states, stand and balance, supported failure state |
| `WC-COM` | Commissioning the audit surface: root-of-trust keys and measured-boot baseline (spec 06.2), physical-fingerprint baselines for attestation tier 2 (spec 06.3) |
| `WC-PACK` | Packaging |

Commissioning is a work centre of its own because the specification makes it one: attestation tier 2 compares a body against the fingerprint taken here, so a body that skips it cannot be attested later.

Consumable quantities are "as consumed" and set by work instructions, which do not exist yet. Cycle times and labour are not estimated.

## SBOM

`sbom.cdx.json` lists the software that exists in this repository: each module with its SHA-256, licence, supplier and the modules it imports, and the Python interpreter they all run on. There are no third-party packages. Its version field is a content hash, so a changed file is a changed version, and the check fails until the SBOM is regenerated. The timestamp is set at generation and is the one field the check ignores.

The firmware images and the edge module's OS image are in the EBOM as virtual parts but **not** in the SBOM, because none of them has been built. They join it when they exist — with the real-time Linux kernel, the EtherCAT master stack and the operating system distribution as the third-party components they will bring, each with its licence to be checked against this repository's.

## Where it stands

The summary at the top of each `EBOM.md` is the current count. At the time of writing:

| | GEMs-v0 | GEMs-v1 |
|---|---|---|
| Part numbers | 249 | 238 |
| of them software images, consumables | 7, 5 | 10, 6 |
| Left open; on the upgrade path | 0; 0 | 2; 9 |
| Operations, routings | 392, 58 | 390, 59 |
| Parts with candidates only | 41 | 35 |
| Mass from known figures | 48.8 of 77.9 kg | 57.9 of 102.3 kg |

In both, the Jetson T5000 module is selected and the price of the AKH70-16, on eight candidate lines, is verified. GEMs-v0 adds its hand, the Linker Hand O6, selected and priced on 2026-12-24, and its sensors, selected the same day: two of the seven kinds priced, the two cameras (plan D-12). Its computers followed the same day (plan D-3, D-13), of which the OBC's module has a verified price, and its power parts (plan D-14), of which the contactor, the 12 V converter and the 5 V regulator have one; its router and its beacon radio (plan D-16, D-7) have none, but the router's mobile antennas and the adapters of its Wi-Fi ones have, since 2026-12-25; nor have its fans, threadlocker, thermal pad and cable ties (plan D-18), its cover's plastic and its last power parts (plan D-19); of the leg's bearings, rods and rod ends, the stop request button, the foam, the protectors, the filter and the heat-shrink (plan D-20) one has, the ring of hip pitch. The rest is blank rather than guessed.

The notes in `avl.csv` on what a joint needs were mostly written for GEMs-v1; where a row is GEMs-v0's own, its note says so. The file is one for both versions, so a part chosen for GEMs-v0 reads as selected in GEMs-v1's `EBOM.md` as well, although it was not weighed there.

Prices were looked for on 2026-09-26. Most supplier pages were unreachable from the environment this was written in, so the AVL rests on search results and on the pages that could be read, and each entry's notes say which. The candidates for the boards bought instead of designed were looked for on 2026-11-05, from search excerpts; no price among them is recorded as verified.

## The fixed mass, bottom-up (2026-11-23)

**GEMs-v0** holds 15 kg of fixed mass and **GEMs-v1** 20. The count below was made for GEMs-v1. Its parts with a figure that GEMs-v0 also has — with GEMs-v0's own sensors (0.61 kg: depth camera 0.164, reading camera 0.007, loudspeaker 0.045, inertial unit 0.009, two force sensors in the feet 0.38) and computers (0.42 kg: carrier 0.136, real-time computer 0.20, five bridges 0.075, log storage 0.009), its router (0.45 kg, without antennas) in place of the cameras and the LiDAR, its own hands at 0.74 kg the pair, its own fans (0.99 kg, nine of 0.110) and its own power parts (0.53 kg: contactor 0.19, two relays 0.09, two converters 0.228, 5 V regulator 0.002, charging inlet 0.015) in place of the converter, the edge module's heat sink (0.17 kg), its air guide (0.03), the rack in the pelvis (0.13) and the bracket of the charging relay (0.01) — take about 5.7 kg, GEMs-v0 having no joint torque sensors since 2026-12-24 (plan D-17) and no textile since 2026-12-25 (plan D-21), which leaves about 9.3 kg of the 15 for everything without a figure: the fourteen joint locks, estimated at 2 to 8 kg, the harness, the foam, the slot filters, the ducts, the boards, the enclosure, the BMS's current sensor, the pre-charge resistor, the coils' driver, the fuse and its holder, the converters' heat sinks, the microphones' board, the boards of the force sensors, the cables of the router's antennas (the antennas themselves are 12 g), the OBC, the hands' mounts and touch sensors, and the fasteners, of which the screws and pins at the joint modules' faces come to about 0.9 kg by our own reckoning. Whether 15 kg is enough is not shown either. The linkages' eight rods, with their ends about 1.45 kg by our own reckoning since 2026-12-25, are neither in that list nor weighed as structure yet: the 0.30 of the body that structure is allowed has to hold them, with the bearings and the brackets. GEMs-v0's module set keeps its 5% margin up to about 23.7 kg of fixed mass at the same endurance, a body of 96.5 kg, so a shortfall there costs mass and not a new set.

GEMs-v1's mass loop holds **20 kg** of fixed mass — compute, sensors, hands, the shell's padding, tactile skin and textile, the harness ([spec 02.5](../../versions/v1/spec/02-structure-and-motion.md#25-mass-envelope): 15–25 kg, `⟦IMPL⟧`). It is an allowance, not a sum. Built up here from the EBOM, part by part, each with one of three bases: a figure the maker or a seller states for the part's rank-1 candidate, which the EBOM carries; a figure for a comparable bought part, where the part has no candidate, kept here and not in the EBOM; or none.

| Part | Qty | kg | Basis |
|---|---|---|---|
| Camera module, 4K (`GEM-11021`) | 2 | 0.05–0.09 | comparable, no candidate: 4K-class GMSL2 modules, 25 g (e-con Systems STURDeCAM84, with lens and enclosure) to 45 g (TechNexion VLS-GM2-AR0821-SL) each |
| Thermal IR camera (`GEM-11030`) | 1 | 0.008–0.059 | comparable: Teledyne FLIR Boson 640, from 7.5 g for the core; lensed versions to about 59 g in a reseller's table |
| LiDAR (`GEM-11040`) | 1 | 0.245–0.265 | comparable: Livox Mid-360, 265 g (maker's page); Mid-360L, 245 g |
| Head sensor interface set (`GEM-11100`) | 1 | 0.045 | candidate Connect Tech JCB022, 45 g, datasheet |
| Edge AI module (`GEM-13210`) | 1 | 0.28–0.31 | candidate NVIDIA Jetson T5000: 0.31 kg, a retailer's item weight; 0.28 kg without packaging in an NVIDIA set-up document a reseller hosts; NVIDIA's datasheet DS-11945 states none |
| Battery management system (`GEM-13120`) | 1 | 0.21 | candidate Orion Jr 2, 1–16 cells, 7.6 oz, BMS only, maker's specification (the Orion BMS 2, 1.13 kg, until D-4 put 12 cells in series) |
| DC-DC converter (`GEM-13160`) | one per rail | 0.111 each | candidate Vicor V48B12M250BN3, 110.6 g (distributor listing, the family's weight table); the rail count is `⟦IMPL⟧` (plan E-4), so one is counted |
| Joint torque sensor (`GEM-2xx06`) | 31 | 3.4–6.2 | comparable, no candidate: Hangkai HKVN-70, 110 g at 100 Nm and 120 g at 200 Nm (a reseller's listing); TE Connectivity's custom safety sensor under 200 g at 100 Nm. The knee's 274 Nm and the ankle's 203 Nm lie above that range, the wrists' 20 Nm and the neck's 15 below it; neither end was read |
| Hand assembly (`GEM-14900`, `GEM-15900`) | 2 | 0.94–1.58 | comparable, GEMs-v1's hand not chosen (D-6): Inspire RH56 hands, six actuators, 470 g (RH56H1, tactile) to 790 g (RH56E2), retailers' figures |
| Impact protector set (`GEM-18120`) | 1 | 1.10 | candidate D3O, maker's data sheets: eight Diablo L2 limb protectors and a BP4 L1 back protector, size M (EBOM; spec 04.1). The alternate Ghost L2 makes it 1.26 |
| Outer textile (`GEM-18130`) | 1 | 0.32 | fabric only, 200 g/m² over 1.6 m² (EBOM) |
| Cooling fan (`GEM-18510`) | 7 | 0.90 | candidate Delta FFB0948VH-F00, 128 g each, maker's specification (EBOM; spec 04.8) |
| **Parts with a figure** | | **7.6–11.2** | |

**Parts with no figure:**
- Foam padding at pinch points and over hot modules (`GEM-18110`): Rogers PORON XRD is 0.14–0.40 kg/m² per millimetre; GEMs-v0's, BISCO HT-800 at 3.18 mm, is 1.12 kg/m² (plan D-20). GEMs-v1's thickness and the area padded in both are `⟦IMPL⟧` (plan M-8); the seat's four pads of the same foam, 12.7 mm thick, are 0.023 m² and 0.10 kg (`GEM-18115`); the protectors above now cover where falls land, so this is no longer the whole 1.60 m².
- Tactile skin (`GEM-18140`, 1.55 m²): HexSkin's vendor states no mass. For scale only: a 1.75 mm sheet over 1.55 m² weighs 2.7 kg at a density of 1 g/cm³; its density is not stated either.
- Harness (`GEM-19010`–`19040`): no figure, and no published mass for a humanoid's harness was found. GEMs-v0's cables are sized since 2026-12-25: the loops at its joints weigh 0.6 kg, the rest has no length yet.
- Compute: the SDR and the on-board computer; the carrier board, the real-time computer, the bridges and the storage have GEMs-v0's figures since 2026-12-24, about 0.42 kg, not in the table above. The edge module's cooling, for up to 130 W, is in the ventilation sub-assembly since 2026-11-24 (`GEM-18500`, spec 04.8): one fan of the compute branch is counted there; its heat sink is not. GEMs-v0's is chosen since 2026-12-27, 0.168 kg (`GEM-13211`).
- Power: the pack enclosure, the supercapacitor bank (optional, spec 03.2), the pre-charge and fuse set, the always-on regulator, the DC-DC converters beyond one.
- Head: the microphone array (16), electronic nose, taste analyser, speaker, facial actuator set. Torso: the five communications parts, the cardiac module. Feet: the boards of the force sensors. Twelve fastener sets.

**What it says.** The parts with a figure take 7.6–11.2 kg of the 20 kg allowance, which leaves 8.8–12.4 kg for everything above. That includes the harness, the foam padding, the skin, the slot filters, the ducts and shrouds, and the module fans, none of which has a figure. Whether 20 kg is enough is therefore not shown: neither confirmed nor refuted.

**What the fixed mass does to GEMs-v1's body.** This is the mass loop of spec 02.1, run on the bought modules of spec 02.6, with the modules chosen again at each point by the rule of [electrical §6f](../electrical/README.md#6f-modules-declared-at-the-joint--d-2-2026-11-23), the walking and frontal-plane checks of [§6g](../electrical/README.md#6g-walking-rms-and-the-frontal-plane--d-2-2026-11-23) the static lift of [§6k](../electrical/README.md#6k-static-holds--d-2-2026-11-24) and the 5% margin of [§6m](../electrical/README.md#6m-specific-power-the-cell-and-the-modules-margin--2026-11-24), at 12 W/kg and 395 Wh/kg. Where the loop closes on more than one body, the lightest is given. It is 2 h, 65% armour at 7.5 kg/m², f_str 0.30:

| Fixed mass | Body | Actuators | `f_act` | Pack |
|---|---|---|---|---|
| 7.6 kg, every blank at zero — a floor, not a design | 80.9 kg | 36.3 kg | 0.45 | 1.94 kWh |
| 11.2 kg, every blank at zero | 87.4 kg | 36.9 kg | 0.42 | 2.10 kWh |
| 15 kg, the bottom of spec 02.5's band | 93.4 kg | 36.9 kg | 0.40 | 2.24 kWh |
| **20 kg, the reference point** | **102.3 kg** | 37.6 kg | 0.37 | 2.46 kWh |
| 25 kg, the top of the band | 112.5 kg | 39.1 kg | 0.35 | 2.70 kWh |
| 30 kg | 124.5 kg | 41.8 kg | 0.34 | 2.99 kWh |

Each kilogram of fixed mass costs about 2 kg of body here, in steps as modules change. Above about 20.9 kg of fixed mass the reference set keeps less than the 5% it must, and heavier modules come in; it stops holding outright at 108.8 kg of body, about 24.2 kg of fixed mass. `f_act` is for reference only since 2026-11-24 (spec 02.2). The squat of [§6l](../electrical/README.md#6l-squatting-and-kneeling--d-2-2026-11-24) is checked at the reference point, not in this table. Before walking's RMS entered the check (2026-11-23) the reference point was 98.2 kg, and 107.0 kg at 20 W/kg and 450 Wh/kg until 2026-11-24.

## What building it turned up

**Every board that performs a function is bought** (2026-11-05, [`CLAUDE.md`](../../CLAUDE.md) §2). The structure first carried 27 boards to be designed here, 18 of them joint drive boards, although the actuator module D-2 procures already contains its drive board, the AK70-4820-2D-A3 ([electrical §6b](../electrical/README.md#6b-arm-payload-and-the-two-parts-of-f_act--2026-09-26)). A joint is now the bought module, the torque sensor at its output and the adapter that joins it to the structure; the BMS, the dock charger, the DC-DC converters, the edge module carrier and the real-time computer are bought, and the module's CAN bus reaches the EtherCAT master through a bought bridge. What nothing on sale meets — the tactile skin and its readout, the shell layers and their driver, the taste analyser, the facial actuators — is `OPEN`.

**The actuator density has one motor behind it, at two ratios.** At 16:1 the module peaks at 78 Nm and 10 of the 18 joint types — 17 of the 31 joints — need more. At 48:1 the same motor peaks at 222 Nm and only hip pitch, knee and trunk pitch fall short, by 4–8 Nm, at about a third of the output speed; both are in the AVL, and whether the slower one is fast enough is D-2's question.

**The reducer classes and the actuator family disagree at the wrists and neck.** `hardware/mechanical` §2 assigns harmonic drives to wrists and neck; `hardware/electrical` §2 selects a hollow-shaft planetary module for every joint. The actuator module rows carry the conflict in their notes until D-2 decides. At hips and knees it is gone since 2026-11-22, when §2 allowed cycloidal or planetary there.

**GEMs-v1's shell went from five layers to three** (2026-11-22, [spec 04](../../versions/v1/spec/04-shell.md)). The structure carried an armour panel and four layers that could not be bought — sense-and-heal skin, variable stiffness, a fire layer and electrochromic colour — with 350,000 ordinary-region taxels counted on the 1.8 m² skin area of the 1.75 m body, against the 310,000 of spec 05.2 at 1.6 m². It now carries the baseline, inside out: impact padding, the armour shell moulded as one hybrid laminate of UHMWPE and aramid spike plies, a bought tactile skin and an aramid textile cover; the hands carry bought tactile modules. The LAB layers, the whole-body taxels at the density of spec 05.2, their readout, the shell driver and the two firmware images for them are `UPG`: kept, with their requirements, out of the structure. The separate fire layer is withdrawn; its requirement is now the textile's.

**Ankle and waist have no reducer class.** The mechanical table stops at hip, knee, shoulder, elbow, wrist and neck.

## References

| # | Source |
|---|---|
| 1 | [Cofactr — the definitive guide to bills of materials](https://www.cofactr.com/articles/the-definitive-guide-to-bill-of-materials-boms) |
| 2 | [OpenBOM — product structures, indented BOM, multi-level BOMs](https://www.openbom.com/blog/product-structures-indented-bom-multi-level-boms-and-parent-child-relationships) |
| 3 | [Arena — multi-level BOMs](https://www.arenasolutions.com/resources/articles/multi-level-bom/) |
| 4 | [PTC — eBOM vs mBOM vs sBOM](https://www.ptc.com/en/blogs/plm/ebom-vs-mbom-vs-sbom) |
| 5 | [Duro — EBOM vs MBOM](https://durolabs.co/blog/ebom-vs-mbom/) |
| 6 | [OpenBOM — part numbers and revisions](https://www.openbom.com/blog/bom-management-best-practices-and-use-revisions-in-part-numbers) |
| 7 | [OpenArm](https://github.com/enactic/OpenArm) — BOM split into manufactured, off-the-shelf and electrical; PCBA BOM with designator, footprint, value, manufacturer part, supplier part |
| 8 | [umanoide](https://github.com/AlessioPagliai/umanoide) — humanoid BOM generated by script, with supplier, link, mass and notes per row |
| 9 | [Anzer — electronic design BOM for PCB assembly](https://www.anzer-usa.com/resources/electronic-design-bom/) |
| 10 | [PCBSync — IPC-2588, BOM data in IPC-2581](https://pcbsync.com/ipc-2588/) |
| 11 | [OpenBOM — manufacturing BOM and BOM restructuring](https://www.openbom.com/blog/manufacturing-bill-of-materials-from-bom-restructure-to-supply-chain-intelligence) |
| 12 | [Leo AI — EBOM to MBOM transformation](https://www.getleo.ai/blog/ebom-to-mbom-transformation-handoff) |
| 13 | [CycloneDX 1.7 JSON reference](https://cyclonedx.org/docs/1.7/json/) |
| 14 | [RunSafe — CISA 2026 SBOM minimum elements mapped to CycloneDX and SPDX](https://runsafesecurity.com/blog/sbom-minimum-elements-cyclonedx-spdx/) |
| 15 | [Anchore — EU CRA SBOM requirements](https://anchore.com/sbom/eu-cra/) |
