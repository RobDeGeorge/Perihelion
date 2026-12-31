"""Fire protection calculations: sprinkler heads in the real room shapes, pipes, hydraulics head by head, clean agent, mist, detection, stations. After NFPA 13, 14, 72, 101, 2001.
run() does everything once and returns the results; fire.py only draws them. Units: L/min, bar, mm, m."""
import copy, os, csv
from plumb_kit import *
import plumb_types
import plumb_calc as PC
Q_, KIND = collections.namedtuple('Q_', 'density area cover'), {}
HZ = {k: Q_(*v) for k, v in B.HAZARD.items() if isinstance(v, tuple)}
SPACE = {'LH': 4.6, 'OH1': 4.6, 'OH2': 4.6, 'EH1': 3.7}; KF = {'LH': 80., 'OH1': 80., 'OH2': 115., 'EH1': 115.}; HOSE = {'LH': (379, 30), 'OH1': (946, 60), 'OH2': (946, 60), 'EH1': (1893, 90)}   # hose allowance L/min, minutes
SYS_MAX = {'LH': 4831, 'OH1': 4831, 'OH2': 4831, 'EH1': 3716}   # m2 one control assembly may serve on a deck
P_MIN, WALL_MIN, HEAD_MIN = .5, .10, 1.8
SMOKE, HEAT = (9.1, 6.4), (6.1, 4.3)      # spacing and the furthest any ceiling point may be from a detector (0.7 x spacing)
haz = lambda r: B.TYPES[r.type]['hazard']
# ---- points in a room
def grid_points(g, u, S, A, wall=None):
    """points in polygon g on rows square to u: spacing at most S, half of that to the walls, floor area per point at most A. Rows follow the shape of the room, so oblique walls are served too"""
    u = np.array(u, float); v = np.array((-u[1], u[0])); C = np.array(g.exterior.coords); pu, pv = C@u, C@v; u0, u1 = pu.min(), pu.max(); L = u1-u0; W = pv.max()-pv.min()
    if g.area <= A and L <= S and W <= S:
        c = g.centroid if g.buffer(-.3).contains(g.centroid) else g.representative_point(); return [(c.x, c.y)]
    best = None
    for nu in range(math.ceil(L/S-1e-6), math.ceil(L/S)+10):
        du = L/nu; P = []
        for i in range(nu):
            s = u0+(i+.5)*du; strip = g.intersection(LineString([u*s+v*(pv.min()-1), u*s+v*(pv.max()+1)])); band = g.intersection(Polygon([u*(s-du/2)+v*(pv.min()-1), u*(s+du/2)+v*(pv.min()-1), u*(s+du/2)+v*(pv.max()+1), u*(s-du/2)+v*(pv.max()+1)]))
            for ln in getattr(strip, 'geoms', [strip]):
                if ln.is_empty or ln.length < .35: continue
                a = np.array(ln.coords[0]); b = np.array(ln.coords[-1]); l = ln.length; near = [q for q in polys(band) if q.distance(ln) < .01]; ar = sum(q.area for q in near); wd = max(l, ar/du); n = max(math.ceil(wd/S-1e-6), math.ceil(ar/A-1e-6), 1)
                P += [tuple(a+(b-a)*(k+.5)/n) for k in range(n)]
        if P and covered(g, P, S, A): best = P; break
    if best is None: raise ValueError(f'no head layout for a shape of {g.area:.0f} m2')
    return best
def samples(g, st=None):
    st = st or max(.2, min(.6, math.sqrt(g.area)/14)); x0, y0, x1, y1 = g.bounds; X_, Y_ = np.meshgrid(np.arange(x0+st/2, x1, st), np.arange(y0+st/2, y1, st)); from shapely import contains_xy; m = contains_xy(g, X_, Y_); return np.c_[X_[m], Y_[m]], st
def near_of(g, P, A=None):
    """which head each sample of the floor belongs to, and how far it is"""
    from scipy.spatial import cKDTree; s, st = samples(g, None if A is None else max(.12, min(.6, math.sqrt(A)/16, math.sqrt(g.area)/14))); d, i = cKDTree(np.array(P)).query(s); return s, d, i
def covered(g, P, S, A):
    s, d, near = near_of(g, P, A)
    if not len(s): return True
    a = np.bincount(near, minlength=len(P))*g.area/len(s)
    if d.max() > .75*S or a.max() > A*1.02: return False
    if len(P) > 1: D = np.sqrt(((np.array(P)[:, None]-np.array(P)[None])**2).sum(2)); np.fill_diagonal(D, 9); return D.min() >= HEAD_MIN-1e-6
    return True
def head_area(g, P, A): s, d, i = near_of(g, P, A); return np.minimum(np.bincount(i, minlength=len(P))*g.area/len(s), A)
def heads(r):
    """[(x, y, m2 served)] of one sprinklered room, by its hazard class; closed wet cells up to 5.1 m2 with a hard finish have none (NFPA 13, 9.2.4)"""
    h = haz(r); q = HZ[h]; out = []; u = axes(r)[1]
    for g in PC_parts(r):
        if g.area < 5.1 and len(PC_parts(r)) > 1: continue
        P = grid_points(g, u, SPACE[h], q.cover); out += [(x, y, a) for (x, y), a in zip(P, head_area(g, P, q.cover))]
    return out
@functools.lru_cache(None)
def _parts(i):
    """parts of a room without the stair that stands in it (room.full less room.fp, geom.py): no head, detector or pipe of the room belongs there"""
    r = by_id()[i]; S = wells(r, .02)
    if S.is_empty: return parts(r)
    f = copy.copy(r); f.fp = r.full; o = [q for a in parts(f) for q in polys(a.difference(S)) if q.area > 1.5 and q.area > .3*a.area]; return sorted(o, key=lambda q: -q.area) or [r.fp]
def wells(r, e=.15): return r.full.difference(r.fp).buffer(e, join_style=2) if getattr(r, 'full', None) is not None else Polygon()
PC_parts = lambda r: _parts(r.id)
def along_halls(d, S, reach, off=0.):
    """points on the corridor centre lines, at most S apart, every corridor point within reach; none closer than 1.8 m to another"""
    out = []
    for p, w, c in d.paths:
        ln = LineString([*p, p[0]] if c else p); cs = list(ln.coords)
        for a, b in zip(cs, cs[1:]):
            l = math.dist(a, b); n = max(1, math.ceil(l/S-1e-6)); out += [((a[0]+(b[0]-a[0])*(k+.5)/n), (a[1]+(b[1]-a[1])*(k+.5)/n)) for k in range(n)]
    keep = []
    for q in out:
        if d.hall.contains(Point(q)) and all(math.dist(q, k) >= min(HEAD_MIN+.02, S*.45) for k in keep): keep.append(q)
    s, _ = samples(d.hall, .5)
    if not len(s): return keep
    for _ in range(80):
        D = np.sqrt(((s[:, None]-np.array(keep)[None])**2).sum(2)).min(1); i = D.argmax()
        if D[i] <= reach: break
        cand = [n for n in [tuple(s[j]) for j in np.argsort(((s-s[i])**2).sum(1))[:200]] if d.hall.buffer(-.4).contains(Point(n)) and all(math.dist(n, k) >= HEAD_MIN+.02 for k in keep)]
        if not cand: s = np.delete(s, i, 0); continue
        keep.append(cand[0])
    return keep
# ---- pipes of a room: a cross main along the room with branch lines square to it
SCHED = {'LH': [(2, 25), (3, 32), (5, 40), (10, 50), (30, 65), (60, 80), (9999, 100)], 'OH1': [(2, 25), (3, 32), (5, 40), (10, 50), (20, 65), (40, 80), (9999, 100)], 'EH1': [(1, 32), (2, 40), (4, 50), (6, 65), (13, 80), (60, 100), (9999, 150)], 'OH2': [(1, 25), (3, 32), (4, 40), (8, 50), (13, 65), (40, 80), (9999, 100)]}
V_MAX = 8.          # m/s in any sprinkler pipe of a design area. NFPA 13 sets no limit; the friction is in the calculation
def pipe_dn(h, n): return next(d for k, d in SCHED[h] if n <= k)
def comb(r, P, start):
    """comb_() for a free room. Where a stair stands in the room (wells) the cross main takes the lane with the fewest crossings, and a branch cut by the shaft hangs on the nearest pipe beside it"""
    S = wells(r)
    if S.is_empty: return comb_(r, P, start)
    v = axes(r)[2]; S = S.buffer(-.05); hit = lambda *q: LineString(q).intersects(S); pv = np.array([p[:2] for p in P])@v; C = sorted({*pv.round(2), *np.arange(pv.min(), pv.max(), .1).round(2)}, key=lambda q: abs(q-np.median(pv)))
    E = min((comb_(r, P, start, c) for c in C), key=lambda E: sum(max(n, 4) for a, b, n in E if hit(a, b))); H = [(round(float(p[0]), 3), round(float(p[1]), 3)) for p in P]; K_ = list(H)
    def f(p):
        q = next((h for h in K_ if math.dist(h, p[:2]) < .02), None)
        if q is None: q = (round(float(p[0]), 3), round(float(p[1]), 3)); K_.append(q)
        return q
    G = nx.Graph([(f(a), f(b)) for a, b, n in E if not hit(a, b) and f(a) != f(b)])
    for a, b in list(G.edges):                            # a head on the line of a pipe hangs on that pipe
        on = sorted((h for h in H if h not in (a, b) and LineString([a, b]).distance(Point(h)) < .02), key=lambda h: math.dist(a, h))
        if on: G.remove_edge(a, b); nx.add_path(G, [a, *on, b])
    G.add_nodes_from(H); s0 = f(start); G.add_node(s0)
    while True:
        A = nx.node_connected_component(G, s0); B = [n for n in G if n not in A and nx.node_connected_component(G, n) & set(H)]
        if not B: break
        w = [(abs(a[0]-b[0])+abs(a[1]-b[1]), a, k, b) for b in B for a in A for k in ((a[0], b[1]), (b[0], a[1])) if not hit(a, k, b)]
        if not w: raise ValueError(f'{r.id}: no way for the sprinkler pipe round the stair')
        _, a, k, b = min(w); [G.add_edge(*e) for e in ((a, k), (k, b)) if e[0] != e[1]]
    T = nx.bfs_tree(G, s0); n_ = {}
    for q in reversed(list(nx.topological_sort(T))): n_[q] = (q in H)+sum(n_[c] for c in T[q])
    assert n_[s0] == len(P), (r.id, n_[s0], len(P)); return [(a, b, n_[b]) for a, b in T.edges if n_[b] and math.dist(a, b) > .005]
def comb_(r, P, start, vs=None):
    """[(a, b, heads downstream)] from the entry point through the cross main and the branch lines to the heads"""
    _, u, v, lu, lv = axes(r); X_ = np.array([p[:2] for p in P]); pu, pv = X_@u, X_@v; s = np.array(start); su, sv = float(s@u), float(s@v); vs = min(np.unique(pv.round(2)), key=lambda q: abs(q-np.median(pv))) if vs is None else vs; cols = collections.defaultdict(list)
    for i in range(len(P)): cols[min(cols, key=lambda c: abs(c-pu[i])) if cols and min(abs(c-pu[i]) for c in cols) < .35 else pu[i]].append(i)
    W = lambda a, b: tuple(map(float, u*a+v*b)); out = []; c0 = min(max(su, min(cols)), max(cols)); nall = len(P)
    if abs(su-c0) > .01: out.append((W(su, sv), W(c0, sv), nall))
    if abs(sv-vs) > .01: out.append((W(c0, sv), W(c0, vs), nall))
    for sg in (1, -1):
        cs = sorted([c for c in cols if (c-c0)*sg > 1e-6], key=lambda c: (c-c0)*sg); a = c0
        for k, c in enumerate(cs): out.append((W(a, vs), W(c, vs), sum(len(cols[q]) for q in cs[k:]))); a = c
    for c, I in cols.items():
        for sg in (1, -1):
            J = sorted([i for i in I if (pv[i]-vs)*sg > 1e-6], key=lambda i: (pv[i]-vs)*sg); a = W(c, vs)
            for k, i in enumerate(J): b = tuple(map(float, X_[i])); out.append((a, b, len(J)-k)); a = b
        for i in I:
            if abs(pv[i]-vs) <= 1e-6 and abs(pu[i]-c) > .01: out.append((W(c, vs), tuple(map(float, X_[i])), 1))
    return [q for q in out if math.dist(q[0], q[1]) > .005]
# ---- hydraulics
def solve(E, src, heads_, need, ps=None):
    """pressure in a looped network. E = [(node, node, d mm, equivalent length m)], heads_ = {node: (K, m above the main)}, need = {node: L/min}. Finds the pressure at src that gives every head its water -> (pressure at src, {node: bar}, {node: L/min}, [flow per pipe])"""
    N = {n: i for i, n in enumerate(dict.fromkeys(q for e in E for q in e[:2]))}; I = np.array([N[e[0]] for e in E]); J = np.array([N[e[1]] for e in E]); R_ = np.array([6.05e5*e[3]/(120**1.85*e[2]**4.87) for e in E]); s = N[src]; n = len(N); hi = np.array([N[k] for k in heads_]); K_ = np.array([v[0] for v in heads_.values()]); dz = np.array([v[1] for v in heads_.values()])*.0981; nd = np.array([need[k] for k in heads_]); free = np.array([i for i in range(n) if i != s]); x = 1.85
    def at(P0, p, q):
        """gradient method after Todini: Newton steps on the pipe and head equations together"""
        for it in range(60):
            aq = np.maximum(np.abs(q), 2.); g = 1/(x*R_*aq**(x-1)); q0 = q-(R_*aq**(x-1)*q)*g; ph = np.maximum(p[hi]-dz, .02); ge = K_/(2*np.sqrt(ph)); e0 = K_*np.sqrt(ph)-ge*ph; M = np.zeros((n, n)); np.add.at(M, (I, I), g); np.add.at(M, (J, J), g); np.add.at(M, (I, J), -g); np.add.at(M, (J, I), -g); np.add.at(M, (hi, hi), ge); b = np.zeros(n); np.add.at(b, I, -q0); np.add.at(b, J, q0); np.add.at(b, hi, -e0+ge*dz); b = b-M[:, s]*P0; p2 = np.full(n, P0); p2[free] = np.linalg.solve(M[np.ix_(free, free)], b[free]); q2 = q0+g*(p2[I]-p2[J]); err = np.abs(q2-q).max(); q, p = q2, np.where(p2 > 0, p2, .02)
            if err < .02: break
        return p, q
    lo, hi_ = .3, 14.; p, q = np.full(n, 5.), np.full(len(E), 300.)
    for _ in range(26):
        P0 = (lo+hi_)/2; p, q = at(P0, p, q); ph = np.maximum(p[hi]-dz, 0); ok = (K_*np.sqrt(ph) >= nd-1e-3).all() and ph.min() >= P_MIN-1e-3
        if ok: hi_ = P0
        else: lo = P0
        if hi_-lo < .002: break
    p, q = at(hi_, p, q); ph = np.maximum(p[hi]-dz, 0); bal = q[I == s].sum()-q[J == s].sum(); return hi_, {k: float(p[N[k]]) for k in N}, {k: float(a) for k, a in zip(heads_, K_*np.sqrt(ph))}, q, float(bal)
def pid(dn): return ID(dn, ST)
class Snap:
    """names for pipe ends: points closer than 30 mm are the same node"""
    def __init__(s, pre): s.pre, s.pts = pre, []
    def __call__(s, p):
        for i, q in enumerate(s.pts):
            if abs(q[0]-p[0]) < .03 and abs(q[1]-p[1]) < .03: return (s.pre, i)
        s.pts.append(p); return (s.pre, len(s.pts)-1)

def spr_dn(no, a, b): return PC.run()['dk'][DECK_Z[no]]['E'][PC.key(a, b)]['spr']        # the size that found room in the wet lane
DECK_Z = {}
SIDE_X = 49.35                    # decks 23 and 24 behind the first bulkhead: second cut, m from the axis
ZV_LEN = 6.                       # m of pipe with the same loss as a zone valve with its flow meter
def cell(no, p, tx, split):
    """name of the sprinkler zone a point of the corridor net lies in. Decks 23 and 24: the pressure bulkheads are the limits; where that leaves too much floor, the line through the riser cuts once more"""
    b = PC.bulkheads(); (y0, y1, y2), xb = b['y'], b['x'][0]; x, y = p; s = 'port' if x < tx and (y > 150 or no not in (23, 24)) else 'starboard'
    if no not in (23, 24): return s if split else 'all'
    if no == 23 and y > y0 and y < 206 and 29 < abs(x) < 31: return 'garden'
    if y < y0: return f'aft side {"port" if x < 0 else "starboard"}' if abs(x) > SIDE_X else f'aft {s}'
    if y > y2: return 'bow'
    m = 'middle' if y < y1 else 'forward'
    return f'{m} side {"port" if x < 0 else "starboard"}' if abs(x) > xb else f'{m} {s}' if no == 24 or m == 'forward' else m
def zone_deck(q, b, RS):
    """zones of one deck block and the valves on their limits. The two pipes that leave the riser each have a valve, so the riser feeds both neighbours directly; every other valve sits where a corridor passes from one zone to the next"""
    g = R.net(q['z']); tap = g.graph['tap'][q['src'][b]]; C_ = nx.node_connected_component(g, tap); lim = SYS_MAX['LH']; rooms = {i: m for i, m in q['rooms'].items() if PC.blk(i) == b}; hall = DK[q['z']].hall.intersection(box(-300, 100 if b == 'fwd' else -600, 300, 600 if b == 'fwd' else 100)).area; split = sum(m['area'] for m in rooms.values() if 'heads' in m)+hall > lim; tx = tap[0]; nb = list(g.neighbors(tap)); Z_ = {}
    at = lambda p: cell(q['no'], p, tx, split); name = {n: at(n) if n != tap else at((tx+.01, tap[1])) for n in C_}; ln = collections.Counter()
    for u, v in g.edges:
        if u in C_: [ln.update({name[w]: g.edges[u, v]['length']/2}) for w in (u, v)]
    tot = sum(ln.values())
    for n in sorted(set(name.values())): Z_[n] = dict(area=hall*ln[n]/tot if n != 'garden' else 0., eh=0., rooms=[], block=b)
    for i, m in rooms.items():
        p = g.graph['tap'].get(i); n = name.get(p) or at(RS[i].c.coords[0]); m['zone'] = n; Z_[n]['rooms'].append(i)
        if 'heads' in m: Z_[n]['area'] += m['area']; Z_[n]['eh'] += m['area']*(m['haz'] == 'EH1')
    V = []; r = RS[q['src'][b]]; c = r.c.coords[0]
    if len(set(name.values())) == 1: V.append(dict(p=c, edge=(tap, tap), a='riser', b=name[tap], room=r.id, dn=max(spr_dn(q['no'], tap, n) for n in nb)))
    else:
        for k, n in enumerate(sorted(nb)): V.append(dict(p=(c[0], c[1]+.45-.9*k), edge=(tap, n), a='riser', b=at(((tx+n[0])/2, (tap[1]+n[1])/2)), room=r.id, dn=spr_dn(q['no'], tap, n)))
        bh = PC.crossings(q['z']); by = collections.defaultdict(list); [by[k].append((t, nm, p)) for t, nm, p, k in bh]
        for u, v in sorted(g.edges, key=lambda e: (round((e[0][1]+e[1][1])/2), e[0][0]+e[1][0])):
            if u not in C_ or tap in (u, v): continue
            k = sorted(by.get(PC.key(u, v), []), key=lambda c: math.dist(c[2], u))
            if len(k) > 1:                                    # a corner of two bulkheads between two doors: the piece between them is a zone of its neighbour
                S_ = [u]+[c[2] for c in k]+[v]; nm = [at(tuple((np.array(a)+b)/2)) for a, b in zip(S_, S_[1:])]; V += [dict(p=c[2], edge=(u, v), a=nm[i], b=nm[i+1], room='corridor', dn=spr_dn(q['no'], u, v), line=c[1]) for i, c in enumerate(k)]; continue
            if name[u] != name[v] or k:
                if k: p = k[0][2]
                else: sx = next((c for c in (tx, -SIDE_X, SIDE_X) if (u[0]-c)*(v[0]-c) < 0), tx); f = (sx-u[0])/(v[0]-u[0]) if abs(v[0]-u[0]) > .01 else .5; f = min(max(f, .02), .98); p = (u[0]+(v[0]-u[0])*f, u[1]+(v[1]-u[1])*f)
                V.append(dict(p=p, edge=(u, v), a=name[u], b=name[v], room='corridor', dn=spr_dn(q['no'], u, v), line=k[0][1] if k else 'riser line' if sx == tx else 'side line'))
    G_ = nx.Graph(); [G_.add_edge(v['a'], v['b']) for v in V]
    for n in Z_:
        H = G_.copy(); H.remove_node(n); cut = [m for m in Z_ if m != n and not nx.has_path(H, 'riser', m)]; Z_[n]['cut'] = cut
        if len(Z_) > 1: check(not cut, f'Deck {q["no"]}: with zone "{n}" shut, the riser still feeds all other zones', 'yes' if not cut else ', '.join(cut))
        check(Z_[n]['area'] <= lim and Z_[n]['eh'] <= SYS_MAX['EH1'], f'Deck {q["no"]}: zone "{n}", floor area and extra hazard, m2, at most {lim} and {SYS_MAX["EH1"]}', f"{Z_[n]['area']:.0f}, {Z_[n]['eh']:.0f}")
    return Z_, V
def deck_net(X, no, block):
    """ring mains of one deck block as pipes, from the riser"""
    D_ = X['dk'][no]; g = R.net(D_['z']); c = nx.node_connected_component(g, g.graph['tap'][D_['src'][block]]); V = collections.Counter(PC.key(*v['edge']) for v in D_['zv'] if v['edge'][0] != v['edge'][1]); return [(a, b, pid(spr_dn(no, a, b)), g.edges[a, b]['length']*1.2+ZV_LEN*V[PC.key(a, b)]) for a, b in g.edges if a in c]
SPINE_DN = 150
def remote(X, no, block, h):
    """most remote design area of hazard h on a deck block: starts at the head furthest from the riser and takes the nearest heads of the same hazard. If these rooms are smaller than the design area, the nearest heads of the other rooms follow, each with the density and the head of its own hazard, until the area is full. Then solves the network"""
    D_ = X['dk'][no]; z = D_['z']; g = R.net(z); src = g.graph['tap'][D_['src'][block]]; dist = nx.single_source_dijkstra_path_length(g, src, weight='length'); RS = by_id(); rooms = [i for i, q in D_['rooms'].items() if q['haz'] == h and PC.blk(i) == block and g.graph['tap'].get(i) in dist]
    if not rooms: return None
    big = 18.0 if False else None; r0 = max(rooms, key=lambda i: dist[g.graph['tap'][i]]+max(math.dist(p[:2], R.door_point(RS[i])) for p in D_['rooms'][i]['heads'])); H0 = max(D_['rooms'][r0]['heads'], key=lambda p: math.dist(p[:2], R.door_point(RS[r0]))); pool = [(math.dist(p[:2], H0[:2])+(0 if i == r0 else 6+g_near(RS, i, r0)), i, k) for i in rooms for k, p in enumerate(D_['rooms'][i]['heads'])]; pool.sort(); act = collections.defaultdict(list); area = 0.; want = HZ[h].area; full = False
    for d, i, k in pool:
        if area >= want: full = True; break
        if d > 80: break
        act[i].append(k); area += D_['rooms'][i]['heads'][k][2]
    own = area; more = sorted((math.dist(p[:2], H0[:2])+(0 if i == r0 else 6+g_near(RS, i, r0)), i, k) for i, m in D_['rooms'].items() if 'heads' in m and m['haz'] != h and PC.blk(i) == block and g.graph['tap'].get(i) in dist for k, p in enumerate(m['heads'])) if area < want else []
    for d, i, k in more:
        if area >= want: break
        act[i].append(k); area += D_['rooms'][i]['heads'][k][2]
    full = area >= want; E = deck_net(X, no, block); hd = {}; nd = {}; info = {}
    for i, ks in act.items():
        rm = D_['rooms'][i]; c_ = rm['haz']; tap = g.graph['tap'][i]; st = rm['start']; nm = Snap(i); E.append((tap, nm(st), pid(pipe_dn(c_, len(rm['heads']))), math.dist(tap, st)+2.5+5*.030*pipe_dn(c_, len(rm['heads']))))          # up, along and across in the corridor void: 2.5 m more pipe and five elbows of 30 diameters
        for a, b, n in rm['pipes']: E.append((nm(a), nm(b), pid(pipe_dn(c_, n)), math.dist(a, b)*1.5+1.0))
        for k in ks: x, y, a = rm['heads'][k]; hd[nm((x, y))] = (KF[c_], .45); nd[nm((x, y))] = HZ[c_].density*a; info[nm((x, y))] = (i, k, a)
    E = [e for e in E if e[0] != e[1]]; seen = {}
    ps, p, q, qe, tot = solve(E, src, hd, nd); Qs = sum(q.values()); ve = [abs(f)/60000/(math.pi*(e[2]/2000)**2) for e, f in zip(E, qe)]; j = int(np.argmax(ve)); check(ve[j] <= V_MAX, f'Deck {no} {block} {h}: highest speed in the pipes of the design area, m/s at most {V_MAX:.0f}', f'{ve[j]:.1f} in {e_name(E[j])}'); return dict(vmax=ve[j], own=own, deck=no, block=block, haz=h, z=z, src=src, E=E, flows=qe, p=p, q=q, info=info, need=nd, K=KF[h], P=ps, Q=Qs, tot=tot, area=area, full=area >= want, rooms=dict(act), n=len(q), pm=min(p[k]-.45*.0981 for k in q), hose=HOSE[h][0], mins=HOSE[h][1], dist=dist[g.graph['tap'][r0]])
def e_name(e): d = next(k for k in ST if abs(pid(k)-e[2]) < .01); return f"DN {d}, {e[0][0] if isinstance(e[0][0], str) else 'corridor main'}"
def g_near(RS, i, j): return 0 if RS[i].fp.distance(RS[j].fp) < 3.2 else 12
# ---- agent
AG = dict(C=4.5, T=20., t=10., hold=600., noael=10., wall=500.); AG['S'] = .0664+.0002741*AG['T']; BOTTLE = [(8, 9), (16, 18), (32, 36), (52, 58), (106, 118), (147, 164), (180, 201), (343, 384)]      # litres, most kg at 1.12 kg/L
def agent(r):
    v = r.fp.area*(min(r.h, 3.4)+.30); m = v/AG['S']*AG['C']/(100-AG['C']); m = math.ceil(m*1.02); n = 1
    while True:
        b = next((b for b in BOTTLE if b[1] >= m/n and m/n >= b[0]*.48), None)
        if b: break
        n += 1
    ra, rg = 1.205, 1/AG['S']; rm = ra+AG['C']/100*(rg-ra); H, H0 = 3.4, 3.4*.75; k = math.sqrt(2*9.81*(rm-ra)/(rm+ra)); ela = 2*r.fp.area*(math.sqrt(H)-math.sqrt(H0))*2/(.61*AG['hold']*k)       # descending interface, half the leaks high and half low
    q = m*AG['S']/AG['t']*1.5; vent = q/(.61*math.sqrt(2*AG['wall']/rm)); _, u, _, lu, lv = axes(r); P = grid_points(r.fp, u, 9.0, 81.); return dict(vol=v, kg=m, n=n, bottle=b[0], each=math.ceil(m/n), ela=ela*1e4, vent=vent, side=math.ceil(math.sqrt(vent)*20)*5, nozzles=P, o2=20.9*(1-AG['C']/100), rise=m*AG['S']/v*101.3)
# ---- detection
HEAT_ROOMS = {'Galley', 'Laundry', 'Washroom', 'Locker room', 'Hangar workshop', 'Workshop', 'Drive-through', 'Tank room', 'Hydroponics', 'Crop hall', 'Harvest room', 'Repair shop', 'Recycling plant', 'Water plant'}
CANDELA = [(6.10, 15), (8.53, 30), (9.14, 34), (12.2, 60), (13.7, 75), (15.2, 94), (16.5, 110), (16.8, 115), (18.3, 135), (19.2, 150), (20.7, 177), (21.3, 185), (24.4, 240), (27.4, 304), (30.5, 375), (33.5, 455), (36.6, 540), (39.6, 635)]   # NFPA 72 table 18.5.5.5.1(a), one wall light, largest room side m
SLEEP = {'Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin', 'Storm shelter', 'Medbay', 'Quarantine room'}; QUIET = {'Wet riser', 'Aft riser', 'Power riser', 'Data riser', 'Small store', 'Long store', 'Cleaners room', 'Vault'}
def detect(r):
    """[(kind, x, y)] in one room"""
    h = haz(r); u = axes(r)[1]; out = []
    if r.area == 'Hangar' and r.h > 7: P = [tuple(np.array(r.c.coords[0])+(sx*(r.fp.bounds[2]-r.fp.bounds[0]-1)/2, sy*(r.fp.bounds[3]-r.fp.bounds[1]-1)/2)) for sx in (-1, 1) for sy in (-1, 0, 1)]; return [('IR', float(x), float(y)) for x, y in P]
    kind = 'H' if r.type in HEAT_ROOMS else 'S'; S, reach = HEAT if kind == 'H' else SMOKE
    for g in PC_parts(r):
        if g.area < 5.1 and len(PC_parts(r)) > 1: continue
        P = grid_points(g, u, S*.98, S*S)
        if h == 'AGENT' and len(P) == 1:                         # two detectors on crossed zones release the agent
            c = np.array(P[0]); lu = axes(r)[3]; e = min(lu*.25, 2.2); Pn = [tuple(c-u*e), tuple(c+u*e)]; P = Pn if all(g.buffer(-.1).contains(Point(p)) for p in Pn) else [P[0], tuple(np.array(P[0])+u*.6)]
        out += [(kind, float(x), float(y)) for x, y in P]
    return out
def strobe(r):
    """wall light by the size of the room: (candela, number, low frequency sounder?)"""
    _, _, _, lu, lv = axes(r); s = max(lu, lv)
    if r.type in SLEEP and r.type != 'Medbay' and r.type != 'Storm shelter': return 110, 1, True
    m = math.ceil(lv/21.3); n = math.ceil(lu/21.3); cd = next(c for d, c in CANDELA if d >= max(lu/n, lv/m)); return cd, n*m, False
def cover_nodes(g, rooms, reach, first=()):
    """fewest corridor points, greedily, so that every room's furthest corner is within reach along the corridor and across the room"""
    tap = g.graph['tap']; RS = by_id(); far = {i: max(math.dist(R.door_point(RS[i]), c) for c in RS[i].fp.exterior.coords) for i in rooms}; big = [i for i in rooms if far[i] > reach-3]; need = {i for i in rooms if i not in big}; D = dict(nx.all_pairs_dijkstra_path_length(g, cutoff=reach, weight='length')); S = {n: {i for i in need if tap[i] in D[n] and D[n][tap[i]]+far[i]+1.3 <= reach} for n in g}; out = []; left = set(need)
    for n in first: out.append(n); left -= S[n]
    while left:
        n = max(S, key=lambda q: (len(S[q] & left), -q[0], -q[1]))
        if not S[n] & left: big += list(left); break
        out.append(n); left -= S[n]
    worst = max([min(D[n][tap[i]] for n in out if tap[i] in D[n])+far[i]+1.3 for i in need if any(tap[i] in D[n] for n in out)] or [0]); return out, big, worst
# ---- everything
@functools.lru_cache(None)
def run():
    import pickle, hashlib; load(); PC.fix_nets(); f = f'{HERE}/.fire_'+hashlib.sha1(b''.join(open(p, 'rb').read() for p in (f'{G.SRC}/deck_plan.json', f'{G.SRC}/layout.json', f'{G.SRC}/rooms.json', __file__, f'{HERE}/plumb_kit.py', f'{HERE}/plumb_calc.py', R.__file__, B.__file__, G.__file__))).hexdigest()[:12]+'.pkl'
    def late(X):                                             # these two need no hydraulics, so they are made new each time
        old = list(CHECKS); CHECKS.clear(); X['halls'] = halls_fire(X); lobby(X); __import__('fire_lobby').feeds(X); devices(X); new = {c[0] for c in CHECKS}; CHECKS[:] = [c for c in old if c[0] not in new]+list(CHECKS); return X
    if os.path.exists(f): X, c = pickle.load(open(f, 'rb')); CHECKS[:] = c; return late(X)
    PC.run(); CHECKS.clear(); X = run_(); [os.remove(f'{HERE}/{o}') for o in os.listdir(HERE) if o.startswith('.fire_')]; pickle.dump((X, list(CHECKS)), open(f, 'wb')); return late(X)
def run_():
    X = dict(dk={}); RS = by_id(); bad = []; DECK_Z.update({DK[z].no: z for z in ordered()})
    for z in ordered():
        d = DK[z]; q = X['dk'][d.no] = dict(z=z, no=d.no, rooms={}, src={PC.blk(s): s for s in PC.sources(z)} if d.no != 1 else {'fwd': None}); q['src'].update({'aft': '23SV06'} if False else {}); hall = along_halls(d, 4.5, 3.3) if d.paths and not d.hall.is_empty else []; q['hall'] = [(x, y) for x, y in hall]; g = R.net(z)
        if hall: s, _ = samples(d.hall, .5); D = np.sqrt(((s[:, None]-np.array(hall)[None])**2).sum(2)); q['hall_far'] = float(D.min(1).max()); q['hall_a'] = float(np.bincount(D.argmin(1)).max()*d.hall.area/len(s))
        for r in d.rooms:
            h = haz(r); rm = q['rooms'][r.id] = dict(haz=h, area=r.fp.area)
            if h in HZ:
                rm['heads'] = P = heads(r); p, n, t = entry(r); rm['start'] = tuple(map(float, p+n*.25)) if r.door else tuple(map(float, min(((x, y) for x, y, _ in P), key=lambda c: math.dist(c, p)))); rm['pipes'] = comb(r, P, rm['start']); rm['max'] = max(a for _, _, a in P)
            elif h == 'AGENT': rm.update(agent(r))
            else:
                g_ = r.fp; rm['mist'] = grid_points(g_, axes(r)[1], 4.0, 16.)
            rm['det'] = detect(r); cd, n, lf = strobe(r); rm['strobe'] = None if r.type in QUIET else (cd, n, lf)
    HD = sum(len(m.get('heads', [])) for q in X['dk'].values() for m in q['rooms'].values()); HH = sum(len(q['hall']) for q in X['dk'].values()); X['n_heads'] = (HD, HH)
    for h in HZ: m = max(rm['max'] for q in X['dk'].values() for rm in q['rooms'].values() if rm['haz'] == h); check(m <= HZ[h].cover*1.02, f'{h}: floor area per sprinkler, m2 at most {HZ[h].cover} (measured on a fine grid)', round(m, 1))
    check(max(q.get('hall_far', 0) for q in X['dk'].values()) <= 3.46, 'Corridors: furthest point from a sprinkler, m at most 3.45', round(max(q.get('hall_far', 0) for q in X['dk'].values()), 2))
    for q in X['dk'].values():                               # area behind each control assembly
        q['zone_area'] = {b: sum(m['area'] for i, m in q['rooms'].items() if PC.blk(i) == b and 'heads' in m)+(DK[q['z']].hall.intersection(box(-300, 100 if b == 'fwd' else -600, 300, 600 if b == 'fwd' else 100)).area) for b in q['src']}
        q['zones'] = {}
        for b in q['src']:
            if q['no'] == 1: q['zones'][b] = 1; continue
            if q['no'] == 38: n_ = max(1, math.ceil(q['zone_area'][b]/SYS_MAX['EH1'])); q['zones'][b] = n_; r = RS['36HV01'].c.coords[0]; q.setdefault('zv', []).extend(dict(p=(r[0], r[1]+.45-.9*k), edge=(r, r), a='riser', b=f'bay {k+1}', room='36HV01', dn=150) for k in range(n_)); q.setdefault('Z', {}).update({f'bay {k+1}': dict(area=q['zone_area'][b]/n_, eh=q['zone_area'][b]/n_, rooms=[], block=b, cut=[]) for k in range(n_)}); continue
            Z_, V = zone_deck(q, b, RS); q.setdefault('Z', {}).update({(b, n) if len(q['src']) > 1 else n: v for n, v in Z_.items()}); q.setdefault('zv', []).extend(dict(v, block=b) for v in V); q['zones'][b] = len(Z_)
    for q in X['dk'].values():
        k = collections.Counter(); q['zr'] = {i: dict(tag='ZR-'+i, line=nm, dn=pipe_dn(q['rooms'][i]['haz'], len(q['rooms'][i]['heads']))) for i, nm in PC.room_crossings(q['z']).items() if 'heads' in q['rooms'][i]}
        for v in q.get('zv', []): b = v.setdefault('block', 'fwd'); k[b] += 1; v['tag'] = f"ZV-{q['no']:02d}{'' if b == 'fwd' else 'R'}-{k[b]}"
    # hydraulics: every deck and hazard
    X['hyd'] = []
    for q in X['dk'].values():
        for b in q['src']:
            if q['no'] in (1, 38): continue
            for h in HZ:
                w = remote(X, q['no'], b, h); w and X['hyd'].append(w)
    X['hangar'] = hangar(X); X['hyd'].append(X['hangar']); X['garden'] = garden(X); X['halls'] = halls_fire(X); lobby(X); supply(X); __import__('fire_lobby').feeds(X); mist(X); stations(X); devices(X); return X
DRY = (120/100)**1.85                       # dry steel pipe rusts: NFPA 13 takes C 100 for it in place of 120
MORE = 1.3                                  # dry pipe: water comes late and the fire grows, NFPA 13 adds 30 % to the design area
def hangar(X, more=1.):
    """hangar bay A or B, whichever is further: roof grid 18 m above the floor, fed from the wet riser on deck 35 straight through the bay wall. The bay opens to space, so the pipe is empty until ZV-38-1 or 2 opens: C 100. more: factor on the design area"""
    rm = X['dk'][38]['rooms']['38HS01']; r = by_id()['38HS01']; h = 'EH1'; feed = (-5.85, 200.1); H = rm['heads']; far = max(H, key=lambda p: math.dist(p[:2], feed)); pool = sorted(range(len(H)), key=lambda k: math.dist(H[k][:2], far[:2])); act = []; a = 0
    for k in pool:
        if a >= HZ[h].area*more: break
        act.append(k); a += H[k][2]
    nm = Snap('b'); E = [('src', nm(rm['start']), pid(150), 35*1.4*DRY)]
    for p, q, n in rm['pipes']: E.append((nm(p), nm(q), pid(pipe_dn(h, n)), math.dist(p, q)*1.4*DRY))
    hd = {nm(H[k][:2]): (KF[h], 0.) for k in act}; nd = {nm(H[k][:2]): HZ[h].density*H[k][2] for k in act}; ps, p, q, qe, tot = solve(E, 'src', hd, nd); return dict(deck=38, block='fwd', haz=h, z=-60+18-3.0-.2, src='src', E=E, flows=qe, p=p, q=q, info={nm(H[k][:2]): ('38HS01', k, H[k][2]) for k in act}, need=nd, K=KF[h], P=ps, Q=sum(q.values()), tot=tot, area=a, full=True, rooms={'38HS01': act}, n=len(act), pm=min(p[k] for k in q), hose=HOSE[h][0], mins=90, dist=math.dist(far[:2], feed))
MON = dict(q=1900., p=7.0, reach=50., z=8.0, n=2)      # remote-controlled monitor: L/min, bar at the nozzle, m of useful jet in 1 g, m above the garden floor, how many work at once
def garden(X):
    """the 28 m high garden: heat from a fire at the floor would not open roof sprinklers in time, so monitors on the side walls, aimed by video and infrared detection, cover every point from two sides"""
    g = PC.GARDEN; x0, y0, x1, y1 = g['box']; M = [(x0+.6, y0+.6), (x1-.6, y0+.6), (x0+.6, y1-.6), (x1-.6, y1-.6), (-14., y0+.6), (14., y0+.6), (-14., y1-.6), (14., y1-.6)]; T = unary_union([b for n, k, b in DK[0].shaft if b.intersects(box(x0, y0, x1, y1))]+[r.fp.buffer(.3) for r in DK[0].rooms if 'riser' in r.type and r.fp.centroid.y > y0 and r.fp.centroid.y < y1]); s, _ = samples(box(x0+.3, y0+.3, x1-.3, y1-.3), 1.5); s = np.array([p for p in s if abs(p[0]) > 5.6]); see = np.zeros((len(s), len(M)), bool); from shapely.prepared import prep; pt = prep(T)
    for j, m in enumerate(M):
        for i, p in enumerate(s): see[i, j] = math.dist(m, p) <= MON['reach'] and not pt.intersects(LineString([m, p]))
    if see.sum(1).min() < 2: print('garden points with few monitors', s[see.sum(1) < 2][:12].round(), len(s), (see.sum(1) < 2).sum())
    n = see.sum(1); check(n.min() >= 2, 'Garden: monitors that reach every point of the ground, at least 2', int(n.min())); RSX = by_id(); Q = MON['q']*MON['n']; net_ = R.net(0); L = nx.shortest_path_length(net_, net_.graph['tap']['23EV01'], min(net_, key=lambda k: math.dist(k, (30., 201.4))), weight='length'); dist = L+4+2*(47-30)+60; p = MON['p']+MON['z']*.0981-.29+hazen(Q, pid(150))*L*1.3+hazen(Q/2, pid(150))*(dist-L)*1.3+hazen(MON['q'], pid(100))*8*1.5; beams = [(y, z) for y in (212., 226., 243.5, 258.) for z in (14., 26.)]
    w = dict(deck=23, block='fwd', haz='Garden', z=0, src='23EV01', E=[], flows=[], q={}, info={}, need={}, K=0, P=p, Q=Q, tot=Q, area=(x1-x0)*(y1-y0), full=True, rooms={'Garden': []}, n=MON['n'], pm=MON['p'], hose=HOSE['OH1'][0], mins=60, dist=dist); X['hyd'].append(w); return dict(mon=M, towers=T, least=int(n.min()), Q=Q, p=p, L=L, beams=beams, depth=(Q+w['hose'])*60/1000/((x1-x0)*(y1-y0)/2)*1000, vol=(Q+w['hose'])*60/1000, w=w, cams=[(x0+.5, 220.), (x0+.5, 250.), (x1-.5, 220.), (x1-.5, 250.), (-20., y0+.5), (20., y0+.5), (-20., y1-.5), (20., y1-.5)])
def lobby(X):
    """corridors without rooms or without a riser of their own, fire_lobby.py"""
    import fire_lobby; fire_lobby.lay(X)
def vent_area(V, minutes, p1=10.):
    """opening to space that brings a volume V from 101 kPa down to p1 kPa in the given time: choked flow of air at 293 K, coefficient 0.6 -> (m2, thrust at the start in kN)"""
    k = .6*.6847*math.sqrt(287*293); A = V*math.log(101.3/p1)/(k*minutes*60); return A, A*.6*101.3*1.27
CURVE = (1.15, .15)
def tank_water(cells=False):
    """m2 of open water in one ship water tank, without the dry gallery: the whole tank, or cell by cell"""
    import halls; T = halls.TANK; g = Polygon([(T['x0'], T['y0']), *[(x, y) for y, x in T['outer']], (T['x0'], T['y1'])]).difference(box(0, 0, T['xg'], T['yg'])); c = [T['y0'], *T['cells'], T['y1']]; A = [g.intersection(box(0, a, 200, b)).area for a, b in zip(c, c[1:])]; return A if cells else sum(A)
def halls_fire(X):
    """concepts for the main cargo hold and the two engine halls. Sizes from source/halls.py; water from the ship water tanks beside them"""
    import halls; H, E_ = halls.HOLD, halls.ENGINE; sp = {q['name']: q for q in halls.SPACES}; vol = lambda q: (q['x'][1]-q['x'][0])*(q['y'][1]-q['y'][0])*(q['z'][1]-q['z'][0]); out = {}
    A = 2*H['hx']*(H['y1']-H['y0']); w = H['wy']; aw = 2*(H['wx1']-H['wx0'])*((w[1]-w[0])+(w[3]-w[2])); V = A*(H['z1']-H['z0'])+aw*(H['z0']-H['well']); nx_, ny = 6, 8; az = A/nx_/ny; q = 4*az*HZ['EH1'].density; hose = HOSE['EH1'][0]; Q = q+hose; vw = Q*90/1000; tank = sp['Water tank']; ta = tank_water(); npump = math.ceil(Q/5700); head = 2.0+(H['z1']-tank['z'][0])*.0979+.8+1.2; va, th = vent_area(V, 30)
    out['hold'] = dict(area=A, wells=aw, V=V, nx=nx_, ny=ny, zone=az, run=4, q=q, hose=hose, Q=Q, mins=90, vol=vw, depth=vw/aw, tank_drop=vw/ta, npump=npump, head=head, kw=Q/npump/60000*head*1e5/.72/.95/1000, vent=va, thrust=th, air=V*1.2/1000, floor_kpa=vw/aw*9.77); check(.9*ta*2 > vw, 'Cargo hold: water of one side of the ship water tank, 2 m deep, covers the fire demand, m3', f'{ta*2:,.0f} > {vw:.0f}')
    v_ = halls.VEH; half = (v_['x1']-v_['x0'])*(v_['y1']-v_['y0']); road = 2*v_['x0']*(v_['cross'][1]-v_['cross'][0]); V = 2*half*(v_['z1']-v_['z0'])+road*v_['cross_h']; nx_, ny = 5, 6; az = half/nx_/ny; q = 4*az*HZ['EH1'].density; Q = q+hose; vw = Q*90/1000; head = 2.0+(v_['z1']-tank['z'][0])*.0979+.8+1.2; va, th = vent_area(V, 30)
    out['veh'] = dict(half=half, road=road, V=V, nx=nx_, ny=ny, zone=az, run=4, q=q, hose=hose, Q=Q, mins=90, vol=vw, depth=vw/half, floor_kpa=vw/half*9.77, tank_drop=vw/ta, npump=npump, have=out['hold']['Q'], head=head, vent=va, thrust=th, air=V*1.2/1000); check(Q <= npump*5700 and head <= out['hold']['head'], 'Vehicle hold: the pumps planned for the cargo hold also serve it, L/min and bar', f"{Q:,.0f} <= {npump*5700:,}; {head:.1f} <= {out['hold']['head']:.1f}")
    a = (E_['x1']-E_['x0'])*(E_['y1']-E_['y0']); V = a*(E_['z1']-E_['z0']); sh = sp['Shield tank']; sa = (sh['x'][1]-sh['x'][0])*(sh['y'][1]-sh['y'][0]); q1 = 232*16.3; q2 = 150*10.2; Q = q1+q2+hose; vw = Q*90/1000; pf = (sh['z'][0]-(E_['z0']+4))*.0979; pa = (sh['z'][0]-E_['axis'][1]-6)*.0979; fr = 1.5; va, th = vent_area(V, 30); ag = V/AG['S']*AG['C']/(100-AG['C'])/1000
    out['engine'] = dict(area=a, V=V, q1=q1, q2=q2, hose=hose, Q=Q, mins=90, vol=vw, drop=vw/sa, p_floor=pf-fr, p_axis=pa-fr, need=3.5, boost=max(0., 3.5-(pa-fr)), kw=q2*1.3/60000*max(0., 3.5-(pa-fr))*1e5/.6/1000, vent=va, thrust=th, air=V*1.2/1000, agent=ag, depth=vw/a, level=sh['z'][0]); check(pf-fr >= 3.5, 'Engine hall: pressure at the floor nozzles by gravity from the shield tank, bar at least 3.5', round(pf-fr, 1))
    f = halls.FAB; pit = (f['px1']-f['px0'])*(f['py'][1]-f['py'][0]); A = 2*f['hx']*(f['y1']-f['y0']); V = A*(f['z1']-f['z0'])+2*pit*(f['z0']-f['pit']); nx_, ny = 8, 4; az = A/nx_/ny; q = 4*az*HZ['EH1'].density; Q = q+hose; vw = Q*90/1000; head = 2.0+(f['z1']-tank['z'][0])*.0979+.8+1.2; va, th = vent_area(V, 30); ho = out['hold']; x = Q/ho['Q']; have = ho['head']*(CURVE[0]-CURVE[1]*x*x); qp = pit*HZ['EH1'].density+hose
    out['fab'] = dict(area=A, pit=pit, V=V, nx=nx_, ny=ny, zone=az, run=4, q=q, hose=hose, Q=Q, mins=90, vol=vw, depth=vw/2/(.9*pit), one=vw/(.9*pit), kpa=vw/(.9*pit)*9.77, npump=ho['npump'], head=head, have=have, vent=va, thrust=th, air=V*1.2/1000, qpit=qp, tank_drop=vw/ta); check(max(Q, qp) <= ho['Q'] and head <= have, 'Fabrication hall: the pumps planned for the cargo hold also serve it, L/min and bar', f"{max(Q, qp):,.0f} <= {ho['Q']:,.0f}; {head:.1f} <= {have:.1f}"); check(vw/(.9*pit) <= f['z0']-f['pit']-.5, 'Fabrication hall: one pit alone holds the fire water, m deep, at most 3.5', round(vw/(.9*pit), 2)); return out
# flat pump curve: 115 % of the rated pressure at no flow; NFPA 20 allows up to 140
TIE = dict(same=200, drop=150, valve=45.)          # DN of the open pipes between two tank rooms of one deck, DN of the drop pipes, m of pipe with the loss of a pilot float valve and its shut-off valve
def tank_run(X, S, n2z):
    """the fire tanks of the tower while a pump draws the largest demand from 12TC03. Rooms side by side on a deck stand in open pipes. Decks 11 and 10, and 10TC10, each run down through a level valve that opens as soon as the tanks of deck 12 fall. The two pipes of 10TC10 lie in the corridor voids of decks 11 and 12, below its floor, so they run full without a pump. Steps of 10 s"""
    A = 4*math.pi*(PC.TANK_D/2)**2; bot = lambda r: n2z[int(r[:2])]+.15; full = PC.TANK_FULL; low = PC.TANK_LOW; rooms = list(PC.FIRE_ROOMS); W = S['fwd']['big']; Q = W['Qt']; inlet = n2z[12]+.15+full+.05; FL = {no: next(e for e in PC.run()['dk'][n2z[no]]['extra'] if e[0] == 'fil') for no in (11, 12)}; dn = {no: e[2] for no, e in FL.items()}
    L10 = {no: e[-1]+30 for no, e in FL.items()}; crown = {no: max(inlet, n2z[no]+3.05) for no in FL};          # the pressure in the corridor pipe must not fall under that of the room, so the flow is found to its highest point
    back = lambda dp, k: (max(dp, 0.)/k)**(1/1.85); kf = lambda d, L: hazen(1., pid(d))*L; T_ = TIE; tie = kf(T_['same'], 16+12); dr = {'11TC03': ('12TC03', kf(T_['drop'], 4+10+T_['valve'])), '10TC04': ('12TC04', kf(T_['drop'], 8+14+T_['valve']))}
    def go(Q, shut=(), stop=None):
        h = {r: full for r in rooms}; t = 0.; dt = 10/60; log = []; peak = collections.Counter(); need = {r: 1. for r in rooms}
        while t < 400:
            d = collections.Counter({'12TC03': -Q}); op = min(1., max(0., (full-h['12TC03'])/.05))
            for n in (12, 11, 10):
                a, b = f'{n}TC03', f'{n}TC04'; x = h[b]-h[a]; f = math.copysign(back(abs(x)*.0979, tie), x); f = math.copysign(min(abs(f), abs(x)*A*1000/2/dt*.5), x); d[a] += f; d[b] -= f; peak['tie'] = max(peak['tie'], abs(f)) if n == 12 else peak['tie']
            for u, (v, k) in dr.items():
                if u in shut: continue
                o = min(1., max(0., (full-h[v])/.05)); f = back((bot(u)+h[u]-inlet)*.0979, k)*o if h[u] > low else 0.; f = min(f, (h[u]-low)*A*1000/dt); d[u] -= f; d[v] += f; peak[u] = max(peak[u], f)
            u = '10TC10'
            if u not in shut: f = sum(back((bot(u)+h[u]-crown[no])*.0979, kf(dn[no], L*1.2+T_['valve']*.5)) for no, L in L10.items())*op if h[u] > low else 0.; f = min(f, (h[u]-low)*A*1000/dt); d[u] -= f; d['12TC03'] += f; peak[u] = max(peak[u], f)
            for r in rooms: h[r] += d[r]*dt/1000/A
            t += dt; log.append((t, dict(h)))
            if h['12TC03'] <= low: break
        return t, h, log, peak
    t, h, log, peak = go(Q); left = sum((h[r]-low)*A for r in rooms); one = [back((bot('10TC10')+low+.3-crown[no])*.0979, kf(dn[no], L*1.2+T_['valve']*.5)) for no, L in L10.items()]
    S['run'] = r = dict(t=t, left=left, log=log[::6], peak=dict(peak), Q=Q, mins=W['mins'], ideal=S['V']/Q*1000); S['fil'] = dict(dn=dn, n=2, full=[back((bot('10TC10')+full-crown[no])*.0979, kf(dn[no], L*1.2+T_['valve']*.5)) for no, L in L10.items()], L=[e[-1]+30 for e in FL.values()], Q=peak['10TC10'], low=one, inlet=inlet)
    t2 = go(Q, ('11TC03',))[0]; r['one_shut'] = t2; r['static'] = max(bot(u)+full-(n2z[12]+.15+3.) for u in ('11TC03', '10TC04')); r['lv'] = {u: dict(dn=T_['drop'], Q=peak[u], dp=(bot(u)+full-inlet)*.0979) for u in dr}; r['lv']['10TC10'] = dict(dn=max(dn.values()), Q=peak['10TC10'], dp=(bot('10TC10')+full-inlet)*.0979)
    done = next((a for a, H in log if H['10TC10'] <= low+.001), None); r['empty'] = {k: next((a for a, H in log if H[k] <= low+.001), None) for k in rooms}
    check(t >= W['mins']+3, f'Tower fire tanks: time until 12TC03 is empty at {Q:,.0f} L/min, stepped through with the levels of all seven rooms, min at least {W["mins"]}+3', f'{t:.1f}'); check(done is not None and done <= W['mins']-8, f'10TC10: its two pipes, DN {dn[11]} and DN {dn[12]}, empty it before the end of the fire, min at most {W["mins"]}-8', done and f'{done:.0f}'); check(sum(peak[u] for u in ('11TC03', '10TC04')) >= Q, 'Level valves of the drop pipes: together they pass the largest demand, L/min', f"{sum(peak[u] for u in ('11TC03', '10TC04')):,.0f} >= {Q:,.0f}")
FWD_P = 10.0            # bar, rated pressure of the tower pumps: the refill of the aft tanks through the spine sets it, not a sprinkler area
def supply(X):
    """tanks, pumps, risers, reducing valves. Tower: six tank rooms on decks 10 to 12, pumps in 12TC03. Reactor housing: tank and pumps in 03RC03, filled up through the spine during a fire"""
    n2z = {q['no']: q['z'] for q in X['dk'].values()}; z0 = n2z[12]+.15+PC.TANK_LOW; zp = n2z[12]+.6; bar = .0979; S = X['sup'] = dict(z0=z0, V=len(PC.FIRE_ROOMS)*4*PC.TANK_V)
    for w in X['hyd']:
        w['Qt'] = w['Q']+w['hose']; w['vol'] = w['Qt']*w['mins']/1000; zz = w['z']+3.0+(0 if w['deck'] != 38 else 0)
        if w['block'] == 'fwd': L = abs(zz-z0)+30; fr = hazen(w['Qt'], pid(200))*L*1.3+.35; w['riser'] = fr; w['elev'] = (zz-z0)*bar; w['pump'] = w['P']+fr+w['elev']
        else: L = zz-n2z[3]+30; fr = hazen(w['Qt'], pid(150))*L*1.3+.35; w['riser'] = fr; w['elev'] = (zz-n2z[3]-.5)*bar; w['pump'] = w['P']+fr+w['elev']
    hose_p, hose_q = 4.5, 379.; top = n2z[3]+1.2; S['hose'] = dict(p=hose_p, q=hose_q, n=2, fwd=hose_p+(top-z0)*bar+hazen(2*hose_q, pid(PC.SPR_MAIN))*80*1.3+.35, aft=hose_p+.2+hazen(2*hose_q, pid(PC.SPR_MAIN))*190*1.3+.35)
    std = [380, 500, 750, 1000, 1500, 1900, 2800, 3800, 4700, 5700, 7600]
    for b, tag, room in (('fwd', 'FP-12', '12TC03'), ('aft', 'FP-03', '03RC03')):
        W = [w for w in X['hyd'] if w['block'] == b]; q = max(w['Qt'] for w in W); qr = next(s for s in std if s >= q/1.3); p = max([w['pump'] for w in W]+[S['hose'][b]]); p = max(math.ceil(p*1.05*2)/2, FWD_P if b == 'fwd' else 0); kw = qr/60000*p*1e5/.72/.95/1000; S[b] = dict(tag=tag, room=room, Q=q, rated=qr, p=p, churn=p*CURVE[0], kw=next(k for k in (15, 22, 30, 37, 45, 55, 75, 90, 110, 132, 160, 200) if k >= kw*1.1), abs=kw, vol=max(w['vol'] for w in W), worst=max(W, key=lambda w: w['pump']), big=max(W, key=lambda w: w['vol']))
        for w in W: x = w['Qt']/qr; w['have'] = p*(CURVE[0]-CURVE[1]*x*x); w['ok'] = w['have']-w['pump']; check(w['ok'] >= 0, f'Deck {w["deck"]} {b} {w["haz"]}: fire pump gives more than the {w["pump"]:.1f} bar needed at {w["Qt"]:.0f} L/min', f'{w["have"]:.1f} bar')
    check(S['V'] >= S['fwd']['vol'], 'Tower fire reserve, m3', f"{S['V']:.0f} >= {S['fwd']['vol']:.0f}")
    tank_run(X, S, n2z)
    S['prv'] = dict(z=n2z[13]+3, out=5.5); S['prv2'] = dict(z=n2z[35]+3, out=5.0); S['pstat'] = {no: (S['fwd']['churn']+(z0-(z+1.2))*bar+.27 if no <= 13 else S['prv']['out']+(S['prv']['z']-(z+1.2))*bar if no < 35 else S['prv2']['out']+(S['prv2']['z']-(z+1.2))*bar) for no, z in [*n2z.items(), (X['lobby']['no'], X['lobby']['z'])] if no != 1}
    for w in X['hyd']:                                      # what is left behind the reducing valves
        if w['block'] == 'fwd' and w['deck'] > 13: v = S['prv'] if w['deck'] <= 24 else S['prv2']; zz = w['z']+3.0 if w['deck'] != 38 else w['z']+3.2; w['behind'] = v['out']+(v['z']-zz)*bar-hazen(w['Qt'], pid(200))*abs(v['z']-zz)*1.3-.1; check(w['behind'] >= w['P'], f'Deck {w["deck"]} {w["haz"]}: pressure behind the reducing valve, bar, at least {w["P"]:.1f}', round(w['behind'], 1))
    for no, v in S['pstat'].items(): check(v <= 12.1, f'Deck {no}: highest standing pressure in the fire mains, bar', round(v, 1))
    a = S['aft']; r = by_id()['03RC03']; a['need'] = a['vol']; tk, tk2 = (9.0, 4.2, 2.8, 2.55), (12.0, 4.2, 2.8, 2.55); a['tank'] = tk; a['V1'], a['V2'] = (t[0]*t[1]*t[3] for t in (tk, tk2)); a['Va'] = a['V1']+a['V2']; short = a['vol']-a['Va']; a['refill'] = 50*math.ceil(max(0., short/a['big']['mins']*1000*1.13)/50); a['late'] = a['big']['mins']-short*1000/a['refill']; check(a['late'] >= 10, 'Reactor housing: the refill can start this late, min after the fire pump, and the tank still never runs dry, at least 10', f"{a['late']:.0f}"); L = nx.shortest_path_length(R.net(0), R.net(0).graph['tap']['23EV01'], R.net(0).graph['tap']['23SV06'], weight='length'); a['L'] = L; dp = hazen(a['refill'], pid(SPINE_DN))*(L+85)*1.2+hazen(a['refill'], pid(200))*50*1.3+(n2z[3]+2.9-z0)*bar+.5; a['refill_p'] = dp; x = a['refill']/S['fwd']['rated']; have = S['fwd']['p']*(CURVE[0]-CURVE[1]*x*x); a['refill_have'] = have; check(have >= dp, f'Aft tank is filled up through the spine at {a["refill"]:.0f} L/min, needs {dp:.1f} bar', f'{have:.1f} bar'); check(S['V']+a['Va'] >= a['vol'], 'Reactor housing: tank plus refill cover the largest demand, m3', f"{a['Va']:.0f}+{S['V']:.0f} >= {a['vol']:.0f}")
    X['fit'] = {}; f1 = pack(by_id()['12TC03'], [('FP-12-1', 2.6, 1.2, 1.5), ('FP-12-2', 2.6, 1.2, 1.5), ('JP-12-1', .6, .5, 1.2), ('MP-12-1', 2.6, 1.2, 2.0), ('FC-12-1', 1.0, .6, 2.0), ('FC-12-2', 1.0, .6, 2.0)], PC.tank_plan('12TC03'), .9); X['fit']['12TC03'] = f1
    f2 = pack(r, [('FT-03-1', tk[0], tk[1], tk[2]), ('FP-03-1', 2.6, 1.2, 1.5), ('FP-03-2', 2.6, 1.2, 1.5), ('JP-03-1', .6, .5, 1.2), ('FC-03-1', 1.0, .6, 2.0), ('FC-03-2', 1.0, .6, 2.0)], (), .9)
    for t in ('JP-03-1', 'FC-03-1', 'FC-03-2'): g_ = __import__('shapely.affinity', fromlist=['x']).translate(f2[t][0], .5, 0); f2[t] = (g_, *f2[t][1:]); check(r.fp.buffer(.01).contains(g_) and all(g_.distance(q[0]) > .0 for u, q in f2.items() if u != t and u not in ('JP-03-1', 'FC-03-1', 'FC-03-2')), f'03RC03: {t} moved 0.5 m to starboard for the suction of FP-03-2, stands free in the room', 'yes')          # flange of the pump, set D
    X['fit']['03RC03'] = f2; X['fit']['03RC09'] = pack(by_id()['03RC09'], [('FT-03-2', tk2[0], tk2[1], tk2[2])], (), .9); a['load'] = max((t[0]*t[1]*(t[3]*998+250))*9.81/1000/by_id()[i].fp.area for t, i in ((tk, '03RC03'), (tk2, '03RC09'))); check(a['load'] <= B.LIVE['plant'], '03RC03 and 03RC09: floor load of a fire tank over the room, kPa', f"{a['load']:.1f} <= {B.LIVE['plant']:.0f}")
def mist(X):
    RS = by_id(); X['mist'] = []
    for q in X['dk'].values():
        for i, m in q['rooms'].items():
            if 'mist' in m: n = len(m['mist']); act = min(n, math.ceil(139/(m['area']/n))); X['mist'].append(dict(room=i, type=RS[i].type, area=m['area'], n=n, act=act, Q=act*20., each=m['area']/n))
    Q = max(m['Q'] for m in X['mist']); X['mp'] = dict(Q=Q, p=110., kw=next(k for k in (30, 37, 45, 55, 75, 90, 110) if k >= Q/60000*110e5/.85/.95/1000*1.1), vol=Q*60/1000)
def outwall(r, y):
    """0.2 m inside the outer wall of a hall at y; the hall need not be a box"""
    g = r.fp.intersection(LineString([(-200, y), (200, y)])).bounds; return (g[0]+.2, y) if r.fp.centroid.x < 0 else (g[2]-.2, y)
def stations(X):
    """manual stations at every way out, hose stations and extinguishers placed so that walking distances hold"""
    for q in X['dk'].values():
        z = q['z']; d = DK[z]; g = R.net(z); tap = g.graph['tap']; q['pull'] = []; q['hose'] = []; q['ext'] = []; q['extroom'] = []; q['hoseroom'] = []
        for o in d.doors:
            if o['kind'] == 'stair': p = np.array(o['p']); n = np.array(o.get('n', (0, -1.))); t = np.array((-n[1], n[0])); q['pull'].append(tuple(map(float, p+t*(o['w']/2+.35)-n*.08))); q['hose'].append(tuple(map(float, p-t*(o['w']/2+1.1)-n*.12)))
        if d.no == 1 or not len(g) or d.no == 38:
            for r in d.rooms:
                if r.area in ('Hangar', 'Bridge'):
                    m = q['rooms'][r.id]; P = grid_points(r.fp, axes(r)[1], 17., 260.) if r.fp.area > 200 else [r.c.coords[0]]; W = [wallward(r, p) for p in P]; q['ext'] += W; q['extroom'].append(r.id)
                    if r.fp.area > 1000: C = np.array(r.fp.bounds); q['hose'] += [(30.*np.sign(r.fp.centroid.x), 186.15), (8.25*np.sign(r.fp.centroid.x), 230.)] if d.no == 38 else [outwall(r, C[1]+12.), outwall(r, C[3]-12.)]; q['pull'] += [(8.2*np.sign(r.fp.centroid.x), 201.5), (8.2*np.sign(r.fp.centroid.x), 237.)]
            if d.no == 1: q['hose'].append((-3.2, 201.6))
            q['walk'] = dict(ext=0, hose=0, pull=0); continue
        rooms = [i for i in q['rooms'] if i in tap]; hs = [min(g, key=lambda n: math.dist(n, p)) for p in q['hose']]; N, big, w1 = cover_nodes(g, rooms, 39., hs); q['hose_n'] = N; q['hose'] = q['hose']+[side(g, n) for n in N[len(hs):]]; q['hoseroom'] = big; N2, big2, w2 = cover_nodes(g, rooms, 23.); q['ext'] = [side(g, n, .35) for n in N2]; q['extroom'] = big2
        for i in big2: q['ext'].append(wallward(by_id()[i], tuple(np.array(entry(by_id()[i])[0])+entry(by_id()[i])[1]*1.2+entry(by_id()[i])[2]*1.4)))
        ps = [min(g, key=lambda n: math.dist(n, p)) for p in q['pull']]; D = nx.multi_source_dijkstra_path_length(g, set(ps), weight='length') if ps else {}; far = [n for n in g if D.get(n, 999) > 61-1.5]
        while far:                                           # extra stations where the stairs are too far apart
            n = min(far, key=lambda n: (D.get(n, 1e9))); 
            cand = sorted(far, key=lambda m: D.get(m, 1e9)); n = next((m for m in cand if D.get(m, 1e9) >= 100), cand[-1]) if D else far[0]; ps.append(n); q['pull'].append(side(g, n, -.35)); D = nx.multi_source_dijkstra_path_length(g, set(ps), weight='length'); far = [n for n in g if D.get(n, 999) > 61-1.5]
        q['walk'] = dict(ext=w2, hose=w1, pull=max(D.values())); check(w1 <= 39 and w2 <= 23, f'Deck {d.no}: walk to an extinguisher (23 m) and from a hose station (30 m hose + 9 m jet)', f'{w2:.1f}, {w1:.1f}'); check(q['walk']['pull'] <= 61, f'Deck {d.no}: walk to a manual station, m at most 61', round(q['walk']['pull']))
def side(g, n, along=0.):
    """a point on the corridor wall beside a node, clear of doors as far as possible"""
    m = max(g.neighbors(n), key=lambda m: g.edges[n, m]['length']); t = np.subtract(m, n)/math.dist(n, m); s = R.u_side(n, m); L = g.edges[n, m]['length']; return tuple(map(float, np.array(n)+s*1.2+t*(min(1.4, L/2)+along)))
def wallward(r, p):
    q = r.fp.exterior.interpolate(r.fp.exterior.project(Point(p))); c = np.array(r.c.coords[0]); v = c-np.array((q.x, q.y)); return tuple(map(float, np.array((q.x, q.y))+v/np.linalg.norm(v)*.2))
def devices(X):
    """addresses: one panel for each deck block, loops of at most 200 points; FA-<deck>-<loop>-<number>"""
    RS = by_id(); X['dev'] = []; X['panel'] = {}
    for q in X['dk'].values():
        z = q['z']; d = DK[z]; tel = {PC.blk(r.id): r.id for r in d.rooms if r.type == 'Telecom room'}; q['hall_det'] = along_halls(d, 11.8, 6.4) if d.paths else []; q['hall_str'] = along_halls(d, 29., 15.5) if d.paths else []; n = collections.Counter(); rows = []
        def add(b, k, x, y, room, extra=''): n[b] += 1; l, m = divmod(n[b]-1, 200); rows.append(dict(tag=f'FA-{d.no:02d}{"" if b == "fwd" else "R"}-{l+1}-{m+1:03d}', kind=k, x=x, y=y, room=room, deck=d.no, block=b, extra=extra))
        near = lambda p: PC.blk(min(d.rooms, key=lambda r: r.fp.distance(Point(p))).id)
        for r in d.rooms:
            m = q['rooms'][r.id]; b = PC.blk(r.id); ent = entry(r)
            for k, x, y in m['det']: add(b, k, x, y, r.id, 'low frequency sounder base 520 Hz' if r.type in SLEEP else '')
            if r.type in ('Computer room', 'Telecom room'): c = m['det'][0]; add(b, 'AS', c[1]+.5, c[2]+.5, r.id, 'aspirating unit')
            if m['strobe']:
                cd, k, lf = m['strobe']; L = wall_points(r, k); [add(b, 'ST', x, y, r.id, f'{cd} cd') for x, y in L]
            if m['haz'] == 'AGENT':
                p = ent[0]+ent[1]*.15; t = ent[2]; w = (r.door[1] if r.door else 1.)/2
                for k, o, e in (('RL', .25, 'agent release module'), ('AB', .55, 'abort switch'), ('MR', .85, 'manual release')): x, y = p+t*(w+o); add(b, k, float(x), float(y), r.id, e)
            if r.type in ('Air handling room',): c = r.c.coords[0]; add(b, 'DS', c[0]-.6, c[1], r.id, 'duct smoke, supply'); add(b, 'DS', c[0]+.6, c[1], r.id, 'duct smoke, return')
            if r.type in ('Wet riser', 'Aft riser') and d.no != 38: c = r.c.coords[0]; [(add(b, 'WF', c[0]-.5, v['p'][1]+.25, r.id, f'flow meter of {v["tag"]}'), add(b, 'TS', c[0]+.5, v['p'][1]+.25, r.id, f'position of {v["tag"]}'), add(b, 'CM', c[0], v['p'][1]-.2, r.id, f'motor of {v["tag"]}')) for v in q['zv'] if v['block'] == b and v['room'] == r.id]
            if r.id in q['zr']: x, y = ent[0]+ent[1]*.2+ent[2]*.8; add(b, 'TS', float(x), float(y), r.id, f'position of ZR-{r.id}'); x, y = ent[0]+ent[1]*.2+ent[2]*1.2; add(b, 'CM', float(x), float(y), r.id, f'motor of ZR-{r.id}')
            if r.type in ('Galley', 'Laboratory', 'Medbay'): x, y = ent[0]+ent[1]*.15-ent[2]*.9; add(b, 'CM', float(x), float(y), r.id, 'gas shut-off')
        for x, y in q['hall_det']: add(near((x, y)), 'S', x, y, 'corridor', 'closes dampers and doors of this smoke zone')
        for x, y in q['hall_str']: add(near((x, y)), 'ST', x, y, 'corridor', '15 cd, corridor')
        for v in q.get('zv', []):
            if v['room'] == 'corridor': x, y = v['p']; add(v['block'], 'WF', x-.45, y-.45, 'corridor', f'two-way flow meter of {v["tag"]}'); add(v['block'], 'TS', x+.45, y-.45, 'corridor', f'position of {v["tag"]}'); add(v['block'], 'CM', x, y+.5, 'corridor', f'motor of {v["tag"]}')
            elif d.no == 38: [add('fwd', k, v['p'][0]+o, v['p'][1], v.get('room', '36HV01'), f'{m} of {v["tag"]}') for k, o, m in (('WF', -.5, 'flow switch'), ('TS', .5, 'position'), ('CM', 0., 'motor'))]
        for x, y in q['pull']: add(near((x, y)), 'MS', x, y, 'exit')
        for o in d.doors:
            if o['kind'] == 'stair': p = np.array(o['p']); add(near(p), 'DH', float(p[0]), float(p[1])+.45, 'stair', 'door holder')
        if d.no == 23:                                       # the garden hall
            G_ = X['garden']; x0, y0, x1, y1 = PC.GARDEN['box']
            for x, y in G_['cams']: add('fwd', 'VF', x, y, 'Garden', 'video and infrared flame detector, 10 m above the ground')
            for y, h in G_['beams']: add('fwd', 'BD', x0+.4, y, 'Garden', f'beam smoke detector across the hall, {h:.0f} m above the ground')
            for k, (x, y) in enumerate(G_['mon']): add('fwd', 'CM', x, y-.9*np.sign(y-(y0+y1)/2), 'Garden', f'monitor FM-23-{k+1}: valve and aim')
            for x, y in ((x0+.3, 236.), (x1-.3, 236.)): add('fwd', 'MS', x, y, 'Garden')
        q['dev'] = rows; X['dev'] += rows
        for b in n:
            X['panel'][d.no, b] = dict(tag=f'FAP-{d.no:02d}{"" if b == "fwd" else "R"}', room=tel.get(b, 'nearest telecom room'), n=n[b], loops=math.ceil(n[b]/200))
    import fire_lobby; fire_lobby.devices(X)
    import fire_halls; fire_halls.devices(X)
    T = [r['tag'] for r in X['dev']]; check(len(set(T)) == len(T), 'No fire alarm address twice', len(T))
    S = [q for q in X['dk'].values() for i, m in q['rooms'].items() if not m['det']]; check(not S, 'Every room has a detector', sum(len(q['rooms']) for q in X['dk'].values()))
def wall_points(r, n):
    if n == 1:
        p, i, t = entry(r); w = (r.door[1] if r.door else 1.)/2; q = p+i*.12-t*(w+.45); return [tuple(map(float, q))] if r.fp.buffer(.05).contains(Point(q)) else [tuple(map(float, p+i*.12+t*(w+1.2)))]
    o, u, v, lu, lv = axes(r); m = math.ceil(lv/21.3); k_ = n//m; return [tuple(map(float, o+u*lu*(k+.5)/k_+v*(.15 if j == 0 else lv-.15))) for j in range(m) for k in range(k_)]
if __name__ == '__main__':
    X = run(); print('heads', X['n_heads'], {q['no']: {k: round(v) for k, v in q['zone_area'].items()} for q in X['dk'].values()})
    for w in X['hyd']: print(w['deck'], w['block'], w['haz'], 'n', w['n'], 'area', round(w['area']), w['full'], 'P', round(w['P'], 2), 'Q', round(w['Q']), round(w['tot']), 'dist', round(w['dist']), 'pump', round(w['pump'], 2), 'vol', round(w['vol']), list(w['rooms']))
    S = X['sup']; print({k: ({a: b for a, b in v.items() if a not in ('worst', 'big')} if isinstance(v, dict) else v) for k, v in S.items()}); print(X['mist'], X['mp']); print({q['no']: (len(q['pull']), len(q['hose']), len(q['ext']), {k: round(v, 1) for k, v in q['walk'].items()}, len(q['extroom'])) for q in X['dk'].values()}); print(len(X['dev']), collections.Counter(r['kind'] for r in X['dev']), X['panel']); ag = [m for q in X['dk'].values() for m in q['rooms'].values() if 'kg' in m]; print(len(ag), sum(m['kg'] for m in ag), max(m['vent'] for m in ag), max(m['kg'] for m in ag)); print(len(CHECKS))
