"""S-151 wall across the shield tank. The numbers come from struct_wall.py."""
import numpy as np, struct_wall as C, struct_big as W, steel_big as SB
from sheet import *
from mech_draw import wrap_text
from shapely.geometry import Point, Polygon, box
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; STL = '#a9c6dd'; WET = SB.WET; ORA = '#c7761a'; NEW = '#e6b3a8'
def wall(pdf):
    HX, Y0, Y1, F, Z1, X = C.HX, C.Y0, C.Y1, C.F, C.C, C.X; s = Sheet('S-151', 'Wall across the shield tank', '250, 100, 10', f'Bow face at y {C.YW:.2f}, from the floor at +36 to the roof at +56', where=(36, box(-HX, C.YW-3, HX, C.YW+3)))
    a = s.view(24, 455, 478, 92, -59.5, 33.5, 250); s.t(26, 555, 'A  From the stern, port on the left, 1:250', 10, w='bold'); draw(a, box(-HX, F, HX, Z1), STL, INK, .6, 2); [draw(a, box(-HX-.6, z, HX+.6, z+.4), '#39454f', INK, .1, 7) for z in (F-.4, Z1)]
    for i in range(int(2*HX)+1):
        x = -HX+i*C.SP
        x = {13.: 12.65, 20.: 20.35}.get(round(x, 2), x)
        if abs(x-X) > C.RO+.4: line(a, [(x, F), (x, Z1)], BLUE, .35, 4)
        else: [line(a, [(x, p), (x, q)], BLUE, .35, 4) for p, q in ((F, C.ZT-C.RO-.3), (C.ZT+C.RO+.3, Z1))]
    for k in (1, -1): x = X+k*(C.RO+.45); draw(a, box(x-.25, F, x+.25, Z1), NEW, RED, .4, 6); z = C.ZT+k*(C.RO+.45); draw(a, box(X-C.RO-.45, z-.25, X+C.RO+.45, z+.25), NEW, RED, .4, 6)
    draw(a, Point(X, C.ZT).buffer(C.RO), 'w', ORA, 1.4, 7); draw(a, unary_union([Point(X, C.ZT-.2).buffer(2.4).intersection(box(X-3, C.ZT-.2, X+3, C.ZT+3)), box(X-2.4, C.G, X+2.4, C.ZT-.2)]), '#f4f5f6', INK, .4, 8); label(a, X, C.ZT, 'Tunnel', 2.1, INK, 9, box_=False); [line(a, [(-HX, F+z), (X-C.RO-.7, F+z)], BLUE, .2, 3) or line(a, [(X+C.RO+.7, F+z), (HX, F+z)], BLUE, .2, 3) for z in (3, 6, 9, 12, 15, 18)]; line(a, [(-HX, C.WL), (HX, C.WL)], '#2f7fb5', .6, 6, ls=(0, (6, 3))); label(a, -48, C.WL-1., f'highest water +{C.WL:.1f}', 2., BLUE, 9); label(a, -20, 46, 'uprights UW1, every 1.0 m', 2.4, BLUE, 9); label(a, X+9, 51, 'UW2 beside the tunnel', 2.2, RED, 9); dim(a, (-HX, F-1.2), (HX, F-1.2), 0, 9); dim(a, (HX+1.1, F), (HX+1.1, Z1), 0, 9)
    [draw(a, box(x-.4, 55.3, x+.4, 55.9), 'w', ORA, .8, 8) for x in (-1.5, -.5, .5)]; label(a, -8.5, 54., '3 openings 0.8 x 0.6 for steam', 2., ORA, 9)
    b = s.view(24, 200, 190, 226, -364.2, 34.6, 100); s.t(26, 437, 'B  Section along the ship at x 4, bow to the right, 1:100', 10, w='bold'); draw(b, box(-364.2, F, -345.2, C.WL), WET, 'none', .1, 1); [draw(b, box(-364.2, z, -345.2, z+.025), INK, INK, .4, 7) for z in (F-.025, Z1)]
    for y, h, n, c in ((-354., .6, 'truss TT2', RED), (-357., .45, 'truss TT1', BLUE), (-363., .45, 'truss TT1', BLUE)): draw(b, box(y-h, F+.03, y+h, Z1), '#edf2f6', c, .4, 3, ls=(0, (5, 3))); label(b, y, F+15.6, n, 2.2, c, 9, rotation=90)
    draw(b, box(C.YW-.02-1.035, F, C.YW-.02, Z1), STL, BLUE, .4, 5); draw(b, box(C.YW-.02, F, C.YW, Z1), INK, INK, .5, 6); [line(b, [(C.YW-1.05, F+z), (C.YW, F+z)], BLUE, .6, 6) for z in (3, 6, 9, 12, 15, 18)]
    Yc = C.DY; g = [(y, C.G+1.+np.sqrt(max(0, C.DR**2-(y-Yc)**2))) for y in np.linspace(Yc-C.DR, -345.2, 40)]; line(b, g, '#2f7fb5', .9, 6); label(b, -348.6, 41, 'glass dome,\nbeyond', 2.2, '#2f7fb5', 9); draw(b, box(-361.3, 37, -358.7, 40), '#f7dcc0', ORA, .6, 6); label(b, -360, 38.5, 'cooler\nRCX-S,\nbeyond', 1.8, INK, 9, box_=False); label(b, -350.2, 53.2, 'water of\nRCL-N', 2.4, BLUE, 9); label(b, -360, 47, 'water of\nRCL-S', 2.4, BLUE, 9); dim(b, (C.YW, 57), (C.DY-C.DR, 57), 0, 9); dim(b, (-357.45+.9, 34.95), (-354.6, 34.95), 0, 9)
    c = s.view(236, 300, 160, 122, -.95, -1.18, 10); s.t(236, 437, 'C  Two uprights from above, stern below, 1:10', 10, w='bold'); draw(c, box(-.95, -.02, .65, 0), INK, INK, .3, 5)
    for x in (-.65, .35): draw(c, box(x-.007, -1.02, x+.007, -.02), '#59656f', INK, .2, 4); draw(c, box(x-.175, -1.055, x+.175, -1.02), '#59656f', INK, .2, 4)
    label(c, -.15, -.09, 'plate 20, bow face smooth', 2.4, INK, 9); label(c, -.15, -.55, 'web 1,000 x 14', 2.4, INK, 9); label(c, -.15, -1.1, 'flange 350 x 35', 2.4, INK, 9); dim(c, (-.65, -.2), (.35, -.2), 0, 9)
    e = s.view(420, 300, 200, 122, -2.0, -1.2, 25); s.t(420, 437, 'D  Way of the tunnel through the wall, from above, bow up, 1:25', 10, w='bold'); R, RO = C.RT, C.RO
    q = lambda x: x-2.6
    draw(e, box(q(2.36), -1.2, q(2.4), 1.7), '#bcd9ea', '#2f7fb5', .4, 4); draw(e, box(q(RO), -.02, q(4.9), 0), INK, INK, .3, 5); draw(e, box(q(RO+.4), -1.02, q(RO+.43), -.02), NEW, RED, .4, 4); draw(e, box(q(RO+.165), -1.07, q(RO+.665), -1.02), NEW, RED, .4, 4)
    P = [(q(2.40), .62), (q(2.52), .62), (q(2.52), .55)]+[(q(2.52+(.09 if i % 2 else 0)), .55-.06*i) for i in range(9)]+[(q(2.52), .0), (q(RO), 0.)]; line(e, P, ORA, 1.6, 7); label(e, q(3.5), .5, 'bellows ring, 1.4404,\ntwo walls, gap with leak sensor', 2.3, ORA, 9); label(e, q(1.2), .2, 'inside the\ntunnel', 2.4, SOFT, 9, box_=False); label(e, q(2.05), 1.35, 'steel tube', 2.2, '#2f7fb5', 9); label(e, q(4.2), -.6, 'UW2', 2.4, RED, 9); label(e, q(4.3), .1, 'plate 20', 2.2, INK, 9)
    y = s.table(236, 282, [('Mark', 14, 'l'), ('Part', 64, 'l'), ('Size, S690QL', 82, 'l')], [('PW1', 'Plate, bow face smooth and painted', '20 mm'), ('UW1', '115 uprights on the stern side, every 1.0 m', '1,000 x 14 + 350 x 35'), ('UW2', 'Uprights and beams round the tunnel', '1,000 x 50 + 650 x 70'), ('', 'Holders of the free flanges, every 3.0 m', 'plate 14'), ('', 'Strip along floor and roof', '300 x 80'), ('BR1', 'Bellows ring round the tunnel', '1.4404, two walls'), ('PD', 'Pressure doors in the tunnel', 'one on each side, set A')], 6.8, head='Parts')
    SB.CH_(416, 282, s, C.MYW); SB.working(s, 24, 178, ['26'], 235)
    s.t(416, 178, 'Rules for this wall', 10, w='bold'); wrap_text(s, 416, 166, ['Only the opening DN200 at z 50.6 and three openings for steam over the water join the two halves, nothing deeper. Each half has its own fill, drain, overflow, air pipe, steam outlet and level sensors.', 'The reactor starts only with both halves full and both doors in the tunnel free to shut.', 'A painting goes on the bow face, lit from below. Its paint must bear 30 °C water, for repair the half is drained with the reactor off.', 'Weld and paint the wall before the trusses at y -354 and -357 close the gaps.'], 200, 7.6)
    s.key([(STL, BLUE, None, 'Wall, uprights UW1'), (NEW, RED, None, 'Frame round the tunnel'), ('line', ORA, '-', 'Bellows ring', 1.6), ('none', SOFT, None, 'Trusses, there today')], 566)
    s.notes(['#What this is', 'A steel wall that splits the shield tank, so one torn floor cannot take the water of both cooling groups.', '#Status', 'Decided by the Captain on 31 December 2026. 3D: tank_wall.step.', '#How far to trust it', 'First check by hand.', '#See', 'M-251 reactor cooling, S-132 tank and trusses.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); wall(p); p.close(); print(C.bad)
