"""S-150 ends of the spine. The numbers come from struct_ends.py."""
import math, numpy as np, struct_ends as C, struct_ship as W, steel_big as SB
from sheet import *
from shapely.geometry import box, Polygon, Point, LineString
from shapely.ops import unary_union
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; STL = '#a9c6dd'; PL = '#e8eff5'; GRN = '#2c7a4b'; ORA = '#c7761a'
def octa(r): return Polygon([(k*x*r/25, z*r/25) for k, L_ in ((1, [(10.5, 25), (25, 10.5), (25, -10.5), (10.5, -25)]), (-1, [(10.5, -25), (25, -10.5), (25, 10.5), (10.5, 25)])) for x, z in L_])
def along(s, a, e, lo, hi, k):
    """section from above on the level of the main corridor: tube, collar, webs, rings; k +1 when the housing lies aft"""
    y0, y1, (r0, r1) = e['y0'], e['y1'], e['rc']; q = lambda u0, v0, u1, v1: box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))
    for sg in (1, -1):
        draw(a, Polygon([(y0, sg*25), (y1, sg*25), (y1, sg*r1), (y0, sg*r0)]), STL, BLUE, .4, 2)
        for f in np.arange(.08, 1, .08): line(a, [(y1+(y0-y1)*f, sg*25), (y1+(y0-y1)*f, sg*(r1+(r0-r1)*f))], BLUE, .15, 3)
        draw(a, q(y0, sg*24.6, hi if k > 0 else lo, sg*25.2), INK, INK, .3, 5); line(a, [(y1, sg*r1), (y0, sg*r0)], INK, 1.6, 6); rh = 43. if k > 0 else r0; line(a, [(y0, sg*r0), (y0, sg*rh), (lo if k > 0 else hi, sg*rh)], INK, 1.6, 6)
        for y in (y0, y1): line(a, [(y, sg*25), (y, sg*(r0 if y == y0 else r1))], ORA, 2.2, 7)
    draw(a, q(lo, -2.7, hi, 2.7), 'w', SOFT, .5, 4); label(a, (lo+hi)/2, 0, 'main corridor', 2.2, SOFT, 9)
def ends(pdf):
    s = Sheet('S-150', 'Ends of the spine', '250, 400, 300', 'Joint of the spine with the reactor housing, y -190 to -170, and with the tower, y 128 to 152', where=(0, unary_union([box(-43, -190, 43, -170), box(-40, 128, 40, 152)])))
    a = s.view(24, 196, 220, 360, -212., -45., 250); s.t(26, 562, 'A  Aft end from above, cut at deck 23, bow to the right, 1:250', 10, w='bold'); a.set_ylim(-45, 45); draw(a, box(-212, -38, -190.3, 38), '#f8f8f6', 'none', 0, 0); along(s, a, C.END['aft'], -212., -157., 1); draw(a, box(-193.5, 25, -190, 40), '#e8c9a0', ORA, .8, 6); draw(a, box(-193.5, -40, -190, -25), '#e8c9a0', ORA, .8, 6); label(a, -200, 31, 'wall FW1', 2.4, ORA, 9); label(a, -202, 18, 'jump drive hall', 2.8, SOFT, 9); label(a, -180.5, 31, 'web WJ1', 2.6, BLUE, 9); label(a, -163.5, 14, 'cargo bays', 2.4, SOFT, 9); label(a, -163.2, 28, 'spine, plate 55', 2.2, INK, 9); label(a, -203.5, 40.6, 'hull, plate 35', 2.2, INK, 9); dim(a, (-190, -44.2), (-170, -44.2), 0, 9)
    [label(a, y, -20.5, t, 2.2, ORA, 9) for y, t in ((-190, 'ring RP1'), (-170, 'ring RP1'))]
    b = s.view(262, 334, 222, 222, -44.5, -44.5, 400); s.t(264, 562, 'B  Aft joint, cut at y -180, looking to the bow, 1:400', 10, w='bold'); r = 30.2; O = octa(r); I = octa(25.); draw(b, O.difference(I), PL, INK, 1.4, 2); draw(b, I, 'w', INK, 1.6, 3); A_ = [2*math.pi*(i+.5)/16 for i in range(16)]
    for t in A_:
        L = LineString([(0, 0), (60*math.cos(t), 60*math.sin(t))]).intersection(O.difference(I)); line(b, list(L.coords), BLUE, 1.5, 5)
    draw(b, box(-2.7, -1.6, 2.7, 4.4), '#f4f5f6', SOFT, .5, 5); label(b, 0, 8, 'main corridor', 2.2, SOFT, 9); label(b, 0, -14, 'free', 2.4, SOFT, 9); label(b, 0, 33.5, '16 webs WJ1', 2.6, BLUE, 9); dim(b, (-25, -41.5), (25, -41.5), 0, 9)
    c = s.view(500, 360, 180, 196, 118., -43., 300); s.t(500, 562, 'C  Fore end from above, 1:300', 10, w='bold'); c.set_ylim(-43, 43); along(s, c, C.END['fore'], 118., 166., -1); label(c, 140, 31.5, 'web WJ2', 2.4, BLUE, 9); label(c, 124, 14, 'cargo bays', 2.2, SOFT, 9); label(c, 159, 18, 'fabrication\nhall', 2.2, SOFT, 9); dim(c, (128, -42), (152, -42), 0, 9); s.bow(560, 352)
    f = C.RES; s.table(262, 322, [('Mark', 14, 'l'), ('Part', 56, 'l'), ('Size, S690QL', 84, 'l')], [('WJ1', 'Web, 16 at the aft end', '50 mm, 20 m long, stiffener every 0.8 m'), ('RP1', 'Ring plate, 2 at the aft end', '60 mm, from the tube to the collar'), ('-', 'Collar aft, hull to y -302', '35 mm with LS1 in place of 25 mm'), ('FW1', 'Front wall of the jump drive hall', '2 x 60 (25 inside the collar), 3.5 m apart, webs 50 every 3.0 m'), ('WJ2', 'Web, 8 at the fore end', '30 mm, 24 m long'), ('RP2', 'Ring plate, 2 at the fore end', '30 mm'), ('-', 'Collar fore', '25 mm with LS1')], 6.8, head='Parts')
    s.table(500, 340, [('Joint, one drive fails', 74, 'l'), ('Aft', 24, 'r'), ('Fore', 24, 'r')], [('Bending of the ship, GNm', f'{f["aft"]["M"]:.0f}', f'{f["fore"]["M"]:.0f}'), ('Force of one web, MN', f'{f["aft"]["P"]:.0f}', f'{f["fore"]["P"]:.0f}'), ('Force in a ring, MN', f'{f["aft"]["F"]:,.0f}', f'{f["fore"]["F"]:,.0f}')], 6.8, head='Forces'); s.table(500, 296, [('Push across the ship while docking', 74, 'l'), ('MN', 24, 'r')], [(n[:1].upper()+n[1:], f'{v:.0f}') for n, v in C.DOCK.items()], 6.8, head='Most the spine takes, at 80 %')
    SB.CH_(24, 180, s, C.MYE); SB.working(s, 262, 236, ['25'], 210)
    s.key([('#a9c6dd', BLUE, None, 'Webs, new'), ('line', ORA, '-', 'Ring plates, new', 2.), ('line', INK, '-', 'Outer skin and tube, there today', 1.4)], 566)
    s.notes(['#What this is', 'The narrow spine is plugged into a wider collar at each end, like a pipe in a socket.', '#Nothing changes outside', 'Webs and rings stand in space that is empty today.', '#How far to trust it', 'First check by hand with estimated weights. A calculation with small elements has to follow, above all for the corners.', '#See', 'S-146 jump drive hall, S-148 whole ship, S-149 hatches.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); ends(p); p.close(); print(C.bad)
