"""Generator room: one of the four rooms on deck 6 with a turbine generator SSTG, liquid sodium and argon flooding (sheets A-507, A-508, M-245, M-246, F-228). Nothing in it holds water.
Room space as in mach.py. The machine follows cad/equipment/generators.py: its axis x (exciter) points to -x here, its service side to the corridor. Setting A: store with the coolers behind the wall at +x (06RS07, 06RP07), B: at -x (06RS04, 06RP04)."""
import mach
from mach import *
NAVY, WOOD = (.05, .09, .16), (.38, .24, .12)
ROOMS = {'06RS07': 0, '06RP07': 0, '06RS04': 1, '06RP04': 1}                                # room: setting
WINX = mach.WINX; COLOUR = mach.COLOUR; VARIANTS = 'AB'
GX, GY = 8.44, 1.0; MF = M.Translation((GX, GY, 0)) @ M.Rotation(math.pi, 4, 'Z'); FRM, CAS = (.16, .30, .33), (.62, .56, .42); NA_H, NA_C = (7.9, 1.), (9.5, .94); CEIL_, UPZ = 3.0, 3.32; TRAYX = (7.2, 10.1)
def bx(s, x0, y0, z0, x1, y1, z1, c=FRM, mat=PAINT, ch=0.): box(s, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), mat, c, *((ch,) if ch else ()))
def plate(s, o, r, w, h, lines, c=YEL):
    """board on a wall: r is the reading direction, o its middle"""
    r = V(r); n = r.cross(UP); o = V(o); obox(s, o, r, UP, n, w/2, h/2, .012, PAINT, c); [text(s, t, z, o+n*.0135+UP*dz, r, UP, PAINT, k, 2) for t, z, dz, k in lines]
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, GREEN_G, YEL, (FLOOR, (.42, .44, .45)), HULL); windows(s, col, HX, WINX, GREEN_G, STEEL_, HULL)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-8.0, -3.4, 3.2], ((.34, .37, .34), GREY, GUN), (MECH, STEEL), ((-1.60, .045, OCH), (-.62, .035, BLK), (1.55, .035, BLK)))
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)): box(s, ((a+b)/2, WALL_Y+.006, .55), (b-a, .012, 1.1), PAINT, (.13, .19, .17)); box(s, ((a+b)/2, WALL_Y+.008, 1.12), (b-a, .016, .05), PAINT, YEL)
    machine(s, col); sodium(s, col); argon(s); panel(s, col); cabinets(s, col); mach.stores(s, col); mach.bench(s, col); ways(s, col); powder(s, col); spare(s, col); cactus(s, col); beam(s)
    # the rotor of 5.6 t is drawn out along the shaft: 4.2 m stay free
    hazard(s, .85, .30, 4.95, .41); hazard(s, .85, 1.59, 4.95, 1.70); hazard(s, .85, .42, .96, 1.58); text(s, 'KEEP CLEAR', .26, (2.9, 1.05, .006), EAST, NORTH, PAINT, YEL, 2); text(s, 'THE ROTOR COMES OUT THIS WAY', .115, (2.9, .72, .006), EAST, NORTH, PAINT, WHT, 2); hazard(s, 5.0, -.62, 11.7, -.50)
def machine(s, col):
    """turbine, gear, generator of 5,500 kW, exciter on one frame: 6.8 x 2.2 x 2.6 m, 34 t"""
    s.mat(MF); ZG, ZT = 1.15, 1.55; cy = lambda p, q, r, c=CAS, n=20: cyl(s, p, q, r, None, n, PAINT, c)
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
    bx(s, 2.10, -.50, 1.95, 2.75, .50, 2.55, GUN, PAINT, .015); [(cyl(s, (2.42, y, 2.55), (2.42, y, 3.32), .045, None, 12, PAINT, HOT, False), cyl(s, (2.42, y, 2.55), (2.42, y, 2.62), .07, None, 12, PAINT, BLK)) for y in (-.3, 0, .3)]; label(s, (2.425, .503, 2.28), WEST, .56, '13,800 V', YEL, BLK, .085); bx(s, 1.55, -1.09, .75, 2.25, -.95, 1.45, GUN, PAINT, .01)
    plate(s, (1.42, .985, 1.32), WEST, 1.25, .52, (('SSTG', .19, .10, BLUEG), ('5,500 KW   SHE HUMS IN B FLAT', .062, -.06, BLK), ('PLEASE DO NOT HARMONISE', .062, -.17, HOT)), WHT)
    rev(s, [(2.80, 0), (2.80, .355), (3.27, .355), (3.315, .31), (3.315, 0)], 0, ZG, shade(BLUEG, 1.2)); bolts(s, 3.305, 0, ZG, .25, 8)
    # guard over the coupling, open so that the shaft can be seen
    for x in (-.33, -.02): bx(s, x-.02, -.28, .36, x+.02, .28, ZG-.05, YEL)
    [cyl(s, (-.34, .30*math.cos(t), ZG+.30*math.sin(t)), (-.01, .30*math.cos(t), ZG+.30*math.sin(t)), .010, None, 6, PAINT, YEL, False) for t in [math.pi*i/9 for i in range(10)]]; [mach.arc_x(s, x, 0, ZG, .30, .012, YEL) for x in (-.33, -.175, -.02)]
    # gear
    bx(s, -1.25, -.52, .36, -.35, .52, 1.80, CAS, PAINT, .03); bx(s, -1.28, -.60, 1.11, -.32, .60, 1.19, shade(CAS, .75)); [cyl(s, (-1.2+.16*i, k*.56, 1.07), (-1.2+.16*i, k*.56, 1.23), .02, None, 6, PAINT, STEEL) for i in range(6) for k in (-1, 1)]; [bx(s, x-.015, -.55, .36, x+.015, .55, 1.11, shade(CAS, .85)) for x in (-1.0, -.6)]; cy((-.8, .2, 1.8), (-.8, .2, 1.88), .09, STEEL_)
    plate(s, (-.80, .615, .72), WEST, .62, .22, (('GEAR', .075, .035, BLK), ('8,000 IN   1,800 OUT', .036, -.055, BLK)), YEL)
    # turbine: casing, two pedestals, feet, exhaust, valve
    rev(s, [(-3.14, 0), (-3.14, .075), (-2.95, .075), (-2.95, .42), (-2.30, .42), (-2.19, .55), (-1.70, .55), (-1.70, .10), (-1.25, .10), (-1.25, 0)], 0, ZT, CAS, 36)
    for x, r in ((-2.95, .47), (-2.33, .47), (-2.19, .61), (-1.75, .61)): rev(s, [(x, r-.10), (x, r), (x+.05, r), (x+.05, r-.10)], 0, ZT, shade(CAS, .75), 36); bolts(s, x-.02, 0, ZT, r-.03, 22, .09, .011)
    for a, b, r in ((-2.88, -2.36, .42), (-2.12, -1.77, .55)): [bx(s, a, k*(r+.02)-.05, ZT-.045, b, k*(r+.02)+.05, ZT+.045, shade(CAS, .75)) for k in (-1, 1)]
    bx(s, -3.14, -.24, .36, -2.98, .24, 1.75, shade(CAS, .8)); bx(s, -1.69, -.24, .36, -1.57, .24, 1.75, shade(CAS, .8)); bx(s, -2.02, -.62, .36, -1.82, .62, 1.30, shade(CAS, .7)); bx(s, -2.80, -.45, .36, -2.78, .45, 1.35, STEEL_)
    bx(s, -2.135, -.21, 1.95, -1.735, .21, 2.16, CAS); cy((-1.935, 0, 2.16), (-1.935, 0, 2.56), .203, CAS, 28); flange(s, (-1.935, 0, 2.18), UP, .235, STEEL_); flange(s, (-1.935, 0, 2.58), UP, .29, STEEL_); cy((-1.935, 0, 2.60), (-1.935, 0, 2.63), .29, HOT, 28)
    cy((-2.76, -.80, 1.30), (-2.76, -.80, 1.98), .16, CAS); cy((-2.76, -.35, ZT), (-2.76, -.72, ZT), .085, CAS); cy((-2.76, -.80, 1.98), (-2.76, -.80, 2.57), .057, HOT); flange(s, (-2.76, -.80, 2.58), UP, .155, STEEL_); cy((-2.76, -.80, .95), (-2.76, -.80, 1.30), .11, GUN)
    plate(s, (-2.50, .66, .92), WEST, .86, .40, (('OPEN PIPE END', .082, .10, WHT), ('TO BE CONNECTED TO:', .05, -.01, WHT), ('WE ARE STILL ASKING', .05, -.11, YEL)), HOT)
    s.mat(M()); cbox(col, (5.05, 0, 0), (11.8, 2.0, 1.0)); cbox(col, (5.10, .05, 1.0), (8.47, 1.98, 2.55)); cbox(col, (8.75, .38, 1.0), (11.62, 1.62, 2.2)); cbox(col, (11.0, 1.62, .9), (11.4, 2.0, 2.6))
def sodium(s, col):
    """two pipes DN 200 in jackets of 0.42 m, up from the machine and out through the hull; the drip tray under them"""
    LAG_ = (.70, .71, .72)
    for (x, y), c, t in ((NA_H, HOT, 'HOT'), (NA_C, COLD, 'COLD')):
        cyl(s, (x, y, 2.85), (x, y, UPZ), .21, None, 28, PAINT, LAG_, False); [cyl(s, (x, y, z), (x, y, z+.05), .222, None, 28, PAINT, c) for z in (3.02, 3.14)]; cyl(s, (x, y, UPZ-.03), (x, y, UPZ), .30, None, 28, PAINT, STEEL_)
    cyl(s, (NA_H[0]-.42, .97, 2.86), (NA_C[0]+.42, .97, 2.86), .215, None, 32, PAINT, LAG_); [cyl(s, (x, .97, 2.86), (x+.05, .97, 2.86), .235, None, 32, PAINT, STEEL_) for x in (7.5, 8.2, 9.15, 9.85)]; [cyl(s, (x, .97+k*.2, 2.9), (x, .97+k*.2, UPZ), .014, None, 6, PAINT, STEEL, False) for x in (8.22, 9.17) for k in (-1, 1)]
    text(s, 'SODIUM.  NOT SOUP', .075, (8.70, .75, 2.86), EAST, UP, PAINT, HOT, 2)
    a, b = TRAYX; y0, y1 = 2.02, Y1; quad(s, a, y0, b, y1, .006, PAINT, STEEL_); solid(s, col, (a, -.10, 0), (b, -.06, .30), PAINT, STEEL_)
    for x in (a, b): solid(s, col, (x-.02, y0, 0), (x+.02, y1, .30), PAINT, STEEL_)
    plate(s, (8.65, -.101, .16), EAST, 2.5, .20, (('DRIP TRAY.  IF IT GLOWS, LEAVE.  IF IT DOES NOT GLOW, LEAVE FASTER', .046, 0, BLK),))
    cyl(s, (-9.6, 2.26, CEIL_-.34), (-9.6, 2.26, CEIL_), .11, None, 20, PAINT, YEL); bell(s, (-9.6, 2.26, CEIL_-.34), (-9.6, 2.26, CEIL_-.44), .11, .19, 20, PAINT, YEL, BLK)
    [(wheel(s, (-9.6+k*.22, 2.26, CEIL_-.18), SOUTH, .09, HOT), cyl(s, (-9.6, 2.26, CEIL_-.18), (-9.6+k*.22, 2.26, CEIL_-.18), .02, None, 8, PAINT, STEEL)) for k in (-1, 1)]; plate(s, (-9.6, Y1-.002, 2.18), EAST, 1.5, .34, (('OVERPRESSURE OUTLET', .082, .06, BLK), ('IF IT WHISTLES, YOU ARE LATE', .055, -.07, HOT)))
def argon(s):
    for x in (-8.9, -2.96, 2.96, 8.9): cyl(s, (x, 2.40, CEIL_-.10), (x, 2.40, CEIL_), .03, None, 10, PAINT, STEEL); bell(s, (x, 2.40, CEIL_-.10), (x, 2.40, CEIL_-.20), .035, .11, 18, PAINT, (.05, .32, .38), BLK)
    plate(s, (-5.9, Y1-.002, 2.1), EAST, 2.5, .52, (('SPRINKLERS REMOVED', .135, .11, WHT), ('SODIUM AND WATER ARE NO LONGER ON SPEAKING TERMS', .058, -.05, YEL), ('THE LAST TIME THEY SPOKE WE LOST THE CEILING', .058, -.16, WHT)), NAVY)
def ways(s, col):
    """all about getting out: horn, red light, hold button, signs, the count of kettles"""
    y = WALL_Y; box(s, (0, y+.05, 2.68), (.50, .10, .16), PAINT, GUN, .015); [cyl(s, (k*.13, y+.10, 2.68), (k*.13, y+.13, 2.68), .055, None, 16, RED, OFF) for k in (-1, 1)]; plate(s, (3.55, y+.002, 1.72), WEST, 1.9, .86, (('SODIUM:  NO WATER', .155, .24, BLK), ('ARGON:  LEAVE AT THE HORN', .105, .04, BLK), ('30 SECONDS.  YOUR TEA WILL WAIT.', .070, -.14, HOT), ('YOUR TEA IS ALSO NOT ALLOWED IN HERE', .058, -.28, BLK)))
    bell(s, (1.62, y+.02, 2.36), (1.62, y+.24, 2.36), .035, .13, 20, PAINT, HOT, BLK); label(s, (1.62, y, 2.13), F_N, .30, 'HORN', YEL, BLK, .06)
    box(s, (1.62, y+.04, 1.36), (.26, .08, .34), PAINT, YEL, .012); cyl(s, (1.62, y+.08, 1.40), (1.62, y+.115, 1.40), .06, None, 20, PAINT, HOT); text(s, 'HOLD ARGON', .034, (1.62, y+.0815, 1.26), F_N, UP, PAINT, BLK, 1)
    plate(s, (6.4, y+.002, 1.80), WEST, 1.9, .74, (('DAYS WITHOUT A KETTLE', .105, .22, WHT), ('3', .34, -.06, YEL), ('RECORD: 11     THANK YOU, NIGHT SHIFT', .052, -.30, WHT)), NAVY)
    display(s, 'life', (-HX+.052, -.55, 1.62), F_E, UP, .70, .52, 6); label(s, (-HX+.05, -.55, 1.98), F_E, .74, 'OXYGEN.  LIKE IT', YEL, BLK, .06); text(s, '6', 1.1, (-HX+.054, .75, 1.75), F_E, UP, PAINT, YEL, 3)
def powder(s, col):
    """powder and sand for burning metal in place of the pipe wall of the other machinery rooms"""
    y = WALL_Y; plate(s, (-7.05, y+.002, 1.90), WEST, 2.6, .52, (('METAL FIRE', .16, .11, WHT), ('POWDER.  SAND.  NOT YOUR DRINK.', .080, -.08, YEL), ('BLOWING ON IT DOES NOT HELP', .050, -.19, WHT)), HOT)
    for x in (-8.2, -7.6):
        cyl(s, (x, y+.30, .14), (x, y+.30, .92), .19, None, 24, PAINT, YEL); blob(s, (x, y+.30, .92), (.19, .19, .10), PAINT, YEL, 1, 20); cyl(s, (x, y+.30, 1.0), (x, y+.30, 1.10), .035, None, 10, PAINT, STEEL); [cyl(s, (x+k*.20, y+.18, .14), (x+k*.25, y+.18, .14), .14, None, 20, PAINT, BLK) for k in (-1, 1)]; limb(s, [(x, y+.32, 1.06), (x+.16, y+.46, .98), (x+.20, y+.48, .40)], .018, BLK, BLK); text(s, 'D', .20, (x, y+.492, .58), F_N, UP, PAINT, BLK, 2); cbox(col, (x-.26, y, 0), (x+.26, y+.52, 1.1))
    solid(s, col, (-6.95, y, 0), (-5.75, y+.55, .62), PAINT, HOT, .015); box(s, (-6.35, y+.275, .635), (1.08, .43, .03), CLOTH, (.60, .50, .32)); [blob(s, (-6.35+dx, y+.27+dy, .63), (r, r*.5, h), CLOTH, (.64, .54, .35), 1, 14) for dx, dy, r, h in ((-.25, .02, .24, .10), (.20, -.03, .28, .12))]; text(s, 'SAND', .20, (-6.35, y+.553, .32), F_N, UP, PAINT, WHT, 2); text(s, 'THE CAT HAS BEEN TOLD', .040, (-6.35, y+.553, .13), F_N, UP, PAINT, YEL, 1); cyl(s, (-6.05, y+.30, .62), (-5.80, y+.12, 1.45), .016, None, 8, PAINT, WOOD); obox(s, V((-6.10, y+.33, .62)), WEST, UP, NORTH, .10, .13, .012, PAINT, STEEL)
def spare(s, col):
    """spare rotor of the turbine on its cradle"""
    y, z = 1.45, .92
    for x in (-9.25, -7.05): solid(s, col, (x-.12, y-.34, 0), (x+.12, y+.34, .10), PAINT, YEL, .01); [cyl(s, (x, y+k*.28, .10), (x, y+k*.07, z-.10), .03, None, 8, PAINT, YEL) for k in (-1, 1)]; box(s, (x, y, z-.09), (.14, .24, .06), PAINT, YEL); box(s, (x, y, z-.055), (.12, .16, .02), CLOTH, (.40, .20, .10))
    mach.rotor(s, -9.5, -6.8, y, z); cbox(col, (-9.5, y-.36, 0), (-6.8, y+.36, 1.3)); box(s, (-8.15, y-.42, .62), (1.25, .012, .30), PAINT, WHT); text(s, 'SPARE ROTOR', .10, (-8.15, y-.4275, .68), F_S, UP, PAINT, BLUEG, 2); text(s, 'SHE KNOWS SHE IS THE SPARE', .046, (-8.15, y-.4275, .55), F_S, UP, PAINT, HOT, 1); [cyl(s, (-8.15+k*.5, y-.41, .77), (-8.15+k*.5, y-.05, z-.02), .008, None, 5, PAINT, STEEL, False) for k in (-1, 1)]
def cactus(s, col):
    x, y = -4.0, 2.35; G_ = (.12, .34, .14); solid(s, col, (x-.24, y-.24, 0), (x+.24, y+.24, .55), PAINT, WHT, .02); cyl(s, (x, y, .55), (x, y, .80), .14, .18, 20, PAINT, (.55, .24, .12)); cyl(s, (x, y, .795), (x, y, .805), .165, None, 20, CLOTH, (.60, .50, .32)); limb(s, [(x, y, .80), (x, y, 1.05), (x, y, 1.42)], .085, G_, G_); limb(s, [(x, y, 1.02), (x+.20, y, 1.04), (x+.21, y, 1.28)], .05, G_, G_); limb(s, [(x, y, 1.14), (x-.18, y, 1.16), (x-.19, y, 1.34)], .045, G_, G_); blob(s, (x, y, 1.50), (.05, .05, .035), CLOTH, (.75, .16, .35), 1, 10)
    text(s, 'THE ONLY PLANT ALLOWED', .030, (x, y-.2415, .38), F_S, UP, PAINT, BLK, 1); text(s, 'LAST WATERED: NEVER', .034, (x, y-.2415, .30), F_S, UP, PAINT, HOT, 1); text(s, 'ITS NAME IS TREVOR', .030, (x, y-.2415, .22), F_S, UP, PAINT, BLK, 1)
def beam(s):
    y = GY; a, b = -HX+.8, 7.35; [box(s, ((a+b)/2, y, z), (b-a, .20, .025), PAINT, YEL) for z in (3.05, 3.27)]; box(s, ((a+b)/2, y, 3.16), (b-a, .03, .20), PAINT, shade(YEL, .8)); text(s, '6 TONNES.  NOT 6.1', .10, (1.6, y-.0165, 3.16), F_S, UP, PAINT, BLK, 1)
def hoist(s, x, drop): s.mat(M.Translation((0, GY-TY, 0))); mach.hoist(s, x, drop); s.mat(M())
def shaft(s): rev(s, [(-.17, .125), (-.09, .125), (-.09, .24), (.09, .24), (.09, .125), (.17, .125)], 0, 0, BAREM, 28); bolts(s, -.11, 0, 0, .195, 8, .22, .02, GUN); [box(s, (x, 0, .128), (.05, .06, .012), PAINT, ORNG) for x in (-.13, .13)]
SPIN = [('Spin_X_90_Shaft', shaft, (GX+.175, GY, 1.15))]
def duck(s, x, y, z, a=0.): turned(s, x, y, a, z); blob(s, (0, 0, .05), (.075, .055, .05), PAINT, YEL, 1, 14); blob(s, (.05, 0, .115), (.04, .036, .038), PAINT, YEL, 1, 12); box(s, (.095, 0, .108), (.035, .03, .012), PAINT, ORNG); s.mat(M())
def setting(s, kind):
    T = .90; k = 1 if kind == 'A' else -1; x0 = k*(HX-.05)
    for y, x in ((-2.68, 7.49), (-2.44, 6.99)): pipe(s, [(x0, y, 2.8), (x, y, 2.8), (x, -.05, 2.8), (x, -.05, 2.27)], .057, OIL); flange(s, (x0-k*.04, y, 2.8), EAST, .12, STEEL_); flange(s, (x, -.05, 2.45), UP, .11, STEEL_)
    text(s, 'OIL', .07, (k*9.6 if k > 0 else -2.6, -2.375, 2.8), F_N, UP, PAINT, BLK, 1)
    box(s, (k*(HX-.42), 1.60, CEIL_-.02), (.60, 1.0, .04), PAINT, GUN, .01); [box(s, (k*(HX-.42), 1.18+.12*i, CEIL_-.043), (.54, .03, .012), PAINT, STEEL) for i in range(8)]; plate(s, (x0, 1.6, 2.45), F_W if k > 0 else F_E, 1.3, .24, (('COOLERS LIVE NEXT DOOR', .066, .045, BLK), ('THEY ARE WET.  THEY UNDERSTAND', .046, -.05, HOT)))
    # what the crew has been relieved of at the door
    turned(s, -10.55, 2.35, 0); box(s, (0, 0, .36), (.90, .60, .03), PAINT, WOOD); [box(s, (a*.41, b*.26, .175), (.05, .05, .35), PAINT, WOOD) for a in (-1, 1) for b in (-1, 1)]; s.mat(M()); z = .375
    if kind == 'A':
        hoist(s, 3.6, 2.45); cat(s, 6.6, .85, 2.552); cyl(s, (-10.72, 2.35, z), (-10.72, 2.35, z+.20), .11, .085, 20, PAINT, STEEL); blob(s, (-10.72, 2.35, z+.20), (.085, .085, .035), PAINT, STEEL, 1, 16); limb(s, [(-10.62, 2.35, z+.10), (-10.52, 2.35, z+.18)], .015, STEEL, STEEL); limb(s, [(-10.80, 2.35, z+.18), (-10.76, 2.35, z+.30), (-10.66, 2.35, z+.18)], .012, BLK, BLK); mug(s, -10.35, 2.25, z, ORNG); mug(s, -10.25, 2.42, z, COLD); duck(s, -10.42, 2.52, z, .6)
        board(s, .55, 2.50, T, .2); radio(s, .70, 2.76, T, .1); [spanner(s, -.9+i*.07, 2.45, T, 1.45+.03*i, .16+.02*i) for i in range(5)]; chest(s, -5.3, 2.55, 0); boots(s, 10.85, WALL_Y+.25, BLK, .1); boots(s, 11.15, WALL_Y+.25, (.30, .20, .08), -.1); deckchair(s, -2.35, 2.05, 2.8); book(s, -2.75, 1.6, .006, .8, HOT)
    else:
        hoist(s, -8.15, 1.95); [duck(s, -10.85+.20*(i % 4), 2.18+.17*(i//4), z, .3*i) for i in range(11)]; cat(s, -6.35, WALL_Y+.27, .74); board(s, .3, 2.48, T, -.3); helmet(s, .75, 2.62, T, YEL, .5); helmet(s, -.55, 2.60, T, WHT, -.4); chest(s, -5.3, 2.55, 0, 1); cone(s, .60, .30); cone(s, .60, 1.65); boots(s, 11.0, WALL_Y+.25, ORNG, .3)
        [spanner(s, -.95+i*.08, 2.45, T, 1.5+.05*i, .15+.02*i) for i in range(4)]
    plate(s, (-10.55, Y1-.002, 1.16), EAST, 1.0, .30, ((('TAKEN AT THE DOOR', .064, .06, BLK), ('YOU GET THEM BACK ON EARTH', .042, -.06, HOT)) if kind == 'A' else (('DUCK CUSTODY', .080, .05, BLK), ('THEY IMPLY WATER', .050, -.07, HOT))))
LAMPS = [((-10.2, -1.2, 2.75), .8, 7, 'c'), ((-6.8, -1.2, 2.75), .9, 7, 'c'), ((-3.2, -1.3, 2.7), .9, 7, 'c'), ((-9.4, 2.3, 2.5), .7, 6, 'a'), ((-4.6, 2.3, 2.6), .7, 6, 'a'), ((0, -.6, 2.8), .9, 7, 'c'), ((-.2, 2.2, 1.9), .5, 4.5, 'w'), ((3.6, -.9, 2.75), .9, 7, 'c'), ((8.8, -1.2, 2.7), 1., 7.5, 'c'), ((9.0, 2.5, 2.3), .5, 5.5, 'a')]
VIEWS = {'machine': ((3.4, -2.2, 1.7), (8.2, .8, 1.2), 14, 0), 'turbine': ((11.4, -2.1, 1.75), (8.6, .9, 1.7), 14, 0), 'west': ((1.6, -1.2, 1.7), (-8, .8, 1.2), 14, 0), 'wall': ((-4.6, 1.2, 1.7), (-5.6, -2.9, 1.4), 13, 0), 'out': ((2.0, .4, 1.7), (3.2, -2.9, 1.7), 13, 0), 'exciter': ((.9, 1.0, 1.7), (7, 1.0, 1.4), 16, 1), 'ducks': ((-7.6, -.8, 1.6), (-10.6, 2.6, .8), 15, 1), 'behind': ((4.6, 2.5, 1.7), (9.5, 2.0, 1.2), 14, 1), 'port': ((-1.2, -1.2, 1.7), (-9, 1.0, 1.2), 14, 1)}
