"""The two big drinking water tanks on deck 22: pump sets DWT-22-1 and -2, water round the filters, fill, outlet, drain and vent. Places, pipes, sheet P-238.
Starboard is worked out, port is its mirror image (x negative)"""
import plumb_types, functools
from plumb_draw import *
import plumb_halls as PH, plumb_calc as PC, plumb_cryo as CR
from plumb_stores import words, keys
from plumb_cryo_draw import val
from types import SimpleNamespace as N
T_ = PH.T_; D = {200: (.2191, .2101), 100: (.1143, .1083), 50: (.0603, .0563)}          # outside and inside, m, stainless steel
SKID = (53.4, 196.6, 55.2, 199.6, 4., 6.)          # x0, y0, x1, y1, z0, z1 of the pump set: clear of the 3D model, F-213 and the refuge
SF, MF, YM = [(52.3, y) for y in (174.4, 178.2, 182.)], [(56., y) for y in (175.4, 179.4, 183.4)], 200.423; YJ = 200.29          # sand filters and mineral vessels of the 3D model; row of the cold main of deck 23 and, beside it, of the way up between the mains over it
Q_OUT, Q_FILL, P_CIRC, P_OUT = 5., 3., 250., 500.          # L/s to the ship and into the tank; kPa of the pumps, assumed: filters 100, minerals 50, UV 10, pipes and valves
def ways():
    """[(tag, DN, points)] starboard"""
    zs, zr, xs, xr = 13.3, 12.8, 56.4, 55.8
    o = [('suction main', 200, [(xs, 244.4, zs), (xs, 198.9, zs), (54.9, 198.9, zs), (54.9, 198.9, 5.4)]),
         ('suction cell 1', 200, [(59.4, 209.2, 4.9), (xs, 209.2, 4.9), (xs, 209.2, zs)]), ('suction cell 2', 200, [(59.4, 217.3, 4.9), (xs, 217.3, 4.9), (xs, 217.3, zs)]),
         ('suction cell 3', 200, [(xs, 244.4, zs), (57.4, 244.4, zs), (57.4, 247.4, zs), (55.6, 247.4, zs), (55.6, 247.4, 4.9)]), ('suction cell 4', 200, [(xs, 243.6, zs), (xs, 243.6, 12.8), (57.4, 243.6, 12.8), (57.4, 248.4, 12.8), (54.6, 248.4, 12.8), (54.6, 248.4, 8.2), (54.6, 280., 8.2), (54.6, 280., 4.9)]),
         ('to the filters', 200, [(53.9, 197., 5.4), (53.9, 197., 9.7), (52.3, 197., 9.7), (52.3, 174.4, 9.7)]), *[(f'into filter {i+1}', 100, [(x, y, 9.7), (x, y, 9.1)]) for i, (x, y) in enumerate(SF)],
         *[(f'out of filter {i+1}', 100, [(53.7, y, 4.6), (54.15, y, 4.6), (54.15, y, 7.4)]) for i, (x, y) in enumerate(SF)], ('filtered water', 200, [(54.15, 174.4, 7.4), (54.15, 185.6, 7.4), (56., 185.6, 7.4), (56., 175.4, 7.4)]), *[(f'into minerals {i+1}', 100, [(x, y, 7.4), (x, y, 6.5)]) for i, (x, y) in enumerate(MF)],
         *[(f'out of minerals {i+1}', 100, [(55., y, 4.6), (54.65, y, 4.6), (54.65, y, 6.8)]) for i, (x, y) in enumerate(MF)], ('clean water', 200, [(54.65, 175.4, 6.8), (54.65, 186.6, 6.8), (xr, 186.6, 6.8), (xr, 186.6, zr), (xr, 244., zr)]),
         ('return cell 1', 200, [(xr, 188.6, zr), (78., 188.6, zr)]), ('return cell 2', 200, [(xr, 231.5, zr), (83., 231.5, zr)]), ('return cell 3', 200, [(xr, 244., zr), (xr, 244., 12.3), (57.4, 244., 12.3), (57.4, 261., 12.3), (76., 261., 12.3)]), ('return cell 4', 200, [(xr, 243., zr), (xr, 243., 11.8), (57.4, 243., 11.8), (57.4, 291., 11.8), (66., 291., 11.8)]),
         ('outlet to the main of deck 23', 50, [(54.7, 199.5, 5.2), (54.7, YJ, 5.2), (54.7, YJ, 2.95), (54.7, YM, 2.95), (54.7, YM, 2.911)]), ('fill from the main of deck 23', 50, [(53.6, YM, 2.911), (53.6, YM, 2.95), (53.6, YJ, 2.95), (53.6, YJ, 14.4), (59., YJ, 14.4)]),
         ('drain to the vacuum main of deck 23', 50, [(53., 199., 4.4), (53., 200.25, 4.4), (53., 200.25, 3.09), (53., 200.322, 3.09), (53., 200.322, 2.855)]), ('vent over a filter', 200, [(59., 204., 14.4), (57.2, 204., 14.4)])]
    return o
def runs():
    """[(system, tag, outside m, points)]"""
    s_ = lambda t: 'vacuum drain' if 'drain' in t else 'tank vent' if 'vent' in t else 'domestic cold water'
    return [(s_(t), f'DW-22-{i} {t}', D[dn][0], [(k*x, y, z) for x, y, z in p]) for i, k in ((1, 1), (2, -1)) for t, dn, p in ways()]
def bodies():
    """bodies of machines of this set that no room holds: {tag: (plan, z from, z to)}: the two water treatment skids, and the pumps and evaporators of the fuel cell line (plumb_feed.places)"""
    import plumb_feed as PFD; o = {f'DWT-22-{i}': (box(min(k*SKID[0], k*SKID[2]), SKID[1], max(k*SKID[0], k*SKID[2]), SKID[3]), SKID[4], SKID[5]) for i, k in ((1, 1), (2, -1))}
    o.update({t: (box(x-a/2, y-b/2, x+a/2, y+b/2), z, z+h) for t, w, hl, x, y, z, a, b, h in PFD.places()}); return o
@functools.lru_cache(None)
def calc():
    b = PH.big(); W = {t: (dn, p) for t, dn, p in ways()}; L = lambda t: CR.plen(W[t][1]); v = lambda q, dn: q/1000/(math.pi/4*D[dn][1]**2); o = N(b=b, Q=b['Q']/3.6)
    far = L('suction main')+L('suction cell 4')+L('to the filters')+L('filtered water')+L('clean water')+L('return cell 4'); o.L = far; o.v = v(o.Q, 200); o.loss = CR.water_loss(o.Q, D[200][1], far*1.4)*9.81; o.circ = 160.+o.loss; o.kw = o.Q*P_CIRC/1000/.65
    check(o.circ <= P_CIRC, 'Big drinking water tanks: pump of the filter loop, kPa: filters 100, minerals 50, UV 10 (assumed) and the pipes to cell 4', f'{o.circ:.0f} of {P_CIRC:.0f}'); check(o.v <= 1.5, 'Big drinking water tanks: speed in DN 200, m/s', round(o.v, 2))
    o.vo, o.vf = v(Q_OUT, 50), v(Q_FILL, 50); o.kwo = Q_OUT*P_OUT/1000/.6; o.turn = sum(b['V'])/o.Q/86.4; o.move = max(b['V'])/o.Q/3.6; o.day = b['use']/86.4
    zp = PC.by_id()['13TC03'].deck.z; o.lift = (zp+3.-T_['z0'])*9.81; check(P_OUT >= o.lift+40, 'Big drinking water tanks: outlet pump lifts water to the potable tanks of deck 13, kPa with 40 for pipes (assumed)', f'{P_OUT:.0f} >= {o.lift+40:.0f}'); o.zp = zp
    air = 178.; o.va = v(air, 200); o.pv = 1.2/2*o.va**2*5/1000; o.air = air; check(o.va <= 10, 'Big drinking water tanks: air in the vent while two fire pumps draw, m/s', round(o.va, 1))
    check(2*o.kw+0 <= 30 and o.kw+o.kwo+3 <= 30, 'Big drinking water tanks: load of a pump set within the 30 kW of set E', f'{o.kw+o.kwo+3:.0f} kW'); check(14.4-T_['water'] >= 2*D[50][0], 'Big drinking water tanks: air gap of the fill, m, twice the pipe', round(14.4-T_['water'], 2)); return o
def valves():
    o = []
    for i, S in ((1, 'starboard'), (2, 'port')):
        for c in range(4): o += [(f'XV-22-{i}{c+1}', f'Suction of cell {c+1}, {S}, in the gallery', 'domestic cold water', 200, 'motor', 'stays'), (f'HV-22-{i}{c+1}', f'Return of cell {c+1}, {S}, in the gallery', 'domestic cold water', 200, 'hand, with switch', '')]
        o += [(f'XV-22-{i}5', f'Outlet to the cold main of deck 23, {S}, with check valve', 'domestic cold water', 50, 'motor', 'shuts'), (f'LV-22-{i}', f'Fill of the tank, {S}', 'domestic cold water', 50, 'motor, level of the cells', 'shuts'), (f'XV-22-{i}6', f'Drain to the vacuum main, {S}', 'vacuum drain', 50, 'vacuum interface valve', 'shuts')]
    return o
def equip():
    o = []
    for i, k in ((1, 1), (2, -1)): o += [(f'DWT-22-{i}', 'Pump set of the drinking water tank, P-238', 'Tank gallery', f'x {k*54.3:+.1f}, y 198.1, 1.8 x 3.0 x 2.0'), (f'VF-22-{i}', 'Air filter of the tank vent, 0.2 micron, DN 200', 'Tank gallery', f'x {k*57.:+.1f}, y 204.0, z 14.4')]
    return o
def points(): return [(f'{t}-22-{i}', n, k, u, c) for i in (1, 2) for t, n, k, u, c in (('LT-1..4', 'level in cells 1 to 4', 'AI', 'm', 'over 9.9: fill shuts; under 3.3: alarm, no fire water left'), ('FT', 'flow round the filters', 'AI', 'L/s', 'under 25: standby pump'), ('PDT', 'pressure across the sand filters', 'AI', 'kPa', 'over 100: wash'), ('UT', 'strength of the UV lamps', 'AI', '%', 'under 70: loop stops'), ('AT-CL', 'chlorine and turbidity behind the filters', 'AI', 'mg/L, NTU', 'alarm, outlet shuts'), ('PDT-V', 'pressure across the vent filter', 'AI', 'kPa', 'over 0.5: alarm'))]
def open_points(): o = calc(); return [('Big drinking water tanks: vents', f'Each cell needs a way for air over the water, 0.10 m2 in every bulkhead between z 14.1 and 14.7. While two fire pumps draw, {o.air:.0f} L/s of air come in over the vent; a blocked filter would pull a vacuum on the roof.', 'Structure'), ('Big drinking water tanks: washing water', f"{o.b['wash']:.0f} m³ in 10 minutes from one sand filter. The vacuum main takes about 1.5 L/s: a buffer tank is needed and has no place.", 'Architect'), ('Big drinking water tanks: way back to deck 13', 'The outlet pump can lift the water to deck 13. The branch from riser GC into the potable tanks, over an air gap, and a way round the reducing valves are not drawn.', 'Plumbing'), ('Pump room FP-22 and the air units of the gallery', 'Set M has units TNK-22 at x ±51.0, y 205.2 and 209.4: that is inside the pump room of F-213. One of the two has to move.', 'Mechanical, Fire')]
def sheet(pdf):
    import arch_tanks as TK; o = calc(); b = o.b; k = 300; s = Sheet('P-238', 'Big drinking water tanks: pumps, filters and pipes', '1:300, 1:200', 'Gallery on deck 22, starboard drawn, port is its mirror image', where=[(T_['z0'], TK.TANK), (T_['z0'], affinity.scale(TK.TANK, -1, 1, origin=(0, 0)))]); SU, RE_, FI, DR, VE = '#2c7a8c', '#1f6fd0', '#8a6d00', '#6a3d9a', '#8b8b3a'; W = {t: (dn, p) for t, dn, p in ways()}
    c_ = lambda t: SU if 'suction' in t else FI if 'filter' in t and 'vent' not in t or 'minerals' in t else DR if 'drain' in t else VE if 'vent' in t else '#d0301c' if 'outlet' in t else '#0b8f6a' if 'fill' in t else RE_
    a = s.view(28, 404, 470, 140, T_['y0']-3, -91.6, k, z=T_['z0']); s.t(28, 551, 'A  Plan of tank and gallery, bow to the right, 1:300', 9.5, w='bold'); draw(a, T2(TK.TANK), '#e3f0f7', INK, .4, 1); draw(a, T2(TK.GAL), '#fbf9f5', INK, .4, 1.5); [line(a, [t2((T_['xg'] if v < T_['yg']-1 else T_['x0'], v)), t2((TK.hull_x(v), v))], '#59656f', 1.3, 3) for v in T_['cells']]
    for t, (dn, p) in W.items(): line(a, [t2(q[:2]) for q in p], c_(t), 1.5 if dn == 200 else .8, 6)
    for i, c in enumerate(TK.CELLS): label(a, *t2((72 if i < 3 else 63, c.centroid.y+(3 if i else 8))), f'Cell {i+1}, {b["V"][i]:,.0f} m³', 2.3)
    for t, x, y in (('return cell 1', 81, 188.6), ('return cell 2', 85.6, 231.5), ('return cell 3', 78.4, 261), ('return cell 4', 66.6, 297)): label(a, *t2((x if 'cell 4' not in t else 66., y)), 'nozzle' if 1 else t, 2., RE_)
    draw(a, T2(box(*SKID[:4])), '#fbe3b0', INK, .5, 7); draw(a, T2(box(50., 203.5, 53., 211.2)), '#fbe3df', '#b3261e', .5, 4)
    k2 = 200; a = s.view(28, 326, 400, 58, 171.4, -58.8, k2, z=T_['z0']); s.t(28, 390, 'B  Gallery from above, 1:200', 9.5, w='bold'); draw(a, T2(TK.GAL), '#fbf9f5', INK, .4, 1.5); L_ = TK.cut('water_s', 2, T_['z0']+1.2); TK.loops(a, L_, T2, TK.GAL.buffer(-.1), fc='#dfe3e7', z=3)
    for t, (dn, p) in W.items():
        if 'return cell' in t or 'suction cell' in t: p = [q for q in p if q[0] < 60 and q[1] < 247.5] or p
        line(a, [t2(q[:2]) for q in p if q[1] < 248], c_(t), 1.8 if dn == 200 else 1., 6)
    draw(a, T2(box(*SKID[:4])), '#fbe3b0', INK, .5, 5.5); label(a, *t2((54.3, 198.1)), 'DWT-22-1', 2.); draw(a, T2(box(50., 203.5, 53., 211.2)), '#fbe3df', '#b3261e', .5, 4); label(a, *t2((51.5, 207.3)), 'fire pumps, F-213', 2., '#b3261e')
    [label(a, *t2((51.5, y)), f'sand {i+1}', 1.9) for i, (x, y) in enumerate(SF)]; s.bow(440, 352)
    # section
    c = s.view(28, 208, 380, 90, 171.6, .4, 200, kind='section'); s.t(28, 302, 'C  Section along the gallery, seen from inboard, 1:200', 9.5, w='bold'); draw(c, box(172, 4, 246, 15), '#fbf9f5', INK, .4, 1); draw(c, box(172, 14.8, 246, 15), '#b9c0c6', INK, .3, 2); draw(c, box(172, 3.7, 246, 4), '#b9c0c6', INK, .3, 2); draw(c, box(172, 1.4, 246, 3.7), '#f4f5f6', 'none', 0, 1); label(c, 184, 2.2, 'deck 23, corridor with the mains', 2., SOFT)
    [draw(c, box(y, 4.7, y+TK.WINW, 12.7), '#d9ecf7', '#8fb7cc', .2, 1.5) for y in TK.WINS]; [draw(c, box(y-1.4, 4, y+1.4, 9.), '#dfe3e7', INK, .2, 3) for x, y in SF]; draw(c, box(SKID[1], 4, SKID[3], 6), '#fbe3b0', INK, .4, 5); label(c, 198.1, 5., 'DWT-22-1', 1.9)
    line(c, [(172, 13.9), (246, 13.9)], '#3d86ad', .6, 2, (0, (5, 3))); label(c, 176, 13.9, 'water in the tank', 1.9, '#3d86ad')
    for t, (dn, p) in W.items():
        if 'return cell' not in t: line(c, [(q[1], q[2]) for q in p if q[1] < 246], c_(t), 1.6 if dn == 200 else 1., 6)
    for tip, at_, m, q in (((225, 13.3), (229, 16.2), 'suction, z 13.3, over the windows', SU), ((214, 12.8), (208, 17.4), 'clean water back, z 12.8', RE_), ((200.4, 14.4), (192, 16.4), 'fill, 0.50 m over the water', '#0b8f6a'), ((190, 9.7), (184, 11.4), 'to the filters', FI), ((200.4, 3.3), (206, 2.3), 'outlet, fill and drain', '#d0301c')): leader(c, tip, at_, m, 2., q)
    # diagram
    F = lambda p, q, arrow=True, lw=1.8: flow_line(s, p, q, lw, arrow=arrow); s.t(28, 158, 'D  How the water goes', 9.5, w='bold'); flow_box(s, 28, 70, 62, 66, 'Tank', '4 cells a side', '#e3f0f7'); flow_box(s, 128, 100, 44, 30, 'DWT-22', 'pumps 1 + 1', '#fbe3b0'); flow_box(s, 200, 100, 44, 30, 'Sand', '2 of 3 in use'); flow_box(s, 272, 100, 44, 30, 'Minerals', '3 vessels'); flow_box(s, 344, 100, 40, 30, 'UV', '400 J/m²')
    F([(90, 115), (128, 115)], SU); F([(172, 115), (200, 115)], FI); F([(244, 115), (272, 115)], FI); F([(316, 115), (344, 115)], FI); F([(384, 115), (398, 115), (398, 146), (58, 146), (58, 136)], RE_); F([(150, 100), (150, 66), (300, 66)], '#d0301c', lw=1.2); s.t(178, 69, f'outlet {Q_OUT:g} L/s, DN 50', 7, c='#d0301c'); s.t(304, 64, 'cold main CW-23', 7); F([(300, 82), (90, 82)], '#0b8f6a', lw=1.2); s.t(178, 85, f'fill {Q_FILL:g} L/s, DN 50, over an air gap', 7, c='#0b8f6a'); s.t(304, 80, 'cold main CW-23', 7); F([(74, 70), (74, 52), (300, 52)], DR, lw=1.2); s.t(178, 55, 'drain DN 50, interface valve', 7, c=DR); s.t(304, 50, 'vacuum main VD-23', 7)
    y = s.table(516, 548, [('One tank', 92, 'l'), ('', 72, 'r')], [('Water, 4 cells', f"{sum(b['V']):,.0f} m³"), ('Round the filters', f"{b['Q']:.0f} m³/h = {o.Q:.0f} L/s, all in {o.turn:.0f} days"), ('Speed in DN 200', f'{o.v:.1f} m/s'), ('Longest way, cell 4', f'{o.L:.0f} m, {o.loss:.0f} kPa'), ('Pump of the loop', f'{P_CIRC:.0f} kPa, {o.kw:.0f} kW, 1 + 1'), ('Outlet pump', f'{Q_OUT:g} L/s at {P_OUT:.0f} kPa, {o.kwo:.1f} kW'), ('Speed in outlet, fill', f'{o.vo:.1f}, {o.vf:.1f} m/s'), ('Use of the ship, mean', f'{o.day:.1f} L/s'), ('One cell into the others', f'{o.move:.0f} h with one pump'), ('Air at the vent, two fire pumps', f'{o.air:.0f} L/s, {o.va:.1f} m/s')], 7.2, row=5.8, head='Figures')
    words(s, 516, y-12, ['Who feeds whom', f'In normal use deck 13 feeds the ship and these tanks stand full. If the tower runs short, the outlet pump presses into the cold main of deck 23: decks 23 and 24 at once, and up riser GC to the potable tanks of deck 13, {o.lift:.0f} kPa higher. The way into those tanks, over an air gap, is still to be drawn there.', 'Fill', 'From the same cold main by gravity, through level valve LV-22 into the air over the water. Only one of outlet and fill is open: locked by hard wire.', 'Drain', 'Pumps move the water of a cell into the others. The rest, under the suction, goes to the vacuum main.', 'High pipes', 'Suction and return hang under the walkway, over the windows. The suction stands under water pressure: the tank is full to z 13.9.', 'Holes in the wall x ±58', f'0.35 m: y 209.2 and 217.3 at z 4.9; y 188.6 and 231.5 at z 12.8; y 204.0 at z 14.4. 0.15 m: y 200.29 at z 14.4.', 'End wall y 246', '0.35 m at x ±57.4: z 13.3, 12.8, 12.3, 11.8.', 'Bulkhead y 276', '0.35 m at (±54.6, z 8.2), (±57.4, z 11.8).', 'Floor +4, x ±', '53.0, 53.6 and 54.7 at y 200.25 to 200.29: 0.12 m. On deck 23 fill and outlet pass a sprinkler main with 12 mm of overlap in the model: set off on site.'], 100, 60, 32)
    s.notes(['#State', 'A concept with sizes, places and routes (routes/P.json). Filters and vessels stand in the 3D model, the pump set does not.', '#Assumed', 'Losses: sand filters 100 kPa, minerals 50, UV 10. Pumps 65 and 60 %.', '#Not checked', 'Steel of the hull frames and inner wall near the pipes in the water. Holes: set S. Forces at 1.1 g on hangers. Reducing valves on the way back up riser GC.', '#To settle', 'Set M has two air units where F-213 has the fire pumps. The buffer for washing water has no place.', '#See also', 'P-219, F-213, F-231'], size=8.2); keys(s, [('line', SU, '-', 'Suction'), ('line', FI, '-', 'Through the filters'), ('line', RE_, '-', 'Clean water back'), ('line', '#d0301c', '-', 'Outlet to the ship'), ('line', '#0b8f6a', '-', 'Fill'), ('line', DR, '-', 'Drain'), ('line', VE, '-', 'Vent'), ('#fbe3b0', INK, None, 'Pump set')], s.LOW+62); finish(s, pdf)
def jobs(): return [('P-238', sheet, ())]
