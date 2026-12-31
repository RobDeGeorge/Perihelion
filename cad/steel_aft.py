"""S-153 steel behind the aft face for the rear engines. The numbers come from struct_aft.py."""
import math, numpy as np, struct_aft as C, steel_big as SB
from sheet import *
from shapely.geometry import Point, Polygon, LineString, box
BLUE, RED, SOFT = SB.BLUE, SB.RED, SB.SOFT; STL = '#a9c6dd'; NEW = '#e6b3a8'; ORA = '#c7761a'
def aft(pdf):
    s = Sheet('S-153', 'Steel behind the aft face', '400, 250', 'Carries the 18 rear engines and their five bells', where=(0, box(-80, -492, 80, -462)))
    a = s.view(24, 270, 450, 272, -90, -54, 400); s.t(26, 555, 'A  Aft face y -468 from behind, port on the left, 1:400', 10, w='bold'); draw(a, C.HULL_, '#f4f5f6', INK, 1.3, 2)
    for g in C.LX+C.LZ: line(a, list(g.coords), RED, .9, 5)
    for n, x, z, r, *_, rf, k, _t, _q in [(*b[:4], *b[4:7], b[7], b[8], b[9], b[10]) for b in C.BELL]:
        draw(a, Point(x, z).buffer(r, quad_segs=32), 'none', BLUE, 1.3, 6); draw(a, Point(x, z).buffer(rf, quad_segs=24), 'none', ORA, .9, 6, ls='--')
        for i in range(12 if k == 6 else 6): t = 2*math.pi*i/(12 if k == 6 else 6); draw(a, Point(x+rf*math.cos(t), z+rf*math.sin(t)).buffer(.45), ORA, INK, .2, 8)
        for i in range(k): t = 2*math.pi*i/k; draw(a, Point(x+(9*math.cos(t) if k == 6 else (4 if i else -4)), z+(9*math.sin(t) if k == 6 else 0)).buffer(.92), 'w', SOFT, .4, 7) if k == 2 else draw(a, Point(x+9*math.cos(t), z+9*math.sin(t)).buffer(.92), 'w', SOFT, .4, 7)
        label(a, x, z+(3.2 if k == 6 else r+2.2), f'{n} bell, r {r:.1f}', 2.3, BLUE, 10)
    [label(a, x, 53.4 if i % 2 else 56., f'{x:+.0f}', 1.8, RED, 9, box_=False) for i, x in enumerate(C.VX) if abs(x) < 42]; [label(a, x, 45.5 if abs(x) < 50 else 41.5, f'{x:+.0f}', 1.8, RED, 9) for x in C.VX if abs(x) > 42]; [label(a, 86, z, f'{z:+.0f}', 1.8, RED, 9, box_=False) for z in C.HZ]; dim(a, (-41, -50), (41, -50), 0, 9)
    b = s.view(488, 330, 143, 212, -496.8, -36, 250); s.t(490, 555, 'B  Cut along the ship at x 36, bow to the right, 1:250', 10, w='bold'); draw(b, box(-468.03, -36, -468, 17), INK, INK, .5, 6); draw(b, box(-468, -36, -468+C.DP, 17), NEW, RED, .4, 3)
    [line(b, [(-468, z), (-468+C.DP, z)], RED, 1., 5) for z in C.HZ if z < 17]; [line(b, [(-468, z), (-468+C.DP, z)], BLUE, 1.2, 6) for z in (-17.9,)]; line(b, [(-468, -17.9), (-490, -17.9)], BLUE, 1.2, 6); label(b, -479, -16.6, 'bell', 2.3, BLUE, 9)
    for z in (-4, 14): line(b, [(-468, z), (-486.5, z)], ORA, .7, 6)
    [line(b, [(-468-3.6*i, -4 if i % 2 else 14), (-468-3.6*(i+1), 14 if i % 2 else -4)], ORA, .4, 6) for i in range(5)]
    for z in (-4, 14): draw(b, Polygon([(-486.5, z-.4), (-489.8, z-.2), (-492.3, z-.92), (-492.3, z+.92), (-489.8, z+.2), (-486.5, z+.4)]), 'w', INK, .4, 7)
    label(b, -478, 5, 'frame of the\nengines', 2.2, ORA, 9); label(b, -489, 16.2, 'engine', 2.1, INK, 9); label(b, -465, -24, 'AW1', 2.4, RED, 9); dim(b, (-468, -34), (-468+C.DP, -34), 0, 9); dim(b, (-492.3, -30), (-468, -30), 0, 9)
    s.table(490, 312, [('Mark', 14, 'l'), ('Part', 52, 'l'), ('Size, S690QL', 64, 'l')], [('AW1', f'{len(C.VX)} webs up and down, {len(C.HZ)} across', f'{C.DP*1e3:,.0f} x {C.TW:.0f}, inner flange {C.FB:.0f} x {C.FT:.0f}'), ('', 'Stiffeners on AW1, every 1.0 m', '200 x 14'), ('AR1', 'Drums on the lines of the bells and frames', f'{C.DP*1e3:,.0f} x 14'), ('', 'Aft face, there today', '25')], 6.8, head='Parts'); SB.CH_(24, 250, s, C.MYA); SB.working(s, 235, 250, ['28'], 285)
    s.key([('line', RED, '-', 'Webs AW1', .9), ('line', BLUE, '-', 'Bell, drum AR1', 1.3), ('line', ORA, '--', 'Feet of the engine frame', .9), ('w', SOFT, None, 'Engine')], 566)
    s.notes(['#What this is', 'The steel that carries the rear engines and their bells.', '#Numbers in red', 'Places of the webs, x and z in metres.', '#Status', 'New. Not in the 3D model yet. The engines and bells come from the 3D CAD set, state e489a8a.', '#How far to trust it', 'Grid of beams, first check. The small bells may still change.', '#See', 'S-150 hull ahead of this, S-148 the ship as one beam.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); aft(p); p.close(); print(C.bad)
