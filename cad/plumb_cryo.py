"""Numbers and pipes of the halls V08 to V13: liquid hydrogen, liquid oxygen, shield tank, cistern. The sheets are in plumb_cryo_draw.py.
Heat and boil-off come from the mechanical set (schedules/mech_boiloff.csv), sizes from source/halls.py.   run: python plumb_cryo.py  prints the numbers"""
import csv, functools, math, os, types
import plumb_types
import numpy as np
import plumb_calc as PC, route as R, basis as B
from plumb_kit import check
import halls as HL
HERE = os.path.dirname(os.path.abspath(__file__)); N = types.SimpleNamespace
PR, OX, SH, CI, EN, PLT = HL.PROP, HL.OXY, HL.SHIELD, HL.CIST, HL.ENGINE, HL.PLANT; G9 = 9.81; SIGMA = 1.27
# ---------------------------------------------------------------- the two liquids. Tables of para-hydrogen and oxygen (NIST), kPa absolute
#   K, heat to evaporate kJ/kg, liquid kg/m3, gas kg/m3, mass through a nozzle at the speed of sound kg/s m2 (real gas, from the gas over the liquid)
SAT = dict(H2={101: (20.27, 446.1, 70.83, 1.338, 245.), 376: (25.65, 395.4, 63.43, 4.586, 867.), 401: (25.97, 390.3, 62.88, 4.892, 924.)}, O2={101: (90.19, 213.1, 1141.2, 4.466, 433.), 376: (104.92, 196.6, 1064.2, 15.041, 1534.), 401: (105.78, 195.5, 1059.5, 15.978, 1633.)})
MU = dict(H2=1.35e-5, O2=1.95e-4)                    # Pa s of the liquid at 1 atm
R_GAS = dict(He=2077., N2=296.8)                     # J/kg K
SHELL_P, SET_P, P_CAB = 300., 250., 101.3            # kPa over the hall: design of the inner shell (S-133), opening of the relief valves; pressure of the hall
OVER = dict(normal=1.10, fire=1.20)                  # the valve is fully open at this times the set pressure
KD = .975*.90                                        # flow factor of a valve with a burst disc before it
K_AIR = .026                                         # W/mK, spheres with air: the value of the mechanical set
K_H2 = .15                                           # W/mK, spheres full of hydrogen at a mean of -116 degC: gas 0.134, and a little for the spheres
K_FIRE, T_FIRE = .06, 922.                           # W/mK of spheres with air at 200 degC mean, K of the jacket in a fire (650 degC)
GAPS = dict(H2=.30, O2=.25)                          # vacuum space, from the mechanical set
API = [('D', 71), ('E', 126), ('F', 198), ('G', 325), ('H', 506), ('J', 830), ('K', 1186), ('L', 1841), ('M', 2323), ('N', 2800), ('P', 4116), ('Q', 7129), ('R', 10323), ('T', 16774)]     # mm2, letters of API 526
V_LIM = dict(H2=10., O2=6.)                          # m/s in the feed pipes, assumed
V_FILL = dict(H2=7., O2=4.)
CLOSE = 5.                                           # s, tank valves shut
# line: inner tube DN and inside mm, outside of the jacket m
LINE = dict(H2=(600, 590., 1.00), O2=(450, 440., .65), H2man=(900, 890., 1.40), H2suc=(1000, 988., 1.50), H2fill=(300, 306., .50), O2fill=(250, 255., .45), H2vent=(400, 394., .60), O2vent=(250, 255., .45))
# drums OT-32 with dished heads: t of oxygen at 95 % full (set D), inside radius and that of the jacket m, middle, half of the round part m, posts of the upper drums (set S)
EVX, EVY, ZX = 18., -393., -45.          # gas makers in the lower engine plant; height of the cross line between the two feed lines, over the middle belly tank (top z -49.5)
OPF, OPH, OPT = (25.81, 23.74, -34.48), 5.03, 11.7          # OP-32, 3D CAD set d4a922d: x of the inlet flange (z -35.20) and of the outlet flange, z of the outlet; height m; t
DRUM = N(t=1542., r=6.1, rj=6.35, y=-287.7, half=4., posts=(-291.7, -283.7), up=.45)
PGAS0, PGAS, NPSP, NPSH_CAD = 155., 255., dict(H2=9., O2=64.), 19.4          # OP-32 has an inducer on the same shaft and needs 5.7 m = 64 kPa by a rule, suction number 8; a test has to show it (3D CAD set, d4a922d). Without the inducer 19.4 m. kPa absolute over the oxygen at the start with full tanks and at the end of a tank; kPa over the vapour pressure that the pumps need (set D)
def op_lift():
    """m in plan between OP-32-1, lifted straight up to its beam, and the nearest drum end (heads 2:1)"""
    D = [(14.5*(i-2), OX['low'][0]+7.6) for i in range(5)]+[(14.5*(i-6.5), OX['low'][0]+18.6) for i in range(4, 9)]; o = 9.
    for hx, hy, z0, z1 in ((.72, .72, .3, 1.), (.48, .48, 1.58, 2.06), (.3, .74, 3.78, 4.68), (.5, .5, 3.48, 5.33), (.3, .3, 5.33, 6.83)):          # foot plate, pump, terminal box, motor, hook with hoist: lifted by 0.3 m
        for z in np.arange(OX['low'][0]+z0, OX['low'][0]+z1+.05, .1):
            for x in np.arange(OPX[0]-hx, OPX[0]+hx+.05, .1):
                for a, b in D:
                    r = math.hypot(x-a, z-b)/DRUM.rj
                    if r < 1: o = min(o, DRUM.y-DRUM.half-DRUM.rj/2*math.sqrt(1-r*r)-(OPX[1]+hy))
    return o
def boil(liquid): return next(float(r['boil-off kg/day']) for r in csv.DictReader(open(f'{HERE}/schedules/mech_boiloff.csv')) if r['tank'] == f'All {liquid} tanks')          # the total of set M
def tanks():
    """tanks with the numbers of the mechanical set"""
    f = f'{HERE}/schedules/mech_boiloff.csv'; Q = [r for r in csv.DictReader(open(f)) if r['hall']]; o = []; n = {'H2': 0, 'V12': 0, 'V13': 0}
    for r in Q:
        g = 'H2' if r['liquid'] == 'hydrogen' else 'O2'; k = 'H2' if g == 'H2' else r['hall'][:3]; n[k] += 1; i = n[k]; dk = {'H2': 32, 'V12': 21, 'V13': 32}[k]; F = lambda c: float(r[c])
        o.append(N(gas=g, name=r['tank'], hall=r['hall'][:3], tag=f"{'HT' if g == 'H2' else 'OT'}-{dk}-{i}", i=i, A=F('area m2'), V=min(F('volume inside m3'), DRUM.t/1.1412/.95) if k == 'V13' else F('volume inside m3'), full=not r['note'].startswith('empty'), kgd=F('boil-off kg/day'), hold=F('days closed, no cooling'), p_hold=F('pressure then kPa absolute'), q_vac=F('vacuum lost: heat kW')))
    return o
def orifice(a): return next(((l, v) for l, v in API if v >= a), None)
def relief(t):
    """working of the relief valve of one tank: [(case, heat kW, kg/s, mm2)] and the size"""
    g, s, gap = t.gas, SAT[t.gas], GAPS[t.gas]; a, b = s[376], s[401]; L = []
    add = lambda c, q, w, p: L.append((c, q, w, w/(KD*p[4])*1e6))
    add('Cooling off, vacuum good', t.kgd*s[101][1]/86400, t.kgd*s[101][1]/86400/a[1], a)
    add('Vacuum lost, air in the jacket', t.q_vac, t.q_vac/a[1], a)
    if g == 'H2': q = t.q_vac*K_H2/K_AIR; add('Vacuum lost, hydrogen in the jacket', q, q/a[1], a)
    d, di = LINE[g+'fill'][1]/1000, None; vol = math.pi/4*d*d*V_FILL[g]; add('Filling at full flow, gas pushed out', 0., vol*a[3], a)
    q = t.A*K_FIRE/gap*(T_FIRE-b[0])/1000; add('Fire all round, spheres stay in place', q, q/b[1], b)
    w = max(L, key=lambda r: r[3]); bare = 43.2*t.A**.82; return N(cases=L, worst=w, orf=orifice(w[3]), bare=bare, bare_w=bare/b[1], bare_a=bare/b[1]/(KD*b[4])*1e6)
def loss(gas, m, d, L, K):
    """kPa lost by the liquid: friction and fittings"""
    rho = SAT[gas][101][2]; a = math.pi/4*d*d; v = m/rho/a; Re = rho*v*d/MU[gas]; f = (-1.8*math.log10((5e-5/d/3.7)**1.11+6.9/Re))**-2; return (f*L/d+K)*rho*v*v/2000, v
# ---------------------------------------------------------------- pipes in 3D, starboard first; the ways are free in the routes of all sets
ZH, ZV = -29.5, 34.6; XH, XV_ = 43.2, 42.9; YAFT, XO, ZO = -300., 21., -34.            # manifold and vent header of the 3D model; riser of the oxygen at the engine plants
XA_, ZA_, XE, XHE, YEH = 39., -34.5, 19.5, 40.5, -390.5          # ways that keep clear of the webs of S-155 and S-157, every 3.0 m: hydrogen from the reactor side aft through the lower plant; risers of both liquids into the engine halls: x, y
T35 = 189., 398.          # K in the space under the cistern: -84 degC on normal days, about 125 degC at worst after a dump (set M)
FLOOR35 = .2          # m the floor of the cistern lies higher than in the 3D model: 100 mm magnesia on 300 mm insulating brick, decided
XOB, ZOB, YOF, YOA = 79., -30., -298.4, -385.          # way of the hydrogen outboard under the heat exchanger halls, away from the drains of hot lead (M-267), through SW4 and LW6 between two webs: x, height, y where it goes out in the propellant hall, y where it drops
XL, ZL, YL, YLD = 13., -52., -391., -297.6                                          # oxygen way under the cistern: x, height, y where it climbs, y of the drain at its low point
CELLS = dict(A1=(18.15, -351.30, 24.30, -336.70), A2=(-7.30, -325.85, 7.30, -319.70), B1=(-24.30, -351.30, -18.15, -336.70), B2=(-7.30, -368.30, 7.30, -362.15)); CELL_Z = (-32., -25.75)          # generator cells in the reactor hall, cad/equipment/generator_cell_place.csv of the 3D CAD set, commit edf864f
NA_WAY = (35.5, -386., -26., 61.); XDM, XSO = 6.6, 26.                              # sodium pipes behind the shield tank: x, y, heights (set M); x of the common drain and of the overflow, clear of them
# spill of one tank in an oxygen room. From set M (M-233, mech_prop.spills): gas kg/s in the first minutes, m2 of relief for it at the wall of the room, kPa over the ship at which it opens, K of the gas
ZO21, YO21 = 9.0, -279.11          # axis of the header of the balls: 2 m under its place in the 3D model, so that it passes under the landing of the door to stairs P (A-297); between the basin edge round the wall posts (-278.65) and the legs of the balls (-279.57), so it has the jacket of the feed line, not 0.90 m
XB, ZB = (42., 47.5), -45.          # m, places of the outlets in the belly: two rows, clear of the three reserve tanks in the belly (to x 37.5) and 5 m from one another; height where the pipes step out to them
FILL = (30., -268., -53.4)          # coupling of the oxygen fill in the belly, ahead of the three belly tanks (they end at y -278)
# three reserve tanks under the belly, x 0 and +-26, y -431 to -278, z -61, radius 11.5: empty, blind flanges, open to space through a filter (Captain, 31 December); no line of this set goes to them
SPILL = N(gas=233., area=.75, over=5., T=120., foam=.20, basin=dict(up=1.5, lo=1.2)); XO_ = 38.3; YR = dict(up=-282.5, lo=-288.5); YD = dict(up=-285.2, lo=-292.); BELLY = -55.6; DUMP_V = 4.; ID = {700: .695, 800: .797, 900: .898}
RTAG = dict(up=('RV-21-1', 'RV-21-2'), lo=('RV-32-1', 'RV-32-2')); RSH = dict(up=('XV-21-7', 'XV-21-8'), lo=('XV-32-46', 'XV-32-47')); DTAG = dict(up=('XV-21-5', 'XV-21-6'), lo=('XV-32-44', 'XV-32-45'))          # relief valves and the valves that shut behind them, starboard and port; the two valves of a dump line, at the basin and at the hull
def flux(K, p, T, g=1.4, R_=259.8):
    """kg/s m2 of oxygen gas from a room at p kPa through a pipe with the resistance K into space (friction and speed of sound at the end)"""
    F = lambda M: (1-M*M)/(g*M*M)+(g+1)/(2*g)*math.log((g+1)*M*M/(2+(g-1)*M*M)); a, b = 1e-3, .9999
    for _ in range(60): m = (a+b)/2; a, b = (m, b) if F(m) > K else (a, m)
    return p*1000*math.sqrt(g/R_/T)*a*(1+(g-1)/2*a*a)**(-(g+1)/2/(g-1))
@functools.lru_cache(None)
def relief_room():
    """{room: DN of its two relief pipes, kg/s they pass}. M gives the opening at the wall; the pipe to the belly takes a part of the pressure, so it is larger"""
    o = {}
    for k, top in (('up', OX['up'][0]+6.), ('lo', OX['low'][0]+6.)):
        L = top-BELLY+XB[0]-XO_; q = lambda dn: flux(1/.75**2-1+.6+.012*L/ID[dn], P_CAB+SPILL.over, SPILL.T)*math.pi/2*ID[dn]**2
        dn = next(d for d in ID if q(d) >= SPILL.gas); o[k] = N(top=top, L=L, dn=dn, q=q(dn), q700=q(700), od=round(ID[dn]+.21, 2))
    return o
def dump():
    """{room: emptying of its basin}: flow by the weight of the liquid only, because a liquid at its boiling point is not pushed by the pressure of its own gas"""
    o = {}; rho = SAT['O2'][101][2]; d = .389; a = math.pi/4*d*d          # DN 400
    for k, fl, tk in (('up', OX['up'][0], 'V12'), ('lo', OX['low'][0], 'V13')):
        V = max(t.V for t in tanks() if t.hall == tk)*.95; zin = fl-1.6; h = zin-BELLY; q = a*DUMP_V; dp, v = loss('O2', q*rho, d, h+4.+XB[1]-XO_, 4.6); left = rho*G9*h/1000-dp; ve = math.sqrt(2*left*1000/rho); nz = math.sqrt(q/.95/ve*4/math.pi)*1000; need = (v*v/19.62)*2.; under = fl+SPILL.foam-zin
        o[k] = N(V=V, t=V*rho/1000, h=h, q=q, m=q*rho, v=v, mins=V/q/60, nozzle=nz, ve=ve, push=q*rho*ve/1000, kpa=rho*G9*h/1000, need=need, under=under)
        check(under >= need, f'Dump line, {"upper" if k == "up" else "lower"} oxygen room: depth of the inlet, no boiling, m', f'{need:.1f} of {under:.1f}'); check(V/q/60 <= 120, f'Dump line, {"upper" if k == "up" else "lower"} oxygen room: basin empty in at most 120 min', round(V/q/60))
    return o
def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
OPX, SMALL = (24.6, -295.2), 95.          # place of the oxygen feed pumps, lying along x in the feed line; kg/s of the pumps of the two smallest hydrogen tanks, for which only a smaller machine has room (set D)
def gas_runs():
    """warm oxygen from the gas makers EV-35-1 and -2 in the lower engine plant to the top of every oxygen tank: keeps the pressure up while they empty"""
    z, y, d = OX['low'][1]-3.4, -296.25, .219; o = [('oxygen gas', 'GO-32 header', d, [(-29., y, z), (29., y, z)])]
    for k, s in ((1, 'S'), (-1, 'P')): o.append(('oxygen gas', f'GO-35-{s} from the gas maker', d, [(k*EVX, EVY+1.1, -36.6), (k*EVX, -390.3, -36.6), (k*14.2, -390.3, -36.6), (k*14.2, -390.3, ZL), (k*14.2, -293.6, ZL), (k*14.2, -293.6, z), (k*14.2, y, z)])); o.append(('liquid oxygen', f'LO-35-{s} to the gas maker', .20, [(k*XO, YL, ZO), (k*XO, EVY-1.4, ZO), (k*EVX, EVY-1.4, ZO), (k*EVX, EVY-1.4, -37.6)]))
    o.append(('liquid oxygen', 'LO-36 cross line', LINE['O2'][2], [(-XL, OPX[1], ZX), (XL, OPX[1], ZX)]))
    for i in range(9):
        x, zt = (14.5*(i-2) if i < 5 else 14.5*(i-6.5)), OX['low'][0]+(7.6 if i < 5 else 18.6)+DRUM.r; o.append(('oxygen gas', f'GO-32 to OT-32-{i+1}', .089, [(x, y, z), (x, -286.4, z), (x, -286.4, zt)]))
    zu = OX['up'][0]+21.9; o.append(('oxygen gas', 'GO-21 header', d, [(13., y, z), (13., y, zu), (13., -289.9, zu), (-26., -289.9, zu)])); o.append(('oxygen gas', 'GO-21 header', d, [(13., -289.9, zu), (26., -289.9, zu)])); return o+[('oxygen gas', f'GO-21 to OT-21-{i+1}', .168, [(x, -289.9, zu), (x, -289.9, OX['up'][0]+21.)]) for i, x in enumerate((-26., 0., 26.))]
def runs():
    """[(system, tag, outside m, points)]"""
    o = []; j = lambda k: LINE[k][2]; F, C = OX['low'][0], OX['up'][0]
    for sg, S in ((1, 'S'), (-1, 'P')):
        for i, (x, y, r, t) in enumerate(PR['tanks']):
            zb, zt = -t-r*.5-.7, t+r*.5+.5; T = f"HT-32-{i+1+3*(sg < 0)}"
            o += [('liquid hydrogen', f'{T} outlet', j('H2suc'), [(sg*x, y, zb), (sg*x, y, PR['floor']+(1.5 if i < 2 else 1.05))]), ('liquid hydrogen', f'{T} to pump', 1. if i < 2 else .95, [(sg*(x-.6), y, PR['floor']+(1.5 if i < 2 else 1.05)), (sg*(50.74 if i < 2 else 48.57), y, PR['floor']+(1.5 if i < 2 else 1.05))]), ('liquid hydrogen', f'{T} pump to manifold', .9 if i < 2 else .6, [(sg*(46.62 if i < 2 else 45.684), y, PR['floor']+(.45 if i < 2 else .315)), (sg*(45.7 if i < 2 else 44.9), y, PR['floor']+(.45 if i < 2 else .315)), (sg*(45.7 if i < 2 else 44.9), y, ZH), (sg*XH, y, ZH)]), ('hydrogen vent', f'{T} vent', .8, [(sg*x, y, zt), (sg*x, y, ZV), (sg*XV_, y, ZV)])]
        o += [('liquid hydrogen', f'LH-32-{S} manifold', j('H2man'), [(sg*XH, PR['y1'], ZH), (sg*XH, YAFT, ZH)]), ('hydrogen vent', f'HV-15-{S} header', .8, [(sg*XV_, PR['y1'], ZV), (sg*XV_, YAFT+.8, ZV)]),
              ('liquid hydrogen', f'LH-31-{S} to the engines', j('H2'), [(sg*XH, YOF, ZH), (sg*XOB, YOF, ZH), (sg*XOB, YOF, ZOB), (sg*XOB, YOA, ZOB), (sg*XOB, YOA, ZA_), (sg*XOB, YEH, ZA_), (sg*XA_, YEH, ZA_)]), ('liquid hydrogen', f'LH-31-{S} engine hall', j('H2'), [(sg*XHE, YEH, ZA_), (sg*XHE, YEH, -26.)]),
              ('hydrogen vent', f'HV-15-{S} overboard', j('H2vent'), [(sg*XV_, YAFT+.8, ZV), (sg*83.6, YAFT+.8, ZV)]), ('liquid hydrogen', f'LF-32-{S} fill', j('H2fill'), [(sg*XH, YAFT+.7, ZH), (sg*XH, YAFT+.7, -32.4), (sg*87.4, YAFT+.7, -32.4)]),
              ('liquid oxygen', f'LO-31-{S} to the pump', j('O2'), [(sg*37., -279., -35.2), (sg*37., OPX[1], -35.2), (sg*OPF[0], OPX[1], -35.2)]), ('liquid oxygen', f'LO-31-{S} to the engines', j('O2'), [(sg*OPF[1], OPX[1], OPF[2]), (sg*XL, OPX[1], OPF[2]), (sg*XL, OPX[1], ZL), (sg*XL, YL, ZL), (sg*XL, YL, ZO), (sg*XO, YL, ZO)]), ('oxygen dump', f'LD-31-{S} low point drain', .168, [(sg*XL, YLD, ZL-.30), (sg*XL, YLD, ZL-.45), (sg*XL, FILL[1], ZL-1.2), (sg*XL, FILL[1], -54.4)]), ('liquid oxygen', f'LO-31-{S} engine hall', j('O2'), [(sg*XO, YL, ZO), (sg*XE, YL, ZO), (sg*XE, YL, -26.)])]
    o += [('liquid hydrogen', 'LH-15-P upper plant', j('H2'), [(-XHE, YEH, -26.), (-XHE, YEH, 33.)]), ('liquid oxygen', 'LO-15-S upper plant', j('O2'), [(XE, YL, -26.), (XE, YL, 33.)])]
    for i, x in enumerate((-26., 0., 26.)): o += [('liquid oxygen', f'OT-21-{i+1} outlet', .8, [(x, -288.6, C+4.2), (x, -288.6, C+1.1), (x, YO21, C+1.1), (x, YO21, ZO21)]), ('oxygen vent', f'OT-21-{i+1} vent', .6, [(x, -288.6, C+20.9), (x, -288.6, 34.1), (x, OX['y0']+.6, 34.1)])]
    for i in range(9):
        x, z = ((14.5*(i-2), F+7.6) if i < 5 else (14.5*(i-6.5), F+18.6)); o += [('oxygen vent', f'OT-32-{i+1} vent', .56, [(x, -284.6, z+DRUM.r), (x, -284.6, z+DRUM.rj+DRUM.up), (x, -279.5, z+DRUM.rj+DRUM.up), (x, -279.5, OX['low'][1]-1.8)])]
        if i < 5: o.append(('liquid oxygen', f'OT-32-{i+1} outlet', .45, [(x, -284.6, z-DRUM.r), (x, -284.6, -35.1), (x, -279., -35.1), (x, -279., -35.2)]))
        else: o.append(('liquid oxygen', f'OT-32-{i+1} outlet', .45, [(x, -285.6, z-DRUM.r), (x, -285.6, z-DRUM.rj-.70), (x+(1.1 if (x > 0) == (abs(x) > 8.) else -1.1), -285.6, z-DRUM.rj-.70), (x+(1.1 if (x > 0) == (abs(x) > 8.) else -1.1), -278.6, z-DRUM.rj-.70), (x+(1.1 if (x > 0) == (abs(x) > 8.) else -1.1), -278.6, -35.2)]))
    o += [('liquid oxygen', 'LO-21 header', j('O2'), [(-38.4, YO21, ZO21), (38.4, YO21, ZO21)]), ('liquid oxygen', 'LO-21 to the lower room', j('O2'), [(38., YO21, ZO21), (38., OX['y1']-.5, ZO21), (38., OX['y1']-.5, -35.2), (38., -279., -35.2)]), ('liquid oxygen', 'LO-32 header', j('O2'), [(-37., -279., -35.2), (38., -279., -35.2)]),
          ('oxygen vent', 'OV-16 header', .7, [(-OX['hx'], OX['y0']+.6, 34.1), (OX['hx'], OX['y0']+.6, 34.1)]), ('oxygen vent', 'OV-25 header', .8, [(-OX['hx'], -279.5, OX['low'][1]-1.8), (OX['hx'], -279.5, OX['low'][1]-1.8)]), ('oxygen vent', 'OV-32 overboard', j('O2vent'), [(-36.9, OX['y0']+.6, 34.1), (-36.9, OX['y0']+.6, ZB), (-XB[0], OX['y0']+.6, ZB), (-XB[0], OX['y0']+.6, -58.8)]), ('oxygen vent', 'OV-25 joint', j('O2vent'), [(-36.9, -279.5, -5.8), (-36.9, OX['y0']+.6, -5.8)]),
          ('liquid oxygen', 'OF-32 fill', j('O2fill'), [(30., -279., -35.2), (30., -279., ZB), FILL[:2]+(ZB,), FILL])]
    for k, n, fl in (('up', 21, C), ('lo', 32, F)):
        r = relief_room()[k]; o += [('oxygen vent', f'OR-{n}-{S} room relief', r.od, [(sg*XO_, YR[k], r.top), (sg*XO_, YR[k], ZB), (sg*XB[0], YR[k], ZB), (sg*XB[0], YR[k], BELLY)]) for sg, S in ((1, 'S'), (-1, 'P'))]
        o += [('oxygen dump', f'OD-{n} dump line', j('O2'), [(-XO_+.9, YD[k], fl-.8), (-XO_+.9, YD[k], fl-1.6), (-XO_, YD[k], fl-1.6), (-XO_, YD[k], ZB), (-XB[1], YD[k], ZB), (-XB[1], YD[k], BELLY)])]
    o += gas_runs(); import plumb_tank as TK_, plumb_rcl as RC_; o += TK_.runs()+RC_.runs()+__import__('plumb_evap').runs()          # shield tank in two halves
    o += [('cistern drain', 'SU-35-2 suction', .114, [(40., CI['y0']+1.2, -49.2), (40., CI['y0']+1.2, -47.2), (40., CI['wall']-1.6, -47.2)])]
    # common drain of tunnel and cistern: up in the space between the walls y -384 and -388, over the shield tank, to the filters in 06RC19. Its top is 15.8 m over the water of the tank: no siphon
    YV, ZD, XD = SH['y0']-2., 34.2, 4.915; o += [('cistern drain', 'SU-35-2 to common drain', .089, [(38., CI['wall']-1.6, -46.4), (XDM, CI['wall']-1.6, -46.4), (XDM, YV, -46.4), (XDM, YV, ZD)]), ('cistern drain', 'SU-15-3 to common drain', .114, [(19.2, SH['wall']-1.4, 33.), (19.2, SH['wall']-1.4, ZD), (5.5, SH['wall']-1.4, ZD), (5.5, YV, ZD)]), ('cistern drain', 'DM-15 common drain', .114, [(XDM, YV, ZD), (XD, YV, ZD), (XD, YV, 57.6), (XD, -372., 57.6), (XD, -372., 70.6)])]
    return o
def empty_o2():
    """emptying of a line LO-31 to space over its low point: m3, t, minutes with the vapour pressure of the liquid (101 kPa) over it; relief: kg/s of gas if the vacuum of the jacket is lost, kg/s of a valve DN 40"""
    L = sum(plen(p) for s, t, d, p in runs() if t in ('LO-31-S to the engines', 'LO-31-S engine hall')); Ld = sum(plen(p) for s, t, d, p in runs() if t == 'LD-31-S low point drain'); d = .0779; f = .018*Ld/d+3.; v = math.sqrt(2*101325/1141./f); V = L*math.pi/4*(LINE['O2'][1]/1000)**2; t = V/(math.pi/4*d*d*v)/60
    A = math.pi*.65*96.; heat = 10.*(T35[1]-90.)*A; good = 5.*(T35[1]/293.)**4*A; P = 1.1*1600e3; g = P*math.sqrt(1.4/(259.8*130.))*(2/2.4)**3; return types.SimpleNamespace(L=L, V=V, m=V*1.141, t=t, t2=2*t, w=heat/213e3, good=good/213e3*3600, cap=.7*math.pi/4*.0409**2*g, move=16e-6*96*(T35[1]-T35[0])*1000)
@functools.lru_cache(None)
def calc():
    T = tanks(); o = N(T=T, R={t.tag: relief(t) for t in T}); U = runs(); L = lambda *w: sum(plen(p) for s, t, d, p in U if t.startswith(w))
    o.m = {g: sum(t.V*SAT[g][101][2]*.95/1000 for t in T if t.gas == g and t.full) for g in ('H2', 'O2')}; o.kept = sum(t.V*SAT['O2'][101][2]*.95/1000 for t in T if t.tag in ('OT-32-1', 'OT-32-5'))          # life drums, locked away from the rear engines
    # feed: what the pipe takes
    o.feed = {}
    for g, name, dst in (('H2', 'LH-31-S', ((XA_, YEH, ZA_),)), ('O2', 'LO-31-S', ())):
        d = LINE[g][1]/1000; a = math.pi/4*d*d; Ls = L(name)+(plen([(0, PR['y1'], 0), (0, YAFT, 0)]) if g == 'H2' else 38.); rows = []
        for v in (2., 5., V_LIM[g]): m = SAT[g][101][2]*a*v; dp, _ = loss(g, m, d, Ls, 8.); rows.append((v, m, dp))
        m = rows[-1][1]; o.feed[g] = N(d=d, L=Ls, rows=rows, m=m, both=2*m, hours=(o.m[g]-(o.kept if g == 'O2' else 0.))*1000/(2*m)/3600, dp=rows[-1][2], hammer=SAT[g][101][2]*Ls*V_LIM[g]/CLOSE/1000)
    up = 33.-(PR['floor']+1.5); F = o.feed; F['H2'].head = SAT['H2'][101][2]*G9*up/1000; F['O2'].head = SAT['O2'][101][2]*G9*(33.+35.2)/1000
    for g, eff in (('H2', .7), ('O2', .7)): f = F[g]; f.pump = f.dp+f.head+100.; f.kw = f.m/SAT[g][101][2]*f.pump/eff
    d = LINE['H2suc'][1]/1000; big = PR['tanks'][0]; h = (-big[3]-big[2]/2-.7)-(PR['floor']+1.5); o.suc = N(h=h, p=SAT['H2'][101][2]*G9*h/1000, dp=loss('H2', F['H2'].m, d, h+10., 2.5)[0]); m = F['H2'].m
    while m > 1 and loss('H2', m, d, h+10., 2.5)[0] > o.suc.p: m *= .98
    o.suc.m = m; o.drive = drive(o)
    o.fill = {g: N(m=SAT[g][101][2]*math.pi/4*(LINE[g+'fill'][1]/1000)**2*V_FILL[g]) for g in ('H2', 'O2')}; o.fill['H2'].h = max(sum(t.V*70.83*.95 for t in T if t.gas == 'H2' and t.hall == h and t.full) for h in ('V10', 'V11'))/o.fill['H2'].m/3600; o.fill['O2'].h = o.m['O2']*1000/o.fill['O2'].m/3600
    # low point of the oxygen line under the cistern: its own weight drives it out through DN 80
    dl = N(L=L('LO-31-S'), V=math.pi/4*(LINE['O2'][1]/1000)**2*L('LO-31-S'), h=ZO-ZL, d=.0779); dl.p = SAT['O2'][101][2]*G9*dl.h/1000; dl.v = .5*math.sqrt(2*G9*dl.h/2); dl.mins = dl.V/(math.pi/4*dl.d**2*dl.v)/60; o.low = dl
    # purge
    v = lambda k, l: math.pi/4*(LINE[k][1]/1000)**2*l; o.vol = dict(H2=v('H2man', L('LH-32-S'))+v('H2', L('LH-31-S', 'LH-15', 'LH-35'))+v('H2fill', L('LF-32-S')), O2=v('O2', L('LO-31-S', 'LO-15', 'LO-35', 'LO-32 h', 'LO-21 to'))+v('O2fill', L('OF')))
    o.inv = {g: o.vol[g]*SAT[g][101][2] for g in o.vol}; o.cyc = math.ceil(math.log(1e-3)/math.log(5/110.)); o.purge = {g: N(gas=k, m3=o.vol[g]*o.cyc*110/101.3, kg=o.vol[g]*o.cyc*110e3/R_GAS[k]/293) for g, k in (('H2', 'He'), ('O2', 'N2'))}
    for p in o.purge.values(): p.n = math.ceil(p.kg/(.05*200e5/R_GAS[p.gas]/293*.9))
    e = next(t for t in T if not t.full); o.empty = N(t=e, kg=e.V*o.cyc*110e3/R_GAS['He']/293, air=e.V*1.2)
    o.empty.pull = e.V/(.00515*343*.58)/3600*math.log(101.3/5)           # hours to let the air of the tank out through DN 80
    # gas over the oxygen while it is fed
    V = o.feed['O2'].both/SAT['O2'][101][2]; g_ = o.drive['O2']; p_ = PGAS; w = V*p_*1000/259.8/g_.T2; ln = 300e3/259.8/g_.T2; o.gas = N(p=p_, V=V, kg=w, heat=w/2*(SAT['O2'][101][1]+.92*(g_.T2-SAT['O2'][101][0]))/1000, v=w/ln/(math.pi/4*.2073**2), have=(p_-P_CAB), p0=PGAS0, need=NPSP['O2'], relief=SET_P+P_CAB, all=o.m['O2']*1000/1141.2*p_*1000/259.8/g_.T2/1000, small=SMALL, small_h=465e3/SMALL/3600)
    q_, d_ = o.feed['O2'].m, LINE['O2'][1]/1000; dv = LINE['O2fill'][1]/1000; l1, v1 = loss('O2', q_, d_, 38./3+16.2+12.4, 1.2); l2, v2 = loss('O2', 2*q_/7, dv, 6., 2.1); hz = (OX['low'][0]+7.6-DRUM.r+35.2)*1141.2*9.81/1000; full = OX['low'][0]+7.6+DRUM.r; o.npsh = N(l1=l1, l2=l2, h=hz, have=o.gas.have+hz-l1-l2, need=NPSP['O2'], start=PGAS0-P_CAB+hz+2*DRUM.r*.9*1141.2*9.81/1000-l1-l2, m155=math.sqrt(max(0., PGAS0-P_CAB+hz-NPSP['O2'])/(l1+l2)))
    check(min(o.npsh.have, o.npsh.start) >= NPSP['O2'], 'Oxygen feed pumps at full flow, kPa over the vapour pressure behind bends and valves, full tank and last of the tank, needed '+f"{NPSP['O2']:.0f}", f'{o.npsh.start:.0f}, {o.npsh.have:.0f}')
    check(op_lift() >= .4, 'Oxygen feed pumps: room beside the drums when the whole pump of 5.03 m is lifted, m at least 0.4', round(op_lift(), 2))
    check(P_CAB+NPSP['O2'] < p_ < .8*o.gas.relief, 'Oxygen tanks: gas for feeding, kPa absolute, over what the pump needs and under 80 % of the relief valves', f'{P_CAB+NPSP["O2"]:.0f} < {p_:.0f} < {.8*o.gas.relief:.0f}')
    # vents
    o.vent = {}
    for g in ('H2', 'O2'):
        W = max(o.R[t.tag].worst[2] for t in T if t.gas == g); s = SAT[g][401]; d = LINE[g+'vent'][1]/1000; a = math.pi/4*d*d; o.vent[g] = N(W=W, p=W/a/s[4]*401, push=SIGMA*401.3e3/s[4]*W/1000, cap=a*s[4]*.5, a=a)          # pressure at the open end for this flow; cap: flow at half the tank pressure
        o.vent[g].bare = max(o.R[t.tag].bare_w for t in T if t.gas == g)
    o.far = math.dist((83.6, YAFT+.8, ZV), (-XB[0], OX['y0']+.6, -58.8)); o.far_fill = math.dist((87.4, YAFT+.7, -32.4), FILL)
    # spill of oxygen
    a_up, a_lo = 2*OX['hx']*(OX['y1']-OX['y0']), 2*OX['hx']*(OX['y1']-OX['y0']); ball, drum = max(t.V for t in T if t.hall == 'V12')*.95, max(t.V for t in T if t.hall == 'V13')*.95; o.spill = N(ball=ball, drum=drum, up=ball/a_up, lo=drum/a_lo, all=9*drum/a_lo, p=drum/a_lo*1141*G9/1000)
    S_ = SPILL; o.rr, o.dump = relief_room(), dump(); [check(r.q >= S_.gas, f'Oxygen room, {n}: two relief pipes DN {r.dn}, kg/s, at least 233', round(r.q)) for r, n in ((o.rr['up'], 'upper'), (o.rr['lo'], 'lower'))]; check(o.spill.up < S_.basin['up'] and o.spill.lo < S_.basin['lo'], 'Oxygen rooms: the basin holds one whole tank, m deep', f"{o.spill.up:.2f} of {S_.basin['up']}, {o.spill.lo:.2f} of {S_.basin['lo']}")
    out = [(e*XB[0], y, BELLY) for e in (1, -1) for y in YR.values()]+[(-XB[1], y, BELLY) for y in YD.values()]; hz = [(e*83.6, YAFT+.8, ZV) for e in (1, -1)]+[(e*87.4, YAFT+.7, -32.4) for e in (1, -1)]; o.out_h = min(math.dist(p, q) for p in out for q in hz); o.out_o = min(math.dist(p, FILL) for p in out); check(o.out_h > 40 and o.out_o > 15, 'Oxygen room outlets: m to hydrogen, to oxygen coupling', f'{o.out_h:.0f}, {o.out_o:.0f}'); o.rr1 = (P_CAB+S_.over)*S_.gas/(o.rr['up'].q/2)-P_CAB
    o.shield = shield(); o.cist = cistern(o); drains(o); rules(o); return o
T_EV = 275.          # K of the gas from the gas makers
DRIVE = dict(p=4000., T=300., eff=.6, back=400., gas=100., v=dict(H2=60., O2=30.)); CHILL = (.01, 60.)          # assumed: gas from the cooling jacket of the engine kPa and K, turbine, kPa behind the hydrogen turbine, K of the gas over the hydrogen, speed in the pipe; chill-down: part of the flow, kPa
def drive(o):
    """turbines of the feed pumps: gas kg/s, pipe mm, and the small electric pump that cools and starts them"""
    d = {}
    for g, cp, R_ in (('H2', 14.3, 4124.), ('O2', .918, 259.8)):
        f, D = o.feed[g], DRIVE; back = D['back'] if g == 'H2' else f.pump+200.; w = cp*D['T']*(1-(back/D['p'])**(2/7))*D['eff']; m = f.kw/w; rho = D['p']*1000/R_/D['T']; dn = math.sqrt(m/rho/D['v'][g]*4/math.pi); d[g] = N(m=m, w=w, back=back, d=dn*1000, dn=next(k for k in (50, 80, 100, 150, 200) if k >= dn*1000), part=m/f.m, T2=D['T']-w/cp, chill=CHILL[0]*f.m, kw=CHILL[0]*f.m/SAT[g][101][2]*CHILL[1]/.5)
    d['H2'].takes = o.feed['H2'].m/SAT['H2'][101][2]*150e3/4124/DRIVE['gas']; q = d['O2']; d['O2'] = N(T2=T_EV, chill=q.chill, kw=q.kw); return d          # oxygen pumps: electric motors, plumb_rear.calc().el; no gas
def water_loss(q, d, L):
    """m of water lost in a pipe: q L/s, d inside m, L m with fittings"""
    v = q/1000/(math.pi/4*d*d); Re = v*d/1.0e-6; f = (-1.8*math.log10((5e-5/d/3.7)**1.11+6.9/Re))**-2; return f*L/d*v*v/19.62
def drains(o):
    """lift of the two sump pumps through the common drain to the filters in 06RC19"""
    U = {t: p for s, t, d, p in runs()}; top = 71.4; Lm = plen(U['DM-15 common drain']); a = U['SU-35-2 to common drain']; b = U['SU-15-3 to common drain']; qc, qs = o.cist.pump, o.shield.pump; i80, i100 = .0779, .1023
    hc = top+49.2+water_loss(qc, i80, plen(a)*1.15)+water_loss(qc, i100, Lm*1.15)+3.; hs = top-32.+water_loss(qs, i100, (plen(b)+Lm)*1.15)+3.; P = lambda q, h: q*G9*h/1000/.5
    o.cist.head, o.shield.lift = hc, hs; o.cist.kw, o.shield.kwp = P(qc, hc), P(qs, hs); o.drain = N(L=Lm+plen(a)+plen(b), top=70.6, siphon=70.6-o.shield.wl, vc=qc/1000/(math.pi/4*i100**2), vs=qs/1000/(math.pi/4*i100**2))
    check(o.drain.siphon > 10.4, 'Common drain: height that stops a siphon, m, over 10.4', round(o.drain.siphon, 1)); check(.6 <= o.drain.vc and o.drain.vs <= 2.5, 'Common drain: speed of the water 0.6 to 2.5 m/s', f'{o.drain.vc:.1f} and {o.drain.vs:.1f}')
def shield():
    a = 2*SH['hx']*(SH['y1']-SH['y0']); wl = SH['z1']-1.2; V = a*(wl-SH['z0']); s = N(a=a, wl=wl, V=V); s.mm = a/1000
    d = .387; ar = math.pi/4*d*d; s.q_fill = ar*3.; s.days = V/s.q_fill/86400; s.q_dr = ar*4.; s.days_dr = V/s.q_dr/86400
    s.turn = 60.; n, dia, v = 2, 2.8, 10.; fa = math.pi/4*dia*dia; s.fil = (n, dia, v, fa); s.q = n*fa*v; s.turn = V/s.q/24; s.wash = fa*40/6; s.make = 3*s.wash/28; s.kw = s.q/3600*320/.6; s.dp = 320.; s.speed = s.q/3600/(math.pi/4*.1631**2)
    s.swell = V*2.1e-4*10; s.swell_mm = s.swell/a*1000; s.stop = s.q_fill*30
    x, G_ = SH['x'], SH['deck']; dy, dr = SH['dome']; r = 2.25; h1 = G_+1.; tube = math.pi*r*r-(r*r*math.acos(1/r)-math.sqrt(r*r-1)); l1, l2 = (dy-dr*.94)-SH['y0'], (SH['y1']-8)-(dy+dr*.94); end = 9.2*8*3.9; s.vol = tube*(l1+l2)+2/3*math.pi*dr**3+end; s.floor = 2*2.02*(l1+l2)+math.pi*dr*dr+9.2*8; s.walk = SH['y1']-8-SH['y0']
    pane = (math.pi+2*math.asin(1/r))*r/14*3.; s.pane = pane; s.head = wl-G_; s.q_pane = .6*pane*math.sqrt(2*G9*(wl-h1)); s.t1 = s.floor*1./s.q_pane; s.t_full = s.vol/s.q_pane; s.t_walk = s.walk/1.2; s.p = s.head*G9; s.door = 1.92*2.6*(s.head-1.3)*G9
    s.pump = 10.; s.hole = s.pump/1000/(.6*math.sqrt(2*G9*s.head)); s.hole_d = math.sqrt(4*s.hole/math.pi)*1000; return s
def cistern(o):
    a = 2*CI['hx']*(CI['y1']-CI['y0']); h0 = CI['z1']-CI['z0']; h = h0-FLOOR35; mark = h-1.7; col = 96*math.pi/4*1.2**2; c = N(a=a, h=h, mark=mark, V=a*h, V_mark=(a-col)*mark, V_net=(a-col)*h, kpa=9.81*h0, tm=h0); c.lines = 4; c.d = 2.5; ML = __import__('mech_lead'); c.v = ML.vf; c.t = ML.STOCK/1000; c.rho = ML.rho(ML.TM_); c.q = ML.md(4)/c.rho; c.tmin = ML.md(4)*.06; c.deep = ML.STOCK/c.rho/(a-col); c.min = ML.STOCK/ML.md(3)/60; c.burst = 3.8
    c.table = [(r, min(mark, c.tm*1000/r), min(mark, c.tm*1000/r)*(a-col)) for r in (1000, 5000, 9675, 10000)]; c.puddle = .01*(a-col); c.pump = 5.; c.hours = c.puddle/c.pump*1000/3600; c.rise = 20/1000*a; return c
def rules(o):
    for t in o.T:
        r = o.R[t.tag]; assert r.orf, t.tag
    H = [t for t in o.T if t.full]; check(SET_P*1.2 <= SHELL_P and SET_P+P_CAB > max(t.p_hold for t in H)*1.5, 'Hydrogen, oxygen tanks: relief valve set, full by 300 kPa', f'{SET_P:.0f}, full at {SET_P*1.2:.0f}')
    check(all(o.R[t.tag].orf[1] >= o.R[t.tag].worst[3] for t in o.T), 'Tanks whose relief valve passes the worst case with jacket', len(o.T)); check(all(o.vent[g].p < 80 for g in o.vent), 'Vent overboard: pressure at the open end under the worst relief flow, kPa', ', '.join(f'{o.vent[g].p:.0f}' for g in o.vent)); check(o.far > 60, 'Outlets of hydrogen and oxygen on the hull are apart, m', round(o.far)); check(o.shield.q/2/o.shield.fil[3] <= 15, 'Shield tank: speed in the filters at most 15 m/h', 10)
    P = [(s, t, d, a, b) for s, t, d, p in runs() for a, b in zip(p, p[1:])]; hy = [q for q in P if 'hydrogen' in q[0]]; ox = [q for q in P if 'oxygen' in q[0]]
    def gap(p, q): (a, b), (c, e) = p[3:], q[3:]; return min(math.dist([a[k]+(b[k]-a[k])*i/12 for k in range(3)], [c[k]+(e[k]-c[k])*j/12 for k in range(3)]) for i in range(13) for j in range(13))-(p[2]+q[2])/2
    o.apart = min(gap(p, q) for p in hy for q in ox); check(o.apart > 3., 'Pipes of hydrogen and oxygen at the tanks and engines never come closer than 3 m (fuel cells: P-228), m', round(o.apart, 1))
    hall = lambda q: any(42 < abs(p[0]) < 88 and -300 < p[1] < -213 and -36 < p[2] < 36 for p in q[3:]); check(not any(hall(q) for q in ox), 'No pipe of oxygen in a hydrogen hall', 'none'); inside = lambda p: abs(p[0]) < 39 and -300 < p[1] < -278; check(not any(inside(p) for q in hy for p in q[3:]), 'No pipe of hydrogen in an oxygen room', 'none')
    # the generator cells and the sodium: oxygen and water keep away
    box_gap = lambda q, b, z: min(math.sqrt(sum(max(lo-v, 0, v-hi)**2 for v, lo, hi in zip([q[3][k]+(q[4][k]-q[3][k])*i/60 for k in range(3)], (b[0], b[1], z[0]), (b[2], b[3], z[1])))) for i in range(61))-q[2]/2
    xn, yn, z0, z1 = NA_WAY; o.cell_gap = min(box_gap(q, b, CELL_Z) for q in ox for b in CELLS.values()); na = [(e*xn-1.2, yn-1.45, e*xn+1.2, yn+1.25) for e in (1, -1)]; o.na_ox = min(box_gap(q, b, (z0, z1)) for q in ox for b in na); wt = [q for q in P if q[0] in ('shield water', 'cistern drain')]; o.na_wt = min(box_gap(q, b, (z0, z1)) for q in wt for b in na)
    check(o.cell_gap >= 15, 'Oxygen pipes: m to the nearest generator cell, at least 15', round(o.cell_gap, 1)); check(o.na_ox >= 10, 'Oxygen pipes: m to the shaft of the sodium pipes behind the shield tank, at least 10', round(o.na_ox, 1)); check(o.na_wt >= 5, 'Water pipes behind the shield tank: m to the shaft of the sodium pipes, at least 5', round(o.na_wt, 1))
    # pockets of the sliding doors: 0.915 m on each side of an opening, over the height of the door
    bad = []
    for h, (x, y, z), (a, b), w in HL.WAYS:
        for s, t, d, p, q in P:
            for i in range(41):
                u = [p[k]+(q[k]-p[k])*i/40 for k in range(3)]
                if abs((u[0]-x)*a+(u[1]-y)*b) < .4+d/2 and abs((u[0]-x)*-b+(u[1]-y)*a) < .96+.915+d/2 and z-d/2 < u[2] < z+2.7+d/2: bad.append((t, h)); break
    check(not bad, 'Pipes of the halls V08 to V13 stay out of the pockets of the hall doors', 'yes' if not bad else str(sorted(set(bad))))
def route_runs(): return [R.run(s, t, p, dia=d) for s, t, d, p in runs()]
if __name__ == '__main__':
    o = calc(); print({k: round(v) for k, v in o.m.items()})
    for t in o.T[:7]+o.T[-1:]: r = o.R[t.tag]; print(t.tag, t.name, [(c[0][:24], *(round(x, 2) for x in c[1:])) for c in r.cases], r.orf, 'bare', round(r.bare/1000), 'MW', round(r.bare_w), 'kg/s', round(r.bare_a))
    for k in ('feed', 'suc', 'fill', 'vol', 'inv', 'purge', 'empty', 'vent', 'spill', 'shield', 'cist', 'far', 'far_fill', 'apart', 'cyc'): print(k, getattr(o, k))
