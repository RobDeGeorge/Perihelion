"""The inside of the command tower: rooms without windows in the space between its corridors. Pure plan, called by corridors.py.
Each space enclosed by corridors is filled greedily with the largest room that fits against one of its walls, port and starboard alike where possible.
The tapering space beside them is cut into rooms that follow the corridor walls (shaping.py). What is still left over is recorded as service shafts."""
from mathutils import Vector as V
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity, prepare
WALL = .3; GAP = .34                                     # between rooms; between a room and the corridor face
# clear size (width along the corridor, depth). Largest first.
SIZE = {'Storm shelter': (14.1, 12.), 'Tank room': (14.1, 12.), 'Deep store': (14.1, 12.), 'Air plant': (14.1, 9.), 'Power room': (9.3, 9.), 'Laundry': (9.3, 6.), 'Vault': (9.3, 6.)}
SHAPES = sorted({*SIZE.values()}, key=lambda q: -q[0]*q[1])
# what each deck's rooms of one size are used for, in turn
USE = {(14.1, 12.): lambda z: ['Storm shelter', 'Tank room', 'Deep store', 'Deep store', 'Tank room', 'Deep store'], (14.1, 9.): lambda z: ['Air plant'], (9.3, 9.): lambda z: ['Power room'],
       (9.3, 6.): lambda z: ['Laundry', 'Vault'] if z in (76, 64, 60, 52, 48) else ['Vault']}      # laundries on the decks with cabins
def rect(p, t, n, w, d, u):
    """room footprint in the plan's order: outer left, outer right, inner right, inner left. p on the corridor face, t along it, n away from it, u = middle"""
    c = p+t*u+n*GAP; return [c-t*w/2+n*d, c+t*w/2+n*d, c+t*w/2, c-t*w/2]
def pack(court, solid):
    """-> [(footprint, size)] for one space; solid = shafts inside it"""
    free = court.buffer(-WALL, join_style=2).difference(solid.buffer(WALL, join_style=2)) if not solid.is_empty else court.buffer(-WALL, join_style=2); out = []; P = [V(q) for q in list(Polygon(court.exterior).exterior.coords)[:-1]]
    if not court.exterior.is_ccw: P = P[::-1]
    edges = [(a, (b-a).normalized(), (b-a).length) for a, b in zip(P, P[1:]+P[:1]) if (b-a).length > 9.6 and min(abs(b.x-a.x), abs(b.y-a.y)) < .02]      # never at an angle to the ship
    def fits(f): return free.contains(Polygon(f).buffer(-.02))
    for w, d in SHAPES:
        for sym in (True, False):
            go = True
            while go:
                go = False; best = None
                for a, t, L in edges:
                    n = V((-t.y, t.x)); u = w/2+.2
                    while u < L-w/2-.2+1e-6:
                        f = rect(a, t, n, w, d, u)
                        if fits(f):
                            m = [V((-q.x, q.y)) for q in f]; m = [m[1], m[0], m[3], m[2]]; own = sum((q-r).length for q, r in zip(f, m)) < .3; ok = not sym or own or (fits(m) and Polygon(m).buffer(.14, join_style=2).intersection(Polygon(f).buffer(.14, join_style=2)).area < .05)
                            if ok:                    # snug placements first: the least free edge left over
                                pf = Polygon(f).buffer(.4, join_style=2); k = pf.difference(free).area
                                if best is None or k > best[0]+1e-6: best = (k, f, None if own or not sym else m)
                        u += .3
                if best:
                    go = True
                    for f in (best[1], best[2]):
                        if f: out.append((f, (w, d))); free = free.difference(Polygon(f).buffer(WALL, join_style=2))
    return out, free
def fill(z, poly, shafts, rooms, make):
    """adds the inner rooms of one deck; make(id, type, footprint) builds a room record.
    Standard rooms first, square to the ship, then rooms cut to the shape of what is left. Returns the leftover shafts (polygons)"""
    import shaping
    k = 0; left = []; seen = {}; odd = []
    for h in sorted(poly.interiors, key=lambda h: h.centroid.y):
        got, free = pack(Polygon(h), unary_union([q for q in shafts if Polygon(h).intersects(q)] or [Polygon()]))
        for f, size in sorted(got, key=lambda g: (-g[1][0]*g[1][1], round(sum(q.y for q in g[0])/4), -sum(q.x for q in g[0]))):
            use = USE[size](z); i = seen.get(size, 0); seen[size] = i+1; k += 1; rooms.append(make(k, use[i//2 % len(use)], f))
        for p in shaping.polys(shaping.sq(shaping.sq(free, -.3), .3)): a, b = shaping.split(p, poly, 62.); odd += a; left += b
    for kind, p in shaping.program(z, odd): k += 1; rooms.append(make(k, kind, shaping.footprint(p, poly), True))
    return left
