"""Workshop: welding bay, machine tools and an engine on its stand at one end; tool wall, lift table and a big printer at the other; benches under the windows.
Room space as in mess.py, x from -11.85 to 11.85. Three settings (A hover bike, B robot league, C the boat) share one room; each puts its own project on the lift table."""
import mess, cabin
from mess import *
from medbay import limb, castor, bottle
from reactor import gauge, wheel, pipe
from lounge import cloth, extrude, pillow
from gym import tube, ring, chair, bucket
from mach import rev, bolts, flange, hazard, label, chest, spanner, board, radio, helmet, defenders, cloth_p
HX = 11.85; WINX = [1.6*i for i in range(-3, 4)]; WALL_Y = -HY+.06; Y1 = HY-.08
PALE = (.60, .59, .54); NAVY = (.055, .09, .15); TOOLG = (.20, .36, .37); TIMBER = (.46, .29, .14); PLY = (.62, .45, .25); HOTC = (.70, .20, .03); REDT = (.55, .07, .04); BAREM = (.50, .52, .54); STEEL_ = (.34, .36, .39); COPPER = (.60, .28, .13); BRASS = (.50, .34, .10); MUST = (.70, .46, .07); GRAPH = (.10, .11, .13); CARD = (.46, .32, .17); BLUET = (.08, .24, .46); GREENT = (.14, .34, .18)
COLOUR = {'c': [.90, .95, 1], 'w': [1, .84, .60], 'a': [1, .55, .22], 'b': [.55, .78, 1]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
CY = .60; ENG = 1.05; LIFT = (3.5, .60, .55); LATHE = (-6.9, WALL_Y+.52, 1.12); DRILL = (-3.0, WALL_Y+.62); MILL = (-4.55, WALL_Y+.55); PRN = (10.95, .30, .80); ARM = (-11.35, .35, .86); GRIND = (4.75, WALL_Y+.36, 1.14)
def plane(s, o, r, u):
    """draw flat on a surface: x along r, y along u, z out of it"""
    r, u = V(r), V(u); n = r.cross(u); s.mat(M(((r.x, u.x, n.x, o[0]), (r.y, u.y, n.y, o[1]), (r.z, u.z, n.z, o[2]), (0, 0, 0, 1))))
def rect(s, x0, y0, x1, y1, z, c, mat=PAINT): s.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, c)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, PALE, HOTC, (FLOOR, (1., .98, .93)), SKIN); windows(s, col, HX, WINX, PALE, STEEL_, SKIN)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-9.7, -6.4, -3.2, 0, 3.2, 6.4, 9.7], ((.50, .49, .45), NAVY, GUN), (PAINT, (.16, .17, .19)), ((-1.88, .10, BLUET), (-1.62, .05, COPPER), (1.36, .05, HOTC), (1.72, .16, BAREM)), SKIN)
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)): box(s, ((a+b)/2, WALL_Y+.006, .55), (b-a, .012, 1.1), PAINT, NAVY); box(s, ((a+b)/2, WALL_Y+.008, 1.13), (b-a, .016, .05), PAINT, WHT)
    box(s, (0, Y1-.006, .55), (2*HX-.1, .012, 1.1), PAINT, NAVY); box(s, (0, Y1-.008, 1.13), (2*HX-.1, .016, .05), PAINT, WHT); [box(s, (k*(HX-.056), 0, .55), (.012, 2*HY-.2, 1.1), PAINT, NAVY) or box(s, (k*(HX-.058), 0, 1.13), (.016, 2*HY-.2, .05), PAINT, WHT) for k in (-1, 1)]
    paint(s); weld(s, col); lathe(s, col); mill(s, col); drill(s, col); saw(s, col); engine(s, col); toolwall(s, col); drawers(s, col); stock(s, col); printer(s, col); lift(s, col); benches(s, col); electronics(s, col); wash(s, col); projects(s, col); lockers_(s, col); beam(s)
def paint(s):
    """painted floor: a clear walkway between two working strips"""
    for x0, x1, y0, y1 in ((-8.4, -1.35, WALL_Y, -1.62), (1.35, 9.95, WALL_Y, -1.62), (-8.4, 9.95, 2.0, Y1)): quad(s, x0, y0, x1, y1, .003, PAINT, (.12, .22, .24)); y = y1 if y1 < 0 else y0; quad(s, x0, y-.03, x1, y+.03, .005, PAINT, WHT)
    for x0, x1, y0, y1 in ((1.45, 5.55, -.35, 1.55), (-6.95, -2.25, -.25, 1.45)): hazard(s, x0, y0, x1, y0+.10); hazard(s, x0, y1-.10, x1, y1); hazard(s, x0, y0+.10, x0+.10, y1-.10); hazard(s, x1-.10, y0+.10, x1, y1-.10)
    k = random.Random(5); [disc(s, (k.uniform(-7, 6), k.uniform(-1.5, 1.9), .0062+i*.0002), EAST, NORTH, k.uniform(.03, .13), PAINT, k.choice(((.30, .30, .30), (.22, .20, .17), HOTC, (.34, .35, .36), BLUET)), 9) for i in range(26)]
    for i in range(46): x, y = LATHE[0]+k.uniform(-1.1, .7), LATHE[1]+k.uniform(.45, .85); t = k.uniform(0, 6); tube(s, [(x+.018*math.cos(t+q)+q*.007, y+.018*math.sin(t+q)+q*.003, .012+.008*(q % 2)) for q in range(5)], .0025, BAREM, 3)
def beam(s):
    y = CY; [box(s, (0, y, z), (2*HX-1.8, w_, .025), PAINT, MUST) for z, w_ in ((3.05, .16), (3.27, .16))]; box(s, (0, y, 3.16), (2*HX-1.8, .03, .20), PAINT, shade(MUST, .8)); text(s, 'HALF A TONNE   NOT A SWING', .10, (.6, y-.0165, 3.16), F_S, UP, PAINT, BLK, 1)
    for x in (-2.95, 1.2): [cyl(s, (x+a, y+b*.03, 3.02), (x+a, y+b*.07, 3.02), .045, None, 12, PAINT, GUN) for a in (-.14, .14) for b in (-1, 1)]; box(s, (x, y, 2.88), (.40, .24, .20), PAINT, HOTC, .03); cyl(s, (x+.20, y, 2.88), (x+.34, y, 2.88), .09, None, 14, PAINT, GUN); tube(s, [(x+.12, y-.13, 2.86), (x+.14, y-.16, 1.75)], .007, BLK, 5); box(s, (x+.14, y-.16, 1.66), (.065, .05, .18), PAINT, YEL, .012); [cyl(s, (x+.14, y-.185, 1.70-i*.055), (x+.14, y-.193, 1.70-i*.055), .014, None, 8, (GREEN, RED)[i], OFF) for i in range(2)]
    x = 1.2; z = 2.78; [box(s, (x, y, z-(i+.5)*.05), (.030, .009, .056) if i % 2 else (.009, .030, .056), PAINT, STEEL) for i in range(8)]; box(s, (x, y, 2.34), (.09, .07, .10), PAINT, YEL, .012); tube(s, [(x, y, 2.30)]+[(x+.05*math.cos(t), y, 2.21+.05*math.sin(t)) for t in [1.57-i*.5 for i in range(9)]], .012, STEEL)

# ---- welding bay
def weld(s, col):
    x, y, z = ARM; tx = -10.45; cbox(col, (tx-.42, y-.80, 0), (tx+.42, y+.80, .86)); box(s, (tx, y, .82), (.84, 1.60, .07), PAINT, STEEL_, .008); [box(s, (tx+a*.36, y+b*.72, .39), (.07, .07, .78), PAINT, GRAPH) for a in (-1, 1) for b in (-1, 1)]; box(s, (tx, y, .22), (.76, 1.5, .03), PAINT, GRAPH); [cyl(s, (tx-.28+a*.14, y-.66+b*.165, .8555), (tx-.28+a*.14, y-.66+b*.165, .8565), .014, None, 6, PAINT, BLK) for a in range(5) for b in range(9)]
    k = random.Random(8); [box(s, (tx+k.uniform(-.25, .25), y+k.uniform(-.6, .6), .27), (.10, k.uniform(.2, .5), .06), PAINT, k.choice((STEEL_, BAREM, COPPER))) for _ in range(6)]
    # work in the clamps: a frame of square tube with glowing joints
    for a, b in (((-.22, -.42), (.24, -.42)), ((.24, -.42), (.24, .38)), ((.24, .38), (-.22, .38)), ((-.22, .38), (-.22, -.42)), ((-.22, -.02), (.24, -.02))): p, q = V((tx+a[0], y+a[1], .90)), V((tx+b[0], y+b[1], .90)); box(s, (p+q)/2, (abs(p.x-q.x)+.05, abs(p.y-q.y)+.05, .05), PAINT, BAREM, .006)
    box(s, (tx-.22, y-.02, .928), (.035, .05, .008), EMBER); box(s, (tx+.24, y-.02, .927), (.02, .05, .006), EMBER); [box(s, (tx+a, y+b, .955), (.05, .10, .06), PAINT, HOTC, .008) or cyl(s, (tx+a, y+b, .98), (tx+a, y+b, 1.06), .009, None, 6, PAINT, STEEL) for a, b in ((.24, -.30), (.24, .26), (-.22, .30))]
    # pedestal for the arm, control box and cable
    solid(s, col, (x-.42, y-.26, 0), (x+.20, y+.26, .60), PAINT, HOTC, .03); cyl(s, (x, y, .60), (x, y, .80), .19, .16, 20, PAINT, GRAPH); box(s, (x+.203, y, .34), (.006, .34, .16), PAINT, GRAPH); text(s, 'SPARKY', .085, (x+.2075, y, .34), F_E, UP, PAINT, YEL, 1)
    # hood and duct
    P = lambda r, h: [(tx+r*.62, y-r, h), (tx+r*.62, y+r, h), (tx-r*.62, y+r, h), (tx-r*.62, y-r, h)]; A, B, C = P(.80, 2.10), P(.80, 2.18), P(.26, 2.50)
    for lo, hi in ((A, B), (B, C)): [s.face([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], PAINT, BAREM) or s.face([hi[i], hi[(i+1) % 4], lo[(i+1) % 4], lo[i]], PAINT, GRAPH) for i in range(4)]
    cyl(s, (tx, y, 2.48), (tx, y, 3.30), .17, None, 18, PAINT, BAREM, False); [cyl(s, (tx, y, h), (tx, y, h+.05), .19, None, 18, PAINT, STEEL_) for h in (2.50, 2.90)]; box(s, (tx, y-.80, 2.14), (.5, .02, .05), STRIP)
    # gas bottles chained to the corridor wall
    for i, (c, t) in enumerate(((GREENT, 'ARGON'), (GRAPH, 'OXYGEN'), (REDT, 'GAS'), (GREENT, 'ARGON'))):
        X, Y = -11.42+i*.32, WALL_Y+.20; cyl(s, (X, Y, .02), (X, Y, 1.28), .125, None, 18, PAINT, c); blob(s, (X, Y, 1.28), (.125, .125, .12), PAINT, c, 1, 18); cyl(s, (X, Y, 1.38), (X, Y, 1.52), .03, None, 8, PAINT, BRASS); [cyl(s, (X-.045, Y, 1.47), (X+.045, Y, 1.47), .018, None, 8, PAINT, STEEL)]; text(s, t, .052, (X, Y+.1262, .92), F_N, UP, PAINT, WHT, 1)
        i < 2 and [gauge(s, (X+e, Y+.05, 1.60), F_N, UP, .042, .4+.2*i) for e in (-.05, .05)]
    box(s, (-10.94, WALL_Y+.335, 1.02), (1.36, .012, .05), PAINT, YEL); cbox(col, (-11.62, WALL_Y, 0), (-10.25, WALL_Y+.36, 1.5)); s.mat(M())
    # welding set on wheels by the window wall, masks on hooks
    X, Y = -10.9, 2.45; solid(s, col, (X-.34, Y-.26, .12), (X+.34, Y+.26, .88), PAINT, BLUET, .03); [castor(s, X+a*.26, Y+b*.18) for a in (-1, 1) for b in (-1, 1)]; [box(s, (X, Y-.264, .24+i*.05), (.50, .008, .022), PAINT, GRAPH) for i in range(5)]; display(s, 'weld', (X-.10, Y-.26, .70), F_S, UP, .24, .20, 0, .012); handle_(s, (X+.20, Y-.262, .75)); handle_(s, (X+.20, Y-.262, .62)); tube(s, [(X+.2, Y-.26, .50), (X+.24, Y-.33, .46), (X+.28, Y-.38, .30), (X+.33, Y-.41, .10), (X+.42, Y-.42, .025), (X+.62, Y-.36, .02)], .016, BLK, 7); [ring(s, (X+.72, Y-.10, .018+.03*i), EAST, NORTH, .24-.012*i, .016, BLK, 22) for i in range(3)]; tube(s, [(X+.72, Y-.33, .09), (X+.86, Y-.42, .03), (X+1.0, Y-.44, .03)], .016, BLK, 7); cyl(s, (X+1.0, Y-.44, .03), (X+1.16, Y-.44, .035), .022, None, 8, PAINT, HOTC); tube(s, [(X-.28, Y, .88), (X-.28, Y, 1.04), (X+.28, Y, 1.04), (X+.28, Y, .88)], .014, GRAPH, 6)
    for i, c in enumerate((GRAPH, REDT, BLUET)): X = -11.35+i*.42; mask(s, (X, Y1-.02, 1.78), c)
    label(s, (-10.93, Y1-.002, 2.18), F_S, 1.30, 'EYES CLOSED OR MASK ON', YEL, BLK, .075); [cyl(s, (-11.35+i*.42, Y1, 1.98), (-11.35+i*.42, Y1-.10, 1.99), .010, None, 6, PAINT, STEEL) for i in range(3)]
    # curtain of orange strips each side of the way in
    cyl(s, (-8.55, WALL_Y, 2.42), (-8.55, Y1, 2.42), .022, None, 8, PAINT, STEEL)
    for a, b, n in ((WALL_Y+.05, -.85, 15), (1.75, Y1-.05, 9)):
        for i in range(n): yy = lerp(a, b, (i+.5)/n); w = (b-a)/n*.62; d = .02*(-1)**i; c = shade(HOTC, 1.1-.2*(i % 2)); cloth(s, lambda u, v: V((-8.55+d+.012*math.sin(v*5+i), yy+(u-.5)*2*w, lerp(.10, 2.40, v))), 1, 4, c)
        cbox(col, (-8.60, a, 0), (-8.50, b, 2.4))
    box(s, (-8.55, .45, 2.62), (.05, 1.7, .26), PAINT, GRAPH); [text(s, 'WELDING', .17, (-8.55+k*.0265, .45, 2.62), F_E if k > 0 else F_W, UP, PAINT, HOTC, 1) for k in (-1, 1)]; [cyl(s, (-8.55, y_, 2.74), (-8.55, y_, 3.0), .010, None, 5, PAINT, STEEL) for y_ in (-.2, 1.1)]
def handle_(s, o): o = V(o); cyl(s, o, o-NORTH*.02, .035, None, 12, PAINT, GRAPH); box(s, o-NORTH*.028, (.010, .016, .05), PAINT, WHT)
def mask(s, o, c):
    """welding mask hanging on a wall that faces -y"""
    o = V(o); surf(s, lambda u, v: o+V((-(.125-.02*v)*math.cos(math.pi*(1-u))*-1, -.03-.13*math.sin(math.pi*u), lerp(-.16, .15, v))), 10, 5, PAINT, c); box(s, o+V((0, -.155, .03)), (.13, .03, .07), PAINT, BLK, .006); box(s, o+V((0, -.171, .03)), (.10, .004, .045), PAINT, GREENT); blob(s, o+V((0, -.05, .15)), (.105, .09, .05), PAINT, c, 1, 12)

# ---- machine tools on the corridor wall
def lathe(s, col):
    x, y, z = LATHE; c = TOOLG; cbox(col, (x-1.25, WALL_Y, 0), (x+1.25, y+.42, 1.3)); [box(s, (x+q, y, .36), (w, .62, .72), PAINT, shade(c, .85), .02) for q, w in ((-.85, .70), (.92, .50))]; box(s, (x, y+.02, .74), (2.45, .80, .05), PAINT, GRAPH, .01); [box(s, (x+.15, y+q, .87), (2.0, .10, .20), PAINT, BAREM) for q in (-.14, .14)]; box(s, (x+.15, y, .84), (2.0, .20, .12), PAINT, shade(c, .8))
    box(s, (x-.86, y, 1.12), (.62, .52, .72), PAINT, c, .04); [cyl(s, (x-1.02+q*.20, y+.26, 1.32), (x-1.02+q*.20, y+.29, 1.32), .055, None, 14, PAINT, GRAPH) or box(s, (x-1.02+q*.20+.02, y+.305, 1.34), (.018, .03, .09), PAINT, WHT) for q in range(3)]; box(s, (x-.86, y+.262, 1.13), (.46, .006, .12), PAINT, BRASS); text(s, 'OLD FAITHFUL', .055, (x-.86, y+.2655, 1.13), F_N, UP, PAINT, BLK, 1); [cyl(s, (x-1.0+q*.14, y+.26, .96), (x-1.0+q*.14, y+.275, .96), .024, None, 10, (GREEN, RED, PAINT)[q], OFF if q < 2 else YEL) for q in range(3)]
    # carriage, toolpost and tailstock
    box(s, (x+.16, y+.02, 1.0), (.36, .52, .08), PAINT, c, .01); box(s, (x+.16, y+.31, .88), (.34, .06, .26), PAINT, shade(c, 1.15), .01); box(s, (x+.14, y+.13, 1.07), (.13, .13, .08), PAINT, STEEL); box(s, (x+.06, y+.09, 1.115), (.18, .025, .025), PAINT, BAREM); wheel(s, (x+.08, y+.34, .90), NORTH, .085, STEEL); cyl(s, (x+.24, y+.34, .84), (x+.24, y+.46, .90), .008, None, 6, PAINT, STEEL); blob(s, (x+.24, y+.46, .90), (.02, .02, .02), PAINT, REDT, 1, 8)
    box(s, (x+.98, y, 1.05), (.30, .24, .26), PAINT, c, .03); cyl(s, (x+.62, y, z), (x+1.18, y, z), .042, None, 14, PAINT, BAREM); cyl(s, (x+.52, y, z), (x+.62, y, z), .004, .036, 12, PAINT, STEEL); s.mat(M()); wheel(s, (x+1.10, y, z), EAST, .10, STEEL)
    box(s, (x+.05, y-.38, 1.32), (2.3, .02, 1.1), PAINT, shade(c, .7)); alight(s, (x-.45, y-.30, 1.86), (x-.05, y+.05, 1.62)); label(s, W(x, 2.05, .001), F_N, 1.15, 'NO TIES  NO SLEEVES  NO DAVE', YEL, BLK, .058)
def alight(s, p, q): p, q = V(p), V(q); limb(s, [p, p.lerp(q, .5)+UP*.22, q], .013, GRAPH, HOTC); d = V((.02, .06, -.10)); bell(s, q+UP*.02, q+d, .025, .075, 12, PAINT, HOTC, WHT); cyl(s, q+d*.62, q+d*.72, .045, None, 10, BAY, OFF)
def mill(s, col):
    """boxed-in milling machine; the cutter turns behind glass"""
    x, y = MILL; f = WALL_Y+1.02; c = (.58, .59, .57); cbox(col, (x-.82, WALL_Y, 0), (x+.82, f, 2.1)); box(s, (x, (WALL_Y+f)/2, .42), (1.64, f-WALL_Y, .84), PAINT, c, .02); box(s, (x, (WALL_Y+f)/2, 1.98), (1.64, f-WALL_Y, .24), PAINT, NAVY, .02); text(s, 'MILLIE', .13, (x+.35, f+.001, 1.98), F_N, UP, PAINT, WHT, 1)
    box(s, (x, WALL_Y+.03, 1.35), (1.60, .05, 1.06), PAINT, GRAPH); [box(s, (x+k*.79, (WALL_Y+f)/2, 1.35), (.06, f-WALL_Y, 1.06), PAINT, c) for k in (-1, 1)]; box(s, (x-.55, f-.02, 1.35), (.46, .04, 1.06), PAINT, c); s.face([(x+.76, f-.03, .84), (x-.32, f-.03, .84), (x-.32, f-.03, 1.86), (x+.76, f-.03, 1.86)], GLASS); [box(s, (q, f-.02, 1.35), (.05, .04, 1.06), PAINT, HOTC) for q in (x+.74, x+.20, x-.30)]; box(s, (x+.27, f+.02, 1.3), (.025, .04, .30), PAINT, GRAPH, .008); box(s, (x+.2, f-.10, 1.845), (.8, .03, .02), STRIP)
    display(s, 'cut', (x-.57, f+.001, 1.60), F_N, UP, .36, .22, 5, .012); keys(s, (x-.57, f+.002, 1.28), F_N, UP, .30, .18, 6, 4, .3); cyl(s, (x-.57, f, 1.10), (x-.57, f+.02, 1.10), .05, None, 14, PAINT, YEL); cyl(s, (x-.57, f+.02, 1.10), (x-.57, f+.05, 1.10), .035, None, 14, RED, OFF)
    box(s, (x+.22, y, .92), (.92, .42, .10), PAINT, BAREM, .01); [box(s, (x+.22, y-.14+q*.14, .972), (.90, .02, .006), PAINT, GRAPH) for q in range(3)]; box(s, (x+.22, y, 1.02), (.30, .24, .10), PAINT, COPPER, .01); cyl(s, (x+.22, y, 1.07), (x+.22, y, 1.10), .09, None, 16, PAINT, shade(COPPER, 1.2)); [box(s, (x+.22+k*.21, y, 1.0), (.10, .18, .06), PAINT, STEEL_, .008) for k in (-1, 1)]
    box(s, (x+.22, y-.12, 1.70), (.26, .34, .36), PAINT, shade(TOOLG, .9), .02); cyl(s, (x+.22, y, 1.36), (x+.22, y, 1.56), .075, None, 16, PAINT, STEEL); tube(s, [(x+.36, y-.02, 1.56), (x+.40, y, 1.34), (x+.29, y, 1.20)], .012, HOTC, 6); [cyl(s, (x-.72+q*.09, f, .62), (x-.72+q*.09, f+.012, .62), .02, None, 8, (GREEN, WHITE, RED)[q], OFF) for q in range(3)]; [box(s, (x+.2, f+.004, .20+q*.06), (.9, .008, .025), PAINT, GRAPH) for q in range(4)]
def drill(s, col):
    x, y = DRILL; c = TOOLG; cbox(col, (x-.30, WALL_Y, 0), (x+.30, y+.25, 1.9)); box(s, (x, y-.10, .04), (.52, .72, .08), PAINT, GRAPH, .01); cyl(s, (x, y-.30, .08), (x, y-.30, 1.95), .055, None, 16, PAINT, BAREM); box(s, (x, y-.10, 1.72), (.28, .66, .34), PAINT, c, .04); box(s, (x, y-.08, 1.94), (.30, .70, .12), PAINT, REDT, .03); cyl(s, (x, y, 1.40), (x, y, 1.56), .05, None, 14, PAINT, BAREM); box(s, (x, y-.02, .98), (.46, .44, .05), PAINT, BAREM, .008); cyl(s, (x, y-.30, .90), (x, y-.30, 1.02), .09, None, 14, PAINT, c); box(s, (x, y-.16, .95), (.10, .28, .06), PAINT, c); box(s, (x+.02, y, 1.02), (.30, .10, .035), PAINT, TIMBER)
    for i in range(3): a = i*2.094+.5; p = V((x+.15, y-.02, 1.66)); q = p+V((.04, .20*math.cos(a), .20*math.sin(a))); cyl(s, p, q, .008, None, 6, PAINT, STEEL); blob(s, q, (.022, .022, .022), PAINT, BLK, 1, 8)
    text(s, 'BORIS', .075, (x, y+.2315, 1.74), F_N, UP, PAINT, WHT, 1); [cyl(s, (x-.06+q*.12, y+.23, 1.62), (x-.06+q*.12, y+.245, 1.62), .018, None, 10, (GREEN, RED)[q], OFF) for q in range(2)]
def saw(s, col):
    """band saw"""
    x, y = -1.98, WALL_Y+.42; c = MUST; cbox(col, (x-.42, WALL_Y, 0), (x+.42, y+.36, 1.95)); box(s, (x, y, .36), (.70, .44, .72), PAINT, c, .04); box(s, (x+.24, y-.04, 1.20), (.20, .30, .98), PAINT, c, .03); box(s, (x, y, 1.72), (.72, .38, .42), PAINT, c, .08); box(s, (x-.06, y+.02, .96), (.62, .66, .04), PAINT, BAREM, .006); box(s, (x-.06, y, .85), (.20, .20, .20), PAINT, GRAPH); box(s, (x-.17, y+.02, 1.25), (.004, .022, .58), PAINT, STEEL); box(s, (x-.17, y-.02, 1.44), (.05, .05, .16), PAINT, GRAPH); box(s, (x-.30, y+.05, .995), (.03, .60, .035), PAINT, HOTC); box(s, (x-.08, y+.14, .992), (.18, .30, .025), PAINT, PLY); [cyl(s, (x, y+.19+.22*(z < 1), z), (x, y+.195+.22*(z < 1), z), .05, None, 14, PAINT, GRAPH) for z in (1.72,)]; text(s, 'FINGERS?', .065, (x, y+.2215, .50), F_N, UP, PAINT, BLK, 1); [cyl(s, (x-.05+.1*q, y+.22, .38), (x-.05+.1*q, y+.24, .38), .02, None, 10, (GREEN, RED)[q], OFF) for q in range(2)]

# ---- fighter engine on its stand
def engine(s, col):
    y, z = CY, ENG; cbox(col, (-6.55, y-.62, 0), (-3.55, y+.62, 1.55)); cbox(col, (-3.45, y-.5, .5), (-2.42, y+.5, 1.6))
    rev(s, [(-6.45, 0), (-6.40, .10), (-6.22, .17), (-6.12, .17), (-6.12, 0)], y, z, HOTC, 24); rev(s, [(-6.36, .36), (-6.44, .41), (-6.36, .46), (-5.95, .48), (-5.30, .46), (-5.30, .36)], y, z, BAREM, 36); rev(s, [(-5.96, 0), (-5.96, .36), (-6.36, .36)][::-1], y, z, GRAPH, 36)
    for i in range(18): t = 2*math.pi*i/18; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); f = [V((-6.16, y, z))+d*.15-e*.02, V((-6.08, y, z))+d*.15+e*.03, V((-6.04, y, z))+d*.36+e*.05, V((-6.18, y, z))+d*.36-e*.03]; s.face(f, PAINT, STEEL); s.face([p+V((.004, 0, 0)) for p in f[::-1]], PAINT, STEEL)
    rev(s, [(-5.30, 0), (-5.30, .37), (-4.72, .37), (-4.62, .30), (-4.34, .30), (-4.24, .42), (-3.86, .42), (-3.74, .28), (-3.62, .28), (-3.62, 0)], y, z, STEEL_, 32); [bolts(s, x, y, z, r, n, .05, .012, BAREM) for x, r, n in ((-5.33, .42, 24), (-3.63, .24, 12))]
    for x in (-5.18, -5.04, -4.90): rev(s, [(x, .36), (x, .42), (x+.07, .42), (x+.07, .36)], y, z, COPPER, 32)
    for x in (-4.20, -3.94): rev(s, [(x, .41), (x, .465), (x+.05, .465), (x+.05, .41)], y, z, HOTC, 32)
    [tube(s, [(-5.55, y+.47*math.cos(t), z+.47*math.sin(t)), (-5.35, y+.53*math.cos(t), z+.53*math.sin(t)), (-4.50, y+.50*math.cos(t+.25), z+.50*math.sin(t+.25)), (-4.05, y+.49*math.cos(t+.3), z+.49*math.sin(t+.3))], .018, (COPPER, BLUET, COPPER, MUST)[i % 4], 7) for i, t in enumerate((.2, .9, 1.7, 2.5, 3.3, 5.9))]
    for t, c in ((1.2, GRAPH), (2.1, BLUET), (.1, MUST), (3.1, GRAPH)): p = V((-4.48, y+.38*math.cos(t), z+.38*math.sin(t))); box(s, p, (.22, .16, .14), PAINT, c, .02); [cyl(s, p+V((-.14+.28*q, 0, 0)), p+V((-.10+.20*q, 0, 0)), .03, None, 8, PAINT, BRASS) for q in range(2)]
    [box(s, (-5.72, y-.478, z+q), (.36, .008, .05), PAINT, WHT) for q in (.10,)]; text(s, 'BACK FRIDAY', .042, (-5.72, y-.483, z+.10), F_S, UP, PAINT, REDT, 1)
    for x in (-5.85, -4.05):                       # cradle on wheels
        for k in (-1, 1): box(s, (x, y+k*.42, .52), (.08, .07, .82), PAINT, MUST, .01); castor(s, x, y+k*.42)
        box(s, (x, y, .30), (.07, .84, .07), PAINT, MUST); extrude(s, [(x-.04, y+(.50 if x < -5 else .47)*math.cos(t), z+(.50 if x < -5 else .47)*math.sin(t)) for t in [math.pi+i*math.pi/10 for i in range(11)]]+[(x-.04, y+.42, .42), (x-.04, y-.42, .42)], (.08, 0, 0), PAINT, shade(MUST, .85))
    [box(s, (-4.95, y+k*.42, .20), (1.9, .06, .07), PAINT, MUST) for k in (-1, 1)]; box(s, (-4.95, y, .165), (1.7, .78, .02), PAINT, GRAPH); [bottle(s, -5.4+i*.16, y+.1*(i % 2), .176, .22, .05, (BLUET, REDT, MUST)[i], BLK) for i in range(3)]; box(s, (-4.6, y-.1, .24), (.40, .30, .13), PAINT, CARD); chest(s, -7.75, .95, -1.571, 2)

# ---- tool wall and its bench
def toolwall(s, col):
    a, b = 1.45, 5.30; m = (a+b)/2; f = WALL_Y+.72; solid(s, col, (a, WALL_Y, .84), (b, f, .92), PAINT, TIMBER, .008); box(s, (m, f+.004, .88), (b-a, .012, .05), PAINT, STEEL); n = 6; w = (b-a)/n
    for i in range(n):
        x = a+(i+.5)*w; i not in (2,) and solid(s, col, (x-w/2+.01, WALL_Y, .06), (x+w/2-.01, f-.04, .84), PAINT, REDT)
        for q in range(4) if i != 2 else (): box(s, (x, f-.030, .16+q*.19), (w-.05, .02, .175), PAINT, shade(REDT, 1.25), .004); box(s, (x, f-.012, .21+q*.19), (w-.22, .018, .018), PAINT, STEEL)
    x = a+2.5*w; box(s, (x, WALL_Y+.35, .25), (w-.02, .60, .03), PAINT, GRAPH); [cyl(s, (x-.18+q*.18, WALL_Y+.45, .27), (x-.18+q*.18, WALL_Y+.45, .52), .075, None, 14, PAINT, (BLUET, WHT, GREENT)[q]) for q in range(3)]
    # shadow board
    plane(s, W(m, 1.80), WEST, UP); obox(s, V((0, 0, 0)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 1.86, .60, .025, PAINT, (.74, .66, .48)); [obox(s, V((k*1.87, 0, 0)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), .02, .62, .035, PAINT, TIMBER) for k in (-1, 1)]; [obox(s, V((0, k*.61, 0)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 1.89, .02, .035, PAINT, TIMBER) for k in (-1, 1)]
    Z = .026; SH = (.20, .20, .19)
    def slab(x, y, w_, h_, c, d=.018, t=0., mat=PAINT, sh=True):
        r, u = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0)); o = V((x, y, Z+.002)); sh and s.face([o-r*(w_/2+.012)-u*(h_/2+.012), o+r*(w_/2+.012)-u*(h_/2+.012), o+r*(w_/2+.012)+u*(h_/2+.012), o-r*(w_/2+.012)+u*(h_/2+.012)], PAINT, SH); c and obox(s, o+V((0, 0, .008)), r, u, V((0, 0, 1)), w_/2, h_/2, d, mat, c, .002)
    for i in range(11): h = .15+.026*i; x = -1.72+i*.082; slab(x, .54-h/2-.03, .016+.001*i, h, BAREM); [cyl(s, (x, .51-e*h, Z+.008), (x, .51-e*h, Z+.026), .016+.0016*i, None, 8, PAINT, BAREM) for e in (0, 1)]; cyl(s, (x, .51, Z+.0265), (x, .51, Z+.0275), .009+.001*i, None, 6, PAINT, SH)
    for i, c in enumerate((REDT, REDT, BLUET, BLUET, MUST, MUST, GREENT, GREENT)): x = -.70+i*.075; L = .12+.02*(i % 4); slab(x, .42, .032, .11, c, .030); slab(x, .365-L/2, .010, L, BAREM, .010)
    for i, (h, c) in enumerate(((.32, TIMBER), (.36, TIMBER), (.30, REDT), (.40, TIMBER))): x = .05+i*.20; slab(x, .47-h/2, .028, h, c, .024); slab(x, .49, .13+.01*i, .05+.008*i, (STEEL_, BAREM, GRAPH, STEEL_)[i], .045)
    for i in range(3):                              # saws
        x, y = 1.16, .43-i*.17; L = .55-.06*i; P = [V((x-L/2, y+.035, Z+.010)), V((x-L/2, y-.055, Z+.010)), V((x+L/2, y-.01, Z+.010)), V((x+L/2, y+.035, Z+.010))]; extrude(s, P, (0, 0, .006), PAINT, BAREM); [slab(x-L/2-.05, y-.01, .10, .11, (TIMBER, REDT, TIMBER)[i], .028), slab(x-L/2-.055, y-.01, .045, .05, SH, .029, 0, PAINT, False)]
    for i, c in enumerate((REDT, BLUET, MUST, REDT, BLACK_)): x = -1.66+i*.17; [slab(x+k*.022, -.19, .016, .15, c, .02, k*.16) for k in (-1, 1)]; [slab(x+k*.010, -.085, .016, .07, BAREM, .02, -k*.12) for k in (-1, 1)]
    for i in range(9): x = -.72+i*.09; slab(x, -.12-.012*i, .012, .16+.024*i, BAREM, .010); cyl(s, (x, -.04, Z+.01), (x, -.04, Z+.035), .010+.0015*i, None, 8, PAINT, STEEL)
    for i in range(4): x = .26+i*.21; ring(s, (x, -.13, Z+.02), V((1, 0, 0)), V((0, 1, 0)), .085-.01*i, .011, (HOTC, BLUET, GRAPH, MUST)[i], 16)
    slab(1.30, -.16, .50, .045, MUST, .03); slab(1.30, -.16, .06, .025, SH, .031, 0, PAINT, False); cyl(s, (1.30, -.16, Z+.04), (1.30, -.16, Z+.041), .016, None, 8, GREEN, OFF)
    for x, y, w_, h_ in ((-1.15, -.46, .42, .05), (-1.34, -.44, .05, .14)): slab(x, y, w_, h_, None)
    slab(-.90, -.43, .22, .12, (.80, .66, .10), .002, .06, PAINT, False); text(s, 'WHO HAS IT?', .032, (-.90, -.43, Z+.0135), V((math.cos(.06), math.sin(.06), 0)), V((-math.sin(.06), math.cos(.06), 0)), PAINT, BLK, 1)
    for i in range(8): x = -.45+i*.27; c = (REDT, BLUET, MUST, GREENT)[i % 4]; obox(s, V((x, -.52, Z)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), .12, .055, .11, PAINT, c, .006); obox(s, V((x, -.485, Z+.1101)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), .10, .012, .002, PAINT, WHT)
    s.mat(M()); box(s, (m, WALL_Y+.12, 2.50), (2.6, .10, .05), PAINT, GRAPH); box(s, (m, WALL_Y+.12, 2.470), (2.5, .07, .012), BAY)
    # on the bench: grinder, vice, small lathe work, plans
    x, y, z = GRIND; box(s, (x, y, .95), (.22, .20, .06), PAINT, GRAPH); cyl(s, (x-.13, y, z), (x+.13, y, z), .085, None, 18, PAINT, TOOLG); box(s, (x, y, 1.0), (.12, .14, .12), PAINT, TOOLG); [box(s, (x+k*.20, y+.115, z-.02), (.06, .05, .012), PAINT, STEEL) or box(s, (x+k*.20, y-.10, z+.02), (.07, .02, .24), PAINT, TOOLG) or s.face([(x+k*.20+.05, y+.15, z+.08), (x+k*.20-.05, y+.15, z+.08), (x+k*.20-.05, y+.07, z+.19), (x+k*.20+.05, y+.07, z+.19)], GLASS) for k in (-1, 1)]
    vice(s, 1.95, f-.13, .92, 1); [box(s, (3.05+i*.02, WALL_Y+.36, .925+i*.004), (.60, .42, .004), PAINT, (WHT, (.60, .72, .80))[i % 2]) for i in range(3)]; plane(s, V((3.09, WALL_Y+.36, .937)), WEST, SOUTH); ring(s, (-.08, 0, 0), EAST, NORTH, .11, .002, BLUET, 24); ring(s, (-.08, 0, 0), EAST, NORTH, .05, .002, BLUET, 16); [rect(s, *q, .001, BLUET) for q in ((.10, .06, .26, .064), (.10, 0, .26, .004), (.10, -.06, .22, -.056), (-.22, -.001, .06, .001))]; s.mat(M())
    mug(s, 3.75, f-.18, .92, HOTC); [rev(s, [(4.05+i*.14, 0), (4.05+i*.14, .05+.01*i), (4.13+i*.14, .05+.01*i), (4.13+i*.14, .02), (4.17+i*.14, .02), (4.17+i*.14, 0)], WALL_Y+.45, .99, (BRASS, BAREM, COPPER)[i], 16) for i in range(3)]
BLACK_ = (.04, .04, .045)
def vice(s, x, y, z, k):
    """bench vice; k = 1 opens towards +y, -1 towards -y"""
    c = BLUET; box(s, (x, y-k*.02, z+.03), (.17, .18, .06), PAINT, c, .01); box(s, (x, y-k*.06, z+.11), (.17, .07, .14), PAINT, c, .01); box(s, (x, y+k*.09, z+.11), (.17, .06, .14), PAINT, c, .01); [box(s, (x, y+k*q, z+.165), (.15, .014, .035), PAINT, STEEL) for q in (-.018, .053)]; cyl(s, (x, y-k*.02, z+.08), (x, y+k*.22, z+.08), .014, None, 8, PAINT, STEEL); cyl(s, (x-.10, y+k*.21, z+.08), (x+.10, y+k*.21, z+.08), .008, None, 6, PAINT, STEEL)
def drawers(s, col):
    a, b = 5.55, 7.35; f = WALL_Y+.34; solid(s, col, (a, WALL_Y, 0), (b, f, 2.12), PAINT, GRAPH, .01); nx, nz = 9, 14; w, h = (b-a-.06)/nx, 2.02/nz; k = random.Random(12); C = (REDT, BLUET, MUST, GREENT, HOTC, TOOLG)
    for i in range(nx):
        for j in range(nz): x, z = a+.03+(i+.5)*w, .05+(j+.5)*h; d = .10 if k.random() < .04 else 0; box(s, (x, f+.006+d/2, z), (w-.012, .014+d, h-.012), PAINT, shade(C[(j//3+(i//3)*2) % 6], 1.1)); box(s, (x, f+.016+d, z+.028), (w*.5, .006, .024), PAINT, WHT); box(s, (x, f+.022+d, z-.025), (.05, .018, .012), PAINT, STEEL)
    box(s, ((a+b)/2, WALL_Y+.17, 2.24), (1.0, .26, .22), PAINT, CARD); text(s, 'SPARE SCREWS', .075, ((a+b)/2, WALL_Y+.3015, 2.26), F_N, UP, PAINT, BLK, 1); text(s, 'ALL WRONG', .05, ((a+b)/2, WALL_Y+.3015, 2.18), F_N, UP, PAINT, REDT, 1)
def stock(s, col):
    """bar and tube on arms"""
    a, b = 7.65, 9.95; k = random.Random(21); cbox(col, (a, WALL_Y, 0), (b, WALL_Y+.58, 2.2)); [box(s, (x, WALL_Y+.04, 1.10), (.08, .08, 2.2), PAINT, HOTC) for x in (a+.35, (a+b)/2, b-.35)]
    for j, z in enumerate((.20, .58, .96, 1.34, 1.72, 2.06)):
        [box(s, (x, WALL_Y+.30, z), (.05, .54, .05), PAINT, HOTC) for x in (a+.35, (a+b)/2, b-.35)]; [box(s, (x, WALL_Y+.56, z+.05), (.05, .03, .10), PAINT, HOTC) for x in (a+.35, (a+b)/2, b-.35)]; y = WALL_Y+.11
        while y < WALL_Y+.50: r = k.uniform(.014, .040); c = ((STEEL_, BAREM), (COPPER, BAREM), (BRASS, STEEL_), (BAREM, GRAPH), (PLY, TIMBER), (WHT, BLUET))[j][k.random() < .4]; L = k.uniform(0, .25); cyl(s, (a+.05+L, y+r, z+.025+r), (b-.05-k.uniform(0, .25), y+r, z+.025+r), r, None, 8, PAINT, c); y += 2*r+.006
    clock(s, 8.8, 2.56, 'KNOCK OFF', 16, 40)
# ---- printer
def printer(s, col):
    x, y, z = PRN; cbox(col, (x-.82, y-.95, 0), (HX-.05, y+.95, 2.3)); box(s, (x, y, .36), (1.56, 1.84, .72), PAINT, GRAPH, .03); box(s, (x, y, .74), (1.60, 1.88, .05), PAINT, HOTC, .01); box(s, (x, y, 2.24), (1.60, 1.88, .20), PAINT, GRAPH, .03); [box(s, (x+a*.75, y+b*.89, 1.45), (.08, .08, 1.40), PAINT, GRAPH, .01) for a in (-1, 1) for b in (-1, 1)]
    for b in (-1, 1): q = [(x-.71, y+b*.89, .77), (x+.71, y+b*.89, .77), (x+.71, y+b*.89, 2.14), (x-.71, y+b*.89, 2.14)]; s.face(q, GLASS); s.face(q[::-1], GLASS)
    text(s, 'PRINTASAURUS', .15, (x-.801, y, 2.24), F_W, UP, PAINT, HOTC, 1); display(s, 'print', (x-.78, y+.58, .42), F_W, UP, .40, .36, 6, .015); keys(s, (x-.782, y+.16, .42), F_W, UP, .26, .20, 5, 4, .3); [cyl(s, (x-.78, y-.20-i*.11, .50), (x-.80, y-.20-i*.11, .50), .028, None, 12, (GREEN, WHITE, RED)[i], OFF) for i in range(3)]; [box(s, (x-.784, y-.40, .20+i*.045), (.008, .56, .020), PAINT, STEEL_) for i in range(4)]
    [box(s, (x, y+b*.80, 2.13), (1.3, .03, .02), STRIP) for b in (-1, 1)]; hd = V((x+.13, y, 1.375)); T = [V((x+.68*math.cos(t), y+.72*math.sin(t), 1.98)) for t in (.0, 2.094, 4.189)]; [cyl(s, hd+UP*.12, p, .012, None, 6, PAINT, BAREM) or box(s, p, (.08, .08, .12), PAINT, HOTC, .01) or cyl(s, p-UP*1.20, p+UP*.16, .012, None, 8, PAINT, STEEL) for p in T]
    cyl(s, hd+UP*.06, hd+UP*.16, .07, None, 16, PAINT, GRAPH); cyl(s, hd, hd+UP*.06, .008, .035, 12, PAINT, BRASS); cyl(s, hd-UP*.004, hd, .008, None, 8, EMBER, OFF); tube(s, [hd+UP*.16, hd+V((.05, .10, .45)), (x+.2, y+.3, 2.14)], .012, WHT, 6)
    for i, c in enumerate((HOTC, WHT, BLUET, GREENT, MUST)): yy = y-.72+i*.36; rev(s, [(x-.09, 0), (x-.09, .17), (x-.07, .17), (x-.07, .13), (x+.07, .13), (x+.07, .17), (x+.09, .17), (x+.09, 0)], yy, 2.52, GRAPH, 20); rev(s, [(x-.07, .13), (x-.07, .155), (x+.07, .155), (x+.07, .13)], yy, 2.52, c, 20)
# ---- lift table
def lift(s, col):
    x, y, z = LIFT; cbox(col, (x-1.85, y-.72, 0), (x+1.85, y+.72, 1.15)); box(s, (x, y, .07), (3.3, 1.10, .10), PAINT, GRAPH, .02); box(s, (x, y, z-.05), (3.7, 1.44, .10), PAINT, MUST, .015); box(s, (x, y, z+.003), (3.6, 1.34, .006), CLOTH, (.13, .14, .15))
    for k in (-1, 1):
        for a, b in (((-1.35, .12), (1.35, .44)), ((-1.35, .44), (1.35, .12))): p, q = V((x+a[0], y+k*.46, a[1])), V((x+b[0], y+k*.46, b[1])); d = (q-p).normalized(); obox(s, (p+q)/2-NORTH*.02, d, NORTH.cross(d), NORTH, (q-p).length/2, .035, .04, PAINT, STEEL_)
    cyl(s, (x-1.40, y-.50, .12), (x-1.40, y+.50, .12), .03, None, 10, PAINT, BAREM); text(s, 'UP IS THE GREEN ONE', .06, (x, y-.7215, z-.05), F_S, UP, PAINT, BLK, 1); tube(s, [(x-1.75, y-.74, z-.05), (x-1.95, y-.80, .30), (x-2.02, y-.85, .20)], .012, BLK, 6)

# ---- under the windows
def lamp_(s, x, y, z): limb(s, [(x, y, z), (x+.05, y-.08, z+.40), (x+.33, y-.22, z+.58)], .015, MUST, GUN); bell(s, (x+.33, y-.22, z+.60), (x+.39, y-.27, z+.48), .03, .10, 14, PAINT, MUST, WHT); cyl(s, (x+.365, y-.25, z+.53), (x+.37, y-.254, z+.52), .06, None, 12, BAY, OFF)
def benches(s, col):
    a, b = -5.4, -1.0; y0 = 2.26; k = random.Random(4); solid(s, col, (a, y0, .84), (b, Y1, .92), PAINT, TIMBER, .008); [box(s, (x, yy, .42), (.09, .09, .84), PAINT, shade(TIMBER, .8)) for x in (a+.1, (a+b)/2, b-.1) for yy in (y0+.08, Y1-.08)]; box(s, ((a+b)/2, (y0+Y1)/2, .24), (b-a-.1, .56, .04), PAINT, shade(TIMBER, .85)); cbox(col, (a, y0+.05, 0), (b, Y1, .84))
    for i, (x, w, h, c) in enumerate(((-5.0, .5, .30, CARD), (-4.4, .45, .22, REDT), (-3.7, .55, .34, BLUET), (-2.7, .5, .26, CARD), (-2.05, .42, .30, MUST), (-1.45, .4, .2, GRAPH))): box(s, (x, 2.60, .26+h/2), (w, .42, h), PAINT, c, .01); i in (0, 3) and text(s, ('CABLES', '', '', 'MORE CABLES')[i], .055, (x, 2.3885, .26+h/2), F_S, UP, PAINT, BLK, 1)
    vice(s, -4.9, y0+.13, .92, -1); vice(s, -1.55, y0+.13, .92, -1); lamp_(s, -4.45, 2.80, .92); lamp_(s, -2.45, 2.80, .92); radio(s, -3.25, 2.74, .92, 0); [stool(s, x, 1.93, REDT, .62) for x in (-4.1, -2.3)]
    # gearbox in pieces on newspaper
    turned(s, -3.95, 2.52, .1, .92); rect(s, -.38, -.22, .38, .20, .001, (.70, .69, .63)); [rect(s, -.34+q*.18, -.18, -.20+q*.18, .16-.05*(q % 2), .002, (.42, .42, .40)) for q in range(4)]; box(s, (-.18, .02, .09), (.24, .22, .17), PAINT, TOOLG, .02); cyl(s, (-.06, .02, .10), (-.03, .02, .10), .07, None, 16, PAINT, GRAPH); s.mat(M()); [gear(s, -3.95+q, 2.50+w, .925+.0*q, r, c) for q, w, r, c in ((.08, -.08, .06, BRASS), (.22, .02, .085, BAREM), (.10, .10, .04, BAREM), (.31, -.12, .045, BRASS))]
    [spanner(s, -2.95+q*.03, 2.42+q*.05, .92, .2*q, .16+.03*q) for q in range(4)]; [bottle(s, -2.0+i*.11, 2.78, .92, k.uniform(.14, .24), .035, c, BLK) for i, c in enumerate((MUST, REDT, BLUET, MUST))]; mug(s, -2.65, 2.50, .92, BLUET); [cyl(s, (-1.30+.0*i, 2.70, .92+i*.035), (-1.30, 2.70, .95+i*.035), .06, None, 14, PAINT, (HOTC, BLK, WHT, MUST)[i]) for i in range(4)]
    k2 = random.Random(2); plant(s, 0, 2.62, .34, .55, k2); cyl(s, (0, 2.62, 0), (0, 2.62, .36), .15, .19, 16, PAINT, HOTC); cbox(col, (-.2, 2.42, 0), (.2, 2.82, .8)); text(s, 'KEITH', .06, (0, 2.446, .2), F_S, UP, PAINT, WHT, 1)
def gear(s, x, y, z, r, c, h=.03):
    cyl(s, (x, y, z), (x, y, z+h), r*.86, None, 18, PAINT, c); n = 14; [obox(s, V((x, y, z))+D2(2*math.pi*i/n)*r*.92, D2(2*math.pi*i/n), D2(2*math.pi*i/n+math.pi/2), UP, r*.12, r*.10, h, PAINT, c) for i in range(n)]; cyl(s, (x, y, z+h), (x, y, z+h+.012), r*.32, None, 12, PAINT, c); cyl(s, (x, y, z+h+.0121), (x, y, z+h+.0128), r*.16, None, 8, PAINT, BLK)
def electronics(s, col):
    a, b = 1.0, 5.4; y0 = 2.24; k = random.Random(9); solid(s, col, (a, y0, .84), (b, Y1, .92), PAINT, (.55, .57, .55), .008); box(s, ((a+b)/2, y0+.3, .923), (b-a-.2, .5, .006), CLOTH, BLUET); [solid(s, col, (x, y0+.05, 0), (x+.55, Y1, .84), PAINT, STEEL_, .01) for x in (a+.03, b-.58)]; [box(s, (x+.275, y0+.042, .13+q*.20), (.50, .02, .18), PAINT, shade(STEEL_, 1.35), .004) or box(s, (x+.275, y0+.024, .18+q*.20), (.20, .02, .018), PAINT, HOTC) for x in (a+.03, b-.58) for q in range(4)]; box(s, ((a+b)/2, Y1-.05, .45), (b-a-1.2, .04, .7), PAINT, NAVY)
    # instruments between the windows, all below the sill
    for i, (x, w, h, sc) in enumerate(((1.45, .42, .26, 'scope'), (2.02, .40, .24, 'draw'), (4.60, .42, .26, 'scope'))): c = (TOOLG, (.58, .56, .48), GRAPH)[i]; box(s, (x, 2.74, .92+.02+h/2), (w+.06, .28, h+.03), PAINT, c, .015); display(s, sc, (x-.06, 2.60, .94+h/2), F_S, UP, w*.62, h*.78, 0, .008); [cyl(s, (x+w*.40, 2.60, .99+q*.07), (x+w*.40, 2.58, .99+q*.07), .020, None, 10, PAINT, WHT) for q in range(3)]
    for x in (3.0, 3.55): box(s, (x, 2.52, .935), (.30, .22, .014), PAINT, GREENT); [box(s, (x+k.uniform(-.12, .12), 2.52+k.uniform(-.08, .08), .952), (k.uniform(.02, .06), k.uniform(.02, .05), .02), PAINT, k.choice((BLK, GRAPH, BRASS, MUST))) for _ in range(14)]; [cyl(s, (x+q*.05-.1, 2.60, .942), (x+q*.05-.1, 2.60, .965), .008, None, 6, (GREEN, RED, WHITE)[q % 3], OFF) for q in range(4)]
    tube(s, [(1.66, 2.60, .98), (1.9, 2.45, .95), (2.5, 2.40, .94), (2.90, 2.52, .96)], .005, REDT, 5); tube(s, [(1.60, 2.60, .96), (1.8, 2.38, .94), (2.5, 2.33, .94), (2.95, 2.45, .96)], .005, BLK, 5); lamp_(s, 2.45, 2.80, .92); lamp_(s, 3.95, 2.80, .92)
    # magnifier, soldering iron and its smoke fan, reels of wire
    cyl(s, (3.95, 2.42, .926), (3.95, 2.42, .95), .06, None, 14, PAINT, GRAPH); bell(s, (3.95, 2.42, .95), (4.0, 2.36, 1.04), .015, .03, 10, PAINT, STEEL); cyl(s, (3.93, 2.44, .97), (4.05, 2.30, 1.14), .010, .014, 8, PAINT, HOTC); [cyl(s, (5.05+(i % 2)*.13, 2.78-(i//2)*.14, .92), (5.05+(i % 2)*.13, 2.78-(i//2)*.14, 1.0), .05, None, 12, PAINT, c) for i, c in enumerate((REDT, BLUET, GREENT, MUST, BLK, WHT))]; [stool(s, x, 1.90, BLUET, .62) for x in (2.2, 3.9)]
def wash(s, col):
    """sink, eye bath and aprons, window side left of the benches"""
    x = -6.5; solid(s, col, (x-.45, 2.38, .0), (x+.45, Y1, .84), PAINT, STEEL_, .02); box(s, (x, 2.64, .87), (.96, .58, .06), PAINT, BAREM, .02); box(s, (x, 2.60, .9015), (.62, .36, .003), PAINT, GRAPH); tube(s, [(x, 2.84, .90), (x, 2.84, 1.16), (x, 2.68, 1.20), (x, 2.64, 1.12)], .014, BAREM); bottle(s, x+.36, 2.80, .90, .24, .04, HOTC, BLK); box(s, (x-.34, 2.78, .93), (.12, .08, .05), PAINT, GREENT, .015); box(s, (x, Y1-.012, 1.80), (.52, .02, .74), PAINT, BAREM); box(s, (x, Y1-.024, 1.80), (.48, .006, .70), PAINT, (.55, .62, .66)); text(s, 'YOU ARE', .05, (x, Y1-.0285, 1.98), F_S, UP, PAINT, NAVY, 1); text(s, 'RESPONSIBLE', .05, (x, Y1-.0285, 1.90), F_S, UP, PAINT, NAVY, 1); text(s, 'FOR SAFETY', .05, (x, Y1-.0285, 1.82), F_S, UP, PAINT, NAVY, 1)
    box(s, (-7.65, Y1-.02, 1.92), (1.10, .04, .10), PAINT, TIMBER)
    for i, c in enumerate((TIMBER, NAVY, REDT)): X = -8.0+i*.36; cyl(s, (X, Y1-.04, 1.92), (X, Y1-.12, 1.94), .010, None, 6, PAINT, STEEL); cloth(s, lambda u, v: V((X+(u-.5)*lerp(.34, .12, max(0, (v-.72)/.28)), Y1-.07-.05*math.sin(math.pi*u)-.015*math.sin(u*9+i), lerp(.98, 1.90, v))), 8, 6, c); box(s, (X, Y1-.135, 1.30), (.18, .02, .16), CLOTH, shade(c, 1.3), .006)
    box(s, (-7.65, Y1-.30, .22), (1.10, .40, .05), PAINT, TIMBER); [box(s, (-7.65+k*.48, Y1-.30, .10), (.05, .36, .20), PAINT, GRAPH) for k in (-1, 1)]; [boots(s, -7.95+i*.55, 2.60, (BLK, TIMBER)[i], 0) for i in range(2)]; cbox(col, (-8.2, 2.42, 0), (-7.1, Y1, .26))
def projects(s, col):
    """the shelf where projects go to be finished later"""
    a, b = 5.75, 8.55; y0 = 2.40; k = random.Random(33); cbox(col, (a, y0, 0), (b, Y1, 2.2)); [box(s, (x, y, 1.10), (.05, .05, 2.2), PAINT, STEEL_) for x in (a+.02, (a+b)/2, b-.02) for y in (y0+.03, Y1-.03)]; Z = (.10, .62, 1.14, 1.66, 2.18); [box(s, ((a+b)/2, (y0+Y1)/2, z), (b-a, Y1-y0, .035), PAINT, PLY) for z in Z]
    y = 2.62; label(s, (7.15, y0-.002, 2.18), F_S, 1.7, 'WILL FINISH LATER', YEL, BLK, .034)
    Zs = [z+.0175 for z in Z]; tags = [(6.4, 0, '12 YEARS'), (7.85, 0, 'DAVE'), (6.4, 1, 'DAVE'), (7.85, 1, 'STILL DAVE'), (6.4, 2, 'DO NOT PRESS'), (7.85, 2, 'LAMP?'), (6.4, 3, 'MOSTLY SAFE'), (7.85, 3, 'IT WAS LIKE THIS')]; [box(s, (x, y0-.002, Z[j]), (.42, .008, .032), PAINT, WHT) or text(s, t, .026, (x, y0-.0065, Z[j]), F_S, UP, PAINT, BLK, 1) for x, j, t in tags if j]
    cyl(s, (6.15, y, Zs[0]+.18), (6.75, y, Zs[0]+.18), .17, None, 18, PAINT, TOOLG); [rev(s, [(x, .16), (x, .19), (x+.03, .19), (x+.03, .16)], y, Zs[0]+.18, STEEL_, 18) for x in (6.2, 6.45, 6.68)]; [box(s, (x, y, Zs[0]+.02), (.06, .30, .04), PAINT, GRAPH) for x in (6.25, 6.65)]; [ring(s, (7.55+i*.05, y, Zs[0]+.22), NORTH, UP, .20, .022, BLK, 20) or [cyl(s, (7.55+i*.05, y, Zs[0]+.22), (7.55+i*.05, y+.2*math.cos(t), Zs[0]+.22+.2*math.sin(t)), .004, None, 4, PAINT, BAREM) for t in [q*.785 for q in range(8)]] for i in range(3)]; box(s, (8.15, y, Zs[0]+.14), (.42, .36, .28), PAINT, CARD)
    # shelf 1: a head and arm of a home-made robot; a guitar body
    box(s, (6.12, y, Zs[1]+.16), (.30, .26, .28), PAINT, BAREM, .03); [cyl(s, (6.12+k_*.07, y-.13, Zs[1]+.19), (6.12+k_*.07, y-.15, Zs[1]+.19), .035, None, 14, (STRIP, PAINT)[k_ > 0], OFF if k_ < 0 else BLK) for k_ in (-1, 1)]; box(s, (6.12, y-.135, Zs[1]+.08), (.16, .01, .03), PAINT, GRAPH); cyl(s, (6.12, y, Zs[1]+.30), (6.12, y, Zs[1]+.40), .006, None, 5, PAINT, STEEL); blob(s, (6.12, y, Zs[1]+.40), (.02, .02, .02), PAINT, REDT, 1, 8); limb(s, [(6.55, y, Zs[1]+.05), (6.62, y, Zs[1]+.30), (6.92, y-.05, Zs[1]+.34)], .035, BAREM, HOTC); extrude(s, [(7.8+.19*math.cos(t)*(1+.18*math.cos(2*t)), y+.12, Zs[1]+.22+.20*math.sin(t)) for t in [i*2*math.pi/20 for i in range(20)]], (0, -.06, 0), PAINT, REDT); disc(s, (7.8, y+.0595, Zs[1]+.22), EAST, UP, .05, PAINT, BLK, 14); box(s, (8.24, y, Zs[1]+.10), (.30, .30, .20), PAINT, TIMBER)
    # shelf 2: a button, a lamp made of a helmet; shelf 3: jet pack, crates
    box(s, (6.4, y-.05, Zs[2]+.06), (.30, .24, .12), PAINT, YEL, .015); cyl(s, (6.4, y-.05, Zs[2]+.12), (6.4, y-.05, Zs[2]+.16), .075, None, 18, RED, OFF); tube(s, [(6.55, y, Zs[2]+.05), (6.75, y+.05, Zs[2]+.02), (6.95, y, Zs[2]+.02), (7.05, y+.1, Zs[2]+.05)], .010, BLK, 5); cyl(s, (7.62, y, Zs[2]), (7.62, y, Zs[2]+.20), .012, None, 6, PAINT, BRASS); cyl(s, (7.62, y, Zs[2]), (7.62, y, Zs[2]+.02), .08, None, 14, PAINT, BRASS); blob(s, (7.62, y, Zs[2]+.27), (.13, .13, .11), PAINT, WHT, 1, 14); [cyl(s, (7.95+i*.11, y, Zs[2]), (7.95+i*.11, y, Zs[2]+.18+.04*i), .04, None, 12, PAINT, (COPPER, BAREM, GREENT, COPPER, HOTC)[i]) for i in range(5)]
    [cyl(s, (6.25+k_*.12, y, Zs[3]+.06), (6.25+k_*.12, y, Zs[3]+.36), .085, None, 16, PAINT, HOTC) or blob(s, (6.25+k_*.12, y, Zs[3]+.36), (.085, .085, .07), PAINT, HOTC, 1, 14) or cyl(s, (6.25+k_*.12, y, Zs[3]), (6.25+k_*.12, y, Zs[3]+.06), .07, .04, 12, PAINT, GRAPH) for k_ in (-1, 1)]; box(s, (6.25, y-.09, Zs[3]+.22), (.10, .03, .24), CLOTH, GRAPH); [box(s, (x, y, Zs[3]+h/2), (w, .34, h), PAINT, c, .01) for x, w, h, c in ((6.85, .40, .26, CARD), (7.55, .36, .34, TIMBER), (8.1, .48, .24, CARD))]
    [box(s, (x, y, Zs[4]+h/2), (w, .36, h), PAINT, c, .01) for x, w, h, c in ((6.2, .6, .30, CARD), (6.9, .5, .22, BLUET), (8.0, .7, .34, CARD))]
def lockers_(s, col):
    a = 9.0; [solid(s, col, (a+i*.46, 2.42, .0), (a+(i+1)*.46-.01, Y1, 1.95), PAINT, (TOOLG, HOTC, TOOLG, NAVY, TOOLG, MUST)[i], .01) or [box(s, (a+(i+.5)*.46, 2.412, 1.65+q*.05), (.26, .008, .018), PAINT, GRAPH) for q in range(3)] or box(s, (a+(i+.5)*.46+.15, 2.408, 1.05), (.025, .02, .12), PAINT, STEEL) or text(s, ('JO', 'DAVE', 'MIRA', 'OLU', 'KIT', 'SPARE')[i], .055, (a+(i+.5)*.46, 2.4185, 1.45), F_S, UP, PAINT, WHT, 1) for i in range(6)]
    [helmet(s, a+.23+i*.46, 2.66, 1.96, (YEL, WHT, HOTC, YEL)[i], .3*i) for i in range(4)]; box(s, (11.15, 2.66, 2.10), (.5, .36, .28), PAINT, CARD); box(s, (HX-.07, 1.85, 1.75), (.03, .52, .70), PAINT, WHT); text(s, 'DAYS SINCE', .055, (HX-.0865, 1.85, 1.98), F_W, UP, PAINT, BLK, 1); text(s, 'AN ACCIDENT', .055, (HX-.0865, 1.85, 1.90), F_W, UP, PAINT, BLK, 1); text(s, '0', .30, (HX-.0865, 1.85, 1.63), F_W, UP, PAINT, REDT, 2)

# ================================================================== PARTS THAT MOVE
def chuck(s):
    cyl(s, (0, 0, 0), (.13, 0, 0), .15, None, 24, PAINT, BAREM); [obox(s, V((.13, .085*math.cos(t), .085*math.sin(t))), V((0, math.cos(t), math.sin(t))), V((0, -math.sin(t), math.cos(t))), EAST, .055, .022, .05, PAINT, STEEL_) for t in (0, 2.094, 4.189)]; cyl(s, (.12, 0, 0), (.42, 0, 0), .040, None, 16, PAINT, COPPER, False); cyl(s, (.42, 0, 0), (.62, 0, 0), .026, None, 16, PAINT, shade(COPPER, 1.3)); cyl(s, (.62, 0, 0), (.95, 0, 0), .040, None, 16, PAINT, COPPER); box(s, (.52, 0, .026), (.18, .012, .004), PAINT, GRAPH)
def bit(L, r, c=BAREM):
    def f(s): cyl(s, (0, 0, -.05), (0, 0, 0), r*2.4, None, 12, PAINT, STEEL_); cyl(s, (0, 0, -L), (0, 0, -.05), r*.6, r*.6, 8, PAINT, c); [box(s, (r*.7*math.cos(i*.9), r*.7*math.sin(i*.9), -.06-(L-.07)*i/12), (r*.9, r*.9, .010), PAINT, c) for i in range(12)]
    return f
def stones(s): cyl(s, (-.26, 0, 0), (.26, 0, 0), .014, None, 8, PAINT, STEEL); [cyl(s, (k*.20-.022, 0, 0), (k*.20+.022, 0, 0), .10, None, 22, PAINT, c) or cyl(s, (k*.20-.027, 0, 0), (k*.20+.027, 0, 0), .035, None, 12, PAINT, WHT) or box(s, (k*.247, .02, 0), (.012, .025, .025), PAINT, STEEL) for k, c in ((-1, (.36, .40, .40)), (1, (.52, .30, .20)))]
def bed(s):
    """turning plate with a half-printed impeller on it"""
    cyl(s, (0, 0, 0), (0, 0, .04), .56, None, 36, PAINT, BAREM); cyl(s, (0, 0, .04), (0, 0, .045), .53, None, 36, PAINT, GRAPH); [box(s, (.545*math.cos(t), .545*math.sin(t), .043), (.02, .02, .008), PAINT, HOTC) for t in [i*.785 for i in range(8)]]; cyl(s, (0, 0, .045), (0, 0, .085), .40, None, 32, PAINT, WHT); cyl(s, (0, 0, .085), (0, 0, .52), .19, .10, 22, PAINT, WHT)
    for i in range(9):
        t0 = i*2*math.pi/9; f = lambda u, v, t0=t0: V((lerp(.14, .39-.10*v, u)*math.cos(t0+.9*v+.5*u), lerp(.14, .39-.10*v, u)*math.sin(t0+.9*v+.5*u), .085+.43*v)); cloth_p(s, f, 3, 5, (HOTC, WHT)[i % 3 > 0], .012)
def arm(s):
    k = random.Random(1)
    limb(s, [(0, 0, -.06), (.10, 0, .52), (.62, 0, .78), (.80, 0, .38)], .085, HOTC, GRAPH); cyl(s, (.80, 0, .38), (.86, 0, .22), .035, .03, 12, PAINT, GRAPH); cyl(s, (.86, 0, .22), (.885, 0, .13), .012, .006, 10, PAINT, COPPER); blob(s, (.888, 0, .115), (.016, .016, .016), WHITE, OFF, 1, 8); tube(s, [(.04, .09, .10), (.10, .12, .58), (.60, .10, .90), (.80, .06, .52), (.84, .03, .30)], .014, BLK, 6); [cyl(s, V((.888, 0, .10))+V((math.cos(t)*c_, math.sin(t)*c_, s_))*r, V((.888, 0, .10))+V((math.cos(t)*c_, math.sin(t)*c_, s_))*(r+.030), .0024, None, 3, FLAME, OFF) for t, c_, s_, r in [(k.uniform(0, 6.3), k.uniform(.5, 1), k.uniform(-.1, .7), k.uniform(.03, .20)) for _ in range(34)]]
def nozzle_(s):
    """engine bell hanging from the hoist, ready to go on"""
    z = -1.70; [box(s, (0, 0, .10-(i+.5)*.05), (.030, .009, .056) if i % 2 else (.009, .030, .056), PAINT, STEEL) for i in range(20)]; box(s, (0, 0, -.95), (.09, .07, .10), PAINT, YEL, .012); [tube(s, [(0, 0, -1.0), (q, k*.10, z+r)], .010, HOTC, 5) or box(s, (q, k*.10, z+r), (.05, .04, .04), PAINT, STEEL, .008) for q, r in ((-.26, .28), (.17, .40)) for k in (-1, 1)]
    bell(s, (-.38, 0, z), (-.10, 0, z), .22, .32, 28, PAINT, STEEL_, GRAPH); bell(s, (-.10, 0, z), (.42, 0, z), .32, .47, 28, PAINT, COPPER, GRAPH); [rev(s, [(x, r), (x, r+.03), (x+.04, r+.03), (x+.04, r)], 0, z, BAREM, 28) for x, r in ((-.38, .21), (-.12, .31), (.15, .385), (.38, .455))]
SPIN = [('Spin_X_95_Chuck', chuck, (LATHE[0]-.55, LATHE[1], LATHE[2])), ('Spin_Y_90_DrillBit', bit(.24, .012), (DRILL[0], DRILL[1], 1.40)), ('Spin_Y_120_Cutter', bit(.20, .020), (MILL[0]+.22, MILL[1], 1.36)), ('Spin_X_110_Grinder', stones, GRIND), ('Spin_Y_4_PrintBed', bed, PRN), ('Swing_Y_7_38_WeldArm', arm, ARM), ('Swing_X_9_3_EngineBell', nozzle_, (-2.95, CY, 2.75))]
shutter = cabin.shutter; BLINDS = True          # the hull gives these rooms four to six windows out of seven

# ================================================================== SETTINGS
def shavings(s, k, x0, x1, y0, y1, n, c): [tube(s, [(x+.022*math.cos(t+q*.9), y+.022*math.sin(t+q*.9), .010+.006*q) for q in range(4)], .004, shade(c, k.uniform(.8, 1.3)), 3) for x, y, t in [(k.uniform(x0, x1), k.uniform(y0, y1), k.uniform(0, 6)) for _ in range(n)]]
def bike(s):
    """hover bike, nose towards -x"""
    x, y, z = LIFT; z += .34; c = REDT
    [box(s, (x+q, y, LIFT[2]+.10), (.10, .74, .20), PAINT, TIMBER, .01) for q in (-.65, .70)]
    blob(s, (x-.10, y, z+.10), (1.05, .20, .19), PAINT, c, .85, 22); blob(s, (x-.62, y, z+.22), (.42, .15, .15), PAINT, c, .9, 18); box(s, (x+.42, y, z+.31), (.66, .24, .10), CLOTH, TIMBER, .035); blob(s, (x+.80, y, z+.34), (.12, .13, .11), CLOTH, TIMBER, .9, 12)
    for k in (-1, 1): bell(s, (x+.85, y+k*.17, z+.05), (x+1.22, y+k*.17, z+.05), .09, .13, 18, PAINT, BAREM); cyl(s, (x+1.10, y+k*.17, z+.05), (x+1.105, y+k*.17, z+.05), .10, None, 16, STRIP, OFF); cyl(s, (x+.25, y+k*.17, z+.05), (x+.86, y+k*.17, z+.05), .10, None, 16, PAINT, GRAPH); [tube(s, [(x-1.00, y+k*.10, z+.10), (x-1.42, y+k*.22, z-.06)], .022, BAREM), box(s, (x-1.50, y+k*.24, z-.10), (.40, .05, .22), PAINT, c, .015)]; tube(s, [(x-.60, y+k*.06, z+.34), (x-.52, y+k*.20, z+.56), (x-.38, y+k*.36, z+.55)], .014, BAREM); cyl(s, (x-.44, y+k*.31, z+.553), (x-.36, y+k*.40, z+.55), .020, None, 8, CLOTH, BLK); box(s, (x+.10, y+k*.30, z-.10), (.24, .14, .025), PAINT, BAREM, .006)
    cyl(s, (x-1.10, y, z+.14), (x-1.13, y, z+.14), .07, None, 16, WHITE, OFF); surf(s, lambda u, v: V((x-.72-.16*(1-v), y+(u-.5)*-.30, z+.38+.24*v)), 6, 4, GLASS, OFF, True); [box(s, (x-.15, y+k*.201, z+.12), (.50, .006, .05), PAINT, WHT) for k in (-1, 1)]; text(s, '07', .16, (x-.62, y-.158, z+.22), F_S, UP, PAINT, WHT, 1)
    # side cover off, works on show
    box(s, (x+.15, y-.17, z+.13), (.44, .10, .20), PAINT, GRAPH, .01); [cyl(s, (x+.0+i*.10, y-.22, z+.10+.05*(i % 2)), (x+.0+i*.10, y-.24, z+.10+.05*(i % 2)), .03, None, 10, PAINT, (COPPER, BRASS)[i % 2]) for i in range(4)]; [tube(s, [(x-.02+i*.1, y-.23, z+.05), (x+.02+i*.13, y-.30, z-.10), (x+.10+i*.10, y-.28, z-.22)], .006, (MUST, BLUET, REDT)[i], 4) for i in range(3)]; tz = LIFT[2]+.008; box(s, (x+.10, y-.52, tz+.01), (.50, .22, .015), PAINT, c, .005); [spanner(s, x+.65+.05*i, y-.55+.06*i, tz, .4*i, .20) for i in range(3)]; [cyl(s, (x+.42+.03*(i % 4), y-.60+.03*(i//4), tz), (x+.42+.03*(i % 4), y-.60+.03*(i//4), tz+.012), .008, None, 6, PAINT, BAREM) for i in range(9)]
def bot_arena(s):
    x, y, z = LIFT; z += .007; rect(s, x-1.72, y-.62, x+1.72, y+.62, z+.001, (.30, .32, .34)); [rect(s, x-1.72+i*.43, y-.62+j*.31, x-1.72+(i+1)*.43, y-.62+(j+1)*.31, z+.002, (.52, .52, .50)) for i in range(8) for j in range(4) if (i+j) % 2]; ring(s, (x, y, z+.004), EAST, NORTH, .42, .006, HOTC, 28)
    [(box(s, (x, y+k*.66, z+.11), (3.56, .04, .22), PAINT, PLY), box(s, (x+k*1.76, y, z+.11), (.04, 1.36, .22), PAINT, PLY)) for k in (-1, 1)]; text(s, 'ROBOT LEAGUE', .13, (x, y-.6815, z+.11), F_S, UP, PAINT, REDT, 1)
    # Toast: a toaster with a saw. Nan: a kettle with a hammer
    X, Y = x-.42, y-.08; turned(s, X, Y, -.25, z); box(s, (0, 0, .16), (.34, .22, .20), PAINT, BAREM, .04); [box(s, (0, q, .262), (.24, .03, .006), PAINT, BLK) for q in (-.045, .045)]; [box(s, (0, q, .30), (.20, .02, .13), CLOTH, PLY, .01) for q in (-.045, .045)]; [cyl(s, (a*.12, b*.11, .055), (a*.12, b*.15, .055), .055, None, 14, PAINT, BLK) for a in (-1, 1) for b in (-1, 1)]; box(s, (.22, 0, .14), (.14, .03, .03), PAINT, GRAPH); cyl(s, (.30, -.008, .14), (.30, .008, .14), .10, None, 24, PAINT, BAREM); [obox(s, V((.30+.10*math.cos(t), 0, .14+.10*math.sin(t))), V((math.cos(t), 0, math.sin(t))), V((-math.sin(t), 0, math.cos(t))), SOUTH, .012, .010, .006, PAINT, STEEL) for t in [i*.524 for i in range(12)]]; [cyl(s, (.171, q, .20), (.176, q, .20), .022, None, 10, RED, OFF) for q in (-.05, .05)]; text(s, 'TOAST', .07, (-.02, -.1115, .16), F_S, UP, PAINT, REDT, 1); s.mat(M())
    X, Y = x+.42, y+.10; turned(s, X, Y, math.pi-.2, z); box(s, (0, 0, .09), (.30, .24, .07), PAINT, GREENT, .015); [cyl(s, (a*.10, b*.12, .06), (a*.10, b*.16, .06), .06, None, 14, PAINT, BLK) for a in (-1, 1) for b in (-1, 1)]; cyl(s, (0, 0, .125), (0, 0, .30), .115, .085, 20, PAINT, WHT); blob(s, (0, 0, .30), (.085, .085, .03), PAINT, GREENT, 1, 16); blob(s, (0, 0, .345), (.018, .018, .018), PAINT, BLK, 1, 8); tube(s, [(-.10, 0, .16), (-.18, 0, .20), (-.17, 0, .29), (-.08, 0, .28)], .012, BLK); limb(s, [(.02, .10, .14), (.04, .11, .48), (.22, .05, .52)], .016, BAREM, REDT); cyl(s, (.22, -.03, .52), (.22, .12, .52), .035, None, 12, PAINT, GRAPH); [cyl(s, (.10, q, .22), (.115, q, .22), .02, None, 10, GREEN, OFF) for q in (-.04, .04)]; text(s, 'NAN', .07, (0, .1215, .09), F_N, UP, PAINT, WHT, 1); s.mat(M()); k = random.Random(3); [box(s, (x+k.uniform(-.9, .9), y+k.uniform(-.5, .5), z+.008), (k.uniform(.01, .05), k.uniform(.01, .03), .010), PAINT, k.choice((BAREM, GRAPH, HOTC, GREENT))) for _ in range(26)]
HULL_L = 1.62
def boat(s):
    x, y, z = LIFT; z += .16; B = .66
    half = lambda t: B*max(0, 1-abs(2*t-.95)**2.6)**.62 if t < .475 else B*(1-.42*((t-.475)/.525)**2)
    keel = lambda t: z+.02+.30*max(0, .30-t)**1.6*4; sheer = lambda t: z+.50+.22*(2*t-1.1)**2
    def f(u, v, k): t = u; h = half(t); g = v; return V((x-HULL_L+2*HULL_L*t, y+k*h*math.sin(g*math.pi/2)**.75, lerp(keel(t), sheer(t), (1-math.cos(g*math.pi/2))**.85)))
    ns = 7
    for k in (-1, 1):
        for i in range(ns):                         # overlapping planks
            c = shade(PLY, (1, .88, 1.08, .94, 1.04, .9, 1.0)[i]); g = lambda u, v, i=i, k=k: f(u, lerp(i/ns, (i+1)/ns+.012, v), k)+V((0, k*.010*(1-v), 0)); cloth_p(s, g if k < 0 else (lambda u, v, g=g: g(1-u, v)), 16, 1, c, .018)
        P = [f(i/18, 1, k)+UP*.012 for i in range(19)]; tube(s, P, .022, TIMBER, 7)
        for t in (.18, .30, .42, .54, .66, .78, .90): tube(s, [f(t, q/6, k)+V((0, -k*.052, .030)) for q in range(7)], .012, TIMBER, 5)
    tr = [f(1, q/6, -1) for q in range(7)][::-1]+[f(1, q/6, 1) for q in range(1, 7)]; extrude(s, [p-EAST*.012 for p in tr], (.035, 0, 0), PAINT, TIMBER); text(s, 'NO IDEA', .13, (x+HULL_L+.024, y, z+.40), F_E, UP, PAINT, WHT, 1)
    [box(s, (x-HULL_L+2*HULL_L*t, y, z+.34), (.22, 2*half(t+.035)*.84, .025), PAINT, shade(TIMBER, 1.25)) for t in (.34, .60, .86)]; tube(s, [f(0, q/6, 1)-EAST*.012 for q in range(7)], .026, TIMBER, 7); box(s, (x+.1, y, z-.005), (2.9, .05, .05), PAINT, TIMBER)
    for q in (-.85, .85): t = (q+HULL_L)/(2*HULL_L); [extrude(s, [(x+q-.03, y+k*.05, LIFT[2]+.006), (x+q-.03, y+k*.58, LIFT[2]+.006), (x+q-.03, y+k*.58, z+.20), (x+q-.03, y+k*.40, z+.02)], (.06, 0, 0), PAINT, PLY) for k in (-1, 1)]
    for k in (-1, 1): a, b = V((x-1.05, y+k*.16, z+.385)), V((x+1.05, y+k*.22, z+.40)); cyl(s, a, b, .020, None, 8, PAINT, PLY); d = (b-a).normalized(); obox(s, a-d*.45-UP*.008, d, UP.cross(d), UP, .46, .075, .016, PAINT, PLY, .004)
def setting(s, kind):
    k = random.Random('shop'+kind); x, y, z = LIFT
    if kind == 'A':
        bike(s); chest(s, 6.25, .55, 1.571, 1); s.mat(M()); board(s, 2.35, WALL_Y+.45, .922, .3); cloth(s, lambda u, v: V((x+1.45+.36*(u-.5), y+.30+.34*(v-.5), LIFT[2]+.020+.012*math.sin(u*9)*math.cos(v*7))), 6, 6, (.52, .30, .22))
        mug(s, 5.02, .05, .558, WHT); creeper(s, .25, 1.05); bucket(s, 6.35, -.35, .0, GREENT); cat(s, .30, .95, .125)
    elif kind == 'B':
        bot_arena(s)
        for i, (X, Y, a) in enumerate(((2.2, -.85, math.pi), (2.95, -.95, math.pi+.15), (3.75, -.90, math.pi-.1), (4.55, -.88, math.pi), (6.2, .2, -1.57), (6.25, .95, -1.45))): chair(s, X, Y, a, (HOTC, BLUET, MUST, REDT, BLUET, GREENT)[i])
        X = .55; [tube(s, [(X, y+k_*.50, 1.05), (X+.28*q, y+k_*.62, 0)], .018, GRAPH, 6) for k_ in (-1, 1) for q in (-1, 1)]; box(s, (X, y, 1.42), (.06, 1.50, .82), PAINT, GRAPH, .01); display(s, 'bots', (X+.03, y, 1.42), F_E, UP, 1.36, .68, 0, .02); display(s, 'bots', (X-.03, y, 1.42), F_W, UP, 1.36, .68, 0, .02)
        extrude(s, [(1.7, 1.52, 2.98), (1.7, 1.52, 2.62), (5.3, 1.52, 2.62), (5.3, 1.52, 2.98)], (0, -.008, 0), PAINT, REDT); text(s, 'GRAND FINAL   TOAST V NAN', .20, (3.5, 1.5105, 2.80), F_S, UP, PAINT, WHT, 1); [tube(s, [(q, 1.516, 2.98), (q, 1.516, 3.02)], .006, WHT, 4) for q in (1.75, 5.25)]
        [bell(s, (X_, Y_, 0), (X_, Y_, .15), .05, .075, 12, PAINT, (WHT, REDT)[i % 2], WHT) or blob(s, (X_, Y_, .145), (.065, .065, .035), CLOTH, (.82, .72, .45), 1, 8) for i, (X_, Y_) in enumerate(((2.58, -.80), (4.15, -.75), (6.0, .60)))]
        tz = .92; cyl(s, (2.95, WALL_Y+.30, tz), (2.95, WALL_Y+.30, tz+.03), .09, None, 16, PAINT, TIMBER); cyl(s, (2.95, WALL_Y+.30, tz+.03), (2.95, WALL_Y+.30, tz+.12), .015, .05, 12, PAINT, BRASS); bell(s, (2.95, WALL_Y+.30, tz+.12), (2.95, WALL_Y+.30, tz+.30), .03, .10, 16, PAINT, MUST, BRASS); gear(s, 2.95, WALL_Y+.30, tz+.31, .07, MUST, .02); cat(s, 4.55, 2.40, .93); [disc(s, (k.uniform(1.4, 6.6), k.uniform(-1.6, 1.6), .0095+i*.00005), EAST, NORTH, .018, PAINT, k.choice((HOTC, WHT, BLUET, MUST)), 5) for i in range(70)]
    else:
        boat(s); shavings(s, k, 1.3, 6.2, -1.2, 1.9, 120, PLY); [box(s, (6.4, -.25+i*.16, .08+.0*i), (1.6-.1*i, .14, .03), PAINT, shade(PLY, 1-.06*i)) for i in range(5)]; [box(s, (q, .06, .035), (.09, .86, .06), PAINT, TIMBER) for q in (5.9, 6.9)]
        [cyl(s, (X_, Y_, 0), (X_, Y_, .17), .085, None, 16, PAINT, BAREM) or cyl(s, (X_, Y_, .171), (X_, Y_, .173), .075, None, 14, PAINT, c) for X_, Y_, c in ((1.15, .15, BLUET), (1.18, .42, WHT), (1.10, .85, REDT))]; [cyl(s, (1.15, .15, .17), (1.24, .20, .30), .010, None, 6, PAINT, TIMBER)]
        X, Y = 1.05, -1.35; extrude(s, [(X-.42, Y, .06), (X+.42, Y, .06), (X+.36, Y+.22, 1.16), (X-.36, Y+.22, 1.16)], (0, .018, .004), PAINT, GRAPH); [extrude(s, [(X+q-.02, Y+.52, 0), (X+q+.02, Y+.52, 0), (X+q*.9+.02, Y+.24, 1.14), (X+q*.9-.02, Y+.24, 1.14)], (0, .02, 0), PAINT, TIMBER) for q in (-.36, .36)]; u = V((0, .196, .98)).normalized(); n = EAST.cross(u); [text(s, t, h, V((X, Y+.02, .16))+u*q+n*.004, EAST, u, PAINT, c, 1) for t, h, q, c in (('DOOR  1.10 M', .10, .82, WHT), ('BOAT  1.32 M', .10, .62, WHT), ('HMM', .22, .28, MUST))]
        cat(s, x+.13, y+.0, LIFT[2]+.16+.354); tube(s, [(4.9, WALL_Y+.50, .925), (4.4, WALL_Y+.60, .925), (3.9, WALL_Y+.52, .925), (3.6, WALL_Y+.62, .925)], .006, MUST, 4); [box(s, (4.2+i*.5, 2.33, .935), (.06, .2, .03), PAINT, HOTC) for i in range(2)]; lifebuoy(s)
def creeper(s, x, y): box(s, (x, y, .09), (1.05, .44, .03), PAINT, TIMBER, .01); box(s, (x-.36, y, .115), (.26, .34, .04), CLOTH, REDT, .015); [castor(s, x+a*.42, y+b*.17) for a in (-1, 1) for b in (-1, 1)]
def lifebuoy(s): o = V((7.95, WALL_Y+.72, .22)); P = lambda t: o+V((.27*math.cos(t), 0, .27*math.sin(t)-.0+.12)); n = 24; [cyl(s, P(2*math.pi*i/n), P(2*math.pi*(i+1)/n), .055, None, 9, PAINT, (WHT, REDT)[(i//3) % 2], False) for i in range(n)]
LAMPS = [((-10.2, .4, 1.55), .5, 4.5, 'b'), ((-9.6, -.6, 2.6), .45, 5.5, 'c'), ((-6.6, -1.2, 2.7), .85, 6.5, 'c'), ((-4.3, 1.5, 2.6), .7, 6, 'w'), ((-1.6, -1.1, 2.7), .75, 6.5, 'c'), ((1.4, .9, 2.7), .7, 6, 'w'), ((3.5, -1.3, 2.45), .85, 6.5, 'w'), ((4.4, 1.6, 2.5), .6, 5.5, 'w'), ((7.4, -.3, 2.7), .85, 6.5, 'c'), ((10.0, .3, 1.6), .5, 4.5, 'a')]
VIEWS = {'door': ((-.3, -2.5, 1.7), (2.6, 1.6, 1.1), 12, 0), 'left': ((-1.3, -1.0, 1.7), (-6.6, .3, 1.05), 14, 0), 'machines': ((-2.2, .0, 1.65), (-6.2, -2.7, 1.2), 14, 0), 'weld': ((-8.3, -.5, 1.65), (-11.0, .7, 1.1), 13, 0), 'tools': ((3.3, -.55, 1.65), (3.5, -3, 1.5), 14, 0), 'bike': ((1.0, -1.5, 1.65), (3.9, 1.0, .95), 15, 0), 'right': ((6.4, 1.7, 1.7), (10.2, -.9, 1.25), 13, 0), 'bench': ((-1.2, .9, 1.65), (-4.3, 2.8, 1.15), 14, 0), 'league': ((6.2, -1.5, 1.8), (2.4, 1.2, 1.1), 14, 1), 'boat': ((5.9, -1.4, 1.75), (2.9, .8, .85), 14, 2), 'sign': ((-.6, -2.3, 1.6), (2.4, .4, .75), 14, 2), 'shelf': ((5.6, .0, 1.6), (7.4, 2.8, 1.2), 14, 0)}
