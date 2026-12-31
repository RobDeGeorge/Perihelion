"""Ways out of the two oxygen rooms after a spill, A-297. A tank that empties stands in the room for days, a refuge has air for 24 h: so nobody waits on these floors. Two ways: through the lock into a propellant hall, and through the bow wall to stairs P, which pass 8 m forward of the rooms and never touch hydrogen: built in the 3D model, halls.OXY_OUT.
The walks come from arch_routes.oxygen_ways (schedules/A_oxygen_ways.json). Proposals are magenta."""
import arch_fuel as FU, arch_routes as RT, arch_plan as P, arch_halls as HL, json, math, os, functools
from arch_fuel import *
T2, t2 = (lambda g: g), (lambda p: (p[0], p[1])); PX, PW, DH = RT.PX, 1.5, 2.1; RIN = OB-.0; PWALL = .3          # middle and width of the passages, height of their doors
import geom as G_; _x, _, _y, _ = G_.CORES['Down']; _g = P.stair_geo(); SHAFT = box(_x-_g['W']/2, _y-.3-_g['L'], _x+_g['W']/2, _y-.3); SX0, SY0, SX1, SY1 = SHAFT.bounds
OO = halls.OXY_OUT; D2, YE = OO['lock'], OO['end']; LANDO, RW = .92, .6          # the second door of the lock, the end of the passage at the lobby; landing in the room and half width of its steps, build_oxy_room.py
def lobby(z): return DK[int(z)].hall
def passage(z): return unary_union([box(PX-PW/2, OB, PX+PW/2, YE+.31), lobby(z)])
# level: name, floor of the 3D model, height of the door over that floor, steps up in the room and down behind the lock
LEVELS = [(n, z, u, k, k) for n, (z, u, k) in zip(('Upper room, gallery', 'Upper room, floor', 'Lower room, floor'), OO['levels'])]
def run(n): return LANDO+n*GO if n else 0.
def room_steps(z): n = next(l[3] for l in LEVELS if l[1] == z); return box(PX-RW, OB-run(n), PX+RW, OB) if n else None
def flight(ax, g, z=5):
    draw(ax, T2(g), 'w', INK, .2, z); x0, y0, x1, y1 = g.bounds; [line(ax, [t2((x0, y)), t2((x1, y))], INK, .13, z+.1) for y in np.arange(y0+GO, y1-.05, GO)]
def DP_(): return next(e['tag'] for e in A.gates() if e['sign'] == 'OXYGEN' and e['p'][0] < 0 and e['z'] == LF_)          # door to the port propellant hall
def lock2(ax, T):
    """on the plan of the lower oxygen room: the second lock, proposed"""
    q = -PX; draw(ax, T2(box(q-PW/2, OB, q+PW/2, OB+.45)), '#f7d5f1', PROP, .3, 8.4); n = LEVELS[2][3]; draw(ax, T2(box(q-RW, OB-run(n), q+RW, OB)), '#f7e4f4', PROP, .25, 8.2); [line(ax, [t2((q-RW, y)), t2((q+RW, y))], PROP, .13, 8.3) for y in np.arange(OB-run(n)+GO, OB-LANDO+.01, GO)]; T.used.append(T2(box(q-PW/2, OB-run(n), q+PW/2, OB+.6))); T.put(*t2((q, OB+2.2)), ['Second lock, proposed'], 6.5, 0, PROP, None)
def tag_of(z, t='LK1'): return next(e['tag'] for e in A.doors(int(z)) if e['type'] == t)
def p_door(ax, T, z):
    """on the plans of the oxygen rooms: the door to stairs P with its steps"""
    n = next(l[3] for l in LEVELS if l[1] == z); draw(ax, T2(box(PX-PW/2, OB, PX+PW/2, OB+.45)), WAYC, INK, .2, 8.4); draw(ax, T2(box(PX-.55, OB+.04, PX+.55, OB+.16)), 'w', '#c0392b', .35, 8.6)
    if n: draw(ax, T2(box(PX-RW, OB-LANDO, PX+RW, OB)), 'w', INK, .2, 8.2); flight(ax, box(PX-RW, OB-run(n), PX+RW, OB-LANDO), 8.2)
    T.used.append(T2(box(PX-PW/2, OB-max(run(n), .3), PX+PW/2, OB+.6))); T.put(*t2((PX, OB+2.2)), ['Way out: stairs P, A-297'], 6.5, 0, '#0f7a4a', None)
@functools.lru_cache(None)
def headers():
    """oxygen headers of set P along the bow wall: {floor: (tag, y, z, diameter)}"""
    o = {}
    for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes/P.json'))):
        for z, t in ((UF, 'LO-21 header'), (LF_, 'LO-32 header')):
            if r['tag'] == t: p = r['pts'][0]; o[z] = (t, p[1], p[2], r['d'])
    return o
def sill8(): return next(l[2] for l in LEVELS if l[1] == UF)
def header_hits():
    """[(tag, what)] of the headers that cross an opening or the steps to stairs P"""
    o = []
    for z, (t, y, zc, d) in headers().items():
        l = next(l for l in LEVELS if l[1] == z); f = z+l[2]
        if zc+d/2 > f-.12 and zc-d/2 < f+DH+.1: o.append((t, z, f))
    return o
def walks():
    """[(from, to, metres, which way)]: way 1 through a hall, 2 to stairs P, 0 a refuge in the room. The steps to stairs P are in the 3D model, those of the sills at the hall doors are proposed and added here"""
    w = RT.ox(); a, b = climb(NRS[0]), climb(NRS[1]); return [
        ('Upper room, floor', 'R124 on the gallery, by the stair of the room', w['floor to R124'], 0), ('', 'a hall door on the gallery', w['floor to a hall door'], 1), ('', 'the lock of stairs P', w['floor to stairs P'], 2),
        ('Upper room, gallery', 'R124', w['gallery to R124'], 0), ('', 'a hall door', w['gallery to a hall door'], 1), ('', 'the lock of stairs P or R124', w['gallery to stairs P or R124'], 2),
        ('Lower room, floor', 'refuge R110 or R116 in a propellant hall', w['lower to a hall refuge']+a+b, 1), ('', 'the same, one lock shut', w['lower to one hall refuge']+a+b, 1), ('', 'deck 23 through a propellant hall', w['lower to deck 23 through a hall']+a+b, 1), ('', 'the lock of stairs P', w['lower to stairs P'], 2), ('', 'that lock or a second one, proposed', w['lower to stairs P or a second lock'], 2)]
HALLNOTE = 'Oxygen rooms: safety is the lock of stairs P or, on the gallery, refuge R124. Lost: the walk when the nearest of them cannot be used. A-297.'
def REFNOTE(): w = [v for *_, v, p in walks()]; return f'Oxygen rooms: to the lock of stairs P it is up to {w[2]:.0f} m from the floor of the upper room, {w[5]:.0f} m from its gallery, {w[9]:.0f} m from the lower room, A-297.'
def dbeams():
    """deck beams of deck 23 that reach into the shaft of stairs P: ([ends in its wall, metres], [beams that cross the shaft itself])"""
    W = SHAFT.buffer(PWALL, join_style=2); e, c = [], []
    for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes/S.json'))):
        for a, b_ in zip(r['pts'], r['pts'][1:]):
            if not r['sys'].startswith('Deck beam') or abs(a[2]) > 1 or a[:2] == b_[:2]: continue
            g = LineString([a[:2], b_[:2]]); L_ = g.intersection(W).length
            if g.intersection(SHAFT).length > .01: c.append(r)
            elif L_ > .01: e.append(L_)
    return e, c
def dbtext(): e, c = dbeams(); return f'Deck 23: {len(e)} deck beams DB1 end {min(e):.2f} to {max(e):.2f} m inside the shaft wall, '+(f'{len(c)} cross the shaft' if c else 'none crosses the shaft')+'. Trim their ends and carry them on the wall.'
OW2 = (6.85, 9.75); OWW = .65          # frames of S-143 beside the doors: middle and width of the flange
def ow_frames():
    """[(name, x, y0, y1, z0, z1)] frames of set S on the bow side of the bow wall"""
    o = []
    for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes/S.json'))):
        if r['sys'] in ('Wall frame OW1', 'Wall frame OW2'): p = r['pts']; z = [c[2] for c in p]; o.append((r['sys'][-3:], p[0][0], r.get('w') or r.get('d'), min(z), max(z)))
    return o
def OWGAP(): return min(PX-PW/2-PWALL-(OW2[0]+OWW/2), OW2[1]-OWW/2-(PX+PW/2+PWALL))
def draw_ow(ax, z):
    for n, x, w, z0, z1 in ow_frames():
        if z0-.1 <= z+1 <= z1+.1 and 2.2 < x < 14: draw(ax, box(x-w/2, -277.6, x+w/2, -277.55), '#8d6e4f', INK, .1, 4.4); draw(ax, box(x-w/2, -275.15, x+w/2, -275.1), '#8d6e4f', INK, .1, 4.4); draw(ax, box(x-.02, -277.6, x+.02, -275.1), '#8d6e4f', 'none', 0, 4.4)
def ppl(): return people('oxy_u', UF), people('oxy_u', OG), people('oxy_l', LF_)
def plan(ax, T, z, sill, n, m):
    x0, y0, x1, y1 = 2.2, -283.6, 14., -267.; room = box(x0, y0, x1, OB); draw(ax, room, FLOORC if z != OG else OPENC, 'none', 0, 1); z == OG and draw(ax, box(x0, -280.5, x1, OB), GALC, INK, .15, 1.2)
    if z == UF: draw(ax, Point(0, CY).buffer(RB, 48).intersection(room), O2C, INK, .25, 1.5); T.put(3.3, -283.1, ['Ball 2'], 7, 0, INK, None)
    if z == LF_: [draw(ax, box(x-LRB, Y0B, x+LRB, Y1B).intersection(room), 'none', INK, .25, 3, ls=(0, (7, 3))) for x in (0., 14.5)]; T.put(3.4, -282.4, ['Drum 3', 'over the cut'], 6.5, 0, INK, None); T.put(12.6, -282.4, ['Drum 4'], 6.5, 0, INK, None)
    draw(ax, box(x0, OB, x1, OB+.4), P.BWALL['W3'], INK, .2, 2); z != OG and (draw(ax, box(x0, OB-BAS, x1, OB), FOAM, SHEET304, .25, 2)); PASS = passage(z); draw(ax, PASS.buffer(PWALL, join_style=2).difference(box(-99, -999, 99, OB)), P.BWALL['W3'], INK, .2, 2.5); draw(ax, SHAFT.buffer(PWALL, join_style=2), P.BWALL['W3'], INK, .2, 3); draw(ax, PASS, WAYC, INK, .25, 3.2); z == LF_ and [draw(ax, box(x-POST/2, y-POST/2, x+POST/2, y+POST/2).intersection(room), '#59656f', INK, .2, 4) for x, y in POSTS if x0 < x < x1 and y > y0]; draw(ax, SHAFT, 'w', INK, .25, 3.3)
    draw_ow(ax, z); c = INK; g = P.stair_geo(); [line(ax, [(SX0, SY0+g['land']+g['G']*i), (SX1, SY0+g['land']+g['G']*i)], c, .13, 3.4) for i in range(int(g['n']/2))]; line(ax, [((SX0+SX1)/2, SY0+g['land']), ((SX0+SX1)/2, SY1-g['land'])], c, .3, 3.5); T.put((SX0+SX1)/2, SY0+.62, ['Stairs P'], 6.5, 0, c, None)
    draw(ax, box((SX0+SX1)/2-.55, SY1-.02, (SX0+SX1)/2+.55, SY1+PWALL+.02), 'w', '#c0392b', .3, 4)
    for y in (OB+.10, D2): draw(ax, box(PX-.55, y-.055, PX+.55, y+.055), 'w', '#c0392b', .45, 6)
    if n: draw(ax, box(PX-RW, OB-LANDO, PX+RW, OB), 'w', INK, .2, 5); flight(ax, box(PX-RW, OB-run(n), PX+RW, OB-LANDO), 5); label(ax, PX, OB-LANDO/2, f'{z+sill:+.1f}', 2.); flight(ax, box(PX-RW, D2+.4, PX+RW, D2+.4+m*GO), 5); adim(ax, (PX-RW, OB-run(n)), (PX-RW, OB), 4, 6.5)
    label(ax, PX, OB+1.9, 'Lock', 2.1); label(ax, 10.6, -268.2, f'Lobby {z:+.0f}', 2.1); label(ax, PX-PW/2-1.7, D2, tag_of(z), 1.8); label(ax, (SX0+SX1)/2, SY1+PWALL+.45, tag_of(z, 'SS1'), 1.8); adim(ax, (PX-PW/2, YE-.05), (PX+PW/2, YE-.05), .01, 6.5)
    if z in headers(): t, y, zc, d = headers()[z]; [line(ax, [(x0, y+e*d/2), (x1, y+e*d/2)], '#b06a00', .3, 5.6, ls=(0, (5, 2))) for e in (1, -1)]; label(ax, 12.4, y, f'{t}, {zc:+.1f}', 1.9, '#b06a00')
def cut(ax, z, sill, n, m, lo, hi, left, right):
    """along x = 8.3, bow to the right: basin, steps, lock, steps down, lobby"""
    f = z+sill; h = 'oxy_u' if z == UF else 'oxy_l'; b = z+BAS; d = depth(h)[1]; draw(ax, box(left, z-.4, OB, z), '#59656f', INK, .15, 2); draw(ax, box(OB, lo, OB+.4, hi), P.BWALL['W3'], INK, .2, 2); r = b+RIM[h]
    draw(ax, box(left, b, OB-BAS, b+d), O2C, 'none', 0, 2.2); draw(ax, Polygon([(left, z), (OB, z), (OB, r), (OB-BAS, r), (OB-BAS, b), (left, b)]), FOAM, 'none', 0, 3); line(ax, [(left, b), (OB-BAS, b), (OB-BAS, r), (OB, r)], SHEET304, .5, 5.5); line(ax, [(left, b+d), (OB-BAS, b+d)], '#2f7fc0', .3, 3.6)
    ye = YE+.3+1.6; ys = D2+.4; prof = [(OB, f), (ys, f)]+[v for i in range(1, m+1) for v in ((ys+(i-1)*GO, f-(i-1)*RISE), (ys+i*GO, f-(i-1)*RISE))]+[(ys+m*GO, z), (ye, z)]
    draw(ax, Polygon([*prof, (ye, z-.3), (OB+.4, z-.3), (OB+.4, f-.3), (OB, f-.3)]), '#c5cdd3', INK, .25, 4); top = f+2.4; draw(ax, Polygon([*prof, (ye, z+2.6), (YE, z+2.6), (YE, top), (OB, top)]), 'w', INK, .2, 3.5); line(ax, [(OB, f), *prof[1:]], INK, .35, 4.5)
    draw(ax, Polygon([(OB, f-.12), (OB, f), (OB-LANDO, f)]+[v for i in range(1, n+1) for v in ((OB-LANDO-(i-1)*GO, f-(i-1)*RISE), (OB-LANDO-i*GO, f-(i-1)*RISE))]+[(OB-run(n), b), (OB-run(n)+.5, b), (OB-LANDO, f-.35), (OB-LANDO, f-.12)]), '#c5cdd3', INK, .25, 4); line(ax, [(OB-.42, f+1.1), (OB-LANDO, f+1.1), (OB-run(n), z+1.1+RISE)], RAILC, .3, 4.5)
    for y in (OB+.10, D2): draw(ax, box(y-.055, f, y+.055, f+DH), 'w', '#c0392b', .4, 6)
    adim(ax, (OB+.155, f+1.1), (D2-.055, f+1.1), .01, 7); label(ax, (OB+D2)/2+.1, f+1.7, 'Lock, over pressure', 2.1); adim(ax, (OB-.42, b), (OB-.42, f), .01, 7, f'{f-b:.2f}'); label(ax, left+.75, b+d+.2, f'Liquid {d:.2f}', 1.9, '#2f7fc0'); label(ax, left+.75, z-.2, 'Basin 0.20', 1.9, 'w', box_=False); label(ax, ye-1.1, z+.9, 'To the door of\nstairs P', 2.); label(ax, left+1., f+2.3, 'Oxygen room', 2.2)
    if z in headers(): t, y, zc, dd = headers()[z]; draw(ax, Point(y, zc).buffer(dd/2, 32), '#fbe3b8', '#b06a00', .35, 7); label(ax, y-dd/2-.95, zc+(.3 if z == UF else -.0), t, 1.9, '#b06a00')
def out_sheet(no, pdf):
    s = Sheet(no, 'Ways out of the oxygen rooms', '1:100, 1:250, 1:50', 'After a spill nobody can wait on these floors', where=[(UF, ROOM), (UF, passage(UF))]); k = 10.; W_ = walks(); L = B.WALK_MAX; a, b, c = ppl()
    with across():
        for i, (nm, z, sill, n, m) in enumerate(LEVELS): x0 = 46+i*128; ax = s.view(x0, 394, 118, 166, 2.2, -283.6, 100); T = Tags(ax); s.t(x0, 562, f'{"ABC"[i]}  {nm}, {z:+.0f}, 1:100', 9.5, w='bold'); plan(ax, T, z, sill, n, m)
        s.p.annotate('', (438, 560), (438, 546), arrowprops=dict(arrowstyle='-|>', lw=1.4, color=INK)); s.t(441, 552, 'BOW', 8, w='bold')
        ax = s.view(46, 62, 144, 308, -301.5, -40, 250); s.t(46, 375, f'D  Section at x = {PX:.1f}, 1:250. Bow to the right', 10, w='bold')
        for h, z, zc in (('oxy_l', LF_, LC), ('oxy_u', UF, UC)): draw(ax, box(OA, z, OB, zc), 'w', INK, .25, 1.5); basin(ax, OA, OB, z, h, depth(h)[1])
        draw(ax, box(CY-RB, UF+CZ-RB, CY+RB, UF+CZ+RB).intersection(Point(CY, UF+CZ).buffer(RB, 48)), 'none', INK, .2, 3, ls=(0, (6, 3))); [draw(ax, box(Y0B, v-LRB, Y1B, v+LRB), 'none', INK, .2, 3, ls=(0, (6, 3))) for v in (DR[2][1], DR[7][1])]; label(ax, CY, UF+CZ, 'Ball 2 behind', 2.); label(ax, (Y0B+Y1B)/2, DR[2][1], 'Drums behind', 2.); draw(ax, box(OA, OG-.24, OA+2.75, OG), '#59656f', INK, .1, 5); draw(ax, box(OB-2.45, OG-.24, OB, OG), '#59656f', INK, .1, 5); label(ax, -294.8, UF+4.2, 'Upper room', 2.2); label(ax, -290., LC-1.6, 'Lower room', 2.2)
        draw(ax, box(SY0, 0, SY1, 36.8), '#eef1f3', INK, .25, 2); draw(ax, box(SY0, LF_, SY1, 0), '#eef1f3', INK, .25, 2); [line(ax, [(SY0, z_), (SY1, z_)], INK, .13, 2.2) for z_ in range(int(LF_), 37, 4)]; [line(ax, q, INK, .13, 2.2) for z_ in range(int(LF_), 33, 4) for q in ([(SY1-1.1, z_), (SY0+1.1, z_+2)], [(SY0+1.1, z_+2), (SY1-1.1, z_+4)])]; label(ax, (SY0+SY1)/2, 31.5, 'Stairs P to\ndeck 7', 2., INK); label(ax, (SY0+SY1)/2, -14, 'Stairs P', 2.); label(ax, (SY0+SY1)/2, 1.4, 'Deck 23', 2.)
        ye = YE+.3+1.6
        for nm, z, sill, n, m in LEVELS: f = z+sill; draw(ax, Polygon([(OB, f), (D2+.4, f), (D2+.4+m*GO, z), (ye, z), (ye, z+2.6), (YE, z+2.6), (YE, f+2.4), (OB, f+2.4)]), WAYC, INK, .3, 4); n and draw(ax, Polygon([(OB, f), (OB-LANDO, f), (OB-run(n), z+BAS), (OB, z+BAS)]), '#c5cdd3', INK, .2, 6); label(ax, ye+1.05, z+1.2, f'{z:+.0f}', 2.1)
        adim(ax, (OA+1.2, LF_+4), (OA+1.2, LF_+4.01), .01, 1, '') if 0 else None; adim(ax, (SY1+.9, LF_+3.2), (SY1+.9, 0), .01, 6.5, '36.00 up') if 0 else None
        for i, (nm, z, sill, n, m) in enumerate(LEVELS[1:]): lo, hi = z-.6, z+sill+2.9; yv = 222 if i == 0 else 92; vx = s.view(206, yv, 14.6*20, (hi-lo)*20, -282.0, lo, 50); s.t(206, yv+(hi-lo)*20+3, f'{"EF"[i]}  Steps and lock, {nm[0].lower()+nm[1:]}, at x = {PX:.1f}, 1:50', 10, w='bold'); cut(vx, z, sill, n, m, lo, hi, -282., -267.4)
    y = s.table(450, 556, [('From', 42, 'l'), ('To', 86, 'l'), ('Walk, m', 20, 'r'), ('Under 60', 22, 'c'), ('Way', 22, 'c')], [[f, t, f'{w:.0f}', 'yes' if w <= L else 'no', p or '-'] for f, t, w, p in W_], 7, head='Longest walks, 3D model as built. Way 2 is the way to take')
    y = s.table(450, y-20, [('Doors, as in the 3D model', 60, 'l'), ('Number', 44, 'l'), ('Clear, m', 28, 'l'), ('Floor of the lock', 34, 'r'), ('Lock, m²', 26, 'r')], [[l[0], ', '.join(e['tag'] for e in sorted(LK_, key=lambda e: e['p'][1])), f"{LK_[0]['w']:.2f} x {LK_[0]['h']:.2f}", f'{l[1]+l[2]:+.1f}', f'{PW*(D2-OB):.1f}'] for l in LEVELS for LK_ in [[e for e in A.more_gates() if e['type'] == 'LK1' and e['z'] == l[1]]]], 7, head='Six lock doors, first the one at the room')
    kn = lambda p: p*1.2*2.2; g = P.stair_geo(); y = s.table(450, y-20, [('What lock and doors have to stand', 106, 'l'), ('', 86, 'l')], [['Room relief open, 5 kPa over the ship', f'{kn(5):.0f} kN on a leaf of 1.20 x 2.20'], ['Relief valve sticks, 79 kPa', f'{kn(79):.0f} kN'], ['Design load, as all hall doors', f'{B.P_DESIGN:.0f} kPa from both sides, {kn(B.P_DESIGN):.0f} kN'], [f'Stairs P, {g["w"]:.2f} m wide, at 7.6 mm for each person', f'{int(g["w"]*1000/7.6)} people, needed {a+b+c}'], [f'Lock, {PW*(D2-OB):.1f} m², people at 0.28 m²', f'{int(PW*(D2-OB)/.28)} people, needed {a+b}']], 7, head='Pressure and people')
    r124 = next(r['room'] for i, r in RT.refuges(('oxy_u',)) if i == 124); hs = sum(r['room'] for _, r in refs('prop', F, 1)); hp = people('prop', F, 1); s.table(486, 206, [('Places if people must stay', 62, 'l'), ('People', 16, 'r'), ('Places', 16, 'r'), ('Missing', 18, 'r')], [['Gallery, R124', a+b, r124, max(0, a+b-r124)], ['Hall floor, R110 and R111', c+hp, hs, max(0, c+hp-hs)], ['The same, one of them lost', c+hp, hs-4, max(0, c+hp-hs+4)]], 7, head='Places, with the people we assume')
    w = {k_: v for k_, v in RT.ox().items()}; hh = header_hits(); s.notes(['#Why', 'One tank that empties stands on the floor for days: set M gives 27 h to 7 days for a ball, 19 h to 4 days for a drum, 14 to 22 days with the insulated basin. A refuge has air for 24 h. So there are no refuges on the floors any more, and all go out at once.', '#Way 1, through a hall', f'Upper room: up the stair of the room, {OG-UF:.0f} m, to the gallery and out by a door on deck 17. Lower room: over the sill, through the lock into a propellant hall, and up its stair to deck 23. This way is too long, and it leads into hydrogen.', '#Way 2, stairs P', f'Built in the 3D model. Stairs P run from deck 7 down to deck 32, {SY0-OB:.1f} m forward of the bow wall, with doors on decks 7, 17, 21, 23 and 32. Doors at {OG:+.0f} and {UF:+.0f} join the upper room to them, one at {LF_:+.0f} the lower room.', f'Each way is a lock, in service 25 Pa over the oxygen room, one door open at a time. The walk counts to its first door: from there the way is protected, the door of the stairs is about 12 m further. After a spill the room stands up to 5 kPa over the ship: nobody can move a door against that. So the lock works like an airlock: a hand valve beside each door first makes the pressure equal, then the leaves slide. No hydrogen, no oil. The shaft stays closed on all other decks.', *(['#LIFE SAFETY, open', f'Lower room: {W_[9][2]:.0f} m from the port aft corner to the lock, limit {L:.0f} m. The way through hydrogen does not count. A rail across the corner cannot be: the door {DP_()} and a hose valve (FW-32-P) are in it, and people have to get to them. Proposed: a second lock like C at x {-PX:.1f}, and behind the bow wall a passage of {2*PX-1.5:.0f} m to the lobby of stairs P. The walk is then {RT.ox()["lower to stairs P or a second lock"]:.0f} m. A-294.'] if W_[9][2] > L else []), '#Places', f'R124 stays. It has {r124} places, {a+b} people are assumed in the upper room. Proposed: a refuge for 8, 6.20 m long, at the same place, for days with more people. The numbers R122, R123 and R125 stay free.', '#Steps', f'{LEVELS[1][3]} and {LEVELS[2][3]} steps of {RISE*1000:.0f} mm in the room and behind the lock, {2*RW:.2f} m wide, from the floor of the 3D model. The basin of S-133 will cover the lowest one.', *([f"Header {t}: it crosses the door at {f:+.1f}. Lay it under the landing, axis at {z+1.0:+.1f}, or over the door (set P)." for t, z, f in hh] or [f'The header LO-21 of set P passes under the landing at {UF+sill8():+.1f}.']), 'The strip behind the drums is no way out: the header LO-32 lies in it.', '#Steel, S-143', f'Holes of 1.50 x 2.50 m in the bow wall at three levels, the shaft below deck 23, and the ends of deck beams DB1 on brackets at the shaft wall. Two frames OW2 stand beside the doors, middle at x {OW2[0]:.2f} and {OW2[1]:.2f}: the passage with its walls has {OWGAP()*1000:.0f} mm to spare on each side, so it cannot be wider. The frames OW1 along the wall are 2.50 m deep, in y -277.6 to -275.1: no room there.', f'Every door holds {B.P_DESIGN:.0f} kPa from either side, 570 kN on the wall frame.', '#Open', 'Pressure in shaft and locks is not designed. A floor to walk on over the folds of the basin. Doors: 90 min, tight. The stair is steeper than a building allows, A-505. Width and space for each person after NFPA 101, to be checked against the code.', f'The jump drive hall starts at y {halls.JUMP["y0"]:.0f}, {halls.JUMP["y0"]-max(lobby(z).bounds[3] for z in (24, 8, -36))-.3:.1f} m forward of the lobbies.'], size=7.6, width=62)
    s.key([(FLOORC, INK, None, 'Room floor'), (P.BWALL['W3'], INK, None, 'Wall, 2 h'), (WAYC, INK, None, 'Lock, passage, lobby'), ('w', '#c0392b', None, 'Door, tight'), ('#c5cdd3', INK, None, 'Steps in the cut'), (O2C, INK, None, 'Liquid oxygen'), *BKEY(), ('line', '#b06a00', (0, (5, 2)), 'Oxygen header, set P', .3), ('line', RAILC, '-', 'Railing, 1.10 high', .4), ('#59656f', INK, None, 'Steel of floors, rack'), ('#8d6e4f', INK, None, 'Wall frames OW1 and OW2, S-143')], 280); s.bar(36, 22, 100); s.save(pdf)
def check():
    bad = []; say = lambda ok, m: ok or bad.append(m)
    for nm, z, sill, n, m in LEVELS:
        if n: g = room_steps(z).difference(box(PX-1, OB-1.3, PX+1, OB)); h = 'oxy_u' if z == UF else 'oxy_l'; say(not any(p[-1].intersects(room_steps(z).buffer(1.1)) for p in places(h) if p[2] == z), f'a place stands in front of the steps to stairs P, {nm}'); say(sill >= BAS+RIM[h]-1e-6, f'door under the rim of the basin, {nm}')
    say(any(k == 'stair' and b.symmetric_difference(SHAFT).area < .6 for _, k, b in DK[0].shaft), 'shaft of stairs P'); say(all(passage(z).distance(SHAFT) >= .29 for z in (24, 8, -36)) and max(l[4] for l in LEVELS)*GO+D2+.4 <= YE+.01, 'passage and shaft'); fr = ow_frames(); say(fr and all(min(abs(x-v) for n, x, *_ in fr if n == 'OW2') < .02 for v in OW2) and OWGAP() > .02, 'frames OW2 and the passage to stairs P'); say(not any(abs(x-PX) < PW/2+PWALL+w/2-1e-6 for n, x, w, z0, z1 in fr if any(z0 < l[1]+2.5 and z1 > l[1] for l in LEVELS)), 'a wall frame of S stands in the passage to stairs P'); say(json.load(open(RT.OUT))['key'] == RT.key(), 'walks of A-297 are older than the 3D model'); say([i for i, (*_, w, p) in enumerate(walks()) if p == 2 and w > B.WALK_MAX] in ([], [9]) and RT.ox()['lower to stairs P or a second lock'] <= B.WALK_MAX, 'a way to stairs P is longer than 60 m that is not an open point'); say(sorted((e['deck'], e['type']) for e in A.more_gates() if e['type'] == 'LK1') == sorted((k, 'LK1') for k in (17, 21, 32) for _ in 'ab'), 'lock doors'); say([i for i, q in enumerate(halls.REFUGES) if q.get('gone')] == [121, 122, 124], 'refuges taken out of the 3D model')
    return bad
def points(): 
    w = walks(); hh = header_hits(); return [*([(f'LIFE SAFETY, {w[9][2]:.0f} m: lower oxygen room to the lock of stairs P, limit {B.WALK_MAX:.0f} m', f"A-294, A-297. From the port aft corner, floor {LF_:+.0f}. The way into the propellant hall is nearer but leads into hydrogen, so it does not count. The corner cannot be closed off: the door {DP_()} and the hose valve of FW-32-P are in it. Proposed: a second lock like the first at x {-PX:.1f}, with a passage behind the bow wall to the lobby of stairs P. Longest walk then {RT.ox()['lower to stairs P or a second lock']:.0f} m, and there are two ways out without hydrogen", 'Lead, fire, structure, modeller')] if w[9][2] > B.WALK_MAX else []), ('Locks and shaft of stairs P at the oxygen rooms: pressure is not designed', f"A-297. The ways out and their doors are built, longest walk {max(v for *_, v, p in w if p == 2):.0f} m. Open: over pressure of shaft and locks, air for them, seals and latches of the six doors for {B.P_DESIGN:.0f} kPa"+(f". The header {', '.join(t for t, *_ in hh)} crosses the door at {hh[0][2]:+.1f} and has to move" if hh else ''), 'Lead, mechanical, plumbing, fire'),
        ('R124 on the gallery of the upper oxygen room: make it a refuge for 8', f'A-293, A-297. Proposal, for days with more people. It has 4 places, {people("oxy_u", UF)+people("oxy_u", OG)} are assumed in the room. 6.20 m long in place of 3.40, at the same place in the aft wall. The schedule A_refuges.csv still says 4', 'Lead, fire, modeller')]
def jobs(): return [('A-297', out_sheet, ('A-297',))]
