"""Steel shells of the lead loops: how warm they are, with gas along them and without. One slice of wall, heat only outwards. By hand and first order; an engineer has to check it.
usage: python lead_shell_cooling.py   writes lead_shell_cooling.csv"""
import math, csv, os, sys
import numpy as np
from gas_values import *
pi = math.pi; HERE = os.path.dirname(os.path.abspath(__file__)); BAD = []
LIMIT = 823.          # K, steel 9Cr-1Mo for its whole life at the stress it has here (ASME codes go to about 920 K with less stress)
TG, DTG = 660., 50.  # K, gas from the outlet of the compressor, and how much it warms
CP, KB, KW, KF = CP_GAS, .20, .034, .10     # He/Xe 40 g/mol; board inside that bears the lead (assumed, for the maker), microporous board outside, W/mK; fibre in the gas pipes
RHO = P_GAS*MOL/8.314/(TG+DTG/2)
# name: radii inside lining, brick, steel; outside of steel, of the fibre; heat that stays in the core when the lead has gone, J/K per metre; steel MPa with lead at rest
def W(R, core, kin=None): return dict(R=R[:5], core=core, kin=kin)
def layers(w, kb=KB, n=(6, 24, 6, 24)):
    r0, r1, r2, r3, r4 = w['R']; P = [(r0, r1, 28., 3100*1200.), (r1, r2, w['kin'] or kb, 130*1100. if w['kin'] else 1300*1050.), (r2, r3, 28., 7750*650.), (r3+.04, r4, KW, 130*1100.)]; r, k, c, t = [r0], [], [], []
    for i, (a, b, k_, c_) in enumerate(P): g = np.linspace(a-(.04 if i == 3 else 0), b, n[i]+1)[1:]; r += list(g); k += [k_]*n[i]; c += [c_]*n[i]; t += [i]*n[i]
    return np.array(r), np.array(k), np.array(c), np.array(t)
def matrix(w, kb):
    r, k, c, t = layers(w, kb); m = (r[1:]+r[:-1])/2; V = (r[1:]**2-r[:-1]**2)*pi*c; G = 2*pi/(np.log(r[1:-1]/m[:-1])/k[:-1]+np.log(m[1:]/r[1:-1])/k[1:]); Gi = 2*pi*k[0]/math.log(m[0]/r[0]); Go = 2*pi/(math.log(r[-1]/m[-1])/k[-1]+1/(8*r[-1])); return V, G, Gi, Go, t
def steady(w, T, gas=None, kb=KB):
    """gas: temperature the gas holds the outside of the steel at, None: no gas. Gives the steel (inside), heat to the gas and to the hall, W/m"""
    V, G, Gi, Go, t = matrix(w, kb); n = len(V); A = np.zeros((n, n)); b = np.zeros(n); js = np.where(t == 2)[0][-1]
    for i in range(n-1): A[i, i] += G[i]; A[i, i+1] -= G[i]; A[i+1, i+1] += G[i]; A[i+1, i] -= G[i]
    A[0, 0] += Gi; b[0] += Gi*T; A[-1, -1] += Go; b[-1] += Go*300.
    if gas: A[js] = 0; A[js, js] = 1; b[js] = gas
    x = np.linalg.solve(A, b); qi = Gi*(T-x[0]); qo = Go*(x[-1]-300); return x, qi-qo if gas else 0., qo, x[np.where(t == 2)[0][0]]
def run(w, T, x, hours, dump=None, gas=None, kb=KB, dt=60.):
    """after the gas stops: lead stays at T until `dump` (h), then only what is left in the core warms the wall; gas(t) temperature on the steel or None"""
    V, G, Gi, Go, t = matrix(w, kb); n = len(V); M = np.zeros((n+1, n+1)); C = np.append(V, w['core']); I = np.where(t == 2)[0]; js = I[-1]
    for i in range(n-1): M[i, i] += G[i]; M[i, i+1] -= G[i]; M[i+1, i+1] += G[i]; M[i+1, i] -= G[i]
    M[0, 0] += Gi; M[0, n] -= Gi; M[n, n] += Gi; M[n, 0] -= Gi; M[n-1, n-1] += Go; b = np.zeros(n+1); b[n-1] = Go*300.; x = np.append(x, T); o = []
    B1 = np.linalg.inv(np.diag(C/dt)+M); 
    M2 = M.copy(); M2[n] = 0; B2 = np.linalg.inv(np.diag(C/dt)+M2)
    for s in range(int(hours*3600/dt)):
        h = s*dt/3600; x = (B2 if dump is None or h < dump else B1)@(C/dt*x+b)
        if gas and gas(h): x[js] = gas(h)
        o.append((h, x[I].max()))
    return o
def when(o, lim=LIMIT): return next((h for h, T in o if T > lim), None)
def table(LEN):
    """LEN: metres of wall, from lead_exchangers.py: (name, radii, core J/K m, inside K, m in the fore bay, m in the aft bay)"""
    tot = {0: [0., 0.], 1: [0., 0.]}; R = []
    print(f'   wall with board of {KB} W/mK inside, {KW} outside; gas {TG:.0f} K in, {TG+DTG:.0f} K out; steel allowed {LIMIT:.0f} K for life')
    for nm, r, core, T, *m in LEN:
        w = W(r, core, KF if nm.startswith('gas pipe') else None); rs = r[3]; Tg = TG+DTG; x, qg, qh, s = steady(w, T, Tg); pitch = .5; vch = qg*pitch/2/CP/DTG/RHO/(.06*.012); Re = RHO*vch*.02/6e-5; h = .023*Re**.8*.25**.4*.10/.02; film = qg*pitch/(2*pi*rs)/(.06*h); fin = qg/(2*pi*rs)*pitch**2/(8*28*(rs-r[2])); hot = s+film+fin
        x0 = steady(w, T, None)[3]; y = steady(w, T, Tg+film+fin)[0]; o = run(w, T, y, 60); t = when(o); a = run(w, T, y, 200, .15); pk = max(v for _, v in a); wh = when(a); cold = max(v for h_, v in run(w, T, y, 200, .15, lambda h_: None if h_ < 2 else Tg+film+fin))
        for i in (0, 1): tot[i][0] += qg*m[i]; tot[i][1] += qh*m[i]
        R.append([nm, f'{T:.0f}', f'{x0:.0f}', f'{hot:.0f}', f'{qg/1e3:.1f}', f'{qh/1e3:.2f}', f'{m[0]:.0f}', f'{m[1]:.0f}', f'{vch:.1f}', f'{t:.1f}' if t else 'over 60', f'{wh:.1f}' if wh else 'never', f'{pk:.0f}', f'{cold:.0f}'])
        print(f'   {nm}: without gas {x0:.0f} K for ever; with it {hot:.0f} K at the hottest spot (gas in the channel {vch:.1f} m/s, film {film:.0f} K, between two channels {fin:.0f} K); {qg/1e3:.1f} kW/m to the gas, {qh/1e3:.2f} to the hall. Gas stops: 823 K after {t and round(t, 1)} h with the lead in; lead dumped at once: after {wh and round(wh, 1)} h, {pk:.0f} K in the end; blower back after 2 h: {cold:.0f} K at most')
    csv.writer(o := open(f'{HERE}/lead_shell_cooling.csv', 'w', newline='')).writerows([['wall', 'lead or gas inside, K', 'steel without gas, K', 'steel with gas, hottest, K', 'kW/m to the gas', 'kW/m to the hall', 'm in the fore bay', 'm in the aft bay', 'm/s in the channels', 'h to 823 K, gas stopped, lead still inside', 'h to 823 K, gas stopped, lead dumped at once', 'K in the end after the dump, no gas ever', 'K at most, gas back after 2 h']]+R); o.close(); return R, tot
