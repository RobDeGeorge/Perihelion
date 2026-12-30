"""Fits the big spaces of source/halls.py into the hull: inside the skin, clear of rooms, corridors, stairs and each other. Writes space_plan.json.
usage: python space.py <plan dir>"""
import sys, os, json, functools, numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source')]
import geom as G, halls; from geom import *
SKIN_, WALL_ = 2.5, 1.2          # frames and insulation inside the hull skin; bulkhead between two spaces
def fit():
    DK = G.DECKS; done = []; sq = lambda g, d: g.buffer(d, join_style=2)
    for s in halls.SPACES:
        z0, z1 = s['z']; lv = range(z0, z1, 4); free = None
        for z in lv: h = sq(G.hull(z), -SKIN_); free = h if free is None else free.intersection(h)
        for z, d in DK.items():
            top = z+(8 if z == -60 else 4)
            if z < z1 and top > z0: free = free.difference(sq(d.plate, WALL_)); free = free.difference(sq(unary_union([r.fp for r in d.rooms if r.area == 'Hangar']), WALL_)) if z == -60 else free
        for n, k, b, a, e, st in G.shafts():
            if a < z1 and e+4 > z0: free = free.difference(sq(b, WALL_))
        if s['name'] == 'Jump drive': free = functools.reduce(lambda p, q: p.intersection(q), [sq(G.hull(z), -SKIN_) for z in lv])          # the main corridor goes through this hall in a tube of its own, so it does not cut the hall
        for q in done:
            if q['z'][0] < z1 and q['z'][1] > z0: free = free.difference(sq(q['poly'], WALL_))
        for sx in ((1, -1) if s['pair'] else (1,)):
            x = sorted(sx*v for v in s['x']); g = sq(sq(free.intersection(box(x[0], s['y'][0], x[1], s['y'][1])), -1.5), 1.5); g = max(polys(g), key=lambda p: p.area, default=None)
            if g is None: print('NO ROOM FOR', s['name']); continue
            g = Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > 1]).simplify(.05); done.append(dict(id='', name=s['name'], side='' if not s['pair'] else 'S' if sx > 0 else 'P', kind=s['kind'], use=s['use'], built=s['built'], z=s['z'], poly=g))
    for i, q in enumerate(done): q['id'] = f'V{i+1:02d}'
    return done
def clash(v):
    """hull parts poking into a space"""
    from shapely import contains_xy; T, N = G.shell(); P = np.concatenate([T, T.mean(1)[:, None]], 1).reshape(-1, 3); n = np.repeat(N, 4); out = {}
    for q in v: k = (P[:, 2] > q['z'][0]+.3) & (P[:, 2] < q['z'][1]-.3); i = np.flatnonzero(k); i = i[contains_xy(q['poly'].buffer(-.3), P[i, 0], P[i, 1])]; len(i) and out.__setitem__(q['name']+q['side'], {str(m): (int((n[i] == m).sum()), P[i][n[i] == m].min(0).round().tolist(), P[i][n[i] == m].max(0).round().tolist()) for m in set(n[i])})
    return out
def save(v, src): json.dump([dict(id=q['id'], name=q['name'], side=q['side'], kind=q['kind'], use=q['use'], built=q['built'], floor=q['z'][0], top=q['z'][1], area=round(q['poly'].area), volume=round(q['poly'].area*(q['z'][1]-q['z'][0])), outline=[[round(a, 2), round(b, 2)] for a, b in list(q['poly'].exterior.coords)[:-1]], holes=[[[round(a, 2), round(b, 2)] for a, b in list(r.coords)[:-1]] for r in q['poly'].interiors]) for q in v], open(f'{src}/space_plan.json', 'w'), indent=1)
if __name__ == '__main__':
    G.load(sys.argv[1]); v = fit(); save(v, sys.argv[1]); H = sum(G.hull(z).area for z in range(-72, 132, 4)); A = 0
    for q in v: a = q['poly'].area*(q['z'][1]-q['z'][0])/4; A += a; b = q['poly'].bounds; print(q['id'], f"{q['name']+' '+q['side']:26s}", f"{b[2]-b[0]:4.0f} x {b[3]-b[1]:4.0f} x {q['z'][1]-q['z'][0]:3d} m  {100*a/H:5.2f}%", q['kind'], len(q['poly'].exterior.coords))
    print(f'big spaces {100*A/H:.1f}% of the hull', 'clash', *clash(v).items(), sep='\n  ')
