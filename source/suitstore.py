"""Suit store, aft: spacesuits for the people of the reactor housing, on a rail that goes round like at the dry cleaner's, and the bench where suits, visors and lenses are mended.
A tank to find leaks in, a rig that bends an arm all day, a corner for bicycles and musical instruments, because they need the same tools.
Room space as in mess.py, x from -11.85 to 11.85. Settings: A fitting day, B leak hunt, C band practice."""
import mess, cabin, stores
from mess import *
from medbay import limb, castor
from lounge import cloth, extrude, book, pillow
from gym import tube
from mach import label, cone, hazard, radio, board, spanner, cloth_p, chest
from stores import lob, can, torus, duck, tag
from office import swivel
from eva import suit, helm, torso, legs, glove_up, GOLD, SUIT, RUB, LINER
HX = 11.85; WINX = [1.6*i for i in range(-3, 4)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
STONE = (.68, .69, .66); INK_ = (.055, .10, .20); PEACH = (.80, .38, .18); LEMON = (.84, .68, .14); FERN = (.16, .38, .22); ROSE = (.66, .16, .24); CYAN_ = (.16, .46, .54); GRAPH = (.12, .13, .15); PLY = (.62, .46, .27); PAPER = (.84, .81, .70); BRASS = (.60, .42, .13); FELT = (.10, .26, .22); WATER = (.16, .42, .46)
COLOUR = {'w': [1, .88, .70], 'n': [.95, .97, 1], 'a': [1, .60, .30], 'b': [.50, .82, .95]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); RACK = [-10.75+1.32*i for i in range(7)]; NAMES = (('XS', LEMON), ('S', PEACH), ('M', CYAN_), ('M', FERN), ('L', ROSE), ('XL', INK_), ('XXL', LEMON)); TANK = (9.95, 1.35); RIG = (-10.85, 1.75); BENCH = (-8.9, -1.2)
A_ = lambda s, x, y, z, a: s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'))

def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, STONE, PEACH, (FLOOR, (.56, .58, .60)), SKIN); windows(s, col, HX, WINX, STONE, STEEL, SKIN)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-9.6, -6.4, -3.2, 0, 3.2, 6.4, 9.6], ((.58, .59, .57), INK_, INK_), (MECH, (.24, .26, .28)), ((-1.88, .08, CYAN_), (-1.66, .045, PEACH), (1.72, .12, (.40, .42, .44)), (1.48, .045, LEMON)), SKIN)
    for a, b, y, d in ((-HX+.05, -.75, WALL_Y, 1), (.75, HX-.05, WALL_Y, 1), (-HX+.05, HX-.05, Y1, -1)): box(s, ((a+b)/2, y+d*.008, .52), (b-a, .016, 1.04), PAINT, INK_); box(s, ((a+b)/2, y+d*.012, 1.07), (b-a, .024, .05), PAINT, PEACH)
    for k in (-1, 1): box(s, (k*(HX-.058), 0, .52), (.016, 2*HY-.2, 1.04), PAINT, INK_); box(s, (k*(HX-.062), 0, 1.07), (.024, 2*HY-.2, .05), PAINT, PEACH)
    z = .005; quad(s, -11.2, -1.12, 8.6, -1.06, z, PAINT, LEMON); quad(s, -11.2, .40, 8.6, .46, z, PAINT, LEMON); text(s, 'NO CYCLING PAST THIS LINE', .20, (5.4, -.34, z), EAST, NORTH, PAINT, LEMON, 1); quad(s, 4.02, -1.0, 4.09, .34, z, PAINT, LEMON)
    racks(s, col); rig(s, col); sewing(s, col); optics(s, col); measure(s, col); toolboard(s, col); bikes(s, col); music(s, col); tank(s, col); clock(s, 1.35, 2.66, 'SHIP TIME', 3, 40)

def racks(s, col):
    """seven suits, small to large, each on its stand under an air hose"""
    y0 = WALL_Y; k = random.Random(4); box(s, ((RACK[0]+RACK[-1])/2, y0+.42, 2.66), (9.3, .84, .14), PAINT, INK_, .02); box(s, ((RACK[0]+RACK[-1])/2, y0+.70, 2.582), (9.0, .06, .014), WHITE)
    for i, (x, (n, c)) in enumerate(zip(RACK, NAMES)):
        r = (.80, .88, .94, .96, 1.0, 1.06, 1.10)[i]; cbox(col, (x-.60, y0, 0), (x+.60, y0+.86, 2.2)); box(s, (x, y0+.43, .05), (1.24, .84, .10), PAINT, GRAPH, .015); box(s, (x, y0+.852, .05), (1.10, .010, .05), PAINT, c); box(s, (x, y0+.02, 1.34), (1.24, .04, 2.48), PAINT, shade(STONE, 1.1), .008)
        [box(s, (x+e*.645, y0+.26, 1.34), (.03, .52, 2.48), PAINT, INK_) for e in ((-1, 1) if i == 0 else (1,))]; text(s, n, .15, (x, y0+.842, 2.66), F_N, UP, PAINT, WHT, 2)
        if i == 3: hanger(s, x, y0+.42, 2.05); text(s, 'BEING WASHED', .06, (x, y0+.042, 1.5), F_N, UP, PAINT, ROSE, 1); text(s, 'OTTO SAT ON A CAKE', .045, (x, y0+.042, 1.38), F_N, UP, PAINT, BLK, 1)
        else: suit(s, x, y0+.44, .10, math.pi+k.uniform(-.08, .08), c, n, None, r); limb(s, [(x+.13*r, y0+.16, 1.84*r), (x+.24, y0+.12, 2.25), (x+.30, y0+.20, 2.58)], .024, c, STEEL)
    label(s, W(-6.8, 2.90, .02), F_N, 5.6, 'TRY IT ON HERE.  THE CORRIDOR HAS WINDOWS', PAPER, BLK, .075)
def hanger(s, x, y, z): tube(s, [(x, y, z+.52), (x, y, z+.12), (x-.24, y, z), (x+.24, y, z), (x, y, z+.12)], .009, STEEL, 6)
def rig(s, col):
    """a machine that bends one arm ten thousand times; the arm is SPIN"""
    x, y = RIG; cbox(col, (x-.75, y-.65, 0), (x+.85, y+.75, 1.6)); box(s, (x, y, .42), (1.4, 1.1, .84), PAINT, FERN, .03); box(s, (x, y, .86), (1.44, 1.14, .04), PAINT, STEEL, .01); [cyl(s, (x+a*.62, y+b*.47, 0), (x+a*.62, y+b*.47, .05), .06, None, 12, PAINT, GRAPH) for a in (-1, 1) for b in (-1, 1)]
    for a in (-1, 1): [box(s, (x+a*.62, y+b*.47, 1.32), (.05, .05, .90), PAINT, LEMON) for b in (-1, 1)]; box(s, (x+a*.62, y, 1.76), (.05, .99, .05), PAINT, LEMON)
    [box(s, (x, y+b*.47, 1.76), (1.24, .05, .05), PAINT, LEMON) for b in (-1, 1)]; cyl(s, (x-.36, y+.20, 1.25), (x-.36, y+.47, 1.25), .13, None, 20, PAINT, GRAPH); cyl(s, (x-.36, y-.02, 1.25), (x-.36, y+.20, 1.25), .05, None, 14, PAINT, STEEL); label(s, (x, y-.556, .52), F_S, 1.2, 'ELBOW TESTER', LEMON, BLK, .085); box(s, (x, y-.553, .28), (.62, .012, .15), PAINT, BLK); text(s, '0 009 412', .085, (x, y-.5605, .28), F_S, UP, GREEN, OFF, 1)
    text(s, 'BENDS SO FAR', .035, (x, y-.5515, .39), F_S, UP, PAINT, WHT, 1); X = -HX+.05; label(s, (X+.002, .60, 2.35), F_E, 3.0, 'IF IT CLICKS, IT IS THE SUIT.  IF YOU CLICK, SEE FIRST AID', PAPER, BLK, .055); display(s, 'suits', (X, .55, 1.72), F_E, UP, 1.10, .55, 8, .025)
    # dress form without a head, waiting for its trousers
def sewing(s, col):
    """long table under the windows: big machine, rolls of cloth, a torso opened up"""
    a, b, y0 = -8.9, -3.9, 2.05; m = (a+b)/2; cbox(col, (a, y0, 0), (b, Y1, .92)); box(s, (m, (y0+Y1)/2, .88), (b-a, Y1-y0, .06), PAINT, PLY, .012); [box(s, (x, (y0+Y1)/2, .43), (.07, Y1-y0-.10, .84), PAINT, INK_, .008) for x in (a+.06, m, b-.06)]; box(s, (m, (y0+Y1)/2, .25), (b-a-.1, Y1-y0-.12, .03), PAINT, PLY)
    k = random.Random(9); [cyl(s, (a+.25+i*.30, y0+.08, .345), (a+.25+i*.30, Y1-.04, .345), .075, None, 16, CLOTH, c) for i, c in enumerate((SUIT, LEMON, SUIT, PEACH, CYAN_, SUIT, ROSE))]; [box(s, (m+.35+i*.46, (y0+Y1)/2, .37), (.40, .60, .20), PAINT, (GRAPH, PEACH, FERN, GRAPH)[i], .01) or text(s, t, .045, (m+.35+i*.46, y0+.129, .38), F_S, UP, PAINT, WHT, 1) for i, t in enumerate(('ZIPS', 'RINGS', 'KNEES', 'SOCKS, 1'))]
    x, y = a+1.1, y0+.42; box(s, (x, y, .94), (.72, .26, .07), PAINT, PEACH, .015); box(s, (x+.27, y, 1.12), (.12, .17, .30), PAINT, PEACH, .025); box(s, (x, y, 1.30), (.66, .16, .13), PAINT, PEACH, .03); box(s, (x-.26, y, 1.17), (.09, .12, .15), PAINT, PEACH, .015); cyl(s, (x-.26, y, .98), (x-.26, y, 1.11), .006, None, 6, PAINT, STEEL); can(s, x+.10, y, 1.365, 1.45, .028, LEMON, 12, True); can(s, x-.02, y, 1.365, 1.45, .028, CYAN_, 12, True); text(s, 'BIG STITCH', .055, (x+.02, y-.081, 1.30), F_S, UP, PAINT, WHT, 1)
    cloth_p(s, lambda u, v: V((x-1.0+.95*u, y-.30+.55*v, .915+.07*math.exp(-((u-.8)*6)**2)+.012*math.sin(11*u)*math.cos(6*v))), 12, 8, SUIT); swivel(s, col, x, y0-.42, .15, PEACH)
    X, Y = a+2.9, y0+.44; s.mat(M(((-1, 0, 0, X), (0, 0, 1, Y-1.25), (0, 1, 0, 1.13), (0, 0, 0, 1)))); s.mat(M()); s.mat(M.Translation((X, Y, .915)) @ M.Rotation(-.15, 4, 'Z') @ M.Translation((0, 0, -.93))); torso(s, CYAN_, '', None, False); s.mat(M())
    [box(s, (X+.72+i*.17, y0+.30, .925), (.13, .20, .025), CLOTH, c, .006) for i, c in enumerate((LEMON, ROSE, FERN, CYAN_))]; tube(s, [(X+.6+.09*i, y0+.62+.05*math.sin(i*1.4), .918) for i in range(12)], .007, LEMON, 5); [box(s, (X+.62+.09*i, y0+.62+.05*math.sin(i*1.4), .926), (.004, .02, .002), PAINT, BLK) for i in range(12)]; label(s, (m, y0-.004, .80), F_S, 2.4, 'EVERY PATCH HAS A STORY.  WRITE IT ON THE CARD', PAPER, BLK, .052)
def optics(s, col):
    """visors and lenses: grinding wheel, optical rail with a beam, visors like plates in a rack"""
    a, b, y0 = -3.2, 3.6, 2.15; m = (a+b)/2; cbox(col, (a, y0, 0), (b, Y1, .92)); box(s, (m, (y0+Y1)/2, .88), (b-a, Y1-y0, .06), PAINT, GRAPH, .012); [box(s, (x, (y0+Y1)/2+.03, .43), (.50, Y1-y0-.14, .84), PAINT, STONE, .015) for x in (a+.32, m, b-.32)]; T = ('LENSES', 'VISORS', 'CLOTHS', 'SCRATCHES', 'EYEPIECES', 'MY LUNCH', 'SCREWS', 'TINY SCREWS', 'LOST SCREWS')
    for i, x in enumerate((a+.32, m, b-.32)): [(box(s, (x, y0+.094, z), (.46, .014, .24), PAINT, INK_, .005), box(s, (x, y0+.08, z+.06), (.14, .02, .018), PAINT, STEEL), text(s, T[i*3+j], .036, (x, y0+.0865, z-.03), F_S, UP, PAINT, WHT, 1)) for j, z in enumerate((.70, .43, .16))]
    # visors standing in a rack
    for i in range(7): x = a+.40+i*.17; s.mat(M.Translation((x, y0+.45, 1.06)) @ M.Rotation(1.2, 4, 'Z')); lob(s, (0, 0, 0), (.13, .035, .13), PAINT, (GOLD, GOLD, CYAN_)[i % 3], 14, 7); s.mat(M())
    box(s, (a+.91, y0+.45, .935), (1.30, .16, .05), PAINT, PLY, .008)
    # rail with lens holders and a red beam; a cat hair is in the way of science
    X0, X1, y, z = m-.75, m+1.35, y0+.34, 1.16; box(s, ((X0+X1)/2, y, .935), (X1-X0, .09, .05), PAINT, STEEL, .008)
    for i, (t, r) in enumerate(((.0, .05), (.28, .085), (.55, .065), (.80, .10))): x = lerp(X0+.12, X1-.12, t); box(s, (x, y, .975), (.07, .12, .04), PAINT, GRAPH); cyl(s, (x, y, .98), (x, y, z-r), .009, None, 8, PAINT, STEEL); torus(s, (x, y, z), NORTH, UP, r, .010, BRASS, 22, 5) if i else (cyl(s, (x-.13, y, z), (x+.05, y, z), .035, None, 14, PAINT, GRAPH), cyl(s, (x+.05, y, z), (x+.055, y, z), .012, None, 8, RED, OFF)); i and lob(s, (x, y, z), (.012, r-.008, r-.008), GLASS, OFF, 16, 7)
    cyl(s, (X0+.18, y, z), (X1-.03, y, z), .0022, None, 5, RED, OFF); box(s, (X1-.02, y, 1.12), (.012, .26, .34), PAINT, WHT); disc(s, (X1-.027, y, z), SOUTH, UP, .012, RED, OFF, 10); text(s, 'DO NOT LOOK INTO THE DOT', .034, ((X0+X1)/2, y-.0465, .935), F_S, UP, PAINT, BLK, 1)
    # grinding table; the wheel is SPIN
    x = b-.55; box(s, (x, y0+.38, .98), (.52, .42, .14), PAINT, FERN, .02); cyl(s, (x, y0+.38, 1.05), (x, y0+.38, 1.075), .18, None, 26, PAINT, GRAPH); limb(s, [(x+.20, y0+.55, 1.05), (x+.20, y0+.55, 1.32), (x+.05, y0+.42, 1.30), (x+.05, y0+.42, 1.14)], .014, STEEL, GRAPH); swivel(s, col, m-.3, y0-.40, -.2, CYAN_); label(s, (m, y0-.004, .88), F_S, 1.7, 'BREATHE THAT WAY', LEMON, BLK, .045)
    board(s, m+1.65, y0+.35, .91, .2)
def measure(s, col):
    """fitting corner by the door: sizes on the wall, mirror, step"""
    x = -1.45; o = W(x, 1.25, 0); box(s, o+NORTH*.012, (.86, .024, 1.95), PAINT, PAPER, .004); [box(s, W(x, .55+.1*i, .026), (.80 if i % 5 == 0 else .16, .003, .006), PAINT, BLK) for i in range(17)]
    for z, t, c in ((1.92, 'XXL', LEMON), (1.72, 'L', ROSE), (1.55, 'M', FERN), (1.32, 'S', PEACH), (.92, 'CAT', CYAN_)): text(s, t, .075, W(x-.18, z, .0255), F_N, UP, PAINT, c, 1)
    text(s, 'SHOES OFF', .055, W(x+.02, .38, .0255), F_N, UP, PAINT, BLK, 1); s.mat(M())
def toolboard(s, col):
    a, b = 1.75, 5.35; m = (a+b)/2; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.52, .95)); box(s, (m, y+.26, .46), (b-a, .50, .84), PAINT, PEACH, .02); box(s, (m, y+.27, .91), (b-a+.04, .54, .05), PAINT, PLY, .01); T = ('SPOKES', 'SPACERS', 'STRINGS', 'TUBES', 'REEDS', 'BELLS', 'VALVES', 'OTHER VALVES', 'GLUE', 'GOOD GLUE')
    for i in range(10): X = a+.38+(i % 5)*.71; Z = .66 if i < 5 else .28; box(s, (X, y+.514, Z), (.67, .014, .33), PAINT, STONE, .005); box(s, (X, y+.532, Z+.09), (.18, .022, .02), PAINT, STEEL); text(s, T[i], .055, (X, y+.5215, Z-.03), F_N, UP, PAINT, INK_, 1)
    box(s, (m, y+.02, 1.72), (b-a, .04, 1.10), PAINT, FELT, .008); f = y+.04; H = lambda x, z: cyl(s, (x, f, z), (x, f+.06, z), .007, None, 6, PAINT, STEEL)
    for i in range(8): x = a+.22+i*.115; L = .34-.028*i; H(x, 2.12); box(s, (x, f+.03, 2.12-L/2), (.020, .010, L), PAINT, STEEL); [cyl(s, (x, f+.024, z), (x, f+.036, z), .024, None, 10, PAINT, STEEL) for z in (2.12, 2.12-L)]
    for i, c in enumerate((PEACH, LEMON, ROSE, CYAN_)): x = a+1.30+i*.12; cyl(s, (x, f+.03, 2.10), (x, f+.03, 1.97), .018, None, 10, PAINT, c); cyl(s, (x, f+.03, 1.97), (x, f+.03, 1.78), .006, None, 6, PAINT, STEEL)
    H(a+2.15, 1.95); [torus(s, (a+2.15, f+.025+i*.02, 1.72), EAST, UP, .20, .009, GRAPH, 24, 4) for i in range(2)]; H(a+2.75, 2.05); torus(s, (a+2.75, f+.03, 1.86), EAST, UP, .15, .014, BRASS, 24, 6); torus(s, (a+2.75, f+.03, 1.58), EAST, UP, .085, .012, BRASS, 20, 6); [box(s, (a+3.15+i*.13, f+.03, 1.78), (.045, .02, .5), PAINT, (PLY, BRASS)[i % 2], .008) for i in range(3)]
    label(s, W(m, 2.44, .02), F_N, 3.3, 'SUITS, SPOKES, STRINGS: ALL A MATTER OF TENSION', PAPER, BLK, .068); [spanner(s, a+.5+i*.14, y+.30, .936, 1.5+.12*i, .2+.02*i) for i in range(4)]; [can(s, a+1.5+i*.13, y+.30, .935, 1.06, .05, c, 14, True) for i, c in enumerate((CYAN_, LEMON, GRAPH))]; radio(s, b-.4, y+.26, .935, math.pi+.2)
WR = .335
def bicycle(s, x, y, z, a, c, r=1., front=True, basket=False):
    """bicycle, wheels in its own xz plane, front to +x, standing on z"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(r, 4)); P = lambda q: V((q[0], 0, q[1])); bb, st, hd, rw, fw, hb = (-.08, .29), (-.24, .82), (.36, .80), (-.52, WR), (.56, WR), (.33, .92)
    for p, q, t in ((bb, st, .017), (st, hd, .016), (bb, hd, .021), (bb, rw, .010), (st, rw, .010), (hd, fw, .013)): cyl(s, P(p), P(q), t, None, 10, PAINT, c)
    for w in (rw, fw) if front else (rw,): torus(s, P(w), EAST, UP, WR-.02, .020, RUB, 32, 6); torus(s, P(w), EAST, UP, WR-.045, .009, STEEL, 32, 4); cyl(s, P(w)-NORTH*.045, P(w)+NORTH*.045, .022, None, 10, PAINT, STEEL); [cyl(s, P(w)+NORTH*.02*(-1)**i, P(w)+V((math.cos(t), 0, math.sin(t)))*(WR-.05), .0018, None, 3, PAINT, STEEL) for i, t in enumerate([math.pi*2*q/18 for q in range(18)])]
    cyl(s, P(st), P((-.27, .92)), .012, None, 8, PAINT, STEEL); lob(s, P((-.27, .94)), (.13, .070, .035), CLOTH, (.30, .16, .07), 12, 6); cyl(s, P(hd), P(hb), .013, None, 8, PAINT, STEEL); tube(s, [(.30, -.28, .93), (.35, -.12, .95), (.35, .12, .95), (.30, .28, .93)], .011, STEEL, 7); [cyl(s, (.30, e*.28, .93), (.22, e*.31, .925), .016, None, 8, PAINT, GRAPH) for e in (-1, 1)]
    cyl(s, P(bb)-NORTH*.04, P(bb)-NORTH*.052, .085, None, 22, PAINT, STEEL); cyl(s, P(bb)-NORTH*.075, P(bb)+NORTH*.075, .016, None, 8, PAINT, STEEL); [(cyl(s, P(bb)+NORTH*e*.075, P((bb[0]+e*.13, bb[1]-e*.10))+NORTH*e*.075, .010, None, 6, PAINT, STEEL), box(s, P((bb[0]+e*.13, bb[1]-e*.10))+NORTH*e*.125, (.085, .09, .020), PAINT, GRAPH)) for e in (-1, 1)]; [cyl(s, P((bb[0], bb[1]+e*.083))-NORTH*.046, P((rw[0], rw[1]+e*.035))-NORTH*.046, .005, None, 4, PAINT, GRAPH) for e in (-1, 1)]
    if basket: box(s, (.52, 0, .82), (.24, .32, .012), PAINT, PLY); [box(s, (.52, e*.16, .92), (.24, .010, .20), PAINT, PLY) or box(s, (.52+e*.12, 0, .92), (.010, .32, .20), PAINT, PLY) for e in (-1, 1)]
    s.mat(M())
def bikes(s, col):
    """work stand and bicycles hanging on the wall"""
    x, y = 6.35, 1.75; cbox(col, (x-.9, y-.32, 0), (x+.9, y+.32, 1.6)); cyl(s, (x-.12, y+.12, 0), (x-.12, y+.12, .03), .30, None, 24, PAINT, GRAPH); cyl(s, (x-.12, y+.12, .03), (x-.12, y+.12, 1.20), .030, None, 12, PAINT, LEMON); box(s, (x-.12, y+.06, 1.18), (.09, .16, .09), PAINT, GRAPH, .015); bicycle(s, x, y, .44, .0, ROSE)
    for i, (X, c, z, r, bk) in enumerate(((6.65, CYAN_, 1.52, .88, False), (6.65, LEMON, .02, .92, True))): bicycle(s, X, WALL_Y+.30, z, math.pi+(.03 if i else 0), c, r, True, bk)
    [box(s, (6.65+e*.12, WALL_Y+.17, 2.24), (.03, .32, .03), PAINT, STEEL) for e in (-1, 1)]; cbox(col, (5.75, WALL_Y, 0), (7.55, WALL_Y+.55, 1.1)); label(s, W(6.65, 2.64, .02), F_N, 1.9, 'DECK 24 IS 900 METRES LONG', FERN, WHT, .055)
def cello(s, x, y, z, a, c=(.44, .19, .06), r=1.):
    """cello or bass, front to -y, spike on z"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(-.10, 4, 'X') @ M.Scale(r, 4)); O = [(.0, .10), (.14, .11), (.215, .20), (.205, .32), (.135, .42), (.128, .50), (.165, .60), (.155, .72), (.08, .81), (.03, .83)]; pts = O+[(-p, q) for p, q in O[::-1][:-1]]
    extrude(s, [(p, -.06, q) for p, q in pts], (0, .12, 0), PAINT, c); [extrude(s, [(p*1.04, y_, .10+(q-.10)*1.01) for p, q in pts], (0, .008, 0), PAINT, shade(c, .5)) for y_ in (-.066, .058)]; box(s, (0, -.075, .98), (.045, .035, .62), PAINT, (.05, .035, .03), .008); box(s, (0, -.05, 1.34), (.055, .05, .14), PAINT, c, .012); torus(s, (0, -.05, 1.43), NORTH, UP, .024, .012, c, 12, 5); [cyl(s, (e*.075, -.05, 1.30+q*.05), (0, -.05, 1.30+q*.05), .008, None, 6, PAINT, BLK) for e in (-1, 1) for q in (0, 1)]
    box(s, (0, -.10, .46), (.11, .012, .07), PAINT, PLY); [cyl(s, (q*.012, -.082, .22), (q*.020, -.118, .49), .0018, None, 3, PAINT, STEEL) or cyl(s, (q*.020, -.118, .49), (q*.010, -.096, 1.28), .0018, None, 3, PAINT, STEEL) for q in (-1.5, -.5, .5, 1.5)]; box(s, (0, -.082, .23), (.05, .02, .16), PAINT, BLK, .006); [tube(s, [(e*.105, -.0755, .52), (e*.09, -.0755, .49), (e*.11, -.0755, .44), (e*.095, -.0755, .41)], .004, BLK, 4) for e in (-1, 1)]; cyl(s, (0, 0, 0), (0, 0, .11), .006, None, 6, PAINT, STEEL); s.mat(M())
def drum(s, x, y, z, r, h, c, ax=UP): o = V((x, y, z)); cyl(s, o, o+ax*h, r, None, 28, PAINT, c); [cyl(s, o+ax*q, o+ax*(q+.03), r*1.03, None, 28, PAINT, STEEL) for q in (0, h-.03)]; cyl(s, o+ax*h, o+ax*(h+.006), r*.97, None, 28, PAINT, WHT); cyl(s, o-ax*.006, o, r*.97, None, 28, PAINT, WHT)
def horn(s, x, y, z, a, c=BRASS):
    """trumpet, bell to +x"""
    A_(s, x, y, z, a); bell(s, (.02, 0, 0), (.26, 0, 0), .010, .062, 18, PAINT, c, shade(c, .5)); tube(s, [(.02, 0, 0), (-.18, 0, 0), (-.21, 0, -.03), (-.21, 0, -.07), (-.18, 0, -.10), (.08, 0, -.10), (.11, 0, -.07), (.11, 0, -.03), (.08, 0, .0)], .010, c, 8); tube(s, [(-.18, .02, -.05), (-.34, .02, -.0)], .007, c, 7); [cyl(s, (-.06+q*.04, 0, -.13), (-.06+q*.04, 0, .035), .015, None, 10, PAINT, c) or cyl(s, (-.06+q*.04, 0, .035), (-.06+q*.04, 0, .06), .010, None, 8, PAINT, WHT) for q in range(3)]; s.mat(M())
def music(s, col):
    """instruments between patients: shelf on the corridor wall at the bow end"""
    a, b = 8.05, 11.55; m = (a+b)/2; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.62, 1.5)); box(s, (m, y+.31, .07), (b-a, .62, .14), PAINT, INK_, .015); cello(s, a+.42, y+.36, .14, math.pi+.1, r=1.12); cello(s, a+1.12, y+.36, .14, math.pi-.1, (.20, .08, .04), .84)
    drum(s, a+1.95, y+.12, .47, .32, .38, ROSE, NORTH); text(s, 'THE LEAKS', .085, (a+1.95, y+.5065, .52), F_N, UP, PAINT, ROSE, 2); drum(s, a+2.65, y+.33, .14, .19, .16, CYAN_); drum(s, a+2.65, y+.33, .33, .16, .14, LEMON); stores.guitar(s, a+3.15, y+.30, .14, math.pi-.1)
    box(s, (m+.55, y+.16, 1.62), (2.2, .30, .04), PAINT, PLY, .008); [horn(s, a+1.65+i*.62, y+.18, 1.785, .1*i) for i in range(3)]; label(s, W(m, 2.44, .02), F_N, 3.2, 'IN FOR REPAIR.  THE PLAYERS SAY THEY ARE FINE', ROSE, WHT, .068); tag(s, (a+1.95, y+.60, .30), 'TUNED WITH A HAMMER', F_N)
def tank(s, col):
    """leak tank: glass front, green water, steps up"""
    x, y = TANK; w, d, h = 2.5, 1.5, 1.55; X0, X1, Y0, Y_ = x-w/2, x+w/2, y-d/2, y+d/2; cbox(col, (X0, Y0, 0), (X1, Y_, h)); box(s, (x, y, .15), (w, d, .30), PAINT, INK_, .02); box(s, (x, Y_-.03, (h+.3)/2), (w, .06, h-.3), PAINT, STEEL); box(s, (X1-.03, y, (h+.3)/2), (.06, d-.12, h-.3), PAINT, STEEL)
    [box(s, p, q, PAINT, LEMON, .01) for p, q in (((x, Y0+.03, h), (w, .07, .07)), ((x, Y_-.03, h), (w, .07, .07)), ((X0+.03, y, h), (.07, d, .07)), ((X1-.03, y, h), (.07, d, .07)), ((X0+.03, Y0+.03, .9), (.07, .07, 1.3)), ((X1-.03, Y0+.03, .9), (.07, .07, 1.3)), ((X0+.03, Y_-.03, .9), (.07, .07, 1.3)))]
    q = [(X0+.05, Y0+.03, .30), (X1-.05, Y0+.03, .30), (X1-.05, Y0+.03, h-.03), (X0+.05, Y0+.03, h-.03)]; s.face(q, GLASS); q = [(X0+.03, Y_-.05, .30), (X0+.03, Y0+.05, .30), (X0+.03, Y0+.05, h-.03), (X0+.03, Y_-.05, h-.03)]; s.face(q, GLASS)
    quad(s, X0+.05, Y0+.05, X1-.05, Y_-.05, .305, PAINT, WATER); s.face([(X1-.065, Y_-.07, .30), (X0+.06, Y_-.07, .30), (X0+.06, Y_-.07, 1.30), (X1-.065, Y_-.07, 1.30)][::-1], PAINT, WATER); box(s, (x, Y_-.10, .36), (w-.3, .03, .03), STRIP)
    for i in range(3): z = .25+i*.27; D = .26; X = X0-.72+i*D; box(s, (X, y+.25, z/2), (D, .70, z), PAINT, (PEACH, LEMON)[i % 2], .01); cbox(col, (X-D/2, y-.10, 0), (X+D/2, y+.60, z))
    label(s, (x, Y0-.004, .15), F_S, 2.2, 'BUBBLES ARE BAD NEWS', LEMON, BLK, .11); display(s, 'airlock', (x-.3, Y1, 2.12), F_S, UP, .74, .74, 6, .025); [cyl(s, (x+.95, y+.3, z0), (x+.95, y+.3, z1), .04, None, 12, PAINT, CYAN_) for z0, z1 in ((h, 3.3),)]

# ================================================================== PARTS THAT MOVE
def arm(s): limb(s, [(0, 0, 0), (.36, 0, .02)], .085, SUIT, PEACH); cyl(s, (.36, 0, .02), (.62, 0, .10), .072, .062, 12, CLOTH, SUIT); cyl(s, (.60, 0, .095), (.64, 0, .107), .070, None, 12, PAINT, PEACH); lob(s, (.70, 0, .125), (.075, .060, .055), CLOTH, GRAPH, 10, 6); [cyl(s, (.74, q*.03, .135), (.83, q*.036, .160), .017, .014, 7, CLOTH, GRAPH) for q in (-1, 0, 1)]; cyl(s, (0, -.10, 0), (0, .08, 0), .055, None, 14, PAINT, STEEL)
def wheel(s): torus(s, (0, 0, 0), EAST, UP, WR-.02, .020, RUB, 32, 6); torus(s, (0, 0, 0), EAST, UP, WR-.045, .009, STEEL, 32, 4); cyl(s, (0, -.04, 0), (0, .04, 0), .022, None, 10, PAINT, STEEL); [cyl(s, (0, .02*(-1)**i, 0), (math.cos(t)*(WR-.05), 0, math.sin(t)*(WR-.05)), .0018, None, 3, PAINT, STEEL) for i, t in enumerate([math.pi*2*q/18 for q in range(18)])]; box(s, (.20, 0, 0), (.05, .012, .03), PAINT, PEACH)
def stone_(s): cyl(s, (0, 0, 0), (0, 0, .022), .155, None, 26, PAINT, (.45, .44, .40)); [box(s, (.10*math.cos(t), .10*math.sin(t), .0225), (.03, .012, .002), PAINT, WHT) for t in (0, 2.09, 4.19)]
def turner(s):
    """a suit that turns slowly on its hook, for whoever is choosing"""
    cyl(s, (0, 0, -.02), (0, 0, -.60), .010, None, 7, PAINT, STEEL); s.mat(M.Translation((0, 0, -2.48))); torso(s, ROSE, 'NEW', None, False); s.mat(M()); tube(s, [(-.20, 0, -.92), (0, 0, -.60), (.20, 0, -.92)], .010, LEMON, 6)
SPIN = [('Swing_Y_12_32_Elbow', arm, (RIG[0]-.36, RIG[1]-.10, 1.25)), ('Spin_Y_60_Lens', stone_, (3.05, 2.53, 1.076)), ('Spin_Y_3_Turner', turner, (-6.2, .95, 3.18)), ('Spin_Y_5_Propeller', lambda s: [box(s, (e*.22, 0, 0), (.44, .09, .012), PAINT, PLY, .004) for e in (-1, 1)], (1.2, 1.2, 3.02))]

# ================================================================== SETTINGS
def stand_(s, x, y, a=0.):
    A_(s, x, y, 0, a); [cyl(s, (0, 0, .25), (.24*math.cos(t), .24*math.sin(t), .01), .009, None, 6, PAINT, STEEL) for t in (.5, 2.6, 4.7)]; cyl(s, (0, 0, .2), (0, 0, 1.05), .010, None, 7, PAINT, STEEL); s.mat(s.M @ M.Translation((0, 0, 1.12)) @ M.Rotation(-.35, 4, 'X')); box(s, (0, 0, .02), (.44, .012, .30), PAINT, GRAPH); box(s, (0, -.012, .03), (.38, .004, .26), PAINT, PAPER); [box(s, (0, -.0145, -.05+q*.05), (.33, .001, .004), PAINT, BLK) for q in range(5)]; s.mat(M())
def setting(s, kind):
    k = random.Random('suit'+kind); x, y = TANK
    if kind == 'A':
        suit(s, -1.9, .95, .20, .25, FERN, 'M', (((-.55, -.03, 1.48), (-.86, -.05, 1.50)), ((.55, -.03, 1.48), (.86, -.05, 1.50))), .96, False); cyl(s, (-1.9, .95, 0), (-1.9, .95, .20), .55, .50, 28, PAINT, LEMON); helm(s, -1.05, 2.42, .915, -.3, FERN, .95); cabin.mug(s, -4.3, 2.35, .915, LEMON); cat(s, -4.75, 2.5, .915); [box(s, (-2.3+i*.25, .35, .05), (.10, .28, .10), PAINT, RUB, .02) for i in range(2)]; chest(s, 2.2, .85, .3); s.mat(M()); duck(s, 9.6, 1.1, 1.32, .4)
        disc(s, (x, y, 1.315), EAST, NORTH, .01, GLASS, OFF, 6)
    elif kind == 'B':
        s.mat(M.Translation((x-.1, y-.05, .80)) @ M.Rotation(1.35, 4, 'Y') @ M.Translation((0, 0, -1.25))); torso(s, LEMON, 'L', None); s.mat(M()); [lob(s, (x+.05+k.uniform(-.10, .10), y-.35+k.uniform(-.08, .08), .95+i*.030), (r, r, r), GLASS, WHT, 8, 5) for i in range(12) for r in [k.uniform(.010, .026)]]; tag(s, (x-.6, y-.79, 1.33), 'FOUND YOU')
        cloth_p(s, lambda u, v: V((8.05+.40*u, .30+.62*v, .012+.010*math.sin(9*u+4*v))), 8, 8, CYAN_); [lob(s, (8.3+k.uniform(-.5, .5), .15+k.uniform(-.4, .3), .004), (r, r*.8, .003), GLASS, OFF, 10, 3) for r in (.12, .08, .16, .06, .10)]; [cone(s, a, b) for a, b in ((7.75, -.05), (8.7, -.55))]; cabin.mug(s, -4.3, 2.35, .915, ROSE); helm(s, -1.05, 2.42, .915, .5, LEMON); duck(s, x+.7, y-.3, 1.32, 2.)
    else:
        [swivel(s, None, a, b, c_, c) for a, b, c_, c in ((-1.75, 1.15, .6, ROSE), (.35, .95, -.5, LEMON))]; [stand_(s, a, b, c_) for a, b, c_ in ((-1.35, .62, .6+math.pi), (.0, .55, -.5+math.pi))]; drum(s, -.75, 1.55, .42, .30, .34, ROSE, SOUTH); drum(s, -.25, 1.45, .55, .19, .16, CYAN_); [cyl(s, (-.25+.14*math.cos(t), 1.45+.14*math.sin(t), .55), (-.25+.22*math.cos(t), 1.45+.22*math.sin(t), 0), .010, None, 6, PAINT, STEEL) for t in (0, 2.1, 4.2)]; cello(s, -2.35, 1.35, .0, .2); horn(s, 1.3, 2.35, 1.05, 2.8)
        x, y = 1.75, .75; [cyl(s, (x+e*.30, y, 0), (x+e*.26, y+.06, 1.55), .015, None, 8, PAINT, PLY) for e in (-1, 1)]; cyl(s, (x, y+.45, 0), (x, y+.08, 1.45), .015, None, 8, PAINT, PLY); box(s, (x, y, 1.10), (.84, .025, .66), PAINT, INK_); [text(s, t, z_, (x, y-.014, 1.10+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('TONIGHT', .07, .24, WHT), ('THE LEAKS', .12, .08, LEMON), ('PLAY UNTIL SOMEBODY', .050, -.08, WHT), ('KNOCKS ON THE PIPE', .050, -.17, WHT))]; duck(s, 9.6, 1.1, 1.32, 1.)
LAMPS = [((-9.6, -.6, 2.7), .85, 6.5, 'n'), ((-6.4, -.4, 2.7), .85, 6.5, 'w'), ((-3.0, .3, 2.7), .85, 6.5, 'n'), ((.6, .3, 2.7), .85, 6.5, 'w'), ((4.0, -.4, 2.7), .85, 6.5, 'w'), ((7.2, .2, 2.7), .8, 6.5, 'n'), ((10.0, -.7, 2.6), .7, 5.5, 'w'), ((9.9, 1.2, 1.95), .40, 3.2, 'b')]
VIEWS = {'door': ((.1, -2.4, 1.7), (-3.4, 1.4, 1.0), 12, 0), 'racks': ((-3.2, .9, 1.7), (-8.0, -2.9, 1.2), 13, 0), 'left': ((-4.6, -1.0, 1.7), (-10.6, 1.4, 1.1), 13, 0), 'optics': ((-.9, -.5, 1.7), (1.2, 2.7, 1.0), 13, 0), 'tools': ((3.2, .8, 1.7), (4.6, -3, 1.3), 13, 0), 'bike': ((4.3, -1.3, 1.7), (7.4, 1.8, 1.0), 13, 0), 'music': ((7.6, .1, 1.7), (9.9, -2.9, 1.1), 13, 0), 'tank': ((7.4, -1.4, 1.7), (10.2, 1.4, 1.0), 13, 1), 'band': ((2.2, -2.0, 1.75), (-.9, 1.3, .9), 13, 2)}
