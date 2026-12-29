"""Observation room: a dark room for looking out. A brass orrery in the middle, a great telescope, stargazing steps, loungers at the glass, a wall of odd sightings, meteorites and a cocoa bar. Constellations on the ceiling.
Room space as in mess.py, x from -14.25 to 14.25. Three settings: A quiet watch, B meteor night, C something looked back."""
import mess, cabin
from mess import *
from medbay import limb, castor, bottle
from lounge import cloth, extrude, bowl, book, pillow, glass, lamp
from gym import tube, ring
from mach import label, cone, cloth_p
_obox = obox
def obox(*a, **k): _obox(*a, **{**k, 'bottom': True})          # most boards here can be seen from behind
HX = 14.25; WINX = [1.6*(i-8.5) for i in range(18)]; WALL_Y = -HY+.06; Y1 = HY-.08; shutter = cabin.shutter; BLINDS = True      # the hull gives each room 17 of the 18 windows
NIGHT = (.050, .065, .15); DUSK = (.10, .12, .24); BRASS = (.56, .37, .11); WALNUT = (.24, .12, .055); INK = (.010, .013, .035); MUST = (.66, .40, .07); TEAL_ = (.05, .26, .28); PLUM = (.26, .07, .17); CREAM_ = (.74, .69, .56); IRON = (.08, .08, .10); PALE = (.62, .68, .86); CORK = (.50, .31, .15); PAPER = (.80, .77, .66); SKIN_ = (.16, .60, .56); SUCK = (.95, .62, .66)
COLOUR = {'b': [.50, .64, 1], 'w': [1, .78, .50], 'v': [.72, .52, 1], 's': [1, .70, .32]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
ORR = (0., .35); SUN = 1.52; SC = (7.2, .55, 1.50); SD = V((0, math.cos(.30), math.sin(.30))); EYE = -5.6
LOUNGE = (-7.2, -5.6, -4.0, -2.4); VIEWER = (-12.0, -8.8, 4.0); PIT = (-14.18, -9.40)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, NIGHT, BRASS, (CLOTH, (.030, .036, .085)), SKIN); windows(s, col, HX, WINX, NIGHT, BRASS, SKIN); ceiling(s, HX, 0, [-12, -7.2, 7.2, 12], (), (), (DUSK, NIGHT, WALNUT), (PAINT, INK), (), SKIN)
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)): panels(s, a, b)
    box(s, (0, Y1-.02, 1.02), (2*HX-.12, .05, .05), PAINT, BRASS, .008); [box(s, (x, y, 3.0), (2*HX-1.4, .05, .05), PAINT, BRASS) or box(s, (x, y-k*.05, 3.04), (2*HX-1.6, .03, .02), STRIP) for x, y, k in ((0, -2.1, -1), (0, 2.1, 1))]
    sky(s); floor(s); orrery(s, col); scope_mount(s, col); steps(s, col); [recliner(s, col, x, 1.05, (MUST, TEAL_, PLUM, MUST)[i]) for i, x in enumerate(LOUNGE)]; [side_table(s, col, x, 1.02) for x in (-6.4, -3.2)]; [viewer(s, col, x) for x in VIEWER]
    sightings(s, col); atlas(s, col); stones(s, col); cocoa(s, col); bench(s, col); posters(s); galaxy(s); moons(s); mobile(s); footlights(s)
def panels(s, a, b):
    n = round((b-a)/.62); w = (b-a)/n; box(s, ((a+b)/2, WALL_Y+.012, .52), (b-a, .024, 1.04), PAINT, shade(WALNUT, .55)); box(s, ((a+b)/2, WALL_Y+.03, 1.05), (b-a, .06, .05), PAINT, BRASS, .008)
    for i in range(n): x = a+(i+.5)*w; box(s, (x, WALL_Y+.028, .55), (w-.05, .02, .84), PAINT, shade(WALNUT, .9+.2*((i*5) % 3)/2), .006); box(s, (x, WALL_Y+.040, .55), (w-.18, .008, .68), PAINT, shade(WALNUT, .72))
def footlights(s): [box(s, (x, WALL_Y+.05, .10), (.16, .03, .05), PAINT, BRASS) or box(s, (x, WALL_Y+.067, .095), (.12, .006, .022), BAY) for x in [-8.4+i*1.6 for i in range(5)]+[1.6+i*1.6 for i in range(8)]]
def dot(s, p, r, up=False, mat=STRIP, c=OFF, n=5): p = V(p); s.face([p+V((r*math.cos((1 if up else -1)*q*2*math.pi/n), r*math.sin((1 if up else -1)*q*2*math.pi/n), 0)) for q in range(n)], mat, c)
def line(s, p, q, w, mat=PAINT, c=BRASS, up=False):
    """flat strip on a floor or ceiling"""
    p, q = V(p), V(q); d = (q-p).normalized(); n = UP.cross(d)*w/2; f = [p-n, q-n, q+n, p+n]; s.face(f if up else f[::-1], mat, c)
STARS = {'THE CAT': (((0, 0), (0, .8), (.25, .55), (.55, .55), (.8, .8), (.8, 0), (.4, -.25), (1.5, -.5), (2.3, -.4), (2.6, .3)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (6, 7), (7, 8), (8, 9))),
         'THE TEAPOT': (((0, 0), (1.2, 0), (1.45, .6), (1.0, 1.1), (.2, 1.1), (-.25, .6), (1.95, 1.05), (-.75, .75), (-.65, .2), (.6, 1.35)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (2, 6), (5, 7), (7, 8), (8, 0), (3, 9), (9, 4))),
         'THE SPANNER': (((0, 0), (.3, .4), (.8, .3), (2.0, .9), (2.2, 1.35), (2.65, 1.45), (2.5, 1.0), (2.8, .8), (-.1, .5), (.35, -.1)), ((8, 1), (1, 2), (2, 9), (2, 3), (3, 4), (4, 5), (3, 7), (6, 5), (9, 0))),
         'THE LOST SOCK': (((0, 0), (0, 1.2), (.6, 1.2), (.65, .45), (1.5, .3), (1.7, -.05), (1.4, -.3), (.3, -.3)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0))),
         'THE WHALE': (((0, 0), (.6, .5), (1.5, .6), (2.3, .25), (2.9, .5), (3.2, .95), (3.3, .2), (1.6, -.25), (.5, -.3)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (3, 7), (7, 8), (8, 0)))}
def sky(s):
    z = 3.316; k = random.Random(4); cx = HX-.75
    for i in range(520): dot(s, (k.uniform(-cx, cx), k.uniform(-1.95, 1.95), z), k.choice((.005, .006, .006, .009, .013)), False, k.choice((STRIP, STRIP, STRIP, BAY)))
    for (name, (P, L)), (x, y) in zip(STARS.items(), ((-12.6, -.1), (-7.9, -.6), (-3.6, -.7), (3.1, -.5), (8.2, -.2))):
        q = [V((x+a, y+b, z-.003)) for a, b in P]; [line(s, q[a].lerp(q[b], .07), q[a].lerp(q[b], .93), .011, PAINT, (.34, .42, .72)) for a, b in L]; [dot(s, p-UP*.002, .032, False, STRIP, OFF, 8) or dot(s, p-UP*.001, .055, False, PAINT, (.22, .28, .55), 10) for p in q]
        text(s, name, .15, (x+.8, y-.72 if y > -.55 else y+1.75, z-.004), EAST, SOUTH, PAINT, (.86, .64, .26), 1)
def floor(s):
    """brass orbits set in the carpet round the orrery, a compass rose, and the ship's own course"""
    X, Y = ORR; z = .005
    for r in (1.62, 2.10, 2.62, 3.20):
        n = 96; P = [(X+r*math.cos(2*math.pi*i/n), Y+r*math.sin(2*math.pi*i/n)) for i in range(n+1)]; [line(s, (*a, z), (*b, z), .022, PAINT, BRASS, True) for a, b in zip(P, P[1:]) if all(abs(q[1]) < HY-.16 for q in (a, b))]
    for i in range(16): t = i*math.pi/8; r = 2.10 if i % 2 else 2.55; a = V((X, Y, z+.001))+D2(t)*1.36; b = V((X, Y, z+.001))+D2(t)*r; n = UP.cross(D2(t))*(.05 if i % 2 else .10); m = a.lerp(b, .3); abs(b.y) < 2.8 and (s.face([a, m-n, b], PAINT, BRASS), s.face([a, b, m+n], PAINT, shade(BRASS, .55)))
    for r, t, q, c in ((1.62, .5, .09, TEAL_), (2.10, 5.7, .12, (.60, .20, .08)), (2.62, 3.3, .15, (.62, .46, .22)), (3.20, .35, .10, (.16, .26, .60))): p = V((X, Y, z+.003))+D2(t)*r; dot(s, p, q+.02, True, PAINT, BRASS, 24); dot(s, p+UP*.001, q, True, PAINT, c, 24)
    k = random.Random(9)
    for i in range(260):
        x, y = k.uniform(-HX+.3, HX-.3), k.uniform(-2.7, 2.7)
        if math.hypot(x-X, y-Y) > 3.3: dot(s, (x, y, z), k.choice((.008, .012, .012, .020)), True, PAINT, k.choice((BRASS, (.34, .40, .62), (.60, .56, .44))))

# ---- the orrery
def orrery(s, col):
    X, Y = ORR; cbox(col, (X-1.12, Y-1.12, 0), (X+1.12, Y+1.12, 1.0)); cyl(s, (X, Y, 0), (X, Y, .12), 1.24, 1.20, 48, PAINT, WALNUT); cyl(s, (X, Y, .12), (X, Y, .15), 1.20, None, 48, PAINT, BRASS); cyl(s, (X, Y, .15), (X, Y, .17), 1.12, None, 48, PAINT, INK); k = random.Random(5)
    for _ in range(90): r, t = 1.08*math.sqrt(k.random()), k.uniform(0, 6.3); dot(s, (X+r*math.cos(t), Y+r*math.sin(t), .1715), k.choice((.006, .010)), True)
    cyl(s, (X, Y, .17), (X, Y, .34), .42, .30, 32, PAINT, BRASS); cyl(s, (X, Y, .34), (X, Y, .72), .13, .10, 24, PAINT, WALNUT); cyl(s, (X, Y, .70), (X, Y, .74), .17, None, 24, PAINT, BRASS); cyl(s, (X, Y, .74), (X, Y, SUN-.16), .030, None, 14, PAINT, BRASS); blob(s, (X, Y, SUN), (.20, .20, .20), BAY, OFF, 1, 26)
    [cyl(s, V((X, Y, SUN))+d*.19, V((X, Y, SUN))+d*(.31 if i % 2 else .27), .022, .002, 6, PAINT, BRASS) for i, d in enumerate([D2(q*math.pi/7)*math.cos(e)+UP*math.sin(e) for e in (0,) for q in range(14)])]
    # guard rail with a brass plate at the front, and a crank
    for i in range(10): p = V((X, Y, 0))+D2(math.pi*(i+.5)/5)*1.17; cyl(s, p+UP*.12, p+UP*.90, .016, None, 10, PAINT, BRASS); blob(s, p+UP*.93, (.030,)*3, PAINT, BRASS, 1, 10)
    ring(s, (X, Y, .90), EAST, NORTH, 1.17, .016, BRASS, 48); ring(s, (X, Y, .52), EAST, NORTH, 1.17, .008, BRASS, 48); obox(s, V((X, Y-1.20, .78)), EAST, V((0, .5, .87)), V((0, -.87, .5)), .46, .13, .02, PAINT, IRON, .004); u, n = V((0, .5, .87)), V((0, -.87, .5)); o = V((X, Y-1.20, .78))+n*.0215
    [text(s, t, h, o+u*q, EAST, u, PAINT, c, 1) for t, h, q, c in (('EVERYWHERE WE HAVE BEEN', .040, .055, BRASS), ('PLEASE DO NOT SPIN THE PLANETS', .030, -.010, WHT), ('THEY GET DIZZY', .030, -.065, WHT))]
def arm(r, h, R, c, kind='', start=0.):
    """one planet on its geared arm, round the origin; h is its height against the arm"""
    def f(s):
        s.mat(M.Rotation(start, 4, 'Z'))
        cyl(s, (0, 0, -.022), (0, 0, .022), .075, None, 20, PAINT, BRASS); n = 20
        for i in range(n): d = D2(2*math.pi*i/n); obox(s, d*.072, UP, UP.cross(d), d, .018, .006, .014, PAINT, BRASS)
        cyl(s, (0, 0, 0), (r, 0, 0), .011, .008, 8, PAINT, BRASS); cyl(s, (-.22, 0, 0), (0, 0, 0), .009, None, 8, PAINT, BRASS); blob(s, (-.23, 0, 0), (.035,)*3, PAINT, BRASS, 1, 10); cyl(s, (r, 0, -.01), (r, 0, h-R*.9), .008, None, 8, PAINT, BRASS); o = V((r, 0, h)); blob(s, o, (R,)*3, PAINT, c, 1, 24)
        if kind == 'bands':
            for q, w, e in ((-.45, .10, .75), (-.12, .13, 1.35), (.25, .09, .7), (.55, .10, 1.25)): p = [(R*1.006*math.cos(math.asin(q+w*j)), R*1.006*(q+w*j)) for j in (-1, 0, 1)]; [cyl(s, o+UP*a[1], o+UP*b[1], a[0], b[0], 24, PAINT, shade(c, e), False) for a, b in zip(p, p[1:])]
        if kind == 'ring': u = V((.94, 0, .34)); [ring_flat(s, o, u, NORTH, a, b, e) for a, b, e in ((1.35*R, 1.75*R, (.62, .52, .34)), (1.82*R, 2.15*R, (.44, .34, .22)))]
        if kind == 'land': [blob(s, o+V((math.cos(t)*math.cos(e), math.sin(t)*math.cos(e), math.sin(e)))*R*.80, (R*.32, R*.32, R*.28), PAINT, (.16, .34, .10), 1, 8) for t, e in ((.4, .3), (1.5, -.3), (2.7, .5), (3.6, -.1), (5.0, .1), (5.6, -.6))]; cyl(s, o, o+V((.0, R*2.1, .02)), .004, None, 5, PAINT, BRASS); blob(s, o+V((0, R*2.1, .02)), (R*.28,)*3, PAINT, (.60, .60, .58), 1, 12)
        if kind == 'holes': [blob(s, o+V((math.cos(t)*math.cos(e), math.sin(t)*math.cos(e), math.sin(e)))*R*.90, (R*q, R*q, R*q*.8), PAINT, shade(c, .6), 1, 8) for t, e, q in ((.2, .4, .2), (1.6, .0, .26), (2.9, -.4, .18), (4.0, .5, .24), (5.2, -.1, .2))]
        s.mat(M())
    return f
def ring_flat(s, o, a, b, r0, r1, c, n=36, mat=PAINT):
    q = lambda r, t: V(o)+V(a)*r*math.cos(t)+V(b)*r*math.sin(t); T = [2*math.pi*i/n for i in range(n+1)]; e = V(a).cross(V(b))*.003
    for t, u in zip(T, T[1:]): f = [q(r0, t), q(r1, t), q(r1, u), q(r0, u)]; s.face([p+e for p in f], mat, c); s.face([p-e for p in f][::-1], mat, c); s.face([q(r1, t)-e, q(r1, u)-e, q(r1, u)+e, q(r1, t)+e], mat, c); s.face([q(r0, t)+e, q(r0, u)+e, q(r0, u)-e, q(r0, t)-e], mat, c)

# ---- the great telescope; the tube itself is in SPIN
def scope_mount(s, col):
    x, y, z = SC; cbox(col, (x-.52, y-.52, 0), (x+.52, y+.52, 1.7)); cyl(s, (x, y, 0), (x, y, .10), .66, .62, 40, PAINT, WALNUT); cyl(s, (x, y, .10), (x, y, .16), .56, None, 40, PAINT, BRASS); [obox(s, V((x, y, .13))+D2(i*math.pi/24)*.555, UP, D2(i*math.pi/24+math.pi/2), D2(i*math.pi/24), .028, .016, .025, PAINT, BRASS) for i in range(48)]
    cyl(s, (x, y, .16), (x, y, .92), .30, .17, 28, PAINT, IRON); [cyl(s, (x, y, q), (x, y, q+.03), r, None, 28, PAINT, BRASS) for q, r in ((.18, .315), (.89, .20))]; label(s, (x, y-.262, .50), EAST, .34, 'BIG EDNA', BRASS, BLK, .042)
    # seat for whoever is looking, on a post with a footrest
    a, b = x, y-1.72; cyl(s, (a, b, 0), (a, b, .03), .24, .22, 24, PAINT, BRASS); cyl(s, (a, b, .03), (a, b, .42), .035, None, 14, PAINT, STEEL); cyl(s, (a, b, .42), (a, b, .50), .21, .23, 24, CLOTH, PLUM); cyl(s, (a, b, .41), (a, b, .43), .225, None, 24, PAINT, BRASS); extrude(s, [(a-.17, b-.20, .56), (a+.17, b-.20, .56), (a+.14, b-.24, .82), (a-.14, b-.24, .82)], (0, -.045, 0), CLOTH, PLUM); [cyl(s, (a+k*.10, b-.12, .44), (a+k*.10, b-.225, .60), .012, None, 8, PAINT, BRASS) for k in (-1, 1)]; cbox(col, (a-.2, b-.2, 0), (a+.2, b+.2, .5))
    # note stand
    a, b = x+1.05, y-.95; cyl(s, (a, b, 0), (a, b, .03), .18, .16, 18, PAINT, BRASS); cyl(s, (a, b, .03), (a, b, 1.02), .018, None, 10, PAINT, BRASS); u = V((0, .80, .60)); obox(s, V((a, b, 1.02)), EAST, u, V((0, -.60, .80)), .24, .17, .02, PAINT, WALNUT); obox(s, V((a, b, 1.02))+V((0, -.6, .8))*.021, EAST, u, V((0, -.60, .80)), .13, .145, .004, PAINT, PAPER); cbox(col, (a-.14, b-.14, 0), (a+.14, b+.14, 1.1)); [text(s, t, .024, V((a, b, 1.02))+V((0, -.6, .8))*.0262+u*(.10-.035*i), EAST, u, PAINT, IRON, 1) for i, t in enumerate(('02:10 STAR', '02:14 STAR', '02:20 STAR', '02:31 LUNCH', '02:50 STAR?', '02:51 BIG FISH'))]
def scope(s):
    """turns gently about its mount"""
    d = SD; e = d.cross(EAST)*-1; at = lambda a: d*a; [box(s, (k*.275, 0, -.24), (.05, .20, .66), PAINT, IRON, .012) for k in (-1, 1)]; box(s, (0, 0, -.55), (.60, .24, .07), PAINT, IRON, .012); [cyl(s, (k*.24, 0, 0), (k*.335, 0, 0), .085, None, 22, PAINT, BRASS) for k in (-1, 1)]
    for a, b, r0, r1, c in ((-.72, .85, .195, .205, NIGHT), (.85, 1.42, .225, .235, BRASS), (1.40, 1.47, .255, .255, BRASS), (-.76, -.70, .215, .215, BRASS), (-.03, .05, .215, .215, BRASS), (.80, .87, .235, .235, BRASS), (-.95, -.76, .10, .19, BRASS), (-1.12, -.95, .062, .062, BRASS), (-1.17, -1.12, .072, .080, BLK)): cyl(s, at(a), at(b), r0, r1, 32, PAINT, c)
    disc(s, at(1.472), EAST, e, .225, PAINT, (.10, .18, .36), 32); [disc(s, at(1.474)+EAST*a+e*b, EAST, e, r, PAINT, (.46, .60, .86), 14) for a, b, r in ((-.09, .10, .035), (-.13, .05, .018))]; [blob(s, at(.35)+EAST*.198*math.cos(t)+e*.198*math.sin(t), (.012,)*3, PAINT, BRASS, 1, 6) for t in [i*math.pi/6 for i in range(12)]]
    o = e*.29; cyl(s, at(-.70)+o, at(-.05)+o, .032, .040, 16, PAINT, BRASS); cyl(s, at(-.80)+o, at(-.70)+o, .022, None, 12, PAINT, BLK); [cyl(s, at(q)+e*.19, at(q)+o, .012, None, 8, PAINT, BRASS) for q in (-.55, -.15)]; [cyl(s, at(-.84)+EAST*k*.12, at(-.84)+EAST*k*.20, .045, None, 18, PAINT, BRASS) for k in (-1, 1)]; ring(s, EAST*.36, d, e, .17, .012, BRASS, 28); [cyl(s, EAST*.36-q*.17, EAST*.36+q*.17, .007, None, 6, PAINT, BRASS) for q in (d, e)]; cyl(s, EAST*.33, EAST*.37, .03, None, 12, PAINT, BRASS)

# ---- places to sit and look
def steps(s, col):
    """three deep carpeted steps facing the glass"""
    a, b = PIT; m = (a+b)/2; k = random.Random(3)
    for i, (y0, y1, h) in enumerate(((-1.20, -.35, .30), (-2.05, -1.20, .60), (-2.94, -2.05, .90))): solid(s, col, (a, y0, 0), (b-.08, y1, h-.03), PAINT, shade(WALNUT, .8)); box(s, (m-.04, (y0+y1)/2, h-.015), (b-a-.08, y1-y0+.02, .03), CLOTH, (TEAL_, PLUM, TEAL_)[i]); box(s, (m-.04, y1+.012, h-.018), (b-a-.08, .02, .04), PAINT, BRASS); box(s, (m-.04, y1+.018, h-.055), (b-a-.4, .024, .016), BAY); [box(s, (a+.42+j*.78, y1+.006, h-.17), (.70, .012, .17 if i else .18), PAINT, WALNUT, .004) for j in range(6)]
    extrude(s, [(b-.08, -2.94, 0), (b-.08, -.33, 0), (b-.08, -.33, .40), (b-.08, -2.94, 1.30)], (.08, 0, 0), PAINT, WALNUT); cbox(col, (b-.08, -2.94, 0), (b, -.33, 1.0)); cyl(s, V((b-.04, -.33, .415)), V((b-.04, -2.94, 1.315)), .024, None, 12, PAINT, BRASS)
    for x, y, z, t, c in ((-13.6, -2.72, .90, .2, MUST), (-12.7, -2.70, .90, -.1, PLUM), (-11.6, -2.74, .90, .15, CREAM_), (-10.3, -2.72, .90, -.2, MUST), (-13.3, -1.85, .60, .1, TEAL_), (-10.8, -1.84, .60, -.15, MUST), (-10.2, -1.86, .60, .1, CREAM_), (-12.2, -1.0, .30, -.1, PLUM)): pillow(s, x, y, z, t, c, .24, .30)
    [box(s, (x, y, z+.035), (.62, .55, .07), CLOTH, c, .025) for x, y, z, c in ((-13.2, -2.36, .90, NIGHT), (-11.2, -2.36, .90, DUSK), (-12.0, -1.55, .60, MUST), (-10.5, -1.50, .60, NIGHT), (-13.4, -.72, .30, DUSK), (-11.0, -.72, .30, PLUM))]
def recliner(s, col, x, y, c):
    cbox(col, (x-.36, y-.95, 0), (x+.36, y+.85, .55)); cyl(s, (x, y, 0), (x, y, .035), .30, .27, 28, PAINT, BRASS); cyl(s, (x, y, .03), (x, y, .24), .05, None, 14, PAINT, IRON); box(s, (x, y-.02, .27), (.52, .60, .06), PAINT, WALNUT, .015); P = [V((x, y+a, b)) for a, b in ((-1.02, .98), (-.32, .40), (.32, .47), (.92, .33))]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        d = q-p; L = d.length; d = d.normalized(); n = EAST.cross(d); obox(s, p.lerp(q, .5)-n*.05, EAST, d, n, .30, L/2-.005, .035, PAINT, WALNUT); m = 3 if i == 0 else 2
        for j in range(m): obox(s, p+d*L*(j+.5)/m-n*.015, EAST, d, n, .29, L/m/2-.006, .10, CLOTH, shade(c, 1+.10*(j % 2)), .025)
    d = (P[1]-P[0]).normalized(); n = EAST.cross(d); blob(s, P[0]+d*.17+n*.12, (.21, .10, .09), CLOTH, CREAM_, .8, 14)
    for k in (-1, 1): box(s, (x+k*.355, y-.12, .60), (.075, .56, .045), PAINT, WALNUT, .015); cyl(s, (x+k*.345, y+.08, .28), (x+k*.355, y+.08, .59), .014, None, 8, PAINT, BRASS); cyl(s, (x+k*.345, y-.24, .28), (x+k*.355, y-.34, .59), .014, None, 8, PAINT, BRASS)
def side_table(s, col, x, y): cyl(s, (x, y, 0), (x, y, .02), .17, .15, 20, PAINT, BRASS); cyl(s, (x, y, .02), (x, y, .50), .018, None, 10, PAINT, BRASS); cyl(s, (x, y, .50), (x, y, .53), .23, None, 28, PAINT, WALNUT); ring(s, (x, y, .515), EAST, NORTH, .232, .008, BRASS, 28); cyl(s, (x, y+.13, .53), (x, y+.13, .60), .035, .04, 12, BAY, OFF); cyl(s, (x, y+.13, .60), (x, y+.13, .615), .045, None, 12, PAINT, BRASS); cbox(col, (x-.18, y-.18, 0), (x+.18, y+.18, .53))
def viewer(s, col, x):
    """seaside-pier binoculars, aimed out of a window"""
    y = 2.30; cbox(col, (x-.2, y-.25, 0), (x+.2, y+.25, 1.6)); cyl(s, (x, y, 0), (x, y, .05), .24, .21, 24, PAINT, BRASS); cyl(s, (x, y, .05), (x, y, 1.18), .065, .050, 18, PAINT, TEAL_); cyl(s, (x, y, 1.14), (x, y, 1.20), .085, None, 18, PAINT, BRASS); [cyl(s, (x+k*.13, y, 1.20), (x+k*.17, y, 1.52), .020, None, 10, PAINT, BRASS) for k in (-1, 1)]; cyl(s, (x-.13, y, 1.21), (x+.13, y, 1.21), .020, None, 10, PAINT, BRASS)
    o = V((x, y, 1.52)); d = V((0, .985, .17)); e = V((0, -.17, .985)); blob(s, o, (.165, .20, .125), PAINT, (.60, .62, .60), .7, 22)
    for k in (-1, 1): q = o+EAST*k*.085; cyl(s, q+d*.08, q+d*.31, .066, .074, 20, PAINT, (.60, .62, .60)); cyl(s, q+d*.30, q+d*.325, .082, None, 20, PAINT, BRASS); disc(s, q+d*.3262, EAST, e, .066, PAINT, (.10, .18, .36), 20); cyl(s, q-d*.27, q-d*.12, .036, .050, 16, PAINT, BLK)
    box(s, (x, y-.20, 1.40), (.10, .03, .12), PAINT, BRASS, .008); box(s, (x, y-.217, 1.42), (.040, .006, .006), PAINT, BLK); label(s, (x, y-.068, .86), EAST, .13, 'FREE', BRASS, BLK, .030)
def bench(s, col):
    """window seat, starboard end"""
    a, b, y0 = 9.10, 14.12, 2.32; m = (a+b)/2; solid(s, col, (a, y0+.03, 0), (b, Y1, .40), PAINT, shade(WALNUT, .85)); n = 6; w = (b-a)/n
    for i in range(n): x = a+(i+.5)*w; box(s, (x, (y0+Y1)/2, .455), (w-.014, Y1-y0, .11), CLOTH, (MUST, TEAL_, PLUM)[i % 3], .03); box(s, (x, y0+.022, .20), (w-.06, .02, .32), PAINT, WALNUT, .005); cyl(s, (x, y0+.012, .32), (x, y0-.006, .32), .016, None, 8, PAINT, BRASS); pillow(s, x+.12, 2.76, .50, math.pi+.1*(-1)**i, (CREAM_, MUST, TEAL_)[i % 3], .19, -.25)
    for x in (10.4, 12.8): cyl(s, (x, 1.70, 0), (x, 1.70, .02), .22, .20, 22, PAINT, BRASS); cyl(s, (x, 1.70, .02), (x, 1.70, .58), .025, None, 10, PAINT, BRASS); cyl(s, (x, 1.70, .58), (x, 1.70, .61), .34, None, 32, PAINT, WALNUT); ring(s, (x, 1.70, .595), EAST, NORTH, .342, .010, BRASS, 32); cbox(col, (x-.25, 1.45, 0), (x+.25, 1.95, .61)); cyl(s, (x, 1.70, .61), (x, 1.70, .70), .035, .045, 12, BAY, OFF); cyl(s, (x, 1.70, .70), (x, 1.70, .715), .05, None, 12, PAINT, BRASS)

# ---- corridor wall
def sketch(s, o, w, h, kind, k):
    """a small framed or pinned picture of something somebody saw"""
    o = V(o); D = k.uniform(-.07, .07); r = WEST*math.cos(D)+UP*math.sin(D); u = UP*math.cos(D)-WEST*math.sin(D); obox(s, o, r, u, NORTH, w/2, h/2, .006, PAINT, PAPER); obox(s, o+NORTH*.006+u*h*.06, r, u, NORTH, w*.43, h*.37, .001, PAINT, INK); q = o+NORTH*.0075+u*h*.06; Z = min(w, h); at = lambda a, b, e=0: q+r*a*Z+u*b*Z+NORTH*e; dd = lambda a, b, R, c, e=0, n=16: disc(s, at(a, b, e), r, u, R*Z, PAINT, c, n)
    for _ in range(9): dd(k.uniform(-.40, .40), k.uniform(-.28, .28), .008, WHT, 0, 5)
    if kind == 0: dd(0, 0, .17, (.62, .34, .14)); dd(.05, .04, .05, (.40, .18, .06), .001); dd(-.08, -.05, .03, (.40, .18, .06), .001)
    elif kind == 1: dd(.10, .06, .06, PALE); [dd(.10-.055*i, .06-.035*i, .055-.007*i, shade(PALE, .9-.11*i), -.0002*i) for i in range(1, 7)]
    elif kind == 2: dd(0, .07, .12, SKIN_); [dd(-.10+.05*i+.02*(j % 2)*(-1)**i, -.03-.045*j, .026-.003*j, SKIN_, .0002) for i in range(5) for j in range(5)]; [dd(e, .08, .032, WHT, .001) or dd(e+.005, .075, .014, BLK, .0015) for e in (-.05, .05)]
    elif kind == 3: dd(0, .02, .10, (.40, .42, .46)); s.face([at(-.22, 0, .001), at(.22, 0, .001), at(.14, -.06, .001), at(-.14, -.06, .001)], PAINT, (.55, .58, .62)); [dd(-.12+.08*i, -.028, .016, (.70, .60, .10), .002, 8) for i in range(4)]
    elif kind == 4: s.face([at(-.10, -.10, .001), at(-.02, -.10, .001), at(-.02, .16, .001), at(-.10, .16, .001)], PAINT, (.70, .16, .10)); s.face([at(-.10, -.16, .001), at(.14, -.16, .001), at(.14, -.08, .001), at(-.10, -.08, .001)], PAINT, (.70, .16, .10)); [s.face([at(-.10, z, .0015), at(-.02, z, .0015), at(-.02, z+.025, .0015), at(-.10, z+.025, .0015)], PAINT, WHT) for z in (.02, .09)]
    else: [dd(R*math.cos(t), R*.6*math.sin(t), .018, c, .0005, 6) for R, t, c in [(.03+.011*i, .55*i, (PALE, (.70, .50, .80))[i % 2]) for i in range(18)]]; dd(0, 0, .04, (.80, .74, .56), .001)
    disc(s, o+NORTH*.012+u*h*.44, WEST, UP, .012, PAINT, (.70, .10, .05), 10); return o
def sightings(s, col):
    """corkboard of odd things seen from here, over a cabinet of star charts"""
    a, b = -7.70, -1.40; m = (a+b)/2; k = random.Random(17); box(s, W(m, 1.86, .025), (b-a, .05, 1.30), PAINT, CORK); [box(s, W(m, z, .035), (b-a+.10, .07, .06), PAINT, BRASS, .008) for z in (1.19, 2.53)]; [box(s, W(x, 1.86, .035), (.06, .07, 1.36), PAINT, BRASS, .008) for x in (a-.02, b+.02)]; label(s, W(m, 2.68, .02), F_N, 2.5, 'THINGS WE HAVE SEEN', BRASS, BLK, .10)
    N = ('NICE ONE', 'WENT PAST', 'WAVED', 'NOT OURS', 'WHOSE SOCK', 'TOO BIG', 'AGAIN', 'STILL THERE', 'DO NOT TELL DAVE', 'LOVELY', 'IT SANG', 'SMELLED ODD')
    for i in range(12): x = a+.45+i*(b-a-.9)/11; z = (2.18, 1.58)[i % 2]+k.uniform(-.05, .05); w, h = k.choice(((.42, .46), (.50, .42), (.40, .50))); sketch(s, W(x, z, .051), w, h, (0, 1, 2, 3, 4, 5, 1, 2, 3, 0, 2, 5)[i], k); text(s, N[i], min(.036, .60*w/len(N[i])*1.5), W(x, z-h*.40, .0585), F_N, UP, PAINT, BLK, 1)
    # chart cabinet
    a, b = -6.60, -2.50; m = (a+b)/2; f = WALL_Y+.62; solid(s, col, (a, WALL_Y, .08), (b, f, .86), PAINT, shade(WALNUT, .8)); box(s, (m, WALL_Y+.29, .04), (b-a-.06, .56, .08), PAINT, BLK); box(s, (m, WALL_Y+.32, .88), (b-a+.05, .68, .04), PAINT, WALNUT, .010); w = (b-a)/3
    for i in range(3):
        for j in range(6): x = a+(i+.5)*w; z = .15+j*.122; box(s, (x, f+.008, z), (w-.03, .018, .112), PAINT, shade(WALNUT, 1.25+.1*((i+j) % 2)), .003); [box(s, (x+e*.36, f+.022, z), (.10, .014, .022), PAINT, BRASS, .003) for e in (-1, 1)]; box(s, (x, f+.0185, z), (.13, .004, .045), PAINT, PAPER)
    z = .901; chart(s, -5.35, f-.32, z, .06); chart(s, -4.55, f-.30, z+.002, -.08); [cyl(s, V((-3.75, f-.40+i*.055, z+.03)), V((-3.15, f-.42+i*.05, z+.03)), .028, None, 12, PAINT, (PAPER, TEAL_, PAPER)[i]) for i in range(3)]; lamp(s, -6.30, f-.34, z, .46, MUST, BRASS, .14)
    x = -2.85; cyl(s, (x, f-.34, z), (x, f-.34, z+.03), .11, .09, 18, PAINT, BRASS); blob(s, (x, f-.34, z+.22), (.135,)*3, PAINT, (.10, .22, .40), 1, 20); [blob(s, V((x, f-.34, z+.22))+V((math.cos(t)*math.cos(e), math.sin(t)*math.cos(e), math.sin(e)))*.108, (.050, .050, .040), PAINT, (.30, .34, .12), 1, 8) for t, e in ((.4, .3), (1.3, -.2), (2.1, .5), (2.8, -.5), (4.2, 0), (5.3, .4))]; ring(s, (x, f-.34, z+.22), V((.92, 0, .39)), V((-.39, 0, .92)), .155, .007, BRASS, 28); cyl(s, (x, f-.34, z+.03), (x, f-.34, z+.07), .012, None, 8, PAINT, BRASS)
def chart(s, x, y, z, a):
    turned(s, x, y, a, z); box(s, (0, 0, .001), (.66, .46, .002), PAINT, (.10, .15, .32)); k = random.Random(x); [s.face([V((r*math.cos(2*math.pi*i/40), r*math.sin(2*math.pi*i/40), .0024+h)) for i in range(40)], PAINT, c) for r, c, h in ((.20, (.30, .38, .62), 0), (.194, (.10, .15, .32), .001))]; P = [V((k.uniform(-.28, .28), k.uniform(-.19, .19), .0042)) for _ in range(9)]; [line(s, p, q, .003, PAINT, (.50, .56, .74), True) for p, q in zip(P, P[1:6])]; [dot(s, p+UP*.0004, .008, True, PAINT, WHT, 6) for p in P]; s.mat(M())
def atlas(s, col):
    """star finder: tell it a window, it tells you what is in it"""
    a, b = 1.40, 5.00; m = (a+b)/2; f = WALL_Y+.52; box(s, W(m, 1.92, .03), (b-a, .06, 1.56), PAINT, IRON, .015); display(s, 'atlas', W(m, 2.06, .06), F_N, UP, 2.24, 1.12, 0, .03, BRASS); [display(s, n, W(x, 2.02, .06), F_N, UP, .44, .44, 4, .014) for n, x in (('seen', b-.34), ('shower', a+.34))]
    solid(s, col, (a, WALL_Y, .06), (b, f-.10, .74), PAINT, shade(WALNUT, .85)); box(s, (m, WALL_Y+.20, .03), (b-a-.08, .38, .06), PAINT, BLK); u = V((0, -.90, .436)); n = V((0, .436, .90)); extrude(s, [(a, WALL_Y, .74), (a, f, .74), (a, f, .80), (a, WALL_Y+.05, 1.04), (a, WALL_Y, 1.04)], (b-a, 0, 0), PAINT, WALNUT); mid = V((m, (f+WALL_Y+.05)/2, .92))+n*.004
    [keys(s, mid+EAST*(i-1.5)*.85+n*.002, WEST, u, .52, .26, 7, 3, .30) for i in range(4)]; [cyl(s, mid+EAST*q, mid+EAST*q+n*.03, .045, .040, 18, PAINT, BRASS) for q in (-.85, 0, .85)]; [box(s, (a+(i+.5)*(b-a)/4, f-.09, .40), ((b-a)/4-.05, .02, .56), PAINT, WALNUT, .006) for i in range(4)]; [cyl(s, (a+(i+.5)*(b-a)/4, f-.08, .58), (a+(i+.5)*(b-a)/4, f-.062, .58), .018, None, 10, PAINT, BRASS) for i in range(4)]
def rock(s, x, y, z, r, c, k):
    """a lump with corners"""
    q = [(math.cos(t)*math.cos(e), math.sin(t)*math.cos(e), math.sin(e), k.uniform(.55, .85)) for t, e in [(k.uniform(0, 6.3), k.uniform(-.4, 1.2)) for _ in range(7)]]; blob(s, (x, y, z+r*.7), (r, r*.85, r*.75), PAINT, c, .9, 10); [blob(s, (x+a*r*w, y+b*r*w, z+r*.7+e*r*w*.7), (r*.42, r*.40, r*.36), PAINT, shade(c, k.uniform(.7, 1.3)), .8, 7) for a, b, e, w in q]
def stones(s, col):
    a, b = 5.75, 9.55; d = .42; f = WALL_Y+d; n = 4; w = (b-a)/n; k = random.Random(6); solid(s, col, (a, WALL_Y, .06), (b, f, .92), PAINT, WALNUT); cbox(col, (a, WALL_Y, .9), (b, f, 2.3)); box(s, ((a+b)/2, WALL_Y+d/2-.02, .03), (b-a-.06, d-.05, .06), PAINT, BLK); box(s, ((a+b)/2, WALL_Y+.012, 1.56), (b-a, .02, 1.26), PAINT, INK); box(s, ((a+b)/2, WALL_Y+d/2, 2.24), (b-a+.06, d+.05, .10), PAINT, WALNUT, .01); box(s, ((a+b)/2, WALL_Y+d/2, .94), (b-a+.04, d+.03, .04), PAINT, BRASS, .006)
    T = (('LANDED ON DECK 9', (.40, .34, .31)), ('NOT A POTATO', (.66, .44, .20)), ('STILL WARM', (.22, .14, .13)), ('PLEASE DO NOT LICK', (.44, .22, .80)))
    for i, (t, c) in enumerate(T):
        x = a+(i+.5)*w; y = WALL_Y+.20; [box(s, (x+e*(w/2-.012), WALL_Y+d/2, 1.57), (.024, d, 1.24), PAINT, WALNUT) for e in (-1, 1)]; box(s, (x, y, 2.185), (w-.2, .06, .014), BAY); cyl(s, (x, y, .96), (x, y, 1.02), .17, .15, 24, PAINT, BRASS); cyl(s, (x, y, 1.02), (x, y, 1.20), .02, None, 8, PAINT, BRASS); cyl(s, (x, y, 1.20), (x, y, 1.215), .12, None, 20, PAINT, IRON); s.face([(x+w/2-.03, f-.015, .97), (x-w/2+.03, f-.015, .97), (x-w/2+.03, f-.015, 2.18), (x+w/2-.03, f-.015, 2.18)], GLASS)
        if i == 3: [cyl(s, V((x, y, 1.20)), V((x, y, 1.20))+V((math.cos(q*1.1)*.5, math.sin(q*1.1)*.4, .8+.1*(q % 3))).normalized()*(.22+.05*(q % 3)), .045, .004, 6, PAINT, shade(c, 1+.25*(q % 3))) for q in range(7)]
        else: rock(s, x, y, 1.20, .17, c, k)
        if i == 2: [blob(s, (x+.13*math.cos(q*1.3), y+.13*math.sin(q*1.3), 1.30+.035*(q % 4)), (.030, .030, .022), EMBER, OFF, 1, 6) for q in range(9)]
        label(s, (x, f+.002, .80), F_N, w-.10, t, BRASS, BLK, .044); box(s, (x, f+.008, .42), (w-.07, .016, .56), PAINT, shade(WALNUT, 1.2), .005)
def cocoa(s, col):
    a, b = 10.10, 13.95; f = WALL_Y+.62; m = (a+b)/2; z = .95; solid(s, col, (a, WALL_Y, .08), (b, f, z-.05), PAINT, TEAL_); box(s, (m, WALL_Y+.28, .04), (b-a-.06, .54, .08), PAINT, BLK); box(s, (m, WALL_Y+.33, z-.025), (b-a+.05, .70, .05), PAINT, WALNUT, .012); [box(s, (a+(i+.5)*(b-a)/6, f+.008, .48), ((b-a)/6-.04, .016, .70), PAINT, shade(TEAL_, 1.3), .004) or cyl(s, (a+(i+.5)*(b-a)/6, f+.015, .74), (a+(i+.5)*(b-a)/6, f+.035, .74), .016, None, 8, PAINT, BRASS) for i in range(6)]
    # copper urn, mugs on hooks, jars, sign
    x, y = 10.75, WALL_Y+.32; cyl(s, (x, y, z), (x, y, z+.05), .19, .17, 24, PAINT, IRON); cyl(s, (x, y, z+.05), (x, y, z+.52), .20, .21, 28, PAINT, (.66, .30, .13)); bell(s, (x, y, z+.70), (x, y, z+.52), .04, .22, 24, PAINT, (.66, .30, .13), BLK); blob(s, (x, y, z+.72), (.035,)*3, PAINT, BRASS, 1, 10); cyl(s, (x, y+.20, z+.14), (x, y+.30, z+.14), .018, None, 10, PAINT, BRASS); cyl(s, (x, y+.28, z+.14), (x, y+.28, z+.09), .013, None, 8, PAINT, BRASS); box(s, (x, y+.27, z+.18), (.09, .015, .015), PAINT, BRASS); label(s, (x, y+.214, z+.36), F_N, .24, 'COCOA', CREAM_, BLK, .045)
    k = random.Random(8); [cabin.mug(s, 11.30+i*.13, WALL_Y+.20+.15*(i % 2), z, ((.66, .40, .07), WHT, TEAL_, PLUM)[i % 4]) for i in range(8)]
    for i, (c, q) in enumerate(((WHT, 1), ((.24, .10, .04), .8), ((.62, .30, .10), .7))): x = 12.65+i*.27; cyl(s, (x, WALL_Y+.24, z), (x, WALL_Y+.24, z+.24*q), .092, None, 18, PAINT, c); cyl(s, (x, WALL_Y+.24, z), (x, WALL_Y+.24, z+.27), .10, None, 18, GLASS, OFF, False); cyl(s, (x, WALL_Y+.24, z+.27), (x, WALL_Y+.24, z+.30), .105, None, 18, PAINT, BRASS)
    x = 13.55; box(s, (x, WALL_Y+.30, z+.008), (.44, .34, .016), PAINT, BRASS, .005); [cyl(s, (x-.13+.13*(i % 3), WALL_Y+.20+.11*(i//3), z+.016+.012*(i % 2)), (x-.13+.13*(i % 3), WALL_Y+.20+.11*(i//3), z+.032+.012*(i % 2)), .052, None, 14, PAINT, (.52, .30, .11)) for i in range(8)]
    box(s, W(m, 1.62, .13), (b-a-.3, .22, .03), PAINT, WALNUT); [box(s, W(q, 1.55, .08), (.03, .14, .12), PAINT, BRASS) for q in (a+.4, m, b-.4)]; k = random.Random(2); [cyl(s, W(a+.40+i*.24, 1.635, .13), W(a+.40+i*.24, 1.635+h, .13), .055, None, 14, PAINT, c) or cyl(s, W(a+.40+i*.24, 1.635+h, .13), W(a+.40+i*.24, 1.655+h, .13), .058, None, 14, PAINT, BRASS) for i, (h, c) in enumerate([(k.uniform(.12, .22), k.choice((TEAL_, MUST, PLUM, CREAM_, (.50, .14, .06)))) for _ in range(13)])]
    label(s, W(m, 2.16, .02), F_N, 2.4, 'COCOA AT THE END OF THE UNIVERSE', NIGHT, BRASS, .075); box(s, W(m, 2.32, .06), (2.4, .10, .04), PAINT, BRASS); box(s, W(m, 2.297, .06), (2.3, .06, .010), BAY)

# ---- end walls, ceiling mobile
def posters(s): [cabin.poster(s, W(x, 2.08, .005), F_N, .62, .92, *p) for x, p in ((-13.3, ('TARN', (.10, .08, .22), (.42, .20, .12), (.88, .58, .26), 2)), (-12.3, ('OLD LUNA', (.05, .08, .14), (.50, .50, .48), (.20, .42, .62), 0)), (-11.3, ('VEIL NEBULA', (.34, .10, .30), (.12, .06, .20), (.92, .70, .80), 1)), (-10.3, ('LOOK UP', (.06, .26, .32), (.04, .12, .20), (.95, .82, .45), 2)), (-8.45, ('BRING A BLANKET', (.10, .14, .34), (.05, .07, .18), (.80, .84, .95), 1)))]
def galaxy(s):
    """our galaxy in enamel dots on the port end wall, with an arrow"""
    x = -HX+.056; c = V((x, .55, 1.86)); k = random.Random(1); at = lambda r, t, d=0.: c+V((d, r*math.cos(t), r*.42*math.sin(t))); n = 60; s.face([c+V((0, 1.98*math.cos(2*math.pi*i/n), 1.02*math.sin(2*math.pi*i/n))) for i in range(n)], PAINT, INK); tube(s, [c+V((.01, 1.98*math.cos(2*math.pi*i/n), 1.02*math.sin(2*math.pi*i/n))) for i in range(n+1)], .022, BRASS, 8)
    def d(p, r, mat, col_): s.face([p+V((0, r*math.cos(q*math.pi/3), r*math.sin(q*math.pi/3))) for q in range(6)], mat, col_)
    for i in range(1500):
        r = 1.78*k.random()**.75; a = (i % 4)*math.pi/2; t = a+r*2.7+k.gauss(0, .20+.10/(r+.2)); p = at(r, t, .002+.004*k.random()); p = p+UP*.135*(p.y-c.y); abs((p.z-c.z)/1.0) < .96 and d(p, k.choice((.006, .009, .012, .017)), PAINT, k.choice((PALE, (.80, .76, .62), (.44, .50, .86), (.66, .40, .70), WHT)))
    for i in range(170): r = abs(k.gauss(0, .17)); t = k.uniform(0, 6.3); p = at(r, t, .008+.003*k.random()); d(p, k.uniform(.010, .026), BAY if i % 3 == 0 else PAINT, (.86, .72, .42))
    p = at(1.15, 5.45, .012)+V((0, 0, .11)); d(p, .030, RED, OFF); q = p+V((0, .42, -.34)); cyl(s, p+V((.004, .05, -.04)), q, .008, None, 6, PAINT, WHT); text(s, 'YOU ARE HERE', .072, q+V((.004, .06, -.07)), F_E, UP, PAINT, WHT, 1); text(s, '(PROBABLY)', .050, q+V((.004, .06, -.15)), F_E, UP, PAINT, WHT, 1)
def moons(s):
    """phases of the first moon, starboard end wall"""
    x = HX-.056
    for i in range(7):
        y = 2.25-i*.75; o = V((x, y, 1.98)); R = .27; disc(s, o, SOUTH, UP, R+.03, PAINT, BRASS, 36); disc(s, o-EAST*.002, SOUTH, UP, R, PAINT, INK, 36); n = 18        # lit limb and terminator
        L = [(R*.97*math.cos(-math.pi/2+math.pi*j/n), R*.97*math.sin(-math.pi/2+math.pi*j/n)) for j in range(n+1)]; g = (.12, .45, .80, None, .80, .45, .12)[i]
        if g is None: disc(s, o-EAST*.004, SOUTH, UP, R*.97, PAINT, CREAM_, 36)
        else: w = 1-2*g; P = [(a*(1 if i < 3 else -1), b) for a, b in L]; T = [(a*w*(1 if i < 3 else -1), b) for a, b in L]; [quadw(s, o-EAST*.004, T[j], P[j], P[j+1], T[j+1]) for j in range(n)]
        [disc(s, o-EAST*.0055+SOUTH*a*R+UP*b*R, SOUTH, UP, q*R, PAINT, shade(CREAM_, .72), 12) for a, b, q in (((-.3, .3, .16), (.25, -.2, .2), (.1, .5, .1), (-.4, -.35, .12), (.5, .3, .1)) if g is None else ())]
    label(s, V((x+.004, 0, 1.50)), SOUTH, 2.7, 'HESPER II, HAVING A MONTH', BRASS, BLK, .070)
def quadw(s, o, *q): P = [o+SOUTH*a+UP*b for a, b in q]; n = (P[1]-P[0]).cross(P[2]-P[0])+(P[2]-P[0]).cross(P[3]-P[0]); s.face(P if n.x < 0 else P[::-1], PAINT, CREAM_)
def mobile(s):
    k = random.Random(12)
    for x, y, z, r, c, q in ((-12.9, .6, 2.55, .16, (.62, .34, .14), 0), (-11.9, 1.2, 2.72, .10, (.50, .52, .55), 0), (-10.9, .8, 2.48, .20, (.62, .48, .26), 1), (-9.9, 1.35, 2.70, .12, (.14, .28, .52), 0), (10.2, .1, 2.62, .15, (.12, .38, .36), 0), (11.4, .5, 2.50, .21, (.52, .22, .30), 1), (12.6, .0, 2.68, .11, (.70, .62, .40), 0), (13.4, .7, 2.56, .14, (.60, .20, .08), 0)): cyl(s, (x, y, z+r), (x, y, 3.32), .003, None, 4, PAINT, BRASS); blob(s, (x, y, z), (r,)*3, PAINT, c, 1, 20); cyl(s, (x, y, z+r*.97), (x, y, z+r*1.12), .018, None, 8, PAINT, BRASS); q and ring_flat(s, (x, y, z), V((.93, .1, .35)).normalized(), V((-.1, .99, 0)).normalized(), r*1.35, r*1.95, (.60, .50, .34))

# ================================================================== PARTS THAT MOVE
O = lambda z: (ORR[0], ORR[1], z)
SPIN = [('Spin_Y_9_PlanetEmber', arm(.36, SUN-.86, .050, (.62, .22, .08), 'holes', 0.7), O(.86)), ('Spin_Y_6_PlanetTarn', arm(.54, SUN-.92, .085, (.62, .44, .20), 'bands', 2.3), O(.92)), ('Spin_Y_4_PlanetHome', arm(.73, SUN-.98, .070, (.08, .24, .56), 'land', 3.9), O(.98)), ('Spin_Y_3_PlanetVast', arm(.90, SUN-1.04, .135, (.52, .32, .18), 'bands', 5.4), O(1.04)), ('Spin_Y_2_PlanetRing', arm(1.02, SUN-1.10+.30, .105, (.66, .54, .34), 'ring', 1.5), O(1.10)), ('Swing_Y_2_7_Telescope', scope, SC)]

# ================================================================== SETTINGS
def rug_throw(s, x, y, c, k=0): cloth_p(s, lambda u, v: V((x+(u-.5)*.66, y-.40+v*1.15, .56+.02*math.sin(u*9+k)-(.30*max(0, abs(u-.5)-.44)/.06*.8)-.10*max(0, v-.6))), 12, 14, c)
def tripod(s, x, y, tgt, c=TEAL_):
    o = V((x, y, 1.18)); [cyl(s, (x+.27*math.cos(t), y+.27*math.sin(t), 0), o, .011, .016, 8, PAINT, WALNUT) for t in (.5, 2.6, 4.7)]; blob(s, o, (.04,)*3, PAINT, BLK, 1, 10); o = o+UP*.07; d = (V(tgt)-o).normalized(); [cyl(s, o+d*a, o+d*b, r0, r1, 18, PAINT, e) for a, b, r0, r1, e in ((-.34, .30, .042, .048, c), (.30, .42, .058, .060, BRASS), (-.38, -.34, .050, .050, BRASS), (-.48, -.38, .020, .024, BLK))]
def balloon_star(s, x, y, z, r, c, a=0.):
    q = [(r*(1 if i % 2 == 0 else .45)*math.sin(i*math.pi/5+a), r*(1 if i % 2 == 0 else .45)*math.cos(i*math.pi/5+a)) for i in range(10)]
    for k in (-1, 1): [s.face((lambda f: f if k > 0 else f[::-1])([V((x+p[0], y, z+p[1])), V((x+t[0], y, z+t[1])), V((x, y+k*r*.28, z))]), PAINT, shade(c, 1 if i % 2 else .8)) for i, (p, t) in enumerate(zip(q, q[1:]+q[:1]))]
def tentacle(s, P, R, side):
    """flat against the outside of the glass: suckers face the room"""
    P = [V(p) for p in P]; L = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for j in range(7): t = j/7; L.append((.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3), lerp(R[i], R[i+1], t)))
    n = 10; Q = []
    for i, (p, r) in enumerate(L): e = (L[min(i+1, len(L)-1)][0]-L[max(0, i-1)][0]).normalized(); w = V((-e.z, 0, e.x)); Q.append([p+w*r*math.cos(math.pi*j/n)-NORTH*.035*math.sin(math.pi*j/n) for j in range(n+1)])
    for a, b in zip(Q, Q[1:]):
        for j in range(n): f = [a[j], a[j+1], b[j+1], b[j]]; m = (f[1]-f[0]).cross(f[2]-f[0]); s.face(f if m.y < 0 else f[::-1], PAINT, shade(SKIN_, .75+.5*math.sin(math.pi*(j+.5)/n)))
    for i in range(0, len(L)-3, 2): p, r = L[i]; e = (L[i+1][0]-p).normalized(); w = V((-e.z, 0, e.x)); [cyl(s, p+w*r*q*side-NORTH*.030, p+w*r*q*side-NORTH*.044, r*.20, r*.17, 12, PAINT, SUCK) or disc(s, p+w*r*q*side-NORTH*.0445, EAST, UP, r*.09, PAINT, shade(SUCK, .4), 10) for q in (-.42, .30)]
def setting(s, kind):
    k = random.Random('observe'+kind)
    if kind == 'A':
        cat(s, 11.05, 2.56, .515); rug_throw(s, LOUNGE[1], 1.05, (.44, .16, .10)); cabin.mug(s, -6.42, .92, .53, WHT); cabin.mug(s, -3.12, .95, .53, MUST); book(s, -3.24, 1.08, .53, .4, PLUM); [box(s, (LOUNGE[1]+.62+j*.12, .30, .035), (.09, .24, .07), CLOTH, (.52, .24, .30), .02) for j in range(2)]
        cabin.mug(s, 10.52, 1.62, .61, TEAL_); book(s, 12.76, 1.66, .61, -.3, TEAL_); book(s, -11.9, -1.52, .67, .2, (.50, .14, .06)); cabin.mug(s, -13.75, -1.5, .60, WHT); tripod(s, 1.95, 2.15, (2.4, 3.4, 1.9))
        blob(s, (-12.9, -.62, .44), (.26, .18, .13), CLOTH, MUST, .8, 14); label(s, (VIEWER[1], 2.10, 1.75), EAST, .30, 'SHH', PAPER, BLK, .06)
    elif kind == 'B':
        # paper star lanterns along the windows, banner, rug on the floor, popcorn, a count of what has gone past
        P = [V((x, 2.45, 2.80-.10*(i % 2))) for i, x in enumerate([-13.2+1.1*i for i in range(25)])]; tube(s, P, .005, BRASS, 5); [balloon_star(s, p.x, p.y, p.z-.17, .15, (MUST, PLUM, TEAL_, CREAM_)[i % 4], k.uniform(-.2, .2)) if i % 3 else (cyl(s, p-UP*.02, p-UP*.07, .02, None, 8, PAINT, BRASS), blob(s, p-UP*.14, (.055, .055, .075), BAY, OFF, 1, 12)) for i, p in enumerate(P)]
        label(s, W(0, 2.72, .10), F_N, 2.3, 'METEOR NIGHT', PLUM, YEL, .15); box(s, (-10.9, .55, .008), (2.5, 1.55, .014), CLOTH, (.40, .10, .07)); [box(s, (-10.9+(i-2)*.5, .55, .0165), (.24, 1.55, .003), CLOTH, CREAM_) for i in range(5)]
        [pillow(s, x, y, .016, t, c, .25, .9) for x, y, t, c in ((-11.8, .3, .4, MUST), (-10.2, .9, 2.6, TEAL_), (-10.0, .15, -.5, PLUM))]; bowl(s, -11.0, .62, .02, (.60, .12, .05), k); bowl(s, -6.40, .94, .53, (.60, .12, .05), k); bowl(s, 12.86, 1.60, .61, TEAL_, k); [cabin.mug(s, x, y, z, c) for x, y, z, c in ((-10.6, .92, .016, WHT), (-11.35, 1.05, .016, MUST), (-3.12, .95, .53, WHT), (10.3, 1.55, .61, PLUM), (10.52, 1.82, .61, WHT), (12.7, 1.86, .61, MUST))]
        [tripod(s, x, y, t, c) for x, y, t, c in ((1.95, 2.15, (2.4, 3.4, 2.0), PLUM), (-10.4, 2.15, (-10.4, 3.4, 2.0), TEAL_), (8.55, 1.95, (8.8, 3.4, 1.9), MUST))]; cat(s, -13.2, -2.34, .975)
        x, y = 2.55, -1.35; [cyl(s, (x+a*.30, y+.12, 0), (x+a*.05, y, 1.72), .014, None, 8, PAINT, WALNUT) for a in (-1, 1)]; cyl(s, (x, y-.34, 0), (x, y, 1.70), .014, None, 8, PAINT, WALNUT); u = V((0, -.07, .9975)); n = WEST.cross(u); obox(s, V((x, y+.09, 1.16)), WEST, u, n, .40, .40, .02, PAINT, IRON); [text(s, t, h, V((x, y+.09, 1.16))+n*.0215+u*q, WEST, u, PAINT, c, 1) for t, h, q, c in (('SEEN SO FAR', .070, .27, WHT), ('214', .20, .06, YEL), ('WISHES MADE 214', .052, -.14, WHT), ('GRANTED 1 (SOUP)', .046, -.25, WHT))]
        rug_throw(s, LOUNGE[2], 1.05, TEAL_, 2)
    else:
        # it is outside, and it is looking in
        o = V((EYE, 3.565, 1.93)); blob(s, o, (.64, .034, .86), PAINT, (.90, .88, .74), 1, 30); o = o-NORTH*.040; n = 44; T = [2*math.pi*i/n for i in range(n+1)]; slit = lambda t: V((.105*math.cos(t)*(1-.35*abs(math.sin(t))), 0, .30*math.sin(t)))
        for i, (t, u) in enumerate(zip(T, T[1:])):              # iris in wedges round a slit pupil
            for e, f, c in ((0, .45, (.98, .74, .10)), (.45, 1, (.90, .42, .04))): p = lambda w, q: o+slit(w).lerp(D3(w)*.40, q); s.face([p(t, e), p(t, f), p(u, f), p(u, e)], PAINT, shade(c, 1.1 if i % 2 else .72))
        s.face([o+slit(t) for t in T[:-1]], PAINT, BLK); ring_flat(s, o, EAST, UP, .40, .425, OFF, 44, EMBER); disc(s, o-NORTH*.006+V((-.17, 0, .19)), EAST, UP, .06, PAINT, WHT, 16)
        tentacle(s, [(-10.9, 3.560, 1.2), (-9.6, 3.560, 1.65), (-8.8, 3.560, 1.95), (-8.0, 3.560, 2.25), (-7.2, 3.560, 1.80), (-6.6, 3.560, 1.1)], [.05, .13, .19, .25, .30, .34], 1); tentacle(s, [(1.3, 3.560, 2.5), (.8, 3.560, 2.05), (-.1, 3.560, 1.65), (-.8, 3.560, 1.75), (-1.7, 3.560, 2.15), (-2.4, 3.560, 1.95), (-3.3, 3.560, 1.65), (-4.0, 3.560, 1.80), (-4.7, 3.560, 1.3)], [.03, .07, .11, .14, .18, .22, .26, .30, .34], -1)
        [tripod(s, x, y, (EYE, 3.5, 1.9), c) for x, y, c in ((-8.15, 1.75, TEAL_), (-7.95, .75, PLUM), (-1.70, 1.75, MUST))]
        [cone(s, a, b) for a, b in ((-7.6, 2.45), (-4.05, 2.45))]; tube(s, [(-7.6, 2.45, .46), (-6.7, 2.43, .38), (-5.6, 2.40, .35), (-4.8, 2.43, .39), (-4.05, 2.45, .46)], .014, YEL, 6)
        x, y = -8.55, -.75; cyl(s, (x, y, 0), (x, y, .03), .20, .18, 20, PAINT, BRASS); cyl(s, (x, y, .03), (x, y, 1.05), .018, None, 10, PAINT, BRASS); u = V((0, -.10, .995)); n = WEST.cross(u); obox(s, V((x, y+.02, 1.32)), WEST, u, n, .36, .30, .02, PAINT, PAPER); obox(s, V((x, y+.02, 1.32))-n*.02, WEST, u, n, .38, .32, .02, PAINT, BRASS); [text(s, t, h, V((x, y+.02, 1.32))+n*.0215+u*q, WEST, u, PAINT, c, 1) for t, h, q, c in (('DO NOT WAVE', .080, .16, (.62, .06, .03)), ('IT WAVES BACK', .066, .02, BLK), ('WITH ALL OF THEM', .055, -.10, BLK))]
        # red string on the board, all to one place; cocoa dropped in a hurry; cat unmoved
        C = W(-4.15, 1.60, .085); disc(s, C, WEST, UP, .13, PAINT, PAPER, 24); disc(s, C+NORTH*.002, WEST, UP, .085, PAINT, (.70, .40, .06), 24); disc(s, C+NORTH*.004, WEST, UP, .035, PAINT, BLK, 16); text(s, '?!', .10, C+V((.21, .002, 0)), F_N, UP, PAINT, (.70, .05, .03), 1); [cyl(s, C+V((0, .006, 0)), W(x, z, .080), .004, None, 5, PAINT, (.75, .05, .03)) for x, z in ((-7.2, 2.35), (-6.7, 1.8), (-6.2, 2.36), (-5.2, 2.36), (-2.9, 2.36), (-1.95, 1.80), (-2.4, 2.36))]
        cabin.mug(s, -3.12, .95, .53, WHT); disc(s, (-4.55, -.15, .008), EAST, NORTH, .22, PAINT, (.16, .07, .03), 18); [disc(s, (-4.55+k.uniform(-.4, .4), -.15+k.uniform(-.35, .35), .0085), EAST, NORTH, k.uniform(.02, .05), PAINT, (.16, .07, .03), 9) for _ in range(9)]; cyl(s, (-4.62, -.10, .045), (-4.53, -.08, .045), .040, .036, 12, PAINT, MUST); [blob(s, (-4.50+k.uniform(-.2, .2), -.2+k.uniform(-.2, .2), .02), (.018, .018, .014), PAINT, WHT, 1, 6) for _ in range(6)]; cat(s, LOUNGE[0], 1.10, .555); rug_throw(s, LOUNGE[3], 1.05, (.44, .16, .10), 1)
def D3(t): return V((math.cos(t), 0, math.sin(t)))
LAMPS = [((-11.8, .4, 2.5), 0.72, 6, 'b'), ((-12.6, -1.7, 2.3), 0.59, 5, 'w'), ((-6.2, -1.7, 2.2), 0.78, 5.5, 'w'), ((-4.8, 1.4, 2.6), 0.65, 6, 'b'), ((0, .35, 1.95), 0.98, 5.5, 's'), ((0, -1.9, 2.6), 0.45, 5, 'v'), ((3.2, -1.4, 2.3), 0.65, 5.5, 'b'), ((6.6, 1.2, 2.7), 0.65, 5.5, 'v'), ((7.7, -1.8, 2.3), 0.65, 5, 'w'), ((11.9, -1.6, 2.2), 0.78, 5.5, 'w'), ((11.6, 1.2, 2.5), 0.59, 5.5, 'b')]
VIEWS = {'door': ((-2.6, -2.2, 1.7), (.9, 1.2, 1.2), 14, 0), 'orrery': ((1.9, -2.2, 1.65), (-.3, .6, 1.25), 16, 0), 'scope': ((4.4, -1.0, 1.65), (7.6, .9, 1.3), 15, 0), 'steps': ((-7.9, .6, 1.7), (-12.6, -1.4, 1.1), 14, 0), 'loungers': ((-8.3, -1.2, 1.7), (-3.4, 2.2, 1.0), 15, 0), 'board': ((-3.6, .2, 1.65), (-4.6, -2.9, 1.5), 13, 0), 'stones': ((5.2, -.6, 1.65), (8.0, -2.9, 1.4), 14, 0), 'cocoa': ((9.4, .3, 1.7), (12.6, -2.6, 1.2), 14, 0), 'bench': ((9.2, -.4, 1.7), (13.0, 2.4, 1.0), 14, 1), 'galaxy': ((-9.6, 2.0, 1.6), (-14.2, .4, 1.75), 15, 1), 'sky': ((-3.0, -1.5, 1.1), (-8.5, .2, 3.0), 14, 1), 'eye': ((-4.9, -1.3, 1.65), (-5.7, 3.0, 1.55), 15, 2), 'long': ((13.2, -.6, 1.75), (0, .5, 1.4), 15, 1)}
