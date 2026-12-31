"""Height of the water pipes where corridors cross. The rule gives 2.98 along the ship and 2.855 across; here each pipe of a crossing moves a little up or down in the crossing layer if that closes overlaps with the issued routes of the other sets, and never if it opens one more"""
import mech_keep as KP, os, json, math, collections, numpy as np
from shapely import STRtree, box as sbox
from shapely.geometry import LineString, Point
HERE = os.path.dirname(os.path.abspath(__file__)); LOW, HIGH = 2.780, 3.056; WET = ('chilled water flow', 'chilled water return', 'heating water flow', 'heating water return'); TOL = .010
def solid(a, b, w, h, rnd):
    if math.dist(a[:2], b[:2]) < .02: return (Point(a[:2]).buffer(w/2, 6) if rnd else sbox(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2)), min(a[2], b[2]), max(a[2], b[2])
    return LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2), min(a[2], b[2])-h/2, max(a[2], b[2])+h/2
def pieces(R, nm):
    o = []
    for i, r in enumerate(R):
        w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
        for a, b in zip(r['pts'], r['pts'][1:]): o.append((*solid(a, b, w, h, bool(r.get('d'))), (nm, i, r['sys'], r['tag'])))
    return o
def tune(o, floors, sets='PFET'):
    """-> number of (pipes moved, overlaps closed)"""
    X = [];
    for s in sets: X += pieces(KP.seen(s), s)
    X += pieces(o, 'M'); fl = lambda z: max((f for f in floors if f < z-2.6), default=None); T = STRtree([x[0] for x in X]); own = collections.defaultdict(list); [own[x[3][1]].append(k) for k, x in enumerate(X) if x[3][0] == 'M']
    # one pipe of one crossing: all points at the crossing height that hang together
    key = lambda i, p: (o[i]['sys'], round(p[0], 2), round(p[1], 2), round(p[2], 3)); par = {}
    def find(k):
        while par[k] != k: par[k] = par[par[k]]; k = par[k]
        return k
    low = lambda z: (lambda f: f is not None and (abs(z-f-2.98) < .0015 or abs(z-f-2.855) < .0015 or abs(z-f-2.92) < .0015))(fl(z))
    who = collections.defaultdict(set)
    for i, r in enumerate(o):
        if r['sys'] not in WET or not r.get('d'): continue
        for p in r['pts']:
            if low(p[2]): par.setdefault(key(i, p), key(i, p)); who[key(i, p)].add(i)
        for p, q in zip(r['pts'], r['pts'][1:]):
            if low(p[2]) and abs(p[2]-q[2]) < .001: par[find(key(i, p))] = find(key(i, q))
    G = collections.defaultdict(set); [G[find(k)].add(k) for k in par]; moved = closed = 0; dz_ = collections.defaultdict(float)
    def shifted(i, K, dz): return [[p[0], p[1], p[2]+dz] if key(i, p) in K else p for p in o[i]['pts']]
    def cost(rs, pts):
        n = 0; m = collections.Counter()
        for i in rs:
            r = o[i]; d = r['d']
            for a, b in zip(pts[i], pts[i][1:]):
                g, z0, z1 = solid(a, b, d, d, True)
                for k in T.query(g, predicate='intersects'):
                    x = X[k]; w = x[3]
                    if w[0] == 'M' and (w[1] in rs or w[2] == r['sys'] or w[3] == r['tag'] and w[2] == r['sys']): continue
                    v = min(z1, x[2])-max(z0, x[1])
                    if v > TOL and g.intersection(x[0]).area > TOL*TOL: m[(i, *w)] = max(m[(i, *w)], v)
        return len(m), sum(m.values())
    for root in sorted(G):
        K = G[root]; rs = sorted({i for k in K for i in who[k]}); z = next(iter(K))[3]; f = fl(z); d = max(o[i]['d'] for i in rs); base = cost(rs, {i: o[i]['pts'] for i in rs})
        if not base[0]: continue
        best = (base[0], 0., base[1], 0.)
        for c in np.arange(round(LOW+d/2, 3), HIGH-d/2+1e-6, .005):
            dz = round(float(c)-(z-f), 3); n, v = cost(rs, {i: shifted(i, K, dz) for i in rs}); q = (n, abs(dz), v, dz)
            if n < base[0] and q < best: best = q
        if best[3]:
            for i in rs:
                pt_ = shifted(i, K, best[3]); o[i]['pts'] = [[*p[:2], round(p[2], 3)] for p in pt_]
            for i in rs:                                                        # the others see it at its new place
                for k, (a, b) in zip(own[i], zip(o[i]['pts'], o[i]['pts'][1:])): X[k] = (*solid(a, b, o[i]['d'], o[i]['d'], True), X[k][3])
            moved += 1; closed += base[0]-best[0]; dz_[round(best[3], 2)] += 1
    return moved, closed, dict(sorted(dz_.items()))
RULE = 2.80; _L = {}
def low():
    """(places where water pipes stand under RULE, their decks, lowest underside, [(deck, x, y, what)] lights and exit signs of the electrical set within 0.15 m), from the issued routes"""
    if _L: return _L['v']
    from sheet import DK; import elec_light as EL; o = {}; seen = {}; bot = 9.
    for r in json.load(open(f'{HERE}/routes/M.json')):
        if r['sys'] not in WET or not r.get('d') or 'corridor' in r['tag']: continue
        for a, b in zip(r['pts'], r['pts'][1:]):
            f = max((z for z in DK if z < a[2]-2.6), default=None)
            if f is not None and abs(a[2]-b[2]) < .001 and RULE-.1 < a[2]-f-r['d']/2 < RULE-.0015: o.setdefault(f, []).append(solid(a, b, r['d'], r['d'], True)[0]); bot = min(bot, a[2]-f-r['d']/2)
    spots = 0
    for z, G in o.items():
        from shapely.ops import unary_union; u = unary_union([g.buffer(.6) for g in G]); spots += len(getattr(u, 'geoms', [u])); pipe = unary_union(G); I = []
        for p, t, ty, *_ in EL.corridor(z)[0]: l, w = EL.LUM[ty][3]; t = np.array(t); I.append(('corridor light', p, LineString([np.array(p)-t*l/2, np.array(p)+t*l/2]).buffer(w/2, cap_style=2)))
        I += [('exit sign', p, Point(p).buffer(EL.LUM['X1'][3][0]/2)) for p, _ in EL.exits(z)]
        for r in DK[z].rooms: I += [(f'sensor of {r.id}', p, Point(p).buffer(.05)) for p in EL.room_lights(z, r.id)['sensors']]
        for nm, p, g in I:
            if pipe.distance(g) < .15: seen[(DK[z].no, round(float(p[0]), 1)+0., round(float(p[1]), 1), nm)] = 1
    _L['v'] = (spots, sorted(DK[z].no for z in o), bot, sorted(seen)); return _L['v']
def low_text():
    n, d, b, L = low()
    return [f'At {n} places on decks {" and ".join(map(str, d))} water pipes stand under {RULE:.2f}, down to {b:.2f}, to clear pipes of other sets.', 'No light, sign or sensor stands within 0.15 m of them.' if not L else f'Open point, lights and signs within 0.15 m of these pipes: '+'; '.join(f'deck {k} {nm} x {x:.1f}, y {y:.1f}' for k, x, y, nm in L)+'.']
def _sum(f): import hashlib; return hashlib.sha1(open(f, 'rb').read()).hexdigest()
def _seen(): f = f'{HERE}/schedules/.clash_M.sha'; return open(f).read() if os.path.exists(f) else ''
def left():
    """overlaps over 10 mm of this set in the clash check over all sets (python clash.py): ({set: number}, largest mm), None if the check is older than the routes"""
    import csv, collections; f, m = f'{HERE}/schedules/clash.csv', f'{HERE}/routes/M.json'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(m) and _sum(m) != _seen(): return None
    os.path.getmtime(f) >= os.path.getmtime(m) and open(f'{HERE}/schedules/.clash_M.sha', 'w').write(_sum(m))
    R_ = [r for r in csv.DictReader(open(f)) if 'M' in (r['set 1'], r['set 2'])]; return collections.Counter(r['set 2'] if r['set 1'] == 'M' else r['set 1'] for r in R_), max((int(r['overlap mm']) for r in R_), default=0)
def open_points():
    n, d, b, L = low(); q = left(); P = []
    if L: P.append((f'{len(L)} corridor lights and exit signs of deck {", ".join(sorted({str(k) for k, *_ in L}))} under low pipes', f'Water pipes stand down to {b:.2f} there, within 0.15 m of the light in plan. Places on M-301', 'Lighting or this set: lead'))
    if q and q[0]: P.append((f'{sum(q[0].values())} overlaps over 10 mm with this set are left', ', '.join(f'{v} with {k}' for k, v in q[0].most_common())+f'; the largest {q[1]} mm. Places in clash.csv. Most are ducts where a pipe goes up, and flat pipes at crossings', 'Lead: coordination'))
    f = f'{HERE}/schedules/A_in_corridors.csv'
    if os.path.exists(f):
        import csv; R_ = [r for r in csv.DictReader(open(f)) if r['Set'] == 'M']; dk_ = 'Door within 1 m' if R_ and 'Door within 1 m' in R_[0] else 'In front of door'; dr = [r for r in R_ if 'left' in r[dk_]]; lo = min(R_, key=lambda r: float(r['Left, m']), default=None)
        if lo: P.append((f'{len(R_)} groups of upright pipes and ducts stand in corridors'+(f', {len(dr)} of them in front of a door' if dr else ''), '; '.join(f"deck {r['Deck']}, {r['What']}: door {r[dk_].replace(' left', ' m left')}" for r in dr)+('; ' if dr else '')+f"narrowest corridor {lo['Left, m']} m, deck {lo['Deck']} at x {lo['x']}, y {lo['y']}. All places in A_in_corridors.csv", 'Architecture: accept, or a place beside the door'))
    return P
def lift_24(o):
    """deck 24, x 69, y 314: the chilled water return rises 15 mm in 6.2 m, then runs level under ladder CL-24-Aa, which set E lifts by 20 mm. -> number of points moved"""
    a, b, up, n, S = np.array((71.672, 306.601)), np.array((68.926, 314.446)), .015, 0, 6.2; L = np.linalg.norm(b-a); u = (b-a)/L
    for r in o:
        if r['tag'] != 'CHW-24' or r['sys'] != 'chilled water return': continue
        P = []
        for p in r['pts']:
            v = np.array(p[:2], float)-a; s = float(v@u); near = abs(float(v[0]*u[1]-v[1]*u[0])) < .22 and .01 < s < L+.22 and abs(p[2]+.723) < .0015; n += near; P.append([*p[:2], round(float(p[2])+up*min(1., s/S), 4)] if near else list(p))
        if len(P) == 2 and n and math.dist(P[0][:2], a) < .01 and math.dist(P[1][:2], b) < .01: P.insert(1, [round(float(c), 3) for c in a+u*S]+[P[1][2]])
        r['pts'] = P
    if any(r['tag'] == 'CHW-24' and r['sys'] == 'chilled water return' and any(math.dist(p[:2], a) < .01 and abs(p[2]+.715) < .0015 for p in r['pts']) for r in o): return 0      # pipe of 110 mm: its foot already lies where the lifted pipe of 126 mm had it
    n = int(n); assert n == 4, ('deck 24, pipe under the ladder', n); return n
