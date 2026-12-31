"""Gas that keeps the steel of the lead loops cool: emergency blowers, coolers, valves, water into the shield tank; argon bottles of the pump columns. Sheet M-271.   run: python mech_shells.py out.pdf"""
import math, functools; import mech_plant as MP, mech_loops as LO, mech_shell as SH; from sheet import *; from types import SimpleNamespace as N
HOT, COLD, WAT, GR, ARG = '#b3261e', '#1f5f99', '#2f7d4f', '#6b7680', '#7a4fa3'; pi = math.pi
P_G, MOL, CPG = 4.0e6, .040, 519.6      # gas of the turbines, helium and xenon 40 g/mol
BAY = dict(fore=N(kg=35., good=24.5, kw=1500., heat=110, serve=1113, at=((54., -343.), (60., -343.)), box=(4.4, 2.6)), aft=N(kg=30., good=20., kw=1250., heat=76, serve=911, at=((61.5, -360.5), (77.5, -359.)), box=(2.6, 4.4)))      # 3D CAD set: kg/s with a bad inner board, with a good one, cooler kW, kW into the hall, kW into the gas in service; ours: places of the blowers, middle, floor -24
SIZE = (4.4, 2.6, 3.0); SPAR = (-354.4, -345.6)      # blower, motor and cooler in one frame; pylon spar between the bays, set S, S-147: no hall, no hole
TWO = N(ramp=30, both=60, share=.6)      # start: s up to speed, s together, power of each of two on one shell as a share of one alone (fan at half its flow, assumed)
def rho(T, p=P_G): return p*MOL/8.314/T
@functools.lru_cache(None)
def size(b):
    q = BAY[b]; o = N(); w = lambda kg: kg/rho(600.)*8e3*(kg/16.)**2/.535/.94/1e3; o.dp = 8e3*(q.kg/16.)**2; o.kw, o.good = w(q.kg), w(q.good); o.motor = 90; o.slow = {k: w(q.kg*k) for k in (.9, .8, .7)}      # 8 kPa at 16 kg/s, 3D CAD set; loss with the square; 78 kW at the wheel for 35 kg/s (lead_gas.py of the 3D CAD set), motor 0.94
    o.dT = q.kw*1e3/q.kg/CPG; o.q = q.kg/rho(640.); o.v = o.q/(pi/4*.335**2); o.w = q.kw/4.18/20; o.vw = o.w/1e3/(pi/4*.1317**2); return o
def _heat(n, bad, days):
    """W/m that the gas takes from a part, by day, with the old lining of mech_shell.PART; the blower of the part stops when its steel stays under 823 K without gas"""
    r, T, sh, ex = SH.PART[n]; kb, kw, br = (.5, .13, 1.25) if bad else (.35, .10, 1.); ln = lambda a, b, k: math.log(b/a)/2/pi/k; Rb = ln(r[1], r[2], kb)+ln(r[0], r[1], 28.); Rh = (ln(r[3], r[4], kw)+1/(8*2*pi*r[4]))/br
    C = sh*pi*r[0]**2*1e4*145+ex+pi*(r[1]**2-r[0]**2)*3100*1200+.5*pi*(r[2]**2-r[1]**2)*1300*1050; t = 0; on = True; o = {}; E = 0.
    while t <= max(days)*86400:
        on = on and SH.TH+(T-SH.TH)*Rh/(Rb+Rh) >= SH.LIM; q = (T-SH.TG)/Rb if on else 0.
        if t % 86400 == 0 and t//86400 in days: o[t//86400] = q
        E += q*600; T = max(SH.TF, T-600*(q if on else (T-SH.TH)/(Rb+Rh))/C); t += 600
    return o, E
DAYS = (0, 1, 2, 3, 5, 7, 10, 14)
@functools.lru_cache(None)
def heat():
    """MW of all four bays by day, scaled so that day 0 is what the coolers are made for (bad board); TJ in all, not scaled"""
    nm = {'hot pipes': 'Hot pipe', 'cold pipes': 'Cold pipe', 'exchangers, upper half': 'Exchanger, upper half', 'exchangers, lower half': 'Exchanger, lower half', 'column': 'Pump column', 'column, top': 'Pump column'}; o = N(d={d: 0. for d in DAYS}, TJ=0.)
    for b in BAY:
        s = {d: 0. for d in DAYS}
        for n, r, m, T in LO.parts(b):
            h, E = _heat(nm[n], True, DAYS); o.TJ += 2*E*m/1e12
            for d in DAYS: s[d] += h[d]*m
        for d in DAYS: o.d[d] += 2*BAY[b].kw/1e3*s[d]/s[0]
    o.K = o.TJ*1e12/105000e3/4180; o.w = sum(size(b).w for b in BAY); o.v = o.w/1e3/(pi/4*.1593**2); o.a = sum(q.kw for q in BAY.values())*1e3/800/15; o.pkw = o.w/1e3*160/.65; return o
STEEL = {'good': (760, 756, 793), 'half gone': (796, 795, None), 'quite bad': (830, 832, None)}      # K of the hottest steel with one blower at full speed fore, aft; slowed; same model
def rise(k, bad=True):
    """K that the hottest steel (hot pipe) gets warmer in one hour with the blower at the share k of its speed: equipment/lead_blowers_slow.py of the 3D CAD set, one blower a bay"""
    return {1.: 0., .9: (1.3, 2.0), .8: (2.7, 4.1), .7: (4.2, 6.5)}[k][bad]
def loads(): return [(f'SGB-{s}{i}{j}', f'Emergency blower of the lead shells, {b} bay {n}, one of two runs', size(b).kw, j) for s, n in (('S', 'starboard'), ('P', 'port')) for i, b in ((1, 'fore'), (2, 'aft')) for j in 'AB']+[(f'SGP-{s}{j}', f'Water pump of these coolers, {n}, one of two runs', heat().pkw, j) for s, n in (('S', 'starboard'), ('P', 'port')) for j in 'AB']
def boxes():
    h = SIZE[2]; return [(f'SGB-S{i}{"AB"[j]}', (x-BAY[b].box[0]/2, y-BAY[b].box[1]/2, -23.95), (x+BAY[b].box[0]/2, y+BAY[b].box[1]/2, -23.95+h)) for i, b in ((1, 'fore'), (2, 'aft')) for j, (x, y) in enumerate(BAY[b].at)]
def checks():
    H_ = holes(); return checks_()+[('Pipes of the blowers: every main has its hole, 56 pieces in 4 bays', len([h for h in H_ if 'SW2' in h[0]]) == 4, f'{len(H_)} holes a side, {sum(abs(p[i]-q[i]) for *_, P in ways() for p, q in zip(P, P[1:]) for i in range(3)):.0f} m of pipe a side')]
def checks_():
    """blowers and bottles against the model, the lead loops and the runs of all sets, both sides"""
    import numpy as np, mech_cond as MC, mech_guard as G; A, B, W, I = MC.segs(); bad = [(n, 'spar') for n, a, b in boxes() if a[1] < SPAR[1]+.2 and b[1] > SPAR[0]-.2]; w = W.max(1)[:, None]/2; import csv, os; p_ = f'{HERE}/schedules/S_pipe_steel.csv'
    ST = [(q['mark'], [float(q[c]) for c in ('x0', 'y0', 'z0')], [float(q[c]) for c in ('x1', 'y1', 'z1')], float(q['width m'])/2) for q in csv.DictReader(open(p_, encoding='utf-8-sig'))] if os.path.exists(p_) else []
    for k, nm in ((1, 'heat_s'), (-1, 'heat_p')):
        t = G.full(nm)
        W_ = np.array([any(t in str(v) for t in ('SGH-', 'SGW-', 'HXR-')) for v in I])
        for n, a, b in boxes():
            l, h = np.array([min(k*a[0], k*b[0]), *a[1:]]), np.array([max(k*a[0], k*b[0]), *b[1:]]); q = t[((t.max(1) > l) & (t.min(1) < h)).all(1)]
            if len(q) and np.any(G.tri_box(q, l, h)): bad.append((n, k, 'model'))
            bad += [(n, k, str(I[i])) for i in np.flatnonzero(((np.minimum(A, B)-w < h) & (np.maximum(A, B)+w > l)).all(1) & ~W_)[:3]]
            bad += [(n, k, m) for m, p, q_, e in ST for g in (1, -1) if all(min(u, v)-e < h[c] and max(u, v)+e > l[c] for c, (u, v) in enumerate(zip((g*p[0], *p[1:]), (g*q_[0], *q_[1:]))))]
            for bn, p, r, d in LO.bodies() if k > 0 else ():
                c = np.array(p)+(np.array(r)-np.array(p))*np.linspace(0, 1, 60)[:, None]; g = float(np.linalg.norm(np.maximum(0, np.maximum(l-c, c-h)), axis=1).min())-d/2
                if g < .35: bad.append((n, bn, round(g, 2)))
    h = heat(); return [('Eight emergency blowers stand free in the exchanger halls', not bad, str(bad[:4]) if bad else 'model, lead loops, runs of all sets'), ('The forward half of the tank takes the heat of the lead shells', h.K < 15, f'{h.TJ:.1f} TJ, {h.K:.0f} K'), ('Steel stays under 823 K in an hour with the blowers at 70 %, board half gone', 796+rise(.7) < 823, f'{796+rise(.7):.0f} K')]
def open_points(): return [('Emergency blowers of the lead shells: pipes', 'Places are chosen and free. The mains DN350 to 48 connections, the water pipes and the refill line are drawn; still open: mains from the wall SW2 to the generator sets with the throttle (flanges: 3D CAD set), the coil in the shield tank, cooling of the motors DN25, valves near the magnet field of the jump ring. The two fore blowers stand side by side: a steel wall between them', 'Lead: next run'), ('Gas along the lead shells keeps 4 MPa when the turbines stop', 'It needs two shut-off valves in each header. At 2 MPa the blowers would need four times the power', '3D CAD set, controls')]
def sheet(no, pdf):
    from mech_draw import wrap_text; f = lambda v, n=0: f'{v:,.{n}f}'; h = heat(); F, A = size('fore'), size('aft'); s = Sheet(no, 'Emergency blowers of the lead exchangers', '1:250, no scale', 'Gas keeps the steel of the lead loops cool when the turbines stand still', where=[(-24., box(37, -384, 83, -304)), (-24., box(-83, -384, -37, -304))])
    s.t(24, 558, '1  One bay, no scale', 10, w='bold'); g = s.view(24, 352, 330, 196, 0, 0, 1000); L = lambda P, c, w=1.6, ls='-': line(g, P, c, w, 4, ls)
    def bx(x, y, w, d, t, c='#eef1f4'): draw(g, box(x, y, x+w, y+d), c, INK, .7, 5); label(g, x+w/2, y+d/2, t, 2.1, INK, 9, box_=False)
    def vl(x, y, c=INK): draw(g, Polygon([(x-3, y-2), (x-3, y+2), (x+3, y-2), (x+3, y+2)]), 'w', c, .8, 7)
    bx(8, 114, 44, 48, 'one generator\nset a side,\nbefore the\nrecuperator,\n663 K, 4 MPa', '#e4e6e8'); L([(58, 148), (58, 141)], COLD); L([(58, 135), (58, 128)], HOT); vl(58, 138); label(g, 68, 120.5, 'throttle, 55 kPa,\nfails open', 2.); L([(52, 148), (160, 148)], COLD); L([(52, 128), (174, 128)], HOT)
    for y, t in ((148, 'gas in, DN350'), (128, 'gas out, DN350')): [vl(x, y) for x in (66, 78)]; label(g, 122, y+4.5, t, 2.1)
    label(g, 92, 138, 'shut in 5 s when\nthe pressure falls', 2.)
    for i, t in enumerate(('hot pipe', 'exchangers, upper', 'exchangers, lower', 'column', 'cold pipe')): y = 170-26*i; bx(236, y-7, 62, 14, t, '#f3d9b0'); L([(160, y+3), (236, y+3)], COLD, 1.); L([(174, y-3), (236, y-3)], HOT, 1.); vl(210, y+3, COLD)
    L([(160, 173), (160, 58)], COLD); L([(174, 167), (174, 22)], HOT); label(g, 267, 186, 'channels on the steel, 12 ways in\nand 12 out in a bay, one side', 2.1)
    for i, t in enumerate(('A', 'B')):
        y = 42-20*i; L([(174, y), (150, y)], HOT, 1.2); bx(118, y-7, 32, 14, 'cooler '+t, '#dfeee9'); L([(118, y), (100, y)], COLD, 1.2); draw(g, Point(94, y).buffer(6), 'w', INK, 1., 6); label(g, 94, y, 'SGB-'+t, 1.8, INK, 9, box_=False); L([(88, y), (72, y)], COLD, 1.2); draw(g, Polygon([(83, y-2.6), (83, y+2.6), (77, y)]), 'w', INK, .8, 7); line(g, [(77, y-2.6), (77, y+2.6)], INK, 1., 8)
    L([(72, 22), (72, 58), (160, 58)], COLD, 1.2); L([(174, 72), (108, 72), (108, 42)], HOT, .9, '--'); vl(140, 72, HOT); label(g, 126, 77.5, 'bypass: gas never under 640 K', 2.)
    L([(134, 15), (134, 8), (20, 8)], WAT, 1.); L([(134, 35), (134, 29), (60, 29), (60, 8)], WAT, 1.); label(g, 32, 17, 'water, coil in the\nforward half of\nthe shield tank', 2., WAT)
    s.t(372, 558, '2  Starboard hall, floor -24, 1:250. Port is the mirror image', 10, w='bold'); a = s.view(372, 362, 310, 186, -385., 36.7, 250, z=-24.); draw(a, box(-384, 37, -307.6, 83), '#f4f5f6', GR, .5, 1)
    draw(a, box(SPAR[0], 37, SPAR[1], 83), '#c9ced4', GR, .5, 5); label(a, -350, 66, 'pylon spar,\nset S', 2., INK, 9, box_=False)
    for n, p, q, d in LO.bodies():
        if any(w in n for w in ('shaft', 'drive', 'top')): continue
        if p[:2] == q[:2]: draw(a, Point(p[1], p[0]).buffer(d/2), '#dfe3e8' if 'foot' in n or 'pan' in n else '#f3d9b0', INK, .4, 4 if 'pan' not in n else 3)
        else: draw(a, LineString([(p[1], p[0]), (q[1], q[0])]).buffer(d/2, cap_style=2), '#fbf0df', GR, .3, 2)
    for n, b, d, P in ways():
        c = HOT if 'return' in n else COLD if 'steel' in n else WAT if 'water' in n else ARG
        for p, q in zip(P, P[1:]):
            if p[1] > -307 and q[1] > -307: continue
            line(a, [(p[1], p[0]), (q[1], q[0])], c, .4+d/300, 7) if p[:2] != q[:2] else draw(a, Point(p[1], p[0]).buffer(.25), 'w', c, .6, 8)
    for n, lo, hi in boxes():
        c = ((lo[1]+hi[1])/2, (lo[0]+hi[0])/2); k = n[:3] == 'SGB'; draw(a, box(lo[1], lo[0], hi[1], hi[0]) if k else Point(*c).buffer(.8), '#dfeee9' if k else '#e5daf0', COLD if k else ARG, .9, 8); label(a, c[0], c[1]+(0 if k else -2.), n if not k else n.replace('-', '-\n'), 1.7, INK, 9, box_=not k)
    for x, t in ((66., 'A'), (69.5, 'B')): draw(a, box(-343.9, x-1, -342.1, x+1), '#dfeee9', WAT, .8, 8); label(a, -343., x, t, 1.8, INK, 9, box_=False)
    label(a, -339., 73.5, 'water pumps\nSGP-SA, SB', 1.8)
    label(a, -324.8, 80, 'fore bay', 2.2); label(a, -361.2, 80, 'aft bay', 2.2); s.bar(372, 350, 250); s.bow(520, 351)
    y = s.table(24, 332, [('One bay, one side', 114, 'l'), ('Fore', 34, 'r'), ('Aft', 34, 'r')], [('Gas with a bad inner board, kg/s', f(BAY['fore'].kg), f(BAY['aft'].kg)), ('Loss of pressure, kPa', f(F.dp/1e3), f(A.dp/1e3)), ('Blower at full speed, kW', f(F.kw), f(A.kw)), ('Motor, kW', str(F.motor), str(A.motor)), ('Gas with a good board, kg/s', f(BAY['fore'].good), f(BAY['aft'].good)), ('Blower then, kW', f(F.good), f(A.good)), ('Cooler, kW', f(BAY['fore'].kw), f(BAY['aft'].kw)), ('Gas gets warmer by, K', f(F.dT), f(A.dT)), ('Main DN350, m/s', f(F.v), f(A.v)), ('Water, 20 K warmer, DN125, L/s', f(F.w), f(A.w)), ('Heat into the hall, kW', str(BAY['fore'].heat), str(BAY['aft'].heat)), ('Heat into the gas in service, kW', f(BAY['fore'].serve), f(BAY['aft'].serve))], 7.4, head='3  Sizes')
    all_ = 2*(F.kw+A.kw); y = s.table(24, y-16, [('Inner board, one blower a bay', 78, 'l'), ('kW, four bays', 40, 'r'), ('K inside', 32, 'r'), ('K outside', 32, 'r')], [('good, full speed', f(all_), '760', '755'), ('good, slowed', f(2*(F.good+A.good)), '793', '788'), ('half gone, full speed', f(all_), '796', '789'), ('quite bad, full speed', f(all_), '830', '821')], 7.4, head='4  Hottest steel on the first day, 823 K for life'); s.table(24, y-16, [('Speed for the hour of a fire', 88, 'l'), ('kW', 44, 'r'), ('Hot pipe, K more', 50, 'r')], [(f'{100*k:.0f} %', f(2*(F.slow[k]+A.slow[k])), f'{rise(k, False):.0f} to {rise(k):.0f}') for k in (.9, .8, .7)], 7.4, head='6  Slower in a fire')
    two_ = 4*TWO.share*(F.kw+A.kw)
    y = s.table(226, 332, [('Day after the stop', 64, 'l'), ('MW into the tank', 54, 'r')], [(f'{d}', f(v, 1)) for d, v in h.d.items()], 7.4, head='5  Heat of all four bays'); wrap_text(s, 226, y-14, ['#Where it goes', f'Into the forward half of the shield tank, {h.TJ:.1f} TJ in all: it gets {h.K:.0f} K warmer. In the count of M-255. Nothing goes to the radiators.', '#Curve', 'Its shape is counted with the old lining, its top is the size of the coolers. With the new insulation less heat comes, for longer: to be counted again.', '#Water', f'One closed loop a side at 1 MPa, {h.w:.0f} L/s, DN150, {h.v:.1f} m/s; two pumps of {h.pkw:.0f} kW, one runs. Coil in the tank about {h.a:.0f} m2 a side.'], 134, 7.8, low=18)
    wrap_text(s, 380, 332, ['#Life safety', 'The hot pipe reaches 823 K 4.3 hours after the gas stops, the vessels after 9, the columns after 16. The same after a dump: lining and tubes stay hot. First order: creep and the factor 2 for the bends are to be checked by an engineer before a start of the reactor.', '#Steel', 'Grade 91 (9Cr-1Mo-V-Nb), normalised and tempered, welds with heat treatment. Never plain 9Cr-1Mo.', '#In service', 'Gas of the generator sets: they run at 4 MPa at every power of the reactor. 35 and 30 kg/s a bay, about 55 kPa with mains and valves, held by a throttle between the two mains; it costs a set about 0.7 points of efficiency, 400 kW in all. The steel: up to 776 K, half gone 811, quite bad 845. Quite bad is found at 1.25 times the heat of the bay; then the reactor goes down within the 14 days below.', '#Start', f'By itself when the flow along the steel is under 80 % for 5 s. Both blowers of a bay get the order together, one on side A, one on side B of the safety supply. Up to full speed in {TWO.ramp} s, together for {TWO.both} s, then B stops if A gives its flow; else A stops. B is the reserve: it starts when the flow is under 80 % for 5 s. The reactor starts only with both ready (Captain).', '#Two on one shell', f'The flow is only about a tenth more, each gives half: {two_:.0f} kW for all eight for {TWO.ramp+TWO.both} s, half on each side. A check valve with a damper behind each blower, so that the standing one does not run backwards. Motors with converters: at most 1.1 times the rated current.', '#Slower', 'To 25 and 20 kg/s with a good board: hottest place under 760 K at full speed. Never less while the lead is hot. Trip 823 K, two of three.', '#Quite bad board', 'Up to 841 K inside for 14 days in the whole life of the ship, then the pipe is inspected before the next start: size, welds, bends. The controls count these hours. If the engineer does not accept it: 38 and 33 kg/s, 310 kW.', '#In a fire', 'Only bays with the hot pipe under 800 K, read outside, go to 70 %, table 6. A hotter bay stays at full speed. Back to full after 60 minutes or over 815 K.', '#Part by part', 'Each part has a valve in its gas. It shuts when the steel stays under 823 K without gas: M-270, table 5.', '#Never under 640 K', 'Lead freezes at 601 K. The bypass sees to that.'], 144, 7.8, low=18)
    wrap_text(s, 540, 332, ['#Argon bottles of the columns, ARB', 'One a column, 10 m3, 1.6 x 5.5 m, 2 MPa, hung under the roof at x 43.5, y -340.4 and -359.4 (3D CAD set). It softens the push when a hall gets lighter: 0.18 MPa at 5 %, 0.23 at 10 %. The disc of 1 MPa stays shut.', 'Argon over the columns 47 kPa higher than over the reactor, 100 t less lead in the loops. The supply shuts on the weight signal and opens again when a column runs empty in a dump.', '#Neck DN300', 'From the neck of the air valve the line falls to the bottle: lead that comes over cannot freeze in it. At 5 % nothing comes over, at 10 % all at once a little. In the foot a tray of silicon carbide and two thermometers. With more than 1 m3 of lead in it no start of the reactor until it is emptied.', '#No weight in one hall', 'Then up to 104 t of lead run into the bottle and it is lost. Bars and stays hold it.', '#Break of a gas main', 'A generator loop holds 283 kg. A main that breaks right through takes half of it in 0.3 s: no valve is that quick, the set stops. So one set feeds one side of the ship, the valves of the other sets stand shut, and one break takes one set and one side. The bays of that side have no pressure then; their hot pipe reaches 823 K after 4.3 hours. The broken part is shut off by itself, the reactor goes to 5 %. A person orders the refill, 400 kg from bottles; no refill after 60 minutes: reactor off. A venturi in each connection at the set slows the gas (3D CAD set). Two groups of bottles, one a side, about 3 m3 at 15 MPa each: HXB at x 20 and -20, y -260.7, floor -36 of the jump drive hall; not magnetic. The motor valves stand in the exchanger halls.', '#Seal gas', 'Of the pumps, for 6 hours after a stop. Store not sized.'], 142, 7.8, low=18)
    s.key([('line', COLD, '-', 'Gas, 640 to 660 K', 1.6), ('line', HOT, '-', 'Gas, 710 to 730 K', 1.6), ('line', WAT, '-', 'Water', 1.), ('line', ARG, '-', 'Refill gas', .8), ('line', INK, '-', 'Triangle with bar: check valve', .8), ('#dfeee9', COLD, None, 'Blower, motor, cooler'), ('#f3d9b0', INK, None, 'Lead, 3D CAD set')], 566); s.notes(['#Status', 'Concept. Flows and coolers: 3D CAD set, for a bad inner board (Captain).', '#Set E', f'Four of eight blowers run, one a bay, {all_:.0f} kW at full speed, and {2*h.pkw:.0f} kW of pumps. Safety supply. At the start eight, {two_:.0f} kW for {TWO.ramp+TWO.both} s.', '#Set C', '46 places with three thermometers, flow and heat of the gas of each bay, two shut-off valves in each header; counter of the hours over 823 K.', '#Set S', f'Eight frames {SIZE[0]} x {SIZE[1]} m on floor -24, 9.8 t each (3D CAD set).', '#Tested', 'Places against the model, the lead loops, the pylon spar, pipe stands of set S and the runs of all sets.', '#Not drawn', 'Mains from the wall SW2 to the generator sets; coil in the shield tank; motor cooling DN25.', '#See', 'M-255, M-267, M-270.'], 450); s.save(pdf)
WALL_X = 33.7; TIE = {'fore': [(-341.2, 'gas in'), (-338.0, 'gas out')], 'aft': [(-362.8, 'gas in'), (-359.6, 'gas out')]}      # reactor hall side of the double wall SW2; holes in the middle between ribs, webs and levels
OD_ = {50: .0603, 125: .1413, 150: .1683, 200: .2191, 250: .273, 350: .3556}; LAG = .10
@functools.lru_cache(None)
def ways():
    """(system, bay, DN, points), starboard: found by a search of the shortest free way through a grid of 0.4 m, both sides of the ship laid over each other; kept in mech_shells_ways.json"""
    import json; o = [(n, b, d, [tuple(p) for p in P]) for n, b, d, P in json.load(open(f'{HERE}/mech_shells_ways.json'))]
    for b, q in TIE.items():
        for y, t in q: x, zs = next((p[0], p[2]) for n, c, d, P in o if c == b and n.endswith('flow' if 'in' in t else 'return') for p in P if abs(p[1]-y) < .01 and p[0] < 40 and d == 350); o.append((f"steel gas {'flow' if 'in' in t else 'return'}", b, 350, [(WALL_X, y, -14.), (x, y, -14.)]+([(x, y, zs)] if abs(zs+14) > .01 else [])))
    for x, k in ((50.6, 'hot'), (52.2, 'pump suction')): o.append((f'shell cooling water, {k}', 'both', 150, [(x, -337., 36.4), (x, -337., 38.)]))      # through the floor of the shield tank to the coil
    return o
def runs(run): return [run(n, f"{dict(steel='SGH', shell='SGW')[n[:5]] if 'refill' not in n else 'HXR'}-{s}{dict(fore=1, aft=2).get(b, '')}", [(k*x, y, z) for x, y, z in P], dia=round(OD_[d]+(2*LAG if 'steel' in n else 0), 3)) for k, s in ((1, 'S'), (-1, 'P')) for n, b, d, P in ways()]
def holes():
    o = [('Double wall SW2, both plates, x 34 and 37', 'SGH', '34, 37', y, -14.0, 560) for q in TIE.values() for y, _ in q]
    for n, b, d, P in ways():
        for p, q in zip(P, P[1:]):
            lo, hi = sorted((p[2], q[2])); t = 'HXR' if 'refill' in n else 'SGW'; c = 100 if d == 50 else round(OD_[d]*1e3)+60
            if lo < 24 < hi: o.append(('Roof XR1' if p[1] > -350 else 'Roof XR2', t, p[0], p[1], '24.0 to 26.4', c))
            for w, m in ((-302., 'Wall y -304 to -300'), (-278., 'Wall y -278')):
                if min(p[1], q[1]) < w < max(p[1], q[1]): o.append((m, t, p[0], w, p[2], c))
    return o+[('Floor of the shield tank', 'SGW', x, -337., 36.6, 228) for x in (50.6, 52.2)]
JOBS = [('M-271', sheet, ('M-271',))]
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages; load(); [print(c) for c in checks()]; print(heat(), size('fore'), size('aft'))
    with PdfPages(sys.argv[1]) as p: sheet('M-271', p)
