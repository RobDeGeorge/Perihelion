"""The ship's ground vehicles, each a shared model that stands on z = 0 and faces +y. Used by build_vehicle_hold.py."""
from hall_kit import *
_obox = obox
def obox(s, o, a, b, n, *k): _obox(s, V(o), V(a), V(b), V(n), *k)
RUB = (.022, .022, .024); FRAME_ = (.16, .17, .19); DARKGL = (.015, .025, .035)
def out(s, p, n, mat, c): p = [V(q) for q in p]; s.face(p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1], mat, c)
def prism(s, prof, x0, x1, mat, c, side=None):
    """a convex side view [(y, z)], anticlockwise seen from +x, drawn out from x0 to x1"""
    for (a, b), (d, e) in zip(prof, prof[1:]+prof[:1]): out(s, [(x0, a, b), (x1, a, b), (x1, d, e), (x0, d, e)], (0, e-b, a-d), mat, c)
    out(s, [(x1, *q) for q in prof], (1, 0, 0), mat, side or c); out(s, [(x0, *q) for q in prof], (-1, 0, 0), mat, side or c)
def wheel(s, x, y, r, w, hub=STEEL, z=None, tread=18):
    """tyre with cleats, axle along x; the outside is the side away from x = 0"""
    z = r if z is None else z; k = 1 if x >= 0 else -1; o = V((x, y, z)); X_ = V((1, 0, 0)); cyl(s, o-X_*w/2, o+X_*w/2, r*.93, None, 24, PAINT, RUB)
    for e in (-1, 1): cyl(s, o+X_*e*w*.36, o+X_*e*w*.54, r*.90, r*.72, 24, PAINT, RUB)
    cyl(s, o+X_*k*w*.40, o+X_*k*w*.57, r*.56, r*.50, 18, PAINT, hub); cyl(s, o+X_*k*w*.5, o+X_*k*w*.68, r*.20, None, 10, MECH, STEEL)
    for i in range(6): a = i*math.pi/3; d = V((0, math.cos(a), math.sin(a))); cyl(s, o+d*r*.36+X_*k*w*.55, o+d*r*.36+X_*k*w*.61, r*.05, None, 6, MECH, GUN)
    for i in range(tread): a = 2*math.pi*i/tread; d = V((0, math.cos(a), math.sin(a))); t = V((0, -d.z, d.y)); obox(s, o+d*r*.90, X_, t, d, w*.5, r*.07, r*.10, PAINT, shade(RUB, 1.5))
def lampf(s, x, y, z, r=.14, mat=WHITE, d=1): cyl(s, (x, y-.08*d, z), (x, y+.03*d, z), r*1.25, None, 14, PAINT, STEEL); cyl(s, (x, y+.03*d, z), (x, y+.045*d, z), r, None, 14, mat, OFF)
def rover(name, c, c2, no, kind='rover'):
    """six wheels, pressure cabin, 9.4 m long, 4.3 m wide, 4.9 m to the top of the mast"""
    s = proto(name); P = [(-4.3, 1.45), (3.9, 1.45), (4.55, 2.0), (4.4, 2.7), (3.3, 4.0), (-3.7, 4.0), (-4.4, 3.4)]
    prism(s, P, -1.6, 1.6, HULL, c); box(s, (0, 0, 1.15), (2.0, 8.4, .5), HULL, FRAME_, .06); box(s, (0, -.1, 2.05), (3.32, 7.9, .22), PAINT, c2)
    n = V((0, 1.3, 1.1)).normalized(); a, b = V((0, 4.4, 2.7)), V((0, 3.3, 4.0)); X_ = V((1, 0, 0))                    # windscreen in three panes
    for x0, x1 in ((-1.45, -.52), (-.46, .46), (.52, 1.45)): p = [a.lerp(b, .10)+X_*x0+n*.02, a.lerp(b, .10)+X_*x1+n*.02, a.lerp(b, .90)+X_*x1+n*.02, a.lerp(b, .90)+X_*x0+n*.02]; out(s, p, n, SOLAR, DARKGL)
    for k in (-1, 1):
        for y in (-3, 0, 3): wheel(s, k*1.78, y, .92, .72, c2); cyl(s, (k*.8, y, 1.15), (k*1.5, y, .92), .11, None, 8, MECH, STEEL); cyl(s, (k*1.15, y+.35, 1.5), (k*1.3, y+.1, .95), .07, None, 8, PAINT, YEL)
        for y in (-3, 0, 3): prism(s, [(y-1.05, 1.95), (y+1.05, 1.95), (y+.75, 2.12), (y-.75, 2.12)], *sorted((k*1.6, k*2.14)), PAINT, FRAME_)
        for y in (2.6, 1.2) if kind != 'ice' else (2.6,): box(s, (k*1.605, y, 3.15), (.05, 1.0, .72), PAINT, FRAME_, .02); box(s, (k*1.63, y, 3.15), (.03, .86, .58), SOLAR, DARKGL)
        text(s, no, .62, (k*1.612, -1.9 if kind != 'ice' else -3.2, 3.0), (0, k, 0), UP, PAINT, c2, 2)
        lampf(s, k*1.2, 4.42, 2.25); lampf(s, k*1.25, -4.38, 2.3, .11, RED, -1); box(s, (k*2.02, 3.62, 3.2), (.34, .07, .5), PAINT, BLK, .02); box(s, (k*2.02, 3.58, 3.2), (.28, .01, .44), SOLAR, DARKGL); [cyl(s, (k*1.55, 3.3, z), (k*2.0, 3.62, z), .025, None, 6, PAINT, STEEL) for z in (3.05, 3.35)]
        cyl(s, (k*1.45, -3.3, 4.32), (k*1.45, 2.2, 4.32), .035, None, 6, PAINT, STEEL); [cyl(s, (k*1.45, y, 4.0), (k*1.45, y, 4.32), .03, None, 6, PAINT, STEEL) for y in (-3.3, -1.5, .3, 2.2)]
    box(s, (0, 4.62, 1.35), (3.5, .22, .34), PAINT, YEL, .04); [box(s, (x, 4.735, 1.35), (.24, .02, .34), PAINT, BLK) for x in (-1.4, -.7, 0, .7, 1.4)]
    box(s, (1.62, -.35, 2.8), (.05, 1.0, 1.75), PAINT, shade(c, .8), .02); cyl(s, (1.66, -.0, 2.7), (1.66, -.0, 3.0), .025, None, 6, PAINT, STEEL); [box(s, (1.95, -.35, z), (.4, .9, .05), FLOOR, STEEL) for z in (.75, 1.35)]
    out(s, [(-1.0, -4.385, 1.8), (1.0, -4.385, 1.8), (1.0, -4.44, 3.2), (-1.0, -4.44, 3.2)], (0, -1, 0), PAINT, shade(c, .75)); lampf(s, 0, 3.4, 4.12, .1)
    [lampf(s, x, 3.2, 4.2, .12, BAY) for x in (-.9, -.45, .45, .9)]; cyl(s, (.9, -3.0, 4.0), (.9, -3.0, 4.9), .04, .02, 6, PAINT, STEEL); lathe(s, (-.8, -3.0, 4.0), [(.16, 0), (.12, .3), (.55, .62), (.60, .66)], 18, PAINT, WHT); lathe(s, (-.8, -3.0, 4.0), [(.58, .66), (.1, .40), (0, .40)][::-1], 18, PAINT, GREY)
    if kind == 'rover':
        for x, y, w, d, h_, cc in ((-.7, 1.2, 1.1, 1.4, .5, WHT), (.6, 1.1, 1.0, 1.0, .7, c2), (.1, -1.0, 2.2, 1.5, .4, FRAME_)): box(s, (x, y, 4.05+h_/2), (w, d, h_), PAINT, cc, .05)
        cyl(s, (-1.0, -2.0, 4.3), (1.0, -2.0, 4.3), .2, None, 12, CLOTH, (.45, .36, .22))
    if kind == 'ice':                                                                    # somebody always asks
        box(s, (-1.62, .2, 3.05), (.06, 2.6, 1.0), PAINT, (.95, .55, .62)); box(s, (-1.66, .2, 3.1), (.03, 2.3, .75), BAY); [out(s, [(-1.62, -1.2+.4*i, 3.75), (-1.62, -.8+.4*i, 3.75), (-2.5, -.8+.4*i, 3.45), (-2.5, -1.2+.4*i, 3.45)], sg*V((.3, 0, 1)), CLOTH, WHT if i % 2 else (.85, .12, .14)) for i in range(7) for sg in (-1, 1)]; box(s, (-1.85, .2, 2.5), (.5, 2.5, .05), PAINT, STEEL)
        lathe(s, (0, .4, 4.0), [(.05, 0), (.48, 1.5), (.52, 1.55)], 18, PAINT, (.72, .46, .20)); [lathe(s, (0, .4, 5.5+.42*i), [(0, 0), (.62-.16*i, .05), (.66-.16*i, .2), (.45-.13*i, .45), (.05, .52)], 18, PAINT, (.95, .80, .82)) for i in range(3)]; text(s, 'ICES', .5, (-1.612, 2.05 if False else -1.95, 2.55), (0, -1, 0), UP, PAINT, (.85, .12, .14), 2)
    return s
def buggy(name, c, no):
    """two seats and a roll cage, 3.6 m long"""
    s = proto(name); prism(s, [(-1.3, .45), (1.2, .45), (1.75, .62), (1.1, .95), (-1.3, .95)], -.42, .42, HULL, c); box(s, (0, 0, .5), (1.5, 2.0, .12), PAINT, FRAME_)
    for k in (-1, 1):
        wheel(s, k*.98, 1.15, .42, .34, c, tread=14); wheel(s, k*1.0, -1.1, .50, .44, c, tread=14); cyl(s, (k*.3, 1.15, .6), (k*.9, 1.15, .42), .04, None, 6, MECH, STEEL); cyl(s, (k*.3, -1.1, .6), (k*.9, -1.1, .5), .05, None, 6, MECH, STEEL)
        P = [(k*.68, .95, .55), (k*.62, .55, 1.35), (k*.58, -.15, 1.78), (k*.58, -.85, 1.72), (k*.68, -1.35, .7)]; [cyl(s, a, b, .035, None, 8, PAINT, YEL) for a, b in zip(P, P[1:])]; cyl(s, (k*.68, .9, .55), (k*.68, -1.3, .55), .035, None, 8, PAINT, YEL)
        box(s, (k*.34, -.35, .72), (.5, .5, .14), CLOTH, BLK, .04); box(s, (k*.34, -.62, 1.08), (.5, .12, .62), CLOTH, BLK, .04); lampf(s, k*.28, 1.62, .78, .09); lampf(s, k*.4, -1.32, .85, .06, RED, -1)
    for y, z in ((.55, 1.35), (-.15, 1.78), (-.85, 1.72)): cyl(s, (-.6, y, z), (.6, y, z), .035, None, 8, PAINT, YEL)
    cyl(s, (-.34, .35, 1.02), (-.34, .30, 1.05), .17, None, 16, PAINT, BLK); box(s, (0, -1.15, .98), (.8, .6, .4), MECH, STEEL, .04); [bell(s, (k*.2, -1.3, .95), (k*.2, -1.75, 1.1), .06, .09, 10, PAINT, STEEL) for k in (-1, 1)]
    cyl(s, (.55, -1.3, .9), (.55, -1.3, 3.0), .012, None, 5, PAINT, STEEL); [s.face(f, CLOTH, c) for t in [[V((.55, -1.3, 2.95)), V((.55, -1.75, 2.8)), V((.55, -1.3, 2.65))]] for f in (t, t[::-1])]; text(s, no, .32, (0, 1.42, .815), (-1, 0, 0), V((0, -.84, .54)).normalized(), PAINT, WHT, 2)
    return s
def crawler(name, c, no):
    """tracked borer, 13 m long, 5.6 m wide"""
    s = proto(name); T = [(-4.3, .1), (3.4, .1), (4.4, .75), (4.4, 1.25), (3.7, 1.8), (-4.4, 1.8), (-5.1, 1.25), (-5.1, .75)]
    for k in (-1, 1):
        prism(s, T, *sorted((k*1.75, k*2.75)), PAINT, RUB, FRAME_); L = [V((0, *q)) for q in T]
        for a, b in zip(L, L[1:]+L[:1]):
            d = (b-a); n = V((0, d.z, -d.y)).normalized(); m = max(1, round(d.length/.42)); [obox(s, a+d*((i+.5)/m), V((1, 0, 0)), d.normalized(), n, .53, .13, .10, MECH, GUN) if k < 0 and False else obox(s, a+d*((i+.5)/m)+V((k*2.25, 0, 0)), V((1, 0, 0)), d.normalized(), n, .53, .13, .10, MECH, GUN) for i in range(m)]
        for y in (-3.9, -2.6, -1.3, 0, 1.3, 2.6): cyl(s, (k*2.74, y, .62), (k*2.84, y, .62), .46, None, 18, PAINT, c); cyl(s, (k*2.84, y, .62), (k*2.90, y, .62), .16, None, 10, MECH, STEEL)
        box(s, (k*2.25, -.3, 2.0), (1.3, 8.6, .12), FLOOR, STEEL); text(s, no, .55, (k*2.02, -2.4, 3.1), (0, k, 0), UP, PAINT, WHT, 2); lampf(s, k*1.5, 3.62, 3.0, .16); [cyl(s, (k*2.8, y, 2.06), (k*2.8, y, 3.0), .03, None, 5, PAINT, YEL) for y in (-4.3, -2.2, 0, 2.2)]; cyl(s, (k*2.8, -4.3, 3.0), (k*2.8, 2.2, 3.0), .03, None, 5, PAINT, YEL)
        bell(s, (k*1.2, -3.9, 4.0), (k*1.2, -3.9, 5.1), .16, .2, 12, PAINT, STEEL)
    prism(s, [(-4.6, 1.3), (3.2, 1.3), (3.6, 2.0), (3.4, 3.4), (1.0, 3.8), (-4.6, 3.8)], -2.0, 2.0, HULL, c); prism(s, [(.4, 3.7), (2.9, 3.4), (2.6, 4.7), (.4, 4.9)], -1.3, 1.3, HULL, shade(c, .8))
    out(s, [(-1.15, 2.87, 3.6), (1.15, 2.87, 3.6), (1.15, 2.64, 4.6), (-1.15, 2.64, 4.6)], (0, 1, .2), SOLAR, DARKGL); [box(s, (k*1.31, 1.6, 4.2), (.03, 1.5, .7), SOLAR, DARKGL) for k in (-1, 1)]; [lampf(s, x, 2.3, 4.95, .12, BAY) for x in (-.9, 0, .9)]
    for i in range(6): box(s, (0, -4.2+.55*i, 3.84), (2.6, .3, .08), MECH, GUN)
    cyl(s, (0, 3.3, 2.5), (0, 4.6, 2.5), 1.15, 1.35, 24, MECH, GUN); cyl(s, (0, 4.6, 2.5), (0, 5.0, 2.5), 1.75, None, 24, HULL, YEL); cyl(s, (0, 5.0, 2.5), (0, 7.6, 2.5), 1.6, .10, 24, MECH, STEEL)
    Y_ = V((0, 1, 0)); N = 48                                              # two cutting spirals wound round the cone
    def rim(q, t, top): a = q*math.pi+t*11.; r = lerp(1.58, .13, t); r += .10+.10*r if top else -.04; return V((r*math.cos(a), 5.06+2.46*t, 2.5+r*math.sin(a)))
    for q in range(2):
        for i in range(N):
            a, b, c_, d = (rim(q, i/N, 0), rim(q, i/N, 1), rim(q, (i+1)/N, 1), rim(q, (i+1)/N, 0)); w = Y_*.09; m = (b+c_)/2-V((0, (b+c_).y/2, 2.5))
            out(s, [a+w, b+w, c_+w, d+w], Y_, MECH, shade(STEEL, .7)); out(s, [a-w, b-w, c_-w, d-w], -Y_, MECH, shade(STEEL, .7)); out(s, [b-w, c_-w, c_+w, b+w], m, PAINT, YEL if i % 2 else BLK)
    return s
def loader(name, c):
    """a walking lift truck, 4.6 m tall; the driver stands in the cage"""
    s = proto(name)
    for k in (-1, 1):
        box(s, (k*.75, .15, .16), (.75, 1.5, .32), HULL, c, .06); box(s, (k*.75, .75, .20), (.8, .25, .36), PAINT, YEL); cyl(s, (k*.75, 0, .3), (k*.75, -.25, 1.25), .17, .2, 12, HULL, FRAME_); cyl(s, (k*.5, -.25, 1.3), (k*1.0, -.25, 1.3), .27, None, 14, MECH, STEEL); obox(s, (k*.75, -.25, 1.3), (1, 0, 0), V((0, 1, -.25)).normalized(), V((0, .25, 1)).normalized(), .2, .22, .95, HULL, c, .04); cyl(s, (k*.35, 0, 2.3), (k*1.0, 0, 2.3), .3, None, 14, MECH, STEEL); cyl(s, (k*.75, .28, .5), (k*.75, .22, 1.9), .06, None, 8, PAINT, STEEL)
        cyl(s, (k*.95, -.1, 3.75), (k*1.55, -.1, 3.75), .34, None, 16, MECH, GUN); obox(s, (k*1.42, -.1, 3.75), (1, 0, 0), V((0, .5, .87)), V((0, .87, -.5)), .2, .22, 1.15, HULL, c, .04, True); e = V((k*1.42, .92, 3.15)); cyl(s, e-V((.27, 0, 0)), e+V((.27, 0, 0)), .28, None, 14, MECH, STEEL); obox(s, e, (1, 0, 0), (0, 0, 1), (0, 1, 0), .19, .2, 1.2, HULL, shade(c, .85), .04, True); w = e+V((0, 1.2, 0)); cyl(s, w, w+V((0, .3, 0)), .26, None, 14, MECH, GUN)
        for g in (-1, 1): obox(s, w+V((g*.2, .3, 0)), (1, 0, 0), (0, 0, 1), (0, 1, 0), .06, .24, .75, PAINT, YEL, .02, True)
        P = [(k*.62, .45, 2.4), (k*.62, .6, 3.9), (k*.62, -.45, 4.35)]; [cyl(s, a, b, .05, None, 8, PAINT, YEL) for a, b in zip(P, P[1:])]; lampf(s, k*.45, .68, 4.1, .12); cyl(s, (k*.35, .25, 2.9), (k*.35, .35, 3.25), .03, None, 6, PAINT, BLK)
    box(s, (0, 0, 2.3), (.9, .8, .35), HULL, FRAME_, .05); box(s, (0, -.6, 3.3), (1.7, .6, 1.9), HULL, c, .1); box(s, (0, -.27, 3.0), (.6, .1, 1.2), CLOTH, BLK, .03); cyl(s, (-.66, .6, 3.9), (.66, .6, 3.9), .05, None, 8, PAINT, YEL); cyl(s, (-.66, .5, 2.75), (.66, .5, 2.75), .05, None, 8, PAINT, YEL); cyl(s, (.6, -.7, 4.25), (.6, -.7, 4.45), .1, None, 12, STRIP, OFF); [bell(s, (k*.4, -.9, 3.4), (k*.4, -1.05, 4.3), .09, .12, 10, PAINT, STEEL) for k in (-1, 1)]; text(s, 'NOT A TOY', .17, (0, -.905, 3.0), (1, 0, 0), UP, PAINT, BLK, 1)
    return s
