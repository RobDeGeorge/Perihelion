"""EVA prep: where people get into spacesuits. Five suits on stands, a dressing frame with a hoist, helmets, tools and a suit check desk;
at the starboard end a real airlock, inner hatch open, outer hatch shut. The outer hatch shows on the hull (air_port() in deckplan.py).
Room space as in mess.py, x from -9.45 to 9.45. Settings: A going out, B mending day, C somebody has come in."""
import cabin, stores, pods
from mess import *
from medbay import limb, pane
from lounge import cloth, extrude, book, pillow
from gym import tube, ring
from mach import label, cone, cloth_p, rev, hazard, radio, board, spanner
from stores import slab, lob, can, torus, duck
from office import swivel
from pods import outline
HX = 9.45; WINX = (-4., -2.4, -.8, .8, 2.4, 4.); WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter        # the hull gives two to four of these six
XP, HA, PORT = 5.30, 7.40, 1.62                                    # airlock partition, middle of the outer hatch (as in deckplan.py), height of its porthole
PALE_ = (.70, .74, .71); PINE = (.045, .17, .17); CORAL = (.80, .20, .07); RUB = (.045, .048, .055); GRAPH = (.12, .13, .15); MUST = (.76, .47, .06); PAPER = (.82, .79, .68); SUIT = (.80, .79, .74); GOLD = (.88, .50, .07); SKY_ = (.20, .42, .60); MOSS = (.22, .40, .14); PLUM = (.36, .10, .26); BRASS = (.52, .35, .11); CORK = (.50, .31, .15); GOO = (.24, .60, .22); LINER = (.90, .86, .76)
COLOUR = {'w': [1, .88, .70], 'n': [.94, .97, 1], 'r': [1, .52, .30]}
CREW = (('IRIS', CORAL), ('OKORO', SKY_), ('BEA', MUST), ('TOVE', MOSS), ('SPARE', PLUM)); RX = [-8.55+1.35*i for i in range(5)]; DON = (-5.7, .55)
W = lambda x, z, d=0.: V((x, WALL_Y+d, z))

# ================================================================== THE SUIT, in pieces, facing -y, feet at z 0
def legs(s, c):
    for e in (-1, 1):
        x = e*.135; box(s, (x, -.045, .055), (.17, .34, .11), PAINT, RUB, .03); lob(s, (x, -.03, .14), (.090, .145, .085), PAINT, SUIT, 12, 6); cyl(s, (x, 0, .17), (x, 0, .30), .098, .092, 14, PAINT, SUIT, False)
        for z0, z1, r0, r1 in ((.30, .50, .10, .115), (.54, .82, .118, .135)): cyl(s, (x, 0, z0), (x*(1 if z0 < .5 else .96), 0, z1), r0, r1, 14, CLOTH, SUIT, False)
        for z, r in ((.29, .092), (.49, .108), (.525, .110), (.56, .108)): torus(s, (x, 0, z), EAST, NORTH, r, .022, shade(SUIT, .82) if z > .3 else GRAPH, 14, 5)
        cyl(s, (x, 0, .66), (x, 0, .71), .132, .134, 14, PAINT, c, False); lob(s, (x, -.095, .52), (.062, .030, .075), PAINT, GRAPH, 8, 5)
    lob(s, (0, 0, .87), (.255, .175, .15), CLOTH, SUIT, 16, 7); torus(s, (0, 0, .985), EAST, NORTH, .205, .022, STEEL, 20, 6)
def torso(s, c, name='', arms=None, gloves=True):
    lob(s, (0, 0, 1.245), (.285, .195, .30), CLOTH, SUIT, 18, 9); box(s, (0, .235, 1.30), (.50, .24, .72), PAINT, SUIT, .06); box(s, (0, .362, 1.42), (.36, .02, .30), PAINT, c, .008); [cyl(s, (e*.13, .24, 1.62), (e*.13, .24, 1.72), .055, .045, 12, PAINT, STEEL) for e in (-1, 1)]; box(s, (0, .362, 1.08), (.30, .02, .16), PAINT, GRAPH)
    box(s, (0, -.215, 1.22), (.31, .10, .22), PAINT, shade(SUIT, .9), .02); [cyl(s, (-.095+q*.063, -.263, 1.27), (-.095+q*.063, -.285, 1.27), .020, None, 10, PAINT, (CORAL, SKY_, MUST, GRAPH)[q]) for q in range(4)]; box(s, (-.05, -.268, 1.18), (.15, .008, .07), GREEN); box(s, (.09, -.268, 1.18), (.07, .012, .08), PAINT, GRAPH)
    if name: box(s, (-.0, -.176, 1.41), (.20, .035, .060), PAINT, c); text(s, name, .042, (0, -.195, 1.41), F_S, UP, PAINT, WHT, 1)
    for e, a in zip((-1, 1), arms or (((-.42, -.03, 1.22), (-.40, -.17, .98)), ((.42, -.03, 1.22), (.40, -.17, .98)))):
        sh, el, ha = V((e*.27, .0, 1.45)), V(a[0]), V(a[1]); lob(s, sh, (.125, .125, .125), CLOTH, SUIT, 12, 7); cyl(s, sh, el, .100, .088, 12, CLOTH, SUIT, False); lob(s, el, (.092, .092, .092), CLOTH, shade(SUIT, .85), 10, 6); cyl(s, el, ha, .085, .070, 12, CLOTH, SUIT, False); m = sh.lerp(el, .55); d = (el-sh).normalized(); cyl(s, m-d*.028, m+d*.028, .101, None, 12, PAINT, c, False); d = (ha-el).normalized(); cyl(s, ha-d*.03, ha+d*.01, .080, None, 12, PAINT, STEEL)
        if gloves: glove(s, ha+d*.07, d, e, c)
    for e in (-1, 1): tube(s, [(e*.14, -.17, 1.10), (e*.24, -.16, 1.12), (e*.315, .02, 1.18), (e*.24, .17, 1.20)], .017, (CORAL, SKY_)[(e+1)//2], 7)
    torus(s, (0, 0, 1.555), EAST, NORTH, .150, .026, STEEL, 20, 6)
def glove(s, o, d, e, c=GRAPH):
    d = V(d).normalized(); a = d.orthogonal().normalized() if abs(d.x) > .95 else (EAST-d*d.x).normalized(); lob(s, o, (.055, .060, .070), CLOTH, GRAPH, 9, 6); [cyl(s, o+a*q*.030+d*.03, o+a*q*.036+d*.12, .017, .014, 7, CLOTH, GRAPH) for q in (-1, 0, 1)]; n = a.cross(d); cyl(s, o-n*.03, o-n*.085+d*.045, .018, .014, 7, CLOTH, GRAPH)
def helm(s, x, y, z, a, c, r=1., visor=GOLD):
    """helmet standing on its neck ring at z"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(r, 4)); torus(s, (0, 0, .02), EAST, NORTH, .145, .022, STEEL, 20, 5); lob(s, (0, .01, .185), (.185, .195, .190), PAINT, SUIT, 20, 11); lob(s, (0, -.052, .185), (.158, .158, .132), PAINT, visor, 18, 10)
    lob(s, (-.055, -.189, .235), (.040, .014, .024), PAINT, shade(visor, 1.0) if visor != GOLD else (1, .86, .55), 8, 5); [(cyl(s, (e*.175, .02, .20), (e*.215, .02, .20), .052, .045, 12, PAINT, c), box(s, (e*.215, -.04, .275), (.045, .10, .055), PAINT, GRAPH, .01), box(s, (e*.215, -.092, .275), (.034, .008, .042), WHITE)) for e in (-1, 1)]; box(s, (0, .02, .368), (.05, .20, .018), PAINT, c); s.mat(M())
def suit(s, x, y, z, a, c, name='', arms=None, r=1., helmet=True):
    m = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(r, 4); s.mat(m); legs(s, c); torso(s, c, name, arms); s.mat(M())
    if helmet: helm(s, x, y, z+1.555*r, a, c, r)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, PALE_, CORAL, (FLOOR, (.50, .52, .53)), SKIN); outer(s, col)
    ceiling(s, HX, 0, [-7.2, -2.4, 2.4, 7.2], (-2, -1, 0, 1), [-7.3, -3.0, 1.2, 7.4], ((.60, .62, .60), PINE, PINE), (MECH, (.22, .25, .26)), ((-1.88, .08, STEEL), (-1.68, .045, CORAL), (1.80, .10, (.36, .40, .42)), (1.58, .05, MUST)), SKIN)
    trim(s); paint(s); racks(s, col); dressing(s, col); partition(s, col); lock(s, col); hatch(s, col); bench(s, col); helmets(s, col); tools(s, col); desk(s, col); polish(s, col); walls(s)
    clock(s, 2.75, 2.62, 'SHIP TIME', 9, 10)
def outer(s, col):
    r = .24; H = [(x-WW/2, x+WW/2, SILL, HEAD) for x in WINX]+[(HA-r, HA+r, PORT-r, PORT+r)]; wall(s, None, 'y', HY-.08, .08, -HX, HX, 0, CEIL, H, SKIN, PALE_); cbox(col, (-HX, HY-.08, 0), (HX, HY, CEIL))
    for x0, x1, z0, z1 in H:
        y1 = HY+.52
        for p, q in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))): s.face([(p[0], HY-.08, p[1]), (q[0], HY-.08, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], PAINT, (.34, .35, .35))
        s.face([(x0, y1-.02, z0), (x1, y1-.02, z0), (x1, y1-.02, z1), (x0, y1-.02, z1)], GLASS)
        if z0 == SILL: frame_y(s, HY-.08, x0, x1, SILL, HEAD, .10, .06, SKIN, PINE, .13); box(s, ((x0+x1)/2, HY-.11, HEAD+.18), (WW+.1, .10, .12), PAINT, GUN, .02)
def trim(s):
    for a, b in ((-HX+.05, -.74), (.74, XP-.01)): box(s, ((a+b)/2, WALL_Y+.010, .50), (b-a, .020, 1.0), PAINT, PINE); box(s, ((a+b)/2, WALL_Y+.020, 1.03), (b-a, .040, .06), PAINT, CORAL)
    box(s, (-HX+.06, 0, .50), (.020, 5.85, 1.0), PAINT, PINE); box(s, (-HX+.07, 0, 1.03), (.040, 5.85, .06), PAINT, CORAL); a, b = -HX+.05, XP-.01; box(s, ((a+b)/2, Y1-.010, .50), (b-a, .020, 1.0), PAINT, PINE); box(s, ((a+b)/2, Y1-.020, 1.03), (b-a, .040, .06), PAINT, CORAL)
def paint(s):
    z = .005; quad(s, 1.0, -1.40, 4.9, -1.33, z, PAINT, MUST); quad(s, 1.0, -.37, 4.9, -.30, z, PAINT, MUST); s.face([(4.25, -1.12, z), (4.75, -.85, z), (4.25, -.58, z)], PAINT, MUST); text(s, 'OUT', .46, (3.55, -.85, z), EAST, NORTH, PAINT, MUST, 3)
    for q in range(4): x = 1.25+q*.42; o = -.13*(1 if q % 2 else -1); disc(s, (x, -.85+o, z), EAST, NORTH*.45, .13, PAINT, WHT, 14); disc(s, (x-.19, -.85+o, z), EAST, NORTH, .062, PAINT, WHT, 12)
    x, y = DON; n = 40; T = [2*math.pi*i/n for i in range(n+1)]
    for i, (a, b) in enumerate(zip(T, T[1:])): p = lambda r, t: (x+r*math.cos(t), y+r*math.sin(t), z); s.face([p(.98, a), p(1.10, a), p(1.10, b), p(.98, b)], PAINT, MUST if i//2 % 2 else BLK)

def racks(s, col):
    y0, y1 = WALL_Y, WALL_Y+.86
    for i, (x, (n, c)) in enumerate(zip(RX, CREW)):
        cbox(col, (x-.60, y0, 0), (x+.60, y1, 2.2)); box(s, (x, (y0+y1)/2, .06), (1.24, y1-y0, .12), PAINT, GRAPH, .015); quad(s, x-.48, y0+.12, x+.48, y1-.06, .122, PAINT, shade(GRAPH, 1.7)); box(s, (x, y1+.004, .06), (1.10, .010, .05), PAINT, c)
        box(s, (x, y0+.02, 1.32), (1.18, .04, 2.36), PAINT, PINE, .01); [box(s, (x+e*.61, y0+.22, 1.32), (.05, .44, 2.40), PAINT, SUIT, .015) for e in (-1, 1)]; box(s, (x, y0+.24, 2.60), (1.27, .48, .20), PAINT, c, .02); text(s, n, .13, (x, y0+.482, 2.60), F_N, UP, PAINT, WHT, 2); box(s, (x, y0+.24, 2.488), (1.0, .10, .024), WHITE); [box(s, (x+e*.52, y0+.06, 1.4), (.025, .03, 1.9), STRIP) for e in (-1, 1)]
        suit(s, x, y0+.46, .12, math.pi, c, n, None if n != 'SPARE' else (((-.42, -.03, 1.22), (-.40, -.17, .98)), ((.45, -.02, 1.55), (.46, -.12, 1.86))))
        for e, h in ((-1, CORAL), (1, SKY_)): limb(s, [(x+e*.13, y0+.18, 1.84), (x+e*.20, y0+.14, 2.16), (x+e*.30, y0+.10, 2.48)], .026, h, STEEL)
        keys(s, (x-.44, y0+.042, 1.28), F_N, UP, .13, .16, 3, 4, .5)
    label(s, W(-5.85, 2.84, .02), F_N, 5.0, 'PUT IT BACK THE WAY YOU FOUND IT.  NOT THE WAY OTTO DID', PAPER, BLK, .075)

def dressing(s, col):
    """stand with trousers waiting on it, torso on the hoist above (moves)"""
    x, y = DON; cbox(col, (x-.55, y-.45, 0), (x+.55, y+.50, 2.1)); cyl(s, (x, y, 0), (x, y, .14), .82, .78, 36, PAINT, GRAPH); cyl(s, (x, y, .14), (x, y, .150), .70, None, 36, PAINT, shade(GRAPH, 1.8)); cbox(col, (x-.75, y-.6, 0), (x+.75, y+.6, .14)); s.mat(M.Translation((x, y, .15)) @ M.Rotation(.35, 4, 'Z')); legs(s, CORAL)
    for e in (-1, 1): cyl(s, (e*.52, .24, 0), (e*.52, .24, 1.05), .028, None, 12, PAINT, STEEL); tube(s, [(e*.52, .24, 1.05), (e*.52, -.16, 1.05), (e*.52, -.26, .98)], .024, MUST, 10); cyl(s, (e*.52, .24, 0), (e*.52, .24, .03), .075, None, 14, PAINT, GRAPH)
    tube(s, [(-.52, .24, .62), (.52, .24, .62)], .020, STEEL, 8); s.mat(M()); box(s, (x, y, 3.17), (3.4, .12, .14), PAINT, MUST, .01); [box(s, (x+e*1.6, y, 3.27), (.10, .20, .10), PAINT, GRAPH) for e in (-1, 1)]; box(s, (x, y, 3.05), (.34, .22, .16), PAINT, GRAPH, .03); [cyl(s, (x+e*.10, y-.12, 3.05), (x+e*.10, y+.12, 3.05), .05, None, 12, PAINT, STEEL) for e in (-1, 1)]
    label(s, (x, y-.066, 3.17), F_S, 1.3, 'ARMS UP, PLEASE', MUST, BLK, .06)
    # step stool
    a, b = x+1.25, y+.75; cbox(col, (a-.22, b-.17, 0), (a+.22, b+.17, .40)); box(s, (a, b, .385), (.44, .34, .03), PAINT, CORAL, .01); [cyl(s, (a+p*.19, b+q*.14, 0), (a+p*.16, b+q*.11, .37), .015, None, 8, PAINT, STEEL) for p in (-1, 1) for q in (-1, 1)]
DY0, DY1, DZ = -1.40, -.30, 2.10; TW, LIN = .25, .25           # pressure door 1.10 x 2.10 clear; pressure wall and the lining of the lock, both 0.25 m (A-845)
def partition(s, col):
    """pressure wall of the lock with one porthole and a hinged pressure door, which stands open on the side of the suit room"""
    pz, py, pr = 1.62, 1.40, .15; wall(s, col, 'x', XP, TW, -HY+.05, HY-.07, 0, CEIL, [(DY0, DY1, 0, DZ), (py-pr, py+pr, pz-pr, pz+pr)], SKIN, PALE_); box(s, (XP+TW/2, 0, 3.16), (TW, 4.2, .33), PAINT, PINE)
    cbox(col, (XP+.05, py-pr, pz-pr), (XP+TW-.05, py+pr, pz+pr)); s.face([(XP+TW/2, py-pr, pz-pr), (XP+TW/2, py+pr, pz-pr), (XP+TW/2, py+pr, pz+pr), (XP+TW/2, py-pr, pz+pr)], GLASS)
    for k, x in ((-1, XP), (1, XP+TW)):
        X = x+k*.02; F_ = F_W if k < 0 else F_E
        ring(s, (x+k*.012, py, pz), NORTH, UP, pr+.045, .050, BRASS, 28); [cyl(s, (x, py+(pr+.045)*math.cos(q*.7854), pz+(pr+.045)*math.sin(q*.7854)), (x+k*.07, py+(pr+.045)*math.cos(q*.7854), pz+(pr+.045)*math.sin(q*.7854)), .014, None, 6, PAINT, STEEL) for q in range(8)]
        for y0, y1, z0, z1 in ((DY0-.12, DY0, 0, DZ+.12), (DY1, DY1+.12, 0, DZ+.12), (DY0, DY1, DZ, DZ+.12)): box(s, (X, (y0+y1)/2, (z0+z1)/2), (.06, y1-y0, z1-z0), PAINT, GRAPH, .008)      # steel frame the leaf seals on
        for i in range(12): z = .12+i*.172; [box(s, (x+k*.052, y, z), (.012, .09, .086), PAINT, YEL if i % 2 else BLK) for y in (DY0-.06, DY1+.06)]
        label(s, (x+k*.004, (DY0+DY1)/2, 2.52), F_, 1.14, 'AIRLOCK' if k < 0 else 'INSIDE', CORAL, WHT, .17)
        o = V((x+k*.03, DY1+.46, 1.38)); keys(s, (x, o.y, 1.38), F_, UP, .20, .26, 3, 4, .5); cyl(s, (x, o.y, 1.70), (x+k*.03, o.y, 1.70), .06, None, 16, PAINT, GRAPH); disc(s, (x+k*.032, o.y, 1.70), F_, UP, .045, GREEN, OFF, 16)
        g = V((x, DY1+.86, 1.66)); box(s, g+V((k*.012, 0, -.20)), (.024, .30, .74), PAINT, SUIT, .006); cyl(s, g, g+V((k*.06, 0, 0)), .105, None, 22, PAINT, GRAPH); disc(s, g+V((k*.062, 0, 0)), F_, UP, .09, PAINT, PAPER, 20)      # pressure gauge and equalising valve, on both faces
        [box(s, g+V((k*.064, .078*math.sin(q), .078*math.cos(q))), (.004, .008, .016), PAINT, BLK) for q in (-2.2, -1.5, -.75, 0, .75, 1.5, 2.2)]; obox(s, g+V((k*.066, .025, .022)), F_, (NORTH*.75+UP*.66).normalized(), (NORTH*-.66+UP*.75).normalized(), .003, .045, .006, PAINT, CORAL)
        v = g+V((0, 0, -.42)); cyl(s, v, v+V((k*.11, 0, 0)), .035, None, 12, PAINT, STEEL); ring(s, v+V((k*.11, 0, 0)), NORTH, UP, .085, .013, CORAL, 18); [cyl(s, v+V((k*.11, 0, 0)), v+V((k*.11, .085*math.cos(q*2.094), .085*math.sin(q*2.094))), .009, None, 6, PAINT, CORAL) for q in range(3)]
        text(s, 'KPA', .035, g+V((k*.026, 0, -.17)), F_, UP, PAINT, BLK, 1); text(s, 'EQUALISE', .032, g+V((k*.026, 0, -.52)), F_, UP, PAINT, CORAL, 1)
    label(s, (XP-.002, 1.40, 1.16), F_W, 1.0, 'KNOCK FIRST', PAPER, BLK, .085); label(s, (XP-.002, 1.40, 1.02), F_W, 1.0, 'SOMEBODY MAY BE IN SPACE', PAPER, BLK, .045)
    # the pressure door, open flat against the wall: plate with ribs, a hand wheel that drives eight dogs, hinges at the aft edge of the doorway
    W_, H_ = DY1-DY0+.10, DZ+.06; c = V((XP-.085, DY0-.03-W_/2, H_/2)); box(s, c, (.07, W_, H_), PAINT, CORAL, .02); box(s, c+V((.04, 0, 0)), (.014, W_-.10, H_-.10), CLOTH, RUB); cbox(col, (XP-.16, c.y-W_/2, 0), (XP, c.y+W_/2, H_))
    [box(s, c+V((-.045, 0, z)), (.03, W_-.16, .05), PAINT, shade(CORAL, .8), .008) for z in (-.72, -.30, .62)]; [box(s, c+V((-.045, y, 0)), (.03, .05, H_-.16), PAINT, shade(CORAL, .8), .008) for y in (-.42, .42)]
    h = c+V((-.12, 0, .12)); ring(s, h, F_W, UP, .20, .018, RUB, 24); cyl(s, h, c+V((0, 0, .12)), .035, None, 12, PAINT, STEEL); [cyl(s, h, h+(F_W*math.sin(q*2.0944)+UP*math.cos(q*2.0944))*.20, .012, None, 7, PAINT, STEEL) for q in range(3)]
    [box(s, c+V((-.045, e*(W_/2-.05), z)), (.03, .12, .06), PAINT, STEEL, .008) for e in (-1, 1) for z in (-.80, -.27, .27, .80)]; [cyl(s, (XP-.05, DY0-.03, z-.11), (XP-.05, DY0-.03, z+.11), .035, None, 10, PAINT, STEEL) for z in (.35, 1.08, 1.80)]
    cyl(s, c+V((-.036, 0, .62)), c+V((-.05, 0, .62)), .14, None, 24, PAINT, GRAPH); disc(s, c+V((-.052, 0, .62)), F_W, UP, .10, GLASS, OFF, 22); text(s, 'CLOSE ME', .085, c+V((-.037, 0, -.50)), F_W, UP, PAINT, WHT, 1); text(s, 'PRESSURE DOOR', .05, c+V((-.037, 0, -.63)), F_W, UP, PAINT, WHT, 1)

def lock(s, col):
    """the airlock itself: a pressure box inside the room, 0.25 m thick, with padded walls, grating, rails, two jet packs, tether reels"""
    a, b = XP+TW, HX-.05-LIN; Y1L, WYL, CL = Y1-LIN, WALL_Y+LIN, CEIL-LIN; hx0, hx1, hz = HA-1.0, HA+1.0, 2.70
    for lo, hi in (((b, WALL_Y, 0), (HX-.05, Y1, CEIL)), ((a, WALL_Y, 0), (b, WYL, CEIL)), ((a, Y1L, 0), (hx0, Y1, CEIL)), ((hx1, Y1L, 0), (b, Y1, CEIL)), ((hx0, Y1L, hz), (hx1, Y1, CEIL)), ((a, WYL, CL), (b, Y1L, CEIL))):
        box(s, (V(lo)+V(hi))/2, V(hi)-V(lo), PAINT, PALE_); cbox(col, lo, hi)
    for x in (hx0, hx1): box(s, (x, Y1L+LIN/2, hz/2), (.03, LIN+.01, hz), PAINT, GRAPH)
    box(s, (HA, Y1L+LIN/2, hz), (2.03, LIN+.01, .03), PAINT, GRAPH)
    for x, y in ((a+.9, -1.5), (a+.9, 1.5), (b-.9, -1.5), (b-.9, 1.5)): box(s, (x, y, CL-.02), (.9, .22, .04), PAINT, GRAPH, .01); box(s, (x, y, CL-.045), (.82, .16, .012), GLASS, OFF)      # lamps under the pressure ceiling
    quad(s, a, WYL, b, Y1L, .006, PAINT, GRAPH); [quad(s, a+.10+i*.30, WYL+.12, a+.34+i*.30, Y1L-.12, .009, PAINT, shade(GRAPH, 2.1 if i % 2 else 1.7)) for i in range(12)]; quad(s, hx0, Y1L, hx1, Y1, .007, PAINT, GRAPH)
    hazard(s, HA-.9, 1.66, HA+.9, 1.92, .012)
    # quilted pads
    P = lambda F, o, u, w: [obox(s, o+u*((i+.5)*w[0])+UP*(.62+j*.72), u, UP, F, w[0]/2-.012, .345, .05, CLOTH, (MUST, shade(MUST, .86))[(i+j) % 2], .035) for i in range(w[1]) for j in range(3)]
    P(NORTH, V((b, WYL, 0)), WEST, ((b-a)/5, 5)); P(WEST, V((b, Y1L, 0)), SOUTH, ((Y1L-WYL)/7, 7)); P(SOUTH, V((a, Y1L, 0)), EAST, ((hx0-a)/2, 2)); P(SOUTH, V((hx1, Y1L, 0)), EAST, ((b-hx1)/2, 2))
    for y0, y1, z in ((-2.45, 2.35, 2.52), ): tube(s, [(b-.16, y0, z), (b-.16, y1, z)], .022, CORAL, 10); [cyl(s, (b, y, z), (b-.16, y, z), .016, None, 8, PAINT, STEEL) for y in (y0+.1, 0, y1-.1)]
    for e in (-1, 1): x = HA+e*.86; tube(s, [(x, Y1, .55), (x, Y1-.13, .60), (x, Y1-.13, 1.85), (x, Y1, 1.90)], .022, CORAL, 10)
    tube(s, [(a+.3, WYL+.18, 2.52), (b-.3, WYL+.18, 2.52)], .022, CORAL, 10); [cyl(s, (x, WYL, 2.52), (x, WYL+.18, 2.52), .016, None, 8, PAINT, STEEL) for x in (a+.5, b-.5)]
    [jetpack(s, col, b-.05, y, c) for y, c in ((-.95, CORAL), (.35, SKY_))]
    for i, x in enumerate((6.1, 6.8, 7.5)):                        # tether reels
        cbox(col, (x-.28, WYL, .9), (x+.28, WYL+.36, 1.5)); box(s, (x, WYL+.09, 1.20), (.44, .12, .56), PAINT, GRAPH, .02); [cyl(s, (x, WYL+q, 1.24), (x, WYL+q+.02, 1.24), .20, None, 26, PAINT, SUIT) for q in (.15, .30)]; [torus(s, (x, WYL+.185+q*.034, 1.24), EAST, UP, .150, .020, (CORAL, MUST, SKY_)[i], 22, 6) for q in range(4)]; cyl(s, (x, WYL+.15, 1.24), (x, WYL+.36, 1.24), .035, None, 12, PAINT, STEEL)
        tube(s, [(x-.165, WYL+.24, 1.20), (x-.19, WYL+.24, .80), (x-.12, WYL+.25, .62), (x-.02, WYL+.24, .70)], .012, (CORAL, MUST, SKY_)[i], 6); box(s, (x-.01, WYL+.24, .73), (.05, .03, .10), PAINT, STEEL, .008)
    label(s, (6.8, WYL+.06, 1.76), F_N, 1.7, 'CLIP ON. THEN CLIP ON AGAIN', SUIT, CORAL, .062)
    display(s, 'airlock', (8.45, WYL+.05, 1.72), F_N, UP, .62, .62, 6, .025); box(s, (HA, .3, CL-.05), (.3, .3, .10), PAINT, GRAPH, .02)
def jetpack(s, col, X, y, c):
    """on its wall bracket, back to the wall, seat side facing -x"""
    cbox(col, (X-.75, y-.45, 0), (X, y+.45, 1.9)); s.mat(M.Translation((X, y, 0)) @ M.Rotation(-math.pi/2, 4, 'Z')); box(s, (0, -.07, 1.0), (.5, .14, 1.3), PAINT, GRAPH, .02); box(s, (0, -.27, 1.16), (.74, .28, 1.02), PAINT, SUIT, .05); box(s, (0, -.415, 1.16), (.40, .02, .86), CLOTH, RUB, .008); box(s, (0, -.27, 1.70), (.60, .24, .10), PAINT, c, .03)
    for e in (-1, 1):
        cyl(s, (e*.24, -.27, .52), (e*.24, -.27, .66), .10, None, 16, PAINT, c); tube(s, [(e*.33, -.38, 1.02), (e*.33, -.66, 1.02)], .032, SUIT, 10); box(s, (e*.33, -.62, 1.055), (.085, .16, .05), PAINT, GRAPH, .01); cyl(s, (e*.33, -.67, 1.07), (e*.33, -.68, 1.17), .014, None, 8, PAINT, STEEL); lob(s, (e*.33, -.68, 1.18), (.024, .024, .024), PAINT, c, 8, 5); box(s, (e*.24, -.418, 1.36), (.05, .012, .5), CLOTH, c)
        for z in (.72, 1.60): cyl(s, (e*.37, -.27, z), (e*.42, -.27, z), .030, .045, 10, PAINT, STEEL)
    text(s, '1' if c == CORAL else '2', .16, (0, -.427, 1.40), F_S, UP, PAINT, WHT, 2); s.mat(M())
def hatch(s, col):
    """outer hatch: shut, wheel, porthole you can see out of"""
    n = 40; O = outline(n, .56, 1.0); C = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)]; cz = 1.12; r = .20; y = Y1-.13; at = lambda q, k, d: (HA+q[0]*k, d, cz+q[1]*k); h = lambda q, d, k=1.: (HA+q[0]*r*k, d, PORT+q[1]*r*k)
    for i in range(n):
        j = (i+1) % n; s.face([h(C[i], y), at(O[i], 1, y), at(O[j], 1, y), h(C[j], y)], PAINT, CORAL); s.face([at(O[i], 1, y), at(O[i], 1, Y1), at(O[j], 1, Y1), at(O[j], 1, y)][::-1], PAINT, RUB); s.face([h(C[i], y), h(C[j], y), h(C[j], 3.495), h(C[i], 3.495)], PAINT, GRAPH)
        c = YEL if i//2 % 2 else BLK; s.face([at(O[i], 1.03, Y1-.045), at(O[i], 1.17, Y1-.045), at(O[j], 1.17, Y1-.045), at(O[j], 1.03, Y1-.045)], PAINT, c); s.face([at(O[i], 1.17, Y1-.045), at(O[i], 1.17, Y1), at(O[j], 1.17, Y1), at(O[j], 1.17, Y1-.045)][::-1], PAINT, GRAPH)
    cbox(col, (HA-.6, y-.1, 0), (HA+.6, Y1, 2.2)); ring(s, (HA, y-.01, PORT), EAST, UP, r+.02, .024, BRASS, 26); w = V((HA, y-.13, .98)); ring(s, w, EAST, UP, .25, .021, RUB, 26); cyl(s, w, (HA, y, .98), .045, None, 14, PAINT, STEEL); [cyl(s, w, w+(EAST*math.sin(q*math.pi/2+.4)+UP*math.cos(q*math.pi/2+.4))*.25, .014, None, 8, PAINT, STEEL) for q in range(4)]
    for z in (.45, 1.12, 1.80):
        for e in (-1, 1): box(s, (HA+e*.58, y-.005, z), (.20, .07, .11), PAINT, STEEL, .012)
    text(s, 'SPACE', .15, (HA, y-.004, .53), F_S, UP, PAINT, WHT, 2); text(s, 'HELMET ON?', .065, (HA, y-.004, .38), F_S, UP, PAINT, WHT, 1); box(s, (HA, Y1-.03, 2.52), (1.1, .06, .20), PAINT, GRAPH, .012); box(s, (HA-.27, Y1-.062, 2.52), (.44, .012, .11), RED); box(s, (HA+.27, Y1-.062, 2.52), (.44, .012, .11), PAINT, (.06, .20, .08)); text(s, 'SHUT', .07, (HA-.27, Y1-.0695, 2.52), F_S, UP, PAINT, BLK, 1); text(s, 'OPEN', .07, (HA+.27, Y1-.0695, 2.52), F_S, UP, PAINT, shade(PAPER, .5), 1)

# ---- the rest of the suit room
def bench(s, col):
    a, b, y0 = -4.55, 4.55, 2.34; cbox(col, (a, y0, 0), (b, Y1, .50)); n = 7; w = (b-a)/n; box(s, (0, (y0+Y1)/2, .465), (b-a, Y1-y0, .03), PAINT, GRAPH)
    for i in range(n):
        m = a+(i+.5)*w; box(s, (m, (y0+Y1)/2-.01, .50), (w-.02, Y1-y0-.02, .055), CLOTH, (CORAL, MUST, PINE)[i % 3], .02)
        for k in (0, 1):
            X = m+(k-.5)*.42; c = CREW[(i+k) % 5][1]
            if (i*2+k) % 5 != 3:
                for e in (-1, 1): x = X+e*.085; box(s, (x, y0+.22, .035), (.12, .30, .07), PAINT, RUB, .02); cyl(s, (x, y0+.28, .06), (x, y0+.28, .30), .062, .070, 12, PAINT, SUIT, False); cyl(s, (x, y0+.28, .24), (x, y0+.28, .28), .073, None, 12, PAINT, c, False); lob(s, (x, y0+.17, .085), (.056, .12, .05), PAINT, SUIT, 10, 5); disc(s, (x, y0+.28, .299), EAST, NORTH, .068, PAINT, BLK, 12)
    [box(s, (a+i*w, (y0+Y1)/2, .225), (.04, Y1-y0-.04, .45), PAINT, SUIT, .008) for i in range(n+1)]; label(s, (0, Y1-.004, 2.92), F_S, 5.2, 'COUNT YOUR FEET.  COUNT YOUR BOOTS.  THE NUMBERS SHOULD MATCH', PINE, WHT, .075)
def helmets(s, col):
    x0 = -HX+.05; d = .46; cbox(col, (x0, -1.75, 0), (x0+d, 1.35, 2.2))
    box(s, (x0+d/2, -.20, .45), (d, 3.10, .90), PAINT, GRAPH, .02); [(box(s, (x0+d+.006, -1.36+i*.775, .47), (.012, .74, .74), PAINT, SUIT, .006), box(s, (x0+d+.024, -1.36+i*.775, .74), (.025, .20, .022), PAINT, STEEL), text(s, t, .062, (x0+d+.0125, -1.36+i*.775, .52), F_E, UP, PAINT, CORAL, 1)) for i, t in enumerate(('LEFT GLOVES', 'RIGHT GLOVES', 'BOTH', 'SOCKS'))]
    [box(s, (x0+d/2-.02, -.20, z), (d-.04, 3.10, .035), PAINT, PINE, .008) for z in (1.42, 1.94)]; [box(s, (x0+d/2-.02, y, 1.42), (d-.06, .035, 1.06), PAINT, PINE) for y in (-1.74, 1.34)]
    for j, z in enumerate((.90, 1.4375)): [box(s, (x0+d-.05, -.20, z+.485), (.03, 2.9, .012), WHITE)]; [helm(s, x0+.24, -1.45+i*.625, z+.004, math.pi/2, CREW[(i+j*2) % 5][1], .93) for i in range(5) if (i, j) != (3, 1)]
    text(s, 'WHO HAS IT?', .05, (x0+d-.0395, .425, 1.42), F_E, UP, PAINT, WHT, 1); label(s, (x0+.001, -.20, 2.62), F_E, 2.5, 'YOUR HEAD GOES IN HERE', CORAL, WHT, .12)
    # glove dryer: warm air up through a row of pegs
    y = 2.05; cbox(col, (x0, 1.5, 0), (x0+.46, 2.6, 1.3)); box(s, (x0+.23, y, .40), (.44, 1.06, .80), PAINT, MUST, .03); cyl(s, (x0+.452, y, .42), (x0+.47, y, .42), .27, None, 28, PAINT, GRAPH); torus(s, (x0+.47, y, .42), NORTH, UP, .27, .02, STEEL, 28, 6); text(s, 'GLOVE DRYER', .075, (x0+.4515, y, .75), F_E, UP, PAINT, BLK, 1)
    for i in range(5):
        Y = y-.40+i*.20; cyl(s, (x0+.23, Y, .80), (x0+.23, Y, 1.08), .022, None, 8, PAINT, STEEL)
        if i != 3: cyl(s, (x0+.23, Y, .90), (x0+.23, Y, 1.08), .058, .050, 12, CLOTH, SUIT, False); cyl(s, (x0+.23, Y, .90), (x0+.23, Y, .93), .062, None, 12, PAINT, CREW[i][1]); glove_up(s, x0+.23, Y, 1.12)
def glove_up(s, x, y, z): lob(s, (x, y, z), (.055, .060, .070), CLOTH, GRAPH, 9, 6); [cyl(s, (x, y+q*.030, z+.03), (x, y+q*.040, z+.13), .017, .014, 7, CLOTH, GRAPH) for q in (-1, 0, 1)]; cyl(s, (x+.03, y, z), (x+.085, y, z+.05), .018, .014, 7, CLOTH, GRAPH)
def tools(s, col):
    a, b, y0 = -8.75, -5.05, 2.44; m = (a+b)/2; cbox(col, (a, y0, 0), (b, Y1, .95)); box(s, (m, (y0+Y1)/2, .46), (b-a, Y1-y0, .84), PAINT, PINE, .015); box(s, (m, (y0+Y1)/2-.01, .905), (b-a+.04, Y1-y0+.03, .05), PAINT, CORK, .01); T = ('TETHERS', 'MORE TETHERS', 'SPARE BOLTS', 'TAPE', 'THE GOOD TAPE', 'SNACKS')
    for i in range(6): x = a+(i+.5)*(b-a)/6; [(box(s, (x, y0-.006, z), ((b-a)/6-.03, .012, .36), PAINT, SUIT if (i+j) % 2 else shade(SUIT, .9), .005), box(s, (x, y0-.022, z+.12), (.16, .022, .02), PAINT, STEEL)) for j, z in enumerate((.26, .66))]; text(s, T[i], min(.052, .5/len(T[i])), (x, y0-.0125, .62), F_S, UP, PAINT, CORAL, 1)
    box(s, (m, Y1-.02, 1.66), (b-a, .04, 1.26), PAINT, (.50, .53, .48), .008); f = Y1-.04; H = lambda x, z: cyl(s, (x, f, z), (x, f-.07, z), .007, None, 6, PAINT, STEEL)
    [disc(s, (a+.10+i*.10, f-.0015, 1.10+j*.10), EAST, UP, .008, PAINT, GRAPH, 6) for i in range(36) for j in range(12) if (i+j) % 2]
    for i, c in enumerate((CORAL, MUST, SKY_)): x = a+.32+i*.42; H(x, 2.10); [torus(s, (x, f-.02-q*.022, 1.90), EAST*(.75+.04*q), UP, .19, .011, c, 20, 5) for q in range(3)]; box(s, (x+.02, f-.06, 1.60), (.05, .03, .12), PAINT, STEEL, .01)
    for i in range(5): x = a+1.62+i*.15; L = .34+.05*i; H(x, 2.10); cyl(s, (x, f-.03, 2.08), (x, f-.03, 2.08-L*.55), .022, None, 10, PAINT, (CORAL, MUST)[i % 2]); cyl(s, (x, f-.03, 2.08-L*.55), (x, f-.03, 2.08-L), .012, None, 8, PAINT, STEEL); box(s, (x, f-.03, 2.08-L), (.05, .03, .06), PAINT, STEEL, .008)
    # pistol drill, camera, lamp, one empty outline
    x = a+2.62; H(x, 1.98); box(s, (x, f-.055, 1.92), (.30, .085, .12), PAINT, MUST, .02); cyl(s, (x-.15, f-.055, 1.92), (x-.25, f-.055, 1.92), .025, .015, 10, PAINT, STEEL); box(s, (x+.08, f-.055, 1.79), (.07, .07, .18), PAINT, GRAPH, .012); box(s, (x+.08, f-.055, 1.68), (.12, .09, .06), PAINT, MUST, .01)
    x = a+3.18; box(s, (x, f-.07, 1.95), (.26, .13, .19), PAINT, GRAPH, .02); cyl(s, (x, f-.135, 1.95), (x, f-.21, 1.95), .065, .072, 18, PAINT, RUB); disc(s, (x, f-.2105, 1.95), EAST, UP, .058, GLASS, OFF, 18); box(s, (x+.07, f-.137, 2.02), (.06, .008, .03), RED)
    x = a+2.55; [obox(s, V((x+p, f-.002, 1.36+q)), EAST, UP, SOUTH, w/2, h/2, .003, PAINT, WHT) for p, q, w, h in ((0, .025, .42, .012), (0, -.025, .42, .012), (-.21, 0, .012, .06), (.21, 0, .012, .06))]; text(s, 'SPANNER (OUTSIDE)', .036, (x, f-.004, 1.26), F_S, UP, PAINT, WHT, 1)
    [spanner(s, a+.5+i*.16, 2.66, .93, 1.4+.1*i, .22+.03*i) for i in range(4)]; [can(s, a+1.7+i*.12, 2.70, .93, 1.04, .05, c, 12, True) for i, c in enumerate((CORAL, STEEL, MUST))]; radio(s, b-.45, 2.68, .93, .15); duck(s, b-.95, 2.66, .93, .3)
def desk(s, col):
    a, b = 1.35, 4.35; m = (a+b)/2; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.66, .95)); box(s, (m, y+.32, .74), (b-a, .64, .05), PAINT, CORK, .012); [box(s, (x, y+.30, .36), (.42, .56, .72), PAINT, PINE, .015) for x in (a+.24, b-.24)]; [box(s, (x, y+.588, z), (.36, .016, .19), PAINT, SUIT, .005) for x in (a+.24, b-.24) for z in (.16, .38, .60)]
    display(s, 'suits', (2.30, y, 1.72), F_N, UP, 1.56, .78, 12, .03); display(s, 'outside', (3.68, y, 1.72), F_N, UP, .74, .74, 8, .03)
    extrude(s, [(m-.75, y+.02, .765), (m-.75, y+.42, .765), (m-.75, y+.34, .84), (m-.75, y+.02, .98)], (1.5, 0, 0), PAINT, GRAPH); u = V((0, -.32, .14)).normalized(); n = V((0, .14, .32)).normalized()
    for i in range(4): keys(s, V((m-.54+i*.36, y+.18, .912))+n*.002, WEST, u, .28, .20, 6, 4, .4)
    s.mat(M.Translation((3.95, y+.40, .766))); cyl(s, (0, 0, 0), (0, 0, .03), .07, None, 16, PAINT, GRAPH); limb(s, [(0, 0, .03), (0, .02, .22), (0, .12, .30)], .012, STEEL, STEEL); lob(s, (0, .14, .31), (.03, .045, .03), PAINT, RUB, 10, 6); s.mat(M()); swivel(s, col, m, y+1.02, math.pi+.3, CORAL); cabin.mug(s, 1.62, y+.42, .765, MUST); board(s, 1.95, y+.44, .765, math.pi+.2)
def polish(s, col):
    """helmet bench with a buffing wheel"""
    x, y = 2.55, .95; cbox(col, (x-.75, y-.34, 0), (x+.75, y+.34, .95)); box(s, (x, y, .87), (1.5, .68, .05), PAINT, CORK, .012); [box(s, (x+p*.66, y+q*.26, .42), (.07, .07, .85), PAINT, PINE) for p in (-1, 1) for q in (-1, 1)]; box(s, (x, y, .25), (1.36, .56, .03), PAINT, PINE); [can(s, x-.45+i*.17, y-.05, .265, .47, .07, (CORAL, SUIT, MUST, SKY_, SUIT)[i], 14, True) for i in range(5)]
    box(s, (x+.40, y+.05, .95), (.28, .24, .11), PAINT, GRAPH, .02); cyl(s, (x+.30, y+.05, 1.10), (x+.54, y+.05, 1.10), .085, None, 18, PAINT, CORAL); cyl(s, (x+.05, y+.05, 1.10), (x+.30, y+.05, 1.10), .015, None, 8, PAINT, STEEL); [torus(s, (x-.34, y, .905+.02*i), EAST, NORTH, .13, .018, RUB, 18, 5) for i in range(2)]; helm(s, x-.34, y, .93, .35, CORAL)
    cloth_p(s, lambda u, v: V((x-.02+.24*u, y-.22+.20*v, .905+.012*math.sin(8*u)*math.sin(6*v))), 6, 6, MUST); label(s, (x, y-.352, .87), F_S, 1.0, 'SHINE BRIGHTLY', CORAL, WHT, .05)
def walls(s):
    o = W(-1.72, 1.86, 0); box(s, o+NORTH*.012, (.86, .024, 1.08), PAINT, SUIT, .004); box(s, o+NORTH*.026, (.80, .004, 1.02), PAINT, CORAL); [text(s, t, z_, o+V((0, .0295, z)), F_N, UP, PAINT, c, r) for t, z_, z, c, r in (('DAYS SINCE WE', .070, .38, WHT, 1), ('LEFT A SPANNER', .070, .28, WHT, 1), ('OUTSIDE', .070, .18, WHT, 1), ('THE RECORD IS 4', .050, -.40, WHT, 1))]; box(s, o+V((0, .034, -.12)), (.36, .02, .36), PAINT, PAPER, .004); text(s, '2', .30, o+V((0, .0455, -.12)), F_N, UP, PAINT, BLK, 3)

# ================================================================== PARTS THAT MOVE
def hung(s):
    """torso on its chain; origin at the hoist"""
    [cyl(s, (0, 0, -q*.05), (0, 0, -q*.05-.035), .011, None, 5, PAINT, STEEL) for q in range(14)]; tube(s, [(-.22, .02, -.92), (-.16, .02, -.76), (0, .02, -.70), (.16, .02, -.76), (.22, .02, -.92)], .016, MUST, 8); s.mat(M.Translation((0, 0, -2.44)) @ M.Rotation(.35, 4, 'Z')); torso(s, CORAL, '', (((-.44, 0, 1.24), (-.45, -.05, 1.0)), ((.44, 0, 1.24), (.45, -.05, 1.0))), False); s.mat(M())
def buff(s): cyl(s, (-.035, 0, 0), (.035, 0, 0), .115, None, 22, CLOTH, LINER); [disc(s, (e*.0355, 0, 0), F_E if e > 0 else F_W, UP, .04, PAINT, STEEL, 12) for e in (-1, 1)]; [box(s, (0, .112*math.cos(t), .112*math.sin(t)), (.05, .02, .02), CLOTH, MUST) for t in (0, 2.09, 4.19)]
def fan(s): cyl(s, (-.012, 0, 0), (.02, 0, 0), .05, None, 14, PAINT, CORAL); [s.face([(0, .05*math.cos(t), .05*math.sin(t)), (.012, .23*math.cos(t-.25), .23*math.sin(t-.25)), (0, .23*math.cos(t+.25), .23*math.sin(t+.25))][::k], PAINT, SUIT) for t in [q*math.pi*2/5 for q in range(5)] for k in (1, -1)]
SPIN = [('Swing_X_11_04_Torso', hung, (*DON, 3.0)), ('Spin_X_40_Buffer', buff, (2.60, 1.0, 1.10)), ('Spin_X_60_Dryer', fan, (-HX+.535, 2.05, .42)), ('Spin_Y_30_Beacon', pods.beacon, (HA, .3, 3.20)), ('Spin_Z_1_SecondHand', pods.hand, (2.75, WALL_Y+.056, 2.62))]

# ================================================================== SETTINGS
UPARM = (((-.42, -.03, 1.22), (-.40, -.17, .98)), ((.47, -.02, 1.60), (.50, -.10, 1.88)))
def chest_(s, x, y, a, c, t=''):
    s.mat(M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); box(s, (0, 0, .15), (.56, .28, .30), PAINT, c, .02); box(s, (0, 0, .315), (.57, .29, .04), PAINT, GRAPH, .01); tube(s, [(-.12, 0, .33), (-.11, 0, .40), (.11, 0, .40), (.12, 0, .33)], .012, STEEL, 8); t and text(s, t, .075, (0, -.1415, .17), F_S, UP, PAINT, WHT, 1); s.mat(M())
def saucer(s, x, y, a):
    s.mat(M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); R = .62; n = 32; P = [(.10, .30), (.34, .33), (.58, .42), (R, .47), (.58, .52), (.36, .60), (.26, .63)]
    for (r0, z0), (r1, z1) in zip(P, P[1:]): surf(s, lambda u, v: V((lerp(r0, r1, v)*math.cos(2*math.pi*u), lerp(r0, r1, v)*math.sin(2*math.pi*u), lerp(z0, z1, v))), n, 1, PAINT, MUST if r0 == .58 or r1 == .58 and z1 < .45 else SUIT)
    cyl(s, (0, 0, .24), (0, 0, .30), .12, .10, 16, BAY, OFF); lob(s, (0, 0, .62), (.255, .255, .24), GLASS, OFF, 20, 9); lob(s, (0, .04, .66), (.10, .06, .09), CLOTH, CORAL, 10, 6); cyl(s, (0, -.12, .63), (0, -.15, .73), .008, None, 6, PAINT, STEEL); lob(s, (0, -.15, .74), (.022, .022, .022), RED, OFF, 8, 5); [lob(s, (.47*math.cos(t), .47*math.sin(t), .565), (.028, .028, .020), (GREEN, RED, WHITE)[i % 3], OFF, 7, 4) for i, t in enumerate([q*math.pi/6 for q in range(12)])]; [tube(s, [(.28*math.cos(t), .28*math.sin(t), .33), (.44*math.cos(t), .44*math.sin(t), .02)], .016, STEEL, 7) or cyl(s, (.44*math.cos(t), .44*math.sin(t), 0), (.44*math.cos(t), .44*math.sin(t), .02), .05, None, 12, PAINT, GRAPH) for t in (.5, 2.6, 4.7)]; s.mat(M())
def visitor(s, x, y, z, a):
    """small, green, three eyes, very polite"""
    turned(s, x, y, a, z); lob(s, (0, 0, .19), (.15, .13, .19), PAINT, GOO, 16, 9); lob(s, (0, -.055, .16), (.105, .09, .13), PAINT, shade(GOO, 1.5), 12, 7); lob(s, (0, 0, .42), (.165, .135, .125), PAINT, GOO, 16, 9)
    for e in (-1, 0, 1): t = V((e*.105, -.03, .60+(.04 if e == 0 else 0))); cyl(s, (e*.07, 0, .50), t, .020, .016, 8, PAINT, GOO); lob(s, t, (.048, .046, .048), PAINT, WHT, 12, 7); lob(s, t+V((0, -.030, 0)), (.022, .020, .024), PAINT, BLK, 8, 5)
    tube(s, [(-.06, -.128, .40), (-.03, -.138, .385), (.03, -.138, .385), (.06, -.128, .40)], .007, BLK, 5); [limb(s, [(e*.13, 0, .27), (e*.17, -.10, .20), (e*.06, -.20, .20)], .030, GOO, GOO) for e in (-1, 1)]; [(cyl(s, (e*.07, -.08, .06), (e*.08, -.20, .02), .038, .034, 9, PAINT, GOO), cyl(s, (e*.08, -.20, .02), (e*.08, -.21, -.16), .034, .030, 9, PAINT, GOO), lob(s, (e*.08, -.25, -.18), (.045, .075, .028), PAINT, GOO, 9, 5)) for e in (-1, 1)]; cabin.mug(s, 0, -.225, .16, CORAL); box(s, (.075, -.128, .25), (.075, .010, .045), PAINT, PAPER); text(s, 'GUEST', .020, (.075, -.1335, .25), F_S, UP, PAINT, BLK, 1); s.mat(M())
def setting(s, kind):
    k = random.Random('eva'+kind)
    if kind == 'A':
        suit(s, 6.45, 1.15, .010, -1.35, CORAL, 'IRIS', UPARM); suit(s, 8.05, 1.30, .010, .30, SKY_, 'OKORO'); tube(s, [(8.3, 1.45, 1.0), (8.45, 1.0, .35), (8.2, .55, .03), (7.6, .35, .02), (7.35, .75, .02), (7.7, 1.05, .02), (8.0, .75, .02)], .013, CORAL, 7); chest_(s, 7.15, .85, .5, MUST, 'TOOLS'); chest_(s, 5.95, 2.0, -.2, SKY_, 'LUNCH')
        board(s, -.6, 2.60, .53, .3); cat(s, 1.55, 2.62, .53); cabin.mug(s, .2, 2.64, .53, SKY_); cabin.jacket(s, -3.4, Y1-.62, .55, CORAL, k) if False else pillow(s, -3.7, 2.62, .53, .2, MUST); [cone(s, x, y) for x, y in ((4.75, .05), (4.75, -1.62))]; box(s, (-1.8, 2.62, .56), (.30, .22, .07), PAINT, PAPER, .008); [lob(s, (-1.8+q*.10, 2.62, .61), (.045, .06, .025), CLOTH, (.70, .48, .20), 8, 5) for q in (-1, 0, 1)]
    elif kind == 'B':
        # a suit in for repairs on trestles
        x, y = -2.35, .75; box(s, (x, y, .80), (2.3, .82, .04), PAINT, CORK, .01); [cyl(s, (x+e*.85+q*.03, y+f*.34, 0), (x+e*.85, y+f*.10, .79), .020, None, 8, PAINT, CORK) for e in (-1, 1) for f in (-1, 1) for q in (0,)]; m = M(((0, 0, 1, x-1.05), (-1, 0, 0, y), (0, -1, 0, 1.0), (0, 0, 0, 1))); s.mat(m); legs(s, MOSS); s.mat(M())
        for px, py, c in ((x-.42, y-.135, CORAL), (x-.36, y+.13, SKY_), (x-.66, y+.135, MUST)): box(s, (px, py, 1.130), (.12, .11, .012), CLOTH, c, .004); [box(s, (px+e*.055, py+q*.03, 1.138), (.018, .006, .003), PAINT, WHT) for e in (-1, 1) for q in (-1, 0, 1)]
        a = x+.55; box(s, (a, y, .85), (.44, .20, .06), PAINT, CORAL, .015); box(s, (a+.15, y, .98), (.09, .13, .22), PAINT, CORAL, .02); box(s, (a, y, 1.09), (.40, .13, .10), PAINT, CORAL, .025); box(s, (a-.15, y, 1.00), (.07, .10, .10), PAINT, CORAL, .012); cyl(s, (a-.15, y, .885), (a-.15, y, .96), .005, None, 5, PAINT, STEEL); cyl(s, (a+.20, y, 1.05), (a+.24, y, 1.05), .065, None, 18, PAINT, GRAPH); can(s, a+.06, y, 1.14, 1.20, .022, SKY_, 10, True); text(s, 'STITCHER', .040, (a, y-.0675, 1.09), F_S, UP, PAINT, WHT, 1)
        [torus(s, (x+.90, y+.18, .845+.048*i), EAST, NORTH, .055, .024, c, 14, 6) for i, c in enumerate((STEEL, MUST, STEEL))]; [can(s, x+.80+i*.09, y-.22, .82, .88, .028, c, 10, True) for i, c in enumerate((CORAL, SKY_, MOSS))]; cabin.mug(s, x+.95, y-.05, .82, PLUM)
        label(s, (x, y-.418, .74), F_S, 1.2, 'NOT A BUFFET', PAPER, CORAL, .06)
        # washing line in front of the windows: liners, gloves, one enormous sock
        A, B_ = V((-4.45, 1.95, 2.55)), V((4.6, 1.95, 2.55)); L = lambda t: A.lerp(B_, t)-UP*.22*math.sin(math.pi*t); tube(s, [L(i/20) for i in range(21)], .006, WHT, 5); [cyl(s, q, (q.x, q.y, CEIL if abs(q.y) > 2.1 else 3.32), .006, None, 5, PAINT, STEEL) for q in (A, B_)]
        for t, c in ((.10, LINER), (.26, CORAL), (.72, LINER), (.90, SKY_)): q = L(t); extrude(s, [q+V(p) for p in ((-.13, 0, .01), (.13, 0, .01), (.36, 0, -.40), (.28, 0, -.46), (.15, 0, -.20), (.14, 0, -.62), (.17, 0, -1.25), (.05, 0, -1.25), (0, 0, -.72), (-.05, 0, -1.25), (-.17, 0, -1.25), (-.14, 0, -.62), (-.15, 0, -.20), (-.28, 0, -.46), (-.36, 0, -.40))], (0, .03, 0), CLOTH, c); [box(s, q+V((0, -.004, -.10-.09*j)), (.02, .008, .02), PAINT, BLK) for j in range(4)]; [box(s, q+V((e*.1, .015, .015)), (.012, .045, .06), PAINT, CORK) for e in (-1, 1)]
        for t in (.40, .45, .55, .60): q = L(t); s.mat(M.Translation(q-UP*.02) @ M.Rotation(math.pi, 4, 'X')); cyl(s, (0, 0, 0), (0, 0, .15), .062, .050, 12, CLOTH, SUIT, False); disc(s, (0, 0, .001), WEST, NORTH, .06, PAINT, BLK, 12); glove_up(s, 0, 0, .20); s.mat(M())
        # goldfish in the missing helmet
        X, Y, Z = -.8, 2.62, .53; torus(s, (X, Y, Z+.02), EAST, NORTH, .13, .022, STEEL, 18, 5); lob(s, (X, Y, Z+.19), (.18, .18, .18), GLASS, OFF, 20, 10); disc(s, (X, Y, Z+.27), EAST, NORTH, .150, PAINT, (.10, .34, .42), 22); lob(s, (X+.02, Y-.05, Z+.17), (.055, .024, .034), PAINT, SAFE_, 10, 6); s.face([(X+.07, Y-.05, Z+.17), (X+.115, Y-.05, Z+.205), (X+.115, Y-.05, Z+.135)], PAINT, SAFE_); s.face([(X+.07, Y-.05, Z+.17), (X+.115, Y-.05, Z+.135), (X+.115, Y-.05, Z+.205)], PAINT, SAFE_); label(s, (X, Y-.20, Z+.06), F_S, .26, 'KEVIN', PAPER, BLK, .042)
        cat(s, -1.5, 2.60, .53); cabin.boots(s, 1.2, .45, CORAL, .4); pods.bucket(s, 6.3, 1.1, SKY_); cyl(s, (6.35, 1.15, .05), (6.1, 2.70, 1.5), .014, None, 8, PAINT, CORK); book(s, 1.1, 2.62, .53, .3, PLUM)
    else:
        saucer(s, 7.15, .15, .3); [cone(s, x, y) for x, y in ((6.35, .75), (8.0, .85))]; tag = V((7.15-.60, .15-.42, .62)); box(s, (6.72, -.38, .56), (.16, .012, .11), PAINT, PAPER); text(s, 'NO PARKING', .022, (6.72, -.3865, .56), F_S, UP, PAINT, CORAL, 1)
        P = [V((7.2, 1.75, 0)), V((6.4, -.45, 0)), V((5.2, -.85, 0)), V((3.6, .05, 0)), V((1.2, .55, 0)), V((-.25, 1.95, 0))]; L = [(a.lerp(b, i/n), (b-a).normalized()) for a, b in zip(P, P[1:]) for n in [max(1, round((b-a).length/.30))] for i in range(n)]
        for i, (p, d) in enumerate(L):
            sd = d.cross(UP); c = p+sd*(.09 if i % 2 else -.09)+UP*(.0165 if p.x > 5.42 else .0070); g = shade(GOO, .95-.35*i/len(L)); s.face([c+d*.055*math.cos(t)-sd*.036*math.sin(t) for t in [q*math.pi/5 for q in range(10)]], PAINT, g); [s.face([c+d*(.075+.012*(q == 0))+sd*q*.034+(d*math.cos(t)-sd*math.sin(t))*.016 for t in [w*math.pi/3 for w in range(6)]], PAINT, g) for q in (-1, 0, 1)]
        visitor(s, -.4, 2.58, .53, .12); cloth_p(s, lambda u, v: V((-.4+.29*math.cos(math.pi*(1.10*u-.05)), 2.60+.19*math.sin(math.pi*(1.10*u-.05)), .545+.27*v+.012*math.sin(16*u))), 16, 5, CORAL); cat(s, .55, 2.60, .53); stores.suitcase(s, -1.15, 2.62, .53, .15, MUST, .34, .24, .14)
        # its suit has been given a hook of its own
        x = -1.72; box(s, (x, WALL_Y+.34, .06), (.72, .60, .12), PAINT, GRAPH, .015); suit(s, x, WALL_Y+.34, .12, math.pi, GOO, 'MARVIN', None, .52, False); lob(s, (x, WALL_Y+.34, 1.06), (.19, .18, .17), GLASS, OFF, 20, 10); torus(s, (x, WALL_Y+.34, .945), EAST, NORTH, .09, .016, STEEL, 16, 5); [(cyl(s, (x+e*.08, WALL_Y+.34, 1.20), (x+e*.11, WALL_Y+.34, 1.36), .007, None, 6, PAINT, STEEL), lob(s, (x+e*.11, WALL_Y+.34, 1.38), (.026, .026, .026), (GREEN, RED)[e > 0], OFF, 8, 5)) for e in (-1, 1)]
        x, y = .75, 1.25; [cyl(s, (x+e*.30, y, 0), (x+e*.26, y+.06, 1.55), .015, None, 8, PAINT, CORK) for e in (-1, 1)]; cyl(s, (x, y+.45, 0), (x, y+.08, 1.45), .015, None, 8, PAINT, CORK); box(s, (x, y, 1.10), (.80, .025, .66), PAINT, PAPER); [text(s, t, z_, (x, y-.014, 1.10+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('WELCOME', .12, .20, CORAL), ('PLEASE WIPE', .075, .03, BLK), ('YOUR FEET', .075, -.07, BLK), ('ALL OF THEM', .075, -.21, SKY_))]
SAFE_ = (.95, .36, .04)
LAMPS = [((-7.3, -1.0, 2.75), 1.0, 8, 'n'), ((-3.0, -.4, 2.75), .95, 8, 'w'), ((1.2, -.4, 2.75), .95, 8, 'w'), ((4.0, 1.4, 2.6), .45, 5, 'w'), ((7.4, .2, 2.8), .95, 6, 'n'), ((-5.7, 1.9, 2.4), .4, 5, 'w')]
VIEWS = {'door': ((-.1, -2.4, 1.7), (-5.2, .2, 1.1), 13, 0), 'right': ((-1.2, -.6, 1.7), (5.2, -.4, 1.2), 14, 0), 'lock': ((5.7, -1.9, 1.7), (7.6, 1.9, 1.1), 13, 0), 'pack': ((6.0, 2.2, 1.7), (8.6, -1.6, 1.1), 13, 0), 'left': ((-6.6, 2.0, 1.7), (-7.9, -2.0, 1.2), 13, 0), 'helms': ((-6.7, -1.2, 1.7), (-9.4, .9, 1.1), 13, 0), 'tools': ((-6.4, -.8, 1.7), (-6.9, 2.9, 1.3), 13, 0), 'desk': ((1.6, .3, 1.7), (2.9, -2.9, 1.3), 13, 0), 'mend': ((-1.4, -1.9, 1.7), (-1.9, 1.5, 1.1), 13, 1), 'guest': ((-1.5, .4, 1.45), (-.5, 2.7, .85), 17, 2), 'park': ((5.75, -2.0, 1.7), (7.4, .9, .8), 13, 2), 'hang': ((-.9, -.4, 1.5), (-2.3, -2.9, 1.0), 15, 2)}
