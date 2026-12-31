"""The four helium-xenon generator sets SSTG-A1, A2, B1, B2 in closed cells on floor -32 of the reactor hall: places, 13.8 kV ways, panels, locks at the cell doors, lamps, loads. Numbers only; the sheets are in elec_cells_draw.py.
Places of cells, doors, openings and terminals: 3D CAD set, generator_cell_place.csv and generators_connections.csv, commit edf864f. Sodium runs and pumps: set M, 31 December."""
import math, csv, os, functools, sheet, halls as HL
from types import SimpleNamespace as N
RH = HL.HALL; Z = RH['z0']; SETS = ('A1', 'A2', 'B1', 'B2'); KW, KVA, EFF = 5500., 6875., .29; OLD = {'A1': '06RS07', 'A2': '06RS04', 'B1': '06RP07', 'B2': '06RP04'}      # OLD: rooms of deck 6 that are free now
USED = [('06RS04, 06RS07', 'generators', 'escape pods'), ('06RP04, 06RP07', 'generators', 'escape pods'), ('06RS06', 'argon store', 'drive of oxygen pump OP-32-1'), ('06RP06', 'argon store', 'reactor cooling group N'), ('06RP03', 'stores', 'drive of oxygen pump OP-32-2'), ('06RS03', 'stores', 'reactor cooling group S')]
CELL = {'A1': (18.15, -351.30, 24.30, -336.70), 'A2': (-7.30, -325.85, 7.30, -319.70), 'B1': (-24.30, -351.30, -18.15, -336.70), 'B2': (-7.30, -368.30, 7.30, -362.15)}; TOP, INSIDE = -27.84, -28.20
WALL = {'A1': (1, 0), 'A2': (0, 1), 'B1': (-1, 0), 'B2': (0, -1)}      # way out of the cell through the wall with the doors, away from the reactor
DOOR = {'A1': ((24.30, -338.05), (24.30, -350.20)), 'A2': ((-5.95, -319.70), (6.20, -319.70)), 'B1': ((-24.30, -349.95), (-24.30, -337.80)), 'B2': ((5.95, -368.30), (-6.20, -368.30))}
TERM = {'A1': (21.000, -349.420, -29.45), 'A2': (5.420, -323.000, -29.45), 'B1': (-21.000, -338.580, -29.45), 'B2': (-5.420, -365.000, -29.45)}; NEUT = {'A1': (19.910, -348.900, -30.90), 'A2': (4.900, -324.090, -30.90), 'B1': (-19.910, -339.100, -30.90), 'B2': (-4.900, -363.910, -30.90)}
HOLE = {'A1': (24.30, -347.90, -28.80), 'A2': (3.90, -319.70, -28.80), 'B1': (-24.30, -340.10, -28.80), 'B2': (-3.90, -368.30, -28.80)}
NA = {'A1': ((24.30, -341.05), (24.30, -339.45)), 'A2': ((-2.95, -319.70), (-4.55, -319.70)), 'B1': ((-24.30, -346.95), (-24.30, -348.55)), 'B2': ((2.95, -368.30), (4.55, -368.30))}; NA_B = {'A1': (26.2, 27.0), 'B1': (-26.2, -27.0)}; NA_X = {'A1': (35., (-347.2, -346.3)), 'A2': (36., (-309.6, -308.8)), 'B1': (-36., (-340.8, -341.7)), 'B2': (-35., (-378.4, -379.2))}; NA_Z = -24.65      # sodium overhead, hot and cold: x where it enters the double wall, its y; top of the hot jacket
# ---- 13.8 kV: every feeder in a steel duct of its own, 2 h lining inside, 0.20 x 0.20 outside
W_, ZR, ZV, ZU = .20, -24.0, (4.5, 4.8), 71.15      # duct; height of the ways through the hall; heights in the void over deck 23; height through the air handling room of deck 6
def ways():
    """{set: [(tag, points)]} from the terminal box to the switchgear room on deck 6. A: up the forward wall to starboard and the shaft of side A. B: to port, over the corridor of deck 23 and up the aft riser"""
    o = {}
    for k in SETS:
        s = k[0]; q = 1 if s == 'A' else -1; t, h, n = TERM[k], HOLE[k], WALL[k]; zo = h[2]; a = [t, (t[0], t[1], zo), (t[0], h[1], zo) if n[0] else (h[0], t[1], zo), h]
        i = {'A1': 0, 'A2': 1, 'B2': 0, 'B1': 1}[k]; xw = q*(9.9-.3*i); yf = -306.2-.3*i; yw = -304.2; xs = q*(32.0 if k == 'B2' else 31.7 if k == 'B1' else 31.9)      # i 0: the outer one of the pair at the forward wall
        if k == 'A2': b = [(h[0], -316.5, zo), (xw, -316.5, zo), (xw, -316.5, ZR), (xw, yw, ZR)]
        elif k == 'B2': b = [(h[0], -374.0, zo), (h[0], -374.0, ZR), (xs, -374.0, ZR), (xs, yf, ZR), (xw, yf, ZR), (xw, yw, ZR)]
        else: b = [(xs, h[1], zo), (xs, h[1], ZR), (xs, yf, ZR), (xw, yf, ZR), (xw, yw, ZR)]
        zv = ZV[1-i]
        if s == 'A': x = 8.22+.24*i; c = [(xw, yw, zv), (x, yw, zv), (x, yw, 68.6)]
        else: x, y, xu = (-8.3, -272.5, -6.42) if i == 0 else (-8.0, -272.2, -6.70); c = [(xw, yw, zv), (x, yw, zv), (x, y, zv), (-6.18, y, zv), (-6.18, y, ZU), (xu, y, ZU), (xu, -291.6, ZU)]
        o[k] = [('cell', a), ('hall', [h, *b, c[0]]), ('up', c)]
    return o
def length(k, part=None): return sum(math.dist(a, b) for t, p in ways()[k] if part in (None, t) for a, b in zip(p, p[1:]))+(0 if part else 12.)      # 12 m for ends and boxes in the switchgear room
def runs():
    import route as R; return [R.run(f'13.8 kV {k[0]}', f'MV-SSTG-{k}/{t}', [list(map(lambda v: round(v, 3), q)) for q in p], w=.1 if t == 'cell' else W_, h=.1 if t == 'cell' else W_) for k, v in ways().items() for t, p in v]
def sleeves():
    """[(tag, cable, what is crossed, x, y, z, seal)]"""
    o = []; S = lambda k, n, p, m: o.append((f'SL-{k}-{n}', f'SSTG-{k}', *p, m)); W = ways()
    for k in SETS:
        p = W[k][2][1]; q = W[k][1][1]; h = HOLE[k]; g = 'gas-tight, 48 kPa, 2 h'; n = 1; S(k, n, ('Wall of the cell', *h), g); n += 1; S(k, n, ('Gallery floor, deck 23, forward', q[-1][0], q[-1][1], 0.), '2 h, collar 0.10 high'); n += 1; S(k, n, ('Forward wall of the hall', p[1][0], RH['y1'], p[0][2]), '2 h, gas-tight'); n += 1
        if k[0] == 'A': S(k, n, ('Floor of deck 7, shaft', p[2][0], p[2][1], 64.), '2 h'); n += 1; S(k, n, ('Floor of deck 6, room 06RC09', p[2][0], p[2][1], 68.), '2 h')
        else: S(k, n, ('Inner bulkhead', p[1][0], -279., p[0][2]), '2 h, gas-tight'); n += 1; S(k, n, ('Wall of the aft riser', -6.30, p[2][1], p[0][2]), '2 h'); n += 1; S(k, n, ('Floors of decks 7 and 6, aft riser', -6.18, p[3][1], 68.), '2 h'); n += 1; S(k, n, ('Walls of 06RC05, two', p[-1][0], -276.1, ZU), '2 h'); n += 1; S(k, n, ('Wall of 06RC08', p[-1][0], -290.6, ZU), '2 h')
    return o
# ---- size of the cable: EPR, 105 degC, copper, 3 x 1C
BASE = {'500': 420, '750': 535}; TC, T0 = 105., 40.; LINING = .75      # A in air of 40 degC; A in a duct with 2 h lining, part of that: first value, to be proved by the maker
PARTS = [('In the cell, open', 60., 1.), ('Hall, duct with lining', 50., LINING), ('Over hot sodium, duct with lining', 60., LINING), ('Void and shafts, lining', 40., LINING), ('Deck 6, switchgear room', 40., 1.)]
def amps(w, t, f): return BASE[w]*math.sqrt((TC-t)/(TC-T0))*f
def least(w): return min(amps(w, t, f) for _, t, f in PARTS)
# ---- panels, locks
GR = {'A1': (32.2, -354.0, 1), 'A2': (11.35, -305.8, 0), 'B1': (-32.2, -334.0, 1), 'B2': (-11.35, -382.2, 0)}      # x, y at a buttress of the hall wall, middle 1.5 m over the floor
SIGNAL = [('1', 'One smoke detector of the cell, or a leak in the jacket of its loop (nitrogen pressure)', 'alarm on the bridge, in the reactor control room and at panel GR'), ('2', 'Second smoke detector of the same cell, or the button at a door', 'panel GR trips IL-NA of this cell, by hard wire'), ('3', 'Nitrogen pressure of the jacket low, two of three', 'pump of this loop stops, valves at the cell and at the roof shut in 5 s, set stops'), ('4', 'IL-NA, at once', 'set stops, breaker of the generator opens, pump SNP stops'), ('5', 'IL-NA, within 5 s', 'sodium valves at cell and roof shut, by springs, no power needed'), ('6', 'IL-NA, at once', 'fan coils and oil pumps of the cell and hall air unit HAU stop, oil valves shut; GCP runs on 5 min'), ('7', 'GR, argon', 'horn and light 30 s in and at the cell, then release for 120 s'), ('8', 'Hold button inside and at the doors', 'holds back the argon only, not the trip'), ('9', 'Pressure in the cell over 5 kPa', 'set stops, sodium valves shut; the gas blows out through flaps, open blades and hood into the hall'), ('10', 'Wire broken or power lost', 'fault alarm; the sodium valves shut'), ('11', 'Alarm of another cell or of the hall', 'no trip of this cell'), ('12', 'Before a start and while the set runs: switches of all 125 blades of the first and 108 of the second row report open', 'only then the set may start; one blade not open blocks the start, or stops the set after 2 s'), ('13', 'After a burst: cell under 100 Pa for 3 s, two of three sensors', 'magnets of both rows let go, two separate ways, springs shut them; argon flows when either row reports shut. None shut in 60 s: alarm, crank outside')]
LOCK = [('Set runs', 'red, "SET RUNS, NO ENTRY"', 'locked', 'opens by bar from inside: trip'), ('Set stopped, under 265 turns/min, sodium valves shut', 'yellow, "WAIT"', 'locked', 'air test: oxygen 19.5 to 23.5 %, under 45 °C'), ('The same, key out of the breaker', 'green, "KEY"', 'opens with the key', 'breaker racked out, turning gear off, argon blocked by a valve with a lock'), ('Argon runs or released', 'red flashing, "ARGON"', 'locked from outside', 'opens by bar from inside'), ('Power lost', 'dark, sign lit by battery', 'stays locked', 'opens by bar from inside')]
AREA = {'RCF': ('RCF', Z, 'Reactor hall, floor', 32, 'reactor', 100., 5.5, 'C1', 'C2')}
_L, _S = {}, {}
def setting():
    """what elec_prop needs to work on this floor"""
    if _S: return _S
    import arch_tanks as TK, elec_prop as Q; from shapely.geometry import box; from shapely.ops import unary_union, polygonize, linemerge; from elec_refuges import refuge_list
    cells = unary_union([box(*c) for c in CELL.values()]); core = box(-18.15, -336.7, -13., -351.3).union(box(13., -351.3, 18.15, -336.7)).union(box(-7.3, -331., 7.3, -325.85)).union(box(-7.3, -362.15, 7.3, -357.)); room = box(-RH['hx'], RH['y0'], RH['hx'], RH['y1']); R_ = [(i+1, q) for i, q in refuge_list() if q['hall'] == 'reactor' and abs(q['p'][2]-Z) < 1.5]
    hit = []
    for u in (.35, .9, 1.5, 2.): L = TK.cut('reactor', 2, Z+u); hit += [l.buffer(.04) for l in L]+[l.convex_hull for l in getattr(linemerge(unary_union(L)), 'geoms', [linemerge(unary_union(L))]) if 0 < l.convex_hull.area < 6]+[p for p in polygonize(unary_union(L)) if .02 < p.area < 700]
    g = TK.level('reactor', Z).intersection(room).difference(unary_union([*[h for h in hit if h.area < 700], cells, core])).buffer(-.45).buffer(.45); g = unary_union([p for p in getattr(g, 'geoms', [g]) if p.area > 6.])
    stair = [(q*28.6, -377.3, 'stair') for q in (1, -1)]; ex = [(q['p'][0]+.3*q['n'][0], q['p'][1]+.3*q['n'][1], f'R{i}') for i, q in R_]+stair; old = Q.block
    def block(a): return unary_union([old(a), cells.boundary])
    _S.update(new=dict(AREA=AREA, ground=lambda a: g, refs=lambda z: R_, exits=lambda a: ex, block=block, DOORS=[(*c.exterior.interpolate(i*1.4).coords[0], Z, (0, 1)) for c in cells.geoms for i in range(int(c.exterior.length/1.4)+1)]), g=g, core=core, cells=cells, R=R_); return _S
import contextlib
@contextlib.contextmanager
def inside():
    import elec_prop as Q; S = setting(); old = {n: getattr(Q, n) for n in (*S['new'], 'lamps')}
    try: [setattr(Q, n, v) for n, v in S['new'].items()]; Q.lamps = lamps; yield Q
    finally: [setattr(Q, n, v) for n, v in old.items()]
def lamps():
    """lamps of the hall floor, as elec_prop.solve; the four cells and the hot ducts throw shadows and are no free floor"""
    if _L: return _L
    import pickle, hashlib, elec_prop as Q, arch_tanks as TK
    k = hashlib.sha1(repr((CELL, AREA, setting()['new']['DOORS'], setting()['R'], setting()['g'].wkt)).encode()); k.update(open(f'{TK.SHIP}/interior_reactor_collider.glb', 'rb').read()); k.update(open(Q.__file__, 'rb').read().split(b'# ==== end of the lamps')[0]); f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'elec_cells_{k.hexdigest()[:12]}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    with inside() as Q_: r = {a: Q_.solve(a) for a in AREA}
    _L.update(r); pickle.dump(dict(_L), open(f, 'wb')); return _L
# ---- light in a cell: lamps on the wall, 3.0 m up, off while the set runs
CL = N(n=8, lm=5000, w=45, em=2, elm=3000, ew=24); CL.area = 14.2*5.75; CL.lux = CL.n*CL.lm*.5*.81/CL.area; CL.elux = CL.em*CL.elm*.5*.81/CL.area
# ---- loads: (tag, side, kW, class, name, end of the feeder, board, demand factor), as elec_model.NEW_HALLS
SNP_KW = 41.; SNP_AT = {'A1': (1.5, -379.5, 86.), 'A2': (1.5, -375.5, 86.), 'B1': (-1.5, -379.5, 86.), 'B2': (-1.5, -375.5, 86.)}; LAMP_KW = (5.5, 1.2); LOCK_KW = .9      # with cameras, wireless and repeaters of T-196B
def loads(div):
    """the sodium pumps count with three full sets: 123 kW after the coincidence factor `div`"""
    o = [(f'SNP-{k}', k[0], SNP_KW, 3, f'Sodium pump of set SSTG-{k}, in the cold pipe on the roof', SNP_AT[k], f'HB-06R-{k[0]}', .75/div) for k in SETS]
    o += [(f'FPB-36-{s}', s, 15., 3, f'Batteries of the field plates, half {s}: charger', (q*6., -300., 68.), f'HB-06R-{s}', .07) for s, q in (('A', 1), ('B', -1))]      # E-720
    for i, s in enumerate('AB'): o += [(f'RCH-32-LN{i+1}', s, LAMP_KW[0], 4, f'Reactor hall, floor and cells: normal lights {s}', (0., -309., Z), f'HB-06R-{s}', .9), (f'RCH-32-SO{i+1}', s, 10., 4, f'Reactor hall, floor and cells: sockets {s}, in the cells dead while a set runs', (0., -309., Z), f'HB-06R-{s}', .1), (f'RCH-32-LE{i+1}', s, LAMP_KW[1], 1, f'Reactor hall, floor and cells: emergency lights and signs {s}', (0., -309., Z), f'LS-06R-{s}', 1.), (f'RCH-32-LK{i+1}', s, LOCK_KW, 1, f'Generator cells: locks, lamps and signs at the doors, interlock IL-NA {s}', (0., -309., Z), f'LS-06R-{s}', 1.)]
    return o
def points():
    o = []; a = lambda *r: o.append(r)
    for i, k in enumerate(('A1', 'B1', 'A2', 'B2'), 1):
        t = f'IL-NA-{i}'; [a(t, *r) for r in ((f'Cell {k}: smoke detector 1 and 2', 'BI', '', 'from GR-'+k), (f'Cell {k}: nitrogen of the jacket, three sensors', 'AI', 'kPa', 'two of three low: trip'), (f'Cell {k}: pressure in the cell', 'AI', 'kPa', 'over 5 kPa: trip'), (f'Trip of set SSTG-{k}: pump SNP-{k} stops, sodium valves shut', 'BI', '', 'hard wire, no power needed to shut'), ('Sodium valves at the cell and at the roof shut', 'BI', '', 'within 5 s, else alarm'), ('Argon: 30 s run, released, held', 'BI', '', 'from GR-'+k), ('Speed under 265 turns a minute, two of three', 'BI', '', 'frees the doors'), ('Blades, first row, 25 in each of 5 bays: all 125 open, all shut', 'BI', '', 'two channels, switches in line for each bay; one blade missing blocks the start'), ('Blades, second row, 12 in each of 9 sections: all 108 open, all shut', 'BI', '', 'the same; argon after either row is shut'), ('Trips of the other cells', 'none', '', 'a cell trips only on its own signals'))]
        for j in (1, 2): a(f'DL-{k}-{j}', f'Door {j} of cell {k}: locked, shut', 'BI', '', 'cam switches'); a(f'DL-{k}-{j}', f'Door {j} of cell {k}: free to open', 'DO', '', 'no signal means locked from outside; the bar inside always opens'); a(f'DL-{k}-{j}', f'Door {j} of cell {k}: opened by the bar', 'BI', '', 'trips the set')
        a(f'PTW-{k}', f'Permit to work beside cell {k}', 'BI', '', 'key at the panel GR; without it an alarm when a camera sees somebody within 3 m')
    return o
def open_points(MV, reserve, loss):
    """[(item, why, who decides)] for E-002"""
    L_ = {k: length(k) for k in SETS}; c = MV.cable['SSTG-A1']; v = max(MV.cable[f'SSTG-{k}'].vd for k in SETS); I = MV.gen_amps; heat = KW/EFF/1000; miss = heat-KW/1000-12.4-.303-.046-.052
    return [(f'13.8 kV cables of the generators: {c.wire} kcmil instead of the 500 kcmil at the terminal boxes of the 3D set', f'{I:.0f} A at full power. With 2 h lining and 60 °C over the hot sodium pipes 500 kcmil carries {least("500"):.0f} A, {c.wire} kcmil {least("750"):.0f} A. Asked are {1.15*I:.0f}. The lining is taken as {LINING:.2f} of the current in air', '3D set: larger terminal box and opening. Maker of the lining: a test with current'),
            (f'The feeders are {min(L_.values()):.0f} to {max(L_.values()):.0f} m long; on deck 6 they were 14 to 60', f'Drop {v:.1f} % at most. Three full sets lose {loss:.0f} kW in them. The way goes 68 m up to deck 6 and the spine cables go 68 m down again. A main switchgear on deck 23 aft would save about 75 m on each of six cables, but that deck has no room of the size there. MSG-A and MSG-B stay', 'Owner: only if new rooms are made on deck 23'),
            ('Ways A and B are apart from the hall up to deck 6, but both start in one hall', 'A runs starboard and up its own shaft, B to port and up the aft riser. One event in the hall, a sodium fire or a falling load, can take both and all four sets. Then fuel cells and batteries carry life safety', 'Lead: accepted in round 4; no way out inside this hall'),
            ('Ducts that cross over hot sodium pipes', 'A1 crosses the pipes of A1 and A2, A2 its own, B2 those of B1. Always from above, 0.5 m clear, a steel plate under the duct. The risers of A1 and B1 stand 0.3 m beside a hot pipe: a plate between them too. No feeder runs under sodium', 'Mechanical: welded joints only, gutter under the pipes'),
            ('Cables, lamps and panels in the way of the lifting frames', 'The ducts of A1, B1 and B2 run from the wall to the opening over the place where the parts are set down. The last 8 m are bolted and come off when a set is taken out', '3D set, structure: lifting frames; steel for the ducts between the buttresses'),
            (f'Heat of a set: {heat:.1f} MW in, {heat-miss:.1f} MW found again', f'5.5 MW of electricity, 12.4 MW to sodium, 0.3 to oil, 0.1 to air. {1000*miss:.0f} kW a set are not in any list. This set takes none of it as a load', 'Mechanical, 3D set: where it goes'),
            ('Locks of the eight cell doors against the way out', 'They shut only from outside. A bar inside always opens and trips the set. The count of people is by key and by a look inside, not by a counter', 'Architecture: doors with bar, motor lock and window. Fire protection: agree'),
            ('Permit to work beside a cell while its set runs', 'The key hangs at panel GR of the cell. The camera alarm for 3 m is a help, no protection', 'Owner: rules for the work'),
            ('Cells: lamps, detectors, cameras and cables at 45 to 60 °C', 'Lamps and sockets are off while a set runs. What stays on, detectors, two emergency lamps, one camera, must be made for 60 °C', 'Makers'),
            ('Fuel cells while all four sets stand', 'Sodium pumps and hall air units then stay off. Counted are the trace heating of all four loops and, on each side, what one set needs to start again', 'Mechanical: how long a loop may cool before the heating must be on'),
            ('The old generator rooms of deck 6 are used again', 'Escape pods stand in 06RS04, 06RS07, 06RP04 and 06RP07. Four Stores hold the drives of the oxygen pumps and the supply of the reactor cooling: E-715, E-716', 'Architecture: agree')]
def files(write_csv):
    import elec_prop as Q, route as R
    write_csv('E_cells', ['set', 'side', 'cell x0', 'y0', 'x1', 'y1', 'terminal x', 'y', 'z', 'cable opening x', 'y', 'z', 'panel', 'panel x', 'y', 'feeder m'], [[f'SSTG-{k}', k[0], *CELL[k], *TERM[k], *HOLE[k], f'GR-{k}', *GR[k][:2], round(length(k))] for k in SETS]); write_csv('E_cell_sleeves', ['sleeve', 'cable', 'crosses', 'x', 'y', 'z', 'seal'], [[*r[:3], *[round(v, 2) for v in r[3:6]], r[6]] for r in sleeves()]); write_csv('E_cell_interlock', ['no', 'signal', 'what it does'], SIGNAL); write_csv('E_cell_doors', ['door', 'cell', 'x', 'y', 'lock', 'lamp and sign'], [[f'DL-{k}-{j+1}', k, *d, 'motor lock, bar inside', 'lamp red, yellow, green; sign with letters 60 mm'] for k in SETS for j, d in enumerate(DOOR[k])])
    n = 0; r = []
    for a, q in lamps().items():
        for x, y, z, t, em in q.lamps: n += 1; r.append([f'LP-{a}-{n}', AREA[a][2], 32, t, Q.LAMP[t][0], round(x, 2), round(y, 2), round(z, 2), Q.LAMP[t][2], 'emergency' if em else 'normal'])
    write_csv('E_cell_lights', ['tag', 'area', 'deck', 'type', 'luminaire', 'x', 'y', 'z', 'W', 'circuit'], r)
def lamp_kw(em):
    import elec_prop as Q; return sum(Q.LAMP[l[3]][2] for q in lamps().values() for l in q.lamps if l[4] == em)/1e3+4*(CL.em*CL.ew if em else CL.n*CL.w)/1e3+(.004*sum(len(q.signs[0]) for q in lamps().values()) if em else 0)
def checks(ok):
    import elec_prop as Q
    for a, q in lamps().items(): ok(q.em[0] >= Q.EM_AVG and q.em[1] >= Q.EM_MIN, f'emergency light {a}'); ok(q.lux[0] >= AREA[a][5], f'light {a}'); ok(q.signs[1] <= .001, f'exit signs {a}')
    ok(lamp_kw(False) <= 2*LAMP_KW[0], f'load of the lamps, reactor hall {lamp_kw(False):.1f}'); ok(lamp_kw(True) <= 2*LAMP_KW[1], f'load of the emergency lamps, reactor hall {lamp_kw(True):.2f}'); I = KVA*1000/(13800*math.sqrt(3)); ok(least('750') >= 1.15*I, f'generator cable {least("750"):.0f} A for {I:.0f} A')
if __name__ == '__main__':
    for k in SETS: print(k, round(length(k)), {t: round(length(k, t)) for t in ('cell', 'hall', 'up')})
    I = KVA*1000/(13800*math.sqrt(3)); print(I, {w: [round(amps(w, t, f)) for _, t, f in PARTS] for w in BASE}); q = lamps()['RCF']; print(q.area, q.em, q.lux, len(q.signs[0]), q.signs[1], sum(l[4] for l in q.lamps), len(q.lamps), lamp_kw(False), lamp_kw(True), CL.lux, CL.elux)
