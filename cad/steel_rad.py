"""S-163 supports of the wide aft radiators and of the belly panels. The numbers come from struct_rad.py."""
import struct_rad as C, steel_big as SB
from sheet import *
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
RED, BLUE, SOFT, ORA = SB.RED, SB.BLUE, SB.SOFT, '#c7761a'; NEW, OLD = '#e6b3a8', '#d5dade'
def oct8(r, c=.41421): return [(r, r*c), (r*c, r), (-r*c, r), (-r, r*c), (-r, -r*c), (-r*c, -r), (r*c, -r), (r, -r*c)]
def rad(pdf):
    s = Sheet('S-163', 'Supports of the aft radiators', '250, 330, 40', 'Banks to x 63, y -176 to -88.7; belly panels y -264 to -200', where=(0, unary_union([box(-63, -176, 63, -88.7), box(-45, -264, -14, -200), box(14, -264, 45, -200)])))
    a = s.view(24, 352, 330, 200, -4, 0, 250); s.t(26, 562, 'A  Half of a ring frame at y -173, -123, -73, looking forward, 1:250. Under the spine the same, upside down', 10, w='bold')
    draw(a, Polygon(oct8(33, .5)).difference(Polygon(oct8(24.8))).intersection(box(-4, 0, 34, 34)), OLD, INK, .6, 2); label(a, 17.5, 21.5, 'ring frame of the spine', 2.3, INK, 9)
    draw(a, box(40, 5, 77, 33), '#f6f1e6', SOFT, .5, 1); label(a, 62, 14, 'cargo block behind it,\ncomes out sideways', 2.4, SOFT, 9)
    draw(a, LineString([(30, 12), (77, 31)]).buffer(1.3, cap_style=2).intersection(box(24, 0, 77, 40)), 'none', SOFT, .4, 3, ls='--'); label(a, 70, 24.5, 'arm of the frame', 2., SOFT, 9)
    draw(a, box(-4, 33.55, 15, 34.65), OLD, INK, .6, 5); draw(a, box(15, 33.55, 60, 34.65), NEW, RED, .8, 5); draw(a, LineString([(30.6, 18.5), (43, 33.55)]).buffer(.5, cap_style=2), OLD, INK, .6, 4); draw(a, box(14.4, 32.4, 15.6, 33.55), OLD, INK, .6, 4)
    for x in (15, 44, 59): draw(a, box(x-.35, 34.65, x+.35, 35.45), NEW if x == 59 else OLD, RED if x == 59 else INK, .7, 6); a.annotate('', (x, 35.9), (x, 41), arrowprops=dict(arrowstyle='-|>', color=ORA, lw=1.2), zorder=9); label(a, x, 42.2, f'{C.PR_[float(x)]:.0f} kN', 2.4, ORA, 9)
    draw(a, box(-4, 35.5, 63, 35.75), 'w', BLUE, .9, 7); label(a, 30, 37.2, 'panels', 2.3, BLUE, 9); label(a, 51, 32., 'RB2', 2.6, RED, 9); label(a, 34.2, 27.5, 'RS1', 2.6, INK, 9); label(a, 62.3, 33.6, 'RR1', 2.6, RED, 9)
    dim(a, (0, -2.4+4.4), (43, -2.4+4.4), 0, 9); dim(a, (43, 2), (60, 2), 0, 9)
    b = s.view(372, 470, 300, 82, -180, -10, 330); s.t(374, 562, 'B  Rail RR1 from the side, bow to the right, 1:330', 10, w='bold')
    draw(b, box(-176, 0, -88.7, .9), NEW, RED, .8, 5); draw(b, box(-176, .95, -88.7, 1.2), 'w', BLUE, .7, 5)
    for y in C.YF[:2]: draw(b, box(y-.6, -1.1, y+.6, 0), NEW, RED, .8, 5); label(b, y, -3., f'frame y {y:.0f}', 2.2, INK, 9)
    draw(b, box(-88.7, 0, -85, .9), 'none', SOFT, .5, 4, ls='--'); label(b, -160, 4., 'slides', 2.2, SOFT, 9); label(b, -123, 4., 'held fast', 2.2, RED, 9); label(b, -98, -3., 'on to the frame\nat y -73', 2.1, SOFT, 9); draw(b, box(-161.2, -6, -158.8, -.15), 'none', SOFT, .6, 5); label(b, -160, -7.6, 'container, 150 under it', 2.1, SOFT, 9); dim(b, (-173, 7.), (-123, 7.), 0, 9)
    c = s.view(372, 352, 130, 92, -.5, -.6, 40); s.t(374, 450, 'C  Post RP1 of a belly panel, 1:40', 10, w='bold')
    draw(c, box(-.4, 2.5, 4.6, 2.535), INK, INK, .4, 5); draw(c, box(1.95, 2.485, 2.25, 2.5), RED, RED, .4, 6); draw(c, box(2.016, 1.7, 2.184, 2.485), NEW, RED, .7, 5); draw(c, box(1.9, 1.68, 2.3, 1.7), RED, RED, .4, 6); draw(c, box(-.4, 1.62, 4.6, 1.66), 'w', BLUE, .9, 6)
    label(c, 3.4, 2.72, 'hull plate', 2.2, INK, 9); label(c, 3.3, 1.42, 'belly panel', 2.2, BLUE, 9); label(c, 1.1, 2.3, 'pad 300 x 300 x 15,\nwelded all round', 2.1, RED, 9); label(c, 1.05, 1.86, 'foot with a slot, two M20', 2.1, RED, 9); label(c, 3.1, 2.1, 'tube 168.3 x 8,\n0.5 to 4 m', 2.1, INK, 9)
    s.table(524, 446, [('Mark', 14, 'l'), ('Part', 60, 'l'), ('Size, S355', 66, 'l')], [('RB2', 'Beam at a ring frame, x 15 to 60', '1,100 high, 1,200 wide, 35'), ('RS1', 'Strut, x 31 to 43, wall thicker', 'tube 1,000 x 16, was 12'), ('', 'Post, as today, x 15', 'tube 1,200 x 12'), ('RR1', 'New rail, x 59, over and under', '700 x 900 x 16'), ('RR2', 'Rails at x 15 and 44, plate thicker', '700 x 900 x 26'), ('RP1', 'Post, every 7.75 x 3.85 m', 'tube 168.3 x 8'), ('', 'New steel, without posts', f'{C.WN:.0f} t')], 7.2, head='Parts')
    s.table(24, 326, [('Member', 90, 'l'), ('Check', 110, 'l'), ('Found', 18, 'r'), ('Limit', 18, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{d:,.0f}', f'{l:,.0f}', u, f'{d/l*100:.0f}%') for m, k, d, l, u in C.MYR], 7., head='Checks')
    SB.working(s, 310, 326, ['39'], 235)
    s.key([(NEW, RED, None, 'New steel'), (OLD, INK, None, 'Steel as today'), ('w', BLUE, None, 'Radiator panels'), ('#f6f1e6', SOFT, None, 'Cargo block')], 566)
    s.notes(['#What this is', 'The steel for the wide banks and the belly panels, decided on 31 December. The owner may still change them.', '#Look', 'Seen from outside: beams at three ring frames 15 m longer each side, one more rail over and under, the two old rails and the strut with thicker plate. No post beside the cargo.', '#How far to trust it', 'Hand calculation. Swinging of the free ends and of the rails is not counted.', '#See', 'M-261 pipes, M-262 panels and loads, S-149 hatches, S-150 ends of the spine.'], 500, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); rad(p); p.close(); print(C.bad)
