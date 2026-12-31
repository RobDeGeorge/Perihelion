"""Columns of the cistern in hot lead: heated from all sides, no loss at all from their hollow (set M: this is what governs). Steel and force when one column is hot and its neighbours are not.   run: python struct_column.py"""
import numpy as np
from scipy.linalg import solve_banded
E20, AL = 210e3, 1.2e-5
kE = lambda T: float(np.interp(T, (100, 200, 300, 400, 500), (1., .9, .8, .7, .6))); kY = lambda T: float(np.interp(T, (20, 100, 200, 300, 400, 500), (1., .95, .9, .85, .8, .6)))          # stiffness as EN 1993-1-2; strength of S690QL lower than there, from memory: maker
def heat(lay, steel, side, thick=.27, T0=1560., days=60, dt=900., loss=0., cool=0., lim=1e9, Tg=385.):
    """cool: W/m2K from the steel to nitrogen of Tg (112 degC after a dump, M-269) that a fan drives through the hollow; lim: K, the third answer is the hour when the steel gets there
    lay: [(m, W/mK, kg/m3, J/kgK)] from the lead inwards; flat, with the outer area of a square column of `side` for each layer; lead: thick m in front of each m2, loses nothing but to the column and `loss` W/m2K to the cistern at 400 K"""
    dz, k, rc, A = [], [], [], []; w = side/2+sum(l[0] for l in lay)
    for d, k_, r, c in lay:
        n = max(4, int(d/.015)); q = d/n
        for i in range(n): dz.append(q); k.append(k_); rc.append(r*c); A.append(8*(w-q/2)); w -= q
    dz, k, rc, A = map(np.array, (dz, k, rc, A)); N = len(dz); g = np.r_[A[0]/(dz[0]/2/k[0]), (A[:-1]+A[1:])/2/(dz[:-1]/2/k[:-1]+dz[1:]/2/k[1:]), 4*side/(dz[-1]/2/k[-1])]; C = np.r_[9560*147*thick*A[0], rc*dz*A, 4*side*steel*7850*520]; T = np.r_[T0, np.full(N+1, 293.)]; L = 9560*23e3*thick*A[0]; pk = (0, 0); t = 0.; hr = None; cw = cool*4*(side-2*steel)
    while t < days*86400:
        a = np.zeros((3, N+2)); b = C/dt*T; b[-1] += cw*Tg; a[1] = C/dt; a[1, :-1] += g; a[1, 1:] += g; a[0, 1:] = -g; a[2, :-1] = -g; a[1, -1] += cw; G0 = loss*A[0]; a[1, 0] += G0; b[0] += G0*400.
        if T[0] <= 600.6 and L > 0: a[1, 0] = 1.; a[0, 1] = 0.; b[0] = 600.6; Tn = solve_banded((1, 1), a, b); L -= (g[0]*(600.6-Tn[1])+G0*200.6)*dt
        else:
            Tn = solve_banded((1, 1), a, b)
            if L > 0: Tn[0] = max(Tn[0], 600.6)
        T = Tn; t += dt
        if hr is None and T[-1] > lim: hr = t/3600
        if T[-1] > pk[0]: pk = (T[-1], t/86400)
    return pk[0]-273, pk[1], hr
D, B, P = (.05, 4., 2900, 1150), lambda d: (d, .3, 900, 1000), lambda d: (d, .035, 350, 1000)          # dense brick, insulating brick, microporous board (0.035 W/mK, to 1,000 degC; from memory)
CASES = {'brick 0.4 m': [D, B(.35)], 'brick 0.5 m': [D, B(.45)], 'brick 0.4 m, 50 mm of it microporous': [D, B(.30), P(.05)], 'brick 0.4 m, 100 mm of it microporous': [D, B(.25), P(.10)]}
COL = dict(CC4=(500., 25., 4.935, 15.46), CC5=(1500., 85., 194.6, 266.9))          # side, plate mm; MN on it, MN it holds cold (S-133)
def force(m, T, hot):
    """MN: load, and what a hot piece of `hot` m adds if the stiff floor FL7 above does not give way at all"""
    s, t, N, R = COL[m]; A = (s*s-(s-2*t)**2)/1e6; k = kE(T); return N, E20*1e6*k*A*AL*(T-20)*hot/12./1e6, R*min(k, kY(T))
LIMIT = {m: next(T for T in range(400, 20, -1) if sum(force(m, T, 3.)[:2]) <= force(m, T, 3.)[2]) for m in COL}          # degC at which 3 m of hot column use all it holds, floor does not give way
if __name__ == '__main__':
    print('limit, degC', LIMIT)
    for n, lay in CASES.items():
        for c in (0., 5., 10.):
            o = []
            for m in COL: T, d, h = heat(lay, COL[m][1]/1e3, COL[m][0]/1e3, 1., loss=3., cool=c, lim=LIMIT[m]+273); N, H, R = force(m, T, 3.); o.append(f'{m} {T:.0f} degC day {d:.1f}, {(N+H)/R:.0%}, limit after {h and round(h)} h')
            print(f'{n:38s} fan {c:.0f} W/m2K:', '; '.join(o), flush=True)
