"""S-166 holders of the safety lines of sets P and F. The numbers come from steel_lines.py (schedules/S_line_holders_sum.csv and S_line_holders.csv)."""
import csv, os
import steel_big as SB
from sheet import *
from shapely.geometry import box, Point
BLUE, RED, ORA = SB.BLUE, SB.RED, '#c7761a'; HERE = os.path.dirname(os.path.abspath(__file__))
def holders(pdf):
    s = Sheet('S-166', 'Holders of the safety lines', '20', 'What carries fire water, breathing air, oxygen, hydrogen and relief lines')
    sm = list(csv.reader(open(f'{HERE}/schedules/S_line_holders_sum.csv', encoding='utf-8'))); ln = list(csv.reader(open(f'{HERE}/schedules/S_line_holders.csv', encoding='utf-8')))[1:]
    def pipe(a, x, z, d=.17): draw(a, Point(x, z).buffer(d/2), 'w', BLUE, .5, 7); draw(a, Point(x, z).buffer(d/2+.012).difference(Point(x, z).buffer(d/2)), ORA, ORA, .3, 7)
    def beam(a, x0, x1, z): draw(a, box(x0, z, x1, z+.02), INK, INK, .4, 5); draw(a, box((x0+x1)/2-.006, z+.02, (x0+x1)/2+.006, z+.3), INK, INK, .4, 5)
    V = [(24, 'H1  Steel within 0.5 m: clamp on a bracket', .45), (164, 'H2  Steel 0.5 to 2 m away: two stiff struts', 1.6), (304, 'H3  Steel 2 to 4 m away: frame with a brace', 3.2)]
    for x, t, L in V:
        a = s.view(x, 330, 130, 222, -1.2, -3.9, 20); s.t(x+2, 566, t+', 1:20', 9, w='bold'); beam(a, -1.1, 1.1, 0); z = -L-.085; pipe(a, 0, z)
        if L < 1: draw(a, box(-.12, z-.11, .12, 0).difference(box(-.10, z-.09, .10, -.012)), RED, RED, .4, 6); label(a, .55, z, 'bracket of plate 10,\nclamp with a liner', 2., RED, 8)
        else:
            for k in (-1, 1): draw(a, box(k*.30-.03, z-.16, k*.30+.03, 0), RED, RED, .4, 6)
            draw(a, box(-.36, z-.16, .36, z-.10), RED, RED, .4, 6); label(a, .78, z/2, 'tube, sized\nfor push\nand pull', 2., RED, 8)
            if L > 2: line(a, [(-.30, z-.10), (-1.0, 0)], RED, .5, 6); line(a, [(.30, 0), (-.30, z-.10)], RED, .35, 6); label(a, .85, z/2-.9, 'brace, also\nalong the pipe\nevery third', 2., RED, 8)
        dim(a, (-.95, 0), (-.95, z), 0, 8)
    a = s.view(444, 330, 130, 222, -3.3, -9.5, 50); s.t(446, 566, 'OWN  No steel within 4 m: a beam of its own, 1:50', 9, w='bold')
    for k in (-3., 3.): draw(a, box(k-.15, -9, k+.15, 0), INK, INK, .4, 5)
    draw(a, box(-3, -4.2, 3, -3.9), RED, RED, .4, 6); pipe(a, 0, -3.6, .45); label(a, 0, -5.2, 'beam between the nearest two\nframes, walls or columns,\nsized by set S line by line', 2., RED, 8); dim(a, (-3, -1.5), (3, -1.5), 0, 8, txt='up to 12 m')
    f = lambda v: f'{float(v):,.0f}'
    s.table(24, 300, [('Holder', 13, 'l'), ('Steel within, m', 24, 'l'), *[(c.capitalize(), 21, 'r') for c in sm[0][2:8]], ('All, m', 16, 'r'), ('Holders', 16, 'r'), ('Largest load, kN', 26, 'r'), ('Tube, mm', 22, 'r'), ('Count of set P, m', 28, 'r')], [(r[0], r[1], *[f(v) for v in r[2:10]], r[10], r[11], f(r[12])) for r in sm[1:]], 8.5, head='Metres of safety line by the holder they need. Load: weight of the full pipe on one span at 1.5 g, any direction')
    own = sorted((r for r in ln if float(r[9]) > 8), key=lambda r: -float(r[9]))[:22]
    s.table(330, 300, [('Set', 7, 'l'), ('Line', 78, 'l'), ('Net', 30, 'l'), ('mm', 9, 'r'), ('kg/m', 11, 'r'), ('m with no steel', 22, 'r'), ('Worst place x, y, z', 34, 'r')], [(r[0], r[1][:52], r[2], r[3], f(r[4]), f'{float(r[9]):.0f}', f'{float(r[10]):.0f}, {float(r[11]):.0f}, {float(r[12]):.0f}') for r in own], 7.2, head='Lines with the most metres further than 4 m from all steel. All of them: S_line_holders.csv')
    s.key([(INK, INK, None, 'Steel of the ship'), (RED, RED, None, 'Holder'), ('w', BLUE, None, 'Pipe'), (ORA, ORA, None, 'Liner: no steel of the pipe on steel of the holder')], 566)
    s.notes(['#What this is', 'Every safety line of sets P and F measured against the steel that can carry it: deck beams, hull frames, hull plate, steel and walls of the halls.', '#Rule', 'No holder hangs on a rod. The ship pushes, turns and coasts without weight, so every holder takes push and pull, and every third one holds the pipe along its length.', '#Spacing', '2.0 m up to DN 32, 3.0 m to DN 100, 4.5 m to DN 250, 6.0 m above.', '#Cold lines', 'Liquid hydrogen and oxygen sit on blocks that do not carry heat, inside the vacuum jacket. Their holders let the pipe shrink 3 mm a metre.', '#How far to trust it', 'First sizes by type, not holder by holder. Places come with the next round of P and F. Hall steel that is only in a list is counted by its wall, floor and roof.', '#See', 'S-164, S-165 pipe steel of the halls, P_no_steel.csv.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); holders(p); p.close()
