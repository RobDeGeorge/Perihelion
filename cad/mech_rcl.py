"""Places of the reactor cooling after a stop: shafts, eight loops, exchangers in the shield tank, checked against beams, crane, walkway, tunnel and trusses (sheet M-251). mech_decay.py has the heat.   run: python mech_rcl.py out.pdf"""
import math, functools, numpy as np; from sheet import *; from types import SimpleNamespace as N; from shapely.geometry import box, Point, LineString; from shapely import affinity
RC = (0., -344.); SH_ = 1.70; PITCH = .55; DO, WALL, LAG = .1937, .016, .09           # middle of the core; clear side of the square shaft; pipes in it; m of the pipe, its wall, its heat insulation
Z_LO, Z_HI, Z_BOT, Z_ROOF, Z_TANK = -18.5, 21., -20., 32., 36.                         # cold and hot leg in the hall, foot of the shaft, roof of the hall, floor of the tank
SHAFT = {'N': (-14.25, -332.35), 'S': (-12.5, -361.)}; HX_ = {'N': (-14.25, -330.), 'S': (-12.5, -360.)}; HXB = 2.6; HXZ = (37., 40.)      # middle of shaft and exchanger; side and height of the four bundles
BEAMS = [-374.+10*i for i in range(7)]; TRUSS = [(y, .45) for y in (-381., -375., -369., -363., -357., -333., -327., -321.)]+[(y, .6) for y in (-354., -336., -315.)]
RING = (13.2, 17.); CRANE = (-329.25, -307.75, 2.05); TUN = N(x=16.5, r=2.25, dome=(16.5, -345., 8.))
CELLS = {'A1': (18.15, -351.3, 24.3, -336.7), 'B1': (-24.3, -351.3, -18.15, -336.7), 'A2': (-7.3, -325.85, 7.3, -319.7), 'B2': (-7.3, -368.3, 7.3, -362.15)}
GRID = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]           # places of the eight pipes; the middle stays empty
PLAN = {'N': dict(slot=(7, 6, 2, 4, 0, 5, 3, 1), bun=(3, 2, 1, 0, 0, 3, 2, 1), z=(0, 1, 2, 3, 1, 3, 0, 2), top=(0, 5, 6, 4, 3, 1, 2, 7), fan=(.5, .5, .5, -1, -.5, 0, -1, -1)),
        'S': dict(slot=(6, 7, 2, 4, 3, 0, 1, 5), bun=(2, 3, 1, 0, 2, 0, 1, 3), z=(0, 3, 1, 2, 2, 0, 1, 3), top=(4, 0, 6, 5, 2, 3, 7, 1), fan=(0, 1, -1.5, 1.5, 1, 1.5, -1, -.5))}      # four hot and four cold pipes: place in the shaft, bundle, level of the leg in the hall, level between hall and tank, place on the reactor. Found by a search for the most room between any two pipes: 0.40 m between their middles
@functools.lru_cache(None)
def pipes():
    """[(tag, pts, hot)] from the shell of the reactor (r 13.2) to the bundle in the tank, ship metres"""
    o = []
    for g in 'NS':
        x, y = SHAFT[g]; u = np.subtract((x, y), RC); u = u/np.linalg.norm(u); n = np.array((-u[1], u[0])); hx, hy = HX_[g]; q = PLAN[g]
        for j in range(8):
            ht = j < 4; gx, gy = GRID[q['slot'][j]]; P = (x+gx*PITCH, y+gy*PITCH); a = np.add(RC, u*13.2)+n*q['fan'][j]*.6; z = (Z_HI-.8 if ht else Z_LO-.8)+.6*q['z'][j]; b = q['bun'][j]; bx, by = hx+(.65 if b & 1 else -.65)+(.25 if ht else -.25), hy+(.65 if b & 2 else -.65); zt = 32.4+.45*q['top'][j]; p = []
            for v in ((*a, z), (*P, z), (*P, zt), (P[0], by, zt), (bx, by, zt), (bx, by, HXZ[1] if ht else HXZ[0])):
                v = tuple(round(float(w), 3) for w in v)
                if not p or math.dist(v, p[-1]) > .02: p.append(v)
            o.append((f'RCL-{g}{b+1}-{"H" if ht else "C"}', p, ht))
    return o
def slots(g): o = [(q[1][0], q[1][1]) for t, q, h in pipes() if t[4] == g]; return o[:4], o[4:]
def gap(a, b): return max(a[0]-b[2], b[0]-a[2], a[1]-b[3], b[1]-a[3])
@functools.lru_cache(None)
def checks():
    """[(what, m free, m asked)]"""
    o = []
    for g, (x, y) in SHAFT.items():
        h = SH_/2; b = (x-h, y-h, x+h, y+h); hx, hy = HX_[g]; e = (hx-HXB/2, hy-HXB/2, hx+HXB/2, hy+HXB/2); near = math.hypot(max(b[0]-0, 0-b[2], 0), max(b[1]-RC[1], RC[1]-b[3], 0))
        o += [(f'RCL-{g}: shaft to the ring walkway', near-RING[1], .1), (f'RCL-{g}: shaft to the roof beams of the hall', min(max(b[1]-(q+.4), q-.4-b[3]) for q in BEAMS), .3), (f'RCL-{g}: shaft to the crane at its last place', max(b[1]-(CRANE[1]+CRANE[2]), CRANE[0]-CRANE[2]-b[3]), .15),
              (f'RCL-{g}: exchanger to the trusses of the tank', min(max(e[1]-(q+w), q-w-e[3]) for q, w in TRUSS), .5), (f'RCL-{g}: exchanger to the glass of the tunnel', TUN.x-TUN.r-e[2], 1.), (f'RCL-{g}: exchanger to the glass dome', math.hypot(max(TUN.dome[0]-e[2], 0), max(e[1]-TUN.dome[1], TUN.dome[1]-e[3], 0))-TUN.dome[2], 1.),
              (f'RCL-{g}: shaft to the nearest generator cell, in plan', min(gap(b, q) for q in CELLS.values()), 1.)]
    return o
def sheet(no, pdf, words=True):
    s = Sheet(no, 'Reactor cooling after a stop: shafts and loops', '1:250, 1:300, 1:25', 'Two shafts on the port side, four closed loops in each. Places checked against the ship', where=(0, box(-20, -365, 5, -325)))
    RED, BL, TEAL, OR, GR = '#b3261e', '#1f5f99', '#2b8a78', '#c7761a', '#6b7680'; P = pipes(); y0 = RC[1]
    # A true section along the ship
    a = s.view(24, 160, 288, 380, -381., -35.5, 250); s.t(26, 560, 'A  Section along the ship at the two shafts, seen from starboard, bow to the right, 1:250', 9.5, w='bold')
    draw(a, box(-381, 36, -309, 54.8), '#d3ece7', TEAL, .4, 1); label(a, -345, 49, 'shield tank, 167,170 t of water\nwater up to 54.8', 2.8, TEAL, 9); line(a, [(-381, 36), (-309, 36)], INK, 1.6, 4); line(a, [(-381, 56), (-309, 56)], INK, 1.2, 4); line(a, [(-381, 32), (-309, 32)], INK, 1.2, 4); line(a, [(-381, -32), (-309, -32)], INK, 1.4, 4)
    for q, w in TRUSS: draw(a, box(q-w, 36, q+w, 55.6), '#b9cdd6', '#5b7285', .3, 2)
    for q in BEAMS: draw(a, box(q-.4, 28.6, q+.4, 31.8), '#aab4bd', INK, .3, 5)
    draw(a, box(y0-13.2, -31.4, y0+13.2, 28.6), '#eef1f4', INK, .5, 2); draw(a, box(y0-5.2, -20, y0+5.2, 22), '#f6d9d5', RED, .4, 3); label(a, y0, 2, 'reactor\ncore and cooler\nby its maker', 2.8, RED, 9)
    for k in (1, -1): draw(a, box(*(lambda p, q: (p, -.3, q, 0))(*sorted((y0+k*13.2, y0+k*17.)))), GR, INK, .3, 6); line(a, [(y0+k*17, 0), (y0+k*17, 2)], INK, .8, 6)
    leader(a, (y0+15.5, 0), (-317, 4.5), 'ring walkway\nr 13.2 to 17', 2.4); draw(a, box(-331.3, 24.6, -327.2, 26.8), '#f3d27a', INK, .5, 4); line(a, [(-331.3, 22.4), (-331.3, 28)], OR, .8, 6, '--'); leader(a, (-328.2, 24.8), (-317.5, 21.5), 'hall crane at its\nlast place, 0.20 m\nfrom the shaft', 2.4)
    for n, (x, y) in SHAFT.items():
        h = SH_/2; draw(a, box(y-h, Z_BOT, y+h, Z_TANK), '#fff7e8', OR, .9, 6); hy = HX_[n][1]; draw(a, box(hy-1.3, HXZ[0], hy+1.3, HXZ[1]), 'w', INK, .8, 7); [line(a, [(hy-1.05+.3*i, HXZ[0]+.25), (hy-1.05+.3*i, HXZ[1]-.25)], GR, .5, 8) for i in range(8)]
        label(a, hy, 41.6, f'RCX-{n}', 2.8, INK, 9)
        lab = f'shaft RCL-{n}\nx {x:.2f}, y {y:.2f}\n1.70 x 1.70 m\nz {Z_BOT:.0f} to +36'; leader(a, (y+(h if n == 'N' else -h), -8), (-317. if n == 'N' else -373., -10), lab, 2.6)
    for t, p, ht in P: line(a, [(q[1], q[2]) for q in p], RED if ht else BL, 1.1, 9)
    for z, m in ((Z_HI, f'hot, z +{Z_HI:.0f}'), (Z_LO, f'cold, z {Z_LO}')): label(a, -353.5, z+2.2, m, 2.3, RED if z > 0 else BL, 10)
    dim(a, (-379.3, 1.5), (-379.3, 38.5), 0, 6)
    for z, m in ((-32, 'floor -32'), (32, 'roof +32'), (36, 'tank floor +36'), (56, 'tank roof +56')): label(a, -312.8, z+.9, m, 2.2, INK, 9)
    # B plan of the hall
    b = s.view(330, 350, 167, 190, -26., -373., 300); s.t(330, 560, 'B  Plan of the hall under the roof, bow up, 1:300', 9.5, w='bold')
    for q in BEAMS: q > -373 and draw(b, box(-26, q-.4, 24, q+.4), '#dfe4e8', GR, .3, 2)
    draw(b, box(-26, -331.3, 24, -327.2), '#fbeec6', OR, .4, 1, ls='--'); label(b, 12, -329.2, 'crane, last place', 2.2, '#8a5a10', 9)
    for n, q in CELLS.items(): draw(b, box(*q), '#f7e2d0', OR, .4, 2, ls='--'); label(b, (max(q[0], -26)+min(q[2], 24))/2, (max(q[1], -373)+q[3])/2, 'cell\n'+n, 2.3, OR, 9)
    draw(b, Point(RC).buffer(17).difference(Point(RC).buffer(13.2)), '#e6eaee', INK, .4, 3); draw(b, Point(RC).buffer(13.2), '#f8f9fa', INK, .4, 3); draw(b, Point(RC).buffer(5.2), '#f6d9d5', RED, .4, 4); label(b, 0, y0, 'reactor', 2.6, RED, 9); label(b, 0, y0-15.1, 'ring walkway at z 0', 2.2, INK, 9)
    for n, (x, y) in SHAFT.items(): draw(b, box(x-.85, y-.85, x+.85, y+.85), '#fff7e8', OR, 1., 7); label(b, x-(6. if n == 'N' else 5.8), y+(.3 if n == 'N' else 0), f'RCL-{n}\nx {x:.2f}\ny {y:.2f}', 2.4, INK, 9)
    for t, p, ht in P: line(b, [(q[0], q[1]) for q in p[:2]], RED if ht else BL, .7, 8)
    # C plan on the tank floor
    c = s.view(512, 350, 167, 190, -26., -373., 300); s.t(512, 560, 'C  Plan on the floor of the tank, z 38, bow up, 1:300', 9.5, w='bold'); draw(c, box(-26, -373, 24, -317), '#e2f2ee', TEAL, .3, 1)
    for q, w in TRUSS: -373 < q < -317 and draw(c, box(-26, q-w, 24, q+w), '#b9cdd6', '#5b7285', .3, 2)
    draw(c, box(TUN.x-TUN.r, -373, TUN.x+TUN.r, -317), 'w', GR, .5, 3); draw(c, Point(TUN.dome[:2]).buffer(8), 'w', GR, .5, 3); label(c, 16.5, -345, 'glass dome', 2.4, GR, 9); label(c, 16.5, -324, 'dry\ntunnel', 2.2, GR, 9); draw(c, Point(RC).buffer(13.2), 'none', INK, .4, 4, ls='--'); label(c, -2, -344, 'reactor below', 2.2, INK, 9)
    for n, (x, y) in HX_.items():
        draw(c, box(x-1.3, y-1.3, x+1.3, y+1.3), 'w', INK, .8, 6); [draw(c, Point(x+i*.65, y+j*.65).buffer(.5), '#f3c99a', INK, .3, 7) for i in (-1, 1) for j in (-1, 1)]; label(c, x-6.2, y, f'RCX-{n}\nx {x:.2f}\ny {y:.2f}', 2.4, INK, 9)
        q = SHAFT[n]; draw(c, box(q[0]-.85, q[1]-.85, q[0]+.85, q[1]+.85), 'none', OR, .8, 8, ls='--')
    # D the shaft
    d = s.view(330, 226, 92, 92, -1.15, -1.15, 25); s.t(330, 330, 'D  Section of shaft RCL-N, 1:25', 9.5, w='bold'); draw(d, box(-.91, -.91, .91, .91).difference(box(-.85, -.85, .85, .85)), '#c8ccd1', INK, .5, 3)
    hot, cold = slots('N')
    for q, col, m in [(q, RED, 'H') for q in hot]+[(q, BL, 'C') for q in cold]:
        i = (hot if m == 'H' else cold).index(q); p = Point(q[0]-SHAFT['N'][0], q[1]-SHAFT['N'][1]); draw(d, p.buffer(DO/2+LAG), '#f7ecd2', GR, .3, 4); draw(d, p.buffer(DO/2).difference(p.buffer(DO/2-WALL)), col, col, .4, 5); label(d, p.x, p.y, f'{i+1}{m}', 2.2, col, 9)
    dim(d, (-.85, -1.04), (.85, -1.04), 0, 5)
    y = s.table(450, 330, [('Free space', 128, 'l'), ('m', 22, 'r'), ('asked', 22, 'r')], [(w, f'{v:.2f}', f'{n:.2f}') for w, v, n in checks()], 7, head='Places, checked by numbers from the ship model')
    from mech_draw import wrap_text
    if words: wrap_text(s, 330, 204, ['#What moved', 'The first design had RCL-N at x 12.5, y -334.6. There the shaft cut the ring walkway, a roof beam and a truss of the tank, and stood 0.25 m from the glass of the tunnel. It now stands to port at y -332.35, between the crane and the roof beam at y -334. Under the tank its pipes go 2.4 m towards the bow, because a truss stands at y -333. RCL-S was free and stays.', '#Pipes', f'In each shaft four hot and four cold pipes, {DO*1e3:.1f} x {WALL*1e3:.0f} mm, 90 mm of insulation. The middle place stays empty. The two outer walls of the shaft are bolted panels, so every weld can be reached.', '#Crane', 'The crane keeps its whole travel. A fixed stop holds it 0.20 m from RCL-N.'], 345)
    s.key([('line', RED, '-', 'Hot water up', 1.4), ('line', BL, '-', 'Cool water down', 1.4), ('line', OR, '-', 'Shaft, fire zone of its own', 1.2), ('#b9cdd6', '#5b7285', None, 'Truss of the tank')], 566)
    s.notes(['#Status', 'Places are checked against the ship model. The model does not have the shafts yet.', '#Not known', 'Cooler in the reactor and how the pipes leave it. That is for the maker.', '#See', 'M-249 heat, sizes and parts. S-132 tank. M-246 cells.'], 500); s.save(pdf)
if __name__ == '__main__':
    import sys; [print(q) for q in checks()]
    for t, p, h in pipes(): print(t, p)
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; load(); p = PdfPages(sys.argv[1]); sheet('M-251', p); p.close()
