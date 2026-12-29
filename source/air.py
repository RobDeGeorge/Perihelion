"""Air plant: four man-high fans in a wall, filter banks, glowing algae columns, carbon scrubbers, ducts overhead and a lime tree that nobody ordered.
Room space as in coreroom.py, 14.1 x 9 m. Settings: A steady, B filter day, C kites and a hammock in the breeze."""
from coreroom import *
HX, HY = 7.05, 4.5; WALL_Y = -HY+.06; Y1 = HY-.08
SKYD = (.10, .27, .36); LEAF = (.20, .40, .14); PALE = (.68, .74, .72); LEMON = (.86, .72, .16); SLATE = (.20, .25, .28); TIN = (.52, .56, .58)
COLOUR = {'c': [.84, .96, 1], 'w': [1, .90, .70], 'g': [.45, 1, .55]}
FANX = (-5.25, -3.35, -1.45, .45); FR = .78; FZ = 1.62; FY = Y1-.42
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, HY, PALE, SKYD, LEMON, (FLOOR, (.64, .72, .70)), SKIN, ((.50, .56, .55), SKYD, SLATE), ((-2.9, .05, LEAF), (-2.75, .05, LEMON)))
    fanwall(s, col); algae(s, col); scrub(s, col); filters(s, col); duct(s); tree(s, col); desk(s, col); column(s, col); quad(s, -6.0, 1.2, 1.3, 1.26, .004, PAINT, LEMON)
def fanwall(s, col):
    """a thick bulkhead with four round openings and a fan turning in each"""
    f = Y1-.62; a, b = FANX[0]-.98, FANX[-1]+.98; cbox(col, (a, f, 0), (b, Y1, 3.)); n = 32
    for i, x in enumerate(FANX):
        x0, x1 = x-.95-(.03 if i == 0 else 0), x+.95+(.03 if i == 3 else 0); q = [(x+FR*math.cos(2*math.pi*k/n), FZ+FR*math.sin(2*math.pi*k/n)) for k in range(n+1)]
        def edge(t): c_, s_ = math.cos(t), math.sin(t); k = min((x1-x if c_ > 0 else x-x0)/max(1e-6, abs(c_)), (CEIL-FZ if s_ > 0 else FZ-.0)/max(1e-6, abs(s_))); return x+k*c_, FZ+k*s_
        for k in range(n):
            t, u = 2*math.pi*k/n, 2*math.pi*(k+1)/n; pts = [q[k], edge(t)]
            for cx, cz in ((x1, CEIL), (x0, CEIL), (x0, 0), (x1, 0)): w = math.atan2(cz-FZ, cx-x) % (2*math.pi); t+1e-9 < w < u-1e-9 and pts.append((cx, cz))
            s.face([(X, f, z) for X, z in pts+[edge(u), q[k+1]]], PAINT, SKYD); s.face([(q[k][0], f, q[k][1]), (q[k+1][0], f, q[k+1][1]), (q[k+1][0], Y1-.012, q[k+1][1]), (q[k][0], Y1-.012, q[k][1])], PAINT, TIN)
        torus(s, (x, f-.004, FZ), EAST, -UP, FR+.05, .045, LEMON, 36, 8); disc(s, (x, Y1-.011, FZ), EAST, UP, FR, PAINT, (.025, .035, .045), 32); [torus(s, (x, f-.03, FZ), EAST, -UP, r, .008, TIN, 28, 4) for r in (.20, .42, .63)]; [cyl(s, (x+.10*math.cos(t), f-.03, FZ+.10*math.sin(t)), (x+(FR+.05)*math.cos(t), f-.03, FZ+(FR+.05)*math.sin(t)), .008, None, 5, PAINT, TIN, False) for t in [2*math.pi*k/8 for k in range(8)]]
        for k in range(12): t = 2*math.pi*k/12; cyl(s, (x+(FR+.13)*math.cos(t), f, FZ+(FR+.13)*math.sin(t)), (x+(FR+.13)*math.cos(t), f-.018, FZ+(FR+.13)*math.sin(t)), .018, None, 6, PAINT, STEEL)
        box(s, (x, f-.015, .42), (.62, .03, .34), PAINT, SLATE, .008); text(s, f'FAN {i+1}', .10, (x-.10, f-.031, .44), F_S, UP, PAINT, WHT, 1); box(s, (x+.21, f-.032, .46), (.05, .008, .05), RED if i == 3 else GREEN); [cyl(s, (x, f+.36, FZ), (x+e*.72*math.cos(.6), f+.40, FZ+g*.72*math.sin(.6)), .025, None, 8, PAINT, SLATE) for e in (-1, 1) for g in (-1, 1)]
        # ribbons tied to the grille stream out into the room
        for k in range(3): tt = 2.2+k*.9; ox, oz = x+.42*math.cos(tt), FZ+.42*math.sin(tt); cloth(s, lambda u, v, ox=ox, oz=oz, k=k: V((ox+.05*math.sin(6*u+k+i), f-.04-.46*u, oz-.10*u*u+(v-.5)*.035+.03*math.sin(7*u+k*2+i))), 8, 1, (LEMON, (.80, .25, .15), WHT)[k])
    s.face([(a, Y1, 0), (a, f, 0), (a, f, CEIL), (a, Y1, CEIL)], PAINT, SKYD); s.face([(b, f, 0), (b, Y1, 0), (b, Y1, CEIL), (b, f, CEIL)], PAINT, SKYD); text(s, 'EVERY BREATH YOU TAKE GOES THROUGH HERE', .135, ((a+b)/2, f-.002, 2.80), F_S, UP, PAINT, WHT, 1)
def blade(i):
    def f(s):
        cyl(s, (0, -.10, 0), (0, .10, 0), .13, None, 22, PAINT, LEMON); cyl(s, (0, -.17, 0), (0, -.10, 0), .05, .13, 22, PAINT, LEMON)
        for k in range(7):
            t = 2*math.pi*k/7; d = V((math.cos(t), 0, math.sin(t))); e = V((-math.sin(t), 0, math.cos(t))); g = lambda u, v, o=0.: d*(.11+(FR-.15)*u)+e*(v-.5)*(.17+.15*u)*1.0+V((0, (v-.5)*(.20-.09*u)+o, 0))+e*.10*u*u
            surf(s, lambda u, v: g(u, v, -.006), 5, 2, PAINT, TIN); surf(s, lambda u, v: g(1-u, v, .006), 5, 2, PAINT, shade(TIN, .8))
    return f
def algae(s, col):
    """starboard wall: seven glowing columns"""
    m = T(HX-.05, .60, -math.pi/2) @ M.Rotation(math.pi, 4, 'Z') @ M.Translation((-8.37, HY-.06, 0)); put(hydro.algae, s, col, m)
def scrub(s, col):
    """port wall: three scrubber towers with inspection glasses, joined by a header"""
    x = -HX+.62
    for i, y in enumerate((-2.9, -1.55, -.20)):
        c = (LEAF, SKYD, LEAF)[i]; cbox(col, (x-.52, y-.52, 0), (x+.52, y+.52, 2.6)); cyl(s, (x, y, 0), (x, y, .16), .52, None, 28, PAINT, SLATE); cyl(s, (x, y, .16), (x, y, 2.10), .46, None, 32, PAINT, PALE); cyl(s, (x, y, 2.10), (x, y, 2.38), .46, .20, 32, PAINT, PALE); [cyl(s, (x, y, z), (x, y, z+.05), .485, None, 32, PAINT, c) for z in (.30, 1.15, 2.02)]; pipe(s, [(x, y, 2.38), (x, y, 2.66)], .12, c)
        s.mat(T(x+.455, y, math.pi/2)); box(s, (0, 0, .73), (.26, .05, .58), PAINT, SLATE, .01); box(s, (0, -.028, .73), (.19, .006, .50), (GREEN, BAY, GREEN)[i]); [lob(s, (((k*37) % 13-6)*.012, -.034, .50+((k*53) % 17)*.027), (.012, .006, .012), PAINT, WHT, 6, 4) for k in range(12)]; text(s, 'ABC'[i], .20, (0, -.012, 1.55), EAST, UP, PAINT, c, 2); s.mat(M()); gauge(s, (x+.33, y-.33, 1.72), V((.707, .707, 0)), UP, .10, (.5, .62, .4)[i]); cyl(s, (x+.2, y-.2, 1.72), (x+.33, y-.33, 1.72), .02, None, 8, PAINT, STEEL)
        pipe(s, [(x+.30, y+.36, .22), (x+.62, y+.36, .22), (x+.62, y+.36, .02)], .06, c)
    pipe(s, [(x, -3.4, 2.72), (x, 1.3, 2.72)], .15, SKYD); [flange(s, (x, y, 2.72), NORTH, .21, TIN) for y in (-2.2, -.85, .6)]; pipe(s, [(x, 1.3, 2.72), (x, 1.3, 2.99)], .15, SKYD); wheel(s, (x+.62, .62, 1.2), EAST, .17, LEMON); pipe(s, [(x, .62, 2.72), (x, .62, 1.2), (x+.58, .62, 1.2)], .05, LEMON)
def filters(s, col):
    """starboard of the fans: racked filter frames, pleated"""
    a, b = 1.85, 6.35; f = Y1-.42; cbox(col, (a, f, 0), (b, Y1, 2.5)); box(s, ((a+b)/2, Y1-.20, 1.26), (b-a, .38, 2.44), PAINT, SLATE, .01); box(s, ((a+b)/2, Y1-.22, 2.54), (b-a+.08, .46, .10), PAINT, LEMON, .015); text(s, 'FILTERS    CLEAN SIDE OUT', .075, ((a+b)/2, f-.032, 2.54), F_S, UP, PAINT, BLK, 1); n = 5; w = (b-a)/n
    for i in range(n):
        for j in range(3):
            if (i, j) in ((2, 1), (3, 1)): x, z = a+(i+.5)*w, .52+j*.77; box(s, (x, f+.002, z), (w-.08, .01, .70), PAINT, (.03, .04, .05)); continue
            x, z = a+(i+.5)*w, .52+j*.77; c = [(.80, .80, .72), (.62, .60, .48), (.44, .41, .33)][(i*2+j) % 3]; [box(s, p, q, PAINT, TIN) for p, q in (((x, f-.02, z+.35), (w-.05, .05, .035)), ((x, f-.02, z-.35), (w-.05, .05, .035)), ((x-w/2+.04, f-.02, z), (.035, .05, .70)), ((x+w/2-.04, f-.02, z), (.035, .05, .70)))]; m = 13; u = (w-.12)/m
            for k in range(m): X = x-(w-.12)/2+k*u; s.face([(X, f, z-.335), (X+u/2, f-.032, z-.335), (X+u/2, f-.032, z+.335), (X, f, z+.335)], CLOTH, c); s.face([(X+u/2, f-.032, z-.335), (X+u, f, z-.335), (X+u, f, z+.335), (X+u/2, f-.032, z+.335)], CLOTH, c)
            tube(s, [(x-.09, f-.04, z+.33), (x-.09, f-.08, z+.30), (x+.09, f-.08, z+.30), (x+.09, f-.04, z+.33)], .009, LEMON, 6)
def duct(s):
    """big square trunk down the middle with grilles, and round branches"""
    z, y = 2.88, -.35; box(s, (0, y, z), (13.1, .86, .60), PAINT, TIN, .03); [box(s, (x, y, z), (.07, .94, .68), PAINT, shade(TIN, .7)) for x in (-5.6, -3.4, -1.1, 1.1, 3.4, 5.6)]; [([box(s, (x, y+(k-2)*.13, z-.31), (1.1, .04, .025), PAINT, SLATE) for k in range(5)], box(s, (x, y, z-.302), (1.2, .72, .012), PAINT, BLK)) for x in (-4.5, 0, 4.5)]
    [pipe(s, [(x, y+.40, z), (x, 3.7, z)], .19, TIN) for x in (-2.4, 1.55)]; [pipe(s, [(x, y-.40, z), (x, -4.4, z)], .15, TIN) for x in (-1.9, 3.2)]; [text(s, t, .17, (x, y-.432, z+.02), F_S, UP, PAINT, SKYD, 1) for t, x in (('SUPPLY  >', -2.3), ('<  RETURN', 2.3))]
def column(s, col):
    """mixing drum in the middle: carries the trunk duct, blows through slots all round, with a ring of dials and a round bench"""
    x, y = -1.5, -.35; r = .52; cbox(col, (x-.98, y-.98, 0), (x+.98, y+.98, .46)); cbox(col, (x-.45, y-.45, .46), (x+.45, y+.45, 2.6)); cyl(s, (x, y, 0), (x, y, 2.60), r-.05, None, 32, PAINT, BLK, False); [cyl(s, (x, y, a), (x, y, b), r, None, 32, PAINT, c) for a, b, c in ((0, .50, SKYD), (1.10, 1.62, SKYD), (2.28, 2.60, SKYD))]
    [cyl(s, (x, y, z), (x, y, z+.035), r, None, 32, PAINT, TIN) for z in [.56+.09*i for i in range(6)]+[1.69+.09*i for i in range(7)]]; arc(s, x, y, pad(.56, .96, .34, .44), 0, 2*math.pi, 40, PAINT, PLY); [obox(s, V((x, y, 0))+D2(t)*.76, V((-math.sin(t), math.cos(t), 0)), D2(t), UP, .03, .15, .34, PAINT, LEMON) for t in [2*math.pi*i/8 for i in range(8)]]
    for i in range(4): t = math.pi/2*i+math.pi/4; d = D2(t); q = UP.cross(d); display(s, ('life', 'plant', 'life', 'water')[i], V((x, y, 1.36))+D2(t+.42)*(r-.0), UP.cross(D2(t+.42)), UP, .36, .36, 0, .02); gauge(s, V((x, y, 1.36))+D2(t-.42)*(r+.012), UP.cross(D2(t-.42)), UP, .13, (.5, .58, .44, .52)[i]); cyl(s, V((x, y, 1.36))+D2(t-.42)*(r-.06), V((x, y, 1.36))+D2(t-.42)*(r+.008), .10, None, 16, PAINT, TIN)
    [s.face([V((x, y, .005))+D2(a)*p for a, p in ((2*math.pi*i/48, 1.32), (2*math.pi*(i+1)/48, 1.32), (2*math.pi*(i+1)/48, 1.40), (2*math.pi*i/48, 1.40))][::-1], PAINT, LEMON) for i in range(48)]
def leaves(s, o, r, n, k, c, size=.09):
    for i in range(n):
        d = V((k.gauss(0, 1), k.gauss(0, 1), k.gauss(.15, .8))).normalized(); p = o+V((d.x*r[0], d.y*r[1], d.z*r[2]))*k.uniform(.72, 1.05); a = d.cross(UP); a = a.normalized() if a.length > .1 else EAST; b = (a.cross(d)*k.uniform(.4, 1)+d*k.uniform(.3, .8)).normalized(); q = size*k.uniform(.7, 1.3); a = (a*math.cos(k.uniform(-.8, .8))+b*math.sin(k.uniform(-.8, .8))).normalized(); P = [p, p+a*q*.34+b*q*.5, p+b*q*1.1, p-a*q*.34+b*q*.5]; e = shade(c, k.uniform(.7, 1.35)); s.face(P, CLOTH, e); s.face(P[::-1], CLOTH, shade(e, .8))
def tree(s, col):
    x, y = 3.4, 1.55; k = random.Random(4); cbox(col, (x-.42, y-.42, 0), (x+.42, y+.42, .6)); cbox(col, (x-.08, y-.08, .6), (x+.08, y+.08, 1.6)); cyl(s, (x, y, 0), (x, y, .54), .34, .44, 24, PAINT, (.62, .28, .14)); cyl(s, (x, y, .54), (x, y, .60), .47, None, 24, PAINT, (.52, .23, .11)); disc(s, (x, y, .601), EAST, NORTH, .41, CLOTH, (.12, .07, .035), 20)
    P = [V((x, y, .6)), V((x+.03, y+.02, 1.0)), V((x-.02, y+.02, 1.35)), V((x+.02, y, 1.62))]; [cyl(s, a, b, .045-.007*i, .038-.007*i, 9, CLOTH, (.28, .20, .12), False) for i, (a, b) in enumerate(zip(P, P[1:]))]
    for i in range(5): t = 2*math.pi*i/5; q = P[2]+V((.42*math.cos(t), .42*math.sin(t), .30+.12*(i % 2))); cyl(s, P[2], q, .020, .010, 6, CLOTH, (.28, .20, .12), False); leaves(s, q, (.26, .26, .20), 34, k, LEAF); lob(s, q+V((.12*math.cos(t+1), .12*math.sin(t+1), -.13)), (.034, .034, .042), PAINT, (.52, .72, .10), 9, 6)
    leaves(s, P[3]+V((0, 0, .20)), (.34, .34, .24), 60, k, LEAF); box(s, (x, y-.40, .33), (.50, .06, .20), PAINT, LEMON, .01); text(s, 'DOUG', .12, (x, y-.4315, .33), F_S, UP, PAINT, BLK, 1)
def desk(s, col):
    """port of the door: the air desk"""
    a, b = -4.9, -1.9; y = WALL_Y; solid(s, col, (a, y, 0), (b, y+.62, .80), PAINT, SKYD, .012); box(s, ((a+b)/2, y+.33, .82), (b-a+.06, .70, .04), PAINT, PALE, .01); display(s, 'life', (a+.62, y, 1.72), F_N, UP, 1.10, .86, 9); display(s, 'alarms', (a+1.62, y, 1.72), F_N, UP, .66, .66, 6); display(s, 'plant', (a+2.42, y, 1.72), F_N, UP, .72, .72, 6)
    [keys(s, (a+.55+i*.95, y+.33, .842), WEST, NORTH, .52, .20, 9, 4, .3) for i in range(3)]; [box(s, (a+.5+i, y+.624, .42), (.90, .012, .66), PAINT, shade(SKYD, 1.35), .003) for i in range(3)]; swivel(s, col, -3.4, y+1.05, math.pi, LEMON); s.mat(M()); wall_clock(s, 1.15, HY, 2.40, 'FRESH SINCE', 6, 0)
    s.mat(side('S', 3.6, HX, HY)); box(s, (0, -.012, 1.80), (2.5, .022, .95), PAINT, WHT); text(s, 'OXYGEN  20.9', .24, (0, -.0245, 1.95), EAST, UP, PAINT, SKYD, 2); text(s, 'DAYS SINCE SOMEBODY LIT A CANDLE:  3', .085, (0, -.0245, 1.62), EAST, UP, PAINT, (.70, .12, .06), 1); s.mat(M()); solid(s, col, (2.4, y+.04, .40), (4.8, y+.46, .46), PAINT, PLY, .01); [solid(s, None, (x-.03, y+.08, 0), (x+.03, y+.42, .40), PAINT, SKYD) for x in (2.6, 3.6, 4.6)]
def frame_(s, m, c, lean=0.):
    s.mat(m); w = .84; [box(s, p, q, PAINT, TIN) for p, q in (((0, 0, .35), (w, .05, .035)), ((0, 0, -.35), (w, .05, .035)), ((-w/2, 0, 0), (.035, .05, .70)), ((w/2, 0, 0), (.035, .05, .70)))]; n = 13; u = (w-.03)/n
    for k in range(n):
        X = -(w-.03)/2+k*u
        for e, C in ((-1, c), (1, shade(c, .8))): P = [(X, .0, -.335), (X+u/2, e*.03, -.335), (X+u/2, e*.03, .335), (X, .0, .335)]; Q = [(X+u/2, e*.03, -.335), (X+u, 0, -.335), (X+u, 0, .335), (X+u/2, e*.03, .335)]; [s.face(p if e < 0 else p[::-1], CLOTH, C) for p in (P, Q)]
    s.mat(M())
def kite(s, x, y, z, a, b, c, d, k):
    s.mat(T(x, y, a, z) @ M.Rotation(b, 4, 'X')); P = [(0, 0, .42), (.28, 0, .10), (0, 0, -.42), (-.28, 0, .10)]; O = (0, -.05, .10)
    for i in range(4): t = [P[i], P[(i+1) % 4], O]; e = (c, d)[i % 2]; s.face(t[::-1], CLOTH, e); s.face(t, CLOTH, shade(e, .85))
    cyl(s, P[0], P[2], .006, None, 6, PAINT, WALNUT); cyl(s, P[1], P[3], .006, None, 6, PAINT, WALNUT); T_ = [(.06*math.sin(i*1.1), -.03*i, -.42-.10*i) for i in range(9)]; tube(s, T_, .004, WHT, 5); [(s.face([(p[0]-.06, p[1], p[2]+.02), p, (p[0]-.06, p[1], p[2]-.03)], CLOTH, d), s.face([(p[0]+.06, p[1], p[2]-.03), p, (p[0]+.06, p[1], p[2]+.02)], CLOTH, d), s.face([(p[0]-.06, p[1], p[2]-.03), p, (p[0]-.06, p[1], p[2]+.02)], CLOTH, d), s.face([(p[0]+.06, p[1], p[2]+.02), p, (p[0]+.06, p[1], p[2]-.03)], CLOTH, d)) for p in [V(q) for q in T_[2::2]]]; s.mat(M())
def setting(s, kind):
    k = random.Random(ord(kind)); f = Y1-.42; W_ = .90; X = lambda i: 1.85+(i+.5)*W_; CL = (.80, .80, .72); DIRT = (.22, .19, .14)
    if kind != 'B': [frame_(s, M.Translation((X(i), f-.005, .52+.77)), CL) for i in (2, 3)]
    if kind == 'A':
        mugs(s, [(-2.2, WALL_Y+.45, .842)], (LEMON,)); castor_cart(s, 1.9, -2.3, .3); note(s, side('E', -1.6, HX, HY) @ M.Translation((0, 0, 1.6)), ('ALGAE EATS', 'LUNCH TOO.', 'NO CRISPS', 'IN TANK 4'), LEMON, .44, .50, BLK, .07); book(s, 4.2, WALL_Y+.24, .463, .5, LEAF); s.mat(M())
    elif kind == 'B':
        frame_(s, T(X(2)-.1, f-.50, .25, .39) @ M.Rotation(-.28, 4, 'X'), DIRT); frame_(s, T(X(4)+.05, f-.42, -.12, .39) @ M.Rotation(-.25, 4, 'X'), DIRT); [frame_(s, T(.3+.02*i, -1.7+.09*i, .1, .39) @ M.Rotation(-.12, 4, 'X'), CL) for i in range(4)]; box(s, (.3, -1.35, .30), (.9, .10, .60), PAINT, SLATE, .01); bucket(s, 2.2, 1.5, 0, LEMON); s.mat(M()); [lob(s, (X(2)+k.uniform(-.7, 1.3), f-.75+k.uniform(-.35, .2), .02), (k.uniform(.05, .13), k.uniform(.05, .10), .025), CLOTH, DIRT, 8, 4) for _ in range(12)]
        x, y = 1.6, .3; box(s, (x, y, .20), (.46, .36, .28), PAINT, (.70, .20, .10), .06); cyl(s, (x, y, .34), (x, y, .46), .15, .10, 18, PAINT, BLK); [cyl(s, (x+e*.24, y-.08, .09), (x+e*.27, y-.08, .09), .09, None, 14, PAINT, BLK) for e in (-1, 1)]; tube(s, [(x, y+.16, .3), (x+.2, y+.6, .10), (x+.9, y+.7, .04), (x+1.5, y+1.2, .05), (x+1.9, y+1.7, .30)], .028, SLATE, 8); label(s, (x, y-.182, .22), F_S, .3, 'DUSTY', LEMON, BLK, .06); [cone(s, *p) for p in ((2.7, .4), (5.5, 1.6))]
        s.mat(side('S', 3.6, HX, HY)); box(s, (.99, -.026, 1.62), (.14, .006, .15), PAINT, WHT); text(s, '0', .12, (.99, -.0305, 1.62), EAST, UP, PAINT, (.70, .12, .06), 1); s.mat(M())
    else:
        kite(s, -3.35, 1.4, 1.85, .3, -.5, (.80, .18, .12), LEMON, k); kite(s, -1.2, .75, 2.05, -.5, -.4, SKYD, WHT, k); kite(s, -5.0, .6, 1.70, .7, -.45, LEAF, LEMON, k)
        for p in ((-3.35, 1.4, 1.85), (-1.2, .75, 2.05), (-5.0, .6, 1.70)): q = V((-1.9, -4.0, .85)); a = V(p); [cyl(s, a.lerp(q, i/6)-UP*.25*math.sin(math.pi*i/6), a.lerp(q, (i+1)/6)-UP*.25*math.sin(math.pi*(i+1)/6), .0025, None, 4, PAINT, WHT, False) for i in range(6)]
        A, B = V((.9, -.55, 2.55)), V((4.9, -.55, 2.55)); g = lambda u, v: V((lerp(1.55, 4.25, u), -.95+.42*math.sin(math.pi*(v-.5))+.0, .72+1.0*(2*u-1)**2+.24*(1-math.cos(math.pi*(v-.5)))-.0)); cloth(s, g, 14, 8, (.80, .32, .14), .014)
        [cyl(s, a, g(u, v), .006, None, 5, PAINT, IVORY, False) for a, u in ((V((.95, -.95, 2.60)), 0), (V((4.85, -.95, 2.60)), 1)) for v in (0, .5, 1)]; [cyl(s, (x, -.72, 2.60), (x, -1.0, 2.60), .02, None, 8, PAINT, STEEL) for x in (.95, 4.85)]; pillow(s, 1.95, -.95, 1.05, 1.57, LEMON, .20, 1.1); book(s, 3.0, -1.55, .0, .7, SKYD); mugs(s, [(2.6, -1.6, 0)], (LEAF,)); s.mat(M())
        note(s, side('E', -1.6, HX, HY) @ M.Translation((0, 0, 1.6)), ('FAN 4 IS', 'FOR KITES', 'AFTER SIX'), LEMON, .44, .42, BLK, .075)
def castor_cart(s, x, y, a):
    s.mat(T(x, y, a)); [box(s, (0, 0, z), (.86, .50, .03), PAINT, TIN) for z in (.22, .82)]; [box(s, (e*.41, f*.23, .50), (.03, .03, .70), PAINT, SKYD) for e in (-1, 1) for f in (-1, 1)]; [cyl(s, (e*.36-.015, f*.2, .06), (e*.36+.015, f*.2, .06), .06, None, 14, PAINT, BLK) for e in (-1, 1) for f in (-1, 1)]; tube(s, [(.42, -.22, .85), (.56, -.22, .95), (.56, .22, .95), (.42, .22, .85)], .014, LEMON, 6)
    for i in range(6): X, Y = -.28+(i % 3)*.24, -.12+(i//3)*.22; cyl(s, (X, Y, .835), (X, Y, 1.02), .05, None, 14, PAINT, (LEAF, shade(LEAF, 1.5))[i % 2]); cyl(s, (X, Y, .835), (X, Y, 1.10), .058, None, 14, GLASS, OFF, False)
    box(s, (0, 0, .35), (.5, .34, .22), PAINT, LEMON, .02); s.mat(M())
SPIN = [(f'Spin_Z_{v}_AirFan{i+1}', blade(i), (FANX[i], FY, FZ)) for i, v in enumerate((38, -31, 44, 9))]
LAMPS = [((-4.6, -2.0, 2.4), 1., 7.5, 'c'), ((-2.4, 1.7, 2.5), 1., 7.5, 'c'), ((2.4, 1.2, 2.5), 1., 7, 'w'), ((5.6, .4, 1.8), .9, 5, 'g'), ((2.6, -2.9, 2.5), .8, 6.5, 'c')]
VIEWS = {'door': ((.4, -4.2, 1.7), (-2.0, 3.2, 1.4), 13, 0), 'right': ((-3.6, -1.6, 1.7), (6.0, 1.4, 1.2), 14, 0), 'dust': ((-.8, -3.0, 1.7), (3.6, 3.2, .9), 14, 1), 'kites': ((5.2, -3.4, 1.7), (-2.6, 1.6, 1.4), 13, 2), 'left': ((2.6, 1.0, 1.7), (-6.4, -2.2, 1.2), 13, 0)}
