"""Washrooms: 38 rooms from 20 to 190 m2 in the core, the middle and the reactor housing. The small ones have cubicles and basins, the middling ones showers and a bench as well. The eight on top of the reactor are bath houses: the reactor has heat to spare, so they have a hot tub, a sauna and deck chairs.
build_shells.py makes the walls and calls fit(room). Pieces and the search for a place are those of snug.py: x along the wall, y out into the room, the wall at y = 0."""
from snug import *
import snug, gym
PAL = (dict(w=(.62, .70, .68), a=(.06, .30, .30), b=(.60, .20, .08), tile=(.44, .62, .60), k=(.70, .72, .68)), dict(w=(.74, .66, .56), a=(.46, .16, .08), b=(.08, .26, .34), tile=(.68, .42, .28), k=(.74, .70, .60)),
       dict(w=(.58, .64, .72), a=(.06, .14, .34), b=(.70, .48, .10), tile=(.24, .38, .60), k=(.70, .72, .74)), dict(w=(.70, .70, .58), a=(.14, .28, .12), b=(.62, .24, .26), tile=(.36, .50, .28), k=(.74, .74, .64)))
WHITE_ = (.78, .79, .77); CHROME = (.62, .64, .66); GLASSY = (.46, .56, .60); PINE = (.62, .42, .20); PLACE = {}; ORDER = []
SIGNS = (('WASHROOM', 'NOW WASH YOUR HANDS. AND TENTACLES'), ('WASHROOM', 'THE MIRROR IS NOT A WINDOW'), ('WET ROOM', 'YOUR SINGING IS RECORDED FOR MORALE'), ('WASHROOM', 'EVERY DROP HAS BEEN DRUNK BEFORE'), ('THE THRONE ROOMS', 'NO AUDIENCES AFTER MIDNIGHT'), ('WASHROOM', 'HOT IS LEFT. SOMETIMES'),
         ('WASHROOM', 'THE HAND DRYER IS NOT A TOY, MARCO'), ('WASHROOM', 'THE DUCK HAS RIGHT OF WAY'), ('WASHROOM', 'QUEUE HERE. FOR 40 YEARS IF YOU LIKE'), ('SPLASH ZONE', 'THE FLOOR IS WET. IT IS ALWAYS WET'), ('WASHROOM', 'TWO-MINUTE SHOWERS. WE CAN COUNT'), ('RELIEF STATION', 'ONE SMALL STEP'))
BATHS = (('REACTOR BATHS', 'HEATED BY A SMALL STAR'), ('THE STEW POT', 'YOU ARE THE STEW'), ('HOT SPRINGS', 'NEITHER SPRINGS NOR LEGAL'), ('THE LOBSTER ROOM', 'OUT BY THE TIME YOU TURN RED'), ('BATH HOUSE', 'UNIFORMS OFF, RANKS OFF'), ('CORE SPA', 'THE GLOW IS NORMAL'), ('LAKE NOWHERE', 'NO DIVING. IT IS 80 CM'), ('TUB CLUB', 'THE ADMIRAL SOAKS ON TUESDAYS'))
def deal(plan):
    small = big = 0
    for r in plan:
        if r['type'] != 'Washroom': continue
        bath = r['id'][2] == 'R'; PLACE[r['id']] = (bath, big if bath else small, (big+small) % 4); big += bath; small += not bath
def tint(r): return PAL[PLACE[r.id][2]]['w']
def floor(r):
    """square tiles in two tones"""
    p = PAL[PLACE[r.id][2]]; e = max(r.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; Q = [V(q)-e['a'] for q in r.poly.exterior.coords]; A = .6 if r.poly.area > 60 else .45; U, N = [q.dot(t) for q in Q], [q.dot(n) for q in Q]
    for i in range(int(min(U)//A), int(max(U)//A)+1):
        for j in range(int(min(N)//A), int(max(N)//A)+1):
            q = Polygon([tuple(e['a']+t*a*A+n*b*A) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]).intersection(r.poly); c = shade(p['k'] if (i+j) % 2 else p['tile'], .74 if (i*7+j*3) % 5 else .68)
            if q.is_empty or q.geom_type != 'Polygon' or q.area < 1e-4: continue
            f = [V((*c_, r.z)) for c_ in list(q.exterior.coords)[:-1]]; r.s.face(f if sum(a.x*b.y-b.x*a.y for a, b in zip(f, f[1:]+f[:1])) > 0 else f[::-1], PAINT, c)
def panels(r, w, u0, u1, H):
    """tiles up to 2.1 m with a coloured band, paint above"""
    p = PAL[PLACE[r.id][2]]; n = max(1, round((u1-u0)/.60)); d = (u1-u0)/n; g = random.Random(f'{r.id}{u0:.2f}'); w(u0, u1, 0, .12, shade(p['a'], .7), PAINT)
    for j in range(6):
        a, b = .12+j*.33, .12+(j+1)*.33
        for i in range(n): w(u0+i*d+.005, u0+(i+1)*d-.005, a+.005, b-.005, shade(p['a'] if j == 3 else p['tile'], g.uniform(.86, 1.06)), PAINT); w(u0+i*d-(.005 if i else 0), u0+i*d+.005, a, b, shade(p['k'], .62), PAINT)
        w(u0, u1, a-.005, a+.005, shade(p['k'], .62), PAINT)
    w(u0, u1, 2.095, 2.16, shade(p['a'], .8), PAINT); w(u0, u1, 2.16, H, None, SKIN)
# ================================================================== PIECES
def loo(s, c, x, y, col=WHITE_):
    bx(s, x-.19, x+.19, y, y+.17, .42, .80, col, SKIN, .03); blob(s, (x, y+.42, .24), (.18, .27, .24), SKIN, col, .7, 14); s.mat(s.M @ M.Translation((x, y+.42, 0)) @ M.Diagonal((.74, 1., 1., 1.))); cyl(s, (0, 0, .41), (0, 0, .445), .27, .265, 18, PAINT, shade(col, .8)); s.mat(M()); cyl(s, (x, y+.085, .80), (x, y+.085, .815), .03, None, 10, PAINT, CHROME); hit(c, x-.19, x+.19, y, y+.68, .8)
def cubicles(s, c, n, p, k):
    """a row of cubicles 0.98 m wide with doors: red = taken"""
    g = random.Random(k); w = .98; X = -n*w/2; out = g.randrange(n)
    for i in range(n+1): x = X+i*w; bx(s, x-.018, x+.018, .02, 1.50, .14, 2.05, p['a']); hit(c, x-.02, x+.02, 0, 1.5, 2.05); cyl(s, (x, 1.44, 0), (x, 1.44, .14), .018, None, 6, PAINT, CHROME, False)
    bx(s, X, -X, 1.47, 1.51, 2.05, 2.12, CHROME)
    for i in range(n):
        x = X+(i+.5)*w; loo(s, c, x, .04); [cyl(s, (x+.40, .72, .72), (x+.475, .72, .72), .055, None, 12, PAINT, PAPERW)]; busy = g.random() < .35; ajar = i == out or not busy and g.random() < .5; a = g.uniform(.9, 1.5) if ajar else 0.
        for e in (-1, 1): bx(s, x+e*.435-.055, x+e*.435+.055, 1.475, 1.505, .14, 2.05, shade(p['a'], .85))
        s.mat(M.Translation((x+.38, 1.49, 0)) @ M.Rotation(a, 4, 'Z')); bx(s, -.76, 0, -.014, .014, .18, 2.0, shade(p['a'], 1.35)); cyl(s, (-.68, .014, 1.02), (-.68, .024, 1.02), .035, None, 12, PAINT, REDD if busy and not ajar else (.10, .42, .14)); [cyl(s, (-.68, e*.014, .94), (-.68, e*.05, .94), .012, None, 8, PAINT, CHROME) for e in (-1, 1)]
        i == out and not busy and T(s, 'OUT OF ORDER', .06, -.38, 1.5, INKW, .016) or T(s, str(i+1), .12, -.38, 1.62, PAPERW, .016)
        s.mat(M()); a or hit(c, x-.38, x+.38, 1.47, 1.51, 2.0); a or not busy or [(blob(s, (x+e*.10, .82, .05), (.05, .14, .055), CLOTH, p['b'], .8, 10)) for e in (-1, 1)]
def basins(s, c, n, p, k):
    """one long counter with basins, mirror and light"""
    g = random.Random(k); w = .78; L = n*w; bx(s, -L/2, L/2, 0, .52, .80, .86, shade(p['k'], .95), PAINT, .012); bx(s, -L/2+.04, L/2-.04, .02, .44, .42, .80, shade(p['b'], .9)); hit(c, -L/2, L/2, 0, .5, .86); bx(s, -L/2, L/2, 0, .015, .86, 1.02, p['b'])
    bx(s, -L/2+.03, L/2-.03, 0, .03, 1.10, 1.98, INKW); quad_(s, -L/2+.06, L/2-.06, 1.13, 1.95, .032, GLASSY); quad_(s, -L/2+.06, L/2-.06, 2.00, 2.05, .055, OFF, BAY); bx(s, -L/2+.03, L/2-.03, 0, .05, 1.985, 2.065, CHROME)
    for i in range(3): x = -L/2+.3+i*(L-.6)/2.4; s.face([(x+.16, .0325, 1.13), (x+.10, .0325, 1.13), (x+.34, .0325, 1.95), (x+.40, .0325, 1.95)], PAINT, shade(GLASSY, 1.22))
    for i in range(n):
        x = -L/2+(i+.5)*w; s.mat(M.Translation((x, .27, 0)) @ M.Diagonal((1.3, 1., 1., 1.))); cyl(s, (0, 0, .86), (0, 0, .90), .165, .175, 20, SKIN, WHITE_, False); cyl(s, (0, 0, .861), (0, 0, .866), .16, None, 20, PAINT, shade(WHITE_, .55)); s.mat(M()); cyl(s, (x, .27, .866), (x, .27, .872), .022, None, 8, PAINT, INKW)
        cyl(s, (x, .055, .86), (x, .055, 1.04), .015, None, 8, PAINT, CHROME); cyl(s, (x, .05, 1.035), (x, .19, 1.02), .012, None, 8, PAINT, CHROME); [cyl(s, (x+e*.08, .055, .86), (x+e*.08, .055, .91), .02, None, 8, PAINT, q) for e, q in ((-1, (.10, .24, .55)), (1, REDD))]
        if g.random() < .7: cyl(s, (x+.32, .12, .86), (x+.32, .12, .97), .028, None, 10, PAINT, g.choice((p['a'], p['b'], (.62, .22, .32)))); cyl(s, (x+.32, .12, .97), (x+.32, .12, 1.0), .009, None, 6, PAINT, CHROME)
        if g.random() < .25: cyl(s, (x-.31, .14, .86), (x-.31, .14, .95), .03, .033, 10, PAINT, OFF); [cyl(s, (x-.31, .14, .90), (x-.31+q, .16, 1.04), .005, None, 5, PAINT, g.choice((REDD, NAVYW, LEAFG))) for q in (-.02, .03)]
def urinals(s, c, n, p):
    w = .72; X = -n*w/2
    for i in range(n):
        x = X+(i+.5)*w; bx(s, x-.18, x+.18, 0, .12, .55, 1.16, WHITE_, SKIN, .03); blob(s, (x, .17, .62), (.17, .17, .16), SKIN, WHITE_, .7, 14); cyl(s, (x, .19, .755), (x, .19, .765), .10, None, 14, PAINT, shade(WHITE_, .45)); cyl(s, (x, .05, 1.16), (x, .05, 1.42), .012, None, 6, PAINT, CHROME); quad_(s, x-.02, x+.02, 1.30, 1.34, .064, GREEN and OFF, GREEN)
    [bx(s, X+i*w-.012, X+i*w+.012, .01, .46, .5, 1.5, p['a']) for i in range(n+1)]; hit(c, X, -X, 0, .34, 1.2); T(s, 'AIM. SAVE WATER. SAVE FACE', .045, 0, 1.6, INKW, .004)
def showers(s, c, n, p, k):
    g = random.Random(k); w = 1.02; X = -n*w/2; bx(s, X, -X, 0, 1.0, 0, .05, WHITE_, SKIN); c.face([(X, 0, .05), (-X, 0, .05), (-X, 1., .05), (X, 1., .05)])
    for i in range(n+1): x = X+i*w; bx(s, x-.03, x+.03, 0, 1.0, .05, 2.15, p['tile']); hit(c, x-.03, x+.03, 0, 1., 2.15)
    cyl(s, (X, .97, 2.08), (-X, .97, 2.08), .014, None, 6, PAINT, CHROME)
    for i in range(n):
        x = X+(i+.5)*w; cyl(s, (x, .04, 1.05), (x, .04, 2.2), .014, None, 6, PAINT, CHROME); cyl(s, (x, .04, 2.2), (x, .30, 2.2), .014, None, 6, PAINT, CHROME); cyl(s, (x, .30, 2.15), (x, .30, 2.19), .10, .05, 14, PAINT, CHROME); cyl(s, (x, .0, 1.05), (x, .07, 1.05), .055, None, 12, PAINT, CHROME); cyl(s, (x, .5, .05), (x, .5, .056), .05, None, 12, PAINT, INKW)
        a = g.choice((.28, .28, .88)); q = shade(g.choice((p['b'], p['a'], (.70, .68, .60))), 1.2); gym.cloth(s, lambda u, v: V((x+.46-u*a, .97+.035*math.sin(u*a*38), 2.05-v*1.85)), max(8, int(a*24)), 1, q)
        bx(s, x-.42, x-.22, .01, .13, 1.18, 1.21, CHROME); [cyl(s, (x-.36+.09*j, .07, 1.21), (x-.36+.09*j, .07, 1.36), .027, None, 8, PAINT, g.choice(((.62, .30, .08), (.10, .34, .40), (.50, .12, .30)))) for j in range(2)]
def locker_bench(s, c, w, p, k):
    """bench under a rail with hooks, towels and somebody's clothes"""
    g = random.Random(k); bx(s, -w/2, w/2, .05, .45, .40, .45, PINE, PAINT, .01); [bx(s, e*(w/2-.15)-.03, e*(w/2-.15)+.03, .08, .42, 0, .40, CHROME) for e in (-1, 1)]; hit(c, -w/2, w/2, 0, .45, .45); bx(s, -w/2, w/2, 0, .025, 1.68, 1.80, PINE); n = int(w/.32)
    for i in range(n):
        x = -w/2+.16+i*(w-.32)/max(1, n-1); cyl(s, (x, .02, 1.72), (x, .10, 1.75), .010, None, 6, PAINT, CHROME)
        if g.random() < .6: q = g.choice((p['b'], p['a'], (.72, .68, .56), (.60, .30, .12))); h = g.uniform(.5, .85); gym.cloth(s, lambda u, v: V((x+(u-.5)*(.06+.20*min(1, v*2)), .07+.03*math.sin(u*9+i), 1.75-h*v)), 6, 3, shade(q, 1.15), )
    [(blob(s, (x+e*.055, .25, .04), (.045, .13, .045), CLOTH, g.choice((INKW, DARKW, p['b'])), .8, 10)) for x in (-w*.28, w*.22) for e in (-1, 1)]; g.random() < .8 and duck_(s, w*.36, .24, .45, .7)
def duck_(s, x, y, z, k=1., turn=0.): s.mat(s.M @ M.Translation((x, y, z)) @ M.Rotation(turn, 4, 'Z') @ M.Scale(k, 4)); blob(s, (0, 0, .07), (.085, .11, .07), PAINT, (.86, .62, .04), 1, 12); blob(s, (0, .055, .165), (.055, .055, .055), PAINT, (.86, .62, .04), 1, 12); cyl(s, (0, .10, .16), (0, .145, .155), .025, .010, 8, PAINT, (.80, .22, .02)); [blob(s, (e*.028, .098, .182), (.009, .009, .009), PAINT, INKW, 1, 6) for e in (-1, 1)]; s.mat(M())
def dryer(s, c, p, z):
    bx(s, -.15, .15, 0, .18, 1.10, 1.42, CHROME, MECH, .03); cyl(s, (0, .12, 1.06), (0, .12, 1.11), .035, .03, 10, PAINT, INKW); quad_(s, -.02, .02, 1.34, 1.38, .182, OFF, GREEN); T(s, 'PRESS. WIPE HANDS ON TROUSERS', .032, 0, 1.50, INKW, .004)
    cyl(s, (.42, .17, 0), (.42, .17, .62), .15, .17, 16, PAINT, p['a']); cyl(s, (.42, .17, .62), (.42, .17, .65), .175, .12, 16, PAINT, CHROME); hit(c, .27, .57, 0, .34, .62)
def warner(s, c, words):
    """yellow stand that says the floor is wet"""
    for e in (-1, 1): s.face([(-.15, e*.17, 0), (.15, e*.17, 0), (.13, 0, .62), (-.13, 0, .62)][::1 if e < 0 else -1], PAINT, (.80, .55, .03)); s.face([(-.15, e*.17-e*.01, 0), (.15, e*.17-e*.01, 0), (.13, 0, .61), (-.13, 0, .61)][::-1 if e < 0 else 1], PAINT, (.60, .40, .03))
    R = V((-1, 0, 0)); u = V((0, -.17, .62)).normalized()
    for j, t in enumerate(words): text(s, t, .055, V((0, .175-.17*(.36-.09*j)/.62, .36-.09*j)), R, u, PAINT, INKW, 1)
    hit(c, -.15, .15, -.17, .17, .6)
# ---- bath house
def tub(s, c, p, k):
    """round hot tub, 3.2 m across, with steps, water, jets and a duck"""
    R_, h, n = 1.6, .80, 36; q = lambda r, i, z: V((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z))
    for i in range(n):
        col = shade(PINE, .85+.2*(i % 3)/2); s.face([q(R_, i, 0), q(R_, i+1, 0), q(R_, i+1, h), q(R_, i, h)], PAINT, col); s.face([q(R_, i, h), q(R_, i+1, h), q(R_-.16, i+1, h), q(R_-.16, i, h)], PAINT, shade(PINE, 1.15)); s.face([q(R_-.16, i+1, 0), q(R_-.16, i, 0), q(R_-.16, i, h), q(R_-.16, i+1, h)], PAINT, p['tile'])
        s.face([q(0, 0, .22), q(R_-.16, i, .22), q(R_-.16, i+1, .22)], PAINT, shade(p['tile'], 1.1)); s.face([q(R_-.62, i, .44), q(R_-.16, i, .44), q(R_-.16, i+1, .44), q(R_-.62, i+1, .44)], PAINT, shade(p['tile'], .9)); s.face([q(R_-.62, i, .22), q(R_-.62, i, .44), q(R_-.62, i+1, .44), q(R_-.62, i+1, .22)], PAINT, shade(p['tile'], .8)); s.face([q(0, 0, .70), q(R_-.16, i, .70), q(R_-.16, i+1, .70)], WATER)
    for z in (.14, .62): [cyl(s, q(R_+.004, i, z), q(R_+.004, i+1, z), .018, None, 6, MECH, CHROME, False) for i in range(n)]
    for i in range(0, n, 6): cyl(s, q(R_-.17, i+.5, .52), q(R_-.20, i+.5, .52), .04, None, 10, PAINT, CHROME); a = q(R_-.158, i+3, .60); cyl(s, q(R_-.165, i+3, .30), q(R_-.18, i+3, .30), .05, None, 10, BAY, OFF)
    for j in range(2): bx(s, -.45, .45, R_+.02+.30*(1-j), R_+.32+.30*(1-j), 0, .27*(j+1), shade(PINE, .8), PAINT, .01)
    c.face([q(R_, i, h) for i in range(n)]); [c.face([q(R_, i, 0), q(R_, i+1, 0), q(R_, i+1, h), q(R_, i, h)]) for i in range(0, n)]; [hit(c, -.45, .45, R_+.30*(1-j), R_+.32+.30*(1-j), .27*(j+1)) for j in range(2)]
    g = random.Random(k); duck_(s, .3, -.25, .68, 1.2, g.uniform(0, 6)); g.random() < .6 and duck_(s, -.5, .4, .68, .8, g.uniform(0, 6)); [cyl(s, q(R_-.08, i, h), q(R_-.08, i, h+.11), .03, .036, 10, PAINT, g.choice((REDD, p['a'], (.70, .50, .12)))) for i in (4, 16, 25)]
def sauna(s, c, p, k):
    """pine cabin 2.6 x 2.0 m, open in the middle of its front, benches in two steps and a stove"""
    w, d, h = 2.6, 2.0, 2.3; n = 13
    for i in range(n):                                                                  # boards
        x0, x1 = -w/2+w*i/n, -w/2+w*(i+1)/n-.008; q = shade(PINE, .8+.25*((i*5) % 7)/6); bx(s, x0, x1, 0, .04, 0, h, q); abs((x0+x1)/2) > .42 and bx(s, x0, x1, d-.05, d, 0, h, q)
    for e in (-1, 1): [bx(s, e*w/2-(.05 if e > 0 else 0), e*w/2+(0 if e > 0 else .05), d*i/10, d*(i+1)/10-.008, 0, h, shade(PINE, .8+.25*((i*3) % 5)/4)) for i in range(10)]; hit(c, e*w/2-.05, e*w/2+.05, 0, d, h); hit(c, *sorted((e*w/2, e*.42)), d-.05, d, h)
    bx(s, -w/2-.05, w/2+.05, 0, d+.05, h, h+.06, shade(PINE, .7)); bx(s, -.45, .45, d-.05, d, 2.0, h, PINE); hit(c, -w/2, w/2, 0, .04, h)
    for j, (y0, y1, z) in enumerate(((.04, .56, .88), (.56, 1.06, .44))):
        for i in range(5): a = y0+(y1-y0)*i/5; bx(s, -w/2+.05, (.55 if j else w/2-.05), a+.006, a+(y1-y0)/5-.006, z-.03, z, shade(PINE, 1.2))
        hit(c, -w/2+.05, (.55 if j else w/2-.05), y0, y1, z)
    bx(s, .74, 1.20, 1.15, 1.62, .08, .72, INKW, MECH, .02); hit(c, .74, 1.2, 1.15, 1.62, .75); g = random.Random(k); [blob(s, (g.uniform(.80, 1.14), g.uniform(1.21, 1.56), .76), (.06, .055, .05), CLOTH, shade((.30, .29, .28), g.uniform(.7, 1.2)), .9, 7) for i in range(16)]; quad_(s, .80, 1.14, .2, .42, 1.625, OFF, EMBER)
    cyl(s, (.35, .8, .44), (.35, .8, .66), .12, .14, 14, PAINT, shade(PINE, .7)); cyl(s, (.35, .8, .62), (.55, .8, .86), .012, None, 6, PAINT, PINE); quad_(s, -.3, .3, 2.2, 2.24, .045, OFF, BAY)
    text(s, 'SAUNA', .16, (0, d+.004, 2.15), RT, UPV, PAINT, INKW, 2); T(s, ('90 C.  NO SPACE SUITS', 'IF YOU SMELL COOKING, LEAVE', 'THE CAT KNOWS BETTER')[g.randrange(3)], .055, -.86, 1.6, INKW, d+.004)
def chaise(s, c, col, k):
    """deck chair, head to the wall"""
    [bx(s, e*.29-.025, e*.29+.025, .30, 1.85, .28, .33, PINE) for e in (-1, 1)]; [bx(s, e*.29-.025, e*.29+.025, y-.03, y+.03, 0, .28, PINE) for e in (-1, 1) for y in (.75, 1.75)]; bx(s, -.27, .27, .82, 1.85, .33, .39, col, CLOTH, .02)
    f = [(-.27, .82, .36), (.27, .82, .36), (.27, .24, .86), (-.27, .24, .86)]; s.face(f, CLOTH, shade(col, 1.1)); s.face([(x, y, z-.05) for x, y, z in f][::-1], CLOTH, shade(col, .7)); [bx(s, e*.27-.02, e*.27+.02, .22, .28, 0, .84, PINE) for e in (-1, 1)]; blob(s, (0, .34, .83), (.17, .07, .09), CLOTH, PAPERW, .7, 12); hit(c, -.3, .3, .22, 1.85, .4)
def towels(s, c, p, k):
    """shelf of rolled towels"""
    g = random.Random(k); w = 1.2; [bx(s, e*w/2-.02, e*w/2+.02, 0, .4, 0, 1.7, PINE) for e in (-1, 1)]; hit(c, -w/2, w/2, 0, .4, 1.7); bx(s, -w/2, w/2, 0, .015, .1, 1.7, shade(PINE, .6))
    for j in range(4):
        z = .14+.42*j; bx(s, -w/2, w/2, 0, .4, z-.03, z, PINE); [cyl(s, (-w/2+.10+.145*i, .03, z+.065+.12*q), (-w/2+.10+.145*i, .38, z+.065+.12*q), .062, None, 12, CLOTH, g.choice((WHITE_, p['b'], shade(p['tile'], 1.2)))) for q in range(2) for i in range(8) if g.random() < .85]
def barrel(s, c, p):
    """cold barrel with a ladder and lumps of ice"""
    R_, h, n = .72, 1.05, 24; q = lambda r, i, z: V((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z))
    for i in range(n): col = shade(PINE, .7+.2*(i % 3)/2); s.face([q(R_, i, 0), q(R_, i+1, 0), q(R_, i+1, h), q(R_, i, h)], PAINT, col); s.face([q(R_, i, h), q(R_, i+1, h), q(R_-.06, i+1, h), q(R_-.06, i, h)], PAINT, PINE); s.face([q(R_-.06, i+1, .3), q(R_-.06, i, .3), q(R_-.06, i, h), q(R_-.06, i+1, h)], PAINT, NAVYW); s.face([q(0, 0, .3), q(R_-.06, i, .3), q(R_-.06, i+1, .3)], PAINT, NAVYW); s.face([q(0, 0, .95), q(R_-.06, i, .95), q(R_-.06, i+1, .95)], WATER); [cyl(s, q(R_+.004, i, z), q(R_+.004, i+1, z), .014, None, 6, MECH, CHROME, False) for z in (.2, .85)]
    [box(s, (.3*math.cos(a*2.1), .3*math.sin(a*2.1), .96), (.14, .12, .08), SKIN, (.72, .82, .88), .02) for a in range(3)]; [cyl(s, (e*.2, 1.05, 0), (e*.2, .70, 1.15), .022, None, 8, PAINT, CHROME) for e in (-1, 1)]; [bx(s, -.2, .2, 1.0-.09*j, 1.10-.09*j, .24*(j+1), .24*(j+1)+.03, PINE) for j in range(4)]; hit(c, -.7, .7, -.7, 1.05, 1.05); text(s, 'COLD. MARCO SAYS IT IS FINE. MARCO LIES', .05, (0, .80, .55), RT, UPV, PAINT, INKW, 1)
def palm(s, c, k): bx(s, -.55, .55, -.55, .55, 0, .42, shade(PINE, .8)); bx(s, -.5, .5, -.5, .5, .42, .425, (.06, .035, .02)); hit(c, -.55, .55, -.55, .55, .45); g = random.Random(k); [(s.mat(M.Translation((x, y, .42)) @ M.Scale(q, 4)), cabin.plant(s, 0, 0, 0, .55, g), s.mat(M())) for x, y, q in ((0, 0, 2.6), (.3, .25, 1.2), (-.3, .2, 1.3), (.05, -.33, 1.1))]
def pair(s, c, p):
    for e, q in ((-1, p['a']), (1, p['b'])): a, b = proto('a'), proto('b'); chaise(a, b, q, 0); [(t.mat(M.Translation((e*.62, -1.05, 0))), [t.face([a_.v[i] if t is s else b.v[i] for i in f], m, c_) for f, m, c_ in zip((a_ if t is s else b).f, (a_ if t is s else b).m, (a_ if t is s else b).c)], t.mat(M())) for a_ in (a,) for t in (s, c)]
    small_table(s, c, 0, -.3, .22, .42, PINE); cyl(s, (.05, -.3, .42), (.05, -.3, .58), .035, .045, 12, PAINT, (.80, .36, .06)); cyl(s, (.05, -.3, .5), (.10, -.27, .72), .005, None, 5, PAINT, REDD)
def bar(s, c, p):
    bx(s, -1.0, 1.0, 1.0, 1.45, 0, 1.0, PINE); bx(s, -1.08, 1.08, .92, 1.55, 1.0, 1.05, DARKW, PAINT, .01); hit(c, -1.08, 1.08, .95, 1.5, 1.05); bx(s, -1.0, 1.0, 0, .3, 1.35, 1.39, PINE); bx(s, -1.0, 1.0, 0, .3, 1.75, 1.79, PINE); g = random.Random(5)
    for z in (1.39, 1.79): [cyl(s, (x, .15, z), (x, .15, z+g.uniform(.16, .28)), .04, .03, 10, PAINT, g.choice(((.80, .36, .06), (.62, .10, .20), (.20, .42, .10), (.75, .62, .10)))) for x in [-.9+.14*q for q in range(14)] if g.random() < .85]
    [blob(s, (-.6+.13*q, 1.2, 1.11), (.06, .06, .06), PAINT, ((.80, .36, .06), (.75, .62, .10), (.60, .06, .05))[q % 3], 1, 10) for q in range(4)]; [cyl(s, (x, 1.35, 1.05), (x, 1.35, 1.20), .032, .042, 12, PAINT, (.80, .36, .06)) for x in (.3, .55)]
    T(s, 'JUICE', .30, 0, .5, PAPERW, 1.453); T(s, 'SQUEEZED BY HAND. WHOSE, WE DO NOT ASK', .05, 0, .27, PAPERW, 1.453); [(cyl(s, (x, 1.95, 0), (x, 1.95, .70), .03, None, 8, PAINT, CHROME), cyl(s, (x, 1.95, .70), (x, 1.95, .78), .18, None, 16, CLOTH, p['b'])) for x in (-.6, 0, .6)]
def paddle(s, c, words):
    bx(s, -.55, .55, 0, .03, 1.05, 1.95, PINE); [T(s, t, fitted(t, .085, 1.0), 0, 1.78-.15*i, INKW, .032) for i, t in enumerate(words)]
def row(r, n, one, d, fn, *a, least=1, **k):
    """as many in a row as a wall takes, up to n"""
    for m in range(n, least-1, -1):
        if wall(r, m*one+.05, d, fn, m, *a, **k): return m
    return 0
def fit(r):
    bath, i, j = PLACE[r.id]; p = PAL[j]; d = r.door; A = r.poly.area; n0 = len(r.s.f); g = random.Random(r.id)
    if d: r.used.append(Polygon([tuple(d[0]+V((-d[1].y, d[1].x))*x+d[1]*y) for x, y in ((-.85, -.1), (.85, -.1), (.85, 1.6), (-.85, 1.6))]))
    if bath:
        big, small = BATHS[i % len(BATHS)]
        while not mid(r, 3.4, 4.1, tub, p, r.id, clear=1.1): break
        wall(r, 2.75, 2.05, sauna, p, r.id, corner=True); row(r, 4, .98, 1.55, cubicles, p, r.id, corner=True); row(r, 5, 1.02, 1.05, showers, p, r.id); row(r, 5, .78, .55, basins, p, r.id); wall(r, 1.3, .42, towels, p, r.id); wall(r, 2.4, .5, locker_bench, 2.4, p, r.id)
        wall(r, 2.25, 2.2, bar, p); mid(r, 1.6, 2.2, barrel, p, clear=.9, far=22); [mid(r, 2.0, 2.2, pair, p, clear=.9, far=22) for k in range(2 if A < 150 else 3)]; [mid(r, 1.15, 1.15, palm, f'{r.id}{k}', clear=.85, far=22) for k in range(2)]
        for k in range(3): wall(r, .8, 1.95, chaise, (p['a'], p['b'])[k % 2], k)
        hang(r, 1.2, lambda s, c, z: paddle(s, c, ('RULES', '1. WASH FIRST', '2. NO SPLASHING OFFICERS', '3. THE DUCK STAYS', '4. IF IT GLOWS, GET OUT')))
        [wall(r, .7, .7, pot, f'{r.id}w{k}', 1.7, corner=True) for k in range(4)]
    else:
        big, small = SIGNS[i % len(SIGNS)]; tight = A < 27
        row(r, 3 if tight else min(7, int(A/9)), .98, 1.55, cubicles, p, r.id, corner=True); row(r, 3 if tight else min(6, int(A/9)), .78, .55, basins, p, r.id)
        A > 32 and row(r, 2 if A < 60 else 5, 1.02, 1.05, showers, p, r.id, corner=True); row(r, 2 if A < 45 else 4, .72, .5, urinals, p, corner=True); wall(r, 1.25, .42, dryer, p, 0) if False else hang(r, 1.25, dryer, p)
        A > 28 and wall(r, 1.7, .5, locker_bench, 1.7, p, r.id); A > 90 and (wall(r, 2.4, .5, locker_bench, 2.4, p, r.id+'b'), row(r, 3, .98, 1.55, cubicles, p, r.id+'b'), wall(r, 1.3, .42, towels, p, r.id))
        wall(r, .62, .62, pot, r.id, 1.2, corner=True); A > 60 and wall(r, .62, .62, pot, r.id+'2', 1.4, corner=True)
    hang(r, 1.55, plaque, big, small, p['a'], z=1.75) or hang(r, .95, plaque, big, small, p['a'], z=1.75, wide=.9)
    mid(r, .4, .4, warner, (('WET', 'FLOOR'), ('WET', 'CEILING'), ('SLIPPERY', 'AS EELS'), ('DRY FLOOR', 'SORRY'))[g.randrange(4)], clear=.5 if bath else .62)
    return 'wash', bath, round(A), sum(len(f)-2 for f in r.s.f[n0:])
