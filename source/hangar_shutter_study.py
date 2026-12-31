"""Picture only: the mouths of the hangar today, with the panels open and shut (sheet A-845). Builds nothing into the ship. usage: python hangar_shutter_study.py outdir"""
import bpy, sys, math
from mathutils import Vector as V
import os; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../bevy_demo/assets/ships/'); out = sys.argv[1]; want = sys.argv[2].split(',') if len(sys.argv) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A+'perihelion_lod0.glb'); hullobs = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A+'interior_hangar.glb'); sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith('HangarDressing'): o.hide_render = True
ins = [o for o in bpy.data.objects if o not in hullobs and o.type == 'MESH']; import numpy as np
P = np.array([o.matrix_world @ V(c) for o in ins for c in o.bound_box]); print('interior', P.min(0).round(1), P.max(0).round(1), flush=True)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.10, .11, .14, 1); b.inputs[1].default_value = 1
def sun(d, e, c): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .01; o = bpy.data.objects.new('s', l); o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
sun((-.75, -.3, -.3), 3.2, (1, .97, .93)); sun((.5, .7, .35), 1., (.6, .7, 1))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.clip_end = 9000; cam.data.clip_start = .3; sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 1000, 600; sc.render.film_transparent = True
def mat(n, c, r=.5, m=0.):
    x = bpy.data.materials.new(n); x.use_nodes = True; q = next(k for k in x.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (*c, 1); q.inputs['Roughness'].default_value = r; q.inputs['Metallic'].default_value = m; return x
WALL, PAN, DARK, FRAME, SEAL = mat('w', (.80, .80, .78), .55), mat('p', (.36, .38, .41), .6, .3), mat('d', (.02, .02, .025), .9), mat('f', (.30, .31, .33), .5, .5), mat('s', (.06, .06, .06), .8)
# the mouth, as cad/arch_locks.py of the drawings session reads it from build_hangar.py
F0, TOP, YA, YB = -60., -42.8, 186., 248.; edge = lambda y: 41.6-(y-YA)*.1; slope = lambda y, z: 52-(y-172)*.1-9*(-33-z)/32; OPEN = (190., 244.); PW, PT, PL = 3., .9, 18.3; PITCH = PW*PL/(TOP-F0); SH = (PL**2-(TOP-F0)**2)**.5
def solid(name, quads, m, grp):
    """quads: list of 8 corners (bottom 4, top 4)"""
    v, f = [], []
    for q in quads: b = len(v); v += q; f += [(b, b+1, b+2, b+3), (b+7, b+6, b+5, b+4), (b, b+4, b+5, b+1), (b+1, b+5, b+6, b+2), (b+2, b+6, b+7, b+3), (b+3, b+7, b+4, b)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); me.materials.append(m)
    for sx in (1, -1): o = bpy.data.objects.new(name, me); o.scale = (sx, 1, 1); sc.collection.objects.link(o); grp.append(o)
def slab(ya, yb, t, d=.6, lo=0., hi=0., gap=0.):
    """piece of the wall in the mouth between ya and yb, t thick, its outer face d inside the line of the field"""
    ya, yb = ya+gap, yb-gap; f = lambda y, z, k: (edge(y)+(slope(y, TOP)-.45-edge(y))*(z-F0)/(TOP-F0)-d-k, y, z); za, zb = F0+lo, TOP-hi
    return [f(ya, za, 0), f(yb, za, 0), f(yb, za, t), f(ya, za, t), f(ya, zb, 0), f(yb, zb, 0), f(yb, zb, t), f(ya, zb, t)]
fixed, shut, opened = [], [], []
for g in (fixed,):
    for a, b in ((YA+.5, OPEN[0]), (OPEN[1], YB-.5)):
        solid('end', [slab(a, b, PT, .15, gap=.0)], WALL, g); solid('endframe', [slab(a-.0, b, .12, .05, hi=z1, lo=z0) for z0, z1 in ((0, 17.0), (17.0, 0))]+[slab(y-.1, y+.1, .12, .05) for y in (a+.1, b-.1)], FRAME, g)
        solid('endjoint', [slab(a, b, .05, .12, lo=z-.04, hi=17.2-z-.04) for z in (4.3, 8.6, 12.9)], DARK, g)
    for y in OPEN: solid('slot', [slab(y-.5 if y == OPEN[0] else y-.5, y+.5, 3., 0.62)], DARK, opened)      # where the panels go round the corner
solid('panels', [slab(OPEN[0]+PW*i, OPEN[0]+PW*(i+1), PT, gap=.03) for i in range(18)], PAN, shut); solid('gaps', [slab(OPEN[0], OPEN[1], .3, .75)], DARK, shut)
solid('seal', [slab(OPEN[0], OPEN[1], .1, .55, hi=z1, lo=z0) for z0, z1 in ((0, 17.05), (17.05, 0))]+[slab(y-.08, y+.08, .1, .55) for y in OPEN], SEAL, shut)
solid('ribs', [slab(OPEN[0]+.1, OPEN[1]-.1, .08, .52, lo=z-.1, hi=17.2-z-.1) for z in (5.7, 11.5)], FRAME, shut)
for st, y, n in ((True, OPEN[0], 10), (False, OPEN[1], 8)):      # parked: each half stands across the bay behind its fixed end, leaning as in the mouth
    x = edge(y)-.3; ya, yb = (y-PT-.2, y-.2) if st else (y+.2, y+PT+.2)
    solid('parked', [[(x-(k+1)*PITCH+.04, ya, F0), (x-k*PITCH-.04, ya, F0), (x-k*PITCH-.04, yb, F0), (x-(k+1)*PITCH+.04, yb, F0), (x-(k+1)*PITCH+.04+SH, ya, TOP), (x-k*PITCH-.04+SH, ya, TOP), (x-k*PITCH-.04+SH, yb, TOP), (x-(k+1)*PITCH+.04+SH, yb, TOP)] for k in range(n)], PAN, opened)
lamp = bpy.data.lights.new('f', 'POINT'); lamp.shadow_soft_size = 5; lo = bpy.data.objects.new('f', lamp); sc.collection.objects.link(lo)
VW = dict(near=((150, 275, -92), (40, 217, -50), 34, 9e5), far=((420, 430, -170), (20, 215, -40), 60, 0), inside=((11.5, 228, -55.5), (40, 196, -52), 20, 0))
for state, on in (('today', ()), ('open', fixed+opened), ('shut', fixed+shut)):
    for o in fixed+shut+opened: o.hide_render = o not in on
    for k, (p, t, f, e) in VW.items():
        if want and f'{state}_{k}' not in want: continue
        if k == 'inside' and state != 'open' and not want: continue
        cam.location = p; lo.location = p; lamp.energy = e; cam.data.lens = f; cam.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{out}/{state}_{k}.png'; bpy.ops.render.render(write_still=True)
