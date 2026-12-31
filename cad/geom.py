"""One source for the drawings, the DXF files and the STEP model: reads the plan the game models are built from.
2D here is ship space in metres: x starboard, y towards the bow, z up. usage: import geom; geom.load(<dir with deck_plan.json etc.>)"""
import json, math, functools, numpy as np, trimesh
from shapely.geometry import Polygon, LineString, LinearRing, Point, MultiPolygon, box, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
PITCH = 4.; ROOM_H = 3.4; HALL_H = 2.6; DOOR_H = 2.15; SILL, HEAD, WINW = 1.25, 2.6, .9; SLAB = .3; SKIN = .6
LOB, AFT, HGR = 200.1, -269.3, 182.5
def _cores():
    """CORES of source/corridors.py: every stair and lift with the floors it serves. Read as text, because that file needs the modules of the modeller"""
    import ast, os; v = {}
    for n in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source/corridors.py')).read()).body:
        if isinstance(n, ast.Assign):
            try: exec(compile(ast.Module([n], []), 'corridors.py', 'exec'), v)
            except Exception: continue
            if 'CORES' in v: return v['CORES']
    raise SystemExit('CORES not found in source/corridors.py')
CORES = _cores(); TURN = {n for n, c in CORES.items() if c.get('turn')}; CORES = {n: (c['stair'], c['lifts'], c['y'], c['stops']) for n, c in CORES.items()}          # TURN: its door faces aft
def shafts():
    for n, (sx, lifts, y, st) in CORES.items():
        y -= .3; yield n, 'stair', box(sx-1.3, y+.6, sx+1.3, y+5.15) if n in TURN else box(sx-1.3, y-4.55, sx+1.3, y), min(st), max(st), st
        for k, x in enumerate(lifts): yield n, f'lift {k+1}', box(x-1.1, y-2.2, x+1.1, y), min(st), max(st), st
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
class Room: pass
class Deck: pass
def load(src):
    global D, L, RJ, DECKS, SRC; SRC = src; rd = lambda f: json.load(open(f'{src}/{f}')); D, L, RJ = rd('deck_plan.json'), rd('layout.json'), rd('rooms.json'); at = {r['id']: r for r in RJ['rooms']}; DECKS = {}
    def dk(z):
        if z not in DECKS: d = DECKS[z] = Deck(); d.z = z; d.no = round((92-z)/4); d.rooms = []; d.halls = []; d.doors = []; d.paths = []; d.ducts = []
        return DECKS[z]
    for r in D['rooms']:
        q = Room(); q.id, q.type, q.area, q.h, q.side = r['id'], r['type'], r['area'], r['height'], r['side']; q.fp = Polygon([(p[0], -p[2]) for p in r['footprint']]); q.wins = [(p[0], -p[2]) for p in r['windows']] if q.area != 'Bridge' else []; q.at = at.get(q.id); q.deck = dk(r['floor_y'])
        q.shaped = bool(r.get('shaped')); q.c = q.fp.centroid if q.fp.buffer(-.8).contains(q.fp.centroid) else q.fp.buffer(-min(1., .4*math.sqrt(q.fp.area)/2)).representative_point() if not q.fp.buffer(-min(1., .4*math.sqrt(q.fp.area)/2)).is_empty else q.fp.representative_point()
        c = [np.array(p) for p in list(q.fp.exterior.coords)[:4]]; q.edges = [(np.array(a), np.array(b)) for a, b in zip(q.fp.exterior.coords, list(q.fp.exterior.coords)[1:])]
        if r.get('cut'):                                     # stairs that stand inside the outline of the room: not its floor; edges stay those of the full outline
            q.full = q.fp; q.fp = max(polys(q.fp.difference(unary_union([box(*k) for k in r['cut']]))), key=lambda g: g.area); q.c = q.c if q.fp.buffer(-.5).contains(q.c) else q.fp.buffer(-1.).representative_point()
        if q.shaped:                                         # its first wall is the one to the corridor; `out` points away from the corridor
            q.along = (c[1]-c[0])/np.linalg.norm(c[1]-c[0]); n = np.array((-q.along[1], q.along[0])); m = (c[0]+c[1])/2; q.out = n if q.fp.distance(Point(m+n*.05)) < 1e-6 else -n; q.deck.rooms.append(q); q.door = None; continue
        q.out = (c[0]-c[3])/np.linalg.norm(c[0]-c[3]); q.along = (c[1]-c[0])/np.linalg.norm(c[1]-c[0]); q.deck.rooms.append(q); q.door = None
    for d in L:
        k = dk(d['floor'])
        for p, w, c in d['paths']: k.paths.append((p, w, c)); k.halls.append((LinearRing(p) if c else LineString(p)).buffer(w/2, cap_style=2, join_style=2))
        k.ducts += [Polygon(g) for g in d.get('shafts', [])]
        for q in d['doors']: k.doors.append(dict(q, section=d['section']))
    for d in DECKS.values():
        by = {r.id: r for r in d.rooms}; d.hall = unary_union(d.halls) if d.halls else Polygon(); d.shaft = [(n, k, b) for n, k, b, a, e, st in shafts() if a-.1 <= d.z <= e+.1]; d.stops = {n for n, k, b, a, e, st in shafts() if d.z in st}; d.cut = []; d.glaz = []; d.holes = []
        for q in d.doors:
            p = np.array(q['p']); w = q['w']
            if q['kind'] == 'room': r = by[q['room']]; n = np.array(q['n']) if 'n' in q else r.out; dep = q['depth']+.06; r.door = r.door if q.get('second') else (p, w)
            elif q['kind'] in ('stair', 'lift'): n = np.array((0, 1. if q['kind'] == 'stair' and any(abs(p[0]-CORES[c][0]) < 1.5 and abs(p[1]-CORES[c][2]) < 1.5 for c in TURN) else -1.)); dep = .36
            else: n = None
            if q['kind'] == 'open': g = box(p[0]-1.0, p[1]-w/2, p[0]+1.0, p[1]+w/2) if 'CARGO BAY' in q.get('label', '') else box(p[0]-w/2, p[1]-1.0, p[0]+w/2, p[1]+1.0); d.cut.append(g); d.holes.append((g, 0, 2.4))
            if n is None: q['poly'] = None; continue
            if q['kind'] == 'room' and r.type == 'Bridge': n = np.array((0, 1.)); dep = .66
            t = np.array((-n[1], n[0])); a = p-n*.04; b = p+n*dep; q['poly'] = Polygon([a-t*w/2, a+t*w/2, b+t*w/2, b-t*w/2]); q['n'] = n; q['t'] = t; q['dep'] = dep; d.cut.append(q['poly']); d.holes.append((q['poly'], 0, DOOR_H))
        for r in d.rooms:
            f = np.array(r.fp.exterior.coords[0])
            if r.shaped:
                for w in r.wins:
                    a, b = min(r.edges, key=lambda e: LineString(e).distance(Point(w))+(0 if abs(np.dot(np.subtract(w, (e[0]+e[1])/2), (e[1]-e[0])/np.linalg.norm(e[1]-e[0]))) < np.linalg.norm(e[1]-e[0])/2 else 9)); t = (b-a)/np.linalg.norm(b-a); o = np.array((-t[1], t[0])); o = o if np.dot(np.array(w)-a, o) > 0 else -o; m = np.array(w)-o*np.dot(np.array(w)-a, o); d.glaz.append(Polygon([m-t*WINW/2-o*.05, m+t*WINW/2-o*.05, m+t*WINW/2+o*(SKIN+.02), m-t*WINW/2+o*(SKIN+.02)]))
                continue
            for w in r.wins: w = np.array(w); k = (f-w).dot(r.out); m = w+r.out*k; d.glaz.append(Polygon([m-r.along*WINW/2-r.out*.05, m+r.along*WINW/2-r.out*.05, m+r.along*WINW/2+r.out*(SKIN+.02), m-r.along*WINW/2+r.out*(SKIN+.02)]))
        d.holes += [(g, SILL, HEAD) for g in d.glaz]; d.bay_walls = Polygon()
        for sx in (1, -1):                                       # openings in the hangar island and bay ends, as in source/build_hangar.py
            X = lambda a, b: box(min(sx*a, sx*b), 0, max(sx*a, sx*b), 1).bounds
            def hole(x0, x1, y0, y1, z0, z1, glass=False): a, _, b, _ = X(x0, x1); g = box(a, y0, b, y1); d.holes.append((g, z0, z1)); (d.glaz if glass else d.cut).append(g)
            if d.z == -60:
                hole(7.4, 8.1, 199.2, 200.8, 0, 2.4); hole(7.4, 8.1, 212, 222, 0, 6); hole(7.4, 8.1, 230, 236, 0, 4.2); hole(7.4, 8.1, 190.2, 197.2, 1, 2.6, True); hole(7.4, 8.1, 202.8, 209.8, 1, 2.6, True)
                for y0, y1, a0, a1 in ((185.5, 186., 29, 38), (248., 248.5, 23, 32)): a, _, b, _ = X(8, 41.6-(y0-186)*.1); d.bay_walls = unary_union([d.bay_walls, box(a, y0, b, y1)]); hole(a0, a1, y0-.05, y1+.05, 0, 6)
            if d.z == -52: hole(7.4, 8.1, 205.2, 206.8, 0, 2.4); hole(7.4, 8.1, 208.5, 229.5, .95, 2.9, True)
        sp = [r.fp for r in d.rooms if r.area != 'Hangar' or r.h < 7]+[d.hall]+[b for _, _, b in d.shaft]; d.space = unary_union(sp)
        ex = [Polygon([*(np.array(r.fp.exterior.coords[i])+(0 if i in (2, 3) else 1)*r.out*(SKIN-.3) for i in range(4))]) for r in d.rooms if r.area not in ('Hangar', 'Bridge') and r.side != 'core' and not r.shaped]+[r.fp.buffer(SKIN-.3, join_style=2) for r in d.rooms if r.side == 'corner']
        d.plate = unary_union([unary_union([d.space, *ex]).buffer(.9, join_style=2).buffer(-.6, join_style=2)]).simplify(.002); d.wall = unary_union([d.plate, d.bay_walls]).difference(unary_union([d.space, *[r.fp.buffer(-.01) for r in d.rooms if r.area == 'Hangar']])); d.wall = unary_union([p for p in polys(d.wall) if p.area > .02])
        d.duct = unary_union(d.ducts).difference(d.plate).buffer(-.05).buffer(.05) if d.ducts else Polygon()
        d.wall_cut = d.wall.difference(unary_union(d.cut+d.glaz))
    return DECKS

@functools.lru_cache(None)
def furniture(kind):
    """outlines of everything solid in a room, from its collision model: [(polygon, bottom, top)] in room space"""
    f = RJ['templates'].get(kind) if kind != 'Bridge' else dict(collider='room_bridge_collider.glb')
    if not f: return []
    s = trimesh.load(f"{SRC}/{f['collider']}", process=False); out = []
    for n in s.graph.nodes_geometry:
        m, g = s.graph[n]; q = s.geometry[g].copy(); q.apply_transform(m); q = trimesh.Trimesh(q.vertices, q.faces, process=False); q.visual = trimesh.visual.ColorVisuals(); q.merge_vertices(merge_norm=True, merge_tex=True)
        for c in trimesh.graph.connected_components(q.face_adjacency, nodes=np.arange(len(q.faces)), min_len=1):
            v = q.vertices[np.unique(q.faces[c])]; z0, z1 = v[:, 1].min(), v[:, 1].max(); h = MultiPoint(np.c_[v[:, 0], -v[:, 2]]).convex_hull
            if h.geom_type == 'Polygon' and h.area > .015: out.append((h, z0, z1))
    return out
def fit(r, g): a = r.at; return affinity.translate(affinity.rotate(g, math.degrees(a['yaw']), origin=(0, 0)), a['at'][0], -a['at'][2])
def items(r):
    """(partitions, furniture) of one placed room, in ship space"""
    if not r.at: return [], []
    W, F = [], []; lim = r.fp.buffer(.02)
    for g, z0, z1 in furniture(r.at['type']):
        if z0 > 1.6 or z1 < .12: continue
        b = g.minimum_rotated_rectangle.exterior.coords; sd = sorted((math.dist(b[0], b[1]), math.dist(b[1], b[2]))); thin = sd[0] < .32 and z1 > 2.0 and z0 < .5
        if g.area > 40 or (z1-z0 < .2 and g.area > 4): continue
        p = fit(r, g).intersection(lim)
        if p.is_empty or p.area < .01: continue
        (W if thin else F).append(p)
    return W, F

@functools.lru_cache(None)
def shell():
    s = trimesh.load(f'{SRC}/perihelion_lod0.glb', process=False); T, N = [], []
    for n in s.graph.nodes_geometry:
        if 'Dressing' in n: continue
        m, g = s.graph[n]; q = s.geometry[g]; v = trimesh.transform_points(q.vertices, m)[q.faces]; T.append(v); N += [n]*len(v)
    T = np.concatenate(T); return np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1), np.array(N)
def cut(axis, c):
    """segments where the shell crosses the plane axis = c; returns the other two axes in order"""
    T, _ = shell(); d = T[..., axis]-c; k = (d.min(1) < 0) & (d.max(1) > 0); t, d = T[k], d[k]; P, C = [], []
    for a, b in ((0, 1), (1, 2), (2, 0)): C.append((d[:, a] < 0) != (d[:, b] < 0)); f = (d[:, a]/(d[:, a]-d[:, b]+1e-12))[:, None]; P.append(t[:, a]+(t[:, b]-t[:, a])*f)
    P, C = np.stack(P, 1), np.stack(C, 1); ok = C.sum(1) == 2; o = [i for i in range(3) if i != axis]; return P[ok][C[ok]].reshape(-1, 2, 3)[..., o]
def outline(sg, gap=.45, small=12):
    """outer edge of the hull at a cut: joins gaps under 2 x gap, fills everything inside"""
    g = unary_union([LineString(s).buffer(gap, quad_segs=2, cap_style=3) for s in sg if np.abs(s[0]-s[1]).max() > 1e-3]); return unary_union([q for p in polys(g) for q in polys(Polygon(p.exterior).buffer(-gap, quad_segs=2)) if q.area > small]).simplify(.02)
@functools.lru_cache(None)
def hull(z):
    sg = cut(2, z+1.7); g = outline(sg)
    g = unary_union([g, *[q for q in polys(outline(sg, gap=.8).difference(g.buffer(.2, join_style=2))) if q.area > 1000]]).buffer(.21, join_style=2).buffer(-.21, join_style=2) if any(q.area > 1000 for q in polys(outline(sg, gap=.8).difference(g.buffer(.2, join_style=2)))) else g          # a seam between two hull plates of up to 1.6 m must not open the outline of a whole part
    if z < -40:                                          # the hangar block is open at the sides, so close it across the bay mouths
        k = sg[(np.abs(sg[..., 0]) < 54).all(1) & (sg[..., 1] > 170).all(1) & (sg[..., 1] < 264).all(1)]; g = unary_union([g, MultiPoint(k.reshape(-1, 2)).convex_hull]) if len(k) else g
    return g
ZONES = [  # name, colour, proposed use
 ('Nacelles', '#b9a3c9', 'Drive halls, reached on foot down through the aft pylons.'), ('Engine rooms', '#d98c7a', 'Main engines, pumps and heat exchangers behind the four thrusters.'), ('Reactor hall', '#e6b36a', 'Reactors, turbines and shielding below the reactor housing.'), ('Propellant tanks', '#e3cf72', 'Three hydrogen tanks a side in halls with walkways, and two oxygen rooms between them.'),
 ('Cargo spine', '#a9c08f', 'Containers outboard, pipes and cables round the walkway.'), ('Bow prongs', '#9fb8c8', 'Sensor arrays, docking gear and collision space.'), ('Cargo holds', '#c9b089', 'Ship stores and heavy cargo, lifted from the hangar.'), ('Water and air plant', '#86bfc0', 'Drinking water, air plant and food stores. The water also shields the crew.'),
 ('Keel tanks', '#a7a7b8', 'Ballast, waste water and reserve fuel.'), ('Tower, what is left', '#d6a9b8', 'Duct shafts between the inner rooms, and the space outside the ring of cabins.'), ('Reactor housing core', '#e0a08c', 'Shielded plant and second stairs inside the ring of rooms.')]
def zone_boxes(z):
    big = 600; up = box(-big, -big, big, big); R = []; rest = up
    def take(n, b): nonlocal rest; R.append((n, b.intersection(rest))); rest = rest.difference(b)
    take(0, unary_union([box(103, -big, big, -15), box(-big, -big, -103, -15)]))
    if z >= 66: take(10, box(-big, -big, big, -186))
    take(1, box(-big, -big, big, -405)); take(2, box(-big, -405, big, -300)); take(3, box(-big, -300, big, -186)); take(4, box(-big, -186, big, 148)); take(5, box(-big, 392, big, big)); take(9 if z >= 38 else 7 if z >= 14 else 6 if z >= -10 else 8, up); return R
