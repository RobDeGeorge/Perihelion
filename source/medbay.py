"""Medbay: a curtained ward of three beds at one end, triage and an autodoc pod by the door, and a glass-walled operating theatre at the other end.
Room space as in mess.py, x from -11.85 to 11.85. Three settings (A quiet watch, B emergency, C quarantine) share one room."""
import mess
from mess import *
from bridge import chair, station, part, frame_of, CASE
HX = 11.85; WINX = [1.6*(i-3) for i in range(8)]; WALL_Y = -HY+.06; Y1 = HY-.08; NAVY = NAVY_
WHITE_ = (.86, .88, .87); PALE = (.70, .75, .74); MINT = (.36, .60, .54); TEAL_ = (.06, .30, .30); GREENC = (.05, .42, .22); SHEET = (.80, .84, .86); BLANKET = (.16, .38, .44); REDP = (.62, .05, .04); AMBER = (.72, .36, .04); SCRUB = (.10, .36, .34)
BEDS = (-9.6, -6.4, -3.2); GX = 5.75; TX, TY = 8.75, .15; POD = (2.9, 1.80); COLOUR = {'w': [1, .96, .90], 'c': [.82, .93, 1], 'g': [.45, 1, .80]}
W = lambda x, z: V((x, WALL_Y, z))
def cross(s, o, right, up, r, c=GREENC): n = V(right).cross(V(up)); obox(s, V(o), V(right), V(up), n, r, r*.34, .008, PAINT, c); obox(s, V(o), V(right), V(up), n, r*.34, r, .0081, PAINT, c)
def limb(s, pts, r, c=WHITE_, j=MINT):
    """jointed arm: tapering tubes with a drum at every joint"""
    P = [V(p) for p in pts]
    for i, (a, b) in enumerate(zip(P, P[1:])): k = r*(1-.13*i); cyl(s, a, b, k, k*.86, 12, PAINT, c)
    for i, p in enumerate(P[1:-1]): blob(s, p, (r*(1.35-.13*i),)*3, PAINT, j, 1, 12)
def castor(s, x, y): cyl(s, (x-.02, y, .045), (x+.02, y, .045), .045, None, 12, PAINT, BLK); cyl(s, (x, y, .05), (x, y, .13), .012, None, 6, PAINT, STEEL)
def bottle(s, x, y, z, h, r, c, cap=WHT): cyl(s, (x, y, z), (x, y, z+h*.78), r, None, 10, PAINT, c); cyl(s, (x, y, z+h*.78), (x, y, z+h), r*.62, None, 10, PAINT, cap); cyl(s, (x, y, z+h*.2), (x, y, z+h*.55), r*1.02, None, 10, PAINT, WHT, False)

def room(s, col):
    s.fine = (.8, 1.2); mint = (.78, .83, .82)
    shell(s, col, HX, None, mint, TEAL_, (PAINT, (.46, .53, .52)), SKIN); windows(s, col, HX, WINX, mint, WHITE_, SKIN)
    ceiling(s, HX, 0, [-9.6, -4.8, 4.0, 9.6], range(-3, 4), [-8, -4.8, -1.6, 1.6, 4.8, 8.0], (PALE, PALE, PALE), (SKIN, WHITE_), ((-1.85, .07, WHITE_), (-1.68, .05, GREENC), (1.72, .05, (.10, .30, .55)), (1.86, .07, WHITE_)), SKIN)
    floor(s); [ward_bed(s, col, x, i) for i, x in enumerate(BEDS)]; curtains(s); ward_end(s, col); pharmacy(s, col); sink(s, col); triage(s, col); autodoc(s, col); partition(s, col); theatre(s, col)
    # dado, and the room's name
    for a, b in ((-9.9, -1.35), (1.35, 11.8)): box(s, ((a+b)/2, WALL_Y+.012, 1.10), (b-a, .024, .07), PAINT, TEAL_)
    text(s, 'MEDBAY', .20, W(0, 2.80)+NORTH*.003, F_N, UP, PAINT, TEAL_, 2); cross(s, W(-.85, 2.80), F_N, UP, .11); cross(s, W(.85, 2.80), F_N, UP, .11)

def floor(s):
    for i in range(1, 12): x = -HX+i*2*HX/12; s.face([(x-.006, -2.94, .003), (x+.006, -2.94, .003), (x+.006, Y1, .003), (x-.006, Y1, .003)], PAINT, (.26, .32, .32))
    for y in (-1.4, .55): s.face([(-HX+.05, y-.006, .003), (HX-.05, y-.006, .003), (HX-.05, y+.006, .003), (-HX+.05, y+.006, .003)], PAINT, (.26, .32, .32))
    L = lambda a, b, c: s.face([(min(a[0], b[0])-.05, min(a[1], b[1])-.05, .005), (max(a[0], b[0])+.05, min(a[1], b[1])-.05, .005), (max(a[0], b[0])+.05, max(a[1], b[1])+.05, .005), (min(a[0], b[0])-.05, max(a[1], b[1])+.05, .005)], PAINT, c)
    L((-.10, -2.7), (-.10, -.70), (.08, .30, .55)); L((-10.2, -.60), (-.10, -.60), (.08, .30, .55)); L((.10, -2.7), (.10, -.70), REDP); L((.10, -.60), (5.4, -.60), REDP)     # follow blue to the ward, red to the theatre
    text(s, 'WARD', .20, (-1.2, -.36, .006), EAST, NORTH, PAINT, (.08, .30, .55), 1); text(s, 'THEATRE', .20, (1.35, -.36, .006), EAST, NORTH, PAINT, REDP, 1)

def ward_bed(s, col, x, i):
    y0, y1 = .78, 2.72
    box(s, (x, 1.80, .08), (.62, 1.30, .08), PAINT, GUN, .02); [castor(s, x+a*.30, y) for a in (-1, 1) for y in (1.12, 2.48)]; solid(s, None, (x-.20, 1.35, .12), (x+.20, 2.25, .46), PAINT, WHITE_, .04); box(s, (x, 1.75, .50), (.90, 1.96, .08), PAINT, WHITE_, .025); box(s, (x, 1.75, .50), (.92, 1.80, .025), PAINT, MINT)
    box(s, (x, 1.36, .60), (.82, 1.16, .13), CLOTH, SHEET, .04); d = V((0, math.cos(.42), math.sin(.42))); o = V((x, 1.95, .60)); obox(s, o+d*.40-V((0, 0, .06)), EAST, d, EAST.cross(d), .41, .42, .13, CLOTH, SHEET, .04)
    blob(s, o+d*.60+EAST.cross(d)*.12, (.27, .17, .07), CLOTH, WHT, .7, 14); cyl(s, o+d*.35-V((0, 0, .05)), (x, 2.20, .50), .025, None, 8, PAINT, STEEL)
    for a in (-1, 1):
        q = x+a*.47; cyl(s, (q, 1.05, .78), (q, 1.85, .78), .016, None, 8, PAINT, STEEL); cyl(s, (q, 1.05, .68), (q, 1.85, .68), .010, None, 8, PAINT, STEEL); [cyl(s, (q, y, .50), (q, y, .78), .014, None, 8, PAINT, STEEL) for y in (1.05, 1.45, 1.85)]
    solid(s, None, (x-.45, y0-.05, .42), (x+.45, y0, 1.0), PAINT, WHITE_, .02); box(s, (x, y0-.025, 1.01), (.92, .07, .04), PAINT, MINT, .012); display(s, 'life' if i != 1 else 'log', (x-.22, y0-.05, .78), F_S, UP, .26, .26, 0, .012); box(s, (x+.18, y0-.058, .76), (.24, .014, .32), PAINT, (.42, .32, .22)); box(s, (x+.18, y0-.068, .75), (.21, .008, .27), PAINT, WHT); box(s, (x+.18, y0-.072, .90), (.08, .02, .03), PAINT, STEEL)
    text(s, f'{i+1}', .11, (x+.38, y0-.051, .94), F_S, UP, PAINT, TEAL_, 2); cbox(col, (x-.48, y0-.08, 0), (x+.48, Y1, .95))
    # service panel on the wall behind: gas, power, call button, reading light
    box(s, (x, Y1-.03, 1.02), (1.60, .06, .30), PAINT, WHITE_, .015); box(s, (x, Y1-.035, 1.185), (1.60, .07, .02), STRIP)
    for q, c in enumerate(((.10, .30, .55), WHT, GREENC, AMBER)): p = V((x-.68+q*.13, Y1-.06, 1.02)); cyl(s, p, p-NORTH*.03, .038, None, 14, PAINT, c); cyl(s, p-NORTH*.03, p-NORTH*.045, .018, None, 10, PAINT, STEEL)
    keys(s, (x+.55, Y1-.061, 1.02), F_S, UP, .26, .16, 5, 3, .4)
    # monitor on an arm at the pier beside the window
    p = x+.80; limb(s, [(p, Y1, 1.62), (p, Y1-.22, 1.62), (p, Y1-.24, 1.78)], .028, STEEL, GUN); display(s, 'vitals', (p, Y1-.30, 1.86), F_S, UP, .60, .30, 7, .018); box(s, (p, Y1-.27, 1.84), (.62, .05, .36), PAINT, WHITE_, .015)
    # drip stand and pump
    q = x-.68; [cyl(s, (q, 2.35, .06), (q+.20*math.cos(a), 2.35+.20*math.sin(a), .05), .012, None, 6, PAINT, STEEL) for a in (.3, 1.57, 2.8, 4.0, 5.4)]; cyl(s, (q, 2.35, .05), (q, 2.35, 1.95), .012, None, 8, PAINT, STEEL); cyl(s, (q-.13, 2.35, 1.93), (q+.13, 2.35, 1.93), .008, None, 6, PAINT, STEEL)
    for a, c in ((-.11, (.70, .78, .80)), (.11, (.55, .06, .05) if i == 1 else (.76, .70, .40))): box(s, (q+a, 2.35, 1.77), (.12, .045, .22), PAINT, c, .02); box(s, (q+a, 2.325, 1.78), (.08, .004, .10), PAINT, WHT); cyl(s, (q+a, 2.35, 1.66), (q+a*.3, 2.33, 1.40), .005, None, 5, PAINT, WHT)
    box(s, (q, 2.31, 1.28), (.16, .12, .24), PAINT, WHITE_, .015); keys(s, (q, 2.249, 1.24), F_S, UP, .11, .10, 3, 3, .5); box(s, (q, 2.248, 1.34), (.10, .004, .04), GREEN); limb(s, [(q, 2.33, 1.17), (q+.10, 2.28, .85), (x-.25, 2.0, .80)], .005, WHT, WHT)
    # locker
    solid(s, col, (x+.62, 2.42, .05), (x+1.04, Y1, .80), PAINT, WHITE_, .02); [box(s, (x+.83, 2.41, z), (.36, .02, .20), PAINT, MINT, .006) or box(s, (x+.83, 2.395, z+.04), (.12, .02, .02), PAINT, STEEL) for z in (.22, .44, .66)]; box(s, (x+.83, 2.66, .815), (.46, .52, .03), PAINT, PALE, .01)
def curtains(s):
    for x in (-8.0, -4.8, -1.75):
        cyl(s, (x, .62, 2.42), (x, Y1, 2.42), .016, None, 8, PAINT, STEEL); [cyl(s, (x, y, 2.42), (x, y, 3.3 if y < 2.05 else CEIL), .010, None, 6, PAINT, STEEL) for y in (.70, 1.9)]
        a, b = (1.35, 2.85) if x != -4.8 else (2.05, 2.85); n = 60
        surf(s, lambda u, v: V((x+.045*math.sin(u*(b-a)*34)*(1-.25*v), a+(b-a)*u, 2.38-1.98*v)), n, 1, CLOTH, (.22, .50, .48), True); [cyl(s, (x, a+(b-a)*(k+.5)/8, 2.37), (x, a+(b-a)*(k+.5)/8, 2.44), .022, None, 8, PAINT, WHT) for k in range(8)]

def ward_end(s, col):
    x = -HX+.05; box(s, (x+.02, 1.0, 1.78), (.04, 2.9, 1.10), PAINT, PALE, .01); display(s, 'body', (x+.04, 1.88, 1.80), F_E, UP, .92, .92, 0, .03); display(s, 'scan', (x+.04, .86, 1.80), F_E, UP, .92, .92, 0, .03); display(s, 'log', (x+.04, .06, 1.98), F_E, UP, .50, .50, 5)
    # blood and organ cold store
    solid(s, col, (x, -2.90, 0), (x+.62, -1.10, 2.15), SKIN, WHITE_, .02); f = x+.62
    for i in range(2):
        y = -2.45+i*.90; box(s, (f+.005, y, 1.18), (.03, .80, 1.60), PAINT, CASE, .01); [s.face([(f+.028, y-.34, .46), (f+.028, y+.34, .46), (f+.028, y+.34, 1.92), (f+.028, y-.34, 1.92)][::k], GLASS) for k in (1, -1)]; box(s, (f+.03, y+(.36 if i == 0 else -.36), 1.18), (.04, .025, .5), PAINT, STEEL)
        for z in range(4):
            box(s, (f+.022, y, .50+z*.36), (.008, .68, .02), STRIP if z == 3 else PAINT, STEEL)
            for q in range(5): box(s, (f+.023, y-.26+q*.13, .64+z*.36), (.008, .10, .17), PAINT, ((.45, .02, .02), (.62, .05, .04), (.72, .58, .20))[(q+z*2+i) % 3], .003); box(s, (f+.0275, y-.26+q*.13, .65+z*.36), (.002, .06, .06), PAINT, WHT)
    text(s, 'BLOOD   4 C', .10, (f+.004, -2.0, 2.05), F_E, UP, PAINT, REDP, 1)
    # oxygen bottles in a rack
    for i in range(3): y = -.75+i*.27; cyl(s, (x+.17, y, .05), (x+.17, y, 1.05), .11, None, 14, PAINT, (WHITE_, (.10, .30, .55), WHITE_)[i]); blob(s, (x+.17, y, 1.05), (.11, .11, .09), PAINT, (.10, .30, .55), 1, 12); cyl(s, (x+.17, y, 1.12), (x+.17, y, 1.22), .025, None, 8, PAINT, OCH)
    [box(s, (x+.17, -.48, z), (.28, .86, .04), PAINT, STEEL, .01) for z in (.35, .80)]; cbox(col, (x, -.92, 0), (x+.34, -.05, 1.2))

def shelf_bottles(s, x0, x1, y, z, k):
    x = x0+.05
    while x < x1-.05: r = k.uniform(.022, .042); h = k.uniform(.09, .20); bottle(s, x+r, y+k.uniform(-.03, .03), z, h, r, k.choice(((.45, .20, .05), (.10, .30, .32), (.75, .76, .72), (.62, .05, .04), (.12, .25, .50), (.45, .20, .05))), k.choice((WHT, BLK, WHT))); x += 2*r+k.uniform(.008, .03)
def pharmacy(s, col):
    a, b = -9.7, -5.4; y = WALL_Y; k = random.Random(8); solid(s, col, (a, y, 0), (b, y+.55, .90), HULL, WHITE_); box(s, ((a+b)/2, y+.28, .92), (b-a+.04, .60, .04), PAINT, PALE, .01); n = 6; w = (b-a)/n
    for i in range(n):
        x = a+(i+.5)*w; [box(s, (x, y+.56, z), (w-.04, .025, h), SKIN, MINT if (i+j) % 3 == 0 else (.74, .80, .79), .008) or box(s, (x, y+.585, z+h/2-.06), (.20, .025, .02), PAINT, STEEL) for j, (z, h) in enumerate(((.24, .36), (.56, .22), (.77, .16)))]
    z0, z1, D = 1.32, 2.42, .34; box(s, ((a+b)/2, y+.01, (z0+z1)/2), (b-a, .02, z1-z0), PAINT, WHITE_); [box(s, ((a+b)/2, y+D/2, z), (b-a, D, .03), PAINT, WHITE_) for z in (z0, z1)]; [box(s, (a+i*w, y+D/2, (z0+z1)/2), (.025, D, z1-z0), PAINT, WHITE_) for i in range(n+1)]; box(s, ((a+b)/2, y+.24, z1-.02), (b-a-.1, .03, .012), STRIP); box(s, ((a+b)/2, y+.24, z0-.02), (b-a-.1, .04, .012), STRIP)
    cbox(col, (a, y, z0), (b, y+D, z1))
    for i in range(n):
        x0, x1 = a+i*w+.02, a+(i+1)*w-.02; [box(s, ((x0+x1)/2, y+.16, z), (x1-x0, .26, .015), PAINT, STEEL) for z in (1.68, 2.04)]; [shelf_bottles(s, x0, x1, y+.17, z, k) for z in (1.337, 1.689, 2.049)]
        q = [(x1, y+D+.004, z0+.02), (x0, y+D+.004, z0+.02), (x0, y+D+.004, z1-.02), (x1, y+D+.004, z1-.02)]; s.face(q, GLASS); s.face(q[::-1], GLASS); box(s, (x1-.05, y+D+.012, 1.80), (.02, .02, .16), PAINT, STEEL)
    text(s, 'PHARMACY', .13, W((a+b)/2, 2.56)+NORTH*.003, F_N, UP, PAINT, TEAL_, 2)
    # on the counter: microscope, centrifuge, sample rack, terminal
    x = -9.1; box(s, (x, y+.28, .96), (.20, .26, .04), PAINT, WHITE_, .012); box(s, (x, y+.18, 1.09), (.06, .07, .24), PAINT, WHITE_, .012); cyl(s, (x, y+.20, 1.20), (x, y+.34, 1.06), .030, .022, 12, PAINT, CASE); cyl(s, (x, y+.20, 1.20), (x, y+.12, 1.28), .024, None, 12, PAINT, CASE); box(s, (x, y+.33, 1.0), (.14, .12, .012), PAINT, CASE); box(s, (x, y+.33, 1.008), (.03, .03, .004), BAY)
    x = -8.4; cyl(s, (x, y+.28, .94), (x, y+.28, 1.12), .17, .16, 24, PAINT, WHITE_); cyl(s, (x, y+.28, 1.12), (x, y+.28, 1.135), .14, None, 24, PAINT, CASE); keys(s, (x, y+.452, 1.01), F_N, UP, .16, .05, 5, 1, .6)
    for q in range(8): bx = -7.85+q*.045; cyl(s, (bx, y+.28, .97), (bx, y+.28, 1.09), .012, None, 8, PAINT, ((.55, .04, .03), (.70, .55, .15), (.10, .40, .30))[q % 3]); cyl(s, (bx, y+.28, 1.09), (bx, y+.28, 1.11), .014, None, 8, PAINT, WHT)
    box(s, (-7.69, y+.28, .985), (.42, .08, .05), PAINT, STEEL); display(s, 'mail', (-6.9, y+.20, 1.13), F_N, UP, .30, .30, 5, .014); box(s, (-6.9, y+.17, .97), (.16, .14, .05), PAINT, GUN, .01); keys(s, (-6.9, y+.44, .942), F_N, SOUTH, .34, .13, 12, 4, .05)
def sink(s, col):
    a, b = -5.1, -2.0; y = WALL_Y; solid(s, None, (a, y, .08), (b, y+.55, .86), HULL, WHITE_); cbox(col, (a, y, 0), (b, y+.55, .92)); bx, bw = -4.3, .32; f = y+.58
    for x0, x1 in ((a-.02, bx-bw), (bx+bw, b+.02)): box(s, ((x0+x1)/2, y+.29, .895), (x1-x0, .58, .05), PAINT, STAIN, .01)
    box(s, (bx, y+.05, .895), (2*bw, .10, .05), PAINT, STAIN); box(s, (bx, f-.04, .895), (2*bw, .08, .05), PAINT, STAIN); box(s, (bx, y+.29, .885), (2*bw, .40, .012), PAINT, (.22, .24, .25)); cyl(s, (bx, y+.29, .891), (bx, y+.29, .895), .03, None, 12, PAINT, BLK)
    limb(s, [(bx, y+.07, .92), (bx, y+.07, 1.22), (bx, y+.26, 1.26), (bx, y+.27, 1.16)], .016, STEEL, STEEL); [box(s, (bx+k*.10, y+.09, .98), (.03, .14, .02), PAINT, STEEL, .005) for k in (-1, 1)]
    for i in range(4): x = a+(i+.5)*(b-a)/4; box(s, (x, f-.02, .46), ((b-a)/4-.04, .025, .70), SKIN, (.74, .80, .79) if i % 2 else MINT, .008); box(s, (x+.26, f+.005, .66), (.02, .025, .18), PAINT, STEEL)
    for i, c in enumerate((WHT, (.10, .30, .55), MINT)): x = -4.85+(0, 1.05, 1.24)[i]; box(s, (x, y+.06, 1.35), (.12, .10, .24), PAINT, WHITE_, .015); box(s, (x, y+.112, 1.30), (.05, .006, .07), PAINT, c)          # soap, gloves
    for i, c in enumerate((TEAL_, (.12, .25, .50), WHT)): box(s, (-2.35, y+.14, 1.0+i*.10), (.26, .20, .09), PAINT, c, .006); box(s, (-2.35, y+.242, 1.0+i*.10), (.12, .004, .04), PAINT, SHEET)
    box(s, (-3.15, y+.02, 1.75), (1.02, .04, .74), PAINT, PALE); text(s, 'WASH IN. WASH OUT.', .085, (-3.15, y+.044, 2.02), F_N, UP, PAINT, TEAL_, 1)
    for i in range(4): x = -2.80-i*.235; blob(s, (x, y+.045, 1.72), (.055, .010, .075), PAINT, (.80, .55, .40), 1, 10); blob(s, (x-.035, y+.050, 1.70), (.045, .010, .060), PAINT, (.66, .42, .30), 1, 10); blob(s, (x-.02, y+.050, 1.83), (.014, .008, .020), PAINT, (.12, .40, .62), 1, 8); text(s, str(i+1), .06, (x, y+.044, 1.52), F_N, UP, PAINT, BLK, 1)
    x = -1.72; solid(s, col, (x-.17, y+.02, 0), (x+.17, y+.36, .62), PAINT, OCH, .03); box(s, (x, y+.19, .64), (.37, .37, .05), PAINT, GUN, .015); text(s, 'SHARPS', .06, (x, y+.363, .40), F_N, UP, PAINT, BLK, 1)

def triage(s, col):
    station(s, col, 3.05, -2.14, 0, 2.9, [[(-.36, 'rota', .84), (.44, 'life', .42)]], math.pi, .78); chair(s, col, 2.75, -1.86, 0, math.pi, SCRUB)
    box(s, (3.05, WALL_Y+.02, 2.02), (2.9, .04, .92), PAINT, PALE); display(s, 'vitals', (3.75, WALL_Y+.04, 2.06), F_N, UP, 1.30, .65, 8, .025); display(s, 'decks', (2.62, WALL_Y+.04, 2.06), F_N, UP, .62, .62, 5, .025); keys(s, (1.95, WALL_Y+.041, 2.06), F_N, UP, .30, .40, 4, 6, .4)
    x = 5.18; solid(s, col, (x-.36, WALL_Y, 0), (x+.36, WALL_Y+.40, 2.1), SKIN, WHITE_, .02); box(s, (x, WALL_Y+.41, 1.45), (.60, .02, .95), PAINT, REDP, .01); cross(s, (x, WALL_Y+.422, 1.62), F_N, UP, .14, WHT); text(s, 'CRASH KIT', .075, (x, WALL_Y+.422, 1.25), F_N, UP, PAINT, WHT, 1); box(s, (x, WALL_Y+.42, .50), (.56, .02, .72), SKIN, MINT, .01); box(s, (x+.2, WALL_Y+.44, .62), (.02, .03, .2), PAINT, STEEL)

def autodoc(s, col):
    """treatment pod: padded couch in a lit shell; the glass lid is in the settings"""
    X, Y = POD; L = 1.28; cbox(col, (X-L-.12, Y-.60, 0), (X+L+.12, Y+.60, 1.30))
    solid(s, None, (X-L*.72, Y-.34, 0), (X+L*.72, Y+.34, .34), HULL, GUN); box(s, (X, Y, .02), (2*L*.86, .92, .04), PAINT, CASE)
    H = lambda t: V((0, -.56*math.cos(t), -.42*math.sin(t)))                    # half-round tub
    surf(s, lambda u, v: V((X-L+2*L*u, Y, .80))+H(math.pi*(1-v)), 10, 14, PAINT, WHITE_); surf(s, lambda u, v: V((X-L+.06+(2*L-.12)*u, Y, .80))+H(math.pi*v)*.90, 10, 14, PAINT, (.60, .68, .68))
    for k in (-1, 1): box(s, (X, Y+k*.535, .815), (2*L, .075, .05), PAINT, MINT, .015); box(s, (X, Y+k*.485, .80), (2*L-.3, .02, .02), STRIP)
    for k in (-1, 1):
        x = X+k*L; n = 20; P = [(Y+.60*math.cos(a), .80+(.46 if math.sin(a) < 0 else .54)*math.sin(a)) for a in [2*math.pi*i/n for i in range(n)]]; A, B = x-k*.02, x+k*.14
        for x_, sg in ((A, -k), (B, k)): q = [(x_, y, z) for y, z in P]; s.face(q if sg > 0 else q[::-1], PAINT, WHITE_)
        for a, b in zip(P, P[1:]+P[:1]): f = [(A, *a), (A, *b), (B, *b), (B, *a)]; n_ = (V(f[1])-V(f[0])).cross(V(f[2])-V(f[1])); s.face(f if n_.dot(V((0, a[0]-Y, a[1]-.80))) > 0 else f[::-1], PAINT, MINT)
    display(s, 'body', (X+L+.14, Y, .92), F_E, UP, .46, .46, 5); display(s, 'life', (X-L-.14, Y, .92), F_W, UP, .46, .46, 5)
    box(s, (X, Y, .56), (2*L-.24, .74, .12), CLOTH, SCRUB, .04); [box(s, (X-.90+i*.45, Y, .64), (.42, .70, .07), CLOTH, shade(SCRUB, 1.25), .03) for i in range(5)]; blob(s, (X-.92, Y, .71), (.16, .24, .06), CLOTH, SHEET, .8, 12)
    # control rail along the front
    box(s, (X, Y-.56, .58), (1.70, .14, .24), PAINT, WHITE_, .03); display(s, 'vitals', (X-.42, Y-.632, .585), F_S, UP, .42, .19, 0, .010); keys(s, (X+.14, Y-.632, .585), F_S, UP, .44, .15, 9, 3, .45); [cyl(s, (X+.50+q*.12, Y-.63, .585), (X+.50+q*.12, Y-.66, .585), .035, None, 14, (GREEN, PAINT, RED)[q], OCH) for q in range(3)]
    text(s, 'AUTODOC', .09, (X, Y-.6315, .725), F_S, UP, PAINT, TEAL_, 1)
    # gantry with folded arms above the pod
    for k in (-1, 1): cyl(s, (X+k*1.0, Y, 2.18), (X+k*1.0, Y, 3.32), .045, None, 12, PAINT, STEEL); cyl(s, (X+k*1.0, Y, 3.26), (X+k*1.0, Y, 3.32), .10, None, 16, PAINT, MINT); cyl(s, (X+k*1.0-.06, Y, 2.18), (X+k*1.0+.06, Y, 2.18), .085, None, 14, PAINT, GUN)
    cyl(s, (X-1.15, Y, 2.18), (X+1.15, Y, 2.18), .06, None, 14, PAINT, WHITE_)
    for x, a in ((-.62, .18), (-.05, -.16), (.58, .15)): box(s, (X+x, Y, 2.12), (.20, .20, .16), PAINT, MINT, .03); limb(s, [(X+x, Y, 2.05), (X+x+a, Y-.16, 1.86), (X+x-a*.5, Y+.10, 1.68), (X+x, Y, 1.56)], .035); cyl(s, (X+x, Y, 1.56), (X+x, Y, 1.47), .016, .003, 8, PAINT, STEEL)
    pipe_ = [(X-L-.05, Y+.45, .60), (X-L-.05, Y+.90, .50), (X-L-.05, Y1, .50)]; limb(s, pipe_, .05, GUN, GUN); limb(s, [(X+L+.05, Y+.45, .60), (X+L+.05, Y+.9, .40), (X+L+.05, Y1, .40)], .05, (.10, .30, .55), GUN)

def pane(s, x, y0, y1, z0, z1):
    q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; s.face(q, GLASS); s.face(q[::-1], GLASS)
def partition(s, col):
    x = GX; D0, D1 = -1.25, .15; Z = 2.35                         # doorway
    for a, b in ((WALL_Y, D0), (D1, Y1)):
        box(s, (x, (a+b)/2, .28), (.09, b-a, .56), HULL, WHITE_); box(s, (x, (a+b)/2, .57), (.12, b-a, .04), PAINT, TEAL_); pane(s, x, a, b, .59, Z); cbox(col, (x-.06, a, 0), (x+.06, b, CEIL)); n = max(1, round((b-a)/1.4))
        for i in range(n+1): y = min(max(a+(b-a)*i/n, a+.035), b-.035); box(s, (x, y, Z/2), (.10, .07, Z), PAINT, WHITE_, .01)
        for z in (1.30, 1.42): s.face([(x+.004, a+.1, z), (x+.004, b-.1, z), (x+.004, b-.1, z+.05), (x+.004, a+.1, z+.05)], PAINT, SHEET); s.face([(x-.004, a+.1, z), (x-.004, b-.1, z), (x-.004, b-.1, z+.05), (x-.004, a+.1, z+.05)][::-1], PAINT, SHEET)
    box(s, (x, (WALL_Y+Y1)/2, Z+.11), (.16, Y1-WALL_Y, .22), PAINT, WHITE_, .015)
    for y in (-2.3, -1.4, .4, 1.4, 2.4): cyl(s, (x, y, Z+.2), (x, y, 3.32 if abs(y) < 2.1 else CEIL), .03, None, 8, PAINT, STEEL)
    m = (D0+D1)/2; box(s, (x-.085, m, Z+.11), (.012, 1.2, .16), PAINT, REDP); text(s, 'THEATRE', .11, (x-.092, m, Z+.11), F_W, UP, PAINT, WHT, 2); box(s, (x-.085, D1+.36, Z+.11), (.012, .34, .10), GREEN); text(s, 'TO WARD', .10, (x+.082, m, Z+.11), F_E, UP, PAINT, TEAL_, 1)
    # sliding leaf standing open behind the fixed glass
    a, b = D1+.02, D1+1.28; pane(s, x+.10, a, b, .08, 2.25); [box(s, (x+.10, y, 1.16), (.04, .05, 2.2), PAINT, STEEL) for y in (a+.02, b-.02)]; [box(s, (x+.10, (a+b)/2, z), (.04, b-a, .06), PAINT, STEEL) for z in (.07, 2.24)]; cbox(col, (x+.05, a, 0), (x+.14, b, 2.3)); box(s, (x+.14, a+.12, 1.1), (.03, .03, .4), PAINT, STEEL)
    keys(s, (x-.052, D0-.20, 1.15), F_W, UP, .12, .18, 3, 4, .5)

def lamp(s, x, y, z, r, mount, lean=(0, 0)):
    """theatre lamp: a dish of lit cells on a jointed arm"""
    n = V((lean[0], lean[1], -1)).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); o = V((x, y, z)); cyl(s, o-n*.10, o, r*.72, r, 32, PAINT, WHITE_); cyl(s, o, o+n*.012, r*.97, None, 32, PAINT, CASE); cyl(s, o+n*.012, o+n*.16, .018, None, 10, PAINT, STEEL)
    for k, q in ((1, 1), (6, .42), (12, .78)):
        for i in range(k if k > 1 else 0): t = 2*math.pi*(i+.5*(k == 12))/k; p = o+n*.013+(a*math.cos(t)+b*math.sin(t))*r*q; cyl(s, p, p+n*.010, r*.135, None, 12, BAY, OFF)
    limb(s, [mount, (mount[0], mount[1], z+.52), (x, y, z+.40), o-n*.08], .045)
def tools(s, x0, x1, y, z, k):
    x = x0
    while x < x1: w = k.choice((0, 1, 2)); cyl(s, (x, y-.09, z+.006), (x+k.uniform(-.008, .008), y+.07, z+.006), .005, None, 6, PAINT, STEEL); (box(s, (x, y+.09, z+.006), (.016, .05, .003), PAINT, STAIN) if w == 0 else [cyl(s, (x+q*.018, y-.115, z+.004), (x+q*.018, y-.115, z+.010), .014, None, 8, PAINT, STEEL) for q in (-1, 1)] if w == 1 else cyl(s, (x, y+.05, z+.008), (x, y+.10, z+.008), .010, .004, 8, PAINT, OCH)); x += k.uniform(.040, .062)
def trolley(s, col, x, y, k, w=.72, d=.46):
    for z in (.26, .86): box(s, (x, y, z), (w, d, .025), PAINT, STAIN, .006); [box(s, (x, y+q*d/2, z+.02), (w, .012, .03), PAINT, STEEL) for q in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): cyl(s, (x+a*(w/2-.03), y+b*(d/2-.03), .10), (x+a*(w/2-.03), y+b*(d/2-.03), .88), .013, None, 8, PAINT, STEEL); castor(s, x+a*(w/2-.03), y+b*(d/2-.03))
    box(s, (x, y, .876), (w-.06, d-.06, .006), CLOTH, (.10, .34, .40)); tools(s, x-w/2+.08, x+w/2-.08, y, .879, k); [cyl(s, (x-.18+i*.18, y, .275), (x-.18+i*.18, y, .275+.09+.03*i), .07, .075, 14, PAINT, STAIN) for i in range(3)]; cbox(col, (x-w/2, y-d/2, 0), (x+w/2, y+d/2, .9))
def theatre(s, col):
    k = random.Random(5); X, Y = TX, TY
    s.face([(GX+.2, -2.3, .004), (11.4, -2.3, .004), (11.4, 2.3, .004), (GX+.2, 2.3, .004)], PAINT, (.30, .44, .43)); ring = [(X+1.75*math.cos(2*math.pi*i/48), Y+1.45*math.sin(2*math.pi*i/48)) for i in range(48)]; [s.face([(X+(p[0]-X)*.96, Y+(p[1]-Y)*.96, .007), (*p, .007), (*q, .007), (X+(q[0]-X)*.96, Y+(q[1]-Y)*.96, .007)], PAINT, WHITE_) for p, q in zip(ring, ring[1:]+ring[:1])]
    # table
    cyl(s, (X, Y, 0), (X, Y, .06), .42, .40, 28, PAINT, STEEL); solid(s, None, (X-.22, Y-.17, .05), (X+.22, Y+.17, .70), PAINT, WHITE_, .05); box(s, (X, Y, .38), (.47, .37, .03), PAINT, MINT); box(s, (X, Y, .74), (1.70, .42, .08), PAINT, STAIN, .015)
    for x, w in ((-.86, .30), (-.36, .64), (.32, .66), (.86, .36)): box(s, (X+x, Y, .83), (w, .56, .10), CLOTH, SCRUB, .03)
    [box(s, (X+a, Y+b*.30, .77), (1.5, .025, .04), PAINT, STEEL) for a in (0,) for b in (-1, 1)]; cbox(col, (X-1.05, Y-.32, 0), (X+1.05, Y+.32, .9)); keys(s, (X+.1, Y-.171, .56), F_S, UP, .26, .10, 6, 2, .5)
    for b in (-1, 1): box(s, (X-.62, Y+b*.55, .82), (.16, .52, .06), CLOTH, SCRUB, .02); cyl(s, (X-.62, Y+b*.28, .76), (X-.62, Y+b*.70, .78), .015, None, 8, PAINT, STEEL)
    for q in ((X-.10, Y, 3.32),): cyl(s, (q[0], q[1], 3.18), q, .30, None, 24, PAINT, WHITE_); cyl(s, (q[0], q[1], 3.15), (q[0], q[1], 3.18), .32, None, 24, PAINT, MINT)
    lamp(s, X-.42, Y-.42, 2.28, .42, (X-.28, Y-.08, 3.16), (.18, .20)); lamp(s, X+.52, Y+.40, 2.36, .34, (X+.10, Y+.08, 3.16), (-.18, -.18))
    # surgical robot: three arms on a pillar at the far side of the table
    P = V((X+.15, Y+1.02, 0)); solid(s, None, (P.x-.30, P.y-.22, .05), (P.x+.30, P.y+.26, .55), PAINT, WHITE_, .05); cyl(s, P+UP*.5, P+UP*1.62, .13, .11, 18, PAINT, WHITE_); cyl(s, P+UP*1.40, P+UP*1.72, .17, None, 18, PAINT, MINT); box(s, P+V((0, -.225, .32)), (.36, .012, .18), PAINT, CASE); box(s, P+V((0, -.232, .32)), (.26, .006, .05), GREEN); cbox(col, (P.x-.32, P.y-.24, 0), (P.x+.32, P.y+.28, 1.8))
    for a, e, t in ((-.42, (-.62, -.30, 1.78), (-.30, -.88, 1.16)), (0, (.02, -.40, 2.02), (.0, -.92, 1.24)), (.42, (.64, -.28, 1.74), (.34, -.86, 1.14))): b = P+V((a*.36, -.06, 1.60)); w = P+V(t)+UP*.26; limb(s, [b, P+V(e), w, P+V(t)], .055); cyl(s, P+V(t), P+V(t)-UP*.13+V((0, -.02, 0)), .012, .003, 8, PAINT, STEEL)
    # anaesthesia machine at the head end
    x = X-1.75; y = Y+1.05; solid(s, col, (x-.30, y-.26, .08), (x+.30, y+.28, .92), PAINT, WHITE_, .03); [castor(s, x+a*.25, y+b*.22) for a in (-1, 1) for b in (-1, 1)]; box(s, (x, y-.01, .94), (.66, .58, .03), PAINT, PALE, .01); solid(s, None, (x-.28, y+.02, .95), (x+.28, y+.26, 1.62), PAINT, WHITE_, .02); display(s, 'vitals', (x, y+.02, 1.46), F_S, UP, .50, .25, 0, .012); keys(s, (x+.13, y+.019, 1.20), F_S, UP, .20, .14, 4, 3, .4)
    for q, c in enumerate((GREENC, (.10, .30, .55), OCH)): cyl(s, (x-.21+q*.075, y-.01, 1.10), (x-.21+q*.075, y-.01, 1.26), .024, None, 12, PAINT, c); [box(s, (x-.16+q*.17, y-.262, .30+z*.22), (.15, .012, .18), PAINT, MINT, .004) for z in range(3)]
    for q in (-1, 1): cyl(s, (x+q*.13, y-.12, .96), (x+q*.13, y-.12, 1.12), .06, None, 14, PAINT, (.55, .66, .68)); limb(s, [(x+q*.13, y-.12, 1.12), (x+.26, y-.38+q*.04, 1.30), (X-1.18, Y+.18+q*.05, 1.10)], .020, (.42, .55, .58), (.42, .55, .58))
    blob(s, (X-1.12, Y+.12, 1.06), (.08, .06, .05), PAINT, GREENC, 1, 10)
    trolley(s, col, X-.75, Y-1.62, k); trolley(s, col, 11.0, 1.75, k)
    # end wall: scans over the surgeon's console
    x = HX-.05; box(s, (x-.02, 0, 1.92), (.04, 4.2, 1.12), PAINT, PALE, .01); display(s, 'body', (x-.04, 1.30, 1.94), F_W, UP, .96, .96, 0, .03); display(s, 'vitals', (x-.04, -.02, 2.06), F_W, UP, 1.44, .72, 10, .03); display(s, 'scan', (x-.04, -1.34, 1.94), F_W, UP, .96, .96, 0, .03)
    solid(s, col, (x-.34, -1.9, 0), (x, 1.2, .96), HULL, WHITE_); box(s, (x-.17, -.35, .98), (.38, 3.14, .04), PAINT, PALE, .01); [box(s, (x-.35, -1.9+(i+.5)*.62, .50), (.02, .58, .82), SKIN, MINT if i % 2 else (.74, .80, .79), .008) for i in range(5)]
    for i in range(5): y = -1.6+i*.26; cyl(s, (x-.17, y, 1.0), (x-.17, y, 1.16), .10, None, 18, PAINT, STAIN); cyl(s, (x-.17, y, 1.16), (x-.17, y, 1.18), .105, None, 18, PAINT, STEEL)
    # scrub trough on the corridor side, gowns, linen store
    y = WALL_Y; a, b = 6.15, 8.05; solid(s, col, (a, y, .50), (b, y+.48, .92), PAINT, STAIN, .02); box(s, ((a+b)/2, y+.24, .925), (b-a-.12, .34, .008), PAINT, (.20, .22, .23))
    for i in range(3): x = a+.32+i*.63; limb(s, [(x, y, 1.18), (x, y+.16, 1.22), (x, y+.24, 1.14)], .018, STEEL, STEEL); box(s, (x+.16, y+.05, 1.22), (.07, .08, .16), PAINT, WHITE_, .01)
    box(s, ((a+b)/2, y+.012, 1.75), (b-a, .024, .66), PAINT, (.50, .60, .64)); text(s, 'SCRUB   3 MINUTES', .10, W((a+b)/2, 2.24)+NORTH*.003, F_N, UP, PAINT, TEAL_, 1)
    a, b = 8.75, 11.75; solid(s, col, (a, y, 0), (b, y+.46, 2.2), SKIN, WHITE_, .01)
    for i in range(4):
        x = a+(i+.5)*.75; box(s, (x, y+.465, 1.10), (.70, .02, 2.06), PAINT, CASE if i in (1, 2) else MINT, .008); box(s, (x+(.28 if i % 2 else -.28), y+.49, 1.1), (.02, .03, .3), PAINT, STEEL)
        if i in (1, 2):
            for z in range(5): box(s, (x, y+.476, .22+z*.40), (.62, .01, .018), PAINT, STEEL); [box(s, (x-.20+q*.20, y+.478, .30+z*.40), (.17, .012, .14-.03*((q+z) % 2)), CLOTH, ((.10, .36, .34), SHEET, (.12, .25, .50))[(q+z) % 3], .004) for q in range(3)]
            g = [(x+.33, y+.487, .12), (x-.33, y+.487, .12), (x-.33, y+.487, 2.08), (x+.33, y+.487, 2.08)]; s.face(g, GLASS); s.face(g[::-1], GLASS)
    text(s, 'STERILE', .13, W(10.25, 2.36)+NORTH*.003, F_N, UP, PAINT, TEAL_, 1)
    # under the outer wall: steel worktop with lightbox
    solid(s, col, (6.1, Y1-.48, 0), (7.9-.95, Y1, .90), HULL, WHITE_); box(s, (6.52, Y1-.25, .92), (.90, .54, .04), PAINT, STAIN, .01); display(s, 'scan', (7.75, Y1, 1.75), F_S, UP, .80, .80, 0, .025); display(s, 'log', (8.75, Y1, 1.75), F_S, UP, .60, .60, 5)
    poster(s, V((BEDS[0]-.1, Y1, 1.95)), F_S, .66, .94, 'HOME SOON', (.80, .42, .22), (.16, .10, .20), (.95, .80, .45), 0); poster(s, V((BEDS[1]-.1, Y1, 1.95)), F_S, .66, .94, 'DRINK WATER', (.12, .28, .42), (.08, .18, .28), (.85, .88, .84), 2)
    poster(s, V((10.6, Y1, 1.75)), F_S, .62, .90, 'BREATHE', (.36, .60, .54), (.10, .34, .34), (.90, .85, .62), 1)

# ================================================================== SETTINGS
def lid(s, up):
    """autodoc's glass canopy, shut or swung up on its far edge"""
    X, Y = POD; L = 1.26; h = V((0, Y+.53, .84)); R = M.Rotation(-math.radians(86) if up else 0, 3, 'X'); pt = lambda x, t, r=1.: V((x, 0, 0))+h+R @ (V((0, Y-.55*r*math.cos(t), .84+.50*r*math.sin(t)))-h)
    for e in (1, -1): surf(s, (lambda u, v: pt(X-L+2*L*u, math.pi*v)) if e > 0 else (lambda u, v: pt(X+L-2*L*u, math.pi*v)), 6, 16, GLASS, OFF)
    for x in (-L, -L/3, L/3, L): [cyl(s, pt(X+x, math.pi*i/12), pt(X+x, math.pi*(i+1)/12), .018, None, 6, PAINT, WHITE_, False) for i in range(12)]
    for t in (0, math.pi): cyl(s, pt(X-L, t), pt(X+L, t), .020, None, 8, PAINT, STEEL)
def blanket(s, x, fold, c=BLANKET, k=0):
    """fold 0: made bed; 1: thrown back"""
    if fold: surf(s, lambda u, v: V((x-.47+.90*u, .86+.62*v, .70+.05*math.sin(9*u+4*v+k)+.045*math.sin(17*v+5*u)-.10*max(0, .12-u)/.12-.10*max(0, u-.88)/.12)), 22, 16, CLOTH, c, True)
    else: box(s, (x, 1.30, .674), (.86, 1.00, .03), CLOTH, c, .012); box(s, (x, 1.80, .688), (.86, .16, .022), CLOTH, WHT, .008); [s.face([(x+a*.4335, .84 if a < 0 else 1.78, .48), (x+a*.4335, 1.78 if a < 0 else .84, .48), (x+a*.4335, 1.78 if a < 0 else .84, .69), (x+a*.4335, .84 if a < 0 else 1.78, .69)][::-1], CLOTH, shade(c, .85)) for a in (-1, 1)]
def gurney(s, x, y, a):
    turned(s, x, y, a); box(s, (0, 0, .78), (.62, 1.90, .05), PAINT, STEEL, .015); box(s, (0, 0, .85), (.58, 1.86, .09), CLOTH, (.12, .25, .50), .03); [cyl(s, (k*.26, q*.75, .12), (k*.26, -q*.55, .76), .016, None, 8, PAINT, STEEL) or castor(s, k*.26, q*.75) for k in (-1, 1) for q in (-1, 1)]
    [cyl(s, (k*.33, -.5, .98), (k*.33, .5, .98), .012, None, 8, PAINT, OCH) or [cyl(s, (k*.33, q, .78), (k*.33, q, .98), .010, None, 6, PAINT, STEEL) for q in (-.5, 0, .5)] for k in (-1, 1)]; [box(s, (0, q, .90), (.60, .06, .012), CLOTH, OCH) for q in (-.35, .30)]; surf(s, lambda u, v: V((-.30+.60*u, .10+.55*v, .915+.03*math.sin(8*u+7*v)+.02*math.sin(19*v))), 12, 10, CLOTH, WHT, True); s.mat(M())
def glove(s, x, y, z, c, a): turned(s, x, y, a, z); blob(s, (0, 0, .012), (.045, .06, .012), CLOTH, c, .9, 8); [cyl(s, (-.03+q*.02, .05, .010), (-.034+q*.023, .115, .008), .009, None, 6, CLOTH, c) for q in range(4)]; s.mat(M())
def clip(s, x, y, z, a): turned(s, x, y, a, z); box(s, (0, 0, .006), (.23, .32, .012), PAINT, (.42, .32, .22)); box(s, (0, -.01, .014), (.20, .28, .004), PAINT, WHT); box(s, (0, .14, .020), (.08, .025, .014), PAINT, STEEL); [box(s, (-.0, .09-q*.03, .0168), (.15, .006, .001), PAINT, BLK) for q in range(6)]; s.mat(M())
def specimen(s, x, y, z):
    """sealed jar: something small and many-legged, curled up in lit green fluid"""
    cyl(s, (x, y, z), (x, y, z+.09), .17, None, 28, PAINT, CASE); cyl(s, (x, y, z+.09), (x, y, z+.098), .13, None, 24, GREEN, OFF); cyl(s, (x, y, z+.60), (x, y, z+.70), .17, .15, 28, PAINT, CASE); cyl(s, (x, y, z+.592), (x, y, z+.60), .13, None, 24, GREEN, OFF); keys(s, (x, y+.172, z+.045), F_N, UP, .12, .04, 4, 1, 1.)
    for i in range(24): a, b = 2*math.pi*i/24, 2*math.pi*(i+1)/24; f = [(x+.15*math.cos(t), y+.15*math.sin(t), h) for t, h in ((a, z+.09), (b, z+.09), (b, z+.60), (a, z+.60))]; s.face(f, GLASS); s.face(f[::-1], GLASS)
    [cyl(s, (x+.16*math.cos(a), y+.16*math.sin(a), z+.08), (x+.16*math.cos(a), y+.16*math.sin(a), z+.62), .008, None, 6, PAINT, STEEL) for a in (.8, 2.36, 3.93, 5.5)]
    o = V((x, y, z+.34)); C_ = (.50, .58, .42); body = lambda t: o+V((.045*math.cos(4.2*t), .045*math.sin(4.2*t), .15-.30*t)); [blob(s, body(i/7), (.040*math.sin(.5+2.4*i/7)+.008,)*2+(.034,), CLOTH, shade(C_, 1-.04*i), 1, 10) for i in range(8)]
    for i in range(7):
        for sd in (-1, 1): a = i*.6+sd*1.2; p = body(i/7); q = p+V((.070*math.cos(a), .070*math.sin(a), .035)); r = q+V((.018*math.cos(a+1.), .018*math.sin(a+1.), -.075)); cyl(s, p, q, .008, .006, 6, CLOTH, C_); cyl(s, q, r, .006, .001, 6, CLOTH, shade(C_, .7))
    limb(s, [body(1), body(1)+V((.05, .03, -.02)), body(1)+V((.07, -.03, .03)), body(1)+V((.03, -.08, .06))], .010, C_, C_)
def slippers(s, x, y): [blob(s, (x+k*.07, y, .03), (.045, .12, .03), CLOTH, (.12, .25, .50), .7, 10) for k in (-1, 1)]
def setting(s, kind):
    k = random.Random('med'+kind); top = .942; y = WALL_Y
    if kind == 'A':
        lid(s, False); blanket(s, BEDS[0], 0); blanket(s, BEDS[1], 1); blanket(s, BEDS[2], 0); slippers(s, -7.05, 1.25); mug(s, BEDS[1]+.83, 2.60, .831, OCH); box(s, (BEDS[1]+.76, 2.74, .85), (.12, .17, .035), PAINT, REDP, .004); plant(s, -5.62, y+.27, top, .38, k)
        clip(s, -6.35, y+.36, top, .3); clip(s, 6.5, Y1-.25, top, -.2); mug(s, -7.35, y+.42, top, TEAL); cat(s, BEDS[2]+.12, 1.25, .69); [glove(s, 11.0+i*.09, 1.9, .30, MINT, .4*i) for i in range(2)]
    elif kind == 'B':
        lid(s, True); blanket(s, BEDS[0], 1); blanket(s, BEDS[1], 1, k=2); blanket(s, BEDS[2], 0); gurney(s, -.75, .85, math.pi/2+.12)
        for i in range(7): glove(s, k.uniform(6.3, 10.6), k.uniform(-2.0, -.6), .008+i*.0005, k.choice((MINT, SHEET)), k.uniform(0, 6))
        for i in range(6): qx, qy = k.uniform(-2.2, 4.2), k.uniform(-1.3, .4); turned(s, qx, qy, k.uniform(0, 3), .008+i*.0004); s.face([(-.06, -.06, 0), (.06, -.06, 0), (.06, .06, 0), (-.06, .06, 0)], CLOTH, WHT); s.mat(M())
        surf(s, lambda u, v: V((TX-.55+1.35*u, TY-.36+.72*v, .925+.02*math.sin(11*u+3*v)+.015*math.sin(13*v)-(.22*max(0, abs(v-.5)-.38)/.12))), 26, 14, CLOTH, (.10, .36, .40), True)
        box(s, (.95, -.05, .02), (.50, .34, .035), PAINT, REDP, .01); box(s, (.95, .13, .17), (.50, .03, .30), PAINT, REDP, .01); cross(s, (.95, .113, .19), F_S, UP, .07, WHT); [bottle(s, .78+i*.10, -.05, .038, .12, .025, (.45, .20, .05)) for i in range(4)]            # open aid case
        box(s, (GX-.095, .95, 2.46), (.012, .60, .10), RED)
    else:
        lid(s, False); blanket(s, BEDS[0], 1, AMBER); blanket(s, BEDS[1], 0); blanket(s, BEDS[2], 0); X = BEDS[0]                      # clear tent round the end bed
        a, b, c, d, h = X-.98, X+1.18, .50, 2.86, 2.15
        for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((a, d), (a, c))):
            L = V((q[0]-p[0], q[1]-p[1], 0)); n = L.normalized().cross(UP); f = lambda u, v: V((p[0], p[1], 0))+L*u+UP*(h*(1-v)+.02)+n*.025*math.sin(u*L.length*13)*v
            surf(s, f, 40, 3, GLASS, OFF, True); cyl(s, (*p, h+.02), (*q, h+.02), .018, None, 8, PAINT, OCH)
        [cyl(s, (*p, 0), (*p, h+.02), .018, None, 8, PAINT, OCH) for p in ((a, c), (b, c))]
        for i in range(18): u = i/18; x0, x1 = a+(b-a)*u, a+(b-a)*(u+1/18); s.face([(x0, c-.03, 1.02), (x1, c-.03, 1.02), (x1, c-.03, 1.12), (x0, c-.03, 1.12)], PAINT, YEL if i % 2 else BLK); s.face([(x1, c-.029, 1.02), (x0, c-.029, 1.02), (x0, c-.029, 1.12), (x1, c-.029, 1.12)], PAINT, YEL if i % 2 else BLK)
        box(s, (X+.1, c-.045, 1.45), (.62, .012, .30), PAINT, YEL); text(s, 'QUARANTINE', .085, (X+.1, c-.0515, 1.50), F_S, UP, PAINT, BLK, 1); text(s, 'DO NOT OPEN', .065, (X+.1, c-.0515, 1.37), F_S, UP, PAINT, BLK, 1)
        specimen(s, -5.75, y+.29, top); box(s, (-6.32, y+.36, top+.05), (.22, .012, .10), PAINT, YEL); text(s, 'ASLEEP?', .045, (-6.32, y+.3675, top+.05), F_N, UP, PAINT, BLK, 1)
        turned(s, -8.05, -.1, .3); solid_ = lambda lo, hi, c_: box(s, (V(lo)+V(hi))/2, V(hi)-V(lo), PAINT, c_, .02); solid_((-.16, -.16, .06), (.16, .16, .80), OCH); solid_((-.13, -.18, .30), (.13, -.15, .60), CASE); box(s, (0, 0, .83), (.36, .36, .05), PAINT, GUN); cyl(s, (0, 0, .85), (0, 0, 1.0), .05, None, 12, PAINT, STEEL); cyl(s, (0, 0, 1.0), (0, 0, 1.06), .06, None, 12, BAY, OFF); s.mat(M())     # air scrubber
        clip(s, 6.5, Y1-.25, top, .3)
LAMPS = [((-9.6, .3, 2.75), 1.0, 7, 'w'), ((-6.4, .1, 2.8), 1.0, 7, 'w'), ((-3.2, .1, 2.8), 1.0, 7, 'w'), ((0, -.4, 2.8), 1.0, 7, 'w'), ((2.9, .2, 2.75), 1.0, 7, 'w'), ((TX, TY-.55, 2.10), .9, 6, 'c'), ((7.2, 1.2, 2.8), .8, 6.5, 'c'), ((10.7, -.8, 2.8), .9, 7, 'c')]
VIEWS = {'ward': ((-.6, -1.9, 1.75), (-8, 1.0, 1.0), 17, 0), 'bed': ((-4.9, -.6, 1.6), (-6.8, 2.8, 1.0), 18, 0), 'pharmacy': ((-5.2, .3, 1.65), (-7.6, -3, 1.35), 18, 2), 'pod': ((.6, -.5, 1.7), (3.4, 2.0, .9), 18, 0), 'theatre': ((6.15, -1.5, 1.75), (9.6, .8, 1.15), 16, 1), 'screens': ((7.6, 1.9, 1.7), (11.5, -.9, 1.3), 17, 0), 'quarantine': ((-5.6, -1.2, 1.7), (-10, 1.2, 1.1), 17, 2), 'emergency': ((-2.6, -1.3, 1.75), (5, 1.2, 1.1), 17, 1), 'jar': ((-5.3, -1.75, 1.45), (-5.85, -2.8, 1.22), 26, 2), 'triage': ((.6, .4, 1.7), (3.6, -3, 1.4), 18, 0)}
