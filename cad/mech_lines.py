"""Two lines that leave the hull, sheet M-245: the sodium pipes from the four turbine generators to the flat radiator, and the hydrogen vent of the fuel cells. pipes() is the one source for sheet, schedule, checks and 3D routes."""
import csv, functools, json, math, os, re, numpy as np; from sheet import *; import geom as G, mech_plant as MP, mech_model as MM, mech_rooms as MR, mech_cold as CO, mech_ext as XT, mech_fuel as FU; from mech_draw import *; from mech_plan import fmt; from mech_plant import N
from shapely.geometry import MultiPoint
# ---------------------------------------------------------------- sodium
GEN = {'06RS07': ('SSTG-A1', 1, 21.4, (-309.16, -310.76)), '06RP07': ('SSTG-B1', -1, 20.8, (-293.17, -291.57)), '06RS04': ('SSTG-A2', 1, 23.7, (-366.71, -368.31)), '06RP04': ('SSTG-B2', -1, 23.1, (-350.72, -349.12))}      # room: (set, side, x of the machine, y of flow and return, each in the middle between two hull frames)
Z_NA, Z_ROOF, X_H, OFF, JACKET, HOLE = 71.20, 84.6, 3.5, .75, .42, .50       # m: middle of the pipes in the room, roof, wall of the radiator housing, distance to the hull, outside of the jacket, sleeve in the hull
V_NA, NU_NA, HOLD, K_INS, T_OUT_ = 3., 3.3e-7, 120., .05, -50.             # m/s; m2/s at 270 degC; degC at which a standing loop is held, sodium melts at 98; W/mK; degC outside, assumed
EXP = 17.5e-6                                                         # 1/K, stainless steel
@functools.lru_cache(None)
def hull_x(z, y, sx):
    """outer skin at the height z; geom.hull cuts the model 1.7 m over the level it is given"""
    g = G.hull(z-1.7).boundary.intersection(LineString([(sx*10, y), (sx*40, y)])); return max(abs(p.x) for p in getattr(g, 'geoms', [g]))
def way(rm, i):
    """points of the flow (0) or return (1) of one set: machine, sleeve, up along the hull, over the roof into the housing"""
    _, sx, x, ys = GEN[rm]; y = ys[i]; a, b = hull_x(Z_NA, y, sx), hull_x(79.5, y, sx); k = (b-a)/(79.5-Z_NA); zt = Z_ROOF+OFF; return [(sx*x, y, Z_NA), (sx*(a+OFF), y, Z_NA), (sx*(a+OFF+k*(zt-Z_NA)), y, zt), (sx*(X_H-.6), y, zt)]
leng = lambda P: sum(math.dist(a, b) for a, b in zip(P, P[1:]))
@functools.lru_cache(None)
def sodium():
    e = open(f'{HERE}/elec_model.py').read(); h = re.search(r'HX = P\(.*?cp=([\d.]+), dt=([\d.]+), rho=([\d.]+), dp=([\d.]+)', e); g = CO.gen_radiator(); s = N(cp=float(h.group(1)), dt=float(h.group(2)), rho=float(h.group(3)), dp=float(h.group(4)), g=g, run=3)
    s.kw = g.q/s.run; s.q = s.kw/(s.cp*s.dt)/s.rho*1000; s.p = next(p for p in MM.PIPES if p[0].startswith('DN') and MM.pipe_dp(s.q, p[1], NU_NA)[0] <= V_NA); s.v, r = MM.pipe_dp(s.q, s.p[1], NU_NA); s.L = {k: leng(way(k, 0)) for k in GEN}; s.Lmax = max(s.L.values()); s.loss = 2*s.Lmax*1.5*r*s.rho/1000/100000
    s.wm = 2*math.pi*K_INS*(HOLD-T_OUT_)/math.log(JACKET*1000/s.p[2]); s.hold = 2*s.Lmax*s.wm/1000; s.vol = sum(2*l for l in s.L.values())*math.pi*(s.p[1]/2000)**2; s.grow = EXP*(g.hot-20)*(Z_ROOF-Z_NA)*1000; return s
# ---------------------------------------------------------------- hydrogen vent
Z_V, V_O, V_I, U_X, U_OUT, V_END, Z_MOD = 3.30, 5.60, 1.01, 11.35, 6.39, 7.75, 2.20      # over the floor, along the outer row, along the inner row, crossing, way out, end outside, port of a module
PORT = {'24EP07': [(-10.66+1.3*i, 5.6) for i in range(16)]+[(2.54+1.3*i, 1.01) for i in range(6)]+[(11.16, 1.02), (11.15, 2.32)], '24ES07': [(-11.5+1.3*i, 5.6) for i in range(16)]+[(3.38+1.3*i, 1.01) for i in range(6)]+[(11.16, 1.86), (11.15, 3.16)]}      # vent of each module, from the solids of the machinery
LHV, P_BACK, T_V, R_H2, PURGE, MACH = 33.33, 110e3, 343., 4124., .01, .10       # kWh/kg; Pa abs. held by the spring valve; K; J/kgK; share of the hydrogen that is let out in use, assumed; share of the speed of sound
def spot(rm):
    """room coordinates of both rooms as mirror images: u along the wall towards aft, v from the door into the room -> function (u, v, height) -> ship"""
    D = MP.design(); r = D.byid[rm]; _, p, n, a, _ = MR.frame(r); a = a if a[1] < 0 else -a; return lambda u, v, h=0.: (*map(float, p+a*u+n*v), r.deck.z+h)
@functools.lru_cache(None)
def vent():
    f = MP.design().fuel; kw = max(float(r['kW rated']) for r in FU.read_('E_fuel_cells.csv')); v = N(kw=kw, full=kw/FU.FC_EFF/LHV); v.rho = P_BACK/R_H2/T_V; v.q = v.full/3600/v.rho; v.c = math.sqrt(1.41*R_H2*T_V); v.L = 2*(U_X+11.5)+V_END; import mech_feeds as FE; v.p, v.v, v.dp = FE.gas(v.q, v.rho, v.L, MACH*v.c, 10e3); v.use = v.full*PURGE; v.d = MM.PIPE_OD[v.p]; return v
def pipes():
    """[(tag, system, points, diameter)]"""
    o = []; s, v = sodium(), vent()
    for rm, (t, sx, x, ys) in GEN.items(): o += [('NAL-'+t[5:], ('sodium hot', 'sodium cold')[i], way(rm, i), JACKET) for i in (0, 1)]
    for i, rm in enumerate(FU.FC_ROOMS):
        P, t = spot(rm), f'HYV-24-{i+1}'; add = lambda L, d: o.append((t, 'hydrogen vent', [P(*q) for q in L], d)); add([(-11.5, V_O, Z_V), (U_X, V_O, Z_V)], v.d); add([(2.4, V_I, Z_V), (U_X, V_I, Z_V), (U_X, V_O, Z_V)], v.d); add([(U_OUT, V_O, Z_V), (U_OUT, V_END, Z_V)], v.d)
        for u, w in PORT[rm]:
            add([(u, w, Z_MOD), (u, w, Z_V)], .027)
            if V_I+.1 < w < V_O-.1: add([(u, w, Z_V), (U_X, w, Z_V)], .027)
    return o
def runs(run): return [run(nm, tag, pts, dia=d) for tag, nm, pts, d in pipes()]
def seg(a, b, c, d):
    """smallest distance of two pieces"""
    p, q, r = np.subtract(b, a), np.subtract(d, c), np.subtract(a, c); A, E_, f = p@p, q@q, q@r; c1, b1 = p@r, p@q; den = A*E_-b1*b1; cl = lambda v: min(1., max(0., v)); s = cl((b1*f-c1*E_)/den) if A > 1e-12 and den > 1e-9 else 0.; t = (b1*s+f)/E_ if E_ > 1e-12 else 0.
    if not 0 <= t <= 1: t = cl(t); s = cl((t*b1-c1)/A) if A > 1e-12 else 0.
    return float(np.linalg.norm(np.array(a)+p*s-np.array(c)-q*t))
def hits():
    """overlaps over 5 mm with the runs of all sets, structure included. The hull frames stand beside the sleeves, so they count"""
    new = [(t, nm, np.array(a, float), np.array(b, float), d) for t, nm, P, d in pipes() for a, b in zip(P, P[1:])]; bad = []; mine = {t for t, *_ in new}
    lo, hi = np.array([np.minimum(a, b)-d/2 for *_, a, b, d in new]), np.array([np.maximum(a, b)+d/2 for *_, a, b, d in new])
    for S_ in 'MPFETS':
        f = f'{HERE}/routes/{S_}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            if S_ == 'M' and (q['tag'] in mine or q['tag'] == 'HXF-24-5'): continue
            P = np.array(q['pts'], float); d = q.get('d'); w, h = (d, d) if d else (q.get('w') or .05, q.get('h') or .05)
            for a, b in zip(P, P[1:]):
                R_ = max(w, h)/2; k = ((lo < np.maximum(a, b)+R_) & (hi > np.minimum(a, b)-R_)).all(1)
                for i in np.nonzero(k)[0]:
                    t, nm, p, r, d_ = new[i]; g = seg(p, r, a, b)-d_/2-(min(w, h) if S_ != 'S' else w)/2
                    if g < -.005: bad.append((round(g*1000), t, S_, q['sys'], q['tag'], [round(float(x), 2) for x in (*a, *b)]))
    return bad
def ext_hits():
    """the extract units of both fuel cell rooms, at the place they have now, against the vent pipes and the modules"""
    D = MP.design(); bad = []
    for x in D.h2:
        if x.use != 'fuel cell': continue
        g = XT.place(D, x); P = spot(x.room); own = [q for q in XT.runs(N(h2=[x], byid=D.byid), lambda n, t, p, w, h: (p, w, h))]
        for t, nm, L, d in pipes():
            if not t.startswith('HYV'): continue
            for a, b in zip(L, L[1:]):
                for p, w, h in own:
                    for c, e in zip(p, p[1:]):
                        r = seg(a, b, c, e)-d/2-min(w, h)/2
                        if r < 0 and (abs(c[2]-e[2]) > .01 or abs(a[2]-c[2]) < h/2+d/2 or abs(a[2]-b[2]) > .01): bad.append((x.tag, t, round(r*1000)))
        for u, v in PORT[x.room]:
            m = Point(P(u, v)[:2])
            if g.body.distance(m) < .45 or Point(g.P(g.uo, g.yu)).distance(m) < .45+g.wo/2: bad.append((x.tag, 'module at', round(u, 1), round(v, 1)))
    return bad
def sleeves():
    o = [(f'{t}-{n}', DK[68.].no if 68. in DK else 6, rm, f'{sx*hull_x(Z_NA, y, sx):.2f}', f'{y:.2f}', f'{Z_NA:.2f}', f'{HOLE*1000:.0f}', f'Sodium, {sodium().p[0]} in a jacket of {JACKET*1000:.0f}, bellows') for rm, (g_, sx, x, ys) in GEN.items() for t in ('NAL-'+g_[5:],) for n, y in zip(('hot', 'cold'), ys)]
    for i, rm in enumerate(FU.FC_ROOMS): x, y, z = spot(rm)(U_OUT, 6.7, Z_V); o.append((f'HYV-24-{i+1}', 24, rm, f'{x:.2f}', f'{y:.2f}', f'{z:.2f}', '150', f'Hydrogen vent {vent().p}, arrester outside'))
    import mech_sodium as SO; return o+SO.sleeves()
def check(D):
    s, v = sodium(), vent(); h, e = hits(), ext_hits(); fr = []
    for rm, (_, sx, x, ys) in GEN.items():
        for y in ys:
            for q in json.load(open(f'{HERE}/routes/S.json')):
                if q['sys'].startswith('Hull frame') and q['pts'][0][0]*sx > 0 and min(p[2] for p in q['pts']) < Z_NA < max(p[2] for p in q['pts']):
                    a, b = map(np.array, q['pts'][:2]); p = a+(b-a)*(Z_NA-a[2])/(b[2]-a[2])
                    if abs(p[1]-y) < 3: fr.append(abs(p[1]-y)-q['w']/2-HOLE/2)
    pl = {x.room: XT.place(D, x) for x in D.h2 if x.use == 'fuel cell'}; a, b = (pl[r].body.centroid for r in FU.FC_ROOMS)
    return [('Sodium pipes and hydrogen vents clear the runs of all sets, frames and beams', not h, f'{len(pipes())} pieces {h[:5] or ""}'), ('Extract units of the fuel cell rooms clear modules and vents', not e, str(e[:5] or '')), ('Extract units of the two fuel cell rooms are mirror images', math.dist((-a.x, a.y), (b.x, b.y)) < .02, f'{a.x:.2f}, {a.y:.2f} and {b.x:.2f}, {b.y:.2f}'), ('Sodium sleeves stand between two hull frames', min(fr) > .20, '8 sleeves, '+f' {min(fr)*1000:.0f} mm to the nearest frame'),
            ('Sodium: speed of the largest set', s.v <= V_NA, f'{s.kw/1000:.1f} MW, {s.q:.0f} L/s, {s.p[0]}, {s.v:.1f} m/s, {s.loss:.2f} bar'), ('Hydrogen vent: full flow of a unit under a tenth of the speed of sound', v.v <= MACH*v.c, f'{v.full:.0f} kg/h, {v.p}, {v.v:.0f} m/s, {v.dp/1000:.1f} kPa')]
def open_points():
    s, v = sodium(), vent(); return [('Working fluid of the turbine generators', f'Open. Helium and xenon with 1,500 K at the turbine are recommended for {100*s.g.eff:.0f} %; steam gives 22 % only. The heat of {s.g.q/1000:.1f} MW, the sodium loop and the flat radiator stay the same. No pipe of the working fluid is drawn', 'Owner'),
        ('Sodium and water in the generator rooms', f'Sodium burns with water. The rooms {", ".join(GEN)} have no water pipe of this set any more: fan coils and generator cooler stand next door, M-246. Set F takes the sprinklers out and uses argon, set P has to take its condensate, drain and water pipes out', 'Plumbing, fire protection'),
        ('A sodium loop that stands still', f'Sodium melts at 98 degC. To hold one loop at {HOLD:.0f} degC takes {s.hold:.1f} kW. The running sets give this heat through a small bypass, so no power is asked for. For the first start all four loops need {4*s.hold:.0f} kW of heating, not on the lists', 'Electrical, reactor designer'),
        ('Sleeves of M-245 in the hull', f'Eight of {HOLE*1000:.0f} mm for sodium, two of 150 mm for hydrogen and four of 300 mm for the overpressure outlets, schedules/mech_hull_sleeves.csv', 'Structure'),
        ('Hydrogen that the fuel cells let out', f'{100*PURGE:.0f} % of the use is assumed, {v.use:.1f} kg/h a unit. It is moist: the end of the pipe must stay warm, a branch of the cell water does this', 'Maker of the fuel cells')]
HOTC, COLC, H2C = '#c2410c', '#8a5a00', '#7a5a96'
def lines_sheet(no, pdf):
    D = MP.design(); s_, v = sodium(), vent(); g = s_.g; s = Sheet(no, 'Sodium pipes of the generators, hydrogen vents', 'As shown', 'Two lines that leave the hull: deck 6 aft to the flat radiator, deck 24 to space', where=[(D.byid[r].deck.z, D.byid[r].fp) for r in (*GEN, *FU.FC_ROOMS)]); X = lambda x, y: t2((x, y)); O = pipes(); col = {'sodium hot': HOTC, 'sodium cold': COLC, 'hydrogen vent': H2C}
    # 1 plan
    s.t(24, 558, '1  Deck 6 aft and the roof above, 1:500', 10, w='bold'); a = s.view(24, 412, 312, 138, -432, -34.5, 500, z=68.); draw(a, T2(G.hull(68.).intersection(box(-40, -440, 40, -240))), '#f3f5f7', FIRE, .5, 1)
    for rm, (t, sx, x, ys) in GEN.items(): r = D.byid[rm]; draw(a, T2(r.fp), '#fffdf4', INK, .4, 2); c = r.fp.centroid; draw(a, T2(box(sx*x-1.1, max(ys)-3.4 if 0 else c.y-3.4, sx*x+1.1, c.y+3.4)), '#d8dde2', INK, .3, 3); leader(a, X(sx*(x-1), c.y+4), X(sx*12.5, c.y+(11 if c.y > -330 else 11)), f'{t}, room {rm}', 2., INK, 'left')
    F = eval(re.search(r'FIN = (dict\(.*?\))', open(f'{HERE}/../source/flight.py').read()).group(1)); draw(a, T2(box(-X_H, F['y0']-1.5, X_H, F['y1']+1.5)), '#dfe4e8', INK, .4, 4); line(a, [X(0, F['y0']), X(0, F['y1'])], INK, 1.2, 5); label(a, *X(1.9, -356), 'housing on the roof, flat radiator above it', 2.)
    for t, nm, P, d in O:
        if t.startswith('NAL'): line(a, [X(*p[:2]) for p in P], col[nm], .6, 7)
    s.bar(24, 402, 500); s.bow(100, 403)
    # 2 section
    rm = '06RS07'; t, sx, x, ys = GEN[rm]; y = ys[0]; s.t(356, 558, f'2  Section at y {y:.1f}, looking forward: {t}, 1:200', 10, w='bold'); a = s.view(356, 390, 170, 160, -.5, 66.5, 200, kind='section'); hx = lambda z: hull_x(z, y, sx); zz = (68., 79.5); k = (hx(79.5)-hx(Z_NA))/(79.5-Z_NA); hz = lambda q: hx(Z_NA)+k*(q-Z_NA); sk = [(hz(q), q) for q in (66.5, *zz)]+[(hz(Z_ROOF), Z_ROOF), (X_H, Z_ROOF), (X_H, 93.3), (-.5, 93.3)]; line(a, sk, FIRE, 1., 5)
    for q in (68., 72., 76., 80.): draw(a, box(-.5, q-.28, hz(min(q, 79.5))-.1, q), '#c9d0d6', INK, .25, 3); label(a, 1.6, q+.9, f'deck {DK[q].no}' if q in DK else f'{q:.0f} m', 2.)
    r = D.byid[rm]; b = r.fp.intersection(box(-60, y-.05, 60, y+.05)).bounds; draw(a, box(b[0], 68, b[2], 71.72), '#fffdf4', INK, .4, 3.2); draw(a, box(x-1.1, 68, x+1.1, 70.6), '#d8dde2', INK, .35, 4); label(a, x, 69.3, t, 2.); draw(a, box(-.2, 94, .2, 99), INK, INK, .3, 4)
    P = way(rm, 0); Q = [(p[0], p[2]) for p in P]; draw(a, LineString(Q).buffer(JACKET/2, join_style=2, cap_style=2), '#fde3d0', HOTC, .35, 6); line(a, Q, HOTC, .7, 7); line(a, [(x, 70.6), (x, Z_NA)], HOTC, .7, 7); w = hx(Z_NA); draw(a, box(w-.35, Z_NA-HOLE/2, w+.2, Z_NA+HOLE/2), 'none', FIRE, .5, 8)
    leader(a, (w, Z_NA-.2), (w+1.6, 67.6), f'sleeve {HOLE*1000:.0f} mm\nwith bellows', 2., FIRE, 'left'); leader(a, (x, 70.9), (13.2, 70.6), 'gas cooler on\nthe machine', 2., INK, 'right'); leader(a, Q[2], (22.6, 88.6), f'{s_.p[0]} in a jacket of {JACKET*1000:.0f} mm,\nhot and cold {abs(ys[0]-ys[1]):.1f} m apart', 2., HOTC, 'left'); leader(a, (3., 92), (6.2, 94.6), 'pumps, valves and\nheaders of set E', 2., INK, 'left'); leader(a, (hz(76.9), 76.9), (27.2, 78.2), 'hull', 2., FIRE, 'left'); s.bar(356, 380, 200)
    # 3 fuel cell room
    rm = FU.FC_ROOMS[0]; r = D.byid[rm]; P = spot(rm); s.t(24, 384, f'3  Fuel cell room {rm}, deck 24, 1:125. {FU.FC_ROOMS[1]} is its mirror but for the pitch of the modules', 10, w='bold'); z = r.deck.z; B = T2(r.fp).bounds; a = s.view(24, 236, 236, 140, B[0]-2.2, B[1]-2.6, 125, z=z); draw(a, T2(r.fp), '#fffdf4', INK, .5, 2); hb = G.hull(z+Z_V-1.7).boundary.intersection(r.fp.buffer(3.)); [line(a, [X(*c) for c in q.coords], FIRE, 1., 3) for q in getattr(hb, 'geoms', [hb]) if q.geom_type == 'LineString']; ang = np.array(P(1, 0)[:2])-P(0, 0)[:2]
    for u, w in PORT[rm]:
        dx, dy = (1.21, .74) if u < 11.1 else (.74, 1.21); q = MultiPoint([P(u+i*dx/2-(.45 if u < 11.1 else 0), w+(.30 if w > 5 else -.31 if u < 11.1 else .45)+j*dy/2)[:2] for i in (-1, 1) for j in (-1, 1)]).convex_hull; draw(a, T2(q.intersection(r.fp.buffer(-.05))), '#e4e9ee', INK, .25, 3)
    x_ = next(q for q in D.h2 if q.room == rm); g_ = XT.place(D, x_); draw(a, T2(g_.body), '#e8d5f0', '#7b1fa2', .5, 5); [draw(a, T2(LineString([p[:2] for p in L]).buffer(w/2, cap_style=3)), '#f3e8f7', '#7b1fa2', .25, 4) for L, w in [(g_.up, g_.w0)]+[(m, g_.wa) for m in g_.arm]]
    for t, nm, L, d in O:
        if t == 'HYV-24-1' and d > .05: line(a, [X(*p[:2]) for p in L], H2C, .8, 8)
        elif t == 'HYV-24-1' and abs(L[0][2]-L[1][2]) > .1: draw(a, T2(Point(L[0][:2]).buffer(.07)), 'w', H2C, .4, 8.5)
    draw(a, T2(LineString([P(U_OUT, V_END-.35)[:2], P(U_OUT, V_END+.05)[:2]]).buffer(.17, cap_style=2)), H2C, H2C, .3, 9); L_ = lambda u, w: X(*P(u, w)[:2]); leader(a, L_(U_OUT, V_END), L_(1.6, 8.6), f'flame arrester, sleeve 150 mm', 2., H2C); leader(a, L_(g_.uo*0-2.2, .8), L_(-4.6, -1.5), f'{XT.unit(x_)}, moved to\nthis side of the door', 2., '#7b1fa2'); leader(a, L_(8.2, V_I), L_(8.8, -1.6), f'vent {v.p}, {Z_V:.2f} m\nover the floor', 2., H2C); leader(a, L_(-7.6, 3.41), L_(-7., 1.9), 'extract duct', 2., '#7b1fa2'); s.bar(24, 226, 125)
    # 4 diagram
    s.t(290, 366, '4  Hydrogen vent of one unit', 10, w='bold'); d = Dia(s); y = 312; d.line([(520, 252), (520, 354)], FIRE, .8, '-.'); d.text(516, 350, 'room', 6.6, FIRE, ha='right'); d.text(524, 350, 'space', 6.6, FIRE, ha='left')
    for i, m in enumerate(('module 1', 'module 2', 'module 24')): xx = 300+i*52; d.box(xx, 254, 40, 26, m, INK, '#fffdf4', .5, 6.6); d.line([(xx+20, 280), (xx+20, y)], H2C, .6, arrow=.85); d.valve(xx+20, 293, H2C, r=2.4, v=True, act='M'); i == 2 and d.text(xx-6, 267, '...', 9)
    d.line([(320, y), (572, y)], H2C, 1., arrow=.55); d.valve(488, y, H2C, r=3.); d.text(488, y+10, f'spring valve, holds\n{P_BACK/1000:.0f} kPa abs.', 6.4, H2C, va='bottom'); d.box(546, y-7, 22, 14, '', H2C, '#e9e2f1', .6); d.text(557, y+11, 'flame arrester', 6.4, H2C, va='bottom'); d.line([(457, y), (457, 276)], H2C, .5, arrow=.6); d.box(445, 256, 24, 20, 'drain\ntrap', INK, 'w', .4, 6.2); d.line([(490, 262), (557, 262), (557, y-7)], HHW, .5, arrow=.5); d.text(531, 256, 'cell water, 15x1', 6.2, HHW, va='top'); d.text(376, y+4, f'{v.p}, stainless steel, welded, falls to the trap', 6.6, H2C, va='bottom')
    # tables
    y1 = s.table(24, 208, [('Sodium, one set at full power', 128, 'l'), ('', 40, 'r')], [('Heat, a third of ' + f'{g.q/1000:.1f} MW', f'{s_.kw/1000:.1f} MW'), ('Hot / cold, degC', f'{g.hot:.0f} / {g.cold:.0f}'), ('Flow', f'{s_.q:.0f} L/s'), ('Pipe', s_.p[0]), ('Speed', f'{s_.v:.1f} m/s'), ('Longest way, one direction', f'{s_.Lmax:.0f} m'), ('Loss there and back, of ' + f'{s_.dp:.0f} bar', f'{s_.loss:.2f} bar'), ('Sodium in all eight pipes', f'{s_.vol:.1f} m3'), ('Growth on the way up, hot', f'{s_.grow:.0f} mm'), (f'To hold a loop at {HOLD:.0f} degC', f'{s_.hold:.1f} kW')], size=7.8, head='5  Sizes')
    y2 = s.table(214, 208, [('Hydrogen, one unit', 128, 'l'), ('', 40, 'r')], [('Rating', f'{v.kw:,.0f} kW'), ('Hydrogen at full power', f'{v.full:.0f} kg/h'), (f'Let out in use, {100*PURGE:.0f} %', f'{v.use:.1f} kg/h'), ('Design: a reducing valve sticks open', f'{v.full:.0f} kg/h'), ('Pipe', v.p), ('Speed then', f'{v.v:.0f} m/s'), ('A tenth of the speed of sound', f'{MACH*v.c:.0f} m/s'), ('Loss', f'{v.dp/1000:.1f} kPa')], size=7.8, head='6  Vent')
    R_ = sleeves(); s.table(404, 208, [('Sleeve', 38, 'l'), ('Deck', 16, 'c'), ('Room', 26, 'l'), ('x', 24, 'r'), ('y', 28, 'r'), ('Height z', 26, 'r'), ('mm', 18, 'r'), ('What passes', 92, 'l')], R_, size=7.4, head='7  Sleeves in the hull'); write_csv('mech_hull_sleeves', ['sleeve', 'deck', 'room', 'x', 'y', 'z', 'mm', 'what'], R_)
    wrap_text(s, 24, min(y1, y2)-12, ['#Sodium', f'Each set has its own pair, so a leak stops one set only. The pipe runs in a closed jacket: insulation and nitrogen, watched for leaks. It leaves the room through the hull between two frames, climbs outside and enters the pump housing on the roof. No sodium pipe passes another room. The bend at the roof takes the growth.', '#Working fluid', f'Open: helium and xenon at 1,500 K recommended. The sodium pipes and the {s_.g.q/1000:.1f} MW stay the same. No pipe of the working fluid is drawn.'], 360, 8.8, low=20)
    wrap_text(s, 404, 104, ['#Vent', 'The spring valve keeps space from sucking the cells dry. It also opens when a reducing valve fails. Outside there is no air; the arrester is for a dock with air around the ship.'], 262, 8.8, low=20)
    s.key([('line', HOTC, '-', 'Sodium, hot', .7), ('line', COLC, '-', 'Sodium, cold', .7), ('line', H2C, '-', 'Hydrogen vent', .8), ('line', FIRE, '-', 'Hull', 1.), ('#e8d5f0', '#7b1fa2', None, 'Extract unit and duct, M-503')], 566)
    s.notes(['#Status', 'Way and sizes. Tested against the runs of all sets, hull frames and beams.', '#Assumed', f'Sodium {V_NA:.0f} m/s at most, insulation {K_INS} W/mK, {T_OUT_:.0f} degC outside. Places of the vents of the modules: solid model of the machinery.', '#See', 'M-227 flat radiator. M-228 heat of the fuel cells. M-246 air and cooling of the generator rooms. M-503 extract units. Pumps and sodium loop: set E.', '#Open', 'Heat for the first start.', 'Sleeves: structure.'], 470); s.save(pdf)
if __name__ == '__main__':
    import sheet as K; K.load(); D = MP.design(); [print('ok ' if q[1] else 'NO ', q[0], '|', q[2]) for q in check(D)]; print(vars(vent())); print({k: v for k, v in vars(sodium()).items()}); [print(r) for r in sleeves()]
