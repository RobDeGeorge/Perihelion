"""Pipes of the reactor cooling, eight in each group: way through the head box, growth when hot. Beams in space, elbows counted as stiff corners (stress raised by 1.28 there), so stresses are on the high side.
Places in the shaft and at the reactor: set M, cad/schedules/M_rcl_cad.csv, 1c4aa9d.   usage: python rcl_pipes.py"""
import numpy as np, math, itertools, random
from functools import lru_cache
OD, WT, INS = .1937, .016, .090; RO = OD/2+INS; I = math.pi/64*(OD**4-(OD-2*WT)**4); A = math.pi/4*(OD**2-(OD-2*WT)**2); E, GG = 1.85e11, 7.1e10; ZW = I/(OD/2); SIF = 1.28; ALLOW = 3*138.       # MPa, range of stress from growth, three times the design stress of P22 as in the class 1 rules, from memory
G = {'N': dict(c=(-14.25, -330.0), s=(-14.25, -332.35), box=((-15.70, -333.70, 32.05), (-12.80, -328.55, 35.95)), hot={'N4': ((-13.70, -331.80), 20.20, (-10.41, -335.88), (1, 1)), 'N3': ((-14.25, -331.80), 20.80, (-10.41, -335.88), (-1, 1)), 'N2': ((-13.70, -332.90), 21.40, (-10.41, -335.88), (1, -1)), 'N1': ((-13.70, -332.35), 22.00, (-9.84, -335.18), (-1, -1))},
                cold={'N1': ((-14.80, -332.90), -18.70, (-10.03, -335.41), (-1, -1)), 'N4': ((-14.80, -331.80), -17.50, (-10.22, -335.64), (1, 1)), 'N3': ((-14.80, -332.35), -19.30, (-9.84, -335.18), (-1, 1)), 'N2': ((-14.25, -332.90), -18.10, (-9.84, -335.18), (1, -1))}),
     'S': dict(c=(22.9, -360.0), s=(12.5, -361.0), box=((11.05, -362.35, 32.05), (24.35, -358.55, 35.95)), hot={'S1': ((11.95, -361.00), 21.40, (7.09, -355.17), (-1, -1)), 'S3': ((11.95, -360.45), 22.00, (7.34, -354.99), (-1, 1)), 'S2': ((12.50, -360.45), 20.80, (7.58, -354.81), (1, -1)), 'S4': ((13.05, -360.45), 20.20, (7.34, -354.99), (1, 1))},
                cold={'S3': ((11.95, -361.55), -18.70, (8.06, -354.46), (-1, 1)), 'S2': ((12.50, -361.55), -19.30, (7.58, -354.81), (1, -1)), 'S1': ((13.05, -361.55), -18.10, (8.30, -354.28), (-1, -1)), 'S4': ((13.05, -361.00), -17.50, (8.30, -354.28), (1, 1))})}
Q, HOT, ZT = .65, .537, 39.97; TH, TC, T0 = 300., 187., 20.; AL = 12.9e-6; ZA = 30.; FREE = 8.      # fixed points of the pipes, just under the head box
def top(g, kind, k):
    (x, y), z, r, (a, b) = G[g][kind][k]; c = G[g]['c']; o = Q+(HOT if kind == 'hot' else 0); return (c[0]+a*o, c[1]+b*o)
def route(g, kind, k, z, first):
    (x, y) = G[g][kind][k][0]; X, Y = top(g, kind, k); m = (X, Y, z) if min(abs(X-x), abs(Y-y)) < .60 else (X, y, z) if first == 'x' else (x, Y, z); return [(x, y, 32.0), (x, y, z), m, (X, Y, z), (X, Y, 36.0)]
def segs(P): return [(np.array(a), np.array(b)) for a, b in zip(P, P[1:]) if math.dist(a, b) > 1e-6]
def solve(g, need=.40, tries=6000):
    """heights and order of the runs so that no two pipes come nearer than need, middle to middle"""
    names = [(q, k) for q in ('hot', 'cold') for k in G[g][q]]; rnd = random.Random(5); opt = {n: [(z, f) for z in [32.60+.05*i for i in range(47)] for f in 'xy'] for n in names}; bx = {}; M = 10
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
def frame(N, El, T_, fix, link=()):
    """N nodes, El (i, j, dT, stiff), fix {(node, dof): 0}; returns moves and the greatest moment on every beam"""
    n = len(N); Kg = np.zeros((6*n, 6*n)); f = np.zeros(6*n); keep = []
    for i, j, dt, big in El:
        a, b = np.array(N[i]), np.array(N[j]); L = np.linalg.norm(b-a); x = (b-a)/L; h = np.array((0, 0, 1.)) if abs(x[2]) < .9 else np.array((0, 1., 0)); y = np.cross(h, x); y /= np.linalg.norm(y); z = np.cross(x, y); R = np.array([x, y, z]); s = 20. if big else 1.; ea, ei, gj = E*A*s, E*I*s, GG*2*I*s; k = np.zeros((12, 12))
        for p, q, v in ((0, 6, ea/L), (3, 9, gj/L)): k[p, p] += v; k[q, q] += v; k[p, q] -= v; k[q, p] -= v
        for u, r, sg in ((1, 5, 1), (2, 4, -1)):
            d = [u, r, u+6, r+6]; m = ei/L**3*np.array([[12, 6*L*sg, -12, 6*L*sg], [6*L*sg, 4*L*L, -6*L*sg, 2*L*L], [-12, -6*L*sg, 12, -6*L*sg], [6*L*sg, 2*L*L, -6*L*sg, 4*L*L]]); k[np.ix_(d, d)] += m
        T = np.kron(np.eye(4), R); fl = np.zeros(12); fl[0], fl[6] = -ea*AL*dt, ea*AL*dt; d = [*range(6*i, 6*i+6), *range(6*j, 6*j+6)]; Kg[np.ix_(d, d)] += T.T@k@T; f[d] += T.T@fl; keep.append((k, T, d, fl))
    free = [q for q in range(6*n) if (q//6, q % 6) not in fix]; u = np.zeros(6*n); u[free] = np.linalg.solve(Kg[np.ix_(free, free)], f[free]); mom = []
    for k, T, d, fl in keep: q = k@T@u[d]-fl; mom.append((max(math.hypot(q[4], q[5]), math.hypot(q[10], q[11])), abs(q[3]), abs(q[0])))
    return u.reshape(-1, 6), mom
def split(P, h=.5):
    o = [P[0]]
    for a, b in zip(P, P[1:]): L = math.dist(a, b); m = max(1, round(L/h)); o += [tuple(a[i]+(b[i]-a[i])*q/m for i in range(3)) for q in range(1, m+1)] if L > 1e-6 else []
    return o
def upper(g, k, way, za=32.):
    """both pipes of one loop from their fixed points at height za over the bundle, which hangs between them: MPa hot, cold; mm sideways at the tank floor"""
    N, El = [], []; b = {}
    for kind, t in (('hot', TH-T0), ('cold', TC-T0)):
        P = [(p[0], p[1], p[2]) for p in way[kind, k]]; P[0] = (*P[0][:2], za); X, Y = P[-1][:2]; c = top(g, 'cold', k); P = P[:-1]+[(X, Y, ZT if kind == 'hot' else 36.5)]; q = split(P); i0 = len(N); N += q; El += [(i0+i, i0+i+1, t, 0) for i in range(len(q)-1)]; b[kind] = (i0, len(N)-1)
    c = top(g, 'cold', k); N.append((*c, ZT)); m = len(N)-1; El += [(b['hot'][1], m, TH-T0, 0), (b['cold'][1], m, 140., 1)]; fix = {(b[q][0], d) for q in b for d in range(6)} | {(i, d) for q in b for i in range(b[q][0], b[q][1]) for d in (0, 1) if any(abs(N[i][2]-v) < .26 for v in range(int(za)+4, 31, 4)) and N[i][2] < 32}; u, mo = frame(N, El, 0, fix)
    s = [SIF*x[0]/ZW/1e6 for x in mo]; hot = [s[i] for i, e in enumerate(El) if not e[3] and e[0] <= b['hot'][1] and e[1] in (*range(b['hot'][1]+1), m)]; cold = [s[i] for i, e in enumerate(El) if not e[3] and b['cold'][0] <= e[0] and e[1] <= b['cold'][1]]
    side = {q: max(1e3*math.hypot(u[i][0], u[i][1]) for i in range(b[q][0], b[q][1]+1) if 35.5 <= N[i][2] <= 36.5) for q in b}; rise = 1e3*u[b['cold'][1]][2]; return max(hot), max(cold), side, rise
def lower(g, kind, k, za):
    """from the fixed point at za down (or up) the shaft and along the arm to the reactor, which is taken as rigid; guides every 4 m, the last one 8 m or more from the arm"""
    (x, y), z, r, _ = G[g][kind][k]; P = split([(x, y, za), (x, y, z), (*r, z)], .5); t = (TH if kind == 'hot' else TC)-T0; El = [(i, i+1, t, 0) for i in range(len(P)-1)]; fix = {(0, d) for d in range(6)} | {(len(P)-1, d) for d in range(6)}; zg = [za-math.copysign(4*i, za-z) for i in range(1, 20) if abs(za-z)-4*i >= FREE]
    for i, p in enumerate(P):
        if p[:2] == (x, y) and any(abs(p[2]-q) < .26 for q in zg): fix |= {(i, 0), (i, 1)}
    u, mo = frame(P, El, 0, fix); return SIF*max(m[0] for m in mo)/ZW/1e6, 1e3*AL*t*abs(za-z)
@lru_cache(None)
def best(g, need=.40):
    out = None
    for n, d in enumerate(solve(g, need)):
        way = {q: route(g, *q, v[0], v[1]) for q, v in d.items()}; r = {k: upper(g, k, way) for k in G[g]['hot']}; w = max(max(v[0], v[1]) for v in r.values())
        if out is None or w < out[0]: out = (w, d, way, r)
        if n > 40: break
    assert out, f'no way found for the pipes of group {g}'; return out
def main():
    for g in G:
        o = best(g); print(f'Group {g}: greatest stress with fixed points at z 32 {o[0]:.0f} MPa of {ALLOW:.0f}')
        for k, (h, c, side, rise) in sorted(o[3].items()): print(f'   {k}: hot run z {o[1]["hot", k][0]:.2f} {o[1]["hot", k][1]} first, {h:.0f} MPa; cold z {o[1]["cold", k][0]:.2f} {o[1]["cold", k][1]} first, {c:.0f} MPa; sideways at the tank floor {side["hot"]:.0f} and {side["cold"]:.0f} mm, cooler rises {rise:.0f} mm')
        for za in (0., 8., 16., 24., ZA, 32.):
            v = [max(upper(g, k, o[2], za)[:2]) for k in G[g]['hot']]; h, c = [max(lower(g, q, k, za)[0] for k in G[g][q]) for q in ('hot', 'cold')]; print(f'   fixed at z {za:3.0f}: head box and cooler {max(v):4.0f}, hot arms {h:4.0f}, cold arms {c:4.0f} MPa; cooler rises {max(upper(g, k, o[2], za)[3] for k in G[g]["hot"]):.0f} mm, sideways at the tank floor {max(max(upper(g, k, o[2], za)[2].values()) for k in G[g]["hot"]):.0f}')
    print(f'   if a pipe is held at z 0 and welded to the box floor at z 32 as well: {E*AL*(TH-T0)/1e6:.0f} MPa in the straight hot pipe')
if __name__ == '__main__': main()
