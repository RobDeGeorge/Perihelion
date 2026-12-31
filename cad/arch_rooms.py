"""A-2xx: furnished room types, enlarged plans of the cores, proposed layouts of the shaped rooms."""
import arch_data as A, arch_layout as Y, arch_plan as P, basis as B; from sheet import *; from arch_plan import adim, Tags, tbox, width
from collections import Counter
import re
def room_kinds():
    """one furnished example of every room type that has a 3D model"""
    seen = {}
    for z in sorted(DK, reverse=True):
        for r in DK[z].rooms: r.at and r.area != 'Hangar' and seen.setdefault(r.type, r)
    return sorted(seen.items(), key=lambda q: (q[0] in ('First aid', 'Suit store'), q[0]))          # new types at the end: the numbers of the sheets stay
def nom(L):
    """the model rounds corners to 10 mm; a length within 15 mm of the 50 mm planning module is shown as that module"""
    m = round(L/.05)*.05; return f'{m if abs(m-L) < .015 else L:.2f}'
def basis_lines(t):
    q = B.TYPES[t]; f = A.finish(t); return ['#Design basis', f"People {q['people']:.0f}. Light {q['lux']:.0f} lux. Noise at most NC {q['nc']:.0f}", 'Fixtures: '+(', '.join(f'{n} {B.FIXTURES[k]}' for k, n in q['fixtures'].items()) or 'none'), f'Floor {f[0]}, base {f[1]}, wall {f[2]}, ceiling {f[3]}, see A-606. Wall to the corridor {A.wall_type(t)}']
SRC_PY = dict(zip(['Air plant', 'Bridge', 'Briefing room', 'Computer room', 'Crew cabin', 'Deep store', 'EVA prep', 'Escape pods', 'Galley', 'Gym', 'Hydroponics', 'Laboratory', 'Laundry', 'Lounge', 'Machinery room', 'Medbay', 'Mess hall', 'Observation room', 'Office', 'Officer cabin', 'Operations room', 'Pilot cabin', 'Power room', 'Reactor control', 'Senior cabin', 'Stores', 'Storm shelter', 'Tank room', 'Vault', 'Workshop', 'First aid', 'Suit store'], 'air bridge brief comp cabin deep eva pods galley gym hydro lab laundry lounge mach medbay mess observe office officer ops pilot power reactor senior stores shelter tankroom vault shop firstaid suitstore'.split()))
def contents(kind):
    """the first sentences of the model file of the room, which say what stands in it"""
    import ast
    if kind == 'Bridge': return 'consoles along the windows, two sunk control pits, desks and seats.' if False else 'the list of the bridge is in source/bridge.py.'
    f = os.path.join(HERE, '../source', SRC_PY[kind]+'.py'); d = (ast.get_docstring(ast.parse(open(f).read())) or '').split('\n\n')[0].replace('\n', ' '); d = d.split(': ', 1)[-1] if ': ' in d[:40] else d; d = re.split(r'(?:Room space|Same room space|Settings|Three settings|Three sets|Setting )', d)[0].strip(); assert len(d) > 30, (kind, d); return d
def pieces(r, inv):
    """furniture of a room with its height: [(outline in sheet space, bottom, top)], largest first. Parts inside a larger outline that are not higher belong to it"""
    Q = [(affinity.translate(affinity.rotate(inv(G.fit(r, g)), 0), 0, 0), a, b) for g, a, b in G.furniture(r.type)]; out = []
    for p in sorted(map(inv, G.items(r)[1]), key=lambda p: -p.area):
        q = max(Q, key=lambda q: q[0].intersection(p).area/max(q[0].union(p).area, 1e-9)); out.append((p, q[1], q[2]))
    return out
def dim_clear(ax, a, b, offs, size, txt, solid):
    """dimension at the first distance where its number does not stand on a wall or on furniture"""
    a_, b_ = np.array(a, float), np.array(b, float); d = (b_-a_)/np.linalg.norm(b_-a_); n = np.array((-d[1], d[0]))
    for o in offs:
        an = math.atan2(d[1], d[0]); an = an-math.pi if an > 1.572 else an+math.pi if an <= -1.57 else an; m = (a_+b_)/2+n*o*ax.mm+np.array((-math.sin(an), math.cos(an)))*1.6*ax.mm; L = width(txt)*size/2*ax.mm+.6*ax.mm
        if solid.distance(LineString([m-d*L, m+d*L])) > size*.25*ax.mm: break
    else: print('DIMENSION ON A WALL', txt)
    return adim(ax, a, b, o, size, txt)
def room_sheet(no, kind, pdf):
    r = dict(room_kinds())[kind]; L = [q for q in A.ROOMS() if q.type == kind]; n = len(L); a = r.at; inv = lambda g: affinity.rotate(affinity.translate(g, -a['at'][0], a['at'][2]), -math.degrees(a['yaw']), origin=(0, 0)); d = r.deck; fp = inv(r.fp); b = fp.bounds; w, h = b[2]-b[0], b[3]-b[1]; sc = next(k for k in (20, 25, 50, 75, 100) if (w+2.2)*1000/k < 628 and (h+3)*1000/k < 440)
    s = Sheet(no, kind, sc, f'Typical of {n}. Drawn from {r.id}' if n > 1 else r.id, where=(r.deck.z, r.fp)); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc); near = r.fp.buffer(1.7, join_style=2); draw(ax, inv(d.hall.intersection(near)), HALLC, 'none', 0, 1); cutters = unary_union(d.cut+d.glaz)
    used = {}
    for k, g in A.walls(d.z).items():
        q = inv(g.difference(cutters).intersection(near)); draw(ax, q, P.BWALL[k], 'none', 0, 4)
        if q.area > .05: used[k] = q
    solid = unary_union([*used.values(), *map(inv, d.glaz)])
    [draw(ax, inv(g), '#cfe8f7', GLAZ, .18, 4.1) for g in d.glaz if g.intersects(r.fp.buffer(.3))]; draw(ax, inv(r.fp), 'w', 'none', 0, 1.2); low = b[1]; W_, F = G.items(r); PC = pieces(r, inv); [draw(ax, p, FURN, '#66727c', .18, 3) for p, _, _ in PC]; [draw(ax, inv(p), WALLC, 'none', 0, 3.5) for p in W_]; num = []; T = Tags(ax); T.used += [inv(p) for p in W_]
    for p, z0, z1 in PC:
        c = p.representative_point(); m_ = 5.2*ax.mm; i = len(num)+1
        if p.area < .12 or min(p.bounds[2]-p.bounds[0], p.bounds[3]-p.bounds[1]) < m_ or i > (24 if kind == 'Bridge' else 40): continue
        q = [(p.centroid.x, p.centroid.y), (c.x, c.y)]+[(p.bounds[0]+(p.bounds[2]-p.bounds[0])*u, p.bounds[1]+(p.bounds[3]-p.bounds[1])*v) for u in (.1, .3, .5, .7, .9) for v in (.1, .3, .5, .7, .9)]; q = next((k for k in q if p.contains(Point(k)) and T.free(tbox(*k, [str(i)], 7, 0, ax.mm))), None)
        if q: T.put(*q, [str(i)], 7, 0, INK, None); b_ = p.minimum_rotated_rectangle.exterior.coords; e_ = sorted((math.dist(b_[0], b_[1]), math.dist(b_[1], b_[2]))); num.append([str(i), f'{e_[1]:.2f} x {e_[0]:.2f}', f'{z1:.2f}'+(f', from {z0:.2f}' if z0 > .15 else '')])
    e = next(e for e in A.doors(d.z) if e['room'] is r); g = inv(e['q']['poly']); draw(ax, g, 'w', '#c0392b', .25, 4.2); gb = g.bounds; low = min(low, gb[1])
    adim(ax, (gb[0], gb[1]), (gb[2], gb[1]), -8, 7, nom(gb[2]-gb[0])); ax.text((gb[0]+gb[2])/2, gb[1]-14*ax.mm, e['tag'], fontsize=7, ha='center', va='center', color='#8a2b1c', zorder=10)
    x0, x1 = b[0], b[2]; adim(ax, (x0, low), (gb[0], low), -21, 7, nom(gb[0]-x0)) if gb[0]-x0 > .3 else None; adim(ax, (gb[2], low), (x1, low), -21, 7, nom(x1-gb[2])) if x1-gb[2] > .3 else None; adim(ax, (x0, low), (x1, low), -30, 9, nom(w)); side = [-24, -34, -44, -54, -64, -74]; dim_clear(ax, (b[2], b[1]), (b[2], b[3]), side, 9, nom(h), solid)
    if kind != 'Bridge':
        xs = sorted(inv(Point(p)).x for p in r.wins); xs = [b[0], *xs, b[2]]; [adim(ax, (p, b[3]+SKIN), (q, b[3]+SKIN), 6, 7, nom(q-p)) for p, q in zip(xs, xs[1:]) if r.wins and q-p > .15]
    s.t(VX, 572, 'Windows are dimensioned to their centres', 7, c='#5d6a75') if kind != 'Bridge' and r.wins else None; s.bar(36, 22, sc)
    y = s.notes([f'#{kind}', f'Floor area {r.fp.area:.1f} m². Clear size {nom(w)} x {nom(h)} m'+(f', ceiling height {r.h:.2f} m' if kind == 'Bridge' else f', room height {r.h:.2f} m'), f"Windows {len(r.wins)}: {', '.join(f'{n} of type {k}' for k, n in sorted(Counter(map(A.wn, A.window_leans(r.id))).items()))}, 0.90 x 1.35 m in level view, sill at 1.25 m. A-605" if r.wins else 'No windows: this room is inside the ship' if kind != 'Bridge' else 'Glazing is one continuous band', *([f'Clear height above the raised floor {r.h-.10:.2f} m: floor F5 is 0.10 high'] if A.finish(kind)[0] == 'F5' else []), f"Door {e['tag']}, type {e['type']}, {e['w']:.2f} x {G.DOOR_H:.2f} m, {A.hours(e['rate'])}, hardware {e['hw']}", *basis_lines(kind), '#Drawing', 'Furniture is drawn from the collision shapes of the 3D model, so rounded items look square. Loose items with no collision are left out. The model gives no name to a single shape: the numbers are for the sizes below the plan. In the room, after its model file: '+contents(kind),  'The model rounds to 10 mm; lengths within 15 mm of the 50 mm module are shown as the module.', '#Rooms of this type', ', '.join(q.id for q in L)], size=7.6, width=62)
    if num:
        n_ = math.ceil(len(num)/4) if len(num) > 6 else len(num); q_ = [num[i:i+n_] for i in range(0, len(num), n_)]; y_ = 30+(n_+1)*5.6+8; low_ = VY+(low-oy)/ax.mm-38
        if y_ < low_: [s.table(110+i*142, y_, [('No.', 12, 'r'), ('Size on plan, m', 44, 'l'), ('Height, m', 52, 'l')], L_, 7, **({'head': 'Items on the plan'} if i == 0 else {})) for i, L_ in enumerate(q_)]
        else: print('NO ROOM FOR THE LIST OF ITEMS', no, y_, low_)
    NAMES = {'W1': 'Wall W1, party wall', 'W2': 'Wall W2, 1 h', 'W3': 'Wall W3, 2 h', 'W4': 'Wall W4, storm shelter', 'H1': 'Hull wall H1', 'V0': 'Closed void, not a wall', 'PB1': 'Pressure wall PB1'}
    s.key([*[(P.BWALL[k], INK, None, NAMES[k]) for k in used], (FURN, '#66727c', None, 'Furniture'), ('#cfe8f7', GLAZ, None, 'Window'), ('w', '#c0392b', None, 'Sliding door')], max(y-3, 232)); s.save(pdf)
# ---- shaped rooms
CLEAR_TXT = {'Washroom': 'In front of every fixture 0.90 is kept clear (ADA asks for 0.76 x 1.22). One cubicle of each washroom over 30 m² should be made 1.60 x 2.00 for a user with a stretcher or chair: not drawn, open point.', 'Electrical room': 'Clear in front of electrical equipment 1.07, after NEC 110.26 for 480Y/277 V, condition 2. Final equipment and its places: see the electrical sheets.', 'Telecom room': 'Clear 1.00 in front of and behind the racks, after TIA-569. Two in-room coolers, one is spare. Final racks: see the telecom sheets.', 'Air handling room': 'The coil comes out sideways, so the space in front is as deep as the unit. Final unit sizes: see the mechanical sheets.', 'Pump room': 'Clear 0.90 round pumps, so a motor can be lifted out. Final sizes: see the mechanical and plumbing sheets.', 'Plant room': 'Skids of 3.00 x 1.40 hold the space. The trades name them. Clear 1.20 between skids.'}
def examples(kind):
    """smallest, middle and largest room of a type, no two alike"""
    L = sorted([r for r in A.ROOMS() if r.type == kind and r.shaped], key=lambda r: r.fp.area); q = [L[len(L)//2], L[0], L[int(len(L)*.85)]] if len(L) > 2 else L; out = []
    for r in q:
        if all(abs(r.fp.area-o.fp.area) > 1.5 for o in out): out.append(r)
    return out
def layout_view(s, ax, r, at, items, T, first=True):
    """draws one room with its layout; at = where its box starts in view metres"""
    d = r.deck; an = -math.degrees(math.atan2(r.along[1], r.along[0])); g0 = affinity.rotate(r.fp, an, origin=(0, 0)); flip = 180 if affinity.rotate(Point(*r.out), an, origin=(0, 0)).y < 0 else 0; g0 = affinity.rotate(r.fp, an+flip, origin=(0, 0)); b = g0.bounds; tr = lambda g: affinity.translate(affinity.rotate(g, an+flip, origin=(0, 0)), at[0]-b[0], at[1]-b[1]); near = r.fp.buffer(1.0, join_style=2)
    draw(ax, tr(d.hall.intersection(near)), HALLC, 'none', 0, 1); draw(ax, tr(d.duct.intersection(near)), DUCTC, 'none', 0, 1); cutters = unary_union(d.cut+d.glaz); [draw(ax, tr(g.difference(cutters).intersection(near)), P.BWALL[k], 'none', 0, 4) for k, g in A.walls(d.z).items()]; [draw(ax, tr(g), '#cfe8f7', GLAZ, .18, 4.1) for g in d.glaz if g.intersects(r.fp.buffer(.3))]; fp = tr(r.fp); draw(ax, fp, 'w', 'none', 0, 1.2)
    for o in items: draw(ax, tr(o['clear']), '#eef6fb', '#8fb6cf', .13, 2, ls=(0, (4, 3)))
    for o in items: draw(ax, tr(o['poly']), P.PROP, '#4f6b57', .2, 3)
    e = next(e for e in A.doors(d.z) if e['room'] is r)
    for e in [e for e in A.doors(d.z) if e['room'] is r]:
        draw(ax, tr(e['q']['poly']), 'w', '#c0392b', .25, 4.2); n = tr(Point(np.array(e['q']['p'])-e['q']['n']*4*ax.mm)); T.put(n.x, n.y, [e['tag']], 6, 0 if abs(tr(Point(np.array(e['q']['p'])+e['q']['t'])).y-tr(Point(e['q']['p'])).y) < .7 else 90, '#8a2b1c')
    e = next(e for e in A.doors(d.z) if e['room'] is r); gp = tr(e['q']['poly'])
    P2 = fp if fp.exterior.is_ccw else Polygon(list(fp.exterior.coords)[::-1]); q = list(P2.exterior.coords); dp = tr(Point(e['q']['p'])); hw = tr(A.walls(d.z)['H1'])
    for u, v in zip(q, q[1:]):
        L = math.dist(u, v)
        if L < .45: continue
        m = (np.array(u)+v)/2; o = np.array((v[1]-u[1], u[0]-v[0]))/L; ext = .66 if hw.distance(Point(m+o*.45)) < .02 else .3+(6.5*ax.mm if dp.distance(LineString([u, v])) < .8 else 0)
        adim(ax, u, v, -(ext/ax.mm+3.6), 7, nom(L))
    return tr, fp
def layout_sheet(no, kind, title, pdf, kinds=None):
    R = [(r, k) for k in (kinds or [kind]) for r in examples(k)[:3 if not kinds else 1]]+([(r, k) for k in kinds for r in examples(k)[1:2]] if kinds and len(kinds) < 3 else []); W, H = 645, 506; box_ = lambda r: (lambda b: (b[2]-b[0], b[3]-b[1]))(affinity.rotate(r.fp, -math.degrees(math.atan2(r.along[1], r.along[0])), origin=(0, 0)).bounds)
    title_ = lambda r: f'{r.id}, deck {r.deck.no}, {r.fp.area:.1f} m²'+(f". Does not fit: {', '.join(f'{n} {Y.SPEC[q][0].lower()}' for q, n in Counter(Y.everything()[r.id][1]).items())}" if Y.everything()[r.id][1] else '')
    def pack(sc, R):
        x, y, rowh, out = 0, 0, 0, []
        for r, k in R:
            m_ = max(26, 1000/sc+6); w, h = [v*1000/sc+2*m_ for v in box_(r)]; w = max(w, P.width(title_(r))*9*1.12+30)
            if x+w > W: x, y, rowh = 0, y+rowh+8, 0
            if x+w > W or y+h > H: return None
            out.append((x, y, m_)); x += w; rowh = max(rowh, h)
        return out, y+rowh
    sc = next(k for k in (20, 25, 50, 75, 100, 125) if pack(k, R)); s2 = next(k for k in (20, 25, 50, 75, 100, 125) if pack(k, R[:2])); R = R[:2] if s2 < sc and sc > 50 and not kinds else R; sc = min(sc, s2) if sc > 50 and not kinds else sc; assert not kinds or {k for _, k in R} == set(kinds), no
    more = [(q, k) for k in (kinds or [kind]) for q in sorted((q for q in A.ROOMS() if q.type == k and q.shaped and not any(o is q for o, _ in R)), key=lambda q: -q.fp.area)]; more = more[::max(1, len(more)//12)]
    for c_ in more:                                          # fill the sheet with more examples of the same scale
        if len(R) < 9 and all(abs(c_[0].fp.area-o.fp.area) > .8 for o, _ in R) and pack(sc, R+[c_]): R.append(c_)
    pos, tot = pack(sc, R); s = Sheet(no, title, sc, f'Proposed layouts, {len(R)} examples', where=[(r.deck.z, r.fp) for r, _ in R]); ax = s.view(VX, VY, VW, VH, 0, 0, sc); T = Tags(ax); num = {}; mm = ax.mm
    for (r, k), (x, y, m_) in zip(R, pos):
        items, miss = Y.everything()[r.id]; w, h = box_(r); at = ((x+m_)*mm, (VH-20-y-m_)*mm-h); tr, fp = layout_view(s, ax, r, at, items, T); T.used += []
        for o in items: num.setdefault(o['kind'], len(num)+1)
        for o in items: c = tr(o['poly']).centroid; T.put(c.x, c.y, [str(num[o['kind']])], 7, 0, INK, None)
        P.room_label(T, type('R', (), dict(fp=affinity.affine_transform(fp, [0, -1, 1, 0, 0, 0]), id=r.id, type=r.type, along=np.array((0, 1.)), shaped=False))(), [affinity.affine_transform(tr(o['poly']), [0, -1, 1, 0, 0, 0]) for o in items], sizes=(8, 7, 6))
        s.t(VX+x+24, VY+VH-13-y, title_(r), 9, w='bold', c='#c0392b' if miss else INK)
    if T.lost: print('NO PLACE FOR A TAG', no, [q.id for q in T.lost])
    rows = [f'{n}  {Y.SPEC[k][0]}, {Y.SPEC[k][1]:.2f} x {Y.SPEC[k][2]:.2f}, clear in front {Y.SPEC[k][3]:.2f}' for k, n in num.items()]; L = [r for r in A.ROOMS() if r.type in (kinds or [kind]) and r.shaped]; short = [r.id for r in L if Y.everything()[r.id][1]]
    N = [f'#{title}', f'{len(L)} rooms of this kind, {min(r.fp.area for r in L):.0f} to {max(r.fp.area for r in L):.0f} m². No two have the same shape, so each has its own layout on the floor plans, made by the same rules.', '#Items', *rows, '#Rules', 'Nothing overlaps, the dashed space in front stays clear, and a way 0.80 wide leads from every dashed space to the door.']+[CLEAR_TXT[k] for k in (kinds or [kind]) if k in CLEAR_TXT]
    if not kinds: N += basis_lines(kind)
    for k_, m_ in (('CROP', 'planted racks'), ('PISL', 'double pallet racks')):
        q_ = [o for r in L for o in Y.everything()[r.id][0] if o['kind'] == k_]
        if q_: N += ['#Racks', f"In all these rooms together {len(q_):,} {m_}, {sum(o['poly'].area for o in q_):,.0f} m² of floor"+(f". With three levels of plants, two in the {len([r for r in L if A.low_room(r)])} rooms with a low ceiling, {sum((2 if A.low_room(r) else 3)*o['poly'].area for r in L for o in Y.everything()[r.id][0] if o['kind'] == 'CROP'):,.0f} m² of plants." if k_ == 'CROP' else '.')]
    N += ['#Check of all rooms of this kind', f'The full list of the design basis fits in {len(L)-len(short)} of {len(L)}.'+(f" Not in {', '.join(short)}." if short else '')]; y = s.notes(N, size=7.8, width=62)
    s.key([(P.PROP, '#4f6b57', None, 'Proposed item'), (P.BWALL['W1'], INK, None, 'Wall W1'), (P.BWALL['W2'], INK, None, 'Wall W2, 1 h'), (P.W3C, INK, None, 'Wall W3, 2 h'), *([(P.PB1C, INK, None, 'Pressure bulkhead PB1')] if any(A.walls(r.deck.z)['PB1'].distance(r.fp) < 1 for r, _ in R) else []), (P.V0C, INK, None, 'Closed void, not a wall'), (DUCTC, 'none', None, 'Closed shaft'), ('#eef6fb', '#8fb6cf', None, 'Space that stays clear'), ('w', '#c0392b', None, 'Sliding door')], max(y-2, 224)); s.bar(36, 22, sc); s.save(pdf)
LAY = [('Washroom', 'Washrooms'), ('Locker room', 'Locker rooms'), ('Air handling room', 'Air handling rooms'), ('Electrical room', 'Electrical rooms'), ('Telecom room', 'Telecom rooms'), ('Pump room', 'Pump rooms'), ('Plant room', 'Plant rooms'), ('Study', 'Studies'), ('Quiet room', 'Quiet rooms'), ('Small store', 'Small stores'), ('Cleaners room', 'Cleaners rooms'), ('Long store', 'Long stores'), ('Corner lounge', 'Corner lounges'), ('Winter garden', 'Winter gardens'), ('Reading room', 'Reading rooms'), ('Lookout', 'Lookouts')]
MIX = [('Crop halls and harvest rooms', ['Crop hall', 'Harvest room']), ('Warehouses and cold rooms', ['Warehouse', 'Cold room']), ('Parts stores and repair shops', ['Parts store', 'Repair shop']), ('Water and recycling plant', ['Water plant', 'Recycling plant']), ('Chillers, switchgear and batteries', ['Chiller room', 'Switchgear room', 'Battery room']), ('Muster, market and sports halls', ['Muster hall', 'Market hall', 'Sports hall']), ('Club, music and training rooms', ['Club room', 'Music room', 'Training room']), (f'Quarantine room and {A.GOODS.lower()}', ['Quarantine room', A.GOODS]), ('Pilot rooms on deck 35', ['Pilot mess', 'Simulator room', 'Suit room', 'Fitness room'])]
def layout_sheet_(no, title, kinds, pdf): layout_sheet(no, kinds[0], title, pdf, kinds)
def more_(): L = sorted({r.type for r in A.ROOMS() if r.shaped and Y.program(r)}-{k for k, _ in LAY}-{k for _, v in MIX for k in v}); assert len(L) < 5, L; return [(k, k+'s' if not k.endswith('s') else k) for k in L]
# ---- cores
def core_sheet(no, z, name, pdf):
    d = DK[z]; sx, lifts, y0, st = G.CORES[name]; ya = y0-.3; turn = name in A.TURN; k_ = -1 if turn else 1; mm = lambda g: affinity.scale(g, 1, -1, origin=(0, y0)) if turn else g; tt = lambda p: t2((p[0], 2*y0-p[1]) if turn else p); reg = {'Fore': (-7.9, 5.2, ya-5.0, ya+3.2), 'Aft': (-7.0, 5.2, ya-5.0, ya+3.2)}.get(name, (sx-8.8, sx+2.9, *((y0-2.9, y0+5.3) if turn else (ya-5.0, ya+3.2)))); sc = 25; s = Sheet(no, f'Stairs {A.STAIRS[name]}'+(' and lifts' if lifts else '')+', enlarged plan', sc, f'Drawn on deck {d.no}. Floors served: {len(st)}'+('. Stairs N are the same' if name == 'House1' else '. The door faces aft' if turn else ''), where=(z, box(reg[0], reg[2], reg[1], reg[3]).buffer(3)))
    c = box(reg[0], reg[2], reg[1], reg[3]); b = T2(c).bounds; ax = s.view(VX+150, VY+(4 if lifts else 20), (b[2]-b[0])*40, (b[3]-b[1])*40, b[0], b[1], sc, z=z); cl = lambda g: T2(g.intersection(c)); draw(ax, cl(d.duct), DUCTC, '#8a8175', .1, 1); draw(ax, cl(d.space), 'w', 'none', 0, 1.1); draw(ax, cl(d.hall), HALLC, 'none', 0, 1.2); cutters = unary_union(d.cut+d.glaz); [draw(ax, cl(g.difference(cutters)), P.BWALL[k], 'none', 0, 4) for k, g in A.walls(z).items()]; T = Tags(ax); g = P.stair_geo()
    for q in d.doors: q['poly'] is not None and c.contains(Point(q['p'])) and draw(ax, T2(q['poly']), 'w', '#c0392b', .25, 4.2)
    for n, k, bx in d.shaft:
        if n != name: continue
        x0, u0, x1, u1 = mm(bx).bounds; xc = (x0+x1)/2
        if k == 'stair':
            a, e = u0+g['land'], u1-g['land']; half = g['n']//2
            for i in range(half): line(ax, [tt((x0, a+g['G']*i)), tt((x1, a+g['G']*i))], lw=.25, z=3.2)
            draw(ax, T2(mm(box(xc-.05, a, xc+.05, e))), INK, 'none', 0, 3.4); [line(ax, [tt((x, a)), tt((x, e))], c='#7a5a12', lw=.5, z=3.5) for x in (x0+.07, xc-.12, xc+.12, x1-.07)]
            for x, p, q, m in ((x1-.65, e+.35, a+.1, 'UP'), (x0+.65, e+.35, a+.1, 'DOWN')): ax.annotate('', tt((x, q)), tt((x, p)), arrowprops=dict(arrowstyle='-|>', lw=1.1, color=INK), zorder=6); T.put(*tt((x, p+.12)), [m], 8)
            T.put(*tt((xc, a-.40)), ['Half landing', 'level +2.00'], 7); f = lambda x, u: tt((x, u)); adim(ax, f(x1, u0), f(x1, a), k_*-21, 7, f'{a-u0:.3f}'); adim(ax, f(x1, a), f(x1, e), k_*-21, 7, f'{half-1} x {g["G"]:.3f} = {e-a:.2f}'); adim(ax, f(x1, e), f(x1, u1), k_*-21, 7, f'{u1-e:.3f}'); adim(ax, f(x1, u0), f(x1, u1), k_*-29, 8); T.used.append(T2(mm(box(x1+.3, u0-.5, x1+1.2, u1+.2)))); adim(ax, f(x0, u0), f(xc-.05, u0), k_*7, 7); adim(ax, f(xc+.05, u0), f(x1, u0), k_*7, 7); T.put(*tt((xc, (a+e)/2)), [f'Stairs {A.STAIRS[name]}'], 8)
        else:
            car = box(xc-1.03, u1-2.09, xc+1.03, u1-.05); draw(ax, T2(mm(car)), '#f3e3c4', INK, .25, 3.2); [line(ax, [tt(p), tt(q)], lw=.15, z=3.3) for p, q in (((x0, u0), (x1, u1)), ((x0, u1), (x1, u0)))]; T.put(*tt(box(x0, u0, x1, u1).centroid.coords[0]), [k.capitalize(), f'shaft {x1-x0:.2f} x {u1-u0:.2f}', 'car 2.06 x 2.04'], 7)
    for r in d.rooms:
        if 'riser' in r.type and c.contains(r.fp.centroid): q = r.fp.bounds; T.put(*t2(r.fp.centroid.coords[0]), [r.id, r.type, f'{q[2]-q[0]:.2f} x {q[3]-q[1]:.2f}'], 7)
        elif c.intersects(r.fp) and r.fp.intersection(c).area > 1.2:
            g_ = T2(r.fp.intersection(c)); q = g_.bounds; done = False
            for l in ([f'{r.id} {r.type}'], [r.id]):
                for i in range(1, 24):
                    for j in range(1, 24):
                        x, y = q[0]+(q[2]-q[0])*i/24, q[1]+(q[3]-q[1])*j/24
                        if not done and g_.covers(tbox(x, y, l, 7, 0, ax.mm)) and T.free(tbox(x, y, l, 7, 0, ax.mm)): T.put(x, y, l, 7, 0, SOFT); done = True
    for e in A.doors(z):
        q = e['q']
        if q['kind'] in ('room', 'stair', 'lift') and c.contains(Point(q['p'])): p = np.array(q['p']); m = p-q['n']*11*ax.mm; T.put(*t2(m), [e['tag'], f"{e['w']:.2f} x {G.DOOR_H:.2f}"], 6, 0 if abs(q['n'][0]) < .5 else 0, '#8a2b1c')
    l_ = ['Lift lobby, corridor 2.60 wide' if lifts else 'Lobby, corridor 2.60 wide']; x_, y_ = tt(((reg[0]+reg[1])/2, ya+2.35)); g_ = T2(DK[z].hall.intersection(c)); q = g_.bounds
    c_ = [(math.hypot(x-x_, y-y_), x, y) for i in range(1, 30) for j in range(1, 30) for x, y in [(q[0]+(q[2]-q[0])*i/30, q[1]+(q[3]-q[1])*j/30)] if g_.covers(tbox(x, y, l_, 8, 0, ax.mm)) and T.free(tbox(x, y, l_, 8, 0, ax.mm))]
    T.put(*(min(c_)[1:] if c_ and not g_.covers(tbox(x_, y_, l_, 8, 0, ax.mm)) else (x_, y_)), l_, 8)
    [T.put(*t2(p.centroid.coords[0]), ['Closed pocket,', 'no door'], 7, 0, '#c0392b') for h, p in A.pockets() if h == z and c.contains(p.centroid)]; s.bar(36, 22, sc); s.bow(200, 24); need = 2*(math.ceil(PITCH/.178)//2+math.ceil(PITCH/.178) % 2-1)*.279/2
    y = s.notes([f'#Stairs {A.STAIRS[name]}', f"Storey {PITCH:.2f} m: {g['n']} risers of {g['R']*1000:.0f} mm in two flights, going {g['G']*1000:.0f} mm, pitch {g['pitch']:.1f} degrees, 2R + G = {g['blondel']*1000:.0f} mm", f"Flights {g['w']:.2f} m between walls, landings {g['land']:.3f} m deep", 'Sections, headroom and comparison with the building code: A-505', '#Floors served', ', '.join(str(round((92-q)/4)) for q in sorted(st, reverse=True)), *(['#Lifts', 'Two cars side by side, one door each. The lifts are not a way out in a fire, except under the control of the crew.'] if lifts else []), '#Risers', *[f'{k}: {v}' for k, v in B.RISER_USE.items() if any(r.type == k and c.contains(r.fp.centroid) for r in d.rooms)], 'Pipes, ducts and cables inside the risers: see the sheets of the trades. A steel plate floor closes every riser at each deck, with sealed sleeves, 2 h.'], size=8, width=60)
    s.key([(P.W3C, INK, None, 'Wall W3, 2 h'), (P.BWALL['W2'], INK, None, 'Wall W2, 1 h'), (P.BWALL['W1'], INK, None, 'Wall W1, no rating'), *([(P.PB1C, INK, None, 'Pressure bulkhead PB1')] if A.walls(z)['PB1'].intersection(c).area > .01 else []), (P.V0C, INK, None, 'Closed void, not a wall'), ('w', '#c0392b', None, 'Sliding door, shown shut'), ('#f3e3c4', INK, None, 'Lift car'), ('line', '#7a5a12', '-', 'Handrail at 0.95'), (DUCTC, '#8a8175', None, 'Closed shaft, kept for ducts')], y-3); s.save(pdf)
def jobs():
    J = [(f'A-2{i+1:02d}', room_sheet, (f'A-2{i+1:02d}', k)) for i, (k, r) in enumerate(room_kinds())]; J = J[:40]+[(f'A-2{i+91:02d}', f, (f'A-2{i+91:02d}', a[1])) for i, (_, f, a) in enumerate(J[40:])]; assert len(J) <= 49
    J += [(f'A-2{41+i}', core_sheet, (f'A-2{41+i}', z, n)) for i, (n, z) in enumerate((('Fore', 60), ('Mid', 60), ('Bow', 60), ('Aft', 72), ('Low', -4), ('Side_S', -4), ('Engine', 72), ('House1', 72), ('Down', 64), ('Court', 48)))]; J += [(f'A-2{51+i}', layout_sheet, (f'A-2{51+i}', k, t)) for i, (k, t) in enumerate(LAY)]; J += [(f'A-2{81+i}', layout_sheet_, (f'A-2{81+i}', t, k)) for i, (t, k) in enumerate(MIX+[(t, [k]) for k, t in more_()])]; return J
