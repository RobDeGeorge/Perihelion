"""S-157 walls of the big halls. The numbers come from struct_hw.py."""
import struct_hw as C, steel_big as SB
from sheet import *
from shapely.geometry import box
BLUE, RED, SOFT, ORA = SB.BLUE, SB.RED, SB.SOFT, '#c7761a'; H = SB.W._H
def rects(q):
    r = []
    for k in ((1, -1) if q['k'] > 1 else (1,)):
        lo, hi = sorted((q['at'], q['at']+q['sd']*q['d']))
        if q['ax'] == 'x': X = sorted((k*lo, k*hi)); r.append((X[0], q['a0'], X[1], q['a1']))
        else: X = sorted((k*q['a0'], k*q['a1'])); r.append((X[0], lo, X[1], hi))
    return r
def walls(pdf):
    s = Sheet('S-157', 'Walls of the big halls', '800, 40', 'All steel stands behind the walls, no rib in a hall', where=(14, unary_union([box(*r) for q in C.OUT for r in rects(q)])))
    T = lambda r: box(r[1], -r[2], r[3], -r[0])          # bow to the right, port up
    def plan(a, z, halls, lo, hi):
        for x0, x1, y0, y1, nm in halls: draw(a, T((x0, y0, x1, y1)), 'w', INK, .4, 3); label(a, (y0+y1)/2, -(x0+x1)/2, nm, 2., INK, 9, box_=False)
        for q in C.OUT:
            if not q['z0'] <= z <= q['z1']: continue
            for i, r in enumerate(rects(q)):
                if r[3] < lo or r[1] > hi: continue
                draw(a, T(r), RED, RED, .3, 5)
                if i == 0: cx, cy = (r[1]+r[3])/2, -(r[0]+r[2])/2; ho = q['ax'] == 'x'; label(a, cx+(0 if ho else 3.6*q['sd']), cy-(2.9*q['sd'] if ho else (7 if q['m'] == 'GW3' else 0)), q['m'], 1.8, RED, 9, box_=True)
    g, h, f, e, x, p, o, l = H.GARDEN, H.HOLD, H.FAB, H.ENGINE, H.HEAT, H.PROP, H.OXY, H.PLANT; P2 = lambda q, y, n: [(k*q['x0'] if k > 0 else -q['x1'], q['x1'] if k > 0 else -q['x0'], *y, n) for k in (1, -1)]
    a = s.view(24, 330, 272, 222, -430, -88, 800); s.t(26, 566, 'A  Aft, at z +14, bow to the right, 1:800', 10, w='bold'); plan(a, 14, P2(e, (e['y0'], e['y1']), 'engine hall')+P2(x, x['aft'], 'heat\nexch.')+P2(x, x['fore'], 'heat exchangers')+[(-34, 34, -384, -304, 'reactor hall\nwalls: S-132')]+[(-o['hx'], o['hx'], o['y0'], o['y1'], 'upper\noxygen')]+P2(dict(x0=42, x1=80.5), (-300, -213), 'hydrogen hall'), -430, -210)
    b = s.view(316, 330, 70, 222, -430, -88, 800); s.t(316, 566, 'B  Engine plant, at z +44', 10, w='bold'); plan(b, 44, [(-l['hx'], l['hx'], l['y0'], l['y1'], 'upper plant,\nlower plant\nalike')], -430, -380)
    c = s.view(400, 400, 282, 152, 146, -61, 800); s.t(402, 566, 'C  Fore, at z +14, 1:800', 10, w='bold'); plan(c, 14, [(-g['hx'], g['hx'], g['y0'], g['y1'], 'garden'), (-h['hx'], h['hx'], h['y0'], h['y1'], 'main cargo hold'), (-f['hx'], f['hx'], f['y0'], f['y1'], 'fabrication')], 146, 372)
    d = s.view(290, 215, 190, 100, -.4, -.5, 40); s.t(290, 320, 'D  A wall cut level, hall below, 1:40', 10, w='bold'); D = 2.4; dw = (3.95, 5.8)
    for z0, z1 in ((0, .014), (D-.014, D)): draw(d, box(0, z0, 7.2, z1).difference(box(dw[0], -1, dw[1], 4)), INK, INK, .5, 5)
    for q in (.3, 3.3, 6.3): draw(d, box(q-.008, .014, q+.008, D-.014), RED, RED, .5, 5)
    [draw(d, box(.3+.6*i-.006, z0, .3+.6*i+.006, z1), BLUE, BLUE, .4, 5) for i in range(12) if i % 5 and not dw[0] < .3+.6*i < dw[1] for z0, z1 in ((.014, .2), (D-.2, D-.014))]
    for q in dw: draw(d, box(q-.0125, 0, q+.0125, D), ORA, ORA, .6, 6)
    label(d, 4.87, 1.2, 'door, tunnel\nwith walls 25', 2.1, ORA, 9); label(d, 1.8, 1.2, 'webs every 3.0 m\nboth ways', 2.1, RED, 9); label(d, 1.8, -.25, 'face in the hall: flat', 2.1, INK, 9); dim(d, (6.75, 0), (6.75, D), 0, 9); dim(d, (.3, 2.62), (3.3, 2.62), 0, 9)
    s.table(498, 385, [('Mark', 13, 'l'), ('Wall', 70, 'l'), ('Size, m', 20, 'r'), ('Deep', 12, 'r'), ('Free', 12, 'r'), ('Plates', 13, 'r'), ('Webs', 12, 'r'), ('No.', 8, 'r'), ('Use', 11, 'r'), ('t', 13, 'r')], [(q['m'], q['n'], f'{q["a1"]-q["a0"]:.0f} x {q["z1"]-q["z0"]:.0f}', f'{q["d"]:.1f}', f'{q["free"]:.1f}', f'{q["t"]:.0f}', f'{q["tw"]:.0f}', q['k'], f'{max(q["u"], q["v"])*100:.0f}%', f'{q["W"]:,.0f}') for q in C.OUT], 6.6, head='Walls, S690QL. Free: space behind the wall, set A')
    SB.CH_(488, 240, s, [c for c in SB.W.CHECKS if c[0].split()[0] in ('Frame', 'Webs', 'Refuge') and ('opening' in c[0] or 'Refuge' in c[0]) or c[0].startswith('Bracket HB1')])
    SB.working(s, 24, 200, ['32'], 250)
    s.key([(RED, 'none', None, 'Wall: two plates with webs'), ('w', INK, None, 'Halls'), ('w', ORA, None, 'Door through a wall')], 566)
    s.notes(['#What this is', 'The walls that hold the cabin air when one hall is empty. They replace the uprights HW on S-155.', '#Look', 'Halls keep their size and flat walls. Doors get deeper: 0.8 to 3.9 m, like a short passage.', '#Doors', 'Set A places them between two webs, counted from the corner of the hall every 3.0 m.', '#How far to trust it', 'Plate formula, one load: air on one side. Edges as hinges.', '#See', 'S-132 double wall, S-143, S-147, S-155 roofs, A_hall_walls.csv.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); walls(p); p.close(); print(C.bad)
