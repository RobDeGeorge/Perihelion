"""Do real cables, which only pull, keep the pair straight?  Two rigid ships, side weights as points, every cable a spring with a little damping.
Works in the frame that turns once a minute: finds the steady position, then the eigenvalues of small motions. A positive real part grows.
Only the stretch of the cables is damped. Sloshing is not in it: without side weights the spin is not the state of least energy, so losses inside the ships would tip it over slowly.
run: python study/twin/cables.py"""
import json, math, os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
H = os.path.dirname(os.path.abspath(__file__)); W = 2*math.pi/60; OM = np.array([0, W, 0.]); G = 9.81; RR = G/W**2; EA_ = 230e9; SIG = 500e6
Y7 = (440, 325, 200, 80, -40, -180, -300)            # hull places of the drawings session, from the centre of mass; the four cables at the nacelles are left out
X7 = (52, 52, 30, 30, 30, 52, 52)                     # narrower over the spine, where the carrying core is
def case(M, J, a=0., mw=0., ys=(-300, -100, 100, 300), ye=350., zeta=.02, xs=None):
    """a, mw: distance and mass of a side weight; ye: where its cables hold on the ships, fore and aft of the centre"""
    n = 4 if mw else 2; m = np.array([M, M]+[mw]*(n-2)); X0 = np.array([[0, 0, -RR], [0, 0, RR], [a, 0, 0], [-a, 0, 0]])[:n]; flip = [np.eye(3), np.diag([-1., 1, -1])]
    C = []                                              # body, point, body, point, share of pull
    zt = 25.
    for y, xx in zip(ys, xs or [62.]*len(ys)):
        for x in (-xx, xx): C.append((0, np.array([x, y, zt]), 1, np.array([-x, y, zt]), M*G/(2*len(ys))))
    if mw:
        for k, sx in ((2, 1), (3, -1)):
            for s in (0, 1):
                for y in (-ye, ye):
                    x = 62.*sx*(1 if s == 0 else -1); C.append((s, np.array([x, y, zt]), k, np.zeros(3), None))
    def P(b, p, X, R): return X[b]+(R[b]@flip[b]@p if b < 2 else 0)
    I3 = [np.eye(3)]*2; L0, K = [], []
    for c in C:
        d = np.linalg.norm(P(c[2], c[3], X0, I3)-P(c[0], c[1], X0, I3)); T = c[4]
        if T is None: ex = abs((P(c[0], c[1], X0, I3)-X0[c[2]])[0])/d; T = mw*W*W*a/(4*ex)
        k = T/SIG*EA_/d; K.append(k); L0.append(d-T/k)
    JJ = np.diag(J)
    def f(s):
        X, V = s[:3*n].reshape(n, 3), s[3*n:6*n].reshape(n, 3); r, w = s[6*n:6*n+6].reshape(2, 3), s[6*n+6:].reshape(2, 3); R = [Ro.from_rotvec(q).as_matrix() for q in r]
        F = np.zeros((n, 3)); T = np.zeros((2, 3))        # w: turning rate relative to the frame, in frame axes
        pull = []
        for c, l0, k in zip(C, L0, K):
            arm = [(R[b]@flip[b]@p if b < 2 else np.zeros(3)) for b, p in ((c[0], c[1]), (c[2], c[3]))]; p = X[c[2]]+arm[1]-X[c[0]]-arm[0]; l = np.linalg.norm(p); u = p/l
            v = V[c[2]]-V[c[0]]+(np.cross(w[c[2]], arm[1]) if c[2] < 2 else 0)-np.cross(w[c[0]], arm[0]); t = k*(l-l0)
            t = max(0., t+zeta*2*math.sqrt(k*m[min(c[2], n-1)])*(v@u)); pull.append(t); F[c[0]] += t*u; F[c[2]] -= t*u; T[c[0]] += np.cross(arm[0], t*u)
            if c[2] < 2: T[c[2]] -= np.cross(arm[1], t*u)
        A = F/m[:, None]-2*np.cross(OM, V)-np.cross(OM, np.cross(OM, X)); dw, dr = [], []
        for i in range(2):
            Jw = R[i]@flip[i]@JJ@flip[i].T@R[i].T; wt = w[i]+OM; dw.append(np.linalg.solve(Jw, T[i]-np.cross(wt, Jw@wt))-np.cross(OM, w[i]))
            q = r[i]; dr.append(w[i]-.5*np.cross(q, w[i])*-1*-1+np.cross(q, np.cross(q, w[i]))/12)
        f.pull = pull; return np.concatenate([V.ravel(), A.ravel(), np.ravel(dr), np.ravel(dw)])
    N = 6*n+12; ix = np.r_[0:3*n, 6*n:6*n+6]; sc = np.r_[np.ones(3*n), np.full(6, 1e-2)]
    def res(q): s = np.zeros(N); s[ix] = q*sc; a_ = f(s); return np.r_[a_[3*n:6*n], a_[6*n+6:]*300, 1e-6*q[:3*n]]
    q = least_squares(res, np.r_[X0.ravel(), np.zeros(6)], x_scale='jac', xtol=1e-14, ftol=1e-14, gtol=1e-14).x; s0 = np.zeros(N); s0[ix] = q*sc; bad = np.abs(res(q)[:-3*n]).max(); pull = [x/1e6 for x in f.pull]
    A = np.zeros((N, N))
    for j in range(N):
        h = 1e-3 if j < 6*n else 1e-6; e = np.zeros(N); e[j] = h; A[:, j] = (f(s0+e)-f(s0-e))/(2*h)
    ev, vec = np.linalg.eig(A); i = ev.real.argmax(); vv = np.abs(vec[:, i])
    return dict(grow=float(ev.real.max()), freq=float(ev[i].imag), efold_s=float(1/ev.real.max()) if ev.real.max() > 1e-6 else None, residual=float(bad), pull_MN=[round(min(pull)), round(max(pull))], yaw_pitch_roll=[float(x) for x in vv[6*n:6*n+3]], rest_deg=[[round(math.degrees(x), 2) for x in s0[6*n+3*i:6*n+3*i+3]] for i in (0, 1)], rest_pos=[[round(float(x), 1) for x in s0[3*i:3*i+3]] for i in range(n)])
if __name__ == '__main__':
    t = json.load(open(H+'/twin.json')); M = t['mass_t']*1e3; J = (6.05e13, 5.23e12, 6.27e13); out = {}
    for name, kw in [('pair alone', {}), ('pair alone, seven places', dict(ys=Y7)), ('seven places, side weights 19 kt at 1800 m', dict(ys=Y7, a=1800, mw=19e6)), ('seven places, x 30 over the spine', dict(ys=Y7, xs=X7)), ('the same with side weights', dict(ys=Y7, xs=X7, a=1800, mw=19e6))]+[(f'side weights {mw/1e6:.0f} kt at {a} m, held at +-{ye} m', dict(a=a, mw=mw, ye=ye)) for a in (900, 1800) for mw in (19e6, 40e6, 76e6, 120e6) for ye in (350,)]:
        r = case(M, J, **kw); out[name] = r; print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != 'yaw_pitch_roll'}, [round(x, 3) for x in r['yaw_pitch_roll']])
    json.dump(out, open(H+'/cables.json', 'w'), indent=1)
