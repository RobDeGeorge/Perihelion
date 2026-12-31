"""Valves of the cistern ducts CVS and CVE that shut by themselves, and places of the smoke fans of the halls that had none. Sheet M-266.   run: python mech_guard.py [out.pdf]"""
import math, functools, numpy as np; from sheet import *; from types import SimpleNamespace as N
import halls as HL, mech_big as BG
NL = chr(10); RED, BL, GR, OR = '#b3261e', '#1f5f99', '#6b7680', '#c7761a'
# ---------------------------------------------------------------- cistern
DX, DZ, DB = 23.4, -37.1, .90      # x and z of the two ducts, bore: mech_prop
WY = (-388., -384.); VY = (-388.75, -389.65)      # faces of the wall between lower plant and cistern; the two valves of a duct, on the side of the plant: nobody can enter the cistern while the reactor is hot
P_SET, P_MAX, P_DISC, T_HOT, T_HAVE = 115., 152., 130., 400., 23.      # kPa over vacuum: shuts, holds, discs burst (F-235); K; s from 115 to the time the hot gas would reach the plant, set P
D_PIL, T_TRIP, T_SWING, TILT = .20, .5, 2.5, 1.      # m, diaphragm; s until the latch is free; s for the swing, held back by an oil damper; degC not used
DISC, SHAFT, FY = .025, .080, 355.      # m, disc and shaft; MPa
def valve():
    o = N(); r = DB/2; o.A = math.pi*r*r; dp = P_MAX-101.3; o.F = o.A*dp; o.Fback = o.A*101.3; p = 1.5*101.3e3; o.s = 1.24*p*r*r/DISC**2/1e6; o.tau = 1.5*o.Fback*1e3/2/(math.pi/4*SHAFT**2)/1e6*4/3; o.trip = P_SET-101.3; o.fp = math.pi/4*D_PIL**2*o.trip*1e3; o.J = 7850*math.pi*r*r*DISC*r*r/4
    o.T = 2*o.J*(math.pi/2)/T_SWING**2; o.seat = .15*2*math.pi*r*r*20e3/1.; o.spring = 1.5*(o.seat+400); o.t = T_TRIP+T_SWING; o.lost = 0.; q = o.A*.6*math.sqrt(2*o.trip*1e3/1.0); o.flow = q; o.m3 = q*o.t; return o
def tags(): return [(f'CVD-35-{n}{l}', f'{nm} of the cistern', sx*DX, y, DZ) for n, nm, sx in ((1, 'supply air CVS', 1), (2, 'exhaust air CVE', -1)) for l, y in zip('AB', VY)]
# ---------------------------------------------------------------- smoke fans
FAN_D, BOX, DROP, OVER = 1.6, 2.4, 4.3, .35      # m: fan, free square for fan and wet filter, free height under the ceiling, gap to the ceiling
def Z(h): return {'HLD': HL.HOLD['z1'], 'ENH': HL.ENGINE['z1'], 'VEH': HL.VEH['z1'], 'FAB': HL.FAB['z1'], 'HEH': HL.HEAT['z1'], 'FST': HL.FORE['z1'], 'CST': HL.COLD['z1']}[h]
XY = dict(HLD=[(-40.74, 267.7), (40.74, 358.3)], ENH=[(54.3, -423.3), (9.3, -389.7)], VEH=[(22.3, 177.7), (52.3, 260.3)], FAB=[(-45.2, 169.), (45.2, 169.)], HEH=[(70.3, -382.3), (50.8, -305.7)], FST=[(-44.2, 164.), (44.2, 164.)], CST=[(-19.2, 324.3), (19.2, 324.3), (-19.4, 267.7), (19.4, 267.7)])
NAME = dict(HLD=('23', 'Cargo hold', 'cargo'), ENH=('23', 'Engine hall', 'engine'), VEH=('29', 'Vehicle hold', 'vehicle'), FAB=('23', 'Fabrication hall', 'fab'), HEH=('23', 'Heat exchanger hall', 'heat'), FST=('29', 'Fore stores', 'stores'), CST=('29', 'Cold store', 'cold'))
def fans():
    """[(tag, hall, x, y, z of the middle, name of the ship model)]"""
    o = []
    for h, L in XY.items():
        no, nm, m = NAME[h]
        for n, sx in enumerate((1, -1) if h in ('ENH', 'VEH', 'HEH') else (1,)):
            for j, (x, y) in enumerate(L): o.append((f'SXF-{no}-{h}'+('' if h == 'CST' else str(n+1))+'ABCD'[j], nm+({1: ', starboard', -1: ', port'}[sx] if h in ('ENH', 'VEH', 'HEH') else ', store' if h == 'CST' and j < 2 else ', dock' if h == 'CST' else ''), sx*x, y, Z(h)-1.3, m+({1: '_s', -1: '_p'}[sx] if h in ('ENH', 'HEH') else '')))
    return o
@functools.lru_cache(None)
def full(n):
    """triangles of the model as it is seen, not the coarse one: lamps, rails and ribs under a ceiling are only in this"""
    import trimesh; m = trimesh.load(f'{BG.SHIP}/interior_{n}.glb').to_mesh(); v = m.vertices; return np.c_[v[:, 0], -v[:, 2], v[:, 1]][m.faces]
def tri_box(t, lo, hi):
    """which triangles touch the box: exact, by planes that part the two (13 directions)"""
    c, h = (lo+hi)/2, (hi-lo)/2; v = t-c; ok = ((v.max(1) > -h) & (v.min(1) < h)).all(1); e = np.stack([v[:, 1]-v[:, 0], v[:, 2]-v[:, 1], v[:, 0]-v[:, 2]], 1); n = np.cross(e[:, 0], e[:, 1])
    for a in [n]+[np.cross(np.eye(3)[k], e[:, m]) for k in range(3) for m in range(3)]: q = np.einsum('ijk,ik->ij', v, a); r = np.abs(a)@h; ok &= (q.min(1) <= r+1e-9) & (q.max(1) >= -r-1e-9)
    return ok
def inside(n, lo, hi):
    t = full(n); lo, hi = np.array(lo, float), np.array(hi, float); t = t[((t.max(1) > lo) & (t.min(1) < hi)).all(1)]; return int(tri_box(t, lo, hi).sum()) if len(t) else 0
def near(lo, hi, own=()):
    import mech_cond as MC; A, B, W, I = MC.segs(); W = np.asarray(W).reshape(len(A), -1).max(1)[:, None]/2; k = ((np.minimum(A, B)-W < np.array(hi)) & (np.maximum(A, B)+W > np.array(lo))).all(1); return [I[i] for i in np.nonzero(k)[0] if I[i][2] not in own]
@functools.lru_cache(None)
def clash():
    b = []; e = BOX/2
    for t, nm, x, y, z, m in fans(): zt = z+1.3; lo, hi = (x-e, y-e, zt-DROP), (x+e, y+e, zt-OVER); q = inside(m, lo, hi), near(lo, hi); (q[0] or q[1]) and b.append((t, q[0], [str(v) for v in q[1][:2]]))
    for t, nm, x, y, z in tags(): lo, hi = (x-.75, y-.25, z-.75), (x+.75, y+.25, z+1.05); q = inside('plant_l', lo, hi), near(lo, hi, ('CVS', 'CVE')); (q[0] or q[1]) and b.append((t, q[0], [str(v) for v in q[1][:2]]))
    return b
def checks():
    v = valve(); c = clash(); return [('Cistern ducts: valves shut before the hot gas is through', v.t < T_HAVE/3, f'{v.t:.0f} s of {T_HAVE:.0f} s'), ('Cistern ducts: disc and shaft hold 101 kPa from outside with 1.5', v.s < FY/1.1 and v.tau < FY/math.sqrt(3)/1.1, f'{v.s:.0f} and {v.tau:.0f} MPa'), ('Smoke fans with filter and cistern valves clear the ship model as it is seen and the runs of all sets', not c, f'{len(fans())} fans, 4 valves {c[:4] or ""}')]
def write():
    write_csv('M_smoke_fans', ['fan', 'hall', 'x', 'y', 'z middle of the fan', 'free square for fan and wet filter m', 'free from z', 'to z', 'flow m3/s'], [(t, nm, f'{x:.2f}', f'{y:.2f}', f'{z:.2f}', BOX, f'{z+1.3-DROP:.2f}', f'{z+1.3-OVER:.2f}', '12.2') for t, nm, x, y, z, m in fans()]); write_csv('M_cistern_valves', ['valve', 'duct', 'x', 'y', 'z', 'bore mm', 'shuts at kPa over vacuum', 'holds kPa', 'from outside kPa', 'time s'], [(t, nm, f'{x:.2f}', f'{y:.2f}', f'{z:.2f}', 900, P_SET, P_MAX, 101, valve().t) for t, nm, x, y, z in tags()])
def damper_rows(): return [(t, '-', f'{nm}, wall of the lower engine plant', 'round 900', f'Tight valve, metal seat, {P_MAX:.0f} kPa and 101 kPa back', 'Spring, own pilot 3 s', 'Shut') for t, nm, *_ in tags()]
def points(): return [(t, f'Valve of the {nm}', 'open / shut', 'Shut without order: alarm, look at the cistern') for t, nm, *_ in tags()]+[('PT-35-CVD1..2', 'Pressure of the cistern at the pilots', '0-200 kPa', 'Over 105: alarm')]
def open_points(): return [('Smoke fans: cranes', 'The fans of the fabrication hall and the fore stores hang at the ends of the crane way. The crane has to stop with its wheels 4.3 m before the end wall in the fabrication hall and 3.8 m in the fore stores: a stop on the rail', 'Structure, 3D CAD set'), ('Smoke fans of the cold store', 'Store and dock are two rooms, so the dock gets a pair of its own: two more fans of 22 kW. In the store at -20 degC the water pipe of the wet filter stays empty; its valve stands in the dock', 'Electrical, fire protection'), ('Smoke fans HEH1 and HEH2: dry filter', 'Sodium: no water in these halls, so no wet filter. In the same square of 2.4 m a cyclone and a dry pack of stainless steel fleece for 350 degC, about 1.0 kPa more; the bin for the ash shuts tight, sodium ash eats skin. Fans and motors for this pressure: maker', 'Fire protection, maker'), ('Cistern valves CVD-35', 'Lead vapour can freeze in the pilot lines. They are 25 mm wide, 1 m long and fall back into the cistern. No test of this is known to us', 'Maker of the valves')]
def sheet(no, pdf):
    from mech_draw import Dia, wrap_text
    import mech_plant as MP; D = MP.design(); h = next(q for q in D.halls if q.k == 'HLD'); v = valve(); s = Sheet(no, 'Cistern valves and smoke fans', '1:25, 1:50, 1:1250', 'Valves CVD-35 shut the ducts of the coolant cistern by themselves; fans SXF of ten halls', where=[(-48., box(-60, -392, 60, -304)), (4., box(-46, 154, 46, 360))]); d = Dia(s); L = d.line
    s.t(24, 562, '1  Duct through the cistern wall, looking to port, 1:25', 10, w='bold'); a = s.view(24, 441, 190, 118, -391.3, -38.70, 25, kind='section'); r = DB/2; zc = DZ
    for z0, z1 in ((-38.6, zc-r-.03), (zc+r+.03, -36.15)): [draw(a, box(y0, z0, y0+.04*(1 if y0 < -386 else -1), z1), INK, INK, .3, 4) for y0 in WY]; draw(a, box(WY[0]+.04, z0, WY[1]-.04, z1), '#eef0f2', GR, .2, 2)
    for z in (zc-r-.02, zc+r): draw(a, box(-388.62, z, -386.2, z+.02), '#4c5560', INK, .3, 6); draw(a, box(-391.2, z+.005, -389.8, z+.015), '#7d8791', INK, .2, 6); draw(a, box(-389.52, z, -388.88, z+.02), '#4c5560', INK, .3, 6)
    for y, t in zip(VY, 'AB'):
        for z0, z1 in ((zc-r-.13, zc-r), (zc+r, zc+r+.13)): draw(a, box(y-.12, z0, y+.12, z1), '#c9d3dc', INK, .5, 7)
        draw(a, box(y-r+.02, zc-.013, y+r-.02, zc+.013), '#8fb3d1', INK, .5, 8); draw(a, Point(y, zc).buffer(.04), 'w', INK, .5, 9); draw(a, box(y-.013, zc-r, y+.013, zc+r), 'none', RED, .6, 9, ls='--'); draw(a, box(y-.16, zc+r+.13, y+.16, zc+r+.45), '#f6e2cf', INK, .5, 7); label(a, y, zc+r+.30, 'latch,\nspring', 1.8); label(a, y, zc-r-.26, f'CVD-35-1{t}', 2.2)
        line(a, [(y+.05, zc+r+.45), (y+.05, zc+r+(.62 if t == 'A' else .72)), (-386.7, zc+r+(.62 if t == 'A' else .72)-.06)], OR, .7, 8)
    label(a, -390.9, zc+.1, 'lower\nplant', 2.2); label(a, -387.0, zc+.1, 'to the cistern', 2.2); label(a, -385.4, -37.9, 'wall,\ntwo plates', 2.); label(a, -387.4, zc+r+.8, 'pilot lines 25, fall to the cistern', 1.9, OR); dim(a, (VY[1], -38.5), (VY[0], -38.5), 0, 9); dim(a, (VY[0], -38.5), (WY[0], -38.5), 0, 9); s.bar(236, 446, 25)
    s.t(236, 562, '2  How a valve shuts without power, no scale', 10, w='bold'); d.box(240, 470, 60, 74, 'cistern', INK, '#f3f1ea', .8, 7); d.box(330, 500, 34, 34, 'diaphragm'+NL+f'{D_PIL*1e3:.0f} mm'+NL+f'{v.fp:.0f} N at'+NL+f'{v.trip:.0f} kPa', INK, 'w', .7, 6); L([(300, 517), (330, 517)], OR, 1.1, arrow=.9); d.box(388, 500, 30, 34, 'latch', INK, '#f6e2cf', .7, 7); L([(364, 517), (388, 517)], INK, .9, arrow=.9); d.box(442, 500, 38, 34, 'spring turns'+NL+'the disc 90 deg'+NL+f'{v.spring/1000:.1f} kNm', INK, 'w', .7, 6); L([(418, 517), (442, 517)], INK, .9, arrow=.9); d.box(500, 500, 32, 34, 'oil damper'+NL+f'{T_SWING} s', INK, 'w', .7, 6); L([(480, 517), (500, 517)], INK, .9); d.box(388, 470, 30, 18, 'melting link'+NL+'72 degC', INK, 'w', .5, 5.6); L([(403, 488), (403, 500)], INK, .7, arrow=.9); d.box(330, 470, 40, 18, 'second diaphragm'+NL+'own line', INK, 'w', .5, 5.6); L([(370, 479), (380, 479), (380, 510), (388, 510)], INK, .7, arrow=.95); L([(300, 479), (330, 479)], OR, 1.1, arrow=.9); d.box(442, 470, 38, 18, 'hand lever: shut.'+NL+'Open only with pump', INK, 'w', .5, 5.6); L([(442, 479), (424, 479), (424, 506), (418, 506)], INK, .7, arrow=.95); d.text(400, 462, 'Any one of the four frees the latch. The other side of both diaphragms is the lower plant. No cable, no compressed air.', 6.4)
    s.table(548, 556, [('One valve, bore 900', 92, 'l'), ('', 44, 'r')], [('Shuts at, kPa over vacuum', f'{P_SET:.0f}'), ('Latch free and disc shut after, s', f'{v.t:.0f}'), ('Time there is, set P, s', f'{T_HAVE:.0f}'), ('Air that gets out meanwhile, m3', f'{v.m3:.0f}'), (f'Force on the disc at {P_MAX:.0f} kPa, kN', f'{v.F:.0f}'), ('Force the other way, cistern empty, kN', f'{v.Fback:.0f}'), (f'Disc {DISC*1e3:.0f} mm, with 1.5, MPa of {FY:.0f}', f'{v.s:.0f}'), (f'Shaft {SHAFT*1e3:.0f} mm, shear, with 1.5, MPa of {FY/3**.5:.0f}', f'{v.tau:.0f}'), ('Gas at the seat, K', f'{T_HOT:.0f}')], 6.8, head='3  Numbers of a valve')
    s.t(24, 428, '4  Smoke fans, plans 1:1250, bow to the right', 10, w='bold'); F_ = fans()
    def plan_(X, Y, w, ht, u0, v0, z, H_, t, ks):
        c = s.view(X, Y, w, ht, u0, v0, 1250, z=z); s.t(X, Y+ht+1.5, t, 7.6, w='bold')
        for k, g in H_: draw(c, T2(g), '#f6f7f8', INK, .6, 1); label(c, *t2((g.centroid.x, g.centroid.y)), k, 2.3, GR)
        for q in F_:
            p = t2((q[2], q[3]))
            if u0 < p[0] < u0+w*1.25 and v0 < p[1] < v0+ht*1.25 and any(g.buffer(.1).contains(Point(q[2], q[3])) for _, g in H_) and q[0][7:10] in ks: draw(c, Point(p).buffer(2.), '#fbe3e1', RED, .6, 5); label(c, p[0], p[1]+(4.2 if p[1] < v0+ht*.625 else -4.2), q[0][7:], 2.1, RED)
    b_ = lambda q, k=1: box(*sorted((k*q['x0'], k*q['x1']))[:1], q['y0'], sorted((k*q['x0'], k*q['x1']))[1], q['y1']); hx = lambda q: box(-q.get('hx', q.get('x')), q['y0'], q.get('hx', q.get('x')), q['y1']); HT = HL.HEAT; hb = lambda k: box(min(k*37, k*83), -384, max(k*37, k*83), -304)
    plan_(24, 330, 172, 88, 150, -55, 4., [('fabrication', hx(HL.FAB)), ('cargo hold', hx(HL.HOLD))], 'Deck 23, fore', ('FAB', 'HLD')); plan_(210, 296, 148, 122, 150, -76, -24., [('fore stores', hx(HL.FORE)), ('vehicle hold', b_(HL.VEH)), ('vehicle hold', b_(HL.VEH, -1)), ('store', box(-42, 284, 42, 326)), ('dock', box(-50, 266, 50, 284))], 'Decks 29, 30', ('FST', 'VEH', 'CST')); plan_(372, 280, 106, 138, -428, -86, 0., [('engine', b_(HL.ENGINE)), ('engine', b_(HL.ENGINE, -1)), ('heat exchangers', hb(1)), ('heat exchangers', hb(-1))], 'Aft halls', ('ENH', 'HEH'))
    s.t(24, 316, '5  Fan with wet filter, 1:50', 10, w='bold'); e = s.view(24, 206, 90, 104, -2.25, -4.9, 50, kind='elevation'); draw(e, box(-2.2, 0, 2.2, .15), '#4c5560', INK, .3, 3); draw(e, box(-.8, -2.1, .8, -.5), '#fbe3e1', RED, .8, 4); label(e, 0, -1.3, f'fan 1,600\n{h.sm_q/2:.1f} m3/s\n22 kW', 2.1); draw(e, box(-1., -4.1, 1., -2.3), '#d5e6f5', INK, .7, 4); label(e, 0, -3.2, 'wet filter\nof set F', 2.1); draw(e, box(-1.2, -DROP, 1.2, -OVER), 'none', BL, .6, 5, ls='--'); [line(e, [(k*.8, 0), (k*.8, -.5)], INK, .6, 4) for k in (1, -1)]
    [e.annotate('', (k*.55, -.42), (k*1.7, -.42), arrowprops=dict(arrowstyle='-|>', color=RED, lw=1)) for k in (1, -1)]; [e.annotate('', (k*.6, -4.75), (k*.6, -4.15), arrowprops=dict(arrowstyle='-|>', color=BL, lw=1)) for k in (1, -1)]; label(e, 1.75, -2.4, 'keep free\n2.4 x 2.4', 1.9, BL); s.bar(26, 200, 50)
    f = lambda q: (q[0], q[1], f'{q[2]:.1f}', f'{q[3]:.1f}', f'{q[4]:.1f}'); C_ = [('Fan', 32, 'l'), ('Hall', 54, 'l'), ('x', 14, 'r'), ('y', 16, 'r'), ('z', 13, 'r')]; s.table(494, 428, C_, [f(q) for q in F_], 6.8, head='6  Places, middle of the fan')
    wrap_text(s, 130, 262, ['#Why two valves in a duct', 'Lead that runs into the cistern heats its air. At 115 kPa the valves shut, at 130 the discs of F-235 open to space. One valve that sticks would blow air of 400 K into the lower engine plant, where people work. So each duct has two, one behind the other, each with its own latch and lines.', '#After a relief', 'The cistern is empty of air. Then the plant presses with 101 kPa the other way. Disc, shaft and seat hold that too.', '#If the plant loses its air', 'The diaphragms feel the difference and shut the valves. The cistern keeps its air.', '#Test', 'Every 6 months: hand pump on the pilot line, stop watch, 3 s. Open again only by hand, after a look at the pressure.'], 215, 7.6, low=20)
    wrap_text(s, 360, 262, ['#How the fans work', f'Smoke is drawn in under the ceiling, washed and cooled in the wet filter and blown down again. Two fans together take {h.sm_q:.0f} m3/s: a fire of {h.sm_qc/1000:.1f} MW with 4 m clear over the floor. They stand at opposite ends of a hall.', '#Why at the walls', 'Within 3 m of the end walls no crane passes. In the fabrication hall and the fore stores the rails lie on these walls, so the fans hang at the ends of the crane way, behind a stop.', '#Cold store', 'Store and dock are two rooms, each has its own pair.', '#Tested', 'Against the ship model as it is seen, with lamps, rails and ribs, and against the runs of all sets. Not against a crane with a load on its way.'], 125, 7.6, low=20)
    s.key([('#8fb3d1', INK, None, 'Disc, open'), ('line', RED, '--', 'Disc, shut', .8), ('line', OR, '-', 'Pilot line', 1.), ('#fbe3e1', RED, None, 'Smoke fan'), ('#d5e6f5', INK, None, 'Wet filter, set F')], 566)
    s.notes(['#Status', 'First design. Valve: triple offset, metal seat, no rubber. No maker asked.', '#Set F', 'Water DN 40 and drain DN 50 to each filter, F-236. At the store at -20 degC the water pipe stays empty.', '#Electrical', f'Two more fans for the dock, 22 kW each. All fans run only in a fire.', '#Structure', 'Fan and filter with water about 1.5 t, assumed, hang on the ceiling. Sleeve of the duct 20 mm, welded to both plates of the wall. Crane stops.', '#See', 'M-248 cistern, F-235, F-236, S-156, schedules/M_smoke_fans.csv, M_cistern_valves.csv.'], 470); s.save(pdf)
JOBS = [('M-266', sheet, ('M-266',))]
if __name__ == '__main__':
    import sys; load(); print(vars(valve())); [print(q) for q in checks()]
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; p = PdfPages(sys.argv[1]); sheet('M-266', p); p.close()
