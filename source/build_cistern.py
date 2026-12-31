"""The coolant cistern under the reactor: 120 x 80 x 12 m and 96 columns, all of it lined with 0.4 m of brick (S-133, A-296), empty and dry, with a floor of black mirror steel that everybody takes for a puddle, waiting for the day the reactor has to be drained. Reached from the lower engine plant on deck 35.
Same origin, axes and deck grid as the shell. Writes interior_cistern.glb, its collider and hall_cistern.json.   usage: python build_cistern.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import halls, mach, cabin, stores, pods, eva, hall_out
H = halls.CIST; WX, WL, LN = H['ways'], H['wall'], H['lining']; HX, YA, YB, F, C = H['hx']-LN, H['y0']+LN, H['y1']-LN, H['floor'], H['z1']-LN; F0 = H['z0']; SILL = H['sill']; WZ = F+.012; pi = math.pi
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
P_ = [(-HX, YA), (HX, YA), (HX, YB), (-HX, YB)]; BUFF = (.52, .43, .30); HOLES = [(x-.96, x+.96) for x in WX]      # the mouths of the two ways in
for (ax, ay), (bx, by) in zip(P_, P_[1:]+P_[:1]):                                          # brick lining: courses of different height, a joint every 5 m so that it may grow
    a, b = V((ax, ay, 0)), V((bx, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = round(L/5); at = lambda u, d, z: a+t*u+n*d+UP*z; hole = [(x0+HX, x1+HX) for x0, x1 in HOLES] if ay == by == YA else []
    us = sorted({round(L*i/m, 4) for i in range(m+1)} | {round(q, 4) for h in hole for q in h})
    for u0, u1 in zip(us, us[1:]):
        q = R.uniform(.92, 1.05); mouth = any(p-.01 < (u0+u1)/2 < r+.01 for p, r in hole)
        for z0, z1, c in ((F, F+1.4, shade(BRICKS, .62)), (F+1.4, F+3., BUFF), (F+3., F+6.4, BUFF), (F+6.4, C, shade(BUFF, 1.12))):
            if mouth and z1 <= H['mouth']+.01: continue
            z0 = max(z0, H['mouth']) if mouth else z0; fc(sh, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, shade(c, q*R.uniform(.95, 1.05))); fc(col, [at(u0, .0, z0), at(u1, .0, z0), at(u1, .0, z1), at(u0, .0, z1)], n, HULL, OFF)
    for i in range(1, m): u = L*i/m; any(p-.1 < u < r+.1 for p, r in hole) or fc(sh, [at(u-.02, .004, F), at(u+.02, .004, F), at(u+.02, .004, C), at(u-.02, .004, C)], n, PAINT, (.10, .085, .07))
    for u0, u1 in zip([0]+[r for _, r in hole], [p for p, _ in hole]+[L]): fc(sh, [at(u0, .006, F+.275), at(u1, .006, F+.275), at(u1, .006, F+.325), at(u0, .006, F+.325)], n, PAINT, YEL)      # as high as the lead may stand
fc(col, [(*p, F) for p in P_], UP, HULL, OFF); fc(col, [(*p, C) for p in P_], -UP, HULL, OFF)
MATS[46] = mk('MirrorSteel', None, (.020, .025, .030), .16, 1.)                              # the floor: stainless plates of 2 x 4 m, coloured dark, polished like a mirror, fine welded joints. Dry: no water may lie where hot coolant or sodium can come down
fc(wa, [(-HX, YA, WZ), (HX, YA, WZ), (HX, YB, WZ), (-HX, YB, WZ)], UP, 46, OFF)
for i in range(1, 60): x = -60+2*i; fc(wa, [(x-.006, YA, WZ+.004), (x+.006, YA, WZ+.004), (x+.006, YB, WZ+.004), (x-.006, YB, WZ+.004)], UP, MECH, GUN)
for j in range(1, 20): y = H['y0']+4*j; fc(wa, [(-HX, y-.006, WZ+.004), (HX, y-.006, WZ+.004), (HX, y+.006, WZ+.004), (-HX, y+.006, WZ+.004)], UP, MECH, GUN)
XC, YC = [-55.+10*i for i in range(12)], [H['y0']+5+10*j for j in range(8)]; PY = [-381., -354., -324., -308.]
def strip(p, q):
    """matt strip 1 m wide on the polished floor from p to q, where people walk, with an arrow every 5 m towards the doors"""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); n = V((-d.y, d.x, 0)); L = (q-p).length; at = lambda u, w, z=.008: p+d*u+n*w+UP*(WZ+z); k = math.ceil(L/5)
    [fc(wa, [at(lerp(0, L, i/k), -.5), at(lerp(0, L, (i+1)/k), -.5), at(lerp(0, L, (i+1)/k), .5), at(lerp(0, L, i/k), .5)], UP, CLOTH, shade((.105, .10, .095), R.uniform(.94, 1.06))) for i in range(k)]
    for e in (-1, 1): fc(wa, [at(0, e*.46, .011), at(L, e*.46, .011), at(L, e*.49, .011), at(0, e*.49, .011)], UP, CLOTH, YEL)
    for i in range(max(1, round(L/5))): u = L*(i+.5)/max(1, round(L/5)); fc(wa, [at(u-.45, -.07, .012), at(u+.02, -.07, .012), at(u+.02, .07, .012), at(u-.45, .07, .012)], UP, CLOTH, YEL); fc(wa, [at(u+.02, -.24, .012), at(u+.42, 0, .012), at(u+.02, .24, .012)], UP, CLOTH, YEL)
for k in (-1, 1):
    for p, q in (((19.6, -374.5), (19.6, -383.)), ((30.5, -374), (19.6, -374)), ((.5, -374), (19.6, -374)), ((30, -307.7), (30, -374.5)), ((56.8, -354), (30.5, -354))): strip((k*p[0], p[1]), (k*q[0], q[1]))
strip((0, -380.9), (0, -374.5)); fc(wa, [(-.5, -374.5, WZ+.008), (.5, -374.5, WZ+.008), (.5, -373.5, WZ+.008), (-.5, -373.5, WZ+.008)], UP, CLOTH, (.105, .10, .095))

# ================================================================== COLUMNS
def head(s, up):
    """stone head 1.7 m high standing on its crown (up=-1) or lying; nobody admits to have carved it"""
    k = shade(STONE, 1.15); u = up; b = lambda p, r, c=k, n=14: cabin.blob(s, (p[0], p[1], .85+u*p[2]), r, HULL, c, 1, n)
    b((0, 0, 0), (.62, .70, .84), k, 22); b((0, -.68, -.05), (.11, .16, .24)); b((0, -.72, -.18), (.16, .13, .10)); [(b((e*.25, -.60, .13), (.13, .09, .075), WHT), b((e*.25, -.675, .13), (.05, .04, .05), BLK, 8), b((e*.26, -.60, .29), (.18, .10, .045), OAK), b((e*.64, 0, .02), (.08, .17, .24))) for e in (-1, 1)]; b((0, -.60, -.42), (.24, .09, .05), shade(DRED, .7)); b((0, -.5, -.64), (.24, .2, .16))
    for i in range(11): a = pi*(i/10); b((.52*math.cos(a), .10-.12, .62+.1*math.sin(a)), (.17, .5, .17), OAK, 8)
def coolant(x, y, h):
    """how high 25,000 t of lead would stand: a yellow line 0.3 m over the floor round the foot of every column"""
    box(cl, (x, y, F+.30), (2*h+.012, 2*h+.012, .05), PAINT, YEL); [text(cl, 'LEAD TO HERE.  HOT', .10, (x, y+e*(h+.004), F+.17), (-e, 0, 0), UP, PAINT, YEL, 1) for e in (-1, 1)]
SAY = ('THE REACTOR IS UP THERE', 'I AM NOT DECORATIVE', 'OLDER BROTHER OF THE OTHERS', 'STRONG BUT SENSITIVE')
for i, x in enumerate(XC):                                                                 # steel columns inside 0.4 m of brick, square, floor to roof; the two rows beside the reactor carry its double walls (S-133) and are thicker
    for j, y in enumerate(YC):
        big = abs(x) == H['heavy']; h = 1.15 if big else .65; k = shade((.46, .44, .40) if big else BUFF, R.uniform(.9, 1.08)); odd = {(2, 5): 'paint', (6, 1): 'spare'}.get((i, j)); k = (.10, .45, .42) if odd == 'paint' else k; zs = [F, F+1.4, F+4.4, F+7.4, C]
        for a, b in zip(zs, zs[1:]): box(cl, (x, y, (a+b)/2), (2*h, 2*h, b-a), HULL, shade(shade(BRICKS, .7) if a == F and odd != 'paint' else k, R.uniform(.94, 1.05)), .03)
        for z in zs[1:-1]: box(cl, (x, y, z), (2*h-.05, 2*h-.05, .05), PAINT, (.10, .085, .07))      # joints of the lining
        box(cl, (x, y, F+1.4), (2*h+.03, 2*h+.03, .12), HULL, shade(BRICKS, 1.1), .02); box(cl, (x, y, C-.15), (2*h+.24, 2*h+.24, .3), HULL, shade(BRICKS, 1.0), .04); box(col, (x, y, (F+C)/2), (2*h, 2*h, C-F)); coolant(x, y, h)
        if odd == 'spare': [text(cl, 'SPARE', .36, (x, y+e*(h+.006), F+2.6), (-e, 0, 0), UP, PAINT, YEL, 2) for e in (-1, 1)]
        if big:
            for e in (-1, 1): box(cl, (x, y+e*(h+.006), F+2.1), (2.1, .02, .5), PAINT, YEL); text(cl, SAY[(i+j) % 4], .12, (x, y+e*(h+.020), F+2.1), (-e, 0, 0), UP, PAINT, BLK, 1)
HEAD = {'head': (-20., -344., .4, -1), 'head2': (20., -334., -.8, 1)}
for x, y, a, up in HEAD.values(): put(x, y, F, a, lambda s, c: (head(s, up), box(c, (0, 0, .85), (1.2, 1.3, 1.7))) and None, cl)
for i in range(24):                                                                        # roof: brick held by steel studs, a joint every 5 m
    for j in range(16):
        x0, x1 = max(-HX, -60+5*i), min(HX, -55+5*i); y0, y1 = max(YA, H['y0']+5*j), min(YB, H['y0']+5*j+5); fc(sh, [(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], -UP, HULL, shade(BUFF, R.uniform(.98, 1.2)))
        for u in (1.25, 3.75):
            for v in (1.25, 3.75): x, y = -60+5*i+u, H['y0']+5*j+v; min(math.dist((x, y), q[0]) for q in (halls.RCL['N'], halls.RCL['S'])) > 1.8 and box(sh, (x, y, C-.03), (.22, .22, .06), MECH, STEEL, 0)
for x in range(-55, 60, 5): fc(sh, [(x-.02, YA, C-.004), (x+.02, YA, C-.004), (x+.02, YB, C-.004), (x-.02, YB, C-.004)], -UP, PAINT, (.10, .085, .07))
for j in range(1, 16): y = H['y0']+5*j; fc(sh, [(-HX, y-.02, C-.004), (HX, y-.02, C-.004), (HX, y+.02, C-.004), (-HX, y+.02, C-.004)], -UP, PAINT, (.10, .085, .07))

# ================================================================== LIGHT: a lamp at the foot of the columns beside the paths, and lanterns
for i, x in enumerate(XC):
    for j, y in enumerate(YC): e = (1 if j % 2 else -1)*(1.5 if abs(x) == H['heavy'] else 1.); cyl(cl, (x+e, y, F), (x+e, y, F+.34), .17, .2, 12, MECH, GUN); cyl(cl, (x+e, y, F+.34), (x+e, y, F+.36), .16, None, 12, BAY, OFF)
ZT, YM = H['mouth'], H['y0']                                                                # top of the mouth in the steel, back of the lining there
DOWN = [(YM-1.80, F0+.2), (YM-1.50, F0+.4), (YM-1.20, SILL)]                               # three steps up in the way, the sill, two down in the cistern
def plug(s, c):
    """the plug door, 0.4 m of lining on a steel leaf, about its hinge pin: the closed door lies along x from .24, its brick towards +y"""
    x0, z0, z1 = .92-.56, .03, 2.20; bx_ = lambda a, b, y0, y1, za, zb, m, q, ch=0.: box(s, ((a+b)/2, (y0+y1)/2, (za+zb)/2), (b-a, y1-y0, zb-za), m, q, ch)
    bx_(x0+.01, x0+1.11, .16, .56, z0, z1-.02, HULL, BUFF, .03); bx_(x0-.12, x0+1.24, .04, .16, z0, z1+.12, HULL, (.42, .10, .05), .02); box(c, (x0+.56, .30, 1.13), (1.36, .52, 2.2))
    for z in (.45, 1.75): bx_(-.06, x0+1.0, -.03, .04, z-.07, z+.07, HULL, GUN, .01); cyl(s, (0, 0, z-.16), (0, 0, z+.16), .055, None, 12, MECH, STEEL)      # hinge arms
    for a, z in ((x0-.07, .25), (x0-.07, 1.2), (x0-.07, 2.2), (x0+1.19, .25), (x0+1.19, 1.2), (x0+1.19, 2.2)): bx_(a-.05, a+.05, -.02, .04, z-.09, z+.09, MECH, STEEL, .008)      # dogs
    for y, n in ((0., -1), (.60, 1)):                                                      # a wheel on either face: from inside by hand, without power
        cyl(s, (x0+.56, .04 if n < 0 else .56, 1.12), (x0+.56, y+n*.05, 1.12), .03, None, 10, MECH, STEEL); P = [V((x0+.56+.21*math.cos(a*pi/8), y+n*.05, 1.12+.21*math.sin(a*pi/8))) for a in range(17)]; [cyl(s, a, b, .016, None, 6, PAINT, YEL) for a, b in zip(P, P[1:])]; [cyl(s, P[a], P[a+8], .011, None, 5, PAINT, YEL) for a in (0, 4)]
    text(s, 'FIRST TURN LIFTS.  THEN PUSH', .058, (x0+.56, .566, 1.62), (-1, 0, 0), UP, PAINT, WHT, 1); text(s, 'COUNT TO ZERO BEFORE SHUTTING', .055, (x0+.56, .034, 1.66), (1, 0, 0), UP, PAINT, WHT, 1); text(s, 'PEOPLE INSIDE, NOT SHEEP', .055, (x0+.56, .034, 1.56), (1, 0, 0), UP, PAINT, YEL, 1)
for wx in WX:                                                                              # ways in from the plant
    y0 = DOWN[0][0]; fc(sh, [(wx-.96, WL, F0), (wx+.96, WL, F0), (wx+.96, y0, F0), (wx-.96, y0, F0)], UP, FLOOR, STEEL, True)
    fc(sh, [(wx-.96, WL, ZT), (wx+.96, WL, ZT), (wx+.96, YA, ZT), (wx-.96, YA, ZT)], -UP, HULL, GREY, True); box(sh, (wx, WL+1.3, ZT-.03), (.3, 1.9, .05), WHITE); fc(sh, [(wx-.96, WL+.05, F0+2.6), (wx+.96, WL+.05, F0+2.6), (wx+.96, WL+.05, ZT), (wx-.96, WL+.05, ZT)], YV, HULL, CREAM, True)
    for (y, z), (y1, _) in zip(DOWN, DOWN[1:]+[(YA, 0)]): solid(sh, (wx-.955, y, z-.2), (wx+.955, y1, z), HULL, GREY, 0); box(sh, (wx, y+.03, z+.004), (1.88, .06, .012), PAINT, YEL)
    solid(sh, (wx-.955, y0+.6, F0), (wx+.955, YA, SILL-.2), HULL, GREY, 0); solid(sh, (wx-.95, YA, F-.02), (wx+.95, YA+.32, SILL-.2), HULL, shade(BRICKS, .8), 0); box(sh, (wx, YA+.29, SILL-.196), (1.88, .06, .012), PAINT, YEL)
    for e in (-1, 1):
        fc(sh, [(wx+e*.96, WL, F0), (wx+e*.96, YA, F0), (wx+e*.96, YA, ZT), (wx+e*.96, WL, ZT)], (-e, 0, 0), HULL, CREAM, True); solid(sh, (min(wx+e*.56, wx+e*.965), YM, SILL), (max(wx+e*.56, wx+e*.965), YA+.01, ZT), HULL, shade(BUFF, .95), 0)      # brick beside the door
        solid(sh, (wx+min(e*.96, e*1.2), YA, F+.35), (wx+max(e*.96, e*1.2), YA+.06, ZT+.2), PAINT, YEL)
    solid(sh, (wx-.56, YM, SILL+2.2), (wx+.56, YA+.01, ZT), HULL, shade(BUFF, .95), 0); solid(sh, (wx-1.2, YA, ZT), (wx+1.2, YA+.06, ZT+.2), PAINT, YEL); sign(sh, (wx, YA+.02, ZT+.62), YV, 3., .7, [('ENGINE PLANT  WAY OUT', .22, 0)], GO); box(sh, (wx, YA+.09, ZT+.1), (1.5, .05, .08), GREEN)
    place(sh, M.Translation((wx-.92, YM-.16, SILL)) @ M.Rotation(-pi/2, 4, 'Z'), plug); cyl(sh, (wx-.30, YM-1.62, F0+.4), (wx-.30, YM-1.62, SILL+.5), .022, None, 8, MECH, STEEL); cabin.blob(sh, (wx-.30, YM-1.62, SILL+.53), (.05, .05, .05), RED, OFF, 1, 8)      # it stands open, held by a bolt while people are inside
    sign(sh, (wx+.955, WL+2.1, F0+1.95), (-1, 0, 0), 2.2, .8, [('CISTERN', .26, .18), ('MIND THE PUDDLE', .14, -.08, YEL), ('IT IS STEEL.  IT IS SHY', .13, -.27, YEL)], NAVY, WHT, .02); [cyl(sh, (wx+.96, WL+.62, F0+2.2-.26*i), (wx+.90, WL+.62, F0+2.2-.26*i), .09, .075, 14, m) for i, m in enumerate((RED, GREEN))]
    sign(sh, (wx-.955, WL+1.30, F0+1.6), (1, 0, 0), 1.9, 1.05, [('GREEN: COME IN', .19, .32, YEL), ('THE REACTOR IS OFF AND THE FOUR', .075, .08), ('LEAD VALVES ARE LOCKED BY HAND', .075, -.07), ('RED: THIS DOOR WILL NOT OPEN', .085, -.26, YEL), ('IT HAS SEEN THE FILM', .08, -.41)], DRED, WHT, .02)

# ================================================================== WHAT IT IS FOR: the dump pipes from the reactor
for x, y in halls.CIST['dump']:                                                            # all four under the middle of the reactor (S-156): bore 0.6 m, 2.6 m over the heating and the insulation
    cyl(pr, (x, y, C), (x, y, F0+5.4), 1.3, None, 28, HULL, COPPER); cyl(pr, (x, y, F0+5.4), (x, y, F0+5.0), 1.3, 1.7, 28, HULL, COPPER, False); cyl(pr, (x, y, F0+5.01), (x, y, F0+5.0), 1.68, None, 28, PAINT, BLK); cyl(pr, (x, y, F0+5.0), (x, y, F0+4.99), .30, None, 20, PAINT, (.60, .16, .04))
    [cyl(pr, (x, y, F0+z), (x, y, F0+z+.24), 1.5, None, 28, MECH, GUN) for z in (6.4, 9.2)]; [box(pr, (x+1.42*math.cos(a), y+1.42*math.sin(a), F0+5.75), (.16, .16, .2), RED) for a in (0, pi/2, pi, -pi/2)]
    lathe(pr, (x, y, C-.35), [(1.35, .35), (1.35, 0), (1.92, 0), (1.92, .35)], 28, MECH, STEEL, False); lathe(pr, (x, y, C-.36), [(1.92, 0), (1.98, 0), (1.98, .12), (1.92, .12)], 28, PAINT, YEL, False)      # steel ring in the roof, 50 mm free of the pipe, which grows when it gets hot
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
post(-22.8, -346., -.5, [('THIS HEAD IS NOT DEREK', .17, .36), ('THE NOSE IS A COINCIDENCE', .13, .08, YEL), ('CARVED BY: NOBODY', .13, -.14), ('CHISEL FOUND: YES', .13, -.34, YEL)], NAVY); post(17.2, -335., -.4, [('THE OTHER HEAD', .19, .38), ('ALSO NOT DEREK', .15, .12, YEL), ('THEY USED TO HOLD UP COLUMNS', .11, -.14), ('BOTH RETIRED.  RUB THE NOSE', .11, -.34)], NAVY)
GX = -40.                                                                                  # the gondola lies between two rows of columns, clear of the strip
def boat(s, c):                                                                            # gondola, 7 m, steel painted like wood, bolted to the floor at its landing; bow towards +y
    ST = [(-3.6, .1, .9), (-2.8, .45, .55), (-1.2, .72, .42), (.8, .72, .42), (2.4, .45, .6), (3.6, .06, 1.25)]
    for a, b in zip(ST, ST[1:]):
        for e in (-1, 1):
            for sg in (1, -1): f = [(e*a[1], a[0], a[2]), (e*b[1], b[0], b[2]), (e*b[1]*.6, b[0], max(.0, b[2]-.55)), (e*a[1]*.6, a[0], max(.0, a[2]-.55))]; s.face(f[::e*sg], PAINT, BLK if e*sg*e > 0 else shade(BLK, 2.))
            cyl(s, (e*a[1], a[0], a[2]), (e*b[1], b[0], b[2]), .04, None, 6, PAINT, BRASS)
        two_ = [(-a[1]*.62, a[0], max(.03, a[2]-.5)), (a[1]*.62, a[0], max(.03, a[2]-.5)), (b[1]*.62, b[0], max(.03, b[2]-.5)), (-b[1]*.62, b[0], max(.03, b[2]-.5))]; s.face(two_, PAINT, WOOD); s.face(two_[::-1], PAINT, WOOD)
    box(s, (0, -.4, .3), (1.0, .7, .24), CLOTH, DRED, .05); box(s, (0, -.75, .6), (1.0, .14, .6), CLOTH, DRED, .05); box(s, (0, 3.66, 1.45), (.03, .22, .5), MECH, STEEL); box(s, (0, 1.4, .3), (.9, .3, .05), PAINT, WOOD); [text(s, 'TAXI', .2, (e*.735, -.2, .30), (0, e, 0), UP, PAINT, YEL, 2) for e in (-1, 1)]
    eva.suit(s, 0, -2.6, .1, pi, (.75, .75, .78), 'GINO', None, 1., False); cyl(s, (0, -2.6, 1.72), (0, -2.6, 1.74), .24, None, 18, CLOTH, YEL); cabin.blob(s, (0, -2.6, 1.66), (.11, .13, .15), PAINT, (.55, .60, .62), 1, 12); cyl(s, (.35, -2.7, 2.4), (.8, -3.1, -.1), .025, None, 6, PAINT, WOOD); [cabin.blob(s, (e*.05, -2.49, 1.68), (.02, .02, .02), GREEN, OFF, 1, 6) for e in (-1, 1)]
q = proto('Gondola'); boat(q, proto('c')); ITEMS.append(('Gondola', q, M.Translation((GX, PY[1]+5.1, F+.10)))); box(col, (GX, PY[1]+5.1, F+.35), (1.4, 6.6, .7))
for y in (-1.6, 1.6): box(pr, (GX, PY[1]+5.1+y, F+.09), (1.1, .16, .17), MECH, GUN); [cyl(pr, (GX+e*.48, PY[1]+5.1+y, F+.17), (GX+e*.48, PY[1]+5.1+y, F+.20), .035, None, 6, MECH, STEEL) for e in (-1, 1)]      # what holds it to the floor
for a, b in (((GX, PY[1]+1.5, F+1.0), (GX-.8, PY[1]+.9, F+.75)), ((GX-.8, PY[1]+.9, F+.75), (GX-1.4, PY[1]+.5, F+1.02))): cyl(pr, a, b, .02, None, 6, CLOTH, CREAM)      # mooring line, in case it changes its mind
def landing(s, c): [cyl(s, (x, y, 0), (x, y, 1.5 if y > 0 else 1.1), .07, None, 8, PAINT, (WHT, DRED)[k % 2]) for k, (x, y) in enumerate(((-1.4, .9), (1.4, .9)))]; box(s, (0, 0, 1.9), (2.6, .06, .8), PAINT, NAVY); [text(s, t, z, (0, -.035, h), (1, 0, 0), UP, PAINT, k, 2) for t, z, h, k in (('GONDOLA', .26, 2.08, YEL), ('GOES NOWHERE.  SINGS ANYWAY', .11, 1.8, WHT), ('FARE: ONE SONG', .11, 1.62, WHT))]; [cyl(s, (e*1.2, .04, 0), (e*1.2, .04, 2.3), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
put(GX-2.8, PY[1]+1.4, F, pi, landing)
def concert(s, c):                                                                         # a piano on a raft, chairs on the mirror
    box(s, (0, 0, .2), (5.4, 4., .1), PAINT, WOOD); [box(s, (x, 0, .08), (.2, 4., .16), PAINT, OAK) for x in (-2.4, 0, 2.4)]; box(c, (0, 0, .12), (5.4, 4., .25))
    top = [(-.8, -.9), (.8, -.9), (.8, .2), (.35, .7), (.05, 1.3), (-.45, 1.5), (-.8, 1.2)]
    for a, b in zip(top, top[1:]+top[:1]): s.face([(*a, .95), (*b, .95), (*b, 1.25), (*a, 1.25)], PAINT, BLK)
    s.face([(*p, 1.25) for p in top], PAINT, BLK); s.face([(*p, .95) for p in top][::-1], PAINT, BLK); box(s, (0, -1.02, 1.0), (1.55, .3, .08), PAINT, BLK); box(s, (0, -1.05, 1.05), (1.4, .2, .03), PAINT, WHT); [box(s, (-.65+.1*i, -.99, 1.075), (.045, .11, .03), PAINT, BLK) for i in range(14) if i % 7 not in (2, 6)]; [cyl(s, (x, y, .25), (x, y, .95), .06, .08, 10, PAINT, BLK) for x, y in ((-.65, -.7), (.65, -.7), (-.3, 1.1))]; box(c, (0, .2, .75), (1.6, 2.4, 1.0))
    P = [V((-.8, -.6, 1.27)), V((-.8, 1.1, 1.27)), V((.55, 1.0, 2.3)), V((.65, -.5, 2.2))]; s.face(P, PAINT, BLK); s.face(P[::-1], PAINT, BLK); cyl(s, (.55, .3, 1.25), (.55, .3, 2.2), .02, None, 6, MECH, STEEL); box(s, (0, -1.75, .7), (.7, .35, .1), CLOTH, DRED, .03); [box(s, (e*.28, -1.75, .45), (.05, .28, .42), PAINT, BLK) for e in (-1, 1)]
    lathe(s, (2.1, -1.3, .25), [(.16, 0), (.16, .03), (.03, .06), (.03, 1.5), (.12, 1.55)], 12, MECH, BRASS); cyl(s, (2.1, -1.3, 1.8), (2.1, -1.3, 2.1), .09, .05, 10, BAY, OFF)
put(40, -334.2, F, .15, concert)
for i in range(4):
    for j in range(3): put(38.1+1.1*i+.3*j, -340.6-1.1*j, F, 0, lambda s, c: (box(s, (0, 0, .46), (.44, .44, .05), PAINT, DRED), box(s, (0, -.2, .75), (.44, .04, .5), PAINT, DRED), [cyl(s, (a*.18, b*.18, 0), (a*.18, b*.18, .45), .02, None, 5, PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)], box(c, (0, 0, .4), (.45, .45, .8))))
post(43.9, -343.6, .4, [('PUDDLE MUSIC', .24, .36), ('NO WELLIES NEEDED', .15, .04, YEL), ('THE ECHO KNOWS', .13, -.2), ('ALL THE WORDS', .13, -.38)], (.20, .05, .16))
def drip(s, c): cyl(s, (0, 0, 0), (0, 0, .5), .34, .42, 18, MECH, STEEL, False); cyl(s, (0, 0, .4), (0, 0, .41), .4, None, 18, PAINT, BLK); box(c, (0, 0, .25), (.8, .8, .5)); box(s, (1.0, 0, 1.35), (1.1, .06, .7), PAINT, NAVY); cyl(s, (1.0, .05, 0), (1.0, .05, 1.7), .03, None, 6, PAINT, STEEL); [text(s, t, z, (1.0, -.035, h), (1, 0, 0), UP, PAINT, k, 2) for t, z, h, k in (('DRIP NUMBER', .11, 1.56, WHT), ('4,118,202', .2, 1.32, YEL), ('THE LAST ONE.  FIXED.  WE MISS IT', .05, 1.1, WHT))]
put(-46.8, PY[2]+2.2, F, 0, drip); q_ = random.Random(6)
for cx, cy, n in ((.4, -319., 13), (-40, -328.4, 7), (27, -376.8, 5), (-3.4, -314.6, 4)): [stores.duck(pr, cx+.5*math.sqrt(i)*math.cos(i*2.4), cy+.5*math.sqrt(i)*math.sin(i*2.4), WZ-.03, q_.uniform(0, 6), q_.uniform(1.6, 2.6) if i else 7.) for i in range(n)]
post(3., -322., 0, [('DUCK CONFERENCE', .19, .3), ('TODAY: WHO TOOK THE WATER', .12, -.02, YEL), ('QUIET PLEASE', .14, -.3)], GO)
def golf(s, c): cyl(s, (0, 0, .0), (0, 0, .2), 1.8, 1.6, 28, CLOTH, (.03, .26, .13)); cyl(s, (.5, .3, .2), (.5, .3, 2.2), .02, None, 6, PAINT, WHT); s.face([(.5, .3, 2.2), (.5, .3, 1.8), (1.1, .3, 2.0)], CLOTH, DRED); s.face([(1.1, .3, 2.0), (.5, .3, 1.8), (.5, .3, 2.2)], CLOTH, DRED); cabin.disc(s, (.5, .3, .205), (1, 0, 0), YV, .08, PAINT, BLK, 14); [cabin.blob(s, (a, b, z), (.04, .04, .04), PAINT, WHT, 1, 8) for a, b, z in ((-.6, .2, .24), (2.4, .4, .16), (3., -1., .16), (-2.6, .5, .16), (2.2, 1.9, .16))]
put(-24.6, PY[3]-5., F, 0, golf); post(-21.8, PY[3]-3.6, pi, [('HOLE 7', .28, .3), ('WATER HAZARD: IN THEORY', .13, -.04, YEL), ('LAND HAZARD: NO', .15, -.3)], GO)
put(WX[1]-2.6, YA+1.2, F, 0, lambda s, c: ([(cyl(s, (.32*i-.9, f*.13, 0), (.32*i-.9, f*.13, .42), .075, None, 10, PAINT, (GO, YEL, DRED, NAVY, GO, ORANGE)[i])) for i in range(6) for f in (-1, 1)], box(c, (0, 0, .3), (2., .5, .6)), text(s, 'WELLIES.  THEY ARE DRY', .12, (0, -.5, .02), (1, 0, 0), UP, PAINT, WHT, 1)) and None)
sign(sh, (WX[1]-3.1, YA+.02, F+2.1), YV, 2.6, .8, [('WELLIES', .26, .14), ('RETURN THEM DRY.  EASY NOW', .11, -.18, YEL)], NAVY); put(-8.2, YA+1.4, F, 0, lambda s, c: pods.bucket(s, 0, 0, YEL)); put(-.6, -306.4, WZ, 2.6, lambda s, c: cabin.cat(s, 0, 0, 0)); sign(sh, (0, YB-.02, F+3.6), (0, -1, 0), 8., 2., [('END OF THE CISTERN', .55, .5), ('ABOVE YOU: ONE REACTOR.  THEN YOU GO HOME', .24, -.15, YEL), ('ECHO TESTED DAILY.  DAILY.  DAILY.', .22, -.6)], NAVY)

SOCK += [(f'Light_Niche_W{i}', V((x, WL+2, F+2.2))) for i, x in enumerate(WX)]+[(f'Light_Soft_{i}{j}', V((x, y, F+4.6))) for i, x in enumerate((-50, -30, -10, 10, 30, 50)) for j, y in enumerate((-374, -344, -314)) if (i+j) % 2 == 0 or j == 1]
SOCK += [('Light_Room_Dump1', V((0, PY[1]-1.4, F+4.8))), ('Light_Room_Dump2', V((0, PY[2]+1.4, F+4.8)))]
for g_n in 'NS':                                                                            # feet of the two cooling shafts of the reactor, M-251: two flaps that open if a pipe bursts in the shaft
    (x, y), _ = halls.RCL[g_n]; z = halls.RCL['foot']; q = .865
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): box(sh, (x+sx*q, y+sy*q, (C+z-.55)/2), (2*q+.03 if sy else .03, 2*q+.03 if sx else .03, C-z+.55), PAINT, YEL)      # a collar reaches down out of the vault
    for e in (-1, 1): box(sh, (x+e*.425, y, z-.01), (.835, 1.68, .02), HULL, (.62, .12, .05)); [box(sh, (x+e*.425, y+k, z-.055), (.80, .02, .09), HULL, (.50, .10, .04)) for k in (-.6, -.2, .2, .6)]; [cyl(sh, (x+e*.86, y+k-.08, z-.03), (x+e*.86, y+k+.08, z-.03), .04, None, 10, MECH, STEEL) for k in (-.6, .6)]
    for e in (-1, 1): box(sh, (x+e*(q-.05), y, z-.40), (.05, 1.3, .06), BAY)
    SOCK.append(('Light_Niche_Shaft'+g_n, V((x, y, z-1.2))))
    for w_, h_, k in (('SHAFT '+g_n, .24, .40), ('IF THIS OPENS,', .15, 0), ('BE SOMEWHERE ELSE', .12, -.40)): text(sh, w_, h_, (x, y-k, z-.026), (1, 0, 0), (0, -1, 0), PAINT, WHT, 1)
E = 1.7; hall_out.finish('cistern', 'Coolant cistern', [sh, cl, pr, wa], ITEMS, SOCK, (-H['hx'], WL+.05, F0), (H['hx'], H['y1'], H['z1']), {'flap': ((-13.6, -331.2, F+E), (-14.25, -332.4, C-1), 24), 'in': ((WX[1], YA+1.2, F+E), (4, -350, F+4), 13), 'plug': ((WX[1]+2., YA+5., F+E), (WX[1]-.2, YA, F+1.7), 20), 'way': ((WX[1]+.4, WL+.5, F0+E), (WX[1]-.1, YA, F+1.4), 14), 'long': ((50, PY[1], F+E), (-50, PY[1], F+3), 14), 'dump': ((2, PY[1]-6, F+E), (0, -344, F+4.5), 13), 'head': ((-20., -350.5, F+E), (-20.4, -344, F+1.2), 15), 'head2': ((19., -340, F+E), (20, -334, F+1.2), 15), 'music': ((40.5, -347, F+E), (40, -334, F+1.4), 16), 'boat': ((-34, PY[1], F+E), (-41, PY[1]+11, F+1), 14), 'ducks': ((-1, PY[2]-1, F+E), (1, PY[2]+4.6, F+.6), 14), 'golf': ((-20, PY[3]-1, F+E), (-25, PY[3]-5, F+.7), 14), 'fore': ((20, PY[3], F+E), (0, YB, F+3), 13)})
