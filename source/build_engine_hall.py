"""An engine hall: 72 x 37 x 56 m round the front end of one main thruster. SIDE=S builds engine one to starboard, SIDE=P engine two to port. Same origin, axes and deck grid as the shell.
Writes interior_engine_<side>.glb, its collider and hall_engine_<side>.json.   usage: SIDE=S python build_engine_hall.py <texdir> <outdir> 0 [render_dir [views [quick]]]
Everything is modelled to starboard; to port the sections carry a mirror, and txt() keeps writing readable."""
from hall_kit import *
import os, json, halls, deep, mach, cabin
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; MX = M.Scale(sx, 4, (1, 0, 0)); ONE = sx > 0
H = halls.ENGINE; X0, X1, YA, YB, F, C, WX, CY = (H[k] for k in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1', 'way_x', 'cross_y')); AX, AZ = H['axis']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); COPPER = (.72, .30, .12); LAG = (.66, .67, .64); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); FROST = (.80, .86, .90)
TEAM, TEAM2 = ((.06, .30, .32), (.10, .46, .48)) if ONE else ((.42, .10, .06), (.70, .20, .08)); NAME = 'ENGINE ONE' if ONE else 'ENGINE TWO'
sh, en, gal, pr = [Sec('Engine_'+n) for n in ('Shell', 'Machine', 'Gallery', 'Props')]; ITEMS = []; SOCK = []; R.seed(21 if ONE else 22)
for s in (sh, en, gal, pr, col): s.mat(MX)
PLASMA = 40; MATS[PLASMA] = mk('EnginePlasma', None, (0, 0, 0), 1, 0, (.10, .38, 1) if ONE else (.30, .22, 1), 6)
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def txt(s, t, size, o, right, c=WHT, up=UP, res=2): f = s.flip; s.flip = False; text(s, t, size, o, V(right)*sx, up, PAINT, c, res); s.flip = f      # the turned direction already faces it the right way
W = lambda x, y, z=0.: V((sx*x, y, z))
def put(x, y, z, a, fn): place(pr, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z'), fn)      # props that must not be mirrored
def along(s, y=0.): s.mat(MX @ M.Translation((AX, y, AZ)) @ M.Rotation(-math.pi/2, 4, 'X'))      # height of a lathe becomes y, round the thruster's axis

# ------------------------------------------------------------------ SHELL
nx, ny = 18, 9; dx, dy = (X1-X0)/nx, (YB-YA)/ny
for i in range(nx):
    for j in range(ny): x, y = X0+dx*i, YA+dy*j; quad(sh, x, y, x+dx, y+dy, F, FLOOR, shade(WARM, R.uniform(.72, .86))); fc(sh, [(x, y, C), (x+dx, y, C), (x+dx, y+dy, C), (x, y+dy, C)], (0, 0, -1), HULL if (i+j) % 3 else MECH, shade(STEEL, R.uniform(.42, .6)))
col.face([(X0, YA, F), (X1, YA, F), (X1, YB, F), (X0, YB, F)])
LV = [(F, .4, MECH, DARK), (F+1.6, .4, PAINT, YEL), (F+1.9, .1, HULL, shade(TEAM, 1.5)), (-16, .1, HULL, shade(CREAM, .85)), (-8, .1, PAINT, TEAM2), (-7.5, .1, HULL, shade(CREAM, .95)), (0, .1, HULL, CREAM), (2.6, .1, HULL, CREAM), (6, .1, PAINT, TEAM2), (6.5, .1, HULL, shade(CREAM, .85)), (16, .1, MECH, GREY), (20, .1, HULL, STEEL), (C, .1, HULL, GREY)]
def wall(o, t, n, L, m, hole=None):
    o, t, n = V(o), V(t), V(n); w = L/m; at = lambda u, d, z: o+t*u+n*d+UP*z; a = V([abs(e) for e in t]); k = V([abs(e) for e in n])
    for i in range(m):
        q = R.uniform(.93, 1.05)
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            spans = [(i*w, (i+1)*w)]
            if hole and z0 == 0: spans = [(a_, b_) for a_, b_ in ((i*w, min((i+1)*w, hole-.96)), (max(i*w, hole+.96), (i+1)*w)) if b_-a_ > .01]
            for u0, u1 in spans: fc(sh, [at(u0, d0, z0), at(u1, d0, z0), at(u1, d0, z1), at(u0, d0, z1)], n, mat, shade(c, q))
            if d0 > d1: fc(sh, [at(i*w, d0, z1), at((i+1)*w, d0, z1), at((i+1)*w, d1, z1), at(i*w, d1, z1)], UP, mat, c)
        for z in (-22, -12, -4, 11): 
            if R.random() < .55: box(sh, at((i+R.uniform(.35, .65))*w, .16, z), a*R.uniform(1.6, 3.2)+k*.16+UP*R.uniform(1.2, 2.4), HULL, shade(CREAM, R.uniform(.6, .9)), .05)
        if i:
            for z0, z1, dp, wd in ((F, -10, 1.3, 1.3), (-10, 12, .9, 1.0), (12, C, 1.4, 1.2)): box(sh, at(i*w, dp/2, (z0+z1)/2), a*wd+k*dp+UP*(z1-z0), HULL, GREY, .08)
            box(col, at(i*w, .65, F+9), a*1.3+k*1.3+UP*18); box(sh, at(i*w, 1.33, F+2), a*.9+k*.06+UP*3, PAINT, YEL); box(sh, at(i*w, 1.37, F+2), a*.2+k*.03+UP*2.8, PAINT, BLK)
            for z in (-18, -5, 17): box(sh, at(i*w, 1.34 if z < -10 or z > 12 else .94, z), a*.2+k*.08+UP*4, BAY)
    for u0, u1, z0, z1 in ((0, L, F, 0), (0, L, 2.6, 6), *(((0, hole-.96, 0, 2.6), (hole+.96, L, 0, 2.6)) if hole else ((0, L, 0, 2.6),))): fc(col, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, OFF)
LX, LY = X1-X0, YB-YA
wall((X0, YB, 0), (1, 0, 0), (0, -1, 0), LX, 8, WX-X0); wall((X0, YA, 0), (1, 0, 0), (0, 1, 0), LX, 7); wall((X0, YA, 0), (0, 1, 0), (1, 0, 0), LY, 4, CY-YA); wall((X1, YA, 0), (0, 1, 0), (-1, 0, 0), LY, 4)
def passage(a, b, t, n, c):
    """short way through a bulkhead, from a to b, seen from inside"""
    a, b, t, n = V(a), V(b), V(t), V(n); k = n*.96; h = UP*2.6
    fc(sh, [a-k, b-k, b+k, a+k], UP, FLOOR, STEEL, True); fc(sh, [a-k+h, b-k+h, b+k+h, a+k+h], -UP, HULL, GREY)
    for sg in (-1, 1): q = k*sg; fc(sh, [a+q, b+q, b+q+UP*1.2, a+q+UP*1.2], -n*sg, PAINT, c); fc(sh, [a+q+UP*1.2, b+q+UP*1.2, b+q+h, a+q+h], -n*sg, HULL, CREAM); col.face([a+q, b+q, b+q+h, a+q+h] if (b-a).cross(UP).dot(-n*sg) > 0 else [a+q, b+q, b+q+h, a+q+h][::-1])
    m = (a+b)/2; e = V([abs(q) for q in (b-a)])*.5+V([abs(q) for q in n])*.3+UP*.05; box(sh, m+UP*2.57, e, WHITE)
def frame_(o, n, t):
    """door frame standing 0.3 m proud of a wall"""
    o, n, t = V(o), V(n), V(t); a = V([abs(e) for e in t]); k = V([abs(e) for e in n])
    for u0, u1, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(sh, o+t*(u0+u1)/2+n*.16+UP*(z0+z1)/2, a*(u1-u0)+k*.32+UP*(z1-z0), PAINT, OCH)
    fc(sh, [o-t*.96, o+t*.96, o+t*.96+n*.33, o-t*.96+n*.33], UP, FLOOR, STEEL); box(sh, o+n*.16+UP*3.3, a*3.6+k*.2+UP*.6, PAINT, NAVY)
passage((WX, YB, 0), (WX, YB+4.02, 0), (0, 1, 0), (1, 0, 0), TEAM2); frame_((WX, YB, 0), (0, -1, 0), (1, 0, 0)); txt(sh, 'REACTOR HALL  WAY OUT', .22, (WX, YB-.27, 3.3), (1, 0, 0)); box(sh, (WX, YB-.3, 3.72), (1.4, .12, .12), GREEN)
passage((0, CY, 0), (X0, CY, 0), (1, 0, 0), (0, 1, 0), TEAM2); frame_((X0, CY, 0), (1, 0, 0), (0, 1, 0)); txt(sh, 'ENGINE TWO.  WHY WOULD YOU' if ONE else 'ENGINE ONE.  SHOW-OFFS', .2, (X0+.27, CY, 3.3), (0, 1, 0))
if ONE: quad(sh, -.06, CY-.96, .06, CY+.96, .008, PAINT, WHT); txt(sh, 'NEUTRAL GROUND', .16, (0.0, CY+.952, 1.7), (1, 0, 0), NAVY)
for i in range(1, 7):                                                                    # roof trusses and lamps
    x = X0+LX*i/7
    for z in (C-.4, C-2.4): box(sh, (x, (YA+YB)/2, z), (.6, LY, .32), HULL, GREY)
    for k in range(12): a, b = YA+LY*k/12, YA+LY*(k+1)/12; cyl(sh, (x, a, C-2.3 if k % 2 else C-.5), (x, b, C-.5 if k % 2 else C-2.3), .11, None, 5, HULL, GREY, False)
for i in range(7):
    for y in (-416, -406.5, -397): x = X0+LX*(i+.5)/7; box(sh, (x, y, C-2.0), (5.4, 1.4, .5), HULL, DARK, .1); box(sh, (x, y, C-2.29), (4.9, 1.0, .1), BAY)

# ------------------------------------------------------------------ THE THRUSTER'S FRONT END, along y at x 36, z 5
N = 48
along(en); O = (0, 0, 0)
lathe(en, O, [(22.5, YA+.1), (22.5, YA+1.2), (21.8, YA+1.7), (18.4, YA+1.7)], N, HULL, TEAM, False)                         # collar on the aft wall
lathe(en, O, [(17.2, YA), (17.2, -419), (16.6, -417.6), (14.2, -414.6), (11, -413), (8.2, -412.6)], N, HULL, CREAM, False)      # chamber
for y, r in ((-423, 17.7), (-420.6, 17.7), (-418.4, 17.4)): lathe(en, O, [(r-.6, y-.3), (r, y-.3), (r, y+.3), (r-.6, y+.3)], N, MECH, GUN, False)
lathe(en, O, [(7.4, -413), (7.4, -401)], 32, PLASMA, OFF)                                                                # what everyone comes to see
for i in range(5): y = -411.6+2.4*i; r = 11. if i % 2 == 0 else 10.2; lathe(en, O, [(7.2, y-.75), (r-.25, y-.75), (r, y-.5), (r, y+.5), (r-.25, y+.75), (7.2, y+.75)], N, HULL, TEAM if i % 2 else CREAM, False); lathe(en, O, [(r+.02, y-.16), (r+.02, y+.16)], N, PAINT, YEL)
lathe(en, O, [(7.6, -401.2), (9.2, -400.8), (9.4, -399.4), (8.4, -397.6), (6.2, -396.4), (3.6, -395.9)], N, HULL, TEAM, False)      # powerhead
lathe(en, O, [(3.6, -395.9), (3.6, -395.5), (3.3, -395.3), (0, -395.3)], 32, HULL, STEEL, False); lathe(en, O, [(2.9, -395.28), (2.9, -395.2), (2.6, -395.2)], 32, PAINT, YEL, False)
for k in range(24): a = 2*math.pi*k/24; cyl(en, (3.45*math.cos(a), 3.45*math.sin(a), -395.5), (3.45*math.cos(a), 3.45*math.sin(a), -395.2), .11, None, 6, MECH, STEEL)
en.mat(MX)
ax = lambda a, r, y: V((AX+r*math.cos(a), y, AZ+r*math.sin(a)))
for k in range(16):                                                                      # magnet blocks and ribs
    a = 2*math.pi*(k+.5)/16; d = ax(a, 1, 0)-ax(a, 0, 0); t = V((-d.z, 0, d.x))
    for i in (0, 2, 4): obox(en, ax(a, 9.6, -412.7+2.4*i), d, t, V((0, 1, 0)), 1.7, .5, 2.2, MECH if (k+i) % 3 else PAINT, COPPER, .08, True)
    obox(en, ax(a, 17.2, -424), V((0, 1, 0)), t, d, 2.9, .28, .9, HULL, GREY, .1); k % 4 == 1 and obox(en, ax(a, 11.0, -406.8), t, V((0, 1, 0)), d, .35, .2, .12, RED if k < 8 else GREEN, OFF)
for k in range(8):                                                                       # thrust rams from the engine to the aft wall
    a = 2*math.pi*(k+.5)/8; p, q = ax(a, 10.6, -402.6), ax(a, 21.4, YA+1.4); m = p.lerp(q, .45); cyl(en, p, m, .42, None, 14, MECH, STEEL); cyl(en, m, q, .85, None, 16, HULL, YEL); cyl(en, m-(q-p).normalized()*.3, m+(q-p).normalized()*.3, 1.0, None, 16, MECH, DARK)
    for e in (p, q): lathe(en, e-UP*.9, [(0, 0), (.8, .3), (1.05, .9), (.8, 1.5), (0, 1.8)], 12, MECH, GUN)
def torus(s, y, R_, r, c, n=32): P = [ax(2*math.pi*i/n, R_, y) for i in range(n+1)]; [cyl(s, a, b, r, None, 10, HULL, c, False) for a, b in zip(P, P[1:])]
torus(en, -415.2, 17.0, .8, FROST); torus(en, -398.6, 10.4, .55, COPPER)
for k in range(12): a = 2*math.pi*(k+.25)/12; cyl(en, ax(a, 17.0, -415.2), ax(a, 13.2, -413.9), .3, None, 8, HULL, FROST, False); cyl(en, ax(a, 10.4, -398.6), ax(a, 8.6, -398.6), .22, None, 8, HULL, COPPER, False)
for y, w, r in ((-417.6, 7.5, 16.4), (-402.4, 5., 9.6)):                                 # cradles that carry the weight
    top = AZ-r*.80
    for sg in (-1, 1):
        a, b = V((AX+sg*(w+4), y, F)), V((AX+sg*r*.62, y, top)); u = (b-a).normalized(); v = V((0, 1, 0)); obox(en, a, v.cross(u), v, u, 1.1, .9, (b-a).length, HULL, TEAM, 0, True); solid(en, a-V((2, 1.6, 0)), a+V((2, 1.6, .8)), HULL, YEL, .1); col.face([(a.x-1.2, y+1, F), (a.x+1.2, y+1, F), (a.x+1.2, y+1, F+4), (a.x-1.2, y+1, F+4)][::-1])
        box(col, (a.x-sg*.8, y, F+2.4), (2.6, 1.9, 4.8))
    box(en, (AX, y, (F+top)/2-1), (2*(w+1.6), 1.0, 1.3), HULL, TEAM, .08); box(en, (AX, y, top-.3), (r*1.45, 1.6, 1.0), HULL, GREY, .1)
sp = proto('Spinner')                                                                    # flywheel round the powerhead
for r0, r1, c in ((9.7, 10.0, ORANGE),):
    for k in range(32):
        a, b = 2*math.pi*k/32, 2*math.pi*(k+1)/32; P = lambda t, r, y: V((r*math.cos(t), y, r*math.sin(t)))
        for f, n in (([P(a, r1, -.35), P(b, r1, -.35), P(b, r1, .35), P(a, r1, .35)], P(a, 1, 0)), ([P(a, r0, -.35), P(b, r0, -.35), P(b, r0, .35), P(a, r0, .35)], -P(a, 1, 0)), ([P(a, r0, .35), P(b, r0, .35), P(b, r1, .35), P(a, r1, .35)], V((0, 1, 0))), ([P(a, r0, -.35), P(b, r0, -.35), P(b, r1, -.35), P(a, r1, -.35)], V((0, -1, 0)))): fc(sp, f, n, PAINT, c if k % 4 else BLK)
ITEMS.append((f'Spin_Z_{14 if ONE else -11}_Flywheel', sp, M.Translation(W(AX, -400.2, AZ))))
for x, z0 in ((18, 20), (7.6, 20)):                                                      # power from the reactor
    pipe(en, [(x, YB, z0), (x, -391.5-(x < 10)*2.2, z0), (x+(9 if x > 10 else 6), -393-(x < 10)*3, 19 if x > 10 else 22.5), (31 if x > 10 else 28, -399.4, 14.6 if x > 10 else 15.6)], .8, COPPER if x > 10 else ORANGE, HULL, 14, 6, STEEL)
txt(en, NAME, .72, (AX, -395.17, AZ+.8), (-1, 0, 0), NAVY); txt(en, '"THUNDER"' if ONE else '"ALSO THUNDER"', .5, (AX, -395.17, AZ-.5), (-1, 0, 0), DRED); txt(en, 'THIS END IS THE FRONT', .26, (AX, -395.17, AZ-1.5), (-1, 0, 0), BLK)
cyl(col, (AX, YA, AZ), (AX, -413, AZ), 17, None, 16); cyl(col, (AX, -413, AZ), (AX, -395.2, AZ), 10, None, 16)

# ------------------------------------------------------------------ GALLERY ON DECK 23
def slab(x0, y0, x1, y1, z=0., c=STEEL): solid(gal, (x0, y0, z-.3), (x1, y1, z), HULL, GREY); quad(gal, x0+.02, y0+.02, x1-.02, y1-.02, z+.006, FLOOR, c)
GF, GI, GO = YB-5.5, X0+4, X1-4; BY = -407.; BI, BO = AX-12.2, AX+12.2
slab(X0, GF, X1, YB); slab(X0, YA+.4, GI, GF); slab(GO, YA+.4, X1, GF); slab(GI, BY-1.4, BI, BY+1.4); slab(BO, BY-1.4, GO, BY+1.4)
L0, L1, M0, M1, SA, SB = 10.2, 11.6, 11.8, 13.2, -396.6, -403.0                          # stair lanes and the ends of their flights
rail(gal, (GI, GF, 0), (GO, GF, 0)); rail(gal, (GI, GF, 0), (GI, SA+1.8, 0)); rail(gal, (GI, SA, 0), (GI, BY+1.4, 0)); rail(gal, (GI, BY-1.4, 0), (GI, YA+.4, 0)); rail(gal, (GO, GF, 0), (GO, BY+1.4, 0)); rail(gal, (GO, BY-1.4, 0), (GO, YA+.4, 0))
for a, b in ((GI, BI), (BO, GO)): [rail(gal, (a, BY+k*1.4, 0), (b, BY+k*1.4, 0)) for k in (-1, 1)]
rail(gal, (BI, BY-1.4, 0), (BI, BY+1.4, 0)); rail(gal, (BO, BY-1.4, 0), (BO, BY+1.4, 0))
for x0, x1, y0, y1 in ((X0, X1, GF, YB),): 
    for i in range(13): x = X0+3+5.5*i; hz = x+1.0; fc(gal, [(x, GF-.012, -.28), (hz, GF-.012, -.28), (hz, GF-.012, -.02), (x, GF-.012, -.02)], (0, -1, 0), PAINT, YEL); p, q = V((x, GF+.3, -.4)), V((x, YB, -5)); cyl(gal, p, q, .16, None, 6, PAINT, TEAM)
for y in (-420, -412, -402, -396):
    cyl(gal, (GO+.2, y, -.4), (X1, y, -4), .16, None, 6, PAINT, TEAM); y < -404 and cyl(gal, (GI-.2, y, -.4), (X0, y, -4), .16, None, 6, PAINT, TEAM)
for x in (GI+5.5, 53.): cyl(gal, (x, BY, F), (x, BY, -.3), .35, None, 12, HULL, TEAM, False); cyl(col, (x, BY, F), (x, BY, -.3), .35, None, 8)
solid(gal, (GI, SA, -.25), (M1, SA+1.8, 0), HULL, GREY); quad(gal, GI, SA, M1, SA+1.8, .006, FLOOR, STEEL)
for i in range(7):                                                                       # switchback stair, deck 23 to deck 30
    z0, z1 = -4.*i, -4.*(i+1); a, b = (L0, L1) if i % 2 == 0 else (M0, M1); ya, yb = (SA, SB) if i % 2 == 0 else (SB, SA); flight(gal, a, b, ya, yb, z0, z1)
    if i < 6:
        y0, y1 = (SB-1.6, SB) if i % 2 == 0 else (SA, SA+1.6); solid(gal, (L0-.1, y0, z1-.2), (M1+.1, y1, z1), HULL, GREY); quad(gal, L0-.1, y0, M1+.1, y1, z1+.006, FLOOR, STEEL); yo = y0 if i % 2 == 0 else y1
        rail(gal, (L0-.05, yo, z1), (M1+.05, yo, z1)); [rail(gal, (x, y0, z1), (x, y1, z1)) for x in (L0-.05, M1+.05)]
        box(gal, (L0-.16, (y0+y1)/2, z1+1.9), (.06, 1.3, .5), PAINT, NAVY); txt(gal, f'DECK {round((92-z1)/4)}', .26, (L0-.12, (y0+y1)/2, z1+1.9), (0, 1, 0))
rail(gal, (GI, SA+1.8, 0), (M1, SA+1.8, 0)); rail(gal, (M1, SA, 0), (M1, SA+1.8, 0)); rail(gal, (M0, SA, 0), (M1, SA, 0)); rail(gal, (GI, SA, 0), (L0, SA, 0))
for x in (L0-.25, M1+.25):
    for y in (SB-1.7, SA+1.9): solid(gal, (x-.12, y-.12, F), (x+.12, y+.12, -.25), HULL, TEAM)
# control desk in front of the nose
dy0 = GF+.35
solid(gal, (AX-6, dy0, 0), (AX+6, dy0+.75, .78), HULL, DARK, .04); box(gal, (AX, dy0+.38, .8), (12.2, .95, .05), PAINT, WOOD)
for i, (n, w) in enumerate((('power', .7), ('turbine', 1.3), ('core', 1.3), ('vibes', 1.3), ('loop', 1.3), ('alarms', .7))): x = AX+4.9-1.95*i; display(gal, n, (x, dy0+.32, 1.18), (-1, 0, 0), (0, -.25, .97), w, .62, 8, .04, TEAM if i % 2 else BLK); keys(gal, (x, dy0+.68, .835), (-1, 0, 0), (0, -1, 0), 1., .22, 14, 3, .3)
for x, c in ((AX-3.4, TEAM2), (AX, YEL), (AX+3.4, TEAM2)): cyl(gal, (x, dy0+1.5, .02), (x, dy0+1.5, .46), .04, None, 8, PAINT, STEEL); cyl(gal, (x, dy0+1.5, 0), (x, dy0+1.5, .05), .3, None, 10, PAINT, BLK); box(gal, (x, dy0+1.5, .5), (.5, .5, .1), CLOTH, c, .04); box(gal, (x, dy0+1.76, .88), (.46, .08, .6), CLOTH, c, .03)
solid(gal, (AX+6.3, dy0+.05, 0), (AX+6.9, dy0+.65, 1.1), HULL, YEL, .04); cyl(gal, (AX+6.6, dy0+.35, 1.1), (AX+6.6, dy0+.35, 1.2), .2, None, 16, PAINT, BLK); lathe(gal, (AX+6.6, dy0+.35, 1.2), [(.15, 0), (.15, .05), (.1, .1), (0, .12)], 16, RED, OFF); txt(gal, 'BIG RED BUTTON', .06, (AX+6.6, dy0+.66, .9), (-1, 0, 0), BLK); txt(gal, 'NO', .22, (AX+6.6, dy0+.66, .6), (-1, 0, 0), DRED)
for q in range(3): put(AX-5.3+2.1*q+.3, dy0+.2, .825, 0, lambda s, c: cabin.mug(s, 0, 0, 0, (TEAM2, WHT, YEL)[q]))
# boards on the forward wall
box(sh, (AX+2, YB-.75, 10.2), (26, 1.3, 5.6), HULL, NAVY, .08); txt(sh, NAME, 2.7, (AX+2, YB-1.43, 11.3), (1, 0, 0)); txt(sh, 'STILL THE GOOD ONE' if ONE else 'LOUDER, THEREFORE BETTER', .95, (AX+2, YB-1.43, 8.7), (1, 0, 0), YEL)
box(sh, (55.5, YB-.2, 2.9), (7.8, .2, 3.6), PAINT, BLK); rows = (('ENGINE CUP', YEL), ('ENGINE ONE   211', WHT), ('ENGINE TWO   209', WHT), ('NEXT EVENT: STAPLING', TEAM2)) if ONE else (('ENGINE CUP', YEL), ('ENGINE TWO   209', WHT), ('ENGINE ONE   211 (CHEATED)', WHT), ('NEXT EVENT: STAPLING', TEAM2))
[txt(sh, t, .42, (55.5, YB-.32, 4.1-.78*q), (1, 0, 0), c, UP, 1) for q, (t, c) in enumerate(rows)]
for x, n in ((64.5, 'reactor'), (28.5, 'allship')): screen(sh, n, (x, YB-.42, 3.2), (1, 0, 0), UP, 4 if n == 'reactor' else 5, 4 if n == 'reactor' else 2.5); box(sh, (x, YB-.2, 3.2), (4.5 if n == 'reactor' else 5.5, .4, 4.5 if n == 'reactor' else 3), HULL, BLK, .05)
for q in range(8): x = 44+.75*q; solid(gal, (x-.35, YB-.75, 0), (x+.35, YB-.12, 2.0), HULL, TEAM if q % 2 else CREAM, .02); [box(gal, (x, YB-.76, 1.7+.07*z), (.36, .02, .025), PAINT, DARK) for z in range(3)]; box(gal, (x+.24, YB-.77, 1.05), (.03, .03, .22), PAINT, STEEL); put(x, YB-.43, 2.0, 0, lambda s, c: lathe(s, (0, 0, 0), [(.17, 0), (.165, .06), (.12, .13), (0, .16)], 12, PAINT, (YEL, WHT, TEAM2)[q % 3]))

# ------------------------------------------------------------------ PUMPS, TANK LINES, CAPACITORS
def pump(cx, cy, no, bare=False):
    """standing propellant pump, 11 m tall"""
    o = V((cx, cy, F)); solid(en, o-V((4, 4, 0)), o+V((4, 4, .6)), HULL, DARK, .1)
    for k in range(16): a, b = -4+.5*k, -4+.5*k+.25; [fc(en, [o+V((a, sg*4.01, .08)), o+V((b, sg*4.01, .08)), o+V((b, sg*4.01, .5)), o+V((a, sg*4.01, .5))], (0, sg, 0), PAINT, YEL) for sg in (-1, 1)]
    lathe(en, o, [(3.2, .6), (3.2, 1.0), (2.6, 1.3), (2.9, 2.2), (3.3, 3.2), (2.9, 4.2), (2.1, 4.8)], 28, HULL, CREAM, False)
    if bare:
        cyl(en, o+UP*4.8, o+UP*8.6, .35, None, 12, MECH, STEEL)
        for i in range(4): z = 5.3+.85*i; cyl(en, o+UP*(z-.1), o+UP*(z+.1), 1.1, None, 18, MECH, STEEL); [obox(en, o+UP*z+V((math.cos(a), math.sin(a), 0))*1.35, V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)), UP, .4, .12, .3, PAINT, LAG, 0, True) for k in range(10) for a in [math.pi*k/5+i*.2]]
    else:
        lathe(en, o, [(2.1, 4.8), (2.1, 5.2), (1.7, 5.5), (1.7, 7.8), (2.2, 8.1), (2.2, 10.4), (1.5, 11), (0, 11.1)], 28, HULL, TEAM, False)
        for k in range(12): a = 2*math.pi*k/12; d = V((math.cos(a), math.sin(a), 0)); obox(en, o+d*2.2+UP*9.2, V((-d.y, d.x, 0)), UP, d, .1, 1.0, .22, PAINT, shade(TEAM, .6))
    for z in (1.15, 4.9): ring(en, o, 2.2, 3.0 if z < 2 else 2.4, z-.12, z+.12, 28, MECH, GUN, .03)
    cyl(col, o+UP*.6, o+UP*8, 3.2, None, 10)
    solid(pr, o+V((-1.0, 4.2, 0)), o+V((1.0, 4.8, 1.8)), HULL, CREAM, .04); display(pr, 'power' if not bare else 'jobs', o+V((0, 4.81, 1.25)), (-1, 0, 0), UP, 1.4 if bare else .72, .7, 6, .04); txt(pr, f'PUMP {no}' if not bare else f'PUMP {no}: RESTING', .15, o+V((0, 4.815, 1.7)), (-1, 0, 0), NAVY)
P1, P2 = (64., -399.), (64., -415.)
pump(*P1, 1); pump(*P2, 2, not ONE)
for (px, py), z0, tgt in ((P1, 12., .35), (P2, 6., -.35)):                                # cold propellant in from the tanks, high pressure out to the ring
    x = px+(5.2 if py > -410 else 8.4); pipe(en, [(x, YB, z0), (x, py, z0), (x, py, F+3.2), (px+3.0, py, F+3.2)], 1.35, FROST, HULL, 16, 5, TEAM2); handwheel(en, (x-1.4, py, F+6.5), (-1, 0, 0), .8); solid(en, (x-1.7, py-1.7, F), (x+1.7, py+1.7, F+.5), HULL, DARK, .05)
    cyl(col, (x, py, F), (x, py, -1), 1.35, None, 8); e = ax(tgt, 17.0, -415.2); pipe(en, [(px-2.8, py, F+3.2), (px-6, py, F+3.2), (px-6, -415.2 if py > -410 else py, -14.), (e.x+1.5, -415.2, e.z-2), e], .85, FROST, HULL, 14, 5, TEAM2)
    box(col, (px-4.6, py, F+3.2), (3.4, 1.7, 1.7))
for i in range(6):                                                                       # capacitors that start the engine
    for j in range(2):
        o = V((9.2+4.2*j, -422.2+2.75*i, F)); 
        if o.y > -407.5: continue
        lathe(en, o, [(1.25, 0), (1.25, .5), (1.1, .6), (1.1, 8.4), (.9, 8.8), (.35, 9), (.35, 10), (0, 10.1)], 20, HULL, TEAM2 if (i+j) % 2 else CREAM, False); [ring(en, o, 1.0, 1.24, z-.08, z+.08, 20, MECH, STEEL, .02) for z in (2, 4, 6, 8)]; cyl(col, o, o+UP*8, 1.2, None, 8); box(en, o+V((1.12, 0, 5)), (.05, .16, 5.2), STRIP)
        cyl(en, o+UP*9.6, o+UP*9.6+V((0, 2.75, 0)), .1, None, 6, PAINT, COPPER, False)
box(pr, (15.8, -409.6, F+1.2), (.06, 2.6, 1.0), PAINT, YEL); box(pr, (15.8, -409.6, F+.35), (.08, .1, .7), PAINT, STEEL); txt(pr, 'DO NOT LICK', .34, (15.85, -409.6, F+1.35), (0, 1, 0), BLK); txt(pr, 'GARY', .2, (15.85, -409.6, F+.95), (0, 1, 0), DRED)
for z, r, c in ((-25.4, .6, TEAM2), (-23.6, .4, COPPER), (-12, .7, LAG)): cyl(sh, (X0+1, YB-2.0, z), (X1-.5, YB-2.0, z), r, None, 12, HULL, c, False); [cyl(sh, (x-.1, YB-2.0, z), (x+.1, YB-2.0, z), r*1.2, None, 12, MECH, STEEL) for x in range(10, 78, 7)]
box(col, ((X0+X1)/2, YB-1.6, F+2.6), (LX, 1.9, 5.2))

# ------------------------------------------------------------------ LIFE ON THE FLOOR
Z = F+.012
def paint(x0, y0, x1, y1, c=YEL): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), Z, PAINT, c)
for x in range(18, 56, 4): paint(x, -393.6, x+2.4, -393.4); paint(x, -396.6, x+2.4, -396.4)
for y in range(-422, -398, 4): paint(56.0, y, 56.2, y+2.4)
def crate(x, y, w, d, h, c, t='', z=F, a=0.):
    def f(s, c_):
        box(s, (0, 0, h/2), (w, d, h), PAINT, c, .02); box(c_, (0, 0, h/2), (w, d, h))
        for k_ in (-1, 1): [box(s, (k_*(w/2-.09), e_*(d/2+.02), h/2), (.18, .05, h), PAINT, shade(c, .7)) for e_ in (-1, 1)]
        t and [text(s, t, min(.26, 1.35*w/len(t)), (0, e_*(d/2+.012), h*.55), (-e_, 0, 0), UP, PAINT, BLK if sum(c) > .7 else WHT, 1) for e_ in (-1, 1)]
    put(x, y, z, a, f)
def bench(x, y):
    solid(pr, (x-1.8, y-.45, F), (x+1.8, y+.45, F+.88), HULL, TEAM, .03); box(pr, (x, y, F+.91), (3.8, 1.0, .07), PAINT, WOOD); box(pr, (x-1.3, y-.2, F+1.05), (.24, .4, .22), MECH, STEEL); [box(pr, (x-.6+.3*i, y+.05*i, F+.96), (.05, .42-.05*i, .025), PAINT, STEEL) for i in range(6)]; put(x+1.4, y+.2, F+.945, 0, lambda s, c: cabin.mug(s, 0, 0, 0, YEL))
bench(24, -391.8); bench(47, -391.8); put(30, -397.6, F, 1.9, lambda s, c: deep.truck(s, c, 0, 0, 0))
crate(70.5, -407, 2.4, 2, 2, (.12, .24, .42), 'SPARE SPARKS'); crate(70.4, -407.1, 1.8, 1.5, 1.2, WOOD, 'SPARKS, USED', F+2, .12); crate(52, -391.7, 2, 1.6, 1.4, WOOD, 'EAR PLUGS'); crate(54.4, -391.8, 1.6, 1.6, 1.0, TEAM, 'WHAT?', F, .15); crate(20, -423, 2.6, 2, 1.8, TEAM, 'NUTS'); crate(23, -423.1, 2.2, 2, 1.4, WOOD, 'BOLTS'); crate(25.6, -423, 1.4, 1.4, 1.1, (.12, .24, .42), 'NOT NUTS', F, .2)
for i in range(7): p = V((74.6, -423.4+.9*i, F)); cyl(pr, p, p+UP*1.15, .4, None, 14, PAINT, (ORANGE, TEAM, YEL, TEAM2)[i % 4]); [cyl(pr, p+UP*z, p+UP*(z+.05), .42, None, 14, PAINT, DARK) for z in (.05, .4, .75, 1.09)]
box(col, (74.6, -420.7, F+.6), (.9, 6.4, 1.2))
for x, y in ((59, -407), (58.6, -393.8), (44, -397)): put(x, y, F, 0, lambda s, c: [s.mat(M.Scale(1.8, 4)), mach.cone(s, 0, 0), s.mat(M())])
box(pr, (AX, -394.6, F+1.7), (6, .1, 1.3), PAINT, YEL); [box(pr, (AX+k*2.7, -394.6, F+.6), (.12, .12, 1.2), PAINT, STEEL) for k in (-1, 1)]; [txt(pr, t, .32, (AX, -394.54, F+z), (-1, 0, 0), BLK) for t, z in (('HEARING PROTECTION BEYOND', 2.02), ('SAID, HEARING PROTECTION!' if ONE else 'PARDON?', 1.45))]
if ONE:                                                                                  # breakfast on the warm end of pump two, and a hammock
    o = V((P2[0]-5.6, P2[1]+3.4, F)); solid(pr, o-V((.9, .5, 0)), o+V((.9, .5, .85)), HULL, STEEL, .03); q = o+V((-.3, 0, .86)); cyl(pr, q, q+UP*.04, .24, .27, 18, PAINT, BLK); cyl(pr, q+V((.26, 0, .03)), q+V((.62, 0, .07)), .02, None, 6, PAINT, WOOD); cyl(pr, q+UP*.041, q+UP*.048, .16, None, 14, PAINT, WHT); lathe(pr, q+UP*.046, [(.06, 0), (.045, .025), (0, .035)], 12, PAINT, (.95, .55, .05)); txt(pr, 'KITCHEN', .16, o+V((0, .505, .55)), (-1, 0, 0), DRED)
    a, b = V((14.0, -391.9, F+1.7)), V((18.4, -391.9, F+1.7)); pts = [a.lerp(b, i/14)-UP*(1.1*math.sin(math.pi*i/14)) for i in range(15)]
    for p, q in zip(pts, pts[1:]): w = V((0, .42, 0)); f = [p-w, q-w, q+w, p+w]; pr.face(f, CLOTH, TEAM2); pr.face(f[::-1], CLOTH, TEAM2)
    for p, k in ((a, -1), (b, 1)): solid(pr, (p.x+k*.1-.08, p.y-.08, F), (p.x+k*.1+.08, p.y+.08, F+1.9), PAINT, YEL)
    box(pr, a.lerp(b, .2)-UP*.55, (.45, .6, .14), CLOTH, WHT, .05)
else:                                                                                    # washing on the warm pipe, a drum kit made of drums
    for i in range(9): x = 58.2; y = -411.6+.8*i; c = (WHT, TEAM2, YEL, (.12, .24, .42))[i % 4]; w, h = ((.5, .62), (.14, .34), (.14, .34), (.6, .5))[i % 4]; f = [V((x, y-w/2, F+2.2)), V((x, y+w/2, F+2.2)), V((x+.05, y+w/2, F+2.2-h)), V((x+.05, y-w/2, F+2.2-h))]; pr.face(f, CLOTH, c); pr.face(f[::-1], CLOTH, c)
    cyl(pr, (58.2, -412.2, F+2.2), (58.2, -404.6, F+2.2), .012, None, 4, PAINT, WHT, False); [solid(pr, (58.12, y-.08, F), (58.28, y+.08, F+2.3), PAINT, STEEL) for y in (-412.3, -404.5)]
    for x, y, r, h, c in ((15, -392, .45, .8, TEAM2), (16.1, -391.6, .4, 1.0, YEL), (17.2, -392, .5, .65, TEAM)): cyl(pr, (x, y, F), (x, y, F+h), r, None, 18, PAINT, c); cyl(pr, (x, y, F+h), (x, y, F+h+.02), r*.94, None, 18, PAINT, WHT); cyl(col, (x, y, F), (x, y, F+h), r, None, 8)
    cyl(pr, (18.2, -391.5, F), (18.2, -391.5, F+1.3), .02, None, 5, PAINT, STEEL); cyl(pr, (18.2, -391.5, F+1.3), (18.2, -391.5, F+1.32), .42, None, 18, MECH, YEL); box(pr, (16.1, -391.0, F+1.7), (2.6, .05, .5), PAINT, BLK); box(pr, (16.1, -391.02, F+.8), (.06, .06, 1.6), PAINT, STEEL); txt(pr, 'THE THROTTLES', .24, (16.1, -391.03, F+1.7), (1, 0, 0), YEL)
for i, y in enumerate((-419, -409.8, -400.6)):                                             # cabinets along the outboard gallery
    solid(gal, (X1-.95, y-1.2, 0), (X1-.12, y+1.2, 2.1), HULL, CREAM, .03); display(gal, ('loop', 'log', 'water')[i], (X1-.96, y+.35, 1.5), (0, -1, 0), UP, 1.0 if i == 1 else 1.0, .5, 5, .03); [box(gal, (X1-.97, y-.5-.13*q, 1.7), (.04, .08, .08), (GREEN, GREEN, RED, BAY)[q], OFF) for q in range(4)]; box(gal, (X1-.97, y-.6, 1.1), (.03, .7, .5), PAINT, YEL)
SOCK += [(f'Light_Hall_{i}', W(*p)) for i, p in enumerate(((13, -403.5, 20), (62, -404, 20), (16, -412, -12), (60, -407, -10)))]+[('Light_Core_1', W(AX, -406.8, AZ+13)), ('Light_Core_2', W(AX, -406.8, AZ-13)), ('Light_Room_Desk', W(AX, YB-5.2, 3.6))]

import escape; escape.fit('engine', [sh, en, gal, pr], SOCK, sx)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for s in (sh, en, pr, gal): s.fine = (22, 6) if s in (sh, gal) else (0, 0)
root = add('EngineHall'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, en, gal, pr)]
for n, s, m in ITEMS: add(n+'_'+SIDE, mesh(s), root, m)
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6
if not QUICK: bake_ao(obs, [], 8, 36, .36)
lo = 's' if ONE else 'p'; vis = list(bpy.data.objects); print('tris', {o.name: len(o.data.polygons) for o in vis if o.data})
export(f'{OUT}/interior_engine_{lo}.glb', vis, export_tangents=True)
croot = add('EngineHallCollision'+SIDE, None); cs = [croot, add('EngineCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_engine_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*0, sx*X1)); json.dump(dict(name='engine_hall_'+lo, file=f'interior_engine_{lo}.glb', collider=f'interior_engine_{lo}_collider.glb', min=[a, F, -YB-4], max=[b, C, -YA], lights=[]), open(f'{OUT}/hall_engine_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.05, .055, .06, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 9000 if 'Hall' in n else 5000 if 'Core' in n else 200; l.color = (1, .92, .8) if 'Core' not in n else (.16, .45, 1); l.shadow_soft_size = 1.; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = {'enter': ((17, YB-1, 1.7), (38, -405, 3), 14), 'desk': ((AX+4, YB-1.2, 1.7), (AX, -398, 3.5), 14), 'side': ((X1-1.2, -398, 1.7), (36, -412, 0), 14), 'floor': ((52, -393.2, F+1.7), (34, -414, F+20), 13), 'pumps': ((56, -394.4, F+1.7), (66, -412, F+5), 15), 'caps': ((19, -399, F+1.7), (10, -418, F+4), 15), 'stairs': ((22, -394.5, F+1.7), (10, -402, F+12), 14), 'bridge': ((GO-1, BY, 1.7), (AX, BY, 2), 15), 'cross': ((X0+1.5, CY, 1.65), (0, CY, 1.5), 18), 'life': ((21, -395.5, F+1.7), (14, -391, F+1), 18), 'board': ((AX+8, GF+1, 1.7), (54, YB, 4), 15), 'back': ((60, -423, F+1.7), (30, -400, F+12), 14)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = W(*p), W(*t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/eh_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
