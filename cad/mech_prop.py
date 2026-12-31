"""Halls V08 to V13: propellant halls, oxygen rooms, shield tank tunnel and cistern. Leaks, air, pressures, cooling machines for the tanks, places and pipes. The drawings are in mech_props.
Sizes from source/halls.py. Places and pipes are tested against the ship model on both sides, and every run of this set against the doors of the halls."""
import math, functools, collections, numpy as np, basis as B, mech_model as MM, mech_cryo as CY, mech_big as BG
from mech_model import N, Point, LineString, box, size_pipe, KW_CHW
from shapely.geometry import Polygon
from shapely.ops import unary_union
H = CY.H; PR, OX, SH, CI, HE = H.PROP, H.OXY, H.SHIELD, H.CIST, H.HEAT
# ---------------------------------------------------------------- assumed, printed on the sheets
CODE = .00508                                                             # m3/s for each m2 of floor: 1 cfm/ft2 of NFPA 55 and NFPA 2, to be checked against the code
HOLE, CD, MIX = 2.5, .62, 1.25                                           # mm2: a torn gasket, 25 mm long and 0.1 mm wide; flow factor; factor for uneven mixing
LFL, PRE, TRIP, O2_HI, O2_LO, O2_AIR = .04, .004, .010, .235, .195, .2095
RHO_H2, RHO_O2, HHV = .0838, 1.331, 141.8                                # kg/m3 at 20 degC and 101 kPa; MJ/kg, all heat of burning on the catalyst with the water condensed
P_CABIN, HELD = 101.3, 5.                                               # kPa; min that 0.4 % may last before the feed valves shut
LIQ = (.10, .05)                                                        # m of liquid oxygen on the floor: dump opens, dump shuts
DUMP_VOTE = 'The dump opens only if two of three level sensors read 0.10 m, or (*) one healthy sensor reads it and the others are faulty. Faulty sensors alone never open it: alarm, and by hand with two keys.'
ROOM_P = (2., -6.)                                                     # kPa over the ship in an oxygen room: alarm; valves behind the relief valves shut
NEVER = 'Power off never takes the exhaust fans, the detectors, the safety lights and the voice alarm.'
def steps():
    """the one table of the gas steps for the sets C, M, F, P and E: {gas: [(step, limit, vote, what happens, within, chain)]}"""
    D = size(); h, u = D.H2, D.O2U; pc = lambda v: f'{v*100:.1f} %'
    return dict(H2=[('Notice', '0.1 %', 'one detector', 'Pipe to the heat exchanger hall shuts. Notice at the BAS: which detector', '15 s', 'BAS'),
        ('Alarm', pc(PRE), 'one detector', f'Alarm, voice and strobes, exhaust full, {h.q:.1f} m3/s. Valves stay as they are', '15 s', 'hard wire'),
        ('Alarm lasts', f'{pc(PRE)} for {HELD:.0f} min', 'two of three', 'Valves of the hall shut. Power stays on', '5 s', 'hard wire'),
        ('One alone', pc(TRIP), 'one detector', 'Alarm only. The button at the panel trips by hand', '-', 'person'),
        ('Trip', pc(TRIP), 'two of three', 'Valves of the hall shut in 5 s, pumps stop, manifold opens to the vent, power off in 1 s', '1 s, 5 s', 'hard wire')],
      O2=[('Alarm', pc(O2_HI), 'one detector', f'Alarm, voice and strobes, fans full, {u.q:.1f} m3/s. Exchange with deck 23 shuts', '15 s', 'hard wire'),
        ('Trip', pc(O2_HI), 'two of three', 'Oxygen valves shut in 5 s, pumps stop, header opens to the vent, power off in 1 s', '1 s, 5 s', 'hard wire'),
        ('Low', pc(O2_LO), 'one detector', 'Alarm, voice and strobes. Nitrogen or helium has leaked in. Breathing sets only', '15 s', 'hard wire'),
        ('Liquid', f'{LIQ[0]:.2f} m on the floor', 'two of three', 'Tank valves of the room shut, fans stop', '5 s', 'hard wire'), ('Dump', f'{LIQ[0]:.2f} m on the floor', 'two that read it, or *', f'Dump line opens, shuts again under {LIQ[1]:.2f} m. Never in a dock or in air. Faulty sensors alone never open it: alarm, then two keys', '5 s', 'hard wire'),
        ('Entry again', f'under {pc(O2_HI)}', 'all, for 15 min', 'Reset by hand at the panel, with a key', '15 min', 'person')])
LIGHT, PUMPS, IDLE = 3., 3., .25                                         # W/m2 of floor on each level; kW of small drives; part of the full flow in normal service
SP = dict(H2=(900., 'ducts 330, grilles and dampers 120, filter 200, catalyst 170, coil 80'), O2=(500., 'ducts 170, grilles and dampers 90, filter 200, coil 40'))
U_WALL = .30                                                              # W/m2K of the walls to the next halls
CRACK, DP = .02, dict(H2=-25., O2=-15., lock=10., tunnel=5., cist=-10.)                # m2 of cracks at the shut doors of a hall; Pa against the hall or corridor next to it
FIRE_KW, SOOT, EXT, DH = 500., .10, 8.7, 25.                             # design fire of cables and lining; kg soot a kg; m2/g; MJ/kg
T_TANK, T_IN, GLASS_K, GLASS_T, HOLE_W = 18., B.T_DB[1], .19, .15, .10   # degC of the shield water; W/mK and m of the tunnel glass (acrylic); m: width of the hole of the flood example
VISIT = dict(H2=10, O2=6, tunnel=20, cist=10)
DECKN = lambda z: 23-round(z/4)
def _hall(gas, key, name, no, area, vol, tanks, deck, sides, inv, heat_in):
    h = N(gas=gas, k=key, name=name, no=no, area=area, vol=vol, people=VISIT[gas], n=sides); T = [t for t in CY.tanks() if t.gas == gas and t.hall[1:3] in tanks]; h.tank_kw = [sum(t.q for t in T if t.hall[1:3] == s)/1000 for s in tanks]
    p = max(t.p_lim for t in T)-P_CABIN; rho = CY.SAT[gas][0][2]; h.dp = p+rho*9.81*inv/1000; h.leak = CD*HOLE*1e-6*math.sqrt(2*rho*h.dp*1000); r = RHO_H2 if gas == 'H2' else RHO_O2; h.leak_v = h.leak/r
    h.need = h.leak_v*(1-TRIP)/TRIP*MIX if gas == 'H2' else h.leak_v*(1-O2_HI)/(O2_HI-O2_AIR)*MIX; h.code = CODE*area; h.q = .5*math.ceil(max(h.need, h.code)/.5); h.hole_max = HOLE*h.q/h.need; h.kg = lambda c: c*vol*r if gas == 'H2' else (c-O2_AIR)/(1-c)*vol*r
    h.sp = SP[gas][0]; from mech_plant import FAN_EFF, motor; h.duty, h.fans = 2, 3; h.fan_q = h.q/2; h.fan_kw = h.fan_q*h.sp/FAN_EFF/1000; h.motor = motor(h.fan_kw); h.idle_kw = h.fan_q*2*IDLE*h.sp*IDLE**2/FAN_EFF/1000
    h.ach = h.q*3600/vol; h.warm = heat_in+h.idle_kw+h.people*(B.PERSON_S+B.PERSON_L)/1000; h.cool = max(0., h.warm-min(h.tank_kw)); h.dp_room = DP[gas]; h.xfer = 10*math.ceil(.827*CRACK*math.sqrt(abs(DP[gas]))*1000*1.2/10); k = FIRE_KW/1000/DH*SOOT*1000*EXT*600/vol; h.see = 8/k; h.pipe = size_pipe(max(h.cool*1.1/KW_CHW, MM.Q_MIN_W)); h.chw = h.cool*1.1/KW_CHW; return h
@functools.lru_cache(None)
def size():
    """everything that has a number"""
    from mech_plant import FAN_EFF, motor
    D = N(); O = Polygon(PR['outer']); tv = sum(math.pi*r*r*2*t+2/3*math.pi*r**3 for _, _, r, t in PR['tanks']); D.O = O
    D.H2 = _hall('H2', 'PRH', 'Propellant hall', 32, O.area, O.area*(PR['top']-PR['floor'])-tv, ('10', '11'), None, 2, PR['tanks'][0][3]*2+PR['tanks'][0][2], 3*O.area*LIGHT/1000+PUMPS)
    a = 2*OX['hx']*(OX['y1']-OX['y0']); T = [t for t in CY.tanks() if t.gas == 'O2']; vb, vd = 3*4/3*math.pi*8.5**3, 9*math.pi*6.4**2*15
    D.O2U = _hall('O2', 'OXU', 'Upper oxygen room', 21, a, a*(OX['up'][1]-OX['up'][0])-vb, ('12',), None, 1, 17., a*LIGHT*1.5/1000+PUMPS); D.O2L = _hall('O2', 'OXL', 'Lower oxygen room', 32, a, a*(OX['low'][1]-OX['low'][0])-vd, ('13',), None, 1, 24., a*LIGHT/1000+PUMPS)
    h = D.H2; h.burn = h.leak*HHV*1000; h.line_kg = lambda d: math.pi/4*d*d*CY.SAT['H2'][0][2]; h.rise = h.burn*3600/(h.vol*1.2*1.006); h.tcat = h.leak_v/h.q*RHO_H2*HHV*1e6/1.2/1006
    for k in (D.O2U, D.O2L): k.days = k.kg(O2_HI)/(B.PEAK_ABOARD*B.O2_PERSON); k.n2 = k.vol*(O2_HI/O2_AIR-1)*1.165; k.turn = k.vol/(k.xfer/1000)/86400
    D.O2L.below = (D.O2L.tank_kw[0]-D.O2L.idle_kw)*1000/(U_WALL*(2*a+2*(2*OX['hx']+OX['y1']-OX['y0'])*(OX['low'][1]-OX['low'][0])))
    D.lock = 10*math.ceil(.827*2*CRACK/2*math.sqrt(DP['lock']-DP['H2'])*1000*1.2/10)
    # machines that keep the tanks from boiling
    b = CY.total(); M = []; R_, G, T0 = 2.077, 1.667, CY.T_REJ
    for gas, tag, z, q, n in (('H2', 'S', 'V10', sum(t.q for t in CY.tanks() if t.hall[:3] == 'V10')/1000, 2), ('H2', 'P', 'V11', sum(t.q for t in CY.tanks() if t.hall[:3] == 'V11')/1000, 2), ('O2', 'U', 'V12', D.O2U.tank_kw[0], 1), ('O2', 'L', 'V13', D.O2L.tank_kw[0], 1)):
        m = N(gas=gas, tag=tag, hall=z, q=q, n=n); m.cap = 2.5*math.ceil(q*CY.RESERVE/n/2.5); m.kw = m.cap/b[gas].cop; m.run = q/b[gas].cop; m.cyc = CY.cycle(gas); m.flow = m.cap*n/m.cyc.q; m.lo, m.hi = m.flow/(200/(R_*T0)), m.flow/(1600/(R_*T0)); pk = lambda v, u: next(p for p in MM.PIPES if math.pi/4*(p[1]/1000)**2*u >= v) if any(math.pi/4*(p[1]/1000)**2*u >= v for p in MM.PIPES) else MM.PIPES[-1]; m.plo, m.phi = pk(m.lo, 25.), pk(m.hi, 15.); m.rej = m.run+q; m.cw = (m.kw*n+m.cap*n)/(4.18*10); m.scw = size_pipe(m.cw); M.append(m)
    D.M = M; D.run = sum(m.run for m in M); D.rej = sum(m.rej for m in M); D.kw = sum(m.kw*m.n for m in M); D.cold = sum(m.q for m in M)
    # shield tank
    t = D.tun = N(people=VISIT['tunnel']); DY, DR = SH['dome']; r = 2.25; ye = SH['y1']-8; ang = math.pi+2*math.asin(1/r); L = (DY-.94*DR-SH['y0'])+(ye-DY-.94*DR); sec = r*r/2*(ang-math.sin(ang)) if ang < 2*math.pi else 0; cap = DR
    t.L = SH['y1']-SH['wall']; t.floor = L*4.0+math.pi*DR*DR+8*9.; t.glass = L*ang*r+2*math.pi*DR*DR; t.vol = L*sec+2/3*math.pi*DR**3+8*9*3.2+4*1.92*2.6; t.q = 10*math.ceil((t.people*B.OA_PERSON+t.floor*B.OA_AREA)/10); t.gain = t.people*B.PERSON_L/1000/MM.HFG*1e6/(1.2*t.q); t.dew = MM.dew(MM.W_ROOM+t.gain); t.dew0 = MM.dew(MM.W_ROOM); t.u = 1/(1/8+GLASS_T/GLASS_K+1/300); t.to_water = t.glass*t.u*(T_IN-T_TANK)/1000; t.heat = t.people*B.PERSON_S/1000
    t.glass_t = T_IN-(T_IN-T_TANK)*t.u/8; t.sp = 220.; t.kw = t.q/1000*t.sp/FAN_EFF/1000; t.motor = motor(t.kw); t.ach = t.q*3.6/t.vol; t.d = next(p for p in (.16, .2, .25, .315, .4) if t.q/1000/(math.pi/4*p*p) <= 6.)
    co2 = .022; t.co2_h = t.vol*(.02-.001)/(t.people*co2); wz = SH['z1']-1.2; t.head = wz-SH['deck']; A = math.pi/4*HOLE_W**2; t.pw = 9.81*t.head; t.fill0 = t.vol/(CD*A*math.sqrt(2*9.81*t.head)); t.q_flood = CD*A*math.sqrt(2*9.81*t.head)
    V, tm = 0., 0.                                                            # water in the shut tunnel, the air above is pressed together
    while V < t.vol*.98:
        p = P_CABIN*t.vol/(t.vol-V)-P_CABIN; dpw = t.pw-p
        if dpw < .5: break
        V += CD*A*math.sqrt(2*dpw)*10; tm += 10
        if V/t.vol > .25 and 't_knee' not in t: t.t_knee = tm; t.p_knee = p
    t.part = 1-P_CABIN/(P_CABIN+t.pw)
    # cistern
    c = D.cis = N(people=VISIT['cist'], area=2*CI['hx']*(CI['y1']-CI['y0']), hgt=CI['z1']-CI['z0']); c.vol = c.area*c.hgt; c.top = CI['z1']-1.7; c.take = c.area*(c.top-CI['z0'])-96*math.pi*.6**2*(c.top-CI['z0']); c.q = 8.; c.t1 = c.vol/c.q/3600; c.sp = 300.; c.kw = c.q/2*c.sp/FAN_EFF/1000; c.motor = motor(c.kw); c.fill = [(m, c.take/m/60, c.take/m/60/10.) for m in (25, 60, 120, 240)]; c.o2_h = (O2_AIR-O2_LO)*c.vol/(c.people*.025*1.5)
    return D
# ---------------------------------------------------------------- places, starboard; port is the mirror
UNIT = dict(HXU=(73.7, -262., 24., 2.6, 8.4, 3.0), HCB=[(73.7, -263.4, 0., 2.4, 2.6, 3.2), (73.7, -259.9, 0., 2.4, 2.6, 3.2)], HHC=[(79., -364.6, -24., 2.6, 5.8, 3.0), (79., -373.6, -24., 2.6, 5.8, 3.0)],
            OHC=[(40.9, -375.6, -24., 2.2, 2.4, 2.2), (40.9, -372.2, -24., 2.2, 2.4, 2.2)], OXU=(-21., -297., 8., 5.0, 1.3, 2.4), OXL=(19.6, -298.6, -36., 5.0, 1.3, 2.4), OCB_U=(-14.5, -297., 8., 1.6, 1.3, 2.4), OCB_L=(29.5, -298.35, -36., 1.6, 1.3, 2.4), TUF=(20.4, -390., 39., 1.6, .9, 1.4))      # x, y, z of the floor, size x, y, height
DUCT_D, STUB, HEZ = 1.2, .45, 33.0; Z_OXR = -27.7; DROPS = (-33., -27.4, -14.5, -7.25, 0., 8.0, 14.5, 27.4, 33.)      # header over the hoist space of the pumps OP-32, free up to -28.4; x of the pipes that take the air from the floor of the lower oxygen room
FAN_HEAD = ['tag', 'what', 'stands in', 'x', 'y', 'z underside', 'size x', 'size y', 'size z', 'connection', 'who brings it']
def fans():
    """{tag: (x, y, z of the underside, size x, y, z, what, where it stands, connection)} fans of the halls that had a row in the loads but no place: the three fans of each air unit are cells side by side in the unit, under its exhaust duct; a lock fan hangs on the end of its pipe in the heat exchanger hall; the entry fans of the cistern stand in pairs in the lower engine plant"""
    o = {}; x, y, z, dx, dy, dh = UNIT['HXU']; w = dx/3
    for sd, sx in (('S', 1), ('P', -1)):
        for i in range(3): o[f'HXF-17-{sd}{i+1}'] = (sx*(x-dx/2+w*(i+.5)), y, z+.2, w, 1.4, 2.6, 'Roof exhaust fan of a propellant hall', f'fan cell {i+1} of unit HXU-17-{sd}', 'exhaust main HXR on top of the unit; air back through the unit to the supply duct HXS')
    for k, u, no in (('OXU', 'U', 21), ('OXL', 'L', 32)):
        x, y, z, dx, dy, dh = UNIT[k]
        for i in range(3): o[f'OXF-{no}-{u}{i+1}'] = (x+.95+.62*i, y, z+.1, .62, dy-.1, 2.2, 'Floor exhaust fan of an oxygen room', f'fan cell {i+1} of unit {k}-{no}', 'exhaust main OXR from the floor at the unit; air back through the unit to the supply duct OXS')
    for dk, z in ((17, 22.8), (32, -19.5)):
        for sd, sx in (('S', 1), ('P', -1)): o[f'LKF-{dk}-{sd}'] = (sx*40.5, -304.85, z-.2, .4, .5, .4, 'Fan of a lock', 'heat exchanger hall, on the wall to the halls', 'pipe LKS, 200 round, through the wall to the lock')
    for i in range(4): sx = 1 if i < 2 else -1; o[f'CVF-35-{i+1}'] = (sx*23.4+(-.9 if i % 2 == 0 else .9), -392.6, -37.6, 1., 1.2, 1., 'Entry fan of the cistern, '+('supply' if i < 2 else 'exhaust'), 'lower engine plant, under the roof by the cistern wall', ('supply' if i < 2 else 'exhaust')+' duct CV'+('S' if i < 2 else 'E')+', 900 round, through the wall')
    return o
def fan_hits():
    """fans that leave their unit or stand in the ship model: []"""
    bad = []
    for t, (x, y, z, dx, dy, dh, *_) in fans().items():
        k = {'HXF': 'HXU', 'OXF': 'OXU' if '-U' in t else 'OXL'}.get(t[:3])
        if k: ux, uy, uz, ex, ey, eh = UNIT[k]; ok = abs(abs(x)-abs(ux))+dx/2 <= ex/2+1e-6 and abs(y-uy)+dy/2 <= ey/2+1e-6 and uz <= z and z+dh <= uz+eh and (k == 'HXU' or x*ux > 0); ok or bad.append((t, 'outside', k))
        else: m = ('heat_s' if x > 0 else 'heat_p') if t[:3] == 'LKF' else 'plant_l'; c = BG.hits(m, (x-dx/2, y, z+dh/2), (x+dx/2, y, z+dh/2), dy, dh); c and bad.append((t, m, c))
    return bad
def fan_rows():
    """schedules/M_fan_places.csv: the fans of fans(), and for the smoke fans of the heat exchanger halls (schedules/M_smoke_fans.csv) the two flanges of the wet filter that set F has not reached yet"""
    import csv, os; o = [(t, q[6], q[7], *(f'{v:.2f}' for v in q[:6]), q[8], 'M') for t, q in fans().items()]; f = f'{MM.HERE}/schedules/M_smoke_fans.csv'
    for r in csv.DictReader(open(f)) if os.path.exists(f) else ():
        if '-HEH' in r['fan']: x, y, z = (float(r[k]) for k in ('x', 'y', 'z middle of the fan')); o.append((r['fan'], 'Smoke fan with wet filter WF'+r['fan'][3:], r['hall'], f'{x:.2f}', f'{y:.2f}', f'{z-.8:.2f}', '1.60', '1.60', '1.60', f'water of the wet filter, flange at z {z-1.5:.2f}; drain of the wet filter, flange at z {z-2.7:.2f}', 'F'))
    return o
OPEN_FANS = [('Carbon dioxide extract fans CXF-29-1A and B of the cold store have no place and no duct', 'The extract blows into the exhaust main of the air unit of 24EM02, 40 m away on deck 24. The way through the corridor of deck 24 is not laid out', 'M'),
             ('Smoke fans SXF-29-LA and LB of the lobby of deck 29 have no place', 'No list gives them a place and set F draws no wet filter for them. Whether a lobby fan of 1.5 kW needs a wet filter is open', 'M, F'),
             ('Wet filters of the smoke fans SXF-23-HEH1A, 1B, 2A, 2B have no water and no drain', 'Set F draws filters at 34 fans, not at these four. Places and flanges: schedules/M_fan_places.csv', 'F'),
             ('Wet filters of 15 pairs of smoke fans SXF: the rows stay open in the audit of ends', 'Set F has drawn water and drain to the filters WF of fan A and fan B of each pair. The audit looks for one pair of pipes named after the two fans together, without A or B, and finds none', 'Lead'),
             ('Steam outlets of the tank halves, RCL-N and RCL-S', 'Drawn as routes STO and STR. The audit of ends has this row fixed as open and does not read the routes', 'Lead')]
def wall(y):
    """x of the outer wall of a propellant hall at y"""
    P = [p for p in PR['outer'][1:]]; return next(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(P, P[1:]) if a[1] <= y <= b[1])
SPINE = [(73.7, -262.), (60., -262.)]; SPINE_A, SPINE_F = [(60., -262.), (60., -296.5)], [(60., -262.), (60., -236.), (49., -218.5)]
STUBS = [(60., y) for y in (-294., -284., -276., -268., -260., -244., -238.)]+[(54.5, -227.25), (50.2, -220.4)]
def rack(k): return [(78.9, -300.), (78.9, -291.), *[(wall(y)-1.0, y) for y in (-285., -276., -269.)], (wall(-262.6)-1.0, -267.), (wall(-262.6)-1.0, -262.6)]      # square through the tie TB1
LEV = dict(chf=5.0, chr=5.35, hhp=5.7, hlp=6.15, xfer=6.65)
FL_C = (((-362.4, -371.4), (-365.028, -374.028)), ((-366.8, -375.8), (-364.173, -373.173)))      # y of the flanges of the compressors HHC, starboard and port: high pressure, return
COLD_D = dict(H2=.22, O2=.15)                                              # m, vacuum jacket of a cold helium pipe
CIRC = dict(V10=(('BIG JOAN',), ('MIDDLE JOAN', 'LITTLE JOAN')), V11=(('HENRY I',), ('HENRY II',)), V12=(('Ball 8',), ('Ball 1', 'Ball 9')), V13=(tuple(f'Drum {i}' for i in (6, 7, 8, 9)), tuple(f'Drum {i}' for i in (1, 2, 3, 4, 5))))      # tanks on the first and on the second cold turbine
def cold_h2(sx):
    """four cold mains of a propellant hall, starboard: both cold boxes feed the same four, circuit 1 to the big tank, circuit 2 to the others"""
    o = []; XH, XR = 75.2, 75.55; big, mid, lit = ((x, y, t_+r*.5-.1) for x, y, r, t_ in PR['tanks'])
    F = (((74.308, -262.562), None, (73.092, -260.738), None, 4.5, -260.1), ((74.308, -263.778), None, (73.092, -259.522), None, 4.8, -260.55), ((73.7, -262.386), -262.2, (73.7, -260.914), -261.1, 3.9, -259.65), ((73.7, -263.954), -264.15, (73.7, -259.346), -259.16, 4.2, -259.35))      # flange of box 1, step aside, the same of box 2, height of the main, y of the upright: 1 in, 1 back, 2 in, 2 back
    F = tuple(((a[0] if sx > 0 else 147.4-a[0], a[1]), s if sx > 0 else None, (b[0] if sx > 0 else 147.4-b[0], b[1]), q if sx < 0 else None, z, yr) for a, s, b, q, z, yr in F)      # the machines are not mirrored: over one box the pipe of coil 2 steps round coil 1
    for n, (a, st, b, sb, z, yr) in enumerate(F):
        ya, yb = st or a[1], sb or b[1]; o.append([(*a, 3.2), (*a, z), *([(a[0], ya, z)] if st else []), (XH, ya, z)]); o.append([(*b, 3.2), (*b, z), *([(b[0], yb, z)] if sb else []), (XH, yb, z)]); ys = (ya, yb, yr); o.append([(XH, min(ys), z), (XH, max(ys), z)]); zt = HEZ+.25*(n < 2)
        if n < 2: x = big[0]+2.1+.4*n; o.append([(XH, yr, z), (XR, yr, z), (XR, yr, zt), (x, yr, zt), (x, big[1], zt), (x, big[1], big[2])])
        else:
            i = n-2; x = mid[0]+2.7+.4*i; ye = mid[1]+.8*i; yt = mid[1]-.8+1.6*i; o.append([(XH, yr, z), (XR, yr, z), (XR, yr, zt), (x, yr, zt), (x, ye, zt), (x, ye, mid[2])])      # the branch passes the DN 800 vent of the tank (set P), one pipe on each side
            if sx > 0: o.append([(x, yt, zt), (lit[0]+2.1+.4*i, yt, zt), (lit[0]+2.1+.4*i, lit[1], zt), (lit[0]+2.1+.4*i, lit[1], lit[2])])
    return o
def cold_o2(k):
    """four cold mains of an oxygen room behind the tanks, and two pipes to every tank"""
    o = []; bx, by, bz, *_, dh = UNIT['OCB_'+k]; zf = bz+dh; F = ((bx-.322, by-.362), (bx-.322, by+.282), (bx, by-.456), (bx, by+.376))
    if k == 'U':
        ym = -299.3; r = 8.75; yc, zc = -288.6, 20.5      # beside the posts of the gallery
        for n, ((x, y), z) in enumerate(zip(F, (17.0, 17.4, 17.8, 18.2))):
            X_ = (1.2,) if n < 2 else (-24.8, 27.2); o.append([(x, y, zf), (x, y, z), (x, ym, z)]); o.append([(min(x, *X_), ym, z), (max(x, *X_), ym, z)]); [o.append([(q, ym, z), (q, yc-math.sqrt(r*r-1.2**2-(z-zc)**2), z)]) for q in X_]
    else:
        ym, yb = -297.6, -297.2
        for n, ((x, y), z) in enumerate(zip(F, (-23.8, -24.2, -23.0, -23.4))):
            X_ = (-21.75, -7.25, 7.25, 21.75) if n < 2 else (-29., -14.5, 0., 14.5, 29.); zt = -17.4 if n < 2 else -28.4; e = -.3 if n % 2 == 0 else .3; X_ = [q+e for q in X_]
            o.append([(x, y, zf), (x, y, z), (x, ym, z)]); o.append([(min(x, *X_), ym, z), (max(x, *X_), ym, z)]); [o.append([(q, ym, z), (q, yb, z), (q, yb, zt), (q, -295.2, zt)]) for q in X_]
    return o
def circuits():
    """[(hall, circuit, tanks, heat kW, what the turbine gives with all boxes on duty kW, K in)]"""
    o = []; T = {t.name: t for t in CY.tanks()}
    for m in size().M:
        c = m.cyc
        for i, L in enumerate(CIRC[m.hall]): o.append((m.hall, i+1, L, sum(T[t].q for t in L)/1000, m.cap*m.n*(c.s1 if i == 0 else 1-c.s1), c.T1 if i == 0 else c.T2))
    return o
def self_hits():
    """cold and warm helium pipes against each other and against the other new pipes of these halls"""
    import mech_lines as LI; P = [(t, nm, np.array(a, float), np.array(b, float), d, i) for i, (t, nm, p, d) in enumerate(pipes()) for a, b in zip(p, p[1:]) if math.dist(a, b) > .01]; bad = []
    for u in range(len(P)):
        t, nm, a, b, d, i = P[u]
        if not t.startswith('HE '): continue
        for v in range(len(P)):
            t2, n2, p, q, e, j = P[v]
            if i == j or (t2.startswith('HE ') and v < u) or (np.minimum(a, b)-d > np.maximum(p, q)+e).any() or (np.maximum(a, b)+d < np.minimum(p, q)-e).any(): continue
            g = LI.seg(a, b, p, q)-d/2-e/2
            if g < -.005 and not (t == t2 and nm == n2 and min(LI.seg(a, a, p, q), LI.seg(b, b, p, q), LI.seg(p, p, a, b), LI.seg(q, q, a, b)) < .2): bad.append((round(g*1000), t, nm, t2, n2, [round(float(x), 2) for x in (*a, *b)], [round(float(x), 2) for x in (*p, *q)]))
    return bad
@functools.lru_cache(None)
def pipes():
    """[(tag, system, points, diameter)]"""
    D = size(); o = []; od = lambda p: p[2]/1000 if len(p) == 3 and isinstance(p[2], float) and p[2] > 5 else MM.PIPE_OD[p[0]]; add = lambda *a: o.append(a); U = UNIT
    for sx, m, t in ((1, D.M[0], 'S'), (-1, D.M[1], 'P')):
        X = lambda P: [(sx*x, y, z) for x, y, z in P]; h = D.H2; cx, cy, cz, dx, dy, dh = U['HXU']
        add('HXR', 'exhaust air', X([(cx, cy, cz+dh), (cx, cy, 32.4), (60., cy, 32.4)]), DUCT_D); add('HXR', 'exhaust air', X([(60., cy, 32.4), (60., -296.5, 32.4)]), .95); add('HXR', 'exhaust air', X([(60., cy, 32.4), (60., -236., 32.4), (49., -218.5, 32.4)]), .8)
        for x, y in STUBS: add('HXR', 'exhaust air', X([(x, y, 32.4+.4), (x, y, 35.6)]), STUB)
        xd = 72.6; yd = cy-dy/2-.9; add('HXS', 'supply air', X([(cx, cy-dy/2, 25.6), (cx, yd, 25.6), (cx, yd, -33.6)]), DUCT_D); add('HXS', 'supply air', X([(cx, yd, -33.6), (76.95, -276.5, -33.6), (78.0, -286., -33.6), (78.6, -297.6, -33.6)]), .8); add('HXS', 'supply air', X([(cx, yd, -33.6), (72.6, -262., -33.6), (72.6, -249., -33.6), (62.6, -236.8, -33.6)]), .8)
        d1 = MM.PIPE_OD[h.pipe[0]]+.05
        for i, (nm, k) in enumerate((('chilled water flow', 'chf'), ('chilled water return', 'chr'))): xs = 81.4-.24*i; ys = -356.-.24*i; add('CHW PRH', nm, X([(xs, ys, 2.6-.2*i), (79.3, ys, 2.6-.2*i), (79.3, ys, LEV[k]), (79.3, -304., LEV[k]), *[(x, y, LEV[k]) for x, y in rack(0)[:-1]], (rack(0)[-1][0], -263.9+.3*i, LEV[k]), (75.9, -263.9+.3*i, LEV[k]), (75.9, -263.9+.3*i, 25.2), (cx+dx/2, -263.9+.3*i, 25.2)]), d1)
        side = 0 if sx > 0 else 1
        for i, (nm, k, p, y0) in enumerate((('helium high pressure', 'hhp', m.phi, -358.2), ('helium return', 'hlp', m.plo, -357.5))):
            xm, zm = 79.3-.45*i, -20.1-.4*i; zc = (3.28, 3.56)[i]; ye = min(FL_C[side][i]); xe = (72.95, 73.435)[i]
            add('HE PRH', nm, X([(xm, ye, zm), (xm, y0, zm), (xm, y0, LEV[k]), (79.3, y0, LEV[k]), (79.3, -304., LEV[k]), *[(x, y, LEV[k]) for x, y in rack(0)[:-1]], (rack(0)[-1][0], -263.2, LEV[k]), (75.6, -263.2, LEV[k]), (75.6, -261.9+.55*i, LEV[k]), (75.6, -261.9+.55*i, zc), (xe, -261.9+.55*i, zc)]), p[2]/1000)
            for y in FL_C[side][i]: add('HE PRH', nm, X([(xm, y, zm), ((78.38, 79.62)[i], y, zm), ((78.38, 79.62)[i], y, -21.0)]), p[2]/1000)
            xo, xi, ro, ri = (72.95, 74.5, 73.435, 73.965) if sx > 0 else (74.5, 72.95, 73.965, 73.435)      # high pressure and return over box 1, box 2
            W_ = (((xo, -261.9), (xo, -263.778), (ro, -263.778)), ((xi, -261.9), (xi, -259.522), (ri, -259.522))) if i == 0 else (((ro, -261.35), (ro, -262.562)), ((ri, -261.35), (ri, -260.738)))
            for w_ in W_: add('HE PRH', nm, X([*[(x, y, zc) for x, y in w_], (*w_[-1], 3.2)]), p[2]/1000)
        add('XFR PRH', 'exhaust air', X([(cx+.6, cy-dy/2, 25.0), (cx+1.9, cy-dy/2, 25.0), (cx+1.9, cy-dy/2-.35, 25.0), (cx+1.9, cy-dy/2-.35, LEV['xfer']), *[(x, y, LEV['xfer']) for x, y in rack(0)[::-1][2:]], (78.9, -303.8, LEV['xfer'])]), .2)
        for q in cold_h2(sx): add('HE TANK', 'helium cold', X(q), COLD_D['H2'])
    # oxygen rooms: from the lobby of deck 23, never from the hydrogen side
    for key, hh, zu, zp in (('OXU', D.O2U, 8., 10.75), ('OXL', D.O2L, -36., -33.3)):
        ux, uy, uz, dx, dy, dh = U[key]; d1 = MM.PIPE_OD[hh.pipe[0]]+.05; up = zu > 0; e = 1 if up else -1; xs = -7.4 if up else -7.75
        for i, nm in enumerate(('chilled water flow', 'chilled water return')) if hh.cool > 0 else ():
            x0 = (-5.95, -5.53)[i]; y1 = -270.05-.45*i; zz = 5.0+.35*i+(0 if up else .7); xr = xs-(.15*i if up else .15*i); yv = -280.6; zr = 33.4 if up else -5.2
            if up: P = [(x0, -270.05, zz), (x0, y1, zz), (xr, y1, zz), (xr, yv, zz), (xr, yv, 10.7+.2*i), (xr-1.7, yv, 10.7+.2*i), (xr-1.7, -294.9+.2*i, 10.7+.2*i), (ux-1.9+.4*i, -294.9+.2*i, 10.7+.2*i), (ux-1.9+.4*i, uy+.2, 10.7+.2*i), (ux-1.9+.4*i, uy+.2, uz+dh)]
            else: xm = -6.2+.25*i; P = [(x0, -270.05, zz), (x0, y1, zz), (xr, y1, zz), (xr, -276.5, zz), (xm, -276.5, zz), (xm, -279.2, zz), (xm, -279.2, -5.0-.2*i), (xm, -296.0-.5*i, -5.0-.2*i), (ux+.4*i, -296.0-.5*i, -5.0-.2*i), (ux+.4*i, uy+.3, -5.0-.2*i), (ux+.4*i, uy+.3, uz+dh)]
            add(f'CHW {key}', nm, P, d1)
        for i, nm in enumerate(('supply air', 'exhaust air')):
            yy = -285.+1.2*i+(0 if up else 3.0); xv = -6.1; add(f'XFR {key}', nm, [(-7.2, yy, 3.4), (xv, yy, 3.4), (xv, yy, 9.6 if up else -4.9)], .2)
    ux, uy, uz, dx, dy, dh = U['OXU']; a = lambda nm, P, d: add('OXR' if nm[0] == 'e' else 'OXS', nm, P, d)
    a('exhaust air', [(-36.2, -299.05, 9.4), (37.5, -299.05, 9.4)], .8); a('exhaust air', [(ux+1.8, -299.05, 9.4), (ux+1.8, uy-dy/2, 9.4)], .8); a('supply air', [(ux+1.5, uy+.4, uz+dh), (ux+1.5, uy+.4, 31.6)], .9); a('supply air', [(-37., uy+.4, 31.6), (37., uy+.4, 31.6)], .8)
    ux, uy, uz, dx, dy, dh = U['OXL']; a('exhaust air', [(DROPS[0], -296.4, Z_OXR), (DROPS[-1], -296.4, Z_OXR)], .8); [a('exhaust air', [(x, -296.4, Z_OXR), (x, -296.4, -35.8)], STUB) for x in DROPS]; a('exhaust air', [(ux+1.6, -296.4, Z_OXR), (ux+1.6, uy, Z_OXR), (ux+1.6, uy, uz+dh)], .8); a('supply air', [(ux-1.5, uy, uz+dh), (ux-1.5, uy, -8.2)], .9); a('supply air', [(-37., uy+.4, -8.2), (37., uy+.4, -8.2)], .8)
    m1, m2 = D.M[2], D.M[3]
    for m, k, zz, x0 in ((m1, 'U', 10.1, 38.1), (m2, 'L', -6.6, 38.1)):
        bx, by, bz, dx, dy, dh = U['OCB_'+k]; j = 0 if k == 'U' else 1
        zf = bz+dh; fx, fy = (bx+.14, by-.362), (bx+.14, by+.282); yo = U['OHC'][j][1]
        add('HE OXY', 'helium high pressure', [(41.6, yo-.86, -21.8), (41.6, yo-.86, -21.3), (38.1, yo-.86, -21.3), (38.1, yo-.86, zz), (38.1, -299.42, zz), (bx+.42, -299.42, zz), (bx+.42, -299.42, zf+.25), (bx+.42, fy[1], zf+.25), (*fy, zf+.25), (*fy, zf)], m.phi[2]/1000)
        add('HE OXY', 'helium return', [(40.22, yo-.229, -21.8), (40.22, yo-.229, -21.3), (38.4, yo-.229, -21.3), (38.4, yo-.229, zz+.35), (38.4, -299.2, zz+.35), (fx[0], -299.2, zz+.35), (fx[0], -299.2, zf+.25), (*fx, zf+.25), (*fx, zf)], m.plo[2]/1000)
        for q in cold_o2(k): add('HE OXY', 'helium cold', q, COLD_D['O2'])
    for sx in (1, -1):
        for z0, z1 in ((22.8, 26.3), (-19.5, -33.9)): add('LKS', 'supply air', [(sx*40.5, -304.6, z0), (sx*40.5, -301.2, z0), (sx*40.5, -301.2, z1), (sx*40.5, -298.4, z1)], .2)      # locks between the halls: air of the heat exchanger hall, inside the 3 m thick wall
    for sx, nm in ((1, 'supply air'), (-1, 'exhaust air')): add('CVS' if sx > 0 else 'CVE', nm, [(sx*23.4, -391.5, -37.1), (sx*23.4, -382.6, -37.1)], .9)
    for t, q in fans().items():
        if t[:3] == 'CVF': sx = 1 if q[0] > 0 else -1; add('CVS' if sx > 0 else 'CVE', 'supply air' if sx > 0 else 'exhaust air', [(q[0], q[1]+q[4]/2, q[2]+q[5]/2), (sx*23.4, -391.5, -37.1)], .7)      # each fan to the duct through the wall
    x, y, z, *_ = U['TUF']; add('TUS', 'supply air', [(x, y, z+1.4), (x, y, 41.85), (17.15, y, 41.85), (17.15, -314.6, 41.85)], D.tun.d); add('TUR', 'return air', [(15.85, -386.9-1.2, 41.85), (15.85, -383.2, 41.85)], D.tun.d)
    return o
REG = [('prop_s', lambda p: p[0] > 42 and p[1] > -300), ('prop_p', lambda p: p[0] < -42 and p[1] > -300), ('heat_s', lambda p: p[0] > 37 and p[1] < -304 and not -354.7 < p[1] < -345.3), ('heat_p', lambda p: p[0] < -37 and p[1] < -304 and not -354.7 < p[1] < -345.3), ('oxy_u', lambda p: abs(p[0]) < 39 and -300 < p[1] < -278 and p[2] > 8), ('oxy_l', lambda p: abs(p[0]) < 39 and -300 < p[1] < -278 and p[2] < -4), ('shield', lambda p: -383.6 < p[1] < -306 and p[2] > 36 or -388 < p[1] < -384.4 and p[2] > 36), ('plant_u', lambda p: p[1] < -388 and p[2] > 31), ('plant_l', lambda p: p[1] < -388 and p[2] < -31), ('cistern', lambda p: -384 < p[1] < -304 and p[2] < -36)]
DECKS = dict(prop_s=(0., 24.), prop_p=(0., 24.), heat_s=(0.,), heat_p=(0.,), oxy_u=(24.,))
def pieces(a, b, step=.05):
    """parts of a line by the hall it runs in, without the walkway decks that it passes upright"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = max(2, int(L/step)); o = []; cur = None
    for i in range(n+1):
        p = a+(b-a)*i/n; m = next((k for k, f in REG if f(p)), None)
        if m and any(-.75 < p[2]-z < .35 for z in DECKS.get(m, ())) and abs(a[2]-b[2]) > .1: m = None
        if m != (cur and cur[0]): cur = [m, p, p] if m else None; m and o.append(cur)
        elif m: cur[2] = p
    return [q for q in o if np.linalg.norm(q[2]-q[1]) > .12]
def keepouts():
    """[(hall, box low, box high)] where the leaves of the hall doors slide: both sides of every opening of halls.WAYS, and the wide doors of the cold and the fore stores"""
    o = []; W, F_, G = .945, .915, 2.46
    for hall, p, n, _ in H.WAYS: p = np.array(p, float); n = np.array((*n, 0), float); u = np.array((-n[1], n[0], 0)); q = np.array([p+u*a-n*b+np.array((0, 0, c)) for a in (W+F_, -W-F_) for b in (0., .20) for c in (0., G)]); o.append((hall, q.min(0), q.max(0)))
    w, h = H.COLD['way']+.02, H.COLD['way_h']+.02
    for x, y in [(k*H.COLD['way_x'], H.COLD['y0']-1.4) for k in (1, -1)]+[(k*H.FORE['way_x'], H.FORE['y1']+1.6) for k in (1, -1)]: z = H.COLD['z0']; o.append(('wide door', np.array((x-2*w, y-.21, z)), np.array((x+2*w, y+.21, z+h))))
    return o
def door_hits(runs):
    """runs of this set that pass through the pocket or the opening of a hall door: [(hall, tag, system, place)]"""
    bad = []; K = keepouts(); g = lambda q, k: q.get(k) if isinstance(q, dict) else getattr(q, k, None)
    for q in runs:
        P = np.array(g(q, 'pts'), float); r = (g(q, 'd') or g(q, 'dia') or max(g(q, 'w') or 0, g(q, 'h') or 0))/2; lo, hi = P.min(0)-r, P.max(0)+r
        for hall, a, b in K:
            if (lo > b).any() or (hi < a).any(): continue
            for s, e in zip(P, P[1:]):
                n = max(1, int(np.linalg.norm(e-s)/.05)); rh = (g(q, 'd') or g(q, 'dia') or g(q, 'w') or 0)/2; rv = (g(q, 'd') or g(q, 'dia') or g(q, 'h') or 0)/2; v = np.array((rh, rh, rv)); X = s+(e-s)*np.linspace(0, 1, n+1)[:, None]
                k = ((X+v > a) & (X-v < b)).all(1)
                if k.any(): bad.append((hall, g(q, 'tag'), g(q, 'sys') or g(q, 'system'), [round(float(c), 2) for c in X[k][0]])); break
    return bad
TIE = dict(y=(-266.1, -264.9), z=((-6., -1.), (2.8, 18.)))      # tie TB1 of set S in both propellant halls, S-147B
def tie_sleeves():
    """[(tag, what, x, z, bare pipe mm, sleeve mm)] where chilled water and helium pass the tie: pipe, insulation 2 x 50, 2 x 40 for growth"""
    o = []
    for t, nm, P, d in pipes():
        for a, b in zip(P, P[1:]):
            if min(a[1], b[1]) < TIE['y'][0] and max(a[1], b[1]) > TIE['y'][1]:
                f = (-265.5-a[1])/(b[1]-a[1]); x, z = a[0]+f*(b[0]-a[0]), a[2]+f*(b[2]-a[2])
                if 70 < abs(x) < 80 and any(p < z < q for p, q in TIE['z']): o.append((t, nm, x, z, d*1000, 10*math.ceil((d*1000+100+80+1200*abs((b[0]-a[0])/(b[1]-a[1])))/10)))
    return o
def runs(run): return [run(nm, tag, pts, dia=d) for tag, nm, pts, d in pipes()]
def cells(q):
    """kW that the four generator cells (three run) give to the aft radiators over what these were laid out with: oil coolers, and chilled water with the work of the chillers"""
    import mech_sodium as SO; z = SO.size(); return z.cw-q.ext+z.chw*(1+1/q.cop)
def radiators(P):
    """what the aft radiators must give away with the new halls, and the two ways to close the gap: areas in m2 for both banks together, with the 10 % reserve of the design"""
    D = size(); q = P['aft']; b = CY.total(); net = (q.dark+q.sun)/1000; o = N(cap=q.a_bank*net, base=q.rej); o.spare = o.cap-o.base; o.prop = 2*D.H2.cool; o.oxy = D.O2U.cool+D.O2L.cool; o.halls = (o.prop+o.oxy)*(1+1/q.cop); o.mach = D.rej; o.now = o.base+o.halls; o.cells = cells(q); o.now += o.cells; o.need = o.now+o.mach; o.short = o.need-o.cap
    o.mach2 = b.H2.screen_kw+b.H2.q+b.O2.rej; o.save = b.H2.kw-b.H2.screen_kw; o.short2 = o.now+o.mach2-o.cap; a = lambda kw: max(0., 2*(kw*1.10/net-q.a_bank)); ln = lambda kw: math.ceil(kw*1.10/net/q.bank_w/q.pan_n*2)/2; o.area, o.area2 = a(o.need), a(o.now+o.mach2); wd = lambda kw: 2*math.ceil(kw*1.10/net/q.pan_n/q.pan_l/2); o.wid1, o.wid2 = wd(o.need), wd(o.now+o.mach2); o.len0, o.len1, o.len2 = q.pan_l, ln(o.need), ln(o.now+o.mach2); return o
# ---------------------------------------------------------------- one oxygen tank empties onto the floor
SPL = N(plate=25*7.85, ribs=100., c=380., h_film=120., dT_leid=35., wet=600., eps=.9, u_void=1.5, sink=.15, gap=5., t_gas=120., foam=.045, foam_t=.20, foam_c=130*600., pan=6*7.9, alpha=1.0e-5)
#   floor plate 25 mm and its ribs kg/m2 (not in the steel set yet), J/kgK of steel between 90 and 297 K, W/m2K boiling with a gas film, K where the film breaks down, s in which the whole floor passes that point, one place after the other, emissivity, W/m2K from the neighbours to a closed space under the floor,
#   part of wall and legs that stand in the liquid, kPa over the ship in the room, K of the gas at the vent, foam glass W/mK, m, J/m3K, stainless pan kg/m2, 1/K mean between 90 and 297 K
def spill(m, area, wall, fast=True, basin=False):
    """liquid oxygen m kg on the floor: hours until it is gone, kg/s of gas, hours until the bare floor is colder than -20 degC. fast: the space below and the walls stay at 24 degC; else both cool down and only get what comes through their other walls"""
    T0, Tb, L, s = 297., 90.2, 213.1e3, 5.67e-8; A = area*(1+SPL.sink); Ts = T0; Tw = T0; g = 0.; left = m; t = 0.; pk = 0.; brit = None; h1 = None; C = SPL.pan*SPL.c if basin else (SPL.plate+SPL.ribs)*SPL.c; Tf = np.full(20, T0); dx = SPL.foam_t/20; day1 = None; end = None; mean = []
    Cw = wall*200*SPL.c
    while left > 0 and t < 90*86400:
        d = Ts-Tb; qb = SPL.h_film*d if d > SPL.dT_leid else C*SPL.dT_leid/SPL.wet if d > .5 else 0.; dt = 5. if t < 2*3600 else 60.
        qu = 0.
        if basin:
            kf = SPL.foam/dx; f = np.concatenate(([kf*2*(Tf[0]-Ts)], kf*np.diff(Tf), [min(SPL.u_void if not fast else 5., kf*2)*(T0-Tf[-1])])); Tf = Tf+dt*(f[1:]-f[:-1])/(SPL.foam_c*dx); qu = f[0]
        else: qu = 1.52*max(T0-Ts, 0)**(4/3)+s*SPL.eps*(T0**4-Ts**4) if fast else SPL.u_void*(T0-Ts)
        if d <= SPL.dT_leid: qb = max(qb, qu)
        Ts = max(Tb, Ts+dt*(qu-qb)/C)
        qr = s*SPL.eps*(Tw**4-Tb**4)
        if not fast: Tw += dt*(U_WALL*wall*(T0-Tw)-qr*area)/Cw
        w = (qb*A+qr*area)/L; pk = max(pk, w); left -= w*dt; g += w*dt; t += dt
        if brit is None and Ts < 253.: brit = t/3600
        if h1 is None and t >= 3600: h1 = g
        if day1 is None and t >= 86400: day1 = g; end = w
    return N(h=t/3600, peak=pk, brit=brit, h1=h1, day=day1 or m, rest=end or w)
@functools.lru_cache(None)
def spills():
    """(room, kg, depth) with the three cases: bare floor fastest and slowest, basin with foam glass slowest"""
    D = size(); o = N(); T = CY.tanks()
    for k, v, hh in (('up', 'V12', 'up'), ('low', 'V13', 'low')):
        m = max(t.m for t in T if t.hall[:3] == v)*1000; a = D.O2U.area; z0, z1 = OX[hh]; wall = a+2*(2*OX['hx']+OX['y1']-OX['y0'])*(z1-z0); q = N(m=m, depth=m/1141.2/a, a=a); q.fast, q.slow, q.basin = spill(m, a, wall), spill(m, a, wall, False), spill(m, a, wall, False, True)
        p = (101.3+SPL.gap)*1000; q.flux = .75*.6847*p/math.sqrt(259.8*SPL.t_gas); q.vent = q.fast.peak/q.flux; q.vent_d = math.sqrt(q.vent/2*4/math.pi); q.vol = D.O2U.vol if k == 'up' else D.O2L.vol; q.t10 = 10e3*q.vol/(259.8*SPL.t_gas)/q.fast.peak; q.fan = D.O2U.q*101300/(259.8*SPL.t_gas); o[k] = q
    o.strain = SPL.alpha*(297-90.2); o.stress = o.strain*210e3; return o
def refuges():
    """[(tag, refuge)] of halls.py without the ones that set A has taken out of schedules/A_refuges.csv"""
    import csv, os; f = f'{MM.HERE}/schedules/A_refuges.csv'; keep = {r['Refuge'] for r in csv.DictReader(open(f, encoding='utf-8-sig'))} if os.path.exists(f) else None; return [(f'R{i+1}', q) for i, q in enumerate(H.REFUGES) if keep is None or f'R{i+1}' in keep]
def refuge_n(h): return sum(q['room'] for _, q in refuges() if q['hall'] == h)      # people that the refuges of a hall take
def cryo():
    """numbers of set P for the same halls: relief and dump of the oxygen rooms, a broken pane, the inlet of the cistern"""
    import plumb_cryo as PC; c = PC.calc(); stuck = {k: (P_CABIN+SPL.gap)*spills().up.fast.peak/(c.rr[k].q/2)-P_CABIN for k in ('up', 'lo')}; return N(rr=c.rr, dump=c.dump, basin=PC.SPILL.basin, stuck=stuck, pane=c.shield, cist=c.cist)
WAY_P = (8.3, OX['y1'], 9.5, 12.)       # door from the upper oxygen room to stairs P, sheet A-297: x, y, bottom and top
def hall_rows():
    """schedule of the new halls: hall, item, value"""
    D = size(); o = []; f = lambda v, n=1: f'{v:.{n}f}'
    for nm, h in (('V10', D.H2), ('V11', D.H2), ('V12', D.O2U), ('V13', D.O2L)): o += [(nm, a, b) for a, b in (('floor m2', f(h.area, 0)), ('air m3', f(h.vol, 0)), ('leak mm2', f(HOLE)), ('leak g/s', f(h.leak*1000)), ('air for the leak m3/s', f(h.need)), ('code flow m3/s', f(h.code)), ('exhaust m3/s', f(h.q)), ('normal m3/s', f(h.q*IDLE, 2)), ('largest hole held mm2', f(h.hole_max)), ('fans', f'{h.duty}+1 x {h.fan_kw:.2f} kW'), ('cooling kW', f(h.cool)), ('pressure Pa', f(h.dp_room, 0)), ('exchange L/s', f(h.xfer, 0)))]
    for m in D.M: o += [(m.hall, a, b) for a, b in (('cold boxes', f'{m.n} x {m.cap:g} kW'), ('helium compressors', f'{m.n} x {m.kw:.0f} kW'), ('heat to cooling water kW', f(m.rej, 0)), ('cooling water L/s', f(m.cw)))]
    s = spills(); o += [(v, a, b) for v, q in (('V12', s.up), ('V13', s.low)) for a, b in (('spill of one tank t', f(q.m/1000, 0)), ('spill gone, bare floor h', f'{q.fast.h:.0f} to {q.slow.h:.0f}'), ('spill gone, insulated basin h', f(q.basin.h, 0)), ('spill, gas at first kg/s', f(q.fast.peak, 0)), ('relief to space m2', f(q.vent, 2)))]
    t, c = D.tun, D.cis; return o+[('V08 tunnel', 'supply L/s', f(t.q, 0)), ('V08 tunnel', 'dew point degC', f(t.dew)), ('V09', 'entry air m3/s', f(c.q)), ('V09', 'coolant it can take m3', f(c.take, 0))]
def loads():
    """rows for loads_M: tag, name, room, deck, kW, volts, phases, essential, side, motor"""
    from mech_plant import FAN_EFF
    D = size(); o = []; r = lambda tag, nm, dk, kw, ess, side: o.append((tag, nm, '', dk, round(float(kw), 3), *((277, 1) if kw < .75 else (480, 3)), ess, side, 'yes'))
    for t in 'SP': [r(f'HXF-17-{t}{i+1}', 'Roof exhaust fan of a propellant hall, explosion-proof'+(', standby' if i == 2 else ''), 17, D.H2.fan_kw, 'life safety', ('A', 'B', 'A+B')[i]) for i in range(3)]
    for k, h in (('U', D.O2U), ('L', D.O2L)): [r(f'OXF-{h.no}-{k}{i+1}', f'Floor exhaust fan, {h.name.lower()}, oil-free'+(', standby' if i == 2 else ''), h.no, h.fan_kw, 'life safety', ('A', 'B', 'A+B')[i]) for i in range(3)]
    for m in D.M:
        nm = 'hydrogen' if m.gas == 'H2' else 'oxygen'; p = ('HHC' if m.gas == 'H2' else 'OHC')+'-29-'+m.tag; [r(f'{p}{i+1}' if m.n > 1 else p, f'Helium compressor, {nm} tanks {m.hall}', 29, m.kw, 'normal', 'AB'[i] if m.n > 1 else 'A') for i in range(m.n)]; r(p.replace('HC', 'WP'), f'Cooling water pump of the helium compressors, {m.hall}', 29, m.cw*200/1000/.60, 'normal', 'B' if m.tag == 'P' else 'A')      # both oxygen sets hang on the transformer TX-HC-A of set E
    [r(f'LKF-{dk}-{t}', 'Fan of the lock between propellant hall and oxygen room', dk, D.lock/1000*150/FAN_EFF/1000, 'life safety', 'A' if t == 'S' else 'B') for dk in (17, 32) for t in 'SP']; [r(f'TUF-13-{t}', 'Supply fan of the shield tank tunnel'+(', standby' if t == 'B' else ''), 13, D.tun.kw, 'essential', t) for t in 'AB']
    [r(f'CVF-35-{i+1}', 'Entry fan of the cistern, '+('supply' if i < 2 else 'exhaust')+', runs only with a permit', 35, D.cis.kw, 'normal', 'AB'[i % 2]) for i in range(4)]; return o
def check(D_, routes=None):
    """[(name, ok, text)]"""
    D = size(); b, n, ub, nu = model_hits(); h = D.H2; CY.check(); K = [dict(sys=s, tag=t, pts=p, d=d) for t, s, p, d in pipes()]; dh = door_hits(K); spare = D_.nac.kw-D_.nac.load; q = D_.plant['aft']; sp_ch = q.n_ch*q.ch_kw-q.block; m = lambda t: min(p[0] for tg, _, P, _ in pipes() if tg == t for p in P); ox = [abs(p[0]) for tg, _, P, _ in pipes() if tg[-3:] in ('OXU', 'OXL', 'OXY') or tg[:2] == 'OX' for p in P if p[1] > -304]; hy = [abs(p[0]) for tg, _, P, _ in pipes() if tg[-3:] in ('PRH', 'ANK') or tg[:2] == 'HX' for p in P if p[1] > -304]
    T = [('New halls: air units, cold boxes, compressors stand clear of the ship model', not ub, f'{nu} units {ub[:4] or ""}'), ('New halls: ducts and pipes clear the ship model, starboard and port', not b, f'{n} pieces {b[:4] or ""}'), ('Fans of the hall units, the locks and the cistern have a place clear of the ship model', not fan_hits(), f'{len(fans())} fans {fan_hits()[:3] or ""}'), ('New halls: no duct or pipe in the opening or pocket of a hall door', not dh, f'{len(keepouts())} doors {dh[:3] or ""}'),
         ('Propellant halls: roof exhaust keeps the named leak under 25 % of the lower limit', h.q >= h.need, f'{h.q:.1f} m3/s for {h.need:.1f}'), ('Oxygen rooms: floor exhaust keeps the named leak under 23.5 %', min(D.O2U.q-D.O2U.need, D.O2L.q-D.O2L.need) >= 0, f'{D.O2U.q:.1f} m3/s for {max(D.O2U.need, D.O2L.need):.1f}'), ('Chillers of the nacelle halls carry a propellant hall too', spare >= h.cool, f'{spare:.1f} kW spare for {h.cool:.1f}'), ('Aft chillers carry the oxygen rooms too', sp_ch >= D.O2U.cool+D.O2L.cool, f'{sp_ch:.0f} kW spare for {D.O2U.cool+D.O2L.cool:.1f}'),
         ('Pipes of the oxygen rooms stay inboard of 41.5 m, pipes of the propellant halls outboard of 43', max(ox) < 41.5 and min(hy) > 43, f'{max(ox):.1f} m and {min(hy):.1f} m'), ('Tunnel glass stays dry', D.tun.dew < T_TANK-2, f'dew point {D.tun.dew:.1f} degC, water {T_TANK:.0f}'), ('Fans on full flow in the halls: dew, 2 K under the glass', True, 'see M-239')][:-1]
    a = WAY_P; w = [(q[0], q[1]) for q in pipes() for p, e in zip(q[2], q[2][1:]) if min(p[0], e[0])-q[3]/2 < a[0]+1.0 and max(p[0], e[0])+q[3]/2 > a[0]-1.0 and max(p[1], e[1])+q[3]/2 > a[1]-1.2 and min(p[1], e[1])-q[3]/2 < a[1]+3.5 and min(p[2], e[2])-q[3]/2 < a[3] and max(p[2], e[2])+q[3]/2 > a[2]-1.5]; T.append(('Way out of the upper oxygen room to stairs P (A-297): no duct or pipe of this set in front of the door', not w, f'x {a[0]}, z {a[2]} to {a[3]:.0f} {w[:2] or ""}'))
    import mech_jump as MJ; oh = MJ.route_hits([q for q in pipes() if q[0][:3] == 'HE ' or q[0][:6] == 'CHW OX']); T += [('Helium pipes and chilled water of the oxygen rooms clear the runs of all other sets', not oh, str(oh[:4] or ''))]
    sh, C_ = self_hits(), circuits(); T += [('Helium pipes of the tank cooling clear each other and the ducts and pipes of the halls', not sh, str(sh[:4] or '')), ('Each cold turbine can carry the tanks on its coil', all(q[4] >= q[3]*1.05 for q in C_), f'{len(C_)} turbines, the fullest carries {max(100*q[3]/q[4] for q in C_):.0f} % of its cold'), ('Helium enters the tanks above the freezing point', all(q[5] > CY.FREEZE['H2' if q[0] < 'V12' else 'O2']+.8 for q in C_), ', '.join(f'{q[5]:.1f}' for q in C_)+' K')]
    if routes is not None: r = door_hits(routes); T.append(('Every run of this set stays out of the hall doors and their pockets', not r, f'{len(routes):,} runs, {len(keepouts())} doors {r[:3] or ""}'))
    return T
SLV_W = (-358.4, -354.15)      # y of the wall across the shield tank with its two pressure doors: the supply air of the tunnel passes both plates in welded sleeves, a valve that shuts by itself on each
def model_hits():
    bad = []; n = 0; U = UNIT; sl_ = tie_sleeves()
    for tag, nm, P, d in pipes():
        for a, b in zip(P, P[1:]):
            if any(t == tag and n_ == nm for t, n_, *_ in sl_) and min(a[1], b[1]) < TIE['y'][0] and max(a[1], b[1]) > TIE['y'][1]:      # through its sleeve in the tie
                at_ = lambda y: tuple(a[k]+(b[k]-a[k])*(y-a[1])/(b[1]-a[1]) for k in range(3)); s_ = 1 if b[1] > a[1] else -1; lo, hi = TIE['y'][0]-.15-d/2, TIE['y'][1]+.15+d/2; pc_ = [*pieces(a, at_(lo if s_ > 0 else hi)), *pieces(at_(hi if s_ > 0 else lo), b)]
            elif tag == 'TUS' and a[1] < SLV_W[0] and b[1] > SLV_W[1]: pc_ = [*pieces(a, (a[0], SLV_W[0]-.1, a[2])), *pieces((a[0], SLV_W[1]+.1, a[2]), b)]
            else: pc_ = pieces(a, b)
            for m, p, q in pc_: e = (q-p)/np.linalg.norm(q-p)*.06; n += 1; k = BG.hits(m, p+e, q-e, d, d); k and bad.append((tag, nm, m, [round(float(v), 2) for v in (*p, *q)], k))
    ub = []; nu = 0
    for k, u in U.items():
        for x, y, z, dx, dy, dh in (u if isinstance(u, list) else [u]):
            for sx in ((1, -1) if k in ('HXU', 'HCB', 'HHC') else (1,)):
                m = 'plant_u' if k == 'TUF' else next(r for r, f in REG if f((sx*x, y, z+1))); nu += 1; c = BG.hits(m, (sx*x-dx/2, y, z+.12+dh/2), (sx*x+dx/2, y, z+.12+dh/2), dy, dh-.1); c and ub.append((k, m, x, y, c))
    return bad, n, ub, nu
if __name__ == '__main__':
    D = size()
    for k in ('H2', 'O2U', 'O2L', 'tun', 'cis'): print(k, {a: (round(v, 4) if isinstance(v, float) else v) for a, v in D[k].items() if not callable(v)})
    for m in D.M: print({a: (round(v, 3) if isinstance(v, float) else v) for a, v in m.items()})
    print(D.run, D.rej, D.kw, 'kg to 1 % and 4 %', D.H2.kg(.01), D.H2.kg(.04), 'O2 kg to 23.5', D.O2U.kg(.235), D.O2L.kg(.235))
    import json; R_ = json.load(open(f'{MM.HERE}/routes/M.json')); print(len(keepouts()), 'doors', door_hits(R_)[:20], door_hits([dict(tag=t, sys=s, pts=P, d=d) for t, s, P, d in pipes()]))
    b, n, ub, nu = model_hits(); print(n, 'pieces', nu, 'units'); [print(q) for q in ub+b]
