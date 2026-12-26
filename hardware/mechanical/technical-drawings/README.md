# Technical drawings

The technical drawings of GEMs-v0, in DXF for any CAD program and as pictures on this page. They are drawn from [the frame's CAD](../frame/README.md), seen square on with the hidden lines left out, and their dimensions are measured on it.

> **A layout on paper, not for manufacture.** They show the parts inside the body, without its cover. Joint modules are drawn as their envelopes; plates, tubes and brackets are illustration.

| Drawing | Contents | DXF | Picture |
|---|---|---|---|
| GEMs-v0-GA-01 | General arrangement: front, left side and back, with the main sizes and the girth of the trunk | [Sheet 1](gems-v0-ga-01.dxf) | [Full size](gems-v0-ga-01.svg) |
| GEMs-v0-GA-02 | Joint axes: where the 31 joints stand, the lengths between them, and how far each one turns | [Sheet 2](gems-v0-ga-02.dxf) | [Full size](gems-v0-ga-02.svg) |

## General arrangement

![GEMs-v0 from the front, from its left and from the back, with its main dimensions](gems-v0-ga-01.svg)

[Open this sheet at full size](gems-v0-ga-01.svg)

The frame stands 1,735 mm high, in a body declared at 1.75 m, and measures 560 mm across the hands with the arms hanging 7° out. Round the trunk, with 5 mm of cover counted, a tape would read 92 cm at the chest, 68 at the fullest of the waist, 49 at its narrowest and 84 at the hips.

## Joint axes

![The axes of GEMs-v0's 31 joints over the front and the left side, with their heights, spacing and ranges](gems-v0-ga-02.svg)

[Open this sheet at full size](gems-v0-ga-02.svg)

Thigh and shank are each 424 mm between axes, the upper arm 265 and the forearm 206. The hip joints stand 180 mm apart and the shoulders 340.

## Reading the files

- One unit is one millimetre, and the body is drawn at full size. The sheet round it is an A1 made four times larger, so printed to fit an A1 it comes out at 1:4.
- Each kind of part has its layer: `MODULES`, `LOCKS`, `BATTERY`, `ELECTRONICS`, `PADS`, `STRUCTURE`, `HARNESS`. The joints' axes are on `AXES` and the dimensions on `DIMENSIONS`, so any of them can be switched off.
- The format is DXF R2010. There is no DWG: the tools used here do not write it.

## Drawn again when the frame changes

[`generate_drawings.py`](generate_drawings.py) makes both sheets and their pictures from `gems-frame.step`, in about a minute. It needs FreeCAD 1.1, numpy, ezdxf and Pillow:

```bash
uv run --no-project --with ezdxf --with numpy --with pillow python hardware/mechanical/technical-drawings/generate_drawings.py          # draw and write
uv run --no-project --with ezdxf --with numpy --with pillow python hardware/mechanical/technical-drawings/generate_drawings.py --check  # draw again and compare, write nothing
```
