"""Stores: a small, packed room. Tall rack with a ladder at the port end, rolling stacks on floor rails at the other, a storekeeper's counter by the door, a packing table, and TALLY, who counts things.
Room space as in mess.py, x from -4.65 to 4.65. The shelves are part of the room; what stands on them is the setting: A spare parts, B food, C linen and kit, D lost property."""
import cabin, office
from mess import *
from office import local, pile, sheet, terminal, carton
from medbay import limb, castor, bottle
from lounge import cloth, extrude, book, pillow
from gym import tube, ring
from mach import label, cone, cloth_p, hazard, spanner, helmet
from galley import knife
HX = 4.65; WINX = (-.8, .8); WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; VARIANTS = 'ABCD'; shutter = cabin.shutter      # the hull gives each room one of the two windows
SAGE_ = (.58, .62, .55); TANG = (.80, .30, .045); INKB = (.055, .15, .22); PLY = (.52, .37, .20); FORE = (.075, .22, .17); OLIVE = (.44, .47, .36); BRASS = (.52, .35, .11); WALNUT = (.25, .13, .06); CARD = (.47, .32, .17); PAPER = (.82, .79, .68); GRAPH = (.10, .11, .13); MUST = (.70, .44, .06); TEAL_ = (.06, .30, .32); PLUM = (.30, .08, .20); BRICK = (.52, .12, .06); CREAM_ = (.78, .73, .60); ROSE = (.70, .34, .34); SKY_ = (.24, .44, .60)
COLOUR = {'w': [1, .84, .60], 'n': [1, .95, .86], 'c': [.70, .86, 1]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
RX0, RX1 = -4.59, -3.85; RY = [-2.86+1.43*i for i in range(5)]; RZ = (.14, .84, 1.54, 2.24)                    # port rack
SY = [-.85+1.235*i for i in range(4)]; SZ = (.17, .63, 1.09, 1.55, 2.01); STACK = ((1.75, 2.30), (2.33, 2.88), (4.03, 4.58))      # rolling stacks: extents in x
TX0, TX1, TY0, TY1, TT = -2.50, -1.10, .45, 1.25, .92; TALLY = (1.02, 1.92); LADY = 1.70

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, SAGE_, TANG, (FLOOR, WARM), SKIN); windows(s, col, HX, WINX, SAGE_, INKB, SKIN)
    ceiling(s, HX, 0, [-2.4, 2.4], (-1, 1), [-1.6, 1.6], ((.46, .48, .44), INKB, INKB), (MECH, (.22, .24, .24)), ((-1.88, .08, TANG), (-1.70, .05, STEEL), (1.82, .11, (.36, .38, .34))), SKIN)
    paint(s); trim(s); rack(s, col); ladder(s, col); stacks(s, col); counter(s, col); table(s, col); sill_shelf(s, col); trolley(s, col); tally(s, col); cbox(col, (-3.10, 2.08, 0), (-1.72, Y1, 1.0)); cyl(s, (0, -.55, 3.12), (0, -.55, 3.32), .035, None, 12, PAINT, GRAPH)
def paint(s):
    """yellow lines, bay numbers, rails for the stacks"""
    z = .005; hazard(s, -.75, -2.90, .75, -2.62)
    for x0, y0, x1, y1 in ((-3.74, -1.9, -3.69, 2.86), (1.52, -1.17, 4.55, -1.12), (1.52, -1.12, 1.57, 2.40)): quad(s, x0, y0, x1, y1, z, PAINT, YEL)
    [text(s, str(i+1), .26, (-3.48, (RY[i]+RY[i+1])/2, z), NORTH, WEST, PAINT, YEL, 2) for i in range(1, 3)]
    for y in (-.45, .95, 2.35): quad(s, 1.62, y-.05, 4.02, y+.05, .004, PAINT, GRAPH); [box(s, (2.82, y+e*.022, .010), (2.40, .012, .014), PAINT, STEEL) for e in (-1, 1)]
def trim(s):
    for a, b in ((-3.8, -.74), (.74, HX-.05)): box(s, ((a+b)/2, WALL_Y+.012, .52), (b-a, .024, 1.04), PAINT, FORE); box(s, ((a+b)/2, WALL_Y+.022, 1.06), (b-a, .044, .05), PAINT, TANG)
    box(s, (-.95, Y1-.012, .52), (5.3, .024, 1.04), PAINT, FORE); box(s, (-.95, Y1-.022, 1.06), (5.3, .044, .05), PAINT, TANG)
def rack(s, col):
    """tall pallet rack across the whole port end"""
    cbox(col, (RX0, RY[0]-.04, 0), (RX1, RY[-1]+.04, 2.95)); m = (RX0+RX1)/2
    for y in RY:
        for x in (RX0+.04, RX1-.04): box(s, (x, y, 1.47), (.07, .06, 2.94), PAINT, INKB); box(s, (x, y, .01), (.12, .10, .02), PAINT, GRAPH)
        for i in range(4): cyl(s, (RX0+.07, y, .20+i*.70), (RX1-.07, y, .85+i*.62), .013, None, 6, PAINT, INKB)
        for z in [.30+i*.14 for i in range(18)]: box(s, (RX1-.004, y, z), (.004, .018, .05), PAINT, BLK)
    for z in RZ:
        [box(s, (x, 0, z-.045), (.05, RY[-1]-RY[0], .09), PAINT, TANG) for x in (RX0+.04, RX1-.03)]; box(s, (m, 0, z-.008), (RX1-RX0-.10, RY[-1]-RY[0]-.06, .016), PAINT, PLY)
        for i in range(4): y = (RY[i]+RY[i+1])/2; box(s, (RX1+.002, y, z-.045), (.012, .30, .07), PAINT, PAPER); text(s, f'P{i+1}-{RZ.index(z)+1}', .048, (RX1+.0085, y, z-.045), F_E, UP, PAINT, BLK, 1)
    cyl(s, (RX1+.08, RY[0], 2.80), (RX1+.08, RY[-1], 2.80), .018, None, 10, PAINT, BRASS); [box(s, (RX1+.04, y, 2.80), (.10, .03, .03), PAINT, INKB) for y in RY]
def ladder(s, col):
    y = LADY; a, b = V((RX1+.62, y, .05)), V((RX1+.10, y, 2.82)); cbox(col, (RX1, y-.24, 0), (RX1+.60, y+.24, 2.0))
    for k in (-1, 1): e = NORTH*k*.21; tube(s, [a+e, b+e], .021, TANG); cyl(s, a+e-NORTH*.02, a+e+NORTH*.02, .05, None, 14, PAINT, BLK); tube(s, [b+e, b+e+V((-.05, 0, .05)), b+e+V((-.05, 0, -.03))], .012, BRASS, 6)
    for i in range(1, 9): p = a.lerp(b, i/9.4); box(s, p, (.10, .42, .022), PAINT, WALNUT)
    label(s, a.lerp(b, .30)+V((.03, 0, .055)), F_E, .34, 'ONE AT A TIME', YEL, BLK, .034)
def frame_at(kind, i, j):
    """space of one shelf cell: x to the right along its front, y inwards, z up from the board. Also its width, depth and clear height"""
    if kind == 'P': return M.Translation((RX1-.03, RY[i]+.045, RZ[j])) @ M.Rotation(math.pi/2, 4, 'Z'), 1.34, .64, (.58, .58, .58, .66)[j]
    if kind == 'W': return M.Translation((1.75+.02, SY[3-i]-.03, SZ[j])) @ M.Rotation(-math.pi/2, 4, 'Z'), 1.175, .50, .41
    if kind == 'E': return M.Translation((2.88-.02, SY[i]+.03, SZ[j])) @ M.Rotation(math.pi/2, 4, 'Z'), 1.175, .50, .41
    if kind == 'S': return M.Translation((4.03+.02, SY[3-i]-.03, SZ[j])) @ M.Rotation(-math.pi/2, 4, 'Z'), 1.175, .50, .41
    return M.Translation((-1.46+i*.98, 2.53, (.10, .52)[j])), .92, .36, .36                                                     # 'L': low shelf under the windows
def stacks(s, col):
    """two rolling units and a fixed one; the gap between them is wherever somebody last wound it"""
    for n, (a, b) in enumerate(STACK):
        m = (a+b)/2; y0, y1 = SY[0]-.03, SY[-1]+.03; cbox(col, (a, y0-.10 if n < 2 else y0, 0), (b, y1, 2.5)); box(s, (m, (y0+y1)/2, .08), (b-a-.04, y1-y0, .10), PAINT, GRAPH)
        for y in SY: box(s, (m, y, 1.30), (b-a, .035, 2.36), PAINT, OLIVE)
        for z in SZ+(2.47,): box(s, (m, (y0+y1)/2, z-.012), (b-a-.01, y1-y0-.01, .024), PAINT, shade(OLIVE, 1.15))
        if n != 1: box(s, (b-.012 if n == 0 else b-.006, (y0+y1)/2, 1.30), (.012, y1-y0-.02, 2.3), PAINT, shade(OLIVE, .7))
        else: box(s, (a+.012, (y0+y1)/2, 1.30), (.012, y1-y0-.02, 2.3), PAINT, shade(OLIVE, .7))
        # end panel that faces the room, with its number, card holder and wheel
        f = y0-.016; box(s, (m, f, 1.29), (b-a+.01, .032, 2.40), PAINT, FORE, .008); box(s, (m, f-.018, 1.29), (b-a-.09, .008, 2.28), PAINT, shade(FORE, 1.35), .003); disc(s, (m, f-.0225, 2.16), F_S, UP, .15, PAINT, TANG, 28); text(s, str(n+1), .22, (m, f-.0235, 2.16), F_S, UP, PAINT, WHT, 2)
        box(s, (m, f-.028, 1.80), (.38, .012, .20), PAINT, BRASS, .003); box(s, (m, f-.035, 1.80), (.34, .004, .16), PAINT, PAPER)
        for e in (-1, 1): box(s, (m, f-.024, .10 if e < 0 else 2.46), (b-a, .012, .05), PAINT, TANG)
        if n < 2: cyl(s, (m, f-.02, 1.12), (m, f-.05, 1.12), .10, .08, 24, PAINT, GRAPH); cyl(s, (m, f-.05, 1.12), (m, f-.075, 1.12), .025, None, 12, PAINT, STEEL); [cyl(s, (m+k*.17, f-.022, .60), (m+k*.17, f-.032, .60), .025, None, 14, (GREEN, RED)[(k+1)//2] if (k < 0) == (n == 1) else PAINT, OFF if (k < 0) == (n == 1) else GRAPH) for k in (-1, 1)]; [cyl(s, (x, y-.02, .035), (x, y+.02, .035), .035, None, 12, PAINT, STEEL) for x in (a+.10, b-.10) for y in (-.45, .95, 2.35)]
        else: text(s, 'FIXED', .060, (m, f-.0235, 1.12), F_S, UP, PAINT, WHT, 1); text(s, 'DO NOT PUSH', .046, (m, f-.0235, 1.02), F_S, UP, PAINT, WHT, 1)
    label(s, (2.315, SY[0]-.07, 1.52), F_S, .95, 'SHOUT BEFORE YOU WIND', YEL, BLK, .050)
def wheel(s):
    """three-spoked handwheel, turning about y"""
    n = 28; P = [V((.17*math.cos(2*math.pi*i/n), 0, .17*math.sin(2*math.pi*i/n))) for i in range(n+1)]; tube(s, P, .016, TANG, 7); cyl(s, (0, -.022, 0), (0, .02, 0), .038, None, 16, PAINT, STEEL)
    for i in range(3): d = V((math.cos(i*2.0944+.5), 0, math.sin(i*2.0944+.5))); cyl(s, d*.03, d*.165, .012, .010, 8, PAINT, STEEL)
    d = V((math.cos(.5), 0, math.sin(.5)))*.17; cyl(s, d, d-NORTH*.085, .016, .020, 10, PAINT, WALNUT)

# ---- by the door
def counter(s, col):
    a, b, f, T = -3.18, -1.12, WALL_Y+.62, .96; m = (a+b)/2; solid(s, col, (a, WALL_Y, .08), (b, f, T-.04), PAINT, WALNUT); box(s, (m, WALL_Y+.30, .04), (b-a-.06, .52, .08), PAINT, GRAPH); box(s, (m, WALL_Y+.325, T-.02), (b-a+.06, .67, .04), PAINT, FORE, .008); box(s, (m, f+.03, T-.02), (b-a+.06, .014, .044), PAINT, BRASS)
    for i in range(4):
        x = a+(i+.5)*(b-a)/4
        for j in range(3): z = .23+j*.27; box(s, (x, f+.008, z), ((b-a)/4-.03, .016, .25), PAINT, shade(WALNUT, 1.5+.14*((i+j) % 3)), .004); box(s, (x, f+.022, z-.03), (.13, .020, .022), PAINT, BRASS); box(s, (x, f+.018, z+.055), (.15, .004, .05), PAINT, PAPER); text(s, (('FORMS', 'MORE', 'STAMPS', 'INK'), ('KEYS', 'NOT KEYS', 'STRING', 'KNOTS'), ('SMALL', 'SMALLER', 'LOST', 'TEA'))[2-j][i], .034, (x, f+.0205, z+.055), F_N, UP, PAINT, BLK, 1)
    s.mat(M.Translation((-2.62, WALL_Y+.36, 0)) @ M.Rotation(math.pi, 4, 'Z')); terminal(s, 0, 0, T, 'order', CREAM_); s.mat(M())
    # ledger, stamp and pad, bell, paper spike
    book(s, -1.98, WALL_Y+.38, T, math.pi, BRICK); cyl(s, (-1.74, WALL_Y+.50, T), (-1.74, WALL_Y+.50, T+.012), .055, None, 18, PAINT, WALNUT); blob(s, (-1.74, WALL_Y+.50, T+.012), (.045, .045, .042), PAINT, BRASS, 1, 16); cyl(s, (-1.74, WALL_Y+.50, T+.05), (-1.74, WALL_Y+.50, T+.066), .008, None, 8, PAINT, BRASS)
    box(s, (-1.56, WALL_Y+.34, T+.012), (.13, .09, .022), PAINT, GRAPH, .004); box(s, (-1.56, WALL_Y+.34, T+.0245), (.11, .07, .003), CLOTH, PLUM); box(s, (-1.40, WALL_Y+.36, T+.014), (.09, .05, .028), PAINT, WALNUT); cyl(s, (-1.40, WALL_Y+.36, T+.028), (-1.40, WALL_Y+.36, T+.075), .010, .014, 10, PAINT, WALNUT); blob(s, (-1.40, WALL_Y+.36, T+.088), (.022, .022, .020), PAINT, BRICK, 1, 10)
    k = random.Random(8); cyl(s, (-1.28, WALL_Y+.18, T), (-1.28, WALL_Y+.18, T+.012), .05, None, 14, PAINT, GRAPH); cyl(s, (-1.28, WALL_Y+.18, T), (-1.28, WALL_Y+.18, T+.17), .003, None, 5, PAINT, STEEL); [sheet(s, -1.28+k.uniform(-.006, .006), WALL_Y+.18+k.uniform(-.006, .006), T+.02+i*.009, k.uniform(-.5, .5), k.choice((PAPER, PAPER, ROSE, MUST)), .05, .07, 3) for i in range(11)]
    office.alamp(s, -3.02, WALL_Y+.24, T, 2.3, TANG); stool(s, -2.45, -1.92, BRICK, .66)
    # stock screen and key board on the wall
    display(s, 'stock', (-2.48, WALL_Y, 1.96), F_N, UP, 1.24, .62, 12, .03); o = W(-1.42, 1.78, 0); box(s, o+NORTH*.015, (.60, .03, .78), PAINT, WALNUT, .006); box(s, o+NORTH*.032, (.54, .006, .72), CLOTH, FORE); text(s, 'KEYS', .06, o+V((0, .0365, .31)), F_N, UP, PAINT, BRASS, 1)
    for i in range(6):
        for j in range(4):
            p = o+V((.225-i*.09, .036, .20-j*.155)); cyl(s, p, p+NORTH*.022, .004, None, 5, PAINT, BRASS)
            if (i*5+j*3) % 7: q = p+NORTH*.014; c = k.choice((BRASS, BRASS, STEEL)); ring(s, q-UP*.016, EAST, UP, .014, .0025, c, 8); box(s, q-UP*.055, (.007, .003, .055), PAINT, c); box(s, q+V((-.008, 0, -.075)), (.012, .003, .010), PAINT, c); box(s, q+V((.016, -.003, -.048)), (.018, .003, .034), PAINT, k.choice((BRICK, MUST, TEAL_, WHT)))
    label(s, W(-2.10, 2.56, .001), F_N, 1.95, 'WRITE IT DOWN OR IT NEVER HAPPENED', FORE, WHT, .070)
def table(s, col):
    """packing table: paper on a roll, string, tape and a dial scale"""
    m, n = (TX0+TX1)/2, (TY0+TY1)/2; cbox(col, (TX0, TY0, 0), (TX1, TY1, TT)); box(s, (m, n, TT-.025), (TX1-TX0, TY1-TY0, .05), PAINT, PLY, .008); [box(s, (x, y, .44), (.07, .07, .87), PAINT, INKB) for x in (TX0+.06, TX1-.06) for y in (TY0+.06, TY1-.06)]; box(s, (m, n, .26), (TX1-TX0-.08, TY1-TY0-.08, .025), PAINT, PLY); [box(s, (m, y, .80), (TX1-TX0-.16, .03, .08), PAINT, INKB) for y in (TY0+.06, TY1-.06)]
    x = TX0+.16; [box(s, (x, y, TT+.10), (.10, .025, .20), PAINT, INKB) for y in (TY0+.07, TY1-.07)]; cyl(s, (x, TY0+.09, TT+.16), (x, TY1-.09, TT+.16), .085, None, 24, PAINT, shade(CARD, 1.35)); cyl(s, (x, TY0+.03, TT+.16), (x, TY1-.03, TT+.16), .016, None, 10, PAINT, STEEL)
    P = [(x+.085, TT+.16), (x+.12, TT+.05), (x+.20, TT+.004), (x+.62, TT+.003)]; [s.face([(a[0], TY0+.10, a[1]), (b[0], TY0+.10, b[1]), (b[0], TY1-.10, b[1]), (a[0], TY1-.10, a[1])], PAINT, shade(CARD, 1.35)) for a, b in zip(P, P[1:])]
    x, y = TX1-.20, TY1-.22; box(s, (x, y, TT+.05), (.24, .22, .10), PAINT, BRICK, .02); cyl(s, (x, y, TT+.10), (x, y, TT+.14), .02, None, 10, PAINT, STEEL); cyl(s, (x, y, TT+.14), (x, y, TT+.155), .15, None, 26, PAINT, STEEL)
    cyl(s, (x, y-.11, TT+.055), (x, y-.118, TT+.055), .042, None, 20, PAINT, WHT); [box(s, (x+.032*math.sin(t), y-.1185, TT+.055+.032*math.cos(t)), (.004, .002, .008), PAINT, BLK) for t in [i*math.pi/4 for i in range(8)]]; box(s, (x+.008, y-.1190, TT+.066), (.005, .002, .030), PAINT, BRICK)
    ring(s, (-1.62, TY0+.12, TT+.02), EAST, NORTH, .045, .018, MUST, 14); cyl(s, (-1.80, TY0+.13, TT), (-1.80, TY0+.13, TT+.10), .045, .030, 14, CLOTH, CREAM_); [ring(s, (-1.80, TY0+.13, TT+.015+i*.018), EAST, NORTH, .046-.003*i, .004, shade(CREAM_, .8), 12) for i in range(5)]
def sill_shelf(s, col):
    a, b, y0 = -1.50, 1.50, 2.50; cbox(col, (a, y0, 0), (b, Y1, .96)); m = (a+b)/2; box(s, (m, (y0+Y1)/2, .945), (b-a+.04, Y1-y0+.03, .035), PAINT, PLY, .006)
    for i in range(4): box(s, (a+i*1.0+(.015 if i == 0 else -.015 if i == 3 else 0), (y0+Y1)/2, .475), (.03, Y1-y0, .92), PAINT, OLIVE)
    [box(s, (m, (y0+Y1)/2, z), (b-a-.02, Y1-y0-.01, .025), PAINT, shade(OLIVE, 1.15)) for z in (.087, .507)]; box(s, (m, y0+.03, .04), (b-a-.04, .02, .07), PAINT, GRAPH)
def trolley(s, col):
    """starboard end of the corridor wall: flat trolley, sack truck, fire bottle, notices, clock"""
    x0, x1 = 1.95, 3.15; y0, y1 = WALL_Y+.06, WALL_Y+.62; m = (x0+x1)/2; n = (y0+y1)/2; cbox(col, (x0, WALL_Y, 0), (x1, y1, .9)); box(s, (m, n, .19), (x1-x0, y1-y0, .045), PAINT, PLY, .008); box(s, (m, n, .155), (x1-x0-.06, y1-y0-.06, .03), PAINT, INKB); [(cyl(s, (x-.02, y, .065), (x+.02, y, .065), .065, None, 16, PAINT, BLK), box(s, (x, y, .115), (.06, .05, .05), PAINT, STEEL)) for x in (x0+.14, x1-.14) for y in (y0+.09, y1-.09)]
    tube(s, [(x1-.03, y0+.06, .2), (x1-.03, y0+.06, .98), (x1-.03, y1-.06, .98), (x1-.03, y1-.06, .2)], .017, TANG); cyl(s, (x1-.03, y0+.06, .60), (x1-.03, y1-.06, .60), .012, None, 8, PAINT, TANG)
    x = 1.52; a, b = V((x, WALL_Y+.36, .10)), V((x, WALL_Y+.09, 1.22)); [tube(s, [a+EAST*e*.15, b+EAST*e*.15, b+EAST*e*.15+V((0, .13, .05))], .016, BRICK) for e in (-1, 1)]; [cyl(s, a.lerp(b, t)-EAST*.15, a.lerp(b, t)+EAST*.15, .011, None, 8, PAINT, BRICK) for t in (.15, .45, .75, 1)]; box(s, (x, WALL_Y+.47, .035), (.34, .24, .012), PAINT, STEEL); [cyl(s, (x+e*.20-.025, WALL_Y+.27, .11), (x+e*.20+.025, WALL_Y+.27, .11), .11, None, 20, PAINT, BLK) for e in (-1, 1)]; cyl(s, (x-.2, WALL_Y+.27, .11), (x+.2, WALL_Y+.27, .11), .012, None, 8, PAINT, STEEL); cbox(col, (x-.24, WALL_Y, 0), (x+.24, WALL_Y+.5, 1.2))
    x = 3.62; cyl(s, (x, WALL_Y+.14, .55), (x, WALL_Y+.14, .98), .075, None, 18, PAINT, BRICK); cyl(s, (x, WALL_Y+.14, .98), (x, WALL_Y+.14, 1.06), .075, .025, 18, PAINT, BRICK); box(s, (x, WALL_Y+.14, 1.09), (.05, .12, .05), PAINT, BLK); limb(s, [(x, WALL_Y+.17, 1.08), (x+.10, WALL_Y+.20, 1.0), (x+.10, WALL_Y+.20, .68)], .013, BLK, BLK); [box(s, (x, WALL_Y+.07, z), (.18, .14, .03), PAINT, STEEL) for z in (.62, .90)]; label(s, W(x, 1.36, .001), F_N, .34, 'FIRE', BRICK, WHT, .07)
    clock(s, 1.55, 2.36, 'SHIP TIME', 4, 5)
    for x, z, w, h, c, d, L in ((2.44, 1.88, .74, .98, MUST, BLK, (('TAKE ONE', .110, .32), ('WRITE IT DOWN', .070, .14), ('PUT IT BACK', .070, .01), ('YES, YOU', .130, -.22), ('Dave', .060, -.40))), (3.28, 1.92, .60, .84, FORE, WHT, (('DAYS SINCE', .062, .28), ('SOMEBODY SAID', .054, .19), ('"I SAW IT HERE', .054, .10), ('YESTERDAY"', .054, .02), ('0', .30, -.21)))):
        box(s, W(x, z, .012), (w, .024, h), PAINT, WALNUT); box(s, W(x, z, .026), (w-.05, .006, h-.05), PAINT, c); [text(s, t, q, W(x, z+e, .0305), F_N, UP, PAINT, d, 4 if q > .2 else 1) for t, q, e in L]
def tally(s, col):
    """stock robot: tracks, chest screen, arms, clipboard; the head is in SPIN"""
    x, y = TALLY; cbox(col, (x-.27, y-.24, 0), (x+.27, y+.24, 1.2))
    for k in (-1, 1):
        X = x+k*.20; P = [(y-.17, .0), (y+.17, .0), (y+.23, .07), (y+.17, .15), (y-.17, .15), (y-.23, .07)]; extrude(s, [(X-.05, a, b) for a, b in P], (.10, 0, 0), PAINT, BLK); [cyl(s, (X+k*.05, y+e, .075), (X+k*.06, y+e, .075), .045, None, 14, PAINT, STEEL) for e in (-.13, 0, .13)]
    box(s, (x, y, .19), (.34, .32, .10), PAINT, GRAPH, .01); box(s, (x, y, .50), (.42, .34, .52), PAINT, CREAM_, .05); box(s, (x, y, .30), (.43, .35, .05), PAINT, TANG); display(s, 'tally', (x, y-.17, .55), F_S, UP, .27, .27, 0, .016); text(s, 'TALLY', .050, (x, y-.1715, .735), F_S, UP, PAINT, TANG, 1); [box(s, (x-.12+i*.05, y-.172, .355), (.025, .008, .018), (GREEN, WHITE, RED)[i] if i < 3 else PAINT, GRAPH) for i in range(3)]; cyl(s, (x, y, .76), (x, y, .86), .045, None, 14, PAINT, STEEL)
    limb(s, [(x-.22, y, .68), (x-.34, y-.05, .52), (x-.22, y-.28, .56)], .032, STEEL, TANG); limb(s, [(x+.22, y, .68), (x+.34, y-.04, .50), (x+.20, y-.27, .62)], .032, STEEL, TANG); o = V((x-.20, y-.32, .62)); obox(s, o, EAST, V((0, .866, -.5)), V((0, .5, .866)), .10, .14, .010, PAINT, WALNUT, 0, True); obox(s, o+V((0, .5, .866))*.010, EAST, V((0, .866, -.5)), V((0, .5, .866)), .085, .12, .003, PAINT, PAPER); cyl(s, (x+.20, y-.27, .62), (x+.12, y-.33, .70), .006, .008, 8, PAINT, BRICK)
def tally_head(s):
    blob(s, (0, 0, .13), (.17, .14, .13), PAINT, CREAM_, .62, 20); cyl(s, (0, 0, 0), (0, 0, .03), .07, None, 16, PAINT, GRAPH); box(s, (0, -.128, .135), (.25, .03, .12), PAINT, BLK, .012)
    for k in (-1, 1): disc(s, (k*.062, -.1435, .14), EAST, UP, .036, STRIP, OFF, 20); disc(s, (k*.062+.006, -.1445, .143), EAST, UP, .014, PAINT, BLK, 12); cyl(s, (k*.165, 0, .13), (k*.19, 0, .13), .045, None, 14, PAINT, TANG)
    cyl(s, (.09, .02, .24), (.10, .02, .36), .005, None, 6, PAINT, STEEL); blob(s, (.10, .02, .37), (.016,)*3, RED, OFF, 1, 8); extrude(s, [(-.11, -.10, .236), (.11, -.10, .236), (.13, -.20, .222), (-.13, -.20, .222)], (0, 0, .010), PAINT, FORE); cyl(s, (0, 0, .222), (0, 0, .262), .135, .115, 22, PAINT, FORE)

# ================================================================== THINGS ON SHELVES. All in a cell's own space: x right, y inwards, z up
def slab(s, x0, x1, y0, y1, z0, z1, c, mat=PAINT):
    """box; in a shelf cell only the faces that can be seen: front, top and sides"""
    if s.M == M(): box(s, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), mat, c); return
    a, b, e, f, g, h, i, j = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; s.face([a, b, h, g], mat, c); s.face([g, h, i, j], mat, c); s.face([b, e, i, h], mat, shade(c, .92)); s.face([f, a, g, j], mat, shade(c, .92))
def fold(s, x0, x1, y0, y1, z0, z1, c):
    """one folded cloth, its rounded fold to the front"""
    t = z1-z0; P = [(y1, z0), (y0+t*.35, z0), (y0, z0+t*.5), (y0+t*.35, z1), (y1, z1)]
    for p, q in zip(P, P[1:]): s.face([(x0, *p), (x1, *p), (x1, *q), (x0, *q)], CLOTH, c)
    side = lambda x: [(x, y1, z0), (x, y1, z1), (x, y0+t*.35, z1), (x, y0, z0+t*.5), (x, y0+t*.35, z0)]; s.face(side(x1), CLOTH, c); s.face(side(x0)[::-1], CLOTH, c)
def lob(s, o, r, mat, c, nu=9, nv=5): o = V(o); surf(s, lambda u, v: o+V((r[0]*math.cos(2*math.pi*u)*math.sin(math.pi*v), r[1]*math.sin(2*math.pi*u)*math.sin(math.pi*v), -r[2]*math.cos(math.pi*v))), nu, nv, mat, c)
def torus(s, o, a, b, R, r, c, nu=18, nv=6):
    o, a, b = V(o), V(a), V(b); n = a.cross(b); surf(s, lambda u, v: o+(a*math.cos(2*math.pi*u)+b*math.sin(2*math.pi*u))*(R+r*math.cos(2*math.pi*v))+n*r*math.sin(2*math.pi*v), nu, nv, PAINT, c)
def can(s, x, y, z0, z1, r, c, n=9, top=False, mat=PAINT):
    """upright round thing, open underneath"""
    cyl(s, (x, y, z0), (x, y, z1), r, None, n, mat, c, False); top and disc(s, (x, y, z1), EAST, NORTH, r, mat, c, n)
def bins(s, w, d, h, k, cols):
    """rows of open-fronted parts bins with a few parts showing"""
    n = round(w/.20); q = w/n; rows = 2 if h > .36 else 1; H = (h-.04)/rows
    for r in range(rows):
        for i in range(n):
            x0, z = i*q+.006, r*H+.002; x1 = x0+q-.012; c = cols[(i+r*2+(i//3)) % len(cols)]; D = min(d, .34); s.face([(x0, .01, z+.012), (x1, .01, z+.012), (x1, D, z+.012), (x0, D, z+.012)], PAINT, c); r and s.face([(x0, D, z), (x1, D, z), (x1, 0, z), (x0, 0, z)], PAINT, shade(c, .7)); s.face([(x0, D, z), (x1, D, z), (x1, D, z+H-.03), (x0, D, z+H-.03)], PAINT, c); s.face([(x1, .01, z+.012), (x0, .01, z+.012), (x0, .01, z+H*.42), (x1, .01, z+H*.42)], PAINT, shade(c, .8)); slab(s, x0, x1, 0, .010, z, z+H*.42, c); [extrude(s, [(e, .01, z), (e, D, z), (e, D, z+H-.03), (e, .10, z+H-.03), (e, .01, z+H*.42)], (.008, 0, 0), PAINT, shade(c, .85)) for e in (x0, x1-.008)]
            s.face([(x0+.04, -.002, z+H*.12), (x1-.04, -.002, z+H*.12), (x1-.04, -.002, z+H*.30), (x0+.04, -.002, z+H*.30)], PAINT, PAPER); m = k.choice((STEEL, STEEL, GUN, BRASS, OCH, GRAPH)); kind = k.randrange(3)
            for _ in range(4): p = V((k.uniform(x0+.04, x1-.04), k.uniform(.035, .12), z+H*.38+k.uniform(-.01, .02))); cyl(s, p, p+(V((k.uniform(-.03, .03), .02, .02)) if kind == 0 else V((0, .012, .014)) if kind == 1 else V((.025, 0, .006))), .010 if kind == 0 else .017, None, 5, PAINT, m)
def cartons(s, w, d, h, k, words, c=CARD):
    x = 0.
    while x < w-.17:
        q = min(k.uniform(.20, .42), w-x); z = 0.; D = d*k.uniform(.75, 1)
        while z < h-.13:
            t = min(k.uniform(.13, .27), h-z-.02); e = k.uniform(0, .03); cc = shade(c, k.uniform(.85, 1.2)); slab(s, x+.004+e*.3, x+q-.006, e, D, z, z+t-.003, cc); m = x+q/2; slab(s, m-.022, m+.022, e-.0015, D, z+t-.004, z+t-.001, shade(cc, 1.4)); slab(s, m-.022, m+.022, e-.0015, e, z+t*.62, z+t-.002, shade(cc, 1.4))
            if t > .12: wd = k.choice(words); text(s, wd, min(.055, q*1.25/max(3, len(wd))), (m, e-.0025, z+t*.34), F_S, UP, PAINT, BLK, 1)
            z += t
            if k.random() < .25: break
        x += q
def crates(s, w, d, h, k, cols, n=2, fill=None):
    q = w/n; H = min(h-.06, .30)
    for i in range(n):
        x0, x1 = i*q+.02, (i+1)*q-.02; c = cols[i % len(cols)] if not isinstance(cols[0], float) else cols; D = d-.02; slab(s, x0, x1, 0, D, 0, .02, c)
        for y0, y1 in ((0, .016), (D-.016, D)): slab(s, x0, x1, y0, y1, 0, H, c); slab(s, x0-.006, x1+.006, y0-.006, y1+.006, H-.03, H, shade(c, 1.2))
        for e in (x0, x1-.016): slab(s, e, e+.016, .016, D-.016, 0, H, c)
        [slab(s, x0+(j+.5)*(x1-x0)/5-.008, x0+(j+.5)*(x1-x0)/5+.008, -.008, 0, .02, H-.03, shade(c, .8)) for j in range(5)]; slab(s, (x0+x1)/2-.06, (x0+x1)/2+.06, -.010, -.006, H*.62, H*.80, BLK); fill and fill(s, x0+.03, x1-.03, .03, D-.03, H-.05, k)
def tins(s, w, d, h, k, cols):
    r = .047; n = int(w/(2*r+.006)); t = .115; L = max(1, int((h-.03)/t)); c = None
    for i in range(n):
        if i % 4 == 0: c = k.choice(cols); H = L-k.randrange(2) if L > 1 else 1
        x = (i+.5)*w/n; can(s, x, 3*r+.03, 0, H*t, r, STEEL, 8, True); can(s, x, r+.01, 0, H*t, r, STEEL, 9, True)
        for j in range(H): z = j*t; cyl(s, (x, r+.01, z+.012), (x, r+.01, z+t-.012), r+.0012, None, 9, PAINT, c, False); cyl(s, (x, r+.01, z+.045), (x, r+.01, z+.072), r+.0026, None, 9, PAINT, CREAM_, False)
def jars(s, w, d, h, k, cols):
    n = int(w/.135)
    for i in range(n):
        x = (i+.5)*w/n; c = cols[i % len(cols)]; H = k.uniform(.20, .27)
        for y in (.07, .21): can(s, x, y, .004, H*k.uniform(.55, .86), .050, c, 10, True); y < .1 and cyl(s, (x, y, 0), (x, y, H), .056, None, 10, GLASS, OFF, False); can(s, x, y, H, H+.025, .050, BRASS if i % 3 else BRICK, 10, True)
        slab(s, x-.03, x+.03, .010, .0135, H*.25, H*.50, PAPER)
def bottles(s, w, d, h, k, cols):
    n = int(w/.095)
    for i in range(n):
        if i % 4 == 0: c = k.choice(cols); H = k.uniform(.24, .33)
        x = (i+.5)*w/n; [(can(s, x, y, 0, H*.62, .036, c), cyl(s, (x, y, H*.62), (x, y, H*.78), .036, .014, 9, PAINT, c, False), can(s, x, y, H*.78, H, .015, BRASS if y < .1 else c, 7, True)) for y in (.05, .15)]; cyl(s, (x, .05, H*.15), (x, .05, H*.48), .0372, None, 9, PAINT, PAPER, False)
def packets(s, w, d, h, k, cols, names=()):
    x = 0
    while x < w-.09:
        q = min(k.uniform(.13, .22), w-x); H = k.uniform(.24, min(.36, h-.03)); c = k.choice(cols); slab(s, x+.002, x+q-.004, .01, .24, 0, H, c); m = x+q/2; disc(s, (m, .0085, H*.42), EAST, UP, q*.28, PAINT, k.choice((MUST, WHT, ROSE, SKY_)), 14); names and (lambda t: text(s, t, q*1.25/max(4, len(t)), (m, .008, H*.80), F_S, UP, PAINT, WHT, 1))(k.choice(names)); x += q
def sacks(s, w, d, h, k, words=('FLOUR',), c=(.56, .45, .29)):
    n = max(1, round(w/.62)); q = w/n
    for i in range(n):
        for j in range(2 if h > .5 else 1): m = (i+.5)*q; z = .11+j*.19; blob(s, (m+k.uniform(-.02, .02), d*.46, z), (q*.49, d*.46, .115), CLOTH, shade(c, k.uniform(.85, 1.15)), .55, 16); text(s, k.choice(words), .07, (m, d*.46-d*.46-.004, z), F_S, UP, PAINT, FORE, 1)
def folded(s, w, d, h, k, cols, q=.36):
    """neat stacks of folded cloth, rounded edge to the front"""
    n = max(1, int(w/q)); q = w/n
    for i in range(n):
        z = 0.; c = k.choice(cols); T = h-.05-k.uniform(0, .14)
        while z < T: t = k.uniform(.030, .050); cc = c if k.random() < .7 else k.choice(cols); e = k.uniform(-.008, .008); fold(s, i*q+.02+e, (i+1)*q-.02+e, .015, min(d, .40), z, z+t-.002, cc); z += t
def loo_rolls(s, w, d, h, k):
    r = .056; n = int(w/(2*r))
    for j in range(int((h-.03)/(2*r))):
        for i in range(n):
            if j == 2 and k.random() < .4: continue
            x, z = (i+.5)*w/n, r+j*2*r; cyl(s, (x, .02, z), (x, .13, z), r-.001, None, 11, CLOTH, WHT, False); disc(s, (x, .02, z), EAST, UP, r-.001, CLOTH, WHT, 11); disc(s, (x, .0185, z), EAST, UP, .021, PAINT, CARD, 8); disc(s, (x, .0170, z), EAST, UP, .016, PAINT, GRAPH, 8)
def boots_(s, w, d, h, k, cols):
    n = int(w/.27)
    for i in range(n):
        c = cols[i % len(cols)]; X = (i+.5)*w/n
        for e in (-1, 1): x = X+e*.056; slab(s, x-.045, x+.045, .02, .30, 0, .022, BLK); lob(s, (x, .10, .055), (.048, .088, .052), CLOTH, c, 9, 5); lob(s, (x, .22, .06), (.046, .085, .055), CLOTH, c, 8, 4); cyl(s, (x, .245, .06), (x, .25, .27), .044, .050, 9, CLOTH, c, False); can(s, x, .25, .255, .275, .053, shade(c, .6), 9, True, CLOTH); [slab(s, x-.02, x+.02, .195-.004*q, .20, .10+q*.035, .108+q*.035, CREAM_) for q in range(3)]
def coils(s, w, d, h, k, cols):
    """hose and cable, coiled and stood on edge"""
    r = min(.19, h/2-.03); n = int(w/(2*r+.03))
    for i in range(n): x = (i+.5)*w/n; c = cols[i % len(cols)]; [torus(s, (x, .06+q*.040, r+.006), EAST, UP, r-.022-.004*(q % 2), .021, shade(c, (1, .85)[q % 2])) for q in range(4)]; slab(s, x-.02, x+.02, .03, .21, 2*r-.06, 2*r+.012, BLK)
def pipes_(s, w, d, h, k, cols):
    """pipes and rods lying front to back: ends showing"""
    for r_, z0 in ((.045, 0), (.030, .09), (.045, .15), (.022, .24)):
        n = int(w/(2*r_+.004))
        for i in range(n):
            if k.random() < .12: continue
            x, z = (i+.5)*w/n, z0+r_; e = k.uniform(0, .05); c = cols[(i//6) % len(cols)]; cyl(s, (x, e, z), (x, d, z), r_, None, 9, PAINT, c, False); disc(s, (x, e, z), EAST, UP, r_, PAINT, c, 9); disc(s, (x, e-.0015, z), EAST, UP, r_*.76, PAINT, BLK, 9)
def bulbs(s, w, d, h, k):
    n = int(w/.14)
    for i in range(n): x = (i+.5)*w/n; slab(s, x-.055, x+.055, .02, .13, 0, .10, (MUST, SKY_, WHT)[i % 3]); cyl(s, (x, .075, .10), (x, .075, .135), .020, None, 10, PAINT, STEEL); blob(s, (x, .075, .175), (.038, .038, .046), BAY if i in (2, 6) else PAINT, WHT, 1, 12)
def cans(s, w, d, h, k, cols):
    n = int(w/.24)
    for i in range(n): x = (i+.5)*w/n; c = cols[i % len(cols)]; slab(s, x-.085, x+.085, .02, .36, 0, .30, c); slab(s, x-.05, x+.05, .016, .02, .06, .22, shade(c, .75)); tube(s, [(x, .08, .30), (x, .08, .345), (x, .24, .345), (x, .24, .30)], .011, shade(c, .8), 6); cyl(s, (x, .31, .30), (x, .31, .335), .026, None, 10, PAINT, BLK)
def drums(s, w, d, h, k, cols):
    n = int(w/.42)
    for i in range(n): x = (i+.5)*w/n; c = cols[i % len(cols)]; y = .24; cyl(s, (x, y, 0), (x, y, .50), .19, None, 22, PAINT, c); [cyl(s, (x, y, z), (x, y, z+.018), .196, None, 22, PAINT, shade(c, .8)) for z in (.0, .16, .32, .485)]; cyl(s, (x+.08, y-.06, .50), (x+.08, y-.06, .515), .03, None, 10, PAINT, STEEL); extrude(s, [(x, .042, .33), (x-.06, .046, .24), (x, .042, .15), (x+.06, .046, .24)], (0, -.004, 0), PAINT, YEL); text(s, '!', .10, (x, .036, .24), F_S, UP, PAINT, BLK, 1)
def veg(kind):
    def f(s, x0, x1, y0, y1, z, k):
        c, r = {'apple': ((.60, .08, .05), .036), 'orange': ((.85, .36, .03), .038), 'spud': ((.50, .34, .16), .040), 'cabbage': ((.30, .46, .16), .075), 'onion': ((.62, .32, .10), .034), 'lemon': ((.86, .68, .06), .032)}[kind]; nx, ny = max(1, int((x1-x0)/(2*r))), min(4, max(1, int((y1-y0)/(2*r))))
        [lob(s, (x0+(i+.5)*(x1-x0)/nx+k.uniform(-.006, .006), y0+(j+.5)*(y1-y0)/ny*.9, z+k.uniform(-.012, .02)), (r, r, r*.92), PAINT, shade(c, k.uniform(.8, 1.25)), 7, 4) for i in range(nx) for j in range(ny)]; slab(s, x0-.01, x1+.01, y0-.01, y1+.01, .03, z-.01, shade(c, .5))
    return f
def cheeses(s, w, d, h, k):
    n = int(w/.33)
    for i in range(n):
        x = (i+.5)*w/n; c = ((.80, .52, .12), BRICK, (.82, .74, .48), (.62, .40, .12))[i % 4]
        for j in range(2 if i % 2 else 3): cyl(s, (x, .20, j*.115), (x, .20, j*.115+.108), .150, None, 24, PAINT, shade(c, 1-.08*j))
def barrels(s, w, d, h, k):
    n = int(w/.44)
    for i in range(n):
        x = (i+.5)*w/n; y, z = .02, .215; R_ = ((0, .165), (.10, .195), (.27, .208), (.44, .195), (.54, .165)); [cyl(s, (x, y+a, z), (x, y+b, z), p, q, 20, PAINT, (.42, .24, .10), False) for (a, p), (b, q) in zip(R_, R_[1:])]; [cyl(s, (x, y+a, z), (x, y+a+.03, z), r+.004, None, 20, PAINT, GUN) for a, r in ((.05, .182), (.40, .200))]; disc(s, (x, y+.012, z), EAST, UP, .162, PAINT, (.50, .30, .13), 20); [box(s, (x+q*.055, y+.009, z), (.004, .004, .28*math.sqrt(max(.05, 1-(q*.055/.16)**2))), PAINT, (.22, .12, .05)) for q in (-2, -1, 0, 1, 2)]; cyl(s, (x, y+.01, z-.09), (x, y-.07, z-.09), .012, None, 8, PAINT, BRASS); [slab(s, x+e*.12-.03, x+e*.12+.03, .06, .52, 0, .06, WALNUT) for e in (-1, 1)]
def helmets(s, w, d, h, k, cols):
    old = s.M; n = int(w/.32); [local(s, old, lambda s, x, y, z, a, c: helmet(s, x, y, z, c, a), (i+.5)*w/n, .20, 0, k.uniform(-.2, .2), cols[i % len(cols)]) for i in range(n)]
def pillows(s, w, d, h, k):
    n = int(w/.44)
    for i in range(n): [blob(s, ((i+.5)*w/n+k.uniform(-.02, .02), .25, .055+j*.092), (.21, .23, .055), CLOTH, shade((WHT, CREAM_, SKY_)[(i+j) % 3], .95), .6, 14) for j in range(int((h-.06)/.092))]
def rolls(s, w, d, h, k, cols):
    """bolts of cloth and bedrolls on their sides, ends to the front"""
    r = .085; n = int(w/(2*r+.01))
    for j in range(int((h-.02)/(2*r))):
        for i in range(n-(j % 2)): x, z = (i+.5+.5*(j % 2))*w/n, r+j*r*1.80; c = k.choice(cols); cyl(s, (x, .02, z), (x, d-.02, z), r, None, 16, CLOTH, c); [disc(s, (x, .019-.0006*q, z), EAST, UP, r*(.78-.25*q), CLOTH, shade(c, (.6, 1.1, .6)[q]), 14) for q in range(3)]

# ---- things people lose
def bear(s, x, y, z, a, c=(.42, .24, .10), r=1.):
    turned(s, x, y, a, z); q = lambda o, e, cc=c: lob(s, tuple(v*r for v in o), tuple(v*r for v in e), CLOTH, cc, 9 if max(e) > .06 else 7, 6 if max(e) > .06 else 4); q((0, 0, .10), (.085, .075, .10)); q((0, -.01, .24), (.070, .065, .065)); q((0, -.065, .225), (.032, .028, .026), shade(c, 1.5)); q((0, -.05, .10), (.052, .035, .066), shade(c, 1.4)); [q((e*.058, .005, .295), (.026, .016, .026)) for e in (-1, 1)]; [q((e*.095, -.035, .145), (.030, .055, .030)) for e in (-1, 1)]; [q((e*.055, -.105, .035), (.034, .070, .034)) for e in (-1, 1)]; [blob(s, (e*.026*r, -.066*r, .256*r), (.009*r,)*3, PAINT, BLK, 1, 6) for e in (-1, 1)]; blob(s, (0, -.092*r, .232*r), (.011*r, .008*r, .008*r), PAINT, BLK, 1, 6); s.mat(M())
def gnome(s, x, y, z, a):
    turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .03), .085, None, 14, PAINT, FORE); cyl(s, (0, 0, .03), (0, 0, .17), .080, .055, 14, PAINT, SKY_); lob(s, (0, 0, .20), (.052, .050, .050), PAINT, (.80, .54, .40), 9, 5); lob(s, (0, -.030, .165), (.050, .034, .065), CLOTH, WHT, 9, 5); lob(s, (0, -.052, .205), (.014, .014, .012), PAINT, ROSE, 7, 4); cyl(s, (0, 0, .225), (.01, .02, .385), .060, .004, 14, PAINT, BRICK); [lob(s, (e*.035, -.055, .035), (.030, .045, .022), PAINT, BLK, 8, 4) for e in (-1, 1)]; [lob(s, (e*.020, -.046, .222), (.006,)*3, PAINT, BLK, 5, 4) for e in (-1, 1)]; s.mat(M())
def suitcase(s, x, y, z, a, c, w=.52, h=.34, t=.17):
    turned(s, x, y, a, z); box(s, (0, 0, h/2), (w, t, h), PAINT, c, .03); [box(s, (e*w*.30, 0, h/2), (.035, t+.008, h+.006), PAINT, shade(c, .55)) for e in (-1, 1)]; tube(s, [(-.06, 0, h), (-.05, 0, h+.04), (.05, 0, h+.04), (.06, 0, h)], .010, WALNUT, 6); k = random.Random(f'{x:.2f}{w}'); [disc(s, (k.uniform(-.1, .1), -t/2-.001-.0005*i, h*k.uniform(.3, .75)), EAST, UP, k.uniform(.030, .045), PAINT, (MUST, WHT, TEAL_)[i], 12) for i in range(3)]; s.mat(M())
def guitar(s, x, y, z, a, tilt=.10):
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(-tilt, 4, 'X')); wood = (.60, .32, .09)
    for zz, r in ((.15, .15), (.33, .115)): cyl(s, (0, -.045, zz), (0, .045, zz), r, None, 28, PAINT, wood)
    box(s, (0, 0, .25), (.17, .088, .12), PAINT, wood); disc(s, (0, -.0465, .27), F_S, UP, .042, PAINT, BLK, 20); box(s, (0, -.050, .11), (.10, .010, .018), PAINT, WALNUT); box(s, (0, -.048, .60), (.044, .022, .46), PAINT, WALNUT); box(s, (0, -.040, .87), (.066, .018, .11), PAINT, WALNUT); [cyl(s, (-.015+i*.006, -.0615, .11), (-.015+i*.006, -.0615, .84), .0010, None, 3, PAINT, STEEL) for i in range(6)]; [cyl(s, (e*.033, -.04, .84+j*.03), (e*.052, -.04, .84+j*.03), .006, None, 6, PAINT, BRASS) for e in (-1, 1) for j in range(3)]; s.mat(M())
def duck(s, x, y, z, a, r=1.): turned(s, x, y, a, z); Y_ = (.88, .66, .04); lob(s, (0, .01*r, .05*r), (.055*r, .075*r, .05*r), PAINT, Y_, 9, 5); lob(s, (0, -.035*r, .115*r), (.040*r,)*3, PAINT, Y_, 9, 5); lob(s, (0, -.078*r, .108*r), (.022*r, .020*r, .009*r), PAINT, TANG, 8, 4); lob(s, (0, .085*r, .075*r), (.020*r, .025*r, .022*r), PAINT, Y_, 8, 4); [lob(s, (e*.017*r, -.069*r, .127*r), (.006*r,)*3, PAINT, BLK, 6, 4) for e in (-1, 1)]; s.mat(M())
def cactus(s, x, y, z, a, c=(.14, .36, .12)): turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .09), .055, .070, 14, PAINT, BRICK); blob(s, (0, 0, .19), (.045, .045, .13), CLOTH, c, .9, 12); tube(s, [(0, 0, .17), (.075, 0, .18), (.08, 0, .25)], .022, c, 8, CLOTH); tube(s, [(0, 0, .20), (-.065, 0, .21), (-.07, 0, .26)], .019, c, 8, CLOTH); blob(s, (0, 0, .32), (.022, .022, .014), CLOTH, ROSE, 1, 8); s.mat(M())
def cup(s, x, y, z, a, h=.24): turned(s, x, y, a, z); box(s, (0, 0, .02), (.10, .10, .04), PAINT, WALNUT); cyl(s, (0, 0, .04), (0, 0, .10), .012, .010, 10, PAINT, BRASS); bell(s, (0, 0, .10), (0, 0, h), .020, .062, 18, PAINT, BRASS, shade(BRASS, .5)); [tube(s, [(e*.055, 0, h-.02), (e*.10, 0, h-.03), (e*.085, 0, h-.09), (e*.035, 0, h-.10)], .006, BRASS, 6) for e in (-1, 1)]; s.mat(M())
def hat(s, x, y, z, a, c, tall=.10): turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .010), .155, .150, 24, CLOTH, c); cyl(s, (0, 0, .01), (0, 0, tall), .090, .082, 20, CLOTH, c); cyl(s, (0, 0, .014), (0, 0, .038), .0925, None, 20, CLOTH, shade(c, .4)); s.mat(M())
def cage(s, x, y, z, a):
    turned(s, x, y, a, z); r = .13; cyl(s, (0, 0, 0), (0, 0, .025), r+.01, None, 24, PAINT, BRASS)
    for i in range(14): d = D2(i*math.pi/7)*r; tube(s, [d+UP*.02, d+UP*.24, d*.7+UP*.32, UP*.36], .003, BRASS, 4)
    ring(s, (0, 0, .24), EAST, NORTH, r, .004, BRASS, 20); ring(s, (0, 0, .385), EAST, UP, .022, .004, BRASS, 10); cyl(s, (-.09, 0, .13), (.09, 0, .13), .005, None, 6, PAINT, WALNUT); blob(s, (.02, 0, .165), (.022, .040, .028), CLOTH, SKY_, 1, 8); blob(s, (.02, -.035, .195), (.018,)*3, CLOTH, MUST, 1, 8); s.mat(M())
def egg(s, x, y, z, a, r=.13):
    """nobody has asked for it back"""
    turned(s, x, y, a, z); [blob(s, (.10*math.cos(t), .10*math.sin(t), .03), (.075, .045, .03), CLOTH, (.50, .38, .20), 1, 8, t+1.57) for t in [i*.785 for i in range(8)]]; blob(s, (0, 0, r*1.35), (r, r, r*1.32), PAINT, (.20, .42, .34), 1, 22); k = random.Random(4); [blob(s, (r*.95*math.cos(t)*math.cos(e), r*.95*math.sin(t)*math.cos(e), r*1.35+r*1.26*math.sin(e)), (.020, .020, .020), GREEN if i % 4 == 0 else PAINT, (.52, .70, .42), 1, 7) for i, (t, e) in enumerate([(k.uniform(3.4, 6.0), k.uniform(-.6, 1.1)) for _ in range(16)])]; s.mat(M())
def globe_(s, x, y, z, a): turned(s, x, y, a, z); cyl(s, (0, 0, 0), (0, 0, .035), .075, .055, 16, PAINT, WALNUT); blob(s, (0, 0, .11), (.072,)*3, GLASS, OFF, 1, 16); cyl(s, (0, 0, .040), (0, 0, .050), .058, None, 14, PAINT, WHT); cyl(s, (0, 0, .05), (0, 0, .13), .028, .002, 8, PAINT, FORE); s.mat(M())
def brolly(s, x, y, z, a, c, lean=.13): s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(-lean, 4, 'X')); cyl(s, (0, 0, 0), (0, 0, .08), .004, .008, 6, PAINT, STEEL); cyl(s, (0, 0, .08), (0, 0, .58), .012, .034, 10, CLOTH, c); cyl(s, (0, 0, .58), (0, 0, .72), .008, None, 6, PAINT, WALNUT); tube(s, [(0, 0, .72), (0, -.02, .76), (0, -.055, .76), (0, -.07, .72)], .010, WALNUT, 6); s.mat(M())
def skate(s, x, y, z, a, c): turned(s, x, y, a, z); box(s, (0, 0, .085), (.62, .18, .016), PAINT, c, .005); [cyl(s, (e*.20, f*.075-.014, .032), (e*.20, f*.075+.014, .032), .030, None, 12, PAINT, CREAM_) or box(s, (e*.20, 0, .055), (.05, .10, .04), PAINT, STEEL) for e in (-1, 1) for f in (-1, 1)]; s.mat(M())
def penguin(s, no):
    """robot penguin of the cold store, 1.6 m tall, facing -y"""
    blob(s, (0, 0, .62), (.30, .27, .50), PAINT, BLK, 1., 16); blob(s, (0, -.07, .56), (.24, .235, .42), PAINT, WHT, 1., 14); blob(s, (0, 0, 1.14), (.20, .20, .20), PAINT, BLK, 1., 14); cyl(s, (0, -.17, 1.12), (0, -.38, 1.08), .06, .01, 8, PAINT, (.82, .30, .05)); [cyl(s, (k*.09, -.165, 1.2), (k*.09, -.195, 1.2), .035, None, 10, GREEN, OFF) for k in (-1, 1)]; [cyl(s, (k*.16-.04, 0, .12), (k*.16+.04, 0, .12), .12, None, 14, PAINT, (.82, .30, .05)) for k in (-1, 1)]; cyl(s, (0, 0, 1.32), (0, 0, 1.55), .01, None, 5, PAINT, STEEL); blob(s, (0, 0, 1.57), (.04, .04, .04), PAINT, (.6, .05, .03), 1., 8)
    for k in (-1, 1): obox(s, V((k*.31, 0, .72)), V((0, 1, 0)), V((k*.35, 0, -1)).normalized(), V((k, 0, .35)).normalized(), .11, .28, .04, PAINT, BLK, 0, True)
    text(s, str(no), .2, (0, -.315, .60), (1, 0, 0), UP, PAINT, (.05, .09, .16), 2)
def tag(s, o, t, right=EAST, c=PAPER):
    """luggage label"""
    o = V(o); n = V(right).cross(UP); obox(s, o, V(right), UP, n, .055, .028, .003, PAINT, c); text(s, t, .024, o+n*.0036, right, UP, PAINT, BLK, 1)
def odds(s, m, w, d, h, k, things):
    """spreads things across a cell and ties a label under each"""
    n = len(things)
    for i, (f, r) in enumerate(things): x = (i+.5)*w/n; local(s, m, f, x, min(.24, d*.5), 0, k.uniform(-.25, .25), *r); s.mat(m); tag(s, (x+.06, -.024, -.012), k.choice(('DAY 12', 'DAY 88', 'WHOSE?', 'DECK 9', 'DAVE?', 'WHY', 'ASK IRIS', 'DAY 401', 'NOT MINE', 'YUN?')))

# ================================================================== PARTS THAT MOVE
def fan(s):
    """slow ceiling fan"""
    cyl(s, (0, 0, -.06), (0, 0, .08), .085, .06, 20, PAINT, GRAPH); blob(s, (0, 0, -.06), (.05, .05, .03), PAINT, BRASS, 1, 12)
    for i in range(4): s.mat(M.Rotation(i*math.pi/2, 4, 'Z') @ M.Rotation(.20, 4, 'X')); box(s, (.42, 0, 0), (.62, .15, .012), PAINT, WALNUT, .005); box(s, (.12, 0, 0), (.12, .05, .016), PAINT, BRASS)
    s.mat(M())
def hand(s): box(s, (0, 0, .045), (.005, .002, .150), PAINT, BRICK); cyl(s, (0, -.002, 0), (0, .004, 0), .008, None, 8, PAINT, BRICK)
WY = SY[0]-.03-.032-.055
SPIN = [('Spin_Y_14_Fan', fan, (0, -.55, 3.04)), ('Swing_Y_7_70_TallyHead', tally_head, (*TALLY, .86)), ('Swing_Z_5_30_Wheel1', wheel, ((STACK[0][0]+STACK[0][1])/2, WY, 1.12)), ('Swing_Z_4_55_Wheel2', wheel, ((STACK[1][0]+STACK[1][1])/2, WY, 1.12)), ('Spin_Z_1_SecondHand', hand, (1.55, WALL_Y+.056, 2.36))]

# ================================================================== SETTINGS
def pallet(s, x, y, w=1.1, d=.76):
    [box(s, (x, y+e*(d/2-.05), .045), (w, .08, .09), PAINT, shade(PLY, .8)) for e in (-1, 0, 1)]; [box(s, (x-w/2+(i+.5)*w/7, y, .10), (w/7-.03, d, .02), PAINT, shade(PLY, .9+.05*(i % 3))) for i in range(7)]
def cards(s, names):
    for (a, b), t in zip(STACK, names): [text(s, u, .050, ((a+b)/2, SY[0]-.0835, 1.835-.065*i), F_S, UP, PAINT, BLK, 1) for i, u in enumerate(t)]
def fill(s, k, plan):
    """plan: {(kind, level): [function for bay 0, 1, ...]}; each gets the cell's width, depth, height"""
    for (kind, j), fs in plan.items():
        for i, f in enumerate(fs):
            if f: m, w, d, h = frame_at(kind, i, j); s.mat(m); f(s, w, d, h, k) if not isinstance(f, list) else odds(s, m, w, d, h, k, f); s.mat(M())
def on(f, *a, **q): return lambda s, w, d, h, k: f(s, w, d, h, k, *a, **q)
def setting(s, kind):
    k = random.Random('stores'+kind); T = TT; TR = .2135; cx, cy = -2.41, 2.50
    if kind == 'A':
        P = (TANG, INKB, MUST, BRICK, TEAL_); w1 = ('PUMPS', 'BOLTS', 'LAMPS', 'THIS WAY UP', 'FRAGILE', 'WASHERS', 'FILTERS', 'MISC', 'MORE MISC', 'SPARES'); B = on(bins, P); C = on(cartons, w1); cb = on(coils, (TANG, GRAPH, BRICK, SKY_)); pp = on(pipes_, (STEEL, BRASS, GUN, (.60, .28, .13)))
        fill(s, k, {('P', 0): [on(drums, (INKB, BRICK, INKB)), on(cans, (BRICK, OLIVE, INKB)), on(crates, (TEAL_, TANG)), on(drums, (OLIVE, OLIVE, MUST))], ('P', 1): [C, cb, C, on(crates, (INKB, BRICK))], ('P', 2): [cb, C, on(cans, (OLIVE, TANG)), C], ('P', 3): [C, on(crates, (MUST, INKB)), C, C],
            **{('W', j): [B]*3 for j in (0, 1, 2)}, ('W', 3): [C, B, on(bulbs)], ('W', 4): [cb, C, C], ('E', 0): [pp, pp, C], ('E', 1): [B, C, B], ('E', 2): [on(bulbs), B, C], ('E', 3): [C, C, B], ('E', 4): [C, cb, C], ('S', 0): [C, pp, pp], ('S', 1): [B, B, C], ('S', 2): [B, on(bulbs), B], ('S', 3): [C, B, C], ('S', 4): [C, C, cb], ('L', 0): [C, cb, C], ('L', 1): [B, B, B]})
        cards(s, (('BOLTS', 'NOT NUTS'), ('NUTS', 'AND BULBS'), ('PIPES', 'AND SO ON')))
        # a pump fresh off the hangar lift, straw everywhere
        pallet(s, cx, cy); x, y = cx+.02, cy; [box(s, (x, y+e*.33, .13+q*.115), (1.0, .02, .095), PAINT, shade(PLY, 1.05-.1*(q % 2))) for e in (-1, 1) for q in range(3)]; [box(s, (x+e*.50, y, .13+q*.115), (.02, .66, .095), PAINT, shade(PLY, 1.0-.1*(q % 2))) for e in (-1, 1) for q in range(3)]; [cyl(s, p, p+V((k.uniform(-.09, .09), k.uniform(-.07, .07), k.uniform(-.02, .03))), .004, None, 3, PAINT, (.78, .62, .28)) for p in [V((x+k.uniform(-.44, .44), y+k.uniform(-.28, .28), .37+k.uniform(-.02, .03))) for _ in range(90)]]; slab(s, x-.48, x+.48, y-.31, y+.31, .11, .35, (.60, .46, .20))
        cyl(s, (x-.28, y, .52), (x+.05, y, .52), .17, None, 26, PAINT, SKY_); [cyl(s, (q, y, .52), (q+.03, y, .52), .19, None, 26, PAINT, GUN) for q in (x-.29, x-.12, x+.04)]; cyl(s, (x+.05, y, .52), (x+.28, y, .52), .11, .09, 22, PAINT, BRICK); cyl(s, (x+.28, y, .52), (x+.34, y, .52), .13, None, 22, PAINT, GUN); cyl(s, (x-.12, y, .68), (x-.12, y, .82), .06, None, 16, PAINT, SKY_); cyl(s, (x-.12, y, .82), (x-.12, y, .845), .10, None, 18, PAINT, GUN); tag(s, (x-.05, y-.175, .55), 'PUMP 4')
        carton(s, -1.55, .92, T, .12, .34, .26, .22, 'WASHERS'); carton(s, -1.94, .74, T+.004, -.25, .26, .22, .16, '', True); [spanner(s, -1.42+.06*i, .62, T, 1.5+.1*i, .16+.03*i) for i in range(3)]
        carton(s, 2.24, WALL_Y+.34, TR, math.pi+.05, .46, .40, .34, 'LAMPS'); carton(s, 2.76, WALL_Y+.34, TR, math.pi-.06, .44, .42, .30, 'PUMPS'); carton(s, 2.44, WALL_Y+.34, TR+.342, math.pi+.12, .38, .32, .24, 'MISC'); cat(s, 2.78, WALL_Y+.36, TR+.305); cabin.mug(s, -1.20, WALL_Y+.44, .96, WHT)
        cabin.mug(s, .1, 2.70, .963, TANG); cabin.plant(s, -1.25, 2.72, .963, .28, k); [box(s, (x_, 2.70, .963+.045), (.14, .20, .09), PAINT, c) for x_, c in ((-.45, MUST), (-.29, BRICK))]
    elif kind == 'B':
        F = (BRICK, FORE, MUST, SKY_, PLUM, TANG); Tn = on(tins, F); J = on(jars, ((.62, .12, .06), (.80, .56, .12), (.30, .40, .10), PLUM, (.78, .34, .06), (.80, .74, .52))); Bt = on(bottles, ((.10, .28, .10), (.40, .16, .05), (.70, .50, .10), BRICK)); Pk = on(packets, F, ('CRUNCH', 'OATS', 'RICE', 'PUFFS', 'TEA', 'SOAP?', 'BISCUITS')); C = on(cartons, ('BEANS', 'SOUP', 'MORE SOUP', 'NOT SOUP', 'TEA', 'CAKE (NO)', 'NOODLES'))
        cr = lambda *a: lambda s, w, d, h, k: [crates(s, w, d, h, k, (PLY, shade(PLY, .8)), len(a), lambda s, x0, x1, y0, y1, z, k: veg(a[min(len(a)-1, int((x0+x1)/2/w*len(a)))])(s, x0, x1, y0, y1, z, k))]; Sk = on(sacks, ('FLOUR', 'RICE', 'OATS', 'SUGAR'))
        fill(s, k, {('P', 0): [Sk, on(barrels), on(barrels), Sk], ('P', 1): [cr('apple', 'orange', 'lemon'), cr('cabbage', 'spud'), Sk, cr('onion', 'apple', 'spud')], ('P', 2): [on(cheeses), C, on(cheeses), cr('orange', 'lemon')], ('P', 3): [C, C, Pk, C],
            ('W', 0): [Tn, Tn, Tn], ('W', 1): [J, Tn, J], ('W', 2): [Pk, J, Pk], ('W', 3): [Bt, Pk, Tn], ('W', 4): [Tn, C, J], ('E', 0): [C, Sk, C], ('E', 1): [Tn, Tn, C], ('E', 2): [J, Pk, Bt], ('E', 3): [Pk, Tn, Pk], ('E', 4): [C, Tn, C], ('S', 0): [Sk, C, Sk], ('S', 1): [Tn, Bt, Tn], ('S', 2): [Bt, J, Pk], ('S', 3): [Pk, Bt, J], ('S', 4): [C, Pk, C], ('L', 0): [Bt, Tn, Bt], ('L', 1): [J, J, J]})
        cards(s, (('TINS', 'AND JARS'), ('BREAKFAST', 'ALL DAY'), ('BOTTLES', 'COUNTED')))
        pallet(s, cx, cy); [blob(s, (cx+a, cy+b, .22+q*.19), (.29, .33, .11), CLOTH, shade((.56, .45, .29), 1-.06*((i+q) % 3)), .55, 16) for q in range(3) for i, (a, b) in enumerate(((-.27, 0), (.27, 0))) if q < 2 or i == 0]; [text(s, t, .075, (cx+a, cy-.334, z), F_S, UP, PAINT, FORE, 1) for t, a, z in (('FLOUR', -.27, .22), ('FLOUR', .27, .22), ('SUGAR', -.27, .41), ('OATS', .27, .41))]; cat(s, cx+.27, cy, .515)
        # cheese on the scales, a slice missing, and a knife left as evidence; sausages and onions on a line
        x, y = TX1-.20, TY1-.22; n = 24; a0, a1 = -.9, 4.4; P = [V((x+.14*math.cos(lerp(a0, a1, i/n)), y+.14*math.sin(lerp(a0, a1, i/n)), T+.156)) for i in range(n+1)]; extrude(s, [V((x, y, T+.156))]+P, (0, 0, .11), PAINT, (.82, .54, .12)); [blob(s, (x+a, y+b, T+.262), (.02, .02, .008), PAINT, (.60, .36, .06), 1, 7) for a, b in ((-.05, .05), (.02, .09), (-.08, -.03))]
        knife(s, -1.55, .62, T, .5); [cyl(s, (-1.92+i*.10, .72, T), (-1.92+i*.10, .72, T+.11), .042, None, 12, PAINT, (STEEL, BRICK, STEEL)[i]) for i in range(3)]; sheet(s, -1.68, .95, T+.002, .2)
        cyl(s, (-3.05, 1.95, 2.62), (-1.55, 1.95, 2.62), .012, None, 8, PAINT, STEEL); [cyl(s, (x_, 1.95, 2.62), (x_, 1.95, 3.32), .004, None, 5, PAINT, STEEL) for x_ in (-3.0, -1.6)]
        for i in range(3): x_ = -2.85+i*.22; Q = [V((x_+.075*math.sin(t*.9), 1.95+.03*math.cos(t), 2.60-t*.085)) for t in range(7)]; [cyl(s, a.lerp(b, .06), a.lerp(b, .94), .024, None, 9, PAINT, (.52, .16, .08)) for a, b in zip(Q, Q[1:])]
        for i in range(3): x_ = -2.15+i*.20; cyl(s, (x_, 1.95, 2.12), (x_, 1.95, 2.62), .006, None, 5, CLOTH, PLY); [blob(s, (x_+.040*math.cos(j*2.4), 1.95+.040*math.sin(j*2.4), 2.16+j*.042), (.036, .036, .034), PAINT, shade((.64, .34, .11), k.uniform(.8, 1.2)), 1, 8) for j in range(9)]
        for i, (a, t, h_) in enumerate(((2.26, 'SOUP', .34), (2.76, 'SOUP', .34))): carton(s, a, WALL_Y+.34, TR, math.pi, .46, .42, h_, t); carton(s, a+.02, WALL_Y+.34, TR+h_+.002, math.pi+.06*(1-2*i), .42, .38, .28, 'SOUP')
        cabin.mug(s, -1.20, WALL_Y+.44, .96, BRICK); [cabin.plant(s, x_, 2.72, .963, .24, k) for x_ in (-1.25, -.98)]; [cyl(s, (.05+i*.15, 2.70, .963), (.05+i*.15, 2.70, 1.10), .052, None, 12, PAINT, c) for i, c in enumerate((BRICK, FORE, MUST))]
    elif kind == 'C':
        L = (WHT, CREAM_, SKY_, (.44, .56, .50)); H = (BRICK, FORE, INKB, MUST, PLUM); Tw = on(folded, L); Bl = on(folded, H, .44); Lo = on(loo_rolls); Bo = on(boots_, (GRAPH, (.30, .15, .06), FORE, GRAPH)); Ro = on(rolls, (TEAL_, MUST, BRICK, OLIVE, INKB)); C = on(cartons, ('SOAP', 'SOCKS LEFT', 'SOCKS RIGHT', 'SIZE 9', 'SIZE 10', 'BUTTONS', 'ONE SIZE'))
        fill(s, k, {('P', 0): [Ro, Bl, Ro, C], ('P', 1): [Bl, on(pillows), Bl, on(pillows)], ('P', 2): [on(pillows), Bl, Ro, Bl], ('P', 3): [on(helmets, (TANG, WHT, WHT)), C, Ro, on(helmets, (WHT, TANG))],
            ('W', 0): [Bo, Bo, Bo], ('W', 1): [Tw, Tw, Lo], ('W', 2): [Lo, Lo, Tw], ('W', 3): [Tw, Bl, Lo], ('W', 4): [C, Tw, C], ('E', 0): [Bo, C, Bo], ('E', 1): [Lo, Tw, Tw], ('E', 2): [Tw, Lo, Bl], ('E', 3): [Bl, Tw, Tw], ('E', 4): [C, C, Tw], ('S', 0): [C, Bo, Bo], ('S', 1): [Tw, Lo, Bl], ('S', 2): [Bl, Tw, Lo], ('S', 3): [Lo, Bl, Tw], ('S', 4): [Tw, C, C], ('L', 0): [Bo, Lo, Bo], ('L', 1): [Tw, Tw, Tw]})
        cards(s, (('LOO ROLL', '2 EACH'), ('SHEETS', 'AND TOWELS'), ('BLANKETS', 'AND BOOTS')))
        # rail of pressed uniforms
        for e in (-1, 1): X = cx+e*.62; tube(s, [(X, cy-.24, .05), (X, cy+.24, .05)], .016, STEEL); tube(s, [(X, cy, .05), (X, cy, 1.72)], .016, STEEL); [castor(s, X, cy+f*.22) for f in (-1, 1)]
        cyl(s, (cx-.62, cy, 1.70), (cx+.62, cy, 1.70), .016, None, 10, PAINT, STEEL)
        for i in range(9):
            x_ = cx-.50+i*.125; c = (INKB, INKB, INKB, TANG, TANG, FORE, FORE, WHT, BRICK)[i]; tube(s, [(x_, cy, 1.72), (x_, cy, 1.64)], .004, STEEL, 5); a = k.uniform(-.08, .08); s.mat(M.Translation((x_, cy, 0)) @ M.Rotation(a, 4, 'Z')); extrude(s, [(-.028, -.06, 1.64), (-.028, .06, 1.64), (-.028, .21, 1.56), (-.028, .235, 1.02), (-.028, .17, 1.02), (-.028, .165, 1.38), (-.028, .165, .62), (-.028, -.165, .62), (-.028, -.165, 1.38), (-.028, -.17, 1.02), (-.028, -.235, 1.02), (-.028, -.21, 1.56)], (.056, 0, 0), CLOTH, c); s.mat(M())
        # wicker basket on the trolley, cat in the clean towels, iron on the table
        x, y = 2.45, WALL_Y+.34; [slab(s, x-.36, x+.36, y+e*.22-.012, y+e*.22+.012, TR, TR+.40, (.55, .38, .18)) for e in (-1, 1)]; [slab(s, x+e*.36-.012, x+e*.36+.012, y-.23, y+.23, TR, TR+.40, (.55, .38, .18)) for e in (-1, 1)]; [slab(s, x-.375, x+.375, y+.232, y+.240, TR+.03+i*.055, TR+.055+i*.055, shade((.55, .38, .18), .75)) for i in range(7)]; [blob(s, (x+a, y+b, TR+.36), (.20, .14, .09), CLOTH, c, .8, 12) for a, b, c in ((-.18, .04, WHT), (.16, -.05, SKY_), (.0, .08, CREAM_), (.22, .10, MUST), (-.12, -.10, ROSE))]; cat(s, x-.02, y+.02, TR+.44)
        s.mat(M.Translation((-1.60, .72, T))); folded(s, .36, .30, .30, k, L); s.mat(M()); x, y = -1.90, .92; extrude(s, [(x-.09, y-.055, T+.004), (x+.05, y-.055, T+.004), (x+.13, y, T+.004), (x+.05, y+.055, T+.004), (x-.09, y+.055, T+.004)], (0, 0, .035), PAINT, STEEL); box(s, (x-.02, y, T+.060), (.15, .085, .04), PAINT, BRICK, .012); tube(s, [(x-.09, y, T+.075), (x-.08, y, T+.13), (x+.05, y, T+.13), (x+.05, y, T+.075)], .012, BLK, 7); [cloth(s, lambda u, v: V((-1.36+(u-.5)*.30, .47-.02-.03*math.sin(3*u), T-.005-.36*v+.0*u)), 6, 6, WHT)]
        cabin.mug(s, -1.20, WALL_Y+.44, .96, SKY_); s.mat(M.Translation((-1.40, 2.56, .963))); folded(s, .72, .28, .26, k, H); s.mat(M()); [cyl(s, (.0+i*.13, 2.70, .963), (.0+i*.13, 2.70, 1.075), .056, None, 14, CLOTH, WHT) for i in range(3)]
        label(s, (cx, cy-.02, 1.82), F_S, .80, 'PRESSED. DO NOT HUG', CREAM_, BLK, .046)
    else:
        S_ = lambda c, w=.50, h=.33: (suitcase, (c, w, h)); be = (bear, ()); du = (duck, ()); big = (duck, (2.1,)); gn = (gnome, ()); ca = (cactus, ()); cu = (cup, ()); gl = (globe_, ()); ha = lambda c, t=.10: (hat, (c, t)); br = lambda c: (brolly, (c,)); bk = (lambda s, x, y, z, a: pile(s, x, y, z, 16, random.Random(x), .02), ()); C = on(cartons, ('GLOVES (L)', 'GLASSES', 'TEETH', 'HATS', 'DAVE', 'KEYS?', 'WHOSE'))
        ma = (lambda s, x, y, z, a: cabin.mug(s, x, y, z, k.choice((WHT, BRICK, TEAL_, MUST))), ()); cl = (lambda s, x, y, z, a: (turned(s, x, y, a, z), cyl(s, (0, -.03, .10), (0, .03, .10), .095, None, 24, PAINT, BRICK), disc(s, (0, -.031, .10), EAST, UP, .080, PAINT, WHT, 24), box(s, (0, -.033, .125), (.006, .002, .05), PAINT, BLK), box(s, (.018, -.033, .10), (.036, .002, .006), PAINT, BLK), [cyl(s, (e*.05, 0, .19), (e*.06, 0, .215), .032, .026, 10, PAINT, BRASS) for e in (-1, 1)], s.mat(M())), ())
        Bo = on(boots_, (GRAPH, BRICK, SKY_, (.30, .15, .06), MUST))
        fill(s, k, {('P', 0): [[S_(BRICK), S_(TEAL_)], Bo, [(egg, ()), S_(WALNUT)], [S_(MUST), S_(INKB)]], ('P', 1): [C, [be, (bear, ((.62, .50, .36), 1.35)), be], [S_(OLIVE), (cage, ())], [gn, gn, gn, gn, gn]], ('P', 2): [[(skate, (TANG,)), (skate, (SKY_,))], [cu, cu, ca, cu], C, [(cage, ()), big, ca]], ('P', 3): [[S_(PLUM), S_(FORE)], [ha(GRAPH, .20), ha(BRICK), ha(OLIVE)], [S_(BRICK), S_(CREAM_)], C],
            ('W', 0): [Bo, [S_(MUST, .44, .28), S_(TEAL_, .44, .28)], Bo], ('W', 1): [[gn, be, gn], [du, du, du, big, du, du], [cu, gl, cu, gl]], ('W', 2): [[ha(GRAPH, .19), ha(MUST), ha(PLUM)], [ca, be, ca, gl], [cl, cl, cl, cl]], ('W', 3): [C, [ma]*7, [be, ha(FORE), gn]], ('W', 4): [[S_(INKB, .44, .28), S_(BRICK, .44, .28)], C, [bk, big, bk]],
            ('E', 0): [C, Bo, C], ('E', 1): [[bk, bk, bk], C, [cu, ca, cu]], ('E', 2): [[du]*6, [be, (bear, (GREY,)), be], C], ('E', 3): [C, [gl, gl, cl, ma], [ha(SKY_), ha(GRAPH, .19)]], ('E', 4): [C, C, [S_(OLIVE, .44, .28), bk]], ('S', 0): [C, [S_(PLUM, .44, .28), S_(MUST, .44, .28)], Bo], ('S', 1): [[gn, gn, gn, gn], [ma]*6, C], ('S', 2): [[be, cu, be], C, [ca, ca, gl, ca]], ('S', 3): [C, [ha(TANG), ha(FORE), ha(CREAM_)], [du, big, du]], ('S', 4): [C, [bk, bk], C], ('L', 0): [Bo, C, C], ('L', 1): [[ma]*5, [du, du, du, du], [gl, cu, gl]]})
        cards(s, (('LOST', 'THINGS'), ('FOUND', 'THINGS'), ('BOTH', 'SOMEHOW')))
        # long-case clock that is right twice a day, a guitar, umbrellas in a stand
        x, y = cx-.42, cy+.13; box(s, (x, y, .20), (.42, .30, .40), PAINT, WALNUT, .01); box(s, (x, y, .87), (.30, .22, .96), PAINT, shade(WALNUT, 1.3), .01); box(s, (x, y-.112, .87), (.18, .006, .78), PAINT, BLK); cyl(s, (x, y-.118, .62), (x, y-.126, .62), .055, None, 20, PAINT, BRASS); box(s, (x, y-.120, .87), (.008, .006, .50), PAINT, BRASS); box(s, (x, y, 1.55), (.42, .30, .42), PAINT, WALNUT, .01); disc(s, (x, y-.152, 1.55), F_S, UP, .15, PAINT, PAPER, 30); [box(s, (x+.125*math.sin(t), y-.154, 1.55+.125*math.cos(t)), (.010, .002, .022), PAINT, BLK) for t in [i*math.pi/6 for i in range(12)]]; box(s, (x-.018, y-.156, 1.585), (.010, .002, .085), PAINT, BLK); box(s, (x+.045, y-.156, 1.55), (.09, .002, .010), PAINT, BLK); extrude(s, [(x-.22, y-.15, 1.76), (x+.22, y-.15, 1.76), (x, y-.15, 1.90)], (0, .30, 0), PAINT, shade(WALNUT, 1.3)); tag(s, (x+.09, y-.156, 1.20), 'STOPPED')
        guitar(s, cx+.10, cy+.10, .01, .10, .12); x = cx+.50; bell(s, (x, cy, 0), (x, cy, .46), .11, .14, 20, PAINT, BRASS, BLK); [brolly(s, x+.05*math.cos(a), cy+.05*math.sin(a), .06, a+1.6, c, .10) for a, c in ((.3, BRICK), (2.4, TEAL_), (4.3, MUST))]
        # the crate nobody opens, chained to the trolley
        x, y = 2.45, WALL_Y+.34; slab(s, x-.36, x+.36, y-.24, y+.24, TR, TR+.50, shade(PLY, .8)); [slab(s, x-.38, x+.38, y+.235, y+.258, TR+z, TR+z+.07, PLY) for z in (0, .43)]; [slab(s, x+e*.345-.035, x+e*.345+.035, y+.236, y+.262, TR, TR+.50, PLY) for e in (-1, 1)]; [text(s, t, h_, (x, y+.243, TR+z), F_N, UP, PAINT, BRICK, 1) for t, h_, z in (('DO NOT OPEN', .078, .33), ('IT IS ASLEEP', .056, .23), ('(HUM TO IT)', .046, .14))]; [ring(s, (x-.30+i*.055, y+.268, TR+.40-.02*math.sin(i*.29)), EAST, UP if i % 2 else V((0, .9, .43)), .026, .006, STEEL, 8) for i in range(12)]; [disc(s, (x+e*.035-.23, y+.2415, TR+.105), F_N, UP, .013, GREEN, OFF, 10) for e in (-1, 1)]; cat(s, x+.02, y, TR+.505)
        # canoe on two straps under the ceiling
        n = 16
        def hull(u, v, e=0.): t = 2*u-1; wd = (.30-e)*max(.0, 1-abs(t)**2.4)+.004; a = math.pi*v; return V((-.15+t*1.45, .85+wd*math.cos(a), 2.98-(.26-e)*math.sin(a)**.8*(1-.25*t*t)+.10*abs(t)**3))
        surf(s, lambda u, v: hull(u, v), n, 8, PAINT, BRICK); surf(s, lambda u, v: hull(1-u, v, .015), n, 8, PAINT, PLY); [tube(s, [hull(i/n, v)+UP*.004 for i in range(n+1)], .012, WALNUT, 5) for v in (0, 1)]; [tube(s, [(x_, .85-.31, 3.32), (x_, .85-.31, 2.92), (x_, .85-.17, 2.70), (x_, .85+.17, 2.70), (x_, .85+.31, 2.92), (x_, .85+.31, 3.32)], .008, YEL, 5) for x_ in (-.85, .55)]
        text(s, 'LEAKY', .10, (-.15, .85, 2.715), EAST, SOUTH, PAINT, CREAM_, 1)
        local(s, M(), bear, -1.56, .86, T, .2, (.62, .50, .36)); [sheet(s, -1.94+.05*i, .78, T+.004+.002*i, .2*i) for i in range(3)]; tag(s, (-1.56, .745, T+.04), 'WAITING'); local(s, M(), duck, .14, 2.70, .963, .2, 1.4); local(s, M(), cactus, -1.20, 2.70, .963, 0); local(s, M(), gnome, -.52, 2.70, .963, .1); cabin.mug(s, -1.20, WALL_Y+.44, .96, MUST)
LAMPS = [((-1.9, -1.1, 2.75), .95, 6, 'n'), ((1.0, -1.7, 2.75), .80, 5.5, 'n'), ((-.6, 1.5, 2.7), .75, 5.5, 'w'), ((3.45, .9, 2.8), .70, 4.5, 'w'), ((-3.0, .9, 2.6), .50, 4.5, 'w')]
VIEWS = {'door': ((-.1, -2.6, 1.7), (.2, 1.6, 1.25), 13, 0), 'port': ((.9, -1.4, 1.65), (-3.6, .9, 1.2), 14, 0), 'stacks': ((-.9, -1.9, 1.65), (2.6, .2, 1.25), 15, 0), 'counter': ((-.9, .1, 1.65), (-2.3, -2.9, 1.35), 14, 0), 'wall': ((.7, -.5, 1.65), (2.6, -2.9, 1.3), 14, 0), 'aisle': ((3.45, -1.5, 1.65), (3.3, 2.0, 1.15), 13, 0), 'tally': ((-.3, .2, 1.45), (.95, 2.3, .85), 18, 0), 'back': ((-.2, 2.1, 1.7), (.6, -2.0, 1.3), 13, 0)}
for q_ in 'BCD': VIEWS.update({f'{n_}{q_}': (*VIEWS[n_][:3], 'ABCD'.index(q_)) for n_ in ('door', 'port', 'stacks', 'wall', 'aisle')})
