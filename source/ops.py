"""Operations room: rows of consoles facing a wall of screens, the ship as a slowly turning hologram, a switchboard, message tubes and a lit map of the ship.
Room space as in mess.py, x from -11.85 to 11.85. Settings: A a quiet watch, B the smoke was toast, C crazy golf."""
import cabin, pods
from mess import *
from interior_kit import hologram
from lounge import extrude, book, pillow, cloth, sofa, throw
from gym import tube
from mach import label
from stores import lob, torus, duck, bear, hat
from office import sheet, swivel, phone, D2
from pilot import sign, star
from officer import cap, obox, OAKS
HX = 11.85; WINX = [1.6*(i-5) for i in range(11)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
MAUVE = (.42, .24, .33); AUB = (.10, .035, .085); MINT = (.36, .56, .45); CREAM_ = (.84, .78, .66); MARI = (.86, .46, .045); CHAR = (.05, .05, .056); IVO = (.84, .79, .68); RASP = (.56, .05, .15); BRASS = (.56, .37, .11); WAL = (.27, .125, .05); STL = (.46, .47, .48); PAPER = (.86, .84, .76); SKYB = (.36, .55, .62); GRASS = (.10, .36, .09); PINK_ = (.80, .34, .40); BURNT_ = (.035, .022, .016); CRUST = (.48, .27, .09); REDD = (.62, .05, .03)
COLOUR = {'w': [1, .86, .68], 'n': [1, .95, .88], 'b': [.55, .82, 1]}
TAB = (2.45, .50); CON = [(-8.40, y) for y in (-.98, .28, 1.54)]+[(-6.0, y) for y in (-.98, .28, 1.54)]; PLAT = (-4.80, -2.25, -1.15); BOSS = (-3.90, .80); WCON = (5.2, 6.55, 7.9); DOG = (-10.35, WALL_Y+.24, 1.13); SCOPE = (-8.05, WALL_Y+.075, 1.83); BEAC = (6.35, WALL_Y+.16, 2.55)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.9, 1.3); shell(s, col, HX, None, MAUVE, CREAM_, (CLOTH, AUB), SKIN); windows(s, col, HX, WINX, MAUVE, CREAM_, SKIN)
    ceiling(s, HX, 0, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-8.0, -4.8, -1.6, 1.6, 4.8, 8.0], (CREAM_, CREAM_, AUB), (PAINT, (.20, .10, .16)), ((-1.88, .07, MINT), (1.86, .07, MARI), (1.70, .04, CREAM_)), SKIN)
    floor(s); trim(s); front(s, col); consoles(s, col); platform(s, col); tags(s); tubes(s, col); logs(s, col); table(s, col); switchboard(s, col); alarms(s, col); counter(s, col); shipmap(s, col); sill(s, col); nest(s, col); overhead(s)
def floor(s):
    clock(s, 1.12, 2.42, 'SHIP', 8, 50); clock(s, -1.12, 2.42, 'LUNCH', 12, 0)
    for i, c in enumerate((MARI, CREAM_, MINT)): quad(s, -10.9, -2.30+.09*i, 8.2, -2.24+.09*i, .004, CLOTH, c)
    x, y = TAB
    for i, (r, c) in enumerate(((2.02, MARI), (1.92, AUB), (1.80, CREAM_), (1.74, MINT), (1.40, AUB))): disc(s, (x, y, .0055+.0012*i), EAST, NORTH, r, CLOTH, c, 48)
    quad(s, 8.95, .10, 11.75, 2.88, .005, CLOTH, MARI); quad(s, 9.05, .20, 11.65, 2.80, .0062, CLOTH, RASP); [quad(s, 9.05, .45+.55*i, 11.65, .56+.55*i, .0074, CLOTH, CREAM_ if i % 2 else MARI) for i in range(5)]
def trim(s):
    def dado(P, f, L): f = V(f); n = f.cross(UP); P = V(P); obox(s, P+UP*.48, f, UP, n, L/2, .48, .012, PAINT, AUB); obox(s, P+UP*.985, f, UP, n, L/2, .025, .030, PAINT, CREAM_); m = max(1, round(L/.9)); [obox(s, P+f*(-L/2+(i+.5)*L/m)+UP*.52+n*.011, f, UP, n, L/m/2-.05, .37, .012, PAINT, MINT) for i in range(m)]
    dado(((-HX-.72)/2, WALL_Y, 0), F_N, HX-.77); dado(((HX+.72)/2, WALL_Y, 0), F_N, HX-.77); dado((0, Y1, 0), F_S, 2*HX-.12); dado((HX-.05, 0, 0), F_W, 5.84); dado((-HX+.05, 0, 0), F_E, 5.84)

# ------------------------------------------------------------------ screens and consoles
def front(s, col):
    X = -HX+.05; box(s, (X+.03, 0, 1.86), (.06, 5.66, 1.98), PAINT, AUB, .01); display(s, 'allship', (X+.062, 0, 1.86), F_E, UP, 3.56, 1.78, 18, .04)
    for y, z, n in ((-2.33, 2.31, 'where'), (-2.33, 1.41, 'radar'), (2.33, 2.31, 'callers'), (2.33, 1.41, 'weather')): display(s, n, (X+.062, y, z), F_E, UP, .80, .80, 6, .03)
    box(s, (X+.16, 0, .83), (.32, 5.5, .05), PAINT, WAL, .01); cbox(col, (X, -2.8, 0), (X+.36, 2.8, .9)); [box(s, (X+.16, y, .40), (.26, .05, .80), PAINT, WAL) for y in (-2.7, -.9, .9, 2.7)]
    k = random.Random(5)
    for i, (y, t) in enumerate(((-2.0, 'HERE'), (-.95, 'THERE'), (.95, 'HOME'), (2.0, 'NOWHERE'))): lob(s, (X+.17, y, 1.0-.03), (.095, .095, .095), PAINT, (SKYB, MARI, MINT, CHAR)[i], 18, 10); cyl(s, (X+.17, y, .855), (X+.17, y, .885), .06, .04, 14, PAINT, BRASS); label(s, (X+.323, y, .83), F_E, .24, t, BRASS, CHAR, .032)
    [cabin.plant(s, X+.18, y, .855, .20, k) for y in (0,)]
SCR = (('life', 'comms'), ('power', 'loop'), ('planet', 'stars'), ('queue', 'jobs'), ('airlock', 'suits'), ('oven', 'larder')); NAMES = ('AIR', 'POWER', 'WHERE', 'JOBS', 'DOORS', 'DINNER', 'LIFTS', 'TRAFFIC', 'SPARE')
def console(s, col, x, y, z, a, names, title, k, c=MINT, w=1.20):
    """sloping console; whoever sits at it looks along +y before turning"""
    R = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'); cbox(col, (-w/2, .02, 0), (w/2, .82, 1.22), R); s.mat(R); h = w/2-.015
    extrude(s, [(-h, *p) for p in ((.12, .05), (.80, .05), (.80, 1.22), (.55, 1.22), (.42, .80), (0, .76), (0, .70), (.12, .62))], (2*h, 0, 0), PAINT, c); box(s, (0, .46, .025), (w-.10, .60, .05), PAINT, CHAR)
    u = V((0, .13, .42)).normalized(); n = EAST.cross(u); d = V((0, .42, .04)).normalized()
    for i, nm in enumerate(names): display(s, nm, V((-.29+.58*i, .487, 1.012))+n*.004, EAST, u, 0.36, .36, 0, .022)
    keys(s, V((0, .20, .7805)), EAST, d, w-.32, .20, 14, 4, .35, True, (CREAM_, CREAM_, MARI)); [cyl(s, V((e*(w/2-.08), .15+.09*i, .772+.0086*i)), V((e*(w/2-.08), .15+.09*i, .800+.0086*i)), .022, .018, 12, PAINT, (RASP, CHAR, MARI)[i]) for e in (-1, 1) for i in range(3)]; [box(s, V((0, .43+.028*i, .845+.09*i))+n*.006, (.03, .02, .03), (GREEN, FLAME, GREEN, EMBER)[(i+k.randrange(4)) % 4], OFF) for i in range(4)]
    box(s, (0, .675, 1.25), (w-.10, .20, .05), PAINT, WAL, .012); box(s, (0, .60, 1.33), (.44, .02, .11), PAINT, CHAR); text(s, title, .066, (0, .589, 1.33), F_S, UP, PAINT, MARI, 1); text(s, title, .066, (0, .611, 1.33), F_N, UP, PAINT, MARI, 1)
    tube(s, [(w/2-.14, .64, 1.27), (w/2-.14, .62, 1.50), (w/2-.20, .44, 1.60)], .009, BRASS, 6); bell(s, (w/2-.20, .44, 1.61), (w/2-.215, .39, 1.53), .02, .065, 14, PAINT, c if c != MINT else RASP, IVO); lob(s, (w/2-.212, .402, 1.55), (.024,)*3, BAY, OFF, 8, 5)
    # back panel with vents for the row behind to look at
    obox(s, V((0, .803, .60)), WEST, UP, NORTH, w/2-.09, .44, .008, PAINT, shade(c, .8)); [box(s, (0, .812, .30+.055*i), (w-.42, .010, .022), PAINT, CHAR) for i in range(7)]; s.mat(M())
def consoles(s, col):
    k = random.Random(8)
    for i, (x, y) in enumerate(CON):
        console(s, col, x, y, 0, math.pi/2, SCR[i], NAMES[i], k)
        if i not in (4,): swivel(s, col, x+.55, y+(.06 if i % 2 else -.05), math.pi/2+(-.25, .1, .3, .2, 0, -.15)[i], MARI)
    swivel(s, col, -5.42, .28, math.pi/2+.9, MARI)
    for i, x in enumerate(WCON): console(s, col, x, 2.06, 0, 0, (('decks', 'queue'), ('radar', 'comms'), ('arcade', 'log'))[i], NAMES[6+i], k, RASP); swivel(s, col, x+.05, 1.50, (.2, -.3, .1)[i], MARI)
def platform(s, col):
    a, b, y0 = PLAT; h = .18; cbox(col, (a, y0, 0), (b, Y1, h)); box(s, ((a+b)/2, (y0+Y1)/2, h/2-.004), (b-a, Y1-y0, h), PAINT, CHAR); quad(s, a+.04, y0+.04, b-.04, Y1, h+.001, CLOTH, RASP); box(s, ((a+b)/2, y0+.012, h-.02), (b-a+.02, .05, .05), PAINT, BRASS); [box(s, (x, (y0+Y1)/2, h-.02), (.05, Y1-y0, .049), PAINT, BRASS) for x in (a+.012, b-.012)]; [box(s, ((a+b)/2, y0-.004, h/2-.02), (b-a-.2, .012, .02), BAY)]
    console(s, col, BOSS[0], BOSS[1], h, math.pi/2, ('alarms', 'where'), 'IN CHARGE', random.Random(2), MARI, 1.70); swivel(s, col, BOSS[0]+.62, BOSS[1], math.pi/2-.2, RASP, True)
    # the big red button, under glass, on its own post
    x, y = -4.15, 2.30; cbox(col, (x-.18, y-.18, h), (x+.18, y+.18, 1.3)); cyl(s, (x, y, h), (x, y, 1.0), .11, .085, 18, PAINT, CREAM_); cyl(s, (x, y, 1.0), (x, y, 1.05), .17, .16, 24, PAINT, CHAR); cyl(s, (x, y, 1.05), (x, y, 1.075), .10, None, 20, PAINT, BRASS); cyl(s, (x, y, 1.075), (x, y, 1.115), .078, .070, 20, EMBER, OFF); lob(s, (x, y, 1.055), (.145, .145, .15), GLASS, OFF, 18, 9); sign(s, (x, y-.125, .72), F_S, .36, .20, [('NOT THIS', .050, .035, REDD), ('ONE, DAVE', .050, -.045, CHAR)], IVO); sign(s, (x+.125, y, .72), F_E, .36, .20, [('NOT THIS', .050, .035, REDD), ('ONE, DAVE', .050, -.045, CHAR)], IVO)

# ------------------------------------------------------------------ corridor wall, west half
def tags(s):
    """who is on board: a wooden tag for each person, moved from IN to OUT by hand"""
    Y = WALL_Y; cx, cz, w, h = -5.55, 1.80, 2.50, 1.36; box(s, (cx, Y+.015, cz), (w, .03, h), PAINT, WAL, .008); box(s, (cx, Y+.030, cz-.06), (w-.12, .012, h-.24), PAINT, CREAM_); label(s, (cx, Y+.034, cz+h/2-.075), F_N, 1.5, 'WHO IS ON BOARD', BRASS, CHAR, .062); k = random.Random(12); N_ = ('DAVE', 'IRIS', 'MAGPIE', 'COOK', 'BISCUIT', 'OTTO', 'WREN', 'HUGO', 'PEARL', 'MOSS', 'TILLY', 'SVEN', 'FERN', 'GUS', 'OLIVE', 'NED', 'ROSA', 'BRAM', 'JUNE', 'KIT', 'ELSA', 'FINN', 'MABEL', 'RAY', 'CAT', 'GERALD', 'BOB', 'BOB 2'); box(s, (cx-.62, Y+.039, cz-.06), (.012, .006, h-.26), PAINT, RASP)
    text(s, 'IN', .070, (cx+.30, Y+.0375, cz+.46), F_N, UP, PAINT, RASP, 1); text(s, 'OUT', .070, (cx-.92, Y+.0375, cz+.46), F_N, UP, PAINT, RASP, 1)
    for i, n in enumerate(N_):
        out = n in ('BISCUIT', 'WREN', 'BOB 2'); j = i-sum(q in ('BISCUIT', 'WREN', 'BOB 2') for q in N_[:i]); x, z = (cx-.92, cz+.32-.17*('BISCUIT', 'WREN', 'BOB 2').index(n)) if out else (cx+1.02-.31*(j % 5), cz+.32-.17*(j//5)); t = k.uniform(-.05, .05); u, v = V((-math.cos(t), 0, math.sin(t))), V((math.sin(t), 0, math.cos(t))); o = V((x, Y+.050, z)); obox(s, o, u, v, NORTH, .135, .052, .006, PAINT, (MARI, MINT, SKYB, PINK_, IVO)[i % 5]); text(s, n, .042, o+NORTH*.0067-UP*.008, u, v, PAINT, CHAR, 1); cyl(s, (x, Y+.034, z+.045), (x, Y+.072, z+.05), .006, None, 7, PAINT, BRASS)
    label(s, (cx-.92, Y+.040, cz-.40), F_N, .46, 'DAVE: IN BED', PINK_, CHAR, .034); sign(s, (-10.35, Y+.008, 1.92), F_N, .86, .56, [('DAYS SINCE WE', .058, .19, CHAR), ('GOT LOST', .058, .10, CHAR), ('3', .22, -.08, REDD)], IVO)
def tubes(s, col):
    """the message tube station: brass doors, glass pipes, a basket of capsules"""
    Y = WALL_Y; a, b = -3.55, -1.75; solid(s, col, (a, Y, 0), (b, Y+.40, .86), PAINT, WAL, .015); box(s, ((a+b)/2, Y+.21, .88), (b-a+.05, .46, .04), PAINT, CREAM_, .01); box(s, ((a+b)/2, Y+.06, 1.42), (b-a, .12, 1.0), PAINT, MINT, .02)
    for i, t in enumerate(('BRIDGE', 'KITCHEN', 'ENGINES', 'BED')):
        x = b-.27-.42*i; cyl(s, (x, Y+.15, 1.12), (x, Y+.15, 1.50), .085, None, 18, PAINT, BRASS); cyl(s, (x, Y+.15, 1.50), (x, Y+.15, 1.54), .10, None, 18, PAINT, BRASS); cyl(s, (x, Y+.15, 1.54), (x, Y+.15, 2.62+.0*i), .066, None, 16, GLASS, OFF, False); [torus(s, (x, Y+.15, z), EAST, NORTH, .070, .011, BRASS, 18, 6) for z in (1.98, 2.36)]; box(s, (x, Y+.238, 1.32), (.10, .012, .16), PAINT, CHAR, .004); lob(s, (x-.035, Y+.255, 1.32), (.014,)*3, PAINT, IVO, 8, 5); label(s, (x, Y+.124, 1.02), F_N, .34, t, CREAM_, CHAR, .042); i in (0, 2) and capsule(s, (x, Y+.15, 1.78+.2*i), UP)
        cyl(s, (x, Y+.15, 2.63), (x, Y+.15, 2.99), .070, None, 14, PAINT, BRASS)
    sign(s, (a+.02+.28, Y+.008, 2.20), F_N, .50, .26, [('NO SOUP', .062, .035, REDD), ('IN THE TUBES', .044, -.055, CHAR)], IVO); x = a+.36; box(s, (x, Y+.24, .99), (.46, .30, .18), PAINT, CRUST, .01); box(s, (x, Y+.24, 1.082), (.42, .26, .004), PAINT, CHAR); [capsule(s, (x-.12+.12*i, Y+.24, 1.09), (.1*(i-1), .9, .2)) for i in range(3)]; label(s, (x, Y+.392, 1.0), F_N, .30, 'TO GO', IVO, CHAR, .04)
def capsule(s, o, d): o = V(o); d = V(d).normalized(); cyl(s, o-d*.10, o+d*.10, .045, None, 14, PAINT, SKYB); [cyl(s, o+d*q-d*.018, o+d*q+d*.018, .054, None, 14, PAINT, RASP) for q in (-.10, .10)]
def logs(s, col):
    """log books, a nodding dog on top, a round scope beside it"""
    Y = WALL_Y; a, b = -11.35, -9.35; k = random.Random(4); solid(s, col, (a, Y, 0), (b, Y+.05, 1.02), PAINT, WAL); [box(s, (x, Y+.20, .51), (.04, .34, 1.02), PAINT, WAL) for x in (a+.02, (a+b)/2, b-.02)]; [box(s, ((a+b)/2, Y+.20, z), (b-a, .34, .035), PAINT, WAL) for z in (.06, .52, 1.02)]; cbox(col, (a, Y, 0), (b, Y+.38, 1.04))
    for z in (.08, .54):
        x = a+.06
        while x < b-.12:
            w, h = k.uniform(.045, .075), k.uniform(.30, .38)
            if abs(x+w/2-(a+b)/2) > .07: box(s, (x+w/2, Y+.20, z+h/2), (w-.004, .24, h), PAINT, k.choice((RASP, AUB, MARI, SKYB, MINT, CREAM_)), .003); box(s, (x+w/2, Y+.3205, z+h*.72), (w*.6, .003, .06), PAINT, IVO)
            x += w
    label(s, (a+.52, Y+.373, 1.02), F_N, .62, 'WHAT HAPPENED', BRASS, CHAR, .03); label(s, (b-.52, Y+.373, 1.02), F_N, .62, 'WHAT WE SAID', BRASS, CHAR, .03)
    x, y, z = DOG; lob(s, (x, y-.02, z-.02+.0), (.075, .13, .060), PAINT, CRUST, 14, 8); [cyl(s, (x+e*.045, y+f, 1.04), (x+e*.045, y+f, 1.10), .020, None, 8, PAINT, CRUST) for e in (-1, 1) for f in (-.09, .06)]; tube(s, [(x, y-.13, z), (x, y-.17, z+.06)], .012, CRUST, 6); tube(s, [(x, y+.07, z+.01), (x, y+.10, z+.075)], .022, CRUST, 8)
    x, y, z = SCOPE; n = NORTH; cyl(s, (x, Y, z), (x, Y+.055, z), .50, .48, 40, PAINT, MINT); cyl(s, (x, Y+.055, z), (x, Y+.060, z), .43, None, 40, PAINT, (.008, .06, .03)); k = random.Random(7)
    for r in (.14, .28, .42): R = [V((x+r*math.cos(2*math.pi*i/36), Y+.0605, z+r*math.sin(2*math.pi*i/36))) for i in range(37)]; tube(s, R, .0032, OFF, 4, GREEN)
    [lob(s, (x+a_, Y+.061, z+b_), (.016, .006, .016), FLAME if i == 2 else GREEN, OFF, 8, 5) for i, (a_, b_) in enumerate(((.12, .20), (-.22, .10), (.24, -.12), (-.10, -.25)))]; label(s, (x, Y+.012, z-.60), F_N, .74, 'THINGS NEAR US', CREAM_, CHAR, .055); label(s, (x-.0, Y+.012, z+.60), F_N, .50, 'IS IT A MOTH?', PINK_, CHAR, .038)

# ------------------------------------------------------------------ the ship on the table
def table(s, col):
    x, y = TAB; cyl(s, (x, y, 0), (x, y, .70), .55, .80, 32, PAINT, MINT); cyl(s, (x, y, .02), (x, y, .10), .62, None, 32, PAINT, CHAR); cyl(s, (x, y, .70), (x, y, .78), 1.22, None, 40, PAINT, WAL); cyl(s, (x, y, .78), (x, y, .795), .98, None, 40, STRIP, OFF); cyl(s, (x, y, .78), (x, y, .805), .93, None, 40, PAINT, CHAR); cbox(col, (x-.98, y-.98, 0), (x+.98, y+.98, .84)); disc(s, (x, y, .8055), EAST, NORTH, .30, STRIP, OFF, 28); cyl(s, (x, y, .805), (x, y, .83), .24, .20, 28, PAINT, CHAR)
    for i in range(24): a = 2*math.pi*i/24; d = D2(a); obox(s, V((x, y, .807))+d*.83, d, D2(a+math.pi/2), UP, .06 if i % 2 else .09, .008, .0025, PAINT, BRASS)
    for i, t in enumerate(('FRONT', 'BACK', 'THE OTHER SIDE', 'OUTSIDE')): a = math.pi/4+i*math.pi/2; d = D2(a); r = UP.cross(d); obox(s, V((x, y, .781))+d*1.10, r, -d, r.cross(-d), .19, .045, .004, PAINT, BRASS); text(s, t, .034, V((x, y, .7862))+d*1.10, r, -d, PAINT, CHAR, 1)
    for i in range(4): a = i*math.pi/2+.35; d = D2(a); stoolr(s, col, x+1.52*d.x, y+1.52*d.y)
def stoolr(s, col, x, y): cyl(s, (x, y, 0), (x, y, .03), .19, .17, 20, PAINT, CHAR); cyl(s, (x, y, .03), (x, y, .52), .028, None, 10, PAINT, BRASS); cyl(s, (x, y, .52), (x, y, .59), .18, .19, 22, CLOTH, MARI); cyl(s, (x, y, .59), (x, y, .615), .19, .14, 22, CLOTH, shade(MARI, 1.1)); cbox(col, (x-.16, y-.16, 0), (x+.16, y+.16, .6))

# ------------------------------------------------------------------ corridor wall, east half
def switchboard(s, col):
    Y = WALL_Y; a, b = 1.55, 4.65; m = (a+b)/2; solid(s, col, (a, Y, 0), (b, Y+.36, .74), PAINT, WAL, .015); box(s, (m, Y+.33, .76), (b-a+.04, .66, .045), PAINT, WAL, .012); cbox(col, (a, Y, .70), (b, Y+.66, .80)); solid(s, col, (a, Y, .78), (b, Y+.22, 2.16), PAINT, WAL, .015); box(s, (m, Y+.226, 1.48), (b-a-.12, .02, 1.22), PAINT, CHAR); box(s, (m, Y+.15, 2.20), (b-a+.06, .36, .07), PAINT, AUB, .012); label(s, (m, Y+.332, 2.20), F_N, 1.5, 'HELLO, WHICH ROOM PLEASE?', BRASS, CHAR, .045)
    k = random.Random(33); nx, nz = 24, 9; P = lambda i, j: V((b-.20-(b-a-.40)*i/(nx-1), Y+.236, .98+.112*j))
    for i in range(nx):
        for j in range(nz): p = P(i, j); cyl(s, p, p+NORTH*.008, .017, None, 9, PAINT, BRASS); k.random() < .17 and lob(s, p+UP*.043+NORTH*.004, (.012, .008, .012), k.choice((GREEN, FLAME, FLAME, EMBER)), OFF, 7, 4)
    [label(s, (b-.55-.66*i, Y+.238, 2.02), F_N, .56, t, CREAM_, CHAR, .040) for i, t in enumerate(('DECKS 1-9', 'DECKS 10-20', 'DECKS 21-38', 'THE CAT'))]
    for n in range(17):
        p, q = P(k.randrange(nx), k.randrange(2, nz)), P(k.randrange(nx), k.randrange(0, nz)); c = (RASP, MARI, MINT, SKYB, IVO)[n % 5]; d = k.uniform(.18, .46)
        if n % 3 == 0: q = V((p.x+k.uniform(-.2, .2), Y+.42, .785))
        A, B_ = p+NORTH*.075, q+(NORTH*.075 if n % 3 else UP*.05); cv = [A.lerp(B_, t/12)+V((0, .05*math.sin(math.pi*t/12), -d*math.sin(math.pi*t/12) if n % 3 else -.10*math.sin(math.pi*t/12))) for t in range(13)]; cv = [V((v.x, v.y, max(v.z, .80))) for v in cv]; tube(s, cv, .0075, c, 6); cyl(s, p+NORTH*.008, p+NORTH*.08, .013, None, 9, PAINT, c); cyl(s, q+(NORTH*.008 if n % 3 else V()), q+(NORTH*.08 if n % 3 else UP*.055), .013, None, 9, PAINT, c)
    for i, x in enumerate((a+.62, m, b-.62)): phone(s, x+.34, Y+.50, .783, math.pi, (RASP, MINT, MARI)[i]); keys(s, (x-.12, Y+.52, .784), WEST, SOUTH, .40, .13, 10, 3, .3); swivel(s, col, x, Y+.98, math.pi+(.2, -.35, .1)[i], MARI)
    display(s, 'callers', (5.12, Y, 1.92), F_N, UP, .60, .60, 6, .03); display(s, 'comms', (5.12, Y, 1.26), F_N, UP, .46, .46, 5, .025)
def alarms(s, col):
    """one lamp for each thing that can go wrong"""
    Y = WALL_Y; a, b = 5.55, 7.15; m = (a+b)/2; box(s, (m, Y+.05, 1.72), (b-a, .10, 1.36), PAINT, CREAM_, .02); box(s, (m, Y+.103, 1.66), (b-a-.10, .008, 1.14), PAINT, CHAR); label(s, (m, Y+.106, 2.31), F_N, 1.2, 'WHAT IS IT THIS TIME?', RASP, IVO, .055)
    for i, t in enumerate(('TOAST', 'LEAK', 'CAT', 'FIRE', 'ALIEN', 'NO TEA', 'SMELL', 'DAVE', 'DOOR', 'NOISE', 'TOO QUIET', 'LOST', 'STUCK', 'WET', 'OTHER')): x, z = b-.22-.29*(i % 5), 2.04-.36*(i//5); on = t in ('NO TEA', 'DAVE'); cyl(s, (x, Y+.107, z), (x, Y+.125, z), .062, None, 18, PAINT, BRASS); lob(s, (x, Y+.120, z), (.050, .040, .050), EMBER if on else PAINT, OFF if on else (.20, .04, .025), 14, 8); text(s, t, .034, (x, Y+.1078, z-.115), F_N, UP, PAINT, MARI if on else IVO, 1)
    x, y, z = BEAC; box(s, (x, Y+.14, z-.03), (.34, .28, .05), PAINT, CHAR, .01); cyl(s, (x, y, z), (x, y, z+.035), .11, None, 20, PAINT, BRASS); cyl(s, (x, y, z+.035), (x, y, z+.24), .095, .09, 20, GLASS, OFF, False)
    x = 7.62; cyl(s, (x, Y, 2.05), (x, Y+.10, 2.05), .20, .17, 28, PAINT, BRASS); lob(s, (x, Y+.10, 2.05), (.17, .05, .17), PAINT, shade(BRASS, 1.2), 22, 8); cyl(s, (x, Y+.02, 1.72), (x, Y+.05, 1.84), .012, None, 7, PAINT, CHAR); lob(s, (x, Y+.06, 1.85), (.03, .03, .03), PAINT, CHAR, 9, 6); label(s, (x, Y+.012, 1.58), F_N, .44, 'LUNCH BELL', IVO, CHAR, .05); tube(s, [(x, Y+.05, 1.72), (x, Y+.05, 1.30)], .008, RASP, 6); lob(s, (x, Y+.05, 1.27), (.025, .025, .04), CLOTH, RASP, 8, 6)
def counter(s, col):
    Y = WALL_Y; a, b = 8.35, 10.95; d = .58; solid(s, col, (a, Y, 0), (b, Y+d, .88), PAINT, AUB, .015); box(s, ((a+b)/2, Y+d/2+.01, .90), (b-a+.05, d+.05, .04), PAINT, CREAM_, .01); n = 5; w = (b-a)/n; [(box(s, (a+w*(i+.5), Y+d+.008, .46), (w-.04, .016, .74), PAINT, (MINT, RASP, MINT, MARI, MINT)[i], .008), cyl(s, (a+w*(i+.5), Y+d+.016, .74), (a+w*(i+.5), Y+d+.045, .74), .018, None, 10, PAINT, BRASS)) for i in range(n)]
    z = .92; x = b-.42; cyl(s, (x, Y+.28, z), (x, Y+.28, z+.30), .15, .13, 24, PAINT, BRASS); lob(s, (x, Y+.28, z+.30), (.13, .13, .05), PAINT, BRASS, 18, 6); cyl(s, (x, Y+.42, z+.07), (x, Y+.48, z+.07), .012, None, 8, PAINT, CHAR); tube(s, [(x-.12, Y+.28, z+.33), (x-.10, Y+.28, z+.44), (x+.10, Y+.28, z+.44), (x+.12, Y+.28, z+.33)], .012, CHAR, 7); label(s, (x, Y+.44, z+.20), F_N, .20, 'TEA', IVO, CHAR, .05)
    toaster(s, 9.72, Y+.30, z); [cyl(s, (a+.18+.105*(i % 5), Y+.16+.13*(i//5), z), (a+.18+.105*(i % 5), Y+.16+.13*(i//5), z+.09), .036, .040, 12, PAINT, (IVO, MARI, MINT, PINK_, SKYB)[i % 5]) for i in range(10)]; bell(s, (9.20, Y+.26, z), (9.20, Y+.26, z+.09), .08, .14, 18, PAINT, RASP, IVO); [lob(s, (9.20+.06*math.cos(t), Y+.26+.06*math.sin(t), z+.09), (.042,)*3, PAINT, c, 10, 7) for t, c in ((0, REDD), (2.1, (.35, .50, .08)), (4.2, MARI))]
    box(s, ((a+b)/2, Y+.13, 1.62), (b-a, .26, .035), PAINT, WAL, .008); cbox(col, (a, Y, 1.45), (b, Y+.26, 1.8)); [box(s, (x, Y+.10, 1.55), (.03, .18, .12), PAINT, BRASS) for x in (a+.25, b-.25)]; k = random.Random(9)
    for i, (t, c) in enumerate((('TEA', MINT), ('MORE TEA', RASP), ('SUGAR', IVO), ('NOT SUGAR', MARI), ('BISCUITS', SKYB), ('NO BISCUITS', CHAR))): x = b-.22-.42*i; cyl(s, (x, Y+.13, 1.638), (x, Y+.13, 1.86), .085, None, 20, PAINT, c); cyl(s, (x, Y+.13, 1.86), (x, Y+.13, 1.885), .09, None, 20, PAINT, BRASS); label(s, (x, Y+.222, 1.75), F_N, .24, t, IVO, CHAR, .030)
def toaster(s, x, y, z): box(s, (x, y, z+.11), (.34, .20, .19), PAINT, SKYB, .035); box(s, (x, y, z+.012), (.30, .17, .024), PAINT, CHAR); [box(s, (x, y+e*.042, z+.2055), (.24, .028, .004), PAINT, CHAR) for e in (-1, 1)]; box(s, (x-.178, y, z+.13), (.03, .05, .02), PAINT, CHAR, .005); cyl(s, (x+.10, y+.10, z+.06), (x+.10, y+.115, z+.06), .020, None, 10, PAINT, IVO)

# ------------------------------------------------------------------ east end: the ship drawn in lights, and somewhere to lie down
TOP = [(0, 0), (.12, .10), (.22, .15), (.25, .24), (.29, .26), (.32, .165), (.40, .12), (.44, .08), (.70, .08), (.72, .14), (.83, .155), (.90, .11), (1, .10)]; BOT = [(0, 0), (.08, .07), (.18, .10), (.22, .18), (.31, .185), (.35, .09), (.44, .07), (.70, .10), (.90, .09), (1, .07)]
def at_(q, t): return next((lerp(b, d, (t-a)/(c-a)) for (a, b), (c, d) in zip(q, q[1:]) if t <= c), q[-1][1])
def shipmap(s, col):
    f = V(F_W); n = f.cross(UP); X = HX-.05; C = V((X, 0, 1.90)); L = 4.9; W_, H_ = 5.5, 1.62; obox(s, C+n*.02, f, UP, n, W_/2, H_/2, .02, PAINT, BRASS); obox(s, C+n*.040, f, UP, n, W_/2-.05, H_/2-.05, .004, PAINT, AUB); at = lambda t, h, d=.046: C-UP*.06+f*((t-.5)*L)+UP*(h*L*.62)+n*d
    T = sorted({t for t, _ in TOP}|{t for t, _ in BOT})
    for p, q in zip(T, T[1:]): s.face([at(p, -at_(BOT, p)), at(q, -at_(BOT, q)), at(q, at_(TOP, q)), at(p, at_(TOP, p))], PAINT, MINT if .32 > q > .0 or p >= .70 else shade(MINT, .72))
    for Q, e in ((TOP, 1), (BOT, -1)): tube(s, [at(t, e*h, .050) for t, h in Q], .009, CREAM_, 6)
    tube(s, [at(1, -.07, .05), at(1, .10, .05)], .009, CREAM_, 6); k = random.Random(38); [disc(s, at(1.012, h, .048), f, UP, .055, EMBER, OFF, 14) for h in (-.035, .015, .065)]
    for i in range(-26, 40):
        z = i*.0088
        for j in range(100):
            t = .02+.0096*j
            if -at_(BOT, t)+.012 < z < at_(TOP, t)-.012 and k.random() < .34: c = k.random(); o = at(t, z, .0475); obox(s, o, f, UP, n, .0085, .0060, .0012, FLAME if c < .62 else BAY if c < .74 else GREEN if c < .93 else EMBER, OFF)
    for t, h, tt, u in ((.27, .26, 'BRIDGE', .335), (.12, .10, 'BEDS', .235), (.265, -.185, 'SHUTTLES', -.255), (.57, .08, 'BOXES', .20), (.44, -.07, 'LONG CORRIDOR', -.17), (.85, .155, 'ENGINES', .26), (.80, -.095, 'HOT BIT', -.195)): a, b = at(t, h, .052), at(t, u-.022*(1 if u > 0 else -1), .052); tube(s, [a, b], .004, MARI, 5); w = len(tt)*.044+.06; obox(s, at(t, u, .048), f, UP, n, w/2, .048, .004, PAINT, CREAM_); text(s, tt, .056, at(t, u, .0525), f, UP, PAINT, CHAR, 1)
    label(s, C+UP*(H_/2-.105)+n*.047-f*1.75, f, 1.55, 'ALL OF IT', RASP, IVO, .075); p, q = at(.135, .012, .060), at(.06, -.20, .060); lob(s, p, (.012, .04, .04), PAINT, PINK_, 12, 6); tube(s, [p, q], .005, PINK_, 5); label(s, q-UP*.03, f, .62, 'YOU ARE HERE', PINK_, CHAR, .056)
def nest(s, col):
    sofa(s, col, 10.35, 2.30, math.pi, 3, RASP); pillow(s, 9.55, 2.30, .43, math.pi+.2, MARI, .20); pillow(s, 11.10, 2.34, .43, math.pi-.25, MINT, .20); x, y = 10.35, 1.15; cyl(s, (x, y, 0), (x, y, .03), .22, .20, 22, PAINT, CHAR); cyl(s, (x, y, .03), (x, y, .40), .035, None, 12, PAINT, BRASS); cyl(s, (x, y, .40), (x, y, .43), .42, None, 32, PAINT, WAL); cbox(col, (x-.34, y-.34, 0), (x+.34, y+.34, .44)); book(s, x+.15, y-.12, .431, .5, SKYB); cabin.mug(s, x-.18, y+.10, .431, MARI)
    sign(s, (10.35, Y1-.006, 1.92), F_S, 1.30, .74, [('KEEP CALM', .115, .20, IVO), ('AND LOOK', .085, .05, IVO), ('BUSY', .15, -.13, MARI)], RASP); lampy(s, 11.45, 2.55)
def sill(s, col):
    # low cabinet under the windows by the door: plants that people water twice, games for quiet nights, a barometer that says IN SPACE
    a, b, y0 = -1.90, 1.00, 2.56; solid(s, col, (a, y0, 0), (b, Y1, .60), PAINT, WAL, .015); box(s, ((a+b)/2, (y0+Y1)/2, .618), (b-a+.04, Y1-y0+.03, .035), PAINT, CREAM_, .008); [(box(s, (a+.29+.58*i, y0-.006, .31), (.54, .014, .50), PAINT, (MINT, RASP, MARI, MINT, RASP)[i], .008), cyl(s, (a+.29+.58*i, y0-.013, .46), (a+.29+.58*i, y0-.035, .46), .016, None, 9, PAINT, BRASS)) for i in range(5)]; k = random.Random(17)
    [cabin.plant(s, x, 2.74, .636, h, k) for x, h in ((-1.68, .46), (-.02, .34), (.78, .50))]; [box(s, (-1.05+.01*(i % 2), 2.74, .636+.03+.06*i), (.42-.03*i, .26, .056), PAINT, c, .004) for i, c in enumerate((RASP, SKYB, MARI, MINT))]; [text(s, t, .034, (-1.05, 2.6085, .656+.06*i), F_S, UP, PAINT, CHAR if i else IVO, 1) for i, t in enumerate(('GUESS WHERE', 'SNAKES', 'NO SNAKES'))]; bell(s, (.40, 2.72, .636), (.40, 2.72, .80), .07, .09, 16, PAINT, MARI, IVO); tube(s, [(.31, 2.72, .74), (.24, 2.72, .80)], .010, MARI, 6); label(s, (-.62+.30, y0-.0235+.012, .30), F_S, .40, 'WATERED? ASK', IVO, CHAR, .032)
def lampy(s, x, y): cyl(s, (x, y, 0), (x, y, .03), .15, .14, 20, PAINT, BRASS); cyl(s, (x, y, .03), (x, y, 1.50), .013, None, 8, PAINT, BRASS); bell(s, (x, y, 1.78), (x, y, 1.48), .10, .20, 22, CLOTH, MARI, IVO); lob(s, (x, y, 1.56), (.05,)*3, BAY, OFF, 10, 6)
def overhead(s):
    # glass message pipe along the ceiling with brass rings, one message on its way
    y, z = -1.42, 2.90; xs = [-11.2, 11.2]; cyl(s, (xs[0], y, z), (xs[1], y, z), .062, None, 14, GLASS, OFF, False); [torus(s, (x, y, z), NORTH, UP, .066, .012, BRASS, 18, 6) for x in [xs[0]+1.12*i for i in range(21)]]; [capsule(s, (x, y, z), EAST) for x in (-8.3, -1.0, 5.2)]
    # signs over the rows
    for x, t in ((-7.2, 'PEOPLE WHO KNOW'), (-3.5, 'PERSON WHO DECIDES'), (6.55, 'PEOPLE WHO LOOK OUT')): w = .60 if len(t) < 16 else .68; [cyl(s, (x, yy, 2.72), (x, yy, 3.3), .006, None, 5, PAINT, CHAR) for yy in (.70-w+.12, .70+w-.12)]; box(s, (x, .70, 2.64), (.03, 2*w, .17), PAINT, AUB, .006); [text(s, t, .080, (x+e*.0165, .70, 2.64), F_E if e > 0 else F_W, UP, PAINT, MARI, 1) for e in (-1, 1)]

# ================================================================== PARTS THAT MOVE
def holo(s): hologram(s, (0, 0, 0), 2.25)
def sweep(s): box(s, (0, 0, .205), (.010, .003, .40), GREEN, OFF); box(s, (.012, .0, .19), (.012, .002, .36), PAINT, (.05, .30, .12)); cyl(s, (0, -.004, 0), (0, .006, 0), .02, None, 12, PAINT, BRASS)
def beacon(s): cyl(s, (0, 0, .0), (0, 0, .14), .022, None, 10, PAINT, CHAR); box(s, (.028, 0, .085), (.03, .09, .10), EMBER, OFF); box(s, (-.030, 0, .085), (.02, .10, .12), PAINT, STL)
def fan(s):
    """desk fan blades, turning about the room's x axis"""
    lob(s, (0, 0, 0), (.03, .032, .032), PAINT, BRASS, 12, 7)
    for i in range(4): a = i*math.pi/2; d = V((0, math.cos(a), math.sin(a))); t = V((.35, -math.sin(a), math.cos(a))).normalized(); obox(s, d*.095, d, t, d.cross(t), .068, .040, .003, PAINT, MARI, bottom=True)
def doghead(s): lob(s, (0, .035, .02), (.052, .062, .050), PAINT, CRUST, 14, 8); lob(s, (0, .092, .008), (.026, .036, .024), PAINT, shade(CRUST, 1.5), 10, 6); lob(s, (0, .125, .014), (.012, .010, .010), PAINT, CHAR, 8, 5); [(lob(s, (e*.052, .02, .012), (.012, .026, .046), PAINT, shade(CRUST, .55), 8, 6), lob(s, (e*.022, .085, .038), (.008,)*3, PAINT, CHAR, 6, 4)) for e in (-1, 1)]
FAN = (BOSS[0]-.62, BOSS[1]-.62, 1.72)
SPIN = [('Spin_Y_1_ShipOnTheTable', holo, (TAB[0], TAB[1], 1.52)), ('Spin_Z_10_Sweep', sweep, SCOPE), ('Spin_Y_25_Beacon', beacon, (BEAC[0], BEAC[1], BEAC[2]+.04)), ('Spin_X_90_DeskFan', fan, FAN), ('Swing_X_25_18_NoddingDog', doghead, (DOG[0], DOG[1]+.10, DOG[2]+.085)), ('Spin_Z_1_SecondHand', pods.hand, (-.0+1.12, WALL_Y+.056, 2.42))]
def fanstand(s): x, y, z = FAN; cyl(s, (x+.0, y, 1.455), (x+.0, y, 1.475), .08, None, 18, PAINT, CHAR); cyl(s, (x-.05, y, 1.475), (x-.05, y, z), .010, None, 8, PAINT, CHAR); cyl(s, (x-.10, y, z), (x-.03, y, z), .038, None, 14, PAINT, RASP); [tube(s, [(x+dx, y+.19*math.cos(2*math.pi*i/20), z+.19*math.sin(2*math.pi*i/20)) for i in range(21)], .006, BRASS, 5) for dx in (-.05, .05)]; [tube(s, [(x-.05, y+.0, z), (x-.05, y+.19*math.cos(a), z+.19*math.sin(a)), (x+.05, y+.19*math.cos(a), z+.19*math.sin(a))], .004, BRASS, 5) for a in [i*math.pi/4 for i in range(8)]]

# ================================================================== SETTINGS
def desk(i, u, v=.20): x, y = CON[i]; return x-v, y+u, .772+.095*v
def headset(s, x, y, z, a, c=CHAR): turned(s, x, y, a, z); tube(s, [(.075*math.cos(t), 0, .02+.0+.075*math.sin(t)) for t in [math.pi*i/8 for i in range(9)]], .007, c, 6); [cyl(s, (e*.058, 0, .025), (e*.090, 0, .025), .030, None, 12, CLOTH, MARI) for e in (-1, 1)]; tube(s, [(-.08, 0, .02), (-.07, .06, .010), (-.03, .09, .008)], .004, c, 5); s.mat(M())
def slice_(s, x, y, z, a, c=CRUST, up=False):
    turned(s, x, y, a, z); P = [(-.05, 0), (.05, 0), (.05, .07), (.062, .09), (.045, .115), (-.045, .115), (-.062, .09), (-.05, .07)]
    if up: extrude(s, [(p, -.007, q) for p, q in P], (0, .014, 0), PAINT, c, shade(c, .6))
    else: extrude(s, [(p, q-.05, 0) for p, q in P], (0, 0, .014), PAINT, c, shade(c, .6))
    s.mat(M())
def exting(s, x, y, a=0.): turned(s, x, y, a); cyl(s, (0, 0, .0), (0, 0, .42), .080, None, 18, PAINT, REDD); lob(s, (0, 0, .42), (.080, .080, .05), PAINT, REDD, 16, 6); cyl(s, (0, 0, .46), (0, 0, .51), .022, None, 9, PAINT, BRASS); box(s, (.02, 0, .525), (.13, .025, .02), PAINT, CHAR); tube(s, [(.03, 0, .49), (.11, 0, .47), (.115, 0, .20)], .012, CHAR, 7); cyl(s, (.115, 0, .20), (.115, 0, .08), .014, .028, 10, PAINT, CHAR); box(s, (0, -.0805, .26), (.09, .003, .12), PAINT, IVO); s.mat(M())
def helmet(s, x, y, z, a, c=MARI): turned(s, x, y, a, z); lob(s, (0, 0, .03), (.12, .145, .12), PAINT, c, 18, 8); lob(s, (0, 0, .025), (.165, .20, .014), PAINT, c, 20, 5); box(s, (0, -.02, .148), (.018, .22, .02), PAINT, shade(c, .8), .005); obox(s, V((0, .128, .095)), WEST, V((0, -.45, .9)).normalized(), V((0, .9, .45)).normalized(), .04, .035, .004, PAINT, RASP); s.mat(M())
def golf(s, x0, y0, x1, y1, hole, z=0.):
    """a strip of green with a white kerb and a hole with a flag"""
    quad(s, x0, y0, x1, y1, z+.014, CLOTH, GRASS); [box(s, ((x0+x1)/2, y, z+.03), (x1-x0+.08, .04, .06), PAINT, IVO, .006) for y in (y0-.02, y1+.02)]; [box(s, (x, (y0+y1)/2, z+.03), (.04, y1-y0, .058), PAINT, IVO, .006) for x in (x0-.02, x1+.02)]
    if hole: x, y, n = hole; disc(s, (x, y, z+.0155), EAST, NORTH, .055, PAINT, CHAR, 18); cyl(s, (x, y, z+.0156), (x, y, z+.72), .006, None, 7, PAINT, IVO); f = V((x, y, z)); extrude(s, [f+UP*.72+NORTH*.004, f+UP*.52+NORTH*.004, f+UP*.62+EAST*.24+NORTH*.004], (0, -.008, 0), PAINT, RASP); [text(s, n, .10, f+UP*.605+EAST*.065+SOUTH*e*.0055, F_S if e > 0 else F_N, UP, PAINT, IVO, 1) for e in (-1, 1)]
def gball(s, x, y, z, c=IVO): lob(s, (x, y, z+.022), (.022,)*3, PAINT, c, 10, 7)
def club(s, x, y, z, a, lean): turned(s, x, y, a, z); cyl(s, (0, 0, .03), (0, lean, .92), .008, None, 7, PAINT, STL); cyl(s, (0, lean*.74, .69), (0, lean, .93), .014, None, 8, PAINT, CHAR); box(s, (.035, 0, .02), (.12, .03, .038), PAINT, BRASS, .006); s.mat(M())
def windmill(s, x, y, a):
    turned(s, x, y, a); h = 1.05
    for e in (-1, 1): extrude(s, [(e*.10, -.26, .0), (e*.26, -.26, .0), (e*.17, -.17, h), (e*.10, -.17, h)], (0, .012, 0), PAINT, CREAM_)
    extrude(s, [(-.10, -.241, .22), (.10, -.241, .22), (.10, -.17, h), (-.10, -.17, h)], (0, .012, 0), PAINT, CREAM_); extrude(s, [(-.26, .26, 0), (.26, .26, 0), (.17, .17, h), (-.17, .17, h)], (0, -.012, 0), PAINT, CREAM_); [extrude(s, [(e*.26, -.26, 0), (e*.26, .26, 0), (e*.17, .17, h), (e*.17, -.17, h)], (-e*.012, 0, 0), PAINT, CREAM_) for e in (-1, 1)]
    cyl(s, (0, 0, h), (0, 0, h+.26), .27, .02, 4, PAINT, RASP); o = V((0, -.22, h-.10)); cyl(s, o+NORTH*.08, o+SOUTH*.03, .02, None, 10, PAINT, BRASS); lob(s, o+SOUTH*.03, (.035, .02, .035), PAINT, BRASS, 10, 6)
    for i in range(4): t = i*math.pi/2+.4; d = V((math.cos(t), 0, math.sin(t))); e = V((-math.sin(t), 0, math.cos(t))); obox(s, o+SOUTH*.022+d*.25, d, e, d.cross(e), .25, .010, .006, PAINT, WAL, bottom=True); obox(s, o+SOUTH*.022+d*.30+e*.055, d, e, d.cross(e), .19, .050, .003, PAINT, MARI, bottom=True)
    s.mat(M())
def setting(s, kind):
    k = random.Random('ops'+kind); fanstand(s); x, y = TAB; Y = WALL_Y
    if kind == 'A':
        for i, u in ((0, .42), (2, -.40), (3, .40), (5, -.42)): a, b, z = desk(i, u, .06); cabin.mug(s, a, b, z+.0, (MARI, SKYB, IVO, PINK_)[i % 4])
        [headset(s, *desk(i, u, .10), 1.3+.4*i) for i, u in ((0, -.36), (1, .38), (4, .36), (5, .40))]; [sheet(s, *desk(i, u, .08), 1.4+.2*i, PAPER, .09, .12, 5) for i, u in ((1, -.38), (3, -.36), (4, -.38))]
        cat(s, BOSS[0]+.62, BOSS[1], .18+.505)
        [(cyl(s, (x+d.x, y+d.y, .782), (x+d.x, y+d.y, .790), .10, None, 20, PAINT, IVO), slice_(s, x+d.x, y+d.y, .792, t, CRUST), slice_(s, x+d.x+.01, y+d.y+.01, .812, t+.2, (.62, .42, .20))) for t, d in ((t, D2(t)*1.08) for t in (.25, 2.4, 4.2))]
        [sheet(s, 2.35+.5*i, Y+.52, .785, .3*i, PAPER, .07, .10, 4) for i in range(3)]; duck(s, *desk(2, .30, .06)[:2], .778, -.6, .7); cap(s, x-1.52, y-.53, .615, .5, (.03, .05, .12))
    elif kind == 'B':
        # full alarm, everybody came, it was toast
        T = 9.72; [slice_(s, T, Y+.30+e*.042, 1.075, 0, BURNT_, True) for e in (-1, 1)]; [slice_(s, a, b, z, k.uniform(0, 6), BURNT_) for a, b, z in ((T-.32, Y+.42, .921), (T+.02, Y+.52, .921), (T-.34, Y+.40, .936), (9.95, -1.75, .003), (9.4, -1.6, .003))]
        for i, (a, b) in enumerate(((9.10, -1.95), (8.85, -1.60), (9.55, -1.30), (10.25, -1.45), (10.75, -1.80), (10.60, -1.15), (8.45, -1.20))): exting(s, a, b, math.atan2(T-a, b+2.9)+1.2+.3*i)
        for a, b, c in ((9.95, -1.95, MINT), (10.40, -1.95, RASP), (8.10, -1.85, SKYB)): pods.bucket(s, a, b, c); cyl(s, (a, b, .17), (a, b, .19), .123, None, 18, PAINT, SKYB)
        [helmet(s, a, b, z, r, c) for a, b, z, r, c in ((9.70, 2.12, .45, .4, MARI), (10.95, 2.10, .45, -.5, MARI), (10.25, 1.35, .432, 2.0, RASP), (8.55, -2.60, .922, 1, MARI), (x+1.52*math.cos(.35), y+1.52*math.sin(.35), .615, 1.2, MARI))]
        # the report, the medal for the toaster, the hose
        s.mat(M.Translation((8.15, .20, 0)) @ M.Rotation(-.75, 4, 'Z')); [cyl(s, (e*.34, .02, 0), (e*.26, .06, 1.88), .014, None, 7, PAINT, STL) for e in (-1, 1)]; cyl(s, (0, .60, 0), (0, .09, 1.80), .014, None, 7, PAINT, STL); box(s, (0, .035, 1.32), (.84, .02, 1.04), PAINT, CHAR); box(s, (0, .014, 1.30), (.78, .02, .96), PAINT, PAPER); [text(s, t, q, (0, .003, 1.30+d), F_S, UP, PAINT, c, 1) for t, q, d, c in (('IT WAS TOAST', .085, .35, REDD), ('Alarms: 15', .062, .20, CHAR), ('Firefighters: 41', .062, .10, CHAR), ('Fires: 0', .062, .0, CHAR), ('Toast saved: 0', .062, -.10, CHAR), ('Well done everyone', .055, -.30, RASP))]; s.mat(M())
        R = [V((8.7-.085*i, -1.72+.26*math.sin(i*.24), .03)) for i in range(76)]; tube(s, R, .028, MARI, 8); cyl(s, R[-1], R[-1]+V((-.20, 0, .01)), .022, .035, 12, PAINT, BRASS)
        for i, (a, b, z) in enumerate(((-7.85, .30, .505), (-5.42, 1.54, .505), (-7.85, -.98, .505))): helmet(s, a, b, z, 1.2+i, MARI)
        [sheet(s, k.uniform(-10.8, -9.6), k.uniform(-1.6, 1.6), .004, k.uniform(0, 6), PAPER, .09, .12, 4) for _ in range(9)]; [sheet(s, k.uniform(-1.6, .8), k.uniform(-1.2, 2.2), .010, k.uniform(0, 6), PAPER, .09, .12, 4) for _ in range(8)]
        sign(s, (9.62, Y+.012, 1.28), F_N, .74, .24, [('THIS IS A TOASTER', .055, .035, REDD), ('it does this', .046, -.055, CHAR)], IVO); cat(s, 10.75, 2.24, .425)
    else:
        # crazy golf, nine holes, five of them allowed
        golf(s, -8.9, -2.62, -5.6, -2.02, (-8.55, -2.32, '1')); s.face([(-7.35, -2.61, .0145), (-6.9, -2.61, .13), (-6.9, -2.03, .13), (-7.35, -2.03, .0145)], CLOTH, GRASS); s.face([(-6.9, -2.61, .13), (-6.45, -2.61, .0145), (-6.45, -2.03, .0145), (-6.9, -2.03, .13)], CLOTH, GRASS); [s.face([(-7.35, q, .0145), (-6.45, q, .0145), (-6.9, q, .13)][::e], PAINT, IVO) for q, e in ((-2.61, 1), (-2.03, -1))]
        golf(s, -11.25, -1.55, -9.75, 1.75, (-10.5, 1.35, '2')); [box(s, (-10.95+.62*(i % 2)+.14, -.75+.65*i, .055), (.72, .06, .08), PAINT, RASP, .006) for i in range(3)]; duck(s, -10.05, 1.30, .015, .5, 1.4); duck(s, -10.95, 1.42, .015, -.6, .9)
        golf(s, 5.0, -1.30, 8.6, -.45, (8.25, -.88, '3')); windmill(s, 6.9, -.875, -math.pi/2)
        x, y = TAB; [gball(s, x+1.05*math.cos(t), y+1.05*math.sin(t), .781, c) for t, c in ((2.2, PINK_), (2.35, MARI), (5.2, IVO))]
        # hole four goes up onto the platform and into a mug; five is the big red button
        extrude(s, [(-2.22, .30, .004), (-1.35, .30, .004), (-2.22, .30, .182)], (0, .60, 0), CLOTH, GRASS); quad(s, -3.02, .30, -2.24, .90, .185, CLOTH, GRASS); s.mat(M.Translation((-2.62, .62, .225)) @ M.Rotation(math.pi/2, 4, 'Y')); cyl(s, (0, 0, -.05), (0, 0, .06), .042, .046, 14, PAINT, SKYB, False); cyl(s, (0, 0, -.052), (0, 0, -.048), .042, None, 14, PAINT, SKYB); s.mat(M()); flag(s, -2.86, .60, .185, '4'); flag(s, -3.83, 2.42, .18, '5'); label(s, (-1.33, .60, .10), F_E, .50, 'HOLE 4: UP', IVO, CHAR, .05)
        for a, b, z, c in ((-8.1, -2.2, .016, PINK_), (-6.1, -2.4, .016, IVO), (-10.2, -1.2, .016, MARI), (7.75, -.70, .016, IVO), (5.4, -.9, .016, SKYB), (-1.0, .62, .003, RASP), (.2, 1.55, .003, IVO), (3.9, 1.95, .003, PINK_)): gball(s, a, b, z, c)
        # golf bag, clubs, caps, score sheet, teddy caddies
        a, b = -.35, 2.02; cyl(s, (a, b, .02), (a, b+.10, .82), .13, .15, 18, CLOTH, RASP); torus(s, (a, b+.10, .82), EAST, NORTH, .15, .015, MARI, 20, 5); cyl(s, (a, b+.1, .80), (a, b+.1, .805), .14, None, 16, PAINT, CHAR); [(cyl(s, (a+.08*math.cos(t), b+.10+.08*math.sin(t), .75), (a+.14*math.cos(t), b+.13+.12*math.sin(t), 1.10+.05*(i % 3)), .009, None, 7, PAINT, STL), box(s, (a+.14*math.cos(t), b+.13+.12*math.sin(t), 1.12+.05*(i % 3)), (.11, .035, .045), PAINT, (BRASS, CHAR)[i % 2], .008)) for i, t in enumerate((0, 1.2, 2.5, 3.8, 5.1))]
        club(s, .15, 2.30, 0, 0, .22); bear(s, -.90, 2.20, 0, .1, (.46, .25, .10), 1.7); bear(s, .32, 2.10, 0, -.3, (.70, .55, .38), 1.3); cap(s, x-1.52, y-.53, .615, .5, IVO)
        s.mat(M.Translation((4.55, 2.45, 0)) @ M.Rotation(-.15, 4, 'Z')); [cyl(s, (e*.34, .02, 0), (e*.26, .06, 1.88), .014, None, 7, PAINT, STL) for e in (-1, 1)]; cyl(s, (0, .34, 0), (0, .09, 1.80), .014, None, 7, PAINT, STL); box(s, (0, .035, 1.32), (.84, .02, 1.04), PAINT, CHAR); box(s, (0, .014, 1.30), (.78, .02, .96), PAINT, PAPER); [text(s, t, q, (d1, .003, 1.30+d), F_S, UP, PAINT, c, 1) for t, q, d1, d, c in (('GOLF', .13, 0, .34, GRASS), ('Iris', .066, -.17, .17, CHAR), ('19', .066, .20, .17, CHAR), ('Hugo', .066, -.17, .06, CHAR), ('24', .066, .20, .06, CHAR), ('The cat', .066, -.17, -.05, CHAR), ('ate it', .066, .20, -.05, CHAR), ('Dave', .066, -.17, -.16, REDD), ('212', .066, .20, -.16, REDD), ('Ship still OK?  Yes', .050, 0, -.35, RASP))]; s.mat(M())
        cat(s, BOSS[0]+.62, BOSS[1], .685); [cyl(s, (*desk(i, u, .06)[:2], .778), (*desk(i, u, .06)[:2], .87), .036, .04, 12, PAINT, c) for i, u, c in ((0, .42, MARI), (4, -.42, MINT), (5, .42, IVO))]
def flag(s, x, y, z, n): cyl(s, (x, y, z), (x, y, z+.72), .006, None, 7, PAINT, IVO); f = V((x, y, z)); extrude(s, [f+UP*.72+NORTH*.004, f+UP*.52+NORTH*.004, f+UP*.62+EAST*.24+NORTH*.004], (0, -.008, 0), PAINT, RASP); [text(s, n, .10, f+UP*.605+EAST*.065+SOUTH*e*.0055, F_S if e > 0 else F_N, UP, PAINT, IVO, 1) for e in (-1, 1)]
LAMPS = [((-10.4, 0, 2.75), .70, 6, 'b'), ((-7.4, 0, 2.80), .90, 7, 'w'), ((-4.2, .2, 2.80), .85, 7, 'w'), ((-.8, -.3, 2.80), .90, 7, 'w'), ((2.45, .5, 1.75), .35, 4, 'b'), ((3.4, -.8, 2.80), .85, 7, 'w'), ((6.6, 0, 2.80), .90, 7, 'w'), ((9.9, -.4, 2.75), 1.0, 7, 'w')]
VIEWS = {'door': ((.3, -2.2, 1.7), (-6.5, 1.0, 1.2), 11, 0), 'east': ((-.5, -1.5, 1.7), (6.5, .4, 1.2), 11, 0), 'boss': ((-2.5, 1.9, 1.88), (-10.5, -.5, 1.4), 12, 0), 'con': ((-4.95, -1.5, 1.7), (-7.8, .6, 1.0), 13, 0), 'tag': ((-5.5, -.0, 1.7), (-5.0, -3, 1.6), 11, 0), 'tubes': ((-1.6, -.9, 1.7), (-2.7, -3, 1.45), 12, 0), 'logs': ((-9.3, -.7, 1.7), (-9.5, -3, 1.35), 11, 0), 'holo': ((.4, -1.5, 1.7), (2.5, .5, 1.25), 13, 0), 'switch': ((4.6, -.7, 1.7), (3.1, -3, 1.35), 12, 0), 'alarm': ((7.6, -.6, 1.7), (6.4, -3, 1.7), 12, 0), 'map': ((8.1, -.6, 1.7), (11.8, .2, 1.8), 11, 0),
         'toast': ((8.9, -.35, 1.7), (9.9, -2.4, .85), 13, 1), 'toast2': ((6.3, -2.0, 1.7), (9.6, 1.2, 1.0), 12, 1), 'golf1': ((-4.6, -2.1, 1.7), (-9.6, -1.5, .4), 13, 2), 'golf2': ((3.9, -1.9, 1.7), (8.6, -.2, .6), 13, 2), 'golf3': ((.9, -.6, 1.7), (-3.4, 1.2, .6), 13, 2), 'golf4': ((-9.3, -1.9, 1.7), (-10.9, 1.4, .5), 13, 2)}
