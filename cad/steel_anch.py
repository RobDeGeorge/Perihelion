"""S-161 anchors of the sodium pipes. The numbers come from struct_anch.py."""
import struct_anch as C, steel_big as SB
from sheet import *
from shapely.geometry import box, Point
BLUE, RED, SOFT, ORA = SB.BLUE, SB.RED, SB.SOFT, '#c7761a'; EW = C.EW
def anchors(pdf):
    s = Sheet('S-161', 'Anchors of the sodium pipes', '600, 40, 20', f'{len(C.AN)} anchors of the four generator loops, shaft in the wall EW1', where=(-28, unary_union([box(k*33 if k > 0 else -38, -388, 38 if k > 0 else -33, -304) for k in (1, -1)])))
    a = s.view(24, 400, 172, 154, -50, -396, 600); s.t(26, 566, 'A  Anchors from above, bow up, 1:600', 10, w='bold'); draw(a, box(-34, -384, 34, -304), 'none', INK, .7, 2); label(a, 0, -330, 'reactor hall', 2.4, SOFT, 9)
    for k in (1, -1): draw(a, box(min(k*6, k*47), -388, max(k*6, k*47), -384.1), '#e4e7ea', SOFT, .4, 2); draw(a, box(min(k*33, k*38), -388, max(k*33, k*38), -384.1), RED+'33', RED, .9, 3)
    c = dict(SA1=BLUE, SA2=ORA, SA3='#2f7d4f', SA4=RED, SA5=INK); [a.plot(r['x'], r['y'], 'o', ms=3.4, color=c[k], zorder=8-i) for i, k in enumerate(('SA1', 'SA2', 'SA3', 'SA4', 'SA5')) for r in C.KIND[k]]
    label(a, 22, -392, 'shaft in wall EW1', 2.1, RED, 9)
    b = s.view(212, 400, 250, 154, 30.6, -389.4, 40); s.t(214, 566, 'B  Shaft from above, starboard, at an anchor, 1:40', 10, w='bold'); t = .06
    y0, y1 = -388, -384.1
    for y in (y0, y1-t): draw(b, box(31, y, 40, y+t), INK, INK, .4, 5)
    for x in (33, 38): draw(b, box(x-.03, y0, x+.03, y1), RED, RED, .5, 6)
    draw(b, box(39-.012, y0, 39+.012, y1), SOFT, SOFT, .4, 5); draw(b, box(36-.012, y0, 36+.012, y1), 'none', SOFT, .5, 3, ls=':')
    for y in (-384.74, -386.46): draw(b, box(33.03, y-.125, 37.97, y+.125), BLUE, BLUE, .4, 6)
    for x in (35, 36):
        for y in (-385.2, -386.0): draw(b, Point(x, y).buffer(.3), '#f6e2cf', ORA, .7, 7); draw(b, Point(x, y).buffer(.11), 'w', ORA, .9, 8)
    dim(b, (33, -388.45), (38, -388.45), 0, 9); dim(b, (32.3, y0), (32.3, y1), 0, 9); label(b, 34, -385.6, 'four pipes,\ntwo loops', 2.1, ORA, 9); label(b, 37.1, -384.4, 'SA4', 2.2, BLUE, 9); label(b, 37.1, -387.2, 'web at x 36 left out', 2., SOFT, 9); label(b, 34.4, -383.7, 'heat exchangers', 2.2, SOFT, 9); label(b, 34.4, -389., 'engine hall', 2.2, SOFT, 9)
    d = s.view(480, 440, 200, 114, -2.3, -.95, 20); s.t(482, 566, 'C  Shoe on a beam SA4, 1:20', 10, w='bold')
    draw(d, box(-1.6, -.25, 1.2, 0).difference(box(-1.6, -.238, 1.2, -.012)), BLUE, INK, .5, 5); draw(d, box(-.3, 0, .3, .03), '#efe3c8', ORA, .5, 6); draw(d, box(-.3, .03, .3, .05), RED, RED, .5, 6); [draw(d, box(x-.008, .05, x+.008, .45), RED, RED, .5, 6) for x in (-.15, .15)]; draw(d, Point(0, .72).buffer(.3), '#f6e2cf', ORA, .7, 7); draw(d, Point(0, .72).buffer(.11), 'w', ORA, 1.4, 8)
    for z, w in ((.72, 'pipe with insulation, 0.60 m'), (.25, 'shoe 1.4404, 200 x 600, 4 x M20'), (.02, 'ceramic pad 30 mm'), (-.13, 'SA4, box 250 x 250 x 12')): d.text(.75, z, w, fontsize=7, va='center', color=INK, zorder=20, bbox=dict(fc='w', ec='none', pad=.5))
    s.table(24, 380, [('Mark', 14, 'l'), ('Where', 96, 'l'), ('Number', 16, 'r'), ('Steel', 66, 'l')], [('SA1', 'Hole in the wall of a generator cell', len(C.KIND['SA1']), 'frame, channel 200, plate 20'), ('SA2', 'Side wall of the reactor hall', len(C.KIND['SA2']), 'bracket, box 200 x 200 x 12'), ('SA3', 'Between the two plates of the double wall', len(C.KIND['SA3']), 'beam from plate to plate, box 200 x 12'), ('SA4', 'Risers in the shaft', len(C.KIND['SA4']), 'beam, box 250 x 250 x 12, 5.0 m'), ('SA5', 'Shoulder of the hull, wall of the pump housing', len(C.KIND['SA5']), 'beam, box 200 x 200 x 12')], 7.6, head='Anchors, S355')
    s.table(240, 380, [('Member', 82, 'l'), ('Check', 104, 'l'), ('Found', 16, 'r'), ('Limit', 16, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{f:,.0f}', f'{l:,.0f}', u, f'{f/l*100:.0f}%') for m, k, f, l, u in C.MYA], 7.6, head='Checks')
    SB.working(s, 24, 270, ['36'], 250)
    s.key([(BLUE, 'none', None, 'SA1, SA4 in B'), (ORA, 'none', None, 'SA2, pipes'), ('#2f7d4f', 'none', None, 'SA3'), (RED, 'none', None, 'SA4, shaft'), (INK, 'none', None, 'SA5')], 566)
    s.notes(['#What this is', 'What holds the hot sodium pipes, so that each piece between two bellows stays in place.', '#Places', 'M_anchors.csv of set M has every place and force.', '#Not checked', 'Fire of sodium in the shaft: argon and tray first. Heat into the wall: pads by their maker.', '#See', 'S-157 wall EW1, S-132 double wall, S-144 cells, M-246 sodium.'], 490, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); anchors(p); p.close(); print(C.bad)
