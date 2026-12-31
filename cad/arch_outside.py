"""A-267 and A-268: the outside changes decided on 31 December, on the roof plan, the belly and the side of the hull. Sizes: schedules/outside_round6.csv. Also what they mean for windows and cargo."""
import csv, outside, arch_data as A, arch_plan as P, arch_routes as RT; from sheet import *; from arch_plan import adim, Tags
NEW, SOD, BEL, OPN, CARGO = '#b0189a', '#c96a00', '#1d6fa5', '#c0392b', '#0f7a4a'
RY, RX, RZ, RX0 = (-176., -88.7), 63., 35.6, 45.          # rear radiators: along the ship, half width, height, half width today
BY, BX, BN = (-264., -200.), (14., 45.), 8          # belly panels
SY, SY2 = (-384.2, -380.6), (-387.8, -380.6); SPROF = [(30.62, 64.3), (23.77, 85.2), (3.5, 85.2)]; SHLD = [(37.2, 63.1), (36.8, 64.3), (30.62, 64.3)]          # sodium channel on slope and roof, on the shoulder: outer face x, z
ARG = [(x, -388.4) for x in (35., 36.)]; REL = [(47., y) for y in (-376., -312.)]; SHU = [(42., y) for y in (-375., -312.)]; FC = (66., 76., 128., 300.)
BEAM, RAIL = (-173., -123., -73.), (59., .7, -176., -73.)          # S-163: beams of the wide banks, rail under the panels: x, wide, y
def both(L): return [(s*x, y) for s in (1, -1) for x, y in L]
def sheet_rows():
    """rows of the table; the shield of the fuel cell lines has a comma too many in its x column: put together again"""
    R = list(csv.reader(open(f'{HERE}/schedules/outside_round6.csv'))); return [dict(zip(R[0], r if len(r) == len(R[0]) else [r[0], r[1], f'{r[2]},{r[3]}', *r[4:]])) for r in R[1:]]
def beams(ax): [draw(ax, T2(box(min(s*45, s*60), y-.6, max(s*45, s*60), y+.6)), '#d8c3e6', '#5b2a86', .3, 5.2) for s in (1, -1) for y in BEAM]; [draw(ax, T2(box(s*RAIL[0]-RAIL[1]/2, RAIL[2], s*RAIL[0]+RAIL[1]/2, RAIL[3])), '#d8c3e6', '#5b2a86', .3, 5.3) for s in (1, -1)]
def top(ax, T, fs=7):
    beams(ax)
    [draw(ax, T2(box(-RX, a, RX, a+7.)), '#fdfdfd', NEW, .3, 5) for a in np.arange(RY[0], RY[1]-6.9, 7.275)]
    for s in (1, -1): draw(ax, T2(box(min(s*3.5, s*30.62), SY[0], max(s*3.5, s*30.62), SY[1])), '#ffe3bf', SOD, .4, 5); draw(ax, T2(box(min(s*30.62, s*37.2), SY2[0], max(s*30.62, s*37.2), SY2[1])), '#ffe3bf', SOD, .4, 5)
    [draw(ax, T2(Point(p).buffer(.4)), SOD, SOD, .2, 6) for p in both(ARG)]
def belly(ax, T, fs=7):
    beams(ax)
    [draw(ax, T2(box(-RX, a, RX, a+7.)), '#fdfdfd', NEW, .3, 5) for a in np.arange(RY[0], RY[1]-6.9, 7.275)]
    [draw(ax, T2(box(min(s*BX[0], s*BX[1]), BY[0]+i*8, max(s*BX[0], s*BX[1]), BY[0]+i*8+7.7)), '#fdfdfd', BEL, .35, 5) for s in (1, -1) for i in range(BN)]
    [draw(ax, T2(Point(p).buffer(.65)), '#ffd9d4', OPN, .4, 6) for p in both(REL)]; [draw(ax, T2(box(p[0]-.95, p[1]-.95, p[0]+.95, p[1]+.95)), '#ffd9d4', OPN, .4, 6) for p in both(SHU)]
    [draw(ax, T2(box(s*x-.3, FC[2], s*x+.3, FC[3])), CARGO, CARGO, .3, 6) for s in (1, -1) for x in FC[:2]]
def lines_(ax, axis, sg, clip=None, lw=.08):
    L = [np.asarray(l) for l in outside.lines(axis, sg)]
    if clip: x0, y0, x1, y1 = clip; L = [l for l in L if l[:, 0].max() > x0 and l[:, 0].min() < x1 and l[:, 1].max() > y0 and l[:, 1].min() < y1]
    ax.add_collection(LineCollection(L, colors='#59656f', linewidths=lw/.3528, capstyle='round', zorder=3))
def whole_sheet(no, pdf):
    k = 2000; s = Sheet(no, 'Outside changes: roof plan, belly, side', k, 'Decided on 31 December. The owner may still change them', where=[(80., box(-30, -390, 30, -380))]); x0 = 60
    for y0, m, ax_, sg, f in ((372, 'A  Roof plan, from above', 2, 1, top), (158, 'B  Belly, from below', 2, -1, belly)):
        w, h, oy = 520, 200, -200; flip = sg < 0; ax = s.view(x0, y0, w, h, -520, oy, k, kind='outside'); T = Tags(ax); s.t(x0, y0+h-2, m+'. Bow to the right, '+('port' if flip else 'starboard')+' side below', 11, w='bold')
        lines_(ax, ax_, sg); m_ = T2
        n0 = len(ax.patches); f(ax, T)          # everything drawn here is the same on both sides, so the view from below needs no turning
        tag = lambda p, l, c, r: P.side_label(T, p, l, 7, c, reach=r)
        if not flip: tag((-132, 63), ['Rear radiators 126 m wide,', f'x +-{RX:.0f}, y {RY[0]:.0f} to {RY[1]:.0f}, z +{RZ}'], NEW, (30, 40, 50, 60, 70)); tag((-382.4, 25), ['Sodium channel,', 'one a side, A-268'], SOD, (60, 75, 90, 110)); tag((-388.4, -35.5), ['Two argon outlets', 'a side'], SOD, (60, 75, 90, 110))
        else:
            tag((-132, 63), ['Rear radiators, the', f'same at z -{RZ}'], NEW, (30, 40, 50, 60, 70)); tag((-345, 4), ['Three empty', 'reserve tanks'], '#39444e', (35, 45, 60, 75, 90, 110)); tag((-232, 45), ['Belly panels,', '8 a side, 31 x 7.7 m'], BEL, (50, 60, 75, 90)); tag((-376, 47), ['Relief of the cistern', 'round 1.3'], OPN, (60, 75, 90, 110)); tag((-375, -42), ['Shutter of the reactor', 'hall, 1.9 x 1.9'], OPN, (60, 75, 90, 110)); tag((214, 76), ['Shield of the fuel cell', 'lines, 0.6 wide'], CARGO, (40, 50, 60, 75))
    ax = s.view(x0, 40, 520, 116, -520, -82, k, kind='outside'); s.t(x0, 152, 'C  Starboard side', 11, w='bold'); lines_(ax, 0, 1)
    [draw(ax, box(RY[0], z-.4, RY[1], z+.4), '#fdfdfd', NEW, .4, 6) for z in (RZ, -RZ)]; draw(ax, box(SY[0], 64.3, SY[1], 85.2), '#ffe3bf', SOD, .4, 6); draw(ax, box(SY2[0], 63.1, SY2[1], 64.3), '#ffe3bf', SOD, .4, 6)
    s.notes(['#What this shows', 'The hull of the 3D model as it is today, with the changes drawn on it in colour. The model gets them in its next build of the hull.', '#Rear radiators, M-256', f'Two banks of 12 panels, one over and one under the spine, x +-{RX:.0f} instead of +-{RX0:.0f}. White. The beams at y -173, -123 and -73 reach out to x +-60, and a new rail runs at x +-59, over and under, S-163.', '#Belly panels, M-256', f'Two fields of {BN} panels in front of the three tanks, 0.5 m off the plates. The black and white chequers run on across them.', '#Sodium channels, M-259', 'One a side, from the shoulder over the slope to the roof, 1.2 m high. They cover two windows a side on deck 3: A-268.', '#Three tanks under the belly', 'Empty reserve tanks for long legs, x 0 and +-26, y -431 to -278, 23 m thick: blind flanges, open to space through a filter. Not to be filled before mass, spine, drives and trim are calculated for it.', '#Openings in the belly', 'Four round relief covers of the cistern, S-162, marked RELIEF STAND CLEAR. Four square shutters of the reactor hall, M-252. Shut in normal times.', '#Fuel cell lines, P-237', f'Four shields under the bow hull at x +-{FC[0]:.0f} and +-{FC[1]:.0f}, y {FC[2]:.0f} to {FC[3]:.0f}, 0.50 m high. They follow the hull. Then the lines run along the spine, under and beside it: the way is on P-237.', '#Cargo outside', f'The outer cargo blocks between y {RY[0]:.0f} and {math.floor(-RY[1])*-1-1:.0f} move out sideways only: the wide radiators stand over and under them. A-268.', '#Sizes', 'schedules/outside_round6.csv, on the drawings in the order of the changes.'], size=7.6, width=62)
    s.key([('line', '#59656f', '-', 'Hull of the 3D model today', .3), ('#fdfdfd', NEW, None, 'Radiators over and under the spine'), ('#fdfdfd', BEL, None, 'Belly panels'), ('#ffe3bf', SOD, None, 'Sodium channel, argon outlet'), ('#ffd9d4', OPN, None, 'Relief cover, shutter'), (CARGO, CARGO, None, 'Shield of the fuel cell lines'), ('#d8c3e6', '#5b2a86', None, 'New beams and rail, S-163')], 262); s.bar(36, 22, k); s.bow(200, 24); s.save(pdf)
def section(ax, y, clip, fc='#e9ecee'):
    for l in G.cut(1, y):
        l = np.asarray(getattr(l, 'coords', l)); g = LineString(l[:, :2]).intersection(clip)
        for q in getattr(g, 'geoms', [g]): q.geom_type == 'LineString' and len(q.coords) > 1 and line(ax, list(q.coords), '#59656f', .25, 4)
def closed(): return [(r.id, w) for z in DK for r in DK[z].rooms for w in getattr(r, 'wins_shut', [])]
def detail_sheet(no, pdf):
    s = Sheet(no, 'Outside changes: channel, belly, cargo', '1:200 to 1:1000', 'Sodium channel on deck 3, openings in the belly, way of the outer cargo blocks', where=[(80., box(-30, -390, 30, -380))]); z = 80.
    ax = s.view(40, 372, 190, 150, 2, 58, 200); s.t(40, 528, 'A  Sodium channel, starboard, cut across the ship at y -382.4, 1:200', 10, w='bold'); section(ax, -382.4, box(2, 58, 40, 88))
    o = [np.array(p) for p in SHLD+SPROF[1:]]; draw(ax, LineString(o).buffer(1.2, single_sided=True, join_style=2).intersection(box(0, 63.1, 40, 90)), '#ffe3bf', SOD, .5, 5); label(ax, 12, 82.6, 'Roof', 2.2); label(ax, 21.5, 74.5, 'Slope', 2.2); label(ax, 34, 61.2, 'Shoulder', 2.2); adim(ax, (37.2, 63.1), (37.2, 85.2), -6, 7, f'{85.2-63.1:.1f}'); [line(ax, [(3, q), (30, q)], SOFT, .15, 2, ls=(0, (4, 2))) for q in (64., 68., 72., 76., 80.)]; [label(ax, 5.5, q+.5, f'deck {round((92-q)/4)}', 1.9, SOFT) for q in (64., 68., 72., 76., 80.)]
    bx = s.view(262, 412, 300, 110, -400, 12, 250, z=z); T = Tags(bx); s.t(262, 528, 'B  Deck 3 at the channel, starboard, 1:250. Port is a mirror image', 10, w='bold'); r = next(q for q in DK[z].rooms if q.id == '03RS02'); g = box(-26., -400., -12., -368.); from_ = affinity.scale(g, -1, 1, origin=(0, 0))
    draw(bx, T2(DK[z].wall_cut.intersection(from_)), '#59656f', 'none', 0, 3); draw(bx, T2(r.fp.intersection(from_)), 'w', INK, .2, 2)
    # t2 turns (x, y) into (y, -x): starboard is below
    s.views[-1]
    bx.set_ylim(-34, -34+27.5)
    for w in r.wins: draw(bx, T2(Point(w).buffer(.45)), '#cfe8f7', GLAZ, .3, 5)
    for i, w in closed(): i == r.id and (draw(bx, T2(Point(w).buffer(.45)), 'w', OPN, .5, 6), line(bx, [t2((w[0]-.5, w[1]-.5)), t2((w[0]+.5, w[1]+.5))], OPN, .5, 6.2), line(bx, [t2((w[0]-.5, w[1]+.5)), t2((w[0]+.5, w[1]-.5))], OPN, .5, 6.2))
    draw(bx, T2(box(23.9, SY[0], 30.62, SY[1])), '#ffe3bf', SOD, .5, 4); label(bx, -382.4, -29, 'Channel', 2.2, SOD); label(bx, -390, -20, '03RS02 Observation room', 2.2); adim(bx, (SY[0], -30.62), (SY[1], -30.62), -4, 7, '3.60')
    cx = s.view(40, 150, 220, 200, -400, -50, 1000); cx.set_xlim(-400, -180); cx.set_ylim(-100, 100); s.t(40, 354, 'C  Belly from y -400 to -180, from below, 1:1000. Port below', 10, w='bold'); lines_(cx, 2, -1, (-400, -100, -180, 100)); T = Tags(cx); belly(cx, T)
    for p, l, c in (((-376, 47), ['Relief cover, y -376'], OPN), ((-312, 47), ['Relief cover, y -312'], OPN), ((-375, -42), ['Shutter, y -375'], OPN), ((-312, -42), ['Shutter, y -312'], OPN), ((-232, 45), ['Belly panels'], BEL)): P.side_label(T, p, l, 7, c, reach=(14, 20, 28, 36, 46))
    yc = -132.; dx = s.view(300, 190, 280, 150, -105, -56, 750); s.t(300, 354, f'D  Spine and outer cargo, cut at y {yc:.0f}, looking to the bow, 1:750', 10, w='bold'); section(dx, yc, box(-105, -56, 105, 56))
    [draw(dx, box(-RX, q-.4, RX, q+.4), NEW, NEW, .4, 6) for q in (RZ, -RZ)]; [dx.annotate('', (q*102, 0), (q*64, 0), arrowprops=dict(arrowstyle='-|>', lw=2., color=CARGO), zorder=8) for q in (1, -1)]; [label(dx, q*84, 4.5, 'Out sideways', 2.1, CARGO) for q in (1, -1)]; adim(dx, (-RX, RZ), (RX, RZ), 6, 7, f'{2*RX:.0f} new'); adim(dx, (-RX0, -RZ), (RX0, -RZ), -6, 7, f'{2*RX0:.0f} today')
    C_ = closed(); s.table(40, 132, [('Room', 22, 'l'), ('Deck', 14, 'c'), ('x', 20, 'r'), ('y', 22, 'r')], [[i, 3, f'{w[0]:.2f}', f'{w[1]:.2f}'] for i, w in C_], 7.2, head=f'{len(C_)} windows that go'); s.table(150, 132, [('Change', 86, 'l'), ('Number', 18, 'r'), ('x', 26, 'l'), ('y', 40, 'l'), ('Size', 120, 'l'), ('Sheet', 18, 'l')], [[r_['item'], r_['number'].split(' under')[0].replace('3 x 2 over and 3 x 2', '12').replace('2 over and 2', '4'), r_['x from'].split(',')[0]+(' to '+r_['x to'] if r_['x to'] else ''), r_['y from']+(' to '+r_['y to'] if r_['y to'] else ''), r_['size'].split('; way')[0], r_['sheet']] for r_ in sheet_rows()], 6.6, head='The changes, from schedules/outside_round6.csv')
    s.notes(['#Windows', f"The channel covers two windows a side on deck 3, y -383.33 and -381.73, in the observation rooms 03RS02 and 03RP02. They are taken out of the window list A-605 and off the plans. Each room keeps {len(r.wins)}.", 'The next windows stand close: on deck 3 the glass at y -380.13 ends 20 mm from the channel, on deck 4 the one at y -384.72 ends 70 mm from it. The frame of a window needs more. So the channel on the slope gets 3.40 m instead of 3.60, y -384.1 to -380.7: passed on to set M, drawn here as in the table.', '#Outer cargo', f'Outer cargo blocks between y {RY[0]:.0f} and -89: sideways only, no lift up and no drop down. The wide radiators stand over and under them at z +-{RZ}, the rail under the panels ends at z +-33.55. The blocks ahead of y -89 are free as before.', 'A block that jams on its rails cannot be taken out another way. A crane or a craft needs its place beside the ship, outside x +-63.', '#Belly', 'Before anybody works under the belly: relief covers and shutters locked. They open on their own when the pressure behind them rises.', '#Not checked', 'The way of a cargo block against the frames of the 3D model, and heat of the radiators on cargo, are not checked.'], size=7.6, width=62)
    s.key([('line', '#59656f', '-', 'Hull of the 3D model today', .4), ('#ffe3bf', SOD, None, 'Sodium channel'), ('#cfe8f7', GLAZ, None, 'Window that stays'), ('w', OPN, None, 'Crossed: window that goes'), ('#fdfdfd', BEL, None, 'Belly panel'), ('#ffd9d4', OPN, None, 'Relief cover, shutter'), (NEW, NEW, None, 'Rear radiator, new width'), ('line', CARGO, '-', 'Way of a cargo block', 1.2)], 262); s.bar(36, 16, 1000); s.save(pdf)
def points(): return [(f'Outer cargo blocks between y {RY[0]:.0f} and -89 can move out sideways only', 'A-268. The wide radiators stand over and under them. The way of a block against the frames outside is not checked', 'Lead, modeller')]
def check(): return ([] if len(closed()) == 4 else [f'{len(closed())} windows under the sodium channels, not 4'])
def jobs(): return [('A-267', whole_sheet, ('A-267',)), ('A-268', detail_sheet, ('A-268',))]
