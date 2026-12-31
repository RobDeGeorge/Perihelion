"""3D routes of busways, ladders, conduits and data ladders in the layers of COORDINATION.md. Used by elec_general.py (set E) and telecom_sheets.py (set T).
Along a corridor (u across it, positive as in route.py):  busway or 13.8 kV duct A at the inner edge of the power lane (from u .70), B at the outer edge (to 1.28), ladders A and B between them, conduits under them at 3.085, data ladder at 2.91
Where corridors cross: busways, 13.8 kV and ladders go over the ducts of the other corridor in the top layer. One of the two corridors (`thru`) stays up through the whole square, the other comes down again beyond the ducts and passes under it.
Data ladder and up to two conduits stay below in their own lane: along the ship at 2.975, across the ship at 2.845, the same halves as the pipes; the pipes of the same corridor keep to the other side of it"""
import math, json, os, functools, collections, numpy as np, networkx as nx, basis as B, route as R, elec_ways as EW
from shapely.geometry import LineString, Point, box; from shapely.strtree import STRtree; from sheet import DK, HERE
class P_(dict): __getattr__ = dict.__getitem__; __setattr__ = dict.__setitem__
U0, U1 = .70, 1.28; Z_BUS, Z_LAD, Z_LOW, Z_CON, Z_DAT = 3.175, 3.275, 3.16, 3.085, 2.91; T_BUS, T_LAD, T_MV = 3.62, 3.6475, 3.655
HALF = lambda d: 2.975 if abs(d[1]) > abs(d[0]) else 2.845      # height of data ladder and conduits at a crossing
OVER, OUT, FAR, BAND = .725, 1.41, 1.62, (.765, 1.285)          # legs beside the ducts of the other corridor; end of the high piece beyond the other power lane; where a ladder changes side; room for the high pieces of the corridor that stays up
key = lambda a, b: (a, b) if a < b else (b, a)
cross2 = lambda a, b: float(a[0]*b[1]-a[1]*b[0])
@functools.lru_cache(None)
def clean(z):
    """the corridor network without doubles: (graph, {edge of route.net: [edges of this graph]}). Nodes closer than 0.10 m become one; an edge that lies on top of another node goes through that node"""
    g = R.net(z); rep = {}; h = nx.Graph(); way = {}
    for n in sorted(g): rep[n] = next((m for m in rep.values() if math.dist(m, n) < .10), n)
    for a, b in g.edges:
        p, q = rep[a], rep[b]; u = np.subtract(q, p)/max(math.dist(p, q), 1e-9); s = LineString([p, q]) if p != q else None
        c = sorted({m for m in rep.values() if s is not None and m not in (p, q) and s.distance(Point(m)) < .03}, key=lambda m: float(np.dot(np.subtract(m, p), u))); c = [p, *c, q] if p != q else []; way[key(a, b)] = [key(*e) for e in zip(c, c[1:])]; [h.add_edge(*e) for e in way[key(a, b)]]
    return h, way
@functools.lru_cache(None)
def lines(z):
    """corridors as straight lines: [P_(o, d, n, nodes [(s, node)], edges {(node, node): (s0, s1)})], {edge: line}, {node: [(line, s)]}"""
    g = clean(z)[0]; seen = set(); out = []; where = {}; vec = lambda a, b: np.subtract(b, a)/math.dist(a, b)
    for a, b in sorted(g.edges):
        if key(a, b) in seen: continue
        path = [a, b]; seen.add(key(a, b))
        for _ in range(2):
            while True:
                p, q = path[-2], path[-1]; v = vec(p, q); c = [m for m in g[q] if key(q, m) not in seen and m != p and np.dot(vec(q, m), v) > .9998]
                if not c: break
                m = max(c, key=lambda m: np.dot(vec(q, m), v)); seen.add(key(q, m)); path.append(m)
            path.reverse()
        d = vec(path[0], path[-1]); d = d if d[0]+.577*d[1] > 0 else -d; path = path if np.dot(np.subtract(path[-1], path[0]), d) > 0 else path[::-1]; o = np.array(path[0]); L = P_(z=z, i=len(out), o=o, d=d, n=R.u_side(path[0], path[-1]), nodes=[(float(np.dot(np.subtract(p, o), d)), p) for p in path], edges={}); out.append(L)
        dv = [float(np.dot(np.subtract(p, o), L.n)) for s, p in L.nodes]; L.dev = ([s for s, p in L.nodes], dv) if max(map(abs, dv)) > .004 else None
        for (s, p), (t, q) in zip(L.nodes, L.nodes[1:]): L.edges[key(p, q)] = (s, t); where[key(p, q)] = L.i
    at = collections.defaultdict(list); [at[p].append((L.i, s)) for L in out for s, p in L.nodes]; return out, where, dict(at)
def bend(L, s):
    """how far the middle of the corridor is off the straight line at s: long corridors bend by a degree at a node"""
    return float(np.interp(s, *L.dev)) if L.dev else 0.
def pt(L, s, u, z): p = L.o+L.d*s+L.n*(u+bend(L, s)); return (float(p[0]), float(p[1]), float(z))
# ================================================================ what runs where
@functools.lru_cache(None)
def strands(z):
    """{key: P_(sys, tag, kind, side, edges {edge: (w, h)})} of a deck. kind: bus, mv, lad, low (second ladder under the first), con, dat"""
    import elec_model as EM; M = EM.model(); S = {}
    def add(k, sys_, tag, kind, side, e, w, h):
        for e in clean(z)[1].get(key(*e), []):
            if math.dist(*e) >= .05: S.setdefault(k, P_(sys=sys_, tag=tag, kind=kind, side=side, edges={})).edges[e] = (w, h)
    for w in M['CW'].values():
        if w.z == z: [add(('bus', w.tag), 'busway '+w.side, w.tag, 'bus', w.side, e, EM.BUS_CU[f][2]/1000, .10) for e, f in w.frames.items()]
    for b in M['BD'].values():
        if b.z == z: [add(('bus', b.tag), 'busway '+b.side, b.tag, 'bus', b.side, e, b.w/1000, .10) for e in b.edges]
    for t, w in M['W'].items():
        if w.base == z: [add(('bus', t), 'busway '+t[-1], t, 'bus', t[-1], e, EM.BUS_CU[w.frame][2]/1000, .10) for e in EM.riser_way(M, w)]
    for (q, e), sd in EM.mv_ways().items():
        if q == z: [add(('mv', s), '13.8 kV '+s, f'MV-{DK[z].no:02d}-{s}', 'mv', s, e, .10, .10) for s in sd]
    has = collections.defaultdict(set); [has[e].add(q.side) for q in S.values() for e in q.edges]
    for e, q in M['tray'][z].items():
        e = key(*e); e0 = next(iter(clean(z)[1].get(e, [])), e); wd = EM.lad(q); f = EM.fill(q)
        for i, s in enumerate('AB'):
            if q[i] <= 0: continue
            if EM.in_spine(z, e): add(('con', 'LS-'+s), 'conduit '+s, f'CD-{DK[z].no:02d}-{s}', 'con', s, e, .05, .05); continue
            add(('lad', s), 'cable ladder '+s, f'CL-{DK[z].no:02d}-{s}a', 'lad', s, e, wd[i], .075)
            if s not in has[e0] and f[i] > .5: add(('low', s), 'cable ladder '+s, f'CL-{DK[z].no:02d}-{s}b', 'low', s, e, wd[i], .075)
    for t, q in EM.fire_ways(M).items():
        for zz, E in q:
            if zz == z: [add(('con', t), 'conduit '+t[-1], f'CD-{t}', 'con', t[-1] if t[-1] in 'AB' else 'A', e, .063, .063) for e in E]
    import telecom_model as TM
    for (a, b), n in TM.trays(TM.model())[z].items() if False else TM.model()['tray'].get(z, {}).items(): add(('dat', ''), 'data ladder', f'DT-{DK[z].no:02d}', 'dat', '', (a, b), TM.TRAY[0], TM.TRAY[1])
    return S
ORD = {'bus': 0, 'mv': 1, 'lad': 2, 'low': 2}
OVERFULL = {}
@functools.lru_cache(None)
def reserve(z):
    """{line: (width kept for busways and 13.8 kV of side A, of side B)}: ladders keep their place along a whole corridor"""
    LL, where, _ = lines(z); S = strands(z); o = {}; dk = .075 if any(q.kind == 'bus' and max(w for w, h in q.edges.values()) for q in S.values()) else .10 if any(q.kind == 'mv' for q in S.values()) else 0.
    for L in LL: o[L.i] = tuple(max([dk]+[sum(q.edges[e][0] for q in S.values() if q.kind in ('bus', 'mv') and q.side == s and e in q.edges) for e in L.edges]) for s in 'AB')
    return o
Z_CON2 = 3.172                                                                                       # second row of conduits, between the first and the ladders
CON_U = (.733, 1.247, .933, 1.047, .833, 1.147, .84, 1.14, .94, 1.04)
@functools.lru_cache(None)
def con_place(z):
    """one place for each conduit over its whole way"""
    S = strands(z); o = {}; nd = {k: {n for e in q.edges for n in e} for k, q in S.items() if q.kind == 'con'}
    for k in sorted(nd, key=lambda k: (-len(nd[k]), k)): no = {o[m] for m in o if nd[m] & nd[k]}; o[k] = min((i for i in range(10) if i not in no), key=lambda i: (i > 1, i != 'AB'.find(S[k].side), i), default=9)
    return o
@functools.lru_cache(None)
def base(z, e):
    """{strand: (u, z)} on an edge away from crossings"""
    S = strands(z); on = {k: q for k, q in S.items() if e in q.edges}; out = {}; W = lambda k: on[k].edges[e][0]; pick = lambda s, *kd: sorted((k for k in on if on[k].kind in kd and on[k].side == s), key=lambda k: (on[k].kind, k)); r = reserve(z)[lines(z)[1][e]]; bus = {s: pick(s, 'bus', 'mv') for s in 'AB'}; lad = {s: pick(s, 'lad') for s in 'AB'}; w = {s: sum(map(W, lad[s])) for s in 'AB'}; over = {s: [] for s in 'AB'}
    res = lambda: {s: sum(W(k) for k in bus[s] if k not in over[s]) for s in 'AB'}; tot = lambda q: q['A']+q['B']+sum(w[s] for s in 'AB' if lad[s] and lad[s][0] not in over[s])
    for s in 'AB':                                                                                  # too narrow: the 13.8 kV duct over the busway, then the ladder over the busway
        if tot(res()) > U1-U0+.002 and len(bus[s]) > 1 and on[bus[s][-1]].kind == 'mv': over[s].append(bus[s][-1])
    for s in 'AB':
        if tot(res()) > U1-U0+.002 and bus[s] and lad[s] and not over[s]: over[s] += lad[s]
    q = res(); free = U1-U0-tot(q)
    if free < -.002: OVERFULL[z, e] = round(-free, 3)
    want = {s: max(q[s], min(r[i], .13)) for i, s in enumerate('AB')}; want = want if tot(want) <= U1-U0-.03 else q; free = U1-U0-tot(want); g = max(0., min(.025, free/4))
    for s, x, sg in (('A', U0, 1), ('B', U1, -1)):
        y = x
        for k in bus[s]:
            if k in over[s]: out[k] = (x+sg*W(bus[s][0])/2, 3.285); continue
            out[k] = (y+sg*W(k)/2, Z_BUS); y += sg*W(k)
        y = x+sg*(want[s]+(g if want[s] else 0.))
        for k in lad[s]: out[k] = (y+sg*W(k)/2, Z_LAD) if k not in over[s] else (x+sg*(q[s]-W(bus[s][-1])/2), Z_LAD)
        if ('low', s) in on: out['low', s] = (out['lad', s][0], Z_LOW)
    for k in on:
        if on[k].kind == 'con': q = con_place(z)[k]; out[k] = (CON_U[q], Z_CON if q < 6 else Z_CON2)
    if ('dat', '') in on: out['dat', ''] = (.99, Z_DAT)
    return out
def stacked(z, e, k):
    b = base(z, e); S = strands(z); return S[k].kind == 'low' or k in b and any(q != k and S[q].kind in ('bus', 'mv') and b[q][1] < b[k][1]-.05 and abs(b[q][0]-b[k][0]) < (S[q].edges[e][0]+S[k].edges[e][0])/2-.004 for q in b)
def middle(z, e):
    """u and width of the gap between the ladders of A and B: data cables go up to the top layer there"""
    b = base(z, e); S = strands(z); a = max([b[k][0]+S[k].edges[e][0]/2 for k in b if S[k].side == 'A' and S[k].kind in ORD] or [U0]); c = min([b[k][0]-S[k].edges[e][0]/2 for k in b if S[k].side == 'B' and S[k].kind in ORD] or [U1]); return (a+c)/2, c-a
@functools.lru_cache(None)
def nodes(z):
    """crossings: {node: P_(thru, dip, up {line: bool}, pos {line: {strand: (u, z, 'top' | 'low' | None)}}, arms {line: {-1, 1}}, sn)}"""
    LL, where, at = lines(z); S = strands(z); out = {}
    for p, q in at.items():
        q = sorted(q)
        if len(q) < 2: continue
        (i, si), (j, sj) = max(((a, b) for k, a in enumerate(q) for b in q[k+1:]), key=lambda t: abs(cross2(LL[t[0][0]].d, LL[t[1][0]].d))); I, J = LL[i], LL[j]; sn = abs(float(cross2(I.d, J.d)))
        if sn < .2: continue
        arms = {}; ed = {}
        for L, s in ((I, si), (J, sj)):
            ed[L.i] = {(1 if (a+b)/2 > s else -1): e for e, (a, b) in L.edges.items() if min(abs(a-s), abs(b-s)) < 1e-6}; arms[L.i] = set(ed[L.i])
        sg = {i: 1 if np.dot(I.d, J.n) > 0 else -1, j: 1 if np.dot(J.d, I.n) > 0 else -1}; pos_ = {i: sg[i] in arms[i], j: sg[j] in arms[j]}      # is there an arm on the side where the other one's power lane is
        up = {i: pos_[j], j: pos_[i]}; up = {i: False, j: False} if arms[i] == {sg[i]} and arms[j] == {sg[j]} else up; here = {l: sorted({k for e in ed[l].values() for k in S if e in S[k].edges}) for l in (i, j)}; heavy = lambda l: [k for k in here[l] if S[k].kind in ORD]
        W = lambda l, k: max(S[k].edges[e][0] for e in ed[l].values() if e in S[k].edges)+(.04 if S[k].kind == 'mv' else 0)
        def need(l): return sum(W(l, k)+.008 for k in heavy(l))-.008
        ang_ = {l: min(ed[l].values(), key=lambda e: 0) for l in (i, j)}; thru = min((i, j), key=lambda l: (need(l) > BAND[1]-BAND[0], sum(S[k].kind in ('lad', 'low') for k in heavy(l)) if need(l) > BAND[1]-BAND[0] else 0, abs(LL[l].d[1]), l)); dip = j if thru == i else i; pos = {}
        rank = {}; cons = {l: [k for k in here[l] if S[k].kind == 'con'] for l in (i, j)}
        for l in (i, j):
            pos[l] = {}; T_ = {'bus': T_BUS, 'mv': T_MV}
            if not up[l]: continue
            both = up[i] and up[j]; tight = both and l == thru; H = sorted(heavy(l), key=lambda k: (S[k].side == 'B', ORD[S[k].kind]*(1 if S[k].side == 'A' else -1), S[k].kind, k)); wd = lambda k: W(l, k) if S[k].kind != 'con' else S[k].edges[next(iter(S[k].edges))][0]; bs = {k: next(base(z, e)[k][0] for e in ed[l].values() if e in S[k].edges) for k in H+cons[l]}
            away = [k for k in H if any(e in S[k].edges and stacked(z, e, k) for e in ed[l].values())]+[k for k in cons[l] if con_place(z)[k] > 1]; keep = [k for k in H if k not in away]; b0, b1 = BAND if tight else (U0, U1)
            while sum(map(wd, keep))+.006*(len(keep)-1) > b1-b0+.002 and any(S[k].kind != 'bus' for k in keep) and tight: k = next(k for kd in ('lad', 'mv') for k in reversed(keep) if S[k].kind == kd); keep.remove(k); away.append(k)
            fit = lambda: all(bs[k]-wd(k)/2 >= b0-.003 and bs[k]+wd(k)/2 <= b1+.003 for k in keep) and all(bs[m]-bs[k] >= (wd(k)+wd(m))/2-.003 for k, m in zip(keep, keep[1:]))
            if keep and fit(): pos[l].update({k: (bs[k], T_.get(S[k].kind, T_LAD), 'top') for k in keep}); keep = []
            away.sort(key=lambda k: (S[k].side == 'B', H.index(k) if k in H else 9))
            for grp, x0, x1, m in ((keep, b0, b1, 'top'), (away, -1.28, -.77, 'away') if tight else (away, -.02, U0-.03, 'away')):
                if not grp: continue
                tot = sum(map(wd, grp)); fr = x1-x0-tot; g = max(0., min(.10 if m == 'away' else 1., fr/max(1, len(grp)-1))) if len(grp) > 1 else 0.; x = x1-tot-g*(len(grp)-1) if m == 'away' else x0+(fr-g*(len(grp)-1))/2
                if fr < -.002: OVERFULL[z, p, l] = round(-fr, 3)
                for n_, k in enumerate(grp): pos[l][k] = (x+wd(k)/2, T_.get(S[k].kind, T_LAD), m); x += wd(k)+g; rank[l, k] = len(grp)-1-n_ if m == 'away' else 0
        out[p] = P_(p=p, i=i, j=j, s={i: si, j: sj}, sn=sn, sg=sg, arms=arms, ed=ed, up=up, thru=thru, dip=dip, pos=pos, cons=cons, rank=rank, both=up[i] and up[j])
    return out
def zones(z, L, k):
    """pieces of a line where a strand leaves its lane: [(s0, s1, u, z, order)]"""
    S = strands(z)[k]; o = []; N = nodes(z)
    for s, p in L.nodes:
        c = N.get(p)
        if c is None or L.i not in c.s or not c.up[L.i]: continue
        a = [e for e in c.ed[L.i].values() if e in S.edges]
        if not a: continue
        f = 1/c.sn; g = c.sg[L.i]; J = lines(z)[0][c.j if L.i == c.i else c.i]; skew = lambda u: -u*float(np.dot(L.n, J.n))/(g*c.sn)      # a strand beside the middle meets a skew corridor sooner or later
        if S.kind == 'dat': o.append((s+skew(.99)-1.36*f, s+skew(.99)+1.36*f, .99, HALF(L.d), 'lat')); continue
        if S.kind == 'con' and k not in c.pos[L.i]: q = skew(base(z, a[0])[k][0]); o.append((s+q-1.36*f, s+q+1.36*f, base(z, a[0])[k][0], HALF(L.d), 'lat')); continue
        if k not in c.pos[L.i]: continue
        u, zz, m = c.pos[L.i][k]
        tight = c.both and L.i == c.thru; lo, hi = (-OVER-.075, OUT) if tight else (-OVER-.075, OVER if c.both else 1.30)
        if m == 'away':
            lo, hi = (-FAR, FAR) if tight else (-.95, .95 if c.both else 1.30)
            q = .22*c.rank[L.i, k]; lo -= q; hi += q
        elif tight and S.kind != 'bus': hi += .16
        a_, b_ = sorted((s+skew(u)+g*lo*f, s+skew(u)+g*hi*f)); o.append((a_, b_, u, zz, 'up' if m == 'away' else 'lat'))
    return sorted(o)
def meet(I, J, p, ui, uj): return np.array(p)+np.linalg.solve(np.array([I.n, J.n]), np.array([ui, uj]))      # the point ui across line I and uj across line J
def at_node(z, c, l, k):
    """u and z of a strand of line l beside the middle of a crossing, for the joint with the other corridor"""
    if k in c.pos[l]: return c.pos[l][k][:2]
    e = next(e for e in c.ed[l].values() if e in strands(z)[k].edges); return base(z, e)[k]
def level(z, L, k, s):
    for a, b, u, zz, _ in zones(z, L, k):
        if a-1e-6 <= s <= b+1e-6: return u, zz
    e = min((e for e in L.edges if e in strands(z)[k].edges), key=lambda e: 0 if L.edges[e][0]-1e-6 <= s <= L.edges[e][1]+1e-6 else min(abs(L.edges[e][0]-s), abs(L.edges[e][1]-s))); return base(z, e)[k]
def corner(z, c, k):
    """(point, z on one corridor, z on the other) where a strand turns: both pieces meet where they really lie"""
    LL = lines(z)[0]; I, J = LL[c.i], LL[c.j]; ui, uj = at_node(z, c, c.i, k)[0], at_node(z, c, c.j, k)[0]
    for _ in range(5):
        X = meet(I, J, c.p, ui, uj); a, b = level(z, I, k, float(np.dot(X-I.o, I.d))), level(z, J, k, float(np.dot(X-J.o, J.d)))
        if abs(a[0]-ui)+abs(b[0]-uj) < 1e-6: break
        ui, uj = a[0], b[0]
    return X, a[1], b[1]
@functools.lru_cache(None)
def mains(z):
    """the runs along the corridors of a deck"""
    LL, where, at = lines(z); N = nodes(z); out = []; num = collections.Counter()
    for k, S in strands(z).items():
        for L in LL:
            E = sorted((L.edges[e], e) for e in S.edges if where.get(e) == L.i); iv = []
            for (a, b), e in E:
                if iv and abs(iv[-1][1]-a) < 1e-6: iv[-1][1] = b; iv[-1][2].append((a, b, e))
                else: iv.append([a, b, [(a, b, e)]])
            Zs = zones(z, L, k)
            for a, b, es in iv:
                ends = []
                for s, sgn in ((a, 1), (b, -1)):                                                   # an end at a crossing runs on to the same strand of the other corridor, or stops short
                    p = next(p for q, p in L.nodes if abs(q-s) < 1e-6); c = N.get(p); s2 = s
                    if c is not None and L.i in c.s:
                        o = c.j if L.i == c.i else c.i
                        if any(e in S.edges for e in c.ed[o].values()): s2 = float(np.dot(corner(z, c, k)[0]-L.o, L.d))
                        elif S.kind in ORD and k in c.pos[L.i]: s2 = s+sgn*min(1.5/c.sn, (b-a)/2)
                    ends.append(s2)
                a2, b2 = ends
                if b2-a2 < .02: continue
                cuts = sorted({a2, b2, *[x for q in es for x in q[:2]], *[x for q in Zs for x in q[:2]], *([s for s, _ in L.nodes] if L.dev else [])}); cuts = [x for x in cuts if a2-1e-9 <= x <= b2+1e-9]; pts = []; wh = None; tag = f"{S.tag}/{num[k]+1}"; num[k] += 1; cur = []
                def flush():
                    if len(cur) > 1: out.append(R.run(S.sys, tag, [pt(L, *q) for q in cur], w=wh[0], h=wh[1]) if S.kind != 'con' else R.run(S.sys, S.tag, [pt(L, *q) for q in cur], dia=wh[0]))
                last = None
                for x0, x1 in zip(cuts, cuts[1:]):
                    if x1-x0 < 1e-6: continue
                    m = (x0+x1)/2; zn = next((q for q in Zs if q[0] <= m <= q[1]), None); e = next((e for q0, q1, e in es if q0 <= m <= q1), es[0][2] if m < a+1e-6 else es[-1][2]); w_, h_ = S.edges[e]
                    u, zz = zn[2:4] if zn else base(z, e)[k]
                    if zn and S.kind == 'mv': w_, h_ = .14, .06
                    if wh is not None and (w_, h_) != wh: flush(); cur = [cur[-1]]
                    wh = (w_, h_)
                    if last is not None and (abs(last[0]-u) > 1e-4 or abs(last[1]-zz) > 1e-4):
                        rise = zz > last[1]+.01; side = zn[4] if zn and rise else (last[2] if last[2] else 'lat'); j_ = .17 if S.kind != 'bus' and abs(last[0]-u) > .004 else 0.
                        if abs(zz-last[1]) < .01: pass
                        elif side == 'up': cur.append((x0, last[0], zz) if rise else (x0, u, last[1]))                 # up first, then sideways on top
                        elif rise:
                            if j_ and len(cur) > 1 and cur[-1][0]-j_ > cur[-2][0]+.02: q_ = cur.pop(); cur += [(x0-j_, *q_[1:]), (x0-j_, u, last[1])]
                            cur.append((x0, u, last[1]))
                        else:
                            cur.append((x0, last[0], zz))
                            if j_ and x1-x0 > j_+.02: cur += [(x0+j_, last[0], zz), (x0+j_, u, zz)]; x0 += j_
                    cur += [(x0, u, zz), (x1, u, zz)]; last = (u, zz, zn[4] if zn else None)
                flush()
    for p, c in N.items():                                                                          # uprights where a strand turns the corner
        for k, S in strands(z).items():
            i, j = c.i, c.j
            if not all(any(e in S.edges for e in c.ed[l].values()) for l in (i, j)): continue
            X, zi, zj = corner(z, c, k)
            if abs(zi-zj) > .01: w_, h_ = S.edges[next(e for e in c.ed[i].values() if e in S.edges)]; out.append(R.run(S.sys, f'{S.tag}/{p[0]:.0f},{p[1]:.0f}' if S.kind != 'con' else S.tag, [(*X, zi), (*X, zj)], **(dict(w=w_, h=h_) if S.kind != 'con' else dict(dia=w_))))
    return [{**r, 'pts': [[x, y, round(v+z, 3)] for x, y, v in r['pts']]} for r in out]
# ================================================================ into the rooms: up inside the own lane, along the top layer to the slot, over the ducts and through the wall
TOP = 3.6475; WALL = 1.66
class Field:
    """what is already there: routes of the other sets and the runs of this one"""
    def __init__(s, sets, own=()):
        s.G, s.a, s.b = [], [], []; s.n = 0; s.T = None; s.late = []
        for k in sets:
            f = f'{HERE}/routes/{k}.json'; [s._add(r) for r in (json.load(open(f)) if os.path.exists(f) else [])]
        [s._add(r) for r in own]; s.T = STRtree(s.G)
    def _add(s, r):
        for g, a, b in shapes(r): s.G.append(g); s.a.append(a); s.b.append(b)
    def add(s, r): s.late += [(g, a, b, g.bounds) for g, a, b in shapes(r)]
    def hit(s, r, most=9.):
        """depth of all overlaps of a run with what is there, m; stops when it is over `most`"""
        t = 0.
        for g, a, b in shapes(r):
            x0, y0, x1, y1 = g.bounds
            for i in s.T.query(g, predicate='intersects'):
                dz = min(b, s.b[i])-max(a, s.a[i])
                if dz > .004: t += min(dz, _dep(g, s.G[i]))
                if t > most: return t
            for q, c, d, (u0, v0, u1, v1) in s.late:
                if u0 > x1 or u1 < x0 or v0 > y1 or v1 < y0: continue
                dz = min(b, d)-max(a, c)
                if dz > .004: t += min(dz, _dep(g, q))
                if t > most: return t
        return t
def _dep(g, q):
    x = g.intersection(q)
    if x.is_empty or x.area < 1e-5: return 0.
    b = x.minimum_rotated_rectangle; c = list(b.exterior.coords) if b.geom_type == 'Polygon' else []; return min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) if c else 0.
def shapes(r):
    w, h = (r['d'], r['d']) if 'd' in r else (r['w'], r['h']); o = []
    for a, b in zip(r['pts'], r['pts'][1:]):
        if math.dist(a[:2], b[:2]) < .02: o.append((box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2), min(a[2], b[2]), max(a[2], b[2])))
        else: o.append((LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2), min(a[2], b[2])-h/2, max(a[2], b[2])+h/2))
    return o
def place(r, at=None):
    """(line, s of the door or of `at`, side +1 or -1) of a room on its corridor"""
    z = r.deck.z; LL = lines(z)[0]; p = np.array(R.door_point(r) if at is None else at[0], float); best = None
    for L in LL:
        s = float(np.dot(p-L.o, L.d)); u = float(np.dot(p-L.o, L.n))-bend(L, s)
        if L.nodes[0][0]-1.5 <= s <= L.nodes[-1][0]+1.5 and .6 < abs(u) < 2.6 and (at is None or abs(np.dot(at[2], L.n)) > .7): best = min(best or (9,), (abs(abs(u)-1.3)+(0 if L.nodes[0][0]-.1 <= s <= L.nodes[-1][0]+.1 else 1), L.i, s, 1 if u > 0 else -1))
    return (LL[best[1]], best[2], best[3]) if best and len(best) > 1 else None
SHIFT = (0., .06, -.06, .12, -.12, .18, .24, -.24, .3, .4, .5, .65, .8, 1., 1.2, 1.5, 1.8, 2.1)
def edge_at(L, s): return min(L.edges, key=lambda e: 0 if L.edges[e][0] <= s <= L.edges[e][1] else min(abs(L.edges[e][0]-s), abs(L.edges[e][1]-s)))
def stub(F, sys_, tag, z, pl, slot, frm, w, h=None, top=TOP, lift=(0., .1, .2, -.1, .3), half=None, end=WALL):
    """the best way from the lane into a room: tries the slot, its mirror place and places beside it. frm(line, edge, s) -> (u, z of the upper face of the strand, u of the upright or None) or None; z None: straight through the wall beside the lane"""
    L, s0, sg = pl; best = None; lo, hi = L.nodes[0][0], L.nodes[-1][0]; X = [s for s, c in ((s, nodes(z).get(p)) for s, p in L.nodes) if c is not None and L.i in c.s]; flat = bool(h) and w > h
    fs = frm if isinstance(frm, (list, tuple)) else [frm]; mk = lambda P, W_, H_: R.run(sys_, tag, P, w=W_, h=H_) if h else R.run(sys_, tag, P, dia=W_)
    for i, fr in enumerate(fs):
        for m in ((1, -1) if slot else (1,)):
            for k, dx in enumerate(SHIFT):
                for q in ((1,) if slot or not dx else (1, -1)):
                    sl = s0+m*(slot+dx)*q
                    if half and abs(sl-s0) > half: continue
                    for lf in lift:
                        su = sl+m*lf*q; c0 = .12*i+.25*(m < 0)+.015*k+.05*abs(lf)+.3*any(abs(su-x) < 1.42 for x in X)
                        if not lo-.9 < su < hi+.9 or best and c0 >= best[0]: continue
                        f = fr(L, edge_at(L, su), su, sg)
                        if f is None: continue
                        u, zf, side, *ex_ = f
                        if zf > top-(h or w)/2+.002: rs = [mk([pt(L, su, u+(1 if sg > 0 else -1)*(ex_[1]/2 if ex_ else .05), z+top), pt(L, su, sg*end, z+top)], w, h)]      # at a crossing the strand is in the top layer already
                        elif side == 'through':                                                      # sideways at the height of the lane
                            if lf: continue
                            rs = [mk([pt(L, su, u, z+zf), pt(L, su, sg*end, z+zf)], w, h)]
                        else:
                            y = side if side is not None else u; rs = [mk([pt(L, su, u, z+zf-.04), pt(L, su, y, z+zf-.04)], w, h)] if side is not None else []; zt = z+top; al = abs(L.d[1]) > .7; W_, H_ = ((h, w) if al else (w, h)) if flat else (w, h)
                            rs.append(mk([pt(L, su, y, z+zf-(.04 if side is not None else 0)), pt(L, su, y, zt)], W_, H_)); rs.append(mk(([pt(L, su, y, zt)] if lf else [])+[pt(L, sl, y, zt), pt(L, sl, sg*end, zt)], w, h))
                        if ex_ and abs(ex_[0]-su) > .02: rs.insert(0, mk([pt(L, ex_[0], u, z+zf-ex_[2]), pt(L, su, u, z+zf-ex_[2])], w, h))
                        c = c0
                        for r in rs:
                            c += 20*F.hit(r, ((best[0] if best else 99.)-c)/20)
                            if best and c >= best[0]: break
                        if best is None or c < best[0]: best = (c, rs)
    if best: [F.add(r) for r in best[1]]; return best[1]
def lane(z, k):
    """where a strand lies beside a place in the corridor: function for stub()"""
    def f(L, e, s, sg=0):
        E = [q for q in L.edges if q in strands(z)[k].edges]
        if not E: return None
        gap = lambda q: max(L.edges[q][0]-s, s-L.edges[q][1], 0.); e = min(E, key=gap); g = gap(e)
        if g > 4.: return None
        a, b = L.edges[e]; s1 = min(max(s, a), b); u, zz = level(z, L, k, s1); w, h = strands(z)[k].edges[e]; return u, zz+h/2, None, s1, w, h/2
    return f
def datas(z, d):
    """ways of a data cable out of the lane: up between the ladders, straight through the wall on the side of the lane, up beside the wall"""
    D_ = lane(z, ('dat', '')); hw = lambda e: (strands(z)['dat', ''].edges.get(e) or (.30, 0))[0]/2+.002
    def gap(L, e, s, sg):
        f = D_(L, e, s); u, w = middle(z, e); return f and w > d+.008 and (u, f[1], None, *f[3:]) or None
    def straight(L, e, s, sg):
        f = D_(L, e, s); return f and sg > 0 and (f[0]+hw(e), f[1]-.04, 'through', *f[3:5], 0.) or None
    def wall(L, e, s, sg):
        f = D_(L, e, s); return f and (f[0]+hw(e), f[1], 1.36, *f[3:]) or None
    return [gap, straight, wall]
def first(*fs): return lambda L, e, s, sg=0: next((v for f in fs for v in [f(L, e, s, sg)] if v), None)
def power_rooms(z):
    """{room: {side}} fed from the ladders; {room} fed straight from a closet or board next door"""
    import elec_model as EM; M = EM.model(); on = collections.defaultdict(set); near = {}
    for p in M['Q'].values():
        if EM.Z(p.room) != z: continue
        sd = p.get('tray') or (p.side if p.side in ('A', 'B') else 'A'); sd = sd if isinstance(sd, str) and sd in 'AB' else 'A'
        for c in p.circuits:
            if c.sub or c.get('tap'): continue
            for l in c.loads:
                if l.room and l.room != p.room and EM.Z(l.room) == z:
                    if p.get('loc') and EM.next_door(p.room, l.room): near.setdefault(l.room, p.room)
                    else: on[l.room].add(sd)
    return on, near
def spine_b(base=()):
    """13.8 kV cables that leave the corridors, and the four feeders of the generators from the reactor hall. B: down the aft riser to deck 23, over the cross corridor, under the corridor floor through the jump drive hall, along the inner wall of the port cargo bays under their gallery in a duct with 2 h lining, and through the wall behind the cross corridor at y 160. A: from the floor of its switchgear room down a shaft of its own to the starboard way of deck 23. The aft tie goes through the wall between the two switchgear rooms"""
    import elec_model as EM, elec_tube as ET; x = EM.SPINE_X; t = 'MV-23-B/spine'; s = '13.8 kV B'; rx, ry = EM.riser_spot('R', 'duct', .16); b = ET.AFT; y1 = EM.SPINE_Y; o = []
    o += [R.run(s, 'MV-RR-B', [(rx, ry, 68+T_MV), (rx, ry, T_MV)], w=.1, h=.1), R.run(s, t, [(rx, ry, T_MV), (rx, b, T_MV), (x, b, T_MV), (x, b, 2.0)], w=.14, h=.06), R.run(s, t, [(x, b, 2.0), *ET.way_b(x, ET.MV_X, EM.BAY_Z, EM.BAY_Y[0])[::-1], *[(u, EM.BAY_Y[i]+v, EM.BAY_Z) for u, i, v in ((x, 0, 2.), (-2.95, 0, 2.), (-2.95, 1, -2.), (x, 1, -2.))], (x, EM.BAY_Y[1], EM.BAY_Z), (x, EM.BAY_Y[1], 2.0), (x, y1, 2.0)], w=.2, h=.2), R.run(s, t, [(x, y1, 2.0), (x, y1, T_MV), (x, 160.-.99, T_MV)], w=.14, h=.06)]
    ax, ay = EM.SHAFT_A; o += [R.run('13.8 kV A', 'MV-RA-A', [(ax, ay, 68.), (ax, ay, T_MV), (ax, -301.4, T_MV), (ax+.99, -301.4, T_MV)], w=.1, h=.1)]
    a, b_ = (EM.room(EM.MSG[q]).fp.centroid for q in 'AB'); o += [R.run('13.8 kV A', 'MV-06-TIE', [(.9, a.y, 68+3.3), (-.9, b_.y, 68+3.3)], w=.14, h=.06)]
    import elec_cells as CE, elec_balance; import elec_devices as DV; return o+DV.runs([*base, *o])+elec_balance.runs()+CE.runs()      # the four feeders of the generator cells
def clashes(rs, only=None):
    """[(depth, run i, piece i, run j, piece j, overlap)] of the runs of one deck"""
    G = [(i, n, *q) for i, r in enumerate(rs) for n, q in enumerate(shapes(r))]
    if not G: return []
    T = STRtree([q[2] for q in G]); A, B_ = T.query([q[2] for q in G], predicate='intersects'); o = []
    for a, b in zip(A, B_):
        p, q = G[a], G[b]
        if a >= b or rs[p[0]]['sys'] == rs[q[0]]['sys'] or rs[p[0]]['tag'] == rs[q[0]]['tag']: continue
        dz = min(p[4], q[4])-max(p[3], q[3])
        if dz > .009:
            d = min(dz, _dep(p[2], q[2]))
            if d > .009: o.append((d, p[0], p[1], q[0], q[1], p[2].intersection(q[2])))
    return sorted(o, key=lambda q: -q[0])
def untangle(z, rs):
    """where two strands still meet at a turn, one of them steps down or up over a short length, if that is free"""
    rs = [dict(r) for r in rs]; bad = set()
    for _ in range(60):
        C = [c for c in clashes(rs) if (rs[c[1]]['tag'], rs[c[3]]['tag'], round(c[5].centroid.x, 1)) not in bad]
        if not C: break
        d, i, n, j, m, g = C[0]; done = None
        for k, s in ((i, n), (j, m)):
            r = rs[k]; a, b = np.array(r['pts'][s]), np.array(r['pts'][s+1]); L_ = math.dist(a[:2], b[:2]); h = r.get('h', r.get('d')); w = r.get('w', r.get('d'))
            if L_ < .3 or r['sys'][:6] == 'busway': continue
            u = (b-a)[:2]/L_; c = np.array(g.exterior.coords if g.geom_type == 'Polygon' else g.envelope.exterior.coords); t = (c-a[:2])@u; own = [q for v, q in enumerate(rs) if v != k and q['sys'] != r['sys'] and q['tag'] != r['tag']]; F = Field_z(z, 'M', own); h0 = F.hit(r)
            for ex in (.05, .15, .3):
                t0, t1 = max(0., t.min()-ex), min(L_, t.max()+ex)
                for dz in (-.10, .10, -.14, .14, -.19, .19, -.25, .25):
                    zz = a[2]+dz
                    if not 2.80+h/2 <= zz-z <= 3.695-h/2: continue
                    pt_ = lambda q, v: [round(a[0]+u[0]*q, 3), round(a[1]+u[1]*q, 3), round(v, 3)]; new = {**r, 'pts': r['pts'][:s+1]+[pt_(t0, a[2]), pt_(t0, zz), pt_(t1, zz), pt_(t1, a[2])]+r['pts'][s+1:]}; q = F.hit(new)
                    if q < h0-.6*d and (done is None or q < done[0]-.005): done = (q, k, new)
        if done: rs[done[1]] = done[2]
        else: bad.add((rs[i]['tag'], rs[j]['tag'], round(g.centroid.x, 1)))
    return rs
@functools.lru_cache(None)
def everything():
    """({deck: [runs of E along corridors]}, ladders of T)"""
    m = {z: untangle(z, mains(z)) for z in sorted(DK, reverse=True)}; return {z: [r for r in q if r['sys'] != 'data ladder'] for z, q in m.items()}, {z: [r for r in q if r['sys'] == 'data ladder'] for z, q in m.items()}
HAND = {'CD-24ES05-A': [(85.625, 272.454, -.688), (85.625, 272.454, -.353), (86.325, 272.701, -.353)]}      # 0.3 m further than the slot, clear of the supply duct of 24ES05 and past the conduit of side B
def power():
    """all level runs of set E"""
    import elec_model as EM; M = EM.model(); E, T = everything(); out = []; Q = M['Q']; bad = []
    for z in sorted(DK, reverse=True):
        if not strands(z): continue
        S = strands(z); rs = {r.id: r for r in DK[z].rooms}; own = E[z]+T[z]; F = Field_z(z, 'MPF', own); O = []; put = lambda r, what: O.extend(r) if r else bad.append((DK[z].no, what)); F2 = Field_z(z, 'SMPF', own)          # with the steel, for what is too large for a hole in a web
        el = collections.defaultdict(set); [el[p.room].add(p.side) for p in Q.values() if p.z == z and not p.get('loc') and p.room in rs and p.kind == 'HB']
        def go(rid, pl, k, sys_, tag, slot, w, h, top, half=None, end=WALL): r = pl and stub(F2, sys_, tag, z, pl, slot, lane(z, k), w, h, top, lift=(0.,), half=half, end=end); put(r, tag); r and [F.add(q) for q in r]
        for t, w in M['W'].items():                                                                  # riser busways: from the substation into the corridor, from the corridor into the riser
            k = ('bus', t)
            if w.base == z and k in S: wd = max(q[0] for q in S[k].edges.values()); go(t, place(EM.room(EM.SUB[t[3]][t[-1]])), k, 'busway '+t[-1], t+'/in', .75, wd, .10, T_BUS); rr = near_riser(z, EM.RISER['R'] if t[3] == 'R' else EM.RISER['A'] if t[3] == 'U' or t[-1] == 'A' else EM.RISER['B']); go(t, rr and place(rr), k, 'busway '+t[-1], t+'/out', .75, wd, .10, T_BUS)
        for b in M['BD'].values():
            if b.z == z: k = ('bus', b.tag); go(b.tag, place(EM.room(Q[b.board].room)), k, 'busway '+b.side, b.tag+'/in', 1.0, b.w/1000, .10, T_BUS); u = M['DF'][b.board].uss; rr = None if b.own_deck else near_riser(z, riser_point(u[4], u[-1], z)); rr and go(b.tag, place(rr), k, 'busway '+b.side, b.tag+'/out', 1.0, b.w/1000, .10, T_BUS)
        for w in M['CW'].values():
            if w.z == z: k = ('bus', w.tag); go(w.tag, place(EM.room(M['S'][w.uss].room)), k, 'busway '+w.side, w.tag+'/in', 1.0, .165, .10, T_BUS)
        mvr = [(r_, s) for d in (EM.MSG, EM.TSG) for s, r_ in d.items() if r_ != EM.MSG['A']]+[(EM.SUB[g][s], s) for g in EM.SUB for s in 'AB' if EM.SUB[g][s] != EM.MSG['A']]+[(r_, s) for s, r_ in EM.EPU.items()]
        for rid, s in dict.fromkeys(mvr):
            if rid in rs and ('mv', s) in S: go(rid, place(rs[rid]), ('mv', s), '13.8 kV '+s, f'MV-{rid}', 1.3, .14, .06, T_MV)
        for rid, sd in el.items():                                                                  # ladders into the electrical rooms
            for s in sorted(x for x in 'AB' if any(x in y for y in sd)):
                if ('lad', s) in S: go(rid, place(rs[rid]), ('lad', s), 'cable ladder '+s, f'CL-{rid}-{s}', -1.25 if s == 'A' else -1.45, .14, .075, T_LAD)
        for q in M['LC']:
            if q.z != z: continue
            pl = place(rs[q.room], q.at)
            for i, s in enumerate(q.side): bk = [('bus', b.tag) for b in M['BD'].values() if b.z == z and b.side == s and ('bus', b.tag) in S]; put(stub(F, 'conduit '+s, f'{q.tag}-{s}', z, pl, 0., first(*[lane(z, k) for k in bk], lane(z, ('lad', s))), .063, half=.85) if pl else None, q.tag)
            if q.typ == 'U': pass
        on, near = power_rooms(z)
        for rid in sorted(set(on)|set(near)):
            r = rs.get(rid)
            if r is None or rid in el and rid not in on: continue
            pl = place(r)
            if pl is None: bad.append((DK[z].no, rid)); continue
            for s in sorted(on.get(rid, ())): put(stub(F, 'conduit '+s, f'CD-{rid}-{s}', z, pl, B.SLOT['power '+s.lower()], first(lane(z, ('lad', s)), lane(z, ('lad', 'BA'['AB'.index(s)]))), .063), rid)
            if rid in near and rid not in on:
                a = place(rs[near[rid]])
                if a and a[0].i == pl[0].i and a[2] != pl[2]: put(stub(F, 'conduit C', f'CD-{rid}-C', z, pl, B.SLOT['power a'], lambda L, e, s, sg, g=pl[2]: (-g*WALL, 3.60, None), .05, lift=(0.,)), rid)
        out += [{**q, 'pts': HAND.get(q['tag'], q['pts'])} for q in EW.refine(z, E[z]+O, others(z)+[q for q in T[z]])]
    return out, bad
def others(z, sets='SMPF'):
    """runs of the other sets over the ceilings of a deck; steel is marked: its webs have holes for pipes and conduits"""
    o = []
    for k in sets:
        level_runs(k); o += [{**r, 'steel': k == 'S'} for a, b, r in _FZ[k] if b > z+2.6 and a < z+3.85]
    return o
def riser_point(g, s, z=0):
    import elec_model as EM; q = EM.RISER; return q['R'] if g == 'R' else q['C'] if z < -40 else q['A'] if g == 'U' or s == 'A' else q['B']
def near_riser(z, p):
    q = [r for r in DK[z].rooms if r.type in ('Power riser', 'Aft riser') and r.fp.distance(Point(p)) < 2.5]; return min(q, key=lambda r: r.fp.distance(Point(p))) if q else None
_FZ = {}
def level_runs(k):
    """routes of a set with their lowest and highest point"""
    f = f'{HERE}/routes/{k}.json'
    if k not in _FZ: _FZ[k] = [(min(p[2] for p in r['pts']), max(p[2] for p in r['pts']), r) for r in (json.load(open(f)) if os.path.exists(f) else [])]
    return _FZ[k]
def Field_z(z, sets, own):
    F = Field.__new__(Field); F.G, F.a, F.b, F.late = [], [], [], []
    for k in sets:
        level_runs(k)
        [F._add(r) for a, b, r in _FZ[k] if b > z+2.6 and a < z+4]
    [F._add(r) for r in own]; F.T = STRtree(F.G); return F
def data():
    """all level runs of set T"""
    import telecom_model as TM; M = TM.model(); E, T = everything(); out = []; bad = []; site = {t: s.room for t, s in M['S'].items() if s.get('room')}
    for z in sorted(DK, reverse=True):
        if not T[z]: continue
        S = strands(z); rs = {r.id: r for r in DK[z].rooms}; F = Field_z(z, 'MPFE', T[z]); O = []
        ln = {}
        for q in M['dev']:
            if q.z == z and q.room in rs and q.kind not in ('sp', 'phone') and site.get(q.get('site')) != q.room: ln[q.room] = ln.get(q.room, 0)+q.get('ports', 1)
        for t, s in M['S'].items():
            if s.get('room') in rs: pl = place(rs[s.room]); r = pl and stub(F, 'data ladder', f'DT-{s.room}', z, pl, 1.15 if s.kind == 'TR' else .82, datas(z, .30 if s.kind == 'TR' else .10)[1:], .30 if s.kind == 'TR' else .10, .08, T_LAD, lift=(0.,)); O.extend(r) if r else bad.append((DK[z].no, t))
        for rid, n in sorted(ln.items()):
            pl = place(rs[rid]); r = pl and stub(F, 'data cables', f'DC-{rid}', z, pl, B.SLOT['data'], datas(z, .063 if n <= 24 else .09), .063 if n <= 24 else .09); O.extend(r) if r else bad.append((DK[z].no, rid))
        out += EW.refine(z, T[z]+O, others(z, 'SMPFE'))
    return out, bad
