"""The jump drive: a ring 59 m across that stands upright round the main corridor, with a second coil 72 m across round it, in a hall 76 x 72 x 76 m ahead of the reactor. The corridor on deck 23 crosses the hall in a box of its own and goes through the middle of the ring.
Galleries on deck 23, a control cab over the corridor, stairs to the floor on deck 32. Same origin, axes and deck grid as the shell. Writes interior_jump.glb, its collider and hall_jump.json.
usage: python build_jump_drive.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import halls, mach, cabin, stores, pods, eva, escape, hall_out
import leads; H = halls.JUMP; HX, YA, YB, F, C, WI = (H[k] for k in ('hx', 'y0', 'front', 'z0', 'z1', 'walk')); TX, TA, TB = H['tube']; DY, DZ, RR, RC = H['y'], H['z'], H['R'], H['r']; R2, C2, A2 = H['outer']; AP = RC+.56; BA, BF = H['bridge']; L0, L1, M0, M1, SA, SB = H['stair']; pi = math.pi
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.86, .34, .46); SKYB = (.12, .32, .50); PLUM = (.24, .10, .34); LILAC = (.46, .32, .62); DOUGH = (.72, .42, .16); ROO = (.60, .32, .14)
SWIRL, ARC, PANE = 40, 41, 42
MATS[SWIRL] = mk('JumpSwirl', None, (0, 0, 0), 1, 0, (.50, .28, 1), 3.5, alpha=.16); MATS[ARC] = mk('JumpGlow', None, (0, 0, 0), 1, 0, (.55, .40, 1), 9); MATS[PANE] = mk('CabGlass', None, (.30, .25, .45), .05, 0, alpha=.10)
sh, mc, wk, pr = [Sec('Jump_'+n) for n in ('Shell', 'Machine', 'Works', 'Props')]; ITEMS = []; SOCK = []; R.seed(117)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); _ob = obox
def obox(*a, **k): _ob(*(a if len(a) > 8 else (*a, HULL, OFF)), **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def two(s, p, mat, c): p = [V(q) for q in p]; s.face(p, mat, c); s.face(p[::-1], mat, c)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def put(x, y, z, a, fn, s=None): place(s or pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
def beam(s, a, b, w, d, c, mat=HULL, coll=False):
    """square bar from a to b; w: half width across, d: half depth"""
    a, b = V(a), V(b); u = (b-a).normalized(); v = (YV if abs(u.y) < .9 else XV); v = (v-u*v.dot(u)).normalized(); n = v.cross(u); obox(s, (a+b)/2-n*d, v, u, n, w, (b-a).length/2, 2*d, mat, c)
    if coll: obox(col, (a+b)/2-n*d, v, u, n, w, (b-a).length/2, 2*d, HULL, OFF)
P = lambda a, r, d=0.: V((r*math.cos(a), DY+d, DZ+r*math.sin(a)))      # a point of the ring: angle from starboard upwards, distance from the axis, distance forward

# ================================================================== SHELL
LV = [(F, .3, MECH, (.12, .12, .13)), (F+1., .3, PAINT, YEL), (F+1.3, .12, HULL, (.40, .40, .46)), (F+12, .12, HULL, (.46, .46, .52)), (-3, .12, PAINT, PLUM), (-1.6, .12, HULL, (.55, .54, .58)), (11, .12, HULL, (.46, .46, .52)), (24, .12, PAINT, PLUM), (25.2, .12, HULL, (.34, .34, .40)), (C, .12, HULL, OFF)]
Q_ = [(-HX, YA), (HX, YA), (HX, YB), (-HX, YB)]
def holed(s, at, us, zs, holes, n, mat, c, coll):
    """wall in a grid of u and z without the cells that lie in a hole (u0, u1, z0, z1)"""
    for u0, u1 in zip(us, us[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if any(a < (u0+u1)/2 < b and p < (z0+z1)/2 < q for a, b, p, q in holes): continue
            fc(s, [at(u0, z0), at(u1, z0), at(u1, z1), at(u0, z1)], n, mat, c() if callable(c) else c); coll and fc(col, [at(u0, z0), at(u1, z0), at(u1, z1), at(u0, z1)], n, HULL, OFF)
for (ax, ay), (bx, by) in zip(Q_, Q_[1:]+Q_[:1]):
    a, b = V((ax, ay, 0)), V((bx, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = 13 if abs(t.x) > .5 else 12; at = lambda u, d, z: a+t*u+n*d+UP*z; end = abs(t.x) > .5; tube = [(L/2-TX, L/2+TX, TA, TB)] if end else []
    us = sorted({L*i/m for i in range(m+1)} | ({L/2-TX, L/2+TX} if end else set())); us = [u for u in us if not (end and 1e-6 < abs(abs(u-L/2)-TX) < 1.2)]
    for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
        k = max(1, round((z1-z0)/6)); zs = [lerp(z0, z1, j/k) for j in range(k+1)]; zs = sorted(set(zs) | {z for z in (TA, TB) if end and z0 < z < z1}); holed(sh, lambda u, z: at(u, d0, z), us, zs, tube, n, mat, lambda: shade(c, R.uniform(.93, 1.05)), False)
        if d0 > d1: fc(sh, [at(0, d0, z1), at(L, d0, z1), at(L, d1, z1), at(0, d1, z1)], UP, mat, c)
    for i in range(1, m):                                                                  # frames with a lamp strip
        u = L*i/m; o = at(u, 0, 0)
        if end and abs(u-L/2) < TX+.5: continue
        if not end and any(abs(o.x-r['p'][0]) < 1 and abs(o.y-r['p'][1]) < 3.4 for r in halls.REFUGES if r['hall'] == 'jump'): continue
        obox(sh, at(u, 0, F), t, n, UP, .3, .45, C-F, HULL, GREY); [obox(sh, at(u, .45, z), t, UP, n, .08, 1.8, .04, BAY, OFF) for z in (F+7, -11, 7., 19, 31)]; obox(col, at(u, 0, F), t, n, UP, .3, .45, C-F, HULL, OFF)
    holed(col, lambda u, z: at(u, .02, z), [0, L/2-TX, L/2+TX, L] if end else [0, L], [F, TA, TB, C] if end else [F, 0, 2.6, C], tube, n, HULL, OFF, False)
NX, NY = 17, 16
for i in range(NX):
    for j in range(NY):
        x0, x1 = lerp(-HX, HX, i/NX), lerp(-HX, HX, (i+1)/NX); y0, y1 = lerp(YA, YB, j/NY), lerp(YA, YB, (j+1)/NY); quad(sh, x0, y0, x1, y1, F, FLOOR, shade((.60, .60, .66), R.uniform(.88, 1.05))); fc(sh, [(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], -UP, HULL, shade(STEEL, R.uniform(.42, .6)))
for z, n in ((F, UP), (C, -UP)): fc(col, [(-HX, YA, z), (HX, YA, z), (HX, YB, z), (-HX, YB, z)], n, HULL, OFF)
for x in H['rails'][0]:                                                                   # rails under the ceiling: a segment of a coil hangs from a carriage between two of them and rides past the hoops. The beams that carry the roof lie above the ceiling
    y0, y1 = H['rails'][1:]; box(sh, (x, (y0+y1)/2, C-.425), (.6, y1-y0, .05), HULL, (.45, .60, .45)); box(sh, (x, (y0+y1)/2, C-.2), (.36, y1-y0, .4), HULL, (.40, .54, .40)); [box(sh, (x, y, C-.24), (.62, .12, .48), PAINT, RED if False else (.6, .05, .03)) for y in (y0, y1)]
for i in range(18):                                                                        # ribs of the ceiling, and the lamps between the rails
    y = YA+4*i+2
    if y > YB-.3: break
    box(sh, (0, y, C-.06), (2*HX-.2, .4, .12), HULL, GREY, 0)
    if i % 2:
        for x in (-31.5, -22.5, -13.5, -4.5, 4.5, 13.5, 22.5, 31.5):
            if not (abs(x+31.5) < 1 and y < YA+4): box(sh, (x, y+2, C-.2), (3.6, .9, .3), HULL, (.12, .12, .13), .05); box(sh, (x, y+2, C-.37), (3.3, .66, .05), WHITE)
YK = H['rails'][2]-5                                                                       # carriage, parked at the bow
for x in (0, 9):
    for k in (-1, 1): solid(sh, (x+k*.315, YK-1.5, C-.95), (x+k*.375, YK+1.5, C-.15), PAINT, YEL, 0, False); [cyl(sh, (x+k*.21, YK-1.33+.38*q, C-.25), (x+k*.305, YK-1.33+.38*q, C-.25), .149, None, 14, MECH, STEEL) for q in range(8)]
    solid(sh, (x-.315, YK-1.5, C-.95), (x+.315, YK+1.5, C-.52), PAINT, YEL, .02, False)
for k in (-.8, .8): solid(sh, (.355, YK+k-.2, C-1.55), (8.645, YK+k+.2, C-.55), PAINT, YEL, .02, False)
for x in (3.2, 5.8): solid(sh, (x-.35, YK-1.05, C-2.15), (x+.35, YK+1.05, C-1.55), HULL, GUN, .05, False); [cyl(sh, (x, YK+k*.6, C-2.15), (x, YK+k*.6, C-2.4), .05, None, 8, MECH, STEEL) for k in (-1, 1)]; box(sh, (x, YK, C-2.5), (.5, 1.6, .24), PAINT, DRED, .04)      # drawn up, so that the crane passes under it
for k in (-1, 1): text(sh, 'SEGMENT TAXI.  361 T, NO LUGGAGE', .34, (4.5, YK+k*1.012, C-1.05), (-k, 0, 0), UP, PAINT, BLK, 3)

# the corridor's box, seen from outside: windows and doors where the corridor has them
for e in (-1, 1):
    hs = [(y-H['win_w']/2, y+H['win_w']/2, *H['win_z']) for y in H['win']]; ds = [(y-.95, y+.95, .0, 2.6) for y in H['ways']]
    us = sorted({YA, YB, *[q for h in hs+ds for q in h[:2]]}); holed(sh, lambda u, z: V((e*TX, u, z)), us, [TA, 0, .85, 2.25, 2.6, 3.4, TB], hs, (e, 0, 0), HULL, lambda: shade((.62, .60, .66), R.uniform(.92, 1.06)), False)
    fc(col, [(e*TX, YA, TA), (e*TX, YB, TA), (e*TX, YB, TB), (e*TX, YA, TB)], (e, 0, 0), HULL, OFF)
    for u0, u1 in zip(us, us[1:]):
        if u1-u0 > 2: box(sh, (e*(TX+.03), (u0+u1)/2, 3.75), (.06, u1-u0-.3, .5), PAINT, YEL)
    for y in (-251., -239.5, -230.5, -221.5, -212.5, -201.): box(sh, (e*(TX+.09), y, (TA+TB)/2), (.18, .5, TB-TA), HULL, PLUM); box(sh, (e*(TX+.2), y, 1.5), (.05, .16, 2.4), ARC)
    for y, w in ((-235, 'PLEASE KEEP WALKING'), (-217, 'NOTHING TO SEE IN HERE')): text(sh, w, .34, (e*(TX+.02), y, -.55), (0, e, 0), UP, PAINT, NAVY, 3)
for z, n in ((TA, -UP), (TB, UP)):
    for j in range(12): y0, y1 = lerp(YA, YB, j/12), lerp(YA, YB, (j+1)/12); fc(sh, [(-TX, y0, z), (TX, y0, z), (TX, y1, z), (-TX, y1, z)], n, HULL, shade((.42, .42, .48), R.uniform(.9, 1.1)))
    fc(col, [(-TX, YA, z), (TX, YA, z), (TX, YB, z), (-TX, YB, z)], n, HULL, OFF)
for e in (-1, 1): pipe(sh, [(e*1.6, -251, TB+.35), (e*1.6, YB+.1, TB+.35)], .22, (COPPER, LILAC)[e > 0]); pipe(sh, [(e*1.9, YA+.1, TA-.3), (e*1.9, YB-.1, TA-.3)], .18, GREY)

for y in H['legs']:                                                                        # legs that carry the corridor's box
    for e in (-1, 1): solid(sh, (e*2.7, y-.45, F), (e*1.8, y+.45, TA-.9), HULL, PLUM, .04); solid(sh, (e*3.3, y-1.1, F), (e*1.2, y+1.1, F+.25), MECH, GUN); box(sh, (e*2.25, y, F+1.2), (.96, .96, 1.2), PAINT, YEL)
    for z in (F+10, F+22): beam(sh, (-1.8, y, z), (1.8, y, z), .25, .25, PLUM); beam(sh, (-1.8, y, z-6), (1.8, y, z-.2), .14, .14, PLUM); beam(sh, (1.8, y, z-6), (-1.8, y, z-.2), .14, .14, PLUM)
    solid(sh, (-2.7, y-.6, TA-.9), (2.7, y+.6, TA), HULL, PLUM)
for y in H['gates']:                                                                       # pressure doors across the corridor: a bulkhead with slots for the leaves of build_gates.py
    g = 1 if y < DY else -1; HC = 3.
    for e in (-1, 1):
        for k in (-1, 1): solid(sh, (e*1., y+k*.07, 0), (e*2.12, y+k*.17, 2.46), HULL, YEL, 0, False)
        box(sh, (e*2.06, y, 1.23), (.1, .14, 2.46), HULL, GUN); box(col, (e*1.56, y, 1.23), (1.12, .34, 2.46), HULL, OFF); [text(sh, t, .12, (e*1.56, y+k*.175, z), (-k, 0, 0), UP, PAINT, c, 2) for k in (-1, 1) for t, z, c in (('RED LIGHT:', 1.75, DRED), ('WE ARE JUMPING', 1.55, BLK), ('WAIT 40 MINUTES', 1.35, BLK), ('OR MINUS 40', 1.15, BLK))]
    solid(sh, (-2.12, y-.17, 2.46), (2.12, y+.17, HC), HULL, YEL); [box(sh, (0, y+k*.19, 2.62), (1.5, .04, .16), RED if False else GREEN) for k in (-1, 1)]

# ================================================================== THE RING
def tor(s, a0, a1, R_, rf, na, nb, mat, c, b0=0., b1=2*pi, smooth=True):
    """part of a round coil; rf: its radius, or a function of the angles a and b; b runs round the coil from the outside towards the bow"""
    rf = rf if callable(rf) else (lambda a, b, r=rf: r); G = [[None]*(nb+1) for _ in range(na+1)]
    for i in range(na+1):
        for j in range(nb+1): a, b = lerp(a0, a1, i/na), lerp(b0, b1, j/nb); r = rf(a, b); G[i][j] = P(a, R_+r*math.cos(b), r*math.sin(b))
    v = [q for g in G for q in g]; w = nb+1; f = []
    for i in range(na):
        for j in range(nb): q = [i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j]; f.append(q)
    a, b = lerp(a0, a1, .5/na), lerp(b0, b1, .5/nb); out = V((math.cos(a)*math.cos(b), math.sin(b), math.sin(a)*math.cos(b))); p = [v[k] for k in f[0]]; f = f if (p[1]-p[0]).cross(p[2]-p[0]).dot(out) > 0 else [q[::-1] for q in f]; s.shared(v, f, mat, c, smooth)
NS = 24; ST = 2*pi/NS; GAP = .55/RR; DONUT = 0
for i in range(NS):
    a0, a1 = ST*(i-.5)+GAP, ST*(i+.5)-GAP; am = ST*i
    if i == DONUT:                                                                         # somebody had pink paint
        tor(mc, a0, a1, RR, RC+.05, 14, 24, PAINT, DOUGH)
        edge = lambda a: 1.15+.22*math.sin(a*70)+.12*math.sin(a*133+1); na = 48
        for i_ in range(na):
            u0, u1 = lerp(a0+.004, a1-.004, i_/na), lerp(a0+.004, a1-.004, (i_+1)/na)
            for j in range(12):
                q = [(u0, lerp(-edge(u0), edge(u0), j/12)), (u1, lerp(-edge(u1), edge(u1), j/12)), (u1, lerp(-edge(u1), edge(u1), (j+1)/12)), (u0, lerp(-edge(u0), edge(u0), (j+1)/12))]; rr = lambda b, u: RC+.05+.10*min(1, 6*(1-abs(b)/edge(u))+.05); f = [P(u, RR+rr(b, u)*math.cos(b), rr(b, u)*math.sin(b)) for u, b in q]; fc(mc, f, (math.cos(u0), 0, math.sin(u0)) if abs(q[0][1]) < 1.2 else V((0, q[0][1], 0)), PAINT, PINK)
        k = random.Random(5)
        for _ in range(230):
            u, b = k.uniform(a0+.012, a1-.012), k.uniform(-1.05, 1.05); o = P(u, RR+(RC+.17)*math.cos(b), (RC+.17)*math.sin(b)); t1 = V((-math.sin(u), 0, math.cos(u))); t2 = V((-math.cos(u)*math.sin(b), math.cos(b), -math.sin(u)*math.sin(b))); g = k.uniform(0, pi); d = (t1*math.cos(g)+t2*math.sin(g))*.16; cyl(mc, o-d, o+d, .045, None, 5, PAINT, k.choice((YEL, WHT, SKYB, GREEN if False else (.15, .55, .25), ORANGE, DRED)), True)
    else:
        kc = (.30, .22, .40) if i % 2 else (.36, .28, .46); tor(mc, a0, a1, RR, RC-.12, 6, 20, HULL, kc)
        for q in range(9): u = lerp(a0, a1, (q+.5)/9); w = .011 if q != 4 else .02; tor(mc, u-w, u+w, RR, RC-.02 if q != 4 else RC+.06, 1, 20, MECH if q != 4 else HULL, (COPPER, shade(COPPER, .75))[q % 2] if q != 4 else PLUM, smooth=False)
        for b in (.7, 2.44, 3.84, 5.58): o0, o1 = P(a0, RR+(RC+.08)*math.cos(b), (RC+.08)*math.sin(b)), P(a1, RR+(RC+.08)*math.cos(b), (RC+.08)*math.sin(b)); cyl(mc, o0, o1, .1, None, 6, MECH, STEEL, False)
    e0 = P(am+ST/2, RR); u = V((math.cos(am+ST/2), 0, math.sin(am+ST/2))); w = V((-u.z, 0, u.x))      # clamp between two segments
    for b in range(8):
        B0, B1 = 2*pi*(b-.5)/8, 2*pi*(b+.5)/8; rm = RC+.42; o = u*math.cos(2*pi*b/8)+YV*math.sin(2*pi*b/8); g = o.cross(w).normalized(); obox(mc, e0+o*(rm-.36), g, w, o, rm*math.tan(pi/8), .62, .5, HULL, shade((.40, .40, .46), .9+.03*(b % 3))); [cyl(mc, e0+o*(rm+.10)+w*q*.4, e0+o*(rm+.24)+w*q*.4, .1, None, 6, MECH, STEEL) for q in (-1, 1)]
    for e in (-1, 1): obox(mc, e0+YV*e*(RC+.57)-u*.0, u, w, YV*e, .8, .12, .05, ARC, OFF); obox(mc, e0+YV*e*(RC+.55)+u*1.35, w*e*-1, u, YV*e, .55, .4, .05, PAINT, YEL); text(mc, f'{i+1:02d}', .5, e0+YV*e*(RC+.62)+u*1.35, w*e, u, PAINT, BLK, 2)
for i in range(48): a, b = 2*pi*i/48, 2*pi*(i+1)/48; obox(col, P((a+b)/2, RR, -2.4), V((math.cos((a+b)/2), 0, math.sin((a+b)/2))), V((-math.sin((a+b)/2), 0, math.cos((a+b)/2))), YV, 2.4, RR*pi/48*1.1, 4.8)

# the second coil, round the first and against its field: solids in cad/equipment/jump_ring.py. It stands on the saddles, and 24 links hold the ring inside it
BLUE = ((.13, .25, .40), (.17, .31, .48)); CANDY = 0; g2 = .55/R2
def frame(a, x, y, r): u = V((math.cos(a), 0, math.sin(a))); return V((0, DY+y, DZ))+u*r+V((-u.z, 0, u.x))*x      # x along the ring, y along the ship, r from the axis
def slab(a, pts, y0, y1, c, mat=HULL):
    """plate with the outline pts (x, r), from y0 to y1, at the angle a"""
    m = [sum(p[k] for p in pts)/len(pts) for k in (0, 1)]; o = frame(a, *(m[0], 0, m[1]))-frame(a, 0, 0, 0)
    ar = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])); pts = pts if ar > 0 else pts[::-1]
    for y, n in ((y0, -1), (y1, 1)): fc(mc, [frame(a, x, y, r) for x, r in pts], (0, n, 0), mat, c)
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]+pts[:1]): n = frame(a, r1-r0, 0, x0-x1)-frame(a, 0, 0, 0); fc(mc, [frame(a, x0, y0, r0), frame(a, x1, y0, r1), frame(a, x1, y1, r1), frame(a, x0, y1, r0)], n, mat, c)
for i in range(NS):
    a0, a1 = ST*(i-.5)+g2, ST*(i+.5)-g2; am = ST*i
    if i == CANDY:                                                                         # the pink paint ran out, the red and white did not
        G = lambda p, q: (lambda a, b: P(a, R2+(C2+.06)*math.cos(b), (C2+.06)*math.sin(b)))(lerp(a0, a1, p/36), 2*pi*q/24)
        for p in range(36):
            for q in range(24): b = 2*pi*(q+.5)/24; fc(mc, [G(p, q), G(p+1, q), G(p+1, q+1), G(p, q+1)], V((math.cos(am)*math.cos(b), math.sin(b), math.sin(am)*math.cos(b))), PAINT, DRED if (p+q) % 12 < 5 else WHT)
    else:
        tor(mc, a0, a1, R2, C2, 6, 18, HULL, BLUE[i % 2])
        for q in range(11): u = lerp(a0, a1, (q+.5)/11); w = .0045; tor(mc, u-w, u+w, R2, C2+.062, 1, 18, MECH, (COPPER, shade(COPPER, .75))[q % 2], smooth=False)
    e0 = P(am+ST/2, R2); u = V((math.cos(am+ST/2), 0, math.sin(am+ST/2))); w = V((-u.z, 0, u.x))
    for b in range(8): o = u*math.cos(2*pi*b/8)+YV*math.sin(2*pi*b/8); obox(mc, e0+o*(A2-.42), o.cross(w).normalized(), w, o, A2*math.tan(pi/8), .62, .42, HULL, shade((.36, .38, .44), .9+.03*(b % 3))); [cyl(mc, e0+o*(A2-.01)+w*q*.4, e0+o*(A2+.10)+w*q*.4, .1, None, 6, MECH, STEEL) for q in (-1, 1) if b != 4]
    for e in (-1, 1): obox(mc, e0+YV*e*(A2+.01), u, w, YV*e, .55, .12, .05, ARC, OFF); obox(mc, e0+YV*e*(C2-.35)+u*1.25, w*e*-1, u, YV*e, .55, .34, .95, PAINT, YEL); text(mc, f'{i+25}', .44, e0+YV*e*(C2+.612)+u*1.25, w*e, u, PAINT, BLK, 2)
    a = am+ST/2; LR = (RR+AP+R2-A2)/2; LL, LW = 1., 1.6; b = LW/9; lug = [(-.60, LR-1.05), (-.10, LR-1.05), (-.77, LR-.17), (-.80, LR+.19), (-1.21, LR+.19), (-1.23, LR-.17)]      # link: a strut along the ring between two pins, lugs on both clamps
    for k in (1, 3, 5, 7): y = -LW/2+k*b; slab(a, lug, y+.004, y+b-.004, GUN); slab(a, [(-x, 2*LR-r) for x, r in lug], y+.004, y+b-.004, GUN)
    for k in (0, 2, 4, 6, 8):
        y = -LW/2+k*b
        for e in (-1, 1): slab(a, [(e*LL+.18*math.cos(q*pi/6), LR+.18*math.sin(q*pi/6)) for q in range(12)], y+.004, y+b-.004, DRED); slab(a, [(e*.72, LR-.10), (e*.86, LR-.10), (e*.86, LR+.10), (e*.72, LR+.10)], y+.004, y+b-.004, DRED)
    slab(a, [(-.70, LR-.115), (.70, LR-.115), (.70, LR+.115), (-.70, LR+.115)], -LW/2, LW/2, DRED, PAINT)
    for e in (-1, 1): cyl(mc, frame(a, e*LL, -LW/2-.03, LR), frame(a, e*LL, LW/2+.03, LR), .10, None, 14, MECH, (.80, .82, .84))
for i in range(72): a = 2*pi*(i+.5)/72; u = V((math.cos(a), 0, math.sin(a))); obox(col, P(a, R2, -A2), u, V((-u.z, 0, u.x)), YV, A2, R2*pi/72*1.08, 2*A2)

# saddles and arms to the side walls, under the outer coil. It grows by 0.10 m when it is charged, so it lies in level shoes on slide plates and jacks
ARM, GROW, HW, SY, JH, ROWS = 12., 500/165e3*R2, .95, 2.3, 1., (-1.7, 0, 1.7); QS = (1.5*ST, 2.5*ST); XC_ = [(R2+A2)*math.sin(q) for q in QS]; ZS_ = [DZ-(R2+A2+.02)*math.cos(q)-.62*math.sin(q)-.35 for q in QS]; ZB_ = [z-.06-JH for z in ZS_]; SO = [GROW*math.sin(q)/2 for q in QS]; XS = SX = (XC_[0]+SO[0]+XC_[1]+SO[1])/2; assert abs(SX-H['saddle']) < .01, SX
for e in (-1, 1):
    fx = e*SX; solid(mc, (fx-7, DY-4.2, F), (fx+7, DY+4.2, F+1.), HULL, (.24, .24, .28), .1)
    for yy in ROWS:                                                                        # three boxes with a step, one height for each clamp
        for x0, x1, z in ((SX-5.6, XS, ZB_[0]), (XS, SX+5.6, ZB_[1])): solid(mc, (e*x0, DY+yy-.8, F+1.), (e*x1, DY+yy+.8, z), HULL, (.34, .34, .40), .04)
    for q, xc, zt, zb, so in zip(QS, XC_, ZS_, ZB_, SO):
        for yy in ROWS:
            solid(mc, (e*(xc+so-HW), DY+yy-.8, zb), (e*(xc+so+HW), DY+yy+.8, zb+.1), MECH, GUN, 0, False)
            for a in (-.42, .42): cyl(mc, (e*(xc+so+a), DY+yy, zb+.1), (e*(xc+so+a), DY+yy, zt-.18), .375, None, 20, PAINT, (.12, .32, .50)); cyl(mc, (e*(xc+so+a), DY+yy, zt-.18), (e*(xc+so+a), DY+yy, zt-.06), .285, None, 18, MECH, (.80, .82, .84))
        solid(mc, (e*(xc-HW), DY-SY, zt-.06), (e*(xc+HW), DY+SY, zt), PAINT, OFF, 0, False)    # slide plate, and the shoe with its trough for the clamp
        ap = A2+.02; fl = ap*math.tan(pi/8); top = lambda x, d: DZ+(x*math.sin(q)-(R2+d))/math.cos(q); tr = [(-SY, fl), (-ap, fl), (-fl, ap), (fl, ap), (ap, fl), (SY, fl)]; xa, xb = xc-HW, xc+HW; at = lambda x, y, z: (e*x, DY+y, z)
        for (y0, d0), (y1, d1) in zip(tr, tr[1:]):
            fc(mc, [at(xa, y0, top(xa, d0)), at(xb, y0, top(xb, d0)), at(xb, y1, top(xb, d1)), at(xa, y1, top(xa, d1))], (-e*math.sin(q), 0, 1), HULL, PLUM)
            for x, n in ((xa, -e), (xb, e)): fc(mc, [at(x, y0, zt), at(x, y1, zt), at(x, y1, top(x, d1)), at(x, y0, top(x, d0))], (n, 0, 0), HULL, PLUM)
        for g in (-1, 1): fc(mc, [at(xa, g*SY, zt), at(xb, g*SY, zt), at(xb, g*SY, top(xb, fl)), at(xa, g*SY, top(xa, fl))], (0, g, 0), HULL, PLUM)
        xr, zr = (R2+.55)*math.sin(q), DZ-(R2+.55)*math.cos(q)                               # stops beside the shoes, and ties that keep the coil down when nothing weighs anything
        for g in (-1, 1):
            y0, y1 = sorted((DY+g*2.32, DY+g*2.68)); solid(mc, (e*(xr+.25), y0, zb-1.), (e*(xc+.9), y1, zt+.35), PAINT, ORANGE, .02, False)
            cyl(mc, (e*xr, DY+g*2.76, F+1.), (e*xr, DY+g*2.76, F+1.9), .2, None, 18, PAINT, (.12, .32, .50)); cyl(mc, (e*xr, DY+g*2.76, F+1.9), (e*xr, DY+g*2.76, zr-.12), .045, None, 10, MECH, (.80, .82, .84)); cyl(mc, (e*(xr-.045), DY+g*2.76, zr), (e*(xr+.045), DY+g*2.76, zr), .11, None, 14, PAINT, DRED); cyl(mc, (e*(xr-.15), DY+g*2.76, zr), (e*(xr+.15), DY+g*2.76, zr), .05, None, 10, MECH, STEEL)
            for k in (-1, 1): box(mc, (e*(xr+k*.09), DY+g*2.36, zr), (.08, 1.12, .4), HULL, GUN)
    for g in (-1, 1): solid(mc, (fx+e*3.1-2.3, DY+min(g*2.5, g*3.02), F+4.4), (fx+e*3.1+2.3, DY+max(g*2.5, g*3.02), F+4.6), HULL, GUN, 0, False); sign(mc, (fx+e*3.1, DY+g*3.02, F+4.5), (0, g, 0), 4.8, 1.7, [('LEFT KNEE' if e < 0 else 'RIGHT KNEE', .62, .36), ('DO NOT ASK IT TO JUMP' if e < 0 else 'THE ONE THAT CLICKS', .27, -.17, YEL), ('12 JACKS.  ALL CALLED JACK', .21, -.56)], PLUM)
    for q in (-1, 1):                                                                      # arms: a shoe on the clamp, a sleeve with a jack in it, a box to the wall
        z = DZ+q*ARM; rs = R2+A2+.02; xa = math.sqrt(rs**2-(ARM+.35)**2)+.5; a0, a1 = math.asin((ARM-.55)/(R2+A2)), 1.5*ST+.62/R2; w = [(rs*math.cos(a), DZ+q*rs*math.sin(a)) for a in (a0, a1)]; pg = [w[0], (xa, w[0][1]), (xa, w[1][1]), w[1]]; cn = V((sum(p[0] for p in pg)/4, 0, sum(p[1] for p in pg)/4))
        for g in (-1, 1): fc(mc, [(e*x, DY+g, z_) for x, z_ in pg], (0, g, 0), HULL, PLUM)
        for (x0, z0), (x1, z1) in zip(pg, pg[1:]+pg[:1]): n = V((z1-z0, 0, x0-x1)); n = n if n.dot(V(((x0+x1)/2, 0, (z0+z1)/2))-cn) > 0 else -n; fc(mc, [(e*x0, DY-1, z0), (e*x1, DY-1, z1), (e*x1, DY+1, z1), (e*x0, DY+1, z0)], (e*n.x, 0, n.z), HULL, PLUM)
        solid(mc, (e*xa, DY-.57, z-.52), (e*(xa+1.4), DY+.57, z+.52), HULL, (.55, .35, .60), .03, False); solid(mc, (e*(xa+1.36), DY-.62, z-.57), (e*(xa+1.5), DY+.62, z+.57), PAINT, YEL, 0, False); solid(mc, (e*(xa+1.4), DY-.5, z-.35), (e*(HX-.7), DY+.5, z+.35), HULL, (.34, .34, .40), 0, False)
        box(mc, (e*(HX-.35), DY, z), (.7, 4.6, 3.4), HULL, PLUM, .1); [cyl(mc, (e*(HX-.72), DY+k*1.8, z+g*1.2), (e*(HX-.9), DY+k*1.8, z+g*1.2), .16, None, 6, MECH, STEEL) for k in (-1, 1) for g in (-1, 1)]

# the cage that holds the hoops in magnets, fore and aft
HO = H['hoops']
for d in (-1, 1):
    way = [(3.10, RR-1.5)]+[(y+g, r+1.75) for y, r in HO for g in ((-1.5, 0) if y == HO[-1][0] else (-1.5, 1.5))]      # level for 1.5 m on both sides of a hoop, to clear it as it turns
    for k in range(8):
        a = pi*(k+.5)/4
        u = V((math.cos(a), 0, math.sin(a))); w = V((-u.z, 0, u.x)); obox(mc, P(a, RR-1.9, d*3.05), YV, w, u, .25, .25, 2.5, MECH, STEEL)      # a post along the radius in a sleeve on the clamp: ring and cage grow apart
        obox(mc, P(a, RR-.9, d*3.05), YV, w, u, .316, .316, 1.3, HULL, ORANGE); obox(mc, P(a, RR-.9, d*2.56), YV, w, u, .24, .316, 1.3, HULL, ORANGE); obox(mc, P(a, RR-.96, d*3.05), YV, w, u, .34, .34, .06, PAINT, YEL)
        for (d0, r0), (d1, r1) in zip(way, way[1:]): beam(mc, P(a, r0, d*d0), P(a, r1, d*d1), .32, .32, (.40, .40, .48))
        for y, r in HO: u = V((math.cos(a), 0, math.sin(a))); obox(mc, P(a, r+1.1, d*y), YV, V((-u.z, 0, u.x)), u, 1.25, 1.1, .5, HULL, PLUM); obox(mc, P(a, r+1.09, d*y), YV, V((-u.z, 0, u.x)), -u, 1.0, .8, .06, ARC, OFF)
    for y, r in HO:                                                                        # thin fixed rings that tie the eight arms together
        for i in range(48): a, b = 2*pi*i/48, 2*pi*(i+1)/48; beam(mc, P(a, r+1.75, d*y), P(b, r+1.75, d*y), .16, .16, (.30, .30, .36))
NAMES = ('ROUND', 'AND', 'ROUND')
for j, (y, r) in enumerate(HO):                                                            # turning hoops
    s = proto(f'Hoop{j}'); N = 48; q = lambda a, r_, d_: V((r_*math.cos(a), d_, r_*math.sin(a)))
    for i in range(N):
        a, b = 2*pi*i/N, 2*pi*(i+1)/N; m = (a+b)/2; u = V((math.cos(m), 0, math.sin(m))); c = ((.70, .70, .76), LILAC)[i % 6 == 0]
        fc(s, [q(a, r+.8, -1), q(b, r+.8, -1), q(b, r+.8, 1), q(a, r+.8, 1)], u, HULL, c); fc(s, [q(a, r-.1, -1), q(b, r-.1, -1), q(b, r-.1, 1), q(a, r-.1, 1)], -u, HULL, shade(c, .7)); fc(s, [q(a, r-.11, -.22), q(b, r-.11, -.22), q(b, r-.11, .22), q(a, r-.11, .22)], -u, ARC, OFF)
        for e in (-1, 1): fc(s, [q(a, r-.1, e), q(b, r-.1, e), q(b, r+.8, e), q(a, r+.8, e)], (0, e, 0), HULL, c)
        if i % 2 == 0: t = V((-u.z, 0, u.x)); obox(s, u*(r-.1), YV, (t+YV*.0).normalized(), -u, .75, .10, .75-.12*j, HULL, COPPER)      # vanes inside
        if i % 12 == 3:
            for e in (-1, 1): text(s, NAMES[j], .62, u*(r+.33)+YV*e*1.012, V((u.z, 0, -u.x))*(-e), u, PAINT, DRED if j != 1 else NAVY, 2)
    for d in (-1, 1): ITEMS.append((f'Spin_Z_{(4, -7, 11)[j]*d}_Hoop{j}{"FA"[d < 0]}', s, M.Translation((0, DY+d*y, DZ))))
s = proto('Swirl')                                                                         # light that turns inside the ring
for k in range(5):
    for w0, lay in ((1.3, -.25), (.6, .25)):
        for i in range(26):
            def e(i, g): v = i/26; r = lerp(24.6, 6.6, v**.85); a = 2*pi*k/5+2.6*v+g*w0*(1-.75*v)/r*2.; return V((r*math.cos(a), lay, r*math.sin(a)))
            two(s, [e(i, -1), e(i+1, -1), e(i+1, 1), e(i, 1)], SWIRL, OFF)
ITEMS.append(('Spin_Z_-3_Swirl', s, M.Translation((0, DY, DZ))))
for i in range(40):                                                                        # the eye round the corridor
    a, b = 2*pi*i/40, 2*pi*(i+1)/40; beam(mc, P(a, 6.2), P(b, 6.2), .3, .22, (.70, .70, .76)); beam(mc, P(a, 5.96), P(b, 5.96), .12, .06, OFF, ARC)
for k in range(4): a = pi*(k+.5)/2; beam(mc, P(a, 6.4), P(a, RR-RC-.2), .12, .12, (.30, .30, .36))

# ================================================================== DECK 23: GALLERIES
def deck(x0, y0, x1, y1, z=0., t=.3): solid(wk, (x0, y0, z-t), (x1, y1, z), HULL, GREY); [quad(wk, lerp(x0, x1, i/n), lerp(y0, y1, j/m), lerp(x0, x1, (i+1)/n), lerp(y0, y1, (j+1)/m), z+.006, FLOOR, shade(STEEL, 1.1)) for n, m in ((max(1, round((x1-x0)/4)), max(1, round((y1-y0)/4))),) for i in range(n) for j in range(m)]
for e in (-1, 1):
    X = lambda a, b: sorted((e*a, e*b)); x0, x1 = X(TX, HX-.05); deck(x0, YA+.05, x1, BA); deck(x0, BF, x1, YB-.05); a, b = X(WI, HX-.05); O0, O1, OX = H['cut']; deck(a, BA, b, O0); deck(a, O1, b, BF); a, b = X(OX, HX-.05); deck(a, O0, b, O1)
    rail(wk, (e*(OX+.05), O0-.05, 0), (e*(OX+.05), O1+.05, 0)); [rail(wk, (e*(WI+.05), y, 0), (e*(OX+.05), y, 0)) for y in (O0-.05, O1+.05)]
    rail(wk, (e*TX, BA-.05, 0), (e*(WI+.05), BA-.05, 0)) if e < 0 else (rail(wk, (TX, BA-.05, 0), (WI+.05, BA-.05, 0)))
    rail(wk, (e*TX, BF+.05, 0), (e*(WI+.05), BF+.05, 0))
    ya, yb = (SA, SB) if e > 0 else (2*DY-SB, 2*DY-SA); yt = SB if e > 0 else 2*DY-SB; g = 1 if e > 0 else -1      # top landing beyond yt
    a, b = X(L0-.1, WI); deck(a, min(yt, yt+g*1.6), b, max(yt, yt+g*1.6)); l0, l1 = sorted((yt, yt+g*1.6)); 
    for p, q in ((BA-.05, l0), (l1, BF+.05)): [rail(wk, (e*(WI+.05), u, 0), (e*(WI+.05), v, 0)) for u, v in (((p, O0-.05), (O1+.05, q)) if p < O0 < q else ((p, q),))]
    rail(wk, (e*(L0-.05), l0, 0), (e*(L0-.05), l1, 0)); yo = yt+g*1.55; rail(wk, (e*(L0-.05), yo, 0), (e*(WI+.05), yo, 0)); rail(wk, (e*(M0-.1), yt+g*.05, 0), (e*(WI+.05), yt+g*.05, 0))
    JK = ('DECK 31', 'EIGHT TO GO'), ('DECK 30', 'OR JUMP.  NO'), ('DECK 29', 'WHO PUT THIS HERE'), ('DECK 28', 'BREATHE'), ('DECK 27', 'HALF WAY, AGAIN'), ('DECK 26', 'STILL NOT TEA'), ('DECK 25', 'KNEE CHECK'), ('DECK 24', 'ONE MORE')
    Y = lambda y: y if e > 0 else 2*DY-y
    for i in range(9):
        z0, z1 = F+4.*i, F+4.*(i+1); up = i % 2 == 0; lx = X(*((L0, L1) if up else (M0, M1))); flight(wk, *lx, *((Y(SA), Y(SB)) if up else (Y(SB), Y(SA))), z0, z1)
        if i == 8: continue
        y0, y1 = sorted((Y(SB), Y(SB+1.6)) if up else (Y(SA-1.6), Y(SA))); a, b = X(L0-.1, M1+.1); deck(a, y0, b, y1, z1, .2); yo = Y(SB+1.6) if up else Y(SA-1.6); yo += .05 if yo < (y0+y1)/2 else -.05
        rail(wk, (a, yo, z1), (b, yo, z1)); [rail(wk, (q, y0, z1), (q, y1, z1)) for q in (a+.05, b-.05)]; n = V((0, 1 if yo > (y0+y1)/2 else -1, 0)); sign(wk, (e*(M1-.8), yo-n.y*.06, z1+1.75), -n, 1.5, .6, [(JK[i][0], .24, .1), (JK[i][1], .1, -.17, YEL)], PLUM)
    for y in (Y(SA-1.75), Y(SB+1.75)):
        for x in (L0-.25, M1+.25): solid(wk, (e*x-.14, y-.14, F), (e*x+.14, y+.14, -.31), HULL, PLUM)
    for y in (-248, -240, -232, -220, -216, -208): cyl(wk, (e*(WI+.4), y, -.3), (e*(HX-.1), y, -5), .16, None, 6, PAINT, PLUM, False)
    for x in (10, 18, 26, 33): [cyl(wk, (e*x, y0, -.3), (e*x, y1, -7), .16, None, 6, PAINT, PLUM, False) for y0, y1 in ((BA-.6, YA+.1), (BF+.6, YB-.1))]
sign(wk, (-17.54, YA+.14, 2.6), YV, 5.3, 2.4, [('JUMP DRIVE', .72, .55), ('GETS YOU THERE BEFORE YOU LEFT', .235, -.2, YEL), ('PLEASE LEAVE ANYWAY', .24, -.72)], PLUM); sign(wk, (17.54, YB-.14, 2.6), -YV, 5.3, 2.4, [('MIND THE GAP', .62, .55), ('IT IS 40 LIGHT YEARS WIDE', .28, -.2, YEL), ('SO WATCH YOUR STEP', .24, -.72)], NAVY)
sign(wk, (HX-.14, -238.6, 2.2), -XV, 3.6, 1.9, [('DOUGHNUT', .5, .5, PINK), ('SEGMENT 1 IS NOT A SNACK', .22, .05), ('TEETH FOUND SO FAR: 3', .2, -.3, YEL), ('SEE DEREK', .16, -.6)], NAVY); sign(wk, (HX-.14, -230.6, 2.2), -XV, 3.6, 1.9, [('SECOND HELPING', .34, .58, PINK), ('THE FIRST RING PULLED AT THE WHOLE SHIP', .125, .2), ('THE SECOND PULLS THE OTHER WAY', .14, -.06), ('NOW THE SPOONS STAY IN THE DRAWER', .14, -.32, YEL), ('BREATHE IN TO PASS', .16, -.64)], NAVY)
sign(wk, (-HX+.14, -214.6, 2.2), XV, 3.6, 1.9, [('DAYS SINCE LAST JUMP', .26, .6), ('- 3', .8, 0., YEL), ('WE KNOW', .2, -.65)], DRED)
sign(wk, (-HX+.14, -224., 2.2), XV, 3.6, 1.9, [('BEFORE EVERY JUMP', .28, .62, YEL), ('1  SIT DOWN', .2, .26), ('2  HOLD YOUR TEA', .2, 0.), ('3  HOLD SOMEBODY ELSES TEA', .18, -.26), ('4  DO NOT THINK ABOUT BEANS', .18, -.52)], NAVY)
def tele(s, c, w): cyl(s, (0, 0, 0), (0, 0, .05), .28, None, 18, MECH, GUN); cyl(s, (0, 0, .05), (0, 0, 1.15), .05, None, 10, PAINT, PLUM); box(s, (0, 0, 1.3), (.34, .5, .26), PAINT, PLUM, .05); [cyl(s, (e*.09, .25, 1.32), (e*.09, .36, 1.32), .06, None, 14, GLASS, OFF) or cyl(s, (e*.09, -.25, 1.32), (e*.09, -.32, 1.32), .035, None, 12, PAINT, BLK) for e in (-1, 1)]; cyl(c, (0, 0, 0), (0, 0, 1.4), .3, None, 6); text(s, w, .055, (0, -.256, 1.21), (1, 0, 0), UP, PAINT, WHT, 2)
put(14, BA-.7, 0, 0, lambda s, c: tele(s, c, 'NEXT TUESDAY')); put(-14, BF+.7, 0, pi, lambda s, c: tele(s, c, 'LAST TUESDAY')); put(WI+.7, -230.2, 0, pi/2, lambda s, c: tele(s, c, 'SPRINKLES'))
def twins(s, c):                                                                           # one gnome went in
    box(s, (0, 0, .5), (1.6, .5, 1.), PAINT, WHT, .03); box(c, (0, 0, .5), (1.6, .5, 1.)); text(s, 'ONE WENT IN', .13, (0, -.255, .62), XV, UP, PAINT, NAVY, 2); text(s, 'TWO CAME OUT', .13, (0, -.255, .40), XV, UP, PAINT, DRED, 2)
for x in (-25.,): put(x, YA+.75, 0, pi, twins); [put(x+d, YA+.75, 1., pi, lambda s, c: stores.gnome(s, 0, 0, 0, 0)) for d in (-.4, .4)]
for i, x in enumerate((24.6, 25.8, 27.)): put(x, YA+.7, 0, pi+.1*(i-1), lambda s, c: (eva.suit(s, 0, 0, 0, 0, (LILAC, ORANGE, SKYB)[i], ('JO', 'JO', 'JO')[i]), box(c, (0, 0, .9), (.7, .5, 1.8))))
sign(wk, (25.8, YA+.14, 3.), YV, 4.2, .9, [('ALL THREE ARE JO', .3, .16), ('IT WAS A LONG TEST', .2, -.2, YEL)], NAVY)

# ================================================================== CONTROL CAB over the corridor
CZ = 4.95; CX, CA, CB, CT = 7., YA+.3, -254., CZ+3.6
solid(wk, (-CX, CA, CZ-.35), (CX, CB, CZ), HULL, GREY); quad(wk, -CX+.1, CA, CX-.1, CB-.1, CZ+.008, FLOOR, (.50, .44, .56)); solid(wk, (-CX, CA, CT), (CX, CB+.5, CT+.3), HULL, PLUM, .05); solid(wk, (-CX, CA, CZ), (CX, CA+.12, CT), HULL, CREAM)
for e in (-1, 1):
    solid(wk, (e*CX, CB-.3, F if False else 0), (e*(CX-.4), CB-.7, CZ-.35), HULL, PLUM); solid(wk, (e*CX, CA+1.6 if e > 0 else CA, CZ), (e*(CX-.12), CB, CZ+1.), HULL, CREAM); solid(wk, (e*CX, CA+1.6 if e > 0 else CA, CT-.4), (e*(CX-.12), CB, CT), HULL, CREAM)
    fc(col, [(e*CX, CA+1.6 if e > 0 else CA, CZ), (e*CX, CB, CZ), (e*CX, CB, CT), (e*CX, CA+1.6 if e > 0 else CA, CT)], (-e, 0, 0), HULL, OFF); two(wk, [(e*(CX-.06), CA+1.7, CZ+1), (e*(CX-.06), CB, CZ+1), (e*(CX-.06), CB, CT-.4), (e*(CX-.06), CA+1.7, CT-.4)], PANE, OFF)
    for y in (CB-.06, (CA+CB)/2+.8, CA+1.66): box(wk, (e*(CX-.06), y, CZ+1.8), (.14, .14, 3.6), PAINT, YEL)
solid(wk, (-CX, CB, CZ), (CX, CB-.12, CZ+.75), HULL, CREAM); two(wk, [(-CX, CB-.06, CZ+.75), (CX, CB-.06, CZ+.75), (CX, CB-.06, CT-.3), (-CX, CB-.06, CT-.3)], PANE, OFF); fc(col, [(-CX, CB-.12, CZ), (CX, CB-.12, CZ), (CX, CB-.12, CT), (-CX, CB-.12, CT)], (0, -1, 0), HULL, OFF); solid(wk, (-CX, CB, CT-.3), (CX, CB-.12, CT), HULL, CREAM)
for x in (-3.5, 0, 3.5): box(wk, (x, CB-.06, CZ+2.), (.1, .12, 2.7), PAINT, YEL)
solid(wk, (CX, CA, CT-1.3), (CX-.12, CA+1.6, CT), HULL, CREAM); box(wk, (0, CB+.1, CT+.12), (9, .14, .9), PAINT, NAVY); text(wk, 'JUMP CONTROL', .6, (0, CB+.18, CT+.12), -XV, UP, PAINT, YEL, 3); fc(wk, [(-CX, CB, CZ-.352), (CX, CB, CZ-.352), (CX, CA, CZ-.352), (-CX, CA, CZ-.352)], -UP, HULL, GREY)
SX0, SX1, S0, S1 = CX+.35, CX+1.75, -252.4, CA+1.75; flight(wk, SX0, SX1, S0, S1, 0., CZ); deck(CX, CA, SX1+.1, S1, CZ, .2); rail(wk, (SX1+.05, CA, CZ), (SX1+.05, S1, CZ)); rail(wk, (CX+.02, S1-.04, CZ), (SX0, S1-.04, CZ)); solid(wk, (SX1-.1, CA+.1, 0), (SX1+.1, CA+.3, CZ-.2), HULL, PLUM); solid(wk, (SX1-.1, S1-.3, 0), (SX1+.1, S1-.1, CZ-.2), HULL, PLUM)
def cab(s, c):                                                                             # desk along the front window, seen from behind
    box(s, (0, 0, .42), (10., .75, .85), HULL, CREAM, .04); box(c, (0, 0, .5), (10., .8, 1.)); box(s, (0, -.05, .88), (10.1, .95, .06), PAINT, GREY, .02)
    for i, n in enumerate(('nav', 'stars', 'core', 'power', 'alarms')): r = V((1, 0, 0)); display(s, n, (-4.+2*i, .22, 1.17), r, (UP+YV*.35).normalized(), 1.2, .55, 5, .03); i % 2 and keys(s, (-4.+2*i, -.28, .925), (1, 0, 0), YV, 1.1, .3, 10, 3, .3)
    box(s, (0, -.3, .97), (.62, .34, .12), PAINT, YEL, .01); [box(s, (-.26+.13*i, -.475, .97), (.05, .01, .12), PAINT, BLK) for i in range(5)]; cyl(s, (0, -.3, 1.03), (0, -.18, 1.42), .025, None, 10, MECH, STEEL); cabin.blob(s, (0, -.17, 1.46), (.07, .07, .07), PAINT, DRED, 1, 14); text(s, 'JUMP', .07, (.18, -.3, 1.034), XV, YV, PAINT, BLK, 2); text(s, 'NO', .07, (-.18, -.3, 1.034), XV, YV, PAINT, BLK, 2)
    [cabin.mug(s, x, -.2, .91, k) for x, k in ((-3.1, DRED), (-1.1, SKYB), (3.2, YEL))]; box(s, (-2.6, -.25, .935), (.3, .2, .03), PAINT, WHT); text(s, 'WHERE ARE WE', .03, (-2.6, -.25, .953), XV, YV, PAINT, NAVY, 2)
put(0, CB-.75, CZ, 0, cab, wk)
def seat(s, c): cyl(s, (0, 0, 0), (0, 0, .05), .32, None, 18, MECH, GUN); cyl(s, (0, 0, .05), (0, 0, .42), .05, None, 8, MECH, STEEL); box(s, (0, 0, .48), (.56, .56, .12), CLOTH, PLUM, .04); box(s, (0, -.28, .98), (.54, .12, .95), CLOTH, PLUM, .04); [box(s, (e*.15, -.21, .95), (.06, .02, .85), CLOTH, YEL) for e in (-1, 1)]; box(s, (0, .02, .56), (.58, .07, .03), CLOTH, YEL); box(s, (0, .06, .58), (.1, .08, .03), MECH, STEEL); box(c, (0, 0, .6), (.6, .6, 1.2))
for i, x in enumerate((-4, -2, 0, 2, 4)): put(x+.05*i, CB-1.75-.1*(i % 2), CZ, .25*(i % 3-1), seat)
sign(wk, (-3.4, CA+.13, CZ+2.2), YV, 6., 2., [('DEPARTURES', .34, .7, YEL), ('HERE      14.00     ON TIME', .22, .28), ('THERE     13.58     LANDED', .22, -.02), ('YESTERDAY     DELAYED', .22, -.32), ('TOMORROW     CANCELLED', .22, -.62)], BLK)
sign(wk, (3.2, CA+.13, CZ+2.3), YV, 4.2, 1.7, [('HOW TO JUMP', .3, .5, YEL), ('POINT RING AT PLACE', .19, .16), ('MOVE PLACE TO SHIP', .19, -.1), ('SAY SORRY TO PLACE', .19, -.36)], NAVY)
def tea(s, c): box(s, (0, 0, .45), (1.8, .5, .9), PAINT, WOOD, .02); box(c, (0, 0, .45), (1.8, .5, .9)); lathe(s, (-.5, 0, .9), [(.1, 0), (.12, .03), (.11, .16), (.05, .22), (0, .23)], 18, MECH, STEEL); [cabin.mug(s, -.1+.14*i, .05*(i % 2), .9, k) for i, k in enumerate((DRED, YEL, SKYB, GO, WHT))]; text(s, 'TEA: REFILL BEFORE AND AFTER', .06, (0, -.256, .7), XV, UP, PAINT, WHT, 2)
put(3.2, CA+.45, CZ, pi, tea); put(-6.2, CA+.6, CZ, 2.6, lambda s, c: (s.mat(s.M @ M.Scale(2.2, 4)), stores.cactus(s, 0, 0, 0, 0)))

# ================================================================== FLOOR, DECK 32
GX, GY = H['switch']
for e in (-1, 1):
    leads.lead(wk, [(e*77, -304.2, -2), (e*77, -302, -2), (e*GX, -302, -2), (e*GX, -296, -2), (e*GX, -272, 3.6), (e*GX, YA, 3.6)], words=('JUMP LEAD', 'NOBODY WILL EVER READ THIS')); leads.lead(wk, [(e*GX, YA, 3.6), (e*GX, GY-1, 3.6), (e*GX, GY-1, F+2.95)]); put(e*GX, GY, F, -e*pi/2, lambda s, c: leads.switch(s, c, 'SWITCH ROOM TWO', -e*.8, 1, e), wk)
    leads.duct(wk, [(e*GX, GY+1.95, F+1.8), (e*GX, GY+2.6, F+1.8), (e*GX, GY+2.6, F+11.5), (e*7.9, GY+2.6, F+11.5), (e*7.9, DY-2.2, F+11.5)], .5, True, 8., ('RING, THIS WAY', 'NOT A HANDRAIL'))      # lead from the energy store in through the roof of the switch room, bars out through its side and to the foot of the ring; the second coil gets its current from the ring      
def golf(s, c, n, L, words, trick):
    """one hole of the golf course that stands where the energy store used to be; along y"""
    box(s, (0, 0, .03), (2.2, L, .06), CLOTH, GO); [box(s, (e*1.16, 0, .1), (.12, L+.24, .2), PAINT, WHT, .02) for e in (-1, 1)]; [box(s, (0, e*(L/2+.06), .1), (2.2, .12, .2), PAINT, WHT, .02) for e in (-1, 1)]
    cabin.disc(s, (0, L/2-.8, .064), XV, YV, .11, PAINT, BLK, 18); cyl(s, (0, L/2-.8, .06), (0, L/2-.8, 1.7), .018, None, 6, PAINT, WHT); fc(s, [(0, L/2-.8, 1.68), (.5, L/2-.8, 1.5), (0, L/2-.8, 1.32)], (0, -1, 0), CLOTH, DRED); fc(s, [(0, L/2-.8, 1.68), (.5, L/2-.8, 1.5), (0, L/2-.8, 1.32)], (0, 1, 0), CLOTH, DRED)
    [cyl(s, (1.7, -L/2, 0), (1.7, -L/2, 1.2), .04, None, 8, PAINT, STEEL), sign(s, (1.7, -L/2+.03, 1.35), -YV, 1.1, .75, [(f'HOLE {n}', .2, .2, YEL), (words[0], .11, -.04), (words[1], .11, -.21)], NAVY)]; cabin.blob(s, (.3, -L/2+.9, .1), (.045, .045, .045), PAINT, WHT, 1, 10); trick(s, c)
def g1(s, c): lathe(s, (0, 0, .06), [(.75, 0), (.6, .22), (.35, .32), (.18, .36)], 24, CLOTH, GO); cabin.disc(s, (0, 0, .42), XV, YV, .18, PAINT, BLK, 16)
def g2(s, c):
    for e in (-1, 1): box(s, (e*.7, 0, .7), (.6, .8, 1.3), PAINT, PLUM, .03); box(c, (e*.7, 0, .7), (.6, .8, 1.3))
    box(s, (0, 0, 1.6), (2., .8, .5), PAINT, PLUM, .03); text(s, 'JUMP', .3, (0, -.41, 1.6), XV, UP, PAINT, WHT, 2); box(s, (0, 0, .38), (.8, .5, .64), PAINT, BLK)
def g3(s, c): stores.duck(s, 0, .4, .06, 2.6, 6.); box(c, (0, .4, .6), (1.3, 1.3, 1.2)); [cabin.blob(s, (x, y, .1), (.045, .045, .045), PAINT, k, 1, 10) for x, y, k in ((-.7, -1., YEL), (.8, 1., PINK), (-.4, 1.4, ORANGE))]
for x, n, w, f in ((-10.5, 1, ('DO NOT LOOK', 'INTO THE HOLE'), g1), (-15.5, 2, ('PAR: 1', 'PAR AFTER A JUMP: -1'), g2), (-20.5, 3, ('THE DUCK DOES', 'NOT MOVE.  ASK IT'), g3)): put(x, -255., F, 0, lambda s, c: golf(s, c, n, 7., w, f))
sign(wk, (13.5, YA+.6, F+3.2), YV, 8.4, 2.6, [('HERE STOOD THE ENERGY STORE', .4, .78, YEL), ('AS MUCH BANG AS 550 TONNES OF TNT', .3, .24), ('RIGHT BESIDE THE HYDROGEN', .3, -.2), ('SOMEBODY ASKED WHY.  NOW IT IS GOLF', .3, -.76, YEL)], NAVY)
for e in (-1, 1):
    for i, x in enumerate((8., 14., 20., 26.)):                                            # coolant
        if e > 0 or x < 25:
            put(e*x, YB-1.9, F, 0, lambda s, c: (lathe(s, (0, 0, 0), [(1.3, 0), (1.3, .3), (1.6, .9), (1.6, 5.2), (1.2, 6.1), (0, 6.5)], 28, HULL, (.60, .66, .72)), lathe(s, (0, 0, 3.), [(1.6, -.4), (1.64, -.4), (1.64, .4), (1.6, .4)], 28, PAINT, SKYB), cyl(c, (0, 0, 0), (0, 0, 6.5), 1.6, None, 10), text(s, ('COLD', 'COLDER', 'COLDEST', 'JUMPER?')[i], .34, (0, -1.67, 3.), XV, UP, PAINT, WHT, 2)), wk); pipe(wk, [(e*x, YB-1.9, F+6.4), (e*x, YB-1.9, F+7.6), (e*x, YB-.1, F+7.6)], .2, SKYB)
    pipe(wk, [(e*8., YB-3.6, F+1.1), (e*8., -200, F+1.1), (e*8., -200, F+.45), (e*6.2, -200, F+.45), (e*6.2, DY+4.4, F+.45), (e*6.2, DY+4.4, F+10.4), (e*6.2, DY+1.7, F+10.4)], .22, SKYB)      # to the ring
# cold helium for the outer coil and the leads between the two coils: places from cad/equipment/jump_ring.py (lines, route)
LO, LY = 1.53, DY-1.53; ra, rv, n = R2-LO, R2+LO, 96; on = lambda r, a: V((r*math.cos(a), LY, DZ+r*math.sin(a)))
for i in range(n): cyl(wk, on(ra, 2*pi*i/n), on(ra, 2*pi*(i+1)/n), .125, None, 12, HULL, SKYB if i % 12 else STEEL, False)
for i in range(NS*2):                                                                      # collars on the clamps and flanges of the bellows
    a = 2*pi*(i+.5)/(NS*2); d = (on(ra, a+.01)-on(ra, a-.01)).normalized(); cyl(wk, on(ra, a)-d*.15, on(ra, a)+d*.15, .165, None, 12, MECH, STEEL); q = V((math.cos(a), 0, math.sin(a))); cyl(wk, on(ra, a), on(ra+.62, a)+YV*.62, .05, None, 8, MECH, STEEL, False)
for e in (-1, 1):
    x, zf = e*9.9, DZ-math.sqrt(ra*ra-9.9**2); pipe(wk, [(x, DY-5.4, F), (x, DY-5.4, zf), (x, LY, zf)], .125, SKYB); cyl(wk, (x, DY-5.4, F), (x, DY-5.4, F+.5), .24, None, 14, MECH, STEEL); cyl(col, (x, DY-5.4, F), (x, DY-5.4, F+2.4), .2, None, 8)
    text(wk, '20 K. NOT A TYPO', .12, (x, DY-5.53, F+1.5), XV, UP, PAINT, NAVY, 2)
av = pi-math.asin((21.5-DZ)/rv); a0 = pi/2-.35/rv; m = 24
for i in range(m): cyl(wk, on(rv, lerp(a0, av, i/m)), on(rv, lerp(a0, av, (i+1)/m)), .137, None, 12, HULL, YEL, i == 0)
pipe(wk, [on(rv, av), (-31.5, LY, 21.5), (-31.5, -229., 21.5)], .137, YEL); cyl(wk, (-31.5, -229.08, 21.5), (-31.5, -229., 21.5), .24, None, 16, MECH, DRED)      # ends in a lid: the way out from here is not drawn yet
for d in (-1, 1):
    zz = lambda r: DZ-math.sqrt(r*r-2.2**2); mz = DZ-(RR+R2)/2-.05; pipe(wk, [(-2.2*d, DY+1.9*d, zz(RR)), (-2.2*d, DY+3*d, zz(RR)), (-2.2*d, DY+3*d, mz), (2.2*d, DY+3*d, mz), (2.2*d, DY+3*d, zz(R2)), (2.2*d, DY+1.5*d, zz(R2))], .30, LILAC, n=18, flange=99)
    [cyl(wk, (k*.55-.06, DY+3*d, mz), (k*.55+.06, DY+3*d, mz), .345, None, 18, MECH, STEEL) for k in (-2, -1, 0, 1, 2)]
def rows(s, c):                                                                            # waiting lounge
    for i in range(6): x = -1.75+.7*i; box(s, (x, 0, .45), (.62, .55, .08), CLOTH, (LILAC, PLUM)[i % 2], .03); box(s, (x, .3, .85), (.62, .08, .75), CLOTH, (LILAC, PLUM)[i % 2], .03)
    box(s, (0, .05, .38), (4.3, .08, .08), MECH, STEEL); [box(s, (x, .05, .18), (.08, .5, .36), MECH, STEEL) for x in (-1.9, 0, 1.9)]; box(c, (0, .1, .6), (4.3, .7, 1.2))
for i in range(4): put(-2.6 if i % 2 else 2.6, -231.5+2.*(i//2), F, 0 if i < 2 else 0, rows)
put(-1.4, -231.6, F+.49, .2, lambda s, c: pods.dummy(s, 0, 0, 0, 0, 0, True)) if False else None
def post2(s, c, w, lines, bg, z=2.6): [cyl(s, (e*w*.42, 0, 0), (e*w*.42, 0, z), .05, None, 8, PAINT, STEEL) or cyl(c, (e*w*.42, 0, 0), (e*w*.42, 0, z), .08, None, 6) for e in (-1, 1)]; box(s, (0, 0, z), (w, .08, 1.7), PAINT, bg); [text(s, t, q, (0, -.047, z+dz), XV, UP, PAINT, k, 2) for t, q, dz, k in lines]; [text(s, t, q, (0, .047, z+dz), -XV, UP, PAINT, k, 2) for t, q, dz, k in lines]
def gate(s, c):
    [solid(s, (e*3.1-.12, -.12, 0), (e*3.1+.12, .12, 4.2), PAINT, PLUM, 0, False) or box(c, (e*3.1, 0, 2.1), (.3, .3, 4.2)) for e in (-1, 1)]; box(s, (0, 0, 3.7), (6.4, .3, 1.7), PAINT, BLK, .03)
    for e in (-1, 1): [text(s, t, z, (0, e*.156, 3.7+dz), XV*-e, UP, PAINT, k, 2) for t, z, dz, k in (('GATE 1', .42, .5, YEL), ('NOW BOARDING: EVERYBODY', .24, .08, WHT), ('THE WHOLE SHIP GOES.  SIT ANYWHERE', .2, -.24, WHT), ('YOUR BAGS LEFT YESTERDAY', .2, -.54, YEL))]
put(0, -221.6, F, 0, gate)
put(0, DY-3.4, F, 0, lambda s, c: post2(s, c, 4.6, [('LIMBO', .5, .42, YEL), ('THE COIL IS 1.46 M UP', .24, -.05, WHT), ('RECORD: THE DUCK, TWICE', .22, -.45, WHT)], PLUM, 2.5))
BX, BY = -23., -204.                                                                       # luggage that got here first
def carousel(s, c): lathe(s, (0, 0, 0), [(3.0, 0), (3.0, .42), (2.9, .5), (1.5, .5), (1.4, .42), (1.4, 0)], 40, PAINT, GREY, False); cyl(c, (0, 0, 0), (0, 0, .9), 3.0, None, 14); lathe(s, (0, 0, 0), [(.9, 0), (.9, 1.7), (.0, 2.2)], 24, PAINT, PLUM); text(s, 'BELT 1', .3, (0, -.92, 1.3), XV, UP, PAINT, YEL, 2)
put(BX, BY, F, 0, carousel); s = proto('Belt'); lathe(s, (0, 0, 0), [(2.85, 0), (1.55, 0)][::1], 40, PAINT, (.09, .09, .10), False)
for i in range(13): a = 2*pi*i/13; p = proto('b'); (stores.suitcase(p, 0, 0, 0, 0, (DRED, SKYB, YEL, GO, PLUM, ORANGE, WOOD)[i % 7], .6+.1*(i % 3), .42+.05*(i % 2), .2) if i not in (4, 9) else stores.duck(p, 0, 0, 0, 0, 4.) if i == 4 else eva.helm(p, 0, 0, .18, 0, LILAC)); b, n = len(s.v), len(s.f); T = M.Translation((2.2*math.cos(a), 2.2*math.sin(a), .01)) @ M.Rotation(a+pi/2+.3*(i % 3-1), 4, 'Z'); s.v += [T @ v for v in p.v]; s.f += [[b+j for j in f] for f in p.f]; s.m += p.m; s.c += p.c; s.s += p.s; s.uvs.update({n+j: u for j, u in p.uvs.items()})
ITEMS.append(('Spin_Y_2_Belt', s, M.Translation((BX, BY, F+.52))))
put(BX, BY-4.2, F, 0, lambda s, c: post2(s, c, 5.6, [('BAGGAGE FROM TOMORROW', .33, .42, YEL), ('IF YOUR BAG IS NOT HERE', .24, 0, WHT), ('YOU HAVE NOT PACKED IT YET', .24, -.4, WHT)], NAVY))
KX, KY = 0., -206.                                                                         # jump training
def tramp(s, c): lathe(s, (0, 0, .9), [(2.6, 0), (3.1, 0), (3.1, .1), (2.6, .1)][::1], 32, PAINT, SKYB, False); lathe(s, (0, 0, 0), [(0, .93), (2.62, .97)][::-1], 32, CLOTH, BLK); lathe(s, (0, 0, 0), [(0, .92), (2.62, .92)], 32, CLOTH, BLK); [cyl(s, (3*math.cos(a), 3*math.sin(a), 0), (3*math.cos(a), 3*math.sin(a), .9), .05, None, 8, MECH, STEEL) for a in [2*pi*i/8 for i in range(8)]]; cyl(c, (0, 0, 0), (0, 0, 1.), 3.1, None, 14)
put(KX, KY, F, 0, tramp)
def roo(s):                                                                                # inflatable kangaroo
    B = lambda o, r, k=ROO, n=16: cabin.blob(s, o, r, PAINT, k, 1, n); L_ = (.80, .58, .36)
    B((0, 0, 1.0), (.42, .40, .62)); B((0, -.14, .95), (.30, .32, .48), L_); B((0, -.12, 1.68), (.27, .26, .36)); B((0, -.26, 2.1), (.19, .26, .21)); B((0, -.50, 2.03), (.11, .16, .10), L_, 12); B((0, -.64, 2.06), (.05, .04, .04), BLK, 8)
    for e in (-1, 1): B((e*.12, -.13, 2.42), (.07, .05, .24), ROO, 10); B((e*.10, -.44, 2.18), (.045, .04, .06), WHT, 8); B((e*.10, -.475, 2.18), (.022, .02, .035), BLK, 6); B((e*.36, -.02, .55), (.18, .34, .28)); B((e*.36, -.26, .10), (.11, .40, .09)); cyl(s, (e*.22, -.2, 1.75), (e*.26, -.52, 1.5), .07, .05, 10, PAINT, ROO); B((e*.26, -.54, 1.48), (.07, .07, .07), DRED, 8)
    [cyl(s, a, b, r0, r1, 12, PAINT, ROO) for a, b, r0, r1 in (((0, .3, .7), (0, .75, .35), .18, .13), ((0, .75, .35), (0, 1.35, .22), .13, .05))]; cyl(s, (0, .32, 1.25), (0, .42, 1.25), .05, None, 8, PAINT, YEL); cyl(s, (0, -.02, 1.86), (0, -.05, 1.94), .22, .2, 16, CLOTH, YEL); text(s, 'COACH', .16, (0, -.47, 1.0), XV, UP, PAINT, NAVY, 2); B((0, -.42, 1.16), (.13, .12, .14), ROO, 10); [B((e*.06, -.42, 1.31), (.03, .03, .09), ROO, 6) for e in (-1, 1)]
s = proto('Roo'); roo(s); ITEMS.append(('Slide_Y_24_90_Roo', s, M.Translation((KX, KY, F+1.95))))
put(KX, KY-4.4, F, 0, lambda s, c: post2(s, c, 5., [('JUMP TRAINING', .42, .4, YEL), ('LESSON ONE: UP', .26, -.05, WHT), ('LESSON TWO: AT LEAST ELSEWHERE', .2, -.45, WHT)], GO))
WX_, WY = 22., -206.                                                                       # one sock per jump
def socks(s, c):
    [cyl(s, (e*5, 0, 0), (e*5, 0, 2.5), .07, None, 10, PAINT, WOOD) or cyl(c, (e*5, 0, 0), (e*5, 0, 2.5), .1, None, 6) for e in (-1, 1)]; n = 24; z = lambda x: 2.35-.35*(1-(x/5)**2); k = random.Random(8)
    for i in range(n): x0, x1 = -5+10*i/n, -5+10*(i+1)/n; cyl(s, (x0, 0, z(x0)), (x1, 0, z(x1)), .012, None, 5, PAINT, WHT, False)
    for i in range(17):
        x = -4.5+.56*i; c_, d = k.choice((DRED, YEL, SKYB, GO, PINK, ORANGE, LILAC, WHT)), k.choice((WHT, NAVY, YEL)); z0 = z(x); L_ = k.uniform(.34, .52); box(s, (x, 0, z0-L_/2), (.13, .035, L_), CLOTH, c_, .012); box(s, (x+.06, 0, z0-L_-.03), (.25, .04, .11), CLOTH, d, .015); [box(s, (x, 0, z0-L_*q), (.134, .039, .04), CLOTH, d) for q in (.12, .3, .5)]; box(s, (x, 0, z0+.01), (.02, .05, .09), PAINT, WOOD)
put(WX_, WY, F, 0, socks); put(WX_, WY-2.4, F, 0, lambda s, c: post2(s, c, 6., [('THE DRIVE EATS ONE SOCK PER JUMP', .3, .4, YEL), ('ALWAYS THE LEFT ONE.  17 JUMPS SO FAR', .24, 0, WHT), ('PHYSICS HAS BEEN INFORMED', .2, -.4, WHT)], DRED))
def planb(s, c):                                                                           # the spare drive
    box(s, (0, 0, .6), (1.5, 1.2, 1.2), PAINT, (.56, .40, .22)); box(c, (0, 0, .6), (1.5, 1.2, 1.2)); text(s, 'JUMP DRIVE B', .19, (0, -.61, .85), XV, UP, PAINT, BLK, 2); text(s, 'GET IN.  SAY WHOOSH', .1, (0, -.61, .58), XV, UP, PAINT, DRED, 2); [cyl(s, (e*.45, -.605, .28), (e*.45, -.64, .28), .15, None, 18, PAINT, WHT) for e in (-1, 1)]; stores.torus(s, (0, 0, 1.45), (1, 0, 0), (0, 0, 1), .55, .09, PINK, 24, 8); box(s, (-.5, -.3, 1.28), (.2, .2, .16), PAINT, DRED, .03)
put(31.5, -224., F, pi/2+.2, planb)
def x_mark(s, c): [box(s, (0, 0, .012), (2.4, .3, .012), PAINT, YEL) if e else 0 for e in (1,)]; s.mat(s.M @ M.Rotation(pi/2, 4, 'Z')); box(s, (0, 0, .014), (2.4, .3, .012), PAINT, YEL)
put(-31., -232., F, pi/4, x_mark); put(-31., -234.6, F, 0, lambda s, c: post2(s, c, 4., [('STAND HERE', .36, .4, YEL), ('LAST PERSON TO STAND HERE', .2, 0, WHT), ('IS NOW A POSTCARD', .24, -.4, WHT)], PLUM, 2.4))
for i in range(5): put(-30.+.9*i, -224.-.5*(i % 2), F, .5*i, lambda s, c: (cabin.blob(s, (0, 0, .34), (.34, .34, .34), PAINT, (ORANGE, LILAC, YEL, PINK, SKYB)[i], 1, 18), [cyl(s, (e*.1, 0, .64), (e*.16, 0, .86), .03, None, 8, PAINT, (ORANGE, LILAC, YEL, PINK, SKYB)[i]) for e in (-1, 1)], cyl(c, (0, 0, 0), (0, 0, .6), .3, None, 6)))
for x0, x1, y in ((-20, 20, -217.8), (-20, 20, -234.6)): [box(pr, (lerp(x0, x1, (i+.5)/20), y, F+.012), (1.2, .22, .012), PAINT, (YEL, BLK)[i % 2]) for i in range(20)]
crane_z = C-4.4; [solid(wk, (e*(HX-1.4), YA+.2, crane_z-.9), (e*(HX-.5), YB-.2, crane_z), HULL, YEL, 0, False) for e in (-1, 1)]; g = proto('Gantry'); [box(g, (0, e*2.4, -1.85), (2*HX-3.4, .9, 4.), HULL, YEL) for e in (-1, 1)]; [box(g, (e*(HX-1.15), 0, -.3), (1.5, 6.4, .85), HULL, GUN) for e in (-1, 1)]; box(g, (9, 0, .40), (4, 5.7, .39), HULL, PLUM); [solid(g, (e*36.50, q-.4, -1.80), (e*36.56, q+.4, -.73), PAINT, ORANGE, 0, False) or solid(g, (e*36.50, q-.4, -1.80), (e*36.85, q+.4, -1.71), PAINT, ORANGE, 0, False) for e in (-1, 1) for q in (-2.4, 2.4)]; box(g, (9, 0, -.9), (2.8, 3.2, 2.1), HULL, PLUM, .1)      # two girders 4.0 m deep for a ring segment of 375 t
[cyl(g, (9+a*.6, b*.3, -1.9), (9+a*.5, b*.2, -4.2), .05, None, 6, MECH, GUN) for a in (-1, 0, 1) for b in (-1, 1)]; box(g, (9, 0, -4.4), (1.7, .9, .7), PAINT, YEL, .08)
[box(g, (x, 0, -3.7), (.35, 3.9, .3), HULL, GUN) for x in (-34, -23, -12, 22, 34)]; [text(g, t, z, (-9, e*2.87, dz), -XV*e, UP, PAINT, BLK, 2) for e in (-1, 1) for t, z, dz in (('LIFTS ANYTHING ONCE', 1.5, -1.3), ('375 TONNES, OR ONE DOUGHNUT', .8, -2.9))]
ITEMS += [('Slide_Z_1_1210_GantryA', g, M.Translation((0, DY-17.7, crane_z+.75))), ('Slide_Z_1_1154_GantryF', g, M.Translation((0, DY+17.26, crane_z+.75)))]      # one on each side of the outer coil, never nearer than 5.49 m to its middle
for e in (-1, 1): solid(wk, (e*(HX-1.4), YA+2.3, crane_z), (e*(HX-.5), YA+2.9, crane_z+.8), HULL, DRED, .04, False); box(wk, (e*(HX-.95), YA+3., crane_z+.45), (.5, .2, .4), MECH, BLK)      # stops: the crane must not reach the helium vent
VX, VY = H['vent']; cyl(wk, (VX, VY, .9), (VX, VY, C), .137, None, 16, HULL, YEL); cyl(wk, (VX, VY, 0), (VX, VY, .9), .22, None, 16, MECH, STEEL); cyl(col, (VX, VY, 0), (VX, VY, 2.4), .25, None, 8)      # helium vent of the ring, DN 250, up through roof and hull
for z in (.9, 1.7, *range(5, int(C), 5)): cyl(wk, (VX, VY, z-.05), (VX, VY, z+.05), .21, None, 16, MECH, STEEL, False); z > 2 and solid(wk, (VX-.07, YA, z-.3), (VX+.07, VY, z-.16), HULL, GREY, 0, False)
cyl(wk, (VX, VY, C-.12), (VX, VY, C), .3, None, 20, HULL, GREY); stores.torus(wk, V((VX+.3, VY, 1.3)), YV, UP, .16, .025, DRED); cyl(wk, (VX, VY, 1.3), (VX+.3, VY, 1.3), .04, None, 8, MECH, STEEL)
sign(wk, (VX+2.6, YA+.14, 2.), YV, 2.3, 1.1, [('HELIUM VENT', .24, .24, YEL), ('IF IT WHISTLES, LEAVE', .14, -.04), ('IF YOU SOUND LIKE A DUCK, LEAVE FASTER', .085, -.3)], PLUM)
# the middle, on the floor of the corridor itself
for k in range(12): box(pr, (-1.65+.3*k, DY-.75, .012), (.2, .12, .006), PAINT, (YEL, BLK)[k % 2]); box(pr, (-1.65+.3*k, DY+.75, .012), (.2, .12, .006), PAINT, (YEL, BLK)[k % 2])
text(pr, 'YOU ARE HERE', .34, (0, DY+.2, .016), XV, YV, PAINT, WHT, 2); text(pr, 'AND THERE', .26, (0, DY-.3, .016), XV, YV, PAINT, YEL, 2)

SOCK += [(f'Light_Bay_T{i}', V(p)) for i, p in enumerate(((-24, -250, 30), (24, -250, 30), (-24, -202, 30), (24, -202, 30), (0, -226, 36.5)))]+[(f'Light_Bay_M{i}', V((e*33, y, 7.))) for i, (e, y) in enumerate(((1, -252), (1, -216), (-1, -236), (-1, -200)))]+[(f'Light_Bay_F{i}', V((x, y, F+9.8))) for i, (x, y) in enumerate(((-30, -238), (30, -232), (-24, -207), (24, -207), (0, -241), (0, -212)))]+[('Light_Room_Cab', V((0, -257, CT-.6)))]+[(f'Light_Soft_W{i}', V((x, YB-3.2, 7.))) for i, x in enumerate((-13, 13))]
masts(pr, SOCK, ((36, -260, F), (-36, -260, F), (-36, -260, 0), (-18, -260, 0), (18, -260, 0)), (0, -226, F), 6.)
import pipe_steel; print('water pipes and steel', pipe_steel.fit(wk, col, (-HX, YA, F, HX, YB, C), 'JHW'))      # water of the switches on the port wall with its brackets (S-165)
E = 1.7; hall_out.finish('jump', 'Jump drive', [sh, mc, wk, pr], ITEMS, SOCK, (-HX, YA, F), (HX, YB, C), {'water': ((-28, -250, F+1.7), (-36, -260.5, F+9), 14), 'cab': ((-1.6, -257., CZ+1.75), (0, DY, 3.4), 15), 'gal': ((30, -253, E), (-2, -224, 2), 13), 'fore': ((-30, -198.4, E), (4, -228, 3), 13), 'switch': ((19.4, -239., F+1.7), (24.5, -240.2, F+1.9), 17), 'crane': ((-30, -198.4, 1.7), (6, -226, 33), 15), 'golf': ((-4, -248.6, F+1.7), (-17, -256, F+.8), 15), 'leads': ((14, -246, F+E), (22, -237, -22), 13), 'knee': ((3.6, -236, F+E), (13, -227, F+8), 14), 'floor': ((18, -241, F+E), (-8, -224, F+16), 12), 'wait': ((8, -236.5, F+E), (-2, -222, F+3), 15), 'donut': ((33.6, -231.6, E), (28.2, -226., 1.4), 15), 'cut': ((37., -234., E), (34.6, -225, .4), 14), 'helping': ((33.7, -219., E), (34.6, -226., 2.4), 14), 'under': ((7.5, -238., F+E), (12, -226, F+3.4), 13), 'shoe': ((8.2, -232.5, F+E), (14, -227., F+3.2), 14), 'high': ((-36, -195, 36), (2, -227, 27), 13), 'limbo': ((3.5, -236, F+E), (-1, -226, F+2.4), 13), 'link': ((3.2, -232, 27.), (0, -226, 32.), 14), 'roo': ((-8, -213, F+E), (0, -205, F+3), 16), 'belt': ((-16.5, -211, F+E), (-23, -204, F+1), 16), 'sock': ((16.5, -211, F+E), (22, -205, F+1.8), 16), 'cells': ((2, -243, F+E), (14, -254, F+4.5), 14), 'cabin': ((6.2, -260.6, CZ+E), (-2, -254.6, CZ+1.2), 14), 'cor': ((0, -232.5, E), (2, -226, .7), 15), 'top': ((36, -195, 37), (-6, -230, -4), 13)})
