# The Linker Hand O6 in the simulation

The maker's own model of GEMs-v0's hand ([spec 02.6](../../../spec/02-structure-and-motion.md#hands-and-fine-work)), a third party's work and not a GEMs design. It is here so that the simulation runs from this repository alone.

| | |
|---|---|
| From | [linker-bot/linker-sim-assets](https://github.com/linker-bot/linker-sim-assets), folder `hands/o6/`, commit `139eb74` |
| Copyright | 2026 Linkerbot (Beijing) Technology Co., Ltd. |
| Licence | Apache-2.0: [`LICENSE`](LICENSE), and the maker's [`NOTICE`](NOTICE), whose camera meshes are not among these files |
| Taken as it is | `meshes/`, the 26 collision hulls; `motor.yaml` |
| Changed | `o6_left.xml`, `o6_right.xml`: the visual meshes, their texture and their materials left out, 18 MB; the paths of the hulls follow |

What GEMs sets differently when it loads them — friction, the hand's weight, how hard it closes — is in [`hands.py`](../hands.py), and why is on the [simulation's page](../README.md#how-it-holds-things).
