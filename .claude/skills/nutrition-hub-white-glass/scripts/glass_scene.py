"""glass_scene.py: the 3D scenes behind bg_glass.py: a real ribbed pane with a scene behind it, ray traced in Blender (2026-12-28).

  scripts/bpy.sh glass_scene.py OUT.exr SAMPLES SCALE LIGHT SCENE      e.g. window.exr 56 75 window light
  (bpy.sh sets up Blender as a Python module once, free; 2027-01-02)

SCENE: light (daylight), shelf, or the dark ones: glow, spikes, wave (2026-12-28). LIGHT: one light alone = one plate: window, window2, lamp, low, strip,
front for light and shelf; main, main2, accent for the dark ones (white, tinted later by bg_glass.py). "" = all together.
About 1.5 minutes a plate at 56 samples and 75 %. To add a scene: a new branch on V, its lights, then one plate per light."""
import bpy, sys, math, random
import numpy as np
out, spp, scale = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); only = sys.argv[4] if len(sys.argv) > 4 else ""
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4); L = lambda h: tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5))+(1,)
def mat(name, col, rough=.4, emit=0, metal=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF") or m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = L(col); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = L(col); b.inputs["Emission Strength"].default_value = emit
    return m
def box(x, y, z, sx, sy, sz, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(m); return o
def tub(x, y, z, r, h, body, lid):
    for (rr, hh, zz, m) in ((r, h, z + h/2, body), (r*1.03, h*.2, z + h*1.1, lid)):
        bpy.ops.mesh.primitive_cylinder_add(radius=rr, depth=hh, location=(x, y, zz), vertices=64); o = bpy.context.object; o.data.materials.append(m)
        bv = o.modifiers.new("b", "BEVEL"); bv.width = .008; bv.segments = 3; bpy.ops.object.shade_smooth()
# the pane: ribs on the front, flat behind; 1.08 x 1.92 = the frame, x right, z up, camera looks along +y
n, w, seg, dep, W2 = 40, .036, 20, .0085, .72; V = sys.argv[5] if len(sys.argv) > 5 else "light"
if V == "spikes": n, w, dep = 48, .030, .0062          # finer, wavy ribs: each one shows the light twice, mirrored, so it ends in points
if V == "fade": n, w, dep = 29, 2 * W2 / 29, .011          # wide round flutes, 37 px at 1080, as the owner's white-to-black reference (2027-01-02)
xs = np.linspace(-W2, W2, n*seg+1); p = (xs + W2) / w % 1; prof = dep * np.sqrt(np.clip(1 - (2*p - 1)**2, 0, 1)) if V != "spikes" else dep * (.5 - .5*np.cos(2*math.pi*p))
if V == "reed":          # fine reeds of uneven width, 4-13 px at 1080, each its own small lens: the room behind smears into streaks (owner's reference, 2027-01-02)
    rng = np.random.default_rng(7); e = [-W2]
    while e[-1] < W2: e.append(min(W2, e[-1] + rng.uniform(.006, .018)))
    xs, prof = [], []
    for a_, b_ in zip(e[:-1], e[1:]):
        q = np.linspace(0, 1, 9)[:-1]; d = (b_ - a_) * rng.uniform(.20, .32); xs += list(a_ + q * (b_ - a_)); prof += list(d * np.sqrt(np.clip(1 - (2*q - 1)**2, 0, 1)))
    xs = np.array(xs + [W2]); prof = np.array(prof + [0.])
if V == "hammered":          # a flat pane: the dimples are in its surface (the bump below), as the owner's black hammered-glass reference (2027-01-02)
    xs = np.linspace(-W2, W2, 9); prof = np.zeros_like(xs)
v = []; f = []
for x, d in zip(xs, prof): v += [(x, -d, -1.2), (x, -d, 1.2)]
k = len(v); v += [(-W2, .02, -1.2), (-W2, .02, 1.2), (W2, .02, -1.2), (W2, .02, 1.2)]
for i in range(len(xs)-1): f.append((2*i, 2*i+2, 2*i+3, 2*i+1))
f += [(k, k+1, k+3, k+2), (0, 1, k+1, k), (k-2, k+2, k+3, k-1), tuple([k, k+2] + [2*i for i in range(len(xs)-1, -1, -1)]), tuple([k+1] + [2*i+1 for i in range(len(xs))] + [k+3])]
me = bpy.data.meshes.new("pane"); me.from_pydata(v, [], f); me.validate(); ob = bpy.data.objects.new("pane", me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); ob.select_set(False)
g = bpy.data.materials.new("glass"); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfGlass"); b.inputs["IOR"].default_value = 1.5; b.inputs["Roughness"].default_value = .10; b.inputs["Color"].default_value = (.93, .97, .96, 1)
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (30, 30, 3); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .004
for a_, b_ in ((tc.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], bp.inputs["Height"]), (bp.outputs[0], b.inputs["Normal"]), (b.outputs[0], o.inputs[0])): nt.links.new(a_, b_)
ob.data.materials.append(g)
# the room behind it: wall, two shelves, plain tubs (no labels, no brands)
wall = mat("wall", "#4A4642", .8); wood = mat("wood", "#3A2618", .45); red = mat("red", "#B00C0C", .3, coat=.5); amber = mat("amber", "#C8762A", .3, coat=.5); white = mat("white", "#E6E4DF", .35, coat=.5); black = mat("black", "#111214", .3, coat=.6)
b.inputs["Roughness"].default_value = {"light": .17, "shelf": .15, "spikes": .07, "reed": .05, "hammered": .04, "fade": .08}.get(V, .12)
if V == "reed": mp.inputs["Scale"].default_value = (160, 160, 1.5); bp.inputs["Strength"].default_value = .06          # finer streaks inside each reed
if V == "hammered":          # beaten dimples about 6 mm across (4-9 px at 1080): Voronoi cells as shallow bowls, a little noise so no two match
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "SMOOTH_F1"; vo.inputs["Scale"].default_value = 150; vo.inputs["Smoothness"].default_value = .8
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = .25; mp.inputs["Scale"].default_value = (1, 1, 1); nz.inputs["Scale"].default_value = 40
    for a_, b_ in ((tc.outputs["Object"], vo.inputs["Vector"]), (nz.outputs[0], mx.inputs[0]), (vo.outputs["Distance"], mx.inputs[2]), (mx.outputs[0], bp.inputs["Height"])): nt.links.new(a_, b_)
    bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .003
def bar(x, y, z, l, r, tilt, m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l, location=(x, y, z), rotation=(0, math.radians(tilt), 0), vertices=96); q = bpy.context.object; q.data.materials.append(m); bpy.ops.object.shade_smooth()
DARK = {"glow": {"main": [(0, -1.0, .62, .52, 0, 1)], "main2": [(.32, -.90, .60, .52, 0, 1)], "accent": [(-.5, -1.25, .45, .36, 0, 1)]},          # x, z, width, height, tilt, strength
        "spikes": {"main": [(.80, -.45, .26, .80, -12, 1), (.05, -.62, .95, .10, 14, .8)], "main2": [(.62, -.30, .24, .75, -20, 1), (.05, -.50, .95, .10, 20, .8)], "accent": [(-.35, .02, .80, .10, -32, .5), (.1, .75, .8, .25, 10, .25)]},
        "wave": {"main": [(.42, .22, .80, .34, 48, 1)], "main2": [(.30, .36, .80, .34, 40, 1)], "accent": [(-.50, -.16, .62, .24, 52, 1)]},
        # the owner's three glass references (2027-01-02), measured: blobs placed where the reference has its lights
        "reed": {"window": [(-.45, .75, .38, .62, 10, 3.0), (-.14, 1.18, .62, .20, 0, 2.2), (-.42, -.78, .34, .30, 0, .3)],          # a bright window top left, a dim floor
                 "lamps": [(x, z, .045, .09, 0, k) for x, z, k in ((.07, .20, 1.8), (.21, .30, 1.8), (.39, .42, 1.8), (.56, .45, 1.6), (.70, .38, 1.4))],          # a row of warm lamps, top right
                 "lamps2": [(x + .07, z + .04, .045, .09, 0, k) for x, z, k in ((.07, .20, 1.8), (.21, .30, 1.8), (.39, .42, 1.8), (.56, .45, 1.6), (.70, .38, 1.4))],
                 "glow": [(x, z, .10, .20, 0, k) for x, z, k in ((-.42, -.18, 1.0), (-.26, -.26, 1.2), (-.10, -.30, 1.1), (.08, -.34, 1.0), (.26, -.37, .9), (.45, -.35, .8), (.63, -.30, .7))]},          # a lower row of copper lamps
        "hammered": {"main": [(-.52, .45, .42, .50, 25, 1), (-.08, .80, .45, .28, 0, .55)], "main2": [(-.40, .35, .42, .50, 25, 1), (.04, .72, .45, .28, 0, .55)],
                     "accent": [(-.42, -.50, .28, .28, 0, .5), (.06, -.90, .30, .20, 0, .3)]},
        "fade": {"main": [], "main2": []}}          # white above, black below: the gradient is drawn below, its edge moves between main and main2
SHEET_Y = {"reed": .55, "hammered": .6, "fade": .7}          # how far the room stands behind the glass: further = more smear
if V in DARK:          # a dark room and soft lights: drawn on a sheet that shines behind the glass. White, so any colour can be mixed in later
    N = 512; X, Z = np.meshgrid(np.linspace(-2.2, 2.2, N), np.linspace(-2.2, 2.2, N)); t = np.zeros((N, N), np.float32)
    for x0, z0, sx, sz, tilt, k0 in DARK[V].get(only, []):
        c0, s0 = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); a0 = (X - x0)*c0 + (Z - z0)*s0; b0 = -(X - x0)*s0 + (Z - z0)*c0; t += k0 * np.exp(-((a0/sx)**2 + (b0/sz)**2) ** (3 if V == "reed" else 1))          # reed: crisp-edged lights, as the reference's
    if V == "fade" and only in ("main", "main2"):          # the light line at 70 % down (main) or a little lower (main2), rising in a soft curve on the right,
        edge = {"main": -.45, "main2": -.60}[only] + .16 * np.exp(-((X - .45) / .22) ** 2)          # which the flutes bend into S shapes, as in the reference
        t += ((.78 + .12 * Z / 1.2 - .06 * X) / (1 + np.exp(-(Z - edge) / .16))).astype(np.float32)          # a gentle fall across the white too, so every flute shows
    im = bpy.data.images.new("t", N, N, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.dstack([t, t, t, np.ones_like(t)]).astype(np.float32).ravel())
    bpy.ops.mesh.primitive_plane_add(size=4.4, location=(0, SHEET_Y.get(V, .9), 0), rotation=(math.pi/2, 0, 0)); m = bpy.data.materials.new("sheet"); m.use_nodes = True; q = m.node_tree; q.nodes.clear()
    ti = q.nodes.new("ShaderNodeTexImage"); ti.image = im; em = q.nodes.new("ShaderNodeEmission"); ou = q.nodes.new("ShaderNodeOutputMaterial"); q.links.new(ti.outputs[0], em.inputs[0]); q.links.new(em.outputs[0], ou.inputs[0]); bpy.context.object.data.materials.append(m)
elif V == "light":          # a pale wall, a dark form leaning in from the right, a red and an amber form, a dark floor: slanted, so each rib bends them into a curve
    pale = mat("pale", "#C9CDCD", .85); ink = mat("ink", "#0B0C0D", .5); box(0, 2.0, 0, 6, .05, 6, pale); bar(1.13, 1.15, .55, 3.6, .42, -27, ink)
    bar(.1, .95, -.98, 4.2, .52, 80, ink); bar(.25, .80, -.36, 2.0, .07, 74, red); bar(-.75, .95, -.40, 1.3, .06, 84, amber); box(0, 1.2, -1.75, 6, 2.2, .9, ink)
else:
    box(0, 1.5, 0, 5, .05, 5, mat("wall2", "#2B2A2A", .8))
    for z in (.30, -.55): box(0, .95, z, 3.6, .42, .03, wood)
    for z, row in ((.315, ((-.62, white), (-.27, black), (.50, amber), (.86, black))), (-.535, ((-.80, black), (-.44, red), (.42, white), (.80, red)))):
        for x, m in row:
            r = .15 + .02 * math.sin(9 * x); tub(x, .92, z, r, .36 + .05 * math.cos(7 * x), m, black)
def area(name, loc, look, size, col, power):
    if only and only != name: return
    l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power; l.color = col; q = bpy.data.objects.new(name, l); sc.collection.objects.link(q); q.location = loc
    from mathutils import Vector; q.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
if V in DARK:
    pass
elif V == "light":
    area("window", (-1.7, .35, 1.3), (.0, 1.9, .3), (1.2, 1.6), (.90, .96, 1), 120); (area("window2", (-.7, .35, 1.7), (.3, 1.9, .3), (1.2, 1.6), (.90, .96, 1), 120) if only else None); area("lamp", (1.6, .3, -.2), (.2, .9, -.45), (.4, .6), (1, .66, .40), 22); area("low", (-.9, .2, -.1), (.1, .85, -.42), (.5, .3), (1, .93, .88), 9)
else:
    area("window", (-1.7, .3, 1.5), (.1, 1.0, .1), (.9, 1.4), (.86, .94, 1), 60); (area("window2", (-.6, .3, 1.7), (.4, 1.0, .1), (.9, 1.4), (.86, .94, 1), 60) if only else None); area("lamp", (1.5, .3, .9), (.2, 1.0, -.3), (.35, .5), (1, .62, .32), 26); area("strip", (-.2, 1.40, 1.0), (.1, .9, -.6), (1.5, .04), (1, .78, .55), 7)
if not only or only == "front":
    area("front", (-1.6, -2.2, 1.8), (0, 0, 0), (.5, 1.8), (.92, .96, 1), 16)
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .012, .014, 1)
if only: sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); co.location = (0, -4.2, 0); co.rotation_euler = (math.pi/2, 0, 0); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = 24 * 4.2 / 1.92; sc.camera = co
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.transmission_bounces = 10; cy.max_bounces = 12; cy.caustics_refractive = True; cy.sample_clamp_indirect = 4
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, scale; sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "16"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
