# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""Pictures of the outer form that generate_form.py builds, in Blender 5.3.

    blender -b FORM.blend -P hardware/design/industrial/render_form.py -- HAND.npz OUTDIR VIEW [height px] [samples]

VIEW: front, side, back, three, head or inside, which shows the parts through the
surface. HAND.npz holds the triangles of the bought hand, the Linker Hand O6,
as its maker's model gives them, hung from the wrist roll axis.
"""
import math
import pathlib
import sys

import bpy
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import generate_form as gf  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
HAND, OUT, VIEW = pathlib.Path(A[0]), pathlib.Path(A[1]), A[2]
PX, SPP = int(A[3]) if len(A) > 3 else 900, int(A[4]) if len(A) > 4 else 64
sc = bpy.context.scene
WRIST_ROLL = 801.0


def principled(name, col, rough, metal=0.0, coat=0.0, glow=None):
    m = bpy.data.materials.new(name)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = coat, 0.06
    if glow:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*glow[0], 1), glow[1]
    return m, b


def shell():
    """The cover: glossy white, its lines and zones read from the mesh's attributes."""
    m, b = principled("shell", (0.86, 0.83, 0.85), 0.24, coat=0.7)
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new

    def math_(op, x, y=None, clamp=False):
        n = new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for s, v in zip(n.inputs, (x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                link(v, s)
        return n.outputs[0]

    def attr(name):
        n = new("ShaderNodeAttribute")
        n.attribute_name = name
        return n.outputs["Fac"]

    def under(s, edge, soft):
        """1 where s < edge - soft, 0 where s > edge + soft."""
        return math_("SUBTRACT", 1.0, math_("DIVIDE", math_("SUBTRACT", s, edge - soft), 2 * soft, True), True)
    line = None
    for n, w in [("j%d" % i, 1.5) for i in range(1, 7)] + [("s%d" % i, 0.75) for i in range(1, 6)]:
        v = under(math_("ABSOLUTE", attr(n)), w, 0.35)
        line = v if line is None else math_("MAXIMUM", line, v)
    band, eye, ankle = math_("MAXIMUM", under(attr("band"), 0, 0.4), under(attr("lid"), 0, 0.4)), under(attr("eye"), 0, 0.8), under(attr("ankle"), 0, 0.4)

    def mix(f, x, y):
        n = new("ShaderNodeMix")
        n.data_type = "RGBA"
        link(f, n.inputs["Factor"])
        for s, v in ((n.inputs[6], x), (n.inputs[7], y)):
            if isinstance(v, tuple):
                s.default_value = (*v, 1)
            else:
                link(v, s)
        return n.outputs[2]
    c = mix(ankle, (0.86, 0.83, 0.85), (0.10, 0.105, 0.12))
    c = mix(band, c, (0.012, 0.014, 0.02))
    c = mix(line, c, (0.035, 0.035, 0.045))
    link(c, b.inputs["Base Color"])
    link(math_("MULTIPLY", eye, 9.0), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (0.10, 0.52, 1.0, 1)
    bump = new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.0012
    bump.invert = True
    link(line, bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh(name, tri, mat, smooth=None):
    me = bpy.data.meshes.new(name)
    v = gf.to_blender(tri).reshape(-1, 3)
    u, i = np.unique(np.round(v, 6), axis=0, return_inverse=True)
    f = [t for t in i.reshape(-1, 3).tolist() if len(set(t)) == 3]
    me.from_pydata(u.tolist(), [], f)
    me.materials.append(mat)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def lathe(name, c, axis, prof, mat, n=96):
    """A turned part: prof is (radius, along) round `axis` through c, in the body's frame, mm."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rings = []
    for r, h in prof:
        q = np.zeros((n, 3))
        o = [i for i in range(3) if i != axis]
        q[:, o[0]], q[:, o[1]], q[:, axis] = r * np.cos(a), r * np.sin(a), h
        rings.append(q + np.array(c))
    t = []
    for p, q in zip(rings, rings[1:]):
        p2, q2 = np.roll(p, -1, 0), np.roll(q, -1, 0)
        t += [np.stack([p, q, q2], 1), np.stack([p, q2, p2], 1)]
    return mesh(name, np.concatenate(t), mat, 35)


form = bpy.data.objects["form"]
white = shell()
form.data.materials.clear()
form.data.materials.append(white)
dark, _ = principled("dark", (0.05, 0.052, 0.06), 0.35, 0.3)
grey, _ = principled("grey", (0.30, 0.31, 0.34), 0.30, 0.8)
pale, _ = principled("hand", (0.74, 0.72, 0.74), 0.34, coat=0.3)
blue, _ = principled("blue", (0.02, 0.1, 0.2), 0.4, glow=((0.10, 0.50, 1.0), 7.0))

z = np.load(HAND)
for s in (1, -1):
    for k in z.files:
        t = z[k].copy()
        y, h = gf.swing(t[..., 1] + gf.ARM_Y, t[..., 2] + WRIST_ROLL, True)
        t[..., 1], t[..., 2] = y * s, h
        mesh("hand %s %d" % (k, s), t, pale, 30)
    c = (-10.0, s * 71.0, gf.EYE_Z + 6)
    lathe("pod %d" % s, c, 1, [(29, 0), (30, s * 6), (29, s * 14), (24, s * 19), (21, s * 20)], grey)
    lathe("pod face %d" % s, c, 1, [(16, s * 20.2), (0.01, s * 21)], dark)
    lathe("pod light %d" % s, c, 1, [(21, s * 20), (19, s * 21.2), (16, s * 20.2)], blue)

if VIEW == "inside":
    form.data.materials[0] = g = principled("glass", (0.75, 0.80, 0.88), 0.2)[0]
    b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lw = g.node_tree.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mr = g.node_tree.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.03, 0.55
    g.node_tree.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    g.node_tree.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    amber, _ = principled("cells", (0.75, 0.42, 0.06), 0.45)
    motor, _ = principled("module", (0.10, 0.13, 0.19), 0.4, 0.4)
    steel, _ = principled("linkage", (0.62, 0.30, 0.08), 0.5, 0.2)
    for o in bpy.data.collections["parts"].objects:
        o.data.materials.append(amber if o.name.startswith("pack") else motor if any(k in o.name for k in ("pitch", "roll", "yaw", "knee", "elbow")) and "ring" not in o.name and "coupling" not in o.name and "hub" not in o.name else steel)
        o.data.shade_flat()
else:
    bpy.data.collections["parts"].hide_render = True
    # The emblem at the breastbone and the words over it, laid on the surface
    dg = bpy.context.evaluated_depsgraph_get()

    def on_front(y, h, lift=0.0006):
        ok, loc, nor, _ = form.ray_cast((y * 0.001, -1.0, h * 0.001), (0, 1, 0))
        return loc + nor * lift if ok else None

    def strip(name, pts, r, mat):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", r * 0.001
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        sp.use_cyclic_u = True
        for q, v in zip(sp.points, pts):
            q.co = (*v, 1)
        cu.materials.append(mat)
        sc.collection.objects.link(bpy.data.objects.new(name, cu))

    def poly(c, r, n, turn, dense):
        k = [(c[0] + r * math.sin(2 * math.pi * i / n + turn), c[1] + r * math.cos(2 * math.pi * i / n + turn)) for i in range(n)]
        return [on_front(*(np.array(a) * (1 - u) + np.array(b) * u)) for a, b in zip(k, k[1:] + k[:1]) for u in np.linspace(0, 1, dense, endpoint=False)]
    E_AT = (0.0, 1188.0)
    disc = [on_front(E_AT[0] + r * math.cos(t), E_AT[1] + r * math.sin(t), 0.0004) for r in np.linspace(0.1, 25, 12) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
    dm = bpy.data.meshes.new("emblem")
    dm.from_pydata([tuple(v) for v in disc], [], [(i * 64 + j, i * 64 + (j + 1) % 64, (i + 1) * 64 + (j + 1) % 64, (i + 1) * 64 + j) for i in range(11) for j in range(64)])
    dm.materials.append(principled("emblem", (0.01, 0.05, 0.09), 0.25, glow=((0.02, 0.22, 0.45), 0.7))[0])
    dm.shade_smooth()
    sc.collection.objects.link(bpy.data.objects.new("emblem", dm))
    strip("emblem rim", poly(E_AT, 25.5, 64, 0, 1), 1.3, grey)
    strip("emblem ring", poly(E_AT, 21, 64, 0, 1), 0.5, blue)
    for t in (0, math.pi):
        strip("emblem triangle", poly(E_AT, 18.5, 3, t, 10), 0.6, blue)
    strip("emblem heart", poly(E_AT, 6, 32, 0, 1), 0.5, blue)
    fc = bpy.data.curves.new("name", "FONT")
    fc.body, fc.size, fc.align_x = "P's Gem", 0.025, "CENTER"
    fo = bpy.data.objects.new("name", fc)
    sc.collection.objects.link(fo)
    bpy.context.view_layer.update()
    tm = bpy.data.meshes.new_from_object(fo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(fo)
    for v in tm.vertices:
        q = on_front(58 + v.co.x * 1000, 1282 + v.co.y * 1000, 0.0003)
        v.co = q if q else v.co
    tm.materials.clear()
    tm.materials.append(principled("ink", (0.22, 0.21, 0.23), 0.5)[0])
    sc.collection.objects.link(bpy.data.objects.new("name", tm))

# Light, ground and camera
w = sc.world or bpy.data.worlds.new("world")
sc.world = w
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.045, 0.05, 0.06, 1), 0.8
az = {"front": 0, "side": 90, "back": 180, "three": 32, "inside": 32, "head": 28}[VIEW]
rig = bpy.data.objects.new("rig", None)
sc.collection.objects.link(rig)
rig.rotation_euler[2] = math.radians(az)


def area(name, at, look, size, watt, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", size[0], size[1], watt, col
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.parent = rig
    o.location = at
    from mathutils import Vector
    o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


area("key", (-2.2, -2.6, 2.6), (0, 0, 1.0), (1.0, 2.0), 150, (1.0, 0.97, 0.94))
area("fill", (2.6, -2.2, 1.3), (0, 0, 0.9), (1.2, 2.2), 60, (0.90, 0.94, 1.0))
area("rim left", (-1.9, 2.0, 1.7), (0, 0, 1.0), (0.4, 2.2), 70, (0.95, 0.90, 1.0))
area("rim right", (1.9, 2.0, 1.7), (0, 0, 1.0), (0.4, 2.2), 70, (0.88, 0.94, 1.0))
# the ground, rising into a wall behind the body
prof = [(-9.0, 0.0), (1.2, 0.0)] + [(1.2 + 2.0 * math.sin(i * math.pi / 24), 2.0 - 2.0 * math.cos(i * math.pi / 24)) for i in range(1, 13)] + [(3.2, 9.0)]
cove = bpy.data.meshes.new("cove")
cove.from_pydata([(x, y, h) for y, h in prof for x in (-9, 9)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
cove.materials.append(principled("ground", (0.030, 0.033, 0.040), 0.5)[0])
cove.shade_smooth()
co = bpy.data.objects.new("cove", cove)
sc.collection.objects.link(co)
co.parent = rig
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = 110, "VERTICAL", 24
cam.parent = rig
D = 1.80 * 110 / 24
cam.location, cam.rotation_euler = (0, -D, 0.90), (math.radians(89.3), 0, 0)
if VIEW == "head":
    cam.location, cam.data.lens = (0, -D, 1.52), 480
    cam.rotation_euler = (math.radians(90), 0, 0)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = int(PX * 0.46), PX, 100
r.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = "GPU", SPP, True, 24
sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", 0.45
r.filepath = str(OUT / ("form-%s.png" % VIEW))
bpy.ops.render.render(write_still=True)
print("@@", r.filepath)
