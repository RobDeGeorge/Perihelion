"""Laboratory: benches with glassware, a fume cupboard, a rock on a scanner, samples in jars; behind a glass wall at the starboard end a big tank with somebody in it.
Room space as in mess.py, x from -9.45 to 9.45. Settings: A a normal day (the specimen is winning at noughts and crosses), B the foam got out, C somebody turned the gravity off."""
import cabin, stores, pods
from mess import *
from medbay import limb, pane, bottle
from lounge import cloth, extrude, book
from gym import tube, ring
from mach import label, cone, cloth_p, hazard, radio, board
from stores import lob, can, torus, duck
from office import swivel, sheet
HX = 9.45; WINX = [1.6*(i-3.5) for i in range(8)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter        # the hull gives seven of these eight
XP = 6.30; TANK = (7.95, .62); TR, TB, TT_ = .68, .55, 2.45; ISL = (-5.7, -2.3, -.40, .50); SCAN = (2.75, .50); DNA = (-8.78, 2.32); BT = .92                # glass wall, tank (radius, bottom, top), island, scanner, bench height
PALEV = (.80, .80, .83); INDIGO = (.075, .065, .22); LEMON = (.86, .66, .08); LILAC = (.42, .34, .62); GRAPH = (.12, .12, .16); WHITE_L = (.84, .84, .86); PAPER = (.84, .81, .72); PINK = (.80, .16, .36); AQUA = (.08, .50, .52); LIME = (.38, .62, .08); ORNG_ = (.90, .32, .04); SKY_ = (.16, .40, .72); BRASS = (.52, .35, .11); RUB = (.045, .045, .055); CORK = (.50, .31, .15); GERC = (.74, .11, .50)
LIQ = (PINK, AQUA, LIME, ORNG_, SKY_, LILAC)
COLOUR = {'w': [1, .93, .84], 'n': [.92, .95, 1], 'v': [.72, .56, 1], 'a': [.40, .95, .95]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z))

# ================================================================== GLASSWARE
def rim(s, x, y, z, r): torus(s, (x, y, z), EAST, NORTH, r, .0035, WHT, 12, 4)
def flask(s, x, y, z, r, c, k=.5, stop=None):
    """cone flask, k = how full"""
    h = r*2.0; lp = lambda t: lerp(r, r*.32, t); cyl(s, (x, y, z), (x, y, z+h), r, r*.32, 16, GLASS, OFF, False); cyl(s, (x, y, z+h), (x, y, z+h*1.35), r*.32, None, 12, GLASS, OFF, False); rim(s, x, y, z+h*1.35, r*.33); k and cyl(s, (x, y, z+.004), (x, y, z+h*k), r*.95, lp(k)*.95, 16, PAINT, c)
    if stop: cyl(s, (x, y, z+h*1.30), (x, y, z+h*1.50), r*.30, r*.36, 10, PAINT, stop)
def beaker(s, x, y, z, r, h, c, k=.5): cyl(s, (x, y, z), (x, y, z+h), r, None, 16, GLASS, OFF, False); rim(s, x, y, z+h, r); k and cyl(s, (x, y, z+.004), (x, y, z+h*k), r*.95, None, 16, PAINT, c)
def bulb(s, x, y, z, r, c, k=.5):
    """round flask, z = lowest point"""
    lob(s, (x, y, z+r), (r, r, r), GLASS, OFF, 16, 8); cyl(s, (x, y, z+r*1.93), (x, y, z+r*2.9), r*.28, None, 10, GLASS, OFF, False); rim(s, x, y, z+r*2.9, r*.29); a = math.acos(1-2*k); surf(s, lambda u, v: V((x+r*.95*math.sin(a*v)*math.cos(2*math.pi*u), y+r*.95*math.sin(a*v)*math.sin(2*math.pi*u), z+r-r*.95*math.cos(a*v))), 16, 6, PAINT, c); disc(s, (x, y, z+r-r*.95*math.cos(a)), EAST, NORTH, r*.95*math.sin(a), PAINT, shade(c, 1.3), 16)
def tubes(s, x, y, z, a, n=6):
    turned(s, x, y, a, z); w = n*.045+.03; [box(s, (0, 0, q), (w, .07, .012), PAINT, LEMON) for q in (.006, .08)]; [box(s, (e*w/2, 0, .045), (.012, .07, .09), PAINT, LEMON) for e in (-1, 1)]
    for i in range(n): X = (i-(n-1)/2)*.045; h = .035+.02*((i*5) % 4); cyl(s, (X, 0, .014), (X, 0, .16), .014, None, 8, GLASS, OFF, False); cyl(s, (X, 0, .014), (X, 0, .014+h), .013, None, 8, PAINT, LIQ[(i*5+n) % 6]); cyl(s, (X, 0, .155), (X, 0, .162), .016, None, 8, PAINT, WHT, False)
    s.mat(M())
def helix(s, o, ax, a, b, R, L, turns, r, mat, c, n=12): o, ax, a, b = V(o), V(ax), V(a), V(b); N = int(turns*n); tube(s, [o+ax*(L*i/N)+a*R*math.cos(2*math.pi*i/n)+b*R*math.sin(2*math.pi*i/n) for i in range(N+1)], r, c, 5, mat)
def stand(s, x, y, z, h, a=0.): turned(s, x, y, a, z); box(s, (0, .04, .010), (.15, .22, .020), PAINT, GRAPH, .004); cyl(s, (0, .11, .02), (0, .11, h), .007, None, 8, PAINT, STEEL); s.mat(M())
def scope(s, x, y, z, a, c=WHITE_L):
    """microscope, eyepieces towards -y before turning"""
    turned(s, x, y, a, z); box(s, (0, .02, .020), (.19, .26, .04), PAINT, GRAPH, .012); box(s, (0, .115, .17), (.075, .06, .28), PAINT, c, .02); box(s, (0, .03, .335), (.075, .24, .07), PAINT, c, .025); box(s, (0, -.02, .125), (.16, .15, .014), PAINT, RUB); box(s, (0, -.02, .134), (.075, .026, .003), PAINT, PINK); cyl(s, (0, -.02, .042), (0, -.02, .06), .03, None, 14, WHITE)
    cyl(s, (0, -.02, .27), (0, -.02, .30), .042, None, 14, PAINT, STEEL); [cyl(s, (.022*math.cos(t), -.02+.022*math.sin(t), .275), (.030*math.cos(t), -.02+.030*math.sin(t), .19 if i == 0 else .215), .012, .009, 8, PAINT, (STEEL, LEMON, PINK)[i]) for i, t in enumerate((1.57, 3.67, 5.76))]
    for e in (-1, 1): cyl(s, (e*.028, -.05, .35), (e*.032, -.13, .43), .016, .019, 10, PAINT, RUB); cyl(s, (e*.038, .115, .11), (e*.060, .115, .11), .030, None, 14, PAINT, GRAPH)
    s.mat(M())
def stool_(s, col, x, y, c, h=.66): col and cbox(col, (x-.17, y-.17, 0), (x+.17, y+.17, h)); stool(s, x, y, c, h); torus(s, (x, y, h*.42), EAST, NORTH, .15, .010, STEEL, 16, 5); [cyl(s, (x, y, h*.42), (x+.15*math.cos(t), y+.15*math.sin(t), h*.42), .007, None, 6, PAINT, STEEL) for t in (.5, 2.6, 4.7)]

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, PALEV, INDIGO, (PAINT, (.52, .52, .56)), SKIN); windows(s, col, HX, WINX, PALEV, WHITE_L, SKIN)
    ceiling(s, HX, 0, [-7.6, -2.4, 2.6], (-2, -1, 0, 1), [-7.3, -4.0, -.6, 2.8], (PALEV, LILAC, INDIGO), (SKIN, WHITE_L), ((-1.88, .07, WHITE_L), (-1.70, .045, LEMON), (1.78, .09, (.40, .40, .46)), (1.57, .045, AQUA)), SKIN)
    floor(s); trim(s); island(s, col); bench(s, col); hood(s, col); jars(s, col); helix_case(s, col); wall_left(s, col); wall_right(s, col); scanner(s, col); partition(s, col); tankroom(s, col); clock(s, 1.75, 2.62, 'SHIP TIME', 10, 8)
def floor(s):
    k = random.Random(4); n, m = 20, 6; dx, dy = (XP+HX-.05)/n, (Y1-WALL_Y)/m
    for i in range(1, n): x = -HX+.05+i*dx; quad(s, x-.005, WALL_Y, x+.005, Y1, .003, PAINT, (.36, .36, .42))
    for j in range(1, m): y = WALL_Y+j*dy; quad(s, -HX+.05, y-.005, XP, y+.005, .003, PAINT, (.36, .36, .42))
    for i in range(n):
        for j in range(m):
            if k.random() < .20: quad(s, -HX+.05+i*dx+.02, WALL_Y+j*dy+.02, -HX+.05+(i+1)*dx-.02, WALL_Y+(j+1)*dy-.02, .004, PAINT, k.choice((LILAC, shade(LILAC, 1.3), (.62, .56, .30))))
    quad(s, XP+.1, WALL_Y, HX-.05, Y1, .004, PAINT, shade(INDIGO, 1.6)); quad(s, -.7, -2.86, .7, -2.2, .008, CLOTH, INDIGO); text(s, 'WIPE YOUR BRAIN', .11, (0, -2.53, .010), EAST, NORTH, PAINT, LEMON, 2)
def trim(s):
    for a, b in ((-HX+.05, -.74), (.74, HX-.05)): box(s, ((a+b)/2, WALL_Y+.010, .50), (b-a, .020, 1.0), PAINT, INDIGO); box(s, ((a+b)/2, WALL_Y+.018, 1.03), (b-a, .036, .05), PAINT, LEMON)
    a, b = -HX+.05, HX-.05; box(s, ((a+b)/2, Y1-.010, .50), (b-a, .020, 1.0), PAINT, INDIGO); box(s, ((a+b)/2, Y1-.018, 1.03), (b-a, .036, .05), PAINT, LEMON)
    for e in (-1, 1): box(s, (e*(HX-.06), 0, .50), (.020, 5.85, 1.0), PAINT, INDIGO); box(s, (e*(HX-.068), 0, 1.03), (.036, 5.85, .05), PAINT, LEMON)
def cupboards(s, x0, x1, yb, yf, n, top, words=(), c=WHITE_L):
    """run of cupboards, front at yf; +y or -y front by sign"""
    f = 1 if yf > yb else -1; F_ = F_N if f > 0 else F_S; m = (x0+x1)/2; w = (x1-x0)/n; box(s, (m, (yb+yf-f*.04)/2, .05), (x1-x0-.02, abs(yf-yb)-.04, .10), PAINT, RUB); box(s, (m, (yb+yf)/2, (top+.06)/2), (x1-x0, abs(yf-yb)-.02, top-.14), PAINT, shade(c, .8), .01); box(s, (m, (yb+yf)/2+f*.02, top-.02), (x1-x0+.04, abs(yf-yb)+.06, .04), PAINT, GRAPH, .010)
    for i in range(n):
        x = x0+(i+.5)*w; box(s, (x, yf+f*.004, .66), (w-.03, .018, .22), PAINT, LEMON if i % 3 == 1 else c, .006); box(s, (x, yf+f*.004, .31), (w-.03, .018, .42), PAINT, c, .006); box(s, (x, yf+f*.024, .73), (min(.2, w*.4), .022, .018), PAINT, STEEL); box(s, (x+w*.36, yf+f*.024, .40), (.018, .022, .14), PAINT, STEEL)
        if i < len(words) and words[i]: text(s, words[i], min(.050, 1.25*w/len(words[i])), (x, yf+f*.0135, .63), F_, UP, PAINT, INDIGO, 1)

def island(s, col):
    """chemistry island with a still on it"""
    x0, x1, y0, y1 = ISL; m, n = (x0+x1)/2, (y0+y1)/2; cbox(col, (x0, y0, 0), (x1, y1, BT)); cupboards(s, x0, x1, n, y0, 5, BT, ('STIRRERS', 'SPARE STIRRERS', 'GLASS', 'GLUE FOR GLASS', 'BISCUITS')); cupboards(s, x0, x1, n, y1, 5, BT, ('STRING', 'BIGGER STRING', 'GOGGLES', 'LEMONS', 'NO IDEA'))
    z = BT; [cyl(s, (x, n, z), (x, n, 2.02), .018, None, 10, PAINT, STEEL) for x in (x0+.12, x1-.12)]; [box(s, (m, n, q), (x1-x0-.12, .24, .022), PAINT, WHITE_L, .004) for q in (1.52, 1.90)]; box(s, (m, n, 1.505), (x1-x0-.3, .03, .010), WHITE)
    k = random.Random(8)
    for q in (1.531, 1.911):
        x = x0+.28
        while x < x1-.25:
            t = k.randrange(5); c = k.choice(LIQ); y = n+k.uniform(-.03, .03)
            if t == 0: bottle(s, x, y, q, k.uniform(.16, .24), .035, k.choice(((.35, .14, .03), c, (.10, .20, .10))), k.choice((WHT, RUB))); x += .11
            elif t == 1: flask(s, x, y, q, .065, c, k.uniform(.2, .6), CORK if k.random() < .5 else None); x += .17
            elif t == 2: beaker(s, x, y, q, .05, .12, c, k.uniform(.0, .7)); x += .14
            elif t == 3: can(s, x, y, q, q+.13, .05, c, 12, True); can(s, x, y, q+.13, q+.15, .052, WHT, 12, True); x += .14
            else: bulb(s, x, y, q+.02, .06, c, k.uniform(.3, .6)); torus(s, (x, y, q+.012), EAST, NORTH, .04, .012, CORK, 12, 4); x += .16
    # the still, on the side you see from the door: flame, round flask, bent pipe, coil, catch flask
    y = y0+.17; X = x0+.55; stand(s, X, y+.02, z, .52); cyl(s, (X, y, z), (X, y, z+.012), .05, None, 14, PAINT, BRASS); cyl(s, (X, y, z+.012), (X, y, z+.09), .014, None, 10, PAINT, BRASS); cyl(s, (X, y, z+.09), (X, y, z+.15), .013, .002, 8, FLAME); ring(s, (X, y, z+.17), EAST, NORTH, .055, .005, STEEL, 14); cyl(s, (X, y+.05, z+.17), (X, y+.13, z+.17), .005, None, 6, PAINT, STEEL); bulb(s, X, y, z+.17, .095, LIME, .55)
    A = V((X, y, z+.43)); tube(s, [A, A+UP*.10, A+V((.10, 0, .13)), A+V((.62, 0, -.02))], .011, OFF, 10, GLASS); tube(s, [A+UP*.02, A+UP*.10, A+V((.10, 0, .13)), A+V((.62, 0, -.02))], .005, LIME, 6); B = A+V((.18, 0, .115)); d = V((.52, 0, -.15)).normalized(); cyl(s, B, B+d*.42, .040, None, 14, GLASS, OFF, False); [cyl(s, B+d*q, B+d*(q+.015), .043, None, 14, PAINT, WHT) for q in (0, .405)]; helix(s, B+d*.02, d, NORTH, d.cross(NORTH), .026, .385, 9, .0045, PAINT, SKY_)
    stand(s, X+.55, y+.02, z, .50); C = A+V((.62, 0, -.02)); tube(s, [C, C-UP*.14], .011, OFF, 10, GLASS); flask(s, C.x, y, z, .085, LIME, .35); lob(s, C-UP*.16, (.006, .006, .010), PAINT, LIME, 6, 4)
    # tall spiral, nobody remembers what it is for
    X = m+.10; stand(s, X, y+.03, z, .56); bulb(s, X, y+.01, z+.012, .07, PINK, .6); helix(s, (X, y+.01, z+.20), UP, EAST, NORTH, .055, .26, 6, .009, PAINT, PINK); cyl(s, (X, y+.01, z+.20), (X, y+.01, z+.46), .078, None, 18, GLASS, OFF, False); rim(s, X, y+.01, z+.46, .078); rim(s, X, y+.01, z+.20, .078)
    tube(s, [(X+.055, y+.01, z+.46), (X+.10, y+.01, z+.52), (X+.40, y+.01, z+.50), (X+.42, y+.01, z+.26)], .008, PINK, 7); beaker(s, X+.42, y+.01, z, .065, .16, PINK, .45); tubes(s, X+.72, y, z, .1, 7); tubes(s, X+.85, y+.13, z, -.05, 5)
    # stirrer plate on the far side, balance, notes
    box(s, (m-.75, y1-.20, z+.045), (.24, .24, .09), PAINT, WHITE_L, .015); [cyl(s, (m-.75+e*.06, y1-.079, z+.04), (m-.75+e*.06, y1-.062, z+.04), .018, None, 10, PAINT, GRAPH) for e in (-1, 1)]; beaker(s, m-.75, y1-.20, z+.091, .075, .18, AQUA, .55)
    x = m+.35; box(s, (x, y1-.20, z+.035), (.26, .28, .07), PAINT, WHITE_L, .012); cyl(s, (x, y1-.17, z+.07), (x, y1-.17, z+.085), .085, None, 22, PAINT, STEEL); box(s, (x, y1-.058, z+.035), (.14, .006, .035), GREEN); lob(s, (x, y1-.17, z+.115), (.045, .035, .03), PAINT, ORNG_, 9, 5); board(s, m+.85, y1-.20, z, math.pi+.2)
    for x, c in ((-4.9, LEMON), (-3.1, LILAC)): stool_(s, col, x, y1+.32, c)

def bench(s, col):
    a, b, y0 = -7.75, 5.05, 2.36; m = (a+b)/2; cbox(col, (a, y0, 0), (b, Y1, BT)); cupboards(s, a, b, Y1, y0, 16, BT, ('PLASTERS', 'SLIDES', 'MOULD', 'BETTER MOULD', '', 'GLOVES', 'TONGS', 'SOAP', '', 'OTHER SOAP', 'WIRES', '', 'ROCKS', 'SOFT ROCKS', '', 'EGGS')); z = BT
    box(s, (m, Y1-.014, 1.10), (b-a, .028, .34), PAINT, (.70, .70, .74)); [box(s, (a+.4+i*.8, Y1-.034, 1.09), (.15, .014, .09), PAINT, WHT, .004) for i in range(16)]; [cyl(s, (a+.4+i*.8+e*.035, Y1-.041, 1.09), (a+.4+i*.8+e*.035, Y1-.0425, 1.09), .012, None, 6, PAINT, BLK) for i in range(16) for e in (-1, 1)]
    # sink with a swan-neck tap
    x = -.35; box(s, (x, 2.62, z+.002), (.66, .42, .010), PAINT, STEEL); quad(s, x-.28, 2.45, x+.28, 2.79, z+.0085, PAINT, (.05, .05, .07)); quad(s, x-.25, 2.48, x+.25, 2.76, z+.0095, PAINT, (.16, .17, .20)); cyl(s, (x, 2.60, z+.010), (x, 2.60, z+.012), .03, None, 12, PAINT, BLK); tube(s, [(x, 2.84, z), (x, 2.84, z+.30), (x, 2.80, z+.36), (x, 2.70, z+.37), (x, 2.65, z+.33), (x, 2.65, z+.25)], .013, STEEL, 10); [(cyl(s, (x+e*.10, 2.84, z), (x+e*.10, 2.84, z+.07), .014, None, 8, PAINT, STEEL), box(s, (x+e*.10, 2.81, z+.075), (.022, .09, .014), PAINT, c)) for e, c in ((-1, PINK), (1, SKY_))]
    rackx = x+.62; box(s, (rackx, 2.66, z+.02), (.40, .30, .02), PAINT, WHITE_L); [cyl(s, (rackx-.15+i*.075, 2.58+.13*j, z+.02), (rackx-.15+i*.075, 2.58+.13*j, z+.13), .006, None, 5, PAINT, WHITE_L) for i in range(5) for j in range(2)]; [beaker(s, rackx-.15+i*.15, 2.58, z+.10, .042, .10, OFF, 0) for i in range(3)]
    # two microscopes, slides, dishes with things growing
    scope(s, -6.9, 2.58, z, .15); scope(s, -5.75, 2.60, z, -.2, LEMON); k = random.Random(5)
    for i in range(9):
        X, Y = -5.1+(i % 5)*.15, 2.50+.17*(i//5); cyl(s, (X, Y, z), (X, Y, z+.015), .058, None, 16, PAINT, WHT); disc(s, (X, Y, z+.0156), EAST, NORTH, .052, PAINT, shade(LIQ[i % 6], .9 if i % 2 else 1.4), 16); [disc(s, (X+k.uniform(-.026, .026), Y+k.uniform(-.026, .026), z+.0162+q*.0004), EAST, NORTH, k.uniform(.008, .020), PAINT, LIQ[(i+q+2) % 6], 8) for q in range(4)]
    text(s, 'DO NOT LICK', .05, (-4.75, 2.40, z+.0012), EAST, NORTH, PAINT, WHT, 1)
    # spinner drum (the rotor moves)
    X, Y = -3.45, 2.60; cyl(s, (X, Y, z), (X, Y, z+.20), .21, .20, 28, PAINT, WHITE_L); cyl(s, (X, Y, z+.20), (X, Y, z+.205), .185, None, 28, PAINT, GRAPH); torus(s, (X, Y, z+.205), EAST, NORTH, .19, .016, STEEL, 28, 6); keys(s, (X, Y-.207, z+.10), F_S, UP, .12, .05, 4, 1, .6)
    # flasks in a row, a kettle, gas taps
    for i, (dx, r, c) in enumerate(((0, .10, SKY_), (.24, .075, PINK), (.43, .06, LEMON), (.58, .05, LIME))): flask(s, -2.55+dx, 2.62, z, r, c, .55, CORK if i % 2 else None)
    [(cyl(s, (X, 2.80, z), (X, 2.80, z+.09), .016, None, 10, PAINT, BRASS), cyl(s, (X, 2.80, z+.075), (X, 2.72, z+.075), .008, .006, 8, PAINT, BRASS), box(s, (X, 2.80, z+.10), (.05, .012, .016), PAINT, LEMON)) for X in (-6.35, -4.05, 1.35)]
    # plate for the robot arm: racks and a tray; the arm itself moves
    X, Y = 2.80, 2.66; cyl(s, (X, Y, z), (X, Y, z+.06), .11, .095, 22, PAINT, GRAPH); box(s, (X, 2.45, z+.0025), (1.30, .12, .005), PAINT, LILAC); [tubes(s, X+e*.42, 2.47, z+.005, 0, 6) for e in (-1, 1)]; label(s, (X, y0-.045, z-.02), F_S, .9, 'MIND THE ROBOT. IT IS SHY', INDIGO, WHT, .030)
    # terminal and notes at the end
    display(s, 'cultures', (4.62, Y1-.14, z+.30), F_S, UP, .46, .46, 6, .02); box(s, (4.62, Y1-.13, z+.03), (.22, .16, .06), PAINT, GRAPH, .01); keys(s, (4.62, 2.50, z+.004), EAST, NORTH, .34, .12, 10, 4, .08); book(s, 4.10, 2.58, z, .2, PINK); cabin.plant(s, 1.75, 2.68, z, .30, k); cabin.mug(s, 3.86, 2.62, z, AQUA)
    for x, c in ((-6.9, LILAC), (-5.6, LEMON), (.75, LILAC), (4.55, PINK)): stool_(s, col, x, y0-.34, c)
    label(s, (-.8, Y1-.004, 2.92), F_S, 5.4, 'IF IT GLOWS, WRITE IT DOWN.   IF IT WINKS, CALL US', INDIGO, WHT, .080)

def hood(s, col):
    """fume cupboard on the port end wall, sash half up, something bubbling"""
    x0, x1, y0, y1 = -HX+.05, -HX+.88, -1.05, 1.35; m = (y0+y1)/2; X = (x0+x1)/2; cbox(col, (x0, y0, 0), (x1, y1, 2.6)); box(s, (X, m, .45), (x1-x0, y1-y0, .82), PAINT, WHITE_L, .012); [(box(s, (x1+.005, y0+(i+.5)*.6, .46), (.018, .56, .66), PAINT, LEMON if i in (1, 2) else shade(WHITE_L, .95), .006), box(s, (x1+.024, y0+(i+.5)*.6, .72), (.022, .2, .018), PAINT, STEEL)) for i in range(4)]
    box(s, (X, m, .89), (x1-x0+.05, y1-y0+.03, .05), PAINT, GRAPH, .01); [box(s, (X, y, 1.52), (x1-x0, .05, 1.22), PAINT, WHITE_L, .008) for y in (y0+.025, y1-.025)]; box(s, (x0+.012, m, 1.52), (.024, y1-y0-.1, 1.22), PAINT, (.62, .62, .68)); box(s, (X, m, 2.36), (x1-x0+.02, y1-y0+.02, .48), PAINT, WHITE_L, .015); box(s, (X, m, 2.112), (.12, 1.8, .012), WHITE); cyl(s, (X, m, 2.60), (X, m, CEIL), .16, None, 20, PAINT, STEEL)
    text(s, 'FUMES', .16, (x1+.0115, m, 2.42), F_E, UP, PAINT, INDIGO, 2); text(s, 'THEY SMELL OF BANANA', .050, (x1+.0115, m, 2.25), F_E, UP, PAINT, INDIGO, 1); box(s, (x1+.014, y1-.22, 2.38), (.012, .14, .08), GREEN)
    q = x1-.03; [box(s, (q, m, z), (.03, y1-y0-.10, .035), PAINT, LEMON) for z in (1.56, 2.08)]; pane(s, q, y0+.05, y1-.05, 1.575, 2.08)            # sash, glass
    # inside: cauldron of a flask on a ring, tubes, bubbles
    z = .915; o = (X-.05, m-.35); torus(s, (*o, z+.05), EAST, NORTH, .13, .020, GRAPH, 20, 6); [cyl(s, (o[0]+.13*math.cos(t), o[1]+.13*math.sin(t), z), (o[0]+.13*math.cos(t), o[1]+.13*math.sin(t), z+.05), .012, None, 6, PAINT, GRAPH) for t in (.5, 2.6, 4.7)]; bulb(s, *o, z+.03, .20, LIME, .6); k = random.Random(3); [lob(s, (o[0]+k.uniform(-.13, .13), o[1]+k.uniform(-.13, .13), z+.285), (r, r, r), PAINT, shade(LIME, 1.4), 7, 4) for r in [k.uniform(.012, .035) for _ in range(12)]]
    tube(s, [(*o, z+.58), (*o, z+.70), (o[0], o[1]+.30, z+.74), (o[0], o[1]+.62, z+.50)], .014, LIME, 8); flask(s, o[0], o[1]+.62, z, .12, ORNG_, .5); tubes(s, o[0]+.12, o[1]+1.05, z, math.pi/2, 7); beaker(s, o[0]-.12, o[1]+1.02, z, .07, .17, PINK, .6); [disc(s, (o[0]+.24, o[1]+.10+i*.09, z+.0008), EAST, NORTH, .03+.01*(i % 2), PAINT, shade(LIME, .6), 10) for i in range(3)]

def jars(s, col):
    """backlit shelf of samples"""
    x0, d, y0, y1 = -HX+.05, .32, -2.88, -1.20; m = (y0+y1)/2; cbox(col, (x0, y0, 0), (x0+d, y1, 2.4)); box(s, (x0+.01, m, 1.60), (.02, y1-y0, 1.36), PAINT, WHT); [box(s, (x0+d/2, y, 1.22), (d, .03, 2.40), PAINT, INDIGO, .006) for y in (y0, y1)]; box(s, (x0+d/2, m, .46), (d, y1-y0-.03, .90), PAINT, WHITE_L, .01); [(box(s, (x0+d+.005, m+e*.41, .47), (.014, .78, .76), PAINT, shade(WHITE_L, .93), .005), box(s, (x0+d+.02, m+e*.06, .55), (.02, .02, .16), PAINT, STEEL)) for e in (-1, 1)]; k = random.Random(17); text(s, 'SHY THINGS', .075, (x0+d+.0125, m-.41, .68), F_E, UP, PAINT, INDIGO, 1)
    for j, z in enumerate((.925, 1.40, 1.875, 2.35)):
        box(s, (x0+d/2, m, z), (d, y1-y0-.03, .025), PAINT, INDIGO); z += .0125
        if j == 3: break
        box(s, (x0+.03, m, z+.425), (.02, y1-y0-.1, .012), WHITE)
        for i in range(6):
            y = y0+.17+i*.268; X = x0+.17; h = k.uniform(.20, .30); r = .085; c = LIQ[(i*2+j) % 6]; lc = tuple(.35+.65*v for v in c); cyl(s, (X, y, z), (X, y, z+h), r, None, 14, GLASS, OFF, False); rim(s, X, y, z+h*.86, r*.96); cyl(s, (X, y, z+h), (X, y, z+h+.03), r*.95, None, 14, PAINT, (GRAPH, LEMON, WHT)[(i+j) % 3]); cyl(s, (X, y, z), (X, y, z+.012), r, None, 14, PAINT, GRAPH); box(s, (X+r+.002, y, z+.055), (.004, .075, .042), PAINT, PAPER); q = z+.06+h*.42; t = (i+j*2) % 5
            if t == 0: lob(s, (X, y, q), (.042, .042, .042), PAINT, WHT, 10, 6); disc(s, (X+.0425, y, q), F_E, UP, .020, PAINT, c, 10); disc(s, (X+.0432, y, q), F_E, UP, .009, PAINT, BLK, 8)       # it looks back
            elif t == 1: [limb(s, [(X, y, q+.05), (X+.03*math.cos(a), y+.03*math.sin(a), q-.01), (X+.045*math.cos(a+.6), y+.045*math.sin(a+.6), q-.07)], .008, c, c) for a in (0, 1.26, 2.5, 3.8, 5)]; lob(s, (X, y, q+.05), (.036, .036, .032), PAINT, c, 9, 5)
            elif t == 2: helix(s, (X, y, q-.08), UP, EAST, NORTH, .032, .15, 3, .011, PAINT, c, 9)
            elif t == 3: [lob(s, (X+.03*math.cos(a), y+.03*math.sin(a), q-.05+.03*b), (.022, .022, .022), PAINT, c, 7, 4) for b, a in enumerate((0, 2, 4, 6, 8, 10))]
            else: cyl(s, (X, y, q-.08), (X, y, q+.02), .012, .008, 6, PAINT, LIME); [lob(s, (X+.028*math.cos(a), y+.028*math.sin(a), q+.035), (.020, .020, .010), PAINT, c, 7, 4) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]; lob(s, (X, y, q+.035), (.016, .016, .014), PAINT, LEMON, 7, 4)
def helix_case(s, col):
    """glass column in the corner with the ship cat's DNA in it (the ladder turns)"""
    x, y = DNA; cbox(col, (x-.42, y-.42, 0), (x+.42, y+.42, 2.9)); cyl(s, (x, y, 0), (x, y, .34), .42, .40, 30, PAINT, INDIGO); cyl(s, (x, y, .34), (x, y, .355), .33, None, 30, BAY); cyl(s, (x, y, .355), (x, y, 2.62), .36, None, 30, GLASS, OFF, False); cyl(s, (x, y, 2.62), (x, y, CEIL-.02), .40, .42, 30, PAINT, INDIGO); [torus(s, (x, y, z), EAST, NORTH, .365, .016, LEMON, 30, 5) for z in (.36, 2.62)]; d = V((1, -.75, 0)).normalized(); r = V((.75, 1, 0)).normalized(); label(s, V((x, y, .20))+d*.415, r, .46, 'THE CAT (PLANS)', PAPER, BLK, .042)

def fridge(s, col, x, c, t, u):
    y = WALL_Y; cbox(col, (x-.40, y, 0), (x+.40, y+.64, 2.0)); box(s, (x, y+.30, 1.0), (.80, .60, 1.96), PAINT, c, .03); [box(s, (x, y+.615, z), (.76, .04, h), PAINT, c, .015) for z, h in ((.67, 1.20), (1.63, .64))]; [box(s, (x-.30, y+.655, z), (.03, .05, h), PAINT, STEEL, .008) for z, h in ((.95, .40), (1.50, .22))]; label(s, (x+.02, y+.635, 1.70), F_N, .56, t, PAPER, INDIGO, .066); text(s, u, .046, (x+.02, y+.6355, 1.56), F_N, UP, PAINT, WHT, 1); k = random.Random(t)
    for i in range(4): q = V((x+k.uniform(-.22, .28), y+.6365, .60+i*.17)); a = k.uniform(-.15, .15); obox(s, q, F_N*math.cos(a)+UP*math.sin(a), UP*math.cos(a)-F_N*math.sin(a), NORTH, .055, .06, .003, PAINT, (LEMON, PINK, WHT, AQUA)[i]); [box(s, q+V((0, .0045, .02-.02*j)), (.07, .002, .004), PAINT, INDIGO) for j in range(3)]
def wall_left(s, col):
    fridge(s, col, -8.10, SKY_, 'SAMPLES', 'NOT LUNCH'); fridge(s, col, -7.22, PINK, 'LUNCH', 'NOT SAMPLES'); label(s, W(-7.66, 2.30, .02), F_N, 1.6, 'WE CHECKED. TWICE.', INDIGO, WHT, .07)
    a, b = -6.45, -1.25; y0 = WALL_Y+.02; cbox(col, (a, WALL_Y, 0), (b, y0+.52, BT)); cupboards(s, a, b, y0, y0+.50, 7, BT, ('PENS', 'PENS THAT WORK', 'SOCKS', 'MAGNETS', 'MORE MAGNETS', 'SPARE CAT', 'HATS')); z = BT; y = y0+.24
    # white board, worked on for days
    x, zc = -5.15, 1.92; w, h = 2.30, 1.10; F = WALL_Y+.032; box(s, (x, WALL_Y+.014, zc), (w+.08, .028, h+.08), PAINT, STEEL, .006); box(s, (x, WALL_Y+.028, zc), (w, .008, h), PAINT, (.90, .90, .90)); box(s, (x, WALL_Y+.06, zc-h/2-.03), (1.2, .08, .02), PAINT, STEEL); P = lambda u, v: V((x-u, F+.0015, zc+v))
    T = lambda t, z_, u, v, c=INDIGO: text(s, t, z_, P(u, v), F_N, UP, PAINT, c, 1); L = lambda pts, c, r=.006: [obox(s, (p+q)/2, (q-p).normalized(), (q-p).normalized().cross(NORTH), NORTH, (q-p).length/2+r*.5, r, .0012, PAINT, c) for p, q in zip([P(*k) for k in pts], [P(*k) for k in pts][1:])]
    T('E = mc', .13, -.80, .40); T('2', .07, -.555, .455); T('(checked)', .055, -.76, .27, PINK); T('SPOON + ? = SPOONS', .085, -.52, .10); T('? = soup', .085, -.78, -.04, PINK); L([(-1.05, -.13), (-.10, -.13)], INDIGO); T('17 x 3 = 52', .085, -.72, -.25); T('51', .11, -.28, -.25, PINK); L([(-.52, -.21), (-.42, -.29)], PINK, .008); L([(-.52, -.29), (-.42, -.21)], PINK, .008); T('NEARLY!', .10, -.75, -.42, AQUA)
    L([(.10, -.38), (.10, .44)], INDIGO); L([(.10, -.38), (1.05, -.38)], INDIGO); L([(.12+.045*i, -.34+.70*(i/20)**2.2+.02*math.sin(i*1.9)) for i in range(20)], PINK, .009); T('NOISE', .055, .26, .47); T('TIME', .055, .92, -.45); L([(.60, .20), (.76, .10), (.84, .02)], AQUA); T('BANG', .075, .50, .25, AQUA); L([(.62+.10*math.cos(t), -.18+.10*math.sin(t)) for t in [q*math.pi/8 for q in range(17)]], AQUA); [L([(.59+e*.06, -.14), (.59+e*.06+.005, -.17)], AQUA, .008) for e in (0, 1)]; L([(.57, -.21), (.62, -.235), (.67, -.21)], AQUA)
    display(s, 'elements', (-2.52, WALL_Y, 1.90), F_N, UP, 2.12, 1.06, 14, .03)
    scope(s, -1.62, y, z, math.pi+.2, PINK); [(cyl(s, (-5.9+i*.20, y-.02, z), (-5.9+i*.20, y-.02, z+.20+.05*(i % 2)), .06, .02, 12, PAINT, (LEMON, LILAC)[i % 2]), lob(s, (-5.9+i*.20, y-.02, z+.24+.05*(i % 2)), (.05, .05, .05), PAINT, LIQ[i], 10, 6)) for i in range(2)]
    # box printer spitting out a long strip of results
    x = -3.75; box(s, (x, y, z+.11), (.44, .34, .22), PAINT, WHITE_L, .02); box(s, (x, y+.172, z+.15), (.30, .008, .02), PAINT, BLK); box(s, (x-.12, y+.172, z+.07), (.05, .008, .02), GREEN); cloth_p(s, lambda u, v: V((x+(u-.5)*.24, y+.175+.16*math.sin(math.pi*.5*min(1, v*2.2))+.02*math.sin(v*14)*v, z+.15-max(0, v-.10)*1.02)), 1, 22, PAPER)
    k = random.Random(2); cabin.books(s, -4.75, y-.06, z, 6, k); book(s, -3.10, y, z, math.pi-.2, SKY_); beaker(s, -2.6, y, z, .05, .12, (.10, .05, .02), .6); board(s, -2.15, y+.02, z, math.pi+.1); [cyl(s, (-2.6+.02*q, y+.01*q, z+.02), (-2.62+.05*q, y+.02, z+.21), .005, None, 6, PAINT, c) for q, c in ((-1, LEMON), (1, PINK))]
def coat(s, x, y, z, c, k):
    """lab coat on a hook; only the side you can see"""
    ph = k.uniform(0, 6); cyl(s, (x, y, z+.03), (x, y+.08, z+.05), .012, None, 6, PAINT, STEEL)
    def f(u, v): a = math.pi*u; w = .10+.12*min(1, v*3.2)+.03*v; return V((x+w*math.cos(a)*(1+.03*math.sin(9*v+ph)), y+.02+(.05+.06*math.sin(math.pi*min(1, v+.1)))*math.sin(a)+.012*math.sin(6*a+ph)*v, z-1.02*v))
    surf(s, lambda u, v: f(1-u, v), 16, 10, CLOTH, c)
    for e in (-1, 1): cyl(s, (x+e*.17, y+.06, z-.08), (x+e*.215, y+.07, z-.70), .055, .048, 9, CLOTH, shade(c, .92)); box(s, (x+e*.10, y+.112, z-.66), (.11, .012, .10), CLOTH, shade(c, .9), .004)
    [cyl(s, (x, y+.115, z-.20-q*.16), (x, y+.128, z-.20-q*.16), .011, None, 7, PAINT, INDIGO) for q in range(4)]; box(s, (x+.09, y+.10, z-.30), (.06, .02, .035), PAINT, (LEMON, PINK)[x > 1.2])
def wall_right(s, col):
    # coats, goggles
    k = random.Random(6); box(s, W(1.22, 1.90, .012), (.86, .024, .09), PAINT, INDIGO, .006); [coat(s, x, WALL_Y+.02, 1.86, c, k) for x, c in ((.96, WHT), (1.44, WHT))]; text(s, 'COATS ON. HATS OFF', .058, W(1.22, 1.905, .0255), F_N, UP, PAINT, WHT, 1)
    # emergency shower with a chain, and a duck in case
    x, y = 2.12, WALL_Y+.36; tube(s, [(x, WALL_Y, 2.42), (x, y, 2.42), (x, y, 2.30)], .022, LEMON, 10); tube(s, [(x, WALL_Y+.03, 0), (x, WALL_Y+.03, 2.42)], .022, LEMON, 10); bell(s, (x, y, 2.32), (x, y, 2.22), .03, .15, 22, PAINT, LEMON); [cyl(s, (x+.09, y-.12+.03*0, 2.38-i*.045), (x+.09, y-.12, 2.38-i*.045-.03), .006, None, 5, PAINT, STEEL) for i in range(13)]; tube(s, [(x+.09, y-.12, 1.79), (x+.02, y-.12, 1.68), (x+.16, y-.12, 1.68), (x+.09, y-.12, 1.79)], .009, PINK, 6); hazard(s, x-.45, WALL_Y+.03, x+.45, WALL_Y+.14, .010); hazard(s, x-.45, WALL_Y+.80, x+.45, WALL_Y+.91, .010); box(s, (x, y+.05, .010), (.34, .34, .012), PAINT, STEEL); [box(s, (x-.12+i*.06, y+.05, .0165), (.02, .28, .002), PAINT, BLK) for i in range(5)]; label(s, W(x, 1.38, .06), F_N, .50, 'ON FIRE? PULL', PINK, WHT, .050); box(s, W(x, .98, .10), (.30, .18, .025), PAINT, LEMON, .006); duck(s, x, WALL_Y+.10, .993, math.pi+.3, .55)
    # desk with the big analyser
    a, b = 2.80, 4.40; m = (a+b)/2; y = WALL_Y+.02; cbox(col, (a, WALL_Y, 0), (b, y+.64, .78)); box(s, (m, y+.32, .74), (b-a, .66, .05), PAINT, GRAPH, .012); [box(s, (q, y+.30, .36), (.34, .56, .70), PAINT, WHITE_L, .012) for q in (a+.19, b-.19)]; [box(s, (q, y+.587, z), (.29, .016, .19), PAINT, (LEMON, WHITE_L, WHITE_L)[i], .005) for q in (a+.19, b-.19) for i, z in enumerate((.60, .38, .16))]
    display(s, 'spectrum', (3.22, WALL_Y, 1.62), F_N, UP, .74, .74, 8, .025); display(s, 'scan', (4.02, WALL_Y, 1.62), F_N, UP, .56, .56, 6, .025); keys(s, (m, y+.36, .768), WEST, SOUTH, .44, .15, 12, 4, .1); cabin.mug(s, 3.02, y+.40, .765, LEMON); sheet(s, 4.05, y+.42, .766, .2); swivel(s, col, m, y+1.00, math.pi-.3, LILAC)
    # electron microscope
    x, y = 5.40, WALL_Y+.44; cbox(col, (x-.60, WALL_Y, 0), (x+.60, WALL_Y+.88, 1.0)); cbox(col, (x-.24, y-.24, 1.0), (x+.24, y+.24, 2.5)); box(s, (x, y, .40), (1.16, .82, .74), PAINT, WHITE_L, .03); box(s, (x, y, .05), (1.06, .72, .10), PAINT, RUB); box(s, (x, y, .80), (1.22, .88, .06), PAINT, INDIGO, .015)
    for z0, z1, r, c in ((.83, 1.05, .21, WHITE_L), (1.05, 1.12, .24, STEEL), (1.12, 1.42, .17, WHITE_L), (1.42, 1.48, .21, LEMON), (1.48, 1.80, .15, WHITE_L), (1.80, 1.86, .19, STEEL), (1.86, 2.16, .13, LILAC), (2.16, 2.22, .16, STEEL), (2.22, 2.44, .11, .0)): cyl(s, (x, y, z0), (x, y, z1), r, None, 26, PAINT, c or INDIGO)
    [cyl(s, (x+.24*math.cos(t), y+.24*math.sin(t), 1.12), (x+.24*math.cos(t), y+.24*math.sin(t), 1.0), .014, None, 6, PAINT, GRAPH) for t in [q*math.pi/4 for q in range(8)]]; limb(s, [(x, y, 2.42), (x-.10, y-.20, 2.62), (x-.22, WALL_Y, 2.62)], .035, GRAPH, GRAPH); cyl(s, (x+.14, y+.02, 1.28), (x+.34, y+.10, 1.34), .05, .06, 16, PAINT, STEEL); cyl(s, (x, y+.20, .94), (x, y+.27, .96), .085, .09, 20, PAINT, GRAPH); disc(s, V((x, y+.27, .96))+V((0, .0012, 0)), F_N, UP, .070, GREEN, OFF, 18); keys(s, (x-.36, y+.30, .832), WEST, SOUTH, .30, .20, 5, 4, .5); [(cyl(s, (x+.36+q*.10, y+.30, .83), (x+.36+q*.10, y+.30, .87), .032, None, 14, PAINT, GRAPH)) for q in (0, 1)]; label(s, (x, y+.414, .55), F_N, .84, 'SEES VERY SMALL THINGS', INDIGO, WHT, .046); label(s, (x, y+.414, .40), F_N, .62, 'HATES BEING BUMPED', PAPER, PINK, .040)

def scanner(s, col):
    """turntable with a rock on it, under a hoop of light (table and hoop move)"""
    x, y = SCAN; cbox(col, (x-.62, y-.62, 0), (x+.62, y+.62, .92)); cyl(s, (x, y, 0), (x, y, .10), .66, .62, 36, PAINT, RUB); cyl(s, (x, y, .10), (x, y, .74), .52, .46, 36, PAINT, WHITE_L); torus(s, (x, y, .42), EAST, NORTH, .495, .016, LEMON, 36, 6); cyl(s, (x, y, .74), (x, y, .80), .60, .62, 36, PAINT, INDIGO); torus(s, (x, y, .80), EAST, NORTH, .60, .016, LEMON, 36, 6)
    for e in (-1, 1): box(s, (x+e*.72, y, .52), (.10, .22, 1.04), PAINT, WHITE_L, .02); cyl(s, (x+e*.66, y, 1.0), (x+e*.79, y, 1.0), .085, None, 18, PAINT, LEMON); cbox(col, (x+e*.72-.06, y-.12, 0), (x+e*.72+.06, y+.12, 1.1))
    d = V((-.55, -1, 0)).normalized(); r = V((1, -.55, 0)).normalized(); label(s, V((x, y, .60))+d*.500, r, .52, 'ROCK 7', PAPER, INDIGO, .075); label(s, V((x, y, .30))+d*.522, r, .62, 'MAY BE AN EGG', PAPER, PINK, .056); keys(s, V((x, y, .47))+SOUTH*.49, F_S, UP, .20, .10, 5, 2, .6); quad(s, x-.95, y-.95, x+.95, y-.90, .006, PAINT, LEMON); quad(s, x-.95, y+.90, x+.95, y+.95, .006, PAINT, LEMON); [quad(s, x+e*.925-.025, y-.90, x+e*.925+.025, y+.90, .006, PAINT, LEMON) for e in (-1, 1)]

DY0, DY1, DZ = -1.72, -.62, 2.15
def partition(s, col):
    """glass wall with an open doorway"""
    th = .10; L = [(-2.72, -1.90), (-.44, .98), (1.06, 2.76)]; wall(s, col, 'x', XP, th, WALL_Y, Y1, 0, CEIL, [(DY0, DY1, 0, DZ)]+[(a, b, .92, 2.38) for a, b in L], SKIN, PALEV); box(s, (XP+th/2, 0, 3.16), (th, 4.2, .33), PAINT, INDIGO)
    for a, b in L: pane(s, XP+th/2, a, b, .92, 2.38); cbox(col, (XP, a, .92), (XP+th, b, 2.38))
    for k, x in ((-1, XP), (1, XP+th)):
        F_ = F_W if k < 0 else F_E; X = x+k*.016
        for a, b in L: [box(s, (X, (p+q)/2, (u+v)/2), (.036, q-p, v-u), PAINT, INDIGO, .005) for p, q, u, v in ((a-.05, a, .87, 2.43), (b, b+.05, .87, 2.43), (a, b, .87, .92), (a, b, 2.38, 2.43))]
        [box(s, (X, (p+q)/2, (u+v)/2), (.05, q-p, v-u), PAINT, LEMON, .008) for p, q, u, v in ((DY0-.09, DY0, 0, DZ+.09), (DY1, DY1+.09, 0, DZ+.09), (DY0, DY1, DZ, DZ+.09))]
    for a, b, t, c, z in ((-.44, .98, 'PLEASE DO NOT TAP THE GLASS', INDIGO, .062), (1.06, 2.76, 'HE TAPS BACK', PINK, .085)): label(s, (XP-.002, (a+b)/2, .62), F_W, b-a-.06, t, PAPER, c, z)
    label(s, (XP-.002, (DY0+DY1)/2, 2.52), F_W, 1.28, 'VISITORS FOR GERALD', INDIGO, WHT, .078); label(s, (XP-.002, -2.31, .62), F_W, .78, 'SHOES OFF. HE HAS NONE', PAPER, INDIGO, .040)

def tankroom(s, col):
    x, y = TANK; cbox(col, (x-TR, y-TR, 0), (x+TR, y+TR, 2.9)); cyl(s, (x, y, 0), (x, y, .12), TR+.16, TR+.12, 44, PAINT, RUB); cyl(s, (x, y, .12), (x, y, TB-.06), TR+.07, TR+.03, 44, PAINT, WHITE_L); cyl(s, (x, y, TB-.06), (x, y, TB), TR+.08, None, 44, PAINT, LEMON); cyl(s, (x, y, TB), (x, y, TB+.012), TR-.05, None, 44, PAINT, (.20, .16, .34))
    cyl(s, (x, y, TB), (x, y, TT_), TR, None, 44, GLASS, OFF, False); cyl(s, (x, y, TT_), (x, y, TT_+.10), TR+.08, None, 44, PAINT, LEMON); cyl(s, (x, y, TT_+.10), (x, y, CEIL+.31), TR-.02, TR-.10, 44, PAINT, WHITE_L); disc(s, (x, y, TT_-.004), EAST, SOUTH, TR-.03, WHITE, OFF, 36); cyl(s, (x, y, TB+.02), (x, y, TT_-.14), TR-.02, None, 44, WATER, OFF, False); torus(s, (x, y, TB+.02), EAST, NORTH, TR-.04, .014, LEMON, 44, 5)
    k = random.Random(21)
    for i in range(10): a = k.uniform(0, 6.28); r = k.uniform(.36, .54); lob(s, (x+r*math.cos(a), y+r*math.sin(a), TB+.03), (k.uniform(.05, .11), k.uniform(.05, .10), k.uniform(.03, .07)), PAINT, k.choice(((.30, .26, .40), (.44, .38, .30))), 8, 5)
    for i in range(7):                                       # weed
        a = 2.2+i*.42; r = .50; P = [V((x+(r+.03*math.sin(j*1.5+i))*math.cos(a+.05*j*(-1)**i), y+(r+.03*math.sin(j*1.5+i))*math.sin(a+.05*j*(-1)**i), TB+.01+j*.13)) for j in range(4+i % 4)]; [cyl(s, p, q, .020*(1-j/9), .020*(1-(j+1)/9), 6, PAINT, (.10, .46, .30) if i % 2 else (.20, .56, .12), False) for j, (p, q) in enumerate(zip(P, P[1:]))]
    [lob(s, (x+k.uniform(-.5, .5)*.9, y+k.uniform(-.40, .40), k.uniform(TB+.3, TT_-.2)), (r, r, r), GLASS, OFF, 7, 4) for r in [k.uniform(.012, .035) for _ in range(24)]]
    # his little castle and his ball
    a = 4.6; X, Y = x+.38*math.cos(a), y+.38*math.sin(a); cyl(s, (X, Y, TB+.01), (X, Y, TB+.22), .085, .08, 12, PAINT, PINK); cyl(s, (X, Y, TB+.22), (X, Y, TB+.34), .10, .0, 12, PAINT, LEMON); disc(s, (X, Y-.084, TB+.07), EAST, UP, .034, PAINT, BLK, 10); lob(s, (x-.36, y-.22, TB+.08), (.065, .065, .065), PAINT, ORNG_, 10, 6)
    label(s, V((x, y, .32))+WEST*(TR+.052), F_W, .80, 'GERALD', INDIGO, WHT, .13)
    # pipes, pump and filter by the outer wall
    for i, (X, c) in enumerate(((6.75, AQUA), (6.95, LILAC), (9.12, LEMON))): tube(s, [(X, Y1-.12, .0), (X, Y1-.12, 2.6 if i < 2 else CEIL)], .040, c, 12); [cyl(s, (X, Y1-.12, z), (X, Y1-.12, z+.04), .058, None, 14, PAINT, STEEL) for z in (.5, 1.4, 2.3)]
    tube(s, [(6.75, Y1-.12, 2.6), (x-.30, Y1-.12, 2.72), (x-.30, y+.40, 2.72)], .040, AQUA, 12); tube(s, [(6.95, Y1-.12, 2.6), (x-.12, Y1-.12, 2.60), (x-.12, y+.50, 2.60)], .040, LILAC, 12); [cyl(s, (7.55+i*.42, Y1-.20, .10), (7.55+i*.42, Y1-.20, 1.05), .15, None, 20, PAINT, c) for i, c in enumerate((WHITE_L, SKY_, WHITE_L))]; [lob(s, (7.55+i*.42, Y1-.20, 1.05), (.15, .15, .07), PAINT, STEEL, 16, 5) for i in range(3)]; cbox(col, (6.65, Y1-.40, 0), (9.25, Y1, 1.2)); [box(s, (7.55+i*.42, Y1-.353, .70), (.12, .012, .20), PAINT, PAPER) or text(s, t, .040, (7.55+i*.42, Y1-.3605, .70), F_S, UP, PAINT, INDIGO, 1) for i, t in enumerate(('SALT', 'SUGAR', 'TEA'))]
    # end wall: his chart and the empty tanks
    X = HX-.05; display(s, 'gerald', (X, -.55, 1.72), F_W, UP, .92, .92, 8, .03)
    y0, y1 = -2.85, -1.45; cbox(col, (X-.50, y0, 0), (X, y1, 1.5)); box(s, (X-.25, (y0+y1)/2, .42), (.50, y1-y0, .84), PAINT, WHITE_L, .015); box(s, (X-.26, (y0+y1)/2, .86), (.54, y1-y0+.03, .04), PAINT, GRAPH)
    for i, t in enumerate(('13. ASLEEP', '14. LEFT')):
        Y = y0+.36+i*.70; box(s, (X-.25, Y, .90), (.42, .60, .04), PAINT, INDIGO); b = [(X-.45, Y-.29), (X-.05, Y-.29), (X-.05, Y+.29), (X-.45, Y+.29)]; [s.face([(*p, .92), (*q, .92), (*q, 1.42), (*p, 1.42)], GLASS) for p, q in zip(b, b[1:]+b[:1])]; [s.face([(*p, .92), (*q, .92), (*q, 1.42), (*p, 1.42)][::-1], GLASS) for p, q in zip(b, b[1:]+b[:1])]; box(s, (X-.25, Y, 1.44), (.42, .60, .04), PAINT, INDIGO); quad(s, X-.43, Y-.27, X-.07, Y+.27, .9215, PAINT, (.44, .38, .30)); label(s, (X-.504, Y, .60), F_W, .56, t, PAPER, INDIGO, .062)
    Y = y0+.36; lob(s, (X-.25, Y, .985), (.13, .17, .065), PAINT, AQUA, 14, 7); [cyl(s, (X-.375, Y+e*.05-.02, 1.0), (X-.375, Y+e*.05+.02, 1.0), .004, None, 5, PAINT, BLK) for e in (-1, 1)]; Y += .70; ring(s, (X-.25, Y, .925), EAST, NORTH, .06, .012, PINK, 14); text(s, 'BACK SOON', .05, (X-.055, Y, 1.2), F_W, UP, PAINT, WHT, 1)
    # corridor wall: what he eats, and his music
    x0, x1 = 6.75, 8.30; y0 = WALL_Y; cbox(col, (x0, y0, 0), (x1, y0+.45, BT)); cupboards(s, x0, x1, y0+.02, y0+.44, 3, BT, ('BISCUITS', 'JAZZ', 'MORE JAZZ')); radio(s, 7.95, y0+.22, BT, math.pi-.2); [can(s, 6.98+i*.13, y0+.20, BT, BT+.20, .055, c, 12, True) for i, c in enumerate((PINK, LEMON, AQUA))]; o = W(7.52, 1.82, 0); box(s, o+NORTH*.012, (1.44, .024, .92), PAINT, PAPER, .004); [text(s, t, z_, o+V((0, .0255, z)), F_N, UP, PAINT, c, 1) for t, z_, z, c in (('GERALD LIKES', .115, .30, INDIGO), ('biscuits, jazz, winning', .078, .12, AQUA), ('GERALD DOES NOT LIKE', .080, -.10, INDIGO), ('Mondays, forks, Otto', .078, -.27, PINK))]

# ================================================================== PARTS THAT MOVE
def gerald(s):
    """big soft head, two eyes, eight arms; looks towards -x (the door side). Origin in the middle of the tank"""
    s.mat(M.Scale(1.18, 4)); z = .28; surf(s, lambda u, v: V((.33*math.sin(math.pi*.62*(1-v))*math.cos(2*math.pi*u), .33*math.sin(math.pi*.62*(1-v))*math.sin(2*math.pi*u), z+.36*math.cos(math.pi*.62*(1-v)))), 32, 14, PAINT, GERC); lob(s, (0, 0, z-.13), (.30, .30, .10), PAINT, shade(GERC, .75), 24, 7)
    k = random.Random(9)
    for i in range(16): a = k.uniform(0, 6.28); b = k.uniform(.25, 1.0); n = V((math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), math.cos(b))); n.x < -.62 or lob(s, (n.x*.325, n.y*.325, z+n.z*.355), (.030, .030, .022), GROW, OFF, 8, 4)
    for e in (-1, 1): o = V((-.27, e*.125, z+.10)); lob(s, o, (.095, .100, .110), PAINT, WHT, 16, 9); lob(s, o+V((-.055, -e*.008, 0)), (.050, .058, .066), PAINT, (.10, .34, .36), 12, 7); lob(s, o+V((-.082, -e*.010, 0)), (.028, .034, .042), PAINT, BLK, 10, 6); lob(s, o+V((-.104, -e*.028, .024)), (.010, .013, .014), WHITE, OFF, 6, 4)
    tube(s, [(-.300, -.075, z-.045), (-.322, -.04, z-.068), (-.328, 0, z-.075), (-.322, .04, z-.068), (-.300, .075, z-.045)], .010, BLK, 6); [lob(s, (-.285, e*.20, z-.03), (.02, .035, .022), PAINT, PINK, 8, 5) for e in (-1, 1)]
    for i in range(8):
        a = i*math.pi/4+.39; up = i == 3; P = []                                # one arm waves
        for j in range(11):
            t = j/10
            if up: r = .20+.26*t; h = z-.16-.18*math.sin(math.pi*t)+.62*t**1.6; b = a+.10*math.sin(t*5)
            else: r = .19+.16*math.sin(t*2.6+i)*t+.10*t; h = z-.16-.72*t+.05*math.sin(t*7+i*2); b = a+.34*math.sin(t*4.2+i*1.3)
            P.append(V((r*math.cos(b), r*math.sin(b), h)))
        [cyl(s, p, q, .058*(1-j/10)+.012, .058*(1-(j+1)/10)+.012, 9, PAINT, GERC if j % 2 else shade(GERC, 1.18), False) for j, (p, q) in enumerate(zip(P, P[1:]))]; lob(s, P[-1], (.014, .014, .014), GROW, OFF, 7, 4)
    s.mat(M())
def rung_ladder(s):
    n = 34; L = 2.10
    for e in (0, math.pi): P = [V((.20*math.cos(e+i*.32), .20*math.sin(e+i*.32), -L/2+L*i/n)) for i in range(n+1)]; tube(s, P, .020, PINK if e else AQUA, 8); [lob(s, p, (.030, .030, .030), PAINT, PINK if e else AQUA, 6, 4) for p in P]
    for i in range(n+1): a = i*.32; p = V((.19*math.cos(a), .19*math.sin(a), -L/2+L*i/n)); q = V((-p.x, -p.y, p.z)); m = (p+q)/2; c = ((LEMON, WHT), (LIME, ORNG_))[(i*7) % 3 % 2]; cyl(s, p, m, .010, None, 6, PAINT, c[0], False); cyl(s, m, q, .010, None, 6, PAINT, c[1], False)
def rock(s):
    cyl(s, (0, 0, 0), (0, 0, .03), .44, None, 32, PAINT, STEEL); [box(s, (.40*math.cos(t), .40*math.sin(t), .032), (.05, .02, .006), PAINT, LEMON) for t in [q*math.pi/6 for q in range(12)]]; k = random.Random(12); ph = [(k.uniform(1, 5), k.uniform(1, 5), k.uniform(0, 6)) for _ in range(6)]
    def f(u, v): a, b = 2*math.pi*u, math.pi*v; n = V((math.cos(a)*math.sin(b), math.sin(a)*math.sin(b), -math.cos(b))); r = 1+.055*sum(math.sin(3*n.x*p+4*n.y*q+4*n.z+w) for p, q, w in ph); return V((n.x*.27*r, n.y*.23*r, .27+n.z*.25*r))
    surf(s, f, 28, 14, PAINT, (.26, .20, .24)); P = [f(.70+.07*math.sin(i*2.1), .30+.06*i) for i in range(8)]; tube(s, [p+(p-V((0, 0, .27))).normalized()*.004 for p in P], .010, OFF, 6, GROW); tube(s, [P[3], f(.80, .55), f(.86, .50)], .008, OFF, 6, GROW); tube(s, [P[4], f(.60, .60), f(.55, .55)], .008, OFF, 6, GROW)
def hoop(s):
    n = 26; R = .62; tube(s, [(R*math.cos(math.pi*i/n), 0, R*math.sin(math.pi*i/n)) for i in range(n+1)], .034, WHITE_L, 12); tube(s, [((R-.034)*math.cos(math.pi*(.06+.88*i/n)), 0, (R-.034)*math.sin(math.pi*(.06+.88*i/n))) for i in range(n+1)], .012, OFF, 6, STRIP); [cyl(s, (e*.55, 0, 0), (e*.665, 0, 0), .06, None, 14, PAINT, GRAPH) for e in (-1, 1)]; box(s, (0, 0, R+.03), (.16, .12, .08), PAINT, LEMON, .015)
def rotor(s):
    cyl(s, (0, 0, 0), (0, 0, .035), .06, .05, 14, PAINT, STEEL); [cyl(s, (.05*math.cos(t), .05*math.sin(t), .02), (.155*math.cos(t), .155*math.sin(t), .045), .020, None, 9, PAINT, LIQ[i]) for i, t in enumerate([q*math.pi/3 for q in range(6)])]
def pipetter(s):
    """arm that never quite finds the right tube; origin on its foot"""
    cyl(s, (0, 0, 0), (0, 0, .10), .075, .065, 20, PAINT, LEMON); limb(s, [(0, 0, .10), (0, -.02, .42), (0, -.20, .50), (0, -.24, .36)], .036, WHITE_L, INDIGO); cyl(s, (0, -.24, .38), (0, -.24, .27), .024, .018, 12, PAINT, GRAPH); cyl(s, (0, -.24, .27), (0, -.24, .18), .007, .003, 8, PAINT, PINK); [lob(s, (e*.022, -.225, .525), (.017, .015, .020), PAINT, WHT, 8, 5) or lob(s, (e*.022, -.239, .526), (.008, .006, .010), PAINT, BLK, 6, 4) for e in (-1, 1)]
def stirbar(s): cyl(s, (-.035, 0, 0), (.035, 0, 0), .009, None, 8, PAINT, WHT); cyl(s, (.02, 0, .0), (.045, .012, .20), .005, None, 6, PAINT, STEEL)
SPIN = [('Swing_Y_5_55_Gerald', gerald, (*TANK, 1.55)), ('Spin_Y_5_Ladder', rung_ladder, (*DNA, 1.49)), ('Spin_Y_4_Rock', rock, (*SCAN, .80)), ('Swing_X_7_70_Hoop', hoop, (*SCAN, 1.0)), ('Spin_Y_90_Rotor', rotor, (-3.45, 2.60, BT+.206)), ('Swing_Y_9_100_Pipetter', pipetter, (2.80, 2.66, BT+.06)), ('Spin_Y_60_Stirrer', stirbar, (ISL[0]+1.7-.75, ISL[3]-.20, BT+.196)), ('Spin_Z_1_SecondHand', pods.hand, (1.75, WALL_Y+.056, 2.62))]

# ================================================================== SETTINGS
def rover(s, x, y, a, z=0.):
    turned(s, x, y, a, z); box(s, (0, 0, .13), (.24, .34, .07), PAINT, LEMON, .012); box(s, (0, .03, .172), (.22, .26, .010), SOLAR, (.03, .05, .16)); [cyl(s, (e*.13, q, .055), (e*.18, q, .055), .055, None, 14, PAINT, RUB) for e in (-1, 1) for q in (-.13, 0, .13)]; cyl(s, (0, -.12, .16), (0, -.12, .34), .010, None, 8, PAINT, STEEL); box(s, (0, -.12, .37), (.13, .07, .07), PAINT, WHITE_L, .012); [(cyl(s, (e*.033, -.155, .37), (e*.033, -.17, .37), .024, None, 12, PAINT, GRAPH), disc(s, (e*.033, -.1705, .37), F_S, UP, .015, GREEN, OFF, 10)) for e in (-1, 1)]; s.mat(M())
def easel(s, x, y, a, w, h, zc, lines):
    turned(s, x, y, a); [cyl(s, (e*w*.42, .02, 0), (e*w*.34, .06, zc+h/2+.12), .015, None, 8, PAINT, CORK) for e in (-1, 1)]; cyl(s, (0, .48, 0), (0, .08, zc+h/2), .015, None, 8, PAINT, CORK); box(s, (0, 0, zc), (w, .022, h), PAINT, (.90, .90, .88)); [text(s, t, z_, (u, -.0125, zc+v), F_S, UP, PAINT, c, 1) for t, z_, u, v, c in lines]
def setting(s, kind):
    k = random.Random('lab'+kind); z = BT
    if kind == 'A':
        # noughts and crosses with Gerald
        x, y, a = 8.78, -.95, -1.05; w = .84; easel(s, 6.80, 1.95, -.12, .60, .86, 1.22, [('GERALD', .075, -.13, .34, GERC), ('US', .075, .18, .34, INDIGO), ('14', .11, -.13, .19, GERC), ('0', .11, .18, .19, INDIGO)]); g = lambda u, v: V((u, -.0125, 1.22-.16+v)); Ln = lambda p, q, c, r=.007: obox(s, (g(*p)+g(*q))/2, (g(*q)-g(*p)).normalized(), (g(*q)-g(*p)).normalized().cross(NORTH), SOUTH, (g(*q)-g(*p)).length/2, r, .0015, PAINT, c)
        for e in (-1, 1): Ln((e*.075, -.22), (e*.075, .22), INDIGO); Ln((-.22, e*.075), (.22, e*.075), INDIGO)
        for u, v in ((-.15, .15), (0, 0), (.15, -.15)): [Ln((u-.045, v-.045*e), (u+.045, v+.045*e), GERC, .009) for e in (-1, 1)]
        for u, v in ((.15, .15), (-.15, 0)): P = [(u+.048*math.cos(t), v+.048*math.sin(t)) for t in [q*math.pi/6 for q in range(13)]]; [Ln(p, q, AQUA, .008) for p, q in zip(P, P[1:])]
        s.mat(M()); stool(s, 6.86, 1.20, LILAC, .46)
        cat(s, -1.35, 2.62, z); rover(s, .95, .95, 2.4); [quad(s, .95+.95*i*.12+e*.10-.02, 1.15+i*.10, .95+.95*i*.12+e*.10+.02, 1.19+i*.10, .0055, PAINT, GRAPH) for i in range(8) for e in (-1, 1)]
        board(s, 2.05, 2.62, z, .3); cabin.mug(s, -5.35, .22, z, PINK); [sheet(s, x, y, zz, k.uniform(-.6, .6)) for x, y, zz in ((-2.62, .28, z), (3.45, 2.52, z), (-4.45, .33, z))]; cabin.boots(s, -8.1, -.0-1.9, PINK, .4); lob(s, (-2.75, -.20, z+.045), (.045, .045, .043), PAINT, (.60, .06, .04), 12, 7); cyl(s, (-2.75, -.20, z+.085), (-2.745, -.20, z+.11), .004, None, 5, PAINT, CORK); easel(s, -.98, 1.62, .35, .62, .52, 1.10, [('TODAY', .085, 0, .15, INDIGO), ('Feed Gerald', .058, 0, .03, AQUA), ('Rock: egg?', .058, 0, -.07, AQUA), ('Win ONE game', .058, 0, -.17, PINK)])
    elif kind == 'B':
        # the foam got out of the sink
        c0 = V((-.35, 2.50, z)); n = 0
        def puff(p, r): q = 1-.06*k.random(); lob(s, p, (r, r, r*.80), PAINT, (.88*q, .90*q, .94*q) if k.random() < .86 else k.choice(((.88, .78, .90), (.76, .90, .94), (.92, .88, .76))), 9, 5)
        for i in range(30): a = k.uniform(0, 6.28); q = k.random()**.6; puff(c0+V((q*.60*math.cos(a), q*.18*math.sin(a)+.06, .05+.30*(1-q))), k.uniform(.14, .22))
        for i in range(24): puff(V((-.35+k.uniform(-.50, .50), 2.33-k.uniform(0, .10), k.uniform(.10, .95))), k.uniform(.13, .20))
        for i in range(120): t = ((i+.5)/120)**.62; a = i*2.39996; p = V((-.35+1.95*t*math.cos(a), 1.62+(.72 if math.sin(a) > 0 else 1.75)*t*math.sin(a), .0)); r = (.30-.15*t)*k.uniform(.85, 1.2); puff(p+UP*r*(.55-.45*t), r)
        for i in range(16): p = V((-.35+k.uniform(-1.5, 1.6), k.uniform(.5, 2.1), k.uniform(.9, 2.6))); r = k.uniform(.02, .06); lob(s, p, (r, r, r), GLASS, OFF, 10, 6); lob(s, p+V((-r*.5, -r*.6, r*.5)), (r*.14, r*.14, r*.14), WHITE, OFF, 5, 3)
        duck(s, .05, .95, .30, .5, 1.3); duck(s, -.85, 1.35, .32, -.6, .9); duck(s, -.35, 2.42, z+.40, .2, 1.0); [cone(s, x, y) for x, y in ((-2.05, .75), (1.55, .30))]
        x, y = .62, -.55; [obox(s, V((x, y+e*.12, .30)), EAST, V((0, -e*.34, 1)).normalized(), V((0, e, .34)).normalized(), .15, .31, .010, PAINT, LEMON) for e in (-1, 1)]; [text(s, t, .062, V((x, y-.132+.34*0, .30))+V((0, .34*q-.012, q)), EAST, V((0, .34, 1)).normalized(), PAINT, BLK, 1) for t, q in (('VERY', .13), ('WET', .04), ('FLOOR', -.05))]
        pods.bucket(s, -1.15, -.30, PINK); cyl(s, (-1.10, -.26, .05), (-1.55, -.05, 1.40), .014, None, 8, PAINT, CORK); cabin.boots(s, 1.75, -.85, LEMON, .5); cat(s, -3.95, .02, 1.922); torus(s, (.35, 1.70, .36), EAST, NORTH, .30, .085, PINK, 24, 8); board(s, 2.05, 2.62, z, .3); easel(s, 1.55, 1.75, -.55, .66, .50, 1.05, [('IT WAS LIKE', .070, 0, .13, INDIGO), ('THIS WHEN', .070, 0, .02, INDIGO), ('I GOT HERE', .070, 0, -.09, INDIGO), ('- Otto', .055, .12, -.19, PINK)])
    else:
        # gravity switch, left on; things near the ceiling
        x, y = -.55, 1.35; cyl(s, (x, y, 0), (x, y, .10), .34, .30, 28, PAINT, RUB); cyl(s, (x, y, .10), (x, y, .62), .24, .20, 28, PAINT, WHITE_L); [torus(s, (x, y, .22+.14*i), EAST, NORTH, .245-.012*i, .020, LILAC, 28, 6) for i in range(3)]; cyl(s, (x, y, .62), (x, y, .66), .26, None, 28, PAINT, INDIGO); lob(s, (x, y, .66), (.18, .18, .16), GROW, OFF, 20, 8); [tube(s, [(x+.24*math.cos(t), y+.24*math.sin(t), .64), (x+.30*math.cos(t), y+.30*math.sin(t), .80), (x+.16*math.cos(t), y+.16*math.sin(t), .96)], .012, STEEL, 7) for t in (.6, 2.17, 3.74, 5.31)]; label(s, (x, y-.250, .52), F_S, .30, 'UP', PAPER, PINK, .10); limb(s, [(x+.22, y-.12, .40), (x+.34, y-.20, .46), (x+.34, y-.20, .62)], .018, PINK, PINK)
        for i, (r, zz) in enumerate(((.50, 1.25), (.72, 1.60), (.96, 1.98))): ring(s, (x, y, zz), EAST, NORTH, r, .006, OFF, 40, GROW) if i < 1 else ring(s, (x, y, zz), EAST, NORTH, r, .005, OFF, 44, STRIP)
        fl = lambda X, Y, Z, a, tx, ty: s.mat(M.Translation((X, Y, Z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(tx, 4, 'X') @ M.Rotation(ty, 4, 'Y')); old = lambda f, X, Y, Z, a, tx, ty, *q: _float(s, f, M.Translation((X, Y, Z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(tx, 4, 'X') @ M.Rotation(ty, 4, 'Y'), *q)
        old(cat, -1.35, .55, 2.28, .5, .35, -.30, 0, 0, 0); old(stool, .65, 1.15, 2.62, .3, 2.5, .3, 0, 0, LEMON, .66); old(stool, -2.0, 1.75, 2.55, 0, 1.9, -.4, 0, 0, LILAC, .66); old(cabin.mug, .10, .35, 2.05, .4, .9, .5, 0, 0, 0, PINK); [lob(s, (.02-.09*i, .28-.05*i, 2.16+.07*i), (.035-.006*i,)*3, PAINT, (.10, .045, .015), 10, 6) for i in range(4)]
        old(book, -.55, .10, 2.35, .6, .9, .2, 0, 0, 0, 0, SKY_); old(book, .95, .15, 2.45, 2.0, -.5, .5, 0, 0, 0, 0, PINK); old(book, -2.55, .95, 2.35, 1.0, .4, -.8, 0, 0, 0, 0, LIME); [old(sheet, *q, tx+e, ty*(1 if e == 0 else -1), 0, 0, 0, 0) for q, tx, ty in [((k.uniform(-3., 2.2), k.uniform(-.9, 1.9), k.uniform(1.95, 2.75), k.uniform(0, 6)), k.uniform(-1, 1), k.uniform(-1, 1)) for _ in range(16)] for e in (0, math.pi)]
        old(rover, 1.75, -.55, 2.25, 2.4, .7, .4, 0, 0, 0); old(duck, -.95, -.45, 2.10, .4, .5, .4, 0, 0, 0, 0, 1.2); old(cabin.boots, -1.75, -.75, 2.05, .8, -.5, .4, 0, 0, LEMON, .3); old(board, .45, -.75, 2.35, .3, 1.1, .2, 0, 0, 0, 0); old(cone, -3.3, 1.45, 2.45, 0, 2.7, .2, 0, 0)
        fl(-.05, 1.85, 2.45, .3, .6, .4); flask(s, 0, 0, 0, .09, LIME, .0); s.mat(M()); [lob(s, (.12+.10*i, 1.70-.06*i, 2.52+.06*math.sin(i*2)), (r, r*.9, r*1.1), PAINT, LIME, 12, 7) for i, r in enumerate((.055, .035, .045, .02))]; [cyl(s, p, p+V((k.uniform(-.1, .1), k.uniform(-.1, .1), k.uniform(-.06, .06))), .005, None, 6, PAINT, k.choice((LEMON, PINK, AQUA))) for p in [V((k.uniform(-2.4, 1.4), k.uniform(-.6, 1.7), k.uniform(1.95, 2.7))) for _ in range(9)]]
        for i in range(4): old(can, -.2+.35*i, .75+.2*(i % 2), 2.70-.1*(i % 3), 0, .5*i, .4, 0, 0, 0, .08, .03, LIQ[i], 12, True)
        easel(s, 1.55, 1.75, -.55, .66, .50, 1.05, [('TURN IT OFF', .078, 0, .12, INDIGO), ('SLOWLY', .125, 0, -.02, PINK), ('(ask the cat)', .055, 0, -.16, AQUA)])
def _float(s, f, m, *q):
    """call a small model with everything it draws carried by m, though it sets its own placing"""
    real = s.mat; s.mat = lambda w=None: real(m @ (w if w is not None else M())); s.mat(M())
    try: f(s, *q)
    finally: s.mat = real; s.mat(M())
LAMPS = [((-7.3, -.6, 2.75), .85, 7, 'n'), ((-4.0, -.9, 2.75), .85, 7, 'w'), ((-.6, -.3, 2.75), .85, 7, 'w'), ((2.8, -.5, 2.75), .85, 7, 'w'), ((7.0, -1.0, 2.75), .50, 5, 'v'), ((7.48, .52, 2.05), .34, 3.5, 'a')]
VIEWS = {'door': ((-.1, -2.4, 1.7), (-6.0, .9, 1.05), 13, 0), 'right': ((-1.1, -.9, 1.7), (6.3, .5, 1.2), 14, 0), 'gerald': ((6.6, -2.2, 1.65), (7.95, .75, 1.35), 14, 0), 'still': ((-3.4, -1.75, 1.6), (-4.7, .1, 1.2), 17, 0), 'end': ((-6.3, .95, 1.7), (-9.4, -.8, 1.25), 13, 0), 'wall': ((-3.9, -.75, 1.65), (-4.3, -3.0, 1.45), 13, 0), 'desk': ((2.4, -.5, 1.7), (4.4, -3.0, 1.25), 13, 0), 'bench': ((-.6, .3, 1.7), (3.6, 2.8, 1.05), 14, 0), 'left': ((-3.0, 1.35, 1.7), (-7.9, 2.8, 1.15), 13, 0), 'foam': ((-1.9, -1.9, 1.7), (.1, 1.9, .75), 14, 1), 'up': ((1.9, -1.9, 1.6), (-.9, 1.2, 1.75), 13, 2), 'back': ((9.1, -.2, 1.7), (6.9, -2.9, 1.2), 13, 0)}
