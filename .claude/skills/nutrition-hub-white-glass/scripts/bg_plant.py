#!/usr/bin/env python3
"""Plant Room (2027-01-01): a dark ribbed wall, one big green plant lit from the side, dark corners. Built in Blender from
nothing, so it is ours to use. After the background of the owner's Pinterest reference (only the style, no copy).

    <python with bpy> bg_plant.py room.png [--wall 0.010,0.085,0.15] [--side left|right] [--samples 96] [--sway 0.0] [--no-plant]

--wall = the wall's colour (linear RGB: dark teal by default). --sway moves the leaves a little (degrees): render a few phases for
a living background.
"""
import argparse, math, random, sys
import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("out"); ap.add_argument("--wall", default="0.010,0.085,0.15"); ap.add_argument("--side", choices=["left", "right"], default="left")
ap.add_argument("--samples", type=int, default=96); ap.add_argument("--sway", type=float, default=0.0); ap.add_argument("--no-plant", action="store_true", help="only the wall and its light, for a plant picture of your own"); ap.add_argument("--scale", type=int, default=100)
a = ap.parse_args()
try: WALL = [float(v) for v in a.wall.split(",")]; assert len(WALL) == 3
except Exception: ap.error("--wall needs three numbers, e.g. 0.010,0.085,0.15")
SD = -1 if a.side == "left" else 1
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(7)

def mesh(name, v, f, mat, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f); m.update(); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    o.data.materials.append(mat)
    if smooth:
        for q in m.polygons: q.use_smooth = True
    return o
def mat(name, col, rough, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m

# the ribbed wall: soft vertical folds
NX = 1500; v = []; f = []
for i in range(NX + 1):
    x = -3 + 6 * i / NX; p = x / 0.115 * 2 * math.pi; d = 0.030 * (1 - abs(math.sin(p / 2)) ** 0.7 * 2) + 0.010 * math.sin(x * 5.3)
    v += [(x, 2.5 + d, -4), (x, 2.5 + d, 4)]
    if i: f.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
mesh("wall", v, f, mat("wall", WALL, 0.55))

# a leaf: broad, pointed, folded along its middle, a wavy edge, side veins in the height and in the colour
def leafmat(i):
    m = mat(f"leaf{i}", (0.045 + 0.04 * rnd.random(), 0.19 + 0.09 * rnd.random(), 0.018), 0.34, Subsurface_Weight=0.0); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "vein"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = b.inputs["Base Color"].default_value[:]; mx.inputs["B"].default_value = (0.30, 0.50, 0.10, 1)
    nt.links.new(vc.outputs["Color"], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.30, 0.62, 0.05, 1); ad = nt.nodes.new("ShaderNodeMixShader"); ad.inputs[0].default_value = 0.38
    nt.links.new(b.outputs[0], ad.inputs[1]); nt.links.new(tr.outputs[0], ad.inputs[2]); nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m
LM = [leafmat(i) for i in range(4)]
def leaf(base, direc, L, roll, droop):
    NU, NV = 40, 20; v = []; f = []; vein = []; ph = rnd.random() * 6
    for i in range(NU + 1):
        u = i / NU; w = 0.46 * L * (math.sin(math.pi * u ** 0.72) ** 0.75) * (1 - 0.25 * u) if 0 < u < 1 else 0.004
        for j in range(-NV // 2, NV // 2 + 1):
            s = j / (NV / 2); sv = abs(math.sin((u * 9 - abs(s) * 2.6) * math.pi)); z = 0.22 * w * abs(s) ** 1.3 - droop * L * u * u + 0.035 * L * abs(s) ** 2 * math.sin(u * 15 + ph + (2 if s > 0 else 0)) + 0.008 * L * sv
            v.append((s * w, u * L, z)); vein.append(max(0, 1 - abs(s) * 14) + 0.45 * max(0, 1 - sv * 7) * (1 - abs(s)))
    M = NV + 1
    for i in range(NU):
        for j in range(NV): f.append((i * M + j, i * M + j + 1, (i + 1) * M + j + 1, (i + 1) * M + j))
    o = mesh("leaf", v, f, rnd.choice(LM)); c = o.data.color_attributes.new("vein", "FLOAT_COLOR", "POINT")
    for i, q in enumerate(vein): c.data[i].color = (min(1, q),) * 3 + (1,)
    y = Vector(direc).normalized(); zz = Vector((0, -0.75, 0.65)); x = y.cross(zz).normalized(); zz = x.cross(y)
    R = Matrix((x, y, zz)).transposed() @ Matrix.Rotation(roll, 3, "Y"); o.matrix_world = Matrix.Translation(base) @ R.to_4x4()
def tube(pts, r0, r1, m):
    c = bpy.data.curves.new("stem", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; sp = c.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = r0 + (r1 - r0) * i / (len(pts) - 1)
    o = bpy.data.objects.new("stem", c); sc.collection.objects.link(o); c.materials.append(m)
bark = mat("bark", (0.16, 0.085, 0.035), 0.7); green = mat("stalk", (0.16, 0.30, 0.05), 0.45)
sw = math.radians(a.sway)
for sx, lean, top, y0 in ((0.70, 0.10, 2.0, 1.15), (0.92, -0.05, 1.2, 1.35), (0.50, 0.16, 0.9, 1.45)) if not a.no_plant else ():
    at = lambda q: Vector((SD * (sx - lean * q * q) + math.sin(sw) * q * q * 0.5, y0 + 0.03 * math.sin(q * 5), -2.8 + (top + 2.8) * q))
    tube([at(i / 8) for i in range(9)], 0.030, 0.012, bark); n = 14 if top > 1.5 else 10
    for i in range(n):
        q = 0.40 + 0.60 * i / (n - 1); b = at(q); ang = i * 2.4 + sx * 9 + sw * 2 * math.sin(i); up = 0.25 + 0.55 * (q ** 3)
        d = Vector((math.cos(ang), -0.45 - 0.35 * abs(math.sin(ang)), up)).normalized(); stalk = 0.16 + 0.12 * rnd.random(); e = b + d * stalk
        tube([b, b + d * stalk * 0.5 + Vector((0, 0, 0.02)), e], 0.010, 0.006, green); leaf(e, d + Vector((0, 0, -0.35)), 0.66 + 0.30 * rnd.random() - 0.12 * q, rnd.uniform(-0.5, 0.5), 0.22 + 0.15 * rnd.random())

def area(loc, to, size, power, col, spread=180):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new("a", l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((SD * 2.6, -1.0, 0.7), (SD * 0.7, 1.3, -0.1), 0.8, 62, (1.0, 0.84, 0.52), 62)     # warm side light on the plant
area((SD * 1.9, 1.5, -0.5), (SD * 0.9, 2.5, -0.2), 0.5, 7.0, (0.10, 0.80, 0.80))          # teal light on the wall behind it
area((-SD * 1.2, 0.2, -0.9), (-SD * 0.7, 2.5, -0.5), 1.0, 15, (0.22, 0.60, 1.0), 110)    # blue wash on the open side
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.04, 0.07, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -5, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = 50; cd.dof.use_dof = True; cd.dof.focus_distance = 5.0; cd.dof.aperture_fstop = 0.26
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.scale
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; r.image_settings.file_format = "PNG"; r.filepath = a.out
bpy.ops.render.render(write_still=True); print("saved", a.out)
