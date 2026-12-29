"""Power room: two transformers under porcelain insulators, a line of switchgear, a flywheel that keeps the lights on, and the breaker board for the deck.
Room space as in coreroom.py, 9.3 x 9 m. Settings: A steady, B switchgear pulled out for a job, C the deck is dark and somebody is having a picnic by torchlight."""
from coreroom import *
HX, HY = 4.65, 4.5; WALL_Y = -HY+.06; Y1 = HY-.08
TEAL = (.05, .22, .25); AMBERY = (.86, .50, .06); SAND = (.60, .54, .40); PORC = (.56, .20, .11); CU = (.70, .32, .13); CHARC = (.12, .13, .15); SAGE = (.34, .43, .36)
COLOUR = {'c': [.84, .93, 1], 'a': [1, .70, .32], 'b': [.42, .70, 1]}
FX, FY, FZ = 2.45, -.35, 1.02                                                     # flywheel shaft
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, HY, SAND, TEAL, AMBERY, (FLOOR, (.62, .62, .60)), SKIN, ((.45, .42, .34), TEAL, CHARC), ((-2.6, .06, CU), (-2.42, .06, CU), (-2.24, .06, CU), (2.7, .12, SAGE)))
    transformers(s, col); gearline(s, col); flywheel(s, col); breakers(s, col); battery(s, col); quad(s, -1.6, -3.9, .9, 1.6, .004, PAINT, (.10, .15, .15)); [quad(s, x, -3.9, x+.05, 1.6, .006, PAINT, AMBERY) for x in (-1.6, .85)]
def insulator(s, x, y, z, h=.52, r=.085):
    cyl(s, (x, y, z), (x, y, z+h), r*.42, None, 12, PAINT, PORC); n = 5
    for i in range(n): q = z+(i+.5)*h/n; e = r*(1.15-.08*i); cyl(s, (x, y, q-.028), (x, y, q), e*.55, e, 16, PAINT, PORC, False); cyl(s, (x, y, q), (x, y, q+.022), e, e*.5, 16, PAINT, shade(PORC, 1.2), False)
    cyl(s, (x, y, z+h), (x, y, z+h+.05), r*.55, None, 12, PAINT, BRASS); blob(s, (x, y, z+h+.07), (.045,)*3, PAINT, BRASS, 1, 10)
def transformers(s, col):
    """back wall, in a yellow-railed bay"""
    for i, x in enumerate((-2.95, -.15)):
        y = 3.05; w, d, h = 1.70, .86, 1.42; cbox(col, (x-1.12, y-.62, 0), (x+1.12, y+.62, 2.6)); box(s, (x, y, .09), (w+.2, d+.2, .18), PAINT, CHARC, .02); box(s, (x, y, .18+h/2), (w, d, h), PAINT, SAGE, .05); box(s, (x, y, .18+h+.03), (w+.10, d+.10, .07), PAINT, shade(SAGE, .8), .02); [cyl(s, (x+(q-4.5)*.18, y-.45, h+.24), (x+(q-4.5)*.18, y-.45, h+.27), .018, None, 6, PAINT, STEEL) for q in range(10)]
        for e in (-1, 1): [box(s, (x+e*(w/2+.13), y+(q-3.5)*.105, .92), (.22, .022, 1.10), PAINT, shade(SAGE, 1.12)) for q in range(8)]; [cyl(s, (x+e*(w/2+.13), y-.42, z), (x+e*(w/2+.13), y+.42, z), .035, None, 10, PAINT, SAGE) for z in (.40, 1.44)]
        for q in (-1, 0, 1):
            insulator(s, x+q*.46, y+.02, h+.25); pipe(s, [(x+q*.46, y+.02, h+.84), (x+q*.46, y+.02, 2.72-.0), (x+q*.46, y+.70+.12*q, 2.72), (x+q*.46, y+.70+.12*q, 2.99)], .022, CU)
        rev(s, [(x-.62, 0), (x-.60, .12), (x+.05, .12), (x+.07, 0)], y+.30, h+.52, shade(SAGE, 1.1), 20); [box(s, (x-.27+e*.22, y+.30, h+.33), (.05, .10, .20), PAINT, CHARC) for e in (-1, 1)]
        label(s, (x, y-.435, 1.30), F_S, .62, f'T{i+1}  11 KV', AMBERY, BLK, .10); s.face([(x-.16, y-.4335, .62), (x+.16, y-.4335, .62), (x, y-.4335, .90)], PAINT, YEL); extrude(s, [(x-.02, y-.4336, .77), (x+.035, y-.4336, .755), (x+.003, y-.4336, .735), (x+.02, y-.4336, .66), (x-.037, y-.4336, .752), (x-.006, y-.4336, .768)], (0, -.002, 0), PAINT, BLK); gauge(s, (x+.52, y-.432, 1.32), F_S, UP, .085, (.45, .55)[i]); gauge(s, (x+.52, y-.432, 1.10), F_S, UP, .085, (.6, .5)[i]); box(s, (x-.58, y-.45, 1.10), (.24, .06, .52), PAINT, CHARC, .01); [box(s, (x-.58, y-.482, 1.26-q*.09), (.12, .006, .03), (GREEN, GREEN, BAY, GREEN)[q]) for q in range(4)]
        cyl(s, (x+.60, y-.43, .30), (x+.60, y-.54, .30), .035, None, 10, PAINT, BRASS); wheel(s, (x+.60, y-.55, .30), SOUTH, .06, AMBERY)
    railing(s, col, (-4.55, 2.02, 0), (-1.85, 2.02, 0)); railing(s, col, (-1.05, 2.02, 0), (1.25, 2.02, 0)); hazard(s, -4.5, 1.86, 1.25, 1.96)
    text(s, 'IF IT HUMS, FINE.  IF IT STOPS HUMMING, RUN.', .115, (-1.6, Y1-.003, 2.80), F_S, UP, PAINT, TEAL, 1)
def gearline(s, col):
    """port wall: six switchgear cabinets"""
    m = side('W', -1.05, HX, HY); L = 6*.86; cbox(col, (-L/2, -.72, 0), (L/2, 0, 2.3), m); s.mat(m)
    for i in range(6):
        x = -L/2+(i+.5)*.86; y = -.66; box(s, (x, -.33, 1.13), (.85, .64, 2.20), PAINT, TEAL, .012); box(s, (x, -.33, .05), (.84, .62, .10), PAINT, BLK)
        if i == 2: continue
        front(s, x, y, i)
    box(s, (0, -.36, 2.28), (L, .72, .07), PAINT, AMBERY, .012); s.mat(M()); s.mat(m); [pipe(s, [(-L/2+.43+i*.86, -.3, 2.3), (-L/2+.43+i*.86, -.3, 2.99)], .06, CHARC) for i in range(6)]; s.mat(M())
def front(s, x, y, i):
    box(s, (x, y-.004, 1.78), (.76, .03, .74), PAINT, shade(TEAL, 1.45), .008); box(s, (x, y-.004, .92), (.76, .03, .90), PAINT, shade(TEAL, 1.45), .008); box(s, (x, y-.004, .30), (.76, .03, .28), PAINT, shade(TEAL, 1.2), .008); [box(s, (x, y-.021, .22+q*.035), (.56, .006, .014), PAINT, BLK) for q in range(5)]
    label(s, (x, y-.019, 2.07), EAST, .46, ('INCOMER A', 'CABINS', 'KITCHENS', 'AIR', 'LIFTS', 'INCOMER B')[i], AMBERY, BLK, .055); gauge(s, (x-.18, y-.020, 1.84), EAST, UP, .105, (.6, .45, .5, .52, .3, .6)[i]); gauge(s, (x+.18, y-.020, 1.84), EAST, UP, .105, (.5, .55, .5, .42, .62, .5)[i])
    [(cyl(s, (x+(q-1)*.18, y-.019, 1.58), (x+(q-1)*.18, y-.034, 1.58), .030, None, 14, PAINT, STEEL), box(s, (x+(q-1)*.18, y-.036, 1.58), (.030, .006, .030), (RED, GREEN, BAY)[q])) for q in range(3)]
    box(s, (x, y-.045, .98), (.20, .06, .34), PAINT, CHARC, .01); obox(s, V((x, y-.075, .98)), EAST, UP, V((0, -1, .35)).normalized(), .035, .035, .16, PAINT, (GREEN_H, (.70, .08, .05))[i == 4], .006); text(s, ('ON', 'OFF')[i == 4], .055, (x, y-.0195, 1.22), EAST, UP, PAINT, WHT, 1); [cyl(s, (x+.30, y-.019, z), (x+.30, y-.05, z), .02, None, 8, PAINT, STEEL) for z in (.66, 1.18)]; box(s, (x-.27, y-.022, .70), (.12, .006, .16), PAINT, PAPER)
GREEN_H = (.10, .42, .18)
def flywheel(s, col):
    """energy store: a two-tonne wheel in a cut-open guard; the wheel is a moving part"""
    cbox(col, (FX-1.2, FY-1.25, 0), (FX+1.35, FY+1.25, 1.2)); cbox(col, (FX-.45, FY-1.1, 1.2), (FX+.3, FY+1.1, 2.1)); box(s, (FX+.05, FY, .10), (2.45, 1.85, .20), PAINT, CHARC, .03); [box(s, (FX+x, FY, .56), (.20, .52, .74), PAINT, TEAL, .03) for x in (-.62, .50)]; [cyl(s, (FX+x-.13, FY, FZ), (FX+x+.13, FY, FZ), .17, None, 24, PAINT, AMBERY) for x in (-.62, .50)]
    n = 26; f = lambda t, r: V((0, r*math.cos(t), r*math.sin(t)))
    for x in (-.30, .17):                                                     # cage over the wheel
        for i in range(n): t, u = -.2+(math.pi+.4)*i/n, -.2+(math.pi+.4)*(i+1)/n; c = V((FX+x, FY, FZ)); p = [c+f(t, 1.00), c+f(u, 1.00), c+f(u, 1.06), c+f(t, 1.06)]; q = [a+V((.04, 0, 0)) for a in p]; s.face(p, PAINT, AMBERY); s.face(q[::-1], PAINT, AMBERY); s.face([p[3], p[2], q[2], q[3]], PAINT, AMBERY); s.face([p[0], p[1], q[1], q[0]][::-1], PAINT, AMBERY)
    for i in range(18): t = -.1+(math.pi+.2)*i/17; p = V((FX-.29, FY, FZ))+f(t, 1.03); cyl(s, p, p+V((.49, 0, 0)), .008, None, 6, PAINT, STEEL, False)
    rev(s, [(FX+.75, 0), (FX+.75, .30), (FX+.80, .36), (FX+1.30, .36), (FX+1.36, .28), (FX+1.36, 0)], FY, FZ, SAGE, 28); [box(s, (FX+1.04, FY+.355*math.cos(t), FZ+.355*math.sin(t)), (.50, .03, .03), PAINT, shade(SAGE, .8)) for t in [2*math.pi*i/14 for i in range(14)]]; box(s, (FX+1.05, FY, .44), (.50, .56, .50), PAINT, CHARC, .02); cyl(s, (FX+.6, FY, FZ), (FX+.76, FY, FZ), .07, None, 14, PAINT, STEEL)
    label(s, (FX+.05, FY-.928, .105), F_S, 1.5, 'FLYWHEEL  9 MINUTES OF LIGHT', AMBERY, BLK, .065); box(s, (FX+1.05, FY-.40, 1.02), (.26, .10, .30), PAINT, CHARC, .01); hazard(s, FX-1.35, FY-1.42, FX+1.5, FY-1.31)
def wheel_(s):
    c = (.40, .43, .45); rev(s, [(-.14, .62), (-.14, .92), (.14, .92), (.14, .62), (-.14, .62)], 0, 0, c, 40); rev(s, [(-.03, .12), (-.03, .63), (.03, .63), (.03, .12)], 0, 0, shade(c, .7), 40); rev(s, [(-.66, 0), (-.66, .06), (-.17, .06), (-.17, .15), (.17, .15), (.17, .06), (.62, .06), (.62, 0)], 0, 0, STEEL, 20)
    for i in range(6): t = 2*math.pi*i/6; d = V((0, math.cos(t), math.sin(t))); [cyl(s, V((x, 0, 0))+d*.36, V((x+(.004 if x > 0 else -.004), 0, 0))+d*.36, .10, None, 16, PAINT, BLK) for x in (-.031, .031)]; obox(s, d*.921, EAST, V((0, -math.sin(t), math.cos(t))), d, .13, .05, .003, PAINT, (YEL, BLK)[i % 2]); [obox(s, V((x, 0, 0))+d*.77, d, V((0, -math.sin(t), math.cos(t))), V((k, 0, 0)), .10, .03, .003, PAINT, YEL) for x, k in ((-.14, -1), (.14, 1))]
def breakers(s, col):
    """starboard wall: the deck's breaker board, 96 switches and one with a warning"""
    m = side('E', -2.55, HX, HY); cbox(col, (-1.55, -.16, .7), (1.55, 0, 2.6), m); s.mat(m); box(s, (0, -.07, 1.68), (3.1, .14, 1.62), PAINT, CHARC, .012); box(s, (0, -.146, 2.38), (2.96, .012, .14), PAINT, AMBERY); text(s, 'DECK DISTRIBUTION', .10, (0, -.1535, 2.38), EAST, UP, PAINT, BLK, 1); k = random.Random(7)
    for j in range(4):
        z = 2.12-j*.32; box(s, (0, -.146, z), (2.96, .012, .26), PAINT, shade(SAND, 1.1))
        for i in range(24):
            x = -1.39+i*.121; o = (i*7+j*5) % 23 == 0; box(s, (x, -.158, z+.02), (.075, .022, .13), PAINT, BLK, .004); box(s, (x, -.180, z+(.045 if not o else -.005)), (.040, .028, .036), PAINT, (.72, .08, .05) if o else IVORY, .004); box(s, (x, -.1535, z-.085), (.09, .003, .03), PAINT, WHT)
    text(s, 'NOT THIS ONE', .042, (.915, -.1536, 1.02), EAST, UP, PAINT, (.7, .06, .04), 1); box(s, (0, -.146, 1.02), (2.96, .012, .18), PAINT, shade(SAND, 1.1)); text(s, 'NOT THIS ONE   >>', .06, (.80, -.1535, 1.02), EAST, UP, PAINT, (.7, .06, .04), 1); box(s, (1.30, -.17, 1.02), (.10, .05, .12), PAINT, (.72, .08, .05), .006); s.mat(M())
    display(s, 'power', (1.75, WALL_Y, 1.80), F_N, UP, .84, .84, 7); display(s, 'loop', (2.95, WALL_Y, 1.80), F_N, UP, 1.10, .84, 9); display(s, 'work', (-2.0, WALL_Y, 1.72), F_N, UP, .66, .66, 5)
    a, b = 1.25, 3.55; box(s, ((a+b)/2, WALL_Y+.24, .86), (b-a, .48, .05), PAINT, WALNUT, .01); solid(s, col, (a+.05, WALL_Y, 0), (b-.05, WALL_Y+.42, .83), PAINT, TEAL, .01); wall_clock(s, -1.15, HY, 2.42, 'MAINS TIME', 9, 12)
def battery(s, col):
    """back starboard corner: racks of cells joined with copper"""
    a, b, y0 = 1.75, 4.45, Y1-.62; cbox(col, (a, y0, 0), (b, Y1, 2.25)); [box(s, (x, y, 1.1), (.06, .06, 2.2), PAINT, AMBERY) for x in (a, b) for y in (y0+.03, Y1-.03)]
    for j, z in enumerate((.18, .84, 1.50)):
        box(s, ((a+b)/2, Y1-.31, z-.03), (b-a, .60, .06), PAINT, CHARC); n = 9
        for i in range(n):
            x = a+.18+i*(b-a-.36)/(n-1); box(s, (x, Y1-.32, z+.20), (.25, .46, .40), PAINT, (.15, .17, .19), .012); box(s, (x, Y1-.553, z+.15), (.19, .008, .16), PAINT, (TEAL, AMBERY, TEAL)[j]); box(s, (x, Y1-.559, z+.19), (.03, .006, .02), GREEN if (i+j*4) % 11 else RED); [cyl(s, (x+e*.06, Y1-.42, z+.40), (x+e*.06, Y1-.42, z+.45), .022, None, 10, PAINT, CU) for e in (-1, 1)]; i < n-1 and box(s, (x+.15, Y1-.42, z+.455), (.21, .05, .014), PAINT, CU)
    label(s, ((a+b)/2, y0, 2.18), F_S, 1.6, 'CELLS.  NO SPANNERS.', AMBERY, BLK, .08); s.mat(side('W', 3.2-.0, HX, HY)); s.mat(M())
def setting(s, kind):
    m = side('W', -1.05, HX, HY); L = 6*.86; x = -L/2+2.5*.86
    if kind != 'B': s.mat(m); front(s, x, -.66, 2); s.mat(M())
    if kind == 'A':
        helmet(s, 1.55, WALL_Y+.24, .886, YEL, .6); s.mat(M()); mugs(s, [(3.2, WALL_Y+.26, .886)], (TEAL,)); book(s, 2.5, WALL_Y+.25, .886, .2, TEAL); s.mat(M()); board(s, 2.1, WALL_Y+.22, .886, .3); s.mat(M()); cone(s, 1.35, 1.35)
    elif kind == 'B':
        s.mat(m); box(s, (x, -.655, 1.15), (.74, .012, 1.90), PAINT, (.03, .035, .04)); [cyl(s, (x+(q-1)*.2, -.665, .5), (x+(q-1)*.2, -.665, 2.0), .025, None, 10, PAINT, CU) for q in range(3)]; [insulator(s, x+(q-1)*.2, -.70, z, .16, .05) for q in range(3) for z in (.7, 1.3)]; s.mat(m @ T(x-.42, -.70, -1.75)); [box(s, p, q, PAINT, c) for p, q, c in (((.40, .02, 1.15), (.78, .03, 1.92), shade(TEAL, 1.45)),)]; s.mat(m @ T(x+.10, -1.62, .15)); box(s, (0, 0, .38), (.70, .62, .52), PAINT, TEAL, .015); box(s, (0, 0, .70), (.60, .52, .12), PAINT, CHARC, .01); [insulator(s, (q-1)*.2, .1, .76, .26, .06) for q in range(3)]; [cyl(s, (e*.28, f*.26, .06), (e*.28+.05, f*.26, .06), .06, None, 14, PAINT, BLK) for e in (-1, 1) for f in (-1, 1)]; label(s, (0, -.311, .42), EAST, .4, 'KITCHENS', AMBERY, BLK, .055); s.mat(M())
        X, Y = -2.6, -1.35; [cone(s, *p) for p in ((-2.05, -.3), (-2.05, -2.6))]; mach.chest(s, -1.95, -1.1, 0, .5) if False else None
        for i, (a, c) in enumerate(((.3, STEEL), (1.1, BRASS), (2.0, STEEL))): spanner(s, -1.75+.2*i, -1.2+.3*i, .012, a); s.mat(M())
        note(s, m @ M.Translation((x, -.69, 2.10)), ('NO TOAST', 'TILL NOON'), YEL, .40, .20, BLK, .06); mugs(s, [(1.6, WALL_Y+.26, .886)], (AMBERY,)); s.mat(M())
    else:
        X, Y = -.35, -1.55; quad(s, X-.95, Y-.75, X+.95, Y+.75, .010, CLOTH, (.70, .10, .08)); [quad(s, X-.95+i*.38, Y-.75, X-.95+i*.38+.19, Y+.75, .0115, CLOTH, (.80, .74, .62)) for i in range(5)]
        [quad(s, X-.95, Y-.75+i*.375, X+.95, Y-.75+i*.375+.17, .0125, CLOTH, (.78, .38, .30)) for i in range(4)]
        [pillow(s, X+a, Y+b, -.115, t, c, .21, math.pi/2) for a, b, t, c in ((-.8, .75, .3, AMBERY), (.85, .7, -.4, TEAL))]; mugs(s, [(X-.35, Y-.1, .014), (X+.42, Y-.25, .014)], (TEAL, AMBERY)); cyl(s, (X, Y+.15, .014), (X, Y+.15, .03), .16, .17, 24, PAINT, WHT); [extrude(s, [(X-.08+i*.07, Y+.10, .03), (X-.02+i*.07, Y+.10, .03), (X-.05+i*.07, Y+.10, .10)], (0, .10, 0), PAINT, (.66, .45, .20)) for i in range(3)]; stores.can(s, X+.1, Y-.42, .014, .28, .045, FORESTY, 14, True)
        for a, b, t in ((-.62, -.45, .9), (.72, .15, 2.6)): p = V((X+a, Y+b, .05)); d = V((math.cos(t), math.sin(t), .0)); cyl(s, p, p+d*.18, .022, None, 12, PAINT, YEL); cyl(s, p+d*.18, p+d*.24, .022, .040, 14, PAINT, BLK); cyl(s, p+d*.241, p+d*.243, .036, None, 14, BAY, OFF)
        lp = (X-.05, Y+.52); cyl(s, (*lp, .014), (*lp, .05), .09, None, 18, PAINT, TEAL); cyl(s, (*lp, .05), (*lp, .22), .065, None, 18, BAY, OFF); cyl(s, (*lp, .22), (*lp, .26), .09, .05, 18, PAINT, TEAL); note(s, side('S', -3.35, HX, HY) @ M.Translation((0, 0, 1.75)), ('SOMEBODY', 'TOUCHED', 'THIS ONE'), YEL, .60, .55, BLK, .09); cabin.cat(s, X+.45, Y+.35, .02)
FORESTY = (.08, .22, .14)
SPIN = [('Spin_X_75_Flywheel', wheel_, (FX, FY, FZ))]
LAMPS = [((-2.6, -1.6, 2.7), 1., 7, 'c'), ((-1.6, 1.8, 2.7), .9, 6.5, 'a'), ((2.4, 1.4, 2.7), .9, 7, 'c'), ((2.4, -3.0, 2.6), .8, 6, 'a')]
VIEWS = {'door': ((.2, -4.2, 1.7), (-.4, 3.2, 1.2), 13, 0), 'wheel': ((-.9, -2.3, 1.7), (3.5, .8, 1.0), 14, 0), 'left': ((1.4, -3.2, 1.7), (-3.9, .3, 1.2), 14, 1), 'dark': ((1.6, -3.8, 1.7), (-1.5, .2, .6), 15, 2), 'board': ((.9, .2, 1.6), (4.5, -3.2, 1.6), 15, 0)}
