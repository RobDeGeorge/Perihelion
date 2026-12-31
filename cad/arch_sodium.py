"""The four generator rooms on deck 6 that hold liquid sodium and are flooded with argon (sets E, M and F, sheet F-228), and the two stores beside them with the argon bottles: doors, sills, signs, ways out, bottle places (A-508), and a check of the routes of the other sets for water in and over the four rooms. Proposals are magenta."""
import csv, re, heapq, numpy as np, arch_data as A, arch_plan as P, arch_gen as GE, arch_holes as HO, basis as B; from sheet import *; from arch_plan import adim, Tags
from collections import Counter
Z, PROP, RED, MACH, AR = 68, '#b0189a', '#c0392b', '#f3c9c0', '#cfd8f2'; ROOMS = [r for r, _ in GE.ROOMS]; STORE = {'06RP04': '06RP06', '06RP07': '06RP06', '06RS04': '06RS06', '06RS07': '06RS06'}; STORES = ['06RP06', '06RS06']; TIGHT = ROOMS+STORES
MAIN, SPARE, BD, BH, BKG, ARKG, YM, HORN = 41, 41, .27, 1.95, 133., 38., -318., 30.          # argon bottles in a store, their size and weight, middle of the row, s from horn to argon: from set F
SILL, LEAF, CW, LIMIT, SPEED = .10, .08, 1.10, 15., 1.2                                     # sill, thickness of the leaf, clear width, longest walk in the room asked by the coordinator, m/s
FLOOR = 15.                                                                                 # kPa that set S takes for the floor of the two stores
PITCH, NRACK, AISLE, RHO = .30, 23, .80, 1.66                                                # bottles in a rack: pitch, places in a row, aisle; kg/m³ of argon at 20 degrees
ROOM = lambda i: next(r for r in DK[Z].rooms if r.id == i); DOOR = lambda i: next(e for e in A.doors(Z) if e['room'] is not None and e['room'].id == i)
@functools.lru_cache(None)
def frame(i): return GE.frame(i)
quad = GE.quad
def along(i, p): f = frame(i); return float(np.dot(np.subtract(p, f[0]), f[1]))
@functools.lru_cache(None)
def second(i):
    """second door, proposed: at the end of the room where the machine stands, (middle along the wall, outline in the wall)"""
    f = frame(i); m = .35+CW/2; return m, quad(f, m-CW/2, m+CW/2, -GE.wall_t(i), 0)
def swing(i, m):
    """(+1 or -1: side of the hinge along the wall, outline of the leaf laid flat on the corridor wall): a side where nothing is in the way"""
    f, t = frame(i), GE.wall_t(i); busy = [e['q']['poly'] for e in A.doors(Z) if e['q'].get('poly') is not None and abs(along(i, e['q']['p'])-m) > .3]+([GE.panel(i), *([second(i)[1]] if abs(second(i)[0]-m) > .3 else [quad(f, *(along(i, DOOR(i)['q']['p'])+q*CW/2 for q in (-1, 1)), -t, 0)])] if i in ROOMS else [])
    L = [(s, quad(f, *sorted((m+s*(CW/2+.05), m+s*(CW*1.5+.15))), -t-LEAF, -t)) for s in (1, -1)]; ok = [(s, g) for s, g in L if all(g.buffer(.05).distance(b) > .02 for b in busy)]; return ok[0] if ok else None
def arc(i, m, s):
    f, t = frame(i), GE.wall_t(i); h = m+s*CW/2; r = CW+.1; return Polygon([f[0]+f[1]*(h-s*r*math.cos(a))-f[2]*(t+r*math.sin(a)) for a in np.linspace(0, math.pi, 25)]+[f[0]+f[1]*h-f[2]*t])
# ---- walks in the room, round the machine and round what the 3D model has in it
def things(i, model): W_, F_ = G.items(ROOM(i)); m = GE.machine(i); return [m]+([p for p in F_ if p.intersection(m).area < .2*p.area] if model else [])
@functools.lru_cache(None)
def walk(i, model, which=(1,), end=False):
    """(longest walk from any place of the room, or of its end where the generator stands, to the nearest of the doors, that place); 1 = the door of the model, 2 = the second door. A net of 0.15 m with 16 directions: at most 3 % too long, never too short"""
    f = frame(i); L, D = f[3], f[4]; h = .15; nx, ny = int(L/h), int(D/h); un = lambda x, y: f[0]+f[1]*x+f[2]*y; obs = unary_union([g.buffer(.28) for g in things(i, model)]); inn = ROOM(i).fp.buffer(-.3)
    ok = np.array([[inn.contains(Point(un(a*h, b*h))) and not obs.contains(Point(un(a*h, b*h))) for b in range(ny+1)] for a in range(nx+1)]); st = [along(i, DOOR(i)['q']['p'])] if 1 in which else []; st += [second(i)[0]] if 2 in which else []; dist = np.full(ok.shape, np.inf); H = []
    for x in st:
        a, b = min(((a, b) for a in range(nx+1) for b in range(ny+1) if ok[a, b]), key=lambda q: math.hypot(q[0]*h-x, q[1]*h)); dist[a, b] = math.hypot(a*h-x, b*h); H.append((dist[a, b], a, b))
    N = [(p*u, q*v) for p, q in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)) for u in (1, -1) for v in (1, -1)]; heapq.heapify(H)
    while H:
        d, a, b = heapq.heappop(H)
        if d > dist[a, b]: continue
        for p, q in N:
            c, e = a+p, b+q
            if 0 <= c <= nx and 0 <= e <= ny and ok[c, e]:
                n = d+math.hypot(p, q)*h
                if n < dist[c, e]-1e-9: dist[c, e] = n; heapq.heappush(H, (n, c, e))
    fin = np.where(np.isfinite(dist), dist, -1); fin[int((GE.ML+.4)/h):] = -1 if end else fin[int((GE.ML+.4)/h):]; a, b = np.unravel_index(fin.argmax(), fin.shape); return float(fin[a, b]), tuple(un(a*h, b*h))
def in_way(i): m = GE.machine(i); return sum(p.intersection(m).area > .05 for p in G.items(ROOM(i))[1])
# ---- bottles
def bottles(i):
    """[(middle, kind)] in two racks of two rows along the hull wall, a gap for the collecting pipe, and the outlines of racks, aisles and pipe"""
    f = frame(i); D = f[4]; ym = along(i, (0, 0)) if False else min(np.linspace(0, f[3], 400), key=lambda x: abs((f[0]+f[1]*x+f[2]*(D-.6))[1]-YM)); L0 = NRACK*PITCH; a = ym-L0/2; y1 = D-.05; y2 = y1-2*PITCH-AISLE; O = []
    for row, y in enumerate((y1-PITCH/2, y1-1.5*PITCH, y2-PITCH/2, y2-1.5*PITCH)):
        for k in range(NRACK):
            x = a+(k+.5)*PITCH
            if row < 2 and abs(x-ym) < .3: continue
            O.append((f[0]+f[1]*x+f[2]*y, row))
    n1 = [q for q in O if q[1] < 2]; n2 = [q for q in O if q[1] > 1]; return [(p, 'main') for p, _ in n1[:MAIN]]+[(p, 'reserve') for p, _ in n2[:SPARE]], dict(rack=[quad(f, a, a+L0, y1-2*PITCH, y1), quad(f, a, a+L0, y2-2*PITCH, y2)], aisle=[quad(f, a, a+L0, y2, y1-2*PITCH), quad(f, a, a+L0, y2-2*PITCH-AISLE, y2-2*PITCH)], pipe=Point(f[0]+f[1]*ym+f[2]*(D-.6)), ym=ym, a=a, L=L0, deep=.05+4*PITCH+AISLE)
def store(i):
    """figures of one store"""
    b, o = bottles(i); r = ROOM(i); used = unary_union(o['rack']+o['aisle']); e = DOOR(i); f = frame(i); m = along(i, e['q']['p']); lane = quad(f, m-.6, m+.6, 0, f[4]-o['deep']-AISLE); left = r.fp.difference(used.union(lane)); t = len(b)*BKG/1000; one = ARKG/RHO; V = r.fp.area*r.h; return dict(n=len(b), t=t, kpa=t*1.1*9.81/sum(g.area for g in o['rack']), left=left.area, big=max(g.area for g in polys(left)), o2=20.9*math.exp(-one/V), one=one, V=V, lane=lane)
def flood(i): r = ROOM(i); V = r.fp.area*r.h; a = MAIN*ARKG/RHO; return V, a, 20.9*math.exp(-a/V)
# ---- water of the other sets
WET = re.compile('water|sprinkler|condensate|drain|soil|mist|cistern|brine|cold feed', re.I)
@functools.lru_cache(None)
def water():
    """{room: {'in': {(set, system): [tags]}, 'over': ..., 'floor': [holes in the floor of deck 5]}} from routes/F, M, P: pieces inside the room, pieces on deck 5 above it, wet or not pipes that pass the floor between them"""
    O = {i: dict([('in', {}), ('over', {}), ('floor', [])]) for i in ROOMS}; fp = {i: ROOM(i).fp for i in ROOMS}; up = Z+4; bx = {i: g.bounds for i, g in fp.items()}
    for k, t, y, sz, a, b in HO.segs():
        lo, hi = sorted((a[2], b[2]))
        if hi < Z or lo > up+4 or (k not in 'FMP' and not lo < up < hi): continue
        for i, g in fp.items():
            q = bx[i]
            if max(a[0], b[0]) < q[0] or min(a[0], b[0]) > q[2] or max(a[1], b[1]) < q[1] or min(a[1], b[1]) > q[3]: continue
            l = LineString([a[:2], b[:2]]) if math.dist(a[:2], b[:2]) > 1e-3 else Point(a[:2])
            if not l.intersects(g.buffer(-.02)): continue
            if WET.search(y) and k in 'FMP': O[i]['in' if lo < up-SLAB else 'over'].setdefault((k, y), []).append(t)
            if lo < up-SLAB+.02 and hi > up-.02: O[i]['floor'].append((k, y, t))
    return O
def write():
    with open(f'{HERE}/schedules/A_sodium_rooms.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow(['Room', 'Machine or use', 'Door', 'Clear, m', 'Type', 'Sill, m', 'Second door, proposed, x', 'y', 'Walk to the door, m', 'Round the 3D model, m', 'From the generator end, m', 'The same with the second door, m', 'Argon bottles', 'State'])
        for i in ROOMS: c = second(i)[1].centroid; w.writerow([i, dict(GE.ROOMS)[i], DOOR(i)['tag'], f'{CW:.2f} x {G.DOOR_H-SILL:.2f}', 'GD1', SILL, f'{c.x:.2f}', f'{c.y:.2f}', f'{walk(i, False)[0]:.1f}', f'{walk(i, True)[0]:.1f}', f'{walk(i, True, (1,), True)[0]:.1f}', f'{walk(i, True, (1, 2), True)[0]:.1f}', f'in {STORE[i]}', 'proposed'])
        for i in STORES: w.writerow([i, 'Argon bottles', DOOR(i)['tag'], f'{CW:.2f} x {G.DOOR_H-SILL:.2f}', 'GD1', SILL, '', '', '', '', '', '', store(i)['n'], 'proposed'])
    with open(f'{HERE}/schedules/A_sodium_water.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow(['Room', 'Where', 'Set', 'System', 'Pieces', 'Lines']); O = water()
        for i in ROOMS: [w.writerow([i, {'in': 'in the room', 'over': 'on deck 5 above it'}[p], k, y, len(t), ' '.join(sorted(set(t)))]) for p in ('in', 'over') for (k, y), t in sorted(O[i][p].items())]; [w.writerow([i, 'through the floor of deck 5', k, y, n, t]) for (k, y, t), n in sorted(Counter(O[i]['floor']).items())]
def draw_door(ax, i, m, T_, prop=False, zo=5, way=True):
    f, t = frame(i), GE.wall_t(i); s = swing(i, m); draw(ax, T_(quad(f, m-CW/2, m+CW/2, -t, 0)), '#f7e4f4' if prop else 'w', PROP if prop else RED, .35, zo); s and (way and draw(ax, T_(arc(i, m, s[0])), 'none', PROP, .18, zo+.5, ls=(0, (3, 2))), draw(ax, T_(s[1]), PROP, PROP, .1, zo+1))
def racks(i): return bottles(i)[1]['rack']+[g for _, r, g, _ in __import__('arch_props').closets() if r is not None and r.id == i] if i in STORES else []
def draw_deck(ax, T, c, z):
    """the plan of deck 6: leaves laid flat on the corridor wall, second doors, places of the bottles"""
    if z != Z: return
    for i in TIGHT:
        if not c.contains(ROOM(i).fp.centroid): continue
        draw_door(ax, i, along(i, DOOR(i)['q']['p']), T2, way=False); i in ROOMS and draw_door(ax, i, second(i)[0], T2, True, way=False)
        if i in STORES: [draw(ax, T2(g), AR, PROP, .3, 5) for g in bottles(i)[1]['rack']]
def keys(z, c): return [('line', PROP, '-', 'Gas tight door, second door, argon bottles, proposed, A-508', .8)] if z == Z and any(c.contains(ROOM(i).fp.centroid) for i in TIGHT) else []
def strip(s, X, Y, side, no):
    """rooms of one side with the corridor, 1:200"""
    q = 1 if side == 'S' else -1; sc = 200; x0, x1 = sorted((q*13., q*28.6)); y0, y1 = -372.5, -287.5; ax = s.view(X, Y, 425, 78, y0, -x1, sc, z=Z); T = Tags(ax); cl = box(x0, y0, x1, y1); s.t(X+2, Y+81, f'{no}  {"Starboard" if q > 0 else "Port"} rooms on deck 6, 1:200. Bow to the right', 10, w='bold'); d = DK[Z]
    draw(ax, T2(cl), '#e9eef3', 'none', 0, .3); draw(ax, T2(G.hull(Z).intersection(cl)), P.H1C, INK, .3, .5); draw(ax, T2(d.plate.buffer(-SKIN, join_style=2).intersection(cl)), P.BWALL['W2'], 'none', 0, .8); draw(ax, T2(d.hall.intersection(cl)), HALLC, INK, .15, 1.2); ids = [i for i in TIGHT if i[2:4] == 'R'+side]
    for o in d.rooms:
        if not o.fp.intersects(cl): continue
        draw(ax, T2(o.fp.intersection(cl)), '#fdf3d8' if o.id in ROOMS else 'w' if o.id in STORES else '#f4f5f6', INK, .2, 1)
        if o.id not in ids and o.fp.intersection(cl).area > 30: T.put(*t2(o.fp.intersection(cl).representative_point().coords[0]), [o.id, o.type], 6.5, 0, SOFT, None)
    for i in ids:
        if i in STORES: [draw(ax, T2(g), AR, PROP, .3, 3) for g in bottles(i)[1]['rack']]; T.put(*t2(frame(i)[0]+frame(i)[1]*2.1+frame(i)[2]*2.0), [i, 'argon'], 6.5, 0, INK, None)
        else: draw(ax, T2(GE.machine(i)), MACH, INK, .3, 3); T.put(*t2(GE.machine(i).centroid.coords[0]), [dict(GE.ROOMS)[i]], 6.5, 0, INK, None); draw(ax, T2(GE.panel(i)), '#f7e4f4', PROP, .5, 4); p = walk(i, True)[1]; draw(ax, Point(t2(p)).buffer(.35), INK, INK, .1, 6); T.put(*t2(frame(i)[0]+frame(i)[1]*(17.5)+frame(i)[2]*2.6), [i, 'liquid sodium,', 'argon flooding'], 6.5, 0, INK, None)
        draw_door(ax, i, along(i, DOOR(i)['q']['p']), T2)
        if i in ROOMS: draw_door(ax, i, second(i)[0], T2, True)
    un = T2(d.hall.intersection(cl)).buffer(-.3)
    for i in ids:
        f, t = frame(i), GE.wall_t(i); w = lambda m, l, c: ax.text(*t2(f[0]+f[1]*m-f[2]*(t+1.95)), '\n'.join(l), fontsize=6.5, color=c, ha='center', va='center', zorder=9); g = lambda m, c: line(ax, [t2(f[0]+f[1]*m-f[2]*(t+.1)), t2(f[0]+f[1]*m-f[2]*(t+1.6))], c, .13)
        m = along(i, DOOR(i)['q']['p']); g(m, RED); w(m, [DOOR(i)['tag']], RED)
        if i in ROOMS: m = second(i)[0]; g(m, PROP); w(m-.6, ['2nd door'], PROP); m = .05+GE.ML/2; g(m, PROP); w(m+2.6, [GE.tag(i)], PROP)
def store_plan(s, X, Y, i, no):
    f = frame(i); sc = 50; b, o = bottles(i); S_ = store(i); x0, y0 = -.9, -3.3; W_, H_ = f[3]+1.8, f[4]+5.4; ax = s.view(X, Y, W_*20, H_*20, x0, y0, sc); s.t(X+2, Y+H_*20+3, f'{no}  Store {i} with {len(b)} argon bottles, 1:50. Hull at the top', 10, w='bold'); M = np.array((f[1], f[2])); loc = lambda g: affinity.affine_transform(g, [*M[0], *M[1], -float(M[0]@f[0]), -float(M[1]@f[0])]); fr = box(x0, y0, x0+W_, y0+H_)
    t = GE.wall_t(i); draw(ax, fr, '#e9eef3', 'none', 0, .2); draw(ax, loc(G.hull(Z)).intersection(fr), P.H1C, INK, .3, .5); draw(ax, loc(DK[Z].plate.buffer(-SKIN, join_style=2)).intersection(fr), P.BWALL['W2'], 'none', 0, .8); draw(ax, loc(DK[Z].hall).intersection(fr), HALLC, INK, .15, 1); draw(ax, loc(ROOM(i).fp), 'w', INK, .3, 1.5)
    for r in DK[Z].rooms:
        if r.id != i and loc(r.fp).intersects(fr): draw(ax, loc(r.fp).intersection(fr), '#fdf3d8' if r.id in ROOMS else '#f4f5f6', INK, .2, 1.4)
    [draw(ax, loc(g), 'none', PROP, .3, 3) for g in o['rack']]; [draw(ax, Point(loc(Point(p))).buffer(BD/2), AR if k == 'main' else 'w', INK, .13, 4) for p, k in b]; draw(ax, loc(o['pipe']).buffer(.05), PROP, PROP, .1, 6); draw(ax, loc(S_['lane']), 'none', SOFT, .13, 2, ls=(0, (4, 3))); m = along(i, DOOR(i)['q']['p']); draw_door(ax, i, m, loc)
    import arch_props as PR
    for tg, r, g, _ in PR.closets():
        if r is not None and r.id == i: draw(ax, loc(g), '#fbe6bd', PR.CLC, .3, 3); label(ax, *loc(g).centroid.coords[0], tg, 1.9)
    yb = f[4]-.05-2*PITCH; label(ax, o['ym'], yb-AISLE/2, 'aisle 0.80', 2.2); label(ax, o['ym'], yb-AISLE-2*PITCH-.4, 'aisle 0.80', 2.2); label(ax, 1.6, 1.2, f"Free for set M:\n{S_['left']:.0f} m² in all", 2.4); label(ax, m, 1.5, 'way in\n1.20', 2.2); label(ax, m-(3.0), -t-1.5, 'Corridor', 2.4); adim(ax, (o['a'], y1 := yb-AISLE-2*PITCH-1.0), (o['a']+o['L'], y1), .01, 7); adim(ax, (f[3]-.3, f[4]-o['deep']), (f[3]-.3, f[4]), .01, 7); return ax
def door_view(s, X, Y, no):
    sc = 25; h = G.DOOR_H; ax = s.view(X, Y, 108, 122, -1.35, -.25, sc); s.t(X+2, Y+125, f'{no}  Door GD1 from the corridor, 1:25', 10, w='bold'); draw(ax, box(-1.3, 0, 1.3, HALL_H), '#eef1f3', '#aab2b9', .13, 1); draw(ax, box(-CW/2-.12, 0, CW/2+.12, h+.12), '#59656f', INK, .2, 2); draw(ax, box(-CW/2, SILL, CW/2, h), '#fbf1f9', PROP, .4, 3); draw(ax, box(-CW/2, 0, CW/2, SILL), '#8a96a1', INK, .2, 3); line(ax, [(-1.35, 0), (1.35, 0)], INK, .5); [draw(ax, box(-CW/2-.1, y, -CW/2+.04, y+.14), INK, INK, .1, 5) for y in (.35, 1.05, 1.75)]
    draw(ax, box(CW/2-.17, .92, CW/2-.05, 1.06), '#2f8fd0', INK, .1, 5); draw(ax, box(-.12, 1.62, .12, 1.92), '#cfe8f7', '#2f7fb0', .2, 4); draw(ax, box(-.47, 1.2, .47, 1.55), '#f5c518', INK, .25, 4); label(ax, 0, 1.375, 'SODIUM: NO WATER\nARGON: LEAVE AT\nTHE HORN', 2.0); draw(ax, Point(0, h+.24).buffer(.07), '#e2402f', INK, .2, 4); label(ax, .42, h+.24, 'red light', 2.0); label(ax, 0, .8, 'opens to you,\nhinges left or right', 2.0); adim(ax, (-CW/2, .5), (CW/2, .5), .01, 7); adim(ax, (1.0, SILL), (1.0, h), .01, 7); adim(ax, (-1.0, 0), (-1.0, SILL), .01, 7)
    ax = s.view(X+116, Y, 72, 122, -.95, -.25, sc); s.t(X+118, Y+125, 'Section', 10, w='bold'); t = GE.wall_t(ROOMS[0]); draw(ax, box(-.9, -.2, .85, 0), '#8a96a1', INK, .2, 1); draw(ax, box(0, h, t, HALL_H), P.BWALL['W2'], INK, .2, 2); draw(ax, box(0, 0, t, SILL), '#59656f', INK, .2, 3); draw(ax, box(-LEAF, SILL-.03, 0, h+.05), '#fbf1f9', PROP, .4, 4); draw(ax, box(t, 0, .85, .006), '#59656f', INK, .1, 3); line(ax, [(t, .006), (.85, .006)], '#b8860b', .9); label(ax, -.52, 1.3, 'Corridor', 2.2); label(ax, .6, 1.3, 'Room', 2.2); label(ax, .6, .22, 'steel tray,\nwelded', 1.9); adim(ax, (-.75, 0), (-.75, SILL), .01, 7)
def sheet_(no, pdf):
    s = Sheet(no, 'Rooms with sodium and argon, deck 6', '200, 50, 25', 'Doors, sills, ways out, places of the argon bottles, water of the other sets', where=[(Z, ROOM(i).fp) for i in TIGHT]); strip(s, 34, 478, 'P', 'A'); strip(s, 34, 384, 'S', 'B'); store_plan(s, 34, 138, '06RP06', 'C'); door_view(s, 262, 220, 'D'); O = water()
    f1 = lambda v: f'{v:.1f}'; y = s.table(470, 556, [('Room', 18, 'l'), ('Only the generator in the room', 48, 'r'), ('Round all of the 3D model', 42, 'r'), (f'Not over {LIMIT:.0f} m', 28, 'c'), ('Generator end', 26, 'r'), ('With 2nd door', 26, 'r')], [[i, f1(walk(i, False)[0]), f1(walk(i, True)[0]), 'yes' if walk(i, True)[0] <= LIMIT+.05 else 'NO', f1(walk(i, True, (1,), True)[0]), f1(walk(i, True, (1, 2), True)[0])] for i in ROOMS], 7, head='Longest walk to a door, m')
    V, a, o2 = flood(ROOMS[0]); y = s.table(470, y-20, [('One room flooded', 58, 'l'), ('', 30, 'r')], [['Room, m³', f'{V:.0f}'], [f'Argon of {MAIN} bottles, m³', f'{a:.0f}'], ['Oxygen left, %', f'{o2:.0f}'], ['Horn to argon, s', f'{HORN:.0f}'], [f'Longest walk at {SPEED} m/s, s', f'{max(walk(i, True)[0] for i in ROOMS)/SPEED:.0f}']], 7, head='Argon in the room')
    S_ = store('06RP06'); y = s.table(470, y-20, [('Each store', 58, 'l'), ('', 30, 'r')], [['Bottles, main + reserve', f'{MAIN} + {SPARE}'], ['One bottle, m', f'{BD:.2f} x {BH:.2f}'], ['Weight, full, t', f"{S_['t']:.1f}"], ['On the floor under the racks, kPa', f"{S_['kpa']:.1f}"], ['Floor of these two stores, set S, kPa', f"{FLOOR:.0f}"], ['Oxygen if one bottle empties, %', f"{S_['o2']:.1f}"]], 7, head='Bottles')
    sy = sorted({(k, q) for i in ROOMS for p in ('in', 'over') for k, q in O[i][p]}); rw = [[k, q, *[('in' if (k, q) in O[i]['in'] else '')+(' + ' if (k, q) in O[i]['in'] and (k, q) in O[i]['over'] else '')+('over' if (k, q) in O[i]['over'] else '') or '-' for i in ROOMS]] for k, q in sy]; rw.append(['', 'Lines through the floor of deck 5', *[str(len(set(O[i]['floor']))) for i in ROOMS]])
    y = s.table(262, 200, [('Set', 10, 'c'), ('Water in the four rooms, and on deck 5 over them', 82, 'l'), *[(i, 22, 'c') for i in ROOMS]], rw, 7, head='Water, from the routes of sets F, M and P'); bad = [i for i in ROOMS if walk(i, True)[0] > LIMIT+.05]; nw = sum(bool(O[i]['in']) for i in ROOMS); ov = sum(bool(O[i]['over']) for i in ROOMS)
    s.notes(['#Danger', 'Sodium burns in air and explodes with water. Set F floods the room with argon (F-228). Argon has no smell. In a flooded room a person loses consciousness after a few breaths. It is heavier than air and lies on the floor.', '#Doors, proposed', f'Type GD1 in the six rooms: one hinged leaf, gas tight, 45 min, opens into the corridor, from inside with a push bar and without a key. Sill {SILL*1000:.0f} mm. The 3D model has sliding doors without a sill.', f'The leaf swings over the corridor and lies flat on its wall when open. Clear height over the sill {G.DOOR_H-SILL:.2f} m. A sill is not usual in a way out: to be agreed. Its edge is yellow.', 'No argon by itself while the door is open. Hold button inside beside the door, breathing sets outside.', '#Signs, both sides', '"Sodium: no water. Argon: leave at the horn." Text of F-228. Red light over the door, inside and outside: do not go in.', '#Ways out', (f'One door in the middle of each room. Round the machines of the 3D model the walk is over {LIMIT:.0f} m in {len(bad)} of the 4 rooms, with the generator alone in none.' if bad else f'One door in the middle of each room. No walk is over {LIMIT:.0f} m.')+' A fire at the machine can cut off the end behind it. We propose a second door there, also of type GD1.', f'In {sum(in_way(i) > 0 for i in ROOMS)} rooms the 3D model has other machines where set E puts the generator. They have to go.', '#Wall panel', f'The panels {GE.tag(ROOMS[0])} to -4 of A-507 are gas tight: two seals with a test port between them. The sill is a bar of its own, bolted and sealed.', '#Bottles', f"Two racks of two rows. {PITCH*1000:.0f} mm for each bottle, so nobody has to move more than one to reach another. Under the racks the floor carries {S_['kpa']:.0f} kPa; set S takes {FLOOR:.0f} here. The window behind them gets a steel cover. The store needs an oxygen lamp at the door.", '#Water', f'Today {nw} of 4 rooms have water pipes in them and {ov} have water on deck 5 above.' if nw+ov else 'No pipe with water in the rooms or on deck 5 above them.', 'The floor of deck 5 over the rooms has to be watertight. The lines that still pass it, in the table, need a sleeve welded to the floor that stands up higher than the 50 mm of water set F counts with.'], size=8.2)
    s.key([('#fdf3d8', INK, None, 'Room with liquid sodium'), (MACH, INK, None, 'Turbine generator, set E'), ('#f7e4f4', PROP, None, 'Second door or wall panel, proposed'), ('line', PROP, (0, (3, 2)), 'Way of the door leaf'), (AR, INK, None, 'Argon bottles in use'), ('w', INK, None, 'Argon bottles, reserve'), (INK, INK, None, 'Dot: farthest place from the door'), ('w', RED, None, 'Door of the 3D model, new leaf')], 262); s.bow(200, 24); s.save(pdf)
def points():
    O = water(); L = {i: walk(i, True)[0] for i in ROOMS}; bad = {i: v for i, v in L.items() if v > LIMIT+.05}; S_ = store('06RP06'); V, a, o2 = flood(ROOMS[0]); R = [('Four rooms on deck 6 with liquid sodium and argon flooding: doors and signs', f'A-508. {", ".join(ROOMS)}. Six gas tight hinged doors with a sill of {SILL*1000:.0f} mm are proposed, two of them at the bottle stores. The 3D model has sliding doors that are not tight. After the argon {o2:.0f} % oxygen is left: people must be out {HORN:.0f} s after the horn. The sill in a way out is to be agreed', 'Modeller, fire, owner')]
    R.append((f'{"Walk over "+format(LIMIT, ".0f")+" m in "+str(len(bad))+" of the" if bad else "Only one way out of the"} four sodium rooms', f'A-508. Longest walk to the one door round the machines of the 3D model: {", ".join(f"{i} {v:.1f} m" for i, v in L.items())}. With only the generator of set E in the room it is {max(walk(i, False)[0] for i in ROOMS):.1f} m: a straight aisle has to stay free. A fire at the generator can cut off the end behind it, so a second gas tight door GD1 is proposed there: from that end {max(walk(i, True, (1, 2), True)[0] for i in ROOMS):.1f} m instead of {max(walk(i, True, (1,), True)[0] for i in ROOMS):.1f}. After NFPA 101 a room with such danger needs two ways out: to be checked against the code. The generators also stand where the 3D model has other machines', 'Owner, modeller, structural, electrical'))
    wet = [i for i in ROOMS if O[i]['in']]; ov = [i for i in ROOMS if O[i]['over']]; fl = sum(len(set(O[i]['floor'])) for i in ROOMS)
    if wet or ov or fl: R.append((f'Water at the sodium: {len(wet)} of 4 rooms have water pipes in them, {len(ov)} have water on deck 5 above', f'List in A_sodium_water.csv. {fl} lines pass the floor of deck 5 over the rooms ({', '.join(sorted({q for i in ROOMS for _, q, _ in O[i]['floor']}))}): sleeves welded in and higher than 50 mm of water. Systems: {", ".join(sorted({q for i in ROOMS for p in ("in", "over") for _, q in O[i][p]}))}', 'Mechanical, plumbing, fire'))
    R.append(('Stores 06RP06 and 06RS06 lose floor to argon bottles', f"A-508. {S_['n']} bottles in each, {S_['t']:.1f} t. {S_['left']:.0f} m² are left for the coolers of set M. If one bottle empties, {S_['o2']:.1f} % oxygen is left in the closed store. Under the racks the floor carries {S_['kpa']:.0f} kPa, set S takes {FLOOR:.0f} for these two stores in place of {B.LIVE['store']:.0f}. Furniture of the 3D model has to go", 'Structural, fire, mechanical, modeller')); return R
def check():
    bad = []; say = lambda ok, m: ok or bad.append(m)
    for i in TIGHT:
        m = along(i, DOOR(i)['q']['p']); say(DOOR(i)['type'] == 'GD1', f'{i}: door type'); s = swing(i, m); say(s is not None, f'{i}: no place for the leaf'); say(s is None or s[1].difference(DK[Z].hall.buffer(.03)).area < .03, f'{i}: leaf not in the corridor'); f = frame(i); say(abs(np.dot(np.subtract(DOOR(i)['q']['p'], f[0]), f[2])) < .5, f'{i}: door not in the corridor wall')
        if i in ROOMS: m2, g = second(i); say(swing(i, m2) is not None, f'{i}: no place for the leaf of the second door'); say(g.distance(GE.panel(i)) > .3 and g.buffer(.06).intersects(DK[Z].hall) and g.distance(GE.machine(i)) > .9, f'{i}: second door')
        else: b, o = bottles(i); say(len(b) == MAIN+SPARE and all(ROOM(i).fp.contains(Point(p).buffer(BD/2)) for p, _ in b), f'{i}: bottles'); say(store(i)['kpa'] <= FLOOR, f'{i}: load of the bottles')
    return bad
def jobs(): write(); return [('A-508', sheet_, ('A-508',))]
