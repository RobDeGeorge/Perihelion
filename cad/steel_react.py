"""S-156 floor under the reactor. The numbers come from struct_react.py."""
import math, struct_react as C, struct_floor as F, steel_big as SB, struct_gen as G
from sheet import *
from shapely.geometry import Point, Polygon, LineString, box
BLUE, RED, SOFT, ORA = SB.BLUE, SB.RED, SB.SOFT, '#c7761a'; NEW = '#e6b3a8'
SH = [(-14.25, -332.35, 'RCL-N'), (12.5, -361.0, 'RCL-S')]
def floor(pdf):
    s = Sheet('S-156', 'Floor under the reactor', '250, 200, 40', 'Hall floor at -32, 4 m deep down to the roof of the cistern at -36', where=(-32, box(C.X0, C.Y0, C.X1, C.Y1)))
    a = s.view(24, 215, 290, 336, -36, -386.5, 250); s.t(26, 566, 'A  Webs of the floor, bow up, 1:250', 10, w='bold'); draw(a, box(C.X0, C.Y0, C.X1, C.Y1), '#f4f5f6', INK, 1., 2); m = C.MID; draw(a, box(m[0], m[2], m[1], m[3]), '#f3dcd6', RED, .5, 2)
    hol = unary_union([box(x-.95, y-.95, x+.95, y+.95) for x, y, _ in SH]+[Point(x, y).buffer(1.35) for x, y in C.DMP])
    def ln(p, q, c, w): g = LineString([p, q]).difference(hol); [line(a, list(k.coords), c, w, 3) for k in (g.geoms if hasattr(g, 'geoms') else [g])]

    for i in range(-6, 7): x = 5.*i; ln((x, C.Y0), (x, C.Y1), BLUE, .4)
    for i in range(16): y = C.Y0+5*i; ln((C.X0, y), (C.X1, y), BLUE, .4)
    for i in range(-8, 9): q = 2.5*i; ln((q, m[2]), (q, m[3]), RED, .5); ln((m[0], C.YC+q), (m[1], C.YC+q), RED, .5)
    P = [Point(x, y) for x, y in C.FT]; draw(a, Polygon([p.coords[0] for p in P]), 'none', INK, 1.6, 6)
    for p in P: draw(a, box(p.x-1.2, p.y-1.2, p.x+1.2, p.y+1.2), INK, 'w', .4, 8)
    for x, y, n in SH: draw(a, box(x-.95, y-.95, x+.95, y+.95), 'w', ORA, 1.2, 8); label(a, x+(-4.6 if x < 0 else 4.8), y, n, 2.2, ORA, 9)
    for x, y in C.DMP: draw(a, box(x-2.5, y-2.5, x+2.5, y+2.5), 'none', INK, .9, 7); draw(a, Point(x, y).buffer(1.35), 'w', ORA, 1.1, 8)
    for k in (1, -1):
        for y in (-375., -312.): draw(a, Point(k*31, y).buffer(.85), 'w', ORA, 1., 8); label(a, k*27.6, y+2.4, 'RHV', 1.9, ORA, 9)
        for y in (-354., -334.): label(a, k*28, y, 'generator\ncell', 1.9, SOFT, 9)
    label(a, 0, -324.6, 'reactor on eight feet, 7,700 to 27,200 t (estimate), and 7,700 t of lead', 2.4, INK, 9); label(a, 0, C.YC, 'dump\npipes', 1.9, ORA, 9); dim(a, (C.X0, C.Y1+1.3), (C.X1, C.Y1+1.3), 0, 9); dim(a, (C.X0-1.2, C.Y0), (C.X0-1.2, C.Y1), 0, 9); dim(a, (-22, -367.2), (22, -367.2), 0, 9)
    b = s.view(325, 385, 355, 165, -35.5, -49.5, 200); s.t(327, 566, 'B  Across the ship at y -344, looking to the bow, 1:200', 10, w='bold'); draw(b, box(-34, -32, 34, -18), '#fafbfc', SOFT, .4, 1); draw(b, box(-34, -48, 34, -36), '#eef0f2', SOFT, .4, 1); draw(b, box(-34, -36, 34, -32), 'w', INK, .5, 2)
    for x0, x1, t in ((-34, -22, .1), (-22, 22, .22), (22, 34, .1)): draw(b, box(x0, -32-t, x1, -32), INK, 'none', .1, 5); draw(b, box(x0, -36, x1, -36+t), INK, 'none', .1, 5)
    for i in range(-6, 7):
        if abs(5*i) > 22: line(b, [(5*i, -36), (5*i, -32)], BLUE, .8, 4)
    for i in range(-8, 9): line(b, [(2.5*i, -36), (2.5*i, -32)], RED, .9, 4)
    for x in (-10.44, -4.32, 4.32, 10.44): draw(b, box(x-1.2, -32, x+1.2, -30.8), INK, INK, .3, 6)
    draw(b, box(-12.4, -30.8, 12.4, -18), '#d9dee3', INK, .6, 5); label(b, 0, -24, 'reactor, lower part, outline only', 2.4, INK, 9, box_=False)
    for i in range(-3, 4): x = 10*i+5 if i < 3 else None; (draw(b, box(x-.25, -48, x+.25, -36), '#59656f', INK, .2, 4) if x is not None and abs(x) < 34 else 0)
    label(b, 0, -42, 'cistern, empty in service; columns CC4 every 10 m', 2.4, INK, 9); label(b, -28, -33.9, 'outside', 1.9, BLUE, 9); label(b, 28, -25, 'hall, floor at -32', 2.1, SOFT, 9, box_=False); dim(b, (34.8, -36), (34.8, -32), 0, 9)
    for x in (-15, 0, 15): b.annotate('', (x, -36.2), (x, -38.6), arrowprops=dict(arrowstyle='-|>', color='#2c7a4b', lw=1.6), zorder=9)
    label(b, 0, -39.4, 'field plates are pulled up as hard as the reactor presses down', 2., '#2c7a4b', 9)
    c = s.view(325, 215, 170, 140, -2.4, -4.7, 40); s.t(327, 366, 'C  Under a foot, 1:40', 10, w='bold'); draw(c, box(-2.4, -.04, 3.2, 0), INK, INK, .4, 5); draw(c, box(-2.4, -3.9, 3.2, -3.86), INK, INK, .4, 5); draw(c, box(-1.2, 0, 1.2, .5), '#59656f', INK, .5, 6)
    for x in (-1.2, 0, 1.2): draw(c, box(x-.025, -3.86, x+.025, -.04), NEW, RED, .5, 5)
    draw(c, box(2.485, -3.86, 2.515, -.04), RED, RED, .4, 5); label(c, 0, .25, 'foot 2.4 x 2.4', 2.4, 'w', 9, box_=False); label(c, .6, -1.9, 'webs 50\nunder each\nfoot', 2.2, RED, 9); label(c, 2.0, -2.6, 'web 30', 2.2, RED, 9); label(c, -1.8, -.35, 'plate 45', 2.2, INK, 9); label(c, -1.8, -3.5, 'plate 45', 2.2, INK, 9); dim(c, (2.9, -3.9), (2.9, 0), 0, 9); draw(c, box(-2.4, -4.2, 3.2, -3.9), '#e9c9a4', ORA, .3, 4); label(c, .4, -4.05, 'lining of the cistern roof, brick 0.3 on anchors: heat not calculated', 2., INK, 9, box_=False)
    s.table(510, 352, [('Mark', 13, 'l'), ('Part of FL7', 60, 'l'), ('Size, S690QL', 84, 'l')], [('', 'Middle, 44 x 44 m', 'plates 45, webs 30 every 2.5 m both ways'), ('', 'Outside', 'plates 25, webs 22 every 5.0 m both ways'), ('', 'Eight feet, circle of 22.6 m', 'cross and ring webs 50, 2.4 x 2.4 m'), ('', 'Bolts of each foot', '16 x M64, class 10.9'), ('', 'Keys against the push of the drives', '8 blocks 300 x 1,000'), ('FB1', 'Stiffeners of the upper plate', 'as on S-144, every 2.5 m'), ('', 'Weight', f'{C.W7:,.0f} t')], 6.8, head='Parts')
    s.table(510, 288, [('Foot', 20, 'r'), ('x', 24, 'r'), ('y', 28, 'r'), ('MN, still', 26, 'r'), ('MN, drives push', 34, 'r')], [(i+1, f'{x:.2f}', f'{y:.2f}', f'{C.Nv:.0f}', f'{q/C.G_:.0f}') for i, ((x, y), q) in enumerate(zip(C.FT, C.lean))], 6.4, head='Feet, heaviest reactor, without factor')
    SB.CH_(24, 200, s, C.MYF); SB.working(s, 225, 200, ['31'], 250)
    s.key([('line', RED, '-', 'Webs 30, middle', .9), ('line', BLUE, '-', 'Webs 22, outside', .7), (INK, INK, None, 'Feet of the reactor'), ('w', ORA, None, 'Holes: shafts, outlets, dump pipes')], 566)
    s.notes(['#What this is', 'The floor that carries the reactor. S-154 had only 25 kPa for it.', '#Weight', 'First estimate of the 3D CAD set. If the reactor gets lighter, the middle can be thinner.', '#Shafts and sleeves', 'A web that meets a hole ends at a frame round it, plate 50.', '#Condition before the reactor runs', 'Coolant and its temperature decided, then this floor checked with its lining against the heat from the cistern.', '#Dump pipes', 'Drawn at the proposed places. The 3D model has them at x ±10, two of them under feet.', '#How far to trust it', 'Plate formula, first check.', '#See', 'S-133 cistern, S-144 generator cells, S-154 floors, M-251 cooling.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); floor(p); p.close(); print(C.bad)
