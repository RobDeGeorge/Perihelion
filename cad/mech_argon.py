"""Argon of the lead: gas that fills the reactor and the four loops while the lead runs out, cover gas of the free surfaces, argon and oil to the eight valves of the dump, extract of lead dust. Sheet M-263.   run: python mech_argon.py [out.pdf]"""
import math, csv, functools, numpy as np, mech_lead as LD, mech_cond as MC, mech_big as BG; from sheet import *; from types import SimpleNamespace as N
ARG, OILC_, RED_, GR = '#2f7d4f', '#a25a00', '#b3261e', '#6b7680'; R_AR = 208.13
BANK = N(x=80.8, y=-381.9, z=-24., w=1.5, d=2.3, h=6., n=6, bore=.56, l=5.4, p=200e5, end=15e5, t_end=210.)       # upright steel bottles, a bank in each cold bay: middle, floor, outline, bottles, m, Pa full and empty, K at the end
TAP = ((-341., 48.), (-360., 48.)); ZT_ = 18.            # y of the lead loops, x where our pipe ends, height: over the hot pipe, whose jacket ends at 14.45. The tanks with free surface are the CAD set's
RIS = (78.5, -381.); DN = {'DN150': (.1683, .1594), 'DN100': (.1143, .1083)}; WALL_Z = -20.1                       # riser; outside, inside m; height through the double wall and over the hall, 1.3 m under the jackets of the cold lead pipes
T_FILL, HUB = 9., (7.5, -336.5)                          # min; corner of the pipes on the floor under the reactor
@functools.lru_cache(None)
def size():
    o = N(); o.v = LD.STOCK/LD.rho(LD.TM_); o.t = LD.STOCK/LD.md(4)/60; o.q = LD.md(4)/LD.rho(LD.TM_); rho = 1e5/R_AR/293; o.kg = o.v*rho; o.hot = o.v*1e5/R_AR/900; o.vb = 2*BANK.n*math.pi/4*BANK.bore**2*BANK.l
    o.have = o.vb*(BANK.p/R_AR/293/.93-BANK.end/R_AR/BANK.t_end/.94); o.m = o.q*rho; o.mt = o.vb*1.15; r6 = 6e5/R_AR/230     # compressibility of argon at 200 bar and 293 K about 0.93, tables of argon from memory
    v = lambda m, d: m/r6/(math.pi/4*d*d); dp = lambda m, d, L: .016*L/d*r6*v(m, d)**2/2*1.5/1e3
    o.v150, o.v100 = v(o.m/2, DN['DN150'][1]), v(o.m/4, DN['DN100'][1]); o.dp = dp(o.m/2, DN['DN150'][1], 75)+dp(o.m/4, DN['DN100'][1], 60); o.brk = 4*math.pi/4*.5**2*.6*math.sqrt(2*20e3/1.16); return o
@functools.lru_cache(None)
def joints():
    """connections of the eight valves of the dump: {(pipe, u or l, what): (point, direction)}"""
    o = {}
    for r in csv.DictReader(open(f'{HERE}/equipment/lead_dump_connections.csv')):
        for k, n in (('argon to the ram', 'ram'), ('melting plug', 'plug'), ('oil of the drive', 'oil')):
            if k in r['connection']: o[(r['tag'], r['connection'][0].lower(), n)] = (tuple(float(r[a]) for a in 'xyz'), (float(r['dir x']), float(r['dir y'])))
    return o
OD_ = dict(ram=.0213, plug=.0172, oil=.0483); OFF = dict(ram=.40, plug=.55, oil=.70); ZF = dict(ram=-31.72, plug=-31.80, oil=-31.88)
@functools.lru_cache(None)
def pipes():
    """[(system, tag, points, w, h, d)]"""
    o = []; b = BANK
    for k, s in ((1, 'S'), (-1, 'P')):
        X = lambda P: [(k*x, y, z) for x, y, z in P]; o.append(('argon', f'LAR-{s}', X([(b.x, b.y, b.z+b.h), (RIS[0], b.y, b.z+b.h), (RIS[0], RIS[1], b.z+b.h), (*RIS, ZT_), (RIS[0], TAP[1][0], ZT_)]), None, None, DN['DN150'][0]))
        o += [('argon', f'LAR-{s}1', X([(RIS[0], TAP[1][0], ZT_), (RIS[0], TAP[0][0], ZT_), (TAP[0][1], TAP[0][0], ZT_)]), None, None, DN['DN100'][0]), ('argon', f'LAR-{s}2', X([(RIS[0], TAP[1][0], ZT_), (TAP[1][1], TAP[1][0], ZT_)]), None, None, DN['DN100'][0])]
        way = [(b.x-1.5, b.y-.6, -21.5), (b.x-1.5, b.y-.6, WALL_Z), (b.x-1.5, -380.6, WALL_Z), (46.3, -380.6, WALL_Z), (46.3, -370., WALL_Z), (31.2, -370., WALL_Z)]
        way = X(way)+([(31.2, -332.4, WALL_Z), (11.6, -332.4, WALL_Z), (11.6, -332.4, -31.7), (9.62, -334.38, -31.7), (HUB[0]+.1, HUB[1]+.1, -31.7)] if k > 0 else [(-11.6, -370., WALL_Z), (-11.6, -370., -31.7), (-11.6, -355.6, -31.7), (-9.62, -353.62, -31.7), (-HUB[0]-.1, -688-HUB[1]-.1, -31.7)])
        o.append(('argon and oil to the dump valves', f'LDV-{s}', way, .25, .12, None))
    for (t, u, n), (p, e) in joints().items():
        rot = (lambda q: q) if t in ('LD-1', 'LD-2') else (lambda q: (-q[0], -688-q[1], q[2])); q = rot(p); d = e if t in ('LD-1', 'LD-2') else (-e[0], -e[1]); f = OFF[n]; w = (q[0]+d[0]*f, q[1]+d[1]*f); z = ZF[n]; h = (HUB[0]-OFF[n]+.4, HUB[1]+OFF[n]-.4)
        P = [(*h, z), (w[0], h[1], z), (*w, z), (*w, q[2]), q] if t in ('LD-1', 'LD-3') else [(*h, z), (h[0], w[1], z), (*w, z), (*w, q[2]), q]
        o.append(('oil' if n == 'oil' else 'argon', f'{t}-{u}-{n}', [tuple(round(v, 3) for v in rot(a)) for a in P], None, None, OD_[n]))
    return o
def runs(run): return [run(n, t, P, dia=d) if d else run(n, t, P, w, h) for n, t, P, w, h, d in pipes()]
@functools.lru_cache(None)
def clash():
    import mech_lines as LI; A, B, W, I = MC.segs(); W = W.max(1) if W.ndim > 1 else W; bad = []
    for n, t, P, w, h, d in pipes():
        for a, b in zip(P, P[1:]):
            r = max(d or 0, w or 0, h or 0); x = abs(a[0]+b[0])/2; m = 'reactor' if x < 33 else 'heat_s' if a[0] > 0 else 'heat_p'
            if min(abs(a[0]), abs(b[0])) < 33 < max(abs(a[0]), abs(b[0])) and t[:3] == 'LDV': q = sum(BG.hits(m_, (s_*u, a[1], a[2]), (s_*v_, b[1], b[2]), r, r) for s_ in ((1,) if a[0] > 0 else (-1,)) for m_, u, v_ in ((m, max(abs(a[0]), abs(b[0])), 37.5), ('reactor', 32.6, 31.2)))
            else: q = BG.hits(m, a, b, r, r) if math.dist(a, b) > .03 else 0
            q and not (t[:3] == 'LDV' and a[2] == b[2] == -31.7 and abs(b[0]) < 11) and bad.append((t, m, q, [round(v, 1) for v in (*a, *b)]))
            for i in np.flatnonzero(((np.minimum(A, B)-.6 < np.maximum(a, b)) & (np.maximum(A, B)+.6 > np.minimum(a, b))).all(1)):
                g = LI.seg(np.array(a), np.array(b), A[i], B[i])-W[i]/2-r/2
                if g < .02 and I[i][2][:3] not in ('LAR', 'LDV', 'LD-') and I[i][2] != 'CHW NAC' and 'NCH' not in str(I[i]): bad.append((t, str(I[i]), round(float(g), 2)))
    for k, m in ((1, 'heat_s'), (-1, 'heat_p')): b = BANK; q = BG.hits(m, (k*b.x-b.w/2, b.y, b.z+.1+b.h/2), (k*b.x+b.w/2, b.y, b.z+.1+b.h/2), b.d, b.h-.15); q and bad.append(('bank', m, q))
    return bad
def loads(): return [('LDO-29-1', 'Oil unit that shuts the valves of the dump, starboard, only when the lead is at rest', 1.5, 'A'), ('LDO-29-2', 'Oil unit that shuts the valves of the dump, port, only when the lead is at rest', 1.5, 'B')]+[(f'LXF-29-{i+1}', 'Extract with filter for lead dust, '+w, 4., 'AB'[i % 2]) for i, w in enumerate(('hall starboard, fore', 'hall port, fore', 'hall starboard, aft', 'hall port, aft', 'reactor hall'))]
def checks():
    o = size(); return [('Argon for the dump: both banks hold a tenth more than the lead leaves room for, counted cold', o.have >= 1.1*o.kg, f'{o.have:,.0f} kg for {o.kg:,.0f}'), ('Argon for the dump: at most 40 m/s, less than half of the 6 bar lost', max(o.v150, o.v100) < 40 and o.dp < 300, f'{o.v150:.0f} and {o.v100:.0f} m/s, {o.dp:.0f} kPa'), ('Argon for the dump: one bank and the air valves give the whole flow', o.brk+o.q/2 >= o.q, f'{o.brk:.0f} m3/s of air at 20 kPa under the hall'), ('Argon and oil to the dump valves: all 24 connections reached', len(joints()) == 24, f'{len(joints())}'), ('Argon of the lead: banks and pipes clear of model and runs', not clash(), f'{clash()[:4]}')]
def open_points():
    o = size(); return [('Tanks with free surface of the lead loops', f'Our argon pipes DN100 end at x 48 and -48, y -341 and -360, z {ZT_:.0f}, over the hot lead pipes. Place, nozzle DN100 and an air valve DN500 for each tank are missing', '3D CAD set'), ('Argon banks for the dump of the lead', f'{BANK.n} bottles of {math.pi/4*BANK.bore**2*BANK.l*1000:.0f} L at 200 bar in each cold bay, x {BANK.x:g} and -{BANK.x:g}, y {BANK.y:g}, floor -24, {BANK.w:g} x {BANK.d:g} x {BANK.h:g} m, feet 2.5 x 3.0 m, {(o.mt+o.kg*1.1/1000)/2:.0f} t each', 'Structure, Architecture'), ('Pressure of the argon for the rams', '2.0 MPa assumed. The force of the ram and its bore decide', '3D CAD set'), ('Pipes under the reactor', 'They lie on the floor FL7 and rise beside the valves with 0.4 to 0.7 m room. Not tested against the valve blocks and not against the way out of a block of 37 t: the pieces between the opening of the base and the valves have flanges and come off first', '3D CAD set'), ('Hole through the double wall for argon and oil', f'0.35 x 0.25 at y -370.0, z {WALL_Z:g}, both sides', 'Structure'), ('Low oxygen where argon can leak', 'Two sensors at each bank and four in the reactor hall, floor level: argon is heavier than air', 'Control, Fire'), ('Extract for lead dust', 'Five units of 1 m3/s, 4 kW, beside the tanks with free surface. Places follow the tanks', 'Lead: next run')]
def write():
    o = size(); write_csv('M_lead_argon', ['tag', 'system', 'from', 'to', 'size', 'length_m'], [(t, n, ' '.join(f'{v:.2f}' for v in P[0]), ' '.join(f'{v:.2f}' for v in P[-1]), f'{d*1000:.0f} mm' if d else f'bundle {w*1000:.0f} x {h*1000:.0f}', f'{sum(math.dist(a, b) for a, b in zip(P, P[1:])):.1f}') for n, t, P, w, h, d in pipes()])
def points(): return [(f'PT-LAR-{s}{i}', 'Pressure of the argon bank and of the pipe at 6 bar', '0-250 bar', 'Reactor starts only over 180 bar') for s in 'SP' for i in (1, 2)]+[(f'PT-LDP-{i}', 'Pressure in the tubes of the two melting plugs', '0-1 MPa', 'Falls when a plug melts: dump is on') for i in range(1, 5)]+[(f'AT-PB-{i+1}', 'Lead dust in the air, '+w, '0-1 mg/m3', 'Warn 0.03, leave the hall 0.05') for i, w in enumerate(('hall starboard', 'hall port', 'reactor hall', 'cistern', 'extract'))]
def sheet(no, pdf):
    from mech_draw import wrap_text, Dia
    o = size(); f = lambda v, n=0: f'{v:,.{n}f}'; s = Sheet(no, 'Argon for the lead', 'As shown', 'Gas that fills the space of the lead in a dump; argon and oil to the dump valves; lead dust', where=[(-24., box(-83, -384, 83, -304))]); C = lambda n: OILC_ if n == 'oil' else ARG if n == 'argon' else '#5b3f8c'
    s.t(24, 558, '1  From above, 1:400', 10, w='bold'); a = s.view(24, 118, 220, 428, -388., -85.6, 400, z=18.); [draw(a, T2(box(*sorted((k*37, k*83))[:1], y0, max(k*37, k*83), y1)), '#f4f5f7', INK, .5, 1) for k in (1, -1) for y0, y1 in ((-384, -354.4), (-345.6, -304))]; draw(a, T2(box(-33, -388, 33, -300)), '#fbfaf5', INK, .5, 1); draw(a, T2(Point(0, -344).buffer(12.4)), '#e4e7ea', INK, .6, 2); label(a, *t2((0, -344)), 'reactor', 2.3)
    for k in (1, -1):
        for P in ([(k*10.2, -342.567), (k*21.3, -341), (k*52, -341)], [(k*8.437, -349.908), (k*22.9, -360), (k*52, -360)]): draw(a, T2(LineString(P).buffer(1.3, cap_style=2)), '#f3c9a5', GR, .3, 2.5)
        draw(a, T2(box(k*BANK.x-BANK.w/2, BANK.y-BANK.d/2, k*BANK.x+BANK.w/2, BANK.y+BANK.d/2)), '#bfe0c9', INK, .7, 6); [draw(a, T2(Point(k*TAP[i][1], TAP[i][0]).buffer(.8)), 'w', ARG, 1.1, 8) for i in (0, 1)]
    for n, t, P, w, h, d in pipes():
        if t[:3] in ('LAR', 'LDV'): line(a, [t2(p[:2]) for p in P], C(n), 1.5 if t[-1] in 'SP' else 1.1, 6)
    leader(a, t2((80.8, -380.7)), t2((71.5, -376)), 'bank S, 6 bottles', 2.2, INK, 'left'); leader(a, t2((48, -340.2)), t2((42, -330)), 'end DN100, z 18:\\ntank with free surface'.replace('\\n', chr(10)), 2.1, INK, 'left'); label(a, *t2((64, -372)), 'cold bay', 2.); label(a, *t2((62, -315)), 'hot bay', 2.); label(a, *t2((52, -372.6)), 'argon and oil to the valves, z -20.1', 1.9, '#5b3f8c'); label(a, *t2((75.6, -330)), 'DN150 and DN100, z 18', 1.9, ARG); s.bar(24, 104, 400); s.bow(150, 105)
    s.t(268, 558, '2  Under the reactor, floor -32, 1:100', 10, w='bold'); b = s.view(268, 312, 236, 236, -355.8, -11.8, 100, z=-31.7); draw(b, T2(Point(0, -344).buffer(11.7)), '#f4f5f7', INK, .7, 1)
    for i, (x, y) in enumerate(((0, -339), (5, -344), (0, -349), (-5, -344))): draw(b, T2(Point(x, y).buffer(1.35)), 'w', GR, .5, 2, ls='--'); draw(b, T2(Point(x, y).buffer(.44)), '#f3c9a5', INK, .7, 3); label(b, *t2((x, y)), f'LD-{i+1}', 2.1)
    for n, t, P, w, h, d in pipes():
        if t[:3] == 'LD-': line(b, [t2(p[:2]) for p in P], C(n), .9 if n != 'oil' else 1.3, 5); draw(b, T2(Point(P[-1][:2]).buffer(.09)), C(n), C(n), .3, 6)
        if t[:3] == 'LDV': line(b, [t2(p[:2]) for p in P if math.hypot(p[0], p[1]+344) < 14.5], C(n), 2.4, 5)
    for k in (1, -1): label(b, *t2((k*8.0, -344+k*8.7)), 'opening in\\nthe base'.replace('\\n', chr(10)), 1.9)
    leader(b, t2((-2.27, -339)), t2((-7.6, -338.2)), 'upper valve LD-1:\\nram, plug, oil'.replace('\\n', chr(10)), 2.1, INK, 'left'); leader(b, t2((5, -346.3)), t2((8.6, -349.5)), 'lower valve LD-2', 2.1, INK, 'left'); s.bar(268, 302, 100); s.bow(410, 303)
    y = s.table(524, 548, [('Dump of the lead', 98, 'l'), ('', 44, 'r')], [('Lead, t and m3', f'{LD.STOCK/1e6:,.0f},000 / {f(o.v)}'), ('Time with four pipes, min', f(o.t, 1)), ('Gas that has to come in, m3/s', f(o.q, 1)), ('Argon counted cold, 293 K, kg', f(o.kg)), ('Argon if it warms to 900 K, kg', f(o.hot)), ('In both banks, 200 to 15 bar, kg', f(o.have)), ('Volume of 12 bottles, m3', f(o.vb, 1)), ('Weight of the bottles empty, t', f(o.mt)), ('Speed DN150 / DN100 at 6 bar, m/s', f'{o.v150:.0f} / {o.v100:.0f}'), ('Loss to the last tank, kPa', f(o.dp)), ('Air valves, 4 x DN500 at -20 kPa, m3/s', f(o.brk))], 7.2, head='3  How much argon')
    s.table(524, y-16, [('To the valves of the dump', 98, 'l'), ('', 44, 'r')], [('Rams, two for each pipe', '4 x DN15, 2.0 MPa'), ('Melting plugs, two for each pipe', '4 x DN10, 0.5 MPa'), ('Oil to shut the flaps', '2 x DN40'), ('Oil units LDO-29-1, -2', '1.5 kW'), ('Panels, one a side, by the bank', '2')], 7.2, head='4  Small pipes')
    s.t(268, 282, '5  One side, no scale', 10, w='bold'); d = Dia(s); d.box(268, 196, 44, 56, 'argon\\n6 bottles\\n200 bar'.replace('\\n', chr(10)), INK, '#bfe0c9', size=7); L = d.line; L([(312, 240), (420, 240)], ARG, 1.4, arrow=.95); d.valve(330, 240, c=ARG); d.text(340, 248, '6 bar, opens when the\\ndump is ordered or pressure falls'.replace('\\n', chr(10)), 6.4, ha='left'); d.box(420, 222, 60, 34, 'tank with\\nfree surface'.replace('\\n', chr(10)), INK, '#f3c9a5', size=7); L([(450, 256), (450, 268)], GR, 1.); d.text(454, 270, 'air valve DN500, -20 kPa', 6.4, ha='left'); L([(480, 239), (500, 239)], GR, 1., arrow=.9); d.text(482, 230, 'to extract\\nwith filter'.replace('\\n', chr(10)), 6.2, ha='left')
    L([(290, 196), (290, 178), (420, 178)], ARG, .9, arrow=.95); d.valve(330, 178, c=ARG); d.text(340, 184, 'panel, 2.0 MPa, one line for each dump pipe', 6.4, ha='left'); d.box(420, 170, 60, 16, 'rams of LD-1, LD-2', INK, '#eef1f4', size=6.4); L([(290, 178), (290, 156), (420, 156)], ARG, .9, arrow=.95); d.text(340, 162, '0.5 MPa, small bottle, always full', 6.4, ha='left'); d.box(420, 148, 60, 16, 'melting plugs', INK, '#eef1f4', size=6.4); d.box(268, 122, 44, 20, 'oil unit', INK, '#f6e2cf', size=7); L([(312, 132), (420, 132)], OILC_, .9, arrow=.95); d.valve(330, 132, c=OILC_); d.text(340, 138, 'empty while the reactor runs', 6.4, ha='left'); d.box(420, 124, 60, 16, 'dampers of the flaps', INK, '#eef1f4', size=6.4)
    wrap_text(s, 510, 262, ['#Why argon', 'When 25,000 t of lead run out, gas has to take their place, or a vacuum holds the lead back and pulls the tanks in. Air would burn silicon carbide and make lead oxide. Argon does neither.', '#If a bank fails', 'The other still gives half. Then air valves on the tanks let in air from the hall. Dumping goes first.', '#Rams and plugs', 'A ram opens the valve against a stuck knee. One hand valve in the panel opens both valves of one pipe. A plug melts at 1,728 K by itself: the tube loses its argon and the magnet lets go.', '#Oil', 'The oil only shuts the flaps again. Its pipes are blown empty with argon before the reactor starts, so there is no oil beside hot lead except in the dampers.', '#Lead dust', f'Limit 0.05 mg in a m3. Every tank and pump stands in a hood; five units draw 1 m3/s each through a filter H14 and give the air back to the same hall. No opening in the hull. In a dump the discs of the cistern open to space: that gas is not filtered.', '#Cover gas', '120 kPa in the tanks, kept by a small valve from the bank. If the lead warms, argon goes out through the filter.'], 172, 7.8, low=20)
    s.key([('line', ARG, '-', 'Argon', 1.4), ('line', '#5b3f8c', '-', 'Bundle: 2 x DN15, 2 x DN10, DN40', 1.8), ('line', OILC_, '-', 'Oil', 1.2), ('#f3c9a5', GR, None, 'Lead')], 566); s.notes(['#Status', 'Concept for the lead of M-260.', '#From others', '3D CAD set: lead_dump_connections.csv, places of the lead pipes.', '#Assumed', 'Places of the tanks with free surface, pressure of the rams, factor 0.93 for argon at 200 bar.', '#Rule for people', 'Argon is heavier than air and has no smell. After a dump 4.2 t of it can lie in the cistern and in the reactor hall. Nobody goes in there, or to the banks, without a reading of the oxygen first. Sensors at the banks and at floor level in the hall.', '#Set S', 'Feet of a bank spread to 2.5 x 3.0 m: 16 kPa.', '#See', 'M-245, M-251, M-258, M-260, S-154.'], 470); s.save(pdf)
JOBS = [('M-263', sheet, ('M-263',))]
if __name__ == '__main__':
    import sys; load(); print({k: round(v, 1) for k, v in vars(size()).items()}); [print(q) for q in checks()]
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; p = PdfPages(sys.argv[1]); sheet('M-263', p); p.close()
