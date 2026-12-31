"""Winter gardens (20): five kinds, four of each: jungle, desert, pond, orchard and flowers. The rooms themselves are laid out by commons.py, with a seat under every window; this file has the plants and what the gardeners left lying about."""
from commons import *
import commons, stores
STONEW = (.42, .41, .37); SOIL = (.055, .035, .02); SANDY = (.66, .50, .28); TERRA = (.52, .22, .10); GREENS = ((.10, .30, .07), (.16, .38, .10), (.07, .24, .10), (.24, .40, .08))
GPAL = (dict(w=(.62, .68, .56), a=(.12, .30, .18), b=(.62, .30, .10), wood=PALEW), dict(w=(.70, .64, .50), a=(.44, .22, .08), b=(.14, .30, .28), wood=OAKW), dict(w=(.58, .66, .66), a=(.08, .24, .30), b=(.66, .50, .14), wood=PALEW), dict(w=(.68, .62, .60), a=(.38, .10, .18), b=(.24, .36, .14), wood=OAKW))
def blade(s, o, a, L, w, lean, c, nv=4):
    d = V((math.cos(a), math.sin(a), 0)); q = V((-d.y, d.x, 0)); o = V(o); surf(s, lambda u, v: o+d*L*lean*v*v*1.1+UPV*L*(v-.38*lean*v*v*1.3)+q*(u-.5)*w*math.sin(math.pi*min(1, v*.92+.08))+UPV*w*.16*abs(u-.5), 2, nv, CLOTH, c, True)
def tuft(s, o, L, w, n, c, g, lo=.3, hi=.9): [blade(s, o, i*2.4+g.uniform(-.3, .3), L*g.uniform(.6, 1.), w, g.uniform(lo, hi), shade(c, g.uniform(.7, 1.3))) for i in range(n)]
def banana(s, o, h, g):
    o = V(o); cyl(s, o, o+UPV*h, .06, .045, 9, CLOTH, (.30, .34, .12)); tuft(s, o+UPV*h, 1.1, .30, 8, GREENS[1], g, .5, 1.1)
def cactus(s, o, h, g, arms=True):
    o = V(o); r = h*.09+.03; c = shade((.12, .32, .14), g.uniform(.8, 1.2)); cyl(s, o, o+UPV*h, r, r*.95, 10, CLOTH, c); blob(s, o+UPV*h, (r*.95, r*.95, r), CLOTH, c, 1, 10)
    for e, z in ((-1, .45), (1, .62)) if arms else (): p = o+UPV*h*z; q = p+V((e*r*2.6, 0, 0)); cyl(s, p, q, r*.6, None, 8, CLOTH, c); blob(s, q, (r*.62,)*3, CLOTH, c, 1, 8); cyl(s, q, q+UPV*h*.25, r*.6, r*.55, 8, CLOTH, c); blob(s, q+UPV*h*.25, (r*.56,)*3, CLOTH, c, 1, 8)
    blob(s, o+UPV*(h+r*.9), (.035, .035, .025), CLOTH, g.choice(((.80, .22, .36), (.86, .66, .10))), 1, 7)
def barrelc(s, o, r, g):
    blob(s, V(o)+UPV*r*.7, (r, r, r*.8), CLOTH, (.18, .36, .14), 1, 12); [cyl(s, V(o)+V((r*math.cos(a)*.98, r*math.sin(a)*.98, r*.7)), V(o)+V((r*math.cos(a)*1.12, r*math.sin(a)*1.12, r*.75)), .004, .001, 4, PAINT, PAPERW, False) for a in [q*.63 for q in range(10)]]
def stone(s, o, r, g, c=STONEW): blob(s, V(o), (r*g.uniform(.8, 1.3), r*g.uniform(.7, 1.1), r*g.uniform(.5, .8)), PAINT, shade(c, g.uniform(.7, 1.1)), .8, 7)
def bloom(s, o, h, c, g):
    o = V(o); p = o+V((g.uniform(-.03, .03), g.uniform(-.03, .03), h)); cyl(s, o, p, .005, None, 4, CLOTH, GREENS[0], False); blade(s, o, g.uniform(0, 6), h*.7, .035, .4, GREENS[1], 2); cyl(s, p-UPV*.01, p+UPV*.055, .012, .034, 6, CLOTH, c, False); cyl(s, p+UPV*.055, p-UPV*.01, .032, .010, 6, CLOTH, shade(c, .7), False)
def bed(s, c, w, d, h, wood, top):
    [bx(s, -w/2, w/2, e*(d/2-.03)-.03, e*(d/2-.03)+.03, 0, h, shade(wood, .8), PAINT, .006) for e in (-1, 1)]; [bx(s, e*(w/2-.03)-.03, e*(w/2-.03)+.03, -d/2+.06, d/2-.06, 0, h, shade(wood, .7)) for e in (-1, 1)]; bx(s, -w/2+.05, w/2-.05, -d/2+.05, d/2-.05, 0, h-.05, top); hit(c, -w/2, w/2, -d/2, d/2, h)
# ================================================================== UNITS
def u_jungle(s, c, g, v):
    bed(s, c, 2.4, 1.2, .42, OAKW, SOIL); z = .37; banana(s, (-.6, 0, z), 1.0+.2*v, g); banana(s, (.75, .15, z), .7, g); [tuft(s, (x, y, z), L, .09, 9, GREENS[i % 4], g) for i, (x, y, L) in enumerate(((-.95, -.3, .5), (.1, .2, .7), (.2, -.35, .45), (1.0, -.3, .5), (-.2, .35, .5)))]; [stone(s, (g.uniform(-1, 1), g.uniform(-.45, .45), z), .07, g) for _ in range(6)]
    v == 0 and (blob(s, (-.6, .05, 1.62), (.05, .05, .09), CLOTH, (.70, .08, .05), 1, 10), blob(s, (-.6, .08, 1.74), (.04, .045, .04), CLOTH, (.70, .08, .05), 1, 9), cyl(s, (-.6, .115, 1.74), (-.6, .15, 1.72), .014, .003, 6, PAINT, (.8, .6, .1)), blade(s, (-.6, 0, 1.56), -1.57, .22, .05, 1.2, NAVYW, 3))
def u_desert(s, c, g, v):
    bed(s, c, 2.4, 1.2, .34, PALEW, SANDY); z = .29; cactus(s, (-.55, .05, z), 1.25-.3*v, g); cactus(s, (.65, .2, z), .7+.4*v, g, v == 1); [barrelc(s, (x, y, z), r, g) for x, y, r in ((.15, -.2, .20), (.95, -.25, .13), (-.95, -.25, .15))]; [stone(s, (g.uniform(-1.05, 1.05), g.uniform(-.45, .45), z), g.uniform(.04, .11), g, (.56, .36, .22)) for _ in range(9)]
    if v: o = V((.35, -.4, z+.07)); blob(s, o, (.085, .11, .07), PAINT, (.78, .74, .62), .9, 10); [blob(s, o+V((e*.035, -.095, .01)), (.02, .02, .018), PAINT, INKW, 1, 7) for e in (-1, 1)]; [cyl(s, o+V((e*.07, 0, .03)), o+V((e*.20, .02, .10)), .018, .004, 7, PAINT, (.70, .64, .50)) for e in (-1, 1)]
def u_orchard(s, c, g, v):
    """a citrus tree in a tub"""
    lathe(s, (0, 0, 0), [(.26, 0), (.36, .46), (.38, .48), (.34, .50), (.33, .44), (0, .44)], 16, PAINT, shade(TERRA, 1.1)); hit(c, -.3, .3, -.3, .3, 1.6); cyl(s, (0, 0, .44), (.03, .02, 1.45), .045, .035, 8, CLOTH, DARKW); f = ((.86, .40, .03), (.86, .70, .06))[v]
    for i in range(9): a = i*2.4; r = .30*math.sqrt(i/9); p = V((r*math.cos(a), r*math.sin(a), 1.75+.22*((i*5) % 7)/7)); blob(s, p, (.27, .27, .23), CLOTH, shade(GREENS[i % 3], g.uniform(.8, 1.2)), 1, 8)
    for i in range(16): a, b = i*2.4, g.uniform(-.7, .9); p = V((.49*math.cos(a)*math.cos(b), .49*math.sin(a)*math.cos(b), 1.84+(.30 if b > 0 else .20)*math.sin(b))); blob(s, p, (.042,)*3, PAINT, f, 1, 7)
def u_flowers(s, c, g, v):
    bed(s, c, 2.4, 1.0, .40, PALEW, SOIL); C = (((.76, .10, .08), (.86, .62, .08), (.80, .30, .44)), ((.46, .16, .52), (.84, .80, .70), (.82, .36, .06)))[v]
    for i in range(15):
        for j in range(5): bloom(s, (-1.06+.151*i+g.uniform(-.03, .03), -.36+.18*j, .35), g.uniform(.24, .38), C[i//5], g)
def u_picnic(s, c, g, v):
    """wooden table with two benches and lunch"""
    bx(s, -.9, .9, -.36, .36, .70, .75, PALEW, PAINT, .008); hit(c, -.9, .9, -.36, .36, .75)
    for e in (-1, 1): bx(s, -.9, .9, e*.68-.14, e*.68+.14, .41, .45, PALEW, PAINT, .008); hit(c, -.9, .9, e*.68-.14, e*.68+.14, .45); [cyl(s, (x, e*.70, 0), (x, e*.10, .70), .035, None, 7, PAINT, OAKW) for x in (-.65, .65)]; bx(s, e*.65-.03, e*.65+.03, -.75, .75, .36, .41, OAKW)
    bx(s, -.55, .55, -.37, .37, .751, .756, REDD, CLOTH); [bx(s, -.55+.22*i, -.44+.22*i, -.37, .37, .757, .7585, PAPERW, CLOTH) for i in range(5)]; blob(s, (-.25, .05, .80), (.13, .08, .06), CLOTH, (.62, .40, .16), .9, 10); cyl(s, (.2, 0, .757), (.2, 0, .84), .10, None, 16, PAINT, (.86, .70, .20)); [cabin.mug(s, x, y, .757, NAVYW) for x, y in ((.42, .2), (-.45, -.2))]
def lattice(s, c, g):
    """climbing frame on the wall, overgrown"""
    [bx(s, x-.012, x+.012, .02, .04, .1, 2.5, PALEW) for x in [-.9+.3*i for i in range(7)]]; [bx(s, -.92, .92, .035, .05, z-.012, z+.012, PALEW) for z in [.25+.32*i for i in range(8)]]
    for i in range(80): x = g.uniform(-.9, .9); z = .2+2.2*g.random()**1.2; blade(s, (x, .05, z), math.pi/2+g.uniform(-1.4, 1.4), g.uniform(.12, .2), .09, .9, shade(GREENS[i % 4], g.uniform(.7, 1.2)), 2)
    for i in range(14): x, z = g.uniform(-.85, .85), g.uniform(.6, 2.3); cyl(s, (x, .07, z), (x, .11, z), .012, .045, 7, CLOTH, (.70, .20, .46), False)
def pond(s, c, g, i):
    """pond in a stone ring, 3.6 x 2.6 m, with lilies, fish and a small bridge"""
    n = 40; q = lambda k, f, z: V((1.8*f*math.cos(2*math.pi*k/n), 1.3*f*math.sin(2*math.pi*k/n), z))
    for k in range(n): s.face([q(0, 0, .10), q(k, .84, .10), q(k+1, .84, .10)], PAINT, (.05, .16, .16)); s.face([q(k+1, .84, .10), q(k, .84, .10), q(k, .84, .40), q(k+1, .84, .40)], PAINT, (.14, .20, .18)); s.face([q(0, 0, .33), q(k, .85, .33), q(k+1, .85, .33)], WATER)
    for k in range(0, n, 2): p = q(k+.5, .93, .20); blob(s, p, (.17, .15, .24), PAINT, shade(STONEW, g.uniform(.7, 1.15)), .7, 8)
    c.face([q(k, 1.0, .42) for k in range(n)]); [c.face([q(k, 1., 0), q(k+1, 1., 0), q(k+1, 1., .42), q(k, 1., .42)]) for k in range(n)]
    for _ in range(9):
        a, r = g.uniform(0, 6.28), g.uniform(.3, .72); p = V((1.8*r*math.cos(a), 1.3*r*math.sin(a), .337)); R_ = g.uniform(.10, .17); b = g.uniform(0, 6); s.face([p]+[p+V((R_*math.cos(b+t*.55), R_*math.sin(b+t*.55), 0)) for t in range(11)], CLOTH, shade(GREENS[1], g.uniform(.7, 1.2)))
        if g.random() < .5: [cyl(s, p+UPV*.005, p+UPV*(.05+.02*j), .015, .055-.015*j, 8, CLOTH, ((.84, .50, .60), (.88, .80, .78))[j], False) for j in range(2)]
    for _ in range(7): a, r, b = g.uniform(0, 6.28), g.uniform(.1, .7), g.uniform(0, 6); p = V((1.8*r*math.cos(a), 1.3*r*math.sin(a), .325)); s.mat(M.Translation(p) @ M.Rotation(b, 4, 'Z')); k_ = g.choice(((.86, .30, .04), (.84, .80, .72), (.82, .56, .10))); blob(s, (0, 0, 0), (.12, .035, .03), PAINT, k_, 1, 9); s.face([(-.10, 0, .012), (-.18, .05, .012), (-.18, -.05, .012)], PAINT, k_); s.mat(M())
    wash.duck_(s, -.9, .3, .33, 1.3, 1.); wash.duck_(s, -.6, .5, .33, .7, 1.4); wash.duck_(s, -.45, .62, .33, .7, 1.5); [tuft(s, q(k, .82, .3), .8, .035, 10, GREENS[2], g, .1, .4) for k in (5, 17, 33)]
    [cyl(s, q(33, .8, .3)+V((.05*e, .03*e, 0)), q(33, .8, 1.0+.1*e)+V((.05*e, .03*e, 0)), .006, None, 5, CLOTH, GREENS[0]) or cyl(s, q(33, .8, .95+.1*e)+V((.05*e, .03*e, 0)), q(33, .8, 1.1+.1*e)+V((.05*e, .03*e, 0)), .02, None, 7, CLOTH, DARKW) for e in (-1, 0, 1)]
def swing(s, c, p):
    """bench swing under a frame"""
    for e in (-1, 1): [cyl(s, (e*.95, y, 0), (e*.95, .55, 2.05), .035, None, 8, PAINT, p['a']) for y in (.05, 1.05)]; [cyl(s, (e*.62, .42+.36*q, .48), (e*.62, .55, 2.05), .008, None, 5, PAINT, CHROME) for q in (0, 1)]; hit(c, e*.95-.05, e*.95+.05, .05, 1.05, 2.)
    cyl(s, (-1.0, .55, 2.05), (1., .55, 2.05), .04, None, 9, PAINT, p['a']); [bx(s, -.7, .7, .36+.12*i, .46+.12*i, .44, .47, PALEW) for i in range(4)]; [bx(s, -.7, .7, .30, .33, .55+.13*i, .64+.13*i, PALEW) for i in range(3)]; pillow(s, .4, .50, .47, 0, p['b'], .17, -.3); hit(c, -.7, .7, .3, .82, .47); cabin.cat(s, -.25, .58, .47)
def potting(s, c, p, g):
    """potting bench with pots, soil and tools"""
    bx(s, -.8, .8, .02, .60, .82, .87, PALEW, PAINT, .008); [bx(s, e*.74-.03, e*.74+.03, y-.03, y+.03, 0, .82, OAKW) for e in (-1, 1) for y in (.08, .54)]; bx(s, -.74, .74, .05, .57, .25, .28, OAKW); bx(s, -.8, .8, 0, .03, .87, 1.35, OAKW); hit(c, -.8, .8, 0, .6, .9)
    for i in range(7): x = -.62+.2*i; y = .18+.02*(i % 2); lathe(s, (x, y, .87), [(.05, 0), (.075, .12), (.082, .125), (.082, .145), (.065, .145), (0, .12)], 12, PAINT, TERRA); i % 3 != 1 and tuft(s, (x, y, .98), .22, .035, 7, GREENS[i % 4], g)
    [lathe(s, (.45, .32, .28+.05*i), [(.11, 0), (.15, .20), (.165, .21), (.165, .24), (.14, .24)], 12, PAINT, TERRA) for i in range(4)]; bx(s, -.6, -.1, .12, .50, .28, .62, (.40, .30, .16), CLOTH, .04); T(s, 'SOIL', .12, -.35, .47, PAPERW, .503); T(s, 'IMPORTED', .05, -.35, .36, PAPERW, .503); cyl(s, (.1, .42, .87), (.1, .42, 1.05), .07, .06, 14, PAINT, p['a']); cyl(s, (.17, .42, .90), (.33, .42, 1.06), .012, .02, 8, PAINT, p['a'])
# ================================================================== KINDS
def beds(r, fn, n, j, w=2.4, d=1.2, clear=.85):
    k = 0
    while k < n and island_at(r, w, d, f'{fn.__name__[2:]}{k % 2}', fn, k % 2, clear=clear): k += 1
    return k
def wall_beds(r, fn, n, w=2.42, d=1.2):
    """beds along the inner walls, never under glass"""
    for k in range(n):
        if not back(r, w, d, f'{fn.__name__[2:]}{k % 2}', fn, k % 2): return
def back(r, w, d, key, fn, v):
    for e in sorted(r.edges, key=lambda e: (e['door'], -e['L'])):
        for u in spots(e['L'], w):
            o = e['a']+e['t']*u+e['n']*(d/2+.02)
            if r.free(o, e['t'], e['n'], w, d, .03): unit(r, key, fn, v, o, e['t'], e['n']); return True
def wg_jungle(r, i, j, p, g, A): [wall(r, 1.95, .1, lattice, g) for _ in range(2)]; wall_beds(r, u_jungle, 2); beds(r, u_jungle, 3+int(A/45), j, clear=.75); return (('THE JUNGLE', 'IT HAS EATEN TWO CHAIRS'), ('RAIN FOREST', 'RAIN AT 7, 12 AND 19 H'), ('TOO MANY PLANTS', 'THERE IS NO SUCH THING'), ('THE THICKET', 'IF LOST, WAIT FOR THE GARDENER'))[i]
def wg_desert(r, i, j, p, g, A): wall_beds(r, u_desert, 2); beds(r, u_desert, 2+int(A/60), j); cosy(r, j, p, 1, A); return (('THE DESERT', 'WATERED EVERY LEAP YEAR'), ('DRY CORNER', 'HUGS AT YOUR OWN RISK'), ('PRICKLY COMPANY', 'THE ONE ON THE LEFT IS CALLED STEVE'), ('DUNE ROOM', 'NO WORMS. WE CHECKED'))[i]
def wg_pond(r, i, j, p, g, A): mid(r, 3.8, 2.8, pond, g, i, clear=.8, far=24) or beds(r, u_flowers, 2, j, 2.4, 1.0); wall(r, 1.95, .1, lattice, g); wall(r, 2.1, 1.15, swing, p); wall_beds(r, u_jungle, 1); return (('THE POND', 'THE DUCKS OUTRANK YOU'), ('LILY ROOM', 'FROGS SING AT EIGHT'), ('STILL WATER', 'UNTIL THE NEXT COURSE CHANGE'), ('KOI AND CO', 'THEY KNOW WHO FEEDS THEM'))[i]
def wg_orchard(r, i, j, p, g, A):
    n = 0; island_at(r, 1.85, 1.7, 'Picnic_0', u_picnic, 0)
    while n < 3+int(A/22) and island_at(r, .8, .8, f'orchard{(n+i) % 2}', u_orchard, (n+i) % 2, clear=.75): n += 1
    wall(r, 1.7, .62, potting, p, g); wall(r, 1.95, .1, lattice, g); return (('THE ORCHARD', 'APPLES FALL AT 1 G. MIND YOUR HEAD'), ('LEMON GROVE', 'LIFE GAVE US THESE'), ('ORANGE COURT', 'SCURVY: 0. CREW: 1,200'), ('FRUIT SALAD', 'SOME ASSEMBLY REQUIRED'))[i]
def wg_flowers(r, i, j, p, g, A): wall(r, 2.1, 1.15, swing, p); wall(r, 1.7, .62, potting, p, g); wall(r, .7, .6, crops.hive, g); beds(r, u_flowers, 2+int(A/45), j, 2.4, 1.0); return (('FLOWER ROOM', 'PLEASE DO NOT EAT THE TULIPS'), ('THE BORDER', 'NO PASSPORT NEEDED'), ('BUMBLE AND SONS', 'BEES AT WORK SINCE LAUNCH'), ('SPRING', 'ALL YEAR, BY ORDER'))[i]
def flags(r):
    """stone flags, moss between them"""
    g = random.Random(r.id); e = max(r.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; Q = [V(q)-e['a'] for q in r.poly.exterior.coords]; U, N = [q.dot(t) for q in Q], [q.dot(n) for q in Q]; W_, D = .92, .62; ok = lambda f: f if sum(a.x*b.y-b.x*a.y for a, b in zip(f, f[1:]+f[:1])) > 0 else f[::-1]
    for i in range(int(min(U)//W_)-1, int(max(U)//W_)+2):
        for j in range(int(min(N)//D), int(max(N)//D)+1):
            h = .46*(j % 2); q = Polygon([tuple(e['a']+t*(a*W_+h+f*.018)+n*(b*D+k*.018)) for a, b, f, k in ((i, j, 1, 1), (i+1, j, -1, 1), (i+1, j+1, -1, -1), (i, j+1, 1, -1))]).intersection(r.poly)
            if q.is_empty or q.geom_type != 'Polygon' or q.area < 1e-3: continue
            r.s.face(ok([V((*c, r.z)) for c in list(q.exterior.coords)[:-1]]), PAINT, shade(STONEW, g.uniform(.72, 1.0)))
    q = ok([V((*c, r.z-.004)) for c in list(r.poly.exterior.coords)[:-1]])
    for f in tessellate_polygon([q]): f = [q[i] for i in f]; r.s.face(f if (f[1]-f[0]).cross(f[2]-f[0]).z > 0 else f[::-1], CLOTH, (.09, .17, .06))
commons.KINDS['Winter garden'] = (wg_jungle, wg_desert, wg_pond, wg_orchard, wg_flowers); commons.ROOMY += (wg_pond,); commons.LOOK['Winter garden'] = (GPAL, flags, 'gardens')
