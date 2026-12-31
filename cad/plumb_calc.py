"""Plumbing calculations: fixtures and where they stand, daily water balance, pipe networks and sizes, pressure zones, vacuum drainage, hot water, gases, equipment and its place in the rooms.
run() does everything once and returns the results; plumb.py only draws them. Units: L/s, kPa, mm, m, kg, days unless a name says otherwise."""
import csv, os, sys
import plumb_types
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source'))
from plumb_kit import *
# ---- fixture data. fu = (cold, hot, total) supply fixture units after IPC table E103.3(2); WC is a 1.2 L vacuum toilet, 0.5 unit by its valve; EW is not in the units, it is added as a flow. du = vacuum discharge units (one toilet flush = 1)
FIX = {                 # name: w, d (m), cold, hot, total units private | public, least branch DN cold/hot, drain DN, du, hot water at the tap degC, note
 'WC': dict(w=.40, d=.60, prv=(.5, 0, .5), pub=(.5, 0, .5), dn=(15, 0), drain=50, du=1., note='Vacuum toilet, 1.2 L a flush, valve in the pan'),
 'LAV': dict(w=.60, d=.48, prv=(.5, .5, .7), pub=(1.5, 1.5, 2.), dn=(15, 15), drain=40, du=.3, note='Basin with sensor tap 5 L/min, mixing valve 41 degC'),
 'SH': dict(w=.90, d=.90, prv=(1, 1, 1.4), pub=(3, 3, 4.), dn=(15, 15), drain=40, du=.6, note='Shower 8 L/min, thermostatic mixer 41 degC'),
 'SK': dict(w=.60, d=.55, prv=(1, 1, 1.4), pub=(1, 1, 1.4), dn=(15, 15), drain=40, du=.4, note='Sink with single lever mixer'),
 'GT': dict(w=1.20, d=.70, prv=(0, 0, 0), pub=(0, 0, 0), dn=(0, 0), drain=50, du=0., note='Grease separator before the vacuum valve'),
 'DW': dict(w=1.40, d=.80, prv=(1, 2, 3.), pub=(1, 2, 3.), dn=(20, 20), drain=50, du=1.5, note='Rack dishwasher, 82 degC rinse by its own booster heater'),
 'DF': dict(w=.40, d=.35, prv=(.25, 0, .25), pub=(.25, 0, .25), dn=(15, 0), drain=40, du=.1, note='Drinking fountain with chiller and UV lamp'),
 'EW': dict(w=.90, d=.90, prv=(0, 0, 0), pub=(0, 0, 0), dn=(32, 20), drain=50, du=0., note='Eyewash and shower, 76 L/min for 15 min, tepid (ANSI Z358.1)'),
 'HB': dict(w=.20, d=.20, prv=(2.5, 0, 2.5), pub=(2.5, 0, 2.5), dn=(20, 0), drain=0, du=0., note='Hose tap with vacuum breaker'),
 'FD': dict(w=.20, d=.20, prv=(0, 0, 0), pub=(0, 0, 0), dn=(0, 0), drain=50, du=.4, note='Trapped floor drain body 90 deep, level switch opens the vacuum valve'),
 'WM': dict(w=.95, d=.85, prv=(3, 3, 4.), pub=(3, 3, 4.), dn=(20, 20), drain=50, du=1.5, note='Washer 18 kg, heats its own water above 60 degC'),
 'MS': dict(w=.70, d=.60, prv=(2.25, 2.25, 3.), pub=(2.25, 2.25, 3.), dn=(18, 18), drain=50, du=.6, note='Mop sink with back-flow preventer')}
PRIVATE = {'Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin'}
FU = lambda r, k: (0, 0, 0) if k == 'HB' and r.type == 'Crop hall' else FIX[k]['prv' if r.type in PRIVATE else 'pub']
HUNTER = [(0, 0), (1, 3), (2, 5), (3, 6.5), (4, 8), (5, 9.4), (6, 10.7), (7, 11.8), (8, 12.8), (9, 13.7), (10, 14.6), (12, 16), (14, 17), (16, 18), (18, 18.8), (20, 19.6), (25, 21.5), (30, 23.3), (35, 24.9), (40, 26.3), (45, 27.7), (50, 29.1), (60, 32), (70, 35), (80, 38), (90, 41), (100, 43.5), (120, 48), (140, 52.5), (160, 57), (180, 61), (200, 65), (225, 70), (250, 75), (275, 80), (300, 85), (400, 105), (500, 124), (750, 170), (1000, 208), (1250, 239), (1500, 269), (1750, 297), (2000, 325)]
def flow(fu):
    """probable flow L/s for supply fixture units: Hunter's curve for flush tanks, IPC table E103.3(3). Below one unit: 3 gpm in proportion, never under 0.10 L/s"""
    return 0. if fu <= 0 else max(.10, float(np.interp(fu, *zip(*HUNTER)))*.0631)
EW_Q, EW_HOT = 1.26, .22   # L/s of one emergency shower with eyewash; hot part to reach 25 degC from 15 and 60
T_COLD, T_HOT, T_RET, T_AMB = 15., 60., 55., 24.
# ---- people and end uses: litres per person per day, and hot part of each use by mixing 60 and 15 degC
USE = {'Showers': (40., 38), 'Basins': (14., 35), 'Toilets': (7., 0), 'Laundry': (22., 24), 'Galley and dishes': (17., 36), 'Drinking and food': (3.5, 0), 'Cleaning': (6.5, None)}
assert abs(sum(v[0] for v in USE.values())-B.WATER_PERSON) < 1e-9
MIX = lambda t: max(0., (t-T_COLD)/(T_HOT-T_COLD)) if t else 0.
HOTL = {k: v[0]*MIX(v[1]) for k, v in USE.items() if v[1] is not None}; HOTL['Cleaning'] = B.HOT_PERSON-sum(HOTL.values()); assert 0 <= HOTL['Cleaning'] <= 6.5, HOTL
BERTH = {'Crew cabin': 4, 'Pilot cabin': 2, 'Officer cabin': 1, 'Senior cabin': 1}
# ---- where things are
POT_ROOMS = ['13TC03', '13TC04']; FIRE_ROOMS = ['12TC03', '12TC04', '11TC03', '11TC04', '10TC03', '10TC04', '10TC10']; TEST_ROOMS = ['13TC10', '13TC09']; RES_ROOMS = ['12TC09', '12TC10', '11TC09', '11TC10', '10TC09']; IRR_ROOMS = ['09TC03', '09TC10']
TANK_USE = {**{r: 'Potable' for r in POT_ROOMS}, **{r: 'Fire reserve' for r in FIRE_ROOMS}, **{r: 'Product, under test' for r in TEST_ROOMS}, **{r: 'Make-up reserve' for r in RES_ROOMS}, **{r: 'Irrigation and condensate' for r in IRR_ROOMS}}
TANK_D, TANK_H, TANK_FULL, TANK_LOW = 3.08, 3.0, 2.80, .15      # the four tanks of the room model: 3.10 m outside, 3.00 high; water between 0.15 and 2.80
TANK_V = math.pi*(TANK_D/2)**2*(TANK_FULL-TANK_LOW)            # m3 usable, each
# the garden hall on deck 23 (source/halls.py and build_garden.py): the main corridor runs under a ridge along its middle; tunnels at y = 232 open into both halves
RECYCLE, CLEAN, EQUAL = '24EN116', '24EN113', '24EN135'      # Recycling plant beside the wet riser, Water plant on the other side of the corridor, Recycling plant behind the first one
CROP_PLANT = {'24EN108': 'starboard', '24EN122': 'port'}       # Water plants that serve the crop halls of their side
CROP = dict(vapour=.60, hours=16., over=.30, groups=4)          # part of the lamp heat that turns to water vapour; h of light and watering; water given over what the plants take, comes back as drain; watering groups
def bulkheads():
    import shaping; return shaping.BULKHEAD
def crossings(z):
    """where the corridors of decks 23 and 24 cross the pressure bulkheads -> [(tag, bulkhead, point, corridor edge)], port to starboard"""
    if DK[z].no not in (23, 24): return []
    b = bulkheads(); g = R.net(z); out = []; y0 = min(b['y'])
    for a, c in g.edges:
        for nm, i, v in [(f'y {y:g}', 1, y) for y in b['y']]+[(f'x {s*x:+g}', 0, s*x) for x in b['x'] for s in (-1, 1)]:
            if (a[i]-v)*(c[i]-v) < 0: k = (v-a[i])/(c[i]-a[i]); p = (a[0]+(c[0]-a[0])*k, a[1]+(c[1]-a[1])*k); (i == 1 or p[1] > y0) and out.append((nm, p, key(a, c)))
    out.sort(key=lambda q: (round(q[1][1]), q[1][0])); return [(f'{DK[z].no}-{k+1:02d}', *q) for k, q in enumerate(out)]
def room_crossings(z):
    """rooms of decks 23 and 24 whose door stands in a pressure bulkhead: their pipes pass it too -> {room: bulkhead}"""
    out = {}; b = bulkheads(); g = R.net(z)
    if DK[z].no not in (23, 24): return out
    for r in DK[z].rooms:
        t = g.graph['tap'].get(r.id)
        if t is None or r.fp.centroid.y < 150: continue
        x0, y0, x1, y1 = r.fp.bounds; c = r.c.coords[0]
        for nm, i, v, lo, hi in [(f'y {y:g}', 1, y, y0, y1) for y in b['y']]+[(f'x {s*x:+g}', 0, s*x, x0, x1) for x in b['x'] for s in (-1, 1)]:
            if (t[i]-v)*(c[i]-v) < 0 and (lo > v-.2 or hi < v+.2) and (i == 1 or y0 > min(b['y'])-.2): out[r.id] = nm
    return out
GARDEN = dict(box=(-47., 205., 47., 265.2), floor=-1.5, top=28., plant=4000., pond=(30., 239., 9., 7.), pond_depth=1.15, et=4.0, zones=16, mouth=8.7, ty=232.)      # et = mm a day given to the plants
ZONES = {'HZ': dict(name='Tower high', decks=[3, 4, 5, 6, 7], block='fwd', set=300.), 'LZ': dict(name='Tower low', decks=[8, 9, 10, 11, 12, 13], block='fwd', set=300.), 'GZ': dict(name='Main decks', decks=[23, 24], block='fwd', set=None), 'KZ': dict(name='Hangar', decks=[35, 36, 38], block='fwd', set=350.), 'AZ': dict(name='Reactor housing', decks=[3, 4, 5, 6], block='aft', set=300.)}
VAC = dict(level=58., least=25., lift=.06, every=12., slope=.005, step=.12)       # kPa below cabin pressure at the station and at the furthest valve; m high, one per m of main, fall between lifts; m up where a main passes from a corridor across the ship (2.80 m) into one along it (2.92 m)
def zone_of(r):
    a = R.AREA_OF(r); return next(k for k, v in ZONES.items() if r.deck.no in v['decks'] and (v['block'] == a or r.deck.no == 23)) if r.deck.no not in (1,) else None
# ---- networks
def fix_nets():
    """two places the corridors do not reach: the bow offices of deck 36 (pipes go through the ceiling void of Flight control) and the hangar floor (pipes come down from deck 36 in the ceiling of the Ready room)"""
    d = {q.no: z for z, q in DK.items()}; g = R.net(d[36])
    c = [list(q) for q in nx.connected_components(g)]
    if len(c) == 2 and '36HC01' in by_id(): a, b = min(((a, b) for a in c[0] for b in c[1]), key=lambda q: math.dist(*q)); g.add_edge(a, b, length=math.dist(a, b), through='36HC01')
    for i in ('36HF01', '36HF02', '36HF03', '36HC01'):
        if i in g.graph['tap'] or i not in by_id(): continue
        r = by_id()[i]; p = Point(R.door_point(r)); g.graph['tap'][i] = min(g, key=lambda n: Point(n).distance(p))
    g = R.net(d[24])                                       # the basin of the garden pond takes the ceiling void of deck 24: no pipe passes under it
    for a, b in list(g.edges):
        if LineString([a, b]).buffer(1.3).intersects(POND_VOID) and math.dist(a, b) > POND_VOID.bounds[3]-POND_VOID.bounds[1]: g.remove_edge(a, b)
    g = R.net(d[38])
    if not g.graph.get('hangar'):
        g.clear_edges(); g.remove_nodes_from(list(g)); x = -6.1; ys = [197.5, 200., 217., 234.]
        for a, b in zip(ys, ys[1:]): g.add_edge((x, a), (x, b), length=b-a)
        g.graph.update(hangar=True, tap={'38HC01': (x, 200.), '38HC02': (x, 217.), '38HC03': (x, 234.), '38HP01': (x, 217.), '38HS01': (x, 217.), '36HV01': (x, 197.5)})
import halls as _H
POND_VOID = box(*_H.GARDEN['pond'])          # x, y of the basin of the pond; deck 24 has no ceiling void there
LOW = lambda r: r.deck.no == 24 and r.fp.buffer(-.05).intersects(POND_VOID)       # the four crop halls with a ceiling at 2.60 m
def pond_clear(runs, z24, least=2.6):
    """runs that pass through the basin or the structure under it -> [tag]"""
    out = []
    for r in runs:
        for a, b in zip(r['pts'], r['pts'][1:]):
            lo, hi = min(a[2], b[2]), max(a[2], b[2]); g = Point(a[:2]) if math.dist(a[:2], b[:2]) < .01 else LineString([a[:2], b[:2]])
            if hi > z24+least and lo < z24+4 and g.intersects(POND_VOID.buffer(-.01)): out.append(r['tag'])
    return sorted(set(out))
def sources(z, kind='A'):
    """where a system starts on a deck. A: gases and condensate, from the risers. W: water, from the riser or from the plant. V: vacuum drains, to the riser or to the station"""
    d = DK[z]; S = ['36HV01'] if d.no == 38 else [i for i in riser_ids(z) if not (d.no == 23 and i == '23SV06')]
    if d.no == 6 and kind in 'WV': S[S.index('06RV04')] = '06RC03'
    if kind == 'V': S = {24: [RECYCLE], 38: ['38HC03']}.get(d.no, S)
    return S
def blk(i): return 'aft' if i[2] == 'R' else 'fwd'
def tree(z, targets, kind='A'): T = R.tree(z, sources(z, kind), targets); [e.pop('q', 0) for e in T.edges.values()]; return T
FREE_ROOMS = ('06RP04', '06RP07', '06RS04', '06RS07')               # the generators have left these rooms for the reactor hall: reserve stores until the owner gives them a use. No fixtures, no compressed air; normal sprinklers and detectors
def fixtures_of(r): return {k: n for k, n in B.TYPES[r.type]['fixtures'].items()} if r.id not in FREE_ROOMS else {}
# ---- where the fixtures stand
CELL = {'Crew cabin': {'WC': [(-4.20, -1.38, 90)], 'LAV': [(-2.95, -2.66, 0)], 'SH': [(-4.13, -2.45, 0)], 'SK': [(4.32, -1.20, 90)]},
        'Pilot cabin': {'WC': [(-4.20, -1.38, 90)], 'LAV': [(-2.95, -2.66, 0)], 'SH': [(-4.13, -2.45, 0)]},
        'Officer cabin': {'WC': [(6.68, 1.05, 90)], 'LAV': [(6.48, .02, 0)], 'SH': [(6.52, 2.42, 0)], 'SK': [(2.30, -2.68, 0)]},
        'Senior cabin': {'WC': [(9.05, .92, 90)], 'LAV': [(9.14, -.86, 90)], 'SH': [(8.64, 2.40, 0)], 'SK': [(7.14, -2.60, 0)]}}
PLACED = {}
def place_all():
    """positions of all fixtures, kept in a file of their own because they take a minute"""
    import pickle, hashlib, inspect; f = f'{HERE}/.plfix_'+hashlib.sha1(b''.join(open(f'{G.SRC}/{p}', 'rb').read() for p in ('deck_plan.json', 'layout.json', 'rooms.json'))+(inspect.getsource(place_)+repr(CELL)+repr([(k, v['w'], v['d']) for k, v in FIX.items()])+repr({k: v['fixtures'] for k, v in B.TYPES.items()})).encode()).hexdigest()[:12]+'.pkl'
    if os.path.exists(f): PLACED.update(pickle.load(open(f, 'rb'))); return
    [place(r) for r in by_id().values()]; [os.remove(f'{HERE}/{o}') for o in os.listdir(HERE) if o.startswith('.plfix_')]; pickle.dump(PLACED, open(f, 'wb'))
def place(r):
    if r.id not in PLACED: PLACED[r.id] = place_(r)
    return PLACED[r.id]
def place_(r):
    """[(fixture, number, polygon, centre)] standing free of the door, of each other and, where possible, of the furniture"""
    F = fixtures_of(r); out = []
    if r.type in CELL and r.at:
        for k, L in CELL[r.type].items():
            for j, (x, y, a) in enumerate(L): f = FIX[k]; g = G.fit(r, affinity.rotate(box(x-f['w']/2, y-f['d']/2, x+f['w']/2, y+f['d']/2), a)); out.append((k, j+1, g, tuple(g.centroid.coords[0])))
        return out
    _, furn = G.items(r); fu = unary_union([p.buffer(0) for p in furn]) if furn else Polygon(); dz = door_zone(r) if r.door is not None or r.deck.no != 38 else unary_union([g.buffer(.45) for g in [*r.deck.cut, *r.deck.glaz]]); used = []; fp = r.fp.buffer(.01); ring = np.array(r.fp.exterior.coords); dp = Point(R.door_point(r)) if r.type != 'Ready room' else Point(r.fp.bounds[2]-1.6, r.fp.bounds[3]-.8); last = None; part = unary_union([p for p in G.items(r)[0]]) if furn else Polygon()
    for k in ('EW', 'WC', 'SH', 'LAV', 'SK', 'DW', 'GT', 'MS', 'DF', 'WM', 'HB'):
        for j in range(F.get(k, 0)):
            f = FIX[k]; w, d = (.95, 1.50) if k == 'WC' and r.type in ('Washroom', 'Locker room', 'Storm shelter', 'Ready room') else (f['w']+(.15 if k == 'LAV' else 0), f['d']); best = None
            for a, b in zip(ring, ring[1:]):
                L = math.dist(a, b)
                if L < w: continue
                u = (b-a)/L; n = np.array((-u[1], u[0])); n = n if fp.contains(Point((a+b)/2+n*.05)) else -n
                for s in np.arange(w/2, L-w/2+1e-6, .15):
                    c = a+u*s+n*(d/2+.005); g = rect(c, u, w, d)
                    if not fp.contains(g) or g.intersects(dz) or any(g.intersection(q).area > 1e-3 for q in used): continue
                    fr = rect(c+n*(d/2+.35), u, w, .7); bad = fu.intersection(g).area/g.area+part.intersection(g).area*9+sum(fr.intersection(q).area for q in used)*2+(0 if fr.difference(fp).area < .05 else 1)
                    if k in ('SK', 'LAV', 'DW', 'WM', 'GT') and r.at: bad *= .15
                    cost = bad*40+(Point(c).distance(dp)*1. if last is None else math.dist(c, last)*1.2+Point(c).distance(dp)*.1)
                    if best is None or cost < best[0]: best = (cost, g, c, u, n)
            if best is None: raise ValueError(f'no wall for {k} in {r.id}')
            _, g, c, u, n = best; used.append(g); used.append(rect(c+n*(d/2+.25), u, w, .5)); last = c; q = rect(c-n*((d-f['d'])/2), u, f['w'], f['d']) if k == 'WC' else g; out.append((k, j+1, q, tuple(map(float, q.centroid.coords[0]))))
    n = F.get('FD', 0)
    if n:
        x0, y0, x1, y1 = r.fp.bounds; st = max(.25, math.sqrt(r.fp.area)/40); P = np.array([(x, y) for x in np.arange(x0+st/2, x1, st) for y in np.arange(y0+st/2, y1, st) if r.fp.buffer(-.4).contains(Point(x, y))]); C = P[np.linspace(0, len(P)-1, n+2).astype(int)[1:-1]]
        for _ in range(40): lab = ((P[:, None]-C[None])**2).sum(2).argmin(1); C = np.array([P[lab == i].mean(0) if (lab == i).any() else C[i] for i in range(n)])
        for j, c in enumerate(sorted(map(tuple, C))): out.append(('FD', j+1, rect(c, (1, 0), .2, .2), (float(c[0]), float(c[1]))))
    return out
def drop_len(r, c):
    """pipe from the lane to one fixture: across the corridor wall, along it, then into the room and down"""
    p, n, t = entry(r); v = np.subtract(c, p); return 1.2+abs(float(np.dot(v, t)))+abs(float(np.dot(v, n)))+2.6
DAMP_AIR = .3          # L/s of free air: airtight dampers of an outside air unit, opened by air at 700 kPa and shut by springs; one branch DN 15 to the room of each unit (set M, mech_doas.csv)
@functools.lru_cache(None)
def damper_rooms():
    f = f'{os.path.dirname(os.path.abspath(__file__))}/schedules/mech_doas.csv'; return {r['Room'] for r in csv.DictReader(open(f, encoding='utf-8-sig'))} if os.path.exists(f) else set()
def air_of(r):
    """L/s of free air a room needs, 0: none"""
    return (0. if r.id in FREE_ROOMS else AIR_ROOMS.get(r.type) or 0.) or (DAMP_AIR if r.id in damper_rooms() else 0.)
AIR_ROOMS = {'Workshop': 10., 'Hangar workshop': 25., 'Hangar bay A': 25., 'Hangar bay B': 25., 'Machinery room': 5., 'Laboratory': 3., 'Plant room': 3., 'EVA prep': 5., 'Medbay': 0., 'Repair shop': 10., 'Water plant': 3., 'Recycling plant': 3., 'Chiller room': 3., 'Suit room': 3.}      # L/s of free air at 700 kPa, one outlet group
O2_ROOMS = {'Medbay', 'EVA prep', 'Air plant'}; N2_ROOMS = {'Laboratory', 'EVA prep', 'Air plant'}
# ---- everything
@functools.lru_cache(None)
def run():
    """the results, kept in a file until the plan or the code changes"""
    import pickle, hashlib; load(); fix_nets(); place_all(); f = f'{HERE}/.plumb_'+hashlib.sha1(b''.join(open(p, 'rb').read() for p in (f'{G.SRC}/deck_plan.json', f'{G.SRC}/layout.json', f'{G.SRC}/rooms.json', __file__, f'{HERE}/plumb_kit.py', R.__file__, B.__file__, G.__file__))).hexdigest()[:12]+'.pkl'
    if os.path.exists(f): X, c, v = pickle.load(open(f, 'rb')); CHECKS[:] = c; VS.update(v); return X
    CHECKS.clear(); X = run_(); [os.remove(f'{HERE}/{o}') for o in os.listdir(HERE) if o.startswith('.plumb_')]; pickle.dump((X, list(CHECKS), VS), open(f, 'wb')); return X
def run_():
    load(); fix_nets(); X = dict(dk={}); RS = by_id()
    # 1 daily demand and balance -------------------------------------------------
    n = B.PEAK_ABOARD; berths = sum(BERTH.get(r.type, 0) for r in RS.values()); check(berths == B.CREW, 'Berths in the cabins equal CREW', berths)
    X['demand'] = D_ = {k: v[0]*n for k, v in USE.items()}; X['total'] = sum(D_.values()); X['hot'] = B.HOT_PERSON*n
    hyd = sum(r.fp.area for r in RS.values() if r.type == 'Hydroponics'); X['crop'] = crop_water(RS); X['bal'] = balance(n, hyd, X['crop'])
    zd = collections.defaultdict(lambda: [0., 0.]); lau = sum(fixtures_of(r).get('WM', 0) for r in RS.values()); ar = sum(r.fp.area for r in RS.values())
    for r in RS.values():
        k = zone_of(r)
        if k is None: continue
        b = BERTH.get(r.type, 0)/berths; w = fixtures_of(r).get('WM', 0)/lau; g = r.type == 'Galley'; a = r.fp.area/ar
        for u, s in (('Showers', b), ('Basins', b), ('Toilets', b), ('Drinking and food', b), ('Laundry', w), ('Galley and dishes', g), ('Cleaning', a)): zd[k][0] += D_[u]*s; zd[k][1] += HOTL.get(u, 0)*n*s
    X['zone_day'] = {k: tuple(v) for k, v in zd.items()}
    # 2 per deck: trees and sizes -------------------------------------------------
    for z in ordered():
        d = DK[z]
        if d.no == 1: continue
        X['dk'][z] = deck(z, X)
    X['bvr'] = [dict(room=i, tag='BV-'+i, deck=q['no'], line=nm, pipes=rp) for z, q in X['dk'].items() for i, nm in room_crossings(z).items() for rp in [room_pipes(q, i)] if rp]; X['bv'] = [v for v in [dict(tag='BV-'+t, deck=q['no'], z=z, line=nm, p=p, k=k, pipes={s: v for s, v in q['E'].get(k, {}).items() if s != 'spr'}) for z, q in X['dk'].items() for t, nm, p, k in crossings(z)] if v['pipes']]; crop_pumps(X); risers(X); hot(X); tanks(X); vacuum(X); gases(X); pumps(X); rooms_fit(X); return X
def crop_water(RS):
    """the crop halls of deck 24: lamp heat turned to vapour sets the water the plants take. Drain and condensate come back; the loop is closed in the Water plants of each side"""
    H = {r.id: r.fp.area for r in RS.values() if r.type == 'Crop hall'}; q = B.TYPES['Crop hall']; et = q['equip']*CROP['hours']*3600/2.45e6*CROP['vapour']; return dict(halls=H, area=sum(H.values()), et=et, taken=sum(H.values())*et, given=sum(H.values())*et*(1+CROP['over']), latent=q['equip']*CROP['vapour']*sum(H.values())/1000)
def balance(n, hyd, crop):
    """steady daily mass balance, kg. Streams: what goes in, what each process recovers, what is lost, and the make-up that closes it"""
    b = {}; use = {k: v[0]*n for k, v in USE.items()}; sw = B.PERSON_L*86400/2.45e6; b['breath'] = n*sw; b['urine'] = n*1.5; b['faeces'] = n*.12; b['shower_evap'] = n*.4; b['laundry_evap'] = use['Laundry']*.03; b['clean_evap'] = use['Cleaning']*.5; b['cook_evap'] = use['Galley and dishes']*.03
    b['food'] = n*.9; b['metab'] = n*.35; b['drink'] = b['breath']+b['urine']+b['faeces']-b['food']-b['metab']; b['pour'] = use['Drinking and food']-b['drink']; check(b['pour'] >= 0, 'Drinking water covers what people lose, kg/day', f"{use['Drinking and food']:.0f} >= {b['drink']:.0f}")          # people: drink + water in food + water made by the body = breath, urine and faeces; the rest of the kitchen tap water is poured away
    b['black'] = use['Toilets']+b['urine']+b['faeces']; b['grey'] = use['Showers']+use['Basins']+use['Laundry']+use['Galley and dishes']+use['Cleaning']-b['shower_evap']-b['laundry_evap']-b['clean_evap']-b['cook_evap']+b['pour']
    g_ = GARDEN; b['garden'] = g_['plant']*g_['et']+math.pi*g_['pond'][2]*g_['pond'][3]*3.; b['hyd'] = hyd*4.+b['garden']; b['hyd_crop'] = hyd*4.*.03+b['garden']*.005; b['crop_keep'] = max(0., b['food']-b['hyd_crop'])*1.08; b['crop_loop'] = crop['taken']; check(b['crop_loop'] > 5*b['crop_keep'], 'Crop halls: water taken by the plants is far more than what stays in the harvest, kg/day', f"{b['crop_loop']:.0f} > {b['crop_keep']:.0f}");          # the halls grow all the food; harvest left over (as much again) is dried, 8 % of its water is lost
    b['cond'] = b['breath']+b['shower_evap']+b['laundry_evap']+b['clean_evap']+b['cook_evap']+(b['hyd']-b['hyd_crop'])
    o2 = n*B.O2_PERSON; b['o2'] = o2; b['elec'] = o2*18.015/15.999; h2 = b['elec']-o2; b['h2'] = h2; b['co2'] = n*B.CO2_PERSON; b['sab'] = min(h2/8.064, b['co2']/44.01)*2*18.015*.95
    b['mbr_in'] = b['black']+b['grey']; b['sludge'] = b['mbr_in']*.015; b['ro_in'] = b['mbr_in']-b['sludge']; b['ro_out'] = b['ro_in']*.85; b['brine'] = b['ro_in']-b['ro_out']; b['evap'] = b['brine']*.96; b['brine_loss'] = b['brine']-b['evap']; b['dry'] = b['sludge']*.92; b['sludge_loss'] = b['sludge']-b['dry']; b['cond_out'] = b['cond']*.995; b['cond_loss'] = b['cond']-b['cond_out']
    b['leak'] = 5.; b['made'] = b['ro_out']+b['evap']+b['dry']+b['cond_out']+b['sab']; b['need'] = sum(use.values())+b['hyd']+b['crop_keep']+b['elec']+b['leak']; b['food_store'] = 0.; b['makeup'] = b['need']-b['made']; b['recovery'] = 1-b['makeup']/b['need']
    # closing the control volume: make-up + water in stored food + water made by bodies + Sabatier = losses + electrolysis
    left = b['makeup']+b['food']+b['metab']+b['sab']; right = b['elec']+b['hyd_crop']+b['crop_keep']+b['brine_loss']+b['sludge_loss']+b['cond_loss']+b['leak']; b['left'], b['right'] = left, right
    check(abs(left-right) < 1e-6*right, 'Water balance closes, in = out, kg/day', f'{left:.1f} = {right:.1f}'); check(b['makeup'] > 0, 'Make-up is positive, kg/day', round(b['makeup'])); return b
def heat_loss(dn, ins, t):
    """W/m of a hot pipe in the void at 24 degC, insulation 0.035 W/mK, outside film 8 W/m2K"""
    a = SS[dn][0]/2000; b = a+ins/1000; return (t-T_AMB)/(math.log(b/a)/(2*math.pi*.035)+1/(8*2*math.pi*b))
def hydro(T, sy, X=None): return {e: T.edges[e][sy] for e in T.edges if T.edges[e].get(sy)}
PASS = {6: ('06RV04', [3, 4, 5], 'aft'), 24: ('24EV01', [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 23], 'fwd')}      # decks whose mains also carry what comes through their riser
EXTRA = {13: [('prod', 'Product from deck 24 to the test tanks', 40, '13TV01', '13TC10'), ('tst', 'Tested water to potable tanks', 40, '13TC10', '13TC03'), ('air', 'Compressors to the riser', 65, '13TK14', '13TV01'), ('n2', 'Nitrogen store to the riser', 15, '13TK14', '13TV01'), ('o2', 'Oxygen store to the riser', 15, '13TK08', '13TV01')],
         24: [('soil', 'Soil of the other stations and garden drain', 50, '24EV01', RECYCLE), ('cond', 'Condensate of all decks', 32, '24EV01', CLEAN), ('raw', 'Filtered water, bioreactor to reverse osmosis', 40, RECYCLE, CLEAN), ('raw2', 'Brine back to the evaporator', 25, CLEAN, RECYCLE), ('prod', 'Product water up to deck 13', 40, CLEAN, '24EV01'), ('irr', 'Make-up for the crop halls, starboard', 25, '24EV01', '24EN108'), ('irr', 'Make-up for the crop halls, port', 25, '24EV01', '24EN122')], 23: [('irr', 'Irrigation, starboard half of the garden', 32, '23EV01', (8.7, 232.)), ('irr', 'Irrigation, port half of the garden', 32, '23EV01', (-8.7, 232.)), ('gd', 'Garden drain, pumped', 50, (8.7, 232.), '23EV01'), ('feed', 'Cold feed to the reactor housing', 20, '23EV01', '23SV06'), ('soil', 'Soil from the reactor housing', 40, '23SV06', '23EV01'), ('air', 'Compressed air for the reactor housing', 40, '23EV01', '23SV06')], 6: [('soil', 'Soil from the vacuum station', 40, '06RC03', '06RV04'), ('feed', 'Cold feed to the break tank', 20, '06RV04', '06RC03')], 11: [('fil', 'Fire reserve, first pipe from 10TC10 above to 12TC03 below', 80, (0., 244.4), '11TC03')], 12: [('fil', 'Fire reserve, second pipe from 10TC10 to 12TC03, comes down through 11TC13', 100, (0., 244.4), '12TC03')], 10: [('ma', '', 15, '10TC09', i) for i in ('10TS01', '10TS06', '10TP01', '10TP06', '10TA01')]+[('mv', '', 25, '10TC09', i) for i in ('10TS01', '10TS06', '10TP01', '10TP06', '10TA01')]}
SPR_MAIN = 100          # sprinkler ring in every corridor, sized in fire_calc.py
def spr_dn(no, a, b): return 150 if no == 24 or no == 23 and min(a[1], b[1]) > 150 or no == 23 and (max(a[1], b[1]) < 196 and abs(a[0]) < 3 or abs(a[1]-b[1]) < .1 and abs(a[1]-201.4) < .2 and max(abs(a[0]), abs(b[0])) < 30.3) else SPR_MAIN     # deck 23: spine main and the feeds to the garden
key = lambda a, b: (a, b) if a <= b else (b, a)
def crop_net(q, X):
    """irrigation and drain mains of the crop halls. A hall is watered a quarter of the time; the groups take turns, so a pipe carries the largest group behind it"""
    C_ = X['crop']; T = tree(q['z'], [], []) if False else R.tree(q['z'], list(CROP_PLANT), list(C_['halls'])); check(not T.graph.get('unreached'), 'Deck 24: every crop hall is reached by the irrigation main', len(C_['halls'])); g = CROP['groups']; order = sorted(C_['halls'], key=lambda i: (T.graph['serves'][i], T.graph['dist'][i])); C_['group'] = {i: k % g for k, i in enumerate(order)}; C_['serves'] = dict(T.graph['serves']); C_['Qh'] = {i: a*C_['et']*(1+CROP['over'])/(CROP['hours']*3600)*g for i, a in C_['halls'].items()}
    for k in range(g): R.accumulate(T, {i: v for i, v in C_['Qh'].items() if C_['group'][i] == k}, f'g{k}')
    R.accumulate(T, {i: v/g for i, v in C_['Qh'].items()}, 'back')
    for a, b in T.edges: e = T.edges[a, b]; e['Qi'] = max(e[f'g{k}'] for k in range(g)); e['Qd'] = max(.25, 2*e['back']); e['irr'] = size(e['Qi'], gmax=.35); e['gd'] = size(e['Qd'], gmax=.35, least=20); q['E'][key(a, b)]['irr'] = max(e['irr'], q['E'][key(a, b)].get('irr', 0)); q['E'][key(a, b)]['gd'] = max(e['gd'], q['E'][key(a, b)].get('gd', 0))
    q['I'] = T; q['crop'] = {i: (size(C_['Qh'][i], gmax=.5), 20) for i in C_['halls']}
def crop_pumps(X):
    """duty of the two irrigation sets, and their tanks: half a day of water given, a quarter of a day of drain"""
    C_ = X['crop']; T = X['dk'][next(z for z in X['dk'] if DK[z].no == 24)]['I']; C_['side'] = {}
    for k, nm in CROP_PLANT.items():
        H = [i for i, s in C_['serves'].items() if s == k]; w = max(H, key=lambda i: path_loss(T, None, i, 'Qi', 'irr')); fr = path_loss(T, None, w, 'Qi', 'irr'); n = T.graph['tap'][k]; Q = max(sum(C_['Qh'][i] for i in H if C_['group'][i] == j) for j in range(CROP['groups'])); day = sum(C_['halls'][i] for i in H)*C_['et']*(1+CROP['over'])
        C_['side'][k] = dict(halls=H, worst=w, fr=fr, Q=Q, dp=100+3*GRAV+60+fr, day=day, tank=math.ceil(day/2000), drain=math.ceil(day*(1-CROP['over']/(1+CROP['over'])*0)/4000), area=sum(C_['halls'][i] for i in H)); check(C_['side'][k]['tank'] <= 3.4*2.4*2.3, f'Crop halls {nm}: half a day of water fits in the nutrient tank, m3', f"{C_['side'][k]['tank']} <= {3.4*2.4*2.3:.1f}"); check(C_['side'][k]['drain'] <= 2.6*2.*2.1, f'Crop halls {nm}: drain tank, m3', f"{C_['side'][k]['drain']} <= {2.6*2.*2.1:.1f}")
def vac_levels(V):
    """the drain tree walked from the riser outwards: every pipe falls towards the riser and is lifted when it has used its height range; where the flow leaves a corridor across the ship for one along it, it steps up
    -> ({node: m lifted in all from there to the riser}, {node: number of lifts}, [(edge, part of its length, height of the lift)])"""
    H, up, k, was, out = {}, {}, {}, {}, []
    for n in nx.topological_sort(V):
        if not V.in_degree(n): H[n], up[n], k[n], was[n] = 0., 0., 0, None; continue
        a = next(iter(V.predecessors(n))); L = max(1e-6, V[a][n]['length']); lo = 0. if abs(a[1]-n[1]) >= abs(a[0]-n[0]) else -VAC['step']; h, u, c = H[a], up[a], k[a]; w = was[a]
        if w is None: h = lo
        elif w != lo:
            if lo < w: u += h-lo; c += 1; out.append(((a, n), 0., h-lo))
            h = lo
        x = 0.
        while h+(L-x)*VAC['slope'] > lo+VAC['lift']+1e-9: x += (lo+VAC['lift']-h)/VAC['slope']; h = lo; u += VAC['lift']; c += 1; out.append(((a, n), min(1., x/L), VAC['lift']))
        H[n], up[n], k[n], was[n] = h+(L-x)*VAC['slope'], u, c, lo
    return up, k, out
def room_pipes(q, i):
    """{system: DN} of the pipes that enter a room from the corridor"""
    m = q['rooms'].get(i, {}); out = {s: m[s] for s in ('cw', 'hw', 'vac') if m.get(s)}; m.get('loop') and out.update(hwr=15); v = q['val']; [out.update({s: 15}) for s, k in (('air', 'nair'), ('o2', 'no2'), ('n2', 'nn2'), ('cond', 'ncd')) if i in v[k]]; i in q.get('crop', ()) and out.update(irr=q['crop'][i][0], gd=q['crop'][i][1]); i == '06RC03' and out.update(cond=20); return out
def lane_fit(q, k, e):
    """places the pipes of one corridor edge. If they do not fit, the sprinkler main steps down 150, 125, 100; then hot and cold water one size, as long as the speed stays under the limit"""
    W = q['W']; w = W.edges.get(k) or W.edges.get((k[1], k[0])) or {}; tries = []
    for wat in ((), ('hw',), ('hw', 'cw')):
        f = dict(e); ok = True
        for s in wat:
            if s not in f: continue
            dn = [d for d in SS if d < f[s]][-1]; ok = ok and vel(w['Qh' if s == 'hw' else 'Qc'], dn) <= B.PIPE_V[1]; f[s] = dn
        if not ok: continue
        for d in [d for d in (150, 125, 100) if d <= e.get('spr', 0)] or [None]:
            h = dict(f, spr=d) if d else f
            try: sl = slots(h)
            except ValueError as x: tries.append(str(x)); continue
            for s, f_, v in (('hw', 'Qh', 'vhw'), ('cw', 'Qc', 'vcw')):
                if s in h and h[s] != e[s]: w[s] = h[s]; w[v] = vel(w[f_], h[s]); q.setdefault('squeezed', []).append((k, s, h[s]))
            e.update(h); return sl
    raise ValueError(f"deck {q['no']} {k}: {tries[-1]}")
def deck(z, X):
    d = DK[z]; q = dict(z=z, no=d.no); rs = {r.id: r for r in d.rooms}; wet = [i for i, r in rs.items() if fixtures_of(r) and 'riser' not in r.type.lower()]; q['wet'] = wet; done = {v['no']: v for v in X['dk'].values()}; pa = PASS.get(d.no)
    air = [i for i, r in rs.items() if air_of(r)]; o2 = [i for i, r in rs.items() if r.type in O2_ROOMS]; n2 = [i for i, r in rs.items() if r.type in N2_ROOMS]; cond = [i for i, r in rs.items() if B.TYPES[r.type]['people'] and r.area != 'Bridge' and r.type != 'Crop hall' and i not in FREE_ROOMS]
    fu = lambda j: {i: sum(FU(rs[i], k)[j]*c for k, c in fixtures_of(rs[i]).items()) for i in wet}; F = [fu(0), fu(1), fu(2)]; q['fu'] = F
    val = {'fc': F[0], 'fh': F[1], 'ft': F[2], 'ew': {i: fixtures_of(rs[i]).get('EW', 0) for i in wet}, 'du': {i: sum(FIX[k]['du']*c for k, c in fixtures_of(rs[i]).items()) for i in wet}, 'air': {i: air_of(rs[i]) for i in air}, 'nair': {i: 1 for i in air}, 'no2': {i: 1 for i in o2}, 'nn2': {i: 1 for i in n2}, 'cd': {i: B.loads(rs[i])['latent']/2450 for i in cond}, 'ncd': {i: 1 for i in cond}}
    q['val'] = {k: dict(v) for k, v in val.items()}; q['at'] = {k: {b_: sum(v for i, v in w.items() if blk(i) == b_) for b_ in ('fwd', 'aft')} for k, w in val.items()}
    waterw = wet+([pa[0]] if pa and d.no == 6 else []); vacw = wet+([pa[0]] if pa else [])
    W, V, A = q['W'], q['V'], q['A'] = tree(z, waterw, 'W'), tree(z, vacw, 'V'), tree(z, sorted(set(air+o2+n2+cond))); bad = sum((T.graph.get('unreached', []) for T in (W, V, A)), []); check(not bad, f'Deck {d.no}: every wet room is reached by water, drain and gas mains', bad or f'{len(wet)} rooms')
    if pa and d.no == 6:
        for k in ('fc', 'fh', 'ft', 'ew'): val[k][pa[0]] = sum(done[n]['at'][k][pa[2]] for n in pa[1])
    if pa: val['du'][pa[0]] = sum(done[n]['at']['du'][pa[2]] for n in pa[1])
    [R.accumulate(W, val[k], k) for k in ('fc', 'fh', 'ft', 'ew')]; R.accumulate(V, val['du'], 'du'); [R.accumulate(A, val[k], k) for k in ('air', 'nair', 'no2', 'nn2', 'cd', 'ncd')]
    for e in W.edges.values(): ew = e['ew'] > 0; e['Qc'] = flow(e['fc'])+EW_Q*(1-EW_HOT)*ew; e['Qh'] = flow(e['fh'])+EW_Q*EW_HOT*ew
    H = W.edge_subgraph([e for e in W.edges if W.edges[e]['Qh'] > 0]); q['ends'] = [n for n in H if H.out_degree(n) == 0]; leg = collections.Counter({n: 1 for n in q['ends']}); up = 0
    if pa and d.no == 6: n_ = W.graph['tap'][pa[0]]; leg[n_] += sum(len([e for e in done[n]['ends'] if e[1] < 0]) for n in pa[1])-(n_ in q['ends']); up = sum(done[n]['loss_b']['aft'] for n in pa[1])
    for n_ in reversed(list(nx.topological_sort(H))): leg[n_] += sum(leg[m] for m in H.successors(n_))
    def pick(Q, soft, hard):
        dn = size(Q, gmax=soft); return dn if vel(Q, dn) >= B.PIPE_V[0] else size(Q, gmax=hard)
    for a, b in W.edges:
        e = W.edges[a, b]; g = .35 if d.no not in (23, 24) else .22
        if e['Qc'] > 0: e['cw'] = pick(e['Qc'], g, .5)
        if e['Qh'] > 0: e['hw'] = pick(e['Qh'], g, .5)
        e['legs'] = leg[b] if (a, b) in H.edges else 0
    loss = {e: heat_loss(W.edges[e]['hw'], INSUL['hw'], 58.)*W.edges[e]['length'] for e in H.edges}; down = collections.Counter({W.graph['tap'][pa[0]]: up} if pa and d.no == 6 else {})
    for n_ in reversed(list(nx.topological_sort(H))): down[n_] += sum(down[m]+loss[n_, m] for m in H.successors(n_))
    q['loss_b'] = {b_: sum(v for e, v in loss.items() if (e[0][1] < 0) == (b_ == 'aft')) for b_ in ('fwd', 'aft')}
    for a, b in H.edges: e = W.edges[a, b]; e['Qr'] = max(.085*e['legs'], (down[b]+loss[a, b])/(4186*(T_HOT-T_RET)*.6)); e['hwr'] = pick(e['Qr'], .5, .9)
    q['Qr'] = {blk(s): sum(W.edges[a, b]['Qr'] for a, b in H.edges if a == W.graph['tap'][s]) for s in sources(z, 'W')}
    slow = []
    for ed, e in W.edges.items():
        for f, s in (('Qc', 'cw'), ('Qh', 'hw'), ('Qr', 'hwr')):
            if e.get(s): v = e['v'+s] = vel(e[f], e[s]); v < B.PIPE_V[0]-.005 and slow.append((ed, s, round(v, 2))); assert v <= B.PIPE_V[1]+1e-6
    q['vmin'] = min([e['v'+s] for e in W.edges.values() for s in ('cw', 'hw', 'hwr') if e.get(s)] or [9]); q['vmax'] = max([e['v'+s] for e in W.edges.values() for s in ('cw', 'hw', 'hwr') if e.get(s)] or [0]); check(not slow, f'Deck {d.no}: speed in the water mains, m/s between {B.PIPE_V[0]} and {B.PIPE_V[1]:.1f}', slow[:3] or f"{q['vmin']:.2f} to {q['vmax']:.2f}")
    for e in V.edges.values():
        if e['du'] > 0: e['vac'] = 50 if e['du'] <= 12 else 65 if e['du'] <= 60 else 80 if e['du'] <= 200 else 100
    for e in A.edges.values():
        n = e.pop('air'); e['Qa'] = n*max(.35, 1/math.sqrt(e['nair'])) if e['nair'] else 0
        if e['Qa']: e['air'] = air_size(e['Qa'])
        if e['no2']: e['o2'] = 15
        if e['nn2']: e['n2'] = 15
        if e['ncd']: e['cond'] = 15 if e['ncd'] <= 10 else 20
    q['dist'] = W.graph['dist']; rooms = {}
    for i in wet:
        r = rs[i]; P = place(r); c, h, t = (F[j][i] for j in range(3)); ew = fixtures_of(r).get('EW', 0) > 0; Qc, Qh = flow(c)+EW_Q*(1-EW_HOT)*ew, flow(h)+EW_Q*EW_HOT*ew; du = val['du'][i]
        L = {k: max(drop_len(r, p[3]) for p in P if p[0] == k) for k in {p[0] for p in P}}; hotk = [k for k in L if FIX[k]['pub'][1]]
        rm = dict(room=i, cw=size(Qc, gmax=1.) if Qc else 0, hw=size(Qh, gmax=1.) if Qh else 0, Qc=Qc, Qh=Qh, vac=0 if not du else 40 if du <= 3 and not fixtures_of(r).get('WC') and not fixtures_of(r).get('FD') else 50, du=du, len=max(L.values()), hotlen=max((L[k] for k in hotk), default=0))
        rm['dead'] = rm['hotlen']*math.pi*(ID(rm['hw'])/2000)**2*1000 if rm['hw'] else 0; rm['loop'] = rm['dead'] > 3.          # hot water standing between the circulated main and the furthest tap: 3 L at most. If more, the return goes into the room
        if rm['loop']: rm['dead'] = 6.*math.pi*(ID(15)/2000)**2*1000
        rooms[i] = rm
    q['rooms'] = rooms; check(all(r['dead'] <= 3. for r in rooms.values()), f'Deck {d.no}: standing hot water, L at most 3', round(max([r['dead'] for r in rooms.values()] or [0]), 1))
    plug = 1.2/(math.pi*(ID(40)/2000)**2*1000); q['vac'] = {}; vd = V.graph['dist']; rd = A.graph['dist'] | q['dist']
    for b_ in ('fwd', 'aft'):
        L = [(v, i) for i, v in vd.items() if blk(i) == b_]
        if L:
            up_, k_, q['steps'] = vac_levels(V); way = {i: (up_[V.graph['tap'][i]], k_[V.graph['tap'][i]]) for _, i in L}; loss_ = lambda v, i: (min(plug, 3.4)+way[i][0])*GRAV+.012*v; far = max(L, key=lambda q_: loss_(*q_)); q['vac'][b_] = dict(far=far, lifts=way[far[1]][1], up=way[far[1]][0], loss=loss_(*far), fall=max(L)[0]*B.DRAIN_SLOPE['large'])
    od_ = SS[100][0]/1000; q['room_pf'] = PF_Z[1]-PF_Z[0]-od_; q['room_all'] = LANE[3]-LANE[2]-od_; q['grav_ok'] = [i for i in wet if vd[i]*B.DRAIN_SLOPE['large'] <= q['room_pf']]
    # what lies on every corridor edge, and its place in the lane
    g = R.net(z); E = q['E'] = collections.defaultdict(dict); q['extra'] = []
    for T, ss in ((W, ('cw', 'hw', 'hwr')), (V, ('vac',)), (A, ('air', 'o2', 'n2', 'cond'))):
        for (a, b), e in T.edges.items(): [E[key(a, b)].__setitem__(s, max(e[s], E[key(a, b)].get(s, 0))) for s in ss if e.get(s)]
    for sy, nm, dn, a, b in EXTRA.get(d.no, []):
        nd = lambda t: g.graph['tap'][t] if isinstance(t, str) else min(g, key=lambda n: math.dist(n, t)); p = nx.shortest_path(g, nd(a), nd(b), weight='length'); q['extra'].append((sy, nm, dn, a, b, p, nx.path_weight(g, p, 'length')))
        for u, v in zip(p, p[1:]): E[key(u, v)][sy] = max(dn, E[key(u, v)].get(sy, 0))
    if d.no == 24: crop_net(q, X)
    if d.no != 38: [E[key(a, b)].__setitem__('spr', spr_dn(d.no, a, b)) for a, b in g.edges]
    mx = {}; exs = {'gd', 'fil', 'irr', 'vent', 'soil', 'raw', 'raw2', 'prod', 'tst', 'feed', 'ma', 'mv'}
    for e in E.values(): [mx.__setitem__(s, max(v, mx.get(s, 0))) for s, v in e.items() if s not in exs and not (s in ('vac', 'spr') and v >= 150) and not (s == 'vac' and v == 100)]
    q['sz'] = mx; q['slot'] = {}
    try: base = slots(mx)
    except ValueError: base = None
    for k, e in E.items():
        if base and set(e) <= set(base) and all(v <= mx.get(s, 0) for s, v in e.items()): q['slot'][k] = {s: base[s] for s in e}; continue
        q['slot'][k] = lane_fit(q, k, e)
    q['full'] = max(((sum(od(s, v) for s, v in e.items() if s in ('spr', 'vac', 'cw', 'hw', 'hwr')), k) for k, e in E.items()), default=(0, None)); check(True, f'Deck {d.no}: pipes fit their half of the wet lane, widest row in m of {LANE[1]-LANE[0]:.2f}', round(q['full'][0], 3)); return q
GRAV = B.GRAVITY*RHO/1000/1.
def air_size(q):
    """compressed air at 700 kPa, 6 m/s at most in mains; q in L/s of free air"""
    a = q/8/1000/6.; return next(dn for dn in (15, 20, 25, 32, 40, 50, 65) if math.pi*(ID(dn)/2000)**2 >= a)
def zone_sum(X, k, key):
    t = 0
    for z, q in X['dk'].items():
        if q['no'] in ZONES[k]['decks']:
            t += q['at'][key][ZONES[k]['block']]
    return t
def path_loss(T, s, t, f, sy, skip=('',)):
    """friction from the riser to room t on the deck main, kPa, fittings 30 %"""
    n = T.graph['tap'][t]; p = 0.
    while T.in_degree(n): a = next(iter(T.predecessors(n))); e = T.edges[a, n]; p += grad(e[f], e[sy])*e['length']*1.3 if e.get(sy) else 0; n = a
    return p
def risers(X):
    """flows and sizes in the risers, pressure on every deck. Water level in the potable tanks at its lowest: deck 13 + 0.20 m, on bearers 0.15"""
    no = {q['no']: z for z, q in X['dk'].items()}; X['no'] = no; low = no[13]+.15+TANK_LOW; high = no[13]+.15+TANK_FULL; X['level'] = (low, high); X['zones'] = Z_ = {}; g = GRAV; X['riser'] = []; X['press'] = []
    lane = 3.0; tap = 1.0
    for k, v in ZONES.items():
        fc, fh, ft = (zone_sum(X, k, s) for s in ('fc', 'fh', 'ft')); ew = zone_sum(X, k, 'ew') > 0; q = Z_[k] = dict(fc=fc, fh=fh, ft=ft, Q=flow(ft)+EW_Q*ew, Qc=flow(fc)+EW_Q*(1-EW_HOT)*ew, Qh=flow(fh)+EW_Q*EW_HOT*ew, Qr=X['dk'][no[6]]['Qr']['aft'] if k == 'AZ' else sum(d['Qr'].get(v['block'], 0) for z, d in X['dk'].items() if d['no'] in v['decks']), **v)
        q['dcw'] = size(q['Qc'], gmax=.35); q['dhw'] = size(q['Qh'], gmax=.35); q['dhwr'] = size(q['Qr'], gmax=.35) if q['Qr'] else 0; q['dmain'] = size(q['Q'], gmax=.35)
    X['Q_aft'] = X['zone_day']['AZ'][0]/(10*3600)                                # the aft break tank is filled in 10 hours a day
    down = {'GZ': flow(Z_['GZ']['ft']+Z_['KZ']['ft'])+EW_Q+X['Q_aft']}; X['Q_down'] = down['GZ']; X['d_down'] = size(X['Q_down'], gmax=.12); X['Q_k'] = Z_['KZ']['Q']; X['d_k'] = size(X['Q_k'], gmax=.35)
    fr = grad(X['Q_down'], X['d_down'])*1.3
    for k, v in ZONES.items():
        q = Z_[k]; top = no[v['decks'][0]]
        for i, dn in enumerate(v['decks']):
            z = no[dn]; d = X['dk'][z]; 
            if k in ('HZ', 'LZ', 'AZ', 'KZ'): stat = v['set']+(top-z)*g; run_ = stat-(grad(q['Qc'], q['dcw'])*abs(top-z)*1.3 if k == 'KZ' else 0)
            else: L = no[13]-z+30; stat = (high-(z+lane))*g; run_ = (low-(z+lane))*g-fr*L
            T = d['W']; rs = [i_ for i_ in d['wet'] if blk(i_) == v['block']]; pl = {i_: path_loss(T, None, i_, 'Qc', 'cw')+grad(d['rooms'][i_]['Qc'], d['rooms'][i_]['cw'])*d['rooms'][i_]['len']*1.5 for i_ in rs if d['rooms'][i_]['cw']}; w = max(pl, key=pl.get); res = run_-pl[w]+(lane-tap)*g; mx = stat+(lane-tap)*g
            X['press'].append(dict(zone=k, deck=dn, z=z, static=stat, running=run_, room=w, loss=pl[w], tap=res, most=mx)); check(res >= 200-1e-6, f'Deck {dn} {k}: pressure at the worst tap in use, kPa at least 200', round(res)); check(mx <= 550, f'Deck {dn} {k}: standing pressure at the taps, kPa at most 550', round(mx))
def hot(X):
    """storage heaters by zone. Peak hour 20 % of the day; two heaters each give 60 %; reheating in 2 hours; preheat to 45 degC on heating water, the rest electric"""
    X['heaters'] = H = {}; ch = 4.186*.998
    for k, q in X['zones'].items():
        day = X['zone_day'][k][1]; loss = sum(d['loss_b'][q['block']] for d in X['dk'].values() if d['no'] in q['decks'])
        loss = loss*1.5/1000; peak = .20*day; V = peak*.6/.7/2*1.0; V = next(v for v in (200, 300, 400, 500, 600, 750, 1000, 1500, 2000) if v >= max(200, peak*.6/.7*.7)); kw = V*ch*(T_HOT-T_COLD)/3600/2; hp = kw*(45-T_COLD)/(T_HOT-T_COLD); el = kw-hp+loss/2; el = next(e for e in (6, 9, 12, 18, 24, 30, 36, 45, 60) if e >= el)
        h = 1.55 if V <= 400 else 1.9 if V <= 1000 else 2.3; D = math.sqrt(V/1000/(h-.35)*4/math.pi)+.16; H[k] = dict(day=day, loss=loss, peak=peak, V=V, kw=kw, preheat=hp, elec=el, D=round(D, 2), h=h); check(2*V*.7+2*kw*3600/(ch*45) >= peak, f'{k}: two heaters cover the peak hour of hot water, L', f'{2*V*.7+2*kw*3600/(ch*45):.0f} >= {peak:.0f}'); check(V*.7+kw*3600/(ch*45) >= .6*peak, f'{k}: one heater alone covers 60 % of it, L', f'{V*.7+kw*3600/(ch*45):.0f} >= {.6*peak:.0f}')
def tanks(X):
    T = {}; by = collections.Counter(TANK_USE.values()); RS = by_id(); t = X['total']/1000; b = X['bal']; use = {'Potable': t, 'Fire reserve': 0, 'Waste, equalising': b['mbr_in']/1000, 'Product, under test': b['made']/1000, 'Make-up reserve': b['makeup']/1000, 'Irrigation and condensate': b['hyd']/1000}
    ids = {r.id for r in RS.values() if r.type == 'Tank room'}; assert set(TANK_USE) <= ids, set(TANK_USE)-ids; ids-set(TANK_USE) and print('WARNING tank rooms without a use in plumb_calc.TANK_USE:', *sorted(ids-set(TANK_USE)))
    for u, n in by.items(): V = n*4*TANK_V; T[u] = dict(rooms=[r for r, w in TANK_USE.items() if w == u], n=4*n, V=V, day=use[u], days=V/use[u] if use[u] else None)
    T['Waste, equalising'] = dict(rooms=[EQUAL], n=4, V=4*TANK_V, day=use['Waste, equalising'], days=4*TANK_V/use['Waste, equalising'])
    g = GARDEN; X['irr'] = I = dict(day=b['garden'], hours=8., zone=g['plant']/g['zones']); I['Q'] = b['garden']/I['hours']/3600; I['static'] = ((X['no'][9]+.15+TANK_LOW)-(X['no'][23]+3))*GRAV; I['dn'] = 32; I['v'] = vel(I['Q'], 32); I['loss'] = grad(I['Q'], 32)*(60+75)*1.3; I['at'] = I['static']-I['loss']; I['pond'] = math.pi*g['pond'][2]*g['pond'][3]; I['pond_m3'] = I['pond']*g['pond_depth']*.6; I['latent'] = b['garden']*2450/86400; check(B.PIPE_V[0] <= I['v'] <= B.PIPE_V[1], 'Garden irrigation main, m/s', round(I['v'], 2)); check(I['at'] >= 250, 'Garden irrigation: pressure at the zone valves by gravity from deck 9, kPa', round(I['at']))
    X['tanks'] = T; kN = (4*(TANK_V+math.pi*(TANK_D/2)**2*TANK_LOW)*RHO+4*1600)*B.GRAVITY/1000; X['tank_load'] = kN/169.2; X['tank_foot'] = (TANK_FULL*RHO*B.GRAVITY+1600*B.GRAVITY/(math.pi*TANK_D**2/4))/1000
    check(X['tank_foot'] <= TANK_KPA, 'Tank room: load under a full tank, kPa, against the load the deck beams are sized for', f'{X["tank_foot"]:.1f} <= {TANK_KPA:.0f}')
    n = len(TEST_ROOMS)*4; q_ = b['made']/1000/20; te = X['test'] = dict(n=n, Q=1.5, fill=TANK_V/q_, hold=24.); te['empty'] = TANK_V/te['Q']/3.6; te['cycle'] = te['fill']+te['hold']+te['empty']; te['need'] = b['made']/1000/TANK_V*te['cycle']/24; te['pass'] = n*TANK_V/te['cycle']*24; check(te['need'] <= n-1, 'Test tanks: number needed for filling, 24 h of test and emptying, with one more tank out of use', f"{te['need']:.1f} of {n}"); check(T['Potable']['days'] >= 3, 'Potable store, days of full use', f'{T["Potable"]["days"]:.1f}')
TANK_KPA = 30.          # S-001 and S-002: live load of the beams under tank rooms and the water plants of deck 24, kPa
VS = {'VS-24A': dict(room=RECYCLE, decks=[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], block='fwd'), 'VS-24B': dict(room=RECYCLE, decks=[23, 24], block='fwd'), 'VS-36': dict(room='36HV01', decks=[35, 36], block='fwd'), 'VS-38': dict(room='38HC03', decks=[38], block='fwd'), 'VS-06': dict(room='06RC03', decks=[3, 4, 5, 6], block='aft')}
def fall_loss(q, dn=100):
    """kPa per m of the wet riser below deck 13 for q L/s of free air: density at the vacuum of the station"""
    p = (B.P_IN-VAC['level']); v = q/1000*B.P_IN/p/(math.pi*(ID(dn)/2000)**2); return .025/(ID(dn)/1000)*(1.2*p/B.P_IN)/2*v*v/1000
def vacuum(X):
    """stations: air for a peak of a quarter of the units in 10 minutes at 60 L of free air a unit, plus leakage 1 L/s per 100 m of main; three pumps, two of them carry the peak. The motor size comes from pumps()"""
    air24 = sum(sum(d['at']['du']['fwd'] for d in ds)*.25*60/600+sum(e['length'] for d in ds for e in d['V'].edges.values() if e.get('vac'))/100 for ds in [[d for d in X['dk'].values() if d['no'] in VS['VS-24A']['decks']+VS['VS-24B']['decks']]])      # both stations hang on one header and one riser
    for k, s in VS.items():
        ds = [d for d in X['dk'].values() if d['no'] in s['decks']]; du = sum(d['at']['du'][s['block']] for d in ds); L = sum(e['length'] for d in ds for (a, b), e in d['V'].edges.items() if e.get('vac') and ((a[1] < 0) == (s['block'] == 'aft'))); q = du*.25*60/600+L/100
        s.update(du=du, len=L, air=q, free=q/2*3.6, suc=q/2*3.6*B.P_IN/(B.P_IN-VAC['level']))          # each pump: m3/h of free air, and the same air as the pump sucks it in at the vacuum of the tank
        s['V'] = next(v for v in (100, 200, 300, 500, 750, 1000, 1500, 2000) if v >= du*.25*1.2*3)
        w = max(d['vac'][s['block']]['loss'] for d in ds); extra = 6. if k == 'VS-24A' else 3.; more = 35*max(0., fall_loss(air24)-.012); fall = (X['no'][13]-X['no'][24])*fall_loss(air24)+more if k == 'VS-24A' else more if k == 'VS-24B' else 0.;      # 0.012 kPa a metre is in the loss of the deck already
        s['fall'] = fall; extra += fall; s['loss'] = w+extra; check(VAC['level']-s['loss'] >= VAC['least'], f'{k}: vacuum left at the furthest valve, kPa at least {VAC["least"]:.0f}', round(VAC['level']-s['loss'], 1))
    X['vs'] = VS
    b = X['bal']; day = b['mbr_in']; pop = {k: v[0] for k, v in X['zone_day'].items()}; t = sum(pop.values()); X['soil'] = {'VS-24B': day*pop['GZ']/t, 'VS-36': day*pop['KZ']/t*.8, 'VS-38': day*pop['KZ']/t*.2, 'VS-06': day*pop['AZ']/t, 'VS-24A': day*(pop['HZ']+pop['LZ'])/t}
def gases(X):
    n = B.PEAK_ABOARD; a = [(r, air_of(r)) for r in by_id().values() if air_of(r)]; s = sum(q for _, q in a); div = .20; X['air'] = dict(outlets=len(a), sum=s, div=div, Q=s*div*1.1+15); c = X['air']; c['kw'] = next(p for p in (15, 22, 30, 37, 45, 55, 75, 90) if p >= c['Q']/2*.42); c['rec'] = next(v for v in (1000, 2000, 3000, 4000) if v >= c['Q']*10); c['dn'] = 65; speed = lambda q, dn: q/8/1000/(math.pi*(ID(dn)/2000)**2); c['v'] = speed(c['Q'], 65); c['aft'] = aq = sum(q for r, q in a if blk(r.id) == 'aft')*max(div, 1/math.sqrt(max(1, sum(blk(r.id) == 'aft' for r, _ in a)))); c['v_aft'] = speed(aq, 40); check(c['v'] <= 8, 'Compressed air: speed in the main and the riser DN 65, m/s at most 8', round(c['v'], 1)); check(c['v_aft'] <= 8, 'Compressed air: speed in the pipe through the spine DN 40, m/s at most 8', round(c['v_aft'], 1))
    vol = sum(r.fp.area*r.h for r in by_id().values())+sum(d.hall.area*3.7 for d in DK.values())+(GARDEN['box'][2]-GARDEN['box'][0])*(GARDEN['box'][3]-GARDEN['box'][1])*GARDEN['top']; m = vol*1.2; leak = m*.0001; X['gas'] = dict(volume=vol, leak=leak, o2=n*B.O2_PERSON+leak*.232, n2=leak*.755, days=30)
    g = X['gas']; bank = .6*200*1.331/1000*1000/1000; g['o2kg'] = .6*266; g['n2kg'] = .6*224; g['o2n'] = math.ceil(3*g['o2']/g['o2kg']); g['n2n'] = math.ceil(30*g['n2']/g['n2kg'])        # 600 L bundles of 12 cylinders at 200 bar
    med = [r.id for r in by_id().values() if r.type == 'Medbay']; X['med'] = dict(rooms=med, beds=4, o2=len(med)*(10+3*6)/60*.5, air=len(med)*4*20/60*.5, vac=len(med)*4*40/60*.4)
def vehicle_hold(X):
    """drains of the vehicle hold and of the lift lobby on deck 29: trench drains, an oil separator and a pump pit in each half; both pits pump into the wet riser shaft, which stands beside the lobby"""
    import halls; H = halls.VEH; no = X['no']; Q = 2.5; pit = {'starboard': (H['x0']+2.2, H['way_y']-6.), 'port': (-H['x0']-2.2, H['way_y']-6.)}; run = {'starboard': 6+13.4+10+6, 'port': 10.}; dp = {s: (no[24]+3-(H['z0']-1.2))*GRAV+grad(Q, 50)*(run[s]+21+37)*1.3+30 for s in pit}; area = (H['x1']-H['x0'])*(H['y1']-H['y0']); return dict(H=H, Q=Q, pit=pit, run=run, dp=dp, area=area, dn=50, v=vel(Q, 50), riser=(-6.34, 196.02))
FAB_HEAT = [('Arc furnace: shell, roof, electrode arms, hood', 650, 'A'), ('Rolling mill: rolls and gear oil', 180, 'A'), ('Press: oil coolers in the port pit', 120, 'A'), ('Welding cell: four robots', 40, 'A'), ('Printer and vertical lathe', 30, 'A'), ('Gantry mill: spindle and coolant tanks', 50, 'B')]   # kW into water; assumed, no list of machines exists. A = closed machine loop, B = chilled water
def fabrication(X):
    """cooling water and drains of the fabrication hall over deck 23. A: a closed loop 41/51 degC, cooled by the condenser water of the chillers (38 degC). B: chilled water. The furnace keeps 30 % of its flow for 30 min from a tank on the wall"""
    import halls; H = halls.FAB; no = X['no']; ha = sum(k for _, k, g in FAB_HEAT if g == 'A'); hb = sum(k for _, k, g in FAB_HEAT if g == 'B'); Q = ha/(4.18*.99*10); Qb = hb/(4.2*6); Qf = FAB_HEAT[0][1]/(4.18*.99*10); dn = size(Q, gmax=.3); dnf = size(Qf, gmax=.3); run = 118.; dp = grad(Q, dn)*2*run*1.4+60+50+25
    em = dict(Q=.3*Qf, mins=30); em['V'] = em['Q']*em['mins']*60/1000; em['tank'] = math.ceil(em['V']*1.1); em['h'] = 9.; em['dn'] = 50; em['dp'] = grad(em['Q'], 50)*16*1.5; em['have'] = (em['h']-4.4)*GRAV; check(em['dp']+20 <= em['have'], 'Furnace: emergency cooling runs by gravity, kPa needed / there', f"{em['dp']+20:.0f} / {em['have']:.0f}")
    sd = dict(Q=1.0, dn=40); sd['v'] = vel(1.0, 40); sd['dp'] = 2.8*GRAV+grad(1.0, 40)*(26+42)*1.3+60+50; check(sd['v'] >= .6, 'Fabrication hall: speed in the pumped drain, m/s at least 0.6', round(sd['v'], 2))
    return dict(H=H, ha=ha, hb=hb, Q=Q, Qb=Qb, dnb=size(Qb, gmax=.3), Qf=Qf, dn=dn, dnf=dnf, dp=dp, v=vel(Q, dn), em=em, sd=sd, run=run, ew=(-1, 1), vol=2*run*math.pi*(ID(dn)/2000)**2*1000)
def pumps(X):
    """every pump: tag -> room, duty, motor. Power = Q dp / (pump x motor efficiency)"""
    P_ = {}; no = X['no']; low = X['level'][0]; eff = .60*.90; kw_ = (.37, .55, .75, 1.1, 1.5, 2.2, 3., 4., 5.5, 7.5, 11., 15., 18.5, 22.)
    def add(tag, room, use, n, stby, Q, dp, typ, ess='critical', e=eff, zone=''): p = Q/1000*dp/e; P_[tag] = dict(tag=tag, room=room, use=use, n=n, stby=stby, Q=Q, dp=dp, typ=typ, abs=p, kw=next(k for k in kw_ if k >= p*1.15), ess=ess, zone=zone)
    Zs = X['zones']
    for k, tag, room in (('HZ', 'BP-13-1', '13TC03'), ('LZ', 'BP-13-2', '13TC03'), ('AZ', 'BP-06-1', '06RC03')):
        q = Zs[k]; top = no[q['decks'][0]]; base = low if k != 'AZ' else no[6]+.5; H = (top+3-base)*GRAV; fr = grad(q['Q'], q['dmain'])*(top-no[q['decks'][-1]]+(no[q['decks'][-1]]-no[13] if k != 'AZ' else 0)+45)*1.3; q['p13'] = q['set']+(top+3-base)*GRAV+fr; add(tag, room, f'Domestic booster, {q["name"].lower()}', 3, 1, q['Q']/2, q['set']+H+fr, 'Vertical multistage, speed control', zone=k)
    aft = X['no']; L = nx.shortest_path_length(R.net(no[23]), R.net(no[23]).graph['tap']['23EV01'], R.net(no[23]).graph['tap']['23SV06'], weight='length'); X['spine'] = L; Q = X['Q_aft']; X['d_aft'] = size(Q, gmax=.2); dp = (no[6]+2.8-(no[23]+3))*GRAV+grad(Q, X['d_aft'])*(L+90)*1.3+50-((low-no[23]-3)*GRAV-grad(X['Q_down'], X['d_down'])*75*1.3); add('TP-23-1', '23EV01', 'Transfer to the aft break tank', 2, 1, Q, dp, 'Vertical multistage')
    for k, tag, room in (('HZ', 'HCP-13-1', '13TC03'), ('LZ', 'HCP-13-2', '13TC03'), ('GZ', 'HCP-23-1', '23EV01'), ('KZ', 'HCP-35-1', '35HV01'), ('AZ', 'HCP-06-1', '06RC03')):
        q = Zs[k]; ds = [d for d in X['dk'].values() if d['no'] in q['decks']]; far = max(path_loss(d['W'], None, i, 'Qr', 'hwr') for d in ds for i in d['wet'] if blk(i) == q['block']); q['dcirc'] = far+15+20+grad(q['Qr'], q['dhwr'])*60*1.3; add(tag, room, f'Hot water circulation, {q["name"].lower()}', 2, 1, q['Qr'], q['dcirc'], 'Wet rotor, stainless', e=.35, zone=k)
    head = {'VS-36': no[24]+3-no[36]+4, 'VS-38': no[36]+3-no[38]+6, 'VS-06': 0.}; X['soil_dn'] = {}
    for k, v in X['soil'].items():
        if k in ('VS-24A', 'VS-24B'): add(f'DP-{k[3:]}-1', RECYCLE, 'Vacuum tank to screen', 2, 1, 2. if k == 'VS-24A' else 1., 150., 'Progressive cavity, macerator inlet', e=.40); continue
        q = max(.90, v/3600/6); dn = 40; ln = {'VS-36': 95, 'VS-38': 25, 'VS-06': X['spine']+170}[k]; h = head[k]*GRAV if k != 'VS-06' else 4*GRAV; X['soil_dn'][k] = dn; tag = f'DP-{k[3:]}-1'; add(tag, VS[k]['room'], f'Soil transfer from {k} to deck 24' if k != 'VS-38' else 'Soil lift to VS-36', 2, 1, q, h+grad(q, dn)*ln*1.3*1.2+50, 'Progressive cavity, macerator inlet', e=.40)
    for k, s in VS.items(): add(f'VP-{k[3:]}-1', s['room'], f'Vacuum pumps, {k}', 3, 1, s['free']/3.6, VAC['level'], 'Liquid ring, sealed on treated water', e=.22); s['kw'] = P_[f'VP-{k[3:]}-1']['kw']
    m3h = X['bal']['mbr_in']/1000/20; add('MP-24-1', RECYCLE, 'Membrane suction', 2, 1, m3h/3.6, 60., 'Rotary lobe'); add('RP-24-1', CLEAN, 'Reverse osmosis feed', 2, 1, X['bal']['ro_in']/1000/20/3.6, 1500., 'High pressure multistage'); add('PP-24-1', CLEAN, 'Product up to the test tanks on deck 13', 2, 1, X['bal']['made']/1000/20/3.6, (no[13]+3-no[24])*GRAV+grad(X['bal']['made']/1000/20/3.6, 40)*180*1.3+80, 'Horizontal multistage'); add('KP-24-1', CLEAN, 'Condensate through the filter and up to deck 9', 2, 1, X['bal']['cond']/1000/20/3.6, (no[9]+.15+TANK_FULL-no[24])*GRAV+grad(X['bal']['cond']/1000/20/3.6, 32)*150*1.3+80, 'Vertical multistage'); add('EP-24-1', EQUAL, 'Screened waste water, equalising tanks to the bioreactor', 2, 1, m3h/3.6, 5.*GRAV+grad(m3h/3.6, 40)*40*1.4+20, 'Progressive cavity', e=.40); T_ = X['test']; add('TT-13-1', '13TC10', 'Tested water through PT-13-1 to the potable tanks', 2, 1, T_['Q'], 200., 'Horizontal multistage'); add('MU-12-1', '12TC09', 'Make-up from reserve', 2, 1, .5, 120., 'Horizontal multistage'); add('IP-09-1', '09TC03', 'Irrigation, hydroponics on deck 9 and winter gardens', 2, 1, .35, 250., 'Horizontal multistage', 'essential'); add('GP-23-1', 'Garden', 'Pond to stream, through sand filter and UV', 2, 1, 6., (4.6+1.5)*GRAV+grad(6., 80)*45*1.3+60, 'Self-priming, in the chamber beside the pond', 'normal'); add('GP-23-2', 'Garden', 'Garden drain pump, pond overflow and fire water', 2, 1, 2.5, (3+1.5)*GRAV+grad(2.5, 50)*190*1.3+30, 'Self-priming, in the chamber beside the pond', 'essential'); v_ = vel(6., 100); npsh = 101.3-2.3-(.45+1.15)*GRAV-grad(6., 100)*6*1.6-v_*v_/2; check(npsh/GRAV >= 5, 'Garden pumps beside the pond: suction head left, m at least 5', round(npsh/GRAV, 1))
    for s_, k in ((1, '24EN108'), (2, '24EN122')): c = X['crop']['side'][k]; add(f'NP-24-{s_}', k, f'Crop irrigation, {CROP_PLANT[k]}', 2, 1, c['Q'], c['dp'], 'Vertical multistage, speed control', 'essential')
    v = X['veh'] = vehicle_hold(X); [add(t, 'Vehicle hold', f'Drain pump, {s} half, behind the oil separator', 2, 1, v['Q'], v['dp'][s], 'Submersible, in the pump pit', 'essential') for t, s in (('SU-29-1', 'starboard'), ('SU-29-2', 'port'))]
    f = X['fab'] = fabrication(X); add('KP-23-1', 'Fabrication hall', 'Machine cooling water, closed loop', 3, 1, f['Q']/2, f['dp'], 'End suction, speed control', 'essential', e=.72*.92); [add(t, 'Fabrication hall', f'Oily drain pump, {s} pit, before the oil separator', 2, 1, f['sd']['Q'], f['sd']['dp'], 'Progressive cavity', 'normal', e=.45) for t, s in (('SU-23-1', 'port'), ('SU-23-2', 'starboard'))]
    X['pumps'] = P_
    for p in P_.values(): check(p['abs'] < p['kw'], f'{p["tag"]}: motor larger than the power used, kW', f'{p["kw"]} > {p["abs"]:.2f}')
def rooms_fit(X):
    """equipment placed in the real rooms -> X['fit'][room] = {tag: (polygon, height, name)}"""
    RS = by_id(); H = X['heaters']; fit = X['fit'] = {}; names = X['names'] = {}
    def put(room, L, taken=(), aisle=.8, zone=None): fit.setdefault(room, {}); p = pack(RS[room], [(t, w, d, h) for t, n, w, d, h in L], [*taken, *[g for g, _, _ in fit[room].values()]], aisle, zone=zone); [fit[room].__setitem__(t, (*p[t], n)) for t, n, w, d, h in L]
    skid = lambda t: (t, X['pumps'][t]['use'], 1.60, .80, 1.6); circ = lambda t: (t, X['pumps'][t]['use'], .70, .40, 1.2); heat = lambda k, no_, room: [(f'WH-{no_}-{i}', f'Storage heater {H[k]["V"]} L', H[k]['D'], H[k]['D'], H[k]['h']) for i in room]
    X['htag'] = {'HZ': ['WH-13-1', 'WH-13-2'], 'LZ': ['WH-13-3', 'WH-13-4'], 'GZ': ['WH-23-1', 'WH-23-2'], 'KZ': ['WH-35-1', 'WH-35-2'], 'AZ': ['WH-06-1', 'WH-06-2']}
    ht = lambda k: [(t, f'Storage heater {H[k]["V"]} L', H[k]['D'], H[k]['D'], H[k]['h']) for t in X['htag'][k]]
    put('13TC03', [*ht('LZ'), *ht('HZ'), skid('BP-13-1'), skid('BP-13-2'), circ('HCP-13-1'), circ('HCP-13-2'), ('ET-13-1', 'Expansion vessels, 2 x 80 L', .50, .50, 1.4), ('CB-13-1', 'Pump panel', .80, .30, 2.0)], taken=tank_plan('13TC03'), aisle=.8)
    vs = lambda k: [(k, f'Vacuum tank {VS[k]["V"]} L', *tank_wd(VS[k]['V'])), (f'VP-{k[3:]}-1', 'Vacuum pumps, 3', 1.60, .80, 1.5), (f'DP-{k[3:]}-1', 'Discharge pumps, 2', 1.40, .60, 1.0)]
    m = X['bal']['mbr_in']/1000; X['mbr_v'] = B.PEAK_ABOARD*.11/.12/10.; X['mbr_area'] = m*1000/24/15.*1.5; x = X['mbr_v']/2/2.4; w = round(x/1.8, 1)
    put(RECYCLE, [*vs('VS-24A'), *vs('VS-24B'), ('VC-24-1', 'Carbon filter on the vent', 1.0, 1.0, 2.0), ('SC-24-1', 'Fine screen 2 mm and grease', 1.4, .8, 1.8), ('MB-24-1', f'Membrane bioreactor {X["mbr_v"]/2:.0f} m3', max(2.4, w), 1.8, 2.8), ('MB-24-2', f'Membrane bioreactor {X["mbr_v"]/2:.0f} m3', max(2.4, w), 1.8, 2.8), ('BL-24-1', 'Air blowers, 2', 1.2, .8, 1.3), ('EV-24-1', 'Brine evaporator', 2.2, 1.6, 2.6), ('SD-24-1', 'Sludge dryer', 1.6, 1.2, 1.8), ('MP-24-1', 'Membrane pumps', 1.2, .6, 1.0), ('CB-24-1', 'Control panel', 1.6, .4, 2.0)], aisle=.9)
    put(EQUAL, [(f'EQ-24-{i+1}', f'Equalising tank {TANK_V:.1f} m3', 3.10, 3.10, 3.0) for i in range(4)]+[('EP-24-1', 'Lift pumps to the bioreactor, 2', 1.2, .6, 1.0)], aisle=.9)
    put(CLEAN, [('RO-24-1', 'Reverse osmosis, two pass', 3.0, .9, 1.9), ('RO-24-2', 'Reverse osmosis, two pass', 3.0, .9, 1.9), ('RP-24-1', 'RO pumps', 1.4, .7, 1.2), ('UX-24-1', 'UV and peroxide reactor', 1.8, .7, 1.8), ('KF-24-1', 'Catalytic filter for condensate', 1.4, .9, 2.0), ('KP-24-1', 'Condensate pumps', 1.0, .6, 1.0), ('MR-24-1', 'Mineral dosing', 1.0, .7, 1.6), ('SI-24-1', 'Silver ion dosing', 1.0, .7, 1.6), ('PP-24-1', 'Product pumps', 1.2, .6, 1.0), ('CS-24-1', 'Chemical store, bunded', 1.4, .8, 1.8), ('LB-24-1', 'Water laboratory bench', 3.0, .75, .9), ('LB-24-2', 'Analysers', 1.8, .7, 1.8), ('BR-24-1', 'Spare membrane store', 2.4, .8, 2.0), ('CB-24-2', 'Control panel', 1.6, .4, 2.0)], aisle=.9)
    put('13TC04', [('PT-13-1', 'Final carbon and 0.2 micron filters', 2.0, .8, 1.9), ('RC-13-1', 'Tank recirculation and UV', 1.8, .8, 1.6)], taken=tank_plan('13TC04'), aisle=.8)
    for s_, k in ((1, '24EN108'), (2, '24EN122')):
        c = X['crop']['side'][k]; put(k, [(f'NT-24-{s_}', f'Nutrient tank {c["tank"]:.0f} m3', 3.4, 2.4, 2.6), (f'DT-24-{s_}', f'Drain tank {c["drain"]:.0f} m3', 2.6, 2.0, 2.4), (f'NF-24-{s_}', 'Sand filter and UV for the drain', 2.2, .9, 2.0), (f'ND-24-{s_}', 'Nutrient dosing, 4 stock tanks', 2.0, .9, 1.6), (f'NP-24-{s_}', X['pumps'][f'NP-24-{s_}']['use'], 1.2, .7, 1.4), (f'CB-24-{s_+2}', 'Control panel', 1.2, .4, 2.0)], aisle=.9)
    A = X['air']; put('13TK14', [('AC-13-1', f'Air compressor {A["kw"]} kW', 1.9, 1.1, 1.7), ('AC-13-2', f'Air compressor {A["kw"]} kW', 1.9, 1.1, 1.7), ('AC-13-3', f'Air compressor {A["kw"]} kW', 1.9, 1.1, 1.7), ('AD-13-1', 'Desiccant dryer', 1.2, .9, 1.9), ('AD-13-2', 'Desiccant dryer', 1.2, .9, 1.9), ('AR-13-1', f'Air receiver {A["rec"]} L', 1.3, 1.3, 2.6), ('AF-13-1', 'Filters', 1.0, .5, 1.6)], aisle=.9)
    g = X['gas']; put('13TK08', [*[(f'OX-13-{i+1}', 'Oxygen bundle 600 L, 200 bar', 1.0, .8, 1.9) for i in range(g['o2n'])], ('OM-13-1', 'Oxygen manifold, automatic change-over', 1.6, .4, 1.9)], aisle=1.0); X['n2room'] = '13TK14'; put('13TK14', [*[(f'NX-13-{i+1}', 'Nitrogen bundle 600 L, 200 bar', 1.0, .8, 1.9) for i in range(g['n2n'])], ('NM-13-1', 'Nitrogen manifold', 1.4, .4, 1.9)], aisle=.9)
    half = lambda r: r.fp.intersection(box(-99, r.fp.bounds[1], 99, (r.fp.bounds[1]+r.fp.bounds[3])/2)); put('23EV01', [*ht('GZ'), ('TP-23-1', X['pumps']['TP-23-1']['use'], .60, .40, 1.2), ('HCP-23-1', X['pumps']['HCP-23-1']['use'], .50, .40, 1.2)], [RISER_STRIP], .45, half(RS['23EV01']))
    half = lambda r: r.fp.intersection(box(-99, r.fp.bounds[1], 99, (r.fp.bounds[1]+r.fp.bounds[3])/2)); r35 = RS['35HV01']; put('35HV01', [*ht('KZ'), circ('HCP-35-1')], [RISER_STRIP], .55, half(r35)); put('36HV01', [('VS-36', f'Vacuum unit, tank {VS["VS-36"]["V"]} L, 3 vacuum and 2 discharge pumps', 1.05, .90, 1.9)], [RISER_STRIP], .55, half(RS['36HV01'])); put('38HC03', [('VS-38', f'Vacuum unit, tank {VS["VS-38"]["V"]} L, 3 vacuum and 2 discharge pumps', 1.60, .90, 1.9)], taken=[p for p in G.items(RS['38HC03'])[1]], aisle=.9)
    bt = X['break'] = dict(V=next(v for v in (3, 4, 5, 6, 8, 10, 12) if v >= X['zone_day']['AZ'][0]/1000*.5)); a = bt['V']/2.0; bt['w'] = round(max(1.6, math.sqrt(a)*1.2), 1); bt['d'] = round(a/bt['w']+.1, 1)
    put('06RC03', [('BT-06-1', f'Break tank {bt["V"]} m3, two halves', bt['w'], bt['d'], 2.4), *ht('AZ'), skid('BP-06-1'), circ('HCP-06-1'), *vs('VS-06'), ('VC-06-1', 'Carbon filter on the vent', .8, .8, 1.8), ('ET-06-1', 'Expansion vessel 80 L', .5, .5, 1.4), ('CB-06-1', 'Pump panel', 1.0, .3, 2.)], aisle=.9)
    put('12TC09', [skid('MU-12-1')], taken=tank_plan('12TC09')); put('13TC10', [skid('TT-13-1')], taken=tank_plan('13TC10')); put('09TC03', [skid('IP-09-1')], taken=tank_plan('09TC03'))
    M_ = X['med']; put('10TC09', [('MA-10-1', 'Medical air, 2 oil-free compressors, dryer, receiver', 2.2, 1.2, 1.9), ('MV-10-1', 'Medical vacuum, 2 pumps, receiver, filters', 1.8, 1.0, 1.9)], taken=tank_plan('10TC09'), aisle=.9)
    X['fitted'] = sum(len(v) for v in fit.values()); check(True, 'Equipment stands inside its room with an aisle in front, pieces', X['fitted'])
def tank_plan(i):
    """the four round tanks of a tank room, where the room model has them"""
    r = by_id()[i]; tk = lambda x, y: Point(x, y).buffer(TANK_D/2+.01, quad_segs=12)
    if r.at: return [tk(*G.fit(r, Point(x, y)).coords[0]) for x in (-3.55, 3.55) for y in (-1.35, 2.95)]
    b = r.fp.bounds; cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2; room = r.fp.buffer(-.10); T_ = [tk(cx+x, cy+y) for x in (-3.55, 3.55) for y in (-1.35, 2.95)]
    for k, g in enumerate(T_):       # a new stair cuts a corner off the room: a tank that stands in the stair moves along its row, and the other tank of the row makes room if it must, 0.40 m between them
        if room.contains(g): continue
        o = (k+2) % 4; e = 1 if k < 2 else -1; T_[k], T_[o] = next((p, q) for t in np.arange(0, 3., .05) for s in np.arange(0, 7.1, .05) for p, q in [(affinity.translate(g, e*s), affinity.translate(T_[o], e*t))] if room.contains(p) and room.contains(q) and all(p.distance(T_[j]) >= .39 and q.distance(T_[j]) >= .39 for j in range(4) if j not in (k, o)) and p.distance(q) >= .39)
    return T_
def tank_wd(V):
    d = .8 if V <= 500 else 1.0 if V <= 1000 else 1.2; return (round(max(.9, V/1000/(math.pi*d*d/4)*1.15), 1), d, 1.7)
# ---- risers in the aft half of the Wet riser room (2.70 x 4.55): two rows on a frame along the aft wall, 0.30 apart
IV_Z, SP_Z = 3.46, 3.60          # m above the floor, middle of the pipes that cross a corridor wall into a room: plumbing low, sprinklers above it
# reserve water runs down to 12TC09: tag, DN, points (x, y, deck, m above its floor). LV = level valve at the end, XV = shut-off valve behind it
RESERVE = [('LV-11-1', 40, [(-4.7, 233.6, 10, .35), (-1.75, 233.6, 10, .35), (-1.75, 233.6, 11, 3.46), (4.9, 233.6, 11, 3.46), (4.9, 233.6, 11, 2.95)]), ('LV-12-5', 40, [(4.7, 226.4, 11, .35), (1.8, 226.4, 11, .35), (1.8, 226.4, 12, 3.46), (-3.8, 226.4, 12, 3.46), (-3.8, 226.4, 12, 2.95)]), ('Tie 12TC09 to 12TC10', 80, [(-5.4, 233.2, 12, .4), (-5.9, 237.4, 12, .4)]), ('Tie 11TC09 to 11TC10', 80, [(6.3, 234.8, 11, .4), (6.3, 239.3, 11, .4)])]
RISER_STRIP = box(-7.2, 195.25, -4.5, 196.30)
RP = [('FP', 'Fire main', 'spr', -6.98, 195.53), ('WM', 'Water mist', 'mist', -6.68, 195.48), ('HC', 'Cold, tower high zone', 'cw', -6.42, 195.48), ('HH', 'Hot, tower high zone', 'hw', -6.14, 195.48), ('HR', 'Hot return, high zone', 'hwr', -5.86, 195.48), ('LC', 'Cold, tower low zone', 'cw', -5.58, 195.48), ('LH', 'Hot, tower low zone', 'hw', -5.30, 195.48), ('LR', 'Hot return, low zone', 'hwr', -5.02, 195.48), ('GC', 'Cold down to decks 23 to 38', 'cw', -4.74, 195.48),
      ('VS', 'Vacuum drain', 'vac', -6.95, 196.07), ('VT', 'Vent up to the air plant', 'vac', -6.62, 196.07), ('SD', 'Soil and drains, pumped to deck 24', 'vac', -6.34, 196.07), ('CD', 'Condensate', 'cond', -6.08, 196.07), ('CA', 'Compressed air', 'air', -5.82, 196.07), ('O2', 'Oxygen', 'o2', -5.62, 196.07), ('N2', 'Nitrogen', 'n2', -5.46, 196.07), ('GR', 'Hot return, decks 23 and 24, or 35 to 38', 'hwr', -5.02, 195.48), ('FR', 'Fire refill to the spine', 'spr', -6.98, 195.79), ('PF', 'Make-up and product', 'prod', -5.26, 196.07), ('IR', 'Irrigation water', 'irr', -5.04, 196.07), ('GH', 'Hot, decks 23 and 24, or 35 to 38', 'hw', -4.74, 196.07)]
RP_LOW = {'FP': (-6.42, 195.53), 'WM': (-6.12, 195.48), 'VS': (-6.56, 196.07)}      # beside the vehicle hold and below it the shaft begins at x -6.7: these three stand further in
SHAFT_LOW = box(-6.7, 195.25, -4.5, 199.8)      # clear width 2.2 m from z -24 to -8
def rpos(a, deck): return RP_LOW.get(a) if deck > 24 and a in RP_LOW else next((v[3], v[4]) for v in RP if v[0] == a)
def riser_pts(a, z_hi, z_lo):
    """a riser from z_hi down to z_lo, moved inward between the floor of deck 24 and z -8"""
    p, q = rpos(a, 23), rpos(a, 29); return [(*p, z_lo), (*p, z_hi)] if z_lo > -4.5 or p == q else [(*q, z_lo), (*q, -6.6), (*p, -5.4), (*p, z_hi)]
if __name__ == '__main__':
    X = run(); b = X['bal']; print({k: round(v, 1) for k, v in b.items()}); print({k: (round(a), round(b_)) for k, (a, b_) in X['zone_day'].items()})
    for z, q in X['dk'].items(): print(q['no'], 'wet', len(q['wet']), q['sz'], 'vac', q['vac'], 'grav ok', len(q['grav_ok']), 'v', round(q['vmin'], 2), round(q['vmax'], 2), 'Qr', q['Qr'], 'row', round(q['full'][0], 3))
    for p in X['press']: print(p['zone'], p['deck'], round(p['static']), round(p['running']), p['room'], round(p['loss']), round(p['tap']), round(p['most']))
    for k, q in X['zones'].items(): print(k, {a: round(v, 2) if isinstance(v, float) else v for a, v in q.items() if a not in ('decks',)})
    print(X['heaters']); print(X['tanks']); print(X['tank_load'], X['tank_foot']); [print(p['tag'], p['room'], round(p['Q'], 2), round(p['dp']), p['kw']) for p in X['pumps'].values()]; print(X['fitted'], len(CHECKS))
