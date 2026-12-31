"""The fabrication hall above deck 23: read from source/halls.py and source/build_fab_hall.py, drawn on the plan of deck 23, in the sections and on A-274, with its ways out."""
import re, arch_routes as RT, arch_data as A, arch_plan as P, basis as B, halls; from sheet import *; from arch_plan import adim, Tags
V = halls.FAB; X, YA, YB, F, C, P0, X0, X1, WY = (V[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'pit', 'px0', 'px1', 'way_y')); PA, PB = V['py']; FLOORC, PITC, HO = '#f3f1ea', '#dfe3e6', '#7b6a3a'; DOOR = .96
_s = open(os.path.join(HERE, '../source/build_fab_hall.py')).read()
def _n(p):
    m = re.search(p, _s); assert m, p; return tuple(float(v) for v in m.groups())
FX0, FX1 = _n(r's0, s1 = sorted\(\(sx\*([\d.]+), sx\*([\d.]+)\)\)'); RUN, RUN2 = _n(r'for ya, yb in \(\(PB-([\d.]+), PB\), \(PA\+([\d.]+), PA\)\): flight'); assert RUN == RUN2
KH, KX, KF, KG = _n(r'K = F\+([\d.]+); k0, k1, kf, kg = -[\d.]+, ([\d.]+), ([\d.]+), ([\d.]+)'); K_ = F+KH; KW, KY = _n(r'flight\(sh, -[\d.]+, ([\d.]+), ([\d.]+), kf, F, K\)')
both = lambda x0, y0, x1, y1: [box(x0, y0, x1, y1), box(-x1, y0, -x0, y1)]
HALL = box(-X, YA, X, YB); PITS = both(X0, PA, X1, PB); STR = both(FX0, PB-RUN, FX1, PB)+both(FX0, PA, FX1, PA+RUN); KSTR = box(-KW, KY, KW, KF); CTRL = box(-KX, KF, KX, YB)
def flight(ax, g, z=2.2, clip=None):
    x0, y0, x1, y1 = g.bounds; draw(ax, T2(g), 'w', INK, .15, z); [line(ax, [t2((x0, y)), t2((x1, y))], INK, .1, z+.1) for y in np.arange(y0+.4, y1, .4)]
def pits(ax, z=1.7): [draw(ax, T2(g), PITC, INK, .3, z) for g in PITS]; [flight(ax, g, z+.2) for g in STR]
def outline(ax, clip, used=()):
    """the hall above, dashed, with gaps at the tags"""
    if clip.contains(unary_union(PITS)): e = T2(HALL).exterior.difference(unary_union([u.buffer(.15) for u in used])); [line(ax, list(g.coords), HO, .35, 4.4, (0, (9, 4))) for g in getattr(e, 'geoms', [e])]
def draw_deck(ax, z, clip, T=None, fs=7, out=True):
    """on the plan of deck 23"""
    if z != 0 or not clip.contains(unary_union(PITS)): return
    pits(ax); out and outline(ax, clip)
    if T is not None: [T.put(*t2((s*(X0+FX0)/2, PA+6 if s > 0 else PA+6)), ['Entry pit of the', 'fabrication hall', f'floor {P0:+.2f}'], fs, 0, INK, None) for s in (1, -1)]
def section(ax, ln, i0, x0, x1, z0, z1):
    """the entry pits in a section, under the hall that is drawn with the other big spaces"""
    for g in PITS:
        q = g.intersection(ln)
        if q.length > .5:
            a, b = max(q.bounds[i0], x0), min(q.bounds[i0+2], x1)
            if b > a and z0 < F and z1 > P0: draw(ax, box(a, P0, b, F), PITC, INK, .2, 1.7)
def sheet_(no, pdf):
    sc = 250; k = 1000/sc; w = (YB-YA+6)*k; h = (2*X+4)*k; s = Sheet(no, 'Fabrication hall', sc, f'Plan and two sections. {2*X:.0f} x {YB-YA:.0f} x {C-F:.0f} m, above deck 23', where=[(0, HALL)]); x0, y0 = 46, 146; ax = s.view(x0, y0, w, h, YA-3, -X-2, sc); T = Tags(ax); L = B.WALK_MAX; Q = RT.hall('fabrication hall')
    s.t(x0, y0+h+15, f'A  Plan at {F:+.0f}, bow to the right, starboard below', 11, w='bold'); draw(ax, T2(HALL.buffer(.6, join_style=2)), P.BWALL['W2'], 'none', 0, 1); draw(ax, T2(HALL), FLOORC, INK, .3, 1.5); pits(ax); flight(ax, KSTR); draw(ax, T2(CTRL), 'none', INK, .3, 3, ls=(0, (6, 3)))
    for q in (1, -1): draw(ax, T2(box(min(q*X0, q*(X0-.3)), WY-DOOR, max(q*X0, q*(X0-.3)), WY+DOOR)), 'w', '#c0392b', .3, 4); T.put(*t2((q*(X0+FX0)/2, (PA+PB)/2)), ['Entry pit', f'floor {P0:+.2f}'], 7.5, 0, INK, None); T.put(*t2((q*35, (YA+YB)/2)), ['Hall floor', f'{F:+.2f}'], 8, 0, INK, None)
    T.put(*t2((4.4, (KF+YB)/2)), ['Control', f'{K_:+.0f}'], 6.5, 0, INK, None); RT.draw_safe(ax, T, ('fab',), fs=7); import arch_sched as SC7; q7 = SC7.R147; draw(ax, T2(box(q7[0]-3.1, q7[1], q7[0]+3.1, q7[1]+2.3)), '#f6dff2', '#a0208c', .5, 6); draw(ax, T2(box(q7[0]-.55, q7[1]-.1, q7[0]+.55, q7[1]+.1)), 'w', '#c0392b', .3, 7); T.put(*t2((q7[0], q7[1]+1.15)), ['R147'], 6.5, 0, INK, None); RT.dot(ax, T, Q)
    adim(ax, (YA, X), (YB, X), 13, 7); adim(ax, (YA, -X), (YA, X), 5, 7); adim(ax, (PA, -X1-2), (PB, -X1-2), 1, 7); adim(ax, (PA-2.5, -X1), (PA-2.5, -X0), 1, 7)
    shell = lambda a, g: draw(a, g.buffer(.5, join_style=2).difference(g), '#59656f', 'none', 0, 3); lo, hi = P0-2, C+2; hh = (hi-lo)*k; x2 = 246; y2 = 410; bx = s.view(x2, y2, (2*X+4)*k, hh, -X-2, lo, sc); s.t(x2, y2+hh+3, f'B  Cross section at y = {WY:.0f}, looking to the bow', 11, w='bold'); g = unary_union([box(-X, F, X, C), *[box(min(q*X0, q*X1), P0, max(q*X0, q*X1), F) for q in (1, -1)]]); shell(bx, g); draw(bx, g, 'w', INK, .2, 3.1)
    draw(bx, box(-1.3, 0, 1.3, HALL_H), HALLC, INK, .15, 3.3); [draw(bx, box(min(q*1.3, q*X0), 0, max(q*1.3, q*X0), 2.6), HALLC, '#c0392b', .3, 3.3) for q in (1, -1)]; leader(bx, (0, 1.6), (0, 9), 'Main corridor, deck 23', 2.); label(bx, 32, 13, 'Fabrication hall', 2.8); [label(bx, q*(X0+X1)/2, 1.8, 'Entry pit', 2.) for q in (1, -1)]; adim(bx, (-X+5, F), (-X+5, C), 1, 7); adim(bx, (X1-1.5, P0), (X1-1.5, F), 1, 7)
    y3 = 264; xm = (X0+X1)/2; cx = s.view(x2, y3, w, hh, YA-3, lo, sc); s.t(x2, y3+hh+3, f'C  Long section at x = {xm:.0f}, bow to the right', 11, w='bold'); g = unary_union([box(YA, F, YB, C), box(PA, P0, PB, F)]); shell(cx, g); draw(cx, g, 'w', INK, .2, 3.1); [cx.plot([a, b], [P0, F], c=INK, lw=1., zorder=3.6) for a, b in ((PB-RUN, PB), (PA+RUN, PA))]; label(cx, WY+2, 15, 'Fabrication hall', 2.8); label(cx, (PA+PB)/2, 1.4, 'Entry pit', 2.); adim(cx, (YA+4, F), (YA+4, C), 1, 7)
    s.table(x2, 236, RT.COLS, RT.rows([('Hall', ['fabrication hall']), ('Entry pits', ['fabrication pitS', 'fabrication pitP'])]), 7, head='Ways out')
    s.notes(['#Refuge R147', 'Decided, not in the 3D model: a cabin for 8 on the floor, roof at +6.66. With it the longest walk falls from 56 to 50 m, and with one refuge lost 16 places stay for 15 people. It stands beside the way of the plates from the gate of the spine railway. The ducts of set M pass under the floor, at +3.4. The two cranes run at +18.6: no load may pass over a refuge.', '#Fabrication hall', f'Machine shop for hull plates. Floor {F:+.2f}, one level above deck 23, roof {C:+.2f}. {2*X*(YB-YA)-sum(g.area for g in PITS):,.0f} m² of floor without the pits. Machines are in the 3D model and not drawn here.', f'A control room stands at {K_:+.0f} over the middle, with one flight of {KH:.0f} m.', '#Way in', f'Two pits on the level of deck 23, {X1-X0:.0f} x {PB-PA:.1f} m each, open to the main corridor at y {WY:.0f}. Openings {2*DOOR:.2f} x 2.60. Two flights in each pit, {FX1-FX0:.2f} wide, rise {F-P0:.0f} m in {RUN:.1f} m.', '#Ways out', f"Two doors in the forward wall lead to stairs A, and {len(RT.refuges(('fab',)))} refuges stand in the aft corners. Nobody is more than {Q['safe']:.0f} m from one of them, limit {L:.0f} m.", 'The entry pits open into the main corridor, a third way out.', RT.NOTE, '#Not given', 'At most 15 people, A-608. The basis has no noise or heat for this hall. Exit widths are not checked.'], 566, size=8, width=60)
    s.key([('#f6dff2', '#a0208c', None, 'Refuge, new, not in this model'), (FLOORC, INK, None, 'Hall floor'), (PITC, INK, None, 'Entry pit, on the level of deck 23'), ('w', INK, None, 'Stairs, open flight'), ('none', INK, None, 'Dashed: control room above'), ('w', '#c0392b', None, 'Way in'), ('line', '#d0202e', 'none', 'Red dot: longest walk to safety', 1), *RT.KEYS()], 262); s.bar(36, 22, sc); s.bow(200, 24); s.save(pdf)
def points(): return [('Fabrication hall: no heat or noise in the basis', 'At most 15 people, A-608. Air and extract cannot be checked without heat and noise', 'Lead')]
def jobs(): return [('A-274', sheet_, ('A-274',))]
