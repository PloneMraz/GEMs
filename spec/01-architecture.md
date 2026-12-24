# 01 — Architecture

## The invariant pillar: the controller is off the body

The operating intelligence — the **Main Controller** — sits **entirely off the body**, on an **IPC** (industrial PC) at the control station (Plone, 2026-11-05). It holds the memory, the world model and the accumulated experience, and it decides. It is an agent in its own right, connected to networks directly and acting in the digital world as well as through bodies, and it runs by DIL.

A GEMs **unit** is the Main Controller's sensors and effectors in the physical world. It runs by RSIL, which carries what physical data needs; it holds no mind and decides nothing. A connected unit declares itself to the Main Controller's host as a set of sensor and effector channels with an identity of its own — GEMs01, GEMs02 — as a left hand and a right hand, a thumb and a forefinger, are each one. DIL and RSIL share one relational structure, so the Main Controller runs them as one loop, not two.

On each unit, four tiers execute and none decides:

| Tier | What it does |
|---|---|
| **Real-time Control Layer** | The whole-body loops the link is too slow to close: state estimation, balance at ≥ 500 Hz, reflex within 10 ms, the safe-state supervisor. It executes the setpoints it is given. Runs on the real-time computer, under Linux with a real-time kernel (D-3) |
| **MCU** | The per-device loops: each joint's current and position, battery management, the secure element, the beacon |
| **DAQ** | Data acquisition: sensor front-ends, capture and timestamping at source, feature extraction and compression |
| **OBC** | The on-board computer: the kernel for a link to the IPC that lags or is lost. It holds the reflexes and field the Main Controller loads into it, and chooses only among them ([07.5](07-firmware-and-software.md#75-link-loss-and-the-obc)) |

**One source of commands at a time.** While the IPC is online the OBC stands by: powered, receiving what the Main Controller loads, with no command authority. It takes command on one of two triggers — the unit misses the IPC's heartbeat for longer than a threshold, or the Main Controller, judging the link too slow, hands command to it — and gives it back only when the Main Controller takes it back. The Real-time Control Layer runs throughout; only the source of its setpoints changes.

**What a unit holds is not the record.** A unit holds three things (RSIL §8; [binding §2.10](../software/RSIL-in-GEMs.md#210-three-things-a-unit-holds--rsil-8)): the **cache** — the reflexes and the field the Main Controller loads into it, which the unit never writes; the **record buffer** — every record its Real-time Control Layer, MCUs and DAQ make, chained and signed by the unit's own root of trust, kept until the Main Controller has appended it and said so; and its **working state** — the windows its sensors and estimators run on. Its calibration is configuration, fixed or loaded, not experience. Without these the Main Controller could neither read the unit nor drive it. The experience store — its `[data]` and its `[event]` log, the world model, what was learned through every unit — is the Main Controller's and stays with it. Replacing a unit is replacing a hand: the hand's own sense of where it is goes with it; the one who uses it does not change.

The link carries **processed data, not raw data**. The numbers ask for it, and [05.4](05-sensing.md#54-aggregate-rate-against-the-link) shows where.

### What follows

| | Consequence |
|---|---|
| (a) | The control station is on the site's own network, one radio hop from the body; the mobile network stands in for it when the hop is lost ([Link](#link)). A direct radio link of kilometres is [GEMs-v1](../versions/v1/README.md#what-is-raised)'s |
| (b) | The uplink is a vital organ. The OBC is mandatory for when it lags or fails |
| (c) | A unit is replaceable, and replacing one loses no memory. What goes with it is its own state and whatever of its record is not yet synchronised; the more processing sits on the unit, the more of that there is. How much processing sits there is `⟦CTRL⟧`, within the two hard ends of [05.6](05-sensing.md#56-the-on-body--off-body-compute-split) |
| (d) | Several units may run against one Main Controller, as limbs of one body. Which units run, and when one takes over from another, is the Main Controller's decision: `⟦CTRL⟧` |

> The trade in (c) is the Main Controller's because it cannot be settled here: how much unit state is acceptable to lose is a judgement about what the units are being used for.

## Application frame

The body is a general-purpose one for a single operator, working **indoors, in ordinary social environments**, for the purpose of acquiring physical experience. GEMs-v0 serves three kinds of it, at a basic level (Plone, 2026-12-24):

| Experience | What GEMs-v0 does | Not in this version |
|---|---|---|
| **Moving** | Stands, walks, squats, kneels, rises, keeps its balance, falls safely ([02.6](02-structure-and-motion.md#motion-envelope)) | Running, jumping |
| **Interacting** | Sees, hears, speaks; touches with its hands and feels itself pushed; is safe to touch ([05](05-sensing.md), [04.8](04-shell.md#48-ventilation-and-surface-temperature)) | Skin over the body, a moving face, smell, taste, radio sensing |
| **Basic activities** | Grasps, carries up to 6 kg in one hand and 12 kg in two, reads, writes ([02.6](02-structure-and-motion.md#hands-and-fine-work)) | Heavier loads, industrial force |

**Protection** is against its own falls and everyday knocks. Blades, bullets, fire, rain and water are outside it. Lifting, carrying or dragging a person is outside every version so far declared.

**"As human as possible" means sensory bandwidth, not appearance**, and it is the direction of the versions, not a claim of this one. The groups of capability the later versions work through — sensing at or above human, harsh environments, durability — are in [GEMs-v1](../versions/v1/README.md#application-frame).

## Architectural baseline

| Property | Choice | Maturity |
|---|---|---|
| Terminal body, intelligence wholly remote | Main Controller on an IPC on the site's network, reached by Wi-Fi | **TM** |
| Replaceable unit | Continuous synchronisation with real latency | **TM** |
| Fully solid-state | All-electric, no hydraulics | **TM** |
| Humanoid, ~1650 mm | Real humanoids of this size exist | **TM** |

## Link

| Property | Envelope | Maturity |
|---|---|---|
| Uplink | Wi-Fi 6 to an access point of the site, through one bought router in the body (Plone, 2026-12-24, plan D-16). The radio's best is 2.4 Gbps at 5 GHz; the router's network ports are gigabit, so the link carries at most **~1 Gbps**, and less wherever the radio gives less | **TM** |
| Latency tolerance | An operator adapts below **~170 ms** and can manage up to **~300 ms** | **TM** |
| Fallback | 5G, in the same router: at best 0.55–0.9 Gbps up, on a real network less. It takes over by itself when the Wi-Fi is lost | **TM** |
| Security | End-to-end encryption and authentication | **TM** |

> **This is the architectural gate.** GEMs-v0's raw stream, 4.2 Gbps, is four times what the link carries at its best — see [05.4](05-sensing.md#54-aggregate-rate-against-the-link). That is why each unit carries a DAQ: the unit extracts and compresses first, and the link carries what has already been processed to the Main Controller.

**Why not 60 GHz.** Until 2026-12-24 this version named a 60 GHz link of 8 Gbps. No module on sale was found that gives it: the figure published for one on a humanoid is about 500 Mbps up and 100 down ([Peraso, 2026-10-21](https://www.roboticstomorrow.com/news/2026/10/21/peraso-demonstrates-60-ghz-wireless-connectivity-for-humanoid-robots/27276/)). It moves to [GEMs-v1](../versions/v1/README.md#what-is-raised), with the satellite link, which needs open sky.

**What is not known.** The router's maker states the radio's rate, not what it carries inside a building, nor its delay. Both are to be measured on the site ([09](09-open-constants.md)).
