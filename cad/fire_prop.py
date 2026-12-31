"""Fire protection of the halls V08 to V13: propellant halls (F-221, F-222), oxygen rooms (F-223), shield tank tunnel and cistern (F-224). Numbers, detectors and pipes; fire_prop_draw.py draws.
The tanks and the gas they give off come from plumb_cryo.py and schedules/mech_boiloff.csv."""
import functools, math, types
import plumb_types
import plumb_calc as PC, fire_calc as FC, route as R
from plumb_kit import check, ST
from shapely.geometry import Polygon, Point, LineString, box
import halls as HL
N = types.SimpleNamespace; PR, OX, SH, CI = HL.PROP, HL.OXY, HL.SHIELD, HL.CIST; BAR = .0979; OUTER = Polygon(PR['outer']); X = None
HALL_NEW = dict(prop='PRP', oxy_u='OXU', oxy_l='OXL', shield='SHD', cistern='CST')
TK = PR['tanks']; LFL = 4.; RHO_H2 = .0838; HEAT_H2 = 120.            # % by volume, kg/m3 at 20 degC, MJ/kg
Q_LEG, Q_PUMP = 10.2, 20.4                                            # L/min m2: steel in a fire, pumps with fuel, after NFPA 15
FLAME, T_STEEL = 100., 520.                                           # kW/m2 of a hydrogen flame that touches steel, assumed; K the steel may warm up
def sg_(L): return [(k*x, y, z) for k in (1, -1) for x, y, z in L]
def far(y): return OUTER.intersection(LineString([(0, y), (99, y)])).bounds[2]
both = lambda *P: [(k*x, y) for x, y in P for k in ((1, -1) if x else (1,))]
# oxygen detectors at the floor of the two oxygen rooms: on the walls, on the inner side of the legs of the balls, on the cradles. Three of them stand within 11.5 m of every place on the floor, so that two of three can decide
VOTE = dict(up=both((0.0, -279.6), (7.6, -291.1), (4.7, -282.2), (18.4, -286.1), (30.7, -295.0), (7.5, -298.4), (13.0, -298.4), (24.5, -298.4), (28.5, -298.4), (17.5, -279.6), (23.5, -279.6), (34.5, -279.6), (38.4, -289.0), (38.4, -283.6)),
            lo=both((0.0, -292.7), (14.5, -292.7), (29.0, -282.7), (7.25, -283.1), (21.75, -292.3), (2., -298.4), (20.0, -298.4), (34.0, -298.4), (9.5, -279.7), (13.0, -279.7), (28.0, -279.7), (33.0, -279.7), (38.4, -293.4), (38.4, -290.5)))
def third(k): return max(sorted(math.dist((x+.5, y+.5), p) for p in VOTE[k])[2] for x in range(-39, 39) for y in range(-300, -278))
def in_tank(x, y, d=.3): return any(math.dist((x, y), t[:2]) < t[2]+d for t in TK)
@functools.lru_cache(None)
def places():
    """{hall code: {kind: [(x, y, z, note)]}} of the detectors, strobes and hoses, both sides of the ship"""
    F, W0, W1 = PR['floor'], *PR['walk']; o = {}; q = lambda L, n: [(*p, n) for p in sg_(L)]
    beams = [PR['y0'], *[-296.+8*i for i in range(9)], -222.5, PR['y1']]; mid = [(a+b)/2 for a, b in zip(beams, beams[1:])]; roof = []
    for y in mid: x1 = far(y)-.8; n = max(1, math.ceil((x1-43.5)/8)); roof += [(43.5+(i+.5)*(x1-43.5)/n, y, 35.6) for i in range(n)]
    pumps = [(48.8, -281.5, F+3.4), (48.8, -252.5, F+3.4), (47., -231., F+3.)]; valves = [(t[0]-2.2, t[1], 35.6) for t in TK]; man = [(44.6, y, -27.9) for y in (-298., -266., -222.)]
    ST_ = [(42.35, y, z) for z in (F, W0, W1) for y in (-291., -274., -255., -238., -221.)]+[(far(y)-.4, y, z) for z in (F, W0, W1) for y in (-298., -266.6, -243., -228.)]
    o['PRP'] = dict(GH=q(roof, 'under the roof, one in each field between two beams')+q(pumps, 'over a pump')+q(valves, 'at the relief valves of a tank')+q(man, 'over the manifold'), GO=q([(44.4, y, z+1.5) for z in (F, W0, W1) for y in (-290., -247.)], 'at 1.5 m: too little oxygen'),
        IR=q([(43., -298.6, F+7), (far(-298.)-1., -298.6, F+7), (43., -256., F+7), (far(-266.)-1., -266., F+7), (43., -217., F+7), (43., -298.6, W0+6), (far(-298.)-1., -298.6, W0+6), (43., -217., W0+6), (43., -266., 32.), (far(-266.)-1., -266., 32.)], 'triple infrared, sees burning hydrogen'), H=q([(48.8, -281.5, F+3.2), (48.8, -252.5, F+3.2), (47., -231., F+2.8)], 'heat cable round a pump'), ST=[(*p, '185 cd') for p in sg_(ST_)],
        MS=q([(PR['way_x']-3.2, PR['y0']+.2, W0), (43.2, OX['way_y']+3.1, W1), (43.2, OX['way_y']+3.1, F), (46.2, -261., F), (46.2, -261., W0), (46.2, -261., W1)], 'at a door or the stair'))
    fl = lambda F_, L, d: [(x, y, F_+d) for x, y in L]; Fu, G = OX['up'][0], OX['walk']; Fl = OX['low'][0]
    o['OXU'] = dict(GO=[(*p, 'at 0.3 m over the floor') for p in fl(Fu, VOTE['up'], .3)]+[(*p, 'at 1.5 m on the gallery') for p in fl(G, [(-37.6, -294.), (0., -298.9), (37.6, -294.)], 1.5)], IR=[(k*38.4, y, Fu+13) for k in (1, -1) for y in (-299.3, -278.7)], AS=[(0., -279.4, G+2.4)], H=[], ST=[(x, y, z) for z in (Fu, G) for x in (-30., -10., 10., 30.) for y in ((-299.6,) if z == G else (-278.4,))], MS=[(k*37.6, OX['way_y']+3.1, G) for k in (1, -1)]+[(12., -286.2, Fu)])
    o['OXL'] = dict(GO=[(*p, 'at 0.3 m over the floor') for p in fl(Fl, VOTE['lo'], .3)]+[(*p, 'at 1.5 m in the aisle') for p in fl(Fl, [(-24., -298.4), (0., -298.4), (24., -298.4)], 1.5)], IR=[(k*38.4, y, -19.) for k in (1, -1) for y in (-299.3, -278.7)], AS=[(0., -299.4, -27.5)], H=[(k*24.6, -295.2, Fl+2.2) for k in (1, -1)], ST=[(x, -278.4, Fl) for x in (-32., -11., 11., 32.)], MS=[(k*37.6, OX['way_y']+3.1, Fl) for k in (1, -1)])
    x, dk = SH['x'], SH['deck']; o['SHD'] = dict(S=[(x, -374., dk), (x, -362., dk), (x, SH['dome'][0], dk), (x, -326., dk), (x, -310., dk)], ST=[(x+1.9, -368., dk), (x+7., SH['dome'][0], dk), (x+4.3, -310., dk)], MS=[(x-1.5, SH['y0']+.5, dk)], IR=[], GO=[], AS=[])
    o['CST'] = dict(BD=[(k*59.6, y, CI['z1']-3.6) for k in (1, -1) for y in (-369., -354., -334., -314.)], ST=[(-60+20*(i+.5), CI['y0']+20*(j+.5), CI['z0']) for i in range(6) for j in range(4)], MS=[(w-1.9, CI['y0']+.3, CI['z0']) for w in CI['ways']], GO=[(w, CI['y0']+2.5, CI['z0']+1.5) for w in CI['ways']])
    return o
def units():
    """the three gas sensors at the inlet of each exhaust unit of set M, M-236: [(hall code, kind, unit, x, y, z)], hydrogen in the two propellant halls, oxygen in the two oxygen rooms"""
    import mech_prop as MP; U = MP.UNIT; (x, y, z, dx, dy, dh), u, l = U['HXU'], U['OXU'], U['OXL']; g = (.4, .8, 1.2)
    return [('PRP', 'GH', f'HXU-17-{t}', k*x, y, z+dh+d) for k, t in ((1, 'S'), (-1, 'P')) for d in g]+[('OXU', 'GO', 'OXU-21', u[0]+1.8, u[1]-u[4]/2-d, 9.4) for d in g]+[('OXL', 'GO', 'OXL-32', l[0]+1.6, l[1], l[2]+l[5]+d) for d in g]
HOSE = dict(PRP=sg_([(48.4, -299.3, PR['floor']), (45.9, -270.2, PR['floor']), (44.4, -224.4, PR['floor']), (56.6, -299.3, 0.), (45.9, -270.2, 0.), (44.4, -224.4, 0.), (45.9, -270.2, 24.)]), OXU=[(k*36.2, -299.4, OX['walk']) for k in (1, -1)], OXL=[(k*38.6, -295.2, OX['low'][0]) for k in (1, -1)], SHD=[], CST=[])          # lower oxygen room: nothing on the foot of its aft wall, 78 degC with hot lead in the cistern, P-240
EXT = dict(PRP=sg_([(p[0], p[1]+1.2, p[2]) for p in ((44.4, -291., PR['floor']), (44.4, -251., PR['floor']), (56.6, -300.5, 0.), (44.4, -251., 0.), (45.9, -271.4, 24.), (44.4, -291., 24.))]), OXU=[(k*34.8, -299.4, OX['walk']) for k in (1, -1)]+[(10., -286.2, OX['up'][0])], OXL=[(k*38.7, -295.9, OX['low'][0]) for k in (1, -1)], SHD=[(SH['x']-1.5, SH['y0']+1.6, SH['deck']), (SH['x']-4., -310., SH['deck'])], CST=[(w+1.9, CI['y0']+.4, CI['z0']) for w in CI['ways']])
def leak(d_mm, p=700.):
    """liquid hydrogen through a round hole: kg/s, MW if it burns"""
    m = .6*math.pi/4*(d_mm/1000)**2*math.sqrt(2*70.83*p*1000); return m, m*HEAT_H2
IDN = {**{d: FC.pid(d) for d in ST}, 250: 254.5}; OD = {**{d: v[0]/1000 for d, v in ST.items()}, 250: .273}
WET_LEGS = 1/2          # part of the leg spray of a big tank that may stay after the rule of fire_water.py; counted and tested in fire_place.spray()
@functools.lru_cache(None)
def calc():
    import plumb_cryo as CR; P = CR.calc(); o = N(P=P); a = OUTER.area; o.area = a; o.V = a*(PR['top']-PR['floor'])-sum(math.pi*r*r*(2*t+r*2/3) for x, y, r, t in TK); o.alarm = .004*o.V*RHO_H2; o.trip = .01*o.V*RHO_H2; o.lfl = LFL/100*o.V*RHO_H2
    o.leaks = [(d, *leak(d), o.alarm/leak(d)[0], o.trip/leak(d)[0]) for d in (1, 3, 10, 25)]
    r, t = TK[0][2:]; n = 2*round(r*.55); h = abs(PR['floor'])-t-.9; o.legs = (n, h, n*4*.5*h); o.zone = (8., 5.); o.q1, o.q2 = o.legs[2]*Q_LEG*WET_LEGS, 0.; o.hose = FC.HOSE['EH1'][0]; o.Q = o.q1+o.q2+o.hose; o.min = 90; o.vol = o.Q*o.min/1000
    o.whole = 2*math.pi*r*2*t*Q_LEG; o.whole_vol = o.whole*o.min/1000; o.t_jacket = 7850*600*.010*T_STEEL/(FLAME*1000)/60; o.t_leg = 7850*600*.025*T_STEEL/(FLAME*1000)/60; o.drop = o.vol/P.shield.a*1000
    o.dn = next(d for d in (200, 250) if o.Q/60000/(math.pi*(IDN[d]/2000)**2) <= 4.5); o.v = o.Q/60000/(math.pi*(IDN[o.dn]/2000)**2); L = CR.plen(main(True)[0][1]); o.L = L; fr = FC.hazen(o.Q, IDN[o.dn])*(L*1.2+15); lv = P.shield.wl-LOW-o.vol/P.shield.a; g_ = FC.hazen(o.Q, IDN[o.dn]); up_ = lambda z: 2.+2.2+3.6+32.6-z; o.p = {z: (lv-(z+1.2))*BAR-(fr if z < -20 else g_*(up_(z)*1.2+12)) for z in (PR['floor'], *PR['walk'])}; o.p_leg = (lv+25.)*BAR-fr; o.fr = fr
    o.sills = dict(up=P.spill.up*1.1, lo=P.spill.lo*1.1)
    check(o.p_leg >= 3.5+SPARE, 'Propellant hall: leg spray by gravity, tank at its low alarm, bar at least 3.5 and 0.3 spare', round(o.p_leg, 2)); check(min(o.p[PR['floor']], o.p[0.]) >= 4.5+SPARE, 'Propellant hall: hoses on floor and deck 23 by gravity, low alarm, bar at least 4.5 and 0.3 spare', ', '.join(f'{o.p[z]:.2f}' for z in (PR['floor'], 0.)))
    o.third = {k: third(k) for k in VOTE}; check(max(o.third.values()) <= 11.5, 'Oxygen rooms: three detectors at the floor within 11.5 m of every place, m', f"{o.third['up']:.1f}, {o.third['lo']:.1f}")
    roof = [p for p in places()['PRP']['GH'] if p[2] > 35 and p[0] > 0 and 'roof' in p[3]]; o.nroof = len(roof); o.m2 = a/len(roof); check(o.m2 <= 90 and all(OUTER.contains(Point(p[:2])) for p in roof), 'Propellant hall: hydrogen detectors under the roof, m2 for each at most 90', round(o.m2)); w = 0.; D = [p[:2] for p in roof]
    for x in range(43, 81, 2):
        for y in range(-299, -213, 2):
            if OUTER.contains(Point(x, y)): w = max(w, min(math.dist((x, y), d) for d in D))
    o.reach = w; check(w <= 7.5, 'Propellant hall: no place under the roof further than 7.5 m from a hydrogen detector, m', round(w, 1))
    s = [p for p in places()['PRP']['ST'] if p[0] > 0 and p[2] == 0.]; dark = [(x, y) for x in range(43, 81, 2) for y in range(-299, -213, 2) if OUTER.buffer(-.4).contains(Point(x, y)) and not in_tank(x, y) and not any(math.dist((x, y), p[:2]) < 21.3 and not any(Point(t[:2]).buffer(t[2]-.5).intersects(LineString([(x, y), p[:2]])) for t in TK) for p in s)]; o.dark = dark; check(len(dark) == 0, 'Propellant hall: every place on a walkway level sees a strobe within 21.3 m past the tanks', 'yes' if not dark else str(dark[:6]))
    H_ = [p for p in HOSE['PRP'] if p[0] > 0]; o.reach_h = {z: max(min(math.dist((x, y), h[:2]) for h in H_ if h[2] == z) for x in range(43, 81, 2) for y in range(-299, -213, 2) if OUTER.contains(Point(x, y)) and not in_tank(x, y)) for z in (PR['floor'], 0.)}; return o
YA = -305.          # between the shield tank and the double wall
YEND = -223.          # y to which the main is sized: the far end of the row of tanks
def last_branch():
    """y of the last tee in the main along the pumps: the zone valve of tank 1 or the last refuge that drinks from it, on either side. The main ends there, with no dead leg behind it"""
    import json, os; f = os.path.dirname(os.path.abspath(__file__))+'/schedules/F_refuge_ways.json'; W = json.load(open(f)) if os.path.exists(f) else {}
    return min(YEND, max([PR['tanks'][0][1]+4.2]+[w['pts'][0][1] for w in W.values() if w['main'] in ('FW-15-S main', 'FW-15-P main') and abs(abs(w['pts'][0][0])-46.) < .01 and abs(w['pts'][0][2]+26.5) < .01]))
def main(full=False):
    """[(tag, points, DN or None)] of the starboard spray main: from a nozzle in the front wall of the shield tank, through the roof corner of the hall, down the aft wall and along the pumps to its last tee. full: to the end of the tanks, as it is sized"""
    F = PR['floor']; return [('FW-15-S main', [(53.6, SH['y1']-1., 36.8), (53.6, YA, 36.8), (53.6, YA, 32.6), (53.6, -299.4, 32.6), (53.6, -299.4, -26.5), (46., -299.4, -26.5), (46., YEND if full else last_branch(), -26.5)], None), ('FW-32-S hose', [(53.6, -299.4, 1.2), (56.6, -299.4, 1.2)], 65)]
XH, YH = 39., {1: -390., -1: -390.6}          # hose risers of the oxygen rooms: outside the reactor hall (wall x 34, sodium shaft x 34.3 to 36.7), through the upper engine plant
ZB, YV, YG, XR = 34.8, SH['y0']-2., -305., 37.4          # YA = YG: nothing runs along inside the double wall y -304 to -300 (S-143); hose main of the booster: height between the reactor hall and the shield tank, the space aft of the tank, the space forward of the reactor hall, its risers
LOW, SPARE = .02, .3          # m the shield tank may fall before LT-15-1 gives the alarm (the hydrogen valves may not open below it), bar that have to be left where only gravity gives the pressure
PUMP15 = ((2.6, -390.), (-2.6, -390.))                          # SBP-15-1 and 2 in the upper engine plant
def wet():
    """hoses and showers of the oxygen rooms and of deck 17: [(tag, points, DN)]. FW-15 hangs on the booster SBP-15, FW-32 on the main of the propellant hall"""
    G, L = OX['walk'], OX['low'][0]; o = [('FW-15 booster suction', [(0., SH['y0']+1., 36.8), (0., PUMP15[0][1], 36.8), (0., PUMP15[0][1], 33.)], 250), ('FW-15 pump header', [(PUMP15[0][0], PUMP15[0][1], 33.), (PUMP15[1][0], PUMP15[0][1], 33.)], 200), ('FW-15 hose main', [(PUMP15[0][0], PUMP15[0][1], 33.), (PUMP15[0][0], PUMP15[0][1], ZB)], 100)]          # nothing over the generator cells: the two hose risers go round the reactor hall
    for k, S in ((1, 'S'), (-1, 'P')):
        q = lambda *P: [(k*x, y, z) for x, y, z in P]; x0 = k*PUMP15[0][0]
        o += [(f'FW-15-{S} hose riser', [(PUMP15[0][0], PUMP15[0][1], ZB), *([] if k > 0 else [(PUMP15[0][0], YH[-1], ZB)]), *q((XH, YH[k], ZB), (XH, YG, ZB), (XR, YG, ZB))], 100), (f'FW-17-{S} hose', q((XR, YG, ZB), (45.9, YG, ZB), (45.9, YG, 33.7), (45.9, -298.2, 33.7), (45.9, -298.2, 28.), (45.9, -270.2, 28.), (45.9, -270.2, 25.2)), 80),
              (f'FW-17-{S} oxygen room', q((XR, YG, ZB), (36.2, YG, ZB), (36.2, -298.8, ZB), (36.2, -298.8, 28.), (36.2, -299.45, 28.), (36.2, -299.45, G+1.2)), 65), (f'EW-17-{S} shower', q((36.2, -299.45, 28.), (33.6, -299.45, 28.), (33.6, -299.45, G+2.3)), 32),
              (f'FW-32-{S} oxygen room', q((46., -299.4, -26.5), (46., -298.7, -26.5), (38.6, -298.7, -26.5), (38.6, -295.2, -26.5), (38.6, -295.2, L+1.2)), 65), (f'EW-32-{S} shower', q((38.6, -295.2, -30.), (38.6, -294.2, -30.), (38., -294.2, -30.), (38., -294.2, L+2.3)), 32)]
    return o
Q_HOSE, Q_SHOWER, NEED = 379., 76., 4.5          # L/min of one hose and of one shower, bar at the hose valve
def runs(): o = calc(); return [(t.replace('-S', '-S' if k > 0 else '-P'), [(k*x, y, z) for x, y, z in p], OD[dn or o.dn]) for k in (1, -1) for t, p, dn in main()]+[(t, p, OD[dn]) for t, p, dn in wet()]
def hoses(o, boost):
    """bar at the last hoses with two hoses and one shower open; boost = pressure the pump SBP-15-1 adds at that small flow"""
    import plumb_cryo as CR; Q = 2*Q_HOSE+Q_SHOWER; U = {t: (CR.plen(p), dn) for t, p, dn in wet()}; fr = lambda t, q: FC.hazen(q, IDN[U[t][1]])*(U[t][0]*1.2+4); lv = o.P.shield.wl-LOW-o.vol/o.P.shield.a; h = lambda z: (lv-z-1.2)*BAR
    up = fr('FW-15 booster suction', Q)+fr('FW-15 pump header', Q)+fr('FW-15 hose main', Q)+fr('FW-15-S hose riser', Q); n = N(Q=Q, up=up, boost=boost); n.p17 = h(PR['walk'][1])+boost-up-fr('FW-17-S hose', 2*Q_HOSE); n.oxu = h(OX['walk'])+boost-up-fr('FW-17-S oxygen room', Q); n.shu = n.oxu+1.2*BAR-2.3*BAR-FC.hazen(Q_SHOWER, IDN[32])*8
    n.rest = {k: v-boost for k, v in (('p17', n.p17), ('oxu', n.oxu))}; g = (lv+36.-1.2)*BAR; n.oxl = g-FC.hazen(o.hose, IDN[o.dn])*(70*1.2+15)-fr('FW-32-S oxygen room', Q); n.shl = n.oxl-1.1*BAR-FC.hazen(Q_SHOWER, IDN[32])*8
    check(min(n.p17, n.oxu, n.oxl) >= NEED, 'Hoses of deck 17 and of the two oxygen rooms: two hoses and a shower open, bar at least 4.5', f'{n.p17:.1f}, {n.oxu:.1f}, {n.oxl:.1f}'); check(min(n.shu, n.shl) >= 2.1, 'Emergency showers of the oxygen rooms: bar at least 2.1', f'{n.shu:.1f}, {n.shl:.1f}')
    P = [(t, OD[dn], a, b) for t, p, dn in wet() for a, b in zip(p, p[1:])]; bad = []
    for hh, (x, y, z), (a, b), w in HL.WAYS:
        for t, d, p, q in P:
            for i in range(81):
                u = [p[k]+(q[k]-p[k])*i/80 for k in range(3)]
                if abs((u[0]-x)*a+(u[1]-y)*b) < .4+d/2 and abs((u[0]-x)*-b+(u[1]-y)*a) < .96+.915+d/2 and z-d/2 < u[2] < z+2.7+d/2: bad.append((t, hh)); break
    check(not bad, 'Hose pipes of the oxygen rooms and of deck 17 stay out of the pockets of the hall doors', 'yes' if not bad else str(sorted(set(bad))[:4])); return n
def route_runs(): return [R.run('fire main', t, p, dia=d) for t, p, d in runs()]
def tags(kind, z=None):
    """[(tag, code, place)] of hoses or extinguishers"""
    out = []
    for c in HOSE:
        for i, p in enumerate((HOSE if kind == 'FH' else EXT)[c]): out.append((f'{kind}-{c}-{i+1}', c, p))
    return out
NAME = dict(PRP='Propellant halls', OXU='Upper oxygen room', OXL='Lower oxygen room', SHD='Shield tank tunnel', CST='Cistern')
def rows():
    """rows for the list of halls, F-214"""
    o = calc(); e = lambda *a: a; ox = 2*OX['hx']*(OX['y1']-OX['y0']); s = o.P.shield
    return [('Propellant halls, two', 'PRP', 'hydrogen', 2*o.area, 'spray on the legs of tanks 1 and 4, hoses', o.Q, o.min, o.vol, 'shield tank', 'F-221, concept'), ('Upper oxygen room', 'OXU', 'oxygen', ox, 'none on the liquid; hoses for people', None, None, None, 'booster SBP-15', 'F-223, concept'), ('Lower oxygen room', 'OXL', 'oxygen', ox, 'none on the liquid; hoses for people', None, None, None, 'main of the prop. hall', 'F-223, concept'), ('Shield tank tunnel', 'SHD', 'no fire load', s.floor, 'detectors, extinguishers', None, None, None, 'none', 'F-224, concept'), ('Coolant cistern', 'CST', 'empty, planks', 2*CI['hx']*(CI['y1']-CI['y0']), 'detectors, extinguishers', None, None, None, 'none', 'F-224, concept')]
if __name__ == '__main__':
    o = calc(); print({k: v for k, v in vars(o).items() if k != 'P'}); print({c: {k: len(v) for k, v in d.items()} for c, d in places().items()})
