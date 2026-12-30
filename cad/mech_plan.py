"""Plan sheets M-1xx (ducts) and M-15x (pipes) and the 3D routes of both."""
import sheet as K; from sheet import *; import basis as B, route as R, mech_model as MM, mech_plant as MP, mech_rooms as MR, mech_lanes as LN, mech_dips as DP; from mech_draw import *
from shapely.ops import unary_union; import collections, mech_fuel as FU; GUEST = {v: k for k, v in FU.HOST.items()}
fmt = lambda q: f'{q:,.0f}'
def dtxt(s): return f'{s[0]*1000:.0f}x{s[1]*1000:.0f}'
def lay_of(D, r):
    """room units, branches and diffusers of one room, kept"""
    if not hasattr(D, 'lay'): D.lay = {}
    if r.id not in D.lay:
        q = D.rooms[r.id]; L = MR.room_layout(r, q); q_s = q.qmax; db = MR.beams(r.id); br = {'s': MP.branch(q_s, MR.BR_H['s'][:1] if db else MR.BR_H['s'], 's'), 'r': MP.branch(q.ret, MR.BR_H['r'][:1] if db else MR.BR_H['r'], 'r'), 'e': MP.branch(q.exh, MR.BR_H['e'][:1] if db else MR.BR_H['e'], 'e')}; L['br'] = br; L['ducts'] = []; L['mir'] = 1; L['lines'] = {} if MR.big_room(r) and r.type != 'Flight control' and r.id not in () else MR.branches(r, q, L, br); L['diff'] = MR.diffusers(r, q, L); D.lay[r.id] = L
        if r.id in FU.HOST: L['units'] = []; L['diff'] = []                     # sodium: no fan coil inside, one duct along the room (mech_sodium)
        if r.id in GUEST: import mech_sodium as SO; L['units'] = L['units'][:q.n]+SO.units(GUEST[r.id])
    return D.lay[r.id]
def L_g(D, r): return lay_of(D, r)['units'][-2:]
def chains(E, same):
    """edges joined into straight runs of equal size: [[edges in flow order]]"""
    out = []; by = collections.defaultdict(list); [by[e.a].append(e) for e in E]; seen = set(); heads = [e for e in E]
    prev = {e.b: e for e in E}
    for e in E:
        p = prev.get(e.a)
        if p is not None and same(p, e) and MP.ang(p.a, p.b, e.b) < 8 and not any(q is not e and same(p, q) and MP.ang(p.a, p.b, q.b) < 8 for q in by[e.a]): continue
        c = [e]
        while True:
            n = [q for q in by[c[-1].b] if same(c[-1], q) and MP.ang(c[-1].a, c[-1].b, q.b) < 8]
            if not n: break
            c.append(n[0])
        out.append(c)
    return out
def equip_places(D, room):
    """packed plant of one air handling or plant room (kept)"""
    if not hasattr(D, 'packs'): D.packs = {}
    if room not in D.packs:
        r = D.byid[room]; u = next((u for u in D.units if u.room == room), None); its = MR.ahr_items(u) if u else MR.plant_items(D, room); D.packs[room] = MR.pack(r.fp, r.door[0] if r.door else None, its, step=.25)
    return D.packs[room]
def plan_base(no, title, z, nm, c):
    s, ax, sc = deck_view(no, title, z, nm, c, back=True, tags=False); b = [ax.get_xlim(), ax.get_ylim()]; fr = box(b[0][0], b[1][0], b[0][1], b[1][1]).buffer(-1*ax.mm); P = Place(ax, fr); d = DK[z]
    for n, k, q in d.shaft: c.contains(q.centroid) and P.block(T2(q))
    P.block(box(b[0][0], b[1][0], b[0][0]+.1, b[1][0]+.1)); return s, ax, sc, P, d
def room_angle(r):
    v = t2(r.along); return readable(math.degrees(math.atan2(v[1], v[0])))
def corridor_tags(ax, P, items, mm=1.8):
    """items = [(chain of (a, b) in sheet metres, lines, colours)]: along the duct if there is room, or beside it with a leader"""
    for pts, lines, cols in items:
        if not lines: continue                                                   # a piece without flow
        a, b = np.array(pts[0]), np.array(pts[-1]); L = math.dist(a, b); an = readable(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))); w, h = P.size(lines, mm); d = (b-a)/max(L, 1e-6); m = (a+b)/2; spots = []
        if L > w*1.02: spots = [(*(a+d*L*f), an) for f in (.5, .4, .6, .3, .7, .22, .78) if min(f, 1-f)*L > w/2]
        if spots and P.put(lines, spots, mm, colors=cols, z=12): continue
        P.miss and P.miss.pop() if spots else None
        if P.put(lines, around(m, P.k, an)+around(m, P.k, 0), mm, colors=cols, tip=tuple(m), z=12): continue
def duct_sheet(no, z, nm, c, pdf):
    D = MP.design(); s, ax, sc, P, d = plan_base(no, f'Air duct plan, deck {DK[z].no}', z, nm, c); k = ax.mm; clip = c; inn = lambda p: clip.contains(Point(p)); rooms = [r for r in d.rooms if clip.contains(r.fp.centroid)]; shown = []
    E = [e for e in D.edges if e.z == z and inn(np.add(e.a, e.b)/2)]
    for e in E:                                                                          # mains to scale: supply filled, return and exhaust below it dashed, each at its true place
        a, b = t2(e.a), t2(e.b); sg = 1 if np.dot(np.subtract(b, a), (1, .001)) > 0 else -1; draw(ax, strip(a, b, e.s[0]+.026), '#d5e6f5', SUP, .18, 6); wr = e.r[0] if e.r else 0; we = e.e[0] if e.e else 0; tot = wr+we+(.05 if wr and we else 0)
        nu = R.u_side(e.a, e.b)
        for x, u, col, zo, ls in ((e.r, e.get('rc'), RET, 6.2, (0, (4, 2))), (e.e, e.get('ec'), EXH, 6.3, (0, (2, 1.5)))):
            if x: draw(ax, strip(t2(np.add(e.a, nu*(u or 0.))), t2(np.add(e.b, nu*(u or 0.))), x[0]*.96), 'none', col, .2, zo, ls=ls)
    units = [u for u in D.units if u.z == z and (u.room == '38PLAT' or inn(D.byid[u.room].c.coords[0]))]; cn = {}
    for u in units:
        if u.room == '38PLAT': shown.append(u.tag); continue
        places, fail = equip_places(D, u.room)
        for i in places: g = T2(i['body']); draw(ax, g, '#cfd8e0' if i['tag'].startswith('DOAS') else '#e7dcef' if i['tag'].startswith('CP') else '#dfe9d8', INK, .25, 7); P.block(g)
        for v in u.get('via', []): draw(ax, T2(LineString(v[1]).buffer(.65, cap_style=2)), '#d5e6f5', SUP, .18, 6.4); P.soften(T2(LineString(v[1]).buffer(.65)))
        for n in u.outs:
            r = D.byid[u.room]; q = r.fp.exterior.interpolate(r.fp.exterior.project(Point(n))); 
            if Point(n).distance(r.fp) < 1.8: a, b = np.array(n), np.array(q.coords[0]); v = (b-a)/np.linalg.norm(b-a); d_ = LN.root_shift(D, u, n); a, b = a+d_, b+d_; draw(ax, strip(t2(a), t2(b+v*.6), 1.25), '#d5e6f5', SUP, .18, 6.4); damper(ax, np.array(t2(b+v*.15)), np.subtract(t2(b), t2(a)), 1.4, FIRE, 'BID')
        body = next((T2(i['body']) for i in places if i['tag'] == u.tag), None); P.put([u.tag, f'S {fmt(u.q)} L/s', f'R {fmt(u.ret)}  E {fmt(u.exh)}'], ([(body.centroid.x, body.centroid.y, room_angle(D.byid[u.room]))] if body is not None and False else [])+grid_in(T2(D.byid[u.room].fp), k, room_angle(D.byid[u.room]), 7)+around(t2(D.byid[u.room].c.coords[0]), k), 2.0, tip=(body.centroid.x, body.centroid.y) if body is not None else None); shown.append(u.tag)
    nfsd = ntr = 0; tags = []
    for r in rooms:
        q = D.rooms[r.id]; L = lay_of(D, r)
        for kk, col, fc in (('r', RET, '#fbe8cc'), ('e', EXH, '#dcebd5'), ('s', SUP, '#d5e6f5')):
            for a, b, w, m in L['lines'].get(kk, ()):
                draw(ax, strip(t2(a), t2(b), w), fc, col, .15, 6.6); damper(ax, np.array(t2(m)), np.subtract(t2(b), t2(a)), w, '#7b1fa2' if MM.tight_room(r) else FIRE, 'BID' if MM.tight_room(r) else 'FSD'); nfsd += not MM.tight_room(r); ntr += MM.tight_room(r)
                if kk != 's': e_ = rect(*t2(b), w, .25, math.degrees(math.atan2(*np.subtract(t2(b), t2(a))[::-1]))+90); draw(ax, e_, col, col, .1, 6.8)
        for g in L['units']: draw(ax, T2(g), 'w', INK, .28, 7.5); e = list(T2(g).exterior.coords); ax.plot([e[0][0], e[2][0]], [e[0][1], e[2][1]], c=INK, lw=.12/.3528, zorder=7.6); P.soften(T2(g))
        if L.get('lac') is not None: g = T2(L['lac']); draw(ax, g, '#e0efe6', '#2e7d32', .3, 7.5); P.block(g); m = g.centroid.coords[0]; P.put([D.rooms[r.id].clean_tag, f'{fmt(D.rooms[r.id].clean)} L/s'], around(m, k, rad=(5, 8, 12, 17, 23)), 1.8, '#2e7d32', tip=m); shown.append(D.rooms[r.id].clean_tag)
        for p in L['diff']: g = diffuser(ax, t2(p), room_angle(r), .6 if sc <= 300 else .9); P.soften(g.buffer(.2*k))
    for r in rooms:
        q = D.rooms[r.id]; an = room_angle(r); name = q.tags[0] if q.n == 1 else f'{q.unit}-{r.id}-1..{q.n}'; a_ = f'S{q.qmax:.0f} R{q.ret:.0f} E{q.exh:.0f}'; fp = T2(r.fp.buffer(-.05)); sp = grid_in(fp, k, an, 9)+grid_in(fp, k, readable(an+90), 9)
        if r.id in GUEST: q2 = D.rooms[GUEST[r.id]]; g = LineString([v.centroid.coords[0] for v in L_g(D, r)]).centroid.coords[0]; P.put([f'FCU-{q2.id}-1..{q2.n}', f'fan {fmt(q2.unit_q*q2.duty)} L/s to {q2.id}'], grid_in(fp, k, an, 9)+around(t2(g), k), 1.8, tip=t2(g))
        if r.id in FU.HOST: name = f'air from {FU.HOST[r.id]}, M-246'
        opts = [[r.type, name, f'fan {fmt(q.unit_q*q.duty)} L/s, {q.diff} dif.' if q.diff else f'fan {fmt(q.unit_q*q.duty)} L/s', a_], [name, f'fan {fmt(q.unit_q*q.duty)}', a_], [name, a_], [name]]; ok = False
        for o in opts:
            if P.put(o, sp, 1.8, inside=fp, colors=[SOFT]+[INK]*3 if len(o) == 4 else None): ok = True; break
            P.miss.pop()
        if not ok: tags.append((r, [name, a_]))
        shown += q.tags
    same = lambda a, b: a.s[:2] == b.s[:2] and (a.r or (0,))[:2] == (b.r or (0,))[:2] and (a.e or (0,))[:2] == (b.e or (0,))[:2]; items = []
    for ch in chains(E, same):
        e = ch[0]; pts = [t2(ch[0].a), t2(ch[-1].b)]; T = [f'S {dtxt(e.s)}  {fmt(e.qs)}']; C_ = [SUP]
        if e.r: T.append(f'R {dtxt(e.r)}  {fmt(e.qr)}'); C_.append(RET)
        if e.e: T.append(f'E {dtxt(e.e)}  {fmt(e.qe)}'); C_.append(EXH)
        if sc <= 250 and len(T) == 3: T = [T[0], T[1]+'  '+T[2]]; C_ = C_[:2]
        if sum(x.L for x in ch) < (1.2 if sc <= 250 else 5): continue
        items.append((sum(x.L for x in ch), pts, T, C_))
    corridor_tags(ax, P, [i[1:] for i in sorted(items, key=lambda i: -i[0])])
    for r, o in tags: p = t2(r.c.coords[0]); P.put(o, around(p, k)+around(p, k, 90), 1.8, tip=p)
    for i, t in enumerate(q for q in D.ties if q.z == z):
        if not inn(np.add(t.a, t.b)/2): continue
        m = np.add(t2(t.a), t2(t.b))/2; draw(ax, strip(t2(t.a), t2(t.b), .6), 'none', '#9a7b00', .18, 6, ls=(0, (1, 1))); damper(ax, m, np.subtract(t2(t.b), t2(t.a)), 1.3, '#9a7b00', 'TD'); P.put([t.tag], around(m, k, rad=(5, 8, 12, 18, 25, 33, 42)), 1.8, '#7a6100', tip=tuple(m)); shown.append(t.tag)
    seen = set(); nb = nx_ = 0
    for t in (t for t in D.bhd if t.z == z and inn(np.add(t.e.a, t.e.b)/2)):
        m = t2(t.p); nb += 1; shown.append(t.tag)
        if t.tag[:-1] in seen: continue
        seen.add(t.tag[:-1]); same_ = [q.tag[-1] for q in D.bhd if q.tag[:-1] == t.tag[:-1]]; damper(ax, np.array(m), np.subtract(t2(t.e.b), t2(t.e.a)), 1.4, '#7b1fa2', 'BID'); P.put([t.tag[:-1]+' '+' '.join(same_)], around(m, k, rad=(6, 9, 13, 18, 24)), 1.8, '#7b1fa2', tip=tuple(m))
    for x in (x for x in D.h2 if D.byid[x.room].deck.z == z and inn(D.byid[x.room].c.coords[0])):
        nx_ += 1; shown += [x.tag+'A', x.tag+'B']; import mech_ext as XT; XT.draw_plan(ax, P, D, x, k)
    if z == -48: p = t2((1.80, 252.70)); ax.add_patch(plt.Circle(p, 1.2, fc='w', ec=SUP, lw=1, zorder=8)); P.put(['Drop SD-36 to deck 36', 'shaft 0.77 x 0.97, FSD'], around(p, k), 1.8, tip=p)
    if z == -52: q_ = D.drop36; p = t2((1.80, 252.70)); ax.add_patch(plt.Circle(p, 1.2, fc='w', ec=SUP, lw=1, zorder=8)); P.put(['SD-36 from deck 35, '+q_.unit, f'S {fmt(q_.s)}  R {fmt(q_.r)}  E {fmt(q_.e)} L/s'], around(p, k), 1.8, tip=p)
    if z == 80 and 'reactor' not in nm: p = t2((-5.85, 197.5)); P.put(['Riser BR-1 to the bridge', '700x300 S, 700x300 R', fmt(D.rooms['01BF01'].s)+' L/s each'], around(p, k, rad=(24, 32, 40, 50, 60)), 1.8, tip=p)
    if z == -60: hangar(D, s, ax, P, d)
    if z == 0 and 'spine' not in nm: garden_mark(D, ax, P, k)
    if z == -24: deck29(D, s, ax, P)
    if z == -4: pond_mark(ax, P)
    if z == 88: bridge(D, ax, P)
    if z == 0 and 'spine' in nm: p = t2((0, -100)); P.put([f'Spine walkway: {MM.SPINE_Q:.0f} L/s of treated air is let out at the aft lobby', 'and drifts forward along the walkway at 0.05 m/s back to the gallery'], [(p[0], p[1]-14*k, 0), (p[0], p[1]+14*k, 0)], 2.0)
    y = s.key([('#d5e6f5', SUP, None, 'Supply air duct (S), to scale'), ('w', RET, None, 'Return air (R), dashed, under the supply'), ('w', EXH, None, 'Exhaust (E), beside the return'), ('w', INK, None, 'Room unit: FCU, CRAH, CAU or HRU'), ('w', SUP, None, 'Ceiling diffuser, 600 x 600'), ('w', FIRE, None, 'FSD fire and smoke damper, one per branch'), ('#f6b0aa', FIRE, None, 'BID airtight isolation damper'), ('#ffe08a', '#9a7b00', None, 'TD tie damper, normally shut'), *([('#f6b0aa', '#7b1fa2', None, 'BHD airtight fire damper in a pressure bulkhead')] if nb or ntr else []), *([('#e0efe6', '#2e7d32', None, 'LAC local air cleaner, floor standing')] if any(D.rooms[r.id].clean for r in rooms) else []), *([('#e8d5f0', '#7b1fa2', None, 'HXU extract unit with fans HXF, one standby: M-503')] if nx_ else []), ('#cfd8e0', INK, None, 'Air unit, scrubber and panel')], 566)
    L_ = ['#Reading the tags', 'Mains: clear size in mm and the largest flow in L/s. S125 R40 E50 in a room: supply, return and exhaust branch in L/s. "fan" is the air the room unit moves.', '#Air balance, this sheet']
    if units:
        for u in units: L_.append(f'{u.tag}: supply {fmt(u.norm)} = return {fmt(u.ret)} + exhaust {fmt(u.exh)} L/s. Peak {fmt(u.q)}.')
    x = units[0].x if units else .9
    if z == -24: v_ = next(h for h in D.halls if h.k == 'VEH'); L_ += [f'Lobby: {D.lobby.q} L/s, vehicle hold {fmt(v_.prim)} L/s of treated air from {D.lobby.unit} and {v_.unit} on deck 24. The same flow goes back by the lift side.', f'Fore stores {next(h for h in D.halls if h.k == "FST").prim} L/s and cold store dock {D.cold.prim} L/s. The cold store has its own sheet, M-226.', '#Smoke', f'Smoke in the lobby: {D.lobby.sm_tag}A or B takes {D.lobby.sm} L/s, 10 air changes an hour or more. Smoke in the hold: the fans of that hall run, and the lobby is kept over the hold.']
    elif z == 88: L_ += [f'Supply {fmt(D.rooms["01BF01"].s)} = return {fmt(D.rooms["01BF01"].ret)} L/s + {fmt(D.rooms["01BF01"].tout)} L/s that leaves by the lobby door. The air unit is DOAS-03-1 on deck 3.', '#Void', 'The supply ducts are 400 high. They need 0.45 m clear under the roof of the bridge.']
    else: L_.append(f'Exhaust rooms get {x*100:.0f} % of their exhaust as treated air; the rest comes in from the corridor.')
    if any(u.extra for u in units): L_ += ['#Added air unit', f"{[u.tag for u in units if u.extra][0]} stands in {[u.room for u in units if u.extra][0]}, a room the plan gives another use. Without it the mains at the air handling rooms would need more than {fmt(MM.Q_CAP)} L/s, the most the routing allows in one main at {B.DUCT_DP} Pa/m. The architect must agree."]
    vi = [v[0] for u in units for v in u.get('via', [])]
    if vi: L_ += ['#Second main', 'A second main leaves the unit through '+' and '.join(vi)+', at 3.28 to 3.50 above the floor, under the deep beams, in a 1 h fire-rated enclosure. This leaves the corridor lanes on purpose: one corridor cannot take the flow of the room.']
    if nb: L_ += ['#Bulkhead dampers', f'{nb} dampers where ducts pass a pressure bulkhead. Each is airtight to 101 kPa, 2 h fire-rated, and shuts in 5 s by spring on pressure loss or smoke in one of its two zones.']
    if DP.note(z) and any(u.tag in [q[1] for q in DP.PLACES] for u in units): L_ += ['#Step in the mains', DP.note(z)]
    if ntr: L_ += ['#Rooms behind the tank wall', f'{ntr} dampers of room branches are airtight, tags BHD-room-S, -R, -E. In the wall the ducts become round sleeves, M-504.']
    if nfsd: L_.append(f'{nfsd} fire and smoke dampers on this sheet. They are numbered after the room and the branch: FSD-08TP05-S.')
    if over(no): L_ += ['#Overview', f'Rooms, dampers and tags that do not fit here are on the four part plans {no}-1 to -4.']
    s.notes(L_, y-3, size=7.6); s.save(pdf)
    if P.miss and not over(no): print(no, "tags without room:", P.miss[:12])
    return shown
OVER = {0: 262., -4: 262.}                              # decks too big for one readable plan: overview and four part plans, cut across at this y and beside the middle corridor
def over(no): return no[2:] in ('123A', '124', '173A', '174')          # M and C sheets
@functools.lru_cache(None)
def quarters(z):
    """[(name, clip)]: whole rooms go to the part where their middle is"""
    y = OVER[z]; X = -1.6; out = []
    for i, (nm, b) in enumerate((('aft port', box(-200, 142, X, y)), ('aft starboard', box(X, 142, 200, y)), ('forward port', box(-200, y, X, 600)), ('forward starboard', box(X, y, 200, 600)))):
        a = [r.fp.buffer(.2, join_style=2) for r in DK[z].rooms if b.contains(r.fp.centroid)]; o = [r.fp for r in DK[z].rooms if r.fp.centroid.y > 142 and not b.contains(r.fp.centroid)]; g = unary_union([b, *a]).difference(unary_union(o)); out.append((nm, max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g))
    return out
def with_parts(sheets):
    """adds the part plans of the big decks to a list of deck_sheets"""
    return [q for no, z, nm, c in sheets for q in [(no, z, nm, c)]+([(f'{no}-{i+1}', z, nm_, c_) for i, (nm_, c_) in enumerate(quarters(z))] if over(no) else [])]
def pond_mark(ax, P):
    b = box(*MM.POND)
    if P.frame.intersection(T2(b)).area < .8*b.area: return
    draw(ax, T2(b), 'none', '#2b7bba', .35, 5.6, ls=(0, (6, 3))); k = ax.mm; x0, y0, x1, y1 = MM.POND; P.put(['Pond above: no ceiling void,', 'no duct or pipe'], [(t2((x, y))[0], t2((x, y))[1], a) for x in (30, 25, 35) for y in (239.5, 243, 236) for a in (0, 90)]+around(t2((x1, (y0+y1)/2)), k, rad=(10, 16, 24)), 1.8, '#2b7bba')
def deck29(D, s, ax, P, water=False):
    """lobby of deck 29 with its fan coil, smoke grilles and the walls of the vehicle hold"""
    k = ax.mm; b = D.lobby; x0, y0, x1, y1 = b.box; ym = (y0+y1)/2; f = box(-.6, ym-.33, .6, ym+.33); draw(ax, T2(f), 'w', INK, .3, 7); P.block(T2(f)); P.put([b.tag, f'CHW {b.chw:.3f} L/s from deck 24', f'CON {b.cond:.1f} L/h'] if water else [b.tag, f'fan {fmt(b.fan)} L/s, S{b.q} from deck 24', f'C {b.cool:.1f} kW'], around(t2((0, ym)), k, rad=(8, 12, 17, 23)), 2., tip=t2((0, ym)))
    veh_view(D, s, water)
    for x in (-5.6, 5.6) if not water else (): g = box(x-.3, ym-.3, x+.3, ym+.3); draw(ax, T2(g), '#fbe3e1', FIRE, .3, 7); P.block(T2(g)); P.put(['Smoke grille of '+b.sm_tag+'A, B', f'{b.sm} L/s'], around(t2((x, ym)), k, rad=(8, 12, 17, 23, 30)), 1.8, FIRE, tip=t2((x, ym)))
    h = next(h for h in D.halls if h.k == 'VEH')
    for sx, w in ((1, 'Starboard'), (-1, 'Port')): P.put([f'{w} hall of the vehicle hold, beyond the wall', f'VEH-29-n: {h.duty} on duty, 1 standby in each hall', f'{fmt(h.u)} L/s each, an allowance; smoke {h.sm_q:.0f} m3/s'], [(t2((sx*x, y))[0], t2((sx*x, y))[1], a) for x in (9, 12, 16, 20) for y in (ym-4, ym, ym+4, ym+9, ym-9) for a in (0, 90)], 2.0)
def hall_cols(hall): q = B.HALL_COLS[hall]; k = B.HALL_COL/2; return [box(sg*x-k, y-k, sg*x+k, y+k) for sg in (1, -1) for x in q['x'] for y in q['y']]
VEH_T = (38, 181); VEH_RUN = ([VEH_T, (62, 181), (62, 248)], [VEH_T, (10, 181), (10, 228), (-62, 228)], [(-62, 190), (-62, 248)])      # drop from deck 24 and runs in the vehicle hold
veh_unit = lambda sx, i: box(sx*67.4-1.25, 190+i*29-2.4, sx*67.4+1.25, 190+i*29+2.4)
veh_fan = lambda sx, j: Point(sx*(26, 50)[j], 259).buffer(1.6)
def veh_view(D, s, water):
    """small plan of the vehicle hold on the sheets of deck 29"""
    h = next(h for h in D.halls if h.k == 'VEH'); sc = 400; X, Y, W, H = 232, 92, 250, 392; a = s.view(X, Y, W, H, 219-W*sc/2000, -H*sc/2000, sc, z=-24); a.patch.set_visible(True); a.patch.set_facecolor('w'); s.f.sca(a)
    a.add_patch(plt.Rectangle((a.get_xlim()[0], a.get_ylim()[0]), W*sc/1000, H*sc/1000, fc='w', ec=SOFT, lw=.7, zorder=0)); k = a.mm; two = lambda q: h.chw/h.n if q else h.chw
    for sx, w in ((1, 'Starboard'), (-1, 'Port')):
        g = box(*sorted((sx*7, sx*70))[:1], 176, sorted((sx*7, sx*70))[1], 262); draw(a, T2(g), '#f3f5f7', INK, .5, 2); c = t2((sx*36.3, 212)); label(a, *c, f'{w} hall, {fmt(h.area)} m2', 2.4)
        for i in range(h.units):
            y = 190+i*29; u = veh_unit(sx, i); draw(a, T2(u), '#cfd8e0', INK, .3, 7); n = i+1+(0 if sx > 0 else h.units); q = t2((sx*53, y)); label(a, *q, f'{h.k}-{h.no}-{n}'+(', standby' if i == h.units-1 else '')+f'\n{fmt(h.u)} L/s, {h.cool1/h.duty:.0f} kW', 2.0)
        if not water:
            for j in (0, 1): f_ = T2(veh_fan(sx, j)); draw(a, f_, '#fbe3e1', FIRE, .4, 7)
            q = t2((sx*19, 245)); label(a, *q, f'2 smoke fans, together {h.sm_q:.0f} m3/s', 2.0, FIRE)
    draw(a, T2(box(-7, 222, 7, 234)), '#f3f5f7', INK, .5, 2); label(a, *t2((0, 219)), 'Road', 2.0)
    lob = D.lobby.box; draw(a, T2(box(*lob)), 'w', INK, .5, 3); label(a, *t2((0, lob[1]-3.5)), 'Lift lobby', 2.0)
    [draw(a, T2(g), '#5d6a75', INK, .2, 5) for g in hall_cols('Vehicle hold')]; label(a, *t2((36.3, 241.5)), 'Crane between\nthe columns', 1.9); t = VEH_T; col = CHW if water else SUP; f1 = MM.size_pipe(h.chw)[0]; f2 = MM.size_pipe(h.chw/h.n)[0]
    for path in VEH_RUN: a.plot(*zip(*[t2(p) for p in path]), c=col, lw=1.3, zorder=6)
    a.plot(*zip(*[t2(p) for sx in (1, -1) for i in range(h.units) for p in ((sx*62, 190+i*29), (sx*66.2, 190+i*29), (np.nan, np.nan))]), c=col, lw=1., zorder=6); a.add_patch(plt.Circle(t2(t), 1.5, fc='w', ec=col, lw=1.2, zorder=8)); duct = MM.size_duct(h.prim, B.DUCT_V['main']); q = t2((49, 204.5))
    label(a, *q, f'From deck 24: CHW {f1} flow and return, {h.chw:.1f} L/s; {f2} to each hall' if water else f'From deck 24: treated air {duct[0]*1000:.0f}x{duct[1]*1000:.0f}, {fmt(h.prim)} L/s for both halls', 2.0, col); label(a, *t2((-73.5, 219)), 'Bulkhead dampers or valves where the runs leave deck 24 and at the road', 1.9)
    s.t(X, Y+H+4, f'Vehicle hold, 1:{sc}. Units, fans and runs are an allowance. Runs lie over the cranes, between the diagonals of the trusses', 10, w='bold')
def bridge(D, ax, P):
    """treated air from the riser, return plenum, and the supply ducts of the twelve units to the two rows of diffusers"""
    q = D.rooms['01BF01']; L = lay_of(D, D.byid[q.id]); k = ax.mm; f = q.unit_q*q.duty; w, h, v, dp = MM.size_duct(f/4, B.DUCT_V['main'], hs=(.4,), wmax=1.25); ds = L['diff']; y0 = max(p[1] for g in L['units'] for p in g.exterior.coords)+.5; xu = [g.centroid.x for g in L['units']]; ya = min(p[1] for g in L['units'] for p in g.exterior.coords)
    st = lambda a, b, w_, fc, col, z, **kw: draw(ax, strip(t2(a), t2(b), w_), fc, col, .2, z, **kw)
    for sx in (1, -1):
        row = [p for p in ds if p[0]*sx > 0]; xr = row[0][0]; ye = max(p[1] for p in row)+.5; ym = (y0+ye)/2
        st((sx*.2, y0+w), (xr+sx*w, y0+w), 2*w+.05, '#d5e6f5', SUP, 5)
        for u_ in (g.centroid for g in L['units'] if g.centroid.x*sx > 0): st((u_.x, y0-.6), (u_.x, y0+.05), .8, '#d5e6f5', SUP, 4.9)
        for o in (-1, 1): st((xr+o*(w/2+.025), min(p[1] for p in row)-.4), (xr+o*(w/2+.025), ym), w, '#d5e6f5', SUP, 5.2)
        st((xr, ym), (xr, ye), w, '#d5e6f5', SUP, 5.1)
        P.put([f'S 2 of {w*1000:.0f}x{h*1000:.0f}  {fmt(f/2)}'], [(t2((xr-sx*2.4, y))[0], t2((xr-sx*2.4, y))[1], 0) for y in (ym-6, ym-3)], 2.0, SUP); P.put([f'S {w*1000:.0f}x{h*1000:.0f}  {fmt(f/4)}'], [(t2((xr-sx*1.9, y))[0], t2((xr-sx*1.9, y))[1], 0) for y in (ym+6, ym+8)], 2.0, SUP)
    r = (-5.85, 197.5); m = MM.size_duct(q.s, B.DUCT_V['main'], hs=(.3,), wmax=2.); yr = ya-.45
    for dx, col, fc, z in ((-.42, SUP, '#d5e6f5', 6.), (.42, RET, '#fbe8cc', 6.)): st((r[0]+dx, r[1]-.35), (r[0]+dx, yr), m[0], fc, col, z)
    st((min(xu)-.4, yr), (max(xu)+.4, yr), .3, '#d5e6f5', SUP, 6.1); draw(ax, T2(box(r[0]-1.1, r[1]-.7, r[0]+1.1, r[1]+.1)), 'none', FIRE, .4, 7, ls=(0, (4, 2)))
    P.put(['Riser BR-1 from deck 3', f'S and R {m[0]*1000:.0f}x{m[1]*1000:.0f}, {fmt(q.s)} L/s', 'new shaft, airtight, 2 h'], around(t2(r), k, rad=(24, 32, 40)), 2.0, tip=t2(r)); P.put(['Treated air to the return side of each unit'], [(t2((x, yr-1.6))[0], t2((x, yr-1.6))[1], 90) for x in (12.5, -13.5, 14)], 1.9, SUP, tip=t2((max(xu), yr)))
def garden_mark(D, ax, P, k):
    g = D.garden; b = box(g.x[0], g.y[0], g.x[1], g.y[1]); draw(ax, T2(b), 'none', EXH, .35, 5.5, ls=(0, (6, 3)))
    for i, p in enumerate(ghu_places(g)): draw(ax, T2(p), '#cfd8e0', INK, .25, 7); P.block(T2(p))
    h = D.halls[0]; b2 = box(-46, 266, 46, 360); draw(ax, T2(b2), 'none', EXH, .35, 5.5, ls=(0, (6, 3))); P.put(['Main cargo hold above, floor at +4 m', f'HLD-23-1 to {h.units}: {h.duty} on duty, 1 standby, on the floor of the hold', f'each {fmt(h.u)} L/s, an allowance'], [(t2((x, y))[0], t2((x, y))[1], 0) for x in (30, 34, -30, 38, 25, -25) for y in (313, 300, 290, 330, 340)], 2.0)
    h = next(h for h in D.halls if h.k == 'FAB'); draw(ax, T2(box(-47, 154, 47, 191)), 'none', EXH, .35, 5.5, ls=(0, (6, 3))); P.put(['Fabrication hall above, floor at +4 m', f'FAB-23-1 to {h.units}: {h.duty} on duty, 1 standby, on the floor of the hall', f'each {fmt(h.u)} L/s, an allowance'], [(t2((x, y))[0], t2((x, y))[1], 0) for x in (30, 34, -30, 38, 25, -25, 12, -12) for y in (172, 178, 165, 185, 159)], 2.0)
    P.put(['Garden hall above, decks 16 to 23', f'GHU-23-1 to {g.units}: {g.units-1} on duty, {g.units*0+1} standby', f'each {fmt(g.q)} L/s, {g.cool/(g.units-1):.0f} kW'], [(t2((x, y))[0], t2((x, y))[1], 0) for x in (30, 34, -30, 38) for y in (235, 225, 245, 255)], 2.0, tip=t2(ghu_places(g)[0].centroid.coords[0]) if P.frame.contains(T2(ghu_places(g)[0])) else None)
    P.miss[:] = [m for m in P.miss if 'above, ' not in m]                    # a hall that is on another part plan
def ghu_places(g): return [affinity.translate(box(-1.25, -2.4, 1.25, 2.4), sx*(18+i*7), g.y[1]-4.) for sx in (1, -1) for i in range(3)]
def hru_places(D, rid):
    r = D.byid[rid]; x0, y0, x1, y1 = r.fp.bounds; sg = 1 if x0 > 0 else -1; xi = x0 if sg > 0 else x1; q = D.rooms[rid]; W, Dp = 3.6, 1.8; return [box(*sorted((xi+sg*(4+i*5.0), xi+sg*(4+i*5.0+W)))[:1], y, sorted((xi+sg*(4+i*5.0), xi+sg*(4+i*5.0+W)))[1], y+Dp) for y in (y0+.3, y1-.3-Dp) for i in range(2)]
def hangar(D, s, ax, P, d):
    k = ax.mm; u = next(u for u in D.units if u.room == '38PLAT')
    plat = box(-7., 189., 7., 211.); draw(ax, T2(plat), 'none', SUP, .3, 6, ls=(0, (5, 3))); body = box(-1.2, 200., 1.2, 206.); body = affinity.translate(box(-u.W/2, -u.L/2, u.W/2, u.L/2), -3.6, 202.); draw(ax, T2(body), '#cfd8e0', INK, .3, 7); scr = affinity.translate(box(-.6, -u.scr[0]/2, .6, u.scr[0]/2), 1.6, 196.); draw(ax, T2(scr), '#dfe9d8', INK, .25, 7); draw(ax, T2(box(5.6, 192, 6., 193.2)), '#e7dcef', INK, .25, 7); P.block(T2(body))
    P.put([u.tag+' on a platform over the Ready room', f'S {fmt(u.q)}  R {fmt(u.ret)}  E {fmt(u.exh)} L/s'], [(t2((0, y))[0], t2((x, 0))[1], 0) for y in (199, 196, 204) for x in (10., -10., 4.5)], 1.8, tip=t2((-3.6, 202.)))
    for x, y0, y1, c_, m in ((-2., 205., 235., SUP, 'S 2 no. 1000x500'), (1.4, 205., 235., RET, 'R 1000x500'), (4.6, 205., 235., EXH, 'E 1000x500')): draw(ax, strip(t2((x, y0)), t2((x, y1)), 1.), '#d5e6f5' if c_ == SUP else 'none', c_, .2, 6.5, ls='-' if c_ == SUP else (0, (4, 2))); P.put([m], [(t2((x, y))[0], t2((x, y))[1], 0) for y in (227, 216, 210)], 1.8, c_)
    for sx in (1, -1):
        for x, y, c_ in ((sx*8.6, 209.5, SUP), (sx*8.6, 224.5, RET)): draw(ax, strip(t2((0, y)), t2((x, y)), .8), 'w', c_, .2, 6.45, ls='-' if c_ == SUP else (0, (4, 2))); damper(ax, np.array(t2((sx*7.7, y))), (0, 1), 1.3, FIRE, 'BID')
        rid = '38HS01' if sx > 0 else '38HP01'
        for i, g in enumerate(hru_places(D, rid)): draw(ax, T2(g), 'w', INK, .3, 7.5); P.soften(T2(g)); P.put([D.rooms[rid].tags[i]], around(t2(g.centroid.coords[0]), k, rad=(6, 9, 13)), 1.8, tip=t2(g.centroid.coords[0]))
def pipe_sheet(no, z, nm, c, pdf):
    D = MP.design(); s, ax, sc, P, d = plan_base(no, f'Chilled and heating water plan, deck {DK[z].no}', z, nm, c); k = ax.mm; inn = lambda p: c.contains(Point(p)); rooms = [r for r in d.rooms if c.contains(r.fp.centroid)]; shown = []; items = []; big = sc > 300
    u0, u1 = B.LANES['wet'][:2]; um = (u0+u1)/2
    for part in ('fwd', 'aft'):
        H = D.hyd.get((z, part))
        if H is None: continue
        el = [N_(a=a, b=b, **e) for (a, b), e in H.edges.items() if inn(np.add(a, b)/2)]
        for e in el:
            a, b = e.a, e.b; n = R.u_side(a, b)
            C4 = LN.cols(H.edges[(a, b)])
            for nm, col, ls in (((LN.COLS[2], CHW, '-'), (LN.COLS[1], HHW, '-')) if big else ((LN.COLS[3], CHW, '-'), (LN.COLS[2], CHW, (0, (4, 1.5))), (LN.COLS[1], HHW, '-'), (LN.COLS[0], HHW, (0, (4, 1.5))))):
                if nm in C4: u_ = C4[nm][0]; p, q = np.add(a, n*u_), np.add(b, n*u_); line(ax, [t2(p), t2(q)], col, .35 if not big else .5, 6, ls)
        for ch in chains(el, lambda a, b: (a.sc and a.sc[0]) == (b.sc and b.sc[0]) and (a.sh and a.sh[0]) == (b.sh and b.sh[0]) and a.main == b.main):
            e = ch[0]; L = sum(x.L for x in ch)
            if L < (1.5 if not big else 6): continue
            T = [f'CHW {e.sc[0]}  {e.chw:.2f} L/s'] if e.sc else []; T = [T[0]+('  plant main '+e.main if e.main else '')] if T else []; C_ = [CHW] if e.sc else []
            if e.sh: T.append(f'HHW {e.sh[0]}  {e.hhw:.2f} L/s'); C_.append(HHW)
            n = R.u_side(e.a, e.b)*-.3; items.append((L, [t2(np.subtract(ch[0].a, n)), t2(np.subtract(ch[-1].b, n))], T, C_))
    if z in (-48, -52): p = t2(D.drop36.top if z == -48 else D.drop36.at); ax.add_patch(plt.Circle(p, .8, fc='w', ec=CHW, lw=1, zorder=8)); P.put(['Pipes down to deck 36' if z == -48 else 'Pipes from deck 35'], around(p, k), 1.8, CHW, tip=p)
    nv = 0
    for r in rooms:
        q = D.rooms[r.id]; L = lay_of(D, r); t, p, n, a, y0 = MR.frame(r)
        for g in L['units']: draw(ax, T2(g), 'w', INK, .28, 7.5); P.soften(T2(g))
        if L['units'] and D.hyd.get((z, 'fwd' if R.AREA_OF(r) == 'fwd' else 'aft')):
            g = L['units'][0]; e = np.array(g.centroid.coords[0]); x = np.dot(e-p, a); w = MM.FCU_SIZES[q.size][1]/2 if q.unit == 'FCU' else .6; x1 = x+w-.1; reach = abs(np.dot(p-t, n)); sg = np.dot(R.u_side(*edge_at(z, t)), n) if edge_at(z, t) else 1; st = -reach+um*np.sign(sg if abs(sg) > .1 else 1); yy = np.dot(e-p, n)
            for i, (off, col, ls) in enumerate(((0, CHW, '-'), (.13, CHW, (0, (4, 1.5))), (.26, HHW, '-'), (.39, HHW, (0, (4, 1.5)))) if not big else ((0, CHW, '-'), (.3, HHW, '-'))):
                if col == HHW and q.hhw <= 0: continue
                sl_ = LN.SLOT_[(LN.COLS[3], LN.COLS[2], LN.COLS[1], LN.COLS[0])[i] if not big else (LN.COLS[3], LN.COLS[1])[i]]*L.get('mir', 1)*MR.plus(a); yk = y0+.45+.10*i; W_ = [p+a*sl_+n*st, p+a*sl_+n*yk, p+a*(x1-off)+n*yk, p+a*(x1-off)+n*(yy-.33)]; line(ax, [t2(v_) for v_ in W_], col, .18, 6.5, ls)
            for g2 in L['units'][1:]: e2 = np.array(g2.centroid.coords[0]); line(ax, [t2(e), t2(e2)], CHW, .18, 6.4); q.hhw > 0 and line(ax, [t2(e+n*.15), t2(e2+n*.15)], HHW, .18, 6.4)
            nv += 1
    for u in [u for u in D.units if u.z == z and u.room != '38PLAT' and inn(D.byid[u.room].c.coords[0])]:
        places, _ = equip_places(D, u.room); [draw(ax, T2(i['body']), '#cfd8e0' if i['tag'] == u.tag else '#eef1f4', INK, .25, 7) for i in places]; g = next((T2(i['body']) for i in places if i['tag'] == u.tag), None); g is not None and P.put([u.tag, f'CC {u.cool:.0f} kW  {u.chw:.2f} L/s', f'HC {u.heat:.0f} kW  {u.hhw:.2f} L/s', f'CON {u.cond:.0f} L/h'], grid_in(T2(D.byid[u.room].fp), k, room_angle(D.byid[u.room]), 7)+around((g.centroid.x, g.centroid.y), k), 1.8, tip=(g.centroid.x, g.centroid.y)); shown.append(u.tag)
    for q in D.plant.values():
        for rm in dict.fromkeys((*q.rooms, *q.hp_rooms)):
            r = D.byid[rm]
            if r.deck.z != z or not c.contains(r.fp.centroid): continue
            places, _ = equip_places(D, rm); [(draw(ax, T2(i['body']), '#cfe0ee' if i['tag'][:2] in ('CH', 'HP') else '#eef1f4', INK, .25, 8), P.block(T2(i['body']))) for i in places]
            ch = next(x for x in (*q.chs, *q.hps) if x.room == rm); m = t2(r.c.coords[0]); P.put([ch.tag+f'  {ch.kw:.0f} kW', 'see M-2xx'], around(m, k, rad=(16, 22, 30, 38)), 1.8, tip=m)
    sp = []
    for r in rooms:
        q = D.rooms[r.id]; an = room_angle(r); name = q.tags[0] if q.n == 1 else f'{q.unit}-{r.id}-1..{q.n}'; fp = T2(r.fp.buffer(-.05)); sp = grid_in(fp, k, an, 9)+grid_in(fp, k, readable(an+90), 9); C_ = f'C {q.cool:.1f} kW  {q.chw:.3f}'
        if r.id in GUEST: q2 = D.rooms[GUEST[r.id]]; g = LineString([v.centroid.coords[0] for v in L_g(D, r)]).centroid.coords[0]; P.put([f'FCU-{q2.id}-1..{q2.n}', f'C {q2.cool:.1f} kW  {q2.chw:.3f}', f'H {q2.heat:.1f} kW  {q2.hhw:.3f}'], sp+around(t2(g), k), 1.8, tip=t2(g), colors=[INK, CHW, HHW])
        if r.id in FU.HOST: P.put(['No water in this room', 'M-246'], sp, 2., FIRE, inside=fp); shown += q.tags; continue
        H_ = f'H {q.heat:.1f} kW  {q.hhw:.3f}' if q.hhw else 'no heating'; W_ = f'CON {q.cond:.1f} L/h'; ok = False
        for o in ([name, C_, H_, W_], [name, C_, H_], [name, f'C {q.chw:.3f}', f'H {q.hhw:.3f}'], [name]):
            if P.put(o, sp, 1.8, inside=fp, colors=([INK, CHW, HHW, CON])[:len(o)]): ok = True; break
            P.miss.pop()
        if not ok: p = t2(r.c.coords[0]); P.put([name, f'C {q.chw:.3f}  H {q.hhw:.3f}'], around(p, k)+around(p, k, 90), 1.8, tip=p)
        shown += q.tags
    if z == -4: pond_mark(ax, P)
    q = D.plant['fwd']; tp = R.net(z).graph['tap'] if z in (0, -4) else {}
    for t, rm, fl in ((('PS-1', '24EN110', q.ps[0]), ('PS-2', '24EN120', q.ps[1])) if z in (0, -4) else ()):
        n = tp.get(t) if z == 0 else tp.get(rm)
        if n is not None and inn(n): m = t2(n); ax.add_patch(plt.Circle(m, 1.3*k*.8, fc='w', ec=CHW, lw=1, zorder=9)); P.put([f'Short riser {t}, deck 24 to 23', f'{MM.size_pipe(fl)[0]}, {fl:.0f} L/s'], around(m, k, rad=(8, 12, 17, 23, 30)), 1.9, CHW, tip=tuple(m))
    for t, m_ in (('GARDEN', 'Garden units GHU'), *((h.tapkey, f'{h.name}, units {h.k}' if h.k != 'CST' else 'Cold store, racks REF-29') for h in D.taps), ('LOBBY29', 'Lobby of deck 29, FCU-29-1')):
        if t in tp and any(t in H.need for (zz, _), H in D.hyd.items() if zz == z) and inn(tp[t]): m = t2(tp[t]); v = next(H.need[t] for (zz, _), H in D.hyd.items() if zz == z and t in H.need); ax.add_patch(plt.Circle(m, 1.*k, fc=CHW, ec='w', lw=.6, zorder=9)); P.put([m_, f'CHW {v[0]:.1f} L/s'], around(m, k, rad=(8, 12, 17, 23, 30, 38)), 1.9, CHW, tip=tuple(m))
    if z == -24: deck29(D, s, ax, P, True)
    corridor_tags(ax, P, [i[1:] for i in sorted(items, key=lambda i: -i[0])])
    y = s.key([('line', CHW, '-', 'Chilled water flow, 6 degC (CHWS)', .5), ('line', CHW, '--', 'Chilled water return, 12 degC (CHWR)', .5), ('line', HHW, '-', 'Heating water flow, 50 degC (HHWS)', .5), ('line', HHW, '--', 'Heating water return, 40 degC (HHWR)', .5), ('w', INK, None, 'Room unit with its two control valves'), ('#cfe0ee', INK, None, 'Chiller or heat pump')], 566)
    T_ = [H for (zz, p_), H in D.hyd.items() if zz == z and any(inn(n) for n in H.src or [(0, 200)])]; L_ = ['#Reading the tags', 'C 1.6 kW 0.063: cooling and chilled water flow in L/s. H: heating. CON: condensate at full latent load. Pipe sizes are outside diameter x wall (press-fit stainless tube) or DN (steel).', 'On sheets at 1:400 and smaller one line stands for flow and return.', '#This deck']
    if not T_ and z != -24: L_.pop()
    for H in T_: L_.append(f'Chilled water {H.tot[0]:.1f} L/s, heating water {H.tot[1]:.2f} L/s, condensate {H.tot[2]:.0f} L/h, from the riser. Longest circuit: {H.worst["sc"][1]}, {H.worst["sc"][0]/1000:.0f} kPa flow and return.')
    if z == -24: h_ = next(h for h in D.halls if h.k == 'VEH'); L_ = L_[:-1]+['#This deck', f'Lobby unit {D.lobby.chw:.3f} L/s and vehicle hold {h_.chw:.1f} L/s of chilled water come down from deck 24. Fore stores {next(h for h in D.halls if h.k == "FST").chw:.1f} L/s, cold store racks {D.cold.chw:.1f} L/s. No heating water: the hold may cool to 10 degC when nobody works there.']
    L_ += ['#Condensate', 'Each unit has a pan with a float pump. It lifts the water into the vacuum drain main of the plumbing sheets, which starts at the pump outlet. A gravity drain would need 1.0 m of fall per 100 m; the pipe lane is 0.48 m high.', '#Valves', f'Every room has two pressure independent control valves (chilled and heating water), ball valves and strainers: {nv} sets here.', 'Mains lie at 3.08 to 3.34 above the floor, the upper part of the wet lane; water and drains of the plumbing sheets lie below them. Where the lane is too narrow, the chilled flow runs under the return main. Pipes go into rooms over the ducts, at 3.60 to 3.695.', 'Where a unit stands in an electrical, telecom or power room, the unit and its pipes keep to the door side, with a tray and a leak sensor below them.']
    if over(no): L_ += ['#Overview', f'Rooms, dampers and tags that do not fit here are on the four part plans {no}-1 to -4.']
    s.notes(L_, y-3, size=7.6); s.save(pdf)
    if P.miss and not over(no): print(no, "tags without room:", P.miss[:12])
    return shown
class N_(dict): __getattr__ = dict.__getitem__
@functools.lru_cache(None)
def edge_at(z, t): 
    g = R.net(z); t = tuple(t); n = next(iter(g[t]), None) if t in g else None; return (t, n) if n else None
def edge_at_(z, t): return edge_at(z, tuple(float(v) for v in t))
_ea = edge_at
def edge_at(z, t): return _ea(z, (round(float(t[0]), 2), round(float(t[1]), 2)))
