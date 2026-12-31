"""S-144 floor and cells of the turbine generators, S-145 their radiator on the housing. The numbers come from struct_gen.py; steel.py draws the sheets."""
import math, itertools, struct_gen as W, struct_big as B, steel_big as SB
from sheet import *
from shapely.geometry import Point, Polygon, box
from shapely.affinity import rotate
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; bar = SB.bar; STL = '#a9c6dd'; ORA = '#c7761a'; GRN = '#2b7a45'
HX, HA, HB = 34., -384., -304.; T = lambda x, y: (y, -x); YC = W.YC
TURB = [(k*21., y) for k in (1, -1) for y in (-324., -364.)]                              # the four big turbines, bases 8.4 x 23.2 m, source/build_reactor_hall.py
tb = lambda x0, y0, x1, y1: Polygon([T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)])
def beams():
    """FB1 every 2.50 m and FG1 on the column lines round the four cells: [(mark, (x, y), (x, y))]"""
    L = []
    for k in (1, -1):
        L += [('FB1', (k*15., y), (k*34., y)) for y in np.arange(-359., -328., 2.5)]; L += [('FG1', (k*x, a), (k*x, a+10)) for x in (15., 25.) for a in (-359., -349., -339.)]
    for y0 in (-329., -369.): L += [('FB1', (x, y0-(10 if y0 < -350 else 0)), (x, y0+10)) for x in np.arange(-15., 15.1, 2.5)]; L += [('FG1', (a, y), (a+10, y)) for y in (y0, y0+10) for a in (-15., -5., 5.)]
    return L
def cells(pdf):
    s = Sheet('S-144', 'Floor under the turbine generators', '250, 100', 'Reactor hall, floor at -32. Cells from the solids in cad/equipment', where=(-32, box(-HX, HA, HX, HB)))
    a = s.view(24, 262, 330, 284, HA-1., -HX-1.4, 250); s.t(26, 555, 'A  Floor beams and cells, plan, bow to the right, 1:250', 10, w='bold'); draw(a, tb(-HX, HA, HX, HB), '#f6f7f8', INK, .6, 1)
    draw(a, Point(*T(0, YC)).buffer(16, 64), '#e8e3ee', SOFT, .3, 2); label(a, *T(0, YC), 'Reactor', 2.8, SOFT, 9, box_=False)
    for x, y in TURB: draw(a, tb(x-4.2, y-11.6, x+4.2, y+11.6), '#eceef0', SOFT, .2, 2); label(a, *T(x+2.4, y), 'Big turbine', 2.1, SOFT, 9, box_=False)
    for i in range(7):
        for j in range(8): x, y = -35.+10*i, -379+10*j; q = T(x, y); abs(x) < 34 and draw(a, box(q[0]-.3, q[1]-.3, q[0]+.3, q[1]+.3), BLUE, 'none', .1, 6)
    for m, p, q in beams(): line(a, [T(*p), T(*q)], BR if m == 'FG1' else BLUE, .9 if m == 'FG1' else .45, 5)
    for n, (x0, y0, x1, y1) in W.CELL.items():
        draw(a, tb(x0, y0, x1, y1), 'none', RED, .8, 7); c = T((x0+x1)/2, (y0+y1)/2); label(a, *c, 'SSTG-'+n, 2.6, RED, 9)
    for n, rr in W.RAIL.items(): line(a, [T(*rr[1][:2]), T(*rr[1][2:])], ORA, .9, 7)
    label(a, *T(31.6, -343.4), 'Rail of the lifting frame, FR1', 2., ORA, 9); label(a, *T(9.6, -329.), 'FG1', 2.2, BR, 9); label(a, *T(27., -334.), 'FB1', 2.2, BLUE, 9); line(a, [T(26.3, -334.), T(24.2, -334.)], BLUE, .2, 9)
    dim(a, T(-15, -349), T(-15, -339), 0, 9); dim(a, T(HX-.9, HA), T(HX-.9, HB), 0, 9); s.bar(40, 252, 250); s.bow(200, 252)
    b = s.view(372, 372, 262, 170, 9.5, -40.2, 100); s.t(374, 555, 'B  Section through cell A1 at y -344, looking to the bow, 1:100', 10, w='bold'); x0, _, x1, _ = W.CELL['A1']; zf, zr, zh = W.ZF, W.ZROOF, W.ZHOOD
    draw(b, box(9.5, zf-.02, 34, zf), INK, INK, .3, 5); draw(b, box(9.5, zf, 16, zf+1.), '#e8e3ee', SOFT, .2, 3); label(b, 12.6, zf+.5, 'Step of the reactor', 2.1, SOFT, 9, box_=False)
    h, H_ = W.FB.h/1e3, W.FG.h/1e3; draw(b, box(15.25, zf-h, 24.75, zf-.02), STL, BLUE, .3, 4); draw(b, box(25.25, zf-h, 34, zf-.02), STL, BLUE, .3, 4); draw(b, box(9.5, zf-h, 14.75, zf-.02), '#e6ebf0', SOFT, .15, 3)
    for x in (15., 25.): draw(b, box(x-.25, zf-H_, x+.25, zf-.02), '#d8b48f', BR, .3, 6); draw(b, box(x-.25, -39.6, x+.25, zf-H_), '#c5d5e4', BLUE, .3, 3); label(b, x+1.05, -38.6, 'CC4', 2.2, BLUE, 9)
    for x in (x0, x1-.15): draw(b, box(x, zf, x+.15, zr), RED, RED, .1, 6)
    draw(b, box(x0, zr-.3, x1, zr), '#efc7c2', RED, .3, 6); draw(b, box(x0, zr, x1, zh), '#fbf1ee', RED, .3, 5); draw(b, box(x0, zh-.1, x1, zh), '#8a8f94', RED, .2, 6); draw(b, box(19., zf, 23., zf+2.9), '#f3c9c0', INK, .3, 6); label(b, 21, zf+1.4, f'Set A1, {W.SET_T:.0f} t', 2.4, INK, 9, box_=False)
    label(b, 21.2, zh-1.1, 'Hood, wire mesh on top', 2.2, RED, 9, box_=False); label(b, 20., zf-h/2, 'FB1, every 2.50 m', 2.3, BLUE, 9, box_=False); label(b, 13.6, zf-H_-.45, 'FG1', 2.3, BR, 9); draw(b, box(30., zf, 30.3, zf+.18), ORA, ORA, .2, 7); draw(b, box(30., zf-.42, 30.3, zf-.02), ORA, ORA, .2, 7); label(b, 30.15, zf-1.25, 'FR1', 2.2, ORA, 9)
    dim(b, (x0, zh+.7), (x1, zh+.7), 0, 9); dim(b, (15, -38), (25, -38), 0, 9); dim(b, (26.6, zf), (26.6, zr), 0, 9); s.bar(380, 362, 100)
    y = s.table(372, 346, [('Mark', 14, 'l'), ('Part', 66, 'l'), ('Size, mm', 66, 'l'), ('Steel', 20, 'l'), ('kg/m', 14, 'r')], [('FB1', 'Floor beams under and beside the cells', f'I {W.FB.h:.0f} x {W.FB.tw:.0f}, flanges {W.FB.bf:.0f} x {W.FB.tf:.0f}', 'S355J2', f'{W.FB.kg:.0f}'), ('FG1', 'Girders from column to column', f'I {W.FG.h:.0f} x {W.FG.tw:.0f}, flanges {W.FG.bf:.0f} x {W.FG.tf:.0f}', 'S355J2', f'{W.FG.kg:.0f}'), ('FR1', 'Beam under the outer rail', f'I {W.RB_.h:.0f} x {W.RB_.tw:.0f}, flanges {W.RB_.bf:.0f} x {W.RB_.tf:.0f}', 'S355J2', f'{W.RB_.kg:.0f}'), ('AB1', 'Anchors of the cell walls', f'{W.NB} x M24, every 600, plate 40 under the wall', '8.8', '')], 6.6, head='Parts')
    SB.CH_(372, y-8, s, [c for c in W.MYG if c[0].split()[0] in ('Floor', 'CC4', 'Anchors', 'Rail')]); SB.working(s, 24, 236, ['19'], 170)
    s.notes(['#What this is', 'Four closed steel cells for the hot-gas generators, one on each side of the reactor.', '#Before you cut', 'The floor inside and round a cell is tight: 6 mm plate, welded, no hole but those of set M. The hatch at (0, -324) goes to (-11, -321).', '#Cells', 'Walls, posts, roof and hood are the solids of the 3D CAD set. Their strength is calculated there: 46 kPa, S690QL.', '#Not covered', 'The other beams of this floor, the weight of the reactor, brackets of the sodium pipes, the steel shaft of the pipes at y -386.']); s.save(pdf)
def radiator(pdf):
    s = Sheet('S-145', 'Radiator of the generators', '400, 300', 'On the reactor housing, +84 to +148. 54 m high and white, chosen by the owner', where=(80, box(-20, W.Y0, 20, W.Y1)))
    a = s.view(24, 330, 385, 215, W.Y0-5., 68., 400); s.t(26, 555, 'A  From starboard, bow to the right, 1:400', 10, w='bold'); draw(a, box(W.Y0-4, 68, W.Y1+4, 84), '#e9edf0', INK, .5, 1); [line(a, [(W.Y0-4, z), (W.Y1+4, z)], SOFT, .2, 2) for z in range(72, 84, 4)]
    draw(a, box(W.Y0-1.5, 84, W.Y1+1.5, 93.3), '#dfe5ea', INK, .4, 3); label(a, (W.Y0+W.Y1)/2, 88.6, 'Pump and valve housing', 2.6, INK, 9, box_=False)
    for i in range(W.NP): y = W.Y0+W.W_*(i+.5); w = W.W_-.35; draw(a, box(y-w/2, W.Z0, y+w/2, W.Z1), '#fdfdfd', SOFT, .3, 4); label(a, y, 134, str(i+1), 2.2, SOFT, 9, box_=False)
    for y in W.YM: draw(a, box(y-.35, 92, y+.35, W.Z1+.4), STL, BLUE, .3, 6); draw(a, box(y-.32, 84, y+.32, W.ZS), 'none', BR, .3, 7)
    label(a, W.YM[1], 143, 'RM1', 2.4, BLUE, 9); label(a, W.YM[1], 108, 'RS1', 2.4, BR, 9); label(a, (W.Y0+W.Y1)/2, 74, 'Rooms, decks 3 to 5', 2.4, SOFT, 9, box_=False)
    dim(a, (W.Y0-2.4, W.Z0), (W.Y0-2.4, W.Z1), 0, 9); dim(a, (W.YM[0], 150.5), (W.YM[1], 150.5), 0, 9); dim(a, (W.Y0, 70), (W.Y1, 70), 0, 9); s.bar(40, 320, 400)
    b = s.view(440, 262, 190, 283, -28., 66., 300); s.t(442, 555, 'B  Across the ship at a mast, looking to the bow, 1:300', 10, w='bold'); draw(b, box(-22, 68, 22, 84), '#e9edf0', INK, .5, 1); [line(b, [(-22, z), (22, z)], SOFT, .25, 2) for z in (72, 76, 80)]; draw(b, box(-.1, 68, .1, 84), BR, BR, .5, 4)
    draw(b, box(-3.5, 84, 3.5, 93.3), '#dfe5ea', INK, .4, 3); draw(b, box(-.5, 84, .5, W.Z1+.4), STL, BLUE, .4, 6); draw(b, box(-.2, W.Z0, .2, W.Z1), 'w', SOFT, .2, 7)
    for k in (1, -1): bar(b, (k*W.XS, W.ZX), (k*.4, W.ZS), .64, '#e2c7a8', BR, 5); draw(b, Point(k*1.2, 94.1).buffer(.75), '#cfd6dc', INK, .3, 8)
    label(b, 5., 140, 'RM1', 2.6, BLUE, 9); label(b, 13.5, 104, 'RS1', 2.6, BR, 9); label(b, 5.4, 74, 'LB1 at x 0', 2.4, BR, 9); label(b, -7.6, 97.4, 'headers', 2.2, INK, 9)
    dim(b, (-19, 84), (-19, W.ZS), 0, 9); dim(b, (19, W.Z0), (19, W.Z1), 0, 9); dim(b, (0, 82), (W.XS, 82), 0, 9); s.bar(450, 252, 300)
    y = s.table(24, 300, [('Mark', 14, 'l'), ('Part', 60, 'l'), ('Size, mm', 86, 'l'), ('Steel', 20, 'l')], [('RM1', 'Six masts, every 28.8 m', 'box 1,000 x 700 x 20, 56 m long', 'S355J2'), ('RS1', 'Twelve stays, from x 16 at +84 to +122', 'tube 640 x 14, 41 m long', 'S355J2'), ('-', '25 girts in the panels', '280 x 300', '3D CAD'), ('-', 'Fifteen panels', f'{(W.W_-.35)*1000:,.0f} x 54,000 x 400, white, stand on the foot', '3D CAD')], 6.6, head='Parts')
    SB.CH_(24, y-8, s, [c for c in W.MYG if c[0].split()[0] in ('Mast', 'Stay', 'Wall')]); SB.working(s, 24, y-62, ['20'], 170)
    s.notes(['#What this is', 'One flat wall on the centre line. Both faces see space. It gives away the heat of three running generators, 37.3 MW.', '#Masts', 'The panels were 42 m high and are now 54. The stays meet the masts at +122, 26 m under the top.', '#Heat', 'Area, coating and temperatures: set M, M-227.', '#Not covered', 'Cross beams in the roof under the stays, what stands under +64, swinging, joints, a hit by grit.']); s.save(pdf)
if __name__ == '__main__':
    import sys, matplotlib; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); cells(p); radiator(p); p.close()
