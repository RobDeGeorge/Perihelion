"""Machinery room: a turbine and generator on one side, four pumps and heat exchangers on the other, a big air fan in the end wall, a workbench under the windows.
Room space as in mess.py, x from -11.85 to 11.85. Three settings (A all well, B strip-down, C a leak) share one room. SPIN lists the parts that turn."""
import mess, cabin
from mess import *
from medbay import limb, castor, bottle
from reactor import gauge, wheel, pipe
from lounge import cloth, arc, extrude, pad, book
HX = 11.85; WINX = [-1.6, 0., 1.6]; WALL_Y = -HY+.06; Y1 = HY-.08
GREEN_G = (.40, .47, .40); BLUEG = (.10, .27, .31); BUFF = (.62, .56, .42); ORNG = (.74, .28, .04); HOT = (.60, .10, .05); COLD = (.08, .24, .50); OIL = (.58, .40, .06); BAREM = (.50, .52, .54); CONC = (.30, .30, .29); STEEL_ = (.36, .38, .41)
COLOUR = {'c': [.84, .93, 1], 'w': [1, .84, .62], 'a': [1, .62, .25], 'f': [.45, .75, 1]}
TY, TZ = .75, 1.25; PUMPS = (3.35, 5.35, 7.35, 9.35); PY = 1.30; FAN = (-.30, 1.52, 1.14); HXY = -2.42
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))

def rev(s, pts, y, z, c, n=32, mat=PAINT):
    """turned shape about a line along x; pts are (x, radius) from left to right"""
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        P = [V((x, y+r*math.cos(2*math.pi*i/n), z+r*math.sin(2*math.pi*i/n))) for x, r in ((x0, r0), (x1, r1)) for i in range(n)]
        F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        if r0 < 1e-6: F = [(i, n+(i+1) % n, n+i) for i in range(n)]
        elif r1 < 1e-6: F = [(i, (i+1) % n, n+i) for i in range(n)]
        s.shared(P, F, mat, c)
def bolts(s, x, y, z, r, n, d=.03, b=.018, c=STEEL): [cyl(s, (x, y+r*math.cos(t), z+r*math.sin(t)), (x+d, y+r*math.cos(t), z+r*math.sin(t)), b, None, 6, PAINT, c) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
def flange(s, p, d, r, c): p, d = V(p), V(d).normalized(); cyl(s, p-d*.03, p+d*.03, r, None, 18, PAINT, c); a = d.orthogonal().normalized(); b = d.cross(a); [cyl(s, p-d*.045+q, p+d*.045+q, .013, None, 6, PAINT, STEEL) for q in [(a*math.cos(t)+b*math.sin(t))*r*.82 for t in [math.pi*i/4 for i in range(8)]]]
def hazard(s, x0, y0, x1, y1, z=.005, w=.11):
    """yellow and black band on the floor"""
    L, H = max(x1-x0, y1-y0), min(x1-x0, y1-y0); quad(s, x0, y0, x1, y1, z, PAINT, YEL); n = int((L-H)/(2*w))
    for i in range(n): a = .02+i*2*w; q = [(a, 0), (a+w, 0), (a+w+H, H), (a+H, H)]; s.face([(x0+u, y0+v, z+.002) for u, v in q] if x1-x0 > y1-y0 else [(x0+v, y0+u, z+.002) for u, v in q][::-1], PAINT, BLK)
def label(s, o, r, w, t, c=YEL, tc=BLK, size=.06): r = V(r); n = r.cross(UP); obox(s, V(o), r, UP, n, w/2, size*.85, .006, PAINT, c); text(s, t, size, V(o)+n*.007, r, UP, PAINT, tc, 1)
def railing(s, col, a, b):
    a, b = V(a), V(b); L = (b-a).length; n = max(1, round(L/1.3)); d = (b-a)/n; [cyl(s, a+d*i, a+d*i+UP*1.02, .021, None, 8, PAINT, YEL) for i in range(n+1)]; [cyl(s, a+UP*z, b+UP*z, .021, None, 8, PAINT, YEL) for z in (.55, 1.02)]; [cyl(s, a+d*i, a+d*i+UP*.02, .05, None, 10, PAINT, GUN) for i in range(n+1)]; lo, hi = [min(a[i], b[i])-.03 for i in (0, 1)], [max(a[i], b[i])+.03 for i in (0, 1)]; cbox(col, (*lo, 0), (*hi, 1.05))

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, GREEN_G, YEL, (FLOOR, (.50, .51, .50)), HULL); windows(s, col, HX, WINX, GREEN_G, STEEL_, HULL)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-8.0, -3.4, 3.2, 8.0], ((.34, .37, .34), GREY, GUN), (MECH, STEEL), ((-1.88, .12, HOT), (-1.60, .06, STEEL), (-.75, .09, COLD), (-.55, .045, OCH), (1.40, .07, OIL), (1.72, .14, STEEL)))
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)): box(s, ((a+b)/2, WALL_Y+.006, .55), (b-a, .012, 1.1), PAINT, (.13, .19, .17)); box(s, ((a+b)/2, WALL_Y+.008, 1.12), (b-a, .016, .05), PAINT, YEL)
    drains(s); turbine(s, col); manifold(s, col); panel(s, col); cabinets(s, col); pumps(s, col); exchangers(s, col); stores(s, col); safety(s, col); fan(s, col); hatch(s, col); bench(s, col); crane(s)
def drains(s):
    for a, b, y in ((-11.6, 11.0, -1.32),):
        quad(s, a, y-.13, b, y+.13, .004, PAINT, (.03, .035, .035)); n = int((b-a)/.09); [quad(s, a+i*.09, y-.12, a+i*.09+.035, y+.12, .007, PAINT, STEEL_) for i in range(n)]
    hazard(s, -11.5, -.52, -2.0, -.38); hazard(s, 2.55, .42, 10.2, .56); hazard(s, 10.62, -1.9, 10.76, 1.35)
def turbine(s, col):
    y, z = TY, TZ; box(s, (-6.7, y, .17), (8.9, 1.56, .34), PAINT, (.16, .20, .21), .02); [box(s, (-6.7, y+k*.79, .29), (8.9, .012, .05), PAINT, YEL) for k in (-1, 1)]; cbox(col, (-11.15, -.03, 0), (-2.25, 1.53, 1.0)); cbox(col, (-10.3, -.22, .5), (-7.3, 1.70, 2.0)); cbox(col, (-6.7, -.25, .5), (-2.4, 1.75, 2.2))
    # exciter and generator
    rev(s, [(-11.05, 0), (-11.05, .22), (-10.95, .34), (-10.42, .34), (-10.42, .20), (-10.25, .20)], y, z, STEEL_); bolts(s, -11.075, y, z, .17, 6)
    rev(s, [(-10.25, 0), (-10.25, .52), (-10.02, .70), (-7.62, .70), (-7.40, .52), (-7.40, 0)], y, z, BLUEG); bolts(s, -10.275, y, z, .44, 12); bolts(s, -7.41, y, z, .44, 12)
    for i in range(13): x = -9.86+i*.17; rev(s, [(x, .70), (x, .765), (x+.045, .765), (x+.045, .70)], y, z, shade(BLUEG, 1.25), 28)
    for x in (-9.6, -8.05): box(s, (x, y, .50), (.30, 1.30, .34), PAINT, shade(BLUEG, .8), .02)
    box(s, (-8.82, y, 2.05), (.95, .62, .30), PAINT, shade(BLUEG, .85), .03); box(s, (-8.82, y-.315, 2.05), (.80, .012, .20), PAINT, STEEL); [cyl(s, (-9.12+i*.30, y+.12, 2.2), (-9.12+i*.30, y+.12, 3.30), .05, None, 12, PAINT, (HOT, OCH, COLD)[i], False) for i in range(3)]; s.face([(-9.25, y-.765, 1.02), (-8.35, y-.765, 1.02), (-8.35, y-.765, 1.44), (-9.25, y-.765, 1.44)], PAINT, WHT); text(s, 'UNIT 2', .24, (-8.80, y-.7665, 1.28), F_S, UP, PAINT, BLUEG, 2); text(s, 'SHE BITES', .075, (-8.80, y-.7665, 1.09), F_S, UP, PAINT, HOT, 1); [cyl(s, (x, y-.60, q), (x, y-.767, q), .02, None, 6, PAINT, STEEL) for x in (-9.2, -8.4) for q in (1.06, 1.40)]
    # guard over the turning shaft
    for x in (-7.36, -6.70): box(s, (x, y, .72), (.05, .56, .80), PAINT, YEL)
    [cyl(s, (-7.36, y+.30*math.cos(t), z+.30*math.sin(t)), (-6.68, y+.30*math.cos(t), z+.30*math.sin(t)), .010, None, 6, PAINT, YEL, False) for t in [math.pi*i/9 for i in range(10)]]; [arc_x(s, x, y, z, .30, .012, YEL) for x in (-7.36, -7.14, -6.92, -6.70)]
    # turbine casing: high pressure, waist, low pressure
    rev(s, [(-6.62, 0), (-6.62, .34), (-6.50, .34), (-6.50, .56), (-6.38, .60), (-5.55, .66), (-5.42, .54), (-5.20, .50), (-5.02, .62), (-4.55, .82), (-3.55, .93), (-2.95, .93), (-2.72, .70), (-2.62, .30), (-2.46, .30), (-2.46, 0)], y, z, BUFF, 40)
    for x, r in ((-6.44, .67), (-5.50, .73), (-5.06, .70), (-4.40, .92), (-3.52, 1.00), (-2.93, 1.00)): rev(s, [(x, r-.12), (x, r), (x+.07, r), (x+.07, r-.12)], y, z, shade(BUFF, .75), 40); bolts(s, x-.02, y, z, r-.035, 28, .11, .013)
    for a, b, r in ((-6.37, -5.50, .63), (-4.33, -3.52, .87), (-3.45, -2.93, .93)):
        for k in (-1, 1): box(s, ((a+b)/2, y+k*(r+.045), z), (b-a, .12, .10), PAINT, shade(BUFF, .75)); [cyl(s, (a+.08+i*.115, y+k*(r+.06), z-.075), (a+.08+i*.115, y+k*(r+.06), z+.075), .018, None, 6, PAINT, STEEL) for i in range(int((b-a-.06)/.115))]
    for x, w_, r in ((-6.0, .34, .85), (-4.0, .5, 1.1), (-3.2, .4, 1.1)): box(s, (x, y, .48), (w_, r, .42), PAINT, shade(BUFF, .6), .02)
    pipe(s, [(-5.75, y, z+.55), (-5.75, y, 2.42), (-4.05, y, 2.42), (-4.05, y, z+.78)], .13, BAREM); flange(s, (-5.75, y, 2.02), UP, .20, STEEL_); flange(s, (-4.05, y, 2.24), UP, .20, STEEL_); flange(s, (-4.90, y, 2.42), EAST, .20, STEEL_)
    pipe(s, [(-6.12, y-.30, z+.42), (-6.12, y-.62, z+.95), (-6.12, y-.62, 2.78), (-6.12, WALL_Y+.24, 2.78), (-6.12, WALL_Y+.24, 2.06)], .10, HOT); flange(s, (-6.12, y-.62, 2.45), UP, .17, STEEL_); flange(s, (-6.12, -1.5, 2.78), NORTH, .17, STEEL_); [box(s, (-6.12, q, 3.0), (.05, .05, .30), PAINT, GUN) for q in (-.4, -1.9)]; wheel(s, (-6.12, y-.72, 2.15), SOUTH, .17, HOT)
    s.face([(-4.35, y-.985, 1.45), (-3.30, y-.985, 1.45), (-3.30, y-.985, 1.62), (-4.35, y-.985, 1.62)], PAINT, HOT); [cyl(s, (x, y-.75, 1.535), (x, y-.986, 1.535), .015, None, 6, PAINT, STEEL) for x in (-4.3, -3.35)]; text(s, 'HOT   HANDS OFF', .085, (-3.825, y-.9865, 1.53), F_S, UP, PAINT, WHT, 1)
    for i, (x, c) in enumerate(((-6.0, OIL), (-3.9, OIL), (-7.9, COLD))): pipe(s, [(x, y-.70, .34), (x, y-.70, .52), (x+.5, y-.70, .52), (x+.5, y-.70, .34)], .025, c)
    railing(s, col, (-11.2, -.62, 0), (-2.1, -.62, 0)); railing(s, col, (-2.1, -.62, 0), (-2.1, 1.60, 0)); label(s, (-4.6, -.645, .79), F_S, 1.15, 'KEEP LOOSE CLOTHES CLEAR'); label(s, (-9.0, -.645, .79), F_S, .80, 'EAR DEFENDERS ON', WHT, HOT)
def arc_x(s, x, y, z, r, t, c): P = [V((x, y+r*math.cos(a), z+r*math.sin(a))) for a in [math.pi*i/14 for i in range(15)]]; [cyl(s, p, q, t, None, 6, PAINT, c, False) for p, q in zip(P, P[1:])]
def manifold(s, col):
    a, b = -8.55, -5.55; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.42, 2.2))
    for z, r, c, t in ((.62, .11, COLD, 'COLD IN'), (1.10, .08, OIL, 'OIL'), (1.56, .08, (.10, .34, .16), 'WATER'), (2.06, .13, HOT, 'STEAM')):
        cyl(s, (a, y+.24, z), (b, y+.24, z), r, None, 16, PAINT, c); [cyl(s, (x, y+.24, z), (x+x_, y+.24, z), r+.03, None, 16, PAINT, STEEL_) for x, x_ in ((a-.02, .05), (b-.03, .05), ((a+b)/2, .05))]; [box(s, (x, y+.12, z-r-.01), (.06, .24, .04), PAINT, GUN) for x in (a+.4, b-.4)]; s.face([(x_, y+.24+r+.004, z_) for x_, z_ in ((a+.95, z-.045), (a+.45, z-.045), (a+.45, z+.045), (a+.95, z+.045))], PAINT, WHT); text(s, t, .06, (a+.70, y+.24+r+.0055, z), F_N, UP, PAINT, BLK, 1)
    for x, z, r, c in ((-7.25, .62, .14, COLD), (-6.55, 1.10, .11, OIL), (-7.30, 1.56, .11, (.10, .34, .16)), (-7.05, 2.06, .16, HOT)): cyl(s, (x, y+.24, z-r*.95), (x, y+.24, z+r*.95), r*.9, None, 12, PAINT, STEEL_); wheel(s, (x, y+.30, z), NORTH, r*1.05, c)
    for x, z, k in ((-6.25, .88, .5), (-5.90, .88, .62), (-6.05, 1.84, .55), (-7.75, 1.84, .45), (-7.72, 1.33, .6)): cyl(s, (x, y+.24, z-.2), (x, y+.24, z), .012, None, 6, PAINT, STEEL); gauge(s, (x, y+.24, z), F_N, UP, .085, k)
    [pipe(s, [(x, y+.24, .62), (x, y+.24, .02)], .07, c) for x, c in ((-8.35, COLD), (-5.75, COLD))]; [pipe(s, [(x, y+.24, 2.06), (x, y+.24, 2.99)], r, c) for x, r, c in ((-8.30, .09, HOT), (-7.95, .05, OIL))]; pipe(s, [(-7.55, y+.24, 1.10), (-7.55, y+.10, 1.10), (-7.55, y+.10, 2.99)], .035, OIL)
def panel(s, col):
    a, b = -5.15, -1.25; y = WALL_Y; m = (a+b)/2; solid(s, col, (a, y, 0), (b, y+.34, 2.45), PAINT, (.36, .42, .37), .015); solid(s, col, (a, y+.34, 0), (b, y+.62, .86), PAINT, (.30, .35, .31), .015); u = V((0, -.42, .16)).normalized(); r = WEST; n = r.cross(u); o = V((m, y+.52, .93)); obox(s, o, r, u, n, (b-a)/2, .21, .02, PAINT, (.36, .42, .37), .006)
    display(s, 'turbine', (m+.30, y+.34, 1.66), F_N, UP, 1.70, .85, 12); display(s, 'vibes', (a+.52, y+.34, 1.66), F_N, UP, .72, .72, 6); display(s, 'jobs', (b-.42, y+.34, 1.66), F_N, UP, .62, .62, 5)
    for i in range(7): gauge(s, (a+.36+i*.53, y+.342, 2.27), F_N, UP, .115, (.52, .6, .48, .57, .22, .55, .63)[i])
    for i in range(9): p = o+EAST*(-1.72+i*.43)+n*.022; keys(s, p+u*.06, r, u, .26, .12, 5, 2, .45); [cyl(s, p-u*.09+EAST*(q-.5)*.12, p-u*.09+EAST*(q-.5)*.12+n*.03, .022, None, 12, PAINT, (BLK, HOT, YEL)[(i+q) % 3]) for q in range(2)]
    [box(s, (a+.33+i*.65, y+.622, .43), (.60, .012, .74), PAINT, (.36, .42, .37)) for i in range(6)]; [box(s, (a+.55+i*.65, y+.632, .46), (.03, .02, .14), PAINT, STEEL) for i in range(6)]
def cabinets(s, col):
    a, b = -11.3, -8.95; y = WALL_Y; f = y+.52; solid(s, col, (a, y, 0), (b, f, 2.25), PAINT, GUN, .015); n = 3; w = (b-a)/n
    for i in range(n): x = a+(i+.5)*w; box(s, (x, f+.01, 1.16), (w-.03, .02, 2.10), PAINT, STEEL_, .006); box(s, (x-w*.36, f+.03, 1.15), (.03, .03, .20), PAINT, BLK); [box(s, (x, f+.023, .24+q*.05), (w*.6, .006, .018), PAINT, BLK) for q in range(8)]; label(s, (x, f+.02, 2.08), F_N, .52, f'BUS {i+1}', YEL, BLK, .07); s.face([(x+.10, f+.024, .80), (x-.10, f+.024, .80), (x, f+.024, .98)], PAINT, YEL); extrude(s, [(x+.012, f+.024, .895), (x-.022, f+.024, .885), (x-.002, f+.024, .872), (x-.012, f+.024, .825), (x+.022, f+.024, .882), (x+.004, f+.024, .892), (x+.014, f+.024, .945)], NORTH*.002, PAINT, BLK)
    display(s, 'power', (a+.5*w, f+.02, 1.55), F_N, UP, .46, .46, 4); display(s, 'loop', (a+2*w, f+.02, 1.55), F_N, UP, .96, .48, 8)
def pumps(s, col):
    for i, x in enumerate(PUMPS):
        y = PY; box(s, (x, y, .11), (.92, .92, .22), PAINT, CONC, .02); cbox(col, (x-.46, y-.46, 0), (x+.46, y+.46, 1.0)); cbox(col, (x-.34, y-.34, 1.0), (x+.34, y+.34, 2.1)); c = (BLUEG, BLUEG, ORNG, BLUEG)[i]
        cyl(s, (x, y, .22), (x, y, .30), .36, None, 24, PAINT, shade(c, .8)); blob(s, (x, y, .47), (.37, .37, .20), PAINT, c, .8, 24); cyl(s, (x, y, .62), (x, y, .72), .26, .20, 24, PAINT, c); [cyl(s, (x+.31*math.cos(t), y+.31*math.sin(t), .29), (x+.31*math.cos(t), y+.31*math.sin(t), .335), .02, None, 6, PAINT, STEEL) for t in [math.pi*q/5 for q in range(10)]]
        # open yoke round the coupling, then the motor
        [box(s, (x+.21*math.cos(t), y+.21*math.sin(t), .90), (.07, .07, .40), PAINT, c) for t in (.785, 2.356, 3.927, 5.498)]; cyl(s, (x, y, 1.08), (x, y, 1.15), .30, None, 24, PAINT, c); cyl(s, (x, y, 1.15), (x, y, 1.86), .245, None, 24, PAINT, shade(c, 1.15)); [box(s, (x+.265*math.cos(t), y+.265*math.sin(t), 1.50), (.045, .045, .62), PAINT, c) for t in [math.pi*q/8 for q in range(16)]]
        cyl(s, (x, y, 1.86), (x, y, 1.93), .30, None, 24, PAINT, c); cyl(s, (x, y, 1.93), (x, y, 2.04), .29, .16, 24, PAINT, YEL if i == 2 else shade(c, .8)); [cyl(s, (x+.12*math.cos(t), y+.12*math.sin(t), 2.03), (x+.12*math.cos(t), y+.12*math.sin(t), 2.05), .02, None, 6, PAINT, STEEL) for t in (0, 2.1, 4.2)]
        box(s, (x, y-.32, 1.50), (.26, .14, .28), PAINT, GUN, .015); label(s, (x, y-.39, 1.54), F_S, .20, f'P{i+1}', WHT, BLK, .09); box(s, (x, y-.395, 1.41), (.05, .01, .03), GREEN); pipe(s, [(x+.13, y-.32, 1.42), (x+.42, y-.32, 1.42), (x+.42, y-.32, .02)], .016, BLK)
        # suction from the floor in front, discharge up to the header behind
        pipe(s, [(x-.30, y-.10, .46), (x-.66, y-.10, .46), (x-.66, y-.10, .02)], .11, COLD); flange(s, (x-.50, y-.10, .46), EAST, .17, STEEL_); cbox(col, (x-.78, y-.22, 0), (x-.46, y+.02, .6)); pipe(s, [(x, y+.28, .50), (x, 2.42, .50), (x, 2.42, 2.62)], .11, HOT); flange(s, (x, y+.62, .50), NORTH, .17, STEEL_); flange(s, (x, 2.42, 1.05), UP, .17, STEEL_); flange(s, (x, 2.42, 1.45), UP, .17, STEEL_); cyl(s, (x, 2.42, 1.08), (x, 2.42, 1.42), .15, None, 16, PAINT, STEEL_); wheel(s, (x, 2.30, 1.25), SOUTH, .16, YEL); cyl(s, (x, 2.42, 1.85), (x, 2.28, 1.85), .012, None, 6, PAINT, STEEL); gauge(s, (x, 2.28, 1.85), F_S, UP, .09, (.55, .58, .5, .56)[i]); cbox(col, (x-.13, 1.7, 0), (x+.13, 2.6, .65)); cbox(col, (x-.16, 2.25, .6), (x+.16, 2.6, 2.6))
    pipe(s, [(2.35, 2.42, 2.99), (2.35, 2.42, 2.62), (11.2, 2.42, 2.62), (11.2, 2.42, 2.99)], .16, HOT); [flange(s, (x, 2.42, 2.62), EAST, .24, STEEL_) for x in (4.35, 8.35)]; [box(s, (x, 2.68, 2.62), (.06, .46, .06), PAINT, GUN) for x in (2.8, 6.35, 10.6)]; s.face([(5.9, 2.255, 2.56), (6.8, 2.255, 2.56), (6.8, 2.255, 2.68), (5.9, 2.255, 2.68)], PAINT, WHT); text(s, 'HOT RETURN', .085, (6.35, 2.2535, 2.62), F_S, UP, PAINT, HOT, 1)
def exchangers(s, col):
    a, b = 3.55, 8.05; y = HXY; cbox(col, (a-.35, WALL_Y, 0), (b+.35, y+.42, 2.0))
    for z, c in ((.70, BAREM), (1.55, BUFF)):
        E = [(.32*math.cos(t), .34*math.sin(t)) for t in [math.pi/2*i/7 for i in range(8)]]; rev(s, [(a-p, q) for p, q in E]+[(b+p, q) for p, q in E[::-1]], y, z, c, 32)
        for x in (a, b-.09): rev(s, [(x, .30), (x, .42), (x+.09, .42), (x+.09, .30)], y, z, STEEL_, 32); bolts(s, x-.02, y, z, .38, 20, .13, .014)
        for x in (a+1.1, a+2.2, a+3.3): rev(s, [(x, .33), (x, .352), (x+.05, .352), (x+.05, .33)], y, z, STEEL, 32)
    for x in (a+.6, b-.6): box(s, (x, y, .20), (.16, .62, .40), PAINT, GUN, .01); box(s, (x, y, 1.12), (.14, .52, .24), PAINT, GUN, .01)
    for x, c in ((a+.35, HOT), (b-.35, COLD)): pipe(s, [(x, y, 1.86), (x, y, 2.99)], .10, c); flange(s, (x, y, 2.05), UP, .17, STEEL_)
    for x, k in ((5.15, .5), (6.45, .58)): cyl(s, (x, y+.33, 1.55), (x, y+.40, 1.55), .012, None, 6, PAINT, STEEL); gauge(s, (x, y+.40, 1.55), F_N, UP, .10, k)
    label(s, (5.8, y+.350, 1.55), F_N, .62, 'COOLER 1', WHT, BLK, .09); label(s, (5.8, y+.350, .70), F_N, .62, 'COOLER 2', WHT, BLK, .09); pipe(s, [(a-.02+.6, y+.34, .55), (a+.58, y+.46, .55), (a+.58, y+.46, .02)], .022, COLD)
def stores(s, col):
    a, b = 8.75, 10.45; y = WALL_Y; cbox(col, (a, y, 0), (b, y+.46, 2.1)); k = random.Random(3); [box(s, (x, q, 1.05), (.04, .04, 2.1), PAINT, ORNG) for x in (a, b) for q in (y+.04, y+.44)]
    for j, z in enumerate((.12, .58, 1.04, 1.50, 1.96)):
        box(s, ((a+b)/2, y+.24, z), (b-a, .44, .03), PAINT, STEEL_)
        if j == 4: continue
        if j == 0: [cyl(s, (a+.25+i*.40, y+.24, z+.02), (a+.25+i*.40, y+.24, z+.36), .13, None, 16, PAINT, c) for i, c in enumerate((OIL, HOT, COLD, OIL))]; continue
        for i in range(5): x = a+.18+i*.335; c = (ORNG, COLD, YEL, HOT, BLUEG)[(i*2+j) % 5]; [box(s, p, q, PAINT, c) for p, q in (((x, y+.24, z+.03), (.29, .38, .02)), ((x-.14, y+.24, z+.12), (.014, .38, .20)), ((x+.14, y+.24, z+.12), (.014, .38, .20)), ((x, y+.43, z+.09), (.29, .014, .13)), ((x, y+.06, z+.12), (.29, .014, .20)))]; box(s, (x, y+.439, z+.09), (.14, .004, .05), PAINT, WHT); [cyl(s, p, p+V((k.uniform(-.05, .05), .02, .03)), .018, None, 6, PAINT, k.choice((STEEL, OCH, GUN))) for p in [V((x+k.uniform(-.09, .09), y+.24+k.uniform(-.1, .1), z+k.uniform(.05, .14))) for _ in range(7)]]
    [rev(s, [(x-.05, .06), (x-.05, .17), (x+.05, .17), (x+.05, .06), (x-.05, .06)], y+.24, 2.15, c, 20) for x, c in ((9.0, BLK), (9.14, HOT), (9.28, BLK))]; box(s, (10.0, y+.24, 2.08), (.55, .32, .20), PAINT, (.45, .33, .18)); text(s, 'MISC', .10, (10.0, y+.402, 2.08), F_N, UP, PAINT, BLK, 1)
def defenders(s, x, y, z, c):
    """ear defenders hanging from a hook"""
    P = [V((x+.085*math.cos(t), y, z-.02+.10*math.sin(t))) for t in [math.pi*i/10 for i in range(11)]]; [cyl(s, p, q, .008, None, 6, PAINT, BLK, False) for p, q in zip(P, P[1:])]; [(cyl(s, (x+k*.05, y, z-.06), (x+k*.10, y, z-.06), .045, .04, 14, PAINT, c), cyl(s, (x+k*.035, y, z-.06), (x+k*.05, y, z-.06), .04, None, 14, CLOTH, BLK)) for k in (-1, 1)]
def helmet(s, x, y, z, c, a=0.): turned(s, x, y, a, z); blob(s, (0, 0, .02), (.115, .14, .125), PAINT, c, 1, 16); cyl(s, (0, 0, .015), (0, 0, .03), .145, .135, 18, PAINT, c); box(s, (0, -.03, .12), (.03, .19, .05), PAINT, shade(c, .85), .01); s.mat(M())
def safety(s, col):
    y = WALL_Y; box(s, (2.05, y+.02, 1.62), (1.55, .04, .30), PAINT, (.13, .19, .17)); [(cyl(s, (1.45+i*.30, y+.03, 1.68), (1.45+i*.30, y+.13, 1.70), .010, None, 6, PAINT, STEEL), defenders(s, 1.45+i*.30, y+.10, 1.60, (HOT, YEL, HOT, YEL, HOT)[i])) for i in range(5) if i != 3]; label(s, W(2.05, 1.94, .001), F_N, 1.55, 'EAR DEFENDERS   TAKE ONE', YEL, BLK, .085); box(s, (2.05, y+.16, 2.16), (1.55, .30, .03), PAINT, STEEL_); [helmet(s, 1.50+i*.36, y+.17, 2.18, c) for i, c in enumerate((WHT, YEL, YEL, ORNG))]
    solid(s, col, (1.25, y, 0), (1.75, y+.26, 1.02), PAINT, HOT, .02); text(s, 'FOAM', .13, (1.50, y+.263, .80), F_N, UP, PAINT, WHT, 1); cyl(s, (2.12, y+.16, .06), (2.12, y+.16, .56), .085, None, 16, PAINT, HOT); cyl(s, (2.12, y+.16, .56), (2.12, y+.16, .66), .085, .03, 16, PAINT, HOT); limb(s, [(2.12, y+.16, .68), (2.22, y+.20, .66), (2.24, y+.20, .30)], .014, BLK, BLK); cbox(col, (2.02, y, 0), (2.34, y+.30, .7)); box(s, (2.62, y+.05, 1.0), (.40, .10, .30), PAINT, WHT, .015); obox(s, V((2.62, y+.102, 1.0)), WEST, UP, NORTH, .09, .03, .004, PAINT, (.05, .40, .16)); obox(s, V((2.62, y+.102, 1.0)), WEST, UP, NORTH, .03, .09, .005, PAINT, (.05, .40, .16))
def fan(s, col):
    Y, Z, R = FAN; x1 = HX-.05; cbox(col, (x1-.62, Y-R-.2, 0), (x1, Y+R+.2, 3.0)); a = x1-.60; n = 40; at = lambda x, r, i: V((x, Y+r*math.cos(2*math.pi*i/n), Z+r*math.sin(2*math.pi*i/n)))
    # square housing with a round mouth
    H = R+.17; sq = lambda i: (lambda c, q: V((a, Y+H*max(-1, min(1, c*1.4142/max(.7071, max(abs(c), abs(q)))*.7071)), Z+H*max(-1, min(1, q*1.4142/max(.7071, max(abs(c), abs(q)))*.7071)))))(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n))
    for i in range(n): s.face([sq(i), sq(i+1), at(a, R, i+1), at(a, R, i)][::-1], PAINT, (.36, .42, .37)); s.face([at(a, R, i), at(x1-.03, R, i), at(x1-.03, R, i+1), at(a, R, i+1)], PAINT, (.12, .14, .15))
    for lo, hi in (((a, Y-H, Z+H), (x1, Y+H, Z+H)), ((a, Y-H, Z-H), (x1, Y+H, Z-H))): z = lo[2]; f = [(a, Y-H, z), (x1, Y-H, z), (x1, Y+H, z), (a, Y+H, z)]; s.face(f if z > Z else f[::-1], PAINT, (.30, .35, .31))
    for k in (-1, 1): y = Y+k*H; f = [(a, y, Z-H), (x1, y, Z-H), (x1, y, Z+H), (a, y, Z+H)]; s.face(f if k < 0 else f[::-1], PAINT, (.30, .35, .31))
    box(s, ((a+x1)/2, Y, .10), (x1-a, 2*H-.1, .20), PAINT, CONC); s.face([at(x1-.03, R, i) for i in range(n)][::-1], PAINT, (.03, .045, .06)); [s.face([at(x1-.036, .95, i), at(x1-.036, .62, i), at(x1-.036, .62, i+1), at(x1-.036, .95, i+1)][::-1], STRIP) for i in range(n) if i % 10 not in (0, 9)]
    for q in range(4): t = math.pi*q/4+.39; d = V((0, math.cos(t), math.sin(t))); cyl(s, V((x1-.10, Y, Z))-d*R, V((x1-.10, Y, Z))+d*R, .025, None, 8, PAINT, GUN, False)
    cyl(s, (x1-.20, Y, Z), (x1-.04, Y, Z), .20, None, 20, PAINT, GUN)
    # wire guard
    for r in (.18, .42, .66, .90, 1.12): [cyl(s, at(a-.05, r, i), at(a-.05, r, i+2), .010, None, 5, PAINT, YEL, False) for i in range(0, n, 2)]
    for i in range(0, n, 5): cyl(s, at(a-.05, .18, i), at(a-.05, R+.03, i), .012, None, 6, PAINT, YEL, False); cyl(s, at(a-.05, R+.03, i), at(a, R+.03, i), .018, None, 6, PAINT, STEEL)
    text(s, 'AIR 6', .20, (a-.003, Y-H+.32, Z+H-.14), F_W, UP, PAINT, WHT, 1); display(s, 'life', (x1, 1.62, 1.62), F_W, UP, .52, .52, 5); label(s, (x1, 1.62, 2.02), F_W, .50, 'AIR', YEL, BLK, .09)
def hatch(s, col):
    """service duct low in the end wall"""
    x = -HX+.05; y0, y1, z0, z1 = -2.05, -1.15, .22, 1.02; o = x+.34; dk = (.025, .028, .03)
    for a, b, c, d in ((y0-.07, y1+.07, z1, z1+.07), (y0-.07, y1+.07, z0-.07, z0), (y0-.07, y0, z0, z1), (y1, y1+.07, z0, z1)): solid(s, col, (x, a, c), (o, b, d), PAINT, STEEL_)
    s.face([(x+.004, y0, z0), (x+.004, y1, z0), (x+.004, y1, z1), (x+.004, y0, z1)], PAINT, dk); cbox(col, (x, y0, z0), (o, y1, z1)); label(s, (x, -1.60, 1.30), F_E, .92, 'CRAWLWAY 14', YEL, BLK, .09); [cyl(s, (x+.05, -1.6+k*.62, .3), (x+.05, -1.6+k*.62, 2.9), .03, None, 8, PAINT, (OCH, STEEL)[k > 0]) for k in (-1, 1)]
    text(s, '2', 1.1, (x+.004, .75, 1.75), F_E, UP, PAINT, YEL, 3); box(s, (x+.02, 2.2, 1.70), (.04, .62, .82), PAINT, WHT); [box(s, (x+.045, 2.2, 1.95-.10*i), (.006, .48-.12*(i % 3), .018), PAINT, GREY) for i in range(6)]; text(s, 'RULES', .10, (x+.041, 2.2, 2.03), F_E, UP, PAINT, HOT, 1)
def bench(s, col):
    a, b = -1.62, 1.92; y0 = 2.28; solid(s, col, (a, y0, .84), (b, Y1, .90), PAINT, (.38, .24, .12)); box(s, ((a+b)/2, y0-.004, .87), (b-a, .012, .062), PAINT, STEEL); [solid(s, col, (x, y0+.04, 0), (x+.62, Y1, .84), PAINT, BLUEG, .01) for x in (a+.02, b-.64)]
    for x in (a+.33, b-.33): [(box(s, (x, y0+.034, .13+i*.20), (.57, .02, .18), PAINT, shade(BLUEG, 1.35), .005), box(s, (x, y0+.015, .17+i*.20), (.26, .02, .02), PAINT, STEEL)) for i in range(4)]
    x = 1.35; box(s, (x, y0+.10, .93), (.17, .17, .06), PAINT, COLD, .01); box(s, (x, y0+.15, 1.01), (.16, .07, .13), PAINT, COLD, .01); box(s, (x, y0+.01, 1.01), (.16, .05, .13), PAINT, COLD, .01); box(s, (x, y0+.045, 1.06), (.14, .02, .03), PAINT, STEEL); cyl(s, (x, y0-.13, .99), (x, y0+.05, .99), .014, None, 8, PAINT, STEEL); cyl(s, (x-.09, y0-.12, .99), (x+.09, y0-.12, .99), .008, None, 6, PAINT, STEEL)
    limb(s, [(-1.35, 2.78, .90), (-1.30, 2.70, 1.30), (-1.02, 2.55, 1.48)], .016, YEL, GUN); bell(s, (-1.02, 2.55, 1.50), (-.96, 2.50, 1.38), .03, .10, 16, PAINT, YEL, WHT); cyl(s, (-.985, 2.52, 1.42), (-.980, 2.516, 1.41), .06, None, 12, BAY, OFF)
    stool(s, -.35, 1.95, BLK, .62); k = random.Random(4); [bottle(s, -.05+i*.10, 2.80, .90, k.uniform(.14, .22), .035, c, BLK) for i, c in enumerate((OIL, HOT, OIL, COLD))]
def crane(s):
    y = TY; [box(s, (0, y, z), (2*HX-1.6, w_, .025), PAINT, YEL) for z, w_ in ((3.05, .20), (3.27, .20))]; box(s, (0, y, 3.16), (2*HX-1.6, .03, .20), PAINT, shade(YEL, .8)); text(s, '2 TONNES', .11, (1.0, y-.0165, 3.16), F_S, UP, PAINT, BLK, 1)
def hoist(s, x, drop):
    y = TY; [cyl(s, (x+a, y+b*.05, 3.03), (x+a, y+b*.09, 3.03), .05, None, 12, PAINT, GUN) for a in (-.16, .16) for b in (-1, 1)]; box(s, (x, y, 2.86), (.46, .28, .26), PAINT, ORNG, .03); cyl(s, (x+.23, y, 2.86), (x+.40, y, 2.86), .11, None, 16, PAINT, GUN); z = 2.73; n = int((z-drop)/.05)
    for i in range(n): q = z-(i+.5)*.05; box(s, (x, y, q), (.034, .009, .056) if i % 2 else (.009, .034, .056), PAINT, STEEL)
    box(s, (x, y, drop-.05), (.10, .08, .12), PAINT, YEL, .015); P = [V((x, y, drop-.10))]+[V((x+.055*math.cos(t), y, drop-.19+.055*math.sin(t))) for t in [1.57-i*.5 for i in range(9)]]; [cyl(s, p, q, .014, None, 8, PAINT, STEEL) for p, q in zip(P, P[1:])]; limb(s, [(x+.12, y, 2.74), (x+.12, y-.05, 1.55)], .008, BLK, BLK); box(s, (x+.12, y-.05, 1.45), (.07, .05, .20), PAINT, YEL, .012); [cyl(s, (x+.12, y-.075, 1.50-i*.06), (x+.12, y-.085, 1.50-i*.06), .016, None, 10, (GREEN, RED)[i], OFF) for i in range(2)]

# ================================================================== PARTS THAT TURN: name says the axis (engine axes) and tenths of a radian per second
def blades(s):
    R = FAN[2]-.05; cyl(s, (-.16, 0, 0), (.10, 0, 0), .20, None, 24, PAINT, YEL); blob(s, (-.16, 0, 0), (.09, .20, .20), PAINT, YEL, 1, 20)
    for i in range(7):
        t0 = 2*math.pi*i/7
        def f(u, v): r = lerp(.17, R, v); tw = lerp(.95, .38, v); c = lerp(.30, .46, v**.7)*(1-.35*max(0, v-.8)/.2); q = (u-.5)*c; t = t0+q*math.cos(tw)/max(r, .25)+.18*v; return V((-q*math.sin(tw)-.03*math.sin(math.pi*u), r*math.cos(t), r*math.sin(t)))
        cloth_p(s, f, 5, 7, (.42, .45, .47) if i else ORNG)
def cloth_p(s, f, nu, nv, c, gap=.014):
    g = lambda u, v: f(u, v)
    def back(u, v): u = 1-u; e = .01; a = f(min(1, u+e), v)-f(max(0, u-e), v); b = f(u, min(1, v+e))-f(u, max(0, v-e)); return f(u, v)-a.cross(b).normalized()*gap
    surf(s, g, nu, nv, PAINT, c); surf(s, back, nu, nv, PAINT, shade(c, .8))
def shaft(s): rev(s, [(-.42, .09), (-.12, .09), (-.12, .20), (-.02, .20), (-.02, .17), (.02, .17), (.02, .20), (.12, .20), (.12, .09), (.42, .09)], 0, 0, BAREM, 28); bolts(s, -.15, 0, 0, .155, 8, .30, .018, GUN); [box(s, (x, .0, .092), (.24, .05, .012), PAINT, ORNG) for x in (-.27, .27)]; [box(s, (x, 0, .200), (.09, .07, .012), PAINT, ORNG) for x in (-.07, .07)]
def coupling(s): cyl(s, (0, 0, -.18), (0, 0, .18), .045, None, 14, PAINT, BAREM, False); cyl(s, (0, 0, -.07), (0, 0, -.01), .11, None, 20, PAINT, BAREM); cyl(s, (0, 0, .01), (0, 0, .07), .11, None, 20, PAINT, BAREM); [cyl(s, (.08*math.cos(t), .08*math.sin(t), -.09), (.08*math.cos(t), .08*math.sin(t), .09), .012, None, 6, PAINT, GUN) for t in (0, 1.571, 3.142, 4.712)]; box(s, (.105, 0, 0), (.02, .05, .13), PAINT, ORNG); box(s, (.04, 0, .13), (.02, .03, .08), PAINT, ORNG)
SPIN = [('Spin_X_22_Fan', blades, (HX-.36, FAN[0], FAN[1])), ('Spin_X_90_Shaft', shaft, (-7.03, TY, TZ))]+[(f'Spin_Y_{70+4*i}_Pump{i+1}', coupling, (x, PY, .90)) for i, x in enumerate(PUMPS)]
shutter = cabin.shutter; BLINDS = True          # some of these rooms have windows that don't see out

# ================================================================== SETTINGS
def chest(s, x, y, a, open_=0):
    """red tool chest on wheels"""
    turned(s, x, y, a); [castor(s, p*.30, q*.17) for p in (-1, 1) for q in (-1, 1)]; box(s, (0, 0, .52), (.74, .46, .78), PAINT, HOT, .015); box(s, (0, 0, .92), (.78, .50, .03), PAINT, BLK, .01); z = .19
    for i, h in enumerate((.20, .16, .12, .10, .10)): out = .26 if i in ((3,), (1, 4))[open_-1] and open_ else 0; box(s, (0, .235+out/2, z+h/2), (.68, .02+out, h-.012), PAINT, shade(HOT, 1.2)); box(s, (0, .252+out, z+h*.72), (.60, .016, .016), PAINT, STEEL); out and [cyl(s, (-.28+q*.07, .25, z+h+.0), (-.28+q*.07, .25+out*.8, z+h+.0), .010, None, 6, PAINT, STEEL) for q in range(9)]; z += h
    s.mat(M())
def spanner(s, x, y, z, a, L=.24, c=STEEL): turned(s, x, y, a, z); box(s, (0, 0, .006), (L, .022, .010), PAINT, c); [cyl(s, (k*L/2, 0, 0), (k*L/2, 0, .014), .026, None, 8, PAINT, c) for k in (-1, 1)]; [cyl(s, (k*L/2, 0, .0142), (k*L/2, 0, .0150), .013, None, 6, PAINT, BLK) for k in (-1, 1)]; s.mat(M())
def board(s, x, y, z, a): turned(s, x, y, a, z); box(s, (0, 0, .006), (.23, .32, .012), PAINT, (.42, .32, .22)); box(s, (0, -.01, .014), (.20, .28, .004), PAINT, WHT); box(s, (0, .14, .02), (.09, .03, .016), PAINT, STEEL); [box(s, (-.02, .08-i*.03, .0165), (.13, .006, .001), PAINT, GREY) for i in range(6)]; s.mat(M())
def cone(s, x, y): box(s, (x, y, .015), (.30, .30, .03), PAINT, BLK); [cyl(s, (x, y, a), (x, y, b), lerp(.115, .025, (a-.03)/.42), lerp(.115, .025, (b-.03)/.42), 16, PAINT, c, b > .44) for a, b, c in ((.03, .17, ORNG), (.17, .27, WHT), (.27, .45, ORNG))]
def grille(s, m, o): old = s.M; s.mat(m); [box(s, (0, 0, k*.37), (.03, .90, .06), PAINT, STEEL_) for k in (-1, 1)]; [box(s, (0, k*.42, 0), (.03, .06, .70), PAINT, STEEL_) for k in (-1, 1)]; [box(s, (0, 0, -.28+i*.08), (.02, .80, .03), PAINT, GUN) for i in range(8)]; [cyl(s, (.015, a*.42, b*.37), (.024, a*.42, b*.37), .014, None, 6, PAINT, OCH) for a in (-1, 1) for b in (-1, 1)]; s.mat(old)
def radio(s, x, y, z, a): turned(s, x, y, a, z); box(s, (0, 0, .09), (.34, .11, .18), PAINT, HOT, .02); [cyl(s, (k*.10, -.055, .08), (k*.10, -.062, .08), .055, None, 16, PAINT, BLK) for k in (-1, 1)]; box(s, (0, -.057, .145), (.12, .006, .03), GREEN); cyl(s, (.14, .02, .18), (.22, .02, .50), .004, None, 5, PAINT, STEEL); s.mat(M())
def deckchair(s, x, y, a):
    turned(s, x, y, a); [cyl(s, p, q, .016, None, 8, PAINT, (.45, .28, .13)) for k in (-.27, .27) for p, q in (((k, .42, .02), (k, -.48, 1.0)), ((k, -.36, .02), (k, .34, .42)))]; [cyl(s, (-.28, p, z), (.28, p, z), .016, None, 8, PAINT, (.45, .28, .13)) for p, z in ((-.48, 1.0), (.34, .42), (.42, .03), (-.36, .03))]
    f = lambda u, v: V(((u-.5)*.48, lerp(.34, -.48, v), lerp(.42, 1.0, v)-.26*math.sin(math.pi*v**.75))); [cloth(s, lambda u, v: f(lerp(i/5, (i+1)/5, u), v), 2, 10, (WHT, COLD)[i % 2]) for i in range(5)]; s.mat(M())
def rotor(s, x0, x1, y, z):
    rev(s, [(x0, 0), (x0, .05), (x1, .05), (x1, 0)], y, z, BAREM, 18)
    for i in range(6):
        x = lerp(x0, x1, (i+1)/7); r = .15+.025*i; rev(s, [(x-.03, .05), (x-.03, r*.62), (x+.03, r*.62), (x+.03, .05)], y, z, STEEL_, 24); n = 20
        for q in range(n): t = 2*math.pi*q/n; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); f = [V((x-.022, y, z))+d*r*.6-e*.008, V((x+.022, y, z))+d*r*.6+e*.008, V((x+.018, y, z))+d*r+e*.022, V((x-.018, y, z))+d*r-e*.0]; s.face(f, PAINT, BAREM); s.face([p-e*.002 for p in f[::-1]], PAINT, STEEL)
def setting(s, kind):
    k = random.Random('mach'+kind); T = .90; gr = lambda: grille(s, M.Translation((-HX+.40, -1.60, .62)), 0)
    if kind == 'A':
        gr(); hoist(s, 2.35, 2.55); board(s, .55, 2.50, T, .2); mug(s, -.45, 2.42, T, ORNG); radio(s, .70, 2.76, T, .1); [spanner(s, -.9+i*.07, 2.45, T, 1.45+.03*i, .16+.02*i) for i in range(5)]; deckchair(s, 1.75, 1.55, 2.5); book(s, 1.42, 1.52, .006, .8, COLD); mug(s, 2.18, 1.15, .002, WHT); plant(s, .28, 2.74, T, .30, k)
        chest(s, -11.45, 2.35, -math.pi/2); cat(s, -8.95, TY-.06, 2.202); boots(s, 10.85, WALL_Y+.25, BLK, .1); boots(s, 11.15, WALL_Y+.25, (.30, .20, .08), -.1)
    elif kind == 'B':
        grille(s, M.Translation((-HX+.24, -.62, .50)) @ M.Rotation(-.25, 4, 'Y'), 0); cat(s, -HX+.22, -1.62, .225); hoist(s, 1.0, 1.75)
        for x in (5.05, 7.0): [cyl(s, (x, -.55+b*.26, 0), (x, -.55+b*.05, .74), .022, None, 8, PAINT, YEL) for b in (-1, 1)]; [cyl(s, (x-.18, -.55+b*.26, .02), (x+.18, -.55+b*.26, .02), .022, None, 8, PAINT, YEL) for b in (-1, 1)]; box(s, (x, -.55, .77), (.10, .22, .06), PAINT, GUN); box(s, (x, -.55, .815), (.08, .14, .03), CLOTH, (.40, .20, .10))
        rotor(s, 4.75, 7.30, -.55, .88); cloth(s, lambda u, v: V((lerp(4.3, 7.6, u), lerp(-1.18, .02, v), .012+.008*math.sin(11*u+5*v))), 14, 6, (.10, .20, .34), .004)
        for i in range(8): spanner(s, 4.65+i*.13, -.98, .024, 1.5+.05*(i % 3), .14+.02*i)
        [cyl(s, (5.9+i*.12, -1.0+.05*(i % 2), .022), (5.9+i*.12, -1.0+.05*(i % 2), .055), .030, None, 6, PAINT, (STEEL, OCH)[i % 2]) for i in range(10)]
        chest(s, 8.35, -.75, math.pi/2+.2, 2); [cone(s, x, y) for x, y in ((3.95, -1.0), (3.95, .05), (8.0, .15))]
        x, y = 4.15, -.45; [cyl(s, (x+.30*math.cos(t), y+.30*math.sin(t), .01), (x, y, .60), .012, None, 6, PAINT, YEL) for t in (0.3, 2.4, 4.5)]; cyl(s, (x, y, .55), (x, y, 1.55), .014, None, 8, PAINT, STEEL); [(box(s, (x, y+q*.16, 1.60), (.08, .26, .20), PAINT, YEL, .012), box(s, (x+.044, y+q*.16, 1.60), (.006, .21, .15), BAY)) for q in (-1, 1)]
        label(s, (PUMPS[2], PY-.42, 1.02), F_S, .34, 'DO NOT START', HOT, WHT, .042)
        board(s, .3, 2.48, T, -.3); mug(s, -.4, 2.45, T, BLUEG); mug(s, .95, 2.60, T, WHT); [helmet(s, .62, 2.62, T, YEL, .5)]; [blob(s, (-.85+.16*i, 2.50+.05*i, T+.02), (.10, .07, .022), CLOTH, (.52, .20, .10), .8, 10) for i in range(2)]
    else:
        gr(); hoist(s, -1.2, 2.55); x, y = 4.13, HXY+.52; pd = lambda z, m, o=(0, 0), g=1.: s.face([(x+.35+o[0]+(.85+.16*math.sin(3*t)+.09*math.sin(5*t+1))*math.cos(t)*g, y+.55+o[1]+(.46+.10*math.sin(2*t+.6)+.05*math.sin(7*t))*math.sin(t)*g, z) for t in [2*math.pi*i/40 for i in range(40)]], *m); pd(.009, (PAINT, (.055, .065, .07)), g=1.05); pd(.013, (GLASS,))
        cyl(s, (x, y+.14, .015), (x, y+.14, .30), .11, .15, 20, PAINT, COLD, False); cyl(s, (x, y+.14, .30), (x, y+.14, .015), .143, .105, 20, PAINT, COLD, False); cyl(s, (x, y+.14, .20), (x, y+.14, .21), .13, None, 20, WATER, OFF)
        [rev(s, [(x-.16+i*.055, .345), (x-.16+i*.055, .358+.004*(i % 2)), (x-.105+i*.055, .358+.004*(i % 2)), (x-.105+i*.055, .345)], HXY, .70, (.60, .60, .62), 24) for i in range(7)]; [blob(s, (x+.02, y-.10, z), (.009, .009, .014), WATER, OFF, 1, 6) for z in (.40, .47)]
        turned(s, 5.35, -1.25, .25); extrude(s, [(-.16, -.14, 0), (.16, -.14, 0), (.12, -.012, .62), (-.12, -.012, .62)], (0, .012, 0), PAINT, YEL); extrude(s, [(-.16, .128, 0), (.16, .128, 0), (.12, 0, .62), (-.12, 0, .62)], (0, .012, 0), PAINT, YEL)
        for q in (-1, 1): text(s, 'WET', .10, (0, q*.093, .27), V((-q, 0, 0)), V((0, -q*.128, .62)).normalized(), PAINT, BLK, 1)
        s.mat(M())
        [cyl(s, (3.02, WALL_Y+.62, .05), (3.02, WALL_Y+.24, 1.50), .014, None, 8, PAINT, (.45, .28, .13))]; blob(s, (3.02, WALL_Y+.64, .07), (.15, .10, .06), CLOTH, WHT, .8, 12); cone(s, 6.1, -1.55); cone(s, 3.55, -1.05); chest(s, 7.0, -1.35, .2, 1); [spanner(s, 6.85+.09*i, -1.35, .94, 1.2+.2*i, .18) for i in range(3)]
        rl = [V((5.75+.24*math.cos(t)*(1-.02*t), -.45+.24*math.sin(t)*(1-.02*t), .03+.006*t)) for t in [i*.45 for i in range(44)]]; [cyl(s, p, q, .018, None, 6, PAINT, (.10, .34, .16), False) for p, q in zip(rl, rl[1:])]
        # hammock behind the turbine, out of the chief's sight
        f = lambda u, v: V((lerp(-9.6, -7.2, u), 2.28+(v-.5)*.80*math.sin(math.pi*min(1, .12+.76*u)), 1.15-.55*math.sin(math.pi*u)+.55*abs(v-.5)**2*1.6)); cloth(s, f, 16, 8, ORNG, .01); [cyl(s, (a, 2.28, 1.16), (b, 2.90, 1.75), .010, None, 6, PAINT, WHT) for a, b in ((-9.6, -10.3), (-7.2, -6.5))]; blob(s, (-9.05, 2.28, .96), (.20, .22, .07), CLOTH, WHT, .7, 14); book(s, -8.2, 2.28, .72, 1.2, HOT); mug(s, .4, 2.5, T, HOT); mug(s, -.6, 2.6, T, WHT); board(s, 0, 2.45, T, .1); cat(s, .95, 2.62, T)
LAMPS = [((-10.2, -1.2, 2.75), .8, 7, 'c'), ((-6.8, -1.2, 2.75), .9, 7, 'c'), ((-3.2, -1.3, 2.7), .9, 7, 'c'), ((-9.4, 2.3, 2.6), .8, 6, 'a'), ((-4.6, 2.3, 2.6), .7, 6, 'a'), ((0, -.6, 2.8), .9, 7, 'c'), ((-.2, 2.2, 1.9), .5, 4.5, 'w'), ((3.6, -.8, 2.75), .9, 7, 'c'), ((7.2, -.8, 2.75), .9, 7, 'c'), ((6.3, 2.2, 2.2), .5, 5.5, 'a'), ((10.5, -.3, 1.6), .8, 6, 'f')]
VIEWS = {'door': ((-.5, -2.6, 1.7), (-3.4, .8, 1.2), 14, 0), 'turbine': ((-2.0, -1.9, 1.75), (-7.6, .5, 1.2), 15, 0), 'fan': ((2.6, -.2, 1.7), (11, -.2, 1.35), 15, 0), 'strip': ((2.9, -1.7, 1.75), (6.8, .1, .95), 16, 1), 'leak': ((3.0, .1, 1.65), (5.3, -2.4, .7), 17, 2), 'panel': ((-2.0, -.9, 1.65), (-4.2, -2.9, 1.45), 15, 0), 'hatch': ((-9.1, -1.0, 1.5), (-11.8, -1.45, .8), 18, 1), 'bench': ((.2, .3, 1.65), (.4, 2.8, 1.1), 17, 0), 'hammock': ((-10.9, 2.5, 1.6), (-7.8, 2.0, .9), 16, 2), 'back': ((10.4, -.9, 1.75), (2, .4, 1.1), 15, 1)}
