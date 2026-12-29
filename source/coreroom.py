"""Shell and helpers for the rooms inside the command tower, which have no windows.
Room space: x along the corridor wall, y from the corridor (-HY) to the back wall (+HY), z up. The door is at the middle of the corridor wall."""
import cabin, stores, mach, hydro
from mess import *
from office import local, sheet, pile, carton, terminal, swivel
from medbay import limb, castor, bottle
from lounge import extrude, arc, pad, cloth, pillow, sofa, book
from gym import tube, ring, bucket, towel
from mach import label, hazard, rev, bolts, flange, railing, cone, helmet, spanner, board
from reactor import pipe, wheel, gauge
from stores import lob, torus, slab, can, on, duck, pallet
D2 = lambda a: V((math.cos(a), math.sin(a), 0)); T = lambda x, y, a=0., z=0.: M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z')
WALNUT = (.25, .13, .06); PLY = (.52, .37, .20); BRASS = (.52, .35, .11); GRAPH = (.10, .11, .13); PAPER = (.82, .79, .68); CARD = (.47, .32, .17); COPPER = (.62, .27, .11); IVORY = (.80, .76, .64)
class At:
    """draws into section s from another frame, so parts made for one room can stand anywhere in another"""
    def __init__(q, s, m): q.__dict__.update(s=s, b=m, i=m.inverted()); s.mat(m)
    def __getattr__(q, n): return q.i @ q.s.M if n == 'M' else getattr(q.s, n)
    def mat(q, m): q.s.mat(q.b @ m); return q
def put(f, s, col, m, *a, **k):
    """f(s, col, ...) or, with col None, f(s, ...), drawn at m"""
    A = At(s, m); f(*((A, At(col, m)) if col else (A,)), *a, **k); s.mat(M()); col and col.mat(M())
def side(w, u, HX, HY):
    """frame on a wall: x to the right as you face it, y into the wall, z up; u = place along the ship axis of that wall"""
    return {'N': T(u, HY-.08), 'E': T(HX-.05, u, -math.pi/2), 'W': T(-HX+.05, u, math.pi/2), 'S': T(u, -HY+.06, math.pi)}[w]
def shell(s, col, HX, HY, c=CREAM, dado=(.30, .33, .36), trim=OCH, floor=(FLOOR, WARM), mat=SKIN, roof=(STEEL, GREY, GUN), pipes=(), step=2.4, rail=1.04):
    for t in (s, col): t.face([(-HX, -HY, 0), (HX, -HY, 0), (HX, HY, 0), (-HX, HY, 0)], *floor)
    w, h = DW; y = -HY+.06; wall(s, col, 'y', -HY, .06, -HX, HX, 0, CEIL, [(-w, w, 0, h)], mat, c); wall(s, col, 'y', HY-.08, .08, -HX, HX, 0, CEIL, (), mat, c)
    for x in (1, -1): wall(s, col, 'x', x*HX-(.05 if x > 0 else 0), .05, -HY, HY, 0, CEIL, (), mat, c)
    for k in (-1, 1): solid(s, col, (min(k*w, k*(w+.16)), y, 0), (max(k*w, k*(w+.16)), y+.07, h+.14), PAINT, trim); keys(s, (k*(w+.36), y, 1.30), F_N, UP, .16, .20, 3, 4, .35); box(s, (k*(w+.36), y+.012, 1.47), (.16, .024, .04), GREEN)
    box(s, (0, y+.035, h+.25), (2*w+.32, .07, .24), PAINT, trim); text(s, 'CORRIDOR', .13, (0, y+.072, h+.25), F_N, UP, PAINT, BLK, 2)
    for m, L in ((side('N', 0, HX, HY), 2*HX-.1), (side('E', 0, HX, HY), 2*HY-.14), (side('W', 0, HX, HY), 2*HY-.14)): s.mat(m); box(s, (0, -.012, rail/2), (L, .024, rail), PAINT, dado); box(s, (0, -.022, rail+.02), (L, .044, .05), PAINT, trim); box(s, (0, -.02, .05), (L, .04, .10), PAINT, BLK)
    s.mat(M())
    for k in (-1, 1): m = k*(HX+.74)/2; L = HX-.79; box(s, (m, y+.012, rail/2), (L, .024, rail), PAINT, dado); box(s, (m, y+.022, rail+.02), (L, .044, .05), PAINT, trim); box(s, (m, y+.02, .05), (L, .04, .10), PAINT, BLK)
    cx, c1, up = HX-.65, HY-.9, 3.32; c0 = -c1
    for a, b, e, f in ((-HX, -cx, -HY, HY), (cx, HX, -HY, HY), (-cx, cx, -HY, c0), (-cx, cx, c1, HY)): s.face([(a, f, CEIL), (b, f, CEIL), (b, e, CEIL), (a, e, CEIL)], mat, roof[0])
    s.face([(-cx, c1, up), (cx, c1, up), (cx, c0, up), (-cx, c0, up)], MECH, STEEL)
    for p, q in (((-cx, c0), (cx, c0)), ((cx, c0), (cx, c1)), ((cx, c1), (-cx, c1)), ((-cx, c1), (-cx, c0))): s.face([(*q, CEIL), (*p, CEIL), (*p, up), (*q, up)], mat, roof[1])
    n = round(2*cx/step); st = 2*cx/n; rows = max(2, round(2*c1/2.6)); R_ = [c0+(j+.5)*2*c1/rows for j in range(rows)]
    for i in range(1, n): box(s, (-cx+i*st, 0, up-.07), (.20, 2*c1, .14), mat, roof[2])
    for i in range(n):
        for yy in R_: x = -cx+(i+.5)*st; box(s, (x, yy, up-.06), (st-.7, .34, .08), PAINT, STEEL, .015); box(s, (x, yy, up-.105), (st-.85, .22, .02), BAY)
    for yy, r, pc in pipes: cyl(s, (-cx, yy, up-.17), (cx, yy, up-.17), r, None, 12, PAINT, pc, False); [cyl(s, (-cx+(i+.15)*st, yy, up-.17), (-cx+(i+.15)*st+.08, yy, up-.17), r+.02, None, 12, PAINT, GUN) for i in range(n)]
    for x in (-HX*.6, HX*.6): box(s, (x, -HY+.45, CEIL-.02), (.7, .34, .04), PAINT, GUN, .01); [box(s, (x, -HY+.45+(k-1.5)*.075, CEIL-.043), (.6, .025, .012), PAINT, STEEL) for k in range(4)]
def shelf(s, col, m, bays, levels, d, frame, board_, fs=(), k=None, bw=1.2, top=2.3, back=None):
    """open shelving at m, front towards the viewer at y = -d. fs[level][bay](s, w, d, h, k) fills a cell"""
    L = bays*bw; col and cbox(col, (-L/2, -d, 0), (L/2, 0, top), m); s.mat(m)
    for i in range(bays+1): [box(s, (-L/2+i*bw, y, top/2), (.045, .045, top), PAINT, frame) for y in (-d+.024, -.024)]
    for z in levels: box(s, (0, -d/2, z-.015), (L, d-.01, .03), PAINT, board_); box(s, (0, -d-.002, z-.022), (L, .010, .05), PAINT, shade(frame, 1.2))
    if back: box(s, (0, -.008, top/2), (L, .012, top-.1), PAINT, back)
    s.mat(M())
    for j, row in enumerate(fs):
        h = (levels[j+1] if j+1 < len(levels) else levels[j]+.62)-levels[j]-.04
        for i, f in enumerate(row):
            if f: q = m @ M.Translation((-L/2+i*bw+.04, -d+.03, levels[j])); A = At(s, q); f(A, bw-.08, d-.08, h, k); s.mat(M())
def crate_(s, x, y, z, a, w, d, h, c=PLY, t='', tc=BLK, open_=False):
    """plank crate with battens and a stencil on two sides"""
    old = s.M; s.mat(old @ T(x, y, a, z)); g = shade(c, .72)
    if open_: [box(s, p, q, PAINT, c) for p, q in (((0, 0, .02), (w-.04, d-.04, .03)), ((0, d/2-.015, h/2), (w-.03, .03, h)), ((0, .015-d/2, h/2), (w-.03, .03, h)), ((w/2-.015, 0, h/2), (.03, d, h)), ((.015-w/2, 0, h/2), (.03, d, h)))]
    else: box(s, (0, 0, h/2), (w-.03, d-.03, h-.01), PAINT, c)
    for e in (-1, 1):
        [box(s, (e*(w/2-.05), f*(d/2-.006), h/2), (.10, .024, h), PAINT, g) for f in (-1, 1)]; [box(s, (0, f*(d/2-.004), h/2+e*(h/2-.05)), (w, .024, .10), PAINT, g) for f in (-1, 1)]; [box(s, (e*(w/2-.004), f*(d/2-.05), h/2), (.024, .10, h), PAINT, g) for f in (-1, 1)]; [box(s, (e*(w/2-.003), 0, h/2+f*(h/2-.05)), (.024, d, .10), PAINT, g) for f in (-1, 1)]
    if t: q = min(.13, (w-.25)*1.45/max(3, len(t)), h*.3); text(s, t, q, (0, -d/2-.001, h/2), EAST, UP, PAINT, tc, 1); text(s, t, q, (0, d/2+.001, h/2), WEST, UP, PAINT, tc, 1)
    s.mat(old)
def basket(s, x, y, z, w=.52, d=.38, h=.26, c=(.72, .74, .70)):
    old = s.M; s.mat(old @ M.Translation((x, y, z)))
    for e in (-1, 1): extrude(s, [(-w*.44, e*d*.44, 0), (w*.44, e*d*.44, 0), (w/2, e*d/2, h), (-w/2, e*d/2, h)], (0, -e*.012, 0), PAINT, c); extrude(s, [(e*w*.44, -d*.44, 0), (e*w*.44, d*.44, 0), (e*w/2, d/2, h), (e*w/2, -d/2, h)], (-e*.012, 0, 0), PAINT, c); box(s, (e*(w/2+.004), 0, h), (.03, d+.03, .025), PAINT, shade(c, .8)); box(s, (0, e*(d/2+.004), h), (w+.03, .03, .025), PAINT, shade(c, .8))
    box(s, (0, 0, .01), (w*.88, d*.88, .02), PAINT, shade(c, .7)); s.mat(old)
def heap(s, x, y, z, r, cols, k, n=9, h=.10):
    """loose pile of washing"""
    for i in range(n): t = k.uniform(0, 6.28); q = k.uniform(0, r*.62); e = k.uniform(.35, .6)*r; blob(s, (x+q*math.cos(t), y+q*math.sin(t), z+k.uniform(.02, h)), (e, e*k.uniform(.6, .9), k.uniform(.04, .07)), CLOTH, shade(k.choice(cols), k.uniform(.85, 1.15)), .8, 9, t)
def stack(s, x, y, z, w, d, n, cols, k):
    """folded cloth that can be seen from every side"""
    for i in range(n): t = .036; box(s, (x+k.uniform(-.008, .008), y+k.uniform(-.008, .008), z+t*(i+.5)), (w, d, t-.003), CLOTH, shade(k.choice(cols), k.uniform(.93, 1.06)), .012)
def mugs(s, P, cols): [cabin.mug(s, *p, cols[i % len(cols)]) for i, p in enumerate(P)]
def note(s, m, lines, c=PAPER, w=.30, h=.38, tc=BLK, size=.045):
    s.mat(m); box(s, (0, -.008, 0), (w, .012, h), PAINT, c); [text(s, t, min(size, w*1.35/max(4, len(t))), (0, -.0155, h/2-(i+.8)*h/(len(lines)+.6)), EAST, UP, PAINT, tc, 1) for i, t in enumerate(lines)]; box(s, (0, -.016, h/2-.015), (.05, .006, .02), PAINT, (.70, .10, .06)); s.mat(M())
def wall_clock(s, x, HY, z, name='SHIP TIME', h=4, m=5): put(lambda q: clock(q, 0, 0, name, h, m), s, None, M.Translation((x, -HY+3., z)))
