"""The reactor hall: 68 x 80 x 64 m under the reactor housing. Same origin, axes and deck grid as the shell, so spawn it at the ship's transform.
Writes interior_reactor.glb, interior_reactor_collider.glb and hall_reactor.json (its entry for interiors.json).   usage: python build_reactor_hall.py <texdir> <outdir> 0 [render_dir [views]]"""
from interior_kit import *
import json, halls, deep, mach, cabin
H = halls.HALL; X, YA, YB, F, C, G = H['hx'], H['y0'], H['y1'], H['z0'], H['z1'], H['gallery']; YC = (YA+YB)/2; WX = H['way']
TEAL = (.06, .30, .32); CREAM = (.58, .52, .41); COPPER = (.72, .30, .12); NAVY = (.05, .09, .16); LAG = (.66, .67, .64); ORANGE = (.82, .30, .05)
sh, re, tu, pr, gal = [Sec('Reactor_'+n) for n in ('Shell', 'Core', 'Turbines', 'Props', 'Gallery')]; col = Sec('Collision'); ITEMS = []; SOCK = []
UP = V((0, 0, 1)); R.seed(5)
PLASMA, THREAD = 40, 41; MATS[PLASMA] = mk('CorePlasma', None, (0, 0, 0), 1, 0, (.03, .22, 1), 5); MATS[THREAD] = mk('CoreThread', None, (0, 0, 0), 1, 0, (.30, .75, 1), 9)

# ------------------------------------------------------------------ helpers
def solid(s, lo, hi, mat=HULL, c=OFF, ch=0., coll=True):
    lo, hi = V(map(min, lo, hi)), V(map(max, lo, hi)); box(s, (lo+hi)/2, hi-lo, mat, c, ch)
    if coll: col.mat(s.M); box(col, (lo+hi)/2, hi-lo); col.mat(M())
def lathe(s, o, prof, n=32, mat=HULL, c=OFF, smooth=True, coll=False):
    """turns a profile [(radius, height)], bottom to top, about a vertical axis; seen from outside. Reverse the list to see it from inside"""
    o = V(o)
    for t in ([s, col] if coll else [s]):
        k = n if t is s else 12
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            a = [o+V((r*math.cos(2*math.pi*i/k), r*math.sin(2*math.pi*i/k), z)) for r, z in ((r0, z0), (r1, z1)) for i in range(k)]
            fs = [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
            if r0 < 1e-4: fs = [(i, k+(i+1) % k, k+i) for i in range(k)]
            if r1 < 1e-4: fs = [(i, (i+1) % k, k+i) for i in range(k)]
            t.shared(a, fs, mat, c, smooth)
def ring(s, o, r0, r1, z0, z1, n=32, mat=HULL, c=OFF, ch=.15, top=None):
    """square-section ring with bevelled outer edges"""
    lathe(s, o, [(r0, z0), (r1-ch, z0)], n, mat, shade(c, .7), False); lathe(s, o, [(r1-ch, z0), (r1, z0+ch), (r1, z1-ch), (r1-ch, z1)], n, mat, c, False); lathe(s, o, [(r1-ch, z1), (r0, z1)], n, mat, top or shade(c, 1.1), False); lathe(s, o, [(r0, z1), (r0, z0)], n, mat, shade(c, .8), False)
def rail(s, a, b, coll=True, c=YEL):
    a, b = V(a), V(b); L = (b-a).length; n = max(1, round(L/2)); d = (b-a)/L; m = V((-d.y, d.x, 0))*.02; k = V((0, 0, .12))
    for i in range(n+1): p = a.lerp(b, i/n); cyl(s, p, p+UP*1.1, .035, None, 5, PAINT, c, False)
    for h in (1.1, .6): cyl(s, a+UP*h, b+UP*h, .035 if h > 1 else .022, None, 5, PAINT, c, False)
    s.face([a-m, b-m, b-m+k, a-m+k], PAINT, c); s.face([a+m+k, b+m+k, b+m, a+m], PAINT, c); s.face([a-m+k, b-m+k, b+m+k, a+m+k], PAINT, c)
    if coll: u = UP*1.15; col.face([a, b, b+u, a+u]); col.face([a+u, b+u, b, a])
def flight(s, x0, x1, ya, yb, za, zb):
    """straight stair between x0 and x1, from (ya, za) to (yb, zb); collision is a ramp"""
    n = round(abs(zb-za)/.2); dy, dz = (yb-ya)/n, (zb-za)/n; lo = min(za, zb)
    for i in range(n): z = za+dz*(i+(1 if dz > 0 else 0)); box(s, ((x0+x1)/2, ya+dy*(i+.5), z-.03), (x1-x0, abs(dy)+.03, .06), FLOOR, STEEL)
    p, q = V((0, ya, za)), V((0, yb, zb)); d = UP*.32
    for x in (x0, x1):
        t = V((.04, 0, 0)); o = V((x, 0, 0)); P, Q = o+p, o+q
        for sg in (1, -1): f = [P+t*sg-d*.7, Q+t*sg-d*.7, Q+t*sg+d*.35, P+t*sg+d*.35]; s.face(f if (sg > 0) == (yb > ya) else f[::-1], PAINT, YEL)
        f = [P-t+d*.35, P+t+d*.35, Q+t+d*.35, Q-t+d*.35]; s.face(f if yb > ya else f[::-1], PAINT, YEL)
        for e, w in ((P, 1), (Q, -1)): f = [e-t-d*.7, e+t-d*.7, e+t+d*.35, e-t+d*.35]; s.face(f if (w > 0) == (yb > ya) else f[::-1], PAINT, YEL)
        f = [P-t-d*.7, P+t-d*.7, Q+t-d*.7, Q-t-d*.7]; s.face(f[::-1] if yb > ya else f, PAINT, YEL)
        for h in (1.0, .55): cyl(s, P+UP*h, Q+UP*h, .035, None, 5, PAINT, YEL, False)
        for i in range(0, n+1, 6): e = P.lerp(Q, i/n); cyl(s, e, e+UP, .03, None, 5, PAINT, YEL, False)
        u = UP*1.2; col.face([P, Q, Q+u, P+u]); col.face([P+u, Q+u, Q, P])
    r = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]; r = r if yb > ya else r[::-1]; col.face(r); col.face([V(e)-UP*.1 for e in r[::-1]])
def pipe(s, pts, r, c=GUN, mat=HULL, n=12, flange=9., fc=None):
    """pipe through the points with elbows and bolted flanges"""
    P = [V(p) for p in pts]; path = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]):
        u, w = (a-b).normalized(), (d-b).normalized(); k = min(r*1.7, (a-b).length*.45, (d-b).length*.45); p, q = b+u*k, b+w*k; path += [((1-t)**2)*p+2*t*(1-t)*b+t*t*q for t in (0, .33, .67, 1)]
    path.append(P[-1]); fr = None; rings = []
    for i, p in enumerate(path):
        d = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); u = (fr-d*fr.dot(d)).normalized() if fr else d.orthogonal().normalized(); fr = u; w = d.cross(u); rings += [p+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r for j in range(n)]
    s.shared(rings, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(path)-1) for j in range(n)], mat, c)
    for a, b in zip(P, P[1:]):
        L = (b-a).length; d = (b-a)/L; m = int((L-4*r)//flange) if L > 5*r else -1
        for i in range(m+1): e = a+d*(L/2+(i-m/2)*flange); cyl(s, e-d*.09, e+d*.09, r*1.22, None, n, MECH, fc or c)
def label(s, t, size, o, right, c=WHT, mat=PAINT): text(s, t, size, o, right, (0, 0, 1), mat, c, 2)
def handwheel(s, o, n, r, c=RED): 
    o, n = V(o), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); P = [o+n*.18+(u*math.cos(math.pi*i/6)+w*math.sin(math.pi*i/6))*r for i in range(12)]; cyl(s, o, o+n*.2, .03, None, 6, MECH, STEEL)
    for i in range(12): cyl(s, P[i], P[(i+1) % 12], .022, None, 5, PAINT, (.6, .05, .03), False)
    for i in (0, 4, 8): cyl(s, o+n*.18, P[i], .016, None, 4, PAINT, (.6, .05, .03), False)

# ------------------------------------------------------------------ SHELL
for i in range(17):                                                                     # deck plates, darker under the machines
    for j in range(20): x, y = -X+4*i, YA+4*j; w = abs(x+2) > 14 and abs(x+2) < 27; quad(sh, x, y, x+4, y+4, F, FLOOR, shade(WARM, (.62 if w else .92)*R.uniform(.94, 1.04)))
col.face([(-X, YA, F), (X, YA, F), (X, YB, F), (-X, YB, F)])
def wallrun(o, t, n, L, m, holes=()):
    """one wall from o along t, inward normal n, in m bays between tapering buttresses"""
    o, t, n = V(o), V(t), V(n); w = L/m; rot = lambda u, d, z: o+t*u+n*d+UP*(z-F)
    def q(u0, u1, d0, z0, d1, z1, mat, c): p = [rot(u0, d0, z0), rot(u1, d0, z0), rot(u1, d1, z1), rot(u0, d1, z1)]; sh.face(p if t.cross(UP).dot(n) > 0 else p[::-1], mat, c)
    LV = [(F, .5, MECH, DARK), (F+1.6, .5, PAINT, YEL), (F+1.9, .1, HULL, shade(TEAL, 1.3)), (F+12, .1, HULL, shade(CREAM, .8)), (-16., .1, PAINT, ORANGE), (-15.5, .1, MECH, STEEL), (-10., .1, HULL, shade(CREAM, .92)), (-1.2, .1, HULL, CREAM), (4.2, .1, PAINT, ORANGE), (4.6, .1, HULL, shade(CREAM, .85)), (14., .1, MECH, GREY), (20., .1, HULL, STEEL), (26., .1, HULL, shade(STEEL, .7)), (C, .1, HULL, GREY)]
    for i in range(m):
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            u0, u1 = i*w, (i+1)*w; cut = [h for h in holes if u0 < h[0] < u1] if z0 < 0 <= z1 or 0 < z0 < 2.6 or z0 <= 0 < z1 else []
            tint = R.uniform(.93, 1.05)
            if cut and z0 < 2.6 and z1 > 0:
                h = cut[0]; q(u0, h[0]-h[1], .1, z0, .1, z1, mat, shade(c, tint)); q(h[0]+h[1], u1, .1, z0, .1, z1, mat, shade(c, tint)); q(h[0]-h[1], h[0]+h[1], .1, z0, .1, 0, mat, shade(c, tint)); q(h[0]-h[1], h[0]+h[1], .1, 2.6, .1, z1, mat, shade(c, tint))
            else: q(u0, u1, d0, z0, d0, z1, mat, shade(c, tint))
            if d0 > d1: p = [rot(u0, d0, z1), rot(u1, d0, z1), rot(u1, d1, z1), rot(u0, d1, z1)]; sh.face(p if t.cross(UP).dot(n) > 0 else p[::-1], mat, c)
        for z in (-27.5, -24, -7, 8, 11):                                                # raised access panels
            if R.random() < .6 and not any(abs((i+.5)*w-h[0]) < w for h in holes if z == -7 and False): p = rot((i+R.uniform(.35, .65))*w, .1, z); d = V([abs(a) for a in t*R.uniform(1.6, 3.4)+n*.16])+UP*R.uniform(1.2, 2.4); box(sh, p, d, HULL, shade(CREAM, R.uniform(.6, .9)), .05)
    for i in range(m+1):
        if i in (0, m): continue
        b = rot(i*w, 0, F); a = V([abs(e) for e in t]); k = V([abs(e) for e in n])
        for z0, z1, dp, wd in ((F, -14, 1.7, 1.5), (-14, 12, 1.2, 1.2), (12, C, 1.8, 1.4)):
            c = b+UP*((z0+z1)/2-F)+n*dp/2; box(sh, c, a*wd+k*dp+UP*(z1-z0), HULL, GREY, .1)
            if z0 == F: col_ = b+UP*8+n*dp/2; box(col, col_, a*wd+k*dp+UP*16)
        box(sh, b+UP*2+n*1.73, a*1.0+k*.06+UP*3.2, PAINT, YEL); box(sh, b+UP*2+n*1.77, a*.24+k*.03+UP*3.0, PAINT, BLK)
        for z in (-19, -5, 17): box(sh, b+UP*(z-F)+n*(1.74 if z < -14 or z > 12 else 1.24), a*.22+k*.08+UP*5, BAY)
wallrun((-X, YA, F), (0, 1, 0), (1, 0, 0), 80, 8); wallrun((X, YA, F), (0, 1, 0), (-1, 0, 0), 80, 8); wallrun((-X, YA, F), (1, 0, 0), (0, 1, 0), 68, 6); wallrun((-X, YB, F), (1, 0, 0), (0, -1, 0), 68, 6, [(X-WX, .96), (X+WX, .96)])
for sx in (-1, 1): col.face([(sx*X, YA, F), (sx*X, YB, F), (sx*X, YB, 6), (sx*X, YA, 6)][::sx])
col.face([(-X, YA, F), (X, YA, F), (X, YA, 6), (-X, YA, 6)][::-1])
for a, b, z0, z1 in ((-X, -WX-.96, F, 6), (-WX+.96, WX-.96, F, 6), (WX+.96, X, F, 6), (-WX-.96, -WX+.96, F, 0), (WX-.96, WX+.96, F, 0), (-WX-.96, -WX+.96, 2.6, 6), (WX-.96, WX+.96, 2.6, 6)): col.face([(a, YB, z0), (b, YB, z0), (b, YB, z1), (a, YB, z1)])
for sx in (-1, 1):                                                                       # the two ways in
    x = sx*WX; quad(sh, x-.96, YB-.12, x+.96, YB+.02, G, FLOOR, STEEL); col.face([(x-.96, YB-.2, G), (x+.96, YB-.2, G), (x+.96, YB+.05, G), (x-.96, YB+.05, G)])
    for a, b, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(sh, (x+(a+b)/2, YB-.16, (z0+z1)/2), (b-a, .32, z1-z0), PAINT, OCH)
    box(sh, (x, YB-.16, 3.3), (3.2, .2, .6), PAINT, NAVY); label(sh, 'WAY OUT  LIFTS AND STAIRS', .2, (x, YB-.27, 3.3), (1, 0, 0), WHT); box(sh, (x, YB-.3, 3.72), (1.4, .12, .12), GREEN)
# ceiling: slab, trusses, lamps, ducts
for i in range(8):
    for j in range(8): a, b = -X+8.5*i, YA+10*j; sh.face([(a, b, C), (a, b+10, C), (a+8.5, b+10, C), (a+8.5, b, C)], HULL if (i+j) % 3 else MECH, shade(STEEL, R.uniform(.5, .7)))
for j in range(1, 8):
    y = YA+10*j
    for z in (C-.4, C-3.2): box(sh, (0, y, z), (2*X, .8, .35), HULL, GREY)
    for i in range(16): a, b = -X+4.25*i, -X+4.25*(i+1); cyl(sh, (a, y, C-3.1 if i % 2 else C-.5), (b, y, C-.5 if i % 2 else C-3.1), .14, None, 6, HULL, GREY, False)
for j in range(8):
    for x in (-25, -16, 16, 25): y = YA+5+10*j; box(sh, (x, y, C-3.4), (1.5, 6, .5), HULL, DARK, .1); box(sh, (x, y, C-3.7), (1.1, 5.5, .12), BAY)
for x, r, c in ((-29, 1.2, LAG), (29, 1.2, LAG), (-20.5, .5, COPPER), (20.5, .5, TEAL)): cyl(sh, (x, YA, C-5), (x, YB, C-5), r, None, 16, HULL, c, False); [cyl(sh, (x, y-.15, C-5), (x, y+.15, C-5), r*1.12, None, 16, MECH, STEEL) for y in range(-380, -305, 8)]
for i, n in enumerate('ABCDEFGH'):                                                       # bay letters big enough to read across the hall
    for sx in (-1, 1): label(sh, n+str(1 if sx > 0 else 2), 2.6, (sx*(X-.13), YA+5+10*i, 12.2), (0, -sx, 0), NAVY)

# ------------------------------------------------------------------ REACTOR
O = (0, YC, 0)
lathe(re, O, [(16, F), (16, F+.5), (15.6, F+.6)], 48, HULL, YEL, False, True); lathe(re, O, [(15.6, F+.6), (13.6, F+.6)], 48, FLOOR, STEEL, False, True); lathe(re, O, [(13.6, F+.6), (13.6, F+2.6), (13.2, F+3), (11.6, F+3.2)], 32, HULL, TEAL, False, True); lathe(re, O, [(11.6, F+3.2), (10.8, F+6), (9.4, F+8), (8.6, F+8.4), (5.6, F+8.4)], 32, HULL, CREAM, False)
lathe(re, O, [(5.6, 25), (9, 25), (9.6, 25.5), (12.6, 28.6), (13.2, 30.4), (13.2, C)], 32, HULL, CREAM, False)
for r, z, c in ((13.9, F+1.5, YEL), (12.95, 29.7, YEL)): ring(re, O, r-.5, r, z-.12, z+.12, 32, PAINT, c, .04)
lathe(re, O, [(5.2, -23.4), (5.2, 25)], 32, FIELD, OFF); lathe(re, O, [(5.1, 25), (5.1, -23.4)], 32, FIELD, OFF)       # the field that holds the core
core = proto('CoreGlow'); core.fine = (0, 0); P = [(.4, -23.6)]
for i in range(49): z = -23.4+48.4*i/48; P.append((1.55+.5*math.sin(i*.9)+.35*math.sin(i*2.3+1)+1.3*math.exp(-((z-.8)/7)**2), z))
lathe(core, (0, 0, 0), P+[(.4, 25)], 24, PLASMA, OFF)
for k in range(3):                                                                       # bright threads winding up the core
    pts = [V((r*math.cos(a), r*math.sin(a), z)) for i in range(61) for z in [-23+47.5*i/60] for a in [2.094*k+i*.31] for r in [3.35+.5*math.sin(i*.7+k)+.9*math.exp(-((z-.8)/7)**2)]]
    for a, b in zip(pts, pts[1:]): cyl(core, a, b, .09, None, 5, THREAD, OFF, False)
ITEMS.append(('Spin_Y_6_Core', core, M.Translation(O)))
for i in range(9):                                                                       # magnet rings
    z = -20+5.1*i; big = i % 4 == 0; c = CREAM if big else GREY; r1 = 10.3 if big else 9.7; h = .95 if big else .7
    ring(re, O, 6.6, r1, z-h, z+h, 32, HULL, c, .2); ring(re, O, 6.3, 6.62, z-.25, z+.25, 32, PLASMA, OFF, .02)
    for k in range(16):
        a = 2*math.pi*(k+.5)/16; d, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); obox(re, V(O)+UP*(z-h-.12)+d*8.3, d, t, UP, 1.55, .55, 2*h+.24, MECH if k % 2 else PAINT, COPPER, .1, True)
        if k % 4 == 1: obox(re, V(O)+UP*(z-.15)+d*(r1+.02), t, UP, d, .5, .2, .08, RED if big else GREEN, OFF)
blade = proto('FieldRing'); ring(blade, (0, 0, 0), 5.55, 6.05, -.35, .35, 32, HULL, ORANGE, .08)
for k in range(12): a = math.pi*k/6; obox(blade, V((5.8*math.cos(a), 5.8*math.sin(a), -.6)), V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)), UP, .2, .45, 1.2, PAINT, BLK if k % 3 else YEL, .05, True)
for i, sp in enumerate((9, -13, 9, -13)): ITEMS.append((f'Spin_Y_{sp}_FieldRing{i+1}', blade, M.Translation((0, YC, -12.35+10.2*i))))
for k in range(8):                                                                       # frame that carries the rings
    a = 2*math.pi*k/8+math.pi/8; d, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); b = V(O)+d*11.3
    obox(re, b+UP*(F+3.2), d, t, UP, .55, .8, 29.5-F-3.2, HULL, TEAL, 0); obox(re, b+UP*(F+3.2)+d*.56, t, UP, d, .28, 0.01, .02, PAINT, YEL)
    for i in range(9): z = -20+5.1*i; obox(re, b-d*1.2+UP*(z-.3), d, t, UP, .9, .5, .6, MECH, GUN, 0, True)
    for z in range(-24, 28, 4): obox(re, b+UP*z+d*.56, t, UP, d, .5, .09, .05, PAINT, YEL if z % 8 else BLK)
    obox(re, b+d*.58+UP*(-10), t, UP, d, .1, 6, .06, STRIP, OFF); obox(re, b+d*.58+UP*(12), t, UP, d, .1, 6, .06, STRIP, OFF)
for k in range(4):                                                                       # power out to the engines, up under the roof
    x = (-7.5, -2.5, 2.5, 7.5)[k]; pipe(re, [(x*1.1, YC-9, 27.2), (x*1.1, YA+12, 27.2-abs(x)*.4), (x*2.4, YA+6, 20), (x*2.4, YA, 20)], .95, COPPER if k % 3 else ORANGE, HULL, 14, 6, STEEL)
label(re, 'REACTOR ONE', 1.0, (0, YC-13.63, F+1.55), (1, 0, 0), WHT)
for k in range(24):                                                                      # name round the base, one plate per side
    a = 2*math.pi*(k+.5)/24; d, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); k % 3 == 0 and display(re, ('core', 'loop', 'rods', 'reactor', 'alarms', 'power', 'core', 'loop')[k//3], V(O)+d*13.75+UP*(F+1.75), t, UP, 1.7 if k//3 in (0, 1, 4, 6, 7) else .85, .85, 6, .05)
    k % 3 == 1 and handwheel(re, V(O)+d*13.55+UP*(F+1.5), d, .42)
SOCK += [('Light_Core_1', (0, YC, 12)), ('Light_Core_2', (0, YC, -10))]

# ------------------------------------------------------------------ GALLERY ON DECK 23
def slab(x0, y0, x1, y1, z=G, c=STEEL): solid(gal, (x0, y0, z-.3), (x1, y1, z), HULL, GREY); quad(gal, x0+.02, y0+.02, x1-.02, y1-.02, z+.006, FLOOR, c)
A2, B2, XG = YA+8, YB-4, X-4
slab(-X, B2, X, YB); slab(-X, YA, X, A2); [slab(min(sx*XG, sx*X), A2, max(sx*XG, sx*X), B2) for sx in (-1, 1)]
RI, RO, N = 13.2, 17., 32; pt = lambda r, i, z: V((r*math.cos(2*math.pi*(i+.5)/N), YC+r*math.sin(2*math.pi*(i+.5)/N), z))
for i in range(N):                                                                       # walkway round the core
    a, b, c_, d = pt(RI, i, G), pt(RO, i, G), pt(RO, i+1, G), pt(RI, i+1, G); dn = -UP*.3
    for t, m, c in ((gal, FLOOR, STEEL), (col, HULL, OFF)): t.face([a, b, c_, d], m, c); t.face([d+dn, c_+dn, b+dn, a+dn], HULL, GREY)
    gal.face([b+dn, c_+dn, c_, b], PAINT, YEL if i % 2 else BLK); gal.face([d+dn, a+dn, a, d], PAINT, YEL)
    rail(gal, d, a); mid = (i+1) % 8
    if mid not in (0,): rail(gal, b, c_)
BW = 1.6
half = RO*math.cos(math.pi/N)
for sx in (-1, 1): slab(min(sx*(half-.1), sx*XG), YC-BW, max(sx*(half-.1), sx*XG), YC+BW); [rail(gal, (sx*half, YC+sy*BW, G), (sx*XG, YC+sy*BW, G)) for sy in (-1, 1)]
for y0, y1 in ((YC+half-.1, B2), (A2, YC-half+.1)): slab(-BW, y0, BW, y1); [rail(gal, (sx*BW, y0, G), (sx*BW, y1, G)) for sx in (-1, 1)]
SY, SX0, SX1 = -321., 27.5, 29.7                                                          # stairs down: top landing starts here
for y, a, b in ((B2, -XG, -BW), (B2, BW, XG), (A2, -XG, -BW), (A2, BW, XG)): rail(gal, (a, y, G), (b, y, G))
for sx in (-1, 1):
    for a, b in ((A2, YC-BW), (YC+BW, SY-2), (SY, B2)): rail(gal, (sx*XG, a, G), (sx*XG, b, G))
    lo, hi = min(sx*SX0, sx*SX1), max(sx*SX0, sx*SX1); y, z = SY, G
    for i in range(4):
        w0, w1 = (min(sx*(SX0), sx*XG), max(sx*SX0, sx*XG)) if i == 0 else (lo, hi); solid(gal, (w0, y-2, z-.2), (w1, y, z), HULL, GREY); quad(gal, w0, y-2, w1, y, z+.006, FLOOR, STEEL); inner = sx*SX0
        rail(gal, (inner, y-2, z), (inner, y, z)); i and rail(gal, (sx*SX1, y-2, z), (sx*SX1, y, z)); i == 0 and rail(gal, (w0, y, z), (w1, y, z))
        for x in (sx*(SX0+.15), sx*(SX1-.15)): solid(gal, (x-.12, y-1.12, F), (x+.12, y-.88, z-.2), HULL, TEAL)
        label(gal, f'DECK {round((92-z)/4)}', .42, (sx*(SX1 if i else XG)-sx*.09, y-1, z+.35) if False else (sx*(X-.13), y-1, z+2.0), (0, -sx, 0), NAVY)
        flight(gal, lo, hi, y-2, y-14, z, z-8); y -= 14; z -= 8
for y in range(-380, -304, 8):                                                           # brackets under the side galleries
    for sx in (-1, 1): p = [(sx*X, y, G-.3), (sx*(XG+.2), y, G-.3), (sx*X, y, G-3.4)]; [gal.face([V(q)+V((0, k*.12, 0)) for q in (p if (k*sx) < 0 else p[::-1])], PAINT, TEAL) for k in (-1, 1)]; cyl(gal, (sx*(XG+.2), y, G-.4), (sx*X, y, G-3.5), .16, None, 6, PAINT, TEAL)
for k in range(8): a = 2*math.pi*k/8+math.pi/8; d = V((math.cos(a), math.sin(a), 0)); cyl(gal, V(O)+d*11.8+UP*(G-4.5), V(O)+d*16.3+UP*(G-.3), .2, None, 8, PAINT, TEAL); cyl(gal, V(O)+d*11.6+UP*(G-.45), V(O)+d*16.8+UP*(G-.45), .14, None, 6, PAINT, TEAL)
for x in (-8, 8): [cyl(gal, (x, y, F), (x, y, G-.3), .32, None, 12, HULL, TEAL, False) for y in (A2-.6,)]; cyl(col, (x, A2-.6, F), (x, A2-.6, G), .32, None, 8)
# watch cabin over the aft gallery
c0, c1, cy = -8., 8., YA+4.4
solid(gal, (c0, YA+.1, G+3.0), (c1, cy+.5, G+3.25), HULL, TEAL, .08); quad(gal, c0, YA+.1, c1, cy, G+.012, CLOTH, shade(NAVY, 1.8))
for x in (c0, c1): solid(gal, (x-.08, YA+.1, G), (x+.08, cy, G+3), HULL, CREAM); label(gal, 'WATCH', .4, (x+(.09 if x > 0 else -.09), YA+2.4, G+2.2), (0, 1 if x > 0 else -1, 0), NAVY)
for a, b in ((c0, 4.8), (6.2, c1)):
    solid(gal, (a, cy-.12, G), (b, cy, G+1), HULL, CREAM); box(gal, ((a+b)/2, cy-.06, G+2.9), (b-a, .14, .2), PAINT, ORANGE); box(gal, ((a+b)/2, cy-.06, G+1.03), (b-a, .18, .06), PAINT, ORANGE)
    for sg in (1, -1): q = [(b, cy-.06+sg*.01, G+1), (a, cy-.06+sg*.01, G+1), (a, cy-.06+sg*.01, G+2.8), (b, cy-.06+sg*.01, G+2.8)]; gal.face(q if sg > 0 else q[::-1], GLASS)
    col.face([(b, cy, G+1), (a, cy, G+1), (a, cy, G+3), (b, cy, G+3)]); col.face([(b, cy-.12, G+1), (a, cy-.12, G+1), (a, cy-.12, G+3), (b, cy-.12, G+3)][::-1])
    k = max(1, round((b-a)/2.2)); [box(gal, (a+(b-a)*i/k, cy-.06, G+1.95), (.09, .16, 1.9), PAINT, ORANGE) for i in range(k+1)]
box(gal, (5.5, cy-.06, G+2.72), (1.4, .14, .56), PAINT, ORANGE); label(gal, 'WATCH CABIN', .17, (5.5, cy+.02, G+2.72), (-1, 0, 0), WHT)
solid(gal, (-7.6, cy-1.05, G), (4.2, cy-.2, G+.78), HULL, DARK, .04); box(gal, (-1.7, cy-.66, G+.8), (11.9, 1.0, .05), PAINT, (.38, .20, .09))
for i, n in enumerate(('core', 'loop', 'alarms', 'ladder', 'rods', 'power')): x = -6.7+i*1.85; w = 1.25 if i < 3 else .66; display(gal, n if n != 'ladder' else 'life', (x, cy-.45, G+1.18), (1, 0, 0), (0, .25, .97), w, .62, 8, .04); keys(gal, (x, cy-.9, G+.835), (1, 0, 0), (0, 1, 0), .9, .26, 12, 4, .25)
for x in (-6, -2.2, 1.7): cyl(gal, (x, cy-1.7, G+.02), (x, cy-1.7, G+.46), .04, None, 8, PAINT, STEEL); cyl(gal, (x, cy-1.7, G), (x, cy-1.7, G+.05), .3, None, 10, PAINT, BLK); box(gal, (x, cy-1.7, G+.5), (.5, .5, .1), CLOTH, ORANGE, .04); box(gal, (x, cy-1.96, G+.88), (.46, .08, .6), CLOTH, ORANGE, .03)
solid(gal, (-7.7, YA+.2, G), (-4.6, YA+.8, G+.9), HULL, CREAM, .03); [cabin.mug(gal, -7.3+.22*i, YA+.5, G+.9, c) for i, c in enumerate((ORANGE, TEAL, WHT, YEL, NAVY))]; cyl(gal, (-5.3, YA+.5, G+.9), (-5.3, YA+.5, G+1.16), .11, .08, 12, PAINT, (.6, .05, .03)); label(gal, 'KETTLE: 4 GIGAWATTS', .13, (-6.1, YA+.13, G+1.75), (-1, 0, 0), NAVY)
cabin.cat(gal, 3.4, cy-.65, G+.83); SOCK += [('Light_Room_Watch', (0, YA+2.2, G+2.6))]
box(gal, (0, YA+2.2, G+2.96), (9, .3, .06), BAY)

# ------------------------------------------------------------------ TURBINES
def turbine(cx, cy_, no, open_=False):
    """one machine, 23 m long along the ship: three casings, generator and exciter"""
    m = M.Translation((cx, cy_, F)); s = tu; s.mat(m); sx = 1 if cx > 0 else -1; ax = 4.6
    solid(s, (-4.2, -11.6, 0), (4.2, 11.6, .5), HULL, DARK, .08); solid(s, (-3.4, -11.2, .5), (3.4, 11.2, 1.7), HULL, TEAL, .1)
    for x in (-4.21, 4.21):
        for i in range(12): a, b = -11.4+i*1.9, -11.4+i*1.9+.95; f = [(x, a, .06), (x, b, .06), (x, b, .44), (x, a, .44)]; s.face(f if x > 0 else f[::-1], PAINT, YEL)
    cas = [(-10.6, 1.5, -9.6, 2.0), (-9.6, 2.0, -6.8, 2.0), (-6.2, 2.4, -3.6, 2.9), (-3.0, 2.9, 1.8, 3.7)]; low = [(-10.6, 1.5, -9.6, 2.0, CREAM), (-9.6, 2.0, -6.8, 2.0, CREAM), (-6.2, 2.3, -3.4, 2.9, CREAM), (-2.8, 2.9, -.8, 3.6, CREAM), (-.8, 3.6, 1.6, 3.6, CREAM), (1.6, 3.6, 2.2, 2.6, CREAM)]
    if open_:
        for a, r0, b, r1, c in low: halfshell(s, a, r0, b, r1, ax, c, False)
        for i in range(15):                                                              # bladed wheels, bare
            y = -10+i*.8; r = lerp(1.25, 3.2, max(0, (i-1)/13)); cyl(s, (0, y-.12, ax), (0, y+.12, ax), r*.62, None, 20, MECH, STEEL)
            for k in range(20): a = 2*math.pi*k/20+i*.1; d = V((math.cos(a), 0, math.sin(a))); t = V((-math.sin(a)*.8, .6, math.cos(a)*.8)); p, q = V((0, y, ax))+d*r*.6, V((0, y, ax))+d*r; w = t*.13*r/2; f = [p-w, q-w*1.2, q+w*1.2, p+w]; s.face(f, PAINT, LAG); s.face(f[::-1], PAINT, LAG)
    else:
        for a, r0, b, r1, c in low: cyl(s, (0, a, ax), (0, b, ax), r0, r1, 24, HULL, c)
        for a, b, r in ((-6.8, -6.2, 1.5), (-3.4, -2.8, 1.9)): cyl(s, (0, a, ax), (0, b, ax), r, None, 16, MECH, DARK, False)
        for y, r in ((-9.6, 2.12), (-6.9, 2.12), (-6.1, 2.42), (-3.5, 3.0), (-.8, 3.75), (1.55, 3.75)): cyl(s, (0, y-.12, ax), (0, y+.12, ax), r, None, 24, MECH, GUN)
        for a, b, r in ((-9.6, -6.9, 2.0), (-6.1, -3.5, 2.65), (-.8, 1.6, 3.6)):
            for x in (-1, 1): box(s, (x*(r+.12), (a+b)/2, ax), (.4, b-a, .28), MECH, GUN); [cyl(s, (x*(r+.2), a+.25+i*.45, ax-.2), (x*(r+.2), a+.25+i*.45, ax+.24), .07, None, 6, MECH, STEEL) for i in range(int((b-a)/.45))]
    for y, w in ((-10.2, 1.4), (-6.5, 1.7), (-3.1, 2.1), (2.6, 2.0), (9.6, 1.6)): solid(s, (-w, y-.3, 1.7), (w, y+.3, ax-.5), HULL, TEAL, .05, False)
    solid(s, (-3.0, -2.6, 1.7), (3.0, 1.4, 3.2), HULL, shade(CREAM, .85), .15, False)
    cyl(s, (0, -11.4, ax), (0, 11, ax), .38, None, 14, MECH, STEEL)
    # generator
    P = [(-2.7, 1.7), (2.7, 1.7), (3.1, 2.4), (3.1, 5.6), (2.0, 7.2), (-2.0, 7.2), (-3.1, 5.6), (-3.1, 2.4)]; y0, y1 = 3.4, 9.2
    for a, b in zip(P, P[1:]+P[:1]): s.face([(a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), (a[0], y0, a[1])], HULL, (TEAL if a[1] < 5 or b[1] < 5 else shade(TEAL, 1.25)))
    s.face([(x, y0, z) for x, z in P], HULL, shade(TEAL, .8)); s.face([(x, y1, z) for x, z in P][::-1], HULL, shade(TEAL, .8))
    for i in range(8):
        y = y0+.5+i*.69
        for x in (-1, 1): box(s, (x*3.13, y, 4), (.14, .16, 3.0), PAINT, shade(TEAL, .6))
    for x in (-1, 1): box(s, (x*3.16, 6.3, 5.0), (.1, 5.2, .22), PAINT, YEL)
    cyl(s, (0, 9.2, ax), (0, 9.9, ax), 1.5, 1.3, 20, HULL, CREAM); cyl(s, (0, 9.9, ax), (0, 11.2, ax), 1.0, None, 20, HULL, ORANGE)
    cyl(s, (0, 9.15, ax), (0, 9.4, ax), 2.45, None, 28, HULL, shade(TEAL, .7)); [cyl(s, (2.2*math.cos(math.pi*k/10), 9.38, ax+2.2*math.sin(math.pi*k/10)), (2.2*math.cos(math.pi*k/10), 9.5, ax+2.2*math.sin(math.pi*k/10)), .1, None, 6, MECH, STEEL) for k in range(20)]
    cyl(s, (0, 11.2, ax), (0, 11.32, ax), .8, None, 20, MECH, STEEL); solid(s, (-.75, 10.2, 1.7), (.75, 10.9, ax-.85), HULL, shade(TEAL, .8), .05, False)
    for x in (-1, 1):
        for i in range(6): box(s, (x*2.2, 9.22, 2.3+.22*i), (1.1, .1, .1), PAINT, DARK)
        box(s, (x*2.2, 9.24, 6.1), (.9, .08, .5), PAINT, YEL); box(s, (x*2.2, 9.29, 6.1), (.7, .04, .3), PAINT, BLK)
    display(s, 'power', (0, 9.46 if False else 11.33, ax), (-1, 0, 0), UP, .7, .5, 0, .03)
    for x in (-1.2, 0, 1.2): cyl(s, (x, 7.6, 7.1), (x, 7.6, 8.2), .22, .16, 10, PAINT, COPPER); [cyl(s, (x, 7.6, 7.3+.2*i), (x, 7.6, 7.38+.2*i), .34, None, 10, PAINT, (.45, .16, .06)) for i in range(4)]
    s.mat(M()); wx = lambda x, y, z: V((cx+x, cy_+y, F+z))
    label(s, str(no), 2.0, wx(-sx*3.22, 6.3, 3.6), (0, -sx, 0), WHT); label(s, str(no), 2.0, wx(sx*3.22, 6.3, 3.6), (0, sx, 0), WHT)
    # steam in from the core, spent steam to the outer wall, cables up
    if not open_: pipe(re, [(sx*11.3 if False else sx*10, YC+(5 if cy_ > YC else -5), -13), (sx*21, YC+(5 if cy_ > YC else -5), -13), (sx*21, cy_-8 if cy_ > YC else cy_-4.8 if False else cy_-8, -13), (sx*21, cy_-8, F+ax+1.8)], .75, LAG, HULL, 14, 5, ORANGE)
    else: pipe(re, [(sx*10, YC-5, -13), (sx*21, YC-5, -13), (sx*21, YC-9, -13)], .75, LAG, HULL, 14, 5, ORANGE); cyl(re, (sx*21, YC-9, -13), (sx*21, YC-9.25, -13), 1.0, None, 14, MECH, (.6, .05, .03)); label(re, 'SHUT', .5, (sx*21, YC-9.27, -13), (1, 0, 0), WHT)
    pipe(tu, [wx(sx*2.6, -.6, 2.4), wx(sx*5.6, -.6, 2.4), wx(sx*5.6, -.6, .9), wx(sx*12.6, -.6, .9)], .55, TEAL, HULL, 12, 3, YEL)
    solid(tu, wx(sx*5.0, -1.4, 0), wx(sx*6.2, .2, .35), HULL, DARK, .03, False); col.face([wx(4.8, -1.3, 1.5), wx(4.8, .1, 1.5), wx(-4.8, .1, 1.5), wx(-4.8, -1.3, 1.5)])
    box(col, wx(sx*8.4, -.6, .75), (8.4, 1.3, 1.5)); box(col, wx(0, 0, 4), (6.4, 22.4, 5))
    sd = -sx; o = wx(sd*4.7, 3.0, 0); solid(tu, o-V((.35, 1.1, 0)), o+V((.35, 1.1, 1.9)), HULL, CREAM, .05); display(tu, 'turbine', o+V((sd*.36, 0, 1.35)), (0, sd, 0), UP, 1.7, .8, 0, .04); keys(tu, o+V((sd*.36, 0, .72)), (0, sd, 0), UP, 1.4, .24, 14, 3, .3)
    label(tu, 'IN BITS. DO NOT START.' if open_ else f'TURBINE {no}   600 MW', .16, o+V((sd*.36, 0, 1.83)), (0, sd, 0), (.6, .05, .03) if open_ else NAVY)
def halfshell(s, a, r0, b, r1, z, c, up, x=0.):
    """half a casing, seen from inside and outside"""
    n = 12; an = [math.pi*i/n+(0 if up else math.pi) for i in range(n+1)]; p = lambda r, y, t: V((x+r*math.cos(t), y, z+r*math.sin(t)))
    for t, u in zip(an, an[1:]): f = [p(r0, a, t), p(r1, b, t), p(r1, b, u), p(r0, a, u)]; s.face(f, HULL, c); g = [p(r0*.92, a, t), p(r1*.92, b, t), p(r1*.92, b, u), p(r0*.92, a, u)]; s.face(g[::-1], PAINT, COPPER); [s.face(h_ if k else h_[::-1], MECH, GUN) for k, (r, y) in enumerate(((r1, b), (r0, a))) for h_ in [[p(r*.92, y, t), p(r, y, t), p(r, y, u), p(r*.92, y, u)]]]
    for t in (an[0], an[-1]): f = [p(r0*.92, a, t), p(r0*1.08, a, t), p(r1*1.08, b, t), p(r1*.92, b, t)]; f = f if ((f[1]-f[0]).cross(f[2]-f[0]).z > 0) != up else f[::-1]; s.face(f, MECH, GUN)
TX, TY = 21., 20.
turbine(TX, YC+TY, 1); turbine(-TX, YC+TY, 2); turbine(TX, YC-TY, 3); turbine(-TX, YC-TY, 4, True)
rotor = proto('Rotor'); cyl(rotor, (0, -.35, 0), (0, .35, 0), 1.0, None, 20, PAINT, ORANGE); [obox(rotor, V((math.cos(a)*.98, -.3, math.sin(a)*.98)), V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a))), V((0, 1, 0)), .12, .08, .6, PAINT, WHT if k % 2 else BLK, 0, True) for k in range(8) for a in [math.pi*k/4]]
for i, (x, y) in enumerate(((TX, YC+TY), (-TX, YC+TY), (TX, YC-TY))): ITEMS.append((f'Spin_Z_{95+i*4}_Coupling{i+1}', rotor, M.Translation((x, y+2.95, F+4.6))))

# ------------------------------------------------------------------ CRANE, holding half a casing over the open machine
CYL, CY = 23.5, YC-TY-3.0
for sx in (-1, 1):
    box(sh, (sx*31.6, YC, CYL), (.7, 80, 1.3), HULL, ORANGE); box(sh, (sx*31.6, YC, CYL+.72), (.16, 80, .14), MECH, STEEL)
    for i in range(1, 8): box(sh, (sx*32.6, YA+10*i, CYL-.6), (2.6, .8, 1.6), HULL, GREY, .1)
    box(sh, (sx*31.6, CY, CYL+1.35), (1.3, 5.4, 1.2), HULL, YEL, .1)
for dy in (-1.6, 1.6): box(sh, (0, CY+dy, CYL+2.2), (64.4, .9, 2.2), HULL, YEL, .06); [box(sh, (x, CY+dy+(.46 if dy > 0 else -.46), CYL+2.2), (.9, .03, 1.7), PAINT, BLK) for x in range(-28, 32, 4)]
label(sh, 'LIFTS 200 TONNES. ASK FIRST.', 1.3, (6, CY+2.09, CYL+2.2), (-1, 0, 0), BLK)
box(sh, (-TX, CY, CYL+3.8), (4.4, 4.6, 1.0), HULL, DARK, .1); cyl(sh, (-TX-1.4, CY, CYL+4.9), (-TX+1.4, CY, CYL+4.9), .8, None, 18, MECH, STEEL); hz = -14.
for dx, dy in ((-.5, -.4), (.5, -.4), (-.5, .4), (.5, .4)): cyl(sh, (-TX+dx, CY+dy, CYL+3.4), (-TX+dx, CY+dy, hz+1.6), .05, None, 5, PAINT, BLK, False)
box(sh, (-TX, CY, hz+1.2), (1.7, 1.3, 1.3), HULL, YEL, .15); label(sh, '200 T', .4, (-TX, CY-.66, hz+1.2), (1, 0, 0), BLK); cyl(sh, (-TX, CY, hz-.1), (-TX, CY, hz+.6), .16, None, 8, MECH, STEEL)
for a, r0, b, r1 in ((-6.2, 2.3, -3.4, 2.9), (-2.8, 2.9, -.8, 3.6), (-.8, 3.6, 1.6, 3.6)): halfshell(sh, CY+a+2.3, r0, CY+b+2.3, r1, hz-8.2, CREAM, True, -TX)
for sx_ in (-1, 1):
    for dy in (-2.4, 2.4): cyl(sh, (-TX, CY, hz-.1), (-TX+sx_*2.7, CY+dy, hz-6.2), .05, None, 5, PAINT, ORANGE, False)

# ------------------------------------------------------------------ WALL PIPES, SCREENS, SIGNS
for sx in (-1, 1):
    for z, r, c in ((-26.6, .75, TEAL), (-24.4, .55, COPPER), (-22.9, .35, LAG), (-13., .9, LAG), (-10.6, .5, ORANGE)):
        cyl(sh, (sx*(X-2.4), YA, z), (sx*(X-2.4), YB, z), r, None, 14, HULL, c, False); [cyl(sh, (sx*(X-2.4), y-.1, z), (sx*(X-2.4), y+.1, z), r*1.2, None, 14, MECH, STEEL) for y in range(-379, -304, 8)]
    for y in range(-374, -308, 10): box(sh, (sx*(X-1.3), y+.0, -25.6), (2.6, .3, .3), HULL, GREY); box(sh, (sx*(X-1.3), y, -14.1), (2.8, .3, .3), HULL, GREY)
    for i, y in enumerate((-368, -330)): pipe(sh, [(sx*(X-2.4), y, -26), (sx*(X-2.4), y, -20), (sx*(X-2.4), y, -13)], .5, TEAL if i else COPPER, HULL, 12, 3, YEL); handwheel(sh, (sx*(X-2.95), y, -21), (-sx, 0, 0), .6)
screen(sh, 'core', (0, YA+1.52, 9.6), (-1, 0, 0), UP, 17, 8.5); box(sh, (0, YA+.8, 9.6), (17.8, 1.4, 9.3), HULL, BLK, .08)
for sx, a, b in ((1, 'loop', 'allship'), (-1, 'ship', 'alarms')):
    screen(sh, a, (sx*(X-.45), YC+15, 7.4), (0, -sx, 0), UP, 8, 4); box(sh, (sx*(X-.25), YC+15, 7.4), (.3, 8.5, 4.5), HULL, BLK, .06)
box(sh, (0, YB-.7, 9.2), (30, 1.4, 5.4), HULL, NAVY, .08); label(sh, 'REACTOR ONE', 2.6, (0, YB-1.42, 10.4), (1, 0, 0), WHT); label(sh, 'DAYS SINCE IT MADE THAT NOISE', .85, (-3, YB-1.42, 8.0), (1, 0, 0), YEL); box(sh, (11.6, YB-1.42, 8.05), (2.8, .1, 1.5), PAINT, BLK); label(sh, '04', 1.3, (11.6, YB-1.49, 8.02), (1, 0, 0), ORANGE)
for sx in (-1, 1): box(sh, (sx*17, YB-.3, 3.6), (7, .16, 1.0), PAINT, YEL); label(sh, 'NO RUNNING. NO WHISTLING.' if sx > 0 else 'HOLD THE RAIL. ESPECIALLY YOU.', .36, (sx*17, YB-.39, 3.6), (1, 0, 0), BLK)

# ------------------------------------------------------------------ LIFE ON THE FLOOR
Z = F+.012
def line(x0, y0, x1, y1, c=WHT, w=.1): a, b = V((x0, y0, Z)), V((x1, y1, Z)); d = (b-a).normalized(); n = V((-d.y, d.x, 0))*w/2; pr.face([a-n, b-n, b+n, a+n], PAINT, c)
for sx in (-1, 1):                                                                       # walking lanes
    for y in range(-380, -306, 4): line(sx*26.2, y, sx*26.2, y+2.4, YEL, .18)
quad(pr, -7.5, -319.5, 7.5, YB-.6, F+.008, PAINT, shade(TEAL, .75)); hoop = V((0, YB-2.75, F+3.05))                                   # half a basketball court in front of the core
for a in ((-7.4, -319.4, 7.4, -319.4), (-7.4, -319.4, -7.4, YB-.7), (7.4, -319.4, 7.4, YB-.7), (-7.4, YB-.7, 7.4, YB-.7), (-2.4, YB-.7, -2.4, -310.3), (2.4, YB-.7, 2.4, -310.3), (-2.4, -310.3, 2.4, -310.3)): line(*a)
for i in range(20): a, b = math.pi*i/20, math.pi*(i+1)/20; line(6.6*math.cos(a), YB-2.75-6.6*math.sin(a), 6.6*math.cos(b), YB-2.75-6.6*math.sin(b)); line(1.8*math.cos(a), -310.3-1.8*math.sin(a), 1.8*math.cos(b), -310.3-1.8*math.sin(b))
box(pr, hoop+V((0, .48, .4)), (1.8, .05, 1.1), PAINT, WHT); box(pr, hoop+V((0, .45, .25)), (.62, .02, .46), PAINT, ORANGE); box(pr, hoop+V((0, .445, .25)), (.52, .02, .36), PAINT, WHT); box(pr, hoop+V((0, .75, .3)), (.2, .8, .2), HULL, DARK)
for i in range(14): a, b = 2*math.pi*i/14, 2*math.pi*(i+1)/14; p, q = hoop+V((.23*math.cos(a), .23*math.sin(a), 0)), hoop+V((.23*math.cos(b), .23*math.sin(b), 0)); cyl(pr, p, q, .012, None, 4, PAINT, ORANGE, False); cyl(pr, p, hoop+V((.13*math.cos(b), .13*math.sin(b), -.4)), .005, None, 3, PAINT, WHT, False)
lathe(pr, (3.1, -312.2, F+.121), [(.12*math.sin(math.pi*i/8), -.12*math.cos(math.pi*i/8)) for i in range(9)], 14, PAINT, ORANGE); label(pr, 'ENGINEERS 41  CABLES 38', .1, (0, YB-1.8, F+4.4), (1, 0, 0), WHT)
pr.mat(M.Translation((12.4, -374, F))); col.mat(pr.M); deep.truck(pr, col, 0, 0, .5); pr.mat(M()); col.mat(M())
def crate(x, y, w, d, h, c, t='', z=F): solid(pr, (x-w/2, y-d/2, z), (x+w/2, y+d/2, z+h), HULL, c, .06); [box(pr, (x+k*w*.38, y, z+h/2), (.12, d+.06, h+.04), PAINT, shade(c, .6)) for k in (-1, 1)]; t and label(pr, t, .24, (x, y-d/2-.012, z+h*.55), (1, 0, 0), WHT)
crate(-3, -381.5, 3, 2.4, 2.4, ORANGE, 'SPARE BLADES'); crate(.6, -381.5, 3, 2.4, 2.4, TEAL, 'BOLTS, HUGE'); crate(-1.4, -381.5, 2.6, 2.2, 2.0, NAVY, 'MORE BOLTS', F+2.4); crate(4, -381.6, 2.2, 2.2, 1.6, CREAM, 'GASKETS')
for i in range(5): x = 15+.95*i; cyl(pr, (x, YB-1.1, F), (x, YB-1.1, F+1.15), .4, None, 14, PAINT, (ORANGE, TEAL, YEL, TEAL, ORANGE)[i]); [cyl(pr, (x, YB-1.1, F+z), (x, YB-1.1, F+z+.05), .42, None, 14, PAINT, DARK) for z in (.05, .4, .75, 1.09)]
box(col, (16.9, YB-1.1, F+.6), (4.7, .9, 1.2))
for i in range(8): x = -20.2+.62*i; solid(pr, (x-.3, YB-1.3, F), (x+.3, YB-.7, F+2.0), HULL, (TEAL, CREAM)[i % 2], .03); box(pr, (x+.2, YB-1.32, F+1.1), (.03, .03, .2), PAINT, STEEL); [box(pr, (x, YB-1.31, F+1.7+.06*k), (.34, .02, .02), PAINT, DARK) for k in range(3)]; lathe(pr, (x, YB-1.0, F+2.0), [(.17, 0), (.165, .06), (.12, .13), (.0, .16)], 12, PAINT, (YEL, WHT, ORANGE)[i % 3])
solid(pr, (-20, YB-2.9, F+.38), (-16, YB-2.4, F+.45), PAINT, (.45, .24, .10), .01); [box(pr, (x, YB-2.65, F+.19), (.08, .4, .38), PAINT, STEEL) for x in (-19.6, -16.4)]
def bench(x, y):
    """work table with a vice, spanners and a shield"""
    solid(pr, (x-1.6, y-.45, F), (x+1.6, y+.45, F+.88), HULL, TEAL, .03); box(pr, (x, y, F+.91), (3.4, 1.0, .07), PAINT, (.45, .24, .10)); box(pr, (x-1.2, y-.2, F+1.05), (.24, .4, .22), MECH, STEEL); [box(pr, (x-.5+.3*i, y+.05*i, F+.96), (.05, .42-.05*i, .025), PAINT, STEEL) for i in range(5)]; cabin.mug(pr, x+1.2, y+.2, F+.945, ORANGE)
bench(-11.5, -372); bench(-11.5, -315.5)
for x, y in ((-26, -376.5), (-16.0, -376.8), (-15.8, -352), (-26, -352.2)): pr.mat(M.Translation((x, y, F)) @ M.Scale(1.7, 4)); mach.cone(pr, 0, 0); pr.mat(M())
for a, b in (((-26, -376.5), (-16, -376.8)), ((-16, -376.8), (-15.8, -352))): cyl(pr, (*a, F+.8), (*b, F+.8), .02, None, 4, PAINT, ORANGE, False)
box(pr, (-TX, -378.3, F+.55), (2.4, .06, 1.0), PAINT, WHT); label(pr, 'DO NOT STAND UNDER THIS', .15, (-TX, -378.34, F+.72), (1, 0, 0), (.6, .05, .03)); label(pr, 'THAT MEANS DAVE', .13, (-TX, -378.34, F+.4), (1, 0, 0), BLK); box(pr, (-TX, -378.2, F+.3), (.1, .1, .6), PAINT, STEEL)
box(pr, (-TX+2.2, -377.2, F+.42), (.5, .5, .06), CLOTH, ORANGE); [box(pr, (-TX+2.2+a*.22, -377.2+b*.22, F+.2), (.04, .04, .4), PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)]; box(pr, (-TX+2.2, -377.44, F+.72), (.5, .05, .5), CLOTH, ORANGE); cabin.mug(pr, -TX+2.65, -377.0, F+.01, WHT)
for sx in (-1, 1):                                                                       # electrical cabinets and fire gear along the side walls
    for i in range(8):
        for k in range(4 if i % 2 else 2):
            y = YA+2.4+10*i+1.7*k+(0 if i % 2 else 1.7); c = (LAG, CREAM, TEAL)[(i+k) % 3]; solid(pr, (sx*(X-.95), y-.8, F), (sx*(X-.15), y+.8, F+2.5), HULL, c, .04); o = V((sx*(X-.96), y, F))
            display(pr, ('power', 'log', 'life', 'reactor', 'rods')[(i*3+k) % 5], o+UP*1.75, (0, -sx, 0), UP, .5, .5, 4, .02) if (i+k) % 3 else [box(pr, o+V((-sx*.02, -.45+.3*q, 1.9)), (.05, .12, .12), (RED, GREEN, GREEN, BAY)[(q+i) % 4], OFF) for q in range(4)]
            box(pr, o+V((-sx*.02, .55, 1.1)), (.05, .05, .35), PAINT, STEEL); [box(pr, o+V((-sx*.015, 0, .3+.12*q)), (.03, 1.1, .05), PAINT, DARK) for q in range(4)]; box(pr, o+V((-sx*.02, -.35, 1.25)), (.03, .34, .2), PAINT, YEL)
        if i: y = YA+10*i; cyl(pr, (sx*(X-1.95), y+.3, F+.95), (sx*(X-1.95), y+.3, F+1.5), .1, None, 10, PAINT, (.6, .05, .03)); cyl(pr, (sx*(X-1.95), y+.3, F+1.5), (sx*(X-1.95), y+.3, F+1.6), .04, None, 6, PAINT, BLK); cyl(pr, (sx*(X-1.74), y-.3, F+1.3), (sx*(X-2.0), y-.3, F+1.3), .3, None, 14, PAINT, (.6, .05, .03)); cyl(pr, (sx*(X-1.8), y-.3, F+1.3), (sx*(X-1.95), y-.3, F+1.3), .34, None, 14, PAINT, BLK)
for x, y in ((-12, -331), (12, -331), (12, -357), (0, -372), (0, -324), (13, -312), (-12.5, -340)):                  # floor hatches with warning borders
    if math.hypot(x, y-YC) < 17.5: continue
    quad(pr, x-1.1, y-1.1, x+1.1, y+1.1, F+.007, PAINT, YEL); quad(pr, x-1, y-1, x+1, y+1, F+.013, MECH, GUN); [box(pr, (x+a*.7, y, F+.03), (.06, .4, .04), PAINT, STEEL) for a in (-1, 1)]
sx0, sx1, sy0, sy1 = -TX+4.5, -TX+6.3, YC-TY-9, YC-TY-2                                                # scaffold beside the open machine
for x in (sx0, sx1):
    for y in (sy0, (sy0+sy1)/2, sy1): cyl(pr, (x, y, F), (x, y, F+5.6), .04, None, 6, PAINT, STEEL, False); box(pr, (x, y, F+.02), (.2, .2, .04), PAINT, DARK)
    for h_ in (2.3, 4.5, 5.0, 5.5): cyl(pr, (x, sy0-.2, F+h_-.06), (x, sy1+.2, F+h_-.06), .035, None, 6, PAINT, STEEL, False)
    for a, b in ((sy0, (sy0+sy1)/2), ((sy0+sy1)/2, sy1)): cyl(pr, (x, a, F+.2), (x, b, F+2.2), .028, None, 5, PAINT, STEEL, False); cyl(pr, (x, b, F+2.4), (x, a, F+4.4), .028, None, 5, PAINT, STEEL, False)
for h_ in (2.3, 4.5):
    for i in range(6): box(pr, (sx0+.15+.3*i, (sy0+sy1)/2, F+h_), (.27, sy1-sy0+.3, .05), PAINT, shade((.52, .34, .16), R.uniform(.8, 1.1)))
for i in range(15): cyl(pr, (sx0+.3, sy1+.1, F+.3*i+.2), (sx0+.8, sy1+.1, F+.3*i+.2), .02, None, 5, PAINT, YEL, False)
for x in (sx0+.3, sx0+.8): cyl(pr, (x, sy1+.1, F), (x, sy1+.1, F+5.2), .028, None, 5, PAINT, YEL, False)
box(col, ((sx0+sx1)/2, (sy0+sy1)/2, F+1.2), (sx1-sx0+.1, sy1-sy0+.4, 2.4)); box(pr, (sx0+1, sy0+1.2, F+4.66), (.6, .35, .26), PAINT, (.6, .05, .03)); cabin.mug(pr, sx0+1.3, sy0+2.4, F+4.525, TEAL); label(pr, 'MIND THE CASING', .22, (sx1+.06, (sy0+sy1)/2, F+5.0) if False else (sx1+.05, sy0+1.8, F+5.25), (0, 1, 0), YEL)
for sx in (-1, 1): SOCK += [(f'Light_Hall_{"R" if sx > 0 else "L"}{k}', (sx*23, YC+y, z)) for k, (y, z) in enumerate(((-26, 15), (26, 15), (-26, -14), (26, -14)))]

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for s in (sh, re, tu, pr, gal): s.fine = (22, 5.5) if s in (sh, gal) else (0, 0)
root = add('ReactorHall', None); obs = [add(s.name, mesh(s), root) for s in (sh, re, tu, pr, gal)]; cache = {}
for n, s, m in ITEMS: cache.setdefault(s.name, None) or cache.__setitem__(s.name, mesh(s)); add(n, cache[s.name], root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6
hide = [o for o in bpy.data.objects if o.name.startswith('Spin_Y_6')]
if not QUICK: bake_ao(obs, hide, 9, 40, .34)
vis = list(bpy.data.objects); T = sum(len(o.data.polygons) for o in vis if o.data); print('tris', T, {o.name: len(o.data.polygons) for o in vis if o.data})
export(f'{OUT}/interior_reactor.glb', vis, export_tangents=True)
croot = add('ReactorHallCollision', None); cs = [croot, add('ReactorCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_reactor_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='reactor_hall', file='interior_reactor.glb', collider='interior_reactor_collider.glb', min=[-X, F, -YB], max=[X, C, -YA], lights=[]), open(f'{OUT}/hall_reactor.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.02, .023, .03, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 8500 if 'Hall' in n else 26000 if 'Core' in n else 250; l.color = (1, .9, .76) if 'Core' not in n else (.12, .42, 1); l.shadow_soft_size = 1.5 if 'Core' not in n else 4.; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = {'enter': ((8, YB-1.2, 1.7), (-2, YC, 1), 15), 'down': ((29, -310, 1.7), (-8, -356, -26), 15), 'floor': ((26, -307, F+1.7), (-2, -346, F+15), 14), 'turbine': ((13.5, -308, F+1.7), (22, -330, F+4), 18), 'open': ((-12, -379, F+1.7), (-22, -362, F+7), 15), 'cabin': ((6.8, YA+1, 1.7), (-5, YC-10, 1.2), 16), 'court': ((-6, -319, F+1.7), (2, YB, F+4.5), 15), 'side': ((25.5, -352, F+1.7), (33, -337, F+4), 15), 'exit': ((0, -329, 1.7), (0, YB, 5), 15), 'up': ((16.6, -322, F+1.7), (0, YC, 12), 13), 'aft': ((-1, -327.8 if False else -308.5, 1.7), (0, YA, 5), 18)}
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/rh_{k}.png'; bpy.ops.render.render(write_still=True)
