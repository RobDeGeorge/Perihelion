"""Checks the exported shell against the deck plan: every window can see out, every room lies inside the hull.
usage: python check_plan.py <outdir> [texdir]"""
import bpy, sys, json
from collections import Counter
from shapely.geometry import Polygon, LineString, Point
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
OUT = sys.argv[1]; P = json.load(open(f'{OUT}/deck_plan.json'))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=f'{OUT}/perihelion_lod0.glb'); bpy.context.view_layer.update()
v, f, own = [], [], []; win = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or 'Dressing' in o.name: continue
    k = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]
    for p in o.data.polygons:
        f.append([k+i for i in p.vertices]); n = o.data.materials[p.material_index].name; own.append((o.name, n)); win += n.startswith('RoomWindow')
T = BVHTree.FromPolygons(v, f); B = lambda q: V((q[0], -q[2], q[1])); blocked = []; outside = []; missing = []
for r in P['rooms']:
    if r['area'] in ('Hangar', 'Bridge'): continue
    fp = [B(q) for q in r['footprint']]; c = sum(fp, V())/len(fp); e = (fp[1]-fp[0]).normalized(); out = e.cross(V((0, 0, 1))); odd = r.get('shaped')
    if out.dot((fp[0]+fp[1])/2-c) < 0: out = -out
    for w in r['windows']:
        w = B(w)
        if odd:                                   # the wall this window is in
            a, b = min(zip(fp, fp[1:]+fp[:1]), key=lambda s: abs((w-s[0]).xy.dot(V((-(s[1]-s[0]).y, (s[1]-s[0]).x)).normalized()))+max(0, (w-(s[0]+s[1])/2).xy.length-(s[1]-s[0]).length/2)); e = (b-a).normalized(); out = e.cross(V((0, 0, 1))); out = out if out.dot(w-a) > 0 else -out
        q, n, i, d = T.ray_cast(w+out*2, -out, 4)
        near = T.ray_cast(w+out*.6, -out, 1.2)
        if near[2] is None or not own[near[2]][1].startswith('RoomWindow'): missing.append((r['id'], own[near[2]] if near[2] is not None else None))
        q, n, i, d = T.ray_cast(w+out*.35, out, 25)
        if i is not None and d < 3: blocked.append((r['id'], own[i], round(d, 1)))
    if odd: P2 = Polygon([q.xy for q in fp]); g = P2.representative_point(); c = V((g.x, g.y, fp[0].z)); ins = list(P2.buffer(-.12, join_style=2).exterior.coords)[:-1] if P2.buffer(-.12, join_style=2).geom_type == 'Polygon' else []; pts = [V((*q, fp[0].z+h)) for h in (.15, 3.3) for q in ins]; m = c+V((0, 0, 1.7)); cut = Counter()
    else: pts = [c+(q-c)*.96+V((0, 0, h)) for h in (.15, 3.3) for q in fp]; m = sum(pts, V())/8; cut = Counter()
    segs = [(a, b) for k, a in enumerate(pts) for b in pts[k+1:] if not odd or P2.buffer(-.1).contains(LineString([a.xy, b.xy])) or (a-b).xy.length < .01]
    for a, b in segs:
        q, n, i, d = T.ray_cast(a, (b-a).normalized(), (b-a).length)
        if i is not None: cut[own[i]] += 1
    up = [T.ray_cast(m, V(d)) for d in ((.01, .02, 1), (.02, .01, -1), (*(-out).xy, .01))]
    if odd:
        x0, y0, x1, y1 = P2.bounds; n_ = lambda a, b: max(2, int((b-a)/.8))
        for i in range(1, n_(x0, x1)):
            for j in range(1, n_(y0, y1)):
                q = V((x0+(x1-x0)*i/n_(x0, x1), y0+(y1-y0)*j/n_(y0, y1), fp[0].z))
                if P2.contains(Point(*q.xy)) and (h := T.ray_cast(q+V((0, 0, .3)), V((0, 0, -1)), .305))[2] is not None: cut['on the floor', own[h[2]]] += 1
        if cut: outside.append((r['id'], r['type'], dict(cut)))
        continue
    a, b, f_, e_ = fp; nx = int(r['width']/.4)
    for i in range(1, nx):
        for j in range(1, 15):                  # nothing may lie on the floor either
            h = T.ray_cast(a.lerp(b, i/nx).lerp(e_.lerp(f_, i/nx), j/15)+V((0, 0, .3)), V((0, 0, -1)), .305)
            if h[2] is not None: cut['on the floor', own[h[2]]] += 1
    if any(u[2] is None for u in up): cut['open to space'] += 1
    if cut: outside.append((r['id'], r['type'], dict(cut)))
print('windows', sum(len(r['windows']) for r in P['rooms']), 'pane triangles', win)
print('window without pane', len(missing), Counter(map(str, missing)).most_common(4)); print('something within 3 m of a window', len(blocked), blocked); print('rooms cut by hull parts', len(outside)); [print('  ', o) for o in outside]

# corridors, stairs and lift shafts must be clear of hull parts too: cast along and across every collision surface, just inside it
import glob
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for fn in glob.glob(f'{OUT}/corridors_*_collider.glb'): bpy.ops.import_scene.gltf(filepath=fn)
bpy.context.view_layer.update(); hits = Counter(); rays = 0; where = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for p in o.data.polygons:
        q = [o.matrix_world @ o.data.vertices[i].co for i in p.vertices]; n = p.normal; c = sum(q, V())/len(q)
        for a, b in zip(q, q[1:]+q[:1]):
            a, b = [e+(c-e).normalized()*.05+n*.08 for e in (a, b)]; d = b-a; rays += 1
            if d.length < .1: continue
            _, _, i, _ = T.ray_cast(a, d.normalized(), d.length)
            if i is not None: hits[(o.name, own[i])] += 1; where[(o.name, own[i])] = [round(x, 1) for x in (a+b)/2]
print('corridor rays', rays, 'cut by hull parts', sum(hits.values()), [(k, v, where[k]) for k, v in hits.most_common(8)])
# furnished rooms: from the middle of the room, every open window must look out into space, past anything on the inside of the hull
import sys as _s; _s.argv = [_s.argv[0], _s.argv[2] if len(_s.argv) > 2 else OUT+'/../tex', OUT, '0']; import placing; from placing import placements
views = 0; shutin = []
for r, t, m in placements(OUT):
    for name, eye, pane in placing.sights(r, t):
        a = m @ eye; d = ((m @ pane)-a).normalized(); views += 1; p = a; left = 40.
        while left > 0:
            q, n, j, e = T.ray_cast(p, d, left)
            if j is None: break
            if n.dot(d) < 0: shutin.append((r['id'], name, own[j], round(40-left+e, 1))); break          # a face turned towards us hides the view
            p = q+d*.01; left -= e+.01
print('views from furnished rooms', views, 'blocked within 40 m', len(shutin), Counter(str(s[2]) for s in shutin).most_common(5), shutin[:6])
sys.exit(bool(missing or blocked or outside or hits))
