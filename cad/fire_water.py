"""One rule for water in the big halls, for sprays on steel and over refuges: no water within DRY m of a pipe with sodium or liquid hydrogen that runs in the same hall. A pipe behind a hall wall, floor or roof does not count"""
import functools, json, math, os
import numpy as np
from shapely.geometry import Polygon, Point
HERE = os.path.dirname(os.path.abspath(__file__)); DRY = 6.6          # m
@functools.lru_cache(None)
def halls(): return [(q['name'], Polygon(q['outline']), float(q['floor']), float(q['top'])) for q in json.load(open(HERE+'/../bevy_demo/assets/ships/space_plan.json'))]
@functools.lru_cache(None)
def hall_of(x, y, z):
    """number of the hall round a point, or None"""
    L = [(i, h) for i, h in enumerate(halls()) if h[1].buffer(.05).contains(Point(x, y)) and h[2]-.6 <= z <= h[3]]; return min(L, key=lambda q: q[1][1].area)[0] if L else None
@functools.lru_cache(None)
def pipes(kinds=('liquid hydrogen', 'sodium')):
    """{number of the hall: (points every 0.25 m inside it, half size, tag)} of set P and set M"""
    o = {}
    for s in 'PM':
        for r in json.load(open(f'{HERE}/routes/{s}.json')):
            if not r['sys'].startswith(kinds): continue
            w = (r.get('d') or max(r['w'], r['h']))/2
            for a, b in zip(r['pts'], r['pts'][1:]):
                a, b = np.array(a[:3], float), np.array(b[:3], float); n = max(1, math.ceil(np.linalg.norm(b-a)/.25)); P = a+(b-a)*np.linspace(0, 1, n+1)[:, None]
                for i, (nm, g, z0, z1) in enumerate(halls()):
                    if z1+w < min(a[2], b[2]) or z0-w > max(a[2], b[2]) or not g.intersects(__import__('shapely').box(min(a[0], b[0])-.1, min(a[1], b[1])-.1, max(a[0], b[0])+.1, max(a[1], b[1])+.1)): continue
                    k = [j for j, p in enumerate(P) if z0 <= p[2] <= z1 and g.contains(Point(p[:2]))]
                    if k: o.setdefault(i, []).append((P[k], w, r['tag']))
    return o
def near(p, kinds=('liquid hydrogen', 'sodium'), hall=None):
    """(m from a point to the outside of the nearest such pipe in the same hall, its tag)"""
    i = hall_of(*p) if hall is None else hall; b = (999., '')
    for P, w, t in pipes(kinds).get(i, []) if i is not None else []:
        d = float(np.linalg.norm(P-np.array(p), axis=1).min())-w
        if d < b[0]: b = (d, t)
    return b
