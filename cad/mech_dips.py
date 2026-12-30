"""Mains that step round busways and closet feeds of the electrical set at the two corners by the closets 10-3 and 12-1. The electrical runs stay; places and sizes are worked out from cad/routes/E.json"""
import os, json, math, numpy as np
from shapely.geometry import LineString, box, Point
from sheet import HERE
import mech_model as MM
GAP, STEP, SIDE = .012, .20, .09        # m: clear height to an electrical run, length of a sloping piece, clear length beside the run
UNDER, LANE = 2.920, 3.045              # lowest underside: over the pipes that cross, over the pipes along the corridor
# floor level, unit, duct, near this corner, corridor, electrical runs, way round, largest rise of the speed
PLACES = [(52, 'DOAS-10-3', 'return air', (-33.24, 171.7), 'across', ('BD-10-B',), 'over', 1.20), (52, 'DOAS-10-3', 'exhaust air', (-33.24, 171.7), 'across', ('BD-10-B', 'EC-10-3-B'), 'split', 1.20),
          (44, 'DOAS-12-3', 'return air', (-35.14, 170.7), 'across', ('BD-12-A',), 'under', 1.05), (44, 'DOAS-12-3', 'supply air', (-35.14, 170.7), 'along', ('EC-12-1-A',), 'beside', 1.10), (44, 'DOAS-12-3', 'exhaust air', (-35.14, 170.7), 'along', ('EC-12-1-A',), 'thin', 1.10)]
def solid(a, b, w, h, rnd):
    if math.dist(a[:2], b[:2]) < .02: return (Point(a[:2]).buffer(w/2, 6) if rnd else Point(a[:2]).buffer(max(w, h)/2, cap_style=3)), min(a[2], b[2]), max(a[2], b[2])
    return LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2), min(a[2], b[2])-h/2, max(a[2], b[2])+h/2
def elec(z, tags, c):
    f = f'{HERE}/routes/E.json'; o = []; W = Point(c).buffer(2.5)
    for r in json.load(open(f)) if os.path.exists(f) else []:
        if r['tag'].split('/')[0] in tags:
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]):
                g, z0, z1 = solid(a, b, w, h, bool(r.get('d')))
                if z < z0 < z+4 and g.intersects(W): o.append((r['tag'], g.intersection(W), z0-z, z1-z))
    return o
def hits(o, z, unit, X, tol=.002):
    n = []
    for r in o:
        if r['tag'] != unit or r.get('w') is None: continue
        for p, q in zip(r['pts'], r['pts'][1:]):
            if not z < min(p[2], q[2]) < z+4: continue
            g, a, b = solid(p, q, r['w'], r['h'], False)
            for t, x, z0, z1 in X:
                if min(b-z, z1)-max(a-z, z0) > tol and g.intersection(x).area > 2e-5: n.append((r['sys'], t, round(min(b-z, z1)-max(a-z, z0), 3)))
    return n
def apply(o):
    """-> (new list of runs, rows for the note and the check)"""
    rows = []
    for z, unit, sys_, c, way, tags, how, most in PLACES:
        X = elec(z, tags, c); out = []; done = 0
        for r in o:
            p, q = np.array(r['pts'][0], float), np.array(r['pts'][-1], float); L = math.dist(p[:2], q[:2])
            if done or not (r['tag'] == unit and r['sys'] == sys_ and len(r['pts']) == 2 and abs(p[2]-q[2]) < .01 and math.dist(p[:2], c) < .7 and z < p[2] < z+4 and L > 3 and (abs(p[1]-q[1]) < .01) == (way == 'across')): out.append(r); continue
            d = (q[:2]-p[:2])/L; n = np.array((-d[1], d[0])); w, h = r['w'], r['h']; zc = p[2]-z; z0, z1 = zc-h/2, zc+h/2; ins = 2*MM.INS_S if sys_ == 'supply air' else 0.
            def su(g): v = [(float(np.dot(np.subtract(k[:2], p[:2]), d)), float(np.dot(np.subtract(k[:2], p[:2]), n))) for k in g.exterior.coords]; return min(a for a, _ in v), max(a for a, _ in v), min(b for _, b in v), max(b for _, b in v)
            strip = LineString([p[:2], q[:2]]).buffer(w/2+.01, cap_style=2); H = [(t, *su(g), a, b) for t, x, a, b in X for g in [x.intersection(strip)] if not g.is_empty and g.geom_type == 'Polygon' and min(b, z1)-max(a, z0) > -GAP]      # tag, s0, s1, u0, u1, z0, z1
            if not H: out.append(r); continue
            done = 1; s0, s1 = min(k[1] for k in H)-SIDE, max(k[2] for k in H)+SIDE
            def piece(a, b, u0, u1, v0, v1): m = n*(u0+u1)/2; out.append({**r, 'pts': [[*map(float, p[:2]+d*a+m), float(z+(v0+v1)/2)], [*map(float, p[:2]+d*b+m), float(z+(v0+v1)/2)]], 'w': round(u1-u0, 4), 'h': round(v1-v0, 4)})
            if how == 'under': P = [(-w/2, w/2, max(UNDER, min(k[5] for k in H)-GAP-h), min(k[5] for k in H)-GAP)]
            elif how == 'thin': t = min(k[5] for k in H)-GAP; P = [(-w/2, w/2, max(LANE, t-h), t)]
            elif how == 'over':
                low = [k for k in H if k[6] < zc]; tall = [k for k in H if k[6] >= zc]; u0, u1 = -w/2, w/2                  # what is flat passes under, what stands beside it narrows the duct
                for k in tall: u0, u1 = (u0, min(u1, k[3]-.005)) if k[3]+k[4] > 0 else (max(u0, k[4]+.005), u1)
                P = [(u0, u1, max(k[6] for k in low)+GAP, z1)]
            elif how == 'beside':
                k = max(H, key=lambda k: k[6]-k[5]); sg = -1 if way == 'along' and n[0] < 0 else 1; e = elec(z, ('CL-12-Aa',), c); lim = min((sg*f(v) for _, g, a, b in e if g.geom_type == 'Polygon' and min(b, z1)-max(a, z0) > 0 for v in [su(g)] if v[0] < s1+STEP and v[1] > s0-STEP for f in [lambda v: v[2] if sg > 0 else v[3]]), default=w)-.02
                a_ = max(sg*k[3], sg*k[4])+.02; b_ = min(lim, a_+w); P = [(a_, b_, z0, z1) if sg > 0 else (-b_, -a_, z0, z1)]
            else:                                                               # split: one part goes on beside the upright and over the busway, the other dips under the feed
                up = max(H, key=lambda k: k[6]-k[5]); fl = [k for k in H if k[0] != up[0]]; lo = [k for k in H if k[0] == up[0] and k[6]-k[5] < .12 and k[6] < zc]; side = 1 if (fl[0][3]+fl[0][4]) < (up[3]+up[4]) else -1
                hi_ = (up[4]+.012, w/2) if side > 0 else (-w/2, up[3]-.012); lo_ = (-w/2, up[3]-.012) if side > 0 else (up[4]+.012, w/2); t = min(k[5] for k in fl)-GAP; P = [(*hi_, max([z0]+[k[6]+GAP for k in lo]), z1), (*lo_, max(UNDER, t-.21), t)]
            ar = sum((b-a-ins)*(f-e-ins) for a, b, e, f in P); k_ = (w-ins)*(h-ins)/ar
            assert s0-STEP > 0 and s1+STEP < L and k_ < most and all(b-a > .1 and f-e > .1 for a, b, e, f in P), ('no room to step round', unit, sys_, how, round(s0, 2), round(k_, 2), P)
            piece(0, s0-STEP, -w/2, w/2, z0, z1)
            for a, b, e, f in P:
                A, B_, E_, F_ = (min(a, -w/2), max(b, w/2), min(e, z0), max(f, z1)) if len(P) == 1 else (a, b, min(e, z0), max(f, z1)); piece(s0-STEP, s0, A, B_, E_, F_); piece(s0, s1, a, b, e, f); piece(s1, s1+STEP, A, B_, E_, F_)
            piece(s1+STEP, L, -w/2, w/2, z0, z1); rows.append(dict(z=z, unit=unit, sys=sys_, how=how, faster=k_, s0=s0, s1=s1, parts=[tuple(round(float(v), 3) for v in k) for k in P]))
        o = out
    for z, unit, sys_, c, way, tags, how, most in PLACES:
        n = hits(o, z, unit, elec(z, tags, c)); assert not n, ('mains still touch electrical runs', unit, n)
    return o, rows
def note(z):
    """lines for the plan of a deck"""
    return {52: 'Beside electrical closet 10-3 the exhaust main splits in two for 0.6 m round busway BD-10-B, one part under feed EC-10-3-B; the return main is 15 mm flatter over the busway.', 44: 'Beside electrical closet 12-1 the return main steps down 0.15 m under busway BD-12-A. The supply main steps sideways round the upright of feed EC-12-1-A.'}.get(z)
