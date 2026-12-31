"""Walkable hangar interior for ISV Perihelion. Same origin, axes and 4 m deck grid as the shell, so spawn it at the ship's transform.
Writes interior_hangar.glb and interior_hangar_collider.glb.   usage: python build_hangar.py <texdir> <outdir> 0 [render_dir [views]]"""
from interior_kit import *
import fighter, carve
from mathutils import Quaternion as Q
F0, DK, CEIL = -60., -52., -42.            # bay floor, gallery / control-room deck, underside of ceiling
YA, YB = 186., 248.                        # aft and forward end walls
edge = lambda y: 41.6-(y-YA)*.1            # deck edge (x) at the open side
slope = lambda y, z: 52-(y-172)*.1-9*(-33-z)/32       # inner face of the sloping hull side
I = 8.                                     # half-width of the central island
col = Sec('Collision'); col_nodes = {}
st, br, bl, isl, prop = Sec('Hangar_Structure'), Sec('Hangar_BayR'), Sec('Hangar_BayL'), Sec('Hangar_Island'), Sec('Hangar_Props')
SOCK = []; ITEMS = []                      # (name, blender matrix, extras) / (name, mesh sec, matrix, extras, parent)
RX = M.Diagonal((-1, 1, 1, 1))

def solid(s, lo, hi, mat=HULL, c=OFF, ch=0., coll=True):
    lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, c, ch)
    if coll: col.mat(s.M); box(col, (lo+hi)/2, hi-lo, HULL, OFF); col.mat(M())
def wall(s, ax, at, th, u0, u1, z0, z1, holes=(), mat=HULL, c=OFF, coll=True):
    """wall in the plane ax=at..at+th, along the other horizontal axis, with rectangular openings (u0,u1,z0,z1)"""
    us = sorted({u0, u1, *[min(max(h[k], u0), u1) for h in holes for k in (0, 1)]})
    for a, b in zip(us, us[1:]):
        zs = z0; hs = sorted([h for h in holes if h[0] <= a+1e-4 and h[1] >= b-1e-4], key=lambda h: h[2])
        for lo, hi in [(h[2], h[3]) for h in hs]+[(z1, z1)]:
            if lo > zs+1e-3:
                p, q = ((at, a, zs), (at+th, b, lo)) if ax == 'x' else ((a, at, zs), (b, at+th, lo)); solid(s, p, q, mat, c, 0, coll)
            zs = max(zs, hi)
def frame_x(s, x, y0, y1, z0, z1, side, c=YEL, w=.18):
    """raised trim round an opening in an x-plane wall"""
    d = .08*side
    for a, b, e, f in ((y0-w, y0, z0, z1+w), (y1, y1+w, z0, z1+w), (y0, y1, z1, z1+w)): box(s, (x+d/2, (a+b)/2, (e+f)/2), (abs(d), b-a, f-e), PAINT, c)
def rail(s, a, b, coll=True):
    a, b = V(a), V(b); L = (b-a).length; n = max(1, round(L/1.6))
    for i in range(n+1): p = a.lerp(b, i/n); cyl(s, p, p+V((0, 0, 1.1)), .035, None, 6, PAINT, YEL, False)
    for h in (1.1, .6): cyl(s, a+V((0, 0, h)), b+V((0, 0, h)), .035 if h > 1 else .022, None, 6, PAINT, YEL)
    d = (b-a).normalized(); m = V((-d.y, d.x, 0))*.02; k = V((0, 0, .12)); s.face([a-m, b-m, b-m+k, a-m+k], PAINT, YEL); s.face([a+m+k, b+m+k, b+m, a+m], PAINT, YEL); s.face([a-m+k, b-m+k, b+m+k, a+m+k], PAINT, YEL)
    if coll:
        col.mat(s.M); up = V((0, 0, 1.15)); col.face([a, b, b+up, a+up], HULL); col.face([a+up, b+up, b, a], HULL); col.mat(M())
def stair(s, x0, x1, y0, y1, z0, z1):
    """straight flight along x from (x0,z0) up to (x1,z1); collision is a ramp"""
    n = round((z1-z0)/.2); dx, dz = (x1-x0)/n, (z1-z0)/n
    for i in range(n): box(s, (x0+(i+.5)*dx, (y0+y1)/2, z0+(i+1)*dz-.03), (abs(dx)+.03, y1-y0, .06), FLOOR, STEEL)
    for y in (y0, y1):
        p = [V((x0, y, z0)), V((x1, y, z1))]; t = V((0, .04, 0)); q = V((0, 0, .32))
        for sg in (1, -1):
            f = [p[0]+t*sg-q*.6, p[1]+t*sg-q*.6, p[1]+t*sg+q*.4, p[0]+t*sg+q*.4]; s.face(f if (sg < 0) == (x1 > x0) else f[::-1], PAINT, YEL)
        for w_, up_ in ((.4, 1), (-.6, 0)): f = [p[0]-t+q*w_, p[1]-t+q*w_, p[1]+t+q*w_, p[0]+t+q*w_]; s.face(f if (x1 > x0) == bool(up_) else f[::-1], PAINT, YEL)
        for h in (1.0, .55): cyl(s, p[0]+V((0, 0, h)), p[1]+V((0, 0, h)), .035, None, 6, PAINT, YEL)
        for i in range(0, n+1, 5): c_ = p[0].lerp(p[1], i/n); cyl(s, c_, c_+V((0, 0, 1)), .03, None, 6, PAINT, YEL, False)
        col.mat(s.M); up = V((0, 0, 1.2)); col.face([p[0], p[1], p[1]+up, p[0]+up]); col.face([p[0]+up, p[1]+up, p[1], p[0]]); col.mat(M())
    col.mat(s.M); r = [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]; col.face(r if x1 > x0 else r[::-1]); col.face(r[::-1] if x1 > x0 else r); col.mat(M())
def item(name, sec, m, extras=None): ITEMS.append((name, sec, m, extras or {}))
def sock(name, p, **ex): SOCK.append((name, V(p), ex))

# ---- one sliding door leaf, reused everywhere
leaf = proto('DoorLeaf'); box(leaf, (0, 0, 1.2), (.09, .8, 2.4), HULL, BLUE, .02); box(leaf, (0, .28, 1.2), (.12, .06, 2.3), PAINT, YEL); box(leaf, (0, -.02, 1.65), (.11, .3, .5), PAINT, BLK)

# ================================================================== BAYS (starboard built, port mirrored)
PADS = (199., 217., 235.); PX = 26.
for s, sx, L in ((br, 1, 'A'), (bl, -1, 'B')):
    MM = M() if sx > 0 else RX; s.mat(MM); st.mat(MM); prop.mat(MM)
    # deck, 2 m cells
    n = 31
    for j in range(n):
        y0, y1 = YA+2*j, YA+2*j+2; k = 17
        for i in range(k):
            f = lambda y, t: I+(edge(y)-I)*t; a = [(f(y0, i/k), y0, F0), (f(y0, (i+1)/k), y0, F0), (f(y1, (i+1)/k), y1, F0), (f(y1, i/k), y1, F0)]
            s.face(a, FLOOR, WARM)
    col.mat(MM); col.face([(I-1, YA-8, F0), (edge(YA)+1, YA-8, F0), (edge(YB)+1, YB+8, F0), (I-1, YB+8, F0)]); col.mat(M())
    Z = F0+.012
    # hazard band along the drop, walk lane, pad markings
    N = 62
    for i in range(N):
        y = YA+i; s.face([(edge(y)-1.6, y, Z), (edge(y)-.1, y, Z), (edge(y+1)-.1, y+.55, Z), (edge(y+1)-1.6, y+.55, Z)], PAINT, YEL); s.face([(edge(y)-1.6, y+.55, Z), (edge(y)-.1, y+.55, Z), (edge(y+1)-.1, y+1, Z), (edge(y+1)-1.6, y+1, Z)], PAINT, BLK)
    for x in (12.0, 15.0): quad(s, x, YA+3, x+.15, YB-3, Z, PAINT, WHT)
    for i in range(18): quad(s, 13.45, YA+4+i*3.1, 13.75, YA+5.4+i*3.1, Z, PAINT, YEL)
    for pi, y in enumerate(PADS):
        for r0, r1, c in ((7.35, 7.6, YEL), (6.7, 6.8, WHT)):
            m = 48; pt = lambda r, a: (PX+r*math.cos(a), y+r*math.sin(a), Z)
            for i in range(m):
                if r0 > 7 and i % 12 in (5, 6): continue
                a, b = 2*math.pi*i/m, 2*math.pi*(i+1)/m; s.face([pt(r0, a), pt(r1, a), pt(r1, b), pt(r0, b)], PAINT, c)
        for i in range(8):                       # flush pad lights
            a = 2*math.pi*i/8+.39; cyl(s, (PX+7.05*math.cos(a), y+7.05*math.sin(a), F0-.02), (PX+7.05*math.cos(a), y+7.05*math.sin(a), F0+.03), .14, None, 10, STRIP, OFF)
        num = pi+1 if sx > 0 else pi+4; old = s.M; s.mat(M()); text(s, str(num), 3.4, (sx*17.3, y, Z), (0, -sx, 0), (sx, 0, 0)); s.mat(old)
        quad(s, PX+7.8, y-.12, edge(y)-1.8, y+.12, Z, PAINT, YEL)
        sock(f'Pad_{num}', (sx*PX, y, F0))
        # fuel and power pylon with hoses
        solid(s, (10.6, y-5.2, F0), (11.8, y-4.0, F0+2.1), HULL, OCH, .12); display(s, 'log', (11.8, y-4.6, F0+1.5), (0, 1, 0), (0, 0, 1), .52, .52, 7, .03); keys(s, (11.8, y-4.6, F0+1.0), (0, 1, 0), (0, 0, 1), .5, .16, 8, 2, .35); cyl(s, (11.2, y-4.6, F0+2.1), (11.2, y-4.6, F0+2.6), .07, None, 6, PAINT, STEEL); box(s, (11.2, y-4.6, F0+2.7), (.22, .22, .22), RED)
        for q in range(2):
            P = [V((11.8, y-4.9+q*.5, F0+.6)), V((13.2, y-4.6+q*.8, F0+.07)), V((16.0, y-3.4+q*.9, F0+.07)), V((17.6, y-2.8+q*1.1, F0+.07))]
            for a, b in zip(P, P[1:]): cyl(s, a, b, .065, None, 8, PAINT, BLK if q else (.45, .08, .04))
    # ceiling, girders, light strips, crane rails
    for j in range(16):
        y0, y1 = YA+j*62/16, YA+(j+1)*62/16
        for i in range(10):
            f = lambda y, t: I+(slope(y, CEIL)-I)*t; st.face([(f(y0, i/10), y0, CEIL), (f(y1, i/10), y1, CEIL), (f(y1, (i+1)/10), y1, CEIL), (f(y0, (i+1)/10), y0, CEIL)], HULL, STEEL)
    for j in range(8):
        y = YA+3.5+j*7.86; X = slope(y, CEIL)-.6
        box(st, ((I+X)/2, y, CEIL-.55), (X-I, .16, 1.1), HULL, STEEL)
        for z in (CEIL-1.1, CEIL-.05): box(st, ((I+X)/2, y, z), (X-I, .7, .12), HULL, STEEL)
        for k in range(6): box(st, (I+3+k*(X-I)/6.2, y, CEIL-.55), (.1, .6, 1), HULL, STEEL)
        if j < 7:
            for x in (16, 26, 36): box(st, (x, y+3.93, CEIL-.35), (.7, 4.6, .16), BAY); box(st, (x, y+3.93, CEIL-.2), (1.1, 5, .24), HULL, DARK)
    for x, r, c in ((10.2, .28, GUN), (10.9, .18, RUST), (21, .35, GUN), (31, .22, OCH)): cyl(st, (x, YA, CEIL-1.45), (x, YB, CEIL-1.45), r, None, 10, HULL, c, False)
    for x in (13, 38): solid(st, (x-.25, YA+.5, CEIL-1.9), (x+.25, YB-.5, CEIL-1.2), HULL, OCH, .05, False)
    # fascia that closes the gap between ceiling and hull side
    a = [(slope(YA, CEIL-.8), YA, CEIL-.8), (slope(YB, CEIL-.8), YB, CEIL-.8), (slope(YB, -38.6), YB, -38.6), (slope(YA, -38.6), YA, -38.6)]; ins = V((-.9, 0, 0)); e = [V(p)+ins for p in a]
    st.face(a, HULL, OCH); st.face(e[::-1], HULL, OCH); st.face([e[0], e[1], a[1], a[0]], PAINT, YEL)
    for i in range(12): y = YA+2.6+i*5.15; box(st, (slope(y, CEIL-.8)-.45, y, CEIL-.85), (.3, 3.6, .1), STRIP)
    # end walls: aft (stairs, cargo alcove) and forward (gallery, alcove)
    for y, d, hx, dep in ((YA, 1, (29., 38.), 6.6), (YB, -1, (23., 32.), 4.6)):
        dx = 20. if d > 0 else 18.               # door to the ship's corridors
        at = y-(.0 if d > 0 else .5); inner = y+(.5 if d > 0 else -.5)
        wall(s, 'y', at, .5, I, edge(y), F0, CEIL, [(hx[0], hx[1], F0, F0+6), (dx-.8, dx+.8, F0, F0+2.4)], HULL, OFF)
        q = [(edge(y), inner, F0), (slope(y, F0), inner, F0), (slope(y, CEIL), inner, CEIL), (edge(y), inner, CEIL)]; s.face(q[::-1] if d > 0 else q, HULL, OFF)
        q = [(slope(y, F0), y, F0), (slope(y, F0), inner, F0), (slope(y, CEIL), inner, CEIL), (slope(y, CEIL), y, CEIL)]; s.face(q if d > 0 else q[::-1], HULL, OFF)
        q = [(edge(y)-.1, y, F0), (slope(y, F0), y, F0), (slope(y, F0), inner, F0), (edge(y)-.1, inner, F0)]; s.face(q if d < 0 else q, HULL, OFF); s.face(q[::-1], HULL, OFF)
        for x in range(12, 42, 5):               # pilasters
            if hx[0]-.5 < x < hx[1]+.5 or x > edge(y)-.5: continue
            solid(s, (x-.3, min(inner, inner+d*.35), F0), (x+.3, max(inner, inner+d*.35), CEIL-1.2), HULL, GREY, .06, False)
        # alcove shell
        yo = y-d*dep; ylo, yhi = min(yo, y), max(yo, y); x0, x1 = hx
        solid(s, (x0-.4, ylo, F0), (x0, yhi, F0+6), HULL, GREY); solid(s, (x1, ylo, F0), (x1+.4, yhi, F0+6), HULL, GREY); solid(s, (x0, yo-.2, F0), (x1, yo+.2, F0+6), HULL, GREY)
        s.face([(x0, ylo, F0), (x1, ylo, F0), (x1, yhi, F0), (x0, yhi, F0)], FLOOR, WARM); s.face([(x0, yhi, F0+6), (x1, yhi, F0+6), (x1, ylo, F0+6), (x0, ylo, F0+6)], HULL, GREY)
        box(s, ((x0+x1)/2, (ylo+yhi)/2, F0+5.9), (5, .5, .12), BAY)
        for a, b, e, f in ((x0-.3, x0, F0, F0+6.3), (x1, x1+.3, F0, F0+6.3), (x0, x1, F0+6, F0+6.3)): box(s, ((a+b)/2, inner+d*.06, (e+f)/2), (b-a, .12, f-e), PAINT, YEL)
        for k in range(3): box(s, ((x0+x1)/2, y-d*.25+d*.0, F0+5.8-k*.3), (x1-x0, .12, .26), HULL, OCH)     # rolled shutter
        # personnel door to the ship's corridors
        for k_ in (1, -1): item(f'Door_Link{"Aft" if d > 0 else "Fwd"}_{L}_{1 if k_ > 0 else 2}', leaf, M.Translation((sx*dx+k_*.4, at+.25, F0)) @ M.Rotation(k_*math.pi/2, 4, 'Z'), {'slide': .76})
        s.face([(dx-.8, at, F0), (dx+.8, at, F0), (dx+.8, at+.5, F0), (dx-.8, at+.5, F0)], FLOOR, WARM)
        for a, b, e, f in ((dx-1., dx-.8, F0, F0+2.6), (dx+.8, dx+1., F0, F0+2.6), (dx-.8, dx+.8, F0+2.4, F0+2.6)): box(s, ((a+b)/2, inner+d*.09, (e+f)/2), (b-a, .18, f-e), PAINT, YEL)
        box(s, (dx+1.3, inner+d*.05, F0+1.3), (.22, .08, .34), GREEN); box(s, (dx, inner+d*.14, F0+2.95), (1.6, .1, .22), BAY)
        sock(f'Link_{L}_{"Aft" if d > 0 else "Fwd"}', (sx*dx, inner, F0), leads_to='corridor')
        for i, (x, r) in enumerate(((39.2, .22), (39.9, .15), (10, .18))): cyl(s, (x, inner+d*.3, F0), (x, inner+d*.3, CEIL), r, None, 8, HULL, (RUST, GUN, OCH)[i], False)
        # tall light bars beside the mouth
        box(s, (edge(y)-.9, inner+d*.12, F0+9), (.35, .2, 13), BAY); box(s, (edge(y)-.9, inner+d*.05, F0+9), (.8, .1, 13.4), HULL, DARK)
    # gallery on deck -52: along the island and the forward wall
    gx = 10.6; solid(s, (I, YA+.5, DK-.25), (gx, YB-.5, DK), FLOOR, WARM); solid(s, (gx, YB-2.9, DK-.25), (31., YB-.5, DK), FLOOR, WARM)
    for i in range(10): y = YA+4+i*6; box(s, (I+1.25, y, DK-.45), (2.5, .2, .4), HULL, GREY); cyl(s, (I, y, DK-2.2), (gx-.2, y, DK-.4), .09, None, 6, HULL, GREY)
    for i in range(4): x = 13+i*5.6; box(s, (x, YB-1.7, DK-.45), (.2, 2.4, .4), HULL, GREY); cyl(s, (x, YB-.5, DK-2.2), (x, YB-2.7, DK-.4), .09, None, 6, HULL, GREY)
    rail(s, (gx-.08, YA+3.0, DK), (gx-.08, YB-2.9, DK)); rail(s, (gx-.08, YB-2.82, DK), (30.9, YB-2.82, DK)); rail(s, (30.92, YB-2.82, DK), (30.92, YB-.5, DK)); rail(s, (I+.1, YA+.6, DK), (I+.1, YA+.61, DK), False)
    # stairs up the aft wall, one landing
    ys0, ys1 = YA+.75, YA+2.75; stair(s, 25.4, 19.2, ys0, ys1, F0, F0+4); solid(s, (17.6, ys0, F0+3.8), (19.2, ys1, F0+4), FLOOR, WARM); stair(s, 17.6, gx, ys0, ys1, F0+4, DK)
    for x in (17.8, 19.0): cyl(s, (x, ys1-.1, F0), (x, ys1-.1, F0+3.8), .1, None, 8, HULL, GREY)
    rail(s, (17.6, ys1-.03, F0+4), (19.2, ys1-.03, F0+4)); rail(s, (17.6, ys0+.03, F0+4), (19.2, ys0+.03, F0+4)); rail(s, (gx-.08, YA+.5, DK), (gx-.08, ys0, DK), False)
    # wall lettering (not mirrored)
    s.mat(M()); r = lambda d: (-d, 0, 0)
    for y_, x_ in ((YB-.72, 17), (YA+.72, 19)): box(s, (sx*x_, y_, F0+13.2), (13, .44, 5), HULL, DARK, .06)
    text(s, f'BAY {L}', 3.6, (sx*17, YB-.95, F0+13.2), (1, 0, 0), (0, 0, 1), PAINT, YEL); text(s, f'BAY {L}', 3.6, (sx*19, YA+.95, F0+13.2), (-1, 0, 0), (0, 0, 1), PAINT, YEL)
    text(s, 'CARGO', 1.0, (sx*27.5, YB-.53, F0+7.1), (1, 0, 0), (0, 0, 1), PAINT, BLK); text(s, 'CARGO', 1.0, (sx*33.5, YA+.53, F0+7.1), (-1, 0, 0), (0, 0, 1), PAINT, BLK)
    # edge of the world
    col.mat(MM); e0, e1 = edge(YA), edge(YB); q = [(e0, YA-1, F0), (e1, YB+1, F0), (e1, YB+1, CEIL), (e0, YA-1, CEIL)]; col.face(q); col.face(q[::-1]); col.mat(M())
    # ---------- loose equipment
    CR = [OCH, RUST, GREY, BLUE, OFF]
    def crate(x, y, z, w, d, h, rot=0., c=None, coll=True):
        c = c or R.choice(CR); o = V((x, y, z)); a = V((math.cos(rot), math.sin(rot), 0)); b = V((-math.sin(rot), math.cos(rot), 0)); n = V((0, 0, 1))
        obox(prop, o+n*.08, a, b, n, w/2-.05, d/2-.05, h-.16, HULL, c, .02); 
        for z_ in (0, h-.1): obox(prop, o+n*z_, a, b, n, w/2, d/2, .1, PAINT, shade(c, .5), 0, True)
        for sa in (1, -1):
            for sb in (1, -1): obox(prop, o+a*sa*(w/2-.06)+b*sb*(d/2-.06), a, b, n, .06, .06, h, PAINT, shade(c, .5))
        obox(prop, o+n*(h*.45)-b*(d/2), a, n, -b, w*.18, h*.12, .02, PAINT, WHT)
        if coll: col.mat(prop.M); obox(col, o, a, b, n, w/2, d/2, h, HULL, OFF); col.mat(M())
    for x0, x1, yc in ((29.6, 37.4, YA-3.6), (23.6, 31.4, YB+2.4)):
        x = x0+.9
        while x < x1-.6:
            w = R.choice((1.2, 1.6, 2.0)); h = R.choice((1.2, 1.4)); 
            for lv in range(R.choice((1, 2, 2, 3))): crate(x+R.uniform(-.05, .05), yc+R.uniform(-.1, .1), F0+lv*h, w, 1.5, h, R.uniform(-.04, .04))
            x += w+.35
    crate(16.4, YB-4.6, F0, 1.6, 1.6, 1.4, .3); crate(18.4, YB-4.2, F0, 1.2, 1.2, 1.2, -.2); crate(16.5, YB-4.6, F0+1.4, 1.2, 1.2, 1.0, .1); crate(39., 189.5, F0, 1.6, 1.2, 1.2, .15)
    for i in range(7): x, y = 36.0+(i % 4)*.72, YB-1.5-(i//4)*.72; (x > edge(y)-2.2) or (cyl(prop, (x, y, F0), (x, y, F0+.95), .31, None, 16, HULL, (RUST, OCH, BLUE)[i % 3]), cyl(prop, (x, y, F0+.3), (x, y, F0+.34), .33, None, 16, PAINT, DARK), cyl(prop, (x, y, F0+.62), (x, y, F0+.66), .33, None, 16, PAINT, DARK))
    for y in (207.5, 227.):                      # tool trolleys
        c = (.55, .08, .05); solid(prop, (18.0, y-.5, F0+.18), (18.7, y+.5, F0+1.0), PAINT, c, .03)
        for k in range(4): box(prop, (17.98, y, F0+.3+k*.18), (.03, .9, .14), PAINT, shade(c, 1.3)); box(prop, (17.95, y, F0+.33+k*.18), (.03, .4, .025), PAINT, WHT)
        for dy in (-.4, .4):
            for dx in (.1, .6): cyl(prop, (18+dx, y+dy-.03, F0+.09), (18+dx, y+dy+.03, F0+.09), .09, None, 10, PAINT, BLK)
    # cargo loader
    lx, ly = (33.5, 192.6) if sx > 0 else (20.5, 242.6)
    solid(prop, (lx-1.5, ly-.85, F0+.35), (lx+.8, ly+.85, F0+1.05), HULL, OCH, .08); solid(prop, (lx-1.45, ly-.8, F0+1.05), (lx-.7, ly+.8, F0+1.5), HULL, DARK, .08)
    for dy in (-.75, .75): cyl(prop, (lx-.55, ly+dy, F0+1.05), (lx-.55, ly+dy, F0+2.3), .05, None, 6, PAINT, DARK); cyl(prop, (lx+.6, ly+dy, F0+1.05), (lx+.5, ly+dy, F0+2.3), .05, None, 6, PAINT, DARK); box(prop, (lx+1., ly+dy*.6, F0+1.5), (.14, .14, 2.8), PAINT, DARK); box(prop, (lx+1.75, ly+dy*.55, F0+.14), (1.4, .14, .06), PAINT, STEEL)
    box(prop, (lx, ly, F0+2.33), (1.3, 1.65, .08), HULL, OCH); box(prop, (lx-.2, ly, F0+1.2), (.5, .55, .12), PAINT, BLK); box(prop, (lx-.45, ly, F0+1.55), (.1, .55, .6), PAINT, BLK); box(prop, (lx, ly, F0+2.42), (.15, .15, .1), RED)
    for dx in (-1.0, .45):
        for dy in (-.85, .85): cyl(prop, (lx+dx, ly+dy-.14, F0+.38), (lx+dx, ly+dy+.14, F0+.38), .38, None, 16, PAINT, BLK); cyl(prop, (lx+dx, ly+dy-.15, F0+.38), (lx+dx, ly+dy+.15, F0+.38), .17, None, 10, PAINT, OCH)
    # light positions for the engine
    for y in (194., 209.5, 225., 240.):
        for x in (18., 33.): sock(f'Light_Bay_{L}_{int(y)}_{int(x)}', (sx*x, y, CEIL-2.2))
for s in (st, br, bl, prop): s.mat(M())

# ================================================================== ISLAND
G1 = F0+7.6; w = .35
RD, WS, PS = (188.5, 211.5), (222.5, 245.5), (212., 222.)       # ready room, workshop, drive-through passage
for sx in (1, -1):
    MM = M() if sx > 0 else RX; isl.mat(MM); L = 'A' if sx > 0 else 'B'
    holes = [(199.2, 200.8, F0, F0+2.4), (190.2, 197.2, F0+1, F0+2.6), (202.8, 209.8, F0+1, F0+2.6), (PS[0], PS[1], F0, F0+6), (230., 236., F0, F0+4.2),
             (205.2, 206.8, DK, DK+2.4), (208.5, 229.5, DK+.95, DK+2.9)]
    wall(isl, 'x', I-w, w, YA+.5, YB-.5, F0, DK+4, holes, HULL, OFF)
    # painted upper decks
    isl.face([(I, YA, DK+4), (I, YB, DK+4), (I, YB, CEIL), (I, YA, CEIL)], WIN, OFF); clutter(isl, [(I, YA+2, DK+4.2), (I, YB-2, DK+4.2), (I, YB-2, CEIL-2), (I, YA+2, CEIL-2)], .02, .5, GREY, HULL, .5, 1.8)
    box(isl, (I+.12, 217, DK+4), (.24, 60, .3), HULL, OCH)
    for y0, y1, z0, z1, c in ((199.2, 200.8, F0, F0+2.4, YEL), (230., 236., F0, F0+4.2, YEL), (PS[0], PS[1], F0, F0+6, YEL), (205.2, 206.8, DK, DK+2.4, YEL), (190.2, 197.2, F0+1, F0+2.6, DARK), (202.8, 209.8, F0+1, F0+2.6, DARK), (208.5, 229.5, DK+.95, DK+2.9, DARK)): frame_x(isl, I, y0, y1, z0, z1, 1, c)
    for y0, y1, z0, z1, m in ((190.2, 197.2, F0+1, F0+2.6, 4), (202.8, 209.8, F0+1, F0+2.6, 4), (208.5, 229.5, DK+.95, DK+2.9, 9)):
        for a, b in (((y0, y1), 1), ((y0, y1), -1)): q = [(I-w/2+.01*b, y0, z0), (I-w/2+.01*b, y1, z0), (I-w/2+.01*b, y1, z1), (I-w/2+.01*b, y0, z1)]; isl.face(q if b > 0 else q[::-1], GLASS)
        for i in range(m+1): y = lerp(y0, y1, i/m); box(isl, (I-w/2, y, (z0+z1)/2), (.12, .1, z1-z0), PAINT, DARK)
        col.mat(MM); box(col, (I-w/2, (y0+y1)/2, (z0+z1)/2), (.1, y1-y0, z1-z0)); col.mat(M())
    for y, z in ((198.6, F0+1.35), (204.7, DK+1.35)): box(isl, (I+.05, y, z), (.1, .2, .3), GREEN)
    for y in (200., 217., 233., 206.): z = {200.: 2.95, 217.: 6.55, 233.: 4.75, 206.: 2.95+DK-F0}[y]; box(isl, (I+.12, y, F0+z), (.16, 1.5, .16), BAY)
    for r_, y in ((.16, 187.6), (.1, 188.1), (.16, 246.6), (.22, 211.75)): cyl(isl, (I+.25, y, F0), (I+.25, y, DK-.3), r_, None, 8, HULL, RUST if r_ == .1 else GUN, False)
    for k in range(3): y = 225.+k*1.6; solid(isl, (I, y, F0), (I+.55, y+1.3, F0+2), HULL, GREY, .05); display(isl, ('reactor', 'service', 'life')[k], (I+.55, y+.65, F0+1.5), (0, 1, 0), (0, 0, 1), 1.0 if k == 1 else .56, .5 if k == 1 else .56, 8, .03); keys(isl, (I+.55, y+.65, F0+1.0), (0, 1, 0), (0, 0, 1), .9, .2, 12, 3, .3)
    isl.mat(M())
    for t_, y, z, sz in (('READY ROOM', 194.2, F0+3.2, .7), ('WORKSHOP', 240.2, F0+3.6, .8), ('FLIGHT CONTROL', 219., DK+3.35, .62)): text(isl, t_, sz, (sx*(I+.02), y, z), (0, sx, 0), (0, 0, 1), PAINT, BLK)
isl.mat(M())
i_ = I-w
for y in (YA+.5, YB-.85): wall(isl, 'y', y, .35, -I, I, F0, DK+4, [(-7.8, 4.6, DK, DK+4), (4.78, 7.42, DK, DK+2.7)], HULL, OFF)      # the rooms of deck 36 and its corridor pass through
solid(isl, (-I+.02, YA+.02, DK-.30), (I-.02, YB-.02, DK-.02), HULL, STEEL, 0, False)       # tight plate over the whole block, so the rooms above keep their air when a bay is open
for x in (-I, I-w):       # posts at the four corners carry the ends of the upper decks
    for y in (YA, YB-.5): solid(isl, (x, y, F0), (x+w, y+.5, DK+4), HULL, OFF)
# cross walls, floors, ceilings
for y in (RD[0]-.0, RD[1], WS[0]-.35, WS[1]): solid(isl, (-i_, y, F0), (i_, y+.35, G1), HULL, WARM)
quads = lambda y0, y1, z, up, mat, c: [isl.face(([(x, y, z), (x+x_, y, z), (x+x_, y+y_, z), (x, y+y_, z)] if up else [(x, y, z), (x, y+y_, z), (x+x_, y+y_, z), (x+x_, y, z)]), mat, c) for x_ in [2*i_/8] for y_ in [(y1-y0)/max(1, round((y1-y0)/2))] for x in [-i_+k*x_ for k in range(8)] for y in [y0+k*y_ for k in range(max(1, round((y1-y0)/2)))]]
quads(YA, YB, F0, True, FLOOR, WARM); quads(RD[0], RD[1], F0+3.6, False, HULL, OFF); quads(WS[0], WS[1], F0+5.4, False, HULL, STEEL); quads(PS[0]-.2, PS[1]+.2, F0+6.4, False, HULL, STEEL)
box(col, (0, 217, DK-.3), (2*I, 61, .6)); box(col, (0, 217, F0-.2), (2*I-1, 62, .4))
SA_, SD_ = (1.2, 3.8, 195.25, 202.3), (1.9, 4.5, 235.05, 247.9)      # stairs A with their lobby, stairs D with the passage past the workshop to the forward corridor (corridors.py): out of floors, ceilings and walls
for (x0, x1, y0, y1), ys in ((SA_, 199.8), (SD_, 239.6)): print('stairs cut', [carve.cut(s, M(), (x0, a, z0), (x1, b, z1)) for a, b, z1 in ((y0, ys, DK+.05), (ys, y1, F0+2.65)) for s, z0 in ((isl, F0-.05), (col, F0+.02))])
for (x0, x1, y0, y1), top in ((SA_, 3.6), ((*SD_[:3], WS[1]), 5.4)):
    t = .3; a = top == 3.6; wall(isl, 'y', y0-t, t, x0-t, x1+t, F0, F0+top, (), HULL, WARM); wall(isl, 'x', x1, t, y0, y1, F0, F0+top, (), HULL, WARM); wall(isl, 'x', x0-t, t, y0, y1, F0, F0+top, () if a else [(241.79, 243.21, F0, F0+2.6)], HULL, WARM)
    if a: wall(isl, 'y', y1, t, x0-t, x1+t, F0, F0+top, [(1.54, 3.46, F0, F0+2.6)], HULL, WARM)
def board(o, n, w_, h_, lines, bg):
    o, n = V(o), V(n); r = V((0, 0, 1)).cross(n); obox(isl, o, r, V((0, 0, 1)), n, w_/2, h_/2, .05, PAINT, bg)
    for t, z, dz, c in lines: text(isl, t, min(z, .9*w_/len(t)*1.5), o+n*.06+V((0, 0, dz)), r, (0, 0, 1), PAINT, c)
GO_ = (.03, .30, .14); board((2.5, 202.6, F0+3.05), (0, 1, 0), 2.2, .7, [('STAIRS A', .3, .08, WHT), ('ALL THE WAY UP.  148 METRES', .12, -.22, YEL)], GO_); board((.9, 198.6, F0+1.9), (-1, 0, 0), 2.4, 1.0, [('LAST ONE OUT', .22, .2, WHT), ('OF A BAY WITHOUT AIR', .13, -.05, YEL), ('SHUTS THE DOOR.  POLITELY', .13, -.28, WHT)], (.05, .09, .16)); board((4.1, 198.6, F0+1.9), (1, 0, 0), 2.4, 1.0, [('PILOTS TAKE THE STAIRS', .18, .15, WHT), ('IT IS THE ONLY EXERCISE THEY GET', .11, -.15, YEL)], (.05, .09, .16))
board((1.6, 242.5, F0+3.05), (-1, 0, 0), 2.2, .7, [('STAIRS D', .3, .08, WHT), ('LEAVE THE SPANNER HERE', .12, -.22, YEL)], GO_); board((2.6, 234.75, F0+1.9), (0, -1, 0), 1.7, 1.1, [('BEHIND THIS WALL:', .13, .28, WHT), ('A STAIRCASE', .19, .02, YEL), ('DO NOT DRILL.  AGAIN', .11, -.28, WHT)], (.6, .05, .03))
for x0, x1 in ((-I, -I+w), (I-w, I)):       # floor under the walls, seen in the doorways
    for k in range(30): y = YA+.5+k*61/30; quad(isl, x0, y, x1, y+61/30, F0, FLOOR, WARM); quad(isl, x0, y, x1, y+61/30, DK, FLOOR, WARM)
for x in (-I+w+.01, I-w-.01):       # sills of the passage sides (threshold strips)
    for y0, y1 in ((PS[0], PS[1]), (230, 236)): quad(isl, x-.4, y0, x+.4, y1, F0+.012, PAINT, YEL)
quads(203., 231., DK, True, FLOOR, WARM); quads(203., 231., DK+3.55, False, HULL, OFF)
for y, d in ((203., 1), (230.65, -1)):        # flight control, with a door to the corridor at each end
    wall(isl, 'y', y, .35, -i_, i_, DK, DK+4, [(5.3, 6.9, DK, DK+2.4)], HULL, WARM); yi = y+.35 if d > 0 else y
    for a, b, e, f in ((5.12, 5.3, DK, DK+2.58), (6.9, 7.08, DK, DK+2.58), (5.3, 6.9, DK+2.4, DK+2.58)): box(isl, ((a+b)/2, yi+d*.05, (e+f)/2), (b-a, .1, f-e), PAINT, YEL)
    for k_ in (1, -1): item(f'Door_Control{"Aft" if d > 0 else "Fwd"}_{1 if k_ > 0 else 2}', leaf, M.Translation((6.1+k_*.4, y+.175, DK)) @ M.Rotation(k_*math.pi/2, 4, 'Z'), {'slide': .76})
for y0, y1, z, st_ in ((RD[0], RD[1], F0+3.55, 4), (203.35, 230.6, DK+3.5, 4)):
    for k in range(st_):
        for x in (-4, 0, 4): yy = y0+(k+.5)*(y1-y0)/st_; x += 1.75*(x > 0 and z < -55 and k in (1, 2)); box(isl, (x, yy, z), (.45, 3.2, .1), BAY)
for x in (-4, 4):
    for y in (227., 234., 241.): x += 2.2*(x > 0 and y == 234.); box(isl, (x, y, F0+5.3), (.5, 3, .12), BAY)
for y in (214.5, 219.5): box(isl, (0, y, F0+6.3), (10, .4, .12), BAY)
# ---- ready room
for sx in (1, -1):
    for i in range(12):                # lockers on both cross walls
        for y, d in ((RD[0]+.35, 1), (RD[1], -1)):
            x = sx*(.55+i*.6); 
            if abs(x) > i_-.4: continue
            box(isl, (x, y+d*.28, F0+1.05), (.56, .56, 2.1), PAINT, BLUE if (i//3) % 2 else (.30, .36, .40), .02); box(isl, (x+.18, y+d*.57, F0+1.1), (.04, .03, .25), PAINT, WHT)
            for k in range(3): box(isl, (x, y+d*.565, F0+1.75+k*.07), (.3, .02, .025), PAINT, BLK)
for y, d in ((RD[0]+.35, 1), (RD[1], -1)): box(col, (0, y+d*.28, F0+1.05), (14, .56, 2.1))
def bench(x, y, lx, ly, h=.46):
    solid(isl, (x-lx/2, y-ly/2, F0+h-.07), (x+lx/2, y+ly/2, F0+h), PAINT, OCH, .02)
    for sx in (-1, 1): box(isl, (x+sx*(lx/2-.15) if lx > ly else x, y+(sx*(ly/2-.15) if ly >= lx else 0), F0+h/2-.03), (.1 if lx > ly else lx*.8, ly*.8 if lx > ly else .1, h-.07), PAINT, DARK)
for y in (191.2, 208.8):
    for x in (-3.6, 3.6): bench(x, y, 4.2, .42)
solid(isl, (-5.4, 198.6, F0+.78), (-.2, 201.4, F0+.86), PAINT, STEEL, .02); box(isl, (-2.8, 200, F0+.4), (3.2, .7, .78), HULL, DARK)
display(isl, 'nav', (-2.8, 200, F0+.86), (1, 0, 0), (0, 1, 0), 4.2, 2.1, 0, .06, GUN)
for y in (197.8, 202.2): bench(-2.8, y, 4.6, .42)
# ---- workshop: benches, racks, engine on a stand
for y in (WS[0]+.35, WS[1]-.35):
    d = 1 if y < 230 else -1; x1 = 6.5 if d > 0 else 1.5; xm = (x1-6.5)/2; solid(isl, (-6.5, min(y, y+d*.8), F0+.86), (x1, max(y, y+d*.8), F0+.94), PAINT, OCH, .02); box(isl, (xm, y+d*.36, F0+.43), (x1+6.1, .7, .86), HULL, GREY)
    box(isl, (xm, y+d*.03, F0+1.75), (x1+5.5, .06, 1.3), PAINT, DARK)
    for i in range(34):
        x = R.uniform(-5.8, x1-.7); h = R.uniform(.15, .5); box(isl, (x, y+d*.09, F0+1.9+R.uniform(-.35, .3)), (R.uniform(.04, .12), .05, h), PAINT, R.choice((STEEL, RUST, WHT, OCH)))
    for i in range(9): x = R.uniform(-6, x1-.5); box(isl, (x, y+d*.45, F0+1.05), (R.uniform(.15, .6), R.uniform(.15, .4), .22), R.choice((MECH, PAINT)), R.choice((STEEL, RUST, GREY)))
    for x in ((-3.5, 3.5) if d > 0 else (-4.6, -.6)): box(isl, (x, y+d*.07, F0+2.75), (2.2, .1, .08), BAY)
def engine_stand(x, y):
    for dy in (-1.1, 1.1): box(isl, (x, y+dy, F0+.45), (1.3, .12, .9), PAINT, OCH); box(isl, (x, y+dy, F0+.06), (1.8, .2, .12), PAINT, DARK)
    z = F0+1.45; cyl(isl, (x, y-1.6, z), (x, y+1.0, z), .62, .7, 24, HULL, STEEL); cyl(isl, (x, y+1.0, z), (x, y+1.35, z), .78, None, 24, MECH, GUN); bell(isl, (x, y-1.6, z), (x, y-2.5, z), .4, .68, 24, MECH, RUST)
    for i in range(10): a = 2*math.pi*i/10; c, s_ = math.cos(a), math.sin(a); cyl(isl, (x+c*.74, y-1.2, z+s_*.74), (x+c*.78, y+.9, z+s_*.78), .045, None, 6, PAINT, R.choice((RUST, OCH, STEEL)))
    box(col, (x, y-.5, F0+1), (1.7, 3.6, 2))
engine_stand(-1.6, 235.)
for sx in (1, -1):
    for z in (.1, .9, 1.7, 2.5): box(isl, (sx*6.9, 226.3, F0+z), (1.1, 3.6, .06), PAINT, OCH)
    for y in (224.55, 228.05):
        for dx in (-.5, .5): box(isl, (sx*6.9+dx, y, F0+1.35), (.07, .07, 2.7), PAINT, DARK)
    for z in (.13, .93, 1.73):
        y = 224.9
        while y < 227.6: l = R.uniform(.3, .8); box(isl, (sx*6.9, y+l/2, F0+z+.22), (R.uniform(.5, .9), l, R.uniform(.25, .5)), R.choice((HULL, MECH)), R.choice((OCH, RUST, GREY, BLUE))); y += l+.12
    box(col, (sx*6.9, 226.3, F0+1.35), (1.1, 3.6, 2.7))
# ---- flight control room
for sx in (1, -1):
    MM = M() if sx > 0 else RX; isl.mat(MM); col.mat(MM); x = I-w-.95
    box(isl, (x+.2, 219, DK+.4), (.7, 20, .8), HULL, DARK); box(col, (x+.1, 219, DK+.5), (.95, 20, 1.))
    for i in range(10):
        y = 210+i*2.; a, b, c, d = [(x-.35, y-.92, DK+.80), (x-.35, y+.92, DK+.80), (x+.45, y+.92, DK+.98), (x+.45, y-.92, DK+.98)]
        isl.face([a, d, c, b], PAINT, BLK); e = V((c[0]-a[0], 0, c[2]-a[2])).normalized(); L_ = (0, -1, 0); on = lambda k, dy: V((lerp(a[0], c[0], k), y+dy, lerp(a[2], c[2], k)))
        keys(isl, on(.24, 0), L_, e, .62, .20, 14, 4, .06); keys(isl, on(.24, .62), L_, e, .40, .20, 6, 3, .55); keys(isl, on(.24, -.62), L_, e, .40, .20, 5, 2, .45); screen(isl, ('log', 'comms')[i % 2], on(.60, 0)+V((-.004, 0, .012)), L_, e, .30, .30); keys(isl, on(.60, .45), L_, e, .5, .2, 8, 3, .3); keys(isl, on(.60, -.45), L_, e, .5, .2, 8, 3, .3)
        for dy, nm, ww in (((.42, 'radar', .40), (-.32, ('flight', 'ship', 'service', 'nav', 'ship')[i//2], .80)) if i % 2 == 0 else ((.42, 'planet', .40), (-.05, 'reactor', .40), (-.52, 'life', .40))):
            box(isl, (x+.40, y+dy, DK+1.02), (.05, .10, .12), PAINT, GUN); display(isl, nm, (x+.36, y+dy, DK+1.29), L_, V((.12, 0, 1)).normalized(), ww, .40, 0, .02); box(isl, (x+.40, y+dy, DK+1.29), (.05, ww+.03, .42), PAINT, GUN, .012)
        if i % 2 == 0:                 # chairs
            cx, cy = x-1.05, y+.2; cyl(isl, (cx, cy, DK), (cx, cy, DK+.42), .05, None, 8, PAINT, STEEL); cyl(isl, (cx, cy, DK), (cx, cy, DK+.05), .28, None, 12, PAINT, DARK); box(isl, (cx, cy, DK+.47), (.5, .5, .1), PAINT, BLK, .04); box(isl, (cx-.26, cy, DK+.85), (.09, .46, .65), PAINT, BLK, .035)
            for q in (-.28, .28): box(isl, (cx+.02, cy+q, DK+.68), (.34, .06, .05), PAINT, DARK)
    isl.mat(M()); col.mat(M())
cyl(isl, (0, 217.5, DK), (0, 217.5, DK+.85), 1.1, 1.35, 24, HULL, DARK); cyl(isl, (0, 217.5, DK+.85), (0, 217.5, DK+.9), 1.45, None, 24, PAINT, BLK); cyl(isl, (0, 217.5, DK+.9), (0, 217.5, DK+.915), 1.12, None, 32, STRIP); cyl(isl, (0, 217.5, DK+.9), (0, 217.5, DK+.925), 1.04, None, 32, PAINT, BLK); screen(isl, 'radar', (0, 217.5, DK+.932), (0, 1, 0), (-1, 0, 0), 1.42, 1.42); hologram(isl, (0, 217.5, DK+1.62), 2.5);
for i in range(12): a = math.pi*(i+.5)/6; r_ = V((-math.sin(a), math.cos(a), 0)); keys(isl, V((1.245*math.cos(a), 217.5+1.245*math.sin(a), DK+.9)), r_, (-math.cos(a), -math.sin(a), 0), .34, .13, 6, 2, .4)
box(col, (0, 217.5, DK+.5), (2.4, 2.4, 1.))
# pressure gate in the middle of the passage between the bays (A-845, row A195): two leaves of 5 x 6 m, shut; they open for a transfer and stand along the walls then. People use the wicket in the port-side leaf
GT, WY, WW_, WH_ = .30, 219.6, .90, 2.0; GC_ = (.50, .20, .08)
for y0, y1 in ((PS[0], 217.), (217., PS[1])):
    cut_ = y0 < WY < y1; parts = [((y0, y1, WH_, 6.), ), ((y0, WY-WW_/2, 0, WH_), (WY+WW_/2, y1, 0, WH_))] if cut_ else [((y0, y1, 0, 6.), )]
    for a_, b_, c_, d_ in [q for g in parts for q in g]: box(isl, (0, (a_+b_)/2, F0+(c_+d_)/2), (GT, b_-a_-.02, d_-c_), HULL, GC_); box(col, (0, (a_+b_)/2, F0+(c_+d_)/2), (GT, b_-a_, d_-c_))
    for e in (-1, 1):
        for z in (1.0, 3.0, 5.0): box(isl, (e*(GT/2+.06), (y0+y1)/2, F0+z+(1.3 if cut_ and z == 1.0 else 0)), (.12, y1-y0-.3, .18), HULL, shade(GC_, .8))
        for y in (y0+.4, y1-.4): box(isl, (e*(GT/2+.06), y, F0+3), (.12, .18, 5.6), HULL, shade(GC_, .8))
        for k in range(12): box(isl, (e*(GT/2+.012), y0+(y1-y0)*(k+.5)/12, F0+.2), (.02, (y1-y0)/12, .4), PAINT, YEL if k % 2 else BLK)
        text(isl, 'PRESSURE GATE', .42, (e*(GT/2+.125), (y0+y1)/2, F0+3.9), (0, e, 0), (0, 0, 1), PAINT, WHT, 2); text(isl, 'OPENS FOR A TRANSFER. ASK CONTROL NICELY' if y0 < 215 else 'PEOPLE: THE SMALL DOOR. SHUT IT BEHIND YOU', .13, (e*(GT/2+.125), (y0+y1)/2, F0+3.45), (0, e, 0), (0, 0, 1), PAINT, YEL, 1)
    for z in (.9, 3., 5.1): cyl(isl, (0, y0+.06 if y0 < 215 else y1-.06, F0+z-.35), (0, y0+.06 if y0 < 215 else y1-.06, F0+z+.35), .22, None, 12, MECH, GUN)
for a_, b_, c_ in ((WY-WW_/2-.05, 0, WH_+.05), (WY+WW_/2+.05, 0, WH_+.05)): box(isl, (0, a_, F0+c_/2), (GT+.08, .10, c_), MECH, GUN)
box(isl, (0, WY, F0+WH_+.05), (GT+.08, WW_+.2, .10), MECH, GUN); box(isl, (-GT/2-.48, WY+WW_/2+.06, F0+WH_/2), (.92, .07, WH_-.04), HULL, shade(GC_, 1.3), .02); box(col, (-GT/2-.48, WY+WW_/2+.06, F0+WH_/2), (.92, .1, WH_))      # the wicket, standing open towards the port bay
cyl(isl, (-GT/2-.5, WY+WW_/2+.02, F0+1.05), (-GT/2-.5, WY+WW_/2-.08, F0+1.05), .16, None, 16, MECH, STEEL); cyl(isl, (0, 217, F0), (0, 217, F0+6), .07, None, 8, PAINT, BLK)

for y, d in ((203.35, 1), (230.65, -1)):
    box(isl, (0, y+d*.03, DK+2.05), (9.8, .06, 2.15), PAINT, GUN)
    for nm, u, ww in ((('ship', 2.86, 3.7), ('radar', 0, 1.85), ('flight', -2.86, 3.7)) if d > 0 else (('flight', -2.86, 3.7), ('reactor', 0, 1.85), ('nav', 2.86, 3.7))): display(isl, nm, (u, y+d*.06, DK+2.05), (-d, 0, 0), (0, 0, 1), ww, 1.85, 0, .045)
# lights
for y in (195., 205.): sock(f'Light_Room_Ready_{int(y)}', (0, y, F0+3.1))
for y in (228., 240.): sock(f'Light_Room_Work_{int(y)}', (0, y, F0+4.7))
sock('Light_Room_Pass', (3.2, 217, F0+5.4)); sock('Light_Room_Pass2', (-3.2, 217, F0+5.4)); sock('Light_Dim_Control_1', (0, 210, DK+3.1)); sock('Light_Dim_Control_2', (0, 224, DK+3.1))
sock('Spawn_Player', (14, 208, F0), note='player start, facing the pads'); sock('Spawn_Control', (0, 214, DK))

# ================================================================== MOVING PARTS (own nodes)
for sx, L in ((1, 'A'), (-1, 'B')):
    for nm, y, z in (('Ready', 200., F0), ('Control', 206., DK)):
        for k, d in ((1, -1), (2, 1)): item(f'Door_{nm}_{L}_{k}', leaf, M.Translation((sx*(I-w/2), y+d*.4, z)) @ (M.Rotation(math.pi, 4, 'Z') if d > 0 else M()), {'slide': .76})
crane = proto('CraneBridge'); box(crane, (25.5, 0, CEIL-2.25), (26, .5, .7), HULL, OCH, .05); box(crane, (25.5, 0, CEIL-2.62), (26, .8, .1), HULL, OCH)
for x in (13, 38): box(crane, (x, 0, CEIL-2.05), (.8, 2.4, .4), HULL, DARK, .05)
trol = proto('CraneTrolley'); box(trol, (0, 0, 0), (1.6, 1.5, .6), HULL, DARK, .06)
for d in (-.18, .18): cyl(trol, (d, 0, -5.2), (d, 0, -.3), .025, None, 5, PAINT, STEEL, False)
box(trol, (0, 0, -5.4), (.7, .4, .5), PAINT, YEL, .05); cyl(trol, (0, 0, -5.95), (0, 0, -5.65), .06, None, 6, PAINT, STEEL); box(trol, (.1, 0, -6.0), (.3, .08, .08), PAINT, STEEL)
fld = proto('Field'); a = [(edge(YA)+.15, YA+.5, F0), (edge(YB)+.15, YB-.5, F0), (slope(YB, CEIL-.8)-.3, YB-.5, CEIL-.8), (slope(YA, CEIL-.8)-.3, YA+.5, CEIL-.8)]; fld.face(a, FIELD); fld.face(a[::-1], FIELD)
fld2 = proto('Field2'); fld2.mat(RX); fld2.face(a, FIELD); fld2.face(a[::-1], FIELD)
item('ContainmentField_A', fld, M()); item('ContainmentField_B', fld2, M())

# ---- fighters on the pads
sh, scol = fighter.build()
k = 1
for sx, pads in ((1, (0, 2)), (-1, (0, 1))):
    for p in pads: item(f'Fighter_{k}', sh, M.Translation((sx*PX, PADS[p], F0)) @ M.Rotation(-sx*math.pi/2+R.uniform(-.05, .05), 4, 'Z')); col_nodes[f'FighterCollider_{k}'] = (scol, ITEMS[-1][2]); k += 1

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
root = add('HangarInterior', None); obs = [add(s.name, mesh(s), root) for s in (st, br, bl, isl, prop)]
cache = {}
def shared(s):
    if s.name not in cache: cache[s.name] = mesh(s)
    return cache[s.name]
for n, s, m, ex in ITEMS: add(n, shared(s), root, m, ex)
for sx, L in ((1, 'A'), (-1, 'B')):
    c_ = add(f'Crane_{L}', shared(crane), root, M.Translation((0, 226, 0)) @ (M() if sx > 0 else M.Rotation(math.pi, 4, 'Z')), {'travel_m': 26.}); add(f'CraneTrolley_{L}', shared(trol), c_, M.Translation((23, 0, CEIL-2.75)))
for n, p, ex in SOCK: add('Socket_'+n, None, root, M.Translation(p), ex)
bake = obs+[next(o for o in bpy.data.objects if o.data == shared(q)) for q in (sh, crane, trol)]
hide = [o for o in bpy.data.objects if o.name.startswith('Containment')]
bake_ao(bake, hide); sc = bpy.context.scene; w = sc.world
for o in hide:
    for q in list(o.data.color_attributes): o.data.color_attributes.remove(q)
vis = list(bpy.data.objects); T = sum(len(o.data.polygons) for o in vis if o.data); export(f'{OUT}/interior_hangar.glb', vis, export_tangents=True)
croot = add('HangarCollision', None); cs = [croot, add('Collision', mesh(col, True), croot)]+[add(n, mesh(s, True), croot, m) for n, (s, m) in col_nodes.items()]
export(f'{OUT}/interior_hangar_collider.glb', cs, export_materials='NONE'); print('tris', T, 'collider faces', sum(len(o.data.polygons) for o in cs if o.data), 'nodes', len(vis))
for o in cs: bpy.data.objects.remove(o)

if REN:
    w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.01, .012, .018, 1)
    for n, p, _ in SOCK:
        if n.startswith('Light_'): l = bpy.data.lights.new('l', 'POINT'); l.energy = 9000 if 'Bay' in n else 500 if 'Room' in n else 160; l.color = (1, .9, .76); l.shadow_soft_size = 1.; o = add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = 1.7; VW = {'gate': ((-7.2, 214, F0+1.7), (0, 218.5, F0+2.4), 16), 'bay': ((39, 189, F0+E+2.5), (16, 226, F0+4), 20), 'floor': ((14, 206, F0+E), (30, 238, F0+3.4), 20), 'control': ((-5.2, 207.2, DK+E), (9, 226, DK+1.0), 20), 'table': ((2.6, 214.6, DK+1.7), (-.2, 217.6, DK+1.35), 24), 'desk': ((I-3.0, 212.2, DK+1.75), (I-.9, 214.2, DK+1.05), 24), 'ready': ((5.6, 190.5, F0+E), (-3, 206, F0+1.1), 18), 'work': ((-6.2, 229.5, F0+E), (3, 237, F0+1.2), 18), 'ship': ((36.5, 227.5, F0+2.6), (25.2, 235, F0+3.6), 24), 'shipback': ((13.6, 225.6, F0+5.2), (27, 236, F0+3.8), 24), 'gallery': ((9.4, 192, DK+E), (24, 232, F0+3), 20)}
    for k_ in (sys.argv[5].split(',') if len(sys.argv) > 5 else VW):
        p, t, f = VW[k_]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/h_{k_}.png'; bpy.ops.render.render(write_still=True)
