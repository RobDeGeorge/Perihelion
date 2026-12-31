"""Storm shelter: where everyone goes when the sun misbehaves. Lead-quilted walls, benches with straps, bunks, a water ring main, tins, a storm clock and a games table.
Room space as in coreroom.py, 14.1 x 12 m. Settings: A ready, B storm night with bedding everywhere, C it is Maya's birthday and the storm can wait."""
from coreroom import *
HX, HY = 7.05, 6.; WALL_Y = -HY+.06; Y1 = HY-.08
MUSTARD = (.80, .52, .10); QUILT = (.60, .56, .46); NAVYS = (.06, .10, .20); TANG_ = (.84, .32, .06); TEALS = (.06, .32, .34); ROSEY = (.68, .24, .24); CREAMY = (.82, .77, .64); ASH_ = (.24, .26, .29)
COLOUR = {'w': [1, .84, .60], 'c': [.86, .93, 1], 'r': [1, .30, .16]}
DESK = CLOCK = M(); BACKREST = None; WEST_IN = 0.                                  # moved by configure() in the rooms beside stairs T
CX, CY = 0., 1.0                                                                 # middle ring of seats round the water column
def places(i):
    """where the storm desk and the clock of this shelter hang"""
    import notch; x0, x1, y1 = notch.NOTCH[i]
    if i == '09TC02': return DESK, CLOCK
    if i == '06TC02': return T(.18, y1-WALL_Y), CLOCK
    t = T(x0+WALL_Y, (-HY+y1)/2-3.86, math.pi/2); return t, t
def configure(i):
    """rooms beside stairs T (notch.py): the storm desk moves to the walls of the shaft"""
    global DESK, CLOCK, BACKREST, WEST_IN, SPIN
    if i == '09TC02': WEST_IN = .31; return
    DESK, CLOCK = places(i)
    BACKREST = i; SPIN = [(n, f, CLOCK @ m) for n, f, m in SPIN]
def room(s, col):
    s.fine = (.9, 1.4); shell(s, col, HX, HY, CREAMY, NAVYS, TANG_, (FLOOR, (.58, .56, .52)), SKIN, ((.50, .46, .37), NAVYS, ASH_), ((-5.1, .09, TANG_), (5.0, .09, TEALS)), 2.7, .46)
    quilt(s); benches(s, col); bunks_(s, col); ring_(s, col); stores_(s, col); put(storm, s, col, DESK); put(clock_, s, None, CLOCK); signs(s); games(s, col); floor_(s)
def quilt(s):
    """buttoned padding over the walls between the benches and the lockers"""
    def pad_(m, L, z0, z1, nx, nz, c):
        s.mat(m)
        for i in range(nx):
            for j in range(nz): x, z = (i+.5-nx/2)*L/nx, z0+(j+.5)*(z1-z0)/nz; w, h = L/nx/2, (z1-z0)/nz/2; g = lambda u, v, x=x, z=z: V((x+w*(2*u-1), -.012-.10*(math.sin(math.pi*u)*math.sin(math.pi*v))**.45, z+h*(2*v-1))); surf(s, g, 5, 4, CLOTH, shade(c, (1, .93)[(i+j) % 2]))
        s.mat(M())
    pad_(T(WEST_IN, 0) @ side('W', -.2, HX, HY), 11.0, 1.02, 2.62, 13, 2, QUILT); pad_(side('E', *((2.85, HX, HY) if BACKREST == '08TC02' else (1.9, HX, HY))), 5.6 if BACKREST == '08TC02' else 7.6, 1.02, 2.62, 7 if BACKREST == '08TC02' else 9, 2, QUILT)
def floor_(s):
    for r0, r1, c in ((1.95, 2.10, TANG_), (2.25, 2.32, MUSTARD)): [s.face([(CX+r*math.cos(a), CY+r*math.sin(a), .006) for a, r in ((t, r0), (t, r1), (u, r1), (u, r0))], PAINT, c) for t, u in [(2*math.pi*i/56, 2*math.pi*(i+1)/56) for i in range(56)]]
    quad(s, -.55, -5.2, -.47, -1.35, .006, PAINT, TANG_); quad(s, .47, -5.2, .55, -1.35, .006, PAINT, TANG_)
def seat(s, x, y, a, c, strap=True):
    s.mat(T(x, y, a)); box(s, (0, .27, .43), (.62, .50, .12), CLOTH, c, .03); box(s, (0, .05, .76), (.60, .10, .52), CLOTH, shade(c, 1.1), .03); box(s, (0, .055, 1.13), (.36, .11, .18), CLOTH, shade(c, 1.1), .04)
    if strap: [box(s, (e*.15, .108, .76), (.045, .012, .50), PAINT, BLK) for e in (-1, 1)]; box(s, (0, .112, .62), (.09, .02, .07), PAINT, STEEL, .006)
    s.mat(M())
def benches(s, col):
    """fold-out jump seats down both side walls: twenty-two places"""
    for q, (m, n, c) in enumerate(((T(WEST_IN, 0) @ side('W', -.35, HX, HY), 14, TEALS), (side('E', *((3.0, HX, HY) if BACKREST == '08TC02' else (2.6, HX, HY))), 7 if BACKREST == '08TC02' else 8, TEALS))):
        L = n*.72; cbox(col, (-L/2, -.62, 0), (L/2, 0, .50), m); s.mat(m); box(s, (0, -.30, .20), (L, .52, .34), PAINT, NAVYS, .01); [box(s, ((i+.5-n/2)*.72, -.562, .20), (.64, .012, .26), PAINT, shade(NAVYS, 1.7), .003) for i in range(n)]; box(s, (0, -.08, 2.72), (L, .14, .07), PAINT, TANG_); s.mat(M())
        for i in range(n): w = m @ T((i+.5-n/2)*.72, -.0, math.pi); A = At(s, w); seat(A, 0, 0, 0, (TANG_, TEALS, MUSTARD)[(i*2+q) % 3]); s.mat(m); text(s, str(i+1+14*q), .10, ((i+.5-n/2)*.72, -.0725, 2.715), EAST, UP, PAINT, WHT, 1) if False else None; s.mat(M())
def bunks_(s, col):
    """port side of the back wall: two stacks of three, with curtains"""
    for i, x in enumerate((-4.6, -2.4)):
        cbox(col, (x-1.05, Y1-.92, 0), (x+1.05, Y1, 2.5)); [box(s, (x+e*1.04, Y1-.45, 1.28), (.05, .92, 2.56), PAINT, NAVYS) for e in (-1, 1)]; box(s, (x, Y1-.45, 2.56), (2.13, .94, .06), PAINT, TANG_)
        for j, z in enumerate((.30, 1.05, 1.80)): box(s, (x, Y1-.45, z), (2.04, .88, .06), PAINT, ASH_); box(s, (x, Y1-.45, z+.09), (1.96, .82, .12), CLOTH, CREAMY, .03); blob(s, (x-.74, Y1-.45, z+.20), (.20, .30, .07), CLOTH, WHT, .6, 14); box(s, (x, Y1-.89, z+.06), (2.04, .03, .14), PAINT, TANG_); box(s, (x-.80, Y1-.035, z+.44), (.22, .03, .06), BAY); j and [cyl(s, (x+.5+e*.2, Y1-.93, z-.72), (x+.5+e*.2, Y1-.93, z+.05), .014, None, 6, PAINT, STEEL, False) for e in (-1, 1)]; j and [cyl(s, (x+.3, Y1-.93, z-.6+q*.24), (x+.7, Y1-.93, z-.6+q*.24), .012, None, 6, PAINT, STEEL, False) for q in range(3)]
        k = i; cloth(s, lambda u, v: V((x+.62+.34*u, Y1-.93-.03*math.sin(18*u), 2.48-.62*v)), 14, 3, (ROSEY, TEALS)[i])
def ring_(s, col):
    """water column in the middle with a round bench; two tonnes of water make good shielding"""
    x, y = CX, CY; cbox(col, (x-.75, y-1.2, 0), (x+.75, y+1.2, .5)); cbox(col, (x-1.2, y-.75, 0), (x+1.2, y+.75, .5)); cbox(col, (x-.5, y-.5, .5), (x+.5, y+.5, 3.2)); cyl(s, (x, y, 0), (x, y, .62), .62, None, 36, PAINT, NAVYS); cyl(s, (x, y, .62), (x, y, .70), .68, None, 36, PAINT, TANG_); cyl(s, (x, y, .70), (x, y, 2.30), .50, None, 36, PAINT, (.10, .40, .48)); cyl(s, (x, y, .70), (x, y, 2.40), .56, None, 36, GLASS, OFF, False); cyl(s, (x, y, 2.38), (x, y, 2.50), .68, None, 36, PAINT, TANG_); cyl(s, (x, y, 2.50), (x, y, 3.30), .52, None, 32, PAINT, NAVYS); cyl(s, (x, y, 2.368), (x, y, 2.379), .55, None, 36, BAY, OFF)
    k = random.Random(2); [lob(s, (x+.515*math.cos(t), y+.515*math.sin(t), z), (r, r, r), PAINT, (.50, .74, .78), 6, 4) for t, z, r in [(k.uniform(0, 6.28), k.uniform(.8, 2.25), k.uniform(.007, .018)) for _ in range(46)]]
    n = 14; [box(s, V((x, y, .22))+D2(2*math.pi*i/n)*.98, (.05, .05, .44), PAINT, STEEL) for i in range(n)]
    for i in range(n):
        a, b = 2*math.pi*(i+.03)/n, 2*math.pi*(i+.97)/n; arc(s, x, y, pad(.74, 1.24, .42, .54, .03), a, b, 3, CLOTH, (TANG_, MUSTARD, TEALS, ROSEY)[i % 4])
    for i in range(4): t = math.pi/2*i+.4; p = V((x, y, 1.0))+D2(t)*.56; cyl(s, p, p+D2(t)*.10, .02, None, 8, PAINT, BRASS); cyl(s, p+D2(t)*.10, p+D2(t)*.10-UP*.08, .018, .014, 8, PAINT, BRASS); box(s, p+D2(t)*.05+UP*.04, (.05, .05, .03), PAINT, TANG_, .005)
    for i in range(4): t = math.pi/2*i-math.pi/2; text(s, 'DRINK SOME', .10, V((x, y, 2.86))+D2(t)*.528, UP.cross(D2(t)), UP, PAINT, WHT, 1)
def stores_(s, col):
    """starboard side of the back wall: food for three weeks"""
    k = random.Random(5); shelf(s, col, T(3.6, Y1-.01), 5, (.10, .58, 1.06, 1.54), .46, NAVYS, PLY, ((on(stores.cans, (TANG_, TEALS)),)*3+(on(stores.drums, (TEALS, MUSTARD)),)*2, (on(stores.tins, (ROSEY, MUSTARD, TEALS)), on(stores.cartons, ('BEANS', 'SOUP', 'TEA')), on(stores.tins, (TANG_, NAVYS, CREAMY)), stores.pillows, stores.pillows), (on(stores.packets, (MUSTARD, ROSEY, TEALS), ('RICE', 'OATS')), on(stores.tins, (MUSTARD, TEALS)), on(stores.jars, (ROSEY, MUSTARD)), on(stores.rolls, (ROSEY, TEALS, NAVYS)), on(stores.rolls, (TANG_, TEALS))), (on(stores.folded, (CREAMY, ROSEY)), on(stores.folded, (TEALS, CREAMY)), stores.loo_rolls, on(stores.helmets, (TANG_, MUSTARD)), on(stores.cartons, ('MASKS', 'FIRST AID')))), k, 1.12, 2.14); label(s, (3.6, Y1-.52, 2.24), F_S, 3.6, 'THREE WEEKS FOR THIRTY.  COUNT BEFORE YOU EAT.', MUSTARD, BLK, .095)
def storm(s, col):
    """starboard of the door: storm desk, with a big round clock whose hand is a moving part"""
    y = WALL_Y; a, b = 1.45, 4.55; solid(s, col, (a, y, 0), (b, y+.62, .80), PAINT, NAVYS, .012); box(s, ((a+b)/2, y+.33, .82), (b-a+.06, .70, .04), PAINT, CREAMY, .01); display(s, 'weather', (2.10, y, 1.70), F_N, UP, 1.10, .86, 9); display(s, 'muster', (3.18, y, 1.70), F_N, UP, .82, .86, 7); display(s, 'life', (4.08, y, 1.70), F_N, UP, .72, .72, 6); [keys(s, (a+.6+i*.95, y+.33, .842), WEST, NORTH, .52, .20, 9, 4, .4) for i in range(3)]; [box(s, (a+.52+i*1.03, y+.624, .42), (.96, .012, .66), PAINT, shade(NAVYS, 1.7), .004) for i in range(3)]; swivel(s, col, 2.6, y+1.05, math.pi-.2, TANG_, True); s.mat(M())
def clock_(s):
    y = WALL_Y; x, z = 5.75, 1.75; cyl(s, (x, y, z), (x, y+.06, z), .52, None, 44, PAINT, TANG_); cyl(s, (x, y+.06, z), (x, y+.064, z), .47, None, 44, PAINT, WHT); seg = ((0, .62, GREEN_S), (.62, .84, MUSTARD), (.84, 1., (.72, .08, .05)))
    for a0, a1, c in seg: n = 14; A = [math.pi*1.25-(math.pi*1.5)*(a0+(a1-a0)*i/n) for i in range(n+1)]; [s.face([(x-r*math.cos(t), y+.0665, z+r*math.sin(t)) for t, r in ((p, .30), (p, .44), (q, .44), (q, .30))][::-1], PAINT, c) for p, q in zip(A, A[1:])]
    text(s, 'STORM', .10, (x, y+.0665, z-.22), F_N, UP, PAINT, BLK, 1); text(s, 'CALM', .05, (x+.30, y+.0665, z-.36), F_N, UP, PAINT, BLK, 1); text(s, 'HIDE', .05, (x-.30, y+.0665, z-.36), F_N, UP, PAINT, BLK, 1)
def signs(s):
    wall_clock(s, 1.10, HY, 2.42, 'STORM TIME', 2, 15)
    s.mat(side('S', -3.9, HX, HY)); box(s, (0, -.012, 1.80), (3.0, .022, 1.0), PAINT, NAVYS); [text(s, t, q, (0, -.0245, z), EAST, UP, PAINT, c, 1) for t, q, z, c in (('WHEN THE BELL GOES', .15, 2.12, WHT), ('1 WALK   2 SIT   3 STRAP IN', .125, 1.86, MUSTARD), ('4 DO NOT TELL GHOST STORIES', .10, 1.64, WHT), ('(this means you, Okafor)', .075, 1.46, ROSEY))]; s.mat(M())
GREEN_S = (.16, .46, .22)
GX, GY = -2.9, -2.6
def games(s, col):
    x, y = GX, GY; cbox(col, (x-.95, y-.5, 0), (x+.95, y+.5, .75)); box(s, (x, y, .73), (1.9, 1.0, .05), PAINT, PLY, .015); [box(s, (x+e*.8, y, .36), (.08, .80, .70), PAINT, NAVYS, .01) for e in (-1, 1)]; [solid(s, col, (x-.85, y+e*.86-.16, .40), (x+.85, y+e*.86+.16, .46), PAINT, TANG_, .01) for e in (-1, 1)]; [box(s, (x+q*.65, y+e*.86, .20), (.06, .26, .40), PAINT, NAVYS) for e in (-1, 1) for q in (-1, 1)]
    box(s, (x-.40, y, .768), (.46, .46, .025), PAINT, WALNUT); [box(s, (x-.40+(i-3.5)*.052, y+(j-3.5)*.052, .782), (.052, .052, .004), PAINT, (CREAMY, (.20, .10, .06))[(i+j) % 2]) for i in range(8) for j in range(8)]; k = random.Random(3)
    for i, j, c in [(k.randrange(8), k.randrange(8), k.choice((WHT, BLK))) for _ in range(17)]: p = (x-.40+(i-3.5)*.052, y+(j-3.5)*.052, .784); cyl(s, p, (p[0], p[1], p[2]+.05), .017, .007, 8, PAINT, c); blob(s, (p[0], p[1], p[2]+.055), (.011,)*3, PAINT, c, 1, 6)
    [book(s, x+.62, y+.22, .757+.024*i, .1*i, c) for i, c in enumerate((TEALS, ROSEY, MUSTARD))]; [box(s, (x+.45, y-.22, .78+i*.05), (.36, .26, .048), PAINT, c, .004) for i, c in enumerate((ROSEY, TEALS, TANG_))]; text(s, 'SHIPS & LADDERS', .032, (x+.45, y-.352, .88), F_S, UP, PAINT, WHT, 1)
def bed(s, x, y, a, c, k, who=True):
    s.mat(T(x, y, a)); box(s, (0, 0, .04), (.72, 1.90, .08), CLOTH, ASH_, .03); f = lambda u, v: V(((u-.5)*.80, -.95+1.35*v, .10+(.15 if who else .05)*math.sin(math.pi*u)**.7*(1-.25*v)+.015*math.sin(9*v+a)*math.sin(math.pi*u))); surf(s, f, 12, 12, CLOTH, c); blob(s, (0, .68, .14), (.27, .19, .075), CLOTH, CREAMY, .6, 14); s.mat(M())
def balloon(s, x, y, z, c, tie): lob(s, (x, y, z), (.135, .135, .17), PAINT, c, 14, 9); cyl(s, (x, y, z-.19), (x, y, z-.165), .02, .006, 8, PAINT, c); tube(s, [(x, y, z-.18), ((x+tie[0])/2+.05, (y+tie[1])/2, (z+tie[2])/2), tie], .003, WHT, 4)
def setting(s, kind):
    k = random.Random(ord(kind)); C = (TANG_, TEALS, MUSTARD, ROSEY)
    if kind == 'A':
        def spare(q): [box(q, (5.9, -2.6, .22+i*.44), (.70, .50, .42), PAINT, (TANG_, TEALS, MUSTARD)[i], .03) for i in range(3)]; [label(q, (5.545, -2.6, .24+i*.44), F_W, .40, ('MASKS', 'LIGHTS', 'RADIO')[i], WHT, BLK, .065) for i in range(3)]
        mugs(s, [tuple(DESK @ V((4.1, WALL_Y+.45, .842))), (GX+.12, GY+.30, .757)], (TANG_, TEALS)); put(spare, s, None, T(.55, 1.2) if BACKREST else M()); cone(s, 6.5, -5.4)
    elif kind == 'B':
        [bed(s, x, y, a, C[i % 4], k, i % 3 != 2) for i, (x, y, a) in enumerate(((2.9, 1.6, .15), (3.85, 1.4, -.05), (4.85, 1.6, .10), *(((5.45, -2.3, 0.), (6.4, -2.4, .08)) if BACKREST == '06TC02' else ((3.1, -1.3, 1.5), (3.2, -2.35, 1.62))), (-3.2, 1.3, -.1), (-4.2, 1.2, .08)))]; [pillow(s, x, y, .01, a, C[i % 4], .20, .8) for i, (x, y, a) in enumerate(((1.5, -.6, .4), (-1.5, -.4, 2.), (-1.8, 2.6, 1.)))]
        for x, y in ((2.3, .5), (-2.5, 2.4), (GX+.1, GY+.3)): z = .757 if y < -1 else .0; cyl(s, (x, y, z), (x, y, z+.04), .08, None, 16, PAINT, NAVYS); cyl(s, (x, y, z+.04), (x, y, z+.20), .055, None, 16, BAY, OFF); cyl(s, (x, y, z+.20), (x, y, z+.24), .08, .04, 16, PAINT, NAVYS)
        stores.bear(s, 3.05, 2.35, .20, .2); s.mat(M()); cabin.cat(s, 4.75, 1.0, .235); mugs(s, [(2.05, .9, .0), (-2.2, .9, 0), tuple(DESK @ V((3.4, WALL_Y+.45, .842)))], C); cabin.guitar(s, -5.75, 5.0-.0, .5) if False else None; [book(s, x, y, .002, a, c) for x, y, a, c in ((2.3, 2.2, .5, ROSEY), (-2.4, .5, 1.2, TEALS))]; s.mat(M()); note(s, side('S', 6.6, HX, HY) @ M.Translation((0, 0, 1.70)) if False else T(3.0, -HY+.06, math.pi, 2.42), ('HOUR 31',), MUSTARD, .50, .16, BLK, .09)
    else:
        x, y = GX, GY; cyl(s, (x+.05, y-.05, .757), (x+.05, y-.05, .77), .20, None, 26, PAINT, WHT); [cyl(s, (x+.05, y-.05, a), (x+.05, y-.05, b), r, None, 26, PAINT, c) for a, b, r, c in ((.77, .87, .165, (.36, .17, .08)), (.87, .895, .170, (.90, .60, .66)), (.895, .97, .11, (.36, .17, .08)), (.97, .99, .115, (.90, .60, .66)))]
        for i in range(8): t = 2*math.pi*i/8; q = (x+.05+.075*math.cos(t), y-.05+.075*math.sin(t)); cyl(s, (*q, .99), (*q, 1.05), .006, None, 6, PAINT, C[i % 4]); lob(s, (*q, 1.066), (.007, .007, .014), BAY, OFF, 6, 4)
        for (p, q, n) in (((-6.6, -5.0, 2.95), (0, -2.0, 2.85), 14), ((0, -2.0, 2.85), (4.1 if BACKREST == '08TC02' else 6.6, -4.6, 2.95), 14), ((-6.6, 2.8, 2.95), (-.5, 1.0, 2.75), 12), ((.5, 1.0, 2.75), (6.6, 3.0, 2.95), 12)):
            a, b = V(p), V(q); g = lambda u: a.lerp(b, u)-UP*.35*math.sin(math.pi*u); d = (b-a).normalized()
            for i in range(n): u = (i+.5)/n; o = g(u); tri = [o-d*.12, o+d*.12, o-UP*.26]; s.face(tri, CLOTH, C[i % 4]); s.face(tri[::-1], CLOTH, C[i % 4]); cyl(s, g(i/n), g((i+1)/n), .004, None, 4, PAINT, WHT, False)
        [balloon(s, *p, C[i % 4], t) for i, (p, t) in enumerate((((-3.9, -2.4, 2.1), (x-.9, y+.3, .76)), ((-3.65, -2.9, 2.35), (x-.9, y+.3, .76)), ((-4.1, -2.75, 1.9), (x-.9, y+.3, .76)), ((-1.8, -2.2, 2.2), (x+.9, y+.3, .76)), ((-1.65, -2.6, 1.95), (x+.9, y+.3, .76)), ((1.0, .4, 2.3), (.9, .5, .54)), ((1.25, .7, 2.05), (.9, .5, .54))))]
        s.mat(side('S', -3.9, HX, HY)); extrude(s, [(-1.75, -.06, 2.72), (1.75, -.06, 2.72), (1.75, -.06, 2.36), (-1.75, -.06, 2.36)], (0, -.004, 0), CLOTH, WHT); text(s, 'HAPPY BIRTHDAY MAYA', .20, (0, -.0665, 2.54), EAST, UP, PAINT, ROSEY, 1); s.mat(M())
        for i, (X, Y, c, r) in enumerate(((x+1.35, y+.35, TEALS, TANG_), (x+1.55, y-.15, MUSTARD, ROSEY), (x+1.3, y-.45, ROSEY, WHT))): h = (.30, .22, .16)[i]; s.mat(T(X, Y, i*.5)); box(s, (0, 0, h/2), (.32, .28, h), PAINT, c, .006); box(s, (0, 0, h/2), (.05, .286, h+.006), PAINT, r); box(s, (0, 0, h/2), (.326, .05, h+.006), PAINT, r); [torus(s, (e*.05, 0, h+.035), EAST, UP, .04, .010, r, 12, 5) for e in (-1, 1)]; s.mat(M())
        [cyl(s, (a, b, .757), (a, b, .764), .10, None, 20, PAINT, WHT) for a, b in ((x-.7, y+.34), (x+.02, y+.36), (x-.7, y-.36))]; [cyl(s, (a, b, h), (a, b, h+.17), .07, .004, 14, PAINT, c) for a, b, h, c in ((x+.80, y-.02, .757, TANG_), (*(DESK @ V((2.6, WALL_Y+.4, .842))), ROSEY))]; mugs(s, [(x-.25, y+.40, .757), (x+.3, y+.38, .757), (x-.3, y-.40, .757)], C)
        s.mat(M()); [quad(s, a, b, a+.045, b+.03, .008, PAINT, c) for a, b, c in [(x+k.gauss(0, 1.4), y+k.gauss(0, 1.1), k.choice(C)) for _ in range(90)] if -HX+.7 < a < HX-.7 and -HY+.2 < b]
def needle(s): box(s, (0, 0, .13), (.022, .006, .36), PAINT, BLK); cyl(s, (0, -.006, 0), (0, .010, 0), .035, None, 14, PAINT, BLK)
SPIN = [('Swing_Z_4_24_StormNeedle', needle, M.Translation((5.75, WALL_Y+.072, 1.75)) @ M.Rotation(.95, 4, 'Y'))]
LAMPS = [((-3.0, -2.6, 2.6), 1., 7.5, 'w'), ((3.4, -3.2, 2.6), .9, 7.5, 'c'), ((-3.6, 2.6, 2.6), .9, 7.5, 'w'), ((3.6, 2.4, 2.6), .9, 7.5, 'w'), ((0, -.4, 2.7), .7, 6, 'c')]
VIEWS = {'door': ((.0, -5.6, 1.7), (-.5, 2.4, 1.1), 13, 0), 'right': ((-5.2, -.6, 1.7), (5.4, .6, 1.1), 13, 0), 'storm': ((1.6, -2.7, 1.8), (4.0, 3.2, .6), 14, 1), 'party': ((-.2, -4.6, 1.75), (-4.2, -1.0, 1.2), 14, 2), 'desk': ((1.6, -1.6, 1.7), (4.4, -5.9, 1.3), 14, 0)}
