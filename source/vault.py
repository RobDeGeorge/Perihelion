"""Vault: a round strongroom door with turning bars and gears, a wall of small lockers, a cage of things worth keeping, a counter and the last few treasures of Earth.
Room space as in coreroom.py, 9.3 x 6 m. Settings: A shut and signed for, B open with its insides showing, C poker night, stakes in washers."""
from coreroom import *
HX, HY = 4.65, 3.; WALL_Y = -HY+.06; Y1 = HY-.08
BURG = (.27, .055, .07); FOREST = (.07, .17, .12); GOLD = (.80, .52, .12); STONE = (.55, .50, .42); IRON = (.23, .25, .27); FELT = (.05, .25, .15)
COLOUR = {'w': [1, .82, .56], 'c': [.86, .93, 1], 'g': [1, .72, .32]}
DX, DZ, DR = -1.75, 1.42, .98; DY = Y1-.34; HINGE = (DX-DR-.16, DY-.10)                                # the round door
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, HY, STONE, BURG, BRASS, (FLOOR, (.70, .62, .55)), SKIN, ((.42, .37, .31), BURG, IRON), ((1.55, .10, COPPER), (-1.62, .06, BRASS)))
    frame(s, col); boxes(s, col); cage(s, col); counter(s, col); relics(s, col); rug(s)
def rug(s):
    x0, y0, x1, y1 = -3.6, -1.5, .7, 1.2
    for i, (e, c) in enumerate(((0, BURG), (.10, GOLD), (.14, BURG), (.32, FOREST), (.36, (.40, .10, .08)))): quad(s, x0+e, y0+e, x1-e, y1-e, .006+i*.0015, CLOTH, c)
    for x, y in ((-2.8, -.15), (-1.45, -.15), (-.1, -.15)): s.face([(x, y-.5, .0145), (x+.35, y, .0145), (x, y+.5, .0145), (x-.35, y, .0145)], CLOTH, GOLD); s.face([(x, y-.38, .016), (x+.26, y, .016), (x, y+.38, .016), (x-.26, y, .016)], CLOTH, BURG)
    for x in (x0, x1): [box(s, (x+(-.03 if x == x0 else .03), y0+(i+.5)*(y1-y0)/36, .006), (.06, .02, .006), CLOTH, IVORY) for i in range(36)]
def frame(s, col):
    """back wall thickened into a steel bulkhead with a round hole; the door itself is in the settings"""
    a, b = -3.45, -.05; f = DY; cbox(col, (a, f, 0), (b, Y1, 3.)); n = 40; q = [(DX+DR*math.cos(2*math.pi*i/n), DZ+DR*math.sin(2*math.pi*i/n)) for i in range(n+1)]
    def edge(t): c_, s_ = math.cos(t), math.sin(t); k = min((b-DX if c_ > 0 else DX-a)/max(1e-6, abs(c_)), (CEIL-DZ if s_ > 0 else DZ)/max(1e-6, abs(s_))); return DX+k*c_, DZ+k*s_
    for i in range(n):
        t, u = 2*math.pi*i/n, 2*math.pi*(i+1)/n; p, r = edge(t), edge(u); pts = [q[i], p]
        for cx, cz in ((b, CEIL), (a, CEIL), (a, 0), (b, 0)):
            w = math.atan2(cz-DZ, cx-DX) % (2*math.pi); t+1e-9 < w < u-1e-9 and pts.append((cx, cz))
        s.face([(x, f, z) for x, z in pts+[r, q[i+1]]], PAINT, IRON); s.face([(q[i][0], f, q[i][1]), (q[i+1][0], f, q[i+1][1]), (q[i+1][0], Y1-.01, q[i+1][1]), (q[i][0], Y1-.01, q[i][1])], PAINT, STEEL)
    torus(s, (DX, f-.005, DZ), EAST, -UP, DR+.07, .055, BRASS, 48, 8); [s.face([(x, y, z) for y, z in w], PAINT, IRON) for x, w in ((a, ((Y1, 0), (f, 0), (f, CEIL), (Y1, CEIL))), (b, ((f, 0), (Y1, 0), (Y1, CEIL), (f, CEIL))))]
    for t in [2*math.pi*i/16+.2 for i in range(16)]: cyl(s, (DX+(DR+.20)*math.cos(t), f+.001, DZ+(DR+.20)*math.sin(t)), (DX+(DR+.20)*math.cos(t), f-.028, DZ+(DR+.20)*math.sin(t)), .032, .026, 6, PAINT, STEEL)
    text(s, 'STRONGROOM', .17, (DX, f-.003, 2.76), F_S, UP, PAINT, GOLD, 2); [box(s, (HINGE[0]-.02, f-.09, DZ+e*.62), (.20, .20, .34), PAINT, IRON, .02) for e in (-1, 1)]; cyl(s, (HINGE[0], HINGE[1]-.03, DZ-.95), (HINGE[0], HINGE[1]-.03, DZ+.95), .05, None, 16, PAINT, BRASS)
    box(s, (b-.27, f-.012, 2.10), (.44, .024, .56), PAINT, BLK, .005); [box(s, (b-.27+e*.23, f-.05, 2.10), (.03, .10, .60), PAINT, BRASS) for e in (-1, 1)]; [box(s, (b-.27, f-.05, 2.10+e*.29), (.49, .10, .03), PAINT, BRASS) for e in (-1, 1)]; text(s, 'TIME LOCK', .055, (b-.27, f-.003, 2.47), F_S, UP, PAINT, GOLD, 1)     # its gears are moving parts
    keys(s, (b-.24, f, 1.36), F_S, UP, .22, .30, 3, 4, .5); label(s, (b-.24, f, 1.62), F_S, .26, 'CODE', BRASS, BLK, .06); hazard(s, DX-1.0, f-.98, DX+1.0, f-.88)
    # what shows behind the open door: a small lit room of shelves
    s.face([(DX-DR, Y1-.012, DZ-DR), (DX+DR, Y1-.012, DZ-DR), (DX+DR, Y1-.012, DZ+DR), (DX-DR, Y1-.012, DZ+DR)], PAINT, (.05, .045, .04))
def door_(s):
    """hinge line at 0; the disc reaches to +x, its outer face at -y"""
    c = DX-HINGE[0]; o = V((c, 0, 0)); cyl(s, o+NORTH*.10, o+NORTH*.42, DR-.05, DR-.10, 48, PAINT, STEEL); cyl(s, o-NORTH*.02, o+NORTH*.10, DR+.0, DR+.0, 48, PAINT, IRON); torus(s, o-NORTH*.02, EAST, -UP, DR-.05, .035, BRASS, 48, 8); torus(s, o-NORTH*.022, EAST, -UP, DR*.60, .020, BRASS, 40, 6)
    [cyl(s, o+D(t)*DR*.80-NORTH*.02, o+D(t)*DR*.80-NORTH*.05, .036, .028, 8, PAINT, GOLD) for t in [2*math.pi*i/12 for i in range(12)]]; [box(s, (.02+.10, .03, e*.62), (.36, .16, .22), PAINT, IRON, .02) for e in (-1, 1)]
    cyl(s, o-NORTH*.02, o-NORTH*.11, .15, .11, 24, PAINT, BRASS)
    for i in range(3): t = 2*math.pi*i/3+.3; cyl(s, o-NORTH*.13, o+D(t)*.40-NORTH*.13, .020, None, 10, PAINT, STEEL); blob(s, o+D(t)*.42-NORTH*.13, (.042,)*3, PAINT, BLK, 1, 12)
    torus(s, o-NORTH*.13, EAST, -UP, .30, .018, STEEL, 32, 6); disc(s, o+V((.42, -.024, .42)), EAST, UP, .10, PAINT, BLK, 24); [box(s, o+V((.42, -.026, .42))+D(2*math.pi*i/20)*.085, (.006, .003, .006), PAINT, WHT) for i in range(20)]; cyl(s, o+V((.42, -.02, .42)), o+V((.42, -.06, .42)), .045, .038, 18, PAINT, STEEL)
    # inside face: bolts and gears
    b = o+NORTH*.42
    for i in range(12): t = 2*math.pi*i/12; cyl(s, b+D(t)*.52+NORTH*.03, b+D(t)*(DR-.02)+NORTH*.03-NORTH*.10, .040, None, 12, PAINT, BRASS); box(s, b+D(t)*.60+NORTH*.03, (.10, .06, .10), PAINT, IRON, .01)
    torus(s, b+NORTH*.03, EAST, UP, .46, .03, STEEL, 36, 6)
D = lambda t: V((math.cos(t), 0, math.sin(t)))
def gear(r, n, c):
    def f(s): cyl(s, (0, 0, 0), (0, .05, 0), r, None, 24, PAINT, c); [obox(s, D(2*math.pi*i/n)*(r-.004)+V((0, .025, 0)), NORTH, D(2*math.pi*i/n+math.pi/2), D(2*math.pi*i/n), .024, r*2.0/n, r*.16, PAINT, c, .006) for i in range(n)]; cyl(s, (0, .05, 0), (0, .09, 0), r*.3, None, 12, PAINT, STEEL); [cyl(s, D(2*math.pi*i/5)*r*.62+V((0, .0505, 0)), D(2*math.pi*i/5)*r*.62+V((0, .053, 0)), r*.16, None, 12, PAINT, BLK) for i in range(5)]
    return f
OPEN = 1.95                                                                      # how far it stands open in setting B, radians
_c = DX-HINGE[0]
def boxes(s, col):
    """starboard back wall: 91 small steel lockers"""
    a, w, n, z0, q = .45, .30, 13, .30, .30; cbox(col, (a-.05, Y1-.42, 0), (a+n*w+.05, Y1, 2.5)); box(s, (a+n*w/2, Y1-.21, 1.36), (n*w+.10, .40, 2.24), PAINT, IRON, .01); box(s, (a+n*w/2, Y1-.21, .12), (n*w+.10, .42, .24), PAINT, BURG); box(s, (a+n*w/2, Y1-.23, 2.52), (n*w+.14, .48, .08), PAINT, BRASS, .015); y = Y1-.412
    for i in range(n):
        for j in range(7):
            if (i, j) in ((4, 3), (9, 5)): x, z = a+(i+.5)*w, z0+(j+.5)*q; box(s, (x, y-.001, z), (w-.03, .004, q-.03), PAINT, BLK); box(s, (x-w/2+.02, y-.13, z), (.012, .26, q-.03), PAINT, BRASS); continue
            x, z = a+(i+.5)*w, z0+(j+.5)*q; box(s, (x, y-.008, z), (w-.02, .018, q-.02), PAINT, shade(STEEL_G, .9+.06*((i*5+j*3) % 4)), .005); cyl(s, (x+.07, y-.017, z-.03), (x+.07, y-.030, z-.03), .022, None, 10, PAINT, BRASS); box(s, (x+.07, y-.031, z-.03), (.005, .003, .022), PAINT, BLK); text(s, f'{i*7+j+1:02d}', .052, (x-.05, y-.0185, z+.05), F_S, UP, PAINT, BLK, 1)
STEEL_G = (.42, .45, .45)
def bar(s, x, y, z, a=0.):
    old = s.M; s.mat(old @ T(x, y, a, z)); w, d, h = .20, .075, .045; P = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0)]; Q = [(p*.86, q*.74, h) for p, q, _ in P]; s.face(Q, PAINT, GOLD); [s.face([P[i], P[(i+1) % 4], Q[(i+1) % 4], Q[i]], PAINT, shade(GOLD, (1, .85, 1, .85)[i])) for i in range(4)]; s.mat(old)
def cage(s, col):
    """starboard end: a barred bay of racks"""
    x0 = 3.15; y0, y1 = -2.0, 1.95; g = (-.25, .75)
    for a, b in ((y0, g[0]), (g[1], y1)): cbox(col, (x0-.04, a, 0), (x0+.04, b, 2.95)); [cyl(s, (x0, a+(i+.5)*(b-a)/round((b-a)/.14), .1), (x0, a+(i+.5)*(b-a)/round((b-a)/.14), 2.94), .011, None, 6, PAINT, STEEL, False) for i in range(round((b-a)/.14))]
    for z, h in ((.05, .10), (1.05, .06), (2.18, .06), (2.96, .08)): [box(s, (x0, (a+b)/2, z), (.07, b-a, h), PAINT, IRON) for a, b in ((y0, g[0]), (g[1], y1))]
    box(s, (x0, .25, 2.18), (.07, 1.0, .06), PAINT, IRON); box(s, (x0, .25, 2.96), (.07, 1.0, .08), PAINT, IRON); [cyl(s, (x0, g[0]+(i+.5)*1/7, 2.2), (x0, g[0]+(i+.5)*1/7, 2.94), .011, None, 6, PAINT, STEEL, False) for i in range(7)]; [box(s, (x0, y, 1.5), (.09, .07, 3.), PAINT, BRASS) for y in (y0, *g, y1)]; box(s, ((x0+HX)/2, y0, 1.48), (HX-x0, .04, 2.96), PAINT, IRON); cbox(col, (x0, y0-.03, 0), (HX, y0+.03, 2.95))
    # its gate stands open against the bars
    A = T(x0-.05, g[1]+.02, math.pi/2+.12); s.mat(A); [cyl(s, (.06+i*.14, 0, .1), (.06+i*.14, 0, 2.12), .011, None, 6, PAINT, STEEL, False) for i in range(7)]; [box(s, (.48, 0, z), (.98, .05, .06), PAINT, BRASS) for z in (.10, 1.1, 2.12)]; box(s, (.90, 0, 1.1), (.16, .10, .20), PAINT, IRON, .01); s.mat(M())
    k = random.Random(6); shelf(s, col, side('E', .0, HX, HY), 3, (.12, .62, 1.12, 1.62), .50, IRON, WALNUT, ((None, None, None), (on(stores.crates, (BURG, FOREST), 3), None, on(stores.crates, (FOREST,), 3)), (None, on(stores.crates, (BURG, GOLD), 4), None), (on(stores.rolls, (IVORY, STONE)), on(stores.crates, (IRON,), 2), on(stores.rolls, (IVORY, BURG)))), k, 1.2, 2.2)
    X = HX-.30
    for e, z, rows, y in ((0, .12, 5, .60), (1, .62, 4, 0.), (2, 1.12, 3, .62)): [bar(s, X, y+(i-(rows-1-j)/2)*.10-.0, z+.001+j*.046, 0.) for j in range(rows) for i in range(rows-j)]
    box(s, (X, -.58, .27), (.34, .72, .30), PAINT, WALNUT, .01); text(s, 'CHARTS', .09, (X-.172, -.58, .27), F_W, UP, PAINT, GOLD, 1); box(s, (X, -.60, 1.26), (.30, .60, .28), PAINT, FOREST, .012); box(s, (X-.152, -.60, 1.30), (.01, .10, .08), PAINT, BRASS); label(s, (X-.151, 0, .50), F_W, .40, 'BULLION', BRASS, BLK, .06)
def counter(s, col):
    """port side: a clerk's counter with a ledger, scales and a lamp"""
    x0, x1, y0, y1 = -4.55, -3.85, -1.75, .55; cbox(col, (x0, y0, 0), (x1, y1, 1.0)); box(s, ((x0+x1)/2, (y0+y1)/2, .48), (x1-x0-.06, y1-y0-.06, .96), PAINT, WALNUT); box(s, ((x0+x1)/2, (y0+y1)/2, .985), (x1-x0+.05, y1-y0+.05, .05), PAINT, shade(WALNUT, 1.6), .012); [box(s, (x1-.028, y0+.40+i*.50, .50), (.02, .42, .72), PAINT, shade(WALNUT, 1.5), .008) for i in range(4)]; [box(s, (x1-.012, y0+.40+i*.50, .50), (.012, .30, .58), PAINT, BURG, .004) for i in range(4)]
    x = -4.2; A = lambda q, *_: scales(q); s.mat(T(x, -1.25, .5, 1.01)); scales(s); s.mat(T(x+.05, -.45, -math.pi/2, 1.01)); box(s, (0, 0, .012), (.56, .40, .024), PAINT, BURG); [extrude(s, [(e*.01, -.18, .024), (e*.26, -.18, .024), (e*.26, -.18, .036), (e*.12, -.18, .052), (e*.01, -.18, .044)], (0, .36, 0), PAINT, PAPER) for e in (-1, 1)]; [box(s, (e*.15, .13-i*.035, .0475-.0), (.18, .005, .002), PAINT, GRAPH) for e in (-1, 1) for i in range(8)]; s.mat(M())
    y = .22; cyl(s, (x, y, 1.01), (x, y, 1.035), .09, None, 20, PAINT, BRASS); cyl(s, (x, y, 1.035), (x, y, 1.33), .012, None, 8, PAINT, BRASS); extrude(s, [(x-.08, y-.15, 1.31), (x+.08, y-.15, 1.31), (x+.05, y-.13, 1.41), (x-.05, y-.13, 1.41)], (0, .30, 0), PAINT, FOREST); box(s, (x, y, 1.312), (.12, .26, .012), BAY)
    display(s, 'cards', (-HX+.05, -.60, 1.95), F_E, UP, 1.10, .55, 7); display(s, 'seen', (1.45, WALL_Y, 1.72), F_N, UP, .62, .62, 5); wall_clock(s, -1.05, HY, 2.40, 'NOT YOURS', 3, 40)
    s.mat(side('S', 2.35, HX, HY)); box(s, (0, -.012, 1.85), (.62, .022, .92), PAINT, BRASS); box(s, (0, -.017, 1.85), (.56, .022, .86), PAINT, BURG); [text(s, t, q, (0, -.0295, z), EAST, UP, PAINT, GOLD, 1) for t, q, z in (('ONE IN.', .095, 2.14), ('ONE OUT.', .095, 1.99), ('EVERYTHING', .068, 1.82), ('SIGNED FOR.', .068, 1.71), ('YES, YOU TOO,', .048, 1.56), ('CAPTAIN.', .048, 1.49))]; s.mat(M())
def scales(s):
    cyl(s, (0, 0, 0), (0, 0, .03), .13, .11, 24, PAINT, BRASS); cyl(s, (0, 0, .03), (0, 0, .42), .014, .010, 10, PAINT, BRASS); blob(s, (0, 0, .43), (.022,)*3, PAINT, GOLD, 1, 10); cyl(s, (-.22, 0, .40), (.22, 0, .37), .008, None, 8, PAINT, BRASS)
    for e, z in ((-1, .40), (1, .37)): [cyl(s, (e*.22, 0, z), (e*.22+.07*math.cos(t), .07*math.sin(t), z-.25), .002, None, 4, PAINT, BRASS, False) for t in (0, 2.09, 4.19)]; cyl(s, (e*.22, 0, z-.262), (e*.22, 0, z-.25), .055, .085, 18, PAINT, BRASS)
    [bar(s, .22, 0, .118, .4)]; [cyl(s, (-.22+(i-1)*.04, 0, .137), (-.22+(i-1)*.04, 0, .137+.03+.02*i), .016, None, 10, PAINT, STEEL) for i in range(3)]
def relics(s, col):
    """by the corridor wall, starboard of the door: glass cases with what the first crew brought from Earth"""
    for i, x in enumerate((1.30, 2.20, 3.10)):
        y = WALL_Y+.34; cbox(col, (x-.30, WALL_Y+.04, 0), (x+.30, y+.30, 1.55)); box(s, (x, y, .43), (.56, .56, .86), PAINT, WALNUT, .015); box(s, (x, y, .875), (.62, .62, .04), PAINT, BRASS, .01); box(s, (x, y, .897), (.50, .50, .006), CLOTH, BURG)
        [box(s, (x+e*.265, y+f*.265, 1.20), (.018, .018, .62), PAINT, BRASS) for e in (-1, 1) for f in (-1, 1)]; box(s, (x, y, 1.52), (.56, .56, .025), PAINT, BRASS, .006); [s.face(q, GLASS, OFF) for q in ([(x-.26, y+.262, .9), (x+.26, y+.262, .9), (x+.26, y+.262, 1.5), (x-.26, y+.262, 1.5)][::-1], [(x-.262, y-.26, .9), (x-.262, y+.26, .9), (x-.262, y+.26, 1.5), (x-.262, y-.26, 1.5)][::-1], [(x+.262, y-.26, .9), (x+.262, y+.26, .9), (x+.262, y+.26, 1.5), (x+.262, y-.26, 1.5)])]; box(s, (x, y, 1.503), (.30, .30, .006), BAY)
        text(s, ('LAST ACORN', 'SEA WATER', 'A BRICK')[i], .062, (x, y+.283, .62), F_N, UP, PAINT, GOLD, 1)
        if i == 0: cyl(s, (x, y, .9), (x, y, .98), .07, .05, 16, PAINT, BRASS); lob(s, (x, y, 1.07), (.050, .050, .080), PAINT, (.55, .33, .10), 14, 8); lob(s, (x, y, 1.13), (.060, .060, .036), PAINT, (.24, .15, .07), 14, 6); cyl(s, (x, y, 1.16), (x, y, 1.20), .008, .006, 6, PAINT, (.24, .15, .07))
        elif i == 1: cyl(s, (x, y, .9), (x, y, 1.16), .10, None, 22, PAINT, (.10, .34, .42)); cyl(s, (x, y, .9), (x, y, 1.26), .115, None, 24, GLASS, OFF, False); cyl(s, (x, y, 1.26), (x, y, 1.32), .10, .085, 20, PAINT, (.50, .32, .16)); lob(s, (x+.03, y+.02, .93), (.04, .03, .02), PAINT, IVORY, 8, 5)
        else: s.mat(T(x, y, .3, .9)); box(s, (0, 0, .05), (.24, .12, .08), PAINT, (.55, .17, .09), .006); text(s, 'HOME', .06, (0, .061, .05), WEST, UP, PAINT, (.35, .10, .06), 1); s.mat(M())
def setting(s, kind):
    k = random.Random(ord(kind))
    if kind != 'B': s.mat(M.Translation((*HINGE, DZ))); door_(s); s.mat(M())
    if kind == 'A':
        cyl(s, (-3.95, -.9, 1.01), (-3.95, -.9, 1.03), .05, None, 14, PAINT, STEEL); stores.duck(s, -4.0, -1.62, 1.01, -1.4); s.mat(M()); mugs(s, [(-4.35, -.05, 1.01)], (BURG,)); note(s, T(-.30, DY, 0, .85), ('TIME LOCK', 'OPENS', '0800'), PAPER, .32, .26)
    elif kind == 'B':
        s.mat(M.Translation((*HINGE, DZ)) @ M.Rotation(-OPEN, 4, 'Z')); door_(s); s.mat(M.Translation((*HINGE, DZ)) @ M.Rotation(-OPEN, 4, 'Z') @ M.Translation((_c-.08, .47, -.03))); gear(.25, 20, BRASS)(s); s.mat(M.Translation((*HINGE, DZ)) @ M.Rotation(-OPEN, 4, 'Z') @ M.Translation((_c+.27, .47, .17))); gear(.13, 11, COPPER)(s); s.mat(M())
        y = Y1-.10
        for z in (.86, 1.24, 1.62, 1.98): w = math.sqrt(max(0, (DR-.02)**2-(z-DZ)**2)); box(s, (DX, y, z-.012), (2*w, .20, .024), PAINT, BRASS)
        [bar(s, DX+(i-(4-j)/2)*.23, y, .872+j*.046, 0) for j in range(4) for i in range(5-j)]; [box(s, (DX-.68+i*.115, y, 1.24+h/2), (.09, .16, h), PAINT, c) for i, (h, c) in enumerate(zip((.26, .22, .28, .24, .27, .20, .25, .28, .23, .26, .22, .27), (BURG, FOREST, WALNUT, BURG, IRON, GOLD, FOREST, BURG, WALNUT, FOREST, BURG, IRON)))]
        stores.bear(s, DX-.12, y+.02, 1.62, 0); s.mat(M()); [cyl(s, (DX+.32+i*.13, y, 1.62), (DX+.32+i*.13, y, 1.80), .045, None, 12, PAINT, c) for i, c in enumerate((GOLD, STEEL))]; box(s, (DX-.45, y, 1.70), (.30, .15, .16), PAINT, WALNUT, .01); box(s, (DX, y, 2.05), (.5, .14, .12), PAINT, IVORY, .01); box(s, (DX, Y1-.08, 2.30), (.5, .08, .03), BAY)
        note(s, T(-.30, DY, 0, .85), ('BACK IN', '5 MIN'), PAPER, .32, .26)
    else:
        x, y = -1.35, -.35; cyl(s, (x, y, 0), (x, y, .05), .32, .28, 20, PAINT, WALNUT); cyl(s, (x, y, .05), (x, y, .70), .07, None, 14, PAINT, WALNUT); cyl(s, (x, y, .70), (x, y, .75), .66, None, 36, PAINT, WALNUT); cyl(s, (x, y, .75), (x, y, .753), .60, None, 36, CLOTH, FELT)
        for i in range(5):
            t = 2*math.pi*i/5+.3; c = V((x, y, 0))+D2(t)*.95; stool(s, None, c.x, c.y, k.uniform(0, 1), (BURG, FOREST)[i % 2]) if False else (cyl(s, (c.x, c.y, 0), (c.x, c.y, .03), .18, .16, 18, PAINT, IRON), cyl(s, (c.x, c.y, .03), (c.x, c.y, .44), .03, None, 10, PAINT, STEEL), blob(s, (c.x, c.y, .47), (.19, .19, .045), CLOTH, (BURG, FOREST)[i % 2], .8, 16))
            s.mat(T(x, y, t-math.pi/2, .754)); [(box(s, ((q-2)*.050, .46+abs(q-2)*-.006, .002+q*.0012), (.062, .088, .001), PAINT, (WHT, BURG)[i != 2]), i == 2 and text(s, 'AAAKQ'[q], .040, ((q-2)*.050-.012, .47, .0032+q*.0012), EAST, NORTH, PAINT, (BLK, HOTR)[q % 2], 1)) for q in range(5)]
            for q in range(3): cyl(s, (-.17+q*.055, .30, 0), (-.17+q*.055, .30, .012*k.randint(2, 8)), .021, None, 12, PAINT, (STEEL, BRASS, COPPER)[q])
            s.mat(M())
        for i in range(34): p = (x+k.gauss(0, .085), y+k.gauss(0, .085), .756+k.uniform(0, .02)); cyl(s, p, (p[0], p[1], p[2]+.005), .021, None, 10, PAINT, k.choice((STEEL, BRASS, COPPER, STEEL)))
        [bar(s, x+.02, y+.17, .756, .3)]; mugs(s, [(x+.42, y-.30, .755), (x-.50, y+.12, .755), (x+.1, y-.52, .755)], (BURG, IVORY, FOREST)); note(s, T(-.30, DY, 0, .85), ('ACORN IS', 'NOT A', 'VALID BET'), PAPER, .32, .30); cabin.cat(s, -4.2, .0, 1.01) if False else None
HOTR = (.62, .05, .05)
SPIN = [('Spin_Z_5_GearLarge', gear(.155, 18, BRASS), (-.36, DY-.075, 2.05)), ('Spin_Z_-9_GearSmall', gear(.080, 10, COPPER), (-.21, DY-.075, 2.235))]
LAMPS = [((-1.8, -.3, 2.6), 1.1, 7, 'w'), ((1.6, .4, 2.7), .9, 6.5, 'w'), ((3.8, .1, 2.6), .7, 4, 'g'), ((2.2, -2.0, 2.4), .5, 4, 'w')]
VIEWS = {'door': ((.2, -2.75, 1.7), (-1.1, 2.4, 1.3), 13, 0), 'right': ((-2.9, .6, 1.7), (3.8, -.4, 1.15), 14, 0), 'open': ((.6, -1.6, 1.65), (-2.3, 2.2, 1.25), 16, 1), 'poker': ((.9, -2.3, 1.75), (-2.2, .5, .75), 15, 2), 'relics': ((1.0, .6, 1.6), (2.4, -2.7, 1.2), 17, 0)}
