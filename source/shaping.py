"""Rooms that take the shape of the ship. Pure plan, called by corridors.py after the standard rooms are placed.
ring():  what the straight rooms along the hull leave over, mostly the corners. Each becomes a room that follows the hull round.
split(): cuts any leftover space into rooms with straight walls. Whatever cannot be a room is returned as a duct shaft."""
import math
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import split as cut, unary_union
WALL = .3; NARROW = 2.2; SMALL = 8.                       # wall between rooms; least width and area of a room
sq = lambda g, d: g.buffer(d, join_style=2, mitre_limit=8)
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .01]
def clean(p):
    """drop points that hardly bend the outline"""
    if p.interiors: return p
    p = orient(p.simplify(.03), 1.); q = list(p.exterior.coords)[:-1]; k = True
    while k and len(q) > 3:
        k = False
        for i in range(len(q)):
            a, b, c = q[i-1], q[i], q[(i+1) % len(q)]; L = math.dist(a, c)
            if L < 1e-6 or abs((c[0]-a[0])*(b[1]-a[1])-(c[1]-a[1])*(b[0]-a[0]))/L < .04: q.pop(i); k = True; break
    return Polygon(q)
def touch(p, hall):
    """longest straight piece of wall that stands against the corridor: (length, a, b)"""
    best = (0., None, None); near = hall.buffer(WALL+.08, join_style=2); q = list(p.exterior.coords)
    for a, b in zip(q, q[1:]):
        g = LineString([a, b]).intersection(near)
        for s in getattr(g, 'geoms', [g]):
            if s.geom_type == 'LineString' and s.length > best[0] and hall.distance(s.interpolate(.5, True)) > .1: best = (s.length, s.coords[0], s.coords[-1])
    return best
def fat(p): r = p.minimum_rotated_rectangle; q = r.exterior.coords; a, b = sorted((math.dist(q[0], q[1]), math.dist(q[1], q[2]))); return p.area/max(r.area, 1e-6)*min(1., 1.9*a/max(b, 1e-6))
def reflex(p):
    q = list(orient(p, 1.).exterior.coords)[:-1]; n = len(q); out = []
    for i in range(n):
        a, b, c = q[i-1], q[i], q[(i+1) % n]; s = (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        if s/(math.dist(a, b)*math.dist(b, c)+1e-9) < -.12: out.append((a, b, c))
    return out
def split(p, hall, most, bent=False):
    """-> (rooms, shafts). most = largest area; bent = one inside corner is welcome (a room round the corner of the hull)"""
    out, left = [], []; todo = polys(sq(sq(p, -NARROW/2), NARROW/2).intersection(p)); left += polys(p.difference(unary_union([sq(t, .01) for t in todo]))) if todo else [p]
    while todo:
        r = clean(todo.pop()); rf = reflex(r); hole = [h for h in r.interiors if Polygon(h).area > .05]; r = r if hole else clean(Polygon(r.exterior)); rf += [(b, a, b) for h in hole for a, b in zip(list(h.coords), list(h.coords)[1:])]; L = touch(r, hall)[0]
        if r.area < SMALL or L < (1.25 if bent else 1.7): left.append(r); continue
        if not hole and r.area <= most and (not rf or bent or (len(rf) == 1 and fat(r) > .74)): out.append(r); continue
        x0, y0, x1, y1 = r.bounds; D = (x1-x0)+(y1-y0); lines = []; q = list(r.exterior.coords)
        for a, b, c in rf:
            for e, f in ((a, b), (c, b)): u = (f[0]-e[0], f[1]-e[1]); k = D/math.hypot(*u); lines.append((b, (u[0]*k, u[1]*k)))
        if r.area > most or not rf:
            for a, b in zip(q, q[1:]):
                l = math.dist(a, b)
                if l > 6: n = (-(b[1]-a[1])/l*D, (b[0]-a[0])/l*D); lines += [((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t), n) for t in (.25, .333, .4, .5, .6, .667, .75)]
        best = None
        for o, u in lines:
            ln = LineString([(o[0]-u[0], o[1]-u[1]), (o[0]+u[0], o[1]+u[1])]); parts = [clean(k) for k in polys(sq(sq(r.difference(ln.buffer(WALL/2, cap_style=2)), -.6), .6)) if k.area > 1]
            if len(parts) < 2 and not (hole and parts and len(parts[0].interiors) < len(hole)): continue
            ok = [k for k in parts if k.area >= SMALL and touch(k, hall)[0] >= 1.7]; s = sum(k.area*fat(k) for k in ok)/r.area-.05*len(parts) if r.area > 2.2*most else sum(k.area*fat(k)*(1 if not reflex(k) else .8) for k in ok)/r.area-.05*len(parts)
            if best is None or s > best[0]: best = (s, parts)
        if best is None or best[0] < (.0 if r.area > most or hole else .3):
            (out if r.area <= most*1.5 and not hole else left).append(r); continue
        todo += best[1]
    return sorted(out, key=lambda r: -r.area), [g for g in left if g.area > .4]
def ring(env, loop, hall, rooms, bent=130.):
    """env = clear space inside the hull skin on this deck; loop = outer corridor, filled in; rooms = footprints along the hull"""
    free = env.difference(sq(loop, WALL)); free = free.difference(unary_union([sq(r, WALL) for r in rooms])) if rooms else free; out, left = [], []
    for p in polys(sq(sq(free, -.4), .4)):
        a, b = split(p, hall, bent, True); out += a; left += b
    return out, left
def footprint(p, hall):
    """corners clockwise, starting with the wall that stands against the corridor"""
    _, a, b = touch(p, hall); q = list(orient(p, -1.).exterior.coords)[:-1]; m = Point((a[0]+b[0])/2, (a[1]+b[1])/2); i = min(range(len(q)), key=lambda i: LineString([q[i], q[(i+1) % len(q)]]).distance(m)); return q[i:]+q[:i]

# ---- risers: straight shafts for pipes and cables beside the stairs and lifts, one closet with a door on every deck they pass
RISERS = {   # name: (x0, x1, y1, top floor, bottom floor, area letter). y1 is the wall to the lift lobby
    'Wet riser': (-7.2, -4.5, 199.8, 80, -52), 'Power riser A': (-4.5, -3.2, 219.6, 80, -4), 'Data riser A': (-2.9, -1.6, 219.6, 80, -4),
    'Power riser C': (-4.5, -3.2, 239.6, -4, -52), 'Data riser C': (-2.9, -1.6, 239.6, -4, -52),      # down to the hangar decks, beside stairs D
    'Power riser B': (-4.5, -3.2, 259.9, 64, -4), 'Data riser B': (-2.9, -1.6, 259.9, 64, -4), 'Aft riser': (-6.3, -4.5, -269.6, 80, 0)}
RISER_L = 4.55
def risers(z):
    """[(name, box)] on the deck at height z"""
    return [(n, sbox(x0, y1-RISER_L, x1, y1)) for n, (x0, x1, y1, a, b) in RISERS.items() if b <= z <= a and not (n == 'Aft riser' and 0 < z < 68)]

# ---- what the shaped rooms are used for
def program(z, odd):
    """gives each leftover room of a tower deck a use -> [(type, polygon)]. Services first: a deck needs its own air, power, data and water rooms close to the risers"""
    rest = sorted(odd, key=lambda p: -p.area); out = []; near = lambda n: (lambda x: Point((x[0]+x[1])/2, x[2]))(RISERS[n])
    def take(kind, lo, hi, key):
        c = [p for p in rest if lo <= p.area <= hi and fat(p) > .45]
        if c: p = min(c, key=key); rest.remove(p); out.append((kind, p))
    big = lambda p: -p.area*fat(p); B = z <= 64
    take('Air handling room', 28, 99, lambda p: big(p)+p.distance(near('Wet riser'))*.3)
    if B: take('Air handling room', 28, 99, lambda p: big(p)+p.distance(near('Power riser B'))*.3)
    take('Electrical room', 11, 45, lambda p: p.distance(near('Power riser A')))
    take('Telecom room', 9, 40, lambda p: p.distance(near('Data riser A')))
    take('Pump room', 11, 45, lambda p: p.distance(near('Wet riser')))
    if B: take('Electrical room', 11, 45, lambda p: p.distance(near('Power riser B')))
    for y in (230, 190): take('Washroom', 16, 48, lambda p: abs(p.centroid.y-y))
    take('Cleaners room', 7, 16, lambda p: p.area)
    use = ('Study', 'Locker room', 'Small store', 'Quiet room'); k = round((92-z)/4)
    for i, p in enumerate(sorted(rest, key=lambda p: (round(p.centroid.y/4), -p.centroid.x))): out.append(('Small store' if p.area < 13 or fat(p) < .4 else use[(k+i//2) % 4], p))
    return out
def program_aft(odd):
    """the same for the middle of the reactor housing: big plant rooms, and the deck's own services near the lifts"""
    rest = sorted(odd, key=lambda p: -p.centroid.y); out = []
    for kind, lo, hi in (('Electrical room', 9, 60), ('Telecom room', 9, 60), ('Pump room', 9, 60), ('Washroom', 14, 60), ('Air handling room', 28, 200), ('Washroom', 14, 200)):
        p = next((p for p in rest if lo <= p.area <= hi), None) or (min(rest[:6], key=lambda p: p.area) if rest else None)
        if p: rest.remove(p); out.append((kind, p))
    if rest: out.append(('Air handling room', rest.pop(len(rest)*2//3)))
    return out+[('Plant room', p) for p in rest]
# service rooms on the decks that have no tapering courts: (deck heights, type, x0, y0, x1, y1)
FIXED = [((0,), 'Air handling room', -11.6, 268.7, -1.6, 280.4), ((0,), 'Electrical room', 1.6, 268.7, 7.4, 280.4), ((0,), 'Telecom room', 7.7, 268.7, 13.4, 280.4),      # deck 23: between the garden and the cargo wells
         ((-4,), 'Air handling room', -11.6, 222.8, -1.6, 233.), ((-4,), 'Air handling room', 1.6, 222.8, 11.6, 233.), ((-4,), 'Washroom', -11.6, 242.9, -1.6, 249.), ((-4,), 'Pump room', 1.6, 242.9, 11.6, 249.), ((-4,), 'Electrical room', -11.6, 249.3, -1.6, 255.), ((-4,), 'Telecom room', 1.6, 249.3, 11.6, 255.),
         # deck 35, on the island between the hangar bays
         ((-48,), 'Pilot mess', -7.6, 203., -1.6, 214.), ((-48,), 'Simulator room', 1.6, 203., 7.6, 214.), ((-48,), 'Suit room', -7.6, 214.3, -1.6, 223.5), ((-48,), 'Fitness room', 1.6, 214.3, 7.6, 225.5), ((-48,), 'Washroom', -7.6, 223.8, -1.6, 233.), ((-48,), 'Training room', 1.6, 225.8, 7.6, 234.5),
         ((-48,), 'Electrical room', -7.6, 242.8, -1.6, 248.4), ((-48,), 'Telecom room', 1.6, 242.8, 7.6, 248.4),
         # deck 36, forward of flight control
         ((-52,), 'Washroom', -7.6, 242.8, -1., 247.4), ((-52,), 'Electrical room', -.7, 242.8, 4.5, 247.4), ((-52,), 'Telecom room', -7.6, 231.3, 4.5, 234.7),
         ((-48, -52), 'Air handling room', -7.6, 185.4, -.2, 194.9), ((-48, -52), 'Electrical room', .1, 185.4, 4.5, 190.), ((-48, -52), 'Telecom room', .1, 190.3, 4.5, 194.9)]
def corner(z, p, light):
    """use of a room at a corner of the hull. light = it has windows"""
    return (('Corner lounge', 'Winter garden', 'Reading room')[round((92-z)/4) % 3] if p.area > 45 else 'Lookout') if light else ('Plant room' if p.area > 60 and z == 40 and p.centroid.y < 240 else 'Long store' if p.area > 25 else 'Small store')      # deck 13 has no outlook beside the hull: the tower's main plant stands there

# ---- the middle of decks 23 and 24, between the ring of rooms along the hull, the garden and the cargo hold
AISLE, FAR, STUB = 30., 68.1, 305.3                        # x of the two long corridors on each side; y of the short corridor to stairs G beside the cargo wells
CROSS = {0: (221.2, 267.1, 363.), -4: (221.2, 261.5, 363.)}      # y of the corridors across the ship; the lift lobby at 201.4 is one more
BULKHEAD = dict(y=(202.85, 280.85, 346.55), x=(66.65,))    # pressure bulkheads PB1, the same lines on both decks: y right across the ship; x to port and starboard, between y 202.85 and the ring
COLS = (0, 10.55, 19.5, AISLE, 43.2, 54.9, FAR, 79.9, 200.)      # party walls at these x, 11.73 m apart at most: as far as a deck beam DB5 carries plant (S-002)
ROWS = {0: ((161., 180.75, 201.), (202., 221.2), (221.2, 241.5, 262.), (262.3, 281.)), -4: ((161., 180.75, 201.), (202., 221.2), (221.2, 241.8, 261.5), (261.5, 281.))}
SIDE = (281., 292.75, 305.3, 318.3, 328., 337.5, 346.4)    # the strips beside the cargo wells, cut across
BOW = (346.7, 363., 380.)
TWO_DOORS = ('Muster hall', 'Sports hall', 'Market hall', 'Club room', 'Music room', 'Training room', 'Crop hall', 'Switchgear room', 'Battery room')      # many people, or a way out past a fault
SERVICE = {   # (row start, column at x) -> small service rooms one behind the other, starting at the corridor at FAR
    0: {(202., 60.): ('Electrical room', 'Telecom room', 'Washroom'), (161., 60.): ('Air handling room', 'Washroom'), (262.3, 60.): ('Air handling room', 'Electrical room')},
    -4: {(202., 60.): ('Electrical room', 'Telecom room', 'Washroom'), (161., 60.): ('Air handling room', 'Washroom'), (261.5, 60.): ('Electrical room', 'Telecom room', 'Pump room')}}
def use(z, x, y, a):
    """what a room of the middle is for. Public life on deck 23 round the garden, crops, plant and stores on deck 24"""
    s, X = x > 0, abs(x)
    if z == 0 and y > 364 and X < 31: return 'Repair shop'          # next to the sensor bays in the bow
    if a < 30: return 'Small store' if a < 14 else 'Long store'
    if z == 0:
        if y < 201: return ('Training room' if y > 181 else 'Parts store') if X < 30 else ('Repair shop' if s else 'Parts store') if X < 69 else ('Music room' if s else 'Training room') if y > 181 else 'Parts store'
        if y < 262: return (('Market hall' if s else 'Muster hall') if y < 221.2 else ('Sports hall' if s else 'Club room') if y < 241.5 else ('Muster hall' if s else 'Sports hall')) if X < 69 else 'Club room' if y < 241 else 'Repair shop'
        if y < 281: return 'Freight lobby' if X < 30 else 'Quarantine room' if X < 45 else 'Parts store'
        return 'Warehouse'
    if y < 201: return ('Water plant' if s else 'Recycling plant') if X < 30 else ('Chiller room' if X < 44 else 'Switchgear room' if X < 56 else 'Battery room') if y < 181 else ('Switchgear room' if X < 44 else 'Chiller room') if X < 69 else 'Water plant'
    if y < 281: return ('Harvest room' if y < 221.2 else 'Cold room' if y > 261 else 'Crop hall') if X < 30 else 'Crop hall' if X < 69 else 'Crop hall' if y < 262 else 'Cold room'
    return 'Warehouse' if y < 346.6 or X > 10.5 else 'Parts store'
def middle(z, hall, taken):
    """-> (rooms [(type, polygon)], shafts). hall = the corridors of this deck, taken = everything else that stands there"""
    loop = Polygon(hall.exterior); free = sq(loop, -WALL).difference(sq(hall, WALL)).difference(unary_union([sq(t, WALL) for t in taken])); out, left = [], []
    def cell(x0, x1, y0, y1): return sbox(x0+WALL/2, y0+WALL/2, x1-WALL/2, y1-WALL/2).intersection(free)
    def add(g, small=None):
        for p in polys(sq(sq(g, -.9), .9).intersection(g)):
            p = clean(Polygon(p.exterior)) if not p.interiors else p
            if not p.interiors and p.area >= SMALL and touch(p, hall)[0] >= 1.7: out.append((small or use(z, p.centroid.x, p.centroid.y, p.area), p))
            else: a, b = split(p, hall, 230.); out.extend((small or use(z, q.centroid.x, q.centroid.y, q.area), q) for q in a); left.extend(b)
    for row in ROWS[z]:
        for y0, y1 in zip(row, row[1:]):
            for x0, x1 in zip(COLS, COLS[1:]):
                for s in (1, -1):
                    a, b = sorted((s*x0, s*x1)); k = SERVICE[z].get((y0, 60.)) if x0 == 54.9 else None
                    if k: h = (y1-y0)/len(k); [add(cell(a, b, y0+i*h, y0+(i+1)*h), n) for i, n in enumerate(k)]
                    else: add(cell(a, b, y0, y1))
    for y0, y1 in zip(SIDE, SIDE[1:]): [add(cell(*sorted((s*41.4, s*200.)), y0, y1).intersection(sbox(-FAR, 0, FAR, 500) if y1 < 306 else sbox(-200, 0, 200, 500))) for s in (1, -1)]
    for y0, y1 in ((SIDE[0], SIDE[2]-1.),): [add(cell(*sorted((s*FAR, s*200.)), y0, y1)) for s in (1, -1)]
    for y0, y1 in zip(BOW, BOW[1:]):
        for x0, x1 in zip((0, 10.55, 19.5, 31., 42.5), (10.55, 19.5, 31., 42.5, 200.)): [add(cell(*sorted((s*x0, s*x1)), y0, y1)) for s in (1, -1)]
    return out, left
