"""Senior cabin: one big room with a bed shaped like a boat, a round doorway, a tree, a fish tank from floor to ceiling, a dinner table and a parrot.
Room space as in mess.py, x from -9.45 to 9.45. Settings: A the jigsaw, B the kittens, C pirates."""
import cabin, pods
from mess import *
from lounge import extrude, book, pillow, cloth, sofa, tub, lamp, throw, bowl
from gym import tube
from mach import label
from stores import lob, torus, duck, bear, hat, cup
from office import sheet, swivel, shellchair, phone, D2
from medbay import bottle
from pilot import sign, star
from officer import cap, obox as _obox, OAKS, shoe, goggles, umbrella
from ops import capsule
HX = 9.45; WINX = [1.6*(i-3.5) for i in range(9)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
def obox(s, o, *a, **k): _obox(s, V(o), *a, **k)
TERRA = (.66, .25, .125); COB = (.030, .085, .30); IVO = (.86, .81, .70); ASH = (.56, .39, .21); TOM = (.66, .07, .035); LEAF = (.12, .33, .09); BUTTER = (.88, .62, .20); BRASS = (.56, .37, .11); CHAR = (.05, .05, .056); STL = (.46, .47, .48); PAPER = (.86, .84, .76); SKYB = (.32, .56, .66); PINK_ = (.82, .36, .38); WAL = (.27, .125, .05); BARK = (.21, .12, .06); LEMON = (.90, .74, .06); NAVY = (.02, .04, .13); GOLD = (.80, .52, .08); CARDB = (.50, .33, .17)
COLOUR = {'w': [1, .85, .66], 'n': [1, .95, .88], 'a': [.50, .82, 1]}
PL = -4.84; ARC = (-.10, .98, 1.30); PR = 7.80; BD = (-1.30, -.42); BOAT = (-9.34, -6.80, .80); TREE = (1.55, 1.62); TANK = (3.62, .30, .56); DIN = (5.95, 1.22); PERCH = (3.30, -2.38); MOB = (-5.85, .60, 2.35); CLK = (-1.16, 2.42)

# ================================================================== ROOM
def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, TERRA, COB, (PAINT, ASH), SKIN); windows(s, col, HX, WINX, TERRA, COB, SKIN)
    ceiling(s, HX, 0, [-7.6, -1.2, 5.0], range(-2, 3), [-6.2, -3.2, 0, 5.9, 8.55], (IVO, IVO, COB), (PAINT, (.09, .14, .26)), ((-1.88, .06, BRASS), (1.86, .06, TOM), (1.72, .04, BRASS)), SKIN)
    boards(s); moongate(s, col); trim(s); boatbed(s, col); sleeping(s, col); media(s, col); lounge_(s, col); tree(s, col); tank(s, col); hall(s, col); dining(s, col); study(s, col); bath(s, col)
def boards(s):
    k = random.Random(4); n = 34; w = (Y1-WALL_Y)/n
    for i in range(n):
        x = -HX+.05-k.uniform(0, 1.2)
        while x < PR: L = k.uniform(1.5, 2.6); a, b = max(x, -HX+.05), min(x+L, PR); b > a+.02 and quad(s, a, WALL_Y+i*w, b-.004, WALL_Y+(i+1)*w-.004, .004, PAINT, shade(ASH, k.uniform(.82, 1.18))); x += L
    for i in range(6):
        for j in range(23):
            a, b = PR+.08+i*.2533, WALL_Y+j*.2529; quad(s, a, b, min(a+.2513, HX-.05), min(b+.2509, Y1), .004, PAINT, COB if (i+j) % 2 else IVO)
def moongate(s, col):
    """partition with a round opening; the circle is cut by the floor so nobody trips"""
    y, z0, r = ARC; t = .08; h = z0+r; wall(s, col, 'x', PL, t, WALL_Y, Y1, 0, 3.31, [(y-r, y+r, 0, h)], SKIN, TERRA); n = 40; a0 = -math.asin(z0/r); P = [(y+r*math.cos(a), z0+r*math.sin(a)) for a in [a0+(math.pi-2*a0)*i/n for i in range(n+1)]]
    def both(Q):
        for x, d in ((PL, -1), (PL+t, 1)):
            v = [V((x, *c)) for c in Q]; m = (v[1]-v[0]).cross(v[2]-v[0]); m.length > 1e-9 and s.face(v if m.x*d > 0 else v[::-1], PAINT, shade(TERRA, .97))
    for e in (-1, 1):                                             # fill between circle and square: a fan from each corner
        c = (y+e*r, h); E = sorted((p for p in P if (p[0]-y)*e > -1e-6), key=lambda p: p[1]); U = [p for p in E if p[1] >= z0-1e-6]; D = [p for p in E if p[1] <= z0+r*.08]; m = (y+e*r, z0)
        U = [m]+[p for p in U if p[1] > z0+1e-4]+[(y, h)]; [both((c, a, b)) for a, b in zip(U, U[1:])]; f0 = (y+e*r, 0); D = [p for p in E if p[1] < z0-1e-4]+[m]; [both((f0, a, b)) for a, b in zip(D, D[1:])]
    # ring of cobalt and brass
    for i, (p, q) in enumerate(zip(P, P[1:])):
        o = V((PL+t/2, (p[0]+q[0])/2, (p[1]+q[1])/2)); d = V((0, q[0]-p[0], q[1]-p[1])); L = d.length; d.normalize(); m = V((1, 0, 0)).cross(d); obox(s, o+m*.03, d, V((1, 0, 0)), d.cross(V((1, 0, 0))), L/2+.008, t/2+.035, .030, PAINT, COB, bottom=True)
        for e in (-1, 1): obox(s, o+m*(.045 if m.z*(o.z-z0)+m.y*(o.y-y) > 0 else -.045)+V((e*(t/2+.006), 0, 0)), d, V((e, 0, 0)).cross(d), V((e, 0, 0)), L/2+.006, .032, .010, PAINT, BRASS if i % 4 == 0 else IVO)
    label(s, (PL+t+.004, y, 2.56), NORTH, .62, 'SHHH', COB, IVO, .075)
def dado(s, P, f, L, c=COB):
    f = V(f); n = f.cross(UP); P = V(P); m = max(1, round(L/.60)); w = L/m; obox(s, P+UP*.44, f, UP, n, L/2, .44, .014, PAINT, c); obox(s, P+UP*.90, f, UP, n, L/2, .022, .034, PAINT, BRASS)
    for i in range(m): o = P+f*(-L/2+(i+.5)*w)+n*.014; obox(s, o+UP*.47, f, UP, n, w/2-.05, .33, .010, PAINT, shade(c, 1.7), .01)
def trim(s):
    for a, b in ((-HX+.05, PL), (PL+.08, -.72), (.72, PR)): dado(s, ((a+b)/2, WALL_Y, 0), F_N, b-a)
    for a, b in ((-HX+.05, PL), (PL+.08, PR)): dado(s, ((a+b)/2, Y1, 0), F_S, b-a)
    dado(s, (-HX+.05, 0, 0), F_E, 5.84); y, z0, r = ARC
    for a, b in ((WALL_Y, y-r-.09), (y+r+.09, Y1)): dado(s, (PL, (a+b)/2, 0), F_W, b-a); dado(s, (PL+.08, (a+b)/2, 0), F_E, b-a)
    for a, b in ((WALL_Y, BD[0]-.066), (BD[1]+.066, Y1)): dado(s, (PR, (a+b)/2, 0), F_W, b-a)

# ------------------------------------------------------------------ the boat
def half(t): return .98*(1-max(0, (t-.30)/.70)**2.4)**.8*(1-.16*max(0, 1-t/.30)**2) if t < .9999 else 0.
def sheer(t): return .66+.42*max(0, t-.25)**1.7+.14*max(0, .2-t)
def taper(q): return 1-.45*(1-max(0, min(1, q)))**2.6
def boatbed(s, col):
    x0, x1, y = BOAT; L = x1-x0; X = lambda t: x0+L*t; cbox(col, (x0, y-.92, 0), (x1-.55, y+.92, .66)); cbox(col, (x1-.55, y-.5, 0), (x1-.05, y+.5, .9)); C = (COB, IVO, TOM, IVO)
    for e in (-1, 1):
        for i in range(4):
            def f(u, v, i=i, e=e): t = u; q = (i+v)/4; b = half(t)*taper(q)+.012*(1-v)*(half(t) > .05); return V((X(t)+(.10*q*t**4), y+e*b, .10+(sheer(t)-.10)*q))
            surf(s, (lambda u, v, f=f: f(1-u, v)) if e > 0 else f, 26, 2, PAINT, C[i])
        g = lambda u, v, e=e: (lambda z: V((X(u)-.02, y+e*max(0, half(u)*taper((z-.10)/(sheer(u)-.10))-.030), z)))(.46+(sheer(u)-.46)*v); surf(s, g if e > 0 else (lambda u, v, g=g: g(1-u, v)), 26, 2, PAINT, shade(ASH, .8)); tube(s, [(X(i/26)+(.10*(i/26)**4), y+e*max(.0, half(i/26)-.012), sheer(i/26)) for i in range(27)], .030, ASH, 8)
    b = half(0); extrude(s, [(x0, y-b*taper(i/8), .10+(sheer(0)-.10)*i/8) for i in range(9)][::-1]+[(x0, y+b*taper(i/8), .10+(sheer(0)-.10)*i/8) for i in range(9)], (.03, 0, 0), PAINT, ASH); box(s, ((x0+x1)/2-.2, y, .05), (L-.7, .5, .10), PAINT, CHAR); lob(s, (x1+.12, y, sheer(1)+.06), (.09, .07, .09), PAINT, BRASS, 14, 8)
    # mattress, wavy blue quilt, pillows
    T = [i/16*.86 for i in range(17)]; O = [(X(t), y-(half(t)-.075), .44) for t in T]+[(X(t), y+(half(t)-.075), .44) for t in T[::-1]]; O = [(max(a, x0+.045), b_, c) for a, b_, c in O]; extrude(s, O, (0, 0, .12), CLOTH, IVO)
    f = lambda u, v: V((X(lerp(.27, .855, u)), y+(2*v-1)*(half(lerp(.27, .855, u))-.045), .600+.030*math.sin(26*u+3*math.sin(5*v)))); surf(s, f, 40, 20, CLOTH, SKYB)
    for i in range(3):                                            # white tops on the waves
        u0 = (.20, .45, .70)[i]; g = lambda u, v, u0=u0: f(u0+.045*u+.012*math.sin(12*v), .04+.92*v)+V((0, 0, .010)); surf(s, g, 3, 26, CLOTH, IVO)
    [blob(s, (x0+.32, y+e*.42, .63), (.21, .35, .11), CLOTH, IVO, .7, 18) for e in (-1, 1)]; pillow(s, x0+.55, y, .60, math.pi/2, TOM, .16, -.5)
    # mast with a striped sail pulled over the bed, flag, lantern, anchor, oars, name
    m = V((X(.90), y, 0)); cyl(s, m+UP*.40, m+UP*2.92, .035, .028, 12, PAINT, ASH); [cyl(s, m+UP*z, m+UP*(z+.04), .045, None, 12, PAINT, BRASS) for z in (.9, 2.36, 2.86)]
    for e in (-1, 1): cyl(s, (x0+.06, y+e*.86, .60), (x0+.06, y+e*.86, 2.42), .024, None, 10, PAINT, ASH); lob(s, (x0+.06, y+e*.86, 2.44), (.04,)*3, PAINT, BRASS, 10, 6)
    cyl(s, (x0+.06, y-.95, 2.38), (x0+.06, y+.95, 2.38), .018, None, 8, PAINT, ASH)
    for i in range(9): f2 = lambda u, v, i=i: (lambda w: V((lerp(x0+.06, m.x-.02, u), y+(2*w-1)*.90*(1-.93*u), lerp(2.40, 2.40, u)-.16*math.sin(math.pi*u)*(1-.5*abs(2*w-1))-.10*abs(2*w-1)**2*(1-u))))((i+v)/9); cloth(s, f2, 14, 2, IVO if i % 2 == 0 else TOM, .008)
    f3 = lambda u, v: m+UP*(2.84-.26*v-.02*math.sin(8*u))+V((-.42*u, .03*math.sin(7*u), 0)); cloth(s, f3, 12, 4, COB, .006); star(s, m+UP*2.70+V((-.21, -.030, 0)), EAST, .07, IVO)
    l = m+V((.10, 0, 1.95)); tube(s, [m+UP*2.12, l+UP*.17], .008, BRASS, 6); cyl(s, l+UP*-.10, l+UP*-.08, .06, None, 14, PAINT, BRASS); cyl(s, l+UP*-.08, l+UP*.08, .050, None, 14, GLASS, OFF, False); lob(s, l, (.030, .030, .045), BAY, OFF, 10, 6); cyl(s, l+UP*.08, l+UP*.14, .06, .02, 14, PAINT, BRASS)
    t = .50; p = V((X(t), y-half(t)*.995-.018, .56)); label(s, p+V((0, -.004, .0)), EAST, .96, 'GOOD SHIP NAP', BRASS, CHAR, .085); a = V((X(.18), y-half(.18)*.95-.035, .33)); torus(s, a+UP*.16, EAST, UP, .035, .010, CHAR, 14, 5); tube(s, [a+UP*.12, a-UP*.13], .013, CHAR, 7); tube(s, [a+V((-.10, 0, -.05)), a+V((-.06, 0, -.12)), a-UP*.14, a+V((.06, 0, -.12)), a+V((.10, 0, -.05))], .013, CHAR, 7); tube(s, [a+V((-.07, 0, .09)), a+V((.07, 0, .09))], .011, CHAR, 6)
    for i, (r_, c) in enumerate(((1., COB), (.955, IVO), (.93, SKYB))):          # sea-shaped rug
        w = lambda t, r_=r_: (max(x0+.0, -7.95+1.33*r_*(1+.035*math.sin(9*t))*math.cos(t)), y+1.42*r_*(1+.035*math.sin(9*t))*math.sin(t)); s.face([(*w(2*math.pi*q/72), .0052+.0014*i) for q in range(72)], CLOTH, c)
def sleeping(s, col):
    # stars painted over the bed, wardrobe with a sail door, drawers with a round mirror, seat under the window
    k = random.Random(6); X = -HX+.05; P = [(k.uniform(-2.7, 2.7), k.uniform(1.2, 2.85), k.choice((.03, .04, .06))) for _ in range(38)]; [star(s, (X+.004, a, b), NORTH, c, BUTTER) for a, b, c in P if math.hypot(a+1.55, b-2.25) > .40]; A = [(-1.55+.26*math.cos(t), 2.25+.26*math.sin(t)) for t in [.95+(2*math.pi-1.9)*i/24+.46 for i in range(25)]]; c0 = V((-1.55+.16*math.cos(.46), 2.25+.16*math.sin(.46))+(0,)); B = []
    for a, b in A: d = V((a, b, 0))-c0; R = (V(A[0]+(0,))-c0).length; q = c0+d.normalized()*min(R, d.length); B.append((q.x, q.y))
    [s.face([(X+.004, *p) for p in (A[i], A[i+1], B[i+1], B[i])], PAINT, BUTTER) for i in range(24)]
    Y = WALL_Y; a, b = -9.20, -7.45; solid(s, col, (a, Y, 0), (b, Y+.58, 2.20), PAINT, COB, .02); box(s, ((a+b)/2, Y+.29, 2.225), (b-a+.06, .64, .06), PAINT, ASH, .01)
    for i in range(3):
        x = a+(i+.5)*(b-a)/3; w = (b-a)/3-.04; box(s, (x, Y+.588, 1.12), (w, .02, 2.05), PAINT, ASH, .01); [box(s, (x, Y+.600, .34+.095*j), (w-.10, .014, .030), PAINT, shade(ASH, .72)) for j in range(18)]; cyl(s, (x+w*.38, Y+.60, 1.05), (x+w*.38, Y+.635, 1.05), .022, None, 12, PAINT, BRASS)
        label(s, (x, Y+.606, 2.075), F_N, .42, ('DAY COATS', 'NIGHT COATS', 'JUST CAPES')[i], IVO, CHAR, .036)
    hat(s, -8.75, Y+.30, 2.257, 0, NAVY); hat(s, -8.15, Y+.32, 2.257, .4, TOM, .16); box(s, (-7.70, Y+.30, 2.35), (.34, .30, .18), PAINT, CARDB, .01); label(s, (-7.70, Y+.452, 2.35), F_N, .26, 'SPARE HATS', IVO, CHAR, .030)
    a, b = -6.95, -5.35; solid(s, col, (a, Y, .10), (b, Y+.48, .84), PAINT, ASH, .02); box(s, ((a+b)/2, Y+.25, .055), (b-a-.1, .40, .11), PAINT, CHAR); box(s, ((a+b)/2, Y+.25, .86), (b-a+.05, .53, .04), PAINT, COB, .01); [(box(s, (a+(i+.5)*.8, Y+.487, .22+.235*j), (.74, .016, .205), PAINT, (TOM, IVO, SKYB)[(i+j) % 3], .008), cyl(s, (a+(i+.5)*.8, Y+.495, .22+.235*j), (a+(i+.5)*.8, Y+.525, .22+.235*j), .022, None, 12, PAINT, BRASS)) for i in range(2) for j in range(3)]
    x = (a+b)/2; cyl(s, (x, Y, 1.56), (x, Y+.03, 1.56), .47, None, 40, PAINT, BRASS); cyl(s, (x, Y+.03, 1.56), (x, Y+.034, 1.56), .40, None, 40, PAINT, (.50, .60, .64)); [cyl(s, (x+.435*math.cos(t), Y+.03, 1.56+.435*math.sin(t)), (x+.435*math.cos(t), Y+.042, 1.56+.435*math.sin(t)), .018, None, 8, PAINT, shade(BRASS, .7)) for t in [i*math.pi/4 for i in range(8)]]
    bottle(s, a+.20, Y+.20, .881, .19, .036, SKYB, BRASS); bottle(s, a+.33, Y+.26, .881, .13, .045, PINK_, BRASS); cap(s, b-.30, Y+.26, .881, .5, NAVY); lamp(s, a+.55, Y+.20, .881, .38, BUTTER, BRASS, .13)
    a, b = -6.45, -4.93; solid(s, col, (a, 2.34, 0), (b, Y1, .42), PAINT, ASH, .015); [box(s, (a+.253+.507*i, 2.62, .475), (.49, .54, .11), CLOTH, (COB, IVO, COB)[i], .04) for i in range(3)]; pillow(s, b-.24, 2.70, .53, -.2, TOM, .19); pillow(s, a+.22, 2.72, .53, .2, BUTTER, .18); [box(s, (a+.38+.76*i, 2.334, .21), (.70, .014, .32), PAINT, COB, .008) for i in range(2)]; label(s, ((a+b)/2, 2.324, .32), F_S, .70, 'SITTING AND STARING', BRASS, CHAR, .034)
    cyl(s, (-5.85, .55, .004), (-5.85, .55, .014), .74, None, 44, CLOTH, COB); cyl(s, (-5.85, .55, .014), (-5.85, .55, .0155), .62, None, 44, CLOTH, IVO); cyl(s, (-5.85, .55, .0155), (-5.85, .55, .017), .42, None, 44, CLOTH, TOM); display(s, 'sleep', (PL, -2.18, 1.62), F_W, UP, .40, .40, 5, .02); shoe(s, -6.55, -.62, .005, 1.9, CHAR)
    cyl(s, (MOB[0], MOB[1], 3.02), (MOB[0], MOB[1], 3.32), .008, None, 6, PAINT, BRASS); cyl(s, (MOB[0], MOB[1], 3.29), (MOB[0], MOB[1], 3.32), .06, None, 14, PAINT, BRASS)

# ------------------------------------------------------------------ sitting room
def media(s, col):
    Y = WALL_Y; a, b = -4.55, -1.50; solid(s, col, (a, Y, 0), (b, Y+.42, .54), PAINT, ASH, .015); box(s, ((a+b)/2, Y+.215, .56), (b-a+.04, .46, .04), PAINT, COB, .01); n = 5; w = (b-a)/n; [(box(s, (a+w*(i+.5), Y+.427, .28), (w-.04, .014, .44), PAINT, (IVO, TOM, IVO, SKYB, IVO)[i], .008), cyl(s, (a+w*(i+.5), Y+.43, .40), (a+w*(i+.5), Y+.458, .40), .018, None, 10, PAINT, BRASS)) for i in range(n)]
    display(s, 'caplog', (-3.05, Y, 1.58), F_N, UP, 2.10, 1.05, 14, .035); k = random.Random(3); cabin.plant(s, a+.24, Y+.21, .582, .34, k); globe_(s, b-.26, Y+.21, .582); x = a+.62
    for i in range(9): h = k.uniform(.18, .27); w = k.uniform(.03, .055); box(s, (x+w/2, Y+.20, .582+h/2), (w-.003, .18, h), PAINT, k.choice((TOM, COB, BUTTER, IVO, LEAF, SKYB)), .003) if h < .235 else box(s, (x+w/2, Y+.20, .582+.10), (w-.003, .18, .20), PAINT, k.choice((TOM, COB, BUTTER)), .003); x += w
def globe_(s, x, y, z): cyl(s, (x, y, z), (x, y, z+.03), .11, .09, 18, PAINT, BRASS); cyl(s, (x, y, z+.03), (x, y, z+.10), .012, None, 8, PAINT, BRASS); lob(s, (x, y, z+.26), (.15,)*3, PAINT, COB, 22, 12); [lob(s, (x+.075*math.cos(t), y+.075*math.sin(t), z+.26+h), (.085, .085, .07), PAINT, BUTTER, 10, 6) for t, h in ((.3, .05), (2.2, -.03), (4.0, .04))]; torus(s, (x, y, z+.26), EAST, V((0, .3, .95)).normalized(), .175, .008, BRASS, 28, 5)
def lounge_(s, col):
    x = -3.05; f = lambda i: [(x+(1.55-.09*i)*math.copysign(abs(math.cos(t))**.6, math.cos(t)), .62+(1.12-.09*i)*math.copysign(abs(math.sin(t))**.6, math.sin(t)), .0045+.0014*i) for t in [2*math.pi*q/64 for q in range(64)]]; [s.face(f(i), CLOTH, c) for i, c in enumerate((TOM, IVO, TOM, IVO, COB, COB, BUTTER, COB))]
    sofa(s, col, x, 2.32, math.pi, 4, COB, .74); [pillow(s, x+dx, 2.32, .43, math.pi+a, c, .19) for dx, a, c in ((-1.25, .2, TOM), (1.22, -.2, BUTTER), (-.86, -.1, IVO))]
    cbox(col, (x-.62, .32, 0), (x+.62, .92, .42)); box(s, (x, .62, .39), (1.36, .72, .05), PAINT, ASH, .02); [cyl(s, (x+e*.55, .62+g*.26, 0), (x+e*.55, .62+g*.26, .37), .022, .032, 10, PAINT, COB) for e in (-1, 1) for g in (-1, 1)]; box(s, (x, .62, .16), (1.12, .52, .025), PAINT, ASH); [book(s, x-.30+.02*i, .62, .174+.026*i, .2*i, c) for i, c in enumerate((TOM, BUTTER, COB))]
    tub(s, col, -1.02, .92, math.pi/2+.25, TOM); lamp(s, -.62, 2.46, 0, 1.55, BUTTER, BRASS, .21); cbox(col, (-.72, 2.36, 0), (-.52, 2.56, 1.5))
def tree(s, col):
    """a lemon tree with a bench round it"""
    x, y = TREE; k = random.Random(21); cbox(col, (x-.70, y-.70, 0), (x+.70, y+.70, .47)); cbox(col, (x-.10, y-.10, .4), (x+.10, y+.10, 2.2)); cyl(s, (x, y, 0), (x, y, .52), .46, .50, 32, PAINT, COB); torus(s, (x, y, .52), EAST, NORTH, .485, .025, BRASS, 32, 6); cyl(s, (x, y, .52), (x, y, .526), .455, None, 28, PAINT, (.11, .065, .035))
    n = 20
    for i in range(n):                                            # bench slats and legs
        t = 2*math.pi*(i+.5)/n; d = D2(t); obox(s, V((x, y, .43))+d*.70, d, D2(t+math.pi/2), UP, .175, .098, .018, PAINT, ASH, .004); i % 4 == 0 and cyl(s, V((x, y, 0))+d*.80, V((x, y, .41))+d*.80, .018, .022, 8, PAINT, BRASS)
    T = [V((x, y, .46)), V((x+.03, y-.02, .95)), V((x-.02, y-.04, 1.40)), V((x+.02, y-.05, 1.78))]; [cyl(s, a, b, r, q, 12, PAINT, BARK) for a, b, r, q in zip(T, T[1:], (.075, .062, .052), (.062, .052, .042))]; top = T[-1]; L = []
    for i in range(7):
        t = i*.9+.3; q = top+V((.52*math.cos(t), .42*math.sin(t), .30+.10*(i % 3))); m = top.lerp(q, .5)+V((0, 0, .08)); z = top-UP*.10*(i % 3); cyl(s, z, m, .028, .020, 7, PAINT, BARK); cyl(s, m, q, .020, .010, 7, PAINT, BARK); L += [(q, .30), (m+V((.05, .02, .16)), .26)]
    L += [(top+UP*.70, .34), (top+UP*.45, .34)]
    for o, r in L: lob(s, o, (r*k.uniform(.9, 1.1), r*k.uniform(.8, 1.0), r*k.uniform(.62, .8)), CLOTH, shade(LEAF, k.uniform(.55, .85)), 10, 6)
    for o, r in L:
        for _ in range(64):
            a, b = k.uniform(0, 2*math.pi), k.uniform(-.7, 1.4); d = V((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))); p = o+V((d.x*r, d.y*r*.9, d.z*r*.74)); u = (d.orthogonal().normalized()+d*.4).normalized(); w = u.cross(d).normalized(); g = .068*k.uniform(.8, 1.3); c = shade(LEAF, k.uniform(.8, 1.7)); v = [p, p+u*g*.6+w*g*.42, p+u*g*1.5, p+u*g*.6-w*g*.42]; s.face(v, CLOTH, c); s.face([q-d*.002 for q in v][::-1], CLOTH, shade(c, .7))
    for i in range(15): o, r = L[(i*5) % len(L)]; a = k.uniform(0, 6.28); p = o+V((math.cos(a)*r*.92, math.sin(a)*r*.85, -r*k.uniform(.35, .7))); lob(s, p, (.036, .036, .047), PAINT, LEMON, 10, 6)
    [lob(s, (x+a, y+b, .548), (.030, .036, .030), PAINT, LEMON, 9, 5) for a, b in ((.22, -.25), (-.30, -.12))]; label(s, (x, y-.900, .435), F_S, .46, 'THIS IS KEITH', IVO, CHAR, .038)
def tank(s, col):
    """round fish tank, floor to ceiling; the fish are moving parts"""
    x, y, r = TANK; cbox(col, (x-r, y-r, 0), (x+r, y+r, 3.0)); cyl(s, (x, y, 0), (x, y, .52), r+.07, r+.05, 44, PAINT, COB); [cyl(s, (x, y, z), (x, y, z+.035), r+.085, None, 44, PAINT, BRASS) for z in (0, .52)]; cyl(s, (x, y, 2.62), (x, y, 3.32), r+.05, None, 44, PAINT, COB); cyl(s, (x, y, 2.60), (x, y, 2.635), r+.075, None, 44, PAINT, BRASS); cyl(s, (x, y, .555), (x, y, 2.60), r, None, 44, GLASS, OFF, False); cyl(s, (x, y, 2.585), (x, y, 2.5995), r-.04, None, 40, PAINT, IVO); cyl(s, (x, y, 2.575), (x, y, 2.584), r-.16, None, 36, STRIP, OFF); cyl(s, (x, y, .555), (x, y, .62), r-.02, r-.03, 40, PAINT, (.80, .66, .44)); k = random.Random(13)
    [lob(s, (x+a, y+b, .62), (c, c*.8, h), PAINT, q, 9, 6) for a, b, c, h, q in ((.02, .04, .15, .24, TOM), (-.16, -.10, .11, .15, PINK_), (.15, -.12, .10, .17, BUTTER), (.05, .20, .09, .12, SKYB))]
    for i in range(16): a, q = k.uniform(0, 6.28), k.uniform(.06, .20); p = V((x+q*math.cos(a), y+q*math.sin(a), .60)); h = k.uniform(.35, 1.25); tube(s, [p+V((.045*math.sin(j*1.1+i), .045*math.cos(j*.9+i), h*j/7)) for j in range(8)], .012, shade(LEAF, k.uniform(.9, 1.9)), 5)
    # a very small castle, bubbles, name plate
    p = V((x-.30, y-.26, .60)); [(cyl(s, p+V((e*.055, 0, 0)), p+V((e*.055, 0, .16)), .032, None, 10, PAINT, IVO), cyl(s, p+V((e*.055, 0, .16)), p+V((e*.055, 0, .22)), .038, .002, 10, PAINT, TOM)) for e in (-1, 1)]; box(s, p+UP*.05, (.11, .03, .10), PAINT, IVO); [lob(s, (x+.22+.03*math.sin(i*2), y+.10+.03*math.cos(i*2.4), .75+.115*i), (.012+.004*(i % 3),)*3, STRIP, OFF, 7, 4) for i in range(16)]
    for a, t in ((-math.pi/2, 'DO NOT FEED DAVE'), (math.pi, 'FISH')): d = D2(a); w = UP.cross(d); label(s, V((x, y, .30))+d*(r+.072), w, .74 if len(t) > 5 else .30, t, BRASS, CHAR, .055)
def hall(s, col):
    clock(s, CLK[0], CLK[1], 'TEA', 4, 0)
    # hat shelf, bench with boots, portraits, perch
    Y = WALL_Y; a, b = .98, 2.62; box(s, ((a+b)/2, Y+.15, 1.72), (b-a, .30, .04), PAINT, ASH, .008); cbox(col, (a, Y, 1.6), (b, Y+.30, 2.0)); [box(s, (x, Y+.10, 1.64), (.03, .20, .12), PAINT, BRASS) for x in (a+.15, b-.15)]; [cap(s, a+.24+.38*i, Y+.16, 1.741, .3*i-.4, (NAVY, IVO, NAVY, TOM)[i]) for i in range(4)]; label(s, ((a+b)/2, Y+.302, 1.72), F_N, 1.05, 'HATS FOR BEING IMPORTANT IN', BRASS, CHAR, .034)
    box(s, ((a+b)/2, Y+.20, .46), (b-a, .40, .06), PAINT, ASH, .01); cbox(col, (a, Y, 0), (b, Y+.40, .50)); [box(s, (x, Y+.20, .22), (.05, .36, .43), PAINT, COB) for x in (a+.03, (a+b)/2, b-.03)]; [shoe(s, x, Y+.22, .005, math.pi+q, c) for x, q, c in ((1.25, .1, CHAR), (1.58, -.1, TOM), (2.10, 0, WAL), (2.40, .2, BUTTER))]; pillow(s, 2.35, Y+.16, .49, .2, SKYB, .17)
    [(cyl(s, (x, Y, 1.46), (x, Y+.07, 1.47), .012, None, 8, PAINT, BRASS), lob(s, (x, Y+.075, 1.472), (.018,)*3, PAINT, BRASS, 8, 5)) for x in (1.25, 1.65, 2.05, 2.45)]; scarf = lambda u, v: V((2.05+.05*math.sin(6*v)+.13*(u-.5)*(1+.4*v), Y+.075+.015*math.sin(9*u), 1.46-.78*v)); cloth(s, scarf, 8, 14, BUTTER, .01)
    x, y = PERCH; cbox(col, (x-.24, y-.24, 0), (x+.24, y+.24, 1.6)); cyl(s, (x, y, 0), (x, y, .04), .24, .22, 24, PAINT, BRASS); cyl(s, (x, y, .04), (x, y, 1.98), .016, None, 9, PAINT, BRASS); cyl(s, (x, y, 1.02), (x, y, 1.05), .22, .24, 24, PAINT, COB); tube(s, [(x, y, 1.98), (x+.16, y, 2.14), (x+.30, y, 2.02), (x+.30, y, 1.86)], .012, BRASS, 7); [lob(s, (x+.09*math.cos(t), y+.09*math.sin(t), 1.055), (.011, .011, .014), PAINT, CARDB, 6, 4) for t in (0, 1, 2.2, 3.5, 5)]; sign(s, (4.16, Y+.006, 1.86), F_N, .62, .42, [('PARROT', .070, .11, TOM), ('knows 40 words', .046, .00, CHAR), ('38 are "Dave"', .046, -.10, CHAR)], IVO)
def dining(s, col):
    x, y = DIN; cyl(s, (x, y, .004), (x, y, .012), 1.52, None, 56, CLOTH, BUTTER); cyl(s, (x, y, .012), (x, y, .0135), 1.42, None, 56, CLOTH, IVO); cyl(s, (x, y, .0135), (x, y, .015), 1.34, None, 56, CLOTH, COB); cbox(col, (x-.62, y-.62, 0), (x+.62, y+.62, .76)); cyl(s, (x, y, .015), (x, y, .05), .42, .38, 30, PAINT, BRASS); cyl(s, (x, y, .05), (x, y, .70), .16, .11, 22, PAINT, COB); cyl(s, (x, y, .70), (x, y, .75), .84, None, 48, PAINT, ASH); torus(s, (x, y, .725), EAST, NORTH, .84, .020, BRASS, 48, 6)
    for i in range(5): t = i*2*math.pi/5+.31; d = D2(t); shellchair(s, col, x+1.14*d.x, y+1.14*d.y, t+math.pi/2, (TOM, IVO, SKYB, BUTTER, TOM)[i])
    # lamp made of oars
    cyl(s, (x, y, 2.30), (x, y, 3.32), .010, None, 7, PAINT, BRASS); [(cyl(s, V((x, y, 2.30))-D2(a)*.55, V((x, y, 2.30))+D2(a)*.55, .014, None, 8, PAINT, ASH), [obox(s, V((x, y, 2.30))+D2(a)*e*.58, D2(a), D2(a+math.pi/2), UP, .13, .050, .008, PAINT, TOM, bottom=True) for e in (-1, 1)], [(cyl(s, V((x, y, 2.29))+D2(a)*e*.36, V((x, y, 2.20))+D2(a)*e*.36, .004, None, 5, PAINT, BRASS), lob(s, V((x, y, 2.15))+D2(a)*e*.36, (.05, .05, .06), BAY, OFF, 12, 7)) for e in (-1, 1)]) for a in (.4, 1.97)]
def study(s, col):
    Y = WALL_Y; a, b = 4.72, 7.45; box(s, ((a+b)/2, Y+.38, .75), (b-a, .76, .05), PAINT, ASH, .012); cbox(col, (a, Y, 0), (a+.62, Y+.72, .76)); cbox(col, (b-.62, Y, 0), (b, Y+.72, .76)); cbox(col, (a, Y, .68), (b, Y+.76, .78))
    for x in (a+.31, b-.31): box(s, (x, Y+.36, .36), (.58, .68, .72), PAINT, COB, .01); [(box(s, (x, Y+.708, .15+.21*j), (.52, .016, .19), PAINT, ASH, .006), box(s, (x, Y+.722, .17+.21*j), (.14, .016, .02), PAINT, BRASS)) for j in range(3)]
    display(s, 'allship', (5.72, Y, 1.62), F_N, UP, 1.70, .85, 10, .03); display(s, 'todo', (7.02, Y, 1.62), F_N, UP, .72, .72, 7, .03); display(s, 'fishes', (PR, -2.18, 1.62), F_W, UP, .72, .72, 7, .03); keys(s, (5.95, Y+.52, .777), WEST, SOUTH, .56, .18, 14, 4, .3, True, (IVO, IVO, TOM)); phone(s, 6.95, Y+.46, .776, math.pi, TOM); lamp(s, a+.24, Y+.22, .776, .44, TOM, BRASS, .14); swivel(s, col, 5.95, Y+1.20, math.pi+.25, COB, True)
    box(s, (5.05, Y+.50, .80), (.30, .22, .05), PAINT, ASH, .008); label(s, (5.05, Y+.612, .80), F_N, .22, 'IN', IVO, CHAR, .03); box(s, (6.45, Y+.30, .785), (.34, .26, .022), PAINT, WAL, .006); bell(s, (6.45, Y+.30, .86), (6.45, Y+.30, .797), .015, .06, 18, PAINT, BRASS); lob(s, (6.45, Y+.30, .872), (.012,)*3, PAINT, BRASS, 8, 5)

# ------------------------------------------------------------------ bathroom
def bath(s, col):
    t = .08; wall(s, col, 'x', PR, t, WALL_Y, Y1, 0, 3.31, [(*BD, 0, 2.15)], SKIN, TERRA); [box(s, (PR+t/2, e+q*.030, 1.075), (t+.06, .07, 2.15), PAINT, COB) for e, q in ((BD[0], -1), (BD[1], 1))]; box(s, (PR+t/2, sum(BD)/2, 2.195), (t+.064, BD[1]-BD[0]+.134, .10), PAINT, COB); label(s, (PR-.036, sum(BD)/2, 2.20), F_W, .50, 'SPLASHING', BRASS, CHAR, .05)
    X0, X = PR+t, HX-.05
    def tiles(P, f, L, z1=1.44):
        f = V(f); n = f.cross(UP); P = V(P); m = max(1, round(L/.18)); w = L/m; q = round(z1/.18); obox(s, P+UP*z1/2, f, UP, n, L/2, z1/2, .006, PAINT, IVO); [obox(s, P+f*(-L/2+(i+.5)*w)+UP*(.09+.18*j)+n*.006, f, UP, n, w/2-.004, .086, .004, PAINT, COB if (i+j) % 2 == 0 and j in (0, q-1) else SKYB if j == q-2 else shade(IVO, 1.05)) for i in range(m) for j in range(q)]; obox(s, P+UP*(z1+.012), f, UP, n, L/2, .012, .02, PAINT, BRASS)
    tiles((X, 0, 0), F_W, 5.84); tiles(((X0+X)/2, WALL_Y, 0), F_N, X-X0); tiles(((X0+X)/2, Y1, 0), F_S, X-X0, 2.34)
    for a, b in ((WALL_Y, BD[0]-.07), (BD[1]+.07, Y1)): tiles((X0, (a+b)/2, 0), F_E, b-a)
    # shower with a fish curtain
    y0 = 1.86; box(s, ((X0+X)/2, (y0+Y1)/2, .05), (X-X0-.03, Y1-y0-.02, .10), PAINT, IVO, .02); cbox(col, (X0, y0, 0), (X, Y1, .10)); cyl(s, ((X0+X)/2, 2.36, .10), ((X0+X)/2, 2.36, .104), .05, None, 16, PAINT, BRASS); tube(s, [(8.64, Y1-.02, 1.05), (8.64, Y1-.05, 1.05), (8.64, Y1-.05, 2.20), (8.64, Y1-.34, 2.28)], .013, BRASS, 8); bell(s, (8.64, Y1-.34, 2.29), (8.64, Y1-.34, 2.20), .02, .13, 24, PAINT, BRASS); [cyl(s, (8.64+e*.10, Y1-.02, 1.05), (8.64+e*.10, Y1-.07, 1.05), .032, None, 12, PAINT, c) for e, c in ((-1, TOM), (1, COB))]
    cyl(s, (X0, y0, 2.10), (X, y0, 2.10), .012, None, 8, PAINT, BRASS); f = lambda u, v: V((X0+.03+.62*u, y0+.035*math.sin(u*40)*(.6+.4*v), 2.08-1.90*v)); cloth(s, f, 44, 6, IVO, .01); k = random.Random(5)
    for i in range(9): x, z = X0+.12+.16*(i % 4)+.05*(i//4 % 2), .55+.52*(i//4)+.05*(i % 2); c = (TOM, COB, BUTTER)[i % 3]; o = V((x, y0-.055, z)); disc(s, o, EAST, V((0, 0, .6)), .050, PAINT, c, 14); s.face([o+V((-.04, 0, 0)), o+V((-.085, 0, .032)), o+V((-.085, 0, -.032))][::-1], PAINT, c)
    # toilet, basin with a porthole mirror, towels, ducks
    x, y = 9.02, .92; cbox(col, (x-.38, y-.24, 0), (X, y+.24, .80)); box(s, (X-.10, y, .60), (.20, .44, .40), PAINT, IVO, .03); cyl(s, (x-.10, y, 0), (x-.10, y, .36), .13, .20, 24, PAINT, IVO); lob(s, (x-.10, y, .36), (.27, .20, .05), PAINT, IVO, 24, 6); lob(s, (x-.10, y, .405), (.26, .195, .022), PAINT, ASH, 24, 5); cyl(s, (X-.10, y, .80), (X-.10, y, .815), .03, None, 12, PAINT, BRASS)
    y = -.86; solid(s, col, (X-.46, y-.50, .10), (X, y+.50, .78), PAINT, COB, .015); box(s, (X-.24, y, .80), (.50, 1.06, .04), PAINT, IVO, .01); bell(s, (X-.26, y, .822), (X-.26, y, .93), .11, .20, 28, PAINT, IVO, SKYB); tube(s, [(X-.05, y, .82), (X-.05, y, 1.06), (X-.18, y, 1.08), (X-.20, y, 1.02)], .013, BRASS, 8); [box(s, (X-.467, y+e*.245, .44), (.014, .46, .60), PAINT, ASH, .008) for e in (-1, 1)]
    cyl(s, (X, y, 1.72), (X-.05, y, 1.72), .36, None, 36, PAINT, BRASS); cyl(s, (X-.05, y, 1.72), (X-.054, y, 1.72), .30, None, 36, PAINT, (.50, .60, .64)); [lob(s, (X-.055, y+.33*math.cos(t), 1.72+.33*math.sin(t)), (.012, .018, .018), PAINT, shade(BRASS, .7), 8, 5) for t in [i*math.pi/3 for i in range(6)]]; [cup_(s, X-.14, y+.38, .82, c) for c in (TOM,)]; duck(s, X-.34, y-.40, .82, -1.2, .9)
    solid(s, col, (X0+.06, WALL_Y+.012, 0), (X-.10, WALL_Y+.42, .50), PAINT, ASH, .015); [box(s, (8.28+.34*i, WALL_Y+.22, .53+.055*j), (.30, .30, .050), CLOTH, (TOM, IVO, COB, BUTTER)[(i+j) % 4], .02) for i in range(4) for j in range(4-i % 2)]; box(s, ((X0+X)/2, WALL_Y+.11, 1.62), (X-X0-.2, .20, .03), PAINT, ASH, .006); [duck(s, X0+.24+.21*i, WALL_Y+.13, 1.636, math.pi+.2*(i-2), (.7, .9, 1.2, .9, .7, .5)[i]) for i in range(6)]; label(s, ((X0+X)/2, WALL_Y+.212, 1.62), F_N, .54, 'SENIOR DUCKS', BRASS, CHAR, .034)
def cup_(s, x, y, z, c): cyl(s, (x, y, z), (x, y, z+.10), .032, .038, 14, PAINT, c); [cyl(s, (x, y, z+.08), (x+.03*math.cos(t), y+.03*math.sin(t), z+.19), .005, None, 5, PAINT, q) for t, q in ((1, SKYB), (3.4, BUTTER))]

# ================================================================== PARTS THAT MOVE
def fishes(n, R, dz, sz, cs, seed):
    """a ring of fish swimming round the tank the same way as the part turns"""
    def f(s):
        k = random.Random(seed)
        for i in range(n):
            t = 2*math.pi*i/n+k.uniform(-.25, .25); r = R+k.uniform(-.03, .03); z = k.uniform(-dz, dz); c = cs[i % len(cs)]; q = sz*k.uniform(.85, 1.15); s.mat(M.Translation((r*math.cos(t), r*math.sin(t), z)) @ M.Rotation(t+math.pi/2, 4, 'Z') @ M.Scale(q, 4))
            lob(s, (0, 0, 0), (1.0, .34, .56), PAINT, c, 12, 7); [extrude(s, [(-.80, e*.0, .06), (-1.55, 0, .52), (-1.40, 0, 0), (-1.55, 0, -.52), (-.80, 0, -.06)], (0, .05, 0), PAINT, shade(c, .75)) for e in (1,)]; extrude(s, [(.25, -.02, .48), (-.10, -.02, .92), (-.48, -.02, .42)], (0, .05, 0), PAINT, shade(c, .75)); [(lob(s, (.62, e*.24, .14), (.13, .07, .13), PAINT, IVO, 7, 5), lob(s, (.66, e*.29, .14), (.065, .04, .065), PAINT, CHAR, 6, 4)) for e in (-1, 1)]
        s.mat(M())
    return f
def mobile(s):
    cyl(s, (0, 0, .0), (0, 0, .68), .005, None, 6, PAINT, BRASS); lob(s, (0, 0, 0), (.13, .13, .13), PAINT, BUTTER, 18, 10)
    for i, (t, r, z, q, c) in enumerate(((0, .34, .10, .050, SKYB), (1.4, .50, .02, .075, TOM), (2.9, .42, -.06, .060, COB), (4.4, .56, .08, .070, IVO), (5.4, .30, -.10, .040, LEAF))): d = D2(t); tube(s, [(0, 0, .30), (d.x*r, d.y*r, .30), (d.x*r, d.y*r, z)], .004, BRASS, 5); lob(s, (d.x*r, d.y*r, z), (q,)*3, PAINT, c, 12, 7); i == 3 and torus(s, (d.x*r, d.y*r, z), EAST, V((0, .95, .3)).normalized(), .115, .010, GOLD, 20, 4)
def parrot(s):
    """on a swing; origin where the swing hangs"""
    for e in (-1, 1): cyl(s, (e*.13, 0, 0), (e*.13, 0, -.50), .004, None, 5, PAINT, BRASS)
    cyl(s, (-.13, 0, 0), (.13, 0, 0), .007, None, 6, PAINT, BRASS); cyl(s, (-.17, 0, -.50), (.17, 0, -.50), .013, None, 8, PAINT, ASH); o = V((0, 0, -.33)); q = lambda p, r, c, n=12, m=8: lob(s, o+V(p), r, PAINT, c, n, m)
    q((0, 0, 0), (.062, .068, .115), TOM); q((0, .012, .135), (.052, .058, .055), TOM); q((0, .040, .130), (.036, .032, .036), IVO); q((0, .076, .128), (.016, .030, .020), CHAR); q((0, .090, .112), (.010, .012, .020), CHAR); [q((e*.036, .050, .148), (.010, .010, .010), CHAR, 7, 5) for e in (-1, 1)]; [q((e*.058, -.018, -.02), (.020, .055, .105), COB) for e in (-1, 1)]; [q((e*.066, -.022, .02), (.016, .045, .045), BUTTER) for e in (-1, 1)]; [obox(s, o+V((e*.014, -.055, -.21)), V((1, 0, 0)), V((0, .22, .97)).normalized(), V((1, 0, 0)).cross(V((0, .22, .97)).normalized()), .013, .13, .004, PAINT, c, bottom=True) for e, c in ((-1, COB), (1, TOM))]; [q((e*.022, .010, -.155), (.012, .022, .014), CHAR, 7, 5) for e in (-1, 1)]; [q((.0, -.012-.012*i, .188+.012*i), (.006, .018, .022), BUTTER, 6, 4) for i in range(2)]
SPIN = [('Spin_Y_5_FishLow', fishes(5, .40, .10, .055, (BUTTER, TOM), 1), (TANK[0], TANK[1], 1.22)), ('Spin_Y_3_FishMiddle', fishes(3, .37, .07, .085, (SKYB, PINK_, IVO), 2), (TANK[0], TANK[1], 1.66)), ('Spin_Y_8_FishHigh', fishes(9, .42, .12, .036, (TOM, IVO, BUTTER), 3), (TANK[0], TANK[1], 2.16)), ('Spin_Y_3_PlanetMobile', mobile, MOB), ('Swing_X_24_20_ParrotOnASwing', parrot, (PERCH[0]+.30, PERCH[1], 1.86)), ('Spin_Z_1_SecondHand', pods.hand, (CLK[0], WALL_Y+.056, CLK[1]))]

# ================================================================== SETTINGS
def kitten(s, x, y, z, a, c, pose='sit', r=1.):
    """facing -y before turning"""
    old = s.M; s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(r, 4)); q = lambda p, e, k=c, n=10, m=7: lob(s, p, e, CLOTH, k, n, m); d = shade(c, .65); w = IVO
    if pose == 'sit': q((0, .02, .065), (.052, .058, .068)); q((0, -.025, .075), (.032, .028, .050), w); h = V((0, -.022, .165)); [q((e*.026, -.050, .018), (.016, .028, .018), w, 7, 5) for e in (-1, 1)]; tube(s, [(0, .07, .02), (.06, .085, .016), (.095, .03, .016), (.085, -.02, .020)], .012, d, 6, CLOTH)
    elif pose == 'walk': q((0, .02, .095), (.043, .090, .044)); h = V((0, -.095, .135)); [q((e*.026, f, .035), (.013, .015, .042), w if f < 0 else c, 7, 5) for e in (-1, 1) for f in (-.045, .080)]; tube(s, [(0, .10, .11), (0, .135, .17), (.01, .125, .235)], .010, d, 6, CLOTH)
    else: q((0, .02, .040), (.052, .095, .040)); h = V((.0, -.080, .050)); tube(s, [(.02, .10, .02), (.08, .10, .016), (.10, .03, .016)], .012, d, 6, CLOTH); [q((e*.030, -.115, .012), (.013, .030, .012), w, 7, 5) for e in (-1, 1)]
    q(h, (.044, .040, .038), c, 12, 8); q(h+V((0, -.032, -.010)), (.020, .014, .014), w, 8, 5); lob(s, h+V((0, -.046, -.003)), (.006, .004, .004), PAINT, PINK_, 6, 4)
    for e in (-1, 1): p = h+V((e*.027, .0, .026)); extrude(s, [p+V((-.017, 0, 0)), p+V((.017, 0, 0)), p+V((e*.006, 0, .036))], (0, .012, 0), CLOTH, d); lob(s, h+V((e*.018, -.034, .008)), (.007, .005, .009 if pose != 'lie' else .002), PAINT, CHAR, 7, 5)
    s.mat(M())
def wool(s, x, y, z, c, r=.06): lob(s, (x, y, z+r), (r, r, r), CLOTH, c, 14, 9); [torus(s, (x, y, z+r), V((math.cos(t), math.sin(t), .3)).normalized(), V((-.3*math.cos(t), -.3*math.sin(t), 1)).normalized(), r*1.0, r*.07, shade(c, 1.25), 18, 4) for t in (0, .8, 1.6, 2.4)]
def phat(s, x, y, z, a, r=1.):
    """pirate hat, front towards -y"""
    old = s.M; s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(r, 4)); lob(s, (0, 0, .02), (.125, .062, .105), CLOTH, CHAR, 16, 8); P = [(-.19, .035), (-.13, .02), (0, .0), (.13, .02), (.19, .035), (.12, .125), (0, .165), (-.12, .125)]; [extrude(s, [(p, y_, q) for p, q in P], (0, .010, 0), CLOTH, CHAR, GOLD) for y_ in (-.055, .045)]; lob(s, (0, -.060, .082), (.024, .008, .022), PAINT, IVO, 10, 6); box(s, (0, -.062, .058), (.026, .008, .014), PAINT, IVO); [lob(s, (e*.009, -.0685, .084), (.006, .003, .007), PAINT, CHAR, 6, 4) for e in (-1, 1)]; s.mat(M())
def setting(s, kind):
    k = random.Random('senior'+kind); x = -3.05; tx, ty = DIN; Y = WALL_Y
    if kind == 'A':
        # nine hundred and ninety-nine pieces of black
        S_ = .052; nx, ny = 18, 13; o = V((tx-S_*nx/2, ty-S_*ny/2, .753)); hole = {(11, 5)}; miss = {(i, j) for i in range(nx) for j in range(ny) if (i > 12 and j > 7 and k.random() < .8) or (i+j > 25) or k.random() < .02}
        for i in range(nx):
            for j in range(ny):
                p = o+V(((i+.5)*S_, (j+.5)*S_, 0))
                if (i, j) in hole or (i, j) in miss or math.hypot(p.x-tx, p.y-ty) > .80: continue
                c = shade((.03, .035, .06), k.uniform(.7, 1.6)); c = TOM if math.hypot(i-4.5, j-8.5) < 2.2 else BUTTER if abs((j-8.5)-.35*(i-4.5)) < .55 and math.hypot(i-4.5, j-8.5) < 3.8 else c; box(s, p+UP*.003, (S_-.003, S_-.003, .006), PAINT, c); c[2] < .13 and k.random() < .35 and disc(s, p+V((k.uniform(-.015, .015), k.uniform(-.015, .015), .0065)), EAST, NORTH, .0035, PAINT, IVO, 5)
        for _ in range(36):
            t, r = k.uniform(0, 6.28), k.uniform(.66, .79); p = V((tx+r*math.cos(t), ty+r*math.sin(t), .757+.003*k.random())); a = k.uniform(0, 3); (abs(p.x-tx) > S_*nx/2+.03 or abs(p.y-ty) > S_*ny/2+.03) and obox(s, p, D2(a), D2(a+math.pi/2), UP, .024, .024, .003, PAINT, shade((.04, .045, .07), k.uniform(.8, 1.5)))
        a, b = 4.95, -.05; turned(s, a, b, .3, .005); box(s, (0, 0, .04), (.44, .32, .08), PAINT, COB, .004); text(s, '1000 PIECES', .050, (0, .07, .0805), EAST, NORTH, PAINT, IVO, 1); text(s, 'SPACE, AT NIGHT', .036, (0, .0, .0805), EAST, NORTH, PAINT, BUTTER, 1); text(s, '(one is missing)', .028, (0, -.07, .0805), EAST, NORTH, PAINT, PINK_, 1); s.mat(M()); cabin.mug(s, tx+.44, ty-.58, .751, TOM)
        cat(s, x+.40, 2.22, .425); box(s, (x+.62, 2.05, .432), (.048, .048, .006), PAINT, (.03, .035, .06)); label(s, (x+.0, .255, .405), F_S, .50, 'LOST: ONE PIECE', IVO, TOM, .036); [cyl(s, (x+.30, .60, .416), (x+.30, .60, .43), .085, None, 20, PAINT, IVO), [lob(s, (x+.30+.03*math.cos(t), .60+.03*math.sin(t), .442), (.030, .030, .012), PAINT, (.55, .32, .12), 10, 5) for t in (0, 2.1, 4.2)]]; cabin.mug(s, x+.50, .74, .416, BUTTER); throw(s, -4.05, 2.24, .43, 0, .5, BUTTER); book(s, -5.70, 2.60, .532, .4, TOM); [sheet(s, 5.75+.24*i, Y+.28, .777, .3*i, PAPER, .07, .09, 4) for i in range(2)]; bear(s, BOAT[0]+.55, BOAT[2]+.42, .64, math.pi/2, (.46, .25, .10), 1.3)
    elif kind == 'B':
        # the ship's cat was not getting fat
        G, W_, B_, T_, C_ = (.55, .24, .06), (.80, .74, .64), (.06, .055, .06), (.34, .30, .27), (.72, .46, .22); X0, X1, by = BOAT; sh = lambda i: x+(-1.11+.74*i)
        s.mat(M()); a, b = x+.0, .62; box(s, (a-.28, b, .425), (.50, .40, .02), PAINT, CARDB); [box(s, (a-.28+e*.25, b, .49), (.012, .40, .15), PAINT, CARDB) for e in (-1, 1)]; [box(s, (a-.28, b+e*.20, .49), (.50, .012, .15), PAINT, CARDB) for e in (-1, 1)]; f = lambda u, v: V((a-.28+.47*(u-.5), b+.37*(v-.5), .452+.012*math.sin(9*u+4*v))); surf(s, f, 10, 8, CLOTH, SKYB); cat(s, a-.30, b+.02, .455); kitten(s, a-.12, b-.10, .465, -.4, C_, 'lie', .75); text(s, 'NOT FAT AFTER ALL', .040, (a-.28, b-.2068, .49), F_S, UP, PAINT, TOM, 1)
        for p in (((sh(0), 2.20, .425, .3), G, 'sit'), ((sh(3)+.1, 2.22, .425, -.4), W_, 'lie'), ((-1.02, .92, .46, 1.7), T_, 'sit'), ((TREE[0]-.62, TREE[1]-.32, .448, -.5), B_, 'walk'), ((TREE[0]+.20, TREE[1]-.68, .448, .2), C_, 'sit'), ((-8.0, by-.2, .635, 1.2), W_, 'walk'), ((-7.7, by+.35, .635, 2.3), G, 'lie'), ((-6.0, 2.55, .53, .4), B_, 'sit'), ((.35, -.55, .005, .6), G, 'walk'), ((TANK[0]-.85, TANK[1]-.15, .005, 1.6), T_, 'sit'), ((TANK[0]-.72, TANK[1]-.62, .005, 2.2), W_, 'sit'), ((tx+.35, ty-.20, .752, .5), C_, 'walk'), ((tx-.30, ty+.10, .752, -.8), B_, 'lie'), ((6.35, Y+.52, .80, 2.9), W_, 'lie'), ((1.80, Y+.20, .492, math.pi), T_, 'sit')): (q, r_, z_, a_), c, pose = p; kitten(s, q, r_, z_, a_, c, pose, 1.32)
        for q, r_, z_, c, L in ((-1.7, .10, .005, TOM, 14), (.75, -.95, .005, COB, 18), (4.7, -.55, .005, BUTTER, 12), (-6.2, .95, .018, PINK_, 9)): wool(s, q, r_, z_, c); R = [(q+.10*i*.9, r_-.02+.11*math.sin(i*.9)*(.4+.05*i), z_+.008) for i in range(1, L)]; R = [V(R[j]).lerp(V(R[j+1]), h/3) for j in range(len(R)-1) for h in range(3)]; tube(s, R, .006, c, 5, CLOTH)
        for i in range(6): q = -2.2+.27*i; cyl(s, (q, -1.95, .005), (q, -1.95, .045), .075, .085, 18, PAINT, (TOM, COB, BUTTER, SKYB, IVO, PINK_)[i]); cyl(s, (q, -1.95, .0452), (q, -1.95, .0462), .070, None, 16, PAINT, IVO); label(s, (q, -1.862, .020), F_N, .11, ('ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'DAVE')[i], IVO, CHAR, .018)
        sign(s, (-.94, Y+.0135, 1.72), F_N, .36, .52, [('KITTENS', .058, .19, TOM), ('MON  4', .042, .09, CHAR), ('TUE  9', .042, .02, CHAR), ('WED 15', .042, -.05, CHAR), ('stop', .042, -.13, CHAR), ('counting', .042, -.19, CHAR)], IVO); [sheet(s, 5.4+k.uniform(-.5, 1.6), k.uniform(-1.4, -.6), .006, k.uniform(0, 6), PAPER, .08, .10, 4) for _ in range(8)]; bowl(s, tx, ty-.45, .751, TOM, k)
    else:
        # pirates have taken the cabin. They would like some juice
        X0, X1, by = BOAT; m = V((lerp(X0, X1, .90), by, 0))
        f = lambda u, v: V((m.x+.06+.02*math.sin(8*u), by-.45+.90*u, 1.72-.60*v)); cloth(s, f, 14, 8, CHAR, .008); cyl(s, (m.x+.06, by-.50, 1.73), (m.x+.06, by+.50, 1.73), .014, None, 8, PAINT, ASH); o = V((m.x+.095, by, 1.47)); lob(s, o, (.012, .12, .11), CLOTH, IVO, 18, 9); box(s, o+V((0, 0, -.11)), (.018, .13, .07), CLOTH, IVO, .006); [lob(s, o+V((.011, e*.045, .005)), (.008, .030, .032), CLOTH, CHAR, 10, 6) for e in (-1, 1)]; [obox(s, o+V((-.012, 0, -.13)), V((0, math.cos(q), math.sin(q))), V((0, -math.sin(q), math.cos(q))), V((1, 0, 0)), .22, .022, .006, CLOTH, IVO) for q in (.45, -.45)]
        C = ((.46, .25, .10), (.70, .55, .38), (.20, .13, .09), (.55, .20, .18), (.80, .74, .66))
        for i, (a, b, z, r, q) in enumerate(((-8.55, by-.35, .62, math.pi/2, 1.5), (-8.50, by+.38, .62, math.pi/2, 1.3), (-7.85, by, .62, math.pi/2+.2, 1.7), (-5.70, 2.56, .53, .3, 1.3), (-5.75, -.55, .005, -1.2, 1.5))): bear(s, a, b, z, r, C[i], q); phat(s, a, b, z+.325*q, r, .62*q)
        # cardboard cannon, treasure map the size of a rug, chest full of biscuits, cross on the floor
        a, b, z = -6.05, -1.45, .30; cyl(s, (a-.30, b, z), (a+.42, b, z+.10), .12, .095, 20, PAINT, CHAR); cyl(s, (a+.40, b, z+.098), (a+.46, b, z+.106), .115, None, 20, PAINT, CHAR); disc(s, (a+.4612, b, z+.106), NORTH, V((-.13, 0, .99)).normalized(), .075, PAINT, (.01, .01, .012), 18); lob(s, (a-.32, b, z-.003), (.05,)*3, PAINT, CHAR, 10, 6); box(s, (a-.02, b, .16), (.52, .20, .12), PAINT, CARDB, .008); [(cyl(s, (a+dx, b+e*.11, .11), (a+dx, b+e*.15, .11), .105, None, 20, PAINT, TOM), cyl(s, (a+dx, b+e*.15, .11), (a+dx, b+e*.156, .11), .03, None, 10, PAINT, BUTTER)) for dx in (-.18, .16) for e in (-1, 1)]; text(s, 'BANG', .075, (a-.02, b+.1005, .16), F_N, UP, PAINT, TOM, 1); [lob(s, (a-.35+.13*i, b-.42+.05*(i % 2), .055), (.05,)*3, PAINT, LEMON, 10, 7) for i in range(4)]
        a, b = 1.0, -.95; Q = [(a-.95, b-.55), (a-.2, b-.60), (a+.9, b-.52), (a+.98, b+.1), (a+.88, b+.56), (a+.1, b+.52), (a-.9, b+.58), (a-.86, b+.05)]; s.face([(p, q, .0075) for p, q in Q], PAINT, (.72, .56, .32)); L_ = [(a-.68, b-.32), (a-.45, b-.05), (a-.12, b+.10), (a+.15, b-.12), (a+.42, b-.02), (a+.60, b+.25)]
        s.face([(a+.30+.42*(1+.2*math.sin(3*t))*math.cos(t), b+.08+.30*(1+.15*math.cos(4*t))*math.sin(t), .0088) for t in [2*math.pi*i/28 for i in range(28)]], PAINT, (.45, .52, .22)); [obox(s, V((lerp(p[0], q[0], (h+.3)/3), lerp(p[1], q[1], (h+.3)/3), .0100)), (V((q[0]-p[0], q[1]-p[1], 0))).normalized(), V((p[1]-q[1], q[0]-p[0], 0)).normalized(), UP, .035, .010, .001, PAINT, TOM) for p, q in zip(L_, L_[1:]) for h in range(3)]; [obox(s, V((a+.66, b+.30, .0104)), D2(t), D2(t+math.pi/2), UP, .10, .022, .0012, PAINT, TOM) for t in (.785, -.785)]; text(s, 'BISCUITS HERE', .080, (a+.36, b+.43, .0098), EAST, NORTH, PAINT, CHAR, 1); text(s, 'BATH: AVOID', .070, (a-.50, b+.36, .0098), EAST, NORTH, PAINT, CHAR, 1); text(s, 'YOU', .070, (a-.72, b-.42, .0098), EAST, NORTH, PAINT, CHAR, 1)
        a, b = 2.62, -.35; turned(s, a, b-.35, -.5, .005); box(s, (0, 0, .15), (.56, .36, .30), PAINT, WAL, .012); [box(s, (e*.20, 0, .15), (.05, .375, .312), PAINT, BRASS, .004) for e in (-1, 1)]; box(s, (0, -.187, .25), (.09, .02, .10), PAINT, BRASS, .004); old = s.M; s.mat(old @ M.Translation((0, .18, .30)) @ M.Rotation(-1.15, 4, 'X')); box(s, (0, -.18, .05), (.56, .36, .10), PAINT, WAL, .012); [box(s, (e*.20, -.18, .05), (.05, .375, .112), PAINT, BRASS, .004) for e in (-1, 1)]; s.mat(old)
        for i in range(26): p, q = k.uniform(-.21, .21), k.uniform(-.11, .11); cyl(s, (p, q, .296+.014*(i % 3)), (p, q, .310+.014*(i % 3)), .045, None, 14, PAINT, (GOLD, (.58, .36, .14), (.30, .16, .07))[i % 3])
        s.mat(M()); [cyl(s, (p, q, .005), (p, q, .017), .042, None, 14, PAINT, GOLD) for p, q in ((2.25, -.95), (2.12, -.62), (2.95, -1.10))]
        # captain's table: juice, hats, a wooden sword; pirate cat on the sofa
        for i in range(5): t = i*2*math.pi/5+.31; d = D2(t)*.56; cyl(s, (tx+d.x, ty+d.y, .751), (tx+d.x, ty+d.y, .765), .12, None, 24, PAINT, IVO); lob(s, (tx+d.x, ty+d.y, .775), (.05, .05, .018), PAINT, (.58, .36, .14), 12, 6); e = D2(t+.42)*.60; cyl(s, (tx+e.x, ty+e.y, .751), (tx+e.x, ty+e.y, .86), .032, .038, 14, GLASS, OFF, False); cyl(s, (tx+e.x, ty+e.y, .752), (tx+e.x, ty+e.y, .83), .030, .035, 14, PAINT, (.88, .40, .03)); phat(s, tx+1.14*math.cos(t), ty+1.14*math.sin(t), .475, t-math.pi/2, .9) if i % 2 == 0 else None
        cabin.plant(s, tx, ty, .751, .22, k); cat(s, x-.30, 2.22, .425); phat(s, x+.15, 2.18, .428, .3, .7); turned(s, x, .62, .5, .418); box(s, (.10, 0, .010), (.58, .055, .016), PAINT, ASH, .004); box(s, (-.20, 0, .014), (.03, .20, .024), PAINT, TOM, .004); cyl(s, (-.36, 0, .014), (-.21, 0, .014), .016, None, 8, PAINT, WAL); s.mat(M())
        L_ = [V((-4.55, -1.62, 2.86)), V((-3.05, -.4, 2.80)), V((-1.5, .7, 2.84)), V((.6, .15, 2.86)), V((3.0, -.55, 2.88))]; n = 0
        for p, q in zip(L_, L_[1:]):
            R = [p.lerp(q, i/12)-UP*.16*math.sin(math.pi*i/12) for i in range(13)]; tube(s, R, .004, CHAR, 5); d = (q-p).normalized(); w = V((-d.y, d.x, 0)).normalized()
            for i in range(1, 12, 2): o = R[i]; c = (CHAR, TOM, IVO)[n % 3]; n += 1; extrude(s, [o-d*.09-w*.003, o+d*.09-w*.003, o-UP*.19-w*.003], w*.006, CLOTH, c)
LAMPS = [((-7.9, .3, 2.0), .40, 4.5, 'w'), ((-6.0, -.6, 2.75), .80, 6, 'w'), ((-3.0, .3, 2.80), .95, 7, 'w'), ((.2, -.6, 2.80), .95, 7, 'w'), ((3.62, -.55, 1.7), .42, 4, 'a'), ((3.0, 1.35, 1.6), .28, 3, 'a'), ((5.95, 1.2, 1.95), .80, 6, 'w'), ((5.9, -1.4, 2.75), .55, 5, 'n'), ((8.65, .3, 2.75), .85, 5.5, 'n')]
VIEWS = {'door': ((-.2, -2.3, 1.7), (3.0, 1.2, 1.35), 11, 0), 'west': ((.3, -1.7, 1.7), (-5.0, .6, 1.2), 12, 0), 'boat': ((-5.15, -1.35, 1.7), (-8.3, .7, 1.05), 11, 0), 'boat2': ((-5.2, 1.9, 1.7), (-8.2, -.6, 1.2), 11, 0), 'tree': ((.0, -.7, 1.7), (1.9, 1.8, 1.35), 11, 0), 'tank': ((2.35, -1.25, 1.7), (3.75, .4, 1.5), 12, 0), 'east': ((4.2, -1.55, 1.7), (6.5, .9, 1.0), 11, 0), 'desk': ((5.2, -.35, 1.7), (6.0, -3, 1.3), 11, 0), 'hall': ((1.9, -.5, 1.7), (2.6, -3, 1.4), 11, 0), 'bath': ((8.1, -1.9, 1.7), (8.8, 1.8, 1.0), 11, 0), 'bath2': ((8.5, 1.5, 1.7), (8.75, -2, 1.1), 11, 0),
         'jig': ((5.1, .25, 1.7), (6.05, 1.35, .75), 14, 0), 'kit': ((-2.0, -.9, 1.5), (-3.1, 1.3, .5), 13, 1), 'kit2': ((1.6, -1.4, 1.5), (2.6, .8, .5), 13, 1), 'pir': ((-5.1, -.2, 1.6), (-8.0, .6, .9), 12, 2), 'bang': ((-5.1, -.3, 1.5), (-6.4, -1.6, .3), 14, 2), 'cap': ((4.5, -.1, 1.6), (6.1, 1.4, .8), 13, 2), 'kit3': ((-2.2, -.2, 1.35), (-3.2, 1.9, .5), 20, 1), 'pir2': ((-.2, -2.2, 1.7), (2.2, .1, .4), 12, 2)}
