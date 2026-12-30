"""Holes that pipes, ducts and cables of the other sets need in our floors and walls, outside the shafts and riser rooms, read from routes/E, F, M, P and T.json: small sleeves on the plans, the lists on A-609, the fire pipes in the corners of the stairs on A-505, and a check that nothing stands in a corridor, a stair or in front of a door."""
import arch_data as A, basis as B, halls; from sheet import *; from collections import Counter
TRADE = dict(E='electrical', F='fire', M='mechanical', P='plumbing', T='telecom'); PROP = '#b0189a'; DUCT = .30; AIR, PANEL_ = .025, .020          # DUCT: from this size on a duct hole is drawn as an opening, arch_props.holes()
DN = {.034: 25, .042: 32, .048: 40, .060: 50, .073: 65, .089: 80, .114: 100, .168: 150, .219: 200}
@functools.lru_cache(None)
def segs():
    """[(set, tag, system, size, a, b)] every straight piece of the routes"""
    return [(k, q['tag'], q['sys'], (q['w'], q['h']) if 'w' in q else (q['d'], q['d']), a, b) for k in TRADE if os.path.exists(f'{HERE}/routes/{k}.json') for q in json.load(open(f'{HERE}/routes/{k}.json')) for a, b in zip(q['pts'], q['pts'][1:])]
def stamp(): return {k: os.path.getmtime(f'{HERE}/routes/{k}.json') for k in TRADE}
START = stamp()
def place(z, p):
    """what is at this point of a deck: None in a shaft, a riser room or outside the rooms"""
    d = DK[z]
    if any(b.contains(p) for _, _, b in d.shaft) or any(g.contains(p) for g in d.ducts): return None
    r = next((r for r in d.rooms if r.fp.contains(p)), None)
    if r is not None: return None if 'riser' in r.type.lower() else r.id
    return 'corridor' if d.hall.contains(p) else None
def group(L, gap):
    """[(box round pieces that stand close together, the pieces)]"""
    return [(box(*unary_union([q[0] for q in m]).bounds), m) for g in polys(unary_union([q[0].buffer(gap/2, join_style=2) for q in L])) for m in [[q for q in L if g.intersects(q[0])]]]
@functools.lru_cache(None)
def sleeves():
    """[(z, box, place, pieces)] pipes, ducts below 0.30 and cables that pass a floor between rooms or corridors"""
    H = {}
    for k, t, y, (w, h), a, b in segs():
        if abs(a[2]-b[2]) < SLAB or k == 'M' and max(w, h) >= DUCT: continue
        for z in DK:
            if min(a[2], b[2]) < z-SLAB+.05 and max(a[2], b[2]) > z-.02:
                f = (z-SLAB/2-a[2])/(b[2]-a[2]); p = Point(a[0]+f*(b[0]-a[0]), a[1]+f*(b[1]-a[1])); w_ = place(z, p)
                if w_: H.setdefault((z, w_), []).append((box(p.x-w/2, p.y-h/2, p.x+w/2, p.y+h/2), k, t, y, max(w, h)))
    return sorted(((z, g, w_, m) for (z, w_), L in H.items() for g, m in group(L, .30)), key=lambda q: (-q[0], q[1].bounds[1]))
def what(m):
    t = sorted({(q[1], q[2]) for q in m}); return ', '.join(dict.fromkeys(b for _, b in t))
def sets(m): return ', '.join(sorted({q[1] for q in m}))
size = lambda m, g: f'{len(m)} x {max(q[4] for q in m)*1000:.0f}' if len(m) > 1 else f'{m[0][4]*1000:.0f}'
# ---- walls of the halls
def boxes():
    S, N, T, Q = halls.SPINE, halls.NAC, halls.TANK, halls.PLANT; o = []
    for m, k in (('starboard', 1), ('port', -1)):
        for n, x0, x1, y0, y1, z0, z1 in ((f'Spine cargo bay, {m}', S['x0'], S['x1'], S['y0'], S['y1'], S['z0'], S['z1']), (f'Nacelle drive, {m}', N['x']-N['half'], N['x']+N['half'], N['y0'], N['y1'], N['floor'], N['top']), (f'Heat exchanger hall, {m}', 37., 83., -384., -304., -24., 24.), (f'Water tank gallery, {m}', T['x0'], T['xg'], T['y0'], T['yg'], T['z0'], T['z1'])): o.append((n, (min(k*x0, k*x1), y0, z0), (max(k*x0, k*x1), y1, z1)))
    return o+[(n, (-Q['hx'], Q['y0'], z[0]), (Q['hx'], Q['y1'], z[1])) for n, z in (('Upper engine plant', Q['up']), ('Lower engine plant', Q['low']))]
FACE = {(0, 0): 'port wall', (0, 1): 'starboard wall', (1, 0): 'aft wall', (1, 1): 'forward wall', (2, 0): 'floor', (2, 1): 'roof'}
@functools.lru_cache(None)
def walls():
    """[(hall, wall, (x, y, z), box in the wall, pieces)] pipes, ducts and cables that pass a wall, the floor or the roof of a hall, stairs left out"""
    H = {}; st = unary_union([b for z in DK for _, k, b in DK[z].shaft if k == 'stair'])
    for k, t, y, (w, h), a, b in segs():
        for n, lo, hi in boxes():
            for i in range(3):
                for e, v in enumerate((lo[i], hi[i])):
                    if (a[i]-v)*(b[i]-v) >= 0: continue
                    f = (v-a[i])/(b[i]-a[i]); p = [a[j]+f*(b[j]-a[j]) for j in range(3)]; u, q = [j for j in range(3) if j != i]
                    if not (lo[u] < p[u] < hi[u] and lo[q] < p[q] < hi[q]) or st.contains(Point(p[:2])): continue
                    dim = (w, h); H.setdefault((n, FACE[i, e], i, v), []).append((box(p[u]-dim[0]/2, p[q]-dim[1]/2, p[u]+dim[0]/2, p[q]+dim[1]/2), k, t, y, max(w, h)))
    o = []
    for (n, f, i, v), L in H.items():
        for g, m in group(L, .30): c = [g.centroid.x, g.centroid.y]; c.insert(i, v); o.append((n, f, c, g, m))
    return sorted(o, key=lambda q: (q[0], q[2][1], q[2][0]))
def end_holes():
    """[(y of the end wall, x, z, width or None, what)] cable B and fibre B through the ends of the port cargo bay: holes asked for by sets E and T"""
    return [(c[1], m_[0].centroid.x, m_[0].centroid.y, .30 if m_[1] == 'E' else None, m_[2]) for n, f, c, g, m in walls() if n == 'Spine cargo bay, port' and f in ('aft wall', 'forward wall') for m_ in m]
# ---- stairs
@functools.lru_cache(None)
def shafts():
    o = {}
    for z in DK:
        for n, k, b in DK[z].shaft:
            if k == 'stair': o.setdefault(n, (b, []))[1].append(z)
    return o
@functools.lru_cache(None)
def stair_pipes():
    """[dict] upright pipes in the stairs, and how much of the landing they leave"""
    o = []
    for k, t, y, (w, h), a, b in segs():
        if abs(a[2]-b[2]) < 1.5: continue
        for n, (g, Z) in shafts().items():
            if not g.contains(Point(a[:2])) or max(a[2], b[2]) < min(Z) or min(a[2], b[2]) > max(Z)+PITCH: continue
            d = next(q for z in Z for q in DK[z].doors if q['kind'] == 'stair' and A.stair_name(q['p']) == A.STAIRS[n]); x0, y0, x1, y1 = g.bounds; dy = min(abs(a[1]-y1), abs(a[1]-y0)); s = P_().stair_geo(); land = s['land']; side = min(a[0]-x0, x1-a[0])
            o.append(dict(stair=A.STAIRS[n], box=g, x=a[0], y=a[1], z=(min(a[2], b[2]), max(a[2], b[2])), d=w, set=k, tag=t, door=d, wall=dy-w/2, side=side-w/2, gap=abs(a[0]-d['p'][0])-d['w']/2-w/2, land=land-dy-w/2, holes=sum(min(a[2], b[2]) < z-SLAB and max(a[2], b[2]) > z for z in Z)))
    return sorted(o, key=lambda q: q['stair'])
@functools.lru_cache(None)
def stair_cross():
    """[(stairs, tag, set, least height above the floor or landing below it)] what runs through a stair and is not one of the upright pipes or their ends"""
    up = {(q['stair'], q['tag']) for q in stair_pipes()}; feet = {q['stair']: [(p['x'], p['y']) for p in stair_pipes() if p['stair'] == q['stair']] for q in stair_pipes()}; o = {}
    for k, t, y, (w, h), a, b in segs():
        for n, (g, Z) in shafts().items():
            s = A.STAIRS[n]; l = LineString([a[:2], b[:2]]) if a[:2] != b[:2] else Point(a[:2]); lo = min(a[2], b[2])
            if (s, t) in up or not min(Z) < lo < max(Z)+PITCH-.3 or not l.intersects(g.buffer(-.02)): continue
            if any(l.distance(Point(p)) < .02 for p in feet.get(s, [])): continue
            o.setdefault((s, t, k), []).append((lo-w/2-min(Z)) % (PITCH/2))
    return [(*k, min(v)) for k, v in sorted(o.items())]
# ---- corridors
def across(hall, g):
    """widest clear way that is left beside something in a corridor, measured square to the corridor"""
    x0, y0, x1, y1 = g.bounds; c = g.centroid; e = []
    for i, k in ((i, k) for i in (0, 1) for k in (0, -3, 3)):          # also 3 m on, where no side corridor opens
        f = lambda v: (v, c.y+k) if i == 0 else (c.x+k, v); lo, hi, m = (x0, x1, c.x) if i == 0 else (y0, y1, c.y)
        l = next((l for l in getattr(hall.intersection(LineString([f(m-60), f(m+60)])), 'geoms', [hall.intersection(LineString([f(m-60), f(m+60)]))]) if l.distance(Point(f(m))) < .01), None)
        if l is not None: v = [p[i] for p in l.coords]; e.append((max(v)-min(v), max(0., lo-min(v), max(v)-hi)))
    return min(e)[1]
@functools.lru_cache(None)
def in_way():
    """[dict] what stands upright in a corridor between floor and 2.00 m, the width it leaves, and the doors it stands in front of"""
    H = {}; o = []
    for k, t, y, (w, h), a, b in segs():
        if abs(a[2]-b[2]) < .3: continue
        for z in DK:
            if max(a[2], b[2]) > z+.3 and min(a[2], b[2]) < z+1.8 and DK[z].hall.contains(Point(a[:2])) and not any(b_.contains(Point(a[:2])) for _, _, b_ in DK[z].shaft): H.setdefault(z, []).append((box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2), k, t, y, max(w, h)))
    for z, L in H.items():
        for g, m in group(L, .5):
            D = []
            for q in DK[z].doors:
                p = np.array(q['p'], float); n = np.array(q['n'], float) if q.get('n') is not None else np.array((1., 0.) if DK[z].hall.contains(Point(p+(.3, 0))) != DK[z].hall.contains(Point(p-(.3, 0))) else (0., 1.)); t = np.array((-n[1], n[0]))
                if Polygon([p+t*u*(q['w']/2-.01)+n*v for u, v in ((-1, -1.), (1, -1.), (1, 1.), (-1, 1.))]).intersection(g).area < 1e-4: continue
                u = [float((np.array(v)-p)@t) for v in g.exterior.coords]; D.append((q, max(0., min(u)+q['w']/2, q['w']/2-max(u))))          # the door, and the width that is left of it
            o.append(dict(z=z, box=g, m=m, left=across(DK[z].hall, g), doors=D))
    return sorted(o, key=lambda q: (-q['z'], q['box'].bounds[1]))
def door_no(z, q): return next(e['tag'] for e in A.doors(z) if e['q'] is q)
# ---- drawing
def P_(): import arch_plan; return arch_plan
def cross(ax, g, lw=.13, z=6.5):
    x0, y0, x1, y1 = g.bounds; [line(ax, [t2(a), t2(b)], PROP, lw, z) for a, b in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))]
def on(z, c): return [q for q in sleeves() if q[0] == z and c.contains(q[1].centroid)]
def pipes_on(z, c): return [q for q in stair_pipes() if q['z'][0] < z+1 and q['z'][1] > z-.5 and c.contains(Point(q['x'], q['y']))]
def casings(z, c):
    """what stands upright in a corridor, boxed in: fire pipes against the wall behind them, ducts and pipes of the air plant with a jacket: [box]"""
    o = []
    for q in in_way():
        if q['z'] == z and c.contains(q['box'].centroid) and all(m[1] == 'F' for m in q['m']):
            g = q['box']; w = nearest(DK[z].hall.boundary, g.centroid); x0, y0, x1, y1 = g.bounds
            e = AIR+PANEL_; dx, dy = g.centroid.x-w.x, g.centroid.y-w.y; o.append(box(min(w.x, x0-e*(dx < 0)), y0-e, max(w.x, x1+e*(dx > 0)), y1+e) if abs(dx) > abs(dy) else box(x0-e, min(w.y, y0-e*(dy < 0)), x1+e, max(w.y, y1+e*(dy > 0))))
        elif q['z'] == z and c.contains(q['box'].centroid): o.append(q['box'].buffer(.05, join_style=2))
    return o
def nearest(l, p): return l.interpolate(l.project(p))
def reserve(T, z, c): T.used += [T2(g.buffer(.1)) for g in casings(z, c)]
def draw_plan(ax, z, c, T, scale):
    r = .6*scale/1000          # a ring 1.2 mm across on paper, or the true size
    for g in casings(z, c): draw(ax, T2(g), '#f7d5f1', PROP, .25, 6.4)
    for z_, g, w, m in on(z, c): b = g.bounds; draw(ax, T2(g if max(b[2]-b[0], b[3]-b[1]) > 2*r else g.centroid.buffer(r)), 'none', PROP, .25, 6.6)
    for q in pipes_on(z, c): draw(ax, T2(Point(q['x'], q['y']).buffer(max(q['d']/2, r*.6))), PROP, 'none', 0, 6.6)
def keys(z, c):
    o = [('none', PROP, None, 'Sleeve in the floor, A-609')] if on(z, c) else []
    if pipes_on(z, c): o.append((PROP, 'none', None, 'Fire pipe in the stairs, A-505'))
    if casings(z, c): o.append(('#f7d5f1', PROP, None, 'Pipes or ducts in the corridor, boxed in'))
    return o
def case_depth(): return max(b.bounds[2]-b.bounds[0] for b in casings(-52, DK[-52].hall.envelope))
def rows_floor(): return [[DK[z].no, w, f'{g.centroid.x:.2f}', f'{g.centroid.y:.2f}', size(m, g), sets(m), what(m)] for z, g, w, m in sleeves()]
def rows_wall(): return [[n, f, *[f'{v:.2f}' for v in c], size(m, g), sets(m), what(m)] for n, f, c, g, m in walls()]
def rows_way(): return [[DK[q['z']].no, f"{q['box'].centroid.x:.2f}", f"{q['box'].centroid.y:.2f}", sets(q['m']), what(q['m']), f"{q['left']:.2f}", ', '.join(f'{door_no(q["z"], d)}, {v:.2f} left' for d, v in q['doors']) or '-'] for q in in_way()]
FLOORS = [('Deck', 11, 'c'), ('Place', 18, 'l'), ('x', 15, 'r'), ('y', 17, 'r'), ('Pipes, mm', 20, 'r'), ('Set', 10, 'c'), ('What', 68, 'l')]
WALLS_ = [('Hall', 52, 'l'), ('Side', 26, 'l'), ('x', 16, 'r'), ('y', 17, 'r'), ('z', 14, 'r'), ('Pipes, mm', 20, 'r'), ('Set', 10, 'c'), ('What', 50, 'l')]
WAY_ = [('Deck', 11, 'c'), ('x', 15, 'r'), ('y', 17, 'r'), ('Set', 10, 'c'), ('What', 74, 'l'), ('Left, m', 16, 'r'), ('In front of door', 38, 'l')]
def stair_view(s, x, y):
    """A-505: where the fire pipes stand in the stairs, all shafts turned the same way, and the check"""
    g = P_().stair_geo(); W, L, a = g['W'], g['L'], g['land']; ax = s.view(x, y, 210, 131, -.35, -.35, 25); T = P_().Tags(ax); s.t(x, y+135, 'C  Fire pipes on the landing at the door', 11, w='bold'); S = stair_pipes()
    draw(ax, box(-.3, -.3, L+.3, W+.3), P_().W3C, INK, .15, 2); draw(ax, box(0, 0, L, W), 'w', INK, .2, 3); draw(ax, box(L, W/2-.55, L+.3, W/2+.55), 'w', '#c0392b', .3, 3.1); [line(ax, [(a+g['G']*i, 0), (a+g['G']*i, W)], INK, .2) for i in range(g['n']//2)]; draw(ax, box(a, W/2-.05, L-a, W/2+.05), INK, 'none', 0, 4)
    G = {}
    for q in S: G.setdefault((round(q['wall']+q['d']/2, 2), round(q['side']+q['d']/2, 2), q['d']), []).append(q)
    for u, v, d in G: T.used.append(Point(L-u, v).buffer(d/2+.02))
    for (u, v, d), m in sorted(G.items(), key=lambda q: -q[0][1]): draw(ax, Point(L-u, v).buffer(d/2), PROP, 'none', 0, 6); P_().side_label(T, (L-u, v), ['Stairs '+', '.join(sorted({q['stair'][0] for q in m}))], 7, PROP, reach=(10, 13, 16, 20, 26), start=180 if d < .1 else 0)
    q = max(S, key=lambda q: q['wall']+q['d']/2); u = q['wall']+q['d']; v = q['side']+q['d']/2; adim_ = P_().adim; adim_(ax, (L-a, .95), (L-u, .95), .01, 7, f"{q['land']:.2f}")
    C_ = stair_cross(); y1 = s.table(x+224, y+125, [('Stairs', 15, 'c'), ('Pipe', 17, 'l'), ('From, to', 34, 'r'), ('To the door', 25, 'r'), ('Landing left', 27, 'r'), ('Floors', 17, 'r')], [[q['stair'], f"DN {DN[q['d']]}", f"{q['z'][0]:+.1f}, {q['z'][1]:+.1f}", f"{q['gap']:.2f}", f"{q['land']:.2f}", q['holes']] for q in S], 7, head='Pipes of set F')
    if C_: s.table(x+224, y1-16, [('Stairs', 15, 'c'), ('Pipe', 40, 'l'), ('Set', 12, 'c'), ('Height over a landing', 44, 'r')], [[a_, b_, c_, f'{v_:.2f}'] for a_, b_, c_, v_ in C_], 7, head='Pipes that cut through a stair')
def notes_():
    S = stair_pipes(); near = [q for q in S if q['gap'] < .20]; return ['#Pipes of the fire set', f"Upright fire pipes stand on the landing at the door in {len(S)} stairs. The free width of all doors stays. {min(q['land'] for q in S):.2f} m of the landing stay between pipe and first step.", *([f"In stairs {', '.join(q['stair'] for q in near)} the pipe stands {near[0]['gap']:.2f} m beside the door opening, in the walking line. Move it to the corner, as in stairs H and K."] if near else []), 'Every hole in floor or wall is sealed, 2 h. After NFPA 101 only pipes that serve the stair may pass it, to be checked against the code.']
def points():
    S = stair_pipes(); near = [q for q in S if q['gap'] < .20]; C_ = stair_cross(); W = in_way(); D = [(q, d, v) for q in W for d, v in q['doors']]; bad = [x for x in D if x[2] < B.DOOR_CLEAR]; O = []; wall = walls()
    O.append((f'{len(sleeves())} sleeves in floors and {len(wall)} holes in walls, floors and roofs of the halls', 'A-609, from the routes of sets E, F, M, P and T. None is in the 3D model. Each needs a frame and a seal, 2 h where the floor or wall has 2 h, and tight where it holds pressure', 'Structural, modeller'))
    if near: O.append((f"Stairs {', '.join(q['stair'] for q in near)}: fire pipe beside the door", f"A-505. DN {DN[near[0]['d']]} stands {near[0]['gap']:.2f} m beside the door opening and {near[0]['wall']+near[0]['d']/2:.2f} m from the wall, where people turn to the flight. Move it {near[0]['side']+near[0]['d']/2-.25:.2f} m inboard, into the corner as in stairs H and K", 'Fire protection'))
    if C_: O.append((f"{len(C_)} pipes cut through stairs {', '.join(sorted({c[0] for c in C_}))}", 'A-505: '+'; '.join(f'{t} in stairs {s}, {v:.2f} m over a landing' for s, t, k, v in C_)+'. They have to go round the shaft', 'Fire protection'))
    if S: O.append(('Fire pipes in stairs feed other rooms', f"Stairs {', '.join(q['stair'] for q in S)}. After NFPA 101 a stair may hold only what serves the stair. To be checked against the code, or give the pipes a shaft of their own", 'Fire protection, lead'))
    for q, d, v in bad: O.append((f"Door {door_no(q['z'], d)} is blocked by {what(q['m'])}", f"Deck {DK[q['z']].no}, x {q['box'].centroid.x:.2f}, y {q['box'].centroid.y:.2f}: the pipe stands in front of the door ({d.get('label', '').lower()}) and leaves {v:.2f} of {d['w']:.2f} m. Move it at least {min(abs(e-g_) for e, g_ in ((d['p'][1]+d['w']/2, q['box'].bounds[1]), (d['p'][1]-d['w']/2, q['box'].bounds[3])))+.10:.2f} m along the wall", dict(F='Fire protection', M='Mechanical', E='Electrical', P='Plumbing', T='Telecom')[sorted({m[1] for m in q['m']})[0]]))
    if W: f = [q for q in W if any(m[1] == 'F' for m in q['m'])]; O.append((f'{len(W)} groups of pipes and ducts stand upright in corridors', f"A-609. At least {min(q['left'] for q in W):.2f} m stay clear beside them. They need a casing with the rating of the corridor wall. On deck 36 it has to be {case_depth():.2f} deep, not 0.20: the pipes stand 0.20 from the wall", 'Mechanical, fire protection'))
    return O
def check():
    """[what is wrong]"""
    bad = []; stamp() == START or bad.append('routes changed during the run'); E = end_holes()
    sorted((round(y), round(x, 2), round(z, 2)) for y, x, z, *_ in E) == [(-170, -5.2, -1.2), (-170, -4.6, -1.2), (128, -5.2, -1.2), (128, -4.6, -1.2)] or bad.append(f'holes in the end walls of the port cargo bay {E}')
    all(q['gap'] > 0 for q in stair_pipes()) or bad.append('a pipe stands in the door of a stair'); min((q['left'] for q in in_way()), default=9) >= 1.12 or bad.append('less than 1.12 m left in a corridor'); return bad
