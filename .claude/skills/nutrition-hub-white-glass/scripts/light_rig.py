"""light_rig.py: 14 named lights on a real product, ray traced (R46, owner's reel link, 2027-01-02).

  python3 -m venv bl && bl/bin/pip install bpy pillow          (Blender as a Python module, free, 400 MB)
  bl/bin/python light_rig.py cut.png OUT_DIR [--lights red,blinds] [--w 720 --h 900] [--spp 48] [--keep x0,y0,x1,y1] [--at 0.5]

cut.png: a product_post.py cut-out of a round tub, bottle or jar, seen from the front. Its outline becomes a 3D body and its own photo the
label, so nothing on the label is redrawn. The same tub, room and camera stay; only the lamps change: one picture per light.
Every rig is its lamps: (kind, x, y, z, aim, size, watts, colour). x right, y away from the camera, z up; the tub is 2 high at 0,0.
--at moves the passing light from 0 (left) to 1 (right); render a few values for a clip.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from PIL import Image

W, N, B = "#FFF3E4", "#FFFFFF", "#8FB6FF"
T = (0, 0, 1.05)
# haze = light beams are seen in the air; the world's fill is never fully black, so the label can still be read
RIGS = {
    "high key":      dict(fill=(.5, N), room="#F1F0EC", lamps=[("area", -3, -4, 4, T, 3.5, 420, N), ("area", 3.4, -4, 3, T, 3.5, 300, N), ("area", 0, 2.2, 5.6, (0, 4, .6), 4, 420, N)]),
    "low key":       dict(fill=(.012, B), lamps=[("area", -3.2, -2.4, 2.6, T, 1.1, 190, W), ("area", -3.4, 3.4, 2.4, (0, 5, 1), 1, 40, B)]),
    "top light": dict(fill=(.03, W), haze=.012, lamps=[("spot", 0, -1.0, 5.4, (0, -.35, .5), .3, 5200, "#FFE2B0"), ("area", 0, -5, 2.4, T, 3, 60, "#FFE9C8")]),
    "rim light": dict(fill=(.014, B), haze=.003, lamps=[("area", 0, 6.5, 1.9, (0, 0, 1.2), 2.2, 330, N), ("area", -2.3, 1.7, 2.2, T, .7, 230, N), ("area", 2.3, 1.7, 2.2, T, .7, 230, N), ("area", 0, -5, 2.2, T, 3, 62, N)]),
    "neon":          dict(fill=(.012, "#5522FF"), lamps=[("area", -3.2, -1, 1.5, T, 1.6, 260, "#FF1FA8"), ("area", 3.2, -1, 1.5, T, 1.6, 260, "#00C8FF"), ("area", -3, 3.4, 2, (-1, 6, 1), 2, 190, "#FF1FA8"), ("area", 3, 3.4, 2, (1, 6, 1), 2, 190, "#00C8FF"), ("area", 0, -5, 2, T, 3, 30, N)]),
    "under light": dict(fill=(.010, B), haze=.008, lamps=[("area", 0, -1.45, .05, (0, -.25, 1.5), .9, 150, "#7FB6FF"), ("area", 0, 3, .06, (0, 4, 2), 1, 150, "#3E7CF0")]),
    "silhouette":    dict(fill=(.004, B), haze=.035, lamps=[("area", 0, 5.4, 1.7, (0, 0, 1.3), 2.6, 900, "#3E8CFF")]),
    "golden hour": dict(fill=(.05, "#C98F5A"), haze=.008, lamps=[("sun", -4, -2.2, 1.9, T, .03, 8.5, "#FFB25E"), ("area", 3, -4, 2, T, 3, 60, "#FFD9A8")]),
    "blinds": dict(fill=(.05, B), gobo=True, lamps=[("sun", -4, -4.6, 3.0, T, .012, 8.5, "#FFD79A"), ("area", 1, -5, 2, T, 3, 70, "#FFE6C4")]),
    "candlelight":   dict(fill=(.004, "#FF8A3C"), candles=True, lamps=[("point", -.98, -1.2, .55, T, .10, 42, "#FF8A32"), ("point", 1.0, -1.15, .5, T, .10, 36, "#FF8A32"), ("point", 0, 2.6, .6, T, .2, 40, "#FF7A28")]),
    "moonlight":     dict(fill=(.02, "#1E4FC8"), lamps=[("area", 2.6, -2.2, 4.4, T, 1.6, 330, "#5C93FF"), ("area", -3, 3.5, 4, (0, 5, 1), 2, 220, "#2C66E8")]),
    "passing light": dict(fill=(.008, B), haze=.02, passing=True, lamps=[("spot", 0, -3.4, 2.5, T, .25, 900, "#FFD08A")]),
    "red":           dict(fill=(.02, "#FF1010"), lamps=[("area", -3, -2.6, 2.6, T, 2, 300, "#FF1414"), ("area", 3, 2.6, 2.6, (0, 5, 1), 2.4, 420, "#FF1010"), ("area", 1.5, -5, 2, T, 3, 46, "#FFB0A0")]),
    "volumetric": dict(fill=(.02, B), haze=.042, slats=True, lamps=[("spot", .9, 2.6, 6.4, (-.1, -.3, .4), .05, 15000, "#DDEBFF"), ("area", -2.6, -4, 2.4, T, 2, 210, "#E6EEFF")]),
}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def material(name, col, rough=.5, metal=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def mesh(name, v, f, m, smooth=True, uv=None):
    d = bpy.data.meshes.new(name)
    d.from_pydata(v, [], f)
    if uv is not None:
        u = d.uv_layers.new()
        for lp in d.loops:
            u.data[lp.index].uv = uv[lp.vertex_index]
    if smooth:
        d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    d.materials.append(m)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    return o


def product(path, keep):
    """the photo's outline turned round its middle line; the photo is laid on from the front"""
    im = bpy.data.images.load(str(Path(path).resolve()))
    iw, ih = im.size
    a = np.empty(iw * ih * 4, np.float32)
    im.pixels.foreach_get(a)
    al = a.reshape(ih, iw, 4)[::-1, :, 3] > .5
    x0, y0, x1, y1 = (round(k * s) for k, s in zip(keep, (iw, ih, iw, ih)))
    al = al[y0:y1, x0:x1]
    rows = np.where(al.any(1))[0]
    top, bot = rows[0], rows[-1]
    l = np.array([np.argmax(al[r]) for r in rows], float)
    r = np.array([al.shape[1] - 1 - np.argmax(al[q][::-1]) for q in rows], float)
    cx = np.median((l + r) / 2)
    hw = (r - l) / 2
    q = max(4, len(rows) // 40)                            # the cut's small bumps would read as ridges under a side light; the lid's step stays
    hw = np.array([np.median(hw[max(0, i - q):i + q + 1]) if q < i < len(hw) - q else hw[i] for i in range(len(hw))])
    hw = np.convolve(np.pad(hw, 4, "edge"), np.ones(9) / 9, "valid")
    s = 2.0 / (bot - top)
    pick = np.unique(np.r_[np.linspace(0, len(rows) - 1, 260).astype(int), 0:12, len(rows) - 12:len(rows)])
    n = 128
    v, uv, f = [], [], []
    for q in pick:
        z = (bot - rows[q]) * s + .002
        for k in range(n):
            t = 2 * math.pi * k / n
            x = hw[q] * math.cos(t)
            v.append((x * s, hw[q] * s * math.sin(t), z))
            uv.append(((x0 + cx + x * .992) / iw, 1 - (y0 + rows[q]) / ih))
    for i in range(len(pick) - 1):
        for k in range(n):
            f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)[::-1])
    f += [tuple(range(n))[::-1], tuple((len(pick) - 1) * n + k for k in range(n))]
    m = material("label", "#FFFFFF", .36, coat=.25)
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = im, "EXTEND"
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return mesh("tub", v, f, m, uv=uv)


def ring(y, r, m, thick=.11):
    bpy.ops.mesh.primitive_torus_add(location=(0, y, 1.25), rotation=(math.pi / 2, 0, 0), major_radius=r, minor_radius=thick, major_segments=128, minor_segments=20)
    o = bpy.context.object
    o.scale = (1, 1, 1.25)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.materials.append(m)


def box(x, y, z, sx, sy, sz, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot)
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    o.data.materials.append(m)
    return o


def lamp(k, x, y, z, aim, size, w, col, only):
    d = bpy.data.lights.new("l", {"area": "AREA", "spot": "SPOT", "sun": "SUN", "point": "POINT"}[k])
    d.energy, d.color = w, lin(col)
    if k == "area":
        d.size = size
    elif k == "sun":
        d.angle = size
    else:
        d.shadow_soft_size = size
    if k == "spot":
        d.spot_size, d.spot_blend = math.radians(34), .5
    o = bpy.data.objects.new("l", d)
    o.location = (x, y, z)
    from mathutils import Vector
    o.rotation_euler = (Vector(aim) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    only.append(o)
    return o


def grade(path, name):
    """haze lifts the blacks: put them back to true black and give the light its full range; the hue is not touched"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(float) / 255
    y = im @ [.2126, .7152, .0722]
    lo, hi = np.percentile(y, 1), np.percentile(y, 99.7)
    lo = min(lo, .16) * .92
    k = min(max(.94 / max(hi - lo, .05), 1), 1.45)
    y2 = np.clip((y - lo) * k, 0, None)
    out = im * (y2 / np.maximum(y, 1e-4))[..., None]
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8")).save(path)
    print(f"  grade {name}: black {np.percentile(y, 1) * 255:.0f} -> {np.percentile(y2, 1) * 255:.0f}, white {hi * 255:.0f} -> {min(1, np.percentile(y2, 99.7)) * 255:.0f}, clipped {(out.min(-1) >= 1).mean() * 100:.1f} %")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cut"); ap.add_argument("out")
    ap.add_argument("--lights", default=",".join(RIGS)); ap.add_argument("--w", type=int, default=720); ap.add_argument("--h", type=int, default=900)
    ap.add_argument("--spp", type=int, default=48); ap.add_argument("--keep", default="0,0,1,1"); ap.add_argument("--at", type=float, default=.42); ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args(sys.argv[1:])
    names = [n.strip().replace("-", " ") for n in a.lights.split(",")]
    if set(names) - set(RIGS):
        sys.exit("lights: " + ", ".join(RIGS))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = a.spp, True, .03
    c.use_denoising, c.denoiser, c.max_bounces, c.sample_clamp_indirect, c.volume_bounces = True, "OPENIMAGEDENOISE", 6, 4, 0
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = a.w, a.h, 100
    if a.threads:
        sc.render.threads_mode, sc.render.threads = "FIXED", a.threads
    sc.view_settings.view_transform = "Standard"          # the label keeps its own colours under white light
    product(a.cut, [float(x) for x in a.keep.split(",")])
    wall, floor, end = material("ring", "#D8D4CC", .55), material("floor", "#2A2A2C", .28), material("end", "#1B1B1D", .9)
    for k in range(9):
        ring(1.3 + k * .95, 2.05 + .02 * k, wall)
    box(0, 4, -.06, 40, 40, .1, floor)
    box(0, 13, 3, 40, .2, 14, end)
    cam = bpy.data.cameras.new("c")
    cam.lens, cam.sensor_width, cam.sensor_fit = 84, 36, "HORIZONTAL"
    co = bpy.data.objects.new("c", cam)
    co.location, co.rotation_euler = (0, -6.6, 1.12), (math.radians(89.5), 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for n in names:
        g, only = RIGS[n], []
        for m, dark in ((floor, "#2A2A2C"), (end, "#1B1B1D")):
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(g.get("room", dark)), 1)
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*lin(g["fill"][1]), 1), g["fill"][0]
        for q in g["lamps"]:
            q = list(q)
            if g.get("passing"):
                q[1] = -3.6 + 7.2 * a.at
                q[4] = (-1.3 + 2.6 * a.at, 0, 1.15)
            lamp(*q, only)
        if g.get("gobo"):                                   # a window blind between the sun and the tub
            dark = material("blind", "#050505", 1)
            d = np.array([4, 4.6, -1.95]); d /= np.linalg.norm(d)
            m = np.array([0, 0, 1.05]) - d * 4.2
            for k in range(-9, 10):
                o = box(m[0], m[1], m[2] + k * .34, 9, .012, .13, dark, (0, 0, math.atan2(-4, 4.6)))
                o.visible_camera = False
                only.append(o)
        if g.get("slats"):                                  # leaves over the lamp break the haze into beams
            dark = material("slat", "#020202", 1)
            for k, x in enumerate((-1.02, -.60, -.33, .02, .36, .78, 1.1)):
                o = box(.72 + x * .8, 1.9, 5.15, .13 + .05 * (k % 3), 1.6, .02, dark)
                o.visible_camera = False
                only.append(o)
        if g.get("candles"):
            wax, fire = material("wax", "#F3E3C4", .6), material("fire", "#FFB050", 1, emit=26)
            for x, y, h in ((-1.02, -.75, .34), (-.86, -1.0, .22), (-1.1, -1.05, .14), (.98, -.8, .3), (1.12, -.95, .18), (.84, -1.1, .14)):
                bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=h, location=(x, y, h / 2), vertices=40); q = bpy.context.object; q.data.materials.append(wax); only.append(q)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.026, location=(x, y, h + .07)); q = bpy.context.object; q.scale = (1, 1, 2.1); q.data.materials.append(fire); only.append(q)
        if g.get("haze"):
            m = bpy.data.materials.new("haze")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.remove(nt.nodes["Principled BSDF"])
            s = nt.nodes.new("ShaderNodeVolumeScatter")
            s.inputs["Density"].default_value, s.inputs["Anisotropy"].default_value = g["haze"], .25
            nt.links.new(s.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
            only.append(box(0, 3, 3.5, 12, 18, 7.2, m))
        sc.render.filepath = str(out / (n.replace(" ", "-") + ".png"))
        bpy.ops.render.render(write_still=True)
        grade(sc.render.filepath, n)
        for o in only:
            bpy.data.objects.remove(o, do_unlink=True)
        print("light", n, flush=True)


main()
