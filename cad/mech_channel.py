"""Covered channels for the sodium pipes over the hull, from the shoulder to the pump housing, one to each side: sheet M-259. Pipes in mech_lines.way().   run: python mech_channel.py [out.pdf]"""
import math, functools, numpy as np, mech_lines as LI; from sheet import *; from types import SimpleNamespace as N
HULL = ((37.2, 63.1), (29.75, 63.1), (22.9, 84.), (3.5, 84.)); H_, Y_C, BOX_ = 1.2, (-384.1, -380.7), (30.62, -387.8, 37.2, -380.7)      # line of the hull plate, x z; height of the cover at right angles; y of its flanks, upright on the hull; the wider piece on the shoulder, x y, where the pipes step 3 m to the bow, to pass between the windows
FACE = ((37.2, 63.1), (36.8, 64.3), (30.62, 64.3), (23.77, 85.2), (3.5, 85.2)); Y_P = {'outer hot': LI.Y_SL[0, 1], 'inner hot': LI.Y_SL[0, 0], 'inner cold': LI.Y_SL[1, 0], 'outer cold': LI.Y_SL[1, 1]}; WALLS = (-382.40,); HP_ = .56      # wall between the two loops; middle of the pipes over the hull
PITCH_S, OUT_T, G = 3., .008, 1.1*9.81; M_CAD = 70.      # m between frames; m of the walls; weight of one channel with pipes full of sodium, t, 3D CAD set
def ways(): return {k: LI.way(c, i) for k, c, i in (('outer hot', 'A2', 0), ('inner hot', 'A1', 0), ('inner cold', 'A1', 1), ('outer cold', 'A2', 1))}
def outside(P): j = next(i for i, p in enumerate(P) if p[2] > 63); return P[j:]
@functools.lru_cache(None)
def size():
    s = LI.sodium(); o = N(s=s); o.L = {k: sum(math.dist(a, b) for a, b in zip(outside(P), outside(P)[1:])) for k, P in ways().items()}; od, wt = s.p[2]/1000, .0063; o.na = math.pi/4*(od-2*wt)**2*LI.rho_na(450.); o.pipe = math.pi*(od-wt)*wt*7900; o.jack = math.pi*LI.JACKET*.003*7900; o.ins = math.pi/4*(LI.JACKET**2-od**2)*130; o.m1 = o.na+o.pipe+o.jack+o.ins
    o.len = sum(math.dist(a, b) for a, b in zip(FACE[1:], FACE[2:])); o.mass = M_CAD; o.run = M_CAD*1e3/o.len; o.F = o.run*PITCH_S*G/1e3
    o.q = 2*math.pi*LI.K_INS*(LI.HOLD+100)/math.log(LI.JACKET/od); o.W = 90.; o.kw = o.W*sum(o.L.values())/1e3; o.grow = {k: LI.EXP*(s.T[0 if 'hot' in k else 1]-293)*1000*max(math.dist(a, b) for a, b in zip(outside(P), outside(P)[1:])) for k, P in ways().items()}; cap = o.na*1.38+o.pipe*.5; o.cool = cap*(LI.HOLD-98)/(o.q/1e3)/3600; o.frz = o.cool+o.na*113/(o.q/1e3)/3600; return o
@functools.lru_cache(None)
def near():
    """(lowest jacket over the plate m, windows under the cover or within 0.5 m of it, nearest escape pod m)"""
    import mech_cond as MC, csv, os; J, V, p = [], [], 99.
    for k in (1, -1):
        for P in ways().values():
            Q = outside(P)
            for a, b in zip(Q[1:], Q[2:]):
                for t in np.linspace(0, 1, 30):
                    x, y, z = np.add(a, np.subtract(b, a)*t)
                    if 4.2 < x < 22.4 or x > 31: J.append(z-LI.JACKET/2-MC.top(k*x, y, .05))
                    elif 24.2 < x < 29.4: J.append((z-MC.top(k*x, y, .05))*.31-LI.JACKET/2)      # square to the slope
    mid = [(k*x, -382.4, z) for k in (1, -1) for (x0, z0), (x1, z1) in zip(FACE[1:], FACE[2:]) for x, z in zip(np.linspace(x0, x1, 25), np.linspace(z0, z1, 25))]
    for d in DK.values():
        for r in d.rooms:
            for q in getattr(r, 'wins', []):
                x, y = float(q[0]), float(q[1])
                if 63 < d.z+1.5 < 86 and abs(x) > 20: g = max(Y_C[0]-y, y-Y_C[1])-WINW/2; g < .5 and V.append((r.id, d.no, round(x, 1), round(y, 2), round(g, 2)))
    f = f'{HERE}/schedules/A_escape.csv'
    if os.path.exists(f):
        for r in csv.DictReader(open(f)):
            try: p = min(p, min(math.dist((float(r['x']), float(r['y']), float(r['z'])), u) for u in mid)-2.)
            except (KeyError, ValueError, TypeError): pass
    return min(J), V, p
def checks():
    o = size(); j, w, p = near(); return [('Sodium channel over the hull: jackets clear of the plate, both sides', j >= .08, f'{j:.2f} m'), ('Sodium channel covers at most two windows a side, deck 3 only', all(q[1] == 3 for q in w if q[4] < 0) and sum(g < 0 for *_, g in w) <= 4, f'{w}'), ('Sodium channel: pipes fit between the flanks', min(min(Y_P.values())-LI.JACKET/2-Y_C[0], Y_C[1]-max(Y_P.values())-LI.JACKET/2) >= OUT_T+.12, f"{min(Y_P.values())-LI.JACKET/2-Y_C[0]:.2f} m to the outside of the cover"), ('Sodium channel: each heating circuit alone holds 120 degC', o.W >= 1.2*o.q, f'{o.W:.0f} W/m for {o.q:.0f}')]
def open_points():
    o = size(); return [('Sodium pipes over the hull: covered channel, one to each side', f'Seen from outside: {Y_C[1]-Y_C[0]:.1f} m wide, {H_} m high, from the shoulder at x 37 over the slope to the pump housing, M-259. It covers two windows a side of the observation rooms on deck 3; all other windows stay free. {o.mass:.0f} t a side, supports every {PITCH_S:.0f} m, {o.F:.0f} kN each at 1.1 g', 'Owner: looks; structure; exterior model'), ('Sodium channel: heating', f'Two circuits, {o.kw:.0f} kW a side each, one runs. Without heating the sodium starts to freeze after {o.cool:.0f} h. A frozen pipe is melted from the open end on, never from the middle: melting sodium needs 2.7 % more room', 'Electrical: life safety supply; control')]
def write(): write_csv('M_sodium_channel', ['item', 'x', 'y', 'z', 'note'], [('hull line', x, -382.4, z, 'starboard, port mirrored') for x, z in HULL]+[('outside of the cover', x, '-384.1 to -380.7', z, 'flanks upright on the hull') for x, z in FACE]+[('wider piece on the shoulder', f'{BOX_[0]:g} to {BOX_[2]:g}', f'{BOX_[1]:g} to {BOX_[3]:g}', 64.3, 'top')]+[(k, *p, 'middle of the pipe, jacket 0.60') for k, P in ways().items() for p in outside(P)])
def sheet(no, pdf):
    from mech_draw import wrap_text
    o = size(); nr = near(); s = Sheet(no, 'Sodium pipes over the hull: covered channels', '1:200, 1:25', 'One channel to each side of the ship. Starboard drawn, port is the mirror image', where=[(70., box(*sorted((k*37.2, k*3.5))[:1], Y_C[0], max(k*37.2, k*3.5), Y_C[1])) for k in (1, -1)]); HO, CO_, AR = LI.HOTC, LI.COLC, LI.ARC; SKIN, WA = '#aab4bd', '#b3261e'
    s.t(24, 558, '1  Section at y -382.4, looking forward, starboard, 1:200', 10, w='bold'); a = s.view(24, 372, 230, 172, -2., 60.5, 200, kind='section'); draw(a, Polygon([(-2, 60.5), (44, 60.5), (44, 63.1), *HULL[1:], (-2, 84.)]), '#eef1f4', 'none', 0, 1); line(a, [(44, 63.1), *HULL[1:], (-2, 84.)], INK, 1.2, 3); draw(a, box(-2, 84, 3.5, 93.3), '#dfe4e8', INK, .6, 3); label(a, .8, 88.5, 'pump\nhousing', 2.2); draw(a, Polygon([*HULL, *FACE[::-1]]), SKIN, INK, .7, 4)
    P = outside(ways()['inner hot']); draw(a, LineString([(p[0], p[2]) for p in [(35., 0, 60.5)]+P]).buffer(.3, join_style=2, cap_style=2), '#fde3d0', HO, .5, 5); line(a, [(36., 60.5), (36., 63.6)], HO, .8, 4)
    for (x, z), q in zip(FACE, ((38.4, 61.4), (39.2, 66.6), (33.2, 67.6), (27.0, 87.2), (8., 87.6))): draw(a, Point(x, z).buffer(.18), 'w', INK, .6, 8); leader(a, (x, z), q, f'x {x:g}, z {z:g}', 2.2, INK, 'left')
    label(a, 12, 73, 'hull, decks 3 to 6', 2.6, '#6b7680'); leader(a, (27.6, 73.9), (31.5, 77), 'channel, colour and\njoints of the hull plates', 2.3, INK, 'left'); s.bar(24, 362, 200)
    s.t(284, 558, '2  Cut through the channel at right angles to the hull, 1:25', 10, w='bold'); b = s.view(284, 446, 224, 104, -385.2, -.75, 25, kind='section'); draw(b, box(-385.2, -.18, -379.6, 0), '#dfe4e8', INK, .4, 1); label(b, -380.0, -.09, 'hull plate', 2.1); r_ = lambda d: box(Y_C[0]+d, -.5, Y_C[1]-d, H_-d).buffer(-.15).buffer(.15).intersection(box(-386, 0, -379, 2)); draw(b, r_(0), SKIN, INK, .7, 2); draw(b, r_(OUT_T*2), 'w', INK, .5, 3)
    for k, y in Y_P.items(): c = HO if 'hot' in k else CO_; draw(b, Point(y, HP_).buffer(LI.JACKET/2), '#fbeedd', c, .7, 6); draw(b, Point(y, HP_).buffer(o.s.p[2]/2000), 'w', c, 1., 7); label(b, y, HP_, k.replace(' ', '\n'), 1.9, c, 9); draw(b, box(y-.18, .0, y+.18, .2), '#8d979f', INK, .3, 4)
    for y in WALLS: draw(b, box(y-.01, 0, y+.01, H_-.11), INK, INK, .4, 5); [draw(b, box(y+q-.015, 0, y+q+.015, H_-.11), '#f3d6d2', WA, .3, 4.5) for q in (-.025, .025)]
    leader(b, (WALLS[0], .95), (-381.4, 1.5), 'wall between the loops, 8 mm,\n30 mm board on both faces', 2.1, WA, 'left'); leader(b, (-383.4, H_-.05), (-385.1, 1.5), 'walls 8 mm, lids 6 mm: they break a stone,\njacket and wool behind them catch it', 2.1, INK, 'left'); dim(b, (Y_C[0], -.36), (Y_C[1], -.36), 0, 6); dim(b, (-380.35, 0), (-380.35, H_), 0, 6); [dim(b, (p, -.55), (q, -.55), 0, 5) for p, q in zip(sorted([Y_C[0], *Y_P.values()]), sorted([*Y_P.values(), Y_C[1]]))]; s.t(284, 428, 'Left is aft. Seen from the middle of the ship.', 7.5); s.bar(284, 416, 25)
    s.t(524, 558, '3  At the shoulder, from above, 1:50', 10, w='bold'); c = s.view(516, 394, 169, 156, -388.95, -37.6, 50, z=0.); draw(c, T2(unary_union([box(*BOX_), box(29.8, Y_C[0], 37.2, Y_C[1])])), '#eef1f4', INK, .8, 1)
    for k, P in ways().items(): co = HO if 'hot' in k else CO_; draw(c, T2(LineString([p[:2] for p in outside(P)]).buffer(.3, join_style=2, cap_style=2)), 'w', co, .6, 5 if 'inner' in k else 4); p = outside(P)[0]; draw(c, T2(Point(p[:2]).buffer(.3)), '#fde3d0' if 'hot' in k else '#efe4c8', co, .6, 6); label(c, *t2(p[:2]), k.replace(' ', '\n'), 1.9, co, 9)
    for L in ([(29.8, WALLS[0]), (35.5, WALLS[0]), (35.5, -387.8)],): line(c, [t2(p) for p in L], INK, 1.6, 7)
    for q, m in ((35., 'A1'), (36., 'A2')): draw(c, T2(Point(q, LI.Y_AR).buffer(LI.AR_D/2)), 'w', AR, .7, 6); label(c, *t2((q, LI.Y_AR)), m, 1.9, AR, 9)
    leader(c, t2((34.8, LI.Y_AR)), t2((33.2, -388.75)), 'argon outlets,\nend in space', 2.1, AR, 'left'); s.bar(524, 380, 50); s.bow(640, 381)
    g3 = lambda p: '({:.2f}, {:.2f}, {:.2f})'.format(*p); y_ = s.table(24, 340, [('Middle of the pipe, x, y, z', 60, 'l'), ('at the shoulder', 72, 'l'), ('turns', 118, 'l'), ('foot of the slope', 72, 'l'), ('top of the slope', 72, 'l'), ('pump housing', 72, 'l'), ('m', 16, 'r')], [(k, *([g3(outside(P)[0]), '; '.join(f'{p[0]:g}, {p[1]:.2f}' for p in outside(P)[1:-3]), *map(g3, outside(P)[-3:])]), f'{o.L[k]:.0f}') for k, P in ways().items()], 7., head='4  Way of the pipes, starboard: A1 inner, A2 outer. Port the same with x minus: B2 inner, B1 outer')
    y2 = s.table(24, y_-18, [('One channel', 128, 'l'), ('', 90, 'r')], [('Length on the hull, outside', f'{o.len:.0f} m'), ('A metre weighs: full pipes / all together', f'{4*o.m1:.0f} / {o.run:.0f} kg'), ('Weight of one channel, 3D CAD set', f'{o.mass:.0f} t'), (f'Each support, every {PITCH_S:.0f} m, at 1.1 g', f'{o.F:.0f} kN'), ('Fall back to the riser: roof / shoulder', '1:210 / 1:100'), ('Growth of the longest piece, hot / cold', f'{max(v for k, v in o.grow.items() if "hot" in k):.0f} / {max(v for k, v in o.grow.items() if "cold" in k):.0f} mm'), ('Loss of a pipe that stands at 120 degC', f'{o.q:.0f} W/m'), ('Heaters: two circuits, each', f'{o.W:.0f} W/m, {o.kw:.0f} kW'), ('Heating fails: starts to freeze / is solid', f'{o.cool:.0f} h / {o.frz:.0f} h'), ('Jackets over the hull plate', f'{nr[0]:.2f} m'), ('Windows under the cover', '; '.join(f'{r} y {y}' for r, d, x, y, g in nr[1] if g < 0) or 'none'), ('Nearest escape pod', f'{nr[2]:.0f} m' if nr[2] < 99 else 'over 97 m')], 7.2, head='5  Figures')
    wrap_text(s, 262, y_-20, ['#Why outside', 'In space there is no air, so leaking sodium does not burn. Inside, the pipes would have to pass over the shield tank and through decks 3 to 6.', '#Place', 'On the slope between y -384.1 and -380.7, the windows beside it keep a frame. There decks 4, 5 and 6 have no window. On deck 3 two windows of the observation room on each side are covered. On the shoulder the pipes step 3 m to the bow, under a wider cover.', '#Apart', 'The two channels lie on both sides of the ship: one stone cannot take all four loops. In a channel stands a steel wall between the two loops.', '#Drain', 'Everything falls to the riser. No low place on the hull.', '#Leak', 'A wire sensor on the floor of both halves and nitrogen pressure in every jacket. Alarm: pump stops, valves of this loop shut, loop drains.'], 200, 8.6, low=20)
    wrap_text(s, 476, y_-20, ['#Never frozen', f'Two heating circuits on every pipe on different supplies, life safety. One is enough. If both fail, there are {o.cool:.0f} h until sodium starts to freeze: drain the loop into its tank NCT before that.', '#Supports', 'A frame over the hull frames under each. One holds fast in the middle of the slope, the others slide. The corners take the growth.', '#Cover', 'Half lids of 3 m, 300 kg, hinged on the outer walls: one loop can be opened while the other runs. Open to space through two vents. In a dock argon goes in first.', '#Hull', 'Four pipes and two argon outlets pass the shoulder in bellows, z 63.05.'], 200, 8.6, low=20)
    s.t(24, 220, '6  From starboard, 1:150: the slope and the windows', 10, w='bold'); e = s.view(24, 34, 196, 178, -396., 61., 150, kind='section'); draw(e, box(-396, 61, -366.6, 63.1), '#eef1f4', INK, .5, 1); draw(e, box(-396, 63.1, -366.6, 84), '#f7f8f9', INK, .5, 1); draw(e, box(-396, 84, -366.6, 87.7), '#dfe4e8', INK, .5, 1); draw(e, box(Y_C[0], 63.1, Y_C[1], 85.2), SKIN, INK, .8, 6); draw(e, box(BOX_[1], 63.1, BOX_[3], 64.3), SKIN, INK, .8, 7)
    for d in DK.values():
        for r in d.rooms:
            for q in getattr(r, 'wins', []):
                if 20 < q[0] < 30 and -395 < q[1] < -367.5 and 63 < d.z < 84: g = min(q[1]-Y_C[0], Y_C[1]-q[1]) > 0; draw(e, box(q[1]-WINW/2, d.z+SILL, q[1]+WINW/2, d.z+HEAD), 'none' if g else '#cfe8f7', WA if g else GLAZ, .7, 8, **(dict(ls='--') if g else {}))
    for z, n in ((80, 3), (76, 4), (72, 5), (68, 6)): label(e, -394.8, z+3., f'deck {n}', 2.1)
    for q in (-388.4,): draw(e, box(q-.21, 63.1, q+.21, 64.65), 'w', AR, .6, 6)
    dim(e, (Y_C[0], 86.6), (Y_C[1], 86.6), 0, 5); s.bar(24, 26, 150); s.bow(150, 27)
    s.key([('line', HO, '-', 'Sodium, hot', 1.2), ('line', CO_, '-', 'Sodium, cold', 1.2), ('line', AR, '-', 'Argon outlet', 1.2), ('line', WA, '-', 'Fire board', 1.2), (SKIN, INK, None, 'Cover')], 566)
    s.notes(['#Drawn with', '3D CAD set, equipment/sodium_channel.py: four pipes side by side.', '#Fall', 'The CAD set has the pipes level. We need 1:200 at least, or sodium stays in them: 60 mm on the shoulder, 100 mm on the roof, seats of the frames by steps.', '#Status', 'Way decided by the Captain. The owner sees a picture of the outside first. Nothing is built.', '#Set S', 'Supports, frames under them, holes in the shoulder.', '#Set E', 'Two heating circuits a pipe.', '#Set C', 'Leak wires, temperature at each corner of each pipe.', '#Not checked', 'Protection against stones: thickness by rule of thumb, no test. Plume of the drives. No pipe program was run.', '#See', 'M-245, M-257, S-161. Points: schedules/M_sodium_channel.csv.'], 480); s.save(pdf)
JOBS = [('M-259', sheet, ('M-259',))]
if __name__ == '__main__':
    import sys; load(); print({k: v for k, v in vars(size()).items() if k != 's'}); [print(q) for q in checks()]; write()
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; p = PdfPages(sys.argv[1]); sheet('M-259', p); p.close()
