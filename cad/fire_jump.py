"""Fire protection of the halls V14 to V16: jump drive hall (JMP), energy halls (ENS, ENP), duct of the jump leads; and the pipes that were left over: fire mains of the engine halls and plants, 24 V supply of the oxygen detectors, cables of the sensors in the exhaust units. Numbers, places and routes; fire_jump_draw.py draws.
Sizes from source/halls.py, cooling and helium from mech_jump.py.   run: python fire_jump.py  prints the numbers"""
import functools, math, types
import plumb_types
import fire_calc as FC, fire_prop as FP, plumb_cryo as CR, route as R
from plumb_kit import check
import halls as HL
N = types.SimpleNamespace; J, E, SH, EN, PL, NA = HL.JUMP, HL.ENERGY, HL.SHIELD, HL.ENGINE, HL.PLANT, HL.NAC; BAR = FP.BAR; F0, G0 = J['z0'], 0.; EZ = (E['z0'], *E['levels']); XC = E['x']
CODE = dict(jump='JMP', energy_s='ENS', energy_p='ENP'); NAME = dict(JMP='Jump drive hall', ENS='Energy hall, starboard', ENP='Energy hall, port')
IDN = {**FP.IDN, 300: 303.2}; OD = {**FP.OD, 25: .0334}
# ------------------------------------------------ given for round 3, assumed until the owner says otherwise
WHEEL_GJ, WHEEL_T, WHEELS, P_SIDE, V_L, I_L = 145., 300., 8, 19., 100., 193.          # GJ and t of one wheel, wheels a side, GW a side, kV, kA
B_LIM = .5                                                                            # mT, limit for people
# ------------------------------------------------ assumed here, printed on the sheets
CP_FIB, H_FIB, AIR_FIB = 1.2, 32., 11.          # kJ/kg K of hot carbon fibre and resin; MJ/kg when it burns; kg of air to burn 1 kg
ARC_KV, ARC_MS = 2., 100.                       # kV over an arc in the duct, ms until the current is off
DUCT_P, DUCT_O2, DUCT_TRIP, DUCT_LEAK, GAP = .5, 2., 5., .02, .04          # kPa over the rooms, % oxygen normal limit, % that stops charging, part of the volume lost in a day, m of the gap between the two outer walls of the round lead in the oxygen rooms
SW_NET, SW_O2, N2_KG, N2_V, SW_W = 30., 12.5, .05*200e5/296.8/293*.9, .858, 36.          # m3 of air in a switch room, % oxygen after its nitrogen is out, kg in a bottle of 50 L at 200 bar down to 20 bar, m3/kg of nitrogen at 20 degC, W of the detectors of a room (small sampling unit 30 W)
DISC_P = 20.                                    # kPa at which the disc of the duct opens
PANEL = 2*4.2*2*2.65; HOLE = .6                 # m2 of one outboard panel in the 3D model, flow factor
CAB = (-7., 7., -261.7, -254.)                  # control cab over the corridor
(SX, SY), (EX_, EY_) = J['switch'], E['switch']          # switch rooms, floor -36, 4 x 3 x 3 m
import plumb_jump as PJ
from plumb_jump import FW1; YW = -193.5 if FW1 else -190.2          # face of the front wall of the hall (S-150)
X = None; XJ, YJ, ZJ = 37.5, -261.25, 9.6                 # main of the jump hall: where it comes through the aft wall, how it runs along that wall over the cab
sg_ = lambda L: [(k*x, y, z, *n) for k in (1, -1) for x, y, z, *n in L]
HXB = (20., -260.7)          # racks HXB-S and -P of set M on floor -36 at the aft wall: helium and xenon, 400 kg each, 2.2 x 1.5 x 3 m
ex = lambda k, r: k*(XC+r)                      # x of a place in an energy hall from its distance to the axis of the nacelle, positive outboard
# ------------------------------------------------ places
HOSE = dict(JMP=[(k*37.1, y, z) for z in (G0, F0) for y in (-253., -221.) for k in (1, -1)]+[(-10.5, YJ-.3, F0), *([(37.1, -194.1, F0), (-37.1, -194.1, F0)] if FW1 else [(11., -190.75, F0)])], ENS=[(ex(1, -13.4), y, z) for z in EZ[::-1] for y in (-139.4, -117.6)], ENP=[(ex(-1, -13.4), y, z) for z in EZ[::-1] for y in (-139.4, -117.6)],
            ENG=[(k*x, y, z) for k in (1, -1) for z in (EN['z0'], 0.) for x, y in ((11.6, -389.72), (64., -389.72))])
EXT = dict(JMP=[(k*37.2, y, z) for z in (G0, F0) for y in (-255., -223.) for k in (1, -1)]+[(5.6, -254.6, 4.9), (27., YW-.5, F0), (-27., YW-.5, F0)], ENS=[(ex(1, -13.4), -119.4, z) for z in EZ[::-1]], ENP=[(ex(-1, -13.4), -119.4, z) for z in EZ[::-1]])
@functools.lru_cache(None)
def places():
    """{hall: {kind: [(x, y, z, note)]}}"""
    top = J['z1']-.6; o = {}
    o['JMP'] = dict(AS=[(x, y, top, 'sampling pipes under the roof, 16 holes, 22 m apart at most') for x in (-19., 19.) for y in (-244., -208.)]+[(0., -258., 8.7, 'sampling pipe in the control cab, its cabinets and under its floor')],
        BD=[(k*35.2, -226., z, 'beam along the side wall, 70 m; the ring and the hoops stay clear of it') for z in (-15., 17.) for k in (1, -1)], VF=[(k*37.3, y, z, 'camera and infrared, sees flames and smoke on the floor') for k in (1, -1) for y, z in ((-260.9, -20.), (YW-.9, -20.))]+[(k*37.3, y, 20., 'camera and infrared, sees the upper half') for k, y in ((1, -260.9), (-1, YW-.9))],
        GO=[(k*37.2, y, 1.5, 'at 1.5 m on the gallery: helium takes the air away') for k in (1, -1) for y in (-251.8, -203.8)]+[(k*x, y, top-.4, 'under the roof: helium gathers here') for k in (1, -1) for x, y in ((19., -226.),)]+[(0., -255., 6.4, 'in the control cab')]+[(k*24.4, -258.2, F0+1.5, 'at the helium cold boxes and compressors') for k in (1, -1)],
        S=[(-3.6, -257.8, 8.8, 'control cab, ceiling'), (3.6, -257.8, 8.8, 'control cab, ceiling')], H=[(k*(SX-.3), SY-1, -25.4, 'heat cable in the square duct of the bars') for k in (1, -1)]+[(k*SX, SY+1.2, F0+2.7, 'switch room, ceiling') for k in (1, -1)])
    o['JMP']['AS'] += [(k*(SX+.9), SY+1.6, F0+2.2, 'switch room: sampling pipe in the cabinets and under the floor') for k in (1, -1)]; o['JMP']['S'] += [(k*SX, SY-.6, F0+2.7, 'switch room, ceiling') for k in (1, -1)]; o['JMP']['GO'] += [(k*(SX-.9), SY+1.6, F0+1.5, 'switch room: nitrogen takes the air away') for k in (1, -1)]
    o['JMP']['GO'] += [(k*(HXB[0]+1.4), HXB[1]+1., F0+.3, 'at the foot of the bottles of helium and xenon, set M: heavier than air') for k in (1, -1)]+[(k*(PJ.XS-1.2), PJ.YS, F0+.3, 'beside the pit: helium with xenon gathers low') for k in (1, -1)]
    for c, k in (('ENS', 1), ('ENP', -1)):
        o[c] = dict(AS=[(ex(k, -5.), -126., E['z1']-.5, 'sampling pipes under the roof and under both galleries')], VF=[(ex(k, -13.3), y, z+3.4, 'camera and infrared along the wells') for z, y in zip(EZ, (-149.3, -100.7, -149.3))], GO=[(ex(k, -13.3), y, z+1.5, 'at 1.5 m: helium or nitrogen takes the air away') for z, y in zip(EZ, (-141., -107.6, -141.))]+[(ex(k, -5.), -147., E['z1']-.6, 'under the roof: helium gathers here')],
                    H=[(ex(k, 1.5), -125., z, 'heat cable in the square duct of the bars') for z in (-24.8, -12.8)]+[(ex(k, EX_+1.2), EY_, F0+2.7, 'switch room, ceiling')], S=[(ex(k, EX_-.6), EY_, F0+2.7, 'switch room, ceiling')])
        o[c]['AS'].append((ex(k, EX_+1.6), EY_+.9, F0+2.2, 'switch room: sampling pipe in the cabinets and under the floor')); o[c]['GO'].append((ex(k, EX_+1.6), EY_-.9, F0+1.5, 'switch room: nitrogen takes the air away'))
    return o
def areas():
    """for fire_halls.big: floors and galleries where strobes stand"""
    h, w = J['hx'], J['walk']; b = lambda k, r0, r1, y0, y1: (min(ex(k, r0), ex(k, r1)), y0, max(ex(k, r0), ex(k, r1)), y1)
    return dict(JMP=(NAME['JMP'], 6, 'aft', [(F0, [(-h, J['y0'], h, J['y1'])]), (G0, [(-h, J['y0'], -w, J['y1']), (w, J['y0'], h, J['y1'])])]), **{c: (NAME[c], 6, 'aft', [(z, [b(k, -E['half'], E['front'], E['y0'], E['y1'])]) for z in EZ]) for c, k in (('ENS', 1), ('ENP', -1))})
def last():
    """[(hall, kind, x, y, z, note)] of the devices that come last in the list of the halls"""
    ms = []
    for h, (x, y, z), (a, b), w in HL.WAYS:
        if w == 'ENERGY STORE': c = 'ENS' if x > 0 else 'ENP'; ms += [('NAC', 'MS', x+a*.2-b*1.4, y+b*.2+a*1.4, z, f'at {z:+.0f} m, beside the door to the energy hall'), (c, 'MS', x+1.6, E['y0']+.15, z, f'at {z:+.0f} m, beside the way out')]
    return [(c, k, *p) for c, P in places().items() for k, L in P.items() for p in L]+ms
# ------------------------------------------------ pipes
def q_(k, *P): return [(k*x, y, z) for x, y, z in P]
def ring(k, y, r, x0, z0, n=20): return [(k*(x0+r*math.cos(t)), y, z0+r*math.sin(t)) for t in [-math.pi/2+2*math.pi*i/n for i in range(n+1)]]
def flat(k, x0, y0, r, z, n=20): return [(k*x0+r*math.cos(2*math.pi*i/n+math.pi/2), y0+r*math.sin(2*math.pi*i/n+math.pi/2), z) for i in range(n+1)]
XN, ZN, XE = 146.2, -3.6, 152.6                          # main of an energy hall in the nacelle and behind the wall y -153
YR, YH, YG, ZS = -398., -389.72, -386.5, -23.                                      # ring round the thruster
def way(x):
    import mech_jump as MJ; return MJ.way_y(x, .95), MJ.way_z(x)
@functools.lru_cache(None)
def pipes():
    """[(tag, points, DN)] of the fire mains of this file"""
    o = []; a = lambda t, p, dn: o.append((t, p, dn))
    # jump hall: gravity from the shield tank, over the main of the starboard propellant hall
    a('FW-32-J main', [(53.6, FP.YA, 34.), (XJ, FP.YA, 34.), (XJ, FP.YA, 5.9), (XJ, YJ-1.4, 5.9), (XJ, YJ-1.4, 5.4), (XJ, YJ, 5.4), (37.1, YJ, 5.4), (37.1, YJ, ZJ)], 200); a('FW-32-J loop', [(37.1, YJ, ZJ), (-37.1, YJ, ZJ)], 150)
    a('FW-32-JP side', [(-37.1, YJ, ZJ), (-37.1, YJ, 5.4)], 150)
    for k, s in ((1, 'S'), (-1, 'P')):
        a(f'FW-32-J{s} side', q_(k, (37.1, YJ, 5.4), (37.1, -221., 5.4)), 150)
        for y in (-253., -221.): a(f'FW-32-J{s} drop', q_(k, (37.1, y, 5.4), (37.1, y, F0+1.2)), 65)
    if not FW1: a('FW-32-JS side', [(37.1, -221., 5.4), (37.1, -190.75, 5.4), (11., -190.75, 5.4)], 100); a('FW-32-JS drop', [(11., -190.75, 5.4), (11., -190.75, F0+1.2)], 65)
    for s, k in (('S', 1), ('P', -1)) if FW1 else (): a(f'FW-32-J{s} side', q_(k, (37.1, -221., 5.4), (37.1, -194.1, 5.4)), 100); a(f'FW-32-J{s} drop', q_(k, (37.1, -194.1, 5.4), (37.1, -194.1, F0+1.2)), 65)          # behind the front wall FW1, y -193.5 to -190 (S-150)
    a('FW-32-JP drop', [(-10.5, YJ, ZJ), (-10.5, YJ-.3, ZJ), (-10.5, YJ-.3, F0+1.2)], 65); a('PA-23-J cab', [(9., YJ, ZJ), (9., -258., ZJ), (-6., -258., ZJ)], 65)
    # energy halls: from the side of the shield tank through the heat exchanger hall, the way to the nacelle and along it
    for k, s in ((1, 'S'), (-1, 'P')):
        w = [(x, *way(x)) for x in (84.6, 95., 114., 136., 137.2)]
        a(f'FW-32-E{s} main', q_(k, (56.2, -372., 38.), (59., -372., 38.), (59., -372., 21.), (79.8, -372., 21.), (79.8, -372., w[0][2]), (79.8, w[0][1], w[0][2]), *w, (137.2, -385.6, w[-1][2]), (139.2, -385.6, w[-1][2]), (139.2, -385.6, ZN), (XN, -385.6, ZN), (XN, -158.2, ZN), (XE, -158.2, ZN), (XE, -158.2, -9.35), (XE, -149.2, -9.35), (XE, -117.6, -9.35)), 150)
        for y in (-139.4, -117.6): a(f'FW-32-E{s} drop', q_(k, (XE, y, -9.35), (XE, y, EZ[0]+1.2)), 65)
        # engine hall
        a(f'FW-30-{s} main', q_(k, (10.5, -383., 37.), (10.5, YG, 37.), (10.5, YG, -26.6), (10.5, -390.4, -26.6)), 250)
        a(f'FW-30-{s} spray', q_(k, (10.5, -390.4, -26.6), (10.5, -390.4, ZS), (EN['axis'][0], -390.4, ZS), (EN['axis'][0], YR, ZS), (EN['axis'][0], YR, EN['axis'][1]-11.)), 150); a(f'FW-30-{s} ring', ring(k, YR, 11., *EN['axis']), 150)
        a(f'FW-30-{s} hoses', q_(k, (10.5, YG, 2.4), (10.5, YH, 2.4), (64., YH, 2.4)), 100)
        for x in (11.6, 64.): a(f'FW-30-{s} hose', q_(k, (x, YH, 2.4), (x, YH, EN['z0']+1.2)), 65)
    # plants: upper from the booster SBP-15, lower by gravity from the port main
    a('FW-15 plant main', [(-2.6, -390., 33.), (-2.6, -390., 35.4), (-2.6, -389., 35.4), (-24., -389., 35.4)], 200); a('FW-15 plant main', [(-2.6, -389., 35.4), (24., -389., 35.4)], 200)
    for k, s in ((1, 'S'), (-1, 'P')): a(f'FW-15-{s} tank ring', q_(k, (24., -389., 35.4), (24., -389., 42.4), (24., -398.4, 42.4), (23., -398.4, 42.4)), 100); a(f'FW-15-{s} tank ring', flat(k, 23., -405., 6.6, 42.4), 100)
    a('FW-15 pump spray', [(-1.3, -390., 33.), (-1.3, -390., 43.), (0., -390., 43.), (0., -415., 43.)], 100)          # its own valve DV-15-2 behind the boosters
    a('FW-35 main', [(-10.5, -390.4, -26.6), (-10.5, -390.4, -33.), (-17., -390.4, -33.), (-17., -413., -33.)], 150); a('FW-35 main', [(-10.5, -389.2, -26.6), (-10.5, -389.2, -33.4), (17., -389.2, -33.4), (17., -413., -33.4)], 150)          # two valves in the engine hall port, over the plant
    for k, s in ((1, 'S'), (-1, 'P')): a(f'FW-30-{s} EHB in', q_(k, (10.5, -389.9, -26.6), (9.4, -389.9, -26.6), (9.4, -389.9, -27.6), (9.4, -390.7, -27.6)), 125); a(f'FW-30-{s} EHB out', q_(k, (9., -391.3, -27.6), (9., -391.7, -27.6), (9., -391.7, -26.1), (10.5, -391.7, -26.1), (10.5, -390.4, -26.1)), 125)          # booster beside the main, the main itself is the way round it with a check valve
    return o
def plen(tag): return sum(CR.plen(p) for t, p, dn in pipes() if t == tag)
@functools.lru_cache(None)
def wires():
    """[(tag, points, outside m)]: cables of the 12 sensors in the exhaust units, 24 V of the oxygen detectors"""
    o = []; U = FP.units(); ent = dict(PRP=(63.2, -299.65, 30.), OXU=(12.2, -299.65, 27.2), OXL=(12.2, -299.65, -33.2))
    for u in dict.fromkeys(q[2] for q in U):
        c, _, _, x, y, z = max((q for q in U if q[2] == u), key=lambda q: q[5]); X_, Y_, Z_ = ent[c]; k = -1 if c == 'PRP' and x < 0 else 1; zt = 33.0 if c == 'PRP' else 29.6 if c == 'OXU' else -7.4; yw = -299.5
        e = 0. if c == 'PRP' else .5; y1 = y-.8 if c == 'PRP' else yw if c == 'OXL' else y; p = [(x, y, z), (x+e, y, z), (x+e, y1, z), (x+e, y1, zt), (x+e, yw, zt), (k*X_, yw, zt), (k*X_, yw, Z_)]; p = [a for i, a in enumerate(p) if not i or a != p[i-1]]; o.append((f'FA cable {u}', p, .027))
    for s, k in (('A', 1), ('B', -1)):
        x, y, z = PS24[s]; o += [(f'24V-17-{s}', [(x, y, z), (x, y, 10.5), (x, -299.65, 10.5), (x, -299.65, FP.OX['up'][0]+.4)], .027), (f'24V-32-{s}', [(x+k*.3, y, z), (x+k*.3, y, -6.2), (x+k*.3, -299.2, -6.2), (x+k*.3, -299.2, F0+.6)], .027)]
    return o
PS24 = dict(A=(14.4, -304.75, 1.6), B=(-14.4, -304.75, 1.6)); W_DET = 3.          # power supplies at the forward wall of the reactor hall, inside; W of an oxygen detector
def runs(): return [(t, p, OD[dn]) for t, p, dn in pipes()]
def all_runs(): return [('fire main', t, p, d) for t, p, d in runs()]+[('fire alarm cable', t, p, d) for t, p, d in wires()]
# ------------------------------------------------ numbers
@functools.lru_cache(None)
def calc():
    import mech_jump as MJ; D = MJ.size(); o = N(D=D); wl = CR.calc().shield.wl-FP.LOW; hose = FC.HOSE['OH2'][0]; o.hose = hose; fr = lambda q, dn, L: FC.hazen(q, IDN[dn])*(L*1.2+15)
    o.vol = hose*.06; La, Lb, Lc = plen('FW-32-J main')+20, 74., plen('FW-32-JP side'); Lm = CR.plen(next(p for t, p, dn in pipes() if t == 'FW-32-ES main'))
    f_ = lambda q: fr(q, 200, La)+fr(q, 150, Lb+Lc); o.jm = N(L=La+Lb+Lc, fr=f_(hose), up=(wl-1.2)*BAR-f_(hose)-fr(hose/2, 65, 5), low=(wl-F0-1.2)*BAR-f_(hose)-fr(hose/2, 65, 42)); o.en = N(L=Lm, fr=fr(hose, 150, Lm)); o.en.top = (wl-EZ[2]-1.2)*BAR-o.en.fr-fr(hose/2, 65, 4); o.en.low = (wl-EZ[0]-1.2)*BAR-o.en.fr-fr(hose/2, 65, 27)
    check(min(o.jm.up, o.jm.low, o.en.top, o.en.low) >= 4.5+FP.SPARE, 'Jump drive hall and energy halls: hoses by gravity from the shield tank, bar at least 4.5 and 0.3 spare', f'{o.jm.up:.1f}, {o.jm.low:.1f}, {o.en.top:.1f}, {o.en.low:.1f}')
    cab = (CAB[1]-CAB[0])*(CAB[3]-CAB[2]); z = FC.HZ['OH1']; o.cab = N(area=cab, heads=math.ceil(cab/z.cover*1.05), q=z.density*cab*1.2); o.depth = {'JMP': o.vol/D.J.area, 'EN': o.vol/D.E.area}
    import plumb_jump as PJ; K_ = PJ.COIL; g_ = o.gal = N(limit=60., need=1.12, guard=.6, x=math.sqrt((K_.R+K_.r)**2-J['z']**2)); g_.free = J['hx']-g_.x; g_.w = g_.free-g_.guard; m_ = (J['hx']+J['walk'])/2; g_.shut = max(abs(y-b_)+m_-J['tube'][0]+abs(d_-b_) for y, b_, d_ in ((J['y']-K_.r, J['bridge'][0], J['ways'][0]), (J['y']+K_.r, J['bridge'][1], J['ways'][1]))); R_ = [r['p'] for r in HL.REFUGES if r['hall'] == 'jump' and r['p'][2] == G0]; g_.open = max(abs(y-r[1]) for r in R_ for y in (J['y0'], J['y1'])); a_ = (J['hx']*2)*(J['y1']-J['y0']); h_ = J['z1']-J['z0']; g_.smoke = 1.5*a_*1.1/(.071*(500*.7)**(1/3))*((G0+2.-J['z0'])**(-2/3)-h_**(-2/3)); g_.head = J['z']-(K_.R+K_.r)-J['z0']; g_.main = 37.1-OD[150]/2-math.sqrt((K_.R+K_.r)**2-(5.4-J['z'])**2)
    check(g_.w >= g_.need, 'Jump drive hall: gallery beside the second coil, free width with a guard, m at least 1.12', f'{g_.w:.1f}'); check(g_.open <= g_.limit, 'Jump drive hall: walk on a gallery to its refuge, m at most 60', f'{g_.open:.0f}'); check(g_.smoke > 5*g_.shut/1.2, 'Jump drive hall: smoke of 500 kW comes down to the galleries later than five times the longest walk, s', f'{g_.smoke:.0f}, walk {g_.shut/1.2:.0f}')
    H = [p for p in HOSE['JMP'] if p[2] == F0]; o.reach = max(min(math.dist((x, y), h[:2]) for h in H) for x in range(-37, 38, 2) for y in range(-261, -190, 2)); o.reach_e = max(min(math.dist((r, y), (-13.4, h)) for h in (-139.4, -117.6)) for r in range(-13, 3) for y in range(-149, -100, 2)); check(max(o.reach, o.reach_e) <= 39, 'Jump drive hall and energy halls: every place on the floor within a hose of 30 m and a jet of 9 m, straight line, m', f'{o.reach:.0f}, {o.reach_e:.0f}')
    # a wheel bursts
    b = o.b = N(GJ=WHEEL_GJ, tnt=WHEEL_GJ/4.184, dT=WHEEL_GJ*1e6/(WHEEL_T*1e3*CP_FIB), air=D.E.vol*1.2); b.burn = b.air/AIR_FIB; b.burnGJ = b.burn*H_FIB/1000; b.all = WHEEL_T*H_FIB; b.kpa = .01*WHEEL_GJ*1e6/(D.E.vol*2.5)/1.; b.t = D.E.vol/(HOLE*PANEL*199.)*math.log(101.3/5.); b.one = D.E.vol/(HOLE*.6*199.)*math.log(101.3/5.)
    # round lead with a vacuum jacket between the oxygen rooms: the gap between its two outer walls holds nitrogen; square ducts of the bars; switch rooms
    BL = lambda q: sum(math.dist(a, b) for a, b in zip(q[0], q[0][1:])); be, bj = MJ.BARS; d = o.d = N(L=302-262+1., Le=BL(be), Lj=BL(bj), lead=MJ.lead_len()); d.gap = math.pi*(.6-GAP)*GAP*d.L; d.Ve, d.Vj = d.Le*(be[1]-.04)**2, d.Lj*(bj[1]-.04)**2; ro = 1/N2_V
    d.arc = ARC_KV*I_L*ARC_MS/1000; d.dT = d.arc*1000/(d.Vj*1.17*.743); d.dp = 101.3*d.dT/293; d.near = d.arc*1000/(10*(bj[1]-.04)**2*1.17*.743); d.rest = 21*math.exp(-3); check(d.rest <= DUCT_O2, 'Ducts of the bars and gap of the round lead: three changes with nitrogen leave at most 2 % oxygen, %', round(d.rest, 1)); d.metres = 4.0
    d.kJ, d.kE = 3*2*(d.gap+d.Vj)*ro, 3*d.Ve*ro; d.lJ, d.lE = DUCT_LEAK*2*(d.gap+d.Vj)*ro, DUCT_LEAK*d.Ve*ro; cyl = lambda k, l: math.ceil((k+30*l)/N2_KG/4)*4; d.nJ, d.nE = cyl(d.kJ, d.lJ), cyl(d.kE, d.lE)
    s = o.sw = N(rooms=4, kg=SW_NET*math.log(20.9/SW_O2)*ro*1.1); s.n = math.ceil(s.kg/N2_KG); s.o2 = 20.9*math.exp(-s.n*N2_KG*N2_V/1.1/SW_NET); s.o2max = 20.9*math.exp(-s.n*N2_KG*N2_V/SW_NET); s.vent = s.n*N2_KG*N2_V/60/40*1e4; check(s.o2max >= 10 and s.o2 <= SW_O2, 'Switch rooms: nitrogen brings the oxygen down to 12.5 % and leaves at least 10 % for a person who is still inside, %', f'{s.o2:.1f}, {s.o2max:.1f}')
    # 24 V supply
    n = {c: len(FP.places()[c]['GO'])+sum(q[0] == c for q in FP.units()) for c in ('OXU', 'OXL')}; v = o.v = N(n=n, w={c: k*W_DET for c, k in n.items()}); v.one = sum(v.w.values()); v.A = v.one/24.; L = {c: max(CR.plen(p) for t, p, q in wires() if t.startswith(p_)) for c, p_ in (('OXU', '24V-17'), ('OXL', '24V-32'))}; v.L = L; v.drop = {c: v.w[c]/24.*(L[c]+78/2)*2*3.08e-3 for c in n}
    check(all(24*.95-q >= 20.4 for q in v.drop.values()), 'Oxygen rooms: 24 V at the last detector with one supply for the whole room, 6 mm2, V at least 20.4', ', '.join(f'{24*.95-q:.1f}' for q in v.drop.values())); return o
# ------------------------------------------------ power, points, words for other files
DEV_W = dict(AS=60., VF=12., BD=10., GO=3., S=.5, H=.5)
def alarm_w(): return {c: sum(DEV_W[k]*sum('switch room' not in p[3] for p in L) for k, L in P.items()) for c, P in places().items()}
def loads():
    """what this file needs on the ship's own net"""
    w = alarm_w(); r = lambda v: math.ceil(v*1.25/50)*.05          # battery charging 25 %
    return [('DPS-32-J', 'Supply 24 V with battery: detectors of the jump drive hall and nitrogen of the ducts', '', 32, r(w['JMP']+60), 120, 1, 'life safety', 'A', 'no'), ('DPS-32-ES', 'Supply 24 V with battery: detectors of the energy hall, starboard', '', 32, r(w['ENS']), 120, 1, 'life safety', 'A', 'no'), ('DPS-32-EP', 'Supply 24 V with battery: detectors of the energy hall, port', '', 32, r(w['ENP']), 120, 1, 'life safety', 'B', 'no')]+[(f'DPS-23-O{s}', f'Supply 24 V with battery: oxygen detectors of both oxygen rooms, side {s}; one is enough for all', '', 23, r(calc().v.one), 120, 1, 'life safety', s, 'no') for s in 'AB']+[('DPS-32-SW', 'Supply 24 V with battery: detectors and nitrogen valves of the four switch rooms', '', 32, r(4*SW_W), 120, 1, 'life safety', 'B', 'no'), ('PA-23-J', 'Pre-action valve, control cab of the jump drive hall', '', 23, .1, 120, 1, 'life safety', 'B', 'no')]
def tags(kind):
    L = HOSE if kind == 'FH' else EXT; return [(f'{kind}-{c}-{i+1}', c, p) for c, P in L.items() for i, p in enumerate(P)]
if __name__ == '__main__':
    o = calc(); [print(k, vars(v) if isinstance(v, N) else v) for k, v in vars(o).items() if k != 'D']; print({c: {k: len(v) for k, v in P.items()} for c, P in places().items()}); print(alarm_w()); L = loads(); [print(q) for q in L]; print('kW', sum(q[4] for q in L))
