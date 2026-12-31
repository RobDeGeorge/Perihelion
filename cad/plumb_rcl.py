"""Fuel for the two fuel cells of the reactor cooling, FCR-N in 06RP06 and FCR-S in 06RS03: 30 days without the ship. Sheet P-234.   run: python plumb_rcl.py prints the numbers"""
import functools, math, types
import plumb_types
import plumb_cryo as CR
from plumb_kit import check
N = types.SimpleNamespace; G = 'NS'
KW, DAYS, ETA, LHV, OH = 25., 30., .50, 120.0, 7.94          # set E, sheet E-716: electricity of one cell; days; share of the lower heating value; MJ/kg; kg oxygen a kg hydrogen
APART = dict(H2=2500., O2=20000.); PURGE = .02          # kg set apart for both cells together; part blown off to keep the cells clean, assumed
K = {'N': -1, 'S': 1}; ROOM = {'N': '06RP06', 'S': '06RS03'}; YR = {'N': (-314.5, -321.5), 'S': (-372., -379.)}; XR = {'N': (-22.3, -20.0), 'S': (24.6, 22.2)}
TANK = {'N': ('HT-32-5', 'OT-21-1'), 'S': ('HT-32-3', 'OT-21-3')}; XH, XO, YH, YO, ZT = 44.2, 28., -304., -304.6, 60.6          # risers behind the halls; level between the roof of the shield tank and the hull, which is at z 61.7 here
YT = {'N': -253.1, 'S': -231.6}          # beside the vents of HT-32-5 and HT-32-3; HT-32-6 stands empty
IN = .0266; JACK = .0603          # DN 25 inside; outer pipe DN 50 with nitrogen
KEEP = N(kpa=130., q=2., area=9.)          # kPa absolute the cell wants, assumed; W/m2K and m2 of the case of an evaporator
WALL = dict(H2=N(rho=70.8, ev=446., cp=14.0, mu=8.8e-6, R=4124.), O2=N(rho=1141., ev=213., cp=.92, mu=2.0e-5, R=259.8))
@functools.lru_cache(None)
def runs():
    o = []
    for g in G:
        k = K[g]; q = lambda *P: [(k*x, y, z) for x, y, z in P]; a, b = YR[g]; xh, xo = abs(XR[g][0]), abs(XR[g][1])
        o.append(('hydrogen gas', f'HG-06-{g} to FCR-{g}', JACK, q((47.4, YT[g], 33.9), (XH, YT[g], 33.9), (XH, YH, 33.9), (XH, YH, ZT), (XH, b, ZT), (xh, b, ZT), (xh, b, 68.3))))
        o.append(('oxygen gas', f'OG-06-{g} to FCR-{g}', JACK, q((26., -294., 33.5), (26., YO, 33.5), (XO, YO, 33.5), (XO, YO, ZT), (XO, a, ZT), (xo, a, ZT), (xo, a, 68.3))))
        w = (-19., -320.) if g == 'N' else (21., -376.); o.append(('product water', f'PW-06-{g} from FCR-{g} into the shield tank', .034, [(*w, 68.3), (*w, 55.75)]))
    return o
@functools.lru_cache(None)
def calc():
    o = N(g={}); o.h2s = KW/ETA/LHV/1000          # kg/s
    o.h2 = o.h2s*86400*DAYS*(1+PURGE); o.o2 = o.h2*OH; o.both = dict(H2=2*o.h2, O2=2*o.o2)
    for f in APART: check(o.both[f] < .92*APART[f], f'Fuel for 30 days, both cells at 25 kW, {f}, kg, under 92 % of what is set apart', f'{o.both[f]:,.0f} of {APART[f]:,.0f}')
    o.eta = max(2*KW*86400*DAYS*(1+PURGE)/LHV/1000/APART['H2'], 2*KW*86400*DAYS*(1+PURGE)/LHV/1000*OH/APART['O2']); o.days = {f: DAYS*APART[f]/o.both[f] for f in APART}
    for g in G:
        r = {}
        for f, (s, t, d, p) in zip(('H2', 'O2'), [r_ for r_ in runs() if r_[1].endswith('FCR-'+g)]):
            w = WALL[f]; m = o.h2s*(OH if f == 'O2' else 1.); L = CR.plen(p); rho = KEEP.kpa*1000/w.R/288; v = m/rho/(math.pi/4*IN**2); Re = rho*v*IN/w.mu; fr = 64/Re if Re < 2300 else (-1.8*math.log10((5e-5/IN/3.7)**1.11+6.9/Re))**-2; dp = (fr*L/IN+20)*rho*v*v/2000; heat = m*(w.ev+w.cp*(280-(21 if f == 'H2' else 92))); case = heat*1000/KEEP.q/5/KEEP.area*5
            r[f] = N(m=m, L=L, v=v, dp=dp, kw=heat, dT=case, tag=t); check(dp < 5., f'{t}: loss, kPa, under 5', f'{dp:.1f}'); check(case < 110., f'{t}: case of the evaporator stands colder than the hall by K, under 110, no air turns liquid on it', f'{case:.0f}')
        o.g[g] = r
    V_ = o.h2s*WALL['H2'].R*288/110e3; o.blow = N(q=V_*1000, kw=V_*3.5/2.5*110.*((130/110)**(1/3.5)-1)/.4); o.water = (o.h2+o.o2)/DAYS; o.warm = KW*(1/ETA-1); T = {t.tag: t for t in CR.calc().T}; o.part = {t: (APART[f]/2, APART[f]/2/(WALL[f].rho*T[t].V)*100, T[t].V) for g in G for f, t in zip(('H2', 'O2'), TANK[g])}; return o
def valves():
    o = []
    for g in G:
        for f, n, w in (('H', 'hydrogen', 'hydrogen, warm gas'), ('O', 'oxygen', 'oxygen, warm gas')): o += [(f'XV-15-{f}{g}', f'{n.capitalize()} for FCR-{g}, behind the evaporator', w, 25, 'motor, battery', 'stays'), (f'XV-06-{f}{g}1', f'{n.capitalize()} for FCR-{g}, before the room', w, 25, 'spring, 24 V', 'shuts'), (f'XV-06-{f}{g}2', f'{n.capitalize()} for FCR-{g}, in the room', w, 25, 'spring, 24 V', 'shuts')]
    return o
def equip(): return [(f'BL-15-H{g}', f'Hydrogen blower for FCR-{g}, 110 to 130 kPa, no spark', 'Propellant hall', '0.4 x 0.4 x 0.5') for g in G]+[(f'EV-15-{f}{g}', f'Evaporator, {n}, for FCR-{g}: coil in a closed case', h, 'case 1.5 x 1.5 x 0.8') for g in G for f, n, h in (('H', 'hydrogen', 'Propellant hall'), ('O', 'oxygen', 'Oxygen, upper'))]
def loads(): return [(f'BL-15-H{g}', f'Hydrogen blower for FCR-{g}, on the bus of RCB-{g}', '', 15, .25, 480, 3, 'life safety', 'A' if g == 'S' else 'B', 'yes') for g in G]+[(f'EV-15-{f}{g}', f'Heater of the evaporator, reserve, on the bus of RCB-{g}', '', 15, 2., 480, 3, 'life safety', 'A' if g == 'S' else 'B', 'yes') for g in G for f in 'HO']
def points(): return [(f'{t}-15-{f}{g}', n, 'AI', u, c) for g in G for f in 'HO' for t, n, u, c in (('TT', 'gas behind the evaporator', 'K', 'under 250: heater; under 230: valve shuts'), ('PT', 'gas pressure', 'kPa', 'under 125: alarm'), ('PJ', 'nitrogen between the two pipes', 'kPa', 'change: one pipe leaks, alarm; with gas in the room both valves shut'))]+[(f'LT-{t[3:]}R', f'kept for the reactor cooling: {APART[f]/2000:.2f} t in {t}', 'AI', 't', 'shuts the outlet valve of the tank to the engines; only the captain and the chief engineer together may take it off') for g in G for f, t in zip(('H2', 'O2'), TANK[g])]
def open_points(): return [('Gas for the reactor cooling cells: pressure', f'The cells get {KEEP.kpa:.0f} kPa absolute. A hydrogen tank can be at 110 kPa: a small blower helps then. Set E to confirm.', 'Electrical'), ('Water of the reactor cooling cells', f'{calc().water:.0f} kg a day from each cell falls through a pipe DN 25 into the shield tank below, with an air gap. Without gravity it needs a small pump.', 'Electrical'), ('Gas from tanks without gravity', 'The pipe may bring liquid: the evaporator is sized for it. How the liquid sits in the tanks is not checked.', 'Lead')]
if __name__ == '__main__':
    o = calc(); print({k: v for k, v in vars(o).items() if k != 'g'}); [print(g, f, vars(q)) for g, r in o.g.items() for f, q in r.items()]
