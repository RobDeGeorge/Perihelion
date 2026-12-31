"""The last plain rooms where people spend time (20): three sports halls, two music rooms, two muster halls, two quarantine rooms, the market, six lookouts and four rooms of the pilots. commons.py lays them out."""
from commons import *
import commons, eva
from clubs import rows_of, ring_
from wintergarden import back, GREENS
K_ = (.17, .19, .20); SPAL = (dict(w=(.62, .66, .70), a=(.08, .20, .36), b=(.72, .36, .06), wood=PALEW, k=K_), dict(w=(.70, .68, .60), a=(.42, .09, .06), b=(.12, .28, .34), wood=OAKW, k=K_), dict(w=(.60, .68, .62), a=(.10, .30, .20), b=(.70, .52, .12), wood=PALEW, k=K_))
def line(s, a, b, w, z, c): a, b = V((*a, z)), V((*b, z)); d = (b-a).normalized(); q = V((-d.y, d.x, 0))*w/2; s.face([a-q, b-q, b+q, a+q], PAINT, c)
def hoop(s, r, w, z, c, a0=0., a1=2*math.pi, o=(0, 0), n=32): P = [(math.cos(a0+(a1-a0)*i/n), math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]; [s.face([V((o[0]+x*q, o[1]+y*q, z)) for (x, y), q in ((A, r-w/2), (A, r+w/2), (B, r+w/2), (B, r-w/2))], PAINT, c) for A, B in zip(P, P[1:])]
# ================================================================== SPORT
def pitch(s, c, p, L, W):
    """floor hockey and football under a low roof, two goals"""
    s.face([(-L/2, -W/2, .006), (L/2, -W/2, .006), (L/2, W/2, .006), (-L/2, W/2, .006)], PAINT, (.10, .28, .26)); w = PAPERW
    [line(s, (-L/2, e*W/2), (L/2, e*W/2), .06, .010, w) or line(s, (e*L/2, -W/2), (e*L/2, W/2), .06, .010, w) for e in (-1, 1)]; line(s, (0, -W/2), (0, W/2), .06, .010, w); hoop(s, 1.5, .06, .012, w); hoop(s, 2.2, .05, .012, (.80, .52, .08), math.pi/2, 3*math.pi/2, (L/2, 0), 20); hoop(s, 2.2, .05, .012, (.80, .52, .08), -math.pi/2, math.pi/2, (-L/2, 0), 20)
    for e in (-1, 1):
        x = e*(L/2-.05); q = x-e*0; b = x+e*.0; k = e*-.7; gym.tube(s, [(x, -1.2, 0), (x, -1.2, 1.5), (x, 1.2, 1.5), (x, 1.2, 0)], .035, REDD, 9); X = x+e*.55; gym.tube(s, [(x, -1.2, 1.5), (X, -1.2, .03), (X, 1.2, .03), (x, 1.2, 1.5)], .02, PAPERW, 7); hit(c, min(x, X), max(x, X), -1.24, -1.16, 1.5); hit(c, min(x, X), max(x, X), 1.16, 1.24, 1.5)
        for t in range(9): f = t/8; cyl(s, (x+(X-x)*f, -1.2, 1.5-1.47*f), (x+(X-x)*f, 1.2, 1.5-1.47*f), .004, None, 3, PAINT, PAPERW, False)
        for t in range(17): y = -1.2+.15*t; cyl(s, (x, y, 1.5), (X, y, .03), .004, None, 3, PAINT, PAPERW, False)
    changing.ball(s, .3, .25, .125, PAPERW); [(cyl(s, (x, y, .02), (x+.75, y+.45, .55), .013, None, 6, PAINT, q), bx(s, x-.16, x+.02, y-.05, y-.01, .008, .06, INKW)) for x, y, q in ((1.5, -W/2+.4, REDD), (-2.2, W/2-.9, NAVYW))]
def scoreboard(s, c, a, b, t, z): bx(s, -1.1, 1.1, 0, .08, z-.45, z+.45, INKW, PAINT, .01); [T(s, q, fitted(q, .11, .9), x, z+.28, PAPERW, .083) or T(s, n, .36, x, z-.02, (.90, .36, .05), .083) for x, q, n in ((-.55, *a), (.55, *b))]; T(s, t, fitted(t, .06, 2.), 0, z-.34, PAPERW, .083)
def benchrow(s, c, g, v):
    """bench along the wall with bags under it"""
    bx(s, -1.0, 1.0, .06, .42, .42, .46, PALEW, PAINT, .008); [bx(s, x-.03, x+.03, .10, .40, 0, .42, GUN) for x in (-.85, 0, .85)]; hit(c, -1., 1., .04, .44, .46); blob(s, (-.45, .26, .14), (.26, .13, .13), CLOTH, (NAVYW, REDD)[v], .7, 12); blob(s, (.42, .25, .52), (.14, .10, .05), CLOTH, PAPERW, .8, 9); cyl(s, (.70, .24, .46), (.70, .24, .66), .035, None, 9, PAINT, ((.72, .36, .06), (.12, .40, .42))[v]); cyl(s, (.70, .24, .66), (.70, .24, .70), .02, None, 7, PAINT, INKW)
def pong(s, c, g, v):
    """table tennis, 2.74 x 1.53 m"""
    q = ((.05, .16, .30), (.06, .24, .16))[v % 2]; bx(s, -1.37, 1.37, -.76, .76, .73, .76, q); [line(s, (-1.37, y), (1.37, y), .02, .7615, PAPERW) for y in (-.75, 0, .75)]; [line(s, (x, -.76), (x, .76), .02, .7615, PAPERW) for x in (-1.36, 1.36)]; [bx(s, x-.03, x+.03, y-.03, y+.03, 0, .73, GUN) for x in (-1.0, 1.0) for y in (-.6, .6)]; hit(c, -1.37, 1.37, -.76, .76, .78)
    [cyl(s, (0, e*.80, .74), (0, e*.80, .92), .012, None, 7, PAINT, GUN) for e in (-1, 1)]; [cyl(s, (0, -.8, .77+.03*k), (0, .8, .77+.03*k), .003 if k < 4 else .008, None, 4, PAINT, PAPERW, False) for k in range(5)]
    for x, y, a, k in ((-.9, .3, .5, REDD), (.8, -.3, 2.6, INKW)): cyl(s, (x, y, .762), (x, y, .776), .08, None, 16, PAINT, k); cyl(s, (x, y, .77), (x+.17*math.cos(a), y+.17*math.sin(a), .77), .013, None, 6, PAINT, PALEW)
    blob(s, (.35, .2, .78), (.02,)*3, PAINT, OFF, 1, 8)
def climbwall(s, c, g):
    """climbing wall, 4 m wide, the full height, with a thick mat"""
    Z = 3.2; bx(s, -2.0, 2.0, 0, .12, 0, Z, (.44, .42, .38), PAINT, .01); s.face([(2.0, .12, 1.2), (.2, .12, 1.2), (.2, .42, Z), (2.0, .42, Z)], PAINT, (.36, .38, .40)); s.face([(2.0, .12, 1.2), (2.0, .42, Z), (2.0, .12, Z)], PAINT, (.30, .32, .34)); s.face([(.2, .12, 1.2), (.2, .12, Z), (.2, .42, Z)], PAINT, (.30, .32, .34)); bx(s, -2.0, 2.0, .12, 1.9, 0, .22, (.08, .18, .32), CLOTH, .03); hit(c, -2., 2., 0, .2, Z); hit(c, -2., 2., .2, 1.9, .22)
    for i in range(64): x, z = g.uniform(-1.9, 1.9), g.uniform(.45, 3.1); y = .12+(max(0, z-1.2)*.15 if x > .2 else 0); blob(s, (x, y+.02, z), (g.uniform(.04, .09), .05, g.uniform(.03, .06)), PAINT, g.choice((REDD, (.80, .60, .06), (.10, .40, .20), NAVYW, (.70, .30, .50))), .8, 8)
    T(s, 'TOP: YOU MADE IT. NOW WHAT?', .07, -1.0, 3.10, INKW, .124)
def bowling(s, c, p, L, n):
    """n lanes of length L, pins at +x"""
    w = 1.45; W = n*w+.2; bx(s, -L/2, L/2, -W/2, W/2, 0, .05, DARKW); hit(c, -L/2, L/2, -W/2, W/2, .08)
    for k in range(n):
        y = -W/2+.1+w*(k+.5); [bx(s, -L/2+2.2, L/2-.1, y-.53+.0665*j, y-.53+.0665*(j+1)-.003, .05, .058, shade(PALEW, .85+.1*((j*7) % 4))) for j in range(16)]; bx(s, -L/2, L/2-.0, y+.62, y+.80 if k < n-1 else y+.70, .05, .12, INKW, PAINT, .01); line(s, (-L/2+2.2, y-.53), (-L/2+2.2, y+.53), .03, .0605, INKW); [s.face([(-L/2+5, y+.13*q-.03, .06), (-L/2+5.25, y+.13*q, .06), (-L/2+5, y+.13*q+.03, .06)], PAINT, INKW) for q in (-3, -2, -1, 0, 1, 2, 3)]
        for r_ in range(4):
            for q in range(r_+1):
                if k == 1 and (r_, q) in ((3, 0), (3, 3)) or k != 1: P = (L/2-1.5+.264*r_, y+.305*(q-r_/2)); lathe(s, (*P, .058), [(.028, 0), (.06, .11), (.045, .20), (.024, .26), (.032, .33), (.018, .375), (0, .38)], 10, PAINT, OFF); cyl(s, (*P, .30), (*P, .315), .0275, None, 10, PAINT, REDD, False)
    x = L/2-.45; bx(s, x, L/2, -W/2, W/2, .05, .1, INKW); bx(s, x-.8, L/2, -W/2, W/2, .85, 1.7, p['a'], PAINT, .02); text(s, 'STRIKE OR STAY', .42, (x-.803, 0, 1.28), (0, -1, 0), UPV, PAINT, PAPERW, 2); [bx(s, x-.8, L/2, e*W/2-.05, e*W/2+.05, .05, 1.7, INKW) for e in (-1, 1)]; hit(c, x-.8, L/2, -W/2, W/2, 1.7)
    bx(s, -L/2+.2, -L/2+1.5, -.16, .16, .05, .50, INKW, PAINT, .02); [blob(s, (-L/2+.38+.24*i, 0, .60), (.108,)*3, PAINT, q, 1, 14) for i, q in enumerate((REDD, NAVYW, (.70, .46, .06), (.30, .08, .34), LEAFG))]; blob(s, (-L/2+4.2, -W/2+.1+w*.5, .165), (.108,)*3, PAINT, (.10, .34, .40), 1, 14)
def shoes(s, c, p, g):
    bx(s, -.9, .9, 0, .34, 0, 1.6, shade(p['a'], .8)); hit(c, -.9, .9, 0, .36, 1.6)
    for i in range(6):
        for j in range(4): x, z = -.74+.296*i, .12+.36*j; bx(s, x-.13, x+.13, .335, .342, z-.02, z+.27, INKW); g.random() < .8 and [blob(s, (x+e*.05, .36, z+.04), (.038, .10, .045), CLOTH, q, .7, 8) for e, q in ((-1, REDD), (1, NAVYW))]
    T(s, 'ONE RED, ONE BLUE. THAT IS THE LAW', .075, 0, 1.68, INKW, .01)
def sp_pitch(r, i, j, p, g, A): mid(r, 13.6, 7.6, pitch, p, 13.6, 7.6, clear=.9, far=24) or mid(r, 11, 6, pitch, p, 11, 6, clear=.7, far=24); hang(r, 2.3, scoreboard, ('ENGINES', '3'), ('KITCHEN', '14'), 'THE KITCHEN HAS A LARGER GOALKEEPER', z=2.2); [changing.stand(r, 2.1, .5, f'Benchrow{q % 2}', benchrow, q % 2) for q in range(4)]; wall(r, 1.5, .5, changing.pc_ball, p, g); return 'LOW ROOF LEAGUE', 'NO HIGH BALLS. ASK THE LAMP'
def sp_pong(r, i, j, p, g, A):
    wall(r, 4.1, 2.0, climbwall, g); n = 0
    while n < 4 and island_at(r, 4.6, 2.3, f'Pong{n % 2}', pong, n % 2, clear=.6): n += 1
    [changing.stand(r, 2.1, .5, f'Benchrow{q % 2}', benchrow, q % 2) for q in range(3)]; wall(r, 1.5, .5, changing.pc_ball, p, g); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('PING PONG', 'CHAMPION: THE COOK', 'RUNNER UP: THE NET'), z)); return 'PING, PONG AND UP', 'THE WALL HAS NEVER LOST'
def lanes(r, p, L, n):
    e = max(r.edges, key=lambda e: e['L']); d = next(e for e in r.edges if e['door']); o = d['a']+d['t']*d['L']/2-V((r.poly.centroid.x, r.poly.centroid.y)); a = math.pi if o.dot(e['t']) > 0 else 0.       # the players' end is at the door
    def fn(s, c): put(type('R', (), dict(s=s, c=c, z=0.)), M.Rotation(a, 4, 'Z'), bowling, p, L, n)
    return fn
def sp_bowl(r, i, j, p, g, A): mid(r, 14.5, 4.55, lanes(r, p, 14.5, 3), clear=1.0, far=24) or mid(r, 13, 3.1, lanes(r, p, 13, 2), clear=.7, far=24); wall(r, 1.9, .5, shoes, p, g); cosy(r, j % 4, p, 1, A); hang(r, 2.3, scoreboard, ('MARCO', '41'), ('GUTTER', '259'), 'LANE 2: SEVEN-TEN SPLIT. GOOD LUCK', z=2.2); return 'COSMIC BOWLING', 'THE BALL COMES BACK. USUALLY'
# ================================================================== MUSIC
def standm(s, x, y, a, g): s.mat(s.M @ M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); cyl(s, (0, 0, .02), (0, 0, 1.0), .012, None, 6, PAINT, INKW); [cyl(s, (0, 0, .25), (.24*math.cos(q), .24*math.sin(q), 0), .009, None, 5, PAINT, INKW) for q in (0, 2.09, 4.19)]; s.face([(-.24, .06, 1.0), (.24, .06, 1.0), (.24, .20, 1.32), (-.24, .20, 1.32)], PAINT, INKW); s.face([(-.24, .06, .998), (-.24, .20, 1.318), (.24, .20, 1.318), (.24, .06, .998)], PAINT, INKW); s.face([(-.20, .054, 1.01), (.20, .054, 1.01), (.20, .185, 1.31), (-.20, .185, 1.31)], PAINT, PAPERW); s.mat(M())
def cello(s, x, y, a, k, c):
    s.mat(M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z') @ M.Rotation(-.22, 4, 'X') @ M.Scale(k, 4)); F = [(.21*math.cos(t)*(1-.28*math.exp(-((math.sin(t)*.38+.0)/.09)**2)) if math.sin(t) < .5 else .17*math.cos(t), .52+.38*math.sin(t)) for t in [2*math.pi*i/28 for i in range(28)]]; lounge.extrude(s, [(u, .05, v) for u, v in F], V((0, .12, 0)), PAINT, c); bx(s, -.022, .022, .02, .06, .55, 1.32, INKW); blob(s, (0, .05, 1.36), (.03, .04, .05), PAINT, c, 1, 8); [cyl(s, (q*.01, .015, .25), (q*.006, .015, 1.32), .0015, None, 3, MECH, CHROME, False) for q in (-1.5, -.5, .5, 1.5)]; bx(s, -.05, .05, .012, .05, .40, .44, PALEW); cyl(s, (0, .1, 0), (0, .1, .16), .008, None, 6, MECH, CHROME); s.mat(M())
def orchestra(s, c, p, g):
    """13 chairs in two arcs with music stands, conductor at -y"""
    bx(s, -.55, .55, -2.5, -1.6, 0, .18, OAKW, PAINT, .01); hit(c, -.55, .55, -2.5, -1.6, .18); gym.tube(s, [(-.5, -2.45, .18), (-.5, -2.45, 1.1), (.5, -2.45, 1.1), (.5, -2.45, .18)], .018, BRASSW, 8); standm(s, 0, -1.55, 0, g); hit(c, -.5, .5, -2.5, -2.4, 1.1)
    for n, R_ in ((5, 1.9), (8, 3.2)):
        for k in range(n):
            a = math.pi*(.12+.76*k/(n-1)); x, y = R_*math.cos(a), -2.0+R_*math.sin(a)*1.02; t = a-math.pi/2; chair(s, x, y, t+math.pi, p['b'], INKW); hit(c, x-.24, x+.24, y-.24, y+.24, .46); standm(s, x-.62*math.cos(a), y-.62*math.sin(a), t, g)
            if (k+n) % 3 == 0: cello(s, x+.42*math.sin(a), y-.42*math.cos(a), t, (1., .62)[k % 2], ((.44, .16, .05), (.52, .24, .08))[k % 2])
    for x in (-.95, 0., .95): lathe(s, (x, 1.95, .25), [(.05, 0), (.28, .12), (.36, .35), (.37, .52), (0, .53)], 20, MECH, (.62, .28, .10)); cyl(s, (x, 1.95, .77), (x, 1.95, .785), .37, None, 20, PAINT, PAPERW); [cyl(s, (x+.3*math.cos(q), 1.95+.3*math.sin(q), 0), (x+.33*math.cos(q), 1.95+.33*math.sin(q), .7), .012, None, 5, PAINT, INKW) for q in (.5, 2.6, 4.7)]; hit(c, x-.36, x+.36, 1.6, 2.3, .8)
def drums(s, c, p):
    """drum kit on its carpet"""
    hit(c, -.9, .9, .2, 1.5, .9); cyl(s, (0, 1.05, .30), (0, 1.45, .30), .29, None, 26, PAINT, p['a']); cyl(s, (0, 1.45, .30), (0, 1.455, .30), .275, None, 26, PAINT, PAPERW); T(s, 'THE GRAVITONS', .062, 0, .32, INKW, 1.458); T(s, 'WE ATTRACT', .045, 0, .22, REDD, 1.458)
    for x, y, z, r, h in ((-.24, 1.15, .72, .15, .16), (.24, 1.15, .72, .15, .16), (.62, .75, .25, .20, .36), (-.52, .70, .58, .18, .12)): cyl(s, (x, y, z), (x, y, z+h), r, None, 20, PAINT, p['a']); cyl(s, (x, y, z+h), (x, y, z+h+.006), r-.01, None, 20, PAINT, PAPERW); cyl(s, (x, y, 0), (x, y, z), .014, None, 6, MECH, CHROME)
    for x, y, z, r in ((-.75, 1.15, 1.12, .21), (.72, 1.20, 1.18, .24), (-.85, .62, .82, .17)): cyl(s, (x, y, 0), (x, y, z), .011, None, 6, MECH, CHROME); cyl(s, (x, y, z), (x, y, z+.025), r, .02, 22, MECH, BRASSW)
    cyl(s, (0, .30, 0), (0, .30, .46), .03, None, 8, MECH, CHROME); cyl(s, (0, .30, .46), (0, .30, .53), .17, None, 16, CLOTH, INKW); [cyl(s, (-.52+.06*k, .60, .715), (-.40+.06*k, .95, .725), .007, None, 5, PAINT, PALEW) for k in (0, 1)]
def amps(s, c, p):
    for k, x in enumerate((-.6, .15)): bx(s, x-.33, x+.33, .05, .42, 0, .78, INKW, PAINT, .02); quad_(s, x-.28, x+.28, .06, .60, .423, (.20, .18, .15), CLOTH); [cyl(s, (x-.22+.09*q, .42, .69), (x-.22+.09*q, .445, .69), .016, None, 8, PAINT, PAPERW) for q in range(6)]; quad_(s, x-.3, x+.3, .635, .645, .424, BRASSW); hit(c, x-.33, x+.33, .05, .42, .78)
    for x, q in ((.72, REDD), (-1.05, (.12, .34, .40))): F = [(-.16, .30), (.16, .30), (.18, .46), (.11, .56), (.15, .70), (.06, .76), (-.06, .74), (-.15, .70), (-.10, .56), (-.18, .46)]; lounge.extrude(s, [(x+a, .22, b) for a, b in F], V((0, .045, 0)), PAINT, q); bx(s, x-.022, x+.022, .27, .29, .60, 1.18, DARKW); bx(s, x-.04, x+.04, .25, .28, 1.18, 1.32, q); [cyl(s, (x+.006*w, .30, .42), (x+.005*w, .295, 1.2), .0012, None, 3, MECH, CHROME, False) for w in (-2, -1, 0, 1, 2)]; cyl(s, (x, .12, 0), (x, .20, .5), .012, None, 6, PAINT, INKW); bx(s, x-.14, x+.14, .1, .32, .26, .29, INKW)
def mike(s, c): cyl(s, (0, 0, 0), (0, 0, .02), .15, None, 16, PAINT, INKW); cyl(s, (0, 0, .02), (0, 0, 1.45), .011, None, 7, MECH, CHROME); cyl(s, (0, .0, 1.45), (0, .13, 1.52), .016, .022, 9, PAINT, INKW); blob(s, (0, .15, 1.53), (.03, .035, .03), MECH, CHROME, 1, 9)
def mu_orch(r, i, j, p, g, A): mid(r, 7.2, 5.2, orchestra, p, g, clear=.9, far=24); wall(r, 1.75, 1.5, use(lounge.piano, at(4.98, -WY))); wall(r, 1.5, .55, changing.pc_band, p, g); books(r, j % 4, 2); [hang(r, .7, picture, f'{r.id}m{q}', z=1.72) for q in range(4)]; A > 250 and [island_at(r, 2.6, 1.6, f'Audience_{j % 4}', commons.audience, j % 4, clear=.75) for _ in range(5)]; return 'PERIHELION PHILHARMONIC', 'WE KNOW NINE NOTES AND ARE NOT AFRAID'
def mu_band(r, i, j, p, g, A):
    wall(r, 2.0, 1.6, drums, p); [wall(r, 2.2, .5, amps, p) for _ in range(2)]; [mid(r, .5, .5, mike, clear=.9, far=24) for _ in range(2)]; wall(r, 1.75, 1.5, use(lounge.piano, at(4.98, -WY))); wall(r, 1.1, .75, use(lounge.jukebox, at(-1.62, -WY))); n = 0
    while n < 3 and island_at(r, 2.6, 1.6, f'Audience_{j % 4}', commons.audience, j % 4, clear=.75): n += 1
    cosy(r, j % 4, p, 1, A); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('SET LIST', '1. LOUD ONE', '2. LOUD ONE AGAIN', '3. APOLOGY'), z)); return 'THE GRAVITONS', 'THIS ROOM IS SOUND PROOF. WE CHECKED'
# ================================================================== MUSTER, QUARANTINE, MARKET
def pew(s, c, g, v):
    """bench for five, looking at -y"""
    q = SPAL[v % 3]; bx(s, -1.3, 1.3, -.22, .20, .40, .45, q['a'], PAINT, .015); bx(s, -1.3, 1.3, .20, .25, .52, .86, q['a'], PAINT, .015); [bx(s, x-.03, x+.03, -.18, .24, 0, .40, GUN) or bx(s, x-.03, x+.03, .21, .245, .4, .55, GUN) for x in (-1.1, 0, 1.1)]; [quad_(s, x-.05, x+.05, .72, .82, .2515, PAPERW) or T(s, str(5*v+k+1), .07, x, .77, INKW, .253) for k, x in enumerate((-1.04, -.52, 0, .52, 1.04))]; hit(c, -1.3, 1.3, -.22, .25, .5)
def rollcall(s, c, p, i):
    board(s, c, 2.4, 1.2, (('MUSTER STATION A', '1. COME HERE', '2. STAND STILL', '3. COUNT. AGAIN. LOUDER'), ('MUSTER STATION B', 'NOT STATION A', 'STATION A IS NEXT DOOR', 'EVERYBODY DOES IT ONCE'))[i], 1.7); display(s, 'muster', (-1.95, .02, 1.75), RT, UPV, .9, .9, 0, .03); display(s, 'alarms', (1.95, .02, 1.75), RT, UPV, .9, .9, 0, .03)
    s.mat(M.Translation((.9, .85, 0))); bx(s, -.35, .35, -.2, .2, 0, 1.0, p['a'], PAINT, .01); bx(s, -.4, .4, -.26, .24, 1.0, 1.04, GUN); lathe(s, (.12, 0, 1.04), [(.12, 0), (.115, .02), (.05, .16), (.03, .26), (0, .26)], 14, PAINT, REDD); sheets(s, -.18, 0, 1.04, 2, random.Random(i)); s.mat(M()); hit(c, .5, 1.3, .6, 1.1, 1.05)
def mu_hall(r, i, j, p, g, A): e = wall(r, 5.2, 1.2, rollcall, p, i); e and rows_of(r, 'Pew_', pew, 0, 2.7, .55, 3.7, 1.25, 16, e); [wall(r, 1.5, .5, changing.pc_space, p, g) for _ in range(3)]; wall(r, 1.5, .5, changing.pc_fire, p, g); return (('MUSTER HALL A', 'ALARM? HERE. FAST. WITH SHOES'), ('MUSTER HALL B', 'BRING NOTHING BUT EVERYBODY'))[i]
def tent(s, c, g, v):
    """isolation bed under a clear hood"""
    q = SPAL[v % 3]; bx(s, -1.0, 1.0, -.45, .45, .30, .40, OFF, PAINT, .02); [cyl(s, (x, y, 0), (x, y, .3), .025, None, 8, MECH, CHROME) for x in (-.9, .9) for y in (-.36, .36)]; bx(s, -.98, .98, -.42, .42, .40, .55, PAPERW, CLOTH, .04); bx(s, -.35, .99, -.44, .44, .52, .585, q['a'], CLOTH, .02); blob(s, (-.72, 0, .59), (.17, .30, .07), CLOTH, OFF, .75, 14); hit(c, -1.05, 1.05, -.5, .5, .6)
    A_ = [math.pi*k/8 for k in range(9)]; P = lambda x, a: V((x, -.55*math.cos(a), .42+1.35*math.sin(a)**.8 if 0 < math.sin(a) else .42)); [gym.tube(s, [P(x, a) for a in A_], .016, CHROME, 6, MECH) for x in (-1.05, 0, 1.05)]; [s.face([P(-1.05, a), P(1.05, a), P(1.05, b), P(-1.05, b)][::e], GLASS) for a, b in zip(A_, A_[1:]) for e in (-1, 1)]
    if v % 2 == 0: blob(s, (-.70, 0, .68), (.10, .10, .09), CLOTH, (.40, .24, .12), 1, 10); [blob(s, (-.76, e*.08, .75), (.03, .035, .03), CLOTH, (.40, .24, .12), 1, 7) for e in (-1, 1)]; [blob(s, (-.77, e*.035, .72), (.01,)*3, PAINT, INKW, 1, 5) for e in (-1, 1)]
def monitor(s, c, p, k): bx(s, -.45, .45, .05, .55, .72, .76, OFF, PAINT, .01); [bx(s, e*.4-.02, e*.4+.02, .1, .5, 0, .72, CHROME) for e in (-1, 1)]; hit(c, -.45, .45, .05, .55, .8); display(s, ('vitals', 'body')[k % 2], (0, .06, 1.35), RT, UPV, .8, .8, 0, .03); sheets(s, .1, .3, .76, 2, random.Random(k)); cyl(s, (-.3, .3, .76), (-.3, .3, .86), .035, None, 10, PAINT, p['b'])
def hatchway(s, c, p): bx(s, -.6, .6, 0, .14, .75, 1.65, CHROME, MECH, .02); bx(s, -.48, .48, .14, .15, .86, 1.52, (.03, .05, .06)); bx(s, -.65, .65, .10, .42, .74, .78, CHROME, MECH, .005); hit(c, -.65, .65, 0, .42, .8); [cyl(s, (x, .28, .78), (x, .28, .80), .11, None, 18, PAINT, OFF) or blob(s, (x, .28, .82), (.07, .07, .035), PAINT, q, 1, 10) for x, q in ((-.3, (.70, .44, .08)), (.2, (.28, .12, .05)))]; T(s, 'FOOD COMES IN. NOTHING GOES OUT', .06, 0, 1.76, INKW, .004)
def qu_room(r, i, j, p, g, A):
    n = 0; back(r, 2.4, 1.3, f'Tent{0}', tent, 0)
    while n < 5 and island_at(r, 2.2, 1.2, f'Tent{n % 2}', tent, n % 2, clear=.9): n += 1
    wall(r, 1.4, .5, hatchway, p); [wall(r, 1.0, .6, monitor, p, q) for q in range(2)]; wall(r, 1.65, .55, wash.basins, 2, dict(p, k=(.70, .71, .68)), r.id); wall(r, 1.5, .5, changing.pc_space, p, g); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, (('DAY 9 OF 10', 'NOBODY IS SICK', 'EVERYBODY IS BORED'), ('LANDING PARTY 3', 'BROUGHT HOME: ROCKS, 11', 'COUGHS, 1. ONE ROCK MOVED'))[i], z)); return (('QUARANTINE EAST', 'PLEASE WAVE. DO NOT HUG'), ('QUARANTINE WEST', 'TEN DAYS IS NOTHING. ASK A STAR'))[i]
GOODS = (('GREENS', (.16, .40, .12)), ('SOCKS', (.62, .14, .10)), ('SWEETS', (.70, .28, .46)), ('USEFUL JUNK', (.12, .28, .44)))
AWN = 47; MATS[AWN] = mk('AwningGlow', None, (.62, .58, .50), .95, 0, (1, .88, .68), .42)      # white stripes from below: the lamps shine through the cloth
def stall(s, c, g, v):
    """market stall with a striped roof, open to +y"""
    t, q = GOODS[v]; [bx(s, x-.03, x+.03, y-.03, y+.03, 0, h, PALEW) for x in (-1.05, 1.05) for y, h in ((-.55, 2.35), (.55, 2.05))]; n = 10
    for k in range(n): a, b = -1.2+2.4*k/n, -1.2+2.4*(k+1)/n; F = [(a, .80, 2.0), (b, .80, 2.0), (b, -.65, 2.42), (a, -.65, 2.42)]; h = q if k % 2 else PAPERW; s.face(F[::-1], CLOTH, h); s.face([(x, y, z-.004) for x, y, z in F], AWN if k % 2 == 0 else CLOTH, shade(h, 1.7)); s.face([(b, .80, 2.0), (a, .80, 2.0), (a, .80, 1.84), ((a+b)/2, .80, 1.78), (b, .80, 1.84)][::-1], CLOTH, h); s.face([(b, .797, 2.0), (a, .797, 2.0), (a, .797, 1.84), ((a+b)/2, .797, 1.78), (b, .797, 1.84)], CLOTH, h)
    cyl(s, (-1.05, .55, 2.02), (1.05, .55, 2.02), .012, None, 6, PAINT, INKW); [cyl(s, (x, .55, 2.01), (x, .55, 1.95), .018, None, 8, PAINT, INKW) or blob(s, (x, .55, 1.92), (.035, .035, .04), BAY, OFF, 1, 8) for x in (-.75, -.25, .25, .75)]
    bx(s, -1.1, 1.1, -.45, .50, .74, .80, PALEW, PAINT, .01); bx(s, -1.1, 1.1, .46, .50, .1, .74, q); T(s, t, fitted(t, .24, 1.9), 0, .44, PAPERW, .503); hit(c, -1.1, 1.1, -.58, .58, .9)
    for i in range(4):
        x = -.80+.53*i; s.mat(M.Translation((x, 0, .80)) @ M.Rotation(-.18, 4, 'X')); bx(s, -.24, .24, -.36, .40, .06, .09, OAKW); [bx(s, e*.235-.012, e*.235+.012, -.36, .40, .06, .20, OAKW) for e in (-1, 1)]; bx(s, -.24, .24, .385, .40, .06, .20, OAKW)
        for a in range(4):
            for b in range(6):
                o = (-.17+.113*a+g.uniform(-.01, .01), -.30+.125*b, .13); K = (((.62, .08, .05), (.20, .42, .10), (.80, .50, .06), (.40, .10, .28))[i], g.choice(SPINES), g.choice(((.80, .20, .30), (.84, .66, .10), (.20, .56, .54))), g.choice((GUN, CHROME, BRASSW)))[v]
                if v == 1: blob(s, o, (.045, .055, .03), CLOTH, K, .7, 7)
                elif v == 3: (cyl(s, o, (o[0], o[1], o[2]+.05), g.uniform(.02, .05), None, 8, MECH, K) if (a+b) % 2 else box(s, o, (.06, .07, .05), MECH, K))
                else: blob(s, o, (.05,)*3 if v == 0 else (.032, .032, .028), PAINT, K, 1, 8)
        s.mat(M())
    lathe(s, (.95, .30, .80), [(.09, 0), (.09, .02), (.02, .05), (.02, .16), (.10, .19), (.12, .22), (0, .2)], 14, MECH, BRASSW)
def ma_market(r, i, j, p, g, A):
    n = 0
    while n < 7 and island_at(r, 2.45, 1.5, f'Stall{n % 4}', stall, n % 4, clear=.95 if n < 4 else .8): n += 1
    changing.stand(r, 1.7, .52, 'Coffee_0', coffee, 0); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('PRICES', 'SOCK: 1 PUDDING', 'PAIR: 3 PUDDINGS', 'PUDDING: NOT FOR SALE'), z)); hang(r, 2.3, commons.headline, 'MARKET DAY', 'IS TODAY. IS EVERY DAY') if False else None; return 'THE MARKET', 'WE SELL EVERYTHING EXCEPT THE CAT'
# ================================================================== LOOKOUTS
def bino(s, c, p):
    """big field glasses on a stand"""
    [cyl(s, (0, 0, 1.05), (.36*math.cos(a), .36*math.sin(a), 0), .022, .018, 7, PAINT, PALEW) for a in (.52, 2.62, 4.71)]; cyl(s, (0, 0, 1.0), (0, 0, 1.28), .035, None, 9, MECH, CHROME); [cyl(s, (e*.09, .30, 1.36), (e*.09, -.10, 1.34), .085, .06, 14, PAINT, p['a']) or cyl(s, (e*.09, -.10, 1.34), (e*.09, -.26, 1.33), .04, .035, 12, PAINT, INKW) or cyl(s, (e*.09, -.26, 1.33), (e*.09, -.30, 1.33), .045, None, 12, PAINT, INKW) for e in (-1, 1)]; bx(s, -.09, .09, -.05, .12, 1.30, 1.34, INKW); hit(c, -.3, .3, -.3, .3, 1.4)
def watchlog(s, c, p, i):
    L = (('SEEN TODAY', 'STARS: MANY', 'SHIPS: NONE', 'REFLECTION OF OWN FACE: 14'), ('WATCH RULES', 'LOOK OUT', 'STAY AWAKE', 'WAVING IS ALLOWED'), ('MISSING', 'ONE MOON, GREY, ROUND', 'LAST SEEN: TUESDAY'))[i]; board(s, c, 1.3, .85, L, 1.65); bx(s, -.65, .65, .02, .50, .72, .76, p['wood'], PAINT, .008); [bx(s, e*.58-.025, e*.58+.025, .06, .46, 0, .72, GUN) for e in (-1, 1)]; hit(c, -.65, .65, 0, .5, .76); lounge.book(s, -.15, .26, .765, .1, REDD); cabin.mug(s, .30, .30, .76, p['b']); lamp(s, .5, .2, .76, .40, p['a'], GUN, .10)
def lk_room(r, i, j, p, g, A): wall(r, 1.75, 1.3, use(lounge.telescope, at(.4, 3.1, math.pi)), windows=True) if i % 2 == 0 else wall(r, .9, .9, lambda s, c: (s.mat(M.Translation((0, .5, 0))), bino(s, c, p), s.mat(M())), windows=True); mid(r, .8, .8, bino, p, clear=.7, far=20) if i % 2 else mid(r, 1.4, 1.4, commons.bigglobe, i % 4, clear=.75, far=20); wall(r, 1.4, .6, watchlog, p, i % 3); wall(r, .7, .7, lambda s, c: (s.mat(M.Translation((0, .36, 0))), bean(s, 0, 0, p['b']) if False else blob(s, (0, 0, .24), (.38, .38, .26), CLOTH, p['b'], .9, 14), s.mat(M()), hit(c, -.3, .3, .05, .65, .45))); hang(r, 2.4, chart, i); return (('LOOKOUT 1', 'SOMETHING IS ALWAYS OUT THERE'), ('LOOKOUT 2', 'LOOKOUT 1 SAW IT FIRST'), ('LOOKOUT 3', 'STARE BACK'), ('LOOKOUT 4', 'IF IT BLINKS, TELL SOMEBODY'), ('LOOKOUT 5', 'NOTHING TO SEE. IT IS LOVELY'), ('LOOKOUT 6', 'LAND HO! NO. SORRY'))[i]
# ================================================================== PILOTS
def messtable(s, c, g, v):
    bx(s, -.9, .9, -.38, .38, .71, .75, OAKW, PAINT, .01); [cyl(s, (x, 0, 0), (x, 0, .71), .045, None, 10, MECH, CHROME) or bx(s, x-.05, x+.05, -.3, .3, 0, .03, GUN) for x in (-.6, .6)]; hit(c, -.9, .9, -.38, .38, .75); [chair(s, x, e*.66, 0 if e < 0 else math.pi, (REDD, NAVYW)[v], GUN) for x in (-.45, .45) for e in (-1, 1)]; [hit(c, -.7, .7, min(e*.44, e*.88), max(e*.44, e*.88), .46) for e in (-1, 1)]
    [cyl(s, (x, y, .75), (x, y, .765), .12, None, 18, PAINT, OFF) or blob(s, (x, y, .78), (.07, .06, .03), CLOTH, q, .9, 9) for x, y, q in ((-.45, -.18, (.62, .40, .16)), (.45, .18, (.30, .42, .12)))]; cabin.mug(s, -.2, .15, .75, OFF); cabin.mug(s, .2, -.15, .75, REDD); cyl(s, (0, 0, .75), (0, 0, .90), .03, .02, 9, PAINT, REDD)
def counter(s, c, p):
    bx(s, -1.5, 1.5, .02, .65, 0, .92, p['a'], PAINT, .01); bx(s, -1.53, 1.53, 0, .69, .92, .96, CHROME, MECH, .005); hit(c, -1.5, 1.5, 0, .68, .96); [quad_(s, -1.45+.6*k, -.93+.6*k, .08, .86, .653, shade(p['a'], 1.25)) for k in range(5)]
    [bx(s, -1.3+.5*k, -.9+.5*k, .16, .56, .955, .975, INKW) or [blob(s, (-1.2+.5*k+.1*(q % 3), .27+.18*(q//3), 1.0), (.045, .06, .035), CLOTH, h, .9, 8) for q in range(6)] for k, h in enumerate(((.66, .42, .16), (.52, .20, .08), (.76, .60, .30)))]; cyl(s, (.55, .35, .96), (.55, .35, 1.32), .16, None, 20, MECH, CHROME); cyl(s, (.55, .51, 1.04), (.55, .57, 1.04), .015, None, 7, PAINT, INKW); [cyl(s, (.95+.12*(k % 3), .25+.13*(k//3), .96), (.95+.12*(k % 3), .25+.13*(k//3), 1.05), .04, .045, 10, PAINT, OFF) for k in range(9)]; display(s, 'menu', (0, .02, 1.75), RT, UPV, 1.0, 1.0, 0, .03); T(s, 'EAT BEFORE YOU FLY. NOT DURING', .07, 0, 2.42, INKW, .01)
def simpod(s, c, p, g):
    """cockpit on six legs, 2.4 x 3 m, nose to +y"""
    [cyl(s, (.95*math.cos(a), .85*math.sin(a), 0), (.70*math.cos(a+.45), .62*math.sin(a+.45), .62), .05, None, 9, MECH, CHROME) or cyl(s, (.95*math.cos(a), .85*math.sin(a), 0), (.95*math.cos(a), .85*math.sin(a), .06), .12, None, 10, PAINT, GUN) for a in [math.pi*k/3 for k in range(6)]]; bx(s, -.75, .75, -.95, .95, .62, .70, GUN, HULL, .02); hit(c, -.95, .95, -1.2, 1.35, 2.0)
    X = [(-1.15, .30, .75), (-.8, .62, 1.05), (.2, .66, 1.1), (.75, .55, .85), (1.3, .22, .35)]; n = 12; Q = [[V((w*math.cos(2*math.pi*k/n), y, .72+h*(.42+.42*math.sin(2*math.pi*k/n)))) for k in range(n)] for y, w, h in X]
    for a, b in enumerate(zip(Q, Q[1:])):
        for k in range(n):
            f = [b[0][k], b[0][(k+1) % n], b[1][(k+1) % n], b[1][k]]
            if a in (1, 2) and 1 <= k <= 4: continue
            s.face(f[::-1], HULL if a else PAINT, OFF if (k+a) % 5 else p['b']); o = V((0, 0, 1.15)); s.face([V((q.x*.97, q.y, o.z+(q.z-o.z)*.97)) for q in f], PAINT, INKW)
    s.face(Q[0][::-1], PAINT, p['a']); s.face(Q[-1], PAINT, p['a']); bx(s, -.26, .26, -.55, -.05, .95, 1.12, REDD, CLOTH, .04); bx(s, -.26, .26, -.68, -.52, .95, 1.75, REDD, CLOTH, .05); display(s, 'sim', (0, .52, 1.32), (1, 0, 0), UPV, .62, .36, 0, .02); cyl(s, (0, .12, .95), (0, .16, 1.28), .02, None, 8, PAINT, INKW); blob(s, (0, .16, 1.31), (.03, .035, .05), PAINT, INKW, 1, 8); [bx(s, .72+.0, 1.02, -.5, -.1, z, z+.04, CHROME, MECH) for z in (.25, .5)]; [cyl(s, (.98, y, 0), (.80, y, .72), .015, None, 6, MECH, CHROME) for y in (-.5, -.1)]
def simdesk(s, c, p): bx(s, -.9, .9, .05, .70, .72, .76, p['wood'], PAINT, .008); [bx(s, e*.85-.02, e*.85+.02, .08, .66, 0, .72, GUN) for e in (-1, 1)]; hit(c, -.9, .9, .05, .7, .76); display(s, 'sim', (-.45, .10, 1.25), RT, UPV, .8, .5, 0, .03); display(s, 'radar', (.45, .10, 1.25), RT, UPV, .7, .7, 0, .03); [cyl(s, (x, .50, .76), (x, .50, .80), .035, None, 12, PAINT, q) or T(s, t, .03, x, .73, PAPERW, .705) for x, q, t in ((-.6, REDD, 'ENGINE FAILS'), (-.2, (.80, .56, .05), 'BIRDS'), (.2, NAVYW, 'MORE BIRDS'), (.6, LEAFG, 'BE NICE'))]; chair(s, 0, 1.0, math.pi, p['a'], GUN); hit(c, -.22, .22, .8, 1.2, .46)
def suitup(s, c, g, v):
    """open locker with a flight suit and helmet on a stand"""
    bx(s, -.45, .45, 0, .03, 0, 2.1, K_); [bx(s, e*.44-.015, e*.44+.015, 0, .55, 0, 2.1, (.42, .44, .44)) for e in (-1, 1)]; bx(s, -.45, .45, 0, .55, 2.08, 2.12, (.42, .44, .44)); bx(s, -.43, .43, .03, .55, 0, .10, GUN); hit(c, -.45, .45, 0, .58, 2.1); q = ((.62, .28, .06), (.20, .30, .24), (.46, .46, .42))[v]; eva.suit(s, 0, .28, .10, math.pi, q, ('IVY', 'BEAR', 'MARCO')[v], r=1.0); s.mat(M()); bx(s, -.3, .3, .54, .56, 2.0, 2.08, PAPERW); T(s, ('IVY', 'BEAR', 'MARCO')[v], .06, 0, 2.04, INKW, .562)
def tread(s, c, g, v):
    bx(s, -.38, .38, .15, 1.75, .06, .18, GUN, PAINT, .02); bx(s, -.27, .27, .20, 1.72, .18, .186, INKW, CLOTH); [cyl(s, (e*.34, .22, .15), (e*.34, .30, 1.25), .025, None, 8, MECH, CHROME) or cyl(s, (e*.34, .30, 1.1), (e*.34, .85, 1.0), .022, None, 8, PAINT, INKW) for e in (-1, 1)]; hit(c, -.4, .4, .15, 1.75, .2); hit(c, -.4, .4, .15, .35, 1.3); s.mat(M.Translation((0, .28, 1.32))); display(s, ('body', 'vitals')[v], (0, .02, 0), RT, UPV, .4, .4, 0, .02); s.mat(M())
def bells(s, c, p):
    bx(s, -.9, .9, .05, .50, .42, .46, GUN); bx(s, -.9, .9, .05, .50, .86, .90, GUN); [bx(s, e*.88-.03, e*.88+.03, .05, .5, 0, .95, GUN) for e in (-1, 1)]; hit(c, -.9, .9, .05, .5, .95)
    for k in range(6): x = -.72+.29*k; r = .06+.008*k; [cyl(s, (x, .28+e*.14, z+r), (x, .28+e*.07, z+r), r, None, 6, PAINT, (REDD, NAVYW, p['b'])[k % 3]) for e in (-1, 1) for z in (.46, .90)]; [cyl(s, (x, .2, z+r), (x, .36, z+r), .014, None, 6, MECH, CHROME) for z in (.46, .90)]
    for k in range(4): x = -.6+.4*k; blob(s, (x, .28, .12), (.10, .10, .10), PAINT, INKW, 1, 10); gym.ring(s, (x, .28, .24), V((1, 0, 0)), UPV, .06, .014, CHROME, 12, MECH)
def ymat_(s, c, g, v): q = ((.10, .30, .34), (.40, .14, .28))[v]; bx(s, -.9, .9, -.32, .32, 0, .014, q, CLOTH); cyl(s, (.98, -.3, .06), (.98, .3, .06), .055, None, 14, CLOTH, shade(q, 1.4)); blob(s, (-.4, .1, .20), (.19,)*3, PAINT, (REDD, NAVYW)[v], 1, 14) if v else None
def pi_mess(r, i, j, p, g, A):
    wall(r, 3.1, .75, counter, p); n = 0
    while n < 4 and island_at(r, 1.9, 1.9, f'Messt{n % 2}', messtable, n % 2, clear=.65): n += 1
    wall(r, 1.5, .5, changing.pc_pilot, p, g); [hang(r, .7, picture, f'{r.id}p{q}', z=1.72) for q in range(3)]; return 'PILOTS ONLY', 'AND THEIR FRIENDS. AND THE CAT'
def pi_sim(r, i, j, p, g, A): [mid(r, 2.1, 2.7, simpod, p, g, clear=.75, far=24) for _ in range(2)]; wall(r, 1.9, 1.3, simdesk, p); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('CRASHES TODAY', 'IVY 0', 'BEAR 2', 'MARCO: ASK FOR A BIGGER BOARD'), z)); return 'SIMULATOR', 'ALL CRASHES HERE ARE FREE'
def pi_suit(r, i, j, p, g, A): [changing.stand(r, .95, .62, f'Suitup{q % 3}', suitup, q % 3) for q in range(9)]; [island_at(r, 1.9, .5, f'Suitbench{q % 2}', lambda s, c, g, v: (s.mat(M.Translation((0, -.24, 0))), benchrow(s, c, g, v), s.mat(M())), q % 2, clear=.8) for q in range(2)]; wall(r, 1.5, .5, changing.pc_space, p, g); return 'SUIT UP', 'ZIP FIRST. THEN HERO'
def pi_fit(r, i, j, p, g, A): [changing.stand(r, .95, 1.85, f'Tread{q % 2}', tread, q % 2) for q in range(4)]; wall(r, 1.9, .55, bells, p); wall(r, 3.7, .26, __import__('clubs').mirror, 3.6); [island_at(r, 2.2, .8, f'Ymat{q % 2}', ymat_, q % 2, clear=.6) for q in range(4)]; return 'PILOTS KEEP FIT', 'THE COCKPIT IS NOT GETTING WIDER'
for t, ks in {'Sports hall': (sp_pitch, sp_pong, sp_bowl), 'Music room': (mu_orch, mu_band), 'Muster hall': (mu_hall,), 'Quarantine room': (qu_room,), 'Market hall': (ma_market,), 'Lookout': (lk_room,), 'Pilot mess': (pi_mess,), 'Simulator room': (pi_sim,), 'Suit room': (pi_suit,), 'Fitness room': (pi_fit,)}.items():
    commons.KINDS[t] = ks; commons.LOOK[t] = (SPAL, None, 'singles')
commons.ROOMY += (sp_pitch, sp_pong, mu_orch); commons.BARE |= set(commons.LOOK)-{'Winter garden', 'Club room', 'Music room'}
