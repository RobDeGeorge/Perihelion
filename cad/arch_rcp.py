"""A-7xx: ceiling plans. The ceiling grid is architectural and exact. Lights follow the electrical layout, moved to the nearest tile; heads and outlets are first proposals."""
import functools, arch_data as A, arch_plan as P, basis as B, warnings; from sheet import *; from arch_plan import adim, Tags; from collections import Counter
from shapely import STRtree
M = .60; LT, SP, SU = ('#ffe08a', '#8a6d00'), '#c0392b', '#2b7bab'; GRIDC = '#aeb8bf'; NOC = '#e4ddd2'
def frame(r):
    e = r.fp.minimum_rotated_rectangle.exterior.coords; a = r.along
    if r.shaped or r.area in ('Hangar', 'Bridge'): i = max(range(2), key=lambda i: math.dist(e[i], e[i+1])); a = np.subtract(e[i+1], e[i])/math.dist(e[i], e[i+1])
    a = np.array(a, float); return a, np.array((-a[1], a[0]))
@functools.lru_cache(None)
def _grid(z, rid):
    """rails and whole tiles of one room: (lines as segments, tile centres, edge tile sizes). The grid is centred, so opposite edges are equal and never under 0.15"""
    r = next(q for q in DK[z].rooms if q.id == rid); a, b = frame(r); C = np.array(r.fp.exterior.coords); seg = []; ax_ = []; ed = []
    for u in (a, b):
        q = C@u; L = np.ptp(q); n = int(L/M+1e-6); e = (L-n*M)/2
        if e < .15 and n > 0: n -= 1; e += M/2
        ax_.append(q.min()+e+M*np.arange(n+1)); ed.append(e)
    U, V = ax_; ln = [((a*u+b*-1e3), (a*u+b*1e3)) for u in U]+[((a*-1e3+b*v), (a*1e3+b*v)) for v in V]
    for p, q in ln:
        # lines are long: move them next to the room first
        g = LineString([p, q]).intersection(r.fp.difference(A.POND) if A.low_room(r) else r.fp); seg += [np.array(k.coords) for k in getattr(g, 'geoms', [g]) if k.geom_type == 'LineString' and not k.is_empty and k.length > .02]
    pr = r.fp.buffer(.01); T = [a*(U[i]+M/2)+b*(V[j]+M/2) for i in range(len(U)-1) for j in range(len(V)-1)]; T = [t for t in T if not (A.low_room(r) and A.POND.distance(Point(t)) < M/2) and pr.contains(Polygon([t+a*s*M/2+b*k*M/2 for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))]
    return seg, T, ed
tiled = lambda r: A.finish_of(r)[3] != 'C3' and r.h < 5
def _elec():
    try: import elec_light; return elec_light
    except Exception as e: print('NO ELECTRICAL LAYOUT, own lights drawn', repr(e)[:80]); return None
@functools.lru_cache(None)
def _heads():
    """{room: head positions} of the fire protection set, None when its list is not there"""
    f = os.path.join(HERE, 'schedules/F_heads.csv')
    if not os.path.exists(f): print('NO LIST OF HEADS, own heads drawn'); return None
    import csv; out = {}; [out.setdefault(q['room'], []).append((float(q['x']), float(q['y']))) for q in csv.DictReader(open(f))]; return out
def light(p, v):
    """outline of one light of devices()"""
    sz = v['size']
    if not isinstance(sz, tuple): return Point(p).buffer(max(sz, .2)/2+.05)
    return affinity.rotate(box(p[0]-sz[0]/2, p[1]-sz[1]/2, p[0]+sz[0]/2, p[1]+sz[1]/2), v['angle'] if sz == (M, M) else v['langle'], origin=tuple(p))
def on_lights():
    """heads that touch a light, on every deck: must be empty"""
    return [(r.id, h) for z in DK for r in DK[z].rooms if r.area != 'Hangar' for v in [devices(z, r)] for U in [unary_union([light(p, v) for p in v['lights']])] for h in v['heads'] if U.distance(Point(h)) < .06]
@functools.lru_cache(None)
def devices(z, r):
    """dict(lights=[(centre, kind)], heads=[...], outlets=[...], moved=furthest a light was moved)"""
    E = _elec(); q = B.room(r) if hasattr(B, 'room') else B.TYPES[r.type]; seg, T, ed = _grid(z, r.id); T = [tuple(t) for t in T]; free = list(T); a, b = frame(r); out = dict(lights=[], heads=[], outlets=[], moved=0., angle=math.degrees(math.atan2(a[1], a[0])), type=None)
    if E: L = E.room_lights(z, r.id); pts, ty = L['pts'], L['type']; sz = E.LUM[ty][3]; out['name'] = E.LUM[ty][0]; out['w'] = L['w']; out['langle'] = L['angle']
    else: n = max(1, math.ceil(q['lux']*r.fp.area/(4400*.56))); ty, sz = 'L2', (M, M); pts = [T[int((i+.5)*len(T)/n)] for i in range(n)] if T else [r.c.coords[0]]; out['name'] = 'LED panel'; out['w'] = n*36; out['langle'] = 0
    out['type'] = ty; out['size'] = sz
    for p in pts:
        if tiled(r) and free and not (A.low_room(r) and A.POND.contains(Point(p))):
            if sz == (1.2, .6):                             # a light of two tiles lies on the joint between them
                t_ = math.radians(out['langle']); v = max((a, b), key=lambda v: abs(v[0]*math.cos(t_)+v[1]*math.sin(t_)))*M; F_ = {(round(k[0], 2), round(k[1], 2)): k for k in free}; two = [(k, F_[q]) for k in free for q in [(round(k[0]+v[0], 2), round(k[1]+v[1], 2))] if q in F_]
                if two: k1, k2 = min(two, key=lambda w: math.dist((np.array(w[0])+w[1])/2, p)); t = tuple((np.array(k1)+k2)/2); free.remove(k1); free.remove(k2); out['langle'] = math.degrees(math.atan2(v[1], v[0])); out['moved'] = max(out['moved'], math.dist(t, p)); p = t
            else: t = min(free, key=lambda t: math.dist(t, p)); free.remove(t); out['moved'] = max(out['moved'], math.dist(t, p)); p = t
        out['lights'].append(tuple(p))
    U = unary_union([light(p, out) for p in out['lights']]); free = [t for t in free if U.distance(Point(t)) > .29]; FH = _heads(); out['hmoved'] = 0.
    if FH is not None:                                      # heads of the fire protection set, each moved to the middle of the nearest free tile, or clear of the lights where there is no ceiling
        for p in FH.get(r.id, []):
            if tiled(r) and free and not (A.low_room(r) and A.POND.contains(Point(p))): t = min(free, key=lambda t: math.dist(t, p)); free.remove(t)
            else: t = min((q for q in [p]+[(p[0]+k*math.cos(w), p[1]+k*math.sin(w)) for k in (.15, .3, .45, .6, .75, .9) for w in np.arange(0, 6.28, math.pi/8)] if U.distance(Point(q)) >= .15 and r.fp.buffer(-.1).contains(Point(q))), key=lambda q: math.dist(p, q), default=p)
            out['heads'].append(t); out['hmoved'] = max(out['hmoved'], math.dist(t, p))
    if not tiled(r) or not free: return out
    def cover(n0, reach):                               # spread n points over the free tiles, furthest first, then more until every place is reached
        S_ = np.array(T); Q = [min(free, key=lambda t: math.dist(t, r.c.coords[0]))] if n0 == 1 else [max(free, key=lambda t: math.dist(t, r.c.coords[0]))]
        return S_, Q
    hz = q['hazard'] if isinstance(q, dict) else q.hazard
    if FH is None and hz in B.HAZARD and isinstance(B.HAZARD[hz], tuple):
        smax = 4.6 if hz != 'EH1' else 3.7; am = B.HAZARD[hz][2]; C = np.array(r.fp.exterior.coords); Lu, Lv = np.ptp(C@a), np.ptp(C@b); nu = math.ceil(Lu/smax); nv = math.ceil(Lv/smax)
        while Lu*Lv/(nu*nv) > am: (nu, nv) = (nu+1, nv) if Lu/nu >= Lv/nv else (nu, nv+1)
        u0, v0 = (C@a).min(), (C@b).min()
        for i in range(nu):
            for j in range(nv):
                p = a*(u0+(i+.5)*Lu/nu)+b*(v0+(j+.5)*Lv/nv)
                if not r.fp.contains(Point(p)): g = r.fp.intersection(LineString([p-b*Lv/nv/2, p+b*Lv/nv/2])); p = np.array(g.centroid.coords[0]) if not g.is_empty and g.length > .8 else None
                if p is not None and free and not (A.low_room(r) and A.POND.contains(Point(p))): t = min(free, key=lambda t: math.dist(t, p)); free.remove(t); out['heads'].append(t)
    l = B.loads(r); n = max(1, math.ceil((l['supply']+l['coil'])/140)); taken = out['lights']+out['heads']; Q = []
    for _ in range(min(n, len(free))):
        t = max(free, key=lambda t: min([math.dist(t, k)*1.6 for k in Q]+[math.dist(t, k)+2 for k in taken]+[r.fp.exterior.distance(Point(t))*3, 9])); free.remove(t); Q.append(t)
    out['outlets'] = Q; return out
def corridor_grid(z):
    """rails of the corridor ceiling: tiles of 0.60 on both sides of the light strip, edges what is left"""
    d = DK[z]; done = Polygon(); seg = []; strip = []; hall = d.hall
    for p, w, c in sorted(d.paths, key=lambda q: -LineString(q[0]).length):
        band = (LinearRing(p) if c else LineString(p)).buffer(w/2, cap_style=2, join_style=2).intersection(hall)
        for a, b in zip([*p, p[0]] if c else p, ([*p, p[0]] if c else p)[1:]):
            a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); t = (b-a)/L; n = np.array((-t[1], t[0])); sw = .05 if w < 3 else .10; k = int((w/2-sw)/M+1e-6); us = [s*(sw+M*i) for s in (-1, 1) for i in range(k+1)]; me = LineString([a-t*w/2*.0, b]).buffer(w/2, cap_style=2).difference(done)
            ls = [LineString([a+n*u, b+n*u]) for u in us]+[LineString([a+t*x+n*s*sw, a+t*x+n*s*w/2]) for x in np.arange((L % M)/2, L, M) for s in (-1, 1)]
            for l in ls:
                g = l.intersection(me); seg += [np.array(q.coords) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > .02]
            strip.append(LineString([a, b]).buffer(sw, cap_style=2).intersection(me)); done = done.union(LineString([a, b]).buffer(w/2, cap_style=2))
    return seg, unary_union(strip)
def heads_corridor(z, runs, lights):
    out = []
    for a, b, w in runs:
        L = math.dist(a, b); n = max(1, math.ceil(L/4.6)); a, b = np.array(a), np.array(b)
        for i in range(n): p = a+(b-a)*(i+.5)/n; q = [k for k in lights if math.dist(k, p) < .8]; p = p+(b-a)/L*(.8-(np.dot(p-np.array(q[0]), (b-a)/L))) if q else p; out.append(tuple(p))
    return out
def draw_ceiling(ax, z, clip, T, scale, labels=True):
    d = DK[z]; cl = lambda g: T2(g.intersection(clip)); draw(ax, cl(G.hull(z)), '#f6f3ee', '#8a8f94', .35, 1); draw(ax, cl(d.space), 'w', 'none', 0, 1.5); n = Counter(); mv = 0; seg = []
    for r in d.rooms:
        if not clip.buffer(.5).contains(r.fp): continue
        if not tiled(r): draw(ax, T2(r.fp), NOC, 'none', 0, 1.6)
        else: seg += _grid(z, r.id)[0]
        v = devices(z, r); mv = max(mv, v['moved']); sz = v['size']; n['lights'] += len(v['lights']); n['heads'] += len(v['heads']); n['outlets'] += len(v['outlets']); marks = []; sq = lambda p, w, h, an: affinity.rotate(box(p[0]-w/2, p[1]-h/2, p[0]+w/2, p[1]+h/2), an, origin=tuple(p))
        for p in v['lights']: g = sq(p, *(sz if isinstance(sz, tuple) else (sz, sz)), v['angle'] if v['size'] == (M, M) else v['langle']) if isinstance(sz, tuple) else Point(p).buffer(max(sz, .2)/2+.05); draw(ax, T2(g), *LT, .13, 5); marks.append(g)
        for p in v['outlets']:
            g = sq(p, .56, .56, v['angle']); c = list(T2(g).exterior.coords); draw(ax, T2(g), 'w', SU, .2, 5); [line(ax, [c[i], c[i+2]], SU, .13, 5.1) for i in (0, 1)]; marks.append(g)
        for p in v['heads']: g = Point(p).buffer(.14 if scale > 60 else .06); draw(ax, T2(g), SP, 'none', 0, 5.5); draw(ax, T2(Point(p).buffer(.24 if scale > 60 else .12)), 'none', SP, .13, 5.5); marks.append(Point(p).buffer(.26))
        if labels: P.room_label(T, r, marks, detail=False, avoid=True)
    if z == -4:
        g = A.POND.intersection(unary_union([r.fp for r in A.under_pond()]+[d.hall])).intersection(clip); draw(ax, T2(g), '#cfe4ef', 'none', 0, 1.65); draw(ax, cl(A.POND), 'none', '#2b6f94', .5, 6, ls=(0, (5, 2.5))); T.put(*t2((30, (A.POND.bounds[1]+A.POND.bounds[3])/2-2.6)), ['Pond above, no void'], 6, 0, '#2b6f94')
    cs, strip = corridor_grid(z); seg += cs; draw(ax, cl(d.hall), HALLC, 'none', 0, 1.6); draw(ax, cl(strip), '#efe6c8', GRIDC, .1, 1.7); E = _elec()
    if E:
        L, runs = E.corridor(z); lp = [q[0] for q in L]
        for p, t, ty, c, i in L:
            if clip.contains(Point(p)) and d.hall.contains(Point(p)): w, h = E.LUM[ty][3]; g = affinity.rotate(box(p[0]-w/2, p[1]-h/2, p[0]+w/2, p[1]+h/2), math.degrees(math.atan2(t[1], t[0])), origin=tuple(p)); draw(ax, T2(g), *LT, .13, 5); n['corridor lights'] += 1
        for p in heads_corridor(z, runs, lp):
            if clip.contains(Point(p)) and d.hall.contains(Point(p)): draw(ax, T2(Point(p).buffer(.10 if scale > 60 else .05)), SP, 'none', 0, 5.5); draw(ax, T2(Point(p).buffer(.24 if scale > 60 else .10)), 'none', SP, .13, 5.5); n['corridor heads'] += 1
    keep = []
    for q in seg:
        g = LineString(q).intersection(clip) if not clip.contains(LineString(q)) else LineString(q)
        keep += [np.array([t2(p) for p in k.coords]) for k in getattr(g, 'geoms', [g]) if k.geom_type == 'LineString' and not k.is_empty]
    ax.add_collection(LineCollection(keep, colors=GRIDC, linewidths=.18, zorder=1.8 if scale > 60 else 2))
    for k, g in A.walls(z).items(): draw(ax, cl(g), P.BWALL[k], 'none', 0, 4)
    for r in d.rooms:
        if clip.contains(r.fp.centroid) and scale <= 250: [draw(ax, T2(p), WALLC, 'none', 0, 3.5) for p in G.items(r)[0]]
    for nm, k, b in d.shaft:
        if clip.contains(b.centroid): draw(ax, T2(b), '#f3d9d0' if k == 'stair' else '#f3e3c4', INK, .18, 4.5); P.shaft_label(T, d, b, 'Stairs '+A.STAIRS[nm] if k == 'stair' else k.capitalize())
    return n, mv
KEY = [('w', GRIDC, None, 'Lift-out ceiling, tiles 600 x 600'), (NOC, 'none', None, 'No ceiling, services open to view'), (LT[0], LT[1], None, 'Light. Type and circuit: electrical'), ('w', SU, None, 'Air outlet 600 x 600, provisional'), (SP, 'none', None, 'Sprinkler head, from the fire set'), ('#efe6c8', GRIDC, None, 'Strip 100 wide for lights and heads in corridors'), ('#f3d9d0', INK, None, 'Stairs'), ('#f3e3c4', INK, None, 'Lift shaft')]
RULE = ['#Grid', f'Room ceilings at {ROOM_H:.2f}, corridor ceilings at {HALL_H:.2f}. Tiles 600 x 600 lie along the longest wall and are centred, so opposite edges are the same width.', 'Corridors 2.60 wide: two tiles on each side of a strip of 0.10 in the middle, edges 0.05. Lights, sprinkler heads, detectors and speakers sit in the strip.', '#Devices', 'Lights are the electrical layout, each moved to the nearest tile.', 'Outlets: one for each 140 L/s of supply and cooling air, first pass of the design basis. Mechanical decides type and number.', 'Sprinkler heads in rooms: the positions of the fire protection set (schedules/F_heads.csv), each moved to the middle of the nearest tile without a light. Fire protection has to check the spacing after the move. Rooms with gas or mist systems have none here.', 'Air goes back through grilles high in the corridor wall, not through the ceiling.', '#Access', 'Every tile lifts out. No luminaire or outlet may be fixed to pipes or ducts.']
def deck_rcp(no, z, clip, title, pdf, sc=None):
    d = DK[z]; w_ = unary_union([clip]+[r.fp.buffer(.3) for r in d.rooms if clip.contains(r.fp.centroid)]).bounds; clip = box(*w_); con = unary_union([d.plate]).intersection(clip); b = T2(con).bounds; sc = sc or pick(b[2]-b[0]+8, b[3]-b[1]+8); s = Sheet(no, title, sc, f'Deck {d.no}, floor level {z:+.2f} m, seen from above', where=(z, con)); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc, z=z); grid(ax, s, VX, VY, VW, VH, ox, oy, sc); T = Tags(ax)
    if z == 0: import arch_garden as Q; clip.intersects(Q.ROOM) and (Q.draw_garden(ax, clip), T.put(*t2((30, 239)), ['Garden, ceiling at', f'+{Q.C:.0f} m'], 8, bg=Q.LAWN), T.put(*t2((-30, 239)), ['Garden'], 8, bg=Q.LAWN))
    n, mv = draw_ceiling(ax, z, clip, T, sc)
    for r in list(T.lost): T.lost.remove(r); P.side_label(T, t2(r.c.coords[0]), [r.id], 6, clear=T2(d.wall))
    T.lost and print('NO PLACE FOR A TAG', no, T.lost); low_ = [r for r in A.under_pond() if clip.contains(r.fp.centroid)] if z == -4 else []; y = s.key(KEY+([('#cfe4ef', '#2b6f94', None, 'Under the pond: ceiling is the structure, no void')] if low_ else []), 566)
    pn = ['#Under the pond', f"The basin hangs into this deck, {A.POND.bounds[2]-A.POND.bounds[0]:.1f} x {A.POND.bounds[3]-A.POND.bounds[1]:.1f} m. {', '.join(r.id for r in low_)} have a ceiling at {', '.join(sorted({f'{r.h:.2f}' for r in low_}))} m. Inside the outline it is the painted structure of {A.BASIN*1000:.0f} mm, with no void and no tiles. Lights there are fixed to it. Ducts, pipes and trays go round.", 'Sprinkler heads inside the outline are not drawn: no pipe can reach them from above. Heads at the walls are needed, fire protection decides.'] if low_ else []
    s.notes(RULE+pn+['#This sheet', ', '.join(f'{v} {k}' for k, v in n.items())+f'. The furthest a light was moved is {mv:.2f} m.'], y-3, size=7.8, width=62); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def typical(no, pdf):
    """one corridor stretch with the rooms on both sides, 1:50"""
    z = 60; d = DK[z]; hot = [r for r in d.rooms if r.type == 'Crew cabin' and r.side == 'starboard']; r = sorted(hot, key=lambda r: r.fp.centroid.y)[len(hot)//2]; c = r.fp.centroid; clip0 = box(c.x-9.5, c.y-13, c.x+6.5, c.y+13); near = [q for q in d.rooms if clip0.contains(q.fp)]; clip = clip0
    s = Sheet(no, 'Ceiling, typical rooms and corridor', 50, f'Deck {d.no}, around {r.id}', where=(z, clip)); b = T2(clip).bounds; w, h = (b[2]-b[0])*20, (b[3]-b[1])*20; X0 = VX+(VW-w)/2; Y0 = 200; ax = s.view(X0, Y0, w, h, b[0], b[1], 50, z=z); T = Tags(ax); n, mv = draw_ceiling(ax, z, clip, T, 50, labels=False)
    for q in near: v = devices(z, q); P.room_label(T, q, [Point(p).buffer(.75 if k == 'lights' and isinstance(v['size'], tuple) else .45) for k in ('lights', 'outlets', 'heads') for p in v[k]], detail=False, sizes=(8, 7), avoid=True)
    draw(ax, T2(clip), 'none', INK, .25, 8); g = _grid(z, r.id); a, b_ = frame(r); C = np.array(r.fp.exterior.coords); e = g[2]; Lu, Lv = np.ptp(C@a), np.ptp(C@b_)
    s.table(40, 180, [('Room', 20, 'l'), ('Type', 40, 'l'), ('Size, m', 34, 'l'), ('Edge tiles, m', 34, 'l'), ('Lights', 60, 'l'), ('Outlets', 20, 'r'), ('Heads', 20, 'r')], [[q.id, q.type, ' x '.join(f'{v:.2f}' for v in (np.ptp(np.array(q.fp.exterior.coords)@frame(q)[0]), np.ptp(np.array(q.fp.exterior.coords)@frame(q)[1]))), ' and '.join(f'{v:.2f}' for v in _grid(z, q.id)[2]) if tiled(q) else 'no ceiling', f"{len(v['lights'])} x {v['type']} {v['name']}", len(v['outlets']) or '', len(v['heads']) or ''] for q in near for v in [devices(z, q)]][:22], 7.2, head='Rooms on this sheet'); y = s.key(KEY, 566); s.notes(RULE, y-3, size=7.8, width=62); s.bar(36, 22, 50); s.bow(200, 24); s.save(pdf)
def jobs():
    Z = {8: 60, 12: 44}; g = [r for r in DK[0].rooms if r.area == 'Equator gallery' and r.side == 'starboard' and 195 < r.fp.centroid.y < 300]; u = unary_union([r.fp for r in g]).bounds
    return [('A-701', typical, ('A-701',))]+[(f'A-7{n:02d}', deck_rcp, (f'A-7{n:02d}', z, box(-200, 0, 200, 600), f'Ceiling plan, deck {n}')) for n, z in Z.items()]+[('A-724', deck_rcp, ('A-724', -4, box(-56, 180, 56, 281), 'Ceiling plan, deck 24, middle'))]+[('A-723A', deck_rcp, ('A-723A', 0, box(-56, 180, 56, 281), 'Ceiling plan, deck 23, middle')), ('A-723B', deck_rcp, ('A-723B', 0, box(u[0]-4, u[1]-2, u[2]+2, u[3]+2), 'Ceiling plan, deck 23, starboard gallery'))]
