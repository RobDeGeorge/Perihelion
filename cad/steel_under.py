"""S-160 hull and floor under the vehicle hold and the cold store. The numbers come from struct_under.py."""
import struct_under as C, struct_box as X, steel_big as SB
from sheet import *
import numpy as np
from shapely.geometry import box, Polygon
BLUE, RED, SOFT, ORA, GREEN = SB.BLUE, SB.RED, SB.SOFT, '#c7761a', '#2f7d4f'; H = SB.W._H
def under(pdf):
    v, c = C.BX; P1 = [box(min(k*7, k*70), 176, max(k*7, k*70), 262) for k in (1, -1)]; P2 = box(-42, 266, 42, 326)
    s = Sheet('S-160', 'Hull and floor under the holds', '400, 700, 20', 'Vehicle hold and cold store, space between the floor at -24 and the hull', where=(-24, unary_union(P1+[P2])))
    def cut(a, pts, dep, zt, col, tw):
        xs = np.linspace(pts[0], pts[1], 60); lo = [(x, zt-dep(x)) for x in xs]; draw(a, Polygon([(pts[0], zt), (pts[1], zt)]+lo[::-1]), col+'1c', 'none', .1, 3); a.plot(*zip(*lo), color=INK, lw=1.6, zorder=6); draw(a, box(pts[0], zt-.15, pts[1], zt+.15), RED, 'none', .1, 6)
        for x in np.linspace(pts[0], pts[1], max(2, round((pts[1]-pts[0])/8)+1)): draw(a, box(x-.1, zt-dep(x), x+.1, zt), BLUE, 'none', .1, 5)
    a = s.view(24, 400, 400, 154, -80, -44, 400); s.t(26, 566, 'A  Across the ship at y 216, looking to the bow, 1:400', 10, w='bold')
    for k in (1, -1):
        cut(a, (7*k, 70*k) if k > 0 else (-70, -7), (lambda x, k=k: v['dep'](abs(x)-v['m'], 216.)), -24, BLUE, 20); draw(a, box(min(7*k, 70*k), -24, max(7*k, 70*k), -8), 'w', INK, .5, 3); label(a, k*52, -13, 'vehicle hold', 2.6, INK, 9); draw(a, box(min(7*k, 70*k), -8, max(7*k, 70*k), 0), RED+'22', RED, .8, 4)
        [draw(a, box(k*x-.3, -24, k*x+.3, -8.5), '#9aa4ab', SOFT, .3, 5) for x in (29, 43.6)]; [draw(a, box(k*x-.15, -36 if abs(x) < 40 else -28, k*x+.15, -8), ORA, 'none', .1, 7) for x in (7, 70)]
        label(a, k*30, -4, 'box S-158', 2.4, RED, 9); label(a, k*26, -30.5, 'box: hull and floor', 2.4, BLUE, 9)
    label(a, 0, -16, 'lobby', 2.2, SOFT, 9); label(a, 58, -31, 'hull', 2.2, INK, 9); label(a, 36, -20.5, 'CC1', 2.2, SOFT, 9); label(a, 0, -38.5, 'hangar bays below, skin at -36', 2.2, SOFT, 9); dim(a, (18, -36), (18, -24), 0, 9)
    b = s.view(440, 440, 245, 114, 170, -40, 700); s.t(442, 566, 'B  Along the ship at x 20, bow to the right, 1:700', 10, w='bold')
    cut(b, (176, 262), lambda y: v['dep'](20-v['m'], y), -24, BLUE, 20); cut(b, (266, 326), lambda y: c['dep'](20., y), -24, BLUE, 20)
    for y0, y1, n in ((176, 262, 'vehicle hold'), (266, 326, 'cold store')): draw(b, box(y0, -24, y1, -8), 'w', INK, .5, 3); label(b, (y0+y1)/2, -16, n, 2.4, INK, 9); [draw(b, box(y-.2, -36 if y < 300 else -31, y+.2, -8), ORA, 'none', .1, 7) for y in (y0, y1)]
    d = s.view(440, 296, 110, 118, -1.1, -.35, 20); s.t(442, 420, 'C  Head of a column CC1, 1:20', 10, w='bold')
    draw(d, box(-1, 1.62, 1, 1.66), INK, INK, .6, 5); label(d, .75, 1.8, 'lower plate of box S-158', 2., INK, 9)
    for k in (1, -1): draw(d, box(min(k*.35, k*.38), .55, max(k*.35, k*.38), 1.62), RED, RED, .5, 6); draw(d, box(min(k*.3, k*.35), .75, max(k*.3, k*.35), .85), ORA, ORA, .5, 6)
    draw(d, box(-.3, -.2, .3, 1.32).difference(box(-.27, -.3, .27, 1.29)), '#9aa4ab', INK, .6, 5); dim(d, (.62, 1.32), (.62, 1.62), 0, 9, '0.30'); label(d, 0, .4, 'column\n600 x 600 x 40', 2., INK, 9); label(d, -.78, 1.1, 'sleeve\n760 x 760 x 30', 2., RED, 9); label(d, .75, .8, 'guide, PTFE\non 4 sides', 2., ORA, 9)
    e = s.view(566, 330, 116, 84, -1.45, -.3, 40); s.t(568, 420, 'D  Hanger of fire mains, 1:40', 10, w='bold')
    draw(e, box(-1.4, 2.2, 1.6, 2.24), INK, INK, .6, 5); draw(e, box(-1.1, .7, 1.1, .82), BLUE, BLUE, .5, 5); [draw(e, box(x-.012, .7, x+.012, 2.2), RED, RED, .5, 5) for x in (-1, 1)]; [draw(e, Point(x, .82+r).buffer(r), 'w', INK, .7, 6) for x, r in ((-.65, .162), (-.1, .084), (.2, .084), (.5, .084), (.8, .084))]
    label(e, 0, .45, 'UPN 120, every 3.0 m', 2., BLUE, 9); label(e, 0, 1.5, 'rods M16 8.8', 2., RED, 9); label(e, 0, 2.45, 'web of roof or box', 2., INK, 9)
    s.table(24, 385, [('Mark', 14, 'l'), ('Part', 86, 'l'), ('Size, mm, S690QL', 66, 'l')], [('', 'Hull, as it is', '25'), ('', 'Floor at -24', '20, beams PF2 every 0.8 m'), ('', 'Webs under both halls, box 6 m deep or more', f'{v["tw"]["deep"]:.0f} and {c["tw"]["deep"]:.0f}, every 8 m both ways'), ('', 'Webs, box less than 6 m deep', f'{v["tw"]["shallow"]:.0f} and {c["tw"]["shallow"]:.0f}, every 8 m both ways'), ('PB2', 'Walls at the edges, on down to the hull', '20'), ('CC1', 'Columns, head slides', 'sleeve 760 x 760 x 30, 250 mm each way'), ('HG1', 'Hangers of fire mains', 'UPN 120, two rods M16'), ('', 'Weight', f'{round(C.WT, -2):,.0f} t')], 7.4, head='Parts')
    s.table(210, 385, [('Member', 78, 'l'), ('Check', 92, 'l'), ('Found', 15, 'r'), ('Limit', 15, 'r'), ('Unit', 11, 'l'), ('Use', 12, 'r')], [(m, k, f'{q:,.0f}', f'{l:,.0f}', u, f'{q/l*100:.0f}%') for m, k, q, l, u in C.MYU], 7.2, head='Checks')
    SB.working(s, 24, 270, ['35'], 250)
    s.key([(RED, 'none', None, 'Floor, box S-158'), (BLUE, 'none', None, 'Webs'), (ORA, 'none', None, 'Walls PB2'), (INK, 'none', None, 'Hull')], 566)
    s.notes(['#What this is', 'What holds the hull where no deck stands behind it, and what the columns of the big halls do.', '#For set A', 'Way into the space for inspection, grating openings, PB2 on decks 25 to 30.', '#For set P', 'The liquid oxygen line at x 66, z -31 lies outside this box: check that it is inside the hull.', '#How far to trust it', 'Beams both ways, edges as hinges. Shape of the hull from the 3D model.', '#See', 'S-130 columns, S-158 box above, S-155 roofs.'], 500, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); under(p); p.close(); print(C.bad)
