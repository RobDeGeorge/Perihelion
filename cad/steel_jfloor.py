"""S-146 floor and roof of the jump drive hall. The numbers come from struct_jfloor.py; steel.py draws the sheets."""
import struct_jfloor as W, steel_big as SB, halls as H
from sheet import *
from shapely.geometry import box
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; STL = '#a9c6dd'; ORA = '#c7761a'; J = H.JUMP; hx, y0, y1, z0, z1 = (J[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1')); T = lambda x, y: (y, -x)
WX = [k*x for x in W.RX if x >= 0 for k in ((1, -1) if x else (1,))]+[k*x for x in (3., 6., 12., 15., 21., 24., 30., 35.5) for k in (1, -1)]      # webs along the ship: under the rails and between them, 3.0 m apart
WY = [y0+4.*i for i in range(1, 18)]
def foot(k): return (k*W.XS-W.FX/2, W.YR-W.FY/2, k*W.XS+W.FX/2, W.YR+W.FY/2)
def jfloor(pdf):
    s = Sheet('S-146', 'Floor and roof of the jump drive hall', '300, 500', 'Floor -36 to -39.8, roof +40 to +43.8, y -262 to -190', where=(-36, box(-hx, y0, hx, y1)))
    q = lambda a, b, c, d: Polygon([T(a, b), T(c, b), T(c, d), T(a, d)]); a = s.view(24, 268, 304, 272, y0-3., -hx-3., 300); s.t(26, 555, 'A  Webs between the plates, plan of floor and roof, bow to the right, 1:300', 10, w='bold'); draw(a, q(-hx, y0, hx, y1), '#f6f7f8', INK, .8, 1)
    for x in WX: line(a, [T(x, y0), T(x, y1)], BLUE, .35, 3)
    for y in WY: line(a, [T(-hx, y), T(hx, y)], BLUE, .35, 3)
    for k in (1, -1):
        f = foot(k); lo, hi = [min(WX, key=lambda x: abs(x-v)) for v in (f[0]-2., f[2]+2.)]; ya, yb = [min(WY, key=lambda y: abs(y-v)) for v in (f[1]-2.5, f[3]+2.5)]; draw(a, q(lo, ya, hi, yb), '#dfeaf3', BLUE, .9, 2); draw(a, q(*f), 'none', RED, .9, 7); label(a, *T(k*W.XS, W.YR), 'Foot of SD1, 119 MN', 2.4, RED, 9); label(a, *T(k*(W.XS+9.4), W.YR+9.4), 'webs 25', 2.1, BLUE, 9)
    for x in W.RX: line(a, [T(x, -254), T(x, -198)], ORA, 1.1, 6); label(a, *T(x, -256.2), f'{x:+g}' if x else '0', 2., ORA, 9)
    label(a, *T(1.5, -205.), 'JR1, rails under the roof', 2.1, ORA, 9); line(a, [T(-hx, W.YB), T(hx, W.YB)], BR, .7, 5, ls='--'); label(a, *T(-36.6, W.YB+9.5), 'roof 2.9 m deep, plates 40', 2.1, BR, 9)
    dim(a, T(hx, y0), T(hx, y1), -4.4, 9); dim(a, T(-hx, y0+1.4), T(hx, y0+1.4), 0, 9); s.bar(40, 256, 300); s.bow(200, 256)
    b = s.view(350, 322, 290, 226, y0-20., -54.5, 500); s.t(352, 555, 'B  Along the ship at x 18, bow to the right, 1:500', 10, w='bold')
    tp = [(-262, 72.), (-255, 71.), (-245, 68.), (-235, 55.7), (-226, 50.), (-218, 47.5), (-213, 45.9), (-210, 45.), (-205, 43.6), (-190, 43.6)]; bt = [(-262, -53.4), (-245, -51.1), (-235, -48.1), (-226, -45.4), (-218, -43.), (-210, -43.6), (-190, -43.6)]
    tp = [p for p in tp if p[1] < 57]; line(b, tp, INK, .6, 4); line(b, bt, INK, .6, 4); label(b, -230.5, 55.4, 'hull', 2.3, INK, 9); label(b, -243, -49.2, 'hull', 2.3, INK, 9)
    draw(b, box(y0, z0, y1, z1), '#f8f8f6', INK, .3, 1); draw(b, box(y0, z0-W.DEP, y1, z0), STL, BLUE, .4, 3); draw(b, box(y0, z1, W.YB, z1+W.DEP), STL, BLUE, .4, 3); draw(b, box(W.YB, z1, y1, z1+W.DB_), '#8fb3d0', BLUE, .4, 3)
    for y in WY: line(b, [(y, z0-W.DEP), (y, z0)], BLUE, .3, 4); line(b, [(y, z1), (y, z1+(W.DEP if y < W.YB else W.DB_))], BLUE, .3, 4)
    draw(b, box(W.YR-4.2, z0, W.YR+4.2, -26.), '#d5dde4', RED, .4, 5); label(b, W.YR, -31., 'SD1', 2.4, RED, 9); draw(b, box(-254, z1-.45, -198, z1+.45), ORA, ORA, .2, 5); label(b, -245, 37., 'JR1', 2.4, ORA, 9); label(b, -206, -33.4, 'FL3', 2.4, BLUE, 9); label(b, -199, 36.2, 'RF3', 2.4, BLUE, 9)
    dim(b, (y0-4.5, z0), (y0-4.5, z1), 0, 9); dim(b, (y0-4.5, z0-W.DEP), (y0-4.5, z0), 0, 9); dim(b, (y1+3., z1), (y1+3., z1+W.DB_), 0, 9); s.bar(560, 330, 500)
    y = s.table(350, 306, [('Mark', 13, 'l'), ('Part', 62, 'l'), ('Size, mm', 90, 'l'), ('Steel', 18, 'l')], [('FL3', 'Floor, two plates', f'{W.TF:.0f} each, 3,800 apart, ribs every 800', 'S690QL'), ('-', 'Its webs, every 4.0 m and 3.0 m', f'{W.TW:.0f}; {W.TWF:.0f} under the feet and one bay round', 'S690QL'), ('RF3', 'Roof, two plates', f'{W.TR:.0f} each, 3,800 apart; {W.TRB:.0f} and 2,900 from y {W.YB:.0f} on', 'S690QL'), ('-', 'Its webs, one over each rail', f'{W.TW:.0f}, every 4.0 m and 3.0 m', 'S690QL'), ('JR1', 'Nine rail beams, y -254 to -198', '900 deep, webs 2 x 20, flanges 400 x 50 and 600 x 50', 'S690QL')], 6.6, head='Parts')
    SB.CH_(24, 222, s, W.MYF); SB.working(s, 350, y-10, ['21'], 190)
    s.notes(['#What this is', 'The coils of the jump drive weigh 16,000 t and stand on two feet. This floor spreads them out. The roof holds the air in and carries the rails for changing coil segments.', '#Why nothing stands below', 'The field plates in the floor make the weight and are pulled up as hard as the coils push down. They must cover the whole floor evenly.', '#Holes', 'Two water risers of set P at x ±33.5, y -192.2 through the floor and one helium pipe of set M at x -31.5, y -261.2 through the roof, and a relief DN50 of the spare helium at x -32.4, y -260.6 through floor and roof, holes 100; when all helium leaves at once it pushes down with up to 115 kN for a few seconds, which goes into the webs of the roof through a collar. Two pipes DN125 of set M through the front wall at x -36.3 and -35.9, z 38.2. Collar of 60 x 25 in both plates.', '#Not covered', 'Corners to the walls, shocks from docking or a jump, one field plate that fails.']); s.save(pdf)
if __name__ == '__main__':
    import sys, matplotlib, steel_jump; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); steel_jump.jump(p); jfloor(p); p.close(); print([c for c in W.CHECKS if c[2] > c[3]])
