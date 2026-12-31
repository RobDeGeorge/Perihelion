"""Walks in the big halls, measured in the 3D model, and the doors to the stairs and the refuges of source/halls.py drawn on the plans.
The numbers come from source/check_walk.py and source/check_routes.py: a person of 1.80 m walks over the collision model on a grid of 0.36 m, round every machine, rack and column. They are kept in schedules/A_routes.json.
To measure again: python check_walk.py ../bevy_demo/assets/ships walk.pkl (in source/, with bpy), then python arch_routes.py walk.pkl (here)."""
import json, os, sys, glob, hashlib, math
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = f'{HERE}/schedules/A_routes.json'; SRC_ = os.path.join(HERE, '../source'); SHIP = os.path.join(HERE, '../bevy_demo/assets/ships')
sys.path.insert(0, SRC_)
def key(): return hashlib.sha1(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(f'{SHIP}/interior_*_collider.glb')+glob.glob(f'{SHIP}/corridors_*_collider.glb'))+[f'{SHIP}/layout.json', f'{SHIP}/deck_plan.json', f'{SRC_}/halls.py'])).hexdigest()[:12]
PARTS = {'aft': (-9e9, -60., lambda y: y < -180), 'fore': (-300., 9e9, lambda y: y >= -180)}          # the walk is cut in two, or it needs 13 GB: the places of each part, and which rooms are measured in it
def measure(pkl, part):
    """The loop of check_routes.py over the halls is done here again, one by one. One half of the ship. No walk to safety is longer than the overlap, 240 m, except those of the halls aft, which lie in one part"""
    import numpy as np, pickle; lo, hi, own = PARTS[part]; pts, keys, ed = pickle.load(open(pkl, 'rb')); ok = [i for i, p in enumerate(pts) if lo < p[1] < hi]; K = {keys[i] for i in ok}; tmp = f'{pkl}.{part}{os.getpid()}'; pickle.dump(([pts[i] for i in ok], [keys[i] for i in ok], [e for e in ed if e[0] in K and e[1] in K]), open(tmp, 'wb')); del pts, keys, ed, K, ok; pkl = tmp
    src = open(f'{SRC_}/check_routes.py').read().split("print('halls too far from safety'")[0].replace('import json, sys, json', 'import json, json'); a_, b_ = src.index('import multiprocessing'), src.index('from shapely import contains_xy'); src = src[:a_]+src[b_:]; v = dict(sys=type('S', (), dict(argv=['', SHIP, pkl], exit=None))); exec(compile(src, 'check_routes.py', 'exec'), v); P, D, Sr, near, of, LIM = (v[k] for k in ('P', 'D', 'S', 'near', 'of', 'LIMIT')); st = [i for n, _, i in near if n.startswith('STAIRS')]; D1, _, S1 = v['dijkstra'](v['G'], indices=np.array(st), min_only=True, return_predecessors=True); out = {}
    for n, (x0, x1, y0, y1, z0, z1) in v['halls_'].items():
        if (part == 'aft') != (y1 <= -89): continue          # the spine bays and all halls forward of them: fore
        m = np.where((P[:, 0] > x0+.4) & (P[:, 0] < x1-.4) & (P[:, 1] > y0+.4) & (P[:, 1] < y1-.4) & (P[:, 2] > z0) & (P[:, 2] < z1))[0]; m = m[~((P[m, 0] > 15.8) & (P[m, 0] < 30.2) & (P[m, 1] > 268.7) & (P[m, 1] < 279.1))]; m = m[np.isfinite(D[m])]; w, w1 = m[np.argmax(D[m])], m[np.argmax(D1[m])]; lost = (0., '', None)
        for g in {of[i] for i in np.unique(Sr[m]) if i in of}:
            D2 = v['dijkstra'](v['G'], indices=[i for _, k, i in near if k != g], min_only=True); u = m[[of.get(s) == g for s in Sr[m]]]; k = u[np.argmax(D2[u])]; lost = max(lost, (float(D2[k]), g, [round(float(q), 1) for q in P[k]]), key=lambda q: q[0])
        pt = lambda i: [round(float(q), 1) for q in P[i]]; out[n] = dict(safe=round(float(D[w]), 1), at=pt(w), to=of[Sr[w]], stair=round(float(D1[w1]), 1), stair_at=pt(w1), stair_to=of[S1[w1]], over=round(float((D1[m] > LIM).mean()), 3), lost=round(lost[0], 1), lost_what=lost[1], lost_at=lost[2])
    import halls as H_; T_ = v['T']; lv = {}; Q_, O_, S_, K_, J_, N_ = H_.PROP, H_.OXY, H_.SHIELD, H_.CIST, H_.JUMP, H_.ENERGY                    # the new halls, floor by floor: to a door of the hall, to the next one, to the main way out
    for n, (x0, x1, y0, y1), zs, ds in [*[(f"propellant hall{'SP'[k < 0]}", (min(k*Q_['x0'], k*80.5), max(k*Q_['x0'], k*80.5), Q_['y0'], Q_['y1']), (Q_['floor'], *Q_['walk']), [(k*Q_['way_x'], Q_['y0'], 0.), (k*Q_['x0'], O_['way_y'], O_['walk']), (k*Q_['x0'], O_['way_y'], O_['low'][0])]) for k in (1, -1)], *[(f'oxygen room, {m}', (-O_['hx'], O_['hx'], O_['y0'], O_['y1']), z, [(k*O_['hx'], O_['way_y'], z[-1]) for k in (1, -1)]) for m, z in (('upper', (O_['up'][0], O_['walk'])), ('lower', (O_['low'][0],)))], ('shield tank tunnel', (S_['x']-9, S_['x']+9, S_['y0'], S_['y1']), (S_['deck'],), [(S_['x'], S_['y0'], S_['deck'])]), ('cistern', (-K_['hx'], K_['hx'], K_['y0'], K_['y1']), (K_['z0'],), [(x, K_['y0'], K_['z0']) for x in K_['ways']]), ('jump hall', (-J_['hx'], J_['hx'], J_['y0'], J_['y1']), (J_['z0'], 0., 4.95), [(k*(J_['tube'][0]+.7), y, 0.) for k in (1, -1) for y in J_['ways']]), *[(f"energy store{'SP'[k < 0]}", (min(k*(N_['x']-19.5), k*(N_['x']+3)), max(k*(N_['x']-19.5), k*(N_['x']+3)), N_['y0'], N_['y1']), (N_['z0'], *N_['levels']), [(k*(N_['x']+r), N_['y0']+.6, z) for r, z in N_['ways']]) for k in (1, -1)]] if part == 'aft' else []:
        E_ = [];
        for p in ds: d_, i = T_.query(p); assert d_ < 1.6, (n, p, d_); E_.append(v['dijkstra'](v['G'], indices=i))
        E_ = np.array(E_)
        for z in zs: m = np.where((P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1) & (abs(P[:, 2]-z) < 1.05) & np.isfinite(D))[0]; e = np.sort(E_[:, m], axis=0); lv[f'{n} {z:+.0f}'] = dict(safe=round(float(D[m].max()), 1), door=round(float(e[0].max()), 1), second=round(float(e[1].max()), 1) if len(ds) > 1 else None, first=round(float(E_[0][m].max()), 1), stair=round(float(D1[m].max()), 1), places=len(m))
    if part == 'aft': Z_ = H_.HALL; m = np.where((abs(P[:, 0]) < Z_['hx']) & (P[:, 1] > Z_['y0']) & (P[:, 1] < Z_['y1']) & (abs(P[:, 2]-Z_['z0']) < 1.05) & np.isfinite(D))[0]; k = m[np.argmax(D[m])]; lv['reactor hall floor'] = dict(m=round(float(D[k]), 1), at=[round(float(q), 1) for q in P[k]], places=len(m))
    # charging: the two gates across the main corridor are shut
    from scipy.sparse import coo_matrix; g0, g1 = J_['gates']; C_ = v['G'].tocoo(); cor = (abs(P[:, 0]) < 2.6) & (abs(P[:, 2]) < 1.); y_ = P[:, 1]; shut = np.zeros(C_.nnz, bool)
    for g in (g0, g1): shut |= cor[C_.row] & cor[C_.col] & ((y_[C_.row] < g) != (y_[C_.col] < g))
    G2 = coo_matrix((C_.data[~shut], (C_.row[~shut], C_.col[~shut])), shape=C_.shape).tocsr(); al = [i for _, _, i in near]; D2, D3 = (v['dijkstra'](G2, indices=np.array(w), min_only=True) for w in (al, st)); ch = {}; free = np.ones(len(P), bool)
    def far_(n, m): m = np.where(m & np.isfinite(D))[0]; f = lambda d, a: dict(m=round(float(d[a].max()), 1), at=[round(float(q), 1) for q in P[a][np.argmax(d[a])]]) if len(a) else None; ch[n] = dict(safe=f(D, m), safe_shut=f(D2, m[np.isfinite(D2[m])]), stair=f(D1, m[np.isfinite(D1[m])]), stair_shut=f(D3, m[np.isfinite(D3[m])]), no_safe=int((~np.isfinite(D2[m])).sum()), no_stair=int((~np.isfinite(D3[m])).sum()), places=len(m))
    if part == 'aft':
        i0, i1 = T_.query((0, g0-.8, 0.))[1], T_.query((0, g1+.8, 0.))[1]; E0, E1 = (v['dijkstra'](v['G'], indices=i) for i in (i0, i1)); E2 = np.minimum(E0, E1); jm = (abs(P[:, 0]) < J_['hx']) & (y_ > J_['y0']) & (y_ < J_['y1']) & (P[:, 2] > J_['z0']-1) & (P[:, 2] < J_['z1']) & np.isfinite(E2); jh = jm & ~cor; tb = cor & (y_ > g0) & (y_ < g1); q = lambda d, m: dict(m=round(float(d[m].max()), 1), at=[round(float(c), 1) for c in P[m][np.argmax(d[m])]]); ch['clear hall'] = q(E2, jh); ch['clear hall, forward'] = q(E1, jh); ch['clear tube'] = q(E2, tb)
        far_('corridor aft of the gates', cor & (y_ < g0)); far_('all aft of the gates', (y_ < g0) & ~jm & np.isfinite(D1)); far_('energy stores', (abs(P[:, 0]) > 146) & (y_ > N_['y0']) & (y_ < N_['y1']))
    else: far_('corridor forward of the gates', cor & (y_ > g1) & (y_ < 146)); far_('spine cargo bays', (abs(P[:, 0]) > 2.8) & (abs(P[:, 0]) < 22.6) & (y_ > H_.SPINE['y0']) & (y_ < H_.SPINE['y1']) & (P[:, 2] > -13) & (P[:, 2] < 1.5))
    sw = {}          # from the doors of the switch rooms to the next refuge or stair
    if part == 'aft':
        import arch_jump as AJ_
        for t_, _, _, _, z_, _, (a_, b_), (c_, d_) in AJ_.switch_rooms(): e_, i = T_.query((a_+c_*.7, b_+d_*.7, z_)); assert e_ < .8, (t_, e_); sw[t_] = [round(float(D[i]), 1), of[Sr[i]]]
    mid = {r['id']: -sum(p[2] for p in r['footprint'])/len(r['footprint']) for r in json.load(open(f'{SHIP}/deck_plan.json'))['rooms']}; seen_ = [n for n, g, p in v['safe'] if own(p[1])]
    os.remove(tmp); json.dump(dict(key=key(), levels=lv, halls=out, rooms={i: d for d, i, t, p in v['far'] if own(mid[i])}, not_reached=[n for n in seen_ if n not in {q[0] for q in near}], charging=ch, switch=sw), open(f'{FILE}.{part}', 'w'), indent=0)
def join():
    A_, B_ = (json.load(open(f'{FILE}.{p}')) for p in ('aft', 'fore')); assert A_['key'] == B_['key'] == key(); json.dump({k: v if k == 'key' else v+B_[k] if isinstance(v, list) else {**v, **B_[k]} for k, v in A_.items()}, open(FILE, 'w'), indent=0); [os.remove(f'{FILE}.{p}') for p in ('aft', 'fore')]
OUT = f'{HERE}/schedules/A_oxygen_ways.json'; PX = 8.3          # x of the ways from the oxygen rooms to stairs P, halls.OXY_OUT
def oxygen_ways(pkl):
    """walks out of the two oxygen rooms: to stairs P it counts up to the first door of the lock, over the steps of the 3D model. Only the aft halls of the walk, or it needs 13 GB. Run: python arch_routes.py oxygen walk.pkl"""
    import pickle, numpy as np; pts, keys, ed = pickle.load(open(pkl, 'rb')); ok = [i for i, p in enumerate(pts) if abs(p[0]) < 82 and -304.6 < p[1] < -212 and -38 < p[2] < 31]; K = {keys[i] for i in ok}; tmp = f'{pkl}.oxy{os.getpid()}'; pickle.dump(([pts[i] for i in ok], [keys[i] for i in ok], [e for e in ed if e[0] in K and e[1] in K]), open(tmp, 'wb')); del pts, keys, ed
    src = open(f'{SRC_}/check_routes.py').read().split('halls_ = {}')[0].replace('import json, sys, json', 'import json, json'); v = dict(sys=type('S', (), dict(argv=['', SHIP, tmp], exit=None))); exec(compile(src, 'check_routes.py', 'exec'), v); P, G, T, dj = (v[k] for k in ('P', 'G', 'T', 'dijkstra')); os.remove(tmp)
    ref = {int(g.split()[1]): i for n, g, i in v['near'] if g.startswith('refuge')}; import halls as H; O_ = H.OXY
    def at(*p): d, i = T.query(p); assert d < .8, (p, d); return i
    m = lambda z: np.where((abs(P[:, 0]) < O_['hx']) & (P[:, 1] > O_['y0']) & (P[:, 1] < O_['y1']) & (abs(P[:, 2]-z) < 1.05))[0]; U, A_, L = m(O_['up'][0]), m(O_['walk']), m(O_['low'][0]); up, ga, lo = [at(PX, O_['y1']+.7, z+u) for z, u, _ in sorted(H.OXY_OUT['levels'], key=lambda q: [O_['up'][0], O_['walk'], O_['low'][0]].index(q[0]))]; d17, d32 = ([at(k*42.6, O_['way_y'], z) for k in (1, -1)] for z in (O_['walk'], O_['low'][0])); out = [at(k*H.PROP['way_x'], -298.6, 0.) for k in (1, -1)]; o = {}
    for n, s, w in (('floor to R124', U, [ref[124]]), ('floor to a hall door', U, d17), ('floor to stairs P', U, [up]), ('floor to the gallery door of stairs P', U, [ga]), ('gallery to R124', A_, [ref[124]]), ('gallery to a hall door', A_, d17), ('gallery to stairs P', A_, [ga]), ('gallery to stairs P or R124', A_, [ga, ref[124]]), ('floor to a hall refuge', U, [ref[114], ref[120]]), ('gallery to a hall refuge', A_, [ref[114], ref[120]]), ('gallery to any refuge', A_, [ref[114], ref[120], ref[124]]), ('lower to a hall door', L, d32), ('lower to a hall refuge', L, [ref[110], ref[116]]), ('lower to one hall refuge', L, [ref[110]]), ('lower to deck 23 through a hall', L, out), ('lower to deck 23 through one hall', L, out[:1]), ('lower to stairs P', L, [lo]), ('lower to stairs P or a hall refuge', L, [lo, ref[110], ref[116]])):
        d = dj(G, indices=w, min_only=True)[s]; d = np.where(np.isfinite(d), d, -1); k = int(np.argmax(d)); o[n] = [round(float(d[k]), 1), *[round(float(q), 1) for q in P[s[k]]]]
    f1, f2 = (at(k*PX, O_['y1']-3.3, O_['low'][0]) for k in (1, -1)); D1 = dj(G, indices=lo); two = np.minimum(D1, dj(G, indices=f2)+D1[f1])          # a second lock like the first at x -8.3: the same way from the foot of its steps
    for n, d in (('lower to stairs P or a second lock', two), ('lower to the second lock alone', dj(G, indices=f2)+D1[f1])): d = np.where(np.isfinite(d[L]), d[L], -1); k = int(np.argmax(d)); o[n] = [round(float(d[k]), 1), *[round(float(q), 1) for q in P[L[k]]]]
    json.dump(dict(key=key(), walks=o), open(OUT, 'w'), indent=0); return o
COUNT_ = f'{HERE}/schedules/A_ways_count.json'; SPEED = dict(healthy=(1.0, .5), carried=(.4, .25))          # m/s on the level and along a stair, cad/COORDINATION.md, rule before a jump
def count_ways(pkl, part):
    """Before a jump everybody aft of the count line walks forward to gate HD-23-7, and in an evacuation to the nearest escape pod room. Metres, metres of stair in them and minutes, place by place. The fastest way is taken, stairs at their own speed. Run: python arch_routes.py count walk.pkl"""
    import pickle, numpy as np, halls as H; from scipy.sparse import coo_matrix
    lo, hi = (-9e9, -40.) if part == 'aft' else (-300., 9e9); pts, keys, ed = pickle.load(open(pkl, 'rb')); ok = [i for i, p in enumerate(pts) if lo < p[1] < hi]; K = {keys[i] for i in ok}; tmp = f'{pkl}.count{os.getpid()}'; pickle.dump(([pts[i] for i in ok], [keys[i] for i in ok], [e for e in ed if e[0] in K and e[1] in K]), open(tmp, 'wb')); del pts, keys, ed, K, ok
    src = open(f'{SRC_}/check_routes.py').read().split('safe = []')[0].replace('import json, sys, json', 'import json, json'); v = dict(sys=type('S', (), dict(argv=['', SHIP, tmp], exit=None))); exec(compile(src, 'check_routes.py', 'exec'), v); P, G, T, dj = (v[k] for k in ('P', 'G', 'T', 'dijkstra')); os.remove(tmp); C = G.tocoo(); del G; up = abs(P[C.row, 2]-P[C.col, 2]) > .05; t_ = {k: coo_matrix((C.data/np.where(up, b, a), (C.row, C.col)), shape=C.shape).tocsr() for k, (a, b) in SPEED.items()}
    L = json.load(open(f'{SHIP}/layout.json')); R = json.load(open(f'{SHIP}/deck_plan.json'))['rooms']; pod = {r['id'] for r in R if r['type'] == 'Escape pods'}; door = {}
    for d in L:
        for q in d['doors']:
            if q['kind'] == 'room': door.setdefault(q['room'], []).append((*q['p'], d['floor']))
    at = lambda p, m=1.2: (lambda q: int(q[1]) if q[0] < m else None)(T.query(p)); pods = {}
    for i in sorted(pod):
        for p in door[i]:
            n = at(p)
            if n is not None and (P[n, 1] < H.COUNT) == (part == 'aft'): pods[n] = i
    def walk(src):
        """minutes both ways, and along the fastest way of a healthy person its metres and its metres of stair"""
        D, pr, S = dj(t_['healthy'], indices=src, min_only=True, return_predecessors=True); c = dj(t_['carried'], indices=src, min_only=True); return D, pr, S, c
    def worst(q, m):
        D, pr, S, c = q; m = m[np.isfinite(D[m])]
        if not len(m): return None
        k = int(m[np.argmax(D[m])]); i = k; a = b = 0.
        while pr[i] >= 0: j = int(pr[i]); l = float(np.linalg.norm(P[i]-P[j])); a += l; b += l*(abs(P[i, 2]-P[j, 2]) > .05); i = j
        return dict(m=round(a, 1), stair=round(b, 1), min=round(float(D[k])/60, 2), carried=round(float(c[m].max())/60, 2), at=[round(float(e), 1) for e in P[k]], to=pods.get(int(S[k]), ''), places=int(len(m)))
    x, y, z = P.T; box = lambda x0, x1, y0, y1, z0, z1: np.where((abs(x) > x0) & (abs(x) < x1) & (y > y0) & (y < y1) & (z > z0-.6) & (z < z1))[0]; h = H.HALL; e = H.ENGINE; p = H.PLANT; pr_ = H.PROP; o = H.OXY; n_ = H.NAC; en = H.ENERGY; ht = H.HEAT; ja = H.JUMP; sp = H.SPINE; g_ = H.SHIELD; k_ = H.CIST
    HA = {'Reactor hall': (0, h['hx'], h['y0'], h['y1'], h['z0'], h['z1']), 'Heat exchanger halls': (ht['x0'], ht['x1'], ht['aft'][0], ht['fore'][1], ht['z0'], ht['z1']), 'Engine halls': (e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1']), 'Upper engine plant': (0, p['hx'], p['y0'], p['y1'], *p['up']), 'Lower engine plant': (0, p['hx'], p['y0'], p['y1'], *p['low']), 'Nacelle drives': (n_['x']-n_['half'], n_['x']+n_['half'], n_['y0'], n_['y1'], n_['floor'], n_['top']), 'Energy stores': (en['x']-20, en['x']+3.2, en['y0'], en['y1'], en['z0'], en['z1']), 'Propellant halls': (pr_['x0'], 81, pr_['y0'], pr_['y1'], pr_['floor'], pr_['top']), 'Upper oxygen room': (0, o['hx'], o['y0'], o['y1'], *o['up']), 'Lower oxygen room': (0, o['hx'], o['y0'], o['y1'], *o['low']), 'Shield tank, tunnel': (abs(g_['x'])-9, abs(g_['x'])+9, g_['y0'], g_['y1'], g_['deck'], g_['deck']+3), 'Coolant cistern': (0, k_['hx'], k_['y0'], k_['y1'], k_['z0'], k_['z1']), 'Jump drive hall': (3.2, ja['hx'], ja['y0'], ja['y1'], ja['z0'], ja['z1']), 'Spine cargo bays': (sp['x0'], sp['x1'], sp['y0'], sp['y1'], sp['z0'], sp['z1'])} if part == 'aft' else {}
    fl = lambda r: np.where((abs(z-r['floor_y']) < .3) & (y < 1e9) & (x > min(a[0] for a in r['footprint'])) & (x < max(a[0] for a in r['footprint'])) & (y > min(-a[2] for a in r['footprint'])) & (y < max(-a[2] for a in r['footprint'])))[0]; own = [r for r in R if (sum(-a[2] for a in r['footprint'])/len(r['footprint']) < H.COUNT) == (part == 'aft')]; out = dict(key=key())
    q = walk(sorted(pods)); out['pod_rooms'] = sorted(set(pods.values())); out['pods'] = {r['id']: w for r in own for w in [worst(q, fl(r))] if w}; out['pods_halls'] = {k: w for k, b in HA.items() for w in [worst(q, box(*b))] if w}
    if part == 'aft':
        i = at((0., H.COUNT+1., 0.)); q = walk([i]); side = lambda m: m[y[m] < H.COUNT]; out['gate'] = {k: w for k, b in HA.items() for w in [worst(q, box(*b) if k != 'Spine cargo bays' else side(box(*b)))] if w}; out['gate']['Main corridor aft of the line'] = worst(q, side(box(-1, 2.7, -500, H.COUNT, 0, 1)))
        out['gate_rooms'] = {r['id']: w for r in own for w in [worst(q, fl(r))] if w}; out['gate_all'] = worst(q, np.where((y < H.COUNT) & np.isfinite(dj(t_['healthy'], indices=[i], min_only=True)))[0])
        # with a wheelchair: the lifts at the aft lobby serve decks 3 to 6 and 23. On the level to a lift door, then from the lobby of deck 23 to the gate
        lift = {}; dj1 = lambda n: dj(t_['healthy'], indices=[n], min_only=True)
        for d in L:
            for u in d['doors']:
                if u['kind'] == 'lift' and u['p'][1] < H.COUNT and d['floor'] in (0, 68, 72, 76, 80):
                    n = at((*u['p'], d['floor']))
                    if n is not None: lift.setdefault(round(d['floor']), []).append(n)
        base = min(float(q[0][n]) for n in lift[0]); wh = {}; e_ = abs(P[C.row, 2]-P[C.col, 2]) < .05; flat = coo_matrix((C.data[e_], (C.row[e_], C.col[e_])), shape=C.shape).tocsr()
        for f_, ns in lift.items():
            if f_: d_ = dj(flat, indices=ns, min_only=True); m = np.concatenate([fl(r) for r in own if abs(r['floor_y']-f_) < .1]); m = m[np.isfinite(d_[m])]; wh[f_] = dict(m=round(float(d_[m].max()), 1), places=int(len(m)))
        out['wheels'] = dict(decks=wh, corridor=round(base, 1))
    else: m = [at((s*3.6, b, 0.), 1.) for s in (1, -1) for b in sp['slots'] if b > H.COUNT]; assert None not in m; out['bays_out'] = worst(walk(m), box(sp['x0'], sp['x1'], sp['y0'], sp['y1'], sp['z0'], sp['z1']))          # the cargo bays, one hall on each side, out by the eight doors forward of the line
    json.dump(out, open(f'{COUNT_}.{part}', 'w'), indent=0)
def count_join():
    A_, B_ = (json.load(open(f'{COUNT_}.{p}')) for p in ('aft', 'fore')); assert A_['key'] == B_['key'] == key(); json.dump({**B_, **A_, 'pods': {**A_['pods'], **B_['pods']}, 'pod_rooms': [B_['pod_rooms'], A_['pod_rooms']]}, open(COUNT_, 'w'), indent=0); [os.remove(f'{COUNT_}.{p}') for p in ('aft', 'fore')]
@__import__('functools').lru_cache(None)
def count(): return json.load(open(COUNT_))
@__import__('functools').lru_cache(None)
def ox(): return {k: v[0] for k, v in json.load(open(OUT))['walks'].items()}
_d = {}
def data():
    if not _d:
        _d.update(json.load(open(FILE))); m, *p = json.load(open(OUT))['walks']['lower to stairs P']; h = _d['halls']['oxygen room, lower']; h.update(safe=m, at=p, to='lock of stairs P, not through hydrogen'); _d['levels']['oxygen room, lower -36'].update(safe=m)          # the way through a propellant hall does not count
    return _d
OVER = ('oxygen room, lower',)          # over the limit of 60 m, open point on A-297
def hall(*names): 
    """the worst of some halls of check_routes.py"""
    h = data()['halls']; L = [h[n] for n in names]; a, b, c = max(L, key=lambda q: q['safe']), max(L, key=lambda q: q['stair']), max(L, key=lambda q: q['lost']); return dict(a, stair=b['stair'], stair_at=b['stair_at'], stair_to=b['stair_to'], over=max(q['over'] for q in L), lost=c['lost'], lost_what=c['lost_what'], lost_at=c['lost_at'])
def name(t):
    """'STAIRS ES 71 220' -> 'stairs ES', 'refuge 12' -> 'refuge R12'"""
    w = t.split(); return 'refuge R'+w[1] if w[0] == 'refuge' else 'stairs R' if w[1].lstrip('-').isdigit() else 'stairs '+w[1]
OKC, REFC, REFT = '#0f7a4a', '#c9ecd9', '#0b5a36'
def on(z, clip):
    """is there a refuge or a hall door on this plan"""
    from shapely.geometry import Point; return any(clip.contains(shape(r).centroid) for _, r in refuges(None, z)) or any(clip.contains(Point(w[1][:2])) for w in ways(None, z))
def refuges(halls_=None, z=None): 
    import halls; return [(k+1, r) for k, r in enumerate(halls.REFUGES) if not r.get('gone') and (halls_ is None or r['hall'] in halls_) and (z is None or z[0] <= r['p'][2] < z[1])]
def ways(halls_=None, z=None): import halls; return [w for w in halls.WAYS if (halls_ is None or w[0] in halls_) and (z is None or z[0] <= w[1][2] < z[1])]
FARTHER = ('NACELLE', 'PROPELLANT', 'OXYGEN', 'SHIELD', 'CISTERN', 'ENERGY'); ROOMS_ = dict(PROPELLANT='propellant hall', OXYGEN='oxygen room')
def sign(w): return ('To the '+ROOMS_.get(w, w.lower()).replace('  ', ' ') if w.startswith(('MAIN', *FARTHER)) else w.title().replace('  ', ' ').replace(' Up', '').replace('And', 'and').replace('Stairs', 'To stairs'))
def shape(r):
    """outside of a refuge: 6.20 or 3.40 x 2.30 m, behind the wall or as a cabin on the floor"""
    from shapely.geometry import Polygon; h = 3.1 if r['room'] == 8 else 1.7; (x, y, _), (a, b) = r['p'], r['n']; t = (-b, a); return Polygon([(x+t[0]*u-a*v, y+t[1]*u-b*v) for u, v in ((-h, 0), (h, 0), (h, 2.3), (-h, 2.3))])
def draw_safe(ax, T, halls_=None, z=None, fs=6, level=False, clip=None):
    """doors to stairs and refuges on a plan, with their tags. T None: no tags"""
    from sheet import draw, line, T2, t2; import arch_plan as P; from shapely.geometry import Point, LineString; from shapely.ops import unary_union
    n0 = len(ax.patches), len(ax.lines); seen = set()
    for h, (x, y, _), (a, b), words in ways(halls_, z):
        if (x, y) in seen: continue
        seen.add((x, y))
        if clip is not None and not clip.contains(Point(x, y)): continue
        t = (-b, a); inner = words.startswith(FARTHER); line(ax, [t2((x-t[0]*.96, y-t[1]*.96)), t2((x+t[0]*.96, y+t[1]*.96))], '#c0392b' if inner else OKC, 1.5, 9)          # the door to a nacelle leads farther in, it is no way out
        if T is not None and not words.startswith('MAIN'):
            m = [sign(words)]; wl = T2(LineString([(x-t[0]*30, y-t[1]*30), (x+t[0]*30, y+t[1]*30)]).buffer(.7)).union(T2(LineString([(x-a*3.2, y-b*3.2), (x+a*3.2, y+b*3.2)]).buffer(1.2))); wl = unary_union([wl, *[T2(g.buffer(.4)) for g in __import__('arch_bays').WAYS_]]) if words.startswith('NACELLE') else wl; reach = (3, 5, 7, 9, 12, 16, 21, 27)
            if not P.side_label(T, t2((x, y)), m, fs, '#c0392b' if inner else OKC, reach=reach, clear=wl): T.lost.pop(); P.side_label(T, t2((x, y)), m, fs, '#c0392b' if inner else OKC, reach=reach)
    for k, r in refuges(halls_, z):
        g = shape(r)
        if clip is not None and not clip.contains(g.centroid): continue
        draw(ax, T2(g), REFC, OKC, .35, 8); T is not None and T.used.append(T2(g))
    if halls_: [q.set_clip_on(False) for q in [*ax.patches[n0[0]:], *ax.lines[n0[1]:]]]
    for k, r in refuges(halls_, z) if T is not None else ():
        g = shape(r)
        if clip is not None and not clip.contains(g.centroid): continue
        if not (min(ax.get_xlim()) < T2(g).centroid.x < max(ax.get_xlim()) and min(ax.get_ylim()) < T2(g).centroid.y < max(ax.get_ylim())): continue
        b = T2(g).bounds; l = [f'R{k}']+([f"{r['p'][2]:+.0f}"] if level else []); q = P.tbox(*T2(g).centroid.coords[0], l, fs*1.16, 0, ax.mm, .1)
        if T2(g).contains(q): ax.text(*T2(g).centroid.coords[0], '\n'.join(l), fontsize=fs, linespacing=1.05, ha='center', va='center', color=REFT, zorder=12, weight='bold')
        else: P.side_label(T, T2(g).centroid.coords[0], l, fs, REFT, reach=(3.5, 5, 7, 9, 12, 16))
KEYS = lambda: [('line', OKC, '-', 'Way out of a hall: to a stair or the main corridor', 1.5), (REFC, OKC, None, 'Refuge, air for 24 hours, schedule A-608')]
def rows(items):
    """rows of the table 'Ways out' on a hall sheet; items = [(name, hall names)]"""
    import basis as B; L = B.WALK_MAX; return [[n, f"{h['safe']:.0f}", name(h['to']), 'yes' if h['safe'] <= L else 'no', f"{h['stair']:.0f}", name(h['stair_to']), f"{h['lost']:.0f}", name(h['lost_what'])] for n, q in items for h in [hall(*q)]]
COLS = [('Longest walk, m', 44, 'l'), ('To safety', 18, 'r'), ('Which', 24, 'l'), ('Under 60', 17, 'c'), ('To a stair', 18, 'r'), ('Which', 22, 'l'), ('If lost', 14, 'r'), ('Which is lost', 24, 'l')]
NOTE = 'Safety is a stair or a refuge. The walks are measured in the 3D model, round every machine, rack and column, from any place where a person can stand. If lost: the walk when the nearest stair or refuge cannot be used.'
def dot(ax, T, h, off=(8, 4)):
    """the worst place of a hall on its plan"""
    from sheet import t2; ax.plot(*t2(h['at'][:2]), marker='o', ms=4.5, c='#d0202e', zorder=9, clip_on=False); import arch_plan as P; P.side_label(T, t2(h['at'][:2]), [f"{h['safe']:.0f} m"], 7, '#d0202e', reach=(6, 9, 12, 16, 22))
if __name__ == '__main__' and sys.argv[1] == 'oxygen': print(oxygen_ways(sys.argv[2])); sys.exit()
if __name__ == '__main__' and sys.argv[1] == 'count':
    import subprocess
    if len(sys.argv) > 3: count_ways(sys.argv[2], sys.argv[3])
    else: [subprocess.run([sys.executable, __file__, 'count', sys.argv[2], p], check=True) for p in PARTS]; count_join()
    sys.exit()
if __name__ == '__main__' and len(sys.argv) > 2: measure(sys.argv[1], sys.argv[2]); sys.exit()          # each half in a process of its own, to give the memory back
if __name__ == '__main__': import subprocess; [subprocess.run([sys.executable, __file__, sys.argv[1], p], check=True) for p in PARTS]; join(); print(json.dumps(data()['halls'], indent=0)[:6000]); print(data()['not_reached'], sum(v > 60 for v in data()['rooms'].values()), 'rooms over 60 m')
