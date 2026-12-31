"""What a door, a wall or stairs Q would change: walks on the graph of the 3D walk with one link more or a strip closed. The limit counts to a stair, from the farthest place a person can stand, as in source/check_routes.py.
usage: python arch_whatif.py <walk.pkl>  ->  schedules/A_whatif.json"""
import json, math, os, pickle, sys, numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = f'{HERE}/../source'; SHIP = f'{HERE}/../bevy_demo/assets/ships'; FILE = f'{HERE}/schedules/A_whatif.json'
# stairs Q as studied: shaft, door in its aft face, the lane past it on decks 23 and 24, walk from each mouth of the lane to the door
Q = dict(shaft=(-14.1, 173.3, -11.5, 177.9), door=(-12.8, 173.0), lane=(170.9, 173.0), x0=-29.2, x1=-1.0, wall=.2, mouths=((-1.0, 11.8), (-29.2, 16.4)), roof=2.7)
sys.path[:0] = [SRC]; S = (1, -1); LY = 172.1
both = lambda f: [f(s) for s in S]
# (name, floor heights and part of the ship, rooms, new links, mouths, closed strips, what)
CASES = [
 ('Q', (-5.5, 3., 140, 340), ['23EN109', '23EN114', '23EN115', '24EN132', '24EN133', '24EN136', '24EN137', '24EN138'], [], [((x, LY, z), m) for z in (0., -4.) for x, m in Q['mouths']], [], 'Stairs Q down to deck 24 with a lane past them on decks 23 and 24'),
 ('Q2', (-5.5, 3., 140, 340), ['23EN109', '24EN132'], [((24.3, 162.2, 0.), (24.3, 160.4, 0.)), ((24., 162.2, -4.), (24., 160.4, -4.))], [((x, LY, z), m) for z in (0., -4.) for x, m in Q['mouths']], [], 'Stairs Q, and a second door in the aft wall of the room, x 24'),
 ('N', (-5.5, 3., 140, 340), ['23EN109', '24EN132'], [((24.3, 162.2, 0.), (24.3, 160.4, 0.)), ((24., 162.2, -4.), (24., 160.4, -4.))], [], [], 'Only the second doors, without stairs Q'),
 ('1', (-5.5, 3., 140, 340), ['24EN57', '24EN70', '24EK03', '24EK04', '24ES04', '24EP04'], both(lambda s: ((s*84, 242.4, -4.), (s*84, 241.2, -4.))), [], [], 'A door between the crop halls 24EN57 and 24EN73, port 24EN70 and 24EN86, x 84'),
 ('2', (-5.5, 3., 140, 340), ['23EN58', '23EN63'], both(lambda s: ((s*80.4, 251.7, 0.), (s*79.2, 251.7, 0.))), [], [], 'A door between the repair shops 23EN58 and 23EN59, port 23EN63 and 23EN62, y 251.7'),
 ('3', (-5.5, 3., 140, 340), ['24EN60', '24EN67'], both(lambda s: ((s*49, 242.4, -4.), (s*49, 241.2, -4.))), [], [], 'A door between the crop halls 24EN60 and 24EN76, port 24EN67 and 24EN83, x 49'),
 ('4', (-5.5, 3., 140, 340), ['24EN47'], [], [], [((-43.2, 278.1, -29.9, 281.), -4.)], 'Forward wall 2.3 m farther aft, y 278.1, 30 m² less'),
 ('5', (38.5, 42.5, 150, 320), ['13TK01', '13TK02'], both(lambda s: ((s*11.5, 299.6, 40.), (s*11.5, 298.2, 40.))), [], [], 'A second door to the corridor ahead, x 11.5, y 298.9'),
 ('6', (46.5, 50.5, 140, 300), ['11TC29', '11TC30'], [], [], [((-6.8, 185., -1.4, 187.5), 48.), ((6.6, 185., 12., 187.5), 48.)], 'Inner end 5 m shorter, given to the room beside it'),
 ('7', (66.5, 70.5, -460, -250), ['06RP02'], [((-20.9, y, 68.), (-19.3, y, 68.)) for y in (-396., -388.)], [], [], 'Two doors, y -388 and -396, in place of the one in the middle'),
 ('8', (78.5, 82.5, -420, -250), ['03RS05', '03RP05'], [((16.5, -295.4, 80.), (16.5, -293.9, 80.)), ((-17., -318.2, 80.), (-17.4, -319.6, 80.))], [], [], 'Doors 03RS05 to 03RS06 and 03RP05 to 03RP04, agreed, not built yet'),
 # the eight rooms of stairs Q without stairs Q: ways into the rooms ahead, which have doors to the corridor of stairs A
 ('9', (-5.5, 3., 140, 340), ['24EN132', '24EN133'], [((15., 179.7, -4.), (15., 181.6, -4.)), ((20.1, 172., -4.), (18.7, 172., -4.))], [], [], 'Doors 24EN133 to 24EN113, x 15, and 24EN132 to 24EN133, y 172'),
 ('10', (-5.5, 3., 140, 340), ['24EN136', '24EN137'], [((-15., 179.7, -4.), (-15., 181.6, -4.)), ((-21.8, 179.7, -4.), (-21.8, 181.6, -4.)), ((-20.1, 184.5, -4.), (-18.7, 184.5, -4.))], [], [((-29., 161., -19.8, 164.7), -4.)], 'Doors 24EN136 to 24EN117, x -15; 24EN137 to 24EN118, x -21.8; 24EN118 to 24EN117, y 184.5. Aft wall of 24EN137 3.0 m forward'),
 ('11', (-5.5, 3., 140, 340), ['24EN138'], [((-42.4, 174.2, -4.), (-44., 174.2, -4.)), ((-54.1, 179.1, -4.), (-55.7, 179.1, -4.))], [], [], 'Doors 24EN138 to 24EN139, y 174.2, and 24EN139 to the washroom 24EN126, y 179.1'),
 ('12', (-5.5, 3., 140, 340), ['23EN115'], [((-42.4, 178.7, 0.), (-44., 178.7, 0.)), ((-54.1, 179.1, 0.), (-55.7, 179.1, 0.))], [], [], 'Doors 23EN115 to 23EN116, y 178.7, and 23EN116 to the washroom 23EN103, y 179.1'),
 ('13', (-5.5, 3., 140, 340), ['23EN109'], [((24., 179.7, 0.), (24., 182.4, 0.))], [], [((20., 161., 29., 163.7), 0.)], 'Door 23EN109 to 23EN89, x 24. Aft wall 2.0 m forward'),
 ('14', (-5.5, 3., 140, 340), ['23EN114'], [((-22., 179.7, 0.), (-22., 182.4, 0.)), ((-26.4, 179.7, 0.), (-26.4, 182.4, 0.)), ((-20.2, 193.5, 0.), (-18.8, 193.5, 0.))], [], [((-29., 161., -20., 165.7), 0.)], 'Two doors 23EN114 to 23EN95, x -22.0 and -26.4, and one 23EN95 to 23EN94, y 193.5. Aft wall 4.0 m forward'),
 ('15', (-5.5, 3., 140, 340), ['24EN100'], [((-28.1, 211.3, -4.), (-20.2, 211.3, -4.))], [], [], 'A cross lane 0.90 m wide through the racks, y 211.3, from the corridor door to the far side')]
# refuges and the sodium pipes in the reactor hall: R29 moved, one more on port, both boxes inside the hall against the side wall, clear of the pipes in that wall
# refuges of the propellant halls that move away from the hydrogen pipes, decided 31 December, places measured by us against steel, machines, pipes and walks: middle of the front, the way the front faces, m to the nearest hydrogen pipe
MOVED = {'R110': (49.50, -266.00, -1., 0., 7.5), 'R111': (60.03, -232.22, -.7863, -.6178, 8.0), 'R116': (-49.50, -266.00, 1., 0., 7.5), 'R117': (-60.03, -232.22, .7863, -.6178, 8.0)}; OXMORE = 21.1; MWALK = (55.8, 73.9)          # longest walk in the hall with them, and with R110 or R116 lost; how much farther R110 and R116 are from the doors of the lower oxygen room
def moved_shape(t):
    from shapely.geometry import Polygon; x, y, a, b, _ = MOVED[t]; return Polygon([(x-b*u-a*v, y+a*u-b*v) for u, v in ((-1.7, 0), (1.7, 0), (1.7, 2.3), (-1.7, 2.3))])
NEW_R = {'R29': (32.85, -329.5), 'R142': (-32.85, -358.5)}; BOX = (2.3, 3.4)          # m into the hall, along the wall
def sodium():
    """[(tag, LineString, z)] level runs of the four loops under the gallery, from routes/M.json"""
    from shapely.geometry import LineString; o = []
    def walk(q):
        if isinstance(q, dict) and 'pts' in q: yield q
        elif isinstance(q, (dict, list)):
            for v in (q.values() if isinstance(q, dict) else q): yield from walk(v)
    for q in walk(json.load(open(f'{HERE}/routes/M.json'))):
        if 'sodium' in str(q.get('sys')): o += [(q['tag'], LineString([a[:2], b[:2]]), min(a[2], b[2])) for a, b in zip(q['pts'], q['pts'][1:]) if a[:2] != b[:2] and max(a[2], b[2]) < -20]
    return o
def strips(): from shapely.ops import unary_union; import halls; h = halls.HALL; return unary_union([l.buffer(.65) for _, l, _ in sodium()]).intersection(box(-h['hx'], h['y0'], h['hx'], h['y1']))
# S-144 as decided on 31 December: the pipes of a cell run along its outside and leave at one end; taken straight to the wall from there. A2 stays. B2 goes on as today from y -378
CELLRUN = [((25.05, -337.), (25.05, -351.5)), ((25.05, -351.5), (34., -351.5)), ((-25.05, -336.8), (-25.05, -350.2)), ((-25.05, -350.2), (-34., -350.2)), ((7.3, -369.05), (-8.5, -369.05)), ((-8.5, -369.05), (-8.5, -378.)), ((-8.5, -378.), (-34., -378.))]
NEW_R2 = NEW_R          # final, 31 December. B1 leaves at its aft end, 12.8 m from the door of R30, so R30 stays; the exact line of B1 is ours until the 3D model has it
def strips2():
    import halls; from shapely.geometry import LineString; from shapely.ops import unary_union; h = halls.HALL; a2 = [l for _, l, _ in sodium() if l.centroid.y > -322 and l.centroid.x > -6]; return unary_union([l.buffer(.65) for l in a2]+[LineString(l).buffer(.95) for l in CELLRUN]).intersection(box(-h['hx'], h['y0'], h['hx'], h['y1']))
def sodium_walks(D, tmp):
    """floor of the reactor hall: farthest place to a refuge or stair, any way and without passing under a sodium pipe; today and as proposed"""
    import halls; h = halls.HALL; z = h['z0']; g = Graph(D, (-49, 5, -460, -250), tmp, True); P = g.P; m = np.where((abs(P[:, 0]) < h['hx']-.4) & (P[:, 1] > h['y0']+.4) & (P[:, 1] < h['y1']-.4) & (abs(P[:, 2]-z) < 1.05))[0]; o = {}; S_ = strips()
    for n, new, S_, lost in (('today', None, S_, ()), ('proposed', NEW_R, S_, ('refuge 29',)), ('S-144', NEW_R2, strips2(), ('refuge 29',))):
        for w in ('any way', 'not under a pipe'):
            d = g.dist([], [((x-math.copysign(BOX[0]/2+.4, x), y, z), .6) for x, y in (new or {}).values()], [(S_, z)] if w[0] == 'n' else [], lost)[m]; ok = np.isfinite(d); k = m[ok][np.argmax(d[ok])]; o[f'{n}, {w}'] = dict(m=round(float(d[ok].max()), 1), at=[round(float(v), 1) for v in P[k]], over=round(float((d[ok] > 60).mean()), 3))
    return o
class Graph:
    def __init__(s, D, part, tmp, refuge=False):
        z0, z1, y0, y1 = part; pts, keys, ed, P = D; ok = np.where((P[:, 2] > z0) & (P[:, 2] < z1) & (P[:, 1] > y0) & (P[:, 1] < y1))[0]; K = {keys[i] for i in ok}; pickle.dump(([pts[i] for i in ok], [keys[i] for i in ok], [e for e in ed if e[0] in K and e[1] in K]), open(tmp, 'wb'))
        src = open(f'{SRC}/check_routes.py').read().split('src = np.array([i for *_, i in near])')[0].replace('import json, sys, json', 'import json, json').replace("else: print('not reached", "else: 0 and print('not reached"); v = dict(sys=type('S', (), dict(argv=['', SHIP, tmp], exit=None))); exec(compile(src, 'check_routes.py', 'exec'), v); os.remove(tmp)
        s.P, s.G, s.T, s.dj = v['P'], v['G'], v['T'], v['dijkstra']; s.st = [(g, i) for n, g, i in v['near'] if refuge or 'STAIRS' in n]
    def at(s, p): d, i = s.T.query(p); assert d < 1.3, (p, d); return i
    def dist(s, links=(), mouths=(), shut=(), drop=()):
        from scipy.sparse import coo_matrix; n = len(s.P); C = s.G.tocoo(); keep = np.ones(C.nnz, bool)
        for b, z in shut: k = contains_xy(b if hasattr(b, 'area') else box(*b), s.P[:, 0], s.P[:, 1]) & (abs(s.P[:, 2]-z) < 1.2); keep &= ~(k[C.row] | k[C.col])
        r, c, w = [C.row[keep]], [C.col[keep]], [C.data[keep]]
        for p, q in links: i, j = s.at(p), s.at(q); d = float(np.linalg.norm(np.subtract(p, q))); r.append([i, j]); c.append([j, i]); w.append([d, d])
        st = [i for g, i in s.st if g not in drop]; r.append(np.full(len(st), n)); c.append(st); w.append(np.full(len(st), 1e-6))
        for p, m in mouths: r.append([n]); c.append([s.at(p)]); w.append([m])
        return s.dj(coo_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), shape=(n+1, n+1)).tocsr(), indices=n)[:-1]
    def far(s, rooms, *a):
        D = s.dist(*a); o = {}
        for i in rooms:
            q = ROOM[i]; g = Polygon([(p[0], -p[2]) for p in q['footprint']]); m = np.where((abs(s.P[:, 2]-q['floor_y']) < .3) & contains_xy(g, s.P[:, 0], s.P[:, 1]) & np.isfinite(D))[0]; k = m[np.argmax(D[m])]; o[i] = [round(float(D[k]), 1), [round(float(v), 1) for v in s.P[k]]]
        return o
ROOM = {r['id']: r for r in json.load(open(f'{SHIP}/deck_plan.json'))['rooms']}
def key(): import arch_routes as RT; return RT.key()
def data(): return json.load(open(FILE))
if __name__ == '__main__':
    pts, keys, ed = pickle.load(open(sys.argv[1], 'rb')); D = pts, keys, ed, np.array(pts); G_ = {}; out = {}
    for n, part, rooms, links, mouths, shut, what in CASES:
        if part not in G_: G_ = {part: Graph(D, part, f'{sys.argv[1]}.wi')}
        g = G_[part]; a, b = g.far(rooms), g.far(rooms, links, mouths, shut); out[n] = dict(what=what, now=a, then=b); print(n, what); [print('  ', i, a[i][0], '->', b[i][0], b[i][1]) for i in rooms]
    sw = sodium_walks(D, f'{sys.argv[1]}.wi'); print(sw); json.dump(dict(key=key(), cases=out, sodium=sw), open(FILE, 'w'), indent=0)
