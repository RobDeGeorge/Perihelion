"""The four generator rooms with sodium, sheet M-246: no water inside. Fan coils and the generator cooler stand in the store next door; two ducts and two oil pipes pass the wall. Drip tray, overpressure outlet. HOST (which store) is in mech_fuel.py"""
import csv, functools, json, math, numpy as np; from sheet import *; import mech_plant as MP, mech_model as MM, mech_fuel as FU, mech_lines as LI, mech_rooms as MR; from mech_draw import *; from mech_plan import fmt; from mech_plant import N, motor, PUMP_EFF; from shapely.geometry import MultiPoint
HOST = FU.HOST; OIL = dict(cp=2.0, rho=865., nu=1.4e-5, dt=10., mj=36., head=150.)     # kJ/kgK, kg/m3, m2/s at 45 degC, K, MJ of heat in a litre, kPa of the loop without pipes: mineral oil, assumed; sodium does not react with it
DW, DH, Z_D, Z_U, Z_O, V_OIL = 1.0, .30, 3.20, 2.60, 2.80, 1.5      # duct clear size m, its middle over the floor, underside of the fan coils, oil pipes, m/s at most
V_S, V_R, V_1, V_2, U_1, U_S, U_R = .78, 4.60, 1.95, 4.35, -1.07, -.42, -1.85   # m from the corridor wall: supply duct, return duct, middle of fan coil 1 and 2; m from the wall between the rooms (minus = store): fan coils, supply header, return header
TRAY_H, OPV, OPV_HOLE, OPV_N, P_OPEN, P_SHUT, P_WALL = .30, .02, .30, 'DN200', 150, 50, 250       # m, m2 (set F, F-228), sleeve m, Pa
V_O = (.32, .56); GAS = dict(zip(HOST, [f'GR-{r}' for r in HOST]))        # places of both oil pipes from the corridor wall; release panel of set F, one a room
@functools.lru_cache(None)
def frame(rm):
    """function (u, v, h) -> ship: u from the wall to the store into the room, v from the corridor wall towards the hull, h over the floor; length and depth of the room"""
    D = MP.design(); r, s = D.byid[rm], D.byid[HOST[rm]]; C = [np.array(c) for c in list(r.fp.minimum_rotated_rectangle.exterior.coords)[:4]]; near = sorted(C, key=lambda c: s.fp.distance(Point(c)))[:2]; o = min(near, key=lambda c: abs(c[0])); e = max(near, key=lambda c: abs(c[0])); f = min((c for c in C if not any(c is q for q in near)), key=lambda c: abs(c[0])); v, u = (e-o)/np.linalg.norm(e-o), (f-o)/np.linalg.norm(f-o)
    return N(P=lambda a, b, h=0.: (*map(float, o+u*a+v*b), r.deck.z+h), L=float(np.linalg.norm(f-o)), W=float(np.linalg.norm(e-o)), u=u, v=v, o=o, uv=lambda x, y: (float((np.array((x, y))-o)@u), float((np.array((x, y))-o)@v)), sx=1 if o[0] > 0 else -1)
def ports():
    """{room: [(x, y, z) of both flanges of the generator cooler]}, from the solid model of the machinery"""
    return {'06RS07': [(20.336, -308.792, 70.25), (20.318, -308.292, 70.25)], '06RP07': [(-19.798, -293.817, 70.25), (-19.816, -294.316, 70.25)], '06RS04': [(22.636, -366.342, 70.25), (22.618, -365.842, 70.25)], '06RP04': [(-22.098, -351.377, 70.25), (-22.116, -351.876, 70.25)]}
def quad(rm, a, b, c, d): P = frame(rm).P; return Polygon([P(*q)[:2] for q in ((a, c), (b, c), (b, d), (a, d))])
def units(rm):
    """the two fan coils in the store"""
    w = MM.FCU_SIZES[MP.design().rooms[rm].size][1]/2; return [quad(rm, U_1-.325, U_1+.325, v-w, v+w) for v in (V_1, V_2)]
def cooler(rm): return quad(rm, -3.75, -2.35, .10, .80)
@functools.lru_cache(None)
def size():
    D = MP.design(); q = D.rooms['06RP04']; f = D.fuel; s = N(kw=TW(f), n=q.n, air=q.unit_q*q.n, cool=q.cool); s.wq = s.kw/(4.18*7); s.oq = s.kw/(OIL['cp']*OIL['dt'])/OIL['rho']*1000; s.p = next(p for p in MM.PIPES if p[0].startswith('DN') and MM.pipe_dp(s.oq, p[1], OIL['nu'])[0] <= V_OIL); s.v, r = MM.pipe_dp(s.oq, s.p[1], OIL['nu'])
    s.L = {rm: LI.leng(oil(rm, 0)) for rm in HOST}; s.dp = OIL['head']+2*max(s.L.values())*1.5*r*OIL['rho']/1000/1000; s.pkw = s.oq*s.dp/1000/PUMP_EFF; s.motor = motor(s.pkw); s.lit = {rm: 2*l*math.pi*s.p[1]**2/4000+140. for rm, l in s.L.items()}; s.mj = max(s.lit.values())*OIL['mj']
    s.v_d = s.air/1000/(DW*DH); s.dpd = MM.duct_dp(s.air/1000, DW, DH) ; s.dpd = s.dpd[-1] if isinstance(s.dpd, tuple) else s.dpd; g = LI.sodium(); s.na = 2*g.Lmax*math.pi*(g.p[1]/2000)**2; s.tray = s.na/TRAY_H; return s
def TW(f): return FU.TO_WATER*f.gen_full
def oil(rm, i):
    F = frame(rm); q = ports()[rm][i]; u, v = F.uv(*q[:2]); return [F.P(-2.75-.6*i, V_O[i], 1.6), F.P(-2.75-.6*i, V_O[i], Z_O), F.P(u, V_O[i], Z_O), F.P(u, v, Z_O), F.P(u, v, q[2]-F.P(0, 0)[2])]
@functools.lru_cache(None)
def outlet(rm):
    """distance u of the overpressure outlet: end of the room away from the machine, 2 m from the sodium pipes, as far as possible from the hull frames -> (u, m to the nearest frame edge)"""
    F = frame(rm); na = [F.uv(LI.GEN[rm][1]*LI.GEN[rm][2], y)[0] for y in LI.GEN[rm][3]]; far = F.L if np.mean(na) < F.L/2 else 0.; z = F.P(0, 0, Z_D)[2]; fr = []
    for q in json.load(open(f'{HERE}/routes/S.json')):
        if q['sys'].startswith('Hull frame') and q['pts'][0][0]*F.sx > 0 and min(p[2] for p in q['pts']) < z < max(p[2] for p in q['pts']): a, b = map(np.array, q['pts'][:2]); fr.append(((a+(b-a)*(z-a[2])/(b[2]-a[2]))[1], q['w']/2))
    best = max((min(abs(F.P(u, F.W)[1]-y)-w-OPV_HOLE/2 for y, w in fr), -abs(u-far), u) for u in np.arange(max(1., far-4.5), min(F.L-1., far+4.5)+.01, .05) if min(abs(u-n) for n in na) > 2.6); return float(best[2]), float(best[0])
def out_pts(rm): F = frame(rm); u = outlet(rm)[0]; p = F.P(u, F.W-.75, Z_D); x = LI.hull_x(p[2], F.P(u, F.W)[1], F.sx); return [p, (F.sx*(x+.25), p[1], p[2])]
def tray(rm):
    F = frame(rm); m = np.mean([F.uv(LI.GEN[rm][1]*LI.GEN[rm][2], y)[0] for y in LI.GEN[rm][3]]); d = 3.0; l = size().tray/d; a = min(max(m-l/2, .1), F.L-l-.1); return (a, a+l, F.W-d-.05, F.W-.05)
def pipes():
    """[(tag, system, points, width, height)]; round pipes have height 0"""
    o = []; s = size(); zf = Z_D
    for rm in HOST:
        F = frame(rm); P = F.P; a = lambda t, nm, L, w, h=0.: o.append((t, nm, L, w, h)); I = 2*MM.INS_S
        a(f'FCU-{rm}-S', 'supply air', [P(U_S, V_S, zf), P(F.L-2.2, V_S, zf)], DW+I, DH+I); a(f'FCU-{rm}-S', 'supply air', [P(U_S, V_S-DW/2, zf), P(U_S, V_R-DW/2-.15, zf)], .60, DH+I)
        a(f'FCU-{rm}-R', 'return air', [P(U_R, V_R, zf), P(.80, V_R, zf)], DW, DH); a(f'FCU-{rm}-R', 'return air', [P(U_R, .55, zf), P(U_R, V_R+DW/2, zf)], .60, DH)
        [a(f'GCO-{rm[2:]}', ('oil flow', 'oil return')[i], oil(rm, i), s.p[2]/1000) for i in (0, 1)]; a(f'OPV-{rm}', 'overpressure outlet', out_pts(rm), .219)
    return o
def runs(run): return [run(nm, t, P, **(dict(w=w, h=h) if h else dict(dia=w))) for t, nm, P, w, h in pipes()]
def FSD(): return [(f'FSD-{rm}-{k}', rm, {'US': 'fan coils, supply', 'UR': 'fan coils, return'}[k], HOST[rm], '2', 'shut') for rm in HOST for k in ('US', 'UR')]
def loads():
    """rows for loads_M: one oil pump on duty and one standby a set"""
    s = size(); return [(f'GOP-{rm[2:]}-{k}', f'Oil pump of the cooler of generator {LI.GEN[rm][0]}'+(', standby' if k == 'B' else ''), HOST[rm], 6, round(s.pkw, 3), 480, 3, 'critical', 'A' if (frame(rm).sx > 0) == (k == 'A') else 'B', 'yes') for rm in HOST for k in 'AB']
def sleeves(): return [(f'OPV-{rm}', 6, rm, f'{out_pts(rm)[1][0]:.2f}', f'{out_pts(rm)[1][1]:.2f}', f'{out_pts(rm)[1][2]:.2f}', f'{OPV_HOLE*1000:.0f}', f'Overpressure outlet {OPV_N}, two valves, opening {OPV:g} m2') for rm in HOST]
def rect_hit(p, r, w, h, a, b, d, e):
    """depth of the overlap of two pieces, level ones as boxes, others by their distance"""
    if abs(p[2]-r[2]) < .01 and h:
        A = LineString([p[:2], r[:2]]).buffer(w/2, cap_style=2); lo, hi = p[2]-h/2, p[2]+h/2; B = LineString([a[:2], b[:2]]) if math.dist(a[:2], b[:2]) > .01 else LineString([a[:2], (a[0]+.01, a[1])]); B = B.buffer(d/2, cap_style=2); l2, h2 = min(a[2], b[2])-e/2, max(a[2], b[2])+e/2; v = min(hi, h2)-max(lo, l2); return v if v > 0 and A.intersection(B).area > 1e-4 else 0.
    return max(0., (w+min(d, e))/2-LI.seg(p, r, a, b))
def hits():
    """overlaps over 10 mm with the runs of all sets inside the eight rooms; sprinklers and water pipes that set P and F take out are counted apart"""
    O = pipes(); mine = {t for t, *_ in O}; bad, wet = [], []; Z = MP.design().byid[next(iter(HOST))].deck.z; box_ = {rm: unary([MP.design().byid[q].fp for q in (rm, HOST[rm])]).buffer(3.) for rm in HOST}
    new = [(t, nm, p, r, w, h) for t, nm, P, w, h in O for p, r in zip(P, P[1:])]
    for i, (t, nm, p, r, w, h) in enumerate(new):
        for t2_, n2, a, b, d, e in new[:i]:
            if t2_ == t or t[-6:] != t2_[-6:] and t.split('-')[1][-4:] != t2_.split('-')[1][-4:]: continue
            v = rect_hit(p, r, w, h, a, b, d, e or d)
            if v > .01: bad.append((round(v*1000), t, 'self', t2_, [round(x, 2) for x in (*p, *r)]))
    for S_ in 'MPFETS':
        f = f'{HERE}/routes/{S_}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            if S_ == 'M' and (q['tag'] in mine or q['tag'].startswith('CHW') or q['tag'].startswith('HHW') or q['tag'] == 'main'): continue
            pts = q['pts']
            if max(p[2] for p in pts) < Z-.3 or min(p[2] for p in pts) > Z+4 or min(p[1] for p in pts) > -280 or max(p[1] for p in pts) < -390: continue
            d, e = (q['d'], q['d']) if q.get('d') else (q.get('w') or .05, q.get('h') or .05)
            for a, b in zip(pts, pts[1:]):
                if max(a[2], b[2]) < Z-.3 or min(a[2], b[2]) > Z+4: continue
                ln = LineString([a[:2], b[:2]]) if math.dist(a[:2], b[:2]) > .01 else Point(a[:2])
                near = [rm for rm in HOST if box_[rm].intersects(ln)]
                if not near: continue
                for t, nm, p, r, w, h in new:
                    if t.replace('GCO-', 'FCU-06').split('-')[1] not in near: continue
                    v = rect_hit(p, r, w, h, a, b, d, e)
                    if v > .01: (wet if S_ == 'F' and 'sprinkler' in q['sys'] or S_ == 'P' and q['tag'][:3] == 'IV-' else bad).append((round(v*1000), t, S_, q['sys'], q['tag'], [round(float(x), 2) for x in (*a, *b)]))
    return bad, wet
def unary(L): from shapely.ops import unary_union; return unary_union(L)
def water_in(o=None):
    """water pipes of this set that end or run inside the four rooms"""
    D = MP.design(); bad = []; Z = D.byid[next(iter(HOST))].deck.z
    for q in o if o is not None else json.load(open(f'{HERE}/routes/M.json')):
        if 'water' not in q['sys'] and 'condens' not in q['sys']: continue
        for a, b in zip(q['pts'], q['pts'][1:]):
            if min(a[2], b[2]) < Z or max(a[2], b[2]) > Z+4: continue
            for rm in HOST:
                g = D.byid[rm].fp.buffer(-.05); ln = LineString([a[:2], b[:2]]) if math.dist(a[:2], b[:2]) > .001 else Point(a[:2])
                if g.intersects(ln): bad.append((rm, q['sys'], q['tag'], [round(v, 2) for v in (*a, *b)]))
    return bad
def check(D, routes=None):
    s = size(); h, wet = hits(); inn = [rm for rm in HOST if not all(D.byid[HOST[rm]].fp.buffer(.02).contains(g) for g in (*units(rm), cooler(rm)))]; own = [rm for rm in HOST if any(LineString([p[:2] for p in oil(rm, i)[:3]]).buffer(s.p[2]/2000+.05).intersects(g) for i in (0, 1) for g in units(rm)) or any(g.distance(u) < .05 for g in units(rm) for u in OWN(D, rm))]; fr = [outlet(rm)[1] for rm in HOST]; na = [min(abs(outlet(rm)[0]-frame(rm).uv(LI.GEN[rm][1]*LI.GEN[rm][2], y)[0]) for y in LI.GEN[rm][3]) for rm in HOST]; w = water_in(routes)
    return [('Sodium rooms: ducts and oil pipes clear the runs of all sets', not h, f'{len(pipes())} runs {h[:5] or ""}'), ('Sodium rooms: fan coils and cooler fit in the store next door', not inn and not own, f'{inn or ""} {own or ""}'), ('Sodium rooms: air speed in the ducts', s.v_d <= 5.5, f'{s.v_d:.1f} m/s, {s.dpd:.2f} Pa/m'), ('Sodium rooms: tray holds one loop', s.tray*TRAY_H >= s.na*.999, f'{s.tray:.1f} m2, {TRAY_H:g} m deep, {s.na:.2f} m3'), ('Overpressure outlets: 2 m from the sodium, clear of the hull frames', min(na) > 2.4 and min(fr) > .1, f'{min(na):.1f} m, {min(fr)*1000:.0f} mm')]
def OWN(D, rm): from mech_plan import lay_of; return lay_of(D, D.byid[HOST[rm]])['units'][:D.rooms[HOST[rm]].n]
def open_points():
    s = size(); return [('Water for the coolers of the generators', f'{s.wq:.1f} L/s of condenser water, {MM.size_pipe(s.wq)[0]}, to each of the stores {", ".join(HOST.values())}. The way from the chiller rooms of deck 6 is not drawn. The oil runs 4 K over the water, so the generator gets 4 K warmer than with water', 'Lead: next run; maker of the sets'),
        ('Lubricating oil of the turbine generators', f'About 94 kW a set, a first figure of the maker\'s solid model. A second exchanger in the cooler GCO can take it. Its {94/(4.18*7):.1f} L/s of water are not on the aft condenser water yet', 'Maker of the sets'),
        ('Oil in the sodium rooms', f'Up to {max(s.lit.values()):.0f} L of mineral oil a set, {s.mj/1000:.0f} GJ if it burns. It does not react with sodium, but a sodium fire can light it. The pump stops and two valves in the store shut on the sodium alarm', 'Fire protection')]
def summary(D): s = size(); return s
OILC, OPC = '#7a6a1f', '#a21caf'
def room_sheet(no, pdf):
    D = MP.design(); s_ = size(); rm = '06RS07'; F = frame(rm); P = F.P; r, h = D.byid[rm], D.byid[HOST[rm]]; q = D.rooms[rm]; g_ = LI.sodium(); s = Sheet(no, 'Generator rooms with sodium: air and cooling without water', 'As shown', f'Rooms {", ".join(HOST)}, deck 6 aft', where=[(D.byid[x].deck.z, D.byid[x].fp) for x in HOST]); X = lambda p: t2(p[:2]); Q = lambda *a: T2(quad(rm, *a))
    s.t(24, 558, f'1  Room {rm} with {HOST[rm]}, 1:75. {[k for k in HOST if frame(k).sx < 0 and D.byid[k].c.y > -330][0]} is alike with the machine at the bow end; deck height {r.h+.3:.1f} m', 10, w='bold'); B = T2(unary([r.fp, h.fp])).bounds; a = s.view(24, 400, 484, 148, B[0]-1.5, (B[1]+B[3])/2-5.6, 75, z=r.deck.z)
    draw(a, T2(G.hull(r.deck.z+1.5).intersection(unary([r.fp, h.fp]).buffer(3.5))), '#f7f8f9', FIRE, .5, 1); draw(a, T2(h.fp), '#f3f5f7', INK, .5, 2); draw(a, T2(r.fp), '#fffdf4', INK, .6, 2)
    draw(a, Q(*tray(rm)), '#f3d9c4', LI.HOTC, .5, 3); x0, ys = LI.GEN[rm][1]*LI.GEN[rm][2], LI.GEN[rm][3]; um = F.uv(x0, ys[0])[0]; e = F.W-.9; draw(a, Q(.05, 6.85, e-2.2, e), '#d8dde2', INK, .4, 4); label(a, *X(P(1.3, e-1.1)), LI.GEN[rm][0], 2.)
    for i, c in enumerate((LI.HOTC, LI.COLC)): line(a, [X(p) for p in LI.way(rm, i)[:2]], c, 1.2, 8)
    for t, nm, L, w, hh in pipes():
        if t.replace('GCO-', 'FCU-06').split('-')[1] != rm: continue
        if hh: draw(a, T2(LineString([p[:2] for p in L]).buffer(w/2, cap_style=2)), *(('#d5e6f5', SUP) if nm == 'supply air' else ('#fbe8cc', RET)), .3, 5)
        else: line(a, [X(p) for p in L], OPC if t[:3] == 'OPV' else OILC, 1.1 if t[:3] == 'OPV' else .7, 8, '--' if nm == 'oil return' else '-')
    for i, g in enumerate(units(rm)): draw(a, T2(g), 'w', INK, .5, 6); label(a, *t2(g.centroid.coords[0]), f'FCU {i+1}', 1.9)
    draw(a, T2(cooler(rm)), '#e9e4c9', OILC, .5, 6); [draw(a, T2(u), 'w', INK, .3, 6) for u in OWN(D, rm)]
    for v in (V_S, V_R): draw(a, Q(-.16, .06, v-DW/2, v+DW/2), '#f6b0aa', FIRE, .5, 9)
    [draw(a, Q(k-.3, k+.3, V_S-.3, V_S+.3), 'w', SUP, .4, 7) for k in np.linspace(3., F.L-3.2, 6)]; ou = out_pts(rm); uo = outlet(rm)[0]; [draw(a, Q(uo-.17, uo+.17, F.W-k-.12, F.W-k+.12), 'w', OPC, .6, 9) for k in (.62, .28)]
    L_ = lambda u, v: X(P(u, v)); leader(a, L_(-3., .8), L_(-7.6, 2.4), 'cooler GCO', 2., OILC, 'left'); leader(a, L_(.05, V_S-.4), L_(2.5, -1.35), 'tight fire dampers, shut on the sodium alarm', 2., FIRE, 'left'); leader(a, L_(12., V_S+.4), L_(12.4, 2.6), f'supply {DW*1000:.0f} x {DH*1000:.0f}, {fmt(s_.air)} L/s', 2., SUP, 'left'); leader(a, L_(tray(rm)[1]-.2, F.W-.5), L_(8.6, 4.6), f'steel tray {TRAY_H:.2f} m deep, {s_.tray:.1f} m2', 2., LI.HOTC, 'left'); leader(a, X(ou[1]), L_(uo-5.5, F.W+1.4), 'overpressure outlet', 2., OPC, 'right'); leader(a, L_(9.5, V_O[1]), L_(6.4, 1.9), f'oil {s_.p[0]}', 2., OILC, 'left'); leader(a, L_(.6, V_R), L_(8.6, 3.5), 'return', 2., RET, 'left'); label(a, *L_(-6.6, 4.9), 'argon bottles, set F', 2.); s.bar(24, 390, 75); s.bow(180, 391)
    # section along the room
    s.t(24, 374, '2  Section through the wall, looking to the hull, 1:25', 10, w='bold'); a = s.view(24, 186, 484, 178, -4.8, -.35, 25, kind='section'); bx = lambda u0, u1, z0, z1, fc, c, w=.4, zz=4: draw(a, box(u0, z0, u1, z1), fc, c, w, zz); bx(-5.2, 7.3, -.3, 0, '#c9d0d6', INK, .3); bx(-5.2, 7.3, 3.72, 4., '#c9d0d6', INK, .3); bx(-.10, .02, 0, 3.72, '#8d979f', INK, .3)
    w = MM.INS_S; bx(U_S-.3, 7.3, Z_D-DH/2-w, Z_D+DH/2+w, '#d5e6f5', SUP, .4, 5); bx(U_1-.325, U_1+.325, Z_U, Z_U+.25, 'w', INK, .5, 6); bx(U_1-.40, U_1+.40, Z_U-.10, Z_U-.03, '#d5e6f5', CHW, .5, 6); line(a, [(U_1+.325, Z_U+.15), (U_S, Z_U+.15), (U_S, Z_D-DH/2)], SUP, 1., 6); bx(-.2, .1, Z_D-DH/2-.08, Z_D+DH/2+.08, '#f6b0aa', FIRE, .5, 7); bx(-3.75, -2.35, .1, 1.6, '#e9e4c9', OILC, .5); label(a, -3.05, .85, 'GCO', 2.); [line(a, [(-2.75-.6*i, 1.6), (-2.75-.6*i, Z_O-.12*i), (7.3 if i == 0 else 7.3, Z_O-.12*i)], OILC, .8, 6, '--' if i else '-') for i in (0, 1)]; t_ = tray(rm); bx(t_[0], t_[1], 0, TRAY_H, '#f3d9c4', LI.HOTC, .6); bx(.05, 6.85, .32, 2.6, '#e6eaee', INK, .3, 3); label(a, 5.6, 1.5, LI.GEN[rm][0], 2.); label(a, 2.6, .15, 'tray', 1.9, LI.HOTC)
    leader(a, (U_1-.35, Z_U-.06), (-4.6, 2.15), 'pan with leak alarm', 2., CHW, 'left'); leader(a, (U_1-.3, Z_U+.15), (-4.6, 2.95), 'fan coils', 2., INK, 'left'); label(a, .9, .75, 'sodium room, no water', 2.) if 0 else None; label(a, -4.1, 3.45, HOST[rm], 2.); label(a, 6.6, 3.55, rm, 2.); s.bar(24, 176, 25)
    # tables
    rows = [(k, HOST[k], LI.GEN[k][0], f'{s_.L[k]:.0f}', f'{s_.lit[k]:.0f}', GAS[k]) for k in HOST]; s.table(24, 156, [('Room', 28, 'l'), ('Store', 28, 'l'), ('Set', 32, 'l'), ('Oil pipe, m', 32, 'r'), ('Oil, L', 24, 'r'), ('Alarm from', 40, 'l')], rows, size=7.8, head='3  Rooms')
    y = s.table(300, 156, [('One room', 116, 'l'), ('', 68, 'r')], [('Fan coils', f'{s_.n} x {fmt(q.unit_q)} L/s, {q.unit_kw:.1f} kW each'), ('Air in the ducts', f'{s_.v_d:.1f} m/s, {s_.dpd:.2f} Pa/m'), ('Generator cooler', f'{s_.kw:.0f} kW'), ('Oil, 10 K', f'{s_.oq:.1f} L/s, {s_.p[0]}, {s_.v:.1f} m/s'), ('Oil pumps GOP, 1 + 1', f'{s_.dp:.0f} kPa, {s_.pkw:.1f} kW'), ('Water to the cooler, 7 K', f'{s_.wq:.1f} L/s'), ('Sodium in one loop', f'{s_.na:.2f} m3'), ('Tray', f'{s_.tray:.1f} m2 x {TRAY_H:.2f} m'), ('Overpressure outlet, set F', f'{OPV:g} m2, opens at {P_OPEN} Pa')], size=7.8, head='4  Sizes')
    wrap_text(s, 524, 552, ['#Why', 'Sodium burns with water and gives hydrogen. So no water pipe of this set enters these four rooms; sets P and F take theirs out. The mains of deck 6 run in the corridor and do not touch them.', '#Water stays below', f'The fan coils hang at {Z_U:.2f} m in the store. The ducts pass the wall {Z_D-DH/2-Z_U-.25:.2f} m over them, so water cannot run into the ducts. A pan with a leak alarm hangs under each unit.', '#Sodium alarm', f'The release panel of set F (table 3) shuts by hard wire, before the argon comes: both duct dampers, the dampers of treated air and return, the fan coils, the oil pump and the oil valves. All dampers shut without power.', '#Tray', 'It stands under both sodium pipes and holds one loop. Dry steel, no drain, cover plates with small holes: they starve a fire of air.', '#Overpressure outlet', f'Two motor valves {OPV_N} in series with a fixed opening, spring shut, shut without power. They open when the room is {P_OPEN} Pa over the corridor and shut at {P_SHUT} Pa. A flap would not do: outside is vacuum.'], 158, 8.8, low=20)
    s.key([('#d5e6f5', SUP, None, 'Supply air'), ('#fbe8cc', RET, None, 'Return air'), ('#f6b0aa', FIRE, None, 'Fire damper, airtight'), ('line', OILC, '-', 'Oil, flow and return (dashed)', .7), ('line', LI.HOTC, '-', 'Sodium, hot', 1.), ('line', LI.COLC, '-', 'Sodium, cold', 1.), ('line', OPC, '-', 'Overpressure outlet', 1.), ('#f3d9c4', LI.HOTC, None, 'Drip tray')], 566)
    s.notes(['#Status', 'Concept. Tested against the runs of all sets.', '#Assumed', f'Mineral oil, {OIL["cp"]:g} kJ/kgK, {OIL["rho"]:.0f} kg/m3. 140 L in cooler, generator and tank.', '#Set F', 'Argon, detectors, size of the outlet: F-228.', '#Set E', 'Interlocks IL-NA-1 to 4 stop sodium pumps and turbine: E-192.', '#See', 'M-245 sodium pipes and sleeves in the hull.', '#Open', 'Way of the cooling water to the stores.', 'Lubricating oil cooler: maker.'], 452); s.save(pdf)
if __name__ == '__main__':
    import sheet as K, sys; K.load(); D = MP.design(); [print('ok ' if q[1] else 'NO ', q[0], '|', q[2]) for q in check(D)]; print({k: v for k, v in size().items()}); [print(r) for r in sleeves()+loads()+FSD()]; print(hits()[1][:12]); print([outlet(r) for r in HOST])
    if len(sys.argv) > 1:
        from matplotlib.backends.backend_pdf import PdfPages
        with PdfPages(sys.argv[1]) as p: room_sheet('M-246', p)
