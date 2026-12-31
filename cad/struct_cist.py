"""Second, independent count of the cistern after a dump of lead (set M: M-268), and how far the lead may lean.   run: python struct_cist.py"""
import math, numpy as np
SB = 5.67e-8; A = 9500.; ML = 25000e3; TF = 600.6; HF = 23e3
def run(mg=.1, br=.3, out='bare', T0=1560., k_br=.3, m_l=ML, kmg=4., days=60, eps=.8, roof=.4, dt=20., cool=0.):
    """one strip of the floor: lead (one lump) / magnesia / insulating brick / floor steel / space / hull / outside; roof lining into the hall. Explicit steps. out: bare, blanket (as elsewhere on the ship) or shield (plate for debris, no blanket)"""
    n1, n2, n3 = 5, 12, 10; dz = np.r_[[mg/n1]*n1, [br/n2]*n2]; k = np.r_[[kmg]*n1, [k_br]*n2]; rc = np.r_[[2900*1150.]*n1, [900*1000.]*n2]; T = np.full(n1+n2, 280.); Tr = np.linspace(290., 290., n3); dr = roof/n3; Hl = 147*T0; hl = m_l/A
    Ts, Th, Tb = 250., 220., 180.; pk = {}; rec = {}; R = lambda a, b, ea, eb: SB*(a**4-b**4)/(1/ea+1/eb-1)
    N = int(days*86400/dt); H0 = lambda T: 147*T if T <= TF else 147*T+HF; H = H0(T0)
    for i in range(N):
        TL = H/147 if H < 147*TF else (TF if H < 147*TF+HF else (H-HF)/147)
        g = 1/(dz/2/k); q01 = (TL-T[0])/(1/g[0]+1/2000.); q = (T[:-1]-T[1:])/(1/g[:-1]+1/g[1:]); qs = (T[-1]-Ts)*g[-1]
        qh = R(Ts, Th, eps, eps)+1.5*max(Ts-Th, 0.)**1.0*0+1.0*(Ts-Th)      # radiation and a little gas between floor and hull
        if out == 'bare': qo = eps*SB*Th**4
        elif out == 'blanket': qo = .3*(Th-150.)
        else: qo = R(Th, Tb, eps, eps); Tb += dt*(qo-eps*SB*Tb**4)/(6e-3*2700*900.)
        qr0 = R(TL, Tr[0], .6, .6)+2.; qr0 = min(qr0, (TL-Tr[0])*400); qr = (Tr[:-1]-Tr[1:])*.3/dr; qe = (Tr[-1]-313.)*1/(dr/2/.3+1/8.)
        H -= dt*(q01+qr0)/hl; T += dt*(np.r_[q01, q]-np.r_[q, qs])/(rc*dz); Tr += dt*(np.r_[qr0, qr]-np.r_[qr, qe])/(900*1000.*dr); Ts += dt*(qs-qh)/(350*480.); Th += dt*(qh-qo)/(25e-3*7850*480.*1.4)
        t = (i+1)*dt/86400
        for n, v in (('floor', Ts), ('hull', Th), ('lead', TL), ('roof', qe)):
            if v > pk.get(n, (0, 0))[0]: pk[n] = (v, t)
        if any(abs(t-d) < dt/2/86400 for d in (1, 3, 10, 30)): rec[round(t)] = (round(TL-273), round(Ts-273), round(Th-273))
    return dict(floor=(pk['floor'][0]-273, pk['floor'][1]), hull=(pk['hull'][0]-273, pk['hull'][1]), roof=(pk['roof'][0]*A/1e6, pk['roof'][1]), rec=rec)
if __name__ == '__main__':
    for n, kw in (('as M: 100 + 300, hull bare', {}), ('the same, debris plate outside, no blanket', dict(out='shield')), ('the same, blanket outside as elsewhere', dict(out='blanket')), ('brick 0.4 W/mK, plate outside', dict(out='shield', k_br=.4)), ('old floor, 200 magnesia, blanket', dict(mg=.1, br=.1, k_br=4., out='blanket', dt=4., days=4))):
        r = run(**kw); print(f'{n:45s} floor {r["floor"][0]:.0f} degC day {r["floor"][1]:.1f}, hull {r["hull"][0]:.0f} day {r["hull"][1]:.1f}, through roof {r["roof"][0]:.1f} MW day {r["roof"][1]:.1f}', r['rec'], flush=True)
    V = ML/9560/A; g = 9.81
    for nm, L in (('along the ship', 80.), ('across', 120.)):
        for a in (.02, .04, .065, .1, .2, .5):
            s = a/g*L/2; d = V+s if s <= V else math.sqrt(2*V*L*a/g); print(nm, a, 'm/s2: deepest', round(d, 2), 'm', round(d*9560*g/1e3), 'kPa')
