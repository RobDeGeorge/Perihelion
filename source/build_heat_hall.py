"""One heat exchanger hall, 46 x 80 x 48 m beside the reactor. The spar of the aft pylon parts it into a hot bay (forward) and a cold bay (aft). Same origin, axes and deck grid as the shell.
Writes interior_heat_s.glb (or _p, a mirror image with its own props), its collider and hall_heat_s.json.   usage: SIDE=S python build_heat_hall.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, json, halls, deep, mach, cabin, pipe_steel
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; MX = M.Scale(sx, 4, (1, 0, 0)); ONE = sx > 0
H = halls.HEAT; X0, X1, F, C, MO = (H[k] for k in ('x0', 'x1', 'z0', 'z1', 'mouth')); (CA, CB), (HA, HB) = H['aft'], H['fore']; DC, DH = H['way_y']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); COPPER = (.72, .30, .12); LAG = (.66, .67, .64); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); FROST = (.80, .86, .90); ICE = (.62, .78, .88); SKYB = (.12, .32, .50); RUST = (.42, .14, .07)
sh, ma, gal, pr = [Sec('Heat_'+n) for n in ('Shell', 'Machine', 'Gallery', 'Props')]; ITEMS = []; SOCK = []; R.seed(31 if ONE else 32)
for s in (sh, ma, gal, pr, col): s.mat(MX)
H1, H2, H3 = 40, 41, 42                                                                  # tube metal, hottest at the top
for k, n, e, p in ((H1, 'HeatHigh', (1, .40, .10), 1.9), (H2, 'HeatMid', (1, .15, .03), 1.1), (H3, 'HeatLow', (.7, .05, .01), .4)): MATS[k] = mk(n, None, (.05, .02, .01), .7, 0, e, p)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); ab = lambda v: V([abs(e) for e in v]); NO = ('1', '2') if ONE else ('3', '4')
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def txt(s, t, size, o, right, c=WHT, up=UP, res=2): f = s.flip; s.flip = False; text(s, t, size, o, V(right)*sx, up, PAINT, c, res); s.flip = f
W = lambda x, y, z=0.: V((sx*x, y, z))
def put(x, y, z, a, fn): place(pr, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z'), fn)      # props that must not be mirrored
def move(name, s, x, y, z): ITEMS.append((name, s, M.Translation(W(x, y, z))))
def sign(s, o, n, w, h, lines, bg=NAVY, c=WHT, d=.08):
    """board facing n; lines = (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o, ab(r)*w+ab(n)*d+UP*h, PAINT, bg, .015)
    for l in lines: txt(s, l[0], l[1], o+n*(d/2+.012)+UP*l[2], r, l[3] if len(l) > 3 else c)
def slab(x0, y0, x1, y1, z=0., c=STEEL): solid(gal, (x0, y0, z-.3), (x1, y1, z), HULL, GREY); quad(gal, x0+.02, y0+.02, x1-.02, y1-.02, z+.006, FLOOR, c)

# ------------------------------------------------------------------ SHELL
def levels(a, b): return [(F, .4, MECH, DARK), (F+1.6, .4, PAINT, YEL), (F+1.9, .1, HULL, shade(a, 1.25)), (-14, .1, HULL, shade(CREAM, .85)), (-7, .1, PAINT, b), (-6.5, .1, HULL, shade(CREAM, .95)), (0, .1, HULL, CREAM), (2.6, .1, HULL, CREAM), (7, .1, PAINT, b), (7.5, .1, HULL, shade(CREAM, .85)), (17, .1, MECH, GREY), (C, .1, HULL, GREY)]
HOT, COLD = levels(RUST, ORANGE), levels(SKYB, ICE)
def wall(o, t, n, L, m, LV, hole=None, ribs=True):
    o, t, n = V(o), V(t), V(n); w = L/m; at = lambda u, d, z: o+t*u+n*d+UP*z; a, k = ab(t), ab(n)
    for i in range(m):
        q = R.uniform(.93, 1.05)
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            spans = [(i*w, (i+1)*w)]
            if hole and z0 == 0: spans = [(a_, b_) for a_, b_ in ((i*w, min((i+1)*w, hole-.96)), (max(i*w, hole+.96), (i+1)*w)) if b_-a_ > .01]
            for u0, u1 in spans: fc(sh, [at(u0, d0, z0), at(u1, d0, z0), at(u1, d0, z1), at(u0, d0, z1)], n, mat, shade(c, q))
            if d0 > d1: fc(sh, [at(i*w, d0, z1), at((i+1)*w, d0, z1), at((i+1)*w, d1, z1), at(i*w, d1, z1)], UP, mat, c)
        if i and ribs:
            for z0, z1, dp, wd in ((F, -8, 1.2, 1.3), (-8, 12, .8, 1.0), (12, C, 1.3, 1.2)): box(sh, at(i*w, dp/2, (z0+z1)/2), a*wd+k*dp+UP*(z1-z0), HULL, GREY, .08)
            box(col, at(i*w, .6, F+8), a*1.3+k*1.2+UP*16); box(sh, at(i*w, 1.23, F+2), a*.9+k*.06+UP*3, PAINT, YEL); box(sh, at(i*w, 1.27, F+2), a*.2+k*.03+UP*2.8, PAINT, BLK); box(col, at(i*w, .4, 2), a*1.0+k*.8+UP*4)
            for z in (-15, 3.4, 16): box(sh, at(i*w, 1.24 if abs(z) > 10 else .84, z), a*.2+k*.08+UP*4, BAY)
    for u0, u1, z0, z1 in ((0, L, F, 0), (0, L, 2.6, 6), *(((0, hole-.96, 0, 2.6), (hole+.96, L, 0, 2.6)) if hole else ((0, L, 0, 2.6),))): fc(col, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, OFF)
LX = X1-X0
for YA, YB, LV, wy, tint in ((HA, HB, HOT, DH, (.66, .60, .54)), (CA, CB, COLD, DC, (.62, .68, .72))):
    nx, ny = 11, round((YB-YA)/4.2); dx, dy = LX/nx, (YB-YA)/ny; hot = LV is HOT
    for i in range(nx):
        for j in range(ny): x, y = X0+dx*i, YA+dy*j; quad(sh, x, y, x+dx, y+dy, F, FLOOR, shade(tint, R.uniform(.88, 1.04))); fc(sh, [(x, y, C), (x+dx, y, C), (x+dx, y+dy, C), (x, y+dy, C)], -UP, HULL if (i+j) % 3 else MECH, shade(STEEL, R.uniform(.42, .6)))
    col.face([(X0, YA, F), (X1, YA, F), (X1, YB, F), (X0, YB, F)])
    m = 4 if hot else 3; wall((X0, YA, 0), YV, XV, YB-YA, m, LV, wy-YA); wall((X1, YA, 0), YV, -XV, YB-YA, m, LV); wall((X0, YB, 0), XV, -YV, LX, 5, LV, None, hot); wall((X0, YA, 0), XV, YV, LX, 5, LV, None, not hot)
    a, b = V((MO, wy, 0)), V((X0, wy, 0)); k = YV*.96; h = UP*2.6; c = ORANGE if hot else SKYB          # short way through from the reactor gallery
    fc(sh, [a-k, b-k, b+k, a+k], UP, FLOOR, STEEL, True); fc(sh, [a-k+h, b-k+h, b+k+h, a+k+h], -UP, HULL, GREY); box(sh, (a+b)/2+UP*2.57, (2, .3, .05), WHITE)
    for sg in (-1, 1): q = k*sg; fc(sh, [a+q, b+q, b+q+UP*1.2, a+q+UP*1.2], -YV*sg, PAINT, c); fc(sh, [a+q+UP*1.2, b+q+UP*1.2, b+q+h, a+q+h], -YV*sg, HULL, CREAM); fc(col, [a+q, b+q, b+q+h, a+q+h], -YV*sg, HULL, OFF)
    for u0, u1, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(sh, (X0+.16, wy+(u0+u1)/2, (z0+z1)/2), (.32, u1-u0, z1-z0), PAINT, OCH)
    fc(sh, [b-k, b+k, b+k+XV*.33, b-k+XV*.33], UP, FLOOR, STEEL); sign(sh, (X0+.16, wy, 3.3), XV, 4.2, .6, [('REACTOR HALL  WAY OUT', .22, 0)], NAVY, WHT, .2); box(sh, (X0+.3, wy, 3.72), (.12, 1.4, .12), GREEN)
    n = 4 if hot else 3
    for i in range(1, n):                                                                # roof trusses and lamps
        y = YA+(YB-YA)*i/n
        for z in (C-.4, C-2.4): box(sh, ((X0+X1)/2, y, z), (LX, .6, .32), HULL, GREY)
        for q in range(14): u, v = X0+LX*q/14, X0+LX*(q+1)/14; cyl(sh, (u, y, C-2.3 if q % 2 else C-.5), (v, y, C-.5 if q % 2 else C-2.3), .11, None, 5, HULL, GREY, False)
    for i in range(n):
        for x in (43.5, 60, 76.5): y = YA+(YB-YA)*(i+.5)/n; box(sh, (x, y, C-1.1), (1.4, 5.4, .5), HULL, DARK, .1); box(sh, (x, y, C-1.39), (1.0, 4.9, .1), BAY)

# ------------------------------------------------------------------ GALLERIES ON DECK 23, stairs to the floor
L0, L1, M0, M1 = X0+4.2, X0+5.6, X0+5.8, X0+7.2; GI, GO = X0+4, X1-4
def stairs(SA, SB):
    solid(gal, (GI, SA, -.25), (M1, SA+1.8, 0), HULL, GREY); quad(gal, GI, SA, M1, SA+1.8, .006, FLOOR, STEEL)
    for i in range(6):
        z0, z1 = -4.*i, -4.*(i+1); a, b = (L0, L1) if i % 2 == 0 else (M0, M1); ya, yb = (SA, SB) if i % 2 == 0 else (SB, SA); flight(gal, a, b, ya, yb, z0, z1)
        if i < 5:
            y0, y1 = (SB-1.6, SB) if i % 2 == 0 else (SA, SA+1.6); solid(gal, (L0-.1, y0, z1-.2), (M1+.1, y1, z1), HULL, GREY); quad(gal, L0-.1, y0, M1+.1, y1, z1+.006, FLOOR, STEEL); yo = y0 if i % 2 == 0 else y1
            rail(gal, (L0-.05, yo, z1), (M1+.05, yo, z1)); [rail(gal, (x, y0, z1), (x, y1, z1)) for x in (L0-.05, M1+.05)]; sign(gal, (L0-.16, (y0+y1)/2, z1+1.9), XV, 1.3, .5, [(f'DECK {round((92-z1)/4)}', .26, 0)], NAVY, WHT, .06)
    rail(gal, (GI, SA+1.8, 0), (M1, SA+1.8, 0)); rail(gal, (M1, SA, 0), (M1, SA+1.8, 0)); rail(gal, (M0, SA, 0), (M1, SA, 0)); rail(gal, (GI, SA, 0), (L0, SA, 0))
    for x in (L0-.25, M1+.25):
        for y in (SB-1.7, SA+1.9): solid(gal, (x-.12, y-.12, F), (x+.12, y+.12, -.25), HULL, TEAL)
def brackets(xs, ys, y0, y1, c):
    for y in ys:
        for a, b in ((GI-.2, X0), (GO+.2, X1)): cyl(gal, (a, y, -.4), (b, y, -4), .16, None, 6, PAINT, c)
    for x in xs: cyl(gal, (x, y0, -.4), (x, y1, -4.5), .16, None, 6, PAINT, c)
GF, GB = HB-5.5, HA+3.6; BX0, BX1 = 58.8, 61.2; SH, SC = DH-2., DC-2.
slab(X0, GF, X1, HB); slab(X0, HA, X1, GB); slab(X0, GB, GI, GF); slab(GO, GB, X1, GF); slab(BX0, GB, BX1, GF)
for y in (GF, GB): rail(gal, (GI, y, 0), (BX0, y, 0)); rail(gal, (BX1, y, 0), (GO, y, 0))
for x in (BX0, BX1): rail(gal, (x, GB, 0), (x, GF, 0))
rail(gal, (GO, GB, 0), (GO, GF, 0)); rail(gal, (GI, SH+1.8, 0), (GI, GF, 0)); rail(gal, (GI, GB, 0), (GI, SH, 0)); stairs(SH, SH-6.4)
brackets((46, 54, 66, 74), (-337, -331, -321, -313), GF+.3, HB, TEAL); [cyl(gal, (x, HA+3.3, -.4), (x, HA, -4), .16, None, 6, PAINT, TEAL) for x in (46, 56, 64, 74)]
GC = CB-4.; slab(X0, GC, X1, CB); slab(X0, CA, GI, GC); slab(GO, CA, X1, GC); rail(gal, (GI, GC, 0), (GO, GC, 0)); rail(gal, (GO, CA, 0), (GO, GC, 0)); rail(gal, (GI, SC+1.8, 0), (GI, GC, 0)); rail(gal, (GI, CA, 0), (GI, SC, 0)); stairs(SC, SC-6.4)
brackets((46, 54, 66, 74), (-381, -375, -366, -360), GC+.3, CB, SKYB)

# ------------------------------------------------------------------ HOT BAY: two shell-and-tube exchangers, cut away so you can see the tubes glow
def arc(s, o, r, z0, z1, a0, a1, n, mat, c, inside=False):
    o = V(o); p = lambda a, z: o+V((r*math.cos(a), r*math.sin(a), z))
    for i in range(n): a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; f = [p(a, z0), p(b, z0), p(b, z1), p(a, z1)]; s.face(f[::-1] if inside else f, mat, c)
VY = (HA+HB)/2-.2; RV = 5.4; OZ0, OZ1 = F+5.2, 10.6; HW = math.radians(44)
def vessel(x, face, name, sub):
    o = (x, VY, 0); a0 = 0 if face > 0 else math.pi; d = XV*face
    lathe(ma, o, [(0, F+2.0), (3.5, F+2.3), (RV-.45, F+2.9), (RV, F+3.6)], 40, HULL, RUST, False)                    # dished bottom on four legs (cad/equipment/lead_exchangers_feet.csv), the floor under it stays free
    for ex in (-3.4, 3.4):
        for ey in (-3.4, 3.4): box(ma, (x+ex, VY+ey, F+.025), (.9, .9, .05), MECH, GUN); box(ma, (x+ex, VY+ey, F+1.6), (.5, .5, 3.1), HULL, RUST, .03); box(ma, (x+ex, VY+ey, F+.30), (.7, .7, .5), HULL, RUST, .05); [obox(ma, V((x+ex-k*.25*(ex > 0)*2+k*.25, VY+ey, F+.05)), XV, YV, UP, .012, .34, .9, PAINT, RUST, 0, True) for k in (0, 1)]
    lathe(ma, o, [(RV, F+3.6), (RV, OZ0)], 40, HULL, CREAM, False)
    lathe(ma, o, [(RV, OZ1), (RV, 13.4), (RV+.35, 13.5), (RV+.35, 14.3), (RV, 14.4)], 40, HULL, CREAM, False); lathe(ma, o, [(RV, 14.4), (5.1, 16), (4.1, 17.4), (2.6, 18.4), (1.7, 18.7), (1.7, 19.2)], 40, HULL, ORANGE, False)
    for k in range(40): a = 2*math.pi*k/40; q = V((x+(RV+.18)*math.cos(a), VY+(RV+.18)*math.sin(a), 0)); cyl(ma, q+UP*13.3, q+UP*14.5, .12, None, 6, MECH, STEEL)
    arc(ma, o, RV, OZ0, OZ1, a0+HW, a0+2*math.pi-HW, 30, HULL, CREAM); arc(ma, o, RV-.5, OZ0, OZ1, a0+HW, a0+2*math.pi-HW, 24, PAINT, (.10, .06, .05), True)
    lathe(ma, o, [(RV, OZ0), (0, OZ0)], 40, MECH, GUN, False); lathe(ma, o, [(0, OZ1), (RV, OZ1)], 40, MECH, GUN, False)
    for sg in (-1, 1):                                                                   # cut edges, painted so you see it is a cut
        a = a0+sg*HW; e = V((math.cos(a), math.sin(a), 0)); t = V((-e.y, e.x, 0)); obox(ma, V(o)+e*(RV-.24)+UP*OZ0, e, t, UP, .30, .10, OZ1-OZ0, PAINT, YEL, 0, True)
    for z in (OZ0, OZ1): P = [V(o)+V((math.cos(a0+HW*u), math.sin(a0+HW*u), 0))*RV+UP*z for u in [-1+i/5 for i in range(11)]]; [cyl(ma, p, q, .13, None, 6, PAINT, YEL, False) for p, q in zip(P, P[1:])]
    seen = {}
    for i in range(-7, 8):                                                               # only the tubes you can see
        for j in range(12):
            u = i*.62+(j % 2)*.31; w = 4.7-j*.54
            if u*u+w*w < 4.72**2 and seen.setdefault((i, j % 2), 0) < 2: seen[(i, j % 2)] += 1; q = V((x, VY+u, 0))+d*w; [cyl(ma, q+UP*za, q+UP*zb, (.15, .17)[seen[(i, j % 2)]-1], None, 7, m if seen[(i, j % 2)] == 1 and j % 2 == 0 else H3 if m == H2 else H2 if m == H1 else PAINT, (.20, .08, .05), False) for za, zb, m in ((OZ0, -9, H3), (-9, 1.5, H2), (1.5, OZ1, H1))]
    for z in [OZ0+3.6+3.6*i for i in range(7)]: lathe(ma, o, [(4.72, z-.09), (4.86, z-.09), (4.86, z+.09), (4.72, z+.09)], 32, MECH, GUN, False); [fc(ma, [(x, VY-4.7, z+e), (x+face*4.4, VY-2.6, z+e), (x+face*4.4, VY+2.6, z+e), (x, VY+4.7, z+e)], UP*e, MECH, GUN) for e in (.09, -.09)]; pts = [(x, VY-4.7), (x+face*4.4, VY-2.6), (x+face*4.4, VY+2.6), (x, VY+4.7)]; [fc(ma, [(*p, z-.09), (*q, z-.09), (*q, z+.09), (*p, z+.09)], (face, (p[1]+q[1])/2-VY, 0), PAINT, GUN) for p, q in zip(pts, pts[1:])]
    for z in (-14.6, -8., 2.5, 9.): arc(ma, o, RV+.05, z-.14, z+.14, a0+HW, a0+2*math.pi-HW, 30, PAINT, ORANGE)
    cyl(col, (x, VY, F), (x, VY, 12), 6.1, None, 16)
    for y, t, z in ((VY-RV-.02, -YV, 5.8), (VY+RV+.02, YV, 5.8)): sign(ma, (x, y+t.y*.05, z), t, 5.6, 2.2, [(name, .8, .35), (sub, .3, -.6, YEL)], RUST)
    for k in range(6): a = a0+HW+.35+k*.9; q = V((x+(RV+.02)*math.cos(a), VY+(RV+.02)*math.sin(a), 0)); e = V((math.cos(a), math.sin(a), 0)); handwheel(ma, q+UP*(F+4.4), e, .4)
    e = -d; b = V((x, VY, 0))+e*RV                                                          # the side towards the gallery: hatch, sampling pipes, ladder, name
    r_ = UP.cross(e); sign(ma, b+e*.06+UP*5.4, e, 5.6, 2.2, [(name, .8, .35), (sub, .3, -.6, YEL)], RUST)
    cyl(ma, b-e*.2+UP*1.9-r_*.0, b+e*.25+UP*1.9, 1.05, None, 28, MECH, GUN); cyl(ma, b+e*.25+UP*1.9, b+e*.42+UP*1.9, .92, None, 28, HULL, ORANGE); handwheel(ma, b+e*.42+UP*1.9, e, .5)
    for k in range(16): t = 2*math.pi*k/16; q = b+e*.25+UP*1.9+(r_*math.cos(t)+UP*math.sin(t))*.98; cyl(ma, q, q+e*.1, .05, None, 6, MECH, STEEL)
    txt(ma, 'MIND YOUR FINGERS' if face > 0 else 'MIND ITS FINGERS', .13, b+e*.03+UP*.62, r_, YEL)
    for k, (c, z0, z1) in enumerate(((COPPER, -19, 12.6), (FROST, -17, 11), (ORANGE, -18, 8.2), (TEAL, -16, 12.0), (COPPER, -18, 9.5))):
        t = (math.pi if face > 0 else 0)+(.42+.075*k); q = V((x+(RV+.32)*math.cos(t), VY+(RV+.32)*math.sin(t), 0)); i_ = V((-math.cos(t), -math.sin(t), 0))*.5; pipe(ma, [q+i_+UP*z0, q+UP*z0, q+UP*z1, q+i_+UP*z1], .13, c, HULL, 8, 3.4, STEEL)
    t = (math.pi if face > 0 else 0)-.5; u = V((math.cos(t), math.sin(t), 0)); v_ = V((-u.y, u.x, 0)); q = V((x, VY, 0))+u*(RV+.35)
    for sg in (-1, 1): cyl(ma, q+v_*.28*sg+UP*(F+4), q+v_*.28*sg+UP*15.2, .04, None, 6, PAINT, YEL, False)
    for i in range(int((15-F-4)/.4)): z = F+4.3+.4*i; cyl(ma, q-v_*.28+UP*z, q+v_*.28+UP*z, .025, None, 5, PAINT, YEL, False)
    lathe(ma, (x, VY, 0), [(7.0, F+.02), (6.7, F+.02)], 40, PAINT, YEL, False)
V1, V2 = 51., 69.
for x, f, n, t in ((V1, 1, 'HOT' if ONE else 'WARM', f'EXCHANGER {NO[0]}'), (V2, -1, 'HOTTER' if ONE else 'VERY WARM', f'EXCHANGER {NO[1]}')): vessel(x, f, n, t)
pipe(ma, [(X0, VY, 20.1), (V2, VY, 20.1), (V2, VY, 19.0)], 1.15, LAG, HULL, 18, 7, ORANGE); cyl(ma, (V1, VY, 19.), (V1, VY, 20.1), 1.15, None, 18, HULL, LAG); cyl(ma, (X0+.1, VY, 20.1), (X0+.7, VY, 20.1), 1.7, None, 20, MECH, GUN)
for x in (V1, V2):                                                                       # out to the pylon and back
    for z, r, c, t in ((9.6, 1.05, COPPER, 'OUT.  HOT'), (-12.2, 1.25, FROST, 'BACK.  COLD')):
        pipe(ma, [(x, VY-RV+.2, z), (x, HA, z)], r, c, HULL, 18, 6, ORANGE if z > 0 else SKYB); cyl(ma, (x, HA+.1, z), (x, HA+.55, z), r*1.6, None, 24, MECH, GUN); mach_y = HA+.55
        for k in range(14): a = 2*math.pi*k/14; q = V((x+r*1.42*math.cos(a), mach_y, z+r*1.42*math.sin(a))); cyl(ma, q, q+YV*.12, .09, None, 6, MECH, STEEL)
        sign(ma, (x+3.6, HA+.2, z), YV, 3.2, .8, [(t, .36, 0)], RUST if z > 0 else SKYB)
for z, c in ((-10.4, FROST), (12., COPPER)):                                             # to the hot plates in the outer wall
    pipe(ma, [(V2+RV-.2, VY, z), (X1-.9, VY, z)], .6, c, HULL, 14, 4, ORANGE); cyl(ma, (X1-.9, HA+1.4, z), (X1-.9, HB-1.4, z), .5, None, 14, HULL, c)
def comb(name, h):
    """sliding half of a shutter: it opens and closes the gaps over the glow"""
    s = proto(name); n = int(h/1.0); [box(s, (0, 0, -h/2+.5+i), (.09, 7.2, .52), PAINT, GUN) for i in range(n)]; [box(s, (0, y, 0), (.16, .22, h), PAINT, ORANGE) for y in (-3.5, 0, 3.5)]; return s
SHUT = comb('Shutter', 7)
for i in range(4):
    y = HA+(HB-HA)*(i+.5)/4
    for j, z in enumerate((15.8 if False else 7.2, -14.6)):
        z += .3; box(ma, (X1-.14, y, z), (.1, 7.6, 7.4), H2 if j == 0 else H3)
        for q in range(7): box(ma, (X1-.30, y, z-3.0+q), (.08, 7.2, .48), PAINT, DARK)
        for a, b, w, h in ((-3.85, 0, .3, 8.0), (3.85, 0, .3, 8.0), (0, 3.85, 8.0, .3), (0, -3.85, 8.0, .3)): box(ma, (X1-.32, y+a, z+b), (.5, w, h), HULL, RUST, .03)
        move(f'Slide_Y_{(5, 7, 4, 6)[i]}_24_Shutter{i+1}{"ab"[j]}', SHUT, X1-.46, y, z+.25)
for i in range(4): cyl(ma, (X1-.9, HA+(HB-HA)*(i+.5)/4, 11.4 if True else 0), (X1-.5, HA+(HB-HA)*(i+.5)/4, 11.4), .3, None, 10, MECH, GUN)
sign(sh, (X0+.5, -314.6, 4.6), XV, 7.4, 1.5, [('THE OUTER WALL IS SUPPOSED TO GLOW', .32, .25), ('THE INNER WALL IS NOT.  TELL SOMEONE', .28, -.35, YEL)], NAVY)
# circulating pumps, motor on top, bare shaft between
SHAFT = proto('PumpShaft'); cyl(SHAFT, (0, 0, -.75), (0, 0, .75), .2, None, 12, PAINT, STEEL); cyl(SHAFT, (0, 0, -.22), (0, 0, .22), .5, None, 18, PAINT, ORANGE); [box(SHAFT, (.5*math.cos(a), .5*math.sin(a), 0), (.16, .16, .4), PAINT, BLK) for a in (0, 2.09, 4.19)]
def pump(x, y, c, no, rate):
    solid(ma, (x-1.6, y-1.6, F), (x+1.6, y+1.6, F+.4), HULL, YEL, .06); lathe(ma, (x, y, F), [(1.0, .4), (1.75, .7), (1.95, 1.4), (1.75, 2.1), (.9, 2.4), (0, 2.4)], 28, HULL, c, False); cyl(ma, (x, y, F+2.4), (x, y, F+2.7), .75, None, 20, MECH, GUN)
    for k in range(4): a = math.pi*(k+.5)/2; q = V((x+1.05*math.cos(a), y+1.05*math.sin(a), F)); cyl(ma, q+UP*2.1, q+UP*4.2, .12, None, 8, PAINT, YEL)
    move(f'Spin_Y_{rate}_PumpShaft{no}', SHAFT, x, y, F+3.4); lathe(ma, (x, y, F), [(0, 4.1), (1.35, 4.1), (1.35, 4.35), (1.15, 4.4), (1.15, 7.2), (.95, 7.6), (0, 7.75)], 24, HULL, shade(c, 1.3), False)
    for k in range(20): a = 2*math.pi*k/20; e = V((math.cos(a), math.sin(a), 0)); obox(ma, V((x, y, F+4.6))+e*1.22, e, V((-e.y, e.x, 0)), UP, .1, .03, 2.4, PAINT, shade(c, 1.1))
    solid(ma, (x+1.2, y-.35, F+5), (x+1.75, y+.35, F+6), HULL, CREAM, .03, False); cyl(col, (x, y, F), (x, y, F+4), 1.7, None, 10); txt(ma, str(no), .8, (x, y+1.97, F+1.4), (-1, 0, 0), WHT); cyl(ma, (x, y+1.8, F+1.4), (x, y+1.96, F+1.4), .6, None, 20, PAINT, BLK)
PY = HB-7.6
for i, x in enumerate((V1-4, V1+4, V2-4, V2+4)): pump(x, PY, TEAL, i+1, (35, 32, 38, 30)[i]); pipe(ma, [(x, PY-1.7, F+1.4), (x, VY+4.2, F+1.4)], .62, COPPER, HULL, 14, 3, ORANGE); box(col, (x, (PY+VY+4)/2, F+1.), (1.3, PY-VY-4, 2)); pipe(ma, [(x+1.75, PY, F+1.4), (x+2.7, PY, F+1.4), (x+2.7, HB-.9, F+1.4), (x+2.7, HB-.9, -5), (x+2.7, HB, -5)], .4, LAG, HULL, 12, 4, ORANGE)

# ------------------------------------------------------------------ COLD BAY: four plate exchangers, the cold drum above them, fans behind
def stack(x, no):
    y0, y1 = -379., -365.6; solid(ma, (x-2.4, y0-.4, F), (x+2.4, y1+.4, F+.35), HULL, YEL, .05)
    for y, c in ((y0, SKYB), (y1, SKYB)): box(ma, (x, y, F+3.4), (4.4, .5, 6.1), HULL, c, .08)
    n = 40
    for i in range(n): y = y0+.5+(y1-y0-1.)*i/(n-1); box(ma, (x, y, F+3.3), (3.8, .13, 5.3), PAINT, (STEEL, ICE, STEEL, (.36, .50, .56))[i % 4]); i % 5 == 2 and box(ma, (x, y, F+.62), (3.9, .5, .16), PAINT, FROST)
    for a in (-2.0, 2.0):
        for z in (1.2, 3.4, 5.6): cyl(ma, (x+a, y0-.6, F+z), (x+a, y1+.6, F+z), .07, None, 6, MECH, STEEL); [cyl(ma, (x+a, y-.12, F+z), (x+a, y+.12, F+z), .16, None, 6, MECH, GUN) for y in (y0-.4, y1+.4)]
    box(ma, (x, (y0+y1)/2, F+6.35), (.4, y1-y0+.6, .4), HULL, GREY); box(col, (x, (y0+y1)/2, F+3.3), (4.4, y1-y0+.6, 6.6))
    for a, z, c in ((-1.2, 1.5, FROST), (1.2, 1.5, COPPER), (-1.2, 5.2, COPPER), (1.2, 5.2, FROST)): pipe(ma, [(x+a, y1, F+z), (x+a, CB, F+z)], .42, c, HULL, 12, 3.2, SKYB if c == FROST else ORANGE)
    box(col, (x, (y1+CB)/2, F+3.2), (3.4, CB-y1, 6)); sign(ma, (x, y0-.3, F+4.2), -YV, 3.0, 1.0, [(f'PLATES {no}', .42, .12), ('NOT A TOAST RACK' if no % 2 else 'PLEASE DO NOT FILE HERE', .16, -.32, YEL)], NAVY)
SX = (49.5, 57.5, 65.5, 73.5)
for i, x in enumerate(SX): stack(x, i+1+(0 if ONE else 4))
DZ, DY, DR = 11.2, -373.5, 3.1                                                           # the cold drum
P = [(46.0, .0), (46.2, 1.5), (47.0, 2.5), (48.4, DR), (76.6, DR), (78.0, 2.5), (78.8, 1.5), (79.0, 0.)]
for (a, r), (b, q) in zip(P, P[1:]): cyl(ma, (a, DY, DZ), (b, DY, DZ), max(r, .02), max(q, .02), 28, HULL, FROST, False)
for x in (50, 56, 62.5, 69, 75): cyl(ma, (x-.35, DY, DZ), (x+.35, DY, DZ), DR+.16, None, 28, HULL, SKYB); [box(ma, (x, DY+k*(DR-.1), (DZ+C)/2+.4), (.5, .3, C-DZ), HULL, GREY) for k in (-1, 1)]
for _ in range(70): x, a = R.uniform(48.5, 76.5), R.uniform(-.55, .55); l = R.uniform(.3, 1.5); q = V((x, DY+DR*math.sin(a), DZ-DR*math.cos(a)+.05)); cyl(ma, q, q-UP*l, .09, .005, 6, PAINT, WHT, False)
for y, r in ((DY+DR+.03, (-1, 0, 0)), (DY-DR-.03, (1, 0, 0))): txt(ma, 'COLD' if ONE else 'COLDER', 1.45 if ONE else 1.15, (59.25, y, DZ-.05), r, SKYB)
for x in SX: pipe(ma, [(x+(.0), DY, DZ-DR+.2), (x, DY, F+6.4)], .45, FROST, HULL, 12, 6, SKYB)
ZE = DZ-.80; pipe(ma, [(46.4, DY, DZ), (43., DY, DZ), (43., DY+5.5, ZE), (43., CB, ZE)], .9, FROST, HULL, 16, 6, SKYB); cyl(ma, (43, CB-.6, ZE), (43, CB-.1, ZE), 1.5, None, 20, MECH, GUN)      # lower at the bow end: the hot lead pipe of the aft loop passes over it, axis z 13.15, 2.60 thick
FAN = proto('Fan'); cyl(FAN, (0, -.35, 0), (0, .5, 0), .8, .55, 18, HULL, ORANGE)
for k in range(7): a = 2*math.pi*k/7; e = V((math.cos(a), 0, math.sin(a))); t = V((-e.z, 0, e.x)); obox(FAN, e*2.2, e, (t+YV*.55).normalized(), e.cross((t+YV*.55).normalized()), 1.5, .62, .07, HULL, CREAM, 0, True)
for i, x in enumerate((54, 71)):
    z = .5; cyl(ma, (x, CA+.12, z), (x, CA+.2, z), 4.1, None, 32, PAINT, BLK); N = 32
    for k in range(N):
        p = lambda r, y, j: V((x+r*math.cos(2*math.pi*j/N), CA+y, z+r*math.sin(2*math.pi*j/N))); mid = V((x, CA, z))
        for f, n in (([p(3.9, .2, k), p(3.9, .2, k+1), p(3.9, 1.3, k+1), p(3.9, 1.3, k)], mid-p(1, 0, k+.5)), ([p(4.4, .1, k), p(4.4, .1, k+1), p(4.4, 1.3, k+1), p(4.4, 1.3, k)], p(1, 0, k+.5)-mid), ([p(3.9, 1.3, k), p(3.9, 1.3, k+1), p(4.4, 1.3, k+1), p(4.4, 1.3, k)], YV)): fc(ma, f, V(n)-YV*V(n).y if n is not YV else n, HULL, SKYB if k % 4 else YEL)
    for q in range(-3, 4): h = math.sqrt(3.9**2-(q*1.1)**2); cyl(ma, (x+q*1.1, CA+1.25, z-h), (x+q*1.1, CA+1.25, z+h), .035, None, 5, PAINT, STEEL, False)
    move(f'Spin_Z_{(24, -19)[i]}_Fan{i+1}', FAN, x, CA+.7, z)
sign(sh, (62.5, CA+.6, 6.6), YV, 7, 1.6, [('BIG FAN', .7, .25), ('OF BIG FANS' if ONE else 'SIGNED PHOTOS AT THE DESK', .3, -.5, YEL)], NAVY)

# ------------------------------------------------------------------ THE SPAR, seen from both bays
for y, n, s in ((HA+.16, YV, 1), (CB-.16, -YV, -1)):
    for z in (3.6, 16.4): box(sh, (60, y, z), (44, .16, .3), PAINT, YEL)
    txt(sh, 'PYLON SPAR', 2.6, (60, y+n.y*(-.04), 14.2), (-s, 0, 0), NAVY); txt(sh, '8 M OF SOLID SHIP.  DO NOT DRILL' if ONE else 'NOBODY KNOWS WHO DRILLED THE HOLE', .7, (60, y+n.y*(-.04), 5.0), (-s, 0, 0), DRED)
    for i in range(45): x = 38+i; cyl(sh, (x, y, 3.6), (x, y+n.y*.16, 3.6), .08, None, 6, MECH, STEEL); cyl(sh, (x, y, 16.4), (x, y+n.y*.16, 16.4), .08, None, 6, MECH, STEEL)

# ------------------------------------------------------------------ CONTROL DESK, boards, cabinets
AX = 70.; dy0 = GF+.35
solid(gal, (AX-6, dy0, 0), (AX+6, dy0+.75, .78), HULL, DARK, .04); box(gal, (AX, dy0+.38, .8), (12.2, .95, .05), PAINT, WOOD)
for i, (n, w) in enumerate((('power', .7), ('loop', 1.3), ('core', 1.3), ('water', 1.3), ('turbine', 1.3), ('alarms', .7))): x = AX+4.9-1.95*i; display(gal, n, (x, dy0+.32, 1.18), (-1, 0, 0), (0, -.25, .97), w, .62, 8, .04, RUST if i % 2 else BLK); keys(gal, (x, dy0+.68, .835), (-1, 0, 0), (0, -1, 0), 1., .22, 14, 3, .3)
for x, c in ((AX-3.4, ORANGE), (AX, YEL), (AX+3.4, ORANGE)): cyl(gal, (x, dy0+1.5, .02), (x, dy0+1.5, .46), .04, None, 8, PAINT, STEEL); cyl(gal, (x, dy0+1.5, 0), (x, dy0+1.5, .05), .3, None, 10, PAINT, BLK); box(gal, (x, dy0+1.5, .5), (.5, .5, .1), CLOTH, c, .04); box(gal, (x, dy0+1.76, .88), (.46, .08, .6), CLOTH, c, .03)
for q in range(3): put(AX-5+2.1*q, dy0+.2, .825, 0, lambda s, c: cabin.mug(s, 0, 0, 0, (ORANGE, WHT, YEL)[q]))
sign(sh, (60, HB-1.32, 11.5), -YV, 30, 5.2, [('HEAT EXCHANGERS '+' AND '.join(NO), 2.0, .9), ('IF YOU CANNOT STAND THE HEAT, SEE THE NOTICE NEXT DOOR', .7, -1.5, YEL)], NAVY, WHT, .5)
sign(sh, (47.5, HB-.3, 3.1), -YV, 7.6, 3.6, [('TODAY', .42, 1.2, YEL), ('TEMPERATURE    HOT', .42, .4), ('YESTERDAY      ALSO HOT', .42, -.4), ('OUTLOOK        GUESS', .42, -1.2, ORANGE)], BLK, WHT, .2)
sign(gal, (X1-.6, HB-2.7, 2.6), -XV, 3.4, 1.1, [('SHUTTERS', .4, .18), ('THEY OPEN ON THEIR OWN.  IT IS FINE', .15, -.3, YEL)], NAVY)
for yy, n in ((-317, 'water'), (-340, 'log'), (-358, 'water'), (-376, 'loop')):              # cabinets along the inboard galleries
    solid(gal, (X0+.12, yy-1.2, 0), (X0+.95, yy+1.2, 2.1), HULL, CREAM, .03); display(gal, n, (X0+.96, yy+.35, 1.5), (0, 1, 0), UP, 1.0, .5, 5, .03); [box(gal, (X0+.97, yy-.5-.13*q, 1.7), (.04, .08, .08), (GREEN, GREEN, RED, BAY)[q], OFF) for q in range(4)]; box(gal, (X0+.97, yy-.6, 1.1), (.03, .7, .5), PAINT, YEL)
# dials on the bridge, their needles shaking
DIAL = proto('Needle'); box(DIAL, (0, 0, .22), (.05, .02, .5), PAINT, DRED); cyl(DIAL, (0, -.02, 0), (0, .02, 0), .06, None, 10, PAINT, BLK)
for i, (x, t) in enumerate(((52.5, 'TUBES'), (55.5, 'SHELL'), (64.5, 'NERVES'))):
    y = GB-2.9; solid(gal, (x-.1, y-.1, 0), (x+.1, y+.1, 1.2), PAINT, STEEL); cyl(gal, (x, y-.14, 1.75), (x, y+.1, 1.75), .72, None, 28, PAINT, OCH); cyl(gal, (x, y+.1, 1.75), (x, y+.112, 1.75), .62, None, 28, PAINT, WHT); txt(gal, t, .15, (x, y+.125, 1.42), (-1, 0, 0), BLK)
    for k in range(9): a = math.pi*(-.1+1.2*k/8); q = V((x+.52*math.cos(a), y+.118, 1.75+.52*math.sin(a))); box(gal, q, (.05, .01, .05), PAINT, DRED if (k < 3) else BLK)
    move(f'Swing_Z_{(31, 22, 60)[i]}_{(12, 20, 55)[i]}_Needle{i+1}', DIAL, x, y+.14, 1.75)

# ------------------------------------------------------------------ THE CREW'S OWN IMPROVEMENTS
def snowman(s, c):
    for z, r in ((.5, .55), (1.25, .4), (1.8, .27)): cabin.blob(s, (0, 0, z), (r, r, r), PAINT, WHT, 1., 16)
    cyl(s, (0, .22, 1.82), (0, .62, 1.80), .05, .005, 8, PAINT, ORANGE); [cyl(s, (k*.09, .23, 1.9), (k*.09, .265, 1.9), .028, None, 8, PAINT, BLK) for k in (-1, 1)]; [cyl(s, (0, .37, z), (0, .41, z), .03, None, 8, PAINT, BLK) for z in (1.2, 1.35)]
    cyl(s, (0, 0, 2.0), (0, 0, 2.05), .3, None, 18, PAINT, YEL); cabin.blob(s, (0, 0, 2.04), (.22, .24, .18), PAINT, YEL, 1., 14); cyl(s, (0, 0, 1.52), (0, 0, 1.62), .3, None, 16, CLOTH, DRED); box(s, (.18, .3, 1.35), (.12, .05, .4), CLOTH, DRED)
    [cyl(s, (k*.36, 0, 1.3), (k*.95, .1, 1.6), .025, .012, 5, PAINT, WOOD) for k in (-1, 1)]; box(s, (1.1, .1, .45), (.8, .04, .4), PAINT, NAVY); text(s, 'GARY', .16, (1.1, .13, .52), (-1, 0, 0), UP, PAINT, WHT, 2); text(s, 'COLD SIDE SUPERVISOR', .05, (1.1, .13, .37), (-1, 0, 0), UP, PAINT, YEL, 2); box(c, (0, 0, .9), (1, 1, 1.8))
if ONE:                                                                                  # the pipe inspection room, with towels
    a, b, c_, d = 74.6, 80.4, HA+.6, HA+5.0; hh = 2.7
    for x0, y0, x1, y1 in ((a, c_, a+.14, d), (b-.14, c_, b, d), (a, c_, b, c_+.14), (a, d-.14, a+1.4, d), (a+2.6, d-.14, b, d)): solid(pr, (x0, y0, F), (x1, y1, F+hh), PAINT, WOOD)
    for i in range(9): z = F+.15+.3*i; [box(pr, ((u+v)/2, d+.012, z), (v-u, .03, .25), PAINT, shade(WOOD, R.uniform(.8, 1.2))) for u, v in ((a, a+1.4), (a+2.6, b))]; box(pr, (a-.012, (c_+d)/2, z), (.03, d-c_, .25), PAINT, shade(WOOD, R.uniform(.8, 1.2)))
    box(pr, (a+2, d-.07, F+2.45), (1.2, .14, .5), PAINT, WOOD); solid(pr, (a-.3, c_, F+hh), (b+.3, d+.3, F+hh+.16), PAINT, shade(WOOD, .7)); quad(pr, a+.14, c_+.14, b-.14, d-.14, F+.02, PAINT, shade(WOOD, 1.2))
    for k in range(2): solid(pr, (a+.2, c_+.14+.8*(1-k) if False else c_+.14, F), (b-.2, c_+1.5-.75*k, F+.5+.45*k), PAINT, shade(WOOD, 1.1+.1*k))
    for i in range(8): cyl(pr, (b-.7, d-1.9+.16*i, F+.05), (b-.7, d-1.9+.16*i, F+1.1), .06, None, 8, H2, OFF)
    cyl(pr, (b-1.6, d-.8, F+.02), (b-1.6, d-.8, F+.32), .16, .2, 14, PAINT, shade(WOOD, .8)); cyl(pr, (b-1.0, d-1.2, F+hh), (b-1.0, d-1.2, F+hh+1.4), .16, None, 12, HULL, GUN)
    sign(pr, (a+4.2, d+.1, F+1.9), YV, 2.8, .9, [('NOT A SAUNA', .28, .16), ('PIPE INSPECTION.  BRING A TOWEL', .13, -.22, YEL)], NAVY)
    for i, c in enumerate((WHT, ORANGE, SKYB, YEL)): x = a+3.1+.7*i; box(pr, (x, d+.07, F+1.05), (.46, .05, .85), CLOTH, c)
    box(pr, (a+4.2, d+.08, F+1.5), (2.8, .05, .05), PAINT, STEEL); SOCK += [('Light_Room_Sauna', W(a+2.6, c_+2.6, F+2.3))]
    put(54, -381.6, F, math.pi/2, lambda s, c: snowman(s, c))
else:                                                                                    # heat test station: pizza
    x, y = 77.6, HA+2.6; solid(pr, (x-2.2, y-1.1, F), (x+2.2, y+1.1, F+.9), HULL, CREAM, .04); box(pr, (x, y, F+.94), (4.6, 2.4, .08), PAINT, WOOD, .02); solid(pr, (x-1.0, y-.9, F+.98), (x+1.0, y+.6, F+2.1), HULL, RUST, .12); box(pr, (x, y+.61, F+1.42), (1.4, .04, .42), H1); box(pr, (x, y+.64, F+1.9), (1.6, .05, .12), PAINT, YEL)
    pipe(pr, [(x, y-.4, F+2.0), (x, y-.4, F+3.4), (x, HA, F+3.4)], .22, COPPER, HULL, 12, 2, ORANGE)
    for i, (dx, dyy) in enumerate(((-1.7, .5), (1.6, .6), (1.65, -.4))):
        o = V((x+dx, y+dyy, F+.985)); cyl(pr, o, o+UP*.03, .34, None, 20, PAINT, (.72, .48, .20)); cyl(pr, o+UP*.03, o+UP*.04, .29, None, 20, PAINT, (.80, .28, .06)); [cyl(pr, o+V((.17*math.cos(a), .17*math.sin(a), .04)), o+V((.17*math.cos(a), .17*math.sin(a), .052)), .05, None, 8, PAINT, DRED) for a in (0, 1.3, 2.5, 3.8, 5.)]
    sign(pr, (x, y+1.16, F+.5), YV, 3.2, .6, [('HEAT TEST STATION 4', .2, .1), ('RESULTS SERVED AT NOON', .13, -.17, YEL)], NAVY); [(cyl(pr, (x-2+i*1.3, y+2.1, F), (x-2+i*1.3, y+2.1, F+.7), .05, None, 8, PAINT, STEEL), cyl(pr, (x-2+i*1.3, y+2.1, F+.7), (x-2+i*1.3, y+2.1, F+.78), .24, None, 16, PAINT, ORANGE)) for i in range(4)]
    x0, x1, y0, y1 = 47, 77, CA+1.4, CA+4.2; quad(pr, x0, y0, x1, y1, F+.012, PAINT, ICE); quad(pr, 61.9, y0, 62.1, y1, F+.016, PAINT, DRED)      # the ice rink nobody planned
    for gx, s_ in ((x0+.8, 1), (x1-.8, -1)):
        ym = (y0+y1)/2; [cyl(pr, (gx, ym+k*.9, F), (gx, ym+k*.9, F+1.2), .05, None, 8, PAINT, DRED) for k in (-1, 1)]; cyl(pr, (gx, ym-.9, F+1.2), (gx, ym+.9, F+1.2), .05, None, 8, PAINT, DRED)
        for k in range(10): y = ym-.9+.2*k; cyl(pr, (gx, y, F+1.2), (gx-s_*.6, y, F), .008, None, 3, PAINT, WHT, False)
        for k in range(5): cyl(pr, (gx-s_*.12*k, ym-.9, F+1.2-.24*k), (gx-s_*.12*k, ym+.9, F+1.2-.24*k), .008, None, 3, PAINT, WHT, False)
        quad(pr, gx-.03, y0, gx+.03, y1, F+.016, PAINT, DRED)
    cyl(pr, (64.2, CA+2.4, F+.012), (64.2, CA+2.4, F+.05), .06, None, 14, PAINT, BLK); [(cyl(pr, (63.4+i, CA+2.2, F+.04), (64.3+i, CA+3.0+.2*i, F+.05), .022, None, 5, PAINT, WOOD), box(pr, (63.3+i, CA+2.1, F+.04), (.3, .05, .06), PAINT, BLK)) for i in range(2)]
    sign(pr, (62, CA+1.25, F+2.6), YV, 4.6, 1.2, [('THIS IS A LEAK, NOT A RINK', .24, .25), ('COLD SIDE 3   REACTOR 2', .22, -.25, YEL)], NAVY)
def coats(s, c):
    box(s, (0, .05, 1.85), (3.0, .06, .1), PAINT, WOOD); rnd = random.Random(4)
    for i, k in enumerate((ORANGE, SKYB, YEL, ORANGE)): cabin.jacket(s, -1.1+.72*i, -.12, 1.8, k, rnd)
sign(sh, (X0+.45, DC+6.8, 2.75), XV, 3.4, .7, [('TAKE A COAT', .26, .1), ('BRING IT BACK WARM', .14, -.2, YEL)], NAVY)
place(pr, M.Translation(W(X0+.2, DC+6.8, 0)) @ M.Rotation(sx*math.pi/2, 4, 'Z'), coats)
SOCK += [(f'Light_Hall_{i}', W(*p)) for i, p in enumerate(((60, -317, 20), (60, -336, 19), (43.5, -316, -12), (77.5, -318, -12), (60, -340, -13), (60, -362, 19), (52, -380.5, -8), (71, -380.5, -8)))]+[(f'Light_Hot_{i}', W(*p)) for i, p in enumerate(((60, VY, 4), (60, VY, -12), (X1-3, VY-6, 6)))]+[('Light_Room_Desk', W(AX, HB-1.4, 3.6))]
masts(pr, SOCK, [(x, y, F) for x in (39., 81.) for y in (-357., -371., -342.5)], (60, -358, F), 6., lambda p: W(*p))

import double_wall; ITEMS.append(('Heat_DoubleWall', double_wall.build(sx), M()))      # the steel behind the lining towards the reactor hall
import leads; leads.lead(ma, [(sx*(X1+.2), -362-19.5*(X1+.2-77)/65.4, -2-2.5*(X1+.2-77)/65.4), (sx*77, -362, -2), (sx*77, -304.2, -2)], (0, 0, 1), 1.7)      # jump leads, out of the aft pylon (build_nacelle.py) and on under the gallery
if sx > 0:                                                                                   # the shaft from under the cistern comes up through the floor here; its cabin belongs to build_under.py
    import carve; q = halls.UNDER['shaft']; print('shaft', [(s.name, carve.cut(s, M(), (q[0], q[2], F-.1), (q[1], q[3], F+2.75))) for s in (sh, ma, gal, pr, col)])
# ------------------------------------------------------------------ emergency blowers of the lead loops, argon bottles of the pump columns, cooling water and its steel (cad/equipment/lead_gas.py, S-165)
def blower(x, y, a, no):
    """set on one frame: cooler, blower with canned motor under it, pipe over both, valves. u along the set, gas in at +u"""
    u, v = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); o = V((x, y, F)); at = lambda p, q, z=0.: o+u*p+v*q+UP*z; BL = (.30, .45, .60)
    for q in (-.95, .95): obox(ma, at(0, q), u, v, UP, 2.1, .10, .25, PAINT, GUN, 0, True)
    for p in (-1.9, 0, 1.9): obox(ma, at(p, 0), u, v, UP, .10, .95, .24, PAINT, GUN, 0, True); [obox(ma, at(p, q), u, v, UP, .15, .15, .03, MECH, STEEL, 0, True) for q in (-.95, .95)]
    obox(ma, at(0, 0, .25), u, v, UP, 2.1, 1.05, .02, FLOOR, STEEL, 0, True)
    cyl(ma, at(1.0, 0, .45), at(1.0, 0, 2.25), .40, None, 22, HULL, BL); [cyl(ma, at(1.0, 0, z-.03), at(1.0, 0, z+.03), .50, None, 22, MECH, GUN) for z in (1.15, 1.80)]; cyl(ma, at(1.0, 0, .27), at(1.0, 0, .45), .30, None, 12, PAINT, GUN)
    for z, c in ((1.29, FLOW_), (1.69, BACK_)): pipe(ma, [at(1.0, -.38, z), at(1.0, -1.25, z)], .057, c, HULL, 8, 9, STEEL)
    pipe(ma, [at(2.2, 0, .92), at(1.38, 0, .92)], .28, LAG, HULL, 14, 9, ORANGE); pipe(ma, [at(1.0, 0, 2.2), at(1.0, 0, 2.57), at(-.85, 0, 2.57), at(-.85, 0, 1.6)], .28, LAG, HULL, 14, 9, ORANGE)
    cyl(ma, at(-.85, 0, 1.12), at(-.85, 0, 1.68), .56, None, 24, HULL, BL); cyl(ma, at(-.85, 0, .30), at(-.85, 0, 1.12), .36, None, 20, HULL, TEAL); [cyl(ma, at(-.85, 0, z), at(-.85, 0, z+.04), .40, None, 20, MECH, GUN) for z in (.5, .8)]
    pipe(ma, [at(-1.35, 0, 1.40), at(-2.2, 0, 1.40)], .28, LAG, HULL, 14, 9, ORANGE); pipe(ma, [at(1.62, 0, .92), at(1.62, .62, .92), at(-1.3, .62, 1.0), at(-1.3, 0, 1.3)], .15, LAG, HULL, 10, 9, ORANGE)
    for p, z in ((1.86, .92), (-1.55, 1.40), (-1.92, 1.40)): cyl(ma, at(p-.095, 0, z), at(p+.095, 0, z), .33, None, 18, MECH, GUN); cyl(ma, at(p, 0, z), at(p, 0, z+.5), .03, None, 6, MECH, STEEL); obox(ma, at(p, 0, z+.46), u, v, UP, .14, .17, .32, PAINT, YEL if p > -1.6 else ORANGE, .02)
    obox(ma, at(.1, -.98, .3), u, v, UP, .32, .10, 1.25, PAINT, CREAM, .02); sign(ma, at(.1, -1.09, 1.25)+V((0, 0, 0)), -v, .58, .5, [(f'BLOWER {no}', .085, .12), ('RUNS WHEN', .05, -.03, YEL), ('NOTHING ELSE DOES', .05, -.13, YEL)], DRED, WHT, .02)
    obox(col, at(0, 0), u, v, UP, 2.2, 1.1, 2.8, PAINT, GUN)
FLOW_, BACK_ = (.10, .30, .50), (.30, .46, .56)
for i, (x, y, a) in enumerate(((54., -343., 0.), (60., -343., math.pi), (61.5, -360.5, math.pi/2), (77.5, -359., math.pi/2))): blower(x, y, a, i+1+(0 if ONE else 4))
for (x, y), n in (((43.5, -340.4), 'FORE'), ((43.5, -359.4), 'AFT')):                         # 10 m3 of argon over each pump column, hung from the roof, stayed to the wall
    lathe(ma, (x, y, 0), [(0, 15.1), (.5, 15.25), (.74, 15.6), (.80, 15.95), (.80, 19.75), (.74, 20.1), (.5, 20.45), (0, 20.6)], 24, HULL, (.42, .60, .42)); cyl(ma, (x, y, 14.99), (x, y, 15.4), .57, None, 20, HULL, GUN)
    for b_ in ((1.5, .26), (.26, 2.5)): box(ma, (x, y, 14.86), (*b_, .26), PAINT, (.40, .48, .62))
    for ex in (-.6, .6):
        for ey in (-1.1, 1.1): cyl(ma, (x+ex, y+ey, 14.8), (x+ex, y+ey, C), .033, None, 8, MECH, STEEL); box(ma, (x+ex, y+ey, C-.02), (.4, .4, .04), MECH, GUN); box(ma, (x+ex*.5, y+ey, 14.86), (.9, .2, .2), PAINT, (.40, .48, .62))
    cyl(ma, (x, y, 17.9), (x, y, 18.1), .84, None, 24, MECH, GUN); [(pipe_steel.bar(ma, (x-.6, y+e*.55, 18.), (37.3 if X0 < 37.3 else X0+.05, y+e*3.2, 18.), .14), box(ma, (max(X0, 37.3)+.03, y+e*3.2, 18.), (.04, .4, .4), MECH, GUN)) for e in (-1, 1)]
    cyl(ma, (x, y, 20.55), (x, y, 21.0), .15, None, 12, MECH, STEEL); txt(ma, 'ARGON', .42, (x, y-.81, 17.2), (1, 0, 0), WHT); txt(ma, n, .2, (x, y-.81, 16.75), (1, 0, 0), WHT)
def lead_x(x, y, no):
    """aft lead exchanger, upright and closed, on four long legs with sliding plates (rows A152, A153; cad/equipment/lead_exchangers_place.csv)"""
    lathe(ma, (x, y, 0), [(0, -15.4), (1.6, -15.0), (2.5, -14.1), (2.68, -13.2), (2.68, 10.6), (2.5, 11.5), (1.6, 12.4), (0, 12.8)], 32, HULL, CREAM)
    for z in (-13.2, -7.2, -1.3, 4.6, 10.6): lathe(ma, (x, y, 0), [(2.68, z-.12), (2.80, z-.12), (2.80, z+.12), (2.68, z+.12)], 32, MECH, GUN, False)
    for ex in (-1.9, 1.9):
        for ey in (-2.9, 2.9):
            box(ma, (x+ex, y+ey, F+.025), (.9, .9, .05), MECH, GUN); box(ma, (x+ex, y+ey, (F-12.6)/2), (.42, .42, -12.6-F), HULL, RUST, .03); box(col, (x+ex, y+ey, F+1.2), (.5, .5, 2.4))
            box(ma, (x+ex*.86, y+ey*.72, -12.9), (.5, 1.9, .5), HULL, RUST, .04); [pipe_steel.bar(ma, (x+ex, y+ey, z0), (x-ex if k else x+ex, y+ey if k else y-ey, z1), .16, RUST) for k in (0, 1) for z0, z1 in ((F+.6, -18.6), ) if (ex > 0) == (k == 0) or True]
    for e in (-1, 1): sign(ma, (x, y+e*2.72, 3.4), YV*e, 3.6, 1.5, [(f'LEAD EXCHANGER {no}', .32, .3), ('1200 DEGREES IN A GOOD MOOD', .15, -.3, YEL)], RUST)
def column(x, y, n):
    """column of a lead pump, its motor stands over the roof; catch pan round the foot (rows A154, A155)"""
    cyl(ma, (x, y, F), (x, y, 14.75), 1.65, None, 28, HULL, LAG); cyl(ma, (x, y, 14.75), (x, y, C), 2.06, None, 28, HULL, RUST); cyl(col, (x, y, F), (x, y, F+2.4), 1.7, None, 12)
    for z in (F+3, F+9, -8, -1, 6, 13): cyl(ma, (x, y, z-.1), (x, y, z+.1), 1.74, None, 28, MECH, GUN)
    lathe(ma, (x, y, 0), [(1.65, F+.02), (2.3, F+.02), (2.4, F+.32), (2.32, F+.32), (2.24, F+.08), (1.65, F+.08)], 28, HULL, YEL, False); cyl(ma, (x, y, 14.6), (x, y, 14.9), 2.2, None, 28, MECH, GUN)
    for e in (-1, 1): sign(ma, (x+e*1.67, y, F+2.6), XV*e, 1.9, .9, [(f'LEAD PUMP, {n}', .2, .18), ('THE PAN IS NOT A BATH', .1, -.2, YEL)], RUST)
for i, x in enumerate((53.5, 69.5)): lead_x(x, -361.2, i+3+(0 if ONE else 4))
column(47., -341., 'FORE'); column(47., -360., 'AFT')
print('water pipes and steel', pipe_steel.fit(ma, col, (X0, CA, F, X1, HB, C), 'CWH-S' if ONE else 'CWH-P', lambda p: V((abs(p[0]), p[1], p[2]))))
import escape; escape.fit('heat', [sh, ma, gal, pr], SOCK, sx)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for s in (sh, ma, gal, pr): s.fine = (22, 6) if s in (sh, gal) else (0, 0)
root = add('HeatHall'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, ma, gal, pr)]; cache = {}; made = []
for n, s, m in ITEMS: s.name in cache or cache.__setitem__(s.name, mesh(s)); made.append(add(n+'_'+SIDE, cache[s.name], root, m))
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6
if not QUICK: bake_ao(obs, made, 8, 32, .36)
lo = 's' if ONE else 'p'; vis = list(bpy.data.objects); print('tris', sum(len(o.data.polygons) for o in vis if o.data), [len(o.data.polygons) for o in obs], 'nodes', len(vis))
export(f'{OUT}/interior_heat_{lo}.glb', vis, export_tangents=True)
croot = add('HeatHallCollision'+SIDE, None); cs = [croot, add('HeatCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_heat_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*MO, sx*X1)); json.dump(dict(name='heat_exchanger_hall_'+lo, file=f'interior_heat_{lo}.glb', collider=f'interior_heat_{lo}_collider.glb', min=[a, F, -HB], max=[b, C, -CA], lights=[]), open(f'{OUT}/hall_heat_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.06, .065, .07, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 7000 if 'Hall' in n else 2500 if 'Hot' in n else 200; l.color = (1, .42, .14) if 'Hot' in n else (1, .92, .8); l.shadow_soft_size = 1.; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = 1.7; G = F+1.7; VW = {'aftx': ((62, -348.5, 1.7), (60, -361, -2), 15), 'cols': ((56, -350, G), (47, -352, -8), 15), 'blow': ((63, -336.5, G), (56, -343, F+1.4), 15), 'blow2': ((68, -352.5, G), (62, -361, F+1.6), 15), 'argon': ((52, -336, 6), (43.5, -340.4, 18.5), 16), 'feet': ((60, -334, G), (66, -327, F+1.5), 15), 'water': ((58, -357, G), (62, -367, -15), 14), 'lead': ((70, -371, -10), (79, -361, -2.5), 15), 'hot': ((X0+.8, DH+1.5, E), (62, -322, 2), 13), 'bridge': ((60, GF+2, E), (62, VY-4, 1), 13), 'desk': ((AX+3, HB-1, E), (62, -330, 2.5), 13), 'spar': ((60.8, GF, E), (60, HA, 5), 14), 'shutters': ((GO+.6, GB-1, E), (X1, -315, 2), 14), 'hfloor': ((60, HA+1.5, G), (62, -318, F+7), 13), 'pumps': ((60, -316.5, G), (72, -311, F+3), 14), 'nook': ((71.5, HA+9.5, G), (77.5, HA+3.5, F+1.6), 16), 'up': ((60, -306, G), (56, VY, 0), 13), 'board': ((60, GB+3, E), (60, HB, 7), 14), 'cold': ((X0+.8, DC+1.4, E), (64, -374, 2), 13), 'drum': ((62, GC+3.4, E), (62.5, CA, 4), 13), 'plates': ((45.5, -381.5, G), (60, -374, F+3), 14), 'crew': ((50.5, -381.4, G), (55, -381.8, F+1.3), 18) if ONE else ((49, -382.4, G), (62, -382, F+1), 14), 'cfloor': ((78.6, -382, G), (52, -374, F+9), 13), 'needles': ((56, GB-.9, E), (56, GB-3, 1.6), 15), 'coats': ((X0+3.2, DC+1.4, E), (X0, DC+6.8, 1.6), 16), 'top': ((38.5, -343, 20), (68, -320, -12), 13)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = W(*p), W(*t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/hx_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
