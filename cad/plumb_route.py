"""3D routes of plumbing and fire protection after COORDINATION.md. Mains lie in the lower half of the wet lane and go to their half of the crossing where corridors cross; branches rise in the free strip of the lane, run in the top layer and
go through the wall in their slot. Every pipe looks for a free way past steel, ducts, cables and the pipes routed before it; what finds none is listed in Router.bad.
Heights inside a deck are m above its finished floor. A way is chosen by its price: overlap costs most, then leaving the layer, then bends."""
import json, os
from plumb_kit import *
from shapely import affinity
STRIP = (-.88, -.70)                       # of the lane: free of all mains, for the uprights of branches
TOPZ = B.LAYER['top']; DIVE = B.LAYER['dive']; HALF = {'along': (2.92, 3.04), 'across': (2.80, 2.91)}
LOWZ = (3.42, 3.52)                        # where a pipe passes under a girder or a DB5 beam
STEP = .005
WORK = os.environ.get('PF_DIR', HERE)          # folder with the routes of the other sets and clash.py; another one while a set is being rebuilt elsewhere
def along(a, b): return 'along' if abs(b[1]-a[1]) >= abs(b[0]-a[0]) else 'across'
def half(d, w):
    """height of the middle of a pipe d thick where corridors cross; too thick for its half: against the upper or the lower limit of the space"""
    lo, hi = HALF[w]; return (lo+hi)/2 if d <= hi-lo+.006 else (hi-d/2 if w == 'along' else lo+d/2)
def corridor_w(z):
    """{edge: width} of the corridors of a deck"""
    d = DK[z]; L = []
    for p, w, c in d.paths: L.append((LineString([*p, p[0]] if c else p), w))
    return lambda a, b: min(L, key=lambda q: q[0].distance(Point((a[0]+b[0])/2, (a[1]+b[1])/2)))[1] if L else 2.6
class Router:
    def __init__(s, others='SMET', skip=()):
        s.P = []; s.band = collections.defaultdict(list); s.tree = {}; s.bad = []; s.runs = []; s.dips = collections.Counter(); s.dead = set(); s.price_ = 0.
        for k in others:
            f = f'{WORK}/routes/{k}.json'
            if not os.path.exists(f): continue
            L = load_routes(f)
            if k in 'MET' and not fresh(k, L): s.rules(k); continue
            for r in L: s.run(r, k)
    # ---- what is in the way
    def box(s, g, z0, z1, sy, k, tag=''):
        i = len(s.P); s.P.append((g, z0, z1, sy, k, tag))
        for b in range(math.floor(z0/4), math.floor(z1/4)+1): s.band[b].append(i)
    def run(s, r, k):
        D = r.get('d'); w, h = (D, D) if D else (r['w'], r['h']); sy, t = r['sys'], r['tag']
        if 'stiffener' in sy.lower(): return
        for a, b in zip(r['pts'], r['pts'][1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < .02: s.box(Point(a[:2]).buffer(w/2, 4) if D else box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2), min(a[2], b[2]), max(a[2], b[2]), sy, k, t); continue
            n = min(60, max(1, math.ceil(abs(b[2]-a[2])/.03))) if abs(b[2]-a[2]) > .03 else 1; f = lambda i: tuple(a[j]+(b[j]-a[j])*i/n for j in range(3))
            for i in range(n): p, q = f(i), f(i+1); s.box(LineString([p[:2], q[:2]]).buffer(w/2, cap_style=2), min(p[2], q[2])-h/2, max(p[2], q[2])+h/2, sy, k, t)
    def rules(s, k):
        """a set whose routes do not follow the new rules yet stands here as the rules put it"""
        for z in (z for z in DK if DK[z].rooms):
            g = R.net(z); W = corridor_w(z); lay = B.LAYER
            def strip(a, b, u0, u1, z0, z1, sy): n = R.u_side(a, b); s.box(Polygon([np.add(a, n*u0), np.add(b, n*u0), np.add(b, n*u1), np.add(a, n*u1)]), z+z0, z+z1, sy, k)
            for a, b in g.edges:
                if k == 'M': strip(a, b, -.65, .65, *lay['supply'], 'supply air'); strip(a, b, -.65, .65, *lay['ret'], 'return air'); strip(a, b, -1.28, -.90, 3.08, 3.34, 'chilled water')
                else: strip(a, b, .70, 1.28, *((3.12, 3.34) if k == 'E' else (2.86, 3.04)), 'power' if k == 'E' else 'data')
            for r in DK[z].rooms:
                t = g.graph['tap'].get(r.id)
                if t is None or not r.door or 'riser' in r.type.lower(): continue
                p, n, v = ent(r); v = v if v[0]+v[1]*.577 > 0 else -v; b = 1.3
                def slot(sl, w, z0, z1, u0, sy): c = p+v*sl; s.box(Polygon([c-v*w/2-n*u0, c+v*w/2-n*u0, c+v*w/2+n*.6, c-v*w/2+n*.6]), z+z0, z+z1, sy, k)
                if k == 'M':
                    for a_, w in (('supply', .30), ('return', .30)): slot(B.SLOT[a_], w, *lay['duct'], b+.6, 'supply air' if a_ == 'supply' else 'return air')
                    for a_ in ('chw flow', 'chw return', 'hhw flow', 'hhw return'): slot(B.SLOT[a_], .06, *lay['top'], b, 'chilled water')
                elif k == 'E': [slot(B.SLOT[a_], .05, *lay['top'], b, 'power') for a_ in ('power a',)]
                else: [slot(B.SLOT[a_], .05, *lay['top'], b, 'data') for a_ in ('data',)]
    def near(s, g, z0, z1, sy, tag=''):
        """indices of what touches the plan shape g between two heights, less the same system"""
        out = set()
        for b in range(math.floor(z0/4), math.floor(z1/4)+1):
            I = s.band[b]
            if not I: continue
            if b not in s.tree or len(I)-s.tree[b][1] > 250: s.tree[b] = (STRtree([s.P[i][0] for i in I]), len(I))
            t, n = s.tree[b]; out.update(I[j] for j in t.query(g, predicate='intersects')); x0, y0, x1, y1 = g.bounds
            for i in I[n:]:
                h = s.P[i][0]; u = h.bounds
                if u[0] < x1 and u[2] > x0 and u[1] < y1 and u[3] > y0 and h.intersects(g): out.add(i)
        return [i for i in out if i not in s.dead and s.P[i][1] < z1 and s.P[i][2] > z0 and s.P[i][3] != sy and (not tag or s.P[i][5] != tag)]
    def touch(s, I):
        """whether one of these pieces overlaps another system by more than 10 mm"""
        return any(i not in s.dead and s.near(s.P[i][0].buffer(-.01), s.P[i][1]+.01, s.P[i][2]-.01, s.P[i][3]) for i in I)
    @staticmethod
    def price(o, d):
        """of 1 mm overlap with a thing: a thin pipe may go through the web of a beam, not through a girder"""
        return .25 if o[4] == 'S' and d <= .09 and 'girder' not in o[3].lower() and 'illar' not in o[3] else 1.
    # ---- a straight pipe that changes its height where it must
    def level(s, a, b, d, sy, want, levels, start=None, end=None, bend=.45, tag='', soft=.012): return s.level_path([a, b], d, sy, want, levels, start, end, bend, tag, soft)
    def level_path(s, way, d, sy, want, levels, start=None, end=None, bend=.45, tag='', soft=.012, up=None):
        """way = corners in plan; want(x) = height wanted at x m from its start; levels = heights allowed there: function of x -> list. All absolute; up = for each piece of the way, height kept free above the pipe for the pipes that ride on it. -> points of the way in 3D"""
        way = [np.array(p, float) for p in way]; way = way if len(way) > 1 else [way[0], way[0]+1e-6]; up = up or [0.]*(len(way)-1); at = [0.]
        for p, q in zip(way, way[1:]): at.append(at[-1]+math.dist(p, q))
        L = at[-1]; zs = [z for x in np.linspace(0, L, 2+int(L/1.)) for z in (*levels(x), want(x))]; lo, hi = min(zs)-d/2-.03, max(zs)+d/2+.03+max(up); O = []
        for x0, a, b, up_ in zip(at, way, way[1:], up):
            if math.dist(a, b) < 1e-4: continue
            t = (b-a)/math.dist(a, b); body = LineString([a, b]).buffer(d/2+soft, cap_style=2); hard = LineString([a, b]).buffer(d/2-.002, cap_style=2)
            for i in s.near(body, lo, hi, sy, tag):
                o = s.P[i]; g = body.intersection(o[0])
                if g.is_empty: continue
                xs = [float(np.dot(np.array(c)-a, t)) for q in getattr(g, 'geoms', [g]) if q.geom_type in ('Polygon', 'LineString', 'Point') for c in (q.exterior.coords if q.geom_type == 'Polygon' else q.coords)]
                xs and O.append((x0+min(xs)-d/2-soft, x0+max(xs)+d/2+soft, o[1]-d/2-(up_ if s.P[i][2]-o[1] < 9 else 0), o[2]+d/2, s.price(o, d)*(1 if hard.intersects(o[0]) else .02)))
        where = lambda x: next((p+(q-p)*(x-u)/(v-u) for p, q, u, v in zip(way, way[1:], at, at[1:]) if x <= v+1e-9 and v-u > 1e-6), way[-1])
        cut = {0., L}; cut.update(x for o in O for x in o[:2] if 0 < x < L); probe = np.linspace(0, L, max(2, int(L/.05)+1)); w0 = [round(want(x), 3) for x in probe]; l0 = [levels(x) for x in probe]
        cut.update(float(probe[i]) for i in range(1, len(probe)) if w0[i] != w0[i-1] or l0[i] is not l0[i-1] and l0[i] != l0[i-1]); xs = sorted(cut); xs = [x for i, x in enumerate(xs) if i == 0 or x-xs[i-1] > .004 or x == L]; iv = [(p, q) for p, q in zip(xs, xs[1:]) if q-p > 1e-6] or [(0., L)]
        mid = [(p+q)/2 for p, q in iv]; wm = [round(want(m), 4) for m in mid]; lm = [{round(v, 4) for v in levels(m)}|{w} for m, w in zip(mid, wm)]; V = np.array(sorted(set().union(*lm))); n = len(V); Oa = np.array(O, float).reshape(-1, 5); e_, f_ = np.minimum(V[:, None], V), np.maximum(V[:, None], V); flat = bend*(f_-e_ > .002)+(f_-e_)
        def cost(k):
            p, q = iv[k]; dv = np.abs(V-wm[k]); c = dv*(q-p)*3+.02*(dv > .002)*(q-p); c[[v not in lm[k] for v in V.tolist()]] = 1e6; A = Oa[(Oa[:, 0] < mid[k]) & (Oa[:, 1] > mid[k])]
            if len(A): v = np.minimum(V[:, None]-A[:, 2], A[:, 3]-V[:, None]); c = c+(np.where(v > .001, (5+400*v)*min(1., .3+(q-p)), np.where(v > -soft, .15*(q-p), 0.))*A[:, 4]).sum(1)
            return c
        def step(x):
            A = Oa[(Oa[:, 0]+1e-4 < x) & (Oa[:, 1]-1e-4 > x)]
            return flat+(40*A[:, 4]*((A[:, 3] > e_[..., None]+.002) & (A[:, 2] < f_[..., None]-.002) & (f_-e_ > .002)[..., None])).sum(2) if len(A) else flat
        F = cost(0)+(.8*(bend*(np.abs(V-start) > .002)+np.abs(V-start)) if start is not None else 0); B_ = []
        for k in range(1, len(iv)): t = F[:, None]+step(iv[k][0]); m = t.argmin(0); F = t[m, np.arange(n)]+cost(k); B_.append(m)
        if end is not None: F = F+.8*(bend*(np.abs(V-end) > .002)+np.abs(V-end))
        m = int(F.argmin()); s.total = float(F[m]); Z = [m]
        for b_ in B_[::-1]: m = int(b_[m]); Z.append(m)
        Z = [float(V[m]) for m in Z]; s.price_ = sum(max(0., min(q-z0, z1-q))*400*w for m, q in zip(mid, Z[::-1]) for x0, x1, z0, z1, w in O if x0 < m < x1 and min(q-z0, z1-q) > .004)
        Z = Z[::-1]; pts = [(*way[0], Z[0])]; corner = list(zip(at[1:-1], way[1:-1]))
        for k in range(1, len(iv)):
            while corner and corner[0][0] <= iv[k][0]+1e-9: pts.append((*corner.pop(0)[1], Z[k-1]))
            if abs(Z[k]-Z[k-1]) > .002: c = where(iv[k][0]); pts += [(*c, Z[k-1]), (*c, Z[k])]
        pts += [(*c, Z[-1]) for _, c in corner]+[(*way[-1], Z[-1])]; return pts
    def put(s, disc, name, tag, pts, d, own='', **more):
        P = [tuple(float(v) for v in p) for p in pts]; P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i-1]) > .004]
        if len(P) < 2: return
        r = R.run(name, tag, P, dia=d, **more); r['pts'] = [q for i, q in enumerate(r['pts']) if i == 0 or q != r['pts'][i-1]]; s.runs.append((disc, r)); s.run(r, disc)
    # ---- a branch from its main through the lane into a room
    def branch(s, r, z, edge, um, zm, d, sy, slot, mirror=True, want=None, depth=.45):
        """the cheapest way: upright from the main (um, zm) to a jog height, sideways into the free strip, up to the top layer, along the corridor to the slot, across to the wall. -> points, or None if the door is not beside the corridor edge"""
        p, n, t = ent(r); a, b = np.array(edge[0], float), np.array(edge[1], float); ln = math.dist(a, b); e = (b-a)/ln; un = np.array(R.u_side(a, b)); e = e if (e[0]*1.+e[1]*.577) > 0 else -e
        if abs(n@e) > .75: return None
        o = a+(b-a)*np.clip((p-a)@(b-a)/ln**2, 0, 1); wall = float((p-o)@un); sg = 1 if wall > 0 else -1; s0 = float((p-o)@e)
        if abs(s0) > .6 or not .8 < abs(wall) < 2.6: return None
        # neighbours as boxes in the frame of the corridor: s along it, u across it
        reach = 1.9; ctr = o+un*(wall+sg*depth-.88)/2 if False else o; g = Polygon([o+e*x+un*y for x, y in ((-reach-s0*0, min(-1.35, wall+sg*depth-.05)), (reach, min(-1.35, wall+sg*depth-.05)), (reach, max(-.6, wall+sg*depth+.05)), (-reach, max(-.6, wall+sg*depth+.05)))])
        I = s.near(g, z+2.70, z+TOPZ[1]+.02, sy); O = []
        for i in I:
            q = s.P[i]; c = np.array((q[0].exterior if q[0].geom_type == 'Polygon' else q[0].convex_hull.exterior).coords)-o; S_, U_ = c@e, c@un; h = q[0].area/max(1e-9, (S_.max()-S_.min())*(U_.max()-U_.min())); m = 0. if h > .75 or q[0].geom_type != 'Polygon' else (1-h)*.0
            O.append((S_.min()+m, S_.max()-m, U_.min()+m, U_.max()-m, q[1]-z, q[2]-z, s.price(q, d)))
        O = np.array(O).reshape(-1, 7); gap = .004
        def hit(s0_, s1_, u0_, u1_, z0_, z1_):
            """price of overlaps for arrays of boxes"""
            A = [np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(s0_, s1_, u0_, u1_, z0_, z1_)]
            if not len(O): return np.zeros(A[0].shape)
            sh = A[0].shape; A = [v.reshape(-1, 1) for v in A]; ov = np.minimum(np.minimum(np.minimum(A[1], O[:, 1])-np.maximum(A[0], O[:, 0]), np.minimum(A[3], O[:, 3])-np.maximum(A[2], O[:, 2])), np.minimum(A[5], O[:, 5])-np.maximum(A[4], O[:, 4])); return ((np.where(ov > gap, 5+400*np.clip(ov, 0, .1), 0)+np.where((ov > -.012) & (ov <= gap), .06, 0))*O[:, 6]).sum(1).reshape(sh)
        r_ = d/2; Sg = np.arange(-1.5, 1.501, .06); Uf = np.array(sorted({round(min(STRIP[0]+r_, -.79), 3), -.79, round(max(STRIP[1]-r_, -.79), 3), -1.0, -1.12, -1.22, round(um, 3)})); Zj = np.array([2.835, *np.arange(max(2.86+r_, zm), 3.125, .02)]); top = np.array(sorted({round(TOPZ[0]+r_, 4), round(TOPZ[1]-r_, 4), round((TOPZ[0]+TOPZ[1])/2, 4)})) if d <= TOPZ[1]-TOPZ[0] else np.array([TOPZ[1]-r_])
        lift = 0 if d < .07 else 3.595-r_                      # a pipe of DN 65 and more may also cross under ladders and thin pipes of the top layer, over the ducts
        if lift: top = np.array(sorted({*top.tolist(), round(lift, 4)}))
        SS_, UU, ZZ = np.meshgrid(Sg, Uf, Zj, indexing='ij'); lowc = hit(SS_-r_, SS_+r_, um-r_, um+r_, np.minimum(ZZ, zm)-r_, np.maximum(ZZ, zm)+r_)+hit(SS_-r_, SS_+r_, np.minimum(um, UU)-r_, np.maximum(um, UU)+r_, ZZ-r_, ZZ+r_)+hit(SS_-r_, SS_+r_, UU-r_, UU+r_, ZZ, TOPZ[1]-r_)+.4*(abs(UU-um) > .01)+.3*abs(ZZ-zm)+.5*((UU < STRIP[0]) | (UU > STRIP[1]))
        j = lowc.argmin(2); lc = np.take_along_axis(lowc, j[:, :, None], 2)[:, :, 0]; sl = [slot]+([-slot] if mirror and abs(slot) > .05 else [])+[slot+k for k in (.06, -.06, .12, -.12, .2, -.2, .3, -.3, .45, -.45, .6, -.6, .8, -.8, 1.0, -1.0)]; far = max(0, abs(slot)); half_w = max((abs(float((np.array(c)-p)@e)) for c in r.fp.exterior.coords if abs(float((np.array(c)-p)@n)) < .3), default=1.); sl = [x for x in sl if abs(x) < min(half_w-.1, 1.5)] or [slot]; sl = np.array(sl)
        pen = np.array([0. if i == 0 else .35 if mirror and i == 1 and abs(slot) > .05 else .6+abs(x-slot) for i, x in enumerate(sl)]); Q = np.meshgrid(Sg, Uf, sl, top, indexing='ij'); SS_, UU, LL, TT = Q; LL_ = LL+s0; uc = hit(np.minimum(SS_, LL_)-r_, np.maximum(SS_, LL_)+r_, UU-r_, UU+r_, TT-r_, TT+r_)
        w0, w1 = min(wall, wall+sg*depth), max(wall, wall+sg*depth); uc = uc+hit(LL_-r_, LL_+r_, np.minimum(UU, w0)-r_ if sg > 0 else np.full(UU.shape, w0), np.maximum(UU, w1)+r_ if sg < 0 else np.full(UU.shape, w1), TT-r_, TT+r_)+pen[None, None, :, None]+(TT < TOPZ[0]+r_-.02)*.8*bool(lift)+.25*abs(SS_-LL_)+.4*(abs(SS_-LL_) > .02); tot = uc+lc[:, :, None, None]; i = np.unravel_index(tot.argmin(), tot.shape); S1, U1, sl1, T1 = Sg[i[0]], Uf[i[1]], sl[i[2]]+s0, top[i[3]]; Z1 = Zj[j[i[0], i[1]]]
        P = lambda x, y, h: (*(o+e*x+un*y), z+h); s.cost = float(tot[i]); s.at_slot = sl1-s0
        return [P(S1, um, zm), P(S1, um, Z1), P(S1, U1, Z1), P(S1, U1, T1), P(sl1, U1, T1), P(sl1, wall+sg*depth, T1)]
def fresh(k, L):
    """True once the branches of a set follow LAYER: ducts of rooms at the duct layer, cables in the top layer"""
    if k == 'M': h = [((r['pts'][0][2]+8) % 4) for r in L if 'air' in r['sys'] and r.get('h', 1) <= .2 and '-S' in r['tag']]; return bool(h) and sum(3.43 <= v <= 3.52 for v in h) > .5*len(h)
    h = [((p[2]+80) % 4) for r in L for p in r['pts']]; return bool(h) and sum(v >= 3.60 for v in h) > .1*len(h)
# ---- mains
def junctions(z):
    """{node: the ways that meet there} where corridors along and across the ship meet and at least three branches do"""
    g = R.net(z); return {n: {along(n, m) for m in g.neighbors(n)} for n in g if g.degree(n) > 1 and len({along(n, m) for m in g.neighbors(n)}) > 1}
def main_z(q, k, sy, d):
    """height above the floor: vacuum drains keep one height in a corridor, all others lie in their row"""
    return half(d, along(*k)) if sy == 'vac' else q['slot'][k][sy][1]
def ride(q, k, sy):
    """(the pipe a rider lies on, or None; height above a pipe that its riders take)"""
    E, sl = q['E'][k], q['slot'][k]; f = lambda t: od('raw' if t == 'raw2' else t, E[t]); u, h = sl[sy]; d = f(sy); near_ = [t for t in E if t != sy and t in sl and t != 'vac' and abs(sl[t][0]-u) < (f(t)+d)/2-.001]
    low = [t for t in near_ if sl[t][1] < h-.01]; over = [sl[t][1]+f(t)/2-h-d/2 for t in near_ if sl[t][1] > h+.01]; return (max(low, key=f) if low and h-d/2 > PF_Z[0]+.01 else None), max(over, default=0.)
def follow(D, k, off, h):
    """height a rider wants beside a point c of the corridor segment k: over the highest part of its pipe within h"""
    a, b, P, d = D[k]; a_ = np.array(a, float); e = np.subtract(b, a)/math.dist(a, b); I = [(min(u, v), max(u, v), p[2]) for p, r in zip(P, P[1:]) for u, v in [(float((np.array(p[:2])-a_)@e), float((np.array(r[:2])-a_)@e))] if abs(p[2]-r[2]) < .002]
    def f(pt): c = float((np.array(pt)-a_)@e); z_ = [z for u, v, z in I if v > c-h and u < c+h]; return (max(z_) if z_ else min(I, key=lambda i: min(abs(i[0]-c), abs(i[1]-c)))[2])+off
    return f
def steps(X_, P): return [x+1e-7*i for i, x in enumerate(X_)], [p[2] for p in P]
def crossing_z(q, k, sy, d, way):
    """height of a pipe where corridors cross: along the ship the row rises to 2.92, across the ship it sinks until its top is at 2.91; riders keep their place above their pipe"""
    f = lambda t: od('raw' if t == 'raw2' else t, q['E'][k][t]); sl = q['slot'][k]; u, h = sl[sy]
    if way == 'along': return min(h+HALF['along'][0]-PF_Z[0], 3.062-d/2)
    top = max(sl[t][1]+f(t)/2 for t in sl if t in q['E'][k] and abs(sl[t][0]-u) < (f(t)+d)/2 and t != 'vac'); return h-max(0., top-HALF['across'][1])
def mains(s, X):
    """all mains of both sets. Order: drains, which may not change their height, then from the thickest to the thinnest"""
    disc_ = lambda sy: 'F' if sy == 'spr' else 'P'
    out = {}
    for z, q in X['dk'].items():
        J = junctions(z); W = corridor_w(z); jobs = []; g = R.net(z)
        for sy in {s_ for e in q['E'].values() for s_ in e}:
            T = nx.DiGraph(); [T.add_edge(*k, length=math.dist(*k)) for k, e in q['E'].items() if sy in e]
            E_ = lane_ends(T, lambda a, b: q['slot'].get(key_(a, b), {}).get(sy, (LANE[0]+.3, 0))[0], 'length'); left = {frozenset(k): (k, v) for k, v in E_.items()}; U = T.to_undirected()
            def turn(k, n):
                """the pipe that goes on from the end n of edge k with the least bend, if it starts where this one ends"""
                (a, b), (p, w) = k; o, me, last = (a, w, p) if n == b else (b, p, w); best = None
                for m in U.neighbors(n):
                    f = left.get(frozenset((n, m)))
                    if m == o or f is None: continue
                    (c, e), (p2, w2) = f; s2, e2 = (p2, w2) if c == n else (w2, p2); v1, v2 = np.subtract(n, o)/math.dist(n, o), np.subtract(m, n)/math.dist(m, n); g_ = float(v1@v2)
                    if g_ > .8 and math.dist(s2, me) < .3 and (best is None or g_ > best[0]): best = (g_, m, s2, e2)
                return best
            for key0 in sorted(E_, key=lambda k: -math.dist(*k)):
                if frozenset(key0) not in left: continue
                (a, b), (p, w) = left.pop(frozenset(key0)); C_ = [(a, b, p, w)]
                for back in (False, True):
                    while True:
                        a, b, p, w = C_[0] if back else C_[-1]; f = turn(((b, a), (w, p)) if back else ((a, b), (p, w)), a if back else b)
                        if f is None: break
                        _, m, s2, e2 = f; n = a if back else b; left.pop(frozenset((n, m))); C_.insert(0, (m, n, e2, s2)) if back else C_.append((n, m, s2, e2))
                jobs.append((sy, C_, max(od('raw' if sy == 'raw2' else sy, q['E'][key_(c[0], c[1])][sy]) for c in C_)))
        rider = lambda j: sum(ride(q, key_(c[0], c[1]), j[0])[0] is not None for c in j[1]) > .5*len(j[1]); jobs = [(*j, rider(j)) for j in jobs]; jobs.sort(key=lambda j: (j[0] != 'vac', j[3], -j[2], j[0], j[1][0][0]))
        def lay(sy, C_, du=0., dry=False):
            if du: C_ = [(a, b, tuple(np.add(p, np.array(R.u_side(a, b))*du)), tuple(np.add(w, np.array(R.u_side(a, b))*du))) for a, b, p, w in C_]
            nm = NAME['raw' if sy == 'raw2' else sy]; tag = f'{ABB["raw" if sy == "raw2" else sy].strip()}-{q["no"]:02d}'; way_, at, seg = [], [0.], []
            for a, b, p, w in C_:
                k = key_(a, b); d = od('raw' if sy == 'raw2' else sy, q['E'][k][sy]); way = along(a, b)
                if way_: at.append(at[-1]+math.dist(way_[-1], p))
                x0 = at[-1]; way_ += [p, w]; at.append(x0+math.dist(p, w)); seg.append((x0, at[-1], z+main_z(q, k, sy, d), z+(half(d, way) if sy == 'vac' else crossing_z(q, k, sy, d, way)), d, (a, b, p, w), k))
            full, sq = [], []
            for x0, x1, base, hz, d, (a, b, p, w), k in seg:
                way = along(a, b); L = max(1e-9, x1-x0)
                for n in (a, b):
                    if n in J: r_ = max([W(n, m)/2 for m in g.neighbors(n) if along(n, m) != way] or [1.3])+.08+(.16 if (q['slot'][k][sy][1]-d/2 > PF_Z[0]+.01) == (way == 'along') and sy != 'vac' else 0.); o = x0+float(np.dot(np.subtract(n, p), np.subtract(w, p))/L); sq.append((o-r_, o+r_)); g.degree(n) > 2 and full.append((o-r_, o+r_, hz))
            mx = []                                                                    # where a pipe of mechanical dives across the row: the pipe may pass under it as in a crossing
            if sy != 'vac':
                for x0, x1, base, hz, d, (a, b, p, w), k in seg:
                    if math.dist(p, w) < .05: continue
                    body = LineString([p, w]).buffer(d/2+.01, cap_style=2); t = np.subtract(w, p)/math.dist(p, w)
                    for i in s.near(body, z+2.80, z+3.03, nm):
                        if s.P[i][4] != 'M' or 'air' in s.P[i][3]: continue
                        c = body.intersection(s.P[i][0])
                        if not c.is_empty: xs = [float(np.dot(np.subtract(v[:2], p), t)) for v in c.convex_hull.buffer(.001).exterior.coords]; max(xs)-min(xs) < 2.5 and mx.append((x0+min(xs)-.25, x0+max(xs)+.25))
            D = max(v[4] for v in seg); of = lambda x: next((v for v in seg if x <= v[1]+1e-9), seg[-1]); in_ = lambda x: any(u <= x <= v for u, v in sq); hi_ = z+3.062
            low = [float(v) for v in np.arange(z+2.62+D/2, hi_-D/2+.001, .02)]; mid_ = [float(v) for v in np.arange(z+2.70+D/2, hi_-D/2+.001, .02)]; norm = [float(v) for v in np.arange(z+2.86+D/2, max(hi_-D/2, z+2.861+D/2)+.001, .02)]
            if sy == 'vac': want = lambda x: of(x)[2]; lev = lambda x: [of(x)[2]]
            else: want = lambda x: next((h for u, v, h in full if u <= x <= v), of(x)[2]); lev = lambda x: low if in_(x) else mid_ if any(u <= x <= v for u, v in mx) else norm
            up = []; fol = {}
            for v in seg:
                on, over = (None, 0.) if sy == 'vac' else ride(q, v[6], sy); up += [over, 0.]; D_ = out.get((z, on), {}) if on else {}
                if v[6] in D_ and len(D_[v[6]][2]) > 1: fol[v[0]] = follow(D_, v[6], q['slot'][v[6]][sy][1]-q['slot'][v[6]][on][1], (v[4]+D_[v[6]][3])/2+.012)
            if du: fol = {}; up = [0.]*len(up); want = lambda x: next((z+half(D, along(*of(x)[6])) for u, v, h in full if u <= x <= v), z+3.055-D/2)
            if fol: want0 = want; pos = lambda v, x: np.add(v[5][2], np.multiply(np.subtract(v[5][3], v[5][2]), (x-v[0])/max(1e-9, v[1]-v[0]))); want = lambda x: (lambda v: fol[v[0]](pos(v, x)) if v[0] in fol else want0(x))(of(x))
            if max(up) > 0: lev0 = lev; cap = {v[0]: z+3.066-D/2-u for v, u in zip(seg, up[::2])}; lev = lambda x: (lambda L, c: [h for h in L if h <= c] or L[:1])(lev0(x), cap[of(x)[0]])
            pts = s.level_path(way_, D, nm, want, lev, up=up[:-1]); L_ = [0.]
            if dry: return s.total
            for u, v in zip(pts, pts[1:]): L_.append(L_[-1]+math.hypot(v[0]-u[0], v[1]-u[1]))
            for x0, x1, base, hz, d, (a, b, p, w), k in seg:                              # back into pieces, one for each corridor segment, with its own size
                P_ = [(*p, next((v[2] for v, x in zip(pts, L_) if x >= x0-1e-6), base))]; P_[0] = (*p, float(np.interp(x0+1e-4, *steps(L_, pts)))); P_ += [v for v, x in zip(pts, L_) if x0+1e-6 < x < x1-1e-6]+[(*w, float(np.interp(x1-1e-4, *steps(L_, pts))))]; s.put(disc_(sy), nm, tag, P_, d); out.setdefault((z, sy), {})[k] = (a, b, P_, d)
            return s.price_
        done = {}
        for turn_, rid in ((-1, False), (0, False), (1, False), (-1, True), (0, True), (1, True), (2, True), (3, True)):
            if turn_ < 0:
                for k_, (sy, C_, _, rd) in enumerate(jobs):
                    if rd == rid: n0, m0 = len(s.runs), len(s.P); c = lay(sy, C_); done[k_] = [c, n0, len(s.runs), m0, len(s.P)]
                continue
                                                # what still touches is taken out and laid again, now that the others stand; the one that moved last time goes last
            for k_ in sorted((k for k, v in done.items() if jobs[k][3] == rid and (v[0] > 1.5 or turn_ and s.touch(range(v[3], v[4])))), key=lambda k: (turn_ % 2 == 0)*2*k-k):
                sy, C_, _, _ = jobs[k_]; v = done[k_]
                if sy == 'vac': continue
                old = [s.runs[i] for i in range(v[1], v[2])]; s.dead.update(range(v[3], v[4]))
                for i in range(v[1], v[2]): s.runs[i] = None
                du = 0.
                if turn_ > 1:                                      # a thin pipe that finds no way over or under may leave its place in the row
                    us = [q['slot'][key_(c[0], c[1])][sy][0] for c in C_]; t_ = {0.: lay(sy, C_, dry=True)}
                    if t_[0.] > 4: t_.update({e: lay(sy, C_, e, True)+1.+abs(e) for e in np.arange(-.48, .481, .04).round(3).tolist() if e and min(us)+e > LANE[0]+.02 and max(us)+e < LANE[1]-.02})
                    du = min(t_, key=t_.get)
                n0, m0 = len(s.runs), len(s.P); c = lay(sy, C_, du); done[k_] = [c, n0, len(s.runs), m0, len(s.P)]
        s.runs = [r for r in s.runs if r is not None]
        for (z_, sy), M in out.items():                                                # where the ends of pipes of one system stand at different heights an upright joins them
            if z_ != z: continue
            E_ = [(np.array(P[i]), d) for a, b, P, d in M.values() for i in (0, -1)]; used = [False]*len(E_)
            for i in range(len(E_)):
                if used[i]: continue
                G_ = [j for j in range(len(E_)) if not used[j] and math.dist(E_[i][0][:2], E_[j][0][:2]) < .25]; [used.__setitem__(j, True) for j in G_]; h = [E_[j][0][2] for j in G_]
                if max(h)-min(h) > .03: j = max(G_, key=lambda j: E_[j][1]); d = min(E_[j][1] for j in G_); s.put(disc_(sy), NAME['raw' if sy == 'raw2' else sy], f'{ABB["raw" if sy == "raw2" else sy].strip()}-{q["no"]:02d}', [(*E_[i][0][:2], min(h)), (*E_[i][0][:2], max(h))], d)
    return out
def load_routes(f):
    """reads a route file; another set may be writing it at this moment, so it tries again for a minute"""
    import time
    for k in range(13):
        try: return json.load(open(f))
        except json.JSONDecodeError:
            if k == 12: raise
            time.sleep(5)
def keep(s, M):
    """leaves the runs of fire protection that were laid here for fire.py"""
    import pickle; pickle.dump(dict(runs=[r for d, r in s.runs if d == 'F'], M={k: v for k, v in M.items() if k[1] == 'spr'}, bad=s.bad), open(f'{HERE}/routes/.mains_F.pkl', 'wb'))
def kept():
    import pickle; f = f'{HERE}/routes/.mains_F.pkl'
    if not os.path.exists(f): raise SystemExit('routes/.mains_F.pkl is missing: run plumb.py first, it lays the mains of both sets')
    return pickle.load(open(f, 'rb'))
DRAIN_Z = (2.80, 2.92)            # lowest bottom of a vacuum drain: across the ship, along the ship
ENTRY = {}               # rooms without a corridor: where their pipes come in
def ent(r): return ENTRY.get(r.id) or entry(r)
key_ = lambda a, b: (a, b) if a <= b else (b, a)
def at_main(M, k, p):
    """(u-point, height) of a main beside the point p"""
    a, b, P, d = M[k]; c = np.array([q[:2] for q in P]); i = min(range(len(P)-1), key=lambda i: LineString(P[i:i+2]).distance(Point(p)) if math.dist(P[i][:2], P[i+1][:2]) > .01 else 9e9); q = on_line(p, P[i][:2], P[i+1][:2]); return np.array(q), (P[i][2]+P[i+1][2])/2
def side_u(a, b, q): n = np.array(R.u_side(a, b)); return float((np.array(q)-np.array(a))@n)
SLOTS = {'cw': 'cw', 'hw': 'hw', 'hwr': 'hwr', 'vac': 'drain', 'spr': 'sprinkler', 'air': 'gas', 'o2': 'gas', 'n2': 'gas', 'cond': 'drain', 'irr': 'cw', 'gd': 'drain', 'ma': 'gas', 'mv': 'gas'}
def room_branch(s, disc, M, r, z, sy, d, tag, shift=0., depth=.45):
    """one pipe from the main of its system into a room -> the point where it stands inside the wall, or None"""
    g = R.net(z); t = g.graph['tap'].get(r.id); D = M.get((z, sy), {})
    if t is None or not D: return None
    p = ent(r)[0]; c = [k for k in D if t in k] or [min(D, key=lambda k: LineString(k).distance(Point(p)))]; c.sort(key=lambda k: LineString(D[k][2][0][:2] and [D[k][2][0][:2], D[k][2][-1][:2]]).distance(Point(p)) if math.dist(D[k][2][0][:2], D[k][2][-1][:2]) > .01 else 9e9); best = None
    for k in c[:2]:
        q, h = at_main(D, k, p); pts = s.branch(r, z, k, side_u(*k, q), h-z, d, NAME[sy], B.SLOT[SLOTS[sy]]+shift, depth=depth)
        if pts and (best is None or s.cost < best[0]): best = (s.cost, pts, s.at_slot)
    if best is None: return end_wall(s, disc, D, c[0], r, z, sy, d, tag, B.SLOT[SLOTS[sy]]+shift, depth)
    s.put(disc, NAME[sy], tag, best[1], d); return best[1][-1]
def end_wall(s, disc, D, k, r, z, sy, d, tag, slot, depth):
    """a door at the end of a corridor, or away from it: up at the end of the main and straight on in the top layer"""
    p, n, t = ent(r); q, h = at_main(D, k, p); best = None; r_ = min(d/2, .0475); zt = z+TOPZ[1]-r_
    if (t[0]+t[1]*.577) < 0: t = -t
    for sl in (slot, -slot, slot+.12, slot-.12, slot+.3, slot-.3, slot+.55, slot-.55):
        e = p+t*sl+n*depth; w = p+t*sl-n*.12; a = np.array(q); c1 = a+n*float((w-a)@n)
        for P in ([(*a, h), (*a, zt), (*c1, zt), (*w, zt), (*e, zt)], [(*a, h), (*a, zt), (*(w-n*float((w-a)@n)), zt), (*w, zt), (*e, zt)]):
            c = sum(math.dist(u, v) for u, v in zip(P, P[1:]))*.3+abs(sl-slot)
            for u, v in zip(P, P[1:]):
                m = math.dist(u[:2], v[:2]); b_ = LineString([u[:2], v[:2]]).buffer(d/2-.003, cap_style=2) if m > .02 else Point(u[:2]).buffer(d/2)
                if math.dist(u, v) > .01: c += 8*len(s.near(b_, min(u[2], v[2])-(d/2 if m > .02 else 0)+.004, max(u[2], v[2])+(d/2 if m > .02 else 0)-.004, NAME[sy]))
            if best is None or c < best[0]: best = (c, P)
    s.put(disc, NAME[sy], tag, best[1], d); return best[1][-1]
ATIE = (4.80, -289.0, -310.8, 3.30)      # joint of the two aft tanks: x, y at FT-03-1, y at FT-03-2, height over deck 4 (under its deep beams)
FTIE, FDROP = 200, 150
# pipes between the fire tanks: tag, DN, system, points (x, y, deck, m above its floor). LV = level valve over the inlet, XV = motor valve behind it. The two pipes of 10TC10 run in the corridors of decks 11 and 12 between "out" and "in"
FTANK = [('Tie, deck 10', FTIE, [(-16.65, 182.31, 10, .42), (-12.53, 182.31, 10, .42)]), ('Tie, deck 11', FTIE, [(-17.95, 181.8, 11, .42), (-13.83, 181.8, 11, .42)]), ('Tie, deck 12', FTIE, [(-18.79, 177.0, 12, .42), (-14.86, 177.0, 12, .42), (-14.86, 178.45, 12, .42), (-13.08, 178.45, 12, .42), (-13.08, 179.77, 12, .42)]),
         ('LV-12-1', FDROP, [(-6.75, 177.0, 11, .35), (-7.53, 177.0, 11, .35), (-7.53, 177.0, 12, 3.435), (-6.73, 177.0, 12, 3.435), (-6.73, 177.0, 12, 2.95)]),
         ('LV-12-2', FDROP, [(-19.85, 178.4, 10, .35), (-21.11, 178.4, 10, .35), (-21.11, 178.4, 12, 3.435), (-21.11, 177.5, 12, 3.435), (-21.11, 177.5, 12, 2.95)])]
FLONG = [('LV-12-3', 11, [(-4.75, 241.3, 10, .35), (-2.15, 241.3, 10, .35), (-2.15, 243.5, 10, .35), (-2.15, 243.5, 11, 3.47), (-2.15, 244.2, 11, 3.47), (-2.15, 244.2, 11, 3.643)], [(-8.29, 174.4, 11, 3.643), (-8.29, 174.4, 12, 3.435), (-8.29, 176.0, 12, 3.435), (-6.73, 176.0, 12, 3.435), (-6.73, 176.0, 12, 2.95)]),
         ('LV-12-4', 12, [(-4.75, 241.0, 10, .35), (-1.95, 241.0, 10, .35), (-1.95, 243.45, 10, .35), (-1.95, 243.45, 12, 3.643), (-1.95, 243.68, 12, 3.643)], [(-9.13, 171.3, 12, 3.643), (-9.13, 176.6, 12, 3.643), (-9.13, 176.6, 12, 2.95)])]
SPINE_DN = 150                             # refill of the aft tanks: under the return main in the corridors, beside the sprinkler main in the spine
UNDER = 2.705                              # middle of the refill pipe over the floor where it leaves a riser room or enters a plant room: under all rows of the lane, which end at 2.80
FWD_OUT = (-6.777, -4.72, 198.40)          # its way out of the wet riser: x between the risers VS and VT, x between the last heating riser and the wall, y of the leg between them
AFT_OUT = -4.852                            # x of the refill pipe between the aft riser and the corridor: between the data riser and the heating return riser
AFT_ROW2 = -273.30                         # second row of pipes in the aft riser, 0.55 in front of the first and clear of the beam at -273.475
def at_deck(no): return {DK[z].no: z for z in DK}[no]
def fixed(s, X, extra):
    """pipes with a drawn route of their own: risers, tank pipes, pumped drains. They come first, the others make way. extra = [(name, tag, points, outside size)] of plumbing"""
    import plumb_calc as PC
    for nm, tag, pts, d in extra: s.put('P', nm, tag, pts, d)
    ab = lambda L: [(x, y, at_deck(n)+h) for x, y, n, h in L]; no = at_deck; f = 'F'; P13, W13 = PC.rpos('FP', 13), PC.rpos('WM', 13); b = by_id()['06RV04'].fp.bounds
    s.put(f, 'sprinkler', 'FP riser', PC.riser_pts('FP', no(3)+3., no(36)+.3), od('spr', 200)); s.put(f, 'water mist', 'WM riser', PC.riser_pts('WM', no(3)+3., no(36)+.3), .038); s.put(f, 'sprinkler', 'FP aft riser', [(b[0]+.35, AFT_ROW2, no(23)+.3), (b[0]+.35, AFT_ROW2, no(3)+3.)], od('spr', 150))
    for t, dn, L in FTANK: s.put(f, 'fire tank pipe', t, ab(L), od('spr', dn))
def refill(s):
    """the pipe that fills the aft tanks: down the wet riser, along deck 23 and the spine, up the aft riser, along deck 3 to the pump room -> {deck: points}"""
    import plumb_calc as PC
    d = od('spr', SPINE_DN); no = at_deck; f = 'F'; nm = 'fire refill'; x, y = PC.rpos('FP', 13); fx, fy = PC.rpos('FR', 13); b = by_id()['06RV04'].fp.bounds; ax_, ay = b[0]+.85, AFT_ROW2; out = {}
    for n, r0, r1 in ((23, '23EV01', '23SV06'), (3, '03RV04', '03RC03')):
        z = no(n); g = R.net(z); p = nx.shortest_path(g, g.graph['tap'][r0], g.graph['tap'][r1], weight='length'); T = nx.DiGraph(); [T.add_edge(u, v, length=math.dist(u, v)) for u, v in zip(p, p[1:])]; best = None
        for u in (.42, .30, .15, 0., -.12, .50, -.99):
            E_ = lane_ends(T, u, 'length'); way = [q for e in zip(p, p[1:]) for q in E_[e]]; lv = [z+h for h in np.arange(2.62+d/2, 3.062-d/2+.001, .02)]+([z+3.2] if u < -.7 else [])
            pts = s.level_path(way, d, nm, lambda x: z+2.95 if u > -.7 else z+3.2, lambda x: lv); c = s.total
            if best is None or c < best[0]: best = (c, pts, u)
        out[n] = best[1]; s.bad.append(('refill', n, best[2], round(best[0], 1)))
    a = out[23]; c = out[3]; z23, z3 = no(23), no(3); lo = UNDER; X1, X2, Y1 = FWD_OUT; v = AFT_OUT
    a = [(X2, *a[0][1:]), *[p for i, p in enumerate(a) if i and p[0] > X2+.01 or p[1] < a[0][1]-1]]; c = [(v, *c[0][1:]), *[p for p in c if p[0] > v+.01]]; V = a[-1]; U = c[0]; N = c[-1]; W = a[0]     # the corridor runs start beside the pipe that comes out of the riser room
    a[-1] = (v, V[1], V[2]) if abs(V[0]-v) < 1. else V
    s.put(f, nm, 'Refill riser', [(x, y+od('spr', 200)/2, no(13)+.35),          # welded to the side of the fire riser
         (fx, fy, no(13)+.35), (fx, fy, z23+lo), (X1, fy, z23+lo), (X1, Y1, z23+lo), (X2, Y1, z23+lo), (X2, W[1], z23+lo), W], d); s.put(f, nm, 'Refill, deck 23 and spine', a, d); s.put(f, nm, 'Refill, aft riser', [a[-1], (v, V[1], z23+lo), (v, ay+.5, z23+lo), (ax_, ay+.5, z23+lo), (ax_, ay, z23+lo), (ax_, ay, z3+lo), (ax_, ay+.5, z3+lo), (v, ay+.5, z3+lo), (v, U[1], z3+lo), U], d); s.put(f, nm, 'Refill, deck 3', [*c, (N[0], N[1], z3+lo)], d); return out
def fire_long(s, M):
    """both pipes of 10TC10 from the tank into the corridor below and from the corridor into 12TC03"""
    for t, n, a, b in FLONG:
        z = at_deck(n)
        if (z, 'fil') not in M: continue
        D = M[z, 'fil']; ab = lambda L: [(x, y, at_deck(m)+h) for x, y, m, h in L]
        for L, end in ((ab(a), False), (ab(b)[::-1], True)):
            e = L[-1]; k = min(D, key=lambda k: LineString([D[k][2][0][:2], D[k][2][-1][:2]]).distance(Point(e[:2])) if math.dist(D[k][2][0][:2], D[k][2][-1][:2]) > .01 else 9e9); q, h = at_main(D, k, e[:2]); d = D[k][3]
            r_ = L if e[2] > z+3.5 else [*L, (*e[:2], z+3.643)]; s.put('F', NAME['fil'], t, [*r_, (*q, z+3.643), (*q, h+d/2)], d)          # it ends on the top of the ring main, which plumbing draws
def clear_depth(s, r, d, z):
    """how far a branch goes into the room before it may step down: where a DB5 or DB6 beam starts right at the wall it steps down in the sleeve of the wall"""
    p, n, t = ent(r); n = np.array(n, float)/np.linalg.norm(n); c = np.array(r.fp.representative_point().coords[0]); n = n if (c-np.array(p))@n > 0 else -n
    beams = [q for q in S_BEAMS() if q[1] < z+3.6 < q[2]]
    for v in (.25, .18, .12, .06):
        g = Point(np.array(p)+n*v).buffer(d/2+.01)
        if not any(q[0].intersects(g) for q in beams): return v
    return .25
@__import__('functools').lru_cache(None)
def S_BEAMS():
    return [(LineString([q['pts'][0][:2], q['pts'][-1][:2]]).buffer(q['w']/2, cap_style=2), q['pts'][0][2]-q['h']/2, q['pts'][0][2]+q['h']/2) for q in load_routes(f'{HERE}/routes/S.json') if q['sys'][-3:] in ('DB5', 'DB6')]
def in_room(s, a, b, d, sy, z, start=None, tall=None, tag=''):
    """a level pipe above the ceiling of a room: top layer, under girders and beams DB5, DB6 at 3.42 to 3.52, points of the way"""
    if tall: base = tall; L = [base+v for v in (-.36, -.27, -.18, -.12, -.06, 0., .05)]
    else:
        r_ = d/2; base = z+(max(TOPZ[0]+r_, TOPZ[1]-r_) if d < .095 else TOPZ[1]-r_); L = [base, z+TOPZ[0]+r_, z+(TOPZ[0]+TOPZ[1])/2, *[z+v for v in np.arange(LOWZ[0]+min(r_, .05), max(LOWZ[1]-r_, LOWZ[0]+min(r_, .05))+.001, .01)], *[z+v for v in (3.53, 3.55, 3.57, 3.59) if 3.40+r_ < v < 3.6+r_]]
    return s.level(a, b, d, NAME[sy], lambda x: base, lambda x: L, start=start, tag=tag)
