# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""GLB and stills of the frame, in Blender 5.3 (plan ID-9).

    python3 generate_frame.py --mesh MESHDIR
    blender -b --factory-startup -P render_frame.py -- MESHDIR OUTDIR glb|still [view ...]

Rings: the concept's outline, across and front to back, as frame.py's CONCEPT
holds it, about the joints' line; the trunk's a little forward, as drawn.
"""
import bpy, bmesh, sys, json, math, pathlib
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; MD, OUT, MODE, ONLY = pathlib.Path(A[0]), pathlib.Path(A[1]), A[2], A[3:]
OUT.mkdir(parents=True, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
L = json.load(open(MD / "frame.json")); MM = .001; sc = bpy.context.scene
def mat(name, col, metal, rough, alpha=1.0):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; b.inputs["Alpha"].default_value = alpha
    if alpha < 1: m.surface_render_method = "BLENDED"
    m.diffuse_color = (*col, alpha); return m
M = {"body": mat("module", (.10, .115, .135), .65, .40), "cap": mat("module cover", (.05, .055, .06), .1, .5), "output": mat("module output", (.80, .81, .83), 1.0, .28),
     "plate": mat("structure, illustration", (.62, .65, .69), .75, .42), "crank": mat("crank, illustration", (.62, .30, .08), .3, .5), "rod": mat("rod", (.80, .42, .10), .6, .4),
     "bearing": mat("bearing", (.85, .87, .90), 1.0, .18), "pack": mat("pack box", (.90, .55, .10), 0, .45, .30), "cell": mat("cell", (.80, .60, .18), .35, .38),
     "box": mat("computer, power part", (.05, .32, .24), .1, .5), "fan": mat("fan", (.16, .30, .60), .1, .5), "sensor": mat("sensor", (.45, .12, .40), .1, .45), "hand": mat("hand's envelope", (.55, .57, .60), .1, .6, .55),
     "lock": mat("joint lock, assumed", (.72, .10, .08), .2, .45), "antenna": mat("antenna", (.90, .75, .10), .1, .5), "duct": mat("air partition", (.35, .60, .75), 0, .6), "harness": mat("harness", (.03, .03, .03), 0, .7), "loop": mat("harness", (.03, .03, .03), 0, .7),
     "tray": mat("cable tray", (.55, .72, .82), 0, .5, .45), "guide": mat("cable guide", (.35, .62, .85), 0, .4, .5), "clamp": mat("cable clamp", (.30, .20, .55), 0, .5),
     "pad": mat("seat pad, foam", (.10, .50, .28), 0, .8), "ring": mat("concept's outline", (.05, .30, .75), 0, .6)}
def stl(p, name, m):
    # read here: Blender's own import grows slow with this many objects
    b = p.read_bytes(); v = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), int.from_bytes(b[80:84], "little"), 84)["v"].reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Scale(MM, 4)); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28)); me.materials.clear(); me.materials.append(m); return me
ARM = "shoulder", "arm_roll", "upper_arm", "forearm", "wrist_yaw", "wrist_pitch", "hand"
turn = Matrix.Rotation(math.radians(-90), 4, "Z")
root = bpy.data.objects.new("GEMs-v0 frame", None); sc.collection.objects.link(root)
def col(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C = {k: col(k) for k in ("modules", "structure", "pack", "boxes", "outline")}
def put(name, me, c, w):
    o = bpy.data.objects.new(name, me); C[c].objects.link(o); o.parent = root; o.matrix_world = w; return o
meshes = {}
for p in sorted(MD.glob("*__*.stl")):
    n, k = p.stem.split("__"); meshes.setdefault(n, []).append(stl(p, n + " " + k, M[k if k in M else "body"]))
cellm, arms, cables = {}, [], []
KIND = {"CF9-15-04": mat("power", (.75, .10, .05), 0, .5), "CF9-05-04": mat("24 and 5 V, coils", (.90, .60, .05), 0, .5), "RM205-SBX-AWG28-2P": mat("EtherCAT", (.10, .25, .80), 0, .5), "CF98-02-04": mat("CAN", (.08, .50, .20), 0, .5),
        "RM205-SBX-AWG30-4P": mat("network", (.10, .25, .80), 0, .5), "CF9-07-04": mat("12 and 24 V", (.75, .10, .05), 0, .5), "RM205-AWG22-4C": mat("arm's motors", (.75, .10, .05), 0, .5), "RM205-AWG24-4C": mat("hand's 24 V", (.90, .60, .05), 0, .5), "RM205-AWG28-4C": mat("thin four cores", (.08, .50, .20), 0, .5), "GMSL2 coax": mat("camera", (.45, .15, .65), 0, .5), "antenna coax": mat("antenna", (.75, .75, .78), 0, .5)}
for e in L["parts"]:
    n = (e["side"] + " " + e["name"]).strip()
    if e["cat"] == "module":
        q = Vector((0, 0, 1)).rotation_difference(Vector(e["out"])).to_matrix().to_4x4(); w = turn @ Matrix.Translation(Vector(e["centre"]) * MM) @ q
        for me in meshes[e["typ"]]:
            o = put(n + " " + me.name, me, "modules", w); o["module"] = e["typ"]
            if e["link"] in ARM: arms.append(o)
    elif e["cat"] == "cell":
        k = tuple(round(v, 2) for v in e["size"])
        if k not in cellm:
            me = bpy.data.meshes.new("SA03"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=[v * MM for v in k], verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(M["cell"]); cellm[k] = me
        put("cell", cellm[k], "pack", turn @ Matrix.Translation(Vector(e["centre"]) * MM))
    else:
        c = "hand" if e["name"] == "hand" else "guide" if e["name"].startswith("cable guide") else "clamp" if e["name"].startswith("cable clamp") else e["cat"]
        o = put(n, stl(MD / (e["mesh"] + ".stl"), n, M[c]), "pack" if c == "pack" else "structure" if c in ("plate", "crank", "rod", "bearing") else "boxes", turn)
        if e["link"] in ARM: arms.append(o)
        if "waist, " in n and "bars, " not in n and "junction, " not in n or "trunk yaw, cable" in n or e["name"].startswith(("loop, neck", "loop, shoulder", "loop, elbow", "harness, arm", "harness, left arm", "harness, right arm")): cables.append((o, KIND[e["typ"]]))
# the concept's outline as rings: trunk's backs and fronts as read from the drawing
BACK = {1436: (-74, 70), 1397: (-82, 112), 1340: (-88, 151), 1275: (-82, 123), 1225: (-76, 114), 1157: (-72, 73), 1110: (-85, 75), 1072: (-96, 80), 1033: (-105, 87), 995: (-108, 95), 938: (-108, 97)}
def ring(z, cx, cy, a, b, p=2.6):
    cu = bpy.data.curves.new("ring", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0011; cu.bevel_resolution = 1; cu.resolution_u = 1; N = 72
    sp = cu.splines.new("POLY"); sp.points.add(N - 1); sp.use_cyclic_u = True
    for i, q in enumerate(sp.points):
        t = 2 * math.pi * i / N; c, s = math.cos(t), math.sin(t)
        q.co = ((cx + a * math.copysign(abs(c) ** (2 / p), c)) * MM, (cy + b * math.copysign(abs(s) ** (2 / p), s)) * MM, z * MM, 1)
    cu.materials.append(M["ring"]); o = put("outline %d" % z, cu, "outline", turn)
for r in L["concept"]:
    z, a, d = r["z"], r["across"] / 2, r["deep"] / 2
    if r["region"] == "leg":
        for s in (1, -1): ring(z, 0, s * 97, d, a, 2.2)
    elif r["region"] == "trunk": f = BACK[z]; ring(z, sum(f) / 2, 0, (f[1] - f[0]) / 2, a)
    else: ring(z, 31 if r["region"] == "head" else 0, 0, d, a, 2.3)
bpy.context.view_layer.update()
if MODE == "glb":
    for o in C["outline"].objects: o.hide_set(False)
    bpy.ops.export_scene.gltf(filepath=str(OUT / "gems-frame.glb"), export_format="GLB", export_yup=True, export_extras=True, export_cameras=False, export_lights=False, export_animations=False)
    print("GLB", (OUT / "gems-frame.glb").stat().st_size); sys.exit()
w = bpy.data.worlds.new("w"); sc.world = w; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.86, .89, .92, 1); bg.inputs[1].default_value = .75
def area(loc, size, power, tgt=(0, 0, .95)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((2.6, -3.0, 3.4), 2.0, 130); area((-3.2, -1.6, 2.2), 2.4, 70); area((0.6, 3.2, 3.2), 1.6, 110)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
r = sc.render; r.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; r.film_transparent = False; sc.view_settings.view_transform = "Khronos PBR Neutral"; r.image_settings.file_format = "PNG"
V = dict(front=(0, 0, 1.86, (0, 0, .885), 1), side=(90, 0, 1.86, (0, 0, .885), 1), back=(180, 0, 1.86, (0, 0, .885), 1), whole=(32, 8, 1.86, (0, 0, .885), 1),
         chest=(32, 16, .62, (0, 0, 1.33), 0), chestback=(208, 16, .62, (0, 0, 1.33), 0), waist=(38, 14, .36, (0, 0, 1.225), 0), waistback=(-128, 12, .36, (0, 0, 1.18), 0), hips=(212, 14, .66, (0, 0, .87), 0), leg=(118, 6, .86, (.09, 0, .42), 0), ankle=(130, 14, .34, (.09, -.04, .12), 0), wrist=(196, 6, .36, (.225, 0, .965), 0), wristout=(120, 8, .36, (.225, 0, .965), 0),
         cores=(38, 34, .150, (-.010, -.066, 1.318), 0),
         neck=(-38, 10, .36, (0, 0, 1.545), 0), neckback=(148, 10, .36, (0, 0, 1.545), 0),
         shoulder=(24, 34, .42, (.09, 0, 1.385), 0), shoulderback=(142, 24, .42, (.15, 0, 1.33), 0),
         guide=(215, 38, .19, (-.01, 0, 1.435), 0), rack=(38, 22, .20, (-.012, -.06, 1.045), 0), charge=(48, 24, .20, (.055, -.09, 1.35), 0), fuses=(35, 48, .14, (0, -.055, 1.325), 0), under=(62, -24, .17, (.075, -.075, 1.345), 0),
         bars=(192, 14, .125, (0, .1, 1.018), 0), barsway=(222, 48, .20, (0, .005, 1.022), 0),
         junction=(122, 20, .125, (0, .045, 1.030), 0), junctionway=(236, 30, .165, (0, .01, 1.035), 0), guards=(222, 34, .075, (-.012, .068, 1.040), 0),
         boardleft=(128, 24, .135, (.012, .010, 1.030), 0), boardright=(-118, 26, .20, (-.045, -.015, 1.032), 0), boardrear=(205, 30, .20, (-.02, 0, 1.025), 0))
# These two come last and show only what is named, in colours of their own.
SHOW = dict(charge=("relay, charging", "charging inlet", "BMS", "power board, front", "harness, left arm", "harness, lead, charging"), fuses=("power board, front",), under=("relay, charging", "charging inlet", "power board, front", "harness, left arm", "harness, right arm", "harness, lead, charging"),
            guide=("air guide", "compute module", "pack, chest middle", "partition"),
            rack=("rack", "contactor", "relay, ", "resistor", "CAN bridges, pelvis", "harness, lead, pre-charge", "trunk roll", "hip roll", "hip keel", "waist roll", "hip pitch"),
            bars=("bars, ", "harness, bars", "harness, pelvis", "cable clamp 1", "loop, trunk roll", "hip keel", "seat bar", "pelvis web"),
            barsway=("bars, ", "harness, bars", "harness, pelvis", "contactor", "rack", "relay, pre", "resistor", "hip keel", "pelvis web", "harness, lead, pre-charge"),
            junction=("connecting board", "plug, hip", "plug, trunk", "harness, junction", "bars, ", "harness, bars", "hip keel", "cable clamp 1", "edge guard", "pelvis web"),
            junctionway=("connecting board", "plug, hip", "plug, trunk", "harness, junction", "bars, ", "harness, bars, waist", "hip keel", "cable clamp 1", "trunk roll", "edge guard", "pelvis web"),
            guards=("connecting board", "harness, junction", "bars, ", "harness, bars, waist", "edge guard", "pelvis web"),
            boardleft=("connecting board", "plug, hip", "plug, trunk", "harness, junction", "harness, pelvis", "hip keel", "edge guard", "pelvis web", "contactor", "relay, pre", "rack"), boardright=("connecting board", "plug, hip", "plug, trunk", "harness, junction", "harness, pelvis", "hip keel", "edge guard", "pelvis web", "contactor", "relay, pre", "rack", "CAN bridges, pelvis"), boardrear=("connecting board", "plug, hip", "plug, trunk", "harness, junction", "harness, pelvis", "hip keel", "edge guard", "pelvis web", "contactor", "relay, pre", "rack", "bars, ", "fan, pelvis"))
RED, ORANGE, BLACK = (.70, .03, .03), (.95, .42, .02), (.02, .02, .03)          # the pack's plus, the motors' plus, the common minus
TINT = {"charging inlet": (.75, .12, .06), "power board, front, fuse": (.95, .55, .05), "power board, front, small fuse": (.55, .20, .75), "air guide": (.12, .45, .90), "air guide, foam": (.95, .70, .05), "rack": (.12, .45, .90), "contactor": (.75, .12, .06), "relay, ": (.95, .55, .05), "resistor": (.55, .55, .60),
        "CAN bridges, pelvis": (.08, .45, .18), "compute module, carrier": (.05, .32, .24), "compute module, Jetson": (.35, .75, .05), "compute module, heat": (.70, .74, .80), "relay, charging, bracket": (.12, .45, .90), "harness, lead": (.75, .05, .05), "harness, lead, charging, inlet to the board": (.03, .03, .04)}
for g, w in (("waist, string +", RED), ("waist, motors +", ORANGE), ("waist, motors -", BLACK), ("waist, string -", BLACK), *(("%s leg, %s" % (a, b), c) for a in ("left", "right") for b, c in (("string +", RED), ("motors +", ORANGE), ("both -", BLACK)))):
    TINT["bars, lug, " + g] = tuple(.5 * v + .2 for v in w)
for w in ("waist, cable 1", "waist, cable 4", "waist, cable 8", "left leg", "right leg"):
    TINT.update({"harness, bars, %s, %s" % (w, k): c for k, c in (("string +", RED), ("motors +", ORANGE), ("string -", BLACK), ("motors -", BLACK))})
TINT.update({"bars, insulation": (.80, .78, .62), "bars, spacer": (.80, .78, .62), "bars, bracket": (.12, .45, .90), "bars, pack's plus": RED, "bars, motors' plus": ORANGE, "bars, common minus": (.10, .10, .13), "bars, nut": (.75, .76, .80),
             "bars, lug, pack's": RED, "bars, lug, motors'": ORANGE, "harness, bars, lead, pack's": RED, "harness, bars, lead, motors'": ORANGE, "harness, pelvis": (.40, .42, .46)})
TINT.update({"edge guard": (.05, .55, .65), "bars, insulation, cap": (.05, .55, .65), "pelvis web": (.62, .65, .69), "connecting board": (.08, .45, .18), "connecting board, pelvis, plug": (.80, .78, .62), "connecting board, pelvis, socket": (.95, .70, .05), "connecting board, pelvis, lug, minus": (.10, .10, .13), "connecting board, pelvis, lug, plus": ORANGE, "plug, ": (.95, .70, .05),
             "harness, junction, feed, motors +": ORANGE, "harness, junction, feed, common -": BLACK, "bars, lug, feed, motors +": ORANGE, "bars, lug, feed, common -": BLACK})
TINT.update({"harness, junction, waist, cable %d" % c: k for c, k in ((2, (.90, .75, .05)), (5, (.90, .75, .05)), (9, (.90, .75, .05)), (3, (.05, .50, .15)), (7, (.05, .50, .15)), (10, (.05, .50, .15)), (6, (.05, .25, .80)))})          # 24 and 5 V and coils, CAN, EtherCAT
for m in ("hip roll, left", "hip roll, right", "trunk roll"):
    TINT.update({"harness, junction, %s, %s" % (m, k): c for k, c in (("plus", ORANGE), ("minus", BLACK), ("CAN", (.05, .50, .15)))})
Y, G_, U = (.90, .75, .05), (.05, .50, .15), (.05, .25, .80)
for s in ("left", "right"):
    TINT.update({"harness, junction, leg, %s, cable %d" % (s, k): v for k, v in ((1, G_), (3, Y), (4, G_))})
TINT.update({"harness, junction, coil": (.55, .20, .75), "harness, junction, fan": (.95, .45, .60), "harness, junction, bridge": G_, "connecting board, pelvis, fuse": (.85, .10, .10), "connecting board, pelvis, fuse holder": (.25, .25, .28), "connecting board, pelvis, receptacle": (.55, .20, .75), "fan, pelvis": (.30, .32, .36)})
for b in ("bridge 1, ", "bridge 2, ", "bridge 1 to 2, "):
    TINT.update({"harness, junction, %s%s" % (b, k): v for k, v in (("5 V", Y), ("0 V", Y), ("EtherCAT", U))})
for n, (az, el, h, t, full) in V.items():
    if ONLY and n not in ONLY: continue
    for o in arms: o.hide_render = n.startswith(("waist", "neck"))          # they hang before it, and there the cables are told apart: red power, yellow 24 and 5 V, blue EtherCAT, green CAN
    for o in (*C["pack"].objects, *C["outline"].objects): o.hide_render = n == "cores"          # the pack stands over the cores' loops, the boxes below before them
    for o in C["boxes"].objects:
        if o.name.startswith(("BMS", "fuse, chest", "network switch", "OBC", "CAN bridges, chest", "current sensor", "harness, right arm", "harness, left arm")): o.hide_render = n == "cores"
    if n in SHOW:
        for o in [o for c in C.values() for o in c.objects]:
            o.hide_render = not o.name.startswith(SHOW[n]) or o in arms or (n == "guide" and "lid" in o.name)
            for k, c in TINT.items():
                if o.name.startswith(k): o.data.materials.clear(); o.data.materials.append(mat("tint " + k, c, .1, .45))
    for o, m in cables: o.data.materials[0] = m if n.startswith(("waist", "neck", "shoulder", "cores")) else M["loop"]
    cd.type = "ORTHO"; r.resolution_x, r.resolution_y = (760, 1500) if full else (1300, 1100); cd.ortho_scale = h if full else h * 1300 / 1100
    a, e = math.radians(az), math.radians(el); t = Vector(t); cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 4; cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = str(OUT / ("frame_%s.png" % n)); bpy.ops.render.render(write_still=True)
