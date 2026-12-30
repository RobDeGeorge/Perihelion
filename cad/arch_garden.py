"""The garden on deck 23: read from source/build_garden.py, drawn on the deck plan, in the long section and on A-271, and its ways out."""
import ast, re, networkx as nx, arch_data as A, arch_plan as P, basis as B; from sheet import *; from arch_plan import adim, Tags, width
import halls
H = halls.GARDEN; SRC_ = os.path.join(HERE, '../source/build_garden.py'); LAWN, PATHC, WATERC, BEDC, RIDGEC = '#eef4e4', '#e6d8b8', '#b9dcee', '#d9c7a5', '#dfe9cf'
def _read():
    """runs only the plain data and the two height functions of the model script"""
    t = ast.parse(open(SRC_).read()); want = {'RIDGE', 'POND', 'HILL', 'NOTCH', 'RISERS', 'TOWERS', 'PATHS', 'gx0', 'bx', 'X', 'kx0', 'W0', 'wx0'}; ns = dict(math=math, halls=halls, H=H, lerp=lambda a, b, t: a+(b-a)*t, R=type('R', (), {'seed': staticmethod(lambda n: None)}))
    for n in t.body:
        nm = {e.id for q in getattr(n, 'targets', []) for e in ast.walk(q) if isinstance(e, ast.Name)} if isinstance(n, ast.Assign) else {n.name} if isinstance(n, ast.FunctionDef) and n.name in ('sm', 'raw') else set()
        if nm & (want | {'sm', 'raw'}):
            try: exec(compile(ast.Module([n], []), 'garden', 'exec'), ns)
            except NameError as e: assert not nm & (want-{'W0'}), (nm, e)
    s = open(SRC_).read(); m = re.search(r'for i in range\((\d+)\):\s*\n\s*for j, x in enumerate\(\((-[\d.]+), (-[\d.]+)\)\):\s*\n\s*y = ([\d.]+)\+([\d.]+)\*i;.*?w, d = ([\d.]+), ([\d.]+);', s); n, xa, xb, y0, dy, w, d = map(float, m.groups()); ns['BEDS'] = [box(x-w/2, y0+dy*i-d/2, x+w/2, y0+dy*i+d/2) for i in range(int(n)) for x in (xa, xb)]; return ns
D = _read(); X, YA, YB, C, RIDGE, POND = H['hx'], H['y0'], H['y1'], H['z1'], D['RIDGE'], D['POND']; ROOM = box(-X, YA, X, YB); TOW = [box(*t) for t in D['TOWERS']]
def smooth(pts, d=.7):
    p = [np.array(q, float) for q in pts]; out = []
    for i in range(len(p)-1):
        a, b, c, e = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]; n = max(1, round(math.dist(b, c)/d)); out += [tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)) for t in [k/n for k in range(n)]]
    return out+[tuple(p[-1])]
PATH = [LineString(smooth(p)).buffer(w/2, cap_style=2).intersection(ROOM) for p, w in D['PATHS']]; PATHU = unary_union(PATH).difference(unary_union(TOW))
gx = np.arange(-X, X+.01, .25); gy = np.arange(YA, YB+.01, .25); GZ = np.array([[D['raw'](x, y) for x in gx] for y in gy])
def ground(u, zg, p0, p1):
    """(structure, soil) of a cut through the garden. The pond basin hangs below the deck from p0 to p1; no basin when p0 is None"""
    u, zg = np.array(u, float), np.array(zg, float); b = A.BASIN; dk = box(u[0]-.8, -SLAB, u[-1]+.8, 0)
    if p0 is None: return dk, Polygon([(u[0], -.1), *zip(u, np.maximum(zg, -.1)), (u[-1], -.1)]).buffer(0)
    st = unary_union([dk, box(p0-b, low()-b, p1+b, 0)]).difference(box(p0, low(), p1, 1.)); top = np.where((u > p0) & (u < p1), zg, np.maximum(zg, -.1)); return st, Polygon([(u[0], -.1), *zip(u, top), (u[-1], -.1), (p1, -.1), (p1, low()), (p0, low()), (p0, -.1)]).buffer(0)
def _pond():
    import contourpy; q = [Polygon(l) for l in contourpy.contour_generator(gx, gy, GZ).lines(D['W0']) if len(l) > 3]; return max(q, key=lambda p: p.area)
WATER = _pond(); BAND = Point(D['bx'], D['by']).buffer(3.3); HOUSE = box(D['gx0'], D['gy0'], D['gx1'], D['gy1']); HENS = box(D['kx0'], D['ky0'], D['kx1'], D['ky1']); WHEAT = box(min(D['wx0'], D['wx1']), min(D['wy0'], D['wy1']), max(D['wx0'], D['wx1']), max(D['wy0'], D['wy1']))
low = lambda: float(GZ.min())
@__import__('functools').lru_cache(None)
def escape():
    """[(way out, metres in the garden from the worst place that uses it, metres in the corridor to a stair, stair, people, seconds to pass the door)], worst place, all = longest total. Garden: 0.5 m grid with 16 directions, at most 3% too long"""
    block = unary_union([WATER.buffer(.3), *TOW, *D['BEDS'], HOUSE.boundary.buffer(.2)]); pr = __import__('shapely').prepared.prep(block); st = .5; g = nx.Graph(); mv = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2)]; W = A.garden_ways(); N = {}
    bank = lambda x, y: abs(x) < H['mouth'] and abs(y-H['tunnel_y']) < 1.7              # above the tunnel
    for i, x in enumerate(np.arange(-X+.5, X-.4, st)):
        for j, y in enumerate(np.arange(YA+.5, YB-.4, st)):
            if not pr.intersects(Point(x, y)): N[i, j] = (x, y)
    ht = {k: D['raw'](*p) for k, p in N.items()}
    for (i, j), p in N.items():
        for a, b in mv:
            q = N.get((i+a, j+b))
            if q and abs(ht[i, j]-ht[i+a, j+b]) < .62*math.dist(p, q): g.add_edge((i, j), (i+a, j+b), weight=math.hypot(math.dist(p, q), ht[i, j]-ht[i+a, j+b]))
    w = A.Walk(0, [c for _, _, c in W]); S_ = dict(w.stair); dd, pp = nx.multi_source_dijkstra(w.g, set(S_)); out = {}
    for i, (nm, p, c) in enumerate(W):
        k = list(w.new)[i]; near = min((q for q in N if (abs(N[q][0]) > H['mouth'] if 'Tunnel' in nm else True) and q in g), key=lambda q: math.dist(N[q], p)); out[near] = (nm, dd[k], w.stair[pp[k][0]])
    d2, p2 = nx.multi_source_dijkstra(g, set(out)); far = {}; miss = [k for k in N if k not in d2]
    for k, v in d2.items():
        e = p2[k][0]; far[e] = max(far.get(e, (-1, None)), (v, N[k]), key=lambda q: q[0])
    rows = [(out[e][0], far[e][0], out[e][1], out[e][2], far[e][1]) for e in out]; return sorted(rows), len(miss)*st*st
def draw_garden(ax, clip, T=None, detail=True, tags=True):
    """on a plan: ax in sheet directions"""
    pl = DK[0].plate; clip = clip.difference(pl); cl = lambda g: T2(g.intersection(clip)); R_ = ROOM.difference(unary_union(TOW)); draw(ax, cl(R_), LAWN, INK, .3, 1.7); lv = [.5, 1., 1.5, 2., 2.5, 3., 3.5, 4., 4.5]; cs = __import__('contourpy').contour_generator(gx, gy, GZ)
    for v in lv:
        for l in cs.lines(v):
            l = LineString(l).simplify(.02).difference(unary_union(TOW)).intersection(clip)
            for q in getattr(l, 'geoms', [l]): q.is_empty or q.geom_type != 'LineString' or line(ax, [t2(p) for p in q.coords], '#8fae72', .13 if v % 1 else .25, 1.75)
    draw(ax, cl(PATHU), PATHC, '#b39f74', .1, 1.8); draw(ax, cl(WATER), WATERC, '#3d86ad', .2, 1.9); [draw(ax, cl(b), BEDC, '#8a744a', .1, 1.9) for b in D['BEDS']]; draw(ax, cl(HOUSE), '#e3f3f7', GLAZ, .2, 1.9); draw(ax, cl(BAND), '#efe3cf', '#8a744a', .13, 1.9); draw(ax, cl(HENS), 'none', '#8a744a', .13, 1.9, ls=(0, (4, 2))); draw(ax, cl(WHEAT), '#f1e4a8', '#b9a24a', .1, 1.9)
    [draw(ax, cl(t.boundary.buffer(.11)), P.BWALL['W2'], 'none', 0, 4) for t in TOW]
    for s in (-1, 1): draw(ax, cl(box(s*(H['mouth']+.2)-.3, H['tunnel_y']-1.2, s*(H['mouth']+.2)+.3, H['tunnel_y']+1.2)), 'w', '#c0392b', .2, 4)
def under_ridge(ax, d, clip, c='#7a5a12'):
    """the corridor and rooms below the ridge"""
    draw(ax, T2(d.hall.intersection(clip)), HALLC, 'none', 0, 2.5); [draw(ax, T2(g.intersection(clip).difference(unary_union(d.cut))), P.BWALL[k], 'none', 0, 4) for k, g in A.walls(0).items()]; [draw(ax, T2(q['poly']), 'w', '#c0392b', .15, 4.2) for q in d.doors if q['poly'] is not None and clip.contains(Point(q['p']))]
def sheet_(no, pdf):
    d = DK[0]; s = Sheet(no, 'Garden, deck 23', 250, f'Plan and two sections. {2*X:.0f} x {YB-YA:.1f} x {C:.0f} m', where=(0, ROOM)); X0, Y0 = 52, 150; ax = s.view(X0, Y0, (YB-YA+4)*4, (2*X+4)*4, YA-2, -X-2, 250); T = Tags(ax); draw_garden(ax, box(-X-2, YA-2, X+2, YB+2)); under_ridge(ax, d, box(-X-2, YA-2, X+2, YB+2)); s.t(X0, Y0+(2*X+4)*4+3, 'A  Plan, bow to the right, starboard below', 11, w='bold')
    for n, k, b in d.shaft:
        if k == 'stair' and ROOM.contains(b.centroid): draw(ax, T2(b), '#f3d9d0', INK, .25, 4.5); T.put(*t2(b.centroid.coords[0]), ['Stairs', A.STAIRS[n]], 6, bg=None, z=11)
    for r in d.rooms:
        if ROOM.contains(r.fp.centroid): draw(ax, T2(r.fp), 'w', INK, .2, 3); P.side_label(T, t2(r.c.coords[0]), [f'{r.id} {r.type}'], 6, reach=(9, 12, 16, 20, 25), clear=T2(d.plate))
    X_ = lambda x, y, l, fs=7: T.put(*t2((x, y)), l, fs, bg=LAWN, alpha=.8)
    X_(POND[0], POND[1], ['Pond', f'{WATER.area:.0f} m²']); X_(D['bx'], D['by'], ['Bandstand'], 6); X_((D['gx0']+D['gx1'])/2, 217.5, ['Green-', 'house'], 6); X_(-39.3, 206.6 if False else 232.6, ['Raised beds aft of here'], 6) if False else None; c = unary_union(D['BEDS']).centroid; X_(c.x, c.y, ['Raised beds'], 6); X_(*WHEAT.centroid.coords[0], ['Wheat'], 6); X_(*HENS.centroid.coords[0], ['Hens'], 6); X_(-24, 247.5, ['Orchard'], 6); X_(39.5, 257.5, ['Hill', f'+{GZ.max():.1f}'], 6); X_(33, 219, ['Park'], 8); X_(-3.6, 243, ['Ridge', f'+{RIDGE:.1f}'], 6)
    for i, (nm, p, q) in enumerate(A.garden_ways()): x, y = t2(p); T.used.append(Point(x, y).buffer(1.6)); ax.text(x+(1.6 if 'Aft' in nm else 0), y+(0 if 'Aft' in nm else (2.6 if p[0] < 0 else -2.6)), str(i+1), fontsize=8, weight='bold', ha='center', va='center', color='w', zorder=20, bbox=dict(boxstyle='circle,pad=.25', fc='#0f7a4a', ec='none'))
    import arch_routes as RT; RT.draw_safe(ax, T, ('garden',), fs=7); adim(ax, (YA, X), (YB, X), 5, 8, f'{YB-YA:.2f}'); adim(ax, (YA, -X), (YA, X), 9, 8, f'{2*X:.2f}'); ys, xl = POND[1], POND[0]
    for a, b, m in (((ys, -X-1.8), (ys, X+1.8), 'B'), ((YA-1.8, -xl), (YB+1.8, -xl), 'C')): ax.plot(*zip(a, b), c='#b0392b', lw=.8, ls=(0, (14, 4, 3, 4)), zorder=7)
    s.t(X0+(ys-YA+2)*4+2, Y0-4, 'B', 10, w='bold', c='#b0392b'); s.t(X0+(YB-YA+4)*4+1, Y0+(X+2-xl)*4, 'C', 10, w='bold', c='#b0392b', va='center')
    def sect(ax, u, zg, wat, sol):
        lo = -.3; p0, p1 = sol; [draw(ax, g, c_, INK, .15, z_) for g, c_, z_ in zip(ground(u, zg, p0, p1), ('#59656f', '#c9b394'), (2.9, 3))]; draw(ax, box(u[0]-.8, C, u[-1]+.8, C+.3), '#59656f', 'none', 0, 2); [draw(ax, box(a, lo, b, C+.3), P.BWALL['W2'], 'none', 0, 2) for a, b in ((u[0]-.3, u[0]), (u[-1], u[-1]+.3))]
        if wat: draw(ax, Polygon([(a, max(z, D['W0'])) for a, z in zip(u, zg) if z < D['W0']+.01]+[(a, z) for a, z in list(zip(u, zg))[::-1] if z < D['W0']+.01]).buffer(0), WATERC, '#3d86ad', .15, 3.5)
        line(ax, [(u[0], 0), (u[-1], 0)], SOFT, .1, 3.6, (0, (6, 4)))
    lo = low()-.7; K3 = 1000/300; bx = s.view(346, 440, (2*X+2)*K3, (C+2.2)*K3, -X-1, lo, 300); s.t(346, 440+(C+2.2)*K3+3, f'B  Cross section at y = {ys:.0f}, looking to the bow, 1:300', 11, w='bold'); sect(bx, gx, [D['raw'](x, ys) for x in gx], True, A.POND.bounds[0::2])
    draw(bx, box(-1.6, 0, 1.6, HALL_H+.4), P.BWALL['W2'], 'none', 0, 4); draw(bx, box(-1.3, 0, 1.3, HALL_H), HALLC, INK, .15, 4.1); t = TOW[1].bounds; draw(bx, box(t[0], RIDGE, t[2], C), '#f0ebe0', INK, .2, 2.5); label(bx, (t[0]+t[2])/2+0, 14, 'Stairs C', 2, rotation=90); label(bx, POND[0], 1.4, f'Pond, bottom {low():.1f}', 2); label(bx, -30, 2.2, 'Crops', 2.4); label(bx, 14.5, 3.4 if False else 5.2, 'Park', 2.4); leader(bx, (0, 1.5), (-9, 7), 'Main corridor', 1.9, ha='right'); adim(bx, (-X, 0), (-X, C), 0.01-4, 7, f'{C:.2f}') if False else adim(bx, (-X+6, 0), (-X+6, C), 1, 8, f'{C:.2f}'); adim(bx, (-6, 0), (-6, RIDGE), 1, 7, f'{RIDGE:.2f}')
    ex = s.view(346, 304, (YB-YA+2)*K3, (C+2.2)*K3, YA-1, lo, 300); s.t(346, 304+(C+2.2)*K3+3, f'C  Long section at x = {xl:.0f} to starboard, looking to port, 1:300', 11, w='bold'); draw(ex, box(YA, 0, YB, RIDGE), RIDGEC, INK, .15, 2.2);  sect(ex, gy, [D['raw'](xl, y) for y in gy], True, A.POND.bounds[1::2]); label(ex, YA+22, RIDGE-1.1, 'Ridge behind', 1.8); draw(ex, box(YA-.4, 0, YA+.1, HALL_H), 'w', '#c0392b', .3, 5); [draw(ex, box(q[1], RIDGE, q[3], C), '#f0ebe0', INK, .2, 2.5) for q in (t_.bounds for t_ in TOW)]; [label(ex, (q[1]+q[3])/2, 14, 'Stairs '+m, 2, rotation=90) for q, m in zip((t_.bounds for t_ in TOW), 'BC')]; label(ex, POND[1], 1.4, 'Pond', 2); leader(ex, (YA+.1, 1.8), (YA+8, 6.5), 'Door from the lift lobby', 1.9, ha='left')
    rows, miss = escape(); N = A.GARDEN['people']; R2 = [[i+1, nm, f'{a:.0f}', f'{b:.0f}', c, f'{a+b:.0f}'] for i, (nm, a, b, c, p) in enumerate(sorted(rows, key=lambda r: [w[0] for w in A.garden_ways()].index(r[0])))]; w = max(a+b for _, a, b, _, _ in rows); wi = max(a for _, a, *_ in rows)
    s.table(346, 270, [('No.', 11, 'c'), ('Way out', 52, 'l'), ('Longest walk inside, m', 46, 'r'), ('On to a stair, m', 38, 'r'), ('Stair', 30, 'l'), ('Total, m', 24, 'r')], R2, 7.4, head=f'Ways out for {N} people'); L_ = B.LANES; top = max([v[3] for v in L_.values()]+[B.LAYER['top'][1]]); door = B.DOOR_CLEAR if False else 1.6
    dk24 = DK[-4]; un = [r.id for r in dk24.rooms if r.fp.intersects(WATER.buffer(1.))]; hall24 = dk24.hall.intersects(WATER.buffer(1.))
    s.notes(['#The garden', f"A park with a pond to starboard, food crops to port, and the main corridor of deck 23 under the ridge between them. Floor area {ROOM.area:,.0f} m², without the stair towers {ROOM.area-sum(t.area for t in TOW):,.0f} m², volume about {round(ROOM.area*C, -3):,.0f} m³. It takes the height of decks 23 to 17.", 'Shape and planting are read from the 3D model. Height lines every 0.50 m.', '#Escape', f'{N} people, {N/4:.0f} for each way out. Four openings of {door:.2f} m clear. If one is blocked, three are left.', f'Longest walk to a way out {wi:.0f} m, to a stair {w:.0f} m, limit {B.WALK_MAX:.0f} m. '+('This meets the limit.' if w <= B.WALK_MAX else f'The walk to a stair is over the limit by {w-B.WALK_MAX:.0f} m. A fire door in each garden opening makes the corridor a separate fire compartment. Then the walk inside the garden counts.')+(f' {miss:.0f} m² have no way out in the model.' if miss > 1 else ''), 'The two tunnels end in the main corridor, and the two aft doors end in the lift lobby. So smoke in one corridor leaves two ways.', f"Two refuges for 8 people each stand inside, {' and '.join(f'R{k}' for k, _ in RT.refuges(('garden',)))}. To a stair or a refuge it is at most {RT.hall('gardenS', 'gardenP')['safe']:.0f} m, measured in the 3D model.", '#Open points', f'The ridge is {RIDGE:.2f} m above the floor. The services over the corridor reach {top:.2f}. '+(f'Only {RIDGE-top:.2f} m are left for the corridor roof, water proofing and soil.' if RIDGE > top else f'They come {top-RIDGE:.2f} m out of the ridge, and the roof of the corridor and the soil have no place at all.')+f' Trees and lawn need at least 0.60 m of soil. Either the ridge rises or the services go another way.', f'The pond reaches {-low():.2f} m below the floor, the deck is {SLAB:.2f} thick. '+(f'The basin hangs into deck 24, down to {low()-A.BASIN:.2f} with its structure. {", ".join(r.id for r in A.under_pond())} have a ceiling at {min(r.h for r in A.under_pond()):.2f} m there, see A-318.' if un or hall24 else 'Below it on deck 24 is no room, only hull space.')+f' Water in it: about {float(np.sum(np.clip(D["W0"]-GZ, 0, None))*.0625):.0f} m³. Load on the deck: structural.', 'Fire load of plants, smoke outlet at the top, sprinklers 28 m up: fire protection and mechanical.'], size=7.6, width=62)
    s.key([(LAWN, '#8fae72', None, 'Lawn and planting'), (PATHC, '#b39f74', None, 'Path'), (WATERC, '#3d86ad', None, 'Water'), (BEDC, '#8a744a', None, 'Raised bed'), (HALLC, INK, None, 'Corridor below the ridge'), ('#c9b394', INK, None, 'Soil in the section'), ('line', '#8fae72', '-', 'Height line, 0.50 m apart'), RT.KEYS()[-1]], 270); s.bar(36, 22, 250); s.save(pdf)
def jobs(): return [('A-271', sheet_, ('A-271',))]
