"""Officer's cabin for one: bedroom, sitting room, dressing room and a bathroom with a copper bath under the window.
Room space as in mess.py, x from -7.05 to 7.05. Settings: A evening off, B model railway, C the bath ran over.
Real cabins have six of the seven windows; rooms.json lists the one that is shut."""
import cabin, pods
from mess import *
from lounge import extrude, book, pillow, sofa, lamp, tub, bowl, throw, cloth, glass
from gym import tube
from mach import label
from stores import lob, torus, duck, bear
from office import swivel, sheet, shellchair, D2
from medbay import bottle
from pilot import sign, star
HX = 7.05; WINX = [1.6*i for i in range(-3, 4)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
MOSS = (.075, .20, .14); CORAL = (.68, .17, .10); BRASS = (.56, .37, .11); WAL = (.20, .095, .045); IVO = (.82, .77, .66); NAVY = (.025, .045, .12); COP = (.62, .25, .11); ROSE = (.74, .42, .36); CHAR = (.055, .055, .062); PAPER = (.86, .84, .76); MUST = (.72, .44, .06); TILE = (.80, .80, .76); SKYB = (.36, .55, .62); OAKS = ((.36, .19, .085), (.42, .23, .10), (.31, .155, .07), (.39, .205, .09)); FOAM = (.90, .92, .93)
COLOUR = {'w': [1, .84, .62], 'n': [1, .96, .90], 'p': [1, .62, .48]}
PL, PR, PB = -2.44, 4.0, -.38                     # partitions: bedroom, wet side, bathroom (start of each wall, .08 thick)
ARCH = (-1.45, -.15); DRESS = (-2.05, -1.10); BATHD = (5.02, 5.92)      # openings
BED = (-5.95, .72); BATH = (5.10, 2.24); DIN = (-1.28, 1.98); LOW = (1.05, 1.02); FANAT = (1.05, .55, 3.02); CLK = -1.72; ROCK = (-3.35, 1.95)

# ================================================================== ROOM
_obox = obox
def obox(s, o, *a, **k): _obox(s, V(o), *a, **k)
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, MOSS, WAL, (PAINT, OAKS[2]), SKIN); windows(s, col, HX, WINX, MOSS, BRASS, SKIN)
    ceiling(s, HX, 0, [-5.0, 1.8, 5.4], range(-1, 2), [-4.75, 5.35], (IVO, IVO, WAL), (PAINT, (.52, .49, .42)), ((-1.88, .06, BRASS), (-1.74, .04, COP), (1.86, .06, BRASS)), SKIN)
    parquet(s); walls(s, col); trim(s); bedroom(s, col); shelves(s, col); clockcase(s, col); sitting(s, col); drinks(s, col); desk(s, col); dressing(s, col); bathroom(s, col)
def parquet(s):
    k = random.Random(2)
    for i in range(24):
        for j in range(10):
            x, y = -HX+.05+i*.588, -HY+.06+j*.588
            if x > PR+.02 and y+.3 > PB: continue
            for q in range(5):
                c = shade(k.choice(OAKS), k.uniform(.9, 1.1)); a, b = q*.1176+.002, (q+1)*.1176-.002; X, Y = min(x+.586, HX-.05), min(y+.586, Y1)
                if (i+j) % 2: quad(s, x, y+a, X, min(y+b, Y1), .004, PAINT, c)
                else: quad(s, x+a, y, min(x+b, HX-.05), Y, .004, PAINT, c)
def walls(s, col):
    t = .08; z = 3.31; wall(s, col, 'x', PL, t, WALL_Y, Y1, 0, z, [(*ARCH, 0, 2.35)], SKIN, MOSS); wall(s, col, 'x', PR, t, WALL_Y, Y1, 0, z, [(*DRESS, 0, 2.15)], SKIN, MOSS); wall(s, col, 'y', PB, t, PR+t, HX-.05, 0, z, [(*BATHD, 0, 2.15)], SKIN, MOSS)
    # brass and walnut round the openings, stepped at the top like an old cinema
    for x, (a, b), h, w in ((PL, ARCH, 2.35, 3), (PR, DRESS, 2.15, 1)):
        for e, q in ((a, -1), (b, 1)): box(s, (x+t/2, e+q*.030, h/2), (t+.06, .07, h), PAINT, WAL)
        box(s, (x+t/2, (a+b)/2, h+.045), (t+.064, b-a+.134, .10), PAINT, WAL)
        for i in range(w):
            box(s, (x+t/2, (a+b)/2, h+.125+.05*i), (t+.05-.012*i, b-a-.10-.26*i, .05), PAINT, (BRASS, WAL)[i % 2])
        for e, q in ((a, 1), (b, -1)):
            for i in range(2): box(s, (x+t/2, e+q*(.05+.06*(1-i)), h-.05-.09*i), (t+.05-.01*i, .22-.10*i, .10), PAINT, (WAL, BRASS)[i])
    a, b = BATHD; [box(s, (e+q*.030, PB+t/2, 1.075), (.07, t+.06, 2.15), PAINT, WAL) for e, q in ((a, -1), (b, 1))]; box(s, ((a+b)/2, PB+t/2, 2.195), (b-a+.134, t+.064, .10), PAINT, WAL)
    label(s, ((a+b)/2, PB-.034, 2.20), F_S, .34, 'BATH', BRASS, NAVY, .06); label(s, (PR-.034, sum(DRESS)/2, 2.20), F_W, .50, 'CLOTHES', BRASS, NAVY, .055)
def dado(s, P, f, L):
    """walnut panels up to waist height along a wall; P is the middle at floor level, f its reading direction"""
    f = V(f); n = f.cross(UP); P = V(P); m = max(1, round(L/.72)); w = L/m; obox(s, P+UP*.50, f, UP, n, L/2, .50, .018, PAINT, WAL); obox(s, P+UP*1.02+n*.0, f, UP, n, L/2, .022, .036, PAINT, BRASS); obox(s, P+UP*.06, f, UP, n, L/2, .06, .030, PAINT, shade(WAL, .6))
    for i in range(m): o = P+f*(-L/2+(i+.5)*w)+n*.018; obox(s, o+UP*.55, f, UP, n, w/2-.07, .33, .010, PAINT, shade(WAL, 1.5), .012)
def trim(s):
    for a, b in ((-HX+.05, PL), (PL+.08, -.72), (.72, PR), (PR+.08, HX-.05)): dado(s, ((a+b)/2, WALL_Y, 0), F_N, b-a)
    for a, b in ((-HX+.05, PL), (PL+.08, PR)): dado(s, ((a+b)/2, Y1, 0), F_S, b-a)
    dado(s, (-HX+.05, 0, 0), F_E, 5.84); X = PL+.08
    for a, b in ((WALL_Y, ARCH[0]-.07), (ARCH[1]+.07, Y1)): dado(s, (PL, (a+b)/2, 0), F_W, b-a)
    for a, b in ((WALL_Y, DRESS[0]-.07), (DRESS[1]+.07, Y1)): dado(s, (PR, (a+b)/2, 0), F_W, b-a)

# ------------------------------------------------------------------ bedroom
def bedroom(s, col):
    x, y = BED; W_ = 1.72; x0 = -HX+.07; x1 = -4.86; cbox(col, (x0, y-W_/2-.05, 0), (x1, y+W_/2+.05, .62))
    box(s, ((x0+x1)/2, y, .17), (x1-x0, W_+.06, .22), PAINT, WAL, .03); [cyl(s, (a, y+e*.72, 0), (a, y+e*.72, .07), .035, .05, 12, PAINT, BRASS) for a in (x0+.2, x1-.15) for e in (-1, 1)]; box(s, ((x0+x1)/2, y, .275), (x1-x0+.02, W_+.08, .02), PAINT, BRASS); box(s, ((x0+x1)/2+.02, y, .41), (x1-x0-.10, W_, .26), CLOTH, IVO, .07)
    # shell-shaped headboard
    o = V((x0+.03, y, .62))
    for i in range(9): t = (i-4)*.315; old = s.M; s.mat(old @ M.Translation(o) @ M.Rotation(-t, 4, 'X')); lob(s, (.035+.004*(i % 2), 0, .56), (.075, .185, .56), CLOTH, CORAL if i % 2 else shade(CORAL, 1.18), 12, 9); s.mat(old)
    cyl(s, (x0, y, .60), (x0+.13, y, .60), .20, None, 24, PAINT, BRASS); star(s, (x0+.1315, y, .60), NORTH, .13, WAL, 8)
    # quilt and pillows
    f = lambda u, v: V((lerp(-6.35, x1+.03, u), y+(v-.5)*(W_+.12), .60+.022*math.sin(9*u+2*v)*math.sin(7*v)-.32*max(0, abs(2*v-1)-.90)/.10*.9-.05*(abs(2*v-1)**8))); surf(s, f, 18, 28, CLOTH, NAVY); box(s, (-6.32, y, .585), (.26, W_+.02, .06), CLOTH, IVO, .028)
    for e in (-1, 1): blob(s, (-6.62, y+e*.42, .63), (.20, .34, .11), CLOTH, IVO, .7, 18)
    pillow(s, -6.42, y, .60, math.pi/2, MUST, .17, -.5)
    for e in (-1, 1):                                             # bedside tables with lamps
        q = y+e*1.22; cbox(col, (x0, q-.22, 0), (x0+.46, q+.22, .55)); cyl(s, (x0+.24, q, 0), (x0+.24, q, .52), .21, None, 26, PAINT, WAL); cyl(s, (x0+.24, q, .52), (x0+.24, q, .55), .235, None, 26, PAINT, BRASS); cyl(s, (x0+.24, q, .30), (x0+.24, q, .315), .214, None, 26, PAINT, BRASS); lamp(s, x0+.20, q, .55, .42, ROSE, BRASS, .15)
    display(s, 'sleep', (-HX+.05, y-1.35, 1.62), F_E, UP, .40, .40, 5, .02)
    # rug, wardrobe chest, mirror, painting, kit trunk
    cyl(s, (-4.10, .30, .004), (-4.10, .30, .016), .82, None, 40, CLOTH, CORAL); cyl(s, (-4.10, .30, .016), (-4.10, .30, .0175), .66, None, 40, CLOTH, IVO); cyl(s, (-4.10, .30, .0175), (-4.10, .30, .019), .50, None, 40, CLOTH, NAVY)
    a, b = -6.70, -4.90; Y = WALL_Y; solid(s, col, (a, Y, .08), (b, Y+.52, .92), PAINT, WAL, .02); box(s, ((a+b)/2, Y+.27, .935), (b-a+.05, .57, .035), PAINT, BRASS, .008)
    for i in range(3):
        for j in range(3): X = a+(i+.5)*.6; box(s, (X, Y+.528, .22+.27*j), (.56, .02, .245), PAINT, shade(WAL, 1.5 if (i+j) % 2 else 1.8), .008); disc(s, (X, Y+.5385, .22+.27*j), WEST, UP, .045, PAINT, BRASS, 16); 
    label(s, (a+.30, Y+.5388, .10+.76-.02), F_N, .26, 'LEFT SOCKS', IVO, NAVY, .032); label(s, (a+1.50, Y+.5388, .84), F_N, .28, 'RIGHT SOCKS', IVO, NAVY, .032)
    for r, c, d in ((.43, BRASS, .02), (.38, (.46, .55, .58), .024)): cyl(s, ((a+b)/2, Y, 1.62), ((a+b)/2, Y+d, 1.62), r, None, 44, PAINT, c)
    [cyl(s, ((a+b)/2+.50*math.cos(t), Y, 1.62+.50*math.sin(t)), ((a+b)/2+.50*math.cos(t), Y+.02, 1.62+.50*math.sin(t)), .030, None, 10, PAINT, BRASS) for t in [i*math.pi/8 for i in range(16)]]
    bottle(s, a+.22, Y+.22, .953, .20, .035, SKYB, BRASS); bottle(s, a+.34, Y+.16, .953, .14, .045, ROSE, BRASS); box(s, (b-.32, Y+.24, .985), (.34, .22, .065), PAINT, MOSS, .01); [disc(s, (b-.42+.10*i, Y+.24, 1.019), EAST, NORTH, .036, PAINT, BRASS, 14) for i in range(3)]; text(s, 'MEDALS', .032, (b-.32, Y+.155, 1.019), EAST, NORTH, PAINT, IVO, 1)
    ship_picture(s, (-3.65, WALL_Y, 1.85)); a, b = -4.45, -3.0; solid(s, col, (a, Y, .0), (b, Y+.50, .50), PAINT, (.13, .17, .10), .02); [box(s, ((a+b)/2+q*.45, Y+.25, .25), (.07, .52, .515), PAINT, BRASS, .004) for q in (-1, 1)]; box(s, ((a+b)/2, Y+.51, .38), (.14, .03, .10), PAINT, BRASS, .006); text(s, 'NOT WANTED ON VOYAGE', .062, ((a+b)/2, Y+.5015, .17), F_N, UP, PAINT, IVO, 1)
def ship_picture(s, o):
    o = V(o); box(s, o+NORTH*.02, (1.10, .04, .74), PAINT, BRASS, .008); box(s, o+NORTH*.042, (1.0, .006, .64), PAINT, NAVY); k = random.Random(8); [disc(s, o+EAST*k.uniform(-.47, .47)+UP*k.uniform(-.28, .28)+NORTH*.0455, WEST, UP, .005, PAINT, IVO, 5) for _ in range(34)]
    disc(s, o+NORTH*.046+EAST*-.26+UP*-.10, WEST, UP, .17, PAINT, CORAL, 28); disc(s, o+NORTH*.0465+EAST*-.22+UP*-.07, WEST, UP, .12, PAINT, MUST, 24); P = lambda a, b: o+NORTH*.047+EAST*a+UP*b
    s.face([P(-.36, .05), P(.10, .17), P(.40, .13), P(.42, .06), P(.12, .02)][::1 if (P(.10, .17)-P(-.36, .05)).cross(P(.4, .13)-P(-.36, .05)).y > 0 else -1], PAINT, PAPER); disc(s, P(.42, .095)+NORTH*.0004, WEST, UP, .05, PAINT, SKYB, 14)
    label(s, o+UP*-.43+NORTH*.004, F_N, .60, 'HOME, FROM THE GOOD SIDE', BRASS, NAVY, .036)

# ------------------------------------------------------------------ sitting room
def shelves(s, col):
    """books both sides of the arch, facing the sitting room"""
    X = PL+.08; k = random.Random(12)
    for a, b, screen in ((-2.92, -1.60, 0), (0, 2.88, 1)):
        n = 1 if b-a < 2 else 2; w = (b-a)/n; cbox(col, (X, a, 0), (X+.34, b, 2.7)); box(s, (X+.012, (a+b)/2, 1.36), (.024, b-a, 2.66), PAINT, shade(WAL, .7)); [box(s, (X+.17, a+i*w+(.02 if i == 0 else -.02 if i == n else 0), 1.36), (.34, .04, 2.70), PAINT, WAL) for i in range(n+1)]; box(s, (X+.19, (a+b)/2, 2.73), (.42, b-a+.04, .08), PAINT, WAL, .01); box(s, (X+.402, (a+b)/2, 2.73), (.006, b-a+.02, .03), PAINT, BRASS)
        for i in range(n):
            y0 = a+i*w+.045; W_ = w-.09; box(s, (X+.18, y0+W_/2, .29), (.34, W_, .46), PAINT, WAL); [(box(s, (X+.356, y0+W_*(.25+.5*q), .30), (.016, W_/2-.03, .40), PAINT, shade(WAL, 1.6), .006), cyl(s, (X+.36, y0+W_*(.46+.08*q), .32), (X+.385, y0+W_*(.46+.08*q), .32), .016, None, 9, PAINT, BRASS)) for q in (0, 1)]
            for j in range(6):
                z = .54+.36*j; box(s, (X+.17, y0+W_/2, z), (.32, W_, .03), PAINT, WAL); z += .015
                if j == 5: continue
                box(s, (X+.30, y0+W_/2, z+.318), (.02, W_-.05, .012), BAY); y = y0+.03; end = y0+W_-.03; gap = k.uniform(.2, .75)*W_+y0 if (i+j) % 2 else 9
                while y < end-.06:
                    if abs(y-gap) < .05: thing(s, X+.17, y+.13, z, k.randrange(6), k); y += .27; continue
                    t, h, d = k.uniform(.025, .06), k.uniform(.19, .29), k.uniform(.18, .24); c = k.choice((CORAL, NAVY, MOSS, MUST, IVO, (.36, .08, .07), SKYB, WAL, ROSE)); box(s, (X+.05+d/2, y+t/2, z+h/2), (d, t-.003, h), PAINT, c); k.random() < .35 and box(s, (X+.0505+d, y+t/2, z+h*.75), (.002, t-.004, .02), PAINT, BRASS); y += t
def thing(s, x, y, z, i, k):
    if i == 0: cyl(s, (x, y, z), (x, y, z+.02), .06, None, 14, PAINT, WAL); cyl(s, (x, y, z), (x, y, z+.06), .008, None, 6, PAINT, BRASS); lob(s, (x, y, z+.14), (.085,)*3, PAINT, SKYB, 16, 9); torus(s, (x, y, z+.14), NORTH, V((.3, 0, 1)).normalized(), .100, .006, BRASS, 22, 4)
    elif i == 1: bottle(s, x, y, z, .24, .05, CORAL, BRASS)
    elif i == 2: duck(s, x, y, z, 1.9, .9)
    elif i == 3: cabin.plant(s, x, y, z, .16, k)
    elif i == 4: box(s, (x, y, z+.10), (.03, .16, .20), PAINT, BRASS); box(s, (x+.016, y, z+.10), (.004, .13, .17), PAINT, IVO); disc(s, (x+.0185, y, z+.12), NORTH, UP, .032, PAINT, (.45, .26, .16), 12); disc(s, (x+.0185, y, z+.045), NORTH, UP, .055, PAINT, NAVY, 12, 0, math.pi)
    else: lob(s, (x, y, z+.055), (.06, .07, .055), PAINT, (.4, .38, .36), 8, 5); text(s, 'ROCK', .03, (x+.075, y, z+.018), NORTH, UP, PAINT, IVO, 1)
def clockcase(s, col):
    """grandfather clock; pendulum and second hand are moving parts"""
    x, Y = CLK, WALL_Y; cbox(col, (x-.30, Y, 0), (x+.30, Y+.34, 2.6)); box(s, (x, Y+.17, .24), (.56, .34, .48), PAINT, WAL, .02); box(s, (x, Y+.02, 1.08), (.40, .04, 1.24), PAINT, shade(WAL, .5)); [box(s, (x+e*.20, Y+.15, 1.08), (.05, .30, 1.24), PAINT, WAL) for e in (-1, 1)]; box(s, (x, Y+.17, 2.03), (.56, .34, .68), PAINT, WAL, .02); [box(s, (x, Y+.17, 2.40+.06*i), (.60-.14*i, .36-.04*i, .06), PAINT, (BRASS, WAL)[i % 2]) for i in range(3)]
    o = V((x, Y+.34, 2.04)); cyl(s, o, o+NORTH*.012, .25, None, 36, PAINT, BRASS); cyl(s, o+NORTH*.012, o+NORTH*.018, .22, None, 36, PAINT, IVO); [obox(s, o+NORTH*.018+(WEST*math.sin(t)+UP*math.cos(t))*.185, WEST*math.sin(t)+UP*math.cos(t), WEST*math.cos(t)-UP*math.sin(t), NORTH, .022, .006, .002, PAINT, NAVY) for t in [i*math.pi/6 for i in range(12)]]
    for t, L, w in ((.33*math.pi*2*.86, .11, .009), (.86*2*math.pi, .16, .006)): d = WEST*math.sin(t)+UP*math.cos(t); obox(s, o+NORTH*.021+d*L/2, d, d.cross(NORTH), NORTH if d.cross(d.cross(NORTH)).y > 0 else NORTH, L/2, w, .003, PAINT, NAVY)
    text(s, 'SLOW', .040, o+NORTH*.0185+UP*-.09, F_N, UP, PAINT, CORAL, 1)
def sitting(s, col):
    # round rug, sofa towards the windows, low table, armchair
    x, y = LOW; [cyl(s, (x, y-.05, .004+.004*i), (x, y-.05, .008+.004*i), r, None, 56, CLOTH, c) for i, (r, c) in enumerate(((1.58, NAVY), (1.50, ROSE), (1.12, IVO), (1.05, CORAL), (.55, MUST)))]
    sofa(s, col, x, -.38, 0, 3, CORAL, .72); pillow(s, x-.86, -.40, .44, math.pi, MUST, .19, -.35); pillow(s, x+.86, -.40, .44, math.pi+.1, SKYB, .19, -.35)
    cbox(col, (x-.36, y-.36, 0), (x+.36, y+.36, .42)); cyl(s, (x, y, .024), (x, y, .05), .30, .27, 28, PAINT, BRASS); cyl(s, (x, y, .05), (x, y, .38), .10, .07, 18, PAINT, WAL); cyl(s, (x, y, .38), (x, y, .42), .46, None, 44, PAINT, WAL); torus(s, (x, y, .40), EAST, NORTH, .46, .016, BRASS, 44, 6)
    tub(s, col, 2.42, 1.98, math.pi-.55, MOSS); lamp(s, -.44, -.52, 0, 1.55, ROSE, BRASS, .22); cbox(col, (-.52, -.60, 0), (-.36, -.44, 1.5))
    # goldfish bowl on the low table; the fish is a moving part
    q = (x+.18, y+.12); cyl(s, (*q, .42), (*q, .435), .09, None, 20, PAINT, BRASS); prof = [(.075, .435), (.135, .50), (.150, .56), (.135, .63), (.10, .68)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): cyl(s, (*q, z0), (*q, z1), r0, r1, 24, GLASS, OFF, False)
    torus(s, (*q, .68), EAST, NORTH, .10, .006, SKYB, 24, 4); cyl(s, (*q, .437), (*q, .455), .085, .10, 18, PAINT, MUST); [lob(s, (q[0]+a, q[1]+b, .462), (.02, .016, .012), PAINT, c, 7, 4) for a, b, c in ((-.03, .02, CORAL), (.03, .03, SKYB), (.0, -.04, IVO))]
    # dining table for two
    x, y = DIN; cbox(col, (x-.34, y-.34, 0), (x+.34, y+.34, .75)); cyl(s, (x, y, 0), (x, y, .03), .30, .26, 26, PAINT, BRASS); cyl(s, (x, y, .03), (x, y, .72), .045, None, 14, PAINT, WAL); cyl(s, (x, y, .72), (x, y, .75), .46, None, 44, PAINT, IVO); torus(s, (x, y, .735), EAST, NORTH, .46, .015, BRASS, 44, 5); shellchair(s, col, x-.05, y-.68, 0, MOSS); shellchair(s, col, x+.70, y+.10, math.pi/2, CORAL)
    sign(s, (.80, Y1-.006, 2.06), F_S, .42, .56, [('BE THE', .058, .17, NAVY), ('OFFICER', .070, .07, CORAL), ('YOUR CAT', .058, -.04, NAVY), ('THINKS', .058, -.12, NAVY), ('YOU ARE', .058, -.20, NAVY)], IVO)
    display(s, 'letters', (-.80, Y1, 1.92), F_S, UP, .46, .46, 6, .02); display(s, 'comms', (2.40, Y1, 1.92), F_S, UP, .40, .40, 5, .02)
def drinks(s, col):
    """kettle, bottles, record player and records along the corridor wall"""
    a, b, Y = 1.05, 3.55, WALL_Y; d = .50; solid(s, col, (a, Y, .10), (b, Y+d, .86), PAINT, WAL, .02); box(s, ((a+b)/2, Y+d/2+.005, .88), (b-a+.05, d+.05, .04), PAINT, IVO, .01); [cyl(s, (x, Y+q, 0), (x, Y+q, .10), .022, .03, 10, PAINT, BRASS) for x in (a+.1, b-.1) for q in (.08, d-.08)]
    for i in range(4):
        x = a+.3125+i*.625
        if i == 0: box(s, (x, Y+d+.002, .48), (.57, .012, .66), PAINT, shade(WAL, .4)); [box(s, (x-.25+.026*j, Y+d+.012, .43), (.010, .014, .46), PAINT, (CORAL, IVO, NAVY, MUST, SKYB, ROSE)[(j*5+j//3) % 6]) for j in range(20)]
        else: box(s, (x, Y+d+.008, .48), (.59, .016, .68), PAINT, shade(WAL, 1.6), .008); [obox(s, (x, Y+d+.0165, .48), WEST*math.cos(t)+UP*math.sin(t), UP*math.cos(t)-WEST*math.sin(t), NORTH, .235, .006, .004, PAINT, BRASS) for t in (.79, -.79)]; cyl(s, (x, Y+d+.018, .48), (x, Y+d+.040, .48), .024, None, 12, PAINT, BRASS)
    # record player body (record spins), horn
    x = a+.42; z = .90; box(s, (x, Y+.24, z+.06), (.42, .38, .12), PAINT, shade(WAL, 1.5), .012); cyl(s, (x-.02, Y+.25, z+.12), (x-.02, Y+.25, z+.130), .155, None, 32, PAINT, MOSS); tube(s, [(x+.155, Y+.12, z+.12), (x+.155, Y+.12, z+.18), (x+.07, Y+.22, z+.16)], .008, BRASS, 7); tube(s, [(x+.14, Y+.09, z+.12), (x+.14, Y+.07, z+.36), (x+.08, Y+.09, z+.44)], .018, BRASS, 9)
    p, u = V((x+.08, Y+.09, z+.44)), V((-.35, .75, .55)).normalized(); prof = [(0, .018), (.10, .035), (.19, .075), (.25, .13), (.28, .185)]; [bell(s, p+u*h0, p+u*h1, r0, r1, 20, PAINT, BRASS, CORAL) for (h0, r0), (h1, r1) in zip(prof, prof[1:])]; torus(s, p+u*.28, u.orthogonal().normalized(), u.cross(u.orthogonal().normalized()), .185, .007, BRASS, 24, 4)
    # kettle, cups, bottles, biscuits
    x = a+1.05; cyl(s, (x, Y+.22, z), (x, Y+.22, z+.17), .095, .075, 20, PAINT, CORAL); lob(s, (x, Y+.22, z+.17), (.075, .075, .035), PAINT, CORAL, 16, 6); lob(s, (x, Y+.22, z+.212), (.014,)*3, PAINT, BRASS, 8, 5); tube(s, [(x+.085, Y+.22, z+.06), (x+.15, Y+.22, z+.15)], .015, CORAL, 8); tube(s, [(x-.07, Y+.22, z+.17), (x-.10, Y+.22, z+.26), (x+.0, Y+.22, z+.30), (x+.07, Y+.22, z+.19)], .010, BRASS, 7)
    [cabin.mug(s, x+.26+.13*i, Y+.17+.10*(i % 2), z, c) for i, c in enumerate((IVO, MOSS, NAVY))]; [bottle(s, x+.78+.12*i, Y+.14, z, h, .042, c, BRASS) for i, (h, c) in enumerate(((.32, (.10, .24, .10)), (.27, (.45, .16, .03)), (.34, (.32, .05, .08)), (.24, SKYB)))]; [glass(s, x+.80+.10*i, Y+.34, z) for i in range(3)]
    cyl(s, (b-.17, Y+.27, z), (b-.17, Y+.27, z+.16), .085, None, 20, PAINT, NAVY); cyl(s, (b-.17, Y+.27, z+.16), (b-.17, Y+.27, z+.18), .088, None, 20, PAINT, BRASS); text(s, 'BISCUITS', .032, (b-.17, Y+.357, z+.08), F_N, UP, PAINT, IVO, 1)
    # portraits of people who had the cabin before
    for i, (q, c, h, t) in enumerate(((1.55, (.58, .36, .24), 0, 'WAS LATE'), (2.35, (.34, .19, .11), 1, 'WAS EARLY'), (3.15, (.72, .52, .40), 2, 'WAS LOST'))):
        o = V((q, Y+.0, 1.85)); box(s, o+NORTH*.02, (.56, .04, .70), PAINT, BRASS, .008); box(s, o+NORTH*.042, (.47, .006, .61), PAINT, (MOSS, NAVY, (.30, .10, .08))[i]); disc(s, o+NORTH*.046+UP*-.30, WEST, UP, .20, PAINT, CHAR if i != 1 else IVO, 24, 0, math.pi); disc(s, o+NORTH*.0465+UP*-.01, WEST, UP, .105, PAINT, c, 22)
        [disc(s, o+NORTH*.0475+EAST*e*.038+UP*.01, WEST, UP, .010, PAINT, CHAR, 8) for e in (-1, 1)]; box(s, o+NORTH*.0475+UP*-.05, (.05, .002, .008), PAINT, shade(c, .4)); [star(s, o+NORTH*.047+EAST*(.10-.05*j)+UP*-.20, WEST, .018, MUST) for j in range(3)]
        if h == 0: disc(s, o+NORTH*.047+UP*.035, WEST, UP, .108, PAINT, (.10, .06, .04), 20, .35, math.pi-.35); box(s, o+NORTH*.048+UP*-.035, (.09, .002, .018), PAINT, (.10, .06, .04))
        elif h == 1: box(s, o+NORTH*.048+UP*.085, (.24, .004, .03), PAINT, CHAR); box(s, o+NORTH*.048+UP*.13, (.18, .003, .07), PAINT, IVO); star(s, o+NORTH*.0505+UP*.13, WEST, .025, MUST)
        else: disc(s, o+NORTH*.0472+UP*-.055, WEST, UP, .09, PAINT, (.55, .28, .08), 20, math.pi+.2, 2*math.pi-.2); disc(s, o+NORTH*.0474+UP*.05, WEST, UP, .108, PAINT, (.55, .28, .08), 20, .5, math.pi-.5)
        label(s, o+UP*-.40+NORTH*.004, F_N, .36, t, BRASS, NAVY, .036)
    for q in (1.95, 2.75): box(s, (q, Y+.03, 2.20), (.05, .06, .05), PAINT, BRASS); cyl(s, (q, Y+.09, 2.13), (q, Y+.09, 2.30), .05, .035, 14, BAY, OFF); bell(s, (q, Y+.09, 2.33), (q, Y+.09, 2.11), .045, .085, 16, CLOTH, ROSE, (.85, .62, .36))
def desk(s, col):
    x0, x1 = PR-.66, PR; a, b = .30, 2.30; t = .75; cbox(col, (x0, a, 0), (x1, b, t)); box(s, ((x0+x1)/2, (a+b)/2, t-.02), (x1-x0, b-a, .045), PAINT, WAL, .012); box(s, ((x0+x1)/2-.02, (a+b)/2, t+.004), (.44, 1.1, .004), PAINT, MOSS)
    for y in (a+.26, b-.26):
        box(s, ((x0+x1)/2+.02, y, .37), (x1-x0-.06, .46, .66), PAINT, WAL, .012); [(box(s, (x0+.042, y, .15+.21*i), (.018, .42, .19), PAINT, shade(WAL, 1.7), .008), cyl(s, (x0+.034, y, .15+.21*i), (x0+.012, y, .15+.21*i), .016, None, 9, PAINT, BRASS)) for i in range(3)]
    swivel(s, col, x0-.32, 1.30, -math.pi/2+.35, MOSS); X = PR-.004; box(s, (X-.012, 1.30, 1.55), (.024, 1.70, .90), PAINT, WAL, .008); display(s, 'myday', (X-.026, 1.30, 1.55), F_W, UP, 1.52, .76, 10, .025)
    label(s, (X-.004, 1.30, 2.14), F_W, 1.20, 'PLEASE KNOCK, THEN GO AWAY', BRASS, NAVY, .052); keys(s, (X, .24, 1.45), F_W, UP, .18, .24, 3, 5, .5)
    lamp(s, PR-.20, 2.12, t, .46, MOSS, BRASS, .14); y = .52; box(s, (PR-.24, y, t+.035), (.18, .24, .06), PAINT, CORAL, .015); tube(s, [(PR-.24, y-.13, t+.095), (PR-.24, y+.13, t+.095)], .018, CORAL, 9); [lob(s, (PR-.24, y+e*.12, t+.085), (.030, .034, .030), PAINT, CORAL, 10, 6) for e in (-1, 1)]
    [box(s, (PR-.42, 1.86, t+.012+.022*i), (.24+.01*(i % 2), .32, .020), PAINT, (PAPER, MUST, PAPER, SKYB)[i]) for i in range(4)]; sheet(s, PR-.42, 1.30, t+.008, -math.pi/2-.1); sheet(s, PR-.40, 1.02, t+.008, -math.pi/2+.2); cyl(s, (PR-.16, 1.62, t), (PR-.16, 1.62, t+.10), .035, None, 12, PAINT, BRASS); [cyl(s, (PR-.16, 1.62, t+.04), (PR-.16+.04*math.cos(q), 1.62+.04*math.sin(q), t+.19), .005, None, 5, PAINT, c) for q, c in ((0, CORAL), (2, NAVY), (4, MUST))]

# ------------------------------------------------------------------ dressing room
def garment(s, y, x, z, c, c2, L=.92):
    cyl(s, (x, y, z+.06), (x, y, z-.02), .005, None, 5, PAINT, BRASS); f = lambda u, v, e: V((x+(u-.5)*(.40+.08*v), y+e*(.030+.016*math.sin(9*u+y*40)*v), z-.02-.10*abs(2*u-1)**1.5*(1-v)-L*v))
    surf(s, lambda u, v: f(1-u, v, -1), 10, 5, CLOTH, c); surf(s, lambda u, v: f(u, v, 1), 10, 5, CLOTH, c)
    for e in (-1, 1): tube(s, [(x+e*.17, y, z-.13), (x+e*.215, y, z-.62)], .042, shade(c, .85), 8, CLOTH); cyl(s, (x+e*.21, y, z-.56), (x+e*.216, y, z-.62), .046, None, 8, CLOTH, c2)
    s.face([f(.0, 0, -1), f(.0, 1, -1), f(.0, 1, 1), f(.0, 0, 1)][::-1], CLOTH, c); s.face([f(1., 0, -1), f(1., 1, -1), f(1., 1, 1), f(1., 0, 1)], CLOTH, c)
def shoe(s, x, y, z, a, c): turned(s, x, y, a, z); [(lob(s, (e*.055, -.05, .035), (.042, .085, .035), PAINT, c, 10, 5), box(s, (e*.055, .045, .035), (.070, .09, .07), PAINT, c, .02), box(s, (e*.055, -.02, .006), (.075, .20, .012), PAINT, BLK)) for e in (-1, 1)]; s.mat(M())
def dressing(s, col):
    X0, X1 = 6.38, HX-.05; a, b = WALL_Y, PB; cbox(col, (X0, a, 0), (X1, b, 2.6)); box(s, (X1-.012, (a+b)/2, 1.3), (.024, b-a, 2.56), PAINT, shade(WAL, .6)); m = (a+b)/2-.25
    [box(s, ((X0+X1)/2, y, 1.31), (X1-X0, .045, 2.62), PAINT, WAL) for y in (a+.023, m, b-.023)]; [box(s, ((X0+X1)/2, (a+b)/2, z), (X1-X0-.01, b-a-.05, h), PAINT, WAL) for z, h in ((.04, .08), (2.10, .035), (2.60, .05))]; box(s, (X0-.006, (a+b)/2, 2.60), (.012, b-a, .10), PAINT, BRASS); box(s, (X0+.05, (a+b)/2, 2.075), (.025, b-a-.12, .014), BAY)
    for p, q in ((a+.05, m-.03), (m+.03, b-.05)): cyl(s, ((X0+X1)/2, p, 1.98), ((X0+X1)/2, q, 1.98), .013, None, 9, PAINT, BRASS)
    x = (X0+X1)/2; n = 7; [garment(s, lerp(a+.16, m-.14, i/(n-1)), x, 1.92, NAVY, BRASS) for i in range(n)]
    for i, (c, c2) in enumerate(((IVO, BRASS), (IVO, BRASS), (CORAL, MUST), (CHAR, CHAR))): garment(s, m+.18+i*.17, x, 1.92, c, c2, .92 if i < 3 else 1.25)
    y = m+.18+2*.17
    y0, y1 = b-.60, b-.05; box(s, (x, (y0+y1)/2, .42), (X1-X0-.04, y1-y0, .66), PAINT, WAL); [(box(s, (X0+.008, (y0+y1)/2, .20+.21*i), (.016, y1-y0-.03, .19), PAINT, shade(WAL, 1.7), .008), cyl(s, (X0+.002, (y0+y1)/2, .20+.21*i), (X0-.02, (y0+y1)/2, .20+.21*i), .016, None, 9, PAINT, BRASS)) for i in range(3)]
    [box(s, (x, y0+.12+.0*i, .78+.05*i), (.36, .20, .045), CLOTH, c, .015) for i, c in enumerate((SKYB, IVO, ROSE))]; label(s, (X0-.013, (a+m)/2, 2.60), F_W, .40, 'WORK', IVO, NAVY, .05); label(s, (X0-.013, (m+b)/2, 2.60), F_W, .56, 'NOT WORK', IVO, NAVY, .05)
    for i in range(4): cap(s, x-.05, a+.30+.52*i, 2.12, -math.pi/2+.1*i, (NAVY, NAVY, IVO, MUST)[i])
    [shoe(s, X0+.22, a+.22+.25*i, .08, -math.pi/2, (CHAR, CHAR, WAL, CHAR)[i]) for i in range(4)]
    # mirror on the corridor wall, bench, dress uniform on a stand
    o = V((5.15, WALL_Y, 1.30)); box(s, o+NORTH*.035, (.84, .034, 2.0), PAINT, BRASS, .008); box(s, o+NORTH*.054, (.74, .006, 1.90), PAINT, (.44, .54, .57)); text(s, 'VERY SMART', .055, o+NORTH*.0575+UP*.86, F_N, UP, PAINT, NAVY, 1); [cyl(s, o+NORTH*.055+EAST*e*.40+UP*(-.8+.4*i), o+NORTH*.075+EAST*e*.40+UP*(-.8+.4*i), .022, None, 10, BAY, OFF) for e in (-1, 1) for i in range(5)]
    x, y = 4.46, -.78; cbox(col, (x-.22, y-.20, 0), (x+.22, y+.20, 1.9)); cyl(s, (x, y, 0), (x, y, .03), .20, .17, 22, PAINT, BRASS); cyl(s, (x, y, .03), (x, y, .95), .016, None, 9, PAINT, BRASS); prof = [(.90, .19, .125), (1.02, .165, .11), (1.15, .15, .10), (1.32, .185, .12), (1.44, .205, .11), (1.51, .15, .085), (1.55, .06, .055), (1.62, .055, .05)]
    P = lambda i, u: V((x+prof[i][1]*math.cos(2*math.pi*u), y+prof[i][2]*math.sin(2*math.pi*u), prof[i][0])); g = lambda u, v: (lambda i, f: P(i, u).lerp(P(i+1, u), f))(min(6, int(v*7)), v*7-min(6, int(v*7))); surf(s, g, 22, 7, CLOTH, IVO); lob(s, (x, y, 1.64), (.05, .05, .05), PAINT, WAL, 12, 6)
    for e in (-1, 1): tube(s, [(x+e*.185, y, 1.43), (x+e*.255, y, 1.18), (x+e*.225, y-.05, .95)], .050, IVO, 10, CLOTH); lob(s, (x+e*.185, y, 1.475), (.075, .062, .022), PAINT, BRASS, 12, 5); [cyl(s, (x+e*(.225+.004*q), y-.046, .985+.03*q), (x+e*(.225+.004*q), y-.046, .997+.03*q), .053, None, 10, CLOTH, BRASS) for q in range(3)]
    [cyl(s, (x+e*.055, y-.118, 1.05+.09*i), (x+e*.055, y-.13, 1.05+.09*i), .011, None, 8, PAINT, BRASS) for e in (-1, 1) for i in range(4)]; [(box(s, (x-.13+.030*i, y-.112, 1.40), (.026, .012, .035), PAINT, (CORAL, NAVY, MUST)[i]), disc(s, (x-.13+.030*i, y-.119, 1.36), EAST, UP, .015, PAINT, BRASS, 10)) for i in range(3)]; cap(s, x, y, 1.675, .0, IVO)
def cap(s, x, y, z, a, c):
    """officer's cap, peak towards -y"""
    turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .045), .092, .095, 22, CLOTH, CHAR); cyl(s, (0, 0, .045), (0, 0, .085), .098, .138, 22, CLOTH, c); lob(s, (0, 0, .085), (.138, .138, .022), CLOTH, c, 22, 6); extrude(s, [(.092*math.sin(t), -.092*math.cos(t), .004) for t in [-1.0+.2*i for i in range(11)]]+[(.115*math.sin(t), -.05-.105*math.cos(t), -.012) for t in [1.0-.2*i for i in range(11)]], (0, 0, .008), PAINT, BLK); torus(s, (0, 0, .028), EAST, NORTH, .097, .006, BRASS, 20, 4); star(s, (0, -.123, .064), EAST, .022, BRASS); s.mat(M())

# ------------------------------------------------------------------ bathroom
def bathroom(s, col):
    x0, x1, y0, y1 = PR+.08, HX-.05, PB+.08, Y1; n, m = 10, 11; dx, dy = (x1-x0)/n, (y1-y0)/m
    [quad(s, x0+i*dx, y0+j*dy, x0+(i+1)*dx, y0+(j+1)*dy, .006, PAINT, CHAR if (i+j) % 2 else TILE) for i in range(n) for j in range(m)]
    # tiles to shoulder height
    for P, f, L in (((x0, (y0+y1)/2, 0), F_E, y1-y0), ((x1, (y0+y1)/2, 0), F_W, y1-y0), (((x0+BATHD[0])/2-.035, y0, 0), F_N, BATHD[0]-x0-.07), (((x1+BATHD[1])/2+.035, y0, 0), F_N, x1-BATHD[1]-.07), (((x0+x1)/2, y1, 0), F_S, x1-x0)):
        f = V(f); nn = f.cross(UP); P = V(P); H = 1.05 if f == F_S else 1.50; obox(s, P+UP*H/2, f, UP, nn, L/2, H/2, .010, PAINT, ROSE); q = max(1, round(L/.30)); [obox(s, P+f*(-L/2+(i+.5)*L/q)+UP*(.15+.30*j)+nn*.010, f, UP, nn, L/q/2-.006, .144, .004, PAINT, shade(ROSE, 1.22 if (i*3+j*5) % 7 else 1.05)) for i in range(q) for j in range(int(H/.3))]; obox(s, P+UP*(H+.02), f, UP, nn, L/2, .022, .024, PAINT, BRASS)
    # copper bath on feet
    x, y = BATH; A, Bb = .84, .38; z0, z1 = .16, .64; cbox(col, (x-A, y-Bb, 0), (x+A, y+Bb, z1)); e = lambda a, b, t, z: V((x+a*math.copysign(abs(math.cos(t))**.8, math.cos(t)), y+b*math.copysign(abs(math.sin(t))**.8, math.sin(t)), z))
    k = lambda v: .74+.26*v**.55; lift = lambda t: .10*abs(math.cos(t))**3
    surf(s, lambda u, v: e(A*k(v), Bb*k(v), 2*math.pi*u, z0+(z1-z0+lift(2*math.pi*u))*v), 48, 8, PAINT, COP); surf(s, lambda u, v: e(A*k(v)-.025, Bb*k(v)-.025, -2*math.pi*u, z0+.02+(z1-z0-.02+lift(2*math.pi*u))*v), 48, 8, PAINT, IVO); s.face([e(A*.74, Bb*.74, -2*math.pi*i/32, z0+.001) for i in range(32)], PAINT, COP)
    R = [e(A-.012, Bb-.012, 2*math.pi*i/40, z1+lift(2*math.pi*i/40)) for i in range(41)]; tube(s, R, .024, BRASS, 8); s.face([e(A*.955-.03, Bb*.955-.03, 2*math.pi*i/40, .53) for i in range(40)], PAINT, (.30, .56, .60))
    for i in (-1, 1):
        for j in (-1, 1): p = V((x+i*.50, y+j*.20, 0)); lob(s, p+UP*.045, (.055, .055, .045), PAINT, BRASS, 10, 6); tube(s, [p+UP*.05, p+V((i*.03, j*.05, .14)), p+V((i*.01, j*.02, .22))], .024, BRASS, 8)
    q = x+A+.12; [cyl(s, (q, y+d, 0), (q, y+d, .88), .014, None, 9, PAINT, BRASS) for d in (-.07, .07)]; cyl(s, (q, y-.12, .88), (q, y+.12, .88), .024, None, 12, PAINT, BRASS); tube(s, [(q, y, .88), (q-.02, y, 1.0), (q-.12, y, 1.03), (q-.20, y, .96)], .016, BRASS, 9); [(cyl(s, (q, y+d, .88), (q, y+d, .94), .010, None, 7, PAINT, BRASS), [cyl(s, (q-.045*math.cos(t), y+d-.045*math.sin(t), .945), (q+.045*math.cos(t), y+d+.045*math.sin(t), .945), .008, None, 7, PAINT, IVO) for t in (.4, 1.97)]) for d in (-.09, .09)]
    box(s, (x-.12, y, z1+.030), (.11, 2*Bb+.14, .022), PAINT, WAL, .005); duck(s, x-.12, y-.22, z1+.041, -.6, .9); box(s, (x-.12, y+.12, z1+.055), (.07, .10, .03), PAINT, ROSE, .012); duck(s, x+.40, y+.05, .515, 2.2, 1.2)
    # basin, round mirror, shelf
    x = 6.48; Y = y0+.014; cbox(col, (x-.32, Y, 0), (x+.32, Y+.46, .86)); cyl(s, (x, Y+.20, 0), (x, Y+.20, .72), .11, .085, 20, PAINT, TILE); bell(s, (x, Y+.24, .70), (x, Y+.24, .86), .13, .28, 32, PAINT, TILE, IVO); cyl(s, (x, Y+.24, .77), (x, Y+.24, .78), .20, None, 24, PAINT, shade(TILE, .8)); torus(s, (x, Y+.24, .86), EAST, NORTH, .28, .014, BRASS, 32, 6); tube(s, [(x, Y, .96), (x, Y+.12, .96), (x, Y+.14, .92)], .014, BRASS, 8); [cyl(s, (x+e*.10, Y, .96), (x+e*.10, Y+.05, .96), .022, None, 10, PAINT, BRASS) for e in (-1, 1)]
    cyl(s, (x, Y+.012, 1.62), (x, Y+.04, 1.62), .30, None, 40, PAINT, BRASS); disc(s, (x, Y+.0405, 1.62), WEST, UP, .27, PAINT, (.44, .54, .57), 40); [cyl(s, (x+e*.40, Y, 1.62), (x+e*.40, Y+.04, 1.62), .04, None, 12, PAINT, BRASS) or lob(s, (x+e*.40, Y+.08, 1.66), (.05, .05, .06), BAY, OFF, 12, 7) for e in (-1, 1)]; text(s, 'STILL YOU', .045, (x, Y+.0415, 1.42), F_N, UP, PAINT, NAVY, 1)
    # toilet on the outer side, towels, cork, sign
    x, y = x1-.02, 1.05; cbox(col, (x-.68, y-.22, 0), (x, y+.22, .82)); blob(s, (x-.42, y, .22), (.24, .18, .22), PAINT, IVO, .7, 18); cyl(s, (x-.42, y, .41), (x-.42, y, .44), .20, None, 24, PAINT, WAL); lob(s, (x-.42, y, .441), (.20, .20, .018), PAINT, WAL, 24, 5); box(s, (x-.10, y, .60), (.19, .44, .44), PAINT, IVO, .03); lob(s, (x-.10, y, .825), (.03, .03, .02), PAINT, BRASS, 10, 5)
    tube(s, [(x-.01, y+.55, .72), (x-.09, y+.55, .72), (x-.09, y+.40, .72)], .008, BRASS, 6); cyl(s, (x-.09, y+.41, .72), (x-.09, y+.52, .72), .055, None, 16, CLOTH, IVO)
    X = x0+.02; [cyl(s, (X+.06, a, z), (X+.06, b, z), .012, None, 8, PAINT, BRASS) for z in (.95, 1.30) for a, b in ((.30, 1.20),)]; [tube(s, [(X, a, z), (X+.06, a, z)], .010, BRASS, 7) for a in (.30, 1.20) for z in (.95, 1.30)]
    for a, z, c, L in ((.52, 1.30, IVO, .55), (.98, 1.30, NAVY, .42)): cloth(s, lambda u, v: V((X+.06+.026*math.cos(math.pi*min(1, max(0, (v-.42)/.16)))*(1), a+(u-.5)*.34, z+.014-L*abs(v-.5)*2*(1 if v < .5 else .8)+.0)), 6, 14, c, .006)
    sign(s, (X-.012, 2.10, 1.95), F_E, .46, .40, [('NO DIVING', .060, .09, CORAL), ('NO SHARKS', .060, .0, NAVY), ('(we checked)', .044, -.10, NAVY)], IVO)
    cyl(s, (6.35, 2.55, .008), (6.35, 2.55, .42), .17, .20, 24, CLOTH, (.45, .30, .15)); torus(s, (6.35, 2.55, .42), EAST, NORTH, .20, .016, (.35, .22, .10), 24, 5); [lob(s, (6.35+a, 2.55+b, .43), (.11, .09, .05), CLOTH, c, 10, 5) for a, b, c in ((-.06, .03, IVO), (.07, -.02, CORAL), (0, -.09, NAVY))]; cbox(col, (6.18, 2.38, 0), (6.52, 2.72, .45)); quad(s, 4.55, 1.12, 5.65, 1.70, .010, CLOTH, IVO); quad(s, 4.60, 1.17, 5.60, 1.65, .0115, CLOTH, SKYB); cabin.plant(s, 4.27, 2.72, .02, .7, random.Random(5))

# ================================================================== PARTS THAT MOVE
def fan(s):
    """ceiling fan; origin at the hub"""
    cyl(s, (0, 0, .02), (0, 0, .30), .018, None, 10, PAINT, BRASS); cyl(s, (0, 0, -.06), (0, 0, .05), .09, .11, 22, PAINT, BRASS); lob(s, (0, 0, -.085), (.075, .075, .06), BAY, OFF, 14, 7)
    for i in range(5): t = i*2*math.pi/5; d, w = D2(t), D2(t+math.pi/2); obox(s, d*.16, d, w, UP, .08, .02, .008, PAINT, BRASS); extrude(s, [d*.20-w*.055+UP*.010, d*.78-w*.085+UP*.022, d*.83+w*.0+UP*.010, d*.78+w*.085-UP*.012, d*.20+w*.055-UP*.012], (0, 0, .010), PAINT, WAL, BRASS)
def record(s):
    cyl(s, (0, 0, 0), (0, 0, .004), .148, None, 40, PAINT, BLK); [torus(s, (0, 0, .004), EAST, NORTH, r, .0012, shade(CHAR, 1.6), 32, 3) for r in (.075, .10, .125)]; disc(s, (0, 0, .0045), EAST, NORTH, .050, PAINT, CORAL, 24); disc(s, (.027, 0, .0052), EAST, NORTH, .011, PAINT, IVO, 10); cyl(s, (0, 0, .004), (0, 0, .018), .004, None, 7, PAINT, BRASS)
def pendulum(s): box(s, (0, 0, -.40), (.012, .006, .80), PAINT, BRASS); cyl(s, (0, -.012, -.82), (0, .012, -.82), .085, None, 28, PAINT, BRASS); star(s, (0, .0125, -.82), WEST, .05, CORAL, 8)
def rocker(s):
    """rocking chair, nobody in it; origin is the middle of the circle the runners follow, 1.1 m above the floor"""
    R = 1.09
    for e in (-1, 1):
        tube(s, [(e*.25, R*math.sin(t), -R*math.cos(t)) for t in [-.48+.96*i/14 for i in range(15)]], .020, WAL, 8)
        a, b = (e*.25, .22, -.65), (e*.25, -.22, -.68); cyl(s, (e*.25, .24, -1.06), a, .017, None, 8, PAINT, WAL); cyl(s, (e*.25, -.24, -1.06), b, .017, None, 8, PAINT, WAL); tube(s, [b, (e*.24, -.32, -.20), (e*.22, -.38, .10)], .018, WAL, 8); tube(s, [(e*.25, .22, -.65), (e*.27, .22, -.43), (e*.27, -.27, -.43)], .016, WAL, 8)
    box(s, (0, 0, -.655), (.52, .48, .035), PAINT, WAL, .008); box(s, (0, .0, -.615), (.46, .43, .06), CLOTH, MUST, .025); [cyl(s, (q*.08, -.225, -.65), (q*.075, -.375, .08), .009, None, 6, PAINT, shade(WAL, 1.5)) for q in range(-2, 3)]; box(s, (0, -.385, .11), (.52, .03, .12), PAINT, WAL, .012); star(s, (0, -.369, .11), WEST, .035, BRASS)
def fish(s):
    """swims in a circle; origin in the middle of the bowl"""
    c = (.90, .28, .03); x = .068; lob(s, (x, 0, 0), (.014, .034, .020), PAINT, c, 10, 6); [s.face(q[::d], PAINT, shade(c, 1.2)) for q in ([V((x+.0004, -.028, 0)), V((x+.004, -.062, .022)), V((x+.004, -.062, -.020))],) for d in (1, -1)]; [lob(s, (x+e*.010, .022, .006), (.0045,)*3, PAINT, BLK, 6, 4) for e in (-1, 1)]
def hand(s): box(s, (0, 0, .06), (.004, .002, .19), PAINT, CORAL); cyl(s, (0, -.002, 0), (0, .004, 0), .010, None, 8, PAINT, BRASS)
SPIN = [('Spin_Y_12_Fan', fan, FANAT), ('Spin_Y_35_Record', record, (1.45, WALL_Y+.25, 1.031)), ('Swing_Z_31_9_Pendulum', pendulum, (CLK, WALL_Y+.15, 1.62)), ('Spin_Z_1_SecondHand', hand, (CLK, WALL_Y+.367, 2.04)), ('Swing_X_18_10_RockingChair', rocker, (*ROCK, 1.11)), ('Spin_Y_9_Goldfish', fish, (LOW[0]+.18, LOW[1]+.12, .57))]

# ================================================================== SETTINGS
def slippers(s, x, y, a, c): turned(s, x, y, a); [lob(s, (e*.065, 0, .03), (.045, .12, .030), CLOTH, c, 12, 6) for e in (-1, 1)]; s.mat(M())
def plate(s, x, y, z, food=None): cyl(s, (x, y, z), (x, y, z+.012), .07, .125, 26, PAINT, IVO); torus(s, (x, y, z+.012), EAST, NORTH, .118, .004, NAVY, 26, 4); food and [lob(s, (x+a, y+b, z+.022), r, PAINT, c, 9, 5) for a, b, r, c in food]
def setting(s, kind):
    k = random.Random('officer'+kind); lx, ly = LOW; dx, dy = DIN; bx, by = BED; X, Y = BATH
    if kind == 'A':
        # supper for two, the other one is a bear
        plate(s, dx-.04, dy-.22, .75, [(-.04, .01, (.045, .03, .018), (.42, .18, .06)), (.04, .03, (.03, .03, .016), (.80, .68, .30)), (.03, -.04, (.022, .02, .014), (.14, .36, .08)), (.0, -.05, (.02, .02, .014), (.14, .36, .08))]); plate(s, dx+.24, dy+.08, .75, [(0, 0, (.06, .05, .026), (.80, .50, .05))]); [cyl(s, (dx-.12, dy+.13, .75), (dx-.12, dy+.13, .765), .06, None, 16, PAINT, BRASS), cyl(s, (dx-.12, dy+.13, .765), (dx-.12, dy+.13, .95), .013, None, 9, PAINT, IVO), lob(s, (dx-.12, dy+.13, .975), (.010, .010, .022), FLAME, OFF, 8, 5)]
        [box(s, (dx-.04+e*.155, dy-.22, .754), (.012, .16, .005), PAINT, BRASS) for e in (-1, 1)]; [glass(s, a, b, .75) for a, b in ((dx+.12, dy-.24), (dx+.18, dy+.27))]; bear(s, dx+.68, dy+.10, .475, -math.pi/2, (.46, .25, .10), 1.35)
        # sofa: blanket, book; low table: tea; slippers; cat on the bed; sleeping mask, coat over the desk chair
        throw(s, lx+.38, -.38, 0, 0, .70, NAVY); book(s, lx-.35, -.22, .43, .3, CORAL); cabin.mug(s, lx-.22, ly-.12, .42, IVO); cyl(s, (lx-.10, ly+.20, .42), (lx-.10, ly+.20, .53), .075, .06, 18, PAINT, MOSS); lob(s, (lx-.10, ly+.20, .53), (.06, .06, .03), PAINT, MOSS, 14, 5); tube(s, [(lx-.17, ly+.20, .46), (lx-.24, ly+.20, .53)], .012, MOSS, 7); plate(s, lx-.12, ly-.28, .42, [(.03, 0, (.035, .035, .010), (.55, .32, .12)), (-.03, .02, (.035, .035, .010), (.55, .32, .12)), (0, .0, (.035, .035, .018), (.48, .26, .09))])
        slippers(s, lx-.25, .28, .2, MUST); cat(s, -5.35, by+.35, .625); book(s, -5.75, by-.45, .632, 1.4, MOSS); slippers(s, -4.62, 1.35, 1.3, CORAL); sheet(s, 3.55, 1.50, .762, -1.4); cabin.mug(s, 3.62, .84, .75, SKYB); cap(s, 3.72, 1.86, .840, -1.9, NAVY)
        [lob(s, (X+a, Y+b, .54), (r, r, r*.6), PAINT, FOAM, 10, 5) for a, b, r in [(k.uniform(-.62, .62), k.uniform(-.20, .20), k.uniform(.05, .10)) for _ in range(22)] if math.hypot(a-.4, b-.05) > .14]
    elif kind == 'B':
        railway(s, k)
    else:
        # somebody left the taps on
        def foam(x, y, r, n, h=.55, z=0.):
            for _ in range(n): t, q = k.uniform(0, 6.3), r*math.sqrt(k.random()); e = k.uniform(.09, .20)*(1.15-.5*q/r); lob(s, (x+q*math.cos(t), y+q*math.sin(t), z+max(e*.35, h*(1-q/r)*k.uniform(.2, .9))), (e, e, e*.85), PAINT, shade(FOAM, k.uniform(.92, 1.06)), 9, 5)
        foam(X, Y, .62, 44, .62, .42); foam(X-.2, Y-.75, .62, 26, .42); foam(5.5, .75, .60, 24, .34); foam(6.4, .4, .4, 9, .25); foam(5.45, -.40, .42, 20, .34); foam(5.0, -1.45, .75, 28, .36); foam(3.95, -1.58, .42, 18, .36); foam(3.0, -1.55, .55, 18, .26); foam(2.0, -1.5, .40, 10, .16)
        for i, (a, b, c, r) in enumerate(((1.35, -1.42, 1.35, 1.6), (.86, -1.58, 1.40, 1.0), (.52, -1.50, 1.6, 1.0), (.18, -1.52, 1.6, 1.0), (-.15, -1.30, 1.7, 1.0), (-.48, -1.12, 1.9, 1.0), (-.85, -1.02, 1.7, .8))): duck(s, a, b, .006, -c, r)
        # water on the floor, buckets, mop, towels as a dam, snorkel and flippers drying
        for a, b, r in ((1.7, -1.5, .75), (.8, -1.55, .45), (3.1, -.95, .4)): P = [(a+r*(1+.16*math.sin(3*t+a)+.08*math.sin(5*t))*math.cos(t), b+.55*r*(1+.16*math.sin(3*t+a)+.08*math.sin(5*t))*math.sin(t)) for t in [2*math.pi*i/28 for i in range(28)]]; s.face([(p, q, .0068+.0004*r) for p, q in P], PAINT, (.16, .26, .28))
        for a, b, c in ((.55, -2.35, CORAL), (-.6, -.55, SKYB), (3.05, -.65, MUST)): bell(s, (a, b, .006), (a, b, .30), .11, .155, 22, PAINT, c, shade(c, .6)); cyl(s, (a, b, .16), (a, b, .165), .13, None, 20, PAINT, (.30, .50, .54)); torus(s, (a, b, .30), EAST, NORTH, .155, .008, IVO, 22, 4); tube(s, [(a+.155*math.cos(t), b+.155*math.sin(t)*.35-.13*abs(math.sin(t)), .30+.0-.13*math.sin(t)*.6) for t in [math.pi*i/8 for i in range(9)]], .005, BRASS, 5)
        p, q = V((.55, -1.22, .05)), V((.55, -.83, 1.15)); cyl(s, p, q, .013, None, 9, PAINT, OAKS[1]); [lob(s, p+V((.07*math.cos(i), .05*math.sin(i)-.03, -.005)), (.05, .06, .035), CLOTH, IVO, 8, 5) for i in range(6)]; 
        [cyl(s, (PL-.20, ARCH[0]+.02+.0, .07+.13*i), (PL-.20, ARCH[1]-.02, .07+.13*i), .075, None, 14, CLOTH, c) for i, c in enumerate((IVO, CORAL, NAVY)[:1])]
        cyl(s, (lx-.20, ly-.05, .42), (lx-.20, ly-.05, .425), .12, None, 20, CLOTH, IVO); goggles(s, lx-.20, ly-.08, .43); [extrude(s, [(a-.05, -.30, .435), (a+.05, -.30, .435), (a+.10, .06, .435), (a-.10, .06, .435)], (0, 0, .025), PAINT, MUST) for a in (lx-.25, lx+.02)]
        # everything that got wet hangs from the fan side pole; letter of apology on the desk; cat has moved to the top of the bookcase
        cat(s, -2.13, 1.9, 2.775); sheet(s, 3.55, 1.45, .762, -1.5); umbrella(s, -5.30, .55, .66)
        [duck(s, bx+a, by+b, .635, c, 1.1) for a, b, c in ((-.55, .45, 1.4),)]; [lob(s, (X+a, Y+b, z), (.05, .05, .05), PAINT, FOAM, 9, 5) for a, b, z in ((.94, .0, .99), (.9, -.1, .93))]
def goggles(s, x, y, z): [torus(s, (x+e*.055, y, z+.045), EAST, V((0, .6, .8)).normalized(), .045, .012, CORAL, 16, 5) for e in (-1, 1)]; tube(s, [(x+.11, y+.02, z+.03), (x+.16, y+.02, z+.08), (x+.16, y+.02, z+.34)], .014, CORAL, 8); torus(s, (x, y+.07, z+.02), EAST, NORTH, .10, .008, CHAR, 18, 4)
def umbrella(s, x, y, z):
    """open, lying on the bed"""
    old = s.M; s.mat(old @ M.Translation((x, y, z+.33)) @ M.Rotation(.95, 4, 'Y') @ M.Rotation(.4, 4, 'Z')); n = 8; P = lambda r, i, h: V((r*math.cos(i*2*math.pi/n), r*math.sin(i*2*math.pi/n), h))
    for i in range(n):
        for (r0, h0), (r1, h1) in (((.0, .20), (.26, .15)), ((.26, .15), (.48, .0))): q = [P(r0, i, h0), P(r1, i, h1), P(r1, i+1, h1), P(r0, i+1, h0)]; q = q[1:] if r0 == 0 else q; q = [P(0, 0, h0)]+q[:2] if r0 == 0 else q; s.face(q, CLOTH, (CORAL, IVO)[i % 2]); s.face([p-UP*.006 for p in q][::-1], CLOTH, shade((CORAL, IVO)[i % 2], .7))
    cyl(s, (0, 0, -.42), (0, 0, .25), .008, None, 8, PAINT, BRASS); tube(s, [(0, 0, -.42), (.03, 0, -.47), (.07, 0, -.45), (.08, 0, -.40)], .012, WAL, 7); s.mat(old)
def railway(s, k):
    """a model railway round the whole cabin: closed curve through the points, tunnel under books, two stations"""
    N = [(-.55, -1.15), (-1.15, -1.35), (-2.0, -.95), (-3.0, -.80), (-4.0, -1.05), (-4.55, -.55), (-4.30, .35), (-3.95, .75), (-3.55, .55), (-3.0, -.30), (-2.2, -.50), (-1.45, -.35), (-.85, .25), (-.72, .85), (-.25, 1.55), (.15, 2.25), (1.05, 2.45), (1.80, 2.10), (1.95, 1.25), (2.35, .55), (2.75, -.35), (2.75, -1.25), (2.15, -1.72), (1.05, -1.60), (.15, -1.35)]
    P = []; m = len(N)
    for i in range(m):
        a, b, c, d = [V((*N[(i+q) % m], 0)) for q in (-1, 0, 1, 2)]
        for j in range(12): t = j/12; P.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    L = [0.]; [L.append(L[-1]+(P[(i+1) % len(P)]-P[i]).length) for i in range(len(P))]; T = L[-1]
    def at(q):
        q %= T; i = max(j for j in range(len(P)) if L[j] <= q); f = (q-L[i])/(L[i+1]-L[i]); p, r = P[i], P[(i+1) % len(P)]; return p.lerp(r, f), ((P[(i+2) % len(P)]-P[i]).lerp(P[(i+3) % len(P)]-P[(i+1) % len(P)], f)).normalized()
    z = .030; n = int(T/.10)
    for i in range(n): p, d = at(i*T/n); w = V((-d.y, d.x, 0)); obox(s, p+UP*(z-.004), d, w, UP, .018, .062, .010, PAINT, OAKS[2])
    n = int(T/.085)
    for e in (-1, 1):
        Q = [(lambda p, d: p+V((-d.y, d.x, 0))*e*.036+UP*(z+.006))(*at(i*T/n)) for i in range(n+1)]; [obox(s, (a+b)/2, (b-a).normalized(), UP.cross((b-a).normalized()), UP, (b-a).length/2+.002, .0045, .010, PAINT, (.55, .56, .57)) for a, b in zip(Q, Q[1:])]
    def car(q, f): p, d = at(q); old = s.M; s.mat(M.Translation(p+UP*(z+.016)) @ M.Rotation(math.atan2(d.y, d.x), 4, 'Z')); f(); [cyl(s, (a, -.046, .022), (a, .046, .022), .022, None, 12, PAINT, CHAR) for a in (-.075, 0, .075)]; s.mat(old)
    def engine():
        box(s, (0, 0, .045), (.27, .085, .022), PAINT, CHAR); cyl(s, (-.03, 0, .105), (.135, 0, .105), .048, None, 18, PAINT, CORAL); cyl(s, (.135, 0, .105), (.142, 0, .105), .040, None, 16, PAINT, BRASS); box(s, (-.085, 0, .115), (.10, .105, .125), PAINT, CORAL, .006); box(s, (-.085, 0, .183), (.125, .125, .012), PAINT, NAVY, .004); cyl(s, (.095, 0, .145), (.095, 0, .20), .014, .022, 12, PAINT, BRASS); lob(s, (.03, 0, .155), (.018, .018, .018), PAINT, BRASS, 9, 5); lob(s, (.146, 0, .105), (.010, .012, .012), FLAME, OFF, 8, 5); [box(s, (-.085, e*.053, .135), (.055, .003, .045), BAY) for e in (-1, 1)]
    def coach(c): box(s, (0, 0, .045), (.25, .085, .02), PAINT, CHAR); box(s, (0, 0, .105), (.24, .10, .10), PAINT, c, .006); box(s, (0, 0, .162), (.25, .11, .014), PAINT, IVO, .005); [box(s, (-.08+.053*i, e*.051, .118), (.036, .003, .04), BAY) for i in range(4) for e in (-1, 1)]
    def wagon(load): box(s, (0, 0, .045), (.24, .085, .02), PAINT, CHAR); [box(s, (0, e*.045, .080), (.24, .008, .055), PAINT, MUST) for e in (-1, 1)]; [box(s, (e*.116, 0, .080), (.008, .09, .055), PAINT, MUST) for e in (-1, 1)]; load()
    biscuits = lambda: [cyl(s, (-.08+.04*i, (i % 2)*.03-.015, .062), (-.08+.04*i+.012, (i % 2)*.03-.015, .115), .030, None, 12, PAINT, (.58, .34, .13)) for i in range(5)]
    at0 = T*.905
    for i, f in enumerate((engine, lambda: coach(MOSS), lambda: coach(NAVY), lambda: wagon(biscuits), lambda: wagon(lambda: lob(s, (0, 0, .095), (.09, .035, .05), PAINT, (.88, .66, .04), 12, 7)), lambda: coach(CORAL))): car(at0-i*.275, f)
    b0 = T*.33; [car(b0-i*.275, f) for i, f in enumerate((engine, lambda: wagon(biscuits), lambda: wagon(biscuits)))]
    # tunnel: a hill of books over the track in the bedroom
    p, d = at(T*.235); a0 = math.atan2(d.y, d.x); s.mat(M.Translation(p) @ M.Rotation(a0, 4, 'Z'))
    for e in (-1, 1):
        h = 0
        for i in range(6): t = k.uniform(.035, .05); box(s, (k.uniform(-.015, .015), e*(.20+k.uniform(-.01, .01)), h+t/2+.006), (.26+.02*(i % 2), .19, t-.002), PAINT, (CORAL, NAVY, MUST, MOSS, IVO, SKYB)[(i+(e > 0)*2) % 6]); h += t
    h = .262; [box(s, (k.uniform(-.02, .02), k.uniform(-.02, .02), h+.0225+.043*i), (.30-.02*i, .56-.09*i, .040), PAINT, (MOSS, ROSE, NAVY, CORAL)[i]) for i in range(4)]; s.mat(M()); lob(s, p+UP*(h+.18+.03), (.09, .09, .045), CLOTH, (.14, .34, .10), 10, 5)
    # stations, signals, trees, spare track, cap
    def station(q, side, nm, w=.80):
        p, d = at(q); nrm = V((-d.y, d.x, 0))*side; a = math.atan2(d.y, d.x)+(math.pi if side < 0 else 0); s.mat(M.Translation(p+nrm*.17) @ M.Rotation(a, 4, 'Z')); box(s, (0, 0, .035), (w, .18, .058), PAINT, IVO, .006); quad(s, -w/2, -.085, w/2, -.070, .0655, PAINT, MUST); [cyl(s, (e*w*.38, .03, .06), (e*w*.38, .03, .27), .007, None, 7, PAINT, BRASS) for e in (-1, 1)]; box(s, (0, .02, .275), (w*.92, .17, .012), PAINT, CORAL, .004); box(s, (0, .03, .215), (w*.70, .008, .07), PAINT, NAVY); text(s, nm, .046, (0, .0255, .215), EAST, UP, PAINT, IVO, 1); text(s, nm, .046, (0, .0345, .215), WEST, UP, PAINT, IVO, 1)
        for i in range(5): x = -w*.3+i*w*.15; c = (CORAL, SKYB, MUST, IVO, NAVY)[i]; cyl(s, (x, -.02+.03*(i % 2), .064), (x, -.02+.03*(i % 2), .115), .014, .009, 9, PAINT, c); lob(s, (x, -.02+.03*(i % 2), .125), (.011,)*3, PAINT, (.55, .34, .22), 8, 5)
        s.mat(M())
    station(T*.875, 1, 'SOFA CENTRAL', 1.05); station(T*.345, 1, 'BED', .50)
    for q, e in ((.10, 1), (.52, -1), (.74, 1)): p, d = at(T*q); o = p+V((-d.y, d.x, 0))*e*.13; cyl(s, o, o+UP*.26, .007, None, 7, PAINT, IVO); cyl(s, o, o+UP*.012, .03, None, 12, PAINT, CHAR); r = V((d.y, -d.x, 0)); box(s, o+UP*.23, (.035, .035, .075), PAINT, CHAR); [lob(s, o+UP*(.247-.034*i)-d*.018, (.010, .010, .010), (EMBER, GREEN)[i], OFF, 8, 5) for i in (0, 1)]
    n = 0
    while n < 26:
        q, e, r = k.uniform(0, T), k.choice((-1, 1)), k.uniform(.16, .34); p, d = at(q); o = p+V((-d.y, d.x, 0))*e*r
        if min((o-c).length for c in P) < .15 or (o-V((LOW[0], LOW[1], 0))).length < .42 or abs(o.x-PL-.04) < .25 or .86*T < q < .92*T or .3*T < q < .36*T or .20*T < q < .27*T or (o-V((*ROCK, 0))).length < .75 or o.y < -1.8 or (o.x > -.1 and abs(o.y+.38) < .62 and o.x < 2.4) or (o-V((*DIN, 0))).length < .9: continue
        h = k.uniform(.14, .26); cyl(s, o, o+UP*h*.35, .010, None, 6, PAINT, WAL); [cyl(s, o+UP*h*(.25+.25*i), o+UP*h*(.62+.22*i), h*(.24-.06*i), .002, 9, CLOTH, shade((.08, .26, .10), 1+.2*i)) for i in range(3)]; n += 1
    cap(s, LOW[0]-.20, LOW[1]-.08, .425, .4, NAVY)
    cyl(s, (LOW[0]-.05, LOW[1]-.32, .428), (LOW[0]+.09, LOW[1]-.30, .428), .008, None, 7, PAINT, WAL); torus(s, (LOW[0]+.13, LOW[1]-.295, .428), EAST, NORTH, .04, .006, BRASS, 14, 4); cat(s, -5.45, BED[1]+.3, .625)
    # drawing board with the timetable, by the bookcase; boxes of parts on the sofa and the table
    sheet(s, DIN[0]-.03, DIN[1]-.12, .7525, .2, (.62, .72, .80), .20, .15); box(s, (DIN[0]+.20, DIN[1]+.20, .79), (.26, .18, .08), PAINT, CORAL, .006); text(s, 'MORE TRACK', .030, (DIN[0]+.20, DIN[1]+.20, .8315), EAST, NORTH, PAINT, IVO, 1); [box(s, (LOW[0]-.45+.55*i, -.24, .43+.06), (.42, .30, .11), PAINT, c, .006) for i, c in enumerate((NAVY, MOSS))]; [text(s, t, .040, (LOW[0]-.45+.55*i, -.24, .5465), EAST, NORTH, PAINT, IVO, 1) for i, t in enumerate(('EVEN MORE', 'HILLS'))]
    tt = [('TRAINS TODAY', .062, .19, CORAL), ('SOFA 08:00', .055, .09, NAVY), ('BED 08:01', .055, .01, NAVY), ('SOFA 08:02', .055, -.07, NAVY), ('CAT ON THE LINE', .048, -.17, CORAL)]; sign(s, (PL-.006, 1.30, 1.75), F_W, .62, .54, tt, IVO)
LAMPS = [((-4.9, .2, 2.75), 1.05, 7, 'w'), ((-.6, .5, 2.75), .90, 7, 'w'), ((1.9, .0, 2.75), 1.05, 7, 'w'), ((5.3, 1.3, 2.7), .70, 5, 'n'), ((5.3, -1.6, 2.7), .75, 5, 'w'), ((2.35, -2.3, 2.1), .22, 3.5, 'p')]
VIEWS = {'door': ((-.2, -2.3, 1.7), (1.0, 1.8, 1.1), 11, 0), 'sit': ((3.0, -1.2, 1.7), (-2.0, 1.4, 1.1), 12, 0), 'sofa': ((-.35, 2.4, 1.65), (2.4, -2.4, 1.05), 12, 0), 'desk': ((1.9, .2, 1.65), (4.0, 1.5, 1.1), 14, 0), 'bed': ((-2.95, -1.1, 1.7), (-6.9, 1.0, .9), 12, 0), 'bed2': ((-4.3, 1.9, 1.65), (-4.9, -3.0, 1.2), 12, 0), 'dress': ((4.35, -1.9, 1.7), (6.8, -1.4, 1.2), 11, 0), 'mann': ((5.7, -2.2, 1.65), (4.3, -.6, 1.2), 14, 0), 'bath': ((5.6, -.15, 1.7), (5.1, 2.6, .8), 12, 0), 'basin': ((4.6, 1.3, 1.65), (6.7, .0, 1.0), 12, 0),
         'rail': ((.35, -2.3, 1.7), (.6, .8, .2), 11, 1), 'rail2': ((-3.2, -1.7, 1.6), (-4.0, 1.0, .3), 12, 1), 'train': ((.0, -2.15, .62), (.55, -1.2, .1), 16, 1), 'foam': ((5.6, -.7, 1.7), (5.1, 2.6, .5), 12, 2), 'ducks': ((-.9, -2.1, 1.5), (3.6, -1.3, .4), 13, 2), 'umb': ((-2.9, -.7, 1.7), (-6.2, .6, .7), 13, 2)}
