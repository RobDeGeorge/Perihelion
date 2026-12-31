"""Laundry: a wall of fourteen washers and dryers with their drums turning, tubs, a steam press, a folding island and lines of washing overhead.
Room space as in coreroom.py, 9.3 x 6 m. Settings: A an ordinary day with the cat in the basket, B too much soap, C somebody washed a red sock."""
from coreroom import *
HX, HY = 4.65, 3.; WALL_Y = -HY+.06; Y1 = HY-.08
MINTY = (.52, .66, .60); NAVYB = (.07, .14, .24); CORAL = (.80, .27, .16); BUTTER = (.84, .70, .34); WHITEW = (.80, .81, .79); PINK = (.86, .42, .52); SKYB = (.30, .52, .68)
COLOUR = {'c': [.88, .95, 1], 'w': [1, .86, .66], 'p': [1, .70, .78]}
MX = [-3.90+i*.86 for i in range(7)]; MF = Y1-.74; Z2 = 1.12; ISL = (2.35, -.35)                                # machines, their front, upper row, island
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, HY, (.74, .77, .74), NAVYB, CORAL, (FLOOR, (.72, .78, .78)), SKIN, ((.60, .64, .62), CORAL, (.40, .46, .46)), ((-1.75, .09, SKYB), (-1.52, .07, CORAL), (1.70, .16, (.62, .64, .62))))
    checks(s); machines(s, col); tubs(s, col); press(s, col); island(s, col); linen(s, col); board_(s, col); lines(s)
def checks(s):
    [s.face([(x, y, .003), (x+.6, y, .003), (x+.6, y+.6, .003), (x, y+.6, .003)], PAINT, (.13, .24, .33)) for i in range(15) for j in range(7) if (i+j) % 2 == 0 for x, y in [(-4.5+i*.6, -2.2+j*.6)] if y+.6 < MF]
def machines(s, col):
    cbox(col, (MX[0]-.43, MF, 0), (MX[-1]+.43, Y1, 2.35)); a, b = MX[0]-.43, MX[-1]+.43; box(s, ((a+b)/2, MF+.40, .04), (b-a, .66, .08), PAINT, BLK); box(s, ((a+b)/2, MF+.36, 2.30), (b-a, .74, .10), PAINT, CORAL, .02); text(s, 'SHUT THE DOOR.  CHECK THE POCKETS.  THIS MEANS YOU.', .075, ((a+b)/2, MF-.0115, 2.30), F_S, UP, PAINT, WHT, 1)
    for j, z in enumerate((.08, Z2)):
        for i, x in enumerate(MX):
            c = WHITEW if j == 0 else (.62, .68, .68); box(s, (x, MF+.36, z+.52), (.83, .72, 1.02), PAINT, c, .018); f = MF-.001; o = V((x, f, z+.44)); torus(s, o, EAST, -UP, .285, .035, STEEL, 30, 8); torus(s, o-NORTH*.004, EAST, -UP, .325, .012, (CORAL, SKYB)[j], 30, 6)
            disc(s, o-NORTH*.004, EAST, UP, .285, PAINT, (.03, .035, .045), 30); box(s, o+V((.325, -.03, 0)), (.05, .06, .13), PAINT, STEEL, .01); box(s, (x, f-.006, z+.93), (.78, .012, .14), PAINT, NAVYB)
            cyl(s, (x+.25, f-.012, z+.93), (x+.25, f-.045, z+.93), .045, .04, 18, PAINT, WHITEW); box(s, (x+.25, f-.047, z+.955), (.008, .004, .03), PAINT, CORAL); [box(s, (x-.30+q*.055, f-.015, z+.93), (.035, .010, .022), (GREEN, BAY, RED)[(i+q+j) % 3] if (i*3+q+j) % 4 else PAINT, GREY) for q in range(4)]; text(s, f'{"WD"[j]}{i+1}', .075, (x+.02, f-.0135, z+.93), F_S, UP, PAINT, WHT, 1)
            s.shared([o+V((.262*math.cos(t)*q, -.012-.055*(1-q*q), .262*math.sin(t)*q)) for q in (1, .7, .35, .01) for t in [2*math.pi*u/22 for u in range(22)]], [(q*22+u, q*22+(u+1) % 22, (q+1)*22+(u+1) % 22, (q+1)*22+u) for q in range(3) for u in range(22)], GLASS, OFF)
            if j == 0: box(s, (x-.27, f-.010, z+.13), (.18, .016, .12), PAINT, GREY, .004)
def drum(i, wet):
    """clothes turning over behind the glass"""
    cs = [(CORAL, WHITEW, SKYB), (NAVYB, BUTTER, WHITEW), (MINTY, WHITEW, CORAL), (SKYB, NAVYB, WHITEW), (BUTTER, CORAL, NAVYB)][i % 5]
    def f(s):
        k = random.Random(i); disc(s, (0, 0, 0), EAST, UP, .27, PAINT, (.05, .055, .065), 26); [box(s, V((math.cos(t), 0, math.sin(t)))*.20+NORTH*-.004, (.04, .006, .04), PAINT, STEEL) for t in [q*math.pi/3 for q in range(6)]]
        for q in range(8): t = k.uniform(-2.9, -.1) if wet else k.uniform(0, 6.28); r = k.uniform(.06, .17); blob(s, (r*math.cos(t), -.010, r*math.sin(t)), (k.uniform(.06, .10), .022, k.uniform(.05, .08)), CLOTH, shade(k.choice(cs), k.uniform(.85, 1.15)), .8, 8)
    return f
SPIN = [(f'Spin_Z_{(16, 24, 11, 30, 19)[i % 5]}_Drum{i+1}{"WD"[j]}', drum(i+j*3, j == 0), (MX[i], MF-.007, (.08, Z2)[j]+.44)) for j, L in enumerate(((0, 2, 3, 5), (1, 4, 6))) for i in L]
def tubs(s, col):
    """two deep sinks with a wringer, port of the door"""
    a, b, f = -4.55, -2.35, WALL_Y+.62; cbox(col, (a, WALL_Y, 0), (b, f, .92)); box(s, ((a+b)/2, WALL_Y+.31, .40), (b-a, .60, .78), PAINT, MINTY, .01); [box(s, (a+.37+i*.74, f+.004, .42), (.68, .016, .68), PAINT, shade(MINTY, 1.15), .004) for i in range(3)]; [cyl(s, (a+.62+i*.74, f+.01, .5), (a+.62+i*.74, f+.04, .5), .018, None, 10, PAINT, BRASS) for i in range(3)]
    for i in (0, 1):
        x = a+.55+i*1.05; [box(s, p, q, PAINT, WHITEW, .01) for p, q in (((x-.43, WALL_Y+.31, .86), (.06, .60, .16)), ((x+.43, WALL_Y+.31, .86), (.06, .60, .16)), ((x, WALL_Y+.03, .86), (.86, .06, .16)), ((x, f-.02, .86), (.86, .06, .16)))]; s.face([(x-.40, WALL_Y+.06, .85), (x+.40, WALL_Y+.06, .85), (x+.40, f-.05, .85), (x-.40, f-.05, .85)], WATER); s.face([(x-.40, WALL_Y+.06, .80), (x+.40, WALL_Y+.06, .80), (x+.40, f-.05, .80), (x-.40, f-.05, .80)], PAINT, (.45, .52, .52))
        tube(s, [(x, WALL_Y+.02, 1.12), (x, WALL_Y+.14, 1.20), (x, WALL_Y+.26, 1.18), (x, WALL_Y+.28, 1.10)], .018, BRASS); [wheel(s, (x+e*.14, WALL_Y+.05, 1.16), NORTH, .045, (CORAL, SKYB)[e > 0]) for e in (-1, 1)]
    x = a+1.07; [box(s, (x, WALL_Y+.31+e*.24, 1.12), (.06, .05, .46), PAINT, CORAL) for e in (-1, 1)]; [cyl(s, (x, WALL_Y+.10, z), (x, WALL_Y+.52, z), .055, None, 16, PAINT, IVORY) for z in (1.10, 1.22)]; wheel(s, (x, f+.03, 1.16), NORTH, .13, CORAL)
    for i in range(6): bottle(s, a+.15+i*.16, WALL_Y+.10, 1.625, (.20, .24, .17, .24, .20, .22)[i], .05, (CORAL, SKYB, BUTTER, WHITEW, MINTY, NAVYB)[i], WHITEW)
    box(s, (a+.62, WALL_Y+.10, 1.61), (1.3, .20, .03), PAINT, WALNUT); label(s, (a+.55, WALL_Y, 2.05), F_N, .95, 'SOAP: ONE CUP', BUTTER, BLK, .075); display(s, 'jobs', (-1.55, WALL_Y, 1.72), F_N, UP, .62, .62, 6)
def press(s, col):
    """steam press by the port wall, and a rail of pressed uniforms"""
    x, y = -4.10, -.55; cbox(col, (x-.42, y-.65, 0), (x+.42, y+.65, 1.1)); box(s, (x, y, .42), (.60, .90, .84), PAINT, SKYB, .04); extrude(s, [(x-.34, y-.62, .88), (x+.34, y-.62, .88), (x+.40, y-.2, .88), (x+.40, y+.62, .88), (x-.40, y+.62, .88), (x-.40, y-.2, .88)], (0, 0, .09), CLOTH, IVORY)
    s.mat(T(x-.30, y, 0, .98) @ M.Rotation(-.75, 4, 'Y')); extrude(s, [(.0, -.60, .06), (.66, -.60, .06), (.74, -.2, .06), (.74, .60, .06), (.0, .60, .06)], (0, 0, .13), PAINT, STEEL); box(s, (.40, 0, .22), (.50, .70, .08), PAINT, CORAL, .03); tube(s, [(.74, -.28, .16), (.92, -.28, .20), (.92, .28, .20), (.74, .28, .16)], .018, BLK); s.mat(M())
    label(s, (x+.302, y, .55), F_E, .46, 'HOT', CORAL, WHT, .11); limb(s, [(x-.36, y+.3, .8), (-4.56, y+.3, 1.3), (-4.56, y+.3, 2.95)], .04, STEEL, CORAL)
    z = 2.02; cyl(s, (-4.18, .35, z), (-4.18, 1.95, z), .02, None, 10, PAINT, BRASS); [tube(s, [(-4.6, y_, z+.12), (-4.18, y_, z+.12), (-4.18, y_, z)], .016, BRASS) for y_ in (.40, 1.90)]; k = random.Random(3); cbox(col, (-4.55, .35, .8), (-3.92, 1.95, 2.0))
    for i in range(7): put(lambda q, c=(NAVYB, CORAL, NAVYB, BUTTER, NAVYB, MINTY, NAVYB)[i]: cabin.jacket(q, 0, 0, 0, c, k), s, None, T(-4.26, .50+i*.21, -.12, z-.05))
def island(s, col):
    x, y = ISL; cbox(col, (x-1.0, y-.48, 0), (x+1.0, y+.48, .92)); box(s, (x, y, .90), (2.06, 1.02, .05), PAINT, PLY, .012); box(s, (x, y, .44), (1.80, .80, .86), PAINT, NAVYB, .01); k = random.Random(5)
    for e in (-1, 1): [box(s, (x-.60+i*.60, y+e*.405, .46), (.55, .014, .72), PAINT, shade(NAVYB, 1.6), .004) for i in range(3)]; [cyl(s, (x-.60+i*.60, y+e*.41, .70), (x-.60+i*.60, y+e*.45, .70), .018, None, 10, PAINT, BRASS) for i in range(3)]
    [stack(s, x-.76+i*.38, y-.22, .926, .33, .40, n, c, k) for i, (n, c) in enumerate(((10, (WHITEW, IVORY)), (8, (SKYB,)), (11, (NAVYB, NAVYB, NAVYB, WHITEW))))]; [stack(s, x+.76-i*.38, y+.24, .926, .33, .36, n, c, k) for i, (n, c) in enumerate(((9, (MINTY,)), (6, (BUTTER, IVORY))))]
    [box(s, (x-.30+i*.40, y+.62, .30), (.30, .30, .60), PAINT, CORAL, .02) for i in ()]; board(s, x+.55, y-.25, .926, .3)
def linen(s, col):
    k = random.Random(8); C = (WHITEW, IVORY, SKYB, MINTY); f = on(stores.folded, C); shelf(s, col, side('E', .95, HX, HY), 3, (.10, .60, 1.10, 1.60), .46, NAVYB, PLY, ((on(stores.rolls, (SKYB, CORAL, BUTTER)), f, on(stores.bottles, (SKYB, WHITEW, CORAL))), (f, stores.pillows, f), (stores.pillows, f, f), (f, f, stores.loo_rolls)), k, 1.08, 2.15); label(s, (HX-.51, .95, 2.24), F_W, 1.4, 'CLEAN.  HANDS OFF.', NAVYB, WHT, .10)
def sock(s, x, z, c, stripe=None, k=1):
    y = .0; P = [(-.030, .10), (.030, .10), (.030, -.02), (.085*k if k > 0 else .030, -.05), (.080, -.095), (-.01, -.10), (-.032, -.05)] if k > 0 else [(-.030, .10), (.030, .10), (.032, -.05), (.01, -.10), (-.080, -.095), (-.085, -.05), (-.030, -.02)]
    extrude(s, [(x+a, -.026, z+b) for a, b in P], (0, -.012, 0), CLOTH, c); stripe and [box(s, (x, -.0385, z+.07-i*.035), (.060, .004, .014), CLOTH, stripe) for i in range(2)]; box(s, (x, -.036, z+.10), (.018, .02, .045), PAINT, BUTTER)
def board_(s, col):
    """starboard of the door: the wall of socks that lost their partners, and a bench"""
    s.mat(side('S', 2.55, HX, HY)); box(s, (0, -.010, 1.88), (2.1, .02, 1.14), PAINT, WALNUT); box(s, (0, -.014, 1.88), (2.0, .02, 1.04), CLOTH, (.45, .32, .18)); text(s, 'LOST SOCKS', .15, (-.28, -.026, 2.28), EAST, UP, PAINT, WHT, 2); text(s, 'SINCE LAUNCH: 4,116', .062, (.62, -.026, 2.28), EAST, UP, PAINT, BUTTER, 1); k = random.Random(2)
    for j, z in enumerate((2.05, 1.76, 1.47)): cyl(s, (-.98, -.03, z+.11), (.98, -.03, z+.11), .003, None, 4, PAINT, WHT); [sock(s, -.86+i*.215+k.uniform(-.02, .02), z, k.choice((CORAL, SKYB, NAVYB, MINTY, BUTTER, WHITEW, PINK)), k.choice((None, WHT, NAVYB, CORAL)), k.choice((-1, 1))) for i in range(9) if (i, j) != (5, 1)]
    text(s, '?', .16, (-.86+5*.215, -.026, 1.76), EAST, UP, PAINT, WHT, 2); s.mat(M()); solid(s, col, (1.55, WALL_Y+.04, .38), (3.55, WALL_Y+.44, .45), PAINT, PLY, .01); [solid(s, None, (x-.03, WALL_Y+.08, 0), (x+.03, WALL_Y+.40, .38), PAINT, NAVYB) for x in (1.75, 3.35)]; [basket(s, x, WALL_Y+.24, .01, c=c) for x, c in ((2.15, SKYB), (2.90, CORAL))]
    cone(s, 4.25, -2.5); wall_clock(s, 1.02, HY, 2.42)
def sheet_(s, x, y0, y1, z, drop, c, ph=0.):
    """washing pegged on a line across the room"""
    f = lambda u, v: V((x+.035*math.sin(9*u+ph)*v+.02*math.sin(4*u+ph), lerp(y0, y1, u), z-.10*math.sin(math.pi*0)-drop*v)); cloth(s, f, 14, 5, c); [box(s, (x, y_, z+.005), (.03, .016, .07), PAINT, BUTTER) for y_ in (y0+.04, (y0+y1)/2, y1-.04)]
def lines(s):
    for x in (-2.55, -1.35, 1.1, 2.4, 3.6): cyl(s, (x, -2.1, 2.92), (x, 2.05, 2.92), .005, None, 5, PAINT, WHT, False); [cyl(s, (x, y, 2.92), (x, y, 3.3), .010, None, 6, PAINT, BRASS) for y in (-2.08, 2.03)]
def pegs(s, pink):
    C = (PINK, shade(PINK, 1.12), shade(PINK, .85), PINK) if pink else (WHITEW, SKYB, WHITEW, BUTTER)
    for i, (x, a, b, d) in enumerate(((-2.55, -1.6, -.2, .62), (-2.55, .1, 1.4, .60), (-1.35, -.9, .2, .55), (-1.35, .5, 1.7, .66), (1.1, -.2, 1.4, .62), (2.4, .7, 1.8, .60), (3.6, -1.7, -.4, .62), (3.6, .0, 1.3, .52))): sheet_(s, x, a, b, 2.92, d, C[i % 4], i)
def setting(s, kind):
    k = random.Random(ord(kind)); a = lambda i: MX[i]
    pegs(s, kind == 'C'); C = (PINK, shade(PINK, .85), shade(PINK, 1.1)) if kind == 'C' else (WHITEW, SKYB, CORAL, NAVYB, BUTTER)
    [(basket(s, x, y, 0, c=c), heap(s, x, y, .16, .24, C, k)) for x, y, c in ((-2.9, .15, WHITEW), (-.35, .85, BUTTER))]
    if kind == 'A':
        basket(s, 3.05, -.45, .926, .50, .40, .16, MINTY); blob(s, (3.05, -.45, .965), (.20, .15, .03), CLOTH, WHITEW, .8, 12); cabin.cat(s, 3.05, -.45, .985); note(s, side('N', 3.35, HX, HY) @ M.Translation((0, 0, 1.70)), ('DO NOT', 'WASH', 'THE CAT', 'AGAIN'), BUTTER, .42, .50, BLK, .085); mugs(s, [(1.55, -.68, .926)], (CORAL,))
        book(s, 1.9, WALL_Y+.24, .452, .4, NAVYB)
    elif kind == 'B':
        F = (.88, .92, .94)
        for i in range(120):
            t = k.random(); x = k.gauss(a(3), .9+.5*t); y = MF-.05-abs(k.gauss(0, .85)); r = k.uniform(.10, .30)*max(.35, 1-abs(x-a(3))/3.2)
            if -4.3 < x < 1.5 and y > -1.3: lob(s, (x, y, r*.45), (r, r, r*.75), PAINT, shade(F, k.uniform(.94, 1.04)), 9, 5)
        for i in range(46): r = k.uniform(.07, .17); z = k.uniform(.35, .85); lob(s, (a(3)+k.gauss(0, .22), MF-.06-k.uniform(0, .30)*(1-z*.7), z), (r, r, r*.85), PAINT, F, 9, 5)
        [duck(s, x, y, z, q, 1.5) for x, y, z, q in ((-.9, .55, .30, .8), (-2.0, .75, .26, -.7), (-1.3, .05, .16, 2.6))]; [lob(s, (k.uniform(-2.6, .8), k.uniform(-.8, 1.7), k.uniform(1.0, 2.1)), (.05*q,)*3, GLASS, OFF, 10, 6) for q in (1, .7, 1.3, .5, .9, 1.1, .6, 1.)]
        note(s, side('N', 3.35, HX, HY) @ M.Translation((0, 0, 1.70)), ('ONE', 'CUP.', 'NOT ONE', 'BOX.'), BUTTER, .42, .50, BLK, .10); s.mat(T(.95, -1.65, .5)); box(s, (0, 0, .16), (.34, .20, .44), PAINT, CORAL); s.mat(M())
    else:
        s.mat(side('N', 3.35, HX, HY)); box(s, (0, -.012, 1.75), (1.35, .02, .80), PAINT, WHT); text(s, 'WHO PUT A RED SOCK', .10, (0, -.0235, 1.97), EAST, UP, PAINT, CORAL, 1); text(s, 'IN WITH THE UNIFORMS', .092, (0, -.0235, 1.81), EAST, UP, PAINT, CORAL, 1); text(s, 'Parade is at nine.', .070, (0, -.0235, 1.62), EAST, UP, PAINT, BLK, 1); text(s, '(sorry. it was the captain)', .055, (0, -.0235, 1.47), EAST, UP, PAINT, NAVYB, 1); sock(s, .56, 1.60, (.75, .03, .03), None, 1); s.mat(M())
        [stack(s, ISL[0]+.46+i*.36, ISL[1]-.22, .926, .31, .38, 7+i*3, (PINK, shade(PINK, .85)), k) for i in (0, 1)]; [put(lambda q: cabin.jacket(q, 0, 0, 0, shade(PINK, .8+.1*i), k), s, None, T(4.10-.5*i, WALL_Y+.02, 0, 1.95)) for i in (0,)]
LAMPS = [((-3.9, -.7, 2.75), .5, 7, 'c'), ((-.3, 2.1, 2.7), .7, 6.5, 'c'), ((.1, -1.5, 2.75), .8, 6.5, 'w'), ((3.0, -.1, 2.75), .8, 6.5, 'w')]
VIEWS = {'socks': ((1.9, -.9, 1.7), (2.6, -2.9, 1.7), 20, 0), 'door': ((.3, -2.75, 1.7), (-.9, 2.4, 1.15), 13, 0), 'right': ((-3.2, .7, 1.7), (3.6, -1.6, 1.2), 14, 0), 'foam': ((2.6, -1.9, 1.75), (-1.6, 1.8, .8), 15, 1), 'pink': ((-2.9, -1.2, 1.7), (3.4, 1.6, 1.4), 14, 2), 'left': ((1.0, .8, 1.7), (-4.4, -1.4, 1.1), 14, 0)}
