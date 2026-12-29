"""Escape pods: four six-seat pods in cradles, two each side of the windows, noses through the hull. Pod 2 stands open and can be walked into.
Suit lockers, launch desk, muster board, ration shelf and a cutaway model along the corridor wall. Room space as in mess.py, x from -9.45 to 9.45.
Three settings: A practice drill (with dummies), B somebody has moved into pod 2, C pod 4 came back."""
import cabin, stores
from mess import *
from medbay import limb, bottle
from lounge import cloth, extrude, book, pillow
from gym import tube, ring
from mach import label, cone, cloth_p, rev, helmet, hazard, radio, deckchair, board
from stores import slab, lob, can, bear, egg, packets, cartons, bottles, folded, duck
from office import local, sheet
HX = 9.45; WINX = (-2.4, -.8, .8, 2.4); WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter      # the hull gives three or four windows, always in the middle
PODX = (-7.7, -4.7, 4.7, 7.7); AX, R0, R1, F0, OPEN = 1.30, 1.15, 1.06, .42, 1                     # must match pod_port() in deckplan.py: pod centres, height of the axis; outer and inner radius, floor, which one is open
NAMES = ('OPTIMIST', 'DOROTHY', 'PLAN B', 'PLAN C'); PY0 = .58
CREAM_ = (.78, .74, .63); NAVY = (.045, .10, .17); SAFE = (.86, .27, .035); RUB = (.045, .048, .055); GRAPH = (.12, .13, .15); MUST = (.72, .44, .06); TEAL_ = (.06, .32, .34); PAPER = (.82, .79, .68); BRICK = (.52, .10, .05); CORK = (.50, .31, .15); PLUM = (.34, .09, .24); SAGE_ = (.60, .65, .60); SOOT = (.030, .027, .025); GOO = (.20, .62, .16); DUM = (.86, .62, .10); SKY_ = (.24, .44, .60); BRASS = (.52, .35, .11)
COLOUR = {'w': [1, .87, .68], 'n': [.95, .97, 1], 'o': [1, .55, .25]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
def along(s, px): s.mat(M.Translation((px, 0, AX)) @ M.Rotation(math.pi/2, 4, 'Z'))                  # turned shapes about the pod's own axis: x runs outboard

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, CREAM_, SAFE, (FLOOR, WARM), SKIN); outer(s, col)
    ceiling(s, HX, 0, [-7.2, -2.4, 2.4, 7.2], (-2, 0, 2), [-7.6, -3.2, 3.2, 7.6], ((.60, .60, .56), NAVY, NAVY), (MECH, (.22, .24, .26)), ((-1.88, .07, SAFE), (-1.70, .05, STEEL), (1.80, .12, (.36, .40, .42)), (1.55, .06, SAFE)), SKIN)
    trim(s); paint(s); [pod(s, col, i) for i in range(4)]; between(s, col); inside(s, col); door(s, col); bench(s, col)
    suits(s, col); desk(s, col); tags(s, col); steps(s, col); shelf(s, col); plinth(s, col); air(s, col); ends(s)
    clock(s, 2.75, 2.42, 'TIME LEFT', 4, 5); [cyl(s, (x, -.95, 3.10), (x, -.95, 3.32), .05, None, 14, PAINT, GRAPH) for x in (-6.2, 6.2)]
def outer(s, col):
    """window wall, with an extra hole behind the open pod's porthole"""
    P = [PODX[OPEN]]; SILL, HEAD = 1.25, 2.6; wall(s, None, 'y', HY-.08, .08, -HX, HX, 0, CEIL, [(x-WW/2, x+WW/2, SILL, HEAD) for x in WINX]+[(x-.40, x+.40, 1.40, 2.20) for x in P], SKIN, CREAM_); cbox(col, (-HX, HY-.08, 0), (HX, HY, CEIL))
    for x in (*WINX, *P):
        w = WW/2 if x in WINX else .40; x0, x1, y1 = x-w, x+w, HY+.52; SILL, HEAD = (1.25, 2.6) if x in WINX else (1.40, 2.20)
        for p, q in (((x0, SILL), (x1, SILL)), ((x1, SILL), (x1, HEAD)), ((x1, HEAD), (x0, HEAD)), ((x0, HEAD), (x0, SILL))): s.face([(p[0], HY-.08, p[1]), (q[0], HY-.08, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], PAINT, (.34, .35, .35))
        s.face([(x0, y1-.02, SILL), (x1, y1-.02, SILL), (x1, y1-.02, HEAD), (x0, y1-.02, HEAD)], GLASS)
        if x in WINX: frame_y(s, HY-.08, x0, x1, SILL, HEAD, .10, .06, SKIN, NAVY, .13); box(s, (x, HY-.11, HEAD+.18), (WW+.1, .10, .12), PAINT, GUN, .02)
def trim(s):
    for a, b in ((-HX+.05, -.74), (.74, HX-.05)): box(s, ((a+b)/2, WALL_Y+.010, .50), (b-a, .020, 1.0), PAINT, NAVY); box(s, ((a+b)/2, WALL_Y+.020, 1.03), (b-a, .040, .06), PAINT, SAFE)
    for k in (-1, 1): box(s, (k*(HX-.06), 0, .50), (.020, 5.85, 1.0), PAINT, NAVY); box(s, (k*(HX-.07), 0, 1.03), (.040, 5.85, .06), PAINT, SAFE)
    box(s, (0, Y1-.010, .50), (6.7, .020, 1.0), PAINT, NAVY); box(s, (0, Y1-.020, 1.03), (6.7, .040, .06), PAINT, SAFE)
def paint(s):
    """a line to queue on for each pod, footprints, keep-clear stripes under the hatches"""
    z = .005; quad(s, -7.76, -1.36, 7.76, -1.28, z, PAINT, SAFE); quad(s, -.04, -2.6, .04, -1.36, z, PAINT, SAFE)
    for i, x in enumerate(PODX):
        quad(s, x-.04, -1.28, x+.04, -.55, z, PAINT, SAFE); hazard(s, x-1.0, -.02, x+1.0, .24); text(s, str(i+1), .50, (x-.42, -.72, z), EAST, NORTH, PAINT, SAFE, 3)
        s.face([(x-.13, -.55, z), (x+.13, -.55, z), (x, -.33, z)], PAINT, SAFE)
        for q in range(3): [disc(s, (x+.42+e*.085, -.95+q*.36+o+e*.05, z), EAST*.45, NORTH, r, PAINT, WHT, 12) for e in (-1, 1) for o, r in ((0, .10), (-.13, .062))]

# ---- the pods
def pod(s, col, i):
    x = PODX[i]; k = .05; C = ((.80, .79, .72), SAFE, (.80, .79, .72)); along(s, x)
    face = [(PY0+.08, 1.00), (PY0, 1.02), (PY0, 1.09), (PY0+.05, R0)] if i == OPEN else [(PY0+.08, .86), (PY0+.08, 1.00), (PY0, 1.02), (PY0, 1.09), (PY0+.05, R0)]
    rev(s, face, 0, 0, RUB, 40); Y = (PY0+.05, 1.02, 1.42, 2.90); [rev(s, [(a, R0), (b, R0)], 0, 0, c, 40) for a, b, c in zip(Y, Y[1:], C)]
    for y in (1.02, 1.42, 2.10): rev(s, [(y-.03, R0), (y-.03, R0+.022), (y+.03, R0+.022), (y+.03, R0)], 0, 0, GRAPH, 40)
    rev(s, [(2.80, R0), (2.80, 1.27), (2.91, 1.27)], 0, 0, GRAPH, 40); n = 32
    for q in range(n):                                            # hazard ring on the wall collar
        a, b = 2*math.pi*q/n, 2*math.pi*(q+1)/n; s.face([(2.796, r*math.cos(t), r*math.sin(t)) for r, t in ((1.165, b), (1.255, b), (1.255, a), (1.165, a))], PAINT, YEL if q % 2 else BLK)
    if i != OPEN:
        rev(s, [(PY0-.10, 0), (PY0-.10, .40), (PY0-.07, .45), (PY0-.07, .70), (PY0-.02, .80), (PY0+.08, .87)], 0, 0, SAFE, 36); rev(s, [(PY0-.112, .47), (PY0-.112, .50), (PY0-.06, .50)], 0, 0, GRAPH, 36)
        rev(s, [(PY0-.112, .47), (PY0-.07, .47)][::-1], 0, 0, GRAPH, 36)
        for q in range(8): t = math.pi/8+q*math.pi/4; s.mat(M.Translation((x, 0, AX)) @ M.Rotation(t, 4, 'Y')); box(s, (.88, PY0-.02, 0), (.22, .07, .10), PAINT, STEEL, .012); cyl(s, (.80, PY0-.055, 0), (.80, PY0-.075, 0), .026, None, 8, PAINT, GRAPH)
        s.mat(M()); f = PY0-.10; ring(s, (x, f-.10, AX-.02), EAST, UP, .19, .018, RUB, 24); cyl(s, (x, f-.12, AX-.02), (x, f, AX-.02), .040, None, 14, PAINT, STEEL)
        for q in range(3): d = V((math.sin(q*2.0944+i), 0, math.cos(q*2.0944+i))); cyl(s, V((x, f-.10, AX-.02))+d*.03, V((x, f-.10, AX-.02))+d*.19, .012, None, 8, PAINT, STEEL)
        o = V((x, PY0-.07, AX+.60)); cyl(s, o, o-NORTH*.03, .15, None, 24, PAINT, GRAPH); disc(s, o-NORTH*.032, F_S, UP, .115, BAY, OFF, 22); text(s, NAMES[i], .085, (x, PY0-.0725, AX-.585), F_S, UP, PAINT, WHT, 1); text(s, '6 PEOPLE', .045, (x, PY0-.0725, AX-.68), F_S, UP, PAINT, WHT, 1); [text(s, t, .040, (x, f-.004, AX+z), F_S, UP, PAINT, BLK, 1) for t, z in (('TURN', .29), ('THEN LEAVE', -.29))]
    s.mat(M())
    # cradle, umbilicals, hanging number
    for y in (1.22, 2.45):
        for e in (-1, 1): extrude(s, [(x+e*.25, y-.09, 0), (x+e*1.02, y-.09, 0), (x+e*1.02, y-.09, .62), (x+e*.88, y-.09, .54), (x+e*.62, y-.09, .32), (x+e*.25, y-.09, .16)], (0, .18, 0), PAINT, NAVY); box(s, (x+e*.80, y-.10, .16), (.20, .02, .12), PAINT, YEL)
    for e in (-1, 1): box(s, (x+e*.40, 1.72, .04), (.09, 2.2, .08), PAINT, STEEL)
    for e, c in ((-1, SAFE), (1, RUB)): limb(s, [(x+e*.42, 1.72, 2.37), (x+e*.46, 1.72, 2.62), (x+e*.40, 1.60, 2.86), (x+e*.40, 1.55, 3.10)], .045, c, STEEL); cyl(s, (x+e*.42, 1.72, 2.34), (x+e*.42, 1.72, 2.42), .085, None, 14, PAINT, GRAPH)
    for e in (-1, 1): cyl(s, (x+e*.42, .10, 2.84), (x+e*.42, .10, 3.32), .008, None, 5, PAINT, STEEL)
    box(s, (x, .10, 2.70), (1.10, .07, .30), PAINT, NAVY, .01); text(s, f'POD {i+1}', .19, (x-.10, .062, 2.70), F_S, UP, PAINT, WHT, 2); cyl(s, (x+.40, .064, 2.70), (x+.40, .045, 2.70), .055, None, 16, (GREEN, WHITE, GREEN, GREEN)[i], OFF)
def between(s, col):
    a, b, c, d = PODX; cbox(col, (-HX, PY0, 0), (b-R0, Y1, 2.45)); cbox(col, (c-R0, PY0, 0), (HX, Y1, 2.45))
    for m in ((a+b)/2, (c+d)/2):
        box(s, (m, 1.30, .55), (.46, .40, 1.10), PAINT, GRAPH, .02); box(s, (m, 1.095, .70), (.36, .012, .60), PAINT, shade(GRAPH, 1.7)); keys(s, (m, 1.088, .84), F_S, UP, .24, .16, 4, 3, .5); [cyl(s, (m-.09+q*.09, 1.09, .60), (m-.09+q*.09, 1.07, .60), .028, None, 12, PAINT, (GREENISH, YEL, BRICK)[q]) for q in range(3)]; text(s, 'PLEASE DO NOT', .034, (m, 1.088, .50), F_S, UP, PAINT, WHT, 1)
        [tube(s, [(m+e*.12, 1.35, 1.10), (m+e*.12, 1.35, 3.0)], .032, (SAFE, STEEL)[(e+1)//2]) for e in (-1, 1)]; [box(s, (m, 1.35, z), (.40, .05, .06), PAINT, GRAPH) for z in (1.5, 2.3)]
GREENISH = (.10, .45, .16)
def outline(n, w=.47, h=.90, p=5.): return [((abs(math.cos(t)/w)**p+abs(math.sin(t)/h)**p)**(-1/p)*math.cos(t), (abs(math.cos(t)/w)**p+abs(math.sin(t)/h)**p)**(-1/p)*math.sin(t)) for t in [2*math.pi*i/n for i in range(n)]]
def inside(s, col):
    """the open pod: bulkhead with a doorway, quilted lining, six seats, a small console under the porthole"""
    x = PODX[OPEN]; n = 40; O = outline(n); C = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)]; f0, f1 = PY0+.07, PY0+.15; at = lambda p, y, r=1.: (x+p[0]*r, y, AX+p[1]*r)
    for i in range(n):
        j = (i+1) % n; s.face([at(O[i], f0), at(C[i], f0, 1.01), at(C[j], f0, 1.01), at(O[j], f0)], PAINT, SAFE); s.face([at(O[j], f1), at(C[j], f1, R1), at(C[i], f1, R1), at(O[i], f1)], PAINT, CREAM_)
        s.face([at(O[i], f0), at(O[j], f0), at(O[j], f1), at(O[i], f1)][::-1], PAINT, RUB); s.face([at(O[i], f0-.018), at(O[i], f0-.018, 1.07), at(O[j], f0-.018, 1.07), at(O[j], f0-.018)], PAINT, RUB); s.face([at(O[i], f0-.018, 1.07), at(O[i], f0, 1.07), at(O[j], f0, 1.07), at(O[j], f0-.018, 1.07)], PAINT, RUB); s.face([at(O[j], f0-.018), at(O[j], f0), at(O[i], f0), at(O[i], f0-.018)], PAINT, RUB)
        h = lambda q, y: (x+.36*q[0], y, AX+.50+.36*q[1]); s.face([h(C[i], 2.80), at(C[i], 2.80, R1), at(C[j], 2.80, R1), h(C[j], 2.80)], PAINT, CREAM_); s.face([h(C[i], 2.80), h(C[j], 2.80), h(C[j], 3.495), h(C[i], 3.495)], PAINT, GRAPH)
    ring(s, (x, 2.79, AX+.50), EAST, UP, .385, .026, BRASS, 28); [cyl(s, (x+.385*c, 2.80, AX+.50+.385*d), (x+.385*c, 2.752, AX+.50+.385*d), .016, None, 6, PAINT, STEEL) for c, d in C[::5]]
    along(s, x); Q = [f1+i*(2.80-f1)/5 for i in range(6)]
    for i, (a, b) in enumerate(zip(Q, Q[1:])): rev(s, [(b, R1), (b-.03, R1-.035), (a+.03, R1-.035), (a, R1)], 0, 0, (TEAL_, shade(TEAL_, 1.25))[i % 2], 32, CLOTH)
    s.mat(M()); w = .56; quad(s, x-w, f1-.10, x+w, 2.80, F0, PAINT, GRAPH); [quad(s, x-.36, .84+i*.22, x+.36, .97+i*.22, F0+.003, PAINT, shade(GRAPH, 1.9)) for i in range(8)]
    for e in (-1, 1):
        for i in range(3):
            y = 1.06+i*.57; X = x+e*.70; F_ = F_W if e > 0 else F_E; box(s, (X, y, .86), (.44, .47, .10), CLOTH, SAFE, .035); box(s, (X, y, .795), (.42, .45, .03), PAINT, RUB); box(s, (x+e*.905, y, 1.22), (.09, .45, .62), CLOTH, SAFE, .03); box(s, (x+e*.89, y, 1.64), (.09, .28, .17), CLOTH, SAFE, .03); [box(s, (x+e*.856, y+q*.10, 1.20), (.012, .045, .60), CLOTH, RUB) for q in (-1, 1)]; [box(s, (X-e*.02, y+q*.10, .914), (.34, .045, .010), CLOTH, RUB) for q in (-1, 1)]; box(s, (x+e*.845, y, 1.12), (.03, .11, .09), PAINT, STEEL, .01)
            text(s, str(i+1 if e < 0 else i+4), .10, (x+e*.8435, y, 1.64), F_, UP, PAINT, WHT, 1); t = (('SNACKS', 'WATER', 'SNACKS'), ('OARS', 'TENT', 'BOARD GAMES'))[(e+1)//2][i]; box(s, (x+e*.70, y, .60), (.34, .46, .30), PAINT, (MUST, SKY_, BRICK)[(i+(e > 0)) % 3], .02); text(s, t, min(.07, .5/len(t)), (x+e*.529, y, .62), F_, UP, PAINT, WHT, 1)
        tube(s, [(x+e*.30, .86, 2.24), (x+e*.30, 2.66, 2.24)], .016, YEL); [cyl(s, (x+e*.30, y, 2.24), (x+e*.32, y, 2.31), .010, None, 6, PAINT, STEEL) for y in (.95, 1.75, 2.58)]; box(s, (x+e*.55, 1.75, 2.105), (.07, 1.75, .03), BAY)
    # console
    extrude(s, [(x-.40, 2.80, F0), (x-.40, 2.56, F0), (x-.40, 2.62, 1.00), (x-.40, 2.80, 1.10)], (.80, 0, 0), PAINT, GRAPH); u = V((0, .18, .10)).normalized(); nn = V((0, -.10, .18)).normalized(); o = V((x, 2.71, 1.05)); display(s, 'podnav', (x, 2.79, 1.245), F_S, UP, .235, .235, 0, .012)
    for q in (-1, 1): keys(s, o+EAST*q*.27+nn*.002, EAST, u, .16, .12, 4, 3, .6)
    obox(s, o, EAST, u, nn, .09, .07, .012, PAINT, YEL); cyl(s, o+nn*.012, o+nn*.035, .048, None, 18, RED, OFF); text(s, 'PRESS ONCE', .055, (x, 2.585, .80), F_S, V((0, .10, .995)), PAINT, WHT, 1)
    for a, b in ((x-R0, x-.45), (x+.45, x+R0)): cbox(col, (a, PY0, 0), (b, Y1, 2.45))
    cbox(col, (x-.5, PY0, 0), (x+.5, Y1, F0)); cbox(col, (x-.45, 2.58, 0), (x+.45, Y1, 1.3)); box(s, (x, .43, .11), (.86, .26, .20), PAINT, GRAPH, .015); box(s, (x, .43, .214), (.80, .20, .010), PAINT, YEL); cbox(col, (x-.43, .30, 0), (x+.43, PY0, .21))
    text(s, NAMES[OPEN], .080, (x+.745, f0-.004, AX+.02), F_S, UP, PAINT, WHT, 1)
def door(s, col):
    """hatch of the open pod, folded back"""
    G = .47; x = PODX[OPEN]-.52; m = M.Translation((x, PY0+.02, AX)) @ M.Rotation(math.radians(-112), 4, 'Z'); s.mat(m); O = outline(32, .455, .885); extrude(s, [(G+a, 0, b) for a, b in O], (0, .07, 0), PAINT, SAFE, RUB); extrude(s, [(G+a*.84, .07, b*.90) for a, b in O], (0, .025, 0), PAINT, CREAM_); extrude(s, [(G+a*.84, 0, b*.90) for a, b in O], (0, -.02, 0), PAINT, shade(SAFE, 1.15))
    ring(s, (G, .17, 0), EAST, UP, .16, .016, RUB, 20); cyl(s, (G, .095, 0), (G, .18, 0), .034, None, 12, PAINT, STEEL); [cyl(s, V((G, .17, 0)), V((G+.16*math.sin(q*2.0944), .17, .16*math.cos(q*2.0944))), .011, None, 7, PAINT, STEEL) for q in range(3)]
    [box(s, (.02, .03, z), (.10, .10, .16), PAINT, STEEL, .01) for z in (-.55, .55)]; cyl(s, (G, .097, .50), (G, .115, .50), .13, None, 20, PAINT, GRAPH); disc(s, (G, .117, .50), WEST, UP, .10, GLASS, OFF, 20); text(s, 'MIND YOUR HEAD', .062, (G, .0965, -.42), WEST, UP, PAINT, BRICK, 1); s.mat(M()); cbox(col, (0, 0, -1.3), (.95, .08, .85), m)
def bench(s, col):
    """padded lockers under the windows"""
    a, b, y0 = -3.15, 3.15, 2.36; cbox(col, (a, y0, 0), (b, Y1, .50)); box(s, (0, (y0+Y1)/2, .04), (b-a-.06, Y1-y0-.08, .08), PAINT, GRAPH)
    for i in range(6):
        w = (b-a)/6; m = a+(i+.5)*w; box(s, (m, (y0+Y1)/2, .25), (w-.012, Y1-y0, .34), PAINT, CREAM_, .008); box(s, (m, (y0+Y1)/2-.01, .465), (w-.02, Y1-y0-.02, .10), CLOTH, (TEAL_, SAFE)[i % 2], .03); box(s, (m, y0-.012, .34), (.16, .024, .022), PAINT, STEEL); t = ('BLANKETS', 'FLARES', 'ROPE', 'MORE ROPE', 'SOUP', 'KARAOKE')[i]; text(s, t, .052, (m, y0-.004, .24), F_S, UP, PAINT, NAVY, 1)
    label(s, (0, Y1-.004, 2.895), F_S, 4.3, 'IF YOU HAVE TIME TO READ THIS, SO DO WE', SAFE, WHT, .075)

# ---- corridor wall
def suits(s, col):
    a, w, d = -9.30, .62, .56; b = a+4*w; cbox(col, (a, WALL_Y, 0), (b, WALL_Y+d, 2.35)); k = random.Random(3)
    [box(s, (a+i*w, WALL_Y+d/2, 1.175), (.035, d, 2.35), PAINT, NAVY) for i in range(5)]; box(s, ((a+b)/2, WALL_Y+d/2, 2.34), (b-a+.035, d+.02, .05), PAINT, NAVY); box(s, ((a+b)/2, WALL_Y+d/2, .06), (b-a, d, .12), PAINT, NAVY); box(s, ((a+b)/2, WALL_Y+.012, 1.2), (b-a, .024, 2.25), PAINT, TEAL_); box(s, ((a+b)/2, WALL_Y+d/2, 1.88), (b-a, d-.03, .025), PAINT, NAVY)
    for i in range(4):
        x = a+(i+.5)*w; t = ('SMALL', 'LARGE', 'LARGER', 'CAT')[i]; box(s, (x, WALL_Y+d+.012, 2.26), (w-.06, .024, .13), PAINT, SAFE); text(s, t, .070, (x, WALL_Y+d+.025, 2.26), F_N, UP, PAINT, WHT, 1); box(s, (x, WALL_Y+d-.02, 2.175), (w-.10, .02, .015), BAY)
        if i < 3:
            s.mat(M.Translation((x, WALL_Y+.10, 0))); z = 1.74; cyl(s, (0, 0, z+.03), (0, .10, z+.03), .012, None, 6, PAINT, STEEL); lob(s, (0, .13, z-.36), (.20, .10, .36), CLOTH, SAFE, 14, 8); [limb(s, [(e*.15, .13, z-.10), (e*.215, .15, z-.42), (e*.20, .20, z-.74)], .055, SAFE, SAFE) for e in (-1, 1)]; [limb(s, [(e*.085, .13, z-.62), (e*.095, .14, z-1.05), (e*.09, .15, z-1.44)], .075, SAFE, SAFE) for e in (-1, 1)]; [box(s, (e*.09, .18, .20), (.12, .26, .13), PAINT, RUB, .03) for e in (-1, 1)]; [lob(s, (e*.20, .21, z-.80), (.045, .05, .065), CLOTH, RUB, 8, 5) for e in (-1, 1)]; box(s, (0, .235, z-.30), (.19, .03, .13), PAINT, WHT, .01); [box(s, (0, .13, z-q), (.40, .215, .035), CLOTH, YEL) for q in (.52,)]; s.mat(M()); helmet(s, x, WALL_Y+.28, 1.92, WHT, 0)
        else:
            s.mat(M.Translation((x, WALL_Y+.26, 0))); box(s, (0, 0, .62), (w-.06, .46, .03), PAINT, NAVY); lob(s, (0, 0, .80), (.12, .19, .10), CLOTH, SAFE, 12, 7); [limb(s, [(e*.07, f*.11, .76), (e*.075, f*.12, .665)], .030, SAFE, RUB) for e in (-1, 1) for f in (-1, 1)]; limb(s, [(0, -.17, .84), (.03, -.23, .95), (.02, -.21, 1.06)], .020, SAFE, SAFE); lob(s, (0, .20, .93), (.095, .095, .095), PAINT, WHT, 14, 9); lob(s, (0, .235, .935), (.078, .072, .068), PAINT, NAVY, 12, 7); [cyl(s, (e*.05, .19, 1.0), (e*.06, .19, 1.08), .030, .004, 8, PAINT, WHT) for e in (-1, 1)]; s.mat(M()); can(s, x, WALL_Y+.28, .125, .20, .09, BRICK, 14, True); bear(s, x, WALL_Y+.25, 1.90, math.pi)
def desk(s, col):
    a, b, y1 = -6.45, -4.55, WALL_Y+.62; m = (a+b)/2; cbox(col, (a, WALL_Y, 0), (b, y1, 1.0)); extrude(s, [(a, WALL_Y, .08), (a, y1-.10, .08), (a, y1, .80), (a, y1, .86), (a, WALL_Y+.10, 1.06), (a, WALL_Y, 1.06)], (b-a, 0, 0), PAINT, GRAPH); box(s, (m, WALL_Y+.25, .04), (b-a-.1, .48, .08), PAINT, BLK)
    display(s, 'pods', (m, WALL_Y, 1.90), F_N, UP, 1.70, .85, 14, .03); d = V((0, .42, -.20)).normalized(); u = -d; nn = V((0, .20, .42)).normalized(); o = lambda x, t=.5: V((x, WALL_Y+.10, 1.06)).lerp(V((x, y1, .86)), t)
    for i in range(4):                                            # one launch lever per pod, each under a flip-up guard
        x = m+.66-i*.44; p = o(x, .60); obox(s, p, WEST, u, nn, .19, .19, .010, PAINT, shade(GRAPH, 1.8)); obox(s, p+nn*.010, WEST, u, nn, .030, .12, .004, PAINT, BLK); q = p-u*.07; cyl(s, q, q+nn*.11, .011, None, 8, PAINT, STEEL); lob(s, q+nn*.125, (.030, .030, .030), PAINT, SAFE, 10, 6); text(s, str(i+1), .075, p+u*.145+nn*.0115, WEST, u, PAINT, WHT, 1)
        for e in (-1, 1): obox(s, p+WEST*e*.09+nn*.010, u, nn, WEST, .13, .06, .006, PAINT, YEL, 0, True)
        obox(s, p+u*.13+nn*.12, WEST, nn, u, .10, .10, .008, PAINT, YEL, 0, True)
    for e, c in ((-1, BRICK), (1, GREENISH)): pass
    label(s, (m, y1-.047, .55), F_N, 1.3, 'ONE AT A TIME, AND ASK FIRST', YEL, BLK, .055)
def tags(s, col):
    """who is aboard, who is in a pod: two rows of name tags on hooks"""
    x, z = -3.45, 1.70; box(s, W(x, z, .015), (1.55, .03, 1.10), PAINT, NAVY, .006); box(s, W(x, z, .032), (1.47, .006, 1.02), CLOTH, CORK); k = random.Random(5)
    for q, t, c in ((.37, 'STAYING', TEAL_), (-.37, 'LEAVING', SAFE)): box(s, W(x+q, z+.43, .038), (.66, .006, .11), PAINT, c); text(s, t, .070, W(x+q, z+.43, .0425), F_N, UP, PAINT, WHT, 1)
    N = ['IRIS', 'YUN', 'OKORO', 'BEA', 'TOVE', 'MARTA', 'JUNO', 'SAL', 'PIP', 'ADA', 'WREN', 'KIT', 'OTTO', 'MINA', 'BO', 'CAT']
    for i, n in enumerate(N): p = W(x+.62-(i % 4)*.167, z+.27-(i//4)*.17, .037); cyl(s, p, p+NORTH*.02, .004, None, 5, PAINT, BRASS); box(s, p+V((0, .010, -.050)), (.150, .004, .075), PAINT, k.choice((PAPER, PAPER, MUST, SAGE_))); text(s, n, .034, p+V((0, .0125, -.052)), F_N, UP, PAINT, BLK, 1)
    for i in range(16): p = W(x-.12-(i % 4)*.167, z+.27-(i//4)*.17, .037); cyl(s, p, p+NORTH*.02, .004, None, 5, PAINT, BRASS)
    p = W(x-.12, z+.27, .037); box(s, p+V((0, .010, -.050)), (.150, .004, .075), PAINT, WHT); text(s, 'DAVE', .038, p+V((0, .0125, -.052)), F_N, UP, PAINT, BLK, 1)
def steps(s, col):
    """how to leave, in three pictures"""
    for i, (t, c) in enumerate((('WALK', TEAL_), ('SIT', MUST), ('PRESS', BRICK))):
        o = W(-1.42-i*0, 2.14-i*.40, 0); box(s, o+NORTH*.010, (.46, .02, .37), PAINT, c, .004); box(s, o+V((0, .0215, .035)), (.40, .003, .25), PAINT, PAPER); text(s, f'{i+1} {t}', .058, o+V((0, .0215, -.142)), F_N, UP, PAINT, WHT, 1)
        q = o+V((0, .024, .035)); L = lambda a, b, w=.016: obox(s, q+(V((-a[0], 0, a[1]))+V((-b[0], 0, b[1])))/2, V((-(b[0]-a[0]), 0, b[1]-a[1])).normalized(), V((b[1]-a[1], 0, b[0]-a[0])).normalized(), NORTH, math.hypot(b[0]-a[0], b[1]-a[1])/2+.004, w/2, .0015, PAINT, BLK); H = lambda a: disc(s, q+V((-a[0], .0015, a[1])), F_N, UP, .022, PAINT, BLK, 12)
        if i == 0: H((-.05, .085)); L((-.05, .06), (-.05, -.02)); L((-.05, -.02), (-.085, -.10)); L((-.05, -.02), (-.01, -.10)); L((-.05, .045), (-.01, .005)); L((-.05, .045), (-.085, .0)); L((.05, 0), (.14, 0)); L((.14, 0), (.105, .035)); L((.14, 0), (.105, -.035))
        if i == 1: H((-.03, .080)); L((-.03, .055), (-.03, -.02), .02); L((-.03, -.02), (.05, -.02), .02); L((.05, -.02), (.05, -.10)); L((-.055, .03), (-.055, -.10)); L((-.055, -.045), (.03, -.045)); L((-.03, .035), (.03, .0))
        if i == 2: L((-.15, .05), (-.05, .02), .03); L((-.05, .02), (.02, -.02), .02); disc(s, q+V((-.055, .0015, -.045)), F_N, UP, .045, PAINT, BRICK, 18); L((-.01, -.095), (.12, -.095))
def shelf(s, col):
    a, b, d = 3.15, 5.55, .46; cbox(col, (a, WALL_Y, 0), (b, WALL_Y+d, 2.1)); k = random.Random(12); m = (a+b)/2
    [box(s, (x, WALL_Y+d/2, 1.05), (.035, d, 2.10), PAINT, NAVY) for x in (a, m, b)]; Z = (.10, .56, 1.02, 1.48, 2.08); [box(s, (m, WALL_Y+d/2, z), (b-a, d, .03), PAINT, SAGE_) for z in Z]
    F = lambda s, w, d, h, k: stores.cans(s, w, d, h, k, (SAFE, MUST)); fs = [[lambda *q: cartons(*q, ('ROPE', 'RAFT', 'TARP', 'POLES')), F], [lambda *q: folded(*q, (SAFE, MUST, TEAL_, WHT)), lambda *q: bottles(*q, (SKY_, SKY_, TEAL_))], [lambda *q: packets(*q, (BRICK, MUST, TEAL_, SAFE), ('CRUNCH', 'PASTE', 'BAR', 'SOUP', 'CAKE?')), aid], [lambda *q: cartons(*q, ('BISCUITS', 'TEA', 'MORE TEA', 'JAM')), flares]]
    for j, row in enumerate(fs):
        for i, f in enumerate(row): s.mat(M.Translation((b-.03-i*(b-a)/2, WALL_Y+d-.02, Z[j]+.016)) @ M.Rotation(math.pi, 4, 'Z')); f(s, (b-a)/2-.06, d-.04, .42, k); s.mat(M())
    label(s, W(m, 2.24, .001), F_N, 1.7, 'THREE DAYS OF FOOD. ONE IF DAVE', NAVY, WHT, .062)
def aid(s, w, d, h, k):
    for i in range(3): x = (i+.5)*w/3; slab(s, x-.15, x+.15, .02, .30, 0, .25, WHT); [slab(s, x-a, x+a, .014, .02, .125-b, .125+b, (.08, .45, .22)) for a, b in ((.07, .023), (.023, .07))]; tube(s, [(x-.06, .15, .25), (x-.05, .15, .29), (x+.05, .15, .29), (x+.06, .15, .25)], .009, RUB, 6)
def flares(s, w, d, h, k):
    for i in range(12): x = (i+.5)*w/12; can(s, x, .10, 0, .27, .034, SAFE, 10, True); can(s, x, .10, .27, .31, .036, BLK, 10, True); cyl(s, (x, .10, .10), (x, .10, .18), .035, None, 10, PAINT, PAPER, False)
def plinth(s, col):
    x, y = 6.65, WALL_Y+.52; cbox(col, (x-.44, WALL_Y, 0), (x+.44, y+.42, .95)); cyl(s, (x, y, 0), (x, y, .86), .40, .36, 28, PAINT, NAVY); cyl(s, (x, y, .86), (x, y, .90), .42, None, 28, PAINT, SAFE); cyl(s, (x, y, .90), (x, y, 1.10), .018, None, 10, PAINT, STEEL); s.mat(M.Translation((x, y+.374, .55))); label(s, (0, .012, 0), F_N, .50, 'POD, SHRUNK', PAPER, BLK, .045); s.mat(M())
    o = W(x, 1.98, 0); box(s, o+NORTH*.012, (1.02, .024, 1.10), PAINT, WHT, .004); box(s, o+NORTH*.026, (.96, .004, 1.04), PAINT, NAVY); [text(s, t, z_, o+V((0, .0295, z)), F_N, UP, PAINT, c, r) for t, z_, z, c, r in (('NO PUSHING', .115, .38, SAFE, 2), ('THERE IS A SEAT', .066, .23, WHT, 1), ('FOR EVERYONE', .066, .13, WHT, 1), ('WE COUNTED TWICE', .058, -.24, MUST, 1), ('THE NUMBERS DID NOT MATCH', .036, -.35, WHT, 1))]
    [disc(s, o+V((.30-i*.12, .0295, -.03)), F_N, UP, .035, PAINT, (SAFE, MUST, TEAL_)[i % 3], 14) or box(s, o+V((.30-i*.12, .029, -.115)), (.075, .002, .09), PAINT, (SAFE, MUST, TEAL_)[i % 3]) for i in range(6)]
def air(s, col):
    a, b = 7.55, 9.25; cbox(col, (a, WALL_Y, 0), (b, WALL_Y+.42, 1.35)); box(s, ((a+b)/2, WALL_Y+.21, .05), (b-a, .42, .10), PAINT, GRAPH); [box(s, ((a+b)/2, WALL_Y+.36, z), (b-a, .03, .06), PAINT, SAFE) for z in (.50, 1.05)]
    for i in range(6): x = a+.15+i*.28; c = (WHT, WHT, SKY_)[i % 3]; cyl(s, (x, WALL_Y+.20, .10), (x, WALL_Y+.20, 1.12), .105, None, 18, PAINT, c); cyl(s, (x, WALL_Y+.20, 1.12), (x, WALL_Y+.20, 1.22), .105, .035, 18, PAINT, c); cyl(s, (x, WALL_Y+.20, 1.22), (x, WALL_Y+.20, 1.32), .022, None, 8, PAINT, BRASS); cyl(s, (x-.04, WALL_Y+.20, 1.29), (x+.04, WALL_Y+.20, 1.29), .022, None, 10, PAINT, BRICK)
    label(s, W(8.4, 2.36, .001), F_N, .9, 'SPARE AIR', TEAL_, WHT, .085); display(s, 'muster', (8.4, WALL_Y, 1.90), F_N, UP, .62, .62, 6, .025)
def ends(s):
    for k in (-1, 1):
        x = k*(HX-.05); F_ = F_W if k > 0 else F_E; n = V((-k, 0, 0)); o = V((x, -.95, 1.80))+n*.05; torus_ = [(.30, 0)]; stores.torus(s, o, F_, UP, .27, .075, WHT, 28, 10); [stores.torus and box(s, o+(V(F_)*math.cos(t)+UP*math.sin(t))*.27, (.16, .11, .165), CLOTH, SAFE, .02) for t in (0, math.pi/2, math.pi, 3*math.pi/2)]; text(s, 'PERIHELION', .085, o+UP*-.47-n*.046, F_, UP, PAINT, NAVY, 1); ring(s, o, F_, UP, .37, .010, CREAM_, 20)

# ================================================================== PARTS THAT MOVE
def beacon(s):
    cyl(s, (0, 0, -.02), (0, 0, .02), .085, None, 18, PAINT, GRAPH); cyl(s, (0, 0, -.16), (0, 0, -.02), .030, None, 10, WHITE, OFF); surf(s, lambda u, v: V((.060*math.cos(math.pi*u), .060*math.sin(math.pi*u), -.02-.15*v)), 8, 1, PAINT, STEEL, True); [box(s, (e*.065, 0, -.095), (.014, .05, .15), RED) for e in (-1, 1)]; cyl(s, (0, 0, -.19), (0, 0, -.17), .080, None, 18, PAINT, GRAPH)
def model(s):
    """little pod with a quarter cut away"""
    n = 24; r, L = .20, .27; a0, a1 = -.2, 4.5
    def tub(rr, flip, c): surf(s, lambda u, v: V((L*(2*v-1), rr*math.cos(lerp(a0, a1, 1-u if flip else u)), rr*math.sin(lerp(a0, a1, 1-u if flip else u)))), n, 6, PAINT, c)
    s.mat(M.Translation((0, 0, .21))); tub(r, False, WHT); tub(r-.012, True, TEAL_)
    for t in (a0, a1): q = lambda x, rr: V((x, rr*math.cos(t), rr*math.sin(t))); P = [q(-L, r), q(L, r), q(L, r-.012), q(-L, r-.012)]; s.face(P, PAINT, SAFE); s.face(P[::-1], PAINT, SAFE)
    for x in (-L, L): s.face([(x, r*math.cos(t), r*math.sin(t)) for t in [lerp(a0, a1, i/n) for i in range(n+1)]][::1 if x > 0 else -1], PAINT, SAFE); s.face([(x-math.copysign(.006, x), (r-.01)*math.cos(t), (r-.01)*math.sin(t)) for t in [lerp(a0, a1, i/n) for i in range(n+1)]][::-1 if x > 0 else 1], PAINT, CREAM_)
    box(s, (0, 0, -.115), (2*L-.02, .30, .010), PAINT, GRAPH); [(box(s, (-.14+i*.13, e*.09, -.070), (.09, .08, .020), CLOTH, SAFE), box(s, (-.14+i*.13, e*.135, -.02), (.09, .018, .10), CLOTH, SAFE), lob(s, (-.14+i*.13, e*.095, .025), (.022, .022, .024), PAINT, MUST, 8, 5), lob(s, (-.14+i*.13, e*.10, -.025), (.025, .020, .038), PAINT, (TEAL_, PLUM, BRICK)[i], 8, 5)) for i in range(3) for e in (-1, 1)]; s.mat(M())
def dice(s):
    for e, L in ((-1, .16), (1, .22)): cyl(s, (0, 0, 0), (e*.045, 0, -L), .003, None, 4, CLOTH, WHT); box(s, (e*.045, 0, -L-.035), (.07, .07, .07), CLOTH, WHT, .012); [disc(s, (e*.045+a, -.0355, -L-.035+b), EAST, UP, .008, PAINT, BLK, 8) for a, b in ((-.018, -.018), (0, 0), (.018, .018))]
def hand(s): box(s, (0, 0, .045), (.005, .002, .150), PAINT, BRICK); cyl(s, (0, -.002, 0), (0, .004, 0), .008, None, 8, PAINT, BRICK)
SPIN = [('Spin_Y_30_Beacon1', beacon, (-6.2, -.95, 3.10)), ('Spin_Y_30_Beacon2', beacon, (6.2, -.95, 3.10)), ('Spin_Y_4_Model', model, (6.65, WALL_Y+.52, 1.09)), ('Swing_Z_14_16_Dice', dice, (PODX[OPEN]+.30, 2.40, 2.22)), ('Spin_Z_1_SecondHand', hand, (2.75, WALL_Y+.056, 2.42))]

# ================================================================== SETTINGS
def dummy(s, x, y, z, a, t, sit=False, arm=0.):
    """test dummy: stands, or sits with its seat at z"""
    turned(s, x, y, a, z); h = 0 if sit else .86; q = lambda *p: tuple(p); [disc(s, (0, -.1105, h+.33), F_S, UP, .055, PAINT, BLK, 16) if False else None]
    lob(s, (0, 0, h+.10), (.15, .11, .11), PAINT, DUM, 12, 7); lob(s, (0, 0, h+.34), (.17, .11, .22), PAINT, DUM, 14, 9); cyl(s, (0, 0, h+.52), (0, 0, h+.62), .042, None, 10, PAINT, RUB); lob(s, (0, -.01, h+.72), (.092, .105, .125), PAINT, DUM, 14, 9); [s.face([(0, -.1175, h+.74)]+[(e*.030*math.cos(u), -.1165, h+.74+e*.030*math.sin(u)) for u in [i*math.pi/8 for i in range(5)]], PAINT, BLK) for e in (-1, 1)]
    [lob(s, (e*.185, 0, h+.47), (.050, .050, .050), PAINT, RUB, 9, 6) for e in (-1, 1)]; [limb(s, [(-.19, 0, h+.46), (-.24, -.03, h+.22), (-.20, -.10, h+.02)], .036, DUM, RUB), limb(s, [(.19, 0, h+.46), (.25, -.06, h+.24+.44*arm), (.22, -.12, h+.04+.86*arm)], .036, DUM, RUB)]
    for e in (-1, 1): limb(s, [(e*.08, 0, h+.05), (e*.10, -.36, h+.05), (e*.10, -.38, h-.36)] if sit else [(e*.08, 0, .84), (e*.09, -.02, .46), (e*.09, 0, .08)], .050, DUM, RUB); box(s, (e*.10, (-.43 if sit else -.05), (h-.40) if sit else .04), (.09, .23, .07), PAINT, RUB, .015)
    disc(s, (0, -.1125, h+.35), EAST, UP, .062, PAINT, WHT, 18); text(s, t, .085, (0, -.1135, h+.35), EAST, UP, PAINT, BLK, 1); s.mat(M())
def bucket(s, x, y, c): bell(s, (x, y, 0), (x, y, .26), .10, .14, 18, PAINT, c, shade(c, .5))
def drip(s, p, L, r=.018, c=GOO, mat=None): p = V(p); cyl(s, p, p-UP*L, r*1.5, r*.6, 8, mat or PAINT, c, False); lob(s, p-UP*(L+r*.6), (r*1.1, r*1.1, r*1.6), mat or PAINT, c, 8, 5)
def splat(s, x, y, r, k, z=.006, c=GOO, n=22): R_ = [r*k.uniform(.62, 1.08) for _ in range(n)]; R_ = [(R_[i-1]+2*R_[i]+R_[(i+1) % n])/4 for i in range(n)]; s.face([(x+R_[i]*math.cos(2*math.pi*i/n), y+R_[i]*math.sin(2*math.pi*i/n), z) for i in range(n)], GREEN if False else PAINT, c)
def tape(s, a, b, z=.92, t='KEEP OUT'):
    a, b = V((*a, z)), V((*b, z)); d = (b-a).normalized(); L = (b-a).length; n = d.cross(UP); m = 10; P = [a.lerp(b, i/m)-UP*.10*math.sin(math.pi*i/m) for i in range(m+1)]
    for i, (p, q) in enumerate(zip(P, P[1:])): [s.face([(p-UP*.035+n*o), (q-UP*.035+n*o), (q+UP*.035+n*o), (p+UP*.035+n*o)][::k], PAINT, (YEL, BLK)[i % 2]) for k, o in ((1, .002), (-1, -.002))]
def post(s, x, y): cyl(s, (x, y, 0), (x, y, .03), .15, None, 16, PAINT, BLK); cyl(s, (x, y, .03), (x, y, 1.0), .022, None, 10, PAINT, SAFE); lob(s, (x, y, 1.0), (.034, .034, .034), PAINT, SAFE, 10, 6)
def setting(s, kind):
    k = random.Random('pods'+kind); X = PODX[OPEN]; p3, p4 = PODX[2], PODX[3]
    if kind == 'A':
        [dummy(s, x, y, 0, a, t, False, r) for x, y, a, t, r in ((p3, -.32, math.pi, '7', 0), (p3+.05, -1.0, math.pi-.1, '8', 0), (p3-.70, -1.72, 2.2, '9', 1.))]
        [dummy(s, X+e*.66, y, .915, e*-math.pi/2, t, True, r) for e, y, t, r in ((-1, 1.06, '1', 0), (-1, 2.20, '3', 1.), (1, 1.63, '5', 0))]
        dummy(s, 1.6, 2.52, .52, .15, '12', True)
        [cone(s, x, y) for x, y in ((3.0, .35), (6.2, .35), (-3.0, -.55))]
        # score board on an easel, whistle, clipboard, a megaphone and a cake for whoever wins
        x, y = 1.75, .55; s.mat(M.Translation((x, y, 0)) @ M.Rotation(.35, 4, 'Z')); [cyl(s, (e*.36, 0, 0), (e*.30, .08, 1.75), .016, None, 8, PAINT, CORK) for e in (-1, 1)]; cyl(s, (0, .55, 0), (0, .10, 1.6), .016, None, 8, PAINT, CORK); box(s, (0, .0, 1.22), (.94, .03, .92), PAINT, CORK); box(s, (0, -.018, 1.22), (.88, .006, .86), PAINT, (.035, .10, .075)); [text(s, t, z_, (0, -.0225, 1.22+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('DRILL TIMES', .10, .33, WHT), ('MONDAY   14:20', .080, .17, WHT), ('TUESDAY   14:55', .080, .05, WHT), ('DUMMIES   0:40', .080, -.07, YEL), ('BE MORE LIKE', .070, -.23, WHT), ('THE DUMMIES', .070, -.32, WHT))]; s.mat(M())
        board(s, -.55, 2.62, .52, .3); [cyl(s, (-1.55, 2.60, .60), (-1.27, 2.52, .62), .040, .11, 18, PAINT, SAFE, False), cyl(s, (-1.27, 2.52, .62), (-1.55, 2.60, .60), .105, .036, 18, PAINT, BLK, False), cyl(s, (-1.62, 2.62, .595), (-1.55, 2.60, .60), .045, None, 14, PAINT, WHT)]; cat(s, -2.55, 2.60, .52); cabin.mug(s, .30, 2.62, .52, TEAL_)
    elif kind == 'B':
        # bed across the seats, fairy lights, books, lamp
        y0, y1 = .84, 2.46; box(s, (X-.62, (y0+y1)/2, .965), (.60, y1-y0, .10), CLOTH, WHT, .03); cloth(s, lambda u, v: V((X-.96+.74*u, 1.18+(y1-1.18)*v, 1.035+.02*math.sin(9*u+3*v)*math.sin(5*v)-.26*max(0, u-.80)*4*.9)), 14, 14, PLUM); [cloth(s, lambda u, v: V((X-.90+.62*u, 1.22+.22*q+.12*v, 1.050+.02*math.sin(9*u+3*v)-.0*u)), 6, 2, (MUST, SAFE, TEAL_)[q % 3]) for q in range(5)]; lob(s, (X-.68, .98, 1.08), (.22, .14, .075), CLOTH, CREAM_, 14, 8)
        for e in (-1, 1): P = [V((X+e*(.44+.02*math.sin(i)), .84+i*.18, 2.16-.05*abs(math.sin(i*1.57)))) for i in range(11)]; tube(s, P, .004, BLK, 4); [lob(s, p-UP*.03, (.017, .017, .022), (BAY, WHITE, RED, GREEN)[i % 4], OFF, 7, 5) for i, p in enumerate(P)]
        from office import pile
        pile(s, X+.72, 1.06, .915, 5, k); [slab(s, X+.60, X+.86, 1.50+.0*i, 1.70, .915+i*.035, .947+i*.035, c) for i, c in enumerate((BRICK, TEAL_, MUST, NAVY))]; cabin.mug(s, X+.70, 1.60, 1.057, SAFE); cat(s, X+.70, 2.18, .915); cabin.plant(s, X+.28, 2.68, 1.10, .20, k)
        # doorstep: mat, slippers, letterbox, number, plants
        box(s, (X-.02, .02, .012), (.80, .44, .018), CLOTH, BRICK); text(s, 'HOME', .17, (X-.02, .01, .0225), EAST, NORTH, PAINT, CREAM_, 1); [lob(s, (X+.62+e*.07, .16, .035), (.045, .12, .035), CLOTH, TEAL_, 10, 6) for e in (-1, 1)]; x = X-1.32; cyl(s, (x, .25, 0), (x, .25, 1.0), .024, None, 10, PAINT, CORK); cyl(s, (x, .25, 0), (x, .25, .03), .13, None, 14, PAINT, GRAPH); box(s, (x, .25, 1.10), (.22, .34, .20), PAINT, BRICK, .03); box(s, (x, .078, 1.13), (.14, .008, .022), PAINT, BLK); text(s, 'NO BILLS', .036, (x, .078, 1.07), F_S, UP, PAINT, WHT, 1); box(s, (x+.115, .30, 1.20), (.010, .03, .14), PAINT, YEL)
        for x, y, h in ((X+.86, -.20, .55), (X+1.30, .25, .70)): cyl(s, (x, y, 0), (x, y, .24), .12, .16, 16, PAINT, (SAFE, TEAL_)[x > X+1]); cabin.plant(s, x, y, .22, h, k)
        # washing line between the number boards of pods 3 and 4, deckchairs, radio
        a, b = V((p3-.1, -.62, 2.35)), V((p4+.3, -.62, 2.35)); m = 16; P = [a.lerp(b, i/m)-UP*.16*math.sin(math.pi*i/m) for i in range(m+1)]; tube(s, P, .005, WHT, 4); [cyl(s, q, (q.x, q.y, 3.32), .004, None, 4, PAINT, WHT) for q in (a, b)]
        for i, (t, c) in enumerate(((.10, SAFE), (.24, WHT), (.38, TEAL_), (.52, PLUM), (.66, WHT), (.80, MUST), (.91, SKY_))):
            q = a.lerp(b, t)-UP*.16*math.sin(math.pi*t); w = (.24, .20, .24, .07, .22, .24, .07)[i]
            if w < .1: [extrude(s, [q+V((e*.06-.04, .003, .0)), q+V((e*.06+.04, .003, 0)), q+V((e*.06+.04, .003, -.24)), q+V((e*.06+.10, .003, -.30)), q+V((e*.06+.07, .003, -.34)), q+V((e*.06-.04, .003, -.28))], (0, .02, 0), CLOTH, c) for e in (-1.2, 1.2)]
            else: extrude(s, [q+V(p) for p in ((-w*.55, 0, .01), (w*.55, 0, .01), (w*1.15, 0, -.14), (w*.90, 0, -.24), (w*.62, 0, -.16), (w*.62, 0, -.62), (-w*.62, 0, -.62), (-w*.62, 0, -.16), (-w*.90, 0, -.24), (-w*1.15, 0, -.14))], (0, .022, 0), CLOTH, c)
            [box(s, q+V((e*w*.4, .01, .01)), (.012, .035, .06), PAINT, CORK) for e in (-1, 1)]
        bucket(s, p4+.55, -.62, SKY_); deckchair(s, 1.0, .75, .3); radio(s, -.1, 1.15, 0, .4); box(s, (.25, .95, .20), (.40, .40, .40), PAINT, CORK, .01); cabin.mug(s, .25, .95, .40, BRICK); text(s, 'RATIONS', .06, (.25, .748, .22), F_S, UP, PAINT, BLK, 1); [can(s, -2.6+i*.13, 2.62, .515, .62, .048, (BRICK, MUST, TEAL_)[i], 12, True) for i in range(3)]
    else:
        # pod 4 has been somewhere: soot, claw marks, slime, and an empty egg
        f = PY0-.112; [s.face([(p4+x+r*q*math.cos(t), f0-.0015*i, AX+z+r*q*math.sin(t)) for t, q in [(2*math.pi*j/18, k.uniform(.75, 1.1)) for j in range(18)]], PAINT, shade(SOOT, 1+.4*(i % 3))) for i, (x, z, r, f0) in enumerate(((-.62, .20, .13, PY0-.072), (-.52, -.40, .15, PY0-.072), (.60, .34, .14, PY0-.072), (.50, -.44, .17, PY0-.072), (.12, .30, .10, PY0-.105), (-.22, .20, .12, PY0-.105)))]
        for n_ in range(16): a = k.uniform(.2, 2.94); r = R0+.004; y0, y1 = sorted((k.uniform(.70, 1.3), k.uniform(1.6, 2.7))); w = k.uniform(.03, .10); surf(s, lambda u, v: V((p4+r*math.cos(a+w*(1-abs(2*v-1))*(2*u-1)), lerp(y0, y1, v), AX+r*math.sin(a+w*(1-abs(2*v-1))*(2*u-1)))), 2, 8, PAINT, shade(SOOT, k.uniform(.9, 2.)))
        for q in range(4): x = p4+.16+q*.085; s.face([(x-.012, f-.002, AX+.36-q*.02), (x+.05, f-.002, AX-.02), (x+.13, f-.002, AX-.36), (x+.028, f-.002, AX-.02), (x-.002, f-.002, AX+.37-q*.02)], PAINT, STEEL)
        for q in range(4): a = 1.0+q*.10; r = R0+.007; surf(s, lambda u, v: V((p4+r*math.cos(a+.25*v+.012*(2*u-1)*(1-abs(2*v-1))), 1.0+.9*v, AX+r*math.sin(a+.25*v+.012*(2*u-1)*(1-abs(2*v-1))))), 1, 8, PAINT, STEEL)
        for a in (.55, .9, 1.3, 1.75, 2.1, 2.45, 2.75): p = V((p4+1.10*math.cos(a), PY0-.03, AX+1.10*math.sin(a))); drip(s, p, k.uniform(.12, .5), .020)
        for x, L in ((-.5, .45), (-.3, .3), (.05, .6), (.3, .35), (.48, .5)): drip(s, (p4+x, .10, 2.55), L*.6, .014)
        splat(s, p4+.1, .05, .62, k); splat(s, p4-.75, -.45, .24, k, .0065); splat(s, p4+.60, -.60, .20, k, .0065); egg(s, p4+.62, -.42, 0, .6, .15)
        # footprints, three toes, heading for pod 2
        P = [V((p4-.55, -.55, 0)), V((p3+.3, -.95, 0)), V((1.6, -.75, 0)), V((-1.2, .35, 0)), V((-3.0, -.25, 0)), V((X+.1, -.10, 0))]; L = [(a.lerp(b, i/n), (b-a).normalized()) for a, b in zip(P, P[1:]) for n in [max(1, round((b-a).length/.36))] for i in range(n)]
        for i, (p, d) in enumerate(L):
            e = d.cross(UP)*(.12 if i % 2 else -.12); g = shade(GOO, 1-.45*i/len(L)); c = p+e+UP*.0068; sd = d.cross(UP); s.face([c+d*.055*math.cos(t)-sd*.045*math.sin(t) for t in [q*math.pi/5 for q in range(10)]], PAINT, g); [s.face([c+(d*math.cos(t)+sd*math.sin(t))*.045-(sd*math.cos(t)-d*math.sin(t))*.016, c+(d*math.cos(t)+sd*math.sin(t))*.14, c+(d*math.cos(t)+sd*math.sin(t))*.045+(sd*math.cos(t)-d*math.sin(t))*.016][::-1], PAINT, g) for t in (-.6, 0, .6)]
        # whoever it is likes the biscuits: eyes in the dark under seat 5, crumbs
        [stores.disc(s, (X+.525, 1.52+q*.09, .66), F_W, UP, .028, GREEN, OFF, 14) or disc(s, (X+.523, 1.52+q*.09, .66), F_W, UP*1., .009, PAINT, BLK, 8) for q in (0, 1)]; [box(s, (X+k.uniform(-.35, .35), k.uniform(.9, 2.3), F0+.008), (.03, .025, .010), PAINT, (.70, .44, .16)) for _ in range(26)]; carton_ = [slab(s, X-.30, X+.02, 1.9, 2.2, F0, F0+.20, CORK)]; text(s, 'BISCUITS', .055, (X-.14, 1.898, F0+.11), F_S, UP, PAINT, BLK, 1)
        post_ = [(p4-1.55, -1.05), (p4-.10, -1.35), (p4+1.35, -1.05)]; [post(s, *p) for p in post_]; [tape(s, a, b) for a, b in zip(post_, post_[1:])]; tape(s, post_[0], (p4-1.55, .55)); label(s, (p4-.85, -1.225, .62), V((1.45, -.30, 0)).normalized(), .62, 'IT WAS EMPTY', WHT, BRICK, .062)
        bucket(s, p4-1.95, -1.55, YEL); cyl(s, (p4-1.95, -1.50, .05), (p4-2.15, WALL_Y+.52, 1.45), .014, None, 8, PAINT, CORK); s.mat(M.Translation((-.25, .95, 0)) @ M.Rotation(-.5, 4, 'Z')); box(s, (0, 0, .19), (.62, .40, .38), PAINT, NAVY, .02); box(s, (0, -.205, .22), (.40, .012, .20), PAINT, SAFE); text(s, 'NET', .15, (0, -.2125, .22), F_S, UP, PAINT, WHT, 1); ring(s, (.05, .02, .56), EAST, V((0, .5, .87)), .24, .012, STEEL, 20); [tube(s, [V((.05, .02, .56))+EAST*.235*math.cos(t)+V((0, .5, .87))*.235*math.sin(t), V((.05, .16, .43))], .004, WHT, 4) for t in [i*math.pi/5 for i in range(10)]]; cyl(s, (.29, .02, .56), (.95, -.05, .02), .013, None, 8, PAINT, CORK); s.mat(M()); cat(s, .85, 2.60, .52); board(s, -.6, 2.60, .52, .2)
LAMPS = [((-6.6, -1.3, 2.75), 1.0, 8, 'n'), ((-2.3, -.6, 2.75), .9, 8, 'w'), ((2.3, -.6, 2.75), .9, 8, 'w'), ((6.6, -1.3, 2.75), 1.0, 8, 'n'), ((PODX[OPEN], 1.7, 2.0), .28, 2.6, 'w'), ((0, 1.9, 2.6), .45, 5, 'w')]
VIEWS = {'door': ((.2, -2.5, 1.7), (-4.4, 1.2, 1.2), 13, 0), 'right': ((-.2, -2.4, 1.7), (5.2, .9, 1.2), 13, 0), 'pod': ((-4.7, -1.55, 1.7), (-4.7, 1.8, 1.25), 14, 0), 'inside': ((-4.7, .95, 2.05), (-4.7, 2.6, 1.40), 11, 1), 'wall': ((-2.6, .7, 1.7), (-5.8, -2.9, 1.35), 13, 0), 'wall2': ((4.3, -.1, 1.7), (6.0, -2.9, 1.4), 12, 0), 'suits': ((-7.6, -.6, 1.6), (-8.3, -2.9, 1.25), 14, 0), 'home': ((-3.2, -1.7, 1.7), (-4.8, 1.0, 1.0), 14, 1), 'line': ((2.6, -1.9, 1.7), (6.6, .4, 1.4), 14, 1), 'back': ((4.6, -2.1, 1.7), (7.9, .5, 1.1), 14, 2), 'tracks': ((2.4, -1.6, 1.7), (-3.8, .5, .7), 13, 2)}
