"""S-154 floors under the tanks and of the reactor hall. The numbers come from struct_floor.py."""
import math, numpy as np, struct_floor as C, struct_big as W, steel_big as SB
from sheet import *
from shapely.geometry import Point, Polygon, LineString, box
BLUE, RED, SOFT = SB.BLUE, SB.RED, SB.SOFT; NEW = '#e6b3a8'; H = W._H
def feet(pdf):
    P, O = H.PROP, H.OXY; PO = Polygon(P['outer']); R = H.HALL; OB = box(-39, O['y0'], 39, O['y1']); HB = box(-34, R['y0'], 34, R['y1'])
    s = Sheet('S-154', 'Floors under the tanks', '400, 500, 40', 'Hydrogen halls at -36, oxygen rooms at -36 and +8, reactor hall at -32', where=(-36, unary_union([PO, Polygon([(-x, y) for x, y in P['outer']]), OB, HB])))
    def webs(a, g, x0, y0, sp, lw=.18):
        b = g.bounds
        for ax, lo, hi in ((0, b[0], b[2]), (1, b[1], b[3])):
            q = (x0 if ax == 0 else y0)
            while q < hi:
                L = LineString([(q, b[1]), (q, b[3])] if ax == 0 else [(b[0], q), (b[2], q)]).intersection(g); [line(a, list(m.coords), RED, lw, 3) for m in (L.geoms if hasattr(L, 'geoms') else [L]) if m.geom_type == 'LineString']; q += sp
    a = s.view(24, 315, 110, 232, 40, -302, 400); s.t(26, 555, 'A  Floor FL4, hydrogen, starboard, 1:400', 10, w='bold'); draw(a, PO, '#f4f5f6', INK, 1., 2); webs(a, PO, P['x0'], -300, C.SPF)
    for q in W.PT: draw(a, Point(q['x'], q['y']).buffer(q['r']), 'none', BLUE, .6, 5, ls='--')
    [draw(a, Point(x, y).buffer(.6), INK, 'none', .1, 7) for F, x, y in C.LEGS]; [label(a, q['x'], q['y'], f'tank {i+1}', 2.3, BLUE, 9) for i, q in enumerate(W.PT)]; line(a, [(42, -222), (62.5, -222)], '#2c7a4b', .9, 8); label(a, 60, -217.5, 'floor 1.0 m\ndeep ahead', 1.9, '#2c7a4b', 9); dim(a, (42, -301.4), (80.5, -301.4), 0, 9)
    b = s.view(150, 460, 205, 80, -41, -307.5, 400); s.t(150, 555, 'B  Floor FL5 at -36, nine oxygen drums, 1:400', 10, w='bold'); draw(b, OB, '#f4f5f6', INK, 1., 2); webs(b, OB, -39, -300, 2.)
    for x in C.nD: draw(b, box(x-6.9, -300+3.2, x+6.9, -278-3.2), 'none', BLUE, .5, 5, ls='--'); [draw(b, box(x+k*2.2-.8, y-.5, x+k*2.2+.8, y+.5), INK, 'none', .1, 7) for k in (1, -1) for y in C.YO]
    [draw(b, box(x-.4, y-.4, x+.4, y+.4), RED, 'none', .1, 8) for x in W.RACKX for y in C.YO]; label(b, 0, -304.5, 'black: cradles of the lower drums.  red: posts OP1 of the upper four', 2., INK, 9, box_=False)
    c = s.view(150, 372, 205, 80, -41, -303.5, 400); s.t(150, 448, 'C  Floor FL6 at +8, three oxygen balls, 1:400', 10, w='bold'); draw(c, OB, '#f4f5f6', INK, 1., 2); webs(c, OB, -39, -300, 2.)
    for x in (-26., 0., 26.): draw(c, Point(x, -288.6).buffer(8.5), 'none', BLUE, .5, 5, ls='--'); [draw(c, Point(x+C.RBL*math.cos(2*math.pi*(i+.5)/10), -288.6+C.RBL*math.sin(2*math.pi*(i+.5)/10)).buffer(.5), INK, 'none', .1, 7) for i in range(10)]
    dim(c, (-39, -302), (39, -302), 0, 9)
    d = s.view(375, 345, 160, 200, -40, -390, 500); s.t(375, 555, 'D  Reactor hall, floor at -32, 1:500', 10, w='bold'); draw(d, HB, '#f4f5f6', INK, 1., 2); SH = [(-14.25, -332.35, 'RCL-N'), (12.5, -361.0, 'RCL-S')]; hol = [box(x-.95, y-.95, x+.95, y+.95) for x, y, _ in SH]
    x = -32.5
    while x < 34: g = LineString([(x, R['y0']), (x, R['y1'])]).difference(unary_union([h.buffer(.3) for h in hol])); [line(d, list(m.coords), BLUE, .35, 3) for m in (g.geoms if hasattr(g, 'geoms') else [g])]; x += 2.5
    for j in range(8): y = R['y0']+5+10*j; line(d, [(-34, y), (34, y)], RED, .9, 4)
    [draw(d, box(-55.+10*i-w, R['y0']+5+10*j-w, -55.+10*i+w, R['y0']+5+10*j+w), INK, 'none', .1, 6) for i in range(12) for j in range(8) for w in (.35,) if abs(-55+10*i) < 34]
    for h, (x, y, n) in zip(hol, SH): draw(d, h, 'w', '#c7761a', 1.1, 8); label(d, x+(5.2 if x < 0 else 5.4), y+2.3, f'{n}, hole\n1.9 x 1.9', 1.9, '#c7761a', 9)
    label(d, 0, -346.6, 'reactor and its floor FL7: S-156', 2., SOFT, 9); label(d, -26, -349, 'FG1', 2.2, RED, 9); label(d, -22.5, -374, 'FB1', 2.2, BLUE, 9); dim(d, (15, -386.5), (25, -386.5), 0, 9)
    e = s.view(550, 400, 92, 145, -1.7, -3.3, 40); s.t(550, 555, 'E  FL4 under a leg, 1:40', 10, w='bold')
    draw(e, box(-1.7, -.025, 1.9, 0), INK, INK, .4, 5); draw(e, box(-1.7, -2.425, 1.9, -2.4), INK, INK, .4, 5); [draw(e, box(x-.01, -2.4, x+.01, -.025), NEW, RED, .4, 5) for x in (-1., 0., 1.)]; draw(e, box(-.25, 0, .25, 1.7), '#a9c6dd', INK, .5, 4); draw(e, box(-.4, 0, .4, .06), '#39454f', INK, .2, 6)
    label(e, .85, 1.1, 'leg LG1\n500 x 25', 2.2, INK, 9); label(e, 1., -1.2, 'web 20', 2.2, RED, 9); label(e, -.95, .3, 'plate 25', 2.2, INK, 9); label(e, -.95, -2.75, 'plate 25', 2.2, INK, 9); dim(e, (1.6, -2.425), (1.6, 0), 0, 9); label(e, -.5, -1.2, 'web 20 added\nunder the leg', 1.9, RED, 9)
    s.table(24, 300, [('Mark', 13, 'l'), ('Floor', 58, 'l'), ('Size, S690QL', 74, 'l'), ('t', 14, 'r')], [('FL4', 'Hydrogen halls, -36, both sides', f'2 plates 25, {C.DF} m apart, webs 20 every 2.0 m', f'{2*C.FP_["W"]*.82:,.0f}'), ('FL5', 'Lower oxygen room, -36', '2 plates 25, 2.4 m apart, webs 20 every 2.0 m', f'{C.FO1["W"]:,.0f}'), ('FL6', 'Upper oxygen room, +8', '2 plates 25, 1.8 m apart, webs 16 every 2.0 m', f'{C.FO2["W"]:,.0f}'), ('FG1', 'Reactor hall, girders across', '1,200 x 500, S355', ''), ('FB1', 'Reactor hall, beams, every 2.5 m', '800 x 300, S355', f'{C.WH_:,.0f}')], 6.8, head='Parts')
    SB.CH_(24, 235, s, C.MYQ); SB.working(s, 225, 338, ['29'], 285)
    s.key([('line', RED, '-', 'Webs, girders FG1', .9), ('line', BLUE, '-', 'Beams FB1', .5), (INK, INK, None, 'Feet, legs, columns'), ('line', BLUE, '--', 'Tank over the floor', .6), ('w', '#c7761a', None, 'Hole for a cooling shaft')], 566)
    s.notes(['#What this is', 'The floors that carry the heaviest things aboard. S-133 left them open.', '#Webs on the plans', 'Every web is drawn. Under each leg that misses a web an extra piece 20 x 2.4 m is added between two webs.', '#Pipes', 'Holes for the oxygen lines are listed on S-133. Holes up to 0.6 m in the webs need a ring.', '#How far to trust it', 'Plate formula, first check.', '#See', 'S-156 floor FL7 under the reactor: beams FB1 and FG1 of this sheet are its upper part. S-130 bulkheads PB1, S-133 tanks, S-144 generator cells, M-251 reactor cooling.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); feet(p); p.close(); print(C.bad)
