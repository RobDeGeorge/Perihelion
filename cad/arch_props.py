"""What other sets need in our rooms, and what this set proposes against it: board closets and 2 h walls of the electrical set, a place for the boards of deck 29, doors for Flight control, holes in the floors for the ducts. Read from schedules/E_*.csv and routes/M.json each time, so it follows those sets."""
import csv, functools, arch_data as A, basis as B, halls; from sheet import *; from shapely.ops import nearest_points
CLC, PROP = '#8a5a00', '#b0189a'; DEEP = .55
rd = lambda n: list(csv.DictReader(open(f'{HERE}/schedules/{n}.csv'))) if os.path.exists(f'{HERE}/schedules/{n}.csv') else []
@functools.lru_cache(None)
def closets():
    """[(tag, room, outline in the room, m wide)]: a recess for boards behind the corridor wall, opened from the corridor"""
    R = {r.id: r for r in A.ROOMS()}; out = []
    for q in rd('E_closets'):
        r = R.get(q['Room behind'])
        if r is None: out.append((q['Closet'], None, None, 0)); continue
        m = np.array([float(v) for v in q['Middle x, y'].split(',')]); w = float(q['Wide m']); c = list(r.fp.exterior.coords); a, b = min(((np.array(a), np.array(b)) for a, b in zip(c, c[1:]) if math.dist(a, b) > w), key=lambda e: LineString(e).distance(Point(m))); t = (b-a)/np.linalg.norm(b-a); n = np.array((-t[1], t[0])); m = a+t*((m-a) @ t); n = n if r.fp.contains(Point(m+n*.2)) else -n; out.append((q['Closet'], r, Polygon([m-t*w/2, m+t*w/2, m+t*w/2+n*DEEP, m-t*w/2+n*DEEP]), w))
    return out
KEEP = {}
def keep(rid):
    if not KEEP: KEEP['-'] = []; [KEEP.setdefault(r.id, []).append(g) for _, r, g, _ in closets() if r is not None]
    return KEEP.get(rid, [])
@functools.lru_cache(None)
def clash():
    """{closet: what stands in its place}. The proposed layouts keep clear of it; the rooms of the 3D model do not know it"""
    import arch_layout as Y; L = Y.everything(); out = {}
    for t, r, g, w in closets():
        if r is None: out[t] = 'the room is gone'; continue
        W, F_ = G.items(r); k = g.difference(r.fp.exterior.buffer(.1)); a = sum(p.intersection(k).area for p in F_); b = sum(p.intersection(k).area for p in W); c = sum(o['poly'].intersection(g).area for o in L.get(r.id, ([],))[0]); d = any(q['poly'] is not None and q['poly'].buffer(.1).intersects(g) for q in r.deck.doors if q.get('room') == r.id); e = r.fp.buffer(.02).covers(g)
        m = ['a partition'] if b > .02 else []; m += ['furniture of the 3D model'] if a > .02 else []; m += ['proposed furniture'] if c > .02 else []; m += ['the door'] if d else []; m += ['the wall: room too narrow'] if not e else []; m and out.__setitem__(t, ' and '.join(m))
    return out
@functools.lru_cache(None)
def halves():
    """2 h walls and second doors that the electrical set wants in its rooms: [(room, wall line, door place)]"""
    R = {r.id: r for r in A.ROOMS()}; return [(R[q['room']], LineString([(float(q['wall from x']), float(q['wall from y'])), (float(q['wall to x']), float(q['wall to y']))]), (float(q['new door x']), float(q['new door y']))) for q in rd('E_walls') if q['room'] in R]
@functools.lru_cache(None)
def boards29():
    """two electrical rooms for the boards of deck 29, one in each half of the vehicle hold against the inboard wall, near the riser. Searched: free of bays, columns, galleries, doors, refuges and of everything in the 3D model"""
    import arch_veh as VE, arch_routes as RT, arch_tanks as TK; W, D_, T_ = 5.0, 2.6, .3; out = {}
    for q, n in ((1, 'vehicle'), (-1, 'vehicle')):
        import trimesh, glob; f = [p for p in glob.glob(f'{TK.SHIP}/interior_*vehicle*collider.glb') if ('_s_' in p) == (q > 0) or not ('_s_' in p or '_p_' in p)]; hit = unary_union([l.buffer(.02) for p in f for z in (VE.F+.4, VE.F+1.2, VE.F+2.2) for l in TK.cut(os.path.basename(p)[9:-13], 2, z)]).intersection(box(-(VE.X1-.1), VE.YA+.1, VE.X1-.1, VE.YB-.1).difference(box(-VE.X0-.12, 0, VE.X0+.12, 600))); no = unary_union([hit, *[b for _, b, _ in VE.BAYS], *[s for _, _, s in VE.BAYS], *[c.buffer(.6) for c in VE.COLS], *VE.GAL, *VE.STR, *[RT.shape(r).buffer(1.2) for _, r in RT.refuges(('vehicle',))], box(-20, VE.CA-1.5, 20, VE.CB+1.5), box(-20, VE.WY-2.5, 20, VE.WY+2.5)]); best = None
        for y in np.arange(VE.YA+.5, VE.YB-W-T_, .25):
            g = box(min(q*VE.X0, q*(VE.X0+D_+T_)), y-T_, max(q*VE.X0, q*(VE.X0+D_+T_)), y+W+T_); front = box(min(q*(VE.X0+D_+T_), q*(VE.X0+D_+T_+1.2)), y, max(q*(VE.X0+D_+T_), q*(VE.X0+D_+T_+1.2)), y+W); d = abs(y+W/2-VE.WY)
            if not no.intersects(g) and not no.intersects(front) and (best is None or d < best[0]): best = (d, g, box(min(q*VE.X0, q*(VE.X0+D_)), y, max(q*VE.X0, q*(VE.X0+D_)), y+W), (q*(VE.X0+D_+T_/2), y+W/2))
        out['A' if q > 0 else 'B'] = best and best[1:]
    return out
def control():
    """the open passages into Flight control on deck 36: [(x, y), width, door number]"""
    out = []; r = next(r for r in A.ROOMS() if r.id == '36HC01'); c = list(r.fp.exterior.coords)
    for e in A.doors(-52):
        if e['q']['kind'] == 'open' and 'FLIGHT' in e['q']['label'].upper(): p = tuple(map(float, e['q']['p'])); a, b = min(((a, b) for a, b in zip(c, c[1:]) if math.dist(a, b) > .5), key=lambda s: LineString(s).distance(Point(p))); t = np.subtract(b, a); out.append((p, e['w'], e['n'], t/np.linalg.norm(t)))
    return out
@functools.lru_cache(None)
def holes():
    """holes that the ducts of the mechanical set need in a floor outside the shafts of the model: [(z of the floor, box, tags)], pieces 0.35 m from each other together"""
    f = f'{HERE}/routes/M.json'
    if not os.path.exists(f): return []
    H = {}
    for q in json.load(open(f)):
        for a, b in zip(q['pts'], q['pts'][1:]):
            if math.dist(a[:2], b[:2]) > .05 or abs(a[2]-b[2]) < SLAB: continue
            w, h = (q['w'], q['h']) if 'w' in q else (q['d'], q['d'])
            if max(w, h) < .3: continue
            for z in DK:
                if min(a[2], b[2]) < z-SLAB+.02 and max(a[2], b[2]) > z-.02: H.setdefault(z, []).append((box(a[0]-w/2, a[1]-h/2, a[0]+w/2, a[1]+h/2), q['tag'], q['sys']))
    out = []
    for z, L in H.items():
        d = DK[z]; free = unary_union([*d.ducts, *[r.fp for r in d.rooms if 'riser' in r.type.lower()], *[b for _, _, b in d.shaft], d.duct]).buffer(.35); L = [q for q in L if not free.covers(q[0]) and d.plate.covers(q[0].centroid)]
        for g in polys(unary_union([q[0].buffer(.18, join_style=2) for q in L])): m = [q for q in L if g.intersects(q[0])]; b = unary_union([q[0] for q in m]).bounds; out.append((z, box(b[0]-.05, b[1]-.05, b[2]+.05, b[3]+.05), sorted({q[1] for q in m})))
    return out
def draw(ax, z, clip, T=None, scale=250):
    import sheet as K; dr = K.draw
    for t, r, g, w in closets():
        if r is not None and r.deck.z == z and clip.contains(g.centroid): dr(ax, T2(g), '#fbe6bd', CLC, .13, 4.05)
    for r, l, p in halves():
        if r.deck.z != z or not clip.contains(r.fp.centroid): continue
        line(ax, [t2(q) for q in l.coords], PROP, .5, 4.6, (0, (4, 1.5))); ax.plot(*t2(p), marker='D', ms=2.6 if scale > 250 else 4, c=PROP, zorder=8, clip_on=False)
    if z == -24:
        for k, v in boards29().items():
            if v and clip.contains(v[0].centroid): dr(ax, T2(v[0]), PROP, 'none', 0, 4.4); dr(ax, T2(v[1]), '#f7d5f1', 'none', 0, 4.5); x, y = v[2]; dr(ax, T2(box(x-.16, y-.6, x+.16, y+.6)), 'w', PROP, .2, 4.6); T is not None and T.used.append(T2(v[0])); T is not None and P_().side_label(T, t2(v[1].centroid.coords[0]), [f'Boards deck 29, side {k}', f'{v[1].area:.0f} m², proposed'], 6.5, PROP, reach=(8, 12, 16, 21, 28, 36), clear=T2(unary_union([DK[z].wall, *[b for _, _, b in DK[z].shaft], (lambda w: box(w[0]-.6, w[2]-5.2, w[1]+.6, w[2]+.6))(__import__('arch_veh').WET29)])))
    if z == -52:
        for p, w, n, t in control():
            if clip.contains(Point(p)): a, b = np.array(p)-t*w/2, np.array(p)+t*w/2; line(ax, [t2(a), t2(b)], PROP, 1.2, 6.8); T is not None and P_().side_label(T, t2(p), ['Door proposed'], 6.5, PROP, reach=(6, 9, 13, 18, 24, 32), clear=__import__('shapely').unary_union([u.buffer(1.5*T.mm) for u in T.used if not u.buffer(.5*T.mm).contains(Point(t2(p)))]))
    for z_, g, tags in holes():
        if z_ == z and clip.contains(g.centroid): dr(ax, T2(g), 'none', PROP, .3, 6.5); x0, y0, x1, y1 = g.bounds; [line(ax, [t2(a), t2(b)], PROP, .13, 6.5) for a, b in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))]
    HO().draw_plan(ax, z, clip, T, scale)
def P_(): import arch_plan; return arch_plan
def HO(): import arch_holes; return arch_holes
def keys(z, c, deck_=True):
    """legend lines for what draw() puts on this plan"""
    out = []; any(r is not None and r.deck.z == z and c.contains(g.centroid) for _, r, g, _ in closets()) and out.append(('#fbe6bd', CLC, None, f'Board closet, {DEEP:.2f} deep, set E, A-609')); any(r.deck.z == z and c.contains(r.fp.centroid) for r, *_ in halves()) and out.append(('line', PROP, (0, (4, 1.5)), 'Wall 2 h and second door (dot), wanted by set E', .5)); any(h[0] == z and c.contains(h[1].centroid) for h in holes()) and out.append(('none', PROP, None, 'Cross: hole in the floor for ducts, proposed')); z == -52 and out.append(('line', PROP, '-', 'Door proposed, A-609', 1.2)); z == -24 and out.append(('#f7d5f1', PROP, None, 'Electrical room, proposed')); return out+HO().keys(z, c)
def points():
    c = closets(); x = clash(); fur = [t for t, m in x.items() if 'furniture' in m]; oth = [t for t in x if t not in fur]; R = {r.id: r for r in A.ROOMS()}; h = halves(); b = boards29(); ho = holes(); O = []
    if c: O.append((f'{len(c)} board closets of set E take {DEEP:.2f} m behind the corridor wall, {sum(g.area for _, r, g, _ in c if r is not None):.0f} m² of rooms', f"A-609. {len(c)-len(x)} places are free. In {len(fur)} rooms furniture of the 3D model stands there and has to move"+(f". No place at all: {', '.join(oth)}" if oth else '')+'. People who work at the boards stand in the corridor, which is the way out: only with a permit, one lane shut', 'Modeller, electrical'))
    if h: O.append((f'{len(h)} electrical rooms need a 2 h wall between side A and side B and a second door', f"Schedule E_walls.csv, magenta on the plans, not in the 3D model. Without it one fire takes both sides. Rooms with gear of 1,200 A or more or 13.8 kV (06RC08, 06RC09, 24EN111) also need hinged doors that open outward with panic bars, and two ways out: to be checked against the code (NEC 110.26, 110.33). The model has one sliding door in each", 'Lead, electrical'))
    O.append(('Batteries stand in the same rooms as switchgear', f"06RC08 and 06RC09 hold batteries, 13.8 kV gear and a transformer. Batteries need rooms of their own with 2 h walls and extract. The nearest stores, 06RP06 and 06RS06, take the argon bottles and can not serve. The next ones: {near_stores()}. They are farther off, so the battery cables get longer", 'Lead, electrical, fire'))
    if all(b.values()): O.append(('Deck 29 has no room for its boards', f"A-273: we propose two rooms of {b['A'][1].area:.0f} m² in the vehicle hold, one in each half at the inboard wall, walls W3, y {b['A'][2][1]:.1f} and {b['B'][2][1]:.1f}. They stand clear of bays, columns, doors and of everything in the 3D model", 'Lead, electrical, modeller'))
    else: O.append(('Deck 29 has no room for its boards', 'No free place was found along the inboard walls of the vehicle hold', 'Lead, electrical'))
    k = control(); O.append((f"Flight control has {len(k)} open passages, at "+' and '.join(f'({p[0]:.1f}, {p[1]:.1f})' for p, *_ in k), f"We propose a door SD1 in each, {B.DOOR_CLEAR:.2f} m clear, 45 min, tight, with lock and panic bar from inside. Now smoke, noise and people go straight in, and the clean air of the room goes out", 'Lead, modeller'))
    if ho: O.append((f'{len(ho)} hole{"s" if len(ho) > 1 else ""} in the floors outside the shafts of the model, for ducts', 'Places from routes/M.json: '+'; '.join(f"deck {DK[z].no} ({(z):+.0f}), x {g.bounds[0]:.2f} to {g.bounds[2]:.2f}, y {g.bounds[1]:.2f} to {g.bounds[3]:.2f}" for z, g, _ in ho[:4])+(f' and {len(ho)-4} more, A-609' if len(ho) > 4 else '')+'. Each needs a trimmed edge and a shaft wall W3', 'Structural, mechanical'))
    return O+HO().points()
def near_stores():
    R = [r for r in DK[68].rooms if r.type in ('Small store', 'Stores', 'Long store', 'Parts store') and r.id not in A.SODIUM]; o = []
    for i in ('06RC08', '06RC09'):
        a = next((r for r in DK[68].rooms if r.id == i), None)
        if a: b = min(R, key=lambda r: r.fp.distance(a.fp)); o.append(f'{b.id} ({b.type.lower()}, {b.fp.area:.0f} m², {b.fp.distance(a.fp):.1f} m from {i})')
    return ' and '.join(o)
