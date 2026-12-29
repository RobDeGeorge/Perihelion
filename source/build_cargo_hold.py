"""The main cargo hold: 92 x 94 x 16 m above the main deck, with container wells sunk 8 m to deck 24. Same origin, axes and deck grid as the shell.
Writes interior_cargo.glb, interior_cargo_collider.glb and hall_cargo.json.   usage: python build_cargo_hold.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin
H = halls.HOLD; X, YA, YB, F, C, W_ = H['hx'], H['y0'], H['y1'], H['z0'], H['z1'], H['well']; X0, X1 = H['wx0'], H['wx1']; A0, S0, S1, B1 = H['wy']; WY = H['way_y']
RX0, RX1 = 14., 38.                                                                      # the ramp from the street (deck 23) to the hold floor
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); CONC = (.60, .60, .57); MOSS = (.16, .24, .15); WOOD = (.46, .28, .13); DRED = (.6, .05, .03)
sh, wl, pr = [Sec('Cargo_'+n) for n in ('Shell', 'Wells', 'Props')]; ITEMS = []; SOCK = []; R.seed(9)
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def tiles(s, x0, y0, x1, y1, z, c=CONC, sz=4., coll=True):
    nx, ny = max(1, round((x1-x0)/sz)), max(1, round((y1-y0)/sz)); dx, dy = (x1-x0)/nx, (y1-y0)/ny
    for i in range(nx):
        for j in range(ny): quad(s, x0+dx*i, y0+dy*j, x0+dx*(i+1), y0+dy*(j+1), z, FLOOR, shade(c, R.uniform(.92, 1.06)))
    coll and col.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
def paint(x0, y0, x1, y1, c=YEL, z=F, k=.008): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z+k, PAINT, c)
def hazard(s, a, b, n, z0, z1, off=.02, w=.6):
    """yellow and black band along a wall edge"""
    a, b, n = V(a), V(b), V(n); L = (b-a).length; m = max(1, round(L/w)); d = (b-a)/m
    for i in range(m): p, q = a+d*i+n*off, a+d*(i+1)+n*off; fc(s, [p+UP*z0, q+UP*z0, q+UP*z1, p+UP*z1], n, PAINT, YEL if i % 2 else BLK)

# ------------------------------------------------------------------ SHELL OF THE HOLD
tiles(sh, -X, YA, X, A0, F); tiles(sh, -X, B1, X, YB, F); tiles(sh, -X0, A0, X0, B1, F, shade(CONC, .85))
for sx in (-1, 1): tiles(sh, min(sx*X1, sx*X), A0, max(sx*X1, sx*X), B1, F); tiles(sh, min(sx*RX1, sx*X1), S0, max(sx*RX1, sx*X1), S1, F)
CH = 4.                                                                                  # the roof slopes in over the side walls
LV = [(F, .35, MECH, DARK), (F+1.0, .35, PAINT, YEL), (F+1.25, .1, HULL, shade(NAVY, 3.2)), (F+4.2, .1, HULL, CREAM), (F+8., .1, PAINT, ORANGE), (F+8.4, .1, HULL, shade(CREAM, .82)), (C-CH, .1, HULL, shade(STEEL, .8)), (C, .1, HULL, GREY)]
def wallrun(o, t, n, L, m, gable):
    o, t, n = V(o), V(t), V(n); w = L/m
    for i in range(m):
        k = R.uniform(.93, 1.05)
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            if z0 >= C-CH and not gable: continue
            cl = lambda u, z: max(z-(C-CH), min(L-(z-(C-CH)), u)) if z > C-CH else u
            p = [o+t*cl(u, z)+n*d0+UP*z for u, z in ((i*w, z0), ((i+1)*w, z0), ((i+1)*w, z1), (i*w, z1))]; fc(sh, p, n, mat, shade(c, k))
            if d0 > d1: fc(sh, [o+t*u+n*d+UP*z1 for u, d in ((i*w, d0), ((i+1)*w, d0), ((i+1)*w, d1), (i*w, d1))], UP, mat, c)
        for z in (6.4, 9.6, 13.):
            if R.random() < .55: a = V([abs(q) for q in t]); b = V([abs(q) for q in n]); box(sh, o+t*(i+R.uniform(.35, .65))*w+n*.16+UP*z, a*R.uniform(1.6, 3.2)+b*.16+UP*R.uniform(1., 1.8), HULL, shade(CREAM, R.uniform(.6, .9)), .05)
    fc(sh, [o, o+t*.01, o+t*.01+UP*.01, o+UP*.01], n, HULL, OFF); e = o+t*L; fc(col, [o+UP*(F-.1), e+UP*(F-.1), e+UP*(F+7), o+UP*(F+7)], n, HULL, OFF)
NB = 10; BAYS = [YA+(YB-YA)*i/NB for i in range(NB+1)]
for sx in (-1, 1): wallrun((sx*X, YA, 0), (0, 1, 0), (-sx, 0, 0), YB-YA, NB, False)
wallrun((-X, YA, 0), (1, 0, 0), (0, 1, 0), 2*X, 10, True); wallrun((-X, YB, 0), (1, 0, 0), (0, -1, 0), 2*X, 10, True)
for a, b in zip(BAYS, BAYS[1:]):                                                         # sloping roof edges and roof panels, lamps between the trusses
    for sx in (-1, 1): fc(sh, [(sx*X, a, C-CH), (sx*X, b, C-CH), (sx*(X-CH), b, C), (sx*(X-CH), a, C)], (-sx, 0, -1), HULL, shade(STEEL, R.uniform(.6, .75)))
    for i in range(10): x = -(X-CH)+8.4*i; fc(sh, [(x, a, C), (x+8.4, a, C), (x+8.4, b, C), (x, b, C)], (0, 0, -1), HULL if i % 3 else MECH, shade(STEEL, R.uniform(.45, .62)))
    m = (a+b)/2
    for x in (-34, -23, -12, 0, 12, 23, 34): box(sh, (x, m, C-.5), (1.3, 5.6, .5), HULL, DARK, .1); box(sh, (x, m, C-.79), (.9, 5.1, .1), BAY)
for i, y in enumerate(BAYS[1:-1]):                                                       # portal frames
    for sx in (-1, 1):
        solid(sh, (sx*X, y-.5, F), (sx*(X-1.1), y+.5, C-CH+.4), HULL, GREY, .08); box(sh, (sx*(X-1.13), y, F+1.7), (.06, .7, 2.6), PAINT, YEL); box(sh, (sx*(X-1.17), y, F+1.7), (.03, .16, 2.4), PAINT, BLK); box(sh, (sx*(X-1.14), y, 12.6), (.08, .2, 3), BAY)
        p, q = V((sx*(X-.6), y, C-CH)), V((sx*(X-CH-.4), y, C-.6)); cyl(sh, p, q, .55, None, 6, HULL, GREY)
        label(sh, 'ABCDEFGHI'[i]+str(1 if sx > 0 else 2), 1.5, (sx*(X-.12), y+3.4, 10.4), (0, -sx, 0), NAVY)
    for z in (C-.4, C-2.2): box(sh, (0, y, z), (2*(X-CH), .5, .32), HULL, GREY)
    for k in range(28): a, b = -42+3*k, -39+3*k; cyl(sh, (a, y, C-2.1 if k % 2 else C-.5), (b, y, C-.5 if k % 2 else C-2.1), .1, None, 5, HULL, GREY, False)
    if y < S0-1 or y > S1+1:
        for sx in (-1, 1): solid(sh, (sx*(X0+.02), y-.3, F), (sx*(X0-.6), y+.3, C-2.3), HULL, shade(NAVY, 3.2), .05); box(sh, (sx*(X0-.29), y, F+1.), (.66, .68, 1.6), PAINT, YEL); [box(sh, (sx*(X0-.29), y, F+.5+.5*q), (.68, .70, .18), PAINT, BLK) for q in range(3)]
for x, r, c in ((-39, .5, ORANGE), (39, .5, (.1, .3, .32)), (-37.6, .3, CREAM), (37.6, .3, CREAM), (-1.4, .4, STEEL), (1.4, .4, STEEL)): cyl(sh, (x, YA, C-2.8), (x, YB, C-2.8), r, None, 12, HULL, c, False); [cyl(sh, (x, y-.1, C-2.8), (x, y+.1, C-2.8), r*1.15, None, 12, MECH, STEEL) for y in BAYS[1:-1]]

# ------------------------------------------------------------------ WELLS, STREET, RAMP
rampz = lambda x: 0. if x <= RX0 else min(F, F*(x-RX0)/(RX1-RX0))
for sx in (-1, 1):
    B_ = lambda a, b: (min(sx*a, sx*b), max(sx*a, sx*b)); (x0, x1) = B_(X0, X1); n = V((-sx, 0, 0))
    for a, b in ((A0, S0), (S1, B1)): tiles(wl, x0, a, x1, b, W_, shade(CONC, .62), 4.)
    u0, u1 = B_(X0, RX0); tiles(wl, u0, S0, u1, S1, W_, shade(CONC, .5), 4.)
    def pit(a, b, nn, z0=W_, z1=F, hz=True):
        """retaining wall with ribs"""
        a, b = V(a), V(b); m = max(1, round((b-a).length/4)); d = (b-a)/m; nn = V(nn)
        for i in range(m): p, q = a+d*i, a+d*(i+1); t = R.uniform(.9, 1.05); zm = min(z1, z0+4.); fc(wl, [p+UP*z0, q+UP*z0, q+UP*zm, p+UP*zm], nn, HULL, shade(NAVY, 2.6*t)); zm < z1 and fc(wl, [p+UP*zm, q+UP*zm, q+UP*z1, p+UP*z1], nn, HULL, shade(CREAM, .75*t))
        for i in range(m+1): p = a+d*i+nn*.08; e = V([abs(q) for q in (b-a).normalized()])*.3+V([abs(q) for q in nn])*.16; box(wl, p+UP*((z0+z1-.3)/2), e+UP*(z1-.3-z0), HULL, GREY)
        hz and hazard(wl, a, b, nn, z1-.3, z1, .17); hz and fc(wl, [a+UP*z1, b+UP*z1, b+nn*.17+UP*z1, a+nn*.17+UP*z1], UP, PAINT, YEL); fc(col, [a+UP*z0, b+UP*z0, b+UP*z1, a+UP*z1], nn, HULL, OFF)
    pit((sx*X0, A0, 0), (sx*X0, S0, 0), -n); pit((sx*X0, S1, 0), (sx*X0, B1, 0), -n); pit((sx*X0, S0, 0), (sx*X0, S1, 0), -n, W_, -.3, False)
    pit((sx*X1, A0, 0), (sx*X1, S0, 0), n); pit((sx*X1, S1, 0), (sx*X1, B1, 0), n); pit((sx*X0, A0, 0), (sx*X1, A0, 0), (0, 1, 0)); pit((sx*X0, B1, 0), (sx*X1, B1, 0), (0, -1, 0))
    # wall over the street with the doorway from the main corridor
    for a, b, z0, z1 in ((S0, WY-.96, 0, F), (WY+.96, S1, 0, F), (WY-.96, WY+.96, 2.6, F)): fc(wl, [(sx*X0, a, z0), (sx*X0, b, z0), (sx*X0, b, z1), (sx*X0, a, z1)], -n, HULL, shade(CREAM, .9), True)
    hazard(wl, (sx*X0, S0, 0), (sx*X0, S1, 0), -n, F-.3, F); fc(wl, [(sx*(X0+e), y, F) for e, y in ((0, S0), (.02, S0), (.02, S1), (0, S1))], UP, PAINT, YEL)
    d0, d1 = B_(X0-.32, X0+.02); quad(wl, d0, WY-.96, d1, WY+.96, 0, FLOOR, STEEL); col.face([(d0, WY-.96, 0), (d1, WY-.96, 0), (d1, WY+.96, 0), (d0, WY+.96, 0)])
    for a, b, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(wl, (sx*(X0+.0), WY+(a+b)/2, (z0+z1)/2), (.5, b-a, z1-z0), PAINT, OCH)
    box(wl, (sx*(X0+.1), WY, 3.28), (.2, 3.4, .56), PAINT, NAVY); label(wl, 'WAY OUT  MAIN CORRIDOR', .2, (sx*(X0+.21), WY, 3.28), (0, sx, 0), WHT); box(wl, (sx*(X0+.16), WY-1.9, 3.28), (.12, .12, .5), GREEN)
    label(wl, 'DECK 23', .5, (sx*(X0+.02), WY+2.7, 1.9), (0, sx, 0), NAVY)
    # street slab on columns, ramp on a solid base
    tiles(wl, u0, S0, u1, S1, 0., shade(CONC, .8)); fc(wl, [(u0, S0, -.4), (u1, S0, -.4), (u1, S1, -.4), (u0, S1, -.4)], (0, 0, -1), HULL, shade(STEEL, .7), True)
    for y, ny in ((S0, -1), (S1, 1)):
        fc(wl, [(sx*X0, y, -.4), (sx*RX0, y, -.4), (sx*RX0, y, 0), (sx*X0, y, 0)], (0, ny, 0), HULL, GREY, True); hazard(wl, (sx*X0, y, 0), (sx*RX0, y, 0), (0, ny, 0), -.36, -.04, .01)
        for x in (6.9, 10.4): solid(wl, (sx*x-.25, y-ny*.6-.25, W_), (sx*x+.25, y-ny*.6+.25, -.4), HULL, shade(NAVY, 3.2), .04); box(wl, (sx*x, y-ny*.6, W_+1.2), (.54, .54, 1.2), PAINT, YEL)
        for i in range(6):                                                               # ramp sides with a parapet
            a, b = RX0+4*i, RX0+4*(i+1); za, zb = rampz(a), rampz(b); m = lambda x, yy, z: (sx*x, yy, z); yo, yi = y+ny*.0, y-ny*.3
            fc(wl, [m(a, yo, W_), m(b, yo, W_), m(b, yo, zb+.9), m(a, yo, za+.9)], (0, ny, 0), HULL, shade(CREAM, .7*R.uniform(.92, 1.05)), True); fc(wl, [m(a, yi, za), m(b, yi, zb), m(b, yi, zb+.9), m(a, yi, za+.9)], (0, -ny, 0), PAINT, ORANGE if i % 2 else WHT, True)
            fc(wl, [m(a, yi, za+.9), m(b, yi, zb+.9), m(b, yo, zb+.9), m(a, yo, za+.9)], UP, PAINT, YEL, True); box(wl, (sx*(a+2), y+ny*.05, W_+1.9), (.3, .12, 3.8), HULL, GREY)
        for x, z in ((RX0, 0), (RX1, F)): fc(wl, [(sx*x, y, z), (sx*x, y-ny*.3, z), (sx*x, y-ny*.3, z+.9), (sx*x, y, z+.9)], (-sx if z == 0 else sx, 0, 0), PAINT, YEL, True)
    for i in range(6): a, b = RX0+4*i, RX0+4*(i+1); [fc(wl, [(sx*a, y, rampz(a)), (sx*b, y, rampz(b)), (sx*b, y+2, rampz(b)), (sx*a, y+2, rampz(a))], UP, FLOOR, shade(CONC, R.uniform(.7, .85))) for y in (S0, S0+2, S0+4, S0+6)]; fc(col, [(sx*a, S0, rampz(a)), (sx*b, S0, rampz(b)), (sx*b, S1, rampz(b)), (sx*a, S1, rampz(a))], UP, HULL, OFF)
    for i in range(11): x = RX0+1.2+2*i; [fc(wl, [(sx*(x+q), WY+k*1.7, rampz(x+q)+.012) for q, k in ((0, -1), (.5, -1), (1.3, 0), (.8, 0))], UP, PAINT, YEL), fc(wl, [(sx*(x+q), WY+k*1.7, rampz(x+q)+.012) for q, k in ((0, 1), (.5, 1), (1.3, 0), (.8, 0))], UP, PAINT, YEL)]
    fc(wl, [(sx*RX0, S0, W_), (sx*RX0, S1, W_), (sx*RX0, S1, -.4), (sx*RX0, S0, -.4)], n, HULL, shade(NAVY, 2.8), True); label(wl, 'MIND YOUR HEAD, PRIYA', .4, (sx*(RX0-.02), WY, W_+2.2), (0, -sx, 0), YEL)
    for x in (6, 12): box(wl, (sx*x, WY, -.47), (.5, 5, .12), WHITE)
    # stairs: up to the hold floor, down to the wells
    s0, s1 = B_(4.75, 6.05); flight(wl, s0, s1, S0, S0-6.4, 0, F); c0, c1 = B_(X0, 6.05); solid(wl, (c0, S0-8, F-.25), (c1, S0-6.4, F), HULL, GREY); quad(wl, c0, S0-8, c1, S0-6.4, F+.006, FLOOR, STEEL)
    rail(wl, (sx*X0, S0-8, F), (sx*6.05, S0-8, F)); rail(wl, (sx*6.05, S0-8, F), (sx*6.05, S0-6.4, F)); rail(wl, (sx*X0, S0-6.4, F), (sx*4.75, S0-6.4, F)); flight(wl, s0, s1, S1, S1+6.4, 0, W_)
    # rails
    x_ = lambda x, a, b, z=F: rail(wl, (sx*x, a, z), (sx*x, b, z)); y_ = lambda y, a, b, z=F: rail(wl, (sx*a, y, z), (sx*b, y, z))
    x_(X0-.08, A0, S0-8); x_(X0-.08, S0-6.4, B1); x_(X1+.08, A0, S0); x_(X1+.08, S1, B1); y_(A0-.08, X0, X1); y_(B1+.08, X0, X1)
    for y in (S0+.08, S1-.08): y_(y, X0, 4.75, 0); y_(y, 6.05, RX0, 0)
    for y in (S0-.08, S1+.08): y_(y, RX1, X1)

# ------------------------------------------------------------------ CONTAINERS, 12.0 x 2.44 x 2.59 m
CW, CL, CHT, PX = 2.44, 12., 2.59, 2.6
def container(name, c, t, dark=1., open_=False, flip=False, long=''):
    """doors at -y. Corrugated sides, corner posts and castings, lock rods"""
    s = proto(name); c = shade(c, dark); w, l, h = CW/2, CL/2, CHT; N = 20; e = .16; q0, q1 = e, h-e; dd = shade(c, .8); wh = shade(WHT, dark)
    for sg in (-1, 1):
        u = lambda y, d, z: (sg*(w-d), y, z); a0 = -l+.2; st = (2*l-.4)/N
        for i in range(N):
            y = a0+i*st; pts = ((0, .03), (.3, .03), (.42, .075), (.88, .075), (1, .03))
            for (p, d), (q, k) in zip(pts, pts[1:]): fc(s, [u(y+p*st, d, q0), u(y+q*st, k, q0), u(y+q*st, k, q1), u(y+p*st, d, q1)], (sg, 0, 0), PAINT, c if d == k == .03 else shade(c, .86) if d == k else shade(c, .7))
        for z in (0, h-e): box(s, (sg*(w-.05), 0, z+e/2), (.1, 2*l-.3, e), PAINT, dd)
        for y in (-l+.1, l-.1): box(s, (sg*(w-.1), y, h/2), (.2, .2, h-.36), PAINT, dd); [box(s, (sg*(w-.09), y, z), (.19, .21, .18), PAINT, shade(STEEL, .7*dark)) for z in (.09, h-.09)]
        if t and not open_: o = (sg*(w-.022), 0 if not long else 1, h*.56); box(s, (sg*(w-.034), o[1], o[2]), (.02, min(9, .62*len(long or t)+.8), 1.1), PAINT, dd); text(s, long or t, .8, o, (0, sg*(-1 if flip else 1), 0), (0, 0, -1 if flip else 1), PAINT, wh, 2)
    quad(s, -w+.05, -l+.15, w-.05, l-.15, h-.03, PAINT, shade(c, .75)); s.face([(-w+.05, l-.15, .06), (w-.05, l-.15, .06), (w-.05, -l+.15, .06), (-w+.05, -l+.15, .06)], PAINT, BLK)
    for sg in ((1,) if open_ else (-1, 1)):
        y = sg*(l-.05); fc(s, [(-w+.2, y, e), (w-.2, y, e), (w-.2, y, h-e), (-w+.2, y, h-e)], (0, sg, 0), PAINT, c)
        for z in (e/2, h-e/2): box(s, (0, sg*(l-.06), z), (CW-.4, .12, e), PAINT, dd)
        if sg < 0:
            box(s, (0, -l+.045, h/2), (.05, .03, h-.34), PAINT, BLK)
            for x in (-.72, -.3, .3, .72): cyl(s, (x, -l+.015, .1), (x, -l+.015, h-.1), .025, None, 5, PAINT, shade(STEEL, dark), False); box(s, (x+(.12 if x < 0 else -.12), -l+.01, 1.05), (.3, .03, .05), PAINT, shade(STEEL, dark))
            text(s, t, min(.3, 1.9/max(4, len(t))*1.35), (0, -l+.02, 1.75), (-1 if flip else 1, 0, 0), (0, 0, -1 if flip else 1), PAINT, wh, 2)
        else: [box(s, (x, l-.04, h/2), (.12, .05, h-.4), PAINT, shade(c, .7)) for x in (-.7, 0, .7)]
    if open_:
        for x, z, sx_, sz in ((0, 0, 1, 0),): fc(s, [(-w+.1, -l, .08), (w-.1, -l, .08), (w-.1, l-.1, .08), (-w+.1, l-.1, .08)], UP, PAINT, shade(WOOD, .9))
        fc(s, [(-w+.1, -l, h-.1), (w-.1, -l, h-.1), (w-.1, l-.1, h-.1), (-w+.1, l-.1, h-.1)], (0, 0, -1), PAINT, dd); fc(s, [(-w+.1, l-.1, .08), (w-.1, l-.1, .08), (w-.1, l-.1, h-.1), (-w+.1, l-.1, h-.1)], (0, -1, 0), PAINT, shade(c, .9))
        for sg in (-1, 1): fc(s, [(sg*(w-.1), -l, .08), (sg*(w-.1), l-.1, .08), (sg*(w-.1), l-.1, h-.1), (sg*(w-.1), -l, h-.1)], (-sg, 0, 0), PAINT, shade(c, .9))
        for z in (e/2, h-e/2): box(s, (0, -l+.05, z), (CW-.4, .1, e), PAINT, dd)
    return s
KIND = [('TEA', (.10, .30, .20), 'OLD EARTH TEA CO.'), ('KESTREL', (.62, .16, .05), 'KESTREL PARTS'), ('BEANS', (.12, .24, .42), 'BEANS'), ('SOCKS, LEFT', (.66, .40, .07), 'SOCKS, LEFT'), ('SOCKS, RIGHT', (.66, .40, .07), 'SOCKS, RIGHT'), ('GRAVITY', (.50, .50, .48), 'SPARE GRAVITY'),
        ('CHAIRS', (.08, .28, .31), 'CHAIRS, 2,000'), ('NOT SNACKS', (.42, .09, .10), 'NOT SNACKS'), ('THIS WAY UP', (.70, .66, .55), 'THIS WAY UP'), ('PERIHELION', (.13, .16, .21), 'ISV PERIHELION')]
BOX = {}
def cont(k, dark): 
    key = (k, dark); t, c, long = KIND[k]
    if key not in BOX: BOX[key] = container(f'Container{k}{"L" if dark else ""}', c, t, .62 if dark else 1., False, t == 'THIS WAY UP', long)
    return BOX[key]
ROW = lambda i: X0+2.6+PX*(i-.5); cnt = 0
YS = {0: ((A0+.8+6, 0), (S0-1.2-6, 1)), 1: ((S1+1.2+6, 0), (B1-.8-6, 1))}                # middle of the two lengths in the aft and forward wells
DEN, EYES = (-1, 0, 3, 1), (1, 1, 6, 1)                                                  # side, well, row, length of the two special ones
def stack(side, w, i, l, y):
    if i in (5, 10): return 0
    r = random.Random(side*1000+w*200+i*10+l); near = abs(y-WY) < 12; h = r.choice((3, 3, 4, 4, 5) if not near else (2, 3, 4, 4, 5)); return h if i < 11 else r.choice((2, 3, 3, 4))
for side in (-1, 1):
    for w in (0, 1):
        for i in range(1, 14):
            for y, l in YS[w]:
                h = stack(side, w, i, l, y); x = side*ROW(i); key = (side, w, i, l)
                if not h: continue
                b = 1 if key in (DEN, EYES) else 0; r = random.Random(hash(key) & 0xffff)
                for z in range(b, h):
                    k = r.randrange(len(KIND)); street = -1 if w == 0 else 1; turn = r.random() < .25; face = (w == 0) != turn     # most doors look at the street
                    cnt += 1; ITEMS.append((f'Box_{cnt:03d}', cont(k, z < 3), M.Translation((x, y, W_+z*2.6)) @ M.Rotation(math.pi if face else 0, 4, 'Z')))
                if b == 0: box(col, (x, y, W_+h*1.3), (CW, CL, h*2.6))
                else: box(col, (x, y, W_+2.6+(h-1)*1.3), (CW, CL, (h-1)*2.6)); [box(col, (x+k_*(CW/2-.05), y, W_+1.3), (.1, CL, 2.6)) for k_ in (-1, 1)]
        for yy in (YS[w][0][0]-6.35, YS[w][0][0]+6.35, YS[w][1][0]-6.35, YS[w][1][0]+6.35):   # cell guides at the edge of the wells
            for i in range(14):
                if i in (4, 5, 9, 10): continue
                x = side*(X0+2.6+PX*i); box(wl, (x, yy, 0), (.14, .14, 8), PAINT, YEL); box(wl, (x, yy, F+.2), (.3, .3, .4), PAINT, ORANGE)
# the unofficial staff room
sd, w, i, l = DEN; x, y = sd*ROW(i), YS[w][l][0]; y0 = y-6; Z = W_+.08; k = ITEMS; ITEMS.append(('Box_Den', container('ContainerDen', (.16, .24, .15), '', .8, True), M.Translation((x, y, W_))))
fc(col, [(x-1.1, y0, Z), (x+1.1, y0, Z), (x+1.1, y+6, Z), (x-1.1, y+6, Z)], UP, HULL, OFF); box(col, (x, y+5.9, W_+1.3), (2.4, .1, 2.6))
for sg in (-1, 1): solid(pr, (x+sg*1.24, y0-1.1, W_+.1), (x+sg*1.17, y0, W_+2.5), PAINT, (.16, .24, .15))          # doors, folded open
quad(pr, x-.8, y0+1.2, x+.8, y+3.6, Z+.012, CLOTH, (.42, .08, .10)); quad(pr, x-.68, y0+1.35, x+.68, y+3.45, Z+.018, CLOTH, (.62, .46, .24))
solid(pr, (x-1.05, y0+1.6, Z), (x-.35, y0+4.4, Z+.42), CLOTH, (.30, .15, .08), .06); solid(pr, (x-1.1, y0+1.5, Z+.3), (x-.85, y0+4.5, Z+.9), CLOTH, (.34, .17, .09), .06, False); [box(pr, (x-.68, y0+2.1+.9*q, Z+.5), (.6, .84, .16), CLOTH, (.38, .20, .11), .05) for q in range(3)]; box(pr, (x-.78, y0+4.0, Z+.72), (.16, .5, .4), CLOTH, ORANGE, .05)
solid(pr, (x+.4, y0+2.4, Z), (x+.95, y0+3.6, Z+.45), PAINT, WOOD, .02); [cabin.mug(pr, x+.6+.1*(q % 2), y0+2.6+.22*q, Z+.45, c) for q, c in enumerate((ORANGE, WHT, YEL, DRED))]
display(pr, 'film', (x, y+5.86, Z+1.4), (1, 0, 0), UP, 1.7, 1.0, 5, .05); solid(pr, (x-1.0, y+4.7, Z), (x-.5, y+5.7, Z+1.0), PAINT, WHT, .04); label(pr, 'COLD', .16, (x-.49, y+5.2, Z+.75), (0, 1, 0), NAVY)
for q in range(4): cyl(pr, (x+.8, y+4.3+.32*q, Z), (x+.8, y+4.3+.32*q, Z+.7), .13, None, 10, PAINT, (ORANGE, YEL, ORANGE, DRED)[q])
for q in range(24): p = V((x+(-1 if (q//2) % 2 else 1)*(1.08-(q % 2)*.5), y0+.4+.47*q, Z+2.36-.12*(q % 2))); box(pr, p, (.05, .05, .07), (EMBER, FLAME, BAY)[q % 3])
box(pr, (x, y0-.03, W_+2.3), (2.0, .05, .3), PAINT, BLK); label(pr, 'NOT A STAFF ROOM', .17, (x, y0-.06, W_+2.3), (1, 0, 0), YEL); SOCK += [('Light_Room_Den', (x, y0+3, Z+2.1))]
# the one with something in it
sd, w, i, l = EYES; x, y = sd*ROW(i), YS[w][l][0]; ITEMS.append(('Box_Eyes', container('ContainerEyes', (.50, .50, .48), '', .7, True), M.Translation((x, y, W_)))); y0 = y-6
solid(pr, (x-1.2, y0-.02, W_+.1), (x+.62, y0+.04, W_+2.5), PAINT, (.36, .36, .34)); solid(pr, (x+1.17, y0-1.1, W_+.1), (x+1.24, y0, W_+2.5), PAINT, (.36, .36, .34)); fc(pr, [(x+.62, y0+.3, W_+.1), (x+1.12, y0+.3, W_+.1), (x+1.12, y0+.3, W_+2.45), (x+.62, y0+.3, W_+2.45)], (0, -1, 0), PAINT, (.004, .004, .005), True)
for q in (-.09, .09): lathe(pr, (x+.86+q, y0+.27, W_+.72), [(0, -.035), (.035, 0), (0, .035)], 8, RED, OFF, False)
for q in range(4): fc(pr, [(x-.7+.14*q, y0-.026, W_+1.9), (x-.66+.14*q, y0-.026, W_+1.9), (x-.42+.14*q, y0-.026, W_+1.05), (x-.44+.14*q, y0-.026, W_+1.05)], (0, -1, 0), PAINT, (.8, .8, .78))
box(pr, (x-.45, y0-.05, W_+2.2), (1.3, .04, .36), PAINT, YEL); label(pr, 'DO NOT FEED IT', .13, (x-.45, y0-.075, W_+2.27), (1, 0, 0), BLK); label(pr, 'WHO KEEPS FEEDING IT', .08, (x-.45, y0-.075, W_+2.1), (1, 0, 0), DRED)
lathe(pr, (x+.3, y0-.6, W_), [(.13, 0), (.17, .07), (.15, .07), (.1, .02), (0, .02)], 14, PAINT, DRED); lathe(pr, (x+.3, y0-.6, W_+.02), [(.12, 0), (.1, .06), (0, .08)], 10, PAINT, (.3, .16, .07))

# ------------------------------------------------------------------ CRANES
RZ = 15.2
for sx in (-1, 1):
    for x in (X-2.0, X0+.35): box(sh, (sx*x, (YA+YB)/2, RZ), (.6, YB-YA, 1.0), HULL, ORANGE); box(sh, (sx*x, (YA+YB)/2, RZ+.56), (.14, YB-YA, .12), MECH, STEEL)
    for y in BAYS[1:-1]: box(sh, (sx*(X-1.4), y, RZ-.2), (1.4, .6, 1.2), HULL, GREY, .06)
    cy = WY if sx > 0 else 335.; xa, xb = X0+.35, X-2.0; mid = (xa+xb)/2
    for d in (-1.5, 1.5): box(sh, (sx*mid, cy+d, RZ+1.5), (xb-xa, .7, 1.5), HULL, YEL, .05); [box(sh, (sx*(xa+2+3.2*q), cy+d+math.copysign(.36, d), RZ+1.5), (.8, .03, 1.1), PAINT, BLK) for q in range(11)]
    for x in (xa, xb): box(sh, (sx*x, cy, RZ+.95), (1.1, 5.2, .8), HULL, YEL, .08)
    label(sh, 'CRANE 1  40 T' if sx > 0 else 'CRANE 2  40 T, ISH', .9, (sx*mid, cy-1.89, RZ+1.5), (1, 0, 0), BLK); label(sh, 'CRANE 1  40 T' if sx > 0 else 'CRANE 2  40 T, ISH', .9, (sx*mid, cy+1.89, RZ+1.5), (-1, 0, 0), BLK)
    tx = sx*(24 if sx > 0 else 15); box(sh, (tx, cy, RZ+2.55), (3.6, 4.2, .6), HULL, DARK, .08); cyl(sh, (tx-1.1, cy, RZ+3.2), (tx+1.1, cy, RZ+3.2), .5, None, 16, MECH, STEEL); solid(sh, (tx+sx*2-.9, cy-3.6, RZ-1.4), (tx+sx*2+.9, cy-2.0, RZ+.7), HULL, CREAM, .08, False); box(sh, (tx+sx*2, cy-3.62, RZ-.3), (1.5, .04, 1.0), PAINT, (.05, .12, .16)); box(sh, (tx+sx*2, cy-2.8, RZ+1.), (.3, .3, .7), HULL, DARK)
    hang = proto(f'Load{sx}'); drop = 6.4 if sx > 0 else 4.2
    for a in (-1, 1):
        for b in (-1, 1): cyl(hang, (a*.7, b*1.1, 0), (a*.9, b*4.6, -drop+.3), .035, None, 5, PAINT, BLK, False)
    box(hang, (0, 0, -drop), (.7, 11.4, .4), PAINT, YEL, .04); [box(hang, (0, a*5.7, -drop), (2.4, .5, .34), PAINT, YEL, .04) for a in (-1, 1)]; [box(hang, (a*1.12, b*5.75, -drop-.2), (.16, .22, .3), PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)]; box(hang, (0, 0, -drop+.45), (1.4, 1.6, .6), PAINT, DARK, .05); [box(hang, (.72*a, .5, -drop+.5), (.05, .12, .12), GREEN) for a in (-1, 1)]
    base = M.Translation((tx, cy, RZ+2.2)) @ M.Rotation(math.pi/2 if sx > 0 else 0, 4, 'Z'); ITEMS.append((f'Swing_Y_4_1_Load{1 if sx > 0 else 2}', hang, base))
    if sx > 0:
        q = container('ContainerHung', (.66, .40, .07), 'FRAGILE', 1., False, False, 'FRAGILE, PROBABLY'); hang.v += [v+V((0, 0, -drop-CHT-.3)) for v in q.v]; b = len(hang.v)-len(q.v); hang.f += [[b+j for j in f] for f in q.f]; hang.m += q.m; hang.c += q.c; hang.s += q.s

# ------------------------------------------------------------------ APRON: freight lift, dispatch, lost property
lx0, lx1, ly0, ly1 = 16., 30., 268., 278.
quad(pr, lx0, ly0, lx1, ly1, F+.01, MECH, GUN); hz_ = .5
for a, b, c, d in ((lx0, ly0, lx1, ly0+hz_), (lx0, ly1-hz_, lx1, ly1), (lx0, ly0, lx0+hz_, ly1), (lx1-hz_, ly0, lx1, ly1)):
    n = round(max(b*0+c-a, d-b)/1.0); long_x = c-a > d-b
    for q in range(n): (paint(a+(c-a)*q/n, b, a+(c-a)*(q+1)/n, d, YEL if q % 2 else BLK, F, .016) if long_x else paint(a, b+(d-b)*q/n, c, b+(d-b)*(q+1)/n, YEL if q % 2 else BLK, F, .016))
text(pr, 'FREIGHT LIFT', 1.4, (23, 273.6, F+.02), (-1, 0, 0), (0, -1, 0), PAINT, YEL, 2); text(pr, 'TO VEHICLE HOLD.  DO NOT DANCE', .55, (23, 271.8, F+.02), (-1, 0, 0), (0, -1, 0), PAINT, YEL, 2)
for x in (lx0-.4, lx1+.4):
    for y in (ly0+.3, ly1-.3): solid(pr, (x-.3, y-.3, F), (x+.3, y+.3, F+7.5), HULL, ORANGE, .05); box(pr, (x+(.32 if x < 23 else -.32), y, F+3.7), (.06, .2, 7), MECH, STEEL); box(pr, (x, y, F+7.65), (.3, .3, .3), RED)
    box(pr, (x, 273, F+7.2), (.5, 9.4, .5), HULL, ORANGE, .05); rail(pr, (x, ly0+.6, F), (x, ly1-.6, F))
box(pr, (23, ly0+.3, F+7.2), (14.8, .5, .5), HULL, ORANGE, .05); box(pr, (23, ly0+.3, F+6.3), (9, .16, 1.2), PAINT, NAVY); text(pr, 'FREIGHT LIFT', .75, (23, ly0+.4, F+6.3), (-1, 0, 0), UP, PAINT, WHT, 2)
solid(pr, (31.6, 278.1, F), (32.2, 278.6, F+1.3), HULL, YEL, .04); display(pr, 'jobs', (31.9, 278.62, F+1.55), (-1, 0, 0), (0, -.3, .95), .7, .45, 6, .04); label(pr, 'DOWN IS THE ONE THAT ISN\'T UP', .07, (31.9, 278.615, F+1.0), (-1, 0, 0), BLK)
# dispatch office
ox0, ox1, oy0, oy1, oz = -34., -19., YA+.12, YA+6.5, F+3.1
quad(pr, ox0, oy0, ox1, oy1, F+.012, CLOTH, shade(NAVY, 2.)); solid(pr, (ox0-.2, oy0, oz), (ox1+.2, oy1+.4, oz+.3), HULL, shade(NAVY, 3.2), .06)
for x in (ox0, ox1): solid(pr, (x-.08, oy0, F), (x+.08, oy1, oz), HULL, CREAM); label(pr, 'DISPATCH', .7, (x+(.1 if x > -25 else -.1), oy0+3.2, F+2.2), (0, 1 if x > -25 else -1, 0), NAVY)
for a, b in ((ox0, -26.2), (-24.6, ox1)):
    solid(pr, (a, oy1-.12, F), (b, oy1, F+1.0), HULL, CREAM); solid(pr, (a, oy1-.12, F+2.5), (b, oy1, oz), HULL, CREAM); n = round((b-a)/2)
    for q in range(n+1): box(pr, (a+(b-a)*q/n, oy1-.06, F+1.75), (.1, .16, 1.5), PAINT, ORANGE)
    for sg in (1, -1): fc(pr, [(a, oy1-.06+.01*sg, F+1), (b, oy1-.06+.01*sg, F+1), (b, oy1-.06+.01*sg, F+2.5), (a, oy1-.06+.01*sg, F+2.5)], (0, sg, 0), GLASS, OFF)
    for sg, yy in ((1, oy1), (-1, oy1-.12)): fc(col, [(a, yy, F+1), (b, yy, F+1), (b, yy, F+2.5), (a, yy, F+2.5)], (0, sg, 0), HULL, OFF)
box(pr, (-25.4, oy1-.06, F+2.8), (1.6, .14, .6), PAINT, ORANGE); text(pr, 'KNOCK OR SHOUT', .15, (-25.4, oy1+.02, F+2.8), (-1, 0, 0), UP, PAINT, WHT, 2)
box(pr, (-26.5, oy1+.05, oz+.95), (11, .2, 1.1), PAINT, NAVY); text(pr, 'CARGO DISPATCH', .8, (-26.5, oy1+.16, oz+.95), (-1, 0, 0), UP, PAINT, WHT, 2)
for a, b, names in ((-33.6, -27.0, ('stock', 'tally', 'queue')), (-23.9, -19.4, ('order', 'todo'))):
    solid(pr, (a, oy1-1.05, F), (b, oy1-.25, F+.76), HULL, DARK, .03); box(pr, ((a+b)/2, oy1-.68, F+.78), (b-a+.1, .95, .05), PAINT, WOOD)
    for q, n in enumerate(names): x = a+(b-a)*(q+.5)/len(names); display(pr, n, (x, oy1-.42, F+1.14), (1, 0, 0), (0, .2, .98), .9, .5, 7, .04); keys(pr, (x, oy1-.88, F+.81), (1, 0, 0), (0, 1, 0), .7, .2, 12, 4, .1); cyl(pr, (x, oy1-1.8, F), (x, oy1-1.8, F+.05), .28, None, 10, PAINT, BLK); cyl(pr, (x, oy1-1.8, F), (x, oy1-1.8, F+.46), .04, None, 6, PAINT, STEEL); box(pr, (x, oy1-1.8, F+.5), (.48, .48, .09), CLOTH, ORANGE, .03); box(pr, (x, oy1-2.03, F+.85), (.44, .08, .55), CLOTH, ORANGE, .03); cabin.mug(pr, x+.55, oy1-.8, F+.805, (YEL, WHT, DRED)[q])
for q in range(6): x = -33.4+.75*q; solid(pr, (x-.35, oy0+.02, F), (x+.35, oy0+.6, F+1.9), HULL, (shade(NAVY, 3.2), CREAM)[q % 2], .02); [box(pr, (x, oy0+.61, F+.3+.45*z), (.5, .02, .05), PAINT, STEEL) for z in range(4)]
box(pr, (-24.6, oy0+.05, F+1.75), (3.8, .06, 1.3), PAINT, WHT); [text(pr, t, .17, (-24.6, oy0+.09, F+2.2-.24*q), (-1, 0, 0), UP, PAINT, c, 1) for q, (t, c) in enumerate((('THINGS WE HAVE LOST', NAVY), ('1 CONTAINER, BLUE', BLK), ('1 CONTAINER, ALSO BLUE', BLK), ('THE LIST OF CONTAINERS', DRED), ('KEVIN (FOUND)', BLK)))]
box(pr, (-26.5, oy0+3, oz-.04), (9, .3, .06), WHITE); SOCK += [('Light_Room_Dispatch', (-26.5, oy0+3, oz-.4))]
# lost property cage
gx0, gx1, gy = -44.6, -37., YA+6
for a, b in (((gx0, gy), (-41.6, gy)), ((-40.2, gy), (gx1, gy)), ((gx1, gy), (gx1, YA+.4)), ((gx0, gy), (gx0, YA+.4))):
    a, b = V((*a, F)), V((*b, F)); L = (b-a).length; d = (b-a)/L; m = int(L/.32); [cyl(pr, a+d*L*q/m, a+d*L*q/m+UP*2.6, .012, None, 3, PAINT, STEEL, False) for q in range(m+1)]; [cyl(pr, a+UP*z, b+UP*z, .03, None, 5, PAINT, YEL, False) for z in (.05, 1.3, 2.6)]; [cyl(pr, p, p+UP*2.6, .05, None, 6, PAINT, YEL) for p in (a, b)]
    u = UP*2.6; col.face([a, b, b+u, a+u]); col.face([a+u, b+u, b, a])
box(pr, (-40.9, gy+.05, F+2.95), (5, .08, .6), PAINT, NAVY); text(pr, 'LOST PROPERTY', .4, (-40.9, gy+.1, F+2.95), (-1, 0, 0), UP, PAINT, YEL, 2)
def duck(s, r=1.): 
    for (a, b, c, d, e, f, k) in ((0, 0, .07, .09, .12, .07, YEL), (0, .07, .17, .055, .055, .055, YEL), (0, .135, .165, .03, .04, .012, ORANGE)): lathe(s, (a*r, b*r, c*r), [(max(d, e)*r*math.sin(math.pi*q/5)*.95, -f*r*math.cos(math.pi*q/5)) for q in range(6)], 8, PAINT, k)
def bike(s, c_):
    for y in (-.55, .55): P = [V((0, y+.33*math.cos(math.pi*q/9), .36+.33*math.sin(math.pi*q/9))) for q in range(18)]; [cyl(s, P[q], P[(q+1) % 18], .018, None, 5, PAINT, BLK, False) for q in range(18)]; [cyl(s, P[q], P[q+9], .004, None, 3, PAINT, STEEL, False) for q in range(0, 9, 2)]
    for a, b in (((-.55, .36), (-.2, .82)), ((-.2, .82), (.42, .85)), ((.42, .85), (.55, .36)), ((-.05, .34), (-.24, .95)), ((-.05, .34), (.42, .85)), ((-.55, .36), (-.05, .34)), ((.42, .85), (.38, 1.02))): cyl(s, (0, *a), (0, *b), .02, None, 6, PAINT, DRED)
    cyl(s, (-.28, .38, 1.02), (.28, .38, 1.02), .016, None, 6, PAINT, STEEL); box(s, (0, -.25, .98), (.14, .26, .05), CLOTH, BLK, .015); box(c_, (0, 0, .5), (.3, 1.7, 1.))
place(pr, M.Translation((-43.4, YA+2.6, F)), bike)
for q in range(3): solid(pr, (gx0+.3, YA+.5, F+.7*q+.5), (gx1-.3, YA+1.2, F+.7*q+.55), PAINT, WOOD, 0, q == 0)
for x in (gx0+.35, -40.8, gx1-.35): box(pr, (x, YA+.85, F+1.05), (.06, .7, 2.1), PAINT, STEEL)
for q in range(26): z = q % 3; x = gx0+.6+.27*q; c = ((.12, .24, .42), ORANGE, YEL, DRED, MOSS, WHT)[q*5 % 6]; h = R.uniform(.14, .45); (box(pr, (x, YA+.85, F+.55+.7*z+h/2), (.22, .3, h), CLOTH if q % 2 else PAINT, c, .03) if q % 4 else lathe(pr, (x, YA+.85, F+.55+.7*z), [(.14, 0), (.15, .1), (.1, .2), (0, .24)], 10, PAINT, c))
lathe(pr, (-38.6, YA+2.6, F), [(.0, 0), (.42, .12), (.6, .42), (.42, .74), (0, .86)], 16, CLOTH, (.75, .35, .4)); text(pr, 'WHOSE LEG IS THIS', .16, (-38.8, YA+.42, F+2.6), (-1, 0, 0), UP, PAINT, NAVY, 1); limb = [cyl(pr, (-40, YA+3.4, F), (-40, YA+3.4, F+.42), .05, None, 8, PAINT, STEEL), box(pr, (-40, YA+3.48, F+.05), (.11, .3, .1), PAINT, BLK, .02), cyl(pr, (-40, YA+3.4, F+.42), (-40, YA+3.4, F+.8), .075, .1, 10, PAINT, ORANGE)]
# walking loaders
def loader(s, c_, no):
    """powered lifting frame, 3.4 m tall, faces +y; the driver stands in the cage"""
    for x in (-1, 1):
        box(s, (x*.62, .15, .11), (.52, 1.25, .22), PAINT, YEL, .05); box(s, (x*.62, .15, .23), (.36, .9, .06), PAINT, BLK); cyl(s, (x*.62, -.05, .3), (x*.62, .14, 1.05), .13, None, 10, PAINT, DARK); cyl(s, (x*.45, .14, 1.05), (x*.80, .14, 1.05), .2, None, 14, PAINT, ORANGE); box(s, (x*.62, .06, 1.42), (.32, .34, .72), PAINT, YEL, .05); cyl(s, (x*.42, -.05, 1.8), (x*.85, -.05, 1.8), .24, None, 14, PAINT, ORANGE); cyl(s, (x*.78, -.16, .45), (x*.78, -.22, 1.6), .04, None, 8, PAINT, STEEL)
        cyl(s, (x*.7, -.25, 2.85), (x*1.2, -.25, 2.85), .24, None, 14, PAINT, ORANGE); box(s, (x*1.12, .1, 2.62), (.3, .95, .32), PAINT, YEL, .05); cyl(s, (x*.95, .55, 2.45), (x*1.3, .55, 2.45), .19, None, 14, PAINT, DARK); box(s, (x*1.12, 1.05, 2.1), (.26, 1.05, .28), PAINT, YEL, .05); [box(s, (x*1.12+q*.16, 1.75, 1.95), (.1, .75, .16), PAINT, STEEL, .02) for q in (-1, 1)]; cyl(s, (x*1.12, .2, 2.4), (x*1.12, 1.1, 1.95), .045, None, 8, PAINT, STEEL)
        box(s, (x*.62, .1, 2.35), (.09, .1, 1.3), PAINT, BLK); [box(s, (x*.62, .1, 1.9+.3*q), (.1, .11, .12), PAINT, YEL) for q in range(4)]; box(s, (x*.5, .06, 3.28), (.2, .12, .14), BAY)
    box(s, (0, -.1, 1.8), (.9, .5, .32), PAINT, DARK, .05); box(s, (0, -.62, 2.35), (1.2, .55, 1.25), PAINT, YEL, .1); box(s, (0, -.92, 2.3), (.8, .1, .8), PAINT, DARK, .02); [box(s, (0, -.98, 2.0+.15*q), (.7, .03, .05), PAINT, STEEL) for q in range(5)]; [cyl(s, (x*.35, -.75, 2.95), (x*.35, -.75, 3.4), .07, None, 8, PAINT, STEEL) for x in (-1, 1)]
    for a, b in (((-.62, .1, 3.0), (-.62, -.4, 3.3)), ((.62, .1, 3.0), (.62, -.4, 3.3)), ((-.62, .1, 3.0), (.62, .1, 3.0)), ((-.62, -.4, 3.3), (.62, -.4, 3.3)), ((0, .1, 3.0), (0, -.4, 3.3)), ((-.62, .1, 1.95), (.62, .1, 1.95))): cyl(s, a, b, .045, None, 6, PAINT, BLK)
    box(s, (0, -.33, 2.35), (.5, .06, 1.0), CLOTH, BLK, .02); box(s, (0, .17, 2.98), (.7, .05, .2), PAINT, BLK); text(s, no, .14, (0, .2, 2.98), (-1, 0, 0), UP, PAINT, YEL, 1); box(s, (.62, -.4, 3.45), (.12, .12, .16), EMBER); box(c_, (0, .3, 1.7), (2.6, 2.6, 3.4))
for q, (x, y, a, no) in enumerate(((7.4, 271, 0, 'DORIS'), (11, 271, 0, 'BIG DORIS'), (35.5, 272, .5, 'MAUREEN'))): place(pr, M.Translation((x, y, F)) @ M.Rotation(a, 4, 'Z'), lambda s, c: loader(s, c, no)); quad(pr, x-1.6, y-1.7, x+1.6, y+2.2, F+.007, PAINT, shade(YEL, .75))
box(pr, (9.2, YA+.2, F+4.9), (8, .1, .9), PAINT, YEL), text(pr, 'LOADERS SLEEP HERE', .5, (9.2, YA+.27, F+4.9), (-1, 0, 0), UP, PAINT, BLK, 2)
for x, y, z, a in ((-13, 272, F, 2.2), (-9.6, 274, F, 2.6), (7.6, 315.6, 0, -1.2), (-31, 352, F, .8)): place(pr, M.Translation((x, y, z)), lambda s, c: deep.truck(s, c, 0, 0, a))

# ------------------------------------------------------------------ ROAD AND FLOOR PAINT
for y in [q for q in range(268, 354, 4) if q not in (280, 284, 296, 300, 304)]: paint(-.12, y, .12, y+2.2, WHT)
for sx in (-1, 1): paint(sx*3.0, 266.6, sx*3.16, 359.4, YEL); [paint(sx*42.9, y, sx*43.0, y+2.4, YEL) for y in range(282, 345, 4)]; [paint(sx*x, y-.07, sx*(x+2.2), y+.07, YEL) for x in range(6, 40, 4) for y in (279.6, 347.4)]
for i in range(16):
    for j in range(3): paint(-3+.375*i, 283+.375*j, -3+.375*(i+1), 283+.375*(j+1), WHT if (i+j) % 2 else BLK)
text(pr, 'FORKLIFT GRAND PRIX', .5, (0, 284.8, F+.014), (1, 0, 0), (0, 1, 0), PAINT, WHT, 2); text(pr, 'SLOW', 1.8, (0, 299, F+.014), (1, 0, 0), (0, 1, 0), PAINT, WHT, 2); text(pr, 'NO, SLOWER', .9, (0, 304, F+.014), (1, 0, 0), (0, 1, 0), PAINT, WHT, 2)
box(sh, (0, YA+.7, 13.6), (24, 1.2, 3.8), HULL, NAVY, .08); text(sh, 'MAIN CARGO HOLD', 1.9, (0, YA+1.32, 14.3), (-1, 0, 0), UP, PAINT, WHT, 2); text(sh, 'IF IT IS NOT TIED DOWN IT IS YOUR FAULT', .62, (0, YA+1.32, 12.6), (-1, 0, 0), UP, PAINT, YEL, 2)
box(sh, (0, YB-.7, 11.4), (17.8, 1.2, 9.2), HULL, BLK, .08); screen(sh, 'stock', (0, YB-1.32, 11.4), (1, 0, 0), UP, 17, 8.5)
box(pr, (0, YA+.2, F+2.6), (5, .1, 1.9), PAINT, BLK); [text(pr, t, .26, (0, YA+.27, F+3.2-.38*q), (-1, 0, 0), UP, PAINT, c, 1) for q, (t, c) in enumerate((('LAP RECORDS', YEL), ('MILLIE   1:12', WHT), ('DAVE   1:14', WHT), ('DAVE, NO BRAKES   0:58', ORANGE)))]
for sx in (-1, 1): box(sh, (sx*24, YB-.3, 9.8), (22, .3, 2.2), PAINT, NAVY); text(sh, 'LIFT WITH YOUR KNEES' if sx > 0 else 'LIFT WITH A CRANE', 1.2, (sx*24, YB-.46, 9.8), (1, 0, 0), UP, PAINT, YEL, 2)

# ------------------------------------------------------------------ FORWARD END: big things
# spare hull plates, leaning in a rack
for q in range(9):
    x = 12+2.6*q; c = (PALE, OFF, GREY, RUST, OFF, PALE, OCH, GREY, OFF)[q]; a = .22; m = M.Translation((x, 355.2, F+.35)) @ M.Rotation(a, 4, 'Y'); pr.mat(m); box(pr, (0, 0, 2.6), (.22, 6.4, 5.2), HULL, c, .05); [box(pr, (.12, y, 2.6), (.05, .2, 5.0), HULL, shade(c, .7)) for y in (-2.6, 0, 2.6)]; q % 3 == 0 and box(pr, (.13, 1.3, 3.6), (.04, 1.6, .9), WIN, OFF); pr.mat(M())
    solid(pr, (x-.5, 351.6, F), (x+.9, 358.8, F+.35), HULL, shade(NAVY, 3), .03, False); [box(pr, (x+1.35, y, F+2.2), (.16, .24, 4.4), PAINT, YEL) for y in (351.8, 358.6)]
box(col, (23.2, 355.2, F+2.8), (25.6, 7.4, 5.6)); box(pr, (23, 351.45, F+1.3), (7, .08, .7), PAINT, NAVY); label(pr, 'SPARE HULL.  OUTSIDE GOES OUTSIDE', .3, (23, 351.4, F+1.3), (1, 0, 0), WHT)
# spare engine bell on a cradle
bx, by, bz = -14., 353.6, F+3.6
bell(pr, (bx+4.2, by, bz), (bx-3.6, by, bz), 1.3, 3.2, 40, HULL, (.62, .30, .14), (.10, .05, .03)); cyl(pr, (bx+4.2, by, bz), (bx+6.0, by, bz), 1.35, 1.0, 24, MECH, STEEL)
for q in range(5): x = bx-3.4+1.7*q; r = lerp(3.25, 1.4, (q*1.7+.2)/7.8); cyl(pr, (x-.1, by, bz), (x+.1, by, bz), r+.1, None, 40, MECH, GUN)
for q in range(20): a = 2*math.pi*q/20; d = V((0, math.cos(a), math.sin(a))); cyl(pr, V((bx-3.4, by, bz))+d*3.2, V((bx+4.0, by, bz))+d*1.42, .05, None, 5, PAINT, STEEL, False)
for x, r in ((bx-2.2, 2.9), (bx+2.8, 1.75)): solid(pr, (x-.3, by-r, F), (x+.3, by+r, bz-r*.72), HULL, YEL, .05); [box(pr, (x, by+k_*r*.9, bz-r*.5), (.5, .5, r*.7), HULL, YEL, .05) for k_ in (-1, 1)]
box(col, (bx+1, by, F+3), (10.4, 6.2, 6)); box(pr, (bx-3.72, by-3.6, F+1), (.06, 1.5, .7), PAINT, WHT); text(pr, 'ENGINE, SPARE', .15, (bx-3.76, by-3.6, F+1.12), (0, -1, 0), UP, PAINT, DRED, 1); text(pr, 'NOT A SLIDE', .15, (bx-3.76, by-3.6, F+.84), (0, -1, 0), UP, PAINT, BLK, 1); box(pr, (bx-3.7, by-3.6, F+.35), (.06, .06, .7), PAINT, STEEL)
# something under a sheet
P = [(0, .2), (2.0, .15), (2.4, 1.0), (1.2, 1.25), (.5, 1.75), (-.8, 1.75), (-1.5, 1.2), (-2.4, 1.05), (-2.5, .15)]; tx, ty = -37, 353.
N_ = 24; prof = lambda u: 1.15 if abs(u) > 2.2 else 1.3+.55*math.cos(max(-1.57, min(1.57, (u+.2)*1.1)))
g = lambda i, j: V((tx+(-2.7+5.4*i/N_), ty+(-1.3+2.6*j/12), F+(.02 if i in (0, N_) or j in (0, 12) else prof(-2.7+5.4*i/N_)*(1-.10*abs(j-6)/6)+.03*math.sin(i*2.1+j*1.3))))
pr.shared([g(i, j) for i in range(N_+1) for j in range(13)], [(i*13+j, (i+1)*13+j, (i+1)*13+j+1, i*13+j+1) for i in range(N_) for j in range(12)], CLOTH, (.24, .30, .36)); box(col, (tx, ty, F+.9), (5.2, 2.5, 1.8)); box(pr, (tx, ty-1.75, F+.8), (1.9, .05, .5), PAINT, WHT); label(pr, 'DEFINITELY NOT A CAR', .13, (tx, ty-1.78, F+.8), (1, 0, 0), BLK); box(pr, (tx, ty-1.74, F+.28), (.05, .05, .56), PAINT, STEEL)
# rubber ducks: ordered 60, got 60,000
dk = proto('Duck'); duck(dk); dx, dy = -25.5, 350.6; r = random.Random(3)
solid(pr, (dx-1.6, dy+.2, F), (dx+1.6, dy+2.6, F+1.6), PAINT, WOOD, .02); [box(pr, (dx+k_*1.1, dy+.18, F+.8), (.14, .05, 1.6), PAINT, shade(WOOD, .6)) for k_ in (-1, 0, 1)]; label(pr, 'DUCKS  QTY 60', .24, (dx, dy+.14, F+1.0), (1, 0, 0), BLK); text(pr, '000', .24, (dx+1.25, dy+.14, F+.9), (1, .2, 0), UP, PAINT, DRED, 1)
for q in range(74): 
    if q < 34: p = (dx+r.uniform(-1.4, 1.4), dy+.4+r.uniform(0, 2.0), F+1.6+.1*(q % 2))
    else: a = r.uniform(3.3, 6.1); u = .4+2.4*r.random()**.8; p = (dx+u*math.cos(a)*1.2, dy+.1+u*math.sin(a), F)
    ITEMS.append((f'Duck_{q+1:02d}', dk, M.Translation(p) @ M.Rotation(r.uniform(0, 6.28), 4, 'Z')))
def crate(x, y, w, d, h, c, t='', z=F, a=0.):
    def f(s, c_): 
        box(s, (0, 0, h/2), (w, d, h), PAINT, c, .02); box(c_, (0, 0, h/2), (w, d, h))
        for k_ in (-1, 1):
            for e_ in (-1, 1): box(s, (k_*(w/2-.09), e_*(d/2+.02), h/2), (.18, .05, h), PAINT, shade(c, .7)); box(s, (0, e_*(d/2+.02), h/2+k_*(h/2-.09)), (w-.36, .045, .18), PAINT, shade(c, .7)); box(s, (k_*(w/2+.02), e_*(d/2-.09), h/2), (.05, .18, h), PAINT, shade(c, .7))
        if t: [text(s, t, min(.26, 1.35*w/len(t)), (0, e_*(d/2+.012), h*.5), (-e_, 0, 0), UP, PAINT, BLK if sum(c) > .7 else WHT, 1) for e_ in (-1, 1)]
    place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), f)
for t in ((-42.5, 350.5, 2.2, 1.8, 1.6, WOOD, 'GLASS (BROKEN)'), (-42.2, 353.2, 2.6, 2, 2.0, MOSS, 'TENTS'), (-42.3, 353.1, 2.0, 1.6, 1.1, WOOD, 'POLES FOR TENTS', F+2.0, .1), (-42.4, 357, 2.4, 2.2, 1.9, (.12, .24, .42), 'SNOW MACHINE'), (42.6, 350, 2.2, 2, 1.7, WOOD, 'GONG'), (42.4, 353, 2.6, 2.2, 1.4, DRED, 'GONG STICK'), (42.5, 353, 1.8, 1.6, 1.0, WOOD, 'SHEET MUSIC', F+1.4, .15), (42.3, 356.8, 2.4, 2.6, 2.2, MOSS, 'PIANO, MOSTLY'),
          (5.8, 349.4, 1.6, 1.4, 1.2, WOOD, 'MUGS', F, .2), (-5.8, 349.2, 1.8, 1.4, 1.3, (.12, .24, .42), 'LIDS', F, -.1), (-14.8, 279.0, 2, 1.6, 1.5, WOOD, 'BOXES'), (-17.4, 278.8, 1.4, 1.4, 1.0, WOOD, 'BOX', F, .2), (43.4, 270, 2.4, 2.2, 2.0, WOOD, 'SAND, FINE'), (43.4, 273, 2.4, 2.2, 1.6, (.12, .24, .42), 'SAND, ROUGH'), (12.4, 311.2, 1.4, 1.2, 1.1, WOOD, 'POST', 0., .1), (-12.2, 311.3, 1.8, 1.4, 1.3, MOSS, 'MORE POST', 0., -.12), (-12.4, 315.9, 1.4, 1.4, 1.0, WOOD, 'HATS', 0., .3)): crate(*t)
for sx in (-1, 1):                                                                       # drums, bollards, cabinets along the outboard walkway
    for i, y in enumerate(BAYS[2:-2]):
        for k_ in range(3): p = (sx*(X-1.0), y+1.6+.78*k_, F); c = (ORANGE, (.12, .24, .42), YEL, MOSS)[(i+k_) % 4]; i % 2 and (cyl(pr, p, V(p)+UP*1.1, .36, None, 14, PAINT, c), [cyl(pr, V(p)+UP*z, V(p)+UP*(z+.04), .38, None, 14, PAINT, DARK) for z in (.05, .4, .72, 1.05)])
        if i % 2: box(col, (sx*(X-1.0), y+2.4, F+.55), (.8, 2.4, 1.1))
        else:
            o = V((sx*(X-.8), y+2.6, F)); solid(pr, o-V((.45, 1.3, 0)), o+V((.45, 1.3, 2.1)), HULL, CREAM, .03); display(pr, ('power', 'log', 'tally')[i % 3], o+V((-sx*.46, -.5, 1.5)), (0, -sx, 0), UP, .8, .5, 5, .03); [box(pr, o+V((-sx*.47, .5+.13*q, 1.7)), (.04, .08, .08), (GREEN, GREEN, RED, BAY)[q], OFF) for q in range(4)]; box(pr, o+V((-sx*.46, .6, 1.1)), (.03, .7, .5), PAINT, YEL)
        cyl(pr, (sx*(X-1.35), y+.3, F+.9), (sx*(X-1.35), y+.3, F+1.45), .1, None, 10, PAINT, DRED)
for x, y in ((14.8, 280.2), (31.4, 280.2), (-11, 349), (-19.5, 349), (3.4, 309), (-3.4, 318)): place(pr, M.Translation((x, y, F)) @ M.Scale(1.8, 4), lambda s, c: mach.cone(s, 0, 0))
solid(pr, (-3.2, 356.8, F), (3.2, 357.6, F+.45), PAINT, WOOD, .03); cabin.mug(pr, 2.5, 357.2, F+.45, ORANGE); [box(pr, (x, 357.2, F+.5), (.6, .5, .1), CLOTH, c, .03) for x, c in ((-2.2, ORANGE), (-.6, YEL))]    # bench under the big screen
SOCK += [(f'Light_Bay_{"R" if sx > 0 else "L"}{i}', (sx*23, y, 13.8 if i != 2 else 14.5)) for sx in (-1, 1) for i, y in enumerate((273.5, 295, 313.5, 332, 353))]+[(f'Light_Room_Under{sx}', (sx*9, WY, -1.2)) for sx in (-1, 1)]

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for s in (sh, wl, pr): s.fine = (22, 6) if s is not pr else (0, 0)
root = add('CargoHold', None); obs = [add(s.name, mesh(s), root) for s in (sh, wl, pr)]; cache = {}
for n, s, m in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); add(n, cache[s.name], root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6
if not QUICK: bake_ao(obs, [o for o in bpy.data.objects if o.name.startswith('Swing_')], 7, 32, .36)
vis = list(bpy.data.objects); print('tris', sum(len(o.data.polygons) for o in vis if o.data), {o.name: len(o.data.polygons) for o in obs}, 'containers', cnt, len(cont(0, True).f), 'nodes', len(vis))
export(f'{OUT}/interior_cargo.glb', vis, export_tangents=True)
croot = add('CargoHoldCollision', None); cs = [croot, add('CargoCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_cargo_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='cargo_hold', file='interior_cargo.glb', collider='interior_cargo_collider.glb', min=[-X, W_, -YB], max=[X, C, -YA], lights=[]), open(f'{OUT}/hall_cargo.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.06, .065, .07, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 6500 if 'Bay' in n else 160; l.color = (1, .92, .8); l.shadow_soft_size = 1. if 'Bay' in n else .2; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    dx_, dy_ = -ROW(3), YS[0][1][0]-6; ex_, ey_ = ROW(6), YS[1][1][0]-6
    VW = {'enter': ((4.8, WY, 1.65), (30, WY+1, 4.5), 15), 'road': ((1, 281, F+1.65), (-1, 340, F+3), 16), 'over': ((-38, 268, 14), (15, 330, 0), 15), 'ramp': ((36, WY+1, F+1.4), (4, WY-1, 2), 15), 'canyon': ((ROW(5), 282.2, W_+1.65), (ROW(5), 309, W_+4), 15), 'den': ((dx_+.2, dy_-2.1, W_+1.6), (dx_, dy_+4, W_+1.2), 17), 'eyes': ((ex_-.2, ey_-2.2, W_+1.6), (ex_+.2, ey_, W_+1.3), 22), 'lift': ((14, 281-.6, F+1.65), (26, 270, F+3), 15), 'office': ((-20, 279.8, F+1.65), (-32, 268, F+2), 15), 'loaders': ((5.5, 278, F+1.65), (10, 270, F+1.9), 20), 'fore': ((3, 346.5, F+1.65), (-24, 357, F+2), 15), 'plates': ((3, 347, F+1.65), (28, 357, F+2.5), 16), 'top': ((44, 300, 13), (-10, 325, 0), 15), 'under': ((5.3, 317.2+1.0, W_+1.6), (10, 311, W_+1.5), 15)}
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/ch_{k}.png'; bpy.ops.render.render(write_still=True)
