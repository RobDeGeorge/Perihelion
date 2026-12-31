"""S-149 frames of the container hatches in the spine. The numbers come from struct_hatch.py; steel.py draws the sheets."""
import struct_hatch as C, struct_ship as W, steel_big as SB
from sheet import *
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; STL = '#a9c6dd'; PL = '#e8eff5'; ORA = '#c7761a'
def hatch(pdf):
    s = Sheet('S-149', 'Container hatches in the spine', '520, 150, 15', 'Twenty-four round hatches in the sides of the spine, y -148 to 102', where=(0, unary_union([box(k*25-3, y-5, k*25+3, y+5) for k in (1, -1) for y in C.YH])))
    a = s.view(24, 460, 640, 84, -190., -15., 520); s.t(26, 555, 'A  Starboard side of the spine, opened flat, bow to the right, 1:520', 10, w='bold'); draw(a, box(-185, -10.5, -60, 10.5), '#d5e4ef', INK, .5, 1); draw(a, box(-60, -10.5, 130, 10.5), PL, INK, .5, 1); label(a, -166, 0, 'plate 55', 2.6, BLUE, 9); label(a, -20, 0, 'plate 38', 2.6, BLUE, 9)
    for y in C.YH:
        draw(a, box(y-C.LA-C.LT, -10.5, y+C.LA+C.LT, 10.5), '#c9dbe9', BLUE, .3, 2); draw(a, box(y-C.LA, -10.5, y+C.LA, 10.5), STL, BLUE, .5, 3); [draw(a, Point(y, z).buffer(2.3), 'w', ORA, 1.2, 5) for z in C.ZH]; label(a, y+13.6, 8.8, f'y {y:.0f}', 2.2, INK, 9)
    dim(a, (-148, -12.6), (-98, -12.6), 0, 9); dim(a, (122, -10.5), (122, 10.5), 0, 9)
    b = s.view(30, 246, 270, 190, -9., -14.5, 150); s.t(26, 440, 'B  One berth from outside, 1:150', 10, w='bold')
    b.set_xlim(-20.25, 20.25); draw(b, box(-20.25, -10.5, 20.25, 10.5), PL, 'none', 0, 1); [line(b, [(-20.25, z), (20.25, z)], INK, .7, 6) for z in (-10.5, 10.5)]; draw(b, box(-C.LA-C.LT, -10.5, C.LA+C.LT, 10.5), '#c9dbe9', BLUE, .4, 1.5); draw(b, box(-C.LA, -10.5, C.LA, 10.5), STL, BLUE, .7, 2)
    for z in np.arange(-10., 10.5, .8):
        for lo, hi in ((-20.25, 20.25),):
            g = LineString([(lo, z), (hi, z)]).difference(unary_union([Point(0, q).buffer(2.3) for q in C.ZH])); [line(b, list(p.coords), '#7fa6c6', .2, 3) for p in getattr(g, 'geoms', [g])]
    for y in np.arange(-19.2, 20, 1.6): g = LineString([(y, -10.5), (y, 10.5)]).difference(unary_union([Point(0, q).buffer(2.3) for q in C.ZH])); [line(b, list(p.coords), BR, .25, 3) for p in getattr(g, 'geoms', [g])]
    for z in C.ZH: draw(b, Point(0, z).buffer(2.3), 'w', ORA, 2., 5); label(b, 0, z, 'hatch', 2.4, SOFT, 9)
    dim(b, (-C.LA, -12.2), (C.LA, -12.2), 0, 9); dim(b, (8.5, -7.2), (8.5, 5.6), 0, 9); dim(b, (-2.2, 0.), (2.2, 0.), 0, 9); dim(b, (11.5, -10.5), (11.5, 10.5), 0, 9); label(b, -14.5, 7.6, 'LS1', 2.2, BLUE, 9); label(b, -14.5, -8.4, 'ring frames', 2.2, BR, 9); label(b, 0, 9.4, 'insert IP1', 2.4, BLUE, 9); label(b, -7.5, 0, 'thinner to\nthe outside', 2., BLUE, 9); dim(b, (C.LA, -12.2), (C.LA+C.LT, -12.2), 0, 9)
    c = s.view(330, 300, 160, 136, -.8, -.75, 15); s.t(326, 440, 'C  Edge of a hatch, cut, 1:15', 10, w='bold'); draw(c, box(-.7, -.05, 0, .05), STL, INK, .4, 3); draw(c, box(0, -.35, .10, .35), ORA, INK, .4, 4); draw(c, box(.10, -.12, .22, -.02), '#d8dde2', INK, .3, 3); draw(c, box(.10, -.02, 1.5, .10), '#eef1f4', INK, .4, 3); label(c, .9, .04, 'hatch, by its maker', 2.2, SOFT, 9); label(c, -.4, .0, 'IP1, 100 or 80', 2.2, INK, 9, box_=False); label(c, .05, .42, 'coaming CO1, 100 x 700', 2.2, ORA, 9); label(c, -.45, .3, 'outside', 2.2, SOFT, 9); label(c, -.45, -.5, 'bay', 2.2, SOFT, 9); draw(c, box(-.7, -.25, -.12, -.05), 'none', BLUE, .5, 3); label(c, -.42, -.17, 'LS1 ends at cross piece', 1.9, BLUE, 9); dim(c, (.0, -.5), (.10, -.5), 0, 9); dim(c, (.32, -.35), (.32, .35), 0, 9)
    s.table(508, 432, [('Mark', 14, 'l'), ('Part', 52, 'l'), ('Size', 102, 'l')], [('IP1', 'Insert plate, 12', '21.0 x 10.0 m, 100 mm aft of y -60, 80 mm ahead; then 5.0 m of taper'), ('CO1', 'Coaming, 24', f'ring 100 x 700, inside {2*C.RH:.2f} m'), ('-', 'All steel', 'S690QL, over 50 mm counted with 650 MPa')], 6.8, head='Parts')
    s.table(508, 384, [('y', 14, 'r'), ('Plate', 14, 'r'), ('Spine', 18, 'r'), ('Hole bare', 22, 'r'), ('Coaming', 22, 'r'), ('Insert', 18, 'r'), ('Behind', 18, 'r')], [[f'{r[0]:.0f}', f'{r[1]:.0f}', f'{r[3]:.0f}', f'{r[4]:,.0f}', f'{r[5]:.0f}', f'{r[6]:.0f}', f'{r[7]:.0f}'] for r in C.RES], 6.8, head='Highest stress when one drive fails, MPa'); s.t(508, 330, 'Hole bare: the plate of the spine with a hole and nothing round it.', 7.5, c=SOFT)
    s.bar(60, 234, 150); s.bow(200, 234); SB.CH_(24, 206, s, C.MYH); SB.working(s, 236, 214, ['24'], 210)
    s.notes(['#What this is', 'Each container docks at a round hatch. The holes sit where the ship bends most.', '#How it works', 'A thick plate and a stiff ring round the hole draw the force round the opening.', '#How far to trust it', 'A flat plate with a hole, calculated with small elements. For a bare hole the program gives 3.74 times the stress of the plate, the same as the textbook (Howland). Weights of the ship are estimates.', '#See', 'S-148 the whole ship.'], 535, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); hatch(p); p.close(); print(C.bad)
