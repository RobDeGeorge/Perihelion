"""The hangar's fighter: a ball-cockpit, panel-winged interceptor built out of rocket parts.
12.4 m long, 10.4 m across, 8.1 m tall. Forward = +Y here (-Z in Bevy), standing on its legs at z = 0."""
from interior_kit import *
W_, K_ = (.84, .84, .82), (.03, .03, .035); FOAM = (.55, .17, .035); GOLD_ = (.95, .62, .18); CELL = (.035, .06, .16); FRAME = (.30, .32, .35); RED_ = (.60, .05, .04)
CZ = 4.1                                        # height of the fuselage centre line

def lathe(s, prof, n, mat, col, c=(0, 0), smooth=True, a0=0., a1=2*math.pi):
    """revolve (radius, y) round an axis along +Y through x, z = c. col: tint or f(ring, segment)"""
    b = len(s.v); full = a1-a0 > 6.28; m = n if full else n+1
    for r, y in prof:
        for i in range(m): a = a0+(a1-a0)*i/n; s.v.append(s.M @ V((c[0]+r*math.cos(a), y, c[1]+r*math.sin(a))))
    for j in range(len(prof)-1):
        for i in range(n):
            k = (i+1) % m; f = [b+j*m+i, b+(j+1)*m+i, b+(j+1)*m+k, b+j*m+k]
            if prof[j][0] < 1e-4: f = [f[0], f[1], f[2]]
            elif prof[j+1][0] < 1e-4: f = [f[0], f[1], f[3]]
            s.f.append(f[::-1] if s.flip else f); s.m.append(mat); s.c.append(col(j, i) if callable(col) else col); s.s.append(smooth)
def ring(s, y, r, w, h, n, mat, col, c=(0, 0)):
    """raised band round the body"""
    lathe(s, [(r, y-w/2), (r+h, y-w/2)], n, mat, col, c, False); lathe(s, [(r+h, y-w/2), (r+h, y+w/2)], n, mat, col, c); lathe(s, [(r+h, y+w/2), (r, y+w/2)], n, mat, col, c, False)
def strut(s, a, b, r, col=FRAME, mat=PAINT, n=8, r1=None): cyl(s, a, b, r, r1, n, mat, col)
def nozzle(s, c, y, r, L, n=28):
    """bell engine: throat at y, mouth at y-L"""
    x, z = c; P = [(.34, 0), (.36, .08), (.50, .28), (.70, .52), (.86, .76), (.95, 1.)]; out = [(r*q, y-L*t) for q, t in P]
    lathe(s, out[::-1], n, MECH, GUN, c); lathe(s, [(q*.93, w) for q, w in out], n, PAINT, lambda j, i: (.10, .07, .06) if j > 2 else (.05, .045, .045), c); lathe(s, [(r*.95*.93, y-L), (r*.95, y-L)], n, PAINT, STEEL, c, False)
    lathe(s, [(0, y-L*.12), (r*.33, y-L*.12)][::-1], n, PAINT, (.02, .02, .02), c, False)
    for t in (.35, .55, .75, .93): q = next(lerp(P[i][0], P[i+1][0], (t-P[i][1])/(P[i+1][1]-P[i][1])) for i in range(5) if P[i][1] <= t <= P[i+1][1]); ring(s, y-L*t, r*q-.01, .05, .045, n, PAINT, STEEL, c)
    for i in range(10): a = 2*math.pi*i/10; p = lambda q, t: V((x+math.cos(a)*r*q*1.03, y-L*t, z+math.sin(a)*r*q*1.03)); strut(s, p(.36, .08), p(.70, .52), .022, STEEL, n=5); strut(s, p(.70, .52), p(.95, 1.), .022, STEEL, n=5)
    lathe(s, [(r*.42, y-.04), (r*.42, y+.35)], n, MECH, STEEL, c); lathe(s, [(r*.30, y-.04), (r*.42, y-.04)], n, PAINT, STEEL, c, False)
def quadrcs(s, o, n):
    """cluster of four small thrusters on a pod"""
    o, n = V(o), V(n).normalized(); a = V((0, 1, 0)); b = n.cross(a).normalized(); obox(s, o, a, b, n, .17, .17, .16, PAINT, W_, .04)
    for d in (a, -a, b, -b): cyl(s, o+n*.09+d*.12, o+n*.09+d*.30, .03, .075, 8, PAINT, K_, False); q = cyl(s, o+n*.09+d*.29, o+n*.09+d*.13, .07, .028, 8, PAINT, (.02, .02, .02), False)

def build():
    s = proto('Shuttle'); C = (0, CZ); n = 40
    # ---- crew ball: panel lines, hatch, spoked window
    R0, yc = 1.55, 3.55; ang = [math.radians(a) for a in (-62, -48, -34, -20, -6, 8, 22, 36, 50, 60)]
    lathe(s, [(R0*math.cos(a), yc+R0*math.sin(a)) for a in ang], n, SKIN, lambda j, i: shade(W_, .93 if (i//5+j//3) % 2 else 1.) if j != 4 else FRAME, C)
    for a in (-34, 8, 36): r = math.radians(a); ring(s, yc+R0*math.sin(r), R0*math.cos(r)-.012, .05, .03, n, PAINT, FRAME, C)
    wy = yc+R0*math.sin(ang[-1]); wr = R0*math.cos(ang[-1]); ring(s, wy, wr-.05, .16, .10, n, PAINT, FRAME, C)
    lathe(s, [(wr, wy+.03), (.34, wy+.30)], 8, SOLAR, (.012, .018, .026), C, False); lathe(s, [(.34, wy+.30), (0, wy+.33)], 8, SOLAR, (.02, .03, .042), C, False)
    for i in range(8): a = 2*math.pi*i/8; d = V((math.cos(a), 0, math.sin(a))); strut(s, V((0, wy+.04, CZ))+d*wr, V((0, wy+.32, CZ))+d*.34, .038, FRAME)
    ring(s, wy+.31, .31, .06, .05, 16, PAINT, FRAME, C)
    for x in (.62, -.62):                       # side ports
        d = V((x, .55, .35)).normalized(); o = V((0, yc, CZ))+d*(R0-.03); cyl(s, o, o+d*.07, .27, None, 14, PAINT, FRAME); cyl(s, o+d*.02, o+d*.085, .20, None, 14, SOLAR, (.015, .02, .03))
    o = V((0, yc-.1, CZ+R0-.04)); u = V((0, 0, 1)); cyl(s, o, o+u*.16, .56, None, 24, PAINT, FRAME); cyl(s, o+u*.16, o+u*.24, .47, None, 24, SKIN, W_); cyl(s, o+u*.24, o+u*.27, .13, None, 12, PAINT, STEEL)      # docking hatch
    for i in range(6): a = 2*math.pi*i/6; obox(s, o+u*.16+V((math.cos(a), math.sin(a), 0))*.51, V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)), u, .05, .04, .07, PAINT, YEL)
    # nose cannons and sensor under the chin
    for x in (-.42, .42): cyl(s, (x, yc+.75, CZ-1.12), (x, yc+1.55, CZ-1.12), .10, .08, 10, MECH, GUN); cyl(s, (x, yc+1.55, CZ-1.12), (x, yc+2.35, CZ-1.12), .045, None, 8, PAINT, STEEL); cyl(s, (x, yc+2.35, CZ-1.12), (x, yc+2.5, CZ-1.12), .065, None, 8, PAINT, K_)
    cyl(s, (0, yc+.62, CZ-1.36), (0, yc+.95, CZ-1.40), .17, .14, 12, PAINT, GOLD_); cyl(s, (0, yc+.95, CZ-1.40), (0, yc+.965, CZ-1.40), .11, None, 12, SOLAR, (.02, .03, .05))
    # ---- fuselage: service section (gold foil), white barrel with black checks, orange tank, thrust section
    y = yc+R0*math.sin(ang[0]); lathe(s, [(1.12, y-.55), (.76, y+.04)], n, FOIL, lambda j, i: shade(GOLD_, .75+.35*((i*7) % 5)/4), C, False); ring(s, y-.55, 1.12, .12, .06, n, PAINT, FRAME, C); y -= .6
    for i in range(12): a = 2*math.pi*i/12+.1; d = V((math.cos(a), 0, math.sin(a))); strut(s, V((0, y+.02, CZ))+d*1.18, V((0, y+.62, CZ))+d*.86, .028, FRAME, n=5)
    y0 = y-1.6; lathe(s, [(1.15, y0), (1.15, y0+.55), (1.15, y0+1.05), (1.15, y)], n, SKIN, lambda j, i: K_ if j == 1 and (i//5) % 2 == 0 or j == 0 and (i//5) % 2 else W_, C); ring(s, y0, 1.15, .10, .05, n, PAINT, FRAME, C)
    y1 = y0-2.3; lathe(s, [(1.15, y1), (1.15, y0)], n, SKIN, lambda j, i: shade(FOAM, .92+.12*((i*3) % 4)/3), C)
    for i in range(32): a = 2*math.pi*i/32; d = V((math.cos(a), 0, math.sin(a))); t = V((-math.sin(a), 0, math.cos(a))); obox(s, V((0, (y0+y1)/2, CZ))+d*1.145, V((0, 1, 0)), -t if V((0, 1, 0)).cross(t).dot(d) < 0 else t, d, 1.06, .022, .035, PAINT, shade(FOAM, .8))
    for q in (.33, .67): ring(s, lerp(y1, y0, q), 1.15, .07, .05, n, PAINT, shade(FOAM, .7), C)
    y2 = y1-1.35; lathe(s, [(1.28, y2), (1.15, y1)], n, SKIN, lambda j, i: W_ if (i//5) % 2 else K_, C); ring(s, y1, 1.15, .12, .06, n, PAINT, FRAME, C); ring(s, y2+.05, 1.27, .12, .06, n, PAINT, FRAME, C); lathe(s, [(0, y2), (1.28, y2)][::-1], n, MECH, GUN, C, False)
    nozzle(s, (0, CZ), y2, 1.02, 1.75)
    for x, z in ((.78, .78), (-.78, .78), (.78, -.78), (-.78, -.78)): nozzle(s, (x, CZ+z), y2+.02, .26, .5, 14)
    # feed lines, cable tunnel, vents
    for x, r, c_ in ((.62, .085, W_), (-.62, .085, W_), (.38, .045, STEEL)): z = CZ+math.sqrt(1.15**2-x*x)+r+.03; cyl(s, (x, y1-.2, z), (x, y-.2, z), r, None, 10, PAINT, c_); [box(s, (x, yy, z-.05), (r*2.8, .07, r*2.3), PAINT, FRAME) for yy in (y1+.3, y1+1.2, y0-.1, y0+.8)]
    box(s, (0, (y+y1)/2, CZ+1.17), (.26, y-y1-.3, .15), SKIN, W_, .04)
    for x in (1, -1):
        s.mat(M.Diagonal((x, 1, 1, 1)))
        # ---- booster: strapped on below the wing root
        B = (1.62, CZ-1.02); bn = 24; b0, b1 = y2+.25, y-.35
        lathe(s, [(.46, b0), (.46, b0+.8), (.46, b0+1.9), (.46, b0+2.0), (.46, b1)], bn, SKIN, lambda j, i: K_ if j == 2 else RED_ if j == 0 and i % 6 < 3 else W_, B); lathe(s, [(.46, b1), (.40, b1+.35), (.26, b1+.70), (.10, b1+.92), (0, b1+.96)], bn, SKIN, W_, B)
        for q in (b0+.8, b0+2.9, b1-.02): ring(s, q, .46, .07, .035, bn, PAINT, FRAME, B)
        lathe(s, [(.56, b0-.35), (.46, b0)], bn, SKIN, K_, B); nozzle(s, B, b0-.3, .44, .62, 18)
        for yy in (b0+.6, b1-.5): strut(s, (1.0, yy, CZ-.55), (1.40, yy, CZ-.80), .075, FRAME); strut(s, (.75, yy, CZ-.85), (1.25, yy, CZ-1.12), .05, FRAME)
        # ---- wing pylon: tapered fairing with a truss either side
        wx, wyc, wz = 4.95, -.35, CZ+.05
        cyl(s, (1.05, wyc, wz), (2.3, wyc, wz), .72, .46, 20, SKIN, W_, False); cyl(s, (2.3, wyc, wz), (wx-.55, wyc, wz), .46, .40, 20, SKIN, (.55, .56, .57), False); cyl(s, (wx-.55, wyc, wz), (wx-.05, wyc, wz), .42, .95, 20, MECH, STEEL, False)
        for q, r in ((1.55, .66), (2.3, .47), (3.3, .44), (wx-.55, .42)): cyl(s, (q-.05, wyc, wz), (q+.05, wyc, wz), r+.05, None, 20, PAINT, FRAME)
        for yy in (-1.55, 1.55):
            for zz in (-.5, .5): strut(s, (1.0, wyc+yy*.75, wz+zz*.9), (wx-.1, wyc+yy, wz+zz*2.2), .06, FRAME)
            for f, g in ((.2, .45), (.45, .7), (.7, .95)): p = lambda t, zz: V((lerp(1.0, wx-.1, t), wyc+lerp(yy*.75, yy, t), wz+zz*lerp(.9, 2.2, t))); strut(s, p(f, -.5), p(g, .5), .032, STEEL, n=5); strut(s, p(f, .5), p(f, -.5), .032, STEEL, n=5)
        for k, c_ in ((-.16, RUST), (0, STEEL), (.16, OCH)): cyl(s, (1.2, wyc+k, wz+.80), (2.4, wyc+k, wz+.52), .035, None, 6, PAINT, c_); cyl(s, (2.4, wyc+k, wz+.52), (wx-.6, wyc+k, wz+.46), .035, None, 6, PAINT, c_)
        # ---- solar wing: long hexagon, framed, with cell blankets on both faces
        hx = [(3.35, 0.), (1.75, 3.75), (-1.75, 3.75), (-3.35, 0.), (-1.75, -3.35), (1.75, -3.35)]; P = lambda q, f=1., d=0.: V((wx+d, wyc+q[0]*f, wz+q[1]*f)); T = .09
        for i in range(6):
            a, b = hx[i], hx[(i+1) % 6]
            for d in (T, -T):
                fc = [P((0, 0), 1, d), P(a, .97, d), P(b, .97, d)]; s.face(fc if (fc[1]-fc[0]).cross(fc[2]-fc[0]).x*d > 0 else fc[::-1], PAINT, (.10, .10, .11))
                N = 7                            # blanket: triangle sector filled with rows of cells
                for r in range(1, N):
                    f0, f1 = (r+.10)/N*.97, (r+.93)/N*.97; m = r+1
                    for k in range(m):
                        g0, g1 = (k+.06)/m, (k+.94)/m; L = lambda f, g: P((lerp(a[0], b[0], g)*f, lerp(a[1], b[1], g)*f), 1, d*1.12); fc = [L(f0, g0), L(f1, g0), L(f1, g1), L(f0, g1)]; nx = (fc[1]-fc[0]).cross(fc[2]-fc[0]).x
                        s.face(fc if nx*d > 0 else fc[::-1], SOLAR, shade(CELL, R.uniform(.75, 1.5)))
            e = P(b)-P(a); m_ = (P(a)+P(b))/2; u_ = e.normalized(); o_ = V((1, 0, 0)); w_ = o_.cross(u_)
            obox(s, m_-o_*.17, u_, w_, o_, e.length/2+.09, .13, .34, SKIN, FRAME, .03, True); r_ = P(a); u_ = (r_-P((0, 0))).normalized(); w_ = o_.cross(u_)
            obox(s, (r_+P((0, 0)))/2-o_*.15, u_, w_, o_, (r_-P((0, 0))).length/2, .065, .30, SKIN, FRAME, .02, True)
            for d in (.17, -.29): obox(s, P(a, .985, d), u_, w_, o_, .16, .16, .12, PAINT, YEL if i in (0, 3) else STEEL, .02, True)
        for d in (1, -1): cyl(s, (wx, wyc, wz), (wx+d*.30, wyc, wz), .78, .66, 24, SKIN, W_); cyl(s, (wx+d*.30, wyc, wz), (wx+d*.36, wyc, wz), .40, None, 20, PAINT, RED_); cyl(s, (wx+d*.36, wyc, wz), (wx+d*.40, wyc, wz), .16, None, 12, PAINT, FRAME)
        box(s, (wx, wyc+3.55, wz), (.16, .16, .30), GREEN if x > 0 else RED); box(s, (wx, wyc, wz+3.93), (.14, .3, .12), WHITE)
        # wing-tip gun pods, thrusters
        cyl(s, (wx, wyc+2.1, wz-2.1), (wx, wyc+3.6, wz-2.1), .13, .09, 10, MECH, GUN); cyl(s, (wx, wyc+3.6, wz-2.1), (wx, wyc+4.5, wz-2.1), .04, None, 8, PAINT, STEEL)
        for yy in (y-.8, y1-.75): quadrcs(s, (1.13*math.cos(.75), yy, CZ+1.13*math.sin(.75)), (math.cos(.75), 0, math.sin(.75)))
        # ---- landing legs, lunar style
        for yy, k in ((2.0, 1), (-3.1, -1)):
            foot = V((2.45, yy+k*.75, .0)); knee = V((1.30, yy, CZ-1.35 if k > 0 else CZ-1.30)); root_ = V((.72, yy, CZ-.95)); ank = foot+V((0, 0, .32))
            strut(s, root_, ank.lerp(root_, .42), .12, GOLD_, FOIL, 10); strut(s, ank.lerp(root_, .42), ank, .075, STEEL, PAINT, 10)
            for dy in (-.75, .75): strut(s, (.62, yy+dy, CZ-1.02), ank.lerp(root_, .34), .05, GOLD_, FOIL, 6)
            cyl(s, foot+V((0, 0, .06)), foot+V((0, 0, .15)), .42, .30, 18, FOIL, GOLD_); cyl(s, foot, foot+V((0, 0, .06)), .44, .42, 18, PAINT, FRAME); cyl(s, foot+V((0, 0, .15)), ank, .09, None, 8, PAINT, STEEL)
            box(s, ank.lerp(root_, .12)+V((.09, 0, -.18)), (.02, .10, .40), PAINT, RED_)          # remove-before-flight tag
    s.mat(M())
    # ---- crew ladder on the port side, high-gain dish, whip antennas
    for k in (-.2, .2): strut(s, (-1.95, 3.2+k, .1), (-1.28, 3.2+k, CZ-.75), .03, YEL, n=6)
    for i in range(10): t = (i+.5)/10; p = V((-1.95, 3.0, .1)).lerp(V((-1.28, 3.0, CZ-.75)), t); strut(s, p, p+V((0, .4, 0)), .022, YEL, n=6)
    d = V((.35, -.2, 1)).normalized(); o = V((.0, y1+.9, CZ+1.25)); strut(s, o, o+d*.55, .04, FRAME); a = d.orthogonal().normalized(); b = d.cross(a)
    for j, (r0, h0, r1, h1) in enumerate(((.03, 0, .30, .07), (.30, .07, .52, .22))):
        for i in range(18):
            q = lambda r, h, t, e=0: o+d*(.55+h+e)+(a*math.cos(t)+b*math.sin(t))*r; t0, t1 = 2*math.pi*i/18, 2*math.pi*(i+1)/18
            s.face([q(r0, h0, t0, .015), q(r1, h1, t0, .015), q(r1, h1, t1, .015), q(r0, h0, t1, .015)], PAINT, W_); s.face([q(r0, h0, t1), q(r1, h1, t1), q(r1, h1, t0), q(r0, h0, t0)], PAINT, W_)
    strut(s, o+d*.56, o+d*.86, .015, STEEL, n=5); strut(s, (-.45, 1.6, CZ+1.05), (-.62, 1.2, CZ+2.3), .018, STEEL, n=5, r1=.008); strut(s, (.45, 1.6, CZ+1.05), (.62, 1.2, CZ+2.0), .018, STEEL, n=5, r1=.008)
    # ---- name on the wings
    for sx in (1, -1): text(s, 'KESTREL', .44, (sx*5.16, -.35, CZ-2.0), (0, sx, 0), (0, 0, 1), PAINT, W_, 2)
    # ---- collision: body, wings, boosters, legs. You can walk under the pylons
    c = proto('FighterCol'); box(c, (0, -.6, CZ), (2.6, 11.2, 2.7)); [box(c, (sx*1.62, -1.6, CZ-1.02), (1., 6.6, 1.)) for sx in (1, -1)]
    for sx in (1, -1): box(c, (sx*4.95, -.35, CZ+.2), (.6, 6.9, 7.3)); [box(c, (sx*2.3, q, .9), (.7, .9, 1.8)) for q in (2.6, -3.7)]
    box(c, (-1.7, 3.2, 1.2), (.5, .5, 2.4)); return s, c
