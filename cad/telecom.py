"""Telecom sheets.   usage: python telecom.py [sheet numbers... | check]   -> pdf/T.pdf, schedules/T_*.csv, loads_T.csv, points_T.csv, open_T.csv, routes/T.json"""
import sys, sheet as K; from sheet import *
import basis as B, route as R, elec_light as L, telecom_model as TM, collections
from elec_draw import *; from telecom_model import Z, room, model, P as P_
CDEV = {'ap': '#0e7c86', 'cam': '#c0392b', 'read': '#7a3e9d', 'sp': '#1f5fa8', 'icom': '#1e8a4c', 'clock': '#8a6d1f', 'etel': '#c0392b'}
PALE = ['#dcecf5', '#e3f1df', '#f7ecd2', '#ecdff1', '#fbe0da', '#d8f0ee', '#eeeed6', '#e6e2f4', '#f4dfe9', '#e2e8ec', '#dfe9d0', '#f5e3cf']
def on(z, c, kinds): return [q for q in model()['dev'] if q.z == z and not q.get('hall') and not q.get('horn') and not q.get('refuge') and q.kind in kinds and c.contains(Point(q.p))]
def rooms_on(z, c): return [r for r in DK[z].rooms if c.contains(r.fp.centroid)]
def sites_on(z, c): return [s for s in model()['S'].values() if s.z == z and s.kind != 'HALL' and not s.get('hall') and c.contains(Point(s.pt or room(s.room).c.coords[0]))]
def lane(a, b): n = R.u_side(a, b); return Polygon([np.add(a, n*.76), np.add(b, n*.76), np.add(b, n*1.22), np.add(a, n*1.22)])
def start(no, title, z, nm, c):
    d = DK[z]; s, ax, sc, *H = hold_view(no, f'{title}, deck {d.no}') if z == int(HL.VEH['z0']) else deck_view(no, f'{title}, deck {d.no}', z, nm, c, tags=False); P = Placer(ax); P.sym = []; marks(ax, P, z, c); [P.add(T2(g.exterior).buffer(.1*ax.mm)) for h in H for g in h]
    for n, k, b in d.shaft: c.contains(b.centroid) and P.add(T2(b))
    for q in d.doors: q.get('poly') is not None and P.add(T2(q['poly']))
    return d, s, ax, P
def corridor_tag(P, ax, z, c, q, col):
    """name of a device in a corridor beside its own symbol. Where another symbol of its kind is nearer to the name, a thin line joins them"""
    p = getattr(q, 'view') if 'view' in q else t2(q.p); mm = ax.mm
    def line_(r):
        if r is None: return False
        x, y, an, h, l = r; near = min((math.dist((x, y), o) for o in P.sym if math.dist(o, p) > .01), default=1e9); d = math.dist((x, y), p)
        if d > .6*near and d > 2.2*mm: g = P.T[-1]; e = g.exterior.interpolate(g.exterior.project(Point(p))).coords[0]; ax.plot(*zip(p, e), c=col, lw=.35, zorder=9)
        return True
    if q.get('hold'): return line_(P.put([[q.tag, f'{q.L:.0f} m']] if q.get('L') else [[q.tag]], Point(p).buffer(9*mm+3), at=p, sizes=(1.8,), c=col, step=.7*mm))
    a = ang(q.m) if q.kind != 'icom' else ang((-q.m[1], q.m[0])); A = (a,) if min(abs(a), abs(abs(a)-90)) > 2 else (0, 90)
    for g in polys(T2(DK[z].hall.intersection(c))):
        if g.distance(Point(p)) < 2.5 and line_(P.put([[q.tag], [q.tag.split('-', 2)[0]+'-'+q.tag.split('-')[-1]]], g.intersection(Point(p).buffer(14*mm+3)), at=p, angles=A, sizes=(1.8,), c=col, step=.7*mm)): return True
    return False
def wedge(ax, q, reach=9.):
    """direction of view of a corridor camera: 54 degrees, drawn 9 mm long"""
    p = q.view; m = t2(q.m); a = math.atan2(m[1], m[0]); r = reach*ax.mm; V = [p]+[(p[0]+r*math.cos(a+k), p[1]+r*math.sin(a+k)) for k in np.linspace(-math.radians(27), math.radians(27), 7)]; ax.add_patch(plt.Polygon(V, fc=CDEV['cam'], ec=CDEV['cam'], alpha=.16, lw=.3, zorder=3.5))
def tag_rooms(P, ax, s, T, no, hall):
    mm = ax.mm; lost = []
    for ar, r, alt in sorted(T, key=lambda q: q[0]):
        a = ang(r.along if not r.shaped else L.frame(r)[0]); at = t2(r.c.coords[0])
        if not P.put(alt, T2(r.fp), at, (a, a-90 if a > 0 else a+90), (2.2, 2.0, 1.8), step=max(.5*mm, math.sqrt(ar)/40)): lost.append((r, alt[0], at))
    keep = box(ax.get_xlim()[0]+2*mm, ax.get_ylim()[0]+2*mm, ax.get_xlim()[1]-2*mm, ax.get_ylim()[1]-2*mm).difference(T2(s.con)).union(T2(hall).buffer(-.3*mm)); bad = [r.id for r, l, at in lost if not P.out([' '.join(l)], at, keep=keep, far=170) and not P.out([' '.join(l)], at, far=170)]; bad and print('NO PLACE FOR A TAG', no, bad)
def ceil_sym(ax, P, D, kind):
    """symbols of ceiling devices, moved aside a little where two would touch"""
    mm = ax.mm; g = dict(ap=1.25, cam=1.25, sp=.8, icom=1.25, clock=1.25, etel=1.25)[kind]*mm; P.sym = getattr(P, 'sym', [])
    for q in D:
        p = t2(q.p)
        if kind in ('icom', 'clock', 'etel'): m = t2(q.m); p = (p[0]+m[0]*1.5*mm, p[1]+m[1]*1.5*mm)
        for r_, a in [(0, 0)]+[(r_, a) for r_ in (1.6, 2.6, 3.6, 5.) for a in np.arange(0, 2*math.pi, math.pi/4)]:
            e = (p[0]+r_*mm*math.cos(a), p[1]+r_*mm*math.sin(a))
            if P.free(Point(e).buffer(g)): p = e; break
        if kind == 'sp': c = COL[q.side]; x = dots(ax, [p], 1.5*mm, 'w', c, least=1.5, lw=.25)[0]
        elif kind == 'ap': x = dots(ax, [p], 2.3*mm, '#d5eeee', CDEV['ap'], least=2.3, lw=.25)[0]; dots(ax, [p], .8*mm, CDEV['ap'], CDEV['ap'], least=.8, z=7)
        else: x = tile(ax, p, dict(cam='C', icom='i', clock='K', etel='T')[kind], CDEV[kind], shape='ci' if kind == 'clock' else 'sq', size=2.5)
        P.add(x.buffer(.15*mm)); q.view = p; P.sym.append(p)
def ladder(ax, P, z, c, pale=False):
    E = model()['tray'].get(z, {}); most = 0
    for (a, b), n in E.items():
        if c.contains(Point(np.add(a, b)/2)) and math.dist(a, b) > .05: g = T2(lane(a, b)); draw(ax, g, CDAT, 'none', 0, 4, alpha=.25 if pale else .6); pale or P.add(g.buffer(.1*ax.mm)); most = max(most, n)
    return most
def spine_only(z, c): return z == 0 and T2(c).bounds[2]-T2(c).bounds[0] > 300      # the spine at a small scale: names are on T-192
def data_plan(no, z, nm, c, pdf):
    M = model(); d, s, ax, P = start(no, 'Data and wireless', z, nm, c); mm = ax.mm; rs = rooms_on(z, c); D = on(z, c, ('data', 'bas', 'ap')); S = sorted({q.site for q in D}); col = {t: PALE[i % len(PALE)] for i, t in enumerate(S)}; by = collections.defaultdict(list); [by[q.room].append(q) for q in D]; most = ladder(ax, P, z, c); T = []
    for r in rs:
        q = by.get(r.id, []); si = collections.Counter(x.site for x in q).most_common(1); si and draw(ax, T2(r.fp), col[si[0][0]], 'none', 0, 1.2)
    [P.add(g) for g in wall_sym(ax, [(q.p, q.m) for q in D if q.kind == 'data' and q.net == 'ship'], 'data', CDAT, 1.5)]; [P.add(g) for g in wall_sym(ax, [(q.p, q.m) for q in D if q.kind == 'data' and q.net == 'control'], 'data', '#c0392b', 1.5)]; [P.add(g) for g in wall_sym(ax, [(q.p, q.m) for q in D if q.kind == 'bas'], 'reader', '#8a6d1f', 1.3)]; ceil_sym(ax, P, [q for q in D if q.kind == 'ap'], 'ap')
    here = {}
    for t in sites_on(z, c):
        if t.pt: p = t2(t.pt); P.add(tile(ax, p, 'Z', '#c0392b', size=2.8)); P.put([[t.tag]], Point(p).buffer(16*mm), at=p, sizes=(2.0, 1.8), c='#c0392b', step=.7*mm)
        else: here.setdefault(t.room, []).append(t.tag)
    for r in rs:
        q = by.get(r.id, []); n = sum(x.ports for x in q if x.kind == 'data'); b = sum(x.kind == 'bas' for x in q); far = max([x.L for x in q] or [0]); two = f'{far:.0f} m' if q else ''; l = [x for x in (' '.join(x for x in (f'{n} D' if n else '', f'{b} B' if b else '') if x), two) if x]; T.append((r.fp.area, r, [[r.id, *here.get(r.id, []), *l], [r.id, *here.get(r.id, []), ' '.join(l)], [*here.get(r.id, [r.id]), *l[:1]]] if l else [[r.id, *here.get(r.id, [])]]))
    tag_rooms(P, ax, s, T, no, d.hall.intersection(c)); miss = [] if spine_only(z, c) else [q.tag for q in D if q.room is None and q.kind == 'ap' and not corridor_tag(P, ax, z, c, q, CDEV['ap'])]; y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y -= 8; k = collections.Counter(q.kind for q in D); np_ = sum(q.ports for q in D if q.kind == 'data'); ctl = sum(q.ports for q in D if q.net == 'control')
    y = legend(s, [('data', CDAT, f'Data outlet, two ports, 0.40 above floor ({k["data"]}, {np_} ports)'), *([('data', '#c0392b', f'Outlet of the ship control network ({ctl} ports)')] if ctl else []), ('panel', '#8a6d1f', f'Port for a control panel of set C, two for each ({k["bas"]})'), ('(o', CDEV['ap'], f'Wireless access point in the ceiling ({k["ap"]})'), ('band', CDAT, 'Data ladder 460 x 80 in the data lane, 2.87 to 2.95'), *([('[Z', '#c0392b', 'Enclosure at the wall of a corridor or in a hall, on fibre')] if any(t.pt for t in sites_on(z, c)) else [])], y)
    y -= 2; s.t(695, y, 'Served from (longest cable)', 8.6, w='bold', va='top'); y -= 5.5; w2 = len(S) > 8
    for i, t in enumerate(S):
        x = 695+(66 if w2 and i % 2 else 0); f = max(q.L for q in D if q.site == t); s.p.add_patch(plt.Rectangle((x, y-3.6), 7, 3.6, fc=col[t], ec=INK, lw=.5)); s.t(x+9, y-1.8, f'{t}, {f:.0f} m', 7, va='center'); y -= 5 if not w2 or i % 2 or i == len(S)-1 else 0
    co = coverage(z, c); s.notes(['#Tag in each room', 'Room, enclosure if one hangs there, D data ports, B automation ports, longest cable of the room in m with all drops and slack. 85 m is the aim, 90 m the limit, measured to the last rack.', 'Access points in rooms are named after the room: AP-'+(rs[0].id if rs else '08TP05')+'.'+(' Not named on the plan for lack of space: '+', '.join(miss)+'.' if miss else ''), '#Wireless', *(['Names of the devices in the spine: T-192, at 1:200.'] if spine_only(z, c) else []), f'5 GHz, {TM.AP_EIRP:.0f} dBm in rooms, 14 dBm in corridors, channels in T_devices. Walls are faced with steel and cost {TM.WALL_DB:.0f} dB, so every room in use has its own access point. Weakest place: {co[0]:.0f} dBm in {co[1]}; {TM.AP_NEED:.0f} dBm needed.', '#Ladder', f'Fullest place {most} cables of {TM.TRAY_N} allowed (40 % fill of the 360 wide copper part).', 'Where no ladder is drawn, the last cables of a run hang on hooks above the ceiling.'], y-2); s.save(pdf)
def coverage(z, c=None):
    """weakest level in dBm over all rooms and corridors that have access points, and where"""
    G = collections.defaultdict(list); [G[q.room].append(q.p) for q in model()['dev'] if q.kind == 'ap' and q.z == z]; out = (99, '')
    lv = lambda d: TM.AP_EIRP-TM.AP_1M-10*TM.AP_EXP*math.log10(max(1, d)); low = TM.AP_EIRP-14.      # corridor points send less
    for rid, A in G.items():
        if rid is None or c is not None and not c.contains(room(rid).fp.centroid): continue
        r = room(rid); h = min(L.height(r)-1., 8.); m = max(min(math.dist(p, a) for a in A) for p in [*r.fp.exterior.coords, *[tuple(np.add(a, b)/2) for a, b in r.edges]]); out = min(out, (lv(math.hypot(m, h)), rid))
    g = L.net(z); src = G.get(None, [])
    if src:
        for a, b, w in L.corridor(z)[1]:
            if math.dist(a, b) < 2.5: continue                       # a doorway: served from the hall behind it
            for t in np.linspace(.05, .95, max(2, int(math.dist(a, b)/3))):
                p = np.add(a, np.subtract(b, a)*t)
                if c is not None and not c.contains(Point(p)): continue
                e = sorted(src, key=lambda q: math.dist(q, p))[:6]; hall = DK[z].hall.buffer(.1); v = max(lv(math.hypot(math.dist(q, p), 1.5))-(0 if hall.contains(LineString([q, p])) else 8 if abs(q[0]-p[0])+abs(q[1]-p[1]) < 25 else TM.WALL_DB) for q in e)-low; out = min(out, (v, 'the corridor'))      # 8 dB round one corner
    return out
def safety_plan(no, z, nm, c, pdf):
    M = model(); d, s, ax, P = start(no, 'Security, voice alarm, intercom', z, nm, c); rs = rooms_on(z, c); kinds = ('cam', 'read', 'sp', 'icom', 'clock', 'etel'); D = on(z, c, kinds); by = collections.defaultdict(list); [by[q.room].append(q) for q in D]; ladder(ax, P, z, c, True); k = collections.Counter(q.kind for q in D); T = []
    [P.add(g) for g in wall_sym(ax, [(q.p, q.m) for q in D if q.kind == 'read'], 'reader', CDEV['read'], 1.6)]
    for kd in ('cam', 'icom', 'etel', 'clock', 'sp'): ceil_sym(ax, P, [q for q in D if q.kind == kd], kd)
    [wedge(ax, q) for q in D if q.kind == 'cam' and q.room is None and not q.get('hold')]
    for r in rs:
        sp = [q for q in by.get(r.id, []) if q.kind == 'sp']; l = [f'{len(sp)} x {sp[0].w:g} W', f'{sp[0].level:.0f} dBA'] if sp else []; T.append((r.fp.area, r, [[r.id, *l], [r.id, ' '.join(l)], [r.id]] if l else [[r.id]]))
    tag_rooms(P, ax, s, T, no, d.hall.intersection(c)); miss = [] if spine_only(z, c) else [q.tag for q in D if q.room is None and q.kind in ('cam', 'icom') and not corridor_tag(P, ax, z, c, q, CDEV[q.kind])]; y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y -= 8
    y = legend(s, [('[C', CDEV['cam'], f'Camera, 4 megapixel dome ({k["cam"]}). Pale fan: view in a corridor'), ('panel', CDEV['read'], f'Card reader beside a door, 1.10 above floor ({k["read"]})'), ('dot', CA, f'Speaker, loop A ({sum(q.kind == "sp" and q.side == "A" for q in D)})'), ('dot', CB_, f'Speaker, loop B ({sum(q.kind == "sp" and q.side == "B" for q in D)})'), ('[i', CDEV['icom'], f'Intercom, 1.40 above floor ({k["icom"]})'), *([('[T', CDEV['etel'], f'Emergency telephone, fire-rated line, 1.20 above floor ({k["etel"]})')] if k['etel'] else []), ('(K', CDEV['clock'], f'Clock, 2.20 above floor ({k["clock"]})')], y)
    sp = [q for q in D if q.kind == 'sp']; mg = min(((q.level-q.need), q.tag, q.level, q.need) for q in sp) if sp else None
    s.notes(['#Tag in each room', 'Room, number of speakers and their 100 V tap, sound level at the worst point in the room. Devices in rooms are named after the room: CAM-, CR-, IC-, ET-, CL-, SP- and the room number. ET-ST: in a stair, SP-ST: its speaker, one on every landing.'+(' Names of the devices in the spine: T-192, at 1:200.' if spine_only(z, c) else '')+(' Not named on the plan for lack of space: '+', '.join(miss)+'.' if miss else ''), f'Voice zones: '+', '.join(sorted({q.pz for q in D if q.kind == 'sp' and q.get('pz') and not q.get('stair') and not q.get('lift')}))+'. Loops: zone schedule.', '#Voice alarm', *([f'Emergency speech is 15 dB above the noise of the room (NC + 7) and at least 75 dBA in cabins. 3 dB are kept for the loss of the line. Least margin on this sheet: {mg[0]:.0f} dB at {mg[1]} ({mg[2]:.0f} dBA, {mg[3]:.0f} needed).'] if mg else []), 'Speakers of loops A and B take turns, so one broken loop leaves every second speaker. In a room with one speaker the corridor speaker outside is on the other loop.', 'Corridor speakers are 6 m apart and numbered along the corridor.', '#Cameras', 'In corridors, public rooms and technical rooms. None in cabins, the medbay, changing rooms or washrooms.', '#Doors', 'A reader door unlocks in a fire alarm in the way out. Every reader door has a contact and an exit button.'], y-3); s.save(pdf)
def halls_sheet(no, pdf):
    """cold store, seed vault, fore stores and heat exchanger halls: every device"""
    import elec_model as EM; M = model(); R_ = EM.HR; sc = 300; C, F, H = EM.HL.COLD, EM.HL.FORE, EM.HL.HEAT; mir = lambda r, q: r if q > 0 else (-r[2], r[1], -r[0], r[3]); s = Sheet(no, 'Stores and heat exchanger halls', sc, 'Data, wireless and security, deck 29 and beside the reactor', where=(0, unary_union([box(*r) for r in (R_['dock'], R_['store'], R_['vault'], R_['fore'], *[mir(R_[k], q) for k in ('hot', 'cold') for q in (1, -1)])]))); cnt = collections.Counter()
    for ttl, pre, rs, x, y, w, h in (('Fore stores, deck 29', ('FST',), [R_['fore']], 30, 200, 66, 330), ('Cold store and seed vault, deck 29', ('CLD', 'SDV'), [R_['dock'], R_['store'], R_['vault']], 100, 190, 300, 350), ('Heat exchanger hall, starboard', ('HX1',), [R_['hot'], R_['cold']], 408, 190, 276, 164), ('Heat exchanger hall, port', ('HX2',), [mir(R_['hot'], -1), mir(R_['cold'], -1)], 408, 376, 276, 164)):
        ax, P = hall_view(s, rs, x, y, w, h, sc, 0 if pre[0][0] == 'H' else -24); s.t(x+4, y+h+9, ttl, 9, w='bold'); mm = ax.mm; D = [q for q in M['dev'] if q.get('hall') and q.tag.split('-')[1].startswith(pre)]; g = T2(unary_union([box(*r) for r in rs])).buffer(-.3*mm); cnt.update(('ctl' if q.net == 'control' else q.kind) for q in D)
        for sx in (1, -1): [P.add(e) for e in wall_sym(ax, [(q.p, inward(q.p, rs)) for q in D if q.kind == 'data' and (q.net == 'control') == (sx < 0)], 'data', CDAT if sx > 0 else '#c0392b', 1.5)]
        [P.add(e) for e in wall_sym(ax, [(q.p, inward(q.p, rs)) for q in D if q.kind == 'bas'], 'reader', '#8a6d1f', 1.3)]
        for q in D: q.kind == 'icom' and q.__setitem__('m', inward(q.p, rs))
        [ceil_sym(ax, P, [q for q in D if q.kind == k], k) for k in ('ap', 'cam', 'icom')]; lost = []
        for t in [t for t in M['S'].values() if t.get('hall') and t.tag.split('-')[1].startswith(pre)]: p = t2(t.pt); P.add(tile(ax, p, 'Z', '#c0392b', size=2.8)); P.put([[t.tag]], g, at=p, sizes=(2.0, 1.8), c='#c0392b', step=.5*mm) or lost.append(t.tag)
        for q in D: P.put([[q.tag, f'{q.L:.0f} m'], [q.tag]], g, at=t2(q.p), sizes=(1.8,), c=CDEV.get(q.kind, '#8a6d1f' if q.kind == 'bas' else CDAT if q.net == 'ship' else '#c0392b'), step=.5*mm) or lost.append(q.tag)
        if lost: print('NO PLACE FOR A TAG', no, lost)
    S = [t for t in M['S'].values() if t.get('hall')]; rows = []
    for t in S: k = t.tag[3:]; d, l = TM.hall_level(k); rows.append([t.tag, t.name, t.up, str(t.ports), f"{max(q.L for q in t.dev):.0f}", f'{d:.0f}', f'{l:.0f}', f'{t.kw:.1f}'])
    s.table(34, 172, [('Enclosure', 24, 'l'), ('Place', 78, 'l'), ('Fibre from', 24, 'l'), ('Ports', 16, 'r'), ('Longest cable m', 32, 'r'), ('Furthest from an access point m', 54, 'r'), ('Level there dBm', 32, 'r'), ('kW', 14, 'r')], rows, size=7, row=5.4, head='Enclosures')
    y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y = legend(s, [('data', CDAT, f'Data outlet, two ports ({cnt["data"]})'), ('data', '#c0392b', f'Outlet of the ship control network, two ports ({cnt["ctl"]})'), ('panel', '#8a6d1f', f'Port for an automation controller ({cnt["bas"]})'), ('(o', CDEV['ap'], f'Wireless access point ({cnt["ap"]})'), ('[C', CDEV['cam'], f'Camera, 4 megapixel dome ({cnt["cam"]})'), ('[i', CDEV['icom'], f'Intercom beside a way in ({cnt["icom"]})'), ('[Z', '#c0392b', f'Enclosure with switches, on fibre ({len(S)})')], y-8)
    s.notes(['#Tags', 'Every device has the name of its enclosure. The length is that of its cable, with all climbs and drops. 90 m is the limit.', '#Fibre', 'Deck 29: from TR-24 through Data riser C, the lift lobby and the vehicle hold. Heat exchanger halls: from TR-06R down the aft riser and through the reactor hall.', '#Wireless', f'Line of sight, {TM.AP_NEED:.0f} dBm needed. In the cold store an access point hangs over each main aisle, because full racks stop the signal. In the heat exchanger halls two stand on the floor of each bay, 24 m under the gallery, and one on the gallery.', '#Columns', 'Black squares, see S-130. No device is nearer than 1.0 m to one. Every place on the floor is in the line of sight of an access point.', '#Cold', 'Everything in the cold store and the vault is made for -30 °C. The enclosures have a heater.', '#Speakers', 'Horns, refuges and stairs of the halls: T-191.'], y-3); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
HP = [(('GDN', 'FAB', 'HLD'), 24, 300, 304, 236, 'Garden, fabrication hall, main hold'), (('VEHS', 'VEHP', 'FST'), 336, 300, 176, 236, 'Vehicle hold, fore stores'), (('CLD', 'SDV'), 520, 300, 160, 236, 'Cold store, seed vault'), (('ENGS', 'ENGP', 'HXS', 'HXP', 'RCT'), 24, 40, 260, 236, 'Engine, reactor and heat exchanger halls'), (('PLU',), 288, 40, 94, 236, 'Upper engine plant, deck 15'), (('PLL',), 386, 40, 92, 236, 'Lower engine plant, deck 35'), (('TNKS', 'TNKP'), 482, 40, 198, 236, 'Water tank galleries, deck 22')]
HP2 = [((k,), 24, y, 652, h, t) for k, y, h, t in (('SPBP', 482, 68, 'Spine cargo bays, port, floor on deck 26'), ('SPBS', 404, 68, 'Spine cargo bays, starboard, floor on deck 26'), ('NACP', 274, 120, 'Nacelle drive, port, floor on deck 32'), ('NACS', 144, 120, 'Nacelle drive, starboard, floor on deck 32'))]
def horn_sheet(no, pdf, HP=HP, sc=750, ttl0='Voice alarm of the big halls'):
    """horns, refuges and stairs of the big halls"""
    import telecom_sys as TS; M = model(); H = {h.code: h for h in TS.halls()}; on_ = {k for q in HP for k in q[0]}; H = {k: h for k, h in H.items() if k in on_}; s = Sheet(no, ttl0, sc, 'Horn speakers, refuges with an emergency telephone'); cnt = collections.Counter()
    for cs, x, y, w, h, ttl in HP:
        g = unary_union([box(*r) for k in cs for r in H[k].rects]); b = T2(g).bounds; mm = sc/1000; ax = s.view(x, y, w, h, (b[0]+b[2])/2-w*mm/2, (b[1]+b[3])/2-h*mm/2, sc, z=0); P = Placer(ax); P.sym = []; s.t(x+3, y+h-5, ttl, 9, w='bold'); s.p.add_patch(plt.Rectangle((x, y), w, h, fc='none', ec='#aab2b9', lw=.6)); P.add(box(ax.get_xlim()[0], ax.get_ylim()[1]-9*mm, ax.get_xlim()[1], ax.get_ylim()[1]))
        for k in cs:
            for r in H[k].rects: draw(ax, T2(box(*r)), '#f6f8f9', INK, .25, 1)
            D = [q for q in M['dev'] if q.get('horn') == k]; [ceil_sym(ax, P, [q for q in D if q.side == a], 'sp') for a in 'AB']; cnt.update(q.side for q in D)
        inn = lambda p: ax.get_xlim()[0]+2*mm < p[0] < ax.get_xlim()[1]-2*mm and ax.get_ylim()[0]+2*mm < p[1] < ax.get_ylim()[1]-9*mm; Rf = []
        for q in [q for q in TS.refuges() if g.buffer(3).contains(Point(q.p[:2])) and any(abs(q.p[2]-H[k].z) < 34 and (H[k].rects and box(*unary_union([box(*r) for r in H[k].rects]).bounds).buffer(3).contains(Point(q.p[:2]))) and hall_of(q.hall, k) for k in cs)]:
            p = t2(q.p[:2]); P.add(tile(ax, p, 'T', CDEV['etel'], size=2.5)); P.sym.append(p); cnt['ref'] += 1; Rf.append((q, p))
        for q, p in Rf: P.put([[q.tag]], Point(p).buffer(9*mm), at=p, sizes=(1.8,), c=CDEV['etel'], step=.5*mm) or P.out([q.tag], p, c=CDEV['etel']) or print('NO PLACE FOR A TAG', no, q.tag)
        for t in TS.stair_list():
            if g.buffer(4).contains(Point(t.x, t.y)) and inn(t2((t.x, t.y))): P.add(tile(ax, t2((t.x, t.y)), t.label.split()[-1].title() if len(t.label.split()[-1]) > 2 else t.label.split()[-1], INK, size=2.8))
        for k in cs: r = max(H[k].rects, key=lambda r: box(*r).area); P.put([[k, f"{len([q for q in M['dev'] if q.get('horn') == k])} x {TS.horns(k)[3]:g} W"], [k]], T2(box(*r)), at=T2(box(*r)).centroid.coords[0], sizes=(2.2, 1.8), step=.6*mm)
    rows = [[h.code, h.name, h.tr, f'{h.noise:.0f}', str(len(TS.horns(h.code)[0])), f'{TS.horns(h.code)[3]:g}', f'{TS.horns(h.code)[1]:.0f}', f'{TS.horns(h.code)[2]:.0f}'] for h in H.values()]; y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y = legend(s, [('dot', CA, f'Horn speaker, loop A ({cnt["A"]})'), ('dot', CB_, f'Horn speaker, loop B ({cnt["B"]})'), ('[T', CDEV['etel'], f'Refuge with emergency telephone ({cnt["ref"]})'), ('[A', INK, 'Stair with its letter: speaker and telephone on every landing')], y-8)
    y = s.table(695, y-9, [('Hall', 13, 'l'), ('From', 15, 'l'), ('Noise dBA', 19, 'r'), ('Horns', 13, 'r'), ('W', 9, 'r'), ('dBA', 11, 'r'), ('Needed', 15, 'r')], [[r[0], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows], size=7, row=4.2, head='Level at the worst point'); y = (y if isinstance(y, (int, float)) else 420)
    s.notes(['#Horns', f'{TS.HORN:.0f} dB at 1 W and 1 m, on walls, columns and gallery fronts, 6 m over the floor. The places are a grid: the real ones follow the structure within 3 m.', f'Noise of {TS.HALL_NOISE:.0f} dBA is a first value for halls with machines, 65 in the garden, 70 at the water tanks. Needed: 15 dB over it, and {TS.LINE_DB:.0f} dB for the line.', '#Life safety, open', 'The noise and the echo of the halls are not known. See T-002.', '#Refuges', f'{cnt["ref"]} here, {len(TS.refuges())} in the ship. All are in the schedule T_devices, those of the sensor bays too.', '#Loops', 'Each second horn is on the other loop. Hangar bays: T-188.'], y-3); s.bar(30, 26, sc); s.bow(150, 28); s.save(pdf)
def long_sheet(no, pdf): horn_sheet(no, pdf, HP2, 500, 'Voice alarm of the long halls')
def hall_of(h, k): return {'cargo': 'HLD', 'fab': 'FAB', 'garden': 'GDN', 'reactor': 'RCT', 'plant_u': 'PLU', 'plant_l': 'PLL', 'fore': 'FST'}.get(h) == k or h == 'cold' and k in ('CLD', 'SDV') or h == 'vehicle' and k[:3] == 'VEH' or h == 'engine' and k[:3] == 'ENG' or h == 'heat' and k[:2] == 'HX' or h == 'tank' and k[:3] == 'TNK' or h == 'spine' and k[:3] == 'SPB' or h == 'nacelle' and k[:3] == 'NAC'
def spine_sheet(no, pdf):
    """the spine in strips at 1:200, every device with its name"""
    M = model(); sc = 200; y0, y1 = -268., 146.; n = 4; st = (y1-y0)/n; d = DK[0]; s = Sheet(no, 'Spine, deck 23, in strips', sc, 'Data, wireless, security and voice alarm between the reactor housing and the bow part'); mm = sc/1000; lost = []
    for i in range(n):
        a, b = y1-(i+1)*st, y1-i*st; c = box(-6.5, a, 6.5, b); g = T2(c).bounds; w, h = 640, 112; x, y = 24, 440-i*134; ax = s.view(x, y, w, h, (g[0]+g[2])/2-w*mm/2, (g[1]+g[3])/2-h*mm/2, sc, z=0); s.t(x+2, y+h+3, f'Strip {i+1}: y {b:+.0f} to {a:+.0f} m', 9, w='bold'); K.background(ax, d, c.buffer(1.), sc); P = Placer(ax); P.sym = []; lad_ = [T2(lane(u, v).intersection(c)) for (u, v), n_ in M['tray'].get(0, {}).items() if lane(u, v).intersects(c)]; [draw(ax, g_, CDAT, 'none', 0, 4, alpha=.25) for g_ in lad_ if not g_.is_empty]; D = [q for q in M['dev'] if q.z == 0 and q.room is None and not q.get('hall') and not q.get('horn') and not q.get('refuge') and c.contains(Point(q.p))]
        [P.add(T2(e.exterior).buffer(.1*mm)) for e in polys(d.hall.intersection(c))]
        for kd in ('ap', 'cam', 'icom', 'etel', 'sp'): ceil_sym(ax, P, [q for q in D if q.kind == kd], kd)
        [wedge(ax, q) for q in D if q.kind == 'cam']
        for t in [t for t in M['S'].values() if t.z == 0 and t.pt and c.contains(Point(t.pt)) and t.kind == 'SPINE']: p = t2(t.pt); P.add(tile(ax, p, 'Z', '#c0392b', size=2.8)); P.out([t.tag], p, c='#c0392b') or lost.append(t.tag)
        for q in sorted(D, key=lambda q: q.kind == 'sp'): col = COL[q.side] if q.kind == 'sp' else CDEV[q.kind]; P.put([[q.tag]], Point(q.view).buffer(5*mm), at=q.view, angles=(0, 90), sizes=(1.8,), c=col, step=.5*mm) or P.out([q.tag], q.view, c=col) or lost.append(q.tag)
    lost and print('NO PLACE FOR A TAG', no, lost[:9]); y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y = legend(s, [('(o', CDEV['ap'], 'Wireless access point'), ('[C', CDEV['cam'], 'Camera. Pale fan: its view'), ('[i', CDEV['icom'], 'Intercom'), *([('[T', CDEV['etel'], 'Emergency telephone')] if any(q.kind == 'etel' and q.z == 0 and q.room is None and c.contains(Point(q.p)) for q in M['dev']) else []), ('dot', CA, 'Speaker, loop A'), ('dot', CB_, 'Speaker, loop B'), ('[Z', '#c0392b', 'Enclosure at the wall'), ('band', CDAT, 'Data ladder')], y-8); s.notes(['#Strips', 'Strip 1 begins at the bow part, strip 4 ends at the lift lobby of the reactor housing.', '#Enclosures', 'Each has a cable from the bow end and one from the aft end, and two circuits of 208 V.', '#More', 'Lengths, channels and loops: T_devices.'], y-3); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def inward(p, rs):
    """direction into the hall from the nearest wall"""
    r = min(rs, key=lambda r: box(*r).distance(Point(p))); d = [(abs(p[0]-r[0]), (1., 0.)), (abs(p[0]-r[2]), (-1., 0.)), (abs(p[1]-r[1]), (0., 1.)), (abs(p[1]-r[3]), (0., -1.))]; return min(d)[1]
if __name__ == '__main__':
    import telecom_sheets as TS
    K.load(); model(); J = [(no, data_plan, (no, z, nm, c)) for no, z, nm, c in deck_sheets('T', 100)]+[(no, safety_plan, (no, z, nm, c)) for no, z, nm, c in deck_sheets('T', 150)]+[('T-190', halls_sheet, ('T-190',)), ('T-191', horn_sheet, ('T-191',)), ('T-192', spine_sheet, ('T-192',)), ('T-193', long_sheet, ('T-193',))]+__import__('telecom_prop_draw').jobs()+__import__('telecom_jump_draw').jobs()+TS.jobs()
    if sys.argv[1:] == ['check']: print(TS.files(), 'runs'); TS.checks(); sys.exit()
    K.run('T', 'Telecom', J, procs=2)
    if not sys.argv[1:]: print(TS.files(), 'runs'); TS.checks()
