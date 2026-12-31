"""The coolant cistern under the reactor: 120 x 80 x 12 m and 96 columns, empty and dry, with a floor of black mirror steel that everybody takes for a puddle, waiting for the day the reactor has to be drained. Reached from the lower engine plant on deck 35.
Same origin, axes and deck grid as the shell. Writes interior_cistern.glb, its collider and hall_cistern.json.   usage: python build_cistern.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import halls, mach, cabin, stores, pods, eva, hall_out
H = halls.CIST; HX, YA, YB, F, C, WX, WL = (H[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'ways', 'wall')); WZ = F+.012; pi = math.pi
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); OAK = (.22, .13, .06); BRASS = (.62, .42, .12); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); SKYB = (.12, .32, .50); STONE = (.46, .40, .32); BRICKS = (.34, .17, .10); COPPER = (.72, .30, .12)
sh, cl, pr, wa = [Sec('Cistern_'+n) for n in ('Shell', 'Columns', 'Props', 'Water')]; ITEMS = []; SOCK = []; R.seed(92)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def put(x, y, z, a, fn, s=None): place(s or pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)

# ================================================================== SHELL
P_ = [(-HX, YA), (HX, YA), (HX, YB), (-HX, YB)]
for (ax, ay), (bx, by) in zip(P_, P_[1:]+P_[:1]):
    a, b = V((ax, ay, 0)), V((bx, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = round(L/5); at = lambda u, d, z: a+t*u+n*d+UP*z
    for i in range(m):
        q = R.uniform(.9, 1.06)
        for z0, z1, c in ((F, F+1.4, shade(BRICKS, .55)), (F+1.4, F+6.4, BRICKS), (F+6.4, C, shade(BRICKS, 1.2))): fc(sh, [at(L*i/m, 0, z0), at(L*(i+1)/m, 0, z0), at(L*(i+1)/m, 0, z1), at(L*i/m, 0, z1)], n, HULL, shade(c, q*R.uniform(.95, 1.05)))
    fc(col, [at(0, .02, F), at(L, .02, F), at(L, .02, C), at(0, .02, C)], n, HULL, OFF)
    fc(sh, [at(0, .03, C-1.7), at(L, .03, C-1.7), at(L, .03, C-1.55), at(0, .03, C-1.55)], n, PAINT, YEL)      # as high as the coolant may stand
for i in range(24):
    for j in range(16): x0, x1, y0, y1 = -HX+5*i, -HX+5*i+5, YA+5*j, YA+5*j+5; fc(sh, [(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], UP, HULL, shade(STONE, R.uniform(.55, .75)))
fc(col, [(*p, F) for p in P_], UP, HULL, OFF); fc(col, [(*p, C) for p in P_], -UP, HULL, OFF)
MATS[46] = mk('MirrorSteel', None, (.020, .025, .030), .16, 1.)                              # the floor: stainless plates of 2 x 4 m, coloured dark, polished like a mirror, fine welded joints. Dry: no water may lie where hot coolant or sodium can come down
fc(wa, [(-HX, YA, WZ), (HX, YA, WZ), (HX, YB, WZ), (-HX, YB, WZ)], UP, 46, OFF)
for i in range(1, 60): fc(wa, [(-HX+2*i-.006, YA, WZ+.004), (-HX+2*i+.006, YA, WZ+.004), (-HX+2*i+.006, YB, WZ+.004), (-HX+2*i-.006, YB, WZ+.004)], UP, MECH, GUN)
for j in range(1, 20): fc(wa, [(-HX, YA+4*j-.006, WZ+.004), (HX, YA+4*j-.006, WZ+.004), (HX, YA+4*j+.006, WZ+.004), (-HX, YA+4*j+.006, WZ+.004)], UP, MECH, GUN)
WAY = 1.45                                                                                 # paths of planks just above the mirror: steel, painted like wood, bolted down
XC, YC = [-55.+10*i for i in range(12)], [YA+5+10*j for j in range(8)]
def path(x0, y0, x1, y1):
    al = abs(x1-x0) > abs(y1-y0); L = abs(x1-x0) if al else abs(y1-y0); n = max(1, round(L/.42)); xa, ya = min(x0, x1), min(y0, y1)
    for i in range(n): u = L*(i+.5)/n; k = shade(WOOD, R.uniform(.55, 1.0)); box(cl, (xa+u, ya, F+.19) if al else (xa, ya+u, F+.19), (L/n-.03, WAY, .05) if al else (WAY, L/n-.03, .05), PAINT, k)
    for e in (-1, 1): box(cl, ((x0+x1)/2, ya+e*.5, F+.08) if al else (xa+e*.5, (y0+y1)/2, F+.08), (L, .1, .16) if al else (.1, L, .16), PAINT, OAK)
    a, b, c, d = (min(x0, x1), ya-WAY/2, max(x0, x1), ya+WAY/2) if al else (xa-WAY/2, min(y0, y1), xa+WAY/2, max(y0, y1)); fc(col, [(a, b, F+.215), (c, b, F+.215), (c, d, F+.215), (a, d, F+.215)], UP, HULL, OFF)
XP = [-50, -20, 0, 20, 50]; PY = [YA+3.0, YA+30, YA+60, YB-4]
for y in PY: e = 57.1 if y == PY[1] else 54; path(-e, y, e, y)
for x in XP: [path(x, a+WAY/2, x, b-WAY/2) for a, b in zip(PY, PY[1:]) if (x, a) != (0, PY[1])]      # none under the dump pipes

# ================================================================== COLUMNS AND ARCHES
ZS = C-3.4                                                                                 # where the arches start
def head(s, up):
    """stone head 1.7 m high standing on its crown (up=-1) or lying; nobody admits to have carved it"""
    k = shade(STONE, 1.15); u = up; b = lambda p, r, c=k, n=14: cabin.blob(s, (p[0], p[1], .85+u*p[2]), r, HULL, c, 1, n)
    b((0, 0, 0), (.62, .70, .84), k, 22); b((0, -.68, -.05), (.11, .16, .24)); b((0, -.72, -.18), (.16, .13, .10)); [(b((e*.25, -.60, .13), (.13, .09, .075), WHT), b((e*.25, -.675, .13), (.05, .04, .05), BLK, 8), b((e*.26, -.60, .29), (.18, .10, .045), OAK), b((e*.64, 0, .02), (.08, .17, .24))) for e in (-1, 1)]; b((0, -.60, -.42), (.24, .09, .05), shade(DRED, .7)); b((0, -.5, -.64), (.24, .2, .16))
    for i in range(11): a = pi*(i/10); b((.52*math.cos(a), .10-.12, .62+.1*math.sin(a)), (.17, .5, .17), OAK, 8)
def coolant(x, y, h):
    """how high 25,000 t of lead would stand: a yellow line 0.3 m over the floor round the foot of every column"""
    box(cl, (x, y, F+.30), (2*h+.012, 2*h+.012, .05), PAINT, YEL); [text(cl, 'LEAD TO HERE.  HOT', .10, (x, y+e*(h+.004), F+.17), (-e, 0, 0), UP, PAINT, YEL, 1) for e in (-1, 1)]
ODD = {(4, 3): 'head', (8, 5): 'head2', (2, 5): 'paint', (6, 1): 'new'}
for i, x in enumerate(XC):
    for j, y in enumerate(YC):
        o = V((x, y, 0)); z0 = F; kind = ODD.get((i, j)); k = shade(STONE, R.uniform(.85, 1.2)); st = R.choice((0, 0, 0, 1, 2))
        if kind and 'head' in kind: put(x, y, F, .4 if kind == 'head' else -.8, lambda s, c: head(s, -1 if kind == 'head' else 1), cl); z0 = F+1.6
        if abs(x) == halls.CIST['heavy']:                                                  # these two rows carry the double walls beside the reactor (S-133): steel boxes, 1.50 m square
            q = (.10, .45, .42) if kind == 'paint' else shade((.40, .46, .47), R.uniform(.9, 1.1)); solid(cl, (x-.75, y-.75, F), (x+.75, y+.75, C), HULL, q, .04); solid(cl, (x-1.15, y-1.15, F), (x+1.15, y+1.15, F+.12), MECH, GUN); [cyl(cl, (x+a*.97, y+b*.97, F+.12), (x+a*.97, y+b*.97, F+.24), .07, None, 6, MECH, STEEL) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
            for z in (F+3.2, F+6.4): box(cl, (x, y, z), (1.58, 1.58, .10), HULL, shade(q, .85))
            coolant(x, y, .755)
            for e in (-1, 1): box(cl, (x-e*0, y+e*.755, F+1.1), (1.5, .02, .5), PAINT, YEL); text(cl, ('THE REACTOR IS UP THERE', 'I AM NOT DECORATIVE', 'OLDER BROTHER OF THE OTHERS', 'STRONG BUT SENSITIVE')[(i+j) % 4], .10, (x, y+e*.77, F+1.1), (-e, 0, 0), UP, PAINT, BLK, 1)
            continue
        solid(cl, (x-.85, y-.85, z0), (x+.85, y+.85, z0+.35), HULL, shade(k, .8)); lathe(cl, (x, y, z0+.35), [(.80, 0), (.84, .1), (.80, .2), (.68, .26), (.74, .34), (.68, .42), (.60, .5)], 20, HULL, k); r0, r1 = .60, .52; zt = ZS-1.05
        if kind == 'new': cyl(cl, (x, y, z0+.8), (x, y, zt), .56, None, 6, MECH, STEEL); text(cl, 'SPARE', .4, (x, y-.60, F+3), (1, 0, 0), UP, PAINT, YEL, 2)
        elif st == 1: lathe(cl, o+UP*(z0+.85), [(r, h) for q in range(12) for r, h in ((lerp(r0, r1, q/12), (zt-z0-.85)*q/12), (lerp(r0, r1, q/12)-.05, (zt-z0-.85)*(q+.92)/12))], 20, HULL, k, False)
        else: cyl(cl, (x, y, z0+.85), (x, y, zt), r0, r1, 20 if st == 0 else 12, HULL, k if kind != 'paint' else (.10, .45, .42), False, st == 0)
        cyl(col, (x, y, F), (x, y, ZS), .72, None, 8)
        lathe(cl, (x, y, zt), [(.52, 0), (.60, .06), (.54, .12), (.56, .3), (.78, .72), (.95, .82)], 20, HULL, shade(k, 1.08)); [obox(cl, V((x+.66*math.cos(a), y+.66*math.sin(a), zt+.40)), V((-math.sin(a), math.cos(a), 0)), V((math.cos(a)*.5, math.sin(a)*.5, .86)), V((math.cos(a)*.86, math.sin(a)*.86, -.5)), .13, .24, .05, HULL, shade(k, .95)) for a in [q*pi/4 for q in range(8)]]
        box(cl, (x, y, ZS-.115), (1.9, 1.9, .23), HULL, shade(k, .85))
        coolant(x, y, .85)
def arch(p, d, L0, L1, w=.8):
    """round arch from p along d, clear span from L0 to L1, with the wall over it up to the roof"""
    n = 12; m, r = (L0+L1)/2, (L1-L0)/2; t = V((-d[1], d[0], 0)); d = V((*d, 0)); at = lambda u, z, e: V(p)+d*u+t*e*w/2+UP*z; A = [(m-r*math.cos(pi*i/n), ZS+min(r*.62*math.sin(pi*i/n), C-ZS-.35)) for i in range(n+1)]
    for (u0, z0), (u1, z1) in zip(A, A[1:]):
        fc(cl, [at(u0, z0, -1), at(u1, z1, -1), at(u1, z1, 1), at(u0, z0, 1)], (d*(m-(u0+u1)/2)+UP*(ZS-1-(z0+z1)/2)), HULL, shade(BRICKS, R.uniform(.9, 1.3)))
        for e in (-1, 1): fc(cl, [at(u0, z0, e), at(u1, z1, e), at(u1, C, e), at(u0, C, e)], t*e, HULL, shade(BRICKS, R.uniform(.95, 1.25)))
for y in YC:
    for a, b in zip([-HX]+XC, XC+[HX]): arch((a, y, 0), (1, 0), .9 if a > -HX else 0, b-a-(.9 if b < HX else 0))
    [fc(cl, [(x-.9, y+e*.4, ZS), (x+.9, y+e*.4, ZS), (x+.9, y+e*.4, C), (x-.9, y+e*.4, C)], (0, e, 0), HULL, BRICKS) for x in XC for e in (-1, 1)]
for x in XC:
    for a, b in zip([YA]+YC, YC+[YB]): arch((x, a, 0), (0, 1), .9 if a > YA else 0, b-a-(.9 if b < YB else 0))
    [fc(cl, [(x+e*.4, y-.9, ZS), (x+e*.4, y+.9, ZS), (x+e*.4, y+.9, C), (x+e*.4, y-.9, C)], (e, 0, 0), HULL, BRICKS) for y in YC for e in (-1, 1)]
xs, ys = [-HX]+XC+[HX], [YA]+YC+[YB]                                                      # shallow vaults between the arches
for xa, xb in zip(xs, xs[1:]):
    for ya, yb in zip(ys, ys[1:]):
        g = lambda i, j: V((lerp(xa, xb, i/4), lerp(ya, yb, j/4), C-.9+.85*math.sin(pi*i/4)**.7*math.sin(pi*j/4)**.7 if 0 < i < 4 and 0 < j < 4 else C-.9)); k = shade(BRICKS, R.uniform(1.0, 1.25)); [fc(sh, [g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)], -UP, HULL, k) for i in range(4) for j in range(4)]

# ================================================================== LIGHT: a lamp at the foot of the columns beside the paths, and lanterns
for i, x in enumerate(XC):
    for j, y in enumerate(YC): e = 1 if j % 2 else -1; cyl(cl, (x+e*1.25, y, F), (x+e*1.25, y, F+.34), .17, .2, 12, MECH, GUN); cyl(cl, (x+e*1.25, y, F+.34), (x+e*1.25, y, F+.36), .16, None, 12, BAY, OFF)
for wx in WX:                                                                              # ways in from the plant
    fc(sh, [(wx-.96, WL, F), (wx+.96, WL, F), (wx+.96, YA, F), (wx-.96, YA, F)], UP, FLOOR, STEEL, True); fc(sh, [(wx-.96, WL, F+2.6), (wx+.96, WL, F+2.6), (wx+.96, YA, F+2.6), (wx-.96, YA, F+2.6)], -UP, HULL, GREY, True); box(sh, (wx, WL+2, F+2.57), (.3, 2.4, .05), WHITE)
    for e in (-1, 1): fc(sh, [(wx+e*.96, WL, F), (wx+e*.96, YA, F), (wx+e*.96, YA, F+2.6), (wx+e*.96, WL, F+2.6)], (-e, 0, 0), HULL, CREAM, True); solid(sh, (wx+e*.96, YA, F), (wx+e*1.3, YA+.4, F+2.9), PAINT, YEL)
    solid(sh, (wx-1.3, YA, F+2.6), (wx+1.3, YA+.4, F+2.9), PAINT, YEL); sign(sh, (wx, YA+.02, F+3.5), YV, 3., .7, [('ENGINE PLANT  WAY OUT', .22, 0)], GO); solid(sh, (wx-1.2, YA-.3, F), (wx+1.2, YA+2.3, F+.1), HULL, GREY, 0); solid(sh, (wx-1.2, YA+.2, F+.1), (wx+1.2, YA+2.3, F+.2), PAINT, OAK, 0)
    sign(sh, (wx+.955, WL+2., F+1.7), (-1, 0, 0), 2.4, .8, [('CISTERN', .26, .18), ('MIND THE PUDDLE', .14, -.08, YEL), ('IT IS STEEL.  IT IS SHY', .13, -.27, YEL)], NAVY, WHT, .02); [cyl(sh, (wx-.96, WL+.75, F+2.2-.26*i), (wx-.90, WL+.75, F+2.2-.26*i), .09, .075, 14, m) for i, m in enumerate((RED, GREEN))]
    sign(sh, (wx-.955, WL+2.2, F+1.6), (1, 0, 0), 2.3, 1.05, [('GREEN: COME IN', .19, .32, YEL), ('THE REACTOR IS OFF AND THE FOUR', .09, .08), ('LEAD VALVES ARE LOCKED BY HAND', .09, -.07), ('RED: THIS DOOR WILL NOT OPEN', .10, -.26, YEL), ('IT HAS SEEN THE FILM', .08, -.41)], DRED, WHT, .02)
    print('door cut', [hall_out.escape.cut(s, hall_out.escape.frame((wx, YA, F), (0, 1)), (-.955, -.05, .012), (.955, .8, 2.595)) for s in (sh, col)])

# ================================================================== WHAT IT IS FOR: the dump pipes from the reactor
for x, y in halls.CIST['dump']:                                                            # all four under the middle of the reactor (S-156): bore 0.6 m, 2.6 m over the heating and the insulation
    cyl(pr, (x, y, C), (x, y, F+5.4), 1.3, None, 28, HULL, COPPER); cyl(pr, (x, y, F+5.4), (x, y, F+5.0), 1.3, 1.7, 28, HULL, COPPER, False); cyl(pr, (x, y, F+5.01), (x, y, F+5.0), 1.68, None, 28, PAINT, BLK); cyl(pr, (x, y, F+5.0), (x, y, F+4.99), .30, None, 20, PAINT, (.60, .16, .04))
    [cyl(pr, (x, y, F+z), (x, y, F+z+.24), 1.5, None, 28, MECH, GUN) for z in (6.4, 9.2)]; [box(pr, (x+1.42*math.cos(a), y+1.42*math.sin(a), F+5.75), (.16, .16, .2), RED) for a in (0, pi/2, pi, -pi/2)]
    lathe(pr, (x, y, ZS), [(1.35, C-ZS), (1.35, 1.4), (1.78, 1.4), (1.78, C-ZS)], 28, MECH, STEEL, False); lathe(pr, (x, y, ZS), [(1.78, 1.4), (1.92, 1.4), (1.92, 1.55), (1.78, 1.55)], 28, PAINT, YEL, False)      # steel ring where the arches end, 50 mm free of the pipe, which grows when it gets hot
    lathe(pr, (x, y, F), [(2.1, 0), (2.1, .1), (1.9, .1), (1.9, .16)], 32, PAINT, YEL, False)
    box(pr, (x, y, F+.03), (2.4, 2.4, .06), MECH, STEEL); box(col, (x, y, F+.03), (2.4, 2.4, .06)); [cyl(pr, (x+i*1.05, y+j*1.05, F+.06), (x+i*1.05, y+j*1.05, F+.10), .06, None, 6, MECH, GUN) for i in (-1, 1) for j in (-1, 1)]      # splash plate
WARN = [('IF THESE OPEN: RUN', .62, .82, YEL), ('4,000 TONNES A MINUTE OF MOLTEN LEAD', .27, .22), ('EMPTY IN 7 MINUTES.  THE STAIRS TAKE 4', .26, -.24), ('LAST TIME: NEVER.  FINGERS: CROSSED', .24, -.78)]
for y, e in ((PY[1]+2.2, -1), (PY[2]-2.2, 1)):                                             # the same words towards either path
    sign(pr, (0, y+e*.05, F+2.7), (0, e, 0), 7., 2.6, WARN, DRED); box(pr, (0, y-e*.02, F+2.7), (7., .08, 2.6), PAINT, NAVY); text(pr, 'THE OTHER SIDE OF THE SIGN ALSO SAYS RUN', .24, (0, y-e*.07, F+2.6), (e, 0, 0), UP, PAINT, YEL, 2)
    for k in (-1, 1): cyl(pr, (k*3.2, y-e*.12, F), (k*3.2, y-e*.12, F+4.0), .07, None, 8, PAINT, STEEL); box(col, (k*3.2, y-e*.12, F+1), (.2, .2, 2))

# ================================================================== PEOPLE FOUND IT
def post(x, y, a, lines, bg, w=2.2, h=1.2):
    def f(s, c): [cyl(s, (e*w*.4, 0, 0), (e*w*.4, 0, 1.2+h), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]; box(c, (0, 0, .8), (w, .15, 1.6)); sign(s, (0, 0, 1.05+h/2), (0, -1, 0), w, h, lines, bg)
    put(x, y, F, a, f)
post(WX[1]+3.2, YA+5.2, 0, [('COOLANT CISTERN', .22, .38), ('96 COLUMNS, 0 PUDDLES', .15, .1, YEL), ('BUILT FOR THE WORST DAY', .13, -.14), ('USED FOR ALL THE OTHERS', .13, -.34)], NAVY); post(WX[0]-3.2, YA+5.2, 0, [('NO DIVING', .28, .32), ('DEPTH: 0 CM', .18, -.02, YEL), ('DAVE, THIS MEANS YOU', .14, -.32)], DRED)
post(XC[4]-3.2, YC[3]-1.2, -.5, [('THIS HEAD IS NOT DEREK', .17, .36), ('THE NOSE IS A COINCIDENCE', .13, .08, YEL), ('CARVED BY: NOBODY', .13, -.14), ('CHISEL FOUND: YES', .13, -.34, YEL)], NAVY); post(XC[8]-3.4, YC[5]-.8, -.4, [('THE OTHER HEAD', .19, .32), ('ALSO NOT DEREK', .15, 0, YEL), ('RUB THE NOSE FOR LUCK', .13, -.28)], NAVY)
def boat(s, c):                                                                            # gondola, 7 m, steel painted like wood, bolted to the floor at its landing; bow towards +y
    ST = [(-3.6, .1, .9), (-2.8, .45, .55), (-1.2, .72, .42), (.8, .72, .42), (2.4, .45, .6), (3.6, .06, 1.25)]
    for a, b in zip(ST, ST[1:]):
        for e in (-1, 1):
            for sg in (1, -1): f = [(e*a[1], a[0], a[2]), (e*b[1], b[0], b[2]), (e*b[1]*.6, b[0], max(.0, b[2]-.55)), (e*a[1]*.6, a[0], max(.0, a[2]-.55))]; s.face(f[::e*sg], PAINT, BLK if e*sg*e > 0 else shade(BLK, 2.))
            cyl(s, (e*a[1], a[0], a[2]), (e*b[1], b[0], b[2]), .04, None, 6, PAINT, BRASS)
        two_ = [(-a[1]*.62, a[0], max(.03, a[2]-.5)), (a[1]*.62, a[0], max(.03, a[2]-.5)), (b[1]*.62, b[0], max(.03, b[2]-.5)), (-b[1]*.62, b[0], max(.03, b[2]-.5))]; s.face(two_, PAINT, WOOD); s.face(two_[::-1], PAINT, WOOD)
    box(s, (0, -.4, .3), (1.0, .7, .24), CLOTH, DRED, .05); box(s, (0, -.75, .6), (1.0, .14, .6), CLOTH, DRED, .05); box(s, (0, 3.66, 1.45), (.03, .22, .5), MECH, STEEL); box(s, (0, 1.4, .3), (.9, .3, .05), PAINT, WOOD); [text(s, 'TAXI', .2, (e*.735, -.2, .30), (0, e, 0), UP, PAINT, YEL, 2) for e in (-1, 1)]
    eva.suit(s, 0, -2.6, .1, pi, (.75, .75, .78), 'GINO', None, 1., False); cyl(s, (0, -2.6, 1.72), (0, -2.6, 1.74), .24, None, 18, CLOTH, YEL); cabin.blob(s, (0, -2.6, 1.66), (.11, .13, .15), PAINT, (.55, .60, .62), 1, 12); cyl(s, (.35, -2.7, 2.4), (.8, -3.1, -.1), .025, None, 6, PAINT, WOOD); [cabin.blob(s, (e*.05, -2.49, 1.68), (.02, .02, .02), GREEN, OFF, 1, 6) for e in (-1, 1)]
q = proto('Gondola'); boat(q, proto('c')); ITEMS.append(('Gondola', q, M.Translation((-30.4, PY[1]+5.1, F+.10)))); box(col, (-30.4, PY[1]+5.1, F+.35), (1.4, 6.6, .7))
for y in (-1.6, 1.6): box(pr, (-30.4, PY[1]+5.1+y, F+.09), (1.1, .16, .17), MECH, GUN); [cyl(pr, (-30.4+e*.48, PY[1]+5.1+y, F+.17), (-30.4+e*.48, PY[1]+5.1+y, F+.20), .035, None, 6, MECH, STEEL) for e in (-1, 1)]      # what holds it to the floor
for a, b in (((-30.4, PY[1]+1.5, F+1.0), (-31.2, PY[1]+.9, F+.75)), ((-31.2, PY[1]+.9, F+.75), (-31.8, PY[1]+.5, F+1.02))): cyl(pr, a, b, .02, None, 6, CLOTH, CREAM)      # mooring line, in case it changes its mind
def landing(s, c): [cyl(s, (x, y, 0), (x, y, 1.5 if y > 0 else 1.1), .07, None, 8, PAINT, (WHT, DRED)[k % 2]) for k, (x, y) in enumerate(((-1.4, .9), (1.4, .9)))]; box(s, (0, 0, 1.9), (2.6, .06, .8), PAINT, NAVY); [text(s, t, z, (0, -.035, h), (1, 0, 0), UP, PAINT, k, 2) for t, z, h, k in (('GONDOLA', .26, 2.08, YEL), ('GOES NOWHERE.  SINGS ANYWAY', .11, 1.8, WHT), ('FARE: ONE SONG', .11, 1.62, WHT))]; [cyl(s, (e*1.2, .04, 0), (e*1.2, .04, 2.3), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
put(-33.2, PY[1]+1.4, F, pi, landing)
def concert(s, c):                                                                         # a piano on a raft, chairs on the mirror
    box(s, (0, 0, .2), (5.4, 4., .1), PAINT, WOOD); [box(s, (x, 0, .08), (.2, 4., .16), PAINT, OAK) for x in (-2.4, 0, 2.4)]; box(c, (0, 0, .12), (5.4, 4., .25))
    top = [(-.8, -.9), (.8, -.9), (.8, .2), (.35, .7), (.05, 1.3), (-.45, 1.5), (-.8, 1.2)]
    for a, b in zip(top, top[1:]+top[:1]): s.face([(*a, .95), (*b, .95), (*b, 1.25), (*a, 1.25)], PAINT, BLK)
    s.face([(*p, 1.25) for p in top], PAINT, BLK); s.face([(*p, .95) for p in top][::-1], PAINT, BLK); box(s, (0, -1.02, 1.0), (1.55, .3, .08), PAINT, BLK); box(s, (0, -1.05, 1.05), (1.4, .2, .03), PAINT, WHT); [box(s, (-.65+.1*i, -.99, 1.075), (.045, .11, .03), PAINT, BLK) for i in range(14) if i % 7 not in (2, 6)]; [cyl(s, (x, y, .25), (x, y, .95), .06, .08, 10, PAINT, BLK) for x, y in ((-.65, -.7), (.65, -.7), (-.3, 1.1))]; box(c, (0, .2, .75), (1.6, 2.4, 1.0))
    P = [V((-.8, -.6, 1.27)), V((-.8, 1.1, 1.27)), V((.55, 1.0, 2.3)), V((.65, -.5, 2.2))]; s.face(P, PAINT, BLK); s.face(P[::-1], PAINT, BLK); cyl(s, (.55, .3, 1.25), (.55, .3, 2.2), .02, None, 6, MECH, STEEL); box(s, (0, -1.75, .7), (.7, .35, .1), CLOTH, DRED, .03); [box(s, (e*.28, -1.75, .45), (.05, .28, .42), PAINT, BLK) for e in (-1, 1)]
    lathe(s, (2.1, -1.3, .25), [(.16, 0), (.16, .03), (.03, .06), (.03, 1.5), (.12, 1.55)], 12, MECH, BRASS); cyl(s, (2.1, -1.3, 1.8), (2.1, -1.3, 2.1), .09, .05, 10, BAY, OFF)
put(35, YC[4]+4.6, F, .3, concert)
for i in range(4):
    for j in range(3): put(31.2+1.1*i+.3*j, PY[1]+4.4-1.1*j, F, 0, lambda s, c: (box(s, (0, 0, .46), (.44, .44, .05), PAINT, DRED), box(s, (0, -.2, .75), (.44, .04, .5), PAINT, DRED), [cyl(s, (a*.18, b*.18, 0), (a*.18, b*.18, .45), .02, None, 5, PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)], box(c, (0, 0, .4), (.45, .45, .8))))
post(40.2, PY[1]+4., .5, [('PUDDLE MUSIC', .24, .36), ('NO WELLIES NEEDED', .15, .04, YEL), ('THE ECHO KNOWS', .13, -.2), ('ALL THE WORDS', .13, -.38)], (.20, .05, .16))
def drip(s, c): cyl(s, (0, 0, 0), (0, 0, .5), .34, .42, 18, MECH, STEEL, False); cyl(s, (0, 0, .4), (0, 0, .41), .4, None, 18, PAINT, BLK); box(c, (0, 0, .25), (.8, .8, .5)); box(s, (1.0, 0, 1.35), (1.1, .06, .7), PAINT, NAVY); cyl(s, (1.0, .05, 0), (1.0, .05, 1.7), .03, None, 6, PAINT, STEEL); [text(s, t, z, (1.0, -.035, h), (1, 0, 0), UP, PAINT, k, 2) for t, z, h, k in (('DRIP NUMBER', .11, 1.56, WHT), ('4,118,202', .2, 1.32, YEL), ('THE LAST ONE.  FIXED.  WE MISS IT', .05, 1.1, WHT))]
put(-46.8, PY[2]+2.2, F, 0, drip); q_ = random.Random(6)
for cx, cy, n in ((3.6, PY[2]+4.6, 13), (-37, PY[2]-4.4, 7), (27, PY[0]+5, 5), (-4, PY[3]-7, 4)): [stores.duck(pr, cx+.5*math.sqrt(i)*math.cos(i*2.4), cy+.5*math.sqrt(i)*math.sin(i*2.4), WZ-.03, q_.uniform(0, 6), q_.uniform(1.6, 2.6) if i else 7.) for i in range(n)]
post(6.2, PY[2]+2.2, 0, [('DUCK CONFERENCE', .19, .3), ('TODAY: WHO TOOK THE WATER', .12, -.02, YEL), ('QUIET PLEASE', .14, -.3)], GO)
def golf(s, c): cyl(s, (0, 0, .0), (0, 0, .2), 1.8, 1.6, 28, CLOTH, (.03, .26, .13)); cyl(s, (.5, .3, .2), (.5, .3, 2.2), .02, None, 6, PAINT, WHT); s.face([(.5, .3, 2.2), (.5, .3, 1.8), (1.1, .3, 2.0)], CLOTH, DRED); s.face([(1.1, .3, 2.0), (.5, .3, 1.8), (.5, .3, 2.2)], CLOTH, DRED); cabin.disc(s, (.5, .3, .205), (1, 0, 0), YV, .08, PAINT, BLK, 14); [cabin.blob(s, (a, b, z), (.04, .04, .04), PAINT, WHT, 1, 8) for a, b, z in ((-.6, .2, .24), (2.4, .4, .16), (3., -1., .16), (-2.6, .5, .16), (2.2, 1.9, .16))]
put(-24.6, PY[3]-5., F, 0, golf); post(-21.8, PY[3]-3.6, pi, [('HOLE 7', .28, .3), ('WATER HAZARD: IN THEORY', .13, -.04, YEL), ('LAND HAZARD: NO', .15, -.3)], GO)
put(WX[1]-2.6, YA+1.2, F, 0, lambda s, c: ([(cyl(s, (.32*i-.9, f*.13, 0), (.32*i-.9, f*.13, .42), .075, None, 10, PAINT, (GO, YEL, DRED, NAVY, GO, ORANGE)[i])) for i in range(6) for f in (-1, 1)], box(c, (0, 0, .3), (2., .5, .6)), text(s, 'WELLIES.  THEY ARE DRY', .12, (0, -.5, .02), (1, 0, 0), UP, PAINT, WHT, 1)) and None)
sign(sh, (WX[1]-3.1, YA+.02, F+2.1), YV, 2.6, .8, [('WELLIES', .26, .14), ('RETURN THEM DRY.  EASY NOW', .11, -.18, YEL)], NAVY); put(-8.2, YA+1.4, F, 0, lambda s, c: pods.bucket(s, 0, 0, YEL)); put(XP[2]+.4, PY[3]+.2, F+.215, 2.6, lambda s, c: cabin.cat(s, 0, 0, 0)); sign(sh, (0, YB-.02, F+3.6), (0, -1, 0), 8., 2., [('END OF THE CISTERN', .55, .5), ('ABOVE YOU: ONE REACTOR.  THEN YOU GO HOME', .24, -.15, YEL), ('ECHO TESTED DAILY.  DAILY.  DAILY.', .22, -.6)], NAVY)

SOCK += [(f'Light_Niche_W{i}', V((x, WL+2, F+2.2))) for i, x in enumerate(WX)]+[(f'Light_Soft_{i}{j}', V((x, y, F+4.6))) for i, x in enumerate((-50, -30, -10, 10, 30, 50)) for j, y in enumerate((YA+10, YA+40, YA+70)) if (i+j) % 2 == 0 or j == 1]
SOCK += [('Light_Room_Dump1', V((0, PY[1]-1.4, F+4.8))), ('Light_Room_Dump2', V((0, PY[2]+1.4, F+4.8)))]
for g_n in 'NS':                                                                            # feet of the two cooling shafts of the reactor, M-251: two flaps that open if a pipe bursts in the shaft
    (x, y), _ = halls.RCL[g_n]; z = halls.RCL['foot']; q = .865
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): box(sh, (x+sx*q, y+sy*q, (C+z-.55)/2), (2*q+.03 if sy else .03, 2*q+.03 if sx else .03, C-z+.55), PAINT, YEL)      # a collar reaches down out of the vault
    for e in (-1, 1): box(sh, (x+e*.425, y, z-.01), (.835, 1.68, .02), HULL, (.62, .12, .05)); [box(sh, (x+e*.425, y+k, z-.055), (.80, .02, .09), HULL, (.50, .10, .04)) for k in (-.6, -.2, .2, .6)]; [cyl(sh, (x+e*.86, y+k-.08, z-.03), (x+e*.86, y+k+.08, z-.03), .04, None, 10, MECH, STEEL) for k in (-.6, .6)]
    for e in (-1, 1): box(sh, (x+e*(q-.05), y, z-.40), (.05, 1.3, .06), BAY)
    SOCK.append(('Light_Niche_Shaft'+g_n, V((x, y, z-1.2))))
    for w_, h_, k in (('SHAFT '+g_n, .24, .40), ('IF THIS OPENS,', .15, 0), ('BE SOMEWHERE ELSE', .12, -.40)): text(sh, w_, h_, (x, y-k, z-.026), (1, 0, 0), (0, -1, 0), PAINT, WHT, 1)
E = 1.7; hall_out.finish('cistern', 'Coolant cistern', [sh, cl, pr, wa], ITEMS, SOCK, (-HX, WL+.05, F), (HX, YB, C), {'flap': ((-13.6, -331.2, F+E), (-14.25, -332.4, C-1), 24), 'in': ((WX[1], YA+1.2, F+E), (4, -350, F+4), 13), 'long': ((50, PY[1], F+E), (-50, PY[1], F+3), 14), 'dump': ((2, PY[1]-6, F+E), (0, -344, F+4.5), 13), 'head': ((XC[4]+3., YC[3]-5, F+E), (XC[4], YC[3], F+1.6), 15), 'head2': ((XC[8]-1., YC[5]-4.2, F+E), (XC[8], YC[5], F+1.6), 15), 'music': ((32, PY[1]-1, F+E), (35, YC[4]+4, F+1.6), 14), 'boat': ((-24, PY[1], F+E), (-31, PY[1]+13, F+1), 14), 'ducks': ((0, PY[2], F+E), (4, PY[2]+4.6, F+.6), 14), 'golf': ((-20, PY[3]-1, F+E), (-25, PY[3]-5, F+.7), 14), 'fore': ((20, PY[3], F+E), (0, YB, F+3), 13)})
