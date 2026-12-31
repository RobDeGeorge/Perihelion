"""How the lead pipes of a loop push when they are hot: reactor, pipes, two exchangers, pump column as beams; steel layer of the wall only (750 K behind lining and brick). By hand and first order; the maker has to do it again.
usage: python lead_growth.py   writes lead_growth.csv"""
from kit import *
import numpy as np, lead_exchangers as X, reactor_interfaces as RI
AL, T0, TS, E, GG = 12.5e-6, 293., 750., 175e9, 67e9; pi = math.pi; BAD = []                # steel T91 at 750 K; from memory
def tube_(ri, ro): return dict(A=pi*(ro*ro-ri*ri), I=pi/4*(ro**4-ri**4), ro=ro)
PIPE = tube_(X.RP[2], X.RP[3]); SHELL = tube_(X.RV[2], X.RV[3]); COL = tube_(X.RC[2], X.RC[3]); LEGS = dict(A=.2, I=.1, ro=1.)
ALLOW = 3*120.                                                                                   # MPa, range of stress from growth, 3 Sm
def beam(N, El, fix, disp, spring):
    n = len(N); K_ = np.zeros((6*n, 6*n)); f = np.zeros(6*n); keep = []
    for i, j, dt, s, soft in El:
        a, b = np.array(N[i], float), np.array(N[j], float); L = np.linalg.norm(b-a); x = (b-a)/L; h = np.array((0, 0, 1.)) if abs(x[2]) < .9 else np.array((0, 1., 0)); y = np.cross(h, x); y /= np.linalg.norm(y); R = np.array([x, y, np.cross(x, y)]); ea, ei, gj = E*s['A'], E*s['I']/soft, GG*2*s['I']; k = np.zeros((12, 12))
        for p, q, v in ((0, 6, ea/L), (3, 9, gj/L)): k[p, p] += v; k[q, q] += v; k[p, q] -= v; k[q, p] -= v
        for u, r, g in ((1, 5, 1), (2, 4, -1)): d = [u, r, u+6, r+6]; k[np.ix_(d, d)] += ei/L**3*np.array([[12, 6*L*g, -12, 6*L*g], [6*L*g, 4*L*L, -6*L*g, 2*L*L], [-12, -6*L*g, 12, -6*L*g], [6*L*g, 2*L*L, -6*L*g, 4*L*L]])
        T = np.kron(np.eye(4), R); fl = np.zeros(12); fl[0], fl[6] = -ea*AL*dt, ea*AL*dt; d = [*range(6*i, 6*i+6), *range(6*j, 6*j+6)]; K_[np.ix_(d, d)] += T.T@k@T; f[d] += T.T@fl; keep.append((k, T, d, fl))
    for (i, d), v in spring.items(): K_[6*i+d, 6*i+d] += v
    u = np.zeros(6*n); held = {6*i+d for i, d in fix}; free = [q for q in range(6*n) if q not in held]
    for (i, d), v in disp.items(): u[6*i+d] = v
    u[free] = np.linalg.solve(K_[np.ix_(free, free)], (f-K_@u)[free]); o = []
    for k, T, d, fl in keep: q = k@T@u[d]-fl; o.append((max(math.hypot(q[4], q[5]), math.hypot(q[10], q[11])), abs(q[0]), q))
    return u.reshape(-1, 6), o, (K_@u-f).reshape(-1, 6)
W_V, W_C = 23.2e6, 18.9e6                                                                         # N on the feet of an exchanger and of a column, 1.1 g
def loop(bay, slide, soft_col, mu=.05, mv=None, extra=(0., 0., 0.)):
    """slide: exchangers stand on sliding plates; soft_col: foot of the column may slide; mu: friction of the slides, as a spring that reaches the friction at the movement mv (from the run before)"""
    B = X.BAYS[bay]; dT = TS-T0; N, El, tag, fix, disp, spring = [], [], [], set(), {}, {}; idx = {}
    def node(p):
        k = tuple(round(c, 3) for c in p)
        if k not in idx: idx[k] = len(N); N.append(k)
        return idx[k]
    def way(P, s, t, name, elbows=True):
        for e, (a, b) in enumerate(zip(P, P[1:])):
            L = math.dist(a, b)
            if L < 1e-6: continue
            m = max(1, round(L/.6)); q = [tuple(a[c]+(b[c]-a[c])*i/m for c in range(3)) for i in range(m+1)]
            for i in range(m):
                near = elbows and ((i == 0 and e > 0) or (i == m-1 and e < len(P)-2)); El.append((node(q[i]), node(q[i+1]), t, s, KB if near else 1.)); tag.append((name, near))
    r = PIPE['ro']-.025; KB = 1.52/((.05/r)*(1+1/math.tan(math.radians(22.5)*2)*0+1)/2)**(5/6); SIF = max(1., .9/((.05/r)*1.)**(2/3))                                              # mitre bend of one cut: h = t/r x (1+cot)/2, about t/r
    cx, cy = B['col']; name = 'LL-1 fore starboard' if bay == 'fore' else 'LL-2 aft starboard'; za, zb = RI.ZHOT, RI.ZCOLD
    for z, nm in ((za, 'hot'), (zb, 'cold')):
        w = RI.way(name, z); P = [w[0], w[1], (39., B['hot'][0][1], z)]; i = node(P[0]); fix |= {(i, d) for d in range(6)}; q = AL*RI.DT; disp |= {(i, 0): P[0][0]*q, (i, 1): (P[0][1]-RI.YC)*q, (i, 2): (z-RI.F)*q}
        way(P+(B['hot'][1:-1] if nm == 'hot' else [(cx, cy, z)]) if nm == 'hot' else P+[(cx, cy, z)], PIPE, dT, nm+' pipe')
    zt = B['hot'][-2][2]; m = B['hot'][-1]; way([B['hot'][-2], m], PIPE, dT, 'hot pipe'); way(B['cold'], PIPE, dT, 'return pipe')
    for k, (x, y) in enumerate(B['v']):
        for z, nm in ((X.ZN1, 'hot tee'), (X.ZN0, 'cold tee')): way([(m[0], m[1], z), (x-math.copysign(X.RV[3], x-m[0]), y, z), (x, y, z)][:2], PIPE, dT, nm); a = node((x-math.copysign(X.RV[3], x-m[0]), y, z)); El.append((a, node((x, y, z)), dT, SHELL, 1.)); tag.append((f'exchanger {k+1}', False))
        zs = X.ZS0; way([(x, y, X.ZN1), (x, y, X.ZN0), (x, y, zs)], SHELL, dT, f'exchanger {k+1}', False); b = node((x, y, zs)); fix |= {(b, d) for d in ((2, 3, 4) if slide else (0, 1, 2, 3, 4, 5))}; disp |= {(b, 2): 0.}
        if slide: spring |= {(b, d): (mu*W_V+extra[k])/(mv[k]/1e3) if mv else 2e5 for d in (0, 1)}
    way([(cx, cy, z) for z in sorted({-24., zb, X.ZN0, za, 15.2})], COL, dT, 'column', False); f = node((cx, cy, -24.)); fix |= {(f, d) for d in ((2,) if soft_col else range(6))}
    if soft_col: spring |= {(f, d): (mu*W_C+extra[2])/(mv[2]/1e3) if mv else 2e5 for d in (0, 1)}
    u, o, F = beam(N, El, fix, disp, spring); s = {}
    for (nm, near), e, (M, Nn, _) in zip(tag, El, o): v = (SIF if near else 1.)*M/(e[3]['I']/e[3]['ro'])/1e6+Nn/e[3]['A']/1e6; s[nm] = max(s.get(nm, 0.), v)
    base = [node((x, y, X.ZS0)) for x, y in B['v']]; r0 = node(RI.way(name, za)[0]); r1 = node(RI.way(name, zb)[0]); return s, [1e3*math.hypot(*u[b][:2]) for b in base], [np.linalg.norm(F[q][:3])/1e6 for q in (r0, r1)], [np.linalg.norm(F[q][3:])/1e6 for q in (r0, r1)], [F[b][2]/1e6 for b in base], 1e3*math.hypot(*u[f][:2])
PIN = 1.6e6                                                                                         # N, shear pin of a damper; the quick push of 1 m/s2 with factor needs 1.37
def main():
    R = []; out = []
    for bay in ('fore', 'aft'):
        q = loop(bay, True, True); q = [*q[1], q[5]]
        for nm, a in (('all feet fixed', (False, False)), ('exchangers slide', (True, False)), ('all slide, no friction', (True, True, 0., None)), ('all slide, friction 5 %', (True, True, .05, q)), ('all slide, friction 10 %', (True, True, .10, q)), *[(f'friction 5 %, {w} held by {PIN/1e6:.1f} MN: damper seized until its pin shears', (True, True, .05, q, tuple(PIN if j == i else 0. for j in range(3)))) for i, w in enumerate(('exchanger 1', 'exchanger 2', 'column'))]):
            s, mv, F, M, V, c = loop(bay, *a); w = max(s, key=s.get); print(f'   {bay}, {nm}: {s[w]:.0f} MPa in {w} (allowed about {ALLOW:.0f}); '+', '.join(f'{k} {v:.0f}' for k, v in s.items())); print(f'       feet of the exchangers move {mv[0]:.0f} and {mv[1]:.0f} mm, of the column {c:.0f}; reactor nozzles hot {F[0]:.1f} MN {M[0]:.1f} MNm, cold {F[1]:.1f} MN {M[1]:.1f} MNm; feet up or down {V[0]:.1f} and {V[1]:.1f} MN'); out.append((bay, nm, round(s[w]), w, *(round(v) for v in mv), round(c), *(round(v, 1) for v in F+M+V)))
    with open(f'{HERE}/lead_growth.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'feet', 'MPa at most', 'where', 'exchanger 1 moves, mm', 'exchanger 2 moves, mm', 'column moves, mm', 'MN on the hot nozzle of the reactor', 'MN on the cold one', 'MNm hot', 'MNm cold', 'MN on the feet of exchanger 1 from growth', 'MN exchanger 2']); c.writerows(out)
if __name__ == '__main__': main()
