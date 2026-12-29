"""Gym: a climbing wall and boxing ring at one end, a pull-up frame opposite the door, running machines at the windows, free weights at the other end.
Room space as in mess.py, x from -11.85 to 11.85. Two settings (A training day, B fight night), one for each of the two gyms. SPIN lists the parts that turn or swing."""
import mess
from mess import *
from lounge import cloth, extrude, pillow
from medbay import limb, bottle
from mach import rev, label
HX = 11.85; WINX = [1.6*i for i in range(-4, 6)]; WALL_Y = -HY+.06; Y1 = HY-.08; VARIANTS = 'AB'
RUB = (.050, .055, .062); PALE_ = (.60, .65, .68); ORNG = (.80, .27, .03); REDG = (.62, .05, .03); BLUEG = (.04, .17, .50); DKB = (.05, .08, .14); STEEL_ = (.36, .38, .41); WOOD = (.52, .32, .15); LIME = (.42, .60, .08); CANV = (.62, .66, .68); LEATHER = (.30, .10, .04); CHROME = (.62, .64, .66)
COLOUR = {'n': [.95, .97, 1], 'w': [1, .84, .62], 'o': [1, .55, .22], 'b': [.50, .74, 1]}
RX, RY, RH, RZ = -6.55, .76, 2.04, .44; RUN = (2.3, 3.4, 4.5); BIKES = (5.55, 6.45); ROW = 7.65; BAGS = ((-3.45, .15), (-3.45, 1.65)); RIG = (-2.15, 1.25, 1.95, 2.72); LIFT = (10.25, -1.35)
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))
def tube(s, pts, r, c, n=8, mat=PAINT): P = [V(p) for p in pts]; [cyl(s, p, q, r, None, n, mat, c) for p, q in zip(P, P[1:])]
def ring(s, o, a, b, R, r, c, n=20, mat=PAINT): o, a, b = V(o), V(a), V(b); tube(s, [o+a*R*math.cos(2*math.pi*i/n)+b*R*math.sin(2*math.pi*i/n) for i in range(n+1)], r, c, 6, mat)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, PALE_, ORNG, (CLOTH, RUB), SKIN); windows(s, col, HX, WINX, PALE_, STEEL_, SKIN)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-8.0, -4.8, -1.6, 1.6, 4.8, 8.0], ((.40, .43, .46), DKB, ORNG), (MECH, (.24, .26, .29)), ((-1.88, .10, STEEL), (1.78, .12, STEEL)), SKIN)
    floor(s); paint(s); climb(s, col); boxing(s, col); bags(s, col); lockers(s, col); bars(s, col); rig(s, col); cardio(s, col); water(s, col); weights(s, col); lifting(s, col); bench_press(s, col); end(s, col)
def floor(s):
    k = random.Random(5)
    for i in range(-11, 12): quad(s, i-.004, -HY+.1, i+.004, HY-.1, .002, PAINT, (.02, .022, .025))
    for j in range(-2, 3): quad(s, -HX+.1, j-.004, HX-.1, j+.004, .002, PAINT, (.02, .022, .025))
    for i in range(520): x, y, r, a = k.uniform(-11.6, 11.6), k.uniform(-2.8, 2.8), k.uniform(.008, .02), k.uniform(0, 6); s.face([(x+r*math.cos(a+q*2.1), y+r*math.sin(a+q*2.1), .003) for q in range(3)], PAINT, k.choice((ORNG, PALE_, BLUEG, PALE_)))
    for x0, x1, y0, y1 in ((1.55, 8.55, .62, .68), (-10.0, 8.55, -2.02, -1.96)):                       # walkway edges
        if x0 < 0: quad(s, .9, y0, x1, y1, .005, PAINT, ORNG)
        else: quad(s, x0, y0, x1, y1, .005, PAINT, ORNG)
    text(s, 'RUN', .42, (2.6, .22, .005), EAST, NORTH, PAINT, ORNG, 2); text(s, 'LIFT', .42, (7.6, .22, .005), EAST, NORTH, PAINT, ORNG, 2); text(s, 'FIGHT', .42, (-3.2, -1.55, .005), EAST, NORTH, PAINT, ORNG, 2)
def paint(s):
    """dark lower wall with slanting orange bars, a big slogan and a line under the windows"""
    for a, b in ((-HX+.05, -.75), (.75, HX-.05)):
        box(s, ((a+b)/2, WALL_Y+.006, .60), (b-a, .012, 1.2), PAINT, DKB); box(s, ((a+b)/2, WALL_Y+.009, 1.22), (b-a, .018, .05), PAINT, ORNG)
    box(s, (0, Y1-.006, .55), (2*HX-.1, .012, 1.0), PAINT, DKB); box(s, (0, Y1-.009, 1.05), (2*HX-.1, .018, .05), PAINT, ORNG)
    text(s, 'SWEAT IS JUST COOLANT', .26, W(-4.0, 2.62)+NORTH*.003, F_N, UP, PAINT, DKB, 2)
def boxing(s, col):
    x, y, r, z = RX, RY, RH, RZ; solid(s, col, (x-r, y-r, 0), (x+r, y+r, z-.05), PAINT, DKB); box(s, (x, y, z-.03), (2*r+.06, 2*r+.06, .06), CLOTH, CANV, .02); i = r-.30
    text(s, 'PERIHELION BOXING', .22, (x-.45, y-r-.003, .20), F_S, UP, PAINT, WHT, 2); [box(s, (x+k*(r-.02), y-r-.004, .20), (.05, .008, .36), PAINT, ORNG) for k in (-1, 1)]
    text(s, 'SHIP FIRST', .20, (x+r+.003, y, .20), F_E, UP, PAINT, WHT, 2)
    n = 40; P = lambda R, a: (x+R*math.cos(a), y+R*math.sin(a)); T = [2*math.pi*q/n for q in range(n+1)]
    for a, b in zip(T, T[1:]): s.face([(*P(.62, a), z+.004), (*P(.70, a), z+.004), (*P(.70, b), z+.004), (*P(.62, b), z+.004)], PAINT, BLUEG)
    for q in range(5): a = math.pi/2+q*1.2566; s.face([(x, y, z+.004), (*P(.21, a-.628), z+.004), (*P(.54, a), z+.004), (*P(.21, a+.628), z+.004)], PAINT, ORNG)
    C = [(x+a*i, y+b*i) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; cs = (REDG, WHT, BLUEG, WHT)
    for (px, py), c in zip(C, cs):
        d = V((x-px, y-py, 0)).normalized(); cyl(s, (px, py, z), (px, py, z+1.42), .055, None, 14, PAINT, STEEL_); cyl(s, (px, py, z), (px, py, z+.03), .13, None, 14, PAINT, GUN); blob(s, (px, py, z+1.43), (.06, .06, .04), PAINT, c, 1, 10); obox(s, V((px, py, z+.87))+d*.17, V((-d.y, d.x, 0)), UP, d, .13, .46, .11, CLOTH, c, .03); text(s, 'P', .16, V((px, py, z+.95))+d*.283, V((-d.y, d.x, 0)), UP, PAINT, ORNG if c == WHT else WHT, 1)
        [cyl(s, V((px, py, h)), V((px, py, h))+V((0, 0, .04)), .075, None, 12, PAINT, GUN) for h in (z+.43, z+.72, z+1.01, z+1.30)]
    for (p, q) in zip(C, C[1:]+C[:1]):
        for h, c in zip((.45, .74, 1.03, 1.32), (BLUEG, WHT, WHT, REDG)): tube(s, [(*p, z+h), (*q, z+h)], .021, c, 8, CLOTH)
        for f in (.33, .67): m = V((lerp(p[0], q[0], f), lerp(p[1], q[1], f), 0)); box(s, m+UP*(z+.885), (.035, .035, .90), CLOTH, DKB)
    for a, b, c, d in ((x-r, x+r, y-r, y-i), (x-r, x+r, y+i, y+r), (x-r, x-i, y-r, y+r), (x+i, x+r, y-r, y+r)): cbox(col, (a, c, z-.05), (b, d, z+1.4))
    for j in range(2): solid(s, col, (x+1.0, y-r-.60+j*.30, 0), (x+1.9, y-r-.02, .15+j*.14), PAINT, STEEL_, .01); box(s, (x+1.45, y-r-.45+j*.30, .155+j*.14), (.82, .24, .012), CLOTH, RUB)
    # lamp frame
    zz = 2.93; [box(s, (x, y+k*1.0, zz), (2.2, .16, .10), PAINT, DKB, .01) or box(s, (x+k*1.0, y, zz), (.16, 1.84, .10), PAINT, DKB, .01) or box(s, (x, y+k*1.0, zz-.055), (1.9, .10, .015), BAY) or box(s, (x+k*1.0, y, zz-.055), (.10, 1.6, .015), BAY) for k in (-1, 1)]; [cyl(s, (x+a, y+b, zz), (x+a, y+b, 3.0 if abs(y+b) > 2 else 3.32), .012, None, 6, PAINT, STEEL) for a in (-1, 1) for b in (-1, 1)]
def bags(s, col):
    for x, y in BAGS: box(s, (x, y, 3.21), (.26, .26, .22), PAINT, STEEL_); cyl(s, (x, y, 3.04), (x, y, 3.11), .05, None, 10, PAINT, GUN); cbox(col, (x-.19, y-.19, .7), (x+.19, y+.19, 2.1))
    # speed ball platform and glove hooks on the wall
    x = -3.35; box(s, (x, WALL_Y+.03, 2.05), (.62, .06, .46), PAINT, STEEL_, .01); [tube(s, [(x+k*.24, WALL_Y+.05, 1.88), (x+k*.24, WALL_Y+.52, 2.14)], .018, GUN) for k in (-1, 1)]; cyl(s, (x, WALL_Y+.36, 2.15), (x, WALL_Y+.36, 2.20), .33, None, 28, PAINT, WOOD); cbox(col, (x-.33, WALL_Y, 1.8), (x+.33, WALL_Y+.55, 2.25))
    box(s, (-2.35, WALL_Y+.02, 1.62), (.95, .04, .10), PAINT, WOOD, .01)
    for i, c in enumerate((REDG, BLUEG, BLK)): q = -2.65+i*.30; cyl(s, (q, WALL_Y+.04, 1.62), (q, WALL_Y+.13, 1.64), .010, None, 6, PAINT, STEEL); [(tube(s, [(q, WALL_Y+.11, 1.63), (q+k*.06, WALL_Y+.11, 1.50)], .005, WHT, 4), glove(s, (q+k*.065, WALL_Y+.115, 1.40), c, k)) for k in (-1, 1)]
def glove(s, o, c, k=1, up=-1, sz=1.):
    """hanging boxing glove (up=1: fist upward)"""
    o = V(o); blob(s, o+V((0, 0, up*.07*sz)), (.062*sz, .060*sz, .085*sz), CLOTH, c, .9, 10); blob(s, o+V((-k*.055*sz, .015, up*.04*sz)), (.026*sz, .028*sz, .050*sz), CLOTH, shade(c, 1.15), 1, 8); cyl(s, o+V((0, 0, -up*.07*sz)), o, .046*sz, .05*sz, 10, CLOTH, WHT)
def climb(s, col):
    """climbing wall: flat facets, each hold standing on its facet"""
    k = random.Random(21); ny, nz = 7, 5; y0, y1, z0, z1 = -HY+.08, Y1-.02, .0, 2.98; x0 = -HX+.06
    G = [[V((x0+(.10 if j == 0 else .14+.42*(j/nz)**1.6*(.5+.5*math.sin(i*.9+.6))+k.uniform(0, .12)), lerp(y0, y1, i/ny)+(k.uniform(-.12, .12) if 0 < i < ny else 0), lerp(z0, z1, j/nz)+(k.uniform(-.08, .08) if 0 < j < nz else 0))) for j in range(nz+1)] for i in range(ny+1)]; tri = []
    for i in range(ny):
        for j in range(nz):
            a, b, c, d = G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]
            for t in (((a, b, c), (a, c, d)) if (i+j) % 2 else ((a, b, d), (b, c, d))): s.face(t, PAINT, shade((.34, .38, .42) if (i*3+j) % 7 else ORNG, k.uniform(.9, 1.1))); tri.append(t)
    top = [G[i][nz] for i in range(ny+1)]; [s.face([a, b, V((x0, b.y, z1)), V((x0, a.y, z1))], PAINT, GUN) for a, b in zip(top, top[1:])]
    for t in tri:
        n = (t[1]-t[0]).cross(t[2]-t[0]).normalized(); a = n.cross(UP).normalized(); b = a.cross(n)
        for q in range(2 if k.random() < .75 else 1):
            u, v = k.uniform(.15, .55), k.uniform(.15, .40); p = t[0]*(1-u-v)+t[1]*u+t[2]*v
            if p.z < .55 or p.z > 2.85: continue
            c = (REDG, YEL, LIME, BLUEG)[min(3, int((p.y+3)/1.5))] if k.random() < .8 else WHT; r = k.uniform(.060, .115); m = 7; w = k.uniform(.6, 1.); R = lambda f, e: [p+n*e+(a*math.cos(6.283*i/m)+b*w*math.sin(6.283*i/m))*r*f for i in range(m)]; lo, hi = R(1, .002), R(.62, r*.75); hi = [h+UP*r*.12 for h in hi]
            [s.face([lo[(i+1) % m], lo[i], hi[i], hi[(i+1) % m]], PAINT, c) for i in range(m)]; s.face(hi[::-1], PAINT, shade(c, 1.1)); cyl(s, p+n*r*.74, p+n*(r*.74+.012), .012, None, 6, PAINT, STEEL)
    cbox(col, (-HX+.05, -HY, 0), (-HX+.40, HY, 3.0))
    for i in range(3): a = lerp(y0, Y1, i/3); b = lerp(y0, Y1, (i+1)/3); box(s, (-10.88, (a+b)/2, .14), (1.26, b-a-.02, .28), CLOTH, (BLUEG, shade(BLUEG, .8), BLUEG)[i], .04); [box(s, (-10.248, (a+b)/2+e*.5, .14), (.004, .10, .03), PAINT, WHT) for e in (-1, 1)]
    cbox(col, (-11.5, -HY, 0), (-10.25, HY, .28)); bell(s, (-11.05, 1.9, 2.92), (-11.05, 1.9, 2.78), .03, .085, 16, PAINT, (.60, .40, .10), (.3, .2, .05)); cyl(s, (-11.05, 1.9, 2.90), (-11.05, 1.9, 3.0), .008, None, 6, PAINT, STEEL)
    label(s, W(-9.55, 2.32, .001), F_N, 1.55, 'CAUTION   GRAVITY IS ON', YEL, BLK, .085)
def bars(s, col):
    """wooden wall bars"""
    a, b = -10.05, -8.35; cbox(col, (a, WALL_Y, 0), (b, WALL_Y+.16, 2.2))
    for x in (a, (a+b)/2, b): box(s, (x, WALL_Y+.07, 1.10), (.05, .14, 2.2), PAINT, WOOD, .01)
    for i in range(12): cyl(s, (a, WALL_Y+.105, .18+i*.175), (b, WALL_Y+.105, .18+i*.175), .019, None, 8, PAINT, shade(WOOD, 1.25), False)
def lockers(s, col):
    a, w, n, h = -7.95, .46, 8, 1.95; f = WALL_Y+.44; solid(s, col, (a, WALL_Y, 0), (a+n*w, f, h), PAINT, STEEL_, .01); nm = ('REYES', 'OKAFOR', 'LIND', 'COOK', 'CHIEF', 'PARK', 'LOST', 'CAT')
    for i in range(n): x = a+(i+.5)*w; c = (BLUEG, ORNG)[i % 2] if i < 7 else LIME; box(s, (x, f+.006, h/2), (w-.025, .018, h-.10), PAINT, shade(c, .9), .005); box(s, (x-w*.32, f+.022, 1.02), (.025, .02, .12), PAINT, CHROME); [box(s, (x, f+.017, 1.62+q*.04), (w*.55, .004, .014), PAINT, BLK) for q in range(4)]; box(s, (x, f+.017, 1.45), (.30, .004, .08), PAINT, WHT); text(s, nm[i], .055, (x, f+.0195, 1.45), F_N, UP, PAINT, BLK, 1)
    k = random.Random(8); [(box(s, (a+.3+i*.62, WALL_Y+.22, h+.05), (.40, .30, .09), CLOTH, c, .03), box(s, (a+.3+i*.62, WALL_Y+.22, h+.13), (.38, .29, .07), CLOTH, shade(c, 1.1), .03)) for i, c in enumerate((WHT, WHT, ORNG, WHT))]; blob(s, (a+3.1, WALL_Y+.22, h+.14), (.14, .14, .14), PAINT, ORNG, 1, 16)
def rig(s, col):
    a, b, y, z = RIG
    for x in (a, b):
        for q in (y, Y1-.12): box(s, (x, q, z/2), (.08, .08, z), PAINT, DKB, .008); [box(s, (x, q-.042, .4+i*.20), (.022, .004, .022), PAINT, BLK) for i in range(11)]; box(s, (x, q, .01), (.18, .18, .02), PAINT, GUN); cbox(col, (x-.06, q-.06, 0), (x+.06, q+.06, z))
        [box(s, (x, (y+Y1)/2-.06, h), (.07, Y1-y-.12, .07), PAINT, DKB) for h in (z-.035, .35)]; [cyl(s, (x, y, .75+i*.38), (x, Y1-.12, .75+i*.38), .017, None, 8, PAINT, CHROME, False) for i in range(5)]
    [box(s, ((a+b)/2, q, z-.035), (b-a, .08, .08), PAINT, ORNG) for q in (y, Y1-.12)]; [cyl(s, (a, y-e, h), (b, y-e, h), .018, None, 10, PAINT, CHROME) for e, h in ((.0, 2.42),)]
    for x0, x1, c in ((a+.12, -.50, BLUEG), (-.46, b-.12, shade(BLUEG, .8))): box(s, ((x0+x1)/2, (1.05+Y1-.2)/2, .025), (x1-x0, Y1-.2-1.05, .05), CLOTH, c, .012)
    for i, (c, r) in enumerate(((ORNG, .32), (BLUEG, .27))): blob(s, (-1.55+i*.62, 2.55, .05+r*.96), (r, r, r*.96), PAINT, c, 1, 20)
    solid(s, col, (.30, 2.32, .05), (.98, 2.80, .53), PAINT, WOOD, .01); text(s, 'JUMP', .16, (.64, 2.318, .30), F_S, UP, PAINT, BLK, 1)
def treadmill(s, col, x, scr):
    y0, y1 = 1.02, 2.72; cbox(col, (x-.42, y0, 0), (x+.42, y1, .20)); cbox(col, (x-.42, y1-.35, 0), (x+.42, y1+.05, 1.35)); box(s, (x, (y0+y1)/2, .10), (.80, y1-y0, .13), PAINT, STEEL_, .02); box(s, (x, (y0+y1)/2-.10, .170), (.52, y1-y0-.30, .012), CLOTH, BLK); [box(s, (x, y0+.12+i*.16, .1765), (.50, .008, .002), PAINT, GUN) for i in range(9)]; [box(s, (x+k*.33, (y0+y1)/2-.10, .172), (.09, y1-y0-.30, .012), PAINT, ORNG) for k in (-1, 1)]; cyl(s, (x-.27, y0+.03, .12), (x+.27, y0+.03, .12), .045, None, 14, PAINT, GUN); box(s, (x, y1-.14, .22), (.78, .34, .16), PAINT, DKB, .04)
    for k in (-1, 1): tube(s, [(x+k*.36, y1-.10, .2), (x+k*.36, y1-.02, 1.22)], .035, STEEL_); tube(s, [(x+k*.36, y1-.02, 1.05), (x+k*.36, y1-.55, .98)], .024, BLK)
    n = V((0, -.92, .38)).normalized(); u = V((0, .38, .92)); o = V((x, y1-.05, 1.25)); obox(s, o, EAST, u, n, .40, .20, .05, PAINT, DKB, .015); display(s, scr, o+n*.052, EAST, u, .46, .30, 0, .012); keys(s, o+n*.051+u*-.165, EAST, u, .5, .05, 9, 1, .5, False); [cyl(s, o+n*.05+EAST*k*.32+u*-.04, o+n*.075+EAST*k*.32+u*-.04, .035, None, 12, PAINT, RED_ if k > 0 else LIME) for k in (-1, 1)]
RED_ = (.75, .05, .03)
def bike(s, col, x, wheel):
    cbox(col, (x-.25, 1.30, 0), (x+.25, 2.55, 1.15)); [box(s, (x, y, .03), (.52, .09, .06), PAINT, GUN, .015) for y in (1.35, 2.50)]; tube(s, [(x, 1.35, .06), (x, 1.62, .42), (x, 2.05, .42), (x, 2.50, .06)], .035, DKB); tube(s, [(x, 1.68, .42), (x, 1.55, .92)], .030, ORNG); blob(s, (x, 1.50, .955), (.10, .15, .045), CLOTH, BLK, .8, 14); tube(s, [(x, 2.15, .42), (x, 2.28, 1.08)], .030, ORNG); tube(s, [(x-.21, 2.12, 1.12), (x-.21, 2.28, 1.10), (x+.21, 2.28, 1.10), (x+.21, 2.12, 1.12)], .018, BLK)
    [box(s, (x+k*.05, 2.26, .50), (.012, .06, .40), PAINT, DKB) for k in (-1, 1)]; obox(s, V((x, 2.33, 1.24)), EAST, V((0, .5, .87)), V((0, -.87, .5)), .13, .10, .02, PAINT, BLK, .01); screen(s, 'life', V((x, 2.33, 1.24))+V((0, -.87, .5))*.022, EAST, V((0, .5, .87)), .22, .16); box(s, (x+.055, 1.98, .42), (.02, .60, .12), PAINT, STEEL_, .008)
    if wheel: old = s.M; s.mat(M.Translation((x, 2.26, .42))); flywheel(s); s.mat(M.Translation((x, 1.80, .42))); cranks(s); s.mat(old)
def flywheel(s): rev(s, [(-.025, .0), (-.025, .20), (-.035, .20), (-.035, .25), (.035, .25), (.035, .20), (.025, .20), (.025, .0)], 0, 0, CHROME, 28); [obox(s, V((e*.026, 0, 0))+D*.12, D, V((1, 0, 0)).cross(D)*e, V((e, 0, 0)), .06, .022, .004, PAINT, ORNG if i == 0 else BLK) for i in range(5) for D in [V((0, math.cos(i*1.2566), math.sin(i*1.2566)))] for e in (-1, 1)]
def cranks(s): cyl(s, (-.10, 0, 0), (.10, 0, 0), .022, None, 10, PAINT, STEEL); cyl(s, (.066, 0, 0), (.074, 0, 0), .085, None, 20, PAINT, CHROME); [(box(s, (k*.10, 0, k*.085), (.018, .028, .19), PAINT, GUN), box(s, (k*.155, 0, k*.17), (.09, .085, .022), PAINT, BLK)) for k in (-1, 1)]
def rower(s, col):
    x = ROW; cbox(col, (x-.24, .60, 0), (x+.24, 2.72, .5)); box(s, (x, 1.45, .30), (.09, 1.75, .07), PAINT, CHROME, .01); [box(s, (x, y, h/2), (.42 if y < 1 else .10, .06, h), PAINT, GUN, .01) for y, h in ((.66, .28), (2.0, .28))]; box(s, (x, 1.12, .40), (.30, .24, .06), CLOTH, BLK, .025); box(s, (x, 1.12, .355), (.14, .20, .04), PAINT, ORNG)
    cyl(s, (x-.07, 2.42, .36), (x+.07, 2.42, .36), .27, None, 28, PAINT, DKB); [ring(s, (x+k*.072, 2.42, .36), NORTH, UP, r, .006, STEEL, 16) for k in (-1, 1) for r in (.08, .15, .22)]; box(s, (x, 2.55, .04), (.55, .10, .08), PAINT, GUN, .02); [obox(s, V((x+k*.13, 2.06, .30)), EAST, V((0, .5, .87)), V((0, -.87, .5)), .05, .15, .02, PAINT, BLK) for k in (-1, 1)]; tube(s, [(x, 2.40, .6), (x, 2.20, .98)], .018, GUN); obox(s, V((x, 2.18, 1.02)), EAST, UP, SOUTH, .11, .09, .02, PAINT, BLK, .01); screen(s, 'planet', (x, 2.158, 1.02), EAST, UP, .16, .14); tube(s, [(x-.20, 2.08, .52), (x+.20, 2.08, .52)], .015, WOOD); tube(s, [(x, 2.08, .52), (x, 2.24, .47)], .005, BLK, 4)
def cardio(s, col):
    [treadmill(s, col, x, c) for x, c in zip(RUN, ('planet', 'film', 'match'))]; [bike(s, col, x, i == 0) for i, x in enumerate(BIKES)]; rower(s, col)
def water(s, col):
    a, b = 1.15, 2.35; f = WALL_Y+.42; solid(s, col, (a, WALL_Y, 0), (b, f, .92), PAINT, PALE_, .01); box(s, ((a+b)/2, WALL_Y+.22, .935), (b-a+.04, .47, .035), PAINT, CHROME, .01); [box(s, (x, f+.006, .47), (.56, .012, .80), PAINT, ORNG) for x in (1.45, 2.05)]
    box(s, (1.45, WALL_Y+.16, 1.22), (.36, .30, .54), PAINT, STEEL_, .03); cyl(s, (1.45, WALL_Y+.16, 1.49), (1.45, WALL_Y+.16, 1.86), .135, None, 18, WATER, OFF); cyl(s, (1.45, WALL_Y+.16, 1.86), (1.45, WALL_Y+.16, 1.90), .14, .10, 18, PAINT, BLUEG); [cyl(s, (1.45+k*.08, WALL_Y+.33, 1.20), (1.45+k*.08, WALL_Y+.33, 1.27), .018, None, 8, PAINT, (REDG, BLUEG)[k > 0]) for k in (-1, 1)]; box(s, (1.45, WALL_Y+.33, .965), (.26, .10, .02), PAINT, GUN)
    [box(s, (2.0, WALL_Y+.20, .985+i*.055), (.40, .28, .05), CLOTH, (WHT, WHT, ORNG, WHT, WHT)[i], .018) for i in range(5)]; label(s, W(1.75, 2.10, .001), F_N, .95, 'ONE TOWEL EACH', WHT, BLK, .075)
def hexbell(s, x, y, z, r, L, c): cyl(s, (x, y-L/2, z), (x, y+L/2, z), .014, None, 8, PAINT, CHROME, False); [(cyl(s, (x, y+k*L/2-.035-r*.35, z), (x, y+k*L/2+.035+r*.35, z), r, None, 6, PAINT, BLK, True, False), cyl(s, (x, y+k*(L/2+.036+r*.35), z), (x, y+k*(L/2+.040+r*.35), z), r*.6, None, 12, PAINT, c)) for k in (-1, 1)]
def weights(s, col):
    a, b = 2.80, 6.10; cbox(col, (a, WALL_Y, 0), (b, WALL_Y+.62, 1.12)); [box(s, (x, WALL_Y+.28, .52), (.05, .50, 1.04), PAINT, STEEL_) for x in (a+.03, (a+b)/2, b-.03)]
    for j, (z, y) in enumerate(((.28, .36), (.64, .30), (1.00, .24))):
        [box(s, ((a+b)/2, WALL_Y+y+e, z), (b-a-.08, .05, .04), PAINT, ORNG) for e in (-.09, .09)]; n = (8, 10, 12)[j]; r = (.092, .074, .056)[j]
        for i in range(n): hexbell(s, a+.20+i*(b-a-.40)/(n-1), WALL_Y+y, z+.02+r*.87, r*(1+.10*(i/(n-1)-.5)), .15, (REDG, BLUEG, LIME)[j])
    display(s, 'ladder', W((a+b)/2, 1.86), F_N, UP, 1.90, .95, 12); display(s, 'form', W(7.12, 1.62), F_N, UP, 1.30, 1.30, 8, .035); display(s, 'classes', W(-1.42, 1.66), F_N, UP, .80, .80, 6)
    # kettlebells and medicine balls, low shelf under the coach screen
    a, b = 6.40, 8.35; solid(s, col, (a, WALL_Y, 0), (b, WALL_Y+.42, .10), PAINT, STEEL_, .01); [box(s, (x, WALL_Y+.20, .34), (.04, .38, .68), PAINT, STEEL_) for x in (a+.02, b-.02)]; box(s, ((a+b)/2, WALL_Y+.20, .50), (b-a, .38, .03), PAINT, ORNG); cbox(col, (a, WALL_Y, .1), (b, WALL_Y+.42, .8))
    for i in range(6): x = a+.20+i*.31; r = .075+.008*i; c = (LIME, YEL, ORNG, REDG, BLUEG, BLK)[i]; blob(s, (x, WALL_Y+.21, .10+r*.92), (r, r, r*.92), PAINT, c, 1, 14); tube(s, [(x+.055*math.cos(t)*1.05, WALL_Y+.21, .10+r*1.75+.065*math.sin(t)) for t in [math.pi*q/8 for q in range(9)]], .012, GUN, 6)
    for i in range(6): x = a+.19+i*.315; blob(s, (x, WALL_Y+.20, .515+.125), (.125, .125, .125), CLOTH, (LEATHER, BLUEG, LEATHER, REDG, LEATHER, LIME)[i], 1, 14); cyl(s, (x, WALL_Y+.322, .64), (x, WALL_Y+.3275, .64), .035, None, 12, PAINT, WHT)
    for x, y, t in ((4.0, -1.15, .35), (5.9, -1.15, .0)): flat_bench(s, col, x, y, t)
def flat_bench(s, col, x, y, t):
    """bench along y, back end can tip up"""
    cbox(col, (x-.18, y-.65, 0), (x+.18, y+.65, .48)); [box(s, (x, y+e, .03), (.44, .07, .06), PAINT, GUN, .01) for e in (-.50, .50)]; box(s, (x, y, .10), (.07, 1.05, .07), PAINT, STEEL_); [box(s, (x, y+e, .25), (.06, .06, .32), PAINT, STEEL_) for e in (-.40, .35)]; box(s, (x, y-.42, .44), (.30, .40, .08), CLOTH, BLK, .03); s.mat(M.Translation((x, y-.20, .44)) @ M.Rotation(t, 4, 'X')); box(s, (0, .42, 0), (.30, .84, .08), CLOTH, BLK, .03); [box(s, (0, .42+e*.37, .0405), (.24, .012, .003), PAINT, ORNG) for e in (-1, 1)]; s.mat(M())
def barbell(s, x, y, z, plates, L=2.05):
    cyl(s, (x-L/2, y, z), (x+L/2, y, z), .014, None, 10, PAINT, CHROME)
    for k in (-1, 1):
        cyl(s, (x+k*(L/2-.40), y, z), (x+k*L/2, y, z), .024, None, 12, PAINT, CHROME); q = L/2-.39; cyl(s, (x+k*(q-.015), y, z), (x+k*q, y, z), .036, None, 12, PAINT, CHROME)
        for r, w, c in plates: e = sorted((x+k*q, x+k*(q+w))); rev(s, [(e[0], .024), (e[0], r*.42), (e[0]+w*.2, r*.46), (e[0]+w*.2, r*.84), (e[0], r*.88), (e[0], r), (e[1], r), (e[1], r*.88), (e[1]-w*.2, r*.84), (e[1]-w*.2, r*.46), (e[1], r*.42), (e[1], .024)], y, z, c, 28); q += w+.004
        cyl(s, (x+k*(q+.002), y, z), (x+k*(q+.035), y, z), .035, None, 10, PAINT, ORNG)
BIG = [(.225, .055, REDG), (.225, .055, REDG), (.225, .045, BLUEG), (.17, .03, YEL)]
def lifting(s, col):
    X, Y = LIFT; box(s, (X, Y+.0, .02), (2.9, 2.7, .04), PAINT, DKB, .008); n = 12; [box(s, (X, Y-1.25+(i+.5)*2.5/n, .043), (1.5, 2.5/n-.006, .012), PAINT, shade(WOOD, .88+.06*((i*5) % 4))) for i in range(n)]; [box(s, (X+k*1.08, Y, .045), (.62, 2.5, .016), CLOTH, RUB) for k in (-1, 1)]
    y0, y1, z = Y-1.05, Y+.10, 2.45
    for k in (-1, 1):
        x = X+k*.60
        for y in (y0, y1): box(s, (x, y, z/2+.04), (.075, .075, z), PAINT, REDG, .006); [box(s, (x, y+.0385, .35+i*.11), (.022, .003, .022), PAINT, BLK) for i in range(18)]; cbox(col, (x-.06, y-.06, 0), (x+.06, y+.06, z)); box(s, (x, y, .055), (.16, .16, .02), PAINT, GUN)
        [box(s, (x, (y0+y1)/2, h), (.06, y1-y0-.07, .06), PAINT, REDG) for h in (.12, z)]; box(s, (x, (y0+y1)/2, .72), (.045, y1-y0+.02, .06), PAINT, YEL); box(s, (x, y1+.08, 1.36), (.06, .12, .04), PAINT, GUN); box(s, (x, y1+.135, 1.40), (.06, .02, .11), PAINT, GUN)
        for h, r, c in ((.42, .225, REDG), (1.0, .20, BLUEG), (1.5, .15, YEL)): cyl(s, (x+k*.035, y0, h), (x+k*.26, y0, h), .022, None, 10, PAINT, CHROME); e = sorted((x+k*.05, x+k*.19)); rev(s, [(e[0], .022), (e[0], r), (e[0]+.06, r), (e[0]+.06, r*.96), (e[0]+.075, r*.96), (e[0]+.075, r), (e[1], r), (e[1], .022)], y0, h, c, 26); cbox(col, (min(x, x+k*.26), y0-r, h-r), (max(x, x+k*.26), y0+r, h+r))
    [box(s, (X, y, z), (1.13, .06, .06), PAINT, REDG) for y in (y0, y1)]; cyl(s, (X-.57, y1+.04, z-.10), (X+.57, y1+.04, z-.10), .017, None, 10, PAINT, CHROME); barbell(s, X, y1+.085, 1.41, BIG); cbox(col, (X-1.05, y1-.05, 1.15), (X+1.05, y1+.30, 1.65))
def bench_press(s, col):
    X, Y = 10.25, 1.75; box(s, (X, Y-.15, .012), (2.7, 2.0, .024), CLOTH, (.09, .10, .11)); y = Y+.35
    for k in (-1, 1): box(s, (X+k*.42, y, .60), (.07, .07, 1.16), PAINT, REDG); box(s, (X+k*.42, Y, .06), (.07, 1.0, .06), PAINT, STEEL_); box(s, (X+k*.42, y-.06, 1.02), (.06, .10, .03), PAINT, GUN); box(s, (X+k*.42, y-.115, 1.06), (.06, .02, .10), PAINT, GUN)
    box(s, (X, y, .20), (.84, .05, .05), PAINT, REDG); [box(s, (X, Y+e, .22), (.07, .07, .42), PAINT, STEEL_) for e in (-.75, .25)]; box(s, (X, Y-.78, .03), (.55, .07, .06), PAINT, GUN); box(s, (X, Y-.20, .45), (.30, 1.25, .09), CLOTH, BLK, .03); barbell(s, X, y-.07, 1.065, [(.225, .05, BLUEG), (.17, .035, LIME)]); cbox(col, (X-.50, Y-.85, 0), (X+.50, Y+.42, 1.1)); cbox(col, (X-1.05, y-.30, .82), (X+1.05, y+.18, 1.30))
def end(s, col):
    x = HX-.05; s.face([(x-.004, 2.85, 0), (x-.004, 2.85, 1.2), (x-.004, -2.85, 1.2), (x-.004, -2.85, 0)][::-1] , PAINT, DKB)
    for i in range(5): a = -.35-i*.42; s.face([(x-.005, a, 1.3), (x-.005, a-.24, 1.3), (x-.005, a-.24-.55, 2.85), (x-.005, a-.55, 2.85)], PAINT, ORNG if i % 2 == 0 else DKB)
    text(s, 'LIFT', .62, (x-.004, 1.15, 2.55), F_W, UP, PAINT, DKB, 2); text(s, 'THEN PUT IT BACK', .15, (x-.004, 1.15, 2.06), F_W, UP, PAINT, ORNG, 1); [cyl(s, (x-.10, q, .1), (x-.10, q, 2.9), .028, None, 8, STRIP, OFF) for q in (-2.75, 2.72)]
    [poster(s, W(x_, 1.72), F_N, .56, .82, t, sk, la, su, q) for x_, t, sk, la, su, q in ((9.1, 'EAT YOUR GREENS', (.08, .24, .26), (.06, .30, .10), LIME, 1), (11.2, 'REST DAY', (.30, .10, .10), (.10, .05, .10), (.85, .50, .15), 0))]; clock(s, 8.6, 2.45, 'GYM', 6, 40)

# ================================================================== PARTS THAT MOVE. Swing names add how far, in hundredths of a radian
def punchbag(s):
    """hangs from its own origin"""
    [tube(s, [(0, 0, -.02), (.13*math.cos(t), .13*math.sin(t), -.92)], .007, STEEL, 5) for t in (.8, 2.37, 3.94, 5.5)]; cyl(s, (0, 0, -.02), (0, 0, .01), .03, None, 8, PAINT, GUN); cyl(s, (0, 0, -2.15), (0, 0, -.92), .175, None, 24, CLOTH, LEATHER); [cyl(s, (0, 0, a), (0, 0, a-.10), .1785, None, 24, CLOTH, c, False) for a, c in ((-.92, BLK), (-2.05, BLK))]; [cyl(s, (0, 0, a), (0, 0, a-.05), .1775, None, 24, PAINT, WHT, False) for a in (-1.30, -1.72)]
    text(s, 'MONDAY', .10, (0, -.1785, -1.51), F_S, UP, PAINT, WHT, 1)
def swing_ring(s): box(s, (0, 0, -.44), (.034, .004, .90), CLOTH, YEL); ring(s, (0, 0, -1.02), EAST, UP, .115, .016, shade(WOOD, 1.3), 18)
def speedball(s): cyl(s, (0, 0, -.05), (0, 0, 0), .012, None, 6, PAINT, STEEL); blob(s, (0, 0, -.19), (.095, .095, .145), CLOTH, REDG, 1, 14); ring(s, (0, 0, -.19), EAST, UP, .0965, .003, BLK, 14)
def fan(s):
    cyl(s, (0, 0, -.06), (0, 0, .06), .10, None, 16, PAINT, ORNG); cyl(s, (0, 0, .06), (0, 0, .34), .022, None, 8, PAINT, STEEL)
    for i in range(5): s.mat(M.Rotation(i*1.2566, 4, 'Z') @ M.Rotation(.22, 4, 'X')); box(s, (.46, 0, 0), (.80, .15, .014), PAINT, WHT if i else ORNG, .004)
    s.mat(M())
SPIN = [(f'Swing_X_{q}_{a}_Bag{i+1}', punchbag, (*p, 3.03)) for i, (p, q, a) in enumerate(zip(BAGS, (17, 19), (7, 3)))]+[(f'Swing_X_{q}_{a}_Ring{i+1}', swing_ring, (-.70+i*.50, RIG[2], RIG[3]-.08)) for i, (q, a) in enumerate(((28, 9), (27, 12)))]+[
    ('Swing_Z_40_10_Speedball', speedball, (-3.35, WALL_Y+.36, 2.15)), ('Spin_Y_24_Fan1', fan, (3.2, -.55, 2.86)), ('Spin_Y_27_Fan2', fan, (-9.25, -.55, 2.86)), ('Spin_X_35_Flywheel', flywheel, (BIKES[1], 2.26, .42)), ('Spin_X_12_Cranks', cranks, (BIKES[1], 1.80, .42))]

# ================================================================== SETTINGS
def boxer(s, x, y, a, c, name, up=.0):
    """sparring robot, facing +y before turning: padded, patient, keeps its guard up"""
    turned(s, x, y, a, RZ); B_ = (.50, .53, .56); T = c
    for k in (-1, 1): box(s, (k*.17, .03+.10*k, .05), (.14, .30, .10), PAINT, T, .03); cyl(s, (k*.17, .10*k, .10), (k*.15, .06*k+.05, .46), .055, .06, 12, PAINT, B_); blob(s, (k*.15, .06*k+.05, .48), (.075, .08, .08), CLOTH, T, 1, 10); cyl(s, (k*.15, .06*k+.05, .50), (k*.11, 0, .84), .065, .085, 12, PAINT, B_)
    box(s, (0, 0, .90), (.36, .25, .20), CLOTH, T, .05); box(s, (0, 0, .985), (.37, .26, .05), PAINT, WHT, .01); box(s, (0, .01, 1.26), (.44, .28, .48), PAINT, B_, .09); box(s, (0, .155, 1.30), (.30, .03, .28), CLOTH, T, .012); text(s, name, .075, (0, .1715, 1.36), F_N, UP, PAINT, WHT, 1); screen(s, 'life', (0, .1712, 1.25), F_N, UP, .16, .10); cyl(s, (0, 0, 1.48), (0, 0, 1.58), .06, None, 12, PAINT, GUN)
    box(s, (0, .01, 1.70), (.25, .26, .26), CLOTH, T, .07); box(s, (0, .125, 1.70), (.18, .03, .13), PAINT, BLK, .02); [cyl(s, (k*.045, .14, 1.71), (k*.045, .146, 1.71), .020, None, 12, GREEN, OFF) for k in (-1, 1)]; box(s, (0, .142, 1.655), (.08, .004, .010), WHITE)
    for k in (-1, 1): z = 1.44+(.08 if k > 0 else 0); blob(s, (k*.28, 0, 1.42), (.09, .09, .09), CLOTH, T, 1, 12); tube(s, [(k*.28, 0, 1.42), (k*.33, .12, 1.14), (k*.17, .36+.06*k, z-.05)], .042, B_, 10); glove(s, (k*.16, .39+.06*k, z), T, -k, 1, 1.45)
    s.mat(M())
def bag(s, x, y, a, c): turned(s, x, y, a); cyl(s, (-.28, 0, .15), (.28, 0, .15), .145, None, 18, CLOTH, c); [cyl(s, (k*.28, 0, .15), (k*.30, 0, .15), .145, .11, 18, CLOTH, shade(c, .7)) for k in (-1, 1)]; [tube(s, [(-.13, e*.14, .17), (-.08, e*.07, .36), (.08, e*.07, .36), (.13, e*.14, .17)], .010, BLK, 5) for e in (-1, 1)]; box(s, (0, 0, .296), (.44, .012, .006), PAINT, YEL); s.mat(M())
def ymat(s, x, y, a, c, rolled=False):
    turned(s, x, y, a)
    if rolled: cyl(s, (-.31, 0, .07), (.31, 0, .07), .07, None, 16, CLOTH, c); [cyl(s, (k*.17-.015, 0, .07), (k*.17+.015, 0, .07), .073, None, 16, PAINT, BLK, False) for k in (-1, 1)]
    else: box(s, (0, 0, .008), (.62, 1.75, .010), CLOTH, c); cyl(s, (-.31, .90, .035), (.31, .90, .035), .032, None, 12, CLOTH, shade(c, 1.1))
    s.mat(M())
def chair(s, x, y, a, c):
    turned(s, x, y, a); [tube(s, [(k*.21, .20, .0), (k*.21, -.18, .85)], .013, STEEL) for k in (-1, 1)]; [tube(s, [(k*.19, -.24, 0), (k*.19, .18, .44)], .013, STEEL) for k in (-1, 1)]; box(s, (0, .02, .45), (.40, .38, .03), PAINT, c, .01); s.mat(s.M @ M.Translation((0, -.165, .72)) @ M.Rotation(.41, 4, 'X')); box(s, (0, 0, 0), (.40, .02, .22), PAINT, c, .008); s.mat(M())
def towel(s, x, y, z, w, c): cloth(s, lambda u, v: V((x+(u-.5)*w, y+.045*math.sin((v-.5)*3.0), z+.030-.42*abs(v-.5)**1.0*(1 if v < .5 else .8)+.0)), 4, 10, c)
def bucket(s, x, y, z, c): bell(s, (x, y, z), (x, y, z+.25), .10, .135, 18, PAINT, c, shade(c, .7)); cyl(s, (x, y, z), (x, y, z+.012), .10, None, 18, PAINT, c); cyl(s, (x, y, z+.16), (x, y, z+.17), .115, None, 18, WATER, OFF)
def belt(s, x, y, z, r, u):
    """champion's belt, flat on something"""
    n = r.cross(u); obox(s, V((x, y, z)), r, u, n, .44, .055, .012, CLOTH, LEATHER); G = (.72, .48, .10)
    for a, b, d in ((.13, 0, 1), (.075, .22, 0), (.075, -.22, 0)): o = V((x, y, z))+r*b; cyl(s, o+n*.012, o+n*.026, a, a*.94, 24, PAINT, G); cyl(s, o+n*.026, o+n*.030, a*.66, None, 24, PAINT, REDG if d else BLUEG); d and text(s, 'NO 1', .075, o+n*.031, r, u, PAINT, G, 1)
def setting(s, kind):
    k = random.Random('gym'+kind); mt = .051
    if kind == 'A':
        boxer(s, RX+1.10, RY+1.02, 2.35, ORNG, 'SPARKY'); cat(s, RUN[1], 1.62, .178)
        ymat(s, -1.35, .15, 1.571, LIME); ymat(s, -.90, -.62, 1.62, (.40, .16, .42)); ymat(s, 1.62, 2.55, 1.571, (.40, .16, .42), True); [ymat(s, 1.62, y, 1.571, c, True) for y, c in ((2.38, LIME),)]
        bag(s, -4.9, -2.18, .2, BLUEG); boots(s, -5.6, -2.30, WHT, .1); bag(s, 8.75, -.05, 1.3, REDG); [bottle(s, x, y, z, .24, .036, c, BLK) for x, y, z, c in ((-.35, .55, .0, ORNG), (4.45, -.62, 0., BLUEG), (RX+1.85, RY-1.85, RZ, LIME), (3.0, 2.3, 0, ORNG))]
        hexbell(s, 4.35, -1.45, .075, .074, .15, BLUEG); hexbell(s, 3.64, -1.35, .075, .074, .15, BLUEG); [cyl(s, (9.2+i*.02, .32+i*.06, .024+i*.05), (9.2+i*.02, .32+i*.06, .070+i*.05), .17, None, 24, PAINT, (YEL, LIME)[i]) for i in range(2)]; tube(s, [(-9.3+.28*math.cos(t)*(1+.1*math.sin(3*t)), -1.2+.22*math.sin(t), .012+.004*(i % 2)) for i, t in enumerate([q*.45 for q in range(29)])], .008, REDG, 5)
        towel(s, 5.9, -1.55, .50, .26, WHT)
    else:
        boxer(s, RX-.62, RY-.05, -1.571, REDG, 'RUST'); boxer(s, RX+.62, RY+.05, 1.571, BLUEG, 'BOLT'); i = RH-.62
        for a, c in (((-1, -1), REDG), ((1, 1), BLUEG)): x, y = RX+a[0]*i, RY+a[1]*i; turned(s, x, y, 0, RZ); stool(s, 0, 0, c, .46); s.mat(M()); bucket(s, x+a[0]*-.36, y+a[1]*.10, RZ, c); bottle(s, x+a[0]*.05, y-a[1]*.32, RZ, .24, .036, c, WHT)
        for j in range(6): chair(s, -9.72+(.0 if j % 2 else .04), -1.25+j*.66, -1.571+k.uniform(-.08, .08), (ORNG, BLUEG)[j % 2])
        [chair(s, -2.72, -1.45+j*.62, 1.571+k.uniform(-.1, .1), (BLUEG, ORNG)[j % 2]) for j in range(1)]
        # bunting over the ring
        for y in (RY-RH-.25, ):
            for q in range(2):
                x0, x1 = RX-3.0+q*3.0, RX+q*3.0; f = lambda u: V((lerp(x0, x1, u), y, 2.92-.22*4*u*(1-u))); tube(s, [f(u/12) for u in range(13)], .005, WHT, 4)
                for t in range(11): u = (t+.7)/12; a = f(u); extrude(s, [a+V((-.075, .003, 0)), a+V((0, .003, -.19)), a+V((.075, .003, 0))], (0, -.006, 0), PAINT, (REDG, WHT, BLUEG, YEL)[t % 4])
        # banner on the pull-up frame, prize table under it
        a, b, y, z = RIG; y -= .055; extrude(s, [(-2.05, y, 2.60), (-2.05, y, 1.98), (1.15, y, 1.98), (1.15, y, 2.60)], (0, -.008, 0), CLOTH, REDG); text(s, 'FIGHT NIGHT', .36, (-.45, y-.0095, 2.37), F_S, UP, PAINT, WHT, 2); text(s, 'RUST  V  BOLT', .13, (-.45, y-.0095, 2.09), F_S, UP, PAINT, YEL, 1)
        x, y, T = -.45, 1.30, .74; box(s, (x, y, T-.02), (1.7, .62, .04), PAINT, WHT, .01); cloth(s, lambda u, v: V((x+(u-.5)*1.72, y-.315-.012*math.sin(u*40)*(1-v), lerp(.30, T, v))), 40, 3, REDG); [tube(s, [(x+a_*.75, y+b_*.25, 0), (x+a_*.75, y+b_*.25, T-.04)], .018, STEEL) for a_ in (-1, 1) for b_ in (-1, 1)]
        o = V((x-.35, y+.02, T)); extrude(s, [o+V((-.48, -.13, 0)), o+V((-.48, .13, 0)), o+V((-.48, .13, .22))], (.96, 0, 0), CLOTH, DKB); u = V((0, .26, .22)).normalized(); belt(s, *(o+V((0, -.012, .115))), EAST, u); cyl(s, (x+.36, y+.05, T), (x+.36, y+.05, T+.03), .07, None, 18, PAINT, BLK); cyl(s, (x+.36, y+.05, T+.03), (x+.36, y+.05, T+.14), .014, .02, 10, PAINT, (.72, .48, .10)); cyl(s, (x+.36, y+.05, T+.14), (x+.36, y+.05, T+.30), .035, .085, 18, PAINT, (.72, .48, .10)); [ring(s, (x+.36+e*.095, y+.05, T+.23), EAST, UP, .035, .007, (.72, .48, .10), 10) for e in (-1, 1)]
        for e in range(3): X, Y = x+.60+(e % 2)*.12, y-.16+e*.14; cyl(s, (X, Y, T), (X, Y, T+.13), .040, .055, 12, PAINT, (REDG, WHT)[e % 2]); [blob(s, (X+k.uniform(-.03, .03), Y+k.uniform(-.03, .03), T+.135+k.uniform(0, .025)), (.017, .017, .015), PAINT, (.85, .74, .48), 1, 5) for _ in range(9)]
        cat(s, RX+.05, RY-1.35, RZ+.004); [quad(s, X, Y, X+.03, Y+.02, .006, PAINT, k.choice((REDG, YEL, WHT, BLUEG, LIME))) for X, Y in [(k.uniform(-4.2, 1.4), k.uniform(-1.9, .9)) for _ in range(110)]]; [quad(s, X, Y, X+.03, Y+.02, RZ+.008, PAINT, k.choice((REDG, YEL, BLUEG))) for X, Y in [(k.uniform(RX-1.6, RX+1.6), k.uniform(RY-1.6, RY+1.6)) for _ in range(40)]]
        for X, Y, c, h in ((-9.2, 2.35, REDG, 2.45), (-9.05, 2.62, WHT, 2.62), (-9.38, 2.60, BLUEG, 2.30)): blob(s, (X, Y, h), (.135, .135, .165), PAINT, c, 1, 14); tube(s, [(X, Y, h-.165), (X+.02, Y, 1.4), (-9.2, 2.55, .12)], .003, WHT, 4)
        box(s, (-9.2, 2.55, .06), (.14, .14, .12), PAINT, YEL, .01)
LAMPS = [((-10.2, -.3, 2.6), .7, 6.5, 'n'), ((RX, RY, 2.7), 1.5, 6.5, 'n'), ((-6.6, -2.2, 2.6), .6, 5.5, 'w'), ((-3.0, -.6, 2.7), .7, 6.5, 'n'), ((-.4, -.8, 2.75), .8, 6.5, 'w'), ((-.4, 1.4, 1.6), .35, 4, 'w'), ((3.4, -.9, 2.55), .9, 6.5, 'n'), ((4.6, 1.2, 2.3), .5, 5.5, 'b'), ((7.2, -.9, 2.7), .8, 6.5, 'n'), ((10.3, .4, 2.7), 1., 6.5, 'o')]
VIEWS = {'door': ((-.3, -2.75, 1.7), (-.35, 1.6, 1.35), 13, 0), 'ring': ((-2.6, -2.1, 1.75), (-7.0, .7, 1.15), 15, 0), 'fight': ((-2.3, -2.3, 1.8), (-6.7, .7, 1.25), 15, 1), 'cardio': ((1.6, -.6, 1.65), (5.6, 2.2, .85), 15, 0), 'weights': ((2.0, .5, 1.7), (6.6, -2.7, 1.2), 15, 0), 'lift': ((7.2, .3, 1.7), (11, -.4, 1.2), 14, 0), 'climb': ((-8.9, -1.5, 1.6), (-11.8, .4, 1.5), 13, 0), 'prize': ((.3, -1.2, 1.65), (-.6, 1.5, 1.3), 15, 1), 'crowd': ((-8.8, -2.2, 1.7), (-7.2, 1.2, 1.2), 14, 1), 'wall': ((-4.6, -.9, 1.7), (-5.6, -3, 1.4), 13, 0), 'coach': ((5.6, -.3, 1.65), (5.6, -3, 1.45), 15, 0), 'long': ((9.0, -.2, 1.75), (-4, .2, 1.2), 15, 0)}
