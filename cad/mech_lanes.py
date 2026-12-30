"""3D routes of M in the layers of COORDINATION.md (basis.LAYER, SHOE, SLOT).   layout(D) = side and place of return and exhaust in every corridor; runs(D) = everything for cad/routes/M.json
A corridor is handled as one line with s along it; where it bends a little (up to 10 degrees) the line has a corner there and everything follows it. s runs along it (positive to starboard or to the bow) and u across it (positive as in route.py).
  supply main 3.28 to 3.58: at most .45 to the side where a return or exhaust branch goes up; 3.28 to 3.50 where a busway of another corridor crosses
  return and exhaust mains 3.06 to 3.26. A branch goes up in the shoe .47 to .65 and leaves at 3.43 to 3.58, the layer for ducts inside rooms. A branch to the side of the other duct passes under it at 2.84 to 3.04
  chilled and heating water in the lane u -1.28 to -.90, outside to inside: heating return, heating flow, chilled return, chilled flow. Where they do not fit side by side the chilled flow runs under the return main
  at a crossing all four pass under the return mains, along the ship at 2.98, across it at 2.855. Pipes over 110 mm outside are split into two to four DN80 there"""
import math, json, os, collections, numpy as np, networkx as nx, basis as B, route as R, mech_model as MM, mech_plant as MP, mech_rooms as MR, mech_clear as CL, mech_keep as KP
from shapely.geometry import LineString, Point, Polygon, box; from shapely.strtree import STRtree; from sheet import DK, HERE
S0, S1 = B.LAYER['supply']; R0, R1 = B.LAYER['ret']; D0, D1 = B.LAYER['duct']; TOP = sum(B.LAYER['top'])/2; SH0, SH1 = B.SHOE; SHM = (SH0+SH1)/2
FLAT = 3.50; JUMP = (2.84, 3.04); T_IN = MM.INS_S; LANE0 = -1.28; INNER = -.88; JUMP2 = (2.925, 3.04); STRIP = -.79; UND = -.32; TUBE = .109; ZONE = 1.45
HALF = lambda d: 2.98 if abs(d[1]) > abs(d[0]) else 2.855
SL = B.SLOT; COLS = ('heating water return', 'heating water flow', 'chilled water return', 'chilled water flow'); SLOT_ = dict(zip(COLS, (SL['hhw return'], SL['hhw flow'], SL['chw return'], SL['chw flow'])))
def plus(d): return d if d[0]+.577*d[1] > 0 else -d
def ins_h(n): return .02
def out_c(n): return MM.PIPE_OD[n]+2*MP.ins_c(n)
def out_h(n): return MM.PIPE_OD[n]+2*ins_h(n)
def corners(path, n):
    """the corridor line through its nodes: only the corners that are more than 6 mm off a straight line count (nodes are rounded to a centimetre)"""
    keep = [0, len(path)-1]; todo = [(0, len(path)-1)]
    while todo:
        a, b = todo.pop(); A, B_ = np.array(path[a]), np.array(path[b]); v = (B_-A)/np.linalg.norm(B_-A); off = [abs(v[0]*(p[1]-A[1])-v[1]*(p[0]-A[0])) for p in path[a+1:b]]
        if off and max(off) > .006: m = a+1+int(np.argmax(off)); keep.append(m); todo += [(a, m), (m, b)]
    P = [np.array(path[i], float) for i in sorted(keep)]; V = [(q-p)/np.linalg.norm(q-p) for p, q in zip(P, P[1:])]; N = [np.array((v[1], -v[0])) for v in V]; N = N if np.dot(N[0], n) > 0 else [-w for w in N]
    return dict(P=P, V=V, N=N, K=[0., *np.cumsum([math.dist(p, q) for p, q in zip(P, P[1:])]).tolist()], C=[(a+b)/(1+float(np.dot(a, b))) for a, b in zip(N, N[1:])])
def along(L, p):
    """s of the place on the line nearest to a point; beyond the ends the line goes straight on"""
    best = None
    for i, v in enumerate(L.V):
        l = L.K[i+1]-L.K[i]; s = float(np.dot(np.subtract(p, L.P[i]), v)); s = max(s, 0.) if i else s; s = min(s, l) if i < len(L.V)-1 else s; q = math.dist(p, L.P[i]+v*s)
        if best is None or q < best[0]-1e-9: best = (q, L.K[i]+s)
    return best[1]
def piece(L, s): return min(max(int(np.searchsorted(L.K, s, 'right'))-1, 0), len(L.V)-1)
def straights(z):
    """corridors as lines with small corners: [dict(o=origin, d=direction, n=u direction, nodes=[(s, node)], edges={frozenset: (s0, s1)})] and where each edge belongs"""
    g = R.net(z); seen = set(); out = []; where = {}
    def vec(a, b): v = np.subtract(b, a); return v/np.linalg.norm(v)
    for a, b in sorted(g.edges):
        k = frozenset((a, b))
        if k in seen: continue
        path = [a, b]; seen.add(k)
        for _ in range(2):
            while True:
                p, q = path[-2], path[-1]; v = vec(p, q); c = [m for m in g[q] if frozenset((q, m)) not in seen and m != p and (np.dot(vec(q, m), v) > .985 or g.degree(q) == 2 and np.dot(vec(q, m), v) > .7 and np.dot(R.u_side(p, q), R.u_side(q, m)) > 0)]     # a corner of up to 45 degrees where nothing else meets stays one corridor
                if not c: break
                m = max(c, key=lambda m: np.dot(vec(q, m), v)); seen.add(frozenset((q, m))); path.append(m)
            path.reverse()
        d = plus(vec(path[0], path[-1])); path = path if np.dot(np.subtract(path[-1], path[0]), d) > 0 else path[::-1]; L = N_(z=z, d=d, n=R.u_side(path[0], path[-1]), nodes=[], edges={}, **corners(path, R.u_side(path[0], path[1]))); L.nodes = [(along(L, p), p) for p in path]; i = len(out); out.append(L)
        for (s, p), (t, q) in zip(L.nodes, L.nodes[1:]): L.edges[frozenset((p, q))] = (s, t); where[frozenset((p, q))] = i
    at = collections.defaultdict(list)
    for i, L in enumerate(out):
        for s, p in L.nodes: at[p].append((i, s))
    def strip(L, s, u0, u1, w=9.): a, b = max(0., s-w), min(L.K[-1], s+w); q = [a, *[k for k in L.K[1:-1] if a+1e-3 < k < b-1e-3], b]; return Polygon([pt(L, v, u0) for v in q]+[pt(L, v, u1) for v in q[::-1]]).buffer(0)
    def zone(L, s, p, js):
        """how far the pipes must stay down before and after a crossing: until their strip has left the ducts and the wet lane of the other corridor; longer where it is skew"""
        lo, hi = -ZONE, ZONE; me = strip(L, s, -1.31, .62)
        for j in js:
            x = me.intersection(strip(out[j], next(v for i, v in at[p] if i == j), -1.31, .70)); g = min(getattr(x, 'geoms', [x]), key=lambda q: q.distance(Point(p)), default=None)
            if g is not None and g.geom_type == 'Polygon' and not g.is_empty: v = [along(L, c)-s for c in g.exterior.coords]; lo, hi = min(lo, min(v)-.12), max(hi, max(v)+.12)
        return max(lo, -8.), min(hi, 8.)
    for L in out: L.cross = [(s, js, zone(L, s, p, js)) for s, p in L.nodes for js in [[j for j, _ in at[p] if out[j] is not L]] if js]; L.half = {}
    for p, v in at.items():                                                     # upper or lower half of the crossing layer: by direction, and never the same for two corridors that meet
        o = [[i, s, HALF(out[i].V[piece(out[i], s)])] for i, s in v]
        if len(o) == 2 and o[0][2] == o[1][2]: k = min((0, 1), key=lambda k: (abs(out[o[k][0]].V[piece(out[o[k][0]], o[k][1])][1])*(1 if o[0][2] > 2.9 else -1), k)); o[k][2] = 2.855 if o[k][2] > 2.9 else 2.98
        for i, s, h in o: out[i].half[round(s, 3)] = h
    return out, where
class N_(dict): __getattr__ = dict.__getitem__; __setattr__ = dict.__setitem__
def pt(L, s, u, z=None):
    i = piece(L, s); c = next((j for j in (i, i+1) if 0 < j < len(L.V) and abs(L.K[j]-s) < 1e-4), None); p = L.P[i]+L.V[i]*(s-L.K[i])+L.N[i]*u if c is None else L.P[c]+L.C[c-1]*u; return (float(p[0]), float(p[1])) if z is None else (float(p[0]), float(p[1]), z)
def side_of(L, r_n, s=0.): return 1 if np.dot(L.N[piece(L, s)], r_n) > 0 else -1
def network(D):
    """mains, branches and pipes of every deck sorted onto the straight corridors; decides on which side the exhaust runs"""
    if hasattr(D, 'lanes'): return D.lanes
    D.lanes = {}
    for z in sorted(DK, reverse=True):
        S, where = straights(z)
        for L in S: L.duct = []; L.br = []; L.pipe = []; L.root = []; L.tie = []
        tap = R.net(z).graph['tap']; node = {}
        for i, L in enumerate(S):
            for s, p in L.nodes: node.setdefault(p, []).append((i, s))
        for e in D.edges:
            if e.z == z: k = frozenset((e.a, e.b)); i = where.get(k); i is not None and S[i].duct.append((*S[i].edges[k], e))
        for t in D.ties:
            if t.z == z: k = frozenset((t.a, t.b)); i = where.get(k); i is not None and S[i].tie.append((*S[i].edges[k], t))
        for (zz, part), H in D.hyd.items():
            if zz != z: continue
            for (a, b), e in H.edges.items(): i = where.get(frozenset((a, b))); i is not None and S[i].pipe.append((*S[i].edges[frozenset((a, b))], e))
        for r in DK[z].rooms:
            l = D.lay.get(r.id)
            if l is None or r.id not in tap: continue
            t, p, n, a, y0 = MR.frame(r); c = [(i, s) for i, s in node.get(tap[r.id], []) if abs(np.dot(S[i].N[piece(S[i], s)], n)) > .8] or [(i, along(S[i], p)) for i, _ in node.get(tap[r.id], [])]
            if not c: continue
            i, s = c[0]; L = S[i]; s = along(L, p); L.br.append(N_(id=r.id, s=s, side=side_of(L, n, s), n=n, reach=abs(float(np.dot(np.subtract(p, pt(L, s, 0.)), n))), y0=y0, lay=l, room=r))
            if r.type in RISER_ROOM and len(l['ducts']) > 1:                    # behind this wall stand the risers: the grilles share the wall side by side
                d_ = sorted(l['ducts'], key=lambda q: q[5]); W_ = sum(q[3] for q in d_)+.10*(len(d_)-1)
                if any(b[5]-b[3]/2 < a[5]+a[3]/2+.03 for a, b in zip(d_, d_[1:])):
                    v = -W_/2; o_ = []
                    for q in d_: o_.append((*q[:5], round(v+q[3]/2, 3), *q[6:])); v += q[3]+.10
                    l['ducts'] = o_
        for u in D.units:
            if u.z != z or not u.get('outs'): continue
            for n_ in u.outs:
                for i, s in node.get(tuple(n_), []):
                    q = D.byid[u.room]; v = next((v for v in u.get('via', []) if math.dist(v[1][0], n_) < 3. or tuple(v[2]) == tuple(n_)), None); w = np.subtract(q.fp.exterior.interpolate(q.fp.exterior.project(Point(n_))).coords[0] if v is None else v[1][1], n_); w = w/max(np.linalg.norm(w), 1e-6)
                    if abs(np.dot(w, S[i].N[piece(S[i], s)])) < .7: continue
                    E = [e for e in D.edges if e.z == z and e.unit == u.tag and tuple(e.a) == tuple(n_)]
                    if E: S[i].root.append(N_(s=s, side=side_of(S[i], w, s), u=u, via=v, qs=sum(e.qs for e in E), qr=sum(e.qr for e in E), qe=sum(e.qe for e in E), reach=1.30))
                    break
        for L in S:                                                             # side of the exhaust: the one with the fewest branches that must pass under the other duct
            f = lambda sg: sum(len([1 for q in b.lay['ducts'] if q[0] == 'e']) for b in L.br if b.side == -sg)+sum(len([1 for q in b.lay['ducts'] if q[0] == 'r']) for b in L.br if b.side == sg); fr = lambda sg: sum(4*(q.side == -sg)*(q.qe > 1)+4*(q.side == sg)*(q.qr > 1) for q in L.root); L.es = min((1, -1), key=lambda sg: f(sg)+fr(sg)); L.jumps = f(L.es)
            for s0, s1, e in L.duct: a = place(e, L.es, .65, .65); e.rc, e.ec = a['r'] and sum(a['r'])/2, a['e'] and sum(a['e'])/2
            big = any(e.sc and MP.used(e.sc, e.sh) > MP.LANE_PIPE+.002 for _, _, e in L.pipe)
            top = lambda k: max((e[k] for _, _, e in L.pipe if e[k]), key=lambda v: MM.PIPE_OD[v[0]], default=None); mh, mc = top('sh'), top('sc'); fit = big or MP.used(mc, mh) <= MP.LANE_PIPE+.002
            nar = min((w for p, w, c in DK[z].paths if min(abs(np.dot(np.subtract(q, p_), v_)) for q, p_, v_ in [(pt(L, L.K[-1]/2, 0.), a, (-(b[1]-a[1])/max(math.dist(a, b), 1e-9), (b[0]-a[0])/max(math.dist(a, b), 1e-9))) for a, b in zip(p, p[1:])]) < .3 and LineString(p).distance(Point(pt(L, L.K[-1]/2, 0.))) < .3), default=2.6)
            for _, _, e in L.pipe: e.dx = max(0., 1.30-nar/2); e.under = big; e.room = (mh, mc); e.split = not fit                      # every pipe keeps its place along the whole corridor, also where it gets smaller
            if not fit and any(a0 < b1-.05 and b0 < a1-.05 and e.sh and q.sc and (c := cols(e)[COLS[1]])[0]+c[2]/2 > (k := cols(q)[COLS[2]])[0]-k[2]/2+.008 for a0, a1, e in L.pipe for b0, b1, q in L.pipe):
                for _, _, e in L.pipe: e.room = None
        for L in S:
            for q in L.root: q.at = root_place(D, L, q, S)
        for L in S: tune(D, S, L)
        D.lanes[z] = S
    return D.lanes
def tune(D, S, L):
    """moves return and exhaust branches that pass under the other main along the wall of their room, out of the square of a crossing and past the branches of the room on the other side"""
    sq = [s for s, js, _ in L.cross if any(S[j].duct or S[j].pipe or S[j].tie for j in js)]; J = []; bus = [v for s0, s1, e in L.duct for v in bus_marks(L, L.z, s0, s1, e.s[0]/2)]
    rt = {sd: [(q.s+q.at[0]+x-h, q.s+q.at[0]+x+h) for q in L.root if q.side == sd for x, h in [(.78*q.at[1], root_w('s', q.qs)/2), (-.78*q.at[1], root_w('r', q.qr)/2)]+([(-(1.52+root_w('e', q.qe)/2)*q.at[1], root_w('e', q.qe)/2)] if q.qe > 1 else [])] for sd in (1, -1)}
    RO = [(LineString([pt(M, q.s+q.at[0]+x, q.side*.4), pt(M, q.s+q.at[0]+x, q.side*(q.reach+.7))]).buffer(h, cap_style=2), pt(M, q.s, 0.)) for M in S if M is not L for q in M.root if 'at' in q for x, h in [(.78*q.at[1], root_w('s', q.qs)/2), (-.78*q.at[1], root_w('r', q.qr)/2)]+([(-(1.52+root_w('e', q.qe)/2)*q.at[1], root_w('e', q.qe)/2)] if q.qe > 1 else [])]      # ducts of air units round the corner
    dz = [v for s, js, w in L.cross for v in ((s+w[0]-.46, s+w[0]+.04, .5, 4.), (s+w[0]+.04, s+w[1]-.04, 0., 1.), (s+w[1]-.04, s+w[1]+.46, .5, 4.)) if L.pipe and any(S[j].duct or S[j].pipe or S[j].tie for j in js)]      # here the pipes come down and move across, just where the branch would pass
    J += [(q.s+q.at[0]+x*q.at[1], h) for q in L.root for x, h, y in ((-.78, 1.4, q.side == L.es and q.qr > 1), (-1.82, .6, q.side != L.es and q.qe > 1)) if y]      # the air units pass under the other main too
    for b in sorted(L.br, key=lambda b: b.s):
        for i, q in enumerate(b.lay['ducts']):
            if q[0] == 's' and not (RO or any(min(b.s+q[5]+q[3]/2+.03, y) > max(b.s+q[5]-q[3]/2-.03, x) for x, y in rt[b.side])): continue      # supply branches move only for the ducts of an air unit
            w = q[3]; under = q[0] != 's' and (b.side == L.es) == (q[0] == 'r'); ot = [g for g, c in RO if math.dist(c, pt(L, b.s, 0.)) < 7.]; cost = lambda s, cl=2.: 12*sum(LineString([pt(L, s, b.side*SH0), pt(L, s, b.side*(b.reach+.5))]).buffer(w/2+.02, cap_style=2).intersection(g).area for g in ot)+under*sum(c0*(h > 0)+c1*h for x, y, c0, c1 in dz for h in [max(0., min(s+w/2+.06, y)-max(s-w/2-.06, x))])+8*sum(max(0., min(s+w/2+.03, y)-max(s-w/2-.03, x)) for x, y in rt[b.side])+under*(4*sum(max(0., .74+w/2-abs(s-c)) for c in sq)+4*sum(max(0., (w+x)/2+.05-abs(s-y)) for y, x in J))+6*sum(max(0., min(s+w/2+.03, y)-max(s-w/2-.03, x)) for x, y in bus)+(cl and cl*CL.hits(L.z, [(*pt(L, s, b.side*SH0), 3.505), (*pt(L, s, b.side*(b.reach+.4)), 3.505)], w, .14)); s = b.s+q[5]
            so = KP.branch(L, b, q, s, along, pt) if b.id in D.byid and not MR.beams(b.id) else None              # it stays where the other sets have seen it, if nothing of this set speaks against it
            pf = lambda s: CL.hits(L.z, [(*pt(L, s, b.side*SH0), 3.505), (*pt(L, s, b.side*(b.reach+.4)), 3.505)], w, .14, 'PF'); far = 5.; stay = so is not None and pf(so) == 0
            if so is not None and not stay and cost(so, 0) <= cost(s, 0)+.3: far = .6                            # a pipe of plumbing or fire rises here: a small step beside it
            if stay and abs(so-s) < .002: under and J.append((s, w)); continue
            if stay:
                t_, p, n, a, y0 = MR.frame(b.room); inn = b.room.fp.buffer(-.05); d = L.V[piece(L, b.s)]; v = so-s; x = q[5]+v; own = [(o[5], o[3]) for j, o in enumerate(b.lay['ducts']) if j != i]
                if not any(abs(x-o) < (w+k)/2+.02 for o, k in own) and all(inn.contains(Point(p+d*(x+k)+n*(y0+.3))) for k in (-w/2-.02, 0, w/2+.02)) and cost(so, 0) <= cost(s, 0)+.3:
                    b.lay['ducts'][i] = (*q[:5], round(x, 3), *q[6:]); A = b.lay['lines'].get(q[0]); D.kept = getattr(D, 'kept', 0)+1
                    if A and q[1] < len(A): g = A[q[1]]; b.lay['lines'][q[0]] = [*A[:q[1]], (g[0]+d*v, g[1]+d*v, g[2], g[3]+d*v), *A[q[1]+1:]]
                    under and J.append((so, w)); continue
            if so is not None and far < 1.: s0_ = so
            else: s0_ = s
            full_ = lambda s: cost(s)+(2.*pf(s) if so is not None else 0.)
            if full_(s) > .01 and not MR.beams(b.id) and b.id in D.byid:
                t_, p, n, a, y0 = MR.frame(b.room); inn = b.room.fp.buffer(-.05); d = L.V[piece(L, b.s)]; own = [(o[5], o[3]) for j, o in enumerate(b.lay['ducts']) if j != i]; best = (full_(s), 0.)
                for v in np.arange(-5., 5.01, .05):
                    x = q[5]+v
                    if any(abs(x-o) < (w+k)/2+.04 for o, k in own) or not all(inn.contains(Point(p+d*(x+k)+n*(y0+.3))) for k in (-w/2-.02, 0, w/2+.02)): continue
                    if abs(s+v-s0_) > far: continue
                    c = full_(s+v)+.02*abs(s+v-s0_)+.03
                    if c < best[0]-1e-6: best = (c, float(v))
                if best[1]:
                    v = best[1]; b.lay['ducts'][i] = (*q[:5], round(q[5]+v, 3), *q[6:]); s += v; D.moved = getattr(D, 'moved', 0)+1; A = b.lay['lines'].get(q[0])
                    if A and q[1] < len(A): g = A[q[1]]; b.lay['lines'][q[0]] = [*A[:q[1]], (g[0]+d*v, g[1]+d*v, g[2], g[3]+d*v), *A[q[1]+1:]]
            under and J.append((s, w))
def bulk_valves(D):
    """two motor valves on every pipe that passes a pressure bulkhead of decks 23 and 24: [(tag, deck, x, y, pipe, size, side)]"""
    o = []; n = collections.Counter()
    for z in (0, -4):
        S = network(D)[z]
        for L in S:
            for s0, s1, e in L.pipe:
                m = MM.bulk_cross(z, pt(L, s0, 0.), pt(L, s1, 0.))
                if not m: continue
                n[z] += 1
                for nm, u, sz in ((('CHWS', 0, e.sc), ('CHWR', 1, e.sc)) if e.sc else ())+((('HHWS', 2, e.sh), ('HHWR', 3, e.sh)) if e.sh else ()):
                    for i in (1, 2): o.append((f'BHV-{DK[z].no}-{n[z]}-{nm}{i}', DK[z].no, f'{m[0]:.1f}', f'{m[1]:.1f}', nm, sz[0], i))
    return o
def place(e, es, lp, lm):
    """u of return and exhaust between -lm and lp; narrower than the schedule only where they do not fit -> dict(r=(u0, u1), e=(u0, u1), k=part of the width)"""
    r, x = (e.r[0] if e.r else 0.), (e.e[0] if e.e else 0.); gap = .05 if r and x else 0.; T = r+x; av = lp+lm-gap; k = min(1., av/T) if T else 1.; r, x = r*k, x*k; m = (lp-lm)/2; T = r+x+gap; m = min(max(0., T/2-lm), lp-T/2) if T <= lp+lm else m
    if es > 0: R_ = (m-T/2, m-T/2+r); X_ = (m+T/2-x, m+T/2)
    else: X_ = (m-T/2, m-T/2+x); R_ = (m+T/2-r, m+T/2)
    return dict(r=R_ if r else None, e=X_ if x else None, k=k)
def bent(L, P):
    """a run [(s, u, z)] with the corners of the corridor put in"""
    o = P[:1]
    for a, b in zip(P, P[1:]): o += [(k, a[1]+(b[1]-a[1])*(k-a[0])/(b[0]-a[0]), a[2]) for k in sorted((k for k in L.K[1:-1] if min(a[0], b[0])+1e-4 < k < max(a[0], b[0])-1e-4), reverse=b[0] < a[0])]+[b]
    return o
def cut(s0, s1, marks):
    c = sorted({s0, s1, *[min(max(v, s0), s1) for m in marks for v in m[:2]]}); return [(a, b, [m[2:] for m in marks if m[0] < (a+b)/2 < m[1]]) for a, b in zip(c, c[1:]) if b-a > 1e-6]
def busways(z):
    f = f'{HERE}/routes/E.json'
    if z not in _BUS:
        _BUS.setdefault('all', [(p, q) for r in (json.load(open(f)) if os.path.exists(f) else []) if r['sys'].startswith('busway') for p, q in zip(r['pts'], r['pts'][1:]) if abs(p[2]-q[2]) < .05]); _BUS[z] = [LineString([p[:2], q[:2]]) for p, q in _BUS['all'] if z+3.5 < p[2] < z+3.72 and math.dist(p[:2], q[:2]) > .05]
    return _BUS[z]
_BUS = {}
TIE = N_(r=(.80, .195), e=(.25, .195))                                          # return and exhaust of a duct that joins two air units
SHAFT36 = (1.42, 252.22, 2.19, 253.19)                   # shaft from the room of the air unit on deck 35 to deck 36, 0.77 x 0.97 m: x0, y0, x1, y1
def drop36(D, add):
    """supply, return and exhaust for the bow of deck 36: from the air unit straight down through the slab, then under the ceiling of the room to the corridor of deck 36. The opening lies forward of the sprinkler line at y 252.15 and starboard of the one at x 1.38. Below: supply over the power ladders, return and exhaust between them and the data ladder"""
    q = D.drop36; a, b = -48, -52; x0, y0, x1, y1 = SHAFT36; ym = q.at[1]; xm = (x0+x1)/2; ys = y0+.03+.18; yr = y0+.03+.36+.04+.25; xe = x0+.03+.10; xr = x1-.03-.24
    L = next(L for L in D.lanes[b] if any(math.dist(p, q.at) < .01 and s not in (0, L.K[-1]) for s, p in L.nodes)); es = L.es*(1 if L.N[0][1] > 0 else -1); T_ = q.unit; yb = ym+.65+.12
    add('supply air', T_, [(3.2, ys, a+2.95), (xm, ys, a+2.95)], .36, .70); add('supply air', T_, [(xm, ys, a+2.95), (xm, ys, b+3.4525)], .70, .36); add('supply air', T_, [(xm, ys, b+3.4525), (xm, ym, b+3.4525)], 1.0, .265); add('supply air', T_, [(xm+.5, ym, b+3.4525), (q.at[0], ym, b+3.4525)], .69, .265)
    add('return air', T_, [(3.2, yr, a+2.90), (xr, yr, a+2.90)], .50, .30); add('return air', T_, [(xr, yr, a+2.90), (xr, yr, b+3.09)], .48, .50); add('return air', T_, [(xr, yr, b+3.09), (xr, ym+.31, b+3.09)], .70, .16); add('return air', T_, [(xr+.35, ym+.3, b+R1-.0975), (q.at[0], ym+.3, b+R1-.0975)], .59, .195)
    add('exhaust air', T_, [(3.2, yr, a+3.20), (xe, yr, a+3.20)], .50, .20); add('exhaust air', T_, [(xe, yr, a+3.20), (xe, yr, b+3.09)], .20, .50); xh = xr-.35-.05-.32; add('exhaust air', T_, [(xe, yr, b+3.09), (xh, yr, b+3.09)], .50, .16); add('exhaust air', T_, [(xh, yr, b+3.09), (xh, yb, b+3.09)], .64, .16); add('exhaust air', T_, [(xh, yb, b+3.09), (xh, yb-.13, b+2.96)], .64, .15); add('exhaust air', T_, [(xh, yb-.13, b+2.96), (xh, ym-.40, b+2.96)], .64, .15); add('exhaust air', T_, [(xh, ym-.40, b+2.96), (xh, ym-.40, b+R1)], .25, .25)
def corridors(z):
    """the corridors of a deck between their walls"""
    from shapely.ops import unary_union
    return unary_union([LineString([*p, p[0]] if c else p).buffer(w/2, cap_style=3, join_style=2) for p, w, c in DK[z].paths]).buffer(.02, join_style=2)
def wall_check(runs):
    """(m, tag, deck, x, y): the duct or pipe of a corridor that goes furthest into a wall, 0 if none does"""
    from shapely.prepared import prep
    C = {z: corridors(z) for z in DK if DK[z].paths}; P = {z: prep(c) for z, c in C.items()}; worst = (0., '', 0, 0., 0.); n = 0
    for r in runs:
        w = r.get('d') or r['w']
        for a, b in zip(r['pts'], r['pts'][1:]):
            if math.dist(a[:2], b[:2]) < .02: continue
            z = next(q for q in C if 2.7 < a[2]-q < 3.8); g = LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2); n += 1
            if P[z].covers(g): continue
            x = g.difference(C[z]); d = max(C[z].distance(Point(c)) for h in getattr(x, 'geoms', [x]) for c in h.exterior.coords)
            if d > worst[0]: worst = (d, r['tag'], DK[z].no, round(a[0], 1), round(a[1], 1))
    return (*worst, n)
def node_check(D): return max(math.dist(p, pt(L, s, 0.)) for S in network(D).values() for L in S for s, p in L.nodes), sum(len(L.nodes) for S in D.lanes.values() for L in S), sum(len(L.K) > 2 for S in D.lanes.values() for L in S)
def web_check(o):
    """holes of pipes in the webs of deep beams: [(room, beam, holes, least distance m, least distance to the end m, thickest m, tank room, in the middle half)]"""
    import framing; B_ = {}; H = collections.defaultdict(list)
    for r in (r for d in DK.values() for r in d.rooms):
        for l, hw in MR.beams(r.id): B_.setdefault(r.deck.z, []).append((l, r))
    T = {z: STRtree([l for l, _ in v]) for z, v in B_.items()}
    for r in o:
        d = r.get('d')
        if not d: continue
        for a, b in zip(r['pts'], r['pts'][1:]):
            z = next((q for q in B_ if 3.4 < a[2]-q < 3.75), None)
            if z is None or abs(a[2]-b[2]) > .01 or a[2]-z+d/2 < 3.53 or math.dist(a[:2], b[:2]) < .03: continue
            g = LineString([a[:2], b[:2]])
            for j in T[z].query(g, predicate='intersects'):
                l, rm = B_[z][j]; x = g.intersection(l)
                if x.geom_type == 'Point': H[(z, int(j))].append((l.project(x), d))
    out = []
    for (z, j), v in H.items(): l, rm = B_[z][j]; v.sort(); s = [q[0] for q in v]; out.append((rm.id, j, len(v), min((b-a for a, b in zip(s, s[1:])), default=9.), min(s[0], l.length-s[-1]), max(q[1] for q in v), framing.live(rm) >= 30. or rm.type in framing.TANKS, l.length*.25 <= s[0] and s[-1] <= l.length*.75))
    return out
def root_w(nm, fl):
    """outside width of a duct of an air unit in the duct layer"""
    if nm[0] == 'e': return min(.60, max(.15, fl/1000/7./.195))
    ins = 2*T_IN if nm[0] == 's' else 0.; return min(1.40, max(.15, fl/1000/7./(D1-D0-ins-.005)+ins))
def root_mains(L, s, ed):
    """u of return and exhaust in front of an air unit, of its own main and of a duct that ties it to the next unit"""
    e = ed(s); P = dict(place(e, L.es, .65, .65)) if e else dict(r=None, e=None)
    if any(a <= s <= b for a, b, _ in L.tie) and not any(a <= s <= b for a, b, _ in L.duct): P = place(TIE, L.es, .65, .65)      # only the tie passes here
    elif any(a-1.6 <= s <= b+1.6 for a, b, _ in L.tie): Q = place(TIE, L.es, .65, .65); P = {k: P.get(k) or Q[k] for k in 're'}
    return P
def root_shift(D, u, n):
    """how far the ducts of an air unit stand beside the node of its outlet, as a vector for the plans"""
    for L in network(D).get(u.z, ()):
        for q in L.root:
            if q.u is u and q.get('at') and math.dist(pt(L, q.s, 0.), n) < .1: return np.subtract(pt(L, q.s+q['at'][0], 0.), pt(L, q.s, 0.))
    return np.zeros(2)
def root_place(D, L, q, S=()):
    """(shift along the corridor, 1 or -1 with the exhaust on the other side) of the three ducts of an air unit, so that they miss the branches of rooms and stay in front of their own room"""
    fp = (D.byid[q.via[0]] if q.via and q.via[0] in D.byid else D.byid[q.u.room]).fp.buffer(.05); X = [(b.s+d[5]-d[3]/2, b.s+d[5]+d[3]/2) for b in L.br if b.side == q.side for d in b.lay['ducts']]; NB = [LineString([pt(M, b.s+d[5], b.side*.7), pt(M, b.s+d[5], b.side*(b.reach+.7))]).buffer(d[3]/2+.02, cap_style=2) for M in S if M is not L for b in M.br if math.dist(pt(M, b.s, 0.), pt(L, q.s, 0.)) < 6. for d in b.lay['ducts']]; jr, je = q.side == L.es and q.qr > 1, q.side != L.es and q.qe > 1; sq = [(s+w[0]-.45, s+w[1]+.45) for s, js, w in L.cross]; best = None
    for m in (1, -1):
        for c in np.arange(-2.4, 2.41, .1):
            ws, wr, we = (root_w(k, v)/2 for k, v in (('s', q.qs), ('r', q.qr), ('e', q.qe))); iv = [(c+m*.78-ws, c+m*.78+ws), (c-m*.78-wr, c-m*.78+wr)]+([(c-m*(1.52+we)-we, c-m*(1.52+we)+we)] if q.qe > 1 else []); out = sum(not fp.contains(Point(pt(L, q.s+v, q.side*(q.reach+.75)))) for w in iv for v in w)
            hit = sum(max(0., min(q.s+b, y+.03)-max(q.s+a, x-.03)) for a, b in iv for x, y in X)+.4*sum(LineString([pt(L, q.s+(a+b)/2, q.side*.4), pt(L, q.s+(a+b)/2, q.side*(q.reach+.6))]).buffer((b-a)/2, cap_style=2).intersection(g).area for a, b in iv for g in NB if NB); ov = sum(max(0., min(q.s+b, y)-max(q.s+a, x)) for a, b in ([iv[1]] if jr else [])+([iv[2]] if je else []) for x, y in sq); ca = sum(CL.hits(L.z, [(*pt(L, q.s+(a+b)/2, q.side*.45), 3.48), (*pt(L, q.s+(a+b)/2, q.side*(q.reach+.6)), 3.48)], b-a-.1, .20) for a, b in iv); v = 1.*ca+3.*out+4.*(ov > 0)+4.*ov+8.*(hit > 0)+6.*hit+abs(c)+.5*(m < 0)
            v -= 1e3*(out == 0 and KP.root(L, q, pt, c, m))                     # stays where the other sets have seen it
            if best is None or v < best[0]-1e-9: best = (v, (float(c), m))
    return best[1]
def bus_marks(L, z, s0, s1, half):
    """places (from, to) between s0 and s1 where the busway of another corridor passes over the supply main"""
    o = []
    for g in busways(z):
        x = LineString([pt(L, s0, 0), pt(L, s1, 0)]).buffer(half, cap_style=2).intersection(g)
        if not x.is_empty and abs(np.dot(np.subtract(g.coords[1], g.coords[0])/g.length, L.V[piece(L, (s0+s1)/2)])) < .7: v = along(L, x.centroid.coords[0]); o.append((v-.75, v+.75))
    return o
def runs(D):
    S_ = network(D); o = []; st = D.lane_stat = collections.Counter(); st['v'] = 0.; run = R.run
    def add(nm, tag, pts, w=None, h=None, dia=None, **q): o.append(run(nm, tag, pts, w, h, dia, **q))
    def up(L, nm, tag, s, u, za, zb, wu, ws):
        n = L.N[piece(L, s)]; x, y = (wu, ws) if abs(n[0]) > abs(n[1]) else (ws, wu)
        if min(map(abs, n)) > .02: add(nm, tag, [pt(L, s, u-wu/2, (za+zb)/2), pt(L, s, u+wu/2, (za+zb)/2)], ws, abs(zb-za), up=1); return     # in a skew corridor the box turns with it
        add(nm, tag, [pt(L, s, u, za), pt(L, s, u, zb)], x, y)
    def into(L, nm, t, s, sg, u0, end, reach, fl, z, w, h):
        """a branch from the corridor into the room, level at 3.43, flat (3.43 to 3.52) where it crosses under a deep beam"""
        c = u0
        for a, b in [(a+reach, b+reach) for a, b in fl]+[(end, end)]:
            a, b = max(a, u0), min(b, end); zc = z+MR.IN0+h/2
            if a-c > .001: add(nm, t, [pt(L, s, sg*c, zc), pt(L, s, sg*a, zc)], w, h)
            if b-a > .001: h_ = min(h, MR.IN_B-MR.IN0); add(nm, t, [pt(L, s, sg*a, z+MR.IN0+h_/2), pt(L, s, sg*b, z+MR.IN0+h_/2)], w, h_); st['flat'] += 1
            c = max(c, b)
    for z, S in S_.items():
        full = {}
        for i, L in enumerate(S):
            for s, js, _ in L.cross: full[(i, round(s, 2))] = max((.72 if min(abs(np.dot(S[j].V[0], L.V[piece(L, s)])), 1.) < .15 else 1.15 for j in js if S[j].duct), default=0.)
        for L in S:
            pass
        for iL, L in enumerate(S):
            L.jump = []; J_ = JUMP2 if any(e.under for _, _, e in L.pipe) else JUMP; ed = lambda s: next((e for a, b, e in L.duct if a-.3 <= s <= b+.3), None)
            f = lambda k: [(b.s+q[5], q[3], b.side, b, q) for b in L.br for q in b.lay['ducts'] if q[0] == k]; Rb, Eb, Sb = f('r'), f('e'), f('s'); shoes = [(s-w/2-.03, s+w/2+.03, sg, nm) for nm, X in (('r', Rb), ('e', Eb)) for s, w, sg, *_ in X]+[(*sorted((q.s+q.at[0]-1.50*q.at[1], q.s+q.at[0]-.05*q.at[1])), q.side, 'r') for q in L.root if q.qr > 1]+[(*sorted((q.s+q.at[0]-2.15*q.at[1], q.s+q.at[0]-1.50*q.at[1])), q.side, 'e') for q in L.root if q.qe > 1]
            for s0, s1, e in L.duct:
                marks = list(shoes)
                marks += [(a, b, 0, 'bus') for a, b in bus_marks(L, z, s0, s1, e.s[0]/2)]
                w, h = e.s[0]+2*T_IN, e.s[1]+2*T_IN
                for a, b, M in cut(s0, s1, marks):
                    lp = .45 if any(m[0] == 1 for m in M) else .65; lm = .45 if any(m[0] == -1 for m in M) else .65; w_, h_, top = w, h, S1
                    if any(m[1] == 'bus' for m in M): top = FLAT; h_ = min(h, FLAT-S0); w_ = min(1.30, max(w, (e.s[0]*e.s[1])/(h_-2*T_IN)+2*T_IN)); st['m flat'] += b-a; lp = lm = .65
                    w2 = min(w_, lp+lm); m = min(max(0., w2/2-lm), lp-w2/2); add('supply air', e.unit, [pt(L, a, m, z+top-h_/2), pt(L, b, m, z+top-h_/2)], w2, h_, lane=1); v = e.qs/1000/((w2-2*T_IN)*(h_-2*T_IN)); st['v'] = max(st['v'], v); st['m supply'] += b-a; st['m supply narrow'] += (b-a)*(w2 < w_-1e-6)
                    if e.r or e.e:
                        need = lambda sg: any(m_[0] == sg and m_[1] == ('r' if sg == L.es else 'e') for m_ in M) and e.r and e.e
                        P = place(e, L.es, SH0 if need(1) else .65, SH0 if need(-1) else .65); st['m return'] += b-a; st['m return narrow'] += (b-a)*(P['k'] < .999)
                        for k, sz, nm, q in (('r', e.r, 'return air', e.qr), ('e', e.e, 'exhaust air', e.qe)):
                            if P[k]: u = P[k]; add(nm, e.unit, [pt(L, a, sum(u)/2, z+R1-sz[1]/2), pt(L, b, sum(u)/2, z+R1-sz[1]/2)], u[1]-u[0], sz[1], lane=1); st['vr'] = max(st['vr'], q/1000/((u[1]-u[0])*sz[1]))
            for s0, s1, t in L.tie:
                if s1-s0 > 2.: fu = lambda s: max((v for (i_, c), v in full.items() if i_ == iL and abs(c-s) < .4), default=0.); s0, s1 = s0+fu(s0), s1-fu(s1)        # it meets the side of the crossing main
                if s1-s0 < .3: continue
                [add('supply air', t.tag, [pt(L, a, 0, z+(FLAT if M else S1)-h_/2), pt(L, b, 0, z+(FLAT if M else S1)-h_/2)], 1.246 if M else .896, h_, lane=1) for a, b, M in cut(s0, s1, [(x, y, 'bus') for x, y in bus_marks(L, z, s0, s1, .45)]) for h_ in [FLAT-S0 if M else .296]]
                for a, b, M in cut(s0, s1, shoes):
                    need = lambda sg: any(m_[0] == sg and m_[1] == ('r' if sg == L.es else 'e') for m_ in M); P = place(TIE, L.es, SH0 if need(1) else .65, SH0 if need(-1) else .65)
                    for nm, k in (('return air', 'r'), ('exhaust air', 'e')): add(nm, t.tag, [pt(L, a, sum(P[k])/2, z+R1-.0975), pt(L, b, sum(P[k])/2, z+R1-.0975)], P[k][1]-P[k][0], .195, lane=1)
            for k, nm, X in (('s', 'supply air', Sb), ('r', 'return air', Rb), ('e', 'exhaust air', Eb)):
                for s, w, sg, b, q in X:
                    t = f'{b.id}-{k.upper()}'; zc = z+MR.IN0+q[4]/2; end = b.reach+(b.y0+.02 if b.room.type in RISER_ROOM else q[6]); e = ed(s); fl = b.lay['flat'].get((k, q[1]), ())
                    if k == 's': into(L, nm, t, s, sg, .40, end, b.reach, fl, z, w, q[4]); continue
                    ti = any(a-w/2-.05 <= s <= b_+w/2+.05 for a, b_, _ in L.tie); o_ = 'e' if k == 'r' else 'r'; Pt = place(TIE, L.es, .65, .65); P = dict(place(e, L.es, .65, .65)) if e else dict(Pt) if ti else dict(r=(-.4, .4), e=(-.4, .4))
                    if ti: P[k] = P[k] or Pt[k]; P[o_] = P[o_] or Pt[o_]
                    me, ot = P[k], P[o_]; cross = me and ot and (e or ti) and (sg == L.es) == (k == 'r')
                    if cross:
                        u0 = (me[1]-.09 if sg > 0 else me[0]+.09); u0 = max(min(u0, .56), -.56); L.jump.append((s-w/2-.02, s+w/2+.02, min(u0-.10, sg*SH1), max(u0+.10, sg*SH1), J_[0])); up(L, nm, t, s, u0, z+J_[0], z+R0, .18, w); add(nm, t, [pt(L, s, u0, z+sum(J_)/2), pt(L, s, sg*SH1, z+sum(J_)/2)], w, J_[1]-J_[0]-.005); up(L, nm, t, s, sg*SHM, z+J_[0], z+MR.IN0+q[4], SH1-SH0, w); st['under'] += 1
                    else:
                        if me and abs(me[1] if sg > 0 else me[0]) < SH1-.01: add(nm, t, [pt(L, s, (me[1]-.05) if sg > 0 else (me[0]+.05), z+R1-.0975), pt(L, s, sg*SH1, z+R1-.0975)], w, .195)
                        up(L, nm, t, s, sg*SHM, z+R1-.03, z+MR.IN0+q[4], SH1-SH0, w)
                    into(L, nm, t, s, sg, SH0, end, b.reach, fl, z, w, q[4]); st['branches'] += 1
            for q in L.root:                                                    # the air unit joins the corridor like a large branch, side by side in the duct layer
                T_ = q.u.tag; end = q.reach+.75; ds = 1.40
                c_, m_ = q.at
                for nm, c, fl in (('supply air', c_+.78*m_, q.qs), ('return air', c_-.78*m_, q.qr), ('exhaust air', c_-1.80*m_, q.qe)):
                    if fl < 1: continue
                    ins = 2*T_IN if nm[0] == 's' else 0.; w = min(ds, max(.15, fl/1000/7./(D1-D0-ins-.005)+ins)) if nm[0] != 'e' else min(.60, max(.15, fl/1000/7./.195)); s = q.s+c if nm[0] != 'e' else q.s+c_-m_*(1.52+w/2)
                    add(nm, T_, [pt(L, s, q.side*(.40 if nm[0] == 's' else SH0), z+(D0+D1)/2), pt(L, s, q.side*end, z+(D0+D1)/2)], w, .20 if nm[0] == 's' else .195)
                    if nm[0] != 's':
                        k = nm[0]; P = root_mains(L, s if nm[0] == 'e' else q.s+c_, ed); me, ot = P[k], P['e' if k == 'r' else 'r']
                        if me and ot and (q.side == L.es) == (k == 'r'):
                            u0 = (me[1]-.09 if q.side > 0 else me[0]+.09); u0 = max(min(u0, .56), -.56); L.jump.append((s-w/2-.02, s+w/2+.02, min(u0-.10, q.side*SH1), max(u0+.10, q.side*SH1), J_[0])); up(L, nm, T_, s, u0, z+J_[0], z+R0, .18, w); add(nm, T_, [pt(L, s, u0, z+sum(J_)/2), pt(L, s, q.side*SH1, z+sum(J_)/2)], w, J_[1]-J_[0]-.005); up(L, nm, T_, s, q.side*SHM, z+J_[0], z+D1, SH1-SH0, w); st['root under'] += 1
                        else: up(L, nm, T_, s, q.side*SHM, z+R1-.03, z+D1, SH1-SH0, w); u0 = (me[1] if q.side > 0 else me[0])-q.side*.05 if me else 0.; add(nm, T_, [pt(L, s, u0, z+R1-.0975), pt(L, s, q.side*SH1, z+R1-.0975)], w, .195)
                    if q.via:
                        A = pt(L, s, q.side*end); v = np.subtract(q.via[1][1], q.via[1][0]); l = np.linalg.norm(v); v = v/l; add(nm, T_, [(*A, z+(S0+FLAT)/2), (*map(float, np.add(A, v*max(.1, l-end))), z+(S0+FLAT)/2)], w if nm[0] == 'e' else min(1.40, w), FLAT-S0-.005)
        ix = Index(o, z); [pipes(D, z, L, S, add, st, ix) for L in S]
    drop36(D, add)
    D.wall = wall_check([r for r in o if r.pop('lane', 0)]); o = under(D, o, st); [r.pop('up', 0) for r in o]; return o
RISER_ROOM = ('Wet riser', 'Aft riser')                # the risers stand behind the wall here: ducts end in a grille in the wall, and the coil of the room is joined to the riser itself
WEB = .110                                             # m, largest pipe outside that goes through the web of a deck beam
def under(D, o, st):
    """mains, ties and pipes that cross a room under a deep beam (DB5, DB6) step down there: ducts to 3.50 at the top, at most 220 high, pipes over 110 mm to 3.52. Smaller pipes stay in the top layer and go through a hole in the web"""
    T = {}
    for r in D.byid.values():
        for b, hw in MR.beams(r.id): T.setdefault(r.deck.z, []).append(b.buffer(hw-.005, cap_style=2))
    I = {z: (STRtree(v), v) for z, v in T.items()}; out = []
    def cuts(a, b, w, z):
        a_, b_ = np.array(a[:2]), np.array(b[:2]); L = np.linalg.norm(b_-a_); d = (b_-a_)/L; ln = LineString([a_, b_]).buffer(w/2, cap_style=2); iv = []
        for j in I[z][0].query(ln, predicate='intersects'):
            x = ln.intersection(I[z][1][j])
            if x.buffer(-.004).area > 0:       # more than 8 mm deep
                v = [float(np.dot(np.subtract(c, a_), d)) for g in getattr(x, 'geoms', [x]) if hasattr(g, 'exterior') for c in g.exterior.coords]; iv.append((max(0., min(v)-.075), min(L, max(v)+.075)))
        m = []
        for u, v in sorted(iv):
            if m and u < m[-1][1]+.40: m[-1] = (m[-1][0], max(v, m[-1][1]))
            else: m.append((u, v))
        return m, L, d
    for r in o:
        dia = r.get('d'); w = dia or r['w']; h = dia or r['h']; lim = MR.IN_B if dia else FLAT; new = []; hit = 0
        for a, b in zip(r['pts'], r['pts'][1:]):
            z = next((q for q in I if 3.0 < a[2]-q < 3.75), None); top = a[2]-(z or 0)+h/2
            if z is None or r.get('up') or abs(a[2]-b[2]) > .01 or math.dist(a[:2], b[:2]) < .05 or top <= 3.5205 or (dia and dia <= WEB): new.append((a, b, w, h)); continue
            m, L, d = cuts(a, b, w, z); c = 0.; at = lambda s, zc: (float(a[0]+d[0]*s), float(a[1]+d[1]*s), zc)
            for u, v in m:
                h2 = h if dia else min(h, FLAT-S0); w2 = w if h2 > h-1e-6 else min(max(w, 1.30), w*h/h2); zc = z+lim-h2/2; hit += 1
                if u-c > .01: new.append((at(c, a[2]), at(u, a[2]), w, h))
                if dia and u > .01: new.append((at(u, a[2]), at(u, zc), w, h))
                new.append((at(u, zc), at(v, zc), w2, h2)); c = v
                if dia and L-v > .01: new.append((at(v, zc), at(v, a[2]), w, h))
            if L-c > .01: new.append((at(c, a[2]), at(L, a[2]), w, h))
        if not hit: out.append(r); continue
        st['under beams'] += hit; out += [R.run(r['sys'], r['tag'], [a, b], None if dia else w_, None if dia else h_, w_ if dia else None) for a, b, w_, h_ in new]
    return out
def cols(e):
    """place of the four pipes of one corridor piece; a corridor 2.40 m wide moves the lane 0.10 m to the middle"""
    return {k: (u+(e.get('dx') or 0.)*(u < -.7), z, d) for k, (u, z, d) in _cols(e).items()}
def _cols(e):
    """place of the four pipes of one corridor piece -> {name: (u, z, outside diameter, size name)}"""
    if e.get('room') and (e.room != (e.sh, e.sc) or e.get('split') or e.under):
        a = _cols(N_(sh=e.room[0], sc=e.room[1], under=e.under)); zt = B.LANES['wet'][3]; o = {}; dc = out_c(e.room[1][0]) if e.room[1] else 0.; at = {COLS[2]: INNER-1.5*dc, COLS[3]: INNER-.5*dc} if e.get('split') else {COLS[2]: INNER-.5*dc} if e.under else {}; pile = e.room[0] and a[COLS[0]][0] == a[COLS[1]][0]
        for k, q, f in ((COLS[0], e.sh, out_h), (COLS[1], e.sh, out_h), (COLS[2], e.sc, out_c), (COLS[3], e.sc, out_c)):
            if q: u, z, D_ = a[k]; d = f(q[0]); u = LANE0+d/2 if pile and f is out_h else at.get(k, u); o[k] = (u, z if z < 3. else z+D_/2-d/2 if z+D_/2 > zt-.001 else z+D_/2-d/2, d)
        return o
    c = {}; u = LANE0; dh = out_h(e.sh[0]) if e.sh else 0.; dc = out_c(e.sc[0]) if e.sc else 0.; zt = B.LANES['wet'][3]
    if e.sh:
        if e.under and 2*dh+dc > MP.LANE_PIPE: c[COLS[1]] = (u+dh/2, zt-dh/2, dh); c[COLS[0]] = (u+dh/2, zt-1.5*dh, dh); u += dh; u = max(u, INNER-dc)
        else: c[COLS[0]] = (u+dh/2, zt-dh/2, dh); c[COLS[1]] = (u+1.5*dh, zt-dh/2, dh); u += 2*dh
    if e.sc: c[COLS[2]] = (u+dc/2, zt-dc/2, dc); u += dc; c[COLS[3]] = (UND, (2.80+3.04)/2, dc) if e.under else (u+dc/2, zt-dc/2, dc)
    return c
def tubes(d):
    """(number, outside size) of the pipes that take one pipe of outside size d under a crossing"""
    return (1, min(d, TUBE)) if d <= .131 else (2, TUBE) if d < .17 else (3, TUBE) if d < .20 else (4, TUBE) if d < .23 else (5, TUBE)      # DN200: five DN80, faster than in the main for 3 m (M-504)
class Index:
    """ducts and pipes of this set already placed on a deck, in cells of 3 m, so that the run-out of a room can keep clear of them"""
    def __init__(s, o, z): s.o, s.z, s.n, s.c = o, z, next((i for i, r in enumerate(o) if any(0 <= p[2]-z < 3.8 for p in r['pts'])), len(o)), collections.defaultdict(list)
    def sync(s):
        for r in s.o[s.n:]:
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]):
                if math.dist(a[:2], b[:2]) < .02: g = Point(a[:2]).buffer(w/2, 6) if r.get('d') else box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2); za, zb = min(a[2], b[2]), max(a[2], b[2])
                else: g = LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2); za, zb = min(a[2], b[2])-h/2, max(a[2], b[2])+h/2
                if not 2.7 < zb-s.z < 3.8: continue
                x0, y0, x1, y1 = g.bounds; q = (g, za-s.z, zb-s.z, r['sys'], g.bounds); [s.c[(i, j)].append(q) for i in range(int(x0//3), int(x1//3)+1) for j in range(int(y0//3), int(y1//3)+1)]
        s.n = len(s.o)
    def hits(s, sys_, pts, d):
        n = 0
        for a, b in zip(pts, pts[1:]):
            up = math.dist(a[:2], b[:2]) < .02; g = Point(a[:2]).buffer(d/2-.010, 4) if up else LineString([a[:2], b[:2]]).buffer(d/2-.010, cap_style=2); za, zb = (min(a[2], b[2]), max(a[2], b[2])) if up else (a[2]-d/2, a[2]+d/2); x0, y0, x1, y1 = g.bounds; seen = set()
            for i in range(int(x0//3), int(x1//3)+1):
                for j in range(int(y0//3), int(y1//3)+1):
                    for q in s.c.get((i, j), ()):
                        f = q[4]
                        if q[3] != sys_ and id(q) not in seen and f[0] < x1 and f[2] > x0 and f[1] < y1 and f[3] > y0 and min(zb, q[2])-max(za, q[1]) > .010 and q[0].intersects(g): seen.add(id(q))
            n += len(seen)
        return n
def pipes(D, z, L, S, add, st, ix):
    if not L.pipe: return
    tag = lambda nm, e: (e.main or f'CHW-{DK[z].no:02d}') if nm[0] == 'c' else f'HHW-{DK[z].no:02d}'; Zc = []
    for s, js, w in L.cross:
        if any(S[j].duct or S[j].pipe or S[j].tie for j in js): Zc.append([s+w[0], s+w[1], s, js, L.half[round(s, 3)]])
    for q in Zc:                                                                # a ladder of the other corridor that still lies in the wet lane beside the square: the dive starts before it
        for _ in range(3):
            g = LineString([pt(L, max(0., q[0]-.45), -1.0), pt(L, min(L.K[-1], q[1]+.45), -1.0)]).buffer(.30, cap_style=2); X = [along(L, c) for o_ in CL.solids(z, g, 3.07, 3.35) for x in [o_.intersection(g)] if not x.is_empty and x.geom_type == 'Polygon' for c in x.exterior.coords[:-1]]
            if not X or (min(X)-.09 >= q[0] and max(X)+.09 <= q[1]): break
            q[0], q[1] = max(min(q[0], min(X)-.09), q[2]-5.), min(max(q[1], max(X)+.09), q[2]+5.); st['dives longer'] += 1
    Zc.sort(key=lambda q: q[0]); J = []
    for q in Zc:                                                                # two crossings close together are one dive
        if J and q[0]-.42 < J[-1][1]+.42: p = J[-1]; J[-1] = [p[0], max(p[1], q[1]), (p[2]+q[2])/2, p[3]+q[3], p[4] if p[4] != HALF(L.V[piece(L, p[2])]) else q[4]]
        else: J.append(q)
    Zc = J
    def window(s0, s1, w, u0, zu=2.92):
        """middle of the free strip of width w nearest to u0 between s0 and s1, clear of the branches that pass under a duct"""
        X = [j[2:4] for j in L.jump if j[0] < s1 and j[1] > s0 and j[4] < 2.9+(zu > 2.9)]; C_ = [float(v) for v in np.arange(-.66+w/2, .66-w/2+1e-6, .02)]
        return min((v for v in C_ if all(v+w/2 <= a or v-w/2 >= b for a, b in X)), key=lambda v: abs(v-u0), default=u0)
    def under(a, b, zu):
        """u of every tube under a crossing: the largest of every pipe that comes to it"""
        c = {}
        for q in L.pipe:
            if q[0] < b and q[1] > a: [c.__setitem__(k, v) for k, v in cols(q[2]).items() if k not in c or v[2] > c[k][2]]
        n = {k: tubes(c[k][2]) for k in COLS if k in c}
        if sum(a*(b+.006) for a, b in n.values()) > 1.33: n = {k: v if v[0] < 5 else (1, c[k][2]) for k, v in n.items()}
        w = sum(a*(b+.006) for a, b in n.values()); u = window(a, b, w, 0., zu)-w/2; o_ = {}
        X = sorted(j[2:4] for j in L.jump if j[0] < b and j[1] > a and j[4] < 2.9+(zu > 2.9))
        if any(u < y and u+w > x for x, y in X):                                # no single window is wide enough: on both sides of the branch that passes
            v = -.66; put = {}
            for k in COLS:
                for _ in range(n[k][0] if k in n else 0):
                    d_ = n[k][1]+.006
                    for x, y in X:
                        if v < y and v+d_ > x: v = y
                    put.setdefault(k, []).append((v+d_/2, n[k][1])); v += d_
            if v <= .68: st['both sides'] += 1; return put
        for k in COLS:
            if k in n: a, b = n[k]; o_[k] = [(u+(b+.006)*(i+.5), b) for i in range(a)]; u += a*(b+.006)
        return o_
    dive = lambda k: .02+.125*COLS.index(k)                                     # the pipe nearest to the ducts goes down first, so nobody crosses a neighbour
    pc = lambda s: min((q for q in L.pipe), key=lambda q: max(q[0]-s, s-q[1], 0))[2]
    def over(q):
        """small pipes go up into the top layer, in their own lane, where the pipe of the other corridor is too large for half of the crossing"""
        c = {}
        for p in L.pipe:
            if p[0] < q[1]+.4 and p[1] > q[0]-.4: [c.__setitem__(k, v) for k, v in cols(p[2]).items() if k not in c or v[2] > c[k][2]]
        big = max((v[2] for j in q[3] for p in S[j].pipe for v in cols(p[2]).values() if any(math.dist(pt(S[j], s_, 0.), pt(L, q[2], 0.)) < 1.5 for s_ in p[:2])), default=0.)
        if big <= .23 or not c or len(c) > 2 or max(v[2] for v in c.values()) > .095: return None
        st['over a large pipe'] += 1; return {k: [(v, c[k][2])] for v, k in zip((-1.02, -1.14), [k for k in COLS[::-1] if k in c])}
    for q in Zc:
        v = over(q)
        if v: q[4] = TOP
        q.append(v or under(q[0]-.4, q[1]+.4, q[4]))
    Zj = []                                                                     # a large pipe under the return main splits into tubes in the lower half where a branch passes over it
    for a, b in sorted((j[0]-.12, j[1]+.12) for j in L.jump if j[4] > 2.9):
        if Zj and a < Zj[-1][1]+.5: Zj[-1][1] = max(b, Zj[-1][1])
        else: Zj.append([a, b])
    last = {}
    for s0, s1, e in sorted(L.pipe, key=lambda q: q[0]):
        c = cols(e); st['m pipe'] += s1-s0
        if e.under and COLS[3] in c: u, zz, d = c[COLS[3]]; c[COLS[3]] = (window(s0, s1, d, UND), zz, d)
        for k, (u, zz, d) in c.items():
            o_ = dive(k); Z_ = [(q[0]-o_, q[1]+o_, q[5].get(k), q[4]) for q in Zc]
            if e.under and k == COLS[3]:
                n_, dd = tubes(d) if d < .23 else (math.ceil(d/TUBE), TUBE); U_ = [(u+(i-(n_-1)/2)*(dd+.006), dd) for i in range(n_)]; Z_ = [(min([q[0]]+[a for a, b in Zj if q[0]-1.2 < b <= q[0]+.3 and q[3] < 2.9]), max([q[1]]+[b for a, b in Zj if q[1]-.3 <= a < q[1]+1.2 and q[3] < 2.9]), *q[2:]) for q in Z_]; Z_ += [(a, b, U_, 2.855) for a, b in Zj if not any(q[0]-.3 < b and q[1]+.3 > a for q in Z_)]
            if k in last and abs(last[k][0]-s0) < .01 and abs(last[k][1]-u) > .005 and not any(q[0] < s0 < q[1] for q in Z_): add(k, tag(k, e), [pt(L, s0, last[k][1], z+zz), pt(L, s0, u, z+zz)], dia=d, lane=1)
            last[k] = (s1, u)
            for a, b, M in cut(s0, s1, Z_):
                U = M and M[0][0]; zu = M and M[0][1]
                if not U: add(k, tag(k, e), [pt(L, a, u, z+zz), pt(L, b, u, z+zz)], dia=d, lane=1); continue
                for x, dd in U: zt_ = zu if dd <= TUBE+1e-6 else 2.92; add(k, tag(k, e), [pt(L, a, x, z+zt_), pt(L, b, x, z+zt_)], dia=dd, lane=1)
                st['m under'] += b-a
            for q in Z_:                                                        # down and in before a crossing, out and up after it
                for s in q[:2]:
                    U = q[2]; zu = q[3]
                    if not U or not s0-1e-6 <= s <= s1+1e-6 or any(r[0]+1e-6 < s < r[1]-1e-6 for r in Z_): continue
                    small = U[0][1] <= TUBE+1e-6; zt_ = zu if small else 2.92; dd = min(d, TUBE) if small else d; st['dives'] += 1
                    P = [(u, zz), (U[0][0], zz), (U[0][0], zt_)] if zt_ > 3.4 else [(u, zz), (STRIP, zz), (STRIP, zt_), (U[-1][0], zt_)] if u < -.7 else [(u, zz), (U[-1][0], zt_)]; add(k, tag(k, e), [pt(L, s, v[0], z+v[1]) for v in P], dia=dd, lane=1)
                    len(U) > 1 and add(k, tag(k, e), [pt(L, s, U[0][0], z+zt_), pt(L, s, U[-1][0], z+zt_)], dia=TUBE, lane=1)
    wet = [(b.s+q[5]-q[3]/2, b.s+q[5]+q[3]/2) for b in L.br if b.side < 0 for q in b.lay['ducts']]+[tuple(sorted((q.s+q.at[0]-(2.2 if q.qe > 1 else 1.50)*q.at[1], q.s+q.at[0]+1.50*q.at[1]))) for q in L.root if q.side < 0]; used = []
    bl = [l for r in DK[z].rooms for l, _ in MR.beams(r.id)]; bx = {n_: [along(L, x.coords[0]) for g in [LineString([pt(L, s, u) for s in L.K])] for l in bl for x in [g.intersection(l)] if x.geom_type == 'Point'] for n_, u in ((True, -1.05), (False, .95))}      # deep beams that cross the corridor
    near_r = []; far_r = []; hit = lambda a, b, X: sum(max(0., min(b, y)-max(a, x)) for x, y in X)
    def uprights(goal, off, w, sl, near, m, opts, test, down=[(q[0]-.47, q[1]+.47) for q in Zc]):
        """place along the corridor for the upright pipes of one room: clear of the ducts that leave over the wet lane, of other uprights and of the pipes of other rooms in the top layer"""
        C_ = []
        for v in np.arange(goal-6., goal+6., .04):
            V = [v-o*m for o in off]; a, b = min(*V, *sl)-.06, max(*V, *sl)+.06; c = abs(v-goal)+12*(max(m*p for p in V) > min(m*q for q in sl)-.09)     # beyond the slots, so the pipes of the room do not cross each other
            c += sum(6*(h > 0)+60*h for p in V for h in [hit(p-w/2-.01, p+w/2+.01, wet)])+20*sum(abs(p-o) < (w+q)/2+.005 for p in V for o, q in used)
            c += 5*sum(hit(p-w/2-.01, p+w/2+.01, down) > 0 for p in V)          # where the mains are down for a crossing there is nothing to join
            c += 3*sum(a < x < b for x in bx[near])+4*sum(hit(a, b, [(s-1., s+1.)]) > 0 for s, *_ in L.cross); over = lambda h: 6*(h > 0)+6*h; c += over(hit(a, b, near_r)) if near else over(hit(a, b, far_r))+sum(5*(h > 0)+60*h for p in V for h in [hit(p-w/2, p+w/2, near_r)])
            C_.append((c, float(v)))
        C_.sort(); best = None                                                  # then clear of cables: over the ducts instead of over the power lane, or through the wall a little beside the slot
        for c, v in C_:
            if best is not None and c >= best[0]: break
            for x, (ul, dv) in opts:
                if best is None or c+x < best[0]:
                    k = c+x+4*test(v, ul, dv)
                    if best is None or k < best[0]: best = (k, v, ul, dv)
        return best[1:]
    ix.sync()
    for b in sorted(L.br, key=lambda b: b.side):                                # into the rooms, first those beside the wet lane
        v = D.coils.get(b.id)
        if v is None or b.room.type in RISER_ROOM or b.room.fp.contains(Point(pt(L, b.s, 0.))): continue      # Flight control: the mains run through the room itself, its coils join them there
        e = pc(b.s); c = cols(e); m = b.lay.get('mir', 1); ed_ = [b.s+q[5]+w_*q[3]/2 for q in b.lay['ducts'] for w_ in (1, -1) if m*q[5] < 1.2]; edge = min(ed_+[b.s-.65]) if m > 0 else max(ed_+[b.s+.65]); q_ = {COLS[2]: v[0], COLS[3]: v[0], COLS[0]: v[1], COLS[1]: v[1]}; near = b.side < 0; K_ = [k for k in COLS[::-1] if q_[k] >= 1e-6 and k in c]; od_ = {k: MM.PIPE_OD[MM.size_pipe(q_[k])[0]] for k in K_}; small = [k for k in K_ if od_[k] <= .0762]; end = b.reach+b.y0+.45
        if e.under and COLS[3] in c: q = next(q for q in L.pipe if q[2] is e); c[COLS[3]] = (window(q[0], q[1], c[COLS[3]][2], UND), *c[COLS[3]][1:])
        W_ = {k: SLOT_[k]*m for k in COLS}; way = LineString([pt(L, b.s, b.side*b.reach), pt(L, b.s, b.side*(end+.05))]).buffer(.6, cap_style=2)
        if any(way.intersects(l) and abs(np.dot(np.subtract(l.coords[-1], l.coords[0])/l.length, b.n)) < .7 for l, _ in MR.beams(b.id)): W_ = {k: -m*(.15+.30*i) for i, k in enumerate(COLS[::-1])}; W_['wide'] = 1; st['wide slots'] += 1      # they go through the web of a deep beam: holes at least 0.30 m apart
        bp = [(l, hw) for l, hw in MR.beams(b.id) if abs(np.dot(np.subtract(l.coords[-1], l.coords[0])/l.length, b.n)) > .9 and l.distance(way) < 1.5]      # deep beams that lie along the run-outs: no pipe in their web
        if bp and small and 'wide' not in W_:
            sg_ = lambda k, x: LineString([pt(L, b.s+W_[k]+x, b.side*(b.reach-.25)), pt(L, b.s+W_[k]+x, b.side*end)]); on = lambda x: sum(.2*(d < .05)+max(0., .06+hw-d) for k in small for l, hw in bp for d in [sg_(k, x).distance(l)]); v_ = min((float(x) for x in np.arange(-1.2, 1.21, .05) if all(b.room.fp.buffer(-.06).contains(Point(pt(L, b.s+W_[k]+x, b.side*(end-.30)))) for k in small)), key=lambda x: (round(on(x), 2), abs(x)), default=0.)
            if on(0.) > .001 and on(v_) < on(0.): W_ = {k: v+v_ for k, v in W_.items()}; st['off a beam'] += 1
        for k in K_:
            if k in small: continue
            n = MM.size_pipe(q_[k])[0]; d = od_[k]+2*(MP.ins_c(n) if k[0] == 'c' else .02); u, zz, dm = c[k]; s = b.s+W_[k]+(.12 if COLS.index(k)%2 else -.12); add(k, tag(k, e), [pt(L, s, u, z+zz), pt(L, s, b.side*end, z+zz)], dia=d); st['large'] += 1
        if not small: continue
        D_ = {k: min(.095, od_[k]+2*(MP.INS_P if k[0] == 'c' else .02)) for k in small}; w = max(D_.values()); sl = [b.s+W_[k] for k in small]; off = [0.] if near else [.11*i for i in range(len(small))]; sg = -1 if near else 1; order = sorted(range(len(small)), key=lambda i: sl[i])
        def way_(i, g, ul, dv):
            """one pipe from its main to the coil: up in the wet lane, over the ducts, through the wall at its slot (moved by dv, and back in the room)"""
            k = small[i]; u, zz, dm = c[k]; s = g if near else g-off[i]*m; uu = u if u < -.7 else STRIP; j = 3-COLS.index(k); d = D_[k]
            if k == COLS[0] and COLS[1] in c and abs(c[COLS[1]][0]-u) < .01: uu = u+.5*(dm+d)
            P = [(s, u, zz), (s, uu, zz), (s, uu, TOP)]+([(sl[i]+dv, uu, TOP)] if near else [(s, ul+.10*j, TOP), (sl[i]+dv, ul+.10*j, TOP)])
            if dv: r = order.index(i) if dv > 0 else len(order)-1-order.index(i); y = end-.02-.10*(len(order)-1-r); P += [(sl[i]+dv, sg*y, TOP), (sl[i], sg*y, TOP)]
            Q = [pt(L, a, w_, h) for a, w_, h in bent(L, P+[(sl[i], sg*end, TOP)])]; return [q for n_, q in enumerate(Q) if n_ == 0 or math.dist(q, Q[n_-1]) > .004]
        def test(g, ul, dv):
            """solids of others in the way, and crossings of the pipes of this room with each other in the top layer"""
            W = [way_(i, g, ul, dv) for i in range(len(small))]; T_ = [LineString([p[:2] for p in w_ if abs(p[2]-TOP) < 1e-6]) for w_ in W]
            return sum(CL.hits(z, w_[1:], D_[k], D_[k])+1.5*ix.hits(k, w_[1:], D_[k]) for w_, k in zip(W, small))+sum(T_[i].distance(T_[j]) < (D_[small[i]]+D_[small[j]])/2-.011 for i in range(len(small)) for j in range(i))
        fp_ = b.room.fp.buffer(-.06)
        dvs = [0.]+([] if 'wide' in W_ or MR.beams(b.id) else [float(v) for v in np.arange(-1.5, 1.51, .15) if abs(v) > .01 and all(fp_.contains(Point(pt(L, x+v, sg*(end-.30)))) for x in sl)]); opts = sorted((.9*(abs(dv) > 0)+.8*abs(dv)+x, (ul, dv)) for dv in dvs for x, ul in ([(0., .80)] if near else [(0., .80), (.4, .30), (.5, 0.), (.6, -.35), (.7, -.55)]))
        g, ul, dv = uprights(edge-.08*m, off, w, sl, near, m, opts, test); st['cables avoided'] += (ul != .80 or dv != 0); X_ = [g, g-off[-1]*m, *sl, *[q+dv for q in sl]]; (near_r if near else far_r).append((min(X_)-w/2, max(X_)+w/2))
        for i, k in enumerate(small): used.append((g if near else g-off[i]*m, D_[k])); add(k, tag(k, e), [(x, y, z+h) for x, y, h in way_(i, g, ul, dv)], dia=D_[k]); st['run-outs'] += 1
        ix.sync()
