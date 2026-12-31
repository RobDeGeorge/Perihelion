"""S-162 openings for the escape pods and the relief of the cistern. The numbers come from struct_open.py."""
import struct_open as C, steel_big as SB
from sheet import *
from shapely.geometry import box, Point, Polygon
BLUE, RED, SOFT, ORA = SB.BLUE, SB.RED, SB.SOFT, '#c7761a'
def pods(pdf):
    s = Sheet('S-162', 'Openings for escape pods, relief of the cistern', '60, 40, 1000', f'{C.ROOMS} rooms with four pods; four relief pipes at y -376 and -312', where=(-48, unary_union([Point(x, y).buffer(4) for x, y in C.RP])))
    a = s.view(24, 440, 340, 114, -10.2, -1.3, 60); s.t(26, 566, 'A  Hull at a pod room from inside, 1:60', 10, w='bold')
    draw(a, box(-9.9, 0, 9.9, 4), '#e4e7ea', INK, .5, 1); [draw(a, box(-9.9, z-.15, 9.9, z+.05), INK, INK, .4, 6) for z in (0, 4)]
    fx = [i*1.6 for i in range(-6, 7)]; ins = [(min(k*2.7, k*9.7), max(k*2.7, k*9.7)) for k in (1, -1)]
    [draw(a, box(p, .05, q, 3.85), '#d3dbe4', BLUE, .7, 2) for p, q in ins]; [draw(a, box(x-.11, 0, x+.11, 4), SOFT, SOFT, .3, 3) for x in fx if not any(p-.3 < x < q+.3 for p, q in ins)]
    for x in C.PX: draw(a, Point(x, 1.3+.2).buffer(1.45), BLUE, BLUE, .4, 4); draw(a, Point(x, 1.5).buffer(1.42), 'w', INK, .6, 5); draw(a, Point(x, 1.5).buffer(1.15), 'none', ORA, .9, 6); label(a, x, 1.5, 'pod 2.30', 2., ORA, 9, box_=False)
    for k in (1, -1): draw(a, box(k*6.2-.05, 0, k*6.2+.05, 4), RED, RED, .4, 7); [draw(a, box(k*x-.15, 0, k*x+.15, 4), RED, RED, .4, 3) for x in (2.98, 9.42)]
    [dim(a, (p, -.6), (q, -.6), 0, 9) for p, q in zip(C.PX, C.PX[1:])]; label(a, 0, 2.4, 'frames F1,\nevery 1.60 m', 2., SOFT, 9); label(a, 6.2, 4.45, 'UM', 2.2, RED, 9); label(a, 2.98, 4.45, 'UE', 2.2, RED, 9); label(a, 9.42, 4.45, 'UE', 2.2, RED, 9); label(a, -6.2, 4.45, 'insert plate 50', 2.1, BLUE, 9)
    b = s.view(384, 440, 290, 114, 2.4, -1.6, 40); s.t(386, 566, 'B  A pair of pods from above, on the axis, 1:40', 10, w='bold')
    draw(b, box(2.4, -.012, 2.7, .013), INK, INK, .4, 4); draw(b, box(2.7, -.025, 9.7, .025), BLUE, BLUE, .4, 3); draw(b, box(9.7, -.012, 10.3, .013), INK, INK, .4, 4)
    for x in (4.7, 7.7):
        draw(b, box(x-1.42, -.03, x+1.42, .5), 'w', 'none', .1, 4)
        for k in (1, -1): draw(b, box(min(x+k*1.42, x+k*1.45), 0, max(x+k*1.42, x+k*1.45), .5), INK, INK, .4, 6)
        draw(b, box(x-1.15, -1.2, x+1.15, .1), '#f6e2cf', ORA, .8, 5); label(b, x, -.6, 'pod', 2.3, ORA, 9, box_=False); draw(b, box(x-1.44, .5, x+1.44, .56), '#2f7d4f', '#2f7d4f', .4, 7); label(b, x, .8, 'lid, opens inwards', 2., '#2f7d4f', 9); draw(b, box(x-1.38, -1.3, x+1.38, -1.24), 'w', SOFT, .8, 7)
    [draw(b, box(6.2+p, 0, 6.2+q, .5), RED, RED, .3, 7) for p, q in ((-.05, -.01), (.01, .05))]
    for x in (2.98, 9.42): draw(b, box(x-.15, .025, x+.15, .525).difference(box(x-.125, .05, x+.125, .5)), RED, RED, .4, 6)
    dim(b, (3.28, 1.35), (6.12, 1.35), 0, 9); dim(b, (6.12, 1.35), (6.28, 1.35), 0, 9); label(b, 9.8, .8, 'room', 2.2, SOFT, 9); label(b, 9.8, -.8, 'space', 2.2, SOFT, 9); label(b, 6.2, -1.38, 'cap, off before the start', 2., SOFT, 9)
    d = s.view(24, 296, 190, 122, -95, -92, 1000); s.t(26, 424, 'C  Relief of the cistern, y -376, 1:1000', 10, w='bold')
    draw(d, Polygon([(-85, -40.4), (-50, -57), (50, -57), (85, -40.4), (85, 0), (-85, 0)]), '#f2f3f4', INK, .8, 1); draw(d, box(-60, -48, 60, -36), 'w', INK, .8, 3); draw(d, box(-60, -48, 60, -47.4), '#c9ced2', 'none', .1, 4); draw(d, box(-34, -32, 34, -2), 'w', INK, .6, 3); label(d, 0, -17, 'reactor hall', 2.2, SOFT, 9, box_=False); label(d, 0, -42, 'cistern', 2.2, SOFT, 9, box_=False)
    for k in (1, -1): draw(d, box(k*47-.5, -57, k*47+.5, -44), RED, RED, .8, 6); d.annotate('', (k*47, -66), (k*47, -58), arrowprops=dict(arrowstyle='-|>', color=RED, lw=1), zorder=9)
    label(d, 0, -64, 'four pipes, 1.1 m clear, two discs each, 130 kPa', 2.1, RED, 9)
    s.table(236, 420, [('Mark', 14, 'l'), ('Part', 72, 'l'), ('Size, S690QL', 92, 'l')], [('', 'Insert plate, one for each pair', '7.0 x 3.8 m, 50 mm'), ('', 'Collar round each opening', f'{C.D} m clear, 30 x 500'), ('UM', 'Post between two pods', '2 plates 40 x 500, deck to deck'), ('UE', 'Post beside a pair', 'box 500 x 300 x 25, deck to deck'), ('', 'Steel in a room, in 22 rooms', f'{C.W1:.0f} t, {C.WT:,.0f} t'), ('', 'Relief pipe of the cistern', '1,100 clear, 20 mm, rings every 1.5 m')], 7.6, head='Parts')
    s.table(430, 420, [('Member', 78, 'l'), ('Check', 100, 'l'), ('Found', 16, 'r'), ('Limit', 16, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{f:,.1f}', f'{l:,.0f}', u, f'{f/l*100:.0f}%') for m, k, f, l, u in C.MYO], 7.4, head='Checks')
    SB.working(s, 24, 270, ['37', '38'], 250)
    s.key([(BLUE, 'none', None, 'Insert plate'), (RED, 'none', None, 'Posts, relief pipes'), (ORA, 'none', None, 'Pods'), ('#2f7d4f', 'none', None, 'Lids')], 566)
    s.notes(['#What this is', 'How the hull carries on round four holes of 2.84 m that stand 0.16 m apart.', '#Rooms', '17 forward, 5 aft, 528 seats. Where a room lies in a sloped hull, the posts follow the slope.', '#Not checked', 'Force of the launch, heat of a motor in the opening: maker.', '#Outside', 'Four flush covers of 1.3 m come into the 3D model with the next hull build.', '#See', 'A-299 ways out, M-260 lead, S-133 cistern.'], 500, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); pods(p); p.close(); print(C.bad)
