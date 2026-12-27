#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs-v0's frame in CAD, from the list in frame.py.

    python3 hardware/mechanical/frame/generate_frame.py            # build, check, write gems-frame.step and frame.csv
    python3 hardware/mechanical/frame/generate_frame.py --check    # build and check, write nothing
    python3 hardware/mechanical/frame/generate_frame.py --mesh DIR # also STL meshes and frame.json for render_frame.py

The modules stand in the STEP file as their envelopes; in the meshes they have
the detail that ../modules draws from the makers' drawings, but for the wrist's
EC-A4310, whose drawing has not been put into CAD. The arms hang 7 degrees out.
Built by FreeCAD (1.1): run under python3, the script runs itself again under
FreeCAD's console executable.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "modules")]
import frame as fr  # noqa: E402

ENV = "GEMS_FRAME_MODE", "GEMS_FRAME_MESH"
STEP, CSV = "gems-frame.step", "frame.csv"


def table(body):
    """Every part: where its middle stands and its size, for the left side and the middle."""
    w = body.at({})
    out = ["part,side,link,kind,type,x_mm,y_mm,z_mm,size_mm"]
    for p, (c, _), d in zip(body.parts, w, body.data):
        if p["side"] == "r" or p.get("end"):
            continue
        s = d[2]
        size = " x ".join("%.1f" % (2 * v) for v in s[1]) if s[0] == "box" else "%.1f dia x %.1f" % (2 * s[1], 2 * s[2])
        note = p.get("typ") or p.get("note") or ""
        out.append(",".join(['"%s"' % p["name"], "each" if p["side"] else "middle", p["link"], p["cat"], '"%s"' % note] + ["%.1f" % (v + 0.0) for v in c] + [size]))
    return "\n".join(out).replace("-0.0", "0.0") + "\n"


def build(mode, mesh):
    import FreeCAD as App
    import Import
    import MeshPart
    import Part
    import generate_modules as gm
    V = App.Vector
    body = fr.Body()
    at = body.at(fr.REST)
    axes = (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1))
    turn = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), gm.gs.CAD_TURN_DEG))
    checks = []
    ok = lambda n, got, want, good: checks.append((n, got, want, bool(good)))

    def place(c, r):
        # a mirrored axis triad is left-handed; these solids are symmetric, so the third axis may be turned back
        m = [list(map(float, row)) for row in r]
        det = sum(m[0][i] * (m[1][(i + 1) % 3] * m[2][(i + 2) % 3] - m[1][(i + 2) % 3] * m[2][(i + 1) % 3]) for i in range(3))
        if det < 0:
            for row in m:
                row[0] = -row[0]
        return App.Placement(App.Matrix(m[0][0], m[0][1], m[0][2], c[0], m[1][0], m[1][1], m[1][2], c[1], m[2][0], m[2][1], m[2][2], c[2], 0, 0, 0, 1))

    def solid(p, s):
        if s[0] == "box":
            h = s[1]
            return Part.makeBox(*(2 * float(v) for v in h), V(*(-float(v) for v in h)))
        o = Part.makeCylinder(s[1], 2 * s[2], V(0, 0, -s[2]))
        return o.cut(Part.makeCylinder(s[3], 2 * s[2] + 2, V(0, 0, -s[2] - 1))) if s[3] else o

    shapes, rows, slim = [], [], []
    for p, (c, r), d in zip(body.parts, at, body.data):
        s = d[2]
        if p["cat"] == "module":                       # as it is, slimmer at its ends: a plug stands there within the envelope
            slim.append(solid(p, s))
            slim[-1].Placement = place(c, r)
        if p.get("end"):
            continue
        if p["cat"] == "module":                       # the envelope, from end to end
            od, l = fr.SIZE[p["typ"]]
            s = ("cyl", od / 2, l / 2, 0.0)
            i = [q for q, v in enumerate(p["d"][:1])] and p["d"][0]
            mid = (p["d"][1] + p["d"][2]) / 2
            c = c + r[:, 2] * (p["centre"][i] - mid)
        o = solid(p, s)
        if p.get("hole"):                              # bored through along y: x, z, across
            x, z, q = p["hole"]
            o = o.cut(Part.makeCylinder(q / 2, 40, V(x - c[0], -20, z - c[2]), V(0, 1, 0)))
        ok_ = o.isValid()
        o.Placement = place(c, r)
        shapes.append((p, o, c, r))
        rows.append(ok_)
    ok("solids valid", sum(rows), len(rows), all(rows))
    z = fr.clashes(body, at)
    ok("overlaps at rest", len(z), 0, not z)
    n = {k: sum(p["cat"] == k for p, *_ in shapes) for k in ("module", "fan", "lock")}
    ok("modules", n["module"], 31, n["module"] == 31)
    ok("fans", n["fan"], 9, n["fan"] == 9)
    ok("joint locks", n["lock"], 14, n["lock"] == 14)
    pads = sum(p["cat"] == "pad" for p, *_ in shapes)
    ok("seat pads", pads, 4, pads == 4)
    cells = sum(p.get("cells", 0) for p, *_ in shapes)
    ok("cells", cells, gm.gb.PACK_SERIES * gm.AT["parallel"], cells == gm.gb.PACK_SERIES * gm.AT["parallel"])
    size = all(abs(fr.SIZE[k][0] - v["od"]) + abs(fr.SIZE[k][1] - v["length"]) < 1e-6 for k, v in gm.MODULES.items() if k in fr.SIZE)
    ok("envelopes = ../modules", size, True, size)
    # what FreeCAD's own geometry says of the overlaps, for the pairs that come near
    bad = []
    big = [(p, o, o.BoundBox) for p, o, *_ in shapes if p["cat"] in ("module", "lock", "pack", "box", "fan", "sensor", "antenna", "duct", "harness", "rod", "pad")]
    for i in range(len(big)):
        for j in range(i + 1, len(big)):
            one = [big[k][0]["cat"] == "harness" or big[k][0]["name"].startswith("current sensor") for k in (i, j)]
            if (all(one) or any(big[k][0]["name"].startswith("harness, chest string's") for k in (i, j))) and fr.touching(big[i][0], big[j][0]):       # one row in pieces, whose ends overlap where it bends; one sensor drawn as four
                continue
            if big[i][2].intersect(big[j][2]) and big[i][0]["link"] != big[j][0]["link"] or big[i][2].intersect(big[j][2]) and "rod" not in (big[i][0]["cat"], big[j][0]["cat"]):
                a, b = sorted((big[i], big[j]), key=lambda e: e[0]["cat"] == "module")
                if a[0]["name"].startswith("plug, ") and b[0]["cat"] == "module":
                    v = sum(a[1].common(m).Volume for m in slim if a[2].intersect(m.BoundBox))
                else:
                    v = a[1].common(b[1]).Volume
                if v > 50:
                    bad.append((round(v), big[i][0]["name"], big[j][0]["name"]))
    ok("solids that cut each other", len(bad), 0, not bad)
    text = table(body)
    for c in checks:
        print("  %-28s %-8s expected %-8s %s" % (*c[:3], "ok" if c[3] else "MISMATCH"))
    for v in bad:
        print("    %d mm3  %s / %s" % v)
    if not all(c[3] for c in checks):
        return 1
    if mode == "check":
        if not (HERE / CSV).exists() or (HERE / CSV).read_text(encoding="utf-8") != text:
            print("MISMATCH frame.csv is out of date - run generate_frame.py")
            return 1
        print("Checked; nothing written.")
        return 0
    doc = App.newDocument("gems_frame")
    objs = []
    for p, o, *_ in shapes:
        f = doc.addObject("Part::Feature", (p["side"] + "_" + p["name"]).strip("_").replace(" ", "_").replace(",", "").replace("+", "p").replace("-", "m").replace("'", ""))
        t = o.copy()
        t.Placement = turn.multiply(t.Placement)
        f.Shape = t
        f.Label = (p["side"] + " " + p["name"]).strip() + (" " + p["typ"] if p.get("typ") else ", illustration" if p["cat"] in ("plate", "crank") else ", assumed size" if p.get("note") else "")
        objs.append(f)
    Import.export(objs, str(HERE / STEP))
    gm.set_header(HERE / STEP, "gems-frame")
    (HERE / CSV).write_text(text, encoding="utf-8", newline="")
    print("Wrote %s (%d bytes), %s" % (STEP, (HERE / STEP).stat().st_size, CSV))
    if mesh:
        md = pathlib.Path(mesh)
        md.mkdir(parents=True, exist_ok=True)
        stl = lambda s, n: MeshPart.meshFromShape(Shape=s, LinearDeflection=0.12, AngularDeflection=0.35).write(str(md / (n + ".stl")))
        types = sorted({p["typ"] for p, *_ in shapes if p["cat"] == "module"})
        for t in types:
            if t in gm.MODULES:
                for k, s in gm.solids(t).items():
                    stl(s, "%s__%s" % (t, k))
            else:
                od, l = fr.SIZE[t]
                stl(Part.makeCylinder(od / 2, l - 4, V(0, 0, -l / 2)), t + "__body")
                stl(Part.makeCylinder(17.5, 4, V(0, 0, l / 2 - 4)), t + "__output")
        out = []
        for i, (p, o, c, r) in enumerate(shapes):
            e = dict(name=p["name"], side=p["side"], link=p["link"], cat=p["cat"], typ=p.get("typ", ""))
            if p["cat"] == "module":
                e.update(centre=[float(v) for v in c], out=[float(v) * p["out"] for v in r[:, 2]])
            else:
                e["mesh"] = "part-%03d" % i
                stl(o, e["mesh"])
            out.append(e)
        w = {(p["name"], p["side"]): x for p, x in zip(body.parts, at)}
        for b in fr.BLOCKS:
            for side in ("l", "r") if b["link"] in fr.SIDE else ("",):
                c, r = w[(b["name"], side)]
                for k in range(b["n"]):
                    st, ln, wd = b["axes"]
                    off, d = [0.0] * 3, [0.0] * 3
                    off[st] = (k - (b["n"] - 1) / 2) * fr.PITCH
                    off[ln] = b["shift"]
                    d[st], d[ln], d[wd] = fr.CELL[2], fr.CELL[0], fr.CELL[1]
                    out.append(dict(name="cell", cat="cell", side=side, link=b["link"], centre=[float(v) for v in c + r @ off], size=[float(v) for v in d]))
        rings = []
        for g, t in fr.CONCEPT.items():
            rings += [dict(region=g, z=k, across=v[0], deep=v[1]) for k, v in t.items()]
        (md / "frame.json").write_text(json.dumps(dict(parts=out, concept=rings)), encoding="utf-8")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--check", action="store_true", help="build and check, write nothing")
    ap.add_argument("--mesh", default="", help="also write STL meshes and frame.json to this directory")
    ap.add_argument("--freecadcmd", default=os.environ.get("FREECADCMD", ""))
    a = ap.parse_args()
    exe = a.freecadcmd or shutil.which("freecadcmd") or shutil.which("freecad.cmd")
    if not exe:
        sys.exit("FreeCAD's console executable not found; pass --freecadcmd")
    env = dict(os.environ, **{ENV[0]: "check" if a.check else "write", ENV[1]: str(pathlib.Path(a.mesh).resolve()) if a.mesh else ""})
    r = subprocess.run([exe, str(pathlib.Path(__file__).resolve())], env=env, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.startswith(("  ", "Wrote", "Checked", "MISMATCH", "GEMS_"))]
    print("GEMs-v0's frame")
    print("\n".join(x for x in lines if not x.startswith("GEMS_")))
    rc = next((int(x.split("=")[1]) for x in lines if x.startswith("GEMS_FRAME_RC=")), 1)
    if rc:
        sys.stderr.write((r.stderr + r.stdout)[-3000:])
    return rc


if __name__ == "__main__" and not os.environ.get(ENV[0]):
    sys.exit(main())
elif os.environ.get(ENV[0]):
    try:
        _rc = build(os.environ[ENV[0]], os.environ[ENV[1]])
    except Exception:
        import traceback
        traceback.print_exc()
        _rc = 1
    print("GEMS_FRAME_RC=%d" % _rc)
    sys.stdout.flush()
    os._exit(_rc)
