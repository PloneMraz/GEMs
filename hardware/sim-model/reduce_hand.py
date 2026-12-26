#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
The Linker Hand O6's own shape, made light enough to show: meshes/hand/.

    uv run --no-project --with numpy --with scipy --with pillow --with fast-simplification \\
        python hardware/sim-model/reduce_hand.py PATH/TO/linker-sim-assets

Reads the maker's visual meshes (linker-bot/linker-sim-assets, commit 139eb74,
Apache-2.0), hands/o6/meshes/visual/, 18 MB; splits each by the colours of its
palette, takes triangles away and writes binary STL in metres, in the part's own
axes. Parts that are the same on several fingers are written once. For each part
it prints how far the maker's surface stands from the reduced one. Run once; the
result is kept in the repository, and generate_looks.py reads it from there.
"""
import collections
import json
import pathlib
import sys

import fast_simplification
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "meshes" / "hand"
COLOUR = {(59, 86, 135): "blue", (28, 29, 32): "black", (48, 51, 55): "dark", (102, 106, 110): "grey"}
KEEP = {"thumb_distal": 1800, "thumb_metacarpals": 1600, "thumb_metacarpals_base2": 700}     # triangles; the fingers' parts:
FINGER = 1200
BASE = {"blue": 9000, "black": 500, "dark": 2200, "grey": 700}     # the palm: its cover has fine relief, the dark and grey parts are mostly inside


def read(path, palette):
    v, vt, f, c = [], [], [], []
    for line in path.open():
        k, _, rest = line.partition(" ")
        if k == "v":
            v.append([float(x) for x in rest.split()[:3]])
        elif k == "vt":
            vt.append([float(x) for x in rest.split()[:2]])
        elif k == "f":
            q = [[int(i) - 1 for i in w.split("/")[:2]] for w in rest.split()]
            x, y = vt[q[0][1]]
            c.append(palette.getpixel((min(int(x * palette.width), palette.width - 1), min(int((1 - y) * palette.height), palette.height - 1))))
            f.append([a for a, _ in q])
    assert all(len(q) == 3 for q in f), path
    return np.array(v), np.array(f), [COLOUR[x] for x in c]


def spread(t, step=0.0004):
    """Points over triangles, no further apart than about `step`."""
    n = np.maximum(1, np.ceil(np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1) / step)).astype(int)
    out = []
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
        w = np.stack([i, j], -1)[i + j <= k] / k
        s = t[n == k]
        out.append((s[:, None, 0] + w[None, :, :1] * (s[:, None, 1] - s[:, None, 0]) + w[None, :, 1:] * (s[:, None, 2] - s[:, None, 0])).reshape(-1, 3))
    return np.concatenate(out)


def stl(t):
    t = t.astype("<f4")
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    a = np.zeros(len(t), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    a["n"], a["v"] = n, t
    return b"Linker Hand O6, (c) 2026 Linkerbot, Apache-2.0; reduced for GEMs".ljust(80) + len(t).to_bytes(4, "little") + a.tobytes()


def main():
    src = pathlib.Path(sys.argv[1]) / "hands" / "o6" / "meshes" / "visual"
    palette = Image.open(src / "o6_palette.png").convert("RGB")
    OUT.mkdir(parents=True, exist_ok=True)
    done, index = {}, {}
    for path in sorted(src.glob("*_vis.obj")):
        part = path.name[:-len("_vis.obj")]
        v, f, c = read(path, palette)
        key = (v.tobytes(), f.tobytes(), tuple(c))
        if key in done:                                     # the same shape as a part already written
            index[part] = done[key]
            continue
        kind = part[3:]
        finger = kind.split("_")[0] in ("index", "middle", "ring", "pinky")
        want = (FINGER if finger else KEEP.get(kind, 0)) / len(f)
        name, files, tris, near = part[:3] + ("finger_" + kind.split("_")[1] if finger else kind), {}, 0, []
        for col, n in sorted(collections.Counter(c).items()):
            g = f[[k == col for k in c]]
            used, g = np.unique(g, return_inverse=True)
            p, q = v[used].astype(np.float32), g.reshape(-1, 3).astype(np.int32)
            aim = max(int(n * want), 24) if kind in KEEP or finger else BASE[col]
            if aim < n:
                p, q = fast_simplification.simplify(p, q, target_count=aim, agg=3)
            t = p[q]
            t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-14]
            files[col] = "%s-%s.stl" % (name, col)
            (OUT / files[col]).write_bytes(stl(t))
            tris += len(t)
            near.append(cKDTree(spread(t.astype(float))).query(v[used])[0])
        d = np.concatenate(near) * 1000
        print("%-28s %6d -> %5d triangles; the maker's points lie %.2f mm off at the median, %.2f for 99 of 100, %.2f at most" % (name, len(f), tris, np.median(d), np.percentile(d, 99), d.max()))
        done[key] = index[part] = files
    (OUT / "parts.json").write_text(json.dumps(index, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("%d files, %.0f kB" % (len(list(OUT.glob("*.stl"))), sum(p.stat().st_size for p in OUT.glob("*.stl")) / 1000))


if __name__ == "__main__":
    main()
