"""A-8xx: life safety. Walks measured exactly inside the corridors, dead ends, stairs, pressure compartments, pods and shelters. Red does not meet a limit, magenta is proposed."""
import functools, itertools, networkx as nx, arch_data as A, arch_plan as P, basis as B, route; from sheet import *; from arch_plan import Tags, side_label; from collections import Counter, defaultdict
from arch_plan import adim
RED, PROP, OK = '#d0202e', '#b0189a', '#0f7a4a'; TINT = ['#dcebf7', '#e6f3dc', '#fdf1d3', '#eee3f4', '#dff3f1', '#f7e6dc', '#e9e9e0', '#e2e6f8']; BUILT = '#1f4e9c'; SEATS, SEATS_FWD, SEATS_AFT = 528, 408, 120; PODS = (4, 6)                # decided 31 December: seats in all, forward and aft; pods in one pod room and seats in one pod, from the 3D model of the room
GIVEN_UP = {68: [(-14.25, 222.83), (14.25, 222.83)]}          # PD-06-9 and PD-06-10: the ship model finds no place for them at the crossing, y 217.8 to 229.8. The three zones of the tower fore of y 199 join
SEALED = {68: ['06TS03', '06TP03', '06TC06', '06TC08', '06TC21', '06TC10']}          # so these rooms at the crossing get a pressure door each and leave the zone: it stays under COMP. Captain, 31 December
COMP, SPINE_ = 2000., 120.                 # m2: largest pressure compartment we aim for; m: longest stretch of the spine between two pressure doors. Both are proposals, the basis gives no number
STAIR_W, DOOR_W = 7.6, 5.0                 # mm of clear width for each person, NFPA 101 table 7.3.3.1
capacity = lambda: int(P.stair_geo()['w']*1000/STAIR_W)
def FAR(i):
    """walk from the farthest place in a furnished room to a stair, measured in the 3D model"""
    import arch_routes as RT; return RT.data()['rooms'].get(i)
def hall_note(m, *names):
    import arch_routes as RT; q = RT.hall(*names)
    if names[0].startswith('oxygen'): import arch_out as OU; return f'{m}: '+OU.REFNOTE()
    return f"{m}: {q['safe']:.0f} m to a stair or refuge, {q['stair']:.0f} m to a stair alone."
def _along(g, p, q): return nx.shortest_path(g, p, q, weight='length')
@functools.lru_cache(None)
def pressure(z):
    """-> (doors [(point, direction across, half width)], compartments [(polygon of the corridor, [room ids], m2)]). Cuts are chosen one by one, or two by two on a ring, to divide the largest compartment most evenly"""
    d = DK[z]
    if not d.paths: return [], []
    if d.hall.area < 400: 
        ids = lambda q: [] if z == -60 else [r.id for r in d.rooms if r.door and q.distance(Point(r.door[0])) < 1.]; return [], [(q, ids(q), q.area+sum(r.fp.area for r in d.rooms if r.id in ids(q))) for q in polys(d.hall) if q.area > 1.]          # hangar deck: short corridors, nothing to divide
    g = route.net(z); tap = g.graph['tap']; block = unary_union([q['poly'].buffer(.45) for q in d.doors if q['poly'] is not None]+([box(-3, v-m, 3, v+m) for v, m in [(q['p'][1], 1.3) for q in BA_().doors()]+[(w[1], w[2]/2+.4) for w in BA_().windows()]] if z == 0 else [])); ar = {r.id: r.fp.area for r in d.rooms}; cand = {}
    for a, b in g.edges:
        L = math.dist(a, b)
        if L < 1.: continue
        t = np.subtract(b, a)/L; n = np.array((-t[1], t[0])); best = None
        for k in np.linspace(.4, L-.4, max(2, int(L/.5)+1)):
            p = np.add(a, t*k); ln = LineString([p-n*4, p+n*4]).intersection(d.hall); ln = min(getattr(ln, 'geoms', [ln]), key=lambda q: q.distance(Point(p)))
            if ln.length > 4.6 or ln.length < 2.4 or ln.buffer(.2).intersects(block): continue
            if best is None or abs(k-L/2) < best[0]: best = (abs(k-L/2), tuple(p), tuple(n), ln.length/2)
        if best:
            cand[a, b] = [best[1:]]
            if L > 40: cand[a, b] = [(tuple(np.add(a, t*k)), tuple(n), best[3]) for k in np.arange(10, L-9, 10) if not LineString([np.add(a, t*k)-n*1.3, np.add(a, t*k)+n*1.3]).buffer(.2).intersects(block)] or cand[a, b]
    size = defaultdict(float)
    for i, n in tap.items(): size[n] += ar.get(i, 0)
    def comps(cuts):
        h = nx.Graph(); by = defaultdict(list); [by[e].append(p) for e, p in cuts]
        for a, b in g.edges:
            c = sorted(by.get((a, b), []), key=lambda p: math.dist(a, p[0])); prev = a
            for i, p in enumerate(c): m = ('c', a, b, i, 0); m2 = ('c', a, b, i, 1); h.add_edge(prev, m, w=math.dist(prev if not isinstance(prev[0], str) else c[i-1][0], p[0])); h.add_node(m2); prev = m2
            h.add_edge(prev, b, w=math.dist(prev if not isinstance(prev[0], str) else c[-1][0], b))
        return [(sum(size[n] for n in c if not isinstance(n[0], str))+2.6*sum(w for *_, w in h.subgraph(c).edges(data='w')), c) for c in nx.connected_components(h)]
    cuts = []; flat = [(e, p) for e, v in cand.items() for p in v]
    if z == 0:                                    # the spine first, at equal steps
        ys = [q['p'][1] for q in d.doors if q['kind'] == 'stair']; y0, y1 = max(y for y in ys if y < 0)+10, min(y for y in ys if y > 0)-14; k = math.ceil((y1-y0)/SPINE_)
        for i in range(k+1): y = y0+(y1-y0)*i/k; q = [(e, p) for e, p in flat if abs(p[0][0]) < 12 and abs(p[0][1]-y) < 25]; q and cuts.append(min(q, key=lambda c: abs(c[1][0][1]-y)+3*abs(c[1][0][0])*(-150 < y < 150)))
    if z == 0: G_ = A.corridor_gates(); cuts = [c for c in cuts if not G_[0]-12 < c[1][0][1] < G_[1]+12]          # the two gates of the jump drive hall do it there
    if A.bulkheads(z): cuts = [(e, p) for e, p in cuts if p[0][1] < 140]+[(None, q[:3]) for q in A.bulk_doors(z)]          # decks 23 and 24: the lines are fixed in the plan
    for _ in range(0 if A.bulkheads(z) else 16):
        C = comps(cuts); top = max(C, key=lambda c: c[0])
        if top[0] <= COMP and len(C) >= (2 if len(d.rooms) > 20 else 1): break
        real = {n for n in top[1] if not isinstance(n[0], str)}; near = [c for c in flat if c not in cuts and (c[0][0] in top[1] or c[0][1] in top[1])]; base = len(C); best = None
        for cs in itertools.chain(((c,) for c in near), itertools.combinations(near[::max(1, len(near)//45)], 2)):
            N = comps(cuts+list(cs))
            if len(N) <= base: continue
            es = {c[0] for c in cs}; mine = [c[0] for c in N if c[1] & real or any(isinstance(n[0], str) and (n[1], n[2]) in es for n in c[1])]; sc = max(mine)+150*len(cs)+max(0, 200-min(mine))*4
            if best is None or sc < best[0]: best = (sc, cs)
        if best is None or best[0] > top[0]+100: break
        cuts += list(best[1])
    D_ = [p for _, p in cuts if not any(math.dist(p[0], g) < .5 for g in GIVEN_UP.get(z, ()))]; D_ = sorted(D_, key=lambda p: (round(p[0][1]), round(p[0][0], 1))); bars = unary_union([LineString([np.subtract(p, np.multiply(n, w+.2)), np.add(p, np.multiply(n, w+.2))]).buffer(.15, cap_style=2) for p, n, w in D_]) if D_ else Polygon(); bars = unary_union([bars, *[box(-3, y-.15, 3, y+.15) for y in A.corridor_gates()]]) if z == 0 else bars; H = [q for q in polys(d.hall.difference(bars)) if q.area > 1.]; out = [[q, [], q.area] for q in H]
    inl = {id(q) for q, _ in A.in_line(z)}; done = set()          # a room with doors on both sides of a bulkhead belongs to the side of the door that is not in the bulkhead
    for q in sorted((q for q in d.doors if q['kind'] == 'room'), key=lambda q: id(q) in inl):
        if q['room'] not in done: done.add(q['room']); k = min(range(len(H)), key=lambda i: H[i].distance(Point(q['p']))); q['room'] in ar and q['room'] not in SEALED.get(z, ()) and q['room'] not in out[k][1] and (out[k][1].append(q['room']), out[k].__setitem__(2, out[k][2]+ar[q['room']]))
    return D_, [tuple(o) for o in out]
@functools.lru_cache(None)
def side_walks(z):
    """longest walk when a pressure door also counts as a way out into the next compartment (horizontal exit): (m, room, rooms over the limit)"""
    D_, C = pressure(z); ex = []
    for p, n, w in D_: t = np.array((-n[1], n[0])); ex += [tuple(np.add(p, t*.2)), tuple(np.add(p, t*-.2))]
    return A.Walk(z, ex).out(True) if DK[z].paths else {}
def between(z):
    """rooms with doors into two pressure compartments"""
    H = [q[0] for q in pressure(z)[1]]; c = defaultdict(set); [c[q['room']].add(min(range(len(H)), key=lambda i: H[i].distance(Point(q['p'])))) for q in DK[z].doors if q['kind'] == 'room' and H]; return sorted(i for i, s in c.items() if len(s) > 1)
def fixed(z, p): return next((q[3] for q in A.bulk_doors(z) if math.dist(q[0], p) < .5), None)
def side_exits(z, ids=None):
    w = {i: v for i, v in side_walks(z).items() if ids is None or i in ids}; return (max(((v[0], i) for i, v in w.items()), default=(0, ''))+(sum(v[0] > B.WALK_MAX for v in w.values()),))
bars = lambda z: [LineString([np.subtract(p, np.multiply(n, w)), np.add(p, np.multiply(n, w))]) for p, n, w in pressure(z)[0]]
def seats(): r = [r for r in A.ROOMS() if r.type == 'Escape pods']; return r, len(r)*PODS[0]*PODS[1]
def shelters(): r = [r for r in A.ROOMS() if r.type == 'Storm shelter']; return r, sum(A.people(q) for q in r)
def load_of(z, part=None): return sum(A.people(r) for r in DK[z].rooms if part is None or part(r))+(A.GARDEN['people'] if z == 0 and (part is None or part.__name__ == 'fwd') else 0)
def stairs_of(z, clip=None): return sorted({A.stair_name(q['p']) for q in DK[z].doors if q['kind'] == 'stair' and (clip is None or clip.contains(Point(q['p'])))})
NET, STAND = 1.40, .65          # m2 a person, NFPA 101 table 7.3.1.2: tables and chairs, standing
def load_factor():
    """rooms for meeting, eating and teaching with one door that would hold more than 50 people at NET"""
    n = Counter(e['room'].id for z in DK for e in A.doors(z) if e['room'] is not None); T_ = ('Mess hall', 'Lounge', 'Observation room', 'Briefing room', 'Training room', 'Market hall', 'Club room', 'Music room', 'Pilot mess', 'Sports hall', 'Winter garden', 'Corner lounge', 'Reading room')
    return [(r, int(r.fp.area/NET)) for r in A.ROOMS() if r.type in T_ and n[r.id] < 2 and r.fp.area/NET > 50]
def apart():
    """decks whose stairs stand closer than a third of the diagonal of the part they serve: [(deck, m, needed)]"""
    out = []
    for z, d in sorted(DK.items(), reverse=True):
        for g in polys(d.hall):
            S_ = [q['p'] for q in d.doors if q['kind'] == 'stair' and g.distance(Point(q['p'])) < 1.]
            if len(S_) < 2: continue
            a = unary_union([g]+[r.fp for r in d.rooms if r.door and g.distance(Point(r.door[0])) < 1.]).convex_hull; c = list(a.exterior.coords); D_ = max(math.dist(p, q) for p in c for q in c); m = max(math.dist(p, q) for p in S_ for q in S_)
            if m < D_/3: out.append((d.no, m, D_/3))
    return out
@functools.lru_cache(None)
def deck_rows():
    L = A.life(); out = []
    for no, z, nm, c in A.plan_sheets(800):
        d = DK[z]; R_ = [r for r in d.rooms if c.contains(r.fp.centroid)]; ids = {r.id for r in R_}; l = L.get(z, dict(now={}, dead=[])); now = {i: v for i, v in l['now'].items() if i in ids}; far = {i: FAR(i) for i in ids if FAR(i) is not None}; ppl = sum(A.people(r) for r in R_)+(A.GARDEN['people'] if z == 0 and nm == 'forward' else 0); st = stairs_of(z, c); m = max((v[0] for v in now.values()), default=0); dd = [q for q in l['dead'] if c.contains(Point(q[1]))]
        cp_ = [g for g in polys(d.hall.intersection(c)) if g.area > 5]; lone_ = [(g, S_[0], [r for r in R_ if r.door and g.distance(Point(r.door[0])) < 1.]) for g in cp_ for S_ in [sorted({A.stair_name(q['p']) for q in d.doors if q['kind'] == 'stair' and g.distance(Point(q['p'])) < 1.})] if len(S_) == 1]          # parts of the deck with one stair only
        sh_ = [(a, *max(((x, i) for x, i in [(b_, k)] if i in ids), default=(0, '')), o, u) for a, b_, k, o, u in l.get('shut', []) if a[7:] in st]
        out.append(dict(lone=[l_ for l_ in lone_ if l_[2] or len(st) == 1], shut=sh_, no=no, z=z, nm=nm, clip=c, rooms=len(R_), people=ppl, stairs=st, walk=m, over=sum(v[0] > B.WALK_MAX for v in now.values()), far=max(far.values(), default=0), farover=sum(v > B.WALK_MAX for v in far.values()), fars=far, dead=dd, now=now, nostair=sorted(ids & {r.id for r in R_ if r.door}-set(now)) if z != -60 else []))
    return out
def deck_plan(no, z, nm, c, pdf):
    d = DK[z]; q = next(q for q in deck_rows() if q['no'] == no); import arch_halls as HL, arch_veh as VE, arch_stores as ST, arch_routes as RT, arch_tanks as TK, arch_props as PR, arch_bays as BA; veh = z == VE.Z; con = unary_union([d.plate, *[r.fp for r in d.rooms], *TK.shown(z)]).intersection(c); aft = z == 0 and nm != 'forward'; b = T2(unary_union([con, HL.AFT]) if aft else unary_union([con, unary_union([VE.ALL_, ST.DECK29])]) if veh else con).bounds; w, h = b[2]-b[0]+8, b[3]-b[1]+8; sc = pick(w, h); s = Sheet(no, f'Life safety plan, deck {d.no}', sc, f'Floor level {z:+.2f} m'+(f', {nm}' if nm else ''), where=(z, unary_union([VE.ALL_, ST.DECK29]) if veh else con.buffer(1.5).buffer(-1.5).simplify(.5))); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc, z=z); grid(ax, s, VX, VY, VW, VH, ox, oy, sc); T = Tags(ax); cl = lambda g: T2(g.intersection(c)); m_ = ax.mm
    draw(ax, cl(G.hull(z)), '#faf9f6', '#8a8f94', .35, 1); D_, C = pressure(z); by = {r.id: r for r in d.rooms}; col = {}
    for i, (g, ids, a) in enumerate(sorted(C, key=lambda k: (-k[0].centroid.y, k[0].centroid.x))): f = TINT[i % len(TINT)]; draw(ax, cl(g), f, 'none', 0, 1.6); [draw(ax, cl(by[j].fp), f, 'none', 0, 1.6) for j in ids]
    for r in d.rooms:
        if not any(r.id in k[1] for k in C): draw(ax, cl(r.fp), 'w', '#8a8f94', .35, 1.6)
    if z == 0:
        import arch_garden as Q
        if c.intersects(Q.ROOM): draw(ax, cl(Q.ROOM.difference(d.plate)), Q.LAWN, INK, .25, 1.5); draw(ax, cl(Q.WATER), Q.WATERC, '#3d86ad', .13, 1.55); [draw(ax, cl(p.difference(d.plate)), Q.PATHC, 'none', 0, 1.52) for p in Q.PATH]
    if z in (0, -4): HL.draw_deck(ax, z, unary_union([c, HL.AFT.buffer(8)]) if aft else c, T); import arch_fab as FB; FB.draw_deck(ax, z, c, T)
    if veh:
        VE.draw_deck(ax, z, c, T)
    TK.draw_deck(ax, z, c, T, 7); aft and BA.draw_deck(ax, T, 7)
    if aft: JP = __import__('arch_jump'); JP.draw_deck(ax, T); [draw(ax, T2(g.intersection(JP.HALL)), TINT[i % len(TINT)], 'none', 0, 3.15) for i, (g, ids, a) in enumerate(sorted(C, key=lambda k: (-k[0].centroid.y, k[0].centroid.x))) if g.intersects(JP.HALL)]
    W_ = A.walls(z); hr = {'W3': '#a3231c', 'W2': '#e08a2b', 'W4': '#e08a2b', 'H1': '#2a333b', 'W1': '#b6bec4', 'PB1': P.PB1C, 'V0': P.V0C}; [draw(ax, cl(g), hr[k], 'none', 0, 4) for k, g in W_.items()]; over = {i for i, v in q['now'].items() if v[0] > B.WALK_MAX} | set(q['nostair']); [draw(ax, cl(by[i].fp.buffer(-.02)), 'none', RED, .35, 4.5) for i in over]; [draw(ax, cl(by[i].fp), '#f6b9b4', 'none', 0, 1.7) for i in over]
    for e in A.doors(z):
        p = e['q']['poly']
        if p is not None and c.contains(Point(e['q']['p'])): draw(ax, T2(p), 'w', '#5b6670', .13, 4.2)
    P.draw_links(ax, z, c, T)
    for n, k, b_ in d.shaft:
        if c.contains(b_.centroid): draw(ax, T2(b_), '#bfe5cf' if k == 'stair' else '#eceff1', OK if k == 'stair' else '#8a959f', .35, 4.6); P.shaft_label(T, d, b_, 'Stairs '+A.STAIRS[n] if k == 'stair' else k.capitalize())
    for r in d.rooms:
        if r.type in ('Escape pods', 'Storm shelter') and c.contains(r.fp.centroid): draw(ax, T2(r.fp.buffer(-.15)), 'none', OK, .5, 4.7)
    PR.draw(ax, z, c, T, sc); RT.draw_safe(ax, T, None, z=(z-.5, z+PITCH-.5), fs=6.5, clip=unary_union([c, HL.AFT.buffer(8)]) if aft else c)
    if aft: P.lobby_view(s, d, 1)
    bar_ = [(i, b_) for i, b_ in enumerate(bars(z)) if c.contains(b_.centroid)]
    [line(ax, [t2(x) for x in l_.coords], P.PBC, 1.1, 6.2) for _, l_ in A.bulk_steps(z) if c.contains(l_)]
    for nm_, l_ in A.bulkheads(z):
        l_ = l_.intersection(c)
        for l_ in getattr(l_, 'geoms', [l_]):
            if l_.length > 1: line(ax, [t2(x) for x in l_.coords], P.PBC, .8, 6.2, (0, (10, 2.5, 2, 2.5)))
    pc = lambda i: BUILT if fixed(z, pressure(z)[0][i][0]) else PROP          # built in the 3D model, or our proposal
    for i, b_ in bar_: line(ax, [t2(x) for x in b_.coords], pc(i), .9, 7); T.used.append(T2(b_.buffer(.3*m_+.05)))
    def way(v, c_, lw, zz, ls='-'): pts = [t2(x) for x in v[2]]; line(ax, pts, c_, lw, zz, ls) if len(pts) > 1 else None
    if q['now']:
        wi = max(q['now'], key=lambda i: q['now'][i][0]); v = q['now'][wi]; way(v, RED if v[0] > B.WALK_MAX else OK, .45, 6.5)
    g, _ = A.corridor_net(z) if d.paths else (None, None)
    for L_, a, e in q['dead']:
        try: line(ax, [t2(x) for x in _along(g, a, e)], RED, 1.1, 5.2, (0, (2, 1.2)))
        except Exception: line(ax, [t2(a), t2(e)], RED, 1.1, 5.2, (0, (2, 1.2)))
        side_label(T, t2(e), [f'Dead end {L_:.0f} m'], 7, RED, clear=LineString([t2((e[0], e[1]-9)), t2((e[0], e[1]+9))]).buffer(.6*T.mm) if z == PITCH else None)
    for i, b_ in bar_: side_label(T, t2(b_.interpolate(.5, True).coords[0]), [A.bulk_tag(z, i)], 6, pc(i), reach=(4, 6, 9, 13, 18, 25, 34))
    if z == 0 and nm == 'forward': T.put(*t2((-17, 217)), ['Garden', f"{A.GARDEN['people']} people, 4 ways out"], 7, bg=None); [ax.plot(*t2(p), marker='o', ms=4, c=OK, zorder=8) for _, p, _ in A.garden_ways()]
    small = []
    for r in sorted((r for r in d.rooms if c.contains(r.fp.centroid)), key=lambda r: r.fp.area):
        v = q['now'].get(r.id); more = [f'{A.people(r):.0f} '+('person' if A.people(r) == 1 else 'people') if A.people(r) else '-', (f'{v[0]:.0f} / '+(f'{FAR(r.id):.0f} m' if FAR(r.id) is not None else '-')) if v else ('no stair' if r.id in q['nostair'] else '-')]
        if r.type == 'Escape pods': more[0] = f'{PODS[0]*PODS[1]} seats'
        if r.type == 'Storm shelter': more[0] = f'{A.people(r)} places'
        more = [m for m in more if m != '-'] or ['0 people']; P.room_label(T, r, (), c=RED if r.id in over else INK, more=more)
    lost, T.lost = T.lost, []
    for r in lost:
        if hasattr(r, 'id') and not side_label(T, t2(r.c.coords[0]), [r.id], 6, clear=T2(d.wall)): T.lost.pop(); side_label(T, t2(r.c.coords[0]), [r.id], 6, reach=(4, 5, 6, 8, 10, 12, 15, 18, 22, 30, 38))
    T.lost += [r for r in lost if not hasattr(r, 'id')]
    T.lost and print('NO PLACE FOR A TAG', no, T.lost)
    y = s.key([(TINT[0], 'none', None, 'Pressure compartment, one tint each'), ('#a3231c', 'none', None, f"Wall {A.hours(B.FIRE_WALL['riser'])}, doors 90 min"), ('#e08a2b', 'none', None, f"Wall {A.hours(B.FIRE_WALL['corridor'])}, doors 45 min"), ('#f6b9b4', RED, None, f'Over {B.WALK_MAX:.0f} m from the door to a stair'), ('#bfe5cf', OK, None, 'Stair'), ('w', OK, None, 'Pod room or storm shelter'), *PR.keys(z, c), *([('line', '#c0392b', '-', 'Door that leads farther in', 1.5)] if z == 0 and not c.contains(Point(0, 300)) else []), *(RT.KEYS() if RT.on((z-.5, z+PITCH-.5), unary_union([c, HL.AFT.buffer(8)]) if aft else c) else []), *([(P.PB1C, 'none', None, 'Wall PB1, pressure bulkhead')] if W_['PB1'].intersection(c).area > 1 else []), *([(P.V0C, 'none', None, 'Closed void, not a wall')] if W_['V0'].intersection(c).area > .3 else []), *([('line', P.PBC, (0, (6, 1.5, 1.2, 1.5)), 'Pressure bulkhead, fixed in the plan', .8)] if A.bulkheads(z) and nm != 'spine and aft lifts' else []), *([('line', BUILT, '-', 'Pressure door in the corridor, 3D model', .9)] if any(pc(i) == BUILT for i, _ in bar_) else []), *([('line', PROP, '-', 'Pressure door in the corridor, proposed', .9)] if any(pc(i) == PROP for i, _ in bar_) else []), ('line', RED if q['walk'] > B.WALK_MAX else OK, '-', 'Longest walk from a room door', .45), *([('line', RED, (0, (2, 1.2)), 'Dead end over the limit', 1.1)] if q['dead'] else [])], 566)
    ns = len(q['stairs']); cp = capacity(); L_ = ['#People', 'No ordinary rooms on this deck. The basis gives no number of people for the halls.' if not q['rooms'] else f"{q['people']} on this sheet if every room is in full use. Aboard are at most {B.PEAK_ABOARD}.", '#Stairs', (f"Stairs {', '.join(q['stairs'])}. Each takes {cp} people ({STAIR_W} mm each), together {ns*cp}. "+(f"With one closed, {(ns-1)*cp} are left for {q['people']}: "+('enough.' if (ns-1)*cp >= q['people'] else 'not enough.') if ns > 1 else ('Only one stair: if it is closed there is no other way out. Two are needed.'))) if ns else 'No stair on this sheet.', '#Walks', (f"From the room door: longest {q['walk']:.0f} m, limit {B.WALK_MAX:.0f} m. "+(f"{q['over']} of {len(q['now'])} rooms are over the limit: {', '.join(f'{i} {v[0]:.1f} m' for i, v in sorted(q['now'].items()) if v[0] > B.WALK_MAX)}." if q['over'] else 'All rooms are inside the limit.')+f" From the farthest corner: longest {q['far']:.0f} m, {q['farover']} rooms over {B.WALK_MAX:.0f}. The limit of the design basis is for the walk from the door.") if q['now'] else 'No room here opens on a corridor with a stair.' if z != -60 else f"Stairs F at the aft corridor, stairs A in the Ready room, stairs D in the passage through the workshop. Longest walk to a stair, from the farthest place, in the 3D model: {max(q['fars'].values()):.0f} m in {max(q['fars'], key=q['fars'].get)}. Limit {B.WALK_MAX:.0f} m."]
    import arch_ways as WY
    if z in WY.DECKS: w_ = WY.built()['walk'][z]; L_ += [f"Stairs T stand at the aft end of decks 6 to 10, A-839."+(f' Without them the longest walk from a door would be {w_[3]:.0f} m.' if w_[3] > w_[0]+1 else '')]
    X_ = [x for x in q['shut'] if x[3] or x[4]] if nm != 'spine and aft lifts' else []
    if X_: L_ += ['#One stair closed']+[f"{a}: longest walk {b_:.0f} m, {o} rooms over the limit"+(f", {len(u)} rooms reach no other stair along a corridor" if u else '')+'.' for a, b_, k, o, u in sorted(X_, key=lambda x: (-len(x[4]), -x[1]))[:4]]
    if z == -52: tc = A.through_control(); X_ = next(x[4] for x in q['shut'] if x[0] == 'Stairs D'); L_ += [f"With stairs D closed the forward rooms can only be left through Flight control: {', '.join(f'{i} {tc[i]:.0f} m' for i in X_)}. Over the limit: {', '.join(i for i in X_ if tc[i] > B.WALK_MAX) or 'none'}. Flight control is locked and holds a clean room, so this is not a way out yet."]
    for g_, st_, rs_ in q['lone'] if z != -60 else ():
        if len(q['stairs']) > 1: L_ += [f"The part of this deck with stairs {st_} ({len(rs_)} rooms, {sum(A.people(r) for r in rs_)} people) has no second stair."]
    if q['nostair']: L_ += [f"No way to a stair along a corridor: {', '.join(q['nostair'])}. They are reached through another room."]
    L_ += [f"Dead ends over {B.DEAD_END:.0f} m: "+', '.join(f'{x[0]:.0f} m' for x in q['dead'])+'.'] if q['dead'] else [f'No dead end over {B.DEAD_END:.0f} m.']
    here = [k for k in C if c.contains(k[0].representative_point()) and k[2] > 20]
    if here: sx = side_exits(z, {r.id for r in d.rooms if c.contains(r.fp.centroid)}); lo_, hi_ = min(k[2] for k in here), max(k[2] for k in here); L_ += ['#Pressure compartments', (f'{len(here)} compartments, {lo_:,.0f} to {hi_:,.0f} m². ' if len(here) > 1 else f'One compartment, {hi_:,.0f} m². ')+(f'{len(bar_)} pressure doors, normally open, shut when the pressure drops.' if bar_ else 'No pressure door inside it.')]+(['The hangar bays open to space. Each is a compartment of its own, and every door to it must be a pressure door. The 3D model has them at the four corridor ends, at stairs A and D and in the passage of stairs D (A-617). Four openings from the Ready room and the workshop to the bays still have none.'] if any('Hangar bay' in r.type for r in d.rooms) else [])+([f'If these doors also hold fire for 2 h, they count as ways out into the next compartment. Then the longest walk is {sx[0]:.0f} m and {sx[2]} rooms stay over the limit.'] if len(bar_) and sx[0] else [])
    big = [r for r in d.rooms if c.contains(r.fp.centroid) and A.people(r) > 49 and sum(e['room'] is r for e in A.doors(z)) < 2]
    if big: L_ += ['#Second door needed', ', '.join(f'{r.id} {r.type}, {A.people(r)} people' for r in big)+'. One door only.']
    H_ = []; big_ = RT.data()['halls']
    if veh: H_ = [hall_note('Vehicle hold', 'vehicle holdS', 'vehicle holdP'), hall_note('Cold store', 'cold store'), hall_note('Seed vault', 'seed vault'), hall_note('Fore stores', 'fore stores')]
    if z == TK.F: H_ = [hall_note('Water tanks', *[n for n in big_ if n.startswith('water')]), hall_note('Fabrication hall', 'fabrication hall'), hall_note('Cargo hold', 'cargo hold')]
    if z == TK.PL['up'][0]: H_ = [hall_note('Upper engine plant', 'upper engine plant'), hall_note('Tunnel in the shield tank, deck 13', 'shield tank tunnel')]
    if z == TK.PL['low'][0]: H_ = [hall_note('Lower engine plant', 'lower engine plant'), hall_note('Coolant cistern', 'cistern')]
    if z == -4 or (z == 0 and nm == 'forward'): H_ = [hall_note('Cargo wells', *[n for n in big_ if n.startswith('cargo well')])]+([hall_note('Entry pits of the fabrication hall', 'fabrication pitS', 'fabrication pitP'), hall_note(f"Garden, {A.GARDEN['people']} people, four openings and two refuges", 'gardenS', 'gardenP'), hall_note('Sensor bays', 'sensor bayS', 'sensor bayP')] if z == 0 else [])
    if aft: H_ = [hall_note('Reactor hall', 'reactor hall'), hall_note('Engine halls', 'engine hallS', 'engine hallP'), hall_note('Heat exchanger halls', *sum(ST.R_HEAT.values(), [])), hall_note('Spine cargo bays', 'spine cargo baysS', 'spine cargo baysP'), hall_note('Nacelle drives', 'nacelle driveS', 'nacelle driveP'), hall_note('Propellant halls', 'propellant hallS', 'propellant hallP'), hall_note('Oxygen rooms, decks 17 and 32', 'oxygen room, upper', 'oxygen room, lower'), hall_note('Jump drive hall', 'jump drive'), hall_note('Energy stores', 'energy storeS', 'energy storeP'), 'Gates HD-23-5 and HD-23-6 of the jump drive hall part the corridor too. While the store charges they are locked: ways out on A-299D.', f'The {len(BA.doors())} doors to the cargo bays are pressure doors, their windows are not: the pressure doors of the corridor hold only if both do.']
    if z == -8: H_ = [hall_note('Sensor bays', 'sensor bayS', 'sensor bayP')]
    if H_: L_ += ['#Big halls, longest walks', *H_, f'Limit {B.WALK_MAX:.0f} m to a stair or a refuge. Schedule A-607, refuges A-608.']
    s.notes(L_+['Room tags: number, people, walk to the nearest stair from the room door / from the farthest corner of the furnished room.'+(' A room has the tint of the corridor its door opens on, also where that door stands in a bulkhead.' if A.bulkheads(z) else '')], y-3, size=7.8, width=62); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def cut_rooms(z):
    """rooms that a fixed bulkhead line runs through: [(bulkhead, room)]"""
    return [(nm, r) for nm, l in A.bulkheads(z) for r in DK[z].rooms if r.fp.buffer(-.05).intersection(l).length > .5]
def bulk_points():
    O = []; c = [(DK[z].no, nm, r) for z in DK for nm, r in cut_rooms(z)]; big_ = [(DK[z].no, k[2]) for z in (0, -4) for k in pressure(z)[1] if k[2] > COMP]; two = [i for z in DK for i in between(z)]
    if c: O.append((f"The fixed bulkhead lines run through {len(c)} rooms: {', '.join(f'{r.id} ({nm})' for _, nm, r in c)}", 'The line has to step to the next party wall there, or the party wall has to move onto the line', 'Lead, structural'))
    if big_: O.append((f"{len(big_)} compartments on decks 23 and 24 are over {COMP:,.0f} m², the largest {max(a for _, a in big_):,.0f} m²", 'They follow from the fixed lines. Our 2,000 m² is only a proposal', 'Lead, life support'))
    if two: O.append((f"{len(two)} rooms have doors into two pressure compartments: {', '.join(two)}", 'The door in the bulkhead has to be a pressure door, or people carry the leak through the room', 'Lead'))
    il = [(DK[z].no, q, nm) for z in (0, -4) for q, nm in A.in_line(z)]
    if il: O.append((f"{len(il)} room doors stand in a pressure bulkhead ({', '.join(f'{n} on deck {k}' for k, n in sorted(Counter(k for k, _, _ in il).items()))})", 'They have to be pressure doors, now they are ordinary sliding doors', 'Lead'))
    return O
def open_points():
    """[(item, why, decision needed from)] everything that does not work, with numbers from the calculations"""
    import arch_details as Dd, arch_layout as Y, arch_sections as Sx, arch_garden as Q; L = A.life(); D_ = deck_rows(); g, rows, qq = Dd.stair_check(); gl = Dd.glass(); O = []; add = lambda *a: O.append(a); pods, st = seats(); sh, sc = shelters()
    import arch_routes as RT, arch_ways as WY, arch_props as PR; bad = [q for q in D_ if q['over']]; al = [(i, v[0]) for q in D_ for i, v in q['now'].items() if v[0] > B.WALK_MAX]; fr = [v for v in RT.data()['rooms'].values() if v > B.WALK_MAX]; fd = Counter(i[:2] for i, v in RT.data()['rooms'].items() if v > B.WALK_MAX)
    add(f"LIFE SAFETY: {len(fr)} rooms are over {B.WALK_MAX:.0f} m from their farthest corner to a stair", f"That walk counts: decided 31 December. Round the furniture in the 3D model: decks {', '.join(f'{int(k)} ({n})' for k, n in sorted(fd.items()))}, longest {max(fr):.0f} m. A-843 has a measured way out for every room but 06TK02 (60.1 m, new), accepted by the Captain, and none needs stairs Q (A-842, study). schedules/A_model_changes.csv lists them for the 3D model. From the door {'no room is over' if not al else ', '.join(f'{i} {v:.1f} m' for i, v in sorted(al))+' are over'}", 'Lead, modeller, structure')
    [add(f'Deck {DK[h].no}: a closed pocket of {p.area:.0f} m² beside stairs Q has no door', f'x {p.bounds[0]:.1f} to {p.bounds[2]:.1f}, y {p.bounds[1]:.1f} to {p.bounds[3]:.1f}, A-250. Give it to a tank room, or use it as a shaft', 'Modeller') for h, p in A.pockets()]; hb = [(i, v) for i, v in RT.data()['rooms'].items() if i[:2] == '38' and v > B.WALK_MAX]; hb and add(f"Hangar deck: {len(hb)} rooms over {B.WALK_MAX:.0f} m, up to {max(v for _, v in hb):.0f} m to a stair, and no refuge", f"{', '.join(f'{i} {v:.0f} m' for i, v in sorted(hb))}. The other halls have refuges, the hangar has none", 'Lead, modeller')
    one = [(DK[q['z']].no, q['nm'], s_, sum(A.people(r) for r in rs)) for q in D_ if q['z'] != -60 for g_, s_, rs in q['lone']]; one and add('Only one stair: '+', '.join(f"deck {a}"+(f' {b_}' if b_ else '')+f' (stairs {s_}'+(f', {p_} people)' if p_ else ')') for a, b_, s_, p_ in one), 'Two ways out of every storey are usual: to be checked against the code (NFPA 101)', 'Lead')
    dd = [(DK[q['z']].no, x[0]) for q in D_ for x in q['dead']]; add('Dead ends over 15 m: '+', '.join(f'deck {a} {b:.0f} m' for a, b in dd), 'On deck 23 the two of 18 m end beside the garden: a door into it opens them. The others there end at the reactor hall doors. On deck 22 the corridors to the two water tanks have no other way out. On decks 35 to 38 they end at the hangar bays', 'Lead')
    assert st == SEATS; add('LIFE SAFETY: visits or concerts in the cistern only with the reactor shut down and the dump valves locked by hand', 'Decided. A-296. The door has to be wired to both, with a red and a green light', 'Controls, telecom')
    zz = sorted({DK[z].no for z in DK for r in DK[z].rooms if r.type == 'Storm shelter'}); aft = [r for r in sh if r.fp.centroid.y < 0]; add(f'Storm shelters: {sc} places, enough for {B.PEAK_ABOARD}, but '+('none' if not aft else str(len(aft)))+' in the reactor housing', f'All are on decks {zz[0]} to {zz[-1]} of the tower. From the reactor housing it is over 400 m along the spine. The six free rooms of deck 6 went to the escape pods and the workshops, so a shelter aft needs another place: study on A-841', 'Lead, radiation protection')
    if L.get(-52): ns = [q for q in D_ if q['z'] == -52][0]['nostair']; ns and add(f"{', '.join(ns)} on deck 36 have no corridor to a stair", 'The only way is through flight control', 'Lead')
    b = [r[0].lower() for r in rows if not r[3]]; add(f"Stairs do not meet NFPA 101 in {', '.join(b)}", f"Rise {g['R']*1000:.0f}, going {g['G']*1000:.0f} mm in a shaft of {g['L']:.2f} m. A code stair needs {qq['need']:.2f} m. The game model has other steps too", 'Lead, modeller')
    nd2 = Counter(e['room'].id for z in DK for e in A.doors(z) if e['room'] is not None); big = [r for r in A.ROOMS() if A.people(r) > 49 and nd2[r.id] < 2]; big and add(f"{len(big)} rooms for more than 49 people have one door: {', '.join(r.id for r in big)}", 'NFPA 101 asks two', 'Lead')
    nar = [e for z in DK for e in A.doors(z) if e['w'] < B.DOOR_CLEAR-1e-6 and e['q']['kind'] == 'room']; nr = [e['room'].id for e in nar if 'riser' not in e['room'].type]; add(f'{len(nar)} doors are 0.80 wide: {len(nar)-len(nr)} to risers and {chr(44).join(nr)}', f'Basis asks {B.DOOR_CLEAR:.2f}. Fine for riser access. The others are rooms for people and need the full width', 'Lead')
    miss = [(r.id, r.type, m) for r in A.ROOMS() for m in [Y.everything().get(r.id, ((), {}))[1]] if m]; add(f"{len(miss)} rooms are too small for the fixtures of the basis: {', '.join(m[0] for m in miss)}", 'Items that do not fit are left out of the layout. Examples are named in red on the A-2xx sheets', 'Lead')
    cl = Sx.branch_clash(); cl and add(f'Services still cross in the corridor section: {cl}', 'A-302 and cad/COORDINATION.md', 'All trades')
    add(f"Windows: {Dd.glass_total():,.0f} t of glass, {gl['mass']:.0f} to {Dd.glass(A.win_types()['WN3']['len'])['mass']:.0f} kg each", f"Two pressure panes of {Dd.GL['ply']:.0f} mm. The glass leans with the wall, so the panes have many lengths, A-605. No impact or heat stress calculation yet. Square holes in the model, round corners needed", 'Lead, structural')
    top = max(*(v[3] for v in B.LANES.values()), B.LAYER['top'][1]); add(f'Garden ridge {Q.RIDGE:.2f} m high, corridor services below it reach {top:.3f} m', f'No place for the corridor roof, water proofing and 0.60 m of soil. The ridge has to be about {top+.3+.6-Q.RIDGE:.1f} m higher', 'Lead, structural'); rw, _ = Q.escape(); g2 = RT.hall('gardenS', 'gardenP'); add(f"Garden: up to {g2['stair']:.0f} m to a stair, {g2['safe']:.0f} m to a stair or refuge", f"{A.GARDEN['people']} people, but the two refuges hold {sum(r['room'] for _, r in RT.refuges(('garden',)))}. To a way out it is {max(r[1] for r in rw):.0f} m: the pressure doors in the four openings act as fire doors too. The other 44 leave through three of them, A-608", 'Lead')
    nd = sum(len(pressure(z)[0]) for z in DK); nf = sum(len(A.bulk_doors(z)) for z in DK); add(f'{nd-nf} pressure doors in the corridors are not in the 3D model', f'The {nf} on the fixed bulkheads of decks 23 and 24 are built. {nd-nf} are our proposal for the other decks and the spine, for compartments of about {COMP:,.0f} m². The basis gives no limit', 'Lead'); O += bulk_points(); O.append(('Bridge glazing: no glass calculation', 'It is not the standard window. Size and thickness have to be designed for the cabin pressure', 'Lead, structural')); import arch_veh as VE; O += VE.points(); import arch_fab as FB; O += FB.points(); import arch_stores as ST; O += ST.points(); import arch_tanks as TK; O += TK.points(); import arch_bays as BA; O += BA.points()+__import__('arch_fuel').points()+__import__('arch_out').points()+__import__('arch_shield').points()+__import__('arch_gates').points()+__import__('arch_jump').points()+__import__('arch_cells').points()+__import__('arch_safe').open_points()+__import__('arch_q').open_points()+__import__('arch_webs').points()+__import__('arch_outside').points()+__import__('arch_seats').points()+__import__('arch_locks').points(); O += PR.points(); lw = A.under_pond()
    O.append((f"Pond over {', '.join(r.id for r in lw)}: ceiling {min(r.h for r in lw):.2f} m", f"Under the basin, {sum(r.fp.intersection(A.POND).area for r in lw):.0f} m² of these rooms, there is no void. Lights fixed to the structure lower the headroom, and heads have to stand at the walls. See A-724 and A-318", 'Electrical, fire protection'))
    b_ = A.bays(-60); add('Hangar deck: four openings to the bays still have no door', f"The bays open to space. The corridor ends, stairs A and D and their passage have pressure doors in the 3D model. {sum(e['type'] == 'PD1' for e in A.doors(-60))} doors PD1 from the Ready room and {sum(e['type'] == 'PD2' for e in A.doors(-60))} gates PD2 from the workshop are open portals. A-138 and A-603. No air lock is drawn, so a bay has to be at pressure before a door opens", 'Lead, modeller')
    add('Deck edge: cold bridge through the insulation of the hull wall', 'A-502. A collar of aerogel is proposed. Temperature and condensation are not calculated', 'Structural, mechanical')
    n_, b_, t_ = Dd.too_long()
    if n_: add(f'{n_} windows in the steepest walls: pane stress over {Dd.WORK:.0f} MPa', f"A-503. The opening is up to {A.win_types()['WN3']['len']:.2f} m long along the plate. Panes of {t_} mm instead of {Dd.GL['ply']:.0f}, or a lower opening", 'Structural')
    w_ = A.WALLS['PB1']['mm']; add(f'Pressure bulkhead PB1 is {w_} mm thick, the plan leaves 300', 'Plate 25 and frames 320 after S-002 section 10. It takes 0.10 m from the rooms beside it, as on the structural open points', 'Lead, structural')
    ap = apart(); add('Stairs too close together: '+', '.join(f'deck {n} {a:.0f} m, needed {b:.0f} m' for n, a, b in ap), 'NFPA 101 asks a third of the longest diagonal of the floor with sprinklers. Stairs A and B stand in one core', 'Lead')
    add(f"No toilet on the bridge deck for {sum(A.people(r) for r in DK[88].rooms)} people", f"Nearest on deck {min(DK[z].no for z in DK for r in DK[z].rooms if z < 88 and B.TYPES[r.type]['fixtures'].get('WC'))}. 04 to 08 hours of watch: one is needed beside the bridge".replace('04 to 08 hours of watch: one', 'One'), 'Lead')
    lo = load_factor(); add(f"{len(lo)} rooms with one door would hold more than 50 people at {NET:.2f} m² each: {', '.join(f'{v} {k.lower()}s' for k, v in Counter(r.type for r, _ in lo).items())}", 'List: schedules/A_load.csv. The basis gives them fewer people. A sign with the largest number, or a second door', 'Lead'); mu = [(r, r.fp.area/A.people(r)) for r in A.ROOMS() if r.type == 'Muster hall' and r.fp.area/A.people(r) < STAND]; mu and add(', '.join(f'{r.id} Muster hall: {a:.2f} m² a person' for r, a in mu)+f', limit {STAND:.2f}', f"NFPA 101 for standing people. {', '.join(f'{int(r.fp.area/STAND)} instead of {A.people(r)}' for r, _ in mu)} people fit", 'Lead')
    add('Ceilings: the corridor grid has a strip of 0.10 in the middle for lights and heads', 'The game model shows its own ceiling', 'Electrical, fire protection'); return [(a, b_+(' (to be checked against the code)' if any(k in a+b_ for k in ('NFPA', 'NEC ')) and 'to be checked' not in b_ else ''), c_) for a, b_, c_ in O]
def summary(no, pdf):
    s = Sheet(no, 'Life safety, summary', 'none', where=None); s.views = []; D_ = deck_rows(); cp = capacity(); rows = []
    for q in D_:
        ns = len(q['stairs']); D__ = [i for i, b_ in enumerate(bars(q['z'])) if q['clip'].contains(b_.centroid)]; rows.append([q['no'], DK[q['z']].no, q['nm'], q['rooms'], q['people'], ' '.join(q['stairs']) or '-', ns*cp or '-', ('yes' if ns > 1 and (ns-1)*cp >= q['people'] else 'no'), f"{q['walk']:.0f}" if q['now'] else '-', q['over'] or '', f"{q['far']:.0f}" if q['fars'] else '-', q['farover'] or '', ', '.join(f'{x[0]:.0f}' for x in q['dead']), (f"{max(x[1] for x in q['shut']):.0f}"+('*' if any(x[4] for x in q['shut']) else '')) if len(q['stairs']) > 1 and q['shut'] else '-', len(D__) or ''])
    cl = [('Sheet', 17, 'l'), ('Deck', 11, 'c'), ('Part', 28, 'l'), ('Rooms', 14, 'r'), ('People', 15, 'r'), ('Stairs', 44, 'l'), ('They take', 19, 'r'), ('One can close', 21, 'c'), ('From door, m', 21, 'r'), (f'Over {B.WALK_MAX:.0f}', 15, 'r'), ('From corner, m', 23, 'r'), (f'Over {B.WALK_MAX:.0f}', 15, 'r'), ('Dead ends, m', 24, 'l'), ('One shut, m', 20, 'r'), ('Pressure doors', 23, 'r')]; y = s.table(30, 548, cl, rows, 7.2, head='Ways out, deck by deck')
    for i, q in enumerate(D_):                                              # red over the cells that fail
        pass
    O = open_points(); return s, y, O
def _points_block(s, O, first, X, top, low):
    """open points from number first on, in columns down to low; the number of points written up to there"""
    k = 0; q = top
    for i, (a, b_, c) in enumerate(O):
        if i < first: continue
        a, b_ = textwrap.wrap(f'{i+1}. {a}', 100), textwrap.wrap(f'{b_}. Decision: {c}.', 104)
        if q-3.5*(len(a)+len(b_)) < low:
            k += 1; q = top
            if k == len(X): return i
        for l in a: s.t(X[k], q, l, 7, c=RED, va='top'); q -= 3.5
        for l in b_: s.t(X[k], q, l, 7, va='top'); q -= 3.5
        q -= 3
    return len(O)
SPLIT = 36                                      # so many open points on A-800, the others on A-802
def points_sheet(no, pdf):
    import json; O = open_points(); s = Sheet(no, 'Open points, continued', 'none', where=None); s.views = []; n = SPLIT; s.t(30, 548, f'Open points of the architectural set, {n+1} to {len(O)}', 10, w='bold', c=RED); m = _points_block(s, O, n, [30, 252, 474], 538, 18); assert m == len(O), ('open points off the sheet', m, len(O)); s.notes(['#Open points', f'{len(O)} in all. 1 to {n} are on A-800. All of them are in schedules/open_A.csv.', 'Red: what does not work. Black: why, with numbers, and who has to decide.'], size=7.8, width=62); s.save(pdf)
def summary_sheet(no, pdf):
    s, y, O = summary(no, pdf); pods, st = seats(); sh, sc = shelters(); import arch_routes as RT, arch_ways as WY; R_ = RT.data()['rooms']; nw = {i: v[0] for q in deck_rows() for i, v in q['now'].items()}; L6 = B.WALK_MAX; yy = s.table(372, 548, [('Walk to the nearest stair', 92, 'l'), ('Rooms', 16, 'r'), ('Longest, m', 22, 'r'), ('In', 18, 'l'), (f'Rooms over {L6:.0f}', 26, 'r'), ('Limit applies', 24, 'c')], [['From the room door, along the corridor', len(nw), f'{max(nw.values()):.1f}', max(nw, key=nw.get), sum(v > L6 for v in nw.values()), 'no'], ['From the farthest corner of the furnished room, 3D model', len(R_), f'{max(R_.values()):.1f}', max(R_, key=R_.get), sum(v > L6 for v in R_.values()), 'yes']], 7.4, head='Two ways to measure the walk')
    ha = ST_().hall_rows(); yy = s.table(372, yy-20, [('Big hall', 62, 'l'), ('Refuges', 18, 'r'), ('To safety, m', 26, 'r'), ('To a stair, m', 26, 'r'), ('If one is lost, m', 30, 'r'), (f'Under {L6:.0f}', 20, 'c'),], [[r[0], r[6] or '-', *r[7:]] for r in ha], 7.2, head='Big halls: safety is a stair or a refuge'); __import__('textwrap'); [s.t(372, yy-5-4*i, l, 7) for i, l in enumerate(__import__('textwrap').wrap(__import__('arch_out').HALLNOTE, 150))]
    yy = s.table(372, yy-20, [('Safety places', 60, 'l'), ('Rooms', 18, 'r'), ('Places', 18, 'r'), ('Needed', 18, 'r'), ('Result', 80, 'l')], [['Escape pods', len(pods), st, B.PEAK_ABOARD, f'enough: {SEATS_FWD} forward, {SEATS_AFT} aft, A-840'], ['Storm shelters', len(sh), sc, B.PEAK_ABOARD, 'enough in number' if sc >= B.PEAK_ABOARD else 'short']], 7.2, head='Pods and shelters'); y = min(y, yy); s.t(30, y-18, 'Open points of the architectural set', 10, w='bold', c=RED); X = [30, 252, 474]; k = 0; q = y-26; top = q; m = _points_block(s, O[:SPLIT], 0, X, top, 18); assert m == SPLIT, ('open points off the sheet', m); s.t(150, y-18, f'1 to {SPLIT}. The others are on A-802', 8)
    L_ = ['#Limits', f'Walk from the farthest corner of a room to a stair: {B.WALK_MAX:.0f} m. Dead end: {B.DEAD_END:.0f} m. Both from the design basis, after NFPA 101 for buildings with sprinklers: to be checked against the code.', f'Stair: {STAIR_W} mm of width for each person, so {capacity()} people. Door 1.10 wide: {int(B.DOOR_CLEAR*1000/DOOR_W)} people.', '#How it is measured', 'Shortest way inside the corridor, 0.30 m from the walls, around every corner. Not along the centre line.', f"People: every room full at the same time. That is more than the {B.PEAK_ABOARD} aboard, so it is on the safe side.", 'One can close: the other stairs of that part still take everybody.', '#Two walks for each room', f'The first is from the door along the corridor. The second is from the farthest corner, round the furniture: decided on 31 December that this one counts against {B.WALK_MAX:.0f} m, as codes usually do (to be checked against NFPA 101).', '* in the table: with that stair shut some rooms reach no other stair along a corridor.', '#Fire doors', 'If the doors on the pressure bulkheads also hold fire for 2 h, a person is safe after passing one: to be checked against the code.', '#Compartments', f'On decks 23 and 24 the bulkhead lines are fixed in the plan. On the other decks we propose pressure doors so that a leak empties at most about {COMP:,.0f} m² of one deck, as far as the plan allows. In the spine they are at most {SPINE_:.0f} m apart.', 'They stay open and shut by themselves below 90 kPa or when the pressure falls fast. A small door in the leaf opens by hand against 1 kPa.']
    s.notes(L_, size=7.8, width=62); s.save(pdf)
def ST_(): import arch_stores; return arch_stores
def BA_(): import arch_bays; return arch_bays
def stair_rows():
    """[letters, x, y, decks with a door, doors, longest climb past closed levels m, on the way]"""
    out = []
    for n, (x, lifts, y, stops) in G.CORES.items():
        dk = sorted(round((92-z)/4) for z in stops); run = []
        for k in dk: run[-1].append(k) if run and k == run[-1][-1]+1 else run.append([k])
        c = A.climbs(n); b = next(b for m, k, b, *_ in G.shafts() if m == n and k == 'stair').centroid; out.append([A.STAIRS[n], f'{b.x:.1f}', f'{b.y:.1f}', ', '.join(f'{r[0]}' if len(r) == 1 else f'{r[0]} to {r[-1]}' if len(r) > 2 else f'{r[0]}, {r[1]}' for r in run), len(dk), f'{4*(dk[-1]-dk[0])}', f'{max(q[2] for q in c)}' if c else '', 'aft' if n in A.TURN else 'to the bow'])
    return sorted(out, key=lambda r: float(r[2]))
SROW = [('Stairs', 14, 'c'), ('x', 14, 'r'), ('y', 16, 'r'), ('Doors on decks', 76, 'l'), ('Doors', 14, 'r'), ('Height, m', 18, 'r'), ('Longest closed part, m', 34, 'r'), ('Door faces', 24, 'l')]
def ways_sheet(no, pdf):
    """all stairs of the model against the decks, and stairs T as built"""
    import arch_ways as WY; o = WY.built(); s = Sheet(no, 'Stairs of the ship, and stairs T', '400, 200', 'All stairs and the decks they serve. Stairs T, decks 6 to 10', where=[(56, o['box'].buffer(3))]); R_ = stair_rows(); n = len(R_); W_ = 330; k = 1000/400; lo, hi = -64, 98; ax = s.view(46, 84, W_, (hi-lo)*k, -9, lo, 400); s.t(46, 84+(hi-lo)*k+5, 'A  Stairs and decks. Heights to scale 1:400, stairs side by side from aft (left) to the bow', 10, w='bold'); xs = np.linspace(3, W_/k-9-4, n)
    for z in sorted(DK): line(ax, [(-1, z), (W_/k-10.5, z)], SOFT, .13, 1); label(ax, -5.4, z, f'{DK[z].no}  {z:+d}', 1.9, INK, box_=False)
    for x, r in zip(xs, R_):
        nm = next(m for m, l in A.STAIRS.items() if l == r[0]); st = sorted(G.CORES[nm][3]); draw(ax, box(x-1.1, st[0], x+1.1, st[-1]+HALL_H), '#dff1e6', OK, .35, 3); [line(ax, [(x-1.1, z), (x+1.1, z)], OK, .9, 4) for z in st]; label(ax, x, st[-1]+5.2, r[0], 2.4, OK); [draw(ax, box(x-1.1, b+HALL_H, x+1.1, a), '#f3d5a8', 'none', 0, 3.5) for a, b in zip(st[::-1], st[::-1][1:]) if a-b > 4*2]
    lost = {l[1]: l for l in o['loss']}
    for i, z in enumerate(WY.DECKS):
        cx, cy = o['x'], o['box'].centroid.y; f = box(cx-9, cy-9.6, cx+9, cy+8.4); b = T2(f).bounds; x0, y0 = 402+(i % 3)*92, 452-(i//3)*104; bx = s.view(x0, y0, 90, 90, b[0], b[1], 200, z=z); T = Tags(bx); d = DK[z]; cl = lambda g: T2(g.intersection(f)); s.t(x0, y0+92, f'{"BCDEFG"[i]}  Deck {d.no}, {z:+d}, 1:200', 9, w='bold'); draw(bx, cl(G.hull(z)), '#f6f3ee', '#8a8f94', .3, 1); draw(bx, cl(d.hall), HALLC, 'none', 0, 1.6)
        for r in d.rooms: r.fp.intersects(f) and draw(bx, cl(r.fp), '#fdf3d8' if r.id in lost else 'w', '#8a8f94', .13, 1.6)
        [draw(bx, cl(g), P.BWALL[kk], 'none', 0, 4) for kk, g in A.walls(z).items()]; [draw(bx, T2(e['poly']), 'w', '#c0392b', .15, 4.2) for e in d.doors if e['poly'] is not None and f.contains(Point(e['p']))]
        for m, kk, b_ in d.shaft:
            if f.buffer(-1).contains(b_.centroid): draw(bx, cl(b_), '#bfe5cf' if kk == 'stair' else '#eceff1', OK, .35, 4.6); kk == 'stair' and T.put(*T2(b_).centroid.coords[0], ['Stairs', A.STAIRS[m]], 6.5, 0, OK, None)
        for r in d.rooms:
            g = max(polys(r.fp.intersection(f)) or [Polygon()], key=lambda v: v.area)
            if g.area > 14: side = [r.id, r.type]+([f'{r.fp.area:.0f} m²'] if r.id in lost else []); any(T.free(tb) and T2(g).contains(tb) and (T.put(px, py, side, 6.5, 0, INK, None) or True) for px, py in sorted(((px, py) for px in np.arange(*T2(g).bounds[0::2], .5) for py in np.arange(*T2(g).bounds[1::2], .5)), key=lambda v: math.dist(v, T2(g).centroid.coords[0])) for tb in [P.tbox(px, py, side, 6.5, 0, bx.mm, .3)])
    y = s.table(402, 332, [('Deck', 14, 'c'), ('Room', 20, 'l'), ('Type', 34, 'l'), ('m² now', 20, 'r'), ('Gave up m²', 26, 'r')], [[DK[z].no, i, t, f'{a:.0f}', f'{v:.1f}'] for z, i, t, v, a in o['loss']], 7.2, head='Rooms that gave a corner to stairs T, wall included'); y = s.table(402, y-20, [('Deck', 14, 'c'), ('From door, m', 26, 'r'), ('T closed', 20, 'r'), ('Over then', 20, 'r'), ('From corner, m', 28, 'r'), ('Over', 14, 'r')], [[DK[z].no, f'{v[0]:.1f}', f'{v[3]:.1f}', v[4] or '', f'{v[1]:.1f}', v[2] or ''] for z, v in o['walk'].items()], 7.2, head='Longest walks on these decks. Corners of the empty rooms, on the plan'); s.table(402, y-20, SROW, R_, 6.8, 4.1, head='Stairs of the 3D model')
    y = s.key([('#dff1e6', OK, None, 'Stair, green line = door on that deck'), ('#f3d5a8', 'none', None, 'Passes levels without a door'), ('#bfe5cf', OK, None, 'Stair shaft'), ('#fdf3d8', '#8a8f94', None, 'Room that gave up a corner'), (HALLC, INK, None, 'Corridor')], 566); lo_ = [l for l in o['loss'] if l[2] == 'Storm shelter']
    s.notes(['#Stairs of the model', f'{n} stairs. Letters as on the walls of the ship. Stairs R at the aft lift lobby have no letter in the model: R is ours.', 'All shafts are 2.60 x 4.55 clear, 2 h walls W3. Stairs A-505.', '#Stairs T', f"Built into the 3D model on 31 December, at x {o['x']:.1f}, y {o['box'].bounds[1]:.1f} to {o['box'].bounds[3]:.1f}, decks 6 to 10. Their door faces aft. On deck 10 it is {o['on']:.0f} m from there to stairs Q, which go on down to deck 14.", 'Stairs Q cannot go up: the aft corridors of decks 6 to 9 run over their place.', '#What it cost', f"{sum(l[3] for l in o['loss']):.0f} m² in {len(lost)} rooms, walls included. {len(lo_)} of them are storm shelters: {', '.join(l[1] for l in lo_)}. The smallest has {min(l[4] for l in lo_):.0f} m² left, {min(l[4] for l in lo_)/B.TYPES['Storm shelter']['people']:.1f} m² for each of its {B.TYPES['Storm shelter']['people']:.0f} places. The wall to the shaft must be a shelter wall W4 on their side.", '#What it brought', f"All rooms of decks 6 to 10 are under {B.WALK_MAX:.0f} m from their door, also with T closed except {sum(v[4] for v in o['walk'].values())}.", '#Stairs A and D', 'They go down to the hangar, deck 38, now: A into a lobby in the Ready room, D into a passage through the workshop. Each has a narrow pressure door at its foot (A-617). The two lifts beside stairs A end on deck 36.'], y-3, size=7.8, width=62); s.save(pdf)
# ---- escape pods, A-840
def pod_rows():
    out = []; nd = Counter(e['room'].id for z in DK for e in A.doors(z) if e['room'] is not None)
    for r in seats()[0]: z = DK_of(r); c = r.fp.centroid; v = A.life()[z]['now'].get(r.id); fw = c.y > 0; out.append([r.id, DK[z].no, 'forward' if fw else 'aft', 'bow' if r.id == '36HF01' else 'starboard' if c.x > 0 else 'port', f'{c.x:.0f}', f'{c.y:.0f}', f'{r.fp.area:.0f}', nd[r.id], PODS[0]*PODS[1], v[1] if v else '-', f'{v[0]:.0f}' if v else '-'])
    return sorted(out, key=lambda q: (q[2] == 'aft', q[1], q[0]))
PODC = [('Room', 18, 'l'), ('Deck', 12, 'c'), ('Part', 18, 'l'), ('Leaves to', 20, 'l'), ('x', 13, 'r'), ('y', 14, 'r'), ('m²', 12, 'r'), ('Doors', 13, 'r'), ('Seats', 13, 'r'), ('Stair', 18, 'l'), ('m to it', 14, 'r')]
def sides(rm):
    """rooms port, starboard, in the front wall of the hangar block"""
    return [r for r in rm if r.fp.centroid.x < 0], [r for r in rm if r.fp.centroid.x > 0 and r.id != '36HF01'], [r for r in rm if r.id == '36HF01']
def one_side(rm):
    n1 = PODS[0]*PODS[1]; p, s_, b = (len(q)*n1 for q in sides(rm)); assert (p, s_, b) == (240, 264, 24); m = B.PEAK_ABOARD
    return f'Port has {p} seats, starboard {s_}, the hangar block {b}. With starboard lost {p+b} are left, with port lost {s_+b}: not enough for {m} people. {m-p-b} or {m-s_-b} seats are missing. A turn with the closed room on the side that still stands takes {n1} more: {p+b-n1} or {s_+b-n1}. Turn so that the closed room lies on the lost side: then the turn costs no seat. A-844 shows what else takes people.'
def pods_sheet(no, pdf):
    import arch_routes as RT, arch_jump as JP; q = RT.count(); R_ = pod_rows(); rm = seats()[0]; k = 1000/1250; s = Sheet(no, 'Escape pods', 1500, f'{len(rm)} rooms, {len(rm)*PODS[0]} pods, {seats()[1]} seats', where=[(0, unary_union([r.fp.buffer(3) for r in rm]))]); X0, W_ = -482, 1060; w = W_*k*.78
    sc = 1500; k = 1000/sc; Y0, Y1 = -478., 498.; w = (Y1-Y0)*k; ax = s.view(30, 398, w, 150, Y0, -112., sc, z=0); T = Tags(ax); s.t(34, 551, 'A  From above, 1:1500. Bow to the right, starboard below. Hull at deck 23; rooms of all decks', 10, w='bold'); draw(ax, T2(G.hull(0)), '#f3f4f5', INK, .3, 1); draw(ax, T2(G.hull(-52)), 'none', SOFT, .2, 1.2, ls=(0, (5, 3)))
    ln = box(-14, 440, 14, 497); draw(ax, T2(ln), '#fbe3e1', RED, .3, .8, ls=(0, (5, 3))); side_label(T, t2((0, 468)), ['No craft here while', 'pods may leave'], 7, RED, reach=(40, 50, 60)); line(ax, [t2((-24, halls_().COUNT)), t2((24, halls_().COUNT))], RED, 1.2, 6); side_label(T, t2((0, halls_().COUNT)), ['Count line, gate HD-23-7'], 7, RED, reach=(24, 30, 36))
    by = defaultdict(list); [by[round(r.fp.centroid.x), round(r.fp.centroid.y)].append(r) for r in rm]
    for (x, y), L in by.items():
        r = L[0]; draw(ax, T2(r.fp), '#bfe5cf', OK, .5, 5); d = (0, 1) if r.id == '36HF01' else (math.copysign(1, x), 0); p = (x+d[0]*7, y+d[1]*7); ax.annotate('', t2((p[0]+d[0]*16, p[1]+d[1]*16)), t2(p), arrowprops=dict(arrowstyle='-|>', lw=.9, color=OK), zorder=6); side_label(T, t2((x, y)), [v.id for v in sorted(L, key=lambda v: v.id)], 6, OK, reach=(6, 9, 13, 18, 24, 31, 38))
    zl, zh = -72., 104.; bx = s.view(30, 268, w, (zh-zl)*k, Y0, zl, sc); T = Tags(bx); s.t(34, 268+(zh-zl)*k+2, 'B  From starboard, 1:1500. Bow to the right', 10, w='bold'); sg = G.cut(0, .3); [bx.plot([a[0], b[0]], [a[1], b[1]], c='#a9b1b8', lw=.25, zorder=1) for a, b in sg]
    for z in sorted(DK): DK[z].rooms and line(bx, [(Y0+2, z), (Y1-2, z)], '#e6e9ec', .1, .5)
    sd = defaultdict(list); [sd[round(r.fp.centroid.y), DK_of(r)].append(r) for r in rm]
    for (y, z), L in sd.items(): r = L[0]; b = r.fp.bounds; draw(bx, box(b[1], z, b[3], z+3.3), '#bfe5cf', OK, .5, 5); side_label(T, ((b[1]+b[3])/2, z+1.6), [', '.join(sorted(v.id for v in L))], 6, OK, reach=(6, 9, 13, 18, 24, 31, 38))
    bx.annotate('', (300, -50.7), (262, -50.7), arrowprops=dict(arrowstyle='-|>', lw=.9, color=OK), zorder=6); line(bx, [(halls_().COUNT, -30), (halls_().COUNT, 20)], RED, 1.2, 6)
    h = 11; s.table(30, 250, PODC, R_[:h], 7, head=f'{len(R_)} pod rooms, each with {PODS[0]} pods of {PODS[1]} seats'); s.table(30+178, 250, PODC, R_[h:], 7)
    fw = [r for r in rm if r.fp.centroid.y > 0]; af = [r for r in rm if r.fp.centroid.y < 0]; n1 = PODS[0]*PODS[1]; nf, na = len(fw)*n1, len(af)*n1; assert (nf, na) == (SEATS_FWD, SEATS_AFT)
    y = s.table(392, 250, [('Seats and people', 98, 'l'), ('Seats', 18, 'r'), ('People', 18, 'r'), ('Result', 40, 'l')], [['All rooms', nf+na, B.PEAK_ABOARD, f'{nf+na-B.PEAK_ABOARD} to spare'], ['Jump: all forward of the gate, one room lost', nf-n1, B.PEAK_ABOARD, f'{nf-n1-B.PEAK_ABOARD} to spare'], ['Aft, one room lost: most people aft at any time', na-n1, na-n1, 'gate warns at 90']], 7, head='Do the seats hold')
    P_ = q['pods']; H_ = q['pods_halls']; fo = {i: v for i, v in P_.items() if DKr(i).fp.centroid.y > halls_().COUNT}; ao = {i: v for i, v in P_.items() if i not in fo}; wf, wa = (max(d, key=lambda i: d[i]['min']) for d in (fo, ao)); wh = max(H_, key=lambda i: H_[i]['min']); row = lambda n, v: [n, f"{v['m']:.0f}", f"{v['stair']:.0f}", f"{v['min']:.1f}", f"{v['carried']:.0f}", v['to']]
    y = s.table(392, y-18, [('Farthest place to the nearest pod room', 92, 'l'), ('m', 14, 'r'), ('On stairs', 20, 'r'), ('Min', 14, 'r'), ('Carried', 18, 'r'), ('To', 20, 'l')], [row(f'Rooms forward: {wf}', fo[wf]), row(f'Rooms aft: {wa}', ao[wa]), row(f'Halls aft: {wh}', H_[wh])], 7, head='Walks in the 3D model, no crowd')
    dk = Counter((DK_of(r), r.fp.centroid.y > 0) for r in rm); y = s.table(392, y-18, [('Deck', 16, 'c'), ('Part', 22, 'l'), ('Rooms', 16, 'r'), ('Seats', 16, 'r')], [[DK[z].no, 'forward' if f else 'aft', n, n*n1] for (z, f), n in sorted(dk.items(), key=lambda v: (-v[0][1], -v[0][0]))], 7, head='By deck')
    s.notes(['#Escape pods', f'{len(rm)} rooms are built in the 3D model, {len(rm)*PODS[0]} pods, {seats()[1]} seats. {len(fw)} rooms with {nf} seats forward, {len(af)} with {na} aft. At most {B.PEAK_ABOARD} people are aboard.', '#Rules, decided by the Captain', f'No jump with more people aboard than the seats forward of gate HD-23-7 less one room: {nf-n1}.', f'Never more people aft of the gate than the seats there less one room: {na-n1}. The gate counts and warns at 90.', 'No craft crosses ahead of the hangar block while pods may leave: 36HF01 leaves forward, out of the front wall at y 258, z -50.7.', 'No boat or shuttle within 150 m of the drive during a jump.', '#Who goes where', 'Everybody goes to the nearest pod room that is not full. Signs give the next one. With one room lost the others still hold everybody.', '#While the ship turns', 'Pods can leave at a turn of 0.6 degrees a second, but not those of one room: 23ES02 when the bow goes to port, 23EP02 when it goes to starboard. Over each of the two doors a sign with a red lamp: DO NOT USE WHILE THE SHIP IS TURNING THIS WAY, and an arrow to the nearest free pod room. The lamp has its own battery and its own gyro.', '#Demand to the maker', 'A pod leaves at 5 m/s at least, by spring or gas, started by hand, without power of the ship.', '#One side lost', one_side(rm), '#Walks', 'Fastest way from the farthest place a person can stand to the door of the nearest pod room. Speeds: 1.0 m/s, on stairs 0.5; a person who is carried 0.4 and 0.25. Taken from the rule before a jump. One person alone: crowds at stairs and doors are not calculated.', '#Rooms', f'Posts of the openings, S-162: 0.5 m deep, inside the hull wall, between the pods of a pair and 1.72 m outside the axis of each pod, on the side of the windows 1.65 m. Benches, doors and windows of all {len(rm)} rooms are clear of them.', 'Doors: with one door a room is lost when a fire stands before it. That is why one room is always counted as lost.', '#Not here', 'Pods, launch and ways outside belong to the exterior set. Checked there: 400 m clear of hull, nacelles, pylons and radiator.'], size=7.8, width=62)
    s.key([('#bfe5cf', OK, None, 'Pod room'), ('line', OK, '-', 'Way the pods leave', .9), ('#fbe3e1', RED, None, 'Kept clear of craft'), ('line', RED, '-', 'Count line before a jump', 1.2), ('none', SOFT, None, 'Dashed: hull at deck 36')], 262); s.save(pdf)
def halls_(): import halls; return halls
def post_clash(): import struct_open as SO; return 2.4+.45-(SO.PX[2]-1.65-SO.EB[1]/2000)          # S-162: a post beside the pods against the outer window of the room, metres they overlap
@functools.lru_cache(None)
def _rooms(): return {r.id: r for r in A.ROOMS()}
def DKr(i): return _rooms()[i]
def write():
    write_csv('A_pods', [c[0] for c in PODC], pod_rows()); write_csv('A_load', ['Room', 'Type', 'Deck', 'm2', 'People in the basis', f'People at {NET} m2 each', 'Doors'], [[r.id, r.type, r.deck.no, round(r.fp.area, 1), A.people(r), n, 1] for r, n in load_factor()]); write_csv('open_A', ['item', 'why', 'decision needed from'], open_points()); L = A.life(); write_csv('A_escape', ['Room', 'Type', 'People', 'From the door m', 'Stair', 'From the farthest corner m, 3D model', 'Door over the limit', 'Corner over 60 m'], [[r.id, r.type, A.people(r), *([round(a[0], 1), a[1]] if a else ['', '']), '' if f_ is None else f_, 'yes' if a and a[0] > B.WALK_MAX else '', 'yes' if f_ and f_ > B.WALK_MAX else ''] for r in A.ROOMS() for a, f_ in [(L.get(DK_of(r), {}).get('now', {}).get(r.id), FAR(r.id))]])
    write_csv('A_pressure_doors', ['Door', 'Deck', 'x', 'y', 'Clear width m', 'Bulkhead', 'Status'], [[A.bulk_tag(z, i), DK[z].no, round(p[0], 2), round(p[1], 2), 1.6, fixed(z, p) or '', 'in the 3D model' if fixed(z, p) else 'proposed'] for z in DK for i, (p, n, w) in enumerate(pressure(z)[0])]+deck6_rows())
def sealed_doors():
    """[(room, door tag, x, y)] of the rooms that get a pressure door of their own"""
    return [(i, e['tag'], e['q']['p'][0], e['q']['p'][1]) for z, L in SEALED.items() for i in L for e in A.doors(z) if e['q'].get('room') == i]
def zone6():
    """deck 6 fore of y 199, on paper: (m2 of the joined zone, m2 of the six rooms, height)"""
    z = 68; c = [k for k in pressure(z)[1] if k[0].bounds[1] > 190]; return sum(k[2] for k in c), sum(r.fp.area for r in DK[z].rooms if r.id in SEALED[z]), DK[z].rooms[0].h, len(c)
def deck6_rows():
    a, b, h, n = zone6()
    return [[f'PD-06-{9+i}', 6, x, y, 1.6, '', f'given up: no place at the crossing. Zones 6-7, 6-8 and 6-10 join: {a:,.0f} m2, {a*h:,.0f} m3, limit {COMP:,.0f} m2'] for i, (x, y) in enumerate(GIVEN_UP[68])]+[[t, 6, round(x, 2), round(y, 2), 1.1, '', f'proposed: door of room {i} becomes a pressure door, the room leaves the joined zone'] for i, t, x, y in sealed_doors()]
_dk = {}
def DK_of(r):
    if not _dk: _dk.update({q.id: z for z in DK for q in DK[z].rooms})
    return _dk[r.id]
def jobs():
    import time; [pressure(z) for z in DK]; [side_exits(z) for z in DK if DK[z].paths]; write(); return [('A-800', summary_sheet, ('A-800',)), ('A-802', points_sheet, ('A-802',)), ('A-840', pods_sheet, ('A-840',)), ('A-839', ways_sheet, ('A-839',))]+[(no, deck_plan, (no, z, nm, c)) for no, z, nm, c in A.plan_sheets(800)]
