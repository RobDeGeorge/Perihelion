"""Holes that pipes, ducts and cables of the other sets need in our floors and walls, outside the shafts and riser rooms, read from routes/E, F, M, P and T.json: small sleeves on the plans, the lists on A-609, the fire pipes in the corners of the stairs on A-505, and a check that nothing stands in a corridor, a stair or in front of a door."""
import shapely, arch_data as A, basis as B, halls; from sheet import *; from collections import Counter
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
    H = {}; turn = {(w_, m_[2]) for _, _, w_, m in roofs() if w_ != 'corridor' for m_ in m}          # pipes that leave a riser room through its ceiling
    for k, t, y, (w, h), a, b in segs():
        if abs(a[2]-b[2]) < SLAB or k == 'M' and max(w, h) >= DUCT: continue
        for z in DK:
            if min(a[2], b[2]) < z-SLAB+.05 and max(a[2], b[2]) > z-.02:
                f = (z-SLAB/2-a[2])/(b[2]-a[2]); p = Point(a[0]+f*(b[0]-a[0]), a[1]+f*(b[1]-a[1])); w_ = place(z, p) or next((v for v, u in turn if u == t and any(r.id == v and r.fp.contains(p) for r in DK[z].rooms)), None)
                if w_: H.setdefault((z, w_), []).append((box(p.x-w/2, p.y-h/2, p.x+w/2, p.y+h/2), k, t, y, max(w, h)))
    return sorted(((z, g, w_, m) for (z, w_), L in H.items() for g, m in group(L, .30)), key=lambda q: (-q[0], q[1].bounds[1]))
@functools.lru_cache(None)
def roofs():
    """[(z of the deck below, box, place, pieces)] pipes, ducts below 0.30 and cables that go up through a ceiling into closed space, where no deck lies on it. In a riser room only those that turn away before the next deck"""
    H = {}
    for k, t, y, (w, h), a, b in segs():
        if abs(a[2]-b[2]) < SLAB or a[:2] != b[:2] or k == 'M' and max(w, h) >= DUCT: continue
        p = Point(a[:2]); lo, hi = sorted((a[2], b[2]))
        for z in DK:
            c = z+PITCH-SLAB; r = next((r for r in DK[z].rooms if r.fp.contains(p)), None); n = min((v for v in DK if v > z), default=999)
            if not (lo < c-.02 and hi > c+.05) or r is not None and r.h > PITCH or any(g.contains(p) for g in DK[z].ducts) or any(g.contains(p) for _, _, g in DK[z].shaft) or z+PITCH in DK and place(z+PITCH, p) is not None or z+PITCH in DK and DK[z+PITCH].plate.contains(p): continue
            w_ = r.id if r is not None else 'corridor' if DK[z].hall.contains(p) else None
            if w_ and not ('riser' in getattr(r, 'type', '').lower() and hi > n-SLAB): H.setdefault((z, w_), []).append((box(p.x-w/2, p.y-h/2, p.x+w/2, p.y+h/2), k, t, y, max(w, h)))
    return sorted(((z, g, w_, m) for (z, w_), L in H.items() for g, m in group(L, .30)), key=lambda q: (-q[0], q[1].bounds[1]))
def what(m):
    t = sorted({(q[1], q[2]) for q in m}); return ', '.join(dict.fromkeys(b for _, b in t))
def sets(m): return ', '.join(sorted({q[1] for q in m}))
size = lambda m, g: f'{len(m)} x {max(q[4] for q in m)*1000:.0f}' if len(m) > 1 else f'{m[0][4]*1000:.0f}'
# ---- walls of the halls
def _prop(n): g = Polygon(halls.PROP['outer']); return g if n.endswith('starboard') else affinity.scale(g, -1, 1, origin=(0, 0))
@functools.lru_cache(None)
def foot():
    """{hall: its real outline} of the halls whose walls do not all stand square to the ship"""
    return {**{f'Propellant hall, {m}': _prop(m) for m in ('starboard', 'port')}, **{f'{r.type}, {"starboard" if r.id[3] == "S" else "port"}': r.fp for r in A.ROOMS() if r.id in ('38HS01', '38HP01')}}
def boxes():
    S, N, T, Q, PR, OX, SH, CI = halls.SPINE, halls.NAC, halls.TANK, halls.PLANT, halls.PROP, halls.OXY, halls.SHIELD, halls.CIST; o = []
    for m, k in (('starboard', 1), ('port', -1)):
        for n, x0, x1, y0, y1, z0, z1 in ((f'Spine cargo bay, {m}', S['x0'], S['x1'], S['y0'], S['y1'], S['z0'], S['z1']), (f'Nacelle drive, {m}', N['x']-N['half'], N['x']+N['half'], N['y0'], N['y1'], N['floor'], N['top']), (f'Heat exchanger hall, {m}', 37., 83., -384., -304., -24., 24.), (f'Water tank gallery, {m}', T['x0'], T['xg'], T['y0'], T['yg'], T['z0'], T['z1']), (f'Propellant hall, {m}', PR['x0'], 80.5, PR['y0'], PR['y1'], PR['floor'], PR['top'])): o.append((n, (min(k*x0, k*x1), y0, z0), (max(k*x0, k*x1), y1, z1)))
    for r in A.ROOMS():
        if r.id in ('38HS01', '38HP01', '01BF01'): b = r.fp.bounds; o.append((r.type if r.id == '01BF01' else f'{r.type}, {"starboard" if r.id[3] == "S" else "port"}', (b[0], b[1], r.deck.z), (b[2], b[3], r.deck.z+r.h)))
    o += [('Upper oxygen room', (-OX['hx'], OX['y0'], OX['up'][0]), (OX['hx'], OX['y1'], OX['up'][1])), ('Lower oxygen room', (-OX['hx'], OX['y0'], OX['low'][0]), (OX['hx'], OX['y1'], OX['low'][1])), ('Shield tank', (-SH['hx'], SH['y0'], SH['z0']), (SH['hx'], SH['y1'], SH['z1'])), ('Coolant cistern', (-CI['hx'], CI['y0'], CI['z0']), (CI['hx'], CI['y1'], CI['z1']))]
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
                    if n in foot() and not (foot()[n].buffer(.05).contains(Point(p[:2])) and (i == 2 or foot()[n].exterior.distance(Point(p[:2])) < .06)): continue        # outside the real outline there is no wall and no floor. Of the walls that run at an angle only the straight parts, see slant()
                    if not (lo[u] < p[u] < hi[u] and lo[q] < p[q] < hi[q]) or st.contains(Point(p[:2])): continue
                    dim = (w, h); H.setdefault((n, FACE[i, e], i, v), []).append((box(p[u]-dim[0]/2, p[q]-dim[1]/2, p[u]+dim[0]/2, p[q]+dim[1]/2), k, t, y, max(w, h)))
    o = []
    for (n, f, i, v), L in H.items():
        for g, m in group(L, .30): c = [g.centroid.x, g.centroid.y]; c.insert(i, v); o.append((n, f, c, g, m))
    return sorted(o, key=lambda q: (q[0], q[2][1], q[2][0]))
@functools.lru_cache(None)
def slant():
    """[(hall, 'slanted wall', (x, y, z), box, pieces)] what passes a wall of foot() that stands at an angle to the ship, taken where the middle line crosses it"""
    H = {}; Z = {n: (lo[2], hi[2]) for n, lo, hi in boxes()}
    for k, t, y, (w, h), a, b in segs():
        if a[:2] == b[:2]: continue
        l = LineString([a[:2], b[:2]])
        for n, g in foot().items():
            for p, q in zip(g.exterior.coords, g.exterior.coords[1:]):
                if min(abs(p[0]-q[0]), abs(p[1]-q[1])) < .05 or not l.crosses(LineString([p, q])): continue
                c = l.intersection(LineString([p, q])); z = a[2]+(b[2]-a[2])*math.dist(a[:2], c.coords[0])/l.length
                if Z[n][0] < z < Z[n][1]: H.setdefault((n, p, q), []).append((c, z, k, t, y, max(w, h)))
    return [(n, 'slanted wall', (c.x, c.y, z), box(c.x-d/2, z-d/2, c.x+d/2, z+d/2), [(box(c.x-d/2, z-d/2, c.x+d/2, z+d/2), k, t, y, d)]) for (n, _, _), L in H.items() for c, z, k, t, y, d in L]
# holes that sets P, F and M ask for and that no route shows yet: (hall, wall, (x, y, z), size in m, set, what), cad/COORDINATION.md
SHAFTS = [('RCL-N', (-14.25, -332.35), 1.70), ('RCL-S', (12.50, -361.), 1.70)]          # M-251, clear width; from the floor of the hall, -32, up into a head box under the floor of the tank, +32 to +36
RCX = [('RCX-N', -14.25, -330.), ('RCX-S', 22.90, -360.)]; RHOLE = 1.90          # hole in the roof of the hall for a shaft with its steel
ASKED = [*[('Reactor hall', f'cell {c}', (x, y, -28.43), .15, 'F', 'argon') for c, x, y in (('A1', 24.30, -344.20), ('A2', .20, -319.70), ('B1', -24.30, -343.80), ('B2', -.20, -368.30))], ('Upper engine plant', 'forward wall', (2.20, -388., 34.35), .15, 'P', 'drain of the tray'),
    *[('Lower oxygen room', 'floor', (k*13., -295.2, -36.), .90, 'P', 'drain') for k in (1, -1)], *[('Under the cistern', 'rib, y -354 to -346', (k*13., -350., None), .90, 'P', 'drain') for k in (1, -1)], *[('Hull, belly', 'plate', (k*13., -302., None), .30, 'P', 'drain') for k in (1, -1)], *[('Reactor hall', f'roof, shaft {n}', (*p, 32.), (RHOLE, RHOLE), 'M', 'cooling of the reactor') for n, p, _ in SHAFTS], *[('Reactor hall', f'floor, foot of {n}', (*p, -32.), (RHOLE, RHOLE), 'M', 'cooling, opens down to the cistern') for n, p, _ in SHAFTS], *[('Shield tank', f'floor under {n}', (x, y, 36.), (1.70, 1.70), 'M', '8 sleeves inside this square, cooling') for n, x, y in RCX]]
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
def swing(z):
    """[(name, area that has to stay free, width)] leaves that swing into the corridor: board closets of set E, and the hinged doors that its rooms of 1,200 A need"""
    import arch_props as PR; o = []
    for t, r, g, w in PR.closets():
        if r is None or r.deck.z != z: continue
        c = np.array(g.exterior.coords); n = (c[1]-c[2])/PR.DEEP; o.append((f'closet {t}', unary_union([g, shapely.affinity.translate(g, *(n*(.3+w/2)))]).convex_hull.intersection(DK[z].hall)))
    return o+[(f"door of {q['room']}, hinged", Point(q['p']).buffer(q['w']/2+.1, cap_style=3).union(Point(q['p']).buffer(q['w']+.15)).intersection(DK[z].hall)) for q in DK[z].doors if q.get('room') in ('06RC08', '06RC09', '24EN111')]
@functools.lru_cache(None)
def near_doors():
    """[(what stands upright, [(door, m beside its opening, 0 = in front)])] doors, pressure doors of our proposal, and the doors proposed for Flight control, within 1 m"""
    import arch_life as LF, arch_props as PR; o = []
    for q in in_way():
        z, g = q['z'], q['box']; L = []
        for d in DK[z].doors:
            p = np.array(d['p'], float); t = np.array(d['t'], float) if d.get('t') is not None else np.array((0., 1.) if DK[z].hall.contains(Point(p+(.3, 0))) != DK[z].hall.contains(Point(p-(.3, 0))) else (1., 0.)); L.append((door_no(z, d), p, t, d['w']/2))
        for i, (p, t, w, *_) in enumerate(LF.pressure(z)[0] if DK[z].paths else []): L.append((A.bulk_tag(z, i), np.array(p, float), np.array(t, float), w))
        r = []
        for n, p, t, w in L:
            e = [np.array(v)-p for v in g.exterior.coords[:-1]]; u = [float(v @ t) for v in e]; v_ = [abs(float(v[0]*t[1]-v[1]*t[0])) for v in e]; gap = max(0., min(u)-w, -max(u)-w)
            if gap < 1. and min(v_) < 1.: r.append((n, gap))
        o.append((q, sorted(r, key=lambda x: x[1]), [n for n, a in swing(z) if a.intersects(g)]))
    return o
CAB = (.90, .25)          # assumed: width and depth of a hose cabinet, set F gives none
def bridge():
    """hose station FH-01-4 beside the door of the Bridge: (m from its cabinet to the opening, to the end of the pocket for the leaf, clear width of the corridor in front of the cabinet)"""
    d = next(q for q in DK[88].doors if q['kind'] == 'room'); q = [q for q in in_way() if q['z'] == 88 and q['box'].centroid.distance(Point(d['p'])) < 4 and q['box'].centroid.y > 202]
    if len(q) != 1: return None
    x = abs(q[0]['box'].centroid.x-d['p'][0])-CAB[0]/2-d['w']/2; return x, x-d['w']-A.LAP, DK[88].hall.bounds[3]-DK[88].hall.bounds[1]-CAB[1]
def hung():
    """mains of the hangar bays over the ceiling of deck 35, outside the bays: [(tag, m, z)], and whether set S has steel within 1 m of them"""
    bay = unary_union([r.fp for r in A.ROOMS() if r.id in ('38HS01', '38HP01')]); o = {}; S = [(a, b) for q in json.load(open(f'{HERE}/routes/S.json')) for a, b in zip(q['pts'], q['pts'][1:])] if os.path.exists(f'{HERE}/routes/S.json') else []; near = False
    for k, t, y, (w, h), a, b in segs():
        if k == 'F' and 'main of bay' in t and a[2] == b[2] and a[2] > -48+PITCH-SLAB:
            l = LineString([a[:2], b[:2]]).difference(bay)
            if l.length > .01: o.setdefault(t, [0, a[2], w]); o[t][0] += l.length; near |= any(max(a_[2], b_[2]) > a[2]-1 and min(a_[2], b_[2]) < a[2]+1 and l.distance(LineString([a_[:2], b_[:2]]) if a_[:2] != b_[:2] else Point(a_[:2])) < 1 for a_, b_ in S)
    return [(t, *v) for t, v in o.items()], near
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
    for z_, g, w, m in roofs():
        if z_ == z and c.contains(g.centroid): draw(ax, T2(g if max(g.bounds[2]-g.bounds[0], g.bounds[3]-g.bounds[1]) > 2*r else g.centroid.buffer(r)), 'none', PROP, .25, 6.6, ls=(0, (2, 1.2)))
    for q in pipes_on(z, c): draw(ax, T2(Point(q['x'], q['y']).buffer(max(q['d']/2, r*.6))), PROP, 'none', 0, 6.6)
def keys(z, c):
    o = [('none', PROP, None, 'Sleeve in the floor, A-609')] if on(z, c) else []
    if any(q[0] == z and c.contains(q[1].centroid) for q in roofs()): o.append(('none', PROP, None, 'Dashed: sleeve in the ceiling, A-609'))
    if pipes_on(z, c): o.append((PROP, 'none', None, 'Fire pipe in the stairs, A-505'))
    if casings(z, c): o.append(('#f7d5f1', PROP, None, 'Pipes or ducts in the corridor, boxed in'))
    return o
def cased():
    """[(m from the wall to the face of the casing, what)] fire pipes on deck 36"""
    o = []
    for q in in_way():
        if q['z'] == -52 and sets(q['m']) == 'F': g = q['box'].centroid; o.append((g.distance(DK[-52].hall.boundary)+max(m[4] for m in q['m'])/2+AIR+PANEL_, what(q['m'])))
    return sorted(o, reverse=True)
def rows_roof(): return [[DK[z].no, w, f'{g.centroid.x:.2f}', f'{g.centroid.y:.2f}', size(m, g), sets(m), what(m)] for z, g, w, m in roofs()]
def rows_floor(): return [[DK[z].no, w, f'{g.centroid.x:.2f}', f'{g.centroid.y:.2f}', size(m, g), sets(m), what(m)] for z, g, w, m in sleeves()]
def rows_wall(): return [[n, f, *[f'{v:.2f}' for v in c], size(m, g), sets(m), what(m)] for n, f, c, g, m in sorted(walls()+slant(), key=lambda q: (q[0], q[2][1], q[2][0]))]+[[n, f, f'{p[0]:.2f}', f'{p[1]:.2f}', '-' if p[2] is None else f'{p[2]:.2f}', f'{d*1000:.0f}' if not isinstance(d, tuple) else f'{d[0]*1000:.0f} x {d[1]*1000:.0f}', k, w+', asked'] for n, f, p, d, k, w in ASKED]
def rows_way(): return [[DK[q['z']].no, f"{q['box'].centroid.x:.2f}", f"{q['box'].centroid.y:.2f}", sets(q['m']), what(q['m']), f"{q['left']:.2f}", ', '.join(f'{door_no(q["z"], d)}, {v:.2f} left' for d, v in q['doors']) or ', '.join(f'{n}, {v:.2f} beside' for n, v in r[:1]) or '-'] for q, r, _ in near_doors()]
FLOORS = [('Deck', 11, 'c'), ('Place', 18, 'l'), ('x', 15, 'r'), ('y', 17, 'r'), ('Pipes, mm', 20, 'r'), ('Set', 10, 'c'), ('What', 68, 'l')]
WALLS_ = [('Hall', 52, 'l'), ('Side', 26, 'l'), ('x', 16, 'r'), ('y', 17, 'r'), ('z', 14, 'r'), ('Pipes, mm', 20, 'r'), ('Set', 10, 'c'), ('What', 50, 'l')]
WAY_ = [('Deck', 11, 'c'), ('x', 15, 'r'), ('y', 17, 'r'), ('Set', 10, 'c'), ('What', 74, 'l'), ('Left, m', 16, 'r'), ('Door within 1 m', 38, 'l')]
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
    O.append((f'{len(sleeves())} sleeves in floors, {len(roofs())} in ceilings under closed space, and {len(wall)} holes in walls, floors and roofs of the halls', 'A-609 and A-618, from the routes of sets E, F, M, P and T. None is in the 3D model. Each needs a frame and a seal, 2 h where the floor or wall has 2 h, and tight where it holds pressure', 'Structural, modeller'))
    if near: O.append((f"Stairs {', '.join(q['stair'] for q in near)}: fire pipe beside the door", f"A-505. DN {DN[near[0]['d']]} stands {near[0]['gap']:.2f} m beside the door opening and {near[0]['wall']+near[0]['d']/2:.2f} m from the wall, where people turn to the flight. Move it {near[0]['side']+near[0]['d']/2-.25:.2f} m inboard, into the corner as in stairs H and K", 'Fire protection'))
    if C_: O.append((f"{len(C_)} pipes cut through stairs {', '.join(sorted({c[0] for c in C_}))}", 'A-505: '+'; '.join(f'{t} in stairs {s}, {v:.2f} m over a landing' for s, t, k, v in C_)+'. They have to go round the shaft', 'Fire protection'))
    if S: O.append(('Fire pipes in stairs feed other rooms', f"Stairs {', '.join(q['stair'] for q in S)}. After NFPA 101 a stair may hold only what serves the stair. To be checked against the code, or give the pipes a shaft of their own", 'Fire protection, lead'))
    for q, d, v in bad: O.append((f"Door {door_no(q['z'], d)} is blocked by {what(q['m'])}", f"Deck {DK[q['z']].no}, x {q['box'].centroid.x:.2f}, y {q['box'].centroid.y:.2f}: the pipe stands in front of the door ({d.get('label', '').lower()}) and leaves {v:.2f} of {d['w']:.2f} m. Move it at least {min(abs(e-g_) for e, g_ in ((d['p'][1]+d['w']/2, q['box'].bounds[1]), (d['p'][1]-d['w']/2, q['box'].bounds[3])))+.10:.2f} m along the wall", dict(F='Fire protection', M='Mechanical', E='Electrical', P='Plumbing', T='Telecom')[sorted({m[1] for m in q['m']})[0]]))
    if W: f = [q for q in W if any(m[1] == 'F' for m in q['m'])]; O.append((f'{len(W)} groups of pipes and ducts stand upright in corridors', f"A-609. At least {min(q['left'] for q in W):.2f} m stay clear beside them. They need a casing with the rating of the corridor wall. On deck 36 the fire pipes stand off the wall, so the casings are {cased()[-1][0]:.2f} to {cased()[0][0]:.2f} deep, the deepest at {cased()[0][1]}", 'Mechanical, fire protection'))
    H, steel = hung()
    if H and not steel: O.append(('Fire mains of the hangar bays: nothing to hang them from', 'Over the ceiling of deck 35 they cross closed space: '+'; '.join(f'bay {t[-1]}, DN {DN[w]}, {m:.1f} m at z {z:.2f}' for t, m, z, w in H)+'. No steel is drawn there. Hangers, and beams to carry them, are needed', 'Structural, fire protection'))
    for q, r, w in near_doors():
        if w: O.append((f"{what(q['m'])} stands in the swing of {', '.join(w)}", f"Deck {DK[q['z']].no}, x {q['box'].centroid.x:.2f}, y {q['box'].centroid.y:.2f}. Move the pipe or the closet", 'Lead'))
    return O
def check():
    """[what is wrong]"""
    bad = []; stamp() == START or bad.append('routes changed during the run'); E = end_holes()
    sorted((round(y), round(x, 2), round(z, 2)) for y, x, z, *_ in E) == [(-170, -5.2, -1.2), (-170, -4.6, -1.2), (128, -5.2, -1.2), (128, -4.6, -1.2)] or bad.append(f'holes in the end walls of the port cargo bay {E}')
    all(q['gap'] > 0 for q in stair_pipes()) or bad.append('a pipe stands in the door of a stair'); min((q['left'] for q in in_way()), default=9) >= 1.12 or bad.append('less than 1.12 m left in a corridor'); v = bridge(); (v and min(v[:2]) > 0 and v[2] >= 1.12) or bad.append(f'hose station beside the door of the Bridge {v}'); any(n.startswith('PD') and g_ == 0 for _, r, _ in near_doors() for n, g_ in r) and bad.append('something stands in a pressure door'); return bad
