"""Reserve room: one of the four rooms on deck 6 that held the turbine generators until they moved down beside the reactor (gencell.py). Empty until it gets a new use; what is left are the crane beam, the marks on the floor and the wall, and a cactus.
Room space as in mach.py. Setting A has the cactus, B does not."""
import mach
from mach import *
NAVY, WOOD = (.05, .09, .16), (.38, .24, .12)
ROOMS = {}                                               # room: setting. None now: the four rooms on deck 6 became escape pod rooms (SWAP in deckplan.py)
WINX = mach.WINX; COLOUR = mach.COLOUR; VARIANTS = 'AB'; SPIN = []
GX, GY = 8.44, 1.0
def plate(s, o, r, w, h, lines, c=YEL):
    """board on a wall: r is the reading direction, o its middle"""
    r = V(r); n = r.cross(UP); o = V(o); obox(s, o, r, UP, n, w/2, h/2, .012, PAINT, c); [text(s, t, z, o+n*.0135+UP*dz, r, UP, PAINT, k, 2) for t, z, dz, k in lines]
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, GREEN_G, YEL, (FLOOR, (.50, .51, .50)), HULL); windows(s, col, HX, WINX, GREEN_G, STEEL_, HULL)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-8.0, -3.4, 3.2], ((.34, .37, .34), GREY, GUN), (MECH, STEEL), ((-1.60, .045, OCH), (-.62, .035, BLK), (1.55, .035, BLK)))
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)): box(s, ((a+b)/2, WALL_Y+.006, .55), (b-a, .012, 1.1), PAINT, (.13, .19, .17)); box(s, ((a+b)/2, WALL_Y+.008, 1.12), (b-a, .016, .05), PAINT, YEL)
    beam(s); marks(s)
def marks(s):
    """what tells you that something heavy stood here"""
    CLEAN = (.62, .63, .62); quad(s, 5.0, -.08, 11.75, 2.08, .005, FLOOR, CLEAN)            # the floor kept its colour under the frame
    for x in (GX-2.84, GX-1.24, GX+.36, GX+1.97):
        for y in (GY-.8, GY+.8): quad(s, x-.17, y-.17, x+.17, y+.17, .008, PAINT, (.30, .31, .31)); [cyl(s, (x+a*.11, y+b*.11, .008), (x+a*.11, y+b*.11, .035), .018, None, 6, PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)]
    hazard(s, .85, .30, 4.95, .41); hazard(s, .85, 1.59, 4.95, 1.70); hazard(s, .85, .42, .96, 1.58); text(s, 'KEEP CLEAR', .26, (2.9, 1.05, .006), EAST, NORTH, PAINT, YEL, 2); text(s, 'DONE', .16, (2.9, .72, .006), EAST, NORTH, PAINT, WHT, 2)
    for x, y in ((7.9, 1.), (9.5, .94)): cyl(s, (x, y, 2.96), (x, y, 3.0), .30, None, 28, PAINT, STEEL_); bolts_(s, x, y, 2.955)      # plates over the holes in the ceiling
    y = WALL_Y; [box(s, (x, y+.003, z), (w, .006, h), PAINT, (.36, .41, .36)) for x, z, w, h in ((-7.05, 1.90, 2.6, .52), (6.4, 1.80, 1.9, .74), (-3.2, 1.65, 2.2, .9))]      # paler where signs and cabinets hung
    plate(s, (3.55, y+.002, 1.72), WEST, 1.9, .86, (('HERE STOOD A GENERATOR', .115, .24, BLK), ('5,500 KW,  34 TONNES,  B FLAT', .078, .06, BLK), ('SHE LIVES BY THE REACTOR NOW', .070, -.10, HOT), ('SHE DOES NOT WRITE', .058, -.27, BLK)))
    plate(s, (-5.9, Y1-.002, 2.1), EAST, 2.5, .52, (('ROOM TO SPARE', .15, .10, WHT), ('IDEAS ON A NOTE UNDER THE DOOR', .070, -.06, YEL), ('NOT A CINEMA.  WE ASKED.', .058, -.17, WHT)), NAVY)
    for x in (-8.9, -2.96, 2.96, 8.9): cyl(s, (x, 2.40, 2.88), (x, 2.40, 3.0), .02, None, 10, PAINT, HOT); cyl(s, (x, 2.40, 2.86), (x, 2.40, 2.875), .045, None, 12, PAINT, STEEL)      # sprinklers are allowed again
def bolts_(s, x, y, z): [cyl(s, (x+.25*math.cos(a), y+.25*math.sin(a), z-.012), (x+.25*math.cos(a), y+.25*math.sin(a), z+.01), .016, None, 6, PAINT, STEEL) for a in [math.pi*i/4 for i in range(8)]]
def cactus(s, col):
    x, y = -4.0, 2.35; G_ = (.12, .34, .14); solid(s, col, (x-.24, y-.24, 0), (x+.24, y+.24, .55), PAINT, WHT, .02); cyl(s, (x, y, .55), (x, y, .80), .14, .18, 20, PAINT, (.55, .24, .12)); cyl(s, (x, y, .795), (x, y, .805), .165, None, 20, CLOTH, (.60, .50, .32)); limb(s, [(x, y, .80), (x, y, 1.05), (x, y, 1.42)], .085, G_, G_); limb(s, [(x, y, 1.02), (x+.20, y, 1.04), (x+.21, y, 1.28)], .05, G_, G_); limb(s, [(x, y, 1.14), (x-.18, y, 1.16), (x-.19, y, 1.34)], .045, G_, G_); blob(s, (x, y, 1.50), (.05, .05, .035), CLOTH, (.75, .16, .35), 1, 10)
    text(s, 'THE MACHINES MOVED OUT', .030, (x, y-.2415, .38), F_S, UP, PAINT, BLK, 1); text(s, 'HE STAYED', .034, (x, y-.2415, .30), F_S, UP, PAINT, HOT, 1); text(s, 'ITS NAME IS TREVOR', .030, (x, y-.2415, .22), F_S, UP, PAINT, BLK, 1)
def beam(s):
    y = GY; a, b = -HX+.8, 7.35; [box(s, ((a+b)/2, y, z), (b-a, .20, .025), PAINT, YEL) for z in (3.05, 3.27)]; box(s, ((a+b)/2, y, 3.16), (b-a, .03, .20), PAINT, shade(YEL, .8)); text(s, '6 TONNES.  NOT 6.1', .10, (1.6, y-.0165, 3.16), F_S, UP, PAINT, BLK, 1)
def duck(s, x, y, z, a=0.): turned(s, x, y, a, z); blob(s, (0, 0, .05), (.075, .055, .05), PAINT, YEL, 1, 14); blob(s, (.05, 0, .115), (.04, .036, .038), PAINT, YEL, 1, 12); box(s, (.095, 0, .108), (.035, .03, .012), PAINT, ORNG); s.mat(M())
def broom(s, x, y): cyl(s, (x, y, .10), (x+.10, y+.30, 1.45), .014, None, 8, PAINT, WOOD); turned(s, x, y, .1); box(s, (0, 0, .08), (.46, .06, .05), PAINT, WOOD); box(s, (0, -.01, .03), (.44, .07, .06), CLOTH, (.62, .50, .24)); s.mat(M())
def setting(s, kind):
    if kind == 'A':
        cactus(s, None)
        mach.deckchair(s, -2.55, 1.75, 2.6); mug(s, -3.35, 1.55, .006, ORNG); book(s, -3.15, 1.25, .006, .5, HOT); broom(s, 11.2, 2.35); plate(s, (-10.0, Y1-.002, 1.45), EAST, 1.7, .40, (('TREVOR HAS FIRST PICK', .092, .07, WHT), ('HE IS IN NO HURRY', .066, -.09, YEL)), NAVY)
    else:
        duck(s, 8.44, 1.0, .006, 2.2); broom(s, -11.2, 2.30); boots(s, 1.7, WALL_Y+.25, BLK, .1); mach.chest(s, -5.3, 2.55, 0, 1); plate(s, (-10.0, Y1-.002, 1.45), EAST, 1.7, .40, (('THE CACTUS IS ALONG THE CORRIDOR', .062, .07, WHT), ('PLEASE LET HIM REST', .066, -.09, YEL)), NAVY)
LAMPS = [((-10.2, -1.2, 2.75), .8, 7, 'c'), ((-6.8, -1.2, 2.75), .9, 7, 'c'), ((-3.2, -1.3, 2.7), .9, 7, 'c'), ((-9.4, 2.3, 2.5), .7, 6, 'a'), ((-4.6, 2.3, 2.6), .7, 6, 'a'), ((0, -.6, 2.8), .9, 7, 'c'), ((-.2, 2.2, 1.9), .5, 4.5, 'w'), ((3.6, -.9, 2.75), .9, 7, 'c'), ((8.8, -1.2, 2.7), 1., 7.5, 'c'), ((9.0, 2.5, 2.3), .5, 5.5, 'a')]
VIEWS = {'east': ((-1.5, -2.1, 1.7), (8.5, 1.2, .6), 14, 0), 'west': ((2.4, -1.6, 1.7), (-8, 1.6, 1.0), 14, 0), 'wall': ((-3, 1.8, 1.7), (3, -2.9, 1.4), 13, 0), 'duck': ((5.2, -1.2, 1.3), (8.6, 1.1, .1), 18, 1)}
