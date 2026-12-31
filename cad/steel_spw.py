"""S-159 core of the spine, end walls of spine bays and sensor bays. The numbers come from struct_spw.py."""
import struct_spw as C, steel_big as SB
from sheet import *
from shapely.geometry import box, Polygon
BLUE, RED, SOFT, ORA = SB.BLUE, SB.RED, SB.SOFT, '#c7761a'; H = SB.W._H; s_, n_ = H.SPINE, H.SENSOR
def core(pdf):
    X0, X1 = s_['x0'], s_['x1']; bays = [box(min(k*X0, k*X1), s_['y0'], max(k*X0, k*X1), s_['y1']) for k in (1, -1)]; sen = [Polygon([(k*n_['xi'][0], n_['y0']), (k*n_['xo'][0], n_['y0']), (k*n_['xo'][1], n_['y1']), (k*n_['xi'][1], n_['y1'])]) for k in (1, -1)]
    s = Sheet('S-159', 'Core of the spine and end walls', '125, 50, 900, 100', 'Walls between the cargo bays of the spine; ends of spine bays and sensor bays', where=(0, unary_union(bays+sen)))
    a = s.view(24, 330, 420, 226, -26.2, -14.1, 125); s.t(26, 566, 'A  Across the spine, looking to the bow, 1:125', 10, w='bold')
    r, c = 25., 10.5; oc = Polygon([(c, r), (r, c), (r, -c), (c, -r), (-c, -r), (-r, -c), (-r, c), (-c, r)]).intersection(box(-26, -14, 26, 14)); draw(a, oc, 'none', SOFT, 1., 2)
    for k in (1, -1):
        draw(a, box(min(k*X0, k*X1), -12, max(k*X0, k*X1), 12), 'w', INK, .5, 3); label(a, k*13, 6, 'cargo bay\n'+('starboard' if k > 0 else 'port'), 2.8, INK, 9); label(a, k*23.7, 0, 'void,\nair of\nthe bay', 1.9, SOFT, 9)
        for z in (12, -13.2): draw(a, box(min(0, k*X1), z, max(0, k*X1), z+1.2), '#d5dade', SOFT, .4, 3)
        draw(a, box(k*X0-.05, -12, k*X0+.05, 12), RED, RED, .6, 6); draw(a, box(min(k*2.25, k*2.7), 0, max(k*2.25, k*2.7), 4), ORA, ORA, .5, 7); draw(a, box(min(k*2.7, k*6.2), -.16, max(k*2.7, k*6.2), 0), INK, 'none', .1, 5); label(a, k*4.6, -.8, 'gallery', 1.9, INK, 9)
    for z0, z1 in ((4, 12), (-12, 0)): draw(a, box(-X0, z0, X0, z1), BLUE+'33', BLUE, .7, 5); label(a, 0, (z0+z1)/2, 'web 14\nevery 3.0 m', 2.4, BLUE, 9)
    label(a, 0, 1.9, 'main\ncorridor', 2.2, INK, 9); label(a, 12.5, 12.6, 'SR1', 2.2, INK, 9); label(a, 12.5, -12.6, 'SR1', 2.2, INK, 9); dim(a, (-X0, 9.6), (X0, 9.6), 0, 9); dim(a, (8.2, -12), (8.2, 12), 0, 9)
    b = s.view(466, 470, 216, 86, -5.4, -.35, 50); s.t(468, 566, 'B  Corridor wall from above, at a window, 1:50', 10, w='bold')
    for k in (1, -1):
        z = 2.05 if k > 0 else -.0
    draw(b, box(-5.2, 2.70, 5.2, 2.712), RED, RED, .7, 5)
    for x in (-4.9, -1.9, 1.9, 4.9): draw(b, box(x-.15, 2.25, x+.15, 2.7).difference(box(x-.1, 2.3, x+.1, 2.65)), ORA, ORA, .4, 6)
    draw(b, box(-1.6, 2.64, 1.6, 2.76), '#bfe0ee', BLUE, .6, 7); draw(b, box(-5.2, 2.17, 5.2, 2.22), '#d5dade', SOFT, .4, 4); label(b, 0, 3.1, 'window 3.20', 2.2, BLUE, 9); label(b, 0, 1.4, 'corridor', 2.4, INK, 9); label(b, 0, 3.6, 'cargo bay', 2.4, INK, 9); dim(b, (-1.9, .9), (1.9, .9), 0, 9); dim(b, (1.9, .9), (4.9, .9), 0, 9); label(b, -3.4, 1.85, 'UP1, box 450 x 300 x 50', 2.1, ORA, 9)
    d = s.view(466, 340, 216, 112, 372, -50, 900); s.t(468, 460, 'C  Sensor bays from above, bow to the right, 1:900', 10, w='bold')
    for q in sen: draw(d, T2(q), 'w', INK, .6, 3)
    for k in (1, -1): draw(d, T2(box(min(k*16, k*45), n_['y0']-2.4, max(k*16, k*45), n_['y0'])), RED, RED, .4, 5); label(d, 425, -k*28, 'sensor bay', 2.4, INK, 9); label(d, 388.2, -k*30, 'NW1', 2.2, RED, 9)
    s.table(24, 300, [('Mark', 14, 'l'), ('Part', 74, 'l'), ('Size, mm, S690QL', 70, 'l')], [('', 'Core plates at x 2.7, both sides, z -12 to 12', f'{C.TP:.0f}, ribs 160 x 12 every 0.6 m'), ('', 'Webs across the core', f'{C.TW:.0f}, every 3.0 m, stiffener every 1.0 m'), ('UP1', 'Uprights beside the corridor, z 0 to 4', 'box 450 x 300 x 50, every 3.0 m')]+[(e['m'], f'{e["n"]}, {e["k"]} of them', f'2 plates {e["t"]:.0f}, webs {e["tw"]:.0f} every 3.0 m, {e["d"]:.1f} m deep') for e in C.EN]+[('', 'Weight', f'{round(C.WT, -2):,.0f} t')], 7.6, head='Parts')
    s.table(200, 300, [('Member', 66, 'l'), ('Check', 90, 'l'), ('Found', 16, 'r'), ('Limit', 16, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{f:,.0f}', f'{l:,.0f}', u, f'{f/l*100:.0f}%') for m, k, f, l, u in C.MYP], 7.6, head='Checks')
    SB.working(s, 24, 215, ['34'], 250)
    v = s.view(466, 140, 200, 120, -142, -13.5, 100); s.t(468, 268, 'D  A pair of refuges in the core, cut along the ship at x 1.5, bow to the right, 1:100', 10, w='bold')
    draw(v, box(-142, -13.5, -122, -12), '#d5dade', INK, .5, 1); draw(v, box(-142, -.1, -122, 0), '#d5dade', INK, .5, 1)
    for y in (-139.5, -136.5, -133.5, -130.5, -127.5, -124.5):
        cut = y in (-133.5, -130.5); big = y in (-136.5, -127.5); w = .09 if big else .045; draw(v, box(y-w, -9.3 if cut else -12, y+w, -.1), '#b8c9da' if not big else '#d2562a', BLUE if not big else RED, .4, 3)
    draw(v, box(-136.5, -9.36, -127.5, -9.24), RED, RED, .5, 4); draw(v, box(-135.1, -12, -128.9, -9.5), '#fff6e0', '#c7761a', .8, 2); label(v, -132, -10.7, 'refuges, one behind\nthe other', 2.1, INK, 9); label(v, -132, -8.7, f'level plate {C.PH:.0f}', 2.2, RED, 9); label(v, -132, -5, 'two webs\nstop here', 2.1, BLUE, 9); label(v, -138, -7, f'web {2*C.TW:.0f}', 2.1, RED, 9); dim(v, (-136.5, -13.1), (-127.5, -13.1), 0, 9)
    s.key([(RED, 'none', None, 'Plates of core and end walls'), (BLUE+'33', BLUE, None, 'Webs across the core'), (ORA, 'none', None, 'Uprights UP1')], 566)
    s.notes(['#What this is', 'The walls between the two rows of cargo bays, and the last hall walls missing on S-157.', '#For set A', 'Openings from bay to the void beside the hull. Uprights inside the corridor wall: keep 0.45 m.', '#For all sets', 'The space over and under the corridor has webs every 3.0 m. Lines along the ship need holes with a ring, at most 0.6 m.', '#See', 'S-150 ends of the spine, S-155 roofs, S-157 walls.'], 510, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); core(p); p.close(); print(C.bad)
