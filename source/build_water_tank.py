"""One of the two drinking-water tanks: 134 m long, 16 to 40 m wide, 14 m high, between the garden and the hull on deck 22. SIDE=S or P. Same origin, axes and deck grid as the shell.
A dry gallery runs along the inboard side with windows into the water; walkways cross over the surface. Four cells. To starboard cell 2 is drained for cleaning and can be walked into; to port every cell is full.
Writes interior_water_<side>.glb, its collider and hall_water_<side>.json.   usage: SIDE=S python build_water_tank.py <texdir> <outdir> 0 [render_dir [views [quick]]]
Everything is modelled to starboard; to port the sections carry a mirror, and txt() keeps writing readable."""
from hall_kit import *
import os, json, halls, mach, cabin, stores, eva, pods
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; MX = M.Scale(sx, 4, (1, 0, 0)); ONE = sx > 0
H = halls.TANK; X0, XG, Y0, Y1, YG, F, G, C, WZ, YD = (H[k] for k in ('x0', 'xg', 'y0', 'y1', 'yg', 'z0', 'deck', 'z1', 'water', 'way_y')); BH = H['cells']; OUTER = H['outer']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); POOL = (.50, .66, .68); LINER = (.62, .74, .74); RUST = (.30, .14, .07); BRASS = (.62, .42, .12); COPPER = (.72, .30, .12); PINK = (.80, .32, .38)
TEAM, TEAM2 = ((.05, .30, .36), (.10, .48, .54)) if ONE else ((.06, .16, .42), (.16, .34, .66))
sh, wk, pr, wa = [Sec('Tank_'+n) for n in ('Shell', 'Works', 'Props', 'Water')]; ITEMS = []; SOCK = []; R.seed(31 if ONE else 32)
for s in (sh, wk, pr, wa, col): s.mat(MX)
HAZE, RAY, NET, PANE = 40, 41, 42, 43
MATS[HAZE] = mk('WaterDepth', None, (.01, .10, .13), 1, 0, (.02, .20, .26), .30, alpha=.25); MATS[RAY] = mk('WaterRay', None, (0, 0, 0), 1, 0, (.35, .85, .95), 2.5, alpha=.05); MATS[NET] = mk('WaterNet', None, (0, 0, 0), 1, 0, (.45, .95, 1), 5, alpha=.30); MATS[PANE] = mk('TankGlass', None, (.10, .42, .46), .05, 0, alpha=.10)
_ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})      # most boards here can be seen from below
def xo(y):
    for (a, p), (b, q) in zip(OUTER, OUTER[1:]):
        if y <= b+1e-6: return lerp(p, q, (y-a)/(b-a))
    return OUTER[-1][1]
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def txt(s, t, size, o, right, c=WHT, up=UP, res=2): f = s.flip; s.flip = False; text(s, t, size, o, V(right)*sx, up, PAINT, c, res); s.flip = f
W = lambda x, y, z=0.: V((sx*x, y, z))
def put(x, y, z, a, fn): place(pr, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z'), fn)
EASTW, WESTW, NORTHW, SOUTHW = V((1, 0, 0)), V((-1, 0, 0)), V((0, 1, 0)), V((0, -1, 0))
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o+n*d/2, (abs(n.x)*d+abs(n.y)*w, abs(n.y)*d+abs(n.x)*w, h), PAINT, bg, .012)
    for t, z, dz, *c in lines: txt(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, c[0] if c else fg)
def show(s, name, o, n, w, h): r = UP.cross(V(n)); display(s, name, V(o), r, UP, w, h, 6, .04)
QUICK = len(sys.argv) > 6

# ================================================================== SHELL
T = .5                                                                                    # thickness of a bulkhead
def shellface(p, n, m=HULL, c=OFF, cuts=(6, 3), coll=True):
    """big wall as a grid of plates of slightly different shade"""
    a, b, c_, d = map(V, p); nu, nv = cuts
    for i in range(nu):
        for j in range(nv): q = [a.lerp(b, u).lerp(d.lerp(c_, u), v) for u, v in ((i/nu, j/nv), ((i+1)/nu, j/nv), ((i+1)/nu, (j+1)/nv), (i/nu, (j+1)/nv))]; fc(sh, q, n, m, shade(c, R.uniform(.92, 1.06)))
    coll and fc(col, p, n, HULL, OFF)
YS = [Y0]+list(BH)+[Y1]
for y0, y1 in zip([a for a, _ in OUTER], [a for a, _ in OUTER][1:]):                      # hull side
    n = V((-(y1-y0), xo(y1)-xo(y0), 0)).normalized(); k = max(1, round((y1-y0)/6)); shellface([(xo(y0), y0, F), (xo(y1), y1, F), (xo(y1), y1, C), (xo(y0), y0, C)], n, HULL, LINER, (k, 3))
shellface([(X0, Y0, F), (X0, Y1, F), (X0, Y1, C), (X0, Y0, C)], EASTW, HULL, CREAM, (22, 3)); shellface([(X0, Y0, F), (xo(Y0), Y0, F), (xo(Y0), Y0, C), (X0, Y0, C)], NORTHW, HULL, LINER, (5, 3)); shellface([(X0, Y1, F), (xo(Y1), Y1, F), (xo(Y1), Y1, C), (X0, Y1, C)], SOUTHW, HULL, LINER, (3, 3))
def slab(x0, y0, y1, z, up, mat, c, step=6.):                                               # floor or ceiling out to the hull
    ys = sorted({y0, y1, *[a for a, _ in OUTER if y0 < a < y1]}); ys = [q for a, b in zip(ys, ys[1:]) for k in [max(1, round((b-a)/step))] for q in [a+(b-a)*i/k for i in range(k)]]+[y1]
    for a, b in zip(ys, ys[1:]):
        m = max(1, round((xo((a+b)/2)-x0)/step)); g = lambda y, i: (lerp(x0, xo(y), i/m), y, z)
        for i in range(m): fc(sh, [g(a, i), g(a, i+1), g(b, i+1), g(b, i)], UP*up, mat, shade(c, R.uniform(.93, 1.05)))
        fc(col, [g(a, 0), g(a, m), g(b, m), g(b, 0)], UP*up, HULL, OFF)
slab(X0, Y0, Y1, C, -1, HULL, shade(OFF, .75)); slab(XG, Y0, YG, F, 1, HULL, LINER); slab(X0, YG, Y1, F, 1, HULL, LINER)
for i in range(4):
    for j in range(round((YG-Y0)/4)): a, b = lerp(X0, XG, i/4), lerp(X0, XG, (i+1)/4); u = Y0+(YG-Y0)*j/round((YG-Y0)/4); v = Y0+(YG-Y0)*(j+1)/round((YG-Y0)/4); fc(sh, [(a, u, F), (b, u, F), (b, v, F), (a, v, F)], UP, FLOOR, STEEL)
fc(col, [(X0, Y0, F), (XG, Y0, F), (XG, YG, F), (X0, YG, F)], UP, HULL, OFF)
# steel that carries the water (sheet S-131): every 4 m a girder on the tank floor, a frame up the hull side, a frame on the dry side of the inner wall and a beam under the ceiling
FR = halls.TANK_FRAMES; FH, FI = halls.TANK_FRAME; IN = XG+T/2; bay = lambda y: 176.+4*round((y-176.)/4)      # y of the frames, depth of a frame on the hull side and on the inner wall; middle of the nearest bay
dep = halls.tank_girder
def tee(s, a, b, n, d, z0, z1, c, w=.4, hard=False):
    """frame standing on a wall at (a, b), d deep along n, with a flange w wide"""
    n = V(n); o = V((a, b, 0)); k = V((abs(n.y), abs(n.x), 0)); m = V((abs(n.x), abs(n.y), 0)); h = UP*(z1-z0); z = UP*(z0+z1)/2; box(s, o+n*(d/2)+z, m*d+k*.04+h, HULL, c); box(s, o+n*(d-.02)+z, m*.04+k*w+h, HULL, shade(c, .9)); q = z0+1.2
    while q < z1-.5: box(s, o+n*((d-.04)/2)+UP*q, m*(d-.04)+k*(w*.7)+UP*.03, HULL, shade(c, .95)); q += 2.4
    hard and box(col, o+n*d/2+z, m*d+k*w+h)
def girder(y):
    x0 = IN if y < YG else X0+.02; x1 = xo(y)-.05; h = dep(y); w, tf, tw = (.7, .06, .03) if h > 3 else (.5, .04, .02); c = shade(LINER, .9); L = x1-x0; m = (x0+x1)/2; dry = ONE and BH[0] < y < BH[1]
    box(sh, (m, y, F+h-tf/2), (L, w, tf), HULL, YEL if dry else shade(LINER, 1.05)); box(sh, (m, y, F+tf/2), (L, w, tf), HULL, c); box(sh, (m, y, F+(h+.26)/2), (L, tw, h-.26), HULL, c); n = round(L/4)
    gaps = [x0+L*(i+.5)/n for i in range(n)]                                              # they let the last of the water run to the drain
    for k in [66.65, x1]+([54.9] if y > BH[2] else []): gaps = [q if abs(q-k) >= 1.12 else k+(1.25 if q > k and k < x1 else -1.25) for q in gaps]      # but not where the web carries most (S-131)
    for a, b in zip([x0]+[q+.12 for q in gaps], [q-.12 for q in gaps]+[x1]): box(sh, ((a+b)/2, y, F+.15), (b-a, tw, .22), HULL, c)
    assert all(abs(q-k) >= 1.12 for q in gaps for k in [66.65, x1]+([54.9] if y > BH[2] else []))
    for i in range(1, round(L/2)): box(sh, (x0+L*i/round(L/2), y, F+h/2), (.02, w*.8, h-2*tf), HULL, c)
    if dry: box(col, (m, y, F+h/2), (L, w, h))
for i, y in enumerate(FR):
    x = xo(y); box(sh, ((X0+x)/2, y, C-.35), (x-X0, .3, .7), HULL, shade(OFF, .6)); box(sh, ((X0+x)/2, y, C-.72), (x-X0, .6, .06), HULL, shade(OFF, .7))
    if y != YG:
        girder(y); tee(sh, x, y, WESTW, FH, F+dep(y), G+1.2, LINER); obox(sh, V((x-FH+.3, y, G+1.2)), V((.72, 0, .69)).normalized(), NORTHW, V((-.69, 0, .72)).normalized(), 1.15, .02, .35, HULL, LINER)
        if y < YG: tee(sh, XG-T/2, y, WESTW, FI, F, G-.68, shade(CREAM, .85), .4, True); box(sh, (XG-T/2-FI-.012, y, F+1.2), (.02, .4, .3), PAINT, YEL); box(sh, (XG-T/2-FI-.012, y, F+.8), (.02, .4, .3), PAINT, BLK); box(sh, (XG-T/2-FI-.015, y, F+3.4), (.03, .12, 2.4), WHITE)
        else: tee(sh, X0, y, EASTW, FI, F+dep(y), C-.75, LINER)
    if i % 2:
        for k in range(1, 4): q = lerp(X0, x, (k-.35)/3); y2 = y+2; box(sh, (q, y2, C-.14), (4.2, .5, .16), PAINT, STEEL); box(sh, (q, y2, C-.235), (4.0, .34, .03), WHITE if k > 1 else BAY)
for z in (F+3.6, F+7.2):                                                                   # stringers
    for a, b in zip(OUTER, OUTER[1:]): d = V((b[1]-a[1], b[0]-a[0], 0)); L = d.length; obox(sh, V(((a[1]+b[1])/2-.35, (a[0]+b[0])/2, z)), d/L, UP, UP.cross(d/L)*-1, L/2, .06, .3, HULL, LINER)

# windows and bulkheads
def pane(ax, at, u0, u1, z0, z1, rim=.35):
    """window 0.3 m thick in a bulkhead that fills at-T/2..at+T/2, with a bolted frame on both sides"""
    P = (lambda a, u, z: V((a, u, z))) if ax == 'x' else (lambda a, u, z: V((u, a, z))); N = V((1, 0, 0)) if ax == 'x' else V((0, 1, 0))
    for e in (-1, 1):
        a = at+e*.15; fc(wa, [P(a, u0, z0), P(a, u1, z0), P(a, u1, z1), P(a, u0, z1)], N*e, PANE, OFF); f = at+e*(T/2+.06)
        for u, w in ((u0-rim/2, rim), (u1+rim/2, rim)): c = P(f, u, (z0+z1)/2); d = P(.13, w, z1-z0+2*rim); box(sh, c, d, PAINT, TEAM, .03)
        for z in (z0-rim/2, z1+rim/2): c = P(f, (u0+u1)/2, z); d = P(.13, u1-u0, rim); box(sh, c, d, PAINT, TEAM, .03)
        for i in range(round((u1-u0)/.6)+1):
            for z in (z0-rim/2, z1+rim/2): c = P(f+e*.06, u0+(u1-u0)*i/round((u1-u0)/.6), z); cyl(sh, c, c+N*e*.05, .055, None, 6, MECH, STEEL)
        for i in range(1, round((z1-z0)/.6)):
            for u in (u0-rim/2, u1+rim/2): c = P(f+e*.06, u, z0+(z1-z0)*i/round((z1-z0)/.6)); cyl(sh, c, c+N*e*.05, .055, None, 6, MECH, STEEL)
    c = P(at, (u0+u1)/2, (z0+z1)/2); box(col, c, P(.4, u1-u0, z1-z0))
def bulk(ax, at, u0, u1, holes, c):
    """bulkhead with holes; plates 5 m wide"""
    n = max(1, round((u1-u0)/5)); cabin.wall(sh, None, ax, at-T/2, T, u0, u1, F, G-.04, holes, HULL, c); cabin.wall(col, None, ax, at-T/2, T, u0, u1, F, G-.04, holes, HULL, c)
HY = 228.                                                                                  # hatch into cell 2
WIN_ = [(b+.7, b+3.3, F+1.1, F+5.2) for b in (174., 178., 182.)]+[(b+.7, b+3.3, F+.7, F+8.7) for b in (190., 194., 202., 206., 214., 218., 222., 234., 238.)]      # between the frames
bulk('x', XG, Y0, YG, WIN_+[(HY-.85, HY+.85, F, F+2.55)], CREAM); [pane('x', XG, *w) for w in WIN_]
WB = {BH[0]: [(74.7, 77.3, F+2.9, F+8.2), (78.7, 81.3, F+2.9, F+8.2)], BH[1]: [(74.7, 77.3, F+3.9, F+8.7), (78.7, 81.3, F+3.9, F+8.7)], BH[2]: []}; WG = [(X0+1.25, 53.5, F+1., F+6.6), (54.5, XG-1, F+1., F+6.6)]
for y, w in WB.items():
    a = XG+T/2 if y < YG-1 else X0; bulk('y', y, a, xo(y), w+(WG if y == YG else []), LINER); [pane('y', y, *q) for q in w+(WG if y == YG else [])]
for y, e in zip(BH, (1, -1, 1)):                                                            # frames on the bulkheads
    x = XG+4 if y < YG+1 else X0+4.
    while x < xo(y)-1.4:
        if abs(x-XG) > 1: tee(sh, x, y+e*T/2, (0, e, 0), FI, F, G-.25, LINER, .4, ONE and y < YG+1)
        x += 4
def holed(s, x, y0, y1, z0, z1, n, m, c):
    """swash plate: slows the water down when the ship turns. Round holes in a steel wall"""
    du, dv = (y1-y0)/n, (z1-z0)/m; r = min(du, dv)*.36; K = 24
    for i in range(n):
        for j in range(m):
            o = V((x, y0+du*(i+.5), z0+dv*(j+.5))); C_ = [V((0, math.cos(math.pi*2*k/K), math.sin(math.pi*2*k/K))) for k in range(K)]
            E_ = [q*min(du/2/max(abs(q.y), 1e-9), dv/2/max(abs(q.z), 1e-9)) for q in C_]
            for k in range(K):
                l = (k+1) % K; pts = [E_[k], E_[l]]
                if abs(abs(E_[k].y)-du/2) < 1e-6 and abs(abs(E_[l].y)-du/2) > 1e-6 or abs(abs(E_[k].z)-dv/2) < 1e-6 and abs(abs(E_[l].z)-dv/2) > 1e-6: pts = [E_[k], V((0, math.copysign(du/2, C_[k].y+C_[l].y), math.copysign(dv/2, C_[k].z+C_[l].z))), E_[l]]
                for e in (-1, 1): t = V((e*.08, 0, 0)); fc(s, [o+t+C_[k]*r]+[o+t+p for p in pts]+[o+t+C_[l]*r], t, HULL, c)
                fc(s, [o+C_[k]*r+V((-.08, 0, 0)), o+C_[k]*r+V((.08, 0, 0)), o+C_[l]*r+V((.08, 0, 0)), o+C_[l]*r+V((-.08, 0, 0))], -C_[k], HULL, shade(c, .8))
    for i in range(n+1): box(s, (x, y0+du*i, (z0+z1)/2), (.5, .16, z1-z0), HULL, shade(c, .9))
CELLS_ = [(XG, Y0, BH[0]), (XG, BH[0], BH[1]), (X0, BH[1], BH[2]), (X0, BH[2], Y1)]; DRY = 1 if ONE else None
holed(sh, 76., Y0+T, BH[0]-T, F+dep(200), G-1.6, 7, 2, LINER); holed(sh, 72., BH[1]+T, BH[2]-T, F+dep(260), G-1.6, 5, 2, LINER); holed(sh, 62., BH[2]+T, Y1-1, F+dep(290), G-1.6, 5, 2, LINER)
if not ONE: holed(sh, 82., BH[0]+T, BH[1]-T, F+dep(230), G-1.6, 6, 2, LINER)

# ================================================================== WATER
def cell(k, x0, y0, y1):
    a, b = y0+(T/2 if k else 0), y1-(T/2 if k < 3 else 0); x0 = x0+(T/2 if x0 == XG else 0)
    ys = sorted({a, b, *[y for y, _ in OUTER if a < y < b]})
    for p, q in zip(ys, ys[1:]):
        for z, m in ((WZ, WATER), (F+7., HAZE), (F+4.2, HAZE)): fc(wa, [(x0, p, z), (xo(p), p, z), (xo(q), q, z), (x0, q, z)], UP, m, OFF)
        fc(wa, [(x0, p, WZ-.02), (xo(p), p, WZ-.02), (xo(q), q, WZ-.02), (x0, q, WZ-.02)], -UP, WATER, OFF); fc(col, [(x0, p, WZ-1.1), (xo(p), p, WZ-1.1), (xo(q), q, WZ-1.1), (x0, q, WZ-1.1)], UP, HULL, OFF)
    n = 0
    for d in (2.5, 6., 10.5, 16., 23., 31.):                                               # the water gets bluer with distance, from each side that has a window
        x = x0+d
        if x < min(xo(a), xo(b))-1: fc(wa, [(x, a, F), (x, b, F), (x, b, WZ), (x, a, WZ)], WESTW, HAZE, OFF)
        for e, y in ((1, a+d), (-1, b-d)):
            if a+1 < y < b-1 and ((k in (0,) and e < 0) or (k in (2,) and e > 0) or (k == 1 and not ONE)): fc(wa, [(x0, y, F), (xo(y), y, F), (xo(y), y, WZ), (x0, y, WZ)], V((0, -e, 0)), HAZE, OFF)
    r = random.Random(k*7+(ONE)); g = {}; s_ = 1.9                                          # net of light on the floor
    P = lambda i, j: g.setdefault((i, j), V((x0+1+(i+.5*(j % 2)+r.uniform(-.3, .3))*s_, a+1+(j+r.uniform(-.3, .3))*s_, F+.03+.002*((i+j) % 3))))
    def ribbon(p, q):
        if max(p.x+.4-xo(p.y), q.x+.4-xo(q.y)) > -1 or max(p.y, q.y) > b-.4: return
        w = UP.cross(q-p).normalized()*r.uniform(.03, .085); m = (p+q)/2+w*r.uniform(-4, 4); wa.face([p-w*.4, m-w, m+w, p+w*.4], NET, OFF); wa.face([m-w, q-w*.4, q+w*.4, m+w], NET, OFF)
    for j in range(int((b-a)/s_)):
        for i in range(int((xo((a+b)/2)-x0+4)/s_)): o = j % 2; [ribbon(P(i, j), P(*q)) for q in ((i+1, j), (i+o, j+1), (i+o-1, j+1)) if q[0] >= 0 and r.random() < .82]
    m = max(2, round((b-a)/9))
    for j in range(m):
        y = bay(a+(b-a)*(j+.5)/m)
        for i in range(2 if k < 3 else 1):
            x = lerp(x0+5, xo(y)-6, i if k < 3 else .4); cyl(wk, (x, y, F), (x, y, F+.5), .32, .26, 14, PAINT, STEEL); cyl(wk, (x, y, F+.5), (x, y, F+.52), .22, None, 14, STRIP, OFF)
            for q in range(1): cyl(wa, (x, y, F+.6), (x+r.uniform(-1, 1), y+r.uniform(-1, 1), WZ-.1), .25, 1.5, 14, RAY, OFF, False)
        if k != 3 or j == 1: SOCK.append((f'Light_Water_{k}{j}', W(lerp(x0, xo(y), .30 if j % 2 else .62), y, F+6.5)))
for k, (x0, y0, y1) in enumerate(CELLS_):
    if k != DRY: cell(k, x0, y0, y1)
    q = min(FR, key=lambda f: abs(f-(y0+y1)/2)); x = xo(q)-.12; y = q-.026                    # depth marks on a frame of the hull side
    for z in range(3, 11):
        w = .7 if z % 5 else 1.4; fc(sh, [(x-w, y, F+z+.55), (x, y, F+z+.55), (x, y, F+z+.63), (x-w, y, F+z+.63)], SOUTHW, PAINT, NAVY)
def big(t, size, o, n, c): txt(sh, t, size, o, UP.cross(V(n)), c, UP, 3)
big('CELL 1', 1.6, (67, Y0+.05, G-2.2), NORTHW, TEAM); big('CELL 4', 1.6, (58, Y1-.05, C-1.7), SOUTHW, TEAM)
# suction pipes and strainers in the cells, seen through the glass
for x, y in ((66, 180), (66, 196), (66, 208), (68, 256), (68, 268)): pipe(wk, [(x, y, F+.9), (x+4.5, y, F+.9), (x+4.5, y, G-1.2)], .32, COPPER); lathe(wk, (x, y, F), [(.0, 1.7), (.7, 1.6), (.8, 1.2), (.8, .5), (.5, .4)][::-1], 16, MECH, STEEL); [cyl(wk, (x+.5*e, y+.5*g, F), (x+.5*e, y+.5*g, F+.5), .05, None, 6, MECH, GUN) for e in (-1, 1) for g in (-1, 1)]

# ================================================================== UPPER DECK, z 15, and the walkways over the water
def deck(x0, y0, x1, y1, z=G, t=.18, m=FLOOR): solid(wk, (x0, y0, z-t), (x1, y1, z), m, STEEL)
B0 = 54.6; YS1 = 242.; LAND = 233.; W2 = .95                                               # inner edge of the balcony, top of the stairs, landing, half width of a walkway
BAL = 190.; deck(B0, BAL, XG+T/2, YS1); deck(X0+.02, YS1, XG+T/2, YG+T/2)
for y in [f for f in FR if BAL < f < YS1+1]: box(wk, ((B0+XG)/2, y, G-.5), (XG-B0, .16, .65), HULL, TEAM); obox(wk, V(((B0+XG)/2+.2, y, G-1.5)), V((-1, 0, 1)).normalized(), V((0, 1, 0)), V((1, 0, 1)).normalized(), 1.4, .07, .12, HULL, TEAM)
rail(wk, (B0+.05, BAL+.05, G), (B0+.05, YS1, G)); rail(wk, (B0+.05, BAL+.05, G), (XG+T/2-.06, BAL+.05, G)); rail(wk, (X0+2.35, YS1+.05, G), (B0+.05, YS1+.05, G))
XF = XG+T/2-.06; XE = 82.; LX = 70.; DP = (64., 256.5, 74., 262.5)                            # far end of the cross walks, x of the long walk, diving platform
def strip_(a, b):
    """walkway along x (same y) or y (same x)"""
    x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
    if y1-y0 < .1: deck(x0, y0-W2, x1, y0+W2)
    else: deck(x0-W2, y0, x0+W2, y1); [box(wk, (x0+e*(W2-.1), (y0+y1)/2, G-.42), (.14, y1-y0, .5), HULL, TEAM) for e in (-1, 1)]
strip_((XG+T/2, BH[0]), (XE, BH[0])); strip_((XG+T/2, BH[1]), (XE, BH[1])); strip_((LX, BH[0]+W2), (LX, BH[1]-W2)); strip_((LX, BH[1]+W2), (LX, DP[1])); deck(*DP)
for y in BH[:2]:
    for x in range(61, 84, 4): [obox(wk, V((x, y+e*.62, G-.55)), V((0, e, 1)).normalized(), V((1, 0, 0)), V((0, -e, 1)).normalized(), .5, .05, .05, HULL, TEAM) for e in (-1, 1)]
e_ = W2-.05
rail(wk, (XF, BAL+.05, G), (XF, BH[0]-e_, G)); rail(wk, (XF, BH[0]+e_, G), (XF, BH[1]-e_, G))
for y, sp in ((BH[0], {1: 1}), (BH[1], {-1: 1, 1: 1})):
    for e in (-1, 1):
        if e in sp: rail(wk, (XF, y+e*e_, G), (LX-e_, y+e*e_, G)); rail(wk, (LX+e_, y+e*e_, G), (XE, y+e*e_, G))
        else: rail(wk, (XF, y+e*e_, G), (XE, y+e*e_, G))
    rail(wk, (XE-.05, y-e_, G), (XE-.05, y+e_, G))
for e in (-1, 1): rail(wk, (LX+e*e_, BH[0]+e_, G), (LX+e*e_, BH[1]-e_, G)); rail(wk, (LX+e*e_, BH[1]+e_, G), (LX+e*e_, DP[1], G))
rail(wk, (DP[0]+.05, DP[1]+.05, G), (LX-e_, DP[1]+.05, G)); rail(wk, (LX+e_, DP[1]+.05, G), (DP[2]-.05, DP[1]+.05, G)); rail(wk, (DP[0]+.05, DP[1]+.05, G), (DP[0]+.05, DP[3]-.05, G)); rail(wk, (DP[2]-.05, DP[1]+.05, G), (DP[2]-.05, DP[3]-.05, G)); rail(wk, (DP[0]+.05, DP[3]-.05, G), (68.2, DP[3]-.05, G)); rail(wk, (69.8, DP[3]-.05, G), (DP[2]-.05, DP[3]-.05, G))
for x in (DP[0]+.6, DP[2]-.6):
    for y in (258., 262.): cyl(wk, (x, y, F+dep(y)), (x, y, G-.18), .16, None, 12, PAINT, YEL)
for i in range(9): cyl(wk, (68.6, DP[3]+.12, G-.2-.3*i), (69.4, DP[3]+.12, G-.2-.3*i), .025, None, 6, PAINT, STEEL)        # diver's ladder
[cyl(wk, (x, DP[3]+.12, G-3), (x, DP[3]+.12, G+1.1), .035, None, 6, PAINT, YEL) for x in (68.55, 69.45)]; cyl(wk, (68.2, DP[3]-.05, G+.95), (69.8, DP[3]-.05, G+.95), .012, None, 5, PAINT, DRED); box(col, (69, DP[3]-.05, G+.6), (1.6, .06, 1.2))
sign(wk, (69, DP[3]-.08, G+.72), SOUTHW, .8, .4, [('DIVERS ONLY', .11, .07), ('GRAVITY IS NOT A LICENCE', .06, -.09, YEL)], DRED, WHT, .02)
# stairs from the gallery floor
Z5 = F+5.5; flight(wk, X0+.35, X0+1.95, 226., 232.6, F, Z5); solid(wk, (X0+.02, 232.6, Z5-.15), (X0+2.35, 235.2, Z5), FLOOR, STEEL); rail(wk, (X0+2.3, 232.6, Z5), (X0+2.3, 235.2, Z5)); flight(wk, X0+.35, X0+1.95, 235.2, YS1, Z5, G)
for y in (232.8, 235.): solid(wk, (X0+2.05, y-.12, F), (X0+2.29, y+.12, Z5-.15), PAINT, TEAM)
sign(wk, (X0+.1, 226.8, F+2.9), EASTW, 2.6, .8, [('WALKWAYS UP', .3, .12), ('55 STEPS.  WORTH IT', .15, -.2, YEL)], (.03, .30, .14))

# ================================================================== GALLERY
def tag(k, y, z): sign(wk, (XG-T/2-FI-.03, y, z), WESTW, 5.2, .95, [(f'CELL {k}', .44, .16), (('DRAINED FOR CLEANING.  MIND THE STEP' if ONE and k == 2 else f'{TONS[k-1]:,} TONNES OF WATER'), .17, -.25, YEL)], TEAM)
def area(x0, y0, y1): n = 60; return sum((xo(y0+(y1-y0)*(i+.5)/n)-x0)*(y1-y0)/n for i in range(n))
TONS = [round(area(*c)*(WZ-F)/100)*100 for c in CELLS_]; print('tonnes', TONS, sum(TONS))
tag(1, 192, F+9.6); tag(2, 220, F+9.6); sign(wk, ((X0+XG)/2, YG-T/2-FI-.03, F+7.9), SOUTHW, 5, .9, [('CELL 3', .42, .16), (f'{TONS[2]:,} TONNES OF WATER', .17, -.25, YEL)], TEAM)
sign(wk, (X0+.02, YD, F+4.6), EASTW, 5.4, 1.2, [('THE WATER WORKS', .46, .2), ('SO DO WE.  MOSTLY', .2, -.32, YEL)], TEAM)
sign(wk, (XG-T/2, 200., F+5.2), WESTW, 1.7, 3.4, [('THIS SIDE', .24, 1.2), ('DRY', .5, .72, YEL), ('OTHER SIDE', .24, .1), ('WET', .5, -.38, (.4, .8, .9)), ('THE GLASS IS', .15, -.95), ('30 CM THICK', .15, -1.15), ('DO NOT TEST', .15, -1.4, YEL)], NAVY)
frames_ = [box(sh, (X0+.14, Y0+3+i*6.1, (F+C)/2), (.28, .4, C-F), HULL, shade(CREAM, .8)) for i in range(12) if abs(Y0+3+i*6.1-YD) > 1.4 and abs(Y0+3+i*6.1-H['ref'][0]) > 3.4 and not 226 < Y0+3+i*6.1 < 247]
for z, r_, c in ((F+10.5, .14, COPPER), (F+10.9, .1, LINER), (F+11.2, .1, DRED)): pipe(wk, [(X0+.35, 204., z), (X0+.35, 225., z)], r_, c, HULL, 10, 6.1)
for i, (t_, w_) in enumerate((('YOU DRINK IT', 'WELL DONE'), ('YOU LOSE IT', 'WE DO NOT ASK HOW'), ('WE CATCH IT', 'ALL OF IT'), ('SAND, COAL, SAND', 'A BEACH, BACKWARDS'), ('SUN TAN', '4 SECONDS'), ('YOU DRINK IT', 'AGAIN'))): sign(wk, (XG-T/2, 188., F+6.6-i*.72), WESTW, 2.9, .64, [(f'{i+1}  {t_}', .2, .1), (w_, .11, -.17, YEL)], TEAM if i % 2 else NAVY)
# hatch into cell 2
for e in (-1, 1): solid(wk, (XG-T/2-.12, HY+e*.7, F), (XG+T/2+.12, HY+e*1.0, F+2.4), PAINT, YEL)
solid(wk, (XG-T/2-.12, HY-1., F+2.4), (XG+T/2+.12, HY+1., F+2.7), PAINT, YEL); solid(wk, (XG-T/2-.12, HY-.7, F), (XG+T/2+.12, HY+.7, F+.3), PAINT, YEL)
def leaf(s, c):
    box(s, (0, .75, 1.35), (.16, 1.5, 2.2), PAINT, TEAM2, .04); [box(s, (-.1, .75, z), (.06, 1.3, .12), PAINT, TEAM) for z in (.7, 2.0)]; cyl(s, (-.22, .75, 1.35), (-.08, .75, 1.35), .05, None, 8, MECH, STEEL); handwheel(s, (-.08, .75, 1.35), (-1, 0, 0), .34); box(c, (0, .75, 1.35), (.16, 1.5, 2.2))
    [box(s, (.1, .75+k*.6, z), (.05, .2, .1), MECH, STEEL) for k in (-1, 1) for z in (.5, 1.35, 2.2)]
if ONE:
    q = proto('l'); qc = proto('c'); leaf(q, qc); m = MX @ M.Translation((XG-T/2-.22, HY+1.02, F)) @ M.Rotation(1.35, 4, 'Z')
    for q, t in ((q, wk), (qc, col)):
        old = t.M; t.mat(M()); b, n = len(t.v), len(t.f); t.v += [m @ v for v in q.v]; t.f += [[b+i for i in f] for f in q.f]; t.m += q.m; t.c += q.c; t.s += q.s; t.mat(old)
    for x0, x1 in ((XG-T/2-.72, XG-T/2-.12), (XG+T/2+.12, XG+T/2+.72)): solid(wk, (x0, HY-.7, F), (x1, HY+.7, F+.15), PAINT, YEL)
    sign(wk, (XG-T/2, 232., F+3.3), WESTW, 3., .8, [('CELL 2 IS EMPTY', .24, .16), ('WIPE FEET.  PEOPLE DRINK HERE', .13, -.12, YEL), ('LAST ONE OUT TURNS ON THE TAP', .1, -.29, YEL)], DRED)
else:
    solid(wk, (XG-T/2-.2, HY-.72, F+.28), (XG-T/2, HY+.72, F+2.42), PAINT, TEAM2, .04); handwheel(wk, (XG-T/2-.2, HY, F+1.35), (-1, 0, 0), .36); solid(wk, (XG+T/2, HY-.72, F+.28), (XG+T/2+.16, HY+.72, F+2.42), PAINT, TEAM2, .04)
    sign(wk, (XG-T/2, HY, F+3.3), WESTW, 3., .8, [('DO NOT OPEN', .3, .16), (f'{TONS[1]:,} REASONS, ONE TONNE EACH', .13, -.12, YEL), ('ASK SVEN ABOUT HIS SHOES', .1, -.29, YEL)], DRED)
# plant at the aft end: sand filters, pumps, ultraviolet, minerals
for i, y in enumerate((174.4, 178.2, 182.)):
    x = 52.3; lathe(wk, (x, y, F), [(.0, .5), (.9, .62), (1.4, 1.1), (1.45, 1.6), (1.45, 4.0), (1.4, 4.5), (.9, 5.0), (0, 5.15)], 28, PAINT, (TEAM2, OFF, TEAM2)[i]); cyl(col, (x, y, F), (x, y, F+5), 1.45, None, 10)
    [cyl(wk, (x+1.1*math.cos(a), y+1.1*math.sin(a), F), (x+1.1*math.cos(a), y+1.1*math.sin(a), F+1.1), .1, None, 8, MECH, GUN) for a in (.8, 2.4, 3.9, 5.5)]; [ring(wk, (x, y, F), 1.4, 1.52, z, z+.14, 28, PAINT, STEEL, .02) for z in (1.6, 3.9)]
    pipe(wk, [(x, y, F+5.1), (x, y, F+6.2+.0*i), (51.0, y, F+6.2), (51.0, y, F+7.4)], .16, COPPER); cyl(wk, (x+1.44, y, F+2.7), (x+1.56, y, F+2.7), .3, None, 18, MECH, STEEL); cyl(wk, (x+1.56, y, F+2.7), (x+1.57, y, F+2.7), .24, None, 18, WATER, OFF)
    txt(wk, ('SAND', 'COAL', 'SAND AGAIN')[i], .24, (x+1.47, y, F+3.35), (0, 1, 0), NAVY if i == 1 else WHT)
pipe(wk, [(51., Y0+.6, F+7.4), (51., 198.4, F+7.4), (51., 198.4, F+9.6), (51., 225., F+9.6)], .3, TEAM2); pipe(wk, [(53.9, 187.2, F+.55), (53.9, 187.2, F+3.4), (51.0, 187.2, F+3.4), (51., 187.2, F+7.2)], .22, COPPER)
for i, y in enumerate((175.4, 179.4, 183.4)):                                              # pumps
    solid(wk, (55.0, y-1.1, F), (56.9, y+1.1, F+.25), PAINT, YEL, .02); cyl(wk, (56., y-.1, F+.95), (56., y+1.0, F+.95), .46, None, 22, PAINT, TEAM); [box(wk, (56., y+.1+.11*q, F+.95), (1.02, .04, 1.02), PAINT, shade(TEAM, .8), .015) for q in range(8)]; lathe(wk, (56., y-.62, F+.25), [(.62, 0), (.68, .3), (.68, .95), (.5, 1.2), (.22, 1.3), (0, 1.3)], 20, PAINT, TEAM2); pipe(wk, [(56., y-.62, F+1.5), (56., y-.62, F+5.9), (57.7, y-.62, F+5.9)], .2, COPPER); box(col, (56., y, F+.8), (1.9, 2.2, 1.6)); handwheel(wk, (55.8, y-.62, F+2.4), (-1, 0, 0), .26)
    txt(wk, ('HUFF', 'PUFF', 'GERALD')[i], .22, (54.985, y, F+.13), (0, -1, 0), BLK)
    rt = proto(f'Fan{i}'); [obox(rt, V((0, 0, 0)), V((math.cos(a), 0, math.sin(a))), V((0, 1, 0)), V((-math.sin(a), 0, math.cos(a))), .36, .05, .015, PAINT, YEL) for a in (0, 1.05, 2.1)]; ITEMS.append((f'Spin_Z_{(60, 47, 8)[i]}_Pump{i+1}', rt, M.Translation(W(56., y+1.12, F+.95))))
for i in range(5): z = F+1.0+.42*i; cyl(wk, (X0+.55, 188.4, z), (X0+.55, 192.4, z), .13, None, 12, GLASS, OFF); cyl(wk, (X0+.55, 188.5, z), (X0+.55, 192.3, z), .05, None, 8, STRIP, OFF); [cyl(wk, (X0+.55, y, z), (X0+.55, y+.16, z), .17, None, 12, MECH, STEEL) for y in (188.3, 192.3)]
for y in (188.38, 192.4): solid(wk, (X0+.3, y-.06, F), (X0+.8, y+.06, F+3.05), PAINT, STEEL)
box(col, (X0+.5, 190.4, F+1.5), (.7, 4.2, 3)); sign(wk, (X0+.02, 190.4, F+3.7), EASTW, 3.2, .8, [('SUN TAN FOR WATER', .24, .12), ('GERMS: 0.  THEY KNOW WHAT THEY DID', .11, -.18, YEL)], NAVY)
# desk, gauges and the bar
show(wk, 'water', (X0+.06, 195.4, F+1.9), EASTW, 1.5, 1.1); show(wk, 'life', (X0+.06, 197.3, F+1.9), EASTW, 1.5, 1.1); solid(wk, (X0+.02, 194.4, F), (X0+.8, 198.3, F+.95), HULL, CREAM, .03); keys(wk, V((X0+.45, 196.3, F+.96)), V((0, 1, 0)), V((-1, 0, 0)), 2.8, .4, 26, 4); put(X0+.6, 194.8, F+.95, .4, lambda s, c: cabin.mug(s, 0, 0, 0, YEL)); put(X0+1.5, 196.2, F, 1.6, lambda s, c: mach.deckchair(s, 0, 0, 0))
for i, k in enumerate((1, 2, 3)):                                                           # level gauges: glass tubes with a float
    y = 205.3+i*.8; x = X0+.3; lv = .02 if ONE and k == 2 else (WZ-F)/(G-F); cyl(wk, (x, y, F+.9), (x, y, F+7.9), .13, None, 14, GLASS, OFF, False); cyl(wk, (x, y, F+.9), (x, y, F+.9+7*lv), .10, None, 14, PAINT, (.08, .45, .55)); cyl(wk, (x, y, F+.9+7*lv), (x, y, F+1.1+7*lv), .11, None, 14, PAINT, DRED); [cyl(wk, (x, y, z), (x, y, z+.2), .17, None, 14, MECH, BRASS) for z in (F+.75, F+7.85)]; txt(wk, str(k), .3, (X0+.31, y, F+8.35), (0, 1, 0), NAVY)
    [box(wk, (X0+.08, y+.27, F+.9+.7*q), (.05, .16 if q % 5 else .26, .03), PAINT, BLK) for q in range(11)]
sign(wk, (X0+.02, 206.1, F+8.95), EASTW, 2.6, .5, [('HOW FULL ARE WE', .2, 0)], NAVY)
def bar(s, c):
    box(s, (0, 0, .52), (3.4, .7, 1.04), PAINT, WOOD, .02); box(s, (0, 0, 1.07), (3.6, .86, .06), PAINT, (.70, .72, .72), .02); box(c, (0, 0, .55), (3.6, .86, 1.1))
    for i in range(3):
        x = -1.1+i*.75; cyl(s, (x, .22, 1.1), (x, .22, 1.5), .035, None, 8, MECH, BRASS); cyl(s, (x, .24, 1.48), (x, .02, 1.44), .03, None, 8, MECH, BRASS); box(s, (x, .22, 1.6), (.05, .05, .2), PAINT, (TEAM, DRED, YEL)[i])
        text(s, ('STILL', 'STILLER', 'STILLEST')[i], .1, (x, -.352, .8), (1, 0, 0), UP, PAINT, WHT, 2)
    for i in range(7): x = .55+.16*(i % 4); y = -.2+.2*(i//4); cyl(s, (x, y, 1.1), (x, y, 1.23), .035, .045, 10, GLASS, OFF, False); cyl(s, (x, y, 1.105), (x, y, 1.18), .034, .038, 10, WATER, OFF)
    text(s, 'WATER BAR', .2, (0, -.352, .5), (1, 0, 0), UP, PAINT, YEL, 2); text(s, 'HAPPY HOUR: ALWAYS', .1, (0, -.352, .28), (1, 0, 0), UP, PAINT, WHT, 2); stores.duck(s, 1.45, .1, 1.1, 3.6, 1.6)
BY = 221.5; put(X0+.75, BY, F, math.pi/2, bar); sign(wk, (X0+.02, BY, F+2.55), EASTW, 3.4, 1.2, [("TODAY'S VINTAGE: TUESDAY", .2, .34), ('NOSE: NONE.  BODY: ROUND', .15, .06, YEL), ('AFTERTASTE: MORE WATER', .15, -.16, YEL), ('YOU HAVE DRUNK IT BEFORE.  SO HAVE WE', .11, -.42)], (.10, .06, .04))
def stool(s, c, k): cyl(s, (0, 0, 0), (0, 0, .03), .2, None, 14, PAINT, BLK); cyl(s, (0, 0, .03), (0, 0, .7), .03, None, 8, MECH, STEEL); cyl(s, (0, 0, .7), (0, 0, .78), .19, None, 16, CLOTH, k)
[put(X0+1.75, BY+e, F, 0, lambda s, c: stool(s, c, TEAM2)) for e in (-1.1, 0., 1.1)]
def bench(s, c): box(s, (0, 0, .43), (2.4, .5, .08), PAINT, WOOD, .02); [box(s, (e, 0, .2), (.08, .42, .4), PAINT, STEEL) for e in (-1, 1)]; box(c, (0, 0, .24), (2.4, .5, .48))
for y in (195., 206.5, 219.): put(55.3, y, F, math.pi/2, bench)
put(54.2, 214.2, F, 0, lambda s, c: cabin.plant(s, 0, 0, 0, 1.5, R)); put(55.3, 218.4, F+.47, 1., lambda s, c: cabin.cat(s, 0, 0, 0))
sign(wk, (XG-T/2, 212., F+2.0), WESTW, 2.4, 1.6, [('NIGHT SHIFT RULES', .19, .55, YEL), ('NO TAPPING ON THE GLASS', .13, .24), ('NO FISH.  WE MEAN IT', .13, .02), ('NO LEMON SLICES', .13, -.2), ('THE CAT MAY WATCH', .13, -.42)], NAVY)
[box(wk, (X0+.3 if i % 2 else XG-.42, Y0+6+i*8.8 if i % 2 else bay(Y0+6+i*8.8), G-.24), (.3, 1.6, .06), BAY, OFF) for i in range(8) if i % 2 or i > 2]
for i, y in enumerate((180, 196, 212, 228, 243)): i and box(wk, (56.4, y, G-.22), (.4, 3., .06), BAY); SOCK.append((f'Light_Work_Gal{i}', W(54.2, y, F+4.4)))
SOCK += [('Light_Bay_Deck1', W(62, 200, C-1.2)), ('Light_Bay_Deck2', W(70, 252, C-1.2))]
[put(56.9, 188.2, F, .3, lambda s, c: pods.bucket(s, 0, 0, YEL)), put(56.4, 188.6, F, 0, lambda s, c: mach.cone(s, 0, 0))]

# ================================================================== THINGS IN THE WATER, AND OVER IT
def under(x, y, z, a, fn, s=None): place(s or pr, M.Translation(W(x, y, z)) @ M.Rotation(sx*a, 4, 'Z'), fn)
def loop(name, rate, x, y, z, r, fn, a=0.):
    """something that goes round in a circle, nose along its way"""
    q = proto(name); c = proto('c'); m = M.Translation((r, 0, 0)) @ M.Rotation(0 if rate > 0 else math.pi, 4, 'Z'); q.mat(m); fn(q, c); q.mat(M()); ITEMS.append((f'Spin_Y_{rate}_{name}', q, M.Translation(W(x, y, z)) @ M.Rotation(a, 4, 'Z')))
def turnm(p, prof, n, mat, c, base): old = p.M; p.mat(base @ M.Rotation(-math.pi/2, 4, 'X')); lathe(p, (0, 0, 0), prof, n, mat, c); p.mat(old)      # turned shape along +y
def sub(p, c, body, words):
    """small round submarine, nose towards +y"""
    b = p.M.copy(); turnm(p, [(0, -2.1), (.35, -2.0), (.7, -1.4), (.95, -.6), (1.0, .2), (.9, .9)], 22, PAINT, body, b); turnm(p, [(.9, .9), (.93, .95), (.93, 1.08), (.86, 1.1)], 22, PAINT, BRASS, b); turnm(p, [(.86, 1.05), (.75, 1.45), (.45, 1.78), (0, 1.9)], 18, GLASS, OFF, b)
    p.mat(b); cabin.disc(p, (0, .93, 0), (-1, 0, 0), UP, .9, PAINT, NAVY, 22); box(p, (0, 1.1, -.45), (1.1, .4, .08), PAINT, WOOD); box(p, (0, .97, .25), (.7, .04, .3), PAINT, BLK); [box(p, (-.25+.1*i, 1.0, .25), (.05, .03, .05), (GREEN, RED, BAY)[i % 3], OFF) for i in range(6)]
    k_ = proto('pilot'); stores.duck(k_, 0, 0, 0, math.pi, 3.4); m = b @ M.Translation((0, 1.2, -.41)); n0, f0 = len(p.v), len(p.f); p.v += [m @ v for v in k_.v]; p.f += [[n0+i for i in f] for f in k_.f]; p.m += k_.m; p.c += k_.c; p.s += k_.s
    cyl(p, (0, 0, .85), (0, 0, 1.45), .42, .38, 16, PAINT, body); cyl(p, (0, 0, 1.45), (0, 0, 1.52), .44, None, 16, PAINT, BRASS); cyl(p, (.15, -.1, 1.5), (.15, -.1, 2.2), .05, None, 8, MECH, STEEL); box(p, (.15, .02, 2.2), (.12, .3, .12), MECH, STEEL)
    for e in (-1, 1): cyl(p, (e*.75, 1.15, -.55), (e*.75, 1.35, -.55), .16, .2, 12, PAINT, STEEL); cyl(p, (e*.75, 1.35, -.55), (e*.75, 1.36, -.55), .16, None, 12, WHITE, OFF); box(p, (e*1.15, -.9, 0), (.6, .7, .08), PAINT, BRASS); [cyl(p, (e*.97, y, .1), (e*1.03, y, .1), .2, None, 14, MECH, BRASS) or cyl(p, (e*1.03, y, .1), (e*1.04, y, .1), .15, None, 14, BAY, OFF) for y in (-.35, .3)]
    box(p, (0, -1.75, .55), (.08, .7, .9), PAINT, BRASS); [obox(p, V((0, -2.2, 0)), V((math.cos(a), 0, math.sin(a))), V((-math.sin(a)*.6, .8, math.cos(a)*.6)), V((math.cos(a+1.57)*.8, -.6, math.sin(a+1.57)*.8)), .5, .09, .02, PAINT, BRASS) for a in (0, 1.57)]
    for e in (-1, 1): text(p, words, .2, (e*1.0, -.1, -.35), (0, e, 0), UP, PAINT, BLK, 2)
def crab(s, c, k=YEL):
    """window cleaner on legs"""
    lathe(s, (0, 0, 0), [(.0, .22), (.42, .25), (.5, .4), (.34, .62), (0, .7)], 18, PAINT, k); [cyl(s, (.18*e, .4, .52), (.18*e, .46, .8), .03, None, 6, PAINT, BLK) or cabin.blob(s, (.18*e, .47, .84), (.08, .08, .08), GREEN, OFF, 1, 8) for e in (-1, 1)]
    for e in (-1, 1):
        for y in (-.3, 0, .3): cyl(s, (e*.42, y, .4), (e*.8, y*1.6, .62), .035, None, 6, MECH, STEEL); cyl(s, (e*.8, y*1.6, .62), (e*.98, y*2, 0), .03, .015, 6, MECH, STEEL)
    cyl(s, (-.45, .62, .12), (.45, .62, .12), .1, None, 12, CLOTH, WHT)
def raft(s, c, k): [cyl(s, (e*.3, -.8, 0), (e*.3, .8, 0), .16, None, 12, PAINT, k if e else WHT) for e in (-1, 0, 1)]; cyl(s, (-.45, .72, .18), (.45, .72, .18), .14, None, 10, CLOTH, WHT)
def flamingo(s, c):
    N = 20; P = lambda a, b: V(((.62+.2*math.cos(b))*math.cos(a), (.62+.2*math.cos(b))*math.sin(a), .2*math.sin(b)+.1)); s.shared([P(6.2832*i/N, 6.2832*j/8) for i in range(N) for j in range(8)], [(i*8+j, (i+1) % N*8+j, (i+1) % N*8+(j+1) % 8, i*8+(j+1) % 8) for i in range(N) for j in range(8)], PAINT, PINK)
    Q = [V((0, .72, .2)), V((0, .95, .55)), V((0, .85, .95)), V((0, .72, 1.2)), V((0, .85, 1.38))]; [cyl(s, a, b, .1, .09, 10, PAINT, PINK) for a, b in zip(Q, Q[1:])]; cabin.blob(s, (0, .92, 1.4), (.12, .16, .12), PAINT, PINK, 1, 10); cyl(s, (0, 1.04, 1.4), (0, 1.22, 1.3), .06, .02, 8, PAINT, BLK)
def chair(s, c):                                                                           # lifeguard
    [cyl(s, (e*.55, f*.55, 0), (e*.38, f*.34, 1.4), .04, None, 6, PAINT, WHT) for e in (-1, 1) for f in (-1, 1)]; [cyl(s, (-.5, -.52+.0*i, .3+.35*i), (.5, -.52, .3+.35*i), .025, None, 6, PAINT, WHT) for i in range(3)]; box(s, (0, 0, 1.42), (.85, .8, .08), PAINT, DRED, .02); box(s, (0, .38, 1.9), (.85, .08, .9), PAINT, DRED, .02); box(c, (0, 0, .9), (1.1, 1.1, 1.8)); text(s, 'LIFEGUARD', .13, (0, .425, 2.0), (-1, 0, 0), UP, PAINT, WHT, 2); text(s, '(CANNOT SWIM)', .08, (0, .425, 1.84), (-1, 0, 0), UP, PAINT, YEL, 2)
def buoy(s, c): stores.torus(s, (0, 0, 0), EASTW, UP, .32, .07, DRED, 20, 8); [cyl(s, (.32*math.cos(a)-.02, 0, .32*math.sin(a)), (.32*math.cos(a)+.02, 0, .32*math.sin(a)), .078, None, 8, PAINT, WHT) for a in (0, 1.57, 3.14, 4.71)]
def duckfleet(s, c, n=9, seed=1, r0=.5):
    q = random.Random(seed)
    for i in range(n): a, d = i*2.4, r0*math.sqrt(i+.3); stores.duck(s, d*math.cos(a), d*math.sin(a), 0, q.uniform(0, 6.28), q.uniform(1.6, 2.4) if i else 6.)
def diver(s, c, k, name): eva.suit(s, 0, 0, 0, 0, k, name)
loop('Sub', 1 if ONE else -1, 68.4 if ONE else 67.5, 199. if ONE else 230., F+5.6, 6.2 if ONE else 6.4, lambda p, c: sub(p, c, (.80, .50, .05) if ONE else (.72, .16, .08), 'LEAK FINDER' if ONE else 'PRUNE'), 2.2 if ONE else 3.4)
for x, y, a, z in ((60.4, 192.1, 1.4, F), (62.6, 204., -.7, F), (60.2, 180., .4, F)): under(x, y, z, a, crab)
if ONE:                                                                                     # cell 1: what the night shift dropped
    under(62.2, 196.6, F+.02, .5, lambda s, c: stores.gnome(s, 0, 0, 0, 0)); under(61.8, 208.8, F, 1.9, lambda s, c: mach.deckchair(s, 0, 0, 0))
    def chest(s, c):
        box(s, (0, 0, .3), (1.1, .7, .6), PAINT, WOOD, .02); [box(s, (e, 0, .31), (.08, .73, .64), PAINT, BRASS) for e in (-.42, .42)]; obox(s, V((0, .52, .92)), V((1, 0, 0)), V((0, .5, .86)), V((0, -.86, .5)), .55, .35, .12, PAINT, WOOD); q = random.Random(4)
        for i in range(60): a, d = q.uniform(0, 6.28), q.uniform(0, .4); cyl(s, (d*math.cos(a)*1.1, d*math.sin(a)*.65, .6+.12*(1-d*2)), (d*math.cos(a)*1.1, d*math.sin(a)*.65, .63+.12*(1-d*2)), .05, None, 8, MECH, BRASS)
        text(s, 'LOST PROPERTY', .12, (0, -.356, .3), (1, 0, 0), UP, PAINT, YEL, 2)
    under(63.6, 192.2, F, -1.2, chest)
else:                                                                                      # the lost city, built by the night shift over eleven years
    def temple(s, c, w=5., d=3.4, n=6, h=2.2, k=OFF):
        for i in range(3): box(s, (0, 0, .1+.2*i), (w+1.2-.4*i, d+1.2-.4*i, .2), PAINT, k)
        for i in range(n):
            for y in (-d/2+.2, d/2-.2):
                x = -w/2+.25+(w-.5)*i/(n-1); hh = h if not (i == n-2 and y < 0) else h*.45; cyl(s, (x, y, .6), (x, y, .6+hh), .2, .165, 12, PAINT, k); cyl(s, (x, y, .6+hh), (x, y, .7+hh), .26, None, 12, PAINT, k)
        box(s, (0, 0, .8+h), (w, d, .3), PAINT, k)
        for e in (-1, 1): s.face([(e*w/2, -d/2, .95+h), (e*w/2, d/2, .95+h), (e*w/2, 0, 1.75+h)][::e], PAINT, k)
        for e in (-1, 1): f = [(-w/2, e*d/2, .95+h), (w/2, e*d/2, .95+h), (w/2, 0, 1.75+h), (-w/2, 0, 1.75+h)]; s.face(f if e < 0 else f[::-1], PAINT, shade(k, .9))
        [obox(s, V((-w/2-.03, 0, h+1.2)), V((0, 1, 0)), UP, V((-1, 0, 0)), .5, .14, .03, PAINT, BRASS)]
    ZT = F+dep(230); [solid(pr, (a, b, ZT), (a2, b2, ZT+.14), PAINT, shade(CREAM, .9), .03) for a, b, a2, b2 in ((65.2, 217.7, 72.4, 222.3), (69., 237.7, 74.6, 242.3))]      # the temples stand on the girders, the streets run between them
    under(68.8, 220., ZT+.14, 0, lambda s, c: temple(s, c)); under(71.8, 240., ZT+.14, 0, lambda s, c: temple(s, c, 3.4, 2.6, 4, 1.8, CREAM))
    def tower(s, c, h, k): cyl(s, (0, 0, 0), (0, 0, h), .75, .6, 16, PAINT, k); [box(s, (.62*math.cos(a), .62*math.sin(a), h+.15), (.3, .3, .36), PAINT, k) for a in [i*1.047 for i in range(6)]]; [cyl(s, (.66*math.cos(a), .66*math.sin(a), z), (.72*math.cos(a), .72*math.sin(a), z), .12, None, 8, BAY, OFF) for a in (3.1, 1.6, 4.7) for z in (h*.45, h*.75)]
    for x, y, h, k in ((64.6, 224.2, 3.4, CREAM), (64.2, 236., 2.6, OFF), (75.6, 216., 4.6, OFF), (75.4, 224., 5.4, CREAM), (74., 232., 3.6, OFF)): under(x, y, F, h, lambda s, c: tower(s, c, h, k))
    def king(s, c): box(s, (0, 0, .4), (1.6, 1.6, .8), PAINT, OFF, .04); eva.suit(s, 0, 0, .8, 0, BRASS, 'KING', None, 1.5); cyl(s, (.95, 0, .8), (.95, 0, 4.4), .04, None, 8, PAINT, BRASS); [cyl(s, (.95+e*.22, 0, 3.9), (.95+e*.22, 0, 4.5), .03, .01, 6, PAINT, BRASS) for e in (-1, 0, 1)]; box(s, (.95, 0, 3.9), (.5, .05, .06), PAINT, BRASS); text(s, 'LOST CITY', .24, (0, -.806, .5), (1, 0, 0), UP, PAINT, NAVY, 2); text(s, 'POPULATION: DAMP', .13, (0, -.806, .22), (1, 0, 0), UP, PAINT, NAVY, 2)
    under(63.2, 228., F, -math.pi/2, king); [sign(wk, (61.4, y+.21, F+1.75), NORTHW, 2.6, .7, [(a, .26, .1), (b, .13, -.18, YEL)], NAVY) for y, a, b in ((214, 'WET STREET', 'NO PARKING'), (218, 'GIRDER ROW', 'VERY LONG GARDENS'), (222, 'LOWER STREET', 'THERE IS NO UPPER STREET'), (234, 'DAMP LANE', 'RISING'))]; sign(wk, (XG-T/2, 232., F+1.75), WESTW, 1.9, 1.3, [('THE LOST CITY', .19, .42, YEL), ('BUILT BY THE NIGHT SHIFT', .12, .16), ('11 YEARS, 0 PERMITS', .12, -.04), ('LOST AGAIN EVERY FRIDAY', .12, -.24)], NAVY)
q = random.Random(5)
for i in range(16):                                                                         # weed that is not weed: brushes that comb the water
    x, y = q.uniform(60, 70), q.choice((248, 252, 256))+q.uniform(-1.1, 1.1); L = q.uniform(3, 6); st = proto(f'Kelp{i}'); [cyl(st, (.10*math.sin(z*1.3), 0, z), (.10*math.sin(z*1.3+.65), 0, z+.5), .03, None, 5, CLOTH, (.10, .36, .22)) for z in [j*.5 for j in range(int(L*2))]]; [obox(st, V((.10*math.sin(z*1.3)+.16*(1 if j % 2 else -1), 0, z)), V((1, 0, .5)).normalized() if j % 2 else V((-1, 0, .5)).normalized(), V((0, 1, 0)), UP, .2, .05, .01, CLOTH, (.14, .46, .26)) for j, z in enumerate([.4+.33*j for j in range(int(L*3)-2)])]; ITEMS.append((f'Swing_X_{q.randint(4, 8)}_{q.randint(6, 12)}_Brush{i:02d}', st, M.Translation(W(x, y, F))))
sign(wk, (X0+.45, YG-T/2, F+4.6), SOUTHW, .8, .9, [('NOT', .12, .28), ('SEAWEED', .12, .1, YEL), ('BRUSHES', .12, -.1), ('(PROBABLY)', .1, -.3)], NAVY)
sign(wk, (54.4, 250-.29, F+2.0), SOUTHW, 5.4, 2.2, [('THIS IS A GIRDER', .46, .62), ('IT IS HOLDING UP THE WATER', .24, .14), ('AND YOU.  SAY THANK YOU', .24, -.2, YEL), ('THERE ARE 31 MORE.  THEY ALL LISTEN', .15, -.62)], TEAM)      # seen through the end window
# diving platform, cell 3
put(DP[0]+1.1, DP[1]+1.1, G, -.5, lambda s, c: diver(s, c, YEL, 'SVEN')); put(DP[0]+2.4, DP[1]+1.0, G, .2, lambda s, c: diver(s, c, TEAM2, 'IDA'))
def rack(s, c): box(s, (0, 0, .06), (2.4, .5, .12), PAINT, STEEL); [box(s, (e*1.15, 0, .7), (.08, .5, 1.4), PAINT, STEEL) for e in (-1, 1)]; [cyl(s, (-.95+.38*i, 0, .12), (-.95+.38*i, 0, 1.15), .15, None, 14, PAINT, YEL if i % 2 else TEAM2) or cyl(s, (-.95+.38*i, 0, 1.15), (-.95+.38*i, 0, 1.3), .15, .05, 14, PAINT, STEEL) for i in range(6)]; box(c, (0, 0, .7), (2.4, .5, 1.4))
put(DP[2]-.5, DP[1]+2.2, G, math.pi/2, rack); put(DP[2]-1.2, DP[3]-1.1, G, .5, chair); put(DP[0]+.62, DP[3]-1.2, G, .2, lambda s, c: cabin.boots(s, 0, 0, YEL)); put(DP[0]+1.3, DP[3]-.9, G, .2, lambda s, c: pods.bucket(s, 0, 0, TEAM2))
[sign(wk, (LX+2.4, DP[1]+.05+e*.04, G+.74), (0, e, 0), 2.2, .6, [('SWIMMING: NO', .2, .12), ('FALLING IN: FILL IN FORM 9', .11, -.14, YEL)], DRED, WHT, .04) for e in (-1, 1)]; place(pr, M.Translation(W(LX-2.6, DP[1]+.16, G+.62)), buoy)
loop('Raft', 1, 58.8, 262., WZ+.02, 3.6, lambda s, c: raft(s, c, TEAM2), .8)
if ONE:                                                                                    # lanes marked for a race that never happened
    for i in range(4):
        y = 266.5+i*2.4; n = 34
        for j in range(n): x = lerp(X0+1.5, 71.2, (j+.5)/n); cyl(pr, (x-.2, y, WZ), (x+.2, y, WZ), .09, None, 8, PAINT, WHT if j % 2 else DRED)
        i < 3 and [box(pr, (X0+.7, y+1.2, G-.35), (1.0, .8, .3), PAINT, WHT, .03), txt(pr, str(i+1), .28, (X0+1.215, y+1.2, G-.35), (0, 1, 0), DRED)]
    under(66., 264., WZ-.06, 1., flamingo)
else: under(66.5, 266.4, WZ-.04, .4, lambda s, c: duckfleet(s, c, 26, 3)); under(58., 270.5, WZ-.06, 2.2, flamingo)
under(80., 186., WZ-.04, .4, lambda s, c: duckfleet(s, c, 5, 8)); [place(pr, M.Translation(W(x, BH[0]-W2-.02, G+.62)), buoy) for x in (64.5, 76.5)]
sign(wk, (XE-.09, BH[0], G+1.7), WESTW, 1.7, .9, [('END OF WALK', .19, .2), ('SEVEN METRES TO SPACE', .1, -.03, YEL), ('LEAN THE OTHER WAY', .1, -.2, YEL)], DRED); sign(wk, (XE-.09, BH[1], G+1.7), WESTW, 1.7, .9, [('VIEWPOINT', .22, .2), ('OF MORE WATER', .13, -.05, YEL), ('BRING A FRIEND', .1, -.24, YEL)], NAVY)
for y in BH[:2]: [cyl(wk, (XE-.05, y+e*.6, G), (XE-.05, y+e*.6, G+1.4), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]

# ================================================================== CELL 2 DRY, starboard only
if ONE:
    for x, y, a, b in ((63, 216, 2.4, 1.2), (72.5, 224, 3.2, 1.3), (84, 220, 1.7, 1.3), (76, 240, 3.4, 1.3), (62.6, 236, 1.4, .9)):                 # puddles
        q = random.Random(x); P = [V((x+a*math.cos(t)*q.uniform(.8, 1.1), y+b*math.sin(t)*q.uniform(.8, 1.1), F+.012)) for t in [6.2832*i/22 for i in range(22)]]; wa.face(P, WATER, OFF)
    for y0, y1 in ((BH[0]+T/2, BH[1]-T/2),):                                                 # tide mark round the walls
        for a, b, n in (((XG+T/2+.012, y0), (XG+T/2+.012, 223.9+0*y1), EASTW), ((XG+3.6, y0+.012), (XG+.6, y0+.012), NORTHW)): fc(sh, [(*a, WZ-.12), (*b, WZ-.12), (*b, WZ+.05), (*a, WZ+.05)], n, PAINT, (.30, .40, .30))
    sign(sh, (71., BH[1]-T/2-FI-.03, F+9.2), SOUTHW, 13., 1.5, [('9.9 METRES UNDER WATER', .8, .25), ('ON A NORMAL DAY', .4, -.42, YEL)], TEAM); sign(sh, (71., BH[0]+T/2+FI+.03, F+9.2), NORTHW, 11., 1.5, [('CELL 2', .8, .25), (f'{TONS[1]:,} TONNES WHEN FULL', .4, -.42, YEL)], TEAM)
    SX, SY = 80.5, 230.5                                                                     # scaffold against the hull side
    for i in range(3):
        for j in range(2): cyl(pr, (SX+j*2, SY+i*1.5, F), (SX+j*2, SY+i*1.5, F+8.8), .04, None, 6, PAINT, STEEL)
    for l in range(4):
        z = F+2.1*(l+1); solid(pr, (SX-.05, SY-.1, z-.06), (SX+2.05, SY+3.1, z), PAINT, WOOD); [cyl(pr, (SX+j*2, SY-.1, z+h), (SX+j*2, SY+3.1, z+h), .03, None, 5, PAINT, YEL) for j in range(2) for h in ((1.,) if l == 3 else ())]; [cyl(pr, (SX, SY+1.5*(i+l % 2)-0, z-2.1), (SX, SY+1.5*(i+1-l % 2), z), .025, None, 5, PAINT, STEEL) for i in range(2)]
    [cyl(pr, (SX-.12, SY+.6+e*.22, F), (SX-.12, SY+.6+e*.22, F+9.2), .025, None, 5, PAINT, YEL) for e in (-1, 1)]; [cyl(pr, (SX-.12, SY+.38, F+.3*i+.3), (SX-.12, SY+.82, F+.3*i+.3), .016, None, 5, PAINT, YEL) for i in range(29)]
    sign(pr, (SX-.08, SY+2.1, F+1.5), WESTW, 1.9, .9, [('SCRUBBING IN PROGRESS', .16, .2), ('38% DONE.  38% ALL YEAR', .13, -.05, YEL), ('MISSED A BIT: SEE LEFT', .11, -.26, YEL)], NAVY); put(SX+1, SY+.5, F+8.4, 0, lambda s, c: pods.bucket(s, 0, 0, YEL)); put(SX+1, SY+2.3, F+8.4, 1.4, lambda s, c: mach.deckchair(s, 0, 0, 0))
    def floorbot(p, c): lathe(p, (0, 0, 0), [(.95, .12), (1.0, .35), (.8, .75), (.3, .95), (0, .95)], 26, PAINT, TEAM2); cyl(p, (0, 0, .02), (0, 0, .14), 1.05, None, 26, CLOTH, WHT); cyl(p, (0, .5, .85), (0, .5, 1.3), .03, None, 6, MECH, STEEL); cabin.blob(p, (0, .5, 1.36), (.1, .1, .1), RED, OFF, 1, 10); [box(p, (e*.3, .78, .62), (.16, .06, .16), WHITE, OFF) for e in (-1, 1)]; text(p, 'MOPSY', .2, (1.0, 0, .5), (0, 1, 0), UP, PAINT, WHT, 2); text(p, 'MOPSY', .2, (-1.0, 0, .5), (0, -1, 0), UP, PAINT, WHT, 2)
    loop('Mopsy', 6, 79., 220., F, .5, floorbot)
    # staging over the girders, with stairs into four of the bays
    P_ = F+dep(230)+.08; A0, A1, S0, S1 = 66.4, 68., 213., 243.; solid(pr, (A0, S0, P_-.08), (A1, S1, P_), PAINT, WOOD); [box(pr, (x, (S0+S1)/2, P_-.05), (.06, S1-S0, .13), PAINT, YEL) for x in (A0-.03, A1+.03)]; [box(pr, ((A0+A1)/2, S0+1.5*i, P_+.002), (A1-A0, .012, .004), PAINT, BLK) for i in range(1, 20)]
    [pr.mat(MX) or solid(pr, (x-.06, y-.06, F), (x+.06, y+.06, P_-.08), PAINT, STEEL) for x in (A0+.1, A1-.1) for y in (S0+.1, S1-.1)]; DOWN = (220., 232., 236.)
    for y, x0, x1, z0, z1 in [(228.95, A0-4.5, A0, F, P_)]+[(y, A1, A1+4.4, P_, F) for y in DOWN]:
        for s in (pr, col): s.mat(MX @ M.Rotation(-math.pi/2, 4, 'Z'))
        flight(pr, -y-.7, -y+.7, x0, x1, z0, z1)
        for s in (pr, col): s.mat(MX)
    rail(pr, (A0+.05, S0, P_), (A0+.05, 228.25, P_)); rail(pr, (A0+.05, 229.65, P_), (A0+.05, S1, P_)); [rail(pr, (A0+.05, y, P_), (A1-.05, y, P_)) for y in (S0+.05, S1-.05)]
    for a, b in zip([S0]+[y+.7 for y in DOWN], [y-.7 for y in DOWN]+[S1]): rail(pr, (A1-.05, a, P_), (A1-.05, b, P_))
    sign(pr, (A0-4.5, 229.75, F+1.5), SOUTHW, 1.5, 1., [('THIS WAY UP', .19, .26), ('AND OVER', .19, .02, YEL), ('THE GIRDERS STAY', .11, -.2), ('WE ASKED', .11, -.36, YEL)], NAVY)
    for y, n, words in ((222, SOUTHW, [('MOPSY', .34, .3), ('SHE HAD THE WHOLE FLOOR ONCE', .15, -.02, YEL), ('SHE DOES NOT TALK ABOUT IT', .15, -.28)]), (238, SOUTHW, [('PRIVATE BEACH', .34, .3), ('SEA: BACK ON FRIDAY', .17, -.02, YEL), ('PLEASE BRING OWN SAND', .15, -.28)]), (230, SOUTHW, [('FIVE STEPS FORWARD, THEN A GIRDER', .15, .3), ('THIRTY SIDEWAYS, THEN A WALL', .15, .06, YEL), ('BEST BATH ON THE SHIP', .15, -.2)])):
        sign(sh, (75.4 if y != 230 else 83., y-.21, F+1.65), n, 3., 1.1, words, TEAM)
    for i, y in enumerate(f for f in FR if BH[0] < f < BH[1]):                               # what each girder carries when the cell is full
        for n in (NORTHW, SOUTHW): txt(sh, str(i+11), .7, V((A1+5.3 if n.y < 0 else A0-1.1, y, F+1.75))+n*.03, UP.cross(n), NAVY)
        box(pr, ((A0+A1)/2, y, P_+.006), (1.2, .5, .008), PAINT, YEL); txt(pr, f'GIRDER {i+11}: {round(4*(xo(y)-IN)*(WZ-F), -1):.0f} T', .13, ((A0+A1)/2, y, P_+.013), (1, 0, 0), BLK, (0, 1, 0))
    put(76., 236.2, F, 2.6, lambda s, c: mach.deckchair(s, 0, 0, 0)); put(78., 235.4, F, .4, lambda s, c: stores.cactus(s, 0, 0, 0)) if False else None; put(77.6, 236.6, F, 2., lambda s, c: stores.gnome(s, 0, 0, 0, 0)); put(75., 235.2, F, .3, lambda s, c: pods.bucket(s, 0, 0, TEAM2)); under(79.6, 236., F+.08, 1.3, flamingo)
    def finds(s, c):                                                                       # table with everything found on the bottom
        box(s, (0, 0, .78), (4.2, 1.1, .06), PAINT, WOOD, .01); [box(s, (x, y, .38), (.07, .07, .76), PAINT, STEEL) for x in (-2, 2) for y in (-.45, .45)]; box(c, (0, 0, .42), (4.2, 1.1, .84))
        stores.duck(s, -1.75, .1, .81, .4, 2.); stores.cup(s, -1.35, .2, .81, 0, .3); stores.gnome(s, -.95, .1, .81, -.2); stores.guitar(s, -.35, .1, .81, .3); stores.globe_(s, .3, .15, .81, 0); stores.hat(s, .75, -.1, .81, 0, BLK, .3); cabin.mug(s, 1.1, .2, .81, YEL); cabin.mug(s, 1.25, -.1, .81, DRED); stores.cactus(s, 1.6, .2, .81, 0); stores.egg(s, 1.85, -.2, .81, 0)
        [box(s, (-.2+.12*i, -.38, .815), (.02, .2, .01), MECH, STEEL) or cabin.blob(s, (-.2+.12*i, -.25, .817), (.03, .045, .01), MECH, STEEL, 1, 8) for i in range(9)]
        box(s, (0, .58, 1.6), (3.4, .05, .9), PAINT, NAVY); [box(s, (e*1.5, .58, .9), (.05, .05, 1.5), PAINT, STEEL) for e in (-1, 1)]; [text(s, t, z, (0, .55, h_), (1, 0, 0), UP, PAINT, k, 2) for t, z, h_, k in (('FOUND ON THE BOTTOM', .2, 1.85, YEL), ('SPOONS: 212.  OWNERS: 0', .14, 1.58, WHT), ('THE CACTUS WAS ALIVE', .14, 1.34, WHT))]
    put(72.6, 226.95, F, math.pi, finds)
    def trolley(s, c): box(s, (0, 0, .5), (.55, .85, .04), MECH, STEEL); [cyl(s, (e*.3, y, .45), (e*.3, y, 1.0), .015, None, 5, MECH, STEEL) for e in (-1, 1) for y in (-.45, -.15, .15, .45)]; [cyl(s, (e*.3, -.5, z), (e*.3, .5, z), .015, None, 5, MECH, STEEL) for e in (-1, 1) for z in (.6, .8, 1.)]; cyl(s, (-.3, -.62, 1.08), (.3, -.62, 1.08), .03, None, 8, PAINT, DRED); [cyl(s, (e*.24-.02, y, .08), (e*.24+.02, y, .08), .08, None, 10, PAINT, BLK) or cyl(s, (e*.24, y, .1), (e*.24, y, .5), .015, None, 5, MECH, STEEL) for e in (-1, 1) for y in (-.35, .35)]; box(c, (0, 0, .5), (.6, 1., 1.))
    put(80., 227.3, F, 1.3, trolley); [put(x, y, F, x, lambda s, c: mach.cone(s, 0, 0)) for x, y in ((60.9, 226.7), (77.6, 218.7), (74.2, 229.3), (74.6, 230.8))]; put(74.2, 233.2, F, .6, lambda s, c: pods.bucket(s, 0, 0, YEL)); put(75., 233.3, F, 0, lambda s, c: pods.bucket(s, 0, 0, TEAM2))
    pipe(pr, [(73.4, 233.2, F+.08), (75., 231.4, F+.08), (77., 230.9, F+.08), (79., 232.6, F+.08), (80.3, 232.2, F+.08)], .06, DRED, PAINT, 8, 99.)
    lathe(sh, (77, 228, F), [(1.1, .02), (.9, .03), (0, .03)][::1], 24, MECH, GUN); sign(pr, (77, 229.4, F+.62), SOUTHW, 1.6, .5, [('THE PLUG', .2, .06), ('NO.', .14, -.14, YEL)], DRED, WHT, .04); [cyl(pr, (77+e*.6, 229.42, F), (77+e*.6, 229.42, F+.4), .025, None, 5, PAINT, STEEL) for e in (-1, 1)]
    for i, (x, y) in enumerate(((61.4, 216.), (61.4, 240.), (84., 223.6), (82., 240.))): cyl(pr, (x, y, F), (x, y, F+3.2), .05, None, 8, PAINT, YEL); box(pr, (x, y, F+3.3), (.9, .5, .36), PAINT, BLK, .03); [box(pr, (x+e*.2, y, F+3.1), (.34, .4, .04), WHITE) for e in (-1, 1)]; [cyl(pr, (x, y, F+.9), (x+.6*math.cos(a), y+.6*math.sin(a), F), .03, None, 5, PAINT, YEL) for a in (.5, 2.6, 4.7)]; cyl(col, (x, y, F), (x, y, F+3), .3, None, 6)
    SOCK += [(f'Light_Bay_Dry{i}', W(x, y, F+9.4)) for i, (x, y) in enumerate(((66, 221), (78, 237)))]

import escape; escape.fit('tank', [sh, wk, pr], SOCK, sx)      # the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
wa.fine = pr.fine = wk.fine = (0, 0); sh.fine = (22, 6); root = add('WaterTank'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, wk, pr)]; wet = add(wa.name+'_'+SIDE, mesh(wa), root)
for n, s, m in ITEMS: add(n+'_'+SIDE, mesh(s), root, m)
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
if not (REN and QUICK): bake_ao(obs, [wet], 8, 36, .36)
lo = SIDE.lower(); vis = list(bpy.data.objects); print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK))
export(f'{OUT}/interior_water_{lo}.glb', vis, export_tangents=True)
croot = add('WaterTankCollision'+SIDE, None); cs = [croot, add('TankCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_water_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*(X0-2.4), sx*max(x for _, x in OUTER))); json.dump(dict(name='water_tank_'+lo, label='Water tank', file=f'interior_water_{lo}.glb', collider=f'interior_water_{lo}_collider.glb', min=[a, F, -Y1], max=[b, C, -Y0], lights=[]), open(f'{OUT}/hall_water_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.05, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2200 if 'Water' in n else 2600 if 'Bay' in n else 160; l.color = (.35, .85, .95) if 'Water' in n else (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E, U = F+1.7, G+1.7; VW = {'enter': ((X0+.4, YD, E), (66, 203, F+3.4), 14), 'gal': ((54.6, 193.4, E), (53.6, 225, F+3), 13), 'galb': ((55, 243, E), (54, 200, F+4), 13), 'plant': ((55.2, 194, E), (53.4, 176, F+2), 13), 'win': ((54.4, 206.6, E), (70, 203, F+4), 13), 'sub': ((55, 224, E), (62, 226, F+5.4), 20), 'end': ((53.6, 236, E), (54.5, 260, F+4), 13), 'bar': ((55.6, 219, E), (51, 222.4, F+1.5), 14), 'gauge': ((55.6, 203, E), (50.4, 206.6, F+4), 13), 'top': ((56, 243.5, U), (75, 262, G-.6), 13), 'long': ((70, 252, U), (62, 300, WZ), 13), 'dive': ((70.6, 256.8, U), (69, 268, WZ-.4), 12), 'plat': ((71.2, 260.2, U), (65.6, 257, G+1), 13), 'aft': ((57, 208, U), (74, 178, WZ-1), 13), 'over': ((70, 226, U), (76, 234, F), 13), 'hatch': ((53.4, 228.4, E), (60, 229.2, F+1.4), 14), 'cycle': ((54, 184.6, E), (58, 188.2, F+4), 14), 'stair': ((55.6, 224, E), (50.8, 236, F+6), 13)}
    VW |= {'dry': ((60.2, 227.6, E), (80, 228.2, F+2.5), 13), 'dryb': ((67.2, 214, F+4.3), (71, 236, F+1.6), 13), 'dryw': ((67.2, 242.4, F+4.3), (76, 218, F+1), 13), 'finds': ((71, 229.5, E), (73, 226.6, F+1.3), 16), 'scaf': ((67.2, 230, F+4.3), (82, 233.4, F+1.6), 14), 'beach': ((71.4, 235.4, E), (79, 236.6, F+.6), 15)} if ONE else {'city': ((55.4, 219, E), (70, 221, F+2), 13), 'cityb': ((55.4, 238, E), (70, 233, F+3), 13)}
    VW.update({k: ((sx*p[0], *p[1:]), (sx*t[0], *t[1:]), f) for k, (p, t, f) in escape.VIEWS.items()}) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = W(*p), W(*t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/wt_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
