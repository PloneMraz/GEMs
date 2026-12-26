# The Linker Hand O6, to look at

The shape of GEMs-v0's hand ([spec 02.6](../../../../spec/02-structure-and-motion.md#hands-and-fine-work)) for [`gems-frame.urdf`](../../README.md#two-looks-without-the-shell-and-with-it), a third party's work and not a GEMs design.

| | |
|---|---|
| From | [linker-bot/linker-sim-assets](https://github.com/linker-bot/linker-sim-assets), folder `hands/o6/meshes/visual/`, commit `139eb74` |
| Copyright | 2026 Linkerbot (Beijing) Technology Co., Ltd. |
| Licence | Apache-2.0: [`LICENSE`](LICENSE), and the maker's [`NOTICE`](NOTICE), whose camera meshes are not among these files |
| Changed | By [`reduce_hand.py`](../../reduce_hand.py): each part split by the colours of the maker's palette, its triangles cut down to about a tenth, written as STL in metres; parts that are the same on several fingers written once. 18 MB became 2 |

Half of the maker's points lie within 0.2 mm of the reduced surface, and 99 of 100 within 0.4 mm on the fingers, 1.5 mm on the thumb and 3 mm on the palm, whose inside is cut down most. That is for looking at; the simulation touches things with the maker's own [collision hulls](../../../simulation/hand/README.md). `parts.json` says which files make up which link.
