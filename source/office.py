"""Ship's office: four desks and a wall of files at one end, a meeting table by the door, the head of section behind glass at the other end.
Room space as in mess.py, x from -7.05 to 7.05. Three settings (A working day, B deadline night, C leaving party) share one room.
The corridor door sits in its own panel (door_panel), which slides to line up with doors that are off centre."""
import mess
from mess import *
from lounge import cloth, extrude, pillow, sofa, lamp, book
from medbay import castor, bottle, pane
from gym import tube, ring, ymat
from mach import board
HX = 7.05; WINX = [1.6*i for i in range(-2, 3)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; PANEL = True
SAND_ = (.66, .58, .46); PETROL = (.05, .17, .22); BURNT = (.62, .21, .04); WALNUT = (.27, .14, .065); OAK = (.50, .31, .14); BRASS = (.50, .32, .10); BEIGE = (.66, .61, .50); MUST = (.64, .42, .08); FILE = (.34, .38, .36); PAPER = (.84, .82, .75); CARD = (.46, .32, .17); GRAPH = (.13, .14, .16); STICK = ((.80, .66, .10), (.78, .30, .36), (.28, .58, .62), (.40, .62, .20))
COLOUR = {'n': [1, .95, .86], 'w': [1, .80, .55], 'b': [.62, .80, 1]}
GX = 2.95; DESKS = ((-5.22, .36, 0), (-3.76, .36, 0), (-5.22, 1.10, math.pi), (-3.76, 1.10, math.pi)); BOSS = (4.72, .30); TABLE = (.75, 1.72); PRN = -4.72; FANAT = (-4.52, .73, 1.335)
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
def sheet(s, x, y, z, a, c=PAPER, w=.105, h=.148, lines=5):
    """one page, lying down"""
    r, u = D2(a), D2(a+math.pi/2); o = V((x, y, z)); s.face([o-r*w-u*h, o+r*w-u*h, o+r*w+u*h, o-r*w+u*h], PAINT, c)
    for i in range(lines): p = o+u*(h*.68-i*h*.27)-r*w*.08*(i % 3)+UP*.0008; s.face([p-r*w*.72-u*.004, p+r*w*(.6-.2*(i % 2))-u*.004, p+r*w*(.6-.2*(i % 2))+u*.004, p-r*w*.72+u*.004], PAINT, GRAPH)
def pile(s, x, y, z, n, k, spread=.03):
    """stack of paper and folders, n centimetres high"""
    h = 0
    while h < n*.01: t = k.uniform(.008, .03); c = k.choice((PAPER, PAPER, PAPER, CARD, MUST, (.30, .42, .46), BURNT)); turned(s, x+k.uniform(-spread, spread), y+k.uniform(-spread, spread), k.uniform(-.16, .16), z+h); box(s, (0, 0, t/2), (.22, .30, t-.001), PAINT, c); s.mat(M()); h += t
    return z+h

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell_(s, col); windows(s, col, HX, WINX, SAND_, WALNUT, SKIN)
    ceiling(s, HX, 0, [-4.8, 4.8], range(-1, 2), [-4.8, -1.6, 1.6, 4.8], ((.56, .53, .47), WALNUT, WALNUT), (PAINT, (.20, .19, .17)), ((-1.88, .08, BRASS), (1.78, .10, (.50, .48, .43))), SKIN); baffles(s)
    carpet(s); trim(s); [desk(s, col, *p, i) for i, p in enumerate(DESKS)]; pod(s, col); files(s, col); printer(s, col); coffee(s, col); plans(s, col); meeting(s, col); glazing(s, col); boss(s, col); shelves(s, col); sideboard(s, col); post(s); pots(s, col); stand(s)
def shell_(s, col):
    for t in (s, col): t.face([(-HX, -HY, 0), (HX, -HY, 0), (HX, HY, 0), (-HX, HY, 0)], CLOTH, PETROL)
    wall(s, col, 'y', -HY, .06, -HX, HX, 0, CEIL, [(-1.30, 1.30, 0, 2.45)], SKIN, SAND_)
    for x in (1, -1): wall(s, col, 'x', x*HX-(.05 if x > 0 else 0), .05, -HY, HY, 0, CEIL, (), SKIN, SAND_)
def door_panel(s, col):
    y0, y1 = -HY+.06, -HY+.10; w, h = DW; s.fine = (.35, .75)
    wall(s, None, 'y', y0, y1-y0, -1.95, 1.95, 0, 2.62, [(-w, w, 0, h)], PAINT, WALNUT); wall(proto('x'), col, 'y', y0-.06, y1-y0+.06, -1.95, 1.95, 0, 2.62, [(-w, w, 0, h)])
    for k in (-1, 1): s.face([(k*w, y0, 0), (k*w, y0-.06, 0), (k*w, y0-.06, h), (k*w, y0, h)][::k], PAINT, GUN); box(s, (k*(w+.07), y1+.02, h/2+.05), (.14, .04, h+.10), PAINT, BURNT); [box(s, (k*(w+.32+i*.30), y1+.008, 1.31), (.27, .016, 2.50), PAINT, shade(WALNUT, 1.15+.12*((i*5+k) % 3))) for i in range(4)]
    s.face([(-w, y0-.06, h), (-w, y0, h), (w, y0, h), (w, y0-.06, h)], PAINT, GUN); box(s, (0, y1+.02, h+.19), (2*w+.28, .04, .20), PAINT, BURNT); text(s, 'CORRIDOR', .11, (0, y1+.042, h+.19), F_N, UP, PAINT, WHT, 1)
    f = y1+.016; display(s, 'life', (-w-.42, f, 1.56), F_N, UP, .26, .26, 5); keys(s, (-w-.42, f, 1.20), F_N, UP, .15, .15, 3, 3, .3); box(s, (-w-.42, f+.012, 1.06), (.2, .024, .05), GREEN); box(s, (w+.42, f+.02, 1.55), (.34, .04, .44), PAINT, GRAPH, .01); text(s, 'IN / OUT', .055, (w+.42, f+.041, 1.72), F_N, UP, PAINT, WHT, 1)
    for i, (n, c) in enumerate((('DACE', GREEN), ('IRIS', GREEN), ('TOMAS', RED), ('YUN', GREEN), ('BOSS', RED))): z = 1.65-i*.062; text(s, n, .040, (w+.47, f+.041, z), F_N, UP, PAINT, WHT, 1); box(s, (w+.31, f+.043, z), (.035, .008, .025), c)
def baffles(s):
    """felt sound baffles across the raised ceiling"""
    for i in range(27):
        x = -6.24+i*.48
        if min(abs(x-q) for q in (-3.2, 0, 3.2)) > .15: box(s, (x, .95, 3.17), (.03, 1.25, .22), CLOTH, (MUST, BURNT, PETROL, SAND_)[i % 4])
def carpet(s):
    k = random.Random(4)
    for i in range(-11, 12):
        for j in range(-4, 5):
            x, y = i*.62, j*.62
            if abs(x) > HX-.3 or abs(y) > HY-.32: continue
            c = k.choice((PETROL, PETROL, shade(PETROL, 1.35), shade(PETROL, .75), (.10, .20, .20), BURNT if k.random() < .4 else PETROL)); quad(s, x-.305, y-.305, x+.305, y+.305, .004, CLOTH, c); [quad(s, x-.305+q*.122, y-.30, x-.305+q*.122+.03, y+.30, .0055, CLOTH, shade(c, 1.3)) if (i+j) % 2 else quad(s, x-.30, y-.305+q*.122, x+.30, y-.305+q*.122+.03, .0055, CLOTH, shade(c, 1.3)) for q in range(5)]
def trim(s):
    for a, b in ((-HX+.05, -1.95), (1.95, HX-.05)): box(s, ((a+b)/2, WALL_Y+.012, .50), (b-a, .024, 1.0), PAINT, WALNUT); box(s, ((a+b)/2, WALL_Y+.018, 1.02), (b-a, .036, .05), PAINT, BURNT)
    box(s, (0, Y1-.012, .50), (2*HX-.1, .024, 1.0), PAINT, WALNUT); box(s, (0, Y1-.018, 1.02), (2*HX-.1, .036, .05), PAINT, BURNT); [box(s, (x, Y1-.09, .45), (1.10, .14, .55), PAINT, SAND_, .01) or [box(s, (x, Y1-.163, .24+q*.06), (1.0, .006, .022), PAINT, GRAPH) for q in range(8)] for x in WINX if x != 0]
    for x, h in ((-2.42, 2.75), (2.42, 2.75)): box(s, (x, Y1-.05, 1.5), (.05, .10, 2.98), PAINT, WALNUT)
def swivel(s, col, x, y, a, c, high=False):
    """office chair, facing +y before turning"""
    col and cbox(col, (x-.21, y-.21, 0), (x+.21, y+.21, .5)); turned(s, x, y, a)
    for i in range(5): d = D2(i*1.2566+.3); tube(s, [d*.04+UP*.12, d*.27+UP*.075], .018, GUN, 6); cyl(s, d*.27+V((-.012, 0, .035)), d*.27+V((.012, 0, .035)), .034, None, 8, PAINT, BLK)
    cyl(s, (0, 0, .10), (0, 0, .42), .028, None, 10, PAINT, STEEL); box(s, (0, .02, .46), (.48, .46, .08), CLOTH, c, .035); tube(s, [(0, -.16, .42), (0, -.27, .50), (0, -.27, .80)], .018, GUN); box(s, (0, -.235, .84 if not high else .95), (.44, .07, .46 if not high else .72), CLOTH, shade(c, 1.1), .03)
    for k in (-1, 1): tube(s, [(k*.23, -.02, .44), (k*.29, -.02, .50), (k*.29, -.02, .64)], .012, GUN, 6); box(s, (k*.29, .03, .655), (.055, .26, .03), PAINT, BLK, .01)
    s.mat(M())
def terminal(s, x, y, z, scr, c=BEIGE):
    """chunky desk terminal, screen facing -y"""
    box(s, (x, y+.02, z+.02), (.30, .26, .04), PAINT, shade(c, .7), .01); box(s, (x, y, z+.215), (.44, .20, .35), PAINT, c, .02); box(s, (x, y+.17, z+.215), (.34, .18, .27), PAINT, shade(c, .9), .03); display(s, scr, (x, y-.10, z+.235), F_S, UP, .34, .25, 0, .014); [box(s, (x+.10+i*.035, y-.103, z+.066), (.02, .008, .014), (GREEN, WHITE, RED)[i] if i < 2 else PAINT, GUN) for i in range(3)]; [box(s, (x, y+.262, z+.14+i*.035), (.24, .004, .012), PAINT, BLK) for i in range(5)]
    box(s, (x, y-.30, z+.016), (.42, .16, .028), PAINT, c, .008); keys(s, V((x-.05, y-.30, z+.030)), EAST, NORTH, .28, .12, 9, 4, .04, False, (PAPER, PAPER, shade(BEIGE, .7))); keys(s, V((x+.15, y-.30, z+.030)), EAST, NORTH, .08, .12, 3, 4, .15, False, (PAPER, PAPER, BURNT))
def phone(s, x, y, z, a, c):
    turned(s, x, y, a, z); extrude(s, [(-.09, -.09, 0), (-.09, .09, 0), (-.09, .09, .075), (-.09, -.09, .03)][::-1], (.18, 0, 0), PAINT, c); keys(s, V((.025, -.005, .055)), EAST, V((0, .97, .24)), .09, .11, 3, 4, .05, False, (PAPER, PAPER, PAPER)); box(s, (-.055, 0, .083), (.04, .20, .025), PAINT, shade(c, .8), .008); [box(s, (-.055, q*.082, .068), (.045, .045, .035), PAINT, shade(c, .8), .008) for q in (-1, 1)]; s.mat(M())
def tray(s, x, y, z, a, k):
    turned(s, x, y, a, z)
    for q in (0, .075): box(s, (0, 0, q+.006), (.25, .33, .008), PAINT, GUN); [box(s, (e*.125, 0, q+.022), (.006, .33, .036), PAINT, GUN) for e in (-1, 1)]; box(s, (0, 0, q+.022), (.21, .295, .022*k.uniform(.5, 1.4)), PAINT, PAPER)
    [cyl(s, (e*.12, f*.15, 0), (e*.12, f*.15, .09), .005, None, 5, PAINT, GUN) for e in (-1, 1) for f in (-1, 1)]; s.mat(M())
def alamp(s, x, y, z, a, c):
    """jointed desk lamp"""
    turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .025), .075, None, 16, PAINT, c); tube(s, [(0, 0, .02), (0, .10, .26), (0, -.09, .43)], .008, GUN, 6); [cyl(s, (-.015, p, q), (.015, p, q), .014, None, 8, PAINT, c) for p, q in ((.10, .26), (-.09, .43))]; bell(s, (0, -.08, .455), (0, -.145, .345), .03, .075, 14, PAINT, c, WHT); cyl(s, (0, -.125, .378), (0, -.128, .373), .045, None, 10, BAY, OFF); s.mat(M())
def nameplate(s, x, y, z, n): extrude(s, [(x-.11, y-.022, z), (x-.11, y+.022, z), (x-.11, y, z+.05)][::-1], (.22, 0, 0), PAINT, WALNUT); u = V((0, .022, .05)).normalized(); text(s, n, .030, V((x, y-.0125, z+.024)), EAST, u, PAINT, BRASS, 1)
SCR = ('budget', 'mail', 'cards', 'log')
def desk(s, col, x, y, a, i):
    k = random.Random(i+2); turned(s, x, y, a); T = .74; old = s.M; box(s, (0, 0, T-.018), (1.44, .72, .036), PAINT, OAK, .008); box(s, (0, 0, T-.045), (1.40, .68, .02), PAINT, GRAPH)
    box(s, (.50, .0, .345), (.40, .64, .57), PAINT, FILE, .01); [box(s, (.50, -.326, .16+q*.19), (.37, .014, .175), PAINT, shade(FILE, 1.2), .004) or box(s, (.50, -.338, .20+q*.19), (.12, .012, .016), PAINT, BRASS) for q in range(3)]; [box(s, (-.66, e*.30, .36), (.05, .05, .72), PAINT, GRAPH) for e in (-1, 1)]; box(s, (-.08, .335, .50), (1.16, .015, .40), PAINT, shade(WALNUT, 1.1)); cbox(col, (-.72, -.36, 0), (.72, .36, T), s.M)
    terminal_at(s, old, -.16, .14, T, SCR[i]); local(s, old, phone, .30, .14, T, -.15, (BURNT, GRAPH, MUST, PETROL)[i]); local(s, old, tray, .55, .12, T, 0, k); local(s, old, alamp, -.58, .20, T, -.4, (BURNT, MUST, GRAPH, BURNT)[i]); s.mat(old)
    cyl(s, (.36, -.10, T), (.36, -.10, T+.09), .035, None, 10, PAINT, GRAPH); [cyl(s, (.36+.012*q, -.10, T+.05), (.36+.030*q, -.10+.02*(q % 2), T+.155), .004, None, 5, PAINT, (BURNT, COLD_, YEL)[q]) for q in range(3)]; box(s, (-.16, -.16, T+.001), (.62, .36, .004), CLOTH, GRAPH); s.mat(M())
COLD_ = (.08, .24, .50)
def local(s, old, f, x, y, z, a, *r):
    """places a helper that sets its own matrix inside another frame"""
    n = len(s.v); s.mat(M()); f(s, x, y, z, a, *r); s.v[n:] = [old @ p for p in s.v[n:]]; s.mat(old)
def terminal_at(s, old, x, y, z, scr): s.mat(old); terminal(s, x, y, z, scr)
def pod(s, col):
    """low felt screen down the middle of the four desks, planter on top"""
    box(s, (-4.49, .73, .98), (2.92, .05, .46), CLOTH, BURNT, .01); box(s, (-4.49, .73, 1.22), (2.96, .10, .03), PAINT, OAK, .008); box(s, (-4.49, .73, .73), (2.92, .03, .06), PAINT, GRAPH); k = random.Random(1); cbox(col, (-5.95, .70, .7), (-3.03, .76, 1.23))
    for i, (x, y, a) in enumerate(DESKS):
        q = -1 if a == 0 else 1; [s.face([(p-e*.055, Y_, z-.055), (p+e*.055, Y_, z-.055), (p+e*.055, Y_, z+.055), (p-e*.055, Y_, z+.055)], PAINT, k.choice(STICK+(PAPER,))) for e in [-q] for p, z, Y_ in [(x+k.uniform(-.62, -.42) if n % 2 else x+k.uniform(.32, .62), k.uniform(1.02, 1.12), .73+q*(.0265+.0015*n)) for n in range(4)]]
        swivel(s, col, x-.10*(1 if a == 0 else -1), y-.92 if a == 0 else y+.80, a+(.25, -.35, .15, -.2)[i], (BURNT, PETROL2, MUST, PETROL2)[i])
    [nameplate_top(s, x, n, q) for x, n, q in ((-5.22, 'DACE', -1), (-3.76, 'IRIS', -1), (-5.22, 'TOMAS', 1), (-3.76, 'YUN', 1))]
PETROL2 = (.10, .30, .36)
def nameplate_top(s, x, n, q): y = .73+q*.052; box(s, (x, y, 1.165), (.26, .006, .05), PAINT, BRASS); text(s, n, .036, (x, y+q*.0035, 1.165), F_S if q < 0 else F_N, UP, PAINT, BLK, 1)
def files(s, col):
    a, w = -6.98, .47
    for i in range(3):
        x = a+(i+.5)*w; f = WALL_Y+.56; solid(s, col, (x-w/2+.005, WALL_Y, 0), (x+w/2-.005, f, 1.36), PAINT, FILE, .01)
        for q in range(4): z = .20+q*.32; box(s, (x, f+.008, z), (w-.04, .018, .30), PAINT, shade(FILE, 1.18), .005); box(s, (x, f+.026, z+.04), (.13, .02, .02), PAINT, BRASS); box(s, (x, f+.018, z+.095), (.13, .004, .045), PAINT, PAPER); text(s, (('A-D', 'E-K', 'L-R', 'S-Z'), ('CREW', 'PAY', 'LEAVE', 'CAT'), ('LOST', 'FOUND', 'LOST 2', 'WHY'))[i][3-q], .030, (x, f+.0205, z+.095), F_N, UP, PAINT, BLK, 1)
    k = random.Random(6); pile(s, -6.72, WALL_Y+.28, 1.365, 9, k); [box(s, (-6.28+i*.075, WALL_Y+.22, 1.36+.15), (.066, .26, .30), PAINT, (BURNT, PETROL2, MUST, GRAPH)[i % 4]) or box(s, (-6.28+i*.075, WALL_Y+.352, 1.36+.19), (.045, .004, .10), PAINT, PAPER) for i in range(8)]
def printer(s, col):
    """copier with its lid, trays and a light under the glass"""
    x, f = PRN, WALL_Y+.62; solid(s, col, (x-.42, WALL_Y+.02, .05), (x+.42, f, .98), PAINT, BEIGE, .02); [box(s, (x, f+.008, .20+q*.17), (.70, .02, .15), PAINT, shade(BEIGE, .85), .005) or box(s, (x, f+.024, .24+q*.17), (.20, .02, .02), PAINT, GRAPH) for q in range(3)]; box(s, (x-.05, f+.002, .80), (.52, .010, .10), PAINT, BLK); box(s, (x-.05, f+.10, .765), (.46, .22, .012), PAINT, shade(BEIGE, .7)); [sheet(s, x-.05+q*.006, f+.10, .775+q*.003, 1.571+q*.05) for q in range(3)]
    box(s, (x-.06, WALL_Y+.32, .990), (.62, .46, .012), STRIP); box(s, (x-.06, WALL_Y+.33, 1.045), (.66, .52, .06), PAINT, shade(BEIGE, 1.08), .012); obox(s, V((x+.33, f-.12, 1.0)), WEST, V((0, -.92, .38)), V((0, .38, .92)), .085, .10, .03, PAINT, GRAPH, .005); keys(s, V((x+.33, f-.12, 1.0))+V((0, .38, .92))*.031, WEST, V((0, -.92, .38)), .13, .14, 3, 4, .4, False)
    box(s, (x, WALL_Y+.012, 1.62), (.62, .02, .30), PAINT, PAPER); text(s, 'JAMMED', .105, W(x, 1.68, .0225), F_N, UP, PAINT, BURNT, 1); text(s, 'AGAIN', .075, W(x, 1.555, .0225), F_N, UP, PAINT, GRAPH, 1); clock(s, x, 2.38, 'SHIP TIME', 9, 50)
def coffee(s, col):
    a, b = -4.12, -2.62; f = WALL_Y+.52; m = (a+b)/2; solid(s, col, (a, WALL_Y, 0), (b, f, .90), PAINT, shade(WALNUT, 1.2)); box(s, (m, WALL_Y+.27, .915), (b-a+.03, .56, .035), PAINT, PAPER, .008); [box(s, (a+(i+.5)*.5, f+.008, .46), (.47, .016, .80), PAINT, (BURNT, OAK, OAK)[i]) or box(s, (a+(i+.5)*.5+.17, f+.026, .74), (.02, .02, .12), PAINT, BRASS) for i in range(3)]
    x = -3.80; box(s, (x, WALL_Y+.24, 1.15), (.36, .32, .44), PAINT, GRAPH, .03); box(s, (x, WALL_Y+.41, 1.02), (.24, .02, .16), PAINT, BLK); mug(s, x, WALL_Y+.43, .935, WHT); display(s, 'drinks', (x, WALL_Y+.40, 1.25), F_N, UP, .20, .16, 0, .01); cyl(s, (x, WALL_Y+.24, 1.37), (x, WALL_Y+.24, 1.52), .09, .11, 14, GLASS); cyl(s, (x, WALL_Y+.24, 1.372), (x, WALL_Y+.24, 1.46), .085, .10, 14, PAINT, (.10, .05, .02))
    [mug(s, -3.42+(i % 3)*.12, WALL_Y+.18+(i//3)*.14, .933, c) for i, c in enumerate((WHT, BURNT, MUST, PETROL2, WHT))]; cyl(s, (-2.92, WALL_Y+.24, .933), (-2.92, WALL_Y+.24, 1.09), .075, .08, 16, PAINT, MUST); cyl(s, (-2.92, WALL_Y+.24, 1.09), (-2.92, WALL_Y+.24, 1.11), .085, None, 16, PAINT, WALNUT); text(s, 'BISCUITS', .032, (-2.92, WALL_Y+.3205, 1.01), F_N, UP, PAINT, BLK, 1)
    # notice board
    x, z = -3.38, 1.92; box(s, W(x, z, .015), (1.34, .03, .70), PAINT, WALNUT); box(s, W(x, z, .032), (1.26, .008, .62), CLOTH, (.42, .27, .14)); k = random.Random(9)
    for i in range(12): px, pz = x-.50+(i % 4)*.33+k.uniform(-.04, .04), z+.20-(i//4)*.20+k.uniform(-.02, .02); w, h = k.uniform(.07, .12), k.uniform(.06, .085); q = V((px, WALL_Y+.038+i*.0004, pz)); s.face([q+EAST*w-UP*h, q-EAST*w-UP*h, q-EAST*w+UP*h, q+EAST*w+UP*h], PAINT, k.choice(STICK+(PAPER, PAPER, PAPER))); cyl(s, q+UP*h*.8, q+UP*h*.8+NORTH*.012, .008, None, 6, PAINT, BURNT)
def plans(s, col):
    """end wall: work plan on a wide screen over low cabinets"""
    x = -HX+.05; display(s, 'plan', (x, .55, 1.86), F_E, UP, 2.60, 1.30, 14, .04); solid(s, col, (x, -1.0, 0), (x+.40, 2.1, .72), PAINT, shade(WALNUT, 1.2)); box(s, (x+.21, .55, .735), (.44, 3.14, .03), PAINT, OAK, .008); [box(s, (x+.408, -1.0+(i+.5)*.62, .37), (.016, .59, .62), PAINT, OAK if i % 2 else shade(OAK, .85)) or box(s, (x+.424, -1.0+(i+.5)*.62+.2, .55), (.02, .10, .02), PAINT, BRASS) for i in range(5)]
    k = random.Random(5); y = -.90
    for i in range(12): t = k.uniform(.03, .06); h = k.uniform(.22, .30); box(s, (x+.18, y+t/2, .75+h/2), (.22, t-.003, h), PAINT, k.choice((BURNT, PETROL2, MUST, GRAPH, PAPER, WALNUT))); y += t
    plant(s, x+.20, .0, .75, .34, k); [box(s, (x+.20, 1.55, .75+.05+i*.10), (.26-.02*i, .34, .095), PAINT, CARD) for i in range(2)]
def meeting(s, col):
    x, y = TABLE; cyl(s, (x, y, .70), (x, y, .735), .56, None, 36, PAINT, OAK); cyl(s, (x, y, .69), (x, y, .70), .53, .56, 36, PAINT, GRAPH); cyl(s, (x, y, .03), (x, y, .69), .05, None, 14, PAINT, GUN); cyl(s, (x, y, 0), (x, y, .03), .32, .30, 24, PAINT, GRAPH); cbox(col, (x-.40, y-.40, 0), (x+.40, y+.40, .74))
    for i, c in enumerate((BURNT, PETROL2, MUST)): a = -2.45+i*1.52; X, Y = x+.80*math.cos(a), y+.80*math.sin(a); shellchair(s, col, X, Y, a+math.pi/2, c)
    cyl(s, (x, y, 2.10), (x, y, 3.32), .008, None, 6, PAINT, BLK, False); bell(s, (x, y, 2.16), (x, y, 1.95), .06, .30, 28, PAINT, BURNT, WHT); cyl(s, (x, y, 1.985), (x, y, 2.0), .16, None, 18, BAY, OFF)
def shellchair(s, col, x, y, a, c):
    """moulded chair facing +y before turning"""
    cbox(col, (x-.18, y-.18, 0), (x+.18, y+.18, .46)); turned(s, x, y, a); [tube(s, [(e*.15, f*.13, .43), (e*.20, f*.20, 0)], .011, OAK, 6) for e in (-1, 1) for f in (-1, 1)]
    f = lambda u, v: V(((u-.5)*(.44-.10*max(0, v-.5)), .20-.46*min(1, v*1.75)-.05*max(0, v-.57), .455+.05*(2*u-1)**2-.02*math.sin(math.pi*min(1, v*1.75))+.80*max(0, v-.50)**1.25)); surf(s, lambda u, v: f(1-u, v), 8, 10, PAINT, c); surf(s, lambda u, v: f(u, v)-V((0, .012 if v > .55 else 0, .012)), 8, 10, PAINT, shade(c, .8)); s.mat(M())
def glazing(s, col):
    """glass wall of the inner office, opening by the corridor wall"""
    x, y0, y1, d0, d1, h = GX, WALL_Y, Y1, -2.15, -1.10, 2.30
    for y in (d0, d1, .22, 1.55): box(s, (x, y, 1.49), (.07, .06, 2.98), PAINT, WALNUT)
    box(s, (x, (y0+y1)/2, h), (.07, y1-y0, .06), PAINT, WALNUT); box(s, (x, (d1+y1)/2, .45), (.06, y1-d1, .90), PAINT, WALNUT); [box(s, (x+k*.034, (d1+y1)/2+(q-1)*1.33, .46), (.012, 1.20, .66), PAINT, shade(WALNUT, 1.4)) for k in (-1, 1) for q in range(3)]; box(s, (x, (d1+y1)/2, .91), (.09, y1-d1, .03), PAINT, OAK); box(s, (x, (y0+d0)/2, 1.15), (.06, d0-y0, 2.3), PAINT, WALNUT)
    for a, b in ((d1+.03, .19), (.25, 1.52), (1.58, y1)): pane(s, x, a, b, .925, h-.03)
    for a, b in ((y0, d1-.03), (d1+.03, 1.52), (1.58, y1)): pane(s, x, a, b, h+.03, 2.97)
    cbox(col, (x-.04, d1-.03, 0), (x+.04, y1, 2.98)); cbox(col, (x-.04, y0, 0), (x+.04, d0+.03, 2.98)); cbox(col, (x-.04, y0, h-.03), (x+.04, y1, 2.98))
    text(s, 'HEAD OF SECTION', .085, (x-.008, .86, 1.95), F_W, UP, PAINT, BRASS, 1); text(s, 'KNOCK FIRST', .055, (x-.008, .86, 1.82), F_W, UP, PAINT, PAPER, 1); [s.face([(x-.007, .30+q*.08, 1.32+e), (x-.007, .30+q*.08, 1.34+e), (x-.007, .36+q*.08, 1.34+e), (x-.007, .36+q*.08, 1.32+e)], PAINT, BRASS) for q in range(15) for e in (0, .05)]
def boss(s, col):
    x, y = BOSS; turned(s, x, y, math.pi/2); T = .76; box(s, (0, 0, T-.03), (1.95, .86, .06), PAINT, shade(WALNUT, 1.3), .012); [box(s, (k*.72, 0, .35), (.44, .76, .70), PAINT, WALNUT, .01) for k in (-1, 1)]; [box(s, (k*.72, -.386, .16+q*.22), (.40, .014, .20), PAINT, shade(WALNUT, 1.5)) or box(s, (k*.72, -.40, .20+q*.22), (.12, .014, .016), PAINT, BRASS) for k in (-1, 1) for q in range(3)]; box(s, (0, .30, .40), (1.0, .03, .60), PAINT, shade(WALNUT, 1.2)); box(s, (0, .385, .36), (1.84, .008, .5), PAINT, shade(WALNUT, 1.5)); cbox(col, (-.98, -.43, 0), (.98, .43, T), s.M); old = s.M
    box(s, (-.05, -.18, T+.002), (.72, .44, .005), CLOTH, PETROL); terminal_at(s, old, .52, .16, T, 'mail'); local(s, old, phone, -.52, -.05, T, .2, GRAPH); local(s, old, tray, -.80, .10, T, 0, random.Random(3)); s.mat(old); box(s, (0, .30, T+.03), (.34, .05, .06), PAINT, BRASS, .006); s.mat(M())
    o = V((x-.30-.0265, y, T+.03)); text(s, 'V. ALDOUS', .034, o, F_W, UP, PAINT, BLK, 1); lamp(s, x-.02, y-.62, T, .46, MUST, BRASS, .13)
    swivel(s, col, x+.86, y+.0, math.pi/2+.25, (.30, .10, .04), True); [shellchair(s, col, 3.72, y+q, -math.pi/2+e, PETROL2) for q, e in ((-.48, .15), (.48, -.15))]
    sofa(s, col, 4.75, 2.42, math.pi, 2, BURNT); pillow(s, 4.10, 2.50, .43, math.pi+.3, MUST); s.mat(M())
def shelves(s, col):
    """end wall: books, a ship in a case and a safe"""
    x0, x1 = HX-.43, HX-.05; y0, y1 = -2.0, 1.75; k = random.Random(31); cbox(col, (x0, y0, 0), (x1, y1, 2.5)); n = 4; w = (y1-y0)/n
    box(s, (x1-.012, (y0+y1)/2, 1.25), (.02, y1-y0, 2.46), PAINT, shade(WALNUT, .8)); [box(s, ((x0+x1)/2, y0+i*w, 1.25), (x1-x0, .04, 2.5), PAINT, WALNUT) for i in range(n+1)]; Z = (.08, .56, 1.04, 1.52, 2.0, 2.48); [box(s, ((x0+x1)/2+.006, (y0+y1)/2, z), (x1-x0-.012, y1-y0-.05, .035), PAINT, WALNUT) for z in Z]
    for i in range(n):
        for j in range(5):
            a, z = y0+i*w+.04, Z[j]+.0175; b = a+w-.08; m = (a+b)/2; X = x0+.17
            if (i, j) in ((1, 2), (2, 2)): continue
            if (i, j) == (0, 1):
                box(s, (x0+.18, m, z+.19), (.32, .50, .37), PAINT, (.10, .13, .12), .01); cyl(s, (x0+.02, m, z+.20), (x0-.01, m, z+.20), .07, .06, 20, PAINT, STEEL); [obox(s, V((x0-.012, m, z+.20))+(NORTH*math.cos(t)+UP*math.sin(t))*.05, NORTH*math.cos(t)+UP*math.sin(t), NORTH*math.sin(t)-UP*math.cos(t), WEST, .05, .008, .012, PAINT, STEEL) for t in (.5, 2.6, 4.7)]; continue
            if (i+j) % 4 == 3: plant(s, X, m, z, .26, k); continue
            y = a+k.uniform(0, .05)
            while y < b-.10-(.25 if (i+j) % 3 == 0 else 0): t, h = k.uniform(.022, .055), k.uniform(.24, .37); box(s, (X, y+t/2, z+h/2), (.23, t-.003, h), PAINT, k.choice(((.42, .10, .05), PETROL2, (.52, .40, .14), (.12, .22, .14), PAPER, GRAPH, WALNUT, (.30, .08, .12)))); y += t
            if (i+j) % 3 == 0: [box(s, (X, b-.13, z+.02+q*.04), (.20, .24-.02*q, .036), PAINT, (BURNT, PETROL2, PAPER)[q]) for q in range(3)]
    # the ship herself, in a lit case two bays wide
    a, b = y0+w+.04, y0+3*w-.04; z = Z[2]+.0175; m = (a+b)/2; box(s, (x0+.17, m, Z[3]-.03), (.10, b-a-.1, .012), BAY); box(s, (x0+.17, m, z+.03), (.22, .8, .05), PAINT, BLK, .005); X = x0+.17; q = z+.22; [cyl(s, (X, m+e, z+.05), (X, m+e, q), .006, None, 6, PAINT, BRASS) for e in (-.3, .3)]
    c = (.62, .63, .62); box(s, (X, m-.05, q), (.10, .86, .05), PAINT, c, .02); box(s, (X, m+.45, q), (.06, .22, .035), PAINT, c, .012); box(s, (X, m+.16, q+.045), (.05, .22, .05), PAINT, shade(c, .85), .012); box(s, (X, m-.38, q), (.16, .20, .085), PAINT, shade(c, .8), .02); [cyl(s, (X+e, m-.48, q), (X+e, m-.52, q), .025, .032, 12, PAINT, GUN) for e in (-.045, .045)]; [cyl(s, (X+e, m-.521, q), (X+e, m-.523, q), .022, None, 12, STRIP) for e in (-.045, .045)]; box(s, (X, m-.05, q-.04), (.05, .5, .035), PAINT, shade(c, .7), .01); text(s, 'PERIHELION', .035, (X-.111, m, z+.03), F_W, UP, PAINT, BRASS, 1)
def sideboard(s, col):
    a, b = 3.75, 6.25; f = WALL_Y+.44; m = (a+b)/2; solid(s, col, (a, WALL_Y, .10), (b, f, .74), PAINT, shade(WALNUT, 1.3)); box(s, (m, WALL_Y+.23, .755), (b-a+.04, .48, .03), PAINT, OAK, .006); [box(s, (a+(i+.5)*.625, f+.008, .42), (.60, .016, .58), PAINT, shade(WALNUT, 1.55 if i % 2 else 1.35)) or cyl(s, (a+(i+.5)*.625+.22, f+.016, .42), (a+(i+.5)*.625+.22, f+.035, .42), .018, None, 10, PAINT, BRASS) for i in range(4)]; [cyl(s, (x, y, 0), (x, y, .10), .018, .024, 8, PAINT, BRASS) for x in (a+.1, b-.1) for y in (WALL_Y+.08, f-.06)]
    x = 5.55; y = WALL_Y+.24; cyl(s, (x, y, .77), (x, y, .80), .13, .12, 24, PAINT, WALNUT); cyl(s, (x, y, .80), (x, y, 1.12), .010, None, 8, PAINT, BRASS); blob(s, (x, y, 1.12), (.055, .055, .055), PAINT, YEL, 1, 14)                       # orrery; its arms are in SPIN
    bottle(s, 4.15, WALL_Y+.20, .77, .30, .05, (.30, .13, .03), BRASS); [cyl(s, (4.32+i*.10, WALL_Y+.22, .77), (4.32+i*.10, WALL_Y+.22, .86), .032, .036, 10, GLASS) for i in range(3)]
    [(box(s, W(x_, 1.72, .02), (w_, .04, h_), PAINT, BRASS, .008), box(s, W(x_, 1.72, .042), (w_-.07, .006, h_-.07), PAINT, c0)) for x_, w_, h_, c0 in ((4.45, .95, .70, (.05, .08, .16)), (5.75, .70, .80, (.42, .30, .20)))]
    o = W(4.45, 1.72, .046); [disc(s, o+EAST*p+UP*q+NORTH*(.0005*i), WEST, UP, r, PAINT, c) for i, (p, q, r, c) in enumerate(((.16, -.05, .20, BURNT), (.20, -.02, .15, MUST), (-.26, .16, .05, PAPER)))]; k = random.Random(2); [disc(s, o+EAST*k.uniform(-.40, .40)+UP*k.uniform(-.28, .28), WEST, UP, .005, PAINT, WHT, 5) for _ in range(28)]
    o = W(5.75, 1.72, .046); disc(s, o+UP*-.18, WEST, UP, .22, PAINT, GRAPH, 24, 0, math.pi); disc(s, o+UP*.06+NORTH*.001, WEST, UP, .105, PAINT, (.58, .38, .26), 20); disc(s, o+UP*.09+NORTH*.0015, WEST, UP, .112, PAINT, (.35, .33, .31), 20, .25, math.pi-.25); [disc(s, o+UP*.06+EAST*e*.038+NORTH*.002, WEST, UP, .012, PAINT, BLK, 8) for e in (-1, 1)]; box(s, o+UP*.012, (.06, .002, .010), PAINT, BLK); text(s, 'FOUNDER', .035, o-UP*.33+NORTH*.002, F_N, UP, PAINT, PAPER, 1)
def post(s):
    """tube post: clear pipe on the corridor wall from the copier to the inner office"""
    y, z = WALL_Y+.14, 2.80; a, b = -5.38, 3.42; P = [V((a, y, 1.75)), V((a, y, z)), V((b, y, z)), V((b, y, 1.55))]
    for p, q in zip(P, P[1:]): cyl(s, p, q, .055, None, 14, GLASS, OFF, False)
    for p in P[1:3]: blob(s, p, (.075, .075, .075), PAINT, BRASS, 1, 12)
    [cyl(s, (x-.02, y, z), (x+.02, y, z), .064, None, 14, PAINT, BRASS) or box(s, (x, WALL_Y+.05, z), (.03, .10, .03), PAINT, BRASS) for x in [a+.7+i*1.05 for i in range(8)]]; [cyl(s, (x, y, z_-.02), (x, y, z_+.02), .064, None, 14, PAINT, BRASS) for x in (a, b) for z_ in (2.45, 2.10)]
    for x, z_, t in ((a, 1.62, 'POST'), (b, 1.42, 'POST')): box(s, (x, y-.02, z_), (.22, .22, .30), PAINT, BURNT, .02); box(s, (x, y+.092, z_), (.12, .010, .16), PAINT, BLK); cyl(s, (x, y+.05, z_-.07), (x, y+.05, z_+.02), .040, None, 12, PAINT, BRASS); text(s, t, .045, (x, y+.0915, z_+.115), F_N, UP, PAINT, WHT, 1)
    cyl(s, (.30, y, z), (.50, y, z), .042, None, 12, PAINT, BRASS); [cyl(s, (x, y, z), (x+.02, y, z), .050, None, 12, CLOTH, BURNT) for x in (.29, .49)]
def pots(s, col):
    k = random.Random(17)
    for x, y, h in ((-2.45, 2.55, 1.15), (2.55, 2.52, 1.0), (-6.6, 2.52, .95)): cyl(s, (x, y, 0), (x, y, .34), .15, .20, 18, PAINT, (BURNT, MUST, PAPER)[int(h*10) % 3]); cyl(s, (x, y, .32), (x, y, .335), .185, None, 16, CLOTH, (.05, .03, .02)); [plant(s, x+k.uniform(-.05, .05), y+k.uniform(-.05, .05), .20, h*f, k) for f in (1, .75)]; cbox(col, (x-.17, y-.17, 0), (x+.17, y+.17, .8))

# ================================================================== PARTS THAT MOVE
def hand(s): box(s, (0, 0, .045), (.005, .002, .150), PAINT, BURNT); cyl(s, (0, -.002, 0), (0, .004, 0), .008, None, 8, PAINT, BURNT)
def fanblades(s):
    cyl(s, (0, -.03, 0), (0, .03, 0), .028, None, 12, PAINT, BRASS)
    for i in range(4): s.mat(M.Rotation(i*math.pi/2, 4, 'Y') @ M.Rotation(.5, 4, 'Z')); box(s, (0, 0, .070), (.062, .005, .095), PAINT, BRASS, .001)
    s.mat(M())
def arm(r, z, size, c, moon=False):
    def f(s): tube(s, [(0, 0, 0), (r, 0, 0), (r, 0, z)], .004, BRASS, 6); cyl(s, (0, 0, -.008), (0, 0, .008), .015, None, 10, PAINT, BRASS); blob(s, (r, 0, z), (size,)*3, PAINT, c, 1, 12); moon and ring(s, (r, 0, z), EAST, V((0, .95, .3)), size*1.7, .003, BRASS, 16)
    return f
def bird(s):
    """drinking bird, from its pivot"""
    cyl(s, (0, 0, -.075), (0, 0, .07), .006, None, 8, GLASS); blob(s, (0, 0, -.085), (.022, .022, .026), PAINT, BURNT, 1, 10); blob(s, (0, 0, .085), (.020, .020, .020), CLOTH, BURNT, 1, 10); cyl(s, (0, -.015, .085), (0, -.05, .078), .007, .002, 6, PAINT, YEL); cyl(s, (0, 0, .10), (0, 0, .103), .026, None, 12, PAINT, BLK); cyl(s, (0, 0, .103), (0, 0, .135), .016, None, 12, PAINT, BLK)
OY = WALL_Y+.24
SPIN = [('Spin_Z_1_SecondHand', hand, (PRN, WALL_Y+.056, 2.38)), ('Spin_Z_90_DeskFan', fanblades, (FANAT[0], FANAT[1]-.02, FANAT[2]+.09)), ('Spin_Y_9_Planet1', arm(.13, .06, .020, (.55, .52, .48)), (5.55, OY, 1.06)), ('Spin_Y_5_Planet2', arm(.20, .08, .032, COLD_), (5.55, OY, 1.03)), ('Spin_Y_2_Planet3', arm(.29, .11, .042, BURNT, True), (5.55, OY, 1.00)), ('Swing_X_22_45_Bird', bird, (4.86, -.02, .90))]

# ================================================================== SETTINGS
def carton(s, x, y, z, a, w, d, h, t='', open_=False):
    turned(s, x, y, a, z)
    if open_:
        for k in (-1, 1): box(s, (k*(w/2-.004), 0, h/2), (.008, d, h), PAINT, CARD); box(s, (0, k*(d/2-.004), h/2), (w, .008, h), PAINT, CARD); obox(s, V((k*(w/2+.05), 0, h-.03)), NORTH*-k, V((k*.82, 0, -.57)), V((k*.57, 0, .82)), d/2, .07, .006, PAINT, shade(CARD, 1.15))
        box(s, (0, 0, .01), (w-.02, d-.02, .02), PAINT, shade(CARD, .7))
    else: box(s, (0, 0, h/2), (w, d, h), PAINT, CARD); box(s, (0, 0, h+.0015), (w+.002, .05, .003), PAINT, shade(CARD, 1.4))
    t and text(s, t, .065, (0, -d/2-.0015, h*.5), F_S, UP, PAINT, BLK, 1); s.mat(M())
def stand(s):
    x, y, z = FANAT; cyl(s, (x, y, z-.10), (x, y, z-.085), .06, None, 14, PAINT, GRAPH); cyl(s, (x, y+.03, z-.09), (x, y+.03, z+.09), .010, None, 8, PAINT, BRASS); cyl(s, (x, y+.01, z+.09), (x, y+.075, z+.09), .035, None, 12, PAINT, GRAPH); [ring(s, (x, y-.02+e, z+.09), EAST, UP, r, .003, BRASS, 18) for e, r in ((-.045, .13), (.03, .13), (-.05, .06))]; [tube(s, [V((x, y-.07, z+.09))+(EAST*math.cos(t)+UP*math.sin(t))*.02, V((x, y-.065, z+.09))+(EAST*math.cos(t)+UP*math.sin(t))*.13, V((x, y+.01, z+.09))+(EAST*math.cos(t)+UP*math.sin(t))*.13], .002, BRASS, 4) for t in [i*.5236 for i in range(12)]]
    # stand and glass of the drinking bird on the big desk
    x, y, z = 4.86, -.02, .76; [tube(s, [(x+k*.028, y+.02, z), (x+k*.028, y, z+.14)], .004, BRASS, 6) for k in (-1, 1)]; box(s, (x, y+.01, z+.004), (.09, .10, .008), PAINT, BRASS); cyl(s, (x, y-.105, z), (x, y-.105, z+.115), .026, .03, 12, GLASS); cyl(s, (x, y-.105, z+.002), (x, y-.105, z+.09), .024, .027, 12, WATER, OFF)
def balloon(s, x, y, z, c, to): blob(s, (x, y, z), (.135, .135, .165), PAINT, c, 1, 14); tube(s, [(x, y, z-.16), ((x+to[0])/2+.03, (y+to[1])/2, (z+to[2])/2), to], .003, WHT, 4)
def setting(s, kind):
    k = random.Random('off'+kind); T = .74; bx, by = BOSS
    if kind == 'A':
        for i, (x, y, a) in enumerate(DESKS): q = 1 if a == 0 else -1; mug(s, x+q*.12, y-q*.10+.0, T, (WHT, BURNT, MUST, PETROL2)[i]); [sheet(s, x-q*.50+k.uniform(-.04, .04), y-q*.12+k.uniform(-.03, .03), T+.001+j*.002, a+k.uniform(-.3, .3)) for j in range(3)]
        x, y = TABLE; [sheet(s, x+.30*math.cos(t), y+.30*math.sin(t), .736+.0012*i, t+1.57+k.uniform(-.3, .3)) for i, t in enumerate((-2.4, -1.2, .7, 1.9))]; mug(s, x+.05, y+.05, .735, WHT); mug(s, x-.38, y+.12, .735, MUST); board(s, x+.12, y-.32, .737, .4)
        cat(s, 5.15, 2.36, .432); jacket(s, 2.42, WALL_Y+.04, 1.75, PETROL2, k); [sheet(s, bx+.12, by-.05+.03*i, .764+.001*i, 1.571+.15*i) for i in range(2)]; mug(s, bx+.05, by+.36, .76, BURNT); board(s, bx-.18, by-.30, .762, 1.7); box(s, (-2.98, -.72, .19), (.34, .10, .28), PAINT, (.30, .10, .04), .015); tube(s, [(-3.05, -.72, .33), (-3.05, -.72, .38), (-2.91, -.72, .38), (-2.91, -.72, .33)], .008, (.30, .10, .04), 6)
    elif kind == 'B':
        for i, (x, y, a) in enumerate(DESKS): q = 1 if a == 0 else -1; pile(s, x-q*.52, y-q*.13, T, (26, 14, 34, 18)[i], k, .025); [mug(s, x+q*(.08+j*.10), y-q*(.06+.08*(j % 2)), T, k.choice((WHT, MUST, BURNT))) for j in range(1+i % 3)]; [sheet(s, x+q*k.uniform(-.3, .2), y-q*.26, T+.004+j*.002, a+k.uniform(-.5, .5)) for j in range(2)]
        for X, Y, n in ((-6.25, -.6, 48), (-6.05, -.95, 30), (-2.75, .55, 62), (-2.62, .95, 40), (-3.0, 2.55, 36), (1.98, 2.55, 44)): pile(s, X, Y, .006, n, k, .02)
        [sheet(s, k.uniform(-6.2, 2.4), k.uniform(-1.9, -.7) if j % 3 else k.uniform(.1, 1.0)-1.0, .007+.0012*j, k.uniform(0, 6)) for j in range(22)]
        x, y = TABLE; [box(s, (x-.12+.01*i, y+.05-.01*i, .735+.02+i*.04), (.36, .36, .036), PAINT, (CARD, PAPER)[i % 2]) for i in range(3)]; turned(s, x+.28, y-.22, .4, .735); box(s, (0, 0, .012), (.32, .32, .018), PAINT, CARD); cyl(s, (0, 0, .021), (0, 0, .034), .14, None, 20, PAINT, (.72, .46, .16)); cyl(s, (0, 0, .034), (0, 0, .037), .122, None, 20, PAINT, (.62, .12, .04)); [cyl(s, (.075*math.cos(t), .075*math.sin(t), .037), (.075*math.cos(t), .075*math.sin(t), .040), .018, None, 8, PAINT, (.85, .74, .48)) for t in (0, 1.2, 2.4, 3.6, 5)]; s.mat(M())
        cat(s, -3.92, .22, T+.034); ymat(s, 1.35, -1.0, .35, PETROL2); turned(s, 1.35, -1.0, .35); box(s, (0, -.12, .055), (.56, 1.35, .08), CLOTH, BURNT, .035); box(s, (0, .38, .100), (.52, .30, .02), CLOTH, MUST, .008); s.mat(M()); pillow(s, 1.12, -.36, -.10, .35, WHT, .20, 1.45)
        o = W(-5.9, 1.98, .012); [s.face([o+EAST*p+UP*q+NORTH*.001*j+EAST*.05-UP*.05, o+EAST*p+UP*q+NORTH*.001*j-EAST*.05-UP*.05, o+EAST*(p-.05)+UP*(q+.05)+NORTH*(.001*j+.012), o+EAST*(p+.05)+UP*(q+.05)+NORTH*(.001*j+.012)], PAINT, k.choice(STICK)) for j, (p, q) in enumerate([(-.78+.13*(i % 8)+k.uniform(-.02, .02), .30-.13*(i//8)+k.uniform(-.02, .02)) for i in range(32)])]
        extrude(s, [(-1.05, -.04, 2.98), (-1.05, -.04, 2.62), (1.05, -.04, 2.62), (1.05, -.04, 2.98)], (0, -.008, 0), PAINT, PAPER); text(s, 'DUE 0800', .24, (0, -.0495, 2.80), F_S, UP, PAINT, BURNT, 1); extrude(s, [(1.05, -.03, 2.98), (1.05, -.03, 2.62), (-1.05, -.03, 2.62), (-1.05, -.03, 2.98)], (0, .008, 0), PAINT, PAPER); text(s, 'DUE 0800', .24, (0, -.0205, 2.80), F_N, UP, PAINT, BURNT, 1)
        pile(s, bx+.10, by-.12, .76, 22, k); pile(s, bx+.05, by+.30, .76, 12, k); blob(s, (4.95, 2.36, .50), (.50, .26, .06), CLOTH, PETROL2, .7, 14)
    else:
        x, y = TABLE; cyl(s, (x, y, .735), (x, y, .75), .24, None, 28, PAINT, WHT); cyl(s, (x, y, .75), (x, y, .86), .20, None, 28, PAINT, (.86, .72, .60)); cyl(s, (x, y, .86), (x, y, .872), .203, None, 28, PAINT, WHT); [blob(s, (x+.175*math.cos(t), y+.175*math.sin(t), .882), (.022, .022, .018), PAINT, BURNT, 1, 6) for t in [i*.5236 for i in range(12)]]; text(s, 'BYE', .10, (x, y+.02, .8735), EAST, NORTH, PAINT, BURNT, 1); text(s, 'TOMAS', .055, (x, y-.075, .8735), EAST, NORTH, PAINT, PETROL2, 1)
        for i, t in enumerate((-2.0, -.8, .6, 1.9, 3.0)): cyl(s, (x+.42*math.cos(t), y+.42*math.sin(t), .735), (x+.42*math.cos(t), y+.42*math.sin(t), .84), .028, .038, 12, PAINT, (BURNT, WHT, MUST)[i % 3])
        for X, Y, z, c in ((1.62, 2.55, 2.35, BURNT), (1.80, 2.35, 2.52, MUST), (1.50, 2.30, 2.60, PETROL2)): balloon(s, X, Y, z, c, (1.62, 2.55, .15))
        box(s, (1.62, 2.55, .08), (.16, .16, .15), PAINT, YEL, .01)
        # bunting, and a banner on the glass wall's beam
        for q in range(2):
            x0, x1 = -6.3+q*4.2, -2.1+q*4.2; f = lambda u: V((lerp(x0, x1, u), -.62, 3.0-.24*4*u*(1-u))); tube(s, [f(u/12) for u in range(13)], .005, WHT, 4)
            for t in range(13): a = f((t+.6)/14); extrude(s, [a+V((-.08, .003, 0)), a+V((0, .003, -.19)), a+V((.08, .003, 0))], (0, -.006, 0), PAINT, (BURNT, WHT, PETROL2, MUST)[t % 4])
        extrude(s, [(-2.35, .02, 2.98), (-2.35, .02, 2.58), (2.05, .02, 2.58), (2.05, .02, 2.98)], (0, -.008, 0), PAINT, MUST); text(s, 'SORRY YOU ARE LEAVING', .19, (-.15, .0105, 2.78), F_S, UP, PAINT, BLK, 1)
        # the leaver's things in boxes, and the boss's desk wrapped in notes
        carton(s, -6.18, .45, .006, .15, .44, .36, .32, 'TOMAS'); carton(s, -6.16, .43, .33, -.1, .40, .34, .28, 'MUGS'); carton(s, -2.72, 1.35, .006, 1.4, .46, .36, .32, 'NOT MINE'); carton(s, -5.25, .98, T, 3.0, .36, .28, .22, '', True); plant(s, -5.25, .98, T+.06, .26, k); book(s, -5.72, .92, T, .4, BURNT)
        for i in range(24):
            for j in range(10): X, Y = bx-.385+j*.0855, by-.92+i*.08; q = .031; z = .7625+k.uniform(0, .002); s.face([(X-q, Y-q, z), (X+q, Y-q, z), (X+q, Y+q, z+k.uniform(.004, .016)), (X-q, Y+q, z+k.uniform(.004, .016))], PAINT, k.choice(STICK))
        for i in range(24):
            for j in range(6): Y, z = by-.92+i*.08, .13+j*.09; q = .033; X = bx-.394; s.face([(X-.012, Y+q, z-q), (X-.012, Y-q, z-q), (X, Y-q, z+q), (X, Y+q, z+q)], PAINT, k.choice(STICK))
        cat(s, 4.35, 2.36, .432); [quad(s, X, Y, X+.03, Y+.02, .0085, PAINT, k.choice(STICK+(WHT,))) for X, Y in [(k.uniform(-2.2, 2.6), k.uniform(-1.6, 1.0)) for _ in range(90)]]
LAMPS = [((-4.6, -1.0, 2.7), .85, 6.5, 'n'), ((-4.5, 1.6, 2.4), .5, 5, 'w'), ((-1.4, -.6, 2.7), .75, 6, 'n'), ((TABLE[0], TABLE[1], 1.80), .6, 4.5, 'w'), ((1.7, -1.0, 2.6), .55, 5.5, 'n'), ((4.9, -.9, 2.65), .85, 6, 'n'), ((4.75, 1.5, 1.9), .5, 5, 'w'), ((-6.2, .6, 1.8), .35, 4, 'b')]
VIEWS = {'door': ((.2, -2.5, 1.7), (-.2, 1.6, 1.15), 12, 0), 'desks': ((-2.2, -1.5, 1.7), (-5.4, .9, 1.0), 15, 0), 'files': ((-3.2, -.2, 1.65), (-5.0, -2.9, 1.25), 14, 0), 'boss': ((3.25, -1.7, 1.7), (5.8, .8, 1.05), 13, 0), 'shelf': ((3.4, 1.5, 1.6), (6.4, -1.2, 1.15), 15, 0), 'late': ((1.9, .2, 1.7), (-4.4, .2, 1.0), 15, 1), 'lateb': ((-1.7, -2.0, 1.65), (1.2, 1.2, .8), 14, 1), 'party': ((-1.9, -2.0, 1.7), (.9, 1.7, 1.35), 14, 2), 'wrap': ((3.2, 1.6, 1.6), (4.9, -.1, .75), 14, 2), 'window': ((-6.3, 2.5, 1.7), (-2, -.4, 1.1), 14, 0)}
