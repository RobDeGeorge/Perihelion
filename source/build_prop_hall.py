"""One propellant hall, 88 m long, up to 38 m wide and 72 m high, between the heat exchanger hall and the hull. SIDE=S or P. Same origin, axes and deck grid as the shell.
Three upright tanks of liquid hydrogen on legs, walkways round them on deck 23 (the way in) and deck 17, pumps on the floor, deck 32. To port the smallest tank is empty and can be walked into.
Writes interior_prop_<s|p>.glb, its collider and hall_prop_<s|p>.json.   usage: SIDE=S python build_prop_hall.py <texdir> <outdir> 0 [render_dir [views [quick]]]
Everything is modelled to starboard; to port the sections carry a mirror, and txt() keeps writing readable."""
from hall_kit import *
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.ops import unary_union
from mathutils.geometry import tessellate_polygon
import os, json, halls, mach, cabin, stores, pods, escape
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; MX = M.Scale(sx, 4, (1, 0, 0)); ONE = sx > 0
H = halls.PROP; X0, YA, YB, F, C, WX = (H[k] for k in ('x0', 'y0', 'y1', 'floor', 'top', 'way_x')); O_ = [tuple(p) for p in H['outer']]; OUT_ = Polygon(O_); TK = H['tanks']; L0, L1, M0, M1, SA, SB = H['stair']; TOP = H['walk'][1]
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); LAG = (.66, .67, .64); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SNOW = (.80, .86, .92); ICE = (.50, .70, .82); SKYB = (.12, .32, .50); PLUM = (.34, .12, .26); COAL = (.03, .03, .035)
TEAM, TEAM2 = ((.70, .24, .04), (.80, .52, .10)) if ONE else ((.10, .30, .40), (.22, .50, .58))
NAMES = ('BIG JOAN', 'MIDDLE JOAN', 'LITTLE JOAN') if ONE else ('HENRY I', 'HENRY II', 'HENRY III'); EMPTY = None if ONE else 2
sh, tk, wk, pr = [Sec('Prop_'+n) for n in ('Shell', 'Tanks', 'Works', 'Props')]; ITEMS = []; SOCK = []; R.seed(71 if ONE else 72)
for s in (sh, tk, wk, pr, col): s.mat(MX)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); W = lambda x, y, z=0.: V((sx*x, y, z)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def txt(s, t, size, o, right, c=WHT, up=UP, res=2): f = s.flip; s.flip = False; text(s, t, size, o, V(right)*sx, up, PAINT, c, res); s.flip = f
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n (any level direction); lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: f = s.flip; s.flip = False; text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r*sx, UP, PAINT, c[0] if c else fg, 2); s.flip = f
def show(s, name, o, n, w, h): r = UP.cross(V(n)); display(s, name, V(o), r, UP, w, h, 6, .04)
def put(x, y, z, a, fn, s=None): place(s or pr, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z'), fn)      # not mirrored, so writing stays readable
def item(name, s, x, y, z, a=0.): ITEMS.append((name, s, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z')))
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .05]

# ================================================================== SHELL
LV = [(F, .3, MECH, (.12, .12, .13)), (F+1., .3, PAINT, YEL), (F+1.3, .12, HULL, shade(LAG, .8)), (F+10, .12, HULL, None), (-3, .12, PAINT, TEAM), (-1.6, .12, HULL, CREAM), (12, .12, HULL, shade(CREAM, .85)), (22.4, .12, PAINT, TEAM), (23.6, .12, HULL, shade(OFF, .6)), (C, .12, HULL, OFF)]
for (ax, ay), (bx_, by) in zip(O_, O_[1:]+O_[:1]):
    a, b = V((ax, ay, 0)), V((bx_, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = max(1, round(L/5.5)); at = lambda u, d, z: a+t*u+n*d+UP*z
    for i in range(m):
        u0, u1 = L*i/m, L*(i+1)/m; q = R.uniform(.93, 1.05)
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            k = max(1, round((z1-z0)/6)); c = c or shade(LAG, .92)
            for j in range(k): za, zb = lerp(z0, z1, j/k), lerp(z0, z1, (j+1)/k); fc(sh, [at(u0, d0, za), at(u1, d0, za), at(u1, d0, zb), at(u0, d0, zb)], n, mat, shade(c, q*R.uniform(.97, 1.03)))
            if d0 > d1: fc(sh, [at(u0, d0, z1), at(u1, d0, z1), at(u1, d1, z1), at(u0, d1, z1)], UP, mat, c)
        o = at(u0, 0, 0); hull = not (abs(ax-X0) < .1 and abs(bx_-X0) < .1); aft = abs(ay-YA) < .1 and abs(by-YA) < .1
        if i and not aft and (hull or i % 2 and not SA-2 < o.y < SB+2): d = .7 if hull else .45; obox(sh, at(u0, 0, F), t, n, UP, .3, d, C-F, HULL, GREY); [obox(sh, at(u0, d, zz), t, UP, n, .09, 1.6, .04, BAY, OFF) for zz in (F+7, -10, 5.5, 17, 29)]; obox(sh, at(u0, d, F+1.3), t, UP, n, .2, 1.1, .03, PAINT, YEL); obox(col, at(u0, 0, F), t, n, UP, .3, d, C-F, HULL, OFF)
    for z in (-27, -18, -9, 6, 15, 30): obox(sh, at(L/2, .1, z), t, UP, n, L/2, .16, .3, HULL, shade(GREY, .9))
    for z0, z1 in ((F, 0), (0, 2.6), (2.6, C)): fc(col, [at(0, .02, z0), at(L, .02, z0), at(L, .02, z1), at(0, .02, z1)], n, HULL, OFF)
def cells(d):
    x = X0
    while x < 81:
        y = YA
        while y < YB: yield from polys(OUT_.intersection(rect(x, y, x+d, y+d))); y += d
        x += d
for q in cells(4.4): P = list(q.exterior.coords)[:-1]; fc(sh, [(*p, F) for p in P], UP, FLOOR, shade((.44, .45, .47), R.uniform(.88, 1.04))) if len(P) == 4 else [fc(sh, [(*P[i], F) for i in t_], UP, FLOOR, (.44, .45, .47)) for t_ in tessellate_polygon([[V((*p, 0)) for p in P]])]
for q in cells(4.4): P = list(q.exterior.coords)[:-1]; c = shade(STEEL, R.uniform(.42, .6)); [fc(sh, [(*P[i], C) for i in t_], -UP, HULL, c) for t_ in tessellate_polygon([[V((*p, 0)) for p in P]])]
for z, n in ((F, UP), (C, -UP)): fc(col, [(*p, z) for p in O_], n, HULL, OFF)
def xo(y): return OUT_.intersection(LineString([(X0-1, y), (99, y)])).bounds[2]
LAMPS = [-296., -288., -280., -272., -264., -256., -248., -240., -232.]
for i, y in enumerate(LAMPS):                                                              # roof beams and lamps
    x1 = xo(y)
    for z in (C-.4, C-2.6): box(sh, ((X0+x1)/2, y, z), (x1-X0, .55, .32), HULL, GREY)
    n = max(4, round((x1-X0)/2.7))
    for q in range(n): u, v = lerp(X0, x1, q/n), lerp(X0, x1, (q+1)/n); cyl(sh, (u, y, C-2.5 if q % 2 else C-.5), (v, y, C-.5 if q % 2 else C-2.5), .1, None, 5, HULL, GREY, False)
    for x in (47, 60, 72):
        if x+3 < xo(min(y+4, YB)): box(sh, (x, y+4, C-.5), (4.6, .9, .4), HULL, (.12, .12, .13), .06); box(sh, (x, y+4, C-.72), (4.3, .66, .06), WHITE)

# ================================================================== TANKS
def dome(r, t, e, n=10): return [(r*math.cos(math.pi/2*i/n), e*(t+r*.5*math.sin(math.pi/2*i/n))) for i in range(n+1)]
VOL = lambda r, t: math.pi*r*r*2*t+4/3*math.pi*r*r*r*.5; TONS = [round(VOL(r-.35, t)*.071/10)*10 for _, _, r, t in TK]; print('tonnes', TONS)
AT = lambda i, a, d=0.: V((TK[i][0]+(TK[i][2]+d)*math.cos(a), TK[i][1]+(TK[i][2]+d)*math.sin(a), 0))
def big(s, words, size, i, a, z, c, d=.03, up=False):
    """painted letters that follow the round of the tank; words centred on the angle a"""
    r = TK[i][2]+d; adv = size*.80
    for k, ch in enumerate(words):
        if ch == ' ': continue
        if up: b = a; zz = z+(len(words)/2-k-.5)*size*1.18
        else: b = a+(k-(len(words)-1)/2)*adv/r*sx; zz = z
        e = V((math.cos(b), math.sin(b), 0)); t = V((-e.y, e.x, 0)); f = s.flip; s.flip = False; text(s, ch, size, AT(i, b, d)+UP*zz, t*sx, UP, PAINT, c, 3); s.flip = f
N_ = 72
def band(s, i, z0, z1, mat, c, d=0., n=N_, inside=False, skip=None):
    x, y, r, _ = TK[i]; r += d
    for k in range(n):
        a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n
        if skip and skip((a+b)/2): continue
        p = [(x+r*math.cos(a), y+r*math.sin(a)), (x+r*math.cos(b), y+r*math.sin(b))]; q = [(*p[0], z0), (*p[1], z0), (*p[1], z1), (*p[0], z1)]; m = V((math.cos((a+b)/2), math.sin((a+b)/2), 0)); fc(s, q, -m if inside else m, mat, c)
HAT = -math.pi/2                                                                           # where the way into the empty tank is, seen from its middle: aft
WHITE_ = (.74, .75, .74)
for i, (x, y, r, t) in enumerate(TK):
    op = (lambda a: abs((a-HAT+math.pi) % (2*math.pi)-math.pi) < .9/r) if i == EMPTY else None
    zs = [-t+2*t*k/round(t/3) for k in range(round(t/3)+1)]
    if op: zs = sorted({*zs, 0., 2.4})
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        c = shade(WHITE_, R.uniform(.94, 1.03)); c = TEAM if abs((z0+z1)/2-(t-4)) < 1.6 else c; band(tk, i, z0, z1, HULL, c, 0., N_, False, op if op and z0 >= 0 and z1 <= 2.4 else None)
    lathe(tk, (x, y, 0), dome(r, t, 1), N_, HULL, shade(WHITE_, .97), True); lathe(tk, (x, y, 0), dome(r, t, -1)[::-1], N_, HULL, shade(WHITE_, .8), True)
    for z in [-t+6*k for k in range(int(2*t//6)+1)]+[t]:                                   # hoops
        if abs(z) > 1: ring(tk, (x, y, 0), r+.005, r+.16, z-.12, z+.12, N_, HULL, shade(LAG, .8), .03)
    ring(tk, (x, y, 0), r-.9, r+.45, -t-.9, -t-.1, N_, HULL, TEAM, .06); K = 2*round(r*.55)      # the ring the tank sits in, and its legs
    for k in range(K):
        a = 2*math.pi*(k+.5)/K; q = AT(i, a, -.2); cyl(tk, q+UP*F, q+UP*(-t-.9), .62, None, 18, HULL, CREAM); cyl(tk, q+UP*F, q+UP*(F+.25), 1.0, None, 18, MECH, GUN); cyl(tk, q+UP*(F+1.1), q+UP*(F+1.9), .635, None, 18, PAINT, YEL); cyl(col, q+UP*F, q+UP*(-t-.9), .64, None, 8); q2 = AT(i, 2*math.pi*(k+1.5)/K, -.2)
        k % 2 or [cyl(tk, q+UP*za, q2+UP*zb, .14, None, 8, HULL, GREY, False) for za, zb in ((F+4.2, -t-1.2),)]
    if i != EMPTY: cyl(col, (x, y, -t-2), (x, y, t), r+.05, None, 24); lathe(col, (x, y, 0), [(r+.05, t), (r*.72, t+r*.35), (0, t+r*.5)], 24)
    lathe(tk, (x, y, 0), [(1.5, t+r*.5-.25), (1.5, t+r*.5+.5), (1.2, t+r*.5+.6), (0, t+r*.5+.6)], 28, MECH, STEEL, False); lathe(tk, (x, y, 0), [(1.3, -t-r*.5-.7), (1.6, -t-r*.5-.6), (1.6, -t-r*.5+.3)], 28, MECH, STEEL, False)
    aa = math.pi                                                                           # name, level gauge
    big(tk, NAMES[i], (3.4, 2.8, 1.9)[i], i, aa, 8.6, TEAM); big(tk, NAMES[i], (3.4, 2.8, 1.9)[i], i, aa, -14, TEAM)
    big(tk, 'LIQUID HYDROGEN', (1.1, .95, .62)[i], i, aa, 5.9, NAVY); big(tk, 'MINUS 253', (1.1, .95, .62)[i], i, aa, -17, NAVY)
    if i == 0: big(tk, NAMES[0], 3., 0, -math.pi/2, 9., TEAM); big(tk, 'LIQUID HYDROGEN', .8, 0, -math.pi/2, 6.6, NAVY)
    for z in (TOP-.5, -.5): ring(tk, (x, y, 0), r+.02, r+.09, z-.1, z+.02, N_, WHITE, OFF, .01)      # a line of light under each walkway
    g = {0: math.pi*1.27, 1: math.pi*.80, 2: math.pi*.72}[i]; e = V((math.cos(g), math.sin(g), 0)); q = AT(i, g, .3); lv = 0. if i == EMPTY else (.61, .58, .64)[i]
    cyl(tk, q+UP*-t, q+UP*t, .17, None, 14, GLASS, OFF, False); lv and cyl(tk, q+UP*-t, q+UP*(-t+2*t*lv), .13, None, 12, BAY, OFF, False); cyl(tk, q+UP*(-t+2*t*lv), q+UP*(-t+2*t*lv+.4), .15, None, 14, RED, OFF)
    for k in range(int(2*t)//2+1): z = -t+2*k; T_ = V((-e.y, e.x, 0)); obox(tk, AT(i, g, .02)+T_*.45+UP*z, T_, UP, e, .16 if k % 5 else .3, .05, .02, PAINT, COAL)
def pct(i): return '0%' if i == EMPTY else ('61%', '58%', '64%')[i]

# feed and vent pipes
XH = 43.2; ZH = -29.5
for i, (x, y, r, t) in enumerate(TK):
    zb = -t-r*.5-.7; pipe(wk, [(x, y, zb), (x, y, F+2.2)], .75, LAG); lathe(wk, (x, y, F), [(1.6, .02), (1.6, .5), (1.0, .8), (.95, 2.3)], 28, MECH, GUN, False)
    pipe(wk, [(x-.6, y, F+1.5), (50.7 if i < 2 else 48.5, y, F+1.5)], .5, COPPER)
    pipe(wk, [(46.2 if i < 2 else 45.4, y, F+.0), (46.2 if i < 2 else 45.4, y, ZH), (XH, y, ZH)], .45, COPPER)
    zt = t+r*.5+.5; pipe(wk, [(x, y, zt), (x, y, C-1.4), (X0+.9, y, C-1.4)], .4, TEAM2)
pipe(wk, [(XH, YB+.2, ZH), (XH, YA+.1, ZH)], .7, LAG); pipe(wk, [(X0+.9, YB+.2, C-1.4), (X0+.9, YA+.1, C-1.4)], .4, TEAM2)
[obox(wk, V((X0+.12, yy, ZH-.9)), YV, UP, XV, .15, .12, 1.9, HULL, GREY) for yy in range(-296, -214, 8)]; txt(wk, 'TO THE ENGINES', .7, (XH+.72, -275, ZH), (0, 1, 0), NAVY)

# ================================================================== WALKWAYS
TY, TH, *TBOX = H['tie']; STOOLS = []
circ = lambda i, d: Point(TK[i][0], TK[i][1]).buffer(TK[i][2]+d, quad_segs=14)
WELL = rect(X0, SA-1.6, M1+.2, SB)                                                         # the stairs
def plat(g, z, skip, t=.24):
    """walkway of any outline: floor, soffit, edge and rails; skip(point) says where no rail stands"""
    for q in polys(g):
        rings = [list(q.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in q.interiors]; flat = [p for r_ in rings for p in r_]
        for tr in tessellate_polygon([[V((*p, 0)) for p in r_] for r_ in rings]):
            P = [flat[k] for k in tr]; fc(wk, [(*p, z) for p in P], UP, FLOOR, STEEL, True); fc(wk, [(*p, z-t) for p in P], -UP, HULL, GREY, True)
        for r_ in rings:
            for a, b in zip(r_, r_[1:]+r_[:1]):
                a, b = V((*a, z)), V((*b, z)); L = (b-a).length; m = (a+b)/2
                if L < .02: continue
                d = (b-a)/L; n = V((d.y, -d.x, 0)); n = -n if q.contains(Point(*(m+n*.02)[:2])) else n; fc(wk, [a, b, b-UP*t, a-UP*t], n, PAINT, YEL)
                if L > .15 and not skip(m): rail(wk, a-n*.05, b-n*.05)
def near(p, d=.36): return OUT_.exterior.distance(Point(p.x, p.y)) < d or any(abs(math.hypot(p.x-x, p.y-y)-r) < d for x, y, r, _ in TK)
BASE = unary_union([circ(0, 2.7), circ(1, 2.7), circ(2, 2.5), rect(X0, YA, 48.4, -224), rect(X0, YA, 81, -296.4), rect(47, -268, 55, -262)])
BASE = BASE.intersection(OUT_).buffer(-.5, join_style=2).buffer(.5, join_style=2).difference(unary_union([circ(k, .12) for k in range(3)])).simplify(.02)
G0 = BASE.difference(WELL); G1 = BASE.difference(WELL)
if EMPTY is not None: x, y, r, _ = TK[2]; G0 = unary_union([G0, rect(x-1.05, y-r-.4, x+1.05, y-r+.7), circ(2, -.32).difference(Point(x, y).buffer(1.7, quad_segs=6))])
plat(G0, 0., lambda p: near(p, .5) or (abs(p.y-SB) < .1 and p.x < M1+.3)); plat(G1, TOP, lambda p: near(p) or (abs(p.y-SB) < .1 and p.x < M1+.3))
rail(wk, (M0-.1, SB+.05, TOP), (M1+.15, SB+.05, TOP))
for z in (0., TOP):                                                                        # struts from the tanks and the walls
    for i, (x, y, r, t) in enumerate(TK):
        K = round(r*1.6)
        for k in range(K):
            a = 2*math.pi*(k+.5)/K; p, q = AT(i, a, 2.3), AT(i, a, .1)
            if OUT_.contains(Point(p.x, p.y)) and BASE.contains(Point(p.x, p.y)): 
                obox(wk, (p+q)/2-UP*.5+UP*z, (p-q).normalized(), V((-(p-q).y, (p-q).x, 0)).normalized(), UP, (p-q).length/2, .07, .24, HULL, TEAM)
                if z == 0 and min(abs(p.lerp(q, e/8).y-TY) for e in range(9)) < TH+.45: STOOLS.append((p, q))      # its brace would run into the lower box of the tie: the arm stands on the box instead
                else: cyl(wk, p+UP*(z-.3), q+UP*(z-2.6), .1, None, 6, PAINT, TEAM, False)
    for y in range(-292, -224, 8):
        if not SA-3 < y < SB+1: cyl(wk, (47.6, y, z-.3), (X0+.1, y, z-4), .14, None, 6, PAINT, TEAM, False)
JOKE = {-32: ('DECK 31', 'EIGHT FLIGHTS TO TEA'), -28: ('DECK 30', 'THE LIFT WAS A RUMOUR'), -24: ('DECK 29', 'BREATHE OUT'), -20: ('DECK 28', 'NOW IN'), -16: ('DECK 27', 'HALF WAY.  TO HALF WAY'), -12: ('DECK 26', 'KNEES ARE A CHOICE'), -8: ('DECK 25', 'NEARLY WHERE YOU WERE'), -4: ('DECK 24', 'ONE MORE'), 4: ('DECK 22', 'STILL FUEL'), 8: ('DECK 21', 'ALSO FUEL'), 12: ('DECK 20', 'SPOILER: FUEL'), 16: ('DECK 19', 'YOU CAN SEE THE FUEL FROM HERE'), 20: ('DECK 18', 'ONE MORE')}
for i in range(15):
    z0, z1 = F+4.*i, F+4.*(i+1); up = i % 2 == 0; flight(wk, *((L0, L1) if up else (M0, M1)), *((SA, SB) if up else (SB, SA)), z0, z1)
    if z1 in (0., TOP): continue
    y0, y1 = (SB, SB+1.6) if up else (SA-1.6, SA); solid(wk, (L0-.1, y0, z1-.2), (M1+.1, y1, z1), HULL, GREY); quad(wk, L0-.1, y0, M1+.1, y1, z1+.006, FLOOR, STEEL); yo = y1 if up else y0
    rail(wk, (L0-.05, yo, z1), (M1+.05, yo, z1)); rail(wk, (M1+.05, y0, z1), (M1+.05, y1, z1)); a_, b_ = JOKE[round(z1)]; sign(wk, (X0+.14, (y0+y1)/2, z1+1.75), XV, 1.5, .62, [(a_, .24, .1), (b_, .1, -.17, YEL)], TEAM if not ONE else NAVY)
for y in (SA-1.75, SB+1.75):
    for x in (M1+.25,): [solid(wk, (x-.14, y-.14, a), (x+.14, y+.14, b), HULL, TEAM) for a, b in ((F, -.25), (.02, TOP-.25))]

# the way in, from the hot bay
k = XV*.96; h = UP*2.6; a, b = V((WX, -304, 0)), V((WX, YA, 0))
fc(sh, [a-k, b-k, b+k, a+k], UP, FLOOR, STEEL, True); fc(sh, [a-k+h, b-k+h, b+k+h, a+k+h], -UP, HULL, GREY); fc(col, [a-k+h, b-k+h, b+k+h, a+k+h], -UP, HULL, GREY); box(sh, (WX, -302, 2.57), (.3, 2.4, .05), WHITE)
for g in (-1, 1):
    q = k*g; fc(sh, [a+q, b+q, b+q+UP*1.2, a+q+UP*1.2], -XV*g, PAINT, TEAM); fc(sh, [a+q+UP*1.2, b+q+UP*1.2, b+q+h, a+q+h], -XV*g, HULL, CREAM); fc(col, [a+q, b+q, b+q+h, a+q+h], -XV*g, HULL, OFF); solid(sh, (WX+g*.96, YA, 0), (WX+g*1.3, YA+.4, 2.9), PAINT, YEL)
solid(sh, (WX-.96, YA, 2.6), (WX+.96, YA+.4, 2.9), PAINT, YEL); sign(sh, (WX, YA+.2, 3.4), YV, 4.2, .7, [('HOT BAY  WAY OUT', .26, .1), ('WARM YOURSELF ON THE WAY', .14, -.2, YEL)], GO)
sign(sh, (WX+.955, -302, 1.7), -XV, 2.6, .8, [('NO SPARKS.  NO FLAMES.', .2, .2), ('NO JAZZ', .2, -.05, YEL), ('WOOL JUMPERS: ASK FIRST', .13, -.28)], DRED, WHT, .02)
DOOR = escape.frame((sx*WX, YA, 0), (0, 1)); [s.mat(M()) for s in (sh, col)]; print('door cut', [escape.cut(s, DOOR, (-.955, -.38, .012), (.955, .8, 2.595)) for s in (sh, col)]); [s.mat(MX) for s in (sh, col)]

# ================================================================== THE TIE: two closed steel boxes across the hall between the first and second tank, sheet S-147B. They carry the push of the fore pylon to the wall behind the jump hall.
def tie():
    fa, fb = TY-TH-.1, TY+TH+.1; EA, EB = xo(fa), xo(fb); SILV = (.62, .64, .66); k = random.Random(147); MID = (45.8, 71.)      # over the walkway there is steel sheet without foam: 2.80 m to walk under
    for no, (z0, z1) in enumerate(TBOX):
        up = no == 1; zb = z0-.1; zt = z1+.1; n = 26; X = [lerp(X0, 1, i/n) if 0 else i/n for i in range(n+1)]; rows = max(2, round((z1-z0)/1.27)); Z = [lerp(z0, z1, j/rows) for j in range(rows+1)]
        for y, s_, E in ((fa, -1, EA), (fb, 1, EB)):
            q = [lerp(X0, E, u) for u in X]; N = YV*s_; fc(col, [(X0, y, zb), (E, y, zb), (E, y, zt), (X0, y, zt)], N, HULL, OFF); fc(wk, [(X0, y, zb), (E, y, zb), (E, y, z0), (X0, y, z0)], N, PAINT, shade(TEAM, .8)) if not up else None
            for i, (a, b) in enumerate(zip(q, q[1:])):
                for j, (c, d) in enumerate(zip(Z, Z[1:])): band_ = up and j == rows-3; fc(wk, [(a+.012, y, c+.012), (b-.012, y, c+.012), (b-.012, y, d-.012), (a+.012, y, d-.012)], N, HULL, TEAM if band_ else shade(SILV, k.uniform(.9, 1.06)))
                fc(wk, [(a, y-s_*.012, z0), (b, y-s_*.012, z0), (b, y-s_*.012, z1), (a, y-s_*.012, z1)], N, PAINT, (.10, .10, .11))
            for i, x in enumerate(q[1:-1]): obox(wk, V((x, y, z0)), XV, N, UP, .035 if i % 3 else .11, .03 if i % 3 else .10, z1-z0, HULL, shade(SILV, .82) if i % 3 else CREAM, 0)       # seams, and every third one a rib
            for c in Z[1:-1]: obox(wk, V(((X0+E)/2, y, c)), XV, UP, N, (E-X0)/2, .025, .035, HULL, shade(SILV, .8))
            for (x, w_) in ((X0+.14, .5), (E-.10, .5)): obox(wk, V((x, y, zb)), XV, N, UP, w_/2, .16, zt-zb, HULL, YEL if up else CREAM); [cyl(wk, (x, y+s_*.16, c), (x, y+s_*.21, c), .055, None, 6, MECH, STEEL) for c in [z0+.4+.8*e for e in range(int((z1-z0)/.8))]]      # the flange on the wall
            # roof, falling to both sides, with a gutter; its downpipe ends over a drain
            fc(wk, [(X0, TY, z1+.20), (E, TY, z1+.20), (E, y, zt), (X0, y, zt)], UP, HULL, shade(SILV, 1.02)); fc(col, [(X0, TY, z1+.20), (E, TY, z1+.20), (E, y, zt), (X0, y, zt)], UP, HULL, OFF)
            gy = y+s_*.08; box(wk, ((X0+E)/2, gy, z1+.02), (E-X0, .16, .02), PAINT, GREY); box(wk, ((X0+E)/2, y+s_*.15, z1+.08), (E-X0, .02, .13), PAINT, GREY); xd = E-.62 if up else X0+.55; ex = F+.25; cyl(wk, (xd, y+s_*.24, ex), (xd, y+s_*.24, z1+.03), .07, None, 10, PAINT, TEAM2, False); [cyl(wk, (xd, y+s_*.24, c), (xd, y+s_*.24, c+.08), .10, None, 10, PAINT, GREY) for c in [ex+4*e for e in range(int((z1-ex)/4)+1)]]; cyl(wk, (xd, y+s_*.24, F+.01), (xd, y+s_*.24, F+.06), .28, None, 18, MECH, GUN)
        E = max(EA, EB)
        for a, b, z in ((X0, MID[0], zb), (*MID, z0), (MID[1], E, zb)) if up else ((X0, E, zb),): P = [(a, fa, z), (min(b, EA), fa, z), (min(b, EB), fb, z), (a, fb, z)]; fc(wk, P, -UP, HULL, shade(SILV, .9)); fc(col, P, -UP, HULL, OFF)
        if up:
            for x in MID: s_ = 1 if x == MID[0] else -1; fc(wk, [(x, fa, zb), (x, fb, zb), (x, fb, z0), (x, fa, z0)], XV*s_, PAINT, YEL)
            for y, s_ in ((fa, -1), (fb, 1)):
                fc(wk, [(X0, y, zb), (MID[0], y, zb), (MID[0], y, z0), (X0, y, z0)], YV*s_, HULL, CREAM); fc(wk, [(MID[1], y, zb), (E, y, zb), (E, y, z0), (MID[1], y, z0)], YV*s_, HULL, CREAM)
                for i in range(round((MID[1]-X0)/.5)): a = X0+.5*i; obox(wk, V((a+.25, y, z0)), XV, YV*s_, UP, .25, .012, .16, PAINT, YEL if i % 2 else BLK)        # stripes at head height, for those of 2.70 m
            for x in (47.3, 52.5, 57.7, 62.9, 68.1): box(wk, (x, TY, z0-.012), (2.2, .16, .024), WHITE)
        for y, s_ in ((fa, -1), (fb, 1)): x = 56.+4*s_; box(wk, (x, y+s_*.09, z0+.22), (.24, .16, .34), PAINT, WHT, .02); box(wk, (x, y+s_*.175, z0+.30), (.09, .01, .06), GREEN); txt(wk, 'NOSE', .06, (x, y+s_*.176, z0+.16), (-s_, 0, 0), BLK)       # smells for hydrogen
    # writing on the upper box: to the stern, then to the bow
    for y, s_, big_, L in ((fa-.10, -1, 'TB1', (('THIS IS WHAT HOLDS THE ENGINES ON', .42, .30), ('PLEASE DO NOT HANG COATS ON IT', .30, -.32, YEL))), (fb+.10, 1, 'TB1', (('1,212 TONNES OF STEEL, BOTH SIDES', .42, .30), ('AND ONE STICKER', .30, -.32, YEL)))):
        sign(wk, (56.2, y, 8.2), YV*s_, 11., 1.7, L, NAVY); [txt(wk, big_, 1.9, (x, y+s_*.03, 12.6), (-s_, 0, 0), TEAM) for x in (47.2, 66.5)]
        sign(wk, (45.4, y, 3.62), YV*s_, 3.2, .62, [('2.80 M.  TALLER THAN YOU', .17, .12), ('MEASURED WITH DEREK', .11, -.14, YEL)], GO)
    # four pipes from the hot bay, each in a round sleeve through the upper box
    B_ = [(78.9, YA-.3), (78.9, -291.), (78.85, -285.), (77.87, -276.), (77., -268.), (76.33, -262.4)]
    for z, r_, c in ((5., .046, SKYB), (5.35, .046, ICE), (5.7, .07, ORANGE), (6.15, .137, LAG)):
        pipe(wk, [(x-.12, y, z) for x, y in B_], r_+.02, c, PAINT, 10, 7.)
        for y, s_ in ((fa, -1), (fb, 1)): x = 77.-.12+(y+268)*(76.33-77.)/5.6; lathe(wk, (0, 0, 0), [(0, 0)], 3) if 0 else None; cyl(wk, (x, y-s_*.05, z), (x, y+s_*.24, z), r_+.055, None, 18, MECH, STEEL); cyl(wk, (x, y-s_*.05, z), (x, y+s_*.17, z), r_+.10, None, 18, PAINT, YEL)
    solid(wk, (75.75, -262.5, 4.6), (76.75, -261.9, 6.6), PAINT, CREAM, .03); [box(wk, (x, -261.89, 5.6), (.42, .02, 1.7), PAINT, shade(CREAM, .85)) for x in (76., 76.5)]; box(wk, (77., -262.2, 4.9), (.8, .12, .14), HULL, GREY); txt(wk, 'COLD BOX', .14, (76.25, -261.875, 6.25), (-1, 0, 0), BLK)
    for p, q in STOOLS:                                                                     # walkway arms that stand on the lower box
        m = min((p.lerp(q, e/8) for e in range(9)), key=lambda v: abs(v.y-TY)); y = min(fb-.12, max(fa+.12, m.y)); zz = TBOX[0][1]+.2-.1*abs(y-TY)/(TH+.1); cyl(wk, (m.x, y, TBOX[0][1]), (m.x, y, -.26), .09, None, 10, PAINT, TEAM); lathe(wk, (m.x, y, zz-.03), [(.17, 0), (.17, .03), (.115, .06), (.115, .16), (.09, .16)], 14, MECH, STEEL)      # through the sloping roof to the steel, a tight collar where it passes
    st = [math.hypot(x-TK[0][0], y-TK[0][1])-TK[0][2] for x, y in ((M1+.05, SA-1.6), (M1+.05, SB+1.6), (M1+.39, SA-1.89), (M1+.39, SB+1.89))]; print('tie: arms on it', len(STOOLS), ' free between the stairs and tank 1:', [round(q, 2) for q in st])
tie()

# ================================================================== DECK 23
def desk(s, c):                                                                            # faces +y; people stand at -y
    box(s, (0, .1, .42), (5., .7, .85), HULL, CREAM, .04); box(c, (0, .1, .6), (5, .8, 1.2)); obox(s, V((0, .1, .85)), V((1, 0, 0)), YV, UP, 2.45, .33, .1, PAINT, GREY); box(s, (0, .5, 1.42), (4.9, .1, .8), PAINT, BLK); [display(s, n, (-1.8+1.2*i, .43, 1.42), (1, 0, 0), UP, 1.1, .66, 5, .03) for i, n in enumerate(('loop', 'life', 'power', 'alarms'))]
    keys(s, (0, -.08, .955), (1, 0, 0), YV, 2., .4, 16, 4, .3); cyl(s, (2.1, 0, .95), (2.1, 0, 1.05), .15, None, 20, PAINT, DRED); text(s, 'NOT A BISCUIT', .07, (2.1, -.22, .957), (1, 0, 0), YV, PAINT, BLK, 2); cabin.mug(s, -2.1, -.1, .95, (YEL, DRED)[ONE]); cabin.mug(s, -1.85, .05, .95, SKYB)
put(68.6, -297.3, 0, 0, desk, wk); sign(wk, (68.6, YA+.2, 2.9), YV, 5.4, 1.5, [('FUEL HALL ONE' if ONE else 'FUEL HALL TWO', .46, .38), (f'{sum(TONS) if ONE else sum(TONS[:2]):,} TONNES WHEN FULL', .24, -.08, YEL), ('CURRENTLY: ENOUGH.  PROBABLY', .2, -.42)], NAVY)
sign(wk, (50.5, YA+.2, 2.2), YV, 4.4, 2.4, [('HOUSE RULES', .3, .85, YEL), ('1  DO NOT LICK THE TANK', .18, .45), ('2  NOT EVEN FOR A BET', .18, .16), ('3  DEREK IS FINE NOW', .18, -.13), ('4  HIS TONGUE HAS ITS OWN LOCKER', .15, -.42), ('5  SEE RULE 1', .18, -.72, YEL)], DRED)
for i in range(3): sign(wk, (X0+.14, -263.1+i*2.3, 2.1), XV, 2.1, 1.3, [(NAMES[i], .3, .34), (pct(i), .42, -.08, YEL), ((f'{TONS[i]:,} TONNES IF FULL' if i != EMPTY else 'EMPTY.  COME IN, HE LIKES IT'), .12, -.44)], TEAM if ONE else NAVY)
def tele(s, c, w='LOOK DOWN: FREE'):
    cyl(s, (0, 0, 0), (0, 0, .05), .28, None, 18, MECH, GUN); cyl(s, (0, 0, .05), (0, 0, 1.15), .05, None, 10, PAINT, TEAM); box(s, (0, 0, 1.3), (.34, .5, .26), PAINT, TEAM, .05); [cyl(s, (e*.09, .25, 1.32), (e*.09, .36, 1.32), .06, None, 14, GLASS, OFF) or cyl(s, (e*.09, -.25, 1.32), (e*.09, -.32, 1.32), .035, None, 12, PAINT, BLK) for e in (-1, 1)]; cyl(c, (0, 0, 0), (0, 0, 1.4), .3, None, 6); text(s, w, .06, (0, -.256, 1.21), (1, 0, 0), UP, PAINT, WHT, 2)
put(77.6, -297.6, 0, -.5, tele); put(47.9, -258.6, 0, -1.2, lambda s, c: tele(s, c, 'STILL FUEL'))
def foam(s, c):                                                                            # foam cannon
    cyl(s, (0, 0, 0), (0, 0, .06), .4, None, 20, MECH, GUN); cyl(s, (0, 0, .06), (0, 0, .95), .14, None, 14, PAINT, DRED); cabin.blob(s, (0, 0, 1.05), (.24, .24, .2), PAINT, DRED, 1, 14); cyl(s, (0, .1, 1.1), (0, 1.25, 1.42), .09, .13, 14, PAINT, DRED); cyl(s, (0, 1.25, 1.42), (0, 1.29, 1.431), .13, None, 14, PAINT, BLK); [cyl(s, (e*.05, -.1, 1.05), (e*.3, -.55, 1.15), .02, None, 6, PAINT, BLK) for e in (-1, 1)]; cyl(c, (0, 0, 0), (0, 0, 1.2), .4, None, 8); text(s, 'FOAM', .13, (0, -.145, .6), (1, 0, 0), UP, PAINT, WHT, 2)
for x, y, z, a in ((56.3, -297.4, 0, .3), (47.5, -261.4, 0, -1.6), (47.5, -261.4, TOP, -1.6), (64, -297.4, TOP, .2), (47.2, -240.2, 0, -.9)): put(x, y, z, a, foam)
sign(wk, (X0+.14, -254.4, 2.1), XV, 2.6, 1.5, [('FOAM', .4, .42), ('POINT AT FIRE', .2, .02), ('NOT AT BIRTHDAYS', .2, -.26, YEL), ('AGAIN', .2, -.5, YEL)], DRED); sign(wk, (X0+.14, -226.2, 2.2), XV, 3., 1.5, [('END OF THE LINE' if ONE else 'HENRY III IS OUT', .3, .36), (('LITTLE JOAN DOES THE LAWN MOWER' if ONE else 'WALK ROUND TO THE HATCH AND COME IN'), .15, -.04, YEL), (('BIG JOAN DOES THE SHIP' if ONE else 'MIND THE STEP.  HE MINDS'), .15, -.34)], NAVY)

# a cradle for the window cleaner, who has no windows
cr = proto('Cradle'); box(cr, (0, 0, -.05), (1.1, 3.2, .1), PAINT, TEAM2); [cyl(cr, (e*.5, f*1.55, 0), (e*.5, f*1.55, 1.1), .03, None, 6, PAINT, YEL) for e in (-1, 1) for f in (-1, 1)]; [cyl(cr, (e*.5, -1.55, zz), (e*.5, 1.55, zz), .025, None, 6, PAINT, YEL) for e in (-1, 1) for zz in (.6, 1.1)]; [cyl(cr, (0, f*1.4, 1.1), (0, f*1.4, 16), .02, None, 5, MECH, GUN) for f in (-1, 1)]; place(cr, M.Translation((0, .8, 0)), lambda s, c: pods.bucket(s, 0, 0, YEL)); place(cr, M.Translation((.1, -.6, 0)) @ M.Rotation(1.4, 4, 'Z'), lambda s, c: mach.deckchair(s, 0, 0, 0))
g = math.radians(55); q = AT(0, g, 1.0); item('Slide_Y_1_600_Cradle', cr, q.x, q.y, 9., g)

# ================================================================== DECK 17: over the shoulders of the tanks
sign(wk, (X0+.14, -292.5, TOP+2.2), XV, 3.4, 1.7, [('ROOF GARDEN', .4, .5), ('ONE CACTUS', .24, .06, YEL), ('IT WAS FREE WITH THE TANKS', .15, -.24), ('NO DEEP BREATHS UP HERE', .15, -.52)], GO)
put(47.6, -290.4, TOP, 0, lambda s, c: (s.mat(s.M @ M.Scale(5, 4)), stores.cactus(s, 0, 0, 0, 0))); put(50.6, -298.3, TOP, .3, lambda s, c: mach.deckchair(s, 0, 0, 0)); put(52.4, -298.3, TOP, -.2, lambda s, c: mach.deckchair(s, 0, 0, 0)); put(51.5, -298.6, TOP, 0, lambda s, c: (box(s, (0, 0, .42), (.5, .5, .04), PAINT, WOOD), cyl(s, (0, 0, 0), (0, 0, .4), .04, None, 8, PAINT, STEEL), cabin.mug(s, .1, .05, .44, DRED), stores.hat(s, -.1, -.08, .44, .3, YEL)))
sign(wk, (WX, YA+.2, TOP+2.1), YV, 5.6, 1.8, [('YOU HAVE CLIMBED 300 STEPS', .3, .5), ('THERE IS NOTHING HERE', .3, .05, YEL), ('THAT IS WHAT THE SIGN AT THE BOTTOM SAID', .17, -.38)], NAVY)
def pole(s, c):                                                                             # flag on top of the biggest tank
    cyl(s, (0, 0, 0), (0, 0, 3.), .05, None, 8, PAINT, WHT); cabin.blob(s, (0, 0, 3.02), (.09, .09, .09), MECH, BRASS, 1, 10); N = 12
    for i in range(N):
        a, b = [(1.7*k/N, .12*math.sin(k*.9)*k/N) for k in (i, i+1)]
        for f in ((1, 0, 2, 3), (3, 2, 0, 1)): P = [(a[0], a[1], 1.9), (b[0], b[1], 1.9), (a[0], a[1], 2.9), (b[0], b[1], 2.9)]; o = [P[0], P[1], P[3], P[2]]; s.face(o if f[0] else o[::-1], CLOTH, TEAM)
put(TK[0][0], TK[0][1], TK[0][3]+TK[0][2]*.5+.6, .5, pole)
# ================================================================== FLOOR, DECK 32
def pump(s, c, k, name):                                                                   # stands along x, suction towards +x
    box(s, (0, 0, .2), (4.6, 2.2, .4), HULL, YEL, .04); box(c, (0, 0, 1.3), (4.6, 2.2, 2.6)); m = s.M.copy(); s.mat(m @ M.Translation((0, 0, 1.5)) @ M.Rotation(math.pi/2, 4, 'Y')); lathe(s, (0, 0, 0), [(0, -2.2), (.62, -2.2), (.62, -1.5), (1.02, -1.1), (1.08, 0), (.8, .5), (.8, 1.9), (.66, 2.1), (0, 2.1)], 30, PAINT, k, False); s.mat(m)
    [box(s, (.62+.22*q, 0, 1.5), (.07, 1.86, 1.86), PAINT, shade(k, .8)) for q in range(6)]; [box(s, (e, 0, .75), (.3, 1.4, .8), HULL, GREY) for e in (-1., 1.6)]; [cyl(s, (-1.55+.0, .8*math.cos(a), 1.5+.8*math.sin(a)), (-1.4, .8*math.cos(a), 1.5+.8*math.sin(a)), .06, None, 6, MECH, STEEL) for a in [math.pi*i/6 for i in range(12)]]
    text(s, name, .4, (0, -1.105, .22), (1, 0, 0), UP, PAINT, BLK, 2); text(s, name, .4, (0, 1.105, .22), (-1, 0, 0), UP, PAINT, BLK, 2); handwheel(s, (-.4, -1.0, 1.9), (0, -1, 0), .35)
PN = (('GULP', 'SIP', 'SLURP') if ONE else ('THIRSTY', 'THIRSTIER', 'RESTING'))
for i, (x, y, r, t) in enumerate(TK):
    px = 48.8 if i < 2 else 47.2; put(px-.3, y+0, F, math.pi if not ONE else 0., lambda s, c: pump(s, c, (TEAM, TEAM2, SKYB)[i], PN[i]), wk) if i < 2 else put(47., y, F, math.pi if not ONE else 0., lambda s, c: (s.mat(s.M @ M.Scale(.7, 4)), c.mat(c.M @ M.Scale(.7, 4)), pump(s, c, SKYB, PN[2])), wk)
# snow under the big tank: a pipe has leaked cold for years and somebody was pleased
SX, SY = TK[0][0], TK[0][1]; q_ = random.Random(3); K = 40; ed = [(8.6+q_.uniform(-.8, .8)) for _ in range(K)]
def snowz(u, a): return F+.015+.72*(1-u*u)*(1+.3*math.sin(3*a+1)*u)                        # u: 0 in the middle, 1 at the edge
for j in range(7):
    for k in range(K):
        l = (k+1) % K; P = [(ed[m]*u, 2*math.pi*m/K) for u, m in ((j/7, k), (j/7, l), ((j+1)/7, l), ((j+1)/7, k))]; P = [(SX+a*math.cos(b), SY+a*math.sin(b), snowz(u, b)) for (a, b), u in zip(P, (j/7, j/7, (j+1)/7, (j+1)/7))]; tr = [P] if j else [[P[0], P[2], P[3]]]
        for f in tr: v = [V(p) for p in f]; n = (v[1]-v[0]).cross(v[2]-v[0]); s_ = v if n.z > 0 else v[::-1]; pr.face(s_, CLOTH, SNOW, True)
def snowman(s, c):
    for z, r_ in ((.45, .5), (1.12, .36), (1.62, .25)): cabin.blob(s, (0, 0, z), (r_, r_, r_*.93), CLOTH, SNOW, 1, 18)
    stores.hat(s, 0, 0, 1.82, 0, YEL, .16); cyl(s, (0, -.22, 1.62), (0, -.52, 1.58), .05, .01, 8, PAINT, ORANGE); [cabin.blob(s, (e*.09, -.22, 1.71), (.025, .02, .025), PAINT, BLK, 1, 8) for e in (-1, 1)]; [cabin.blob(s, (0, -.35, 1.0+.13*i), (.03, .03, .03), PAINT, BLK, 1, 8) for i in range(3)]; [cyl(s, (e*.3, 0, 1.2), (e*.85, -.1, 1.5), .025, .015, 6, PAINT, WOOD) for e in (-1, 1)]; stores.torus(s, (0, 0, 1.42), (1, 0, 0), YV, .25, .06, DRED, 18, 8); cyl(c, (0, 0, 0), (0, 0, 1.6), .45, None, 8)
def ice(s, x, y, zt, n, q, r_):
    for i in range(n): a, d = q.uniform(0, 6.28), q.uniform(1.7, r_); X, Y = x+d*math.cos(a), y+d*math.sin(a); z = zt(d); L = q.uniform(.4, 2.4); cyl(s, (X, Y, z+.1), (X, Y, z-L), q.uniform(.05, .13), .01, 7, GLASS if i % 3 else CLOTH, OFF if i % 3 else SNOW, False)
for i, (x, y, r, t) in enumerate(TK):
    if i != EMPTY: ice(pr, x, y, lambda d: -t-r*.5*math.sqrt(max(0, 1-(d/r)**2)), 90 if i == 0 else 45, random.Random(9+i), r*.62)
if ONE:
    put(SX-3.6, SY-4.2, F+.45, .5, snowman); put(SX+4., SY-4.4, F+.42, -.6, lambda s, c: (s.mat(s.M @ M.Scale(.62, 4)), snowman(s, c)))
    def sled(s, c): [box(s, (-.3+.15*i, 0, .3), (.12, 1.5, .03), PAINT, WOOD) for i in range(5)]; [cyl(s, (e*.28, -.8, .05), (e*.28, .7, .05), .025, None, 6, MECH, STEEL) or cyl(s, (e*.28, .7, .05), (e*.28, .95, .3), .025, None, 6, MECH, STEEL) for e in (-1, 1)]; [box(s, (e*.28, y, .17), (.04, .04, .24), PAINT, WOOD) for e in (-1, 1) for y in (-.5, .5)]
    put(SX-5.6, SY-1.5, F+.42, 1.1, sled); put(SX+1., SY-6.4, F+.4, -.4, sled)
    def board_(s, c): [cyl(s, (e*1.5, 0, 0), (e*1.5, 0, 2.6), .05, None, 8, PAINT, WOOD) for e in (-1, 1)]; [box(s, (0, e*.02, 1.9), (3.3, .06, 1.2), PAINT, NAVY) for e in (0,)]; [text(s, a, z, (0, -.045, h_), (1, 0, 0), UP, PAINT, k, 2) for a, z, h_, k in (('SKI SCHOOL', .36, 2.2, YEL), ('HEIGHT OF PISTE: 70 CM', .17, 1.82, WHT), ('AVALANCHES: ONE.  TUESDAY', .15, 1.52, WHT))]
    put(SX-7.6, SY-6.2, F, .75, board_); q = random.Random(2)
    for i in range(5): a = 2.2+i*.13; [box(pr, (SX-7.9+.35*i+e*.07, SY+4.6, F+.9), (.09, .03, 1.7), PAINT, (DRED, YEL, SKYB, GO, PINK)[i]) for e in (-1, 1)]
    obox(pr, V((SX-7.2, SY+4.75, F+.95)), XV, YV, UP, 1.2, .05, .08, PAINT, WOOD); [cyl(pr, (SX-7.2+e*1.1, SY+4.75, F), (SX-7.2+e*1.1, SY+4.75, F+1.0), .04, None, 6, PAINT, WOOD) for e in (-1, 1)]
else:
    cabin.disc(pr, (SX, SY, F+.80), (1, 0, 0), YV, 5.2, GLASS, OFF, 48)                      # the rink, on a hump of snow
    def ringc(r_, k): P = [V((SX+r_*math.cos(2*math.pi*i/48), SY+r_*math.sin(2*math.pi*i/48), F+.81)) for i in range(48)]; [cyl(pr, a, b, .05, None, 5, PAINT, k, False) for a, b in zip(P, P[1:]+P[:1])]
    ringc(1.9, DRED); ringc(1.2, SKYB); ringc(5.2, WOOD)
    cyl(pr, (SX, SY, F+.3), (SX, SY, F+.80), 5.2, None, 48, PAINT, ICE)
    for no, (dx, dy, a) in ((7, (-6.4, -2.2, 1.1)), (8, (-6.1, 1.4, 1.9)), (9, (-6.9, -.4, 1.5))): put(SX+dx, SY+dy, F+.42, a, lambda s, c, no=no: stores.penguin(s, no))
    for no, r_, rate, a in ((5, 3.6, 5, 0.), (6, 2.6, -7, 2.)): q = proto(f'Skater{no}'); q.mat(M.Translation((r_, 0, 0)) @ M.Rotation(math.pi if rate > 0 else 0, 4, 'Z')); stores.penguin(q, no); q.mat(M()); ITEMS.append((f'Spin_Y_{rate}_Skater{no}', q, M.Translation(W(SX, SY, F+.8)) @ M.Rotation(a, 4, 'Z')))
    def board_(s, c): [cyl(s, (e*1.5, 0, 0), (e*1.5, 0, 2.6), .05, None, 8, PAINT, WOOD) for e in (-1, 1)]; box(s, (0, 0, 1.9), (3.3, .06, 1.2), PAINT, NAVY); [text(s, a, z, (0, -.045, h_), (1, 0, 0), UP, PAINT, k, 2) for a, z, h_, k in (('THE RINK', .36, 2.2, YEL), ('SKATERS ARE FROM THE COLD STORE', .14, 1.82, WHT), ('NOBODY LET THEM OUT.  ASK NOBODY', .13, 1.52, WHT))]
    put(SX-7.8, SY-6.2, F, .75, board_)

# under the middle tank: starboard sells something better to lick, port something hot
KX, KY = TK[1][0]+4.5, TK[1][1]
def kiosk(s, c):                                                                           # counter faces -y
    box(s, (0, 0, .5), (3.6, .9, 1.0), PAINT, TEAM, .03); box(s, (0, -.05, 1.03), (3.8, 1.1, .06), PAINT, WOOD, .02); box(c, (0, 0, .55), (3.8, 1.1, 1.1)); [cyl(s, (e*1.75, .4, 0), (e*1.75, .4, 2.9), .05, None, 8, PAINT, WHT) or cyl(s, (e*1.75, -.6, 1.05), (e*1.75, -.6, 2.6), .04, None, 8, PAINT, WHT) for e in (-1, 1)]
    for i in range(9): x = -1.8+.4*i; obox(s, V((x+.2, -.15, 2.72)), V((1, 0, 0)), V((0, .96, .28)).normalized(), V((0, -.28, .96)).normalized(), .2, .85, .04, CLOTH, (WHT, TEAM2)[i % 2])
    box(s, (0, .5, 1.9), (3.4, .05, 1.0), PAINT, NAVY)
    for w, z, h_, k in ((("DEREKS LOLLIES", .32, 2.12, YEL), ('LICK THESE INSTEAD', .2, 1.78, WHT), ('FLAVOURS: RED, ORANGE, REGRET', .13, 1.52, WHT)) if ONE else (('HOT THINGS', .32, 2.12, YEL), ('SOUP.  TEA.  A BRICK TO HOLD', .17, 1.78, WHT), ('MINUS 253 IS JUST A NUMBER', .14, 1.52, WHT))): text(s, w, z, (0, .47, h_), (1, 0, 0), UP, PAINT, k, 2)
    if ONE:
        for i in range(10): x = -1.4+.3*i; box(s, (x, -.2, 1.34), (.13, .05, .3), PAINT, (DRED, ORANGE, COAL)[i % 3], .02); box(s, (x, -.2, 1.13), (.03, .015, .14), PAINT, WOOD)
        box(s, (0, -.2, 1.07), (3.1, .2, .03), PAINT, SNOW)
    else:
        lathe(s, (-1.2, 0, 1.06), [(.2, 0), (.24, .1), (.24, .5), (.1, .62), (0, .64)], 22, MECH, BRASS); [cabin.mug(s, -.6+.18*i, -.2+.1*(i % 2), 1.06, (DRED, YEL, SKYB, GO, PINK)[i]) for i in range(5)]; [box(s, (.9+.02*i, 0, 1.1+.08*i), (.24, .12, .075), PAINT, (.45, .16, .09)) for i in range(4)]
put(KX, KY, F, .3, kiosk); [put(KX-1.+i*1.1, KY-2.2-.2*(i % 2), F, i, lambda s, c: (cyl(s, (0, 0, 0), (0, 0, .03), .2, None, 14, PAINT, BLK), cyl(s, (0, 0, .03), (0, 0, .7), .03, None, 8, MECH, STEEL), cyl(s, (0, 0, .7), (0, 0, .78), .19, None, 16, CLOTH, TEAM2))) for i in range(3)]
if ONE:
    def lockers(s, c): [(box(s, (-.9+.6*i, 0, .95), (.57, .5, 1.9), PAINT, SKYB, .02), box(s, (-.9+.6*i-.18, -.26, 1.), (.03, .03, .18), MECH, STEEL)) for i in range(4)]; box(c, (0, 0, .95), (2.4, .5, 1.9)); [text(s, w, .09, (-.9+.6*i, -.262, 1.6), (1, 0, 0), UP, PAINT, k, 2) for i, (w, k) in enumerate((('COATS', WHT), ('BOOTS', WHT), ('TONGUE', YEL), ('SPARE', WHT)))]
    put(78.6, -297.6, F, -.5, lockers)
sign(wk, (X0+.14, -259.8, F+4.4), XV, 6.4, 2.2, [('DECK 32', .8, .5), ('PUMPS, SNOW AND LUNCH', .32, -.2, YEL), ('LOOK UP.  ALL OF THAT IS FUEL', .24, -.68)], TEAM if not ONE else NAVY)
sign(wk, (WX, YA+.2, F+3.6), YV, 7., 1.8, [('NOTHING HERE SMELLS OF ANYTHING', .32, .45), ('IF IT DOES, IT IS DEREK' if ONE else 'IF IT DOES, IT IS THE SOUP', .28, -.05, YEL), ('ALARM: LONG BEEP.  LUNCH: SHORT BEEP', .2, -.5)], NAVY)
[put(x, y, F, a, lambda s, c: mach.cone(s, 0, 0)) for x, y, a in ((46, -278.6, 0), (52, -285.6, 1), (46.6, -249.6, 2))]; put(45.6, -284.2, F, 0, lambda s, c: pods.bucket(s, 0, 0, YEL))

# ================================================================== INSIDE THE EMPTY TANK
if EMPTY is not None:
    x, y, r, t = TK[EMPTY]; ri = -.3; op = lambda a: abs((a-HAT+math.pi) % (2*math.pi)-math.pi) < .9/r; ZI = [-t, -18, -9, 0, 2.4, 9, 18, t]
    for k, (z0, z1) in enumerate(zip(ZI, ZI[1:])): band(tk, EMPTY, z0, z1, HULL, shade((.50, .53, .55), R.uniform(.92, 1.06)), ri, N_, True, op if z0 == 0 else None)
    lathe(tk, (x, y, 0), dome(r+ri, t, 1)[::-1], 48, HULL, shade(LAG, .8), True); lathe(tk, (x, y, 0), dome(r+ri, t, -1), 48, HULL, shade(LAG, .7), True)
    for z0, z1, s_ in ((-t, 0, None), (0, 2.4, op), (2.4, t, None)): band(col, EMPTY, z0, z1, HULL, OFF, 0., 24, False, s_); band(col, EMPTY, z0, z1, HULL, OFF, ri, 24, True, s_)
    lathe(col, (x, y, 0), [(r+.05, t), (0, t+r*.5)], 24)
    for e in (-1, 1): solid(tk, (x+e*1.0, y-r-.1, 0), (x+e*1.35, y-r+.62, 2.5), PAINT, YEL)
    solid(tk, (x-1.35, y-r-.1, 2.25), (x+1.35, y-r+.62, 2.6), PAINT, YEL); sign(tk, (x, y-r-.16, 3.2), -YV, 2.6, .8, [('HENRY III', .3, .16), ('BEST ECHO ON THE SHIP', .15, -.12, YEL), ('CHOIR: THURSDAYS', .12, -.29)], NAVY)
    for z in (-20, -10, 6, 14, 22): ring(tk, (x, y, 0), r-.42, r-.3, z-.06, z+.06, N_, WHITE if abs(z) != 10 else BAY, OFF, .01)
    for i, sz in enumerate((.9, .66, .48, .34, .24, .16)): a = .15+i*.42; e = V((math.cos(a), math.sin(a), 0)); txt(tk, 'ECHO', sz, V((x, y, 1.9))+e*(r-.62), -V((-e.y, e.x, 0)), (WHT, YEL)[i % 2])
    def stand(s, c): cyl(s, (0, 0, 0), (0, 0, 1.05), .015, None, 6, PAINT, BLK); [cyl(s, (0, 0, .25), (.25*math.cos(a), .25*math.sin(a), 0), .012, None, 5, PAINT, BLK) for a in (0, 2.1, 4.2)]; obox(s, V((0, 0, 1.1)), V((1, 0, 0)), V((0, .5, .86)), V((0, -.86, .5)), .24, .16, .015, PAINT, BLK); [obox(s, V((e*.11, -.02, 1.11)), V((1, 0, 0)), V((0, .5, .86)), V((0, -.86, .5)), .1, .14, .01, PAINT, WHT) for e in (-1, 1)]
    for i in range(7): a = .35+i*.4; put(x+4.2*math.cos(a), y+4.2*math.sin(a), 0, math.pi*1.5+a+math.pi, stand)
    def mic(s, c): cyl(s, (0, 0, 0), (0, 0, .03), .18, None, 18, MECH, GUN); cyl(s, (0, 0, .03), (0, 0, 1.55), .015, None, 8, MECH, STEEL); cyl(s, (0, 0, 1.55), (0, -.12, 1.62), .03, .045, 12, PAINT, BLK); cabin.blob(s, (0, -.15, 1.64), (.055, .055, .055), MECH, STEEL, 1, 12)
    put(x, y-2.9, 0, math.pi, mic); put(x-3., y-3.6, 0, .4, lambda s, c: stores.guitar(s, 0, 0, 0, 0)); put(x+3.2, y-3.4, 0, -.5, lambda s, c: (box(s, (0, 0, .2), (.9, .6, .4), PAINT, WOOD, .02), text(s, 'SOPRANOS STAND HERE', .07, (0, -.302, .22), (1, 0, 0), UP, PAINT, YEL, 2)))
    SOCK += [('Light_Room_Henry1', W(x, y, 5.5)), ('Light_Work_Henry2', W(x, y, -14)), ('Light_Work_Henry3', W(x, y, 18))]

# Lamps hang in the free places between the tanks and the wall, 4 to 5 m from both, and are weak ones: the strong Bay kind that hung here burnt everything white (see check_lamps.py).
for n, z in (('Top', 30.5), ('Mid', 13), ('Low', -2.5), ('Lower', -16), ('Floor', -29.4)): SOCK += [(f'Light_Soft_{n}{i}', W(a, b, z)) for i, (a, b) in enumerate((*(((71, -264), (49.5, -266)) if n not in ('Mid', 'Low') else ((73.4, -260.6), (74.6, -271.2), (48.2, -260.6), (48.4, -270.2))), (75, -294.7), (48, -294.7), (51, -233) if z > -20 else (60, -237)))]       # the tie parts the hall between z -6 and 18: lamps on both sides of it
SOCK += [('Light_Work_Bow', W(46.2, -219.6, F+5.2)), ('Light_Work_Bow2', W(47.2, -227.4, F+5.2)), ('Light_Work_Bow3', W(45.6, -238.5, F+5.2)), *[(f'Light_Work_Walk{i}{j}', W(x, y, z+3.9)) for i, z in enumerate((0, TOP)) for j, (x, y) in enumerate(((44.6, -229.5), (55.5, -239.6), (46.6, -248.6)))]]
SOCK += [('Light_Work_Rink', W(SX-6.5, SY-3.5, F+6)), ('Light_Room_Kiosk', W(KX+1.2, KY-3.2, F+4))]
SOCK.append(('Light_Room_Way', W(WX, -302, 2.2)))
escape.fit('prop', [sh, tk, wk, pr], SOCK, sx)

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
tk.fine = wk.fine = pr.fine = (0, 0); sh.fine = (22, 6); root = add('PropHall'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, tk, wk, pr)]; made = [add(n+'_'+SIDE, mesh(s), root, m) for n, s, m in ITEMS]
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; lo = SIDE.lower(); vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, made, 8, 32, .38)
print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_prop_{lo}.glb', vis, export_tangents=True)
croot = add('PropCollisionRoot'+SIDE, None); cs = [croot, add('PropCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_prop_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*(X0+.05), sx*80.5)); json.dump(dict(name='prop_'+lo, label='Propellant hall, '+('starboard' if ONE else 'port'), file=f'interior_prop_{lo}.glb', collider=f'interior_prop_{lo}_collider.glb', min=[a, F, -YB], max=[b, C, 303.9], lights=[]), open(f'{OUT}/hall_prop_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2600 if 'Bay' in n else 160; l.color = (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = 1.7; VW = {'out': ((60, -297.2, E), (60, -304, 1.4), 13), 'enter': ((60, -299, E), (52, -285, 3), 13), 'up': ((44.5, -297.5, E), (56, -262, 18), 12), 'down': ((46.6, -296, E), (47, -262, -34), 13), 'desk': ((72.6, -299.2, E), (66, -296, 1.), 15), 'mid': ((47.4, -260., E), (60, -250, 6), 13), 'tieaft': ((47.0, -279.4, E), (56, -266, 6.5), 11), 'tiebow': ((46.6, -255.6, E), (57, -265, 6), 11), 'under': ((46.9, -268.2, E), (52, -262, 2.2), 11), 'tietop': ((50.5, -268.6, TOP+E), (62, -265.5, 17), 12), 'tiefloor': ((49, -262.6, F+E), (55, -266.5, -5), 11), 'sleeve': ((72.0, -262.2, 6.2), (76.9, -264.9, 5.6), 16), 'bowfloor': ((47, -218, F+E), (47.5, -240, F+1.4), 12), 'fore': ((47.4, -246, E), (51, -231, 3), 14), 'top': ((45, -297, TOP+E), (62, -276, TOP+4), 13), 'garden': ((56, -299, TOP+E), (45, -290, TOP+1), 14), 'stair': ((47.6, -262, F+E), (43, -272, F+9), 13), 'snow': ((50.4, -290.5, F+E), (62, -279, F+1.6), 14), 'pump': ((45.2, -277.4, F+E), (49, -282, F+1.4), 15), 'kiosk': ((57, -259, F+E), (63.4, -252, F+1.4), 16), 'floor': ((76, -298, F+E), (58, -270, F+7), 12), 'henry': ((51, -236.4, E), (51, -228, 3.6), 13), 'henryd': ((51, -233.4, E+.4), (51.4, -229.4, -20), 13), 'henryo': ((48.6, -242.4, E), (51, -237, 1.6), 16)}
    VW = {k: (W(*p), W(*q), f) for k, (p, q, f) in VW.items()}; VW.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/ph_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
