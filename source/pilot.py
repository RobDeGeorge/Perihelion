"""Pilot cabin for two: rocket-shaped bunk beds, a cockpit simulator that rocks, lockers, a model desk, and a pole down to the hangar.
Room space as in cabin.py (same size, same washroom). Settings: A model night, B paper plane championships, C a fighter made of cardboard."""
import cabin, stores, pods, lab, eva
from mess import *
from lounge import extrude, book, pillow
from gym import tube, ring
from mach import label, cloth_p, radio, cone
from stores import lob, torus, duck, bear, cup
from office import swivel, sheet
HX = 4.65; WINX = cabin.WINX; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
SKY = (.36, .53, .56); NAVY = (.025, .05, .13); RED_ = (.70, .05, .035); WHT_ = (.84, .83, .78); TAN = (.50, .27, .12); SUN = (.86, .52, .06); ORG = (.86, .27, .035); STL = (.46, .47, .48); CHAR = (.055, .055, .062); PAPER = (.86, .84, .76); CARD = (.50, .33, .17); WOOD = (.40, .21, .085); LEAF = (.10, .34, .12); BLUE_ = (.06, .22, .50); PNK = (.80, .28, .38); BRASS = (.52, .35, .11)
COLOUR = {'w': [1, .90, .76], 'r': [1, .35, .25], 'c': [.55, .80, 1]}
POLE = (-1.95, .42); TAB = (.72, .98); SIM = (3.32, .82, 1.22); BED = (-4.00, (.80, 1.98)); BR = .56        # bed: middle, heights; radius

# ================================================================== SMALL THINGS
def mini(s, o, k, c=WHT_, a=0., tilt=(0, 0), detail=True):
    """toy fighter, nose towards -y: ball, two six-sided wings, a rocket bell"""
    old = s.M; s.mat(old @ M.Translation(o) @ M.Rotation(a, 4, 'Z') @ M.Rotation(tilt[0], 4, 'X') @ M.Rotation(tilt[1], 4, 'Y') @ M.Scale(k, 4)); lob(s, (0, 0, 0), (.30, .32, .30), PAINT, c, 16, 9)
    disc(s, (0, -.324, 0), EAST, UP, .13, PAINT, CHAR, 16); torus(s, (0, -.305, 0), EAST, UP, .14, .022, RED_, 16, 4); bell(s, (0, .28, 0), (0, .50, 0), .07, .15, 14, PAINT, STL)
    for e in (-1, 1):
        cyl(s, (e*.26, 0, 0), (e*.62, 0, 0), .07, .05, 10, PAINT, STL); pts = [(e*.62, .50*math.sin(t), .62*math.cos(t)) for t in [i*math.pi/3 for i in range(6)]]; extrude(s, pts, (e*.045, 0, 0), PAINT, NAVY, c)
        if detail:
            for f in (e*.667, e*.618): [obox(s, V((f, .26*math.sin(t), .32*math.cos(t))), V((0, math.sin(t), math.cos(t))), V((0, math.cos(t), -math.sin(t))), V((1, 0, 0)), .30, .018, .006, PAINT, c) for t in [i*math.pi/3 for i in range(6)]]
    s.mat(old)
def plane(s, x, y, z, a, k=1., c=PAPER, pitch=0., roll=0.):
    """paper aeroplane, nose towards -y"""
    old = s.M; s.mat(old @ M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(pitch, 4, 'X') @ M.Rotation(roll, 4, 'Y') @ M.Scale(k, 4)); n = V((0, -.15, 0)); 
    for e in (-1, 1): q = [n, V((e*.10, .12, .022)), V((e*.008, .12, .0))]; w = [n, V((e*.008, .12, 0)), V((0, .12, -.045))]; [s.face([p+g*.0012 for p in f], PAINT, shade(c, m)) for t, m in ((q, 1), (w, .8)) for f in (t, t[::-1]) for g in [(f[1]-f[0]).cross(f[2]-f[1]).normalized()]]
    s.mat(old)
def sign(s, o, f, w, h, lines, c=PAPER, m=PAINT):
    f = V(f); n = f.cross(UP); o = V(o); obox(s, o, f, UP, n, w/2, h/2, .008, m, c); [text(s, t, q, o+n*.009+UP*dz, f, UP, PAINT, k, 1) for t, q, dz, k in lines]
def star(s, o, f, r, c, n_=5):
    f = V(f); o = V(o); P = [o+(f*math.sin(i*math.pi/n_)+UP*math.cos(i*math.pi/n_))*(r if i % 2 == 0 else r*.42) for i in range(2*n_)]; [s.face([o, P[i-1], P[(i-2) % (2*n_)]], PAINT, c) for i in range(2*n_)]
def checks(s, a, b, z, o, f, k=.075):
    """two rows of black and white squares along a wall"""
    f = V(f); n = round((b-a)/k); k_ = (b-a)/n; [s.face([o(a+i*k_, z+j*k), o(a+(i+1)*k_, z+j*k), o(a+(i+1)*k_, z+(j+1)*k), o(a+i*k_, z+(j+1)*k)], PAINT, WHT_ if (i+j) % 2 else CHAR) for i in range(n) for j in range(2)]

# ================================================================== ROOM
def room(s, col):
    s.fine = (.45, .8); shell(s, col, HX, None, SKY, RED_, (PAINT, (.20, .215, .235)), SKIN); windows(s, col, HX, WINX, SKY, WHT_, SKIN)
    ceiling(s, HX, 0, [1.5, 3.6], (-1, 0, 1), [-3.2, 1.8, 3.8], (WHT_, NAVY, RED_), (MECH, (.24, .27, .29)), ((-1.88, .07, STL), (-1.70, .045, RED_), (1.86, .06, SUN)), SKIN)
    cabin.washroom(s, col); floor(s); trim(s); beds(s, col); pole(s, col); simbase(s, col); desk(s, col); seat(s, col); table(s, col); lockers(s, col); rightwall(s, col); clock(s, 1.42, 2.20, 'SHIP TIME', 8, 50)
def floor(s):
    """a runway from the door to the windows, with lamps down both sides"""
    w = .62; quad(s, -w, -2.94, w, 2.30, .003, PAINT, CHAR); [quad(s, e*w-.02, -2.94, e*w+.02, 2.30, .0045, PAINT, WHT_) for e in (-1, 1)]; [quad(s, -.035, y, .035, y+.36, .0045, PAINT, WHT_) for y in (-1.45, -.85, -.25, .35)]
    [quad(s, x-.045, -2.75, x+.045, -2.25, .0045, PAINT, WHT_) for x in (-.48, -.32, -.16, .16, .32, .48)]; text(s, '35', .46, (0, -1.88, .005), EAST, NORTH, PAINT, WHT_, 2)
    for y in [-2.6+.52*i for i in range(9)]:
        for e in (-1, 1): cyl(s, (e*.72, y, 0), (e*.72, y, .008), .038, None, 12, PAINT, STL); disc(s, (e*.72, y, .009), EAST, NORTH, .024, (STRIP, FLAME)[y > 1.2], OFF, 10)
def trim(s):
    n = lambda x, z: V((x, Y1-.004, z)); checks(s, -HX+.06, HX-.06, .99, n, EAST); [box(s, (0, Y1-.008, z), (2*HX-.12, .016, .022), PAINT, RED_) for z in (.975, 1.155)]
    e = lambda y, z: V((HX-.054, -y, z)); checks(s, -Y1, 2.93, .99, e, SOUTH); [box(s, (HX-.058, 0, z), (.016, 5.8, .022), PAINT, RED_) for z in (.975, 1.155)]
    box(s, (0, Y1-.01, .06), (9.2, .02, .12), PAINT, NAVY); box(s, (HX-.06, 0, .06), (.02, 5.8, .12), PAINT, NAVY)

def beds(s, col):
    """two rockets, one above the other, with beds inside"""
    X, Z = BED; y0, y1 = .02, 2.20; cbox(col, (-4.62, -.62, 0), (X+BR+.05, 2.92, 2.75))
    for e in (-1, 1):
        for y in (.20, 2.05): x = X+e*(BR+.045); cyl(s, (x, y, 0), (x, y, 2.35), .032, None, 12, PAINT, NAVY); lob(s, (x, y, 2.36), (.045, .045, .045), PAINT, SUN, 10, 6); cyl(s, (x, y, 0), (x, y, .03), .07, None, 14, PAINT, NAVY)
    for y in (.20, 2.05): [cyl(s, (X-BR-.045, y, z), (X+BR+.045, y, z), .028, None, 10, PAINT, NAVY) for z in (Z[0]-BR-.03, Z[1]-BR-.03)]
    for i, z in enumerate(Z):
        c, d = ((WHT_, RED_), (SUN, NAVY))[i]; n = 22; a = lambda t: math.pi*(1+t); P = lambda r, t, y: V((X+r*math.cos(a(t)), y, z+r*math.sin(a(t))))
        surf(s, lambda u, v: P(BR, u, lerp(y1, y0, v)), n, 5, PAINT, c); surf(s, lambda u, v: P(BR-.035, 1-u, lerp(y1, y0, v)), n, 3, PAINT, d)
        for e in (-1, 1): cyl(s, (X+e*(BR-.017), y0, z), (X+e*(BR-.017), y1, z), .034, None, 10, PAINT, d)
        for y, w in ((y0+.10, .10), (y0+.28, .035), (y1-.12, .12)): surf(s, lambda u, v: P(BR+.004, u, y+w*(.5-v)), n, 1, PAINT, d)
        # whole rings at the ends: headboard with a nose cone, footboard with an engine bell
        for y, f in ((y1, 1), (y0, -1)):
            cyl(s, (X, y-.03, z), (X, y+.03, z), BR+.012, None, 32, PAINT, d)
        disc(s, (X, y1-.031, z), EAST, UP, BR-.06, CLOTH, TAN, 28); [torus(s, (X, y1-.034, z), EAST, UP, r, .010, shade(TAN, .7), 26, 4) for r in (.17, .33)]
        prof = [(.03, .555), (.18, .53), (.33, .45), (.46, .33), (.56, .18), (.62, .05), (.635, 0)]
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]): cyl(s, (X, y1+h0, z), (X, y1+h1, z), r0, max(r1, .002), 32, PAINT, (d if h0 > .3 else c), False)
        for q in range(3):                                            # portholes round the nose
            t = -.45+q*.45; r = .50; o = V((X+r*math.cos(t), y1+.25, z+r*math.sin(t))); m = V((math.cos(t), .42, math.sin(t))).normalized(); u = m.cross(V((0, 0, 1)) if abs(m.z) < .9 else NORTH).normalized(); v = u.cross(m); cyl(s, o-m*.02, o+m*.022, .055, None, 14, PAINT, STL); disc(s, o+m*.024, u, v, .038, (BAY, STRIP)[i], OFF, 12)
        bell(s, (X, y0-.03, z), (X, y0-.42, z), .16, .36, 26, PAINT, STL); disc(s, (X, y0-.06, z), WEST, UP, .20, FLAME, OFF, 20); [torus(s, (X, y0-.03-q, z), EAST, UP, .175+q*.5, .012, CHAR, 24, 4) for q in (.10, .20, .30)]
        for t in (-.95, math.pi+.95, -math.pi/2) if i == 0 else (-.62,):  # fins
            r, w = V((math.cos(t), 0, math.sin(t))), V((-math.sin(t), 0, math.cos(t))); o = V((X, 0, z)); f = .16 if i == 0 and t == -math.pi/2 else .22; extrude(s, [o+r*(BR-.01)+NORTH*.75-w*.015, o+r*(BR-.01)+NORTH*.04-w*.015, o+r*(BR+f)-NORTH*.16-w*.015, o+r*(BR+f)+NORTH*.12-w*.015], w*.03, PAINT, d)
        # bedding
        h = z-.24; box(s, (X, (y0+y1)/2, h), (.94, y1-y0-.12, .15), CLOTH, WHT_, .05); blob(s, (X, y1-.27, h+.13), (.33, .17, .075), CLOTH, (SKY, WHT_)[i], .7, 16); D = (BLUE_, RED_)[i]
        f = lambda u, v: V((X-.485+.97*u, .12+1.42*v, h+.085+.035*math.sin(7*u+3*v)*math.sin(5*v+i)+.06*math.sin(math.pi*u)-.10*abs(2*u-1)**6)); surf(s, f, 18, 18, CLOTH, D); box(s, (X, 1.56, h+.115), (.95, .17, .05), CLOTH, shade(D, 1.7) if i == 0 else WHT_, .02)
        for q in range(9): u, v = .14+.36*(q % 3), .14+.34*(q//3); p = f(u, v); [s.face([p+UP*.012+(EAST*math.cos(g)+NORTH*math.sin(g))*.06, p+UP*.012+(EAST*math.cos(g+2.2)+NORTH*math.sin(g+2.2))*.026, p+UP*.012+(EAST*math.cos(g-2.2)+NORTH*math.sin(g-2.2))*.026][::-1], CLOTH, SUN if i == 0 else WHT_) for g in (0, 1.57, 3.14, 4.71)]
        nm = ('MAGPIE', 'BISCUIT')[i]; label_ = V((X+BR+.0155, 1.12, z-.13)); text(s, nm, .20, label_, NORTH, UP, PAINT, d, 2); star(s, (X+BR+.012, 1.72, z-.10), NORTH, .085, d if i == 0 else RED_); star(s, (X+BR+.012, .50, z-.10), NORTH, .085, d if i == 0 else RED_)
    # teeth on the lower rocket's nose, stars on the wall, ladder
    z = Z[0]; r = .553
    for j in range(7):
        t = -1.0+.17*j; Q = lambda t, y: V((X+(r-(y-.05)*.17+.005)*math.cos(t), y1+y, z+(r-(y-.05)*.17+.005)*math.sin(t))); s.face([Q(t, .05), Q(t+.085, .17), Q(t+.17, .05)][::-1], PAINT, RED_)
    x = X+BR+.12; [cyl(s, (x, y, 0), (x, y, 2.45), .022, None, 10, PAINT, SUN) for y in (-.10, .16)]; [cyl(s, (x, -.10, q), (x, .16, q), .018, None, 8, PAINT, SUN) for q in [.28+.29*i for i in range(8)]]; [cyl(s, (x, .16, q), (x-.075, .20, q), .014, None, 6, PAINT, SUN) for q in (.5, 2.2)]
    for y, q, r in ((.3, 2.72, .05), (.9, 2.62, .07), (1.5, 2.78, .045), (2.1, 2.66, .06), (.6, 1.45, .05), (1.8, 1.42, .06), (1.2, 1.50, .045)): star(s, (-HX+.053, y, q), NORTH, r, SUN)
def pole(s, col):
    """the quick way down to the hangar"""
    x, y = POLE; cyl(s, (x, y, 0), (x, y, 3.31), .045, None, 20, PAINT, BRASS); cbox(col, (x-.10, y-.10, 0), (x+.10, y+.10, 3)); cyl(s, (x, y, 0), (x, y, .012), .56, None, 40, PAINT, STL); n = 24
    for i in range(n): t, u = 2*math.pi*i/n, 2*math.pi*(i+1)/n; P = lambda r, t: (x+r*math.cos(t), y+r*math.sin(t), .0135); s.face([P(.46, t), P(.55, t), P(.55, u), P(.46, u)], PAINT, SUN if i % 2 else CHAR)
    disc(s, (x, y, .0135), EAST, NORTH, .44, PAINT, CHAR, 36)
    for i in range(8):                                                # lid like a camera's shutter
        t = i*math.pi/4; P = lambda r, q: V((x+r*math.cos(t+q), y+r*math.sin(t+q), .0155+.0006*i)); s.face([P(.07, 0), P(.425, .25), P(.425, .64), P(.425, 1.02)], PAINT, shade(STL, .75 if i % 2 else .95))
    [disc(s, (x+.505*math.cos(t), y+.505*math.sin(t), .015), EAST, NORTH, .022, EMBER, OFF, 10) for t in [i*math.pi/6+.13 for i in range(12)]]
    cyl(s, (x, y, 3.16), (x, y, 3.31), .30, .34, 28, PAINT, RED_); torus(s, (x, y, 3.15), EAST, NORTH, .29, .02, SUN, 28, 5); cyl(s, (x, y, .02), (x, y, .10), .075, .05, 16, PAINT, RED_)
    # sign round the pole, both sides
    for f, d in ((EAST, -1), (WEST, 1)): text(s, 'HANGAR', .115, (x, y+d*.052, 2.56), f, UP, PAINT, WHT_, 1); text(s, 'DOWN ONLY', .062, (x, y+d*.052, 2.44), f, UP, PAINT, SUN, 1)
    box(s, (x, y, 2.51), (.66, .10, .30), PAINT, NAVY, .012)
def simbase(s, col):
    """the part of the simulator that stays still: ring, legs, screens on the wall"""
    x, y, z = SIM; cbox(col, (x-.80, y-.90, 0), (HX-.05, y+.90, 2.1)); cyl(s, (x, y, 0), (x, y, .07), .80, .76, 40, PAINT, NAVY); torus(s, (x, y, .075), EAST, NORTH, .72, .022, SUN, 36, 5)
    for t in (.5, 2.6, 4.71): a, b = V((x+.60*math.cos(t), y+.60*math.sin(t), .07)), V((x+.36*math.cos(t), y+.36*math.sin(t), .46)); m = lerp(a, b, .55); cyl(s, a, m, .065, None, 14, PAINT, RED_); cyl(s, m, b, .036, None, 12, PAINT, STL); lob(s, a, (.085, .085, .06), PAINT, CHAR, 12, 6); torus(s, m, (b-a).orthogonal().normalized(), (b-a).normalized().cross((b-a).orthogonal().normalized()), .065, .012, SUN, 14, 4)
    bell(s, (x, y, .20), (x, y, .52), .20, .30, 24, PAINT, CHAR); [torus(s, (x, y, .22+.06*q), EAST, NORTH, .215+.018*q, .022, shade(CHAR, 1.8), 24, 4) for q in range(5)]
    X = HX-.055; box(s, (X-.01, y, 1.62), (.02, 2.12, 1.36), PAINT, NAVY, .008); display(s, 'sim', (X-.02, y, 1.68), F_W, UP, 1.90, .95, 14, .03); label(s, (X-.021, y, 2.245), F_W, 1.5, 'NO REAL SHIPS WERE HURT', SUN, CHAR, .072)
    [tube(s, [(x+.62, y+q, .05), (x+.95, y+q*1.4, .02), (X-.03, y+q*1.6, .02), (X-.03, y+q*1.6, .98)], .016, c, 7) for q, c in ((-.10, RED_), (0, SUN), (.10, BLUE_))]
def desk(s, col):
    a, b, y0 = -3.05, -.12, 2.30; t = .74; cbox(col, (a, y0, 0), (b, Y1, t)); box(s, ((a+b)/2, (y0+Y1)/2, t-.02), (b-a, Y1-y0, .045), PAINT, WOOD, .012)
    for x in (a+.27, b-.27):
        box(s, (x, (y0+Y1)/2+.01, .36), (.50, Y1-y0-.05, .66), PAINT, NAVY, .015)
        for i in range(3): box(s, (x, y0+.012, .15+i*.21), (.44, .02, .185), PAINT, (SKY, WHT_, RED_)[(i+(x > -1)) % 3], .008); cyl(s, (x, y0, .15+i*.21), (x, y0-.02, .15+i*.21), .018, None, 10, PAINT, BRASS)
    swivel(s, col, -1.40, 1.92, math.pi*0+.25, RED_)
    # things: lamp, radio, photographs, pots, model fighter stand, nodding dog's body
    x = -2.72; cyl(s, (x, 2.75, t), (x, 2.75, t+.02), .08, None, 18, PAINT, RED_); tube(s, [(x, 2.75, t), (x-.02, 2.74, t+.24), (x+.20, 2.62, t+.36)], .010, STL, 7); bell(s, (x+.18, 2.63, t+.38), (x+.25, 2.58, t+.30), .025, .070, 16, PAINT, RED_); lob(s, (x+.24, 2.59, t+.315), (.03, .03, .03), BAY, OFF, 8, 5)
    radio(s, -.36, 2.66, t+.004, .15); k = random.Random(4); cabin.plant(s, -2.98+.08, 2.80, t, .3, k)
    for x, c, d in ((-2.30, SKY, 0), (-2.08, SUN, 1), (-1.88, PNK, 2)): m = M.Translation((x, 2.80, t+.10)) @ M.Rotation(.22, 4, 'X'); s.mat(m); box(s, (0, 0, 0), (.17, .012, .20), PAINT, WOOD, .003); s.face([(-.07, -.0075, -.085), (.07, -.0075, -.085), (.07, -.0075, .085), (-.07, -.0075, .085)], PAINT, c); [(disc(s, (e, -.009, .01), EAST, UP, .024, PAINT, (.55, .32, .20), 10), disc(s, (e, -.0085, -.055), EAST, UP, .042, PAINT, (ORG, NAVY, RED_)[(d+(e > 0)) % 3], 10)) for e in ((-.032, .034) if d != 1 else (0,))]; s.mat(M())
    box(s, (-1.62, 2.76, t+.02), (.16, .16, .04), PAINT, WOOD, .008); cyl(s, (-1.62, 2.76, t+.04), (-1.62, 2.76, t+.13), .006, None, 7, PAINT, STL)
    x = -.80; box(s, (x, 2.74, t+.006), (.18, .13, .012), PAINT, CHAR); lob(s, (x+.02, 2.74, t+.07), (.075, .040, .042), PAINT, TAN, 12, 7); [cyl(s, (x+q, 2.74+w, t+.012), (x+q, 2.74+w, t+.06), .014, None, 7, PAINT, TAN) for q in (-.03, .07) for w in (-.022, .022)]; cyl(s, (x-.035, 2.74, t+.09), (x-.05, 2.74, t+.125), .018, None, 8, PAINT, TAN); tube(s, [(x+.09, 2.74, t+.09), (x+.12, 2.74, t+.14)], .008, TAN, 5)
def seat(s, col):
    a, b, y0 = -.02, 2.28, 2.36; cbox(col, (a, y0, 0), (b, Y1, .48)); box(s, ((a+b)/2, (y0+Y1)/2, .20), (b-a, Y1-y0-.02, .40), PAINT, WHT_, .012); w = (b-a)/3
    for i in range(3): x = a+(i+.5)*w; box(s, (x, (y0+Y1)/2-.01, .45), (w-.02, Y1-y0, .11), CLOTH, TAN, .035); box(s, (x, y0+.004, .20), (w-.06, .012, .28), PAINT, SKY, .005); box(s, (x, y0-.006, .29), (.14, .02, .025), PAINT, STL); [cyl(s, (x+q*w*.27, (y0+Y1)/2, .503), (x+q*w*.27, (y0+Y1)/2, .509), .012, None, 8, PAINT, shade(TAN, .5)) for q in (-1, 1)]
    pillow(s, 2.02, 2.72, .50, -.2, RED_, .19); sign(s, (-.0, Y1-.006, 2.06), F_S, .44, .62, [('NEXT', .06, .22, NAVY), ('FLIGHT', .06, .14, NAVY), ('SOON', .10, .0, RED_), ('OR LATER', .05, -.11, NAVY), ('OR NEVER', .05, -.19, NAVY)])
def table(s, col):
    x, y = TAB; cbox(col, (x-.48, y-.48, 0), (x+.48, y+.48, .74)); cyl(s, (x, y, 0), (x, y, .03), .34, .30, 28, PAINT, NAVY); cyl(s, (x, y, .03), (x, y, .71), .05, None, 14, PAINT, STL); cyl(s, (x, y, .705), (x, y, .74), .56, None, 44, PAINT, WHT_); torus(s, (x, y, .722), EAST, NORTH, .56, .020, RED_, 44, 6)
    for t, c in ((2.75, RED_), (-1.2, SUN)): a, b = x+.80*math.cos(t), y+.80*math.sin(t); cbox(col, (a-.18, b-.18, 0), (a+.18, b+.18, .47)); cyl(s, (a, b, 0), (a, b, .025), .19, .17, 20, PAINT, NAVY); cyl(s, (a, b, .02), (a, b, .42), .03, None, 10, PAINT, STL); cyl(s, (a, b, .42), (a, b, .475), .19, .185, 22, CLOTH, c)
def lockers(s, col):
    """two open lockers with flying suits and helmets, drawers and a shelf of prizes"""
    d = .62; Y = WALL_Y; k = random.Random(6); cbox(col, (1.72, Y, 0), (HX-.05, Y+d, 2.3))
    for i, (x, c, nm) in enumerate(((2.17, ORG, 'MAGPIE'), (3.07, ORG, 'BISCUIT'))):
        [box(s, (x+e*.43, Y+d/2, 1.15), (.04, d, 2.30), PAINT, NAVY) for e in (-1, 1)]; box(s, (x, Y+.015, 1.15), (.84, .03, 2.26), PAINT, shade(SKY, .75)); box(s, (x, Y+d/2, .05), (.84, d-.02, .10), PAINT, NAVY); box(s, (x, Y+d/2, 2.27), (.84, d, .06), PAINT, NAVY); box(s, (x, Y+d/2-.03, 1.82), (.82, d-.08, .03), PAINT, WHT_); sign(s, (x, Y+d+.002, 2.17), F_N, .80, .15, [(nm, .095, 0, WHT_)], RED_); box(s, (x, Y+d-.10, 1.798), (.70, .03, .014), BAY)
        eva.helm(s, x-.16, Y+.32, 1.838, math.pi-.25+.5*i, (RED_, SUN)[i], .92, (.06, .09, .16)); suit(s, x-.10, Y+.05, 1.62, c, k, i)
        X = x+.27; tube(s, [(X, Y+.04, 1.66), (X, Y+.12, 1.66)], .012, STL, 6); tube(s, [(X-.09, Y+.13, 1.05), (X-.07, Y+.12, 1.5), (X, Y+.11, 1.65), (X+.07, Y+.12, 1.5), (X+.09, Y+.13, 1.05)], .020, TAN, 7); box(s, (X, Y+.14, .98), (.24, .10, .20), CLOTH, (.22, .26, .12), .04); box(s, (X, Y+.195, 1.0), (.10, .012, .09), PAINT, SUN, .004)
        [boot(s, x+q, Y+.34+.03*(j % 2), .10, c_) for j, (q, c_) in enumerate(((-.26, CHAR), (-.13, CHAR), (.13, (TAN, PNK)[i]), (.26, (TAN, PNK)[i])))]
    x, w = 4.06, 1.02; box(s, (x, Y+d/2, .55), (w, d, 1.10), PAINT, WHT_, .015); box(s, (x, Y+d/2, 1.115), (w+.02, d+.02, .035), PAINT, WOOD, .008)
    for i in range(4): [(box(s, (x+e*.255, Y+d+.006, .19+i*.25), (.48, .016, .225), PAINT, SKY if (i+(e > 0)) % 2 else shade(SKY, 1.25), .008), box(s, (x+e*.255, Y+d+.022, .22+i*.25), (.14, .018, .022), PAINT, STL)) for e in (-1, 1)]
    label(s, (x-.255, Y+d+.0145, .87), F_N, .22, 'SOCKS', PAPER, NAVY, .034); label(s, (x+.255, Y+d+.0145, .87), F_N, .28, 'ODD SOCKS', PAPER, NAVY, .034)
    [cup(s, x-.34+.2*i, Y+.20, 1.134, .1*i, h) for i, h in enumerate((.20, .30, .17))]; duck(s, x+.30, Y+.36, 1.134, math.pi-.4, 1.1); text(s, '2ND', .034, (x-.14, Y+.2505, 1.153), F_N, UP, PAINT, WHT_, 1)
    box(s, (x, Y+.11, 1.80), (w-.04, .22, .03), PAINT, WOOD, .006); [mini(s, (x-.32+.32*i, Y+.13, 1.90), .125, (WHT_, SUN, RED_)[i], .4*i-.3, (0, 0), False) for i in range(3)]; [box(s, (x-.42+i*.055, Y+.09, 2.30-.002*(i % 3)), (.045, .13, .20+.02*(i % 3)), PAINT, (RED_, NAVY, SUN, SKY, LEAF)[i % 5]) for i in range(14)]; box(s, (x, Y+.11, 2.18), (w-.04, .22, .03), PAINT, WOOD, .006); sign(s, (x, Y+.010, 1.52), F_N, .80, .30, [('LANDED THE RIGHT', .056, .075, NAVY), ('WAY UP: 212', .056, .0, NAVY), ('THE OTHER WAY: 3', .05, -.08, RED_)])
def boot(s, x, y, z, c): cyl(s, (x, y-.05, z), (x, y-.05, z+.27), .050, .058, 12, PAINT, c); torus(s, (x, y-.05, z+.27), EAST, NORTH, .054, .010, shade(c, .6), 12, 4); lob(s, (x, y+.035, z+.045), (.050, .115, .048), PAINT, c, 12, 6); box(s, (x, y+.01, z+.008), (.10, .23, .016), PAINT, BLK, .004)
def suit(s, x, y, z, c, k, i):
    """flying overalls on a hook"""
    cyl(s, (x, y, z+.02), (x, y+.10, z+.04), .012, None, 7, PAINT, STL); ph = k.uniform(0, 5)
    f = lambda u, v: (lambda a, w: V((x+w*math.cos(a), y+.03+(.05+.06*math.sin(math.pi*min(1, v+.15)))*math.sin(a)+.010*math.sin(6*a+ph)*v, z-.72*v)))(math.pi*(1-u), .08+.15*min(1, v*3.5)-.03*v); surf(s, f, 16, 8, CLOTH, c)
    for e in (-1, 1): tube(s, [(x+e*.17, y+.06, z-.07), (x+e*.215, y+.08, z-.34), (x+e*.20, y+.09, z-.60)], .052, shade(c, .92), 9, CLOTH); tube(s, [(x+e*.095, y+.07, z-.66), (x+e*.105, y+.075, z-1.0), (x+e*.10, y+.085, z-1.34)], .078, shade(c, .95), 10, CLOTH); box(s, (x+e*.10, y+.145, z-.98), (.10, .015, .14), CLOTH, shade(c, .8), .005); cyl(s, (x+e*.20, y+.09, z-.57), (x+e*.20, y+.09, z-.615), .056, None, 10, CLOTH, NAVY)
    box(s, (x, y+.135, z-.36), (.014, .012, .52), PAINT, STL); disc(s, (x-.10, y+.148, z-.22), WEST, UP, .045, PAINT, NAVY, 16); star(s, (x-.10, y+.150, z-.22), WEST, .032, SUN); box(s, (x+.10, y+.132, z-.20), (.12, .012, .035), PAINT, WHT_); box(s, (x, y+.105, z-.68), (.40, .10, .05), CLOTH, NAVY, .015)
def rightwall(s, col):
    X = HX-.052; y = -1.35; box(s, (X-.012, y, 1.72), (.024, 1.56, .98), PAINT, WOOD, .006); box(s, (X-.026, y, 1.72), (.006, 1.48, .90), PAINT, (.05, .13, .10)); q = lambda t, z, h, dz, c=WHT_: text(s, t, h, (X-.030, y-z, 1.72+dz), F_W, UP, PAINT, c, 1)
    q('RULES OF FLYING', 0, .105, .33, SUN); q('1.  GO UP', -.0, .075, .17); q('2.  COME BACK DOWN', 0, .075, .055); q('3.  DO BOTH THE', 0, .075, -.06); q('SAME NUMBER OF TIMES', 0, .075, -.16); q('4.  HANDS OFF MY SANDWICH', 0, .062, -.30, PNK); box(s, (X-.05, y, 1.235), (.06, 1.4, .02), PAINT, WOOD); [box(s, (X-.055, y+d, 1.25), (.014, .07, .014), PAINT, c) for d, c in ((-.4, WHT_), (-.25, SUN), (.1, PNK))]
    keys(s, (X, -.30, 1.45), F_W, UP, .20, .26, 4, 5, .5)
    # screens over the desk, between the windows; scramble bell and lamp by the pole
    display(s, 'flyers', (-1.60, Y1, 1.92), F_S, UP, .46, .46, 6, .02); display(s, 'weather', (1.60, Y1, 1.92), F_S, UP, .46, .46, 6, .02); display(s, 'landings', (1.42, WALL_Y, 1.62), F_N, UP, .42, .42, 5, .02)
    w = -2.07; o = V((w, -1.02, 0)); box(s, o+V((.015, 0, 1.75)), (.03, .24, .60), PAINT, RED_, .008); cyl(s, o+V((.03, 0, 1.92)), o+V((.055, 0, 1.92)), .03, None, 12, PAINT, STL); lob(s, o+V((.06, 0, 1.92)), (.035, .10, .10), PAINT, BRASS, 18, 8); lob(s, o+V((.03, 0, 1.68)), (.055, .055, .065), EMBER, OFF, 14, 7); torus(s, o+V((.032, 0, 1.68)), NORTH, UP, .062, .010, STL, 16, 4); label(s, o+V((.031, 0, 1.53)), F_E, .20, 'RUN', SUN, CHAR, .06)

# ================================================================== PARTS THAT MOVE
def sim(s):
    """cockpit ball, open at the back; the pilot looks along +x. Origin in the middle of the ball"""
    R = .74; T = lambda u, v, r: V((r*math.sin(v)*math.cos(u), r*math.sin(v)*math.sin(u), -r*math.cos(v)))       # v from the bottom up
    surf(s, lambda u, v: T(2*math.pi*u, 1.42*v+1e-3, R), 40, 9, PAINT, WHT_); surf(s, lambda u, v: T(-2*math.pi*u, 1.42*v+1e-3, R-.03), 40, 9, PAINT, NAVY); h = -R*math.cos(1.42); r = R*math.sin(1.42); torus(s, (0, 0, h), EAST, NORTH, r-.012, .030, RED_, 44, 6)
    # hoop over the pilot and the round front window
    [tube(s, [(x, -r*q*math.cos(t), h+.86*q*math.sin(t)) for t in [i*math.pi/16 for i in range(17)]], .030, WHT_, 8) for x, q in ((-.12, .985),)]
    c = V((.52, 0, .30)); torus(s, c, NORTH, UP, .46, .034, RED_, 40, 7); torus(s, c+EAST*.02, NORTH, UP, .16, .020, WHT_, 24, 6); [cyl(s, c+EAST*.02+(NORTH*math.cos(t)+UP*math.sin(t))*.17, c+(NORTH*math.cos(t)+UP*math.sin(t))*.45, .014, None, 8, PAINT, WHT_) for t in [i*math.pi/4 for i in range(8)]]
    for e in (-1, 1): cyl(s, (.50, e*.40, .52), (-.12, e*.58, .52+.02), .022, None, 8, PAINT, WHT_); tube(s, [(.46, e*.44, .10), (.38, e*.60, h)], .022, WHT_, 8)
    # seat, stick, pedals, panel with switches
    box(s, (-.22, 0, -.30), (.46, .46, .12), CLOTH, TAN, .04); m = s.M; s.mat(m @ M.Translation((-.46, 0, .10)) @ M.Rotation(-.18, 4, 'Y')); box(s, (0, 0, 0), (.11, .46, .80), CLOTH, TAN, .045); box(s, (-.058, 0, -.02), (.012, .34, .62), PAINT, NAVY, .004); star(s, (-.0655, 0, .08), F_W, .10, SUN); star(s, (-.0655, 0, -.15), F_W, .06, WHT_); [box(s, (.058, 0, z), (.012, .40, .012), CLOTH, shade(TAN, .6)) for z in (-.2, -.05, .1)]; box(s, (.01, 0, .46), (.10, .28, .18), CLOTH, RED_, .04); [box(s, (.062, e*.12, .05), (.014, .045, .60), CLOTH, SUN, .004) for e in (-1, 1)]; s.mat(m)
    cyl(s, (-.22, 0, -.66), (-.22, 0, -.36), .10, .13, 14, PAINT, CHAR); cyl(s, (.10, 0, -.60), (.08, 0, -.12), .020, None, 10, PAINT, STL); lob(s, (.075, 0, -.06), (.034, .034, .075), PAINT, CHAR, 12, 7); cyl(s, (.075, 0, .01), (.075, 0, .025), .013, None, 8, EMBER, OFF)
    u = V((.42, 0, .30)).normalized(); f = V((0, -1, 0)); o = V((.40, 0, -.10)); n = f.cross(u); obox(s, o, f, u, n, .42, .13, .02, PAINT, CHAR, .008); keys(s, o+n*.022-f*.24, f, u, .24, .18, 5, 4, .6, False); keys(s, o+n*.022+f*.24, f, u, .24, .18, 5, 4, .6, False); cyl(s, o+n*.015, o+n*.030, .085, None, 20, PAINT, WHT_); disc(s, o+n*.031, f, u, .072, PAINT, CHAR, 20); obox(s, o+n*.032+(f*.4+u*.6)*.03, (f*.4+u*.6).normalized(), (u*.4-f*.6).normalized(), n, .035, .004, .001, PAINT, RED_)
    for e in (-1, 1): box(s, (.30, e*.13, -.50), (.03, .10, .14), PAINT, STL, .006); box(s, (-.10, e*.44, -.12), (.40, .10, .04), PAINT, CHAR, .01); [cyl(s, (-.22+.07*i, e*.44, -.10), (-.22+.07*i, e*.44, -.055), .008, None, 6, PAINT, (RED_, SUN, WHT_, STL, STL)[i]) for i in range(5)]
    for base in (-math.pi/2, math.pi):                                # NO 1, letter by letter so that it follows the ball
        for ch, w in (('N', -.21), ('O', -.02), ('1', .22)): u = base+w; v = 1.17; m_ = T(u, v, 1.); up_ = V((math.cos(v)*math.cos(u), math.cos(v)*math.sin(u), math.sin(v))); text(s, ch, .17, m_*(R+.007), up_.cross(m_), up_, PAINT, RED_, 2)
    # furry dice
    [(cyl(s, (.50, y, .70), (.50, y, .70-L), .003, None, 4, CLOTH, WHT_), box(s, (.50, y, .665-L), (.065, .065, .065), CLOTH, PNK, .012), [disc(s, (.466, y+a, .665-L+b), SOUTH, UP, .008, PAINT, WHT_, 8) for a, b in ((-.017, -.017), (0, 0), (.017, .017))]) for y, L in ((-.05, .12), (.05, .19))]
def mobile(s):
    """hangs over the table; origin at the hook"""
    cyl(s, (0, 0, 0), (0, 0, -.24), .004, None, 5, PAINT, CHAR); [cyl(s, (.40*math.cos(t), .40*math.sin(t), -.24), (-.40*math.cos(t), -.40*math.sin(t), -.24), .008, None, 6, PAINT, WOOD) for t in (0, math.pi/2)]
    for i, (L, c) in enumerate(((.22, WHT_), (.34, SUN), (.18, RED_), (.30, SKY))): t = i*math.pi/2; x, y = .40*math.cos(t), .40*math.sin(t); cyl(s, (x, y, -.24), (x, y, -.24-L+.03), .003, None, 4, PAINT, CHAR); mini(s, (x, y, -.24-L), .135, c, t+math.pi, (.12, .18), False)
    lob(s, (0, 0, -.40), (.075, .075, .075), PAINT, SUN, 16, 9); cyl(s, (0, 0, -.24), (0, 0, -.33), .003, None, 4, PAINT, CHAR); torus(s, (0, 0, -.40), V((1, 0, .3)).normalized(), NORTH, .125, .010, ORG, 26, 4)
def onstand(s): mini(s, (0, 0, .09), .17, SKY, 0, (-.25, .2))
def dog(s): lob(s, (-.028, 0, .012), (.040, .030, .030), PAINT, TAN, 12, 7); lob(s, (-.064, 0, .002), (.022, .018, .016), PAINT, shade(TAN, 1.5), 9, 5); lob(s, (-.085, 0, .008), (.007, .008, .007), PAINT, BLK, 7, 4); [lob(s, (-.018, e*.030, .004), (.014, .008, .028), PAINT, shade(TAN, .5), 7, 5) for e in (-1, 1)]; [lob(s, (-.056, e*.017, .026), (.006, .006, .006), PAINT, BLK, 6, 4) for e in (-1, 1)]
SPIN = [('Swing_X_7_7_Sim', sim, SIM), ('Spin_Y_3_Mobile', mobile, (TAB[0], TAB[1], 3.30)), ('Spin_Y_5_ModelShip', onstand, (-1.62, 2.76, .84)), ('Swing_Z_35_14_DogHead', dog, (-.85, 2.74, .875)), ('Spin_Z_1_SecondHand', pods.hand, (1.42, WALL_Y+.056, 2.20))]

# ================================================================== SETTINGS
def setting(s, kind):
    k = random.Random('pilot'+kind); x, y = TAB; X, Z = BED
    if kind == 'A':
        # a model on the table, half built, and most of the glue
        m = V((x-.05, y-.05, .755)); sheet(s, x-.22, y+.20, .7425, .5, (.62, .72, .80), .13, .17); lob(s, m+V((0, .02, .13)), (.12, .125, .12), PAINT, WHT_, 16, 9); torus(s, m+V((0, -.10, .13)), EAST, UP, .055, .009, RED_, 14, 4); cyl(s, m+V((.11, .02, .13)), m+V((.25, .02, .13)), .026, .02, 10, PAINT, STL); extrude(s, [m+V((.25, .02+.19*math.sin(t), .13+.13*math.cos(t)*1.0)) for t in [i*math.pi/3 for i in range(6)]], (.016, 0, 0), PAINT, NAVY, WHT_)
        extrude(s, [(x-.33+.17*math.cos(t), y-.24+.13*math.sin(t), .742) for t in [i*math.pi/3+.2 for i in range(6)]], (0, 0, .014), PAINT, NAVY, WHT_)
        q = V((x+.28, y-.24, .744)); [box(s, q+V((0, (i-1.5)*.055, .004)), (.24, .006, .006), PAINT, STL) for i in range(4)]; [box(s, q+V((e*.117, 0, .004)), (.006, .17, .006), PAINT, STL) for e in (-1, 1)]; [cyl(s, q+V((-.08+.055*i, -.027+.055*(i % 2), 0)), q+V((-.08+.055*i, -.027+.055*(i % 2), .010)), .016, None, 9, PAINT, STL) for i in range(4)]
        [(cyl(s, (a, b, .742), (a, b, .78), .024, None, 12, PAINT, WHT_), cyl(s, (a, b, .780), (a, b, .7815), .021, None, 12, PAINT, c)) for a, b, c in ((x+.32, y+.22, RED_), (x+.38, y+.14, NAVY), (x+.25, y+.28, SUN))]; tube(s, [(x+.10, y+.30, .748), (x+.26, y+.36, .750)], .005, WOOD, 6); tube(s, [(x+.12, y-.40, .752), (x+.20, y-.42, .752)], .013, SUN, 8); cyl(s, (x+.20, y-.42, .752), (x+.235, y-.429, .752), .006, .002, 6, PAINT, RED_); [lob(s, (x+.24+.02*i, y-.40+.012*(i % 2), .744), (.012, .010, .003), PAINT, (.85, .85, .78), 7, 4) for i in range(4)]
        cat(s, .75, 2.64, .505); book(s, 1.42, 2.62, .505, .4, NAVY); cabin.mug(s, x-.42, y+.02, .742, RED_); cabin.mug(s, -1.05, 2.52, .742, SUN); sheet(s, -1.95, 2.50, .7635, .1, (.62, .72, .80), .14, .10); sheet(s, -1.35, 2.48, .7635, -.3); bear(s, X-.18, 1.72, Z[1]-.13, .9, TAN, .8); pillow(s, .3, 2.72, .50, .15, SKY, .18)
        cloth_p(s, lambda u, v: V((-1.40-.07+(u-.5)*.46, 1.92-.29+.05*math.sin(5*u)-(.05 if v < .5 else -.04), 1.10-.55*abs(v-.45))), 8, 10, TAN); [boot(s, a, b, .002, NAVY) for a, b in ((-2.95, -.38), (-2.78, -.30))]; duck(s, 3.95, 2.3, .002, 2.2, 1.3); sheet(s, 1.15, .02, .005, .8)
        box(s, (1.95, 2.50, .54), (.30, .22, .06), PAINT, RED_, .006); text(s, '1000 PIECES', .034, (1.95, 2.50, .571), EAST, NORTH, PAINT, WHT_, 1); text(s, '(996)', .034, (1.95, 2.455, .571), EAST, NORTH, PAINT, SUN, 1)
    elif kind == 'B':
        # planes everywhere, three hoops to aim at, a leader board
        cs = (PAPER, PAPER, PAPER, SKY, SUN, PNK, (.62, .75, .45), ORG); n = 0
        while n < 62:
            a, b = k.uniform(-3.0, 4.4), k.uniform(-2.1, 2.2)
            if a < -1.9 and b < -.7 or a > 2.4 and b > -.2 or math.hypot(a-POLE[0], b-POLE[1]) < .6 or math.hypot(a-x, b-y) < .42 or math.hypot(a+1.4, b-1.92) < .4: continue
            plane(s, a, b, .052, k.uniform(0, 6.3), k.uniform(.75, 1.15), k.choice(cs), 0, k.choice((0, 0, .5, -.6))); n += 1
        [plane(s, *p, k.uniform(0, 6.3), 1, k.choice(cs), q) for p, q in (((x-.2, y+.1, .795), 0), ((x+.25, y-.2, .795), 0), ((x+.05, y+.32, .795), 0), ((-2.3, 2.5, .81), 0), ((-1.1, 2.55, .81), 0), ((.4, 2.6, .55), 0), ((1.2, 2.55, .55), 0), ((X, 1.0, Z[0]-.06), 0), ((X+.1, .6, Z[1]-.05), 0), ((3.1, -2.6, 2.35), 0), ((4.1, -2.5, 1.18), 0), ((3.9, .3, .13), 0))]
        [plane(s, a, b, 3.17, k.uniform(0, 6), 1, k.choice(cs), -1.35) for a, b in ((-.9, -.9), (1.0, -.7), (-.4, 1.5), (2.1, -.6), (1.3, 1.6))]
        for i, (a, b, c, r, q) in enumerate(((-.55, 1.35, 2.22, .30, RED_), (.10, -.30, 2.30, .24, SUN), (1.75, -.55, 2.20, .19, BLUE_))): torus(s, (a, b, c), EAST, UP, r, .018, q, 30, 6); [cyl(s, (a+e*r*.6, b, c+r*.8), (a+e*r*.35, b, 3.30), .004, None, 4, PAINT, WHT_) for e in (-1, 1)]; box(s, (a, b-.012, c-r-.075), (.15, .010, .10), PAINT, PAPER); sign(s, (a, b-.02, c-r-.075), F_S, .15, .10, [(str((10, 20, 50)[i]), .07, 0, NAVY)], PAPER)
        plane(s, .10, -.05, 2.33, .1, 1.2, PNK, .1, .2); plane(s, -.50, 1.05, 2.2, -.1, 1.2, SKY, -.1, -.2)
        a, b = 1.55, -1.62; [cyl(s, (a+e*.33, b, 0), (a+e*.28, b-.05, 1.62), .016, None, 8, PAINT, WOOD) for e in (-1, 1)]; cyl(s, (a, b-.45, 0), (a, b-.08, 1.5), .016, None, 8, PAINT, WOOD); s.mat(M.Translation((a, b, 1.10))); box(s, (0, 0, 0), (.84, .03, .78), PAINT, WOOD, .006); box(s, (0, .016, 0), (.78, .006, .72), PAINT, (.05, .13, .10)); [text(s, t, h, (0, .0195, z), F_N, UP, PAINT, c, 1) for t, h, z, c in (('PAPER PLANE CUP', .068, .28, SUN), ('MAGPIE   110', .070, .14, WHT_), ('BISCUIT   110', .070, .03, WHT_), ('THE CAT   340', .070, -.08, PNK), ('NO GLUE. NO ENGINES', .046, -.21, SKY), ('(AGAIN, BISCUIT)', .046, -.28, SKY))]; s.mat(M())
        plane(s, x-.02, y-.02, .86, 2.2, 2.6, WHT_); cup(s, x+.35, y+.25, .742, 0, .34); cat(s, 1.55, 2.64, .505); [sheet(s, x-.32+.01*i, y-.25, .7425+.001*i, .3+.05*i, PAPER, .09, .125, 0) for i in range(5)]
        quad(s, -.62, -.99, .62, -.94, .0062, PAINT, RED_); text(s, 'STAND BEHIND HERE', .075, (0, -1.06, .0066), EAST, NORTH, PAINT, SUN, 1)
    else:
        # a full size fighter, more or less, built over the table
        c = CARD; z = .755; f = lambda q: shade(CARD, k.uniform(.85, 1.15)); H = .92; w = .47; t = math.pi/8; n = 8
        R = .60; ztop = 1.72; P = lambda r, i, h: V((x+r*math.cos(t+i*math.pi/4), y+r*math.sin(t+i*math.pi/4), h))
        rows = [(R*.80, .80), (R, 1.04), (R, 1.42), (R*.72, 1.68)]
        for (r0, h0), (r1, h1) in zip(rows, rows[1:]):
            for i in range(n):
                if i in (5, ) and h0 == 1.04: continue                # window at the front
                q = [P(r0, i, h0), P(r0, i+1, h0), P(r1, i+1, h1), P(r1, i, h1)]; s.face(q, PAINT, f(0)); s.face([p*1-(V((p.x-x, p.y-y, 0))).normalized()*.012 for p in q][::-1], PAINT, shade(CARD, .55))
        s.face([P(R*.72, i, 1.68) for i in range(n)], PAINT, c); s.face([P(R*.72, i, 1.672) for i in range(n)][::-1], PAINT, shade(CARD, .55)); disc(s, (x, y, .755), EAST, NORTH, .47, CLOTH, BLUE_, 24)
        fr = (P(R, 5, 0)+P(R, 6, 0))/2; d = V((fr.x-x, fr.y-y, 0)).normalized(); u = V((-d.y, d.x, 0)); L = (P(R, 5, 0)-P(R, 6, 0)).length; ce = V((fr.x, fr.y, 1.23)); [obox(s, ce+u*e*(L/2-.02)+d*.006, u, UP, u.cross(UP), .02, .19, .006, PAINT, STL) for e in (-1, 1)]; [obox(s, ce+UP*e*.175+d*.006, u, UP, u.cross(UP), L/2, .016, .006, PAINT, STL) for e in (-1, 1)]; [obox(s, ce+d*.004, (u*math.cos(g)+UP*math.sin(g)), (UP*math.cos(g)-u*math.sin(g)), d, .22, .008, .004, PAINT, STL) for g in (.75, -.75, 1.57)]
        # wings: boxes opened out flat, crayon lines, a lot of tape
        for e in (-1, 1):
            o = V((x+e*.92, y, .86)); s.mat(M.Translation(o) @ M.Rotation(e*.05, 4, 'Y')); pts = [(0, .66*math.sin(a), .85*math.cos(a)) for a in [i*math.pi/3 for i in range(6)]]; extrude(s, pts, (e*.03, 0, 0), PAINT, c, shade(c, .6))
            for fx in (e*.0325, -e*.0025): [obox(s, V((fx, .33*math.sin(a), .425*math.cos(a))), V((0, .66*math.sin(a), .85*math.cos(a))).normalized(), V((0, .85*math.cos(a), -.66*math.sin(a))).normalized(), EAST, .40, .014, .0015, PAINT, NAVY) for a in [i*math.pi/3 for i in range(6)]]
            n_ = F_E if e > 0 else F_W; [star(s, V((e*.0345, a, b)), n_, .10, q_) for a, b, q_ in ((.30, .05, RED_), (-.30, .05, SUN))]; text(s, ('BANG', 'ZOOM')[e > 0], .16, V((e*.0345, 0, -.44)), n_, UP, PAINT, RED_, 1); s.mat(M()); cyl(s, (x+e*.50, y, 1.16), (x+e*.90, y, 1.10), .10, .09, 16, PAINT, shade(PAPER, .95)); [obox(s, V((x+e*.55, y+b, 1.30)), V((1, .3*b, 0)).normalized(), NORTH, UP, .09, .025, .003, PAINT, STL) for b in (-.12, .10)]
        [bell(s, (x+a, y+.50, 1.16), (x+a, y+.74, 1.16), .07, .12, 16, PAINT, (RED_, SUN)[a > 0]) for a in (-.17, .17)]; [disc(s, (x+a, y+.60, 1.16), WEST, UP, .075, CLOTH, ORG, 12) for a in (-.17, .17)]
        lob(s, (x, y, 1.70), (.14, .14, .085), PAINT, STL, 16, 7); cyl(s, (x, y, 1.78), (x, y, 1.98), .005, None, 5, PAINT, STL); lob(s, (x, y, 1.99), (.022, .022, .022), PAINT, RED_, 8, 5)
        lob(s, (x, y+.05, 1.60), (.06, .06, .05), FLAME, OFF, 10, 6); bear(s, x-.02, y-.28, .765, .15, TAN, 1.15); torus(s, (x+.02, y-.40, .93), EAST, V((0, .5, .85)).normalized(), .085, .010, CHAR, 18, 5)
        # lamps on a string, blanket den over the seat, tools of the trade
        S_ = [(-HX+.10, 2.2, 2.85), (-1.2, 2.55, 2.66), (.72, .98, 2.86), (2.6, 2.5, 2.68), (4.5, 2.6, 2.85)]; pts = []
        for a, b in zip(S_, S_[1:]): a, b = V(a), V(b); pts += [lerp(a, b, i/8)-UP*.22*math.sin(math.pi*i/8) for i in range(8)]
        tube(s, pts, .005, CHAR, 5); [lob(s, p-UP*.035, (.022, .022, .032), (FLAME, BAY, EMBER, GREEN)[i % 4], OFF, 8, 5) for i, p in enumerate(pts) if i % 2]
        [box(s, (a, b, h/2), (l, w_, h), PAINT, f(0), .006) for a, b, l, w_, h in ((-.95, -1.25, .46, .36, .34), (2.85, -1.55, .50, .42, .40))]; [box(s, (a, b, h+.002), (l, .05, .003), PAINT, shade(PAPER, .8)) for a, b, l, h in ((-.95, -1.25, .46, .34), (2.85, -1.55, .50, .40))]; text(s, 'SPARE WINGS', .055, (-.95, -1.4305, .19), F_S, UP, PAINT, NAVY, 1); cat(s, 2.85, -1.55, .404)
        torus(s, (-.35, -.72, .035), EAST, NORTH, .055, .024, STL, 18, 7); torus(s, (.42, -.95, .035), EAST, NORTH, .055, .024, STL, 18, 7); [tube(s, [(a, b, .010), (a+.09*math.cos(c), b+.09*math.sin(c), .010)], .008, q, 7) for a, b, c, q in ((-.1, -.62, .4, RED_), (.12, -.80, 2.0, SUN), (-.28, -1.0, 1.1, BLUE_), (.3, -.55, 2.7, LEAF), (.0, -1.12, .1, PNK))]; [quad(s, a, b, a+.12, b+.07, .006+.0004*i, PAINT, f(0)) for i, (a, b) in enumerate(((-.5, -.5), (.2, -1.2), (-.15, -.9), (.45, -.62)))]
        sign(s, (-.40, 2.262, .46), F_S, .52, .32, [('NO GROWN UPS', .056, .08, RED_), ('(we are both 41)', .050, -.03, NAVY), ('bring biscuits', .045, -.11, NAVY)], CARD); cloth_p(s, lambda u, v: V((lerp(.0, 1.0, u), 2.36-.02-.012*math.sin(14*u), .52-.42*v+.02*math.sin(8*u))), 14, 6, RED_); [plane(s, a, b, .052, c, 1, q) for a, b, c, q in ((-1.1, -.3, 1.0, SKY), (1.6, -.35, 3.0, PAPER))]; pillow(s, .35, 2.70, .50, .1, SKY, .2); pillow(s, .85, 2.70, .50, -.2, SUN, .19); duck(s, 1.35, 2.62, .505, .3, 1.2)
LAMPS = [((-1.5, 0, 2.75), .85, 7, 'w'), ((1.5, -.3, 2.75), .90, 7, 'w'), ((3.6, -.7, 2.70), .60, 6, 'w'), ((3.75, .82, 1.75), .28, 3.5, 'c'), ((-3.25, -1.9, 2.4), .45, 4, 'w')]
VIEWS = {'door': ((-.35, -2.45, 1.7), (.5, 1.6, 1.15), 11, 0), 'beds': ((-.9, -.75, 1.65), (-4.1, 1.4, 1.25), 13, 0), 'sim': ((.9, -.55, 1.7), (4.0, 1.0, 1.25), 14, 0), 'cockpit': ((3.06, .82, 1.62), (4.6, .82, 1.42), 11, 0), 'locker': ((2.0, .10, 1.65), (3.1, -3.0, 1.25), 13, 0), 'desk': ((-1.3, .9, 1.65), (-1.5, 2.9, 1.10), 12, 0), 'model': ((.4, -.1, 1.6), (.75, 1.0, .85), 20, 0), 'planes': ((-.5, -2.5, 1.7), (.7, 1.0, 1.2), 11, 1), 'cup': ((.2, .1, 1.65), (2.0, -2.0, 1.2), 13, 1), 'card': ((-.3, -1.9, 1.65), (.75, 1.0, 1.0), 14, 2), 'card2': ((2.3, -1.4, 1.6), (.4, 1.2, 1.0), 13, 2), 'wash': ((-1.1, -1.65, 1.6), (-4.0, -1.8, 1.1), 12, 0)}
