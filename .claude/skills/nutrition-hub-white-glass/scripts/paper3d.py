"""Depth Paper, step 2 (owner, 2027-01-01): flat SVG pieces become real cut paper, in the same place on screen.
Setup once: uv venv --python 3.13 v && uv pip install --python v/bin/python bpy==5.3.1 shapely (free; about 400 MB)
v/bin/python paper3d.py pieces.json out.png width samples [lx,ly,lz]
Each piece gets thickness, a soft cut edge, paper fibre and a true shadow on the piece under it. 1080 wide, 20 samples: 5-25 s."""
import bpy, json, math, sys, time, random, re
from mathutils import Vector as V
from shapely.geometry import Polygon, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
src, out, W, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); L = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '-.55,.7,.75').split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
lin = lambda x: x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
def rgb(c): return [float(x) for x in re.findall(r'[\d.]+', c)][:4]
def polys(g): return [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) for q in polys(q)]
def area(o): return unary_union([Polygon(s['p']).buffer(0) for s in o if len(s['p']) > 3])
MT = {}
def mat(c, seed):
    k = tuple(round(x) for x in c[:3])
    if k in MT: return MT[k]
    m = bpy.data.materials.new('p'); m.use_nodes = True; n = m.node_tree; b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'); I = b.inputs
    N = n.nodes.new; co = N('ShaderNodeTexCoord'); f1 = N('ShaderNodeTexNoise'); f2 = N('ShaderNodeTexNoise'); f1.inputs['Scale'].default_value = .16; f1.inputs['Detail'].default_value = 7; f1.inputs['Roughness'].default_value = .72; f2.inputs['Scale'].default_value = .012; f2.inputs['Detail'].default_value = 3
    for f in (f1, f2): n.links.new(co.outputs['Object'], f.inputs['Vector'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; base = [lin(x/255) for x in k]
    mx.inputs[6].default_value = [x*.80 for x in base]+[1]; mx.inputs[7].default_value = [min(1, x*1.12+.008) for x in base]+[1]
    ad = N('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = .55; n.links.new(f1.outputs[0], mu.inputs[0]); mv = N('ShaderNodeMath'); mv.operation = 'MULTIPLY'; mv.inputs[1].default_value = .55; n.links.new(f2.outputs[0], mv.inputs[0]); n.links.new(mv.outputs[0], mu.inputs[2]); n.links.new(mu.outputs[0], mx.inputs[0]); n.links.new(mx.outputs[2], I['Base Color'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = 1.6; n.links.new(f1.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs[0], I['Normal']); I['Roughness'].default_value = .92; I['Specular IOR Level'].default_value = .25; I['Sheen Weight'].default_value = .12
    MT[k] = m; return m
random.seed(2); done = []; geo = []; top = 0
for e in json.load(open(src)):
    if e['op'] < .5: continue
    for c, s in ((e['f'], 0), (e['s'], e['w'])):
        if not c: continue
        q = rgb(c)
        if len(q) > 3 and q[3] < .5: continue
        if s:
            if s < 1.5: continue
            g = unary_union([LineString(o['p']+([o['p'][0]] if o['z'] else [])).buffer(s/2, cap_style=1 if e['cap'] == 'round' else 2) for o in e['o'] if len(o['p']) > 1])
        else: g = area(e['o'])
        for cl in e['c']: g = g.intersection(area(cl))
        g = g.simplify(.35)
        for p in polys(g):
            if p.area < 14: continue
            done.append((p, q))
H = []
for i, (p, q) in enumerate(done):                          # a piece lies on the highest piece under it
    z = 0; r = p.buffer(-1.2)
    for (p2, _), (z2, t2) in zip(done[:i], H):
        if z2+t2 > z and p2.intersects(r): z = z2+t2
    t = 15 if p.area > 9000 else 10 if p.area > 1500 else 4; H.append((z+(5 if t > 11 else 2 if t > 5 else .2), t))
for (p, q), (z, t) in zip(done, H):
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; bv = min(3.2, t*.34); cu.extrude = t/2-bv; cu.bevel_depth = bv; cu.bevel_resolution = 4; cu.offset = -bv
    rough = min(1.0, math.sqrt(p.area)/90)
    for rg in [p.exterior, *p.interiors]:
        ls = LineString(rg.coords); n = max(8, int(ls.length/5)); a = random.random()*99; pts = []
        for i in range(n):                                 # scissors never cut a perfect line
            c = ls.interpolate(i/n, normalized=True); w = i*5
            pts.append((c.x+rough*(math.sin(w*.045+a)*1.1+math.sin(w*.13+a*2)*.6+(random.random()-.5)*.7), 1920-c.y+rough*(math.cos(w*.052+a)*1.1+math.sin(w*.17+a*3)*.6+(random.random()-.5)*.7)))
        s = cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = True
        for k, c in zip(s.points, pts): k.co = (*c, 0, 1)
    o = bpy.data.objects.new('p', cu); col.objects.link(o); o.location = (0, 0, z+t/2)
    if p.area > 2500:                                      # big sheets are never perfectly flat
        cx, cy = p.centroid.x, 1920-p.centroid.y; rx, ry = (random.random()-.5)*.03, (random.random()-.5)*.03; o.location = (cx, cy, z+t/2); o.rotation_euler = (rx, ry, 0)
        for s in cu.splines:
            for k in s.points: k.co.x -= cx; k.co.y -= cy
    cu.materials.append(mat(q, 0))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1920; c.sensor_fit = 'VERTICAL'; c.clip_end = 9000; o = bpy.data.objects.new('c', c); col.objects.link(o); o.location = (540, 960, 4000); sc.camera = o
def sun(d, e, a, h): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = a; l.color = h; q = bpy.data.objects.new('s', l); col.objects.link(q); q.rotation_euler = V(d).to_track_quat('Z', 'Y').to_euler()
sun(L, 3.1, .16, (1, .94, .84)); sun((-L[0]*1.5, .25, .32), .55, .3, (.78, .88, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = (.84, .92, 1, 1); b.inputs[1].default_value = .62
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True; cy.max_bounces = 3; cy.diffuse_bounces = 2
sc.render.film_transparent = True; sc.render.resolution_x = W; sc.render.resolution_y = W*16//9; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); print('pieces', len(done), 'highest', round(max(z+t for z, t in H)), 'render %.1f s' % (time.time()-t))
