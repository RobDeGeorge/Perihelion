"""The pressure bulkheads PB1 of decks 23 and 24 as drawn: straight lines from source/shaping.py that step to the nearest party wall in the outer ring, along the wall of the ring corridor. Every drawing set takes the lines from here."""
import os, sys, math, functools
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source'))
def base():
    import shaping; return shaping.BULKHEAD
def step(fp, door, line):
    """points of the way round one ring room, from the ring corridor out to the hull, for the straight line that would cut it. The room's door is in the wall to the ring corridor"""
    q = [(float(a), float(b)) for a, b in list(fp.exterior.coords)[:-1]]; i = min(range(4), key=lambda i: LineString([q[i], q[(i+1) % 4]]).distance(Point(door)))
    walls = [(q[i], q[(i+3) % 4]), (q[(i+1) % 4], q[(i+2) % 4])]; u, v = walls[0][0], walls[1][0]; n = math.dist(u, v); e = ((u[0]-v[0])/n, (u[1]-v[1])/n)
    at = LineString([(u[0]+60*e[0], u[1]+60*e[1]), (v[0]-60*e[0], v[1]-60*e[1])]).intersection(line); at = (at.x, at.y); a, b = min(walls, key=lambda w: math.dist(w[0], at)); k = .15 if a is u else -.15; k = (k*e[0], k*e[1])
    return [at, (a[0]+k[0], a[1]+k[1]), (b[0]+.3*(b[0]-a[0])+k[0], b[1]+.3*(b[1]-a[1])+k[1])]      # k: to the middle of the party wall
@functools.lru_cache(None)
def lines(z, geom=None):
    """[LineString] on the deck with its floor at z, clipped to the hull"""
    if z not in (0, -4): return []
    import geom as G; from geom import DECKS as DK, polys; H = unary_union([Polygon(p.exterior) for p in polys(G.hull(z))]); B = base(); out = []; doors = {r['id']: r.get('door') or r.get('doors') for r in G.D['rooms']}; ring = [r for r in DK[z].rooms if r.id[2] == 'E' and r.id[3] in 'SP']
    for y in B['y']:
        left, right = [(-200, y)], [(200, y)]
        for r in ring:
            if LineString([(-200, y), (200, y)]).intersection(r.fp.buffer(-.1)).length < .3: continue
            s = step(r.fp, (doors[r.id][0], -doors[r.id][2]), LineString([(-200, y), (200, y)])); (right if r.fp.centroid.x > 0 else left)[:] = s[::-1]
        out.append(LineString(left+right[::-1]))
    for x in (k*x for x in B['x'] for k in (1, -1)):                 # the lines along the ship end at the hull in the same way
        q = LineString([(x, min(B['y'])), (x, 400)]); hit = sorted((r for r in ring if q.intersection(r.fp.buffer(-.1)).length > .3), key=lambda r: r.fp.centroid.y)
        out.append(LineString([(x, min(B['y']))]+step(hit[0].fp, (doors[hit[0].id][0], -doors[hit[0].id][2]), q)) if hit else q)
    return [max(getattr(g, 'geoms', [g]), key=lambda e: e.length) for g in (q.intersection(H) for q in out)]
def through_rooms(z):
    """[(room id, metres)] a line runs through: must be empty"""
    from geom import DECKS as DK; return [(r.id, round(g, 2)) for r in DK[z].rooms for q in lines(z) if (g := q.intersection(r.fp.buffer(-.1)).length) > .3]
if __name__ == '__main__':
    import geom; geom.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../bevy_demo/assets/ships'))
    for z in (0, -4): print(z, [[(round(x, 1), round(y, 1)) for x, y in q.coords] for q in lines(z)], 'through', through_rooms(z))
    from shapely.geometry import Point as P_
    for z in (0, -4):
        near = []
        for q in lines(z):
            c = list(q.coords)
            for a, b in zip(c, c[1:]):
                if abs(a[1]-b[1]) > 1e-6 and abs(a[0]-b[0]) > 1e-6: near += [(r['id'], round(LineString([a, b]).distance(P_(r['door'][0], -r['door'][2])), 2)) for r in geom.D['rooms'] if r['floor_y'] == z and r.get('door') and LineString([a, b]).distance(P_(r['door'][0], -r['door'][2])) < .8]
        print('deck floor', z, 'doors in the stepped stretches', near)
