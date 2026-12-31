"""One of the two engine plants: 88 x 37 m, between the inner hull and the aft bulkhead. PLANT=U is the upper one (deck 15, 20 m high, feeds the upper thruster), PLANT=L the lower one (deck 35, 16 m high, feeds the two lower thrusters).
Same origin, axes and deck grid as the shell. Stairs L pass through both; the shaft and its lobby stand in the middle of the aft wall.
Writes interior_plant_<u|l>.glb, its collider and hall_plant_<u|l>.json.   usage: PLANT=U python build_engine_plant.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, json, halls, mach, cabin, stores, pods, eva
KIND = os.environ.get('PLANT', os.environ.get('SIDE', 'U')); UP_ = KIND == 'U'; H = halls.PLANT; HX, YA, YB, BX, BY = (H[k] for k in ('hx', 'y0', 'y1', 'block_x', 'block_y')); F, C = H['up' if UP_ else 'low']; G = F+(7. if UP_ else 6.); RY = H['ref_y']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); LAG = (.66, .67, .64); FROST = (.80, .86, .90); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38)
TEAM, TEAM2 = ((.16, .20, .42), (.30, .38, .70)) if UP_ else ((.30, .16, .08), (.60, .34, .14))
sh, mc, gal, pr = [Sec('Plant_'+n) for n in ('Shell', 'Machines', 'Gallery', 'Props')]; ITEMS = []; SOCK = []; R.seed(41 if UP_ else 42)
EASTW, WESTW, NORTHW, SOUTHW = V((1, 0, 0)), V((-1, 0, 0)), V((0, 1, 0)), V((0, -1, 0)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def put(x, y, z, a, fn): place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o+n*d/2, (abs(n.x)*d+abs(n.y)*w, abs(n.y)*d+abs(n.x)*w, h), PAINT, bg, .012)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def post(s, x, y, n, w, h, lines, z=1.3, bg=NAVY):
    """sign on two legs"""
    n = V(n); t = UP.cross(n); sign(s, V((x, y, F+z))-n*.03, n, w, h, lines, bg); [cyl(s, V((x, y, F))+t*e*w*.38-n*.05, V((x, y, F+z+h/2-.05))+t*e*w*.38-n*.05, .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
def show(s, name, o, n, w, h): display(s, name, V(o), UP.cross(V(n)), UP, w, h, 6, .03)
def ty(s, o, prof, n=36, mat=PAINT, c=OFF, coll=False, smooth=True):
    """turned shape along +y; profile (radius, distance)"""
    m = M.Translation(o) @ M.Rotation(-math.pi/2, 4, 'X'); a, b = s.M, col.M; s.mat(m); col.mat(m); lathe(s, (0, 0, 0), prof, n, mat, c, smooth, coll); s.mat(a); col.mat(b)
def hard(a, b, r):
    """collision for a pipe or a round body between two points"""
    a, b = V(a), V(b); cyl(col, a, b, r, None, 8)
def P_(s, pts, r, c=GUN, mat=HULL, n=12, flange=7., low=True):
    pipe(s, pts, r, c, mat, n, flange); [hard(a, b, r) for a, b in zip(pts, pts[1:]) if min(a[2], b[2]) < G+2.4] if low else None

# ================================================================== SHELL
SX0, SX1, SY = -.05, 3.25, -421.25; T = F+3.4                       # the shaft of stairs L goes through floor, roof and aft wall
def less(r, q):
    """rectangle r (x0, y0, x1, y1) without rectangle q, as up to four rectangles"""
    a, b = (max(r[0], q[0]), max(r[1], q[1])), (min(r[2], q[2]), min(r[3], q[3]))
    return [r] if a[0] >= b[0]-1e-6 or a[1] >= b[1]-1e-6 else [e for e in ((r[0], r[1], a[0], r[3]), (b[0], r[1], r[2], r[3]), (a[0], r[1], b[0], a[1]), (a[0], b[1], b[0], r[3])) if e[2]-e[0] > 1e-6 and e[3]-e[1] > 1e-6]
LOBBY, SHAFT = (-BX, YA-1, BX, BY), (SX0, YA-1, SX1, SY)
def shell(p, n, c, cuts, m=HULL):
    a, b, c_, d = map(V, p); nu, nv = cuts
    for i in range(nu):
        for j in range(nv): fc(sh, [a.lerp(b, u).lerp(d.lerp(c_, u), v) for u, v in ((i/nu, j/nv), ((i+1)/nu, j/nv), ((i+1)/nu, (j+1)/nv), (i/nu, (j+1)/nv))], n, m, shade(c, R.uniform(.9, 1.06)))
    fc(col, p, n, HULL, OFF)
for z0, z1, c, v in ((F, F+1.2, shade(TEAM, 1.1), 1), (F+1.2, G+1.2, CREAM, 2), (G+1.2, C, shade(LAG, .8), 2)):
    shell([(-HX, YB, z0), (HX, YB, z0), (HX, YB, z1), (-HX, YB, z1)], SOUTHW, c, (16, v)); [shell([(a, YA, z0), (b, YA, z0), (b, YA, z1), (a, YA, z1)], NORTHW, c, (8, v)) for a, b in ((-HX, SX0), (SX1, HX))]
    for e in (-1, 1): shell([(e*HX, YA, z0), (e*HX, YB, z0), (e*HX, YB, z1), (e*HX, YA, z1)], (-e, 0, 0), c, (7, v))
for i in range(22):
    for j in range(9): x, y, dx, dy = -HX+i*4, YA+j*(YB-YA)/9, 4, (YB-YA)/9; c1, c2 = shade(STEEL, R.uniform(.9, 1.1)), shade(OFF, R.uniform(.5, .62)); [quad(sh, *q, F, FLOOR, c1) for q in less((x, y, x+dx, y+dy), LOBBY)]; [fc(sh, [(a, b, C), (c_, b, C), (c_, d, C), (a, d, C)], -UP, HULL if (i+j) % 3 else MECH, c2) for a, b, c_, d in less((x, y, x+dx, y+dy), SHAFT)]
[fc(col, [(a, b, F), (c, b, F), (c, d, F), (a, d, F)], UP, HULL, OFF) for a, b, c, d in less((-HX, YA, HX, YB), LOBBY)]
def rib(x, y, n):
    n = V(n); t = V((abs(n.y), abs(n.x), 0)); k = V((abs(n.x), abs(n.y), 0)); o = V((x, y, 0)); solid(sh, o-t*.35-k*0+UP*F, o+t*.35+n*.8+UP*C, HULL, GREY, .06); box(sh, o+n*.82+UP*(F+1.3), t*.5+k*.05+UP*2.2, PAINT, YEL); [box(sh, o+n*.85+UP*(F+.5+.55*q), t*.5+k*.03+UP*.24, PAINT, BLK) for q in range(4)]; box(sh, o+n*.84+UP*(G+4.2), t*.16+k*.08+UP*2.6, BAY)
XR = [-33, -22, -11, 11, 22, 33]
for x in XR: rib(x, YB, SOUTHW)
for x in ([-33, -22, 22, 33] if UP_ else [-38, -28, 28, 38]): rib(x, YA, NORTHW)
for e in (-1, 1): [rib(e*HX, y, (-e, 0, 0)) for y in (-416.5, -404.5)]
for y in [YA+4.1+7.2*i for i in range(5)]:                                                  # beams under the ceiling
    [(box(sh, ((a+b)/2, y, C-.45), (b-a, .3, .9), HULL, shade(OFF, .55)), box(sh, ((a+b)/2, y, C-.92), (b-a, .8, .06), HULL, shade(OFF, .7))) for a, b in (((-HX, SX0), (SX1, HX)) if y < SY+.5 else ((-HX, HX),))]
for x in range(-36, 37, 12):
    for y in (YA+7.7, YA+22.1, YA+29.3): box(sh, (x, y, C-.18), (.7, 4., .2), PAINT, STEEL); box(sh, (x, y, C-.29), (.5, 3.8, .03), WHITE if abs(x) > 12 else BAY)
# stairs L: the shaft and the lobby
fc(sh, [(-BX, BY, F), (BX, BY, F), (BX, BY, T), (-BX, BY, T)], NORTHW, HULL, TEAM2, True); [fc(sh, [(e*BX, YA, F), (e*BX, BY, F), (e*BX, BY, T), (e*BX, YA, T)], (e, 0, 0), HULL, TEAM2, True) for e in (-1, 1)]; [fc(sh, [(a, b, T), (c, b, T), (c, d, T), (a, d, T)], UP, HULL, STEEL, True) for a, b, c, d in less((-BX, YA, BX, BY), SHAFT)]
for x in (SX0, SX1): fc(sh, [(x, YA, T), (x, SY, T), (x, SY, C), (x, YA, C)], (1 if x > 1 else -1, 0, 0), HULL, shade(TEAM2, .8), True)
fc(sh, [(SX0, SY, T), (SX1, SY, T), (SX1, SY, C), (SX0, SY, C)], NORTHW, HULL, shade(TEAM2, .8), True); [(box(sh, ((SX0+SX1)/2, SY+.05, z), (SX1-SX0+.2, .1, .25), HULL, GREY), [box(sh, (x, (YA+SY)/2, z), (.1, SY-YA, .25), HULL, GREY) for x in (SX0-.05, SX1+.05)]) for z in (T+4, T+8)]
sign(sh, (0, BY, F+2.2), NORTHW, 9.5, 1.5, [('STAIRS L', .7, .25), ('DOORS ON BOTH SIDES.  THE STAIRS CAME SECOND, THE ENGINE FIRST' if UP_ else 'DOORS ON BOTH SIDES.  23 DECKS UP, NO LIFT, NICE CALVES', .22, -.45, YEL)], GO)

# ================================================================== PUMPS
def pump(x, y0, zc, k, L, name, c1, c2, no):
    """turbopump on saddles: volute aft, turbine in the middle, intake with a fan at the forward end. k is its largest radius, L its length"""
    a = L/23.; q = lambda *p: [(r*k, d*a) for r, d in p]; o = (x, y0, zc)
    ty(mc, o, q((0, 0), (.55, .1), (.80, .8), (.98, 2.2), (1., 3.8), (.86, 5.2), (.62, 6.2), (.62, 7.4)), 44, PAINT, c1); ty(mc, o, q((.62, 7.4), (.76, 7.5), (.76, 8.2), (.5, 8.3), (.15, 8.3)), 44, MECH, STEEL, False, False)
    ty(mc, o, q((.15, 10.9), (.5, 10.9), (.80, 11.0), (.80, 11.7), (.70, 11.8)), 44, MECH, STEEL, False, False); ty(mc, o, q((.70, 11.8), (.84, 12.8), (.92, 14.5), (.92, 17.), (.80, 18.2), (.80, 20.6), (.94, 22.)), 44, PAINT, c2); ty(mc, o, q((.94, 22.), (1., 22.1), (1., 23.), (.86, 23.)), 44, PAINT, BRASS, False, False); ty(mc, o, q((.86, 23.), (.80, 21.6), (.5, 21.), (0, 20.9)), 44, PAINT, BLK)
    for d, r in ((.9, .84), (5.4, .86), (12.6, .86), (17.6, .9), (20., .82)): ty(mc, o, q((r-.1, d-.16), (r+.05, d-.16), (r+.05, d+.16), (r-.1, d+.16)), 44, PAINT, shade(c1 if d < 9 else c2, .6), False, False); [cyl(mc, V(o)+V((math.cos(t)*r*k, (d-.32)*a, math.sin(t)*r*k)), V(o)+V((math.cos(t)*r*k, (d+.32)*a, math.sin(t)*r*k)), .045*k/2.6, None, 6, MECH, STEEL) for t in [2*math.pi*i/24 for i in range(24)]]
    sp = proto(name); m = M.Rotation(-math.pi/2, 4, 'X'); sp.mat(m); lathe(sp, (0, 0, -1.35*a), [(.15*k, 0), (.15*k, .5*a), (.36*k, .55*a), (.36*k, 1.*a), (.2*k, 1.05*a), (.2*k, 1.65*a), (.36*k, 1.7*a), (.36*k, 2.15*a), (.15*k, 2.2*a), (.15*k, 2.7*a)], 28, MECH, STEEL, False); sp.mat(M())
    [box(sp, (.38*k*math.cos(t), y*a, .38*k*math.sin(t)), (.08*k,)*3, PAINT, YEL) for t in (0, 2.09, 4.19) for y in (-.6, .6)]; ITEMS.append((f'Spin_Z_{22+7*no}_Shaft{no}', sp, M.Translation((x, y0+9.6*a, zc))))
    fan = proto(name+'F'); [obox(fan, V((math.cos(t)*.46*k, 0, math.sin(t)*.46*k)), V((math.cos(t), 0, math.sin(t))), V((-math.sin(t)*.7, .7, math.cos(t)*.7)).normalized(), V((-math.sin(t)*.7, -.7, math.cos(t)*.7)).normalized(), .36*k, .13*k, .012*k, PAINT, STEEL) for t in [2*math.pi*i/14 for i in range(14)]]; fan.mat(m); lathe(fan, (0, 0, -.3*a), [(.17*k, 0), (.17*k, .5*a), (.12*k, .8*a), (0, 1.*a)], 24, PAINT, YEL); fan.mat(M()); ITEMS.append((f'Spin_Z_{9+4*no}_Fan{no}', fan, M.Translation((x, y0+22.2*a, zc))))
    for d in (3.4, 14.4, 19.4):                                                             # saddles
        y = y0+d*a; w = k*.95; zt = zc-k*(.68 if d < 15 else .52); solid(mc, (x-w, y-.45, F), (x+w, y+.45, F+.5), PAINT, YEL, .04); [obox(mc, V((x+e*w*.62, y, (F+zt)/2+.25)), V((0, 1, 0)), V((-e*.18, 0, 1)).normalized(), V((1, 0, e*.18)).normalized(), .4, (zt-F)/2, .4, HULL, GREY) for e in (-1, 1)]; box(mc, (x, y, zt), (w*1.5, .8, .35), HULL, GREY)
    hard((x, y0, zc), (x, y0+L, zc), k*.95); box(col, (x, y0+L*.5, F+.9), (k*1.5, L*.8, 1.8))
    for i in range(3): r = .16*k/3; P_(mc, [(x-.78*k, y0+13.6*a+i*.9, zc+.45*k), (x-1.16*k, y0+13.6*a+i*.9, zc+.45*k), (x-1.16*k, y0+13.6*a+i*.9, F+.02)], r, COPPER, low=False)
    for i in range(6): z = zc+.95*k*math.sin(.2+i*.12); box(mc, (x+.95*k*math.cos(.2+i*.12), y0+(12.9+1.)*a+i*.02, z), (.1, .3, .1), GREEN if i < 5 else RED)
    for e in (-1, 1): text(mc, name, .34*k/3, (x+e*(k*.92+.012), y0+15.6*a, zc), (0, e, 0), UP, PAINT, WHT, 2)
if UP_:
    ZC = F+6.; PY, PL, PK = -416.4, 22., 4.1; pump(0., PY, ZC, PK, PL, 'BIG BRENDA', (.44, .48, .62), (.62, .60, .54), 1)
    for e in (-1, 1):
        P_(mc, [(e*3.4, PY+2.6, ZC), (e*8.6, PY+2.6, ZC), (e*8.6, YA+.02, ZC)], 1.05, LAG, PAINT, 24, 4.); ty(mc, (e*8.6, YA, ZC), [(1.9, .02), (1.9, .5), (1.05, .5)], 28, MECH, STEEL, False, False); [handwheel(mc, (e*(8.6+1.05), y, ZC), (e, 0, 0), .5) for y in (-420.5, -417.6)]
    sign(sh, (13.6, YA, F+9.6), NORTHW, 7., 1.5, [('THE ENGINE IS BEHIND THIS WALL', .42, .2), ('SO IS SPACE.  KNOCK FOR NEITHER', .28, -.35, YEL)], DRED)
else:
    ZC = F+5.; PY, PL, PK = -414.4, 17., 2.7
    for e, nm, c in ((-1, 'PEPPER', (.24, .22, .24)), (1, 'SALT', (.70, .70, .68))):
        X = 17.*e; pump(X, PY, ZC, PK, PL, nm, c, (.60, .34, .14), 1+(e > 0)); P_(mc, [(X, PY+.2, ZC), (X, -419.6, ZC), (X, -419.6, F+12.6), (X, -421.6, F+12.6)], .85, LAG, PAINT, 22, 3.4)
        prof = [(8., .02), (8., .7), (7.2, .9), (6.6, 2.4), (4.6, 3.9), (2.2, 4.6), (1.2, 4.7), (0, 4.7)]; N = 40; Z0 = F+15                # lower half of the injector dome, cut off by the ceiling
        for (r0, d0), (r1, d1) in zip(prof, prof[1:]): cabin.surf(mc, lambda u, v: (lambda r, d: (lambda q: V((X+r*math.cos(q), YA+d, Z0+r*math.sin(q))))(lerp(math.asin(min(1, .99/max(r, .01))), -math.pi-math.asin(min(1, .99/max(r, .01))), u)))(lerp(r0, r1, v), lerp(d0, d1, v)), N, 1, PAINT, FROST if e > 0 else (.30, .28, .30))
        for i in range(22): t = math.pi*(-1.04+1.08*i/21); cyl(mc, (X+7.6*math.cos(t), YA+.7, Z0+7.6*math.sin(t)), (X+7.6*math.cos(t), YA+1., Z0+7.6*math.sin(t)), .13, None, 6, MECH, STEEL)
        for i in range(5): t = math.pi*(-.86+.18*i); P_(mc, [(X+5.6*math.cos(t), YA+3., Z0+5.6*math.sin(t)), (X+5.6*math.cos(t), YA+5.0, Z0+5.6*math.sin(t)), (X+1.0*math.cos(t), YA+5.0, Z0-1.6+.8*math.sin(t))], .16, COPPER, low=False)
    sign(sh, (-7.4, YA, F+5.6), NORTHW, 4.2, 1.5, [('LOWER THRUSTERS', .32, .4), ('YOU SEE HALF OF EACH', .2, .02, YEL), ('THE OTHER HALF IS UPSTAIRS', .2, -.3, YEL)], DRED)
if UP_:                                                                                    # two ball tanks: oxidiser to starboard, fuel to port
    for e, c, t in ((1, FROST, 'COLD'), (-1, ORANGE, 'BOOM')):
        x, y, z, r = e*23., -405., F+7.2, 4.8; lathe(mc, (x, y, z), [(r*math.sin(math.pi*i/16), -r*math.cos(math.pi*i/16)) for i in range(17)], 40, PAINT, c); ring(mc, (x, y, z), r-.1, r+.32, -.25, .25, 40, HULL, GREY, .05); cyl(col, (x, y, z-r*.7), (x, y, z+r*.7), r*.95, None, 12)
        for i in range(8): t_ = 2*math.pi*(i+.5)/8; p = V((x+(r+.05)*math.cos(t_), y+(r+.05)*math.sin(t_), 0)); solid(mc, p+V((-.16, -.16, F)), p+V((.16, .16, z)), HULL, GREY); solid(mc, p+V((-.4, -.4, F)), p+V((.4, .4, F+.2)), PAINT, YEL)
        P_(mc, [(x-e*(r-.2), y+.0, z), (e*3.4, y, z)], .62, LAG if e > 0 else COPPER, PAINT, 18, 4.); P_(mc, [(x, y, z-r+.2), (x, y, F+1.2), (x+e*7.8, y, F+1.2), (x+e*7.8, -397., F+1.2), (x+e*7.8, -397., F+.02)], .3, STEEL)
        [text(mc, w, .9, V((x, y, z))+V(n)*(r+.02)+UP*.95, UP.cross(V(n)), UP, PAINT, NAVY if e > 0 else WHT, 3) for w, n in (((t, NORTHW),))]; cyl(mc, (x, y, z+r-.1), (x, y, C-.9), .3, None, 14, PAINT, LAG)
        post(pr, x, y+r+1.1, NORTHW, 2.6, 1.1, ([('OXIDISER', .3, .25), ('MINUS 183.  NOT ICE CREAM', .15, -.08, YEL), ('SVEN KNOWS THIS NOW', .13, -.32)] if e > 0 else [('FUEL', .3, .25), ('NO SPARKS.  NO TAP SHOES', .15, -.08, YEL), ('NO ENGINE JOKES EITHER', .13, -.32)]), 1.4, NAVY if e > 0 else DRED)
else:                                                                                      # the bilge: whatever drips anywhere ends up here
    x0, x1, y0, y1 = -7., 7., -409.5, -397.5
    for a, b in (((x0, y0), (x1, y0+.35)), ((x0, y1-.35), (x1, y1)), ((x0, y0+.35), (x0+.35, y1-.35)), ((x1-.35, y0+.35), (x1, y1-.35))): solid(mc, (*a, F), (*b, F+.75), HULL, TEAM2, .03)
    quad(mc, x0+.3, y0+.3, x1-.3, y1-.3, F+.05, PAINT, (.10, .13, .12)); quad(mc, x0+.3, y0+.3, x1-.3, y1-.3, F+.55, WATER, OFF); col.face([(x0, y0, F+.3), (x1, y0, F+.3), (x1, y1, F+.3), (x0, y1, F+.3)])
    q = random.Random(4); [stores.duck(pr, q.uniform(-5.5, 5.5), q.uniform(-408, -399), F+.52, q.uniform(0, 6.28), q.uniform(1.4, 2.2)) for i in range(11)]; stores.hat(pr, 2.2, -402.4, F+.56, .5, BLK, .14); raft = proto('Raft'); box(raft, (0, 0, .06), (1.3, .8, .1), PAINT, WOOD, .01); cyl(raft, (0, 0, .1), (0, 0, 1.3), .025, None, 6, PAINT, STEEL); raft.face([(.0, .012, .4), (.6, .012, .4), (.0, .012, 1.25)], CLOTH, WHT); raft.face([(.0, .012, 1.25), (.6, .012, .4), (.0, .012, .4)], CLOTH, WHT); stores.gnome(raft, -.35, 0, .11, .3); ITEMS.append(('Slide_X_2_260_Raft', raft, M.Translation((0, -404.6, F+.54))))
    [P_(mc, [(e*4.6, -409.2, F+.4), (e*4.6, -410.7, F+.4), (e*4.6, -410.7, C-1.)], .22, COPPER) for e in (-1, 1)]
    post(pr, 0, y1+.5, NORTHW, 4.4, 1.3, [('THE BILGE', .42, .28), ('LOWEST POINT OF THE ENGINES', .2, -.1, YEL), ('EVERYTHING YOU DROP ENDS UP HERE.  HELLO, SPOONS', .15, -.38)], 1.5)
# outboard machines
for e in (-1, 1):
    X = e*34.5
    if UP_:
        for i, y in enumerate((-420.6, -415.8, -411.)):                                       # preheaters: tall columns
            lathe(mc, (X-e*1.5, y, F), [(1.5, 0), (1.5, .3), (1.25, .35), (1.25, 5.2), (1., 5.8), (.35, 6.1), (0, 6.1)], 28, PAINT, (LAG, TEAM2, LAG)[i]); cyl(col, (X-e*1.5, y, F), (X-e*1.5, y, F+6), 1.4, None, 8); [ring(mc, (X-e*1.5, y, F), 1.2, 1.36, z, z+.16, 28, MECH, STEEL, .02) for z in (1.5, 3., 4.5)]; P_(mc, [(X-e*1.5, y, F+6.), (X-e*1.5, y, F+9.6), (X-e*1.5-e*3., y, F+9.6), (X-e*4.5, y, C-1.)], .28, COPPER, low=False); show(mc, ('heat', 'loop', 'heat')[i], (X-e*1.5+e*1.27, y, F+1.7), (e, 0, 0), .7, .45)
    else:
        for i, y in enumerate((-418., -411.5)):                                               # flywheels: they carry the pumps through a power cut
            fx = X-e*3.; solid(mc, (fx-1.1, y-2.9, F), (fx+1.1, y+2.9, F+.5), PAINT, YEL, .04); [solid(mc, (fx+k-.12, y-.6, F+.5), (fx+k+.12, y+.6, F+3.6), HULL, GREY, .04) for k in (-.9, .9)]; w = proto(f'Wheel{e}{i}'); m = M.Rotation(math.pi/2, 4, 'Y'); w.mat(m); lathe(w, (0, 0, -.45), [(2.1, 0), (2.5, 0), (2.5, .9), (2.1, .9)], 40, PAINT, DRED, False); lathe(w, (0, 0, -.45), [(2.1, .9), (2.1, 0)], 40, PAINT, shade(DRED, .7), False); lathe(w, (0, 0, -.8), [(0, 0), (.4, 0), (.4, 1.6), (0, 1.6)], 20, MECH, STEEL, False); w.mat(M())
            [obox(w, V((0, 1.25*math.cos(t), 1.25*math.sin(t))), V((1, 0, 0)), V((0, math.cos(t), math.sin(t))), V((0, -math.sin(t), math.cos(t))), .18, .9, .16, PAINT, DRED) for t in [math.pi*2*j/6 for j in range(6)]]; ITEMS.append((f'Spin_X_{13+5*i}_Wheel{"PS"[e > 0]}{i}', w, M.Translation((fx, y, F+3.2)))); box(col, (fx, y, F+2.8), (2.2, 5.4, 5.6)); [rail(mc, (fx+k*1.6, y-3., F), (fx+k*1.6, y+3., F)) for k in (-1, 1)]
        post(pr, X-e*3., -406.6, NORTHW, 2.6, 1., [('FLYWHEELS', .3, .2), ('NOT A FAIRGROUND RIDE', .16, -.1, YEL), ('RECORD: 0.4 SECONDS', .13, -.32)], 1.35, DRED)
    for i, y in enumerate((-421.4, -418., -414.6, -411.2)):                                   # switch cabinets under the gallery
        solid(mc, (min(e*41.9, e*43.2), y-1.5, F), (max(e*41.9, e*43.2), y+1.5, F+2.3), HULL, CREAM, .03); show(mc, ('power', 'vibes', 'reactor', 'jobs')[i], (e*41.88, y+.5, F+1.6), (-e, 0, 0), .9, .55); [box(mc, (e*41.88, y-.4-.16*q, F+1.75), (.04, .09, .09), (GREEN, GREEN, RED, BAY)[(q+i) % 4]) for q in range(4)]; box(mc, (e*41.88, y-.6, F+1.1), (.03, .8, .4), PAINT, YEL); text(mc, 'DANGER', .13, (e*41.862, y-.6, F+1.1), (0, -e, 0), UP, PAINT, BLK, 2)
    for i in range(5): x = e*(13.5+i*1.0); cyl(mc, (x, YB-1.5, F), (x, YB-1.5, F+2.6), .36, None, 18, PAINT, (DRED, LAG)[i % 2]); lathe(mc, (x, YB-1.5, F+2.6), [(.36, 0), (.22, .25), (.1, .3), (.1, .5), (0, .5)], 16, PAINT, STEEL)
    box(col, (e*15.5, YB-1.5, F+1.4), (5., .8, 2.8)); box(mc, (e*15.5, YB-1.5, F+1.6), (5.2, .8, .08), PAINT, YEL)
for i, (dz, r, c) in enumerate(((1.7, .34, COPPER), (2.5, .26, LAG), (3.1, .16, DRED))): [P_(mc, [(e*3.6 if UP_ else e*1.5, YB-3.4-1.*i, C-dz), (e*42., YB-3.4-1.*i, C-dz), (e*42., YA+1.4+i, C-dz)], r, c, low=False) for e in (-1, 1)]

# ================================================================== GALLERY
def deck(x0, y0, x1, y1, z=G, t=.16): solid(gal, (min(x0, x1), y0, z-t), (max(x0, x1), y1, z), FLOOR, STEEL)
YF0, YF1 = -391.6, -389.1; XI, XO = 40.4, 42.9; YE = -421.; n_ = round((G-F)/.2)*.25; YS = -399.; YL = YS-n_; PX, PYY = 7., -394.1 if UP_ else -395.4
deck(-XO, YF0, XO, YF1); deck(-PX, PYY, PX, YF0); WX = halls.SHIELD['x']
if UP_: deck(WX-1.15, YF1, WX+1.15, YB); [rail(gal, (WX+k*1.12, YF1, G), (WX+k*1.12, YB-.42, G)) for k in (-1, 1)]      # to the shield tank
for e in (-1, 1):
    deck(e*XI, YE, e*XO, YF0); deck(e*38.7, YL-1.5, e*XI, YL); flight(gal, *sorted((e*38.8, e*40.25)), YS, YL, F, G)
    rail(gal, (e*XI, YF0, G), (e*XI, YL, G)); rail(gal, (e*XI, YL-1.5, G), (e*XI, YE, G)); deck(e*XO, RY-1.2, e*HX, RY+1.2); [rail(gal, (e*(XO-.05), a, G), (e*(XO-.05), b, G)) for a, b in ((YE, RY-1.15), (RY+1.15, YF1))]; [rail(gal, (e*(XO-.05), RY+k*1.15, G), (e*(HX-.45), RY+k*1.15, G)) for k in (-1, 1)]; rail(gal, (e*XI, YE+.05, G), (e*XO, YE+.05, G)); rail(gal, (e*38.75, YL-1.5, G), (e*38.75, YL, G)); rail(gal, (e*38.75, YL-1.45, G), (e*XI, YL-1.45, G)); rail(gal, (e*PX, YF0+.05, G), (e*XI, YF0+.05, G)); rail(gal, (e*(PX-.05), PYY, G), (e*(PX-.05), YF0, G)); [rail(gal, (a, YF1-.05, G), (b, YF1-.05, G)) for a, b in (((0, WX-1.15), (WX+1.15, XO)) if UP_ and e > 0 else ((0, e*XO),))]
    for x in (12, 20, 28, 36): box(gal, (e*x, (YB+YF0)/2, G-.4), (.16, YB-YF0, .45), HULL, TEAM); obox(gal, V((e*x, YB-1.1, G-1.4)), V((0, .7, -.7)).normalized(), V((1, 0, 0)), V((0, .7, .7)).normalized(), 1.35, .07, .1, HULL, TEAM)
    for y in (-419.5, -413.5, -401.5, -396.): box(gal, (e*(HX+XI)/2, y, G-.4), (HX-XI, .16, .45), HULL, TEAM)
    for x, y in ((38.95, YL-1.3), (38.95, YL-.2)): solid(gal, (e*x-.1, y-.1, F), (e*x+.1, y+.1, G-.16), PAINT, TEAM)
    sign(gal, (e*(HX), -399.8, F+3.2), (-e, 0, 0), 2.8, .8, [('GALLERY UP', .3, .14), (f'{round((G-F)/.2)} STEPS.  HOLD THE RAIL, NOT THE PIPE', .13, -.2, YEL)], GO)
    for y in (YF0+.3,): solid(gal, (e*(PX-.4)-.12, PYY+.2, F), (e*(PX-.4)+.12, PYY+.44, G-.16), PAINT, TEAM)
rail(gal, (-PX, PYY+.05, G), (PX, PYY+.05, G))
def desk(s, c):
    """the pump driver's desk; the driver looks towards +y in its own axes"""
    box(s, (0, .25, .45), (6., .7, .9), HULL, CREAM, .03); box(c, (0, .25, .5), (6., .8, 1.)); obox(s, V((0, .15, .98)), V((1, 0, 0)), V((0, .94, .34)).normalized(), V((0, -.34, .94)).normalized(), 3., .42, .05, PAINT, GREY)
    for i, n in enumerate(('turbine', 'vibes', 'loop', 'alarms', 'power')): display(s, n, V((-2.35+1.17*i, .48, 1.42)), (1, 0, 0), UP, .95, .5, 5, .03)
    keys(s, V((0, .05, 1.0)), (1, 0, 0), V((0, .94, .34)).normalized(), 5.2, .4, 52, 4)
    for e in (-1, 1): box(s, (e*.5, -.12, 1.05), (.12, .3, .06), PAINT, BLK); cyl(s, (e*.5, -.12, 1.05), (e*.5, -.22, 1.4), .025, None, 6, MECH, STEEL); cabin.blob(s, (e*.5, -.23, 1.43), (.07, .07, .07), PAINT, DRED, 1, 10)
    text(s, 'FAST', .1, (.75, -.1, 1.02), (1, 0, 0), (0, 1, .3), PAINT, WHT, 2); text(s, 'FASTER', .1, (-.85, -.1, 1.02), (1, 0, 0), (0, 1, .3), PAINT, WHT, 2)
put(0, PYY+.75, G, math.pi, desk)
def chair(s, c): cyl(s, (0, 0, 0), (0, 0, .04), .3, None, 16, PAINT, BLK); cyl(s, (0, 0, .04), (0, 0, .45), .04, None, 8, MECH, STEEL); box(s, (0, 0, .5), (.55, .55, .1), CLOTH, TEAM2, .03); box(s, (0, -.26, .9), (.52, .09, .7), CLOTH, TEAM2, .03); box(c, (0, 0, .4), (.5, .5, .8))
[put(x, PYY+1.75, G, math.pi, chair) for x in (-1.6, 1.3)]; put(2.6, PYY+.85, G+1.02, .3, lambda s, c: cabin.mug(s, 0, 0, 0, YEL)) ; put(4.9, YF0+.6, G, 2.4, lambda s, c: cabin.cat(s, 0, 0, 0)); put(-5.2, YF0-.3, G, 0, lambda s, c: cabin.plant(s, 0, 0, 0, 1.3, R))
sign(sh, (0, YB, G+3.2), SOUTHW, 9., 2.2, [('UPPER ENGINE PLANT' if UP_ else 'LOWER ENGINE PLANT', .75, .5), ('ONE ENGINE, 31 PEOPLE, 6 OPINIONS' if UP_ else 'TWO PUMPS.  THEY DO NOT SPEAK', .34, -.25, YEL), ('DAYS SINCE THE LAST BANG:  3' if UP_ else 'DAYS SINCE THE LAST DRIP:  0', .28, -.75)], NAVY)
show(sh, 'ship', (7.6, YB, G+2.6), SOUTHW, 4., 2.); show(sh, 'turbine', (-7.6, YB, G+2.6), SOUTHW, 4., 2.)
for e in (-1, 1): sign(sh, (e*25., YB, F+3.4), SOUTHW, 5.4, 1.4, [('EAR DEFENDERS', .44, .2), ('WHAT?   EAR DEFENDERS!   WHAT?', .22, -.32, YEL)], DRED); [mach.defenders(sh, e*25.-2.+.8*i, YB-.14, F+2.3, (YEL, DRED, TEAM2)[i % 3]) for i in range(6)]; box(sh, (e*25., YB-.09, F+2.34), (5., .16, .05), PAINT, STEEL)
if UP_:                                                                                    # travelling crane with a hook
    cr = proto('Crane'); [box(cr, (e*1.2, 0, 0), (.5, 24., 1.1), PAINT, YEL, .03) for e in (-1, 1)]; [box(cr, (0, y, -.1), (3.4, .6, 1.2), PAINT, YEL, .03) for y in (-11.8, 11.8)]; box(cr, (0, 2., .8), (2.2, 2., .7), HULL, GREY, .04); [cyl(cr, (k*.3, 2., .5), (k*.3, 2., -2.6), .03, None, 6, MECH, STEEL) for k in (-1, 1)]; box(cr, (0, 2., -2.8), (.9, .5, .6), PAINT, BLK, .04); stores.torus(cr, (0, 2., -3.4), (1, 0, 0), UP, .3, .07, YEL, 18, 8); text(cr, '40 T', .6, (1.462, -5, 0), (0, 1, 0), UP, PAINT, BLK, 2); text(cr, '40 T', .6, (-1.462, -5, 0), (0, -1, 0), UP, PAINT, BLK, 2); ITEMS.append(('Slide_X_1_1200_Crane', cr, M.Translation((0, -405., C-5.))))
    for y in (-416.7, -393.3): box(sh, (0, y, C-5.75), (36., .35, .4), HULL, GREY); [box(sh, (x, y, C-3.2), (.3, .3, 4.8), HULL, GREY) for x in (-17.8, 17.8)]
# ================================================================== LIFE
def bench(s, c): box(s, (0, 0, .43), (2.4, .5, .08), PAINT, WOOD, .02); [box(s, (e, 0, .2), (.08, .42, .4), PAINT, STEEL) for e in (-1, 1)]; box(c, (0, 0, .24), (2.4, .5, .48))
def workbench(s, c):
    box(s, (0, 0, .9), (3.4, .9, .08), PAINT, WOOD, .01); [box(s, (x, 0, .43), (.7, .8, .86), PAINT, DRED, .02) for x in (-1.3, 1.3)]; box(c, (0, 0, .47), (3.4, .9, .94)); box(s, (0, .44, 1.6), (3.4, .05, 1.2), PAINT, (.30, .34, .30))
    for i in range(9): x = -1.5+.36*i; L = .3+.06*(i % 5); box(s, (x, .40, 1.95-L/2), (.045, .02, L), MECH, STEEL); cyl(s, (x, .39, 1.95), (x, .41, 1.95), .05, None, 8, MECH, STEEL); cyl(s, (x, .39, 1.95-L), (x, .41, 1.95-L), .045, None, 8, MECH, STEEL)
    text(s, 'BORROWED: 9.  RETURNED: 9.  LIES: 1', .1, (0, .41, 1.14), (1, 0, 0), UP, PAINT, YEL, 2); cabin.mug(s, 1.4, -.1, .94, WHT); mach.radio(s, -1.3, .1, .94, 0); mach.helmet(s, .6, 0, .94, YEL)
if UP_:
    def match(s, c):
        box(s, (0, 0, .2), (1.4, 1.4, .4), PAINT, DRED, .03); box(c, (0, 0, 2.), (1.4, 1.4, 4.)); box(s, (0, 0, 1.95), (.16, .16, 3.1), PAINT, (.72, .56, .34)); cabin.blob(s, (0, 0, 3.6), (.2, .2, .3), PAINT, DRED, 1, 14); [box(s, (a*.66, b*.66, 2.2), (.06, .06, 3.6), PAINT, BRASS) for a in (-1, 1) for b in (-1, 1)]; box(s, (0, 0, 4.05), (1.42, 1.42, .1), PAINT, BRASS)
        for n in (EASTW, WESTW, NORTHW, SOUTHW): t = UP.cross(n); fc(s, [n*.66-t*.63+UP*.4, n*.66+t*.63+UP*.4, n*.66+t*.63+UP*4., n*.66-t*.63+UP*4.], n, GLASS, OFF); text(s, 'SPARE IGNITER', .15, n*.705+UP*.24, t, UP, PAINT, WHT, 2)
    put(11.5, -396.6, F, 0, match); post(pr, 14.3, -396.6, NORTHW, 2.4, 1., [('BREAK GLASS', .24, .22), ('IF BRENDA WILL NOT START', .15, -.06, YEL), ('ONE MATCH ONLY.  AIM', .15, -.3)], 1.3, DRED)
    def toast(s, c):
        box(s, (0, 0, .5), (1.1, .7, 1.), PAINT, STEEL, .06); [box(s, (0, y, 1.002), (.8, .1, .01), EMBER) for y in (-.15, .15)]; [box(s, (0, y, 1.1), (.55, .06, .4), PAINT, (.66, .42, .18), .02) for y in (-.15, .15)]; box(c, (0, 0, .6), (1.1, .7, 1.2)); text(s, 'PREHEATER 7', .11, (0, -.362, .6), (1, 0, 0), UP, PAINT, BLK, 2); text(s, 'NOT A TOASTER', .09, (0, -.362, .42), (1, 0, 0), UP, PAINT, DRED, 2)
    put(-12.4, -396.4, F, math.pi, toast); put(-14.6, -396.2, F, math.pi, bench); put(30.2, -390., F, 0, workbench); put(-30.4, -390., F, 0, workbench)
    put(-10.8, -399.8, F, .8, lambda s, c: mach.deckchair(s, 0, 0, 0)); put(-9.6, -398.6, F, 0, lambda s, c: pods.bucket(s, 0, 0, YEL)); [mach.cone(pr, x, y) for x, y in ((6.2, -412.6), (-6.2, -412.8), (6.4, -393.2))]
    sign(sh, (-13.6, YA, F+9.6), NORTHW, 6., 1.5, [('BRENDA IS ASLEEP', .42, .2), ('IF SHE WAKES, SO DO WE ALL', .26, -.35, YEL)], NAVY)
else:
    a, b = V((9.6, -396.4, F+2.35)), V((9.6, -410.4, F+2.35)); [cyl(pr, (9.6, y, F), (9.6, y, F+2.5), .05, None, 8, PAINT, STEEL) for y in (-396.4, -410.4)]; [box(col, (9.6, y, F+1.2), (.12, .12, 2.4)) for y in (-396.4, -410.4)]; cyl(pr, a, b, .012, None, 5, PAINT, WHT)
    for i, c in enumerate((WHT, ORANGE, YEL, TEAM2, PINK, WHT, NAVY, DRED)):                    # laundry in the warm air
        w = proto(f'Wash{i}'); o = .012; P = [(-.32, 0), (-.32, -.75), (.32, -.75), (.32, 0)] if i % 3 != 2 else [(-.16, 0), (-.16, -.95), (.16, -.95), (.16, 0)]
        for e in (-1, 1):
            f = [V((e*o, y, z)) for y, z in P]; w.face(f if e > 0 else f[::-1], CLOTH, c)
            if i % 3 != 2: [w.face((g if (g[1]-g[0]).cross(g[2]-g[0]).x*e > 0 else g[::-1]), CLOTH, c) for k in (-1, 1) for g in [[V((e*o, k*.32, 0)), V((e*o, k*.58, -.25)), V((e*o, k*.48, -.36)), V((e*o, k*.32, -.24))]]]
        ITEMS.append((f'Swing_Z_{6+i % 4}_{7+i % 3*2}_Wash{i}', w, M.Translation((9.6, -397.6-1.6*i, F+2.34))))
    post(pr, 13.2, -396.4, NORTHW, 1.9, 1., [('LAUNDRY', .28, .2), ('DRY IN 9 MINUTES', .15, -.08, YEL), ('SMELLS OF ENGINE FOR LIFE', .12, -.3)], 1.3)
    def urn(s, c): box(s, (0, 0, .45), (1.8, .7, .9), PAINT, WOOD, .02); box(c, (0, 0, .5), (1.8, .7, 1.)); lathe(s, (-.4, 0, .9), [(.26, 0), (.3, .1), (.3, .6), (.2, .72), (.05, .8), (0, .8)], 24, PAINT, COPPER); cyl(s, (-.4, -.3, 1.05), (-.4, -.42, 1.05), .02, None, 8, MECH, BRASS); [cabin.mug(s, .1+.2*i, -.1+.12*(i % 2), .9, k) for i, k in enumerate((WHT, YEL, DRED, TEAM2))]; text(s, 'COOLANT', .13, (-.4, -.356, .66), (1, 0, 0), UP, PAINT, WHT, 2); text(s, '(TEA)', .11, (-.4, -.356, .5), (1, 0, 0), UP, PAINT, YEL, 2)
    put(-11.6, -389.8, F, 0, urn); put(-10.2, -396.8, F, math.pi, bench); put(30.2, -390., F, 0, workbench); put(-30.4, -390., F, 0, workbench); put(-10.8, -404., F, 1.2, lambda s, c: mach.deckchair(s, 0, 0, 0))
    q = random.Random(6); [put(x, y, F, 0, lambda s, c: pods.bucket(s, 0, 0, (YEL, TEAM2, DRED)[int(abs(x)) % 3])) for x, y in ((12.4, -413.5), (-12.6, -412.), (21.6, -417.5), (-22.4, -395.5), (-8.6, -412.4), (24.6, -396.))]
    for x, y in ((12.4, -413.5), (-12.6, -412.), (-8.6, -412.4)): dr = proto(f'Drip{x}'); cabin.blob(dr, (0, 0, 0), (.025, .025, .045), WATER, OFF, 1, 8); ITEMS.append((f'Slide_Y_17_130_Drip{int(abs(x)*10)}', dr, M.Translation((x, y, F+1.7))))
SOCK += [(f'Light_Bay_{i}', V((x, y, C-2.6))) for i, (x, y) in enumerate(((-32, -399), (-14, -412), (14, -412), (32, -399), (-31, -416), (31, -416), (0, -394)))]+[('Light_Room_Desk', V((0, PYY+2., G+2.6)))]+[(f'Light_Room_Under{e}', V((e*40.6, -412, F+3.6))) for e in (-1, 1)]+[(f'Light_Room_Door{e}', V((e*9.2, -420, F+4.2))) for e in (-1, 1)]

if not UP_:
    # ------------------------------------------------------------ two hatches in the floor, down to the cold space under the cistern (A-296B, build_under.py). They stand open while somebody is below
    import carve; U = halls.UNDER; h0, h1 = U['hatch']
    for e in (-1, 1):
        x = e*U['x']; [carve.cut(s, M(), (x-.5, h0, F-.4), (x+.5, h1, F+.3)) for s in (sh, col)]; m = (h0+h1)/2; L = h1-h0
        [fc(sh, [(x+k*.5, h0, F-.3), (x+k*.5, h1, F-.3), (x+k*.5, h1, F), (x+k*.5, h0, F)], (-k, 0, 0), PAINT, YEL, True) for k in (-1, 1)]; [fc(sh, [(x-.5, y, F-.3), (x+.5, y, F-.3), (x+.5, y, F), (x-.5, y, F)], (0, k, 0), PAINT, YEL, True) for y, k in ((h0, 1), (h1, -1))]
        for k in (-1, 1):                                                                  # leaves, folded up: half a metre each; springs, rubber, then the posts with the chain
            solid(pr, (x+k*.52, h0+.02, F), (x+k*.60, h1-.02, F+.50), HULL, YEL, .01); box(pr, (x+k*.515, m, F+.25), (.012, L-.3, .34), MECH, GUN); [box(pr, (x+k*.608, h0+.3+.4*i, F+.25), (.012, .2, .5), PAINT, BLK) for i in range(9)]
            for i in range(5): cyl(pr, (x+k*.74, h0+L*i/4, F), (x+k*.74, h0+L*i/4, F+1.07), .03, None, 8, PAINT, (YEL, BLK)[i % 2])
            for i in range(4):
                for j in range(8): f = lambda t: F+1.0-.16*4*t*(1-t); a, b = j/8, (j+1)/8; cyl(pr, (x+k*.74, h0+L*(i+a)/4, f(a)), (x+k*.74, h0+L*(i+b)/4, f(b)), .012, None, 5, MECH, STEEL, False)
            fc(col, [(x+k*.74, h0, F), (x+k*.74, h1, F), (x+k*.74, h1, F+1.1), (x+k*.74, h0, F+1.1)], (k, 0, 0), HULL, OFF); fc(col, [(x+k*.74, h0, F), (x+k*.74, h1, F), (x+k*.74, h1, F+1.1), (x+k*.74, h0, F+1.1)], (-k, 0, 0), HULL, OFF)
        rail(pr, (x-.74, h1+.06, F), (x+.74, h1+.06, F)); y = h1+.12; sign(pr, (x, y, F+1.42), SOUTHW, 1.7, .74, [('NITROGEN.  NO AIR', .15, .22, YEL), ('-44 TO -84 C EVERY DAY, WARMER WHEN THE LOOP RUNS', .055, .08), ('ENTRY ONLY WITH PERMIT, AIR MEASURED, NEVER ALONE', .055, -.02), ('COLD BURNS THE SKIN: GLOVES AND FACE COVER', .055, -.12), (f'HATCH HH-35-{1 if e > 0 else 2}', .06, -.26, YEL)], DRED); [cyl(pr, (x+k*.7, y+.03, F), (x+k*.7, y+.03, F+1.75), .03, None, 8, PAINT, STEEL) for k in (-1, 1)]
        # the attendant's place beside the hatch: gauge, permits with names and the count, telephone, fan with heater and its hose down the hatch
        bx = x+e*1.62; box(pr, (bx, h1-.5, F+.95), (.10, 1.5, 1.7), PAINT, NAVY, .02); box(col, (bx, h1-.5, F+.95), (.14, 1.5, 1.9)); d = V((-e, 0, 0)); o = V((bx-e*.055, 0, 0)); r_ = UP.cross(d); at = lambda u, z: o+V((0, h1-.5, F+z))+r_*u
        show(pr, 'life', at(-.38, 1.45), d, .56, .38); keys(pr, at(-.38, 1.13), r_, UP, .4, .1, 8, 2, .4); obox(pr, at(.32, 1.33), r_, UP, d, .26, .34, .012, PAINT, WHT)
        for t, z, q, c in (('PERMIT', 1.60, .07, DRED), ('DOWN BELOW:', 1.50, .05, BLK), ('LINDQVIST', 1.42, .045, NAVY), ('OYELARAN', 1.35, .045, NAVY), ('PENGUIN', 1.28, .045, NAVY), ('COUNT: 2', 1.18, .06, BLK), ('(HE LIVES THERE)', 1.09, .035, BLK)): text(pr, t, q, at(.32, z)+d*.016, r_, UP, PAINT, c, 2)
        obox(pr, at(-.5, .72), r_, UP, d, .09, .14, .06, PAINT, DRED, .01); text(pr, 'PHONE', .05, at(-.5, .92)+d*.014, r_, UP, PAINT, WHT, 2); obox(pr, at(.1, .72), r_, UP, d, .26, .16, .03, PAINT, YEL, .01); text(pr, 'KEY OF THE DOOR: ASK ME', .034, at(.1, .72)+d*.045, r_, UP, PAINT, BLK, 2)
        fx, fy = x+e*1.5, h0-.35; box(pr, (fx, fy, F+.45), (.7, .9, .7), PAINT, ORANGE, .04); box(col, (fx, fy, F+.45), (.7, .9, .9)); cyl(pr, (fx-e*.36, fy, F+.52), (fx-e*.42, fy, F+.52), .26, None, 18, MECH, BLK); text(pr, 'FAN', .12, (fx, fy-.456, F+.6), (1, 0, 0), UP, PAINT, WHT, 2); text(pr, 'FOUR HOURS FIRST', .05, (fx, fy-.456, F+.45), (1, 0, 0), UP, PAINT, WHT, 2)
        H_ = [V(p) for p in ((fx, fy+.45, F+.45), (fx, fy+.9, F+.40), (fx-e*.2, fy+1.5, F+.95), (x+e*.62, fy+1.7, F+.80), (x+e*.40, fy+1.75, F+.35), (x+e*.36, fy+1.8, F-.9))]; [cyl(pr, a, b, .13, None, 10, CLOTH, YEL, False) for a, b in zip(H_, H_[1:])]
import escape; escape.fit('plant_'+KIND.lower(), [sh, mc, gal, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
mc.fine = gal.fine = pr.fine = (0, 0); sh.fine = (22, 6); root = add('EnginePlant'+KIND, None); obs = [add(s.name+'_'+KIND, mesh(s), root) for s in (sh, mc, gal, pr)]; made = []
for n, s, m in ITEMS: made.append(add(n+'_'+KIND, mesh(s), root, m))
for n, p in SOCK: add(f'Socket_{n}_{KIND}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; lo = KIND.lower(); vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, made, 8, 36, .36)
print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_plant_{lo}.glb', vis, export_tangents=True)
croot = add('PlantCollisionRoot'+KIND, None); cs = [croot, add('PlantCollision'+KIND, mesh(col, True), croot)]; export(f'{OUT}/interior_plant_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='engine_plant_'+lo, label='Upper engine plant' if UP_ else 'Lower engine plant', file=f'interior_plant_{lo}.glb', collider=f'interior_plant_{lo}_collider.glb', min=[-HX-2.4, F, -YB], max=[HX+2.4, C, -YA], lights=[]), open(f'{OUT}/hall_plant_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 3000 if 'Bay' in n else 200; l.color = (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E, U = F+1.7, G+1.7; VW = {'enter': ((7.4, -420, E), (20, -405, F+5), 13), 'enterp': ((-7.4, -420, E), (-22, -405, F+5), 13), 'desk': ((3.4, -390.2, U), (-1, -410, F+5), 13), 'side': ((41.6, -393, U), (10, -412, F+5), 13), 'back': ((-41.6, -419, U), (0, -398, F+4), 13), 'front': ((18, -391, E), (0, -396, F+5), 13), 'aft': ((14, -402, E), (4, -424, F+6), 13), 'aftp': ((-13, -400, E), (-14, -424, F+9), 13), 'out': ((38, -392, E), (36, -420, F+3), 13), 'mid': ((9, -392, E), (0, -405, F+2), 13), 'props': ((12.6, -392.2, E), (12, -398, F+1.5), 14), 'propsp': ((-12.6, -392.2, E), (-12, -398, F+1), 14), 'wall': ((14, -399, U-3), (4, -388, G+2), 14), 'under': ((29, -400, E), (42, -414, F+1.5), 14), 'flat': ((25, -396, E), (31, -416, F+3), 14)}
    VW.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/ep_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
