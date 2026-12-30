"""What power and data already occupy, read from routes/E.json and routes/T.json (and plumbing and fire where asked): the ducts and pipes of the mechanical set look here for a free place."""
import os, json, math, numpy as np
from shapely import STRtree, box as sbox
from shapely.geometry import LineString, Point
HERE = os.path.dirname(os.path.abspath(__file__)); _X = {}
def load(z, sets='ET'):
    """solids in the ceiling void of a deck: (tree, polygons, underside, top), heights above the floor of the deck"""
    if 'all'+sets not in _X:
        P = []
        for c in sets:
            f = f'{HERE}/routes/{c}.json'
            for r in (json.load(open(f)) if os.path.exists(f) else []):
                w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
                for a, b in zip(r['pts'], r['pts'][1:]):
                    if math.dist(a[:2], b[:2]) < .02: g = Point(a[:2]).buffer(w/2, 6) if r.get('d') else sbox(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2); P.append((g, min(a[2], b[2]), max(a[2], b[2])))
                    else: P.append((LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2), min(a[2], b[2])-h/2, max(a[2], b[2])+h/2))
        _X['all'+sets] = P
    if (z, sets) not in _X:
        P = [p for p in _X['all'+sets] if p[1] < z+3.70 and p[2] > z+2.75]; _X[(z, sets)] = (STRtree([p[0] for p in P]), [p[0] for p in P], np.array([p[1]-z for p in P]), np.array([p[2]-z for p in P]))
    return _X[(z, sets)]
def solids(z, g, za, zb, sets='ET'):
    """solids that overlap the area g between the heights za and zb by more than 10 mm"""
    T, G, a, b = load(z, sets); I = T.query(g, predicate='intersects'); return [G[i] for i in I if min(zb, b[i])-max(za, a[i]) > .010]
def hits(z, pts, w, h, sets='ET'):
    """number of solids that a run pts = [(x, y, height over the floor)] of the size w x h would overlap by more than 10 mm"""
    n = 0
    for a, b in zip(pts, pts[1:]):
        if math.dist(a[:2], b[:2]) < .02: g = Point(a[:2]).buffer(max(.004, w/2-.010)); za, zb = min(a[2], b[2]), max(a[2], b[2])
        else: g = LineString([a[:2], b[:2]]).buffer(max(.004, w/2-.010), cap_style=2); za, zb = min(a[2], b[2])-h/2, max(a[2], b[2])+h/2
        n += len(solids(z, g, za, zb, sets))
    return n
