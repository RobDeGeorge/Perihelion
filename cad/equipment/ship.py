"""What stands round a machine: pieces of the routes of all sets, and the gap to them."""
from kit import *
import json
def bb(s):
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); p, q = b.CornerMin(), b.CornerMax(); return [v/K for v in (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())]
boxes = lambda L: [(bb(x), x) for x in L]
def close(A, B, lim):
    """smallest gap between two lists of (box, shape), lim if none is nearer; boxes first"""
    g = lim
    for p, x in A:
        for q, y in B:
            if all(p[i]-g < q[i+3] and q[i]-g < p[i+3] for i in range(3)): g = min(g, gap(x, y))
    return g
_R = {}
def routes(poly, z0, z1):
    """pieces of the routes inside the outline poly (shapely) between z0 and z1: [((set, run, system), [(box, solid)])]"""
    from shapely.geometry import LineString; from shapely.prepared import prep; o = []; pp = prep(poly); x0, y0, x1, y1 = poly.bounds
    if not _R: [_R.__setitem__(s, json.load(open(f'{HERE}/../routes/{s}.json'))) for s in 'PMEFT']
    for s, L in _R.items():
        for q in L:
            for a, b in zip(q['pts'], q['pts'][1:]):
                if math.dist(a, b) < .01 or max(a[2], b[2]) < z0 or min(a[2], b[2]) > z1 or max(a[0], b[0]) < x0 or min(a[0], b[0]) > x1 or max(a[1], b[1]) < y0 or min(a[1], b[1]) > y1 or not pp.intersects(LineString([a[:2], (b[0]+1e-6, b[1])])): continue
                d = [v-u for u, v in zip(a, b)]; l = math.hypot(d[0], d[1])
                if 'd' in q: r = cyl(a, b, q['d']/2)
                elif l < 1e-3: w = max(q['w'], q['h'])/2; r = box([a[0]-w, a[1]-w, min(a[2], b[2])], [a[0]+w, a[1]+w, max(a[2], b[2])])
                else: n = (-d[1]/l*q['w']/2, d[0]/l*q['w']/2); h = q['h']/2; r = prism([(a[0]+n[0], a[1]+n[1], a[2]-h), (a[0]-n[0], a[1]-n[1], a[2]-h), (a[0]-n[0], a[1]-n[1], a[2]+h), (a[0]+n[0], a[1]+n[1], a[2]+h)], d)
                o.append(((s, q['tag'], q['sys']), [(bb(r), r)]))
    return o
