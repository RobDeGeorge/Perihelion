"""The fore stores: 92 x 16 x 16 m of spare parts aft of the vehicle hold, level with it. Same origin, axes and deck grid as the shell.
Writes interior_stores.glb, its collider and hall_stores.json.   usage: python build_fore_stores.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin, fighter
H = halls.FORE; X, YA, YB, F, C, KX, KW, KH = (H[k] for k in ('x', 'y0', 'y1', 'z0', 'z1', 'way_x', 'way', 'way_h')); UZ = F+H['up']; YV_ = halls.VEH['y0']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); SKYB = (.12, .32, .50); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); PALE = (.70, .70, .64); CONC = (.50, .49, .45); FOREST = (.07, .20, .13); KITC = (.36, .47, .56); BRASS = (.72, .48, .14)
sh, rk, pr = [Sec('Stores_'+n) for n in ('Shell', 'Racks', 'Props')]; ITEMS = []; SOCK = []; R.seed(77); XV, YV = V((1, 0, 0)), V((0, 1, 0)); ab = lambda v: V([abs(e) for e in v])
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def put(x, y, z, a, fn): place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
def move(name, s, p, parent=None): ITEMS.append((name, s, M.Translation(V(p)), parent))
def paint(x0, y0, x1, y1, c=YEL, k=.010, z=F): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z+k, PAINT, c)
SOUTH, NORTH, EAST, WEST = V((0, -1, 0)), V((0, 1, 0)), V((1, 0, 0)), V((-1, 0, 0))
def sign(s, o, n, w, h, lines, bg=NAVY, c=WHT, d=.08):
    """board facing n; lines = (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o, ab(r)*w+ab(n)*d+UP*h, PAINT, bg, .015)
    for l in lines: text(s, l[0], l[1], o+n*(d/2+.012)+UP*l[2], r, UP, PAINT, l[3] if len(l) > 3 else c, 2)
BULB = 40; MATS[BULB] = mk('BulbGlass', None, (.80, .84, .80), .05, 0, alpha=.24)
def ycyl(s, x, y0, y1, z, r, c, n=24, mat=PAINT, r1=None, smooth=True): cyl(s, (x, y0, z), (x, y1, z), r, r1, n, mat, c, True, smooth)
def feet(s, x, w, y, d=1.2):
    for e in (-1, 1): box(s, (x+e*w, y, F+.12), (.5, d, .24), HULL, GUN, .04)

# ------------------------------------------------------------------ SHELL
LVC = [(F, .3, MECH, DARK), (F+.9, .3, PAINT, YEL), (F+1.15, .1, HULL, shade(FOREST, 1.7)), (F+4, .1, HULL, CREAM), (F+9, .1, PAINT, ORANGE), (F+9.4, .1, HULL, shade(CREAM, .8)), (C, .1, HULL, GREY)]
def wall(a, b, n, m, LV, holes=(), ribs=True):
    """wall from a to b facing n in m bays; holes = (u0, u1, z0, z1)"""
    a, b, n = V((*a, 0)), V((*b, 0)), V(n); L = (b-a).length; t = (b-a)/L; w = L/m; at = lambda u, d, z: a+t*u+n*d+UP*z; e, k = ab(t), ab(n); z0_, z1_ = LV[0][0], LV[-1][0]
    us = sorted({round(i*w, 3) for i in range(m+1)}|{q for h in holes for q in h[:2]}); zs = sorted({l[0] for l in LV}|{q for h in holes for q in h[2:]})
    for u0, u1 in zip(us, us[1:]):
        q = R.uniform(.94, 1.04)
        for z0, z1 in zip(zs, zs[1:]):
            if any(h[0]-.01 < u0 and u1 < h[1]+.01 and z0 > h[2]-.01 and z1 < h[3]+.01 for h in holes): continue
            i = max(j for j, l in enumerate(LV) if l[0] <= z0+.01); _, d, mat, c = LV[i]; fc(sh, [at(u0, d, z0), at(u1, d, z0), at(u1, d, z1), at(u0, d, z1)], n, mat, shade(c, q)); fc(col, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, OFF)
            if i == 1 and abs(z1-LV[2][0]) < .01: fc(sh, [at(u0, .3, z1), at(u1, .3, z1), at(u1, .1, z1), at(u0, .1, z1)], UP, PAINT, LV[1][3])
    for i in range(m+1):
        u = i*w
        if not ribs or any(h[0]-1.2 < u < h[1]+1.2 for h in holes): continue
        box(sh, at(u, .3, (z0_+z1_)/2), e*.8+k*.6+UP*(z1_-z0_), HULL, GREY, .08); box(col, at(u, .3, z0_+4), e*.8+k*.6+UP*8); box(sh, at(u, .63, z0_+6), e*.18+k*.07+UP*3, BAY)
def tiles(x0, y0, x1, y1, z, top, c, sz=4.):
    nx, ny = max(1, round((x1-x0)/sz)), max(1, round((y1-y0)/sz)); dx, dy = (x1-x0)/nx, (y1-y0)/ny; col.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
    for i in range(nx):
        for j in range(ny): a, b = x0+dx*i, y0+dy*j; quad(sh, a, b, a+dx, b+dy, z, FLOOR, shade(c, R.uniform(.9, 1.06))); fc(sh, [(a, b, top), (a+dx, b, top), (a+dx, b+dy, top), (a, b+dy, top)], -UP, HULL if R.random() < .7 else MECH, shade(STEEL, R.uniform(.42, .6)))
def passage(x, w, y0, y1, z, h, c, lamp=WHITE):
    fc(sh, [(x-w, y0, z), (x+w, y0, z), (x+w, y1, z), (x-w, y1, z)], UP, FLOOR, STEEL, True); fc(sh, [(x-w, y0, z+h), (x+w, y0, z+h), (x+w, y1, z+h), (x-w, y1, z+h)], -UP, HULL, GREY)
    for e in (-1, 1): q = x+e*w; fc(sh, [(q, y0, z), (q, y1, z), (q, y1, z+1.2), (q, y0, z+1.2)], (-e, 0, 0), PAINT, c); fc(sh, [(q, y0, z+1.2), (q, y1, z+1.2), (q, y1, z+h), (q, y0, z+h)], (-e, 0, 0), HULL, PALE); fc(col, [(q, y0, z), (q, y1, z), (q, y1, z+h), (q, y0, z+h)], (-e, 0, 0), HULL, OFF)
    box(sh, (x, (y0+y1)/2, z+h-.03), (w*1.2, .3, .05), lamp)
tiles(-X, YA, X, YB, F, C, CONC); ways = [(X+k*KX-KW, X+k*KX+KW, F, F+KH) for k in (-1, 1)]
wall((-X, YB), (X, YB), SOUTH, 12, LVC, ways); wall((-X, YA), (X, YA), NORTH, 12, LVC); wall((-X, YA), (-X, YB), EAST, 2, LVC); wall((X, YA), (X, YB), WEST, 2, LVC)
for k in (-1, 1):
    x = k*KX; passage(x, KW, YB, YV_, F, KH, FOREST); [box(sh, (x+e*(KW+.2), YB-.32, F+KH/2+.2), (.4, .64, KH+.4), PAINT, ORANGE) for e in (-1, 1)]; box(sh, (x, YB-.32, F+KH+.2), (2*KW, .64, .4), PAINT, ORANGE)
    sign(sh, (x, YB-.6, F+KH+1.1), SOUTH, 5.4, 1.2, [('WAY OUT  VEHICLES', .42, .2), ('SIGN FOR IT FIRST', .2, -.36, YEL)], FOREST, WHT, .16); box(sh, (x, YB-.62, F+KH+1.85), (1.6, .12, .12), GREEN)
BX = [-X+2*X*i/12 for i in range(1, 12)]
for x in BX:
    [box(sh, (x, (YA+YB)/2, z), (.5, YB-YA, .3), HULL, GREY) for z in (C-.3, C-2.)]
    for i in range(6): a, b = YA+16*i/6, YA+16*(i+1)/6; cyl(sh, (x, a, C-1.9 if i % 2 else C-.4), (x, b, C-.4 if i % 2 else C-1.9), .1, None, 5, HULL, GREY, False)
for i in range(12):
    for y in (160, 168): x = -X+2*X*(i+.5)/12; box(sh, (x, y, C-.5), (5.4, 1.1, .4), HULL, DARK, .08); box(sh, (x, y, C-.72), (5., .8, .08), BAY)
for y, r, c in ((157.4, .35, ORANGE), (158.3, .2, STEEL), (170.8, .3, shade(FOREST, 2.5))): cyl(sh, (-X, y, C-1.1), (X, y, C-1.1), r, None, 12, HULL, c, False)
for y in (YA+.75, YB-.75): box(sh, (0, y, F+13.0), (2*X, .3, .4), HULL, YEL); [box(sh, (x, y, F+12.6), (.5, .7, .4), HULL, GREY) for x in BX]
sign(sh, (-22, YB-.75, F+10.9), SOUTH, 17, 2.4, [('FORE STORES', 1.3, .3), ('ONE OF EVERYTHING.  TWO OF NOTHING', .42, -.78, YEL)], FOREST, WHT, .2)
sign(sh, (22, YB-.75, F+10.9), SOUTH, 17, 2.4, [('IF IT FITS', .8, .5), ('IT IS THE WRONG PART', .6, -.55, YEL)], DRED, WHT, .2)
for e, t, u in ((-1, 'PORT END', 'STARBOARD END IS AT THE OTHER END'), (1, 'STARBOARD END', 'TURN ROUND FOR PORT')): sign(sh, (e*(X-.75), 166.5, F+9.2), (-e, 0, 0), 9, 2, [(t, .85, .28), (u, .27, -.6, YEL)], NAVY, WHT, .2)

# ------------------------------------------------------------------ THE SPARE FIGHTER, still on its frame like a model kit
GX, GY, GW, GZ, GH = -24., 158.6, 18., F+.7, 10.5; b_ = .34; kit = lambda c, d, ch=.06: box(rk, c, d, PAINT, KITC, ch)
for z in (GZ, GZ+GH/2, GZ+GH): kit((GX, GY, z), (GW+b_, b_, b_))
for x in (-9, -3, 3, 9): kit((GX+x, GY, GZ+GH/2), (b_, b_, GH))
for x in (-8, 0, 8): solid(rk, (GX+x-.35, GY-1.5, F), (GX+x+.35, GY+1.5, F+.55), HULL, YEL, .05); [cyl(rk, (GX+x, GY+e*1.3, F+.5), (GX+x, GY, GZ+2.2), .09, None, 8, PAINT, GUN) for e in (-1, 1)]
box(col, (GX, GY, F+5), (GW+.4, 1.6, 10))
[kit((GX+x, GY, z), (.46, .46, .46), .04) for x in (-9, -3, 3, 9) for z in (GZ, GZ+GH/2, GZ+GH)]
def tab(x, z, n, w=.9): kit((x, GY+.02, z), (w, .22, .5), .03); text(rk, n, .3, (x, GY+.14, z), (-1, 0, 0), UP, PAINT, NAVY, 2)
def gate(x0, z0, x1, z1): cyl(rk, (x0, GY, z0), (x1, GY, z1), .09, None, 6, PAINT, KITC)
Z1, Z2 = GZ+GH*.25, GZ+GH*.75
for k in (-1, 1):                                                                            # the two wings
    x = GX+6*k; r = 2.35; p = [V((x+r*math.cos(math.pi*j/3), GY, Z2+r*math.sin(math.pi*j/3))) for j in range(6)]; ycyl(rk, x, GY-.1, GY+.1, Z2, r, shade(KITC, .85), 6, PAINT, None, False)
    for j in range(6):
        a, b = p[j], p[(j+1) % 6]; cyl(rk, a, b, .15, None, 8, PAINT, KITC); cyl(rk, a, (x, GY, Z2), .1, None, 6, PAINT, KITC)
        for t in (.33, .66): cyl(rk, a.lerp(V((x, GY, Z2)), t), b.lerp(V((x, GY, Z2)), t), .07, None, 5, PAINT, KITC)
    ycyl(rk, x, GY-.3, GY+.3, Z2, .55, KITC); [gate(x+e*2.3, Z2, x+e*3, Z2) for e in (-1, 1)]; tab(x+1.9*k, Z2-2.2, 'B2' if k > 0 else 'B1')
for k in (-1, 1):                                                                            # cockpit, in two halves
    x = GX+1.45*k; cabin.blob(rk, (x, GY+.1, Z2), (1.18, .95, 1.18), PAINT, KITC, 1., 26); ycyl(rk, x, GY-.12, GY+.12, Z2, 1.27, shade(KITC, .9), 32); gate(x, Z2+1.2, x, GZ+GH); gate(x, Z2-1.2, x, GZ+GH/2)
    if k > 0: ycyl(rk, x, GY+.9, GY+1.1, Z2, .62, shade(KITC, .8), 8); [cyl(rk, (x, GY+1.08, Z2), (x+.6*math.cos(math.pi*j/4), GY+1.08, Z2+.6*math.sin(math.pi*j/4)), .05, None, 5, PAINT, KITC) for j in range(8)]
tab(GX, Z2-2.1, 'A1  A2', 1.6)
for i in range(3):                                                                           # engines
    x = GX-7.6+1.6*i; [cyl(rk, (x, GY, Z1+a), (x, GY, Z1+b), q, w, 20, PAINT, KITC) for a, b, q, w in ((-1.5, .5, .66, .3), (.5, .9, .4, .4), (.9, 1.5, .52, .52))]; [cyl(rk, (x, GY, Z1-1.2+.5*j), (x, GY, Z1-1.1+.5*j), .66-.09*j, None, 20, PAINT, shade(KITC, .85)) for j in range(3)]; gate(x, Z1+1.5, x, GZ+GH/2); gate(x, Z1-1.5, x, GZ)
tab(GX-6, Z1-2.05, 'C1 TO C3', 1.9)
for i in range(4):                                                                           # legs, one more than it needs
    x = GX-2.1+1.4*i; cyl(rk, (x, GY, Z1-1.5), (x, GY, Z1+1.7), .11, .17, 10, PAINT, KITC); cyl(rk, (x, GY, Z1-1.75), (x, GY, Z1-1.5), .5, .3, 16, PAINT, KITC); cyl(rk, (x, GY, Z1+.2), (x+.42, GY, Z1+1.6), .07, None, 8, PAINT, KITC); gate(x, Z1+1.7, x, GZ+GH/2); gate(x, Z1-1.75, x, GZ)
tab(GX, Z1+2.0, 'D1 TO D4', 1.9)
B = lambda o, r: cabin.blob(rk, o, r, PAINT, KITC, 1., 16); x = GX+4.6; z = Z1-1.9         # the pilot, life size and one colour
B((x, GY, z+1.55), (.17, .18, .2)); B((x, GY, z+1.08), (.25, .17, .36)); [cyl(rk, (x+e*.11, GY, z+.85), (x+e*.16, GY, z+.08), .10, .08, 9, PAINT, KITC) for e in (-1, 1)]; [cyl(rk, (x+e*.2, GY, z+1.3), (x+e*.62, GY, z+1.62), .07, .06, 8, PAINT, KITC) for e in (-1, 1)]; [box(rk, (x+e*.17, GY+.07, z+.05), (.14, .32, .1), PAINT, KITC, .02) for e in (-1, 1)]; kit((x, GY, z-.05), (1., .5, .1)); gate(x-.62, z+1.62, GX+3, z+1.62); gate(x+.62, z+1.62, x+1.2, Z1+.2); gate(x, z-.05, x, GZ)
x = GX+7.2; ycyl(rk, x, GY-.1, GY+.1, Z1+1., .95, KITC, 28); ycyl(rk, x, GY+.1, GY+.16, Z1+1., .74, shade(KITC, .7), 28); gate(x, Z1+1.9, x, GZ+GH/2); gate(x+.9, Z1+1., GX+9, Z1+1.); [cyl(rk, (x-.9+.6*i, GY, Z1-2.), (x-.9+.6*i, GY, Z1-.6), .08, .02, 8, PAINT, KITC) for i in range(4)]; tab(GX+4.6, Z1+1.8, 'PILOT E1', 1.9); tab(x, Z1-2.3, 'F1', .8)
sign(rk, (GX, GY+.1, GZ+GH+.95), NORTH, 11, 1.3, [('SPARE FIGHTER   SCALE 1:1', .56, .18), ('SOME ASSEMBLY REQUIRED.  GLUE NOT INCLUDED', .26, -.42, YEL)], DRED, WHT, .16)
sign(pr, (-13.2, 163.4, F+1.55), NORTH, 2.3, 2.3, [('HOW TO BUILD IT', .22, .85, YEL), ('1  OPEN BOX', .2, .45), ('2  LOSE PART D3', .2, .1), ('3  FIND PART D3', .2, -.25), ('4  FIGHTER', .2, -.6), ('PAGES 5 TO 900 ARE MISSING', .1, -.95, YEL)], NAVY, WHT, .06); [solid(pr, (-13.2+e*.9-.05, 163.3, F), (-13.2+e*.9+.05, 163.4, F+.6), PAINT, STEEL) for e in (-1, 1)]

# ------------------------------------------------------------------ THE SPARE SUN for the garden, and the cable reels
SX, SY = -40.2, 160.; solid(pr, (SX-2., SY-2., F), (SX+2., SY+2., F+1.3), PAINT, WOOD, .05); [box(pr, (SX+e*1.9, SY+g*1.9, F+.7), (.34, .34, 1.5), PAINT, shade(WOOD, .7)) for e in (-1, 1) for g in (-1, 1)]; [box(pr, (SX, SY+2.02, F+.25+.4*i), (3.7, .05, .3), PAINT, shade(WOOD, 1.15)) for i in range(3)]
cyl(pr, (SX, SY, F+1.3), (SX, SY, F+2.9), .85, .95, 28, MECH, BRASS); [cyl(pr, (SX, SY, F+1.45+.28*i), (SX, SY, F+1.57+.28*i), 1.04, None, 28, MECH, shade(BRASS, 1.2)) for i in range(5)]; ball = [(.95, 2.9), (1.1, 3.3), (1.8, 4.1), (2.35, 5.0), (2.5, 5.9), (2.3, 6.9), (1.75, 7.7), (.95, 8.2), (0, 8.35)]; lathe(pr, (SX, SY, F), ball, 36, BULB, OFF)
for e in (-1, 1): cyl(pr, (SX+e*.3, SY, F+2.9), (SX+e*1.0, SY, F+5.4), .05, None, 6, PAINT, STEEL)
P = [V((SX-1+.2*i, SY, F+5.4+(.5 if i % 2 else 0))) for i in range(11)]; [cyl(pr, a, b, .045, None, 6, EMBER, OFF) for a, b in zip(P, P[1:])]; cyl(col, (SX, SY, F), (SX, SY, F+8), 2.4, None, 12)
sign(pr, (SX, SY+2.3, F+1.8), NORTH, 3.8, 1.3, [('SPARE SUN (GARDEN)', .3, .3), ('DO NOT LOOK AT IT', .17, -.1, YEL), ('THE SWITCH IS NOT A TOY', .17, -.4, YEL)], NAVY, WHT, .06); solid(pr, (SX+2.6, SY+1.5, F), (SX+2.9, SY+1.8, F+1.2), PAINT, STEEL); box(pr, (SX+2.75, SY+1.72, F+1.35), (.5, .3, .5), PAINT, YEL, .03); cyl(pr, (SX+2.75, SY+1.86, F+1.35), (SX+2.75, SY+2.02, F+1.24), .06, None, 10, PAINT, DRED)
def reel(x, y, z, r, c, name):
    for e in (-1, 1): ycyl(pr, x, y+e*.62-.06, y+e*.62+.06, z+r, r, WOOD, 30); ycyl(pr, x, y+e*.62-.09, y+e*.62+.09, z+r, .16, GUN, 12, MECH)
    for i in range(8): ycyl(pr, x, y-.56+.14*i, y-.42+.14*i, z+r, r*(.74+.03*(i % 2)), shade(c, 1-.1*(i % 2)), 24)
    text(pr, name, .17, (x, y+.70, z+r*1.62), (-1, 0, 0), UP, PAINT, WHT, 2); box(col, (x, y, z+r), (2*r, 1.4, 2*r))
for x, y, z, r, c, n in ((-11.9, 158, F, 1.4, ORANGE, 'LONG'), (-8.9, 158, F, 1.4, SKYB, 'LONGER'), (-10.4, 158, F+2.42, 1.4, YEL, 'WAS LONG'), (-10.4, 160.6, F, .9, shade(FOREST, 3), 'SHORT')): reel(x, y, z, r, c, n)

# ------------------------------------------------------------------ THE CAROUSEL: round shelves that turn opposite ways, and the arm that serves them
TX, TY, TR = 0., 160.4, 3.3; BIN = (ORANGE, YEL, SKYB, shade(FOREST, 2.5), DRED, CREAM, PALE); cyl(rk, (TX, TY, F), (TX, TY, F+12.1), .5, None, 20, HULL, STEEL); cyl(rk, (TX, TY, F), (TX, TY, F+.5), TR+.15, None, 40, HULL, DARK); cyl(rk, (TX, TY, F+11.6), (TX, TY, F+12.2), TR+.15, None, 40, HULL, DARK); cyl(rk, (TX, TY, F+12.1), (TX, TY, C-.3), .7, None, 16, HULL, GREY, False); cyl(col, (TX, TY, F), (TX, TY, F+12), TR+.1, None, 16)
def shelves(n, levels):
    s = proto('Shelves'+n)
    for l in levels:
        z = .75+1.8*l; cyl(s, (0, 0, z), (0, 0, z+.1), TR, None, 40, PAINT, STEEL); cyl(s, (0, 0, z-.05), (0, 0, z+.16), .62, None, 20, HULL, ORANGE)
        for i in range(14):
            s.mat(M.Translation((0, 0, z+.1)) @ M.Rotation(2*math.pi*i/14, 4, 'Z')); c = shade(R.choice(BIN), R.uniform(.8, 1.1)); h = R.uniform(.7, 1.25)
            if R.random() < .12: continue
            if R.random() < .7: box(s, (0, 2.35, h/2), (.95, 1.5, h), PAINT, c, .03); fc(s, [(-.3, 3.106, h*.4), (.3, 3.106, h*.4), (.3, 3.106, h*.75), (-.3, 3.106, h*.75)], NORTH, PAINT, WHT)
            else: cyl(s, (0, 2.5, 0), (0, 2.5, h), .42, None, 14, PAINT, c); cyl(s, (0, 2.5, h), (0, 2.5, h+.08), .2, None, 10, MECH, GUN)
        s.mat(M())
    return s
move('Spin_Y_2_CarouselA', shelves('A', (0, 2, 4)), (TX, TY, F)); move('Spin_Y_-2_CarouselB', shelves('B', (1, 3, 5)), (TX, TY, F))
sign(rk, (TX, TY+TR+.2, F+11.9), NORTH, 5.4, 1.0, [('SMALL PARTS', .5, .14), ('THEY COME ROUND AGAIN', .18, -.3, YEL)], NAVY, WHT, .1)
AX, AY = 5.9, 160.6; solid(pr, (AX-.7, AY-.7, F), (AX+.7, AY+.7, F+.5), HULL, YEL, .06); cyl(pr, (AX, AY, F+.5), (AX, AY, F+1.4), .42, None, 20, HULL, DARK); a = proto('PickArm'); cyl(a, (0, 0, 0), (0, 0, .5), .5, None, 20, HULL, ORANGE); [cyl(a, p, q, r, r*.85, 14, HULL, ORANGE) for p, q, r in (((0, 0, .4), (.5, .2, 2.5), .26), ((.5, .2, 2.5), (-1.0, .5, 3.6), .2))]; [ycyl(a, x, y-.32, y+.32, z, r, GUN, 16, MECH) for x, y, z, r in ((0, 0, .45, .34), (.5, .2, 2.5, .32), (-1.0, .5, 3.6, .24))]; cyl(a, (-1.0, .5, 3.6), (-1.35, .55, 2.9), .13, None, 10, MECH, STEEL); box(a, (-1.37, .55, 2.55), (.6, .5, .5), PAINT, SKYB, .03); [box(a, (-1.37+e*.36, .55, 2.65), (.06, .3, .6), MECH, GUN) for e in (-1, 1)]; text(a, 'GARY', .24, (.05, .53, .16), (-1, 0, 0), UP, PAINT, BLK, 2); move('Swing_Y_7_55_PickArm', a, (AX, AY, F+1.4))
rail(rk, (-4.4, 164.2, F), (7.8, 164.2, F)); rail(rk, (7.8, 164.2, F), (7.8, 157, F)); rail(rk, (-4.4, 164.2, F), (-4.4, 157, F)); sign(rk, (5.8, 164.28, F+.8), NORTH, 2.4, .5, [('GARY IS WORKING.  WAVE', .13, 0)], DRED, WHT, .04)

# ------------------------------------------------------------------ STARBOARD: a wall of drawers below, shelves and lost property above
M0, MY = 12., 162.5; box(rk, ((M0+X)/2, (YA+MY)/2, UZ-.17), (X-M0, MY-YA, .3), HULL, GUN); quad(rk, M0, YA, X, MY, UZ, FLOOR, STEEL); col.face([(M0, YA, UZ), (X, YA, UZ), (X, MY, UZ), (M0, MY, UZ)]); fc(col, [(M0, YA, UZ-.32), (X, YA, UZ-.32), (X, MY, UZ-.32), (M0, MY, UZ-.32)], -UP, HULL, OFF); fc(col, [(M0, MY, UZ-.32), (X, MY, UZ-.32), (X, MY, UZ), (M0, MY, UZ)], NORTH, HULL, OFF)
SX0, SX1 = 43.4, 45.2; LZ, LY, LX = F+2.75, MY+4.3, 1.5                                  # the stair turns on a landing half way, so that its foot is on open floor
flight(rk, SX0, SX1, MY, LY, UZ, LZ); solid(rk, (SX0, LY, LZ-.18), (SX1, LY+LX, LZ), FLOOR, STEEL); rail(rk, (SX0, LY+LX, LZ), (SX1, LY+LX, LZ)); rail(rk, (SX1, LY+LX, LZ), (SX1, LY, LZ))
for s in (rk, col): s.mat(M.Translation((SX0, LY+LX/2, 0)) @ M.Rotation(math.pi/2, 4, 'Z'))
flight(rk, -LX/2+.06, LX/2-.06, 0, 4.3, LZ, F)
for s in (rk, col): s.mat(M())
[solid(rk, (x-.08, y-.08, F), (x+.08, y+.08, LZ-.18), HULL, ORANGE) for x in (SX0+.1, SX1-.1) for y in (LY+.1, LY+LX-.1)]
rail(rk, (M0, MY-.05, UZ), (SX0, MY-.05, UZ)); rail(rk, (M0+.05, YA+.8, UZ), (M0+.05, MY, UZ))
for i in range(int((X-M0)/.8)): a = M0+.8*i; fc(rk, [(a, MY+.012, UZ-.3), (a+.8, MY+.012, UZ-.3), (a+.8, MY+.012, UZ-.04), (a, MY+.012, UZ-.04)], NORTH, PAINT, YEL if i % 2 else BLK)
for x in (12.4, 18.6, 24.8, 31, 37.2, 43): solid(rk, (x-.15, MY-.4, F), (x+.15, MY-.1, UZ-.3), HULL, ORANGE); box(rk, (x, (YA+MY)/2, UZ-.45), (.2, MY-YA, .28), HULL, ORANGE)
for x in (15.5, 21.7, 27.9, 34.1, 40.3): box(rk, (x, 159.6, UZ-.38), (3.6, .3, .1), WHITE)
KIND = ('BOLTS', 'OTHER BOLTS', 'BOLTS?', 'NUTS', 'SCREWS, LEFT', 'SCREWS, RIGHT', 'WASHERS', 'SQUEAKS', 'LEFT OVER'); D0, D1 = 13.2, 42.9; dw = (D1-D0)/len(KIND); solid(rk, (D0, YA+.1, F), (D1, YA+1.1, F+3.9), HULL, shade(FOREST, 1.3), .03)
for i, t in enumerate(KIND):
    a = D0+dw*i; sign(rk, (a+dw/2, YA+1.12, F+4.35), NORTH, dw-.2, .6, [(t, .28 if len(t) < 12 else .23, 0)], (NAVY, DRED, SKYB)[i % 3], WHT, .06)
    for j in range(6):
        for l in range(9):
            w = (dw-.16)/6; x, z = a+.08+w*j, F+.14+.41*l; o = .28 if R.random() < .025 else .03; c = shade(PALE if (i+l) % 2 else CREAM, R.uniform(.7, 1.)); box(rk, (x+w/2, YA+1.1+o/2, z+.19), (w-.05, o, .35), PAINT, c); box(rk, (x+w/2, YA+1.12+o, z+.13), (.16, .04, .03), PAINT, BRASS); fc(rk, [(x+w*.3, YA+1.104+o, z+.22), (x+w*.7, YA+1.104+o, z+.22), (x+w*.7, YA+1.104+o, z+.31), (x+w*.3, YA+1.104+o, z+.31)], NORTH, PAINT, WHT)
lad = proto('Ladder'); [cyl(lad, (e*.32, .75, .1), (e*.32, .12, 4.0), .035, None, 8, PAINT, WOOD) for e in (-1, 1)]; [cyl(lad, (-.32, .75-.06*i-.05, .5+.38*i), (.32, .75-.06*i-.05, .5+.38*i), .028, None, 6, PAINT, WOOD) for i in range(9)]; [cyl(lad, (e*.32-.04, .75, .1), (e*.32+.04, .75, .1), .1, None, 12, MECH, GUN) for e in (-1, 1)]; move('Slide_X_1_900_Ladder', lad, (28, YA+1.3, F)); cyl(rk, (D0, YA+1.35, F+4.02), (D1, YA+1.35, F+4.02), .04, None, 8, MECH, STEEL)
def crate(x, y, w, d, h=.5): solid(pr, (x-w/2, y-d/2, F), (x+w/2, y+d/2, F+h), PAINT, WOOD, .03); [box(pr, (x, y+d/2+.02, F+h*(.25+.5*i)), (w-.1, .04, h*.4), PAINT, shade(WOOD, 1.2)) for i in range(2)]
def tag(x, y, *l, w=2.2): sign(pr, (x, y, F+.32), NORTH, w, .5, [(l[0], .17, .09), (l[1], .1, -.13, YEL)], NAVY, WHT, .04)
def bell(s, r, L): old = s.M.copy(); s.mat(old @ M.Rotation(math.pi/2, 4, 'X')); fighter.nozzle(s, (0, 0), L, r, L, 24); s.mat(old)
for i, (x, r, L) in enumerate(((15.4, .85, 1.7), (17.6, .85, 1.7))): crate(x, 160.4, 2.0, 2.2); put(x, 160.4, F+.52, 0, lambda s, c, r=r, L=L: bell(s, r, L)); box(col, (x, 160.4, F+1.3), (1.6, 1.6, 1.7))
tag(16.5, 161.6, 'FIGHTER ENGINES', 'KEEP BELL END DOWN')
crate(22, 160.4, 3.4, 2.2)                                                                   # turret barrels
for e in (-1, 1):
    for x0, x1, r, c in ((-1.6, .2, .26, PALE), (.2, 1.4, .17, GUN), (1.4, 1.75, .24, DARK)): cyl(pr, (22+x0, 160.4+e*.5, F+1.0), (22+x1, 160.4+e*.5, F+1.0), r, None, 18, HULL, c)
    [box(pr, (22+x, 160.4+e*.5, F+.66), (.2, .6, .34), PAINT, shade(WOOD, .7)) for x in (-1, .9)]
tag(22, 161.6, 'TURRET BARRELS', 'POINT AT PORT, NOT AT PEOPLE', w=2.6); box(col, (22, 160.4, F+.9), (3.5, 1.7, .9))
crate(28, 160.4, 3.2, 2.2)                                                                   # cabin windows in a rack
for i in range(6): y = 159.7+.26*i; box(pr, (28, y, F+1.55), (2.4, .05, 1.7), GLASS, OFF); [box(pr, (28+e*1.25, y, F+1.55), (.12, .1, 2.0), PAINT, ORANGE) for e in (-1, 1)]; [box(pr, (28, y, F+1.55+e*.93), (2.4, .1, .12), PAINT, ORANGE) for e in (-1, 1)]
tag(28, 161.6, 'WINDOWS, CABIN', 'SPACE SOLD SEPARATELY'); box(col, (28, 160.4, F+1.5), (2.7, 1.6, 2.1))
crate(34, 160.4, 3.4, 2.2)                                                                   # shutter blades of a main thruster
for i in range(5):
    y = 159.75+.3*i; P = [(-1.5, .5), (1.2, .5), (1.55, 1.2), (.9, 2.6), (-.2, 3.35), (-1.0, 2.4), (-1.5, 1.4)]; q = [V((34+a, y, F+b)) for a, b in P]; c = shade(STEEL, .8+.08*i)
    for d, n in ((-.05, SOUTH), (.05, NORTH)): p = [e+YV*d for e in q]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(n) > 0 else p[::-1]; pr.face(p, HULL, c)
    m = sum(q, V())/7; [fc(pr, [a-YV*.05, b-YV*.05, b+YV*.05, a+YV*.05], (a+b)/2-m, PAINT, ORANGE) for a, b in zip(q, q[1:]+q[:1])]
tag(34, 161.6, 'SHUTTER BLADES', 'SHARP.  ASK HOW WE KNOW'); box(col, (34, 160.4, F+1.6), (3.0, 1.5, 2.6))
crate(39.6, 160.4, 2.8, 2.2); o = V((39.6, 160.4, F+1.85))                                  # the ship's wheel
for i in range(8): e = V((math.cos(math.pi*i/4), 0, math.sin(math.pi*i/4))); u = V((math.cos(math.pi*(i+1)/4), 0, math.sin(math.pi*(i+1)/4))); cyl(pr, o, o+e*1.3, .055, None, 8, PAINT, WOOD); cyl(pr, o+e*.95, o+u*.95, .09, None, 8, PAINT, shade(WOOD, .8)); cabin.blob(pr, o+e*1.3, (.08, .08, .08), PAINT, BRASS, 1., 8)
ycyl(pr, 39.6, 160.25, 160.55, F+1.85, .24, BRASS, 18, MECH); [cyl(pr, (39.6+e*.7, 160.4, F+.5), (39.6, 160.4, F+1.8), .06, None, 7, PAINT, GUN) for e in (-1, 1)]; tag(39.6, 161.6, "SHIP'S WHEEL", 'CONNECTED TO NOTHING'); box(col, (39.6, 160.4, F+1.5), (2.4, .6, 2.4))
def shelf(x0, x1, y0, y1, z, n, gap):
    m = max(1, round((x1-x0)/2.4)); w = (x1-x0)/m; box(col, ((x0+x1)/2, (y0+y1)/2, z+n*gap/2), (x1-x0, y1-y0, n*gap)); [box(rk, (x0+w*i, y, z+n*gap/2), (.09, .09, n*gap), PAINT, ORANGE) for i in range(m+1) for y in (y0+.05, y1-.05)]
    for l in range(n):
        q = z+.1+gap*l; box(rk, ((x0+x1)/2, (y0+y1)/2, q), (x1-x0, y1-y0, .06), PAINT, STEEL)
        for i in range(m):
            x = x0+w*i+.12
            while x < x0+w*(i+1)-.5:
                d = min(R.uniform(.4, .95), x0+w*(i+1)-.1-x); h = R.uniform(.35, gap-.25); c = shade(R.choice(BIN+(WOOD, WOOD)), R.uniform(.7, 1.05)); R.random() < .9 and (box(rk, (x+d/2, (y0+y1)/2+.05, q+.03+h/2), (d-.05, y1-y0-.2, h), PAINT, c), fc(rk, [(x+d*.25, y1-.044, q+h*.4), (x+d*.75, y1-.044, q+h*.4), (x+d*.75, y1-.044, q+h*.7), (x+d*.25, y1-.044, q+h*.7)], NORTH, PAINT, WHT)); x += d+.03
shelf(22, 45.2, YA+.9, YA+2.3, UZ, 4, 1.35)
for x, t in ((26, 'FILTERS'), (33.6, 'FILTERS FOR FILTERS'), (41, 'DO NOT OPEN')): sign(rk, (x, YA+2.36, UZ+5.85), NORTH, 5.4, .7, [(t, .36, 0)], (SKYB, FOREST, DRED)[int(x) % 3], WHT, .06)
sign(rk, (16.6, YA+.85, UZ+5.2), NORTH, 7.6, 1.5, [('LOST PROPERTY', .75, .22), ('41 LEFT BOOTS.  1 MOON', .28, -.48, YEL)], SKYB, WHT, .12); shelf(18.6, 21.4, YA+.9, YA+2.0, UZ, 2, 1.3)
o = V((15, YA+2.3, UZ+1.75)); cyl(pr, (15, YA+2.3, UZ), (15, YA+2.3, UZ+.5), 1.0, .6, 24, HULL, DARK); cabin.blob(pr, o, (1.35, 1.35, 1.35), PAINT, (.50, .49, .46), 1., 34); cyl(col, (15, YA+2.3, UZ), (15, YA+2.3, UZ+3), 1.35, None, 10)
for i in range(18): e = V((R.uniform(-1, 1), R.uniform(-.1, 1), R.uniform(-.8, 1))).normalized(); r = R.uniform(.09, .30); cyl(pr, o+e*(1.355-r*r*.42), o+e*1.362, r, None, 14, PAINT, shade((.40, .39, .37), R.uniform(.8, 1.1)))
sign(pr, (15, YA+3.75, UZ+.35), NORTH, 1.9, .5, [('ONE MOON', .18, .08), ('OWNER PLEASE CALL', .1, -.14, YEL)], NAVY, WHT, .04)
for i in range(9): put(17.5+.42*(i % 3)*1.2, YA+3.5+.5*(i//3), UZ, 3.1+R.uniform(-.3, .3), lambda s, c, i=i: cabin.boots(s, 0, 0, shade(R.choice(BIN), .7)))
put(20.4, 159.8, UZ, -.4, lambda s, c: mach.deckchair(s, 0, 0, 0)); put(13.2, YA+4.6, UZ, .6, lambda s, c: cabin.plant(s, 0, 0, 0, 1.3, R))

# ------------------------------------------------------------------ FORWARD WALL: the counter, the giants' tools, pipes
solid(pr, (-5, 168.7, F), (5, 169.4, F+1.05), HULL, FOREST, .04); box(pr, (0, 169.05, F+1.08), (10.3, .95, .07), PAINT, WOOD, .02); [box(pr, (-4.4+1.1*i, 168.67, F+.55), (.9, .06, .75), PAINT, shade(FOREST, 1.8), .02) for i in range(9)]; quad(pr, -5, 169.4, 5, 171.6, F+.014, CLOTH, DRED)
for e in (-1, 1): solid(pr, (e*4.9-.1, 168.95, F+1.1), (e*4.9+.1, 169.15, F+3.7), PAINT, ORANGE)
sign(pr, (0, 169.05, F+4.3), SOUTH, 10.4, 1.3, [('PARTS COUNTER', .7, .16), ('BACK IN 5 MINUTES.  SINCE TUESDAY', .22, -.44, YEL)], FOREST, WHT, .2)
box(pr, (3.2, 169.0, F+3.2), (3., .16, .8), PAINT, BLK, .02); text(pr, 'NOW SERVING  0004', .24, (3.2, 168.9, F+3.2), (1, 0, 0), UP, EMBER, OFF, 2)
for x, n in ((-3.6, 'log'), (1.2, 'life')): display(pr, n, (x, 169.1, F+1.42), (-1, 0, 0), UP, 1.0 if n == 'log' else .66, .56, 6, .03); keys(pr, (x, 169.32, F+1.125), (-1, 0, 0), (0, -1, 0), .5, .16, 10, 3, .3)
put(-1.4, 169.05, F+1.115, .3, lambda s, c: cabin.cat(s, 0, 0, 0)); put(2.4, 168.95, F+1.115, 0, lambda s, c: cabin.mug(s, 0, 0, 0, YEL)); cyl(pr, (0, 168.85, F+1.115), (0, 168.85, F+1.13), .1, None, 16, PAINT, BLK); cabin.blob(pr, (0, 168.85, F+1.14), (.085, .085, .06), MECH, BRASS, 1., 14)
sign(pr, (.0, 168.64, F+.62), SOUTH, 1.7, .5, [('RING BELL', .14, .09), ('BELL IS ALSO A SPARE', .09, -.12, YEL)], NAVY, WHT, .03); shelf(-4.6, 4.2, YB-1.0, YB-.42, F, 3, 1.0)
solid(pr, (6.3, 167.6, F), (6.6, 167.9, F+1.1), PAINT, STEEL); box(pr, (6.45, 167.75, F+1.35), (.5, .4, .6), PAINT, DRED, .04); fc(pr, [(6.35, 167.53, F+1.0), (6.55, 167.53, F+1.0), (6.55, 167.545, F+1.22), (6.35, 167.545, F+1.22)], SOUTH, PAINT, WHT); sign(pr, (6.45, 167.75, F+2.05), SOUTH, 1.7, .7, [('TAKE A NUMBER', .15, .16), ('YOURS IS 7311', .15, -.12, YEL)], NAVY, WHT, .04)
for i in range(3): put(8.4+1.2*i, 168.9, F, .1*(i-1), lambda s, c: mach.deckchair(s, 0, 0, 0))
put(11.9, 169.4, F, .4, lambda s, c: cabin.plant(s, 0, 0, 0, 1.6, R)); sign(sh, (9.6, YB-.24, F+3.0), SOUTH, 3.6, .8, [('WAITING AREA', .3, .12), ('BRING A PLANT.  IT WILL GROW', .14, -.22, YEL)], SKYB)
box(sh, (-22, YB-.2, F+5.1), (25, .16, 6.4), PAINT, CREAM, .02); TY_ = YB-.42                 # tools for giants: L, jaw, colour
def tool(x, L, c, kind):
    z0, z1 = F+5.1-L/2, F+5.1+L/2
    for s, y, k, q, d in ((pr, YB-.275, 1.18, shade(CREAM, .5), .01), (pr, TY_, 1., c, .24)):
        if c is None and d > .1: continue
        W = lambda a, b, w: box(s, (x, y, (a+b)/2), (w*k, d, b-a), PAINT, q, .03 if d > .1 else 0)
        if kind == 'spanner':
            W(z0+.4, z1-.4, .34); [ycyl(s, x, y-d*.6, y+d*.6, z, .52*k, q, 20) for z in (z0+.4, z1-.4)]
            if d > .1: [box(s, (x+e*.3, y, z1+.12), (.26, d*1.2, .7), PAINT, q, .03) for e in (-1, 1)]; ycyl(s, x, y-d*.65, y+d*.65, z0+.4, .26, BLK, 6, PAINT, None, False)
        elif kind == 'driver': W(z0, z1-1.8, .7); W(z1-1.8, z1, .22)
        else: W(z0, z1-.5, .26); box(s, (x, y, z1-.4), (1.7*k, d*1.8, .75*k), PAINT, q if d < .1 else STEEL, .04 if d > .1 else 0)
for x, L, c, k in ((-33, 5.2, STEEL, 'spanner'), (-30.6, 4.6, STEEL, 'spanner'), (-28.4, 4.0, STEEL, 'spanner'), (-26.4, 3.4, STEEL, 'spanner'), (-23.8, 5.0, DRED, 'driver'), (-21.8, 4.4, YEL, 'driver'), (-18.8, 5.0, WOOD, 'hammer'), (-15.6, 4.2, WOOD, 'hammer'), (-12.4, 4.6, None, 'spanner')): tool(x, L, c, k)
sign(pr, (-12.4, YB-.5, F+2.3), SOUTH, 2.2, .7, [('BORROWED', .2, .12), ('BY SOMEONE TALL', .14, -.16, YEL)], DRED, WHT, .04); sign(pr, (-24, YB-.36, F+8.55), SOUTH, 9, .7, [('TOOLS FOR THE BIG BOLTS', .4, 0)], NAVY, WHT, .06)
for x, y, r, a in ((-31, 170.2, .8, .2), (-29, 170.5, .6, .5), (-20.6, 170.3, .8, .1)):         # and the big nuts
    ring(pr, (x, y, F), r*.55, r, 0, r*.9, 6, MECH, BRASS); cyl(col, (x, y, F), (x, y, F+r*.9), r, None, 6)
cyl(pr, (-26, 170.4, F), (-26, 170.4, F+.8), .95, None, 6, MECH, STEEL, True, False); cyl(pr, (-26, 170.4, F+.8), (-26, 170.4, F+3.1), .52, None, 20, MECH, STEEL); [cyl(pr, (-26, 170.4, F+1.4+.2*i), (-26, 170.4, F+1.5+.2*i), .57, None, 20, MECH, STEEL) for i in range(8)]; cyl(col, (-26, 170.4, F), (-26, 170.4, F+3), .95, None, 8)
for i, x in enumerate((14.2, 19.6, 25, 30.4)): solid(rk, (x-.12, YB-.6, F), (x+.12, YB-.35, F+7.4), HULL, ORANGE); [box(rk, (x, YB-1.2, F+.5+1.35*j), (.16, 1.4, .14), HULL, ORANGE) for j in range(6)]
for j in range(6):
    y = YB-.75; r = (.3, .22, .16, .26, .12, .2)[j]; c = (STEEL, ORANGE, BRASS, PALE, SKYB, GUN)[j]
    while y > YB-1.85+r: L = R.uniform(.0, 1.); cyl(rk, (13.2+L, y-r*.2, F+.57+1.35*j+r), (31.6-R.uniform(0, 1.2), y-r*.2, F+.57+1.35*j+r), r, None, 14, MECH if j % 2 else PAINT, shade(c, R.uniform(.8, 1.1))); y -= 2.08*r
box(col, (22.4, YB-1.1, F+3.8), (19, 1.7, 7.6)); sign(rk, (22.4, YB-1.96, F+8.0), SOUTH, 8, .8, [('PIPES.  NOT FOR MUSIC', .4, 0)], NAVY, WHT, .06)

# ------------------------------------------------------------------ OVERHEAD CRANE with an engine on the hook, and the floor
cr = proto('Bridge'); box(cr, (0, 0, .35), (1.0, 14.6, .7), HULL, YEL, .05); [box(cr, (0, e*7.1, .1), (3.0, .7, .5), HULL, GUN, .05) for e in (-1, 1)]; [text(cr, '8 T', .5, (e*.52, 0, .35), (0, e, 0), UP, PAINT, BLK, 2) for e in (-1, 1)]; box(cr, (0, 2.4, .85), (1.6, 1.4, .5), HULL, ORANGE, .05); [cyl(cr, (e*.12, 2.4, 0), (e*.12, 2.4, -2.2), .025, None, 5, PAINT, GUN, False) for e in (-1, 1)]; box(cr, (0, 2.4, -2.3), (.5, .4, .5), HULL, YEL, .05); [cyl(cr, (0, 2.4, -2.5), (e*.5, 2.4+g*.5, -3.1), .02, None, 5, PAINT, GUN, False) for e in (-1, 1) for g in (-1, 1)]; cr.mat(M.Translation((0, 2.4, -5.0))); bell(cr, 1.0, 1.9); cr.mat(M()); box(cr, (0, 0, -.08), (.2, .2, .16), RED); move('Slide_X_1_3000_Crane', cr, (0, 164, F+13.25))
for y in (164.75, 168.2): paint(-X+1.2, y-.07, X-3.4, y+.07, YEL)
for i in range(18): x = -X+3+4.6*i; paint(x, 166.42, x+2, 166.54, WHT)
for x, y, a in ((33.5, 169.7, 1.7), (-33.4, 165.4, -.5)): put(x, y, F, a, lambda s, c: deep.truck(s, c, 0, 0, 0))
def pallets(s, c, n=6):
    for i in range(n): z = .16*i; [box(s, (0, k*.45, z+.13), (1.2, .28, .03), PAINT, shade(WOOD, .8+.1*(i % 4))) for k in (-1, 0, 1)]; [box(s, (k*.5, 0, z+.06), (.1, 1.2, .1), PAINT, shade(WOOD, .7)) for k in (-1, 0, 1)]
    box(c, (0, 0, .08*n), (1.2, 1.2, .16*n))
for x, y, a, n in ((-44, 170.2, .1, 9), (-42.6, 170.3, -.1, 5), (10.2, 158, 0, 7)): put(x, y, F, a, lambda s, c, n=n: pallets(s, c, n))
for x, y in ((36.2, 169.2), (-6.2, 165.2), (8.6, 165.2), (-31.6, 165.2)): put(x, y, F, 0, lambda s, c: mach.cone(s, 0, 0))
GLX, GLY = 41.6, 170.3; cyl(pr, (GLX, GLY, F), (GLX, GLY, F+.5), .3, .42, 18, PAINT, DRED); pr.mat(M.Translation((GLX, GLY, F+.5)))      # the glue, as far from the kit as it gets
N = 24; sec = [(z, .62-.10*z/2.4, .62*(1-z/2.4)+.05) for z in (0., .5, 1., 1.5, 2., 2.4)]; pt = lambda q, j: V((q[1]*math.cos(2*math.pi*j/N), q[2]*math.sin(2*math.pi*j/N), q[0]))
for a, b in zip(sec, sec[1:]): [fc(pr, [pt(a, j), pt(a, j+1), pt(b, j+1), pt(b, j)], pt(a, j+.5)-V((0, 0, a[0])), PAINT, WHT if a[0] else ORANGE) for j in range(N)]
box(pr, (0, 0, 2.45), (1.1, .14, .2), PAINT, STEEL); pr.face([pt(sec[0], j) for j in range(N)][::-1], PAINT, ORANGE); text(pr, 'GLUE', .24, (0, -.475, 1.05), (1, 0, 0), V((0, .235, .97)), PAINT, DRED, 2); pr.mat(M()); cyl(col, (GLX, GLY, F), (GLX, GLY, F+3), .6, None, 8); sign(pr, (GLX, GLY-.75, F+.28), SOUTH, 1.8, .4, [('KIT IS 65 M THAT WAY', .12, 0)], NAVY, WHT, .04)
SOCK += [(f'Light_Store_{i}', V((x, 165.5, F+11.4))) for i, x in enumerate((-39, -23.5, -8, 8, 23.5, 39))]+[(f'Light_Room_Under{i}', V((x, 160, F+4.7))) for i, x in enumerate((17, 28, 39))]+[('Light_Room_Counter', V((0, 170.3, F+3.4))), ('Light_Room_Lost', V((16.5, 160, UZ+3.8))), ('Light_Room_Kit', V((-24, 162.5, F+4)))]

import escape; escape.fit('fore', [sh, rk, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sh.fine = (24, 6); root = add('ForeStores', None); obs = [add(s.name, mesh(s), root) for s in (sh, rk, pr)]; cache = {}; made = {}
for n, s, m, p in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); assert n not in made, n; made[n] = add(n, cache[s.name], made[p] if p else root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, list(made.values()), 7, 32, .36)
print('tris', sum(len(o.data.polygons) for o in vis if o.data), {k: len(v.polygons) for k, v in cache.items()}, [len(o.data.polygons) for o in obs], 'nodes', len(vis))
export(f'{OUT}/interior_stores.glb', vis, export_tangents=True)
croot = add('StoresCollisionRoot', None); cs = [croot, add('StoresCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_stores_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='fore_stores', label='Fore stores', file='interior_stores.glb', collider='interior_stores_collider.glb', min=[-X, F, -YV_], max=[X, C, -YA], lights=[]), open(f'{OUT}/hall_stores.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.07, .068, .06, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 3200 if 'Store' in n else 200; l.color = (1, .92, .8); l.shadow_soft_size = 1. if 'Store' in n else .2; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 6; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = F+1.7; G = UZ+1.7; VW = {'way': ((-KX, 173, E), (-22, 160, F+4), 13), 'kit': ((-17, 169, E), (-26, 158, F+5.4), 13), 'kit2': ((-19, 163, E), (-20, 158, F+2.4), 16), 'sun': ((-34.5, 167.5, E), (-41, 159, F+4), 14), 'reel': ((-6.4, 166, E), (-11, 158, F+2), 15), 'car': ((-5, 168, E), (1.5, 160, F+5), 13), 'arm': ((9, 167.5, E), (3, 160, F+3), 15), 'count': ((-4, 163.2+1.4, E), (1, 170, F+2), 14), 'draw': ((13.2, 158.4, E), (30, 157.4, F+2), 13), 'big': ((42, 164.6, E), (28, 160, F+1.6), 14), 'stair': ((36, 167, E), (45, 162, F+4), 13), 'lost': ((21.5, 161.8, G), (15, 157, UZ+2), 14), 'up': ((24, 161.4, G), (44, 158, UZ+1.8), 14), 'tools': ((-12, 163, E), (-24, 172, F+4.6), 13), 'pipes': ((13, 165, E), (26, 172, F+3.6), 14), 'glue': ((37.8, 166.5, E), (42, 170.6, F+1.5), 17), 'long': ((44, 166.5, F+8), (-10, 164, F+5), 13), 'long2': ((-44.5, 167, E), (0, 164, F+4.6), 14)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/fs_{k}.png'; bpy.ops.render.render(write_still=True)
