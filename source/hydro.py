"""Hydroponics: lit racks of leaf crops at one end, an orange tree with a bench round it opposite the door, and soil beds, algae columns, a potting bench
and a fish tank at the other end. Room space as in mess.py, x from -14.25 to 14.25. Three settings (A harvest, B overgrown, C trials) share one room."""
import mess
from mess import *
from bridge import CASE
from medbay import limb, castor
HX = 14.25; WINX = [1.6*(i-7.5) for i in range(16)]; WALL_Y = -HY+.06; Y1 = HY-.08; WHITE_ = (.84, .86, .82); SAGE = (.42, .54, .40); FERN = (.05, .22, .09); SOIL = (.055, .032, .018); WOOD = (.40, .22, .10); BLUE_ = (.10, .30, .55)
LEAF = (.17, .48, .10); LIME = (.42, .70, .15); DEEP = (.09, .34, .10); PLUM = (.46, .08, .16); COLOUR = {'w': [1, .95, .84], 'p': [1, .52, .82], 'g': [.55, 1, .55]}
TREE = (0, 1.35); RACK_A, RACK_B = (-12.2, -2.2), (-12.2, -2.9); BED = (3.2, 11.0); TANK = (13.05, -1.7, 1.6); TIERS = (.35, .95, 1.55, 2.15)
W = lambda x, z: V((x, WALL_Y, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))

# ================================================================== PLANTS
def ball(s, o, r, c, nu=7, nv=4): o = V(o); surf(s, lambda u, v: o+V((math.cos(2*math.pi*u)*math.sin(math.pi*v), math.sin(2*math.pi*u)*math.sin(math.pi*v), -math.cos(math.pi*v)))*r, nu, nv, PAINT, c)
def leaf(s, p, d, L, w, lift, droop, c, n=2, tip=.10):
    """one leaf, a bent strip with both sides drawn"""
    p, d = V(p), V(d); q = V((-d.y, d.x, 0)); q = q.normalized() if q.length > .01 else V((1, 0, 0)); P = []
    for i in range(n+1): t = i/n; o = p+d*L*t+UP*L*(lift*t-droop*t*t); b = w*(.30+1.4*t*(1-t)*1.75 if i < n else tip); P += [o-q*b/2, o+q*b/2]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; s.shared(P, F, CLOTH, c); s.shared(P, [f[::-1] for f in F], CLOTH, shade(c, .8))
def stalk(s, pts, r0, r1, c, n=5):
    m = len(pts)-1
    for i in range(m): cyl(s, pts[i], pts[i+1], lerp(r0, r1, i/m), lerp(r0, r1, (i+1)/m), n, CLOTH, c, False)
def lettuce(s, x, y, z, r, c, k):
    t = k.uniform(0, 6)
    for i in range(5): leaf(s, (x, y, z), D2(t+i*1.257), r*1.15, r*1.15, .75, .45, shade(c, k.uniform(.75, 1.)), tip=.5)
    for i in range(4): leaf(s, (x, y, z+.01), D2(t+.6+i*1.571), r*.70, r*.85, 1.7, .6, shade(c, k.uniform(1.1, 1.35)), tip=.45)
def chard(s, x, y, z, r, c, k):
    for i in range(5): d = D2(k.uniform(0, 6.3)); q = V((x, y, z))+d*r*.35+UP*r*.9; stalk(s, [(x, y, z), q], .007, .005, (.80, .08, .20)); leaf(s, q, d, r*1.0, r*.85, .6, .8, shade(DEEP, k.uniform(1., 1.6)))
def basil(s, x, y, z, r, c, k):
    for j in range(3):
        h = z+r*(.35+.45*j); [leaf(s, (x, y, h), D2(j*.8+i*1.571+k.uniform(-.2, .2)), r*(1.05-.2*j), r*.75, .4, .5, shade(c, k.uniform(.8, 1.25))) for i in range(4)]
    cyl(s, (x, y, z), (x, y, z+r*1.3), .006, .004, 4, CLOTH, c, False)
def berries(s, x, y, z, r, c, k, side=None):
    for i in range(6): a = k.uniform(0, 6.3); leaf(s, (x, y, z), D2(a), r*1.15, r*.95, .95, .75, shade(LEAF, k.uniform(.8, 1.2)))
    for i in range(3): a = side+k.uniform(-.8, .8) if side is not None else k.uniform(0, 6.3); p = V((x, y, z))+D2(a)*r*k.uniform(.6, .85)+UP*k.uniform(-.05, .02); cyl(s, p+UP*.004, p-UP*.034, .019, .003, 5, PAINT, (.80, .03, .02) if k.random() < .8 else (.70, .62, .40))
def tomato(s, x, y, z, top, k):
    pts = [V((x+.035*math.sin(i*1.3), y+.035*math.cos(i*1.3), lerp(z, top-.25, i/9))) for i in range(10)]; stalk(s, pts, .012, .006, SAGE); cyl(s, (x, y, z), (x, y, top), .003, None, 3, PAINT, WHT, False)
    for i, p in enumerate(pts[1:]):
        for j in range(2): d = D2(i*2.4+j*3.14+k.uniform(-.3, .3)); d = V((d.x, d.y*.6, 0)); q = p+d*.16+UP*.03; stalk(s, [p, q], .004, .003, LEAF, 3); [leaf(s, q, V((d.x+a*d.y, d.y-a*d.x, 0)), .19, .125, .1, .7, shade(LEAF, k.uniform(.7, 1.2))) for a in (-1.1, 0, 1.1)]
        if 1 <= i <= 7 and i % 2: d = D2(i*2.1-1.6); [ball(s, p+d*.07+V((k.uniform(-.03, .03), k.uniform(-.03, .03), -.05-.055*q)), .033, (.76, .05, .02) if i < 5 else (.78, .38, .03) if i < 7 else (.36, .55, .10)) for q in range(3)]
def maize(s, x, y, z, h, k):
    p = lambda t: V((x+.03*math.sin(3*t), y, z+h*t)); stalk(s, [p(i/4) for i in range(5)], .016, .007, LIME); a = k.uniform(0, 3)
    for i in range(8): leaf(s, p(.12+.10*i), D2(a+i*math.pi+k.uniform(-.4, .4)), h*.38, .085, 1.05, 1.15, shade(LEAF, k.uniform(.85, 1.3)), 4)
    d = D2(a+1.57); q = p(.48)+d*.03; cyl(s, q, q+d*.07+UP*.17, .028, .012, 7, CLOTH, LIME); cyl(s, q+d*.07+UP*.17, q+d*.085+UP*.21, .010, .002, 5, CLOTH, (.55, .30, .10)); [cyl(s, p(1), p(1)+D2(i*1.26)*.07+UP*.14, .004, .002, 3, CLOTH, (.62, .48, .20), False) for i in range(5)]
def wheat(s, x, y, z, k):
    for i in range(5):
        a, h = k.uniform(0, 6.3), k.uniform(.55, .75); b = V((x, y, z))+D2(a)*k.uniform(.01, .05); t = b+D2(a)*.06+UP*h; stalk(s, [b, t], .004, .003, (.55, .44, .14), 3); cyl(s, t, t+D2(a)*.03+UP*.09, .011, .004, 5, CLOTH, (.68, .48, .13))
    leaf(s, (x, y, z), D2(k.uniform(0, 6.3)), .35, .03, 1.2, .9, (.42, .42, .10), 3)
def cabbage(s, x, y, z, r, k):
    blob(s, (x, y, z+r*.6), (r*.62, r*.62, r*.55), CLOTH, (.46, .66, .30), 1, 9); [leaf(s, V((x, y, z))+D2(i*.9)*r*.2, D2(i*.9), r*1.05, r*1.1, .75, .45, shade((.24, .50, .24), k.uniform(.8, 1.2)), 3) for i in range(7)]
def pumpkin(s, x, y, z, r, c=(.72, .24, .03)):
    n = 40; surf(s, lambda u, v: V((x, y, z+r*.72))+V((math.cos(2*math.pi*u)*math.sin(math.pi*v), math.sin(2*math.pi*u)*math.sin(math.pi*v), 0))*r*(1-.09*abs(math.sin(10*math.pi*u)))+UP*(-r*.72*math.cos(math.pi*v)*(1-.18*(1-math.sin(math.pi*v)))), n, 9, PAINT, c); stalk(s, [(x, y, z+r*1.15), (x+r*.05, y, z+r*1.45), (x+r*.2, y, z+r*1.6)], r*.10, r*.06, SAGE, 6)
def vine(s, pts, k, size=.13, every=.11, c=LEAF, flowers=0.):
    """creeper along a path, leaves on alternate sides"""
    P = [V(p) for p in pts]; stalk(s, P, .012, .006, shade(LEAF, .7), 4); n = 0
    for a, b in zip(P, P[1:]):
        for i in range(max(1, round((b-a).length/every))):
            p = a.lerp(b, k.random()); d = (b-a).cross(UP); d = d.normalized() if d.length > .01 else D2(k.uniform(0, 6)); d = (d*(1 if n % 2 else -1)+V((k.uniform(-.6, .6), k.uniform(-.6, .6), 0))).normalized(); n += 1; leaf(s, p, d, size*k.uniform(.7, 1.3), size*k.uniform(.7, 1.), .35, .8, shade(c, k.uniform(.7, 1.4)))
            if k.random() < flowers: f = p+d*.05+UP*.04; [leaf(s, f, D2(q*1.257), .055, .045, .5, .3, (.80, .52, .05), 1) for q in range(5)]; blob(s, f+UP*.008, (.012,)*3, PAINT, (.45, .16, .02), 1, 6)
def tree(s, x, y, z, k):
    B = V((x, y, z)); T = [B, B+V((.05, -.03, .45)), B+V((-.03, .02, .90)), B+V((.02, 0, 1.25))]; surf(s, lambda u, v: B+V((.05*math.sin(3.4*v)*(1-v), -.03*math.sin(3*v)*(1-v), 1.28*v))+D2(2*math.pi*u)*(.105-.045*v+.05*max(0, .12-v)/.12+.006*math.sin(10*math.pi*u)), 20, 10, CLOTH, (.20, .12, .07)); tips = []
    for i in range(7):
        a = i*.9+k.uniform(-.2, .2); r = k.uniform(.45, .72); o = T[2].lerp(T[3], (i % 3)/2); m = o+D2(a)*r*.5+UP*.28; e = o+D2(a)*r+UP*k.uniform(.38, .62); stalk(s, [o, m, e], .040, .014, (.26, .16, .09), 6); tips += [m+UP*.05, e, (m+e)/2+UP*.18]
    tips += [T[3]+UP*q for q in (.25, .5, .72)]
    for p in tips:
        for i in range(27): d = V((k.gauss(0, 1), k.gauss(0, 1), k.gauss(.1, .8))).normalized(); q = p+d*k.uniform(.08, .30); q.z = min(q.z, 2.95); leaf(s, q, V((d.x, d.y, 0)).normalized(), .20, .115, .25, .5, shade((.20, .56, .12), k.uniform(.65, 1.5)))
    for i in range(26): p = k.choice(tips); d = V((k.gauss(0, 1), k.gauss(0, 1), -.4)).normalized(); q = p+d*.27; q.z = min(q.z, 2.9); ball(s, q, .043, (.86, .32, .02), 9, 6)

# ================================================================== ROOM
CROPS = (('LETTUCE', lettuce, LIME), ('RED LEAF', lettuce, PLUM), ('BASIL', basil, LEAF), ('CHARD', chard, DEEP), ('BERRIES', berries, LEAF), ('COS', lettuce, LEAF))
def room(s, col):
    s.fine = (.8, 1.2); c = (.72, .77, .66); shell(s, col, HX, None, c, FERN, (FLOOR, (.62, .66, .60)), SKIN); windows(s, col, HX, WINX, c, WHITE_, SKIN)
    ceiling(s, HX, 12.6, [-12, -7.2, 2.4, 7.2, 12], c=((.66, .70, .62), (.66, .70, .62), GUN), pipes=((-1.85, .09, BLUE_), (-1.66, .05, WHITE_), (.80, .06, (.08, .36, .14)), (1.75, .12, WHITE_)), mat=SKIN)
    text(s, 'HYDROPONICS', .17, W(0, 2.80)+NORTH*.003, F_N, UP, PAINT, FERN, 2); k = random.Random(31)
    for y in (-1.45, .98): s.face([(-13.2, y-.11, .004), (13.0, y-.11, .004), (13.0, y+.11, .004), (-13.2, y+.11, .004)], PAINT, (.05, .055, .055)); [s.face([(-13.2+i*.12, y-.10, .006), (-13.12+i*.12, y-.10, .006), (-13.12+i*.12, y+.10, .006), (-13.2+i*.12, y+.10, .006)], PAINT, STEEL) for i in range(218)]      # floor drains
    rack(s, col, *RACK_A, WALL_Y, WALL_Y+.62, 0, k); rack(s, col, *RACK_B, -.62, .10, 2, k); tomatoes(s, col, k); tanks(s, col); centre(s, col, k); beds(s, col, k); pipes_(s, col, k); bench(s, col, k); algae(s, col); seeds(s, col); fish(s, col, k); hive(s, col)
def rack(s, col, x0, x1, y0, y1, first, k):
    n = 4; w = (x1-x0)/n; ym = (y0+y1)/2; cbox(col, (x0-.05, y0, 0), (x1+.05, y1, 2.25))
    for i in range(n+1):
        for y in (y0+.03, y1-.03): cyl(s, (x0+i*w, y, 0), (x0+i*w, y, TIERS[-1]+.06), .022, None, 8, PAINT, STEEL)
    for q, z in enumerate(TIERS):
        box(s, ((x0+x1)/2, ym, z), (x1-x0, y1-y0, .07), PAINT, WHITE_, .012)
        if q: [box(s, ((x0+x1)/2, ym+a*(y1-y0)*.25, z-.045), (x1-x0-.2, .05, .02), GROW) for a in (-1, 1)]; [box(s, ((x0+x1)/2, y, z), (x1-x0+.02, .012, .03), PAINT, FERN) for y in (y0-.004, y1+.004)]
        if q == 3: continue
        for i in range(n):
            name, f, c = CROPS[(i+q*2+first) % 6]; m = 9
            for j in range(m):
                for a in (-1, 1): f(s, x0+(i+(j+.5+.25*a)/m)*w, ym+a*(y1-y0)*.25+k.uniform(-.015, .015), z+.036, k.uniform(.135, .175), c, k)
            for y, r in ((y1+.012, F_N), (y0-.012, F_S)):
                if y > WALL_Y+.1: box(s, (x0+(i+.5)*w, y, z), (.40, .012, .062), PAINT, BLK); text(s, name, .046, (x0+(i+.5)*w, y+(.0075 if r is F_N else -.0075), z), r, UP, PAINT, WHT, 1)
    for i in range(n): x = x0+(i+.5)*w+.6; cyl(s, (x, ym, TIERS[-1]+.03), (x, ym, 2.95 if y0 < -2 else 3.15), .02, None, 8, PAINT, WHITE_)
    x = x1+.05; box(s, (x, ym, 1.2), (.04, y1-y0, 2.36), PAINT, SAGE, .01); display(s, ('water', 'plant')[first > 0], (x+.02, ym, 1.62), F_E, UP, .50, .50, 5); keys(s, (x+.021, ym, 1.14), F_E, UP, .34, .20, 6, 3, .4)
    cyl(s, (x1-.15, y1-.05, .05), (x1-.15, y1-.05, 2.2), .026, None, 8, PAINT, BLUE_, False); cyl(s, (x0+.12, y0+.05, .05), (x0+.12, y0+.05, 2.2), .026, None, 8, PAINT, (.08, .36, .14), False)
def trough(s, col, x0, x1, y0, y1, h, c=SAGE):
    solid(s, col, (x0, y0, 0), (x1, y1, h-.05), SKIN, c); m = V(((x0+x1)/2, (y0+y1)/2, 0)); box(s, m+UP*(h-.045), (x1-x0-.1, y1-y0-.1, .03), CLOTH, SOIL)
    for a, b, d, e in ((x0, x1, y0, y0+.06), (x0, x1, y1-.06, y1), (x0, x0+.06, y0+.06, y1-.06), (x1-.06, x1, y0+.06, y1-.06)): box(s, ((a+b)/2, (d+e)/2, h-.01), (b-a, e-d, .08), PAINT, WOOD, .012)
def tomatoes(s, col, k):
    x0, x1, y0, y1, h = -13.6, -2.2, 2.20, Y1, .50; trough(s, col, x0, x1, y0, y1, h); cyl(s, (x0, 2.52, 2.90), (x1, 2.52, 2.90), .014, None, 6, PAINT, STEEL)
    for i in range(7): x = -12.8+i*1.6; [tomato(s, x+a*.17, 2.52+.05*a, h-.03, 2.90, k) for a in (-1, 1)]
    for i in range(6):
        for j in range(4): x = -12.0+i*1.6+(j-1.5)*.24; y = 2.42+.24*(j % 2); basil(s, x, y, h-.03, .15, (LEAF, LIME)[i % 2], k); (j % 2 == 0) and [leaf(s, (x, y, h+.17), D2(q*.785), .075, .05, .35, .2, (.86, .34, .03) if i % 2 else (.86, .66, .10), 1) for q in range(8)]
def tanks(s, col):
    x = -HX+.55; cbox(col, (-HX, -1.95, 0), (x+.40, .85, 1.7))
    for i, (y, c, t) in enumerate(((-1.5, (.10, .42, .20), 'A'), (-.55, BLUE_, 'B'), (.40, OCH, 'PH'))):
        cyl(s, (x, y, .12), (x, y, 1.40), .37, None, 28, PAINT, WHITE_); cyl(s, (x, y, 1.40), (x, y, 1.55), .37, .16, 28, PAINT, WHITE_); cyl(s, (x, y, 1.55), (x, y, 1.62), .14, None, 18, PAINT, GUN); cyl(s, (x, y, .95), (x, y, 1.15), .374, None, 28, PAINT, c, False); cyl(s, (x, y, 0), (x, y, .12), .40, None, 28, PAINT, GUN); text(s, t, .17, (x+.376, y, 1.05), F_E, UP, PAINT, WHT, 1)
        cyl(s, (x+.385, y+.2-.02, .30), (x+.385, y+.18, .90), .014, None, 8, GLASS, OFF); limb(s, [(x, y, 1.60), (x, y, 1.90), (x-.30, y, 1.90)], .04, c, GUN); limb(s, [(x+.30, y-.12, .20), (x+.52, y-.12, .20), (x+.52, y-.12, .06)], .03, STEEL, GUN)
    display(s, 'water', (-HX+.05, -.55, 2.42), F_E, UP, .70, .70, 6); display(s, 'crop', (-HX+.05, .75, 2.42), F_E, UP, 1.30, .65, 8); keys(s, (-HX+.05, -1.45, 2.40), F_E, UP, .34, .40, 5, 6, .4)
def centre(s, col, k):
    X, Y = TREE; cyl(s, (X, Y, 0), (X, Y, .40), .80, None, 32, SKIN, SAGE); cyl(s, (X, Y, 0), (X, Y, .06), .86, None, 32, PAINT, GUN); cyl(s, (X, Y, .40), (X, Y, .56), .70, None, 32, PAINT, WHITE_, False); cyl(s, (X, Y, .50), (X, Y, .52), .69, None, 32, CLOTH, SOIL); cyl(col, (X, Y, 0), (X, Y, .5), 1.12, None, 16, HULL, OFF); cyl(col, (X, Y, .5), (X, Y, 2), .16, None, 8, HULL, OFF)
    n = 32
    for i in range(n):
        a, b = 2*math.pi*i/n+.012, 2*math.pi*(i+1)/n-.012; at = lambda r, t, z: V((X+r*math.cos(t), Y+r*math.sin(t), z)); q = [(.72, a), (1.14, a), (1.14, b), (.72, b)]; s.face([at(*p, .46) for p in q], PAINT, shade(WOOD, .9+.2*(i % 3)/2)); s.face([at(*p, .41) for p in q][::-1], PAINT, WOOD)
        for (r0, t0), (r1, t1) in zip(q, q[1:]+q[:1]): s.face([at(r0, t0, .41), at(r1, t1, .41), at(r1, t1, .46), at(r0, t0, .46)], PAINT, WOOD)
        if i % 4 == 0: cyl(s, at(1.02, a, 0), at(1.02, a, .41), .022, None, 8, PAINT, STEEL)
    tree(s, X, Y, .50, k); [basil(s, X+.48*math.cos(i*.7), Y+.48*math.sin(i*.7), .52, .12, SAGE, k) for i in range(9)]; [leaf(s, (X+.45*math.cos(i*.35+.2), Y+.45*math.sin(i*.35+.2), .60), D2(q*1.26), .05, .05, .6, .3, ((.62, .25, .60), (.85, .82, .78))[i % 2], 1) for i in range(18) for q in range(5)]
    box(s, (X, Y-1.145, .30), (.36, .012, .12), PAINT, OCH); text(s, 'EARTH ORANGE', .036, (X, Y-1.152, .325), F_S, UP, PAINT, BLK, 1); text(s, 'PLANTED ON LAUNCH DAY', .022, (X, Y-1.152, .275), F_S, UP, PAINT, BLK, 1); box(s, (X, Y-1.14, .40), (.05, .02, .10), PAINT, STEEL)
def beds(s, col, k):
    x0, x1 = BED; h = .55; cut = (x0, 5.65, 8.35, x1)
    for a, b in zip(cut, cut[1:]): trough(s, col, a+.04, b-.04, -.58, .58, h, (.44, .40, .33))
    for i in range(14):
        for j in range(6): wheat(s, x0+.18+i*.158+k.uniform(-.03, .03), -.44+j*.176+k.uniform(-.03, .03), h-.03, k)
    for i in range(6):
        for j in (-1, 1): maize(s, 5.92+i*.43+.1*j, j*.27, h-.03, k.uniform(1.45, 1.75), k)
    for i in range(4): cabbage(s, 8.72+i*.42, -.30+.05*(i % 2), h-.03, .23, k); i < 3 and cabbage(s, 8.80+i*.44, .22, h-.03, .22, k)
    pumpkin(s, 10.52, -.12, h-.03, .22); pumpkin(s, 10.20, .30, h-.03, .15, (.68, .34, .05)); vine(s, [(10.8, .45, h), (10.5, .30, h+.03), (10.1, .05, h+.02), (10.35, -.42, h+.02), (10.8, -.40, h)], k, .20, .10)
    for a, b, t in ((cut[0], cut[1], 'WHEAT'), (cut[1], cut[2], 'MAIZE'), (cut[2], cut[3], 'SOIL BED 3')):
        for y, r in ((-.585, F_S), (.585, F_N)): box(s, ((a+b)/2, y, .34), (.56, .012, .15), PAINT, WHITE_); text(s, t, .075, ((a+b)/2, y+math.copysign(.0075, y), .34), r, UP, PAINT, FERN, 1)
    for y in (-.28, .28): box(s, ((x0+x1)/2, y, 2.80), (x1-x0, .20, .07), PAINT, WHITE_, .015); box(s, ((x0+x1)/2, y, 2.76), (x1-x0-.1, .10, .02), GROW)
    [cyl(s, (x, y, 2.83), (x, y, 3.32), .008, None, 5, PAINT, STEEL) for x in (3.5, 6., 8.3, 10.7) for y in (-.28, .28)]
    for x in (4.4, 7.0, 9.7): cyl(s, (x, 0, 3.1), (x, 0, 2.62), .012, None, 6, PAINT, WHITE_); blob(s, (x, 0, 2.60), (.03, .03, .03), PAINT, BLUE_, 1, 8)
def pipes_(s, col, k):
    """berries in stepped pipes under the glass"""
    x0, x1 = 2.0, 12.4; P = ((2.28, .42), (2.52, .70), (2.76, .98)); cbox(col, (x0, 2.18, 0), (x1, Y1, 1.05))
    for i in range(6): x = x0+.2+i*(x1-x0-.4)/5; cyl(s, (x, 2.24, 0), (x, 2.80, .98), .020, None, 8, PAINT, STEEL); cyl(s, (x, 2.80, 0), (x, 2.80, .98), .020, None, 8, PAINT, STEEL)
    for q, (y, z) in enumerate(P):
        cyl(s, (x0, y, z), (x1, y, z), .062, None, 14, PAINT, WHITE_); [cyl(s, (x, y, z), (x+a*.03, y, z), .070, None, 14, PAINT, FERN) for x, a in ((x0, 1), (x1, -1))]; q < 2 and limb(s, [(x1-.05 if q else x0+.05, y, z), (x1-.05 if q else x0+.05, y+.12, z+.14), (x1-.05 if q else x0+.05, y+.24, z+.28)], .03, FERN, FERN)
        for i in range(30): x = x0+.22+i*(x1-x0-.44)/29; cyl(s, (x, y, z+.05), (x, y, z+.07), .035, None, 8, PAINT, BLK); berries(s, x, y, z+.07, k.uniform(.13, .17), LEAF, k, -math.pi/2)
def bench(s, col, k):
    a, b = 1.55, 6.05; y = WALL_Y; solid(s, col, (a, y, .06), (b, y+.56, .88), SKIN, SAGE); box(s, ((a+b)/2, y+.26, .03), (b-a-.06, .5, .06), PAINT, BLK); box(s, ((a+b)/2, y+.29, .90), (b-a+.04, .62, .05), PAINT, WOOD, .012); n = 5; w = (b-a)/n
    for i in range(n): x = a+(i+.5)*w; box(s, (x, y+.57, .36), (w-.05, .025, .52), SKIN, (.52, .64, .50), .008); box(s, (x, y+.57, .74), (w-.05, .025, .18), SKIN, (.52, .64, .50), .008); [box(s, (x, y+.595, z), (.22, .02, .02), PAINT, STEEL) for z in (.56, .76)]
    # seedlings under a lamp
    for i in range(3):
        x = 2.0+i*.56; box(s, (x, y+.30, .945), (.50, .34, .04), PAINT, BLK, .005); box(s, (x, y+.30, .966), (.46, .30, .006), CLOTH, SOIL)
        for p in range(8):
            for q in range(5): X, Y = x-.20+p*.057, y+.18+q*.06; [leaf(s, (X, Y, .97+.02*i), D2(k.uniform(0, 3)+t*3.14), .022+.008*i, .016+.004*i, .7, .3, LIME, 1) for t in (0, 1)]; cyl(s, (X, Y, .965), (X, Y, .972+.02*i), .002, None, 3, CLOTH, LIME, False)
    box(s, (2.56, y+.30, 1.36), (1.72, .22, .05), PAINT, WHITE_, .012); box(s, (2.56, y+.30, 1.33), (1.62, .12, .015), GROW); [cyl(s, (x, y+.02, 1.36), (x, y+.22, 1.36), .010, None, 6, PAINT, STEEL) for x in (1.9, 3.2)]
    # pots, scoop, scales
    for i in range(5): z = .925+i*.035; cyl(s, (3.78, y+.24, z), (3.78, y+.24, z+.10), .062, .078, 14, PAINT, (.50, .20, .09)); cyl(s, (3.78, y+.24, z+.085), (3.78, y+.24, z+.103), .083, None, 14, PAINT, (.55, .23, .10))
    for i, h in enumerate((.36, .26, .42)): plant(s, 4.12+i*.30, y+.22+.08*(i % 2), .925, h, k)
    box(s, (5.72, y+.28, .955), (.30, .26, .06), PAINT, WHITE_, .012); box(s, (5.72, y+.26, 1.0), (.26, .20, .012), PAINT, STAIN); box(s, (5.72, y+.415, .955), (.12, .006, .03), GREEN)
    # tools on a board, screens
    box(s, (5.25, y+.015, 1.78), (1.50, .03, .86), PAINT, WOOD)
    for i, (c, L) in enumerate((((.60, .06, .04), .15), (OCH, .19), (FERN, .15), ((.60, .06, .04), .22), (BLUE_, .15), (OCH, .17))): x = 4.68+i*.23; cyl(s, (x, y+.055, 1.98), (x, y+.055, 2.10), .016, None, 8, PAINT, c); cyl(s, (x, y+.055, 1.98), (x, y+.055, 1.98-L*.5), .007, None, 6, PAINT, STEEL); (surf(s, lambda u, v: V((x+(u-.5)*.075*(1-v**3), y+.05+.02*abs(u-.5), 1.98-L*.5-L*.9*v)), 4, 4, PAINT, STEEL, True) if i % 2 == 0 else [cyl(s, (x+q*.022, y+.055, 1.98-L*.5), (x+q*.022, y+.055, 1.98-L), .005, .003, 5, PAINT, STEEL) for q in (-1, 0, 1)]+[box(s, (x, y+.055, 1.98-L*.5), (.06, .012, .012), PAINT, STEEL)])
    [cyl(s, (4.70+i*.26, y+.035, 1.50), (4.70+i*.26, y+.075, 1.50), .06, None, 14, PAINT, (.12, .30, .14)) for i in range(5)]; display(s, 'crop', (2.45, y, 1.98), F_N, UP, 1.40, .70, 10, .025); display(s, 'plant', (3.75, y, 1.90), F_N, UP, .80, .80, 6, .025)
def algae(s, col):
    x0, n, g = 6.75, 7, .54; y = WALL_Y+.30; x1 = x0+(n-1)*g; solid(s, col, (x0-.30, WALL_Y, 0), (x1+.30, WALL_Y+.60, .40), SKIN, (.44, .40, .33)); box(s, ((x0+x1)/2, y, .42), (x1-x0+.64, .64, .04), PAINT, STAIN, .01); box(s, ((x0+x1)/2, y, 2.50), (x1-x0+.60, .56, .22), PAINT, WHITE_, .03); cbox(col, (x0-.2, WALL_Y, .4), (x1+.2, y+.2, 2.6)); box(s, ((x0+x1)/2, WALL_Y+.02, 1.45), (x1-x0+.5, .03, 1.86), PAINT, (.10, .13, .11)); k = random.Random(3)
    for i in range(n):
        x = x0+i*g; c = shade((.16, .56, .10), (1.25, 1, .8, 1.1, .7, 1, 1.3)[i]); cyl(s, (x, y, .44), (x, y, .52), .20, None, 24, PAINT, GUN); cyl(s, (x, y, 2.31), (x, y, 2.40), .20, None, 24, PAINT, GUN); cyl(s, (x, y, .525), (x, y, 2.16), .145, None, 20, PAINT, c); cyl(s, (x, y, .52), (x, y, 2.31), .175, None, 24, GLASS, OFF, False); cyl(s, (x, y, .518), (x, y, .526), .172, None, 24, GREEN, OFF); cyl(s, (x, y, 2.304), (x, y, 2.312), .172, None, 24, GREEN, OFF)
        for j in range(16): a = k.uniform(-2.9, -.2)+math.pi; ball(s, (x+.150*math.cos(a), y+.150*math.sin(a), k.uniform(.6, 2.1)), k.uniform(.007, .014), (.60, .85, .50), 5, 3)
        limb(s, [(x, y, 2.6), (x, y, 2.78), (x, WALL_Y+.05, 2.78)], .03, WHITE_, FERN)
    display(s, 'life', (x1, WALL_Y+.60, .20), F_N, UP, .28, .28, 0, .012); text(s, 'ALGAE   1.8 KG OXYGEN A DAY', .085, ((x0+x1)/2, y+.283, 2.50), F_N, UP, PAINT, FERN, 1)
def seeds(s, col):
    a, b = 10.75, 12.95; y = WALL_Y; f = y+.44; solid(s, col, (a, y, 0), (b, f, 2.2), SKIN, SAGE, .02); nx, nz = 9, 11; w, h = (b-a-.12)/nx, 1.92/nz
    for i in range(nx):
        for j in range(nz): x, z = a+.06+(i+.5)*w, .14+(j+.5)*h; out = .06 if (i, j) in ((3, 6), (7, 4)) else 0; box(s, (x, f+.008+out/2, z), (w-.018, .018+out, h-.018), PAINT, shade(WOOD, .85+.3*((i*7+j*5) % 4)/3)); box(s, (x, f+.019+out, z+.03), (w*.5, .004, .035), PAINT, WHT); cyl(s, (x, f+.017+out, z-.035), (x, f+.036+out, z-.035), .010, .012, 6, PAINT, OCH)
    text(s, 'SEED LIBRARY', .12, W((a+b)/2, 2.36)+NORTH*.003, F_N, UP, PAINT, FERN, 1)
def fish(s, col, k):
    x0, y0, y1 = TANK; x1 = HX-.05; z0, z1, zw = .62, 1.86, 1.72; solid(s, col, (x0, y0, 0), (x1, y1, z0), SKIN, (.44, .40, .33)); cbox(col, (x0, y0, z0), (x1, y1, 2.2)); box(s, ((x0+x1)/2, (y0+y1)/2, z0+.02), (x1-x0+.05, y1-y0+.05, .05), PAINT, GUN, .01); X, Y = (x0+x1)/2, (y0+y1)/2; e = .04
    s.face([(x1-.02, y0+e, z0), (x1-.02, y1-e, z0), (x1-.02, y1-e, z1), (x1-.02, y0+e, z1)][::-1], PAINT, (.04, .20, .24)); s.face([(x0+e, y0+e, z0+.10), (x1, y0+e, z0+.10), (x1, y1-e, z0+.10), (x0+e, y1-e, z0+.10)], CLOTH, (.36, .30, .20))
    for f in ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]): s.face(f, GLASS); s.face(f[::-1], GLASS)
    f = [(x0+.01, y0+.01, zw), (x1, y0+.01, zw), (x1, y1-.01, zw), (x0+.01, y1-.01, zw)]; s.face(f, WATER); s.face(f[::-1], WATER)
    for x, y in ((x0, y0), (x0, y1), (x1-.03, y0), (x1-.03, y1)): box(s, (x, y, (z0+z1)/2), (.05, .05, z1-z0), PAINT, GUN)
    box(s, (X, Y, 2.02), (x1-x0+.06, y1-y0+.06, .10), PAINT, WHITE_, .02); [box(s, (X, Y+q*1.0, 1.965), (.70, 1.2, .012), STRIP) for q in (-.8, .8)]; [box(s, (x, y, 1.92), (.05, .05, .14), PAINT, GUN) for x in (x0, x1-.03) for y in (y0, Y, y1)]
    for i in range(14): p = V((k.uniform(x0+.2, x1-.15), k.uniform(y0+.2, y1-.2), z0+.10)); [leaf(s, p, D2(k.uniform(0, 6)), .3, .035, k.uniform(1.5, 2.8), .3, shade((.10, .36, .12), k.uniform(.7, 1.3)), 3) for _ in range(4)]
    for i in range(9): blob(s, (k.uniform(x0+.2, x1-.2), k.uniform(y0+.2, y1-.2), z0+.12), (k.uniform(.05, .12), k.uniform(.05, .10), .05), PAINT, shade(GREY, k.uniform(.6, 1.1)), 1, 8)
    for i in range(16):
        o = V((k.uniform(x0+.18, x1-.25), k.uniform(y0+.3, y1-.3), k.uniform(z0+.35, zw-.18))); sg = k.choice((-1, 1)); L = k.uniform(.10, .17); c = k.choice(((.80, .26, .03), (.80, .26, .03), (.42, .46, .48), (.85, .80, .70))); blob(s, o, (L*.22, L*.62, L*.34), PAINT, c, 1, 10); t = o-V((0, sg*L*.55, 0))
        for f in ([t, t+V((0, -sg*L*.45, L*.30)), t+V((0, -sg*L*.30, 0))], [t, t+V((0, -sg*L*.30, 0)), t+V((0, -sg*L*.45, -L*.30))], [o+UP*L*.28+V((0, L*.2, 0)), o+UP*L*.28-V((0, L*.3, 0)), o+UP*L*.52-V((0, sg*L*.12, 0))]): s.face(f, PAINT, shade(c, .8)); s.face(f[::-1], PAINT, shade(c, .8))
        [blob(s, o+V((q*L*.15, sg*L*.42, L*.08)), (.006,)*3, PAINT, BLK, 1, 6) for q in (-1, 1)]
    display(s, 'water', (x0, Y+1.1, .34), F_W, UP, .38, .38, 0, .014); text(s, 'FEED ONCE A DAY', .10, (x0-.004, Y, .40), F_W, UP, PAINT, WHITE_, 1); text(s, 'THEY LIE', .06, (x0-.004, Y, .26), F_W, UP, PAINT, WHITE_, 1); [cyl(s, (x0, Y-.9-.14*i, .34), (x0-.03, Y-.9-.14*i, .34), .035, None, 12, PAINT, c) for i, c in enumerate((BLUE_, OCH, FERN))]
    for q in (-1.2, .9): limb(s, [(x1-.15, Y+q, 2.05), (x1-.15, Y+q, 2.55), (x1, Y+q, 2.55)], .05, BLUE_, GUN)
def hive(s, col):
    x, y = 13.35, 2.45; cbox(col, (x-.33, y-.32, 0), (x+.33, y+.32, 1.35)); [box(s, (x+a*.24, y+b*.22, .12), (.06, .06, .24), PAINT, WOOD) for a in (-1, 1) for b in (-1, 1)]; box(s, (x, y, .27), (.62, .60, .06), PAINT, WOOD, .01)
    for i, c in enumerate(((.80, .62, .16), WHITE_, (.80, .62, .16))): z = .30+i*.29; box(s, (x, y, z+.14), (.54, .52, .275), PAINT, c, .012); box(s, (x, y-.265, z+.18), (.16, .02, .035), PAINT, shade(c, .6))
    box(s, (x, y, 1.21), (.60, .58, .07), PAINT, STAIN, .02); box(s, (x, y-.262, .325), (.30, .012, .022), PAINT, BLK); box(s, (x, y-.31, .30), (.34, .12, .015), PAINT, WOOD); text(s, 'BEES', .09, (x, y-.2665, .75), F_S, UP, PAINT, FERN, 1)
    cyl(s, (x, y+.1, 1.24), (x, y+.1, 2.98), .03, None, 10, GLASS, OFF)

# ================================================================== SETTINGS
def bee(s, p, k): d = D2(k.uniform(0, 6)); o = V(p); blob(s, o, (.010, .010, .008), CLOTH, (.70, .42, .04), 1, 6); blob(s, o-d*.011, (.008, .008, .007), CLOTH, BLK, 1, 6); [leaf(s, o+UP*.006, V((-d.y*q, d.x*q, 0)), .020, .012, .5, .0, WHT, 1) for q in (-1, 1)]
def crate(s, x, y, z, a, what, k):
    turned(s, x, y, a, z)
    for q in (-1, 1): [box(s, (0, q*.19, .05+j*.09), (.58, .016, .07), PAINT, shade(WOOD, 1.1), .003) for j in range(3)]; [box(s, (q*.28, 0, .05+j*.09), (.016, .37, .07), PAINT, WOOD, .003) for j in range(3)]
    box(s, (0, 0, .015), (.56, .37, .02), PAINT, WOOD)
    for i in range(3):
        for j in range(2):
            X, Y = -.17+i*.17, -.085+j*.17
            if what == 'leaf': lettuce(s, X, Y, .17, .14, (LIME, PLUM, LEAF)[(i+j) % 3], k)
            else: [blob(s, (X+k.uniform(-.05, .05), Y+k.uniform(-.05, .05), .14+q*.03), (.045,)*3, PAINT, {'orange': (.80, .30, .02), 'tomato': (.68, .05, .02)}[what], 1, 8) for q in range(4)]
    s.mat(M())
def can(s, x, y, z, a, c=(.10, .36, .16)):
    turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .22), .10, .09, 16, PAINT, c); cyl(s, (.08, 0, .05), (.30, 0, .26), .018, .012, 8, PAINT, c); cyl(s, (.29, 0, .25), (.33, 0, .285), .016, .04, 12, PAINT, STEEL); P = [V((-.09+.02*math.cos(t), 0, .12))+V((-.11*math.sin(t), 0, -.09*math.cos(t))) for t in [math.pi*i/6 for i in range(7)]]; [cyl(s, p, q, .009, None, 6, PAINT, c, False) for p, q in zip(P, P[1:])]; s.mat(M())
def drone(s, x, y, z, a):
    """pollinating drone, hand sized"""
    turned(s, x, y, a, z); blob(s, (0, 0, 0), (.05, .035, .022), PAINT, (.80, .56, .05), 1, 10); box(s, (.052, 0, 0), (.006, .02, .008), STRIP); cyl(s, (0, 0, -.02), (0, 0, -.05), .004, .012, 8, CLOTH, WHT)
    for p in (-1, 1):
        for q in (-1, 1): cyl(s, (0, 0, .006), (p*.075, q*.075, .015), .005, None, 5, PAINT, BLK); cyl(s, (p*.075, q*.075, .010), (p*.075, q*.075, .024), .008, None, 8, PAINT, BLK); [s.face([(p*.075+.045*math.cos(t), q*.075+.045*math.sin(t), .025) for t in [2*math.pi*i/14 for i in range(14)]][::g], GLASS) for g in (1, -1)]
    s.mat(M())
def sack(s, x, y, z, a, t): turned(s, x, y, a, z); blob(s, (0, 0, .09), (.32, .21, .10), CLOTH, (.52, .42, .28), .55, 16); text(s, t, .08, (0, 0, .193), EAST, NORTH, PAINT, FERN, 1); s.mat(M())
def cart(s, x, y, a):
    turned(s, x, y, a)
    for z in (.24, .72): box(s, (0, 0, z), (1.25, .50, .04), PAINT, SAGE, .01)
    for p in (-1, 1): [cyl(s, (p*.58, q*.22, .10), (p*.58, q*.22, .72 if p > 0 else 1.0), .016, None, 8, PAINT, STEEL) or castor(s, p*.58, q*.22) for q in (-1, 1)]
    cyl(s, (-.58, -.24, 1.0), (-.58, .24, 1.0), .018, None, 8, PAINT, BLK); s.mat(M())
def glow(s, x, y, z, k):
    """something not from Earth, under a dome"""
    cyl(s, (x, y, z), (x, y, z+.05), .24, None, 28, PAINT, CASE); cyl(s, (x, y, z+.05), (x, y, z+.10), .15, .13, 20, CLOTH, (.05, .04, .07)); n = 24
    dome = lambda t, h: V((x+.22*math.cos(t)*(1 if h < .7 else math.sqrt(max(0, 1-((h-.7)/.3)**2))), y+.22*math.sin(t)*(1 if h < .7 else math.sqrt(max(0, 1-((h-.7)/.3)**2))), z+.05+.62*h)); [surf(s, lambda u, v: dome((1 if g else -1)*2*math.pi*u, v), n, 12, GLASS, OFF) for g in (0, 1)]
    for i in range(6): a = i*1.05; P = [V((x, y, z+.10)), V((x, y, z+.26+.03*(i % 3)))+D2(a)*.05, V((x, y, z+.34+.05*(i % 3)))+D2(a)*.10, V((x, y, z+.30+.05*(i % 3)))+D2(a)*.145]; stalk(s, P, .010, .005, (.20, .05, .26), 6); blob(s, P[-1]-UP*.03, (.022, .022, .030), STRIP if i % 2 else GROW, OFF, 1, 8)
    for i in range(9): leaf(s, (x, y, z+.10), D2(i*.7), .16, .05, .6, .5, shade((.14, .06, .30), k.uniform(.8, 1.4)), 3)
    box(s, (x, y+.245, z+.025), (.20, .012, .045), PAINT, YEL); text(s, 'HUMS AT NIGHT', .020, (x, y+.2515, z+.025), F_N, UP, PAINT, BLK, 1)
def setting(s, kind):
    k = random.Random('hy'+kind); top = .925; y = WALL_Y
    if kind == 'A':
        cart(s, -4.6, 1.02, .06); crate(s, -4.90, 1.02, .74, .1, 'leaf', k); crate(s, -4.28, 1.05, .74, .0, 'tomato', k); crate(s, -4.6, 1.03, .26, .05, 'orange', k); crate(s, -1.95, .35, 0, .4, 'orange', k); crate(s, 4.0, 1.25, 0, -.2, 'leaf', k)
        can(s, 4.95, y+.32, top, 2.4); can(s, 1.55, .42, 0, .6, OCH); mug(s, 3.45, y+.42, top, OCH); cat(s, TREE[0]+.62, TREE[1]-.70, .462); [bee(s, (k.uniform(12.6, 13.6), k.uniform(1.6, 2.1), k.uniform(.5, 1.6)), k) for _ in range(10)]; [bee(s, (k.uniform(-1, 1), k.uniform(.6, 2.0), k.uniform(1.8, 2.8)), k) for _ in range(6)]
    elif kind == 'B':
        rw = lambda x, y, z, dx, dy, n, j: [(x+dx*i/n+k.uniform(-j, j), y+dy*i/n+k.uniform(-j, j), z(i/n)) for i in range(n+1)]
        for x, L in ((-11, 5), (-7, 6), (-3, 5), (2.5, 6), (7, 5)): vine(s, rw(x, .75+k.uniform(-.1, .1), lambda t: 3.06+.02*math.sin(9*t), L, 0, 12, .06), k, .24, .09, flowers=.12)
        for i in range(44):                                          # hanging in the aisles, clear of head height
            x = -12.4+i*.56+k.uniform(-.2, .2); y0 = (-1.45, 1.05)[i % 2]+k.uniform(-.45, .45); L = k.uniform(.45, .95) if abs(x) > 1.2 else k.uniform(.2, .4); vine(s, [(x+k.uniform(-.04, .04), y0+k.uniform(-.05, .05), 3.26-L*q/4) for q in range(5)], k, .19, .10, flowers=.10)
        for x, y0 in ((-13.1, 1.95), (-2.45, -.75), (-2.5, 1.95), (1.35, 2.5), (2.75, -.75), (2.8, .75), (11.35, -.35), (12.7, 2.55), (-13.2, -2.5), (-1.45, -2.6)): [leaf(s, (x, y0, 0), D2(q*.7+x), k.uniform(.45, .75), .17, k.uniform(1., 1.7), .9, shade(DEEP, k.uniform(.8, 1.5)), 4) for q in range(9)]
        for x, a in ((-10.5, 2.5), (-6., -2.5), (4.2, 2.2), (8.6, 2.6)): vine(s, rw(x, -1.75, lambda t: .03, a, .75, 9, .09), k, .26, .08, flowers=.14)
        for x in (-11.9, -10.7, -9.4, -8.2, -7.1, -5.8, -4.6, -3.4): vine(s, [(x+.18*math.sin(q*1.4+x), .125, .12+q*.23) for q in range(10)], k, .21, .08, flowers=.08); vine(s, [(x+.9+.2*math.sin(q+x), y+.645, .1+q*.25) for q in range(9)], k, .20, .09)
        for x in (-1.6, 1.62, 6.3): vine(s, [(x+.10*math.sin(q*1.1), y+.03, .05+q*.27) for q in range(11)], k, .22, .07, flowers=.14)
        pumpkin(s, 10.45, 0, .52, .50); vine(s, [(10.95, .5, .60), (11.2, .7, .30), (11.4, .9, .04), (12.1, 1.2, .03), (12.6, .9, .03)], k, .24, .10); pumpkin(s, 11.75, .72, 0, .24)
        [leaf(s, (TREE[0]+k.uniform(-1.6, 1.6), TREE[1]-1.2+k.uniform(-.8, .5), .008+i*.0004), D2(k.uniform(0, 6)), .10, .05, .02, .0, shade((.45, .36, .06), k.uniform(.6, 1.2)), 1) for i in range(40)]
        turned(s, -1.95, -.35, .25); [cyl(s, (q*.22, 0, 0), (q*.16, 0, 1.0), .014, None, 6, PAINT, WOOD) for q in (-1, 1)]; box(s, (0, -.02, .78), (.56, .03, .36), PAINT, WHITE_, .008); text(s, 'PLEASE PRUNE', .066, (0, -.0365, .84), F_S, UP, PAINT, FERN, 1); text(s, 'SOMEONE', .066, (0, -.0365, .72), F_S, UP, PAINT, (.60, .05, .04), 1); s.mat(M())
    else:
        glow(s, 5.25, y+.29, top, k); [drone(s, -11.6+i*1.75, 1.85+.12*(i % 2), 1.25+.35*(i % 3), i*1.1) for i in range(6)]; [drone(s, 4.4+i*2.1, .85, 1.35+.3*(i % 2), 2+i) for i in range(3)]
        for i in range(3): sack(s, 12.2-.04*i, -1.55+.03*i, .19*i, .1-.15*i, 'PEAT')
        sack(s, 11.6, -1.75, 0, 1.3, 'PEAT'); cart(s, -7.4, -1.62, -.04)
        for i in range(3):
            x = -7.8+i*.40; box(s, (x, -1.62, .765), (.36, .40, .045), PAINT, BLK, .005); box(s, (x, -1.62, .789), (.32, .36, .006), CLOTH, SOIL); [basil(s, x-.12+p*.08, -1.62-.13+q*.09, .79, .05+.015*i, (LIME, LEAF, PLUM)[i], k) for p in range(4) for q in range(4)]
        box(s, (-7.4, -1.62, .30), (.9, .36, .08), PAINT, WHITE_, .01); mug(s, 3.4, y+.40, top, TEAL); can(s, 12.4, 1.35, 0, 3.6)
        for i, t in enumerate(('X-12', 'X-13', 'X-14')): x = 4.0+i*.5; cyl(s, (x, -.50, .52), (x, -.50, .74), .006, None, 5, PAINT, WOOD); box(s, (x, -.505, .76), (.13, .010, .08), PAINT, YEL); text(s, t, .035, (x, -.5105, .76), F_S, UP, PAINT, BLK, 1)
LAMPS = [((-11.2, -1.45, 2.7), .85, 6.5, 'p'), ((-7.5, -1.45, 2.7), .9, 7, 'p'), ((-10, 1.2, 2.75), .8, 7, 'w'), ((-5.5, 1.1, 2.75), .9, 7, 'w'), ((-3.6, -1.45, 2.7), .7, 6, 'p'), ((0, -.75, 2.85), 1., 7, 'w'), ((3.9, -1.5, 2.75), .8, 6.5, 'w'), ((7.0, 0, 2.55), .9, 6, 'p'), ((8.4, -1.75, 1.7), .5, 4.5, 'g'), ((8.0, 1.6, 2.75), .8, 7, 'w'), ((12.2, .2, 2.75), .9, 6.5, 'w')]
VIEWS = {'door': ((-.3, -2.5, 1.7), (.1, 1.4, 1.5), 15, 0), 'racks': ((-1.9, -1.45, 1.7), (-9, -1.3, 1.25), 16, 0), 'glass': ((-2.4, 1.0, 1.7), (-9, 1.5, 1.35), 16, 2), 'beds': ((1.6, -1.6, 1.75), (9, .2, 1.05), 16, 0), 'algae': ((5.6, -1.0, 1.7), (9.6, -3, 1.3), 17, 0), 'fish': ((10.9, 1.4, 1.65), (13.6, -.3, 1.15), 17, 0), 'wild': ((-2.0, .95, 1.75), (-9, .4, 1.6), 16, 1), 'wild2': ((1.5, 1.0, 1.8), (10.5, .1, 1.2), 16, 1), 'glow': ((4.3, -1.75, 1.45), (5.35, -2.75, 1.15), 24, 2), 'bench': ((3.6, -.95, 1.7), (3.9, -3, 1.4), 16, 2)}
