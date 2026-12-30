"""Heat exchanger halls, cold store with seed vault, fore stores: outlines for the plans, sizes of the fire protection and of the drains, sheet P-218. fire_stores.py draws F-208 to F-210 with it."""
import plumb_types
from plumb_draw import *
import plumb_calc as PC
from plumb_calc import GRAV
import halls
HE, CO, FO, VE = halls.HEAT, halls.COLD, halls.FORE, halls.VEH
sb = lambda b, sg=1: box(min(sg*b[0], sg*b[2]), b[1], max(sg*b[0], sg*b[2]), b[3])
HOT, COLDB, SPAR = (HE['x0'], HE['fore'][0], HE['x1'], HE['fore'][1]), (HE['x0'], HE['aft'][0], HE['x1'], HE['aft'][1]), (HE['x0'], HE['aft'][1], HE['x1'], HE['fore'][0])
VESS = [(51., -325.), (69., -325.)]; HPUMP = [(x, HE['fore'][1]-7.6) for x in (47., 55., 65., 73.)]; PLATE = [(x-2.4, -379.4, x+2.4, -365.2) for x in (49.5, 57.5, 65.5, 73.5)]; DRUM = (46., -376.6, 79., -370.4); HSTAIR = [(41.1, -337.4, 44.3, -329.2), (41.1, -377.4, 44.3, -369.2)]      # from source/build_heat_hall.py
DOCK, STORE = box(-CO['dock'], CO['y0'], CO['dock'], CO['yd']), box(-CO['x'], CO['yd'], CO['x'], CO['y1']); LIFTW = box(VE['lift'][0]-1.2, CO['y0'], VE['lift'][1]+1.2, VE['lift'][3]+1.6); FREEZE = unary_union([DOCK, STORE]).difference(LIFTW); VAULT = box(*[CO['vault'][i] for i in (0, 2, 1, 3)])
RACK = [(x-1.5, 288., x+1.5, 318.) for x in (-18.2, -11., 11., 18.2, 25.4, 32.6)]; CRANE = (-14.6, 14.6, 29.); COOLER = [(-26, 267.2), (-2, 267.2), (38, 267.2), (-31, 324.8), (31, 324.8), (0, 288.5), (0, 313.5)]; WARM = (-40.2, 266.5, -31.8, 272.4); CAB = [(x-.62, a, x+.62, b) for x in (-17, -13.4, -9.8, 9.8, 13.4, 17) for a, b in ((331., 339.), (341.4, 349.4))]      # from source/build_cold_hall.py
FORES = box(-FO['x'], FO['y0'], FO['x'], FO['y1']); UPPER = (12., FO['y0'], FO['x'], 162.5); FKIT = [('spare fighter', box(-33., 157.8, -15., 159.4)), ('spare sun', Point(-40.2, 160).buffer(2.4)), ('carousel', Point(0, 160.4).buffer(3.4)), ('drawers', box(13.2, 156.1, 42.9, 157.1)), ('reels', box(-13.4, 157.2, -7.4, 161.2))]      # from source/build_fore_stores.py
T_COLD, T_VAULT = -24., -18.; TRACE = 20.        # deg C, W per metre of heated drain
FUNNEL = [(sg*47.6, 263.) for sg in (1, -1)]; TRENCH = (22.5, 38.5, 54.5)
FOUT = [(sg*x, FO['y1']) for sg in (1, -1) for x in (22.5, 42.5)]
S4 = {}
def defrost(sg):
    """defrost drains of one side of the cold store: coolers 1, 2, 4 and 7 to port, 3, 5 and 6 to starboard"""
    xw = sg*(CO['x']-1.); ya = CO['y0']+2.4; f = FUNNEL[0 if sg > 0 else 1]; out = []
    for x, y in COOLER:
        if (x > 0 or (x == 0 and y < 300)) != (sg > 0): continue
        if y > 320: out.append([(x, 323.6), (xw, 323.6), (xw, ya), (f[0], ya), f])
        elif y > 300: out.append([(x, y), (x, 323.6), (xw, 323.6)])
        elif y > 280: out.append([(x, y), (x+sg*6.5, y), (x+sg*6.5, 285.6), (xw, 285.6)])
        else: out.append([(x, ya), (f[0], ya), f])
    return out
def psat(t): return .6112*math.exp((22.46*t/(272.62+t)) if t < 0 else (17.62*t/(243.12+t)))
def rhov(t, rh=1.): return psat(t)*rh*1000/461.5/(t+273.15)
def stores(X):
    """drains of the four halls -> S4. Adds the sump pumps to X['pumps']"""
    if S4: X['pumps'].update(S4['pumps']); return S4
    no = X['no']; V = FREEZE.area*(CO['z1']-CO['z0']); dw = rhov(22, .5)-rhov(T_COLD); ach = .5; kg = V*ach*dw; n = len(COOLER); melt = 3; mins = 20; one = kg/n/melt/(mins*60); S4['cold'] = c = dict(area=FREEZE.area, V=V, kg=kg, ach=ach, one=one, melt=melt, mins=mins, latent=kg*2830/86400, dn=50, run=sum(unary_union([LineString(L) for L in defrost(sg)]).length for sg in (1, -1)), fall=.02); c['long'] = max(LineString(L).length for sg in (1, -1) for L in defrost(sg)); c['drop'] = c['long']*c['fall']; c['trace'] = c['run']*TRACE/1000
    check(10.4-1.05-c['drop'] > 3.8, 'Cold store: the longest defrost drain at 2 % still passes over the door, m left', round(10.4-1.05-c['drop'], 1)); check(one < .3, 'Cold store: melt water of one cooler, L/s, under what DN 50 at 2 % carries half full', round(one, 3))
    q = .9; H = no[23]+3-(HE['z0']-1.2); L = 28.+12.+36.+44.; S4['heat'] = h = dict(Q=q, dn=40, v=vel(q, 40), H=H, L=L, dp=H*GRAV+grad(q, 40)*L*1.3+50, floor=(HE['x1']-HE['x0'])*(HE['fore'][1]-HE['fore'][0]+HE['aft'][1]-HE['aft'][0]))
    dr = math.pi*6.2*33; hm = 5/(1.2*1006.); h['frost'] = dr*hm*(rhov(22, .5)-rhov(-5))*3600; check(h['v'] >= .6, 'Heat exchanger halls: speed in the pumped drain, m/s at least 0.6', round(h['v'], 2)); f = S4['fore'] = dict(area=FORES.area)
    eff = .45; p = q/1000*h['dp']/eff; kw = next(k for k in (.37, .55, .75, 1.1, 1.5, 2.2) if k >= p*1.15); S4['pumps'] = {f'SU-29-{3+i}': dict(tag=f'SU-29-{3+i}', room='Heat exchanger hall', use=f'Sump pump, {s} hall, {b} bay', n=2, stby=1, Q=q, dp=h['dp'], typ='Progressive cavity, dry beside the sump', abs=p, kw=kw, ess='normal', zone='') for i, (s, b) in enumerate((s, b) for s in ('starboard', 'port') for b in ('hot', 'cold'))}
    X['pumps'].update(S4['pumps']); check(p < kw, 'SU-29-3 to 29-6: motor larger than the power used, kW', f'{kw} > {p:.2f}'); return S4
def heat_on(ax, sg=1, tags=True, W_='#fbf9f5'):
    for b in (HOT, COLDB): draw(ax, T2(sb(b, sg)), W_, INK, .5, 1)
    draw(ax, T2(sb(SPAR, sg)), '#aab2b9', INK, .3, 1); m = '#e0dccf'
    for x, y in VESS: draw(ax, T2(Point(sg*x, y).buffer(5.4)), '#ecc9a8', '#8a5a2c', .35, 2)
    for x, y in HPUMP: draw(ax, T2(Point(sg*x, y).buffer(1.9)), m, '#8a8372', .3, 2)
    for b in PLATE: draw(ax, T2(sb(b, sg)), '#d7e5ee', '#6f8ea3', .3, 2)
    draw(ax, T2(sb(DRUM, sg)), 'none', '#6f8ea3', .3, 3, ls=(0, (4, 2)))
    for b in HSTAIR: draw(ax, T2(sb(b, sg)), '#f3f3f3', '#8a8f94', .2, 2); [line(ax, [t2((sg*b[0], y)), t2((sg*b[2], y))], '#8a8f94', .12, 2.1) for y in np.arange(b[1]+.6, b[3], .6)]
def cold_on(ax, W_='#f2f7fa'):
    draw(ax, T2(FREEZE), W_, INK, .5, 1); draw(ax, T2(LIFTW), '#ece7db', INK, .3, 2); draw(ax, T2(VAULT), '#e6ebf6', INK, .5, 1); draw(ax, T2(box(-1.2, CO['y1'], 1.2, CO['vault'][2])), '#e6ebf6', INK, .3, 1.5)
    for sg in (1, -1): draw(ax, T2(box(sg*CO['way_x']-1.6, VE['y1'], sg*CO['way_x']+1.6, CO['y0'])), '#ece7db', INK, .3, 1)
    [draw(ax, T2(box(*b)), '#dfd6c4', '#8a7a55', .25, 2) for b in RACK]; [line(ax, [t2((x, 287)), t2((x, 319))], '#a08a4a', .3, 2) for x in CRANE]; draw(ax, T2(box(*WARM)), '#f6dccb', INK, .25, 3); [draw(ax, T2(box(*b)), '#c6cfe4', '#5e6c94', .2, 2) for b in CAB]; draw(ax, T2(Point(0, 341.5).buffer(2.6)), '#d9e6d0', '#5e8052', .25, 2)
    for x, y in COOLER: draw(ax, T2(box(x-3.3, y-.75, x+3.3, y+.75)), '#bfe0ee', '#2d7f9d', .3, 4)
def fore_on(ax, W_='#fbf9f5'):
    draw(ax, T2(FORES), W_, INK, .5, 1); [draw(ax, T2(box(sg*FO['way_x']-1.6, FO['y1'], sg*FO['way_x']+1.6, VE['y0'])), '#ece7db', INK, .3, 1) for sg in (1, -1)]; [draw(ax, T2(g), '#e0dccf', '#8a8372', .25, 2) for _, g in FKIT]; draw(ax, T2(box(*UPPER)), 'none', '#5c6770', .35, 3, ls=(0, (4, 2))); draw(ax, T2(box(43.4, 162.5, 45.2, 171.1)), '#f3f3f3', '#8a8f94', .2, 2)
def hall_columns(hall): q = B.HALL_COLS[hall]; h = B.HALL_COL/2; return [box(sg*x-h, y-h, sg*x+h, y+h) for sg in (1, -1) for x in q['x'] for y in q['y']]
def columns_on(s, ax, hall, area, gap=.15):
    """draws the columns of S-130 and tests what is already on the plan: every pipe and mark must stand clear of them. Call it before the walls of other drawings are added"""
    C = [g for g in hall_columns(hall) if area.contains(g.centroid)]; U = T2(unary_union(C)).buffer(gap); bad = []
    for l in ax.lines:
        p = np.column_stack(l.get_data()).astype(float); g = (LineString(p) if len(p) > 1 else Point(p[0])) if len(p) else None
        if g is not None and g.intersects(U): bad.append((str(l.get_color()), tuple(np.round(p[0], 1))))
    [draw(ax, T2(g), '#5c6770', INK, .3, 7) for g in C]; check(not bad, f'{s.no}: pipes, hose stations and devices stand clear of the {len(C)} hall columns', 'yes' if not bad else str(bad[:4]))
def column_shade(hall, areas, step=3.05, reach=3.05):
    """nozzles in a square grid of at most `step`; one inside or against a column moves 0.30 m clear of it. Every point of floor within 3 m of a column must see a nozzle at most `reach` away. -> (smallest number of nozzles that see a point, nozzles moved)"""
    C = hall_columns(hall); U = unary_union(C); N = []; moved = 0
    for a in areas:
        x0, y0, x1, y1 = a.bounds; nx, ny = math.ceil((x1-x0)/step), math.ceil((y1-y0)/step)
        for i in range(nx):
            for j in range(ny):
                p = Point(x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny)
                if not a.contains(p): continue
                if p.distance(U) < .30: c = min(C, key=p.distance).centroid; dx, dy = p.x-c.x, p.y-c.y; e = B.HALL_COL/2+.31; p = Point(c.x+math.copysign(e, dx or 1), p.y) if abs(dx) >= abs(dy) else Point(p.x, c.y+math.copysign(e, dy or 1)); moved += 1
                N.append(p)
    T = __import__('shapely').STRtree(N); low = 99
    A = unary_union(list(areas))
    for c in C:
        if not A.contains(c.centroid): continue
        for x in np.arange(-3, 3.01, .25):
            for y in np.arange(-3, 3.01, .25):
                q = Point(c.centroid.x+x, c.centroid.y+y)
                if not A.contains(q) or U.buffer(.05).contains(q): continue
                low = min(low, sum(not LineString([q, N[k]]).intersects(c) for k in T.query(q, predicate='dwithin', distance=reach)))
    return low, moved
def words(s, x, y, L, w, low=60, big=30):
    for t_ in L:
        h = len(t_) < big and t_[-1] != '.'
        for q_ in textwrap.wrap(t_, w): s.t(x, y, q_, 9.5 if h else 8, w='bold' if h else 'normal', va='top'); y -= 5.8 if h else 4.6
        y -= 1.6
    if y < low: print('TEXT TOO LOW', s.no, round(y), low)
    return y
def spots(s, ax, pl, L, mk, c, t, ms=5.5):
    for i, p in enumerate(L): ax.plot(*t2(p), marker=mk, ms=ms, c=c, mec=INK, mew=.5, zorder=9); pl.mark(t2(p), 1.5)
    for i, p in enumerate(L): t and (pl.put(pl.around(t2(p), (3.5, 5, 7, 9, 12, 16)), t if isinstance(t, str) else t[i], 1.8, c if c != '#ffd23f' else INK, lead=t2(p)) or print('NO ROOM FOR', s.no, t, i))
def stores_sheet(pdf):
    X = PC.run(); Q = stores(X); c, h = Q['cold'], Q['heat']; z = HE['z0']; k = 400; s = Sheet('P-218', 'Heat exchanger halls, cold store, fore stores: drains', k, 'Floors at -24 m, seed vault at -20 m', where=[(z, unary_union([FREEZE, VAULT, FORES])), (0, sb(HOT)), (0, sb(COLDB)), (0, sb(HOT, -1)), (0, sb(COLDB, -1))]); V_, D_ = COL['vac'], COL['cond']
    # cold store
    ax = s.view(28, 290, 246, 258, 259.6, -CO['dock']-1.6, k, z=z); s.t(28, 552, 'Cold store and seed vault, bow to the right, 1:400', 10, w='bold'); cold_on(ax); pl = Placer(s, ax)
    for sg in (1, -1):
        f = FUNNEL[0 if sg > 0 else 1]; [line(ax, [t2(q) for q in L], D_, .55, 6) for L in defrost(sg)]; line(ax, [t2(f), t2((sg*54.5, 262.5)), t2((sg*54.5, 260))], V_, .6, 6)
        ax.plot(*t2(f), marker='s', ms=5, c=FIXC['FD'], mec=INK, mew=.5, zorder=9); pl.mark(t2(f), 1.6)
        line(ax, [t2((sg*CO['way_x']-1.6, 265.4)), t2((sg*CO['way_x']+1.6, 265.4))], '#c0392b', 1.2, 8)
    line(ax, [t2((-1.2, 326.3)), t2((1.2, 326.3))], '#c0392b', 1.2, 8); line(ax, [t2((VE['lift'][0], 266)), t2((VE['lift'][1], 266))], '#c0392b', 1.2, 8)
    columns_on(s, ax, 'Cold store', FREEZE)
    for p, t in (((23, 273.4), 'freight lift'), ((-32, 300), 'Cold store -24 °C'), ((0, 347.6), 'Seed vault -18 °C'), ((-6, 278), 'dock'), ((-36, 275.), 'warm room')): label(ax, *t2(p), t, 2.); pl.mark(t2(p), 3)
    for i, p in enumerate(COOLER): label(ax, *t2(p), str(i+1), 1.8, box_=False)
    for f in FUNNEL: pl.put(pl.around(t2(f), (5, 7, 10, 14)), 'FD50', 1.9, INK, lead=t2(f)) or print('NO ROOM FOR', s.no, 'FD50')
    # fore stores
    ax = s.view(290, 306, 72, 242, FO['y0']-3.4, -FO['x']-1.6, k, z=z); s.t(290, 552, 'Fore stores, 1:400', 10, w='bold'); fore_on(ax); pl = Placer(s, ax); [line(ax, [t2((sg*x, 177.9)), t2((sg*x, 183))], V_, .9, 4, (0, (2, 1))) for sg in (1, -1) for x in TRENCH]
    for p in FOUT: q = (math.copysign(min(TRENCH, key=lambda v: abs(v-abs(p[0]))), p[0]), 178.4); line(ax, [t2(a) for a in ((p[0], 164.5), (p[0], 174.4), (q[0], 174.4), q)], V_, .6, 6); ax.plot(*t2((p[0], 164.5)), marker='s', ms=4.5, c=FIXC['FD'], mec=INK, mew=.4, zorder=8); pl.mark(t2((p[0], 164.5)), 1.5); pl.put(pl.around(t2((p[0], 164.5)), (4, 6, 8, 11)), 'FD100', 1.9, INK, lead=t2((p[0], 164.5))) or print('NO ROOM FOR', s.no, 'FD100')
    for p, t in (((-24, 161.2), 'fighter'), ((0, 166.3), 'carousel'), ((29, 160.2), 'upper floor')): label(ax, *t2(p), t, 1.9)
    # heat exchanger hall
    ax = s.view(28, 86, 214, 146, HE['aft'][0]-2, -HE['x1']-2.4, k, z=z); s.t(28, 236, 'Heat exchanger hall, starboard; port is its mirror image, 1:400', 10, w='bold'); heat_on(ax); pl = Placer(s, ax); wall_x = HE['x0']
    for b, t, sx, ty in ((HOT, 'SU-29-3', -307.4, (-339.6, -317.4)), (COLDB, 'SU-29-4', -357.6, (-381.6, -362.6))):
        [line(ax, [t2((HE['x0']+3.2, y)), t2((HE['x1']-2, y))], V_, .9, 4, (0, (2, 1))) for y in ty]; p = (HE['x0']+2., sx); line(ax, [t2((HE['x0']+3.2, ty[0])), t2((HE['x0']+3.2, sx))], V_, .9, 4, (0, (2, 1))); draw(ax, T2(box(p[0]-1, p[1]-1, p[0]+1, p[1]+1)), '#f2d9c4', INK, .35, 8); pl.mark(t2(p), 3.2); line(ax, [t2(p), t2((HE['x0']-2.2, p[1]))], COL['soil'], .7, 7); pl.put(pl.around(t2(p), (5, 7, 10, 13)), t, 2., INK, lead=t2(p)) or print('NO ROOM FOR', s.no, t)
    DR = [(x, -333.4) for x, _ in VESS]+[(61.5, -363.6)]
    for p in DR: ax.plot(*t2(p), marker='o', ms=6.5, c='#f0a050', mec=INK, mew=.5, zorder=9); pl.mark(t2(p), 2); pl.put(pl.around(t2(p), (4, 6, 9)), 'CR250', 1.9, INK, lead=t2(p)) or print('NO ROOM FOR', s.no, 'CR')
    for p, t in ((VESS[0], 'exchanger'), (VESS[1], 'exchanger'), ((60, -350), 'pylon spar'), ((60, -309.), 'pumps'), ((81, -373.4), 'cold drum above')): label(ax, *t2(p), t, 1.9)
    R_ = [('Melt water of the coolers', f"{c['kg']:,.0f} kg a day at {c['ach']} air changes, {c['one']*60:.1f} L/min per cooler"), ('Melting', f"{c['melt']} times a day, {c['mins']} min, one cooler after the other"), ('Defrost drain', f"DN {c['dn']}, 2 %, {c['run']:.0f} m, insulated, heated {TRACE:.0f} W/m = {c['trace']:.1f} kW"), ('Fore stores', '4 floor drains DN 100 into the trenches of the vehicle hold'), ('Sump pumps SU-29-3 to 29-6', f"1 + 1 in each bay, {h['Q']} L/s, {h['dp']:.0f} kPa, {Q['pumps']['SU-29-3']['kw']} kW"), ('Their pipe', f"DN {h['dn']}, {h['v']:.2f} m/s, {h['H']:.0f} m up to the lane of deck 23"), ('Coolant drains CR', 'DN 250, by gravity to the coolant tank under the hall'), ('Frost on the cold drum', f"up to {h['frost']:.0f} kg/h if it stays bare")]
    y = s.table(376, 548, [('Drains', 58, 'l'), ('', 126, 'l')], R_, 7.4, row=6.2, head='Design figures')
    words(s, 376, y-10, ['Cold store', 'No water pipe enters the cold rooms. Only melt water leaves: warm gas or a heater melts the ice in one cooler at a time, and the pan drains by gravity along the wall and out beside the way in to a floor drain in the warm vehicle hold, joined to its trench drain.', 'The drain is heated and insulated over its full length and has its trap in the warm hold. A trap in the cold would freeze. A thermometer at the low end raises an alarm at 3 °C.', 'The steel floor has no drains. Spilled food is swept up; ice is scraped off.', 'Seed vault', 'No water and no drain. Its cooler, not in the model yet, should melt its ice at the dock.', 'Fore stores', 'Floor level with the vehicle hold. The drains run 1.4 m aft of its wall into the heads of the trench drains, so SU-29-1 and 29-2 serve both.', 'Heat exchanger halls', 'Leaks of coolant and water must not mix. Each exchanger stands in a steel basin whose drain falls to the coolant tank, 12 m below the floor. The valve opens when the leak sensor and the level switch agree, and stays shut while the fire water runs.', 'Wash water, melt water and fire water go to the floor trenches and the sump. They are sampled there, then pumped to the soil main of the spine. One pump on the ship runs at a time on that main.', 'A pan under the cold drum catches its drip.', 'After a fire', 'F-208 to F-210 give the volumes. In the cold store the fire water turns to ice within days: the store is emptied, warmed up and pumped dry through the ways in.'], 116, 60)
    s.notes(['#State', 'The halls are built. Drains are a concept with sizes and places; they are not in the route file.', '#Open points', 'Nature and amount of the coolant: it sets the basins, the drains CR and what water may touch', 'Pits 1.2 m deep in the floor at -24: to Structure', 'The ways into the cold store now have insulated sliding doors. Air changes and ice are still worked out for strip curtains, on the safe side: Mechanical gives the new figure', f"Moisture frozen out: {c['kg']:,.0f} kg a day comes back as clean water, but the air must be humidified: to Mechanical", 'Bare cold drum: needs insulation'], size=8.2)
    keys(s, [('line', D_, '-', 'Defrost drain, heated'), ('line', V_, '-', 'Drain by gravity'), ('line', V_, (0, (2, 1)), 'Trench drain'), ('line', COL['soil'], '-', 'SD  Pumped drain'), ('#f2d9c4', INK, None, 'SP  Sump and pumps'), (FIXC['FD'], INK, None, 'FD  Floor drain, with size'), ('#f0a050', INK, None, 'CR  Coolant drain, with size'), ('#bfe0ee', '#2d7f9d', None, 'Air cooler, 1 to 7'), ('#5c6770', INK, None, 'Hall column 0.90 m, S-130'), ('line', '#c0392b', '-', 'Sill or tight door')], 330); s.bar(40, 48, k); finish(s, pdf)
def keys(s, K_, y): import plumb; plumb.keys(s, K_, y)
