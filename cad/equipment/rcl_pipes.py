"""Pipes of the reactor cooling, eight in each group: way through the head box, growth when hot. Beams in space, elbows counted as stiff corners (stress raised by 1.28 there), so stresses are on the high side.
Places in the shaft and at the reactor: set M, cad/schedules/M_rcl_cad.csv, 1c4aa9d.   usage: python rcl_pipes.py"""
import numpy as np, math, itertools, random
from functools import lru_cache
OD, WT, INS = .1937, .016, .090; RO = OD/2+INS; I = math.pi/64*(OD**4-(OD-2*WT)**4); A = math.pi/4*(OD**2-(OD-2*WT)**2); E, GG = 1.85e11, 7.1e10; ZW = I/(OD/2); SIF = 1.28; ALLOW = 3*138.       # MPa, range of stress from growth, three times the design stress of P22 as in the class 1 rules, from memory
G = {'N': dict(c=(-14.25, -330.0), s=(-14.25, -332.35), box=((-15.70, -333.70, 32.05), (-12.80, -328.55, 35.95)), hot={'N4': ((-13.70, -331.80), 20.20, (-10.41, -335.88), (1, 1)), 'N3': ((-14.25, -331.80), 20.80, (-10.41, -335.88), (-1, 1)), 'N2': ((-13.70, -332.90), 21.40, (-10.41, -335.88), (1, -1)), 'N1': ((-13.70, -332.35), 22.00, (-9.84, -335.18), (-1, -1))},
                cold={'N1': ((-14.80, -332.90), -18.70, (-10.03, -335.41), (-1, -1)), 'N4': ((-14.80, -331.80), -17.50, (-10.22, -335.64), (1, 1)), 'N3': ((-14.80, -332.35), -19.30, (-9.84, -335.18), (-1, 1)), 'N2': ((-14.25, -332.90), -18.10, (-9.84, -335.18), (1, -1))}),
     'S': dict(c=(22.9, -360.0), s=(12.5, -361.0), box=((11.05, -362.35, 32.05), (24.35, -358.55, 35.95)), hot={'S1': ((11.95, -361.00), 21.40, (7.09, -355.17), (-1, -1)), 'S3': ((11.95, -360.45), 22.00, (7.34, -354.99), (-1, 1)), 'S2': ((12.50, -360.45), 20.80, (7.58, -354.81), (1, -1)), 'S4': ((13.05, -360.45), 20.20, (7.34, -354.99), (1, 1))},
                cold={'S3': ((11.95, -361.55), -18.70, (8.06, -354.46), (-1, 1)), 'S2': ((12.50, -361.55), -19.30, (7.58, -354.81), (1, -1)), 'S1': ((13.05, -361.55), -18.10, (8.30, -354.28), (-1, -1)), 'S4': ((13.05, -361.00), -17.50, (8.30, -354.28), (1, 1))})}
Q, HOT, ZT = .65, .537, 39.83; TH, TC, T0 = 300., 187., 20.; AL = 12.9e-6; FIX = dict(hot=None, cold=0.); FREE = dict(hot=5., cold=8.)      # fixed points of the pipes in the shaft, so that they grow with the reactor
def top(g, kind, k):
    (x, y), z, r, (a, b) = G[g][kind][k]; c = G[g]['c']; o = Q+(HOT if kind == 'hot' else 0); return (c[0]+a*o, c[1]+b*o)
def route(g, kind, k, z, first):
    (x, y) = G[g][kind][k][0]; X, Y = top(g, kind, k); m = (X, Y, z) if min(abs(X-x), abs(Y-y)) < .60 else (X, y, z) if first == 'x' else (x, Y, z); return [(x, y, 32.0), (x, y, z), m, (X, Y, z), (X, Y, 36.0)]
def segs(P): return [(np.array(a), np.array(b)) for a, b in zip(P, P[1:]) if math.dist(a, b) > 1e-6]
def solve(g, need=.40, tries=6000):
    """heights and order of the runs so that no two pipes come nearer than need, middle to middle"""
    names = [(q, k) for q in ('hot', 'cold') for k in G[g][q]]; rnd = random.Random(5); opt = {n: [(z, f) for z in [32.60+.05*i for i in range(38)] for f in 'xy'] for n in names}; bx = {}; M = 10
    for n in names:                                                                     # every piece in ten boxes, so that a run across at an angle is not one big box
        B = np.zeros((len(opt[n]), 4*M, 6)); t0, t1 = np.arange(M)[None, :, None]/M, (np.arange(M)[None, :, None]+1)/M
        for o, (z, f) in enumerate(opt[n]): P = np.array(route(g, *n, z, f)); a, b = P[:-1, None], P[1:, None]; u, v = (a+(b-a)*t0).reshape(-1, 3), (a+(b-a)*t1).reshape(-1, 3); B[o, :, :3] = np.minimum(u, v); B[o, :, 3:] = np.maximum(u, v)
        bx[n] = B
    fit = {}
    for a, b in itertools.combinations(names, 2):
        q = bx[b][:, None, :, :]; F = np.zeros((len(opt[a]), len(opt[b])), bool)
        for o in range(len(opt[a])): p = bx[a][o][None, :, None, :]; F[o] = np.sqrt((np.maximum(0, np.maximum(p[..., :3]-q[:, 0][:, None, :, 3:], q[:, 0][:, None, :, :3]-p[..., 3:]))**2).sum(-1)).min((1, 2)) >= need-1e-6
        fit[a, b] = F; fit[b, a] = F.T
    for t in range(tries):
        rnd.shuffle(names); free = {n: np.ones(len(opt[n]), bool) for n in names}; done = {}
        for n in sorted(names, key=lambda n: rnd.random()):
            c = np.flatnonzero(free[n])
            if not len(c): break
            o = rnd.choice(list(c)); done[n] = opt[n][o]
            for m in names: free[m] &= fit[n, m][o] if m != n else True
        else: yield done
def frame(N, El, T_, fix, disp={}):
    """N nodes, El (i, j, dT, stiff), fix: held (node, dof), disp: metres where a held one moves; returns moves and the greatest moment on every beam"""
    n = len(N); Kg = np.zeros((6*n, 6*n)); f = np.zeros(6*n); keep = []
    for i, j, dt, big in El:
        a, b = np.array(N[i]), np.array(N[j]); L = np.linalg.norm(b-a); x = (b-a)/L; h = np.array((0, 0, 1.)) if abs(x[2]) < .9 else np.array((0, 1., 0)); y = np.cross(h, x); y /= np.linalg.norm(y); z = np.cross(x, y); R = np.array([x, y, z]); s = 20. if big else 1.; ea, ei, gj = E*A*s, E*I*s, GG*2*I*s; k = np.zeros((12, 12))
        for p, q, v in ((0, 6, ea/L), (3, 9, gj/L)): k[p, p] += v; k[q, q] += v; k[p, q] -= v; k[q, p] -= v
        for u, r, sg in ((1, 5, 1), (2, 4, -1)):
            d = [u, r, u+6, r+6]; m = ei/L**3*np.array([[12, 6*L*sg, -12, 6*L*sg], [6*L*sg, 4*L*L, -6*L*sg, 2*L*L], [-12, -6*L*sg, 12, -6*L*sg], [6*L*sg, 2*L*L, -6*L*sg, 4*L*L]]); k[np.ix_(d, d)] += m
        T = np.kron(np.eye(4), R); fl = np.zeros(12); fl[0], fl[6] = -ea*AL*dt, ea*AL*dt; d = [*range(6*i, 6*i+6), *range(6*j, 6*j+6)]; Kg[np.ix_(d, d)] += T.T@k@T; f[d] += T.T@fl; keep.append((k, T, d, fl))
    free = [q for q in range(6*n) if (q//6, q % 6) not in fix]; u = np.zeros(6*n)
    for (i, d), v in disp.items(): u[6*i+d] = v
    u[free] = np.linalg.solve(Kg[np.ix_(free, free)], (f-Kg@u)[free]); mom = []
    for k, T, d, fl in keep: q = k@T@u[d]-fl; mom.append((max(math.hypot(q[4], q[5]), math.hypot(q[10], q[11])), abs(q[3]), abs(q[0])))
    return u.reshape(-1, 6), mom
def split(P, h=.5):
    o = [P[0]]
    for a, b in zip(P, P[1:]): L = math.dist(a, b); m = max(1, round(L/h)); o += [tuple(a[i]+(b[i]-a[i])*q/m for i in range(3)) for q in range(1, m+1)] if L > 1e-6 else []
    return o
def guides(g, kind, k):
    """heights of the guides in the shaft: every 4 m, the first one FREE away from the arm, none at a fixed point or in the way of an arm"""
    z = G[g][kind][k][1]; q = [31.-4*i for i in range(20)]; bad = [v for v in FIX.values() if v is not None]; return [v for v in q if v-z >= FREE[kind] and all(abs(v-b) > 1. for b in bad if kind == 'cold')]
def loop(g, k, way, dT=0., drop=0.):
    """one loop in one piece: reactor, hot arm, shaft, head box, cooler hanging between its pipes, back down, cold arm, reactor. dT: reactor warmer than cold, it grows from its middle outwards and from its feet at -32 up;
    drop: metres the shaft grows per metre, up from floor FL7 at -32. Gives MPa in the hot arm, hot top, cold top, cold arm; mm sideways of both pipes at the tank floor; mm the cooler rises"""
    N, El, zone, fix, disp = [], [], [], set(), {}; e = {}; q = 12e-6*dT
    for kind, t in (('hot', TH-T0), ('cold', TC-T0)):
        (x, y), z, r, _ = G[g][kind][k]; w = [tuple(p) for p in way[kind, k]]; X, Y = w[-1][:2]; stops = sorted([z, 32.]+guides(g, kind, k)+([FIX[kind]] if FIX[kind] is not None else [])); P = [(*r, z)]+[(x, y, v) for v in stops]+w[1:-1]+[(X, Y, 36.), (X, Y, ZT if kind == 'hot' else 36.5)]; P = [p for a, p in enumerate(P) if not a or math.dist(p, P[a-1]) > 1e-6]; n = split(P, .7); i0 = len(N); N += n
        for i in range(len(n)-1): El.append((i0+i, i0+i+1, t, 0)); zone.append(kind+(' arm' if max(n[i][2], n[i+1][2]) <= z+FREE[kind]+.01 else ' top'))
        fix |= {(i0, d) for d in range(6)}; disp |= {(i0, 0): r[0]*q, (i0, 1): (r[1]+344.)*q, (i0, 2): (z+32.)*q}; e[kind] = (i0, len(N)-1)
        for i, p in enumerate(n):
            if p[:2] == (x, y) and any(abs(p[2]-v) < 1e-6 for v in guides(g, kind, k)): fix |= {(i0+i, 0), (i0+i, 1)}
            if p[:2] == (x, y) and FIX[kind] is not None and abs(p[2]-FIX[kind]) < 1e-6: fix |= {(i0+i, d) for d in range(6)}; disp[i0+i, 2] = drop*(p[2]+32)
    c = top(g, 'cold', k); N.append((*c, ZT)); m = len(N)-1; El += [(e['hot'][1], m, TH-T0, 0), (e['cold'][1], m, 140., 1)]; zone += ['hot top', 'cooler']; u, mo = frame(N, El, 0, fix, disp); s = {}
    for a, b in zip(zone, mo): s[a] = max(s.get(a, 0.), SIF*b[0]/ZW/1e6)
    side = {a: max(1e3*math.hypot(*u[i][:2]) for i in range(e[a][0], e[a][1]+1) if 35.4 <= N[i][2] <= 36.3) for a in e}; return s, side, 1e3*u[e['cold'][1]][2]
CASES = {'running down, reactor cold': (0., 0.), 'reactor 40 K warmer': (40., 0.), 'reactor 80 K warmer': (80., 0.), 'reactor 120 K warmer': (120., 0.), 'accident: shaft at 159 C, reactor 80 K warmer': (80., 12e-6*139)}
@lru_cache(None)
def best(g, need=.40):
    out = None
    for n, d in enumerate(solve(g, need)):
        way = {q: route(g, *q, v[0], v[1]) for q, v in d.items()}; r = {k: loop(g, k, way, 40.) for k in G[g]['hot']}; w = max(max(v for a, v in q[0].items() if a != 'cooler') for q in r.values())+max(max(q[1].values()) for q in r.values())
        if out is None or w < out[0]: out = (w, d, way, r)
        if n > 40: break
    assert out, f'no way found for the pipes of group {g}'; return out
def worst(g, case):
    o = best(g); r = [loop(g, k, o[2], *CASES[case]) for k in G[g]['hot']]; return {a: max(q[0][a] for q in r) for a in ('hot arm', 'hot top', 'cold top', 'cold arm')}, max(max(q[1].values()) for q in r), max(q[2] for q in r)
def main():
    for g in G:
        o = best(g); print(f'Group {g}'); [print(f'   {k}: hot run z {o[1]["hot", k][0]:.2f} {o[1]["hot", k][1]} first; cold z {o[1]["cold", k][0]:.2f} {o[1]["cold", k][1]} first') for k in sorted(o[3])]
        for c in CASES: s, side, rise = worst(g, c); print(f'   {c}: '+', '.join(f'{a} {v:.0f}' for a, v in s.items())+f' MPa; sideways at the tank floor {side:.0f} mm, cooler rises {rise:.0f} mm')
if __name__ == '__main__': main()
