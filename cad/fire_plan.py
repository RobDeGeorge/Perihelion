"""Fire protection plans: suppression (F-1xx), detection and alarm (F-15x), pump rooms, garden, cargo hold and engine halls (F-2xx)."""
from plumb_draw import *
import plumb as PL, plumb_calc as PC, fire_calc as FC
from plumb import keys
X = None; RS = {}; Y_ = {}
HC = {'LH': '#e6f2e4', 'OH1': '#fbf0cc', 'OH2': '#f9d9ad', 'EH1': '#f3bfb3', 'AGENT': '#ddd6f2', 'MIST': '#cfeaf4'}
HN = {'LH': 'Light hazard', 'OH1': 'Ordinary hazard 1', 'OH2': 'Ordinary hazard 2', 'EH1': 'Extra hazard 1', 'AGENT': 'Clean agent, FK-5-1-12', 'MIST': 'Water mist'}
RED, MIST, AGC = '#c01818', '#a3218e', '#5b3fa8'
KIND = {'S': ('o', '#1b6ca8', 'Smoke detector'), 'H': ('s', '#c0392b', 'Heat detector, 57 degC and rate of rise'), 'IR': ('D', '#b8860b', 'Triple infrared flame detector'), 'AS': ('p', '#0b7285', 'Aspirating smoke unit'), 'ST': ('^', '#2f7d32', 'Strobe'), 'MS': ('P', '#c01818', 'Manual station'), 'RL': ('h', AGC, 'Agent release module'), 'AB': ('X', AGC, 'Agent abort switch'), 'MR': ('*', AGC, 'Agent manual release'), 'DS': ('8', '#0b7285', 'Duct smoke detector'), 'WF': ('<', '#1f6fd0', 'Flow switch'), 'TS': ('>', '#1f6fd0', 'Tamper switch'), 'CM': ('d', '#7a4a1e', 'Control module'), 'DH': ('v', '#555555', 'Door holder'), 'RR': ('v', '#7a0f0f', 'Door release relay, supervised'), 'RC': ('d', '#2f7d32', 'Refuge: door shut, in use'), 'VF': ('D', '#e07b18', 'Video and infrared flame detector'), 'BD': ('H', '#1b6ca8', 'Beam smoke detector')}
BK = lambda b: '' if b == 'fwd' else 'R'
FACP = lambda no, b: f"FACP-{ {1: 3, 14: 13, 15: 7, 22: 23, 25: 24, 29: 24, 30: 7, 38: 36}.get(no, no):02d}{BK(b)}"        # the panels stand where Electrical feeds them; the Bridge and the hangar hang on the next deck, the corridors without rooms on the nearest deck with a panel
def spr_tree(q):
    T = nx.DiGraph(); [T.add_edge(*k, length=math.dist(*k), spr=e['spr']) for k, e in Y_['dk'][q['z']]['E'].items() if 'spr' in e]; return T
REFILL = (-.99, 3.20)        # distance from the corridor axis and height over the floor: free above the other pipes of the wet lane
def refill_lines():
    """{edge: (P, Q)} the pipe that fills the aft tanks, along the wet lane of deck 23 and through the spine"""
    G = R.net(0); p = nx.shortest_path(G, G.graph['tap']['23EV01'], G.graph['tap']['23SV06'], weight='length'); T = nx.DiGraph(); [T.add_edge(a, b, length=math.dist(a, b)) for a, b in zip(p, p[1:])]; return lane_ends(T, REFILL[0], 'length')
def blocks(q, c): return [b for b in ('fwd', 'aft') if any(c.contains(RS[i].fp.centroid) and PC.blk(i) == b for i in q['rooms'])]
def stations(q):
    """tags of hose stations, extinguishers and monitors of a deck"""
    n = q['no']; return [(f'FH-{n:02d}-{k+1}', p) for k, p in enumerate(q['hose'])], [(f'FE-{n:02d}-{k+1}', p) for k, p in enumerate(q['ext'])]
def zvs(q): return q.get('zv', [])       # zone valves of a deck: tag, place p, zones a and b, DN
def head_text(q, i):
    m = q['rooms'][i]
    return f"{len(m['heads'])} heads" if 'heads' in m else f"{m['n']} x {m['bottle']} L" if 'kg' in m else f"{len(m['mist'])} nozzles"
def relief(r):
    """middle of the pressure relief flap in the corridor wall, beside the door"""
    p, n, t = entry(r); w = (r.door[1] if r.door else 1.)/2; return p-t*(w+.55)
def mist_tree(r, N):
    """mist pipes of a room: one pipe from the door along the room, a branch to every row of nozzles -> [(a, b)], square to the room"""
    p, n, t = entry(r); n = np.array(n, float)/math.hypot(*n); n = n if r.fp.buffer(.01).contains(Point(np.array(p)+n*.6)) else -n; t = np.array((-n[1], n[0])); p = np.array(p, float); g = LineString([p, p+n*3]).intersection(r.fp); p = p+n*(Point(p).distance(g)+.15); rows = collections.defaultdict(list); f = lambda a, b: tuple(p+t*a+n*b)
    for v in N: d = np.array(v[:2])-p; rows[round(float(d@n), 1)].append(float(d@t))
    return [(f(0, 0), f(0, max(rows)))]+[(f(min(0, *a), h), f(max(0, *a), h)) for h, a in rows.items()]
def mist_text(q):
    """pipe sizes in the room from the flow, 7 m/s at most; the main carries the nozzles open at once, a row all of its own"""
    i, m = next((i, m) for i, m in q['rooms'].items() if 'mist' in m); act = next(v['act'] for v in X['mist'] if v['room'] == i); T = mist_tree(RS[i], m['mist']); on = lambda g: sum(LineString(g).distance(Point(p[:2])) < .2 for p in m['mist'])
    dn = lambda k: next(d for d in (12, 15, 20, 25, 32, 40, 50) if 20*k/60000/(math.pi*(d/2000)**2) <= 7); return f"Pipe along the room DN {dn(act)} for {act} nozzles open at once, rows DN {dn(max(on(g) for g in T[1:]))} at most, zone valve ZM at the door."
def supp_plan(no, z, nm, c, pdf):
    d = DK[z]; q = X['dk'][d.no]; s, ax, sc = deck_view(no, f'Sprinklers and gas suppression, deck {d.no}', z, nm, c); pl = Placer(s, ax); k1 = min(1., 260/sc); B_ = blocks(q, c); nh = collections.Counter(); hz = set(); lost = 0
    for r in d.rooms:
        if c.contains(r.fp.centroid): h = q['rooms'][r.id]['haz']; hz.add(h); draw(ax, T2(r.fp), HC[h], 'none', 0, 1.2)
    d.no == 23 and nm.startswith('f') and PL.garden_on(ax, pl, sc); PL.pond_on(ax, pl, d.no); main = {}
    if d.no not in (1, 38):
        T = spr_tree(q); main = draw_mains(ax, pl, T, 'spr', 'spr', PL.lines_of(None, 'spr', Y_['dk'][z]['slot'], 250, ['spr']), c, sc, c=RED, lw=.55 if sc <= 250 else .45)
    if d.no == 38:
        for i, v in X['hc'].items(): a = q['rooms'][i]['start']; p = v['p']; line(ax, [t2(p), t2((p[0], a[1])), t2(a)], RED, .45, 6, (0, (5, 2)) if v['dry'] else '-'); ax.plot(*t2(p), marker='D', ms=4.6, c='#ffd23f', mec=RED, mew=.9, zorder=9.7); pl.mark(t2(p), 1.2); w = next(w for w in q['zv'] if w.get('hc') == i); pl.put(pl.around(t2(p), (3, 4.5, 6, 8, 11, 14, 18, 23)), w['tag'], 2.0, INK, lead=t2(p)) or print('NO ROOM FOR', no, w['tag'])
    if z == 0:
        for a, b in refill_lines().values(): g = LineString([a, b]).intersection(c); g.length > 0 and g.geom_type == 'LineString' and line(ax, [t2(v) for v in g.coords], '#7a0f0f', .5, 6.2, (0, (5, 3)))
    P = lambda L, mk, ms, col, z_=8, ec='w', ew=.25: L and ax.plot(*zip(*[t2(p[:2]) for p in L]), ls='none', marker=mk, ms=ms, c=col, mec=ec, mew=ew, zorder=z_)
    hs, fe = [[(t, p) for t, p in L if c.contains(Point(p))] for L in stations(q)]
    for t, p in hs: ax.plot(*t2(p), marker='s', ms=5, c=RED, mec=INK, mew=.5, zorder=9.5); pl.mark(t2(p), 1.2)
    for t, p in fe: ax.plot(*t2(p), marker='^', ms=4, c='#e07b18', mec=INK, mew=.4, zorder=9.5); pl.mark(t2(p), 1.0)
    L_ = {'h': [], 'm': [], 'a': []}
    for r in d.rooms:
        if not c.contains(r.fp.centroid): continue
        m = q['rooms'][r.id]
        if 'heads' in m:
            for a, b, n in m['pipes']: line(ax, [t2(a), t2(b)], RED, .10+.012*FC.pipe_dn(m['haz'], n)/10*k1*2, 6, **(dict(ls=(0, (5, 2.5))) if r.id in DRY_ else {}))
            st = nearest_on(main, m['start']) if main else None
            if st is not None: line(ax, [t2(st), t2(m['start'])], RED, .28, 6)
            L_['h'] += m['heads']; nh[m['haz']] += len(m['heads'])
        elif 'mist' in m:
            L_['m'] += m['mist']; st = nearest_on(main, entry(r)[0]) if main else None; nh['MIST'] += len(m['mist']); [line(ax, [t2(a), t2(b)], MIST, .35, 6) for a, b in mist_tree(r, m['mist'])]; e = entry(r)[0]; line(ax, [t2(e)], MIST, .35, 6); pl.put(pl.around(t2(e), (4, 6, 9, 12, 16)), f'ZM-{r.id}', 2.0, MIST, lead=t2(e))
        else:
            L_['a'] += m['nozzles']; nh['AGENT'] += m['n']; e = relief(r); t = entry(r)[2]; line(ax, [t2(e-t*.4), t2(e+t*.4)], AGC, .9, 8.4)
    hall = [p for p in q['hall'] if c.contains(Point(p))]
    for p in hall:
        st = nearest_on(main, p) if main else None
        if st is not None: line(ax, [t2(st), t2(p)], RED, .13, 6)
    P(L_['h'], 'o', 3.0*k1+.5, RED); P(hall, 'o', 3.0*k1+.5, '#f0716a'); P(L_['m'], 'o', 3.0*k1+.4, MIST); P(L_['a'], 'D', 4.4, AGC)
    __import__('fire_late').draw(s, ax, pl, d.no, t2, None)
    PL.bulk_lines(ax, d.no, c, .5); V_ = [v for v in zvs(q)+(zvs(X['dk'][38]) if d.no == 36 else []) if c.contains(Point(v['p'])) and d.no != 38]; D_ = [(v['tag'], tuple(entry(RS[i])[0])) for i, v in q['zr'].items() if c.contains(RS[i].fp.centroid)]
    for b in B_:
        if q['src'][b] and RS[q['src'][b]].deck.z == z: draw(ax, T2(RS[q['src'][b]].fp), 'none', '#c0392b', .6, 8)
    for t, p, mk in [(v['tag'], v['p'], 1) for v in V_]+[(t, p, 0) for t, p in D_]: ax.plot(*t2(p), marker='D', ms=4.6 if mk else 3.4, c='#ffd23f' if mk else 'w', mec=RED, mew=.9, zorder=9.7); pl.mark(t2(p), 1.2)
    for t, p, mk in [(v['tag'], v['p'], 1) for v in V_]+[(t, p, 0) for t, p in D_]: pl.put(pl.around(t2(p), (3, 4.5, 6, 8, 11, 14, 18, 23, 28, 34)), t, 2.0 if mk else 1.8, INK, lead=t2(p)) or print('NO ROOM FOR', no, t)
    for t, p in hs: pl.put(pl.around(t2(p), (2.6, 4, 6, 9, 12, 16)), t, 1.8, RED, lead=t2(p)) or print('NO ROOM FOR', no, t)
    for t, p in fe: pl.put(pl.around(t2(p), (2.4, 4, 6, 9, 12, 16, 20)), t, 1.8, '#a4540a', lead=t2(p)) or print('NO ROOM FOR', no, t)
    for r in d.rooms:
        if c.contains(r.fp.centroid) and q['rooms'][r.id]['haz'] == 'AGENT': m = q['rooms'][r.id]; g = t2(r.c.coords[0]); lost += not pl.put(pl.around(g, (3.5, 5, 7, 10, 14, 18, 23, 28)), f"AG-{r.id}", 1.8, AGC, lead=g)
    lost and print('NO ROOM FOR AGENT TAGS', no, lost)
    if main: size_tags(ax, pl, T, ('spr',), ('SP',), c, sc, c=RED, least=14)
    H = [w for w in X['hyd'] if w['deck'] == d.no and w['block'] in B_ and w['haz'] != 'Garden']; W = max(H, key=lambda w: w['pump']) if H else None; ag = [q['rooms'][r.id] for r in d.rooms if c.contains(r.fp.centroid) and q['rooms'][r.id]['haz'] == 'AGENT']; it = [f'#Deck {d.no}', f"{sum(v for k, v in nh.items() if k in FC.HZ)} sprinklers in rooms, {len(hall)} in corridors"]
    if d.no == 38: it.append('7 zones: two bays from 36HV01, two corridors and three rooms from the main of deck 36. Types and valves: F-607')
    elif any(b in q['zones'] for b in B_) and d.no != 1: it.append(' and '.join(f"{q['zone_area'][b]:,.0f} m² in {q['zones'][b]} zone{'s' if q['zones'][b] > 1 else ''}, fed from {q['src'][b]}" for b in B_)+(f'. One zone may have {FC.SYS_MAX["LH"]:,} m². Valves ZV on the limits stay open and shut only for a broken pipe: '+(f'F-{379+d.no}, ' if d.no in (23, 24) else '')+'F-607' if any(q['zones'][b] > 1 for b in B_) else ''))
    if W: it.append(f"Hardest area: {HN[W['haz']]}, {W['n']} heads in {', '.join(list(W['rooms'])[:3])}: {W['Q']:.0f} L/min and {W['P']:.1f} bar at the deck valve. F-301")
    if ag: it += ['#Gas rooms', f"{len(ag)} rooms, {sum(m['kg'] for m in ag):,.0f} kg of FK-5-1-12 in {sum(m['n'] for m in ag)} cylinders. Schedule F-603"]
    if nh['MIST']: it += ['#Water mist', f"{nh['MIST']} nozzles, 20 L/min each at 100 bar: F-604"]
    if d.no == 1: it.append(mist_text(q)+' The mist pipe rises from deck 3. Deck 2 has no plan and no shaft: open point')
    if d.no == 24: it.append('Under the garden pond the ceiling is 2.60 and there is no void. The main goes round it. The branches step down at its edge and hang under the ceiling, heads at 2.45')
    if d.no == 38: it += __import__('fire_dry').notes()
    if d.no == 23: it += ['#Halls', 'Garden F-203, cargo hold F-204, engine halls F-205, vehicle hold F-206, fabrication hall F-207, stores F-209, F-210']
    q['walk'].get('ext') and it.extend(['#Walking distance', f"To an extinguisher {q['walk']['ext']:.0f} m (limit 23). Hose station: 30 m of hose and 9 m of jet reach every point, worst {q['walk']['hose']:.0f} m"])
    it += ['#Pipes', 'Mains in the wet lane at 2.86 to 3.06 above the floor, branches at 3.60 to 3.695 under the slab; under a deep beam (DB5, DB6) they dip to 3.42 to 3.52. Sizes in rooms: table on F-501. Heads sit in the ceiling, at least 0.10 m from a wall and 1.8 m apart']
    y = s.notes(it, size=8); K_ = [(HC[h], '#9aa4ac', None, f"{HN[h]}{f', {FC.HZ[h].density} L/min m² over {FC.HZ[h].area:.0f} m²' if h in FC.HZ else ''}") for h in HC if h in hz]+([('line', RED, '-', 'SP  Sprinkler main and branches')] if main or nh else [])+([('line', RED, (0, (5, 2.5)), 'Dry pipe, fills at a fire')] if d.no == 38 else [])+([('line', '#7a0f0f', (0, (5, 3)), 'Refill DN 150 of the reactor housing')] if z == 0 else [])
    y = keys(s, K_, y-3); y = marks(s, ([('o', RED, 'Sprinkler in a room')] if L_['h'] else [])+([('o', '#f0716a', 'Sprinkler in the corridor')] if hall else [])+([('o', MIST, 'Water mist nozzle; line: mist pipe')] if L_['m'] else [])+([('D', AGC, 'Gas nozzle; bar at the wall: relief flap')] if L_['a'] else [])+([('s', RED, 'FH  Hose station 38 mm')] if hs else [])+([('^', '#e07b18', 'FE  Extinguisher, F-606')] if fe else [])+([('D', '#ffd23f', 'ZV  Zone valve, F-607')] if V_ or d.no == 38 else [])+([('D', 'w', 'ZR  Valve at a door in a bulkhead')] if D_ else []), y); finish(s, pdf)
def marks(s, L, y, st=5.6):
    st = min(st, (y-203)/max(1, len(L)))
    if st < 3.4: print('LEGEND TOO LONG', s.no)
    for k, c, m in L: s.p.plot([699.5], [y-1.8], ls='none', marker=k, ms=5.5, c=c, mec=INK, mew=.4); s.t(708, y-1.8, m, min(8, st*1.5), va='center'); y -= st
    return y
def det_plan(no, z, nm, c, pdf):
    d = DK[z]; q = X['dk'][d.no]; s, ax, sc = deck_view(no, f'Fire detection and alarm, deck {d.no}', z, nm, c); pl = Placer(s, ax); D = [r for r in q['dev'] if (c.contains(Point(r['x'], r['y'])))]; n = collections.Counter(r['kind'] for r in D); k1 = min(1., 300/sc)
    d.no == 23 and nm.startswith('f') and PL.garden_on(ax, pl, sc)
    for k in n: ax.plot(*zip(*[t2((r['x'], r['y'])) for r in D if r['kind'] == k]), ls='none', marker=KIND[k][0], ms=4.6*k1+.3, c=KIND[k][1], mec='w', mew=.3, zorder=8)
    for r in D: pl.mark(t2((r['x'], r['y'])), .8*k1+.1)
    for t, w, b in [(FACP(d.no, b), X['panel'][d.no, b], b) for b in blocks(q, c) if (d.no, b) in X['panel']]:
        rm = RS.get(panel_room(t))
        if rm is not None and rm.deck.z == z: g = t2(rm.c.coords[0]); ax.plot(*g, marker='s', ms=8, c='#7a0f0f', mec=INK, mew=.6, zorder=9); pl.put(pl.around(g, (9.5, 12, 15, 18, 24, 32, 42, 54)), t, 2.2, '#7a0f0f', lead=g) or print('NO ROOM FOR', no, t)
    left = 0
    for r in sorted(D, key=lambda r: r['kind'] not in ('MS', 'WF', 'CM', 'VF')): p = t2((r['x'], r['y'])); left += not pl.put(pl.around(p, (1.9, 2.5, 3.4, 4.6) if sc <= 300 else (1.7, 2.4, 3.2), 8), '-'.join(r['tag'].split('-')[2:]).lstrip(), 1.8, KIND[r['kind']][1])
    B_ = blocks(q, c); P_ = [X['panel'][d.no, b] for b in B_ if (d.no, b) in X['panel']]
    it = [f'#Deck {d.no}', *[f"{FACP(d.no, b)} in {panel_room(FACP(d.no, b))}: {X['panel'][d.no, b]['n']} addresses on {X['panel'][d.no, b]['loops']} loop{'s' if X['panel'][d.no, b]['loops'] > 1 else ''}" for b in B_ if (d.no, b) in X['panel']], f"Number at a device: loop and address. Full address FA-{d.no:02d}{BK(B_[0]) if B_ else ''}-loop-number, F-605"]
    left and it.append(f'{left} numbers do not fit at this scale; F-605 lists them by room')
    it += ['#Spacing', 'Smoke detectors 9.1 m apart, heat detectors 6.1 m; no point of a ceiling further than 0.7 of that']; q['walk'].get('pull') and it.append(f"Manual station at every stair and at most 61 m away; worst {q['walk']['pull']:.0f} m")
    it += ['#Alarm', 'Strobes by room size, 15 to 185 cd; cabins 110 cd and a low tone of 520 Hz at the bed. The voice message comes from the speakers of set T, F-701']; n['RL'] and it.append('Gas rooms: two detectors must agree before gas is released, F-502'); it += ['#What happens', 'Cause and effect: F-702. One deck block is one smoke zone, as on M-707']
    y = s.notes(it, size=8); marks(s, [(KIND[k][0], KIND[k][1], f'{KIND[k][2]}, {n[k]}') for k in KIND if n[k]]+([('s', '#7a0f0f', 'Fire alarm panel')] if P_ else []), y-3); finish(s, pdf)
PR = {}; DRY_ = ('38HS01', '38HP01', '38HC02')          # rooms open to space with the hangar doors
def panel_room(t):
    if not PR:
        for (n, b), v in X['panel'].items():
            if FACP(n, b) == f'FACP-{n:02d}{BK(b)}': PR[FACP(n, b)] = v['room']
    return PR.get(t, '')
# ------------------------------------------------------------------ rooms
def aft_tie(rv, g, k, c):
    import plumb_route as RT
    x, y1, y2, h = RT.ATIE; y = (y1, y2)[k-1]; far = rv.r.fp.bounds[1 if k == 1 else 3]+(-.5 if k == 1 else .5); f = lambda a, b: rv.t(Point(a, b)).coords[0]; line(rv.ax, [f(g[2], y), f(x, y)], c, .8, 6); rv.ax.plot(*zip(f(x, y), f(x, far)), c=c, lw=1.6, ls=(0, (4, 2)), zorder=6); rv.ax.plot(*f(x, y), marker='o', ms=5, c='w', mec=c, mew=1.2, zorder=8); p = f(x+1.35, y+(.3 if k == 1 else -.3)); label(rv.ax, *p, f'DN {RT.FTIE} through the floor,\nunder deck 3 to FT-03-{3-k}', 1.8, c, z=9)
def fit_room(s, i, x, y, w, h, sc, tanks=False, pipes=()):
    r = RS[i]; rv = RoomView(s, r, x, y, w, h, sc, furn=False); T_ = X['fit'][i]
    if tanks:
        for k, g in enumerate(PC.tank_plan(i)): draw(rv.ax, rv.t(g), '#dcebf7', INK, .35, 5); c = rv.t(g).centroid; label(rv.ax, c.x, c.y, f'T-{i[:2]}-{i[-2:]}{"ABCD"[k]}\n{PC.TANK_V:.1f} m³', 2.1, z=9)
    for t, (g, hh) in T_.items(): q = rv.t(g); draw(rv.ax, q, '#dcebf7' if t.startswith('FT') else '#f6e1de', INK, .35, 5); b = q.minimum_rotated_rectangle.exterior.coords; e = max(zip(b, b[1:]), key=lambda e: math.dist(*e)); label(rv.ax, q.centroid.x, q.centroid.y, t, 1.9, z=9, rotation=text_angle(*e))
    B_ = {t: rv.t(g).bounds for t, (g, hh) in T_.items()}; mid = lambda b: ((b[0]+b[2])/2, (b[1]+b[3])/2); SU, DI = '#1f6fd0', RED; end = rv.t(r.fp).bounds
    if i == '12TC03':
        import plumb_route as RT
        C_ = [rv.t(g).bounds for g in PC.tank_plan(i)]; hy = sum(mid(c)[1] for c in C_)/len(C_); f1, f2, mp, jp = B_['FP-12-1'], B_['FP-12-2'], B_['MP-12-1'], B_['JP-12-1']; xs = f1[0]+.5; line(rv.ax, [(mp[2], hy), (f2[0], hy)], SU, .8, 4); fb = min(jp[1], B_['FC-12-1'][1]); LV = '#0b7285'
        for c in C_: line(rv.ax, [(mid(c)[0], c[1] if mid(c)[1] > hy else c[3]), (mid(c)[0], hy)], SU, .6, 4)
        line(rv.ax, [(xs, hy), (xs, f1[1])], SU, .8, 4); yd = mid(f1)[1]; line(rv.ax, [(f1[2], yd), (end[2]+.6, yd)], DI, .8, 4); line(rv.ax, [(mid(f2)[0], f2[3]), (mid(f2)[0], yd)], DI, .8, 4); label(rv.ax, xs, hy, 'suction header DN 250', 1.8, z=9); label(rv.ax, f2[0]-.9, yd+.18, 'DN 200 to 12TV01', 1.8, DI, z=9)
        jx = mid(jp)[0]; line(rv.ax, [(jx-.12, jp[1]), (jx-.12, fb-.34), (f1[0]-.34, fb-.34), (f1[0]-.34, hy)], SU, .5, 6); line(rv.ax, [(jx+.12, jp[1]), (jx+.12, fb-.14), (f1[0]-.14, fb-.14), (f1[0]-.14, f1[1]-.16), (f1[2]+.25, f1[1]-.16), (f1[2]+.25, yd)], DI, .5, 6); label(rv.ax, f1[2]-.55, f1[1]-.16, 'JP DN 25', 1.8, DI, z=9)
        line(rv.ax, [(mid(mp)[0], mp[3]), (mid(mp)[0], fb-.56), (f1[0]-.54, fb-.56), (f1[0]-.54, f1[1]-.40), (end[2]+.6, f1[1]-.40)], MIST, .5, 6); label(rv.ax, end[2]-1.9, f1[1]-.40, 'mist DN 40, 110 bar', 1.8, MIST, z=9); room = rv.t(r.fp).buffer(.6)
        for t, dn, P_ in [(t, dn, L) for t, dn, L in RT.FTANK if L[-1][2] == 12 and r.fp.buffer(1).contains(Point(L[-1][:2]))]+[(t, X['sup']['fil']['dn'][n], b) for t, n, a, b in RT.FLONG]:
            g = rv.t(LineString([p[:2] for p in P_ if p[2] == 12])).intersection(room); tie = t.startswith('Tie'); [line(rv.ax, list(q.coords), SU if tie else LV, .8, 4 if tie else 6.5) for q in getattr(g, 'geoms', [g]) if q.length > .05]
            if tie: label(rv.ax, end[0]+.55, rv.t(Point(P_[0][:2])).y, 'DN 200\nto 12TC04', 1.8, SU, z=9)
            else: e = rv.t(Point(P_[-1][:2])); rv.ax.plot(e.x, e.y, marker='o', ms=5, c='w', mec=LV, mew=1.2, zorder=8); q = rv.t(Point(P_[0][:2])); label(rv.ax, q.x+.62 if t != 'LV-12-1' else e.x-1.75, q.y-.02, f'{t}, DN {dn}', 1.8, LV, z=9)
    if i == '03RC03':
        t, f1, f2, jp = B_['FT-03-1'], B_['FP-03-1'], B_['FP-03-2'], B_['JP-03-1']; yh = f1[1]-.45; line(rv.ax, [(t[2], yh), (f2[0], yh)], SU, .8, 4); line(rv.ax, [(f1[0]+.5, yh), (f1[0]+.5, f1[1])], SU, .8, 4); xd = f1[2]-.4; line(rv.ax, [(xd, f1[1]), (xd, end[1]-.6)], DI, .8, 4); line(rv.ax, [(f2[0], f2[1]+.35), (xd, f2[1]+.35)], DI, .8, 4); label(rv.ax, xd, end[1]+2.2, 'DN 150 to the wet lane and 03RV04', 1.8, DI, z=9); aft_tie(rv, X['fit'][i]['FT-03-1'][0].bounds, 1, SU)
        jy = mid(jp)[1]; line(rv.ax, [(jp[0], jy+.12), (xd+.45, jy+.12), (xd+.45, yh)], SU, .5, 4); line(rv.ax, [(jp[0], jy-.12), (xd, jy-.12)], DI, .5, 4); label(rv.ax, xd+.95, jy+.34, 'JP DN 25', 1.8, z=9); xf = t[2]-1.6; yf = t[1]+.9; line(rv.ax, [(xf, end[1]-.6), (xf, t[1]-1.5)], '#7a0f0f', .8, 6)
        for k, dx in enumerate((-.45, .45)): line(rv.ax, [(xf, t[1]-1.5), (xf+dx, t[1]-1.5), (xf+dx, yf)], '#7a0f0f', .8, 6); s.p; rv.ax.plot(xf+dx, t[1]-.75, marker='D', ms=6, c='#ffd23f', mec='#7a0f0f', mew=1, zorder=8); label(rv.ax, xf+dx+(-.75 if k == 0 else .75), t[1]-.75, 'FV-03A\nmotor' if k == 0 else 'FV-03B\nfloat', 1.8, '#7a0f0f', z=9)
        label(rv.ax, xf, end[1]+1.5, f'refill DN {FC.SPINE_DN} from the spine', 1.8, '#7a0f0f', z=9)
    if i == '03RC09': t = B_['FT-03-2']; aft_tie(rv, X['fit'][i]['FT-03-2'][0].bounds, 2, SU)
    s.p.add_patch(plt.Rectangle((x, y), w, h, fc='none', ec='#b8c2ca', lw=.5, zorder=0)); return rv
def pump_diagram(s, x, y, t, S):
    """piping of one pump set; lower left corner x, y; 280 x 110 mm"""
    SU, DI = '#1f6fd0', RED; L = lambda p, c, w=1.5: s.p.plot(*zip(*p), c=c, lw=w, zorder=2, solid_joinstyle='miter'); s.t(x, y+116, 'Piping of the pumps, no scale', 10, w='bold'); flow_box(s, x, y+40, 34, 40, 'Fire tanks', '', '#dcebf7'); L([(x+34, y+50), (x+52, y+50)], SU); L([(x+52, y+18), (x+52, y+84)], SU); L([(x+222, y+18), (x+222, y+104), (x+17, y+104), (x+17, y+80)], DI, 1.1) if False else None; xh = x+214; L([(xh, y+18), (xh, y+84)], DI); L([(xh, y+62), (x+262, y+62)], DI, 2.2); s.t(xh+3, y+65, 'to the riser', 7)
    for k, yy, nm in ((0, y+84, f"{t}-1"), (1, y+50, f"{t}-2"), (2, y+18, 'JP'+t[2:]+'-1')):
        L([(x+52, yy), (x+92, yy)], SU); L([(x+92, yy), (xh, yy)], DI); symbol(s, 'valve', x+62, yy, 2.4, SU); symbol(s, 'pump', x+94, yy, 5 if k < 2 else 3.4, INK); symbol(s, 'check', x+126, yy, 2.4, DI); symbol(s, 'valve', x+142, yy, 2.4, DI); s.t(x+94, yy+(7 if k < 2 else 5.5), nm, 7.4, w='bold', ha='center'); s.t(x+100, yy-7.5, f"{S['rated']:,} L/min, {S['p']:.1f} bar" if k < 2 else f"40 L/min, {S['churn']:.1f} bar", 6.6)
        if k < 2: s.p.plot([x+112, x+112], [yy, yy+5], c=DI, lw=1); s.p.add_patch(plt.Circle((x+112, yy+7), 2, fc='w', ec=DI, lw=.9, zorder=5)); s.t(x+112, yy+7, 'P', 5.6, ha='center', va='center', zorder=6)
    L([(x+180, y+84), (x+180, y+104), (x+17, y+104), (x+17, y+80)], DI, 1.1); symbol(s, 'valve', x+160, y+104, 2.2, DI); symbol(s, 'meter', x+130, y+104, 2.6, DI); s.t(x+118, y+107.5, 'test line DN 150 back to the tank, flow meter', 6.8); s.t(x+58, y+44, 'stop valve, locked open', 6.4) if False else None
    s.t(x, y+6, 'Left of each pump: stop valve with position switch. Right: pressure gauge, check valve, stop valve. Relief valve DN 20 on each casing. The jockey pump has no test line.', 6.8, va='top')
NAMES_F = {'FP': 'Fire pump, electric, end suction', 'JP': 'Jockey pump', 'MP': 'Water mist pump set, 2 pumps', 'FC': 'Fire pump controller with transfer switch', 'FT': 'Fire water tank'}
def fit_rows(rooms): return [(t, NAMES_F[t[:2]], i, ' x '.join(f'{v:.2f}' for v in sorted((math.dist(*e) for e in zip(*(lambda c: (c, c[1:]))(list(g.minimum_rotated_rectangle.exterior.coords)))), reverse=True)[::2][:2])+f' x {h:.2f}') for i in rooms for t, (g, h) in X["fit"][i].items()]
def pump_room(no, ids, side, sub, notes, pdf):
    S = X['sup'][side]; s = Sheet(no, 'Fire pump room: '+sub, 50, sub, where=[(RS[i].deck.z, RS[i].fp) for i in ids]); V = PL.pack_views(ids, 50)
    for i, x, y, w, h in V: rv = fit_room(s, i, x, y, w, h, 50, i == '12TC03')
    lo = min(v[2] for v in V); s.table(34, lo-14, [('Tag', 22, 'l'), ('What', 70, 'l'), ('Room', 18, 'c'), ('Size m', 40, 'l')], fit_rows(ids), 7, row=5.4)
    rows = [('Rated flow of one pump', f"{S['rated']:,} L/min"), ('Rated pressure', f"{S['p']:.1f} bar"), ('No flow', f"{S['churn']:.1f} bar"), ('Largest demand with hoses', f"{S['Q']:,.0f} L/min"), ('Power at the shaft / motor', f"{S['abs']:.0f} / {S['kw']} kW"), ('Largest volume needed', f"{S['vol']:.0f} m³"), ('Pumps', 'one runs, one stands by')]
    if side == 'aft': rows += [('Two tanks hold', f"{S['Va']:.0f} m³"), ('Refill through the spine', f"{S['refill']:,.0f} L/min, DN {FC.SPINE_DN}"), ('Pressure needed / there', f"{S['refill_p']:.1f} / {S['refill_have']:.1f} bar")]
    else: rows += [('Seven tank rooms hold', f"{X['sup']['V']:.0f} m³"), ('Mist pump', f"{X['mp']['Q']:.0f} L/min, {X['mp']['p']:.0f} bar, {X['mp']['kw']} kW")]
    s.table(200, lo-14, [('Pumps '+S['tag'], 70, 'l'), ('', 62, 'l')], rows, 7, row=5.4)
    pump_diagram(s, *((372, 300) if side == 'fwd' else (372, 60)), S['tag'], S); y = s.notes(notes, size=8.2); keys(s, [('line', '#1f6fd0', '-', 'Suction'), ('line', RED, '-', 'Pressure'), *([('line', '#0b7285', '-', 'From decks 10 and 11, over the tanks'), ('line', MIST, '-', 'Water mist')] if side == 'fwd' else [('line', '#7a0f0f', '-', 'Refill, over the tank')]), ('#f6e1de', INK, None, 'Fire protection equipment, real size'), ('#dcebf7', INK, None, 'Tank')], y-3); s.bar(40, 22, 50); finish(s, pdf)
# ------------------------------------------------------------------ halls
def garden_sheet(pdf):
    import arch_garden as AG; G_ = X['garden']; w = G_['w']; s = Sheet('F-203', 'Garden: fire protection', 200, 'Deck 23, garden hall, 28 m high', where=(0, AG.ROOM)); x0, y0, x1, y1 = PC.GARDEN['box']; ax = s.view(40, 80, 330, 490, y0-3, -x1-2, 200, z=0); AG.draw_garden(ax, box(-50, 200, 50, 270)); draw(ax, T2(DK[0].hall.intersection(box(-9, y0, 9, y1+1))), HALLC, 'none', 0, 2.6); pl = Placer(s, ax)
    M = G_['mon']; m0 = M[1]; draw(ax, T2(Point(m0).buffer(FC.MON['reach'], quad_segs=48).intersection(AG.ROOM).difference(unary_union(AG.TOW))), RED, 'none', 0, 2.2, alpha=.07); draw(ax, T2(Point(m0).buffer(FC.MON['reach'], quad_segs=48).intersection(AG.ROOM)), 'none', RED, .25, 5, ls=(0, (6, 3)))
    L = G_['L']; line(ax, [t2((-14, y0+.3)), t2((-14, y0-1.6)), t2((14, y0-1.6)), t2((14, y0+.3))], RED, .55, 6)
    for sg in (1, -1): line(ax, [t2((sg*47-sg*.35, y0+.3)), t2((sg*47-sg*.35, y1-.3)), t2((sg*14, y1-.3))], RED, .55, 6); line(ax, [t2((sg*47-sg*.35, y0+.3)), t2((sg*14, y0+.3))], RED, .55, 6)
    for y, h in G_['beams'][::2]: line(ax, [t2((x0+.4, y)), t2((x1-.4, y))], '#1b6ca8', .25, 5.2, (0, (2, 2)))
    for k, p in enumerate(M): ax.plot(*t2(p), marker='o', ms=8, c=RED, mec=INK, mew=.6, zorder=9); pl.mark(t2(p), 1.6)
    for p in G_['cams']: ax.plot(*t2(p), marker='D', ms=5.5, c='#e07b18', mec=INK, mew=.5, zorder=9); pl.mark(t2(p), 1.2)
    for k, p in enumerate(M): pl.put(pl.around(t2(p), (4, 6, 8, 11, 15)), f'FM-23-{k+1}', 2.1, RED, lead=t2(p)) or print('NO ROOM FOR FM', k+1)
    for k, (y, h) in enumerate(G_['beams'][::2]): pl.put([t2((v, y)) for v in (-24, -18, 24, 34, 18)], f'beams at {G_["beams"][2*k][1]:.0f} and {G_["beams"][2*k+1][1]:.0f} m', 1.9, '#1b6ca8', rot=90 if False else 0)
    # section
    a = s.view(390, 300, 285, 95, -71.25, -9, 500, kind='section'); draw(a, box(-47, 0, 47, 28), '#f6f8f3', INK, .5, 1); draw(a, Polygon([(-47, 0), (-47, .5), (-9, .5), (-6, 4.4), (6, 4.4), (9, .5), (20.5, .2), (20.5, 0)]), '#cfdcb8', '#8fae72', .3, 2); draw(a, box(38.7, 0, 47, .5), '#cfdcb8', '#8fae72', .3, 2); draw(a, box(20.5, -1.25, 38.7, -.06), '#9cc7e8', '#3d86ad', .3, 2); draw(a, box(-5, 0, 5, 3.4), HALLC, INK, .3, 3)
    for sg in (1, -1): a.plot(sg*46.4, 8, marker='o', ms=8, c=RED, mec=INK, zorder=9); u = np.linspace(0, 44, 40); a.plot(sg*(46.4-u), 8+u*.42-(u**2)*.0137, c=RED, lw=1, ls=(0, (6, 3)), zorder=6); a.plot(sg*46.5, 10, marker='D', ms=5, c='#e07b18', mec=INK, zorder=9)
    [a.plot([-46.6, 46.6], [h, h], c='#1b6ca8', lw=.7, ls=(0, (2, 2)), zorder=5) for h in (14, 26)]; label(a, 0, 14, 'beam detectors, 14 m', 1.9, '#1b6ca8'); label(a, 0, 26, 'beam detectors, 26 m', 1.9, '#1b6ca8'); label(a, -28, 5, 'monitor 8 m above the ground,\njet 50 m', 1.9, RED); dim(a, (49, -1.5+1.5), (49, 28), -3, txt='28.00'); dim(a, (-47, -3), (47, -3), -2, txt='94.00'); s.t(390, 398, 'Section across the hall, looking forward, 1:500', 10, w='bold')
    rows = [('Monitors', f"{len(M)}, two work at once"), ('One monitor', f"{FC.MON['q']:.0f} L/min at {FC.MON['p']:.0f} bar, jet {FC.MON['reach']:.0f} m"), ('Every point of the ground is reached by', f"{G_['least']} or more"), ('Flow with hoses', f"{G_['Q']:.0f} + {w['hose']} L/min"), ('Time', f"{w['mins']} min"), ('Water', f"{G_['vol']:.0f} m³"), ('Pressure at the deck valve', f"{G_['p']:.1f} bar"), ('Water on one half of the garden', f"{G_['depth']:.0f} mm"), ('Drain pump GP-23-2 empties it in', f"{G_['vol']/Y_['pumps']['GP-23-2']['Q']/3.6:.0f} h (P-215)")]; y = s.table(390, 556, [('Garden', 90, 'l'), ('', 80, 'l')], rows, 7.4, row=5.8, head='Design figures'); y = 280
    for m in ('Why not sprinklers', 'Hot gas from a fire on the ground cools before it reaches heads 28 m up, and rows of heads at that height wet the crowns, not the fire. NFPA 13 has no design for storage or plants under a ceiling this high.', 'What is built', 'Monitors stand on the side and end walls, above the plants, behind a guard. Video and infrared detectors find the fire and give its place; the two nearest monitors turn to it and open. The fire crew can take over from the panel at the tunnel door or from the Bridge.', 'Beam smoke detectors at two heights give the first warning, because smoke may form a layer at half height before it reaches the ceiling.', 'The glasshouse and the rooms under the ridge have normal sprinklers.', 'After the fire', 'The ground slopes to the pond. The water stays inside the hall: thresholds of 100 mm at the doors.'):
        h = len(m) < 24
        for l in textwrap.wrap(m, 112): s.t(390, y, l, 9.5 if h else 8, w='bold' if h else 'normal', va='top'); y -= 5.8 if h else 4.6
        y -= 1.8
    y = s.notes(['#Open points', 'Monitors of this size need a flow test with the real trees', f"{G_['depth']:.0f} mm of water on one half of the soil weigh {G_['depth']*.0098:.1f} kPa: to Structure", 'A strip above the planted roof of the corridor, 11 m wide, is reached from the ends only', '#Limits', 'Listed fire detectors look through 60 m at most without leaves in the way; eight stand so that every place is seen from two sides'], size=8.2); keys(s, [('line', RED, '-', 'SP  Main DN 150 at the wall, 8 m up'), ('line', RED, (0, (6, 3)), 'Reach of one monitor, FM-23-2'), ('line', '#1b6ca8', (0, (2, 2)), 'Beam smoke detectors'), (RED, INK, None, 'FM  Monitor'), ('#e07b18', INK, None, 'Video and infrared detector')], y-4); s.bar(60, 40, 200); finish(s, pdf)
def hold_sheet(pdf):
    import halls; H = halls.HOLD; Q = X['halls']['hold']; hall = box(-H['hx'], H['y0'], H['hx'], H['y1']); s = Sheet('F-204', 'Cargo hold: fire protection concept', 300, 'Floor +4 m, ceiling +20 m, wells down to -4 m', where=[(z, hall) for z in (0,)]); k = 300; ax = s.view(40, 236, 330, 320, H['y0']-2.5, -H['hx']-2, k); draw(ax, T2(hall), '#fbf6f4', INK, .5, 1); w = H['wy']; L = []
    for sg in (1, -1):
        for a, b in ((w[0], w[1]), (w[2], w[3])): g = box(min(sg*H['wx0'], sg*H['wx1']), a, max(sg*H['wx0'], sg*H['wx1']), b); L.append(g); draw(ax, T2(g), '#e3dcd2', '#8a7a68', .3, 2)
    nx_, ny = Q['nx'], Q['ny']; dx, dy = 2*H['hx']/nx_, (H['y1']-H['y0'])/ny; n = 0; on = {(2, 3), (3, 3), (2, 4), (3, 4)}
    for j in range(ny):
        for i in range(nx_): n += 1; g = box(-H['hx']+i*dx, H['y0']+j*dy, -H['hx']+(i+1)*dx, H['y0']+(j+1)*dy); draw(ax, T2(g), RED if (i, j) in on else 'none', RED, .25, 3, alpha=.22 if (i, j) in on else 1, ls=(0, (5, 2))) if (i, j) in on else draw(ax, T2(g), 'none', RED, .2, 3, ls=(0, (5, 2))); c = t2(g.centroid.coords[0]); label(ax, *c, f'DZ-23-{n}', 1.8, RED)
    for sg in (1, -1): line(ax, [t2((sg*H['hx']-sg*.5, H['y0']+.5)), t2((sg*H['hx']-sg*.5, H['y1']-.5))], RED, .8, 6)
    line(ax, [t2((-H['hx']+.5, H['y1']-.5)), t2((H['hx']-.5, H['y1']-.5))], RED, .8, 6)
    s.t(40, 559, 'Plan, bow to the right, 1:300', 10, w='bold'); a = s.view(40, 100, 330, 100, H['y0']-2.5, -8, k, kind='section'); y0, y1 = H['y0'], H['y1']; draw(a, box(y0, H['z0'], y1, H['z1']), '#fbf6f4', INK, .5, 1); [draw(a, box(p, H['well'], q_, H['z0']), '#e3dcd2', INK, .4, 1) for p, q_ in ((w[0], w[1]), (w[2], w[3]))]; dep = Q['depth']; [draw(a, box(p, H['well'], q_, min(H['well']+dep, H['z0'])), '#9cc7e8', '#3d86ad', .3, 2) for p, q_ in ((w[0], w[1]), (w[2], w[3]))]
    for j in range(ny*3): u = y0+(j+.5)*dy/3; a.plot([u], [H['z1']-.8], marker='v', ms=4, c=RED, mec=INK, mew=.3, zorder=6)
    a.plot([y0, y1], [H['z1']-.6]*2, c=RED, lw=1.4, zorder=5); [draw(a, box(u, H['z0'], u+12.2, H['z0']+2.6*n_), '#d9d3c8', '#8a7a68', .25, 3) for u, n_ in ((268, 3), (296, 4), (312, 2), (333, 4))]; label(a, (w[0]+w[1])/2, H['well']+dep/2, f'fire water {dep:.1f} m deep', 1.9); dim(a, (y1+.0, H['z0']), (y1, H['z1']), -4, txt=f"{H['z1']-H['z0']:.0f}.00"); s.t(40, 203, 'Section along the ship, 1:300', 10, w='bold')
    rows = [('Floor area, with the wells', f"{Q['area']:,.0f} m²"), ('Volume', f"{Q['V']:,.0f} m³"), ('Hazard', 'Extra hazard 1, 12.2 L/min m²'), ('Deluge zones', f"{nx_*ny} of {Q['zone']:.0f} m²"), ('Zones that open together', f"{Q['run']}, the one on fire and its neighbours"), ('Flow of the zones', f"{Q['q']:,.0f} L/min"), ('Hoses', f"{Q['hose']:,} L/min"), ('Flow in all', f"{Q['Q']:,.0f} L/min"), ('Time', f"{Q['mins']} min"), ('Water', f"{Q['vol']:,.0f} m³"), ('Pumps', f"{Q['npump']} + 1 of {Q['kw']:.0f} kW, {Q['head']:.1f} bar"), ('Level drop in the ship water tank', f"{Q['tank_drop']*1000:.0f} mm on one side"), ('Water in the wells', f"{Q['depth']:.2f} m deep, {Q['floor_kpa']:.1f} kPa"), ('Opening to space', f"{Q['vent']:.2f} m², to 10 kPa in 30 min"), ('Air lost by that', f"{Q['air']*.9:.0f} t"), ('Push on the ship at the start', f"{Q['thrust']:.0f} kN")]; s.table(390, 556, [('Cargo hold', 90, 'l'), ('', 90, 'l')], rows, 7.6, row=6.1, head='Design figures'); y = 430
    for m in ('1. Find', 'Beam smoke detectors under the ceiling and heat sensing cable in every deluge zone; gas detection in the wells. Infrared cameras watch the container stacks.', '2. Water', 'Open nozzles in the zone on fire and its neighbours. The ceiling is 16 m above the floor: closed heads would open late and far from the fire. Containers shield the fire inside them, so the water cools and holds the fire; the crew ends it with hoses and piercing nozzles.', '3. Take the air away', 'When nobody is left in the hold, the doors and dampers shut and the valves to space open. Fire goes out below about 10 kPa. This needs two keys (Bridge and fire officer), the count of people, all doors shut, and the pressure of the next rooms steady.', 'Goods with their own oxygen (batteries, oxidisers) burn on without air. They ride in the forward wells, with 6 m clear round them, and can be thrown out through the cargo door.'):
        h = len(m) < 24
        for l in textwrap.wrap(m, 112): s.t(390, y, l, 9.5 if h else 8, w='bold' if h else 'normal', va='top'); y -= 5.8 if h else 4.6
        y -= 1.8
    y = s.notes(['#State', 'A concept with flow and storage. Pipes are not routed: the hold has no riser room and no fire pump room yet.', '#Open points', f"Water: {Q['vol']:,.0f} m³ is more than all tanks of the tower hold ({X['sup']['V']:.0f}). It comes from the ship water tanks beside the garden", 'The pump rooms in the tank galleries are a proposal, F-213. The same pumps serve the vehicle hold, F-206', f"Loss of {Q['air']*.9:.0f} t of air, and a side force of {Q['thrust']:.0f} kN at the start, if the hold is opened to space", 'The list of dangerous cargo and where it may stand', f"Load of the water on the well floors, {Q['floor_kpa']:.1f} kPa"], size=8.2); keys(s, [('line', RED, '-', 'Main DN 200, three sides'), ('none', RED, None, 'DZ  Deluge zone'), ('#f0c4c0', RED, None, 'Four zones that open together (example)'), ('#e3dcd2', '#8a7a68', None, 'Well for containers'), ('#9cc7e8', '#3d86ad', None, 'Fire water after 90 minutes')], y-4); s.bar(40, 40, 300); finish(s, pdf)
def engine_sheet(pdf):
    import halls; E = halls.ENGINE; Q = X['halls']['engine']; s = Sheet('F-205', 'Engine halls: fire protection concept', 400, 'Two halls behind the reactor hall, 56 m high', where=[(0, box(sg*E['x0'] if sg > 0 else -E['x1'], E['y0'], E['x1'] if sg > 0 else -E['x0'], E['y1'])) for sg in (1, -1)]); k = 400; ax = s.view(40, 130, 115, 420, E['y0']-4, -84, k); R_ = []
    for sg in (1, -1):
        g = box(min(sg*E['x0'], sg*E['x1']), E['y0'], max(sg*E['x0'], sg*E['x1']), E['y1']); draw(ax, T2(g), '#fbf6f4', INK, .5, 1); cx = sg*E['axis'][0]; draw(ax, T2(box(cx-9, E['y0'], cx+9, E['y0']+26)), '#dfe3e7', '#6c757d', .3, 2); nz = 0
        for i in range(4):
            for j in range(3): nz += 1; a0 = E['x0']+i*18; b_ = box(min(sg*a0, sg*(a0+18)), E['y0']+j*37/3, max(sg*a0, sg*(a0+18)), E['y0']+(j+1)*37/3); draw(ax, T2(b_), 'none', RED, .2, 3, ls=(0, (5, 2)))
        draw(ax, T2(box(min(sg*24, sg*42), E['y0']+37/3, max(sg*24, sg*42), E['y0']+74/3)), RED, RED, .3, 2.5, alpha=.2); label(ax, *t2((cx, E['y0']+7)), 'thruster', 1.9); label(ax, *t2((sg*62, E['y1']-5)), 'Engine hall\n'+('starboard' if sg > 0 else 'port'), 2.1)
    s.t(40, 553, 'Plan at the floor, 1:400', 10, w='bold'); a = s.view(175, 330, 208, 220, -1, -34, 400, kind='section'); draw(a, box(E['x0'], E['z0'], E['x1'], E['z1']), '#fbf6f4', INK, .5, 1); ax_, az = E['axis']; a.add_patch(plt.Circle((ax_, az), 9, fc='#dfe3e7', ec='#6c757d', lw=.8, zorder=3)); a.add_patch(plt.Circle((ax_, az), 11, fc='none', ec=RED, lw=1.2, ls=(0, (3, 2)), zorder=4)); [a.plot([ax_+11*math.cos(t)], [az+11*math.sin(t)], marker='o', ms=5, c=RED, mec=INK, mew=.4, zorder=5) for t in np.linspace(0, 2*math.pi, 13)[:-1]]; draw(a, box(E['x0'], E['z0'], E['x1'], E['z0']+.6), '#f7d8a8', '#a4540a', .3, 3); [a.plot([u], [E['z0']+2.2], marker='v', ms=4, c=RED, mec=INK, mew=.3, zorder=5) for u in np.arange(E['x0']+3, E['x1'], 6)]; label(a, ax_, az, 'thruster', 2.0); label(a, 61, az+13.5, 'spray ring', 1.9, RED); label(a, 60, E['z0']+5, 'foam-water sprinklers,\nfloor basin 0.6 m', 1.9, RED); dim(a, (E['x1'], E['z0']), (E['x1'], E['z1']), -4, txt='56.00'); dim(a, (E['x0'], E['z0']), (E['x1'], E['z0']), -4, txt='72.00'); s.t(180, 553, 'Section, looking forward, starboard hall, 1:400', 10, w='bold')
    rows = [('One hall', f"{Q['area']:,.0f} m², {Q['V']:,.0f} m³"), ('Fuel fire on the floor', f"232 m² x 16.3 L/min m² = {Q['q1']:,.0f} L/min, foam and water"), ('Pumps and pipes', f"150 m² x 10.2 L/min m² = {Q['q2']:,.0f} L/min, water spray"), ('Hoses', f"{Q['hose']:,} L/min"), ('Flow in all', f"{Q['Q']:,.0f} L/min for {Q['mins']} min"), ('Water', f"{Q['vol']:,.0f} m³ from the shield tank"), ('Level drop in the shield tank', f"{Q['drop']*1000:.0f} mm"), ('Pressure at the floor by gravity', f"{Q['p_floor']:.1f} bar, 3.5 needed"), ('At the top of the spray ring', f"{Q['p_axis']:.1f} bar by gravity; booster {Q['boost']:.1f} bar, {Q['kw']:.0f} kW"), ('Water on the floor afterwards', f"{Q['depth']*1000:.0f} mm"), ('Gas instead of water', f"would need {Q['agent']:.0f} t of FK-5-1-12: not used"), ('Opening to space', f"{Q['vent']:.1f} m², to 10 kPa in 30 min"), ('Air lost by that', f"{Q['air']*.9:.0f} t"), ('Push on the ship at the start', f"{Q['thrust']:.0f} kN")]; s.table(390, 545, [('Engine halls', 84, 'l'), ('', 118, 'l')], rows, 7.4, row=6, head='Design figures'); y = 300
    for m in ('1. Stop the fuel', 'Leak sensors in the fuel ducts, infrared flame detectors on all four walls. Any two detectors stop the pumps and shut the fuel valves at the tank wall in 5 s. A fuel fire is not put out while fuel still runs.', '2. Water and foam', 'The zone on fire gets foam and water from closed heads under the gratings, the thruster and its pumps get water from open nozzles to keep steel below 540 degC. Foam is free of fluorine, 3 %.', '3. Drain', 'Floor basin 0.6 m deep with flame traps, drained by pump to the coolant tank side. Fuel never enters the ship drains.', '4. Open the hall to space', 'Nobody works in the halls while the thrusters run. So these halls are the place where opening to space is the normal last step, not an emergency: two keys, hall empty, doors to the reactor hall shut.'):
        h = len(m) < 28
        for l in textwrap.wrap(m, 118): s.t(180, y, l, 9.5 if h else 8, w='bold' if h else 'normal', va='top'); y -= 5.8 if h else 4.6
        y -= 1.8
    y = s.notes(['#State', 'A concept with flow and storage. Pipes are not routed: no plan of the fuel system exists.', '#Open points', 'What the fuel is. Water and foam fit a liquid like kerosene. Hydrogen needs no foam but gas detection and venting; oxidiser fires do not stop without air', 'The shield tank is planned but not modelled. Use as fire water lowers the shield by the drop in the table', f"Thrust of {Q['thrust']:.0f} kN when a hall is opened: the vents must face each other in pairs", 'Fire rating of the wall to the reactor hall', 'Reactor hall, heat exchanger halls and engine plant rooms have no fire design yet'], size=8.2); keys(s, [('none', RED, None, 'Foam-water zones'), ('#f3cfcc', RED, None, 'Zone on fire (example)'), ('line', RED, (0, (3, 2)), 'Water spray ring'), ('#dfe3e7', '#6c757d', None, 'Thruster'), ('#f7d8a8', '#a4540a', None, 'Floor basin')], y-4); s.bar(40, 40, 400); finish(s, pdf)
