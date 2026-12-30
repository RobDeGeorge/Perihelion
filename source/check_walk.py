"""Walks a 1.8 m person over the hangar and corridor collision meshes, stairs only, starting on the hangar floor (same rules as walk.rs) and reports which places can be reached."""
import bpy, sys, math
from collections import deque
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
OUT = sys.argv[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import glob, json, os
for fn in glob.glob(f'{OUT}/interior_*_collider.glb')+glob.glob(f'{OUT}/corridors_*_collider.glb')+glob.glob(f'{OUT}/shells_*_collider.glb'): bpy.ops.import_scene.gltf(filepath=fn)
bpy.context.view_layer.update()
v, f = [], []
for o in bpy.data.objects:
    if o.type == 'MESH': k = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; f += [[k+i for i in p.vertices] for p in o.data.polygons]
from placing import room_meshes, placements, SPOTS
for r, n, q, g in room_meshes(OUT): k = len(v); v += q; f += [[k+i for i in p] for p in g]
T = BVHTree.FromPolygons(v, f); G = .36; up = V((0, 0, 1)); key = lambda p: (round(p.x/G), round(p.y/G), round(p.z/1.5))
start = V((14, 208, -60)); seen = {key(start)}; Q = deque([start]); pts = []; fell = 0; EDGE = []
while Q:
    p = Q.popleft(); pts.append(p)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d = V((dx, dy, 0))
        if any(T.ray_cast(p+up*h, d, .35+G)[0] for h in (.62, 1.5)): continue
        q = V((round((p.x+dx*G)/G)*G, round((p.y+dy*G)/G)*G, p.z)); g = T.ray_cast(q+up*.95, -up, 60)[0]
        if g is None: fell += 1; continue
        if g.z > p.z+.45: continue
        if g.z < p.z-.45: fell += 1; continue
        if T.ray_cast(g+up*.1, up, 1.75)[0]: continue            # head room
        q.z = g.z
        EDGE.append((key(p), key(q)))
        if key(q) not in seen: seen.add(key(q)); Q.append(q)
if len(sys.argv) > 2: import pickle; pickle.dump(([tuple(p) for p in pts], [key(p) for p in pts], EDGE), open(sys.argv[2], 'wb')); print('walk saved', len(pts), len(EDGE))      # for check_routes.py
bad = 0; shut = []                      # every corridor must be clear from end to end
for d in json.load(open(f'{OUT}/layout.json')):
    for p, w, loop in d['paths']:
        for a, b in zip(p, p[1:]+(p[:1] if loop else [])):
            a, b = V((*a, d['floor'])), V((*b, d['floor'])); t = (b-a).normalized(); s_ = V((-t.y, t.x, 0)); L = (b-a).length
            for m in range(int((L-.8)/2)+1):                    # 2 m at a time, something in the way is fine if there is room beside it
                n_ = min(2., L-.8-2*m); lanes = [i*(w/2-.4)/3 for i in range(-3, 4)]; hit = [next((q for h in (.5, 1.2, 2.0) for q in [T.ray_cast(a+t*(.4+2*m)+s_*off+up*h, t, n_)[0]] if q), None) for off in lanes]
                if n_ > .1 and all(hit): shut.append((d['section'], d['floor'], [round(e, 1) for e in hit[3]]))
bad += len(shut); print('corridors blocked', len(shut), shut[:6])
for n, (x, y, z) in {**{f'propellant hall {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'way in': (60, -302, 0), 'desk': (68.6, -298.6, 0), 'hull side': (77.4, -280, 0), 'forward': (51, -222.8, 0), 'stairs': (46.8, -261, 0), 'top': (60, -298, 24), 'top forward': (51, -222.8, 24), 'under the big tank': (55, -276, -36), 'floor forward': (47, -218, -36), 'kiosk': (63, -255, -36), 'landing': (43.8, -269.4, -20)}.items()}, 'inside Henry III': (-48, -231, 0), 'shield tank tunnel': (16.5, -376, 39), 'shield tank dome': (20, -341, 39), 'shield tank end room': (18.6, -311, 39), 'cistern way in': (19.6, -386, -48), 'cistern way in P': (-19.6, -386, -48), 'cistern middle': (0, -354, -48), 'cistern fore': (0, -307.6, -48), 'cistern corner': (57.5, -306.5, -48), 'cistern corner P': (-57.5, -381, -48), 'oxygen, upper gallery S': (37.6, -297.3, 24), 'oxygen, upper gallery P': (-37.6, -297.3, 24), 'oxygen, upper gallery forward': (0, -279.2, 24), 'oxygen, upper floor': (13, -297.6, 8), 'oxygen, under the eight': (0, -288, 8), 'oxygen, lower S': (37, -297.4, -36), 'oxygen, lower P': (-37, -297.4, -36), 'oxygen, lower back': (37.4, -279, -36), **{f'nacelle {k} {"SP"[sx < 0]}': (sx*(166+x), y, z) for sx in (1, -1) for k, (x, y, z) in {'way in': (-79.6, -371., 0), 'first landing': (-63.5, -376.6, -4), 'second landing': (-45, -380.8, -8), 'walkway inboard': (-20, -300, -12), 'walkway outboard': (20, -225, -12), 'bridge': (0, -314, -12), 'fore end': (-20, -156, -12), 'aft end': (20, -425, -12), 'floor aft': (-14, -400, -36), 'floor under a ring': (0, -276.5, -36), 'floor outboard': (15, -240, -36), 'floor fore': (-15, -158, -36)}.items()}, **{f'spine bay {i+1} {k} {"SP"[sx < 0]}': (sx*x, y+c, z) for sx in (1, -1) for i, c in enumerate((-148, -98, -48, 2, 52, 102)) for k, (x, y, z) in {'door': (4.2, 0, 0), 'gallery': (4.8, -18, 0), 'berth': (19.6, 0, 0), 'walkway': (19.6, 16, 0), 'floor': (7.4, -14, -12), 'forward floor': (10.4, 23, -12), 'under the gallery': (4.4, 8, -12), 'lower berth': (18.4, 6.4, -12)}.items()}, **{f'{n} plant {k} {"SP"[sx < 0]}': (sx*x, y, z) for n, f, g in (('upper', 32, 39), ('lower', -48, -42)) for sx in (1, -1) for k, (x, y, z) in {'door': (7.2, -420, f), 'forward': (20, -391.5, f), 'outboard': (39.8, -395, f), 'aft corner': (38, -423.4, f), 'middle': (10.8, -406, f), 'gallery': (25, -390.4, g), 'gallery aft': (41.6, -418, g), 'desk': (3.4, -391, g)}.items()}, **{f'cargo {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'door': (4.6, 313.5, 0), 'street': (11, 313.5, 0), 'ramp': (26, 313.5, 2), 'outboard': (42, 313.5, 4), 'apron': (12, 279.5, 4), 'forward': (6.5, 347, 4), 'under the street': (9, 313.5, -4), 'aft canyon': (18.3, 290, -4), 'forward canyon': (31.3, 340, -4)}.items()}, 'reactor gallery to engines': (17, -382, 0), **{f'engine {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'door': (17, -390, 0), 'desk': (36, -390, 0), 'outboard gallery': (75, -416, 0), 'inboard gallery': (8, -418, 0), 'bridge in': (22.5, -407, 0), 'bridge out': (49.5, -407, 0), 'floor': (36, -393, -28), 'pumps': (57.5, -407, -28), 'capacitors': (17.5, -416, -28), 'crossing': (3, -390.5, 0)}.items()}, **{f'vehicle hold {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'door': (8.5, 201.4, -24), 'middle': (30, 215, -24), 'crossing': (3, 232, -24), 'forward': (44.5, 240, -24), 'gallery': (68, 200, -16), 'aft': (36, 180, -24)}.items()}, **{f'water tank {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'door': (51, 201.4, 4), 'pumps': (54, 178, 4), 'forward': (54, 244, 4), 'top of the stairs': (54, 244, 15), 'balcony aft': (56, 191.5, 15), 'viewpoint': (80, 246, 15), 'end of the walk': (80, 212, 15), 'platform': (69, 261, 15), 'refuge': (49, 214.5, 4), 'upper refuge': (49, 244, 15)}.items()}, 'water tank, dry cell': (70, 227.6, 4), 'water tank, staging': (67.2, 216, 6.56), 'water tank, robot bay': (74, 219, 4), 'water tank, scaffold bay': (78, 232, 4), 'water tank, beach bay': (74, 236, 4), 'freight lift, lower gate': (23, 264, -24), 'freight lift, upper gate': (23, 280.1, 4), 'dispatcher': (34.5, 259.5, -24), **{f'sensor bay {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'way in': (26, 388, 0), 'gallery': (30, 398, 0), 'platform': (23.6, 415.4, 0), 'catwalk': (19.4, 440, 0), 'floor': (29.5, 414, -8), 'under the gallery': (20.6, 420, -8), 'middle': (28.6, 438, -8), 'nose': (25, 467.5, -8), 'refuge': (30, 459, -8), 'pressure door': (26, 392, 0)}.items()}, **{f'fore stores {k}': p for k, p in {'way S': (38.5, 174, -24), 'way P': (-38.5, 174, -24), 'aisle': (0, 166.5, -24), 'kit': (-24, 162, -24), 'sun': (-44.6, 160, -24), 'drawers': (28, 158.4, -24), 'behind the wheel': (44, 158, -24), 'counter': (2, 170.2, -24), 'upstairs': (34, 160.5, -18.5), 'lost property': (17, 161.5, -18.5), 'glue': (40.4, 169, -24)}.items()}, **{f'cold store {k}': p for k, p in {'door S': (44.5, 268, -24), 'door P': (-44.5, 268, -24), 'way S': (44.5, 264, -24), 'behind the lift': (23, 282.5, -24), 'avenue': (-6.5, 300, -24), 'people aisle': (21.8, 303, -24), 'outboard': (38, 318, -24), 'fish': (-31, 296, -24), 'ice cream': (-25, 316, -24), 'warm room': (-36, 270, -24), 'igloo': (-23.5, 274.2, -24), 'platform': (-5, 323.5, -20), 'vault': (3, 334, -20), 'vault aisle': (-11.6, 345, -20), 'vault end': (0, 349.5, -20)}.items()}, **{f'heat {k} {"SP"[sx < 0]}': (sx*x, y, z) for sx in (1, -1) for k, (x, y, z) in {'hot door': (38.5, -329, 0), 'hot desk': (70, -305, 0), 'bridge': (60, -325, 0), 'outer gallery': (81.5, -325, 0), 'under the spar': (52, -343.6, 0), 'hot floor': (60, -338, -24), 'pump': (60, -311, -24), 'nook': (77, -337.4, -24), 'cold door': (38.5, -369, 0), 'coats': (39.4, -362, 0), 'cold outer gallery': (81.5, -380, 0), 'cold aisle': (60, -382.6, -24), 'between plates': (61.5, -370, -24), 'far corner': (79, -381, -24)}.items()}, **{f'fabrication {k}': p for k, p in {'pit starboard': (6, 170, 0), 'pit port': (-6, 170, 0), 'middle': (0, 162, 4), 'aft aisle port': (-20.5, 156.6, 4), 'aft aisle starboard': (20.5, 157.2, 4), 'mill': (-33.8, 171, 4), 'furnace': (-34.8, 182.4, 4), 'reject': (-13.6, 182.5, 4), 'robots': (32, 179.4, 4), 'printer': (40.4, 164.5, 4), 'plates': (42.5, 175, 4), 'tea': (7.3, 182.6, 4), 'control room': (0, 188.9, 10)}.items()}, 'cargo dispatch': (-25.4, 270, 4), 'cargo lost property': (-41, 270, 4), 'cargo den': (-13.1, 299, -3.9), 'pad 1': (17, 199, -60), 'pad 3': (20, 235, -60), 'cargo alcove aft': (33, 184, -60), 'ready room': (4, 196, -60), 'passage': (0, 217, -60), 'workshop': (4, 232, -60), 'bay B': (-14, 217, -60), 'bay B pad 6': (-20, 235, -60), 'stair landing A': (18.4, 187.8, -56), 'gallery A': (9.4, 200, -52), 'gallery A forward': (28, 246.6, -52), 'control room': (0, 212, -52), 'gallery B': (-9.4, 220, -52), 'gallery B forward': (-28, 246.6, -52), 'reactor gallery': (8, -306, 0), 'reactor gallery port': (-32, -330, 0), 'round the core': (0, -328.6, 0), 'behind the core': (0, -359.4, 0), 'watch cabin': (0, -381.6, 0), 'starboard stairs, half way': (28.6, -350.0, -16), 'port stairs, half way': (-28.6, -350.0, -16), 'reactor floor aft': (-6, -377, -32), 'reactor floor forward': (0, -308, -32), 'turbine 1': (15.8, -321, -32), 'cabinets': (31.5, -330, -32), 'lockers': (-18, -308, -32), 'garden, starboard door': (30, 207, 0), 'garden, port door': (-30, 207, 0), 'garden tunnel starboard': (12, 232, 0), 'garden ridge path, riser 1': (-6.3, 217.3, 3.7), 'garden ridge path, riser 2': (-6.3, 257.6, 3.7), 'garden between riser and stair': (0, 217.3, 3.7), 'garden tunnel port': (-12, 232, 0), 'jetty': (25, 239, .3), 'lookout': (39.6, 258, 4.7), 'top of the ridge': (-2.6, 240, 3.6), 'bandstand': (20.6, 212.6, .7), 'greenhouse': (-23.1, 217, .1), 'orchard': (-24, 246, 0), 'behind the wheat': (-30, 262, 0)}.items():
    d = min((V((x, y, z))-p).length for p in pts); ok = d < .8; bad += not ok; print(f'{"ok  " if ok else "FAIL"} {n:20s} nearest {d:.2f} m')
P = json.load(open(f'{OUT}/deck_plan.json')); grid = {}
for p in pts: grid.setdefault((round(p.x/2), round(p.y/2), round(p.z/4)), []).append(p)
far = []
for r in P['rooms']:
    if 'door' not in r: continue
    q = V((r['door'][0], -r['door'][2], r['door'][1])); c = [p for i in (-1, 0, 1) for j in (-1, 0, 1) for p in grid.get((round(q.x/2)+i, round(q.y/2)+j, round(q.z/4)), [])]
    d = min(((p-q).length for p in c), default=99)
    if d > 1.75: far.append((r['id'], r['type'], round(d, 1)))
bad += len(far); print('room doors reached on foot', sum('door' in r for r in P['rooms'])-len(far), 'not reached', len(far), far[:20])
shut_in = []
for r, t, m in placements(OUT):
    for n, q in SPOTS[r['type']].items():
        q = m @ V(q); c = [p for i in (-1, 0, 1) for j in (-1, 0, 1) for p in grid.get((round(q.x/2)+i, round(q.y/2)+j, round(q.z/4)), [])]
        if min(((p-q).length for p in c), default=99) > .45: shut_in.append((r['id'], n))
bad += len(shut_in); print('places inside furnished rooms not reached', len(shut_in), shut_in[:8])
from shapely.geometry import Polygon, Point
jam = []; share = []
for r in P['rooms']:                    # rooms that take the shape of the hull: past the door, and how much of the floor can be walked on
    if not r.get('shaped'): continue
    g = Polygon([(q[0], -q[2]) for q in r['footprint']]); x0, y0, x1, y1 = g.bounds; c = [p for i in range(round(x0/2)-1, round(x1/2)+2) for j in range(round(y0/2)-1, round(y1/2)+2) for p in grid.get((i, j, round(r['floor_y']/4)), []) if g.contains(Point(p.x, p.y)) and abs(p.z-r['floor_y']) < .5]; q = len(c)*G*G/g.area; share.append(q)
    if len(c) < 3 and 'riser' not in r['type']: jam.append((r['id'], r['type'], len(c)))
bad += len(jam); print('shaped rooms entered', len(share)-len(jam), 'not entered', len(jam), jam[:12], 'median floor free', round(sorted(share)[len(share)//2], 2))
print('cells', len(pts), 'x', round(min(p.x for p in pts), 1), round(max(p.x for p in pts), 1), 'z', sorted({round(p.z) for p in pts}), 'steps over a drop', fell); sys.exit(bad > 0)
