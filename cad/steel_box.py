"""S-158 decks 23 to 25 as one box between the big halls. The numbers come from struct_box.py."""
import struct_box as C, steel_big as SB
from sheet import *
import geom, numpy as np
from shapely.geometry import box
BLUE, RED, SOFT, ORA, GREEN = SB.BLUE, SB.RED, SB.SOFT, '#c7761a', '#2f7d4f'; H = SB.W._H
def boxes(pdf):
    v, c = C.BX; P1 = [box(k*v['m']-v['hx'], v['y0'], k*v['m']+v['hx'], v['y1']) for k in (1, -1)]; P2 = box(-c['hx'], c['y0'], c['hx'], c['y1']); W_ = [box(min(a, b), y0, max(a, b), y1) for a, b, y0, y1 in C.wells]
    s = Sheet('S-158', 'Decks 23 to 25 as one box', '650, 700, 80', 'Between garden, hold and fabrication above and vehicle hold and cold store below', where=(0, unary_union(P1+[P2])))
    d = geom.DECKS[-4]; a = s.view(24, 292, 335, 262, 148, -86, 650); s.t(26, 566, 'A  Where the box reaches, on deck 24, bow to the right, 1:650', 10, w='bold'); clip = box(148, -86, 148+335*.65, -86+250*.65)
    for r in d.rooms: q = T2(r.fp).intersection(clip); q.is_empty or draw(a, q, 'none', '#b9c0c6', .25, 2)
    for p in P1: draw(a, T2(p), RED+'22', RED, 1.1, 5)
    draw(a, T2(P2), BLUE+'22', BLUE, 1.1, 5); [draw(a, T2(w), 'none', ORA, 1.1, 6) for w in W_]; [draw(a, T2(box(x-.25, c['y0'], x+.25, 326)), INK, 'none', .1, 7) for x in (-4, 4)]
    for h, n in ((H.GARDEN, 'garden above'), (H.HOLD, 'cargo hold above'), (H.FAB, 'fabrication above')): draw(a, T2(box(-h['hx'], h['y0'], h['hx'], h['y1'])).intersection(clip), 'none', INK, .7, 6, ls='--'); label(a, *t2((0, (h['y0']+min(h['y1'], 360))/2)), n, 2.4, INK, 9)
    [label(a, *t2((k*52, 220)), 'box over the vehicle hold\nplates 20', 2.6, RED, 9) for k in (1, -1)]; label(a, *t2((28, 272)), 'box over the cold store\nplates 30', 2.4, BLUE, 9); label(a, *t2((-22, 295)), 'well: plates 40,\n4 m deep', 2.2, ORA, 9)
    b = s.view(372, 420, 310, 134, 150, -30, 700); s.t(374, 566, 'B  Section along the ship at x 20, bow to the right, 1:700', 10, w='bold')
    for h, n in ((H.FAB, 'fabrication'), (H.GARDEN, 'garden'), (H.HOLD, 'cargo hold')): draw(b, box(h['y0'], h['z0'], min(h['y1'], 360), h['z1']), 'w', INK, .5, 3); label(b, (h['y0']+min(h['y1'], 360))/2, h['z1']-6, n, 2.4, INK, 9)
    for y0, y1, n in ((v['y0'], v['y1'], 'vehicle hold'), (c['y0'], c['y1'], 'cold store')): draw(b, box(y0, -24, y1, -8), 'w', INK, .5, 3); label(b, (y0+y1)/2, -18, n, 2.4, INK, 9)
    def bx(y0, y1, zt, col, t): [draw(b, box(y0, z-.3, y1, z+.3), col, 'none', .1, 6) for z in (zt, -8)]; [draw(b, box(y-.12, -8, y+.12, zt), col, 'none', .1, 5) for y in np.linspace(y0, y1, max(2, round((y1-y0)/9.6)+1))]
    bx(v['y0'], v['y1'], 0, RED, 20); y = c['y0']
    for w0, w1 in ((281., 309.5), (317.5, 326.)): bx(y, w0, 4, BLUE, 30); bx(w0, w1, -4, ORA, 40); y = w1
    [b.annotate('', (yy, -8.6), (yy, -13.5), arrowprops=dict(arrowstyle='-|>', color=GREEN, lw=1)) for yy in (185, 200, 240, 253)]; label(b, 219, -12, 'air of the vehicle hold when the garden is empty', 2.2, GREEN, 9)
    e = s.view(372, 292, 180, 112, -.4, -.3, 80); s.t(374, 408, 'C  Box and a room in it, looking along the ship, 1:80', 10, w='bold'); zt = 8.
    for z0, z1, k in ((0, .02, 1), (zt-.02, zt, -1)):
        draw(e, box(0, z0, 13.6, z1), INK, INK, .8, 5)
    for x in (.9, 12.6): draw(e, box(x-.0175, 0, x+.0175, zt), RED, RED, .8, 6)
    [draw(e, box(.9+.0, z-.12, 12.6, z), '#d5dade', SOFT, .3, 3) for z in (4.,)]
    for z in (.4, zt-.43): draw(e, box(.9, z, 12.6, z+.03), BLUE, BLUE, .5, 6)
    label(e, 6.7, 6., 'room of deck 24, up to 11.7 m wide', 2.3, INK, 9); label(e, 6.7, 2., 'deck 25: trusses HT1, empty space', 2.3, SOFT, 9); label(e, 6.7, 7.15, 'beams PF every 0.8 m', 2.1, BLUE, 9); label(e, 6.7, .85, 'beams PF every 0.8 m', 2.1, BLUE, 9); label(e, 2.4, 3.2, 'web wall WB2, 35', 2.1, RED, 9); dim(e, (.9, 8.3), (12.6, 8.3), 0, 9, '11.70 most'); dim(e, (13.3, 0), (13.3, 8), 0, 9)
    P = dict(C.PFS); s.table(566, 402, [('Mark', 14, 'l'), ('Part', 56, 'l'), ('Size, mm, S690QL', 46, 'l')], [('', 'Plates over the vehicle hold', '20'), ('', 'Plates over the cold store', '30'), ('', 'Plates at the wells', '40'), ('WB2', 'Web walls, up to 11.7 m apart', '35, stiffener every 1.0 m'), ('WB3', 'Web walls of the street, near and under wells', '50'), ('WB4', 'Over the hold, across, y 200 to 242', '60'), ('PB2', 'Walls under the edges', '20, F1 every 1.6 m')]+[(m, f'Beams, rooms to {q["L"]:.0f} m', f'{q["h"]:.0f} x 12 + {q["bf"]:.0f} x {q["tf"]:.0f}') for m, q in C.PFS]+[('', 'Weight', f'{round(C.WT, -2):,.0f} t')], 7.4, head='Parts')
    SB.checks(s, 24, 262, C.MYB) if hasattr(SB, 'checks') else s.table(24, 262, [('Member', 78, 'l'), ('Check', 112, 'l'), ('Found', 18, 'r'), ('Limit', 18, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{d:,.0f}', f'{l:,.0f}', u, f'{d/l*100:.0f}%') for m, k, d, l, u in C.MYB], 6.8, head='Checks')
    SB.working(s, 310, 262, ['33'], 250)
    s.key([(RED+'22', RED, None, 'Box over the vehicle hold'), (BLUE+'22', BLUE, None, 'Box over the cold store'), ('none', ORA, None, 'Container wells'), ('none', INK, None, 'Halls above (dashed)')], 566)
    s.notes(['#What this is', 'It closes a gap: until now the floors of the big halls handed cabin air to walls that ended at the roof of the hall below.', '#For set A', 'Mark the web walls WB2 and WB3 on decks 23 and 24. Rooms keep their places. The walls across the ship at y 200, 203, 220, 223 and 242 over the vehicle hold stand up to 19 m apart: they are WB4, 60 mm. Under the wells deck 25 gets walls WB3 across the ship every 8 m, with doors or crawl holes.', '#For sets M, P, F, E, T', 'Holes in webs: up to 0.6 m round with a ring. Larger ones only in the middle third of the box.', '#Doors in web walls', 'At most 40 % of the length of a wall, frames as FO on S-157.', '#See', 'S-130 columns, S-133 water tanks, S-155 roofs, S-157 walls, S-160 below.'], 500, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); boxes(p); p.close(); print(C.bad)
