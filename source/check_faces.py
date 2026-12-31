"""Engines draw one side of a face. From places a person can stand, every surface in sight must show its front.
usage: python check_faces.py <outdir>"""
import bpy, sys, json, glob, math, random
from collections import Counter
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from shapely.geometry import Polygon, Point
from shapely.ops import nearest_points
OUT = sys.argv[1]; L = json.load(open(f'{OUT}/layout.json')); R = random.Random(4); worst = 0
spots = [(V((*V(a).lerp(V(b), t), d['floor']))) for d in L for p, w, loop in d['paths'] for a, b in zip(p, p[1:]+(p[:1] if loop else [])) for t in [(i+.5)/max(1, int((V(b)-V(a)).length/6)) for i in range(max(1, int((V(b)-V(a)).length/6)))]]
import corridors as K
for n, (x0, y0, x1, y1), z0, z1 in K.core_boxes():
    if n.startswith('Stairs'): spots += [V(((x0+x1)/2+s*.65, y, z)) for z in range(z0, z1+1, 4) for s in (-1, 1) for y in ((y0+.5 if K.CORES[n[7:]].get('turn') else y1-.5) if n[7:] in K.CORES else y1-.5,)]
spots += [V((x, y, z)) for x, y, z in ((14, 208, -60), (36, 226, -60), (26, 222, -60), (-26, 217, -60), (0, 200, -60), (0, 217, -60), (5.5, 234, -60), (0, 217, -52), (9.4, 192, -52), (20, 250-3, -52))]
spots += [V(p) for p in ((8, -306, 0), (-32, -330, 0), (0, -328.4, 0), (0, -359.6, 0), (0, -381.4, 0), (5.5, -378, 0), (28.6, -350, -16), (-12, -378, -32), (0, -308, -32), (15.5, -321, -32), (30.5, -330, -32), (-18, -308, -32), (-14.5, -366, -32), (26.5, -364, -32)) for _ in range(5)]
spots += [V(p) for p in ((30, 207, 0), (-30, 207, 0), (12, 232, 0), (-12, 232, 0), (25, 239, .3), (39.6, 257.6, 4.7), (-2.6, 208, 3.7), (-2.6, 240, 3.7), (20.6, 212.6, .7), (-23.1, 217, .1), (-24, 246, .1), (-30, 262, .1), (-39.4, 213, .1), (20, 246, .3), (34, 224, .4)) for _ in range(5)]
import placing
spots += [V(p) for p in ((0, 270, 4), (0, 320, 4), (3, 347, 4), (-25.4, 271, 4), (23, 276, 4), (43, 300, 4), (-43, 330, 4), (9, 313, 0), (-9, 313, 0), (8, 314, -4), (18.3, 285, -4), (18.3, 332, -4), (-18.3, 295, -4), (-13.1, 299, -3.9), (-30, 349, 4), (26, 313.5, 2)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((17, -386, 0), (17, -391, 0), (36, -389.5, 0), (75, -400, 0), (8, -412, 0), (48.9, -407, 0), (1, -390.5, 0), (36, -393, -28), (57.5, -407, -28), (17.8, -413, -28), (36, -410, -28), (47, -422, -28), (12, -402.8-.8, -16)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((8.5, 201.4, -24), (30, 215, -24), (3, 232, -24), (44.5, 240, -24), (68, 200, -16), (36, 180, -24)) for _ in range(5)]+[V(q) for q in ((23, 264, -24), (20, 274, -24.3), (34.5, 259.5, -24)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((26, 388, 0), (30, 398, 0), (23.6, 415.4, 0), (19.4, 440, 0), (29.5, 414, -8), (20.6, 420, -8), (28.6, 438, -8), (36, 399, -8), (24, 448, -8), (25, 467.5, -8), (30, 459, -8), (27.6, 457, -8), (26, 391, 0)) for _ in range(5)]
spots += [V(q) for q in ((38.5, 174, -24), (-38.5, 174, -24), (0, 166.5, -24), (-24, 162, -24), (-44.6, 160, -24), (-7, 162, -24), (9.5, 163, -24), (28, 158.4, -24), (25, 160.4, -24), (44, 158, -24), (2, 170.2, -24), (34, 160.5, -18.5), (17, 161.5, -18.5), (22, 166.5, -24), (40.2, 169, -24)) for _ in range(5)]
spots += [V(q) for q in ((44.5, 268, -24), (-44.5, 268, -24), (44.5, 264, -24), (23, 282.5, -24), (-6.5, 300, -24), (6.5, 296, -24), (21.8, 303, -24), (38, 318, -24), (-31, 296, -24), (-25, 316, -24), (-36, 270, -24), (-5, 323.5, -20), (0, 327, -20), (3, 334, -20), (-11.6, 345, -20), (0, 349.5, -20)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((35.5, -329, 0), (38.5, -329, 0), (70, -305, 0), (60, -325, 0), (81.5, -325, 0), (60, -338, -24), (60, -311, -24), (77, -337.4, -24), (35.5, -369, 0), (39.4, -362, 0), (81.5, -380, 0), (60, -382.6, -24), (61.5, -370, -24)) for _ in range(5)]
spots += [V(q) for q in ((6, 170, 0), (-6, 170, 0), (0, 162, 4), (-20.5, 156.6, 4), (20.5, 157.2, 4), (-33.8, 171, 4), (-34.8, 182.4, 4), (-13.6, 182.5, 4), (32, 179.4, 4), (40.4, 164.5, 4), (42.5, 175, 4), (7.3, 181.9, 4), (0, 188.9, 10)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((51, 201.4, 4), (54.6, 178, 4), (54, 190, 4), (54, 212, 4), (54, 229, 4), (54, 244, 4), (51.2, 234, 9.5), (54, 244, 15), (56, 192, 15), (56, 230, 15), (70, 212, 15), (80, 212, 15), (80, 246, 15), (70, 229, 15), (70, 252, 15), (69, 260.5, 15)) for _ in range(5)]+[V(q) for q in ((60.6, 227.6, 4), (72, 219, 4), (80, 240, 4), (84, 216, 4), (78, 232, 4), (67.2, 230, 6.56)) for _ in range(5)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for f, g in ((32, 39), (-48, -42)) for x, y, z in ((7.2, -420, f), (20, -391.5, f), (39.8, -395, f), (38, -423.4, f), (10.8, -406, f), (28, -402, f), (25, -390.4, g), (41.6, -418, g), (3.4, -391, g)) for _ in range(5)]
spots += [V((sx*x, y+c, z)) for sx in (1, -1) for c in (-148, -98, -48, 2, 52, 102) for x, y, z in ((4.2, 0, 0), (5, -14, 0), (12, 0, 0), (19.6, 12, 0), (7.4, -14, -12), (10.4, 23, -12), (4.4, 8, -12), (18.4, 6.4, -12)) for _ in range(3)]
spots += [V((sx*x, y, z)) for sx in (1, -1) for x, y, z in ((60, -302, 0), (68.6, -298.6, 0), (77.4, -280, 0), (51, -222.8, 0), (46.8, -261, 0), (60, -298, 24), (47, -270, 24), (51, -222.8, 24), (55, -276, -36), (47, -218, -36), (63, -255, -36), (74, -296, -36), (43.8, -269.4, -20)) for _ in range(5)]+[V(q) for q in ((16.5, -386, 39), (16.5, -376, 39), (20, -341, 39), (11, -348, 39), (16.5, -325, 39), (18.6, -311, 39), (19.6, -386, -48), (0, -354, -47.8), (0, -307.6, -47.8), (57.5, -306.5, -48), (-57.5, -381, -48), (30, -340, -48), (-30, -354, -47.8), (37.6, -297.3, 24), (-37.6, -297.3, 24), (0, -279.2, 24), (0, -298.4, 24), (13, -297.6, 8), (-13, -293, 8), (37, -281, 8), (0, -296.8, 8), (37, -297.4, -36), (-37, -297.4, -36), (0, -297.2, -36), (37.4, -279, -36), (40.5, -297.3, -36), (-48, -231, 0), (-53.5, -229, 0)) for _ in range(5)]
spots += [V((sx*(166+x), y, z)) for sx in (1, -1) for x, y, z in {'way in': (-79.6, -371., 0), 'first landing': (-63.5, -376.6, -4), 'second landing': (-45, -380.8, -8), 'walkway inboard': (-20, -300, -12), 'walkway outboard': (20, -225, -12), 'bridge': (0, -314, -12), 'fore end': (-20, -156, -12), 'aft end': (20, -425, -12), 'floor aft': (-14, -400, -36), 'floor under a ring': (0, -276.5, -36), 'floor outboard': (15, -240, -36), 'floor fore': (-15, -158, -36)}.values() for _ in range(5)]
base = len(spots); ONE = {}; [ONE.setdefault((t['file'], r['variant'], tuple(r['shut'])), r['id']) for r, t, m in placing.placements(OUT)]; ONE = set(ONE.values())      # what is seen: one of each room, setting and set of shutters; the rest are copies
spots += [(r['id'], m @ V(q)) for i, (r, t, m) in enumerate(placing.placements(OUT)) for q in placing.spots(r).values()]
inside = []                                                                                # shaped rooms: a step in from the door
for r in json.load(open(f'{OUT}/deck_plan.json'))['rooms']:
    if r.get('shaped'):
        P = Polygon([(p[0], -p[2]) for p in r['footprint']]).buffer(0); o = Point(r['door'][0], -r['door'][2]); q = P.buffer(-.7); q = q if not q.is_empty else P.buffer(-.35)
        if not q.is_empty: q = nearest_points(q, o)[0]; inside.append(V((q.x, q.y, r['floor_y'])))
for kind, sel in (('collision', '_collider.glb'), ('visible', '')):
    if len(sys.argv) > 2 and sys.argv[2] != kind: continue      # 'collision' or 'visible' alone, to run the two side by side
    from placing import room_meshes, placements
    trees = []; v, f, own = [], [], []                                                     # one tree for every 1.5 million faces, so the lists stay short; a ray takes the nearest hit of all trees
    def full(least=1500000):
        global v, f, own
        if len(f) >= least: trees.append((BVHTree.FromPolygons(v, f), own)); v, f, own = [], [], []
    for r, n, q, g in room_meshes(OUT, not sel):
        if n != 'WashDoor' and (sel or r['id'] in ONE): k = len(v); v += [tuple(p) for p in q]; f += [tuple(k+i for i in p) for p in g]; own += ['room '+n]*len(g); full()
    for name in sorted(glob.glob(f'{OUT}/corridors_*.glb')+glob.glob(f'{OUT}/interior_*.glb')+glob.glob(f'{OUT}/shells_*.glb')):
        if name.endswith('_collider.glb') != bool(sel): continue
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=name); bpy.context.view_layer.update(); seen = Counter()
        for o in bpy.data.objects:
            if o.type != 'MESH' or 'Containment' in o.name: continue
            seen[o.data.name] += 1
            if 'shells_crops' in name and seen[o.data.name] > 3: continue                  # plants: three copies of each will do
            k = len(v); v += [tuple(o.matrix_world @ q.co) for q in o.data.vertices]; f += [tuple(k+i for i in p.vertices) for p in o.data.polygons]; own += [o.name]*len(o.data.polygons); full()
    full(1); bad = Counter(); miss = Counter(); where = {}; n = 0
    def cast(o, d):
        best = (None, None, None, 1e9)
        for T, names in trees:
            h = T.ray_cast(o, d, best[3])
            if h[2] is not None and h[3] < best[3]: best = (h[0], h[1], names[h[2]], h[3])
        return best
    for s in spots[:base]+[q for i, q in spots[base:] if sel or i in ONE]+([] if sel else inside):
        for _ in range(90):
            a, b = R.uniform(0, 2*math.pi), R.uniform(-.95, .95) if not sel else R.uniform(-.9, -.1); d = V((math.cos(a)*math.sqrt(1-b*b), math.sin(a)*math.sqrt(1-b*b), b)); q, m, i, _ = cast(s+V((0, 0, 1.55)), d); n += 1
            if i is None: miss['space'] += 1
            elif m.dot(d) > 1e-4 and not any(e[1].dot(d) < 0 for T, _ in trees for e in T.find_nearest_range(q, 2e-3)): bad[i] += 1; where[i] = ([round(x, 2) for x in q], [round(x, 2) for x in m], [round(x, 1) for x in s])
    print(kind, 'rays', n, 'show a back face', sum(bad.values()), [(k, c, where[k]) for k, c in bad.most_common(8)], 'see out', sum(miss.values())); worst += sum(bad.values()) > n/2000      # glass, cloth and rails are modelled as two faces back to back and are not counted
sys.exit(bool(worst))
