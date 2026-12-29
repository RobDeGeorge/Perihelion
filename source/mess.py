"""Mess hall: servery and open kitchen at one end, window booths and long tables in the middle, a round table at the other end.
Room space: x along the outer wall (-16.65..16.65), y from the corridor (-3) to the windows (+3), z up from the floor.
Three settings (A supper, B birthday, C between meals) share one room, so five halls need one model."""
from cabin import *
HX = 16.65; WINX = [1.6*i for i in range(-9, 10)]; DW = .55, 2.15                       # corridor door: half width, height
BOOTHS = (-8., -4.8, -1.6, 1.6, 4.8); LONG = ((-9.2, -6.1), (-5.5, -2.4), (2.4, 5.5)); LY = -1.15
RND = (-13.4, .45); TEAL = (.10, .30, .32); TRAY = (.62, .30, .09); STAIN = (.52, .54, .56); UP = V((0, 0, 1)); EAST, WEST, NORTH, SOUTH = V((1, 0, 0)), V((-1, 0, 0)), V((0, 1, 0)), V((0, -1, 0))
# reading directions for a surface that faces: the corridor (-y), the windows (+y), the servery (+x), the round table (-x)
F_S, F_N, F_E, F_W = EAST, WEST, NORTH, SOUTH
def turned(s, x, y, a, z=0.): s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'))
def cbox(col, lo, hi, m=None): lo, hi = V(lo), V(hi); col.mat(m or M()); box(col, (lo+hi)/2, hi-lo); col.mat(M())

def room(s, col):
    s.fine = (.8, 1.2); shell(s, col); windows(s, col); window_trim(s); ceiling(s)
    for i, x in enumerate(BOOTHS): booth(s, col, x, i)
    for x in [(a+b)/2 for a, b in zip(BOOTHS, BOOTHS[1:])]: planter(s, col, x)
    for a, b in LONG: long_table(s, col, a, b)
    round_table(s, col); corridor_wall(s, col); end_wall(s, col); servery(s, col); kitchen(s, col)

def shell(s, col, HX=HX, path=(-10.6, 8.6), c=CREAM, trim=OCH, floor=(FLOOR, WARM), mat=HULL):
    for t in (s, col): t.face([(-HX, -HY, 0), (HX, -HY, 0), (HX, HY, 0), (-HX, HY, 0)], *floor)
    w, h = DW; wall(s, col, 'y', -HY, .06, -HX, HX, 0, CEIL, [(-w, w, 0, h)], mat, c); y = -HY+.06
    for k in (-1, 1): solid(s, col, (min(k*w, k*(w+.16)), y, 0), (max(k*w, k*(w+.16)), y+.07, h+.14), PAINT, trim)
    box(s, (0, y+.035, h+.25), (2*w+.32, .07, .24), PAINT, trim); text(s, 'CORRIDOR', .13, (0, y+.072, h+.25), F_N, UP, PAINT, BLK, 2)
    for k in (-1, 1): keys(s, (k*(w+.36), y, 1.30), F_N, UP, .16, .20, 3, 4, .35); box(s, (k*(w+.36), y+.012, 1.47), (.16, .024, .04), GREEN)
    for x in (1, -1): wall(s, col, 'x', x*HX-(.05 if x > 0 else 0), .05, -HY, HY, 0, CEIL, (), mat, c)
    # painted walkway from the door to the servery
    for y0 in (-.02, .50) if path else (): s.face([(path[0], y0, .004), (path[1], y0, .004), (path[1], y0+.05, .004), (path[0], y0+.05, .004)], PAINT, YEL)

def windows(s, col, HX=HX, WINX=WINX, c=CREAM, rim=(.62, .60, .54), mat=HULL):
    wall(s, None, 'y', HY-.08, .08, -HX, HX, 0, CEIL, [(x-WW/2, x+WW/2, SILL, HEAD) for x in WINX], mat, c); cbox(col, (-HX, HY-.08, 0), (HX, HY, CEIL))
    for x in WINX:
        x0, x1, y0, y1 = x-WW/2, x+WW/2, HY, HY+.52
        for p, q in (((x0, SILL), (x1, SILL)), ((x1, SILL), (x1, HEAD)), ((x1, HEAD), (x0, HEAD)), ((x0, HEAD), (x0, SILL))): s.face([(p[0], y0-.08, p[1]), (q[0], y0-.08, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], PAINT, (.34, .35, .35))
        frame_y(s, HY-.08, x0, x1, SILL, HEAD, .10, .06, SKIN, rim, .13); s.face([(x0, y1-.02, SILL), (x1, y1-.02, SILL), (x1, y1-.02, HEAD), (x0, y1-.02, HEAD)], GLASS); box(s, (x, HY-.11, HEAD+.18), (WW+.1, .10, .12), PAINT, GUN, .02)
def window_trim(s):
    box(s, (-3.4, HY-.095, 1.02), (26.2, .03, .09), PAINT, OCH)
    for i, x in enumerate((-15.2, -10.4, 7.2)): display(s, ('life', 'comms', 'log')[i], (x, HY-.08, 1.95), F_S, UP, .30, .30, 5)

def ceiling(s, HX=HX, last=14.5, vents=[-14.4+i*4.8 for i in range(7)], beams=range(-4, 5), lights=None, c=(STEEL, GREY, GUN), top=(MECH, STEEL), pipes=((-1.85, .09, RUST), (-1.66, .05, STEEL), (.62, .07, OCH), (.80, .045, STEEL), (1.75, .13, STEEL)), mat=HULL):
    cx, c0, c1, up = HX-.65, -2.1, 2.1, 3.32
    for a, b, e, f in ((-HX, -cx, -HY, HY), (cx, HX, -HY, HY), (-cx, cx, -HY, c0), (-cx, cx, c1, HY)): s.face([(a, f, CEIL), (b, f, CEIL), (b, e, CEIL), (a, e, CEIL)], mat, c[0])
    s.face([(-cx, c1, up), (cx, c1, up), (cx, c0, up), (-cx, c0, up)], *top)
    for p, q in (((-cx, c0), (cx, c0)), ((cx, c0), (cx, c1)), ((cx, c1), (-cx, c1)), ((-cx, c1), (-cx, c0))): s.face([(*q, CEIL), (*p, CEIL), (*p, up), (*q, up)], mat, c[1])
    for i in beams: box(s, (i*3.2, 0, up-.07), (.22, c1-c0, .14), mat, c[2])
    for x in lights if lights is not None else [i*3.2+1.6 if i < 4 else last for i in range(-4, 5)]:
        for y in (-1.25, .15): box(s, (x, y, up-.06), (1.9, .34, .08), PAINT, STEEL, .015); box(s, (x, y, up-.105), (1.75, .22, .02), BAY)
    for y, r, pc in pipes: cyl(s, (-cx, y, up-.17), (cx, y, up-.17), r, None, 12, PAINT, pc, False); [cyl(s, (x, y, up-.17), (x+.08, y, up-.17), r+.02, None, 12, PAINT, GUN) for x in (-12.2, -5.8, .6, 7.0, 13.4) if abs(x) < cx-.1]
    for x in vents: box(s, (x, -2.55, CEIL-.02), (.7, .34, .04), PAINT, GUN, .01); [box(s, (x, -2.55+(k-1.5)*.075, CEIL-.043), (.6, .025, .012), PAINT, STEEL) for k in range(4)]

def pendant(s, x, y, z, top, c, r=.22): cyl(s, (x, y, z+.2), (x, y, top), .010, None, 6, PAINT, BLK, False); bell(s, (x, y, z+.22), (x, y, z), .05, r, 16, PAINT, c, WHT); cyl(s, (x, y, z+.03), (x, y, z+.05), r*.62, None, 14, BAY, OFF)
def caddy(s, x, y, z):
    """salt, pepper, two sauces and napkins"""
    box(s, (x, y, z+.012), (.22, .13, .02), PAINT, GUN, .005); box(s, (x, y+.025, z+.07), (.12, .05, .10), PAINT, STEEL, .008); box(s, (x, y+.025, z+.10), (.10, .03, .10), CLOTH, WHT)
    for dx, dy, h, c in ((-.075, -.03, .12, (.55, .05, .03)), (-.025, -.035, .12, (.70, .48, .06)), (.03, -.035, .06, WHT), (.07, -.035, .06, BLK)): cyl(s, (x+dx, y+dy, z+.02), (x+dx, y+dy, z+.02+h), .017, .013, 8, PAINT, c); cyl(s, (x+dx, y+dy, z+.02+h), (x+dx, y+dy, z+.035+h), .010, .006, 8, PAINT, STEEL)

def booth(s, col, x, i):
    y0, y1 = .82, HY-.08; c = shade(PAD, (1, .92, 1.05, .96, 1)[i])
    box(s, (x, 1.82, .735), (.84, 1.96, .05), PAINT, CREAM, .02); box(s, (x, 1.82, .70), (.76, 1.88, .03), PAINT, GUN); box(s, (x, 1.82, .735), (.856, 1.80, .02), PAINT, STEEL)
    for y in (1.2, 2.45): cyl(s, (x, y, 0), (x, y, .70), .055, None, 12, PAINT, STEEL, False); cyl(s, (x, y, 0), (x, y, .025), .24, .22, 16, PAINT, GUN)
    cbox(col, (x-.42, .84, 0), (x+.42, y1, .78))
    for k in (-1, 1):
        lo = lambda a, b: (min(x+k*a, x+k*b), max(x+k*a, x+k*b)); a, b = lo(.56, 1.14); solid(s, col, (a, y0, .06), (b, y1, .40), HULL, GREY); box(s, ((a+b)/2, (y0+y1)/2, .03), (b-a-.08, y1-y0-.04, .06), PAINT, BLK)
        a, b = lo(1.14, 1.26); solid(s, col, (a, y0-.03, 0), (b, y1, 1.16), HULL, NAVY_); box(s, ((a+b)/2, (y0+y1)/2-.015, 1.18), (.16, y1-y0+.05, .05), PAINT, OCH, .015)
        for q in range(3): y = y0+(q+.5)*(y1-y0)/3; w = (y1-y0)/3-.02; box(s, (x+k*.84, y, .46), (.58, w, .12), CLOTH, c, .04); box(s, (x+k*1.08, y, .82), (.12, w, .56), CLOTH, shade(c, 1.08), .04)
        cyl(s, (x+k*1.20, y0-.035, .62), (x+k*1.20, y0-.05, .62), .05, None, 12, STRIP)
    pendant(s, x, 1.75, 1.98, CEIL, OCH); text(s, str(i+1), .15, (x+1.20, y0-.036, .94), F_S, UP, PAINT, WHT, 2); caddy(s, x, 2.62, .76)
    display(s, ('mail', 'match', 'planet', 'menu', 'film')[i], (x, 2.80, 1.02), F_S, UP, .52 if i in (1, 3) else .28, .26, 5, .015)
NAVY_ = (.10, .13, .19)
def planter(s, col, x):
    y0, y1, h = .79, HY-.08, .92; w = .34; solid(s, None, (x-w, y0, 0), (x+w, y1, h), HULL, (.44, .43, .40)); cbox(col, (x-w, y0, 0), (x+w, y1, 1.2)); box(s, (x, (y0+y1)/2, h+.006), (2*w-.10, y1-y0-.10, .012), CLOTH, (.05, .032, .02))
    for a, b, c, d in ((x-w, x-w+.05, y0, y1), (x+w-.05, x+w, y0, y1), (x-w, x+w, y0, y0+.05), (x-w, x+w, y1-.05, y1)): box(s, ((a+b)/2, (c+d)/2, h+.02), (b-a, d-c, .05), PAINT, STEEL)
    k = random.Random(x)
    for j in range(5): plant(s, x+k.uniform(-.12, .12), y0+.24+j*.40, h-.13, k.uniform(.38, .62), k)
    keys(s, (x-.14, y0, .66), F_S, UP, .16, .10, 3, 2, .5); box(s, (x+.12, y0-.006, .66), (.22, .012, .10), PAINT, GUN); text(s, 'WATERED', .035, (x+.12, y0-.013, .66), F_S, UP, PAINT, GREEN_, 1); box(s, (x, y0-.004, .30), (.5, .012, .3), MECH, DARK)
GREEN_ = (.4, .8, .45)
def stool(s, x, y, c, h=.46): cyl(s, (x, y, 0), (x, y, h-.06), .035, None, 10, PAINT, STEEL, False); cyl(s, (x, y, 0), (x, y, .02), .17, .15, 14, PAINT, GUN); cyl(s, (x, y, h-.07), (x, y, h), .165, .18, 16, CLOTH, c); cyl(s, (x, y, h-.075), (x, y, h-.065), .175, None, 16, PAINT, STEEL)
def long_table(s, col, a, b):
    m = (a+b)/2; L = b-a; box(s, (m, LY, .735), (L, .78, .05), PAINT, CREAM, .02); box(s, (m, LY, .735), (L-.16, .796, .02), PAINT, STEEL); box(s, (m, LY, .69), (L-.2, .12, .06), PAINT, GUN); box(s, (m, LY, .7615), (L-.3, .10, .003), PAINT, TEAL)
    for x in (a+.55, b-.55): box(s, (x, LY, .35), (.10, .34, .68), PAINT, STEEL, .02); box(s, (x, LY, .02), (.18, .66, .04), PAINT, GUN, .01)
    cbox(col, (a, LY-.38, 0), (b, LY+.38, .78))
    for i in range(5):
        for k in (-1, 1): x, y = a+(i+.5)*L/5, LY+k*.66; stool(s, x, y, TEAL if (i+k) % 2 else PAD); cbox(col, (x-.13, y-.13, 0), (x+.13, y+.13, .46))
    for x in (a+L*.25, b-L*.25): caddy(s, x, LY, .762)
    for x in (a+L*.2, m, b-L*.2): pendant(s, x, LY, 2.15, 3.3, TEAL, .18)

def round_table(s, col):
    X, Y = RND; c = (.70, .67, .58); cyl(s, (X, Y, .70), (X, Y, .76), 1.05, None, 40, PAINT, CREAM); cyl(s, (X, Y, .715), (X, Y, .745), 1.065, None, 40, PAINT, OCH, False); cyl(s, (X, Y, 0), (X, Y, .70), .42, .24, 24, HULL, NAVY_); cyl(s, (X, Y, 0), (X, Y, .04), .56, .54, 24, PAINT, GUN); cyl(s, (X, Y, .76), (X, Y, .775), .36, None, 28, PAINT, GUN); cyl(s, (X, Y, .775), (X, Y, .78), .33, None, 28, STRIP); cyl(s, (X, Y, .775), (X, Y, .786), .30, None, 28, PAINT, GUN)
    for i in range(8):
        a = math.pi*(i+.5)/4; turned(col, X, Y, a); box(col, (.50, 0, .39), (1.0, .82, .78)); col.mat(M())
    n = 15; a0, a1 = math.radians(-28), math.radians(208); w = (a1-a0)/n
    for i in range(n):
        a = a0+(i+.5)*w; turned(s, X, Y, a); hw = math.tan(w/2); sh = shade(c, 1 if i % 2 else .95)
        for r0, r1, z0, z1, m, q, ch in ((1.42, 1.96, .05, .40, HULL, NAVY_, 0), (1.40, 1.92, .40, .52, CLOTH, sh, .04), (1.84, 1.98, .50, 1.06, CLOTH, sh, .04), (1.98, 2.10, 0, 1.12, HULL, NAVY_, 0), (1.94, 2.13, 1.12, 1.16, PAINT, OCH, .01)): box(s, ((r0+r1)/2, 0, (z0+z1)/2), (r1-r0, 2*hw*(r1 if ch == 0 else r1-.02)-(.0 if ch == 0 else .012), z1-z0), m, q, ch)
        turned(col, X, Y, a); box(col, (1.75, 0, .55), (.70, 2*hw*1.95, 1.1)); col.mat(M())
    s.mat(M())
    for i in range(28):                                       # ring lamp
        turned(s, X, Y, 2*math.pi*i/28, 2.30); hw = math.tan(math.pi/28); box(s, (.86, 0, 0), (.16, 2*hw*.945, .10), PAINT, STEEL); box(s, (.86, 0, -.055), (.10, 2*hw*.91, .015), BAY)
    s.mat(M()); [cyl(s, (X+.86*math.cos(a), Y+.86*math.sin(a), 2.34), (X+.3*math.cos(a), Y+.3*math.sin(a), 3.3), .010, None, 6, PAINT, BLK, False) for a in (.5, 2.1, 3.67, 5.24)]
    s.face([(X+2.6*math.cos(2*math.pi*i/40), Y+2.35*math.sin(2*math.pi*i/40), .005) for i in range(40)], CLOTH, (.16, .09, .07)); s.face([(X+2.45*math.cos(2*math.pi*i/40), Y+2.2*math.sin(2*math.pi*i/40), .008) for i in range(40)], CLOTH, (.24, .12, .08))

def clock(s, x, z, name, h, m):
    y = -HY+.06; cyl(s, (x, y, z), (x, y+.04, z), .17, None, 24, PAINT, GUN); cyl(s, (x, y+.04, z), (x, y+.043, z), .15, None, 24, PAINT, WHT)
    for i in range(12): a = math.pi*i/6; p = V((x-.125*math.sin(a), y+.0445, z+.125*math.cos(a))); box(s, p, (.010, .003, .010) if i % 3 else (.018, .003, .018), PAINT, BLK)
    for a, L, w in ((2*math.pi*(h+m/60)/12, .075, .012), (2*math.pi*m/60, .11, .007)): d = V((-math.sin(a), 0, math.cos(a))); obox(s, V((x, y+.047, z))+d*L*.45, d, -NORTH.cross(d), NORTH, L*.55, w/2, .003, PAINT, BLK)
    cyl(s, (x, y+.045, z), (x, y+.054, z), .012, None, 10, PAINT, OCH); text(s, name, .06, (x, y+.004, z-.25), F_N, UP, PAINT, GUN, 1)
def corridor_wall(s, col):
    y = -HY+.06; W = lambda x, z: V((x, y, z))
    for a, b in ((-10.0, -1.35), (1.35, 6.0)): box(s, ((a+b)/2, y+.015, .98), (b-a, .03, .10), PAINT, OCH); box(s, ((a+b)/2, y+.012, .46), (b-a-.3, .024, .62), PAINT, TEAL, .01)
    text(s, 'EAT FAST. FLY SLOW.', .34, W(-3.9, 2.55)+NORTH*.003, F_N, UP, PAINT, RUST, 2)
    poster(s, W(-9.3, 1.75), F_N, .62, .90, 'HESPER', (.62, .30, .12), (.22, .08, .05), (.95, .80, .45), 0); poster(s, W(-8.45, 1.75), F_N, .62, .90, 'TARN GATE', (.08, .16, .24), (.16, .34, .38), (.85, .83, .74), 1); poster(s, W(4.95, 1.75), F_N, .62, .90, 'MERIDIAN', (.10, .08, .16), (.30, .14, .20), (.75, .45, .20), 2)
    for i, (n, h, m) in enumerate((('SHIP', 18, 24), ('EARTH', 3, 7), ('MERIDIAN', 11, 52))): clock(s, -7.35+i*.52, 1.85, n, h % 12, m)
    display(s, 'rota', W(-4.75, 1.72), F_N, UP, 1.30, .65, 10); display(s, 'decks', W(-3.45, 1.72), F_N, UP, .62, .62, 6)
    # notice board
    x, z = -2.25, 1.72; box(s, (x, y+.015, z), (1.22, .03, .86), PAINT, GUN); box(s, (x, y+.03, z), (1.14, .012, .78), CLOTH, (.40, .25, .13)); k = random.Random(4)
    for i in range(11): px, pz = x-.45+(i % 4)*.29+k.uniform(-.03, .03), z+.24-(i//4)*.25+k.uniform(-.02, .02); w, h = k.uniform(.10, .13), k.uniform(.08, .11); t = k.uniform(-.09, .09); r = V((-math.cos(t), 0, math.sin(t))); u = V((math.sin(t), 0, math.cos(t))); q = V((px, y+.038+i*.0004, pz)); s.face([q-r*w-u*h, q+r*w-u*h, q+r*w+u*h, q-r*w+u*h], PAINT, k.choice(((.80, .78, .70), (.74, .60, .22), (.35, .52, .58), (.72, .40, .32)))); [s.face([q-r*w*.75+u*(h*(.5-j*.3)-.005)+NORTH*.0006, q+r*w*k.uniform(.1, .7)+u*(h*(.5-j*.3)-.005)+NORTH*.0006, q+r*w*.1+u*(h*(.5-j*.3)+.005)+NORTH*.0006, q-r*w*.75+u*(h*(.5-j*.3)+.005)+NORTH*.0006], PAINT, BLK) for j in range(3)]; cyl(s, q+u*h*.85, q+u*h*.85+NORTH*.014, .009, None, 8, PAINT, (.6, .06, .04))
    display(s, 'menu', W(2.75, 1.72), F_N, UP, 1.30, .65, 10); display(s, 'mail', W(4.05, 1.72), F_N, UP, .62, .62, 6)
    # tray return
    x = -11.15; solid(s, col, (x-.8, y, 0), (x+.8, y+.55, 2.3), HULL, GREY); f = y+.55; box(s, (x, f+.004, 1.18), (1.3, .014, .52), PAINT, BLK); box(s, (x, f+.10, .90), (1.36, .22, .04), PAINT, STAIN, .01); [cyl(s, (x-.62+i*.103, f+.01, .935), (x-.62+i*.103, f+.20, .935), .018, None, 8, PAINT, STEEL) for i in range(13)]
    for i in range(6): box(s, (x+.34, f+.11, .965+i*.022), (.42, .30, .016), PAINT, TRAY, .006)
    for i in range(3): box(s, (x-.32, f+.012, 1.02+i*.14), (.5, .012, .012), PAINT, STEEL)
    box(s, (x, f+.03, 1.50), (1.5, .06, .14), PAINT, OCH, .01); text(s, 'TRAY RETURN', .09, (x, f+.061, 1.50), F_N, UP, PAINT, BLK, 1); display(s, 'service', (x-.12, f, 1.92), F_N, UP, .84, .42, 8); keys(s, (x+.55, f, 1.92), F_N, UP, .20, .30, 3, 5, .35); box(s, (x, f+.004, .45), (1.3, .012, .5), MECH, DARK)
    # vending machines
    for i, x in enumerate((6.72, 7.72)):
        solid(s, col, (x-.46, y, .05), (x+.46, y+.72, 2.08), SKIN, ((.42, .09, .05), TEAL)[i], .03); f = y+.72; box(s, (x+.10, f+.002, 1.22), (.62, .02, 1.36), PAINT, BLK, .005); k = random.Random(i+7)
        for r in range(5):
            z = .66+r*.26; box(s, (x+.10, f+.030, z-.018), (.58, .055, .014), PAINT, STEEL); [box(s, (x-.13+q*.115, f+.034, z+.065+(q % 2)*.012), (.075, .035, .14+(q % 2)*.024), PAINT, k.choice(((.65, .12, .06), (.72, .52, .10), (.12, .34, .42), (.62, .60, .54), (.20, .42, .16), (.38, .16, .34))), .006) for q in range(5)]; box(s, (x+.10, f+.016, z+.205), (.56, .006, .012), WHITE)
        s.face([(x+.42, f+.075, .54), (x-.22, f+.075, .54), (x-.22, f+.075, 1.90), (x+.42, f+.075, 1.90)], GLASS); [box(s, (x+dx, f+.04, 1.22), (.025, .08, 1.40), PAINT, STEEL) for dx in (.43, -.23)]; [box(s, (x+.10, f+.04, z), (.68, .08, .025), PAINT, STEEL) for z in (.53, 1.91)]
        screen(s, 'drinks' if i else 'comms', (x-.345, f+.003, 1.62), F_N, UP, .17, .17); keys(s, (x-.345, f, 1.38), F_N, UP, .15, .20, 3, 4, .3); box(s, (x-.345, f+.006, 1.18), (.10, .012, .02), PAINT, BLK); box(s, (x+.10, f+.01, .32), (.56, .02, .20), PAINT, GUN, .008); text(s, ('SNACKS', 'COLD')[i], .10, (x, f+.003, 1.995), F_N, UP, PAINT, WHT, 1)
    # coffee
    x = 8.72; solid(s, col, (x-.42, y, 0), (x+.42, y+.58, .90), HULL, NAVY_); box(s, (x, y+.30, .915), (.88, .64, .04), PAINT, STAIN, .01); box(s, (x-.05, y+.24, 1.20), (.62, .38, .52), PAINT, STAIN, .03); display(s, 'drinks', (x+.10, y+.43, 1.33), F_N, UP, .18, .18, 0, .012); keys(s, (x-.18, y+.43, 1.33), F_N, UP, .16, .16, 3, 3, .5)
    for dx in (-.15, .12): cyl(s, (x+dx, y+.46, 1.10), (x+dx, y+.46, 1.17), .018, .026, 8, PAINT, GUN); mug(s, x+dx, y+.47, .945, WHT)
    box(s, (x-.02, y+.47, .941), (.56, .16, .012), PAINT, GUN); [cyl(s, (x+.33, y+.16+j*.11, .936), (x+.33, y+.16+j*.11, .936+.05*n), .038, .044, 10, PAINT, c) for j, n, c in ((0, 6, WHT), (1, 4, OCH), (2, 5, WHT))]; text(s, 'COFFEE', .10, (x, y+.003, 1.62), F_N, UP, PAINT, GUN, 1)

def end_wall(s, col):
    x = -HX+.05; box(s, (x+.03, .2, 1.85), (.06, 3.7, 1.95), PAINT, GUN, .01); display(s, 'match', (x+.06, .2, 1.88), F_E, UP, 3.3, 1.65, 0, .05); keys(s, (x+.06, .2, .965), F_E, UP, 1.2, .07, 20, 1, .3); [box(s, (x+.06, .2+k*2.12, 1.85), (.12, .30, 1.0), PAINT, BLK, .02) or [cyl(s, (x+.12, .2+k*2.12, z), (x+.13, .2+k*2.12, z), .10, .09, 16, PAINT, GUN) for z in (1.55, 1.83, 2.11)] for k in (-1, 1)]
    solid(s, col, (x, -1.35, 0), (x+.36, 1.75, .55), HULL, NAVY_); box(s, (x+.18, .2, .57), (.40, 3.14, .04), PAINT, OCH, .01); k = random.Random(3)
    for y in (-1.1, -.55, 1.2): shelf_books(s, x+.17, y, .59, 9, k)
    plant(s, x+.18, .45, .59, .42, k)
def shelf_books(s, x, y, z, n, k):
    for i in range(n): t, h = k.uniform(.022, .045), k.uniform(.17, .24); y += t; box(s, (x, y-t/2, z+h/2), (.15, t-.003, h), PAINT, k.choice(((.45, .08, .05), (.08, .18, .30), (.55, .42, .14), (.10, .24, .14), (.6, .58, .5))))

SX0, SX1, SY0, SY1 = 9.62, 10.42, -1.85, 2.92
def servery(s, col):
    L = SY1-SY0; m = (SY0+SY1)/2; solid(s, col, (SX0+.05, SY0, .08), (SX1, SY1, .86), HULL, (.44, .43, .40)); box(s, ((SX0+SX1)/2+.05, m, .04), (SX1-SX0-.1, L-.05, .08), PAINT, BLK); box(s, ((SX0+SX1)/2, m, .885), (SX1-SX0+.06, L, .05), PAINT, STAIN, .012)
    for i in range(6): y = SY0+(i+.5)*L/6; box(s, (SX0+.043, y, .47), (.03, L/6-.04, .66), SKIN, TEAL if i % 2 else (.60, .28, .10), .01)
    for i in range(4): cyl(s, (SX0-.10-i*.075, SY0+.05, .86), (SX0-.10-i*.075, SY1, .86), .013, None, 8, PAINT, STEEL)                # tray rail
    for i in range(5): y = SY0+.15+i*(L-.3)/4; box(s, (SX0-.17, y, .82), (.40, .035, .035), PAINT, STEEL)
    cbox(col, (SX0-.36, SY0, .6), (SX0+.05, SY1, .88)); k = random.Random(9)
    # four hot wells and what is in them
    for i, (c, kind) in enumerate((((.42, .16, .05), 'stew'), ((.80, .74, .56), 'rice'), ((.16, .34, .08), 'greens'), ((.62, .34, .10), 'rolls'))):
        y = SY0+.95+i*.80; x = SX0+.44; box(s, (x, y, .913), (.56, .70, .012), PAINT, STEEL); box(s, (x, y, .921), (.48, .62, .008), PAINT, shade(c, .55))
        if kind == 'stew': surf(s, lambda u, v: V((x-.23+.46*u, y-.30+.60*v, .932+.006*math.sin(19*u+5*v)*math.sin(13*v))), 8, 10, PAINT, c); [blob(s, (x+k.uniform(-.19, .19), y+k.uniform(-.26, .26), .938), (.026, .022, .016), PAINT, k.choice(((.62, .24, .05), (.70, .56, .30), (.30, .12, .06))), .8, 6) for _ in range(26)]
        elif kind == 'rice': surf(s, lambda u, v: V((x-.23+.46*u, y-.30+.60*v, .925+.07*math.sin(math.pi*u)*math.sin(math.pi*v)+.008*math.sin(41*u)*math.sin(37*v))), 12, 14, CLOTH, c)
        elif kind == 'greens': [blob(s, (x+k.uniform(-.19, .19), y+k.uniform(-.26, .26), .94+k.uniform(0, .03)), (.045, .040, .032), CLOTH, shade(c, k.uniform(.7, 1.5)), 1, 7) for _ in range(34)]
        else: [blob(s, (x-.16+.107*(j % 4), y-.25+.10*(j//4), .955+(.012 if j % 3 else 0)), (.056, .050, .036), CLOTH, shade(c, k.uniform(.8, 1.25)), 1, 9) for j in range(24)]
        cyl(s, (x+.12, y+.24, .95), (x+.34, y+.30, 1.06), .009, None, 6, PAINT, STEEL)
        for dy in (-.18, .18): cyl(s, (x, y+dy, 1.72), (x, y+dy, 2.30), .010, None, 6, PAINT, STEEL, False); bell(s, (x, y+dy, 1.76), (x, y+dy, 1.60), .04, .10, 12, PAINT, STAIN, OCH); cyl(s, (x, y+dy, 1.625), (x, y+dy, 1.635), .065, None, 10, BAY)
        text(s, ('LENTIL STEW', 'RICE', 'DECK 7 GREENS', 'ROLLS')[i], .045, (SX0-.032, y, .885), F_W, UP, PAINT, BLK, 1)
    # glass guard on posts
    for y in (SY0+.45, SY0+2.05, SY0+3.70): cyl(s, (SX0+.10, y, .91), (SX0+.10, y, 1.42), .014, None, 8, PAINT, STEEL)
    g = [(SX0+.10, SY0+3.70, 1.08), (SX0+.10, SY0+.45, 1.08), (SX0+.22, SY0+.45, 1.44), (SX0+.22, SY0+3.70, 1.44)]; s.face(g, GLASS); s.face(g[::-1], GLASS); box(s, (SX0+.23, SY0+2.075, 1.45), (.30, 3.3, .02), PAINT, STAIN)
    # till, plates, trays at the window end
    display(s, 'orders', (SX0+.30, SY1-.40, 1.16), F_W, UP, .30, .30, 5, .014); box(s, (SX0+.36, SY1-.40, 1.00), (.05, .10, .20), PAINT, GUN)
    for y, n in ((SY1-.80, 14), (SY1-1.03, 9)): [cyl(s, (SX1-.18, y, .91+i*.011), (SX1-.18, y, .919+i*.011), .075, .105, 16, PAINT, WHT) for i in range(n)]
    # canopy with the menu
    solid(s, None, (SX0-.10, -2.05, 2.34), (SX1, HY-.09, 3.0), HULL, NAVY_); box(s, (SX0-.11, .43, 2.33), (.04, 4.9, .05), PAINT, OCH); box(s, (SX0+.35, .43, 2.33), (.5, 4.4, .03), BAY)
    for y, n in ((-1.1, 'menu'), (.45, 'menu'), (1.75, 'orders')): display(s, n, (SX0-.10, y, 2.67), F_W, UP, 1.04 if n == 'menu' else .52, .52, 0, .022)
    text(s, 'HOT', .16, (SX0-.103, 2.45, 2.78), F_W, UP, PAINT, OCH, 1); text(s, 'FOOD', .16, (SX0-.103, 2.45, 2.58), F_W, UP, PAINT, OCH, 1)
    # tray and cutlery cart
    x0, x1, y0, y1 = 7.0, 8.45, 2.32, 2.90; solid(s, col, (x0, y0, .10), (x1, y1, .84), HULL, GREY); box(s, ((x0+x1)/2, (y0+y1)/2, .86), (x1-x0+.04, y1-y0+.04, .04), PAINT, STAIN, .01); [cyl(s, (x-.02, y, .05), (x+.02, y, .05), .05, None, 12, PAINT, BLK) for x in (x0+.1, x1-.1) for y in (y0+.08, y1-.08)]
    for q, n in ((7.28, 15), (7.76, 11)): [box(s, (q, y0+.24, .89+i*.017), (.42, .32, .013), PAINT, TRAY if (i*7+n) % 5 else TEAL, .005) for i in range(n)]
    for q in range(3):
        x = 8.12+q*.12; cyl(s, (x, y0+.20, .88), (x, y0+.20, 1.0), .048, .052, 12, PAINT, STEEL); [cyl(s, (x+.025*math.cos(j*1.05), y0+.20+.025*math.sin(j*1.05), .98), (x+.036*math.cos(j*1.05), y0+.20+.036*math.sin(j*1.05), 1.09+.008*(j % 3)), .005, .008, 5, PAINT, STAIN) for j in range(6)]

def kitchen(s, col):
    X = HX-.05; k = random.Random(5); white = (.70, .72, .70)
    s.face([(SX1+.10, -HY+.06, .006), (X, -HY+.06, .006), (X, HY-.08, .006), (SX1+.10, HY-.08, .006)], SKIN, (.36, .38, .38))
    box(s, (X-.008, 0, 1.30), (.016, 5.8, 1.0), SKIN, white)
    # range along the end wall: four hobs, two ovens, hood
    solid(s, col, (X-.78, -1.75, .08), (X, 1.75, .88), PAINT, STAIN, .012); box(s, (X-.36, 0, .04), (.68, 3.4, .08), PAINT, BLK); box(s, (X-.39, 0, .90), (.80, 3.52, .035), PAINT, (.10, .10, .11), .008)
    for i, y in enumerate((-1.3, -.45, .45, 1.3)):
        f = X-.78; box(s, (f-.008, y, .42), (.03, .74, .52), PAINT, (.07, .07, .08) if i in (1, 2) else STEEL, .012); cyl(s, (f-.05, y-.30, .70), (f-.05, y+.30, .70), .013, None, 8, PAINT, STEEL); [cyl(s, (f, y-.24+j*.16, .80), (f-.03, y-.24+j*.16, .80), .025, .021, 10, PAINT, BLK) for j in range(4)]; keys(s, (f, y+.33, .80), F_W, UP, .06, .05, 2, 1, .9)
        if i in (1, 2): box(s, (f-.024, y, .40), (.006, .48, .26), PAINT, (.20, .08, .02)); box(s, (f-.028, y, .52), (.004, .44, .02), BAY)
        for dx in (-.20, .18): cyl(s, (X-.39+dx, y, .918), (X-.39+dx, y, .926), .14, None, 18, PAINT, GUN); [cyl(s, (X-.39+dx, y, .926), (X-.39+dx, y, .927+.001*j), .11-.04*j, None, 16, RED if (i+j) % 2 and i < 2 else PAINT, BLK) for j in range(2)]
    for x, y, r, h, c in ((X-.57, -1.3, .16, .24, STAIN), (X-.20, -.45, .14, .18, STAIN), (X-.57, .45, .13, .07, BLK), (X-.21, 1.3, .17, .30, STAIN)): z = .93; cyl(s, (x, y, z), (x, y, z+h), r, None, 20, PAINT, c); cyl(s, (x, y, z+h), (x, y, z+h+.012), r+.008, None, 20, PAINT, STEEL if h > .1 else c); cyl(s, (x, y, z+h+.012), (x, y, z+h+.04), .02, None, 8, PAINT, BLK) if h > .1 else cyl(s, (x-r, y, z+.05), (x-r-.2, y+.05, z+.09), .012, None, 6, PAINT, BLK)
    h = [(X-.95, -1.85), (X, -1.85), (X, 1.85), (X-.95, 1.85)]; t = [(X-.45, -1.2), (X, -1.2), (X, 1.2), (X-.45, 1.2)]
    for i in (0, 2, 3): j = (i+1) % 4; s.face([(*h[i], 2.12), (*h[j], 2.12), (*t[j], 2.75), (*t[i], 2.75)], PAINT, STAIN)
    solid(s, None, (X-.45, -1.2, 2.75), (X, 1.2, 3.0), PAINT, STAIN); [box(s, c_, d_, PAINT, STEEL) for c_, d_ in (((X-.95, 0, 2.09), (.03, 3.72, .08)), ((X-.475, 1.85, 2.09), (.95, .03, .08)), ((X-.475, -1.85, 2.09), (.95, .03, .08)))]; s.face([(X-.95, 1.85, 2.10), (X, 1.85, 2.10), (X, -1.85, 2.10), (X-.95, -1.85, 2.10)], MECH, DARK); [box(s, (X-.5, y, 2.09), (.30, .7, .015), BAY) for y in (-1., 1.)]
    # sinks and prep along the windows
    a, b, y0, y1 = 10.95, 15.75, 2.30, HY-.08; solid(s, col, (a, y0, .08), (b, y1, .88), PAINT, STAIN, .012); box(s, ((a+b)/2, y0+.32, .04), (b-a-.05, .56, .08), PAINT, BLK); box(s, ((a+b)/2, (y0+y1)/2, .90), (b-a+.03, y1-y0+.03, .04), PAINT, STAIN, .008)
    for i in range(6): x = a+(i+.5)*(b-a)/6; box(s, (x, y0-.008, .46), ((b-a)/6-.03, .025, .72), PAINT, STEEL, .008); box(s, (x, y0-.03, .74), (.30, .02, .02), PAINT, GUN)
    for x in (12.1, 12.85): box(s, (x, 2.60, .923), (.60, .44, .008), PAINT, STEEL); box(s, (x, 2.60, .929), (.52, .36, .006), PAINT, (.08, .09, .09)); cyl(s, (x, 2.82, .92), (x, 2.82, 1.20), .018, None, 8, PAINT, STEEL); cyl(s, (x, 2.82, 1.19), (x, 2.60, 1.15), .015, None, 8, PAINT, STEEL)
    for i in range(9): turned(s, 13.55+i*.055, 2.62, 0, .925); cyl(s, (0, 0, .11), (.012, 0, .11), .105, None, 16, PAINT, WHT)
    s.mat(M()); box(s, (13.77, 2.62, .935), (.60, .30, .02), PAINT, STEEL); box(s, (14.75, 2.58, .935), (.52, .34, .03), PAINT, (.55, .33, .14), .006); [blob(s, (14.62+j*.10, 2.55+(j % 2)*.08, .985), (.045, .045, .038), PAINT, c, 1, 10) for j, c in enumerate(((.70, .10, .04), (.72, .42, .05), (.70, .10, .04), (.22, .42, .10)))]; box(s, (15.12, 2.56, .96), (.03, .30, .02), PAINT, STAIN)
    # cold stores along the corridor wall
    y = -HY+.06; a, b = 12.0, X; solid(s, col, (a, y, 0), (b, y+.70, 2.35), PAINT, STAIN); n = 4
    for i in range(n):
        x = a+(i+.5)*(b-a)/n; w = (b-a)/n; f = y+.70; box(s, (x, f+.02, 1.12), (w-.04, .045, 2.12), SKIN, white, .015); cyl(s, (x+w/2-.14, f+.09, .85), (x+w/2-.14, f+.09, 1.45), .016, None, 8, PAINT, STEEL); [cyl(s, (x+w/2-.14, f+.04, z), (x+w/2-.14, f+.09, z), .012, None, 6, PAINT, STEEL) for z in (.9, 1.4)]
        display(s, ('life', 'log')[i % 2], (x-.08, f+.043, 1.72), F_N, UP, .22, .22, 4, .012); text(s, ('COLD 1', 'COLD 2', 'FROZEN', 'DRY')[i], .11, (x-.05, f+.044, 2.06), F_N, UP, PAINT, GUN, 1)
    for i in range(5): box(s, (12.5+i*.95, y+.33, 2.48+.02*(i % 2)), (.72, .52, .26+.04*(i % 2)), SKIN, ((.42, .22, .08), (.20, .24, .28), (.44, .43, .38))[i % 3], .03)
    # island with a pan rack over it
    a, b, y0, y1 = 12.25, 14.35, -.55, .65; solid(s, col, (a+.04, y0+.04, .08), (b-.04, y1-.04, .86), PAINT, STAIN); box(s, ((a+b)/2, (y0+y1)/2, .89), (b-a, y1-y0, .06), PAINT, (.50, .32, .16), .012); box(s, ((a+b)/2, .05, .04), (b-a-.2, y1-y0-.2, .08), PAINT, BLK)
    for i in range(3): [box(s, (a+.38+i*.67, yy, z), (.60, .02, .22), PAINT, STEEL, .006) or box(s, (a+.38+i*.67, yy+q*.02, z+.05), (.24, .02, .02), PAINT, GUN) for yy, q in ((y0+.035, -1), (y1-.035, 1)) for z in (.24, .48, .72)]
    for p, q in (((a+.2, y0+.2), (b-.2, y0+.2)), ((b-.2, y0+.2), (b-.2, y1-.2)), ((b-.2, y1-.2), (a+.2, y1-.2)), ((a+.2, y1-.2), (a+.2, y0+.2))): cyl(s, (*p, 2.20), (*q, 2.20), .016, None, 8, PAINT, STEEL)
    for x in (a+.2, b-.2): [cyl(s, (x, yy, 2.2), (x, yy, 3.3), .010, None, 6, PAINT, STEEL, False) for yy in (y0+.2, y1-.2)]
    for i in range(8): x = a+.38+(i % 4)*.44; yy = (y0+.2, y1-.2)[i//4]; r = (.13, .10, .15, .09)[i % 4]; c = (BLK, STAIN, (.50, .22, .10), STAIN)[(i+i//4) % 4]; cyl(s, (x, yy, 1.95), (x, yy, 2.20), .009, None, 6, PAINT, STEEL); cyl(s, (x, yy-.03, 1.95-r), (x, yy+.03, 1.95-r), r, r*.88, 18, PAINT, c)
    box(s, (12.9, .05, .935), (.55, .36, .03), PAINT, (.68, .46, .22), .006); [blob(s, (12.74+j*.075, .02+.05*(j % 2), .975), (.05, .04, .028), CLOTH, (.76, .66, .46), 1, 8) for j in range(5)]; cyl(s, (13.75, .10, .92), (13.75, .10, 1.06), .11, .17, 20, PAINT, STAIN); cyl(s, (13.75, .10, 1.055), (13.75, .10, 1.062), .15, None, 18, CLOTH, (.76, .70, .56)); cyl(s, (13.3, .38, .92), (13.3, .38, 1.12), .06, None, 12, PAINT, (.55, .22, .10)); [cyl(s, (13.3+.03*math.cos(j), .38+.03*math.sin(j), 1.1), (13.3+.08*math.cos(j), .38+.08*math.sin(j), 1.34), .008, .016, 6, PAINT, (.42, .26, .12) if j % 2 else STAIN) for j in range(6)]
    solid(s, col, (X-.6, 2.05, 0), (X, HY-.08, 1.9), PAINT, STAIN, .01); [box(s, (X-.605, 2.48, z), (.02, .74, .28), PAINT, STEEL, .008) for z in (.3, .62, .94, 1.26, 1.58)]; box(s, (SX1+.42, y+.02, 1.7), (.6, .04, .42), PAINT, (.60, .06, .04)); text(s, 'WASH YOUR HANDS', .055, (SX1+.42, y+.041, 1.7), F_N, UP, PAINT, WHT, 1)

# ================================================================== SETTINGS
def tray(s, x, y, z, a, k, eaten=False):
    turned(s, x, y, a, z); box(s, (0, 0, .008), (.42, .30, .014), PAINT, TRAY, .005); [box(s, c, d, PAINT, shade(TRAY, 1.2)) for c, d in (((0, .147, .017), (.42, .008, .014)), ((0, -.147, .017), (.42, .008, .014)), ((.207, 0, .017), (.008, .29, .014)), ((-.207, 0, .017), (.008, .29, .014)))]
    cyl(s, (-.05, 0, .015), (-.05, 0, .030), .075, .115, 18, PAINT, WHT)
    if not eaten: blob(s, (-.08, .02, .04), (.05, .045, .025), CLOTH, (.80, .74, .56), 1, 8); blob(s, (-.02, .03, .038), (.05, .04, .020), PAINT, (.42, .16, .05), 1, 8); [blob(s, (-.06+j*.03, -.05, .040), (.022, .020, .016), CLOTH, (.18, .38, .09), 1, 6) for j in range(3)]; blob(s, (.13, -.09, .035), (.05, .04, .03), CLOTH, (.62, .34, .10), 1, 8)
    else: blob(s, (-.03, .04, .034), (.035, .02, .006), PAINT, (.42, .16, .05), 1, 7); box(s, (.13, -.08, .03), (.09, .07, .02), CLOTH, WHT, .008)
    s.mat(s.M @ M.Rotation(.3 if eaten else 0, 4, 'Z'))
    for dx, c in ((-.185, STAIN), (.085, STAIN)): box(s, (dx, 0, .021), (.012, .17, .005), PAINT, c); box(s, (dx, .08, .021), (.022, .05, .006), PAINT, c)
    q = s.M @ V((.15, .08, .016)); s.mat(M()); mug(s, q.x, q.y, q.z, k.choice((WHT, OCH, TEAL)))
def setting(s, kind):
    k = random.Random('mess'+kind); T, R_, zb = .762, .786, .76; X, Y = RND
    if kind == 'A':                                          # supper half finished
        for x, y, sd, e in ((-8, 1.25, 1, 0), (-8, 1.2, -1, 1), (-8, 1.95, 1, 0), (-1.6, 1.3, -1, 0), (-1.6, 1.3, 1, 0), (4.8, 1.7, 1, 1)): tray(s, x+sd*.23, y, zb, sd*math.pi/2+k.uniform(-.12, .12), k, e)
        for (a, b), i, sd, e in ((LONG[0], 0, 1, 0), (LONG[0], 1, -1, 0), (LONG[0], 1, 1, 1), (LONG[0], 3, 1, 0), (LONG[1], 2, -1, 0), (LONG[1], 4, 1, 1), (LONG[2], 0, -1, 0), (LONG[2], 1, 1, 0), (LONG[2], 3, -1, 1)): tray(s, a+(i+.5)*(b-a)/5, LY+sd*.21, T-.002, math.pi if sd > 0 else 0, k, e)
        for a in (.6, 1.3, 2.4): tray(s, X+.76*math.cos(a), Y+.76*math.sin(a), zb, a+math.pi/2, k, a == 1.3)
        for x, y in ((-4.9, 1.5), (-4.6, 2.1), (1.45, 1.2), (3.3, -1.3)): mug(s, x, y, zb, k.choice((WHT, OCH, TEAL)))
        box(s, (-8.84, 2.4, .56), (.42, .36, .08), CLOTH, (.30, .34, .22), .035); box(s, (1.42, 1.9, .772), (.21, .30, .012), PAINT, (.10, .10, .11)); boots(s, -10.2, 2.45, (.10, .07, .05), .4)
    elif kind == 'B':                                        # somebody's birthday
        cols = ((.65, .10, .05), (.75, .52, .08), (.10, .36, .42), (.70, .68, .60), (.30, .16, .36))
        for y0, y1, xa, xb in ((-2.75, -2.75, -10.2, -1.2), (2.7, 2.7, -11.8, 7.2), (-2.75, -2.75, 1.4, 6.0)):
            n = int((xb-xa)/.26); P = lambda t: V((lerp(xa, xb, t), y0, 2.90-.16*abs(math.sin(math.pi*t*(xb-xa)/2.6))))
            for i in range(n): a, b = P(i/n), P((i+1)/n); cyl(s, a, b, .004, None, 4, PAINT, WHT, False); q = [a, b, (a+b)/2-UP*.22]; s.face([p+NORTH*.006 for p in q], CLOTH, cols[i % 5]); s.face([p+SOUTH*.006 for p in q[::-1]], CLOTH, cols[i % 5])
        z = R_; cyl(s, (X, Y, z), (X, Y, z+.012), .25, None, 28, PAINT, STAIN); cyl(s, (X, Y, z+.012), (X, Y, z+.11), .20, None, 28, CLOTH, (.80, .76, .68)); cyl(s, (X, Y, z+.11), (X, Y, z+.19), .13, None, 24, CLOTH, (.72, .30, .26))
        for r, n, zz in ((.20, 22, z+.11), (.13, 15, z+.19)): [blob(s, (X+(r-.012)*math.cos(2*math.pi*i/n), Y+(r-.012)*math.sin(2*math.pi*i/n), zz), (.018, .018, .014), CLOTH, WHT, 1, 6) for i in range(n)]
        for i in range(7): a = 2*math.pi*i/7; x, y = X+.075*math.cos(a), Y+.075*math.sin(a); cyl(s, (x, y, z+.19), (x, y, z+.26), .005, None, 6, PAINT, cols[i % 5]); cyl(s, (x, y, z+.262), (x, y, z+.285), .006, .001, 6, BAY)
        for i, a in enumerate((-.3, .4, 1.1, 1.8, 2.5, 3.3)):
            x, y = X+.78*math.cos(a), Y+.78*math.sin(a); cyl(s, (x, y, zb), (x, y, zb+.014), .06, .09, 14, PAINT, WHT); mug(s, x+.16*math.sin(a), y-.16*math.cos(a), zb, cols[i % 5]); cyl(s, (x*.8+X*.2, y*.8+Y*.2, zb), (x*.8+X*.2, y*.8+Y*.2, zb+.18), .06, .003, 12, PAINT, cols[(i+2) % 5]) if i % 2 else None
        for x, y, z, c in ((-11.0, 2.5, 2.35, 0), (-10.75, 2.65, 2.1, 1), (-11.15, 2.68, 1.95, 2), (-15.9, -2.1, 2.45, 1), (-15.65, -2.35, 2.2, 4), (-16.1, -2.4, 2.0, 0), (6.7, 2.6, 2.3, 2), (6.5, 2.7, 2.0, 0)): blob(s, (x, y, z), (.15, .15, .19), PAINT, cols[c], 1, 14); cyl(s, (x, y, z-.19), (x+.03, y+.02, z-.9), .002, None, 4, PAINT, WHT, False)
        box(s, (-13.4, -HY+.075, 2.28), (3.3, .02, .52), CLOTH, (.78, .74, .64)); text(s, 'HAPPY 40TH HOLT', .30, (-13.4, -HY+.087, 2.29), F_N, UP, PAINT, cols[0], 2)
        for i in range(4): x = -14.4+i*.5; box(s, (x, -2.62, .15+.0*i), (.34, .30, .26+.05*(i % 3)), PAINT, cols[(i+1) % 5], .01); box(s, (x, -2.62, .15), (.05, .306, .27+.05*(i % 3)), PAINT, WHT); box(s, (x, -2.62, .15), (.346, .05, .27+.05*(i % 3)), PAINT, WHT)
        for x, y in ((-7.8, 1.3), (-8.2, 1.7), (-4.6, 1.3), (-1.8, 1.6), (-8.6, -1.0), (-4.4, -1.35), (3.0, -1.0)): mug(s, x, y, zb+.002, k.choice(cols))
    else:                                                    # between meals: games, a mop and the cat
        x, y, z = X+.62, Y+.35, zb+.0; box(s, (x, y, z+.012), (.44, .44, .022), PAINT, (.24, .12, .05), .005)
        for i in range(8):
            for j in range(8): c = V((x-.189+i*.054, y-.189+j*.054, z+.0236)); s.face([c+V((a*.027, b*.027, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], PAINT, (.70, .58, .38) if (i+j) % 2 else (.18, .09, .04))
        for i, j, w, h in ((0, 0, 1, .05), (1, 1, 1, .035), (2, 1, 1, .035), (3, 3, 1, .035), (4, 0, 1, .075), (5, 2, 1, .05), (6, 1, 1, .035), (7, 0, 1, .05), (0, 7, 0, .05), (1, 6, 0, .035), (3, 7, 0, .07), (4, 4, 0, .035), (4, 7, 0, .08), (6, 6, 0, .035), (5, 5, 0, .05), (7, 6, 0, .035)): q = V((x-.189+i*.054, y-.189+j*.054, z+.024)); cl = (.80, .76, .66) if w else (.10, .07, .06); cyl(s, q, q+UP*h, .018, .008, 10, PAINT, cl); blob(s, q+UP*(h+.004), (.012, .012, .012), PAINT, cl, 1, 8)
        for i in range(17): a = k.uniform(0, 6.3); q = V((-4.8+k.uniform(-.30, .30), 1.6+k.uniform(-.55, .5), zb+.002+i*.0006)); u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); s.face([q-u*.031-w*.044, q+u*.031-w*.044, q+u*.031+w*.044, q-u*.031+w*.044], PAINT, WHT if i % 3 else (.50, .08, .06))
        for i, c in enumerate(((.7, .1, .05), (.1, .35, .4), OCH)): [cyl(s, (-4.55, 1.95+i*.06, zb+j*.006), (-4.55, 1.95+i*.06, zb+.005+j*.006), .02, None, 12, PAINT, c) for j in range(3+2*i)]
        cat(s, -.76, 1.7, .52); mug(s, X-.5, Y+.62, zb, OCH); mug(s, -5.1, 1.2, zb, TEAL); mug(s, 3.1, -1.0, zb+.002, WHT)
        x, y = 1.9, -2.35; box(s, (x, y, .20), (.42, .32, .30), PAINT, YEL, .03); box(s, (x, y, .352), (.36, .26, .005), PAINT, (.10, .13, .14)); [cyl(s, (x+a, y+b-.02, .035), (x+a, y+b+.02, .035), .035, None, 10, PAINT, BLK) for a in (-.16, .16) for b in (-.12, .12)]; cyl(s, (x+.05, y, .30), (x+.20, y-.50, 1.55), .013, None, 8, PAINT, (.55, .34, .16)); blob(s, (x+.05, y, .34), (.13, .09, .06), CLOTH, (.62, .60, .54), 1, 10)
        for sd in (-1, 1): q = [V((.0+a, -.0+sd*b, c)) for a, b, c in ((-.15, .16, .01), (.15, .16, .01), (.11, .01, .62), (-.11, .01, .62))]; o = V((3.9, .28, 0)); f = [p+o for p in q]; s.face(f, PAINT, YEL); s.face(f[::-1], PAINT, YEL)
        box(s, (1.75, 1.35, zb+.015), (.16, .23, .03), PAINT, (.08, .18, .30)); box(s, (1.77, 1.35, zb+.043), (.15, .22, .025), PAINT, (.45, .08, .05)); guitar(s, -11.0, 2.82-.02, math.pi)
LAMPS = [((-13.4, .45, 2.0), 1.0, 7.5), ((-9.2, -.2, 2.8), .8, 7.5), ((-4.8, -.2, 2.8), .95, 7.5), ((0, -.2, 2.8), .8, 7.5), ((4.6, -.2, 2.8), .95, 7.5), ((8.2, -.4, 2.7), .7, 7), ((11.4, .2, 2.8), .8, 7), ((14.7, 0, 2.75), .8, 7)]
VIEWS = {'hall': ((6.6, -.1, 1.7), (-6, .3, 1.1), 17, 0), 'serve': ((5.9, .1, 1.7), (11, .4, 1.3), 18, 0), 'round': ((-10.4, -1.6, 1.75), (-14, .8, 1.0), 17, 1), 'kitchen': ((11.0, -2.0, 1.7), (15, 1.0, 1.0), 16, 0), 'booth': ((-3.4, -.4, 1.65), (-5.0, 2.5, .9), 20, 2), 'wall': ((-3.5, .5, 1.7), (-5.2, -3, 1.5), 17, 0), 'vend': ((5.4, .5, 1.7), (7.8, -3, 1.2), 20, 2), 'chess': ((-11.8, -.3, 1.6), (-13, .8, .75), 26, 2), 'food': ((8.9, .1, 1.62), (10.2, .7, .9), 22, 0)}
