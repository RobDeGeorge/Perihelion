"""No part of the hull may stand inside a big hall: end walls of its blocks, decks, ribs. Prints what the hull model has inside each hall, more than 0.3 m from the walls.
usage: python check_hull.py <outdir with perihelion_lod0.glb>"""
import bpy, sys, numpy as np
from collections import Counter
from mathutils import Vector as V3
from shapely.geometry import LineString, Polygon
from volumes import V
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{sys.argv[1]}/perihelion_lod0.glb'); T = []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); a = np.empty(n*3, 'f'); me.vertices.foreach_get('co', a); m = np.array(o.matrix_world); a = a.reshape(-1, 3)@m[:3, :3].T+m[:3, 3]; t = np.empty(len(me.loop_triangles)*3, 'i'); me.loop_triangles.foreach_get('vertices', t); T.append((o.name, a[t.reshape(-1, 3)]))
def slab(p, z0, z1):
    for z, s in ((z0, 1), (z1, -1)):
        q = []
        for a, b in zip(p, p[1:]+p[:1]):
            d, e = s*(a[2]-z), s*(b[2]-z)
            if d >= 0: q.append(a)
            if d*e < 0: q.append(a+(b-a)*d/(d-e))
        p = q
    return p
KNOWN = {'nacelle drive': 9., 'sensor bay': 10., 'vehicle hold': 1.5, 'refuge17': 1.2, 'refuge20': 1.2}      # their outlines here are boxes round a hall that follows the slope of the hull: look only this far from the walls
bad = 0
for n, poly, z0, z1 in V:
    mg = next((m for k, m in KNOWN.items() if n.startswith(k)), .3); q = poly.buffer(-mg); r = Counter(); w = {}
    if q.is_empty or z1-z0 < 2*mg: continue
    x0, y0, x1, y1 = q.bounds; lo, hi = np.array((x0, y0, z0+mg)), np.array((x1, y1, z1-mg))
    for o, t in T:
        for tri in t[((t.min(1) < hi) & (t.max(1) > lo)).all(1)]:
            p = slab(list(tri), lo[2], hi[2])
            if len(p) < 3: continue
            f = Polygon([k[:2] for k in p]); f = f if f.is_valid and f.area > 1e-3 else LineString([k[:2] for k in p]); g = f.intersection(q)
            if g.area+g.length > .2: r[o] += 1; b = g.bounds; c = w.get(o); z = [k[2] for k in p]; b = [b[0], b[1], min(z), b[2], b[3], max(z)]; w[o] = b if c is None else [min(c[i], b[i]) if i < 3 else max(c[i], b[i]) for i in range(6)]
    for o, k in r.items(): bad += 1; print('IN THE HALL', n, '-', o, k, 'faces', [round(float(e), 1) for e in w[o]])
print('halls', len(V), 'with hull inside', bad); sys.exit(bool(bad))
