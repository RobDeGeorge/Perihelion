"""The main cargo hold and the two engine halls: read from source/halls.py and the model scripts, drawn on the deck 23 and 24 plans, in the long sections and on A-272, with their ways out."""
import re, arch_routes as RT, arch_data as A, arch_plan as P, basis as B, halls; from sheet import *; from arch_plan import adim, Tags, tbox
H, E, R_ = halls.HOLD, halls.ENGINE, halls.HALL; FLOORC, WELLC, GALC = '#f3f1ea', '#dfe3e6', '#e4e0d2'; HO = '#7b6a3a'
def _num(f, pat):
    m = re.search(pat, open(os.path.join(HERE, '../source', f)).read()); assert m, (f, pat); return tuple(float(v) for v in m.groups())
X, YA, YB, F, C, W_, X0, X1, WY = (H[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'well', 'wx0', 'wx1', 'way_y')); A0, S0, S1, B1 = H['wy']
RX0, RX1 = _num('build_cargo_hold.py', r'RX0, RX1 = ([\d.]+), ([\d.]+)'); CH, = _num('build_cargo_hold.py', r'\nCH = ([\d.]+)'); NB, = _num('build_cargo_hold.py', r'\nNB = (\d+)'); FL0, FL1, RUN = _num('build_cargo_hold.py', r's0, s1 = B_\(([\d.]+), ([\d.]+)\); flight\(wl, s0, s1, S0, S0-([\d.]+)')
BAYS = [YA+(YB-YA)*i/NB for i in range(int(NB)+1)]; HOLD = box(-X, YA, X, YB); both = lambda x0, y0, x1, y1: [box(x0, y0, x1, y1), box(-x1, y0, -x0, y1)]
PITS = both(X0, A0, X1, S0)+both(X0, S1, X1, B1); STREET = both(X0, S0, RX0, S1); RAMP = both(RX0, S0, RX1, S1); UP = both(FL0, S0-RUN, FL1, S0); DOWN = both(FL0, S1, FL1, S1+RUN)
EX0, EX1, EYA, EYB, EF, EC, EWX, ECY = (E[k] for k in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1', 'way_x', 'cross_y')); AX, AZ = E['axis']; ENG = both(EX0, EYA, EX1, EYB); REACT = box(-R_['hx'], R_['y0'], R_['hx'], R_['y1'])
_g = _num('build_engine_hall.py', r'GF, GI, GO = YB-([\d.]+), X0\+([\d.]+), X1-([\d.]+); BY = (?=-)(-[\d.]+); BI, BO = AX-([\d.]+), AX\+([\d.]+)'); GF, GI, GO, BY, BI, BO = EYB-_g[0], EX0+_g[1], EX1-_g[2], _g[3], AX-_g[4], AX+_g[5]
L0, L1, M0, M1, SA, SB = _num('build_engine_hall.py', r'L0, L1, M0, M1, SA, SB = ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), (-[\d.]+), (-[\d.]+)'); FLIGHTS = int(_num('build_engine_hall.py', r'for i in range\((\d+)\): +# switchback stair')[0])
GAL = [g for q in ((EX0, GF, EX1, EYB), (EX0, EYA+.4, GI, GF), (GO, EYA+.4, EX1, GF), (GI, BY-1.4, BI, BY+1.4), (BO, BY-1.4, GO, BY+1.4)) for g in both(*q)]; GAL = unary_union(GAL); STR = both(L0, SB-1.6, M1, SA+1.6); THR = both(AX-17, EYA, AX+17, -413)+both(AX-10, -413, AX+10, -395.3)
PASS = both(EWX-.96, EYB, EWX+.96, R_['y0'])+[box(-EX0, ECY-.96, EX0, ECY+.96)]
import arch_stores as ST; import arch_bays as BA; AFT = unary_union([*ENG, REACT, ST.HEATS, BA.ALL, *__import__('arch_fuel').HALLS, box(-42, -304, 42, -190)])                          # what the aft sheet of deck 23 has to show beside its own rooms
rampz = lambda x: F*min(max((abs(x)-RX0)/(RX1-RX0), 0), 1)
def frame_line(ax, g, c=HO, lw=.35, z=4.4, ls=(0, (9, 4))): draw(ax, g, 'none', c, lw, z, ls=ls)
def draw_deck(ax, z, clip, T=None, fs=7):
    """on the plans of decks 23 and 24"""
    d = DK[z]; free = clip.difference(d.plate); cl = lambda g: T2(g.intersection(free)); put = lambda p, l, c=INK, bg='w': T is not None and clip.contains(Point(p)) and T.put(*t2(p), l, fs, 0, c, bg)
    if clip.intersects(HOLD):
        [draw(ax, cl(g), WELLC, INK, .3, 1.7) for g in PITS]
        if z == 0: [draw(ax, cl(g), FLOORC, INK, .2, 1.8) for g in STREET+RAMP]; [_flight(ax, g, free) for g in UP+DOWN]; [_ramp(ax, s, free) for s in (-1, 1)]
        else: [draw(ax, cl(g), WELLC, INK, .2, 1.8) for g in STREET]; [_flight(ax, g, free) for g in DOWN]
        frame_line(ax, T2(HOLD.intersection(clip))); import arch_veh as VE; VE.draw_deck(ax, z, clip, T, fs)
        for s, sd in ((1, 'starboard'), (-1, 'port')):
            put((s*24, (A0+S0)/2), ['Cargo well', f'floor {W_:+.2f}']); put((s*24, (S1+B1)/2), ['Cargo well', f'floor {W_:+.2f}'])
            if z == 0: put((s*(RX0+RX1)/2, WY), ['Ramp', f'{0:+.1f}', f'to {F:+.1f}'])
        put((-(X1+X)/2, (A0+S0)/2), [f'Cargo hold above, floor {F:+.2f}'], HO)
    if z == 0 and clip.intersects(ENG[0]):
        draw(ax, cl(REACT), FLOORC, INK, .3, 1.7)
        ST.draw_deck(ax, z, clip, T, fs); __import__('arch_fuel').draw_deck(ax, T, fs)
        for g in ENG: draw(ax, cl(g), WELLC, INK, .3, 1.7)
        draw(ax, cl(GAL), GALC, INK, .15, 1.8); [draw(ax, cl(g), '#f3e0dc', INK, .15, 1.9) for g in THR]; [draw(ax, cl(g), HALLC, INK, .15, 1.9) for g in PASS]; [draw(ax, cl(g), 'w', INK, .13, 2) for g in STR]
        for s, m in ((1, 'Engine hall 1, starboard'), (-1, 'Engine hall 2, port')): put((s*(EX1+4.5), (EYA+EYB)/2), [m, f'floor {EF:+.0f}, gallery +0'], bg=None)
        put((0, sum((R_['y0'], R_['y1']))/2), ['Reactor hall', f"floor {R_['z0']:+.0f}"])
def _flight(ax, g, free):
    draw(ax, T2(g.intersection(free)), 'w', INK, .13, 1.9); x0, y0, x1, y1 = g.bounds; [line(ax, [t2((x0, y)), t2((x1, y))], INK, .1, 2) for y in np.arange(y0+.4, y1, .4) if free.contains(Point((x0+x1)/2, y))]
def _ramp(ax, s, free): [line(ax, [t2((s*x, S0)), t2((s*x, S1))], SOFT, .1, 1.9) for x in np.arange(RX0+2, RX1, 2) if free.contains(Point(s*x, WY))]
WAYS_ = {'Cargo hold, floor': ['cargo hold'], 'Cargo hold, wells': [f'cargo well {a}{b}' for a in ('aft', 'fore') for b in 'SP'], 'Engine halls': ['engine hallS', 'engine hallP'], 'Reactor hall': ['reactor hall']}
def sheet_(no, pdf):
    sc = 500; k = 1000/sc; s = Sheet(no, 'Cargo hold and engine halls', sc, f'Hold {2*X:.0f} x {YB-YA:.0f} x {C-F:.0f} m, engine halls {EX1-EX0:.0f} x {EYB-EYA:.0f} x {EC-EF:.0f} m each', where=[(0, HOLD), *[(0, g) for g in ENG]])
    x0, y0 = 46, 356; ax = s.view(x0, y0, (YB-YA+6)*k, (2*X+4)*k, YA-3, -X-2, sc); T = Tags(ax); s.t(x0, y0+(2*X+4)*k+13, f'A  Cargo hold, plan at {F:+.0f}', 11, w='bold'); draw(ax, T2(HOLD.buffer(.6, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ax, T2(HOLD), FLOORC, INK, .3, 1.5); [draw(ax, T2(g), WELLC, INK, .3, 1.7) for g in PITS]; [draw(ax, T2(g), 'w', INK, .2, 1.8) for g in STREET+RAMP]; big_ = box(-200, 0, 200, 600); [_flight(ax, g, big_) for g in UP+DOWN]; [_ramp(ax, q, big_) for q in (-1, 1)]; [draw(ax, T2(box(min(q*X0, q*(X0-.3)), WY-.96, max(q*X0, q*(X0-.3)), WY+.96)), 'w', '#c0392b', .3, 4) for q in (-1, 1)]
    import arch_veh as VE; VE.shaft(ax, VE.SHAFT, 2.5); T.put(*t2(VE.SHAFT.centroid.coords[0]), ['Freight', 'lift'], 6.5, 0, INK, 'w')
    for y in BAYS[1:-1]: [draw(ax, T2(box(min(q*X, q*(X-1.1)), y-.5, max(q*X, q*(X-1.1)), y+.5)), P.BWALL['W1'], 'none', 0, 3) for q in (-1, 1)]
    for q in (-1, 1): [T.put(*t2((q*24, y)), ['Well', f'{W_:+.1f}'], 7, bg=None) for y in ((A0+S0)/2, (S1+B1)/2)]; T.put(*t2((q*26, WY)), ['Ramp'], 7, bg=None)
    T.put(*t2((-43.2, YA+16)), ['Floor', f'{F:+.1f}'], 6, bg=None) if False else T.put(*t2((0, YA+8)), ['Floor', f'{F:+.1f}'], 7, bg=None); T.put(*t2((0, YB-6)), ['Floor', f'{F:+.1f}'], 7, bg=None)
    adim(ax, (YA, X), (YB, X), 9, 7); adim(ax, (YB, X), (YB, -X), 5, 7) if False else adim(ax, (YA, -X), (YA, X), 5, 7); cuts = (('B', 22.), ); ax.plot([YA-2.5, YB+2.5], [-22, -22], c='#b0392b', lw=.8, ls=(0, (14, 4, 3, 4)), zorder=7); s.t(x0+(YB-YA+6)*k+1, y0+(X+2-22)*k, 'B', 10, w='bold', c='#b0392b', va='center'); ax.plot([WY, WY], [-X-1.5, X+1.5], c='#b0392b', lw=.8, ls=(0, (14, 4, 3, 4)), zorder=7); s.t(x0+(WY-YA+3)*k+2, y0-3, 'C', 10, w='bold', c='#b0392b')
    lo = W_-1.; top = C+1.; hh = (top-lo)*k; shell = lambda a, g: draw(a, g.buffer(.5, join_style=2).difference(g), '#59656f', 'none', 0, 3)
    yb = 276; bx = s.view(x0, yb, (YB-YA+6)*k, hh, YA-3, lo, sc); s.t(x0, yb+hh+3, 'B  Long section at x = 22, bow to the right', 11, w='bold'); g = unary_union([box(YA, F, YB, C), box(A0, W_, S0, F), box(S1, W_, B1, F), box(S0, rampz(22), S1, F), box(halls.VEH['lift'][2], lo-1, halls.VEH['lift'][3], F)]); shell(bx, g); draw(bx, g, 'w', INK, .2, 3.1); [draw(bx, box(y-.5, C-2.2, y+.5, C), '#aab4bc', INK, .1, 3.2) for y in BAYS[1:-1]]
    for a, b, m in ((F, C, None), (W_, F, None)): adim(bx, ((YA+6, S0-4)[b == F], a), ((YA+6, S0-4)[b == F], b), 1, 7)
    label(bx, (S1+B1)/2, -.2, 'Well', 2.2); leader(bx, (sum(halls.VEH['lift'][2:])/2, F-2), (YA+9, -3.5), 'Freight lift', 1.8, ha='right'); label(bx, (YA+YB)/2, 11, 'Hold', 2.6); label(bx, WY, rampz(22)-.0+2.3, 'Ramp', 1.8)
    yc = 196; cx = s.view(x0, yc, (2*X+6)*k, hh, -X-3, lo, sc); s.t(x0, yc+hh+3, f'C  Cross section at y = {WY:.1f}, looking to the bow', 11, w='bold'); g = Polygon([(-X, F), *[(-u, rampz(u)) for u in (RX1, RX0)], (-X0, 0), (-X0, F), (X0, F), (X0, 0), *[(u, rampz(u)) for u in (RX0, RX1)], (X, F), (X, C-CH), (X-CH, C), (-X+CH, C), (-X, C-CH)]); shell(cx, g); draw(cx, g, 'w', INK, .2, 3.1); draw(cx, box(-1.3, 0, 1.3, HALL_H), HALLC, INK, .15, 3.3); [draw(cx, box(q*X0-.15 if q > 0 else -X0-.15, 0, q*X0+.15, 2.6), 'w', '#c0392b', .3, 3.4) for q in (-1, 1)]; [draw(cx, box(*((X0, W_, RX0, -.5) if q > 0 else (-RX0, W_, -X0, -.5))), WELLC, INK, .15, 3.2) for q in (-1, 1)]
    leader(cx, (0, 1.6), (-9, 12), 'Main corridor, deck 23', 1.9, ha='right'); adim(cx, (-X+5, F), (-X+5, C), 1, 7); adim(cx, (X-3, 0), (X-3, F), 1, 7); label(cx, 26, 7, 'Ramp', 1.8); label(cx, 18, 13, 'Hold', 2.6); pct = 100*F/(RX1-RX0)
    # engine halls
    x2 = 292; w2 = (EYB-EYA+16)*k; h2 = (2*EX1+4)*k; y2 = 232; ex = s.view(x2, y2, w2, h2, EYA-4, -EX1-2, sc); U = Tags(ex); s.t(x2, y2+h2+3, 'D  Engine halls, plan at deck 23', 11, w='bold')
    for g in ENG: draw(ex, T2(g.buffer(.6, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ex, T2(g), WELLC, INK, .3, 1.7)
    draw(ex, T2(GAL), GALC, INK, .15, 1.8); [draw(ex, T2(g), '#f3e0dc', INK, .15, 1.9) for g in THR]; [draw(ex, T2(g), HALLC, INK, .2, 3) for g in PASS]; [draw(ex, T2(g), 'w', INK, .13, 2) for g in STR]
    for q in (1, -1): U.put(*t2((q*AX, -419)), ['Thruster'], 7, bg=None); U.put(*t2((q*58, -404)) if False else t2((q*61, -399)), ['Open to', f'{EF:+.0f}'], 6.5, bg=None); U.put(*t2((q*45, (GF+EYB)/2)), ['Gallery'], 6.5, 90, bg=None)
    U.put(*t2((0, ECY-6.5)), ['Passage'], 6.5, bg=None); U.put(EYB+9, 0, ['Reactor', 'hall'], 6.5, bg=None); adim(ex, (EYA, EX1), (EYB, EX1), 5, 7) if False else adim(ex, (EYA, -EX1), (EYB, -EX1), -9, 7); adim(ex, (EYA, -EX1), (EYA, -EX0), 4, 7); adim(ex, (EYA, EX0), (EYA, EX1), 4, 7)
    lo2 = EF-2; h3 = (EC-EF+4)*k; w3 = 280; fx = s.view(395, 420, w3, h3, -EX1+8 if False else -70, lo2, sc) if False else None
    k6 = 1000/600; w3 = (2*EX1+4)*k6; h3 = (EC-EF+4)*k6; x3 = 412; y3 = 436; fx = s.view(x3, y3, w3, h3, -EX1-2, lo2, 600); s.t(x3, y3+h3+3, 'E  Cross section at y = -407, looking to the bow, 1:600', 11, w='bold')
    for q in (1, -1): b_ = box(min(q*EX0, q*EX1), EF, max(q*EX0, q*EX1), EC); shell(fx, b_); draw(fx, b_, 'w', INK, .25, 3.1); fx.add_patch(plt.Circle((q*AX, AZ), 10, fc='#f3e0dc', ec=INK, lw=.6, zorder=3.3)); [draw(fx, box(min(q*a, q*b), -.3, max(q*a, q*b), 0), '#59656f', 'none', 0, 3.4) for a, b in ((EX0, BI), (BO, EX1))]; label(fx, q*AX, AZ, 'Thruster', 2); label(fx, q*AX, 23, f'Engine hall {1 if q > 0 else 2}', 2.2)
    adim(fx, (EX1-6, EF), (EX1-6, 0), 1, 7); adim(fx, (EX1-6, 0), (EX1-6, EC), 1, 7); fx.plot([0, 0], [lo2, EC+2], c='#b0392b', lw=.5, ls=(0, (12, 4, 2, 4)), zorder=2)
    gx = s.view(412, 296, w2, h3*600/500, EYA-4, lo2, sc); s.t(412, 296+h3*1.2+3, 'F  Long section at x = 12, bow to the right', 11, w='bold'); b_ = box(EYA, EF, EYB, EC); shell(gx, b_); draw(gx, b_, 'w', INK, .25, 3.1); draw(gx, box(EYA+.4, -.3, SB-1.6, 0), '#59656f', 'none', 0, 3.4); draw(gx, box(SA, -.3, EYB, 0), '#59656f', 'none', 0, 3.4); gx.plot(*zip(*[(SB if i % 2 else SA, EF/FLIGHTS*i) for i in range(FLIGHTS+1)]), c=INK, lw=1.2, zorder=3.6); label(gx, -414, 14, 'Engine hall', 2.2); leader(gx, (-400, -14), (-417, -14), 'Stairs', 1.9); [draw(gx, box(EYB, 0, R_['y0'], 2.6), HALLC, INK, .15, 3.2)]; adim(gx, (EYA+3, EF), (EYA+3, 0), 0.01+1, 7)
    L = B.WALK_MAX; RT.draw_safe(ax, T, ('cargo',), fs=6.5, level=True); RT.draw_safe(ex, U, ('engine',), fs=6.5, level=True); __import__('arch_gates').draw_new(ex, U, 'engine'); Q = {n: RT.hall(*v) for n, v in WAYS_.items()}; RT.dot(ax, T, Q['Cargo hold, floor']); s.table(292, 206, RT.COLS, RT.rows(WAYS_.items()), 7, head='Ways out')
    s.notes(['#Cargo hold', f'Floor {F:+.2f}, one level above deck 23, roof at {C:+.2f}. Four wells go down to {W_:+.2f}, the floor of deck 24. The roof slopes in over the last {CH:.0f} m. Frames every {(YB-YA)/NB:.1f} m.', f'Two ways in from the main corridor of deck 23, at y {WY:.1f}. A ramp on each side rises {F:.0f} m in {RX1-RX0:.0f} m, that is {pct:.1f}%.'+(' Fine for tugs, too steep for a wheelchair (8.3%).' if pct > 8.33 else ''), f'The main corridor runs under the hold floor. Its services reach {max(v[3] for v in B.LANES.values()):.2f}, the floor plate starts at {F-SLAB:.2f}.', '#Cargo, side to side', 'Weight times distance from the middle: port and starboard may differ by 250,000 t m at most, set S. That is 3,000 t in the containers at x 83, or 5,500 t at x 45. Sign beside the loading table: PORT AND STARBOARD THE SAME. DIFFERENCE AT MOST 250,000 t m.', '#Engine halls', f'Floor {EF:+.0f}, roof {EC:+.0f}, gallery at deck 23. The front end of one main thruster stands in each hall. The thruster axis is {AX:.0f} m from the centre line, at {AZ:+.0f} m.', f'Each hall has a door to the reactor hall. A passage at y {ECY:.1f} joins the two halls.', '#Ways out', f"The cargo hold has two ways to the main corridor, at the ramps, and {len(RT.refuges(('cargo',)))} refuges, two of them in the wells. Stairs are up to {Q['Cargo hold, floor']['stair']:.0f} m away.", f"Each engine hall has a door to stairs L at the gallery and one at its floor, a door to the reactor hall, and {len(RT.refuges(('engine',)))//2} refuges. So a fire in the reactor hall does not shut people in.", 'With the passages through the deep walls, S-157, the port hall would reach 61.5 m. New refuges R143 and R144 on the floor at the inner walls, cabins for 4, bring it to 52.5 m: decided, built in the ship model with 3d9ab67, not in the one of this sheet, A-617.', f"With the refuges nobody is more than {max(q['safe'] for q in Q.values()):.0f} m from safety, limit {L:.0f} m.", RT.NOTE, 'No number of people is given for these halls in the design basis.', '#Source', 'Sizes: source/halls.py, build_cargo_hold.py and build_engine_hall.py of the 3D model.'], size=7.6, width=62)
    s.key([(FLOORC, INK, None, 'Floor'), (WELLC, INK, None, 'Deeper floor: wells, engine hall'), (GALC, INK, None, 'Gallery at deck 23'), ('#f3e0dc', INK, None, 'Thruster, outline'), (HALLC, INK, None, 'Corridor or passage'), ('w', '#c0392b', None, 'Way in'), ('#f6dff2', '#b0189a', None, 'Refuge, new, not in this model'), *RT.KEYS()], 262); s.bar(36, 22, sc); s.save(pdf)
def spaces(ax, y, along, lim, z0, z1, T):
    """the big spaces of space_plan.json in a section, except the garden, which has its own drawing"""
    x0, x1 = lim; ln = LineString([(y, -600), (y, 600)] if along else [(-600, y), (600, y)]); COL = {'hall': '#fbfaf5', 'tank': '#dbeaf4', 'plant': '#ece6d8'}; out = []
    for q in json.load(open(f'{G.SRC}/space_plan.json')):
        if q['name'] == 'Garden': continue
        g = Polygon(q['outline'], q['holes']).intersection(ln)
        for p in getattr(g, 'geoms', [g]):
            if p.is_empty or p.length < .5: continue
            a, b = sorted((p.bounds[int(along)], p.bounds[2+int(along)])); a, b, lo, hi = max(a, x0), min(b, x1), max(q['floor'], z0), min(q['top'], z1)
            if b-a > .5 and hi-lo > .5: draw(ax, box(a, lo, b, hi), COL[q['kind']], INK, .3 if q['built'] else .18, 1.6, **({} if q['built'] else dict(ls=(0, (6, 3))))); out.append((a, b, lo, hi, q))
    import arch_fab as FB; FB.section(ax, ln, int(along), x0, x1, z0, z1)
    ST.section(ax, ln, int(along), x0, x1, z0, z1); import arch_veh as VE; g = VE.ROAD.intersection(ln)
    if not g.is_empty and g.length > .5:
        a, b = (g.bounds[int(along)], g.bounds[2+int(along)]); a, b, lo, hi = max(a, x0), min(b, x1), max(VE.F, z0), min(VE.CZ, z1)
        if b-a > .5 and hi-lo > .5: draw(ax, box(a, lo, b, hi), COL['hall'], INK, .3, 1.6); out.append((a, b, lo, hi, dict(name='Road, vehicle hold', floor=VE.F, top=VE.CZ)))
    return out
def space_tags(ax, out, T, blocks):
    n = 0
    for a, b, lo, hi, q in sorted(out, key=lambda v: (v[1]-v[0])*(v[3]-v[2])):
        done = False
        for l in ([q['name'], f"{q['floor']:+.0f} to {q['top']:+.0f}"], [*P.wrap(q['name']), f"{q['floor']:+.0f} to {q['top']:+.0f}"], P.wrap(q['name'])):
            for an in (0, 90):
                for v in (.5, .3, .7, .15, .85):
                    for u in (.5, .3, .7, .15, .85):
                        p = (a+(b-a)*u, lo+(hi-lo)*v); g = tbox(*p, l, 6.5, an, ax.mm, .3)
                        if not done and box(a, lo, b, hi).contains(g) and T.free(g) and not blocks.intersects(g): T.put(*p, l, 6.5, an, INK, None); done = True
        n += not done
    return n
def beyond(ax, x, x0, x1):
    """long section between the wells: their outline behind the cut"""
    if abs(x) < X0 and x0 < YA < x1:
        for a, b in ((A0, S0), (S1, B1)): frame_line(ax, box(a, W_, b, F), z=5)
def jobs(): return [('A-272', sheet_, ('A-272',))]
