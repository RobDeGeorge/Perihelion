"""Last step of the cable ways of set E: where two runs of the corridors still meet (crossings, skew corners, uprights beside other strands), one of them gets a short way around.
A run is cut open for 1 to 3 m on both sides of the place and joined again by the cheapest way through free space: right-angle pieces, few bends. Rule 5 of COORDINATION.md gives the heights: 2.80 to 3.695.
Only a way that leaves less overlap than before is taken. Points where another run joins stay where they are."""
import json, math, os, heapq, collections, functools, ctypes, tempfile, subprocess, shutil, numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, box
HERE = os.path.dirname(os.path.abspath(__file__)); LOW, TOP = 2.80, 3.695; EPS = .008; NOTE = {}
def upright(a, b): return math.dist(a[:2], b[:2]) < .02
def tidy(P):
    """without double points and points on a straight line"""
    o = []
    for p in P:
        p = [float(v) for v in p]
        if o and math.dist(o[-1], p) < .004: continue
        while len(o) > 1:
            a, b = np.subtract(o[-1], o[-2]), np.subtract(p, o[-1]); la, lb = np.linalg.norm(a), np.linalg.norm(b)
            if np.dot(a, b) > .9999995*la*lb: o.pop()
            else: break
        o.append(p)
    return o
def turned(r):
    """the pieces of a run: (a, b, across, high, flat). An upright of a ladder is as wide as the ladder across its way, and 75 mm along it"""
    P = r['pts']; w, h = (r['d'], r['d']) if 'd' in r else (r['w'], r['h']); o = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if upright(a, b):
            nb = [(P[j], P[j+1]) for j in (i-1, i+1) if 0 <= j < len(P)-1 and not upright(P[j], P[j+1])]; al = any(abs(p[0]-q[0]) > abs(p[1]-q[1]) for p, q in nb[:1]); o.append((a, b, *((h, w) if al and 'd' not in r else (w, h)), True))
        else: o.append((a, b, w, h, False))
    return o
def split(rs):
    """uprights that stand across the ship as runs of their own: a run has one width and one height"""
    out = []
    for r in rs:
        if 'd' in r or abs(r['w']-r['h']) < .005: out.append(r); continue
        cur = [r['pts'][0]]
        for a, b, w, h, up in turned(r):
            if up and w != r['w']:
                if len(cur) > 1: out.append({**r, 'pts': cur})
                out.append({**r, 'pts': [a, b], 'w': w, 'h': h}); cur = [b]
            else: cur.append(b)
        if len(cur) > 1: out.append({**r, 'pts': cur})
    return out
def shapes(r): return [(box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2) if up else LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2), min(a[2], b[2])-(0 if up else h/2), max(a[2], b[2])+(0 if up else h/2)) for a, b, w, h, up in turned(r)]
def deep(g, q):
    x = g.intersection(q)
    if x.is_empty or x.area < 1e-4: return 0.
    c = list(x.minimum_rotated_rectangle.exterior.coords) if x.minimum_rotated_rectangle.geom_type == 'Polygon' else []; return min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) if c else 0.
def join(rs):
    """pieces of one strand that end in the same point become one run"""
    rs = [dict(r) for r in rs]; key = lambda r: (r['sys'], r['tag'].split('/')[0] if r['tag'].split('/')[-1] not in ('in', 'out', 'spine') else r['tag'], r.get('d'), r.get('w'), r.get('h')); q = lambda p: tuple(round(v, 2) for v in p)
    while True:
        at = collections.defaultdict(list)
        for i, r in enumerate(rs): [at[key(r), q(r['pts'][e])].append((i, e)) for e in (0, -1)]
        gone = set()
        for v in at.values():
            if len(v) != 2 or v[0][0] == v[1][0] or v[0][0] in gone or v[1][0] in gone: continue
            (i, e), (j, f) = v; a, b = rs[i]['pts'], rs[j]['pts']; a = a if e == -1 else a[::-1]; b = b if f == 0 else b[::-1]; tag = min((rs[k]['tag'] for k in (i, j)), key=lambda t: (',' in t, len(t), t)); rs[i] = {**rs[i], 'tag': tag, 'pts': a+b[1:]}; gone |= {i, j}; rs[j] = None
        if not gone: break
        rs = [r for r in rs if r]
    return [{**r, 'pts': tidy(r['pts'])} for r in rs if len(tidy(r['pts'])) > 1]
class World:
    def __init__(s, rs, fixed):
        s.rs = rs; g = [(q, i) for i, r in enumerate(fixed) for q in shapes(r)]; s.fg = [q[0][0] for q in g]; s.fa = np.array([q[0][1] for q in g]); s.fb = np.array([q[0][2] for q in g]); s.fid = [(fixed[i]['sys'], fixed[i]['tag'], 'd' in fixed[i] and fixed[i]['d'] <= .11, fixed[i].get('steel')) for _, i in g]; s.ft = STRtree(s.fg); s.sh = [shapes(r) for r in rs]; s.bb = [s._bb(q) for q in s.sh]; s.out = np.array([s._all(q) for q in s.bb])
    def _all(s, q): return (*q[:, :2].min(0), *q[:, 2:4].max(0), q[:, 4].min(), q[:, 5].max())
    def _bb(s, q): return np.array([(*g.bounds, a, b) for g, a, b in q])
    def set(s, i, r): s.rs[i] = r; s.sh[i] = shapes(r); s.bb[i] = s._bb(s.sh[i]); s.out[i] = s._all(s.bb[i])
    def near(s, b, skip):
        """shapes of other systems in a box (x0, y0, x1, y1, z0, z1)"""
        me = s.rs[skip]; o = []
        O = s.out
        for i in np.nonzero((O[:, 0] < b[2]) & (O[:, 2] > b[0]) & (O[:, 1] < b[3]) & (O[:, 3] > b[1]) & (O[:, 4] < b[5]) & (O[:, 5] > b[4]))[0].tolist():
            B = s.bb[i]
            if i == skip or s.rs[i]['sys'] == me['sys'] or s.rs[i]['tag'] == me['tag']: continue
            for k in np.nonzero((B[:, 0] < b[2]) & (B[:, 2] > b[0]) & (B[:, 1] < b[3]) & (B[:, 3] > b[1]) & (B[:, 4] < b[5]) & (B[:, 5] > b[4]))[0]: o.append((*s.sh[i][k], i, int(k)))
        for k in s.ft.query(box(*b[:4])) if len(s.fg) else ():
            if s.fa[k] < b[5] and s.fb[k] > b[4] and not (s.fid[k][3] and 'd' in me): o.append((s.fg[k], s.fa[k], s.fb[k], -1, int(k)))
        return o
    def hits(s, i, sh=None, bb=None):
        """[(depth, my piece, other run or -1, its piece, x, y)]"""
        sh = s.sh[i] if sh is None else sh
        if not sh: return []
        bb = s._bb(sh) if bb is None else bb; all_ = s.near((bb[:, 0].min(), bb[:, 1].min(), bb[:, 2].max(), bb[:, 3].max(), bb[:, 4].min(), bb[:, 5].max()), i); o = []
        if not all_: return o
        A = np.array([(*q[0].bounds, q[1], q[2]) for q in all_])
        for n, (g, a, b) in enumerate(sh):
            x0, y0, x1, y1 = g.bounds
            for k in np.nonzero((A[:, 0] < x1) & (A[:, 2] > x0) & (A[:, 1] < y1) & (A[:, 3] > y0) & (A[:, 4] < b-EPS) & (A[:, 5] > a+EPS))[0]:
                q = all_[k]; d = min(b, q[2])-max(a, q[1]); d = min(d, deep(g, q[0]))
                if d > EPS: c = g.intersection(q[0]).centroid; o.append((d, n, q[3], q[4], c.x, c.y))
        return o
def cut(P, x, y, back, fwd, z=None):
    """a run open around (x, y): (points before, start, end, points after)"""
    L = [0.]; [L.append(L[-1]+math.dist(a, b)) for a, b in zip(P, P[1:])]; ls = LineString([p[:2] for p in P]); best = None
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = LineString([a[:2], b[:2]]).distance(shapely.Point(x, y)) if not upright(a, b) else math.dist(a[:2], (x, y))
        if best is None or d < best[0]-1e-6: v = np.subtract(b, a)[:2]; t = float(np.dot(np.subtract((x, y), a[:2]), v)/max(np.dot(v, v), 1e-9)) if not upright(a, b) else .5; best = (d, L[i]+min(1, max(0, t))*(L[i+1]-L[i]))
    at = lambda s: next(((np.array(P[i])+(np.array(P[i+1])-P[i])*((s-L[i])/max(L[i+1]-L[i], 1e-9))), i) for i in range(len(P)-1) if s <= L[i+1]+1e-9)
    s0, s1 = max(0., best[1]-back), min(L[-1], best[1]+fwd); (p, i), (q, j) = at(s0), at(s1); return P[:i+1]+[list(p)], list(p), list(q), [list(q)]+P[j+1:], P[i+1:j+1]
def way(W, i, a, b, frame, z0, old, step=.08, low=LOW, pad=1.0, cap=500000):
    """cheapest right-angle way of run i from a to b"""
    r = W.rs[i]; w, h = (r['d'], r['d']) if 'd' in r else (r['w'], r['h']); d = np.array(frame); n = np.array((-d[1], d[0])); o = np.array(a[:2]); f = lambda p: (float((np.array(p[:2])-o)@d), float((np.array(p[:2])-o)@n)); B = [f(q) for q in (a, b, *old)]
    fb = f(b); x0, x1, y0, y1 = min(q[0] for q in B)-.3, max(q[0] for q in B)+.3, min(q[1] for q in B)-pad, max(q[1] for q in B)+pad; cs = [o+d*u+n*v for u in (x0, x1) for v in (y0, y1)]; pl = max(w, h)/2 if 'd' in r else w/2
    ob = W.near((min(c[0] for c in cs)-.3, min(c[1] for c in cs)-.3, max(c[0] for c in cs)+.3, max(c[1] for c in cs)+.3, z0+low-.1, z0+TOP+.1), i); U, V, H = [], [], []
    for g, lo, hi, *_ in ob:                                                                        # lines of the grid just beside every obstacle
        e = np.array([f(q) for q in g.exterior.coords]) if g.geom_type == 'Polygon' else None
        if e is None: continue
        (u0, v0), (u1, v1) = e.min(0), e.max(0); U += [u0-pl-.01, (u0+u1)/2, u1+pl+.01] if u1-u0 < 1.2 else []; V += [v0-pl-.01, (v0+v1)/2, v1+pl+.01] if v1-v0 < 1.2 else []; H += [lo-z0-h/2-.006, hi-z0+h/2+.006]
    def axis(must, more, lo, hi, st, least):
        q = list(dict.fromkeys(round(v, 4) for v in must))
        for v in [*sorted(more), *np.arange(lo, hi+1e-9, st)]:
            if lo-1e-9 <= v <= hi+1e-9 and all(abs(v-x) >= least for x in q): q.append(float(v))
        return np.array(sorted(q))
    X, Y, Z = axis([0., fb[0]], U, x0, x1, step, .03), axis([0., fb[1]], V, y0, y1, step, .025), axis([a[2]-z0, b[2]-z0], H, low+h/2, TOP-h/2, .06, .014)
    nx, ny, nz = len(X), len(Y), len(Z)
    if nx*ny*nz > cap: return None
    XX, YY = np.meshgrid(X, Y, indexing='ij'); wx, wy = o[0]+XX*d[0]+YY*n[0], o[1]+XX*d[1]+YY*n[1]; C = np.zeros((nx, ny, nz), np.float32)
    for g, lo, hi, *_ in ob:
        k = np.nonzero((Z+z0+h/2 > lo+.004) & (Z+z0-h/2 < hi-.004))[0]
        if not len(k): continue
        m = shapely.contains_xy(shapely.buffer(g, pl-.002, join_style='mitre'), wx, wy)
        if m.any(): C[:, :, k] += m[:, :, None]*1.
    ix = lambda A, v: int(np.argmin(abs(A-v))); S = (ix(X, 0.), ix(Y, 0.), ix(Z, a[2]-z0)); T = (ix(X, fb[0]), ix(Y, fb[1]), ix(Z, b[2]-z0)); C[S] = min(C[S], 1); ref = [(q[0], q[1], (p[2]-z0)) for q, p in zip(B[2:], old)]
    P = search(C, X, Y, Z, S, T); return P and [[o[0]+X[q[0]]*d[0]+Y[q[1]]*n[0], o[1]+X[q[0]]*d[1]+Y[q[1]]*n[1], z0+Z[q[2]]] for q in P]
C_CODE = r"""
#include <stdlib.h>
#include <math.h>
typedef struct {double e, v; int s;} H;
static int up(H *q, int n, H x) {int i = n; while (i) {int p = (i-1)/2; if (q[p].e <= x.e) break; q[i] = q[p]; i = p;} q[i] = x; return n+1;}
static int down(H *q, int n) {H x = q[--n]; int i = 0; for (;;) {int c = 2*i+1; if (c >= n) break; if (c+1 < n && q[c+1].e < q[c].e) c++; if (q[c].e >= x.e) break; q[i] = q[c]; i = c;} if (n) q[i] = x; return n;}
int way(const float *c, const double *X, const double *Y, const double *Z, int nx, int ny, int nz, int s, int t, double full, double bend, int *out, int most) {
  int N = nx*ny*nz, n = 0, cap = 1<<16, end = -1, k; double *b = malloc(sizeof(double)*N*7); int *pre = malloc(sizeof(int)*N*7); H *q = malloc(sizeof(H)*cap), x;
  for (k = 0; k < N*7; k++) {b[k] = 1e18; pre[k] = -1;}
  int tx = t/(ny*nz), ty = t/nz%ny, tz = t%nz; x.e = x.v = 0; x.s = s*7+6; b[x.s] = 0; n = up(q, n, x);
  while (n) {
    x = q[0]; n = down(q, n); int p = x.s/7, m = x.s%7; if (b[x.s] < x.v-1e-9) continue; if (p == t) {end = x.s; break;}
    int i = p/(ny*nz), j = p/nz%ny, l = p%nz;
    for (k = 0; k < 6; k++) {
      if (m < 6 && k == (m^1)) continue;
      int a = i+(k == 0)-(k == 1), d = j+(k == 2)-(k == 3), f = l+(k == 4)-(k == 5); if (a < 0 || a >= nx || d < 0 || d >= ny || f < 0 || f >= nz) continue;
      int g = (a*ny+d)*nz+f; double w = fabs(X[a]-X[i])+fabs(Y[d]-Y[j])+fabs(Z[f]-Z[l]), v = x.v+w*(1+full*c[g])+(m < 6 && m != k ? bend : 0)+.3*c[g]; int u = g*7+k;
      if (v < b[u]-1e-9) {b[u] = v; pre[u] = x.s; if (n+1 >= cap) {cap *= 2; q = realloc(q, sizeof(H)*cap);} H y; y.v = v; y.s = u; y.e = v+fabs(X[a]-X[tx])+fabs(Y[d]-Y[ty])+fabs(Z[f]-Z[tz]); n = up(q, n, y);}
    }}
  int r = 0; while (end >= 0 && r < most) {out[r++] = end/7; end = pre[end];}
  free(b); free(pre); free(q); return r;}
"""
@functools.lru_cache(None)
def quick():
    """the search in C, about 50 times as fast; None without a compiler"""
    try:
        d = tempfile.mkdtemp(); open(d+'/w.c', 'w').write(C_CODE); subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-o', d+'/w.so', d+'/w.c', '-lm'], check=True, capture_output=True); f = ctypes.CDLL(d+'/w.so').way; shutil.rmtree(d); return f
    except Exception: return None
FULL, BEND = 30., .35                                                                               # cost of 1 m through something else, and of a bend, in m
def search(C, X, Y, Z, S, T):
    """cheapest way over the grid from S to T: [(i, j, k)]"""
    nx, ny, nz = C.shape; f = quick()
    if f:
        D_ = ctypes.POINTER(ctypes.c_double); a = [np.ascontiguousarray(v, float) for v in (X, Y, Z)]; C = np.ascontiguousarray(C, np.float32); out = (ctypes.c_int*20000)(); n = f(C.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), *[v.ctypes.data_as(D_) for v in a], nx, ny, nz, int((S[0]*ny+S[1])*nz+S[2]), int((T[0]*ny+T[1])*nz+T[2]), ctypes.c_double(FULL), ctypes.c_double(BEND), out, 20000); return [(v//(ny*nz), v//nz%ny, v%nz) for v in out[:n]][::-1] or None
    c = C.tolist(); Xl, Yl, Zl = X.tolist(), Y.tolist(), Z.tolist(); D = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); best = {}; Q = [(0., 0., S, -1)]; pre = {}; tx, ty, tz = X[T[0]], Y[T[1]], Z[T[2]]; n_ = 0
    while Q:
        e, v, p, k = heapq.heappop(Q)
        if best.get((p, k), 9e9) < v-1e-9: continue
        if p == T: break
        n_ += 1
        if n_ > 150000: return None
        for m, (u1, u2, u3) in enumerate(D):
            if k >= 0 and m == k ^ 1: continue
            q = (p[0]+u1, p[1]+u2, p[2]+u3)
            if not (0 <= q[0] < nx and 0 <= q[1] < ny and 0 <= q[2] < nz): continue
            l = abs(Xl[q[0]]-Xl[p[0]])+abs(Yl[q[1]]-Yl[p[1]])+abs(Zl[q[2]]-Zl[p[2]]); t = v+l*(1+FULL*c[q[0]][q[1]][q[2]])+(BEND if m != k and k >= 0 else 0)+.3*c[q[0]][q[1]][q[2]]
            if t < best.get((q, m), 9e9)-1e-9: best[q, m] = t; pre[q, m] = (p, k); heapq.heappush(Q, (t+abs(Xl[q[0]]-tx)+abs(Yl[q[1]]-ty)+abs(Zl[q[2]]-tz), t, q, m))
    else: return None
    P = [p]; st = (p, k)
    while st in pre: st = pre[st]; P.append(st[0])
    return P[::-1]
def refine(z, rs, fixed, still=(), say=None, low=LOW):
    """runs of one deck without the overlaps that a short way around can take away. fixed: runs of the other sets"""
    rs = join(rs); W = World(rs, fixed); dead = collections.Counter()
    ends = [(np.array(p), r['sys'], i) for i, r in enumerate(rs) for p in (r['pts'][0], r['pts'][-1])]
    def keeps(i, old, new):
        """do the other runs of this strand still reach it"""
        g, q = (LineString([p[:2] for p in P]) if len(P) > 1 and any(not upright(a, b) for a, b in zip(P, P[1:])) else shapely.Point(P[0][:2]) for P in (old, new)); z_ = lambda P, e: min((abs(e[2]-(a[2]+b[2])/2) for a, b in zip(P, P[1:]) if (LineString([a[:2], b[:2]]) if not upright(a, b) else shapely.Point(a[:2])).distance(shapely.Point(e[:2])) < .3), default=9)
        for e, sy, j in ends:
            if j == i or sy != rs[i]['sys']: continue
            p = shapely.Point(e[:2]); d0 = g.distance(p)
            if d0 < .20 and z_(old, e) < .25 and (q.distance(p) > d0+.06 or z_(new, e) > z_(old, e)+.06): return False
        return True
    def trouble():
        o = {}
        for i in range(len(rs)):
            for d, n, j, k, x, y in W.hits(i):
                key = (min(i, j), max(i, j), round(x), round(y))
                if d > .0095 and dead[key] < 2 and (key not in o or d > o[key][0]): o[key] = (d, i, j, x, y)
        return sorted(o.items(), key=lambda q: (dead[q[0]], -q[1][0]))
    size = lambda i: rs[i].get('d') or max(rs[i]['w'], rs[i]['h']); first = None
    for turn in range(12):
        todo = trouble(); first = len(todo) if first is None else first
        if not todo: break
        did = 0
        for key, (d, i, j, x, y) in todo:
            cand = sorted((k for k in {i, j} if k >= 0 and not rs[k]['tag'].startswith(tuple(still) or ('?',))), key=lambda k: (0 if 'd' in rs[k] else 2 if rs[k]['sys'].startswith('busway') else 1, size(k))); done = False; now = [q for q in W.hits(i) if q[2] == j and math.hypot(q[4]-x, q[5]-y) < 1.]
            if not now: continue
            for reach in ((.7, .7), (1.3, 1.3), (2.2, 2.2), (1., 3.), (3., 1.), (9., 9.), (25., 25.)):
                for k in cand:
                    if reach[0] > 5 and rs[k]['sys'].startswith('busway'): continue
                    P = rs[k]['pts']; pre, a, b, post, mid = cut(P, x, y, *reach)
                    seg = [(p, q) for p, q in zip([a, *mid, b], [*mid, b]) if not upright(p, q)]
                    if not seg or math.dist(a[:2], b[:2]) < .1: continue
                    if not all(z+low-.03 < p[2] < z+TOP+.02 for p in (a, b)): continue
                    m = max(seg, key=lambda s: math.dist(s[0][:2], s[1][:2])); v = np.subtract(m[1], m[0])[:2]; v = v/np.linalg.norm(v)
                    old = {**rs[k], 'pts': [a, *mid, b]}; new = way(W, k, a, b, v, z, [a, *mid, b], .08 if reach[0] < 5 else .3, low)
                    if not new: continue
                    full = {**rs[k], 'pts': tidy(pre+new+post)}; cost = lambda r: sum(.01+q[0] for q in W.hits(k, shapes(r))); c0, c1 = cost(rs[k]), cost(full)
                    if c1 < c0-.009 and keeps(k, old['pts'], new): W.set(k, full); done = True; did += 1; break
                if done: break
            if not done: dead[key] += 1
        if not did and all(v > 1 for v in dead.values()): break
    NOTE[z] = (first, len({(min(i, h[2]), max(i, h[2])) for i in range(len(rs)) for h in W.hits(i) if h[0] > .0095}))
    if say: say(z, NOTE[z])
    return split([{**r, 'pts': [[round(v, 3) for v in p] for p in r['pts']]} for r in W.rs])
