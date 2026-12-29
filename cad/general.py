"""General sheets: cover and index, design basis, outside views, long section, zoning.   usage: python general.py [sheet numbers...]   -> pdf/G.pdf"""
import sheet as K; from sheet import *
import textwrap, basis as B, outside, areas; from areas import STATS
from collections import Counter
def section(pdf):
    s = Sheet('G-020', 'Long section', 1000, 'On the centre line, looking to port. Decks 4.00 m apart', where=('line', (0, -500), (0, 500))); k = 1000
    for (ox, oy, y0, h, lo, hi, nm) in ((130, -82, 330, 235, 130, 400, 'Forward half'), (-500, -90, 60, 235, -500, 130, 'Aft half')):
        a = s.view(20, y0, 664, h, ox, oy, k); hl = G.outline(G.cut(0, .37)); draw(a, hl, '#f4f0ea', '#8a8f94', .35, 1); draw(a, hl, 'none', '#d2c8b6', 0, 1.1, hatch='////')
        for z in range(-72, 100, 4): lv = z in DK and (y0 > 200 or z in (80, 76, 72, 68, 0)); a.plot([ox, ox+664*k/1000], [z, z], c='#9aa6af' if lv else '#d5dbdf', lw=.4 if lv else .2, ls=(0, (6, 3)), zorder=1.2); lv and s.t(23, y0+(z-oy)*1000/k+.2, f'Deck {DK[z].no}  {z:+d}', 5.5, bbox=dict(fc='w', ec='none', pad=.4))
        for z, d in DK.items():
            for g, c_, h_ in [(d.hall, HALLC, HALL_H)]+[(r.fp, '#bcd3ea', min(r.h, 14)) for r in d.rooms]:
                for q in polys(g):
                    x = q.intersection(LineString([(0, -600), (0, 600)]))
                    for l in getattr(x, 'geoms', [x]):
                        if l.is_empty or l.length < .2: continue
                        u = [p[1] for p in l.coords]; draw(a, box(min(u), z, max(u), z+h_), c_, INK, .13, 3)
        for n, kd, b, z0, z1, st in G.shafts():
            if kd != 'lift 2': draw(a, box(b.bounds[1], z0, b.bounds[3], z1+3), '#e8b9ae' if kd == 'stair' else '#f1d6a8', INK, .13, 3.5)
        a.set_xlim(ox, ox+664*k/1000); s.t(24, y0+h-6, nm+', 1:1000', 10, w='bold')
    s.bar(36, 22, 1000); s.bow(200, 24); y = s.key([('#bcd3ea', INK, None, 'Room cut by the section'), (HALLC, INK, None, 'Corridor'), ('#e8b9ae', INK, None, 'Stairs'), ('#f1d6a8', INK, None, 'Lift shaft'), ('#f4f0ea', '#c9bfae', '////', 'Inside the hull, nothing designed yet')], 566); s.notes(['#How the zones join', 'Stairs A and lifts: bridge to flight control, decks 1 to 36.', 'Stairs B: decks 3 to 13, 23 and 24. Stairs C: decks 7 to 13, 23 and 24.', 'Spine: 414 m walk on deck 23 from the bow half to the aft lifts.', 'Aft stairs and lifts: deck 23 up to the reactor housing, decks 3 to 6.', 'Hangar stairs: decks 35, 36 and 38.', 'Decks 14 to 22 and 25 to 34 have no floors, corridors or rooms. The shafts pass straight through them.'], y-6); s.save(pdf)
def zoning(pdf):
    s = Sheet('G-030', 'Use of space, proposed', 'No scale', 'What could fill the hull. Nothing here is modelled'); Z = [-72, -64, -48, -32, -20, -8, 0, 8, 20, 32, 40, 52, 64, 76, 88]; k = 4700; w, h = 217, 100
    for i, z in enumerate(Z):
        x, y = 16+(i % 3)*224, 470-(i//3)*111; a = s.view(x, y, w, h, -505, -230, k); hl = G.hull(z); [draw(a, T2(hl.intersection(b)), G.ZONES[n][1], '#7a7f85', .05, 2) for n, b in G.zone_boxes(z)]; draw(a, T2(hl), 'none', INK, .13, 3)
        if z in DK: draw(a, T2(DK[z].plate), '#1f4e79', '#1f4e79', .05, 4)
        s.t(x+3, y+h-6, f'Deck {round((92-z)/4)}, level {z:+d}', 8, w='bold')
    tot = {}; [tot.__setitem__(n, tot.get(n, 0)+a) for q in STATS.values() for n, a in q['zones'].items()]; y = 566; s.t(695, y, 'Proposed zones', 10, w='bold', va='top'); y -= 9; import textwrap
    for n, (m, c, u) in enumerate(G.ZONES):
        s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc=c, ec=INK, lw=.5)); s.t(706, y, f'{m}: {tot.get(n, 0):,.0f} m²', 7.5, w='bold', va='top'); y -= 4.6
        for l in textwrap.wrap(u, 56): s.t(706, y, l, 6.5, va='top'); y -= 3.4
        y -= 3.4
    s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc='#1f4e79', ec=INK, lw=.5)); s.t(706, y, 'Designed and modelled', 7.5, w='bold', va='top'); s.notes(['Areas are floor area if every 4 m level had a floor. Tanks and engine rooms would have far fewer.'], y-12); s.bow(20, 22); s.save(pdf)
def ga(pdf):
    k = 2000; s = Sheet('G-010', 'General arrangement', k, 'Side, top and front, seen from outside'); X = 90
    def v(y, w, h, ox, oy, axis, sg, x=X): a = s.view(x, y, w, h, ox, oy, k, kind='outside'); a.add_collection(LineCollection(outside.lines(axis, sg), colors=INK, linewidths=.1/.3528, capstyle='round')); return a
    a = v(425, 540, 135, -520, -110, 0, 1); dim(a, (-500, -73.2), (500, -73.2), -8, 8); dim(a, (500, -73.2), (500, 132.25), -6, 8); s.t(24, 548, 'Starboard side', 11, w='bold')
    a = v(190, 540, 222, -520, -222, 2, 1); dim(a, (-500, -195.75), (-500, 195.75), 7, 8); s.t(24, 400, 'Top', 11, w='bold')
    a = v(48, 240, 130, -240, -100, 1, 1, X+150); dim(a, (-195.75, -73.2), (195.75, -73.2), -7, 8); s.t(24, 165, 'Front', 11, w='bold'); s.bar(36, 22, k); s.bow(250, 24)
    s.notes(['#Overall size', 'Length 1000.0 m', 'Width over nacelles 391.5 m', 'Height, keel to mast 205.4 m', f'{len(G.D["rooms"])} rooms on {len(DK)} decks', '#How this is drawn', 'Every line is an edge of the hull model that can be seen from that side. Lines hidden behind other parts are removed. The lines are vectors, so you can zoom in or snap to them.']); s.save(pdf)
