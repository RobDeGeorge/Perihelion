"""The four turbine generators beside the reactor: a closed steel cell with a hood of wire mesh on its roof, the machine in it (gas turbine, compressor, recuperator, cooler, gear and generator on one shaft line) and its pipes.
Everything is modelled once, for cell A1, in its own axes: x along the shaft, y away from the reactor, z up from the floor of the hall. PLACES turns it round the core. Figures: cad/COORDINATION.md round 4 and generators.py, gas_loop.py, gen_cell.py in cad/equipment."""
import math, mach
from mach import *
from hall_kit import pipe as line, solid as hsolid, proto, handwheel
CORE_Y, F = -344., -32.
PLACES = {t: M.Translation((0, CORE_Y, F)) @ M.Rotation(k*math.pi/2, 4, 'Z') @ M.Translation((21, 3.4, 0)) @ M.Rotation(-math.pi/2, 4, 'Z') for k, t in enumerate(('A1', 'A2', 'B1', 'B2'))}
AX, AY, BX, BY, T, H = -3.75, -2.70, 10.55, 3.15, .15, 3.80; X0, Y0, X1, Y1 = AX-T, AY-T, BX+T, BY+T      # inside corners, wall, inside height; outside corners
DOORS, DW, DH, SILL = ((-2.55, -1), (9.60, 1)), 1.10, 2.10, .10                            # middle of a door, side of its hinges
BAYS = 9; BP = (BX-AX)/BAYS; RT, HT = 4.06, 6.25; ZT, ZG = 1.55, 1.15; SHIFT = 6.4         # top of the roof beams, top of the hood; heights of the two shafts
NA = dict(hot=(.45, -.35), cold=(-1.15, .35)); ARG, OILX, CAB, FANX = 1.95, (5.47, 5.73), 7.30, (8.28, 8.52)      # where the pipes and cables go through the outer wall, along x
FRM, CAS, LAGG, NAVY, PANEL, DUCT = (.16, .30, .33), (.62, .56, .42), (.80, .79, .73), (.05, .09, .16), (.60, .64, .62), (.52, .46, .38)
bx = lambda s, x0, y0, z0, x1, y1, z1, c=FRM, mat=PAINT, ch=0.: box(s, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), mat, c, *((ch,) if ch else ()))
def plate(s, o, r, w, h, lines, c=YEL):
    """board on a wall: r is the reading direction, o its middle"""
    r = V(r); n = r.cross(UP); o = V(o); obox(s, o, r, UP, n, w/2, h/2, .012, PAINT, c); [text(s, t, z, o+n*.0135+UP*dz, r, UP, PAINT, k, 2) for t, z, dz, k in lines]
def cell(s, c):
    """walls 150 mm with a post every metre, two doors on the side away from the reactor, roof beams, flaps that a burst duct pushes open, and the hood that takes the heat out of the gas"""
    cuts = sorted(x+k*DW/2 for x, _ in DOORS for k in (-1, 1)); runs = list(zip([X0]+cuts[1::2], cuts[0::2]+[X1]))
    for a, b in runs: solid(s, c, (a, BY, 0), (b, Y1, H), PAINT, PANEL)
    for x, h in DOORS:
        solid(s, c, (x-DW/2, BY, SILL+DH), (x+DW/2, Y1, H), PAINT, PANEL); bx(s, x-DW/2, BY-.02, 0, x+DW/2, Y1+.02, SILL, YEL)
        c.face([(x-DW/2, Y1+.14, 0), (x-DW/2, Y1+.02, SILL), (x+DW/2, Y1+.02, SILL), (x+DW/2, Y1+.14, 0)][::-1]); c.face([(x-DW/2, Y1+.02, SILL), (x-DW/2, BY-.02, SILL), (x+DW/2, BY-.02, SILL), (x+DW/2, Y1+.02, SILL)][::-1]); c.face([(x-DW/2, BY-.02, SILL), (x-DW/2, BY-.14, 0), (x+DW/2, BY-.14, 0), (x+DW/2, BY-.02, SILL)][::-1])
        for y0, y1 in ((Y1, Y1+.035), (BY-.035, BY)): [bx(s, x+k*(DW/2+.05)-.05, y0, 0, x+k*(DW/2+.05)+.05, y1, SILL+DH+.1, YEL) for k in (-1, 1)]; bx(s, x-DW/2, y0, SILL+DH, x+DW/2, y1, SILL+DH+.1, YEL)
        [cyl(s, (x+h*(DW/2+.02), Y1+.075, z-.09), (x+h*(DW/2+.02), Y1+.075, z+.09), .030, None, 8, PAINT, STEEL) for z in (.45, 1.85)]
        bx(s, x-.32, Y1, 2.42, x+.32, Y1+.09, 2.58, GUN); box(s, (x, Y1+.095, 2.5), (.5, .02, .1), GREEN); bx(s, x-.32, BY-.09, 2.42, x+.32, BY, 2.58, GUN); box(s, (x, BY-.095, 2.5), (.5, .02, .1), GREEN)
    solid(s, c, (X0, Y0, 0), (X1, AY, H), PAINT, PANEL); solid(s, c, (X0, AY, 0), (AX, BY, H), PAINT, PANEL); solid(s, c, (BX, AY, 0), (X1, BY, H), PAINT, PANEL)
    n = 15; px = [X0+.075+(X1-X0-.15)*i/n for i in range(n+1)]; py = [Y0+.075+(Y1-Y0-.15)*i/6 for i in range(7)]; free = lambda x: all(abs(x-d) > DW/2+.2 for d, _ in DOORS)      # posts show on both faces of the wall
    for x in px:
        for a, b, ok in ((Y0-.03, AY+.03, True), (BY-.03, Y1+.03, free(x))):
            if ok: [bx(s, x-.075, p, 0, x+.075, q, H, FRM) for p, q in ((a, a+.03), (b-.03, b))]
    for y in py: [bx(s, p, y-.075, 0, q, y+.075, H, FRM) for p, q in ((X0-.03, X0), (AX, AX+.03), (BX-.03, BX), (X1, X1+.03))]
    for z, q, k in ((.0, .22, YEL), (H-.16, H, FRM)):                                      # band round the foot and head of the walls
        bx(s, X0-.035, Y0-.035, z, X1+.035, Y0, q, k); bx(s, X0-.035, Y0, z, X0, Y1, q, k); bx(s, X1, Y0, z, X1+.035, Y1, q, k)
        for a, b in runs if z == 0 else [(X0, X1)]: bx(s, a, Y1, z, b, Y1+.035, q, k)
    quad(s, AX, AY, BX, BY, .008, FLOOR, (.46, .48, .49)); quad(s, X0, Y0, X1, Y1, H+.20, PAINT, FRM)
    for i in range(BAYS+1): x = AX+BP*i; bx(s, x-.13, AY, H, x+.13, BY, H+.018, FRM); bx(s, x-.008, AY, H+.018, x+.008, BY, RT-.018, FRM); bx(s, x-.13, AY, RT-.018, x+.13, BY, RT, FRM)
    e = (BY-AY)/8
    for i in range(BAYS):                                                                  # every second bay has eight light flaps, the others a panel that lifts off
        a = AX+BP*i
        if i % 2: bx(s, a+.02, AY, RT, a+BP-.02, BY, RT+.08, PANEL)
        else:
            for j in range(8): y = AY+e*j; bx(s, a+.03, y+.012, RT, a+BP-.03, y+e-.012, RT+.02, ORNG if j % 2 else shade(ORNG, 1.3)); bx(s, a+.5, y+.03, RT-.012, a+1.09, y+.06, RT, STEEL)
            m = 25                                                                          # below the flaps: steel blades standing on edge, which turn and shut the roof when the blow is over, with their rod and spring
            for j in range(m): y = AY+(BY-AY)*(j+.5)/m; bx(s, a+.16, y-.011, H+.035, a+BP-.16, y+.011, H+.225, STEEL)
            bx(s, a+.135, AY+.1, H+.12, a+.155, BY-.1, H+.15, YEL)
        for y in (AY, BY): bx(s, a+.13, y-.008, H+.018, a+BP-.13, y+.008, RT-.018, FRM)           # the gap over the long walls is shut
    for y, k in ((Y0, -1), (Y1, 1)):                                                       # hood
        bx(s, X0, min(y, y-k*.02), H, X1, max(y, y-k*.02), HT, (.44, .47, .48))
        for i in range(BAYS+1): x = min(max(AX+BP*i, X0+.09), X1-.09); bx(s, x-.09, min(y, y+k*.07), H, x+.09, max(y, y+k*.07), HT, FRM)
        for z in (RT, HT-.28): bx(s, X0, min(y, y+k*.07), z, X1, max(y, y+k*.07), z+(.10 if z == RT else .28), FRM)
    for x, k in ((X0, -1), (X1, 1)):
        bx(s, min(x, x-k*.02), Y0, H, max(x, x-k*.02), Y1, HT, (.44, .47, .48)); [bx(s, min(x, x+k*.07), y-.07, H, max(x, x+k*.07), y+.07, HT, FRM) for y in (Y0+.07, -.7, 1.2, Y1-.07)]; [bx(s, min(x, x+k*.07), Y0, z, max(x, x+k*.07), Y1, z+h, FRM) for z, h in ((RT, .10), (HT-.28, .28))]
    quad(s, X0, Y0, X1, Y1, HT-.10, MECH, (.30, .31, .32)); m = int((X1-X0)/.1375)
    for i in range(m+1): x = X0+.05+(X1-X0-.1)*i/m; bx(s, x-.008, Y0, HT-.10, x+.008, Y1, HT-.05, STEEL)
    for i in range(BAYS+1): x = min(max(AX+BP*i, X0+.05), X1-.05); bx(s, x-.05, Y0, HT-.10, x+.05, Y1, HT, FRM)
    # where the pipes, cables and hot ducts go through the walls
    for x, z, w, h, k in (*((x, 3.15, .36, .36, HOT if n == 'hot' else COLD) for n, (x, _) in NA.items()), (ARG, 2.95, .32, .32, OCH), (5.60, 3.20, .32, .20, OIL), (CAB, 3.20, .20, .20, BLK), (8.40, 3.20, .30, .18, OIL)): bx(s, x-w, Y1, z-h, x+w, Y1+.045, z+h, k); bx(s, x-w, BY-.045, z-h, x+w, BY, z+h, k)
    for x, r in ((3.41, .52), (-1.27, .49)): bx(s, x-r, Y0-.05, ZT-r, x+r, Y0, ZT+r, HOT); bx(s, x-r, AY, ZT-r, x+r, AY+.05, ZT+r, HOT)
    # lamps, signs and the things that tell you to go
    for x in (-3.0, 1.75, 4.95, 9.7): bx(s, x-.10, -1.5, H-.10, x+.10, 1.9, H-.02, GUN); box(s, (x, .2, H-.105), (.12, 3.2, .02), BAY)
    y = BY-.004; E_ = EAST; plate(s, (.0, BY-.032, 1.95), E_, 1.7, .74, (('SODIUM:  NO WATER', .13, .22, BLK), ('ARGON:  LEAVE AT THE HORN', .09, .04, BLK), ('30 SECONDS.  YOUR TEA WILL WAIT.', .060, -.12, HOT), ('YOUR TEA IS ALSO NOT ALLOWED IN HERE', .048, -.25, BLK)))
    plate(s, (3.6, BY-.032, 1.95), E_, 1.7, .74, (('1,500 K IN THAT PIPE', .115, .22, WHT), ('IT IS NOT A HANDRAIL', .10, .03, YEL), ('IT WAS NEVER A HANDRAIL', .070, -.13, WHT), ('ASK MORITZ', .060, -.26, YEL)), HOT)
    plate(s, (7.4, BY-.032, 1.85), E_, 1.5, .60, (('NOBODY IN HERE WHILE SHE RUNS', .066, .16, WHT), ('EXCEPT TO SAY SORRY', .066, 0, YEL), ('AND THEN THROUGH THE DOOR', .066, -.16, WHT)), NAVY)
    bell(s, (1.45, BY-.03, 2.62), (1.45, BY-.25, 2.62), .035, .13, 20, PAINT, HOT, BLK); label(s, (1.45, BY-.03, 2.36), E_, .30, 'HORN', YEL, BLK, .06); display(s, 'life', (AX+.05, .45, 1.62), F_E, UP, .70, .52, 6); label(s, (AX+.035, .45, 1.98), F_E, .74, 'OXYGEN.  LIKE IT', YEL, BLK, .06)
    for x, h in DOORS: label(s, (x, BY-.036, 2.36), E_, 1.0, 'PUSH.  SHE LETS YOU GO', NAVY, WHT, .05)
    W_ = WEST; o = Y1+.032                                                                  # outside
    plate(s, (.02, o, 1.55), W_, 1.55, .80, (('GAS TURBINE', .15, .25, BLK), ('5,500 KW FROM HELIUM AND XENON', .062, .08, BLK), ('10,000 TURNS A MINUTE', .072, -.06, HOT), ('KNOCKING WILL NOT HELP', .066, -.23, BLK)))
    bell(s, (-1.45, Y1, 2.52), (-1.45, Y1+.22, 2.52), .035, .13, 20, PAINT, HOT, BLK); cyl(s, (-1.02, Y1, 2.50), (-1.02, Y1+.12, 2.50), .07, None, 16, RED, OFF); bx(s, -1.60, Y1+.03, 1.22, -1.28, Y1+.11, 1.62, YEL); cyl(s, (-1.44, Y1+.11, 1.47), (-1.44, Y1+.145, 1.47), .07, None, 20, PAINT, HOT); text(s, 'HOLD ARGON', .042, (-1.44, Y1+.1115, 1.30), W_, UP, PAINT, BLK, 1); label(s, (-1.44, o, 2.22), W_, .56, 'HORN:  RUN', YEL, BLK, .06)
    plate(s, (6.6, o, 1.35), W_, 1.9, .62, (('TWO DOORS, NO WINDOWS', .098, .16, WHT), ('THE VIEW IS A GENERATOR', .078, 0, YEL), ('YOU HAVE SEEN ONE BEFORE', .070, -.16, WHT)), NAVY)
    [text(s, 'HOT GAS GOES UP.  YOU STAY DOWN.', .34, (3.4, Y1+.0015 if k > 0 else Y0-.0015, 5.1), W_ if k > 0 else E_, UP, PAINT, YEL, 2) for k in (1, -1)]
def turning(s, c):
    """the set, about 12.7 m long: vessel with cooler and recuperator, turbine, compressor, gear, generator, exciter"""
    cy = lambda p, q, r, k=CAS, n=20: cyl(s, p, q, r, None, n, PAINT, k); tag = lambda *a, **k: plate(s, *a, **k)
    # vessel of the recuperator and the cooler on three saddles
    rev(s, [(-2.98, 0), (-2.96, .35), (-2.88, .72), (-2.72, 1.02), (-2.52, 1.22), (-2.30, 1.325), (1.18, 1.325), (1.45, 1.20), (1.68, .98), (1.84, .72), (1.90, .58), (1.90, 0)], 0, ZT, LAGG, 44)
    for x in (-2.32, -1.45, -.62, .30, 1.12): rev(s, [(x, 1.30), (x, 1.337), (x+.045, 1.337), (x+.045, 1.30)], 0, ZT, STEEL, 44)
    for x in (-1.96, -.36, 1.24):
        r = 1.33; n = 8; y0 = .94                                                          # saddle cut round to the vessel
        for k in (-1, 1):
            p = [(y0*(2*i/n-1), ZT-math.sqrt(r*r-(y0*(2*i/n-1))**2)) for i in range(n+1)]
            for (a, za), (b, zb) in zip(p, p[1:]): f = [(x+k*.12, a, .05), (x+k*.12, b, .05), (x+k*.12, b, zb), (x+k*.12, a, za)]; s.face(f if k > 0 else f[::-1], PAINT, FRM)
        [bx(s, x-.12, min(k*y0, k*(y0-.02)), .05, x+.12, max(k*y0, k*(y0-.02)), .62, FRM) for k in (-1, 1)]; [bx(s, x-.15, k*.75-.15, 0, x+.15, k*.75+.15, .05, STEEL) for k in (-1, 1)]
    for (x, y), k in zip(NA.values(), (HOT, COLD)):                                        # sodium in and out at the top
        line(s, [(x, y, 2.62), (x, y, 3.15), (x, Y1, 3.15)], .21, (.70, .71, .72), PAINT, 20, 1.1, k); cy((x, y, 2.70), (x, y, 2.80), .30, STEEL_, 24)
    text(s, 'SODIUM.  NOT SOUP', .075, (NA['hot'][0]-.215, 2.02, 3.15), F_W, UP, PAINT, HOT, 2)
    tag((-.35, 1.338, 1.72), WEST, 1.10, .50, (('RECUPERATOR', .115, .13, BLUEG), ('GIVES THE HEAT BACK', .060, -.03, BLK), ('UNLIKE THE NIGHT SHIFT', .056, -.14, HOT)), c=WHT); [cy((x, 1.335, 1.1), (x, 1.40, 1.1), .20, STEEL_, 20) for x in (-1.9,)]
    # turbine with its hot inlet, compressor with its scroll
    rev(s, [(1.90, .58), (2.04, .58), (2.04, .50), (3.70, .50)], 0, ZT, CAS, 36); [rev(s, [(x, .49), (x, .54), (x+.03, .54), (x+.03, .49)], 0, ZT, shade(CAS, .75), 36) for x in [2.12+.07*i for i in range(4)]]; bolts(s, 1.88, 0, ZT, .54, 28, .18, .014)
    rev(s, [(3.70, 0), (3.70, .58), (3.78, .58), (3.78, .50), (3.84, .50)], 0, ZT, shade(CAS, .75), 36); bolts(s, 3.68, 0, ZT, .54, 28, .12, .014); rev(s, [(3.84, .50), (3.87, .66), (3.90, .70), (4.03, .70), (4.09, .64), (4.09, .56), (4.20, .50), (4.66, .50), (4.66, .12), (4.72, .12)], 0, ZT, (.70, .72, .74), 36)
    bx(s, 3.08, -.60, ZT-.33, 3.74, -.30, ZT+.33, shade(CAS, .85)); bx(s, 3.72, .30, ZT-.29, 4.21, .80, ZT+.29, (.66, .68, .70)); bx(s, 4.20, -.80, ZT-.24, 4.65, -.30, ZT+.24, (.66, .68, .70))
    [bx(s, x-.09, -.46, .36, x+.09, .46, ZT-.42, FRM) for x in (3.30, 4.42)]; rev(s, [(4.70, .06), (5.20, .06)], 0, ZT, STEEL, 16); [cyl(s, (4.74, .24*math.cos(t), ZT+.24*math.sin(t)), (5.14, .24*math.cos(t), ZT+.24*math.sin(t)), .009, None, 6, PAINT, YEL, False) for t in [math.pi*2*i/14 for i in range(14)]]
    tag((2.62, .53, 1.62), WEST, .92, .36, (('TURBINE', .10, .07, BLK), ('FOUR WHEELS, NO BRAKES', .048, -.08, HOT)))
    # ducts: compressor to recuperator, cooler to compressor, and the two hot ones to and from the reactor
    line(s, [(3.965, .70, ZT), (3.965, 1.75, ZT), (1.33, 1.75, ZT), (1.33, 1.05, ZT)], .262, LAGG, PAINT, 20, .9, STEEL); line(s, [(-2.26, -1.0, ZT), (-2.26, -1.62, ZT), (-2.26, -1.62, .45), (4.425, -1.62, .45), (4.425, -1.62, ZT), (4.425, -.72, ZT)], .265, LAGG, PAINT, 20, 1.3, STEEL)
    [bx(s, x-.06, -1.86, 0, x+.06, -1.38, .19, FRM) for x in (-1.2, 1.1, 3.4)]; bx(s, 1.62, 1.55, 0, 1.78, 1.95, ZT-.24, FRM)
    for x, r, y1, ye, w in ((3.41, .37, -.45, -7.50, 'IN'), (-1.27, .34, -1.0, -7.90, 'BACK')):
        j = x+1.20; line(s, [(x, y1, ZT), (x, -3.60, ZT), (j, -3.60, ZT), (j, ye, ZT)], r, DUCT, HULL, 24, 1.7, HOT); [cy((j, y, ZT), (j, y+.07, ZT), r+.09, STEEL_, 28) for y in (-6.72, -6.63)]; bx(s, x+.5, -3.80, 0, x+.7, -3.40, ZT-r, FRM); cy((j, ye-.02, ZT), (j, ye+.16, ZT), r+.16, HOT, 28)
        text(s, ('1,500 K  '+w) if w == 'IN' else '1,157 K  BACK', .16, (j-r-.004, -5.35, ZT), F_W, UP, PAINT, YEL, 2)
        cbox(c, (x-r, -2.7, ZT-r), (x+r, -.5, 1.95)); cbox(c, (x-r, -3.95, 0), (j+r, -2.85, 1.95)); cbox(c, (j-r, ye, 0), (j+r, -3.2, 1.95))
    # fan coils under the ceiling, their duct and their oil
    for x in (7.45, 9.00):
        bx(s, x, -2.65, 2.25, x+1.45, -1.70, 3.30, (.64, .67, .68), PAINT, .02); [bx(s, x+q, -2.69, 2.17, x+q+.08, -1.72, 2.249, FRM) for q in (.1, 1.27)]; cyl(s, (x+.725, -1.70, 2.77), (x+.725, -1.66, 2.77), .44, None, 32, PAINT, GUN); [cyl(s, (x+.725, -1.655, 2.77), (x+.725, -1.645, 2.77), q, None, 32, PAINT, STEEL if i % 2 else GUN) for i, q in enumerate((.42, .33, .24, .15))]
    bx(s, 7.45, -2.65, 3.301, 10.45, -1.70, 3.75, STEEL_); [bx(s, 7.65+k*.55, -1.70, 3.42, 8.05+k*.55, -1.69, 3.64, BLK) for k in range(5)]; text(s, 'ONE RUNS.  ONE WATCHES', .07, (8.95, -1.688, 3.355), WEST, UP, PAINT, WHT, 1)
    for (x, y), z in zip(((FANX[0], 2.50), (FANX[1], 2.70)), (2.95, 2.6)): line(s, [(x, Y1, 3.2), (x, y, 3.2), (x, y, 3.62), (x, -1.45+.1*(y-2.5), 3.62), (x, -1.45+.1*(y-2.5), z), (x+.9, -1.5, z)], .038, OIL, PAINT, 8, 99)
    for x, y, e in ((OILX[0], 1.30, 7.35), (OILX[1], 1.60, 7.85)): line(s, [(x, Y1, 3.2), (x, y, 3.2), (e, y, 3.2), (e, y, 2.25), (e, 1.02, 2.25)], .07, OIL, PAINT, 12, 1.4, STEEL_)
    for x, y in ((5.47, 1.62), (6.12, 1.74)): line(s, [(x, y, 3.2), (x, y, .25), (x, .95, .25)], .045, OIL, PAINT, 10, 99)
    bx(s, 8.72, -.04, 2.56, 8.92, .04, 3.23, STEEL_); bx(s, 8.72, -.04, 3.15, 8.92, 2.0, 3.19, STEEL_); bx(s, 7.20, 1.80, 3.15, 8.92, 2.0, 3.19, STEEL_); bx(s, 7.20, 1.80, 3.15, 7.40, Y1, 3.19, STEEL_)
    for k in (-1, 0, 1): d = .055*k; line(s, [(8.82+d, 0, 2.5), (8.82+d, 0, 3.22), (8.82+d, 1.9+d, 3.22), (7.30+d, 1.9+d, 3.22), (7.30+d, Y1, 3.22)], .024, HOT, PAINT, 8, 99)
    m = M.Translation((SHIFT, 0, 0)); s.mat(m); electric(s); s.mat(M())
    for lo, hi in (((-2.96, -1.34, 0), (1.9, 1.34, 2.9)), ((1.0, .8, 0), (4.25, 2.02, 1.85)), ((1.8, -.8, 0), (4.75, .8, 2.1)), ((3.0, -1.1, 0), (9.78, 1.1, 2.5)), ((-2.55, -1.90, 0), (4.72, -1.34, .72)), ((-2.55, -1.90, .7), (-1.98, -1.2, 1.9)), ((4.15, -1.90, .7), (4.72, -.8, 1.9)), ((5.40, .9, 0), (6.20, 1.8, 2.4))): cbox(c, lo, hi)
def electric(s):
    """gear, 5,500 kW generator and exciter on their frame; the zero of x is 6.4 m along the shaft"""
    cy = lambda p, q, r, c=CAS, n=20: cyl(s, p, q, r, None, n, PAINT, c)
    for k in (-1, 1):
        [bx(s, x-.15, k*.8-.15, 0, x+.15, k*.8+.15, .05, STEEL) for x in (-1.97, -.36, 1.24, 2.84)]; bx(s, -3.35, k*.8-.15, .05, 3.35, k*.8+.15, .07); bx(s, -3.35, k*.8-.15, .33, 3.35, k*.8+.15, .35); bx(s, -3.35, k*.8-.01, .07, 3.35, k*.8+.01, .33)
        for x in (-1.97, -.36, 1.24, 2.84): bx(s, x-.01, k*.8-.14, .07, x+.01, k*.8+.14, .33); [cyl(s, (x+e*.10, k*.8+k*.11, .05), (x+e*.10, k*.8+k*.11, .12), .018, None, 6, PAINT, STEEL_) for e in (-1, 1)]
    bx(s, -3.25, -.649, .10, 3.33, .649, .35, shade(FRM, .7)); bx(s, -3.05, -.70, .345, 3.2, .70, .362, FRM)
    # generator with its cooler and boxes
    bx(s, 0, -.95, .36, 2.8, .95, 1.95, BLUEG, PAINT, .02)
    for x in (.02, .72, 1.42, 2.12, 2.78): [bx(s, x-.02, k*.95-.03, .36, x+.02, k*.95+.03, 1.95, shade(BLUEG, 1.25)) for k in (-1, 1)]
    for e in (0, 2.8): cyl(s, (e-.012, 0, ZG), (e+.012, 0, ZG), .62, None, 32, PAINT, shade(BLUEG, 1.25)); bolts(s, e-.022, 0, ZG, .55, 16, .044)
    bx(s, .25, -.85, 1.95, 2.05, .85, 2.55, shade(BLUEG, .8), PAINT, .02); [bx(s, .32+.1*i, k*.853-.004, 2.02, .36+.1*i, k*.853+.004, 2.46, GUN) for i in range(17) if not 5 <= i <= 12 for k in (-1, 1)]
    for x in (.95, 1.45): cy((x, .85, 2.25), (x, 1.02, 2.25), .057, OIL); flange(s, (x, 1.03, 2.25), NORTH, .11, STEEL_)
    bx(s, 2.10, -.50, 1.95, 2.75, .50, 2.55, GUN, PAINT, .015); label(s, (2.425, .503, 2.28), WEST, .56, '13,800 V', YEL, BLK, .085); bx(s, 1.55, -1.09, .75, 2.25, -.95, 1.45, GUN, PAINT, .01)
    plate(s, (1.42, .985, 1.32), WEST, 1.25, .52, (('SSTG', .19, .10, BLUEG), ('5,500 KW   SHE HUMS IN B FLAT', .062, -.06, BLK), ('PLEASE DO NOT HARMONISE', .062, -.17, HOT)), WHT)
    rev(s, [(2.80, 0), (2.80, .355), (3.27, .355), (3.315, .31), (3.315, 0)], 0, ZG, shade(BLUEG, 1.2)); bolts(s, 3.305, 0, ZG, .25, 8)
    # guard over the coupling, open so that the shaft can be seen
    for x in (-.33, -.02): bx(s, x-.02, -.28, .36, x+.02, .28, ZG-.05, YEL)
    [cyl(s, (-.34, .30*math.cos(t), ZG+.30*math.sin(t)), (-.01, .30*math.cos(t), ZG+.30*math.sin(t)), .010, None, 6, PAINT, YEL, False) for t in [math.pi*i/9 for i in range(10)]]; [mach.arc_x(s, x, 0, ZG, .30, .012, YEL) for x in (-.33, -.175, -.02)]
    # gear
    bx(s, -1.25, -.52, .36, -.35, .52, 1.80, CAS, PAINT, .03); bx(s, -1.28, -.60, 1.11, -.32, .60, 1.19, shade(CAS, .75)); [cyl(s, (-1.2+.16*i, k*.56, 1.07), (-1.2+.16*i, k*.56, 1.23), .02, None, 6, PAINT, STEEL) for i in range(6) for k in (-1, 1)]; [bx(s, x-.015, -.55, .36, x+.015, .55, 1.11, shade(CAS, .85)) for x in (-1.0, -.6)]; cy((-.8, .2, 1.8), (-.8, .2, 1.88), .09, STEEL_)
    plate(s, (-.80, .615, .72), WEST, .62, .22, (('GEAR', .075, .035, BLK), ('8,000 IN   1,800 OUT', .036, -.055, BLK)), YEL)

def services(s, c, far):
    """pipes and cables from the outer wall of a cell to the side wall of the hall, at the heights of set M: hot 7.05 over the floor, cold 6.25, argon 5.25. far: cells ahead of and behind the reactor, whose pipes go round the end of the big turbines"""
    J = (.72, .73, .74); hot, cold = NA['hot'][0], NA['cold'][0]; wy = 13.0 if not far else 37.4; ZH, ZC, ZA = 7.05, 6.25, 5.25
    def gutter(a, b):                                                                       # steel gutter under the sodium
        a, b = V(a), V(b); d = (b-a).normalized(); n = V((-d.y, d.x, 0)); L = (b-a).length; o = (a+b)/2; obox(s, o, d, n, UP, L/2, .36, .02, PAINT, STEEL_, 0, True); [obox(s, o+n*k*.35, d, n, UP, L/2, .012, .14, PAINT, STEEL_, 0, True) for k in (-1, 1)]
    def post(x, y, h): hsolid(s, (x-.10, y-.10, 0), (x+.10, y+.10, h), PAINT, YEL); bx(s, x-.22, y-.22, 0, x+.22, y+.22, .04, STEEL); solid(c, c, (x-.12, y-.12, 0), (x+.12, y+.12, 2.4)); [box(s, (x, y, .3+.5*q), (.215, .215, .22), PAINT, BLK) for q in range(3)]
    if not far:
        for x, y, e, r, k, z in ((cold, 5.1, 5.7, .30, COLD, ZC), (hot, 4.4, 6.6, .30, HOT, ZH)): line(s, [(x, Y1, 3.15), (x, y, 3.15), (x, y, z), (e, y, z), (e, wy, z)], r, J, HULL, 18, 2.6, k); gutter((x-.3, y, z-.41), (e+.36, y, z-.41)); gutter((e, y-.35, z-.41), (e, wy, z-.41))
        line(s, [(ARG, Y1, 2.95), (ARG, 3.72, 2.95), (ARG, 3.72, ZA), (ARG, wy, ZA)], .21, J, HULL, 18, 2.6, OCH)
        for x in (4.7, 8.9): post(x, 5.89, ZC-.45)
        for y0, y1 in ((5.80, 5.98), (wy-.5, wy-.32)):
            bx(s, 4.6, y0, 3.42, 9.0, y1, 3.62, YEL); bx(s, 4.6, y0, ZC-.63, 9.0, y1, ZC-.43, YEL); bx(s, 6.5, y0, ZC-.43, 6.7, y1, ZH-.43, YEL); bx(s, ARG-.3, y0, ZA-.41, 4.7, y1, ZA-.21, YEL)
        [bx(s, x-.06, wy-.5, z, x+.06, wy, z+.2, YEL) for x, z in ((4.7, 3.42), (8.9, 3.42), (4.7, ZC-.63), (8.9, ZC-.63), (ARG, ZA-.41))]; bx(s, 4.6, 5.80, ZA-.41, 4.8, 5.98, ZA-.21, YEL)
        label(s, (6.7, 5.80, 3.52), EAST, 3.2, 'SODIUM ABOVE.  UMBRELLAS DO NOT HELP', YEL, BLK, .10); label(s, (6.7, 5.98, 3.52), WEST, 3.2, 'SODIUM ABOVE.  UMBRELLAS DO NOT HELP', YEL, BLK, .10)
        bx(s, CAB-.10, Y1, 3.15, CAB+.10, wy-.45, 3.18, STEEL_); [line(s, [(CAB+.055*k, Y1, 3.21), (CAB+.055*k, wy-.40, 3.21), (CAB+.055*k, wy-.40, 31.6)], .024, HOT, PAINT, 6, 99) for k in (-1, 0, 1)]; bx(s, CAB-.10, wy-.36, 3.2, CAB+.10, wy-.33, 31.6, STEEL_)
    else:
        for x, y, r, k, z, zz in ((cold, 14.2, .30, COLD, ZC, 3.15), (hot, 13.4, .30, HOT, ZH, 3.15), (ARG, 12.6, .21, OCH, ZA, 2.95)):
            line(s, [(x, Y1, zz), (x, 3.74, zz), (x, 3.74, z), (x, y, z), (wy, y, z)], r, J, HULL, 18, 3.2, k)
            if r > .25: gutter((x, 3.4, z-.41), (x, y+.35, z-.41)); gutter((x-.35, y, z-.41), (wy, y, z-.41))
        bx(s, CAB-.10, Y1+.08, 3.2, CAB+.10, Y1+.11, 4.20, STEEL_); bx(s, CAB-.10, Y1+.11, 4.14, CAB+.10, 12.2, 4.17, STEEL_); bx(s, CAB-.10, 12.0, 4.14, wy-.45, 12.2, 4.17, STEEL_); [line(s, [(CAB+.055*k, Y1, 3.2), (CAB+.055*k, Y1+.14, 3.2), (CAB+.055*k, Y1+.14, 4.20), (CAB+.055*k, 12.1+.055*k, 4.20), (wy-.40, 12.1+.055*k, 4.20), (wy-.40, 12.1+.055*k, 31.6)], .024, HOT, PAINT, 6, 99) for k in (-1, 0, 1)]
        for x in (9.6, 17.0, 23.4, 30.6, wy-.35):                                           # gantries across the run along the end of the hall
            for y in (11.05, 14.85): post(x, y, ZH-.43 if y > 14 else ZA)
            for a, b, z in ((11.05, 14.85, 3.99), (12.3, 14.85, ZA-.21), (12.9, 14.85, ZC-.43), (12.9, 14.85, ZH-.43)): bx(s, x-.09, a, z-.18, x+.09, b, z, YEL)
            bx(s, x-.09, 12.9, ZA-.21, x+.09, 13.02, ZH-.43, YEL); bx(s, x-.09, 12.22, 3.99, x+.09, 12.34, ZA-.39, YEL)
        for y in (6.2, 9.6):                                                                # and over the yard between the cell and the end of the hall
            for x in (-1.75, 2.45): post(x, y, ZH-.43)
            for z in (ZA-.21, ZC-.43, ZH-.43): bx(s, (-1.75, -1.75, -.15)[(ZA-.21, ZC-.43, ZH-.43).index(z)], y-.09, z-.18, 2.45, y+.09, z, YEL)
            post(6.9, y, 4.14); bx(s, 5.2, y-.09, 3.96, 8.7, y+.09, 4.14, YEL)
        for x in (13.3, 27.0): label(s, (x, 12.00, 4.60), EAST, 3.2, 'SODIUM ABOVE.  UMBRELLAS DO NOT HELP', YEL, BLK, .10)
        for x, z in ((cold, 5.2), (hot, 5.2), (ARG, 4.6)): bx(s, x-.36, Y1+.05, z, x+.36, 4.08, z+.10, FRM)
OILRUN = {   # set M: line along the side wall, heights of oil flow, oil back, cold oil flow, cold oil back, where they turn into the wall, and for A2 and B2 the line along the end of the hall
    'A1': (31.25, (-22., -22.35, -22.7, -23.), -366., None), 'B1': (-31.25, (-22., -22.35, -22.7, -23.), -366., None),
    'A2': (30.85, (-20.5, -20.85, -21.2, -21.5), -366.6, -310.4), 'B2': (-30.85, (-20.5, -20.85, -21.2, -21.5), -366.6, -377.6)}
def oil(s, tag, hx, col):
    """oil and cold oil from one cell to the side wall, in ship space, with the frames that carry them"""
    m = PLACES[tag]; xw, zs, yw, ye = OILRUN[tag]; e = 1 if xw > 0 else -1; low = zs[-1]-.12
    for x, r, z in zip((OILX[1], OILX[0], FANX[1], FANX[0]), (.10, .10, .075, .075), zs):
        a, b = m @ V((x, Y1, 3.2)), m @ V((x, Y1+.35, 3.2)); P = [a, b, V((b.x, b.y, z))]
        P += [V((b.x, ye, z)), V((xw, ye, z))] if ye else [V((xw, b.y, z))]
        line(s, P+[V((xw, yw, z)), V((e*hx, yw, z))], r, OIL, PAINT, 12, 4., STEEL_); lb = m.to_3x3() @ V((0, 1, 0))
        for q in (4.9, 7.5): box(s, b-lb*.2+UP*(q-3.2), (.2, .2, .1), PAINT, YEL)                # clips on the wall of the cell
    if ye:
        far = [xw*k for k in (.33, .58, .83)]; d = 1 if ye < CORE_Y else -1
        for x in far:                                                                           # tall posts beside the run along the end of the hall, an arm under each pipe
            yp = ye+d*.7; box(s, (x, yp, (F+zs[0]+.2)/2), (.2, .2, zs[0]+.2-F), PAINT, YEL); box(col, (x, yp, F+1.2), (.24, .24, 2.4)); box(s, (x, yp, F+.0125), (.45, .45, .025), PAINT, STEEL); [cyl(s, (x+i*.165, yp+j*.165, F+.025), (x+i*.165, yp+j*.165, F+.055), .024, None, 6, PAINT, STEEL) for i in (-1, 1) for j in (-1, 1)]
            for r, z in zip((.10, .10, .075, .075), zs): box(s, (x, ye+d*.28, z-r-.03), (.1, .94, .06), PAINT, YEL)
    ys = [y for y in range(-376, -308, 6) if min(yw, ye or (m @ V((7, 0, 0))).y)-.5 < y < max(yw, ye or (m @ V((7, 0, 0))).y)+.5]
    for y in ys:                                                                                # brackets on the side wall
        box(s, ((xw+e*(hx-abs(xw))/2-e*.05), y, low-.05), (hx-abs(xw)+.3, .12, .1), PAINT, STEEL); box(s, (xw+e*.17, y, (zs[0]+.15+low)/2), (.06, .1, zs[0]+.15-low), PAINT, STEEL)
    return len(ys)
JOKE = {'A1': ('STARBOARD', 'THE QUIET ONE'), 'A2': ('BOW', 'NO BALL GAMES AGAINST THIS WALL'), 'B1': ('PORT', 'SHE HUMS IN B FLAT'), 'B2': ('STERN', 'ALSO B FLAT.  THEY ARE A CHOIR')}
def names(s, tag):
    """what differs from cell to cell"""
    side, words = JOKE[tag]
    for o, r in (((X0-.032, .2, 2.55), F_W), ((X1+.032, .2, 2.55), F_E)): obox(s, V(o), V(r), UP, V(r).cross(UP), 1.1, .80, .012, PAINT, NAVY); text(s, tag, 1.05, V(o)+V(r).cross(UP)*.014+UP*.12, r, UP, PAINT, WHT, 3); text(s, f'SSTG-{tag}   {side}', .13, V(o)+V(r).cross(UP)*.014-UP*.60, r, UP, PAINT, YEL, 2)
    plate(s, (3.55, Y1+.032, 1.55), WEST, 2.0, 1.1, ((tag, .62, .16, WHT), (words, min(.13, 1.8/len(words)*1.45), -.38, YEL)), NAVY); text(s, tag, 1.5, (1.0, Y1+.0015, 4.9) if False else (-2.2, Y1+.0015, 5.1), WEST, UP, PAINT, WHT, 3); text(s, tag, 1.5, (9.0, Y0-.0015, 5.1), EAST, UP, PAINT, WHT, 3)
    if tag == 'A2':                                                                         # the court is next door
        for x, y in ((2.1, 1.7), (6.3, -.6), (8.4, 2.2)): blob(s, (x, y, HT+.115), (.12, .12, .12), PAINT, ORNG, 1, 16)
        plate(s, (6.6, Y1+.032, 2.10), WEST, 1.5, .28, (('BALLS ON THE ROOF:  3.  WE KNOW', .066, 0, BLK),))
def door(e):
    """the leaf of a cell door, hinged at its origin; it lies along +x, 8 cm thick towards e along y (build_gates.py places it)"""
    s = proto('CellLeaf'+'LR'[e > 0]); w, h = DW+.05, DH+.06; box(s, (w/2, e*.04, h/2), (w, .08, h), PAINT, ORNG, .012); [box(s, (x, e*.04+k*.035, h/2), (.05, .012, h-.1), PAINT, BLK) for x in (.05, w-.05) for k in (-1, 1)]
    for k, r in ((-1, EAST), (1, WEST)):
        y = e*.04+k*.0405; n = V((0, k, 0)); f = lambda x, z, d=0.: V((x, y+k*d, z))
        box(s, f(w/2, 1.62, .008), (.34, .03, .34), MECH, GUN, .01); box(s, f(w/2, 1.62, .018), (.24, .03, .24), GLASS, OFF); [cyl(s, f(w/2+a*.14, 1.62+b*.14, .02), f(w/2+a*.14, 1.62+b*.14, .034), .012, None, 6, MECH, STEEL) for a in (-1, 1) for b in (-1, 1)]
        for i, (t, z, q) in enumerate((('NO WATER', .10, 1.26), ('NO TEA', .10, 1.12), ('NO EXCEPTIONS, DAVE', .046, 1.02))): text(s, t, z, f(w/2, q, .003), r, UP, PAINT, BLK if i < 2 else WHT, 2)
        cyl(s, f(w-.16, .82, 0), f(w-.16, .82, .07), .03, None, 10, MECH, STEEL); box(s, f(w-.27, .82, .075), (.28, .02, .035), PAINT, HOT, .006)
        [box(s, f(w/2, z, .006), (w-.16, .012, .05), PAINT, shade(ORNG, .7)) for z in (.16, .62, 1.98)]
    return s
