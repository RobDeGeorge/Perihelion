"""Sheet F-235: relief of the coolant cistern to space and the valves that shut its walls. Numbers from fire_cist.py"""
import plumb_types
from plumb_draw import *
import fire_cist as FI, plumb_cryo as CR
from plumb_stores import words, keys
RL, LD, SM = '#b3261e', '#7d7468', '#2f7d4f'
def relief(pdf):
    o = FI.calc(); q = CR.calc().cist; CI = CR.CI; r3, r4, r2 = o.r[3], o.r[4], o.r[2]; B, W, M, HT, SK = FI.BORE/2, FI.WALL, FI.MOUTH, FI.HT, FI.SK; zh = FI.HULL[-376.]; fl = CI['z0']
    s = Sheet('F-235', 'Cistern: relief to space, valves at its walls', '1:60, 1:800', 'Four pipes RF-35-1 to 4, two bursting discs in each', where=(-48., box(-60, -384, 60, -304)))
    # A one pipe
    a = s.view(28, 268, 178, 270, 47-5.3, -58.8, 60, kind='section'); s.t(28, 551, 'A  One pipe, y -376, 1:60', 9.5, w='bold'); draw(a, box(42.2, fl-.5, 51.6, fl), '#c9ced2', INK, .5, 2); draw(a, box(42.2, fl, 51.6, fl+.27), LD, 'none', 0, 2); draw(a, box(42.2, zh-.03, 51.6, zh), '#8d9aa4', INK, .4, 2)
    for k in (1, -1): draw(a, box(min(47+k*B, 47+k*(B+W)), zh, max(47+k*B, 47+k*(B+W)), M), INK, INK, .3, 5)
    draw(a, box(47-B, zh, 47+B, M), '#fdf6f5', 'none', 0, 4)
    for i in range(1, 9): z = M-1.5*i+.2; [draw(a, box(min(47+k*(B+W), 47+k*(B+.14)), z-.01, max(47+k*(B+W), 47+k*(B+.14)), z+.01), INK, INK, .2, 5) for k in (1, -1) if zh+.3 < z and abs(z-(fl-.25)) > .4]
    draw(a, box(47-FI.HOOD/2, M+HT, 47+FI.HOOD/2, M+HT+.03), INK, INK, .4, 6); [draw(a, box(min(47+k*FI.HOOD/2, 47+k*(FI.HOOD/2-.02)), M-SK, max(47+k*FI.HOOD/2, 47+k*(FI.HOOD/2-.02)), M+HT), INK, INK, .3, 6) for k in (1, -1)]
    for z in (M-.05, zh+.45): line(a, [(47-B-.12, z), (47-B, z)], INK, 1.4, 7); line(a, [(47+B, z), (47+B+.12, z)], INK, 1.4, 7); line(a, [(47+B*math.cos(t), z+.17*math.sin(t)) for t in [math.pi*i/20 for i in range(21)]], RL, .9, 8)
    draw(a, box(47-FI.COVER/2, zh-.05, 47+FI.COVER/2, zh-.015), SM, INK, .3, 6); draw(a, Point(47+B+.12, fl+1.5).buffer(.1), SM, INK, .3, 8)
    dim(a, (45.2, fl), (45.2, M), 0, txt=f'{M-fl:.1f} m'); dim(a, (47-B, -51.5), (47+B, -51.5), 0, txt='1.10 clear'); dim(a, (43.4, zh), (43.4, M), 0, txt=f'{M-zh:.1f} m')
    for tip, at_, m, c in (((47+FI.HOOD/2, M+.3), (49.2, -43.), 'hood: no lead gets in', INK), ((47.4, M+.08), (49.2, -45.1), 'disc BD-35-1A', RL), ((47+B+.2, fl+1.5), (49.2, -46.5), 'PT-35-1 between\nthe discs', SM), ((49.8, fl+.13), (49.4, -49.6), 'lead after a dump, 0.27 m', LD), ((47+B, -53.6), (49.2, -53.), 'pipe 1,140 x 20,\nempty of air', INK), ((47.4, zh+.55), (49.2, -55.2), 'disc BD-35-1B', RL), ((47.5, zh-.03), (48.9, -58.3), 'cover 1.30 m, flies off on a line', SM)): leader(a, tip, at_, m, 2., c, ha='left')
    label(a, 43.3, fl-.25, 'floor -48', 2.); label(a, 43.2, zh+.35, 'hull', 2.)
    # B plan
    b = s.view(222, 372, 130, 160, -396., -64., 800, z=-48.); s.t(222, 551, 'B  Cistern, plan, bow to the right, 1:800', 9.5, w='bold'); draw(b, T2(box(-60, -384, 60, -304)), '#f3f1ea', INK, .6, 1); draw(b, T2(box(-44, -392, 44, -388)), '#fbf9f5', INK, .4, 1)
    for i, (x, y) in enumerate(FI.RP): draw(b, T2(Point(x, y).buffer(1.1)), '#fdeceb', RL, .6, 6); label(b, *t2((x-(4. if x > 0 else -4.), y)), f'RF-35-{i+1}', 2., RL)
    for x, y in [(e*10., y) for e in (1, -1) for y in (-348.8, -329.2)]: draw(b, T2(Point(x, y).buffer(1.3)), '#e0a07a', INK, .3, 5)
    label(b, *t2((0, -339)), 'four inlets\nof the lead', 2.)
    import json; R_ = []
    for f, c in (('M', '#8b8b3a'), ('P', '#7a4a1e')):
        for e in json.load(open(FI.CR.HERE+f'/routes/{f}.json')) if hasattr(FI.CR, 'HERE') else []: R_.append((e, c))
    g = box(-60, -392, 60, -304)
    for e, c in R_:
        for u, v in zip(e['pts'], e['pts'][1:]):
            if -48.6 < min(u[2], v[2]) and max(u[2], v[2]) < -36 and e['tag'][:3] in ('CVS', 'CVE', 'SU-') and math.dist(u[:2], v[:2]) > .1:
                L = LineString([u[:2], v[:2]]).intersection(g)
                if L.geom_type == 'LineString' and not L.is_empty: line(b, [t2(p) for p in L.coords], c, .5, 4)
    draw(b, T2(box(37.4, -388.3, 38.6, -387.4)), RL, INK, .3, 8); leader(b, t2((38, -387.8)), t2((56, -394.5)), 'XV-35-14', 2., RL, ha='left')
    # C pressure
    X0, Y0, WW, HH = 236, 246, 176, 92; s.t(222, 351, 'C  Pressure in the cistern after a dump', 9.5, w='bold'); s.r(X0, Y0, WW, HH, .4); px = lambda t: X0+WW*t/240; py = lambda p: Y0+HH*(p-90)/70
    for p in range(100, 161, 10): s.p.plot([X0, X0+WW], [py(p)]*2, c='#d9dde1', lw=.4, zorder=1); s.t(X0-2, py(p), f'{p}', 7, ha='right', va='center')
    for t in range(0, 241, 30): s.t(px(t), Y0-5, f'{t}', 7, ha='center')
    s.t(X0+WW/2, Y0-11, 'seconds after the lead has covered the floor', 7, ha='center'); s.t(X0, Y0+HH+2, 'kPa absolute', 7)
    for p, m, c in ((FI.PMAX, 'floor FL7 is made for this, with factor', INK), (FI.PB, 'discs burst', RL), (FI.PS, 'wall valves shut', SM)): s.p.plot([X0, X0+WW], [py(p)]*2, c=c, lw=.9, ls=(0, (5, 3)), zorder=3); s.t(X0+WW-2, py(p)+1, f'{p:.0f}  {m}', 7, ha='right', c=c)
    for n, c, l in ((4, SM, 'four open'), (3, '#1f6fd0', 'three open'), (2, '#c98a00', 'two open')):
        P = [(px(t), py(p)) for t, p, T in o.r[n].H if t <= 240 and p >= 90]; s.p.plot(*zip(*P), c=c, lw=1.7, zorder=5)
    s.t(px(215), py(142), 'two open', 7, c='#c98a00', ha='center'); s.t(px(150), py(121), 'three open', 7, c='#1f6fd0', ha='center'); s.t(px(150), py(100), 'four open', 7, c=SM, ha='right')
    y = s.table(440, 548, [('Relief', 92, 'l'), ('', 66, 'r'), ('', 78, 'l')], [('Lead dumped', '25,000 t at 1,200 K', 'M-260'), ('Air in the cistern', f'{o.V:,.0f} m³', 'P-225'), ('Heat into the air', f'{o.Q:.0f} MW', '10 W/m²K, both faces, M-260'), ('Wall valves shut after', f'{r3.ts:.0f} s', f'at {FI.PS:.0f} kPa'), ('Discs burst after', f'{r3.tb:.0f} s', f'at {FI.PB:.0f} kPa, warm air 376 K'), ('Resistance of one pipe', f'{o.K:.2f}', 'mouth 1.0, discs 0.8, wall 0.15'), ('Air out through three pipes, at first', f'{r3.w:.0f} kg/s', 'speed of sound at the end'), ('Highest pressure, one pipe blocked', f'{r3.peak:.0f} kPa', f'{FI.PMAX:.0f} allowed'), ('Highest pressure, two pipes blocked', f'{r2.peak:.0f} kPa', 'still under the limit'), ('With gas of a broken lead tube, one blocked', f'{o.g[3].peak:.0f} kPa', f'{FI.GAS.m} kg/s at {FI.GAS.T:,.0f} K through DN 600, M-267'), ('Empty to 60 kPa after, three pipes', f'{r3.t60/60:.0f} min', 'then it goes on to vacuum'), ('Free area round the mouth', f'{min(o.annul, o.gap):.1f} x the pipe', 'under the hood'), ('Push on the ship, all four', f'{o.push:.1f} MN', 'upwards, S-162')], 7.4, row=5.9, head='Working')
    y = s.table(440, y-16, [('Way through the wall', 92, 'l'), ('Shuts by itself', 66, 'l'), ('Set, state', 78, 'l')], [('SU-35-2 drain, DN 80', 'XV-35-14, spring and pilot', 'P, drawn'), ('Blind flange DN 150', 'bolted shut in service', 'P'), ('CVS supply air', f'2 dampers, {FI.PS:.0f} kPa, no power', 'M-266, CVD-35-1A, 1B'), ('CVE exhaust air', f'2 dampers, {FI.PS:.0f} kPa, no power', 'M-266, CVD-35-2A, 2B'), ('Four inlets of the lead', 'dump valves', 'maker of the reactor'), ('Relief RF-35-1 to 4', 'discs', 'F, this sheet')], 7.4, row=5.9, head='Every way through the wall')
    words(s, 440, y-10, ['Two discs, vacuum between', f'Both discs burst at {FI.PB:.0f} kPa over vacuum. The pipe between them is pumped empty, so each disc sees the same load at rest: 101 kPa, {101.3/FI.PB*100:.0f} % of its burst pressure. If one leaks, the other holds the air; PT-35-1 to 4 tell it at 10 kPa. With air left between them the second disc would open late.', 'No power needed', f'Discs open by pressure alone. XV-35-14 is held open by a pilot that feels the cistern itself, and shuts by its spring within 2 s at {FI.PS:.0f} kPa. PT-35-5 to 7, two of three, close it a second time and give the alarm.', 'Afterwards', 'The cistern is at vacuum, hot, with lead in it. Doors stay locked. Closing the pipes again: new discs, from outside at the hull, from a ladder at the mouth.'], 118, 60, 30)
    words(s, 28, 250, ['Why four', 'Three are enough. The fourth covers one that does not open or is blocked.', 'What can block it', 'Lead splash: the mouth is 4.0 m over the floor under a hood with a skirt of 0.35 m. Lead stands 0.27 m deep. Ice: none, cistern and pipe are dry. Paint or a ship alongside: the cover must be free, a 5 m circle marked on the hull.', 'Openings in the hull', 'No other outlet and no way of people within 10 m: check with the plan of docking, not done here.'], 88, 60, 30)
    s.t(222, 218, 'What the burst pipe leaves', 9.5, w='bold'); words(s, 222, 212, [f'A burst cooling pipe of the reactor brings up to {o.burst:.1f} t of water into the cistern (set M). Pump SU-35-2 lifts it in {o.fill:.0f} min with one of its two pumps at {q.pump:.0f} L/s, if QT-35-1 reads clean. Until the floor is dry the dump of the lead is not safe: hot lead on water makes steam at once. LT-35-1 over 20 mm gives "cistern wet" at Reactor control.', 'If lead has to go down on that water all the same, the steam adds to the air: 3.8 t of steam at 600 K alone would be 9 kPa. The relief stands that. A steam blast under the lead is not calculated.'], 118, 60, 30)
    y = s.notes(['#State', 'A concept with sizes and places. The pipes are in routes/F.json. Holes, rings and collars: S-162.', '#Assumed', 'Heat to the air stays the same while the air warms: safe side. No heat goes into walls and columns. Discs lose 0.4 of the speed head each.', '#Not calculated', 'Lead dust in the air that leaves. Strength of the discs at 400 K. Shock of the bursting on the ship.', '#Discs', 'Metal, scored, that open without loose parts. Maker to prove 130 kPa, plus and minus 5 %.', '#Check', 'Discs: sight every year, new every 5 years. Cover and line: at each stay in dock.', '#See also', 'P-225 cistern, M-260 lead, S-156, S-162'], size=8.2); keys(s, [('line', RL, '-', 'Relief, discs'), ('line', '#8b8b3a', '-', 'Air ducts, set M'), ('line', '#7a4a1e', '-', 'Drain'), ('#e0a07a', INK, None, 'Inlet of the lead')], y-3); s.bar(222, 362, 800); finish(s, pdf)
def jobs(): return [('F-235', relief, ())]
