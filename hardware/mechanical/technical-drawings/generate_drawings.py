#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs-v0's technical drawings, from the frame's CAD: two DXF sheets, and an SVG picture of each.

    uv run --no-project --with ezdxf --with numpy --with pillow python hardware/mechanical/technical-drawings/generate_drawings.py
    ... generate_drawings.py --check        # draw them again, compare the DXF files, write nothing

FreeCAD (1.1) projects the solids of ../frame/gems-frame.step from three sides
with the hidden lines left out: the script runs itself again under FreeCAD's
console executable, once for each side, all at the same time. Every visible line
is then given to the part it belongs to, for its layer; circles and arcs become
circles and arcs again. The dimensions are DXF dimensions, measured on the
drawing; joint positions and ranges come from ../frame/frame.py. Run it again
whenever the frame's STEP file changes, and set DATE.
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STEP = HERE.parent / "frame" / "gems-frame.step"
ENV = "GEMS_DRAWING_VIEW", "GEMS_DRAWING_OUT"
DATE = "2026-12-26"
VIEWS = {"front": (1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0), "left": (0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0), "back": (-1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0)}


def project(name, out):
    """Under FreeCAD: the visible lines of all solids from one side, and every solid's own edges, to know whose each line is."""
    import FreeCAD as App
    import Part
    import TechDraw
    V = App.Vector

    def points(e):
        if e.Curve.TypeId.endswith("Line") or e.Length < 0.2:
            p = [e.valueAt(e.FirstParameter), e.valueAt(e.LastParameter)]
        else:
            p = e.discretize(QuasiDeflection=0.05)
            a, b = p[0], p[-1]
            n = (b - a).Length
            if n > 1e-6 and max(((q - a).cross(b - a)).Length / n for q in p) < 1e-3:       # a circle seen on edge
                p = [a, b]
        return [(round(q.x, 3), round(q.y, 3)) for q in p]

    solids = Part.read(str(STEP)).Solids
    boxes = [[getattr(s.BoundBox, k) for k in ("XMin", "XMax", "YMin", "YMax", "ZMin", "ZMax")] for s in solids]
    turn = App.Placement(App.Matrix(*VIEWS[name], 0, 0, 0, 1))
    for s in solids:
        s.Placement = turn.multiply(s.Placement)
    r = TechDraw.projectEx(Part.makeCompound(solids), V(0, 0, 1))
    view = dict(all=[points(e) for k in (0, 3) for e in r[k].Edges], own=[])
    for i, s in enumerate(solids):
        q = TechDraw.projectEx(s, V(0, 0, 1))
        view["own"].append([i, s.BoundBox.ZMax, [points(e) for k in (0, 3, 5, 8) for e in q[k].Edges]])
    pathlib.Path(out).write_text(json.dumps(dict(boxes=boxes, view=view)))


if os.environ.get(ENV[0]):
    try:
        project(os.environ[ENV[0]], os.environ[ENV[1]])
    except Exception:
        import traceback
        traceback.print_exc()
    sys.stdout.flush()
    os._exit(0)

import argparse  # noqa: E402
import multiprocessing  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import ezdxf  # noqa: E402
import numpy as np  # noqa: E402
from ezdxf.enums import TextEntityAlignment as TA  # noqa: E402

sys.path.insert(0, str(HERE.parent / "frame"))
import frame as fr  # noqa: E402

ezdxf.options.write_fixed_meta_data_for_testing = True
S = 4                                        # A1 at 1:4, drawn full size: a millimetre of the file is a millimetre of the body
KIND = {"module": "MODULES", "lock": "LOCKS", "pack": "BATTERY", "pad": "PADS", "fan": "ELECTRONICS", "box": "ELECTRONICS", "sensor": "ELECTRONICS", "antenna": "ELECTRONICS",
        "harness": "HARNESS", "loop": "HARNESS", "tray": "HARNESS"}
LAYERS = {"MODULES": (7, 25), "STRUCTURE": (8, 18), "BATTERY": (94, 25), "ELECTRONICS": (150, 18), "HARNESS": (252, 9), "LOCKS": (12, 18), "PADS": (74, 18),
          "AXES": (1, 25), "DIMENSIONS": (5, 18), "TEXT": (7, 18), "SHEET": (7, 35)}
TRUNK = {"pelvis", "waist_roll", "waist_pitch", "torso", "hip_roll", "hip_crank", "hip_rod_a", "hip_rod_b"}
SECTIONS = [("Chest", 1298), ("Waist, fullest", 1198), ("Waist, narrowest", 1158), ("Hips", 1098)]
body = fr.Body()
at = body.at(fr.REST)
parts = [p for p in body.parts if not p.get("end")]
pts = [d[3] @ r.T + c for p, d, (c, r) in zip(body.parts, body.data, at) if not p.get("end")]
Q, ARM, FEET = (np.concatenate([q for p, q in zip(parts, pts) if p["link"] in k]) for k in (TRUNK, fr.ARM_LINKS, ("foot",)))
ALL = np.concatenate(pts)
D, OWN = {}, {}


def same(boxes):
    """The STEP file's solids are frame.py's parts, in the same order: x across to the body's left, y back."""
    if len(boxes) != len(parts):
        return False
    return all(p["cat"] == "module" or max(abs((q[:, k].min() + q[:, k].max()) / 2 * s - (b[2 * j] + b[2 * j + 1]) / 2) for j, (k, s) in enumerate(((1, 1), (0, -1), (2, 1)))) < 1.0
               for p, q, b in zip(parts, pts, boxes))


def owners(v):
    """Which solid each visible line belongs to: of those with an edge there, the nearest to the eye."""
    own = []
    for i, top, edges in v["own"]:
        a = np.array([q for e in edges for q in e[:-1]]); b = np.array([q for e in edges for q in e[1:]]); d = b - a
        own.append((i, top, a, d, np.maximum((d * d).sum(1), 1e-12), np.minimum(a, b).min(0) - 0.2, np.maximum(a, b).max(0) + 0.2))
    own.sort(key=lambda o: -o[1])
    lo, hi = np.array([o[5] for o in own]), np.array([o[6] for o in own]); out, lost = [], 0
    for e in v["all"]:
        k = len(e) // 2; m = (np.array(e[k - 1]) + e[k]) / 2
        for c in np.flatnonzero(((lo <= m) & (m <= hi)).all(1)):
            i, _, a, d, n = own[c][:5]
            t = np.clip(((m - a) * d).sum(1) / n, 0, 1)
            if (((a + t[:, None] * d - m) ** 2).sum(1) < 0.12 ** 2).any():
                out.append(i); break
        else:
            out.append(-1); lost += 1
    return out, lost


def circle(e):
    if len(e) < 6: return None
    q = np.array(e); A = np.c_[2 * q, np.ones(len(q))]
    s = np.linalg.lstsq(A, (q * q).sum(1), rcond=None)[0]; r = math.sqrt(max(s[2] + s[0] ** 2 + s[1] ** 2, 0))
    return (s[0], s[1], r) if r < 400 and np.abs(np.hypot(*(q - s[:2]).T) - r).max() < 0.03 else None


def sheet(no, title):
    doc = ezdxf.new("R2010", setup=["linetypes"]); doc.header["$INSUNITS"] = 4; doc.header["$MEASUREMENT"] = 1; doc.header["$LTSCALE"] = 12
    doc.styles.add("GEMS", font="arial.ttf")
    for n, (c, w) in LAYERS.items(): doc.layers.add(n, color=c, lineweight=w, linetype="CENTER" if n == "AXES" else "Continuous")
    st = doc.dimstyles.duplicate_entry("Standard", "GEMS")
    for k, x in dict(dimtxsty="GEMS", dimscale=S, dimtxt=3.5, dimasz=3, dimexo=1.5, dimexe=1.5, dimgap=1, dimtad=1, dimdec=0, dimtih=0, dimtoh=0, dimzin=8, dimblk="", dimclrt=5, dimclrd=5, dimclre=5, dimtix=1).items(): st.dxf.set(k, x)
    m = doc.modelspace()
    line = lambda *p, layer="SHEET", **k: m.add_lwpolyline(p, dxfattribs=dict(layer=layer, **k))
    line((0, 0), (841 * S, 0), (841 * S, 594 * S), (0, 594 * S), (0, 0), color=8)
    x0, y0, x1, y1 = 20 * S, 10 * S, 831 * S, 584 * S
    line((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))
    text = lambda s, x, y, h=3.5, a=TA.LEFT, layer="TEXT", **k: m.add_text(s, height=h * S, dxfattribs=dict(layer=layer, style="GEMS", **k)).set_placement((x, y), align=a)
    bx, by, w, h = x1 - 190 * S, y0, 190 * S, 56 * S
    line((bx, by), (bx, by + h), (bx + w, by + h))
    for k in (14, 28, 42): line((bx, by + k * S), (bx + w, by + k * S))
    line((bx + 95 * S, by), (bx + 95 * S, by + 28 * S))
    for s, x, y, hh in (("GEMs-v0 — " + title, 3, 46, 5), ("Drawn from the frame's CAD: gems-frame.step. A layout on paper, not for manufacture.", 3, 33.5, 3),
                        ("Author: Huỳnh Mai Phúc (Plone Mraz)", 3, 19.5, 3.2), ("Drawing: GEMs-v0-GA-%02d" % no, 98, 19.5, 3.2),
                        ("Scale 1:4 on A1   Units: mm", 3, 5.5, 3.2), ("Third-angle projection   " + DATE, 98, 5.5, 3.2)):
        text(s, bx + x * S, by + y * S, hh)
    return doc, m, line, text


def view(m, name, x, y, plain=False):
    seen = set()
    for e, o in zip(D[name]["all"], OWN[name]):
        key = tuple(sorted((tuple(np.round(e[0], 1)), tuple(np.round(e[-1], 1))))) + (len(e), tuple(np.round(e[len(e) // 2], 1)))
        if key in seen: continue
        seen.add(key); l = KIND.get(parts[o]["cat"], "STRUCTURE"); a = dict(layer=l)
        if plain: a["color"] = 9
        c = circle(e)
        if c:
            u, v, w = ((math.degrees(math.atan2(q[1] - c[1], q[0] - c[0]))) for q in (e[0], e[1], e[-1]))
            if math.dist(e[0], e[-1]) < 0.02: m.add_circle((x + c[0], y + c[1]), c[2], dxfattribs=a)
            else:
                ccw = (v - u + 180) % 360 - 180 > 0
                m.add_arc((x + c[0], y + c[1]), c[2], *((u, w) if ccw else (w, u)), dxfattribs=a)
        else: m.add_lwpolyline([(x + p[0], y + p[1]) for p in e], dxfattribs=a)


def dims(m):
    def dim(p, q, base, angle=0, s="<>"):
        m.add_linear_dim(base=base, p1=p, p2=q, angle=angle, dimstyle="GEMS", text=s, dxfattribs=dict(layer="DIMENSIONS")).render()
    def al(p, q, d):
        m.add_aligned_dim(p1=p, p2=q, distance=d, dimstyle="GEMS", dxfattribs=dict(layer="DIMENSIONS")).render()
    return dim, al


def table(line, text, x, y, cols, rows, head, h=8):
    w = sum(cols); n = len(rows) + 1
    for k in range(n + 1): line((x, y - k * h * S), (x + w * S, y - k * h * S))
    c = 0
    for k in [0] + cols: c += k; line((x + c * S, y), (x + c * S, y - n * h * S))
    for i, r in enumerate([head] + rows):
        c = 0
        for v, k in zip(r, cols): text(str(v), x + (c + 2) * S, y - ((i + 1) * h - 2.6) * S, 3); c += k


def band(z):
    """The trunk within 10 mm of a height: front to back, side to side, and a tape round it with the cover on."""
    q = Q[abs(Q[:, 2] - z) <= 10][:, :2]
    p = sorted(set(map(tuple, np.round(q, 3))))
    turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    hull = []
    for run in (p, p[::-1]):
        h = []
        for v in run:
            while len(h) > 1 and turn(h[-2], h[-1], v) <= 0:
                h.pop()
            h.append(v)
        hull += h[:-1]
    g = sum(math.dist(u, v) for u, v in zip(hull, hull[1:] + hull[:1])) + 2 * math.pi * fr.COVER
    return q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), g


def rot(p, side=1):                           # the arms hang 7 deg out
    a = math.radians(fr.REST["shoulder_roll"]); y, z = p[1] - fr.SHOULDER[1], p[2] - fr.SHOULDER[2]
    return side * (fr.SHOULDER[1] + y * math.cos(a) - z * math.sin(a)), fr.SHOULDER[2] + y * math.sin(a) + z * math.cos(a)


def one():
    doc, m, line, text = sheet(1, "General arrangement")
    y = 130 * S; X = {"front": 175 * S, "left": 405 * S, "back": 640 * S}
    for n, s in (("front", "FRONT"), ("left", "FROM THE BODY'S LEFT"), ("back", "BACK")):
        view(m, n, X[n], y); text(s, X[n], 85 * S, 5, TA.CENTER)
    line((40 * S, y), (780 * S, y), layer="TEXT", color=8)
    dim, al = dims(m); top = ALL[:, 2].max(); f = X["front"]
    dim((f, y), (f, y + top), (f - 118 * S, y), 90)
    w = ALL[:, 1].max(); dim((f - w, y + 670), (f + w, y + 670), (f, y - 24 * S))
    sh = np.abs(ARM[ARM[:, 2] > fr.SHOULDER[2] - 40][:, 1]).max(); dim((f - sh, y + 1405), (f + sh, y + 1405), (f, y + 1530))
    l = X["left"]
    dim((l - FEET[:, 0].max(), y + 5), (l - FEET[:, 0].min(), y + 5), (l, y - 14 * S))
    dim((l - ALL[:, 0].max(), y + 5), (l - ALL[:, 0].min(), y + 5), (l, y - 24 * S))
    b = X["back"]; tip = ARM[:, 2].min(); dim((b + 260, y), (b + 260, y + tip), (b + 100 * S, y), 90)
    rows = []
    for k, (s, z) in enumerate(SECTIONS):
        x0, x1, y0, y1, g = band(z)
        rows.append((s, z, "%.0f" % (y1 - y0), "%.0f" % (x1 - x0), "%.0f" % (g / 10)))
        line((l - x1 - 4 * S, y + z), (l - x1 - 26 * S, y + z), layer="DIMENSIONS"); text("%s %d" % (s, z), l - x1 - 27 * S, y + z - 5, 3, TA.RIGHT, layer="DIMENSIONS", color=5)
    table(line, text, 30 * S, 62 * S, [44, 34, 28, 28, 52], rows, ("Section of the trunk", "Height, mm", "Width, mm", "Depth, mm", "Girth with cover, cm"))
    for k, s in enumerate(("Width and depth are the bare frame's, within 10 mm of the height given; the arms are left out.", "Girth: a tape round the frame with %.0f mm of cover on it." % fr.COVER,
                           "Declared standing height of the finished body: 1750. The cover is not drawn.", "Hidden lines are left out. The arms hang %d° out, and the widths are measured so." % fr.REST["shoulder_roll"])):
        text(s, 225 * S, (56 - 9 * k) * S, 3)
    for k, (n, t) in enumerate((("MODULES", "joint modules"), ("LOCKS", "joint locks, room kept"), ("BATTERY", "battery"), ("ELECTRONICS", "electronics, fans, hands"), ("PADS", "seat pads"), ("STRUCTURE", "structure, illustration"), ("HARNESS", "cables and trays"))):
        yy = (66 - 8 * k) * S; line((425 * S, yy), (440 * S, yy), layer=n); text(t, 444 * S, yy - 5, 3)
    return doc, rows


def two():
    doc, m, line, text = sheet(2, "Joint axes")
    y = 130 * S; f, l = 200 * S, 430 * S
    view(m, "front", f, y, True); view(m, "left", l, y, True)
    text("FRONT", f, 85 * S, 5, TA.CENTER); text("FROM THE BODY'S LEFT", l, 85 * S, 5, TA.CENTER); line((40 * S, y), (540 * S, y), layer="TEXT", color=8)
    ax = lambda *p: line(*p, layer="AXES")
    def dot(x, z, r=11):
        m.add_circle((x, z), r, dxfattribs=dict(layer="AXES", linetype="Continuous")); m.add_circle((x, z), 2.5, dxfattribs=dict(layer="AXES", linetype="Continuous"))
    rows = []; tilt = math.radians(fr.REST["shoulder_roll"]); u = np.array([math.cos(tilt), math.sin(tilt)])
    names = {fr.X: "x, roll", fr.Y: "y, pitch", fr.Z: "z, yaw"}
    for d, sided in ((fr.TREE, 0), (fr.SIDE, 1)):
        for link, t in d.items():
            if not t or link in ("ankle_crank", "hip_crank"): continue
            j, p, a = t[1], t[2], t[3]; lim = fr.LIMITS[j]
            arm = link in fr.ARM_LINKS
            z = p[2] if a != fr.Z else None
            rows.append((j.replace("_", " ") + (", left and right" if sided else ""), names[a], "%g" % p[0], ("±%g" if sided else "%g") % p[1], "%g" % z if z else "along z", "%+d to %+d" % lim))
            for side in (1, -1) if sided else (1,):
                h, v = rot(p, side) if arm else (side * p[1], p[2])
                if a == fr.X: dot(f + h, y + v)
                elif a == fr.Y:
                    e = u * (1, side) if arm else np.array([1, 0])
                    ax((f + h - 58 * e[0], y + v - 58 * e[1]), (f + h + 58 * e[0], y + v + 58 * e[1]))
                else:
                    lo, hi = {"hip_yaw": (640, 1000), "shoulder_yaw": (1160, 1460), "wrist_yaw": (960, 1115), "trunk_yaw": (1130, 1460), "neck_yaw": (1480, 1760)}[j]
                    g = [rot((0, p[1], k), side) if arm else (side * p[1], k) for k in (lo, hi)]
                    ax(*[(f + q[0], y + q[1]) for q in g])
            v = rot(p)[1] if arm else p[2]
            if a == fr.Y: dot(l - p[0], y + v)
            elif a == fr.X: ax((l - 100, y + v), (l + 100, y + v))
    ax((l, y + 40), (l, y + 1780))
    dim, al = dims(m)
    H = [0, fr.ANKLE_Z, fr.KNEE_Z, fr.HIP[2], fr.TRUNK_ROLL_Z, fr.TRUNK_PITCH_Z, fr.SHOULDER[2], fr.NECK_PITCH_Z]
    lab = ["", "ankle", "knee", "hip", "trunk roll", "trunk pitch", "shoulder", "neck pitch"]
    for a, b in zip(H, H[1:]): dim((l + 130, y + a), (l + 130, y + b), (l + 60 * S, y), 90)
    for h, s in zip(H[1:], lab[1:]):
        line((l + 110, y + h), (l + 88 * S, y + h), layer="DIMENSIONS", color=9); text("%s  %g" % (s, h), l + 65 * S, y + h + 5, 3.2, layer="DIMENSIONS", color=5)
    P = [rot((0, fr.SHOULDER[1], z), -1) for z in (fr.SHOULDER[2], fr.ELBOW_Z, fr.WRIST_PITCH_Z, fr.WRIST_ROLL_Z, fr.FINGERTIP_Z)]
    for a, b in zip(P, P[1:]): al((f + b[0], y + b[1]), (f + a[0], y + a[1]), 36 * S)
    dim((f - fr.HIP[1], y + 70), (f + fr.HIP[1], y + 70), (f, y - 14 * S)); dim((f - fr.SHOULDER[1], y + 1405), (f + fr.SHOULDER[1], y + 1405), (f, y + 1530))
    table(line, text, 556 * S, 560 * S, [74, 26, 16, 24, 28, 44], rows, ("Joint", "Axis", "x", "y", "z", "Range, degrees"))
    n = sum(2 if "left" in r[0] else 1 for r in rows)
    for k, s in enumerate(("%d joints. Positions with the arms straight down; in the views they hang %d° out." % (n, fr.REST["shoulder_roll"]), "x forward, y to the body's left, z up from the floor. x = 0 for every joint.",
                           "Ranges with the left side's signs; roll and yaw are mirrored on the right. Bent more than %d° forward," % fr.LEAN[0], "the trunk leans no more than %d° to the left (waist cables)." % -fr.LEAN[1])):
        text(s, 556 * S, (390 - 8 * k) * S, 3)
    return doc, rows


def draw(job):
    """One sheet: its DXF, and the SVG drawn from that same file."""
    no, files, out = job
    from ezdxf.addons.drawing import Frontend, RenderContext, config, layout, svg
    for n, f in files.items():
        D[n] = json.loads(pathlib.Path(f).read_text())["view"]
        OWN[n], lost = owners(D[n])
        if lost:
            return no, "%d lines of the %s view belong to no part" % (lost, n), []
    doc, rows = (one, two)[no - 1]()
    if doc.audit().errors:
        return no, "the DXF file has errors", []
    f = pathlib.Path(out) / ("gems-v0-ga-%02d.dxf" % no)
    doc.saveas(f)
    b = svg.SVGBackend()
    doc = ezdxf.readfile(f)
    Frontend(RenderContext(doc), b, config=config.Configuration(background_policy=config.BackgroundPolicy.WHITE)).draw_layout(doc.modelspace())
    f.with_suffix(".svg").write_text(b.get_string(layout.Page(841, 594, layout.Units.mm, layout.Margins.all(0)), settings=layout.Settings(fit_page=True)), encoding="utf-8")
    return no, "", ["%.0f" % e.get_measurement() for e in doc.modelspace().query("DIMENSION")]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true", help="draw and compare, write nothing")
    ap.add_argument("--freecadcmd", default=os.environ.get("FREECADCMD", ""))
    a = ap.parse_args()
    exe = a.freecadcmd or shutil.which("freecadcmd") or shutil.which("freecad.cmd")
    if not exe:
        sys.exit("FreeCAD's console executable not found; pass --freecadcmd")
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".drawing-") as tmp:        # FreeCAD from Snap sees no /tmp of ours
        files = {n: str(pathlib.Path(tmp) / (n + ".json")) for n in VIEWS}
        run = [subprocess.Popen([exe, str(pathlib.Path(__file__).resolve())], env=dict(os.environ, **{ENV[0]: n, ENV[1]: f}), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n, f in files.items()]
        for n, p in zip(files, run):
            log = p.communicate()[0]
            if not pathlib.Path(files[n]).exists():
                sys.exit("FreeCAD did not draw the %s view\n%s" % (n, log[-2000:]))
        if not same(json.loads(pathlib.Path(files["front"]).read_text())["boxes"]):
            sys.exit("MISMATCH gems-frame.step is not frame.py's list of parts - run ../frame/generate_frame.py")
        os.environ["PYTHONHASHSEED"] = "0"           # ezdxf writes some of its tables in the order of a set
        with ProcessPoolExecutor(2, multiprocessing.get_context("spawn")) as pool:
            done = list(pool.map(draw, [(k, files, tmp) for k in (1, 2)]))
        rc = 0
        for no, bad, sizes in done:
            name = "gems-v0-ga-%02d" % no
            if bad:
                print("MISMATCH", name, bad)
                rc = 1
                continue
            print("  %s: dimensions %s" % (name, " ".join(sizes)))
            new = pathlib.Path(tmp) / name
            if a.check:
                old = HERE / (name + ".dxf")
                if not old.exists() or old.read_bytes() != new.with_suffix(".dxf").read_bytes():
                    print("MISMATCH", old.name, "is out of date - run generate_drawings.py")
                    rc = 1
            else:
                for end in (".dxf", ".svg"):
                    shutil.copyfile(new.with_suffix(end), HERE / (name + end))
                    print("Wrote", name + end)
        for s, z in SECTIONS:
            print("  %-17s %d mm up, %.0f cm round" % (s, z, band(z)[4] / 10))
    if a.check and not rc:
        print("Checked; nothing written.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
