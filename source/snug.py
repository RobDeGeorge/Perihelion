"""Studies and quiet rooms: 55 small rooms in the core of the tower, no two with the same outline. Each belongs to somebody or something: ten kinds of study, nine kinds of quiet room, every kind in three colours with its own jokes.
build_shells.py makes the walls and calls fit(room). A piece is modelled round its own origin: x along the wall (right to left as you face it), y out into the room, z up, the wall at y = 0. wall() finds a free length of wall for it, mid() a free place on the floor, hang() a bare piece of wall."""
import cabin, lounge, stores
from mess import *
from lounge import extrude, sofa, lamp, pillow, bean, cloth
from shapely.geometry import Polygon, Point
from mathutils.geometry import tessellate_polygon
UPV = V((0, 0, 1)); RT = (-1, 0, 0)                                                     # writing on the wall reads towards -x
OAKW = (.44, .27, .12); DARKW = (.17, .09, .045); PALEW = (.62, .46, .26); PAPERW = (.82, .79, .68); BRASSW = (.56, .38, .10); INKW = (.03, .035, .05); NAVYW = (.04, .08, .17); CREAMS = (.74, .68, .54); LEAFG = (.11, .30, .09); REDD = (.52, .07, .05)
SPINES = ((.45, .08, .05), (.08, .18, .30), (.55, .42, .14), (.10, .24, .14), (.60, .57, .48), (.22, .10, .24), (.12, .12, .14), (.60, .28, .08))
PAL = (dict(w=(.60, .66, .54), a=(.13, .27, .18), b=(.62, .33, .10), wood=OAKW), dict(w=(.72, .60, .50), a=(.42, .13, .08), b=(.15, .24, .34), wood=DARKW), dict(w=(.52, .60, .68), a=(.10, .19, .36), b=(.68, .50, .16), wood=PALEW))
def T(s, t, z, x, h, c=INKW, y=.0, res=2): text(s, t, z, V((x, y, h)), RT, UPV, PAINT, c, res)
def fitted(t, z, w): return min(z, w/max(1, len(t))/.64)
def put(r, m, fn, *a, **k):
    p, c = proto('p'), proto('c'); fn(p, c, *a, **k); m = M.Translation((0, 0, r.z)) @ m
    for q, t in ((p, r.s), (c, r.c)): b, n = len(t.v), len(t.f); t.v += [m @ v for v in q.v]; t.f += [[b+i for i in f] for f in q.f]; t.m += q.m; t.c += q.c; t.s += q.s; t.uvs.update({n+i: u for i, u in q.uvs.items()})
def axes(o, t, n): return M(((t.x, n.x, 0, o.x), (t.y, n.y, 0, o.y), (0, 0, 1, 0), (0, 0, 0, 1)))
def spots(L, w):
    m = (L-w)/2-.06; return [] if m < 0 else sorted({round(L/2+e*m*k/8, 3) for k in range(9) for e in (-1, 1)}, key=lambda u: abs(u-L/2))
def wall(r, w, d, fn, *a, walls=None, corner=False, **k):
    """the piece on the longest wall that has room; walls = how many places to skip first. Doors keep their way free"""
    es = sorted(r.edges, key=lambda e: (e['door'], -e['L']))
    for e in es:
        us = spots(e['L'], w); us = us[::-1] if corner else us
        for u in us:
            o = e['a']+e['t']*u
            if r.free(o+e['n']*(d/2+.012), e['t'], e['n'], w, d, .03): put(r, axes(o, e['t'], e['n']), fn, *a, **k); return e
    return None
def mid(r, w, d, fn, *a, clear=.72, rug=None, far=10, **k):
    """the piece on the floor, as near the middle as the way round it allows"""
    e = max(r.edges, key=lambda e: e['L']); g = V((r.poly.centroid.x, r.poly.centroid.y)); P = r.poly.buffer(-clear, join_style=2); best = None
    for t, n in ((e['t'], e['n']), (e['n'], -e['t'])):
        for i in range(-far, far+1):
            for j in range(-far, far+1):
                o = g+t*i*.3+n*j*.3; q = Polygon([tuple(o+t*x*w/2+n*y*d/2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                if P.contains(q) and not any(q.buffer(clear*.9).intersects(u) for u in r.used): D = (o-g).length; best = min(best or (99,), (D, o, t, n, q), key=lambda b: b[0])
        if best: break
    if not best: return clear > .5 and mid(r, w, d, fn, *a, clear=.5, rug=rug, far=far, **k)
    _, o, t, n, q = best; r.used.append(q)
    if rug: carpet(r, o, t, n, w+rug[0], d+rug[0], *rug[1:])
    put(r, axes(o, t, n), fn, *a, **k); return True
def carpet(r, o, t, n, w, d, c, c2):
    P = r.poly.buffer(-.35, join_style=2); r.rugs = getattr(r, 'rugs', -1)+1
    for k, (m, col) in enumerate(((0, c2), (.10, c), (.24, c2), (.30, c))):
        q = Polygon([tuple(o+t*x*(w/2-m)+n*y*(d/2-m)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).intersection(P.buffer(-m, join_style=2))
        if q.is_empty or q.geom_type != 'Polygon': continue
        q = [V((x, y, r.z+.006+.002*k+.008*(r.rugs % 3))) for x, y in list(q.exterior.coords)[:-1]]; f = q if sum(a.x*b.y-b.x*a.y for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]; r.s.face(f, CLOTH, col)
def hang(r, w, fn, *a, z=1.65, **k): return wall(r, w, .09, fn, *a, z=z, **k)
# ================================================================== PIECES
def bx(s, x0, x1, y0, y1, z0, z1, c, m=PAINT, ch=0.): box(s, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), m, c, ch)
def hit(c, x0, x1, y0, y1, z1): box(c, ((x0+x1)/2, (y0+y1)/2, z1/2), (x1-x0, y1-y0, z1))
def plaque(s, c, big, small, col, z=1.65, wide=1.5):
    w = wide
    bx(s, -w/2, w/2, .0, .03, z-.24, z+.24, col); bx(s, -w/2+.03, w/2-.03, .03, .034, z-.21, z+.21, shade(col, 1.25)); T(s, big, fitted(big, .17, w-.2), 0, z+.075, PAPERW, .037); T(s, small, fitted(small, .075, w-.2), 0, z-.105, (.80, .62, .24), .037)
def picture(s, c, k, z=1.7, w=.62, h=.5):
    g = random.Random(k); bx(s, -w/2, w/2, 0, .03, z-h/2, z+h/2, DARKW); sky = g.choice(((.30, .46, .58), (.72, .46, .24), (.12, .13, .24))); quad_(s, -w/2+.04, w/2-.04, z-h/2+.04, z+h/2-.04, .032, sky)
    P = [(-w/2+.04+(w-.08)*i/8, z-h/2+.04+g.uniform(.05, .22)*h/.5) for i in range(9)]
    for (a, b), (q, e) in zip(P, P[1:]): s.face([(a, .034, z-h/2+.04), (a, .034, b), (q, .034, e), (q, .034, z-h/2+.04)], PAINT, g.choice(((.16, .26, .12), (.30, .20, .12), (.10, .16, .20))))
    disc(s, (g.uniform(-.15, .15), .033, z+h*.22), RT, UPV, .045, PAINT, (.86, .74, .40), 16)
def quad_(s, x0, x1, z0, z1, y, c, m=PAINT): s.face([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], m, c)
def volumes(s, x0, x1, y, z, g, d=.17, tall=.27, full=1.):
    """a row of books: spines and tops, the shelf is dark behind them"""
    x = x0
    while x < x1-.02:
        t = g.uniform(.022, .055); h = g.uniform(.62, 1.)*tall
        if x+t > x1: break
        if g.random() > full: x += g.uniform(.05, .22); continue
        c = shade(g.choice(SPINES), g.uniform(.8, 1.2)); a = x+.0015; b = x+t-.0015; f = y+d*g.uniform(.92, 1.)
        s.face([(b, f, z), (a, f, z), (a, f, z+h), (b, f, z+h)], PAINT, c); s.face([(a, y, z+h), (b, y, z+h), (b, f, z+h), (a, f, z+h)], PAINT, PAPERW)
        if t > .035: quad_(s, a, b, z+h*.72, z+h*.78, f+.001, BRASSW)
        x += t
def bookcase(s, c, w, h, wood, k, full=.97, things=True):
    g = random.Random(k); d = .30; bx(s, -w/2, w/2, 0, .015, 0, h, shade(wood, .6)); [bx(s, e*w/2-.02, e*w/2+.02, 0, d, 0, h, wood) for e in (-1, 1)]; bx(s, -w/2-.03, w/2+.03, 0, d+.03, h, h+.05, wood); n = round((h-.1)/.36); hit(c, -w/2, w/2, 0, d, h)
    for i in range(n):
        z = .08+i*(h-.08)/n; bx(s, -w/2+.02, w/2-.02, .015, d, z-.025, z, wood)
        if things and i in (2, 4) and g.random() < .8:
            q = g.uniform(-w*.2, w*.2); volumes(s, -w/2+.03, q-.16, .06, z, g, full=full); volumes(s, q+.16, w/2-.03, .06, z, g, full=full); m = g.randrange(5); a = g.uniform(-.5, .5)
            (stores.duck if m == 0 else stores.gnome if m == 1 else stores.cactus if m == 2 else stores.cup if m == 3 else stores.globe_)(s, q, .19, z, math.pi+a)
        else: volumes(s, -w/2+.03, w/2-.03, .06, z, g, full=full)
def chair(s, x, y, a, c, wood=DARKW):
    """plain wooden chair, facing +y before turning"""
    old = s.M; s.mat(old @ M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); [bx(s, e*.19-.018, e*.19+.018, f*.18-.018, f*.18+.018, 0, .43 if f > 0 else .88, wood) for e in (-1, 1) for f in (-1, 1)]; bx(s, -.22, .22, -.20, .22, .42, .47, c, CLOTH, .015); [bx(s, -.18, .18, -.195, -.170, z, z+.07, wood) for z in (.62, .78)]; s.mat(old)
def desk(s, c, w, wood, y0=0., d=.68):
    bx(s, -w/2, w/2, y0, y0+d, .71, .75, wood, PAINT, .006); bx(s, -w/2+.03, -w/2+.43, y0+.03, y0+d-.04, 0, .71, shade(wood, .85)); bx(s, w/2-.09, w/2-.04, y0+.04, y0+d-.05, 0, .71, shade(wood, .85)); bx(s, -w/2+.4, w/2-.05, y0+.03, y0+.05, .3, .71, shade(wood, .7)); hit(c, -w/2, w/2, y0, y0+d, .75)
    for i in range(3): bx(s, -w/2+.055, -w/2+.405, y0+d-.04, y0+d-.025, .05+.22*i, .24+.22*i, wood); cyl(s, (-w/2+.23, y0+d-.025, .15+.22*i), (-w/2+.23, y0+d-.005, .15+.22*i), .013, None, 8, PAINT, BRASSW)
def sheets(s, x, y, z, n, g, c=PAPERW):
    for i in range(n): a = g.uniform(-.35, .35); o = V((x+g.uniform(-.05, .05), y+g.uniform(-.05, .05), z+.003*(i+1))); u, v = V((math.cos(a), math.sin(a), 0))*.105, V((-math.sin(a), math.cos(a), 0))*.148; s.face([o-u-v, o+u-v, o+u+v, o-u+v], PAINT, shade(c, g.uniform(.88, 1.06)))
def tower(s, x, y, z, h, g):
    """a leaning pile of papers and folders"""
    q = z; dx = dy = 0
    while q < z+h: t = g.uniform(.03, .11); dx += g.uniform(-.014, .014); dy += g.uniform(-.014, .014); bx(s, x+dx-.11, x+dx+.11, y+dy-.15, y+dy+.15, q, q+t-.004, g.choice((PAPERW, PAPERW, CREAMS, (.60, .46, .24), (.30, .42, .52)))); q += t
def deskset(s, c, w, wood, ch, k, y0=0.):
    g = random.Random(k); desk(s, c, w, wood, y0); chair(s, .05, y0+.98, math.pi+g.uniform(-.4, .4), ch, shade(wood, .8)); lamp(s, w/2-.2, y0+.2, .75, .42, g.choice(((.10, .32, .20), (.66, .42, .12), (.50, .10, .07))), BRASSW, .13); cabin.mug(s, -.35, y0+.5, .75, g.choice(SPINES)); sheets(s, .05, y0+.38, .75, 5, g)
def easychair(s, c, col, k=0, a=0.): sofa(s, c, 0, .56, a, 1, col, .74); pillow(s, .1, .36, .45, .2, shade(col, 1.7), .17, -.3)
def sidelamp(s, c, col=CREAMS): lamp(s, 0, .28, 0, 1.55, col, BRASSW, .22); hit(c, -.12, .12, .1, .4, 1.6)
def standing(s, x, y, h, col): lamp(s, x, y, 0, h, col, BRASSW, .22)
def pot(s, c, k, h=1.1): g = random.Random(k); s.mat(M.Translation((0, .32, 0)) @ M.Scale(2., 4)); cabin.plant(s, 0, 0, 0, h/2, g); s.mat(M()); hit(c, -.2, .2, .1, .5, .8)
def small_table(s, c, x, y, r, h, wood, legs=1): cyl(s, (x, y, h-.035), (x, y, h), r, None, 28, PAINT, wood); cyl(s, (x, y, .03), (x, y, h-.03), .035, None, 10, PAINT, shade(wood, .7)); cyl(s, (x, y, 0), (x, y, .03), r*.6, None, 20, PAINT, shade(wood, .7)); hit(c, x-r*.7, x+r*.7, y-r*.7, y+r*.7, h)
def clock(s, x, z, r, h, m, name, rim=DARKW):
    cyl(s, (x, 0, z), (x, .045, z), r, None, 28, PAINT, rim); disc(s, (x, .047, z), RT, UPV, r*.88, PAINT, PAPERW, 28)
    for i in range(12): a = math.pi/6*i; o = V((-math.sin(a), 0, math.cos(a))); p = V((x, .049, z))+o*r*.74; q = V((-math.cos(a), 0, -math.sin(a))); w = r*(.035 if i % 3 else .06); s.face([p-q*w-o*r*.07, p+q*w-o*r*.07, p+q*w+o*r*.07, p-q*w+o*r*.07], PAINT, INKW)
    for a, l, w in ((2*math.pi*(h+m/60)/12, .5, .05), (2*math.pi*m/60, .72, .032)): o = V((-math.sin(a), 0, math.cos(a))); q = V((-math.cos(a), 0, -math.sin(a))); p = V((x, .052, z)); s.face([p-q*w*r-o*r*.1, p+q*w*r-o*r*.1, p+q*w*r*.5+o*r*l, p-q*w*r*.5+o*r*l], PAINT, INKW)
    if name: bx(s, x-r*.95, x+r*.95, 0, .02, z-r-.13, z-r-.03, rim); T(s, name, fitted(name, .06, r*1.75), x, z-r-.08, PAPERW, .023)
def board(s, c, w, h, lines, z=1.6, col=(.05, .13, .10), rim=OAKW, ink=(.78, .80, .76)):
    bx(s, -w/2, w/2, 0, .035, z-h/2, z+h/2, rim); quad_(s, -w/2+.05, w/2-.05, z-h/2+.05, z+h/2-.05, .037, col); bx(s, -w/2+.1, w/2-.1, .03, .10, z-h/2-.01, z-h/2+.012, rim); [bx(s, -.3+.12*i, -.22+.12*i, .055, .07, z-h/2+.012, z-h/2+.027, (PAPERW, (.8, .5, .2), PAPERW)[i]) for i in range(3)]; n = len(lines)
    for i, l in enumerate(lines): T(s, l, fitted(l, .62*h/n, w-.4), 0, z+h/2-.10-(h-.2)*(i+.5)/n, ink, .040)
def cork(s, c, w, h, k, z=1.6, string=True):
    g = random.Random(k); bx(s, -w/2, w/2, 0, .03, z-h/2, z+h/2, DARKW); quad_(s, -w/2+.04, w/2-.04, z-h/2+.04, z+h/2-.04, .032, (.50, .33, .16)); P = []
    for i in range(int(w*h*9)):
        x, y = g.uniform(-w/2+.15, w/2-.15), g.uniform(z-h/2+.14, z+h/2-.14); a = g.uniform(-.2, .2); u, v = V((-math.cos(a), 0, math.sin(a)))*g.uniform(.05, .10), V((math.sin(a), 0, math.cos(a)))*g.uniform(.05, .08); o = V((x, .034+.001*(i % 9), y)); s.face([o-u-v, o+u-v, o+u+v, o-u+v], PAINT, g.choice((PAPERW, (.80, .70, .34), (.56, .68, .74), (.80, .56, .50)))); p = o+v*.8; cyl(s, p, p+V((0, .02, 0)), .008, None, 6, PAINT, REDD); P.append(p+V((0, .016, 0)))
    if string:
        for a, b in zip(P[::2], P[1::2]+P[:1]): cyl(s, a, b, .003, None, 4, PAINT, (.70, .05, .04), False)
def crumple(s, x, y, g, r=.045): blob(s, (x, y, r*.8), (r*g.uniform(.8, 1.2), r, r*.85), PAINT, shade(PAPERW, g.uniform(.85, 1.05)), 1, 5)
def ship(s, x, y, z, L, c, kind):
    """a model ship about L long, nose towards -x"""
    old = s.M; s.mat(old @ M.Translation((x, y, z)) @ M.Scale(L, 4)); k = shade(c, 1.4)
    if kind == 0: bx(s, -.5, .1, -.06, .06, -.04, .06, c, PAINT, .02); bx(s, .05, .5, -.12, .12, -.06, .10, k, PAINT, .03); [cyl(s, (.2, e*.2, 0), (.56, e*.2, 0), .05, None, 10, PAINT, c) or bx(s, .28, .42, min(0, e*.2), max(0, e*.2), -.012, .012, k) for e in (-1, 1)]; bx(s, .2, .38, -.05, .05, .1, .2, c, PAINT, .02)
    elif kind == 1: cyl(s, (-.05, 0, -.02), (-.05, 0, .02), .32, None, 24, PAINT, c); cyl(s, (-.05, 0, .02), (-.05, 0, .09), .15, .06, 16, PAINT, k); [cyl(s, (.1, e*.17, .1), (.52, e*.17, .1), .04, None, 10, PAINT, k) or bx(s, .2, .3, min(0, e*.17), max(0, e*.17), .0, .1, c) for e in (-1, 1)]
    elif kind == 2: cyl(s, (-.3, 0, 0), (.4, 0, 0), .09, None, 14, PAINT, c); cyl(s, (-.3, 0, 0), (-.52, 0, 0), .09, .005, 14, PAINT, k); [bx(s, .22, .46, min(.07*math.cos(a), .24*math.cos(a))-.01, max(.07*math.cos(a), .24*math.cos(a))+.01, min(.07*math.sin(a), .24*math.sin(a))-.01, max(.07*math.sin(a), .24*math.sin(a))+.01, k) for a in (0, 1.571, 3.1416, 4.712)]
    else: bx(s, -.45, .45, -.10, .10, -.10, .02, (.36, .19, .08), PAINT, .04); [cyl(s, (q, 0, .0), (q, 0, .5), .012, None, 6, PAINT, DARKW) or cloth(s, lambda u, v, q=q, w=w: V((q-.03-.10*math.sin(math.pi*u)*math.sin(math.pi*v), (u-.5)*w, .12+.32*v)), 5, 3, PAPERW) for q, w in ((-.22, .36), (.15, .44))]
    s.mat(old)
# ================================================================== STUDIES
def st_charts(r, i, p, g):
    def table(s, c):
        bx(s, -1.05, 1.05, -.62, .62, .80, .88, p['wood'], PAINT, .01); [bx(s, e*.9-.05, e*.9+.05, f*.48-.05, f*.48+.05, 0, .8, shade(p['wood'], .8)) for e in (-1, 1) for f in (-1, 1)]; hit(c, -1.05, 1.05, -.62, .62, .88); bx(s, -.95, .95, -.54, .54, .88, .886, NAVYW)
        q = random.Random(i); S_ = [V((q.uniform(-.85, .85), q.uniform(-.46, .46), .889)) for _ in range(34)]; [disc(s, a, (1, 0, 0), (0, 1, 0), q.uniform(.006, .017), PAINT, PAPERW, 8) for a in S_]; [cyl(s, a, b, .0022, None, 3, PAINT, (.60, .52, .28), False) for a, b in zip(S_[:16], S_[1:17]) if (a-b).length < .9]
        [cyl(s, (.2, .1, .888+.0005*j), (.2, .1, .889+.0005*j), w, None, 28, PAINT, k) for j, (w, k) in enumerate(((.20, (.60, .52, .28)), (.196, NAVYW), (.10, (.60, .52, .28)), (.096, NAVYW)))]; text(s, 'HERE BE DRAGONS', .05, (-.5, -.3, .8895), (1, 0, 0), (0, 1, 0), PAINT, (.72, .46, .16), 2); text(s, ('YOU ARE HERE, PROBABLY', 'WRONG TURN, 3 YEARS AGO', 'SCENIC ROUTE')[i], .04, (.2, -.16, .8895), (1, 0, 0), (0, 1, 0), PAINT, (.80, .22, .10), 2)
        cabin.mug(s, .85, .4, .886, REDD); [bx(s, a, a+.012, -.2, .2, .889, .892, BRASSW) for a in (.62, .70)]; cyl(s, (-.9, .2, .91), (-.3, .45, .91), .024, None, 10, PAINT, PAPERW); lounge.globe(s, -.75, -.36, .886, .10, (.24, .40, .50), BRASSW)
    mid(r, 2.1, 1.25, table, rug=(1.2, p['a'], p['b']))
    def rolls(s, c):
        w = 1.5; bx(s, -w/2, w/2, 0, .5, 0, 1.25, shade(p['wood'], .6)); hit(c, -w/2, w/2, 0, .5, 1.25); [bx(s, -w/2+a*w/6-.012, -w/2+a*w/6+.012, .02, .52, 0, 1.26, p['wood']) for a in range(7)]; [bx(s, -w/2, w/2, .02, .52, .02+b*.248-.012, .02+b*.248+.012, p['wood']) for b in range(6)]
        for a in range(6):
            for b in range(5):
                for _ in range(g.randrange(0, 4)): x, z = -w/2+(a+.5)*w/6+g.uniform(-.07, .07), .14+b*.248+g.uniform(-.06, .05); y = g.uniform(.50, .60); cyl(s, (x, .4, z), (x, y, z), .026, None, 9, PAINT, shade(PAPERW, g.uniform(.8, 1.05))); disc(s, (x, y+.001, z), RT, UPV, .014, PAINT, INKW, 8)
        lounge.globe(s, .4, .25, 1.27, .17, (.52, .30, .16), PAPERW); ship(s, -.35, .25, 1.45, .5, (.4, .42, .46), 0); cyl(s, (-.35, .25, 1.27), (-.35, .25, 1.43), .01, None, 6, PAINT, BRASSW)
    wall(r, 1.6, .62, rolls); wall(r, 1.75, 1.35, deskset, 1.6, p['wood'], p['b'], r.id); hang(r, 1.7, lambda s, c, z: display(s, 'nav', (0, .01, z), RT, UPV, 1.5, .75, 5), z=1.75); wall(r, 1.2, .95, easychair, p['b'], corner=True); wall(r, 1.3, .32, bookcase, 1.2, 1.9, p['wood'], r.id)
    return 'CHART ROOM', ('LOST? SO WERE WE', 'NORTH IS A MATTER OF OPINION', 'PLEASE FOLD THE GALAXY NEATLY')[i]
def st_school(r, i, p, g):
    L = (('FRACTIONS OF LIGHT', '1/2 C + 1/2 C = NOT C', 'HOMEWORK: WHY NOT?'), ('SPELLING TODAY', 'P E R I H E L I O N', 'NOT  "PERRY HEALY"'), ('HISTORY OF EARTH', '1. WET   2. BUSY   3. WE LEFT', 'EXAM ON FRIDAY. WHICH FRIDAY?'))[i]
    e = hang(r, 2.9, board, 2.8, 1.25, L, z=1.62) or hang(r, 2.0, board, 1.9, 1., L, z=1.62)
    def seat(o, t, n, k):
        def f(s, c): bx(s, -.55, .55, -.38, .08, .68, .72, p['wood'], PAINT, .006); [bx(s, e*.48-.02, e*.48+.02, -.34, .04, 0, .68, INKW) for e in (-1, 1)]; hit(c, -.55, .55, -.38, .08, .72); chair(s, 0, .40, math.pi+g.uniform(-.25, .25), p['a'] if k % 2 else p['b']); sheets(s, .1, -.15, .72, 3, g); k % 4 == 1 and (cyl(s, (-.3, -.2, .72), (-.3, -.2, .725), .02, None, 8, PAINT, REDD), blob(s, (-.3, -.2, .765), (.04, .04, .038), PAINT, (.62, .08, .05), 1, 10)); k == 2 and stores.duck(s, .38, -.2, .72, 2.5); k % 3 == 0 and lounge.book(s, -.25, -.14, .72, .2, g.choice(SPINES))
        put(r, axes(o, t, n), f)
    if e:
        n = e['n']; m = e['a']+e['t']*e['L']/2; T_ = e['t']; P = r.poly.buffer(-.75, join_style=2); U = max(1, int(e['L']/1.75)); k = 0
        for row in range(6):
            for a in range(U):
                o = m+T_*((a-(U-1)/2)*1.7)+n*(2.3+row*1.5); q = Polygon([tuple(o+T_*x*.56+n*y) for x, y in ((-1, -.38), (1, -.38), (1, .66), (-1, .66))])
                if k < 9 and P.contains(q) and not any(q.intersects(u) for u in r.used): r.used.append(q); seat(o, T_, n, k); k += 1
        o = m+n*1.15+T_*(e['L']/2-1.1); r.free(o, T_, n, .9, .6, .1) and put(r, axes(o, -T_, -n), lambda s, c: (desk(s, c, .9, shade(p['wood'], .7), -.3, .6), lounge.globe(s, .2, 0, .75, .14, (.16, .34, .50), LEAFG), cyl(s, (-.2, .1, .75), (-.2, .1, .78), .05, None, 12, PAINT, BRASSW), bell(s, (-.2, .1, .84), (-.2, .1, .77), .015, .05, 14, PAINT, BRASSW)))
    wall(r, 1.3, .32, bookcase, 1.2, 1.2, p['wood'], r.id); hang(r, 1.3, cork, 1.2, .9, r.id, string=False); hang(r, .7, lambda s, c, z: clock(s, 0, z, .24, 8, 59, 'NEARLY'), z=2.1); wall(r, .6, .6, pot, r.id)
    return 'NIGHT SCHOOL', ('NO RUNNING. NO GRAVITY JOKES', 'THE DOG ATE IT. WE HAVE NO DOG', 'QUESTIONS ARE FREE')[i]
def st_writer(r, i, p, g):
    def work(s, c):
        deskset(s, c, 1.7, p['wood'], p['b'], r.id); bx(s, -.22, .22, .22, .52, .752, .86, (.10, .14, .13), PAINT, .03); [cyl(s, (-.17+.045*a, .38+.045*b, .86-.02*b), (-.17+.045*a, .38+.045*b, .872-.02*b), .016, None, 8, PAINT, PAPERW) for a in range(8) for b in range(3)]; cyl(s, (-.27, .26, .89), (.27, .26, .89), .032, None, 12, PAINT, INKW); quad_(s, -.11, .11, .90, 1.13, .275, PAPERW); T(s, 'CHAPTER 1', .028, 0, 1.08, INKW, .278); T(s, 'THE', .028, .05, 1.02, INKW, .278); tower(s, .6, .45, .75, .08, g); tower(s, -.65, .3, .75, .5, g)
        [crumple(s, g.gauss(0, .55), .75+abs(g.gauss(0, .55)), g) for _ in range(46)]
        cyl(s, (1.02, .5, 0), (1.02, .5, .34), .13, .17, 16, PAINT, shade(p['a'], .8)); [blob(s, (1.02+g.uniform(-.09, .09), .5+g.uniform(-.09, .09), .33+g.uniform(0, .10)), (.05, .05, .045), PAINT, PAPERW, 1, 5) for _ in range(9)]
    wall(r, 2.4, 1.45, work) or wall(r, 1.75, 1.35, work); hang(r, 2.1, cork, 2.0, 1.2, r.id); wall(r, 1.3, .32, bookcase, 1.2, 2.1, p['wood'], r.id); mid(r, 1.2, 1.1, lambda s, c: (sofa(s, c, 0, -.05, 0, 1, p['a'], .78), pillow(s, 0, -.2, .45, .1, p['b'], .18, -.3)), clear=.6, rug=(1.1, p['b'], p['a'])); wall(r, .5, .5, sidelamp, corner=True)
    wall(r, 1.3, .32, bookcase, 1.2, 1.5, p['wood'], r.id+'b', .55); hang(r, .7, picture, r.id); hang(r, .7, lambda s, c, z: clock(s, 0, z, .2, 3, 10, 'A.M.'), z=1.9)
    return ('WRITER AT WORK', 'POET IN RESIDENCE', 'MEMOIRS DEPARTMENT')[i], ('PAGE 1 OF 900. DO NOT KNOCK', 'NOTHING RHYMES WITH AIRLOCK', 'IT WAS ALL MY FAULT, VOLUME IV')[i]
def st_library(r, i, p, g):
    n = 0
    while n < 5 and wall(r, 1.42, .34, bookcase, 1.4, 2.45, p['wood'], f'{r.id}{n}'): n += 1
    def ladder(s, c): [cyl(s, (e*.2, .55, 0), (e*.2, .1, 2.35), .02, None, 8, PAINT, BRASSW) for e in (-1, 1)]; [cyl(s, (-.2, .55-.45*z/2.35, z), (.2, .55-.45*z/2.35, z), .014, None, 8, PAINT, OAKW) for z in [.3*q for q in range(1, 8)]]; hit(c, -.2, .2, .1, .5, 2.)
    wall(r, .5, .62, ladder)
    def nook(s, c): [sofa(s, c, e*1.05, 0, -e*1.35+(math.pi if e > 9 else 0), 1, p['a'] if e < 0 else p['b'], .74) for e in (-1, 1)]; small_table(s, c, 0, .1, .33, .52, p['wood']); standing(s, 0, -.5, 1.6, CREAMS); lounge.book(s, 0, .12, .52, .5, REDD); cabin.mug(s, .18, -.05, .52, NAVYW); [tower(s, -.2+.42*e, .75, 0, .22+.1*e, g) for e in (0, 1)]
    mid(r, 3.0, 1.5, nook, clear=.62, rug=(.5, p['a'], p['b'])) or wall(r, 1.2, .95, easychair, p['a'], corner=True)
    return 'LIBRARY', ('SILENCE. THE BOOKS ARE ASLEEP', 'OVERDUE: 212 YEARS. NO HURRY', 'ALL THE ENDINGS ARE IN ROOM 9')[i]
def st_models(r, i, p, g):
    C = ((.52, .54, .56), (.50, .10, .06), (.12, .24, .40), (.60, .42, .12), (.16, .30, .18))
    def show(s, c, k):
        q = random.Random(f'{r.id}{k}'); w = 1.7; bx(s, -w/2, w/2, 0, .02, .1, 2.2, NAVYW); hit(c, -w/2, w/2, 0, .36, 2.2); [bx(s, e*w/2-.02, e*w/2+.02, 0, .36, 0, 2.2, p['wood']) for e in (-1, 1)]
        for j in range(5):
            z = .12+.48*j; bx(s, -w/2, w/2, .02, .36, z-.03, z, p['wood']); quad_(s, -w/2+.05, w/2-.05, z-.022, z-.008, .362, OFF, BAY)
            if j < 4: [(ship(s, x, .2, z+.17, q.uniform(.34, .48), q.choice(C), (j+a+k) % 4), cyl(s, (x, .2, z), (x, .2, z+.15), .006, None, 5, PAINT, BRASSW)) for a, x in enumerate((-.55, 0, .55))]
    wall(r, 1.75, .4, show, 0); wall(r, 1.75, .4, show, 1)
    def bench(s, c):
        w = 2.0; bx(s, -w/2, w/2, -.45, .45, .82, .87, p['wood'], PAINT, .008); [bx(s, e*.88-.05, e*.88+.05, f*.36-.05, f*.36+.05, 0, .82, INKW) for e in (-1, 1) for f in (-1, 1)]; hit(c, -w/2, w/2, -.45, .45, .87); ship(s, -.05, 0, 1.16, 1.35, C[(i+1) % 5], (1, 3, 0)[i]); [cyl(s, (x, 0, .87), (x, 0, 1.08), .012, None, 6, PAINT, BRASSW) for x in (-.35, .3)]
        [cyl(s, (.55+.07*(a % 5), .28+.08*(a//5), .87), (.55+.07*(a % 5), .28+.08*(a//5), .92), .026, None, 10, PAINT, q) for a, q in enumerate(C+C)]; [cyl(s, (-.8+.05*a, .3, .875), (-.72+.05*a, .42, .875), .005, None, 5, PAINT, OAKW) for a in range(4)]; bx(s, .7, .86, -.35, -.2, .87, .93, (.72, .62, .1)); text(s, 'GLUE', .04, (.78, -.2745, .932), (-1, 0, 0), (0, -1, 0), PAINT, INKW, 1); [bx(s, -.9+.13*a, -.82+.13*a, -.38, -.30, .87, .885, C[a % 5]) for a in range(4)]; s.mat(M.Translation((0, .85, 0))); cyl(s, (0, 0, .5), (0, 0, .56), .18, None, 18, CLOTH, p['b']); cyl(s, (0, 0, .0), (0, 0, .5), .03, None, 8, PAINT, INKW); cyl(s, (0, 0, 0), (0, 0, .03), .2, None, 16, PAINT, INKW); s.mat(M())
    mid(r, 2.0, 1.9, bench, clear=.6) or mid(r, 2.0, 1.0, bench, clear=.6); wall(r, 1.2, .95, easychair, p['a'], corner=True); hang(r, 1.5, board, 1.4, .8, ('KIT 4: 2,316 PARTS', 'LEFT OVER: 11', 'IS THAT BAD?'), col=(.10, .16, .26)); wall(r, 1.75, 1.35, deskset, 1.5, p['wood'], p['b'], r.id)
    return 'MODEL SHIP CLUB', ('NO ENGINE NOISES AFTER TEN', 'SCALE 1:200. EGO 1:1', 'YES, WE LIVE IN ONE TOO')[i]
def st_botany(r, i, p, g):
    def jungle(s, c):
        w = 1.8; bx(s, -w/2, w/2, 0, .6, .55, .62, p['wood']); [bx(s, e*.8-.04, e*.8+.04, .06, .54, 0, .55, shade(p['wood'], .7)) for e in (-1, 1)]; hit(c, -w/2, w/2, 0, .6, 1.4); bx(s, -w/2+.02, w/2-.02, .02, .58, .62, .72, (.10, .06, .03)); q = random.Random(r.id); [cabin.plant(s, x, .3+q.uniform(-.1, .1), .60, q.uniform(.35, .75), q) for x in (-.65, -.25, .2, .62)]; [blob(s, (q.uniform(-.8, .8), q.uniform(.1, .5), .73), (.09, .07, .04), CLOTH, (.18, .34, .10), 1, 8) for _ in range(9)]; bx(s, -w/2, w/2, .0, .6, 1.42, 1.48, p['wood']); quad(s, -w/2+.1, .1, w/2-.1, .5, 1.42, GROW, OFF); s.f[-1] = s.f[-1][::-1]; [cyl(s, (e*(w/2-.02), y, .62), (e*(w/2-.02), y, 1.42), .012, None, 6, PAINT, BRASSW) for e in (-1, 1) for y in (.03, .57)]; stores.gnome(s, .42, .48, .72, math.pi)
    wall(r, 1.85, .64, jungle)
    def leaves(s, c, z):
        q = random.Random(r.id)
        for a in range(4):
            for b in range(2):
                x, h = -.75+.5*a, z+.33-.66*b; bx(s, x-.21, x+.21, 0, .025, h-.28, h+.28, DARKW); quad_(s, x-.18, x+.18, h-.25, h+.25, .027, PAPERW); k = shade(LEAFG, q.uniform(.7, 1.5)); n = q.randrange(3, 7); cyl(s, (x, .03, h-.18), (x, .03, h+.2), .004, None, 4, PAINT, k, False)
                for j in range(n):
                    zz = h-.12+.30*j/n
                    for e in (-1, 1): l = q.uniform(.07, .13); s.face(([(x, .031, zz), (x+e*l*.6, .031, zz+.01), (x+e*l, .031, zz+.06), (x+e*l*.4, .031, zz+.05)])[::1 if e < 0 else -1], PAINT, k)
                T(s, ('NO. 12, ESCAPED', 'GERALD', 'EDIBLE, ONCE', 'WEED', 'NOT A WEED', 'BIT MARCO', 'LETTUCE', 'UNKNOWN')[a+4*b], .026, x, h-.225, INKW, .030)
    hang(r, 2.05, leaves, z=1.65)
    def scope(s, c): deskset(s, c, 1.6, p['wood'], p['b'], r.id); bx(s, -.13, .13, .16, .36, .75, .775, INKW, PAINT, .008); cyl(s, (0, .19, .77), (0, .19, 1.02), .018, None, 8, PAINT, INKW); cyl(s, (0, .30, .86), (0, .22, 1.12), .03, .025, 12, PAINT, PAPERW); stores.cactus(s, -.55, .3, .75, 0); stores.cactus(s, -.38, .22, .75, 1, (.2, .4, .2))
    wall(r, 1.75, 1.35, scope); [wall(r, .62, .62, pot, f'{r.id}{k}', .8+.25*k, corner=True) for k in range(4)]; mid(r, 1.2, 1.1, lambda s, c: sofa(s, c, 0, -.05, 0, 1, p['a'], .78), clear=.6, rug=(1.1, p['a'], p['b'])); wall(r, 1.3, .32, bookcase, 1.2, 1.6, p['wood'], r.id)
    return 'BOTANY CORNER', ('THE FERN IS CALLED GERALD', 'WATER ME. NOT YOU, THE FERN', 'TALK TO THEM. THEY VOTE')[i]
def st_language(r, i, p, g):
    H = ('HELLO', 'HOLA', 'BONJOUR', 'HALLO', 'CIAO', 'MERHABA', 'JAMBO', 'SALUT', 'HEI', 'AHOJ', 'ALOHA', 'KIA ORA', 'NAMASTE', 'BEEP')
    def words(s, c, z):
        q = random.Random(i)
        for a, t in enumerate(H): x, h = -1.05+.70*(a % 4), z+.48-.30*(a//4); k = p['a'] if (a+a//4) % 2 else p['b']; bx(s, x-.32, x+.32, 0, .02, h-.12, h+.12, k); T(s, t, fitted(t, .13, .56), x, h, PAPERW, .023)
    hang(r, 2.9, words, z=1.7) or hang(r, 2.3, board, 2.2, 1., H[:4], z=1.65)
    def booth(s, c, k):
        [bx(s, e*.6-.02, e*.6+.02, 0, .85, 0, 1.45, p['a'], CLOTH) for e in (-1, 1)]; bx(s, -.58, .58, 0, .6, .70, .74, p['wood']); hit(c, -.62, .62, 0, .62, 1.45); display(s, ('log', 'comms', 'planet', 'log')[k % 4], (0, .10, 1.10), RT, UPV, .46, .30, 5); chair(s, 0, 1.02, math.pi+.2*(k % 3-1), p['b'])
        [cyl(s, (.36+e*.06, .4, .77), (.36+e*.09, .4, .77), .045, None, 12, PAINT, INKW) for e in (-1, 1)]; [cyl(s, a, b, .009, None, 5, PAINT, INKW) for a, b in (((.28, .4, .81), (.31, .4, .87)), ((.31, .4, .87), (.41, .4, .87)), ((.41, .4, .87), (.44, .4, .81)))]; sheets(s, -.2, .4, .74, 2, g)
    n = 0
    while n < 5 and wall(r, 1.28, 1.35, booth, n): n += 1
    wall(r, 1.3, .32, bookcase, 1.2, 1.4, p['wood'], r.id); mid(r, 1.7, 1.7, lambda s, c: (small_table(s, c, 0, 0, .45, .74, p['wood']), [chair(s, .72*math.cos(a), .72*math.sin(a), a+math.pi/2, p['b']) for a in (.3, 2.4, 4.5)], cabin.mug(s, .1, .2, .74, REDD), lounge.book(s, -.1, -.1, .74, .4, NAVYW)), clear=.55, rug=(.7, p['b'], p['a'])); wall(r, .6, .6, pot, r.id)
    return 'LANGUAGE ROOM', ('SPEAK UP. IN ANYTHING', 'TODAY: HOW TO APOLOGISE IN SEVEN SPACE PORTS', 'THE ROBOT IS A BEGINNER. BE KIND')[i]
def st_clocks(r, i, p, g):
    N = ('HOME', 'MARS', 'HERE', 'LUNCH', 'MUM', 'THE PAST', 'JUPITER', 'BEDTIME', 'BROKEN', 'ALSO BROKEN', 'RIGHT ONE', 'SPARE')
    def many(s, c, z, across):
        m = across
        for a in range(m*2): x, h = -(m-1)*.31+.62*(a % m), z+.36-.76*(a//m); clock(s, x, h, .24-.05*((a*3+i) % 3)*.6, (a*5+i*2) % 12, (a*17+i*11) % 60, N[(a+i*5) % 12], (DARKW, BRASSW, REDD, NAVYW)[(a+i) % 4])
    hang(r, 3.2, many, z=1.7, across=5) or hang(r, 2.0, many, z=1.7, across=3)
    def tall(s, c, k): w = shade(p['wood'], .8); bx(s, -.26, .26, 0, .32, 0, .45, w, PAINT, .02); bx(s, -.2, .2, 0, .27, .45, 1.55, w); bx(s, -.27, .27, 0, .33, 1.55, 2.1, w, PAINT, .02); bx(s, -.15, .15, .27, .275, .55, 1.48, INKW); cyl(s, (0, .29, 1.4), (0, .29, .75), .006, None, 5, PAINT, BRASSW); cyl(s, (0, .285, .72), (0, .30, .72), .07, None, 18, PAINT, BRASSW); s.mat(M.Translation((0, .29, 0))); clock(s, 0, 1.83, .2, 11, 58-k, ''); s.mat(M()); hit(c, -.26, .26, 0, .32, 2.1)
    [wall(r, .6, .36, tall, k) for k in range(2)]
    def fix(s, c): deskset(s, c, 1.7, p['wood'], p['b'], r.id); q = random.Random(i); [cyl(s, (x, y, .755), (x, y, .768), w, None, 12, PAINT, q.choice((BRASSW, STEEL, (.62, .30, .12)))) for x, y, w in [(q.uniform(-.6, .4), q.uniform(.15, .6), q.uniform(.015, .05)) for _ in range(22)]]; s.mat(M.Translation((-.3, .08, 0))); clock(s, 0, .92, .15, 4, 20, ''); s.mat(M())
    wall(r, 1.75, 1.35, fix); wall(r, 1.3, .32, bookcase, 1.2, 1.6, p['wood'], r.id); mid(r, 1.2, 1.1, lambda s, c: (sofa(s, c, 0, -.05, 0, 1, p['a'], .78), stores.brolly(s, .56, .3, 0, .4, NAVYW) if i == 1 else None), clear=.6, rug=(1.1, p['b'], p['a'])); wall(r, .5, .5, sidelamp, corner=True)
    return 'CLOCK ROOM', ('ALL CORRECT. SOMEWHERE', 'TICKING IS NOT TALKING', 'YOU ARE LATE. SO IS EVERYTHING')[i]
def st_thesis(r, i, p, g):
    def work(s, c): deskset(s, c, 1.8, p['wood'], p['b'], r.id); [tower(s, x, .28, .75, h, g) for x, h in ((-.72, .75), (-.45, .5), (.5, .35))]; [cabin.mug(s, x, y, .75, g.choice(SPINES)) for x, y in ((.3, .15), (.42, .5), (.2, .6), (-.2, .15), (.7, .55), (-.1, .6))]; display(s, 'log', (.12, .10, 1.08), RT, UPV, .42, .28, 4)
    wall(r, 1.95, 1.35, work); hang(r, 2.1, board, 2.0, 1.1, (('DAYS SINCE I STARTED', '1,204', 'PAGES: 6'), ('PLAN', '1. COFFEE  2. THINK  3. SEE 1', 'STILL AT 1'), ('MY PROOF', 'STEP 2: THEN A MIRACLE HAPPENS', 'CHECK STEP 2'))[i], col=(.80, .81, .79), rim=STEEL, ink=(.10, .16, .40))
    def cot(s, c): bx(s, -.95, .95, .08, .78, .30, .36, INKW); bx(s, -.95, .95, .06, .80, .36, .48, CREAMS, CLOTH, .04); cloth(s, lambda u, v: V((-.55+1.5*u, .02+.82*v, .50+.05*math.sin(5*u+2)*math.sin(3*v)*(1+.5*math.sin(9*v)))), 12, 8, p['a']); blob(s, (-.72, .43, .55), (.20, .28, .09), CLOTH, PAPERW, .7, 12); [bx(s, e*.8-.02, e*.8+.02, y-.02, y+.02, 0, .3, STEEL) for e in (-1, 1) for y in (.14, .72)]; hit(c, -.95, .95, .06, .8, .5); s.mat(M.Translation((.3, 1., 0)) @ M.Rotation(.5, 4, 'Z')); [bx(s, e*.09-.05, e*.09+.05, -.14, .14, 0, .06, p['b'], CLOTH, .02) for e in (-1, 1)]; s.mat(M())
    wall(r, 2.0, .85, cot); q = 0
    def heap(s, c): [tower(s, x, y, 0, h, g) for x, y, h in ((-.38, .22, 1.25), (-.08, .2, .8), (.24, .24, 1.5), (.1, .56, .45), (-.28, .6, .3))]; hit(c, -.5, .38, .05, .7, 1.1)
    for _ in range(3): q += bool(wall(r, 1.0, .8, heap, corner=True))
    wall(r, 1.3, .32, bookcase, 1.2, 2.1, p['wood'], r.id); hang(r, 1.3, cork, 1.2, .9, r.id); mid(r, 1.2, 1.1, lambda s, c: (sofa(s, c, 0, -.05, 0, 1, p['a'], .78), tower(s, 0, .1, .44, .35, g)), clear=.6, rug=(.9, p['a'], p['b']))
    return 'THESIS IN PROGRESS', ('DO NOT ASK HOW IT IS GOING', 'IT IS GOING', 'IT WAS GOING')[i]
def st_chess(r, i, p, g):
    def boardwall(s, c, z):
        q = .15; bx(s, -4*q-.08, 4*q+.08, 0, .03, z-4*q-.08, z+4*q+.08, DARKW); [quad_(s, (a-4)*q, (a-3)*q, z+(b-4)*q, z+(b-3)*q, .032, PALEW if (a+b) % 2 else (.24, .12, .06)) for a in range(8) for b in range(8)]
        k = random.Random(r.id)
        for _ in range(13): a, b = k.randrange(8), k.randrange(8); o = V(((a-3.5)*q, .034, z+(b-3.5)*q)); w = PAPERW if k.random() < .5 else INKW; cyl(s, o, o+V((0, .03, 0)), .048, .042, 14, PAINT, w)
    hang(r, 1.45, boardwall, z=1.65); hang(r, 1.7, board, 1.6, .8, (('POSTAL CHESS WITH EARTH', 'MOVE 4', 'REPLY DUE IN 31 YEARS'), ('LEAGUE TABLE', '1. THE CAT   2. MARCO', '3. THE COMPUTER, SULKING'), ('HOUSE RULE', 'IF GRAVITY FAILS', 'IT IS A DRAW'))[i])
    def game(s, c):
        bx(s, -.36, .36, -.36, .36, .70, .74, p['wood'], PAINT, .008); cyl(s, (0, 0, .03), (0, 0, .7), .04, None, 10, PAINT, INKW); cyl(s, (0, 0, 0), (0, 0, .03), .24, None, 18, PAINT, INKW); hit(c, -.36, .36, -.36, .36, .74); q = .07; k = random.Random(g.random()); bx(s, -.30, .30, -.30, .30, .74, .748, DARKW); [quad(s, (a-4)*q, (b-4)*q, (a-3)*q, (b-3)*q, .7485, PAINT, PALEW if (a+b) % 2 else (.24, .12, .06)) for a in range(8) for b in range(8)]
        for b, w in ((0, PAPERW), (1, PAPERW), (6, INKW), (7, INKW)):
            for a in range(8):
                if k.random() < .8: h = .045 if b in (1, 6) else (.055, .06, .065, .085, .095, .065, .06, .055)[a]; x, y = (a-3.5)*q, (b+(k.randrange(0, 2) if b == 1 else -k.randrange(0, 2) if b == 6 else 0)-3.5)*q; cyl(s, (x, y, .749), (x, y, .749+h*.75), .020, .009, 8, PAINT, w); blob(s, (x, y, .749+h*.82), (.012, .012, .014), PAINT, w, 1, 6)
        chair(s, 0, -.72, 0, p['a']); chair(s, 0, .72, math.pi, p['b'])
    k = 0
    while k < 3 and mid(r, 1.0, 1.95, game, clear=.55, rug=(.5, p['a'], p['b']) if k == 0 else None): k += 1
    wall(r, 1.2, .95, easychair, p['a']); wall(r, 1.3, .32, bookcase, 1.2, 1.5, p['wood'], r.id)
    def cups(s, c): w = 1.3; bx(s, -w/2, w/2, 0, .4, 0, .9, p['wood'], PAINT, .01); hit(c, -w/2, w/2, 0, .4, .9); [stores.cup(s, -.5+.2*a, .2, .9, math.pi, .22+.07*((a*2) % 3)) for a in range(6)]
    wall(r, 1.35, .42, cups); wall(r, .5, .5, sidelamp, corner=True)
    return 'CHESS CORRESPONDENCE', ('THINKING. COME BACK IN MAY', 'THE CAT IS IN THE LEAD', 'TOUCH A PIECE, MOVE IT, REGRET IT')[i]
# ================================================================== QUIET ROOMS
def settee(s, c, n, col, two): sofa(s, c, 0, .56, 0, n, col); [pillow(s, x, .36, .45, .2*x, two, .18, -.3) for x in ((n-1)*.4, -(n-1)*.4)]
def low(s, c, wood, k=0): small_table(s, c, 0, 0, .42, .36, wood); cabin.mug(s, .14, .1, .36, SPINES[k % 8]); lounge.book(s, -.12, -.06, .36, .5, SPINES[(k+3) % 8])
def qu_fish(r, i, p, g):
    def tank(s, c, w):
        q = random.Random(r.id); bx(s, -w/2-.05, w/2+.05, 0, .62, 0, .72, shade(p['wood'], .7), PAINT, .01); bx(s, -w/2-.05, w/2+.05, 0, .62, 1.82, 2.0, shade(p['wood'], .7), PAINT, .01); quad_(s, -w/2, w/2, .72, 1.82, .02, (.04, .16, .24)); bx(s, -w/2, w/2, .02, .56, .72, .80, (.62, .52, .32)); bx(s, -w/2, w/2, .30, .34, 1.795, 1.815, OFF, STRIP); hit(c, -w/2, w/2, 0, .6, 2.); [bx(s, e*(w/2+.02)-.03, e*(w/2+.02)+.03, .54, .60, .72, 1.82, BRASSW) for e in (-1, 1)]
        s.face([(w/2, .57, .72), (-w/2, .57, .72), (-w/2, .57, 1.82), (w/2, .57, 1.82)], GLASS, OFF)
        for _ in range(int(w*6)): x, y = q.uniform(-w/2+.1, w/2-.1), q.uniform(.1, .45); h = q.uniform(.2, .8); a = q.uniform(-.08, .08); s.face([(x+.03, y, .8), (x-.03, y, .8), (x-.012+a, y, .8+h), (x+a, y, .82+h)], CLOTH, shade((.10, .36, .14), q.uniform(.6, 1.5)))
        for _ in range(int(w*7)):
            x, y, z = q.uniform(-w/2+.2, w/2-.2), q.uniform(.16, .46), q.uniform(.95, 1.68); e = q.choice((-1, 1)); f = q.uniform(.6, 1.4); k = q.choice(((.90, .34, .04), (.92, .70, .10), (.20, .48, .80), (.82, .82, .80), (.70, .10, .30))); blob(s, (x, y, z), (.075*f, .018*f, .04*f), PAINT, k, 1, 10); s.face([(x-e*.065*f, y, z), (x-e*.12*f, y, z+.045*f), (x-e*.12*f, y, z-.045*f)][::-e], PAINT, k); cyl(s, (x+e*.045*f, y+.012*f, z+.01), (x+e*.045*f, y+.017*f, z+.01), .007*f, None, 6, PAINT, INKW)
        [blob(s, (q.uniform(-w/2+.2, w/2-.2), q.uniform(.15, .45), .82), (.12, .09, .08), PAINT, (.34, .33, .34), 1, 8) for _ in range(5)]; s.mat(M.Translation((w*.25, .32, .80)) @ M.Rotation(.3, 4, 'Y')); ship(s, 0, 0, .1, .55, (.4, .36, .3), 3); s.mat(M())
    wall(r, 3.2, .66, tank, 3.0) or wall(r, 2.2, .66, tank, 2.0); wall(r, 2.9, 1.1, settee, 3, p['a'], p['b']) or wall(r, 2.1, 1.1, settee, 2, p['a'], p['b']); mid(r, .85, .85, low, p['wood'], i, clear=.6, rug=(1.5, p['a'], p['b'])); wall(r, 1.2, 1.1, easychair, p['b']); wall(r, .5, .5, sidelamp, corner=True); wall(r, .6, .6, pot, r.id)
    return 'FISH ROOM', ('THEY HAVE HEARD ENOUGH', 'THE BLUE ONE IS IN CHARGE', 'NO FISHING. NOT EVEN AS A JOKE')[i]
def qu_pillows(r, i, p, g):
    Q = ((.62, .24, .14), (.70, .50, .16), (.18, .34, .40), (.44, .22, .36), (.60, .56, .46), (.24, .36, .20))
    def den(s, c):
        cyl(s, (0, 0, 0), (0, 0, .12), 1.25, None, 32, CLOTH, p['a']); hit(c, -.9, .9, -.9, .9, .12); q = random.Random(r.id)
        for k in range(20): a = k*2.4; w = 1.0*math.sqrt((k+.6)/20); h = q.uniform(.17, .28); s.mat(M.Translation((w*math.cos(a), w*math.sin(a), .16+q.uniform(0, .10))) @ M.Rotation(q.uniform(0, 6), 4, 'Z') @ M.Rotation(q.uniform(-.4, .4), 4, 'X')); blob(s, (0, 0, 0), (h, h, .075), CLOTH, q.choice(Q), .62, 10)
        s.mat(M())
    mid(r, 2.4, 2.4, den, clear=.3, rug=(.8, p['b'], p['a'])); [wall(r, 1.05, 1.0, lambda s, c, k: (bean(s, c, 0, .5, Q[k]), hit(c, -.4, .4, .1, .9, .4)), k) for k in range(3)]; [wall(r, .5, .5, sidelamp, Q[k], corner=True) for k in range(2)]; wall(r, 1.3, .32, bookcase, 1.2, .9, p['wood'], r.id); hang(r, .7, picture, r.id)
    def lights(s, c, z):
        q = [V((-1.3+.26*k, .03, z-.18*math.sin(math.pi*((k*.2) % 1)))) for k in range(11)]; [cyl(s, a, b, .004, None, 4, PAINT, INKW, False) for a, b in zip(q, q[1:])]; [blob(s, a-V((0, 0, .03)), (.022, .022, .03), (FLAME, BAY)[k % 2], OFF, 1, 6) for k, a in enumerate(q)]
    hang(r, 2.7, lights, z=2.35); hang(r, 2.7, lights, z=2.35)
    return 'PILLOW ROOM', ('SHOES OFF. BRAIN OPTIONAL', 'PILLOW COUNT: 20. PLEASE RETURN', 'BUILT BY ENGINEERS. LOAD TESTED')[i]
def qu_sand(r, i, p, g):
    def bed(s, c, w, d):
        [bx(s, e*(w/2)-.06, e*(w/2)+.06, -d/2-.06, d/2+.06, 0, .34, p['wood']) for e in (-1, 1)]; [bx(s, -w/2, w/2, e*(d/2)-.06, e*(d/2)+.06, 0, .34, p['wood']) for e in (-1, 1)]; hit(c, -w/2, w/2, -d/2, d/2, .34); S_ = [(-w*.24, d*.12, .30), (w*.2, -d*.16, .24), (w*.33, d*.24, .15)]
        def f(u, v):
            x, y = (u-.5)*(w-.12), (v-.5)*(d-.12); k = min(((math.hypot(x-a, y-b)-h) for a, b, h in S_)); return V((x, y, .26+.014*math.cos((k if k < .34 else y)*2*math.pi/.13)))
        surf(s, f, int(w*20), int(d*32), CLOTH, (.74, .66, .50)); q = random.Random(r.id)
        for a, b, h in S_: blob(s, (a, b, .28), (h*.8, h*.62, h*q.uniform(.7, 1.3)), PAINT, shade((.26, .27, .27), q.uniform(.8, 1.3)), .85, 12, q.uniform(0, 3))
        cyl(s, (w/2-.2, -d/2, .37), (w/2+.0, d/2-.4, .37), .014, None, 8, PAINT, PALEW); bx(s, w/2-.17, w/2+.18, d/2-.42, d/2-.38, .33, .40, PALEW); stores.duck(s, -w*.05, -d*.32, .28, 1.)
    mid(r, 3.0, 1.9, bed, 2.8, 1.7, clear=.62) or mid(r, 2.2, 1.4, bed, 2.0, 1.2, clear=.55); k = 0
    while k < 3 and wall(r, 1.75, .5, lambda s, c: (bx(s, -.85, .85, .04, .46, .36, .43, p['wood'], PAINT, .01), [bx(s, e*.7-.04, e*.7+.04, .08, .42, 0, .36, shade(p['wood'], .7)) for e in (-1, 1)], bx(s, -.8, .8, .06, .44, .43, .49, p['a'], CLOTH, .02), hit(c, -.85, .85, .04, .46, .49))): k += 1
    [wall(r, .62, .62, pot, f'{r.id}{k}', 1.3, corner=True) for k in range(2)]; hang(r, .7, picture, r.id); hang(r, .7, picture, r.id+'b')
    return 'SAND GARDEN', ('DO NOT RAKE. IT IS FINISHED', 'THE DUCK IS PART OF IT', 'NOT A LITTER BOX. LOOKING AT YOU, CAT')[i]
def qu_faiths(r, i, p, g):
    def niche(s, c, z):
        w = 1.7; n = 20; A = [(w/2*math.cos(math.pi*k/n), 1.55+w/2*math.sin(math.pi*k/n)) for k in range(n+1)]; out = [(w/2, .35)]+A+[(-w/2, .35)]; s.face([(x, .02, h) for x, h in out][::1], PAINT, shade(p['b'], .6)); s.f[-1] = s.f[-1][::-1] if (s.v[-1]-s.v[-2]).cross(s.v[-2]-s.v[-3]).y > 0 else s.f[-1]
        for (a, b), (d, e) in zip(out, out[1:]): cyl(s, (a, .05, b), (d, .05, e), .035, None, 8, PAINT, BRASSW)
        for k in range(7): x = -.6+.2*k; h = (.14, .2, .26, .32, .26, .2, .14)[k]; bx(s, x-.045, x+.045, .03, .12, .52, .52+h, PAPERW); blob(s, (x, .075, .56+h), (.016, .016, .032), FLAME, OFF, 1, 6)
        bx(s, -w/2, w/2, 0, .16, .46, .52, p['wood'])
        for k in range(12): a = math.pi*2*k/12; o = V((0, .035, 1.55)); d = V((math.cos(a), 0, math.sin(a))); cyl(s, o+d*.2, o+d*(.5 if k % 2 else .38), .012, None, 5, BAY, OFF)
        cyl(s, (0, .02, 1.55), (0, .05, 1.55), .14, None, 24, BAY, OFF)
    e = hang(r, 1.85, niche); k = 0
    if e:
        m = e['a']+e['t']*e['L']/2; P = r.poly.buffer(-.5, join_style=2)
        for row in range(4):
            for a in range(-3, 4):
                o = m+e['t']*a*.95+e['n']*(1.75+1.45*row); q = Polygon([tuple(o+e['t']*x*.36+e['n']*y*.62) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                if k < 9 and P.contains(q) and not any(q.intersects(u) for u in r.used): carpet(r, o, e['t'], e['n'], .72, 1.2, (p['a'], p['b'], REDD, NAVYW)[(a+row+i) % 4], (.66, .52, .22)); k += 1
    def shoes(s, c): bx(s, -.6, .6, 0, .32, .30, .34, p['wood']); bx(s, -.6, .6, 0, .32, .02, .06, p['wood']); [bx(s, e*.6-.02, e*.6+.02, 0, .32, 0, .6, p['wood']) for e in (-1, 1)]; hit(c, -.6, .6, 0, .32, .6); [bx(s, x+f*.055-.045, x+f*.055+.045, .04, .29, z, z+.085, g.choice(SPINES), CLOTH, .025) for x in (-.42, -.14, .14, .42) for z in (.06, .34) if g.random() < .8 for f in (-1, 1)]
    wall(r, 1.3, .36, shoes); wall(r, 1.3, .32, bookcase, 1.2, 1.2, p['wood'], r.id, .97, False); [wall(r, .62, .62, pot, f'{r.id}{k}', 1.1, corner=True) for k in range(2)]; [wall(r, .56, .6, lambda s, c: (chair(s, 0, .3, 0, p['a'], p['wood']), hit(c, -.2, .2, .1, .5, .45))) for _ in range(4)]
    return 'ROOM FOR EVERY BELIEF', ('AND FOR NONE. SIT DOWN', 'ALL DIRECTIONS WORK. WE TURN', 'THE UNIVERSE LISTENS. WE DO TOO')[i]
def qu_fire(r, i, p, g):
    def hearth(s, c):
        B = ((.34, .12, .07), (.30, .10, .06), (.38, .15, .09)); q = random.Random(4)
        for z in range(19):
            for a in range(9):
                x0 = -1.0+a*.235-(.118 if z % 2 else 0); x1 = x0+.225; x0, x1 = max(-1., x0), min(1., x1)
                if x1-x0 < .03: continue
                if z*.115 < .92 and x1 > -.55 and x0 < .55:
                    if x0 < -.55: x1 = -.55
                    elif x1 > .55: x0 = .55
                    else: continue
                if x1-x0 > .03: bx(s, x0, x1, .02, .40, .02+z*.115, .125+z*.115, q.choice(B))
        bx(s, -1.02, 1.02, 0, .03, 0, 2.2, (.36, .34, .31)); bx(s, -1.15, 1.15, 0, .50, 1.36, 1.44, p['wood'], PAINT, .01); bx(s, -1.1, 1.1, .4, .9, 0, .05, (.30, .30, .31)); hit(c, -1., 1., 0, .42, 2.2); hit(c, -1.1, 1.1, 0, .9, .05); quad_(s, -.55, .55, .02, .92, .035, (.03, .02, .02))
        for a in range(4): cyl(s, (-.36, .16+.07*a, .10+.06*(a % 2)), (.36, .20+.05*a, .12+.06*(a % 2)), .045, None, 9, PAINT, (.16, .08, .04))
        for a in range(9): x = -.30+.075*a; h = (.16, .28, .22, .40, .30, .44, .24, .30, .14)[a]; cyl(s, (x, .22, .16), (x+.02*(-1)**a, .24, .16+h), .05, .002, 6, (FLAME, EMBER)[a % 3 == 0], OFF, False)
        [stores.cup, stores.gnome, stores.duck][i](s, -.8, .28, 1.44, math.pi); ship(s, .2, .26, 1.60, .5, (.45, .40, .30), 3); cyl(s, (.2, .26, 1.44), (.2, .26, 1.56), .02, None, 6, PAINT, BRASSW); clock_ = (s.mat(M.Translation((-.35, .2, 0))), clock(s, 0, 1.58, .12, 7, 45, ''), s.mat(M())); bx(s, .75, 1.0, .5, .8, .05, .35, (.30, .20, .10)); [cyl(s, (.80+.06*(a % 3), .48, .32+.07*(a//3)), (.80+.06*(a % 3), .84, .32+.07*(a//3)), .034, None, 8, PAINT, (.34, .20, .10)) for a in range(6)]
    wall(r, 2.3, .95, hearth)
    def pair(s, c): [sofa(s, c, e*.85, -.1, -e*.45, 1, (p['a'], p['b'])[e > 0], .74) for e in (-1, 1)]; small_table(s, c, 0, .35, .27, .48, p['wood']); cabin.mug(s, .08, .38, .48, REDD); cabin.mug(s, -.1, .3, .48, NAVYW)
    mid(r, 2.8, 1.3, pair, clear=.55, rug=(.9, p['b'], p['a'])); wall(r, 2.1, 1.1, settee, 2, p['a'], p['b']); wall(r, 1.3, .32, bookcase, 1.2, 2.1, p['wood'], r.id); wall(r, .5, .5, sidelamp, corner=True); hang(r, .7, picture, r.id)
    return 'FIRESIDE', ('NO LOGS. NO FIRE. STILL COSY', 'CRACKLE: CHANNEL 3', 'THE FIRE BRIGADE KNOWS. LEAVE IT ON')[i]
def qu_rain(r, i, p, g):
    def window(s, c, z, wide):
        w = wide
        q = random.Random(r.id); h = 1.35; bx(s, -w/2, w/2, 0, .02, z-h/2, z+h/2, (.10, .15, .20)); quad_(s, -w/2, w/2, z-h/2, z-h/2+.38, .022, (.07, .13, .08)); [blob(s, (q.uniform(-w/2+.2, w/2-.2), .02, z-h/2+q.uniform(.25, .45)), (q.uniform(.12, .28), .012, q.uniform(.12, .3)), CLOTH, shade((.06, .14, .07), q.uniform(.8, 1.5)), 1, 9) for _ in range(int(w*5))]; bx(s, -.5, .1, .02, .03, z-h/2+.2, z-h/2+.5, (.22, .12, .08)); s.face([(.15, .031, z-h/2+.5), (-.55, .031, z-h/2+.5), (-.2, .031, z-h/2+.72)], PAINT, (.14, .08, .06)); quad_(s, -.3, -.18, z-h/2+.3, z-h/2+.42, .032, OFF, BAY)
        for _ in range(int(w*44)): x, y, l = q.uniform(-w/2+.05, w/2-.05), q.uniform(z-h/2+.2, z+h/2-.05), q.uniform(.05, .17); s.face([(x+.003, .036, y-l), (x-.003, .036, y-l), (x+.02, .036, y), (x+.026, .036, y)], PAINT, (.42, .52, .60))
        s.face([(w/2, .05, z-h/2), (-w/2, .05, z-h/2), (-w/2, .05, z+h/2), (w/2, .05, z+h/2)], GLASS, OFF); [bx(s, x-.03, x+.03, 0, .07, z-h/2, z+h/2, PAPERW) for x in (-w/2, 0, w/2)]; [bx(s, -w/2-.03, w/2+.03, 0, .07 if a else .2, y-.03, y+.03, PAPERW) for a, y in ((0, z-h/2), (1, z), (1, z+h/2))]; stores.cactus(s, w/2-.3, .13, z-h/2+.03, 0); [cloth(s, lambda u, v, e=e: V((e*(w/2+.12)+(u-.5)*.42, .09+.03*math.sin(u*22), z+h/2+.12-(h+.5)*v)), 14, 3, p['a']) for e in (-1, 1)]; cyl(s, (-w/2-.4, .09, z+h/2+.13), (w/2+.4, .09, z+h/2+.13), .015, None, 8, PAINT, BRASSW)
    hang(r, 3.3, window, z=1.72, wide=2.4) or hang(r, 2.5, window, z=1.72, wide=1.6)
    def stand(s, c): cyl(s, (0, .22, 0), (0, .22, .5), .15, .17, 16, PAINT, BRASSW, True); [stores.brolly(s, .07*math.cos(a), .22+.07*math.sin(a), .10, a, (REDD, NAVYW, (.66, .48, .08), LEAFG)[k], .10) for k, a in enumerate((0, 1.6, 3.1, 4.7))]; hit(c, -.16, .16, .06, .38, .8)
    wall(r, .45, .42, stand); mid(r, 2.1, 1.1, lambda s, c: (sofa(s, c, 0, -.05, 0, 2, p['a']), pillow(s, .4, -.2, .45, .1, p['b'], .18, -.3)), clear=.6, rug=(1., p['b'], p['a'])); wall(r, 1.2, 1.1, easychair, p['b']); wall(r, 1.3, .32, bookcase, 1.2, 1.2, p['wood'], r.id); wall(r, .5, .5, sidelamp, corner=True); wall(r, .6, .6, pot, r.id)
    return 'RAIN ROOM', ('RAIN: 2 TO 4. BRING NOTHING', 'YOU MISSED WEATHER. SO DID WE', 'THUNDER ON REQUEST. ASK NICELY')[i]
def qu_naps(r, i, p, g):
    def hammock(s, c, k):
        col = (p['a'], p['b'], (.62, .56, .44))[k % 3]; [bx(s, e*1.45-.05, e*1.45+.05, -.05, .05, 0, 1.75, p['wood'], PAINT, .01) for e in (-1, 1)]; [bx(s, e*1.45-.05, e*1.45+.05, -.40, .40, 0, .07, p['wood']) for e in (-1, 1)]; bx(s, -1.45, 1.45, -.04, .04, 0, .06, p['wood']); f = lambda u, v: V(((u-.5)*2.1, (v-.5)*.9*(.35+.65*math.sin(math.pi*min(1, max(0, .08+.84*u)))), 1.12-.52*math.sin(math.pi*u)**.8+.26*(2*v-1)**2*math.sin(math.pi*u))); cloth(s, f, 14, 8, col); [cyl(s, f(u, v), (e*1.42, 0, 1.55), .005, None, 4, PAINT, PAPERW, False) for u, e in ((0, -1), (1, 1)) for v in (0, .33, .67, 1)]; blob(s, (-.62, 0, .82), (.16, .24, .07), CLOTH, PAPERW, .7, 10); [hit(c, *(x if e > 0 else (-x[1], -x[0], *x[2:])), h) for e in (-1, 1) for x, h in (((1.38, 1.52, -.4, .4), 1.7),)]; box(c, (0, 0, .7), (2., .7, .5))
        if k == 0 and i == 1: cabin.cat(s, .45, 0, .60)
    k = 0
    while k < 3 and mid(r, 3.05, .9, hammock, k, clear=.5): k += 1
    if not k: wall(r, 2.1, 1.1, settee, 2, p['a'], p['b'])
    def locker(s, c): [bx(s, -.6+.4*a, -.22+.4*a, 0, .4, .1+.45*b, .52+.45*b, (p['a'], p['b'], CREAMS)[(a+b) % 3], PAINT, .01) for a in range(3) for b in range(3)]; bx(s, -.62, .60, 0, .38, 0, 1.47, INKW); hit(c, -.62, .62, 0, .4, 1.47); stores.duck(s, 0, .2, 1.47, math.pi, 1.6)
    wall(r, 1.3, .44, locker); hang(r, .8, lambda s, c, z: clock(s, 0, z, .28, 2, 20, 'WAKE UP'), z=1.85); wall(r, 1.2, 1.1, easychair, p['a']); wall(r, .6, .6, pot, r.id); wall(r, .5, .5, sidelamp, (.24, .34, .52), corner=True); hang(r, .7, picture, r.id)
    return 'NAP ROOM', ('20 MINUTES. WE COUNT', 'DO NOT WAKE THE CAT', 'SNORING IS A FREE COUNTRY')[i]
def qu_tea(r, i, p, g):
    def tea(s, c):
        for a in range(-2, 2): [bx(s, .62*a+.005, .62*a+.615, y0+.005, y0+1.205, 0, .05, (.58, .56, .32) if (a+(y0 > -1)) % 2 else (.54, .52, .30), CLOTH) for y0 in (-1.2, 0.)]
        bx(s, -1.27, 1.27, -1.23, 1.23, 0, .045, DARKW); bx(s, -.55, .55, -.38, .38, .31, .36, p['wood'], PAINT, .008); [bx(s, e*.45-.03, e*.45+.03, f*.28-.03, f*.28+.03, .05, .31, p['wood']) for e in (-1, 1) for f in (-1, 1)]; hit(c, -1.27, 1.27, -1.23, 1.23, .05); hit(c, -.55, .55, -.38, .38, .36)
        [bx(s, x-.23, x+.23, y-.23, y+.23, .05, .13, k, CLOTH, .035) for x, y, k in ((0, .72, p['a']), (0, -.72, p['b']), (.88, 0, p['a']), (-.88, 0, p['b']))]; blob(s, (0, 0, .43), (.085, .085, .065), PAINT, (.10, .22, .20), 1, 14); cyl(s, (.07, 0, .43), (.15, 0, .48), .014, .010, 8, PAINT, (.10, .22, .20)); cyl(s, (0, 0, .49), (0, 0, .51), .02, None, 8, PAINT, BRASSW); [cyl(s, (x, y, .36), (x, y, .41), .026, .034, 10, PAINT, PAPERW) for x, y in ((.25, .2), (-.25, .2), (.3, -.18), (-.28, -.2))]; cyl(s, (.35, .02, .36), (.35, .02, .37), .075, None, 14, PAINT, NAVYW); [blob(s, (.35+.03*math.cos(a), .02+.03*math.sin(a), .385), (.02, .02, .014), CLOTH, (.60, .40, .18), 1, 6) for a in (0, 2, 4)]
        cyl(s, (0, 0, 2.1), (0, 0, 2.42), .26, None, 20, BAY, OFF, False); [cyl(s, (0, 0, z), (0, 0, z+.02), .268, None, 20, PAINT, DARKW) for z in (2.09, 2.41)]; cyl(s, (0, 0, 2.42), (0, 0, 3.38), .006, None, 5, PAINT, INKW)
    mid(r, 2.6, 2.5, tea, clear=.3)
    def screen_(s, c): [(bx(s, x-.29, x+.29, .10, .13, .04, 1.75, PAPERW), [bx(s, x+a-.012, x+a+.012, .125, .145, .04, 1.75, DARKW) for a in (-.28, -.09, .09, .28)], [bx(s, x-.29, x+.29, .125, .145, z-.012, z+.012, DARKW) for z in (.05, .45, .88, 1.31, 1.74)]) for x in (-.6, 0, .6)]; hit(c, -.9, .9, .08, .15, 1.75)
    wall(r, 1.9, .2, screen_); wall(r, 1.9, .2, screen_)
    def cupboard(s, c): bx(s, -.7, .7, 0, .42, 0, .85, p['wood'], PAINT, .01); [bx(s, e*.34-.32, e*.34+.32, .42, .435, .08, .78, shade(p['wood'], 1.2)) for e in (-1, 1)]; hit(c, -.7, .7, 0, .42, .85); [cyl(s, (-.55+.16*a, .2, .85), (-.55+.16*a, .2, .85+.14+.03*(a % 2)), .055, None, 12, PAINT, SPINES[a]) for a in range(5)]; blob(s, (.45, .2, .97), (.11, .11, .11), PAINT, STEEL, 1, 14); cyl(s, (.45, .2, 1.07), (.45, .2, 1.1), .03, None, 8, PAINT, INKW)
    wall(r, 1.45, .46, cupboard); [wall(r, .62, .62, pot, f'{r.id}{k}', 1.2, corner=True) for k in range(2)]; hang(r, .7, picture, r.id); wall(r, 1.75, .5, lambda s, c: (bx(s, -.8, .8, .04, .46, 0, .40, p['wood'], PAINT, .01), bx(s, -.78, .78, .05, .45, .40, .47, p['a'], CLOTH, .02), hit(c, -.8, .8, .04, .46, .47)))
    return 'TEA ROOM', ('TEA FIXES 9 OF 10 LEAKS', 'STIR CLOCKWISE. WE ARE TURNING ENOUGH', 'MILK FIRST? OUT')[i]
def qu_cats(r, i, p, g):
    def tree(s, c, k): h = 1.5+.3*k; [cyl(s, (x, y, 0), (x, y, z), .05, None, 12, CLOTH, (.60, .48, .30)) for x, y, z in ((-.2, .3, h), (.25, .35, h*.6))]; bx(s, -.45, .45, .05, .65, 0, .06, p['a'], CLOTH, .015); cyl(s, (-.2, .3, h), (-.2, .3, h+.05), .24, None, 18, CLOTH, p['a']); cyl(s, (.25, .35, h*.6), (.25, .35, h*.6+.05), .23, None, 18, CLOTH, p['b']); cabin.cat(s, -.2, .3, h+.05); k and cabin.cat(s, .25, .35, h*.6+.05); cyl(s, (.4, .35, h*.6), (.4, .35, h*.6-.25), .003, None, 4, PAINT, PAPERW, False); blob(s, (.4, .35, h*.6-.27), (.03, .03, .03), CLOTH, REDD, 1, 6); hit(c, -.4, .4, .08, .6, h)
    wall(r, 1.0, .72, tree, 0); wall(r, 1.0, .72, tree, 1)
    def couch(s, c): settee(s, c, 2, p['a'], p['b']); cabin.cat(s, .1, .62, .43)
    wall(r, 2.1, 1.1, couch)
    def rugcats(s, c): blob(s, (0, 0, .07), (.42, .42, .10), CLOTH, p['b'], .8, 16); cabin.cat(s, 0, 0, .13); [blob(s, (x, y, .035), (.035, .035, .035), CLOTH, k, 1, 8) for x, y, k in ((.7, .2, REDD), (-.6, .4, NAVYW), (.3, -.6, (.7, .5, .1)))]; [cyl(s, (x, -.75, 0), (x, -.75, .05), .10, .08, 16, PAINT, PAPERW) for x in (-.5, -.25)]
    mid(r, 1.4, 1.4, rugcats, clear=.55, rug=(.9, p['a'], p['b']))
    def path(s, c, z): [(bx(s, x-.2, x+.2, 0, .26, z+d-.03, z+d, p['wood']), quad(s, x-.17, .03, x+.17, .23, z+d+.002, CLOTH, p['a'])) for x, d in ((-.9, -.1), (-.3, .25), (.3, .55), (.9, .2))]; cabin.cat(s, .3, .14, z+.555)
    wall(r, 2.4, .3, path, z=1.5); hang(r, 1.7, board, 1.6, .8, (('STAFF ON DUTY', 'MIAU  -  PATCH  -  ADMIRAL', 'SLEEPING: ALL'), ('CAT OF THE MONTH', 'ADMIRAL', 'AGAIN. NO COMMENT'), ('RULES', '1. THEY COME TO YOU', '2. THEY DO NOT'))[i]); wall(r, 1.2, 1.1, easychair, p['b']); wall(r, .5, .5, sidelamp, corner=True)
    return 'CAT ROOM', ('THE CAT IS WORKING. PLEASE WAIT', 'KNOCK. THEN APOLOGISE', 'PURRING: 26 HERTZ. ENGINES: JEALOUS')[i]
# ================================================================== WHO GETS WHAT
STUDY = [st_charts, st_school, st_writer, st_library, st_models, st_botany, st_language, st_clocks, st_thesis, st_chess]; QUIET = [qu_fish, qu_pillows, qu_sand, qu_faiths, qu_fire, qu_rain, qu_naps, qu_tea, qu_cats]; PLACE = {}
NEEDS = {st_school: 40, st_library: 34, st_models: 34, qu_naps: 33, qu_sand: 30, qu_tea: 25, qu_faiths: 30, st_chess: 24, st_charts: 27, qu_pillows: 24}      # m2; a kind that needs room goes to the larger rooms first
def deal(plan):
    """a kind for every room: the big kinds first into the big rooms, no more than three of a kind, the same kind never twice on one deck if that can be helped"""
    for typ, kinds in (('Study', STUDY), ('Quiet room', QUIET)):
        area = lambda r: Polygon([(p[0], p[2]) for p in r['footprint']]).area; rs = sorted((r for r in plan if r['type'] == typ), key=area); jobs = sorted([(NEEDS.get(k, 0), n, i, k) for i in range(3) for n, k in enumerate(kinds)][:len(rs)], key=lambda j: (-j[0], j[2], j[1])); had = {}
        for need, n, i, k in jobs:
            ok = [r for r in rs if area(r) >= need-.5] or rs[-1:]; r = min(ok, key=lambda r: ((r['deck'], n) in had, rs.index(r))); had[r['deck'], n] = 1; rs.remove(r); PLACE[r['id']] = (k, i)
def floor(r, p=None):
    """floor boards along the longest wall"""
    p = p or PAL[PLACE[r.id][1]]; e = max(r.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; g = random.Random(r.id); N = [(V(q)-e['a']).dot(n) for q in r.poly.exterior.coords]; y = min(N)
    while y < max(N):
        q = Polygon([tuple(e['a']+t*a+n*b) for a, b in ((-40, y+.006), (40, y+.006), (40, y+.274), (-40, y+.274))]).intersection(r.poly); y += .28
        for f in getattr(q, 'geoms', [q]):
            if f.is_empty or f.geom_type != 'Polygon': continue
            f = [V((*c, r.z)) for c in list(f.exterior.coords)[:-1]]; r.s.face(f if sum(a.x*b.y-b.x*a.y for a, b in zip(f, f[1:]+f[:1])) > 0 else f[::-1], PAINT, shade(p['wood'], g.uniform(.50, .72)))
    q = [V((*c, r.z-.004)) for c in list(r.poly.exterior.coords)[:-1]]; r.s.face(q if sum(a.x*b.y-b.x*a.y for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1], PAINT, INKW)
def panels(r, w, u0, u1, H, p=None):
    """wooden panels up to the rail, paint over it, a second rail for pictures"""
    p = p or PAL[PLACE[r.id][1]]; k = shade(p['wood'], .72); n = max(1, round((u1-u0)/.62)); d = (u1-u0)/n; m = min(.07, d*.2); w(u0, u1, 0, .16, shade(k, .55), PAINT); w(u0, u1, 1.02, 1.10, shade(k, .7), PAINT); w(u0, u1, 1.10, 2.62, None, SKIN); w(u0, u1, 2.62, 2.68, shade(k, .7), PAINT); w(u0, u1, 2.68, H, shade(p['w'], 1.18), SKIN)
    for i in range(n): a, b = u0+i*d, u0+(i+1)*d; w(a, a+m, .16, 1.02, k, PAINT); w(b-m, b, .16, 1.02, k, PAINT); w(a+m, b-m, .16, .26, k, PAINT); w(a+m, b-m, .92, 1.02, k, PAINT); w(a+m, b-m, .26, .92, shade(k, 1.28), PAINT)
def tint(r): return PAL[PLACE[r.id][1]]['w'] if r.id in PLACE else None
def fit(r):
    k, i = PLACE[r.id]; g = random.Random(r.id); d = r.door
    if d:                                                                                # the name hangs beside the door, inside
        r.used.append(Polygon([tuple(d[0]+V((-d[1].y, d[1].x))*x+d[1]*y) for x, y in ((-.85, -.1), (.85, -.1), (.85, 1.7), (-.85, 1.7))]))
    n0 = len(r.s.f); big, small = k(r, i, PAL[i], g); hang(r, 1.55, plaque, big, small, PAL[i]['a'], z=1.75) or hang(r, .95, plaque, big, small, PAL[i]['a'], z=1.75, wide=.9)
    P = PAL[i]; A = r.poly.area                                                          # what a large room still has space for
    def talk(s, c): small_table(s, c, 0, 0, .40, .74, P['wood']); cabin.mug(s, .1, .15, .74, REDD); sheets(s, -.1, -.05, .74, 3, g); [chair(s, .68*math.cos(a), .68*math.sin(a), a+math.pi/2, P['b']) for a in (.4, 2.5, 4.6)]
    if A > 38: mid(r, 1.6, 1.6, talk, clear=.6, rug=(.5, P['b'], P['a']))
    if A > 30: wall(r, 1.3, .32, bookcase, 1.2, 1.5, P['wood'], r.id+'x', .8)
    if A > 42: wall(r, 1.2, 1.1, easychair, P['a'], corner=True)
    for j in range(int(A/14)): hang(r, .7, picture, f'{r.id}{j}', z=1.72)
    for j in range(int(A/22)): wall(r, .62, .62, pot, f'{r.id}p{j}', 1.2, corner=True)
    return k.__name__, sum(len(f)-2 for f in r.s.f[n0:])
