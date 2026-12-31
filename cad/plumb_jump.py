"""Plumbing of the halls V14 to V16 (jump drive hall, energy halls): sumps, connections of the cooling water to the shield tank, nitrogen for the ducts of the jump leads, water near the ring; the lines of hydrogen and oxygen to the fuel cells; the pipes over the heads of the two gates. plumb_jump_draw.py draws.
Sizes from source/halls.py, water and heat from mech_jump.py, fire water from fire_jump.py.   run: python plumb_jump.py  prints the numbers"""
import csv, functools, math, os, types
import numpy as np
import plumb_types
import plumb_calc as PC, plumb_cryo as CR
from plumb_kit import check
import halls as HL
HERE = os.path.dirname(os.path.abspath(__file__)); N = types.SimpleNamespace; J, E, SH, PR, OX = HL.JUMP, HL.ENERGY, HL.SHIELD, HL.PROP, HL.OXY; G9 = 9.81; F0 = J['z0']; XC = E['x']
# ------------------------------------------------ pipes over the gates of the main corridor
GATE_TOP, GATE_X, GATE_T, OVER = 3.0, 2.12, .60, dict(big=3.105, small=3.045)          # top of the bulkhead, half its width, m before and behind it where a pipe is already up, height of the axis there
def over_gates(runs):
    """pipes in the corridor that would cut the head of a gate climb over it; changes the runs, gives the tags"""
    out = []
    for r in runs:
        d = r.get('d') or 0; o = [r['pts'][0]]
        for a, b in zip(r['pts'], r['pts'][1:]):
            if abs(a[0]-b[0]) < .01 and abs(a[2]-b[2]) < .01 and abs(a[0]) < GATE_X and 0 < a[2]-d/2 < GATE_TOP:
                s = 1 if b[1] > a[1] else -1; z = OVER['big' if d > .1 else 'small']
                for g in sorted(J['gates'], key=lambda g: s*g):
                    if s*a[1] < s*g-GATE_T and s*g+GATE_T < s*b[1]: o += [[a[0], round(g-s*GATE_T, 3), a[2]], [a[0], round(g-s*GATE_T, 3), z], [a[0], round(g+s*GATE_T, 3), z], [a[0], round(g+s*GATE_T, 3), a[2]]]; out.append(r['tag'])
            o.append(b)
        r['pts'] = o
    return out
# ------------------------------------------------ given and assumed
FC_DAY = dict(H2=11.4, O2=91.)                  # t in 24 h for both fuel cells at 8,682 kW, open point of set E
FC_KPA, FC_ETA = 600., .5                       # kPa wanted at the fuel cells over the hall, pump
LINE_W = 1.0                                    # W/m of heat into a pipe with a vacuum jacket
STORE_BAR = dict(H2=(350., 24.0), O2=(200., 270.))          # bar and kg/m3 of a store of gas at 20 degC
DNS = {15: .0158, 20: .0209, 25: .0266, 32: .0351, 40: .0409, 50: .0525}; JACK = {20: .076, 25: .089, 32: .102, 40: .114, 50: .141}          # inside, outside of the jacket, m
LIQ = dict(H2=(70.83, 1.35e-5, 446.1, 3750.), O2=(1141.2, 1.95e-4, 213.1, 184.))          # kg/m3, Pa s, kJ/kg to evaporate, kJ/kg from the cold gas to 15 degC
SUMP_H = 12.                                    # h to pump the fire water out
FW1 = True          # front wall FW1 of the hall, y -193.5 to -190 (S-150), accepted: True moves the pits and risers here and the main, hoses and extinguishers in fire_jump.py behind it
XS, YS = 33.5, -194.6 if FW1 else -192.2                           # pits of the jump hall, starboard and port
XE_, YE_ = 152.65, -144.5                         # pit of an energy hall
JSW = ((47., -378.), (55., -378.)); ZLOW, ZHIGH = 38.5, 51.          # shield water of set M: connections in the floor of the tank; mouths of the pipes inside the tank
NB = (30., -260.7); NE = (152.7, -127.)          # racks of nitrogen bottles: gallery of the jump hall; floor of an energy hall
TRUNK = {'S': dict(H2=(76.025, 301.946), O2=(75.932, 302.21), water=(76.164, 301.549), vent=(75.84, 302.474)), 'P': dict(H2=(-76.091, 301.757), O2=(-75.998, 302.021), water=(-76.19, 301.474), vent=(-75.906, 302.285))}          # ends of the trunks in the fuel cell rooms, z -1.10 (set D, fuel_cells_connections.csv)
XO = 12.          # x where the oxygen lines leave the hull: between the two halves of the belly radiator (x 14 to 45, set M), 3 m beside the dish of radius 9 round (0, -208)
UNDER = .35          # m from the hull plate to the axis of the lines outside; the places below follow the outer plate of the 3D model (collider) with it
OUT = dict(H2=[(44.6, -186.65, -30.2), (23.3, -186.65, -30.2), (23.3, -186.65, -25.08), (23.3, -176.41, -18.55), (23.3, -176.41, -26.64), (23.3, -169.45, -26.64), (16., -169.45, -19.95), (16., 123.5, -19.95), (16., 123.5, -33.42), (16., 130.4, -33.42), (16., 130.4, -19.95), (16., 131.5, -19.95), (16., 131.5, -22.42), (16., 142.5, -34.32), (16., 152.4, -40.74), (16., 152.4, -31.08), (30.2, 152.4, -31.05), (34.85, 152.4, -29.15), (61.9, 152.4, -17.05), (76., 152.4, -9.3), (76., 169.7, -19.97), (76., 178., -24.04), (76., 214., -26.4), (76., 262.05, -21.13), (76., 296., -14.52), (76., 297.5, -16.2), (76., 300., -16.2)],
           O2=[(1.2, -186.65, -43.35), (1.2, -186.65, -32.95), (1.2, -176.41, -29.25), (1.2, -176.41, -33.35), (1.2, -169.45, -33.35), (1.2, -169.45, -25.35), (1.2, 123.5, -25.35), (1.2, 123.5, -33.35), (1.2, 130.4, -33.35), (1.2, 130.4, -25.35), (1.2, 131.5, -25.35), (1.2, 131.5, -27.2), (1.2, 152.4, -40.7), (1.2, 152.4, -31.05), (1.2, 163., -34.1), (34.2, 163., -34.1), (53.8, 163., -26.22), (66., 163., -20.83), (66., 169.1, -24.1), (66., 177.9, -28.05), (66., 214., -30.48), (66., 246.4, -26.91), (66., 262.15, -25.33), (66., 298., -19.5), (74., 298., -16.6), (74., 300., -16.6)])
RINGS = ((-125.6, -119.4), (-75.7, -69.4), (-25.7, -19.4), (24.3, 30.6), (74.3, 80.6))          # y of the five frames round the spine (3D model), 8 m deep: the lines pass straight through them in sleeves
GAS_B, ZGAS, ZEV = .90, -14.6, -15.0          # m from the end of the trunk to the riser under it; level piece under the hull; top of the evaporator
PW = dict(kgh=2360., kgh_op=2160., t1=70., t2=25., dn=40, id=.0409)          # product water of one unit at 4,800 and at 4,400 kW
q_ = lambda k, *P: [(k*x, y, z) for x, y, z in P]
@functools.lru_cache(None)
def pipes():
    """[(system, tag, outside m, points)]"""
    o = []
    for k, s, i in ((1, 'S', 5), (-1, 'P', 6)):
        o.append(('fire water, pumped', f'SU-32-{i} riser', .060, q_(k, (XS, YS, F0-.8), (XS, YS, 1.1)))); o.append(('fire water, pumped', f'SU-32-{i+2} to the nacelle', .060, q_(k, (XE_, YE_, F0-.8), (XE_, YE_, F0+1.), (XE_, -154.2, F0+1.), (XE_, -154.2, F0+.3))))
        for (x, y), n, z in zip(JSW, ('suction', 'return'), (ZLOW, ZHIGH)): o.append(('shield water', f'JSW-{s} {n} in the tank', .508, q_(k, (x, y, SH['z0']), (x, y, z))))
        o.append(('nitrogen', f'N2-23-{s} to the lead duct', .033, [(NB[0], NB[1], 1.4), (NB[0], NB[1], 10.4), (k*25.35, NB[1], 10.4), (k*25.35, NB[1], 4.05)])); o.append(('nitrogen', f'N2-32-{s} to the duct of the bars', .033, [(NB[0], NB[1], 10.4), (k*28.6, NB[1], 10.4), (k*28.6, NB[1], -24.5), (k*28.6, -241., -24.5), (k*26.05, -241., -24.5)])); o.append(('nitrogen', f'N2-32-E{s} to the duct of the bars', .033, q_(k, (NE[0], NE[1], F0+1.4), (NE[0], NE[1], F0+3.4), (NE[0], -145.9, F0+3.4), (161.4, -145.9, F0+3.4), (161.4, -145.9, -34.2), (161.4, -147.95, -34.2))))
        # hydrogen and oxygen for the fuel cells, outside the pressure hull
        o.append(('liquid hydrogen', f'LF-24-{s} to the fuel cells', JACK[DN()['H2']], q_(k, (43.2, PR['y1']-1., -30.2), (44.6, PR['y1']-1., -30.2), *OUT['H2'])))
        x0, x = (30. if k > 0 else 29.), XO; o.append(('liquid oxygen', f'OF-24-{s} to the fuel cells', JACK[DN()['O2']], q_(k, (x0, -279., -35.5), (x0, -279., -44.8), (x, -279., -44.8), (x, -224.8, -44.8), (x, -213.35, -41.4), (x, -213.35, -43.35), (x, OUT['O2'][0][1], -43.35), *OUT['O2'])))
        # evaporator under the hull, then warm gas up through the floor to the trunks of set D at the corridor wall; product water. The vent is HYV-24 of set M
        T = TRUNK[s]; u = lambda a, b, c=0.: (T[c_][0]*k+.944*a-.330*b, T[c_][1]+.330*a+.944*b, c)
        for c_, n, tag, d, low in (('H2', 'hydrogen gas', f'HG-24-{s} to the fuel cells', .114, [(76.6, 300.)]), ('O2', 'oxygen gas', f'OG-24-{s} to the fuel cells', .073, [(75.4, None), (75.4, 300.)])):          # straight up under its own trunk (sleeves of set D); level only under the hull, over the evaporator
            o.append((n, tag, d, q_(k, u(GAS_B, 0, -4.), u(GAS_B, 0, ZGAS), *[(x_, y_ or u(GAS_B, 0)[1], ZGAS) for x_, y_ in low], (*low[-1], ZEV))))
        c_ = 'water'; P_ = [u(0, 0, -1.1), u(-.95, 0, -1.1), (74., 304.4, -1.1), (68.6, 304.4, -1.1), (68.6, 304.4, -.70), (67.94, 304.4, -.70), (67.94, 201.78, -.70)]
        o.append(('product water', f'PW-24-{s} from the fuel cells', .048, q_(k, *P_)+([(15., 201.78, -.70), (15., 200.95, -.70), (15., 200.95, -.60), (15., 198.6, -.60)] if k > 0 else [(15., 201.78, -.70)])))
    return o+__import__('plumb_fc').runs()
def all_runs(): return [(s, t, p, d) for s, t, d, p in pipes()]
YK, YJ = OUT['H2'][0][1], OUT['H2'][5][1]                   # m, both lines leave the stern block, follow the outside of the joint and turn in to the spine ahead of ring plate RP1 at y -170 (S-150): so they cross no web, no ring plate and no collar
L_LINE = 760.                                   # m of the longest line, first guess for its size; checked below
@functools.lru_cache(None)
def DN(): return {g: next(d for d in sorted(JACK) if drop(g, d, L_LINE)[1] <= dict(H2=2.5, O2=1.2)[g]) for g in FC_DAY}
def drop(g, dn, L):
    """kPa and m/s in one line that feeds one unit"""
    rho, mu = LIQ[g][:2]; m = FC_DAY[g]*1000/86400/2; d = DNS[dn]; v = m/rho/(math.pi/4*d*d); Re = rho*v*d/mu; f = (-1.8*math.log10((5e-5/d/3.7)**1.11+6.9/Re))**-2; return (f*L/d+15)*rho*v*v/2000, v
std = lambda kw: next(k for k in (.75, 1.1, 1.5, 2.2, 3., 4., 5.5, 7.5, 11.) if k >= kw)
@functools.lru_cache(None)
def calc():
    import mech_jump as MJ, fire_jump as FJ; D = MJ.size(); f = FJ.calc(); W, X = D.W, D.X; o = N(D=D, f=f); s = CR.calc().shield
    # sumps
    o.vol = f.vol; o.q = f.vol*1000/2/(SUMP_H*3600); o.qe = f.vol*1000/(SUMP_H*3600); o.kw = std(max(o.q*50, o.qe*12)*G9/1000/.35); side = W.vol/2; o.side = side; o.dEN = side/D.E.area; o.dF = f.vol/D.E.area; o.dJ = f.vol/D.J.area; o.sill = .15
    check(o.dEN < o.sill and o.dF < o.sill, 'Energy hall: all cooling water of one side, or the fire water, stays behind a sill of 0.15 m, m', f'{o.dEN:.2f}, {o.dF:.2f}')
    # heat of one charge in the shield tank
    A = s.a; bT = lambda t: (.128*t-.5)*1e-4; o.rise = A and X.m/998*bT(20)*X.dT/A*1000; o.rise6 = X.m/998*bT(21)*X.room/A*1000; o.free = (54.95-s.wl)*1000; check(o.rise6 < o.free, 'Shield tank: rise of the level when the water goes from 18 to 24 degC stays under the overflow, mm', f'{o.rise6:.0f} of {o.free:.0f}')
    o.brk = .6*math.pi/4*.486**2*math.sqrt(2*G9*(s.wl-SH['z0'])); o.t_shut = 30.; o.lost = o.brk*o.t_shut*.6; o.v = W.ps.v; o.exp = side*3.7e-4*(W.t2-W.t1)*1000; o.expT = math.ceil(o.exp*1.0/500)*1000/1000
    # nitrogen
    o.n2 = f.d
    # lines to the fuel cells
    o.fc = {}
    for g in FC_DAY:
        rho, mu, h1, h2 = LIQ[g]; m = FC_DAY[g]*1000/86400/2; dn = DN()[g]; L = max(CR.plen(p) for t_, t, dd, p in pipes() if t.startswith('LF-24' if g == 'H2' else 'OF-24')); dp, v = drop(g, dn, L); lift = rho*G9*(-3.4+(29.5 if g == 'H2' else 35.2))/1000; need = FC_KPA+dp+lift; kw = m/rho*need/FC_ETA; bar, rg = STORE_BAR[g]
        o.fc[g] = N(m=m, dn=dn, L=L, v=v, dp=dp, lift=lift, need=need, kw=kw, motor=std(kw), inv=math.pi/4*DNS[dn]**2*L*rho, boil=LINE_W*L/1000/h1*86400, heat=m*(h1+h2), store=FC_DAY[g]*1000/rg, tonnes=FC_DAY[g], bar=bar, chill=L)
    check(o.fc['H2'].L <= L_LINE+25 and o.fc['O2'].L <= L_LINE+25, 'Lines to the fuel cells: length used for the size, m', f"{o.fc['H2'].L:.0f}, {o.fc['O2'].L:.0f}"); o.TJ = FC_DAY['H2']*.12; o.ratio = FC_DAY['H2']*1000/(2*o.fc['H2'].inv); p = o.pw = N(q=PW['kgh']/3600, heat=PW['kgh']/3600*4.19*(PW['t1']-PW['t2']), day=2*PW['kgh_op']*24/1000, L=max(CR.plen(q) for s_, t, dd, q in pipes() if t.startswith('PW-24'))); p.v = p.q/1000/(math.pi/4*PW['id']**2); p.loss = CR.water_loss(p.q, PW['id'], p.L*1.3)*G9; p.kw = p.q*(p.loss+100.)/1000/.4; p.motor = next(k for k in (.37, .55, .75) if k >= p.kw)
    g_ = o.riser = {g: FC_DAY[g]*1000/86400/2/((FC_KPA+101.3)*1000/R_/288/1.0)/(math.pi/4*d_*d_) for g, R_, d_ in (('H2', 4124., .1023), ('O2', 259.8, .0627))}; check(max(g_['H2']/30, g_['O2']/20) <= 1, 'Fuel cells: gas in the risers, m/s, hydrogen at most 30, oxygen at most 20', f"{g_['H2']:.0f}, {g_['O2']:.0f}")
    g_ = {t[:7]: (p, d) for s_, t, d, p in pipes() if t[:3] in ('HG-', 'OG-')}; o.gas_c = {s: math.dist(g_['HG-24-'+s][0][0][:2], g_['OG-24-'+s][0][0][:2]) for s in 'SP'}; o.gas_gap = min(o.gas_c.values())-(.114+.073)/2; check(o.gas_gap >= .15, 'Gas risers of the fuel cells: free between hydrogen and oxygen, all welded, m at least 0.15', f'{o.gas_gap:.2f}'); return o
COIL = N(R=34.0, r=1.94, k=.654, TJ=.17, B=(121., 107.), t=65.)          # second coil of the ring: radius, half width of its clamps, its current against the one of the ring; energy when the ship jumps; line of 0.5 mT ahead and to the side, s of a jump: COORDINATION.md, Round 5
def mutual(a, b): t = (np.arange(4000)+.5)*2*math.pi/4000; return 2e-7*math.pi*a*b*float(np.mean(np.cos(t)/np.sqrt(a*a+b*b-2*a*b*np.cos(t))))*2*math.pi
@functools.lru_cache(None)
def amps():
    """A-turns of the ring with 0.17 TJ in both coils; wires of 0.8 and 0.5 m radius"""
    m = 4e-7*math.pi; self_ = lambda R, a: m*R*(math.log(8*R/a)-2); L = self_(J['R'], .8)+COIL.k**2*self_(COIL.R, .5)-2*COIL.k*mutual(J['R'], COIL.R); return math.sqrt(2*COIL.TJ*1e12/L)
@functools.lru_cache(None)
def field(q):
    """T at a point near the ring with 0.17 TJ in both coils, each taken as one plain wire"""
    o = np.zeros(3); t = np.linspace(0, 2*math.pi, 1441)[:-1]
    for R, I in ((J['R'], amps()), (COIL.R, -COIL.k*amps())): p = np.c_[R*np.cos(t), 0*t+J['y'], J['z']+R*np.sin(t)]; dl = np.c_[-np.sin(t), 0*t, np.cos(t)]*R*t[1]; r = np.array(q)-p; o += (1e-7*I*np.cross(dl, r)/np.linalg.norm(r, axis=1)[:, None]**3).sum(0)
    return float(np.linalg.norm(o))
# ------------------------------------------------ for the other files
def equip(): return [(f'SU-32-{i}', f'Sump with one pump, {n}', p, '1.2 x 1.2 x 1.0') for i, n, p in ((5, 'starboard, forward', 'Jump drive hall'), (6, 'port, forward', 'Jump drive hall'), (7, 'starboard', 'Energy hall'), (8, 'port', 'Energy hall'))]+[('NB-23-J', f'Rack of {calc().n2.nJ} nitrogen bottles for the leads and bars', 'Jump drive hall', '3.2 x 0.6 x 1.9'), *[(f'NB-32-{s}', f'Rack of {calc().n2.nE} nitrogen bottles for the bars, {n}', 'Energy hall', '2.0 x 0.6 x 1.9') for s, n in (('S', 'starboard'), ('P', 'port'))], *[(f'FP2-32-{s}', f'Hydrogen pump for the fuel cell, {n}', 'Propellant hall', '0.8 x 0.6 x 0.9') for s, n in (('S', 'starboard'), ('P', 'port'))], *[(f'FPO-32-{s}', f'Oxygen pump for the fuel cell, {n}', 'Oxygen, lower', '0.8 x 0.6 x 0.9') for s, n in (('S', 'starboard'), ('P', 'port'))], *[(f'PW-24-{i}', f'Product water pump with tank of 200 L, {n}', r_, '0.8 x 0.6 x 1.2') for i, n, r_ in ((1, 'starboard', '24ES07'), (2, 'port', '24EP07'))], ('PWX-24-1', 'Cooler for product water', '24EN113', '1.0 x 0.6 x 1.4'), *[(f'EVF-24-{s}', f'Evaporator for hydrogen and oxygen, {n}, under the hull', 'Outside', '1.6 x 1.2 x 1.8') for s, n in (('S', 'starboard'), ('P', 'port'))], *[(f'ET-29-{s}', f'Expansion tank of the cooling water, {n}', 'Heat exch. hall', 'dia. 1.0 x 1.8') for s, n in (('S', 'starboard'), ('P', 'port'))]]
VALVES = [(f'XV-15-{25+i}', f'Shield water of the charge, {s}, {n}, {w}', 'shield water', 500, 'motor, battery', 'shuts') for i, (s, n, w) in enumerate((s, n, w) for s in ('starboard', 'port') for n in ('suction', 'return') for w in ('on the tank', 'second'))]+[(f'XV-32-{50+i}', f'{g} to the fuel cell, {s}, {w}', l, DN_, 'nitrogen, spring', 'shuts') for i, (g, l, DN_, s, w) in enumerate((g, l, d, s, w) for g, l, d in (('Hydrogen', 'liquid hydrogen', 25), ('Oxygen', 'liquid oxygen', 25)) for s in ('starboard', 'port') for w in ('in the hall', 'outside, before the evaporator'))]+[(f'XV-24-{i+1}', f'{g} gas, fuel cell, {s}, over the floor of its room', g.lower()+' gas', d, 'spring', 'shuts') for i, (g, d, s) in enumerate((g, d, s) for g, d in (('Hydrogen', 100), ('Oxygen', 65)) for s in ('starboard', 'port'))]
# ------------------------------------------------ the four lines outside: weight, shrinking, supports
OS = N(step=8., gap=.10, plate=3., inner=(.0334, .00277), jacket=.002, spool=12., jb=24., swing=160., shrink=dict(H2=3.0, O2=2.7))          # m between supports (webs of S-160); m from the jacket to the shield; mm; outside and wall of the inner tube, wall of the jacket, m; one bellows of the inner tube in each spool of at most so many m; one in the jacket every so many m; K between the warmest and the coldest jacket, assumed; mm/m from 20 degC to the liquid, steel 1.4301
def outside():
    """straight pieces of the four lines outside: [(run, x, y, z, x, y, z, m, bore, outside, shield, kg/m, mm/m, mm, bellows inner, bellows jacket, what)]"""
    out = []; ro = 7930.
    for s, t, d, p in pipes():
        if t[:5] not in ('LF-24', 'OF-24'): continue
        g = 'H2' if t[0] == 'L' else 'O2'; b = DNS[DN()[g]]; tube = lambda D, w: math.pi*(D-w)*w*ro; kg = tube(*OS.inner)+tube(d, OS.jacket)+math.pi/4*b*b*LIQ[g][0]; r = d/2+OS.gap; sh = math.pi*r*OS.plate/1000*2700
        for a, c in zip(p[1:], p[2:]):
            L = math.dist(a, c); inside = (g == 'H2' and c[1] == a[1] == -214.) or (g == 'O2' and a[1] == c[1] == -279.) or (g == 'O2' and c[1] == -224.8); ring = [round(u, 1) for u, v in RINGS if min(a[1], c[1]) < u and v < max(a[1], c[1])]
            what = 'in the ship' if inside else 'leaves the hull at y -198.4' if g == 'H2' and a[1] == -214. else f'sleeves in {len(ring)} frames' if ring else 'along the hull' if a[1] < 296 else 'to the evaporator'
            out.append((t, *(round(v, 2) for v in (*a, *c)), round(L, 1), round(b*1000, 1), round(d*1000), 0 if inside else round(2*r*1000), round(kg+(0 if inside else sh), 1), OS.shrink[g], round(OS.shrink[g]*L), math.ceil(L/OS.spool) if L > 3 else 0, math.floor(L/OS.jb), what))
    return out
HEAD = ('run', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'length m', 'bore mm', 'outside of the jacket mm', 'width of the shield mm', 'kg per m with shield', 'shrinks mm per m', 'shrinks mm', 'bellows in the inner tube', 'bellows in the jacket', 'what; a bend with 5 diameters stands at each end')
def write_outside():
    with open(HERE+'/schedules/P_outside.csv', 'w', newline='') as f: csv.writer(f).writerows([HEAD]+outside())
def loads():
    """the ship's own net: pumps of the fuel cell lines, tank valves. The sump pumps hang on the transformer of the jump drive (side JD of set M)"""
    c = calc(); L = [(f'SU-32-{i}', f'Sump pump, {n}', '', 32, c.kw, 480, 3, 'jump drive, ready', 'JD', 'yes') for i, n in ((5, 'jump drive hall, starboard'), (6, 'jump drive hall, port'), (7, 'energy hall, starboard'), (8, 'energy hall, port'))]
    L += [(f'{t}-32-{s}', f'{g} pump of the line to fuel cell {u}, runs only with the fuel cell', '', 32, c.fc[k].motor, 480, 3, 'life safety', u, 'yes') for t, g, k in (('FP2', 'Hydrogen', 'H2'), ('FPO', 'Oxygen', 'O2')) for s, u in (('S', 'A'), ('P', 'B'))]
    return L+[(f'PW-24-{i}', f'Product water pump, fuel cell {u}, runs only with it', r_, 24, c.pw.motor, 480, 3, 'life safety', u, 'yes') for i, u, r_ in ((1, 'A', '24ES07'), (2, 'B', '24EP07'))]+[(v[0], 'Motor valve, '+v[1], '', 15, 1.1, 480, 3, 'jump drive, ready', 'JD', 'yes') for v in VALVES if v[0].startswith('XV-15')]
if __name__ == '__main__':
    o = calc(); [print(k, {a: b for a, b in vars(v).items()} if isinstance(v, N) else {a: vars(b) for a, b in v.items()} if k == 'fc' else v) for k, v in vars(o).items() if k not in 'Df']; print(DN()); [print(q) for q in loads()]
