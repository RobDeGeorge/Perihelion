"""Crew lounge: film corner at one end, a glass hearth with curved sofas opposite the door, then a pool table, arcade machines and a bar.
Room space as in mess.py, x from -11.85 to 11.85. Three settings (A quiet evening, B the morning after a party, C film night) share one room."""
import mess
from mess import *
from medbay import bottle, limb, castor
HX = 11.85; WINX = [1.6*(i-6) for i in range(13)]; WALL_Y = -HY+.06; Y1 = HY-.08
WALNUT = (.26, .13, .06); OAK = (.46, .27, .12); BRASS = (.50, .32, .10); TEAL_ = (.13, .27, .27); RUSTY = (.52, .17, .06); MUST = (.62, .40, .08); PLUM = (.24, .07, .13); SAND = (.60, .50, .36); FELT = (.03, .26, .20); INK = (.035, .05, .09)
COLOUR = {'w': [1, .80, .56], 'e': [1, .50, .20], 'b': [.55, .75, 1], 'p': [1, .45, .75]}
HEARTH = (0, .35); POOL = (5.6, .35); SOFA = (-6.75, .15); CHESS = (-3.95, .75); BAR = (9.3, 9.88, -2.05, 1.55)
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); D2 = lambda a: V((math.cos(a), math.sin(a), 0))

# ================================================================== SHAPES
def extrude(s, pts, d, mat, c, edge=None):
    """flat outline pushed out by d; either winding will do"""
    P = [V(p) for p in pts]; d = V(d); n = sum(((a-P[0]).cross(b-P[0]) for a, b in zip(P[1:], P[2:])), V()); P = P if n.dot(d) > 0 else P[::-1]; s.face([p+d for p in P], mat, c); s.face(P[::-1], mat, c); [s.face([a, b, b+d, a+d], mat, edge or c) for a, b in zip(P, P[1:]+P[:1])]
def arc(s, cx, cy, prof, a0, a1, n, mat, c):
    """profile of (radius, height), anticlockwise, swept round a centre"""
    at = lambda q, t: V((cx+q[0]*math.cos(t), cy+q[0]*math.sin(t), q[1])); T = [lerp(a0, a1, i/n) for i in range(n+1)]
    for p, q in zip(prof, prof[1:]+prof[:1]): [s.face([at(p, t), at(p, u), at(q, u), at(q, t)], mat, c) for t, u in zip(T, T[1:])]
    s.face([at(q, a0) for q in prof], mat, c); s.face([at(q, a1) for q in prof][::-1], mat, c)
def pad(r0, r1, z0, z1, k=.04): return [(r0+k, z0), (r1-k, z0), (r1, z0+k), (r1, z1-k), (r1-k, z1), (r0+k, z1), (r0, z1-k), (r0, z0+k)]
def cloth(s, f, nu, nv, c, gap=.008):
    """thin sheet with a real back a little behind the front, so the two sides don't shade each other black"""
    e = .01
    def back(u, v): u = 1-u; a = f(min(1, u+e), v)-f(max(0, u-e), v); b = f(u, min(1, v+e))-f(u, max(0, v-e)); n = a.cross(b); return f(u, v)-(n.normalized()*gap if n.length > 1e-9 else V())
    surf(s, f, nu, nv, CLOTH, c); surf(s, back, nu, nv, CLOTH, shade(c, .8))
def pillow(s, x, y, z, a, c, r=.21, lean=.35):
    old = s.M; s.mat(old @ M.Translation((x, y, z+r*.92)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(lean, 4, 'X')); blob(s, (0, 0, 0), (r, .07, r), CLOTH, c, .62, 14); blob(s, (0, .068, 0), (.014, .008, .014), PAINT, shade(c, .5), 1, 6); s.mat(old)
def sofa(s, col, x, y, a, n, c, w=.80, arms=True):
    """n seats, facing +y before turning"""
    turned(s, x, y, a); L = n*w; cbox(col, (-L/2-.20, -.48, 0), (L/2+.20, .48, .45), s.M); cbox(col, (-L/2-.20, -.48, .45), (L/2+.20, -.20, .88), s.M); box(s, (0, 0, .16), (L+.36, .90, .16), CLOTH, shade(c, .75), .03)
    for i in range(n): u = (i-(n-1)/2)*w; box(s, (u, .08, .33), (w-.015, .74, .19), CLOTH, c, .05); box(s, (u, -.30, .62), (w-.015, .22, .46), CLOTH, shade(c, 1.08), .06); cyl(s, (u, .455, .33), (u, .462, .33), .013, None, 8, PAINT, BRASS)
    box(s, (0, -.43, .44), (L+.36, .09, .74), CLOTH, shade(c, .75), .03)
    for k in (-1, 1): box(s, (k*(L/2+.10), .0, .38), (.19, .92, .46), CLOTH, shade(c, .85), .06); [cyl(s, (k*(L/2+.08), q, 0), (k*(L/2+.08), q, .09), .018, .026, 8, PAINT, BRASS) for q in (-.38, .38)]
    s.mat(M())
def lamp(s, x, y, z, h, c=SAND, base=BRASS, r=.17):
    cyl(s, (x, y, z), (x, y, z+.025), r*.75, None, 18, PAINT, base); cyl(s, (x, y, z+.02), (x, y, z+h-.10), .011, None, 8, PAINT, base); q = z+h; cyl(s, (x, y, q-.05), (x, y, q+.12), r*.55, r*.40, 14, BAY, OFF); bell(s, (x, y, q+.17), (x, y, q-.09), r*.62, r, 20, CLOTH, c, (.85, .62, .36))
def glass(s, x, y, z, c=None, h=.11, r=.032):
    cyl(s, (x, y, z+.002), (x, y, z+h*(.62 if c else .06)), r*.86, None, 10, PAINT, c or STEEL); cyl(s, (x, y, z), (x, y, z+h), r, r*1.1, 10, GLASS, OFF, False)
def plank_wall(s, x0, x1, z1=1.02):
    n = round((x1-x0)/.14); w = (x1-x0)/n; box(s, ((x0+x1)/2, WALL_Y+.012, z1/2), (x1-x0, .024, z1), PAINT, shade(WALNUT, .55)); [box(s, (x0+(i+.5)*w, WALL_Y+.030, z1/2+.03), (w-.018, .022, z1-.12), PAINT, shade(WALNUT, .88+.24*((i*5) % 4)/3)) for i in range(n)]; box(s, ((x0+x1)/2, WALL_Y+.035, z1), (x1-x0, .07, .05), PAINT, OAK, .01)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, TEAL_, BRASS, (CLOTH, (.075, .055, .065)), SKIN); windows(s, col, HX, WINX, TEAL_, OAK, SKIN); carpet(s)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [], ((.30, .27, .22), WALNUT, WALNUT), (PAINT, INK), ((-1.85, .07, BRASS), (1.75, .10, BRASS)), SKIN); sky(s)
    for a, b in ((-11.0, -.75), (.75, HX-.05)): plank_wall(s, a if a > 0 else -HX+.05, b)
    hearth(s, col); films(s, col); library(s, col); piano(s, col); photos(s); chess(s, col); jukebox(s, col); arcade(s, col); pool(s, col); darts(s); bar(s, col); seats(s, col); telescope(s, col)
def carpet(s):
    R = .30; dx, dy = R*1.5, R*math.sqrt(3); A = ((.20, .06, .035), (.045, .10, .11), (.24, .14, .035)); B_ = ((.38, .18, .05), (.10, .20, .19), (.10, .035, .05))
    hx = lambda x, y, r, z: [(x+r*math.cos(i*math.pi/3), y+r*math.sin(i*math.pi/3), z) for i in range(6)]
    for i in range(-25, 26):
        for j in range(-6, 7):
            x, y = i*dx, (j+.5*(i % 2))*dy
            if abs(x) > HX-.36 or abs(y) > HY-.30: continue
            k = (i//2+j+i % 2) % 3 if i % 2 else (i//2+j+1) % 3; s.face(hx(x, y, R*.93, .004), CLOTH, A[k]); s.face(hx(x, y, R*.52, .007), CLOTH, B_[k])
def sky(s):
    """points of light in the dark ceiling, warm strips round its edge"""
    k = random.Random(12); cx, z = HX-.65, 3.32
    for i in range(210): x, y, r = k.uniform(-cx+.1, cx-.1), k.uniform(-1.6, 1.55), k.choice((.006, .006, .009, .014)); s.face([(x+r*math.cos(-q*1.257), y+r*math.sin(-q*1.257), z-.004) for q in range(5)], k.choice((STRIP, STRIP, BAY)), OFF)
    for y in (-2.06, 2.06): box(s, (0, y, 3.05), (2*cx-.1, .05, .035), BAY); box(s, (0, y-math.copysign(.045, y), 3.035), (2*cx-.1, .03, .09), PAINT, WALNUT)
def hearth(s, col):
    X, Y = HEARTH; k = random.Random(7); cyl(s, (X, Y, 0), (X, Y, .06), .60, None, 36, PAINT, BLK); cyl(s, (X, Y, .06), (X, Y, .36), .54, None, 36, PAINT, (.10, .09, .085)); cyl(s, (X, Y, .36), (X, Y, .42), .72, None, 40, PAINT, OAK); cyl(s, (X, Y, .42), (X, Y, .435), .50, None, 36, PAINT, BLK); cyl(s, (X, Y, .435), (X, Y, .44), .42, None, 30, EMBER, OFF); cyl(col, (X, Y, 0), (X, Y, 1.3), .72, None, 16, HULL, OFF)
    for i in range(34): a, r = k.uniform(0, 6.3), .42*math.sqrt(k.random()); blob(s, D2(a)*r+V((X, Y, .455)), (k.uniform(.03, .065), k.uniform(.03, .05), .032), PAINT, shade((.13, .11, .10), k.uniform(.6, 1.5)), 1, 8)
    for i in range(11):
        a, r, h = i*2.4, .05+.028*i, .56-.034*i+k.uniform(-.05, .08); o = V((X, Y, .46))+D2(a)*r*.85; b = a+k.uniform(.6, 2.2); w = k.uniform(.05, .085); ph = k.uniform(0, 6)
        f = lambda u, v: o+D2(b)*(u-.5)*2*w*math.sin(math.pi*min(1, .22+.78*v))+D2(b)*.035*math.sin(4.5*v+ph)*v+UP*h*v+D2(b+1.57)*.03*math.sin(3*v+ph); surf(s, f, 2, 6, FLAME if i % 3 else EMBER, OFF, True)
    cyl(s, (X, Y, .42), (X, Y, 1.24), .47, None, 36, GLASS, OFF, False); [arc(s, X, Y, [(.455, z), (.48, z), (.48, z+.03), (.455, z+.03)], 0, 2*math.pi, 36, PAINT, BRASS) for z in (.42, 1.22)]
    bell(s, (X, Y, 2.30), (X, Y, 1.72), .15, .56, 36, PAINT, BRASS); cyl(s, (X, Y, 2.28), (X, Y, 3.31), .15, None, 24, PAINT, BRASS, False); [cyl(s, (X, Y, z), (X, Y, z+.05), .165, None, 24, PAINT, BLK, False) for z in (2.30, 2.75, 3.24)]; cyl(s, (X, Y, 1.70), (X, Y, 1.74), .565, .565, 36, PAINT, BLK, False)
    for side, c in ((0, RUSTY), (math.pi, RUSTY)):
        a = math.radians(47); arc(s, X, Y, pad(1.24, 1.98, .06, .24, .02), side-a, side+a, 14, CLOTH, shade(c, .6)); arc(s, X, Y, pad(1.88, 2.0, .20, .84, .03), side-a, side+a, 14, CLOTH, shade(c, .8)); m = 4; q = 2*a/m
        for i in range(m): b = side-a+i*q; arc(s, X, Y, pad(1.20, 1.76, .24, .43, .05), b+.006, b+q-.006, 4, CLOTH, c); arc(s, X, Y, pad(1.68, 1.90, .43, .87, .06), b+.006, b+q-.006, 4, CLOTH, shade(c, 1.1))
        for i in range(8): b = side-a+(i+.5)*a/4; o = V((X, Y, 0))+D2(b)*1.62; m_ = M.Translation(o) @ M.Rotation(b, 4, 'Z'); cbox(col, (-.40, -.19, 0), (.10, .19, .43), m_); cbox(col, (.08, -.21, 0), (.38, .21, .87), m_)
        pillow(s, X+1.58*math.cos(side+.55), Y+1.58*math.sin(side+.55), .43, side+.55+math.pi/2, MUST); pillow(s, X+1.58*math.cos(side-.52), Y+1.58*math.sin(side-.52), .43, side-.52+math.pi/2, TEAL)
def films(s, col):
    x = -HX+.05; box(s, (x+.03, .15, 1.70), (.06, 3.9, 2.0), PAINT, INK, .01); display(s, 'cinema', (x+.06, .15, 1.76), F_E, UP, 3.30, 1.65, 0, .05); solid(s, col, (x, -1.75, .10), (x+.46, 2.05, .52), PAINT, WALNUT, .01); box(s, (x+.25, .15, .05), (.40, 3.6, .10), PAINT, BLK)
    for i in range(5): y = -1.37+i*.76; box(s, (x+.465, y, .31), (.02, .73, .36), PAINT, shade(OAK, .9+.1*(i % 2)), .006); box(s, (x+.48, y, .43), (.02, .20, .02), PAINT, BRASS)
    for y in (-2.05, 2.02):          # loudspeakers
        solid(s, col, (x+.03, y-.20, 0), (x+.40, y+.20, 1.25), PAINT, WALNUT, .015); box(s, (x+.405, y, .64), (.012, .35, 1.16), CLOTH, BLK)
        for z, r in ((.30, .13), (.66, .13), (.98, .065)): cyl(s, (x+.41, y, z), (x+.425, y, z), r, None, 22, PAINT, BRASS); cyl(s, (x+.425, y, z), (x+.428, y, z), r*.88, None, 22, PAINT, (.10, .10, .11)); blob(s, (x+.425, y, z), (.012, r*.35, r*.35), PAINT, GUN, 1, 10)
    box(s, (x+.24, -.9, .57), (.32, .46, .09), PAINT, (.12, .12, .13), .01); box(s, (x+.402, -.9, .57), (.004, .30, .02), GREEN); [cyl(s, (x+.40, -1.05+.06*i, .585), (x+.412, -1.05+.06*i, .585), .015, None, 10, PAINT, BRASS) for i in range(2)]; k = random.Random(9); [box(s, (x+.20, .55+.03*i, .60), (.19, .026, .155), PAINT, k.choice((RUSTY, MUST, TEAL, PLUM, SAND, INK))) for i in range(26)]
    # rug, table, seats
    for a, c, z in ((0, PLUM, .010), (.09, SAND, .013), (.13, PLUM, .016), (.50, shade(RUSTY, .8), .019), (.54, PLUM, .022)): quad(s, -10.7+a, -1.75+a, -6.9-a, 2.05-a, z, CLOTH, c)
    sofa(s, col, *SOFA, math.pi/2, 3, TEAL); sofa(s, col, -8.75, 1.62, math.pi-.35, 1, MUST, .74); sofa(s, col, -8.75, -1.22, .30, 1, MUST, .74)
    X, Y = -8.65, .20; o = [(X+.62*math.cos(t), Y+.88*math.sin(t), .36) for t in [2*math.pi*i/28 for i in range(28)]]; extrude(s, o, (0, 0, .045), PAINT, OAK, WALNUT); cbox(col, (X-.45, Y-.70, 0), (X+.45, Y+.70, .405)); [cyl(s, (X+a*.28, Y+b*.48, 0), (X+a*.20, Y+b*.38, .37), .016, .026, 8, PAINT, BRASS) for a in (-1, 1) for b in (-1, 1)]
    solid(s, col, (-6.20, -1.05, .66), (-5.92, 1.35, .70), PAINT, OAK); [box(s, (-6.06, y, .33), (.24, .04, .66), PAINT, WALNUT) for y in (-1.0, .15, 1.30)]; box(s, (-6.06, .15, .16), (.22, 2.3, .03), PAINT, WALNUT); books(s, -6.02, -.72, .175, 1, k); lamp(s, -6.06, 1.12, .70, .48, SAND); [box(s, (-6.06, -.80+i*.035, .29), (.16, .030, .22), PAINT, k.choice((RUSTY, TEAL, MUST, INK, SAND))) for i in range(22)]
    pillow(s, -6.72, 1.05, .43, math.pi/2+.2, RUSTY); pillow(s, -6.72, -.80, .43, math.pi/2-.2, MUST)
def globe(s, x, y, z, r, c, land): cyl(s, (x, y, z), (x, y, z+.02), r*.6, None, 14, PAINT, BRASS); cyl(s, (x, y, z), (x, y, z+r*.4), .012, None, 6, PAINT, BRASS); blob(s, (x, y, z+r*1.35), (r, r, r), PAINT, c, 1, 18); [cyl(s, (x, y, z+r*1.35+q*r-.008), (x, y, z+r*1.35+q*r+.008), r*math.sqrt(1-q*q)*1.012, None, 18, PAINT, land, False) for q in (-.5, -.15, .1, .45)]
def library(s, col):
    a, b, h, d = -11.35, -6.35, 2.36, .34; y = WALL_Y; k = random.Random(21); cbox(col, (a, y, 0), (b, y+d, h)); box(s, ((a+b)/2, y+.012, h/2), (b-a, .02, h), PAINT, shade(WALNUT, .6)); n = 5; w = (b-a)/n; Z = (.42, .80, 1.18, 1.56, 1.94)
    for i in range(n+1): box(s, (a+i*w, y+d/2, h/2), (.045, d, h), PAINT, WALNUT)
    for z in (*Z, h): box(s, ((a+b)/2, y+d/2, z), (b-a, d-.02, .03), PAINT, OAK)
    box(s, ((a+b)/2, y+d/2, h+.03), (b-a+.1, d+.05, .05), PAINT, WALNUT, .012)
    for i in range(n): x = a+(i+.5)*w; box(s, (x, y+d-.01, .21), (w-.06, .02, .36), PAINT, OAK, .006); box(s, (x, y+d+.008, .33), (.20, .016, .018), PAINT, BRASS); [box(s, (a+(i+.5)*w, y+d-.03, z-.022), (w-.2, .015, .010), BAY) for z in Z[1:]+(h,)]
    for i in range(n):
        for j, z in enumerate(Z):
            x = a+i*w+.04; q = (i*3+j*2) % 7; m = {0: 24, 1: 14, 2: 26, 3: 12, 4: 25, 5: 16, 6: 26}[q]; books(s, x, y+.17, z+.015, m, k); X = a+(i+.78)*w
            if q == 1: globe(s, X, y+.18, z+.015, .11, (.10, .24, .34), (.32, .34, .14))
            elif q == 3: plant(s, X, y+.18, z+.015, .22, k)
            elif q == 5:      # model of the ship on a stand
                box(s, (X, y+.18, z+.03), (.12, .08, .03), PAINT, BLK); cyl(s, (X, y+.18, z+.04), (X, y+.18, z+.13), .005, None, 6, PAINT, BRASS); blob(s, (X, y+.18, z+.16), (.17, .045, .028), PAINT, STEEL, .8, 12); box(s, (X-.03, y+.18, z+.20), (.08, .03, .05), PAINT, STEEL); [cyl(s, (X-.20, y+.18+e, z+.16), (X-.12, y+.18+e, z+.16), .018, None, 8, PAINT, BRASS) for e in (-.035, .035)]
    # ladder on a rail
    cyl(s, (a, y+d+.06, 2.24), (b, y+d+.06, 2.24), .014, None, 8, PAINT, BRASS); [cyl(s, (-7.15+e, y+d+.24, .02), (-7.15+e, y+d+.06, 2.26), .018, None, 8, PAINT, OAK) for e in (-.19, .19)]; [cyl(s, (-7.34, y+d+.24-.18*t, .02+2.24*t), (-6.96, y+d+.24-.18*t, .02+2.24*t), .014, None, 8, PAINT, OAK) for t in (.13, .26, .39, .52, .65, .78, .91)]
def piano(s, col):
    x0, x1 = -5.72, -4.24; y = WALL_Y+.07; m = (x0+x1)/2; c = (.045, .03, .03); solid(s, col, (x0, y, .06), (x1, y+.34, 1.24), PAINT, c, .012); box(s, (m, y+.19, 1.26), (x1-x0+.06, .44, .04), PAINT, c, .01); solid(s, col, (x0, y+.33, .60), (x1, y+.64, .68), PAINT, c, .01)
    for k in (-1, 1): box(s, (m+k*.72, y+.49, .76), (.05, .30, .20), PAINT, c, .01); box(s, (m+k*.70, y+.58, .33), (.07, .07, .60), PAINT, c, .012)
    w = 1.36/52; [box(s, (m-.68+(i+.5)*w, y+.52, .695), (w-.0025, .19, .03), PAINT, (.82, .80, .74)) for i in range(52)]; [box(s, (m-.68+i*w, y+.475, .715), (w*.55, .10, .03), PAINT, BLK) for i in range(1, 52) if (i+5) % 7 not in (0, 3)]
    box(s, (m, y+.355, .98), (1.30, .02, .36), PAINT, WALNUT); box(s, (m, y+.40, .86), (.70, .05, .02), PAINT, BRASS); [box(s, (m+q*.055, y+.62, .13), (.03, .12, .012), PAINT, BRASS) for q in (-1, 0, 1)]
    for k in (-1, 1): o = V((m+k*.13, y+.415, 1.0)); u = V((0, -.18, 1)).normalized(); obox(s, o, WEST, u, WEST.cross(u), .125, .15, .002, PAINT, WHT); [obox(s, o+u*(.10-.05*r-.008*l)+WEST.cross(u)*.003, WEST, u, WEST.cross(u), .105, .0012, .0006, PAINT, BLK) for r in range(5) for l in range(4)]
    solid(s, col, (m-.38, y+.98, .42), (m+.38, y+1.30, .52), CLOTH, PLUM, .03); [cyl(s, (m+a*.32, y+1.14+b*.11, 0), (m+a*.32, y+1.14+b*.11, .43), .018, .024, 8, PAINT, c) for a in (-1, 1) for b in (-1, 1)]; lamp(s, x0+.20, y+.18, 1.28, .30, MUST, BRASS, .11); plant(s, x1-.20, y+.18, 1.28, .32, random.Random(2))
def photos(s):
    P = (('SATURN BY SAIL', (.74, .50, .22), (.24, .10, .07), (.95, .84, .55), 2), ('OLD LUNA', (.05, .08, .14), (.50, .50, .48), (.20, .42, .62), 0), ('CALYPSO BAY', (.12, .36, .42), (.08, .22, .30), (.95, .55, .25), 1)); [poster(s, W(x, 1.86, .005), F_N, .56, .82, *p) for x, p in zip((-3.45, -2.72, -1.99), P)]
    [box(s, W(x, 1.86, .010), (w, .02, h), PAINT, OAK) for q in (-3.45, -2.72, -1.99) for x, w, h in ((q-.30, .03, .90), (q+.30, .03, .90))]; [box(s, W(q, z, .012), (.63, .024, .03), PAINT, OAK) for q in (-3.45, -2.72, -1.99) for z in (1.435, 2.285)]
    for i, c in enumerate((RUSTY, TEAL, MUST, PLUM, (.10, .22, .40))):      # mission patches over the piano
        o = W(-5.55+i*.285, 1.98, .008); cyl(s, W(-5.55+i*.285, 1.98), o, .115, None, 22, CLOTH, c); disc(s, o+NORTH*.002, WEST, UP, .092, CLOTH, INK, 22); disc(s, o+NORTH*.004+V((.02, 0, -.02)), WEST, UP, .045+.006*i, CLOTH, shade(c, 1.4), 18); s.face([o+NORTH*.006+q for q in (V((-.07, 0, -.05)), V((.075, 0, .055)), V((.05, 0, .062)))][::-1], PAINT, WHT); s.face([o+NORTH*.0055+q for q in (V((-.07, 0, -.05)), V((.075, 0, .055)), V((.05, 0, .062)))], PAINT, WHT)
def chess(s, col):
    X, Y = CHESS; cyl(s, (X, Y, .69), (X, Y, .73), .42, None, 32, PAINT, WALNUT); cyl(s, (X, Y, 0), (X, Y, .69), .035, None, 10, PAINT, BRASS); cyl(s, (X, Y, 0), (X, Y, .03), .26, .22, 20, PAINT, BRASS); cyl(col, (X, Y, 0), (X, Y, .73), .40, None, 12, HULL, OFF); q = .044; box(s, (X, Y, .739), (q*8+.04, q*8+.04, .018), PAINT, OAK)
    for i in range(8):
        for j in range(8): x, y = X+(i-3.5)*q, Y+(j-3.5)*q; quad(s, x-q/2, y-q/2, x+q/2, y+q/2, .7492, PAINT, (.72, .62, .44) if (i+j) % 2 else (.16, .07, .035))
    for a in (-1, 1): tub(s, col, X, Y+a*.80, math.pi if a > 0 else 0, PLUM)
def tub(s, col, x, y, a, c):
    """small round-backed armchair"""
    turned(s, x, y, a); cbox(col, (-.33, -.33, 0), (.33, .30, .44), s.M); cbox(col, (-.33, -.36, .44), (.33, -.16, .80), s.M); cyl(s, (0, 0, 0), (0, 0, .03), .22, .18, 18, PAINT, BRASS); cyl(s, (0, 0, .03), (0, 0, .26), .03, None, 10, PAINT, BRASS, False); cyl(s, (0, 0, .25), (0, 0, .33), .27, .31, 24, CLOTH, shade(c, .8)); cyl(s, (0, 0, .33), (0, 0, .45), .29, .27, 24, CLOTH, shade(c, 1.25))
    old = s.M; arc(s, 0, 0, pad(.27, .37, .28, .80, .035), math.radians(178), math.radians(362), 16, CLOTH, c); s.mat(M())
def jukebox(s, col):
    x, y = 1.62, WALL_Y; w, h = .44, 1.02; out = lambda k, zz=0: [(x+w*k, y, zz), (x+w*k, y, h)]+[(x+w*k*math.cos(t), y, h+.50*k*math.sin(t)) for t in [math.pi*i/16 for i in range(1, 16)]]+[(x-w*k, y, h), (x-w*k, y, zz)]
    P = [V(p) for p in out(1)][::-1]; cbox(col, (x-w, y, 0), (x+w, y+.56, 1.45)); extrude(s, P, NORTH*.50, PAINT, WALNUT)
    for a, b, m, c, d in ((.96, .88, GROW, OFF, .52), (.86, .79, EMBER, OFF, .515), (.77, .71, PAINT, BRASS, .53)):
        A, B_ = ([V(p)+NORTH*d for p in out(k, .10)] for k in (a, b))
        for i in range(len(A)-1): s.face([A[i], B_[i], B_[i+1], A[i+1]], m, c); s.face([A[i], A[i+1], A[i+1]-NORTH*.05, A[i]-NORTH*.05], PAINT, BRASS); s.face([B_[i+1], B_[i], B_[i]-NORTH*.05, B_[i+1]-NORTH*.05], PAINT, BRASS)
    display(s, 'juke', (x, y+.50, 1.12), F_N, UP, .54, .50, 0, .015, BRASS); keys(s, (x, y+.502, .76), F_N, UP, .52, .09, 12, 2, .5); box(s, (x, y+.505, .40), (.56, .02, .50), PAINT, (.20, .08, .03)); [box(s, (x+(i-4)*.062, y+.52, .40), (.018, .02, .48), PAINT, BRASS) for i in range(9)]; [cyl(s, (x+k*.36, y+.45, 0), (x+k*.36, y+.45, .10), .03, None, 8, PAINT, BLK) for k in (-1, 1)]
def machine(s, col, x, w, c, title, name, wide=False):
    """arcade cabinet against the corridor wall"""
    y = WALL_Y; q = lambda pts: [(x-w/2, y+a, z) for a, z in pts]; side = ((.02, .02), (.78, .02), (.78, .30), (.72, .90), (.82, .98), (.80, 1.05), (.48, 1.12), (.36, 1.66), (.62, 1.74), (.62, 1.98), (.02, 1.98)); cbox(col, (x-w/2, y, 0), (x+w/2, y+.80, 1.98)); extrude(s, q(side), EAST*w, PAINT, INK)
    for k in (-1, 1): o = [(x+k*w/2, y+a, z) for a, z in side]; extrude(s, o if k > 0 else [V(p)-EAST*.025 for p in o], EAST*.025, PAINT, c); [s.face([(x+k*(w/2+.0275), y+a, z) for a, z in (pts if k > 0 else pts[::-1])], PAINT, shade(c, m)) for pts, m in ((((.10, .15), (.60, .15), (.40, .90), (.10, 1.50)), 1.7), (((.10, .15), (.38, .15), (.22, .80), (.10, 1.10)), .45))]
    t = math.atan2(.12, .54); u = V((0, -math.sin(t), math.cos(t))); n = WEST.cross(u); screen(s, name, V((x, y+.42, 1.39))+n*.006, WEST, u, w-.10, min(.50, (w-.10)/(2 if wide else 1)))
    box(s, (x, y+.625, 1.86), (w-.04, .012, .21), PAINT, shade(c, .55)); [box(s, (x, y+.632, 1.86+q*.095), (w-.06, .008, .012), BAY) for q in (-1, 1)]; text(s, title, min(.13, w*1.22/len(title)), (x, y+.6325, 1.857), F_N, UP, BAY, OFF, 3); r = V((0, .32, .07)).normalized(); up = V((0, -.32, .07)).normalized(); m = WEST.cross(up)
    for k in ((-1, 1) if wide else (0,)):
        o = V((x+k*w*.25, y+.64, 1.087)); a = o+V((.14, 0, 0)); cyl(s, a, a+UP*.09, .008, None, 6, PAINT, STEEL); blob(s, a+UP*.10, (.022,)*3, PAINT, (.70, .05, .03), 1, 10); [cyl(s, o+V((-.02-.07*i, .02*(i % 2), 0)), o+V((-.02-.07*i, .02*(i % 2), .018)), .022, None, 12, (GREEN, RED, BAY)[i], OFF) for i in range(3)]
    for k in (-1, 1): box(s, (x+k*.09, y+.765, .58), (.11, .03, .15), PAINT, BLK); box(s, (x+k*.09, y+.785, .60), (.012, .006, .05), RED)
def arcade(s, col): machine(s, col, 2.78, .70, RUSTY, 'COMET RUN', 'arcade'); machine(s, col, 3.62, .70, TEAL, 'DEEP MINER', 'arcade2'); machine(s, col, 4.86, 1.30, PLUM, 'ORBIT LEAGUE', 'match', True); [stool(s, x, -1.72, INK, .58) for x in (4.55, 5.17)]; s.face([(x, WALL_Y+.004, z) for x, z in ((2.4, 2.18), (5.55, 2.18), (5.55, 2.50), (2.4, 2.50))][::-1], PAINT, INK); text(s, 'NO SORE LOSERS', .20, W(3.98, 2.34, .012), F_N, UP, GROW, OFF, 2)
def ball(s, x, y, z, c, r=.029, stripe=False):
    blob(s, (x, y, z+r), (r, r, r), PAINT, WHT if stripe else c, 1, 12)
    if stripe: cyl(s, (x, y, z+r*.6), (x, y, z+r*1.4), r*1.01, None, 12, PAINT, c, False)
BALLS = [((.62, .42, .03), 0), ((.05, .10, .38), 0), ((.60, .05, .03), 0), ((.16, .05, .24), 0), ((.70, .24, .03), 0), ((.03, .24, .10), 0), ((.24, .04, .03), 0), (BLK, 0), ((.62, .42, .03), 1), ((.05, .10, .38), 1), ((.60, .05, .03), 1), ((.16, .05, .24), 1), ((.70, .24, .03), 1), ((.03, .24, .10), 1), ((.24, .04, .03), 1)]
FZ = .800
def pool(s, col):
    X, Y = POOL; a, b = 1.12, .56; cbox(col, (X-a-.15, Y-b-.15, 0), (X+a+.15, Y+b+.15, .86)); box(s, (X, Y, .73), (2*a+.24, 2*b+.24, .13), PAINT, WALNUT, .015); quad(s, X-a, Y-b, X+a, Y+b, FZ, CLOTH, FELT)
    for k in (-1, 1):
        box(s, (X, Y+k*(b+.09), .825), (2*a+.36, .14, .055), PAINT, OAK, .014); box(s, (X+k*(a+.09), Y, .825), (.14, 2*b+.04, .055), PAINT, OAK, .014)
        for q in (-1, 1): box(s, (X+q*a/2, Y+k*(b-.0), .818), (a-.17, .05, .036), CLOTH, shade(FELT, 1.25), .008); [cyl(s, (X+q*(.28+.28*i), Y+k*(b+.09), .852), (X+q*(.28+.28*i), Y+k*(b+.09), .8545), .010, None, 8, PAINT, BRASS) for i in range(3)]
        box(s, (X+k*(a-.0), Y, .818), (.05, 2*b-.17, .036), CLOTH, shade(FELT, 1.25), .008)
        for q in (-1, 0, 1): x, y = X+q*(a+.012*abs(q)), Y+k*(b+.012+.018*(q == 0)); cyl(s, (x, y, FZ), (x, y, .8535), .062, None, 16, PAINT, BLK); cyl(s, (x, y, .8535), (x, y, .8555), .070, None, 16, PAINT, BRASS, False)
        for q in (-1, 1): cyl(s, (X+q*(a-.12), Y+k*(b-.08), 0), (X+q*(a-.12), Y+k*(b-.08), .68), .05, .085, 14, PAINT, WALNUT); cyl(s, (X+q*(a-.12), Y+k*(b-.08), 0), (X+q*(a-.12), Y+k*(b-.08), .05), .06, None, 14, PAINT, BRASS)
    text(s, 'MAGNETIC TABLE   WATCHES OFF', .052, (X, Y-b-.1215, .735), F_S, UP, PAINT, BRASS, 1); quad(s, X-a*.5-.004, Y-b+.03, X-a*.5+.004, Y+b-.03, FZ+.0015, PAINT, SAND)
    box(s, (X, Y, 1.98), (1.70, .36, .05), PAINT, BRASS, .015); extrude(s, [(X-.85, Y-.24, 1.84), (X-.85, Y+.24, 1.84), (X-.85, Y+.12, 2.0), (X-.85, Y-.12, 2.0)], EAST*1.70, PAINT, (.05, .20, .15)); box(s, (X, Y, 1.835), (1.60, .36, .012), BAY); [cyl(s, (X+k*.7, Y, 2.0), (X+k*.7, Y, 3.32), .008, None, 6, PAINT, BRASS) for k in (-1, 1)]
def cue(s, p, q): p, q = V(p), V(q); cyl(s, p, p.lerp(q, .35), .015, .011, 8, PAINT, INK); cyl(s, p.lerp(q, .35), q, .011, .006, 8, PAINT, (.62, .44, .24)); cyl(s, q, q+(q-p).normalized()*.014, .006, None, 6, PAINT, (.10, .25, .55))
def darts(s):
    x = 6.35; box(s, W(x, 1.45, .03), (.62, .05, 1.70), PAINT, WALNUT, .01); [box(s, W(x, z, .08), (.56, .07, .05), PAINT, OAK, .01) for z in (.72, 1.95)]; [cue(s, W(x-.21+.105*i, .75, .09), W(x-.21+.105*i, 2.16, .09)) for i in (0, 1, 3, 4)]
    x, z = 7.45, 1.73; cyl(s, W(x, z), W(x, z, .05), .34, None, 36, PAINT, BLK); o = W(x, z, .052); cs = ((.66, .58, .42), (.05, .05, .05), (.50, .05, .04), (.05, .28, .12))
    for i in range(20):
        t0, t1 = math.pi*(i-.5)/10, math.pi*(i+.5)/10; P = lambda r, t: o+(WEST*math.sin(t)+UP*math.cos(t))*r
        for r0, r1, c in ((.03, .13, cs[i % 2]), (.13, .142, cs[2+i % 2]), (.142, .218, cs[i % 2]), (.218, .232, cs[2+i % 2])): s.face([P(r0, t0), P(r0, t1), P(r1, t1), P(r1, t0)][::-1], PAINT, c)
        text(s, str((20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)[i]), .042, P(.275, math.pi*i/10)+NORTH*.001, F_N, UP, PAINT, WHT, 1)
    disc(s, o, WEST, UP, .03, PAINT, cs[3], 14); disc(s, o+NORTH*.001, WEST, UP, .014, PAINT, cs[2], 10)
    for a, r, c in ((.4, .08, (.60, .05, .03)), (2.2, .13, (.60, .05, .03)), (5.1, .19, (.60, .05, .03)), (3.6, .30, BLUE)): p = o+(WEST*math.sin(a)+UP*math.cos(a))*r; q = p+NORTH*.13+UP*.012; cyl(s, p, p.lerp(q, .6), .004, .006, 6, PAINT, BRASS); cyl(s, p.lerp(q, .6), q, .003, None, 5, PAINT, c); [s.face(f, PAINT, c) for d in (UP*.022, EAST*.022) for g in ([p.lerp(q, .75)-d, p.lerp(q, .75)+d, q+d, q-d],) for f in (g, g[::-1])]
    display(s, 'scores', W(8.35, 1.72), F_N, UP, .66, .66, 5); s.face([(7.05, -.62, .010), (7.85, -.62, .010), (7.85, -.57, .010), (7.05, -.57, .010)], PAINT, BRASS)
def bar(s, col):
    x0, x1, y0, y1 = BAR; m = (y0+y1)/2; solid(s, col, (x0+.10, y0, .12), (x1, y1, 1.02), PAINT, WALNUT); box(s, ((x0+x1)/2+.05, m, .06), (x1-x0-.16, y1-y0, .12), PAINT, BLK); box(s, ((x0+x1)/2, m, 1.05), (x1-x0+.12, y1-y0+.12, .06), PAINT, (.12, .06, .035), .02); box(s, (x0-.055, m, 1.05), (.012, y1-y0+.02, .025), PAINT, BRASS)
    n = 24; [box(s, (x0+.085, lerp(y0, y1, (i+.5)/n), .58), (.03, (y1-y0)/n-.03, .82), PAINT, shade(OAK, .8+.3*((i*5) % 3)/2), .006) for i in range(n)]; box(s, (x0+.05, m, .985), (.05, y1-y0-.05, .02), EMBER); cyl(s, (x0-.06, y0+.05, .20), (x0-.06, y1-.05, .20), .022, None, 10, PAINT, BRASS); [limb(s, [(x0-.06, y, .20), (x0+.08, y, .20)], .014, BRASS, BRASS) for y in (y0+.2, m, y1-.2)]
    [barstool(s, x0-.46, y0+.42+i*.70, (RUSTY, TEAL)[i % 2]) for i in range(5)]
    # taps, glasses drying, till
    Y = -.55; box(s, (9.62, Y, 1.40), (.12, .74, .09), PAINT, BRASS, .03); [cyl(s, (9.62, Y+k*.28, 1.08), (9.62, Y+k*.28, 1.38), .028, None, 12, PAINT, BRASS) for k in (-1, 1)]
    for i, c in enumerate(((.60, .10, .04), MUST, TEAL, WHT)): y = Y-.27+i*.18; cyl(s, (9.68, y, 1.38), (9.74, y, 1.30), .012, None, 8, PAINT, BRASS); cyl(s, (9.62, y, 1.44), (9.60, y, 1.66), .014, .024, 8, PAINT, c)
    box(s, (9.60, 1.10, 1.17), (.26, .34, .17), PAINT, GUN, .03); display(s, 'drinks', (9.74, 1.10, 1.42), F_E, V((-.25, 0, 1)).normalized(), .34, .34); [glass(s, 9.50+.09*(i % 3), .25+.10*(i//3), 1.08) for i in range(9)]
    # back bar
    X = HX-.05; solid(s, col, (X-.46, -2.6, 0), (X, 1.9, .92), PAINT, WALNUT); box(s, (X-.24, -.35, .945), (.52, 4.54, .05), PAINT, (.12, .06, .035), .012); [box(s, (X-.47, -2.32+i*.62, .48), (.025, .58, .74), PAINT if i not in (2, 3) else GLASS, OAK, 0) for i in range(7)]; [box(s, (X-.49, -2.32+i*.62+.2, .62), (.02, .02, .18), PAINT, BRASS) for i in range(7)]; k = random.Random(4)
    box(s, (X-.012, -.35, 1.72), (.02, 3.5, 1.42), PAINT, (.05, .035, .05)); cbox(col, (X-.24, -2.1, 1.2), (X, 1.4, 2.4))
    for z in (1.28, 1.64, 2.0):
        box(s, (X-.12, -.35, z), (.22, 3.5, .028), PAINT, OAK); box(s, (X-.03, -.35, z+.020), (.02, 3.4, .012), BAY); y = -2.02
        while y < 1.32: r = k.uniform(.028, .042); y += r+.012; bottle(s, X-.12+k.uniform(-.03, .03), y, z+.014, k.uniform(.20, .30), r, k.choice(((.10, .26, .10), (.42, .20, .04), (.62, .44, .10), (.10, .20, .34), (.45, .06, .05), (.60, .58, .50), (.20, .07, .24))), k.choice((BRASS, BLK, WHT))); y += r+k.choice((.008, .008, .06))
    text(s, 'THE LONG WAY HOME', .27, (X-.030, -.35, 2.60), F_W, UP, GROW, OFF, 3); box(s, (X-.004, -.35, 2.60), (.012, 3.5, .38), PAINT, INK)
    box(s, (X-.26, 1.45, 1.13), (.36, .50, .34), PAINT, STAIN, .03); box(s, (X-.445, 1.45, 1.20), (.01, .30, .06), GREEN); cyl(s, (X-.45, 1.45, 1.10), (X-.52, 1.45, 1.06), .014, None, 8, PAINT, BLK); [mug(s, X-.24, 1.32+.10*i, 1.30, c) for i, c in enumerate((RUSTY, WHT, TEAL))]; box(s, (X-.24, -1.6, .966), (.40, .52, .012), PAINT, STAIN); cyl(s, (X-.10, -1.6, .97), (X-.10, -1.6, 1.16), .012, None, 8, PAINT, STAIN); cyl(s, (X-.10, -1.6, 1.16), (X-.26, -1.6, 1.13), .011, None, 8, PAINT, STAIN)
    [pendant(s, x0+.30, y, 1.98, 3.0, MUST, .16) for y in (-1.5, -.25, 1.0)]
def barstool(s, x, y, c): cyl(s, (x, y, 0), (x, y, .025), .20, .17, 18, PAINT, BRASS); cyl(s, (x, y, .02), (x, y, .68), .028, None, 10, PAINT, BRASS, False); cyl(s, (x, y, .24), (x, y, .26), .16, None, 18, PAINT, BRASS); cyl(s, (x, y, .67), (x, y, .71), .15, .19, 18, PAINT, WALNUT); cyl(s, (x, y, .71), (x, y, .78), .19, .175, 20, CLOTH, c)
def seats(s, col):
    """padded bench under the windows, drawers below"""
    k = random.Random(8); C = (TEAL, RUSTY, MUST, TEAL, PLUM, RUSTY)
    for a, b in ((-10.4, -1.2), (1.6, 8.8)):
        solid(s, col, (a, 2.34, .08), (b, Y1, .36), PAINT, WALNUT); box(s, ((a+b)/2, 2.66, .04), (b-a-.05, .5, .08), PAINT, BLK); cbox(col, (a, 2.30, .3), (b, Y1, .46)); n = round((b-a)/.92); w = (b-a)/n
        for i in range(n):
            x = a+(i+.5)*w; box(s, (x, 2.61, .41), (w-.012, .62, .11), CLOTH, shade(C[1], .75) if i % 2 else shade(C[1], .9), .035); box(s, (x, 2.335, .22), (w-.03, .02, .22), PAINT, OAK, .005); cyl(s, (x, 2.325, .24), (x, 2.305, .24), .014, .018, 10, PAINT, BRASS)
            if i % 3 != 1: pillow(s, x+k.uniform(-.15, .15), 2.72, .455, math.pi+k.uniform(-.3, .3), k.choice(C), .20, .30)
        for x in (a, b): box(s, (x, 2.61, .30), (.05, .62, .60), PAINT, OAK, .012)
    plant(s, -10.95, 2.45, 0, 1.0, k); cyl(s, (-10.95, 2.45, 0), (-10.95, 2.45, .13), .19, .22, 20, PAINT, BRASS); plant(s, 9.35, 2.50, 0, .9, k); cyl(s, (9.35, 2.50, 0), (9.35, 2.50, .13), .19, .22, 20, PAINT, BRASS); [cbox(col, (x-.18, 2.28, 0), (x+.18, 2.68, .5)) for x in (-10.95, 9.35)]
def telescope(s, col):
    o = V((-.35, 2.32, 1.18)); [cyl(s, (o.x+.28*math.cos(t), o.y+.28*math.sin(t), 0), o, .012, .018, 8, PAINT, WALNUT) for t in (.9, 3.0, 5.0)]; cbox(col, (-.6, 2.1, 0), (-.1, 2.6, 1.2)); d = V((-.18, .93, .30)).normalized(); blob(s, o, (.04,)*3, PAINT, BLK, 1, 10); o = o+UP*.06
    for a, b, r0, r1, c in ((-.30, .20, .035, .045, BRASS), (.20, .42, .052, .058, INK), (.42, .45, .062, .062, BRASS), (-.40, -.30, .020, .020, BLK), (-.20, -.17, .042, .042, BLK)): cyl(s, o+d*a, o+d*b, r0, r1, 16, PAINT, c)
    disc(s, o+d*.452, d.orthogonal(), d.cross(d.orthogonal()), .05, PAINT, (.10, .16, .30)); cbox(col, (.40, 2.35, 0), (1.15, 2.85, 1.05)); cyl(s, (.78, 2.62, 0), (.78, 2.62, .98), .04, None, 12, PAINT, BRASS); cyl(s, (.78, 2.62, 0), (.78, 2.62, .03), .20, .17, 18, PAINT, BRASS); u = V((0, .75, .66)).normalized(); display(s, 'stars', V((.78, 2.60, 1.04)), F_S, u, .72, .36, 0, .02, BRASS)

# ================================================================== SETTINGS
def book(s, x, y, z, a, c): turned(s, x, y, a, z); [obox(s, V((k*.075, 0, .012)), EAST, NORTH, UP, .072, .11, .010, PAINT, WHT) for k in (-1, 1)]; box(s, (0, 0, .004), (.31, .23, .006), PAINT, c); [box(s, (k*.075, .07-.022*i, .0235), (.105, .004, .001), PAINT, GREY) for k in (-1, 1) for i in range(7)]; s.mat(M())
def throw(s, x, y, z, a, w, c, d=.62):
    """blanket over the back and seat of a sofa that faces +y before turning"""
    turned(s, x, y, a, z); L = [(-.52, .42), (-.505, .87), (-.42, .90), (-.24, .885), (-.17, .80), (-.165, .47), (.05, .455), (.38, .46), (.49, .40), (.50, .20)]; cloth(s, lambda u, v: V(((u-.5)*w*(1+.04*math.sin(7*v)), lerp(L[min(8, int(v*9))][0], L[min(8, int(v*9))+1][0], v*9-min(8, int(v*9))), lerp(L[min(8, int(v*9))][1], L[min(8, int(v*9))+1][1], v*9-min(8, int(v*9)))+.012*math.sin(16*u+4*v)+.012)), 12, 9, c); s.mat(M())
def bowl(s, x, y, z, c, k): bell(s, (x, y, z), (x, y, z+.11), .06, .14, 18, PAINT, c, WHT); [blob(s, (x+r*math.cos(t), y+r*math.sin(t), z+.10+.03*(1-r/.12)), (.018, .016, .014), CLOTH, (.80, .68, .38), 1, 6) for t, r in [(k.uniform(0, 6.3), .115*math.sqrt(k.random())) for _ in range(46)]]
def bean(s, col, x, y, c): blob(s, (x, y, .20), (.46, .44, .21), CLOTH, c, .9, 18); blob(s, (x+.22, y, .40), (.22, .36, .22), CLOTH, shade(c, 1.1), .9, 16)
def pieces(s, late):
    X, Y = CHESS; q = .044; k = random.Random(5); H = (.050, .058, .062, .078, .085, .062, .058, .050); L = [(i, j) for j in (0, 1, 6, 7) for i in range(8)]
    for i, j in L:
        w = j < 4; h = .040 if j in (1, 6) else H[i]; x, y = i, j
        if late and k.random() < .45: continue
        if late and k.random() < .5: x, y = (i+k.choice((0, 1))) % 8, j+(k.choice((1, 2)) if w else -k.choice((1, 2)))
        p = (X+(x-3.5)*q, Y+(y-3.5)*q, .7492); c = (.76, .66, .46) if w else (.07, .035, .025); cyl(s, p, V(p)+UP*.010, .015, None, 10, PAINT, c); cyl(s, V(p)+UP*.010, V(p)+UP*h*.75, .011, .006, 8, PAINT, c); blob(s, V(p)+UP*h*.82, (.010, .010, .012), PAINT, c, 1, 8)
def table_balls(s, kind):
    X, Y = POOL; k = random.Random(kind); P = []
    if kind == 'A': n = 0; [P.append((X+.55+i*.0505, Y+(j-i/2)*.0585)) for i in range(5) for j in range(i+1)]; box(s, (X-.8, Y+.30, FZ+.012), (.022, .022, .022), PAINT, (.10, .25, .55))
    else:
        while len(P) < (15 if kind == 'B' else 9):
            p = (X+k.uniform(-1.0, 1.0), Y+k.uniform(-.46, .46))
            if all(math.hypot(p[0]-a, p[1]-b) > .08 for a, b in P): P.append(p)
    order = [0, 8, 1, 9, 7, 2, 3, 10, 4, 11, 12, 5, 13, 6, 14]; [ball(s, *p, FZ, *((BALLS[i][0], .029, BALLS[i][1]))) for p, i in zip(P, order)]; ball(s, X-.56, Y+(.0 if kind == 'A' else .27), FZ, WHT)
def balloon(s, x, y, z, c, tie): blob(s, (x, y, z), (.13, .13, .16), PAINT, c, 1, 14); cyl(s, (x, y, z-.175), (x, y, z-.155), .016, .006, 8, PAINT, c); cyl(s, tie, (x, y, z-.17), .0022, None, 4, PAINT, WHT)
def setting(s, kind):
    k = random.Random('lounge'+kind); table_balls(s, kind); X, Y = HEARTH; T = .405; hx = lambda a, r=.63: (X+r*math.cos(a), Y+r*math.sin(a), .42)
    if kind == 'A':
        pieces(s, True); mug(s, CHESS[0]+.30, CHESS[1]+.12, .73, TEAL); mug(s, *hx(.3), RUSTY); mug(s, *hx(3.4), MUST); book(s, X-1.46, Y-.42, .435, .4, PLUM); book(s, -8.45, .55, T, .3, RUSTY); mug(s, -8.9, .55, T, TEAL); book(s, 3.4, 2.55, .47, 2.6, INK); mug(s, 3.85, 2.60, .465, WHT)
        cat(s, X+1.48, Y+.10, .435); guitar(s, -3.05, WALL_Y+.24, 0); throw(s, *SOFA, 0, math.pi/2, .75, SAND); throw(s, -8.75, 1.62, 0, math.pi-.35, .55, RUSTY); [glass(s, 9.45, y, 1.08, c) for y, c in ((-1.4, (.50, .20, .04)), (.02, (.40, .06, .05)))]; cue(s, (4.75, -.33, .86), (6.15, -.24, .868)); [book(s, -10.0+i*.9, 2.60, .47, k.uniform(0, 6), c) for i, c in ((0, TEAL), (5, MUST))]; slipper(s, X-1.0, Y-.55, .4)
    elif kind == 'B':
        pieces(s, False)
        L = 5.6; f = lambda t: V((-L/2+L*t, 2.02, 2.86-.34*4*t*(1-t)*.6)); msg = 'HAPPY 40TH CHIEF'; n = len(msg)      # banner across the windows
        [cyl(s, f(i/20), f((i+1)/20), .004, None, 4, PAINT, WHT, False) for i in range(20)]
        for i, ch in enumerate(msg):
            if ch == ' ': continue
            o = f((i+.5)/n); c = (RUSTY, MUST, TEAL, PLUM)[i % 4]; F = [(o.x-.15, o.y, o.z), (o.x-.15, o.y, o.z-.26), (o.x, o.y, o.z-.36), (o.x+.15, o.y, o.z-.26), (o.x+.15, o.y, o.z)]; s.face(F, CLOTH, c); s.face([V(q)+NORTH*.010 for q in F[::-1]], CLOTH, c); text(s, ch, .20, (o.x, o.y-.004, o.z-.14), F_S, UP, PAINT, WHT, 3)
        for x, y, z, c, t in ((-2.35, .9, 2.35, RUSTY, (-1.95, .9, .87)), (-2.55, .55, 2.10, MUST, (-1.95, .7, .87)), (-2.2, 1.25, 2.05, TEAL, (-1.95, 1.1, .87)), (9.1, 1.45, 2.42, PLUM, (9.4, 1.45, 1.08)), (8.95, 1.7, 2.15, MUST, (9.4, 1.5, 1.08)), (-10.9, -2.3, 2.6, RUSTY, (-11.3, -2.1, 1.25)), (3.0, 2.2, 2.95, TEAL, (3.1, 2.4, 2.3)), (-7.3, .8, 3.10, MUST, (-7.2, .9, 2.35)), (6.8, -1.1, 3.12, RUSTY, (6.9, -1.0, 2.4))): balloon(s, x, y, z, c, t)
        balloon(s, 2.7, 1.55, .17, MUST, (2.8, 1.7, .01)); balloon(s, -5.1, .9, .17, TEAL, (-5.2, 1.1, .01))
        for i in range(150): x, y = k.uniform(-7, 9), k.uniform(-2.0, 1.9); a = k.uniform(0, 6); r = .018; abs(x-POOL[0]) > 1.4 and s.face([(x+r*math.cos(a+q*1.571), y+r*math.sin(a+q*1.571)*.7, .010) for q in range(4)], PAINT, k.choice((RUSTY, MUST, TEAL, WHT, (.6, .1, .3))))
        cx, cy = -8.65, .2; cyl(s, (cx, cy, T), (cx, cy, T+.02), .24, None, 26, PAINT, STAIN); arc(s, cx, cy, pad(.004, .18, T+.02, T+.15, .003), .9, 6.1, 26, CLOTH, (.36, .17, .08)); arc(s, cx, cy, pad(.004, .186, T+.135, T+.165, .003), .9, 6.1, 26, PAINT, (.80, .72, .62)); [cyl(s, (cx+.11*math.cos(1.3+i*.75), cy+.11*math.sin(1.3+i*.75), T+.165), (cx+.11*math.cos(1.3+i*.75), cy+.11*math.sin(1.3+i*.75), T+.225), .005, None, 6, PAINT, (RUSTY, WHT, TEAL)[i % 3]) for i in range(6)]
        cups = [hx(a) for a in (.2, .5, 2.6, 3.9, 5.2)]+[(-8.35, -.35, T), (-8.95, .72, T), (-8.5, .78, T), (CHESS[0]+.3, CHESS[1], .73), (CHESS[0]-.32, CHESS[1]+.1, .73), (POOL[0]+1.21, POOL[1]+.2, .853)]+[(9.45, -1.7+i*.31, 1.08) for i in range(9) if i not in (3, 4, 5)]; [cyl(s, p, V(p)+UP*.115, .030, .042, 12, PAINT, k.choice((RUSTY, TEAL, MUST))) for p in cups]
        for x, y, a in ((1.9, -1.8, .4), (-5.4, 1.75, 2.), (7.7, 1.75, 1.2)): d = D2(a); cyl(s, (x, y, .042), V((x, y, .034))+d*.115, .042, .030, 12, PAINT, MUST)
        [bottle(s, x, y, z, .28, .038, c, BRASS) for x, y, z, c in ((9.60, -1.2, 1.08, (.10, .26, .10)), (9.56, .75, 1.08, (.42, .20, .04)), (-8.3, .35, T, (.10, .26, .10)), (*hx(4.6), (.45, .06, .05)))]; boots(s, -7.75, 1.3, INK, .7); blanket_man(s); cat(s, -4.98, WALL_Y+.27, 1.282); cue(s, (4.7, -1.0, .02), (6.1, -1.25, .02))
    else:
        pieces(s, True); bowl(s, -8.55, .55, T, RUSTY, k); bowl(s, -8.8, -.35, T, TEAL, k); [mug(s, -8.4+.1*(i % 2), .05-.22*i, T, c) for i, c in enumerate((MUST, PLUM))]; bean(s, None, -10.0, .85, PLUM); bean(s, None, -10.0, -.45, RUSTY); throw(s, *SOFA, 0, math.pi/2, 1.7, PLUM); throw(s, -8.75, -1.22, 0, .30, .55, TEAL); [blob(s, (k.uniform(-9.9, -7.6), k.uniform(-1, 1.6), .034), (.016, .014, .012), CLOTH, (.80, .68, .38), 1, 6) for _ in range(34)]
        # fort of cushions and a sheet by the window seat
        def tent(u, v): q = 2*u-1; return V((3.05+q*(.86+.05*math.sin(9*v)), lerp(1.0, 2.24, v), 1.20-1.12*abs(q)**.92+.03*math.sin(math.pi*v)*-1+.015*math.sin(21*v+5*q)*abs(q)))
        cloth(s, tent, 20, 12, SAND); [cloth(s, lambda u, v: tent(u, lerp(a, a+.10, v))+UP*.012, 20, 2, RUSTY) for a in (.12, .45, .78)]; [cyl(s, (3.05, y, 0), (3.05, y, 1.22), .013, None, 8, PAINT, OAK) for y in (1.02, 2.21)]; pillow(s, 3.0, 2.02, .08, math.pi, TEAL); pillow(s, 3.35, 1.95, .08, math.pi-.3, MUST); pillow(s, 2.02, 1.5, 0, 1.3, PLUM)
        box(s, (3.05, 1.62, .05), (1.25, 1.05, .09), CLOTH, PLUM, .03); lamp(s, 3.36, 1.40, .10, .26, MUST, BRASS, .09); box(s, (3.05, .985, .92), (.44, .012, .13), PAINT, OAK); text(s, 'CAPTAIN ONLY', .045, (3.05, .977, .92), F_S, UP, PAINT, WHT, 1); cat(s, 2.86, 1.42, .095); [cyl(s, (3.05+q*.15, .985, .98), (3.05, 1.0, 1.17), .003, None, 4, PAINT, WHT) for q in (-1, 1)]
        mug(s, *hx(.8), TEAL); mug(s, *hx(4.4), RUSTY); book(s, X+1.45, Y-.3, .435, 1.9, TEAL); cue(s, (4.75, -.33, .86), (6.15, -.24, .868)); robot(s, -3.0, -1.35); [glass(s, 9.45, y, 1.08, (.50, .20, .04)) for y in (-.95, 1.15)]
def slipper(s, x, y, a): turned(s, x, y, a); [blob(s, (q*.07, 0, .035), (.045, .125, .032), CLOTH, PLUM, .7, 12) for q in (-1, 1)]; s.mat(M())
def blanket_man(s): throw(s, -8.75, -1.22, 0, .30, .55, PLUM)
def robot(s, x, y): cyl(s, (x, y, .02), (x, y, .09), .17, None, 26, PAINT, INK); cyl(s, (x, y, .09), (x, y, .10), .15, .14, 26, PAINT, STEEL); cyl(s, (x+.05, y, .10), (x+.05, y, .13), .035, None, 14, PAINT, BLK); cyl(s, (x-.07, y, .10), (x-.07, y, .105), .02, None, 10, GREEN, OFF); text(s, 'DUSTIN', .035, (x, y-.07, .1015), EAST, NORTH, PAINT, WHT, 1)
LAMPS = [((-9.9, .15, 1.75), .55, 5.5, 'b'), ((-7.8, 0, 2.7), .6, 6.5, 'w'), ((-6.06, 1.12, 1.35), .45, 4, 'w'), ((-8.85, -2.0, 2.5), .45, 4.5, 'w'), ((-4.2, -1.2, 2.6), .6, 6, 'w'), ((0, .35, 1.0), 1.1, 5.5, 'e'), ((0, -1.8, 2.7), .55, 5.5, 'w'), ((2.0, -1.8, 1.4), .4, 3.5, 'p'), ((4.3, -1.5, 2.2), .5, 5, 'w'), ((5.6, .35, 1.75), .95, 5.5, 'w'), ((8.4, -.6, 2.6), .6, 6, 'w'), ((10.6, -.3, 2.3), .7, 5.5, 'w')]
VIEWS = {'door': ((-.6, -2.6, 1.7), (.25, .8, 1.15), 14, 0), 'films': ((-5.0, -1.3, 1.75), (-9.6, .3, 1.15), 16, 2), 'library': ((-6.4, 1.9, 1.7), (-8.2, -2.6, 1.2), 15, 0), 'games': ((2.0, .9, 1.7), (6.4, -1.0, 1.1), 15, 1), 'bar': ((7.0, 1.7, 1.7), (10.6, -.7, 1.35), 16, 0), 'party': ((1.9, -2.0, 1.75), (-3.2, 1.0, 1.35), 15, 1), 'fort': ((1.0, -1.6, 1.6), (3.5, 1.8, .7), 18, 2), 'piano': ((-3.0, .0, 1.6), (-4.7, -2.9, 1.2), 17, 0), 'arcade': ((3.6, .0, 1.6), (3.5, -2.9, 1.3), 17, 0), 'long': ((8.6, 1.9, 1.75), (-4, -.4, 1.2), 16, 0)}
