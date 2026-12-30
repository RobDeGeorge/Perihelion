"""The two drinking-water tanks (decks 19 to 22) and the two engine plants (decks 15 and 35): A-278 and A-279. Sizes come from source/halls.py; floors, galleries, walkways and machines are cut out of the collision model of each hall, so they are true to the 3D model."""
import re, functools, trimesh, arch_routes as RT, arch_data as A, arch_plan as P, basis as B, halls; from sheet import *; from arch_plan import adim, Tags; from shapely.ops import linemerge
SHIP = os.path.join(HERE, '../bevy_demo/assets/ships'); H, PL = halls.TANK, halls.PLANT; FLOORC, GALC, MACH, WATERC, DRYC, LOBC, WALKC = '#f3f1ea', '#e4e0d2', '#cfd6db', '#cfe6f2', '#f6efe0', '#e9e2cf', '#fdf3cf'
X0, XG, Y0, Y1, YG, F, C, G_, WZ, YD = (H[k] for k in ('x0', 'xg', 'y0', 'y1', 'yg', 'z0', 'z1', 'deck', 'water', 'way_y')); CUTS = [Y0, *H['cells'], Y1]; OUT = [(x, y) for y, x in H['outer']]
GAL = box(X0, Y0, XG, YG); TANK = Polygon([(X0, Y0), *OUT, (X0, Y1)]); WET = TANK.difference(box(0, 0, XG, YG)); CELLS = [WET.intersection(box(0, a, 200, b)) for a, b in zip(CUTS, CUTS[1:])]; TONS = [c.area*(WZ-F) for c in CELLS]; DRY = 1          # cell 2 to starboard is drained
HX, PA, PB, BX, BY = (PL[k] for k in ('hx', 'y0', 'y1', 'block_x', 'block_y')); HALL = box(-HX, PA, HX, PB); LOB = box(-BX, PA, BX, BY)
@functools.lru_cache(None)
def mesh(n):
    m = trimesh.load(f'{SHIP}/interior_{n}_collider.glb', force='mesh'); v = m.vertices; return trimesh.Trimesh(np.c_[v[:, 0], -v[:, 2], v[:, 1]], m.faces, process=False)
def level(n, z, tol=.06):
    """what a foot can stand on at one height"""
    m = mesh(n); t = m.triangles; N = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); up = N[:, 2] > .95*np.maximum(np.linalg.norm(N, axis=1), 1e-9); return unary_union([Polygon(q[:, :2]) for q in t[up] if abs(q[:, 2]-z).max() < tol])
def cut(n, axis, at):
    """[lines] of the collision model cut by a plane across x, y or z, in the two other axes"""
    s = trimesh.intersections.mesh_plane(mesh(n), np.eye(3)[axis], np.eye(3)[axis]*at); k = [i for i in range(3) if i != axis]; L = [LineString(np.round(q[:, k], 2)) for q in s if math.dist(*q) > .02]; g = linemerge(L); return list(getattr(g, 'geoms', [g]))
def flights(n):
    """open stairs: outline of the sloping faces a foot can walk up, with their lowest and highest point"""
    m = mesh(n); t = m.triangles; N = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); s = N[:, 2]/np.maximum(np.linalg.norm(N, axis=1), 1e-9); k = (s > .6) & (s < .95); q = [Polygon(a[:, :2]) for a in t[k]]; z = t[k][:, :, 2]; u = polys(unary_union([a.buffer(.01) for a in q])); return [(g, *(f(z[i].min() if f is min else z[i].max() for i, a in enumerate(q) if g.intersects(a.representative_point())) for f in (min, max))) for g in u if g.area > 3]
def climbs_(n, a, b):
    """the flights that go from one floor to the other"""
    return [f for f in flights(n) if f[1] < a+.1 and f[2] > b-.1]
def stair(ax, g, z=5): draw(ax, T2(g), 'w', INK, .15, z); x0, y0, x1, y1 = g.bounds; [line(ax, [t2((x0, y)), t2((x1, y))], INK, .1, z+.1) for y in np.arange(y0+.4, y1, .4)]
def loops(ax, L, tf, room, fc=MACH, z=4, biggest=250):
    """closed outlines filled, the rest as lines"""
    for l in L:
        p = Polygon(l) if l.is_ring and len(l.coords) > 3 else None
        if p is not None and p.is_valid and .05 < p.area < biggest: draw(ax, tf(p), fc, INK, .13, z)
        elif room.buffer(-.15).intersects(l): [line(ax, list(tf(q).coords), INK, .13, z+.05) for q in getattr(l.intersection(room.buffer(-.1)), 'geoms', [l.intersection(room.buffer(-.1))]) if q.geom_type == 'LineString' and not q.is_empty]
FR = halls.TANK_FRAMES; DHULL, DIN = halls.TANK_FRAME; GIRC, WALL_ = '#2b6cb0', .25; dep = halls.tank_girder; hull_x = lambda y: TANK.intersection(LineString([(X0, y), (200, y)])).bounds[2]; in_x = lambda y: XG+WALL_ if y < YG else X0          # steel of S-131 in the model: a girder on the floor, a frame on the hull and one on the inner wall at each y
GIRD = [y for y in FR if y != YG]; WINS = [float(v) for m in re.search(r'\nWIN_ = (.*)', open(os.path.join(HERE, '../source/build_water_tank.py')).read()).group(1).split(' for b in (')[1:] for v in m.split(')')[0].split(',')]; WINW = float(re.search(r'WIN_ = \[\(b\+\.7, b\+([\d.]+)', open(os.path.join(HERE, '../source/build_water_tank.py')).read()).group(1))-.7
def tank_plan(ax, T, up, port=False):
    draw(ax, T2(TANK.buffer(.5, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ax, T2(TANK), WATERC, INK, .3, 1.5); draw(ax, T2(GAL), FLOORC if not up else '#f8f7f3', INK, .3, 1.6)
    for i, c in enumerate(CELLS): draw(ax, T2(c), DRYC if i == DRY else WATERC, INK, .2, 1.6)
    if up: [draw(ax, T2(g), WALKC, INK, .2, 3) for g in polys(level('water_s', G_)) if g.area > 1]
    else: loops(ax, cut('water_s', 2, F+1.2), T2, TANK.buffer(-.1))
    for y in GIRD:
        if not up: line(ax, [t2((in_x(y), y)), t2((hull_x(y)-.05, y))], GIRC, .25, 4.5)
        else: line(ax, [t2((hull_x(y)-DHULL, y)), t2((hull_x(y), y))], GIRC, .35, 2.5)
        y < YG and not up and line(ax, [t2((XG-WALL_-DIN, y)), t2((XG-WALL_, y))], GIRC, .35, 4.5)
        y > YG and line(ax, [t2((X0, y)), t2((X0+DIN, y))], GIRC, .5, 4.6)
    for y in H['cells']: draw(ax, T2(LineString([(XG if y < YG-1 else X0, y), (90, y)]).intersection(TANK).buffer(.25, cap_style=2)), P.BWALL['W2'], 'none', 0, 2)
    draw(ax, T2(box(XG-.25, Y0, XG+.25, YG).intersection(TANK)), P.BWALL['W2'], 'none', 0, 2)
    for g, lo, hi in flights('water_s'): (hi > G_-.5 if up else lo < F+.5) and TANK.contains(g.centroid) and stair(ax, g)
    if not up: y, w = re.search(r'\nHY = ([\d.]+)', _w()), .85; y = float(y.group(1)); draw(ax, T2(box(XG-.3, y-w, XG+.3, y+w)), 'w', '#c0392b', .3, 6); T.put(*t2((XG+3., y)), ['Hatch into cell 2'], 6.5, 0, '#c0392b', DRYC); draw(ax, T2(box(X0-2, YD-RTD, X0, YD+RTD)), LOBC, INK, .2, 2)
    RT.draw_safe(ax, T, ('tank',), z=((G_-1, G_+1) if up else (F-1, F+1)), fs=7, clip=box(0, 0, 200, 500))
RTD = 1.05; _w = lambda: open(os.path.join(HERE, '../source/build_water_tank.py')).read()
def tank_sheet(no, pdf):
    sc = 400; k = 1000/sc; w, h = (Y1-Y0+8)*k, (90-X0+7)*k; s = Sheet(no, 'Water tanks', sc, f'Two tanks {Y1-Y0:.0f} m long, {OUT[-1][0]-X0:.0f} to {max(x for x, _ in OUT)-X0:.0f} m wide, {C-F:.0f} m high. Starboard drawn, port is a mirror image', where=[(F, TANK), (F, affinity.scale(TANK, -1, 1, origin=(0, 0)))]); x0 = 46
    for y0, m, up in ((426, f'A  Gallery and cells, plan at {F:+.0f}, bow to the right, starboard below', False), (292, f'B  Walkways over the water, plan at {G_:+.0f}', True)):
        ax = s.view(x0, y0, w, h, Y0-4, -90-3, sc); T = Tags(ax); s.t(x0, y0+h+5, m, 11, w='bold'); tank_plan(ax, T, up)
        for i, c in enumerate(CELLS): p = c.representative_point(); q = c.centroid; T.put(*t2((q.x+((9, 9, 11, 0)[i] if up else 3), q.y+(5 if up and i == 2 else 0))), [f'Cell {i+1}', *([f'{c.area:,.0f} m²', f'{TONS[i]:,.0f} t'+(' if full' if i == DRY else '')] if not up else ['drained' if i == DRY else f'water {WZ:+.1f}'])], 7.5, 0, INK, DRYC if i == DRY else WATERC)
        if up: T.put(*t2((51.8, 200)), ['Open to the gallery'], 6.5, 0, INK, None)
        else:
            T.put(*t2((51.6, 208)), ['Gallery'], 7, 0, INK, None); ys = [float(v) for v in re.search(r'# plant at the aft end.*?\n.*?enumerate\(\(([\d., ]+)\)\)', _w(), re.S).group(1).split(',')]; P.side_label(T, t2((52.3, ys[1])), ['Sand filters, 3'], 6.5, INK, reach=(12, 16, 20, 25), start=90); P.side_label(T, t2((56., ys[1]+1)), ['Pumps, 3'], 6.5, INK, reach=(14, 18, 22), start=270); None
        for a, b in zip(CUTS, CUTS[1:]): adim(ax, (a, -OUT[-1][0]+0-26), (b, -OUT[-1][0]-26), 0.01, 7) if not up else None
        adim(ax, (Y0, -X0), (Y1, -X0), 11, 7); adim(ax, (Y0, -OUT[0][0]), (Y0, -XG), 4, 7); adim(ax, (Y0, -XG), (Y0, -X0), 4, 7)
    # long section through the cells, cross section at the stairs
    k3 = k; xs = 66.; y3 = 208; lo, hi = F-3, C+3; bx = s.view(x0, y3, w, (hi-lo)*k3, Y0-4, lo, sc); s.t(x0, y3+(hi-lo)*k3+3, f'C  Long section at x = {xs:.0f}, through the cells, bow to the right', 11, w='bold'); shell = lambda a, g: (draw(a, g.buffer(.5, join_style=2), '#59656f', 'none', 0, 2), draw(a, g, 'w', INK, .2, 2.1)); shell(bx, box(Y0, F, Y1, C))
    for i, (a, b) in enumerate(zip(CUTS, CUTS[1:])): i != DRY and draw(bx, box(a, F, b, WZ), WATERC, '#3d86ad', .2, 2.5); label(bx, (a+b)/2, F+6.3, f'Cell {i+1}'+(', drained' if i == DRY else ''), 2.2)
    [draw(bx, box(y-.25, F, y+.25, G_), '#59656f', 'none', 0, 3) for y in H['cells']]; [(draw(bx, box(y-.25, F, y+.25, F+dep(y)), '#a9c6dd', GIRC, .13, 2.9), draw(bx, box(y-.3, C-.75, y+.3, C), '#a9c6dd', GIRC, .13, 2.9)) for y in GIRD]; [draw(bx, box(g.bounds[1], G_-.18, g.bounds[3], G_), '#59656f', INK, .1, 3.2) for g in polys(level('water_s', G_).intersection(box(xs-.02, 0, xs+.02, 500))) if g.bounds[3]-g.bounds[1] > .5]; adim(bx, (Y0+4, F), (Y0+4, C), 1, 7); adim(bx, (Y1-4, F), (Y1-4, WZ), 1, 7)
    k4 = 5.; yc = 229.; x4 = x0+w+18; y4 = 440; cx = s.view(x4, y4, (OUT[2][0]-X0+10)*k4, (hi-lo)*k4, X0-4, lo, 200); s.t(x4, y4+(hi-lo)*k4+3, f'D  Section at y = {yc:.0f}, looking to the bow, 1:200', 11, w='bold'); xw = WET.intersection(LineString([(0, yc), (200, yc)])).bounds[2]; shell(cx, box(X0, F, xw, C)); draw(cx, box(XG, F, xw, WZ), WATERC, '#3d86ad', .2, 2.5); draw(cx, box(XG-.25, F, XG+.25, G_), '#59656f', 'none', 0, 3); yf = next(y for y in GIRD if y > yc); [draw(cx, g_, '#a9c6dd', GIRC, .2, 2.8) for g_ in (box(XG+WALL_, F, xw, F+dep(yf)), box(xw-DHULL, F+dep(yf), xw, G_+1.2), box(XG-WALL_-DIN, F, XG-WALL_, G_-.68), box(X0, C-.75, xw, C))]; label(cx, 69, F+dep(yf)/2, f'Girder {dep(yf):.2f} deep, S-131', 2); adim(cx, (xw-DHULL, F+dep(yf)+3), (xw, F+dep(yf)+3), 1, 7); [draw(cx, box(g.bounds[0], G_-.18, g.bounds[2], G_), '#59656f', INK, .1, 3.2) for g in polys(level('water_s', G_).intersection(box(0, yc-.02, 200, yc+.02))) if g.bounds[2]-g.bounds[0] > .3]
    label(cx, 54.4, F+2.4, 'Gallery', 2.2); label(cx, (XG+xw)/2, F+6.2, f'Water in the port tank, {WZ-F:.1f} m deep.\nStarboard cell 2 is drained', 2.2); adim(cx, (X0+1.2, F), (X0+1.2, G_), 1, 7); adim(cx, (xw-3.4, F), (xw-3.4, C), 1, 7); adim(cx, (XG+2.2, F), (XG+2.2, F+dep(yf)), 1, 7); adim(cx, (X0, C), (XG, C), 2, 7); adim(cx, (XG, C), (xw, C), 2, 7)
    Lr = [('Gallery', [n for n in RT.data()['halls'] if n.startswith('water tank, gallery')]), ('Walkways', [n for n in RT.data()['halls'] if n.startswith('water tank, walk')]), ('Cell 2, drained', ['water tank, cell 2'])]; s.table(x4, 418, RT.COLS, RT.rows(Lr), 7, head='Ways out'); q = RT.hall(*sum((v for _, v in Lr), []))
    s.table(x4, 372, [('Cell', 22, 'l'), ('Length, m', 24, 'r'), ('Water area, m²', 32, 'r'), ('Volume, m³', 28, 'r'), ('Water, t', 26, 'r')], [[f'{i+1}', f'{b-a:.1f}', f'{c.area:,.0f}', f'{c.area*(WZ-F):,.0f}', f'{TONS[i]:,.0f}'] for i, (a, b, c) in enumerate(zip(CUTS, CUTS[1:], CELLS))]+[['Sum', f'{Y1-Y0:.1f}', f'{WET.area:,.0f}', f'{WET.area*(WZ-F):,.0f}', f'{sum(TONS):,.0f}']], 7.4, head='One tank, all cells full')
    f_ = [v for v in flights('water_s') if GAL.contains(v[0].centroid)]; fw = min(min(v[0].bounds[2]-v[0].bounds[0], 9) for v in f_)
    s.notes(['#Water tanks', f'Drinking water, one tank on each side between the garden and the hull. {len(CELLS)} cells each, water to {WZ:+.1f}. At 1.00 t/m³ a full tank holds {sum(TONS):,.0f} t. In the model starboard cell {DRY+1} is drained for cleaning, so that side holds {sum(TONS)-TONS[DRY]:,.0f} t.', f'A dry gallery {XG-X0:.0f} m wide runs along the inboard side at {F:+.0f}, with filters, pumps and windows. Walkways cross over the water at {G_:+.0f}. The numbers are net: girders, frames and plate are not taken off.', '#Structure', f'In the 3D model as on S-131: {len(GIRD)} girders stand on the tank floor, one every {FR[1]-FR[0]:.0f} m, {dep(FR[0]):.2f} m deep, and {dep((CUTS[2]+CUTS[3])/2):.2f} between y {CUTS[2]:.0f} and {CUTS[3]:.0f}. Frames at the same places are {DHULL:.2f} deep on the hull side and {DIN:.2f} on the inner wall.', f'The frames leave {XG-X0-WALL_-DIN:.2f} m of the gallery clear. {len(WINS)} windows {WINW:.1f} m wide stand between them. The hatch is at y {float(re.search(chr(10)+r"HY = ([0-9.]+)", _w()).group(1)):.0f}. Steps in cell 2 lead over the girders.', '#Way in', f'One door on each side at y {YD:.1f}, from the corridor of deck 22 and stairs A. {len(f_)} flights in the gallery go up to the walkways, {fw:.2f} m wide.', '#Ways out', f"One stair for each tank. {len(RT.refuges(('tank',)))//2} refuges on each side, one at the gallery and one at the walkways. Nobody is more than {q['safe']:.0f} m from safety, limit {B.WALK_MAX:.0f} m. To the stair alone it is up to {q['stair']:.0f} m.", RT.NOTE, '#Open', f"If the refuge at the walkways cannot be used, the next one is {q['lost']:.0f} m away. A window that breaks floods the gallery: {GAL.area:,.0f} m² of floor against {max(TONS):,.0f} t in the largest cell. Drain and doors against it: mechanical and structural."], size=7.8, width=62)
    s.key([(FLOORC, INK, None, f'Gallery at {F:+.0f}'), (WATERC, INK, None, 'Water'), (DRYC, INK, None, 'Cell drained, starboard only'), (WALKC, INK, None, f'Walkway at {G_:+.0f}'), (MACH, INK, None, 'Machine, window or steel in the cut'), ('line', GIRC, '-', 'Girder on the tank floor, or frame, S-131', .35), ('w', INK, None, 'Stairs'), ('w', '#c0392b', None, 'Hatch'), *RT.KEYS()], 276); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
_pl = lambda: open(os.path.join(HERE, '../source/build_engine_plant.py')).read()
def _pn(p): m = re.search(p, _pl()); assert m, p; return tuple(float(v) for v in m.groups())
def plant_sheet(no, pdf):
    s = Sheet(no, 'Engine plants', '300, 400', f'Upper plant at deck 15, {2*HX:.0f} x {PB-PA:.0f} x {PL["up"][1]-PL["up"][0]:.0f} m. Lower plant at deck 35, {PL["low"][1]-PL["low"][0]:.0f} m high', where=[(PL['up'][0], HALL), (PL['low'][0], HALL)]); gu, gl = _pn(r'G = F\+\(([\d.]+) if UP_ else ([\d.]+)\)')
    k2 = 1000/300; w, h = (PB-PA+7)*k2, (2*HX+8)*k2; SEC = {}
    for j, (kk, nm, n, z, hall) in enumerate((('up', 'Upper plant', 'plant_u', PL['up'], 'plant_u'), ('low', 'Lower plant', 'plant_l', PL['low'], 'plant_l'))):
        g_ = z[0]+(gu, gl)[j]; lv = level(n, g_, .1); fa = [f for f in flights(n) if HALL.contains(f[0].centroid)]; fl = climbs_(n, z[0], g_); pumps = [f[0].minimum_rotated_rectangle for f in fa if f[0].area > 60]; big = [Polygon(l) for l in cut(n, 2, g_+1.2) if l.is_ring and 40 < Polygon(l).area < 250]; dk = 15 if j == 0 else 35
        for i, (t, up) in enumerate(((f'floor {z[0]:+.0f}, deck {dk}', False), (f'gallery {g_:+.0f}', True))):
            x0 = 46+(w+7)*(2*j+i); y0 = 236; ax = s.view(x0, y0, w, h, PA-3.5, -HX-4, 300); T = Tags(ax); s.t(x0, y0+h+3, f'{"ABDE"[2*j+i]}  {("Upper", "Lower")[j]} engine plant, {t}', 9.5, w='bold'); draw(ax, T2(HALL.buffer(.5, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ax, T2(HALL), FLOORC if not up else '#f8f7f3', INK, .3, 1.5)
            loops(ax, cut(n, 2, g_+1.2 if up else z[0]+1.2), T2, HALL.buffer(-.2), z=2.5 if up else 4)
            draw(ax, T2(LOB.buffer(.01)), LOBC, INK, .2, 4.4)
            if up: draw(ax, T2(lv), GALC, INK, .2, 3)
            [draw(ax, T2(p), MACH if up else 'none', INK, .2, 2.4, ls='-' if up else (0, (4, 2))) for p in pumps+([] if up else big)]; [stair(ax, f[0], 5) for f in fl]; d = DK[z[0]] if z[0] in DK else None
            if d is not None and not up:
                for nn, kd, b in d.shaft: kd == 'stair' and LOB.intersects(b) and (draw(ax, T2(b), 'w', P.W3C, .5, 5), T.put(*t2(b.centroid.coords[0]), ['Stairs L'], 6.5, 90, INK, None, z=11))
            if d is not None and not up: [T.put(*t2((e['q']['p'][0], e['q']['p'][1]-(2.6 if e['q']['kind'] != 'stair' else -1.6))), [e['n']], 6, 0, '#8a2b1c', None, z=11) for e in A.doors(z[0]) if HALL.buffer(1).contains(Point(e['q']['p'])) and e['q']['kind'] != 'lift']
            RT.draw_safe(ax, T, (hall,), z=(z[0]-1, z[0]+1) if not up else (g_-1, g_+1), fs=6.5)
            if j == 0 and not up: T.put(*t2((0, -404.5)), ['Pump'], 7.5, 90, INK, 'w'); [T.put(*t2((q*23, -405)), [m], 6.5, 0, INK, 'w') for q, m in ((1, 'Oxidiser'), (-1, 'Fuel'))]; [P.side_label(T, t2((q*33, -415.8)), ['Preheaters'], 6.5, reach=(9, 12, 15, 19)) for q in (1, -1)]
            if j == 1 and not up: [T.put(*t2((q*17, -406)), ['Pump'], 7, 0, INK, 'w') for q in (1, -1)]; T.put(*t2((0, -403.5)), ['Bilge'], 7.5, 0, INK, 'w'); [P.side_label(T, t2((q*31.5, -415)), ['Flywheels'], 6.5, reach=(9, 12, 15, 19)) for q in (1, -1)]
            if up: T.put(*t2((0, -393.3)), ['Desk'], 6.5, 90, INK, None); T.put(*t2((10.5, -404)), ['Open to the', 'floor'], 6.5, 0, INK, None)
            adim(ax, (PA, -HX), (PB, -HX), -11, 7)
    k3 = 1000/400; y3 = 128; xx = 46
    for j, (nm, n, z) in enumerate((('Upper plant', 'plant_u', PL['up']), ('Lower plant', 'plant_l', PL['low']))):
        g_ = z[0]+(gu, gl)[j]; yc = -404.; hh = (z[1]-z[0]+4)*k3; ww = (2*HX+8)*k3; cx = s.view(46+j*(ww+12), y3+30, ww, hh, -HX-4, z[0]-2, 400); s.t(46+j*(ww+12), y3+30+hh+3, f'{"CF"[j]}  {nm}, section at y = {yc:.0f}, to the bow, 1:400', 9.5, w='bold'); R_ = box(-HX, z[0], HX, z[1]); draw(cx, R_.buffer(.5, join_style=2), '#59656f', 'none', 0, 2); draw(cx, R_, 'w', INK, .2, 2.1); loops(cx, cut(n, 1, yc), lambda g: g, R_, biggest=250)
        [draw(cx, box(g.bounds[0], g_-.16, g.bounds[2], g_), '#59656f', INK, .1, 4.5) for g in polys(level(n, g_, .1).intersection(box(-60, yc-.02, 60, yc+.02))) if g.bounds[2]-g.bounds[0] > .4]; adim(cx, (HX-8, z[0]), (HX-8, z[1]), 1, 7); adim(cx, (-HX+9, z[0]), (-HX+9, g_), 1, 7)
    L_ = [('Upper plant', ['upper engine plant']), ('Lower plant', ['lower engine plant'])]; q = RT.hall(*sum((v for _, v in L_), [])); s.table(46, 142, RT.COLS, RT.rows(L_), 7, head='Ways out')
    s.table(250, 142, [('Plant', 28, 'l'), ('Floor', 16, 'r'), ('Roof', 16, 'r'), ('Gallery', 18, 'r'), ('Floor area, m²', 30, 'r'), ('Gallery area, m²', 32, 'r'), ('Flights', 16, 'r')], [[m, f'{z[0]:+.0f}', f'{z[1]:+.0f}', f'{z[0]+g:+.0f}', f'{HALL.area-LOB.area:,.0f}', f'{level(n, z[0]+g, .1).intersection(HALL).area:,.0f}', len(climbs_(n, z[0], z[0]+g))] for m, n, z, g in (('Upper plant', 'plant_u', PL['up'], gu), ('Lower plant', 'plant_l', PL['low'], gl))], 7.4, head='Sizes')
    z_ = lambda k: [halls_ for halls_ in RT.refuges((k,))]
    s.notes(['#Engine plants', 'Pump rooms of the three small thrusters, above and below the engine halls. The upper plant serves one thruster, the lower plant two.', f'Both are {2*HX:.0f} x {PB-PA:.0f} m. A gallery runs along three walls, with the desk of the driver in the middle and one flight on each side.', '#Way in', f'Stairs L stand in the middle of the aft wall, with a door on each side of their lobby at y -420. There is no lift and no corridor: the plants can be reached only by stairs L.', '#Ways out', f"Both doors lead to the same stair. The red doors lead to the tunnel in the shield tank, A-295, and to the cistern, A-296: no way out. {len(z_('plant_u'))} refuges open off each gallery, {(gu):.0f} and {(gl):.0f} m above the floor. Nobody is more than {q['safe']:.0f} m from safety, limit {B.WALK_MAX:.0f} m.", f"To the stair alone it is up to {q['stair']:.0f} m, from the desk. If stairs L are lost, the refuges are up to {q['lost']:.0f} m away.", RT.NOTE, '#Open', 'Large parts of the pumps can come in only through the hull or the roof: the route for a spare pump is not shown anywhere.', 'Tanks for oxidiser and fuel stand in one room, with the only stair between them. Fire and explosion: fire protection.', 'The basis has no number of people, heat or noise for these halls.'], size=7.8, width=62)
    s.key([(FLOORC, INK, None, 'Hall floor'), (GALC, INK, None, 'Gallery'), (MACH, INK, None, 'Machine in the cut, 1.20 above the floor'), ('none', INK, None, 'Dashed: pump or tank above the cut'), (LOBC, INK, None, 'Lobby of stairs L'), ('w', INK, None, 'Stairs, open flight'), ('line', '#c0392b', '-', 'Door that leads farther in, A-617', 1.5), *RT.KEYS()], 270); s.bar(36, 22, 300); s.bow(200, 24); s.save(pdf)
def draw_deck(ax, z, clip, T=None, fs=7):
    """on the plans of decks 15, 22 and 30"""
    draw_halls(ax, z, clip, T, fs)
    if z == F and clip.intersects(TANK):
        for q in (1, -1):
            m = lambda g: g if q > 0 else affinity.scale(g, -1, 1, origin=(0, 0)); draw(ax, T2(m(TANK.buffer(.3, join_style=2))), P.BWALL['W2'], 'none', 0, 1.4); [draw(ax, T2(m(c)), DRYC if i == DRY and q > 0 else WATERC, INK, .2, 1.6) for i, c in enumerate(CELLS)]; draw(ax, T2(m(GAL)), FLOORC, INK, .2, 1.6)
            if T is not None: [T.put(*t2(m(c).centroid.coords[0]), [f'Cell {i+1}'], fs, 0, INK, None) for i, c in enumerate(CELLS)]; T.put(*t2((q*54, 188)), ['Water tank', 'gallery'], fs-1 if fs > 6.5 else fs, 0, INK, None)
    for k, n, t in (('up', 'plant_u', 'Upper'), ('low', 'plant_l', 'Lower')):
        if z == PL[k][0] and clip.intersects(HALL):
            draw(ax, T2(HALL.buffer(.3, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ax, T2(LOB.buffer(.3).intersection(HALL.buffer(.3))), '#f6f3ee', 'none', 0, 1.1); draw(ax, T2(HALL.difference(LOB)), FLOORC, INK, .3, 1.35); loops(ax, cut(n, 2, z+1.2), T2, HALL.difference(LOB.buffer(.3)).buffer(-.2), z=1.6); T is not None and T.put(*t2((0, PB-4)), [f'{t} engine plant', f'{HALL.area-LOB.area:,.0f} m², roof {PL[k][1]:+.0f}'], fs, 90, INK, 'w')
SE = halls.SENSOR; SENS = [Polygon([(k*SE['xi'][0], SE['y0']), (k*SE['xo'][0], SE['y0']), (k*SE['xo'][1], SE['y1']), (k*SE['xi'][1], SE['y1'])]) for k in (1, -1)]
def shown(z):
    """what the plan of a deck has to show beside its own floor"""
    import arch_halls as HL, arch_fab as FB; return [TANK, affinity.scale(TANK, -1, 1, origin=(0, 0)), FB.HALL, HL.HOLD] if z == F else [HALL] if z == PL['up'][0] else HL.ENG if z == HL.EF else SENS if z == SE['z0'] else []
def draw_halls(ax, z, clip, T=None, fs=7):
    """floors of the fabrication hall and the cargo hold on deck 22, of the engine halls on deck 30"""
    import arch_halls as HL, arch_fab as FB, arch_garden as Q, arch_veh as VE; big = box(-200, -600, 200, 600)
    if z == F and clip.contains(FB.HALL.centroid):
        for g in (FB.HALL, HL.HOLD): draw(ax, T2(g.buffer(.3, join_style=2)), P.BWALL['W2'], 'none', 0, 1.2); draw(ax, T2(g), FLOORC, INK, .3, 1.35)
        FB.pits(ax); FB.flight(ax, FB.KSTR); [draw(ax, T2(g), HL.WELLC, INK, .2, 1.7) for g in HL.PITS+HL.STREET+HL.RAMP]; [HL._flight(ax, g, big) for g in HL.UP+HL.DOWN]; [HL._ramp(ax, q, big) for q in (-1, 1)]; VE.shaft(ax, VE.SHAFT, 2.5); draw(ax, T2(Q.ROOM.difference(DK[z].plate)), '#eef3e8', '#8fae72', .3, 1.2)
        if T is not None: [T.put(*t2(p), l, fs, a, INK, None) for p, l, a in (((-26, 172), ['Fabrication hall', f'floor {FB.F:+.0f}'], 90), ((0, 288), ['Main cargo hold', f'floor {HL.F:+.0f}'], 0), ((-24, 236), ['Garden, open', 'from deck 23 up'], 0), ((24, 236), ['Garden, open', 'from deck 23 up'], 0))]; [T.put(*t2((q*24, y)), ['Well'], fs, 0, INK, None) for q in (1, -1) for y in ((HL.A0+HL.S0)/2, (HL.S1+HL.B1)/2)]
    if z == SE['z0']:
        for g, m in zip(SENS, ('starboard', 'port')): draw(ax, T2(g.buffer(.3, join_style=2)), P.BWALL['W2'], 'none', 0, 1.2); draw(ax, T2(g), FLOORC, INK, .3, 1.35); T is not None and T.put(*t2((g.centroid.x, g.centroid.y+8)), [f'Sensor bay {m}', f'floor {z:+.0f}'], fs, 0, INK, None)
    if z == HL.EF and clip.intersects(HL.ENG[0]):
        for g in HL.ENG: draw(ax, T2(g.buffer(.3, join_style=2)), P.BWALL['W2'], 'none', 0, 1.2); draw(ax, T2(g), FLOORC, INK, .3, 1.35)
        [draw(ax, T2(g), '#f3e0dc', INK, .15, 1.6) for g in HL.THR]; [draw(ax, T2(g), 'w', INK, .13, 2) for g in HL.STR]
        if T is not None: [T.put(*t2((q*62, -398)), [f'Engine hall {1 if q > 0 else 2}', f'floor {HL.EF:+.0f}'], fs, 0, INK, None) for q in (1, -1)]; [T.put(*t2((q*HL.AX, -415)), ['Thruster'], fs, 0, INK, None) for q in (1, -1)]
def points(): q = RT.hall('upper engine plant', 'lower engine plant'); return [('Engine plants: stairs L are the only way in and out', f"No lift, no corridor. If the stairs are lost, people stay in a refuge. Fuel and oxidiser tanks of the upper plant stand in the same room as its only stair. The route for a spare pump is not shown", 'Lead, fire, mechanical'), ('Water tanks: a broken window floods the gallery', f'Up to {max(TONS):,.0f} t in the largest cell, {GAL.area:,.0f} m² of gallery floor, one stair. Drains, doors against water and an alarm are not designed', 'Lead, mechanical')]
def jobs(): return [('A-278', tank_sheet, ('A-278',)), ('A-279', plant_sheet, ('A-279',))]
