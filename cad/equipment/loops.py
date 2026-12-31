"""Pipes of the cooling loops: condenser water from the chillers and the cold machines to the exchangers outside, and ammonia from there to the radiators. Ways: cad/routes/M.json (set M, M-254, M-261), with the changes in ways(). Own design: walls, bends, holders, growth.
Stress: frame of beams with soft elbows, formulas and limits of the ASME B31.3 kind from memory. An engineer has to check it.
usage: ROUTES=folder of the routes  python loops.py   (NOSTEP=1: checks only)   writes step/loops_{ammonia,water_aft,water_fore}.step, loops_{mass,holders}.csv"""
from kit import *
import json, numpy as np, functools
D_ = os.environ.get('ROUTES') or f'{HERE}/../routes'; BAD = []; G9 = 1.10*9.81; SIDE = 1.0; E_, AL_, SH = 193e9, 16.5e-6, 115e6      # 304L: modulus, growth, allowed stress
MAT.update({'steel 304L': MAT['steel 304L'], 'insulation, foam in a steel sheet': (90., (.86, .87, .88)), 'holder, steel 304L': (7900., (.50, .54, .58))})
# diameter of the route -> steel pipe: outer diameter, wall; the rest is insulation
WATER = {.323: (.273, .0063), .273: (.273, .0063), .269: (.2191, .0059), .219: (.2191, .0059), .248: (.1683, .0045), .24: (.1397, .0040), .154: (.1143, .0036), .189: (.0889, .0032), .129: (.0889, .0032), .116: (.0761, .0029)}
AMM = {.456: (.4064, .010), .373: (.3239, .008), .268: (.2191, .0063)}
FLUID = dict(ammonia=dict(rho=590., p=4.0e6, dT=110., rare=130.), water=dict(rho=1010., p=1.6e6, dT=60., rare=130.), inside=dict(rho=1010., p=1.6e6, dT=30., rare=30.))      # design pressure; every day; empty and cold, seldom
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
def ways():
    """[(net, tag, points, route diameter)]; a net is what hangs together: flow or return"""
    o = []
    for r in json.load(open(f'{D_}/M.json')):
        s, t = r['sys'], r['tag']
        if not s.startswith(('ammonia', 'condenser water')): continue
        P = [tuple(p) for p in r['pts']]; nm = ('flow' if 'flow' in s else 'return'); P = [p for i, p in enumerate(P) if not i or math.dist(p, P[i-1]) > 1e-3]
        if t[:3] == 'CWA' and abs(P[0][2] % 1-.204) < .01: P[0] = (*P[0][:2], round(P[0][2]-.08, 3))                      # the flanges of the aft chillers lie 80 mm lower
        if t[:3] == 'CWH' and len(P) > 10: k0 = next(i for i, p in enumerate(P) if p[1] > -354); P = [(*p[:2], P[k0][2]) if p[2] > 40 and p[1] < -354 else p for p in P]      # the hull has a step of 1.7 m at y -354: over it from the riser on
        if t[:3] == 'CWH' and nm == 'return' and len(P) > 10: k = max(range(2), key=lambda i: P[i][2]); P[k] = (*P[k][:2], round(P[k][2]+.4, 3))      # head of the riser 0.4 m higher: 29 mm over the other pipe is too near for pipes that move
        if t == 'JHW-P' and nm == 'flow': P = [(-34.3, *p[1:]) if math.dist(p[:2], (-34.25, -260.35)) < .01 else p for p in P]      # M-262: the third compressor stands 50 mm beside the end of this line
        if t[:3] == 'CWH':                                                                                                  # M-254 has the pairs at y -363.9 and -363.3, through the lead exchangers: here 3.2 m further aft (set M agrees)
            e = 1 if t == 'CWH-S' else -1; yo, yn = (-363.3, -366.5) if nm == 'flow' else (-363.9, -367.1); z = -15.5 if nm == 'flow' else -16.2
            if len(P) > 10: x = 75.7*e if nm == 'flow' else 76.4*e; P = [(x, yn, z), (x, yo, z)]+([(76.4*e, yo, z)] if nm == 'flow' else [])+P[1:]
            elif len(P) == 2 and P[0][0]*e > 77 and P[1][0]*e > 77: P = [(P[0][0], ((-364.9, -366.2) if e > 0 else (-364.3, -363.0))[nm == 'return'], z), P[1]]      # the line along the hull side starts at the first compressor; the branch to P1 begins 0.9 m beside M's line
            else: P = [(p[0], yn, p[2]) if abs(p[1]-yo) < 1e-3 else p for p in P]
        o.append((f"{'ammonia' if t[:3] == 'NH3' else t} {nm}", t, P, r['d']))
    return o
def size(net, d): return (AMM if net[:3] == 'amm' else WATER)[d]
def kind(net): return 'ammonia' if net[:3] == 'amm' else 'inside' if net[:3] == 'CWF' else 'water'
def on(p, a, b):
    a, b, p = map(np.array, (a, b, p)); d = b-a; t = float(np.clip((p-a)@d/(d@d), 0, 1)); return float(np.linalg.norm(p-a-t*d)), t
def nets():
    N = {}
    for n, t, P, d in ways(): N.setdefault(n, []).append((t, P, d))
    for n, L in N.items():                                                     # put the points in where another pipe joins
        for i, (t, P, d) in enumerate(L):
            Q = [P[0]]
            for a, b in zip(P, P[1:]):
                at = []
                for j, (_, R, e) in enumerate(L):
                    if j != i:
                        for q in (R[0], R[-1]):
                            g, s = on(q, a, b)
                            if g < .02 and 1e-3 < s*math.dist(a, b) < math.dist(a, b)-1e-3: at.append((s, tuple(q)))
                Q += [q for k, (s, q) in enumerate(sorted(at)) if not k or math.dist(q, Q[-1]) > .01]+[b]
            L[i] = (t, [q for k, q in enumerate(Q) if not k or math.dist(q, Q[k-1]) > 1e-3], d)
    return N
# ---------------------------------------------------------------- frame
key = lambda p: tuple(round(float(v), 2) for v in p)
GRID = (([-262+.8*k for k in (5, 12, 18, 25, 32, 38, 45, 52, 58, 65, 72, 78, 85)], 1, -226.), ([-31.2, -26., -20.8, -15.6, -10.4, -5.2, 0., 5.2, 10.4, 15.6, 20.8, 26., 31.2, 35.9], 2, 0.))      # jump hall pair: both pipes held at the same places, one bracket on wall SW3 for both, along y on its ribs (every 0.80 m from y -262); axis, place of the stop
def grid(name, a, b):
    """places of the holders along the long pieces of the jump hall pair, m from a; and of the stop"""
    l = math.dist(a, b)
    for G, k, m in GRID:
        if name[:3] == 'JHW' and l > 60 and abs(b[k]-a[k]) > .99*l: e = 1 if b[k] > a[k] else -1; return sorted((g-a[k])*e for g in G if .3 < (g-a[k])*e < l-.3), (m-a[k])*e
    return [], None
class Net:
    def __init__(s, name, L):
        s.name, s.L = name, L; s.f = FLUID[kind(name)]; s.X, s.id, s.el = [], {}, []; s.straight = []; deg = {}; dirs = {}
        for t, P, d in L:
            for a, b in zip(P, P[1:]):
                for p, q in ((a, b), (b, a)): dirs.setdefault(key(p), []).append((np.array(q)-np.array(p))/math.dist(p, q)); deg[key(p)] = deg.get(key(p), 0)+1
        s.deg, s.dirs = deg, dirs; s.tee = {k for k, v in deg.items() if v > 2}; s.bend = {k: math.acos(np.clip(-v[0]@v[1], -1, 1)) for k, v in dirs.items() if len(v) == 2}; s.bend = {k: a for k, a in s.bend.items() if a > .03}; s.end = {k for k, v in deg.items() if v == 1}
        for t, P, d in L:
            od, w = size(name, d); piece = [P[0]]
            for a, b in zip(P, P[1:]):
                l = math.dist(a, b); Re = 1.5*od; u = (np.array(b)-np.array(a))/l; ca = min(Re, .4*l) if key(a) in s.bend else 0; cb = min(Re, .4*l) if key(b) in s.bend else 0
                n = max(1, math.ceil((l-ca-cb)/.75)); S = [0.]+([ca] if ca else [])+[ca+(l-ca-cb)*k/n for k in range(1, n+1)]+([l] if cb else []); g_ = grid(name, a, b)[0]; S = sorted([v for v in S if v in (0., l) or (ca and v == ca) or all(abs(v-q) > .25 for q in g_)]+g_); I = [s.node(np.array(a)+u*v) for v in S]
                for k in range(len(I)-1): el = 1 if (ca and k == 0) or (cb and k == len(I)-2) else 0; s.el.append((I[k], I[k+1], od, w, d, el, Re))
                s.straight.append((a, b, od, w, d, [(I[k], S[k]) for k in range(len(I))]))
        s.X = np.array(s.X); s.sup = {}; s.hose = {(a, b) for a, b, od, w, d, el, Re in s.el if name[:3] == 'JHW' and d < .2}      # hoses at the compressors of the jump drive hall
    def pieces(s):
        """into how many parts the net falls, and ends that meet nothing though they should"""
        n = list(range(len(s.X)))
        def f(i):
            while n[i] != i: i = n[i]
            return i
        for a, b, *_ in s.el: n[f(a)] = f(b)
        return len({f(i) for e in s.el for i in e[:2]})
    def node(s, p):
        k = tuple(round(float(v), 3) for v in p)
        k2 = next((q for q in (k,) if q in s.id), None)
        if k2 is None:
            for q, i in s.id.items():
                if math.dist(q, k) < .012: s.id[k] = i; return i
            s.id[k] = len(s.X); s.X.append(np.array(p, float))
        return s.id[k]
    def solve(s, cases, springs):
        """cases: name -> (part of the growth in K for each beam, or None, and push in g along x, y, z); springs: spring hangers count as stiff (weight only)"""
        import scipy.sparse as sp, scipy.sparse.linalg as sl; n = 6*len(s.X)
        if not hasattr(s, 'base'):
            I, J, V, s.K = [], [], [], []
            for a, b, od, w, d, el, Re in s.el:
                r = (od-w)/2; A = pi*(od-w)*w; Iy = pi*r**3*w; k_ = max(1., 1.65*r*r/(w*Re)) if el else 1.; x = s.X[b]-s.X[a]; l = np.linalg.norm(x); u = x/l; h = np.array((0, 0, 1.)) if abs(u[2]) < .9 else np.array((1., 0, 0)); v = np.cross(h, u); v /= np.linalg.norm(v); R = np.array((u, v, np.cross(u, v))); T = np.kron(np.eye(4), R); EI = E_*Iy/(k_ if (a, b) not in s.hose else 150.); GJ = E_/2.6*2*Iy; EA = E_*A; K = np.zeros((12, 12))
                for i, j, q in ((0, 6, EA/l), (3, 9, GJ/l)): K[i, i] += q; K[j, j] += q; K[i, j] -= q; K[j, i] -= q
                for (p, q, g) in ((1, 5, 1), (2, 4, -1)):
                    D = [p, q, p+6, q+6]; K[np.ix_(D, D)] += EI/l**3*np.array([[12, 6*l*g, -12, 6*l*g], [6*l*g, 4*l*l, -6*l*g, 2*l*l], [-12, -6*l*g, 12, -6*l*g], [6*l*g, 2*l*l, -6*l*g, 4*l*l]])
                D = [6*a+i for i in range(6)]+[6*b+i for i in range(6)]; Kg = T.T@K@T; I += np.repeat(D, 12).tolist(); J += np.tile(D, 12).tolist(); V += Kg.ravel().tolist(); m = A*7900+pi*(od/2-w)**2*s.f['rho']+(pi*(d*d-od*od)/4*90+.0006*pi*d*7900 if d > od+.01 else 0)
                s.K.append((D, T, K, od, w, el, Re, a, b, m, R, l, EA))
            s.base = (I, J, V)
        I, J, V = map(list, s.base); F = {c: np.zeros(n) for c in cases}; s.fix = getattr(s, 'fix', {})
        for c, (dT, g) in cases.items():
            s.fix[c] = []
            for e, (D, T, K, od, w, el, Re, a, b, m, R, l, EA) in enumerate(s.K):
                fe = np.zeros(12)
                if g is not None:
                    ql = R@(-m*np.array(g)); fe[[0, 6]] += ql[0]*l/2; fe[[1, 7]] += ql[1]*l/2; fe[[2, 8]] += ql[2]*l/2; fe[5] += ql[1]*l*l/12; fe[11] -= ql[1]*l*l/12; fe[4] -= ql[2]*l*l/12; fe[10] += ql[2]*l*l/12
                if dT is not None: fe[0] -= EA*AL_*dT[e]; fe[6] += EA*AL_*dT[e]
                F[c][D] += T.T@fe; s.fix[c].append(fe)
        for i, L in s.sup.items():
            for v, mode in L:
                if mode == 'spring' and not springs: continue
                for p in range(3):
                    for q in range(3):
                        if abs(v[p]*v[q]) > 1e-9: I.append(6*i+p); J.append(6*i+q); V.append(1e9*v[p]*v[q])
                if mode == 'fixed': I += [6*i+3, 6*i+4, 6*i+5]; J += [6*i+3, 6*i+4, 6*i+5]; V += [1e9]*3
        lu = sl.splu(sp.csc_matrix((V, (I, J)), (n, n))); s.U = getattr(s, 'U', {}); s.U.update({c: lu.solve(f) for c, f in F.items()})
    def stress(s, c):
        """per beam end: bending with the factor of bend or tee, MPa; (value, node, diameter, wall)"""
        o = []; U = s.U[c]
        for (D, T, K, od, w, el, Re, a, b, m, R, l, EA), fe in zip(s.K, s.fix[c]):
            f = K@(T@U[D])-fe; r = (od-w)/2; Z = pi*r*r*w
            for e, i in ((0, a), (6, b)): k = s.kx[i]; h = w*Re/r**2 if el and k in s.bend else 3.1*w/r if k in s.tee else 0; sf = max(1., .9/h**(2/3)) if h else 1.; (a, b) in s.hose or o.append((math.hypot(sf*math.hypot(f[e+4], f[e+5]), f[e+3])/Z/1e6+abs(f[e])/(pi*(od-w)*w)/1e6, i, od, w))
        return o
    def push(s, c, i, v): return -1e9*float(s.U[c][6*i:6*i+3]@v)                             # of a holder on the pipe
    def hold(s):
        """holders: ends fixed; on every straight piece slides that hold the pipe across; one stop along the pipe in the middle of the longest pieces"""
        s.sup = {}
        for k in s.end:
            i = s.node(k)
            if s.name[:3] == 'CWF' or (s.name[:3] != 'amm' and abs(s.dirs[k][0][2]) > .9): s.sup[i] = [(np.eye(3)[q], 'fixed' if not q else 'end') for q in range(3)]
        for a, b, od, w, d, I in s.straight:
            l = math.dist(a, b); u = (np.array(b)-np.array(a))/l; sp_ = 26*od**.62*.68; n = max(1, math.ceil(l/sp_)); h = np.cross(u, (0, 0, 1.)) if abs(u[2]) < .9 else np.array((1., 0, 0)); h /= np.linalg.norm(h); v = np.cross(h, u); v = v if v[2] >= 0 else -v
            if l < (3. if s.name[:3] == 'CWF' else 2.4): continue
            g_, gm = grid(s.name, a, b)
            for x0 in g_ or [l*(j+.5)/n for j in range(n)]:
                i, x_ = min(I, key=lambda t: abs(t[1]-x0))
                if i not in s.sup: s.sup[i] = [(v, 'rigid'), (h, 'rigid')]
            at_ = 3. if s.name[:3] == 'CWA' and abs(u[2]) < .1 and a[2] > 84 else 4. if s.name[:3] == 'CWH' and u[2] > .9 and l > 30 else l/2           # over the roof the stop stands near the chillers: the pipe grows towards the slope
            hd = s.name[:3] == 'CWH' and abs(u[0]) > .99 and l > 13                                # header under the hall: stop near the compressors, their branches are short
            if hd: at_ = l-1.5 if abs(b[0]) > abs(a[0]) else 1.5
            at_ = gm if g_ else at_
            nz = any(m == 'fixed' for i, _ in I for _, m in s.sup.get(i, []))                      # this piece already ends at a fixed flange: a stop as well would lock the growth between the two
            if nz: continue
            if hd or l > (25 if s.name[:3] == 'CWH' else 30) or (abs(u[2]) > .3 and l > 6): i, x_ = min((t for t in I if t[0] in s.sup), key=lambda t: abs(t[1]-at_)); s.sup[i] = s.sup[i]+[(u, 'rigid' if hd or l > (25 if s.name[:3] == 'CWH' else 30) else 'spring')] if len(s.sup[i]) < 3 else s.sup[i]
    def run(s):
        """loosen the holder that jams most near the worst place, one direction at a time, until the pipe is free enough: up and down it becomes a spring hanger, sideways it slides"""
        f = s.f; s.kx = {i: key(x) for i, x in enumerate(s.X)}; s.out = [outside(s.X[a], s.X[b]) if kind(s.name) != 'inside' else False for a, b, *_ in s.el]; dT = [f['dT'] if o else 30. for o in s.out]; rare = [f['rare'] if o else 30. for o in s.out]; s.hold(); lost = 0; tabu = set()
        def weigh():
            s.solve(dict(W=(None, (0, 0, G9))), True); s.solve(dict(X=(None, (SIDE, 0, 0)), Y=(None, (0, SIDE, 0))), False); W, X, Y = map(s.stress, 'WXY'); pr = [f['p']*(od-w)/(4*w)/1e6 for _, _, od, w in W]; return max((p+.75*a[0], a[1]) for p, a in zip(pr, W)), max((p+.75*(a[0]+math.hypot(b[0], c[0])), a[1]) for p, a, b, c in zip(pr, W, X, Y))
        for it in range(160):
            s.solve(dict(T=(dT, None), R=(rare, None)), False); T, R = s.stress('T'), s.stress('R'); J = [(max(t[0]/SA, r[0]/SR), t[1]) for t, r in zip(T, R)]; q, i0 = max(J)
            if q <= .95: break
            C = [(abs(s.push('T', i, v))/(3.+math.dist(s.X[i], s.X[i0])), i, k) for i, L in s.sup.items() for k, (v, m) in enumerate(L) if m == 'rigid' and (i, k) not in tabu and math.dist(s.X[i], s.X[i0]) < 40]
            if not C: break
            _, i, k = max(C, key=lambda t: t[0]); v, m = s.sup[i][k]; old = list(s.sup[i])
            if abs(v[2]) > .3: s.sup[i][k] = (v, 'spring')
            else:
                s.sup[i].pop(k); s.solve(dict(Z=(rare, None)), False)
                if np.linalg.norm(s.U['Z'].reshape(-1, 6)[:, :3], axis=1).max() > max(MOVE, 1.02*np.linalg.norm(s.U['R'].reshape(-1, 6)[:, :3], axis=1).max()): s.sup[i] = old; tabu.add((i, k)); continue
                try: w_ = weigh()
                except RuntimeError: w_ = ((999., 0), (999., 0))
                if w_[1][0] > .97*1.33*SH/1e6 or w_[0][0] > .97*SH/1e6: s.sup[i] = old; tabu.add((i, k)); continue
            lost += 1
        s.solve(dict(T=(dT, None), R=(rare, None)), False); w1, w2 = weigh(); s.res = dict(T=max(s.stress('T')), R=max(s.stress('R')), W=w1, O=w2); s.lost = lost; s.q = max(s.res['T'][0]/SA, s.res['R'][0]/SR, w1[0]/(SH/1e6), w2[0]/(1.33*SH/1e6)); s.move = max(np.linalg.norm(s.U['T'].reshape(-1, 6)[:, :3], axis=1)); return s
@functools.lru_cache(None)
def _top(x, y):
    from hull_line import heights; return max(heights(x, y) or [-99.])
@functools.lru_cache(None)
def _low(x, y):
    from hull_line import heights; return min(heights(x, y) or [99.])
def outside(a, b):
    """a piece of pipe in the cold: over the hull, under its belly, or on the ammonia side"""
    m = (np.array(a)+np.array(b))/2; return abs(m[1]+184.6) < 1.5 or m[2] > _top(round(m[0]), round(m[1]))-.3 or m[2] < _low(round(m[0]), round(m[1]))+.1 or (m[1] > -189 and m[1] < 0)
MOVE = .42                                                                      # m a pipe may move when it is empty and cold
SA, SR = 172., 400.                                                            # MPa: every day; seldom, some ten times: yield warm and yield cold together
def one(q): return Net(*q).run()
def free(A, B, ca, cb):
    """least gap between two nets with their insulation, moved by their cases; None: not moved. Places where the undisturbed pipes are nearer than 20 mm are left out: there they are drawn so"""
    def pos(s, c): return s.X if c is None else s.X+s.U[c].reshape(-1, 6)[:, :3]
    a, b = np.array([(e[0], e[1]) for e in B.el]).T; P, Q0, Q1 = pos(A, ca), pos(B, cb)[a], pos(B, cb)[b]; rb = np.array([e[4] for e in B.el])/2; ra = np.zeros(len(A.X))
    for e in A.el: ra[[e[0], e[1]]] = np.maximum(ra[[e[0], e[1]]], e[4]/2)
    d = Q1-Q0; w = P[:, None]-Q0; t = np.clip((w*d).sum(2)/(d*d).sum(1), 0, 1); g = np.linalg.norm(w-t[..., None]*d, axis=2)-ra[:, None]-rb; k = np.unravel_index(g.argmin(), g.shape); return float(g[k]), P[k[0]]
def hull_tri():
    from hull_line import tri; return tri()
def nearest(p, reach=6.):
    """nearest point of the hull"""
    T = hull_tri(); p = np.array(p); lo, hi = T.min(1), T.max(1); m = ((lo < p+reach) & (hi > p-reach)).all(1); T = T[m]
    if not len(T): return None
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, ac, ap = b-a, c-a, p-a; best = (9e9, None)      # nearest point of each triangle: inside, or on one of its edges
    n = np.cross(ab, ac); nn = (n*n).sum(1); ok = nn > 1e-14; nn = np.where(ok, nn, 1); w = (np.cross(ab, ap)*n).sum(1)/nn; v = (np.cross(ap, ac)*n).sum(1)/nn; u = 1-v-w; i = ok & (u >= 0) & (v >= 0) & (w >= 0); C = [(a+v[:, None]*ab+w[:, None]*ac)[i]]
    for q, d in ((a, ab), (a, ac), (b, c-b)): t = np.clip(((p-q)*d).sum(1)/np.maximum((d*d).sum(1), 1e-12), 0, 1); C.append(q+t[:, None]*d)
    C = np.concatenate(C); g = np.linalg.norm(C-p, axis=1); k = g.argmin(); return C[k], float(g[k])
def holders(s):
    """[(place, kind, forces, beam to the hull or None)]; forces in kN on the holder: weight, growth, push of the ship"""
    o = []
    for i, L in sorted(s.sup.items()):
        e = next(q for q in s.el if i in q[:2]); u = s.X[e[1]]-s.X[e[0]]; u /= np.linalg.norm(u); modes = [m for _, m in L]; ax = any(abs(v@u) > .9 for v, m in L); f = {}
        for c in 'WTRXY': f[c] = sum((-s.push(c, i, v)*v for v, m in L if m != 'spring' or c == 'W'), np.zeros(3))/1e3
        if 'fixed' in modes: k = 'flange of the machine'
        else: k = ('stop' if ax else 'guide' if sum(m == 'rigid' for m in modes) > 1 else 'slide')+(', spring hanger' if 'spring' in modes else '')
        mv = {c: s.U[c][6*i:6*i+3] for c in 'TR'}; o.append((i, s.X[i], u, e, k, f, mv))
    return o
def draw(s):
    """solids: pipe, insulation, clamps; outside a post to the hull"""
    import pipes as PI; g = s.name; k_ = kind(g); P, I_ = [], []; w0 = {}; bars = []
    runs = [(t, [tuple(p) for p in W], d) for t, W, d in s.L]; more = True
    while more:                                                                # a thick pipe that ends on a thinner one: the thick one is the header, the thin one is two branches of it
        more = False
        for t, W, d in runs:
            for q in (W[0], W[-1]):
                for m, (t2, V, d2) in enumerate(runs):
                    if V is W or size(g, d2)[0] > size(g, d)[0]-.005 or min(math.dist(q, V[0]), math.dist(q, V[-1])) < .02: continue
                    i = next((i for i, (x, y) in enumerate(zip(V, V[1:])) if on(q, x, y)[0] < .02), None)
                    if i is None: continue
                    A = V[:i+1]+([q] if math.dist(V[i], q) > .02 else []); B = [q]+[p for j, p in enumerate(V[i+1:]) if j or math.dist(p, q) > .02]; runs[m:m+1] = [(t2, A, d2), (t2, B, d2)]; more = True; break
                if more: break
            if more: break
    runs.sort(key=lambda r: -size(g, r[2])[0]); s.runs = runs                  # the thickest first: it is the header where runs meet
    for t, W, d in runs: od, w = size(g, d); bars.append((W, od, w, d))
    PI.ELB = 1.5; B0 = [b[0] for b in bars]; caps = []; past = {}
    def way(V, q): v = np.array(V[1])-np.array(V[0]) if math.dist(q, V[0]) < .02 else np.array(V[-2])-np.array(V[-1]) if math.dist(q, V[-1]) < .02 else None; return None if v is None else v/np.linalg.norm(v)
    def butt(n, m, q): a, b = way(B0[n], q), way(B0[m], q); return a is not None and b is not None and a@b < -.99      # two runs end to end: a weld, nothing to cut
    for n, (W, od, w, d) in enumerate(bars):                                   # a branch at the very end of a header: the header runs on past it and is closed there
        W = [tuple(p) for p in W]; new = list(W)
        for e_, q, q1 in ((0, W[0], W[1]), (-1, W[-1], W[-2])):
            C = [m for m in range(n+1, len(bars)) if any(math.dist(q, z) < .02 for z in (B0[m][0], B0[m][-1]))]
            if any(math.dist(q, z) < .02 for m in range(n) for z in (B0[m][0], B0[m][-1])) or not C: continue
            if any(butt(n, m, q) for m in C): assert len(C) == 1; continue
            u = (np.array(q)-np.array(q1))/math.dist(q, q1)
            for m in C: assert abs(way(B0[m], q)@u) < .1, f'{g}: runs meet at {q} without a right angle'
            p = np.array(q)+u*(max(bars[m][3] for m in C)/2+.06); new[e_] = tuple(p); caps.append(cyl(tuple(p-u*.012), tuple(p-u*.0001), od/2)); past[key(q)] = 1
        bars[n] = (new, od, w, d)
    def bar(W, r, D, over=0.): PI.ELB, PI.RO = 1.5*D, r; return PI.bar(W, r, over)
    for n, (W, od, w, d) in enumerate(bars):
        a = PI.hollow(W, od/2, w, od); b = PI.hollow(W, d/2, (d-od)/2-.001, d) if d > od+.01 else None
        for m, (V, o2, w2, d2) in enumerate(bars):
            if m == n: continue
            V0 = B0[m]; W0 = B0[n]
            for q, q2 in ((V0[0], V0[1]), (V0[-1], V0[-2])):                       # the other pipe ends on this one: hole in this one
                h = min(on(q, x, y)[0] for x, y in zip(W, W[1:]))
                ends = any(math.dist(q, z) < .02 for z in (W0[0], W0[-1]))
                if h < .02 and not (ends and m < n) and not butt(n, m, q): v = np.array(q2)-np.array(q); v = v/np.linalg.norm(v); a = cut(a, cyl(tuple(np.array(q)), tuple(np.array(q)+v*(od/2+.03)), min(o2/2-w2, od/2-w-.002))); b = b and cut(b, cyl(tuple(np.array(q)), tuple(np.array(q)+v*(d/2+.03)), min(o2/2+.002, d/2-.004)))
            for q in (W0[0], W0[-1]):                                            # this one ends on the other: cut away what lies inside it
                h, x, y = min((on(q, x, y)[0], x, y) for x, y in zip(V, V[1:]))
                if h < .02 and not (any(math.dist(q, z) < .02 for z in (V0[0], V0[-1])) and n < m) and not butt(n, m, q):
                    e = (np.array(y)-np.array(x))/math.dist(x, y); c0, c1 = np.array(q)-e*min(d, max(.02, math.dist(q, x))), np.array(q)+e*min(d, max(.02, math.dist(q, y))); a = cut(a, cyl(tuple(c0), tuple(c1), o2/2-.0001)); b = b and cut(b, cyl(tuple(c0), tuple(c1), d2/2+.0001))
        P.append(a); b is not None and I_.append(b)
    for k in s.end:                                                            # closed ends of the headers
        if key(k if not isinstance(k, int) else s.X[k]) in past: continue
        if s.node(k) in s.sup and any(m == 'fixed' for _, m in s.sup[s.node(k)]): continue
        e = next(q for q in s.el if s.node(k) in q[:2]); u = s.dirs[k][0]; p = np.array(s.X[s.node(k)]); P.append(cyl(tuple(p-u*.012), tuple(p-u*.0001), e[2]/2))
    P += caps; H, F = [], []
    for i, x, u, e, k, f, mv in holders(s):
        od, d = e[2], e[4]
        if 'flange' in k: F.append(cut(cyl(tuple(x), tuple(x+u*.024*(1 if (s.X[e[1]]-x)@u > .01 else -1)), od/2+.055), cyl(tuple(x-u), tuple(x+u), od/2-e[3]))); continue
        H.append(cut(cyl(tuple(x-u*.05), tuple(x+u*.05), d/2+.012), cyl(tuple(x-u), tuple(x+u), d/2+.0005)))
        if k_ != 'inside' and s.out[s.el.index(e)]:
            q = nearest(x)
            if q and q[1] > d/2+.10: v = (q[0]-x)/q[1]; v = v-u*(v@u); L_ = np.linalg.norm(v); H.append(cyl(tuple(x+v/L_*(d/2+.0125)), tuple(x+v/L_*q[1]), .05))
    return P, I_, H, F
def shut(s, P):
    """five lines through every straight piece from bend to bend, tees included: places where steel stands in the way"""
    from open_pipes import free; S_ = compound(P[:len(s.runs)]); o = []; n = 0      # the runs without the plates that close the headers
    for t, W, d in s.runs:
        od, w = size(s.name, d); ri = od/2-w
        for i, (a, b) in enumerate(zip(W, W[1:])):
            a, b = np.array(a, float), np.array(b, float); l = math.dist(a, b); u = (b-a)/l; c0 = 1.5*od+.02 if i else .03; c1 = 1.5*od+.02 if i < len(W)-2 else .03
            if l-c0-c1 < .1: continue
            n += 1; g = free(S_, tuple(a+u*c0), u, .5*ri, l-c0-c1)
            if g < l-c0-c1-.002: o.append((t, [round(float(v), 2) for v in a+u*(c0+g)], round(l-c0-c1-g, 2)))
    return n, o
def drawn(q):
    """draw() in a process of its own; the solids come back by file"""
    from OCP.BinTools import BinTools; s, d = q; D = draw(s); o = [('open', shut(s, D[0]))]
    for n, L in zip(('pipe', 'insulation', 'holders', 'flanges'), D):
        if L: f = f'{d}/{s.name} {n}.brep'; assert BinTools.Write_s(compound(L), f); o.append((n, f))
    return o
def load(f):
    from OCP.BinTools import BinTools; from OCP.TopoDS import TopoDS_Shape; x = TopoDS_Shape(); assert BinTools.Read_s(x, f); return x
if __name__ == '__main__':
    import multiprocessing as mp; N = {n: L for n, L in nets().items() if n.startswith(tuple(os.environ.get('ONLY', '').split(',')))}; R = []; print(len(N), 'nets')
    for s in mp.get_context('fork').Pool(4).imap(one, sorted(N.items(), key=lambda q: -len(q[1])), 1):
        n = s.name; R.append(s); f = s.res; at = lambda i: '('+', '.join(f'{v:.1f}' for v in s.X[i])+')'
        s.pieces() == 1 or check(f'{n} hangs together', f'{s.pieces()} pieces', False); check(n, f"{sum(math.dist(a, b) for a, b, *_ in s.straight):.0f} m, {len(s.X)} nodes, holders {len(s.sup)}, {sum(m == 'spring' for L in s.sup.values() for _, m in L)} springs, {sum(s.out)} beams outside, moves {1e3*s.move:.0f} mm; growth {f['T'][0]:.0f} of {SA:.0f} MPa at {at(f['T'][1])}, empty and cold {f['R'][0]:.0f} of {SR:.0f}; weight and pressure {f['W'][0]:.0f} of 115 at {at(f['W'][1])}, with push sideways {f['O'][0]:.0f} of 153 at {at(f['O'][1])}", s.q <= 1)
    for i, A in enumerate(R):
        for B in R[:i]:
            if not (np.all(A.X.min(0)-1 < B.X.max(0)) and np.all(B.X.min(0)-1 < A.X.max(0))): continue
            g0, p0 = free(A, B, None, None); L = [(*free(A, B, *c), c) for c in (('T', 'T'), ('T', None), (None, 'T'), ('R', 'T'), ('T', 'R'))]; g, p, c = min(L, key=lambda q: q[0])
            if g < .12: check(f'{A.name} beside {B.name}', f'{1e3*g0:.0f} mm apart as drawn, {1e3*g:.0f} when moved {c} at ({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})', g > .02)
    rows = []; far = []
    for s in R:                                                                # force on the flanges of the machines; no limit of the makers is known yet, so this is a list and no pass
        L = [(float(np.linalg.norm(f['T']+f['W'])), float(np.linalg.norm(f['R']+f['W'])), x) for i, x, u, e, k, f, mv in holders(s) if 'flange' in k]
        if L: a = max(L, key=lambda q: q[0]); b = max(L, key=lambda q: q[1]); print(f'   flange {s.name}: every day up to {a[0]:.1f} kN at ({a[2][0]:.1f}, {a[2][1]:.1f}, {a[2][2]:.1f}), empty and cold {b[1]:.1f} kN')
    for s in R:
        for j, (i, x, u, e, k, f, mv) in enumerate(holders(s)):
            o_ = s.out[s.el.index(e)]; q = nearest(x) if o_ else None; far += [q[1]] if q else []
            rows.append([f'{s.name} {j+1}', k, *(f'{v:.2f}' for v in x), 'outside' if o_ else 'inside', f'{q[1]:.2f}' if q else '', *(f'{v:.1f}' for v in f['W']), *(f'{v:.1f}' for v in f['T']), *(f'{v:.1f}' for v in f['R']), *(f'{math.hypot(f["X"][a], f["Y"][a]):.1f}' for a in range(3)), f"{1e3*np.linalg.norm(mv['T']):.0f}", f"{1e3*np.linalg.norm(mv['R']):.0f}"])
    with open(f'{HERE}/loops_holders.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['holder', 'kind', 'x', 'y', 'z', 'where', 'm from the hull']+[f'{n} {a} kN' for n in ('weight 1.1 g', 'growth every day', 'growth empty and cold', 'push 1 m/s2 any way') for a in 'xyz']+['moves mm every day', 'mm empty and cold']); c.writerows(rows)
    near_ = sorted((float(q[6]), q[0], q[1], q[2:5]) for q in rows if q[6] and float(q[6]) < .35); [print('   close to the hull', *q) for q in near_]
    print(f'{len(rows)} holders; outside {len(far)}, {min(far, default=0):.2f} to {max(far, default=0):.2f} m from the hull')
    if not BAD:
        G = {}
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with mp.get_context('fork').Pool(4) as p: D = p.map(drawn, [(s, d) for s in R], 1)
            for s, L_ in zip(R, D):
                g = 'ammonia' if s.name[:3] == 'amm' else 'water_fore' if s.name[:3] == 'CWF' else 'water_aft'; warm = 'flow' in s.name
                n_, sh = L_.pop(0)[1]; check(f'{s.name} open inside', f'{n_} straight pieces looked through, closed at {sh or "none"}', not sh)
                for n, f in L_: G.setdefault(g, []).append(Part(f'{s.name}, {n}', load(f), dict(insulation='insulation, foam in a steel sheet', holders='holder, steel 304L').get(n, 'steel 304L'), None, dict(pipe=(.80, .40, .30) if warm else (.30, .50, .75), insulation=(.92, .84, .80) if warm else (.82, .87, .93)).get(n)))
        schedule('loops', [p for L in G.values() for p in L])
        for g, L in G.items():
            bad = [p.name for p in L if not BRepCheck_Analyzer(p.shape).IsValid()]; check(f'solids of {g}', bad or 'valid', not bad)
            if not os.environ.get('NOSTEP'): print(write('loops_'+g, L), flush=True)
    print('failed:', BAD or 'none')
