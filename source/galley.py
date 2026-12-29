"""Galley: the ship's main kitchen. A cooking island under a copper-banded hood in the middle, cold store and wash-up at one end, bread oven and pastry table at the other, prep under the windows, a food lift to the mess halls.
Room space as in mess.py, x from -7.05 to 7.05. There is one galley aboard; its three settings (A dinner rush, B baking night, C the experiment) are for the game to switch between."""
import mess
from mess import *
from medbay import limb, castor, bottle, pane
from lounge import cloth, extrude, bowl, book
from gym import tube, ring, bucket
from mach import label, rev, cone, cloth_p
HX = 7.05; WINX = [-1.6, 0., 1.6]; WALL_Y = -HY+.06; Y1 = HY-.08
TILE = (.70, .68, .58); BOTTLE = (.06, .20, .14); TERRA = (.52, .20, .09); BONE = (.74, .70, .60); COPPER = (.66, .30, .13); BRASS = (.52, .35, .10); INOX = (.50, .52, .53); IRON = (.07, .07, .08); BUTCHER = (.52, .32, .15); BRICK = (.46, .17, .08); CRUST = (.58, .31, .10); GRAPH = (.12, .13, .14); GOO = (.36, .10, .52); CARD = (.46, .32, .17); LEAF = (.16, .38, .08); TOM = (.70, .08, .03); CARROT = (.80, .32, .04)
COLOUR = {'n': [1, .96, .88], 'w': [1, .80, .52], 'e': [1, .58, .28], 'g': [.72, .45, 1]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
IX0, IX1, IY0, IY1, TOP = -3.05, 2.75, .02, 1.14, .93; POT = (-1.90, .82, TOP+.045); OV = (5.45, -.15); MIX = (4.55, 2.58); CHEF = (.42, .80, TOP)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, BONE, COPPER, (FLOOR, OFF), SKIN); windows(s, col, HX, WINX, BONE, BUTCHER, SKIN)
    ceiling(s, HX, 0, [-5.6, 4.9], range(-1, 2), [-5.0, 4.4], ((.62, .59, .52), BOTTLE, BUTCHER), (PAINT, (.62, .60, .54)), ((-1.88, .10, COPPER), (-1.64, .05, COPPER), (1.76, .13, INOX)), SKIN)
    k = random.Random(3); n = 30; w = 2*(HX-.05)/n
    for i in range(n):
        for j in range(13): x, y = -HX+.05+(i+.5)*w, -HY+.03+(j+.5)*.457; q = shade((BONE, TERRA)[(i+j) % 2], k.uniform(.88, 1.08)); quad(s, x-w/2+.006, y-.2225, x+w/2-.006, y+.2225, .004, PAINT, q)
    tiles(s, 'S', -HX+.05, -.75, .0, 1.12); tiles(s, 'S', .75, HX-.05, .0, 1.12); tiles(s, 'N', -HX+.05, HX-.05, .0, 1.12); tiles(s, 'W', -HY+.06, Y1, .0, 1.12); tiles(s, 'E', -HY+.06, Y1, .0, 1.12)
    coldroom(s, col); fridge(s, col); spices(s, col); island(s, col); hood(s, col); dresser(s, col); foodlift(s, col); oven(s, col); herbs(s, col); prep(s, col); pastry(s, col); washup(s, col); sills(s); clock(s, 5.6, 2.30, 'DINNER', 18, 50)
def tiles(s, wall_, a, b, z0, z1, c=BOTTLE, tw=.20, th=.10, rail=True):
    """glazed brick tiles; wall_ S corridor, N windows, W and E ends"""
    o, r = {'S': (V((0, WALL_Y+.004, 0)), WEST), 'N': (V((0, Y1-.004, 0)), EAST), 'W': (V((-HX+.054, 0, 0)), NORTH), 'E': (V((HX-.054, 0, 0)), SOUTH)}[wall_]; sg = 1 if r in (EAST, NORTH) else -1; lo, hi = sorted((a*sg, b*sg)); k = random.Random(a+z0); n = r.cross(UP)
    F = lambda x0, x1, y0, y1, d, c_: s.face([o+r*x0+UP*y0+n*d, o+r*x1+UP*y0+n*d, o+r*x1+UP*y1+n*d, o+r*x0+UP*y1+n*d], PAINT, c_); F(lo, hi, z0, z1, 0, shade(c, .45)); m = round((z1-z0)/th)
    for j in range(m):
        x = lo-(tw/2 if j % 2 else 0)
        while x < hi-.01: p, q = max(lo, x)+.004, min(hi, x+tw)-.004; q-p > .01 and F(p, q, z0+j*th+.004, z0+(j+1)*th-.004, .003, shade(c, k.uniform(.8, 1.3))); x += tw
    rail and obox(s, o+r*(lo+hi)/2+UP*(z1+.02), r, UP, n, (hi-lo)/2, .02, .022, PAINT, COPPER)

# ---- cold end of the corridor wall
def coldroom(s, col):
    x = -6.15; box(s, W(x, 1.12, .05), (1.36, .10, 2.24), PAINT, GRAPH); box(s, W(x, 1.12, .13), (1.14, .10, 2.06), PAINT, INOX, .02); cbox(col, (x-.68, WALL_Y, 0), (x+.68, WALL_Y+.2, 2.3)); o = W(x, 1.62, .18); cyl(s, o, o+NORTH*.02, .20, None, 24, PAINT, STEEL); disc(s, o+NORTH*.021, WEST, UP, .16, PAINT, (.10, .20, .26), 24); [disc(s, o+NORTH*.022+EAST*a+UP*b, WEST, UP, r, PAINT, (.62, .74, .80), 7) for a, b, r in ((-.09, .07, .05), (.08, .10, .04), (.10, -.06, .06), (-.05, -.10, .04))]
    limb(s, [W(x-.44, 1.10, .17), W(x-.44, 1.10, .27), W(x-.16, 1.06, .28)], .022, STEEL, STEEL); [box(s, W(x+.55, z, .15), (.10, .09, .16), PAINT, STEEL, .01) for z in (.35, 1.9)]; label(s, W(x, 2.06, .181), F_N, .86, 'COLD ROOM', BOTTLE, WHT, .085); label(s, W(x, .62, .181), F_N, .92, 'KNOCK FROM INSIDE', YEL, BLK, .05); display(s, 'larder', (x, WALL_Y+.10, 2.58), F_N, UP, .56, .40, 0, .014); [box(s, W(x, .16+i*.05, .182), (1.0, .006, .018), PAINT, GRAPH) for i in range(3)]
def fridge(s, col):
    """two-door glass fridge, lit inside"""
    a, b, d = -5.28, -3.72, .68; m = (a+b)/2; f = WALL_Y+d; cbox(col, (a, WALL_Y, 0), (b, f, 2.2)); c = (.80, .82, .80); box(s, (m, WALL_Y+.02, 1.12), (b-a, .04, 2.0), PAINT, c); [box(s, (x, WALL_Y+d/2, 1.10), (.05, d, 2.2), PAINT, INOX) for x in (a+.025, b-.025)]; box(s, (m, WALL_Y+d/2, .12), (b-a-.1, d, .24), PAINT, GRAPH); box(s, (m, WALL_Y+d/2, 2.12), (b-a-.1, d, .16), PAINT, INOX); [box(s, (m, f+.004, .06+i*.04), (1.3, .008, .015), PAINT, INOX) for i in range(3)]
    [cyl(s, (x, f-.07, .28), (x, f-.07, 2.02), .012, None, 6, STRIP, OFF) for x in (a+.07, b-.07)]; text(s, 'HANDS OFF', .09, (m, f+.0015, 2.12), F_N, UP, PAINT, TOM, 1); k = random.Random(11); y = WALL_Y+.32
    for j, z in enumerate((.26, .62, .98, 1.34, 1.70)):
        j and box(s, (m, WALL_Y+.32, z), (b-a-.1, .50, .015), PAINT, WHT); z += .008; x = a+.16
        while x < b-.16:
            q = k.random()
            if j == 0: crate(s, x+.13, y, z, k, (CARROT, LEAF, TOM, (.60, .46, .20))[int((x-a)*2.7) % 4]); x += .36
            elif q < .25: bottle(s, x, y+k.uniform(-.1, .1), z, .26, .036, (WHT, (.60, .20, .04), LEAF)[int(q*12) % 3], TOM); x += .09
            elif q < .5: w = k.uniform(.14, .24); box(s, (x+w/2-.04, y, z+.06), (w, .30, .12), PAINT, k.choice((WHT, (.30, .46, .52), YEL)), .012); box(s, (x+w/2-.04, y, z+.125), (w+.01, .31, .015), PAINT, k.choice((TOM, BOTTLE, GRAPH))); x += w+.03
            elif q < .7: cyl(s, (x+.05, y, z), (x+.05, y, z+.09), .085, None, 18, PAINT, (.78, .56, .14)); cyl(s, (x+.05, y, z+.09), (x+.05, y, z+.15), .06, None, 16, PAINT, (.74, .64, .40)); x += .21
            else: [cyl(s, (x, y+e*.11, z), (x, y+e*.11, z+.13), .045, None, 12, PAINT, k.choice(((.60, .10, .20), (.70, .45, .08), WHT, LEAF))) for e in (-1, 0, 1)]; x += .115
    for k_ in (-1, 1): x = m+k_*(b-a-.1)/4; w = (b-a-.12)/4; [box(s, (x+e*w*.97, f+.012, 1.12), (.035, .03, 1.80), PAINT, GRAPH) or box(s, (x, f+.012, 1.12+e*.885), (2*w, .03, .035), PAINT, GRAPH) for e in (-1, 1)]; s.face([(x+w, f+.012, .24), (x-w, f+.012, .24), (x-w, f+.012, 2.0), (x+w, f+.012, 2.0)], GLASS); box(s, (m+k_*.055, f+.045, 1.15), (.02, .03, .5), PAINT, BRASS, .006)
def crate(s, x, y, z, k, c, w=.30, d=.40):
    [box(s, (x, y+e*d/2, z+.05+q*.075), (w, .012, .055), PAINT, BUTCHER) or box(s, (x+e*w/2, y, z+.05+q*.075), (.012, d, .055), PAINT, BUTCHER) for e in (-1, 1) for q in (0, 1)]; box(s, (x, y, z+.01), (w, d, .015), PAINT, shade(BUTCHER, .7)); [blob(s, (x+k.uniform(-w*.33, w*.33), y+k.uniform(-d*.36, d*.36), z+k.uniform(.07, .15)), (.055, .055, .05), PAINT, shade(c, k.uniform(.8, 1.25)), 1, 8) for _ in range(13)]
def spices(s, col):
    a, b = -3.60, -1.22; f = WALL_Y+.62; m = (a+b)/2; cupboards(s, col, a, b, WALL_Y, f, 4, F_N); tiles(s, 'S', a, b, 1.16, 2.06, TILE)
    for j, z in enumerate((1.36, 1.62, 1.88)):
        box(s, (m, WALL_Y+.075, z), (b-a-.1, .13, .022), PAINT, BUTCHER); k = random.Random(j); x = a+.12
        while x < b-.12: r = k.uniform(.028, .045); h = k.uniform(.09, .16); c = k.choice(((.62, .20, .03), (.70, .50, .08), (.30, .34, .10), (.40, .10, .05), (.58, .44, .24), (.12, .10, .08), (.68, .64, .52))); cyl(s, (x, WALL_Y+.08, z+.012), (x, WALL_Y+.08, z+.012+h), r, None, 10, PAINT, c); cyl(s, (x, WALL_Y+.08, z+.012+h), (x, WALL_Y+.08, z+.03+h), r*1.04, None, 10, PAINT, k.choice((BRASS, GRAPH, TOM))); box(s, (x, WALL_Y+.08+r*.93, z+.012+h*.5), (r*1.1, .008, h*.42), PAINT, WHT); x += 2*r+.022
    label(s, W(m, 2.20, .012), F_N, 1.35, 'A TO Z   PUT THEM BACK', BOTTLE, WHT, .055); box(s, (m, WALL_Y+.10, 2.30), (2.0, .08, .04), PAINT, GRAPH); box(s, (m, WALL_Y+.10, 2.275), (1.9, .05, .012), BAY)
    # scales, mortar, toaster, kettle
    z = TOP; x = -3.25; box(s, (x, f-.28, z+.05), (.24, .22, .10), PAINT, TOM, .02); cyl(s, (x, f-.28, z+.10), (x, f-.28, z+.15), .02, None, 8, PAINT, BRASS); bell(s, (x, f-.28, z+.15), (x, f-.28, z+.20), .05, .13, 18, PAINT, BRASS, BRASS); disc(s, (x, f-.169, z+.05), WEST, UP, .042, PAINT, WHT, 14); x = -2.75; bell(s, (x, f-.25, z), (x, f-.25, z+.12), .05, .085, 16, PAINT, (.60, .60, .56), GRAPH); cyl(s, (x+.01, f-.25, z+.04), (x+.09, f-.22, z+.21), .016, .012, 8, PAINT, (.60, .60, .56))
    x = -2.25; box(s, (x, f-.30, z+.11), (.40, .22, .20), PAINT, INOX, .04); [box(s, (x, f-.30+q, z+.212), (.30, .035, .006), PAINT, BLK) for q in (-.05, .05)]; [box(s, (x-.05, f-.30+q, z+.245), (.17, .022, .10), CLOTH, CRUST, .01) for q in (-.05, .05)]; cyl(s, (x+.14, f-.19, z+.10), (x+.14, f-.175, z+.10), .02, None, 10, GREEN, OFF); x = -1.62; blob(s, (x, f-.28, z+.11), (.13, .13, .12), PAINT, COPPER, 1, 18); cyl(s, (x, f-.28, z), (x, f-.28, z+.04), .11, None, 18, PAINT, GRAPH); cyl(s, (x, f-.28, z+.22), (x, f-.28, z+.255), .02, None, 8, PAINT, BLK); cyl(s, (x+.10, f-.28, z+.12), (x+.21, f-.28, z+.20), .025, .014, 8, PAINT, COPPER); ring(s, (x, f-.28, z+.19), EAST, UP, .12, .010, BLK, 18)
def cupboards(s, col, a, b, y0, y1, n, face, c=BOTTLE, top=BUTCHER, h=TOP):
    """row of base units with a worktop; face F_N or F_S says which side the doors are on"""
    m = (a+b)/2; k_ = 1 if face is F_N else -1; f = y1 if k_ > 0 else y0; solid(s, col, (a, y0, .09), (b, y1, h-.05), PAINT, shade(c, .8)); box(s, (m, (y0+y1)/2-k_*.03, .045), (b-a-.04, y1-y0-.06, .09), PAINT, BLK); box(s, (m, (y0+y1)/2+k_*.01, h-.025), (b-a+.02, y1-y0+.03, .05), PAINT, top, .008); w = (b-a)/n
    for i in range(n):
        x = a+(i+.5)*w; box(s, (x, f+k_*.010, .77), (w-.02, .02, .17), PAINT, shade(c, 1.25), .003); box(s, (x, f+k_*.010, .38), (w-.02, .02, .56), PAINT, shade(c, 1.25), .003); box(s, (x, f+k_*.022, .38), (w-.14, .006, .44), PAINT, shade(c, 1.05)); [box(s, (x, f+k_*.035, z), (.16, .016, .016), PAINT, BRASS) for z in (.79, .62)]

# ---- the island
def island(s, col):
    m, my = (IX0+IX1)/2, (IY0+IY1)/2; solid(s, col, (IX0, IY0, .10), (IX1, IY1, TOP-.05), PAINT, BOTTLE, .01); box(s, (m, my, .05), (IX1-IX0-.1, IY1-IY0-.1, .10), PAINT, BLK); box(s, (m, my, TOP-.025), (IX1-IX0+.06, IY1-IY0+.06, .05), PAINT, INOX, .012); [cyl(s, (IX0+.02, y, .80), (IX1-.02, y, .80), .014, None, 8, PAINT, BRASS) or [cyl(s, (x, y-k*.07, .80), (x, y, .80), .012, None, 6, PAINT, BRASS) for x in (IX0+.05, -1.6, 0, 1.4, IX1-.05)] for y, k in ((IY0-.07, -1), (IY1+.07, 1))]
    for y, k, fc in ((IY0, -1, F_S), (IY1, 1, F_N)):                  # ovens and knobs on both long sides
        for i, x in enumerate((-2.55, -1.65, -.75)):
            box(s, (x, y+k*.012, .42), (.80, .03, .54), PAINT, IRON, .01); box(s, (x, y+k*.030, .42), (.54, .008, .28), PAINT, (.30, .12, .03) if i != 1 else (.10, .06, .04)); i != 1 and box(s, (x, y+k*.036, .53), (.50, .005, .02), BAY); [cyl(s, (x-.32+q*.128, y, .73), (x-.32+q*.128, y+k*.035, .73), .024, .020, 12, PAINT, BRASS) for q in range(6)]; box(s, (x, y+k*.05, .64), (.6, .016, .016), PAINT, BRASS)
        for x in (.35, 1.1, 1.85, 2.45): box(s, (x, y+k*.012, .43), (.62 if x < 2.4 else .46, .02, .62), PAINT, shade(BOTTLE, 1.3), .004); box(s, (x, y+k*.03, .68), (.16, .016, .016), PAINT, BRASS)
    text(s, 'PERIHELION', .085, (-.20, IY0-.0015, .84), F_S, UP, PAINT, BRASS, 1)
    # six gas rings with lit flames, then a hot plate
    box(s, (-1.75, my, TOP+.004), (2.35, .98, .012), PAINT, IRON)
    for i in range(3):
        for j in range(2):
            x, y = -2.55+i*.80, .32+j*.50; cyl(s, (x, y, TOP+.010), (x, y, TOP+.022), .085, None, 18, PAINT, BRASS); [box(s, (x+q, y, TOP+.034), (.014, .44, .018), PAINT, GRAPH) or box(s, (x, y+q*.62, TOP+.034), (.70, .014, .018), PAINT, GRAPH) for q in (-.30, -.10, .10, .30)]
            (i, j) != (2, 0) and [cyl(s, (x+.088*math.cos(t), y+.088*math.sin(t), TOP+.016), (x+.112*math.cos(t), y+.112*math.sin(t), TOP+.042), .010, .002, 5, STRIP if q % 3 else FLAME, OFF) for q, t in enumerate([q*math.pi/8 for q in range(16)])]
    box(s, (-.12, my, TOP+.012), (.74, .94, .03), PAINT, (.26, .27, .28), .008); box(s, (-.12, IY0+.05, TOP+.02), (.70, .05, .05), PAINT, INOX)
    # the pass: heat lamps over a counter, order rail with tickets
    x0, x1 = 1.05, 2.70; [box(s, (x, my, TOP+.40), (.035, .035, .80), PAINT, BRASS) for x in (x0, x1)]; box(s, ((x0+x1)/2, my, TOP+.80), (x1-x0+.1, .30, .035), PAINT, BUTCHER, .006); box(s, ((x0+x1)/2, my, TOP+.44), (x1-x0, .34, .025), PAINT, INOX, .005)
    for i in range(4): x = x0+.22+i*.40; bell(s, (x, my, TOP+.78), (x, my, TOP+.64), .03, .10, 16, PAINT, COPPER, YEL); cyl(s, (x, my, TOP+.655), (x, my, TOP+.665), .06, None, 12, EMBER if i % 2 else BAY, OFF)
    box(s, ((x0+x1)/2, my-.165, TOP+.80), (x1-x0+.1, .03, .04), PAINT, INOX); k = random.Random(7)
    for i in range(9): x = x0+.05+i*.19; h = k.uniform(.12, .24); s.face([(x-.045, my-.183-.012, TOP+.79-h), (x+.045, my-.183-.012, TOP+.79-h), (x+.045, my-.183, TOP+.79), (x-.045, my-.183, TOP+.79)], PAINT, (WHT, WHT, (.80, .66, .20), WHT)[i % 4]); [s.face([(x-.03, my-.1865-.012*(q+1)*.028/h, TOP+.775-q*.028), (x+.03-.015*(q % 2), my-.1865-.012*(q+1)*.028/h, TOP+.775-q*.028), (x+.03-.015*(q % 2), my-.1865-.012*(q+1)*.028/h, TOP+.779-q*.028), (x-.03, my-.1865-.012*(q+1)*.028/h, TOP+.779-q*.028)], PAINT, GRAPH) for q in range(int(h/.034))]
    cyl(s, (2.62, .16, TOP), (2.62, .16, TOP+.02), .05, None, 16, PAINT, BLK); blob(s, (2.62, .16, TOP+.02), (.045, .045, .038), PAINT, BRASS, 1, 14); cyl(s, (2.62, .16, TOP+.055), (2.62, .16, TOP+.07), .007, None, 6, PAINT, BRASS)
def hood(s, col):
    x0, x1, y0, y1 = -3.15, .55, -.08, 1.24; my = (y0+y1)/2; A = lambda k, z: [(x0+k, y0+k*.62, z), (x1-k, y0+k*.62, z), (x1-k, y1-k*.62, z), (x0+k, y1-k*.62, z)]; Q = [A(0, 2.12), A(0, 2.32), A(.50, 2.78), A(.50, 3.30)]
    for a, b, c in zip(Q, Q[1:], (COPPER, INOX, INOX)): [s.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], PAINT, c) for i in range(4)]
    s.face(A(0, 2.121)[::-1], PAINT, (.16, .16, .15)); [box(s, (x0+.45+i*.70, my, 2.112), (.62, .90, .02), PAINT, (.30, .31, .31)) or [box(s, (x0+.45+i*.70, my-.40+q*.10, 2.10), (.60, .02, .012), PAINT, INOX) for q in range(9)] for i in range(5) if i not in (1, 3)]; [box(s, (x0+.45+i*.70, my, 2.106), (.50, .70, .02), BAY) for i in (1, 3)]
    [box(s, ((x0+x1)/2, y, 2.33), (x1-x0+.02, .02, .03), PAINT, BRASS) for y in (y0-.01, y1+.01)]; [cyl(s, (x0+.2+i*.55, y0-.003, 2.22), (x0+.2+i*.55, y0-.016, 2.22), .014, None, 8, PAINT, BRASS) for i in range(7)]
    # pans on hooks along both edges
    P = ((-2.9, .15, .05), (-2.52, .12, .05), (-2.18, .17, .06), (-1.75, .13, .09), (-1.38, .15, .05), (-1.0, .11, .08), (-.62, .16, .05), (-.25, .12, .07), (.12, .14, .05))
    for y, k in ((y0-.05, -1), (y1+.05, 1)):
        cyl(s, (x0, y, 2.10), (x1, y, 2.10), .012, None, 8, PAINT, BRASS); [box(s, (x, y-k*.03, 2.13), (.02, .08, .02), PAINT, BRASS) for x in (x0+.05, -1.3, x1-.05)]
        for i, (x, r, d) in enumerate(P[::k]): x = P[i][0]; c = (COPPER, IRON, COPPER, INOX)[i % 4]; tube(s, [(x, y, 2.11), (x, y+k*.018, 2.085), (x, y, 2.055)], .004, STEEL, 4); box(s, (x, y, 1.97), (.026, .010, .20), PAINT, BRASS if c is COPPER else IRON); o = V((x, y, 1.88-r)); bell(s, o-NORTH*k*d*.0, o+NORTH*k*d, r*.88, r, 20, PAINT, c, shade(INOX, .9) if c is COPPER else c); cyl(s, o-NORTH*k*.004, o+NORTH*k*.002, r*.88, None, 20, PAINT, c)
    # chef arm on the end of the hob
    x, y, z = CHEF; cyl(s, (x, y, z), (x, y, z+.10), .11, .09, 18, PAINT, GRAPH); box(s, (x+.13, y, z+.05), (.10, .12, .07), PAINT, GRAPH, .01); text(s, 'CHEF', .035, (x+.13, y, z+.0855), EAST, NORTH, PAINT, BRASS, 1); cyl(s, (x+.17, y-.06, z+.06), (x+.17, y-.066, z+.06), .012, None, 8, GREEN, OFF)

# ---- right of the door
def dresser(s, col):
    a, b = 1.22, 3.42; f = WALL_Y+.56; m = (a+b)/2; cupboards(s, col, a, b, WALL_Y, f, 4, F_N); box(s, (m, WALL_Y+.015, 1.62), (b-a, .03, 1.36), PAINT, shade(BOTTLE, .8)); [box(s, (x, WALL_Y+.16, 1.62), (.04, .32, 1.38), PAINT, BOTTLE) for x in (a+.02, m, b-.02)]; box(s, (m, WALL_Y+.17, 2.33), (b-a+.06, .38, .05), PAINT, BUTCHER, .008); k = random.Random(4)
    for j, z in enumerate((1.18, 1.56, 1.94)):
        box(s, (m, WALL_Y+.16, z), (b-a, .30, .025), PAINT, BUTCHER); cyl(s, (a, WALL_Y+.29, z+.10), (b, WALL_Y+.29, z+.10), .007, None, 6, PAINT, BRASS)
        for q, x in ((0, a+.10), (1, m+.10)):
            if (j+q) % 3 != 2: r = (.145, .125, .11)[j]; [cyl(s, (x+i*.052, WALL_Y+.15, z+.015+r), (x+.010+i*.052, WALL_Y+.15, z+.015+r), r, r*.96, 20, PAINT, (WHT, WHT, BONE, (.20, .36, .46))[(i+j) % 4 if i % 5 == 4 else 0]) for i in range(17)]
            else: [bell(s, (x+.05+i*.20, WALL_Y+.16, z+.013+e*.055), (x+.05+i*.20, WALL_Y+.16, z+.09+e*.055), .04, .085, 16, PAINT, (WHT, COPPER, WHT)[e], WHT) for i in range(5) for e in range(3)]
    [cyl(s, (a+.25+i*.26, f-.28, TOP), (a+.25+i*.26, f-.28, TOP+.17), .062, .07, 14, PAINT, c) or [cyl(s, (a+.25+i*.26+.03*math.cos(q), f-.28+.03*math.sin(q), TOP+.15), (a+.25+i*.26+.05*math.cos(q), f-.28+.05*math.sin(q), TOP+.31+.02*(q % 2)), .005, .010, 5, PAINT, (INOX, BUTCHER, INOX)[i]) for q in range(6)] for i, c in enumerate((TOM, BONE, BOTTLE))]; [box(s, (m+.35, f-.28, TOP+.010+i*.019), (.42, .32, .015), PAINT, (COPPER, BOTTLE)[i % 3 == 1], .005) for i in range(9)]
    [box(s, (a+.4+i*.6, WALL_Y+.17, 2.355+h/2), (w, .26, h), PAINT, c, .01) for i, (w, h, c) in enumerate(((.4, .22, CARD), (.3, .30, TOM), (.42, .18, CARD)))]
def foodlift(s, col):
    """food lift: trays go down to the mess halls"""
    x = 4.30; f = WALL_Y+.40; cbox(col, (x-.66, WALL_Y, 0), (x+.66, f, 2.5)); [box(s, (x+k*.58, WALL_Y+.20, 1.25), (.14, .40, 2.5), PAINT, INOX) for k in (-1, 1)]; box(s, (x, WALL_Y+.20, .44), (1.02, .40, .88), PAINT, INOX); box(s, (x, WALL_Y+.20, 2.10), (1.02, .40, .80), PAINT, INOX); box(s, (x, WALL_Y+.01, 1.3), (1.02, .02, .84), PAINT, GRAPH); box(s, (x, WALL_Y+.20, .90), (1.02, .38, .02), PAINT, STEEL); box(s, (x, WALL_Y+.12, 1.685), (.8, .06, .02), BAY)
    [box(s, (x, f-.04, 1.665-i*.05), (1.0, .022, .044), PAINT, STEEL, .006) for i in range(4)]; box(s, (x, f-.035, 1.475), (1.0, .035, .03), PAINT, YEL); [box(s, (x+k*.505, f+.005, 1.29), (.02, .012, .84), PAINT, YEL) for k in (-1, 1)]; display(s, 'orders', (x-.22, f, 2.10), F_N, UP, .46, .46, 0, .015); keys(s, (x+.28, f, 2.02), F_N, UP, .16, .26, 2, 4, .4); text(s, 'MESS HALLS', .06, (x+.24, f+.0015, 2.26), F_N, UP, PAINT, BLK, 1); text(s, 'NO PASSENGERS', .07, (x, f+.0015, .70), F_N, UP, PAINT, TOM, 1); [plate(s, x-.24+q*.46, WALL_Y+.22, .912, ('stew', 'greens')[q]) for q in range(2)]
    [box(s, (x-.25+i*.25, f+.004, .30), (.18, .008, .22), PAINT, shade(INOX, .8)) for i in range(3)]
def oven(s, col):
    """brick bread oven in the end wall, fire in its throat"""
    f, y = OV; x1 = HX-.05; hw = 1.30; top = 2.02; R = .50; z0 = 1.02; dp = .95; cbox(col, (f, y-hw, 0), (x1, y+hw, 2.9)); n = 16
    P = [(y+R*math.cos(math.pi*i/n), z0+R*.92*math.sin(math.pi*i/n)) for i in range(n+1)]
    def out(p):                                     # throw an arch point out to the edge of the front
        dy, dz = p[0]-y, p[1]-z0; t = min(hw/abs(dy) if abs(dy) > 1e-6 else 9e9, (top-z0)/dz if dz > 1e-6 else 9e9); return (y+dy*t, z0+dz*t)
    for a, b in zip(P, P[1:]):
        A, B = out(a), out(b); q = [a, A]+([(y+math.copysign(hw, A[0]-y), top)] if abs(abs(A[0]-y)-hw) < 1e-6 and abs(B[1]-top) < 1e-6 and abs(A[1]-top) > 1e-6 else [(y-hw, top)] if abs(A[1]-top) < 1e-6 and abs(abs(B[0]-y)-hw) < 1e-6 and abs(B[1]-top) > 1e-6 else [])+[B, b]; s.face([(f, u, v) for u, v in q][::-1], PAINT, shade(BRICK, .42))
        s.face([(f, *a), (f, *b), (f+dp, *b), (f+dp, *a)][::-1], PAINT, shade(BRICK, .5))
    s.face([(f, y-R, z0), (f, y+R, z0), (f+dp, y+R, z0), (f+dp, y-R, z0)][::-1], PAINT, (.26, .22, .19)); s.face([(f+dp, u, v) for u, v in P][::-1], PAINT, (.10, .05, .03)); solid(s, None, (f, y-hw, 0), (x1, y+hw, z0-.001), PAINT, shade(BRICK, .42)); [box(s, ((f+x1)/2, y+k*(hw-.02), (z0+top)/2), (x1-f, .04, top-z0), PAINT, shade(BRICK, .42)) for k in (-1, 1)]; box(s, ((f+x1)/2, y, top+.03), (x1-f+.10, 2*hw+.12, .07), PAINT, BUTCHER, .01)
    # bricks on the front, leaving the arch clear, and a ring of arch bricks
    k = random.Random(6); bw, bh = 2*hw/11, .078
    for j in range(int(top/bh)):
        u = y-hw-(bw/2 if j % 2 else 0); z = j*bh
        while u < y+hw-.01:
            a, b = max(y-hw, u)+.005, min(y+hw, u+bw)-.005; t = shade(BRICK, k.uniform(.75, 1.3)); u += bw
            if b-a < .02: continue
            free = lambda q: math.hypot(q-y, (max(z0, z)-z0)/.92) > R+.10 or z+bh <= z0       # cut bricks to fit round the arch
            q = [a+(b-a)*i/12 for i in range(13)]; ok = [free(v) for v in q]
            if not any(ok): continue
            a, b = q[ok.index(True)], q[12-ok[::-1].index(True)]
            if b-a > .02: box(s, (f-.008, (a+b)/2, z+bh/2), (.024, b-a, bh-.010), PAINT, t)
        for e in (-1, 1):                           # and on the two sides
            u = f+.01-(bw/2 if j % 2 else 0)
            while u < x1-.01:
                a, b = max(f+.01, u)+.005, min(x1, u+bw)-.005; u += bw
                if b-a > .02: box(s, ((a+b)/2, y+e*(hw+.004), z+bh/2), (b-a, .020, bh-.010), PAINT, shade(BRICK, k.uniform(.75, 1.3)))
    for i in range(13): t = math.pi*(i+.5)/13; d = V((0, math.cos(t), math.sin(t))); obox(s, V((f+.01, y, z0))+V((0, d.y, d.z*.92))*(R+.062), V((0, -d.z, d.y)), d, WEST, .055, .060, .050, PAINT, shade((.60, .52, .38), k.uniform(.85, 1.1)), .004)
    box(s, (f-.10, y, z0-.045), (.28, 1.50, .08), PAINT, (.52, .48, .40), .01); box(s, (f-.035, y, 1.80), (.03, .62, .17), PAINT, GRAPH, .008); text(s, 'BERTHA', .11, (f-.0515, y, 1.80), F_W, UP, PAINT, BRASS, 1)
    q = random.Random(2); [cyl(s, (f+.62+q.uniform(-.1, .15), y+q.uniform(-.40, -.05), z0+.03+i*.018), (f+.62+q.uniform(-.1, .15), y+q.uniform(.05, .40), z0+.04+i*.018), .035, None, 7, PAINT, (.10, .06, .04)) for i in range(5)]; [blob(s, (f+q.uniform(.45, .85), y+q.uniform(-.36, .36), z0+.03), (.05, .05, .035), EMBER, OFF, 1, 6) for _ in range(20)]
    for i in range(11):                             # flames: fat at the foot, leaning
        yy = y-.36+i*.072; h = q.uniform(.12, .30)*(1-.5*abs(i-5)/6); xx = f+q.uniform(.55, .85); L = q.uniform(-.05, .05); m = (EMBER, FLAME, EMBER)[i % 3]; w = q.uniform(.045, .07); pts = [(0, w*.5), (.18, w), (.45, w*.72), (.75, w*.32), (1, .003)]
        for (a, p), (b, t) in zip(pts, pts[1:]): cyl(s, (xx, yy+L*a*a, z0+.03+h*a), (xx, yy+L*b*b, z0+.03+h*b), p, t, 8, m, OFF, False)
    [loaf(s, f+.22, y-.28+i*.28, z0+.002, 0, .85) for i in range(3)]
    # flue, log store below, peel and dial
    cyl(s, (f+.75, y, top+.05), (f+.75, y, 3.32), .19, None, 20, PAINT, COPPER, False); [cyl(s, (f+.75, y, z), (f+.75, y, z+.05), .21, None, 20, PAINT, BRASS) for z in (2.10, 2.62)]; box(s, (f-.012, y, .42), (.03, 1.1, .52), PAINT, (.05, .035, .03)); [cyl(s, (f-.04, y-.45+(i % 7)*.15+(.07 if (i//7) % 2 else 0), .22+(i//7)*.13), (f+.0, y-.45+(i % 7)*.15+(.07 if (i//7) % 2 else 0), .22+(i//7)*.13), .062, None, 9, PAINT, shade(BUTCHER, q.uniform(.7, 1.2))) for i in range(27) if (i//7) % 2 == 0 or i % 7 < 6]
    for i, (yy, L) in enumerate(((y+hw+.10, 1.7), (y+hw+.24, 1.5))): cyl(s, (HX-.16, yy, .02), (HX-.10, yy, L), .014, None, 8, PAINT, BUTCHER); box(s, (HX-.095, yy, L+.15), (.012, .11 if i else .13, .32), PAINT, BUTCHER if not i else INOX, .004)
    display(s, 'oven', (f-.012, y-.96, 1.50), F_W, UP, .30, .30, 4, .014, GRAPH)
def herbs(s, col):
    """herb rack under grow lamps, aprons and hats, in the corner by the oven"""
    x = HX-.05; a, b = -2.86, -1.62; m = (a+b)/2; k = random.Random(21); cbox(col, (x-.36, a, 0), (x, b, 2.1)); [box(s, (x-e, q, 1.04), (.035, .035, 2.08), PAINT, BUTCHER) for e in (.03, .33) for q in (a+.02, b-.02)]
    for j, z in enumerate((.16, .66, 1.16, 1.66)):
        box(s, (x-.18, m, z), (.34, b-a, .03), PAINT, BUTCHER); box(s, (x-.18, m, z+.075), (.24, b-a-.10, .12), PAINT, (TERRA, BONE, COPPER, BOTTLE)[j], .01); box(s, (x-.18, m, z+.136), (.21, b-a-.13, .004), CLOTH, (.05, .032, .02)); label(s, (x-.302, m, z+.075), F_W, .34, ('MINT', 'BASIL', 'THYME', 'CHIVES')[j], WHT, BLK, .040)
        j < 3 and box(s, (x-.18, m, z+.475), (.05, b-a-.2, .015), BAY)
        for i in range(26):
            p = V((x-.18+k.uniform(-.09, .09), m+k.uniform(-.52, .52), z+.13)); g = shade(LEAF, k.uniform(.7, 1.7))
            if j == 3: [cyl(s, p, p+V((k.uniform(-.05, .05), k.uniform(-.05, .05), k.uniform(.14, .26))), .005, .002, 4, CLOTH, g) for _ in range(3)]
            else: h = k.uniform(.08, .19); cyl(s, p, p+UP*h, .004, None, 4, CLOTH, shade(g, .7)); [blob(s, p+UP*(h-q*.035)+D2(k.uniform(0, 6.3))*.022, (.026, .026, .010) if j < 2 else (.013, .013, .009), CLOTH, g, 1, 6) for q in range(4)]
    box(s, W(6.05, 1.78, .02), (1.0, .03, .10), PAINT, BUTCHER)
    for i, c in enumerate((WHT, TOM, BOTTLE)):
        X = 5.72+i*.33; cyl(s, W(X, 1.78, .035), W(X, 1.80, .10), .010, None, 7, PAINT, BRASS); cloth_p(s, lambda u, v: W(X+(u-.5)*(.10+.20*min(1, v*2.2)), 1.76-.86*v, .085+.022*math.sin(u*15+i)*(.3+v)), 14, 10, c); cloth_p(s, lambda u, v: W(X+(u-.5)*.20, 1.28-.16*v, .125+.010*math.sin(u*9)), 6, 3, shade(c, .8))
def loaf(s, x, y, z, a, k=1., c=CRUST):
    turned(s, x, y, a, z); blob(s, (0, 0, .055*k), (.15*k, .085*k, .062*k), PAINT, c, .85, 12); [obox(s, V((q*.065*k, 0, .108*k)), V((.55, .83, 0)), V((-.83, .55, 0)), UP, .045*k, .008*k, .007*k, PAINT, (.76, .58, .32)) for q in (-1, 0, 1)]; s.mat(M())

# ---- under the windows
def prep(s, col):
    a, b = -5.10, 3.10; y0 = 2.30; cupboards(s, col, a, b, y0, Y1, 11, F_S, BOTTLE, (.62, .60, .55)); z = TOP
    # sink under the middle window
    x = 0; box(s, (x, 2.60, z+.002), (.72, .44, .006), PAINT, INOX); box(s, (x, 2.60, z+.006), (.62, .34, .003), PAINT, (.20, .22, .22)); tube(s, [(x, 2.86, z), (x, 2.86, z+.26), (x, 2.78, z+.31), (x, 2.66, z+.27), (x, 2.65, z+.20)], .015, BRASS); [cyl(s, (x+k*.10, 2.86, z), (x+k*.10, 2.86, z+.06), .02, None, 8, PAINT, BRASS) for k in (-1, 1)]; [lettuce(s, x-.15+q*.17, 2.58+.05*q, z+.05, .8) for q in range(2)]
    # chopping stations
    for i, x in enumerate((-1.30, 1.35)): box(s, (x, 2.55, z+.020), (.62, .38, .04), PAINT, BUTCHER, .008); knife(s, x+.12, 2.44, z+.041, .15); k = random.Random(i)
    [cyl(s, (-1.50+q*.022, 2.60, z+.041), (-1.50+q*.022, 2.60, z+.050), .024, None, 9, PAINT, CARROT) for q in range(0, 8)] ; [carrot(s, -1.22+.03*q, 2.62-.045*q, z+.062, .1*q) for q in range(3)]; [blob(s, (1.18+q*.085, 2.62-.03*(q % 2), z+.075), (.042, .042, .038), PAINT, TOM, 1, 10) or cyl(s, (1.18+q*.085, 2.62-.03*(q % 2), z+.108), (1.18+q*.085, 2.62-.03*(q % 2), z+.118), .008, .003, 5, PAINT, LEAF) for q in range(3)]; [cyl(s, (1.42+.03*q, 2.47+.05*(q % 2), z+.041), (1.42+.03*q, 2.47+.05*(q % 2), z+.049), .038, None, 10, PAINT, TOM) for q in range(4)]
    # vegetables in crates, pans of peelings, oil, knife block, a pig that keeps the time
    k = random.Random(5); [crate(s, x, 2.62, z, k, c, .40, .44) for x, c in ((-3.0, (.60, .46, .20)), (-2.52, (.30, .06, .24)), (2.60, LEAF))]; [onion(s, -2.12+(q % 3)*.09, 2.52+(q//3)*.10, z+.04) for q in range(5)]; [bottle(s, .62+i*.10, 2.80, z, .28-.03*(i % 2), .034, c, BLK) for i, c in enumerate(((.50, .42, .06), (.24, .06, .04), LEAF, (.62, .30, .04)))]; extrude(s, [(1.90, 2.66, z), (1.90, 2.84, z), (1.90, 2.84, z+.26), (1.90, 2.74, z+.28)], (.16, 0, 0), PAINT, BUTCHER); [box(s, (1.93+i*.034, 2.755, z+.315), (.018, .028, .10), PAINT, BLK) for i in range(4)]
    # big tins and rice sacks stood on the end; wall tickets
    x = -4.72; [cyl(s, (x+(i % 3)*.25-(.0 if i < 3 else -.12), 2.66, z+(i//3)*.26), (x+(i % 3)*.25-(.0 if i < 3 else -.12), 2.66, z+.25+(i//3)*.26), .115, None, 18, PAINT, c) or cyl(s, (x+(i % 3)*.25-(.0 if i < 3 else -.12), 2.66, z+.05+(i//3)*.26), (x+(i % 3)*.25-(.0 if i < 3 else -.12), 2.66, z+.20+(i//3)*.26), .117, None, 18, PAINT, WHT, False) for i, c in enumerate((TOM, BOTTLE, TOM, (.70, .48, .08), TOM))]; [text(s, t, .045, (x+i*.25, 2.541, z+.125), F_S, UP, PAINT, BLK, 1) for i, t in enumerate(('BEANS', 'PEAS', 'BEANS'))]
    [blob(s, (-5.55+.02*i, 2.55, .16+i*.27), (.26, .24, .17), CLOTH, (.62, .54, .38), .8, 14) for i in range(2)]; text(s, 'FLOUR', .09, (-5.53, 2.305, .43), F_S, UP, PAINT, BLK, 1); cbox(col, (-5.85, 2.28, 0), (-5.2, Y1, .62))
    display(s, 'covers', (-3.72, Y1, 1.92), F_S, UP, 1.56, .78, 10, .025); display(s, 'menu', (3.30, Y1, 1.95), F_S, UP, 1.24, .62, 0, .02)
def knife(s, x, y, z, a): turned(s, x, y, a, z); extrude(s, [(-.02, -.018, 0), (.17, -.018, 0), (.21, .012, 0), (-.02, .020, 0)], (0, 0, .004), PAINT, STEEL); box(s, (-.075, 0, .008), (.115, .026, .016), PAINT, BLK, .004); s.mat(M())
def carrot(s, x, y, z, a): d = D2(a); cyl(s, V((x, y, z))-d*.09, V((x, y, z))+d*.08, .006, .023, 9, PAINT, CARROT); [cyl(s, V((x, y, z))+d*.08, V((x, y, z))+d*.15+D2(a+1.57)*q*.03+UP*.01, .006, .002, 4, PAINT, LEAF) for q in (-1, 0, 1)]
def onion(s, x, y, z): blob(s, (x, y, z), (.044, .044, .040), PAINT, (.60, .30, .10), 1, 10); cyl(s, (x, y, z+.035), (x, y, z+.062), .010, .003, 5, PAINT, (.60, .42, .20))
def lettuce(s, x, y, z, k=1.): blob(s, (x, y, z+.02), (.065*k, .065*k, .055*k), CLOTH, (.34, .52, .14), 1, 9); [cloth_p(s, lambda u, v, t=t: V((x, y, z-.03))+D2(t+(u-.5)*1.5)*k*(.045+.055*v)+UP*k*(.02+.10*v+.012*math.sin(u*14)*v), 5, 2, shade(LEAF, 1.1+.3*(t % 1))) for t in [i*1.05 for i in range(6)]]
def pastry(s, col):
    a, b = 3.95, 6.45; y0 = 2.26; cupboards(s, col, a, b, y0, Y1, 3, F_S, TERRA, (.72, .70, .67)); z = TOP; x, y = MIX
    # big mixer; its whisk is in SPIN
    box(s, (x, y+.10, z+.03), (.32, .50, .06), PAINT, TOM, .015); box(s, (x, y+.26, z+.26), (.18, .16, .44), PAINT, TOM, .04); box(s, (x, y+.08, z+.52), (.22, .52, .17), PAINT, TOM, .06); bell(s, (x, y-.06, z+.06), (x, y-.06, z+.28), .09, .165, 22, PAINT, INOX, INOX); cyl(s, (x, y-.06, z+.17), (x, y-.06, z+.20), .105, .115, 20, PAINT, (.76, .66, .44)); cyl(s, (x+.112, y+.05, z+.52), (x+.13, y+.05, z+.52), .03, None, 12, PAINT, BRASS); text(s, 'DOUGH NUT', .030, (x-.112, y+.06, z+.52), F_W, UP, PAINT, WHT, 1)
    cyl(s, (5.05, 2.42, z+.035), (5.45, 2.52, z+.035), .034, None, 12, PAINT, BUTCHER); [cyl(s, p, q, .014, None, 8, PAINT, BUTCHER) for p, q in (((4.95, 2.395, z+.035), (5.05, 2.42, z+.035)), ((5.45, 2.52, z+.035), (5.55, 2.545, z+.035)))]; blob(s, (5.72, 2.52, z+.05), (.15, .13, .075), CLOTH, (.76, .68, .50), 1, 14); [cyl(s, (6.05+(i % 2)*.17, 2.74-(i//2)*.17, z), (6.05+(i % 2)*.17, 2.74-(i//2)*.17, z+.17-.03*i), .07, None, 14, PAINT, WHT) or cyl(s, (6.05+(i % 2)*.17, 2.74-(i//2)*.17, z+.17-.03*i), (6.05+(i % 2)*.17, 2.74-(i//2)*.17, z+.19-.03*i), .074, None, 14, PAINT, BUTCHER) for i in range(4)]; disc(s, (5.4, 2.5, z+.0012), EAST, NORTH, .19, PAINT, WHT, 13)
    # cookery books and a shelf of tins over the table
    box(s, (5.35, Y1-.12, 1.52), (2.0, .24, .03), PAINT, BUTCHER); [box(s, (x_, Y1-.08, 1.45), (.03, .16, .12), PAINT, BRASS) for x_ in (4.5, 6.2)]; k = random.Random(8); s.mat(M()); x_ = 4.42
    while x_ < 5.4: t, h = k.uniform(.025, .055), k.uniform(.20, .30); box(s, (x_+t/2, Y1-.12, 1.535+h/2), (t-.003, .18, h), PAINT, k.choice((TOM, BOTTLE, BONE, TERRA, (.12, .26, .40), YEL))); x_ += t
    [cyl(s, (5.62+i*.22, Y1-.12, 1.535), (5.62+i*.22, Y1-.12, 1.72-.03*i), .09-.008*i, None, 16, PAINT, COPPER) for i in range(3)]; label(s, (5.35, Y1-.002, 2.22), F_S, 1.5, 'FLOUR IS NOT A WEAPON', BOTTLE, WHT, .065)
def washup(s, col):
    """dish machine and sinks along the end wall"""
    x0 = -HX+.05; f = x0+.66; ya, yb = -1.95, 1.95; m = (ya+yb)/2; solid(s, col, (x0, ya, .10), (f, yb, TOP-.05), PAINT, INOX, .008); box(s, (x0+.30, m, .05), (.56, yb-ya-.06, .10), PAINT, BLK); box(s, (x0+.34, m, TOP-.025), (.72, yb-ya+.04, .05), PAINT, INOX, .010); w = (yb-ya)/5; [box(s, (f+.010, ya+(i+.5)*w, .48), (.02, w-.03, .68), PAINT, shade(INOX, .85), .004) or box(s, (f+.03, ya+(i+.5)*w, .74), (.016, .30, .016), PAINT, BRASS) for i in range(5)]
    for y in (.65, 1.35): box(s, (x0+.34, y, TOP+.002), (.46, .56, .006), PAINT, STEEL); box(s, (x0+.34, y, TOP+.006), (.38, .48, .003), PAINT, (.18, .20, .20))
    blob(s, (x0+.34, 1.35, TOP), (.18, .22, .055), PAINT, (.76, .84, .86), .8, 14); [blob(s, (x0+.34+.05*math.cos(i*2.1)*(1+i % 3), 1.35+.06*math.sin(i*2.1)*(1+i % 3), TOP+.05), (.035, .035, .03), PAINT, WHT, 1, 7) for i in range(9)]; tube(s, [(x0+.10, 1.0, TOP), (x0+.10, 1.0, 1.72), (x0+.16, 1.0, 1.82), (x0+.30, 1.0, 1.80), (x0+.36, 1.0, 1.62), (x0+.35, 1.0, 1.40)], .014, BRASS); [ring(s, (x0+.36, 1.0, 1.44+i*.03), EAST, NORTH, .024, .005, STEEL, 10) for i in range(7)]; bell(s, (x0+.35, 1.0, 1.40), (x0+.35, 1.0, 1.30), .015, .035, 12, PAINT, BLK)
    y = -.55; box(s, (x0+.34, y, 1.42), (.68, .84, .72), PAINT, INOX, .03); box(s, (f+.026, y, 1.42), (.02, .70, .52), PAINT, shade(INOX, .8), .006); box(s, (f+.055, y, 1.18), (.03, .60, .03), PAINT, BRASS, .008); [cyl(s, (f+.02, y-.30+i*.09, 1.73), (f+.032, y-.30+i*.09, 1.73), .018, None, 10, (GREEN, WHITE, RED)[i], OFF) for i in range(3)]; text(s, 'SPLASH 3000', .065, (f+.0375, y, 1.50), F_E, UP, PAINT, BOTTLE, 1)
    for yy in (-1.42,): box(s, (x0+.34, yy, TOP+.03), (.50, .50, .06), PAINT, (.16, .34, .44), .008); [cyl(s, (x0+.34, yy-.20+i*.05, TOP+.17), (x0+.34, yy-.192+i*.05, TOP+.17), .125, None, 18, PAINT, WHT) for i in range(9)]
    box(s, (x0+.14, m-.1, 2.06), (.28, 3.3, .03), PAINT, INOX); [box(s, (x0+.08, q, 1.99), (.16, .03, .12), PAINT, BRASS) for q in (-1.5, 0, 1.3)]; k = random.Random(13); [cyl(s, (x0+.15, -1.62+i*.34, 2.075), (x0+.15, -1.62+i*.34, 2.075+h), .14, None, 18, PAINT, (INOX, COPPER, INOX)[i % 3]) or cyl(s, (x0+.15, -1.62+i*.34, 2.075+h), (x0+.15, -1.62+i*.34, 2.09+h), .146, None, 18, PAINT, STEEL) for i, h in enumerate([k.uniform(.14, .30) for _ in range(10)])]; label(s, V((-HX+.052, 2.42, 1.72)), F_E, .72, 'YOU ATE IT', BONE, BLK, .06); label(s, V((-HX+.052, 2.42, 1.60)), F_E, .72, 'YOU WASH IT', BONE, BLK, .06)
    # bin, mop, apron hooks in the corner by the cold room
    bell(s, (-6.62, 2.52, 0), (-6.62, 2.52, .62), .19, .24, 20, PAINT, BOTTLE, GRAPH); cyl(s, (-6.62, 2.52, .60), (-6.62, 2.52, .70), .25, .20, 20, PAINT, shade(BOTTLE, 1.3)); text(s, 'COMPOST', .055, (-6.62, 2.29, .40), F_S, UP, PAINT, WHT, 1); cbox(col, (-6.9, 2.28, 0), (-6.36, 2.78, .7))
def sills(s): k = random.Random(19); [plant(s, x+q, 3.22, SILL+.002, k.uniform(.22, .32), k) for x in WINX for q in (-.25, .06, .32)]
def plate(s, x, y, z, kind, k=1.):
    """a plated meal"""
    cyl(s, (x, y, z), (x, y, z+.014), .075*k, .125*k, 20, PAINT, WHT); cyl(s, (x, y, z+.0145), (x, y, z+.0155), .088*k, None, 18, PAINT, BONE); z += .016; q = random.Random(f'{x:.2f}{y:.2f}')
    if kind == 'stew': blob(s, (x, y, z), (.078, .078, .020), PAINT, (.44, .15, .04), 1, 14); [blob(s, (x+q.uniform(-.05, .05), y+q.uniform(-.05, .05), z+.018), (.013, .013, .010), PAINT, q.choice((CARROT, LEAF, (.70, .60, .36))), 1, 6) for _ in range(8)]
    elif kind == 'greens': [blob(s, (x+q.uniform(-.045, .045), y+q.uniform(-.045, .045), z+q.uniform(.01, .035)), (.028, .024, .016), CLOTH, shade(LEAF, q.uniform(.8, 1.7)), 1, 6) for _ in range(12)]; [blob(s, (x+q.uniform(-.05, .05), y+q.uniform(-.05, .05), z+.045), (.014, .014, .013), PAINT, TOM, 1, 7) for _ in range(3)]
    elif kind == 'fish': blob(s, (x-.01, y, z+.014), (.080, .030, .018), PAINT, (.60, .52, .46), 1, 14); extrude(s, [(x+.062, y, z+.010), (x+.105, y+.032, z+.010), (x+.105, y-.032, z+.010)], (0, 0, .008), PAINT, (.50, .42, .36)); blob(s, (x-.062, y-.012, z+.027), (.005, .005, .005), PAINT, BLK, 1, 6); cyl(s, (x, y+.055, z), (x, y+.055, z+.008), .025, None, 10, PAINT, YEL)
    elif kind == 'pie': cyl(s, (x, y, z), (x, y, z+.045), .062, .072, 16, PAINT, CRUST); blob(s, (x, y, z+.045), (.072, .072, .020), PAINT, shade(CRUST, 1.2), 1, 14)
    else: [blob(s, (x+.045*math.cos(t), y+.045*math.sin(t), z+.012), (.028, .028, .020), PAINT, (.76, .52, .18), 1, 8) for t in (0, 1.57, 3.14, 4.71)]; blob(s, (x, y, z+.025), (.024, .024, .018), PAINT, TOM, 1, 8)

# ================================================================== PARTS THAT MOVE
def spoon(s): d = V((.10, 0, 0)); cyl(s, d+UP*.04, V((.02, 0, .52)), .009, .011, 8, PAINT, BUTCHER); [blob(s, (.13*math.cos(t)*q, .13*math.sin(t)*q, .238), (.018, .018, .012), PAINT, c, 1, 7) for t, q, c in ((.6, 1, CARROT), (2.0, .7, LEAF), (3.2, 1.1, (.70, .58, .30)), (4.4, .8, CARROT), (5.4, 1.1, LEAF))]
def whisk(s): cyl(s, (0, 0, -.06), (0, 0, .06), .016, None, 10, PAINT, STEEL); [tube(s, [(.012*math.cos(t), .012*math.sin(t), -.05), (.085*math.cos(t), .085*math.sin(t), -.17), (.070*math.cos(t), .070*math.sin(t), -.25), (0, 0, -.29)], .005, STEEL, 5) for t in [i*math.pi/3 for i in range(6)]]
def chefarm(s):
    limb(s, [(0, 0, 0), (0, 0, .42), (-.32, -.02, .62), (-.56, -.04, .34)], .060, WHT, COPPER); cyl(s, (-.56, -.04, .34), (-.57, -.04, .26), .024, None, 10, PAINT, GRAPH); cyl(s, (-.57, -.04, .28), (-.50, -.10, .10), .008, None, 6, PAINT, STEEL); box(s, (-.47, -.12, .068), (.13, .11, .006), PAINT, STEEL); cyl(s, (-.47, -.12, .073), (-.47, -.12, .088), .062, None, 16, PAINT, (.70, .44, .16)); cyl(s, (-.32, -.02, .67), (-.32, -.02, .72), .055, None, 14, PAINT, WHT); blob(s, (-.32, -.02, .78), (.085, .085, .055), CLOTH, WHT, 1, 12)
def ladles(s): tube(s, [(0, 0, 0), (0, .012, -.03), (0, 0, -.05)], .004, STEEL, 4); box(s, (0, 0, -.21), (.016, .008, .32), PAINT, INOX); bell(s, (0, .0, -.37), (0, .075, -.375), .03, .052, 14, PAINT, INOX, INOX); cyl(s, (0, -.002, -.37), (0, .002, -.37), .03, None, 12, PAINT, INOX)
def hand(s): box(s, (0, 0, .045), (.005, .002, .150), PAINT, TOM); cyl(s, (0, -.002, 0), (0, .004, 0), .008, None, 8, PAINT, TOM)
SPIN = [('Spin_Y_12_StewSpoon', spoon, POT), ('Spin_Y_75_Whisk', whisk, (MIX[0], MIX[1]-.06, TOP+.39)), ('Swing_Y_8_34_ChefArm', chefarm, (CHEF[0], CHEF[1], CHEF[2]+.10)), ('Swing_Z_14_7_Ladle1', ladles, (.36, -.13, 2.09)), ('Swing_Z_17_9_Ladle2', ladles, (.46, -.13, 2.09)), ('Spin_Z_1_SecondHand', hand, (5.6, WALL_Y+.056, 2.30))]

# ================================================================== SETTINGS
def pot(s, x, y, r, h, c, fill=None, lid=False):
    z = TOP+.045; bell(s, (x, y, z), (x, y, z+h), r, r, 22, PAINT, c, INOX); cyl(s, (x, y, z), (x, y, z+.006), r, None, 22, PAINT, c); [box(s, (x+k*(r+.025), y, z+h*.8), (.05, .09, .016), PAINT, BRASS, .004) for k in (-1, 1)]; fill and cyl(s, (x, y, z+.006), (x, y, z+h*.80), r*.93, None, 20, PAINT, fill)
    lid and (cyl(s, (x, y, z+h), (x, y, z+h+.03), r*1.03, r*.6, 22, PAINT, c), blob(s, (x, y, z+h+.045), (.022, .022, .018), PAINT, BLK, 1, 8))
def pan(s, x, y, r, a, c, k, foods):
    z = TOP+.045; bell(s, (x, y, z), (x, y, z+.05), r*.85, r, 20, PAINT, c, c); cyl(s, (x, y, z), (x, y, z+.008), r*.85, None, 20, PAINT, c); d = D2(a); cyl(s, V((x, y, z+.04))+d*r, V((x, y, z+.08))+d*(r+.22), .012, None, 7, PAINT, BLK); [blob(s, (x+q*math.cos(t), y+q*math.sin(t), z+.022), (.030, .026, .016), PAINT, k.choice(foods), 1, 7) for t, q in [(k.uniform(0, 6.3), r*.7*math.sqrt(k.random())) for _ in range(11)]]
def ooze(s, P):
    P = [V(p) for p in P]; R = [.075, .070, .058, .040, .034]; L = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for j in range(5): t = j/5; L.append((.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3), R[i]*(1-t)+R[i+1]*t))
    [cyl(s, p, q, u, v, 12, PAINT, GOO, False) or blob(s, q, (v*.995,)*3, PAINT, GOO, 1, 10) for (p, u), (q, v) in zip(L, L[1:])]
def stewpot(s): pot(s, POT[0], POT[1], .19, .30, COPPER, (.44, .15, .04))
def pawprints(s, pts):
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        p, q = V(p), V(q); d = (q-p).normalized(); n = UP.cross(d); L = (q-p).length; m = int(L/.15)
        for j in range(m): c = p+d*(j+.5)*.15+n*(.035 if j % 2 else -.035)+UP*.0075; disc(s, c, EAST, NORTH, .017, PAINT, WHT, 8); [disc(s, c+d*.024+n*e, EAST, NORTH, .008, PAINT, WHT, 6) for e in (-.015, 0, .015)]
def setting(s, kind):
    k = random.Random('galley'+kind); z = TOP
    if kind != 'C': stewpot(s)
    if kind == 'A':
        pan(s, -2.55, .32, .15, -2.2, IRON, k, (CARROT, LEAF, (.62, .16, .30))); pot(s, -2.60, .82, .14, .20, INOX, None, True); pan(s, -1.72, .32, .16, -1.3, COPPER, k, ((.70, .46, .20), (.54, .30, .10))); pot(s, -.98, .84, .15, .22, INOX, (.78, .72, .54)); pot(s, -.98, .32, .12, .13, COPPER, (.62, .10, .03)); [cyl(s, (-.32+q*.19, .30+p*.17, z+.027), (-.32+q*.19, .30+p*.17, z+.037), .066, None, 16, PAINT, (.72, .48, .18)) for q in range(2) for p in range(2)]
        D = ('stew', 'greens', 'fish', 'pie', 'cakes'); my = (IY0+IY1)/2; [plate(s, 1.22+i*.33, y, z+.001, D[(i+j*2) % 5]) for i in range(5) for j, y in enumerate((.20, .97)) if (i, j) != (4, 0)]; [plate(s, 1.25+i*.33, my, z+.454, D[(i+3) % 5], .95) for i in range(5)]
        cat(s, 3.05, .25, .006); bowl(s, -.62, 2.58, z, (.30, .10, .05), k); lettuce(s, 2.25, 2.42, z+.05, 1); book(s, .95, 2.45, z, .2, TOM)
        [loaf(s, 6.10, 2.42, z, .3), loaf(s, 5.15, 2.74, z, 1.4)]; crate(s, -4.35, -1.95, .006, k, TOM, .44, .56); crate(s, -4.85, -1.93, .006, k, (.60, .46, .20), .44, .56); crate(s, -4.60, -1.94, .19, k, LEAF, .44, .56)
    elif kind == 'B':
        [loaf(s, 1.25+(i % 5)*.32, y, z+.001, 1.571, 1.) for y in (.22, .97) for i in range(5)]; [loaf(s, 1.25+i*.33, .58, z+.454, 1.571, .85) for i in range(5)]
        # cooling rack on wheels
        X, Y = 3.55, -.35; [cyl(s, (X+a*.28, Y+b*.24, .08), (X+a*.28, Y+b*.24, 1.72), .014, None, 8, PAINT, INOX) or castor(s, X+a*.28, Y+b*.24) for a in (-1, 1) for b in (-1, 1)]
        for j in range(6): zz = .22+j*.27; box(s, (X, Y, zz), (.56, .48, .012), PAINT, INOX); [loaf(s, X-.17+q*.17, Y+p, zz+.007, 1.571, .75) for q in range(3) for p in (-.12, .12)] if j % 2 else [blob(s, (X-.20+q*.10, Y-.17+p*.115, zz+.03), (.043, .043, .030), PAINT, shade(CRUST, k.uniform(.9, 1.4)), 1, 8) for q in range(5) for p in range(4)]
        # three-tier cake at the end of the hob
        [pot(s, -2.60, .84, .14, .12, COPPER, (.24, .10, .04)), pot(s, -.98, .32, .14, .16, INOX, (.70, .10, .16), False)]; x, y = 5.1, 2.60; [cyl(s, (x, y, z+h0), (x, y, z+h1), r, None, 28, PAINT, c) or [blob(s, (x+r*math.cos(t), y+r*math.sin(t), z+h0+.012), (.018, .018, .016), PAINT, TOM if h0 else COPPER, 1, 6) for t in [i*2*math.pi/16 for i in range(16)]] for r, h0, h1, c in ((.21, .0, .14, WHT), (.15, .14, .26, (.80, .58, .54)), (.09, .26, .36, WHT))]; [cyl(s, (x+e*.03, y, z+.36), (x+e*.03, y, z+.43), .012, .008, 8, PAINT, c) or blob(s, (x+e*.03, y, z+.44), (.013, .013, .013), PAINT, (.72, .48, .34), 1, 8) for e, c in ((-1, BLK), (1, WHT))]
        [disc(s, (a+r*math.cos(t), b+r*math.sin(t), .0052+i*.00002), EAST, NORTH, k.uniform(.006, .045)*(1.25-r/.6), PAINT, shade(WHT, k.uniform(.8, 1)), 7) for a, b, n in ((4.7, 1.9, 90), (4.0, 1.5, 50)) for i, (r, t) in enumerate([(.55*k.random()**.8, k.uniform(0, 6.3)) for _ in range(n)])]; pawprints(s, [(4.3, 1.4, 0), (3.2, -1.5, 0), (1.1, -1.75, 0), (-3.2, -1.2, 0), (-4.4, .5, 0)]); cat(s, -4.45, .72, .006); [box(s, (-.12, .30+q*.42, z+.045), (.60, .34, .03), PAINT, IRON, .006) or [blob(s, (-.33+i*.14, .22+q*.42+j*.16, z+.075), (.05, .05, .030), PAINT, (.70, .46, .18), 1, 8) for i in range(4) for j in range(2)] for q in range(2)]
        book(s, 5.85, 2.44, z, -.2, BOTTLE)
    else:
        x, y, zz = POT; pot(s, x, y, .19, .30, COPPER); P = [(x, y, zz+.28, .20, .15), (x-.05, y-.30, z+.10, .26, .10), (x+.30, y+.05, z+.09, .30, .09), (x-.40, y+.05, z+.09, .30, .09), (x+.05, y-.65, z+.07, .28, .09), (x+.70, y-.20, z+.06, .24, .07), (x-.75, y-.30, z+.06, .26, .07)]
        [blob(s, (a, b, c), (r, r*.9, h), PAINT, shade(GOO, k.uniform(.85, 1.2)), 1, 18) for a, b, c, r, h in P]; [ooze(s, [(x+a, .22, z+.05), (x+a+.01, .06, z+.07), (x+a+.03, -.08, z-.02), (x+a+.02, -.11, z-h*.6), (x+a, -.12, max(.05, z-h-.22))]) or blob(s, (x+a, -.12, max(.05, z-h-.24)), (.06, .05, .08), PAINT, GOO, 1, 10) for a, h in ((-.65, .22), (-.15, .62), (.25, .35), (.60, .15))]; blob(s, (x-.15, -.30, .02), (.62, .34, .05), PAINT, GOO, 1, 20); blob(s, (x+.42, -.42, .015), (.30, .20, .035), PAINT, GOO, 1, 14)
        # it has eyes
        for a, b, c, r in ((x-.10, y-.10, zz+.42, .065), (x+.10, y-.13, zz+.46, .080), (x-.02, y-.40, z+.21, .045), (x+.36, y-.20, z+.20, .040), (x-.30, -.42, .09, .05)): cyl(s, (a, b, c-.16), (a, b, c), .030, .035, 10, PAINT, GOO); blob(s, (a, b, c), (r, r, r), PAINT, WHT, 1, 14); d = V((.35, -.92, .15)).normalized(); blob(s, V((a, b, c))+d*r*.66, (r*.46,)*3, PAINT, LEAF, 1, 10); blob(s, V((a, b, c))+d*r*.93, (r*.24,)*3, PAINT, BLK, 1, 8)
        [blob(s, (x+k.uniform(-1.1, 1.8), k.uniform(-1.9, -.4), .008), (r, r*k.uniform(.6, 1), .014), PAINT, GOO, 1, 10) for r in [k.uniform(.03, .11) for _ in range(12)]]; [blob(s, (a, -.092, c), (r, .012, r), PAINT, GOO, 1, 10) for a, c, r in ((-2.6, 2.25, .09), (-1.7, 2.22, .12), (-1.2, 2.26, .06), (-.6, 2.2, .08))]
        [cone(s, a, b) for a, b in ((-3.05, -.55), (-2.0, -1.05), (-.75, -.70))]; bucket(s, -.35, -1.35, 0, YEL); cyl(s, (-.35, -1.35, .10), (.05, -1.10, 1.40), .014, None, 8, PAINT, BUTCHER); [cyl(s, (-.35, -1.35, .10), (-.35+.10*math.cos(t), -1.35+.10*math.sin(t), .06), .02, .03, 6, CLOTH, WHT) for t in range(6)]
        X, Y = -1.45, -1.45; extrude(s, [(X-.32, Y, .04), (X+.32, Y, .04), (X+.28, Y+.18, .92), (X-.28, Y+.18, .92)], (0, .016, .004), PAINT, YEL); extrude(s, [(X-.32, Y+.44, .04), (X+.32, Y+.44, .04), (X+.28, Y+.24, .92), (X-.28, Y+.24, .92)], (0, -.016, .004), PAINT, YEL); u = V((0, .2, .98)).normalized(); n = EAST.cross(u); [text(s, t, h, V((X, Y, .04))+u*q+n*.004, EAST, u, PAINT, BLK, 1) for t, h, q in (('DO NOT EAT', .085, .70), ('DO NOT FEED', .080, .52), ('DO NOT NAME', .078, .34))]; text(s, 'HIS NAME IS COLIN', .042, V((X, Y, .04))+u*.18+n*.004, EAST, u, PAINT, GOO, 1)
        cat(s, 2.05, .24, z+.002); [plate(s, 1.3+i*.4, .97, z+.001, 'cakes') for i in range(3)]; book(s, 1.45, .22, z, .15, GOO)
LAMPS = [((-5.2, -.4, 2.7), .85, 6, 'n'), ((-3.4, 1.8, 2.6), .6, 5, 'n'), ((-1.3, .56, 1.85), .55, 4.5, 'w'), ((-1.6, -1.4, 2.7), .75, 6, 'n'), ((1.9, .56, 1.50), .35, 3.2, 'w'), ((1.8, -1.2, 2.7), .75, 6, 'n'), ((1.6, 1.9, 2.6), .5, 5, 'n'), ((4.6, 1.2, 2.7), .75, 6, 'n'), ((4.95, -.15, 1.30), .42, 4.5, 'e')]
VIEWS = {'door': ((.2, -2.55, 1.7), (-.9, 1.2, 1.2), 12, 0), 'island': ((2.9, -1.7, 1.65), (-1.0, .9, 1.25), 14, 0), 'pass': ((3.2, -.6, 1.6), (1.2, .9, 1.15), 15, 0), 'oven': ((3.0, -1.2, 1.65), (6.6, .3, 1.15), 14, 0), 'cold': ((-3.4, -.3, 1.65), (-5.6, -2.9, 1.2), 13, 0), 'wash': ((-3.6, -.7, 1.7), (-6.8, 1.0, 1.15), 13, 0), 'prep': ((-3.4, 1.75, 1.65), (.6, 2.7, 1.1), 14, 0), 'pastry': ((3.5, .9, 1.65), (5.6, 2.8, 1.25), 14, 1), 'bake': ((-.5, -2.3, 1.7), (3.6, 1.2, 1.0), 14, 1), 'colin': ((-.4, -2.1, 1.65), (-2.0, .5, 1.05), 15, 2), 'corner': ((4.0, -1.5, 1.65), (6.9, -2.6, 1.15), 15, 0), 'dresser': ((1.2, -.5, 1.65), (2.9, -2.9, 1.35), 13, 0)}
