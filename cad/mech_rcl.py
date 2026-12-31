"""Places of the reactor cooling after a stop: shafts, eight loops, exchangers in the shield tank, checked against beams, crane, walkway, tunnel and trusses (sheet M-251). mech_decay.py has the heat.   run: python mech_rcl.py out.pdf"""
import math, functools, numpy as np; from sheet import *; from types import SimpleNamespace as N; from shapely.geometry import box, Point, LineString; from shapely import affinity
RC = (0., -344.); SH_ = 1.70; PITCH = .55; DO, WALL, LAG = .1937, .016, .09           # middle of the core; clear side of the square shaft; pipes in it; m of the pipe, its wall, its heat insulation
Z_LO, Z_HI, Z_BOT, Z_ROOF, Z_TANK = -18.5, 21., -37., 32., 36.; Z_FOOT, Z_TOP, Z_BEL = -32., 31.66, (30.80, 31.58)                         # cold and hot leg in the hall, foot of the shaft under the roof of the cistern, roof of the hall, floor of the tank
P_DES, FRAME, WALL_Y = .60, .135, -355.30                                 # MPa abs that shaft, arms and head box stand when a pipe bursts; plate and frames of the shaft; bow face of the wall across the tank, S-151
CIST = {'dump pipe': [(-10., -329.2), (-10., -348.8), (10., -329.2), (10., -348.8)], 'refuge': [(-30., -307.25), (30., -307.25), (-57.2, -354.), (57.2, -354.), (0., -381.66)], 'way out': [(-19.6, -384.), (19.6, -384.)]}      # source/build_cistern.py, source/halls.py
SHAFT = {'N': (-14.25, -332.35), 'S': (12.5, -361.)}; HX_ = {'N': (-14.25, -330.), 'S': (22.9, -360.)}; HXB = 2.6; HXZ = (36.9, 39.56); ZE = 39.83      # middle of shaft and exchanger; side and height of the four bundles
BEAMS = [-374.+10*i for i in range(7)]; TRUSS = [(y, .45) for y in (-381., -375., -369., -363., -357., -333., -327., -321.)]+[(y, .6) for y in (-354., -336., -315.)]
RING = (13.2, 17.); CRANE = (-327.25, -307.75, 2.05); TUN = N(x=16.5, r=2.25, dome=(16.5, -345., 8.))
CELLS = {'A1': (18.15, -351.3, 24.3, -336.7), 'B1': (-24.3, -351.3, -18.15, -336.7), 'A2': (-7.3, -325.85, 7.3, -319.7), 'B2': (-7.3, -368.3, 7.3, -362.15)}
GRID = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]           # places of the eight pipes; the middle stays empty
PLAN = {'N': dict(slot=(7, 6, 2, 4, 0, 5, 3, 1), bun=(3, 2, 1, 0, 0, 3, 2, 1), z=(0, 1, 2, 3, 1, 3, 0, 2), top=(0, 5, 6, 4, 3, 1, 2, 7), fan=(.5, .5, .5, -1, -.5, 0, -1, -1)),
        'S': dict(slot=(3, 5, 6, 7, 0, 1, 2, 4), bun=(0, 2, 1, 3, 2, 1, 0, 3), z=(2, 3, 1, 0, 1, 0, 2, 3), top=(5, 4, 2, 0, 6, 3, 7, 1), fan=(-1.5, -1, -.5, -1, .5, -.5, 1, 1))}      # four hot and four cold pipes: place in the shaft, bundle, level of the leg in the hall, level between hall and tank, place on the reactor. Found by a search for the most room between any two pipes: 0.40 m between their middles
HEAD = {'N1-C': [(-14.8, -332.9, 34.4), (-14.9, -330.65, 34.4)], 'N1-H': [(-13.7, -332.35, 33.45), (-13.7, -331.187, 33.45), (-15.437, -331.187, 33.45)], 'N2-C': [(-14.25, -332.9, 34.35), (-14.25, -330.65, 34.35), (-13.6, -330.65, 34.35)], 'N2-H': [(-13.7, -332.9, 34.35), (-13.063, -332.9, 34.35), (-13.063, -331.187, 34.35)], 'N3-C': [(-14.8, -332.35, 33.9), (-14.9, -329.35, 33.9)], 'N3-H': [(-14.25, -331.8, 32.6), (-14.25, -328.813, 32.6), (-15.437, -328.813, 32.6)], 'N4-C': [(-14.8, -331.8, 33.0), (-13.6, -331.8, 33.0), (-13.6, -329.35, 33.0)], 'N4-H': [(-13.7, -331.8, 32.6), (-13.7, -328.813, 32.6), (-13.063, -328.813, 32.6)], 'S1-C': [(13.05, -361.55, 34.35), (13.05, -360.65, 34.35), (22.25, -360.65, 34.35)], 'S1-H': [(11.95, -361.0, 33.45), (21.713, -361.187, 33.45)], 'S2-C': [(12.5, -361.55, 33.95), (12.5, -360.65, 33.95), (23.55, -360.65, 33.95)], 'S2-H': [(12.5, -360.45, 33.0), (24.087, -360.45, 33.0), (24.087, -361.187, 33.0)], 'S3-C': [(11.95, -361.55, 34.0), (11.95, -359.35, 34.0), (22.25, -359.35, 34.0)], 'S3-H': [(11.95, -360.45, 33.15), (11.95, -358.813, 33.15), (21.713, -358.813, 33.15)], 'S4-C': [(13.05, -361.0, 32.6), (23.55, -361.0, 32.6), (23.55, -359.35, 32.6)], 'S4-H': [(13.05, -360.45, 32.6), (13.05, -358.813, 32.6), (24.087, -358.813, 32.6)]}      # way of every pipe through the head box, z 32 to 36: 3D CAD set, cad/equipment/rcl_pipes.py, 175928f
CUSH = {'N1': (1, [(-15.44, -331.19, 33.6), (-15.44, -331.19, 32.6), (-15.44, -330.9, 32.6), (-16.0, -330.9, 32.6), (-16.0, -330.9, 32.55), (-16.3, -330.9, 32.55)]), 'N2': (2, [(-13.06, -331.19, 34.7), (-13.06, -330.9, 34.7), (-16.0, -330.9, 34.7), (-16.0, -330.9, 33.95), (-16.3, -330.9, 33.95)]), 'N3': (4, [(-15.44, -328.81, 33.95), (-15.44, -329.1, 33.95), (-16.0, -329.1, 33.95), (-16.3, -329.1, 33.95)]), 'N4': (3, [(-13.7, -329.11, 32.6), (-13.7, -329.11, 32.3), (-16.0, -329.1, 32.3), (-16.0, -329.1, 32.55), (-16.3, -329.1, 32.55)]), 'S1': (2, [(21.71, -361.19, 33.9), (21.71, -361.19, 33.95), (21.71, -361.55, 33.95), (25.6, -361.55, 33.95), (25.6, -361.0, 33.95), (26.4, -361.0, 33.95)]), 'S2': (1, [(24.09, -360.97, 33.0), (24.09, -360.97, 32.6), (25.6, -360.95, 32.6), (25.6, -361.0, 32.6), (25.6, -361.0, 32.55), (26.4, -361.0, 32.55)]), 'S3': (3, [(21.71, -358.81, 33.5), (21.71, -359.75, 33.5), (25.6, -359.75, 33.5), (25.6, -359.0, 33.5), (25.6, -359.0, 32.55), (26.4, -359.0, 32.55)]), 'S4': (4, [(24.09, -358.81, 33.95), (24.09, -358.95, 33.95), (25.6, -358.95, 33.95), (25.6, -359.0, 33.95), (26.4, -359.0, 33.95)])}      # DN50 from the hot pipe of a loop to its gas cushion: vessel 1 to 4, points. At least 20 mm stay beyond the 50 mm of insulation of both
CD, CLAG = .0603, .05
def cushion(): return [(f'RCV-{k}', v, P) for k, (v, P) in CUSH.items()]
def write(): write_csv('M_rcv_cad', ['loop', 'vessel', 'point', 'x', 'y', 'z'], [(t, f'RCV-{t[4]}{v}', i+1, *(f'{q:.3f}' for q in p)) for t, v, P in cushion() for i, p in enumerate(P)])
@functools.lru_cache(None)
def pipes():
    """[(tag, pts, hot)] from the shell of the reactor (r 13.2) to the bundle in the tank, ship metres"""
    o = []
    for g in 'NS':
        x, y = SHAFT[g]; u = np.subtract((x, y), RC); u = u/np.linalg.norm(u); n = np.array((-u[1], u[0])); hx, hy = HX_[g]; q = PLAN[g]
        for j in range(8):
            ht = j < 4; gx, gy = GRID[q['slot'][j]]; P = (x+gx*PITCH, y+gy*PITCH); a = np.add(RC, u*13.2)+n*q['fan'][j]*.6; z = (Z_HI-.8 if ht else Z_LO-.8)+.6*q['z'][j]; b = q['bun'][j]; sx, sy = (1 if b & 1 else -1), (1 if b & 2 else -1); t = f'{g}{b+1}-{"H" if ht else "C"}'; top = HEAD[t]; e = top[-1]; p = []
            for v in ((*a, z), (*P, z), *top, *(((*e[:2], ZE), (hx+sx*.65, hy+sy*.65, ZE)) if ht else ((*e[:2], HXZ[0]-.4),))):
                v = tuple(round(float(w), 3) for w in v)
                if not p or math.dist(v, p[-1]) > .02: p.append(v)
            o.append((f'RCL-{t}', p, ht))
    return o
def slots(g): o = [(q[1][0], q[1][1]) for t, q, h in pipes() if t[4] == g]; return o[:4], o[4:]
def gap(a, b): return max(a[0]-b[2], b[0]-a[2], a[1]-b[3], b[1]-a[3])
@functools.lru_cache(None)
def checks():
    """[(what, m free, m asked)]"""
    o = []
    for g, (x, y) in SHAFT.items():
        h = SH_/2; b = (x-h, y-h, x+h, y+h); hx, hy = HX_[g]; e = (hx-HXB/2, hy-HXB/2, hx+HXB/2, hy+HXB/2); near = math.hypot(max(b[0]-0, 0-b[2], 0), max(b[1]-RC[1], RC[1]-b[3], 0))
        o += [(f'RCL-{g}: shaft to the ring walkway', near-RING[1]-.03*2**.5, .1), (f'RCL-{g}: frames of the shaft to the roof beams of the hall', min(max(b[1]-(q+.4), q-.4-b[3]) for q in BEAMS)-FRAME, .25), (f'RCL-{g}: frames of the shaft to the crane at its fixed stop', max(b[1]-(CRANE[1]+CRANE[2]), CRANE[0]-CRANE[2]-b[3])-FRAME, 2.),
              (f'RCL-{g}: exchanger to the trusses of the tank', min(max(e[1]-(q+w), q-w-e[3]) for q, w in TRUSS), .5), (f'RCL-{g}: exchanger to the wall across the tank', max(e[1]-WALL_Y, WALL_Y-1.06-e[3]), 1.), (f'RCL-{g}: exchanger to the glass of the tunnel', max(TUN.x-TUN.r-e[2], e[0]-TUN.x-TUN.r), 1.), (f'RCL-{g}: exchanger to the glass dome', math.hypot(max(TUN.dome[0]-e[2], e[0]-TUN.dome[0], 0), max(e[1]-TUN.dome[1], TUN.dome[1]-e[3], 0))-TUN.dome[2], 1.),
              (f'RCL-{g}: shaft to the nearest generator cell, in plan', min(gap(b, q) for q in CELLS.values()), 1.), (f'RCL-{g}: 15 MPa pipe to the nearest sodium pipe', sodium(g)[0], 5.), (f'Foot {g} to the nearest dump pipe of the cistern, middle to middle', min(math.dist((x, y), q) for q in CIST['dump pipe']), 4.), (f'Foot {g} to the nearest refuge or way out of the cistern', min(math.dist((x, y), q) for k in ('refuge', 'way out') for q in CIST[k]), 10.)]
    o.append(('One foot in the cistern to the other', math.dist(*SHAFT.values()), 20.)); return o
@functools.lru_cache(None)
def sodium(g):
    """(m free, loop, sodium pipe) at the nearest place"""
    import mech_lines as LI; a = lambda v: np.array(v, float); return min((float(LI.seg(a(p), a(q), a(u), a(v)))-DO/2-e/2, t, n) for t, P, h in pipes() if t[4] == g for n, m, Q, e in LI.pipes() if m[:6] == 'sodium' for p, q in zip(P, P[1:]) for u, v in zip(Q, Q[1:]))
def sheet(no, pdf, words=True):
    s = Sheet(no, 'Reactor cooling after a stop: shafts and loops', '1:250, 1:300, 1:25', 'Two shafts on opposite sides, four closed loops in each. Places checked against the ship', where=(0, box(-20, -365, 5, -325)))
    RED, BL, TEAL, OR, GR = '#b3261e', '#1f5f99', '#2b8a78', '#c7761a', '#6b7680'; P = pipes(); y0 = RC[1]
    # A true section along the ship
    a = s.view(24, 160, 288, 380, -381., -38.6, 250); s.t(26, 560, 'A  Section along the ship at the two shafts, seen from starboard, bow to the right, 1:250', 9.5, w='bold')
    draw(a, box(-381, 36, -309, 54.8), '#d3ece7', TEAL, .4, 1); label(a, -345, 49, 'shield tank, 167,170 t of water\nwater up to 54.8', 2.8, TEAL, 9); line(a, [(-381, 36), (-309, 36)], INK, 1.6, 4); line(a, [(-381, 56), (-309, 56)], INK, 1.2, 4); line(a, [(-381, 32), (-309, 32)], INK, 1.2, 4); line(a, [(-381, -32), (-309, -32)], INK, 1.4, 4); line(a, [(-381, -36), (-309, -36)], INK, 1.2, 4); label(a, -368, -37.4, 'empty cistern', 2.2, GR, 9); draw(a, box(WALL_Y-1.06, 36, WALL_Y, 56), INK, INK, .3, 3); label(a, WALL_Y-.5, 52.3, 'wall\nS-151', 2.2, INK, 9)
    for q, w in TRUSS: draw(a, box(q-w, 36, q+w, 55.6), '#b9cdd6', '#5b7285', .3, 2)
    for q in BEAMS: draw(a, box(q-.4, 28.6, q+.4, 31.8), '#aab4bd', INK, .3, 5)
    draw(a, box(y0-13.2, -31.4, y0+13.2, 28.6), '#eef1f4', INK, .5, 2); draw(a, box(y0-5.2, -20, y0+5.2, 22), '#f6d9d5', RED, .4, 3); label(a, y0, 2, 'reactor\ncore and cooler\nby its maker', 2.8, RED, 9)
    for k in (1, -1): draw(a, box(*(lambda p, q: (p, -.3, q, 0))(*sorted((y0+k*13.2, y0+k*17.)))), GR, INK, .3, 6); line(a, [(y0+k*17, 0), (y0+k*17, 2)], INK, .8, 6)
    leader(a, (y0+15.5, 0), (-317, 4.5), 'ring walkway\nr 13.2 to 17', 2.4); draw(a, box(CRANE[0]-2.05, 24.6, CRANE[0]+2.05, 26.8), '#f3d27a', INK, .5, 4); line(a, [(CRANE[0]-2.05, 22.4), (CRANE[0]-2.05, 28)], OR, .8, 6, '--'); leader(a, (CRANE[0]+1., 24.8), (-317.5, 21.5), 'hall crane at its\nfixed stop, 2.07 m\nfrom the shaft', 2.4)
    for n, (x, y) in SHAFT.items():
        h = SH_/2; draw(a, box(y-h, Z_BOT, y+h, Z_TANK), '#fff7e8', OR, .9, 6); hy = HX_[n][1]; draw(a, box(hy-1.3, HXZ[0], hy+1.3, HXZ[1]), 'w', INK, .8, 7); [line(a, [(hy-1.05+.3*i, HXZ[0]+.25), (hy-1.05+.3*i, HXZ[1]-.25)], GR, .5, 8) for i in range(8)]
        label(a, hy, 41.6, f'RCX-{n}', 2.8, INK, 9)
        lab = f'shaft RCL-{n}\nx {x:.2f}, y {y:.2f}\n1.70 x 1.70 m\nz {Z_BOT:.0f} to +36\nopen only at its foot'; leader(a, (y+(h if n == 'N' else -h), -8), (-317. if n == 'N' else -373., -10), lab, 2.6)
    for t, p, ht in P: line(a, [(q[1], q[2]) for q in p], RED if ht else BL, 1.1, 9)
    for z, m in ((Z_HI, f'hot, z +{Z_HI:.0f}'), (Z_LO, f'cold, z {Z_LO}')): label(a, -353.5, z+2.2, m, 2.3, RED if z > 0 else BL, 10)
    dim(a, (-379.3, 1.5), (-379.3, 38.5), 0, 6)
    for z, m in ((-32, 'floor -32'), (32, 'roof +32'), (36, 'tank floor +36'), (56, 'tank roof +56')): label(a, -312.8, z+.9, m, 2.2, INK, 9)
    # B plan of the hall
    b = s.view(330, 350, 167, 190, -26., -373., 300); s.t(330, 560, 'B  Plan of the hall under the roof, bow up, 1:300', 9.5, w='bold')
    for q in BEAMS: q > -373 and draw(b, box(-26, q-.4, 24, q+.4), '#dfe4e8', GR, .3, 2)
    draw(b, box(-26, CRANE[0]-2.05, 24, CRANE[0]+2.05), '#fbeec6', OR, .4, 1, ls='--'); label(b, 16, CRANE[0], 'crane at its stop', 2.2, '#8a5a10', 9)
    for n, q in CELLS.items(): draw(b, box(*q), '#f7e2d0', OR, .4, 2, ls='--'); label(b, (max(q[0], -26)+min(q[2], 24))/2, (max(q[1], -373)+q[3])/2, 'cell\n'+n, 2.3, OR, 9)
    draw(b, Point(RC).buffer(17).difference(Point(RC).buffer(13.2)), '#e6eaee', INK, .4, 3); draw(b, Point(RC).buffer(13.2), '#f8f9fa', INK, .4, 3); draw(b, Point(RC).buffer(5.2), '#f6d9d5', RED, .4, 4); label(b, 0, y0, 'reactor', 2.6, RED, 9); label(b, 0, y0-15.1, 'ring walkway at z 0', 2.2, INK, 9)
    for n, (x, y) in SHAFT.items(): draw(b, box(x-.85, y-.85, x+.85, y+.85), '#fff7e8', OR, 1., 7); label(b, x+(-6. if n == 'N' else 6.2), y+(.3 if n == 'N' else 0), f'RCL-{n}\nx {x:.2f}\ny {y:.2f}', 2.4, INK, 9)
    for t, p, ht in P: line(b, [(q[0], q[1]) for q in p[:2]], RED if ht else BL, .7, 8)
    # C plan on the tank floor
    c = s.view(512, 350, 167, 190, -22., -373., 300); s.t(512, 560, 'C  Plan on the floor of the tank, z 38, bow up, 1:300', 9.5, w='bold'); draw(c, box(-22, -373, 28, -317), '#e2f2ee', TEAL, .3, 1)
    for q, w in TRUSS: -373 < q < -317 and draw(c, box(-22, q-w, 28, q+w), '#b9cdd6', '#5b7285', .3, 2)
    draw(c, box(TUN.x-TUN.r, -373, TUN.x+TUN.r, -317), 'w', GR, .5, 3); draw(c, Point(TUN.dome[:2]).buffer(8), 'w', GR, .5, 3); label(c, 16.5, -345, 'glass dome', 2.4, GR, 9); label(c, 16.5, -324, 'dry\ntunnel', 2.2, GR, 9); draw(c, box(-22, WALL_Y-1.06, 14.2, WALL_Y), INK, INK, .3, 4); draw(c, box(18.8, WALL_Y-1.06, 28, WALL_Y), INK, INK, .3, 4); label(c, -13, WALL_Y-2.2, 'wall across the tank', 2.2, INK, 9); draw(c, Point(RC).buffer(13.2), 'none', INK, .4, 4, ls='--'); label(c, -2, -344, 'reactor below', 2.2, INK, 9)
    for n, (x, y) in HX_.items():
        draw(c, box(x-1.3, y-1.3, x+1.3, y+1.3), 'w', INK, .8, 6); [draw(c, Point(x+i*.65, y+j*.65).buffer(.5), '#f3c99a', INK, .3, 7) for i in (-1, 1) for j in (-1, 1)]; label(c, *((x-4.9, y+.3) if n == 'N' else (x+.4, y+3.4)), f'RCX-{n}\nx {x:.2f}\ny {y:.2f}', 2.4, INK, 9)
        q = SHAFT[n]; draw(c, box(q[0]-.85, q[1]-.85, q[0]+.85, q[1]+.85), 'none', OR, .8, 8, ls='--')
    # D the shaft
    d = s.view(330, 228, 92, 92, -1.15, -1.15, 25); s.t(330, 330, 'D  Section of shaft RCL-N, 1:25', 9.5, w='bold'); draw(d, box(-.985, -.985, .985, .985).difference(box(-.865, -.865, .865, .865)), '#e4e8eb', INK, .3, 3); draw(d, box(-.865, -.865, .865, .865).difference(box(-.85, -.85, .85, .85)), INK, INK, .3, 4)
    hot, cold = slots('N')
    for q, col, m in [(q, RED, 'H') for q in hot]+[(q, BL, 'C') for q in cold]:
        i = (hot if m == 'H' else cold).index(q); p = Point(q[0]-SHAFT['N'][0], q[1]-SHAFT['N'][1]); draw(d, p.buffer(DO/2+LAG), '#f7ecd2', GR, .3, 4); draw(d, p.buffer(DO/2).difference(p.buffer(DO/2-WALL)), col, col, .4, 5); label(d, p.x, p.y, f'{i+1}{m}', 2.2, col, 9)
    dim(d, (-.85, -1.04), (.85, -1.04), 0, 5)
    y = s.table(450, 330, [('Free space', 128, 'l'), ('m', 22, 'r'), ('asked', 22, 'r')], [(w, f'{v:.2f}', f'{n:.2f}') for w, v, n in checks()], 7, head='Places, checked by numbers from the ship model')
    from mech_draw import wrap_text
    for n, (x, y) in SHAFT.items():
        h = HX_[n]; X0, X1 = sorted((x, h[0])); draw(c, box(X0-1.45, min(y, h[1])-1.35, X1+1.45, max(y, h[1])+1.45), 'none', TEAL, .7, 5); draw(a, box(min(y, h[1])-1.35, 32.05, max(y, h[1])+1.45, 35.95), 'none', TEAL, .7, 10)
    for g, k in (('N', 1), ('S', -1)):      # arms round the open legs
        for z in (Z_HI, Z_LO): draw(a, box(*(lambda p, q: (p, z-1.2, q, z+1.3))(*sorted((y0+k*(9.0 if g == 'N' else 10.6), SHAFT[g][1]-k*.85)))), 'none', OR, .6, 8)
    draw(b, Polygon([(-9.3, -334.7), (-10.8, -336.7), (-15.1, -333.2), (-13.4, -331.5)]), 'none', OR, .6, 8)
    yt = s.table(330, 216, [('One event', 74, 'l'), ('RCL-N, port', 74, 'l'), ('RCL-S, starboard', 74, 'l'), ('What keeps a group alive', 122, 'l')], [
        ('Cell B1 bursts', 'gas of 110 degC, below 0.5 kPa', 'behind the reactor', 'both: steel shafts and arms are made for 500 kPa from inside'), ('Cell B2 or A2 bursts', 'A2: 8 m away', 'B2: 4.35 m away', 'the other one; B2 is 29 m from RCL-N'), ('Sodium burns in the hall', 'shaft and arms 2 h fire', 'shaft and arms 2 h fire', 'both: hall air, about 150 degC, is cooler than the loops'),
        ('Crane drops its load', 'stop 2.07 m away', 'out of reach, 31 m', 'both; crane locked while the reactor is hot'), ('15 MPa pipe breaks in a shaft', 'lost, at worst all four', 'untouched', 'the other shaft, 39 m away; steam and water go into the empty cistern'), ('Hit on the port hull', 'may be lost', 'behind reactor and 27 m further', 'RCL-S. With both to port: none was sure'),
        ('Tank floor leaks at a shaft', 'head box holds it', 'head box holds it', 'both'), ('Tank floor tears open, 0.1 m2', 'the forward half runs dry', 'the aft half runs dry', 'the other one: wall S-151 keeps its water')], 6.6, head='What one event can do to the two groups')
    if words: wrap_text(s, 330, yt-9, ['#Places', 'RCL-N: at x 12.5, y -334.6 it cut walkway, roof beam and truss. RCL-S: moved from port to starboard, so that no hit from one side reaches both; its pipes go 10 m further to pass under the glass tunnel.', '#Legs in the hall', 'From shaft to reactor, 4 to 7 m at z +21 and -18.5: closed steel arms, open to the shaft, 15 mm with frames, 2 h fire; 20 mm on the side of the steam pipes at z -13.', '#Tank floor', f'Each pipe passes the floor in a welded sleeve with a gap that drains to a drip sensor. Below stands a head box, z 32 to 36, watertight for 230 kPa, with the same sleeves in its floor. If a sleeve leaks, the box fills and the water stops there.'], 345, 8.2, low=18)
    wrap_text(s, 24, 146, ['#Crane', 'A fixed stop keeps the middle of the crane at y -327.25 or further to the bow, 2.0 m less than today. It still reaches cell A2. While the reactor runs or is hot the crane stands at its bow end, y -307.75, locked, without a load.', '#If a 15 MPa pipe bursts', f'Up to 3.8 t of water and steam fill the shaft: at most 0.50 MPa, made for {P_DES:.2f}. The only way out is the foot, 1.70 x 1.70, straight down into the empty cistern: +1.6 kPa in 115,200 m3. Two leaves shut the foot. They open downwards only, at 5 kPa, and weights shut them again. So the air of hall and cistern stay apart, and hot coolant in the cistern cannot rise into a shaft. The water runs to the sump of the cistern. The burst pushes the shaft up with 1.8 MN for less than 2 s, and the floor of the cistern down with the same.', '#Water and sodium', f'Nearest: {sodium("N")[0]:.1f} m (N) and {sodium("S")[0]:.1f} m (S), both inside a cell; between them the steel shaft, hall air and the wall of the cell. No jet and no drain goes toward a cell or a tray.', '#Cistern', 'Locked, nobody in it while the reactor runs or is hot. No foot over dump pipes, ways or refuges, see the table.'], 284, 8., low=18)
    s.key([('line', RED, '-', 'Hot water up', 1.4), ('line', BL, '-', 'Cool water down', 1.4), ('line', OR, '-', 'Shaft, fire zone of its own', 1.2), ('#b9cdd6', '#5b7285', None, 'Truss of the tank')], 566)
    s.notes(['#Status', 'Places are checked against the ship model. The model does not have the shafts yet. One decoration on the tank floor at (25.3, -360) comes close, and a brick arch of the cistern at x -15 is in the way of foot N.', '#Not known', 'Cooler in the reactor and how the pipes leave it. That is for the maker.', '#Pressure sum', 'By hand: all in one room, both ends of the broken pipe blow. Not a pipe program.', '#See', 'M-249 heat, sizes and parts. M-255 tank in two halves. S-151 wall. schedules/M_rcl_cad.csv.'], 500); s.save(pdf)
if __name__ == '__main__':
    import sys; [print(q) for q in checks()]
    for t, p, h in pipes(): print(t, p)
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; load(); p = PdfPages(sys.argv[1]); sheet('M-251', p); p.close()
