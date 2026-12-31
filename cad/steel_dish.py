"""S-152 feet of the three big dishes. The numbers come from struct_dish.py."""
import math, numpy as np, struct_dish as C, steel_big as SB
from sheet import *
from shapely.geometry import Point, Polygon, LineString, box
BLUE, RED, SOFT = SB.BLUE, SB.RED, SB.SOFT; STL = '#a9c6dd'; NEW = '#e6b3a8'
def feet(pdf):
    s = Sheet('S-152', 'Feet of the big dishes', '50, 20', 'Dishes 1 and 2 on the tower, dish 3 under the jump hall', where=(68, unary_union([Point(-27.5, 176).buffer(5), Point(38.5, 176).buffer(5), Point(0, -208).buffer(5)])))
    for k, (n, D) in enumerate(C.DISH.items()):
        x, y = D['x'], D['y']; a = s.view(24+k*200, 385, 180, 160, x-4.5, y-4., 50); s.t(26+k*200, 555, f'{"AB"[k]}  Dish {n}: roof {D["z"]:+.0f} from above, bow up, 1:50', 10, w='bold'); V = box(x-4.5, y-4., x+4.5, y+4.); P = Polygon(D['P'])
        draw(a, P.intersection(V), '#f4f5f6', INK, 1.3, 3); t = math.radians(D['ang']); u, v = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); o = np.array([x, y]); m = int((D['r']+.45)/.8)
        for i in range(-m, m+1):
            for p, q in ((u, v), (v, u)): g = LineString([o+q*i*.8-p*9, o+q*i*.8+p*9]).intersection(P); g = g if g.geom_type == 'LineString' else min(g.geoms, key=lambda e: e.distance(Point(o))); g = g.intersection(V); g.is_empty or draw(a, g.buffer(.15, cap_style=2), NEW, RED, .3, 5)
        draw(a, Point(o).buffer(D['r']).difference(Point(o).buffer(D['r']-.03)), INK, INK, .8, 8); line(a, [(x-.4, y), (x+.4, y)], INK, .3, 9); line(a, [(x, y-.4), (x, y+.4)], INK, .3, 9)
        label(a, x+.1, y+D['r']+.55, f'mast tube {2*D["r"]*1e3:,.0f} outside, plate 25', 2.1, INK, 10); q = P.intersection(V).representative_point(); label(a, x+(1.9 if n == 1 else -2.9), y+(-3.2 if n == 1 else 3.3), f'{D["room"]} {D["use"]}\nbelow', 2.1, SOFT, 10); label(a, *(o+u*(2.3 if n == 1 else -3.2)-v*.8), 'DF1', 2.3, RED, 10)
        if n == 1:
            w = np.array([-1, -1])/math.sqrt(2)*1.59; e = np.array([1, -1])/math.sqrt(2); line(a, [o+w-e*3.4, o+w+e*3.4], INK, 1.0, 7); label(a, x-3.1, y-2.0, 'edge of\nthe roof', 2.1, INK, 10); dim(a, tuple(o), tuple(o+w), 0, 11)
    H = C.FT['d']/1e3; b = s.view(430, 415, 190, 130, -4.75/2.5, -1.3, 20); s.t(430, 555, 'C  Mast meets the roof, cut, 1:20', 10, w='bold'); draw(b, box(-1.85, -.025, 1.85, 0), INK, INK, .3, 6); draw(b, box(-1.45, 0, -1.425, 1.35), STL, INK, .4, 5); draw(b, box(-1.45, -.025-H-.03, -1.425, -.025), STL, INK, .4, 5)
    for q in (-.65, .15, .95): draw(b, box(q-.0125, -.025-H, q+.0125, -.025), NEW, RED, .4, 5); draw(b, box(q-.15, -.055-H, q+.15, -.025-H), NEW, RED, .4, 5)
    draw(b, box(-1.85, -.42, 1.85, -.40), '#edf2f6', RED, .3, 3); line(b, [(-1.85, -.6), (1.85, -.6)], SOFT, .8, 6, ls='--'); label(b, .9, -.72, 'ceiling of the room, 0.60 m', 2.2, SOFT, 9); label(b, -.75, .9, 'mast tube, plate 25', 2.3, INK, 9); label(b, .6, .14, 'roof plate 25', 2.3, INK, 9); label(b, -.95, -.3, 'ring', 2.3, BLUE, 9); label(b, .55, -.25, 'DF1', 2.4, RED, 9); label(b, -.75, .45, 'full weld, from\nboth sides', 2.1, SOFT, 9); dim(b, (.15, -.95), (.95, -.95), 0, 9); dim(b, (1.45, -.055-H), (1.45, 0), 0, 9)
    c = s.view(24, 190, 210, 130, -5.25, -45.7, 50); s.t(26, 330, 'D  Dish 3, cut across the ship at y -208, 1:50', 10, w='bold'); draw(c, box(-5.2, -39.8, 5.2, -39.76), INK, INK, .4, 6); draw(c, box(-5.2, -43.025, 5.2, -43.), INK, INK, .4, 6); [draw(c, box(q-.008, -39.76, q+.008, -40+.1), INK, INK, .3, 5) for q in (-3, 0, 3)]
    for q in (1, -1): draw(c, Polygon([(q*C.R3, -43), (q*3, -43), (q*3, -39.8), (q*C.R3, -39.8)]), NEW, RED, .5, 5); draw(c, box(*sorted((q*C.R3, q*(C.R3-.04)))[:1], -45.7, max(q*C.R3, q*(C.R3-.04)), -39.8), STL, INK, .4, 6)
    label(c, 2.25, -41.4, 'DW1', 2.4, RED, 9); label(c, 0, -41.4, 'tube 2,988\nplate 40', 2.3, INK, 9); label(c, 4.1, -40.15, 'lower plate of FL3, 40', 2.0, INK, 9); label(c, 4.2, -43.5, 'outer skin 25', 2.1, INK, 9); label(c, 0, -44.9, 'mast of dish 3,\n25 m down', 2.2, INK, 9); dim(c, (-3.6, -43), (-3.6, -39.8), 0, 9)
    e = s.view(250, 190, 130, 130, -3.25, -211.25, 50); s.t(252, 330, 'E  The same from above, 1:50', 10, w='bold')
    for q in (box(-3, -208.01, 3, -207.99), box(-.01, -211, .01, -205)): draw(e, q.difference(Point(0, -208).buffer(C.R3)).buffer(.03), NEW, RED, .5, 5)
    draw(e, Point(0, -208).buffer(C.R3).difference(Point(0, -208).buffer(C.R3-.04)), INK, INK, .6, 6); dim(e, (-3, -210.6), (3, -210.6), 0, 9); label(e, 2.2, -207.6, 'DW1', 2.4, RED, 9)
    s.table(430, 398, [('Mark', 14, 'l'), ('Part', 66, 'l'), ('Size, S690QL', 84, 'l')], [('DF1', 'Beams both ways under dishes 1 and 2, every 0.80 m', f'{C.FT["d"]:.0f} x {C.FT["t"]:.0f} + {C.FT["b"]:.0f} x {C.FT["tf"]:.0f}'), ('', 'Ring under the roof', f'{C.FT["d"]:.0f} x 25'), ('DW1', 'Cross of four webs over dish 3', '3,200 x 20, 1.5 m long')], 6.8, head='Parts'); SB.CH_(430, 345, s, C.MYD); SB.working(s, 24, 172, ['27'], 300)
    s.key([(NEW, RED, None, 'New steel'), (STL, BLUE, None, 'Mast and ring'), ('#f4f5f6', INK, None, 'Room below')], 566)
    s.notes(['#What this is', 'The steel under the three big dishes.', '#To change', '3D CAD: masts 1 and 2 end on the roof, no outer flange. Fire: a sprinkler pipe over the medbay runs at +55.68 between the beams and needs holes or a new way. Architecture: rubber mounts for the ceiling of the medbay.', '#How far to trust it', 'Beams calculated as a grid, walls as springs. First check.', '#See', 'S-146 floor of the jump hall, T sheets for the dishes.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); feet(p); p.close(); print(C.bad)
