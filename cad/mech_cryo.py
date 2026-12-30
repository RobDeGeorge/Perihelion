"""Heat into the hydrogen and oxygen tanks, boil-off, and what happens to it.   run: python mech_cryo.py  writes schedules/mech_boiloff.csv
Sizes of the tanks come from source/halls.py and the hall models. Values of the two liquids: tables of saturated para-hydrogen and oxygen (NIST), typed below with their pressure."""
import math, os, functools, basis as B, mech_model as MM, mech_cold as CO
from mech_model import N
H = CO.H_; PR, OX = H.PROP, H.OXY; NO, WORDS = 0, ''
# ---------------------------------------------------------------- assumed values, all printed on the sheets
SHELL, JACKET, GAP = .04, .01, dict(H2=.30, O2=.25)                      # m: inner shell, outer jacket, vacuum space between them. The model draws the liquid .35 m (hydrogen) and .30 m (oxygen) inside the outer face
K_VAC, K_AIR = .7e-3, 26e-3                                             # W/mK of hollow glass spheres in the vacuum space: below 0.1 Pa, and with the vacuum lost
MARGIN = 1.25                                                           # on the insulation: seams, settling, vacuum not perfect
G10 = dict(H2=150., O2=128.)                                            # W/m: heat conductivity of glass fibre plastic, summed from the liquid to 20 degC
G10_S = 100.                                                            # MPa in the supports under full load
NECKS, NECK_W = 6, 25.                                                  # pipes and gauges through the jacket of a tank; W for each
LINE_L, LINE_W = 60., 1.5                                               # m of cold line kept full for each tank, W/m with vacuum jacket and valves
T_AIR = 293.; FILL = dict(H2=.95, O2=.95); TOP = .98                    # part of the tank with liquid when full; the most it may swell to
SAT = dict(H2=[(20.27, 101.3, 70.83, 0., 446.1), (21, 125., 69.98, 7.47, 442.4), (22, 163.5, 68.74, 18.32, 435.9), (23, 209.8, 67.42, 29.92, 427.6), (24, 264.8, 66.01, 42.37, 417.3)],      # K, kPa absolute, kg/m3, kJ/kg liquid, kJ/kg to evaporate
           O2=[(90.19, 101.3, 1141.2, 0., 213.1), (92, 122., 1132.1, 3.09, 211.3), (94, 148.4, 1122., 6.52, 209.2), (96, 178.9, 1111.8, 9.96, 207.1), (100, 254., 1090.9, 16.91, 202.6), (106, 408.1, 1058.3, 27.51, 195.2)])
MIXED = .5                                                              # part of the holding time that is counted on: warm liquid gathers at the top
LHV, FC_EFF = 33.3, .55                                                 # kWh/kg hydrogen; fuel cells of the electrical set
T_COLD, T_REJ, CARNOT = dict(H2=19., O2=87.), 318., dict(H2=.25, O2=.243)  # K: helium at the tank, heat given off; part of the ideal that such machines reach
RESERVE = 1.2; O2_MAKE = 6.                                             # on the size of the machines; kWh to split water for one kg of oxygen
CYC = dict(H2=dict(x=.14, Ta=76.3, dc=1.75, r1=3.2), O2=dict(x=0., Ta=0., dc=3.82, r1=2.83)); ETA_T, ETA_C, P_HI, P_LO, T_IN_C, FREEZE, NTU_MAX = .75, .55, 1600., 200., 300., dict(H2=13.8, O2=54.4), 60.      # share through the warm turbine, K before it, K at the cold end of the exchanger, pressure ratio of the first cold turbine; efficiency of turbines and compressor; kPa; K at the compressor; K at which the liquid freezes; size of the exchangers
def cycle(gas):
    """helium cycle with two cold turbines one after the other and a coil in the tanks behind each. One pass with the same power would enter at 11 K and 33 K and freeze the tanks. Ideal gas, no losses of pressure"""
    c, To = N(**CYC[gas]), T_COLD[gas]; pr = P_HI/P_LO; dr = lambda T, r: T*ETA_T*(1-r**-.4); cp, R = 5.193, 2.077; c.Ti = To+c.dc; c.a = dr(c.Ti, c.r1); c.b = dr(To, pr/c.r1); c.T1, c.T2 = c.Ti-c.a, To-c.b; c.q1, c.q2 = (1-c.x)*(To-c.T1)*cp, (1-c.x)*(To-c.T2)*cp; c.q = c.q1+c.q2; c.s1 = c.q1/c.q; c.w = R*T_IN_C*math.log(pr)/ETA_C; c.kw = c.w/c.q; c.pm = P_HI/c.r1      # kJ/kg; kW for one kW of cold; kPa behind the first turbine
    if c.x: Tx = c.Ta-dr(c.Ta, pr); Tb = Tx+c.dc; Tr = Tx+(1-c.x)*(c.Ta-Tb); d1, d2 = c.Ta-Tr, c.dc; c.ntu = (315-c.Ta)/d1+(1-c.x)*(c.Ta-Tb)/((d1-d2)/math.log(d1/d2))+(1-c.x)*(Tx-To)/c.dc
    else: c.ntu = (315-c.Ti)/c.dc
    return c
STARB, PORT = ('BIG JOAN', 'MIDDLE JOAN', 'LITTLE JOAN'), ('HENRY I', 'HENRY II', 'HENRY III')
def _tank(gas, name, hall, area, vol, legs, full=True):
    g = GAP[gas]; dT = T_AIR-SAT[gas][0][0]; rho = SAT[gas][0][2]; m = vol*rho*FILL[gas]/1000; hfg = SAT[gas][0][4]
    t = N(gas=gas, name=name, hall=hall, area=area, vol=vol, m=m if full else 0., m_room=m, full=full, legs=legs, q_ins=area*K_VAC*dT/g*MARGIN, q_leg=1.35*1.12*1.25*m*9.81e3/(G10_S*1e6)*G10[gas]/g, q_neck=NECKS*NECK_W, q_line=LINE_L*LINE_W)
    if not full: t.q_ins = t.q_leg = t.q_neck = t.q_line = 0.
    t.q = t.q_ins+t.q_leg+t.q_neck+t.q_line; t.kgd = t.q/hfg/1000*86400; t.pct = 100*t.kgd/1000/m if full else 0.
    lim = rho*FILL[gas]/TOP; S = SAT[gas]; i = next(i for i in range(len(S)) if S[i][2] < lim); a, b = S[i-1], S[i]; f = (a[2]-lim)/(a[2]-b[2]); t.t_lim, t.p_lim, _, dh, _ = (u+(v-u)*f for u, v in zip(a, b)); t.dh = dh; t.hold = MIXED*m*1e6*dh/t.q/86400 if full else 0.
    t.q_lost = area*K_AIR*dT/g; t.kgs_lost = t.q_lost/hfg/1000; return t
@functools.lru_cache(None)
def tanks():
    o = []; dome = lambda r: math.pi*r*r*(1+(.25/math.sqrt(.75))*math.log((1+math.sqrt(.75))/(1-math.sqrt(.75)))*.5)      # one flat dome, half as high as wide: area of a spheroid with axes r, r, r/2
    for hall, names in (('V10 starboard', STARB), ('V11 port', PORT)):
        for i, (x, y, r, t) in enumerate(PR['tanks']): ri = r-SHELL-JACKET-GAP['H2']; o.append(_tank('H2', names[i], hall, 2*math.pi*r*2*t+2*dome(r), math.pi*ri*ri*2*t+2/3*math.pi*ri**3, 2*round(r*.55), not (hall[1:3] == '11' and i == 2)))
    R, L = 8.5, 15.; ri = R-SHELL-JACKET-GAP['O2']
    for i in range(3): o.append(_tank('O2', f'Ball {(1, 8, 9)[i]}', 'V12 upper room', 4*math.pi*R*R, 4/3*math.pi*ri**3, 10))
    R = 6.4; ri = R-SHELL-JACKET-GAP['O2']
    for i in range(9): o.append(_tank('O2', f'Drum {i+1}', 'V13 lower room', 2*math.pi*R*L+2*math.pi*R*R, math.pi*ri*ri*(L-.8-ri)+2/3*math.pi*ri**3, 2))      # dished heads, half as deep as wide, S-133; the area is that of a flat drum, on the safe side
    return o
@functools.lru_cache(None)
def total(o2_crew=None):
    T = tanks(); o = N(); s = lambda g, k: sum(getattr(t, k) for t in T if t.gas == g)
    for g in ('H2', 'O2'):
        z = N(q=s(g, 'q')/1000, kgd=s(g, 'kgd'), m=s(g, 'm'), hold=min(t.hold for t in T if t.gas == g and t.full), worst=max((t for t in T if t.gas == g), key=lambda t: t.kgs_lost), p_lim=max(t.p_lim for t in T if t.gas == g)); z.pct = z.kgd/z.m/10; z.year = z.kgd*365/1000; z.cop = CARNOT[g]*T_COLD[g]/(T_REJ-T_COLD[g]); z.cap = 5*math.ceil(z.q*RESERVE/5); z.kw = z.q/z.cop; z.kw_max = z.cap/z.cop; z.rej = z.q+z.kw; z.rej_max = z.cap+z.kw_max; o[g] = z
    h = o.H2; h.fc_kw = h.kgd*LHV*FC_EFF/24; h.fc_heat = h.kgd*LHV*(1-FC_EFF)/24; h.o2_need = h.kgd*7.94; h.water = h.kgd*8.94; h.o2_years = (o.O2.m*1000)/max(1., h.o2_need-o.O2.kgd)/365
    # a second cold screen in the middle of the vacuum space, held at 90 K by the oxygen-side type of machine
    d = T_AIR-20.27; a = 2*(90-20.27)/d; b = 2*(T_AIR-90)/d; ins = sum(t.q_ins+t.q_leg for t in T if t.gas == 'H2')/1000; rest = h.q-ins; q20 = ins*a+rest; q90 = ins*(b-a); h.screen_kw = q20/h.cop+q90/o.O2.cop; return o
def check():
    T, o = tanks(), total(); bad = []
    for t in T:
        if t.full and not .5 < t.q_ins/t.area < 2.: bad.append((t.name, 'heat through the insulation, W/m2', t.q_ins/t.area))
    if not .01 < o.H2.pct < .1 or not .005 < o.O2.pct < .1: bad.append(('boil-off a day, %', o.H2.pct, o.O2.pct))
    if min(o.H2.hold, o.O2.hold) < 14: bad.append(("a closed tank holds less than 14 days", o.H2.hold, o.O2.hold))
    for g in ('H2', 'O2'):
        c = cycle(g)
        if min(c.T1, c.T2) < FREEZE[g]+.8 or c.ntu > NTU_MAX or abs(c.kw*o[g].cop-1) > .02: bad.append(('helium cycle', g, c.T1, c.T2, c.ntu, c.kw, 1/o[g].cop))
    if bad: raise AssertionError(bad)
def write():
    from sheet import write_csv
    check(); T, o = tanks(), total(); f = lambda v, n=0: f'{v:.{n}f}'
    R = [(t.name, t.hall, 'hydrogen' if t.gas == 'H2' else 'oxygen', f(t.area), f(t.vol), f(t.m), f(t.q_ins), f(t.q_leg), f(t.q_neck+t.q_line), f(t.q), f(t.kgd), f(t.pct, 3), f(t.hold), f(t.p_lim), f(t.q_lost/1000, 1), f(t.kgs_lost, 3), '' if t.full else 'empty, warm, open to visitors: no heat, last two numbers if it is filled again') for t in T]
    for g, n in (('H2', 'hydrogen'), ('O2', 'oxygen')): z = getattr(o, g); L = [t for t in T if t.gas == g and t.full]; s = lambda k: sum(getattr(t, k) for t in L); R.append((f'All {n} tanks', '', n, f(s('area')), f(s('vol')), f(s('m')), f(s('q_ins')), f(s('q_leg')), f(s('q_neck')+s('q_line')), f(s('q')), f(s('kgd')), f(z.pct, 3), f(z.hold), f(z.p_lim), '', '', f'sum of {len(L)} full tanks; days: the shortest'))
    write_csv('mech_boiloff', ('tank', 'hall', 'liquid', 'area m2', 'volume inside m3', 'mass at 95 % full, t', 'heat through vacuum insulation W', 'heat through supports W', 'heat of pipes and lines W', 'heat W', 'boil-off kg/day', '% a day', 'days closed, no cooling', 'pressure then kPa absolute', 'vacuum lost: heat kW', 'vacuum lost: gas kg/s', 'note'), R); return o
if __name__ == '__main__':
    o = write(); [print(t.name, t.gas, *(round(v, 2) for v in (t.area, t.vol, t.m, t.q_ins, t.q_leg, t.q, t.kgd, t.pct, t.hold, t.p_lim, t.q_lost/1e3, t.kgs_lost))) for t in tanks()[:7]+tanks()[-1:]]; [print(g, {k: round(v, 3) for k, v in getattr(o, g).items() if isinstance(v, (int, float))}) for g in ('H2', 'O2')]
