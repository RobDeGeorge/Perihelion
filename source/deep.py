"""Deep store: long-term storage. Tall racking down both sides, a lift truck, shrink-wrapped pallets, the records office's boxes, and one crate nobody will discuss.
Room space as in coreroom.py, 14.1 x 12 m. Settings: A quiet, B an avalanche of boxes with the truck in the middle of it, C the special crate has been opened."""
from coreroom import *
HX, HY = 7.05, 6.; WALL_Y = -HY+.06; Y1 = HY-.08
RUST = (.62, .24, .08); OLIVE = (.28, .30, .14); COALY = (.10, .11, .12); ORANGE = (.84, .34, .05); DUST = (.50, .48, .42); PLUMY = (.24, .12, .20); FILM = (.62, .70, .74)
COLOUR = {'w': [1, .84, .60], 'c': [.82, .92, 1], 'g': [.40, 1, .60]}
RACK_X = (-5.95, 5.95); LV = (.14, 1.18, 2.20); BAY_ = 2.42; Y0R = -4.55; SX, SY = 0., 4.55                         # racking, special crate
def room(s, col):
    s.fine = (.9, 1.4); shell(s, col, HX, HY, DUST, OLIVE, ORANGE, (FLOOR, (.52, .52, .50)), SKIN, ((.36, .35, .30), OLIVE, COALY), ((-5.2, .10, RUST), (4.9, .07, OLIVE)), 2.7)
    racks(s, col); blocks(s, col); truck(s, col); files(s, col); special(s, col); entry(s, col); paint(s)
def load(s, kind, k):
    """what stands on one pallet place: 1.1 wide, .95 deep, front at -y, up to .82 high"""
    if kind == 'cartons':
        c = shade(CARD, k.uniform(.85, 1.2))
        for z in (.0, .27, .54):
            for i in range(3): e = k.uniform(-.012, .012); box(s, ((i-1)*.36+e, e, z+.133), (.35, .86, .262), PAINT, shade(c, k.uniform(.9, 1.12))); box(s, ((i-1)*.36+e, e-.4315, z+.133), (.05, .002, .262), PAINT, shade(c, 1.45)); i == k.randrange(3) and text(s, k.choice(('SOCKS', 'FORKS', 'BEANS', 'LAMPS', 'PARTS', 'SOAP', 'WIGS')), .065, ((i-1)*.36+.10, -.4335+e, z+.16), F_S, UP, PAINT, BLK, 1)
    elif kind == 'crate': crate_(s, 0, 0, 0, 0, 1.0, .84, k.uniform(.55, .78), shade(PLY, k.uniform(.8, 1.15)), k.choice(('SPARES', 'PUMPS', 'GLASS', 'THIS WAY UP', 'PIANO', 'BOLTS')))
    elif kind == 'drums':
        c = k.choice((RUST, OLIVE, (.10, .26, .40), ORANGE)); [(cyl(s, (x, y, 0), (x, y, .74), .235, None, 20, PAINT, c), [cyl(s, (x, y, z), (x, y, z+.02), .243, None, 20, PAINT, shade(c, .75)) for z in (.22, .48, .705)], cyl(s, (x+.1, y-.05, .74), (x+.1, y-.05, .755), .03, None, 8, PAINT, STEEL)) for x in (-.26, .26) for y in (-.21, .24)]
    elif kind == 'sacks': [(blob(s, ((i-.5)*.50+k.uniform(-.02, .02), 0, .10+j*.165), (.27, .42, .105), CLOTH, shade((.56, .46, .30), k.uniform(.8, 1.15)), .55, 12), j < 4 and text(s, 'RICE', .09, ((i-.5)*.50, -.422, .10+j*.165), F_S, UP, PAINT, OLIVE, 1)) for i in range(2) for j in range(4)]
    elif kind == 'film':
        [box(s, ((i-1)*.34, (j-.5)*.42, z+.12), (.33, .41, .235), PAINT, k.choice(((.70, .62, .46), (.60, .30, .14), (.62, .56, .40), (.18, .32, .44)))) for i in range(3) for j in range(2) for z in (0, .24, .48)]; [box(s, (0, e*.425, .365), (1.04, .006, .73), GLASS, OFF) for e in (-1, 1)]; [tube(s, [(-.52, -.432, z), (.52, -.432, z+q)], .006, WHT, 4) for z, q in ((.12, .22), (.40, -.18), (.52, .10))]
    elif kind == 'reel': rev(s, [(-.42, .0), (-.42, .37), (-.36, .37), (-.36, .24), (.36, .24), (.36, .37), (.42, .37), (.42, 0)], 0, .372, (.46, .32, .17), 26); [torus(s, (x, 0, .372), NORTH, UP, .25, .022, COALY, 20, 5) for x in [-.32+.046*i for i in range(15)]]
    elif kind == 'engine': box(s, (0, 0, .08), (.95, .70, .12), PAINT, COALY, .01); rev(s, [(-.40, 0), (-.40, .22), (-.28, .29), (.10, .29), (.22, .18), (.40, .18), (.40, 0)], 0, .44, DUST, 24); [torus(s, (x, 0, .44), NORTH, UP, .295, .018, RUST, 24, 5) for x in (-.24, -.08, .06)]; pipe(s, [(-.3, -.26, .30), (.32, -.26, .30), (.32, -.1, .44)], .03, ORANGE)
KINDS = ('cartons', 'crate', 'drums', 'sacks', 'film', 'cartons', 'reel', 'crate', 'engine', 'film')
def racks(s, col):
    for q, x in enumerate(RACK_X):
        a = (math.pi/2, -math.pi/2)[q]; n = 4; k = random.Random(31+q); d = 1.05; m = T(x, Y0R+n*BAY_/2, a); cbox(col, (-n*BAY_/2, -d/2, 0), (n*BAY_/2, d/2, 2.95), m); s.mat(m)
        for i in range(n+1):
            X = -n*BAY_/2+i*BAY_; [box(s, (X, y, 1.45), (.09, .07, 2.90), PAINT, (.07, .20, .34)) for y in (-d/2+.035, d/2-.035)]; [cyl(s, (X, -d/2+.05, z), (X, d/2-.05, z+.5), .012, None, 6, PAINT, STEEL, False) for z in (.2, .75, 1.3, 1.85)]; box(s, (X, -d/2-.03, .20), (.16, .10, .40), PAINT, YEL, .01)
        for z in LV[1:]: [box(s, (0, y, z-.07), (n*BAY_, .05, .13), PAINT, ORANGE) for y in (-d/2+.03, d/2-.03)]
        box(s, (0, 0, .05), (n*BAY_-.1, d-.1, .02), PAINT, COALY)
        for i in range(n):
            for j, z in enumerate(LV):
                for e in (-1, 1):
                    r = k.random(); X = (i-(n-1)/2)*BAY_+e*.575
                    if j == 1: label(s, (X, -d/2+.002, z-.07), F_S, .26, f'{"AB"[q]}{i+1}{j}{"LR"[e > 0]}', WHT, BLK, .055)
                    if r < .10: continue
                    s.mat(m @ T(X+k.uniform(-.02, .02), 0, 0, z)); stores.pallet(s, 0, 0, 1.08, .92); s.mat(m @ T(X, 0, k.uniform(-.03, .03), z+.112)); K = KINDS[k.randrange(10)]; load(s, K if j < 2 or K not in ('drums', 'engine', 'reel') else 'cartons', k) if j < 2 else top_(s, k); s.mat(m)
        s.mat(M())
def top_(s, k):
    """top level is low under the ceiling: long flat things"""
    c = k.randrange(4)
    if c == 0: [box(s, (x, 0, .17), (.50, .86, .32), PAINT, shade(CARD, k.uniform(.85, 1.2))) for x in (-.26, .26)]
    elif c == 1: crate_(s, 0, 0, 0, 0, 1.02, .82, .42, shade(PLY, .9), 'TENTS')
    elif c == 2: [cyl(s, (-.52, y, .09+z), (.52, y, .09+z), .085, None, 14, CLOTH, k.choice((RUST, OLIVE, PLUMY, DUST))) for y, z in ((-.30, 0), (-.10, 0), (.10, 0), (.30, 0), (-.20, .15), (0, .15), (.20, .15))]
    else: [box(s, (0, 0, .05+i*.09), (1.0, .80, .08), PAINT, (.60, .58, .52)) for i in range(4)]
def blocks(s, col):
    """floor stacks in the middle"""
    k = random.Random(12)
    for x, y, a, kinds in ((-2.7, 2.6, 0, ('film', 'cartons')), (-2.7, 1.25, 0, ('crate', 'crate')), (2.7, 2.6, math.pi, ('drums',)), (2.7, 1.25, math.pi, ('cartons', 'film')), (-2.7, -.1, 0, ('sacks',))):
        z = 0.; cbox(col, (x-.56, y-.5, 0), (x+.56, y+.5, .95*len(kinds)))
        for K in kinds: s.mat(T(x, y, a, z)); stores.pallet(s, 0, 0, 1.12, .94); s.mat(T(x, y, a+k.uniform(-.05, .05), z+.112)); load(s, K, k); s.mat(M()); z += .93
def paint(s):
    [quad(s, x, -4.6, x+.08, 4.9, .005, PAINT, YEL) for x in (-4.95, 4.87)]; [quad(s, x, -1.0, x+.06, 3.35, .005, PAINT, WHT) for x in (-3.4, -2.03, 1.98, 3.34)]; quad(s, -.62, -4.7, -.56, 3.2, .005, PAINT, YEL); quad(s, .56, -4.7, .62, 3.2, .005, PAINT, YEL)
    for i in range(3):
        for x, t in ((-4.15, 1), (4.15, -1)): y = -3.2+i*2.9; P = [(-.11, -.45), (.11, -.45), (.11, .05), (.26, .05), (0, .42), (-.26, .05), (-.11, .05)]; s.face([(x+p*t, y+q*t, .006) for p, q in P[:3]+P[6:]], PAINT, WHT); s.face([(x+p*t, y+q*t, .006) for p, q in P[3:6]], PAINT, WHT)
def truck(s, col, x=2.75, y=-2.35, a=.35):
    """lift truck, forks towards +y"""
    m = T(x, y, a); cbox(col, (-.60, -1.1, 0), (.60, .72, 1.5), m); s.mat(m); C = ORANGE
    box(s, (0, -.25, .42), (1.0, 1.45, .46), PAINT, C, .06); box(s, (0, -.86, .72), (1.02, .42, .62), PAINT, COALY, .10); text(s, '2.5 T', .16, (0, -1.073, .74), F_S, UP, PAINT, ORANGE, 1); box(s, (0, -.52, .82), (.56, .46, .12), CLOTH, COALY, .04); box(s, (0, -.72, 1.06), (.54, .12, .46), CLOTH, COALY, .05)
    [cyl(s, (e*.40-.09*e, p, r), (e*.40+.09*e, p, r), r, None, 22, PAINT, BLK) for e in (-1.12, 1.12) for p, r in ((.34, .25), (-.70, .20))]; [cyl(s, (e*.505, p, r), (e*.52, p, r), r*.5, None, 14, PAINT, WHT) for e in (-1.02, 1.02) for p, r in ((.34, .25), (-.70, .20))]
    for e in (-1, 1): tube(s, [(e*.46, -.86, 1.0), (e*.46, -.70, 2.04), (e*.46, .20, 2.10), (e*.46, .42, .62)], .026, COALY, 8); box(s, (e*.22, .60, 1.12), (.09, .12, 2.10), PAINT, COALY); box(s, (e*.24, 1.14, .115), (.11, 1.0, .035), PAINT, STEEL, .005); box(s, (e*.24, .68, .36), (.11, .04, .52), PAINT, STEEL)
    [tube(s, [(-.46, y_, z), (.46, y_, z)], .022, COALY, 8) for y_, z in ((-.70, 2.04), (-.40, 2.06), (-.10, 2.08), (.20, 2.10))]; [box(s, (0, .60, z), (.52, .07, .07), PAINT, STEEL) for z in (.30, 1.15, 2.12)]; box(s, (0, .665, .50), (.86, .03, .07), PAINT, COALY); [cyl(s, (e*.22, .66, .2), (e*.22, .66, 2.0), .012, None, 6, PAINT, STEEL, False) for e in (-.4, .4)]
    limb(s, [(0, .30, .64), (0, .08, 1.10)], .03, COALY, COALY); cyl(s, (0, .08, 1.10), (0, .06, 1.12), .15, None, 22, PAINT, BLK); [box(s, (.18+i*.06, .22, .80), (.018, .018, .22), PAINT, (RED_, YEL, GREEN_)[i]) for i in range(3)]; [cyl(s, (e*.36, .47, .72), (e*.36, .53, .72), .07, None, 16, PAINT, WHT) for e in (-1, 1)]; [disc(s, (e*.36, .5305, .72), WEST, UP, .055, BAY, OFF, 16) for e in (-1, 1)]; cyl(s, (.32, -.70, 2.05), (.32, -.70, 2.17), .05, None, 14, BAY, OFF); s.mat(M())
RED_ = (.70, .08, .05); GREEN_ = (.10, .45, .18)
def files(s, col):
    """port of the back wall: records, forty years of forms in boxes"""
    k = random.Random(9); f = lambda s, w, d, h, q: [(box(s, ((i+.5)*w/4, d*.45, h*.42), (w/4-.02, d*.85, h*.80), PAINT, shade((.46, .40, .30), q.uniform(.85, 1.2)), .004), box(s, ((i+.5)*w/4, d*.02+.004, h*.45), (w/4*.55, .006, h*.28), PAINT, PAPER)) for i in range(4) if q.random() > .08]
    shelf(s, col, T(-3.1, Y1-.01), 3, (.10, .60, 1.10, 1.60, 2.06), .48, OLIVE, PLY, ((f,)*3,)*4+((None, on(stores.rolls, (PAPER, IVORY)), f),), k, 1.2, 2.55); label(s, (-3.1, Y1-.50, 2.62), F_S, 2.6, 'FORMS ABOUT FORMS   2087 - 2126', ORANGE, BLK, .10)
def special(s, col):
    """the crate nobody will discuss, chained off under its own lamp; its lid belongs to the settings"""
    x, y = SX+1.9, SY; cbox(col, (x-.95, y-.7, 0), (x+.95, y+.7, 1.3)); stores_p = stores.pallet; s.mat(T(x, y)); stores_p(s, 0, 0, 1.9, 1.3); s.mat(T(x, y, 0, .112)); crate_(s, 0, 0, 0, 0, 1.7, 1.1, 1.05, (.40, .27, .15), '', BLK, True); s.mat(M()); text(s, 'DO NOT OPEN', .19, (x, y-.5515, .86), F_S, UP, PAINT, (.72, .06, .04), 2); text(s, 'NO, REALLY', .10, (x, y-.5515, .62), F_S, UP, PAINT, BLK, 1); text(s, 'PROPERTY OF NOBODY', .065, (x, y-.5515, .40), F_S, UP, PAINT, BLK, 1)
    P = [(x-1.35, y-1.05), (x-.45, y-1.05), (x+.45, y-1.05), (x+1.35, y-1.05)]; cbox(col, (x-1.4, y-1.1, 0), (x+1.4, y-1.0, .95)); [(cyl(s, (a, b, 0), (a, b, .03), .16, None, 18, PAINT, COALY), cyl(s, (a, b, .03), (a, b, .94), .028, None, 10, PAINT, YEL), blob(s, (a, b, .96), (.045,)*3, PAINT, RED_, 1, 10)) for a, b in P]
    for (a, b), (c, d) in zip(P, P[1:]):
        for i in range(12): t, u = (i+.06)/12, (i+.94)/12; g = lambda t: V((lerp(a, c, t), b, .88-.26*math.sin(math.pi*t))); cyl(s, g(t), g(u), .012 if i % 2 else .016, None, 6, PAINT, (YEL, COALY)[i % 2], False)
    s.mat(T(x, Y1, 0, 2.05)); box(s, (0, -.012, 0), (1.5, .022, .62), PAINT, YEL); text(s, 'IF IT IS HUMMING, HUM BACK', .078, (0, -.0245, .12), EAST, UP, PAINT, BLK, 1); text(s, 'if it stops, tell the captain', .062, (0, -.0245, -.10), EAST, UP, PAINT, BLK, 1); s.mat(M()); cyl(s, (x, y, 2.55), (x, y, 3.3), .012, None, 6, PAINT, BLK, False); cyl(s, (x, y, 2.40), (x, y, 2.58), .26, .06, 24, PAINT, OLIVE); disc(s, (x, y, 2.399), EAST, SOUTH, .20, BAY, OFF, 20)
def entry(s, col):
    y = WALL_Y; a, b = 1.3, 3.5; solid(s, col, (a, y, 0), (b, y+.60, .84), PAINT, OLIVE, .012); box(s, ((a+b)/2, y+.31, .86), (b-a+.06, .68, .04), PAINT, WALNUT, .01); display(s, 'stock', (1.95, y, 1.72), F_N, UP, 1.10, .84, 9); display(s, 'order', (3.05, y, 1.72), F_N, UP, .72, .72, 6); keys(s, (1.9, y+.34, .882), WEST, NORTH, .52, .20, 9, 4, .3); [box(s, (a+.40+i*.70, y+.604, .44), (.64, .012, .68), PAINT, shade(OLIVE, 1.5), .004) for i in range(3)]; swivel(s, col, 2.3, y+1.05, math.pi+.3, ORANGE); s.mat(M()); wall_clock(s, -1.15, HY, 2.42, 'STILL HERE', 11, 20)
    s.mat(side('S', -3.0, HX, HY)); box(s, (0, -.012, 1.80), (2.7, .022, .98), PAINT, WHT); [text(s, t, q, (0, -.0245, z), EAST, UP, PAINT, c, 1) for t, q, z, c in (('YOU ARE IN AISLE A', .15, 2.10, BLK), ('WHAT YOU WANT IS IN AISLE B', .105, 1.86, RED_), ('IT HAS BEEN MOVED', .085, 1.66, BLK), ('(it is behind the piano)', .075, 1.50, OLIVE))]; s.mat(M()); solid(s, col, (-4.2, y+.02, 0), (-1.9, y+.50, .12), PAINT, COALY)
    for i in range(5): put(lambda q: stores.boots_(q, .27, .3, .3, random.Random(i), ((RUST, OLIVE, COALY, ORANGE, PLUMY)[i],)), s, None, T(-3.95+.42*i, y+.40, math.pi, .12) @ M.Translation((-.13, 0, 0)))
def setting(s, kind):
    k = random.Random(ord(kind)); x, y = SX+1.9, SY; z = .112+1.05
    if kind != 'C':
        for i in range(6): box(s, (x, y-.45+i*.18, z+.02), (1.74, .17, .04), PAINT, shade((.40, .27, .15), .9+.05*(i % 3)))
        [box(s, (x+e*.55, y, z+.06), (.10, 1.12, .04), PAINT, (.29, .19, .11)) for e in (-1, 1)]; tube(s, [(x-.88, y-.58, .7), (x-.88, y-.40, z+.10), (x+.0, y, z+.11), (x+.88, y+.40, z+.10), (x+.88, y+.58, .7)], .02, STEEL, 8); box(s, (x, y-.02, z+.15), (.16, .07, .16), PAINT, BRASS, .015); tube(s, [(x-.05, y-.02, z+.22), (x-.05, y-.02, z+.30), (x+.05, y-.02, z+.30), (x+.05, y-.02, z+.22)], .012, STEEL, 8)
    if kind == 'A':
        mugs(s, [(3.2, WALL_Y+.38, .882)], (OLIVE,)); board(s, 2.7, WALL_Y+.30, .882, .2); s.mat(M()); crate_(s, -.95, 3.9, 0, .3, .7, .6, .5, PLY, 'MAPS'); cone(s, 4.3, 3.6); blob(s, (x+.3, y+.2, z+.10), (.10, .07, .02), CLOTH, DUST, 1, 8)
        s.mat(T(-.95, 3.9, .1, .5)); cabin.cat(s, -.95, 3.9, .5) if False else None; s.mat(M()); cabin.cat(s, -.95, 3.9, .5)
    elif kind == 'B':
        for i in range(46):
            t = k.uniform(0, 6.28); r = abs(k.gauss(0, .75)); X, Y = 2.55+r*math.cos(t)*1.1, -.35+r*math.sin(t); w = k.uniform(.28, .46); z_ = max(0, .62-r*.45)*k.random(); s.mat(T(X, Y, k.uniform(0, 3), z_+w*.38) @ M.Rotation(k.uniform(-.5, .5)*(z_ > .1), 4, 'X') @ M.Rotation(k.uniform(-.5, .5)*(z_ > .1), 4, 'Y')); c = shade(CARD, k.uniform(.8, 1.25)); box(s, (0, 0, 0), (w, w*.8, w*.74), PAINT, c); box(s, (0, 0, w*.371), (.05, w*.8, .003), PAINT, shade(c, 1.45)); box(s, (0, -w*.401, 0), (.05, .003, w*.74), PAINT, shade(c, 1.45))
        s.mat(M()); [duck(s, 2.5+k.gauss(0, 1.25), -.4+k.gauss(0, 1.05), k.choice((0, 0, .35)), k.uniform(0, 6)) for _ in range(38)]; s.mat(M()); [cone(s, *p) for p in ((.95, .9), (1.0, -1.7), (4.2, .9))]; note(s, side('S', 4.3, HX, HY) @ M.Translation((0, 0, 1.7)), ('4,116 DUCKS', 'WHO ORDERED', '4,116 DUCKS'), YEL, .52, .44, BLK, .075); text_ = None
    else:
        s.mat(T(x+1.05, y-.35, .15, .0) @ M.Rotation(-.22, 4, 'Y')); [box(s, (0, -.45+i*.18, .75), (.04, .17, 1.5), PAINT, shade((.40, .27, .15), .9+.05*(i % 3))) for i in range(5)]; s.mat(M()); box(s, (x, y, .18), (1.6, 1.0, .02), BAY); 
        for i in range(60): t = k.uniform(0, 6.28); P = V((x+k.uniform(-.76, .76), y+k.uniform(-.46, .46), z-.14+k.uniform(0, .10))); q = P+V((.16*math.cos(t), .16*math.sin(t), k.uniform(-.04, .05))); cyl(s, P, q, .010, .004, 4, CLOTH, (.78, .62, .28), False)
        box(s, (x, y, z-.20), (1.62, 1.02, .04), CLOTH, (.60, .46, .20)); lob(s, (x, y, z+.10), (.24, .24, .32), PAINT, (.12, .34, .24), 22, 14); [lob(s, (x+.235*math.cos(a)*math.cos(b), y+.235*math.sin(a)*math.cos(b), z+.10+.315*math.sin(b)), (.032, .032, .020), GREEN, OFF, 8, 5) for a, b in [(k.uniform(3.5, 5.9), k.uniform(-.2, 1.1)) for _ in range(11)]]
        [cyl(s, (x+.20*math.cos(a)*c, y+.20*math.sin(a)*c, z+.10+.27*h), (x+.20*math.cos(b)*d, y+.20*math.sin(b)*d, z+.10+.27*g_), .006, None, 5, GREEN, OFF, False) for a, c, h, b, d, g_ in ((4.2, 1.1, .3, 4.5, 1.05, .5), (4.5, 1.05, .5, 4.9, 1.1, .35), (4.9, 1.1, .35, 5.2, 1.0, .6))]; note(s, T(x-.55, y-.556, 0, .55), ('IT IS WARM.', 'IT LIKES', 'MOZART.'), YEL, .36, .34, BLK, .06)
        X, Y = x-1.0, y-1.55; cyl(s, (X, Y, 0), (X, Y, .02), .15, None, 18, PAINT, COALY); [box(s, (X, Y, .30), (.42, .26, .50), PAINT, WALNUT, .02)]; [cyl(s, (X+e*.09, Y-.131, .34), (X+e*.09, Y-.15, .34), .075, None, 18, PAINT, BLK) for e in (-1, 1)]; cyl(s, (X, Y+.02, .55), (X, Y+.02, .565), .12, None, 22, PAINT, BLK); bell(s, (X+.05, Y+.06, .58), (X-.12, Y-.12, .92), .03, .20, 20, PAINT, BRASS, shade(BRASS, .6))
def beacon(s): cyl(s, (0, 0, 0), (0, 0, .07), .03, None, 12, RED, OFF); s.face([(0, -.0, 0), (.055, 0, 0), (.055, 0, .07), (0, 0, .07)], PAINT, STEEL); s.face([(0, 0, .07), (.055, 0, .07), (.055, 0, 0), (0, 0, 0)], PAINT, STEEL)
SPIN = [('Spin_Y_42_Beacon', beacon, (SX+1.9-1.35, SY-1.05, 1.0))]
LAMPS = [((-4.1, -2.4, 2.7), .9, 7, 'w'), ((-4.1, 2.6, 2.7), .8, 7, 'w'), ((0, -3.4, 2.7), .9, 7, 'c'), ((4.1, .4, 2.7), .9, 7, 'c'), ((1.9, 4.3, 2.2), .9, 4, 'w')]
VIEWS = {'door': ((-.3, -5.6, 1.7), (.9, 3.0, 1.1), 13, 0), 'left': ((1.4, -4.9, 1.7), (-5.2, 1.6, 1.4), 13, 0), 'ducks': ((-.6, -3.2, 1.7), (3.2, .2, .7), 15, 1), 'egg': ((.9, 1.7, 1.7), (2.0, 4.7, 1.05), 17, 2), 'truck': ((.0, -4.6, 1.65), (3.8, -1.0, 1.0), 14, 0)}
