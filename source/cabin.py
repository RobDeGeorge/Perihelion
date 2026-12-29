"""Crew cabin for four: bunks, washroom, galley counter, lockers and a table under the windows.
Room space: x along the outer wall (-4.65..4.65), y from the corridor (-3) to the windows (+3), z up from the floor. 3.4 m high.
Three sets of belongings (A, B, C) share one room, so 77 cabins need one model."""
from interior_kit import *
HX, HY, CEIL = 4.65, 3., 3.
WINX = (-2.4, -.8, .8, 2.4); WW, SILL, HEAD = .9, 1.25, 2.6           # must match deckplan.py
FACE, B0, B1 = 3.45, .05, 2.92                                         # bunk front, near end, window end
BERTH = ((.50, 1.42), (1.74, 2.68)); BY0, BY1 = .55, 2.80              # openings: heights, length
CREAM = (.74, .70, .60); PAD = (.52, .33, .20); LINEN = (.78, .77, .73); TOP = (.30, .31, .32)
for m in (HULL, FLOOR): SCALE[m] = 4.

def solid(s, col, lo, hi, mat=HULL, c=OFF, ch=0.):
    lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, c, ch)
    if col: col.mat(s.M); box(col, (lo+hi)/2, hi-lo); col.mat(M())
def wall(s, col, ax, at, th, u0, u1, z0, z1, holes=(), mat=HULL, c=OFF):
    """wall filling ax = at..at+th with rectangular openings (u0, u1, z0, z1)"""
    us = sorted({u0, u1, *[min(max(h[k], u0), u1) for h in holes for k in (0, 1)]})
    for a, b in zip(us, us[1:]):
        zs = z0
        for lo, hi in sorted((h[2], h[3]) for h in holes if h[0] <= a+1e-4 and h[1] >= b-1e-4)+[(z1, z1)]:
            if lo > zs+1e-3: solid(s, col, *(((at, a, zs), (at+th, b, lo)) if ax == 'x' else ((a, at, zs), (b, at+th, lo))), mat, c)
            zs = max(zs, hi)
def surf(s, fn, nu, nv, mat, c, both=False):
    """smooth sheet through fn(u, v), front side along du x dv"""
    P = [fn(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    s.shared(P, F, mat, c)
    if both: s.shared(P, [f[::-1] for f in F], mat, c)
def blob(s, o, r, mat, c, e=1., n=14, turn=0.):
    """rounded cushion shape; e < 1 is boxier"""
    f = lambda q: math.copysign(abs(q)**e, q); o = V(o); q = M.Rotation(turn, 3, 'Z')
    surf(s, lambda u, v: o+q @ V((r[0]*f(math.cos(2*math.pi*u))*f(math.sin(math.pi*v)), r[1]*f(math.sin(2*math.pi*u))*f(math.sin(math.pi*v)), -r[2]*f(math.cos(math.pi*v)))), n, max(6, n//2), mat, c)
def frame_y(s, y, x0, x1, z0, z1, w, d, mat, c, cut=.12):
    """raised window or door trim on a wall that faces -y, with cut inner corners"""
    for a, b, e, f in ((x0-w, x0, z0-w, z1+w), (x1, x1+w, z0-w, z1+w), (x0, x1, z0-w, z0), (x0, x1, z1, z1+w)): box(s, ((a+b)/2, y-d/2, (e+f)/2), (b-a, d, f-e), mat, c)
    for x, k in ((x0, 1), (x1, -1)):
        for z, q in ((z0, 1), (z1, -1)):
            t = [(x, y-d, z), (x+k*cut, y-d, z), (x, y-d, z+q*cut)]; s.face(t if k*q > 0 else t[::-1], mat, c)
def disc(s, o, right, up, r, mat, c, n=20, a0=0., a1=2*math.pi):
    o, a, b = V(o), V(right), V(up); s.face([o+a*r*math.cos(a0+(a1-a0)*i/n)+b*r*math.sin(a0+(a1-a0)*i/n) for i in range(n if a1-a0 > 6.2 else n+1)], mat, c)

# ================================================================== THE ROOM
def room(s, col):
    s.fine = (.35, .75)
    for sec in (s, col): sec.face([(-HX, -HY, 0), (HX, -HY, 0), (HX, HY, 0), (-HX, HY, 0)], FLOOR, WARM)
    # ---- corridor wall with a wide gap; the door panel (own node) covers it and slides to wherever the corridor door is
    wall(s, col, 'y', -HY, .06, -HX, HX, 0, CEIL, [(-1.5, 1.5, 0, 2.75)], HULL, CREAM)
    # ---- side walls
    for x in (1, -1): wall(s, col, 'x', x*HX-(.05 if x > 0 else 0), .05, -HY, HY, 0, CEIL, (), HULL, CREAM)
    # ---- ceiling: edge band, raised middle with light troughs, duct and pipes
    cx, c0, c1, up = 3.05, -2.1, 2.1, 3.32
    for a, b, e, f in ((-HX, -cx, -HY, HY), (cx, HX, -HY, HY), (-cx, cx, -HY, c0), (-cx, cx, c1, HY)): s.face([(a, f, CEIL), (b, f, CEIL), (b, e, CEIL), (a, e, CEIL)], HULL, STEEL)
    s.face([(-cx, c1, up), (cx, c1, up), (cx, c0, up), (-cx, c0, up)], MECH, STEEL)
    for p, q in (((-cx, c0), (cx, c0)), ((cx, c0), (cx, c1)), ((cx, c1), (-cx, c1)), ((-cx, c1), (-cx, c0))): s.face([(*q, CEIL), (*p, CEIL), (*p, up), (*q, up)], HULL, GREY)
    for x in (-2., 0, 2.): box(s, (x, 0, up-.05), (.18, c1-c0, .1), HULL, GUN)
    for y in (-1.05, 1.05):
        for x in (-1., 1.): box(s, (x, y, up-.06), (1.35, .42, .08), PAINT, STEEL, .015); box(s, (x, y, up-.105), (1.2, .28, .02), BAY)
    cyl(s, (-cx, -.12, up-.16), (cx, -.12, up-.16), .07, None, 10, PAINT, OCH, False); cyl(s, (-cx, .06, up-.14), (cx, .06, up-.14), .045, None, 8, PAINT, STEEL, False); box(s, (0, .3, up-.09), (2*cx, .16, .12), MECH, GREY)
    # ---- window wall: panels, deep reveals, glass
    holes = [(x-WW/2, x+WW/2, SILL, HEAD) for x in WINX]; wall(s, None, 'y', HY-.08, .08, -HX, HX, 0, CEIL, holes, HULL, CREAM); box(col, (0, HY-.04, 1.5), (2*HX, .08, 3.))
    for x in WINX:
        x0, x1, y0, y1 = x-WW/2, x+WW/2, HY, HY+.52
        for p, q in (((x0, SILL), (x1, SILL)), ((x1, SILL), (x1, HEAD)), ((x1, HEAD), (x0, HEAD)), ((x0, HEAD), (x0, SILL))): s.face([(p[0], y0-.08, p[1]), (q[0], y0-.08, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], PAINT, (.34, .35, .35))
        frame_y(s, HY-.08, x0, x1, SILL, HEAD, .10, .07, SKIN, (.62, .60, .54), .13); frame_y(s, y1, x0+.05, x1-.05, SILL+.05, HEAD-.05, .05, .06, PAINT, GUN, .11)
        s.face([(x0, y1-.02, SILL), (x1, y1-.02, SILL), (x1, y1-.02, HEAD), (x0, y1-.02, HEAD)], GLASS); box(s, (x, HY-.12, HEAD+.18), (WW+.1, .14, .13), PAINT, GUN, .02)   # shutter housing
        for k in (-1, 1):
            for z in (SILL-.05, (SILL+HEAD)/2, HEAD+.05): cyl(s, (x+k*(WW/2+.05), HY-.15, z), (x+k*(WW/2+.05), HY-.165, z), .018, None, 6, PAINT, STEEL)
    box(s, (0, HY-.095, .98), (2*FACE, .03, .10), PAINT, OCH)
    display(s, 'comms', (0, HY-.08, 1.90), (1, 0, 0), (0, 0, 1), .26, .26, 5); keys(s, (0, HY-.08, 1.52), (1, 0, 0), (0, 0, 1), .16, .16, 4, 4, .15); cyl(s, (0, HY-.08, 1.34), (0, HY-.10, 1.34), .06, None, 14, PAINT, BLK)
    # ---- window bench with heater grille
    solid(s, col, (-FACE, 2.38, 0), (FACE, HY-.08, .40), HULL, GREY); box(s, (0, 2.372, .22), (6.4, .02, .22), MECH, DARK)
    for i in range(5): box(s, ((i-2)*1.36, 2.655, .465), (1.32, .53, .13), CLOTH, shade(PAD, (1, .94, 1.04, .97, 1)[i]), .045)
    # ---- bunks, two high on each side
    for sx in (1, -1):
        s.mat(M.Diagonal((sx, 1, 1, 1))); bunks(s, sx)
        col.mat(M.Diagonal((sx, 1, 1, 1))); box(col, ((FACE+HX)/2, (B0+HY)/2, 1.5), (HX-FACE, HY-B0, 3.)); col.mat(M())
    s.mat(M())
    # ---- table and stools
    box(s, (0, 1.42, .74), (1.9, .86, .05), PAINT, CREAM, .02); box(s, (0, 1.42, .705), (1.8, .76, .03), PAINT, GUN); cyl(s, (0, 1.42, 0), (0, 1.42, .72), .085, None, 14, PAINT, STEEL, False); cyl(s, (0, 1.42, 0), (0, 1.42, .03), .34, .30, 20, PAINT, GUN); box(col, (0, 1.42, .38), (1.7, .7, .76))
    for x in (-.5, .5): cyl(s, (x, .62, 0), (x, .62, .02), .2, None, 16, PAINT, GUN); cyl(s, (x, .62, 0), (x, .62, .42), .035, None, 10, PAINT, STEEL, False); cyl(s, (x, .62, .41), (x, .62, .47), .20, .21, 18, CLOTH, PAD)
    washroom(s, col); galley(s, col); lockers(s, col)

def bunks(s, sx):
    # front with two openings, and liners
    holes = [(BY0, BY1, *b) for b in BERTH]; wall(s, None, 'x', FACE, .06, B0, B1, 0, CEIL, holes, SKIN, (.70, .67, .59)); s.face([(FACE, B0, 0), (HX, B0, 0), (HX, B0, CEIL), (FACE, B0, CEIL)], HULL, CREAM)
    for k, (z0, z1) in enumerate(BERTH):
        x0, x1 = FACE+.06, HX-.06; c = (.60, .56, .47)
        s.face([(x0, BY0, z0), (x1, BY0, z0), (x1, BY1, z0), (x0, BY1, z0)], PAINT, GREY); s.face([(x0, BY1, z1), (x1, BY1, z1), (x1, BY0, z1), (x0, BY0, z1)], PAINT, c)
        s.face([(x1, BY1, z0), (x1, BY0, z0), (x1, BY0, z1), (x1, BY1, z1)], PAINT, c); s.face([(x1, BY0, z0), (x0, BY0, z0), (x0, BY0, z1), (x1, BY0, z1)], PAINT, c); s.face([(x0, BY1, z0), (x1, BY1, z0), (x1, BY1, z1), (x0, BY1, z1)], PAINT, c)
        for y, q in ((BY0, 1), (BY1, -1)):                                     # cut corners and rim
            for z, w in ((z0, 1), (z1, -1)): t = [(FACE-.02, y, z), (FACE-.02, y+q*.16, z), (FACE-.02, y, z+w*.16)]; s.face(t[::-1] if q*w > 0 else t, PAINT, OCH)
        for a, b, e, f in ((BY0-.05, BY0, z0-.05, z1+.05), (BY1, BY1+.05, z0-.05, z1+.05), (BY0, BY1, z0-.05, z0), (BY0, BY1, z1, z1+.05)): box(s, (FACE-.01, (a+b)/2, (e+f)/2), (.03, b-a, f-e), PAINT, OCH)
        for i in range(4): box(s, (x1-.025, BY0+(i+.5)*(BY1-BY0)/4, z0+.53), (.05, (BY1-BY0)/4-.025, .40), CLOTH, PAD, .02)       # padded back
        box(s, ((x0+x1)/2, (BY0+BY1)/2, z0+.07), (x1-x0-.03, BY1-BY0-.04, .14), CLOTH, LINEN, .04)                             # mattress
        box(s, (x1-.05, BY1-.45, z1-.05), (.07, .6, .05), PAINT, STEEL); box(s, (x1-.09, BY1-.45, z1-.05), (.01, .52, .03), BAY)   # reading light
        display(s, ('film', 'mail', 'log', 'planet')[k+(2 if sx > 0 else 0)], (x0+.52, BY0, z0+.52), (-1, 0, 0), (0, 0, 1), .32, .32, 5, .018)
        keys(s, (x0+.62, BY1, z0+.50), (1, 0, 0), (0, 0, 1), .12, .05, 3, 1, .7)                    # light, air and call switches
        cyl(s, (x0+.25, BY1-.001, z1-.18), (x0+.25, BY1-.03, z1-.18), .07, .06, 14, PAINT, STEEL)                               # air nozzle
        n = (1 if sx < 0 else 3)+k; o = V((FACE-.026, BY1-.36, z1+.115)); text(s, f'BERTH {n}', .11, o, (0, -1, 0), (0, 0, 1), PAINT, GUN, 1) if sx > 0 else mirrored(s, f'BERTH {n}', .11, o)
    # drawers, step ladder
    for i in range(2): y = BY0+(i+.5)*(BY1-BY0)/2; box(s, (FACE-.012, y, .25), (.03, (BY1-BY0)/2-.05, .34), SKIN, (.56, .55, .50), .01); box(s, (FACE-.04, y, .32), (.03, .3, .03), PAINT, GUN)
    for y in (.14, .44): cyl(s, (FACE-.09, y, .12), (FACE-.09, y, 2.35), .02, None, 8, PAINT, YEL); [cyl(s, (FACE-.09, y, z), (FACE, y, z), .014, None, 6, PAINT, YEL, False) for z in (.2, 1.3, 2.3)]
    for i in range(6): cyl(s, (FACE-.09, .14, .35+i*.3), (FACE-.09, .44, .35+i*.3), .017, None, 8, PAINT, YEL, False)
def mirrored(s, txt, size, o):
    """lettering on the mirrored side must still read left to right"""
    old = s.M; p = old @ V(o); s.mat(M()); text(s, txt, size, p, (0, 1, 0), (0, 0, 1), PAINT, GUN, 1); s.mat(old)

WX, WY = -2.15, -.85                                                   # washroom corner
def washroom(s, col):
    d0, d1, dz = -2.05, -1.25, 2.1; white = (.74, .75, .73)
    wall(s, col, 'x', WX, .08, -HY+.06, WY, 0, CEIL, [(d0, d1, 0, dz)], HULL, CREAM); wall(s, col, 'y', WY-.08, .08, -HX+.05, WX, 0, CEIL, (), HULL, CREAM)
    for y in (d0-.05, d1+.05): box(s, (WX+.09, y, dz/2+.03), (.05, .1, dz+.06), PAINT, GUN)
    box(s, (WX+.09, (d0+d1)/2, dz+.06), (.05, d1-d0+.2, .12), PAINT, GUN); text(s, 'WASHROOM', .085, (WX+.118, (d0+d1)/2, dz+.06), (0, 1, 0), (0, 0, 1), PAINT, WHT, 1)
    # white lining
    x0, x1, y0, y1, t = -HX+.07, WX-.01, -HY+.14, WY-.09, 2.55
    s.face([(x0, y0, .012), (x1, y0, .012), (x1, y1, .012), (x0, y1, .012)], SKIN, (.42, .45, .46)); s.face([(x0, y1, t), (x1, y1, t), (x1, y0, t), (x0, y0, t)], SKIN, white)
    s.face([(x1, y0, 0), (x0, y0, 0), (x0, y0, t), (x1, y0, t)], SKIN, white); s.face([(x0, y1, 0), (x1, y1, 0), (x1, y1, t), (x0, y1, t)], SKIN, white); s.face([(x0, y0, 0), (x0, y1, 0), (x0, y1, t), (x0, y0, t)], SKIN, white)
    for a, b, e in ((y0, d0, 0), (d1, y1, 0), (d0, d1, dz)): s.face([(x1, b, e), (x1, a, e), (x1, a, t), (x1, b, t)], SKIN, white)
    for p, q in (((x0+.005, y0), (x0+.005, y1)),): s.face([(*p, 1.02), (*q, 1.02), (*q, 1.12), (*p, 1.12)], PAINT, BLUE)
    box(s, ((x0+x1)/2, (y0+y1)/2, t-.02), (1.1, .5, .04), WHITE)
    # shower: tray, screen, head, rail
    sx, sy = -3.75, -2.02; box(s, ((x0+sx)/2, (y0+sy)/2, .06), (sx-x0, sy-y0, .1), SKIN, white, .02); cyl(s, ((x0+sx)/2, (y0+sy)/2, .11), ((x0+sx)/2, (y0+sy)/2, .118), .06, None, 14, PAINT, GUN)
    for f in ([(sx, y0, .1), (sx, sy, .1), (sx, sy, 2.05), (sx, y0, 2.05)], [(sx, sy, .1), (x0+.45, sy, .1), (x0+.45, sy, 2.05), (sx, sy, 2.05)]): s.face(f, GLASS); s.face(f[::-1], GLASS)
    cyl(s, (sx, sy, .1), (sx, sy, 2.08), .02, None, 8, PAINT, STEEL); cyl(s, (sx, y0, 2.06), (sx, sy, 2.06), .015, None, 6, PAINT, STEEL); cyl(s, (sx, sy, 2.06), (x0+.45, sy, 2.06), .015, None, 6, PAINT, STEEL)
    cyl(s, (x0+.05, -2.45, .9), (x0+.05, -2.45, 2.2), .016, None, 8, PAINT, STEEL); cyl(s, (x0+.05, -2.45, 2.2), (x0+.33, -2.45, 2.2), .016, None, 8, PAINT, STEEL); cyl(s, (x0+.33, -2.45, 2.15), (x0+.33, -2.45, 2.19), .10, .04, 14, PAINT, STEEL); cyl(s, (x0, -2.45, 1.1), (x0+.09, -2.45, 1.1), .05, None, 12, PAINT, STEEL)
    # steel toilet, basin, mirror cabinet, towel
    tx, ty = -4.14, -1.38; blob(s, (tx, ty, .24), (.30, .21, .24), PAINT, STEEL, .75, 18); cyl(s, (tx+.03, ty, .42), (tx+.03, ty, .455), .205, .20, 20, SKIN, white); box(s, (x0+.09, ty, .62), (.18, .46, .5), PAINT, STEEL, .03); cyl(s, (x0+.18, ty, .78), (x0+.195, ty, .78), .03, None, 10, PAINT, YEL); box(col, (-4.2, ty, .4), (.75, .46, .8))
    bx = -2.95; box(s, (bx, y0+.22, .80), (.62, .44, .16), SKIN, white, .035); cyl(s, (bx, y0+.24, .87), (bx, y0+.24, .882), .15, .16, 20, PAINT, (.12, .13, .14)); cyl(s, (bx, y0+.05, .88), (bx, y0+.05, 1.02), .018, None, 8, PAINT, STEEL); cyl(s, (bx, y0+.05, 1.01), (bx, y0+.19, 1.0), .014, None, 8, PAINT, STEEL); cyl(s, (bx, y0+.15, 0), (bx, y0+.15, .72), .045, None, 10, PAINT, STEEL, False); box(col, (bx, y0+.22, .5), (.6, .42, .9))
    box(s, (bx, y0+.06, 1.62), (.72, .12, .74), PAINT, GUN, .015); box(s, (bx, y0+.125, 1.60), (.64, .012, .60), PAINT, (.42, .50, .53)); box(s, (bx, y0+.13, 1.95), (.60, .02, .05), WHITE)
    # face that looks into the cabin: rota screen
    display(s, 'rota', (-3.62, WY, 1.70), (-1, 0, 0), (0, 0, 1), .92, .46, 8); text(s, 'DUTY ROTA', .07, (-3.62, WY+.02, 2.06), (-1, 0, 0), (0, 0, 1), PAINT, GUN, 1)
    box(s, (-3.4, WY+.015, 1.02), (2.3, .03, .10), PAINT, OCH)

def galley(s, col):
    x0, x1, y0, y1 = 4.03, HX-.05, -2.38, B0-.02
    solid(s, col, (x0+.03, y0, .08), (x1, y1, .88), HULL, GREY); box(s, ((x0+x1)/2+.05, (y0+y1)/2, .04), (x1-x0-.1, y1-y0, .08), PAINT, BLK); box(s, ((x0+x1)/2, (y0+y1)/2, .90), (x1-x0+.02, y1-y0, .045), PAINT, (.46, .47, .48), .012)
    for i in range(4): y = y0+(i+.5)*(y1-y0)/4; box(s, (x0+.022, y, .47), (.025, (y1-y0)/4-.03, .70), SKIN, (.60, .28, .10) if i != 2 else (.10, .10, .11), .008); box(s, (x0-.005, y, .74), (.025, .28, .025), PAINT, STEEL)
    s.face([(x0+.006, y0+1.35, .35), (x0+.006, y0+1.55, .35), (x0+.006, y0+1.55, .37), (x0+.006, y0+1.35, .37)][::-1], RED)
    box(s, (x1-.012, (y0+y1)/2, 1.21), (.02, y1-y0, .58), SKIN, (.66, .67, .64))                                                                    # splashback
    box(s, (x1-.17, (y0+y1)/2, 1.86), (.34, y1-y0, .72), HULL, CREAM, .015); [box(s, (x1-.35, y0+(i+.5)*(y1-y0)/3, 1.86), (.02, (y1-y0)/3-.03, .66), SKIN, (.62, .60, .54), .008) for i in range(3)]; box(s, (x1-.17, (y0+y1)/2, 1.488), (.10, 2.0, .02), BAY)
    y = -.62; box(s, ((x0+x1)/2+.02, y, .925), (.38, .52, .012), PAINT, STEEL); box(s, ((x0+x1)/2+.02, y, .932), (.30, .44, .006), PAINT, (.10, .10, .11)); cyl(s, (x1-.08, y, .92), (x1-.08, y, 1.18), .016, None, 8, PAINT, STEEL); cyl(s, (x1-.08, y, 1.17), (x1-.25, y, 1.14), .013, None, 8, PAINT, STEEL)
    # drinks machine and hot box
    y = -1.95; box(s, (x1-.23, y, 1.14), (.40, .40, .42), PAINT, GUN, .03); display(s, 'drinks', (x1-.43, y, 1.235), (0, -1, 0), (0, 0, 1), .20, .20, 0, .014, STEEL); box(s, (x1-.47, y, .945), (.16, .3, .03), PAINT, STEEL); cyl(s, (x1-.45, y, 1.04), (x1-.45, y, 1.10), .02, None, 8, PAINT, STEEL)
    y = -1.38; box(s, (x1-.24, y, 1.08), (.42, .54, .30), PAINT, STEEL, .02); box(s, (x1-.455, y+.07, 1.08), (.015, .36, .22), PAINT, BLK); [cyl(s, (x1-.45, y-.19, z), (x1-.475, y-.19, z), .018, None, 8, PAINT, OCH) for z in (1.02, 1.12)]
    solid(s, col, (3.99, -HY+.06, 0), (x1, y0, CEIL), HULL, GREY)

def lockers(s, col):
    y0, y1 = -HY+.06, -2.42; solid(s, col, (1.78, y0, 0), (3.99, y1-.02, 2.25), PAINT, GUN)
    for i in range(4):
        x = 1.78+(i+.5)*2.21/4; box(s, (x, y1, 1.15), (.53, .035, 2.14), SKIN, (.30, .37, .40), .012); text(s, str(4-i), .16, (x, y1+.019, 1.93), (-1, 0, 0), (0, 0, 1), PAINT, WHT, 1); box(s, (x-.19, y1+.03, 1.12), (.03, .035, .2), PAINT, STEEL)
        for k in range(4): box(s, (x, y1+.018, 1.62-k*.05), (.3, .008, .018), PAINT, BLK)
    for i, c in enumerate(((.16, .20, .14), (.42, .22, .08), (.20, .20, .24))): box(s, (2.15+i*.72, (y0+y1)/2, 2.25+(.17, .21, .15)[i]), (.64, .46, (.34, .42, .30)[i]), CLOTH if i % 2 else SKIN, c, .05)      # kit cases on top

def door_panel(s, col):
    """own node, slid along x to line up with the corridor door; covers the gap in the corridor wall for offsets up to 0.8 m"""
    s.fine = (.35, .75); y0, y1 = -HY+.06, -HY+.10; W, h = .55, 2.15
    for q, c in ((s, None), (None, col)):
        t = q or proto('x'); wall(t, c, 'y', y0-.06 if c else y0, y1-y0+(.06 if c else 0), -2.38, 2.38, 0, 2.99, [(-W, W, 0, h)], HULL, CREAM)
    for k in (-1, 1): s.face([(k*W, y0, 0), (k*W, y0-.06, 0), (k*W, y0-.06, h), (k*W, y0, h)][::k], PAINT, GUN); box(s, (k*(W+.07), y1+.03, h/2+.06), (.14, .06, h+.12), PAINT, GUN)
    s.face([(-W, y0-.06, h), (-W, y0, h), (W, y0, h), (W, y0-.06, h)], PAINT, GUN); box(s, (0, y1+.03, h+.09), (2*W+.28, .06, .18), PAINT, GUN); text(s, 'CORRIDOR', .10, (0, y1+.062, h+.09), (-1, 0, 0), (0, 0, 1), PAINT, WHT, 1)
    display(s, 'life', (-W-.36, y1, 1.52), (-1, 0, 0), (0, 0, 1), .26, .26, 5); keys(s, (-W-.36, y1, 1.17), (-1, 0, 0), (0, 0, 1), .15, .15, 3, 3, .3); box(s, (-W-.36, y1+.012, 1.03), (.2, .024, .05), GREEN)

def shutter(s):
    """steel blind for a window whose view is blocked by the hull; origin at the window's middle on the floor"""
    for i in range(9): z = SILL+(i+.5)*(HEAD-SILL)/9; box(s, (0, HY+.02, z), (WW, .05, (HEAD-SILL)/9-.008), PAINT, STEEL, .012)
    box(s, (0, HY-.02, SILL+.1), (.3, .03, .04), PAINT, YEL)
def wash_leaf(s):
    """slides .8 m along +y inside the washroom wall"""
    box(s, (0, 0, 1.05), (.05, .82, 2.1), SKIN, (.62, .60, .54), .01); box(s, (.03, -.28, 1.05), (.02, .04, .3), PAINT, STEEL); box(s, (.028, 0, .3), (.008, .6, .3), PAINT, GUN)

# ================================================================== BELONGINGS
def blanket(s, sx, k, c, rnd, made=True):
    """thrown over the mattress; an unmade bed is pushed up and creased"""
    z = BERTH[k][0]+.145; x0, x1, y0, y1 = FACE+.05, HX-.12, BY0+.05, BY1-(.62 if made else 1.0); ph = [rnd.uniform(0, 6.3) for _ in range(4)]; A = .008 if made else .035
    def f(u, v):
        x, y = lerp(x0, x1, u), lerp(y0, y1, v); h = A*(math.sin(9*x+ph[0]+3*y)+math.sin(7*y+ph[1]-5*x)+.6*math.sin(17*y+ph[2])); h += .05*math.exp(-((v-1)/.10)**2)*(1 if made else 1.8)
        edge = min(u, 1-u, v, 1-v); return V((x, y, z+.03+h*min(1, edge*8)-(.045 if edge < .01 else 0)))
    s.mat(M.Diagonal((sx, 1, 1, 1))); surf(s, f, 14, 22, CLOTH, c)
    if made: box(s, ((x0+x1)/2, y1-.12, z+.055), (x1-x0-.02, .22, .03), CLOTH, LINEN, .012)
    blob(s, ((x0+x1)/2, BY1-.30, z+.07), (.36, .22, .085), CLOTH, LINEN, .62, 18, rnd.uniform(-.12, .12)); s.mat(M())
def curtain(s, sx, k, a, b, c):
    """a..b = part of the opening it covers"""
    z0, z1 = BERTH[k]; n = 40; s.mat(M.Diagonal((sx, 1, 1, 1)))
    surf(s, lambda u, v: V((FACE+.09+.022*math.sin(u*(b-a)*52), lerp(a, b, u), lerp(z1-.01, z0+.13, v))), n, 1, CLOTH, c, True); s.mat(M())
def poster(s, o, right, w, h, title, sky, land, sun, kind=0):
    """travel poster: flat colour shapes standing just off the wall"""
    o, r, u = V(o), V(right), V((0, 0, 1)); n = r.cross(u); q = lambda x, y, d=0.: o+r*x*w/2+u*y*h/2+n*(.004+d); s.face([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], PAINT, LINEN); s.face([q(-.92, -.70, .002), q(.92, -.70, .002), q(.92, .94, .002), q(-.92, .94, .002)], PAINT, sky)
    disc(s, q(.25, .35, .004), r, u, w*.24, PAINT, sun, 24)
    if kind == 0:
        for pts, k in ((((-.92, -.7), (.1, -.7), (-.42, .15)), 1.), (((-.35, -.7), (.92, -.7), (.92, -.05), (.45, .02)), .72)): s.face([q(*p, .006 if k == 1. else .005) for p in pts], PAINT, shade(land, k))
    elif kind == 1:
        for i in range(4): s.face([q(-.92, -.7+i*.16, .005), q(.92, -.7+i*.16, .005), q(.92, -.62+i*.16, .005), q(-.92, -.62+i*.16, .005)], PAINT, shade(land, 1-.15*i))
        a = V(q(-.05, -.05, .007)); s.face([a-r*w*.05-u*h*.12, a+r*w*.05-u*h*.12, a+r*w*.05+u*h*.1, a+u*h*.2, a-r*w*.05+u*h*.1], PAINT, WHT)
    else:
        c0 = q(.25, .35, .006); s.face([c0+r*w*.42+u*h*.06, c0+r*w*.42+u*h*.075, c0-r*w*.42-u*h*.045, c0-r*w*.42-u*h*.06], PAINT, WHT); s.face([q(-.92, -.7, .005), q(.92, -.7, .005), q(.92, -.35, .005), q(-.92, -.2, .005)], PAINT, land)
    text(s, title, w*1.5/max(6, len(title)), q(0, -.85, .003), r, u, PAINT, BLK, 1)
def mug(s, x, y, z, c): cyl(s, (x, y, z), (x, y, z+.095), .036, .04, 12, PAINT, c); cyl(s, (x, y, z+.0955), (x, y, z+.0965), .033, None, 12, PAINT, (.06, .035, .02)); [box(s, (x+.052, y, z+q), (.03, .012, .012), PAINT, c) for q in (.03, .07)]; box(s, (x+.066, y, z+.05), (.012, .012, .05), PAINT, c)
def books(s, x, y, z, n, rnd, d=V((1, 0, 0))):
    for i in range(n): t, h = rnd.uniform(.022, .045), rnd.uniform(.17, .24); x += t; box(s, (x-t/2, y, z+h/2), (t-.003, .15, h), PAINT, rnd.choice(((.45, .08, .05), (.08, .18, .30), (.55, .42, .14), (.10, .24, .14), (.6, .58, .5), (.2, .1, .22))))
def plant(s, x, y, z, h, rnd):
    cyl(s, (x, y, z), (x, y, z+.15), .075, .10, 14, PAINT, (.55, .22, .10)); cyl(s, (x, y, z+.13), (x, y, z+.152), .09, .092, 14, PAINT, (.05, .03, .02))
    for i in range(13):
        a = i*2.4+rnd.uniform(-.3, .3); L = h*rnd.uniform(.6, 1.); d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)); lean = rnd.uniform(.25, .75)
        surf(s, lambda u, v: V((x, y, z+.14))+d*L*lean*v*v*1.1+V((0, 0, 1))*L*(v-.38*lean*v*v*1.3)+w*(u-.5)*.075*math.sin(math.pi*min(1, v*.92+.08))+V((0, 0, .012))*abs(u-.5), 2, 5, CLOTH, shade((.10, .30, .07), rnd.uniform(.7, 1.3)), True)
def boots(s, x, y, c, turn=0.):
    q = M.Translation((x, y, 0)) @ M.Rotation(turn, 4, 'Z'); s.mat(q)
    for k in (-.07, .07): box(s, (k, .05, .045), (.10, .28, .09), CLOTH, c, .025); box(s, (k, -.03, .17), (.10, .13, .20), CLOTH, c, .03); box(s, (k, .05, .012), (.11, .30, .024), PAINT, BLK)
    s.mat(M())
def jacket(s, x, y, z, c, rnd):
    """hanging from a hook on a wall that faces +y"""
    ph = rnd.uniform(0, 6); cyl(s, (x, y, z+.03), (x, y+.08, z+.05), .012, None, 6, PAINT, STEEL)
    def f(u, v): a = math.pi*u; w = .10+.13*min(1, v*3.2)+.02*v; return V((x-w*math.cos(a)*(1+.03*math.sin(9*v+ph)), y+.01+(.05+.05*math.sin(math.pi*min(1, v+.1)))*math.sin(a)+.012*math.sin(6*a+ph)*v, z-.82*v))
    surf(s, f, 16, 10, CLOTH, c, True)
    for k in (-1, 1): surf(s, lambda u, v: V((x+k*(.20+.045*v)+.05*math.cos(2*math.pi*u)*k, y+.06+.045*math.sin(2*math.pi*u), z-.09-.62*v)), 8, 4, CLOTH, shade(c, .85), True)
    box(s, (x, y+.115, z-.34), (.012, .012, .5), PAINT, STEEL)
def guitar(s, x, y, turn):
    """leaning on a wall behind it (-y side)"""
    s.mat(M.Translation((x, y, .03)) @ M.Rotation(turn, 4, 'Z') @ M.Rotation(-.20, 4, 'X')); n = 28; w = lambda t: .19*math.sin(math.pi*t)**.55*(1-.30*math.exp(-((t-.58)/.12)**2)); out = [(w(i/n), .50*i/n) for i in range(n+1)]; out = out+[(-a, b) for a, b in out[-2:0:-1]]
    f = [(a, .05, b) for a, b in out]; b_ = [(a, -.05, b) for a, b in out]; s.face(f[::-1], PAINT, (.62, .32, .10)); s.face(b_, PAINT, (.30, .13, .05))
    for i in range(len(out)): j = (i+1) % len(out); s.face([b_[j], b_[i], f[i], f[j]][::-1], PAINT, (.30, .13, .05))
    disc(s, (0, .052, .31), (-1, 0, 0), (0, 0, 1), .045, PAINT, BLK); box(s, (0, .055, .74), (.055, .03, .62), PAINT, (.12, .06, .03)); box(s, (0, .05, 1.11), (.085, .03, .15), PAINT, (.12, .06, .03), .01); box(s, (0, .058, .15), (.13, .012, .025), PAINT, BLK)
    for k in range(6): box(s, ((k-2.5)*.008, .072, .62), (.0015, .0015, .94), PAINT, STEEL)
    s.mat(M())
def cat(s, x, y, z):
    """ship's cat, asleep"""
    G, D = (.55, .24, .06), (.40, .15, .035)
    def body(u, v): a = 5.2*v-.5; t = math.sin(math.pi*min(1, .10+v*.87))**.5; r = .078*t*(1.1-.25*v); c_ = V((x+.092*math.cos(a), y+.092*math.sin(a), z+.075)); o = V((math.cos(a), math.sin(a), 0)); b = 2*math.pi*u; return c_+o*r*math.cos(b)+V((0, 0, r*math.sin(b)*(.95)))
    surf(s, lambda u, v: body(1-u, v), 14, 22, CLOTH, G); h = V((x+.135, y-.10, z+.085)); blob(s, h, (.072, .066, .060), CLOTH, G, 1., 14); blob(s, h+V((.040, -.044, -.016)), (.030, .028, .022), CLOTH, (.75, .62, .48), 1., 10)
    for k in (-1, 1): e = h+V((.034*k+.004, .034*k-.004, .040)); cyl(s, e, e+V((.004*k, .004*k, .055)), .027, .002, 4, CLOTH, D, False)
    surf(s, lambda u, v: V((x+(.17-.02*v)*math.cos(3.6+2.4*v)+.019*(1-.5*v)*math.cos(-2*math.pi*u)*math.cos(3.6+2.4*v), y+(.17-.02*v)*math.sin(3.6+2.4*v)+.019*(1-.5*v)*math.cos(-2*math.pi*u)*math.sin(3.6+2.4*v), z+.022+.019*math.sin(-2*math.pi*u))), 8, 12, CLOTH, D, True)
    for k in (-1, 1): e = h+V((.040, -.044, .010))+V((.026, .026, 0))*k; blob(s, e, (.012, .012, .004), CLOTH, BLK, 1., 6)          # shut eyes

def belongings(s, v):
    import random; rnd = random.Random(f'cabin{v}'); i = 'ABC'.index(v); TZ = .766; CZ_ = .924
    P = [((.12, .22, .32), (.34, .12, .08), (.30, .31, .20), (.42, .36, .24)), ((.36, .10, .06), (.12, .25, .19), (.50, .34, .10), (.16, .17, .26)), ((.20, .26, .15), (.46, .20, .07), (.12, .19, .30), (.38, .33, .27))][i]
    unmade = ((0,), (1, 3), (2,))[i]
    for n in range(4): blanket(s, -1 if n < 2 else 1, n % 2, P[n], rnd, n not in unmade)
    for n, a, b in (((1, BY0, 1.25), (2, BY0, 1.0)), ((0, BY0, 2.1), (3, BY0, .95)), ((3, BY0, 1.9), (0, BY0, .95)))[i]: curtain(s, -1 if n < 2 else 1, n % 2, a, b, shade(P[(n+1) % 4], .8))
    # rug
    rc = ((.34, .10, .06), (.10, .17, .25), (.36, .27, .12))[i]
    for k, (a, c) in enumerate(((0, rc), (.10, LINEN), (.14, rc), (.42, shade(rc, 1.6)))): s.face([(-1.75+a, -.35+a, .014+k*.003), (1.75-a, -.35+a, .014+k*.003), (1.75-a, 2.1-a, .014+k*.003), (-1.75+a, 2.1-a, .014+k*.003)], CLOTH, c)
    # posters on the washroom's outer wall, inside bunks and by the lockers
    L_, R_ = (0, -1, 0), (0, 1, 0); W = [(('VISIT TITAN', (.70, .34, .10), (.30, .12, .06), (.92, .74, .40), 0), ('EUROPA DIVE', (.05, .12, .22), (.55, .66, .72), (.80, .86, .90), 2)), (('MARS LOWLANDS', (.80, .52, .30), (.42, .14, .06), (.95, .88, .70), 0), ('ORBITAL REGATTA', (.10, .26, .34), (.14, .42, .48), (.95, .70, .25), 1)), (('CERES JAZZ', (.14, .06, .16), (.62, .20, .14), (.95, .62, .20), 2), ('HOME', (.40, .62, .70), (.12, .26, .10), (.96, .86, .50), 0))][i]
    poster(s, (WX+.08, -2.52, 1.62), R_, .52, .74, *W[0]); poster(s, (-2.62, WY, 1.66), (-1, 0, 0), .54, .76, *W[1])
    # table
    if i == 0:                             # chess, two mugs, tablet
        for a in range(8):
            for b in range(8): s.face([(-.2+a*.05, 1.22+b*.05, TZ+.006), (-.15+a*.05, 1.22+b*.05, TZ+.006), (-.15+a*.05, 1.27+b*.05, TZ+.006), (-.2+a*.05, 1.27+b*.05, TZ+.006)], PAINT, (.10, .06, .04) if (a+b) % 2 else (.70, .60, .44))
        box(s, (0, 1.42, TZ+.002), (.44, .44, .006), PAINT, (.20, .09, .04))
        for a, b, c, h in [(rnd.randrange(8), q, (.72, .66, .52), rnd.choice((.035, .05, .065))) for q in (0, 0, 1, 1, 2, 3)]+[(rnd.randrange(8), q, (.08, .05, .04), rnd.choice((.035, .05, .065))) for q in (7, 7, 6, 6, 5, 4)]: p = V((-.175+a*.05, 1.245+b*.05, TZ+.006)); cyl(s, p, p+V((0, 0, h)), .016, .008, 8, PAINT, c); cyl(s, p+V((0, 0, h)), p+V((0, 0, h+.014)), .011, .006, 8, PAINT, c)
        display(s, 'film', (.62, 1.36, TZ), (.98, .17, 0), (-.17, .98, 0), .20, .20, 0, .012)
        mug(s, -.42, 1.25, TZ, OCH); mug(s, .36, 1.62, TZ, WHT)
    elif i == 1:                           # supper left out
        for x, y, c in ((-.45, 1.3, STEEL), (.4, 1.5, STEEL)): box(s, (x, y, TZ+.012), (.40, .28, .022), PAINT, c, .01); cyl(s, (x-.09, y, TZ+.024), (x-.09, y, TZ+.055), .05, .068, 14, PAINT, CREAM); cyl(s, (x-.09, y, TZ+.0555), (x-.09, y, TZ+.0565), .062, None, 14, PAINT, (.50, .22, .05)); box(s, (x+.10, y+.03, TZ+.035), (.11, .09, .03), PAINT, (.56, .38, .17), .012); box(s, (x+.09, y-.08, TZ+.028), (.15, .012, .006), PAINT, STEEL)
        display(s, 'nav', (.02, 1.68, TZ), (-1, 0, 0), (0, -1, 0), .32, .16, 0, .012)
        mug(s, -.12, 1.55, TZ, (.10, .28, .32)); mug(s, .08, 1.22, TZ, OCH); cyl(s, (0, 1.42, TZ), (0, 1.42, TZ+.18), .035, .032, 12, PAINT, (.45, .06, .04)); cyl(s, (0, 1.42, TZ+.18), (0, 1.42, TZ+.23), .013, None, 8, PAINT, WHT)
    else:                                  # model kit in progress
        box(s, (0, 1.42, TZ+.003), (.72, .5, .006), CLOTH, (.10, .22, .16)); cyl(s, (-.12, 1.42, TZ+.05), (.16, 1.42, TZ+.05), .035, .025, 12, PAINT, WHT); blob(s, (-.14, 1.42, TZ+.05), (.05, .04, .04), PAINT, OCH); [box(s, (.02, 1.42+k*.09, TZ+.05), (.12, .11, .008), PAINT, WHT) for k in (-1, 1)]
        for k in range(7): box(s, (rnd.uniform(-.3, .3), 1.42+rnd.choice((-.19, .19))+rnd.uniform(-.03, .03), TZ+.010), (rnd.uniform(.02, .06), rnd.uniform(.01, .03), .008), PAINT, rnd.choice((WHT, GREY, OCH)))
        for k, c in enumerate(((.6, .1, .05), (.1, .3, .5), (.7, .6, .1))): cyl(s, (.48+k*.06, 1.58, TZ), (.48+k*.06, 1.58, TZ+.04), .022, None, 10, PAINT, c)
        display(s, 'service', (-.50, 1.28, TZ), (.96, -.28, 0), (.28, .96, 0), .36, .18, 0, .012)
        mug(s, -.6, 1.5, TZ, WHT)
    # window sill and bench: plants, books, cushions, cat
    zb = .53; plant(s, (-3.12, 3.05, -1.62)[i], 2.72, zb, (.55, .7, .5)[i], rnd); books(s, (1.35, -1.9, 1.7)[i], 2.80, zb, (9, 7, 11)[i], rnd)
    for x, c, t in ((((-1.2, P[1], .3), (2.7, P[3], -.2)), ((.6, P[2], .2),), ((-.4, P[1], .4), (-2.9, P[2], -.3)))[i]): blob(s, (x, 2.78, zb+.16), (.21, .085, .19), CLOTH, c, .7, 16, t)
    if i == 2: cat(s, .55, 2.62, zb+.002)
    # floor: boots, bag, guitar, ball
    boots(s, 3.12, (.75, 1.6, 2.0)[i], (.09, .07, .06), 1.4); boots(s, -3.16, (1.9, 1.1, .85)[i], (.24, .14, .07), -1.7)
    if i == 0: guitar(s, -2.75, WY+.10, 0.)
    if i == 1: blob(s, (-3.1, WY+.28, .19), (.42, .19, .19), CLOTH, (.16, .20, .14), .8, 20); [cyl(s, (-3.1+k*.18, WY+.12, .36), (-3.1+k*.18, WY+.44, .36), .014, None, 6, CLOTH, BLK) for k in (-1, 1)]; blob(s, (1.45, 2.15, .12), (.12, .12, .12), PAINT, (.62, .30, .08), 1., 18)
    if i == 2: box(s, (-3.0, WY+.22, .17), (.62, .36, .34), PAINT, (.20, .28, .20), .02); [box(s, (-3.0+k*.2, WY+.41, .2), (.05, .03, .08), PAINT, STEEL) for k in (-1, 1)]; text(s, 'PRIVATE', .08, (-3.0, WY+.402, .12), (-1, 0, 0), (0, 0, 1), PAINT, WHT, 1)
    # coat by the bunk ladder, things on the counter, towel
    jacket(s, -4.36, WY+.01, 1.60, P[i], rnd)
    s.mat(M.Translation((HX-.31, -1.0, 0))); mug(s, 0, .72, CZ_, P[1]); mug(s, .02, .60, CZ_, WHT); cyl(s, (.08, -.02, CZ_), (.08, -.02, CZ_+.2), .045, None, 12, PAINT, (.62, .60, .5)); cyl(s, (.1, .1, CZ_), (.1, .1, CZ_+.15), .04, None, 12, PAINT, (.42, .10, .05)); s.mat(M())
    surf(s, lambda u, v: V((-2.62+.36*(u-.5), WY-.105-.012*math.sin(u*19), 1.55-.62*v)), 12, 2, CLOTH, P[2], True); cyl(s, (-2.86, WY-.10, 1.56), (-2.38, WY-.10, 1.56), .012, None, 6, PAINT, STEEL)
