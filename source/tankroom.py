"""Tank room: the deck's water in four tall tanks with a walkway between them, a header of valves, a filter skid and one tank with a window in it.
Room space as in coreroom.py, 14.1 x 12 m. Settings: A steady, B a leak and every bucket on the deck, C somebody has put goldfish in the drinking water."""
from coreroom import *
HX, HY = 7.05, 6.; WALL_Y = -HY+.06; Y1 = HY-.08
AQUA = (.08, .34, .40); DEEP = (.04, .15, .22); SHELL = (.72, .75, .72); CORAL = (.82, .30, .14); RUBBERY = (.10, .11, .12); ALU = (.50, .54, .56); MUST_ = (.80, .54, .10)
COLOUR = {'c': [.80, .95, 1], 'w': [1, .88, .68], 'b': [.30, .80, 1]}
TX, TY_ = 3.55, (-1.35, 2.95); R = 1.55; TOP = 2.55
SIGN = 5.35
def configure(i):
    """the room beside stairs T (notch.py)"""
    global SIGN; SIGN = 4.1
def room(s, col):
    s.fine = (.9, 1.4); shell(s, col, HX, HY, (.62, .68, .67), DEEP, CORAL, (FLOOR, (.56, .66, .68)), SKIN, ((.44, .50, .51), DEEP, RUBBERY), (), 2.7)
    tanks(s, col); aisle(s, col); header(s, col); skid(s, col); wall_(s, col)
def ladder(s, col, x, y, a, h):
    m = T(x, y, a); s.mat(m); [cyl(s, (e*.20, 0, .02), (e*.20, 0, h), .018, None, 8, PAINT, MUST_, False) for e in (-1, 1)]; [cyl(s, (-.20, 0, .28+i*.28), (.20, 0, .28+i*.28), .013, None, 6, PAINT, MUST_, False) for i in range(int((h-.3)/.28)+1)]; [cyl(s, (e*.20, 0, z), (e*.20, .16, z), .012, None, 6, PAINT, STEEL, False) for e in (-1, 1) for z in (.6, h-.3)]; s.mat(M())
def tanks(s, col):
    for i, (x, y) in enumerate(((-TX, TY_[0]), (TX, TY_[0]), (-TX, TY_[1]), (TX, TY_[1]))):
        k = 1 if x < 0 else -1; q = R*.72; cbox(col, (x-q, y-R, 0), (x+q, y+R, 3)); cbox(col, (x-R, y-q, 0), (x+R, y+q, 3)); cyl(s, (x, y, 0), (x, y, .16), R+.10, None, 48, PAINT, RUBBERY)
        if i == 1:                                                              # the one with a window: a slot of glass towards the aisle
            n = 48; t0 = math.pi; h = .42; f = lambda t, r, z: V((x+r*math.cos(t), y+r*math.sin(t), z)); A = [t0-h+(2*math.pi)*j/n for j in range(n+1)]
            for t, u in zip(A, A[1:]):
                mid = (t+u)/2; inw = abs(((mid-t0+math.pi) % (2*math.pi))-math.pi) < h
                for z0, z1 in ((.16, .62), (.62, 2.02), (2.02, TOP)):
                    if inw and z0 == .62: s.face([f(t, R-.02, z0), f(u, R-.02, z0), f(u, R-.02, z1), f(t, R-.02, z1)], GLASS, OFF); s.face([f(t, R-.62, z0), f(u, R-.62, z0), f(u, R-.62, z1), f(t, R-.62, z1)], PAINT, (.05, .28, .34)); s.face([f(t, R-.62, .63), f(t, R, .63), f(u, R, .63), f(u, R-.62, .63)], PAINT, MUST_ if False else (.55, .47, .32)); s.face([f(t, R-.62, 1.90), f(u, R-.62, 1.90), f(u, R-.02, 1.90), f(t, R-.02, 1.90)], WATER); s.face([f(t, R-.62, 2.01), f(u, R-.62, 2.01), f(u, R, 2.01), f(t, R, 2.01)], BAY)
                    else: s.face([f(t, R, z0), f(u, R, z0), f(u, R, z1), f(t, R, z1)], PAINT, SHELL)
            for e in (-1, 1): t = t0+e*h; p = [f(t, R, .62), f(t, R-.62, .62), f(t, R-.62, 2.02), f(t, R, 2.02)]; s.face(p if e < 0 else p[::-1], PAINT, (.04, .22, .28)); cyl(s, f(t, R+.01, .56), f(t, R+.01, 2.08), .05, None, 10, PAINT, CORAL)
            [tube(s, [f(t0-h+2*h*j/10, R+.01, z) for j in range(11)], .05, CORAL, 8) for z in (.60, 2.04)]
        else: cyl(s, (x, y, .16), (x, y, TOP), R, None, 48, PAINT, SHELL, False)
        cyl(s, (x, y, TOP), (x, y, TOP+.34), R, .55, 48, PAINT, SHELL); cyl(s, (x, y, TOP+.34), (x, y, TOP+.40), .42, None, 24, PAINT, CORAL); [cyl(s, (x, y, z), (x, y, z+.07), R+.018, None, 48, PAINT, AQUA, False) for z in ((.30, 2.30) if i != 1 else (.30, 2.44))]; i != 1 and cyl(s, (x, y, 1.05), (x, y, 1.45), R+.006, None, 48, PAINT, AQUA, False)
        s.mat(T(x+k*(R+.01), y, k*math.pi/2)); i != 1 and (text(s, str(i+1), .62, (.55, .19, 1.76) if False else (0, -.012, 1.86), EAST, UP, PAINT, DEEP, 2), text(s, '18,000 L', .15, (0, -.016, 1.25), EAST, UP, PAINT, WHT, 1)); i == 1 and (box(s, (0, -.03, 2.24), (.36, .10, .32), PAINT, WHT, .01), text(s, '2', .24, (0, -.0815, 2.24), EAST, UP, PAINT, DEEP, 2)); s.mat(M())
        t = (0 if k > 0 else math.pi)+k*.62; p = V((x+(R+.10)*math.cos(t), y+(R+.10)*math.sin(t), 0)); [cyl(s, (p.x, p.y, z), (p.x-.12*math.cos(t), p.y-.12*math.sin(t), z), .02, None, 8, PAINT, STEEL) for z in (.36, 2.16)]; cyl(s, (p.x, p.y, .34), (p.x, p.y, .34+1.84*(.82, .7, .55, .9)[i]), .028, None, 12, PAINT, (.12, .60, .80)); cyl(s, (p.x, p.y, .34), (p.x, p.y, 2.18), .034, None, 12, GLASS, OFF, False)      # sight glass
        ladder(s, col, x, y-(R+.20) if y < 0 else y+(R+.20), 0 if y < 0 else math.pi, 2.6)
        pipe(s, [(x-k*.0, y, TOP+.4), (x, y, 3.02), (0+(-k)*.28, y, 3.02)], .10, AQUA); flange(s, (x-(-k)*-1.0, y, 3.02), EAST, .16, ALU); pipe(s, [(x+k*(R-.06), y-.55*0-.95, .42) if False else (x+k*(math.sqrt(R*R-.95**2)-.03), y-.95, .42), (0+(-k)*1.38, y-.95, .42), (0+(-k)*1.38, y-.95, .05)], .09, AQUA); wheel(s, (x+k*(math.sqrt(R*R-.95**2)+.30), y-.95, .64), UP, .15, CORAL); cyl(s, (x+k*(math.sqrt(R*R-.95**2)+.30), y-.95, .42), (x+k*(math.sqrt(R*R-.95**2)+.30), y-.95, .64), .03, None, 8, PAINT, STEEL)
def aisle(s, col):
    """grating down the middle with rails and hazard edges; the twin mains run under the ceiling"""
    quad(s, -1.22, -4.6, 1.22, 5.0, .004, PAINT, (.09, .16, .19)); [quad(s, x, -4.6, x+.06, 5.0, .006, PAINT, MUST_) for x in (-1.22, 1.16)]; [quad(s, -1.1, -4.5+i*.24, 1.1, -4.47+i*.24, .0055, PAINT, (.15, .24, .27)) for i in range(40)]
    [cyl(s, (x, -5.9, 3.02), (x, 5.9, 3.02), .15, None, 20, PAINT, AQUA, False) for x in (-.28, .28)]; [flange(s, (x, y, 3.02), NORTH, .22, ALU) for x in (-.28, .28) for y in (-3.6, .8, 4.6)]; [box(s, (0, y, 3.16), (1.1, .08, .06), PAINT, RUBBERY) for y in (-4.6, -.2, 3.6)]; [text(s, 'DRINKING  >', .13, (-.4335, y, 3.02), WEST.cross(UP), UP, PAINT, WHT, 1) for y in ()]
def header(s, col):
    """back wall: a manifold with six hand wheels and gauges"""
    a, b = -4.6, 1.5; y = Y1-.30; cbox(col, (a, y-.35, 0), (b, Y1, 2.3)); [cyl(s, (a, y, z), (b, y, z), r, None, 20, PAINT, c) for z, r, c in ((.75, .16, AQUA), (1.95, .13, SHELL))]; [cyl(s, (x, y, z), (x+.05, y, z), r, None, 20, PAINT, ALU) for z, r in ((.75, .22), (1.95, .19)) for x in (a-.02, b-.03)]
    for i in range(6):
        x = a+.5+i*1.02; c = (AQUA, CORAL, AQUA, AQUA, MUST_, AQUA)[i]; cyl(s, (x, y, .75), (x, y, 1.95), .08, None, 14, PAINT, SHELL); [cyl(s, (x, y, z), (x, y, z+.05), .13, None, 14, PAINT, ALU) for z in (1.02, 1.56)]; cyl(s, (x, y, 1.07), (x, y, 1.56), .11, None, 14, PAINT, c); i != 4 and (cyl(s, (x, y-.10, 1.32), (x, y-.26, 1.32), .022, None, 8, PAINT, STEEL), wheel(s, (x, y-.27, 1.32), SOUTH, .19, c)); gauge(s, (x+.24, y-.14, 1.95), F_S, UP, .085, (.5, .6, .45, .55, .3, .5)[i]); cyl(s, (x+.24, y-.12, 1.95), (x+.24, y-.13, 1.95), .02, None, 6, PAINT, STEEL); label(s, (x, y-.165, .75), F_S, .62, ('CABINS', 'GALLEY', 'GARDENS', 'MEDBAY', 'FIRE', 'LAUNDRY')[i], WHT, BLK, .075)
    [box(s, (x, Y1-.14, z), (.07, .30, .07), PAINT, RUBBERY) for x in (a+.1, (a+b)/2, b-.1) for z in (.56, 1.80)]; [pipe(s, [(x, y, .75), (x, y, .02)], .10, AQUA) for x in (a+.1, b-.1)]; pipe(s, [(-.28, 5.4, 3.02), (-.28, y, 3.02) if False else (-.28, y, 2.98), (-.28, y, 1.95)], .10, SHELL)
def skid(s, col):
    """back starboard corner: three sand filters and the ultraviolet tube, on a frame"""
    a = 2.35; y = Y1-.52; box(s, (a+1.7, y, .07), (3.7, .92, .14), PAINT, MUST_, .01); cbox(col, (a-.15, y-.46, 0), (a+3.55, Y1, 1.75))
    for i in range(3): x = a+.35+i*.92; blob(s, (x, y, .86), (.40, .40, .60), PAINT, CORAL if i == 1 else AQUA, .72, 26); cyl(s, (x, y, 1.44), (x, y, 1.62), .09, None, 14, PAINT, RUBBERY); [cyl(s, (x+.24*math.cos(t), y+.24*math.sin(t), .12), (x+.24*math.cos(t), y+.24*math.sin(t), .42), .03, None, 8, PAINT, STEEL) for t in (.8, 2.4, 3.9, 5.5)]; text(s, ('SAND', 'COAL', 'SAND')[i], .11, (x, y-.408, .90), F_S, UP, PAINT, WHT, 1); i < 2 and pipe(s, [(x+.08, y, 1.56), (x+.84, y, 1.56)], .05, SHELL); gauge(s, (x, y-.11, 1.55), F_S, UP, .07, .5)
    x = a+3.05; cyl(s, (x, y-.1, .35), (x, y-.1, 1.62), .085, None, 18, BAY, OFF); cyl(s, (x, y-.1, .35), (x, y-.1, 1.62), .13, None, 18, GLASS, OFF, False); [cyl(s, (x, y-.1, z), (x, y-.1, z+.16), .16, None, 20, PAINT, RUBBERY) for z in (.19, 1.60)]; label(s, (x, y-.262, 1.68), F_S, .30, 'UV', WHT, BLK, .08); pipe(s, [(a+2.27, y, 1.56), (x, y, 1.56), (x, y-.02, 1.62)], .05, SHELL)
def wall_(s, col):
    y = WALL_Y; display(s, 'water', (1.72, y, 1.72), F_N, UP, 1.0, .84, 8); display(s, 'plant', (2.72, y, 1.72), F_N, UP, .70, .70, 6); a, b = 1.15, 3.35; solid(s, col, (a, y, 0), (b, y+.52, .84), PAINT, DEEP, .012); box(s, ((a+b)/2, y+.28, .86), (b-a+.06, .62, .04), PAINT, ALU, .01); [keys(s, (a+.55+i*1.0, y+.30, .882), WEST, NORTH, .50, .18, 9, 3, .4) for i in range(2)]; [box(s, (a+.55+i*1.1, y+.524, .44), (1.0, .012, .68), PAINT, shade(DEEP, 1.7), .004) for i in range(2)]
    # tasting bar: a tap for every tank
    a, b = -4.3, -1.75; solid(s, col, (a, y, 0), (b, y+.50, .92), PAINT, WALNUT, .012); box(s, ((a+b)/2, y+.27, .94), (b-a+.06, .60, .045), PAINT, SHELL, .01); box(s, ((a+b)/2, y+.012, 1.45), (b-a, .024, .72), PAINT, AQUA); text(s, 'TASTE TEST', .15, ((a+b)/2, y+.0255, 1.70), F_N, UP, PAINT, WHT, 2)
    for i in range(4): x = b-.38-i*.60; cyl(s, (x, y+.02, 1.36), (x, y+.17, 1.36), .022, None, 10, PAINT, BRASS); pipe(s, [(x, y+.17, 1.36), (x, y+.23, 1.36), (x, y+.23, 1.25)], .018, BRASS); cyl(s, (x, y+.12, 1.38), (x, y+.12, 1.44), .012, None, 6, PAINT, BRASS); box(s, (x, y+.12, 1.45), (.10, .025, .025), PAINT, (AQUA, CORAL, MUST_, SHELL)[i], .005); text(s, f'TANK {i+1}', .055, (x, y+.0255, 1.52), F_N, UP, PAINT, WHT, 1); cyl(s, (x+.1, y+.38, .963), (x+.1, y+.38, 1.07), .032, .036, 14, GLASS, OFF, False); cyl(s, (x+.1, y+.38, .966), (x+.1, y+.38, 1.02), .030, None, 14, PAINT, (.30, .55, .62))
    wall_clock(s, -1.15, HY, 2.42, 'BATH TIME', 7, 30); s.mat(side('S', SIGN, HX, HY)); box(s, (0, -.012, 1.80), (2.0, .022, .90), PAINT, WHT); [text(s, t, q, (0, -.0245, z), EAST, UP, PAINT, c, 1) for t, q, z, c in (('THIS WATER HAS BEEN DRUNK', .092, 2.05, DEEP), ('4,116 TIMES.', .15, 1.84, CORAL), ('IT IS FINE. IT IS VERY CLEAN.', .080, 1.60, DEEP))]; s.mat(M()); cbox(col, (0, 0, 0), (0, 0, 0)) if False else None
    for x in (-.30, .30): cyl(s, (x, y, 2.74), (x, y+.045, 2.74), .13, None, 24, PAINT, CORAL); cyl(s, (x, y+.045, 2.74), (x, y+.048, 2.74), .11, None, 24, PAINT, WHT); [box(s, (x+.09*math.cos(t), y+.049, 2.74+.09*math.sin(t)), (.012, .003, .012), PAINT, BLK) for t in [2*math.pi*i/10 for i in range(10)]]
def fish(c, r=1.):
    """drawn swimming a circle round the middle of its node"""
    def f(s):
        for a, q, z, k in c:
            p = V((q*math.cos(a), q*math.sin(a), z)); s.mat(M.Translation(p) @ M.Rotation(a+(math.pi/2 if r > 0 else -math.pi/2), 4, 'Z')); lob(s, (0, 0, 0), (.070, .022, .038), PAINT, k, 10, 6); s.face([(-.055, 0, 0), (-.125, .012, .042), (-.105, 0, 0), (-.125, .012, -.042)], CLOTH, k); s.face([(-.055, 0, 0), (-.125, .012, .042), (-.105, 0, 0), (-.125, .012, -.042)][::-1], CLOTH, k); [blob(s, (.045, e*.017, .010), (.007, .005, .007), PAINT, BLK, 1, 6) for e in (-1, 1)]; s.mat(M())
    return f
def setting(s, kind):
    k = random.Random(ord(kind)); x4 = -4.6+.5+4*1.02; y = Y1-.30
    kind != 'B' and (cyl(s, (x4, y-.10, 1.32), (x4, y-.26, 1.32), .022, None, 8, PAINT, STEEL), wheel(s, (x4, y-.27, 1.32), SOUTH, .19, MUST_))
    if kind != 'C':
        cx, cy = TX-R+.36, TY_[0]; [tube(s, [(cx+dx, cy+dy, .63), (cx+dx+.03, cy+dy+.02, .85+h*.3), (cx+dx-.02, cy+dy-.02, .85+h*.7), (cx+dx+.02, cy+dy, .85+h)], .012, (.12, .42, .20), 5) for dx, dy, h in ((-.1, .38, .5), (-.05, .44, .3), (.05, -.40, .6), (.0, -.45, .35))]
    if kind == 'A': mugs(s, [(3.0, WALL_Y+.40, .882)], (CORAL,)); board(s, 1.9, WALL_Y+.33, .882, .2); s.mat(M()); cone(s, .95, 4.4); note(s, (T(5.11, -4.6, -math.pi/2) if SIGN < 5 else side('E', -4.6, HX, HY)) @ M.Translation((0, 0, 1.6)), ('LAST DIP:', '3.41 M', 'ALL GOOD'), PAPER, .40, .36)
    elif kind == 'B':
        px, py = x4, y-.75; out = [(px+(.95+.22*math.sin(3*t)+.12*math.sin(5*t+1))*math.cos(t)*1.35, py-.35+(.75+.15*math.sin(4*t))*math.sin(t)) for t in [2*math.pi*i/40 for i in range(40)]]; s.face([(a, min(b, y-.1), .009) for a, b in out], WATER)
        for i in range(9): t = .9*i/9; p = V((x4, y-.12-t*1.05, 1.32+.35*t-1.9*t*t)); q = V((x4, y-.12-(t+.1)*1.05, 1.32+.35*(t+.1)-1.9*(t+.1)**2)); q.z > .02 and cyl(s, p, q, .035+.02*i/9, .035+.02*(i+1)/9, 10, GLASS, OFF, False); q.z > .02 and cyl(s, p, q, .015, None, 6, PAINT, (.55, .75, .80), False)
        [(bucket(s, a, b, 0, c), s.mat(M())) for a, b, c in ((x4-.75, y-.95, CORAL), (x4+.7, y-.8, AQUA), (x4-.1, y-1.5, MUST_), (x4-1.4, y-1.2, SHELL))]; [cone(s, *p) for p in ((-1.9, 3.2), (.95, 3.4))]; blob(s, (x4-.05, y-.02, 1.52), (.16, .16, .10), CLOTH, SHELL, .8, 14); duck(s, px+.3, py-.25, .0, 1.1, 1.3); s.mat(M()); [stores.boots_(At(s, T(-1.15, 4.0, .3)), .27, .3, .3, k, (MUST_,))]; s.mat(M()); wheel(s, (x4+.55, y-1.55, .03), UP, .19, MUST_)
        note(s, side('N', x4, HX, HY) @ M.Translation((.62, 0, 2.55)), ('I ONLY', 'TOUCHED IT'), MUST_, .36, .24)
    else:
        cx, cy = TX-R+.34, TY_[0]; lob(s, (cx, cy+.30, .70), (.16, .14, .10), PAINT, (.45, .42, .36), 10, 6); [box(s, (cx+.02, cy-.28+e*.09, .78), (.05, .05, .30), PAINT, CORAL) for e in (-1, 1)]; box(s, (cx+.02, cy-.28, .94), (.07, .30, .05), PAINT, CORAL); [cyl(s, (cx+.02, cy-.28+e*.09, .93), (cx+.02, cy-.28+e*.09, 1.04), .045, .005, 8, PAINT, MUST_) for e in (-1, 1)]; [lob(s, (cx+k.uniform(-.12, .1), cy+.30+k.uniform(-.05, .05), .85+i*.12), (.012*q,)*3, PAINT, WHT, 6, 4) for i, q in enumerate((1, .7, 1.2, .8, 1, .6, 1.1, .9))]
        [tube(s, [(cx+dx, cy+dy, .63), (cx+dx+.03, cy+dy+.02, .85+h*.3), (cx+dx-.02, cy+dy-.02, .85+h*.7), (cx+dx+.02, cy+dy, .85+h)], .014, c, 5) for dx, dy, h, c in ((-.1, .44, .7, (.12, .42, .20)), (.05, .48, .4, (.50, .16, .10)), (.05, -.46, .75, (.12, .42, .20)), (.0, -.5, .45, (.12, .42, .20)))]
        [fish([(a, .0+q, z, c)])(s) or None for a, q, z, c in ()]; [put(fish([(0, 0, 0, c)]), s, None, T(cx+a, cy+b, r, z)) for a, b, z, r, c in ((-.05, .1, 1.25, .4, (.90, .35, .05)), (.02, -.12, 1.55, 2.4, (.90, .35, .05)), (-.08, -.05, 1.05, 3.5, (.86, .60, .10)), (.05, .22, 1.70, 5.0, (.85, .80, .72)), (.0, -.30, 1.32, 1.6, (.90, .28, .04)))]
        note(s, T(TX-R-.012, TY_[0]+.92, -math.pi/2, 1.55), ('PLEASE', 'DO NOT', 'BOIL', 'TANK 2'), MUST_, .30, .36); s.mat(M()); [cyl(s, (.55, -1.0+i*.75, 0), (.55, -1.0+i*.75, .42), .17, .15, 16, PAINT, (AQUA, CORAL)[i % 2]) for i in range(-1, 2)]; mugs(s, [(.55, -1.75, .42)], (MUST_,))
def meter(s): box(s, (0, 0, .045), (.010, .006, .13), PAINT, (.7, .1, .05)); cyl(s, (0, -.004, 0), (0, .006, 0), .014, None, 8, PAINT, BLK)
SPIN = [('Spin_Z_21_FlowMeter1', meter, (-.30, WALL_Y+.052, 2.74)), ('Spin_Z_34_FlowMeter2', meter, (.30, WALL_Y+.052, 2.74))]
LAMPS = [((0, -3.6, 2.6), 1., 7, 'c'), ((0, 2.2, 2.6), 1., 7, 'c'), ((-3.4, 5.0, 2.6), .8, 6, 'w'), ((5.4, -4.7, 2.6), .8, 6, 'w'), ((2.35, -1.35, 1.75), .6, 2.6, 'b'), ((-5.2, -4.6, 2.5), .8, 6, 'c')]
VIEWS = {'door': ((.0, -5.6, 1.7), (.3, 3.0, 1.2), 13, 0), 'back': ((1.9, 1.0 if False else 4.6, 1.7), (-3.6, 5.6, 1.2), 13, 1), 'fish': ((-.9, -2.6, 1.6), (2.4, -1.2, 1.3), 18, 2), 'desk': ((.6, -.4, 1.7), (3.0, -5.9, 1.3), 14, 0), 'taps': ((-.2, -3.6, 1.65), (-3.4, -5.9, 1.2), 15, 0)}
