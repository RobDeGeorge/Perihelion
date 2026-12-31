"""Gas suppression of the rooms: place of the cylinders and the pipe from them to the nozzles, one rule for all rooms. lay(X) finds places, run(s, ...) puts the pipes into the 3D routes.
Places of boards and racks: schedules/F_agent_bodies.json, written by   python fire_agent.py   from the layouts of the sets E and T (about 5 min; again when they change)"""
import json, math, os, functools
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
CYL = {8: (.18, .60), 16: (.23, .75), 32: (.26, 1.05), 52: (.31, 1.15), 106: (.41, 1.25), 147: (.41, 1.60), 180: (.41, 1.90), 343: (.61, 1.75)}          # litres: outside diameter, height with valve, m; usual sizes, maker to confirm
KGS = {15: 1.3, 20: 2.4, 25: 4., 32: 8., 40: 12., 50: 22., 65: 38., 80: 56.}          # kg/s of FK-5-1-12 one pipe carries in a 10 s release; usual first values of makers, their program sets the real size
OD_ = {15: .0213, 20: .0269, 25: .0337, 32: .0424, 40: .0483, 50: .0603, 65: .0761, 80: .0889}
dn = lambda q: next(d for d in KGS if KGS[d] >= q)
@functools.lru_cache(None)
def bodies(): return {k: [(Polygon(c), h) for _, _, c, h, hang in v if not hang] for k, v in json.load(open(f'{HERE}/schedules/F_agent_bodies.json')).items()}
@functools.lru_cache(None)
def uprights():
    """risers of all sets that stand on the floor of a room: [(shape, z0, z1)]"""
    o = []
    for s in 'PMET':
        f = f'{HERE}/routes/{s}.json'
        for r in json.load(open(f)) if os.path.exists(f) else []:
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]):
                if abs(a[2]-b[2]) > .5: o.append((box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2), min(a[2], b[2]), max(a[2], b[2])))
    return o
def place(r, m, z):
    """middles of the cylinders in a row on a wall, near the door, clear of boards, racks, risers and the way in -> (points, side of the wall)"""
    D, H = CYL[m['bottle']]; n = m['n']; W = n*D+(n-1)*.06; g = r.fp; far = g.buffer(-.02); B = [b for b, h in bodies().get(r.id, [])]+[q for q, a, b in uprights() if a < z+H and b > z+.3 and q.intersects(g)]; U = unary_union(B) if B else Polygon(); door = Point(r.door[0]) if r.door else g.centroid; dw = r.door[1] if r.door else 1.; best = None
    C = list(g.exterior.coords); C = [(np.array(a), np.array(b)) for a, b in zip(C, C[1:]) if math.dist(a, b) > W+.05]
    way = Polygon()                 # in front of the door, 0.1 m wider on each side, 1 m deep: no upright pipe
    if r.door:
        d_ = np.array(r.door[0], float)[:2]; e = min(C, key=lambda q: LineString(q).distance(Point(d_))); t = (e[1]-e[0])/math.dist(*e); nn = np.array((-t[1], t[0])); nn = nn if g.buffer(.01).contains(Point((e[0]+e[1])/2+nn*.1)) else -nn
        way = LineString([d_-nn*.4, d_+nn*1.4]).buffer(r.door[1]/2+.12, cap_style=2)
    for soft in (.75, 0.):          # m kept free in front of the boards, if there is room for it
        for a, b in C:
            L = math.dist(a, b); t = (b-a)/L; nn = np.array((-t[1], t[0])); nn = nn if g.buffer(.01).contains(Point((a+b)/2+nn*.1)) else -nn
            for s in np.arange(W/2+.03, L-W/2-.02, .10):
                p = a+t*s+nn*(D/2+.05); q = Polygon([p+t*W/2-nn*D/2, p-t*W/2-nn*D/2, p-t*W/2+nn*D/2, p+t*W/2+nn*D/2])
                if not far.contains(q) or any(way.distance(Point(p+t*(k-(n-1)/2)*(D+.06))) < .05 for k in range(n)) or q.distance(door) < dw/2+.35 or B and U.distance(q) < .05: continue
                c = q.distance(door)+(8*sum(b_.buffer(soft).intersects(q) for b_ in B) if soft else 0)
                if best is None or c < best[0]: best = (c, [tuple(p+t*(k-(n-1)/2)*(D+.06)) for k in range(n)], tuple(nn))
        if best: return best[1], best[2]
    return None
def tree(r, m, c):
    """pipe in plan from the riser at c: along the grid of the nozzles -> [(a, b, kg/s)]; every piece starts at a point that is reached before"""
    from plumb_kit import axes
    N = [np.array(v[:2], float) for v in m['nozzles']]; _, u, v, _, _ = axes(r); c = np.array(c, float); q1 = m['kg']/10./len(N); best = None; g = r.fp.buffer(.02)
    for u, v in ((u, v), (v, u)):
        cu, cv = c@u, c@v; P = lambda a, b: u*a+v*b; rows = {}
        for p in N: rows.setdefault(round(float(p@v), 2), []).append(float(p@u))
        for mu in [cu, *{round(x, 3) for x in sum(rows.values(), [])}]:
            S = []; q_ = lambda f: q1*sum(len(L) for h, L in rows.items() if f(h))
            if abs(mu-cu) > .02: S.append((P(cu, cv), P(mu, cv), q1*len(N)))
            for sg in (1, -1):
                hs = sorted((h for h in rows if (h-cv)*sg > .02), key=lambda h: abs(h-cv)); at = cv
                for h in hs: S.append((P(mu, at), P(mu, h), q_(lambda x: (x-cv)*sg >= (h-cv)*sg-1e-6 and (x-cv)*sg > .02))); at = h
            for h, L in rows.items():
                y = cv if abs(h-cv) <= .02 else h
                for sg in (1, -1):
                    xs = sorted((x for x in L if (x-mu)*sg > .02), key=lambda x: abs(x-mu)); at = mu
                    for k, x in enumerate(xs): S.append((P(at, y), P(x, y), q1*(len(xs)-k))); at = x
            out = sum(LineString([a, b]).difference(g).length for a, b, _ in S if math.dist(a, b) > .01); cost = sum(math.dist(a, b) for a, b, _ in S)+50*out
            if best is None or cost < best[0]: best = (cost, S, out)
    return best[1], best[2]
def lay(X, RS):
    """adds cylinders, tree and sizes to every room with gas"""
    from plumb_kit import check
    bad, out, L, big = [], [], 0., 0
    for q in X['dk'].values():
        for i, m in q['rooms'].items():
            if 'kg' not in m: continue
            r = RS[i]; k = place(r, m, q['z'])
            if k is None: bad.append(i); continue
            m['cyl'], m['cn'] = k; T, o = tree(r, m, m['cyl'][0]); m['tree'] = [(tuple(map(float, a)), tuple(map(float, b)), dn(w)) for a, b, w in T if math.dist(a, b) > .01]; m['dn0'] = dn(m['kg']/10.); L += sum(math.dist(a, b) for a, b, _ in m['tree']); big = max(big, m['dn0'])
            if o > .1: out.append((i, round(o, 2)))
    X['ag_bad'] = bad; n = sum('kg' in m for q in X['dk'].values() for m in q['rooms'].values()); check(not bad, 'Gas suppression: rooms with a place on the wall for their cylinders, clear of boards, racks and the door', f'{n-len(bad)} of {n}'+(f': not {", ".join(bad[:6])}' if bad else '')); check(not out, 'Gas suppression: pipes inside their room', f'{n-len(out)} of {n}'); X['ag_len'], X['ag_big'] = L, big
def run(s, RT, r, m, z):
    """3D of one room: up from each cylinder, a manifold, up into the void, tree in the top layer, short drops to the nozzles"""
    if 'cyl' not in m: return
    D, H = CYL[m['bottle']]; t = f'AG-{r.id}'; sy = 'gas suppression'; RT.NAME['agent'] = sy; d0 = OD_[m['dn0']]; zm = z+H+.25; P = m['cyl']; put = lambda pts, d: s.put('F', sy, t, pts, d); each = OD_[dn(m['each']/10.)]; at = {}; f = lambda p: (round(p[0], 2), round(p[1], 2))
    for p in P: put([(*p, z+H), (*p, zm)], each)
    if len(P) > 1: put([(*P[-1], zm), (*P[0], zm)], d0)
    T = m['tree']; h0 = None
    for a, b, k in T:
        d = OD_[k]; p3 = RT.in_room(s, a, b, d, 'agent', z, start=at.get(f(a)), tall=r.h if r.h < 3.3 or r.h > 4.2 else None, tag=t); a0 = at.get(f(a))
        if a0 is not None and abs(p3[0][2]-a0) > .002: p3 = [(*p3[0][:2], a0), *p3]
        put(p3, d); at.setdefault(f(a), p3[0][2]); at.setdefault(f(b), p3[-1][2])
    top = at.get(f(P[0]), z+3.55); put([(*P[0], zm), (*P[0], top)], d0)
    for v in m['nozzles']: put([(*map(float, v[:2]), at.get(f(v), top)), (*map(float, v[:2]), z+min(r.h, 3.4)-.05)], OD_[dn(m['kg']/10./len(m['nozzles']))])
if __name__ == '__main__':
    import csv, sheet; sheet.load(); import telecom_sheets as TS, elec_sheets as ES, telecom_model as TM; from elec_draw import pack
    R = [x['room'] for x in csv.DictReader(open(f'{HERE}/schedules/F_agent.csv'))]; o = {r: [(q['tag'], q['kind'], list(q['body'].exterior.coords), q['h'], bool(q.get('hang'))) for q in ES.packed(r)[0]] for r in R}; S = {s.room: s for s in TS.model()['S'].values()}
    for r in R:
        if o[r]: continue
        L = TS.packed_tr(S[r])[0] if r in S else pack(ES.room(r), TS.core_items(r)+[dict(tag=f'CRAH-{i+1}', w=.60, d=.60, h=2.0, clear=.75, kind='crac') for i in range(2)])[0] if r in (TM.CORE['A'], TM.CORE['B'], *TM.DIST_R.values()) else []; o[r] = [(q['tag'], q['kind'], list(q['body'].exterior.coords), q['h'], False) for q in L]
    json.dump(o, open(f'{HERE}/schedules/F_agent_bodies.json', 'w')); print(len(o), 'rooms,', sum(map(bool, o.values())), 'with boards or racks')
