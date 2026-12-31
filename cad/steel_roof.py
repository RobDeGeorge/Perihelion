"""S-155 roofs and floors of the big halls. The numbers come from struct_roof.py."""
import json, math, struct_roof as C, struct_big as W, steel_big as SB
from sheet import *
from shapely.geometry import Polygon, box
BLUE, RED, SOFT = SB.BLUE, SB.RED, SB.SOFT; H = W._H
def roofs(pdf):
    s = Sheet('S-155', 'Roofs and floors of the big halls', '800, 40, 25', 'Cabin air on one side only, all halls that had none', where=(28, unary_union([box(k*q['x0'] if k > 0 else -q['x1'], q['y0'], q['x1'] if k > 0 else -q['x0'], q['y1']) for q in C.OUT for k in (1, -1)])))
    L = json.load(open('schedules/S_hull_line.json')); up = Polygon([(y, b) for y, _, b in L]+[(y, a) for y, a, _ in L[::-1]]).buffer(0)
    def side(a, lo, hi):
        draw(a, up.intersection(box(lo, -80, hi, 90)), '#eef0f2', SOFT, .4, 1)
        for y0, y1, z0, z1, nm, dy in ROOMS:
            if y1 > lo and y0 < hi: draw(a, box(y0, z0, y1, z1), 'w', INK, .4, 3); label(a, (y0+y1)/2, (z0+z1)/2+dy, nm, 2., INK, 9, box_=False)
        for q in C.OUT:
            if q['y1'] < lo or q['y0'] > hi: continue
            mid = (q['y0']+q['y1'])/2
            for z, k in (((q['z'], 1), (-q['z'], -1)) if q['m'] == 'SR1' else ((q['z'], 1), (-8., -1)) if q['m'] == 'NR1' else ((q['z'], q['up']),)): draw(a, box(q['y0'], min(z, z+k*q['d']), q['y1'], max(z, z+k*q['d'])), RED, 'none', .1, 6); (label(a, mid+OFF.get(q['m'], 0), z+k*(q['d']/2 if q['m'] in ('ER1', 'EF1') else q['d']+2.6), q['m'], 2., RED, 9) if lo < mid < hi else 0)
        for m, z, y0, y1 in (('GF1', 0., 205., 265.2), ('HF1', 4., 266., 360.), ('AF1', 4., 154., 191.)):
            if y1 > lo and y0 < hi: draw(a, box(y0, z-.8, y1, z), BLUE, 'none', .1, 6); label(a, (y0+y1)/2, z-3., m, 2., BLUE, 9)
    g, h, f, e, x, p, o, l, n = H.GARDEN, H.HOLD, H.FAB, H.ENGINE, H.HEAT, H.PROP, H.OXY, H.PLANT, H.SENSOR; OFF = {'OR2': -6, 'PR1': 12}
    ROOMS = [(g['y0'], g['y1'], 0, 28, 'garden', 0), (h['y0'], h['y1'], 4, 20, 'main cargo hold', 0), (f['y0'], f['y1'], 4, 24, 'fabrication', 0), (n['y0'], n['y1'], -8, 12, 'sensor bays', 0), (e['y0'], e['y1'], -28, 28, 'engine halls', 0), (*x['fore'], -24, 24, 'heat exch., fore', 0), (*x['aft'], -24, 24, 'heat exch.,\naft', 0), (-300, -213, -36, 36, '', 0), (o['y0'], o['y1'], 8, 36, 'oxygen,\nupper', 0), (o['y0'], o['y1'], -36, -4, 'oxygen,\nlower', 0), (l['y0'], l['y1'], *l['up'], 'engine plant, upper', 0), (l['y0'], l['y1'], *l['low'], 'engine plant, lower', 0)]
    a = s.view(24, 420, 325, 140, -430, -53, 800); s.t(26, 566, 'A  Aft halls from the side, bow to the right, 1:800', 10, w='bold'); side(a, -430, -170); label(a, -243, 0, 'hydrogen halls\n(x 42 to 80)', 2., INK, 9, box_=False)
    b = s.view(24, 268, 470, 130, 110, -42, 800); s.t(26, 404, 'B  Fore halls from the side, 1:800', 10, w='bold'); side(b, 110, 480)
    s.t(26, 262, 'In between, y -170 to 128: cargo bays of the spine at z -12 to 12, roof and floor SR1, 1.2 m deep, both sides. Hydrogen, heat exchanger, engine halls and sensor bays: port and starboard alike.', 7)
    c = s.view(365, 425, 170, 125, -.2, -.6, 40); s.t(365, 566, 'C  All roofs and floors in red, cut, 1:40', 10, w='bold'); D = 2.4; draw(c, box(0, D-.02, 6.4, D), INK, INK, .4, 5); draw(c, box(0, 0, 6.4, .02), INK, INK, .4, 5)
    for q in (.4, 3.4, 6.4-.02): draw(c, box(q-.01, .02, q+.01, D-.02), RED, RED, .5, 5)
    [draw(c, box(q-.006, z0, q+.006, z1), BLUE, BLUE, .4, 5) for i in range(11) for q in (.4+.6*i,) if i % 5 for z0, z1 in ((.02, .24), (D-.24, D-.02))]
    draw(c, box(1.5, .8, 2.3, 1.6), 'none', SOFT, .5, 5, ls='--'); label(c, 1.9, 1.2, 'way for people\n0.8 x 0.8 in webs', 1.9, SOFT, 9); dim(c, (.4, -.12), (3.4, -.12), 0, 9); dim(c, (3.4, D+.14), (4., D+.14), 0, 9); label(c, 5, 1.3, 'webs both ways', 2.1, RED, 9); label(c, 5., .42, 'ribs 220 x 12', 2.1, BLUE, 9)
    d = s.view(545, 425, 125, 125, -.3, -1., 25); s.t(545, 566, 'D  Beams PF1 (blue) over rooms, 1:25', 10, w='bold'); draw(d, box(0, 0, 2.6, .012), INK, INK, .4, 5)
    for q in (.5, 1.3, 2.1): draw(d, box(q-.006, -.4, q+.006, 0), BLUE, BLUE, .4, 5); draw(d, box(q-.11, -.422, q+.11, -.4), BLUE, BLUE, .3, 5)
    dim(d, (.5, -.55), (1.3, -.55), 0, 9); label(d, 1.3, .2, 'plate 12, floor of the hall', 2.1, INK, 9); label(d, 1.3, -.8, 'room of the deck below; its walls hold the beams', 2., SOFT, 9)
    f2 = lambda v: f'{v:,.0f}'
    s.table(24, 248, [('Mark', 12, 'l'), ('Place', 55, 'l'), ('Size, m', 26, 'r'), ('Deep', 13, 'r'), ('Plates', 13, 'r'), ('Webs', 12, 'r'), ('No.', 9, 'r'), ('Use', 12, 'r'), ('t', 15, 'r')], [(q['m'], q['n'], f'{q["x1"]-q["x0"]:.0f} x {q["y1"]-q["y0"]:.0f}', f'{q["d"]:.1f}', f'{q["t"]:.0f}', f'{q["tw"]:.0f}', q['k'], f'{max(q["u"], q["v"])*100:.0f}%', f2(q['W'])) for q in C.OUT]+[(m, nm, '', '0.4', '12', '12', 1, '33%', f2(w)) for (m, nm, _, _), w in zip(C.LOW, C.WL)], 6., head='Roofs and floors, S690QL, sizes in mm')
    s.table(24, 100, [('Walls HW, uprights', 68, 'l'), ('Span', 13, 'r'), ('Every', 13, 'r'), ('Plate', 13, 'r'), ('Web', 22, 'r'), ('Flange', 22, 'r'), ('Use', 12, 'r')], [(n_, f'{L_:.0f}', f'{sp:.1f}', tp, f'{dp*1e3:.0f} x {tw}', f'{bf} x {tf}', f'{u*100:.0f}%') for n_, L_, dp, sp, tp, tw, bf, tf, u, _ in C.WALL], 6., head='Walls between two halls, or a hall and rooms')
    SB.working(s, 225, 250, ['30'], 250)
    s.key([(RED, 'none', None, 'Two plates with webs'), (BLUE, 'none', None, 'Beams PF1 over decks with rooms'), ('w', INK, None, 'Halls'), ('#eef0f2', SOFT, None, 'Hull, near the middle')], 566)
    s.notes(['#What this is', 'The big halls had no roofs and only some floors on these sheets.', '#Walls HW', 'Uprights stand on the side with more room, 0.8 to 1.2 m deep. Where rooms stand against the wall, that depth is still to be found. Set A has 0.3 m there.', '#Hull', 'If a roof meets the hull, over the forward corners of the hold and at the bow end of the hydrogen halls, it ends in the frames of the hull.', '#How far to trust it', 'First sizes from the plate formula, one load case: air on one side.', '#See', 'S-131 to S-133, S-141, S-146, S-154.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); roofs(p); p.close(); print(C.bad)
