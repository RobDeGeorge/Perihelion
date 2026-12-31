"""Cistern without field plates: lead floats against roof or walls. How warm does the steel behind the lining get, for ever and without any power?   run: python struct_float.py"""
import numpy as np
from scipy.linalg import solve_banded
SB = 5.67e-8
def run(d=.4, thick=.27, ks=.3, h=5., steel=.045, T0=1560., Ta=313., days=120, dt=600., dense=.05, eps=.8):
    """lead layer (one lump, melts at 600 K) on 50 mm dense brick (4 W/mK) and insulating brick, steel plate, then air that carries h W/m2K and radiation to walls at Ta. No loss on the free side of the lead: safe side"""
    n1, n2 = 4, 28; dz = np.r_[[dense/n1]*n1, [(d-dense)/n2]*n2]; k = np.r_[[4.]*n1, [ks]*n2]; rc = np.r_[[2900*1150.]*n1, [900*1000.]*n2]; N = n1+n2; T = np.r_[T0, np.full(N, 300.), 300.]; g = np.r_[1/(dz[0]/2/k[0]), 1/(dz[:-1]/2/k[:-1]+dz[1:]/2/k[1:]), 1/(dz[-1]/2/k[-1])]
    C = np.r_[9560*147*thick, rc*dz, steel*7850*480]; L = 9560*23e3*thick; pk = (0, 0); t = 0.; hit = {}
    while t < days*86400:
        ho = h+eps*SB*(T[-1]**2+Ta**2)*(T[-1]+Ta); a = np.zeros((3, N+2)); b = C/dt*T; a[1] = C/dt; a[1, :-1] += g; a[1, 1:] += g; a[0, 1:] = -g; a[2, :-1] = -g; a[1, -1] += ho; b[-1] += ho*Ta
        if T[0] <= 600.6 and L > 0: a[1, 0] = 1.; a[0, 1] = 0.; b[0] = 600.6; Tn = solve_banded((1, 1), a, b); L -= g[0]*(600.6-Tn[1])*dt
        else: Tn = solve_banded((1, 1), a, b); Tn[0] = max(Tn[0], 600.6) if L > 0 else Tn[0]
        T = Tn; t += dt
        for q in (100, 200):
            if T[-1]-273 > q and q not in hit: hit[q] = round(t/3600)
        if T[-1] > pk[0]: pk = (T[-1], t/86400)
    return round(pk[0]-273), round(pk[1], 1), hit
A_ROOF, A_WALL, A_COL = 120*80., 2*(120+80)*9., (80*4*.5+16*4*1.5)*9.
if __name__ == '__main__':
    for d in (.3, .4, .5):
        for th in (.27, 1., 2.6): print(f'lining {d} m, lead {th} m thick:', {n: run(d, th, h=h) for n, h in (('fans', 5.), ('no air moves, radiation only', 0.))}, flush=True)
    m = .05*2900+.35*900; print('upper walls', A_WALL, 'columns', A_COL, 'm2;', round((A_WALL+A_COL)*m/1e3), 't of brick at 0.4 m,', round(m), 'kg/m2; roof', round(A_ROOF*m/1e3), 't, counted already?')
