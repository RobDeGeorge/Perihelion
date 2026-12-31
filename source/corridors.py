"""Corridor, lift and stair layout. Pure plan: build_ship.py uses it to hollow the hull, build_corridors.py to model it.
Coordinates are Blender ship space (y = towards the bow, z = up). Floors are the 4 m deck grid."""
import door_move
import math
from mathutils import Vector as V
from shapely.geometry import LineString, LinearRing, Polygon, Point, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import inner, halls, notch, shaping
W, HW = 2.6, 1.3                # corridor width
WALL = .3                       # wall between a corridor and a room, lift or stair
H = 2.6                         # corridor height
SPINE_W = 4.2
LOBBY = 201.4                   # y of the fore lift lobby on every deck
AFT_LOBBY = -268.               # y of the aft lift lobby
STAIR_W, STAIR_L, LIFT = 2.6, 4.55, 2.2
CORES = {                       # x of stair and lifts, y of the lobby wall they open onto, floors served, the lowest floor of the lifts where it is not that of the stairs
    'Fore': dict(stair=2.5, lifts=(-.6, -3.1), lift_low=-52, y=LOBBY-HW, stops=[88, 80, 76, 72, 68, 64, 60, 56, 52, 48, 44, 40, 36, 4, 0, -4, -24, -48, -52, -60], label='STAIRS A'),
    'Mid': dict(stair=3.2, lifts=(), y=219.9, stops=[80, 76, 72, 68, 64, 60, 56, 52, 48, 44, 40, 0, -4], label='STAIRS B'),      # second and third ways out of the tower
    'Bow': dict(stair=3.2, lifts=(), y=260.2, stops=[64, 60, 56, 52, 48, 44, 40, 0, -4], label='STAIRS C'),
    'Low': dict(stair=3.2, lifts=(), y=239.9, stops=[-4, -48, -52, -60], label='STAIRS D'),      # second way out of the hangar decks; on deck 38 stairs A end in a lobby in the ready room, stairs D in a passage through the workshop
    **{f'{n}_{s}': dict(stair=x*k, lifts=(), y=y, stops=[0, -4]+low, label=f'STAIRS {l}{s}') for n, l, x, y, low in (('Side', 'E', 71.1, 219.9, [-24]), ('Well', 'G', 65.1, 304., []), ('Prow', 'H', 45., 361.7, [-8]), ('Stern', 'J', 71.1, 178., [])) for s, k in (('S', 1), ('P', -1))},      # between decks 23 and 24, so that nobody walks more than 60 m
    **{f'Store_{s}': dict(stair=31.*k, lifts=(), y=333.2, stops=[-8, -24], label=f'STAIRS K{s}') for s, k in (('S', 1), ('P', -1))},      # out of the cold store, up to the escape gallery and on to stairs H
    'Engine': dict(stair=1.6, lifts=(), y=-421.3, stops=[80, 76, 72, 68, 64, 32, 0, -28, -48], label='STAIRS L'),      # out of the engine halls and the aft end of the reactor decks
    **{f'House{i}': dict(stair=x, lifts=(), y=-350.25, stops=[80, 76, 72, 68, 64], label=f'STAIRS {l}') for i, x, l in ((1, -10.4, 'M'), (2, 10.6, 'N'))},      # middle of the reactor decks, down to the passage on deck 7
    'Down': dict(stair=10.95, lifts=(), y=AFT_LOBBY-HW, stops=[64, 24, 8, 0, -36], label='STAIRS P'),      # from that passage straight to the aft lift lobby and on past the oxygen rooms
    'Court': dict(stair=-12.84, lifts=(), y=173.02, turn=180, stops=[52, 48, 44, 40, 36], label='STAIRS Q'),      # aft end of the lower tower decks; its door faces aft
    'Port': dict(stair=-8., lifts=(), y=179.81, turn=180, stops=[68, 64, 60, 56, 52], label='STAIRS T'),      # aft end of the upper tower decks (sheet A-839); the shelters and tank rooms beside it give up a corner (notch.py)
    'Aft': dict(stair=2.5, lifts=(-.6, -3.1), y=AFT_LOBBY-HW, stops=[80, 76, 72, 68, 0]),
    'Hangar': dict(stair=0., lifts=(), y=182.5, stops=[-24, -48, -52, -60], label='STAIRS F')}
SECOND = {                      # rooms from which a stair was further than 60 m: about where their second door goes (check_routes.py)
    '13TK15': (34.2, 168.5), '06RC08': (-13, -291.2), '06RC21': (-17.6, -405), **{f'{d}EN{n}': (9.7*k, y) for d in (23, 24) for n, k, y in (('05', 1, 365), ('06', -1, 365), ('15', 1, 360.7), ('16', -1, 360.7))},
    '23EN96': (-31.7, 199.4), '23EN97': (-54, 199.4), '23EN108': (42.5, 162), '23EN109': (20.9, 173.9), '23EN114': (-20.9, 173.9),
    '23EN115': (-42.5, 162), '23EN116': (-54, 161.6), '24EN47': (-30.6, 263.2), '24EN57': (91.1, 242.6), '24EN66': (-32, 259.6), '24EN70': (-91.1, 242.6), '24EN131': (42.1, 162), '24EN133': (11.2, 161.6), '24EN136': (-11.2, 161.6), '24EN137': (-28.1, 162), '24EN138': (-42.5, 162)}
_B = [(x*k, 202.85) for x in (99.51, 68.1, 30.) for k in (-1, 1)]+[(0, 202.85)]+[(x*k, y) for x, y in ((66.65, 221.2), (66.65, 305.3), (67.42, 321.65), (81.71, 280.85), (68.1, 280.85), (58.62, 346.27)) for k in (-1, 1)]+[(0, 280.85), (0, 346.55)]
BULK = {0: _B+[(66.65*k, 267.1) for k in (-1, 1)], -4: _B+[(66.65*k, 261.5) for k in (-1, 1)]}      # pressure doors across the corridors, where they pass the bulkheads PB1 to PB4 (cad/schedules/A_pressure_doors.csv). Two pairs stand up to 2.3 m off their bulkhead, clear of a room door
SINGLE = {z: [(f'PD-{round((92-z)/4)}-{51+i}', p) for i, p in enumerate(((-45.5, 159.4), (-45.5, 200.8), (-11.8, 362.4), (-4.5, 380.4)))] for z in (0, -4)}      # pressure doors in the four corridors that run across the ship, A-844: middle of the clear way at the stern side of the corridor. One leaf, its pocket is in the bulkhead itself
PRESS = {0: [(66.8, 232.08), (-66.8, 232.08), (88.98, 202.7), (51.17, 202.7), (-51.17, 202.7), (-88.98, 202.7)], -4: [(55.8, 260.2), (-56.15, 260.2), (66.8, 232.23), (-66.8, 232.23), (88.98, 202.7), (49.05, 202.7), (42.3, 202.7), (-49.05, 202.7), (-88.98, 202.7)]}      # rooms with doors into two pressure parts of the corridor: this one of their doors is a pressure door
HELD = ('23EN78', '23EN79')      # market and muster hall: held open by day
MORE = {80: [('PD-03-1', (-8.93, -420.0)), ('PD-03-2', (15.12, -392.2)), ('PD-03-3', (-14.2, -364.84)), ('PD-03-4', (13.28, -337.01)), ('PD-03-5', (-12.35, -309.41)), ('PD-03-6', (11.24, -276.35))], 76: [('PD-04-1', (0.29, -420.0)), ('PD-04-2', (-16.08, -380.88)), ('PD-04-3', (16.08, -380.88)), ('PD-04-4', (14.02, -323.3)), ('PD-04-5', (-13.77, -316.1)), ('PD-04-6', (12.21, -272.55))], 72: [('PD-05-1', (0.06, -420.0)), ('PD-05-2', (-17.2, -376.74)), ('PD-05-3', (17.2, -376.74)), ('PD-05-4', (15.12, -321.6)), ('PD-05-5', (-14.48, -304.74)), ('PD-05-6', (13.52, -279.62)), ('PD-05-7', (-12.65, 204.4)), ('PD-05-8', (12.34, 206.45))], 68: [('PD-06-1', (-20.14, -418.29)), ('PD-06-2', (19.7, -407.46)), ('PD-06-3', (-17.53, -352.77)), ('PD-06-4', (17.53, -352.77)), ('PD-06-5', (15.04, -290.34)), ('PD-06-6', (-14.64, -280.54)), ('PD-06-7', (-18.65, 198.9)), ('PD-06-8', (18.65, 198.9)), ('PD-06-9', (-14.25, 222.83)), ('PD-06-10', (14.25, 222.83)), ('PD-06-11', (0.0, 224.4)), ('PD-06-12', (-4.03, 256.55))], 64: [('PD-07-1', (-20.6, 194.92)), ('PD-07-2', (20.6, 194.92)), ('PD-07-3', (0.0, 225.78)), ('PD-07-4', (-14.85, 228.57)), ('PD-07-5', (14.86, 228.53)), ('PD-07-6', (0.0, 259.81))], 60: [('PD-08-1', (21.14, 199.18)), ('PD-08-2', (-21.04, 199.82)), ('PD-08-3', (-17.11, 224.35)), ('PD-08-4', (0.0, 225.29)), ('PD-08-5', (17.03, 224.8)), ('PD-08-6', (0.0, 264.03))], 56: [('PD-09-1', (-22.25, 198.43)), ('PD-09-2', (22.26, 198.43)), ('PD-09-3', (0.0, 225.29)), ('PD-09-4', (-18.16, 225.68)), ('PD-09-5', (17.26, 231.64)), ('PD-09-6', (0.0, 266.52))], 52: [('PD-10-1', (-27.87, 198.8)), ('PD-10-2', (27.78, 199.25)), ('PD-10-3', (3.92, 201.4)), ('PD-10-4', (6.06, 221.2)), ('PD-10-5', (-22.91, 223.8)), ('PD-10-6', (0.0, 225.29)), ('PD-10-7', (21.32, 231.84)), ('PD-10-8', (0.0, 259.34)), ('PD-10-9', (-1.71, 261.5)), ('PD-10-10', (-3.01, 284.44))], 48: [('PD-11-1', (-19.94, 171.21)), ('PD-11-2', (16.57, 171.21)), ('PD-11-3', (-29.0, 199.26)), ('PD-11-4', (29.0, 199.26)), ('PD-11-5', (3.92, 201.4)), ('PD-11-6', (6.0, 221.2)), ('PD-11-7', (-24.46, 223.14)), ('PD-11-8', (0.0, 225.29)), ('PD-11-9', (21.43, 239.08)), ('PD-11-10', (0.0, 259.34)), ('PD-11-11', (-1.71, 261.5)), ('PD-11-12', (-4.14, 288.73))], 44: [('PD-12-1', (-20.37, 170.69)), ('PD-12-2', (15.57, 170.69)), ('PD-12-3', (-29.99, 198.89)), ('PD-12-4', (29.99, 198.88)), ('PD-12-5', (4.07, 201.4)), ('PD-12-6', (5.7, 221.2)), ('PD-12-7', (0.0, 225.29)), ('PD-12-8', (-25.0, 226.24)), ('PD-12-9', (21.35, 246.22)), ('PD-12-10', (0.0, 259.34)), ('PD-12-11', (-1.71, 261.5)), ('PD-12-12', (-3.1, 293.01))], 40: [('PD-13-1', (-19.06, 170.18)), ('PD-13-2', (16.0, 170.18)), ('PD-13-3', (-30.94, 198.82)), ('PD-13-4', (30.94, 198.82)), ('PD-13-5', (-4.53, 201.4)), ('PD-13-6', (-1.71, 221.2)), ('PD-13-7', (-26.59, 223.92)), ('PD-13-8', (0.0, 225.29)), ('PD-13-9', (25.91, 227.83)), ('PD-13-10', (-1.71, 261.5)), ('PD-13-11', (-19.3, 265.98)), ('PD-13-12', (0.0, 265.59)), ('PD-13-13', (19.38, 265.52)), ('PD-13-14', (0.0, 293.21))], 0: [('PD-23-2', (0.0, -154.0)), ('PD-23-3', (0.0, -44.0)), ('PD-23-4', (0.0, 56.0))], -48: [('PD-35-1', (6.1, 185.53)), ('PD-35-2', (0.0, 248.08))]}      # 103 more pressure doors in bulkheads, all decks (cad/schedules/A_pressure_doors.csv; Captain, 31 December): held open, leaves in their pockets
def bulk(z): return [(f'PD-{round((92-z)/4)}-{i+(5 if z == 0 else 1)}', p) for i, p in enumerate(sorted(BULK.get(z, ()), key=lambda p: (p[1], p[0])))]
NW = 2.1                        # width of the escape passages: 1.5 m between the wall panels
NAMES = {88: 'Bridge', 36: 'Escape passage', 32: 'Upper engine plant', 24: 'Oxygen gallery', 8: 'Upper oxygen room', 0: 'Main deck', 4: 'Fabrication hall', -4: 'Lower main deck', -8: 'Escape gallery', -28: 'Engine rooms', -24: 'Vehicle hold', -36: 'Lower oxygen room', -48: 'Pilot quarters', -52: 'Flight control', -60: 'Hangar'}

def meet(a, b):
    (p, d), (q, e) = a, b; k = d.x*e.y-d.y*e.x; t = ((q.x-p.x)*e.y-(q.y-p.y)*e.x)/k; return (p.x+d.x*t, p.y+d.y*t)
def at_y(l, y): p, d = l; return (p.x+d.x*(y-p.y)/d.y, y)

def layout(rooms, trench=None, env=None, windows=None):
    """-> list of decks: section, floor, paths [(points, width, closed)], doors [dict(p, n, kind, w, label, room)], skips [(p, q)]
    env(area, z) -> clear space inside the hull skin (polygon); windows(room) puts windows in a shaped room and returns how many"""
    def line(area, side, z, off=WALL+HW):
        rs = [r for r in rooms if r['floor'] == z and r['id'][2:4] == area+side]
        if not rs: return None
        # best line along the whole row (rooms step a little on sloping walls), then clear of the deepest corner
        mid = [(r['fp'][3].xy+r['fp'][2].xy)/2 for r in rs]; r = rs[0]; t = (r['fp'][2]-r['fp'][3]).xy.normalized(); inw = (r['fp'][3]-r['fp'][0]).xy.normalized()
        if len(rs) > 2: a, b = min(mid, key=t.dot), max(mid, key=t.dot); t = (b-a).normalized(); n = V((-t.y, t.x)); inw = n if n.dot(inw) > 0 else -n
        o = max((q.xy.dot(inw) for r in rs for q in r['fp'][2:])); a = mid[0]; return (a+inw*(o-a.dot(inw)+off), t)
    D = []
    def deck(section, z, paths, extra=(), skips=()): D.append(dict(section=section, floor=z, paths=[(list(p), w, c) for p, w, c in paths], doors=list(extra), skips=list(skips))); return D[-1]
    def shaped(i, kind, area, z, side, f): p = Polygon(f); b = p.minimum_rotated_rectangle.exterior.coords; w_, d_ = sorted((math.dist(b[0], b[1]), math.dist(b[1], b[2])))[::-1]; return dict(id=i, type=kind, area=area, deck=round((92-z)/4), floor=z, side=side, width=round(w_, 2), depth=round(d_, 2), height=3.4, fp=[V((*q, z)) for q in f], wins=[], shaped=True, status='to model')
    def corners(area, name, z, d, clip=None):
        """rooms round the corners of the hull, between the straight rooms"""
        e = env(area, z); e = e.intersection(clip) if clip is not None else e; hall = shape(d); loop = Polygon(hall.exterior); mine = [Polygon([q.xy for q in r.get('claim', r['fp'])]) for r in rooms if r['floor'] == z and r['id'][2] == area and r['side'] != 'core']
        got, left = shaping.ring(e, loop, hall, mine); d['shafts'] = d.get('shafts', [])+left; got.sort(key=lambda p: (-round(p.centroid.y/6), -p.centroid.x))
        for k, p in enumerate(got):
            r = shaped(f'{round((92-z)/4):02d}{area}K{k+1:02d}', '', name, z, 'corner', shaping.footprint(p, hall)); r['type'] = shaping.corner(z, p, windows(r) > 1); rooms.append(r)
    def make_way(d, ways, doors, shafts):
        """adds stairs and the way to them to a deck whose rooms are already laid out: the rooms there give up the space and keep their numbers"""
        z = d['floor']; d['paths'] += [(list(p), w, c) for p, w, c in ways]; d['doors'] += doors; gone = unary_union([LineString(p).buffer(w/2, cap_style=2, join_style=2) for p, w, c in ways]+[sbox(*b) for n, b, *_ in core_boxes() if n[7:] in shafts and n.startswith('Stairs')]).buffer(WALL, join_style=2)
        for r in rooms:
            if r['floor'] != z or r['side'] not in ('core', 'corner'): continue
            f = Polygon([q.xy for q in r['fp']])
            if f.intersection(gone).area < (.15 if 'Port' in shafts else .02): continue
            if r['id'] in notch.NOTCH: a, b, y = notch.SHAFT; r['cut'] = [(a, f.bounds[1]-.1, b, y)]; continue      # a furnished room: it keeps its shape and its furniture and loses a corner
            q = f.difference(gone); q = q.buffer(-.75, join_style=2).buffer(.75, join_style=2).intersection(q); q = sorted(getattr(q, 'geoms', [q]), key=lambda g: -g.area)
            if 'Port' in shafts and len(q) > 1 and q[1].area > 25: k = 1+max(int(e['id'][4:]) for e in rooms if e['floor'] == z and e['id'][2:4] == 'TC'); rooms.append(shaped(f'{round((92-z)/4):02d}TC{k:02d}', 'Pump room', r['area'], z, r['side'], shaping.footprint(q[1].simplify(.02), shape(d))))      # the stairs cut the tank room in two
            q = q[0]; print('PLAN   makes way', r['id'], r['type'], round(f.area), '->', round(q.area), 'm2')
            w_ = shaped(r['id'], r['type'], r['area'], z, r['side'], shaping.footprint(q, shape(d))); r.update({k: w_[k] for k in ('fp', 'width', 'depth', 'shaped', 'status')})
    def riser_rooms(z, area, only):
        for i, (n, b) in enumerate(shaping.risers(z)):
            if (n == 'Aft riser') == only: x0, y0, x1, y1 = b.bounds; rooms.append(shaped(f'{round((92-z)/4):02d}{area}V{i+1:02d}', n[:-2] if n[-2] == ' ' else n, {'T': 'Command tower', 'E': 'Equator gallery', 'H': 'Hangar block', 'R': 'Reactor housing', 'S': 'Spine'}[area], z, 'riser', [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]))
        if only: return
        hall = unary_union([shape(d) for d in D if d['floor'] == z and d['section'] == D[-1]['section']]); k = 0
        for zs, n, x0, y0, x1, y1 in shaping.FIXED:
            if z in zs: k += 1; rooms.append(shaped(f'{round((92-z)/4):02d}{area}M{k:02d}', n, {'E': 'Equator gallery', 'H': 'Hangar block'}[area], z, 'service', shaping.footprint(sbox(x0, y0, x1, y1), hall)))
    def core(name, z):
        c = CORES[name]; y = c['y']
        return [dict(p=(c['stair'], y), kind='stair', w=1.1, label=c.get('label', 'STAIRS'))]+[dict(p=(x, y), kind='lift', w=1.3, label=f'LIFT {k+1}', lift=f'{name}_{k+1}') for k, x in enumerate(c['lifts'])]
    # bridge vestibule
    deck('tower', 88, [([(-6, LOBBY), (6, LOBBY)], W, False)], core('Fore', 88))
    for z in range(80, 36, -4):
        S, P, A, F = (line('T', s, z) for s in 'SPAF')
        if not F: F = (V((0, max(r['fp'][k].y for r in rooms if r['id'][2:4] == 'TS' and r['floor'] == z for k in (2, 3))-HW)), V((1, 0)))      # no forward room on the top decks
        paths = [([meet(A, S), meet(S, F), meet(F, P), meet(P, A)], W, True), ([at_y(P, LOBBY), at_y(S, LOBBY)], W, False)]; yf = meet(S, F)[1]; doors = core('Fore', z)+core('Mid', z); x, ym, yb = CORES['Mid']['stair'], CORES['Mid']['y']+HW, CORES['Bow']['y']+HW
        if z >= 72: paths += [([(x, yf), (x, ym-HW)], W, False)] if yf-ym > .5 else []          # small decks: a short way in from the forward corridor
        if z >= 72: paths.append(([(-5.2, ym), (x+HW, ym)], W, False))
        else:
            paths += [([(0, LOBBY), (0, yf)], W, False), ([at_y(P, ym), at_y(S, ym)], W, False)]
            if z < 68:
                doors += core('Bow', z)
                if yf-yb > 14: paths.append(([at_y(P, yb), at_y(S, yb)], W, False))
                elif yf-yb > .5: paths.append(([(-5.2, yb), (x+HW, yb)], W, False))
        d = deck('tower', z, paths, doors); shafts = [sbox(*b) for n, b, z0, z1 in core_boxes() if z0-.5 <= z <= z1+.5 and n not in ('Stairs_Court', 'Stairs_Port')]+[b for _, b in shaping.risers(z)]
        def make(k, kind, f, odd=False, z=z):
            if odd: return shaped(f'{round((92-z)/4):02d}TC{k:02d}', kind, 'Command tower', z, 'core', f)
            w_ = (f[1]-f[0]).length; return dict(id=f'{round((92-z)/4):02d}TC{k:02d}', type=kind, area='Command tower', deck=round((92-z)/4), floor=z, side='core', width=round(w_, 2), depth=round((f[0]-f[3]).length, 2), height=3.4, fp=[V((*q, z)) for q in f], wins=[], status='modelled')
        d['shafts'] = inner.fill(z, shape(d), shafts, rooms, make); corners('T', 'Command tower', z, d); riser_rooms(z, 'T', False)
        for n in ('Court', 'Port'):
            if z in CORES[n]['stops']: c = CORES[n]; ya = meet(P, A)[1]; way = [([(c['stair'], ya), (c['stair'], c['y'])], NW, False)] if c['y']-ya > HW+.1 else []; make_way(d, way, core(n, z), [n])
        if z == 48:                                 # the pocket beside stairs Q belongs to the tank room next to it
            r = next(r for r in rooms if r['id'] == '11TC03'); f = Polygon([q.xy for q in r['fp']]); x0, y0, _, _ = f.bounds; f = f.union(sbox(x0, y0, -14.44, 178.6)); w_ = shaped(r['id'], r['type'], r['area'], z, r['side'], shaping.footprint(f.simplify(.01), shape(d))); r.update({k: w_[k] for k in ('fp', 'width', 'depth')})
    # equator decks: follow the trench wall, 8.2 m in
    o = .6+6+WALL+HW; T = [V((x, y)) for x, y in trench]; ln = [(a+V((-(b-a).y, (b-a).x)).normalized()*o, (b-a).normalized()) for a, b in zip(T, T[1:])]
    side = [at_y(ln[0], 160.)]+[meet(a, b) for a, b in zip(ln, ln[1:])]+[at_y(ln[-1], 381.)]
    def side_x(y):
        for (x0, y0), (x1, y1) in zip(side, side[1:]):
            if y0 <= y <= y1: return x0+(x1-x0)*(y-y0)/(y1-y0)
    port = [(-x, y) for x, y in side]
    for z in (0, -4):
        paths = [(port[::-1]+side, W, True), ([(-side_x(LOBBY), LOBBY), (side_x(LOBBY), LOBBY)], W, False), ([(0, LOBBY), (0, 381)], W, False), ([(6.2, LOBBY), (6.2, 183), (0, 183), (0, 160)], W, False)]
        paths += [([(-5.2, CORES[n]['y']+HW), (CORES[n]['stair']+HW, CORES[n]['y']+HW)], W, False) for n in ('Mid', 'Bow')]; doors = core('Fore', z)+core('Mid', z)+core('Bow', z); skips = []
        if z == 0:
            paths += [([(0, 160.), (0, 146.)], SPINE_W, False)]; skips = [((-SPINE_W/2, 146.), (SPINE_W/2, 146.))]
            for sx in (1, -1): paths.append(([(sx*side_x(240), 240), (sx*(side_x(240)+3.4), 240)], W, False)); doors.append(dict(p=(sx*(side_x(240)+3.4), 240), kind='sealed', w=1.6, label='DOCKING PORT '+('STARBOARD' if sx > 0 else 'PORT')))
            g = halls.GARDEN                # two doors into the garden from the lift lobby, two tunnels under its ridge from the main corridor
            for sx in (1, -1):
                paths += [([(sx*g['way_x'], LOBBY), (sx*g['way_x'], g['y0']-.3)], W, False), ([(0, g['tunnel_y']), (sx*(g['mouth']-.3), g['tunnel_y'])], W, False)]
                doors += [dict(p=(sx*g['way_x'], g['y0']-.3), kind='open', w=1.6, label='GARDEN'), dict(p=(sx*(g['mouth']-.3), g['tunnel_y']), kind='open', w=1.6, label='GARDEN')]
            for g, n in ((halls.FAB, 'FABRICATION'), (halls.HOLD, 'CARGO HOLD')):      # two short ways each into the pits of the fabrication hall and the cargo wells
                for sx in (1, -1): paths.append(([(0, g['way_y']), (sx*(g['mouth']-.3), g['way_y'])], W, False)); doors.append(dict(p=(sx*(g['mouth']-.3), g['way_y']), kind='open', w=1.6, label=n))
            for sx in (1, -1): b_ = halls.SENSOR; paths.append(([(sx*b_['way_x'], 381), (sx*b_['way_x'], b_['y0']-.3)], W, False)); doors.append(dict(p=(sx*b_['way_x'], b_['y0']-.3), kind='open', w=1.6, label='LISTENING BAY' if sx > 0 else 'OBSERVATORY'))      # through the hull's front plate into the bow prongs
        c1, c2, c3 = shaping.CROSS[z]; A_, F_, B_ = shaping.AISLE, shaping.FAR, shaping.STUB; yq = next(y/10 for y in range(3000, 3810) if side_x(y/10) < F_)
        for sx in (1, -1):
            paths += [([(sx*F_, 160), (sx*F_, yq)], W, False), ([(sx*(F_-HW-3.), B_), (sx*side_x(B_), B_)], W, False), ([(sx*A_, 160), (sx*A_, LOBBY if z == 0 else c2)], W, False)]
            if z == 0: paths += [([(sx*(g_x+HW), c1), (sx*side_x(c1), c1)], W, False) for g_x in (halls.GARDEN['hx']+.6,)]+[([(sx*F_, 179.3), (sx*side_x(179.3), 179.3)], W, False)]
            else: paths += [([(sx*F_, 179.3), (sx*side_x(179.3), 179.3)], W, False)]
        paths += [([(-side_x(c2), c2), (side_x(c2), c2)], W, False), ([(-side_x(c3), c3), (side_x(c3), c3)], W, False)]+([([(-side_x(c1), c1), (side_x(c1), c1)], W, False)] if z else [])
        if z: paths.append(([(-5.2, CORES['Low']['y']+HW), (CORES['Low']['stair']+HW, CORES['Low']['y']+HW)], W, False)); doors += core('Low', z)
        for n in ('Side', 'Well', 'Prow', 'Stern'): doors += core(n+'_S', z)+core(n+'_P', z)
        d = deck('equator', z, paths, doors, skips); corners('E', 'Equator gallery', z, d, sbox(-200, 158.7, 200, 382.3)); riser_rooms(z, 'E', False); g, h = halls.GARDEN, halls.HOLD
        taken = [Polygon([q.xy for q in r['fp']]) for r in rooms if r['floor'] == z and r['id'][2] == 'E']+[sbox(*b) for n, b, z0, z1 in core_boxes() if z0-.5 <= z <= z1+.5]+[b for _, b in shaping.risers(z)]
        taken += [sbox(sx*21-20.5, h['wy'][0]-.3, sx*21+20.5, h['wy'][3]+.1) for sx in (1, -1)]+[sbox(15.8, 268.7, 30.2, 279.1)]+([sbox(-g['hx']-.3, g['y0']-.3, g['hx']+.3, g['y1']+.3)] if z == 0 else [])      # cargo wells, the freight lift, the garden
        got, left = shaping.middle(z, shape(d), taken); d['shafts'] += left; got.sort(key=lambda q: (-round(q[1].centroid.y/8), -q[1].centroid.x))
        for k, (n, p) in enumerate(got):
            if z == 0 and p.bounds[1] < 182 and abs(p.centroid.x) < 29:      # the two entry pits of the fabrication hall: rooms make way, and keep their numbers
                f = halls.FAB; p = p.difference(unary_union([sbox(sx*(f['px0']+f['px1'])/2-8.3, 161, sx*(f['px0']+f['px1'])/2+8.3, f['py'][1]+.3) for sx in (1, -1)]) if p.centroid.y < f['py'][1] else sbox(-29, 161, 29, f['py'][1]+.3)); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area)
                if p.area < 45: continue
            rooms.append(shaped(f'{round((92-z)/4):02d}EN{k+1:02d}', n, 'Equator gallery', z, 'middle', shaping.footprint(p, shape(d))))
            if z == -4 and p.intersects(sbox(*g['pond'])): rooms[-1]['height'] = H      # under the pond of the garden the ceiling is as low as in the corridors
    m = halls.VEH['x0']-.3          # lift lobby between the two halves of the vehicle hold
    deck('core_fore', -24, [([(-m, LOBBY), (m, LOBBY)], W, False), ([(5.4, LOBBY), (5.4, halls.FORE['y1']+.3)], W, False), ([(-HW, 183.8), (5.4, 183.8)], W, False)], core('Fore', -24)+core('Hangar', -24)+[dict(p=(sx*m, LOBBY), kind='open', w=1.6, label='FIGHTER SPARES' if sx < 0 else 'GROUND VEHICLES') for sx in (1, -1)]+[dict(p=(5.4, halls.FORE['y1']+.3), kind='open', w=1.6, label='FORE STORES')])
    # escape routes of the big halls. Their doors in the hall walls are in halls.WAYS
    yf = halls.FAB['y1']+.3; xt = halls.TANK['x0']-.3; deck('core_fore', 4, [([(-xt, LOBBY), (xt, LOBBY)], W, False)]+[([(x, LOBBY), (x, yf)], W, False) for x in (9.2, -8.9)], core('Fore', 4)+[dict(p=(x, yf), kind='open', w=1.6, label='FABRICATION') for x in (9.2, -8.9)]+[dict(p=(sx*xt, LOBBY), kind='open', w=1.6, label='WATER TANK') for sx in (1, -1)])
    for n, sx in (('S', 1), ('P', -1)):
        x0, y0, yk, yh = halls.VEH['x1']+.3, halls.COLD['y1']+.3, CORES['Store_S']['y']+HW, CORES['Prow_S']['y']+HW
        deck('equator', -24, [([(sx*x0, 221.2), (sx*72.4, 221.2)], W, False)], core('Side_'+n, -24)+[dict(p=(sx*x0, 221.2), kind='open', w=1.6, label='VEHICLE HOLD')])
        deck('equator', -24, [([(sx*34.6, y0), (sx*34.6, yk), (sx*29.7, yk)], W, False)], core('Store_'+n, -24)+[dict(p=(sx*34.6, y0), kind='open', w=1.6, label='COLD STORE')])
        deck('equator', -8, [([(sx*29.7, yk), (sx*41, yk), (sx*41, yh), (sx*46.3, yh)], W, False)], core('Store_'+n, -8)+core('Prow_'+n, -8))
    for z in (32, 0, -28, -48): xe = halls.ENGINE['x0']-.3; deck('core_engine', z, [([(-xe, -420.), (xe, -420.)], W, False)], core('Engine', z)+[dict(p=(sx*xe, -420.), kind='open', w=1.6, label='ENGINE PLANT' if z in (32, -48) else 'ENGINE '+('ONE' if sx > 0 else 'TWO')) for sx in (1, -1)])
    # lobbies of stairs P at the locks of the oxygen rooms
    q_ = halls.OXY_OUT; yo, yl = q_['end']+.3, AFT_LOBBY-HW+NW/2
    for z, *_ in q_['levels']: z = int(z); deck('core_house', z, [([(q_['x'], yo), (q_['x'], yl)], 1.6, False), ([(q_['x']-.8, yl), (12.5, yl)], NW, False)], core('Down', z)+[dict(p=(q_['x'], yo), kind='open', w=1.2, label='OXYGEN ROOM')])
    # spine, aft lobby and the two ways into the reactor hall
    hx, hy = halls.HALL['way'], halls.HALL['y1']+.3
    deck('spine', 0, [([(0, 146.), (0, AFT_LOBBY)], SPINE_W, False), ([(-hx-HW, AFT_LOBBY), (12.5, AFT_LOBBY)], W, False)]+[([(sx*hx, AFT_LOBBY), (sx*hx, hy)], W, False) for sx in (1, -1)], core('Aft', 0)+core('Down', 0)+[dict(p=(sx*hx, hy), kind='open', w=1.6, label='REACTOR HALL') for sx in (1, -1)], [((-SPINE_W/2, 146.), (SPINE_W/2, 146.))])
    b_ = halls.SPINE; D[-1]['doors'] += [dict(p=(sx*SPINE_W/2, y), kind='open', w=1.6, depth=b_['x0']-SPINE_W/2, label=f'CARGO BAY {i+1}') for sx in (1, -1) for i, y in enumerate(b_['slots'])]
    D[-1]['windows'] = [dict(p=(sx*SPINE_W/2, y+d), w=b_['win_w'], z=b_['win_z'], depth=b_['x0']-SPINE_W/2) for sx in (1, -1) for y in b_['slots'] for d in b_['win']]      # look into the bays
    j_ = halls.JUMP; D[-1]['doors'] += [dict(p=(sx*SPINE_W/2, y), kind='open', w=1.6, depth=j_['tube'][0]-SPINE_W/2, label='JUMP DRIVE') for sx in (1, -1) for y in j_['ways']]; D[-1]['windows'] += [dict(p=(sx*SPINE_W/2, y), w=j_['win_w'], z=j_['win_z'], depth=j_['tube'][0]-SPINE_W/2) for sx in (1, -1) for y in j_['win']]
    riser_rooms(0, 'S', True)
    yh, ye = CORES['House1']['y']+NW/2, CORES['Engine']['y']+NW/2      # the passage on deck 7, above the shield tank: joins stairs L, M, N and P
    deck('core_house', 64, [([(CORES['House1']['stair']-1.3, yh), (CORES['House2']['stair']+1.3, yh)], NW, False), ([(7., AFT_LOBBY), (7., ye), (.3, ye)], NW, False), ([(7.-NW/2, AFT_LOBBY), (12.5, AFT_LOBBY)], W, False)], [q for n in ('House1', 'House2', 'Engine', 'Down') for q in core(n, 64)])
    for z in range(80, 64, -4):
        S, P, F = (line('R', s, z) for s in 'SPF'); F = F or (V((0, AFT_LOBBY)), V((1, 0))); y = -420.; aft = [at_y(S, y), at_y(P, y)]
        ring = [aft[1], aft[0], meet(S, F), meet(F, P)]
        d = deck('reactor', z, [(ring, W, True), ([at_y(P, AFT_LOBBY), at_y(S, AFT_LOBBY)], W, False)], core('Aft', z)); corners('R', 'Reactor housing', z, d)
        riser_rooms(z, 'R', True); hall = shape(d); odd = []
        solid = unary_union([shaping.sq(sbox(*b), WALL) for n, b, z0, z1 in core_boxes() if 'Aft' in n]+[shaping.sq(b, WALL) for _, b in shaping.risers(z)])
        for h in hall.interiors:
            free = shaping.sq(Polygon(h), -WALL).difference(solid); y0, y1 = free.bounds[1], free.bounds[3]
            if y1-y0 > 40:                              # the long middle: bays of 14.4 m either side of the centre line, their bulkheads one above the other on all four decks
                n = 0; Y = [y1+1]
                while -276.-14.4*n > y0+9: Y.append(-276.-14.4*n); n += 1
                free = [free.intersection(sbox(*b)) for u, v in zip(Y, Y[1:]+[y0-1]) for b in ((-60, v+(WALL/2 if v > y0 else 0), -WALL/2, u-WALL/2), (WALL/2, v+(WALL/2 if v > y0 else 0), 60, u-WALL/2))]
            else: free = [free]
            for p in [q for f in free for q in shaping.polys(f)]: a, b = shaping.split(p, hall, 330. if y1-y0 > 40 else 170.); odd += a; d["shafts"] += b
        for k, (n, p) in enumerate(shaping.program_aft(odd)): rooms.append(shaped(f'{round((92-z)/4):02d}RC{k+1:02d}', n, 'Reactor housing', z, 'core', shaping.footprint(p, hall)))
        yh = CORES['House1']['y']+NW/2; c1, c2 = (CORES[f'House{i}']['stair'] for i in (1, 2)); make_way(d, [([at_y(P, yh), (c1+1.3, yh)], NW, False), ([(c2-1.3, yh), at_y(S, yh)], NW, False)], core('House1', z)+core('House2', z)+core('Engine', z), ['House1', 'House2', 'Engine'])
    # the passage on deck 14 from stairs Q to stairs A
    c = CORES['Court']; yq = c['y']-NW/2; deck('core_fore', 36, [([(c['stair']-1.3, yq), (-9.8, yq), (-9.8, LOBBY)], NW, False), ([(-9.8-NW/2, LOBBY), (3.8, LOBBY)], W, False)], core('Court', 36)+core('Fore', 36))
    # hangar block
    for z in (-48, -52):
        A, F = line('H', 'A', z), line('H', 'F', z, WALL+1.2); ya, yf = 183.8, F[0].y; xa = max(abs(q.x) for r in rooms if r['id'][2:4] == 'HA' and r['floor'] == z for q in r['fp'])-1; xf = max(abs(q.x) for r in rooms if r['id'][2:4] == 'HF' and r['floor'] == z for q in r['fp'])-1
        fwd = ([(-xf, yf), (xf, yf)], 2.4, False); paths = [([(-xa, ya), (xa, ya)], W, False), ([(6.1, ya), (6.1, LOBBY)], W, False), ([(-7.4, LOBBY), (7.3, LOBBY)], W, False)]; doors = core('Fore', z)+core('Hangar', z)
        if z == -48: paths += [fwd, ([(0, LOBBY), (0, yf)], W, False), ([(-5.2, CORES['Low']['y']+HW), (CORES['Low']['stair']+HW, CORES['Low']['y']+HW)], W, False)]; doors += core('Low', z)
        else:                                   # flight control lies between the aft and forward halves of this deck
            doors.append(dict(p=(6.1, LOBBY+HW), kind='open', w=1.6, label='FLIGHT CONTROL')); deck('hangar', z, [fwd, ([(6.1, 231.3), (6.1, yf)], W, False), ([(-5.2, CORES['Low']['y']+HW), (6.1, CORES['Low']['y']+HW)], W, False)], core('Low', z)+[dict(p=(6.1, 231.3), kind='open', w=1.6, label='FLIGHT CONTROL')])
        deck('hangar', z, paths, doors); riser_rooms(z, 'H', False)
    deck('hangar', -60, [([(-21.3, 183.8), (21.3, 183.8)], W, False)]+[([(sx*20, 183.8), (sx*20, 185.7)], W, False) for sx in (1, -1)], core('Hangar', -60)+[dict(p=(sx*20, 185.7), kind='open', w=1.6, label='BAY '+('A' if sx > 0 else 'B')) for sx in (1, -1)])
    x, y = CORES['Low']['stair'], CORES['Low']['y']; deck('hangar', -60, [([(-19.3, 249.9), (19.3, 249.9)], 2.4, False), ([(x, y), (x, 249.9)], W, False)], core('Low', -60)+[dict(p=(x-HW, 242.5), kind='open', w=1.1, label='WORKSHOP')]+[dict(p=(sx*18, 248.7), kind='open', w=1.6, label='BAY '+('A' if sx > 0 else 'B')) for sx in (1, -1)])
    x, y = CORES['Fore']['stair'], CORES['Fore']['y']; deck('hangar', -60, [([(x, y), (x, y+2.2)], W, False)], core('Fore', -60)[:1]+[dict(p=(x, y+2.2), kind='open', w=1.6, label='READY ROOM')])
    for d in D:
        d['poly'] = poly = shape(d)
        # one door per room, as near the middle of its inner wall as the corridor allows
        for r in rooms:
            if r['floor'] != d['floor'] or 'door' in r: continue
            if r.get('shaped'):
                n_, a, b = shaping.touch(Polygon([q.xy for q in r['fp']]), poly)
                if n_ < 1.2: continue
                a, b = V(a), V(b); L = (b-a).length; t = (b-a)/L; c0 = V(poly.boundary.interpolate(poly.boundary.project(Point(*((a+b)/2)))).coords[0]); inw = (c0-(a+b)/2).normalized(); w = 1.1 if L > 1.7 else .8; cand = [a.lerp(b, .5+s*k/L) for k in [q*.1 for q in range(int((L/2-w/2-.08)/.1)+1)] for s in (1, -1)]
                if r['side'] == 'middle' and c0.y < 181 and 28 < abs(c0.x) < 32: cand.sort(key=lambda q: -q.y)      # doors at the forward end: the way to the lift lobby is long here
            elif r['type'] == 'Bridge': cand = [V((0, LOBBY+HW+.4))]; w = 1.6; inw = V((0, -1))
            elif r['id'][2] in 'TERH' and r['area'] != 'Hangar':
                a, b = r['fp'][3].xy, r['fp'][2].xy; inw = (r['fp'][3]-r['fp'][0]).xy.normalized(); L = (b-a).length; w = 1.1; cand = [a.lerp(b, .5+s*k/L) for k in [q*.25 for q in range(int((L/2-1)/.25)+1)] for s in (1, -1)]
                if r['id'] in door_move.MOVES: cand = [(a+b)/2+V((-inw.y, inw.x))*door_move.MOVES[r['id']][1]]      # nearer to the stairs
            else: continue
            t = V((-inw.y, inw.x))
            for m_ in cand:
                near = lambda q: V(poly.boundary.interpolate(poly.boundary.project(Point(*q))).coords[0])
                c = near(m_); g = (c-m_).dot(inw)
                if not .1 < g < 1.6 or abs((c-m_).dot(t)) > .15: continue
                if all(poly.boundary.distance(Point(*(c+t*u))) < .06 for u in ((-w/2-.05, 0, w/2+.05) if r.get('shaped') else (-1, 0, 1))) and all((V(q['p'])-c).length > (.55+w/2+q['w']/2-.4 if r.get('shaped') else 1.6) for q in d['doors']):
                    d['doors'].append(dict(p=tuple(c), kind='room', w=w, depth=round(g, 2), label=r['type'].upper(), room=r['id'], n=[round(v, 5) for v in -inw])); r['door'] = V((*m_, r['floor'])); break
        for r in rooms:                                        # a second way out of the rooms that need one, as far from the first as the corridors allow
            at = SECOND.get(r['id'])
            if r['floor'] != d['floor'] or 'door' not in r or not (at or r['side'] == 'middle' and r['type'] in shaping.TWO_DOORS): continue
            q_ = [q.xy for q in r['fp']]; best = None; first = next((V(q['p']) for q in d['doors'] if q.get('room') == r['id']), None); w = 1.1; at = at and V(at); far = max((a-b).length for a in q_ for b in q_)
            for a, b in zip(q_, q_[1:]+q_[:1]) if first else ():
                L = (b-a).length; t = (b-a).normalized()
                if L < 2.2: continue
                for k in range(int((L-1.5)/.4)+1):
                    m_ = a+t*(.75+k*.4); c = V(poly.boundary.interpolate(poly.boundary.project(Point(*m_))).coords[0]); inw = (c-m_).normalized(); g = (c-m_).length
                    if not .1 < g < .6 or abs(inw.dot(t)) > .1 or (c-first).length < (3 if at else far/3): continue
                    if all(poly.boundary.distance(Point(*(c+t*u))) < .06 for u in (-.6, 0, .6)) and all((V(q['p'])-c).length > .7+q['w']/2 for q in d['doors']) and (best is None or (-(c-at).length if at else (c-first).length) > best[0]): best = (-(c-at).length if at else (c-first).length, c, g, inw)
            if best: d['doors'].append(dict(p=tuple(best[1]), kind='room', w=w, depth=round(best[2], 2), label=r['type'].upper(), room=r['id'], n=[round(v, 5) for v in -best[3]], second=True))
    return D

def shape(d):
    parts = [(LinearRing(p) if c else LineString(p)).buffer(w/2, cap_style=2, join_style=2) for p, w, c in d['paths']]
    return orient(unary_union(parts).simplify(.004), 1.)

def core_boxes():
    """plan rectangles (x0, y0, x1, y1), z range of each stair and lift shaft"""
    for n, c in CORES.items():
        y = c['y']+WALL+STAIR_L if c.get('turn') else c['y']-WALL; z0, z1 = min(c['stops']), max(c['stops'])
        yield f'Stairs_{n}', (c['stair']-STAIR_W/2, y-STAIR_L, c['stair']+STAIR_W/2, y), z0, z1
        for k, x in enumerate(c['lifts']): yield f'Lift_{n}_{k+1}', (x-LIFT/2, y-LIFT, x+LIFT/2, y), c.get('lift_low', z0), z1      # the lifts end one deck above the hangar

def volumes(D):
    """convex spaces the hull must leave empty: (corners at the bottom, corners at the top)"""
    for d in D:
        z = d['floor']
        if d['section'] == 'tower' and d.get('shafts') is not None: q = d['poly'].exterior.buffer(.35, join_style=2); q = list(Polygon(q.exterior).simplify(.01).exterior.coords)[:-1]; yield [(*k, z-.35) for k in q], [(*k, z+3.6) for k in q]; continue      # tower decks: everything inside the outer corridor
        for p, w, c in d['paths']:
            p = p+p[:1] if c else p
            for a, b in zip(p, p[1:]):
                a, b = V(a), V(b); t = (b-a).normalized(); n = V((-t.y, t.x))*(w/2+.35); a = a-t*(w/2+.35); b = b+t*(w/2+.35); q = (a-n, b-n, b+n, a+n)
                yield [(*k, z-.35) for k in q], [(*k, z+H+.35) for k in q]
    for _, (x0, y0, x1, y1), z0, z1 in core_boxes():
        q = ((x0-.2, y0-.2), (x1+.2, y0-.2), (x1+.2, y1+.2), (x0-.2, y1+.2)); yield [(*k, z0-.6) for k in q], [(*k, z1+3.3) for k in q]

def cut(r): return unary_union([sbox(*b) for b in r.get('cut', [])])      # what stairs and passages take out of the middle of a room
def check(D, rooms):
    """-> list of problems: corridors through rooms or shafts, rooms without a door"""
    bad = [f"{r['id']} {r['type']} has no door" for r in rooms if r['area'] != 'Hangar' and 'door' not in r]
    for d in D:
        if d['poly'].geom_type != 'Polygon': bad.append(f"{d['section']} {d['floor']} is in {len(d['poly'].geoms)} pieces")
        for r in rooms:
            if r['floor'] == d['floor'] and (a := Polygon([q.xy for q in r['fp']]).difference(cut(r)).intersection(d['poly']).area) > .01: bad.append(f"{r['id']} overlaps the {d['section']} corridor by {a:.2f} m2")
        for n, b, z0, z1 in core_boxes():
            if z0-.5 <= d['floor'] <= z1+.5 and (a := sbox(*b).intersection(d['poly']).area) > .01: bad.append(f"{n} overlaps the {d['section']} {d['floor']} corridor by {a:.2f} m2")
    for n, b, z0, z1 in core_boxes():
        for r in rooms:
            if z0-.5 <= r['floor'] <= z1+.5 and (a := Polygon([q.xy for q in r['fp']]).difference(cut(r)).intersection(sbox(*b)).area) > .01: bad.append(f"{n} overlaps {r['id']} by {a:.2f} m2")
    return bad
