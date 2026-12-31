"""Electrical sheets.   usage: python elec.py [sheet numbers...]   -> pdf/E.pdf, schedules/E_*.csv, loads_E.csv, points_E.csv, open_E.csv, routes/E.json"""
import sheet as K; from sheet import *
import basis as B, route as R, elec_light as L, elec_model as EM, collections
from elec_draw import *; from elec_model import name, Z, room
from elec_sheets import fire_wall, shared, Sheet
M = {}
def model():
    if not M: M.update(EM.model())
    return M
def ck(l): return f"{l.ckt[0]}/{l.ckt[1]}" if l.get('ckt') else ''
_by = {}
def loads_of(rid):
    if not _by:
        for l in model()['loads']: _by.setdefault(l.room, []).append(l)
    return _by.get(rid, [])
def merge(cs):
    """['DB-08-A/3', 'DB-08-A/5'] -> ['DB-08-A/3,5']"""
    d = {}
    for c in cs:
        t, n = c.rsplit('/', 1); d.setdefault(t, []); n in d[t] or d[t].append(n)
    out = []
    for t, n in d.items():
        n.sort(key=int); s = f'{t}/'+','.join(n[:4]); out.append(s+('+%d' % (len(n)-4) if len(n) > 4 else ''))
    return out
_ck2 = {}
def circuits_of(rid):
    """circuit numbers by kind: a room with many sockets has several circuits, each holding a copy of the load"""
    if not _ck2:
        for t, p in model()['Q'].items():
            for c in p.circuits:
                for l in c.loads: _ck2.setdefault(l.room, {}).setdefault(l.kind, []).append(f'{t}/{c.no}')
        for l in model()['big']: _ck2.setdefault(l.room, {}).setdefault('motor', []).append(f'{l.ckt[0]}/{l.ckt[1]}')
    return _ck2.get(rid, {})
def rooms_on(z, c): return [r for r in DK[z].rooms if c.contains(r.fp.centroid)]
def base_place(ax, d, c):
    """what the background already holds; labels stay inside a room or the corridor, so they never cross a wall"""
    P = Placer(ax)
    for n, k, b in d.shaft: c.contains(b.centroid) and P.add(T2(b))
    for q in d.doors: q.get('poly') is not None and P.add(T2(q['poly']))
    return P
def corr_label(P, ax, z, c, pts, m, col):
    """a tag in the corridor beside one of the things it names"""
    hall = T2(DK[z].hall.intersection(c))
    for p in pts:
        q = t2(p[0]); a = ang(p[1])
        for g in polys(hall):
            if g.distance(Point(q)) < 3. and P.put([[m]], g.intersection(Point(q).buffer(16*ax.mm+4)), at=q, angles=(a,), sizes=(1.8,), c=col, step=.7*ax.mm): return True
    return False
def narrow(lines):
    """the same tag on more, shorter lines"""
    out = []
    for l in lines:
        if len(l) <= 9: out.append(l); continue
        a, _, b_ = l.partition('/') if '/' in l else l.partition(' '); out += [a+('/' if '/' in l else ''), b_] if b_ else [a]
    return out
def outside(ax, s, hall): mm = ax.mm; return box(ax.get_xlim()[0]+2*mm, ax.get_ylim()[0]+2*mm, ax.get_xlim()[1]-2*mm, ax.get_ylim()[1]-2*mm).difference(T2(s.con)).union(T2(hall).buffer(-.3*mm))
# ---------------------------------------------------------------- lighting plans
def lighting(no, z, nm, c, pdf):
    m_ = model(); d = DK[z]; hold = z == int(HL.VEH['z0']); s, ax, sc, *H = hold_view(no, f'Lighting, deck {d.no}') if hold else deck_view(no, f'Lighting, deck {d.no}', z, nm, c, tags=False); P = base_place(ax, d, c); marks(ax, P, z, c); rs = rooms_on(z, c); n = collections.Counter(); W = need = 0; miss = []; mm = ax.mm; tagd = []
    for r in rs:
        q = L.room_lights(z, r.id); fam = L.LUM[q['type']]; W += q['w']; need += B.room(r)['light']*r.fp.area; em = q['em']; n[q['type']] += len(q['pts']); a = math.radians(q['angle']); an = ang((math.cos(a), math.sin(a)))
        for flag, fc in ((False, 'w'), (True, CLS)):
            pts = [t2(p) for i, p in enumerate(q['pts']) if (i in em) == flag]
            if not pts: continue
            gs = rects(ax, pts, *fam[3], an, fc, INK if not flag else CLS) if isinstance(fam[3], tuple) else dots(ax, pts, fam[3], fc, INK if not flag else CLS); [P.add(g.buffer(.15*mm)) for g in gs]
        for p in q['sensors']: g = dots(ax, [t2(p)], .1, '#f2c14e', INK, least=1.0); P.add(g[0].buffer(.2*mm))
        if r.door is not None and 'riser' not in r.type:                                        # switch inside, beside the door
            p = np.array(r.door[0]); I = r.fp.exterior; k = I.project(Point(p)); w = r.door[1]/2+.25; L_ = I.length; pp = [np.array(I.interpolate((k+e) % L_).coords[0]) for e in (w, -w)]; i = max(range(2), key=lambda i: min(math.dist(pp[i], v) for v in I.coords)); t = pp[1-i]-pp[i]; nn = np.array((-t[1], t[0])); nn = nn/np.linalg.norm(nn); nn = nn if r.fp.contains(Point(pp[i]+nn*.1)) else -nn; [P.add(x) for x in wall_sym(ax, [(pp[i], nn)], 'button', INK, 1.0)]
        ck_ = circuits_of(r.id); L1 = merge(ck_.get('light', [])); L2 = merge(ck_.get('em', [])); poly = T2(r.fp); al = ang(r.along if not r.shaped else L.frame(r)[0]); ln = f"{len(q['pts'])} {q['type']}"; full = [f'{r.id} {r.type}', f"{ln}  {q['lux']:.0f} lx", *L1, *L2]; mid = [r.id, f"{ln} {q['lux']:.0f} lx", *L1, *L2]; tagd.append((r.fp.area, r, [full, mid, [r.id, ln, *L1, *L2], [f'{r.id} {ln}', ' '.join(L1+L2)], narrow([r.id, ln, *L1, *L2])], al, t2(r.c.coords[0]), poly))
    for ar, r, alt, al, at, poly in sorted(tagd, key=lambda q: q[0]):
        if not (P.put(alt, poly, at, (al, al-90 if al > 0 else al+90), (2.2, 2.0, 1.8), step=max(.5*mm, math.sqrt(ar)/40)) or P.put(alt+[[f'{r.id}', *alt[2][1:3]], [r.id, alt[2][1]]], poly, at, (al, al-90 if al > 0 else al+90), (1.8,), step=.4*mm)): miss.append((r, alt[2], at))
    note = hold_lights(ax, P, H[0], n) if hold else []; W += sum(L.LUM[t][2]*n[t] for t in ('H2',)) if hold else 0
    Ls, runs = L.corridor(z); grp = collections.defaultdict(list)
    for i, (p, t, ty, sd, run) in enumerate(Ls):
        if c.contains(Point(p)): grp[sd, ty].append((p, t, i)); n[ty] += 1; W += L.LUM[ty][2]
    for (sd, ty), q in grp.items():
        for p, t, i in q: g = rects(ax, [t2(p)], *L.LUM[ty][3], ang(t), COL[sd], COL[sd], least=1.6); P.add(g[0].buffer(.1*mm))
    for p, nme in L.stairs(z):
        if c.contains(Point(p)): g = rects(ax, [t2(p)], .6, .1, 90, CLS, CLS, least=1.6); P.add(g[0]); n['W1'] += 1; W += L.LUM['W1'][2]
    for p, dr in L.exits(z):
        if not c.buffer(1).contains(Point(p)): continue
        q = t2(p); hw = 1.5*mm; best = q
        for dx in np.arange(0, 4.2, .6):                                                          # slide it off the luminaires
            for sg in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                e = (q[0]+sg[0]*dx*mm, q[1]+sg[1]*dx*mm); g = box(e[0]-hw, e[1]-.8*mm, e[0]+hw, e[1]+.8*mm)
                if P.free(g): best = e; break
            else: continue
            break
        g = rects(ax, [best], 3*mm, 1.5*mm, 0, CLS, INK, least=.1)[0]; P.add(g.buffer(.2*mm)); n['X1'] += 1; W += L.LUM['X1'][2]
        if dr is not None: v = np.array(t2(dr)); e = np.array(best); ax.annotate('', e+v*3.8*mm, e+v*1.2*mm, arrowprops=dict(arrowstyle='-|>', lw=.7, color=CLS, shrinkA=0, shrinkB=0, mutation_scale=5), zorder=9); P.add(LineString([best, e+v*4*mm]).buffer(.5*mm))
    for l in m_['loads']:
        if l.kind == 'clight' and l.z == z and l.get('ckt'):
            pts = [Ls[i] for i in l.pts if c.contains(Point(Ls[i][0]))]
            if pts: k = len(pts); corr_label(P, ax, z, c, [pts[k//2], pts[k//3], pts[-1], pts[0]]+pts, ck(l), COL['LS' if l.cls == 1 else l.side])
    keep = outside(ax, s, d.hall.intersection(c)); lost = [r.id for r, l_, at in miss if not P.out([' '.join(l_[:2]), ' '.join(l_[2:])] if len(l_) > 2 else l_, at, keep=keep, far=170)]
    if lost: print('NO PLACE FOR A TAG', no, lost)
    fams = [t for t in L.LUM if n[t]]; y = 566; s.t(695, y, 'Luminaires on this sheet', 10, w='bold', va='top'); y -= 8
    sym = {'panel': 'panel', 'down': 'dot', 'linear': 'bar', 'bay': 'big', 'corr': 'bar*', 'stair': 'bar*', 'exit': 'sign'}
    y = legend(s, [(sym[L.LUM[t][4]], INK if L.LUM[t][4] not in ('corr', 'stair', 'exit') else CLS if L.LUM[t][4] != 'corr' else CA, f'{t}  {n[t]} x  {L.LUM[t][0]}, {L.LUM[t][1]:,} lm, {L.LUM[t][2]} W' if L.LUM[t][1] else f'{t}  {n[t]} x  {L.LUM[t][0]}, {L.LUM[t][2]} W') for t in fams], y)
    y = legend(s, [('panel*', CLS, 'Filled green: life safety circuit, on battery for 90 min'), *([('dot*', CA, 'High bay on side A'), ('dot*', CB_, 'High bay on side B')] if hold else []), ('bar*', CA, 'Corridor light on side A'), ('bar*', CB_, 'Corridor light on side B'), ('dot*', '#f2c14e', 'Occupancy sensor in the ceiling'), ('panel*', INK, 'Switch or dimmer beside the door')], y-1)
    ea, el, wp = L.emergency_lux(z); hs = [r for r in rs if L.occupancy(r).startswith('on and off')]; ar = max(1, sum(r.fp.area for r in rs))
    s.notes([*(['#Tag in each room', 'Room, type. Number and type of luminaires, lux kept up on the working plane at 0.80. Then board / circuit; LS is the life safety board.'] if rs else []), '#Result', *([f"Installed {W/1000:.1f} kW, rooms {sum(L.room_lights(z, r.id)['w'] for r in rs)/ar:.1f} W/m² (basis {need/ar:.1f})"] if rs else [f'Installed {W/1000:.1f} kW']), *note, *([f'Corridors {L.corridor_lux(z):.0f} lx average', f'Emergency light on the corridor centre line, whole deck: {ea:.0f} lx average (10.8 needed), {el:.1f} lx least (1.1 needed)'] if runs else []), '#Control', (f'{len(hs)} rooms: on and off by sensor. Cabins: by hand, off 20 min after the last movement. Control rooms: always on, dimmed. ' if rs else 'Hold: from a panel at the way in. ')+'Corridors: one in three stays on, the rest dim to 30 % without movement.', 'Corridor lights are shared in turn between LS, A and B, so the loss of one side leaves two in three.'], y-3); s.save(pdf)
def hold_lights(ax, P, H, n):
    """high bays of the vehicle hold and the road, and where each half hangs"""
    A = H[0].area; h = HL.VEH['z1']-HL.VEH['z0']-.6-L.WORK; b = H[0].bounds; lx = B.TYPES['Hangar bay A']['light']; nx_, ny_ = 5, 7
    lux = nx_*ny_*L.LUM['H2'][1]*L.cu(5*h*((b[2]-b[0])+(b[3]-b[1]))/A)*L.DARK*L.LLF/A; big = {l.tag: l for l in model()['big']}
    for q, g in enumerate(H):
        x0, y0, x1, y1 = g.bounds; pts = [(x0+(i+.5)*(x1-x0)/nx_, y0+(j+.5)*(y1-y0)/ny_, i+j) for i in range(nx_) for j in range(ny_)]
        for k, sd in enumerate('AB'): [P.add(e) for e in dots(ax, [t2(p[:2]) for p in pts if p[2] % 2 == k], .45, COL[sd], COL[sd], least=2.2)]
        n['H2'] += len(pts); P.put([[f"{'Starboard' if q == 0 else 'Port'} hall", f'{len(pts)} H2  {lux:.0f} lx', f'{ck(big["VHL-29-1"])} (A)', f'{ck(big["VHL-29-2"])} (B)']], T2(g), t2((q and -38 or 38, 219)), sizes=(2.5,), step=1.)
    for q in H: column_lights(ax, P, q)
    r = [(x, HL.VEH['cross'][0]+dy) for x in (-3.5, 3.5) for dy in (3, 9)]; [P.add(e) for i, p in enumerate(r) for e in dots(ax, [t2(p)], .45, COL['AB'[i % 2]], COL['AB'[i % 2]], least=2.2)]; n['H2'] += 4
    sp = [HL.VEH['lift'][0]+3.5, HL.VEH['lift'][1]-3.5]; [P.add(e) for i, x in enumerate(sp) for e in dots(ax, [t2((x, (HL.VEH['y1']+HL.VEH['lift'][2])/2))], .45, COL['AB'[i]], COL['AB'[i]], least=2.2)]; n['H2'] += 2
    return [f'Each hall of {A:,.0f} m²: {nx_*ny_} high bays, 14.6 above the working plane, {lux:.0f} lx kept up (hangar bays in the basis: {lx:.0f}). Neighbours hang on sides A and B.', f"Their {n['H2']*L.LUM['H2'][2]/1000:.0f} kW are part of the {EM.VEH_KW:.0f} kW allowance for lights and sockets.", column_note([HL.VEH[k] for k in ('x0', 'y0', 'x1', 'y1')])]
def column_note(r): a, m = column_lux(r); q = COL_LIGHT; return f"Green: emergency lights on two sides of every column (S-130), {q['h']:.1f} up, {q['lm']:,} lm, {q['w']} W, own battery 90 min. They give 1 lx or more on {100*a:.0f} % of the floor. Lights along the walls are not laid out."
def fab_sheet(no, pdf):
    """the fabrication hall above deck 23: supply, machines and high bays"""
    M = model(); MV = M['MV']; V = HL.FAB; X, y0, y1 = V['hx'], V['y0'], V['y1']; hall = box(-X, y0, X, y1); pits = [box(V['px0'], V['py'][0], V['px1'], V['py'][1]), box(-V['px1'], V['py'][0], -V['px0'], V['py'][1])]; sc = 200; s = Sheet(no, 'Fabrication hall, power and lighting', sc, f"Above deck 23, floor level {V['z0']:+.2f} m", where=(0, hall)); mm = sc/1000; w, h = 250, 500; ox, oy = (y0+y1)/2-w*mm/2, -h*mm/2; ax = s.view(30, 58, w, h, ox, oy, sc, z=0); K.grid(ax, s, 30, 58, w, h, ox, oy, sc); P = Placer(ax); F_ = EM.FURNACE; nx_, ny_ = EM.FAB_BAYS
    draw(ax, T2(hall), 'none', '#59656f', .5, 1.4); [draw(ax, T2(p), '#eceff1', '#8d979f', .3, 1.4) for p in pits]; draw(ax, T2(box(-V['px0'], V['way_y']-1.3, V['px0'], V['way_y']+1.3)), 'none', '#8d979f', .3, 1.3, ls=(0, (6, 3)))
    bays = [(-X+(j+.5)*2*X/ny_, y0+(i+.5)*(y1-y0)/nx_, i+j) for i in range(nx_) for j in range(ny_)]; [[P.add(e) for e in dots(ax, [t2(p[:2]) for p in bays if p[2] % 2 == k], .3, COL[sd], COL[sd], least=1.7)] for k, sd in enumerate('AB')]
    way = {'A': [EM.FAB_WAY, (V['px0']+2.5, V['way_y']), (V['px0']+2.5, 174.)], 'B': [EM.FAB_WAY, (-V['px0']-2.5, V['way_y']), (-V['px0']-2.5, 174.)]}; tx = {'A': (V['px0']+2.5, 174.), 'B': (-V['px0']-2.5, 174.)}
    for sd in 'AB': [line(ax, [t2(p) for p in way[sd]], COL[sd], .5, 5, ls=(0, (6, 2)))]; P.add(T2(LineString(way[sd])).buffer(.8*mm)); P.add(tile(ax, t2(tx[sd]), 'T', COL[sd]))
    fw = [tx['B'], (-23.5, 174.), (-23.5, 181.5), (-33.2, 181.5), (-33.2, F_['at'][1])]; line(ax, [t2(p) for p in fw], COL['B'], .5, 5, ls=(0, (6, 2))); P.add(T2(LineString(fw)).buffer(.8*mm)); P.add(tile(ax, t2(fw[-1]), 'T', COL['B'])); a_ = T2(Point(F_['at']).buffer(3.9)); draw(ax, a_, 'none', INK, .3, 3); P.add(tile(ax, t2(F_['at']), 'E', COL['B']))
    for t, n, sd, kw, df, c, at in EM.FAB:
        if at: P.add(tile(ax, t2(at), 'M' if t[7:9] not in ('SO', 'WR', 'PT') else 'E', COL[sd], shape='ci' if t[7:9] not in ('SO', 'WR', 'PT') else 'sq'))
    g = T2(hall); tags = [([t, f'{kw:.0f} kW'], at, COL[sd]) for t, n, sd, kw, df, c, at in EM.FAB if at]+[([F_['tag'], f"{F_['kw']:,.0f} kW"], F_['at'], COL['B']), (['TX-AF', '2,500 kVA'], fw[-1], COL['B'])]+[([f'TX-FAB-{q}', f'{EM.FAB_TX} kVA'], tx[q], COL[q]) for q in 'AB']; lost = [l[0] for l, at, c in tags if not P.put([l, [' '.join(l)]], g, t2(at), sizes=(2.2, 2.0, 1.8), c=c, step=.4)]
    if lost: print('NO PLACE FOR A TAG', no, lost)
    A = hall.area; hh = V['z1']-V['z0']-.6-L.WORK; b = hall.bounds; lux = nx_*ny_*L.LUM['H2'][1]*L.cu(5*hh*((b[2]-b[0])+(b[3]-b[1]))/A)*L.DARK*L.LLF/A; y = 562; cl = [('Tag', 26, 'l'), ('Load', 66, 'l'), ('Side', 12, 'c'), ('Class', 14, 'c'), ('kW', 16, 'r'), ('Factor', 16, 'r'), ('Demand kW', 24, 'r')]
    rows = [[t, n, sd, str(c), f'{kw:.0f}', f'{df:.2f}', f'{kw*df:.0f}'] for t, n, sd, kw, df, c, at in sorted(EM.FAB, key=lambda q: (q[2], q[0]))]+[[F_['tag'], 'Arc furnace, at 13.8 kV', 'B', '4', f"{F_['kw']:,.0f}", '1.00', f"{F_['kw']:,.0f}"]]; y = s.table(320, y, cl, rows, size=6.6, row=5.4, head='Loads, allowances after the size of the machines'); y -= 20
    C_ = MV.cable; fl = {c: flow(c) for c in ('normal', 'A lost', 'B lost')}; rows = [[f'FAB {q}', f'TSG-{q}', f"{C_[f'FAB {q}'].wire} 15 kV", f"{C_[f'FAB {q}'].L:.0f}", f"{fl['normal'][f'FAB {q}'].kw:,.0f}", f"{fl['normal'][f'FAB {q}'].a:.0f}", f"{C_[f'FAB {q}'].amp}", f"{fl[('B' if q == 'A' else 'A')+' lost'][f'FAB {q}'].kw:,.0f}"] for q in 'AB']; y = s.table(320, y, [('Feeder', 20, 'l'), ('From', 20, 'l'), ('Cable', 28, 'l'), ('Length m', 20, 'r'), ('Normal kW', 24, 'r'), ('Normal A', 20, 'r'), ('Carries A', 20, 'r'), ('Other side lost kW', 34, 'r')], rows, size=6.6, row=5.4, head='13.8 kV feeders')
    sk = math.sqrt(3)*13.8*M['SC']['TSG-B']; sw = 100*2*F_['kw']/1000/F_['pf']/sk; y -= 20; s.t(320, y, 'Arc furnace', 10, w='bold')
    for q in (f"{F_['melt']:.0f} t of steel x {F_['kwh_t']:.0f} kWh/t = {F_['melt']*F_['kwh_t']/1000:.1f} MWh. At {F_['kw']/1000:.1f} MW one melt takes {F_['melt']*F_['kwh_t']/F_['kw']:.1f} h.", f'Short circuit power at TSG-B: {sk:.0f} MVA. An arc straight on the cable would swing about 2 x its power', f'and move the voltage by {sw:.1f} %: every lamp would flicker. So a converter holds the power steady (TX-AF and', 'converter beside the furnace), and ramps it over 60 s.', 'The furnace runs only while at least three generators run, and stops at once when only two are left.', f"The slow melt is a design choice: a shell of 7 m usually has 40 MW or more, twice what this plant makes."): y -= 7; s.t(320, y, q, 6.8)
    s.t(695, 566, 'Legend', 10, w='bold', va='top'); y = legend(s, [('dot*', CA, 'High bay H2 on side A'), ('dot*', CB_, 'High bay H2 on side B'), ('(M', CA, 'Machine or pump, side A blue, side B orange'), ('[E', CA, 'Equipment connection'), ('[T', CA, 'Transformer with its 480 V board'), ('dash', CB_, '13.8 kV cable in a steel duct')], 558)
    s.notes(['#Supply', 'Two feeders at 13.8 kV from the bow boards TSG-A and TSG-B, along the lane of deck 23 and through the two passages at y 170 into the entry pits. There TX-FAB-A and TX-FAB-B make 480Y/277 V, with a tie that is normally open. Side B has a 13.8 kV board of three ways: in, transformer, furnace.', '#One side lost', 'Cranes and cooling pumps (class 3) go over to the live side, so that a hanging plate can be set down and the furnace shell keeps its water. Everything else stops.', '#Two generators only', 'Furnace, mill, press, gantry mill, lathe, printer and welding are shed first, with the crop hall lights.', '#Lighting', f"{nx_*ny_} high bays, {lux:.0f} lx kept up on {A:,.0f} m² (hangar workshop in the basis: {B.TYPES['Hangar workshop']['lux']:.0f}). Emergency lights and exit signs of the hall are not laid out: see E-002.", '#Not given', 'The powers are not from a maker. Heat and fumes of the furnace are for the mechanical set.'], y-3); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def lamps(ax, P, parts, q=1):
    """high bays of the parts of a hall; q = -1: the mirrored hall to port"""
    for k in parts: [[P.add(e) for e in dots(ax, [t2((q*p[0], p[1])) for p in EM.HB_[k][0] if p[2] % 2 == i], .3, COL[sd], COL[sd], least=1.7)] for i, sd in enumerate('AB')]
def hall_tags(ax, P, L_, g, no, more=()):
    """machines and tags of a list of loads (tag, name, side, kW, factor, class, place)"""
    L_ = [q for q in L_ if q[6]]; el = lambda n: any(w in n.lower() for w in ('socket', 'cooler', 'desk')); [P.add(tile(ax, t2(q[6]), 'E' if el(q[1]) else 'M', COL[q[2]], shape='sq' if el(q[1]) else 'ci')) for q in L_]
    lost = [l[0] for l, at, c in [([q[0], f'{q[3]:g} kW'], q[6], COL[q[2]]) for q in L_]+list(more) if not P.put([l, [' '.join(l)]], g, t2(at), sizes=(2.2, 2.0, 1.8), c=c, step=.4)]
    if lost: print('NO PLACE FOR A TAG', no, lost)
def load_rows(L_): return [[t, n, sd, str(c), f'{kw:.1f}', f'{df:.2f}', f'{kw*df:.1f}'] for t, n, sd, kw, df, c, at in sorted(L_, key=lambda q: (q[5], q[2], q[0]))]
LCOL = [('Tag', 24, 'l'), ('Load', 74, 'l'), ('Side', 12, 'c'), ('Class', 13, 'c'), ('kW', 15, 'r'), ('Factor', 15, 'r'), ('Demand kW', 22, 'r')]
def cold_sheet(no, pdf):
    """cold store, seed vault and fore stores on deck 29"""
    M = model(); C, F = HL.COLD, HL.FORE; R_ = EM.HR; sc = 300; s = Sheet(no, 'Cold store, seed vault, fore stores', sc, f"Deck 29, power and lighting, floor level {C['z0']:+.2f} m, vault {C['vz']:+.2f} m", where=(int(C['z0']), unary_union([box(*R_[k]) for k in ('dock', 'store', 'vault', 'fore')]))); big = {l.tag: l for l in M['big']}
    ax, P = hall_view(s, [R_['dock'], R_['store'], R_['vault']], 112, 80, 306, 440, sc, int(C['z0'])); x0, x1, y0, y1 = HL.VEH['lift']; lf = T2(box(x0, y0, x1, y1)); draw(ax, lf, '#eceff1', '#8d979f', .3, 1.4); P.put([['Freight lift']], lf, sizes=(2.0,), c='#59656f'); column_lights(ax, P, box(*R_['dock']).union(box(*R_['store']))); lamps(ax, P, ('dock', 'store', 'vault'))
    hall_tags(ax, P, EM.COLD29, T2(unary_union([box(*R_[k]) for k in ('dock', 'store', 'vault')])), no, [([k, f'{len(EM.HB_[p][0])} {h}  {EM.HB_[p][1]:.0f} lx'], at, INK) for k, p, h, at in (('Dock', 'dock', 'H2', (-20, 271)), ('Cold store', 'store', 'H2', (4.7, 309)), ('Seed vault', 'vault', 'H1', (0, 344)))])
    a2, P2 = hall_view(s, [R_['fore']], 34, 80, 68, 440, sc, int(F['z0'])); lamps(a2, P2, ('fore',)); hall_tags(a2, P2, EM.FORE29, T2(box(*R_['fore'])), no, [(['Fore stores', f"{len(EM.HB_['fore'][0])} H2  {EM.HB_['fore'][1]:.0f} lx"], (-14, 164), INK)])
    y = s.table(426, 562, LCOL, load_rows(EM.COLD29+EM.FORE29), size=6.4, row=5.2, head='Loads, allowances'); y -= 18; y = s.table(426, y, [('Feeder', 24, 'l'), ('From', 24, 'l'), ('kW', 16, 'r'), ('Trip A', 18, 'r'), ('Cable', 34, 'l'), ('Cable m', 20, 'r'), ('Drop %', 18, 'r'), ('Class', 16, 'c')], [[t, l.ckt[0]+'/'+str(l.ckt[1]), f'{l.kw:.0f}', str(l.brk), name(l.wire, l.n), f'{l.L:.0f}', f'{l.vd:.1f}', str(l.cls)] for t, l in sorted(big.items()) if t.startswith(('CLD-29', 'FSF-29'))], size=6.4, row=5.2, head='Feeders, 480 V'); y -= 18
    rc = [l for l in M['loads'] if l.tag and l.tag.startswith(('REF-29', 'EVS-29', 'EVV-29', 'EVD-29', 'DHT-29'))]; s.table(426, y, [('Tag', 24, 'l'), ('Machine of the mechanical set', 84, 'l'), ('Board', 26, 'l'), ('kW', 16, 'r'), ('Side', 14, 'c'), ('Duty', 20, 'l')], [[l.tag, l.desc.split(', standby')[0], l.ckt[0], f'{l.kw:.1f}', l.side, 'standby' if l.standby else 'runs'] for l in sorted(rc, key=lambda l: l.tag)], size=6.4, row=5.2, head='Refrigeration, boards on deck 24')
    s.t(695, 566, 'Legend', 10, w='bold', va='top'); y = legend(s, [('dot*', CA, 'High bay on side A'), ('dot*', CB_, 'High bay on side B'), ('(M', CA, 'Motor, side A blue, side B orange'), ('[E', CA, 'Equipment connection'), ('panel', CLS, 'Emergency light on a column')], 558)
    s.notes(['#Supply', 'From the substations C on deck 24, through its floor and along the vehicle hold. Each feeder ends in a board in the hall. The places of the boards are open.', '#Refrigeration', f"From the mechanical set: {sum(l.kw for l in rc if l.tag.startswith('REF') and not l.standby):.1f} kW of racks on duty and one on standby, with the air coolers and the frame heaters. Class 4: shed when a side is lost. The store then warms slowly behind its insulation.", '#Lighting', f"Empty halls. Basis: {B.TYPES['Cold room']['lux']:.0f} lx in cold rooms and vaults, {B.TYPES['Warehouse']['lux']:.0f} in warehouses. "+(f"The seed vault has {EM.HB_['vault'][1]:.0f}. " if EM.HB_['vault'][1] < 200 else '')+'Racks take light from the aisles. All lamps for -30 °C.', '#Emergency lights', column_note([-C['x'], C['y0'], C['x'], C['y1']]), '#Not laid out', 'Emergency lights at the walls and in the vault, exit signs and sockets: see E-002.'], y-3); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def heat_sheet(no, pdf):
    """the two heat exchanger halls beside the reactor"""
    M = model(); MV = M['MV']; H = HL.HEAT; R_ = EM.HR; sc = 200; mir = lambda r, q: r if q > 0 else (-r[2], r[1], -r[0], r[3]); s = Sheet(no, 'Heat exchanger halls, power, lighting', sc, f"Beside the reactor hall, floor {H['z0']:+.2f} m, gallery on deck 23", where=(0, unary_union([box(*mir(R_[k], q)) for k in ('hot', 'cold') for q in (1, -1)])))
    for q, yy, sd in ((1, 62, 'A'), (-1, 312, 'B')):
        rs = [mir(R_[k], q) for k in ('hot', 'cold')]; ax, P = hall_view(s, rs, 34, yy, 410, 240, sc, 0); lamps(ax, P, ('hot', 'cold'), q); at = EM.HX_AT[sd]; dr = (q*H['x0'], H['way_y'][1]); w = [dr, (at[0], dr[1]), at]; line(ax, [t2(p) for p in w], COL[sd], .5, 5, ls=(0, (6, 2))); P.add(T2(LineString(w)).buffer(.8*sc/1000)); P.add(tile(ax, t2(at), 'T', COL[sd]))
        nm = 'Starboard' if q > 0 else 'Port'; hall_tags(ax, P, [r for r in EM.HEX if r[6] and r[6][0]*q > 0], T2(unary_union([box(*r) for r in rs])), no, [([f'TX-HX-{sd}', f'{EM.HX_TX} kVA'], at, COL[sd])]+[([f'{nm}, {b}', f'{len(EM.HB_[k][0])} H2  {EM.HB_[k][1]:.0f} lx'], (q*60, yb), INK) for k, b, yb in (('hot', 'hot bay', -325), ('cold', 'cold bay', -368))])
    fl = {c: flow(c) for c in ('normal', 'A lost', 'B lost')}; C_ = MV.cable; X_ = EM.HX; cl = [(n, w-(6 if n == 'Load' else 0), a) for n, w, a in LCOL]; y = s.table(460, 562, cl, load_rows(EM.HEX), size=6.4, row=5.0, head='Loads, allowances'); y -= 18
    y = s.table(460, y, [('Feeder', 18, 'l'), ('From', 19, 'l'), ('Cable', 27, 'l'), ('Length m', 20, 'r'), ('Normal kW', 24, 'r'), ('Carries A', 20, 'r'), ('Other side lost kW', 34, 'r')], [[f'HX {q}', f'MSG-{q}', f"{C_[f'HX {q}'].wire} 15 kV", f"{C_[f'HX {q}'].L:.0f}", f"{fl['normal'][f'HX {q}'].kw:,.0f}", f"{C_[f'HX {q}'].amp}", f"{fl[('B' if q == 'A' else 'A')+' lost'][f'HX {q}'].kw:,.0f}"] for q in 'AB'], size=6.4, row=5.2, head='13.8 kV feeders')
    s.table(460, y-18, [('What hangs here for the generator sets', 88, 'l'), ('In set', 28, 'l'), ('Runs', 98, 'l')], [('Oil pumps GOP-23, condenser water GCP-23, cold oil CCP-23', 'M', 'cold bays; three full sets out of four are counted'), ('Fan coils of the cells FCU-32, air of the reactor hall HAU-32', 'M', 'in the cells and in the reactor hall'), ('Trace heating NAH of a sodium loop that stands', 'M', 'one loop out of four at a time'), ('Sodium pumps SNP', 'E', 'not here: on the roof, fed from deck 6 aft, E-198B')] if len(EM.HEX) > 8 else [('Helpers of the sets: oil, water, fan coils, trace heating', 'M', 'counted as soon as they are in loads_M.csv'), ('Sodium pumps SNP', 'E', 'not here: on the roof, fed from deck 6 aft, E-198B')], size=6.4, row=5.2, head='Generator sets')
    s.t(695, 566, 'Legend', 10, w='bold', va='top'); y = legend(s, [('dot*', CA, 'High bay H2 on side A'), ('dot*', CB_, 'High bay H2 on side B'), ('(M', CA, 'Motor, side A blue, side B orange'), ('[E', CA, 'Equipment connection'), ('[T', CA, 'Transformer with its 480 V board'), ('dash', CA, '13.8 kV cable in a steel duct')], 558)
    s.notes(['#Supply', 'One feeder at 13.8 kV from each aft board, MSG-A and MSG-B, down the aft riser and through the reactor hall. TX-HX-A stands in the starboard hall, TX-HX-B in the port hall. Each makes 480Y/277 V for its side in both halls. A tie joins them; it is normally open.', '#One side lost', 'One fan is left in each hall. The standby pumps of the generator sets hang on the other side and take over.', '#Both sides lost', 'All four generator sets stand. The fuel cells feed the hall loads, the trace heating of the sodium and what one set needs on each side to start again.', '#Lighting', f"High bays at the roof, for a floor 46 m below. Basis: {B.TYPES['Machinery room']['lux']:.0f} lx in machinery rooms; here {EM.HB_['hot'][1]:.0f} and {EM.HB_['cold'][1]:.0f} without shadows. Lamps under the galleries and work lights at the machines are not laid out.", '#Heat of the generator sets', 'It no longer comes here. Sodium takes it from the cells in the reactor hall straight to the radiator: M-246, E-198B. Only their oil and cold water coolers stand in the cold bays.', '#Feed pumps of the main turbines', 'Assumed to be driven by steam from their own cycle, about 20 MW together. They are not an electrical load.'], y-3); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def hold_power(ax, P, H):
    """charging points, freight lift and the feeders of the vehicle hold"""
    big = {l.tag: l for l in model()['big']}; V = HL.VEH; mm = ax.mm; side = {}; i = 0
    for k, pts in VEH_BAYS.items():
        num, kw = EM.CHARGE[k]; assert num == len(pts), k
        for x, y in pts: sd = 'AB'[i % 2]; i += 1; P.add(tile(ax, t2((x, y)), 'E', COL[sd])); side.setdefault(k, []).append(sd)
        x, y = np.mean(pts, axis=0); P.put([[f"{num} {k}{'s' if num > 1 else ''}".replace('buggys', 'buggies'), f'{kw:.0f} kW each']], T2(H[0]), t2((x+7, y)), sizes=(2.2,), step=1.)
    x0, x1, y0, y1 = V['lift']; f = big['FL-29-1']; g = box(x0, y0, x1, y1); P.add(tile(ax, t2(((x0+x1)/2-4, (y0+y1)/2)), 'M', INK, shape='ci')); P.put([[f'FL-29-1  {f.kw:.0f} kW', ck(f), 'machine at the shaft head']], T2(g), sizes=(1.8,), step=.5)
    for q, (tg, x) in enumerate((('A', 1), ('B', -1))):
        pt = (x*62, V['y0']+3); P.add(tile(ax, t2(pt), 'F', COL[tg])); i = 1 if tg == 'A' else 2; a, b = big[f'VHL-29-{i}'], big[f'VEH-29-CH{i}']; P.put([[f'{a.tag}  {a.kw:.0f} kW  {ck(a)}', f'{b.tag}  {b.kw:.0f} kW  {ck(b)}']], T2(H[q]), t2((x*62, V['y0']+16)), sizes=(2.2,), c=COL[tg], step=1.)
    return ['#Vehicle hold', f"{sum(n for n, _ in EM.CHARGE.values())} charging points at the places where the vehicles stand, {sum(n*k for n, k in EM.CHARGE.values()):.0f} kW connected. The load manager LMV-29 lets {100*EM.CHARGE_DF:.0f} % run at once and sheds them in step 0: hours to charge on E-197.", f'The feeders (F) come from substations C through sleeves in the floor of deck 24, down between the roof trusses of deck 25 (S-130). The board in each hall and its sockets are not laid out: allowance of {EM.VEH_KW:.0f} kW for lights and sockets.']
# ---------------------------------------------------------------- power plans
_rt = {}
def routes_on(z):
    """the routes of this set on one deck, as written to routes/E.json: [(system, tag, width m, [level pieces])]"""
    if not _rt:
        for q in json.load(open(f'{K.HERE}/routes/E.json')):
            for a, b in zip(q['pts'], q['pts'][1:]):
                if math.dist(a[:2], b[:2]) > .02 and abs(a[2]-b[2]) < .02:
                    zd = max((k for k in DK if k <= a[2]+.01), default=None); zd = 0 if q['tag'].endswith('/spine') else zd
                    if zd is not None: _rt.setdefault(zd, []).append((q['sys'], q['tag'], q.get('w') or q['d'], a[:2], b[:2]))
    return _rt.get(z, [])
def tray_draw(ax, z, c, P):
    """ladders, busways, 13.8 kV ducts and conduits at their real places"""
    E = model()['tray'][z]; mm = ax.mm; out = {'A': [], 'B': []}; n = collections.Counter(); g = collections.defaultdict(list); far = c.buffer(2.)
    for (a, b), q in E.items():
        if c.contains(Point(np.add(a, b)/2)): [out[sd].append((EM.fill(q)[i], a, b)) for i, sd in enumerate('AB') if q[i] > 0]
    for sy, tg, w, a, b in routes_on(z):
        s_ = LineString([a, b])
        if not s_.intersects(far): continue
        kd = 'mv' if sy.startswith('13.8') else sy.split()[0]; sd = sy.split()[-1]; n[kd, 'spine' if tg.endswith('/spine') else 'x'] += 1; g[kd, sd].append(s_.buffer(max(w, .5*mm if kd != 'conduit' else 0)/2, cap_style=2) if kd != 'conduit' else s_)
    for (kd, sd), L_ in g.items():
        col = COL.get(sd, INK)
        if kd == 'conduit': [line(ax, [t2(p) for p in s_.coords], col, .13, 5.3) for s_ in L_]; continue
        u = unary_union(L_); t_ = T2(u)
        if kd == 'cable': draw(ax, t_, col, 'none', 0, 5, alpha=.75)
        elif kd == 'busway': draw(ax, t_, 'w', col, .25, 5.2)
        else: draw(ax, t_, col, INK, .25, 5.4)
        P.add(t_.buffer(.1*mm))
    out['bus'] = n['busway', 'x']; out['mv'] = n['mv', 'x']; out['con'] = n['conduit', 'x']; out['spine'] = n['mv', 'spine']; return out
def closets_draw(ax, z, c, P):
    """board closets in the corridor walls -> those without a place for the tag"""
    lost = []; mm = ax.mm; todo = []
    for q in model()['LC']:
        if q.z != z or not c.contains(Point(q.at[0])): continue
        m, t, i = (np.array(v, float) for v in q.at); w, d = EM.CLOSET[q.typ]; p = Polygon([m+t*w/2, m-t*w/2, m-t*w/2+i*d, m+t*w/2+i*d]); g = T2(p); draw(ax, g, '#efe3f5', CEQ, .25, 5.5); P.add(g); todo.append((q, g))
    for q, g in todo:
        r = room(q.room); al = ang(r.along if not r.shaped else L.frame(r)[0])
        P.put([[q.tag]], T2(r.fp), (g.centroid.x, g.centroid.y), (al, al-90 if al > 0 else al+90), (2.0, 1.8), c=CEQ, step=.4*mm) or lost.append((q.tag, (g.centroid.x, g.centroid.y)))
    return len(todo), lost
def boards():
    m_ = model(); b = collections.defaultdict(list)
    for t, p in m_['Q'].items(): p.get('loc') or b[p.room].append(t)
    for t, u in m_['S'].items(): b[u.room].insert(0, t)
    for g, u in m_['U'].items(): [b[u.rooms[x]].append(f'UPS-{g}-{x}') for x in 'AB']
    for k, rm in EM.EPU.items(): b[rm].append(f'EPU-{k}')
    for k, rm in EM.MSG.items(): b[rm].insert(0, f'MSG-{k}')
    for k, rm in EM.TSG.items(): b[rm].insert(0, f'TSG-{k}')
    return b
BIGT = ('MSG', 'TSG', 'USS', 'UPS', 'SSTG', 'EPU')
def _short(b):
    """boards of one room in few lines: HB-08-A + HB-08-B -> HB-08-A, B"""
    g = {}
    for t in b:
        q = t.split('-'); k = '-'.join(q[:-1]) if q[-1][0] in 'AB' and len(q) > 2 else t; g.setdefault(k, []).append(q[-1])
    return [k+('-'+', '.join(v) if not (len(v) == 1 and k.endswith(v[0])) else '') for k, v in g.items()]
def power(no, z, nm, c, pdf):
    m_ = model(); Q = m_['Q']; d = DK[z]; hold = z == int(HL.VEH['z0']); s, ax, sc, *H = hold_view(no, f'Power, deck {d.no}') if hold else deck_view(no, f'Power, deck {d.no}', z, nm, c, tags=False); P = base_place(ax, d, c); marks(ax, P, z, c); rs = rooms_on(z, c); mm = ax.mm; T = tray_draw(ax, z, c, P); ncl, clost = closets_draw(ax, z, c, P); sp_ = [q for r in rs if shared(r.id) for q in [fire_wall(ax, r.id)] if q]; nw = sum(not q.get('apart') for q in sp_); [P.add(T2(q['wall'])) for q in sp_ if not q.get('apart')]; drops = [(t2(q['half'][k].centroid.coords[0]), k) for q in sp_ if q.get('apart') for k in 'AB']; [P.add(tile(ax, p, 'F', COL[k], shape='sq')) for p, k in drops]; ns = ne = nmot = 0; miss = []; tagd = []; bd = boards()
    note = hold_power(ax, P, H[0]) if hold else []
    for r in rs:
        so = L.sockets(z, r.id); ns += len(so); [P.add(g) for g in wall_sym(ax, so, 'socket', INK, 1.25)]; poly = T2(r.fp); al = ang(r.along if not r.shaped else L.frame(r)[0]); ck_ = circuits_of(r.id); ls = loads_of(r.id); mot = [l for l in ls if l.kind == 'motor' and not (l.tag or '').startswith('LIFT')]; eq = [l for l in ls if l.kind in ('equip', 'rack')]; ne += len(eq); nmot += len(mot); lines = [r.id, *merge(ck_.get('socket', []))]
        lines += ['EQ '+x for x in merge(ck_.get('equip', []))]+['Racks '+x for x in merge(ck_.get('rack', []))]; mc = merge(ck_.get('motor', []))
        if len(mot) == 1: lines += [mot[0].tag, *mc] if len(mot[0].tag) < 16 else [f'M {x}' for x in mc]
        elif mot: lines += [f'{len(mot)} motors']+mc[:3]+([f'+{len(mc)-3} boards'] if len(mc) > 3 else [])
        b = sorted(bd.get(r.id, []), key=lambda t: (t.split('-')[0] not in BIGT, t)); poly_in = poly.buffer(-1.6*mm)
        for i, (tx, col) in enumerate(([('E', CEQ)] if eq else [])+([('M', INK)] if mot else [])):   # the connection point, away from the door
            if poly_in.is_empty: break
            o = np.array(r.c.coords[0]); u, f = map(np.array, L.frame(r)); f = f if np.dot(o-R.door_point(r), f) > 0 else -f; best = None
            for k in np.arange(0, 12, .4):
                v = t2(o+f*k+u*i*3.4*mm)
                if poly_in.contains(Point(v)) and P.free(box(v[0]-1.5*mm, v[1]-1.5*mm, v[0]+1.5*mm, v[1]+1.5*mm)): best = v
            if best is not None: P.add(tile(ax, best, tx, col, shape='ci' if tx == 'M' else 'sq'))
        if b: lines = [r.id, *_short(b)]+([] if len(b) > 4 else lines[1:])
        sh = [x for x in lines[1:] if '/' in x]; tagd.append((r.fp.area, r, [lines] if b else [lines, [r.id]+sh, *([[f'{r.id} {sh[0]}', ' '.join(sh[1:])]] if len(sh) > 1 else []), narrow([r.id]+sh)], al, t2(r.c.coords[0]), poly, bool(b)))
    for ar, r, alt, al, at, poly, b in sorted(tagd, key=lambda q: q[0]):
        if not P.put(alt, poly, at, (al, al-90 if al > 0 else al+90), (2.0, 1.8), c=CEQ if b else INK, step=max(.5*mm, math.sqrt(ar)/40)): miss.append((r, alt[0] if b else alt[1], at, CEQ if b else INK))
    cs = [q for q in L.corridor_sockets(z) if c.contains(Point(q[0]))]; [P.add(g) for g in wall_sym(ax, cs, 'socket', '#8a3b2a', 1.25)]; keep = outside(ax, s, d.hall.intersection(c)); lost = []
    if z in K.LOBBIES: n_ = EM.FACP_LOBBY[K.LOBBIES.index(z)]; v = t2(EM.FACP_AT); ax.add_patch(plt.Rectangle((v[0]-1.2*mm, v[1]-1.6*mm), 2.4*mm, 3.2*mm, fc='w', ec=CEQ, lw=.8, zorder=9)); [ax.text(v[0]+2.2*mm, v[1]+(1.4-2.6*k)*mm, m_, fontsize=5.6, color=CEQ, va='center', zorder=9) for k, m_ in enumerate((f'FACP-{n_:02d} fire alarm panel, change-over inside', f"supply A from {next(l.board for l in m_['loads'] if l.tag == f'FACP-{n_:02d}')}, supply B from {next(l.board for l in m_['loads'] if l.tag == f'FACP-{n_:02d}/2')}", 'each supply in a steel tube of its own'))]
    cut = []
    for r, l_, at, col in miss:
        w = [' '.join(l_[i:i+2]) for i in range(0, len(l_), 2)] if len(l_) > 3 else l_
        if P.out(w, at, c=col, keep=keep, far=170): continue
        if P.put([[r.id]], T2(r.fp), at, (0, 90), (1.8,), c=col, step=.3*mm): cut.append(f"{r.id}: {', '.join(l_[1:])}")      # only its number fits: the circuits go to the notes
        else: lost.append(r.id)
    lost += [t for t, at in clost if not P.out([t], at, c=CEQ, keep=keep, far=170)]
    if lost: print('NO PLACE FOR A TAG', no, lost)
    y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y -= 8; y = legend(s, [('socket', INK, f'Duplex socket 120 V 20 A, {0.60 if z == -60 else 0.40:.2f} above floor ({ns})'), ('socket', '#8a3b2a', f'Corridor socket for cleaning, one in 15 m ({len(cs)})'), ('[E', CEQ, f'Equipment connection, tag EQ + room ({ne} loads)'), ('(M', INK, f'Motors and mechanical equipment ({nmot} loads)'), *([('[F', CA, 'Feeders of side A, B come down from deck 36')] if drops else []), *([] if hold or z == -60 else [('band', CA, 'Cable ladder, side A, 75 deep'), ('band', CB_, 'Cable ladder, side B, 75 deep')]), *([('[E', CA, 'Charging point, blue on side A, orange on side B'), ('[F', CA, 'Feeders through the floor of deck 24')] if hold else []), *([('bus', CA, 'Busway, blue on side A, orange on side B')] if T['bus'] else []), *([('line', CA, 'Steel conduit to a room or closet, in the top layer')] if T['con'] else []), *([('panel', CEQ, f'Board closet in the corridor wall ({ncl})')] if ncl else []), *([('band', '#8e2a1e', 'New 2 h wall between side A and B, with its door')] if nw else []), *([('bus2', CA, '13.8 kV cable in a steel duct, colour of its side')] if T['mv'] else []), *([('dash', '#2b7bba', 'Pond of the garden above: no trays')] if z == -4 and box(*HL.GARDEN['pond']).intersects(c) else [])], y)
    wa = [max([q[0] for q in T[k]] or [0]) for k in 'AB']; over = sum(q[0] > 1. for k in 'AB' for q in T[k]); ids = {r.id for r in rs}; bx = sorted(t for t, p in Q.items() if p.room in ids and not p.get('loc')); tot = collections.Counter(); [tot.update(Q[t].dm) for t in bx if Q[t].kind == 'HB' and Q[t].parent.startswith('USS')]
    s.notes([*(['#Circuits that did not fit in the room', *cut] if cut else []), *note, *([] if hold else ['#Tag in each room']), *([] if hold else [f'Room, then board / circuit numbers of its sockets, then EQ for fixed equipment, then motors. Boards and machines that stand in a room are listed in purple. Lights: sheet E-{no[2:].replace(str(d.no+150), str(d.no+100))}.']), *([] if hold else ['Sockets in galleys, washrooms, laboratories, workshops and near water have 5 mA ground fault protection.', *(['#Busway and closets', 'Plug-in busways A and B run along the corridor. A tap box feeds each closet EC, and the closet feeds the rooms round it. Boards in it: HL 480 V, DL 208 V, CB and UB for classes 2 and 1. See E-505 and the panel schedules.'] if ncl and T['bus'] else ['#Closets', 'Closets EC hold small boards for the rooms round them. They are fed by cable from the deck switchboards. See E-505.'] if ncl else []), *(['#13.8 kV side B', 'In the spine it runs on the inner wall of the port cargo bays, 2.95 from the centre line, under the gallery, in a duct with a 2 h lining. Through the end walls 4.6 from it.'] if T['spine'] else []), *(['#Ways', 'No ladder on this deck. The feeders come from taps at riser C on deck 24, go along the corridor of deck 36 and down through its floor to the two places F, 20 m apart: each hole 0.20 x 0.10, 2 h fire stop, pressure tight. Final circuits run in steel conduit under the deck above.'] if z == -60 else ['#Cable ladders', f'In the power lane at 3.12 to 3.34. Fullest point: side A {100*wa[0]:.0f} %, side B {100*wa[1]:.0f} % of the cable area allowed (sheet E-501).'+(f' Too full on {over} pieces: see the open points on E-002.' if over else ''), 'Life safety cables run in the same lane behind a steel divider, in 2 h fire rated cable.'])]), '#Boards on this sheet', ', '.join(_short(bx)) if bx else 'None', *([f'Demand on the deck switchboards of this sheet: {sum(tot.values()):.0f} kW'] if tot else [])], y-3); s.save(pdf)
if __name__ == '__main__':
    import elec_general as EG
    K.load(); model(); flow = EG.flow; J = [(no, lighting, (no, z, nm, c)) for no, z, nm, c in deck_sheets('E', 100, True)]+[(no, power, (no, z, nm, c)) for no, z, nm, c in deck_sheets('E', 150, True)]+[('E-190', fab_sheet, ('E-190',)), ('E-191', cold_sheet, ('E-191',)), ('E-192', heat_sheet, ('E-192',))]+__import__('elec_prop_draw').jobs()+__import__('elec_jump_draw').jobs()+EG.jobs()+__import__('elec_balance_draw').jobs()
    if sys.argv[1:] == ['check']: print(EG.files(), 'runs'); EG.checks(); sys.exit()
    if not sys.argv[1:]: print(EG.files(), 'runs', flush=True)                                  # first: the plans show the routes of this run
    K.run('E', 'Electrical', J, procs=2)
    if not sys.argv[1:]: EG.checks()
