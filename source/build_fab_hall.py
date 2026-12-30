"""The fabrication hall: 94 x 37 x 20 m above the main corridor, where hull plates are melted, rolled, pressed, milled and welded. Same origin, axes and deck grid as the shell.
Writes interior_fab.glb, its collider and hall_fab.json.   usage: python build_fab_hall.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin
from vehicles import prism, out
H = halls.FAB; X, YA, YB, F, C, P0, PX0, PX1, WY = (H[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'pit', 'px0', 'px1', 'way_y')); PA, PB = H['py']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); CONC = (.60, .60, .57); SKYB = (.12, .32, .50); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); MGRN = (.16, .30, .22); LGRN = (.36, .50, .40); BARE = (.52, .54, .57); HULLW = (.80, .79, .74)
sh, pr = [Sec('Fab_'+n) for n in ('Shell', 'Props')]; ITEMS = []; SOCK = []; R.seed(22); XV, YV = V((1, 0, 0)), V((0, 1, 0))
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def paint(x0, y0, x1, y1, c=YEL, k=.010, z=F): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z+k, PAINT, c)
def ftxt(t, size, x, y, c=YEL, r=(1, 0, 0), z=F): text(pr, t, size, (x, y, z+.014), r, UP.cross(V(r)), PAINT, c, 2)
def put(x, y, z, a, fn): place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
def move(name, s, p, parent=None, a=None): ITEMS.append((name, s, M.Translation(V(p)) @ (a or M()), parent))
SOUTH, NORTH, EAST, WEST = (0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0)
RIGHT = {SOUTH: (1, 0, 0), NORTH: (-1, 0, 0), EAST: (0, 1, 0), WEST: (0, -1, 0)}                     # which way writing runs on a face that looks that way
def sign(s, o, n, w, h, lines, bg=NAVY, c=WHT, d=.08):
    """board facing n; lines = (words, size, height above the middle[, colour])"""
    o, n_ = V(o), V(n); r = V(RIGHT[n]); box(s, o, V([abs(e) for e in r])*w+V([abs(e) for e in n_])*d+UP*h, PAINT, bg, .015)
    for l in lines: text(s, l[0], l[1], o+n_*(d/2+.012)+UP*l[2], r, UP, PAINT, l[3] if len(l) > 3 else c, 2)

# ------------------------------------------------------------------ SHELL
LV = [(F, .3, MECH, DARK), (F+.9, .3, PAINT, YEL), (F+1.15, .1, HULL, LGRN), (F+4, .1, HULL, CREAM), (F+9, .1, PAINT, ORANGE), (F+9.4, .1, HULL, shade(CREAM, .82)), (F+15, .1, MECH, GREY), (C, .1, HULL, GREY)]
def wall(o, t, n, L, m):
    o, t, n = V(o), V(t), V(n); w = L/m; at = lambda u, d, z: o+t*u+n*d+UP*z; a, k = V([abs(e) for e in t]), V([abs(e) for e in n])
    fc(col, [at(0, 0, F), at(L, 0, F), at(L, 0, C), at(0, 0, C)], n, HULL, OFF)
    for i in range(m):
        q = R.uniform(.93, 1.05)
        for j, (z, d, mat, c) in enumerate(LV[:-1]): fc(sh, [at(w*i, d, z), at(w*i+w, d, z), at(w*i+w, d, LV[j+1][0]), at(w*i, d, LV[j+1][0])], n, mat, shade(c, q))
        fc(sh, [at(w*i, .3, F+1.15), at(w*i+w, .3, F+1.15), at(w*i+w, .1, F+1.15), at(w*i, .1, F+1.15)], UP, PAINT, YEL)
        if R.random() < .6: box(sh, at((i+.5)*w, .16, F+R.uniform(11.5, 13)), a*R.uniform(2, 4)+k*.16+UP*R.uniform(1.2, 2.2), HULL, shade(CREAM, R.uniform(.6, .9)), .05)
    for i in range(m+1): u = i*w; box(sh, at(u, .4, (F+C)/2), a*.9+k*.8+UP*(C-F), HULL, GREY, .08); box(col, at(u, .4, F+4), a*.9+k*.8+UP*8); box(sh, at(u, .82, F+7), a*.18+k*.07+UP*3, BAY)
gx = sorted({-X, X, -PX1, -PX0, PX0, PX1}|{round(-X+94*i/20, 2) for i in range(21)}); gy = sorted({YA, YB, PA, PB}|{YA+37*i/8 for i in range(9)}); pit = lambda x, y: PX0 < abs(x) < PX1 and PA < y < PB
for x0, x1 in zip(gx, gx[1:]):
    for y0, y1 in zip(gy, gy[1:]):
        if not pit((x0+x1)/2, (y0+y1)/2): quad(sh, x0, y0, x1, y1, F, FLOOR, shade(CONC, R.uniform(.86, 1.04)))
    for y0, y1 in ((YA, (YA+YB)/2), ((YA+YB)/2, YB)): fc(sh, [(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], -UP, HULL if R.random() < .7 else MECH, shade(STEEL, R.uniform(.45, .62)))
for x0, x1, y0, y1 in ((-X, X, YA, PA), (-X, X, PB, YB), (-X, -PX1, PA, PB), (PX1, X, PA, PB), (-PX0, PX0, PA, PB)): col.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)])
wall((-X, YA, 0), XV, YV, 94, 9); wall((-X, YB, 0), XV, -YV, 94, 9); wall((-X, YA, 0), YV, XV, 37, 4); wall((X, YA, 0), YV, -XV, 37, 4)
BX = [-X+94*i/9 for i in range(1, 9)]
for x in BX:                                                                                 # roof trusses across the hall, lamps between them
    for z in (C-.3, C-2.2): box(sh, (x, (YA+YB)/2, z), (.5, 37, .32), HULL, GREY)
    for k in range(12): a, b = YA+37*k/12, YA+37*(k+1)/12; cyl(sh, (x, a, C-2.1 if k % 2 else C-.4), (x, b, C-.4 if k % 2 else C-2.1), .1, None, 5, HULL, GREY, False)
for x0, x1 in zip([-X]+BX, BX+[X]):
    for y in (160.5, 172.5, 184.5): box(sh, ((x0+x1)/2, y, C-.6), (1.3, 6, .5), HULL, DARK, .1); box(sh, ((x0+x1)/2, y, C-.89), (.9, 5.5, .1), BAY)
for y, r, c in ((YA+2.4, .5, ORANGE), (YA+3.6, .3, TEAL), (YB-2.4, .4, CREAM), (178.2, .25, STEEL)): cyl(sh, (-X, y, C-2.9), (X, y, C-2.9), r, None, 12, HULL, c, False); [cyl(sh, (x-.1, y, C-2.9), (x+.1, y, C-2.9), r*1.15, None, 12, MECH, STEEL) for x in BX]
# the two entry pits, on the level of the main corridor
for sx in (1, -1):
    a, b = sx*PX0, sx*PX1; x0, x1 = min(a, b), max(a, b)
    for i in range(4):
        for j in range(5): quad(sh, x0+4*i, PA+(PB-PA)*j/5, x0+4*i+4, PA+(PB-PA)*(j+1)/5, P0, FLOOR, shade(CONC, R.uniform(.62, .72)))
    col.face([(x0, PA, P0), (x1, PA, P0), (x1, PB, P0), (x0, PB, P0)])
    for p, q, n in (((x0, PA), (x1, PA), YV), ((x0, PB), (x1, PB), -YV), ((b, PA), (b, PB), -XV*sx)):
        for z0, z1, m_, c in ((P0, .8, MECH, DARK), (.8, 3.2, HULL, SKYB if sx > 0 else shade(ORANGE, .8)), (3.2, F, PAINT, YEL)): fc(sh, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], n, m_, c)
        fc(col, [(*p, P0), (*q, P0), (*q, F), (*p, F)], n, HULL, OFF)
    for y0, y1, z0, z1 in ((PA, WY-.96, P0, F), (WY+.96, PB, P0, F), (WY-.96, WY+.96, 2.6, F)):    # wall with the way in
        for u, v, m_, c in ((P0, .8, MECH, DARK), (.8, 3.2, HULL, SKYB if sx > 0 else shade(ORANGE, .8)), (3.2, F, PAINT, YEL)):
            u = max(u, z0)
            if u < v: fc(sh, [(a, y0, u), (a, y1, u), (a, y1, v), (a, y0, v)], XV*sx, m_, c)
        fc(col, [(a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0, z1)], XV*sx, HULL, OFF)
    fc(sh, [(a-sx*.34, WY-.96, P0+.002), (a+sx*.3, WY-.96, P0+.002), (a+sx*.3, WY+.96, P0+.002), (a-sx*.34, WY+.96, P0+.002)], UP, FLOOR, STEEL); fc(col, [(a-sx*.34, WY-.96, P0), (a+sx*.02, WY-.96, P0), (a+sx*.02, WY+.96, P0), (a-sx*.34, WY+.96, P0)], UP, HULL, OFF)
    for u, v, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(sh, (a+sx*.05, WY+(u+v)/2, P0+(z0+z1)/2), (.7, v-u, z1-z0), PAINT, OCH)
    n = EAST if sx > 0 else WEST; sign(sh, (a+sx*.12, WY, 3.42), n, 3.6, .6, [('MAIN CORRIDOR', .26, .06), ('GOGGLES OFF.  WASH HANDS', .11, -.19, YEL)]); sign(sh, (a+sx*.06, WY-4.6, 2.1), n, 3.4, .9, [('DECK 23', .5, .08), ('SHOP FLOOR: UP THE STAIRS', .12, -.3, YEL)], NAVY, WHT, .06)
    s0, s1 = sorted((sx*18.45, sx*19.85))
    for ya, yb in ((PB-7.2, PB), (PA+7.2, PA)): flight(sh, s0, s1, ya, yb, P0, F); solid(sh, (s0-.02, min(yb, yb-math.copysign(3.4, yb-ya)), P0), (s1+.02, max(yb, yb-math.copysign(3.4, yb-ya)), P0+1.6), HULL, GREY)
    e = sorted((a, sx*18.3)); [rail(sh, (e[0], y, F), (e[1], y, F)) for y in (PA-.06, PB+.06)]; [rail(sh, (x-.06*(1 if x == x0 else -1), PA, F), (x-.06*(1 if x == x0 else -1), PB, F)) for x in (x0, x1)]
    for y in (PA+.4, PB-.4): [box(sh, (sx*x, y, 3.0), (2, .12, .16), BAY) for x in (7, 14)]
# big shutter to the spine railway, closed
box(sh, (0, YA+.35, F+4.6), (12.4, .5, 9.2), HULL, GREY, .1)
for k in (-1, 1):
    box(sh, (k*2.78, YA+.72, F+4.2), (5.5, .3, 8.3), HULL, SKYB, .06); [box(sh, (k*2.78, YA+.9, F+z), (5.3, .12, .3), PAINT, shade(SKYB, .6), .03) for z in (1.4, 3.6, 5.8, 7.8)]
    for i in range(7): p = [(k*(.05+.8*i), YA+.875, F+.1), (k*(.45+.8*i), YA+.875, F+.1), (k*(.75+.8*i), YA+.875, F+.7), (k*(.35+.8*i), YA+.875, F+.7)]; fc(sh, p, YV, PAINT, YEL)
    solid(sh, (k*5.7, YA, F), (k*6.6, YA+1.2, F+9.2), HULL, YEL, .06); [box(sh, (k*6.15, YA+1.21, F+.8+1.2*i), (.7, .03, .5), PAINT, BLK) for i in range(7)]; box(sh, (k*6.15, YA+1.3, F+8.9), (.3, .3, .3), RED)
box(col, (0, YA+.5, F+4), (13, .8, 8)); sign(sh, (0, YA+.8, F+10.3), NORTH, 13, 1.7, [('SPINE RAILWAY', .95, .2, YEL), ('PLATES OUT.  NO PASSENGERS, NO EXCEPTIONS, NO, NOT EVEN YOU', .24, -.55)])

# ------------------------------------------------------------------ FLOOR LINES
for y in (158.9, 182.0): paint(-20 if y > 170 else -34, y, 20 if y > 170 else 40, y+.12, WHT)
for x in range(-32, 40, 4): paint(x, 156.4, x+2, 156.55)
ftxt('MIND THE CRANES', .6, 0, 160.6, WHT, (-1, 0, 0)); ftxt('IT IS NOT A SLIDE', .32, 0, 164.4, YEL, (-1, 0, 0))
def hazard(x0, y0, x1, y1, w=.4, z=F):
    for a, b, c, d in ((x0, y0, x1, y0+w), (x0, y1-w, x1, y1), (x0, y0+w, x0+w, y1-w), (x1-w, y0+w, x1, y1-w)):
        n = max(1, round(max(c-a, d-b)/.9)); lx = c-a > d-b
        for i in range(n): u, v = i/n, (i+1)/n; paint(*((lerp(a, c, u), b, lerp(a, c, v), d) if lx else (a, lerp(b, d, u), c, lerp(b, d, v))), YEL if i % 2 else BLK, .008, z)

# ------------------------------------------------------------------ PORT: FURNACE AND ROLLING MILL
fx, fy = -40., 184.6
hazard(-45.6, 156.2, -34.4, 180.2); [rail(pr, a, b) for a, b in (((-34.3, 156.2, F), (-34.3, 180.2, F)), ((-45.6, 156.1, F), (-34.3, 156.1, F)))]
lathe(pr, (fx, fy, F), [(3.9, 0), (3.9, .5), (3.3, .8), (3.5, 1.4), (3.5, 5.0), (3.7, 5.1), (3.7, 5.6), (3.2, 5.7), (2.4, 6.6), (.9, 7.1), (0, 7.1)], 32, HULL, GREY, True, True)
for z, r in ((1.5, 3.55), (3.2, 3.55), (4.9, 3.6)): ring(pr, (fx, fy, F), r-.1, r+.12, z, z+.25, 32, PAINT, shade(ORANGE, .8), .05)
for i in range(24): a = 2*math.pi*i/24; d = V((math.cos(a), math.sin(a), 0)); abs(d.y+1) > .12 and cyl(pr, V((fx, fy, F+1.4))+d*3.58, V((fx, fy, F+5))+d*3.58, .09, None, 6, MECH, STEEL)
box(pr, (fx, fy-3.55, F+2.3), (2.6, 1.0, 2.2), HULL, DARK, .1); box(pr, (fx, fy-4.06, F+2.3), (1.9, .04, 1.4), FLAME); box(pr, (fx, fy-4.1, F+2.95), (2.0, .06, .3), PAINT, DARK); [box(pr, (fx+k*.5, fy-4.09, F+2.2), (.12, .06, 1.4), PAINT, DARK) for k in (-1, 1)]
for i in range(3):                                                                           # three electrodes, their arms and the mast
    a = 2*math.pi*i/3+math.pi/2; p = V((fx+.95*math.cos(a), fy+.95*math.sin(a), 0)); cyl(pr, p+UP*(F+6.4), p+UP*(F+12.4), .36, None, 14, PAINT, (.10, .10, .11)); cyl(pr, p+UP*(F+6.7), p+UP*(F+6.95), .5, None, 14, FLAME, OFF); ring(pr, p+UP*F, .34, .62, 10.6, 11.2, 14, MECH, STEEL, .06)
    q = V((fx-3.2+1.1*i, fy+4.6, F+10.9)); d = (q-p-UP*(F+10.9)); L = d.length; cyl(pr, p+UP*(F+10.9)+d*.1, q, .22, None, 8, PAINT, YEL); solid(pr, (q.x-.3, q.y-.3, F), (q.x+.3, q.y+.3, F+11.8), HULL, GREY, .04)
    pts = [q.lerp(V((q.x, YB-.4, F+13.5)), t/8)-UP*(1.2*math.sin(math.pi*t/8)) for t in range(9)]; [cyl(pr, u, v, .11, None, 6, PAINT, (.72, .30, .12), False) for u, v in zip(pts, pts[1:])]
pipe(pr, [(fx+2.6, fy+1.6, F+6.2), (fx+2.6, fy+1.6, F+14.5), (-34, YB-2.6, F+14.5), (-22, YB-2.6, F+14.5), (-22, YB-2.6, C)], .75, GREY)
sign(sh, (-46.7, 173.2, F+5.6), EAST, 5.2, 2.3, [('GLENDA', .8, .5, YEL), ('ARC FURNACE.  1,600 DEGREES', .24, -.2), ('NOT FOR TOAST', .3, -.72, (1, .5, .3))])
# roller table with one hot plate going to and fro between the rolls
TZ = 1.5; my = 167.; rate, reach = 4, 3.6
for x in (-44.4, -35.6): solid(pr, (x-.25, 157.6, F), (x+.25, 179.4, F+TZ+.1), HULL, MGRN, .04); [box(pr, (x+(.27 if x > -40 else -.27), 158.4+1.5*i, F+.8), (.05, .7, .7), PAINT, shade(MGRN, .7)) for i in range(14)]
quad(pr, -44.2, 157.6, -35.8, 179.4, F+.02, PAINT, (.06, .06, .065)); solid(pr, (-44.4, 157.4, F), (-35.6, 157.7, F+TZ-.1), HULL, MGRN); box(col, (-40, 168.5, F+2), (9.6, 22, 4))
rol = proto('Roller'); cyl(rol, (-4.1, 0, 0), (4.1, 0, 0), .28, None, 18, MECH, STEEL); [cyl(rol, (k*4.15, 0, 0), (k*4.45, 0, 0), .14, None, 10, PAINT, BARE) for k in (-1, 1)]; [box(rol, (x, .27, 0), (.5, .03, .1), PAINT, DARK) for x in (-3.4, -1.1, 1.2, 3.5)]
k = 0
for i in range(15):
    y = 158.4+1.45*i
    if abs(y-my) > 1.3: k += 1; move(f'Swing_X_{rate}_{round(reach/.28*100)}_Roller{k}', rol, (-40, y, F+TZ-.28))
big = proto('MillRoll'); cyl(big, (-3.9, 0, 0), (3.9, 0, 0), .72, None, 28, PAINT, BARE); [cyl(big, (k*3.9, 0, 0), (k*5.4, 0, 0), .4, None, 18, MECH, STEEL) for k in (-1, 1)]; [box(big, (x, 0, .715), (.9, .22, .02), PAINT, DARK) for x in (-2.8, 0, 2.8)]
back = proto('BackupRoll'); cyl(back, (-3.7, 0, 0), (3.7, 0, 0), 1.15, None, 32, PAINT, GREY); [cyl(back, (k*3.7, 0, 0), (k*5.2, 0, 0), .6, None, 18, MECH, STEEL) for k in (-1, 1)]; [box(back, (x, 0, 1.145), (.9, .3, .02), PAINT, DARK) for x in (-2.8, 0, 2.8)]
for n, s_, r, z, sg in (('RollLow', big, .72, TZ-.72, 1), ('RollHigh', big, .72, TZ+.27+.72, -1), ('BackHigh', back, 1.15, TZ+.27+1.44+1.15, 1)): move(f'Swing_X_{sg*rate}_{round(reach/r*100)}_{n}', s_, (-40, my, F+z))
hot = proto('HotPlate'); box(hot, (0, 0, .13), (7.0, 9.4, .26), EMBER); box(hot, (0, 0, .268), (5.2, 7.6, .02), FLAME); [box(hot, (R.uniform(-3, 3), R.uniform(-4.3, 4.3), .27), (R.uniform(.3, .9), R.uniform(.2, .6), .025), PAINT, (.10, .05, .04)) for i in range(16)]; move(f'Slide_Z_{rate}_{round(reach*100)}_HotPlate', hot, (-40, my, F+TZ+.005))
for x in (-45.1, -34.9):                                                                     # mill housings
    for y in (my-1.55, my+1.55): solid(pr, (x-.65, y-.55, F), (x+.65, y+.55, F+7.2), HULL, MGRN, .12)
    solid(pr, (x-.7, my-2.2, F+6.6), (x+.7, my+2.2, F+8.2), HULL, MGRN, .15); solid(pr, (x-.75, my-2.6, F), (x+.75, my+2.6, F+.5), HULL, shade(MGRN, .7), .1); cyl(pr, (x, my, F+5.7), (x, my, F+6.8), .42, None, 16, PAINT, BARE); cyl(pr, (x, my, F+8.2), (x, my, F+9), .7, .55, 18, PAINT, YEL)
box(pr, (-40, my, F+7.5), (9.0, 1.7, 1.2), HULL, MGRN, .12); [box(pr, (x, my, F+9.0), (1.2, 1.4, 1.2), HULL, GREY, .1) for x in (-42, -38)]; cyl(pr, (-45, my, F+8.7), (-35, my, F+8.7), .16, None, 10, MECH, STEEL)
for n, sg in ((SOUTH, -1), (NORTH, 1)): box(pr, (-40, my+sg*.9, F+7.5), (6.6, .06, .9), PAINT, YEL); text(pr, 'BIG ROLLY', .62, (-40, my+sg*.945, F+7.5), RIGHT[n], UP, PAINT, BLK, 2)
for y in (my-2.4, my+2.4): cyl(pr, (-44.3, y, F+3.3), (-35.7, y, F+3.3), .09, None, 8, PAINT, SKYB); [cyl(pr, (x, y, F+3.3), (x, y, F+3.05), .05, .08, 6, PAINT, STEEL) for x in range(-43, -36)]
def desk(s, c, scr, t=''):
    box(s, (0, 0, .45), (1.9, .7, .9), HULL, CREAM, .04); box(c, (0, 0, .8), (1.9, .8, 1.6)); obox(s, V((0, -.05, .9)), XV, V((0, .94, .34)), V((0, -.34, .94)), .95, .42, .06, PAINT, GUN, .01); keys(s, (0, -.12, .945), (1, 0, 0), (0, .94, .34), 1.5, .34, 16, 4, .3, False)
    display(s, scr, (-.42, .22, 1.42), (1, 0, 0), UP, .72, .46, 0, .03); display(s, 'power', (.46, .22, 1.42), (1, 0, 0), UP, .72, .46, 0, .03); box(s, (0, .3, 1.42), (1.9, .06, .62), PAINT, BLK); t and text(s, t, .09, (0, -.355, .62), (1, 0, 0), UP, PAINT, NAVY, 1); [cyl(s, (.82, -.2+.12*k, .93), (.82, -.22+.12*k, .99), .035, None, 10, m_, OFF) for k, m_ in enumerate((RED, GREEN))]
put(-32.6, 164, F, math.pi/2, lambda s, c: desk(s, c, 'loop', 'ROLL FASTER / ROLL SLOWER'))
# finished, still warm: a stack at the far end of the line
for i in range(5): z = F+.25+.32*i; solid(pr, (-32.6+.1*(i % 2), 157.0, z), (-25.2+.1*(i % 2), 160.8, z+.18), HULL, shade(HULLW, .5+.1*i), .02, False); [box(pr, (x, 158.9, z-.07), (.2, 3.7, .14), PAINT, WOOD) for x in (-31, -27)]
box(col, (-28.9, 158.9, F+.95), (7.7, 4, 1.9)); sign(pr, (-28.9, 156.9, F+2.6), SOUTH, 2.2, .6, [('STILL HOT', .26, .08, (1, .5, .3)), ('YES, STILL', .13, -.18)]); [cyl(pr, (x, 156.98, F), (x, 156.98, F+2.6), .03, None, 6, PAINT, STEEL) for x in (-29.8, -28)]; sign(pr, (-28.9, 157.06, F+2.6), NORTH, 2.2, .6, [('STILL HOT', .26, 0, (1, .5, .3))])

# ------------------------------------------------------------------ PORT: THE PRESS
qx, qy = -25.6, 169.6
solid(pr, (qx-4.6, qy-5.2, F), (qx+4.6, qy+5.2, F+1.4), HULL, shade(ORANGE, .75), .12); hazard(qx-5.5, qy-6.1, qx+5.5, qy+6.1)
for a in (-1, 1):
    for b in (-1, 1): p = (qx+a*3.7, qy+b*4.3); cyl(pr, (*p, F+1.4), (*p, F+11.2), .62, None, 22, PAINT, BARE); cyl(col, (*p, F), (*p, F+6), .7, None, 8); [ring(pr, (*p, F), .5, .95, z, z+.5, 20, MECH, STEEL, .08) for z in (1.4, 10.6)]; ring(pr, (*p, F), .3, .8, 13.9, 14.5, 6, MECH, STEEL, .08)
solid(pr, (qx-4.7, qy-5.3, F+11.1), (qx+4.7, qy+5.3, F+13.9), HULL, shade(ORANGE, .85), .2, False)
for b in (-2.2, 2.2): cyl(pr, (qx, qy+b, F+13.9), (qx, qy+b, F+14.6), 1.4, 1.2, 24, HULL, GREY)
def arc(x0, x1, sag, z, n=12): return [(lerp(x0, x1, i/n), z+sag*(1-(2*i/n-1)**2)) for i in range(n+1)]
def curved(s, w, l, sag, th, mat, c, z=0., both=True):
    """plate w across, l along y, bowed up by sag in the middle"""
    A, B = arc(-w/2, w/2, sag, z+th), arc(-w/2, w/2, sag, z)
    for (x0, a0), (x1, a1), (_, b0), (_, b1) in zip(A, A[1:], B, B[1:]):
        for y0, y1 in ((-l/2, 0), (0, l/2)): out(s, [(x0, y0, a0), (x1, y0, a1), (x1, y1, a1), (x0, y1, a0)], UP, mat, shade(c, R.uniform(.94, 1.04))); out(s, [(x0, y0, b0), (x1, y0, b1), (x1, y1, b1), (x0, y1, b0)], -UP, mat, shade(c, .8))
        for y, n in ((-l/2, -YV), (l/2, YV)): out(s, [(x0, y, a0), (x1, y, a1), (x1, y, b1), (x0, y, b0)], n, mat, shade(c, .7))
    for (x, a), (_, b), n in ((A[0], B[0], -XV), (A[-1], B[-1], XV)): out(s, [(x, -l/2, a), (x, l/2, a), (x, l/2, b), (x, -l/2, b)], n, mat, shade(c, .7))
die = arc(-2.9, 2.9, .9, F+2.2); [out(pr, [(qx+a, qy-3.4, za), (qx+b, qy-3.4, zb), (qx+b, qy+3.4, zb), (qx+a, qy+3.4, za)], UP, MECH, BARE) for (a, za), (b, zb) in zip(die, die[1:])]
for y, n in ((qy-3.4, -YV), (qy+3.4, YV)): [out(pr, [(qx+a, y, F+1.4), (qx+b, y, F+1.4), (qx+b, y, zb), (qx+a, y, za)], n, HULL, GREY) for (a, za), (b, zb) in zip(die, die[1:])]
for k in (-1, 1): out(pr, [(qx+k*2.9, qy-3.4, F+1.4), (qx+k*2.9, qy+3.4, F+1.4), (qx+k*2.9, qy+3.4, F+2.2), (qx+k*2.9, qy-3.4, F+2.2)], XV*k, HULL, GREY)
place(pr, M.Translation((qx, qy, F+2.22)), lambda s, c: curved(s, 5.9, 7.4, .9, .10, HULL, HULLW)); box(col, (qx, qy, F+2), (9.2, 10.4, 4))
plt = proto('Platen'); box(plt, (0, 0, 1.9), (8.9, 10.0, 1.5), HULL, YEL, .15); dj = arc(-2.9, 2.9, .9, 0)
for (a, za), (b, zb) in zip(dj, dj[1:]):
    out(plt, [(a, -3.4, za), (b, -3.4, zb), (b, 3.4, zb), (a, 3.4, za)], -UP, MECH, BARE)
    for y, n in ((-3.4, -YV), (3.4, YV)): out(plt, [(a, y, za), (b, y, zb), (b, y, 1.2), (a, y, 1.2)], n, HULL, GREY)
for k in (-1, 1): out(plt, [(k*2.9, -3.4, 0), (k*2.9, 3.4, 0), (k*2.9, 3.4, 1.2), (k*2.9, -3.4, 1.2)], XV*k, HULL, GREY)
for a in (-1, 1):
    for b in (-1, 1): ring(plt, (a*3.7, b*4.3, 0), .5, .95, .8, 3.0, 20, PAINT, shade(YEL, .8), .1)
for b in (-2.2, 2.2): cyl(plt, (0, b, 2.6), (0, b, 9.6), .75, None, 24, PAINT, (.72, .74, .77))
for b in (-1, 1): [box(plt, (-3.6+1.2*i, b*5.01, 1.35), (.6, .03, .36), PAINT, BLK) for i in range(7)]; text(plt, '5000 T', .8, (0, b*5.02, 2.1), RIGHT[NORTH if b > 0 else SOUTH], UP, PAINT, BLK, 2)
text(plt, '5000 T', .8, (4.47, 0, 2.0), (0, 1, 0), UP, PAINT, BLK, 2); move('Slide_Y_5_150_Platen', plt, (qx, qy, F+3.95))
for n, y in ((SOUTH, qy-5.36), (NORTH, qy+5.36)): sign(pr, (qx, y, F+12.6), n, 7.6, 1.5, [('GENTLE PERSUADER', .56, .2, YEL), ('HANDS, SLEEVES AND BEARDS CLEAR', .24, -.4)])
put(-21.4+.9, 158.7, F, 0, lambda s, c: desk(s, c, 'jobs', 'PRESS   DO NOT LEAN')); solid(pr, (qx+4.9, qy-1, F), (qx+5.4, qy+1, F+2.6), HULL, NAVY, .03)

# ------------------------------------------------------------------ PORT PIT: PRESS PUMPS
for i, y in enumerate((170.6, 173.2)):
    x = -16.6; solid(pr, (x-1.7, y-1.0, 0), (x+1.7, y+1.0, .35), HULL, DARK, .05); cyl(pr, (x-1.3, y, 1.15), (x+.3, y, 1.15), .62, None, 22, HULL, SKYB); [cyl(pr, (x-1.2+.2*k, y, 1.15), (x-1.14+.2*k, y, 1.15), .7, None, 22, PAINT, shade(SKYB, .8)) for k in range(7)]; cyl(pr, (x+.3, y, 1.15), (x+.7, y, 1.15), .25, None, 12, MECH, STEEL); lathe(pr, (x+1.1, y, .35), [(.5, 0), (.62, .3), (.62, 1.2), (.4, 1.6), (0, 1.65)], 18, HULL, YEL); box(col, (x, y, 1), (3.4, 2, 2))
    pipe(pr, [(x+1.1, y, 1.9), (x+1.1, y, 2.7), (-19.7, y, 2.7), (-19.7, y, F+.6), (-20.6, y, F+.6)], .16, ORANGE)
lathe(pr, (-7.2, 177, 0), [(1.5, 0), (1.5, .2), (1.35, .3), (1.35, 3.0), (1.0, 3.5), (0, 3.6)], 26, HULL, YEL, True, True); lathe(pr, (-11, 177, 0), [(1.5, 0), (1.5, .2), (1.35, .3), (1.35, 3.0), (1.0, 3.5), (0, 3.6)], 26, HULL, YEL, True, True); pipe(pr, [(-8.5, 177, 2.4), (-9.7, 177, 2.4)], .2, ORANGE)
for x, t in ((-7.2, 'OIL'), (-11, 'MORE OIL')): sign(pr, (x, 175.62, 1.8), SOUTH, 1.7, .6, [(t, .34, 0, NAVY)], WHT, NAVY, .05)
box(pr, (-10, PA+.35, 1.2), (8, .6, 2.4), HULL, CREAM, .04); box(col, (-10, PA+.35, 1.2), (8, .6, 2.4)); [display(pr, n, (-13+1.5*i, PA+.66, 1.75), WEST, UP, 1.1, .7, 6, .03) for i, n in enumerate(('power', 'loop', 'jobs', 'stock', 'alarms'))]; [box(pr, (-13.4+.75*i, PA+.665, .7), (.6, .02, .9), PAINT, shade(CREAM, .85)) for i in range(10)]

# ------------------------------------------------------------------ PLATE LIBRARY AND THE REJECT
PX = [-31.6+1.15*i for i in range(9)]
for i, x in enumerate(PX):
    if i in (3, 7): continue
    s_ = R.uniform(.9, 1.1); a = R.uniform(-.03, .03); place(pr, M.Translation((x, 186.2, F+.35)) @ M.Rotation(a, 4, 'Y') @ M.Rotation(math.pi/2, 4, 'Y'), lambda s, c: box(s, (-2.7*s_, 0, 0), (5.4*s_, 7.4, .16), HULL, R.choice((HULLW, HULLW, shade(HULLW, .7), shade(RUST, 1.2))), .02))
for y in (183.4, 189): box(pr, (-27, y, F+.17), (11.4, .4, .34), PAINT, YEL); box(pr, (-27, y, F+6.4), (11.4, .2, .2), PAINT, SKYB); [box(pr, (x, y, F+3.2), (.2, .2, 6.4), PAINT, SKYB) for x in (-32.6, -21.4)]; [cyl(pr, (x+.57, y, F), (x+.57, y, F+2.6), .06, None, 6, PAINT, YEL) for x in PX[:-1]]
box(col, (-27, 186.2, F+3), (11.6, 7.4, 6)); sign(pr, (-27, 183.2, F+6.9), SOUTH, 9, .9, [('PLATE LIBRARY.  QUIET PLEASE', .36, .1), ('LOANS OF UP TO 14 DAYS', .18, -.28, YEL)])
rj = M.Translation((-13.6, 188.5, F+.1)) @ M.Rotation(-.16, 4, 'X')
def reject(s, c):
    box(s, (0, 0, 2.3), (12.4, .2, 4.4), HULL, HULLW, .03); box(c, (0, 0, 2.3), (12.4, .4, 4.4)); text(s, 'ISV PERIHELOIN', 1.22, (0, -.115, 2.7), (1, 0, 0), UP, PAINT, NAVY, 2); box(s, (0, -.11, 1.45), (11.6, .02, .16), PAINT, RUST); [cyl(s, (x, -.13, z), (x, -.09, z), .06, None, 8, PAINT, STEEL) for x in [-5.9+1.18*k for k in range(11)] for z in (.35, 4.25)]
    s.mat(M.Rotation(.12, 4, 'Y')); box(s, (3.9, -.14, 1.1), (3.4, .03, .7), PAINT, DRED); text(s, 'SO CLOSE', .46, (3.9, -.17, 1.1), (1, 0, 0), UP, PAINT, WHT, 2); s.mat(M())
place(pr, rj, reject); [solid(pr, (x-.15, 187.6, F), (x+.15, 188.6, F+.12), PAINT, WOOD) for x in (-18.5, -13.6, -8.7)]

# ------------------------------------------------------------------ STARBOARD: GANTRY MILL
gx_, gy_ = 30.6, 167.2
solid(pr, (gx_-6, gy_-9, F), (gx_+6, gy_+9, F+1.0), HULL, MGRN, .1); quad(pr, gx_-5.9, gy_-8.9, gx_+5.9, gy_+8.9, F+1.005, MECH, BARE); [box(pr, (gx_-5+1.25*i, gy_, F+1.01), (.14, 17.8, .02), PAINT, BLK) for i in range(9)]
for k in (-1, 1): solid(pr, (gx_+k*7.4-.45, gy_-9.6, F), (gx_+k*7.4+.45, gy_+9.6, F+.7), HULL, GREY, .06); box(pr, (gx_+k*7.4, gy_, F+.76), (.22, 19, .12), PAINT, BARE); [solid(pr, (gx_+k*7.4-.5, gy_+q*9.75-.25, F), (gx_+k*7.4+.5, gy_+q*9.75+.25, F+1.3), PAINT, YEL, .05) for q in (-1, 1)]
box(col, (gx_, gy_, F+2), (16, 20, 4)); hazard(gx_-8.8, gy_-10.6, gx_+8.8, gy_+10.4)
place(pr, M.Translation((gx_, gy_, F+1.3)), lambda s, c: curved(s, 10.4, 15.4, 1.0, .28, HULL, HULLW)); W_ = lambda x: 1.0*(1-(2*x/10.4)**2)+F+1.3+.28
for i in range(4):                                                                           # pockets already cut, bright metal
    for j in range(5):
        x, y = gx_-3.9+2.6*i, gy_-6+3*j
        if (i, j) in ((2, 4), (3, 4), (3, 3)): continue
        za, zb = W_(x-.95-gx_)+.012, W_(x+.95-gx_)+.012; out(pr, [(x-.95, y-1.2, za), (x+.95, y-1.2, zb), (x+.95, y+1.2, zb), (x-.95, y+1.2, za)], UP, PAINT, (.66, .68, .71)); zc, zd = W_(x-.75-gx_)+.022, W_(x+.75-gx_)+.022; out(pr, [(x-.75, y-1.0, zc), (x+.75, y-1.0, zd), (x+.75, y+1.0, zd), (x-.75, y+1.0, zc)], UP, MECH, (.30, .32, .35))
for i in range(90): a, r = R.uniform(0, 6.3), R.uniform(0, 1); x, y = gx_+R.choice((-1, 1))*R.uniform(5.3, 6.5), gy_+R.uniform(-9, 9); z = F+1.02 if abs(x-gx_) < 5.95 else F+.01; box(pr, (x, y, z), (R.uniform(.05, .3), .03, .03), PAINT, BARE)
gan = proto('Gantry')
for k in (-1, 1): box(gan, (k*7.4, 0, 1.25), (.9, 3.0, .7), HULL, ORANGE, .08); prism(gan, [(-1.3, 1.6), (1.3, 1.6), (.8, 6.2), (-.8, 6.2)], k*7.4-.4, k*7.4+.4, HULL, CREAM); box(gan, (k*7.4, 0, 1.0), (.5, 2.4, .3), PAINT, BLK); text(gan, 'HAROLD', .5, (k*7.82, 0, 4.6), (0, k, 0), UP, PAINT, NAVY, 2); box(gan, (k*7.4, 0, 8.3), (.24, .24, .3), RED if k > 0 else GREEN)
box(gan, (0, 0, 7.1), (15.8, 1.5, 1.9), HULL, CREAM, .1); [box(gan, (0, -.8, z), (13.6, .14, .18), PAINT, BARE) for z in (6.5, 7.7)]; text(gan, 'HAROLD  CUTS METAL, NOT CORNERS', .42, (0, .762, 7.1), (-1, 0, 0), UP, PAINT, NAVY, 2); [box(gan, (-5+.5*i, .3, 8.12), (.44, .5, .14), PAINT, BLK) for i in range(20)]
move('Slide_Z_2_560_Gantry', gan, (gx_, gy_, F))
car = proto('Carriage'); box(car, (0, -.75, 0), (1.8, 1.1, 2.6), HULL, ORANGE, .1); box(car, (0, -.8, -1.9), (.9, .8, 1.6), HULL, GREY, .06); cyl(car, (0, -.8, -2.7), (0, -.8, -3.0), .3, None, 18, MECH, STEEL); display(car, 'jobs', (0, -1.31, .4), (1, 0, 0), UP, 1.0, .6, 0, .03); cyl(car, (.5, -.8, -2.2), (.18, -.8, -3.4), .035, None, 6, PAINT, SKYB); move('Slide_X_7_420_Carriage', car, (0, 0, 7.1), 'Slide_Z_2_560_Gantry')
cut = proto('Cutter'); cyl(cut, (0, 0, 0), (0, 0, -.35), .12, None, 12, PAINT, BARE); cyl(cut, (0, 0, -.35), (0, 0, -.62), .5, .55, 20, MECH, STEEL); [obox(cut, V((0, 0, -.5))+d*.5, d.cross(UP), UP, d, .08, .1, .12, PAINT, YEL) for d in [V((math.cos(a), math.sin(a), 0)) for a in [i*math.pi/4 for i in range(8)]]]; move('Spin_Y_150_Cutter', cut, (0, -.8, -3.0), 'Slide_X_7_420_Carriage')
rail(pr, (21.4, 156.4, F), (39.9, 156.4, F)); rail(pr, (39.9, 156.4, F), (39.9, 177.8, F)); put(23.6, 155.4, F, 0, lambda s, c: desk(s, c, 'print', 'HAROLD   STOP / GO / PLEASE'))
# chips down a chute to the skip in the pit
sk = V((15.4, 170.2, 0)); solid(pr, (13.6, 168.4, .3), (17.2, 172, 1.7), HULL, YEL, .06); quad(pr, 13.8, 168.6, 17, 171.8, 1.71, MECH, DARK); text(pr, 'SWARF', .6, (13.59, 170.2, 1.0), (0, -1, 0), UP, PAINT, BLK, 2); [box(pr, (x, y, .15), (.4, .4, .3), PAINT, BLK) for x in (14, 16.8) for y in (168.8, 171.6)]
for i in range(70):                                                                          # curls of metal
    p = V((R.uniform(14, 16.8), R.uniform(168.8, 171.6), 1.72)); a0 = R.uniform(0, 6); r = R.uniform(.08, .22); d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.2, .9))).normalized()*R.uniform(.3, .8); u = d.orthogonal().normalized(); w = d.normalized().cross(u); q = [p+d*(t/9)+(u*math.cos(a0+t*1.1)+w*math.sin(a0+t*1.1))*r for t in range(10)]; [cyl(pr, b0, b1, .018, None, 4, PAINT, R.choice((BARE, (.70, .55, .30), (.35, .45, .62))), False) for b0, b1 in zip(q, q[1:])]
obox(pr, V((18.5, 170.2, 3.45)), V((.86, 0, .51)), YV, V((-.51, 0, .86)), 2.9, .9, .08, HULL, STEEL); [obox(pr, V((18.5, 170.2+k*.92, 3.5)), V((.86, 0, .51)), YV, V((-.51, 0, .86)), 2.9, .05, .5, PAINT, YEL) for k in (-1, 1)]
# starboard pit: coolant
for x, t in ((7.4, 'COOLANT'), (11.2, 'COLDER COOLANT')):
    solid(pr, (x-1.6, 175.4, 0), (x+1.6, 178.8, 2.3), HULL, TEAL, .06); quad(pr, x-1.5, 175.5, x+1.5, 178.7, 2.31, PAINT, (.12, .42, .34)); [box(pr, (x+k*1.55, 177.1, 2.36), (.1, 3.4, .12), PAINT, STEEL) for k in (-1, 1)]; [box(pr, (x, 177.1+k*1.65, 2.36), (3.2, .1, .12), PAINT, STEEL) for k in (-1, 1)]; sign(pr, (x, 175.36, 1.4), SOUTH, 2.6, .5, [(t, .24, 0)], NAVY, WHT, .04)
pipe(pr, [(9.0, 177.1, 1.6), (9.6, 177.1, 1.6)], .2, SKYB)
box(pr, (10, PA+.35, 1.2), (8, .6, 2.4), HULL, CREAM, .04); box(col, (10, PA+.35, 1.2), (8, .6, 2.4)); [box(pr, (6.4+.8*i, PA+.665, 1.25), (.74, .02, 2.2), PAINT, (SKYB, ORANGE, TEAL)[i % 3], .005) for i in range(10)]; [box(pr, (6.65+.8*i, PA+.69, 1.2), (.04, .03, .2), PAINT, STEEL) for i in range(10)]
put(10, PA+2, 0, 0, lambda s, c: [box(s, (0, 0, .42), (5, .4, .07), PAINT, WOOD), box(c, (0, 0, .25), (5, .4, .5)), [box(s, (x, 0, .2), (.08, .34, .4), PAINT, STEEL) for x in (-2.2, 0, 2.2)], [cabin.boots(s, x, -.45, c_) for x, c_ in ((-1.6, BLK), (.3, YEL), (1.7, WOOD))]])

# ------------------------------------------------------------------ STARBOARD: WELDING CELL
wx, wy = 32.4, 185.8; hazard(24.2, 180.6, 40.8, 190.2)
place(pr, M.Translation((wx, wy+.8, F+1.5)) @ M.Rotation(math.pi/2, 4, 'X') @ M.Translation((0, 2.6, 0)), lambda s, c: curved(s, 9.6, 5.2, 1.2, .16, HULL, HULLW)); [solid(pr, (wx+k*3.4-.3, wy+.4, F), (wx+k*3.4+.3, wy+1.4, F+1.6), HULL, GREY, .05) for k in (-1, 0, 1)]
[cyl(pr, (wx-4.8, wy+.7-.0, F+z), (wx+4.8, wy+.7, F+z), .10, None, 8, PAINT, shade(HULLW, .8)) for z in (2.2, 4, 5.8)]; box(col, (wx, wy+.4, F+2), (16.4, 9.4, 4))
def robot(i, x, y, a, c):
    s = pr; cyl(s, (x, y, F), (x, y, F+.35), .8, None, 20, MECH, STEEL); cyl(s, (x, y, F+.35), (x, y, F+1.1), .55, .48, 20, HULL, c); m = M.Translation((x, y, F+1.1)) @ M.Rotation(a, 4, 'Z')
    up = proto('RobotLow'+str(i)); cyl(up, (-.42, 0, .3), (.42, 0, .3), .42, None, 18, PAINT, GREY); obox(up, V((0, .35, 1.3)), XV, V((0, .32, .95)).normalized(), V((0, -.95, .32)).normalized(), .24, 1.15, .24, HULL, c); cyl(up, (-.36, .68, 2.3), (.36, .68, 2.3), .36, None, 18, PAINT, GREY); text(up, f'NO {i}', .22, (.265, .35, 1.3), (0, 1, 0), UP, PAINT, BLK, 2); n = f'Swing_Y_{(5, 7, 4, 6)[i-1]}_{(30, 22, 34, 26)[i-1]}_Robot{i}'; ITEMS.append((n, up, m, None))
    fo = proto('RobotFore'+str(i)); obox(fo, V((0, .95, -.1)), XV, V((0, .98, -.18)).normalized(), V((0, .18, .98)).normalized(), .18, .95, .18, HULL, c); cyl(fo, (0, 1.8, -.25), (0, 2.1, -.45), .13, .09, 12, MECH, STEEL); cyl(fo, (0, 2.1, -.45), (0, 2.42, -.62), .045, None, 8, PAINT, (.72, .45, .2)); cabin.blob(fo, (0, 2.5, -.66), (.09, .09, .09), WHITE, OFF, 1, 10); [cyl(fo, (0, 2.5, -.66), V((0, 2.5, -.66))+V((R.uniform(-1, 1), R.uniform(-1, .2), R.uniform(-1, .7))).normalized()*R.uniform(.2, .6), .008, None, 3, FLAME, OFF, False) for _ in range(16)]
    pts = [V((0, .5, 2.4)).lerp(V((0, 2.2, 2.0)), t/8)-V((0, 0, -.5*math.sin(math.pi*t/8))) for t in range(9)]; [cyl(up, p-V((.2, 0, 0)), q-V((.2, 0, 0)), .04, None, 5, PAINT, BLK, False) for p, q in zip(pts[:4], pts[1:5])]; move(f'Swing_X_{(9, 6, 8, 7)[i-1]}_{(14, 18, 12, 16)[i-1]}_Fore{i}', fo, (0, .68, 2.3), n)
for i, (x, a, c) in enumerate(((27.6, -.35, ORANGE), (30.8, -.1, ORANGE), (34.0, .1, ORANGE), (37.2, .35, SKYB))): robot(i+1, x, 182.6, a, c)
for x0, x1 in ((24.3, 27.0), (37.8, 40.7)): cyl(pr, (x0, 180.7, F+2.7), (x1, 180.7, F+2.7), .04, None, 6, PAINT, STEEL); [cyl(pr, (x, 180.7, F), (x, 180.7, F+2.7), .05, None, 6, PAINT, STEEL) for x in (x0, x1)]; n = int((x1-x0)/.25); [fc(pr, [(x0+i*.25, 180.7+.06*(i % 2)+e, F+.4), (x0+i*.25+.25, 180.7+.06*((i+1) % 2)+e, F+.4), (x0+i*.25+.25, 180.7+.06*((i+1) % 2)+e, F+2.6), (x0+i*.25, 180.7+.06*(i % 2)+e, F+2.6)], (0, g, 0), CLOTH, (.62, .16, .03)) for i in range(n) for g, e in ((-1, 0), (1, .015))]
sign(pr, (32.4, 180.66, F+3.4), SOUTH, 9, 1.1, [('DO NOT LOOK AT THE BLUE LIGHT', .36, .18, YEL), ('NO 4 IS NEW.  BE KIND', .24, -.28)]); [cyl(pr, (x, 180.75, F), (x, 180.75, F+3.3), .05, None, 6, PAINT, STEEL) for x in (28.4, 36.4)]

# ------------------------------------------------------------------ STARBOARD: PRINTER, VERTICAL LATHE, BENCHES
px, py = 43.6, 162.
solid(pr, (px-2.5, py-2.5, F), (px+2.5, py+2.5, F+.6), HULL, NAVY, .08); [solid(pr, (px+a*2.35-.16, py+b*2.35-.16, F+.6), (px+a*2.35+.16, py+b*2.35+.16, F+7), HULL, CREAM, .04) for a in (-1, 1) for b in (-1, 1)]; solid(pr, (px-2.6, py-2.6, F+7), (px+2.6, py+2.6, F+7.7), HULL, NAVY, .1, False); box(col, (px, py, F+2), (5.2, 5.2, 4)); [box(pr, (px, py+b*2.35, F+5.6), (4.5, .16, .2), PAINT, BARE) for b in (-1, 1)]
def duck(s, c):
    s.mat(M.Scale(1.32, 4))
    for i in range(16):                                                                      # printed in layers, so it has steps
        t = (i+.5)/16; w = math.sqrt(1-(2*t-1)**2) if t > .5 else (1-(1-2*t)**2.6)**.5*.98+.02; lathe(s, (0, 0, 0), [(0, .1*i), (1.35*w, .1*i), (1.38*w, .1*i+.05), (1.35*w, .1*i+.1), (0, .1*i+.1)], 26, PAINT, BARE if i % 2 else shade(BARE, .85), True)
    for i in range(11): t = (i+.5)/11; w = math.sqrt(1-(2*t-1)**2); lathe(s, (0, -.55, 1.45), [(0, .1*i), (.62*w+.03, .1*i), (.64*w+.03, .1*i+.05), (.62*w+.03, .1*i+.1), (0, .1*i+.1)], 22, PAINT, BARE if i % 2 else shade(BARE, .85), True)
    cabin.blob(s, (0, -1.22, 1.93), (.34, .32, .09), PAINT, BARE, 1, 14); cabin.blob(s, (0, -1.18, 1.82), (.26, .26, .06), PAINT, shade(BARE, .8), 1, 14); [cabin.blob(s, (k*.27, -1.06, 2.15), (.08, .05, .09), PAINT, BLK, 1, 10) for k in (-1, 1)]; prism(s, [(.9, 1.1), (1.75, 1.75), (1.1, 1.5)], -.35, .35, PAINT, BARE)
put(px, py, F+.62, -math.pi/2+.35, duck); hd = proto('PrintHead'); box(hd, (0, 0, .1), (.3, 4.7, .3), PAINT, ORANGE, .03); box(hd, (0, .5, -.35), (.7, .7, .9), HULL, GREY, .05); cyl(hd, (0, .5, -.8), (0, .5, -1.15), .16, .05, 14, MECH, STEEL); cabin.blob(hd, (0, .5, -1.2), (.07, .07, .07), FLAME, OFF, 1, 8); move('Slide_X_9_140_PrintHead', hd, (px, py, F+5.55))
sign(pr, (px-2.64, py, F+7.35), WEST, 4.6, .62, [('PRINTER 1', .4, 0)]); sign(pr, (px-2.56, py, F+.3), WEST, 3.6, .4, [('TEST PIECE 1 OF 400', .22, 0, NAVY)], YEL, NAVY, .05)
# measuring corner: finished plates leaning on the end wall
for i, (y, w) in enumerate(((172.2, 5.2), (178.4, 5.6))): place(pr, M.Translation((45.8, y, F+.1)) @ M.Rotation(.12, 4, 'Y'), lambda s, c: (box(s, (0, 0, 2.6), (.16, w, 5.2), HULL, HULLW, .02), box(c, (0, 0, 2.6), (.5, w, 5.2)), box(s, (-.09, 0, 2.6), (.02, w-.5, .5), PAINT, RUST), text(s, ('DECK 9', 'BOW, LEFT A BIT')[i], .42, (-.11, 0, 3.7), (0, -1, 0), UP, PAINT, NAVY, 2)))
# vertical lathe turning a ring
vx, vy = 14.4, 186.2; cyl(pr, (vx, vy, F), (vx, vy, F+.9), 3.1, None, 36, HULL, MGRN); [solid(pr, (vx+k*3.5-.5, vy-.2, F), (vx+k*3.5+.5, vy+1.6, F+6.4), HULL, MGRN, .08) for k in (-1, 1)]; solid(pr, (vx-4, vy-.1, F+5.4), (vx+4, vy+1.7, F+7), HULL, MGRN, .1, False); box(pr, (vx, vy+.1, F+3.6), (8, .7, .7), HULL, CREAM, .06); box(pr, (vx+1.9, vy-.35, F+3.4), (.7, .7, 1.8), HULL, ORANGE, .05); obox(pr, V((vx+1.9, vy-.35, F+2.4)), XV, YV, UP, .12, .12, .3, PAINT, YEL); cyl(col, (vx, vy, F), (vx, vy, F+2.6), 3.2, None, 14); hazard(vx-4.4, vy-3.9, vx+4.4, vy+2.4)
tt = proto('RingBlank'); cyl(tt, (0, 0, 0), (0, 0, .25), 2.8, None, 36, MECH, STEEL); [box(tt, (2.45*math.cos(a), 2.45*math.sin(a), .4), (.5, .5, .3), PAINT, YEL, .04) for a in [i*math.pi/2+.4 for i in range(4)]]; ring(tt, (0, 0, .25), 1.45, 2.1, 0, 1.15, 40, PAINT, BARE, .06); [box(tt, (1.78*math.cos(a), 1.78*math.sin(a), 1.41), (.18, .18, .03), PAINT, DARK) for a in [i*math.pi/6 for i in range(12)]]; move('Spin_Y_14_RingBlank', tt, (vx, vy, F+.9)); sign(pr, (vx, vy-.16, F+6.2), SOUTH, 5.6, .8, [('ROUND AND ROUND', .42, .06, YEL), ('SINCE 09:40', .16, -.26)])
def bench(s, c, n=3):
    for i in range(n): q = (i-(n-1)/2)*3.2; box(s, (q, 0, .44), (3.0, .9, .88), HULL, (DRED, SKYB, TEAL)[i % 3], .03); box(c, (q, 0, .48), (3.0, .95, .96)); box(s, (q, 0, .92), (3.15, 1.0, .07), PAINT, WOOD); [box(s, (q-1+.5*j, -.46, z), (.42, .03, .03), PAINT, STEEL) for j in range(5) for z in (.25, .5, .75)]; [box(s, (q+R.uniform(-1.2, 1.2), R.uniform(-.3, .3), 1.0), (R.uniform(.1, .5), R.uniform(.06, .3), .1), PAINT, R.choice((STEEL, YEL, DRED, GUN)), .01) for j in range(5)]
    cabin.mug(s, .3, .1, .955, WHT)
put(13.4, 155.2, F, math.pi, lambda s, c: bench(s, c, 3)); box(pr, (11, YA+.42, F+2.6), (7.8, .08, 2.2), PAINT, WOOD)
for i in range(16): x = 7.5+.465*i; L = R.uniform(.4, 1.0); box(pr, (x, YA+.49, F+3.3-L/2), (R.uniform(.06, .14), .05, L), PAINT, R.choice((STEEL, DRED, YEL, GUN))); i % 3 == 1 and cyl(pr, (x, YA+.46, F+1.95), (x, YA+.52, F+1.95), R.uniform(.12, .24), None, 14, PAINT, R.choice((STEEL, BARE)))
sign(sh, (13.4, YA+.96, F+4.6), NORTH, 9.4, 1.2, [('MEASURE TWICE.  CUT ONCE.  APOLOGISE OFTEN', .32, .15, YEL), ('DAYS SINCE SOMEONE SAID "THAT WILL BUFF OUT":  0', .2, -.32)])
put(-12.6, 155.2, F, math.pi, lambda s, c: bench(s, c, 3)); sign(sh, (-13.4, YA+.96, F+4.6), NORTH, 9.4, 1.2, [('IF IT IS GLOWING, IT IS HOT', .42, .15, (1, .5, .3)), ('IF IT IS NOT GLOWING, IT MAY STILL BE HOT', .24, -.34)])
# tea at a table made from a gear
def gear(s, c):
    cyl(s, (0, 0, 0), (0, 0, .68), .14, None, 12, MECH, STEEL); cyl(s, (0, 0, 0), (0, 0, .06), .5, None, 18, PAINT, GUN); cyl(s, (0, 0, .68), (0, 0, .78), .95, None, 32, MECH, BARE); cyl(c, (0, 0, 0), (0, 0, .8), 1.1, None, 10); [box(s, (1.02*math.cos(a), 1.02*math.sin(a), .73), (.17, .17, .1), MECH, BARE) for a in [i*math.pi/10 for i in range(20)]]
    for k in range(4): a = k*math.pi/2+.4; x, y = 1.7*math.cos(a), 1.7*math.sin(a); cyl(s, (x, y, 0), (x, y, .46), .26, .3, 6, PAINT, (DRED, YEL, SKYB, TEAL)[k]); cabin.mug(s, .6*math.cos(a), .6*math.sin(a), .785, (WHT, YEL, DRED, SKYB)[k])
    box(s, (0, .05, .8), (.4, .3, .03), PAINT, WHT); [cyl(s, (-.1+.1*i, .05, .815), (-.1+.1*i, .05, .85), .045, None, 10, PAINT, WOOD) for i in range(3)]
put(7.3, 184.9, F, .3, gear); ftxt('TEA', .5, 7.3, 182.3, WHT)
put(-23, 181.9, F, .5, lambda s, c: deep.truck(s, c, 0, 0, 0)); [put(x, y, F, 0, lambda s, c: [s.mat(M.Translation((x, y, F)) @ M.Scale(1.8, 4)), mach.cone(s, 0, 0)]) for x, y in ((-20.8, 182.6), (21, 179.2), (40.6, 179.4), (-33.4, 181.6), (6.9, 156.8), (-6.9, 156.8))]

# ------------------------------------------------------------------ CONTROL ROOM OVER THE MIDDLE OF THE HALL
K = F+6; k0, k1, kf, kg = -8.2, 8.2, 185.2, 186.7
solid(sh, (k0, kf, K-.35), (k1, YB, K), HULL, GREY); quad(sh, k0+.02, kf+.02, k1-.02, YB, K+.006, FLOOR, STEEL); flight(sh, -.8, .8, 174.8, kf, F, K); [solid(sh, (x-.3, y-.3, F), (x+.3, y+.3, K-.35), HULL, ORANGE, .05) for x in (-7.6, 7.6) for y in (kf+.5, YB-1)]; [box(sh, (x, kf-.02, K-.17), (1.0, .04, .24), PAINT, YEL if i % 2 else BLK) for i, x in enumerate([k0+.5+1.0*q for q in range(16)])]
rail(sh, (k0, kf+.05, K), (-.95, kf+.05, K)); rail(sh, (.95, kf+.05, K), (k1, kf+.05, K)); [rail(sh, (x, kf, K), (x, kg, K)) for x in (k0+.05, k1-.05)]; [box(sh, (x, 188, K-.4), (3, .4, .1), BAY) for x in (-4.5, 4.5)]
solid(sh, (k0, kg-.1, K+3.1), (k1, YB, K+3.45), HULL, NAVY, .08, False); box(col, (0, 188.8, K+3.3), (16.4, 4.6, .3))
for x0, x1 in ((k0, -.8), (.8, k1)): solid(sh, (x0, kg-.08, K), (x1, kg+.08, K+.9), HULL, CREAM); box(sh, ((x0+x1)/2, kg, K+2.0), (x1-x0, .03, 2.2), GLASS); box(col, ((x0+x1)/2, kg, K+2), (x1-x0, .14, 2.3)); [box(sh, (x, kg, K+2), (.1, .12, 2.2), PAINT, NAVY) for x in (x0+.05, (x0+x1)/2, x1-.05)]
for x in (k0, k1): e = .08 if x > 0 else -.08; solid(sh, (x-e*1.5, kg, K), (x, YB, K+3.1), HULL, CREAM)
sign(sh, (0, kg-.16, K+3.28), SOUTH, 7.4, .5, [('FABRICATION CONTROL', .32, 0, YEL)])
def console(x, names):
    solid(pr, (x-2.9, kg+.5, K), (x+2.9, kg+1.3, K+.78), HULL, WOOD, .03); [display(pr, n, (x-2.1+1.4*i, kg+.62, K+1.16), WEST, V((0, .2, .98)), 1.0, .55, 6, .04) for i, n in enumerate(names)]; keys(pr, (x, kg+1.02, K+.79), WEST, (0, -1, 0), 4.6, .3, 40, 4, .3)
    for i in (-1.4, 1.2): cyl(pr, (x+i, kg+2.0, K), (x+i, kg+2.0, K+.45), .05, None, 8, PAINT, STEEL); cyl(pr, (x+i, kg+2.0, K), (x+i, kg+2.0, K+.05), .32, None, 12, PAINT, BLK); box(pr, (x+i, kg+2.0, K+.49), (.56, .54, .1), CLOTH, ORANGE, .03); box(pr, (x+i, kg+2.28, K+.92), (.54, .09, .72), CLOTH, ORANGE, .03)
console(-4.6, ('loop', 'power', 'alarms', 'jobs')); console(4.6, ('jobs', 'print', 'stock', 'queue'))
for i, n in enumerate(('jobs', 'plan', 'ship', 'stock', 'power', 'alarms')): x = -6.6+2.64*i; display(pr, n, (x, YB-.95, K+1.95), (1, 0, 0), UP, 2.2, 1.25, 0, .05)
box(pr, (0, YB-.86, K+1.9), (16, .1, 2.2), HULL, DARK); fc(col, [(k0, YB-.9, K), (k1, YB-.9, K), (k1, YB-.9, K+3), (k0, YB-.9, K+3)], -YV, HULL, OFF); [box(sh, (x, 188.7, K+3.06), (3, .3, .08), BAY) for x in (-4, 4)]
cabin.mug(pr, -7.2, kg+1.0, K+.79, YEL); cabin.plant(pr, 7.4, 189.6, K, 1.1, R)

# ------------------------------------------------------------------ CRANES
RZ = F+14.6
for y in (YA+1.1, YB-1.1): box(sh, (0, y, RZ), (94, .5, .8), HULL, OCH); box(sh, (0, y, RZ+.46), (94, .16, .14), PAINT, BARE)
def crane(n, rate, reach, x, t):
    s = proto(n); [box(s, (e, 0, .9), (.6, 35.4, 1.0), HULL, YEL, .05) for e in (-1.2, 1.2)]; [box(s, (0, k*17.4, .75), (4.4, .7, .6), HULL, DARK, .05) for k in (-1, 1)]; [text(s, t, .62, (e*1.52, y, .9), (0, e/abs(e), 0), UP, PAINT, BLK, 2) for e in (-1.2, 1.2) for y in (-9, 9)]; nm = f'Slide_X_{rate}_{reach}_{n}'; move(nm, s, (x, 172.5, RZ+.1)); return nm
def trolley(par, name, y, drop, load):
    s = proto(name); box(s, (0, 0, 1.65), (3.2, 2.2, .6), HULL, DARK, .06); cyl(s, (-.9, 0, 2.1), (.9, 0, 2.1), .4, None, 16, MECH, STEEL); move(name, s, (0, y, 0), par)
    h = proto(name+'Hook'); [cyl(h, (a, b, 0), (a, b, -drop), .03, None, 5, PAINT, STEEL, False) for a in (-.25, .25) for b in (-.15, .15)]; box(h, (0, 0, -drop-.25), (.9, .5, .6), PAINT, YEL, .05); load(h, -drop-.55); move(f'Swing_X_4_2_{name}Hook', h, (0, 0, 1.4), name)
def plateload(h, z):
    box(h, (0, 0, z-.3), (.4, 5.2, .4), PAINT, ORANGE, .04)
    for k in (-1, 1): cyl(h, (0, k*2.4, z-.5), (0, k*2.4, z-1.1), .03, None, 5, PAINT, STEEL, False); cyl(h, (0, k*2.4, z-1.1), (0, k*2.4, z-1.35), .7, None, 20, PAINT, DRED)
    h.mat(M.Translation((0, 0, z-2.44))); curved(h, 6.4, 8.6, 1.0, .1, HULL, HULLW); h.mat(M())
def ladle(h, z):
    for k in (-1, 1): box(h, (k*1.35, 0, z-1.4), (.12, .3, 2.6), PAINT, GUN)
    box(h, (0, 0, z-.15), (2.9, .4, .3), PAINT, GUN, .03); lathe(h, (0, 0, z-4.0), [(0, 0), (.95, 0), (1.05, .15), (1.25, 2.3), (1.32, 2.35), (1.32, 2.5), (1.12, 2.5)], 26, HULL, GREY); lathe(h, (0, 0, z-4.0), [(1.12, 2.5), (1.08, 2.2), (0, 2.2)], 26, EMBER, OFF, False)
c1 = crane('CraneEast', 1, 700, 12.5, '40 T'); trolley(c1, 'TrolleyEast', -2.4, 5.2, plateload); c2 = crane('CraneWest', 1, 250, -30.6, '39 T'); trolley(c2, 'TrolleyWest', 9.6, 4.4, ladle)
SOCK += [(f'Light_Bay_{i}', V((x, y, C-3.6))) for i, (x, y) in enumerate((x, y) for x in (-37, -13, 13, 37) for y in (164.5, 181))]+[('Light_Room_Control', V((0, 188.6, K+2.7)))]+[('Light_Hot_Furnace', V((-36.5, 178.4, F+4.5))), ('Light_Hot_Mill', V((-36.4, 163, F+3.6)))]+[(f'Light_Room_Pit{k}', V((k*11, 170, 3.4))) for k in (-1, 1)]

import escape; escape.fit('fab', [sh, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sh.fine = (24, 6); root = add('FabricationHall', None); obs = [add(s.name, mesh(s), root) for s in (sh, pr)]; cache = {}; made = {}
for n, s, m, p in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); assert n not in made, n; made[n] = add(n, cache[s.name], made[p] if p else root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, list(made.values()), 7, 32, .36)
print('tris', sum(len(o.data.polygons) for o in vis if o.data), {k: len(v.polygons) for k, v in cache.items()}, [len(o.data.polygons) for o in obs], 'nodes', len(vis))
export(f'{OUT}/interior_fab.glb', vis, export_tangents=True)
croot = add('FabCollisionRoot', None); cs = [croot, add('FabCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_fab_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='fabrication_hall', file='interior_fab.glb', collider='interior_fab_collider.glb', min=[-X, P0, -YB], max=[X, C, -YA], lights=[]), open(f'{OUT}/hall_fab.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.06, .065, .07, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 5000 if 'Bay' in n else 900 if 'Hot' in n else 200; l.color = (1, .45, .15) if 'Hot' in n else (1, .92, .8); l.shadow_soft_size = 1. if 'Bay' in n else .2; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = F+1.7; VW = {'pit': ((4.6, 170, 1.7), (20, 173, 4.5), 14), 'pitp': ((-4.6, 170, 1.7), (-20, 172, 5), 14), 'west': ((-2, 158, E), (-40, 172, F+4), 14), 'east': ((2, 158, E), (40, 172, F+4), 14), 'furnace': ((-33.2, 173, E), (-40, 183, F+4), 15), 'mill': ((-32.8, 158, E+.6), (-40, 168, F+2.5), 14), 'press': ((-20.4, 181.4, E), (-26, 169, F+6), 13), 'library': ((-20, 181.6, E), (-24, 188, F+3), 14), 'reject': ((-13.4, 181.2, E), (-13.6, 189, F+2.4), 15), 'gantry': ((22, 178.6, E), (32, 166, F+3), 14), 'weld': ((26, 178.8, E), (33, 186, F+2.6), 14), 'duck': ((40.4, 168, E), (43.6, 162, F+2.6), 15), 'lathe': ((9, 181.6, E), (14.4, 186, F+3), 14), 'cab': ((0, 190, K+1.65), (2, 170, F+3), 13), 'cabin': ((-7.5, 187.6, K+1.65), (4, 189.6, K+1.3), 14), 'stair': ((0, 160.5, E), (0, 185, F+6), 14), 'door': ((0, 172, E), (0, 154, F+5), 14), 'top': ((-46, 155, F+13), (10, 180, F), 14)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/fb_{k}.png'; bpy.ops.render.render(write_still=True)
