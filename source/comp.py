"""Computer room: cabinets full of lights either side of an aisle, at the port end a small bright chamber where the ship's computer (NORA) looks back at you; tape machines and the operator's desk at the other end.
Room space as in mess.py, x from -9.45 to 9.45. Settings: A night shift, B far too hot, C NORA has learned to knit."""
import cabin, stores, pods
from mess import *
from medbay import limb, bottle
from lounge import extrude, book, pillow
from gym import tube, ring
from mach import label, cone, cloth_p, hazard, board, spanner
from stores import lob, can, torus, duck
from office import swivel, sheet
HX = 9.45; WINX = (-.8, .8); WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
XP = -5.30; EYE = (-8.98, 0, 1.62)                                  # chamber wall; middle of the eye
CRM = (.80, .73, .58); BRN = (.16, .065, .028); ORG = (.84, .26, .035); MUS = (.80, .50, .07); CHAR = (.055, .055, .062); GRAPH = (.12, .12, .13); PAPER = (.84, .80, .68); TEALC = (.05, .30, .30); REDC = (.72, .06, .04); WOOD = (.36, .17, .065); SOFT = (.86, .84, .78); SKYC = (.16, .42, .62); RUB = (.04, .04, .045); BRASS = (.52, .35, .11); WOOL = (ORG, MUS, TEALC, CRM, REDC)
COLOUR = {'w': [1, .86, .68], 'o': [1, .62, .30], 'e': [1, .90, .74], 'c': [.55, .85, 1]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z))
RY = .80                                                            # depth of a cabinet
LEFT = [-4.72+.74*i for i in range(5)]; RIGHT = [1.78+.74*i for i in range(4)]; TAPES = [-2.26+.90*i for i in range(6)]

# ================================================================== CABINETS, front towards -y, foot at z 0
def led(s, x, z, m, w=.012, h=.012, y=-.006): s.face([(x-w/2, y, z-h/2), (x+w/2, y, z-h/2), (x+w/2, y, z+h/2), (x-w/2, y, z+h/2)], m, OFF)
def rack(s, col, x, y, a, kind, k, name='', c=CRM):
    """one cabinet: a frame round a dark front of drawers, each with its own lights"""
    m = M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z'); col and cbox(col, (-.36, 0, 0), (.36, RY, 2.24), m); s.mat(m); box(s, (0, RY/2+.02, 1.13), (.71, RY-.06, 2.18), PAINT, CHAR, .01); box(s, (0, RY/2, .05), (.66, RY-.08, .10), PAINT, RUB)
    for e in (-1, 1): box(s, (e*.335, RY/2-.01, 1.15), (.05, RY, 2.12), PAINT, c, .012)
    box(s, (0, RY/2-.01, 2.19), (.732, RY+.022, .10), PAINT, c, .015); box(s, (0, -.004+RY*0, .15), (.62, .03, .09), PAINT, ORG, .006); name and text(s, name, .054, (0, -.0225, 2.19), F_S, UP, PAINT, BRN, 1)
    z = .22
    while z < 2.08:
        h = min({'disc': .21, 'node': .092, 'net': .14}[kind], 2.12-z); t = z+h/2; box(s, (0, .014, t), (.60, .04, h-.012), PAINT, (GRAPH, shade(GRAPH, 1.5))[k.random() < .3])
        if h < .06: break
        if kind == 'node':
            [box(s, (e*.275, -.012, t), (.014, .020, h*.6), PAINT, STEEL) for e in (-1, 1)]; n = k.randint(5, 11); [led(s, -.21+i*.022, t+.014, k.choice((GREEN, GREEN, WHITE, STRIP, EMBER)), .012, .010, -.0075) for i in range(n) if k.random() < .8]; led(s, .13, t, k.choice((STRIP, GREEN, EMBER, FLAME)), .16*k.uniform(.4, 1), .012, -.0075); [box(s, (-.21+i*.05, -.008, t-.018), (.034, .004, .010), PAINT, BLK) for i in range(8)]
        elif kind == 'disc':
            for i in range(6): X = -.225+i*.09; box(s, (X, -.012, t), (.080, .018, h-.04), PAINT, SOFT if (i*3+int(z*9)) % 7 else MUS, .004); box(s, (X, -.024, t-.03), (.05, .010, .014), PAINT, GRAPH); led(s, X-.018, t+.056, k.choice((GREEN, GREEN, STRIP, EMBER)), .014, .014, -.0225)
        else:
            for i in range(12):
                X = -.235+i*.042; box(s, (X, -.008, t+.03), (.030, .006, .026), PAINT, BLK); led(s, X, t+.054, k.choice((GREEN, FLAME, GREEN, WHITE)), .012, .008, -.0075)
                if k.random() < .72: c_ = k.choice((ORG, MUS, SKYC, REDC, TEALC, SOFT)); q = X+k.uniform(-.06, .06); d = k.uniform(.05, .13); tube(s, [(X, -.01, t+.03), (X, -.045, t+.02), (q, -.055, t-d*.5), ((-.29 if X < 0 else .29), -.03, t-d)], .0055, c_, 5)
        z += h
    s.mat(M())
def drive(s, col, x, y, a, i):
    """tape machine: window, two hubs (the reels move), loops of tape, lights"""
    m = M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z'); cbox(col, (-.43, 0, 0), (.43, .74, 2.10), m); s.mat(m); box(s, (0, .38, 1.05), (.86, .72, 2.04), PAINT, CRM, .025); box(s, (0, .38, .05), (.80, .66, .10), PAINT, RUB)
    for q, c in enumerate((BRN, ORG, MUS)): box(s, (0, .016, .78-q*.055), (.862, .012, .045), PAINT, c)
    box(s, (0, .012, 1.44), (.74, .02, 1.08), PAINT, CHAR, .008); [box(s, (e*.38, .004, 1.44), (.035, .035, 1.13), PAINT, STEEL, .006) for e in (-1, 1)]; [box(s, (0, .004, z), (.79, .035, .035), PAINT, STEEL, .006) for z in (.89, 1.99)]
    [disc(s, (e*.185, .001, 1.66), EAST, UP, .175, PAINT, GRAPH, 28) for e in (-1, 1)]; box(s, (0, -.008, 1.20), (.16, .04, .12), PAINT, STEEL, .01); [cyl(s, (e*.12, 0, 1.36), (e*.12, -.045, 1.36), .022, None, 12, PAINT, STEEL) for e in (-1, 1)]
    for e in (-1, 1): box(s, (e*.24, -.001, 1.10), (.15, .006, .36), PAINT, BLK); tube(s, [(e*.33, -.030, 1.62), (e*.145, -.030, 1.36), (e*.18, -.030, 1.22), (e*.185, -.030, 1.05), (e*.24, -.030, .975), (e*.295, -.030, 1.05), (e*.295, -.030, 1.27)], .006, WOOD, 5)
    keys(s, (0, -.001, 1.935), F_S, UP, .52, .05, 9, 1, .6); text(s, f'TAPE {i+1}', .054, (0, .0005, 1.035), F_S, UP, PAINT, CRM, 1); led(s, 0, .96, GREEN if i not in (3, 5) else RED, .12, .03, -.002); text(s, ('SONGS', 'STARS', 'SECRETS', 'SULKING', 'SHOPPING', 'SPARE')[i], .072, (0, .015, .48), F_S, UP, PAINT, BRN, 1); box(s, (0, .014, .30), (.60, .02, .14), PAINT, shade(CRM, .8)); [box(s, (0, .002, .26+.04*q), (.54, .008, .014), PAINT, BRN) for q in range(3)]; s.mat(M())

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, SOFT, BRN, (PAINT, (.40, .39, .37)), SKIN); windows(s, col, HX, WINX, SOFT, CRM, SKIN)
    ceiling(s, HX, 0, [-3.3, 2.0, 6.6], (-2, 0, 2), [-3.6, -.0, 3.4, 7.2], (CRM, WOOD, BRN), (MECH, (.20, .18, .16)), ((-1.90, .06, CRM), (1.90, .06, ORG)), SKIN)
    floor(s); stripes(s); trays(s); k = random.Random(40); K = ('node', 'net', 'disc', 'node', 'node')
    for i, x in enumerate(LEFT): rack(s, col, x, WALL_Y+RY, math.pi, K[i], k, ('LIGHTS', 'DOORS', 'MEMORY', 'AIR', 'LIFTS')[i]); rack(s, col, x, Y1-RY, 0, K[(i+2) % 5], k, ('MEMORY', 'SUMS', 'HARD SUMS', 'GOSSIP', 'TOAST')[i])
    for i, x in enumerate(RIGHT): rack(s, col, x, WALL_Y+RY, math.pi, ('net', 'node', 'disc', 'node')[i], k, ('RADIO', 'MAPS', 'FILMS', 'CAT VIDEOS')[i])
    for i, y in enumerate(TAPES): drive(s, col, HX-.05-.74, y, -math.pi/2, i)
    ends(s); chamber(s, col); nora(s, col); wall_right(s, col); screens_(s, col); desk(s, col); window_seat(s, col); hole(s); clock(s, -.98, 2.62, 'SHIP TIME', 3, 20)
def ends(s):
    """signs and pictures on the bare ends of the cabinets"""
    a, b = LEFT[4]+.366, RIGHT[0]-.366; ys = WALL_Y+RY/2; yw = Y1-RY/2
    def sheet_(x, y, z, f, w, h, lines, c=PAPER):
        d = 1 if x < 0 else -1; box(s, (x+d*.004, y, z), (.008, w, h), PAINT, c, .002); [text(s, t, q, (x+d*.0085, y, z+dz), f, UP, PAINT, k, 1) for t, q, dz, k in lines]
    sheet_(a, ys, 1.38, F_E, .56, .50, (('DAYS SINCE', .060, .17, BRN), ('NORA SULKED', .060, .085, BRN), ('2', .20, -.10, REDC)), MUS)
    sheet_(a, ys, .92, F_E, .50, .18, (('(SHE HEARD YOU)', .042, 0, BRN),))
    sheet_(b, ys, 1.45, F_W, .56, .42, (('DO NOT LEAN', .062, .10, REDC), ('SHE IS', .052, .0, BRN), ('TICKLISH', .066, -.10, BRN)))
    x = a+.004; box(s, (x, yw, 1.35), (.008, .62, .74), PAINT, SKYC, .002); X = x+.0065                      # a child's drawing of the ship and its computer
    f = lambda pts, c, d=0: s.face([(X+d, yw+p, 1.35+q) for p, q in pts], PAINT, c)
    f([(-.24, -.05), (.12, -.10), (.27, .0), (.12, .08), (-.24, .06)], SOFT); f([(-.29, -.06), (-.24, -.05), (-.24, .06), (-.29, .09)], ORG); f([(-.14, .055), (.0, .07), (-.02, .14), (-.13, .14)], CRM); [disc(s, (X+.0008, yw-.17+i*.075, 1.345), NORTH, UP, .020, PAINT, MUS, 12) for i in range(5)]
    disc(s, (X, yw+.18, 1.60), NORTH, UP, .075, PAINT, MUS, 20); disc(s, (X, yw-.17, 1.15), NORTH, UP, .085, PAINT, SOFT, 24); disc(s, (X+.0008, yw-.17, 1.15), NORTH, UP, .055, PAINT, ORG, 20); disc(s, (X+.0016, yw-.17, 1.15), NORTH, UP, .025, PAINT, BLK, 14); text(s, 'ME AND NORA', .042, (X, yw+.09, 1.12), F_E, UP, PAINT, SOFT, 1); text(s, 'AGE 6', .036, (X, yw+.09, 1.05), F_E, UP, PAINT, SOFT, 1)
def floor(s):
    k = random.Random(5); n, m = 24, 10; dx, dy = (HX-.05-XP-.12)/n, (Y1-WALL_Y)/m; x0 = XP+.12
    for i in range(n+1): quad(s, x0+i*dx-.006, WALL_Y, x0+i*dx+.006, Y1, .003, PAINT, (.18, .17, .16))
    for j in range(m+1): y = WALL_Y+j*dy; quad(s, x0, y-.006, HX-.05, y+.006, .003, PAINT, (.18, .17, .16))
    for i in range(n):
        for j in range(m):
            q = k.random(); X, Y = x0+(i+.5)*dx, WALL_Y+(j+.5)*dy
            if j in (2, 7) and i < 9 or q < .05: [disc(s, (X+(a-2)*.095, Y+(b-2)*.095, .0045), EAST, NORTH, .026, PAINT, BLK, 6) for a in range(5) for b in range(5)]       # cold air comes up here
    for y, c in ((-.44, BRN), (-.32, ORG), (-.20, MUS)): e = -y; quad(s, x0, y-.05, 8.1, y+.05, .006, PAINT, c); quad(s, x0, e-.05, 8.1, e+.05, .006, PAINT, c)
def stripes(s):
    """three bands of colour round the walls"""
    for q, c in enumerate((BRN, ORG, MUS)):
        z = 2.52-.085*q
        for a, b in ((XP+.12, -.70), (.70, HX-.05)): box(s, ((a+b)/2, WALL_Y+.008, z), (b-a, .016, .070), PAINT, c)
        for a, b in ((XP+.12, -1.42), (1.42, HX-.05)): box(s, ((a+b)/2, Y1-.008, z), (b-a, .016, .070), PAINT, c)
        box(s, (HX-.058, 0, z), (.016, 5.8, .070), PAINT, c)
    for a, b in ((XP+.12, -.74), (.74, HX-.05)): box(s, ((a+b)/2, WALL_Y+.012, .06), (b-a, .024, .12), PAINT, BRN)
    box(s, ((XP+HX)/2, Y1-.012, .06), (HX-XP-.2, .024, .12), PAINT, BRN)
def trays(s):
    k = random.Random(9); cols = (ORG, MUS, SKYC, REDC, TEALC, SOFT, BLK)
    for y in (-1.62, 1.62):
        a, b = XP+.12, 8.5; [box(s, ((a+b)/2, y+e*.17, 2.72), (b-a, .018, .07), PAINT, STEEL) for e in (-1, 1)]; [box(s, (a+.2+i*.55, y, 2.692), (.05, .34, .012), PAINT, STEEL) for i in range(int((b-a)/.55))]; [cyl(s, (x, y+e*.17, 2.75), (x, y+e*.17, CEIL+.31), .008, None, 6, PAINT, STEEL) for x in (-4.2, -1.4, 1.4, 4.2, 7.0) for e in (-1, 1)]
        for i in range(9): Y = y-.14+i*.035; P = [(a+(b-a)*q/12, Y+k.uniform(-.012, .012), 2.715+.018*(i % 3)+k.uniform(0, .012)) for q in range(13)]; tube(s, P, .013, cols[(i*3) % 7], 6)
        for x in LEFT+(RIGHT if y < 0 else []):
            for q in range(3): X = x-.10+q*.08+k.uniform(-.02, .02); f = -1 if y < 0 else 1; tube(s, [(X, y+f*.10, 2.72), (X, y+f*.26, 2.66), (X+.01, y+f*.52, 2.50), (X+.01, y+f*.62, 2.24)], .012, cols[k.randrange(7)], 6)

def chamber(s, col):
    """wall with a round-topped doorway, and the glowing cells that line the chamber behind it"""
    th = .12; a, b, hz, r = -.72, .72, 1.55, .72; wall(s, col, 'x', XP, th, WALL_Y, Y1, 0, CEIL, [(a, b, 0, hz+r)], SKIN, SOFT); box(s, (XP+th/2, 0, 3.16), (th, 4.2, .33), PAINT, BRN); n = 20; arc = [(r*math.cos(math.pi*i/n), hz+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    for x, f in ((XP, -1), (XP+th, 1)):
        for (y0, z0), (y1, z1) in zip(arc, arc[1:]): q = [(x, y0, z0), (x, y0, hz+r), (x, y1, hz+r), (x, y1, z1)]; s.face(q if (V(q[1])-V(q[0])).cross(V(q[2])-V(q[1])).x*f > 0 else q[::-1], SKIN, SOFT)
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]): s.face([(XP, y0, z0), (XP+th, y0, z0), (XP+th, y1, z1), (XP, y1, z1)], PAINT, SOFT)
    for q, c in enumerate((MUS, ORG, BRN)):                       # rainbow round the door
        R0, R1 = r+.02+q*.10, r+.11+q*.10; x = XP+th+.008
        for i in range(n): t, u = math.pi*i/n, math.pi*(i+1)/n; P = lambda R, w: (x, R*math.cos(w), hz+R*math.sin(w)); s.face([P(R0, t), P(R1, t), P(R1, u), P(R0, u)], PAINT, c)
        for e in (-1, 1): y0, y1 = sorted((e*R0, e*R1)); s.face([(x, y0, 0), (x, y1, 0), (x, y1, hz), (x, y0, hz)], PAINT, c)
    label(s, (XP+th+.001, 0, 2.76), F_E, 1.30, 'NORA IS IN', BRN, MUS, .15); label(s, (XP+th+.001, 1.42, 1.62), F_E, .62, 'KNOCK FIRST', MUS, BRN, .078); label(s, (XP+th+.001, 1.42, 1.47), F_E, .62, '(SHE KNOWS)', PAPER, BRN, .058)
    # cells: soft square lamps in a dark grid, some switched off
    k = random.Random(77); X0, X1 = -HX+.05, XP; box(s, ((X0+X1)/2, WALL_Y+.02, 1.5), (X1-X0, .04, 3.0), PAINT, CRM); box(s, ((X0+X1)/2, Y1-.02, 1.5), (X1-X0, .04, 3.0), PAINT, CRM); box(s, (X0+.02, 0, 1.5), (.04, Y1-WALL_Y, 3.0), PAINT, CRM); p = .225
    def cell(o, u, n_):
        o, u, n_ = V(o), V(u), V(n_); q = k.random(); m, c = (WHITE, OFF) if q < .05 else (BAY, OFF) if q < .27 else (FLAME, OFF) if q < .52 else (EMBER, OFF) if q < .56 else (PAINT, shade(SOFT, .95)) if q < .86 else (PAINT, MUS); h = .083; g = .062; B = [o+u*a*h+UP*b*h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = [o+n_*.035+u*a*g+UP*b*g for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [s.face([B[i], B[(i+1) % 4], T[(i+1) % 4], T[i]], PAINT, BRN) for i in range(4)]; s.face(T, m, c)
    nx = int((X1-X0-.10)/p); ox = (X0+X1)/2-(nx-1)*p/2; [(cell((ox+i*p, WALL_Y+.042, .30+j*p), WEST, NORTH), cell((ox+i*p, Y1-.042, .30+j*p), EAST, SOUTH)) for i in range(nx) for j in range(12)]
    ny = int((Y1-WALL_Y-.2)/p); oy = (Y1+WALL_Y)/2-(ny-1)*p/2; [cell((X0+.042, oy+i*p, .30+j*p), NORTH, EAST) for i in range(ny) for j in range(12) if not (abs(oy+i*p) < .60 and j < 2) and math.hypot(oy+i*p, .30+j*p-EYE[2]) > 1.18]
    quad(s, X0, WALL_Y, X1+.12, Y1, .004, CLOTH, shade(ORG, .55)); [disc(s, (EYE[0]+1.70, 0, .005+.001*i), EAST, NORTH, R, CLOTH, c, 48) for i, (R, c) in enumerate(((1.35, BRN), (1.20, ORG), (.95, MUS), (.70, CRM)))]
def nora(s, col):
    """the socket; eyeball and ring of lights move"""
    x, y, z = EYE; X = -HX+.09; cbox(col, (-HX, -1.1, 0), (-HX+.55, 1.1, 2.9)); n = 56; c = V((X, 0, z)); T = [2*math.pi*i/n for i in range(n+1)]; P = lambda r, t, d: (X+d, r*math.cos(t), z+r*math.sin(t))
    prof = [(1.16, 0, CRM), (1.12, .10, CRM), (1.00, .15, ORG), (.92, .15, BRN), (.86, .10, CHAR), (.72, .06, CHAR), (.66, .20, CRM), (.60, .20, CRM), (.56, .05, CHAR)]
    for (r0, d0, _), (r1, d1, c_) in zip(prof, prof[1:]): [s.face([P(r1, t, d1), P(r0, t, d0), P(r0, u, d0), P(r1, u, d1)], PAINT, c_) for t, u in zip(T, T[1:])]
    disc(s, (X+.05, 0, z), NORTH, UP, .56, PAINT, CHAR, 40); [cyl(s, (X+.14, 1.06*math.cos(t), z+1.06*math.sin(t)), (X+.165, 1.06*math.cos(t), z+1.06*math.sin(t)), .022, None, 8, PAINT, BRASS) for t in [q*math.pi/8 for q in range(16)]]
    label(s, (X+.03, 0, .30), F_E, .92, 'NORA', BRN, MUS, .15)
    # her chair, and a small table with the only keyboard she likes
    q = x+1.80; cbox(col, (q-.32, -.32, 0), (q+.32, .32, .5)); cyl(s, (q, 0, 0), (q, 0, .05), .34, .28, 28, PAINT, STEEL); cyl(s, (q, 0, .05), (q, 0, .36), .05, None, 14, PAINT, STEEL); lob(s, (q, 0, .42), (.36, .38, .13), CLOTH, ORG, 24, 8); surf(s, lambda u, v: V((q+(.36+.07*v)*math.cos(math.pi*(u-.5)*1.15), (.40+.06*v)*math.sin(math.pi*(u-.5)*1.15), .40+.62*v*(1-.45*(2*u-1)**2))), 18, 5, PAINT, SOFT); surf(s, lambda u, v: V((q+(.32+.07*v)*math.cos(math.pi*(.5-u)*1.15), (.36+.06*v)*math.sin(math.pi*(.5-u)*1.15), .40+.62*v*(1-.45*(2*u-1)**2))), 18, 5, CLOTH, ORG); pillow(s, q+.20, 0, .52, math.pi/2, MUS, .17, .25)
    a, b = q-.10, -.78; cbox(col, (a-.25, b-.2, 0), (a+.25, b+.2, .75)); cyl(s, (a, b, 0), (a, b, .03), .20, None, 20, PAINT, STEEL); cyl(s, (a, b, .03), (a, b, .68), .03, None, 12, PAINT, STEEL); box(s, (a, b, .70), (.36, .52, .035), PAINT, WOOD, .012); keys(s, (a-.03, b, .720), NORTH, WEST, .40, .15, 11, 4, .10)

def wall_right(s, col):
    # the big switch, under a cover
    x = 5.08; o = W(x, 1.45); box(s, o+NORTH*.03, (.58, .06, .74), PAINT, MUS, .015); hazard_strip(s, x-.27, x+.27, 1.76, WALL_Y+.062); hazard_strip(s, x-.27, x+.27, 1.13, WALL_Y+.062); cyl(s, o+V((0, .06, .05)), o+V((0, .10, .05)), .15, None, 28, PAINT, GRAPH); cyl(s, o+V((0, .10, .05)), o+V((0, .155, .05)), .105, .10, 28, PAINT, REDC); lob(s, o+V((0, .155, .05)), (.10, .025, .10), PAINT, REDC, 20, 6); text(s, 'OFF', .075, o+V((0, .0615, .235)), F_N, UP, PAINT, BLK, 2)
    text(s, 'NO', .10, o+V((0, .0615, -.20)), F_N, UP, PAINT, REDC, 2); label(s, W(x, 2.02, .002), F_N, .92, 'TRY ASKING HER', BRN, MUS, .085)
    # cooler with a big fan and an ice tray
    a, b = 5.70, 7.50; m = (a+b)/2; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.72, 2.05)); box(s, (m, y+.35, 1.02), (b-a, .70, 1.96), PAINT, CRM, .025); box(s, (m, y+.35, .05), (b-a-.06, .64, .10), PAINT, RUB); c = V((m-.38, y+.702, 1.16)); cyl(s, c-NORTH*.0, c+NORTH*.012, .46, None, 40, PAINT, CHAR); torus(s, c+NORTH*.02, EAST, UP, .47, .030, ORG, 40, 6); [torus(s, c+NORTH*.075, EAST, UP, r, .006, STEEL, 32, 4) for r in (.14, .27, .40)]; [cyl(s, c+NORTH*.075+(EAST*math.cos(t)+UP*math.sin(t))*.05, c+NORTH*.06+(EAST*math.cos(t)+UP*math.sin(t))*.47, .006, None, 5, PAINT, STEEL) for t in [q*math.pi/6 for q in range(12)]]
    X = m+.52; [box(s, (X, y+.708, .55+i*.075), (.50, .016, .035), PAINT, BRN) for i in range(6)]; display(s, 'heat', (X, y+.69, 1.42), F_N, UP, .46, .46, 5, .02); text(s, 'BRRR', .13, (m-.38, y+.7005, .42), F_N, UP, PAINT, ORG, 2); text(s, 'KEEP COOL', .075, (X, y+.7005, 1.83), F_N, UP, PAINT, BRN, 1); [tube(s, [(m+q, y+.25, 2.0), (m+q, y+.25, 2.45), (m+q, y+.10, 2.62), (m+q, y, 2.62)], .055, c_, 12) for q, c_ in ((-.5, SKYC), (-.3, REDC))]
    # paper printer: a long fold of paper goes into a basket
    x = 8.05; cbox(col, (x-.36, y, 0), (x+.36, y+.62, 1.05)); box(s, (x, y+.29, .42), (.62, .50, .78), PAINT, BRN, .02); box(s, (x, y+.29, .91), (.70, .56, .22), PAINT, CRM, .03); box(s, (x, y+.40, 1.024), (.56, .06, .012), PAINT, BLK); keys(s, (x-.22, y+.572, .92), F_N, UP, .14, .08, 3, 2, .6)
    cloth_p(s, lambda u, v: V((x+(u-.5)*.46, y+.40+.24*math.sin(math.pi*min(1, v*1.5)*.5)+(.05*math.sin(v*40) if v > .8 else 0), 1.03+.16*math.sin(math.pi*min(1, v*2))-max(0, v-.35)*1.50)), 1, 30, PAPER); label(s, (x, y+.546, .30), F_N, .48, 'NORA WRITES POEMS', MUS, BRN, .036)
def hazard_strip(s, a, b, z, y):
    n = 6; w = (b-a)/n; [s.face([(a+(i+1)*w, y, z-.03), (a+i*w, y, z-.03), (a+i*w, y, z+.03), (a+(i+1)*w, y, z+.03)], PAINT, YEL if i % 2 else BLK) for i in range(n)]
def screens_(s, col):
    """the big wall: no windows here, so it is all screens"""
    a, b = 2.05, 8.05; m = (a+b)/2; box(s, (m, Y1-.02, 1.62), (b-a, .04, 1.50), PAINT, WOOD, .01); [box(s, (m, Y1-.045, z), (b-a+.04, .05, .04), PAINT, BRASS, .008) for z in (.87, 2.37)]; y = Y1-.04
    display(s, 'nora', (3.62, y, 1.63), F_S, UP, 2.40, 1.20, 18, .035); display(s, 'work', (6.10, y, 1.86), F_S, UP, 1.50, .75, 10, .03); display(s, 'queue', (7.46, y, 1.86), F_S, UP, .74, .74, 8, .03); [display(s, n, (x, y, 1.13), F_S, UP, .38, .38, 0, .018) for n, x in (('power', 5.55), ('comms', 6.00), ('life', 6.45), ('mail', 6.90), ('log', 7.35))]; keys(s, (7.75, y-.001, 1.13), F_S, UP, .22, .34, 4, 6, .5); box(s, (m, Y1-.09, 2.44), (b-a, .10, .03), BAY)
def desk(s, col):
    """operator's desk: a bow of panels with a sloping top"""
    C = V((5.0, 3.35)+(0,)); R0, R1 = 1.62, 2.30; n = 28; A0, A1 = -math.pi*.86, -math.pi*.14; P = lambda r, t, z: V((C.x+r*1.18*math.cos(t), C.y+r*math.sin(t), z))
    for i in range(n):
        t, u = lerp(A0, A1, i/n), lerp(A0, A1, (i+1)/n); q = [P(R0, t, 0), P(R1, t, 0), P(R1, u, 0), P(R0, u, 0)]; up = lambda p, z: V((p.x, p.y, z)); f = lambda pts, c, m=PAINT: s.face(pts, m, c)
        f([up(q[0], .74), up(q[1], .92), up(q[2], .92), up(q[3], .74)], WOOD if i % 7 else shade(WOOD, .6)); f([up(q[1], .10), up(q[2], .10), up(q[2], .92), up(q[1], .92)], CRM); f([up(q[3], .60), up(q[0], .60), up(q[0], .74), up(q[3], .74)], ORG); f([up(q[3], .60), up(q[2], .60), up(q[1], .60), up(q[0], .60)], BRN); g = lambda p, z: V((p.x-(p.x-C.x)*.02, p.y-(p.y-C.y)*.02, z)); f([g(q[2], .0), g(q[1], .0), g(q[1], .60), g(q[2], .60)], CHAR); f([up(q[1], .0), up(q[2], .0), up(q[2], .10), up(q[1], .10)], RUB)
        for z, c in ((.50, BRN), (.42, ORG), (.34, MUS)): d = lambda p: V((p.x-C.x, p.y-C.y, 0)).normalized()*.004; f([up(q[1]+d(q[1]), z-.03), up(q[2]+d(q[2]), z-.03), up(q[2]+d(q[2]), z+.03), up(q[1]+d(q[1]), z+.03)], c)
        cen = (q[0]+q[1]+q[2]+q[3])/4; col.mat(M()); g = [min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)]; cbox(col, (g[0], g[2], 0), (g[1], g[3], .92))
    for t in (A0, A1): q0, q1 = P(R0, t, 0), P(R1, t, 0); ext = [V((q0.x, q0.y, 0)), V((q1.x, q1.y, 0)), V((q1.x, q1.y, .92)), V((q0.x, q0.y, .74))]; w = (P(R0, t, 0)-P(R0, t+(.02 if t == A1 else -.02), 0)).normalized()*-.03; extrude(s, ext, w, PAINT, BRN)
    for i in range(6):                                                # switches on the slope, facing the operator
        t = lerp(A0, A1, (i+.5)/6); r = (R0+R1)/2+.05; o = P(r, t, .832); ow = V((math.cos(t), math.sin(t), 0)); rt = V((-math.sin(t), math.cos(t), 0))*-1; upv = (P(R1, t, .92)-P(R0, t, .74)).normalized(); rt = upv.cross(rt.cross(upv)).normalized(); rt = -rt if rt.cross(upv).z < 0 else rt; keys(s, o+rt.cross(upv)*.004, rt, upv, .46, .36, (9, 6, 11)[i % 3], (6, 4, 7)[i % 3], .42)
    swivel(s, col, 5.0, 2.05, math.pi, ORG, True); X = 5.0; cabin.mug(s, *P(R1-.08, -2.45, .905), MUS)
def window_seat(s, col):
    a, b, y0 = -1.45, 1.45, 2.42; cbox(col, (a, y0, 0), (b, Y1, .48)); box(s, (0, (y0+Y1)/2, .22), (b-a, Y1-y0-.02, .40), PAINT, WOOD, .012); [box(s, (x, (y0+Y1)/2-.01, .47), (.94, Y1-y0, .10), CLOTH, c, .03) for x, c in ((-.96, MUS), (0, TEALC), (.96, MUS))]; [box(s, (x, y0+.004, .22), (.90, .012, .30), PAINT, shade(WOOD, 1.25), .005) for x in (-.96, 0, .96)]; [cyl(s, (x, y0-.002, .22), (x, y0-.02, .22), .02, None, 10, PAINT, BRASS) for x in (-.96, 0, .96)]; k = random.Random(3); cabin.plant(s, -1.22, 2.70, .52, .5, k); box(s, (0, Y1-.012, 1.02), (2.9, .024, .05), PAINT, BRN); label(s, (0, Y1-.004, 2.92), F_S, 2.5, 'LOOK OUT. SHE CAN\'T', BRN, MUS, .085)
def hole(s):
    """a floor tile up, cables underneath"""
    x, y = 3.05, -.98; quad(s, x-.29, y-.28, x+.29, y+.28, .007, PAINT, BLK); [box(s, (x+e*.30, y, .008), (.025, .60, .014), PAINT, STEEL) for e in (-1, 1)]; [box(s, (x, y+e*.29, .008), (.62, .025, .014), PAINT, STEEL) for e in (-1, 1)]; k = random.Random(2)
    for i in range(9): q = -.24+i*.06; tube(s, [(x-.28, y+q*.9, .014), (x-.10, y+q+k.uniform(-.05, .05), .025), (x+.10, y+q+k.uniform(-.05, .05), .025), (x+.28, y+q*.9, .014)], .013, (ORG, MUS, SKYC, REDC, TEALC, SOFT)[i % 6], 6)
    m = M.Translation((x+.60, y+.05, .012)) @ M.Rotation(.35, 4, 'Z'); s.mat(m); box(s, (0, 0, .02), (.58, .56, .04), PAINT, (.40, .39, .37), .004); [disc(s, ((a-2)*.095, (b-2)*.095, .0405), EAST, NORTH, .026, PAINT, BLK, 6) for a in range(5) for b in range(5)]; s.mat(M())

# ================================================================== PARTS THAT MOVE
def eyeball(s):
    """looks along +x; origin in its middle"""
    R = .52; lob(s, (0, 0, 0), (R, R, R), PAINT, SOFT, 36, 18); N = 48
    def cap(r0, r1, m, c, d): a = lambda r: math.sqrt(max(0, R*R-r*r))+d; [s.face([(a(r0), r0*math.cos(t), r0*math.sin(t)), (a(r1), r1*math.cos(t), r1*math.sin(t)), (a(r1), r1*math.cos(u), r1*math.sin(u)), (a(r0), r0*math.cos(u), r0*math.sin(u))], m, c) for t, u in [(2*math.pi*i/N, 2*math.pi*(i+1)/N) for i in range(N)]]
    cap(.30, .335, PAINT, BRN, .008); cap(.155, .30, CLOTH, ORG, .006); cap(.130, .155, FLAME, OFF, .007); cap(.001, .130, CLOTH, BLK, .009)
    for i in range(24): t = i*math.pi/12; [s.face([(math.sqrt(R*R-r*r)+.010, r*math.cos(t+w), r*math.sin(t+w)) for r, w in ((.17, -.02), (.285, -.045), (.285, .045), (.17, .02))], *((CLOTH, MUS) if i % 2 else (CLOTH, BRN)))]
    lob(s, (.505, .075, .105), (.020, .038, .042), WHITE, OFF, 10, 6); lob(s, (.512, -.045, -.055), (.012, .017, .018), WHITE, OFF, 8, 5)
def sparks(s):
    """ring of lamps that runs round the eye"""
    for i in range(36): t = i*math.pi/18; m = (BAY, FLAME, EMBER)[min(2, (i % 12)//2)] if i % 12 < 6 else None; r = .79; o = V((0, r*math.cos(t), r*math.sin(t))); obox(s, o, V((0, -math.sin(t), math.cos(t))), V((0, math.cos(t), math.sin(t))), EAST, .030, .036, .022, m or PAINT, OFF if m else shade(BRN, 1.6), .006)
def reel(full):
    def f(s):
        cyl(s, (0, 0, 0), (-.022, 0, 0), .168 if full else .118, None, 30, PAINT, WOOD); cyl(s, (-.022, 0, 0), (-.030, 0, 0), .050, None, 16, PAINT, ORG); [box(s, (-.027, .095*math.cos(t), .095*math.sin(t)), (.008, .035 if abs(math.cos(t)) < .5 else .11, .035 if abs(math.cos(t)) > .5 else .11), PAINT, SOFT) for t in (0, math.pi/2, math.pi, 3*math.pi/2)]; torus(s, (-.025, 0, 0), NORTH, UP, .165, .007, SOFT, 30, 5)
    return f
def cooler_fan(s): cyl(s, (0, -.01, 0), (0, .035, 0), .075, None, 18, PAINT, ORG); [s.face(q[::k], PAINT, SOFT) for t in [i*2*math.pi/5 for i in range(5)] for q in [[(.06*math.cos(t), .0, .06*math.sin(t)), (.42*math.cos(t-.30), .022, .42*math.sin(t-.30)), (.42*math.cos(t+.24), -.002, .42*math.sin(t+.24))]] for k in (1, -1)]
RX_ = HX-.05-.74-.004
SPIN = [('Swing_Y_4_32_Eye', eyeball, EYE), ('Spin_X_7_Sparks', sparks, (-HX+.19, 0, EYE[2]))]+[(f'Spin_X_{v}_Reel{i+1}{n}', reel(b), (RX_, TAPES[i]+e*.185, 1.66)) for i, v in ((0, 22), (1, 14), (2, 30), (4, 18)) for e, n, b in ((1, 'A', True), (-1, 'B', False))]+[('Spin_Z_70_Cooler', cooler_fan, (6.22, WALL_Y+.735, 1.16)), ('Spin_Z_1_SecondHand', pods.hand, (-.98, WALL_Y+.056, 2.62))]

# ================================================================== SETTINGS
def still_reels(s):
    for i in (3, 5): [(s.mat(M.Translation((RX_, TAPES[i]+e*.185, 1.66))), reel(b)(s), s.mat(M())) for e, b in ((1, True), (-1, False))]
def knit(s, P, w, c0=0, up=UP, t=.045, band=5):
    """long knitted strip through the points P, in stripes"""
    P = [V(p) for p in P]; n = len(P); D = [((P[min(n-1, i+1)]-P[max(0, i-1)]).normalized()) for i in range(n)]; S_ = [d.cross(up).normalized() if abs(d.dot(up)) < .95 else EAST for d in D]
    for i in range(1, n): S_[i] = S_[i] if S_[i].dot(S_[i-1]) > 0 else -S_[i]
    for i in range(n-1):
        c = WOOL[(c0+i//band) % 5]; a, b, u, v = P[i], P[i+1], S_[i]*w/2, S_[i+1]*w/2; na, nb = D[i].cross(S_[i]).normalized()*-t/2, D[i+1].cross(S_[i+1]).normalized()*-t/2; nb = nb if nb.dot(na) > 0 else -nb; q = shade(c, 1 if i % 2 else .82)
        A = [a-u+na, a+u+na, a+u-na, a-u-na]; B = [b-v+nb, b+v+nb, b+v-nb, b-v-nb]
        for j in range(4):
            f = [A[j], A[(j+1) % 4], B[(j+1) % 4], B[j]]; cen = (sum(f, V()))/4-(a+b)/2; f = f if (f[1]-f[0]).cross(f[2]-f[1]).dot(cen) > 0 else f[::-1]; s.face(f, CLOTH, q)
        if i in (0, n-2): e = A if i == 0 else B; d = -D[0] if i == 0 else D[-1]; s.face(e if (e[1]-e[0]).cross(e[2]-e[1]).dot(d) > 0 else e[::-1], CLOTH, q)
def pompom(s, x, y, z, r, c): lob(s, (x, y, z), (r, r, r), CLOTH, c, 12, 7); k = random.Random(f'{x:.2f}{y:.2f}'); [lob(s, V((x, y, z))+V((k.gauss(0, 1), k.gauss(0, 1), k.gauss(0, 1))).normalized()*r*.82, (r*.34,)*3, CLOTH, shade(c, k.uniform(.8, 1.25)), 6, 4) for _ in range(16)]
def cosy(s, x, y, a, z0, c0):
    """striped knitted cover pulled over the top of a cabinet"""
    s.mat(M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); n = 7; h = (2.30-z0)/n; [box(s, (0, RY/2-.01, z0+(i+.5)*h), (.80-.004*(i % 2), RY+.10-.004*(i % 2), h), CLOTH, WOOL[(c0+i) % 5], .012) for i in range(n)]; box(s, (0, RY/2-.01, z0), (.83, RY+.13, .06), CLOTH, WOOL[(c0+2) % 5], .02); box(s, (0, RY/2, 2.33), (.60, RY-.12, .08), CLOTH, WOOL[c0 % 5], .035); s.mat(M()); f = V((math.sin(a), -math.cos(a), 0)); p = V((x, y, 0))-f*RY/2; pompom(s, p.x, p.y, 2.45, .11, WOOL[(c0+3) % 5])
def yarn(s, x, y, z, r, c): lob(s, (x, y, z+r), (r, r, r), CLOTH, c, 14, 8); [torus(s, (x, y, z+r), V((math.cos(t), math.sin(t), .3)).normalized(), V((-math.sin(t)*.4, math.cos(t)*.4, 1)).normalized(), r*.985, r*.06, shade(c, .75), 18, 4) for t in (0, .7, 1.5, 2.3)]
def setting(s, kind):
    k = random.Random('comp'+kind); still_reels(s)
    if kind == 'A':
        # night shift: blanket on the chair, noodles, repair tools by the open tile
        cloth_p(s, lambda u, v: V((5.0+(u-.5)*.52, 2.05+.24+.05*math.sin(6*u)-.0+(.06 if v > .5 else -.03), 1.33-.62*abs(v-.45))), 8, 8, TEALC); x, y = 2.35, -.72; [spanner(s, x+.08*i, y-.10*i, .008, .5+.3*i, .22, STEEL) for i in range(3)]
        box(s, (2.28, -1.25, .11), (.42, .22, .20), PAINT, ORG, .02); tube(s, [(2.16, -1.25, .21), (2.18, -1.25, .29), (2.38, -1.25, .29), (2.40, -1.25, .21)], .011, STEEL, 7)
        cat(s, -2.50, Y1-RY/2, 2.245); lob(s, (4.15, 1.38, .96), (.07, .07, .055), PAINT, WHT, 14, 6); cyl(s, (4.12, 1.36, .98), (4.05, 1.30, 1.15), .004, None, 5, PAINT, WOOD); book(s, .45, 2.62, .525, .3, REDC); cabin.mug(s, .05, 2.66, .525, SKYC); pillow(s, 1.18, 2.70, .52, -.3, TEALC, .19); box(s, (-7.35, .84, .012), (.42, .42, .02), PAINT, WOOD); [box(s, (-7.35-.15+.05*i+.025, .84-.15+.05*j+.025, .0235), (.049, .049, .003), PAINT, SOFT if (i+j) % 2 else BLK) for i in range(6) for j in range(6)]; [cyl(s, (-7.35+a*.05+.025, .84+b*.05+.025, .025), (-7.35+a*.05+.025, .84+b*.05+.025, .06), .015, .008, 8, PAINT, c) for a, b, c in ((-3, -3, BRN), (-2, -2, BRN), (0, -3, BRN), (1, -1, BRN), (2, 2, CRM), (-1, 1, CRM), (-3, 2, CRM), (0, 0, CRM), (1, 2, CRM))]
        [sheet(s, *p) for p in ((8.0, -1.98, .008, .4), (7.55, -1.85, .008, 1.2), (4.70, 1.18, .93, .1))]; label(s, (LEFT[1], WALL_Y+RY+.012, 1.62), F_N, .34, 'OTTO WAS HERE', PAPER, REDC, .032); cone(s, 3.35, -1.62); cone(s, 2.45, -.32)
    elif kind == 'B':
        # far too hot: one cabinet glows, dinner is on it, everybody has brought ice
        x = LEFT[3]; y = Y1-RY; [box(s, (x, y-.012, .30+i*.092), (.52, .010, .030), EMBER if i % 3 else FLAME) for i in range(18)]; label(s, (x, y-.022, 2.02), F_S, .50, 'OUCH', REDC, WHT, .09)
        for i in range(3): lob(s, (x-.18+i*.18, y+.18, 2.262), (.075, .075, .012), PAINT, WHT, 12, 4); lob(s, (x-.18+i*.18, y+.18, 2.275), (.030, .030, .020), PAINT, MUS, 10, 5)
        [(cyl(s, (x-.28+i*.10, y+.38, 2.275), (x-.28+i*.10, y+.60, 2.275), .024, None, 9, PAINT, (.45, .14, .06)), lob(s, (x-.28+i*.10, y+.38, 2.275), (.024, .024, .024), PAINT, (.45, .14, .06), 8, 5)) for i in range(6)]; [lob(s, (x+.04*math.sin(i*1.4), y+.35, 2.42+i*.085), (.05+.012*i, .05+.012*i, .04+.006*i), GLASS, OFF, 9, 5) for i in range(5)]
        X = x+.05; Y = y-.62; cyl(s, (X, Y, 0), (X, Y, .03), .18, None, 18, PAINT, GRAPH); cyl(s, (X, Y, .03), (X, Y, .62), .016, None, 8, PAINT, STEEL); f = V((0, 1, .55)).normalized(); o = V((X, Y, .74)); [torus(s, o+f*q, EAST, EAST.cross(f), .20, .010, STEEL, 24, 5) for q in (0, .08)]; [s.face([o+f*.04, o+f*.05+(EAST*math.cos(t-.35)+EAST.cross(f)*math.sin(t-.35))*.18, o+f*.03+(EAST*math.cos(t+.35)+EAST.cross(f)*math.sin(t+.35))*.18][::e], PAINT, SKYC) for t in (0, 2.09, 4.19) for e in (1, -1)]; cyl(s, o-f*.10, o, .06, None, 12, PAINT, SKYC)
        ice = lambda a, b, z, r, t: (turned(s, a, b, t, z), box(s, (0, 0, r/2), (r, r, r), WATER, OFF, r*.08), box(s, (0, 0, r*.45), (r*.5, r*.5, r*.5), PAINT, (.70, .88, .95), r*.1), s.mat(M()))
        [ice(-3.7+k.uniform(-1.0, 1.5), .95+k.uniform(-.25, .45), .008, k.uniform(.12, .26), k.uniform(0, 1.5)) for _ in range(9)]; [ice(-3.0+.32*i, .62, .008+(.30 if i > 2 else 0), .30, .1*i) for i in range(3)]; ice(-2.85, .62, .31, .28, .4)
        P = [(-2.6, .75, .7, .28), (-3.6, 1.0, .5, .20), (-1.95, .35, .45, .24)]; [disc(s, (a, b, .0072+.0004*i), EAST*r, NORTH*q/r, 1.0, WATER, OFF, 28) for i, (a, b, r, q) in enumerate(P)]
        [pods.bucket(s, a, b, c) for a, b, c in ((-1.55, -.75, ORG), (-4.55, .70, SKYC))]; duck(s, -1.55, -.75, .20, .5, 1.1); [cone(s, a, b) for a, b in ((-1.75, .15), (-4.75, .10))]
        # everyone's coats came off; a deck chair and a parasol
        import mach; mach.deckchair(s, .75, 1.05, -.4); cyl(s, (1.42, 1.62, 0), (1.42, 1.62, 2.15), .018, None, 10, PAINT, WOOD); cyl(s, (1.42, 1.62, 0), (1.42, 1.62, .08), .20, .16, 20, PAINT, CRM); n = 12
        for i in range(n): t, u = 2*math.pi*i/n, 2*math.pi*(i+1)/n; q = [V((1.42, 1.62, 2.24)), V((1.42+.85*math.cos(t), 1.62+.85*math.sin(t), 1.94)), V((1.42+.85*math.cos(u), 1.62+.85*math.sin(u), 1.94))]; s.face(q, CLOTH, ORG if i % 2 else CRM); s.face([p-UP*.012 for p in q][::-1], CLOTH, shade(ORG if i % 2 else CRM, .8))
        [cloth_p(s, lambda u, v, X=X: V((X+(u-.5)*.5, WALL_Y+RY+.03+.02*math.sin(9*u), 1.75-.75*v+.03*math.sin(5*u))), 8, 8, c) for X, c in ((LEFT[0], TEALC), (LEFT[2], REDC))]; cat(s, .10, 2.62, .525); cabin.mug(s, 1.0, 2.60, .525, WHT)
        [lob(s, (.62+.09*i, 2.60, .56), (.030, .030, .04), PAINT, c, 9, 6) for i, c in enumerate((REDC, MUS, ORG))]
    else:
        # she has been knitting all night
        [cosy(s, LEFT[i], WALL_Y+RY, math.pi, z, i) for i, z in ((0, 1.55), (2, 1.20), (4, 1.70))]; [cosy(s, LEFT[i], Y1-RY, 0, z, i+2) for i, z in ((1, 1.35), (3, 1.62))]; cosy(s, RIGHT[2], WALL_Y+RY, math.pi, 1.5, 1)
        L = []; P = [(-8.05, .62, .55), (-7.9, .70, .16), (-7.6, .62, .05), (-6.6, .15, .035), (-5.6, .0, .035), (-4.6, .22, .035), (-3.6, -.35, .035), (-2.6, .25, .035), (-1.6, -.35, .035), (-.5, .10, .035), (.6, .45, .035), (1.7, .15, .035), (2.7, .35, .035), (3.5, -.10, .035), (4.4, -.25, .035), (5.6, .05, .035), (6.8, -.35, .035), (7.6, .10, .035), (7.72, .75, .035)]; P = [V(p) for p in P]
        for i in range(len(P)-1):
            p0, p1, p2, p3 = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]; m = max(3, round((p2-p1).length/.09)); L += [.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3) for t in [q/m for q in range(m)]]
        for p in L: p.z = max(p.z, .034)
        knit(s, L, .42, 0, UP, .05, 5); e = L[-1]; [tube(s, [e+V((-.20+.05*i, .02, 0)), e+V((-.21+.05*i+k.uniform(-.02, .02), .20, -.018))], .008, WOOL[i % 5], 5) for i in range(9)]
        # two arms with needles by her eye
        for q in (-1, 1): limb(s, [(-8.75, q*1.22, 1.0), (-8.35, q*1.0, 1.15), (-8.05, q*.52, .92), (-7.98, q*.20, .74)], .045, CRM, ORG); a, b = V((-8.02, q*.34, .62)), V((-7.98, -q*.22, .86)); cyl(s, a, b, .014, None, 8, PAINT, WOOD); lob(s, a, (.03, .03, .03), PAINT, MUS, 8, 5); torus(s, (-8.75, q*1.22, 1.0), NORTH, UP, .06, .02, BRASS, 14, 5)
        cloth_p(s, lambda u, v: V((-8.0-.02+.10*v*v, .20-.40*u+.35*v*v, .80-.34*v)), 6, 8, ORG)
        [yarn(s, a, b, 0.006, r, WOOL[i % 5]) for i, (a, b, r) in enumerate(((-6.5, -1.2, .17), (-6.15, -1.42, .13), (-6.75, -1.62, .15), (-5.95, 1.35, .20), (-8.1, -1.75, .22), (-3.0, -1.15, .12), (.9, 1.35, .14), (5.9, -.95, .16)))]; [tube(s, [(-6.5, -1.03, .012), (-6.2, -.7, .012), (-6.7, -.45, .012), (-7.2, -.62, .012), (-7.7, -.45, .012), (-7.95, -.25, .30), (-8.0, -.15, .70)], .008, WOOL[0], 5)]
        # basket, hat for the cat, tea cosy on the big switch, sign
        bell(s, (6.7, -1.35, 0), (6.7, -1.35, .30), .24, .32, 24, PAINT, (.52, .33, .14), BRN); [yarn(s, 6.7+a, -1.35+b, z, r, WOOL[i]) for i, (a, b, z, r) in enumerate(((-.12, 0, .10, .13), (.11, .08, .10, .13), (.02, -.10, .18, .12), (.02, .06, .28, .10)))]; [cyl(s, (6.62+q*.1, -1.40, .2), (6.45+q*.35, -1.50, .66), .010, None, 7, PAINT, WOOD) for q in (0, 1)]
        cat(s, .15, 2.62, .525); [knit(s, [(5.0+(.24-.02*q)*math.cos(t), 2.05+.235, .84+.30*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]], .10, 2+q, NORTH, .03, 3) for q in (0,)]
        x, y = 1.70, -.98; [cyl(s, (x+e*.28, y, 0), (x+e*.24, y+.06, 1.50), .015, None, 8, PAINT, WOOD) for e in (-1, 1)]; cyl(s, (x, y+.45, 0), (x, y+.08, 1.40), .015, None, 8, PAINT, WOOD); box(s, (x, y, 1.06), (.74, .024, .62), PAINT, PAPER); [text(s, t, z_, (x, y-.0135, 1.06+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('ONE JUMPER EACH', .070, .19, BRN), ('ORDERS TO NORA', .064, .06, ORG), ('SHE HAS YOUR SIZE', .058, -.07, BRN), ('(she measured)', .046, -.19, TEALC))]
LAMPS = [((-3.4, 0, 2.75), .80, 7, 'w'), ((.1, .1, 2.75), .85, 7, 'w'), ((3.6, -.4, 2.75), .80, 7, 'w'), ((7.0, -.1, 2.7), .75, 7, 'w'), ((-7.0, 0, 2.6), .62, 5, 'e'), ((-7.2, -1.3, 1.1), .30, 3.5, 'o')]
VIEWS = {'door': ((.1, -2.4, 1.7), (-5.2, .4, 1.35), 13, 0), 'aisle': ((1.6, .1, 1.7), (-6.0, 0, 1.5), 17, 0), 'right': ((-.9, -.9, 1.7), (6.6, .5, 1.3), 14, 0), 'nora': ((-6.2, .55, 1.6), (-9.2, -.1, 1.5), 13, 0), 'rack': ((-2.6, .4, 1.6), (-3.6, -2.4, 1.3), 15, 0), 'desk': ((4.6, -.6, 1.7), (5.2, 2.9, 1.25), 13, 0), 'tape': ((6.0, -.3, 1.65), (9.3, .5, 1.2), 14, 0), 'cool': ((5.4, .3, 1.65), (6.2, -3.0, 1.2), 13, 0), 'hot': ((-.5, -1.1, 1.7), (-2.9, 1.8, 1.2), 14, 1), 'beach': ((-1.2, -.6, 1.7), (1.3, 2.4, .95), 14, 1), 'knit': ((-5.7, .8, 1.65), (-8.6, -.3, .95), 13, 2), 'scarf': ((1.2, -.2, 1.7), (-5.0, .1, .95), 14, 2)}
