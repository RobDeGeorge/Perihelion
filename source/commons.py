"""Corner lounges (24) and reading rooms (20): the big rooms with a long row of windows. Eight kinds of lounge (films, pool, music, beach, arcade, wool, stars, cards), three of each, and five kinds of reading room (stacks, comics, newspapers, maps, poetry), four of each.
build_shells.py makes the walls and calls fit(room). Nothing taller than a window seat stands in front of a window. Seats, book cases, tables and sofa groups are modelled a few times and stand many times (crops.UNITS)."""
from snug import *
import snug, wash, crops, changing, lounge, gym
from wash import PINE, CHROME, WHITE_
from changing import unit
from hall_kit import lathe
PAL = (dict(w=(.70, .60, .46), a=(.08, .24, .26), b=(.66, .32, .07), wood=OAKW), dict(w=(.62, .64, .54), a=(.40, .12, .06), b=(.62, .44, .12), wood=DARKW), dict(w=(.58, .62, .66), a=(.09, .15, .32), b=(.64, .22, .10), wood=PALEW), dict(w=(.68, .56, .50), a=(.24, .08, .16), b=(.20, .38, .30), wood=OAKW))
PLACE = {}; FELTG = (.04, .24, .13)
def use(fn, m, *a):
    """a piece of the big lounge, moved to where this file wants it"""
    def f(s, c):
        p, q = proto('p'), proto('c'); fn(p, *([q]*(fn not in (lounge.darts,)))[:1], *a) if fn is not lounge.table_balls else fn(p, *a)
        for t, d in ((p, s), (q, c)): b, n = len(d.v), len(d.f); d.v += [m @ v for v in t.v]; d.f += [[b+i for i in g] for g in t.f]; d.m += t.m; d.c += t.c; d.s += t.s; d.uvs.update({n+i: u for i, u in t.uvs.items()})
    return f
at = lambda x, y, a=0.: M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z'); WY = lounge.WALL_Y
# ================================================================== UNITS
def seat(s, c, g, v):
    """window seat, 1.56 m, with drawers and cushions"""
    j, k = v; p = PAL[j]; w = 1.56; bx(s, -w/2, w/2, .05, .50, 0, .08, INKW); bx(s, -w/2, w/2, 0, .55, .08, .36, p['wood'], PAINT, .006); hit(c, -w/2, w/2, 0, .55, .46)
    for e in (-1, 1): bx(s, e*w/4-w/4+.01, e*w/4+w/4-.01, .02, .56, .36, .46, shade(p['a'], 1.25 if e == k else 1.), CLOTH, .03); bx(s, e*w/4-w/4+.03, e*w/4+w/4-.03, .55, .565, .12, .33, shade(p['wood'], 1.25), PAINT, .004); cyl(s, (e*w/4, .565, .23), (e*w/4, .585, .23), .016, None, 8, PAINT, BRASSW)
    pillow(s, k*.5, .16, .45, .2*k, p['b'], .19, -.3); k > 0 and lounge.book(s, -.3, .30, .465, .6, REDD); k < 0 and pillow(s, .05, .17, .45, -.2, CREAMS, .16, -.3)
def shelf(s, c, g, v): j, k, h = v; bookcase(s, c, 1.5, h, PAL[j]['wood'], f'com{j}{k}', .96)
def island(s, c, g, v):
    """low book case with two faces, 1.9 m long"""
    j, k = v; p = PAL[j]; h = 1.22
    for e in (0, 1):
        a, b = proto('a'), proto('b'); bookcase(a, b, 1.9, h, p['wood'], f'isl{j}{k}{e}', .92, False); m = M.Rotation(math.pi*e, 4, 'Z')
        for t, d in ((a, s), (b, c)): n, o = len(d.f), len(d.v); d.v += [m @ q for q in t.v]; d.f += [[o+i for i in f] for f in t.f]; d.m += t.m; d.c += t.c; d.s += t.s; d.uvs.update({n+i: u for i, u in t.uvs.items()})
    [stores.globe_, stores.cactus, stores.duck][k](s, .5, 0, h+.05, .4); lounge.book(s, -.4, 0, h+.05, .3, REDD); tower(s, -.75, 0, h+.05, .16, g)
def group(s, c, g, v):
    """two sofas face to face over a low table"""
    j, k = v; p = PAL[j]; sofa(s, c, 0, -1.05, 0, 2, p['a']); sofa(s, c, 0, 1.05, math.pi, 2, (p['a'], p['b'])[k]); pillow(s, -.5, -1.2, .45, .2, p['b'], .18, .3); pillow(s, .45, 1.2, .45, math.pi, CREAMS, .18, .3)
    bx(s, -.55, .55, -.28, .28, .34, .39, p['wood'], PAINT, .01); [bx(s, e*.47-.03, e*.47+.03, f*.20-.03, f*.20+.03, 0, .34, p['wood']) for e in (-1, 1) for f in (-1, 1)]; hit(c, -.55, .55, -.28, .28, .39); [cabin.mug(s, x, y, .39, q) for x, y, q in ((-.35, .1, REDD), (.38, -.12, NAVYW))]; lounge.book(s, .02, .02, .39, .7, LEAFG)
def table(s, c, g, v):
    """reading table with four chairs and two green lamps"""
    j, k = v; p = PAL[j]; bx(s, -1.0, 1.0, -.45, .45, .71, .75, p['wood'], PAINT, .008); bx(s, -.94, .94, -.39, .39, .749, .752, LEAFG); [bx(s, e*.9-.04, e*.9+.04, f*.36-.04, f*.36+.04, 0, .71, shade(p['wood'], .8)) for e in (-1, 1) for f in (-1, 1)]; hit(c, -1., 1., -.45, .45, .75)
    [chair(s, e*.48+g.uniform(-.06, .06), f*.68, (0 if f < 0 else math.pi)+g.uniform(-.25, .25), p['b'], shade(p['wood'], .8)) for e in (-1, 1) for f in (-1, 1)]; [hit(c, e*.48-.2, e*.48+.2, f*.68-.2, f*.68+.2, .47) for e in (-1, 1) for f in (-1, 1)]
    for e in (-1, 1): cyl(s, (e*.45, 0, .75), (e*.45, 0, .77), .09, None, 14, PAINT, BRASSW); cyl(s, (e*.45, 0, .77), (e*.45, 0, 1.08), .012, None, 8, PAINT, BRASSW); s.mat(M.Translation((e*.45, 0, 1.10)) @ M.Diagonal((1.7, 1, 1, 1))); lathe(s, (0, 0, 0), [(.10, -.03), (.085, .04), (0, .07)], 16, PAINT, (.04, .30, .16)); cyl(s, (0, 0, -.032), (0, 0, -.028), .09, None, 14, BAY, OFF); s.mat(M())
    tower(s, 0, .1, .752, .14+.1*k, g); sheets(s, -.7, -.2, .753, 3, g); lounge.book(s, .72, .2, .753, 2.6, REDD)
def cardtable(s, c, g, v):
    """round table with felt, a hand of cards, chips and four small chairs"""
    j, k = v; p = PAL[j]; cyl(s, (0, 0, 0), (0, 0, .04), .34, .30, 20, PAINT, BRASSW); cyl(s, (0, 0, .04), (0, 0, .70), .06, None, 12, PAINT, p['wood']); cyl(s, (0, 0, .70), (0, 0, .75), .62, None, 30, PAINT, p['wood']); cyl(s, (0, 0, .75), (0, 0, .753), .54, None, 30, CLOTH, FELTG); hit(c, -.5, .5, -.5, .5, .75)
    for i in range(4):
        a = math.pi/4+i*math.pi/2; d = V((math.cos(a), math.sin(a))); lounge.tub(s, c, *(d*.98), a+math.pi/2, p['a'] if i % 2 else p['b']); t = V((-d.y, d.x))
        for n in range(3+k): o = d*.40+t*(.045*(n-1.5)); r = V((*(t*.03), 0)); u = V((*(d*.045), 0)); z = V((o.x, o.y, .756+.001*n)); s.face([z-r-u, z+r-u, z+r+u, z-r+u][::1 if r.cross(u).z > 0 else -1], PAINT, (REDD, PAPERW)[(i+k) % 2])
        h = g.randrange(1, 6); q = d*.27+t*.12; [cyl(s, (q.x, q.y, .753+.008*n), (q.x, q.y, .760+.008*n), .02, None, 10, PAINT, (REDD, NAVYW, PAPERW)[(n+i) % 3]) for n in range(h)]
    [cyl(s, (.04*n-.08, .03*(-1)**n, .753), (.04*n-.08, .03*(-1)**n, .762+.01*(n % 3)), .02, None, 10, PAINT, (REDD, LEAFG, PAPERW, NAVYW)[n % 4]) for n in range(5)]
def coffee(s, c, g, v):
    """sideboard with a coffee machine, cups and biscuits"""
    p = PAL[v]; bx(s, -.8, .8, 0, .46, .06, .88, p['wood'], PAINT, .008); bx(s, -.76, .76, .03, .42, 0, .06, INKW); bx(s, -.82, .82, 0, .48, .88, .92, shade(p['wood'], .6)); [bx(s, x-.24, x+.24, .46, .472, .12, .82, shade(p['wood'], 1.25), PAINT, .004) or cyl(s, (x+.17, .472, .5), (x+.17, .49, .5), .015, None, 8, PAINT, BRASSW) for x in (-.52, 0, .52)]; hit(c, -.8, .8, 0, .47, .92)
    bx(s, -.62, -.18, .06, .40, .92, 1.36, CHROME, MECH, .02); bx(s, -.56, -.24, .398, .404, 1.18, 1.32, INKW); quad_(s, -.52, -.40, 1.23, 1.27, .406, OFF, GREEN); bx(s, -.52, -.28, .28, .42, .93, .95, INKW); cyl(s, (-.40, .36, 1.10), (-.40, .36, 1.17), .02, None, 8, PAINT, INKW); [cabin.mug(s, .02+.11*(i % 3), .14+.12*(i//3), .92, (REDD, PAPERW, NAVYW, (.70, .52, .10), LEAFG, PAPERW)[i]) for i in range(6)]
    cyl(s, (.55, .24, .92), (.55, .24, .94), .17, None, 20, PAINT, PAPERW); [blob(s, (.55+.09*math.cos(a), .24+.09*math.sin(a), .955), (.045, .045, .015), PAINT, (.52, .32, .13), 1, 8) for a in range(6)]; T(s, 'COFFEE: STRONG, STRONGER, ENGINEER', .042, 0, 1.52, INKW, .004)
def bigpot(s, c, g, v): s.mat(M.Translation((0, .36, 0)) @ M.Scale((2.2, 2.8, 2.5)[v], 4)); cabin.plant(s, 0, 0, 0, .55, g); s.mat(M()); hit(c, -.25, .25, .11, .61, .6)
# ================================================================== ONE OF A KIND
def cinema(s, c, name, col, rows):
    bx(s, -1.75, 1.75, 0, .05, .62, 2.62, INKW); display(s, name, (0, .05, 1.62), RT, UPV, 3.2, 1.6, 0, .05); bx(s, -1.6, 1.6, .02, .40, .12, .48, DARKW, PAINT, .01); hit(c, -1.6, 1.6, 0, .42, 2.6); [bx(s, e*1.45-.12, e*1.45+.12, .08, .36, .48, 1.0, INKW, PAINT, .01) or cyl(s, (e*1.45, .36, z), (e*1.45, .366, z), .08, None, 14, PAINT, GREY) for e in (-1, 1) for z in (.62, .84)]
    for i in range(rows): sofa(s, c, 0, 2.75+1.35*i, math.pi, 4, col); [pillow(s, x, 2.90+1.35*i, .45, math.pi, CREAMS, .18, .3) for x in ((-1.1, .4), (-.3, 1.2))[i % 2]]
    small_table(s, c, 0, 1.75, .30, .40, DARKW); lounge.bowl(s, 0, 1.75, .40, REDD, random.Random(3)); [blob(s, (random.Random(q).uniform(-1.2, 1.2), 2.15+.1*(q % 3), .012), (.016, .014, .012), CLOTH, (.80, .68, .38), 1, 5) for q in range(22)]
def arcade(s, c, n, p):
    M_ = (('COMET RUN', 'arcade', .70, False), ('DEEP MINER', 'arcade2', .70, False), ('ORBIT LEAGUE', 'match', 1.30, True)); W_ = [M_[i % 3][2]+.10 for i in range(n)]; x = -sum(W_)/2
    for i in range(n): t, k, w, big = M_[i % 3]; use(lounge.machine, at(x+W_[i]/2, -WY), 0., w, (p['b'], p['a'], shade(p['b'], .6))[i % 3], t, k, big)(s, c); x += W_[i]
def scarf(s, c, p):
    """the longest scarf on board, round and round the pegs"""
    P = [(-1.45+.29*i, 2.10 if i % 2 else 1.15) for i in range(11)]; [cyl(s, (x, 0, z), (x, .08, z), .02, None, 8, PAINT, PINE) for x, z in P]
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(P, P[1:])):
        for k in range(6): a, b = k/6, (k+1)/6; f = lambda t, e: V((x0+(x1-x0)*t+e*.085, .05+.012*math.sin(t*9+i), z0+(z1-z0)*t)); q = [f(a, 1), f(a, -1), f(b, -1), f(b, 1)]; n = (q[1]-q[0]).cross(q[2]-q[0]); s.face(q if n.y > 0 else q[::-1], CLOTH, (p['a'], p['b'], CREAMS, LEAFG)[(i+k) % 4])
    T(s, 'THE SCARF. 41 M. NOBODY KNOWS WHY', .075, 0, 2.32, INKW, .004)
def baskets(s, c, g):
    for x, r in ((-.45, .24), (.12, .20), (.55, .16)):
        lathe(s, (x, .30, 0), [(r*.8, 0), (r, r*1.2), (r*.94, r*1.2), (r*.8, .05)], 16, CLOTH, (.52, .36, .17)); hit(c, x-r, x+r, .3-r, .3+r, r*1.3)
        for i in range(5): a = i*1.3; q = shade(g.choice((REDD, NAVYW, (.70, .52, .10), LEAFG, (.62, .26, .36), PAPERW)), 1.2); o = V((x+r*.5*math.cos(a), .30+r*.5*math.sin(a), r*1.2+.03*(i % 2))); blob(s, o, (.085,)*3, CLOTH, q, 1, 9); [gym.ring(s, o, V((math.cos(b), math.sin(b), 0)), UPV, .083, .008, shade(q, .75), 7) for b in (.6,)]
    [cyl(s, (.12+e*.04, .30, .22), (.12+e*.16, .26, .62), .007, .004, 6, PAINT, PALEW) for e in (-1, 1)]
def starrug(s, c, g):
    cyl(s, (0, 0, .004), (0, 0, .012), 1.75, None, 48, CLOTH, (.03, .05, .13)); lathe(s, (0, 0, 0), [(1.75, .013), (1.66, .013)], 48, CLOTH, BRASSW); q = []
    for i in range(70): a, r = g.uniform(0, 6.28), 1.6*math.sqrt(g.random()); o = V((r*math.cos(a), r*math.sin(a), .0135)); h = g.choice((.012, .012, .02, .035)); s.face([o+V((h, 0, 0)), o+V((0, h, 0)), o-V((h, 0, 0)), o-V((0, h, 0))], CLOTH, (.86, .82, .62)); q.append(o)
    for i in range(0, 24, 4):
        for a, b in zip(q[i:i+3], q[i+1:i+4]):
            d = (b-a); 0 < d.length < 1.3 and s.face([a+V((-d.y, d.x, 0)).normalized()*e*.004+(d if f else d*0)+V((0, 0, .0005)) for e, f in ((-1, 0), (-1, 1), (1, 1), (1, 0))][::-1 if False else 1], CLOTH, (.46, .46, .42))
    for i, q in enumerate(((.10, .16, .34), (.40, .10, .10), (.46, .32, .08), (.12, .28, .20))): a = i*math.pi/2+.5; s.mat(M.Translation((1.05*math.cos(a), 1.05*math.sin(a), .01)) @ M.Rotation(a, 4, 'Z')); lounge.bean(s, None, 0, 0, q); s.mat(M()); hit(c, 1.05*math.cos(a)-.3, 1.05*math.cos(a)+.3, 1.05*math.sin(a)-.3, 1.05*math.sin(a)+.3, .35)
def spinner(s, c, g):
    """turning rack of comics"""
    cyl(s, (0, 0, 0), (0, 0, .04), .30, .26, 20, PAINT, INKW); cyl(s, (0, 0, .04), (0, 0, 1.75), .02, None, 8, PAINT, CHROME); hit(c, -.28, .28, -.28, .28, 1.7); text(s, 'COMICS', .13, (0, .19, 1.70), RT, UPV, PAINT, REDD, 2); text(s, 'COMICS', .13, (0, .168, 1.70), (1, 0, 0), UPV, PAINT, REDD, 2); bx(s, -.32, .32, .17, .188, 1.60, 1.80, (.80, .62, .10))
    for j in range(4):
        z = .35+.32*j
        for i in range(8):
            a = 2*math.pi*i/8; s.mat(M.Rotation(a, 4, 'Z') @ M.Translation((0, .24, z)) @ M.Rotation(.18, 4, 'X')); q = g.choice(SPINES); bx(s, -.085, .085, -.004, .004, 0, .25, shade(q, 1.3)); quad_(s, -.075, .075, .19, .235, .0045, (.84, .72, .16)); blob(s, (g.uniform(-.03, .03), .004, .10), (.04, .003, .05), PAINT, g.choice(SPINES), 1, 8); s.mat(M())
def papers(s, c, g):
    """newspapers on sticks"""
    bx(s, -.8, .8, 0, .06, .3, 1.8, DARKW); hit(c, -.8, .8, 0, .25, 1.8)
    for i in range(8):
        x = -.68+.195*i; cyl(s, (x, .10, 1.62), (x, .30, 1.70), .011, None, 7, PAINT, PINE); h = .52+.05*(i % 3); s.face([(x+.085, .13, 1.62), (x-.085, .13, 1.62), (x-.085, .10, 1.62-h), (x+.085, .10, 1.62-h)], CLOTH, PAPERW); s.face([(x+.085, .125, 1.62), (x-.085, .125, 1.62), (x-.085, .095, 1.62-h), (x+.085, .095, 1.62-h)][::-1], CLOTH, PAPERW); quad_(s, x-.07, x+.07, 1.53, 1.57, .131, INKW); [quad_(s, x-.07, x+.07-.02*(k % 2), 1.49-.03*k, 1.50-.03*k, .131-.0017*k, GREY) for k in range(10)]
    T(s, 'TODAY, THREE YEARS AGO', .08, 0, 1.90, INKW, .004)
def headline(s, c, z, a, b): bx(s, -.55, .55, 0, .02, z-.38, z+.38, PAPERW); bx(s, -.48, .48, .02, .022, z+.23, z+.235, INKW); T(s, 'THE PERIHELION POST', .055, 0, z+.29, INKW, .023); T(s, a, fitted(a, .16, .98), 0, z+.12, INKW, .023); T(s, b, fitted(b, .075, .95), 0, z-.02, REDD, .023); [quad_(s, x-.13, x+.13, z-.10-.035*i, z-.09-.035*i, .021, GREY) for i in range(7) for x in (-.33, 0, .33)]
def bigglobe(s, c, k):
    cyl(s, (0, 0, 0), (0, 0, .06), .42, .36, 24, PAINT, DARKW); [cyl(s, (.32*math.cos(a), .32*math.sin(a), .05), (.62*math.cos(a), .62*math.sin(a), .92), .025, None, 8, PAINT, DARKW) for a in (.4, 1.97, 3.54, 5.11)]; gym.ring(s, (0, 0, .92), V((1, 0, 0)), V((0, 1, 0)), .64, .028, BRASSW, 32); sea, land = (((.07, .20, .34), (.34, .40, .16)), ((.46, .16, .06), (.62, .30, .12)), ((.40, .38, .34), (.24, .24, .25)), ((.10, .30, .28), (.60, .52, .30)))[k]; blob(s, (0, 0, .95), (.56, .56, .56), PAINT, sea, 1, 28); g = random.Random(k); hit(c, -.55, .55, -.55, .55, 1.4)
    for _ in range(9):
        a, b = g.uniform(0, 6.28), g.uniform(-.9, 1.); d = V((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))); u = d.orthogonal().normalized(); v = d.cross(u); n = 12; R = [g.uniform(.12, .30)*g.uniform(.7, 1.1) for _ in range(n)]; q = lambda i, f: V((0, 0, .95))+(d+(u*math.cos(6.2832*i/n)+v*math.sin(6.2832*i/n))*R[i % n]*f*1.6).normalized()*.568
        for i in range(n): s.face([q(i, 0), q(i, .5), q(i+1, .5)], PAINT, land); s.face([q(i, .5), q(i, 1), q(i+1, 1), q(i+1, .5)], PAINT, land)
def chart(s, c, k, z):
    """big wall map"""
    g = random.Random(k); bx(s, -1.15, 1.15, 0, .03, z-.62, z+.62, DARKW); quad_(s, -1.10, 1.10, z-.57, z+.57, .032, (.62, .54, .38) if k % 2 else (.05, .09, .18)); ink = INKW if k % 2 else (.70, .66, .48); P = [(g.uniform(-.95, .95), g.uniform(z-.45, z+.45)) for _ in range(16)]; P.sort()
    [bx(s, x-.002, x+.002, .032, .0335, z-.57, z+.57, shade(ink, .7)) for x in (-.73, -.37, 0, .37, .73)]; [bx(s, -1.1, 1.1, .032, .0335, y-.002, y+.002, shade(ink, .7)) for y in (z-.28, z, z+.28)]; [cyl(s, (x, .033, y), (x, .036, y), g.choice((.014, .02, .035)), None, 10, PAINT, ink) for x, y in P]; [cyl(s, (*[a, .036][:2], b), (e, .036, f), .004, None, 4, PAINT, REDD, False) for (a, b), (e, f) in zip(P[::2], P[2::2])]; cyl(s, (P[8][0], .036, P[8][1]), (P[8][0], .038, P[8][1]), .05, None, 14, PAINT, REDD); T(s, 'YOU ARE NOT HERE', .06, 0, z-.52, ink, .034)
def stage(s, c, p):
    bx(s, -1.3, 1.3, 0, 1.5, 0, .18, p['wood'], PAINT, .01); hit(c, -1.3, 1.3, 0, 1.5, .18); cloth(s, lambda u, v: V(((.5-u)*2.7, .06+.045*math.sin(u*44), .18+2.5*v)), 60, 1, p['b']); cyl(s, (.3, .9, .18), (.3, .9, .20), .15, None, 16, PAINT, INKW); cyl(s, (.3, .9, .2), (.3, .9, 1.62), .010, None, 7, PAINT, CHROME); blob(s, (.3, .95, 1.65), (.03, .045, .035), MECH, GREY, 1, 10)
    s.mat(M.Translation((-.5, .75, .18))); cyl(s, (0, 0, 0), (0, 0, .70), .02, None, 8, PAINT, INKW); cyl(s, (0, 0, .70), (0, 0, .75), .17, None, 16, PAINT, DARKW); [cyl(s, (0, 0, .25), (.2*math.cos(a), .2*math.sin(a), 0), .012, None, 6, PAINT, INKW) for a in (0, 2.1, 4.2)]; s.mat(M()); text(s, 'POEMS', .20, (0, 1.505, .09), RT, UPV, PAINT, PAPERW, 2) if False else T(s, 'POEMS. FOUR VERSES, THEN THE TRAPDOOR', .075, 0, .06, PAPERW, 1.503)
def audience(s, c, g, v):
    p = PAL[v]
    for j in range(2):
        for i in range(4): x, y = -.93+.62*i, -.45+.9*j; chair(s, x, y, math.pi+g.uniform(-.15, .15), (p['a'], p['b'])[(i+j) % 2], shade(p['wood'], .8)); hit(c, x-.2, x+.2, y-.2, y+.2, .47)
# ================================================================== KINDS
def island_at(r, w, d, key, fn, v, clear=.85, far=24, rug=None):
    """a shared unit on the free floor"""
    n = len(r.used); ok = mid(r, w, d, lambda s, c: None, clear=clear, far=far, rug=rug)
    if not ok or len(r.used) == n: return False
    x = list(r.used[-1].exterior.coords); a, b, e = V(x[0]), V(x[1]), V(x[3]); t = (b-a).normalized(); h = (e-a).normalized(); unit(r, key, fn, v, (a+b)/2+(e-a)/2, t, h) if t.x*h.y-t.y*h.x > 0 else unit(r, key, fn, v, (a+b)/2+(e-a)/2, -t, h); rug and big_rug(r, rug[0]/2); return True
def corner_pot(r, v):
    for e in sorted(r.edges, key=lambda e: -e['L']):
        for u in (.40, e['L']-.40):
            if e['L'] > .9 and r.free(e['a']+e['t']*u+e['n']*.37, e['t'], e['n'], .7, .7, .05): unit(r, f'Plant_{v}', bigpot, v, e['a']+e['t']*u, e['t'], e['n']); return
def big_rug(r, m): r.used[-1] = r.used[-1].buffer(m, join_style=2)
def cosy(r, j, p, n, A):
    for q in range(n): island_at(r, 2.1, 3.1, f'Group_{j}{q % 2}', group, (j, q % 2), rug=(.7, p['a'], p['b'])) or island_at(r, .85, .85, f'Low_{j}', lambda s, c, g, v: low(s, c, PAL[v]['wood'], v), j)
def lo_film(r, i, j, p, g, A): wall(r, 4.0, 4.7, cinema, ('match', 'cinema', 'stars')[i], p['a'], 2) or wall(r, 4.0, 3.4, cinema, ('match', 'cinema', 'stars')[i], p['a'], 1); cosy(r, j, p, 1, A); return (('FILM NIGHT', 'NO SPOILERS. IT IS A 200 YEAR OLD FILM'), ('THE BIG SCREEN', 'THE BIG WINDOW SHOWS THE SAME THING'), ('PICTURE HOUSE', 'POPCORN IS NOT A FLOTATION DEVICE'))[i]
def lo_pool(r, i, j, p, g, A):
    def tab(s, c): use(lounge.pool, at(-lounge.POOL[0], -lounge.POOL[1]))(s, c); use(lounge.table_balls, at(-lounge.POOL[0], -lounge.POOL[1]), 'ABC'[i])(s, c)
    mid(r, 2.75, 1.65, tab, clear=1.25, far=24); wall(r, 2.9, .3, use(lounge.darts, at(-7.35, -WY))); A > 110 and cosy(r, j, p, 1, A); return (('EIGHT BALL', 'GRAVITY IS ON OUR SIDE'), ('CORNER POCKET', 'LOSER WASHES THE HANGAR'), ('THE GREEN TABLE', 'NO DRINKS. NOT EVEN YOURS'))[i]
def lo_music(r, i, j, p, g, A): wall(r, 1.75, 1.5, use(lounge.piano, at(4.98, -WY))); wall(r, 1.1, .75, use(lounge.jukebox, at(-1.62, -WY))); wall(r, 1.5, .55, changing.pc_band, p, g); cosy(r, j, p, 1+(A > 110), A); return (('THE BLUE NOTE', 'IT IS SUPPOSED TO SOUND LIKE THAT'), ('SING ALONG', 'SING ALONE, IF YOU MUST'), ('JAM SESSION', 'BREAD IS IN THE GALLEY'))[i]
def lo_beach(r, i, j, p, g, A):
    wall(r, 2.25, 2.2, wash.bar, p); carpet_ = (.72, .60, .38)
    for q in range(3 if A > 110 else 2): mid(r, 2.0, 2.2, wash.pair, p, clear=.85, far=24, rug=(1.2, carpet_, shade(carpet_, .9))) and big_rug(r, .6)
    [mid(r, 1.15, 1.15, wash.palm, f'{r.id}{q}', clear=.8, far=24) for q in range(2)]; hang(r, 1.2, lambda s, c, z: wash.paddle(s, c, ('BEACH', 'TIDE: NONE', 'SHARKS: NONE', 'LIFEGUARD: ALSO NONE'))); return (('THE BEACH', 'THE SEA IS BEHIND SCHEDULE'), ('SUNSET BAR', 'WHICH SUN? ANY SUN'), ('SAND BANK', 'WE DEPOSIT SAND IN YOUR SHOES'))[i]
def lo_arcade(r, i, j, p, g, A): wall(r, 4.7, 1.3, arcade, 5, p) or wall(r, 2.9, 1.3, arcade, 3, p) or wall(r, 1.65, 1.3, arcade, 2, p); wall(r, 2.9, 1.3, arcade, 3, p); wall(r, 1.65, 1.3, arcade, 2, p); cosy(r, j, p, 1, A); return (('ARCADE', 'HIGH SCORE: THE CAT'), ('INSERT COIN', 'THERE ARE NO COINS. SO IT IS FREE'), ('GAME OVER', 'YOUR SHIFT STARTED AN HOUR AGO'))[i]
def lo_wool(r, i, j, p, g, A): wall(r, 3.2, .12, scarf, p); wall(r, 1.5, .6, baskets, g); wall(r, 1.5, .6, baskets, g); cosy(r, j, p, 1+(A > 100), A); return (('THE WOOL CLUB', 'KNIT ONE, PURL ONE, ORBIT ONE'), ('CLOSE KNIT', 'BRING YOUR OWN SHEEP'), ('THE STITCH', 'IN TIME SAVES THE HULL'))[i]
def lo_stars(r, i, j, p, g, A): mid(r, 3.5, 3.5, starrug, g, clear=.7, far=24); [wall(r, 1.75, 1.3, use(lounge.telescope, at(.4, 3.1, math.pi)), windows=True) for _ in range(2)]; hang(r, 2.4, chart, 2*i); cosy(r, j, p, 1, A); return (('STARGAZERS', 'THEY ARE ALL OUT THERE TONIGHT'), ('THE LONG LOOK', 'IF ONE WAVES, WAVE BACK'), ('OVER YONDER', 'THE BRIGHT ONE IS A LAMP'))[i]
def lo_cards(r, i, j, p, g, A):
    n = 0
    while n < 1+int(A/55) and island_at(r, 2.5, 2.5, f'Cards_{j}{n % 2}', cardtable, (j, n % 2)): n += 1
    hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('HOUSE RULES', 'NO BETS OVER A PUDDING', 'NO SLEEVES', 'THE ROBOT DEALS'), z)); return (('CARD CORNER', 'MARCO OWES 41 PUDDINGS'), ('FULL HOUSE', 'SIT ANYWAY'), ('THE BLUFF', 'WE KNOW. YOUR EAR TWITCHES'))[i]
def books(r, j, n, h=2.1, tag='T'):
    for q in range(n):
        if not changing.stand(r, 1.56, .36, f'Books_{tag}{j}{q % 3}', shelf, (j, q % 3, h)): return
def re_stacks(r, i, j, p, g, A):
    n = 0; books(r, j, 9)
    while n < 1+int(A/42) and island_at(r, 2.0, .72, f'Island_{j}{n % 3}', island, (j, n % 3)): n += 1
    island_at(r, 2.2, 2.0, f'Table_{j}0', table, (j, 0)); island_at(r, 2.2, 2.0, f'Table_{j}1', table, (j, 1)); return (('THE STACKS', 'SILENCE. THE BOOKS ARE READING'), ('LIBRARY', 'OVERDUE SINCE DEPARTURE'), ('ROOM 451', 'KEEP AWAY FROM HEAT'), ('PAPER CUTS', 'FIRST AID ON DECK 14'))[i]
def re_comics(r, i, j, p, g, A): [mid(r, .75, .75, spinner, g, clear=.7, far=24) for _ in range(2)]; mid(r, 3.5, 3.5, starrug, g, clear=.65, far=24); books(r, j, 4, 1.2, 'L'); cosy(r, j, p, 1, A); return (('COMICS', 'YES, IT COUNTS AS READING'), ('ZAP! POW!', 'QUIETLY, PLEASE'), ('THE FUNNY PAGES', 'PAGE 12 IS MISSING. ASK MARCO'), ('CAPE CLUB', 'NO FLYING INDOORS'))[i]
def re_papers(r, i, j, p, g, A):
    wall(r, 1.75, .32, papers, g); H = (('EARTH STILL THERE', 'EXPERTS RELIEVED'), ('SOUP AGAIN', 'GALLEY DENIES EVERYTHING'), ('CAT PROMOTED', 'NOW OUTRANKS COOK'), ('SPACE: BIG', 'NEW MEASUREMENT AGREES'), ('PUDDING STOLEN', 'POLICE FIND SPOON'), ('NOTHING HIT US', '4,112TH DAY RUNNING'), ('WINDOW CLEANER', 'STILL OUTSIDE'), ('LOCAL MAN SLEEPS', '14 HOURS. A RECORD'))
    [hang(r, 1.2, lambda s, c, z, q=q: headline(s, c, z, *H[(2*i+q) % 8])) for q in range(3)]; books(r, j, 3); cosy(r, j, p, 2, A); return (('NEWS ROOM', 'IT WAS NEW WHEN WE LEFT'), ('THE MORNING PAPER', 'WHICH MORNING IS NOT KNOWN'), ('OLD NEWS', 'STILL BETTER THAN NO NEWS'), ('THE LATE EDITION', 'ABOUT 3 YEARS LATE'))[i]
def re_maps(r, i, j, p, g, A): mid(r, 1.4, 1.4, bigglobe, i, clear=.9, far=24); hang(r, 2.4, chart, 2*i+1); hang(r, 2.4, chart, 2*i+2); books(r, j, 4); island_at(r, 2.2, 2.0, f'Table_{j}0', table, (j, 0)); A > 95 and island_at(r, 2.2, 2.0, f'Table_{j}1', table, (j, 1)); return (('MAP ROOM', 'FOLDING THEM BACK IS NOT POSSIBLE'), ('ATLAS ROOM', 'NORTH IS A MATTER OF OPINION'), ('FAR PLACES', 'WE HAVE BEEN TO NONE OF THEM'), ('LOST AND FOUND', 'MOSTLY LOST'))[i]
def re_poems(r, i, j, p, g, A): wall(r, 2.7, 1.55, stage, p); island_at(r, 2.6, 1.6, f'Audience_{j}', audience, j); books(r, j, 7); cosy(r, j, p, 1+(A > 95), A); return (('POETS CORNER', 'ROSES ARE RED. SO IS THE ALARM'), ('OPEN MIC', 'THE MIC IS OPEN. THE DOOR TOO'), ('VERSE AND WORSE', 'MOSTLY WORSE'), ('READING ALOUD', 'ONE AT A TIME, MARCO'))[i]
KINDS = {'Corner lounge': (lo_film, lo_pool, lo_music, lo_beach, lo_arcade, lo_wool, lo_stars, lo_cards), 'Reading room': (re_stacks, re_comics, re_papers, re_maps, re_poems)}
ROOMY = (lo_film, lo_pool, lo_beach, re_stacks, re_poems)
BARE = {'Winter garden', 'Training room'}; COUNT = {}; LOOK = {}                                                                                # room type: (colours, floor, name of the file), filled by wintergarden.py and clubs.py
def look(r): q = LOOK.get(r.type); return (q[0] if q else PAL)[PLACE[r.id][2] % len(q[0] if q else PAL)]
def deal(plan):
    """the kinds that need space go into the big rooms; not the same kind twice on one deck"""
    for typ, kinds in KINDS.items():
        area = lambda r: Polygon([(p[0], p[2]) for p in r['footprint']]).area; rs = sorted((r for r in plan if r['type'] == typ), key=area, reverse=True); had = {}; m = math.ceil(len(rs)/len(kinds)); jobs = sorted(((k not in ROOMY, i, n, k) for n, k in enumerate(kinds) for i in range(COUNT.get(k, m))), key=lambda q: q[:3])
        for z, (_, i, n, k) in enumerate(jobs[:len(rs)]): r = next((r for r in rs if (r['deck'], n) not in had), rs[0]); rs.remove(r); had[r['deck'], n] = 1; PLACE[r['id']] = (k, i, (i+n) % 4)
def part(r): return 'commons_'+LOOK[r['type']][2]+('_tower' if r['area'] == 'Command tower' else '_low') if r['type'] in LOOK else ('commons_lounge' if r['type'] == 'Corner lounge' else 'commons_reading')+('_tower' if r['area'] == 'Command tower' else '_low')
def tint(r): return look(r)['w']
def floor(r): LOOK[r.type][1](r) if r.type in LOOK and LOOK[r.type][1] else snug.floor(r, look(r))
def panels(r, w, u0, u1, H): snug.panels(r, w, u0, u1, H, look(r))
def hidden(r): return [Polygon([tuple(e['a']+e['t']*(u+x)+e['n']*y) for x, y in ((-.72, -.1), (.72, -.1), (.72, .30), (-.72, .30))]) for e in r.edges for u in e['win']]
def wall(r, w, d, fn, *a, windows=False, **k):
    """as in snug.py, but nothing in front of a window unless it is asked for"""
    if not windows: return snug.wall(r, w, d, fn, *a, **k)
    n = len(r.glass); r.used[:] = [q for q in r.used if not any(q is h for h in r.glass)]
    for e in sorted((e for e in r.edges if e['win']), key=lambda e: -e['L']):
        for u in e['win']:
            o = e['a']+e['t']*u
            if r.free(o+e['n']*(d/2+.012), e['t'], e['n'], w, d, .03): put(r, axes(o, e['t'], e['n']), fn, *a); r.used += r.glass; return e
    r.used += r.glass
def fit(r):
    k, i, j = PLACE[r.id]; p = look(r); g = random.Random(r.id); A = r.poly.area; n0 = len(r.s.f)
    for e in r.edges:
        for q in e['cut']:
            if q[4] is None: m = e['a']+e['t']*(q[0]+q[1])/2; r.used.append(Polygon([tuple(m+e['t']*x+e['n']*y) for x, y in ((-.9, -.1), (.9, -.1), (.9, 1.7), (-.9, 1.7))]))
    r.glass = hidden(r); r.used += r.glass
    if k is lo_stars: pass
    big, small = k(r, i, j, p, g, A); hang(r, 1.55, plaque, big, small, p['a'], z=1.75) or hang(r, .95, plaque, big, small, p['a'], z=1.75, wide=.9)
    r.type in BARE or changing.stand(r, 1.7, .52, f'Coffee_{j}', coffee, j); r.used[:] = [q for q in r.used if not any(q is h for h in r.glass)]; n = 0
    for e in r.edges:                                                                    # seats under the windows
        for u in e['win']:
            o = e['a']+e['t']*u
            if r.free(o+e['n']*.30, e['t'], e['n'], 1.56, .56, .0): unit(r, f'Seat_{j}{n % 2}', seat, (j, 1-2*(n % 2)), o+e['n']*.012, e['t'], e['n']); n += 1
    r.used += r.glass; r.type in BARE or ([wall(r, .5, .5, sidelamp, corner=True) for _ in range(2)], [hang(r, .7, picture, f'{r.id}{q}', z=1.72) for q in range(3)]); [corner_pot(r, q) for q in range(3)]
    return k.__name__, i, j, round(A), 'seats', n, 'units', len(r.kids), sum(len(f)-2 for f in r.s.f[n0:])
