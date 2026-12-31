"""How far is it to safety? Shortest walk from every place in the big halls to the nearest stair or refuge (limit 60 m, cad/basis.py), and to a second one if the first is lost.
usage: python check_walk.py <assets> <walk.pkl>, then python check_routes.py <assets> <walk.pkl>"""
from collections import Counter
import json, sys, json, pickle, math, numpy as np, halls as H
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
A, W = sys.argv[1:3]; LIMIT = 60.; pts, keys, edges = pickle.load(open(W, 'rb')); P = np.array(pts); ix = {k: i for i, k in enumerate(keys)}; T = cKDTree(P)
a, b = np.array([(ix[p], ix[q]) for p, q in edges if p in ix and q in ix]).T; m = abs(P[a, 2]-P[b, 2]) < .46; a, b = np.r_[a[m], b[m]], np.r_[b[m], a[m]]      # a step that can be made one way can be made the other way
c = np.round(P[:, :2]/.36).astype(int); d = c[b]-c[a]; N1 = np.full((len(P)+1, 4), len(P))                                   # the four neighbours of every place, the last row stands for none
for k, (x, y) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))): m = (d[:, 0] == x) & (d[:, 1] == y); N1[a[m], k] = b[m]
I = np.arange(len(P)); go = lambda *k: go_(I, k)
def go_(i, k):
    for q in k: i = N1[i, q]
    return i
E = [np.c_[a, b]]
for u in range(4):                       # over a corner, and two on and one aside, only where every way round is open
    for w in ((u+1) % 4, (u+3) % 4):
        for r in ((go(u, w), go(w, u)), (go(u, u, w), go(u, w, u), go(w, u, u))): m = (r[0] < len(P)) & np.all([q == r[0] for q in r], axis=0); E.append(np.c_[I[m], r[0][m]])
E = np.concatenate(E); E = np.unique(np.r_[E, E[:, ::-1]], axis=0); L = np.linalg.norm(P[E[:, 0]]-P[E[:, 1]], axis=1); G = coo_matrix((L, (E[:, 0], E[:, 1])), shape=(len(P),)*2).tocsr()
safe = []                                # (name, group, place): every door of one stair is the same stair
for d in json.load(open(f'{A}/layout.json')):
    for q in d['doors']:
        if q['kind'] == 'stair': safe.append((f"{q['label']} deck {round((92-d['floor'])/4)}", f"{q['label']} {round(q['p'][0])} {round(q['p'][1])}", (*q['p'], d['floor'])))
for k, f in enumerate(H.REFUGES): f.get('gone') or safe.append((f"refuge {f['hall']} {k+1}", f'refuge {k+1}', (f['p'][0]+.7*f['n'][0], f['p'][1]+.7*f['n'][1], f['p'][2])))
o_ = H.OXY_OUT; safe += [(f'lock {z:.0f}', next(g for n, g, _ in safe if g.startswith('STAIRS P ')), (o_['x'], H.OXY['y1']+.7, z+u)) for z, u, _ in o_['levels']]      # the way to stairs P is protected from the lock on, as on sheet A-297; the door of the stairs is 12 m further
near = []
for n, g, p in safe:
    d, i = T.query(p)
    if d < 1.6: near.append((n, g, i))
    else: print('not reached on foot:', n, [round(e, 1) for e in p])
src = np.array([i for *_, i in near]); D, _, S = dijkstra(G, indices=src, min_only=True, return_predecessors=True)
grp = np.array([g for _, g, _ in near]); gid = {g: k for k, g in enumerate(dict.fromkeys(grp))}; of = {i: g for _, g, i in near}
halls_ = {}
def hall(n, x0, x1, y0, y1, z0, z1, pair=False):
    for k in ((1, -1) if pair else (1,)): halls_[n+(' SP'[k] if pair else '')] = (min(k*x0, k*x1), max(k*x0, k*x1), y0, y1, z0-.5, z1)
g, h, e, v, f, r, t, c, o, b_ = H.GARDEN, H.HOLD, H.ENGINE, H.VEH, H.FAB, H.HALL, H.HEAT, H.COLD, H.FORE, H.SENSOR
hall('garden', 9, g['hx'], g['y0'], g['y1'], g['z0'], g['z1'], True); hall('cargo hold', -h['hx'], h['hx'], h['y0'], h['y1'], h['z0'], h['z1']); [hall(f'cargo well {k}', h['wx0'], h['wx1'], h['wy'][a], h['wy'][a+1], h['well'], h['z0']-1, True) for a, k in ((0, 'aft'), (2, 'fore'))]; hall('engine hall', e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1'], True); hall('reactor hall', -r['hx'], r['hx'], r['y0'], r['y1'], r['z0'], r['z1'])
hall('vehicle hold', v['x0'], v['x1'], v['y0'], v['y1'], v['z0'], v['z1'], True); hall('fabrication hall', -f['hx'], f['hx'], f['y0'], f['y1'], f['z0'], f['z1']); hall('fabrication pit', f['px0'], f['px1'], *f['py'], f['pit'], f['z0']-1, True); [hall(f'heat exchanger hall {k}', t['x0'], t['x1'], *t[k], t['z0'], t['z1'], True) for k in ('aft', 'fore')]
hall('cold store', -c['dock'], c['dock'], c['y0'], c['y1'], c['z0'], c['z1']); q = c['vault']; hall('seed vault', *q, c['vz'], c['z1']); hall('fore stores', -o['x'], o['x'], o['y0'], o['y1'], o['z0'], o['z1']); hall('sensor bay', b_['xi'][0], b_['xo'][0], b_['y0'], b_['y1'], b_['z0'], b_['z1'][0], True)
p_ = H.PLANT; [hall(f'{n} engine plant', -p_['hx'], p_['hx'], p_['y0'], p_['y1'], *p_[k]) for n, k in (('upper', 'up'), ('lower', 'low'))]
s_ = H.SPINE; hall('spine cargo bays', s_['x0'], s_['x1'], s_['y0'], s_['y1'], s_['z0'], s_['z1'], True)
n_ = H.NAC; hall('nacelle drive', n_['x']-24.1, n_['x']+24.1, n_['y0'], n_['y1'], n_['floor'], n_['top'], True); hall('way to the nacelle', n_['u1'], 141.9, -394., -366., -12., 4.2, True)
p_ = H.PROP; hall('propellant hall', p_['x0'], 80.5, -304., p_['y1'], p_['floor'], p_['top']-6, True)
o_ = H.OXY; [hall(f'oxygen room, {n}', -41.9, 41.9, o_['y0'], o_['y1'], o_[k][0], o_[k][1]-4) for n, k in (('upper', 'up'), ('lower', 'low'))]
t_ = H.SHIELD; hall('shield tank tunnel', t_['x']-9, t_['x']+9, t_['wall'], t_['y1'], t_['deck'], t_['deck']+3); t_ = H.CIST; hall('cistern', -t_['hx'], t_['hx'], t_['wall'], t_['y1'], t_['z0'], t_['z1']-4)
t_ = H.ENERGY; hall('energy store', t_['x']+t_['corner'][0], t_['x']+t_['front'], t_['wall'], t_['y1'], t_['z0'], t_['z1'], True)
t_ = H.JUMP; hall('jump drive', -t_['hx'], t_['hx'], t_['y0'], t_['front'], t_['z0'], t_['z1'])
w_ = H.TANK; hall('water tank, gallery', w_['x0'], w_['xg'], w_['y0'], w_['yg'], w_['z0'], w_['deck']-1, True); hall('water tank, walkways', w_['x0'], 90., w_['y0'], w_['y1'], w_['deck'], w_['z1'], True); hall('water tank, cell 2', w_['xg'], 90., w_['cells'][0], w_['cells'][1], w_['z0'], w_['water']-3)
bad = 0
def far(q):
    """longest way to safety in one hall, with every place in reach and with one stair or refuge lost"""
    n, (x0, x1, y0, y1, z0, z1) = q
    m = np.where((P[:, 0] > x0+.4) & (P[:, 0] < x1-.4) & (P[:, 1] > y0+.4) & (P[:, 1] < y1-.4) & (P[:, 2] > z0) & (P[:, 2] < z1))[0]
    m = m[~((P[m, 0] > 15.8) & (P[m, 0] < 30.2) & (P[m, 1] > 268.7) & (P[m, 1] < 279.1))]      # not the platform of the freight lift, which moves
    off = (~np.isfinite(D[m])).mean() if len(m) else 0; m = m[np.isfinite(D[m])]; assert off < .005, (n, 'places cut off', off)      # table tops and the like that a walker can drop from but not reach
    if not len(m): return 1, f'FAIL {n} not reached at all'
    w = m[np.argmax(D[m])]; first = {of[i] for i in np.unique(S[m]) if i in of}; worst = 0, None, None
    for g_ in first:                      # lose one stair or refuge: how far is it to the next for those who used it
        keep = [i for _, k, i in near if k != g_]; D2 = dijkstra(G, indices=keep, min_only=True); u = m[[of.get(s) == g_ for s in S[m]]]; k = u[np.argmax(D2[u])]
        if D2[k] > worst[0]: worst = D2[k], g_, [round(q) for q in P[k]]
    good = D[w] <= LIMIT; return int(not good), (f"{'ok  ' if good else 'FAIL'} {n:26s} {D[w]:6.0f} m from {[round(q) for q in P[w]]} to {of.get(S[w])}; {(D[m] > LIMIT).mean()*100:3.0f} % too far; without it {worst[0]:.0f} m ({worst[1]}, from {worst[2]})")
import multiprocessing
with multiprocessing.get_context('fork').Pool(3) as pool:                         # the halls do not depend on each other
    for b_, line in pool.imap(far, halls_.items()): bad += b_; print(line, flush=True)
from shapely import contains_xy
from shapely.geometry import Polygon
far = []; inf = len(P); st = [i for n, _, i in near if n.startswith('STAIRS') or 'STAIRS' in n]; DS = dijkstra(G, indices=st, min_only=True)      # rooms: to a stair, refuges do not count
for r in json.load(open(f'{sys.argv[1]}/deck_plan.json'))['rooms']:
    q = [(p[0], -p[2]) for p in r['footprint']]; xs, ys = zip(*q); m = np.where((np.abs(P[:, 2]-r['floor_y']) < .3) & (P[:, 0] > min(xs)) & (P[:, 0] < max(xs)) & (P[:, 1] > min(ys)) & (P[:, 1] < max(ys)))[0]
    if r['type'].startswith('Hangar bay'): m = m[np.abs(P[m, 0]) < 41.6-.1*(P[m, 1]-186)-.6]      # inside the containment field, not on the ledge of the hull outside it
    m = m[contains_xy(Polygon(q), P[m, 0], P[m, 1])]; m = m[np.isfinite(DS[m])]
    if len(m): k = m[np.argmax(DS[m])]; far.append((round(float(DS[k]), 1), r['id'], r['type'], [round(float(e), 1) for e in P[k]]))
far.sort(reverse=True); over = [f for f in far if f[0] > LIMIT]; print('rooms measured', len(far), 'farther than', LIMIT, 'm from a stair', len(over), Counter(f[1][:2] for f in over)); [print('  ', *f) for f in over[:60]]
print('halls too far from safety', bad); sys.exit(bad > 0)
