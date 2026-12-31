"""Electrical design of the halls V08 to V13: propellant halls, oxygen rooms, shield tank with its tunnel, cistern. Numbers only: classified areas, lamps with a lux check, signs, circuits, trips, cooling of the tanks, bonding. The sheets are in elec_prop_draw.py.
Floors, walkways and what stands on them are cut out of the collision models by arch_fuel.py and arch_tanks.py (set A); doors, tanks and refuges come from source/halls.py."""
import os, csv, math, shapely, functools, collections, pickle, hashlib, numpy as np, arch_routes as RT, basis as B, arch_tanks as TK, arch_fuel as FU, halls as HL; from shapely.ops import polygonize; from types import SimpleNamespace as N; from shapely.geometry import Point, LineString, box; from shapely.ops import unary_union; from shapely import affinity, contains_xy
PR, OX, SH, CI = HL.PROP, HL.OXY, HL.SHIELD, HL.CIST; HERE = os.path.dirname(os.path.abspath(__file__)); SCH = f'{HERE}/schedules'; LLF, EM_AVG, EM_MIN, SIGN = .81, 10.8, 1.1, 30.
F0, W0, W1 = PR['floor'], *PR['walk']; ZTOP = PR['top']-3.; ROUND = 1.5                                  # Division 1: the top 3 m and 1.5 m round flanges, valves and vents
LAMP = {'P1': ('Floodlight, Class I Division 1 Group B, 24 V control', 5000, 45, 'Class I, Div. 1, Group B, T1'), 'P2': ('Floodlight, Class I Division 2 Group B', 8000, 60, 'Class I, Div. 2, Group B, T1'),
        'O1': ('Floodlight, stainless steel, sealed, no oil or grease', 8000, 60, 'IP66, clean for oxygen'), 'O2': ('The same, small, emergency', 3000, 24, 'IP66, clean for oxygen'),
        'T1': ('Rail light, looks down, dimmable', 600, 6, 'IP67'), 'T2': ('Post light 2.2 m, looks down, dimmable', 3000, 24, 'IP67'), 'C1': ('Floodlight on a column, sealed', 8000, 60, 'IP67'), 'C2': ('The same, emergency', 5000, 45, 'IP67')}
# area: hall, floor height, name, deck, collision model, target lux, height of the lamps over the floor, normal lamp, emergency lamp
AREA = {'PRF': ('PRP', F0, 'Propellant hall, floor', 32, 'prop_s', 100., 4.5, 'P2', 'P1'), 'PRL': ('PRP', W0, 'Propellant hall, lower walkway', 23, 'prop_s', 100., 3.6, 'P2', 'P1'), 'PRV': ('PRP', W0, 'Port hall, lower walkway and empty tank', 23, 'prop_p', 100., 3.6, 'P2', 'P1'), 'PRU': ('PRP', W1, 'Propellant hall, upper walkway', 17, 'prop_s', 100., 3.6, 'P2', 'P1'),
        'OUF': ('OXU', OX['up'][0], 'Oxygen room, upper, floor', 21, 'oxy_u', 100., 4.5, 'O1', 'O2'), 'OUG': ('OXU', OX['walk'], 'Oxygen room, upper, gallery', 17, 'oxy_u', 100., 3.6, 'O1', 'O2'), 'OLF': ('OXL', OX['low'][0], 'Oxygen room, lower', 32, 'oxy_l', 100., 4.5, 'O1', 'O2'),
        'SHT': ('SHD', SH['deck'], 'Shield tank, tunnel and end room', 13, 'shield', 100., .95, 'T1', 'T1'), 'SHM': ('SHD', SH['deck'], 'Shield tank, dome', 13, 'shield', 100., 2.2, 'T2', 'T2'), 'CIS': ('CST', CI['z0'], 'Cistern, floor', 35, 'cistern', 50., 5., 'C1', 'C2')}
BOTH = ('PRF', 'PRU')                         # the same on both sides of the ship; the lower walkway differs, one tank to port is empty and open
DOORS = [(x, y, z, n) for h, (x, y, z), n, t in HL.WAYS if h in ('prop', 'heat', 'plant_u', 'plant_l') and t in ('OXYGEN', 'PROPELLANT', 'SHIELD TANK', 'CISTERN')]+[(8.3, OX['y1'], OX['up'][0], (0, -1))]      # the last: way out of the upper oxygen room to stairs P, sheet A-297
def doors_at(z): return [d for d in DOORS if abs(d[2]-z) < 1]
def refs(z): from elec_refuges import refuge_list; return [(i+1, q) for i, q in refuge_list() if q['hall'] in ('prop', 'oxy_u', 'oxy_l', 'shield', 'cistern') and abs(q['p'][2]-z) < 1.5]
def exits(a):
    """places where the way out goes on: doors, stairs and refuges"""
    h, z = AREA[a][:2]; k = -1 if a == 'PRV' else 1; R = [(q['p'][0], q['p'][1], f'R{i}') for i, q in refs(z) if q['hall'] == {'PRP': 'prop', 'OXU': 'oxy_u', 'OXL': 'oxy_l', 'SHD': 'shield', 'CST': 'cistern'}[h] and (h != 'PRP' or q['p'][0]*k > 0)]; s = PR['stair']
    if h == 'PRP': return R+[(k*(s[0]+s[3])/2, s[4]-.8, 'stair')]+([(k*PR['way_x'], PR['y0']+.3, 'door')] if z == W0 else [])
    if h == 'OXU': return R+([(q*(OX['hx']-.3), OX['way_y'], 'door') for q in (1, -1)] if z == OX['walk'] else [(0., -298.6, 'stair'), (8.3, OX['y1']-.3, 'door')])
    if h == 'OXL': return R+[(q*(OX['hx']-.3), OX['way_y'], 'door') for q in (1, -1)]
    return R+([(SH['x'], SH['y0']+.3, 'door')] if h == 'SHD' else [(x, CI['y0']+.3, 'door') for x in CI['ways']])
def block(a):
    """what throws a shadow: the cut through the collision model 2 m over the floor. The glass of the tunnel throws none"""
    h, z, _, _, n = AREA[a][:5]; from elec_refuges import refuge_list; K_ = {i for i, _ in refuge_list()}; gone = unary_union([RT.shape(q).buffer(.3) for i, q in enumerate(HL.REFUGES) if i not in K_ and abs(q['p'][2]-z) < 1.5]); return None if h == 'SHD' else unary_union([l for l in TK.cut(n, 2, z+2.) if l.length > .2]).difference(gone)
def clear(R, a, b):
    """True where nothing stands between the points a and b"""
    if R is None: return np.ones(len(a), bool)
    return ~shapely.intersects(R, shapely.linestrings(np.stack([a, b], 1)))
def cist_cols():
    """[(x, y, half side)] of the brick round the columns of the cistern, source/build_cistern.py"""
    return [(x, y, 1.15 if abs(x) == CI['heavy'] else .65) for x in (-55.+10*i for i in range(12)) for y in (CI['y0']+5+10*j for j in range(8))]
def ground(a):
    """free floor of the area"""
    h, z, _, _, n = AREA[a][:5]
    if h == 'SHD': import arch_shield as AS; g = AS.TUNNEL.union(AS.ENDR); d = Point(SH['x'], SH['dome'][0]).buffer(SH['dome'][1]-.3); return g.intersection(d) if a == 'SHM' else g.difference(d)
    if h == 'CST': l = CI['lining']; return box(-CI['hx']+l, CI['y0']+l, CI['hx']-l, CI['y1']-l).difference(unary_union([box(x-q, y-q, x+q, y+q) for x, y, q in cist_cols()]))
    return FU.floor(n, z)[1]
def key():
    s = hashlib.sha1(open(__file__, 'rb').read().split(b'# ==== end of the lamps')[0]); s.update(open(f'{HERE}/../source/halls.py', 'rb').read()); s.update(repr([refs(z) for z in (F0, W0, W1, OX['up'][0], SH['deck'], CI['z0'])]).encode()); [s.update(open(f'{TK.SHIP}/interior_{n}_collider.glb', 'rb').read()) for n in sorted({q[4] for q in AREA.values()})]; return s.hexdigest()[:12]
_L = {}
def lamps():
    """{area: lamps [(x, y, z, type, emergency)], lux}. Greedy: each new lamp goes where it adds most to the dark places. Direct light only, lamps look straight down, tanks and columns throw shadows"""
    if _L: return _L
    f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'elec_prop_{key()}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    for a in AREA: _L[a] = solve(a)
    pickle.dump(dict(_L), open(f, 'wb')); return _L
def solve(a):
    h, z, nm, dk, n, lux, up, ln, le = AREA[a]; R = block(a); g = ground(a); g = g if R is None else g.difference(unary_union([q.buffer(.05) for q in polygonize(unary_union(R)) if q.area < 30.])); g = unary_union([q for q in getattr(g, 'geoms', [g]) if q.area > 3.]).difference(unary_union([RT.shape(q).buffer(.05) for _, q in refs(z)])); st = 1. if g.area > 250 else .5; x0, y0, x1, y1 = g.bounds; P = np.array([(x, y) for x in np.arange(x0+st/2, x1, st) for y in np.arange(y0+st/2, y1, st) if g.contains(Point(x, y))]); R is None or shapely.prepare(R); keep = unary_union([Point(d[0], d[1]).buffer(.95+.94) for d in doors_at(z)]+[Point(q['p'][0]+q['n'][0]*.5, q['p'][1]+q['n'][1]*.5).buffer(1.) for _, q in refs(z)]+[Point(x, y).buffer(.8) for x, y, k in exits(a) if k == 'stair'])
    if h == 'PRP' and z == F0: keep = keep.union(FU.d1(F0).buffer(.3))
    C = []
    if h == 'CST': C = [(x+q*(w+.12), y) for x, y, w in cist_cols() for q in (1, -1)]
    else:
        for q in getattr(g, 'geoms', [g]):
            e = q.buffer(-.12); [C.extend(tuple(r.interpolate(t).coords[0]) for t in np.arange(0, r.length, 1.5)) for p in getattr(e, 'geoms', [e]) if not p.is_empty for r in (p.exterior, *p.interiors) if r.length > 2]
        if a == 'SHM': C += [(SH['x']+r*math.cos(t), SH['dome'][0]+r*math.sin(t)) for r in (3.5, 4.5) for t in np.arange(0, 6.2, math.pi/8)]
    C = np.array([c for c in C if not keep.contains(Point(c))]); d2 = ((C[:, None]-P[None])**2).sum(2); K = up*up/(d2+up*up)**2/math.pi*LLF
    i_, j_ = np.nonzero(d2 < 45**2); m = clear(R, C[i_], P[j_]); K[d2 >= 45**2] = 0; K[i_[~m], j_[~m]] = 0
    dark = np.array([p for p, n_ in zip(P, (K > 0).sum(0)) if n_ < 8])      # a pocket that hardly any place at the walls can see gets a place of its own: behind the moved stair
    if len(dark): C = np.vstack([C, dark]); d2 = ((dark[:, None]-P[None])**2).sum(2); K2 = up*up/(d2+up*up)**2/math.pi*LLF; i_, j_ = np.nonzero(d2 < 45**2); m = clear(R, dark[i_], P[j_]); K2[d2 >= 45**2] = 0; K2[i_[~m], j_[~m]] = 0; K2[np.arange(len(dark)), [int(np.hypot(*(P-q).T).argmin()) for q in dark]] = 1/(up*up)/math.pi*LLF; K = np.vstack([K, K2])
    E = np.zeros(len(P)); out = []; used = np.zeros(len(C), bool)
    def grow(t, cap, done, em):
        nonlocal E; e = K*LAMP[t][1]
        while not done(E):
            gain = (np.minimum(E+e, cap)-np.minimum(E, cap)).sum(1); gain[used] = -1; i = int(gain.argmax())
            if gain[i] < 1e-3: break
            used[i] = True; E = E+e[i]; out.append((float(C[i][0]), float(C[i][1]), z+up, t, em))
    grow(le, 8*EM_MIN, lambda E: np.sort(E)[int(.0*len(E))] >= EM_MIN and E.mean() >= EM_AVG, True)
    if not (E.min() >= EM_MIN and E.mean() >= EM_AVG): grow(le, EM_MIN*1.2, lambda E: E.min() >= EM_MIN, True)
    em = E.copy(); grow(ln, 1.5*lux, lambda E: E.mean() >= lux and E.min() >= lux*.1, False); return N(lamps=out, area=float(g.area), em=(float(em.mean()), float(em.min())), lux=(float(E.mean()), float(E.min())), n=len(P), signs=signs(a, P, R, C))
def signs(a, P, R, C):
    """one sign at every door, stair and refuge; more on lamp posts until every place sees one within SIGN metres: [(x, y, what)]"""
    S = [e for e in exits(a)]; see = lambda x, y: (np.hypot(*(P-(x, y)).T) <= SIGN) & clear(R, np.tile((x, y), (len(P), 1)).astype(float), P); ok = np.zeros(len(P), bool)
    for e in S: ok |= see(e[0], e[1])
    V = None; C0 = C
    while not ok.all():
        if V is None: C = C0[::max(1, len(C0)//60)]; V = [see(*c) for c in C]
        if len(C) < len(C0) and not max((v & ~ok).sum() for v in V): C = C0; V = [see(*c) for c in C]      # the last corners: try every place
        i = max(range(len(C)), key=lambda i: (V[i] & ~ok).sum())
        if not (V[i] & ~ok).sum(): break
        ok |= V[i]; S.append((float(C[i][0]), float(C[i][1]), 'way'))
    return S, float(1-ok.mean())
# ==== end of the lamps
D_, ZH = .10, 5.2                                      # a bundle of steel conduits, outside
WZ = {('S', 'A'): (8.45, 3.42, 0), ('S', 'B'): (8.45, 3.56, 1), ('P', 'A'): (-7.55, 3.42, 0), ('P', 'B'): (-7.55, 3.56, 1)}      # x in the corridor of deck 23, height, place in the pair
def ways():
    """conduit bundles from the aft riser on deck 23 to the propellant halls and oxygen rooms, sides A and B apart: [(system, tag, points, w, h)]"""
    o = []; H = HL.HEAT; Y = HL.HALL['y1']
    for (h, s), (x, z, i) in WZ.items():
        q = 1 if h == 'S' else -1; yw = Y-.42-.16*i; xr = HL.HALL['hx']-.40-.16*i; yd = H['way_y'][1]+2.3+.16*i; xh = H['x0']+.40+.16*i; yh = H['fore'][1]-.40-.16*i; xp = PR['way_x']-3.8+.3*i
        o.append((f'power {s}', f'CH-PR{h}-{s}', [(x, -270.5, z), (x, yw, z), (q*xr, yw, z), (q*xr, yd, z), (q*xh, yd, z), (q*xh, yd, ZH), (q*xh, yh, ZH), (q*xp, yh, ZH), (q*xp, PR['y0']+.35, ZH)], D_, D_)); o.append((f'power {s}', f'CH-PR{h}-{s}/riser', [(q*xp, PR['y0']+.35, 30.), (q*xp, PR['y0']+.35, F0+2.6)], D_, D_))
        xo = q*(12.+.3*i); k = 'U' if h == 'S' else 'L'; zo, ze = (20., OX['walk']+2.9) if k == 'U' else (-6.5, OX['low'][0]+2.6); o.append((f'power {s}', f'CH-OX{k}-{s}', [(xo, yw, z), (xo, Y-.76, z), (xo, Y-.76, zo), (xo, OX['y0']+.35, zo), (xo, OX['y0']+.35, ze)], D_, D_))
    return o
# ---- classified areas
ZONE = [('Propellant halls V10, V11: roof', 'top 3.0 m, z +33 to +36', 'Division 1', 'B'), ('Propellant halls: flanges, valves, vents', '1.5 m round each, all levels', 'Division 1', 'B'), ('Propellant halls: pumps and tank covers', '1.5 m round each, on the floor', 'Division 1', 'B'), ('Propellant halls: the rest', 'whole hall, z -36 to +33', 'Division 2', 'B'),
        ('Inside pipes of the relief valves and vents', 'inside', 'Division 1', 'B'), ('Locks to the oxygen rooms, decks 17 and 32', 'held 10 Pa over both sides', 'none', '-'), ('Heat halls V06, V07 at the doors', 'hall behind them is 25 Pa lower', 'none', '-'),
        ('Oxygen rooms V12, V13', 'whole room', 'no Division', 'oxygen'), ('Shield tank tunnel, cistern', 'whole hall', 'none', 'wet')]
KIND = [('Normal lamps', 'sealed, no arcs', 'none allowed', 'T1'), ('Emergency lamps, exit signs', 'explosion-proof', 'explosion-proof', 'T1'), ('Exhaust fans HXF-17', '-', 'explosion-proof, no spark', 'T1'), ('Pump motors LP-32, sump pumps SU-32', 'totally closed', 'explosion-proof or purged X', 'T1'), ('Sensors, valve contacts, call points', 'intrinsically safe', 'intrinsically safe', 'T1'), ('Sockets, welding outlets', 'locked, dead without permit', 'none allowed', '-'), ('Telephones, horns, strobes, cameras', 'listed for Division 2', 'explosion-proof', 'T1'), ('Terminal boxes', 'sealed, no arcs', 'explosion-proof', '-'), ('Switches, contactors, breakers', 'none: deck 6 aft', 'none: deck 6 aft', '-')]
def borders():
    """every place where conduits pass a border of a classified area, with its seal: [(tag, side, from, to, x, y, z, seal)]"""
    o = []; n = 0
    for sy, t, P, w, h in ways():
        if t.endswith('/riser') or '-PR' not in t: continue
        x, y, z = P[-1]; n += 1; o.append((f'SF-23-{n}', sy[-1], 'Heat hall, hot bay', 'Propellant hall '+('starboard' if x > 0 else 'port'), round(x, 1), PR['y0'], z, 'poured seal in each conduit, within 3 m of the wall on the hall side; wall 2 h'))
    for sy, t, P, w, h in ways():
        if '-OX' in t: x, y, z = P[-1]; n += 1; o.append((f'SF-{"21" if "OXU" in t else "32"}-{n}', sy[-1], 'Reactor hall', 'Oxygen room, '+('upper' if 'OXU' in t else 'lower'), round(x, 1), OX['y0'], P[-2][2], 'gas-tight seal without oil or grease; wall 2 h; over the level of spilled liquid'))
    return o
# ---- what goes off at 1.0 % hydrogen and what stays
OFF = [('Normal lights', 'PRH-32-LN1, LN2', 'off', 'HB-06R'), ('Sockets, welding outlets', 'PRH-32-SO1, SO2', 'off', 'HB-06R'), ('Feed pump motors', 'LP-32-1 to 6', 'off', 'HB-06R'), ('Sump pumps', 'SU-32-3, 4', 'off', 'HB-06R'), ('Tank cooling of that hall', 'HHC-29, HWP-29', 'off', 'TX-HC-A, B'),
       ('Exhaust fans', 'HXF-17-S, P', 'stay, all three', 'LM-06R-A, B'), ('Lock fans', 'LKF-17, LKF-32', 'stay', 'LM-06R-A, B'), ('Emergency lights and signs', 'PRH-32-LE1 to 4', 'stay', 'LS-06R-A, B'), ('Gas alarm panel, sensors', 'GA-06-1', 'stay, on UPS', 'DU-06R'), ('Deluge valves', 'DV-32-1 to 6', 'stay, on UPS', 'DU-06R'), ('Valve panels in the heat halls', 'CP-32-1, 2', 'stay, on UPS', 'DU-06R'), ('Telephones, horns, strobes', 'sets T and F', 'stay', 'their own batteries')]
GAS = [('Hydrogen 0.4 %', 'one', 'Alarm'), ('Hydrogen 0.4 % for 5 min', 'two of three', 'Valves of the hall shut'), ('Hydrogen 1.0 %', 'two of three', 'Valves shut in 5 s, pumps stop, power off in 1 s'), ('Oxygen 23.5 %', 'one', 'Alarm'), ('Oxygen 23.5 %', 'two of three', 'Valves shut, pumps stop, power off'), ('Oxygen 19.5 %', 'one', 'Alarm')]      # one table for all sets
GAS_N = 'Power off never takes the exhaust fans, detectors, safety lights and voice. A faulty detector counts as tripped.'
# ---- bonding
def bonds():
    """[(part, number, place, bond, wire, ohm at most)]"""
    n = collections.Counter(r['tag'][:2] for r in csv.DictReader(open(f'{SCH}/P_cryo_tanks.csv')))
    return [('Hydrogen tanks HT-32-1 to 6', 6, 'at the legs, two sides', 'two straps each to the hull', '4/0 bare copper', '0.1'), ('Oxygen tanks OT-21, OT-32', 12, 'at the legs or cradles', 'two straps each to the hull', '4/0 bare copper', '0.1'), ('Outer jacket to inner pipe', 'each joint', 'at the bayonets and valves', 'strap over each flange', '6 AWG braid', '1'), ('Pipes at a wall', 'each pass', 'both sides of the wall', 'clamp to the ring', '2 AWG', '1'),
            ('Fill coupling, hydrogen', 2, 'hull, x 87, z -32', 'bond plug, proved before the valve opens', '2/0 flexible', '1'), ('Fill coupling, oxygen', 1, 'hull, under the lower room', 'bond plug, proved before the valve opens', '2/0 flexible', '1'), ('Vents and dumps overboard', 'each', 'at the hull', 'clamp to the hull at the outlet', '2/0', '0.1'), ('Walkways, stairs, rails', 'each 15 m', 'halls and rooms', 'strap to the ring', '6 AWG', '1'), ('Cold boxes, compressors, pumps', 'each', 'at the foot', 'strap to the ring', '2 AWG', '1'), ('Ducts and dampers', 'each joint', 'exhaust and supply', 'jumper over the soft joint', '6 AWG braid', '1'),
            ('Floor of the halls', 'whole', 'coating', 'conductive floor to the ring', '-', '1,000,000'), ('Door leaves', 'each leaf', 'hall doors', 'flexible braid', '6 AWG braid', '1')]
FILL = [('1', 'Couple the bond plug first. The hose comes after it.'), ('2', 'A monitor sends a small safe current through ship, plug and tender. Over 10 ohm the fill valves XV-32-15 to 18 stay shut.'), ('3', 'Couple the hose, purge it with helium, then open the valves.'), ('4', 'After the fill: valves shut, purge, hose off. The bond plug comes off last.')]
# ---- interlock of the large loads that may be left waiting, and of the oxygen pumps that shut them all out, and the load manager of the vehicle chargers
LOCK = [('52-HC-A', 'Tank cooling, starboard and oxygen', 'TX-HC-A, starboard heat hall'), ('52-HC-B', 'Tank cooling, port', 'TX-HC-B, port heat hall'), ('52-AF', 'Arc furnace FAB-23-AF1', 'TSG-B, deck 24'), ('52-HP', 'Pumps that empty a hangar bay HPD-38-1, 3.6 h a bay', 'TSG-B, deck 24'), ('52-OP-A', 'Oxygen pump OP-32-1, 1,700 kW: E-715', 'MSG-A, deck 6 aft'), ('52-OP-B', 'Oxygen pump OP-32-2, 1,700 kW: E-715', 'MSG-B, deck 6 aft')]
BATT = {'rover': 100., 'buggy': 20., 'crawler': 250., 'loader': 40.}; CH_EFF = .9        # kWh of the battery of one vehicle, assumed: the makers are not known
def charge():
    """[(vehicle, number, kW, kWh, h alone, h when all charge)]"""
    import elec_model as EM; return [(k, n, kw, BATT[k], BATT[k]/kw/CH_EFF, BATT[k]/kw/CH_EFF/EM.CHARGE_DF) for k, (n, kw) in EM.CHARGE.items()]
def points():
    """points for the controls set, in the columns of points_E.csv"""
    o = []; a = lambda *r: o.append(r)
    for t, n, w in LOCK: a(t, f'{n}: breaker closed', 'DI', '', 'two contacts: hard-wired to the interlock and to the power management'); a(t, f'{n}: request to run', 'DI', '', 'from the operator or the plant controls'); a(t, f'{n}: free to close', 'DO', '', 'given to one of the groups at a time; no signal means open')
    a('IL-23-1', 'Interlock of tank cooling, arc furnace, hangar pumps and oxygen pumps: healthy', 'DI', '', 'relays in TSG-B and in both cooling switches, two wires on two ways; a broken wire opens the cooling breakers'); a('IL-23-1', 'Interlock: which group has the turn', 'network', '', 'cooling, furnace, hangar pumps, oxygen pumps or none')
    a('LMV-29', 'Vehicle charging: sum of all chargers', 'network', 'kW', 'load manager, limit 40 % of the connected load'); a('LMV-29', 'Vehicle charging: limit', 'network', '%', '40 % in normal operation, 0 in step 0'); a('LMV-29', 'Vehicle charging: shed', 'DO', '', 'step 0, opens VEH-29-CH1 and CH2 if the manager does not obey in 2 s')
    for h, t in (('starboard', 'S'), ('port', 'P')): a(f'EPO-32-{t}', f'Propellant hall, {h}: power off', 'DI', '', 'hard-wired from GA-06-1 at 1.0 % hydrogen, two of three sensors, and from the push buttons'); a(f'EPO-32-{t}', f'Propellant hall, {h}: all named breakers open', 'DI', '', 'proof of the trip within 1 s'); a(f'PTW-32-{t}', f'Propellant hall, {h}: sockets live', 'DI', '', 'permit key turned and hydrogen under 0.4 %')
    for t, r in (('21', 'upper'), ('32', 'lower')): a(f'EPO-{t}-O', f'Oxygen room, {r}: normal lights and pump motors off', 'DO', '', 'at 23.5 % oxygen, two of three, from GA-06-2')
    a('PTW-35', 'Cistern: permit key turned', 'DI', '', 'lights and fans live'); a('PTW-35', 'Cistern: power off', 'DO', '', 'normal lights, tools and fans, as soon as a dump valve of the reactor leaves its shut stop; emergency lights stay until the key is out'); a('BM-32-S', 'Bond at the fill coupling, starboard', 'AI', 'ohm', 'over 10 ohm: XV-32-15 and 17 stay shut'); a('BM-32-P', 'Bond at the fill coupling, port', 'AI', 'ohm', 'over 10 ohm: XV-32-16 and 18 stay shut'); a('BM-32-O', 'Bond at the fill coupling, oxygen', 'AI', 'ohm', 'over 10 ohm: XV-32-33 and 34 stay shut')
    return o
def files(write_csv):
    import elec_model as EM; M = EM.model(); L = lamps(); r = []; n = collections.Counter()
    for a, q in L.items():
        for x, y, z, t, em in q.lamps:
            for k in ((1, -1) if a in BOTH else (1,)):
                n[a] += 1; r.append([f'LP-{a}-{n[a]}', AREA[a][2], AREA[a][3], t, LAMP[t][0], round(k*x, 2), round(y, 2), round(z, 2), LAMP[t][2], 'emergency' if em else 'normal'])
    write_csv('E_prop_lights', ['tag', 'area', 'deck', 'type', 'luminaire', 'x', 'y', 'z', 'W', 'circuit'], r); write_csv('E_prop_lux', ['area', 'deck', 'free floor m2', 'normal lamps', 'emergency lamps', 'lux average', 'lux least', 'emergency average', 'emergency least', 'signs', 'floor that sees a sign within 30 m %'], [[AREA[a][2], AREA[a][3], round(q.area), sum(not l[4] for l in q.lamps), sum(l[4] for l in q.lamps), round(q.lux[0]), round(q.lux[1]), round(q.em[0], 1), round(q.em[1], 1), len(q.signs[0]), round(100*(1-q.signs[1]), 1)] for a, q in L.items()])
    write_csv('E_classified', ['area', 'extent', 'class I division', 'group'], ZONE); write_csv('E_seals', ['tag', 'side', 'from', 'to', 'x', 'y', 'z', 'seal'], borders()); write_csv('E_bonding', ['part', 'number', 'place', 'bond', 'wire', 'ohm at most'], bonds()); write_csv('E_power_off', ['load', 'tags', 'at 1.0 % hydrogen', 'from'], OFF)
    write_csv('E_cooling', ['tag', 'name', 'kW', 'kW in service', 'transformer', 'class', 'shed in step'], [[q['tag'], q['name'], q['kw'], round(EM.cool_run(q, [x for v in M['MV'].cool.values() for x in v.rows]), 1), f'TX-HC-{s}', 4, 0] for s in 'AB' for q in M['MV'].cool[s].rows]); write_csv('E_interlock', ['breaker', 'load', 'place'], LOCK)
def checks(ok):
    L = lamps()
    for a, q in L.items(): ok(q.em[0] >= EM_AVG and q.em[1] >= EM_MIN, f'emergency light {a}'); ok(q.lux[0] >= AREA[a][5], f'light {a}'); ok(q.signs[1] <= .001, f'exit signs {a}'); ok(all(l[2] < ZTOP for l in q.lamps) or a[:2] != 'PR', f'lamp in Division 1 {a}')
    import elec_model as EM; nh = {q[0]: q[2] for q in EM.NEW_HALLS}; kw = lambda A, em: sum(LAMP[l[3]][2]*(1) for a in A for l in L[a].lamps if l[4] == em)/1000; sg = lambda A: .004*sum(len(L[a].signs[0]) for a in A)
    for A, n_, e_ in ((('PRF', 'PRL', 'PRU'), ('PRH-32-LN1',), ('PRH-32-LE1', 'PRH-32-LE2')), (('PRF', 'PRV', 'PRU'), ('PRH-32-LN2',), ('PRH-32-LE3', 'PRH-32-LE4')), (('OUF', 'OUG'), ('OXR-21-LN1',), ()), (('OLF',), ('OXR-32-LN2',), ()), (('OUF', 'OUG', 'OLF'), (), ('OXR-21-LE1', 'OXR-21-LE2')), (('SHT', 'SHM'), ('SHT-13-LN1',), ('SHT-13-LE1', 'SHT-13-LE2')), (('CIS',), ('CIS-35-LN1',), ('CIS-35-LE1', 'CIS-35-LE2'))):
        n_ and ok(kw(A, False) <= sum(nh[t] for t in n_), f'load of the lamps {n_} {kw(A, False):.1f}'); e_ and ok(kw(A, True)+sg(A) <= sum(nh[t] for t in e_), f'load of the emergency lamps {e_} {kw(A, True)+sg(A):.1f}')
    ok(EM.model()['MV'].total <= 3*EM.model()['MV'].gen_kw, 'generators')
    for s in 'AB': c = EM.model()['MV'].cool[s]; ok(c.kw/.9 <= EM.COOL_TX, f'transformer TX-HC-{s}')
if __name__ == '__main__':
    import time
    for a in AREA: t = time.time(); q = solve(a); _L[a] = q; print(a, f'{q.area:.0f} m2', 'em', sum(l[4] for l in q.lamps), 'normal', sum(not l[4] for l in q.lamps), 'em avg/min %.1f %.2f' % q.em, 'lux %.0f %.0f' % q.lux, 'signs', len(q.signs[0]), 'unseen', q.signs[1], round(time.time()-t))
    pickle.dump(dict(_L), open(os.path.join(os.environ.get('TMPDIR', '/tmp'), f'elec_prop_{key()}.pkl'), 'wb'))
