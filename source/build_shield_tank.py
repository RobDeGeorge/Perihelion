"""The shield tank between the reactor and the crew rooms above it: 114 x 78 x 20 m of water. A dry glass tunnel leads from the gallery of the upper engine plant on deck 13 to a glass dome and an end room with a refuge.
Same origin, axes and deck grid as the shell. Writes interior_shield.glb, its collider and hall_shield.json.   usage: python build_shield_tank.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import halls, mach, cabin, stores, pods, eva, hall_out
H = halls.SHIELD; HX, YA, YB, F, C, X, G, WL = (H[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'x', 'deck', 'wall')); DY, DR = H['dome']; YE = YB-8.; WZ = C-.5
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); OAK = (.22, .13, .06); BRASS = (.62, .42, .12); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SKYB = (.12, .32, .50); WEED = (.05, .22, .08); SAND = (.50, .42, .26); GWH = (.16, .24, .34)
TEAM, TEAM2 = (.06, .30, .32), (.14, .48, .50)
HAZE, RAY, NET, PANE = 40, 41, 42, 43
MATS[HAZE] = mk('WaterDepth', None, (.01, .10, .13), 1, 0, (.02, .20, .26), .30, alpha=.25); MATS[RAY] = mk('WaterRay', None, (0, 0, 0), 1, 0, (.35, .85, .95), 2.5, alpha=.05); MATS[NET] = mk('WaterNet', None, (0, 0, 0), 1, 0, (.45, .95, 1), 5, alpha=.30); MATS[PANE] = mk('TankGlass', None, (.10, .42, .46), .05, 0, alpha=.10)
sh, tn, pr, wa = [Sec('Shield_'+n) for n in ('Shell', 'Tunnel', 'Props', 'Water')]; ITEMS = []; SOCK = []; R.seed(91)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); _ob = obox; pi = math.pi
def obox(*a, **k): _ob(*(a if len(a) > 8 else (*a, HULL, OFF)), **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def two(s, p, mat, c): p = [V(q) for q in p]; s.face(p, mat, c); s.face(p[::-1], mat, c)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def put(x, y, z, a, fn, s=None): place(s or pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)

# ================================================================== THE TANK: seen from the tunnel only, so no collision
P_ = [(-HX, YA), (HX, YA), (HX, YB), (-HX, YB)]
for (ax, ay), (bx, by) in zip(P_, P_[1:]+P_[:1]):
    a, b = V((ax, ay, 0)), V((bx, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = round(L/6); at = lambda u, d, z: a+t*u+n*d+UP*z
    for i in range(m):
        for j in range(3): z0, z1 = lerp(F, C, j/3), lerp(F, C, (j+1)/3); fc(sh, [at(L*i/m, 0, z0), at(L*(i+1)/m, 0, z0), at(L*(i+1)/m, 0, z1), at(L*i/m, 0, z1)], n, HULL, shade((.30, .42, .44), R.uniform(.85, 1.1)*(.8+.1*j)))
        if i and not (abs(t.x) > .5 and abs((a+t*L*i/m).x-X) < 3.4): obox(sh, at(L*i/m, 0, F), t, n, UP, .3, .7, C-F, HULL, (.24, .34, .36))
for i in range(19):
    for j in range(13):
        x0, x1, y0, y1 = -HX+2*HX*i/19, -HX+2*HX*(i+1)/19, YA+(YB-YA)*j/13, YA+(YB-YA)*(j+1)/13
        fc(sh, [(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], UP, HULL, shade((.30, .40, .40), R.uniform(.8, 1.1))); fc(sh, [(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], -UP, HULL, shade(STEEL, .5))
R0 = V((X, DY, 0)); BT = halls.SHIELD_TRUSS; TR = [(y, .45) for y in BT['y']]+[(y, .6) for y in BT['heavy']]; clear = lambda y, r=.8: all(abs(y-q) > r+w for q, w in TR)
def strut(a, b, w, c):                                                                     # square box from a to b in a plane across the ship
    a, b = V(a), V(b); d = (b-a).normalized(); n = V((0, 1, 0)).cross(d); obox(sh, (a+b)/2-n*w, V((0, 1, 0)), d, n, w, (b-a).length/2, 2*w, HULL, c)
JK = ('IN TRUSS WE TRUST', 'HOLDING IT SINCE LAUNCH', 'DO NOT TICKLE', 'I LIFT, BRO', 'NOT A CLIMBING FRAME', 'STILL HOLDING')
for i, (y, w) in enumerate(sorted(TR)):                                                    # steel trusses that carry the water from wall to wall, sheet S-132
    lo, hi = F+w, C-w; k = shade(YEL, .75) if w > .5 else shade((.42, .50, .50), R.uniform(.9, 1.1)); xs = sorted({e*x for x in BT['x'] for e in (-1, 1)})
    for z in (lo, hi): box(sh, (0, y, z), (2*HX-.1, 2*w, 2*w), HULL, k)
    for x in xs: x = max(-HX+w, min(HX-w, x)); box(sh, (x, y, (lo+hi)/2), (2*w-.06, 2*w-.06, hi-lo-2*w), HULL, k); [box(sh, (x, y, z), (2*w+1.1, 2*w+.06, 2*w+.9), HULL, shade(k, .9)) for z in (lo+.35, hi-.35)]
    for a, b in zip(xs, xs[1:]):
        up = abs(b) < abs(a) if abs((a+b)/2) > BT['x'][3] else abs(b) > abs(a)             # they rise towards x 35.5
        if (a, b) == (BT['x'][1], BT['x'][2]): up = False                                  # and leave room for the tunnel here
        strut((a, y, lo if up else hi), (b, y, hi if up else lo), w-.05, shade(k, .95))
    for e in (-1, 1): d = V((0, e, 0)); [(text(sh, str(i+1), .6, (x, y+e*(w-.015), F+8.6), (-e, 0, 0), UP, PAINT, WHT, 1), text(sh, 'TRUSS', .17, (x, y+e*(w-.015), F+9.3), (-e, 0, 0), UP, PAINT, YEL, 1)) for x in xs[4:8]]; text(sh, JK[i % 6], .42, (22.6, y+e*(w+.012), lo), (-e, 0, 0), UP, PAINT, WHT, 1)
for z in (F+.45, C-.45): box(sh, (0, YB-.45, z), (2*HX-.1, .9, .9), HULL, (.40, .48, .48))      # the forward wall carries its part as a girder
T_ = (2*HX*(YB-YA)*(WZ-F)); TONS = round(T_/1000)*1000; print('tonnes', TONS)
fc(wa, [(-HX, YA, WZ), (HX, YA, WZ), (HX, YB, WZ), (-HX, YB, WZ)], -UP, WATER, OFF)
for d in (9.5, 18., 30., 42., 56.):                                                   # the water gets bluer with distance
    for e in (-1, 1): x = X+e*d; abs(x) < HX-1 and fc(wa, [(x, YA, F), (x, YB, F), (x, YB, WZ), (x, YA, WZ)], (-e, 0, 0), HAZE, OFF)
r_ = random.Random(4); g_ = {}; s_ = 1.9; NX, NY = 22, 40                                   # net of light on the floor
P = lambda i, j: g_.setdefault((i, j), V((X-21+(i+.5*(j % 2)+r_.uniform(-.3, .3))*s_, YA+1+(j+r_.uniform(-.3, .3))*s_, F+.03+.002*((i+j) % 3))))
def ribbon(p, q): w = UP.cross(q-p).normalized()*r_.uniform(.03, .085); m = (p+q)/2+w*r_.uniform(-4, 4); wa.face([p-w*.4, m-w, m+w, p+w*.4], NET, OFF); wa.face([m-w, q-w*.4, q+w*.4, m+w], NET, OFF)
for j in range(NY):
    for i in range(NX): o = j % 2; [ribbon(P(i, j), P(*q)) for q in ((i+1, j), (i+o, j+1), (i+o-1, j+1)) if q[0] >= 0 and r_.random() < .8]
for x, y in ((X-6, -378), (X+7, -366), (X-9, -360), (X+11, -346), (X-8, -330), (X+8, -324), (X-14, -339), (X+20, -330), (X+20, -360), (X-19, -324)): cyl(sh, (x, y, F), (x, y, F+.5), .32, .26, 14, PAINT, STEEL); cyl(sh, (x, y, F+.5), (x, y, F+.52), .22, None, 14, STRIP, OFF); cyl(wa, (x, y, F+.6), (x+r_.uniform(-1, 1), y+r_.uniform(-1, 1), WZ-.1), .25, 1.7, 14, RAY, OFF, False)

# ================================================================== THE WAY IN, THE TUNNEL
fc(sh, [(X-.96, WL, G), (X+.96, WL, G), (X+.96, YA, G), (X-.96, YA, G)], UP, FLOOR, STEEL, True); fc(sh, [(X-.96, WL, G+2.6), (X+.96, WL, G+2.6), (X+.96, YA, G+2.6), (X-.96, YA, G+2.6)], -UP, HULL, GREY, True); box(sh, (X, WL+2, G+2.57), (.3, 2.4, .05), WHITE)
for e in (-1, 1):
    fc(sh, [(X+e*.96, WL, G), (X+e*.96, YA, G), (X+e*.96, YA, G+1.2), (X+e*.96, WL, G+1.2)], (-e, 0, 0), PAINT, SKYB); fc(sh, [(X+e*.96, WL, G+1.2), (X+e*.96, YA, G+1.2), (X+e*.96, YA, G+2.6), (X+e*.96, WL, G+2.6)], (-e, 0, 0), HULL, CREAM); fc(col, [(X+e*.96, WL, G), (X+e*.96, YA, G), (X+e*.96, YA, G+2.6), (X+e*.96, WL, G+2.6)], (-e, 0, 0), HULL, OFF)
print('door cut', hall_out.escape.cut(sh, hall_out.escape.frame((X, YA, G), (0, 1)), (-.955, -.05, .012), (.955, .8, 2.595)))
sign(sh, (X+.955, WL+2., G+1.7), (-1, 0, 0), 2.4, .8, [('SHIELD TANK', .24, .18), ('YOU ARE ABOUT TO BE', .13, -.06, YEL), ('SURROUNDED', .13, -.25, YEL)], NAVY, WHT, .02); sign(sh, (X-.955, WL+2., G+1.7), (1, 0, 0), 2.4, .8, [('THE REACTOR IS UNDER THE FLOOR', .13, .2), ('THE CAPTAIN IS OVER THE ROOF', .13, 0), ('THIS WATER KEEPS THEM APART', .13, -.2, YEL)], DRED, WHT, .02)
RT, ZC = 2.25, G+1.; A0 = -math.asin(1./RT); NA = 14; arc = lambda i, r=RT: (r*math.cos(lerp(A0, pi-A0, i/NA)), ZC+r*math.sin(lerp(A0, pi-A0, i/NA)))      # the glass, from floor to floor
W2 = arc(0)[0]
def arch(y, r0, r1, w, c=YEL):
    """steel ring round the tunnel"""
    for i in range(NA):
        (x0, z0), (x1, z1), (u0, v0), (u1, v1) = arc(i, r0), arc(i+1, r0), arc(i, r1), arc(i+1, r1); a, b, p, q = [lambda e, k=k: V((X+k[0], y+e*w/2, k[1])) for k in ((x0, z0), (x1, z1), (u0, v0), (u1, v1))]
        fc(tn, [a(-1), b(-1), b(1), a(1)], V((-(x0+x1), 0, 2*ZC-z0-z1)), PAINT, c); fc(tn, [p(-1), q(-1), q(1), p(1)], V(((x0+x1), 0, z0+z1-2*ZC)), PAINT, c); [fc(tn, [a(e), b(e), q(e), p(e)], (0, e, 0), PAINT, shade(c, .8)) for e in (-1, 1)]
def tunnel(y0, y1):
    n = max(1, round((y1-y0)/3))
    for k in range(n):
        ya, yb = lerp(y0, y1, k/n), lerp(y0, y1, (k+1)/n)
        for i in range(NA): (xa, za), (xb, zb) = arc(i), arc(i+1); fc(tn, [(X+xa, ya, za), (X+xb, ya, zb), (X+xb, yb, zb), (X+xa, yb, za)], V((-xa-xb, 0, 2*ZC-za-zb)), PANE, OFF)
        arch(ya+(.24 if y0 == YA and not k else 0), RT-.07, RT+.16, .22, TEAM2 if k % 3 else YEL); fc(tn, [(X-W2, ya, G), (X+W2, ya, G), (X+W2, yb, G), (X-W2, yb, G)], UP, FLOOR, shade(STEEL, R.uniform(.92, 1.05)))
        for e in (-1, 1): box(tn, (X+e*(W2-.12), (ya+yb)/2, G+.05), (.1, yb-ya-.5, .05), BAY); cyl(tn, (X+e*(W2+.12), (ya+yb)/2-.9, G+1.02), (X+e*(W2+.12), (ya+yb)/2+.9, G+1.02), .03, None, 8, PAINT, WHT)
        box(tn, (X, (ya+yb)/2, G+3.13), (.22, 1.2, .05), WHITE); solid(tn, (X-W2-.1, ya, G-.55), (X+W2+.1, yb, G-.02), HULL, GREY, 0, False)
        if k % 2: [cyl(tn, (X+e*1.6, ya, F), (X+e*1.2, ya, G-.5), .16, None, 10, HULL, OFF) for e in (-1, 1)]; box(tn, (X, ya, G-.8), (3.4, .4, .5), HULL, GREY)
    arch(y1, RT-.07, RT+.16, .22, YEL); fc(col, [(X-W2, y0, G), (X+W2, y0, G), (X+W2, y1, G), (X-W2, y1, G)], UP, HULL, OFF); fc(col, [(X-W2, y0, G+3.1), (X+W2, y0, G+3.1), (X+W2, y1, G+3.1), (X-W2, y1, G+3.1)], -UP, HULL, OFF)
    for e in (-1, 1): fc(col, [(X+e*W2, y0, G), (X+e*W2, y1, G), (X+e*W2, y1, G+3.1), (X+e*W2, y0, G+3.1)], (-e, 0, 0), HULL, OFF)
Y1, Y2 = DY-DR*.94, DY+DR*.94; tunnel(YA, Y1); tunnel(Y2, YE)
for y, d in ((YA+.02, 1),):                                                                # where the passage opens into the glass
    for e in (-1, 1): fc(tn, [(X+e*.96, y, G), (X+e*RT*1.02, y, G), (X+e*RT*1.02, y, G+3.4), (X+e*.96, y, G+3.4)], (0, d, 0), HULL, TEAM); fc(col, [(X+e*.96, y, G), (X+e*W2, y, G), (X+e*W2, y, G+3.1), (X+e*.96, y, G+3.1)], (0, d, 0), HULL, OFF); solid(tn, (X+e*.96, y, G), (X+e*1.16, y+.12, G+2.7), PAINT, YEL)
    fc(tn, [(X-.96, y, G+2.6), (X+.96, y, G+2.6), (X+.96, y, G+3.4), (X-.96, y, G+3.4)], (0, d, 0), HULL, TEAM); fc(col, [(X-.96, y, G+2.6), (X+.96, y, G+2.6), (X+.96, y, G+3.1), (X-.96, y, G+3.1)], (0, d, 0), HULL, OFF); solid(tn, (X-1.16, y, G+2.6), (X+1.16, y+.12, G+2.8), PAINT, YEL)

# ================================================================== THE DOME
NS, NV = 48, 14; sp = lambda i, j, r=DR: V((X+r*math.cos(2*pi*i/NS)*math.cos(pi/2*j/NV), DY+r*math.sin(2*pi*i/NS)*math.cos(pi/2*j/NV), G+.35+r*math.sin(pi/2*j/NV)))
gap = lambda i: min(abs(i+.5-12), abs(i+.5-36)) < 2.6                                       # where the two tunnels join
for i in range(NS):
    a, b = 2*pi*i/NS, 2*pi*(i+1)/NS; q = lambda t, r, z: V((X+r*math.cos(t), DY+r*math.sin(t), z))
    for j in range(NV):
        if gap(i) and j < 4: continue
        p = [sp(i, j), sp(i+1, j), sp(i+1, j+1), sp(i, j+1)]; p = p[:3] if j == NV-1 else p; fc(tn, p, V((X, DY, G))-(p[0]+p[2])/2, PANE, OFF)
    if not gap(i): fc(tn, [q(a, DR, G), q(b, DR, G), q(b, DR, G+.35), q(a, DR, G+.35)], q((a+b)/2, -1, 0)-V((X, DY, 0)), PAINT, TEAM2); fc(col, [q(a, DR-.1, G), q(b, DR-.1, G), q(b, DR-.1, G+4), q(a, DR-.1, G+4)], q((a+b)/2, -1, 0)-V((X, DY, 0)), HULL, OFF)
    fc(tn, [q(a, 0, G), q(a, DR+.3, G), q(b, DR+.3, G)], UP, FLOOR if i % 4 < 2 else PAINT, STEEL if i % 4 < 2 else SKYB); fc(col, [q(a, 0, G), q(a, DR+.3, G), q(b, DR+.3, G)], UP, HULL, OFF); fc(tn, [q(a, DR+.3, G-.7), q(b, DR+.3, G-.7), q(b, DR+.3, G), q(a, DR+.3, G)], q((a+b)/2, 1, 0)-V((X, DY, 0)), HULL, GREY)
for i in range(0, NS, 4):                                                                  # ribs of the dome
    for j in range(4 if i in (12, 36) else 0, NV-1): a, b = sp(i, j, DR+.03), sp(i, j+1, DR+.03); cyl(tn, a, b, .09, None, 6, PAINT, TEAM2 if i % 12 else YEL, False)
for j in (4, 9, 13): [cyl(tn, sp(i, j, DR+.03), sp(i+1, j, DR+.03), .07, None, 6, PAINT, TEAM2, False) for i in range(NS)]
for e in (-1, 1):                                                                          # collars where the tunnels meet the dome
    y = DY+e*DR*.94
    for i in range(NA): (xa, za), (xb, zb), (ua, va), (ub, vb) = arc(i, RT-.1), arc(i+1, RT-.1), arc(i, RT+.95), arc(i+1, RT+.95); two(tn, [(X+xa, y-e*.02, za), (X+xb, y-e*.02, zb), (X+ub, y-e*.35, vb), (X+ua, y-e*.35, va)], PAINT, YEL if i % 2 else BLK)
    for g in (-1, 1): fc(col, [(X+g*W2, y, G), (X+g*2.9, y-e*.3, G), (X+g*2.9, y-e*.3, G+4), (X+g*W2, y, G+4)], (0, -e, 0), HULL, OFF)
[cyl(tn, (X+6*math.cos(a), DY+6*math.sin(a), F), (X+6*math.cos(a), DY+6*math.sin(a), G-.6), .3, None, 12, HULL, OFF) for a in [i*pi/4 for i in range(8)]]
for a0, a1 in ((-62, 62), (118, 242)):                                                     # benches round the edge
    for k in range(10): a, b = math.radians(lerp(a0, a1, k/10)), math.radians(lerp(a0, a1, (k+1)/10)); m = (a+b)/2; e = V((math.cos(m), math.sin(m), 0)); t = V((-e.y, e.x, 0)); o = V((X, DY, G)); obox(tn, o+e*6.6, t, e, UP, .62, .45, .4, PAINT, NAVY); obox(tn, o+e*6.6+UP*.4, t, e, UP, .6, .45, .12, CLOTH, (SKYB, TEAM2)[k % 2]); obox(col, o+e*6.6, t, e, UP, .62, .45, .52)
def middle(s, c):                                                                          # round table with a model of the ship under glass
    cyl(s, (0, 0, 0), (0, 0, .7), .35, .25, 20, PAINT, NAVY); cyl(s, (0, 0, .7), (0, 0, .78), 1.3, None, 36, PAINT, WOOD); cyl(c, (0, 0, 0), (0, 0, .78), 1.3, None, 12); [cabin.mug(s, .9*math.cos(a), .9*math.sin(a), .78, k) for a, k in ((.4, DRED), (2.2, YEL), (3.6, SKYB))]; stores.duck(s, 0, 0, .78, .7, 5.); [stores.duck(s, .45*math.cos(a), .45*math.sin(a), .78, a+1.6, 1.8) for a in (0, .5, 1., 1.5, 2.)]
put(X, DY, G, 0, middle)
def post(x, y, a, lines, bg, w=1.9, h=1.1):
    def f(s, c): [cyl(s, (e*w*.4, 0, 0), (e*w*.4, 0, 1.2+h), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]; box(c, (0, 0, .8), (w, .15, 1.6)); sign(s, (0, .0, 1.05+h/2), (0, -1, 0), w, h, lines, bg)
    put(x, y, G, a, f)
post(X+3.6, DY-4.2, .5, [('THE DEEP END', .26, .32), ('GERALD PASSES TWICE A MINUTE', .12, .02, YEL), ('ONCE FORWARDS.  ONCE NOT', .12, -.16), ('PLEASE DO NOT TELL HIM', .12, -.34, YEL)], NAVY); post(X-3.6, DY+4.2, pi+.5, [('SEAFOOD NIGHT', .22, .32), ('CANCELLED AFTER COMPLAINTS', .12, .02, YEL), ('FROM THE OTHER SIDE', .12, -.16, YEL), ('OF THE GLASS', .12, -.34, YEL)], DRED)
put(X+5.0, DY+2.2, G, -1.9, lambda s, c: (cyl(s, (0, 0, 0), (0, 0, 1.1), .05, None, 8, PAINT, STEEL), cyl(s, (0, 0, 0), (0, 0, .04), .28, None, 16, PAINT, BLK), obox(s, V((0, 0, 1.15)), V((1, 0, 0)), V((0, 1, .12)), UP, .09, .38, .16, PAINT, BRASS), cyl(s, (0, -.38, 1.23), (0, -.5, 1.22), .05, None, 10, PAINT, BLK), box(c, (0, 0, .6), (.4, .4, 1.2)))); put(X-6.55, DY-1., G+.52, .2, lambda s, c: cabin.cat(s, 0, 0, 0))

# ================================================================== THE END ROOM
X0, X1, H1 = X-4.6, X+4.6, G+3.9
for ax, ay, bx, by in ((X1, YE, X1, YB-.15), (X1, YB-.15, X0, YB-.15), (X0, YB-.15, X0, YE)): d = V((bx-ax, by-ay, 0)).normalized(); n = V((-d.y, d.x, 0)); [fc(tn, [(ax, ay, a), (bx, by, a), (bx, by, b), (ax, ay, b)], n, m, c) for a, b, m, c in ((G, G+1.2, PAINT, SKYB), (G+1.2, H1, HULL, CREAM))]; fc(col, [(ax, ay, G), (bx, by, G), (bx, by, H1), (ax, ay, H1)], n, HULL, OFF); abs(d.x) < .5 and fc(tn, [(ax-n.x*.12, ay, G-.6), (bx-n.x*.12, by, G-.6), (bx-n.x*.12, by, H1+.2), (ax-n.x*.12, ay, H1+.2)], -n, HULL, OFF)
fc(tn, [(X0, YE, G), (X1, YE, G), (X1, YB, G), (X0, YB, G)], UP, FLOOR, STEEL, True); fc(tn, [(X0, YE, H1), (X1, YE, H1), (X1, YB, H1), (X0, YB, H1)], -UP, HULL, GREY, True); fc(tn, [(X0, YE, H1+.2), (X1, YE, H1+.2), (X1, YB, H1+.2), (X0, YB, H1+.2)], UP, HULL, GREY)
for yy, n in ((YE+.02, 1), (YE-.02, -1)):                                                   # aft wall: panels beside and over the arch, corners filled by a yellow ring
    for e in (-1, 1): fc(tn, [(X+e*RT, yy, G-.6), (X+e*4.6, yy, G-.6), (X+e*4.6, yy, H1+.2), (X+e*RT, yy, H1+.2)], (0, n, 0), HULL, TEAM)
    fc(tn, [(X-RT, yy, ZC+RT-.02), (X+RT, yy, ZC+RT-.02), (X+RT, yy, H1+.2), (X-RT, yy, H1+.2)], (0, n, 0), HULL, TEAM)
    pj = lambda x, z: (RT if x > 0 else -RT, z) if z < ZC else (x*RT/max(abs(x), z-ZC), ZC+(z-ZC)*RT/max(abs(x), z-ZC))
    for i in range(NA):
        a, b = arc(i, RT-.05), arc(i+1, RT-.05); p, q = pj(*a), pj(*b); fc(tn, [(X+x, yy, z) for x, z in (a, b, q, p)], (0, n, 0), HULL, TEAM)
        if abs(p[0]-q[0]) > .01 and abs(p[1]-q[1]) > .01: k = (RT if p[0]+q[0] > 0 else -RT, ZC+RT); fc(tn, [(X+x, yy, z) for x, z in (p, k, q)], (0, n, 0), HULL, TEAM)
for e in (-1, 1): fc(col, [(X+e*W2, YE, G), (X+e*4.6, YE, G), (X+e*4.6, YE, H1), (X+e*W2, YE, H1)], (0, 1, 0), HULL, OFF)
box(tn, (X, YE+3.4, H1-.05), (4., .4, .06), WHITE); solid(tn, (X-4.4, YB-6.6, G), (X-3.75, YB-2.6, G+.45), PAINT, NAVY); box(tn, (X-4.07, YB-4.6, G+.5), (.62, 3.9, .1), CLOTH, SKYB)
cyl(tn, (X+4.62, YB-4.4, G+1.5), (X+4.35, YB-4.4, G+1.5), 1.1, None, 32, MECH, STEEL); cyl(tn, (X+4.35, YB-4.4, G+1.5), (X+4.28, YB-4.4, G+1.5), .95, .9, 32, PAINT, YEL); handwheel(tn, (X+4.1, YB-4.4, G+1.5), (-1, 0, 0), .45); box(col, (X+4.4, YB-4.4, G+1.5), (.5, 2.2, 3.)); sign(tn, (X+4.58, YB-4.4, G+3.1), (-1, 0, 0), 2.8, .7, [('WET DOOR', .26, .12), ('WATER ON THE OTHER SIDE.  ALL OF IT', .1, -.18, YEL)], DRED)
sign(tn, (X-4.58, YB-4.6, G+2.3), (1, 0, 0), 3.4, 1.5, [('GERALDS FAN CLUB', .27, .45, YEL), ('MEMBERS: 212', .18, .1), ('MEETINGS: HERE', .18, -.14), ('BRING A PUMP', .18, -.4, YEL)], (.10, .20, .30)); sign(tn, (X, YE+.03, G+3.55), (0, 1, 0), 3.4, .5, [('WAY OUT: BACK THROUGH THE FISH', .17, 0)], GO)
for i, (k, n) in enumerate(((YEL, 'DRIP'), (ORANGE, 'DROP'))): put(X-3.3, YE+.6, G, 0, lambda s, c: (eva.suit(s, 0, 0, 0, 0, k, n), box(c, (0, 0, .9), (.7, .5, 1.8)))) if i == 0 else put(X+3.3, YE+.6, G, pi, lambda s, c: (eva.suit(s, 0, 0, 0, 0, k, n), box(c, (0, 0, .9), (.7, .5, 1.8))))

# ================================================================== IN THE WATER
def loop(name, rate, x, y, z, r, fn, a=0.):
    """goes round in a circle, nose (+y) along its way"""
    q = proto(name); c = proto('c'); q.mat(M.Translation((r, 0, 0)) @ M.Rotation(0 if rate > 0 else pi, 4, 'Z')); fn(q, c); q.mat(M()); ITEMS.append((f'Spin_Y_{rate}_{name}', q, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z')))
def gerald(s, c):                                                                          # an inflatable whale, 15 m
    prof = [(-6.6, .30), (-5.4, .55), (-4., 1.0), (-2., 1.75), (0, 2.25), (2., 2.45), (4., 2.35), (5.6, 1.9), (6.7, 1.15), (7.2, .4), (7.3, 0)]; n = 26; ln = [(y, r, .55*max(0, -y/6.6)**2) for y, r in prof]
    for (y0, r0, u0), (y1, r1, u1) in zip(ln, ln[1:]):
        for i in range(n): a, b = 2*pi*i/n, 2*pi*(i+1)/n; q = [V((r*math.cos(t), y, r*.88*math.sin(t)+u)) for t, y, r, u in ((a, y0, r0, u0), (b, y0, r0, u0), (b, y1, r1, u1), (a, y1, r1, u1))]; q = q[:3] if r1 < 1e-6 else q; s.face(q[::-1], PAINT, IVORY if math.sin((a+b)/2) < -.35 else shade(GWH, 1.+.12*((i//2) % 2)), True)
    for e in (-1, 1):                                                                      # flukes, fins, eyes, a smile
        two(s, [(0, -6.2, .55), (e*.3, -6.5, .6), (e*2.5, -8.2, .75), (e*1.9, -8.5, .75), (0, -7.4, .65)], PAINT, GWH); two(s, [(e*2.0, 2.8, -.9), (e*4.2, .6, -1.9), (e*3.9, .1, -1.9), (e*2.1, 1.3, -.9)], PAINT, GWH); cabin.blob(s, (e*2.02, 5.2, .35), (.16, .24, .24), PAINT, WHT, 1, 12); cabin.blob(s, (e*2.15, 5.28, .35), (.09, .13, .13), PAINT, BLK, 1, 10)
        Q = [V((e*(2.02-.0*k), 4.6+.42*k-.05*k*k, -.62-.12*math.sin(k*.9))) for k in range(5)]; Q = [V((e*math.sqrt(max(.1, 1-(q.z/(.88*2.2))**2))*(2.13-.13*max(0, k-1)**1.45), q.y, q.z)) for k, q in enumerate(Q)]; [cyl(s, a+V((e*.05, 0, 0)), b+V((e*.05, 0, 0)), .05, None, 6, PAINT, DRED) for a, b in zip(Q, Q[1:])]
        text(s, 'GERALD', 1.0, (e*2.42, .6, .5), (0, e, 0), UP, PAINT, WHT, 2); obox(s, V((e*1.9, -1.3, .95)), V((0, 1, 0)), V((-e*.6, 0, .8)), V((e*.8, 0, .6)), .5, .4, .2, PAINT, PINK)
    cyl(s, (0, 1.6, 2.1), (0, 1.6, 2.4), .16, None, 14, PAINT, YEL); cyl(s, (0, 1.6, 2.4), (0, 1.6, 2.46), .22, None, 14, PAINT, YEL); cyl(s, (0, -.4, 1.9), (0, -.4, 2.25), .3, None, 14, PAINT, BLK)
IVORY = (.80, .77, .68); q = proto('Gerald'); gerald(q, proto('c')); ITEMS.append(('Slide_X_1_4300_Gerald', q, M.Translation((0, DY, 50.7)) @ M.Rotation(-pi/2, 4, 'Z')))      # there is no room to turn between the trusses
def shoal(n, k, r0, seed, big=1., wide=1.6):
    def f(s, c):
        q = random.Random(seed)
        for i in range(n):
            a = q.uniform(-1., 1.)*(.7 if r0 > 3 else 1.9); r = q.uniform(-wide, wide); z = q.uniform(-1.2, 1.2); L = q.uniform(.35, .6)*big; e = V((math.cos(a), math.sin(a), 0)); o = e*(r0+r)-V((r0, 0, 0))+UP*z; t = V((-e.y, e.x, 0)); kk = shade(k, q.uniform(.8, 1.25)); w = e*L*.16; h = UP*L*.32
            for u in (1, -1): s.face([o+t*L, o+w*u+h*.2, o+h][::u], PAINT, kk); s.face([o+t*L, o-h, o+w*u-h*.2][::u], PAINT, shade(kk, 1.4)); s.face([o-t*L*.7, o+h, o+w*u+h*.2][::u], PAINT, kk); s.face([o-t*L*.7, o+w*u-h*.2, o-h][::u], PAINT, shade(kk, 1.4)); s.face([o+t*L, o+w*u-h*.2, o+w*u+h*.2][::u], PAINT, kk); s.face([o-t*L*.7, o+w*u+h*.2, o+w*u-h*.2][::u], PAINT, kk)
            two(s, [o-t*L*.6, o-t*L*1.15+h*.8, o-t*L*.95, o-t*L*1.15-h*.8], PAINT, kk); [box(s, o+t*L*.55+e*u*L*.09+UP*L*.05, (.04, .04, .04), GREEN) for u in (-1, 1)]
    return f
for i, (n, k, r0, x, y, z, rate, a) in enumerate(((46, ORANGE, 5.6, X+19.5, DY, 42., 3, .3), (40, YEL, 5.2, X-27, DY+.5, 47., -3, 2.4), (30, (.30, .55, .75), 1.9, X+3.5, -366, 46.8, 6, 4.1), (26, PINK, 1.8, X-5.5, -330, 45.5, -7, 5.2), (22, (.55, .60, .62), 1.9, X-6, -360, 48.6, 5, 1.2), (24, ORANGE, 1.8, X+4.5, -324, 41.2, 6, .6))): loop(f'Shoal{i}', rate, x, y, z, r0, shoal(n, k, r0, i, 1. if i < 4 else 1.3, min(1.6, r0*.42)), a)
def wreck(s, c):                                                                           # a pirate ship, 21 m, bow towards +y. Half of it at least
    ST = [(-10.5, 2.3, 5.6, .9), (-8, 3.0, 5.0, .5), (-4, 3.4, 3.6, .1), (0, 3.4, 3.3, 0), (4, 3.0, 3.5, .1), (7.5, 1.8, 4.2, .6), (10.5, .12, 5.2, 1.8)]; NQ = 7
    sec = lambda st, k, e: V((e*st[1]*math.sin(pi/2*k/NQ)**.7, st[0], lerp(st[3], st[2], (1-math.cos(pi/2*k/NQ))**.8)))
    q = random.Random(8)
    for a, b in zip(ST, ST[1:]):
        for m in range(3):
            A, B = [tuple(lerp(a[i], b[i], t) for i in range(4)) for t in (m/3, (m+1)/3)]
            for e in (-1, 1):
                for k in range(NQ):
                    if e > 0 and k in (3, 4) and -3 < A[0] < 1: continue                    # the hole
                    two(s, [sec(A, k, e), sec(B, k, e), sec(B, k+1, e), sec(A, k+1, e)], PAINT, shade(OAK, q.uniform(.8, 1.5)))
            two(s, [(-A[1]*.96, A[0], A[2]-.9), (A[1]*.96, A[0], A[2]-.9), (B[1]*.96, B[0], B[2]-.9), (-B[1]*.96, B[0], B[2]-.9)], PAINT, shade(WOOD, q.uniform(.6, .9)))
    for y, h, w in ((-5.5, 11.5, 5.), (.5, 13.2, 6.4), (6., 7.5, 0)):
        cyl(s, (0, y, .5), (.4, y-.3, h), .24, .13, 10, PAINT, OAK)
        for z in ([h*.5, h*.82] if w else []):
            cyl(s, (-w/2, y, z), (w/2, y, z), .11, None, 8, PAINT, OAK)
            for i in range(6): x0, x1 = -w/2+w*i/6, -w/2+w*(i+1)/6; d = q.uniform(1., 2.6); two(s, [(x0, y+.12, z), (x1, y+.12, z), (x1-.1, y+.5, z-d), (x0+.1, y+.5, z-d*q.uniform(.6, 1))], CLOTH, shade(CREAM, q.uniform(.7, 1)))
    cyl(s, (0, 9.8, 5.0), (0, 14.4, 7.0), .2, .1, 8, PAINT, OAK); two(s, [(.4, .2, 13.1), (.4, -2.4, 12.9), (.4, -2.5, 11.4), (.4, .2, 11.6)], CLOTH, BLK); [cabin.blob(s, (.4+e*.05, -1.1, 12.35), (.03, .42, .4), PAINT, WHT, 1, 12) for e in (-1, 1)]; [box(s, (.4+e*.1, -1.1+f*.16, 12.4), (.03, .13, .13), PAINT, BLK) for e in (-1, 1) for f in (-1, 1)]
    for e in (-1, 1): [cyl(s, (e*2.6, y, 3.1), (e*4., y, 3.2), .2, .16, 12, MECH, GUN) for y in (-6, 3.2)]; text(s, 'NOT A REAL WRECK', .55, (e*3.45, -4.6 if e < 0 else 2.2, 2.6), (0, e, 0), UP, PAINT, YEL, 2)
s0 = proto('w'); wreck(s0, proto('c')); m_ = M.Translation((-7., DY-.4, F-.3)) @ M.Rotation(-pi/2+.16, 4, 'Z') @ M.Rotation(.20, 4, 'Y'); n0 = len(pr.v); pr.v += [m_ @ v for v in s0.v]; pr.f += [[n0+i for i in f] for f in s0.f]; pr.m += s0.m; pr.c += s0.c; pr.s += s0.s
def plug(s, c):
    cyl(s, (0, 0, 0), (0, 0, .3), 2.6, 2.4, 40, MECH, STEEL); lathe(s, (0, 0, .3), [(1.9, 0), (1.7, .9), (1.2, 1.1), (0, 1.15)], 36, PAINT, (.12, .12, .13)); stores.torus(s, (0, 0, 1.6), (1, 0, 0), UP, .5, .1, STEEL, 20, 8)
    for i in range(20): stores.torus(s, (.06*math.sin(i), 0, 2.3+.62*i), (1, 0, 0) if i % 2 else (0, 1, 0), UP, .34, .07, STEEL, 12, 6)
    for a in (0, pi/2, pi, -pi/2): e = V((math.cos(a), math.sin(a), 0)); text(s, 'DO NOT PULL', .36, e*1.90+UP*.74, UP.cross(e), UP, PAINT, YEL, 2)
s1 = lambda s, c: plug(s, c); old = pr.M; place(pr, M.Translation((X-6.6, -372, F)) @ M.Scale(.9, 4), plug)
def chest(s, c):
    box(s, (0, 0, .3), (1.1, .7, .6), PAINT, WOOD, .02); [box(s, (e, 0, .31), (.08, .73, .64), PAINT, BRASS) for e in (-.42, .42)]; obox(s, V((0, .52, .92)), V((1, 0, 0)), V((0, .5, .86)), V((0, -.86, .5)), .55, .35, .12, PAINT, WOOD); q = random.Random(4)
    for i in range(60): a, d = q.uniform(0, 6.28), q.uniform(0, .4); cyl(s, (d*math.cos(a)*1.1, d*math.sin(a)*.65, .6+.12*(1-d*2)), (d*math.cos(a)*1.1, d*math.sin(a)*.65, .63+.12*(1-d*2)), .05, None, 8, MECH, BRASS)
put(X-3.9, -330, F, .8, chest); put(X-5.4, -328.6, F, .4, lambda s, c: stores.gnome(s, 0, 0, 0, 0))
def stop(s, c):                                                                            # bus stop on the tank floor
    cyl(s, (0, 0, 0), (0, 0, 4.4), .07, None, 8, PAINT, STEEL); cyl(s, (0, -.05, 4.1), (0, .05, 4.1), .55, None, 28, PAINT, YEL); [text(s, 'BUS', .34, (0, -e*.06, 4.1), (e, 0, 0), UP, PAINT, BLK, 2) for e in (1, -1)]; box(s, (0, 0, 3.0), (1.3, .08, .9), PAINT, NAVY); [text(s, t, z, (0, -.055, h), (1, 0, 0), UP, PAINT, k, 2) for t, z, h, k in (('LINE G', .24, 3.2, YEL), ('EVERY 63 SECONDS', .13, 2.92, WHT), ('NO CHANGE GIVEN', .11, 2.7, WHT))]
    box(s, (2., .3, .45), (2.2, .5, .1), PAINT, DRED); [box(s, (2.+e*.9, .3, .2), (.1, .4, .4), PAINT, STEEL) for e in (-1, 1)]
put(X+6., -364., F, -pi/2, stop); [put(X+6.5+.1*i, -365.3-.95*i, F, -pi/2+.3*(i-1), lambda s, c: eva.suit(s, 0, 0, 0, 0, (YEL, ORANGE, SKYB)[i], ('ANN', 'BO', 'CY')[i])) for i in range(3)]
q = random.Random(12)
for i in range(150):                                                                       # weed made of green tape, on the floor along the tunnel
    e = q.choice((-1, 1)); x, y = X+e*q.uniform(3.4, 17), q.uniform(YA+3, YB-9)
    if (V((x, y, 0))-R0).length < DR+1.5 or (x < X-5 and -353 < y < -337) or (V((x-X+6.6, y+372, 0))).length < 3.2 or not clear(y, .3) or (x > X+4 and -372 < y < -363): continue
    h = q.uniform(1.5, 7.5); a = q.uniform(0, 6.28); u = V((math.cos(a), math.sin(a), 0))*.16; k = shade(WEED, q.uniform(.7, 2.)); Q = [V((x+.35*math.sin(z*1.1+a)*z/7, y+.35*math.cos(z*.9+a)*z/7, F+z)) for z in [h*j/6 for j in range(7)]]
    for j in range(6): w0, w1 = (1-j/6), (1-(j+1)/6); two(pr, [Q[j]-u*w0, Q[j]+u*w0, Q[j+1]+u*max(w1, .05), Q[j+1]-u*max(w1, .05)], CLOTH, k)
for x, y, r in ((X+22, DY, 44.), (X-3, -318, 14.), (X-2, -324, 12.), (X+4.5, -366, 16.)): put(x, y, WZ-.04*r*.5, q.uniform(0, 6), lambda s, c: stores.duck(s, 0, 0, 0, 0, r))      # ducks on the surface; one is four metres long
for i in range(14): x, y = X+q.choice((-1, 1))*q.uniform(3.5, 14), q.uniform(-380, -318); (V((x, y, 0))-R0).length > DR+2 and clear(y, .9) and cabin.blob(pr, (x, y, F+.1), (q.uniform(.4, 1.3), q.uniform(.4, 1.1), q.uniform(.3, .8)), HULL, shade(GREY, q.uniform(.6, 1.)), 1, 9)

SOCK += [('Light_Room_In', V((X, WL+2, G+2.3))), ('Light_Room_End', V((X, YE+3.4, H1-.7)))]+[(f'Light_Room_T{i}', V((X, y, G+2.9))) for i, y in enumerate((-380, -368, -357, -333, -320))]+[('Light_Room_Dome', V((X, DY, G+6.)))]
SOCK += [(f'Light_Water_{i}', V(p)) for i, p in enumerate(((X-11, -371, 45), (X+13, -369, 45), (X-13, -345, 44), (X+16, -345, 45), (X-11, -322, 45), (X+12, -322, 45), (-15, -353, 50), (-2, -338, 41)))]
E = 1.6; hall_out.finish('shield', 'Shield tank', [sh, tn, pr, wa], ITEMS, SOCK, (-HX, WL+.05, F), (HX, YB, C), {'in': ((X, -386.6, G+E), (X, -360, G+2), 16), 'tun': ((X, -376, G+E), (X-9, -352, G+3), 13), 'dome': ((X+1, DY-6.2, G+E), (X-1, DY+8, G+4), 11), 'domew': ((X+5, DY+3, G+E), (-9, -350, G+3.4), 14), 'up': ((X-3, DY+3, G+E), (X+6, DY-4, G+9), 11), 'plug': ((X, -377, G+E), (X-7, -370, G-.4), 14), 'bus': ((X, -371, G+E), (X+6.4, -366.4, G), 14), 'end': ((X, YE-3, G+E), (X, YB, G+1.6), 14), 'back': ((X+3.4, YB-5, G+E), (X-4.6, YE+2, G+1.6), 13), 'gerald': ((X-2, DY-2, G+E), (X+27*math.cos(2.6), DY+27*math.sin(2.6), 48.6), 16)})
