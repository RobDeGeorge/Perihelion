"""The bridge, deck 1. Same room space as the other rooms: x to starboard, y towards the bow, z up from the floor, origin at YC on the centreline.
The window frames sit exactly behind the mullions of the shell's glazing band (ring2 in build_ship.py), so inside and outside match."""
from interior_kit import *
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, box as rect
YC, AFT, CEIL, TOP, PIT = 221.6, 203.3, 3.7, 5.0, -1.1
SILL, HEAD, WALL = .80, 3.45, .45                                       # window opening, and how far the inside skin stands in from the glass
PX0, PX1, PY0, PY1 = 3.6, 11.6, 213.5, 230.5                            # crew pits, port and starboard
SX0, SX1 = 6.5, 8.7                                                     # steps down into each pit, at its aft end
CREAM = (.70, .67, .58); PAD = (.36, .20, .11); NAVY = (.10, .13, .19); CASE = (.11, .12, .13)                        # CASE: backs of screens and chairs
UP, FWD, SB = V((0, 0, 1)), V((0, 1, 0)), V((1, 0, 0))
def ring2(a, b, wr, wf, cut=6): return [V(q) for q in ((wr-cut, a, 0), (wr, a+cut, 0), (wf, b-cut*1.6, 0), (wf-cut*1.2, b, 0), (-wf+cut*1.2, b, 0), (-wf, b-cut*1.6, 0), (-wr, a+cut, 0), (-wr+cut, a, 0))]
R0, R1 = ring2(181, 240, 22.5, 17.5), ring2(181, 242.5, 23.5, 18.8)     # glazing at the floor and 4 m up, as in build_ship.py
EDGES = (1, 2, 3, 4, 5); U0 = {i: 0. for i in EDGES}; U1 = {i: 1. for i in EDGES}
U0[1] = (AFT-187)/(230.4-187); U1[5] = 1-U0[1]
def bays(i): return max(2, int((R0[i+1]-R0[i]).length/3))
def inward(i): e = (R0[i+1]-R0[i]).normalized(); return V((-e.y, e.x, 0))
def P(i, u, z, d):
    """point on glazing edge i: u along it, z up, d in from the glass"""
    return R0[i].lerp(R0[i+1], u).lerp(R1[i].lerp(R1[i+1], u), z/4)+inward(i)*d+UP*z
def outline(z, d):
    """inside edge of the room at height z, d in from the glass, as plan points"""
    L = [(P(i, 0, z, d), P(i, 1, z, d)) for i in EDGES]; q = [None]*4
    def meet(a, b, c, e): r, s_ = b-a, e-c; k = ((c-a).x*s_.y-(c-a).y*s_.x)/(r.x*s_.y-r.y*s_.x); return a+r*k
    q = [meet(*L[k], *L[k+1]) for k in range(4)]; f = lambda a, b: a+(b-a)*((AFT-a.y)/(b.y-a.y)); s0, s1 = f(*L[0]), f(*L[4]); return [(p.x, p.y) for p in (s1, s0, *q)]
def hexa(s, p, mat, c, col=None, skip=()):
    """six-sided block from two matching four-point rings; faces turn outwards by themselves"""
    p = [V(q) for q in p]; m = sum(p, V())/8
    for k, f in enumerate(((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))):
        if k in skip: continue
        q = [p[i] for i in f]; n = (q[1]-q[0]).cross(q[2]-q[0]); q = q if n.dot(q[0]+q[2]-m*2) > 0 else q[::-1]
        for t, a, b in ((s, mat, c), (col, HULL, OFF)):
            if t: t.face(q, a, b)
def ledge(i, u0, u1, prof): return [P(i, u, z, d) for u in (u0, u1) for z, d in prof]
def flat(s, poly, z, up, mat, c):
    rings = [[V((*q, z)) for q in list(r.coords)[:-1]] for r in [poly.exterior]+list(poly.interiors)]; pts = [q for r in rings for q in r]
    for t in tessellate_polygon(rings):
        f = [pts[k] for k in t]; nz = (f[1]-f[0]).cross(f[2]-f[0]).z
        if abs(nz) > .001: s.face(f if (nz > 0) == up else f[::-1], mat, c)
def solid(s, col, lo, hi, mat=HULL, c=OFF, ch=0.): lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, c, ch); box(col, (lo+hi)/2, hi-lo)
def rail(s, col, a, b, z=0.):
    a, b = V((*a, z)), V((*b, z)); L = (b-a).length; n = max(1, round(L/1.6))
    for i in range(n+1): q = a.lerp(b, i/n); cyl(s, q, q+UP*1.02, .028, None, 8, PAINT, GUN)
    for h, r, c in ((1.04, .035, YEL), (.62, .018, STEEL), (.32, .018, STEEL)): cyl(s, a+UP*h, b+UP*h, r, None, 8, PAINT, c)
    d = (b-a)/L; obox(col, (a+b)/2, d, UP.cross(d), UP, L/2, .06, 1.1, HULL, OFF)
def frame_of(ang):
    """facing direction and the right hand of someone facing it; ang 0 = bow, positive = to port"""
    return V((-math.sin(ang), math.cos(ang), 0)), V((math.cos(ang), math.sin(ang), 0))
def part(s, o, r, f, lo, hi, mat, c, ch=0.):
    """box given in a seat's own axes (right, forward, up)"""
    old = s.M; s.mat(old @ M(((r.x, f.x, 0, o[0]), (r.y, f.y, 0, o[1]), (0, 0, 1, o[2]), (0, 0, 0, 1)))); lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, c, ch); s.mat(old)
def chair(s, col, x, y, z, ang, c=PAD, w=.54, tall=.72):
    f, r = frame_of(ang); o = (x, y, z); p = lambda *a: part(s, o, r, f, *a)
    cyl(s, o, V(o)+UP*.05, .30, .24, 16, PAINT, GUN); cyl(s, o, V(o)+UP*.40, .05, None, 10, PAINT, STEEL, False)
    p((-w/2, -.25, .40), (w/2, .28, .52), CLOTH, c, .04); p((-w/2, -.33, .55), (w/2, -.21, .55+tall), CLOTH, c, .04); p((-w/2+.10, -.32, .58+tall), (w/2-.10, -.23, .76+tall), CLOTH, shade(c, 1.25), .035); p((-.05, -.31, .42), (.05, -.27, .60), PAINT, STEEL)
    for k in (-1, 1): p((k*(w/2+.06)-.04, -.20, .68), (k*(w/2+.06)+.04, .22, .73), PAINT, GUN, .012); p((k*(w/2+.06)-.02, -.05, .46), (k*(w/2+.06)+.02, .01, .68), PAINT, STEEL)
    box(col, V(o)+UP*.55, (.5, .5, 1.1))
def station(s, col, x, y, z, w, names, ang=0., deep=.85):
    """desk with a sloping key bed and a bank of monitors, used from the side away from `ang`"""
    f, r = frame_of(ang); O = V((x, y, z)); at = lambda a, b, h: O+r*a+f*b+UP*h; p = lambda *a: part(s, O, r, f, *a); n = w/2
    p((-n, .10, 0), (n, deep-.05, .62), HULL, NAVY); p((-n-.03, .0, 0), (-n+.05, deep, .70), PAINT, GUN); p((n-.05, .0, 0), (n+.03, deep, .70), PAINT, GUN); part(col, O, r, f, (-n, 0, 0), (n, deep, 1.0), HULL, OFF)
    p((-n+.1, .085, .10), (n-.1, .10, .50), MECH, DARK); a, b, c_, d = at(-n, 0, .70), at(n, 0, .70), at(n, deep, .88), at(-n, deep, .88); s.face([a, b, c_, d], PAINT, (.13, .14, .15)); s.face([at(-n, 0, .62), at(n, 0, .62), b, a], PAINT, GUN); s.face([at(n, deep, 0), at(-n, deep, 0), d, c_], HULL, GREY)
    s.face([at(-n, 0, .62), at(-n, .10, .62), at(n, .10, .62), at(n, 0, .62)], PAINT, GUN)
    e = (d-a).normalized(); on = lambda u, k: a.lerp(b, u).lerp(d.lerp(c_, u), k)+UP*.002; seats = max(1, round(w/2.2)); W = w/seats
    for q in range(seats):
        U = lambda t: (q+.5+t/W)/seats
        keys(s, on(U(0), .27), r, e, .56, .19, 14, 4, .05); keys(s, on(U(-.62), .28), r, e, .38, .19, 6, 3, .5); keys(s, on(U(.62), .28), r, e, .38, .19, 5, 2, .4); keys(s, on(U(-.45), .66), r, e, .62, .15, 10, 2, .3); keys(s, on(U(.45), .66), r, e, .62, .15, 10, 2, .3)
        for t, nm, ww in names[q % len(names)]: o = at((U(t)-.5)*w, deep-.16, 1.18); part(s, at((U(t)-.5)*w, deep-.10, .82), r, f, (-.05, -.03, 0), (.05, .03, .2), PAINT, GUN); display(s, nm, o, r, (UP+f*.14).normalized(), ww, .42, 6 if ww < .6 else 10, .02); part(s, o, r, f, (-ww/2-.015, .02, -.25), (ww/2+.015, .07, .21), PAINT, CASE, .01)
PAIR = ([(-.46, 'comms', .42), (.24, 'nav', .84)], [(-.24, 'ship', .84), (.46, 'radar', .42)]); TRIO = ([(-.50, 'guns', .42), (0, 'radar', .42), (.50, 'log', .42)], [(-.50, 'reactor', .42), (0, 'life', .42), (.50, 'planet', .42)]); WIDE = ([(-.24, 'flight', .84), (.46, 'comms', .42)], [(-.46, 'life', .42), (.24, 'service', .84)])

def build(s, col):
    s.fine = (1.2, 1.7); col.mat(M.Translation((0, -YC, 0))); s.mat(col.M); glazing(s, col); floors(s, col); ceiling(s); aft_wall(s, col); dais(s, col); helm(s, col); s.mat(M.Translation((0, -YC, 0)))
    for sx in (1, -1): pit(s, col, sx); gallery(s, col, sx)
    tables(s, col); s.mat(M()); col.mat(M())

def glazing(s, col):
    for i in EDGES:
        k = bays(i); out = -inward(i); r = V((out.y, -out.x, 0)); us = [U0[i]]+[m/k for m in range(k+1) if U0[i]+.01 < m/k < U1[i]-.01]+[U1[i]]
        a, b = U0[i], U1[i]; q = [P(i, a, 0, WALL), P(i, b, 0, WALL), P(i, b, CEIL, WALL), P(i, a, CEIL, WALL)]; col.face(q[::-1], HULL, OFF)
        for u0, u1 in zip(us, us[1:]):
            f = lambda z0, z1, d0, d1: [P(i, u1, z0, d0), P(i, u0, z0, d0), P(i, u0, z1, d1), P(i, u1, z1, d1)]
            s.face(f(SILL, HEAD, .30, .30), GLASS); s.face(f(SILL, SILL, WALL, .30), PAINT, GUN); s.face(f(HEAD, HEAD, .30, WALL), PAINT, GUN); s.face(f(HEAD, CEIL, WALL, WALL), HULL, CREAM); s.face(f(0, SILL, WALL, WALL), HULL, CREAM)
            L = (P(i, u1, 0, 0)-P(i, u0, 0, 0)).length; e = .12/(R0[i+1]-R0[i]).length
            for z0, z1 in ((SILL-.06, SILL+.07), (HEAD-.07, HEAD+.06)): hexa(s, ledge(i, u0, u1, ((z0, WALL-.16), (z1, WALL-.16), (z1, WALL+.05), (z0, WALL+.05))), PAINT, OCH)
            hexa(s, ledge(i, u0+e, u1-e, ((0, WALL), (.72, WALL), (.62, WALL+.52), (.08, WALL+.46))), HULL, NAVY, col)          # instrument ledge under every pane
            if L < 1.6: continue
            c = P(i, (u0+u1)/2, 0, 0); o = lambda x, d: c-out*d+UP*(.72-.10*(d-WALL)/.52+.004)+r*x; up = (out*.52+UP*.10).normalized(); n = round(u0*k)+i
            screen(s, ('comms', 'radar', 'life', 'log', 'guns', 'reactor', 'planet')[n % 7], o(0, WALL+.25), r, up, .36, .36); keys(s, o(-.62, WALL+.25), r, up, .62, .30, 9, 4, .25); keys(s, o(.62, WALL+.25), r, up, .62, .30, 8, 3, .35)
            box_ = P(i, (u0+u1)/2, .34, WALL+.50); keys(s, box_, r, UP, .9, .10, 10, 1, .3)
        for m in range(k+1):                       # posts behind the shell's mullions
            u = m/k; L = (R0[i+1]-R0[i]).length; w = .17/L
            if U0[i]+.004 < u < U1[i]-.004 and 0 < m < k: hexa(s, ledge(i, u-w, u+w, ((0, .16), (CEIL, .16), (CEIL, WALL+.16), (0, WALL+.16))), HULL, (.60, .57, .50)); [hexa(s, ledge(i, u-w*.45, u+w*.45, ((z, WALL+.1), (z+.5, WALL+.1), (z+.5, WALL+.19), (z, WALL+.19))), PAINT, OCH if z < 3 else GUN) for z in (1.0, 3.05)]
    q0, q1 = outline(0, .34), outline(CEIL, .34)    # thicker posts where the band turns
    for j in (2, 3, 4, 5):
        a, b = V((*q0[j], 0)), V((*q1[j], CEIL)); m = (V((0, 221, 0))-a).to_2d().normalized(); m = V((*m, 0)); t = V((-m.y, m.x, 0)); hexa(s, [a+t*.30, b+t*.30, b+t*.30+m*.55, a+t*.30+m*.55, a-t*.30, b-t*.30, b-t*.30+m*.55, a-t*.30+m*.55], HULL, (.60, .57, .50), col)
        for z in (1.1, 1.5, 1.9): cyl(s, a.lerp(b, z/CEIL)+m*.54, a.lerp(b, z/CEIL)+m*.575, .05, None, 12, STRIP if z == 1.5 else PAINT, GUN)

def floors(s, col):
    base = Polygon(outline(0, WALL-.05)); holes = [rect(a, PY0, b, PY1) for a, b in ((PX0, PX1), (-PX1, -PX0))]; F = base.difference(holes[0]).difference(holes[1])
    for t in (s, col): flat(t, F, 0, True, FLOOR, WARM)
    for t in (s, col): t.face([(-.85, AFT-.25, 0), (.85, AFT-.25, 0), (.85, AFT, 0), (-.85, AFT, 0)], FLOOR, WARM)
    # the ship's mark inside the door
    x, y, z = 0, 208.4, .006; at = lambda r, a: (x+r*math.sin(a), y+r*math.cos(a), z); n = 48
    for r0, r1, c in ((1.95, 2.02, OCH), (1.50, 1.86, NAVY)):
        for i in range(n): a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; s.face([at(r0, b), at(r0, a), at(r1, a), at(r1, b)][::-1], PAINT, c)
    for sg in (1, -1): s.face([(x, y+1.30, z), (x+sg*.10, y+.55, z), (x+sg*.42, y+.10, z), (x+sg*.42, y-.12, z), (x+sg*.12, y-.22, z), (x+sg*.12, y-.62, z), (x+sg*.46, y-.80, z), (x+sg*.46, y-1.15, z), (x, y-1.02, z)][::-sg], PAINT, OCH)
    for t, a0, st in (('ISV PERIHELION', -.92, .142), ('HOLD FAST', 2.62, .13)):
        for i, ch in enumerate(t): a = a0+i*st if a0 < 0 else a0+(len(t)-1-i)*st; q = V(at(1.68, a)); u = V((math.sin(a), math.cos(a), 0))*(1 if a0 < 0 else -1); (text(s, ch, .24, q+UP*.002, V((u.y, -u.x, 0)), u, PAINT, WHT, 1) if ch != ' ' else None)
    # a lit centreline from the door to the helm, and edge lines round the pits
    for x in (-2.5, 2.5): box(s, (x, 224.6, .012), (.05, 11.6, .024), STRIP)
    for a, b in ((PX0, PX1), (-PX1, -PX0)):
        for lo, hi in (((a-.16, PY0-.16), (b+.16, PY0-.06)), ((a-.16, PY1+.06), (b+.16, PY1+.16))): s.face([(lo[0], lo[1], .008), (hi[0], lo[1], .008), (hi[0], hi[1], .008), (lo[0], hi[1], .008)], PAINT, YEL)

def ceiling(s):
    X, a, b = 11.4, 205.6, 232.2; flat(s, Polygon(outline(CEIL, WALL-.05)).difference(rect(-X, a, X, b)), CEIL, False, HULL, STEEL)
    s.face([(-X, b, TOP), (X, b, TOP), (X, a, TOP), (-X, a, TOP)], MECH, STEEL)
    for p, q in (((-X, a), (X, a)), ((X, a), (X, b)), ((X, b), (-X, b)), ((-X, b), (-X, a))): s.face([(*q, CEIL), (*p, CEIL), (*p, TOP), (*q, TOP)], HULL, GREY)
    n = 6
    for i in range(1, n): y = lerp(a, b, i/n); box(s, (0, y, TOP-.22), (2*X, .34, .44), HULL, GUN); box(s, (0, y, TOP-.46), (2*X, .12, .05), PAINT, OCH)
    for x, r, c, d in ((-9.6, .20, RUST, .32), (-9.1, .10, STEEL, .2), (9.4, .26, STEEL, .36), (8.8, .09, OCH, .2), (-3.6, .13, OCH, .24), (3.6, .13, STEEL, .24)): cyl(s, (x, a, TOP-d-.35), (x, b, TOP-d-.35), r, None, 12, PAINT, c, False); [cyl(s, (x, lerp(a, b, t), TOP-d-.35), (x, lerp(a, b, t)+.12, TOP-d-.35), r+.03, None, 12, PAINT, GUN) for t in (.12, .38, .62, .88)]
    for i in range(n):
        y = lerp(a, b, (i+.5)/n)
        for x in (-6.6, 6.6): box(s, (x, y, TOP-.52), (3.0, .62, .12), PAINT, STEEL, .02); box(s, (x, y, TOP-.59), (2.8, .46, .02), BAY); [cyl(s, (x+k, y, TOP-.5), (x+k, y, TOP), .02, None, 6, PAINT, STEEL, False) for k in (-1.3, 1.3)]
        box(s, (0, y, TOP-.14), (2.2, 2.6, .10), MECH, GREY)
    for i in EDGES:                                # light troughs that follow the windows
        k = bays(i)
        for m in range(k):
            u = (m+.5)/k
            if not U0[i] < u < U1[i]: continue
            c = P(i, u, CEIL, 1.7); d = (R0[i+1]-R0[i]).normalized(); obox(s, c-UP*.10, d, UP.cross(d), UP, .95, .16, .10, PAINT, STEEL, 0, True); obox(s, c-UP*.115, d, UP.cross(d), UP, .85, .09, .02, BAY, OFF, 0, True)

def aft_wall(s, col):
    o0, o1 = outline(0, WALL-.05), outline(CEIL, WALL-.05); x0, x1, w, h = o0[1][0], o1[1][0], .85, 2.2; y = AFT
    def wall(t, m, c):
        for k in (-1, 1): f = [(k*w, y, 0), (k*x0, y, 0), (k*x1, y, CEIL), (k*w, y, CEIL)]; t.face(f[::-1] if k > 0 else f, m, c)
        t.face([(w, y, h), (-w, y, h), (-w, y, CEIL), (w, y, CEIL)], m, c)
        for k in (-1, 1): f = [(k*w, y-.25, 0), (k*w, y, 0), (k*w, y, h), (k*w, y-.25, h)]; t.face(f if k < 0 else f[::-1], PAINT, GUN)
        t.face([(-w, y, h), (w, y, h), (w, y-.25, h), (-w, y-.25, h)][::-1], PAINT, GUN)
    wall(s, HULL, CREAM); wall(col, HULL, OFF); BK = -SB                 # reading direction for someone facing aft
    for k in (-1, 1): solid(s, col, (k*1.0-.15, y, 0), (k*1.0+.15, y+.16, h+.15), PAINT, OCH)
    box(s, (0, y+.08, h+.28), (2.3, .16, .26), PAINT, OCH); text(s, 'LIFTS AND STAIRS', .15, (0, y+.165, h+.28), BK, UP, PAINT, BLK, 2); text(s, 'ISV PERIHELION', .46, (0, y+.02, 3.18), BK, UP, PAINT, GUN, 3)
    for k in (-1, 1): keys(s, (k*1.42, y, 1.35), BK, UP, .18, .24, 3, 4, .35); box(s, (k*1.42, y+.015, 1.56), (.18, .03, .05), GREEN)
    import notices; notices.lead_loops(s, (-1.56, y, 2.02), BK)
    # wall displays, then equipment racks out to the windows
    for k, a, b in ((1, 'ship', 'reactor'), (-1, 'nav', 'planet')):
        box(s, (k*6.1, y+.05, 1.95), (8.3, .10, 2.9), PAINT, GUN); display(s, a, (k*4.65, y+.10, 2.0), BK, UP, 4.9, 2.45, 0, .05); display(s, b, (k*8.5, y+.10, 2.0), BK, UP, 2.45, 2.45, 0, .05); box(s, (k*6.1, y+.12, .62), (8.3, .24, .10), PAINT, OCH); keys(s, (k*6.1, y+.10, .40), BK, UP, 5.0, .14, 50, 1, .3)
        for i in range(6):
            x = k*(11.35+i*1.36); solid(s, col, (x-.62, y, 0), (x+.62, y+.72, 2.55), HULL, NAVY if i % 2 else GREY); fy = y+.72
            if i % 3 == 0: display(s, ('log', 'life')[i//3], (x, fy, 1.75), BK, UP, .62, .62, 8); keys(s, (x, fy, 1.05), BK, UP, .95, .34, 14, 5, .22); box(s, (x, fy+.01, .45), (1.0, .02, .6), MECH, DARK)
            elif i % 3 == 1:
                for z in (.45, .80, 1.15, 1.50, 1.85, 2.20): box(s, (x, fy+.012, z), (1.08, .024, .30), PAINT, STEEL if z != 1.15 else GUN, .006); keys(s, (x+.28, fy+.024, z), BK, UP, .36, .10, 8, 2, .5, False); [box(s, (x-.30-.05*q, fy+.026, z), (.02, .006, .18), PAINT, BLK) for q in range(4)]; box(s, (x+.0, fy+.045, z-.08), (.16, .04, .02), PAINT, BLK)
            else: display(s, 'comms' if k > 0 else 'guns', (x, fy, 1.95), BK, UP, .46, .46, 6); [cyl(s, (x+dx, fy, z), (x+dx, fy+.03, z), .075, None, 16, PAINT, WHT) or cyl(s, (x+dx, fy+.03, z), (x+dx, fy+.034, z), .062, None, 16, PAINT, BLK) or box(s, (x+dx+.012, fy+.037, z+.012), (.008, .004, .06), PAINT, (.9, .3, .1)) for dx in (-.36, -.12, .12, .36) for z in (1.42, 1.18)]; box(s, (x, fy+.01, .55), (1.0, .02, .8), MECH, GREY)
        box(s, (k*14.75, y+.36, 2.85), (8.1, .5, .35), MECH, STEEL); [cyl(s, (k*(11.4+q*1.5), y+.5, 2.55), (k*(11.4+q*1.5), y+.5, CEIL), .07, None, 8, PAINT, (RUST, OCH, STEEL)[q % 3], False) for q in range(5)]
    for x, yy in [(x, yy) for x in (-12.15, 12.15) for yy in (211.6, 231.9)]:         # columns under the raised roof
        solid(s, col, (x-.36, yy-.36, 0), (x+.36, yy+.36, CEIL), HULL, CREAM, .06); box(s, (x, yy, .12), (.86, .86, .24), PAINT, GUN, .03); box(s, (x, yy, CEIL-.12), (.86, .86, .24), PAINT, GUN, .03)
        for z in (1.25, 1.65, 2.05): box(s, (x, yy-.37, z), (.52, .04, .34), CLOTH, PAD, .015)
        sg = 1 if x > 0 else -1; display(s, 'log' if yy < 220 else 'comms', (x-sg*.36, yy, 1.62), V((0, sg, 0)), UP, .34, .34, 5); keys(s, (x-sg*.36, yy, 1.20), V((0, sg, 0)), UP, .22, .20, 4, 4, .3); cyl(s, (x+sg*.44, yy, .55), (x+sg*.44, yy, 1.05), .075, None, 12, PAINT, (.60, .06, .04)); cyl(s, (x+sg*.44, yy, 1.05), (x+sg*.44, yy, 1.15), .03, None, 8, PAINT, BLK)

def dais(s, col):
    x, y = 0, 215.3
    for k, (r, z) in enumerate(((3.1, .18), (2.65, .36))): cyl(s, (x, y, z-.18), (x, y, z), r, None, 32, HULL, GUN, True, False); cyl(col, (x, y, z-.18), (x, y, z), r, None, 32, HULL, OFF, True, False); cyl(s, (x, y, z-.05), (x, y, z-.03), r+.012, None, 32, STRIP, OFF, False)
    n = 32; s.face([(x+2.45*math.cos(2*math.pi*i/n), y+2.45*math.sin(2*math.pi*i/n), .364) for i in range(n)], CLOTH, (.13, .15, .17)); z = .364
    # captain's chair: high back, wide arms with their own displays
    f, r = FWD, SB; o = V((x, y+.1, z)); p = lambda *a: part(s, o, r, f, *a); c = (.42, .16, .07)
    cyl(s, o, o+UP*.08, .52, .44, 24, PAINT, GUN); cyl(s, o, o+UP*.38, .10, None, 14, PAINT, STEEL, False); p((-.36, -.32, .36), (.36, .40, .52), CLOTH, c, .06)
    for a in range(4): p((-.35, -.46, .54+a*.27), (.35, -.30, .795+a*.27), CLOTH, shade(c, 1+.10*(a % 2)), .05)
    p((-.40, -.52, .36), (.40, -.42, 1.62), PAINT, CASE, .03); [p((-.28, -.535, z_), (.28, -.51, z_+.03), PAINT, OCH) for z_ in (.62, 1.38)]
    for k in (-1, 1): p((k*.43-.02, -.44, 1.0), (k*.43+.02, -.18, 1.55), PAINT, CASE, .01); p((k*.53-.13, -.36, .40), (k*.53+.13, .50, .72), HULL, NAVY, .03); q = o+r*k*.53+f*.07+UP*.72; keys(s, q-f*.24, r, f, .19, .28, 4, 6, .35); screen(s, 'log' if k < 0 else 'radar', q+f*.18+UP*.002, r, f, .20, .20); q = o+r*k*.66+f*.62; cyl(s, q-f*.16+UP*.60, q+UP*.92, .018, None, 8, PAINT, STEEL); display(s, 'orders' if k < 0 else 'planet', q+UP*1.06, r, (UP+f*.25).normalized(), .30, .30, 5, .015)
    box(col, o+UP*.8, (1.3, .95, 1.6)); mg = o+r*.53-f*.30+UP*.72; cyl(s, mg, mg+UP*.095, .036, .04, 12, PAINT, WHT); cyl(s, mg+UP*.0955, mg+UP*.0965, .033, None, 12, PAINT, (.06, .035, .02))
    for k in (-1, 1): chair(s, col, k*1.75, y-.5, z, 0, (.16, .19, .25))
    # screens hung from the roof in front of the captain
    for a, nm, w in ((-1.62, 'nav', 1.5), (0, 'helm', 1.5), (1.62, 'guns', .75)):
        o = V((a if a < 1 else 1.24, 220.2, 3.45)); display(s, nm, o, SB, (UP+FWD*.22).normalized(), w, .75, 0, .03); box(s, o+V((0, .07, 0)), (w+.05, .08, .80), PAINT, CASE, .015); [cyl(s, o+V((q*w*.35, .08, .3)), o+V((q*w*.35, .08, TOP-3.45-.3)), .025, None, 8, PAINT, STEEL, False) for q in (-1, 1)]
    cyl(s, (-2.5, 220.28, 4.05), (1.7, 220.28, 4.05), .035, None, 8, PAINT, OCH)

def helm(s, col):
    for k in (-1, 1):
        x = k*2.35; station(s, col, x, 235.1, 0, 2.6, [[(-.62, 'radar', .42), (.06, 'helm', .84), (.74, 'reactor', .42)] if k < 0 else [(-.74, 'planet', .42), (-.06, 'nav', .84), (.62, 'log', .42)]]); chair(s, col, x, 234.35, 0, 0, (.42, .16, .07), .60, .80)
        for q in (-1, 1): o = V((x+q*.72, 235.12, .74)); cyl(s, o, o+V((0, -.10, .20)), .018, None, 8, PAINT, STEEL); blob_grip(s, o+V((0, -.10, .22)))
        # overhead switch panel
        o = V((x, 235.2, 2.62)); up = V((0, .80, .32)).normalized(); d = V((0, -.32, .80)).normalized(); old = s.M; s.mat(old @ M(((1, 0, 0, o.x), (0, up.y, d.y, o.y), (0, up.z, d.z, o.z), (0, 0, 0, 1)))); box(s, (0, 0, .11), (2.2, 1.0, .18), HULL, NAVY, .03); s.mat(old)
        for a, w, nx, ny, lit in ((-.72, .6, 10, 9, .16), (0, .68, 9, 7, .3), (.72, .6, 10, 9, .16)): keys(s, o+SB*a, -SB, up, w, .78, nx, ny, lit)
        for q in (-.9, .9): cyl(s, o+SB*q+up*.2, V((x+q, 235.6, CEIL)), .03, None, 8, PAINT, STEEL, False)
    # throttle pedestal between the pilots
    solid(s, col, (-.42, 234.5, 0), (.42, 236.0, .72), HULL, NAVY, .04); box(s, (0, 235.2, .73), (.70, 1.2, .03), PAINT, BLK, .01); screen(s, 'reactor', (0, 235.58, .748), SB, FWD, .38, .38)
    for i in range(7): xx = (i-3)*.088; box(s, (xx, 234.98, .749), (.022, .36, .006), PAINT, GREY); q = V((xx, 235.0+(.02 if i != 5 else -.09), .75)); cyl(s, q, q+V((0, .02, .13)), .009, None, 6, PAINT, STEEL); box(s, q+V((0, .02, .15)), (.055, .05, .05), PAINT, RED_K if i == 5 else OCH, .012)
    keys(s, (0, 234.68, .745), SB, FWD, .56, .12, 7, 1, .7); text(s, 'THRUST', .05, (0, 234.78, .7465), SB, FWD, PAINT, WHT, 1); rail(s, col, (-6.2, 232.6), (-3.4, 232.6)); rail(s, col, (3.4, 232.6), (6.2, 232.6))
RED_K = (.60, .06, .04)
def blob_grip(s, o): cyl(s, o-UP*.05, o+UP*.09, .024, .030, 10, PAINT, BLK); cyl(s, o+UP*.09, o+UP*.10, .012, None, 8, RED, OFF)

def pit(s, col, sx):
    a, b, y0, y1, z = PX0, PX1, PY0, PY1, PIT; T = M.Translation((0, -YC, 0)) @ M.Diagonal((sx, 1, 1, 1)); s.mat(T); col.mat(T)
    for t in (s, col):
        t.face([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], FLOOR, (.62, .62, .66))
        for p, q in (((a, y0), (b, y0)), ((b, y0), (b, y1)), ((b, y1), (a, y1)), ((a, y1), (a, y0))): t.face([(*q, z), (*p, z), (*p, 0), (*q, 0)], HULL, GREY)
    for x, k in ((a, 1), (b, -1)): box(s, (x+k*.02, (y0+y1)/2, z+.10), (.04, y1-y0-.4, .05), STRIP); box(s, (x+k*.015, (y0+y1)/2, z+.62), (.03, y1-y0-1, .5), MECH, DARK)
    box(s, ((a+b)/2, y1-.02, z+.10), (b-a-.4, .04, .05), STRIP)
    for i in range(4): solid(s, col, (SX0, y0, z), (SX1, y0+(i+1)*.34, -.22*(i+1)), HULL, GUN); box(s, ((SX0+SX1)/2, y0+(i+1)*.34-.03, -.22*(i+1)+.004), (SX1-SX0, .06, .012), PAINT, YEL)
    for x in (SX0, SX1): cyl(s, (x, y0+.02, .95), (x, y0+1.5, -.05), .03, None, 8, PAINT, YEL); cyl(s, (x, y0+1.5, z), (x, y0+1.5, -.05), .03, None, 8, PAINT, GUN)
    rail(s, col, (a, y0-.08), (SX0-.05, y0-.08)); rail(s, col, (SX1+.05, y0-.08), (b, y0-.08)); rail(s, col, (b+.08, y0), (b+.08, y1)); rail(s, col, (a, y1+.08), (b, y1+.08))
    solid(s, col, (a-.30, y0, 0), (a, y1, .92), HULL, NAVY); box(s, (a-.15, (y0+y1)/2, .95), (.40, y1-y0+.1, .06), PAINT, OCH, .015)        # parapet along the walkway
    s.mat(M.Translation((0, -YC, 0))); col.mat(s.M)
    for i in range(5): y = 216.6+i*3.0; keys(s, (sx*(a-.30), y, .55), V((0, sx, 0)), UP, 1.2, .26, 16, 4, .18); box(s, (sx*(a-.305), y+1.45, .55), (.02, .9, .4), MECH, DARK); display(s, ('log', 'guns', 'life', 'comms', 'reactor')[i], (sx*a, y, .38), V((0, -sx, 0)), UP, .62, .62, 8)
    L = 'GUNNERY AND SENSORS' if sx > 0 else 'ENGINEERING AND FLIGHT'; text(s, L, .30, (sx*b-sx*.012, 222, -.22), V((0, -sx, 0)), UP, PAINT, WHT, 2)
    xc = sx*(a+b)/2
    for j, (y, n) in enumerate(((217.4, PAIR if sx > 0 else WIDE), (221.6, TRIO), (225.8, WIDE if sx > 0 else PAIR))):
        station(s, col, xc, y, z, 4.8, n)
        for q in (-1.2, 1.2): chair(s, col, xc+q, y-.62, z, .0 if (j+(q > 0)) % 3 else .5*sx)
    for q, nm in ((-2.3, 'guns' if sx > 0 else 'reactor'), (0, 'radar' if sx > 0 else 'ship'), (2.3, 'planet' if sx > 0 else 'life')): w = 1.6 if nm == 'ship' else .8; display(s, nm, (xc+q, y1, -.60), SB, UP, w, .8, 10)
    # headsets, mugs and paper on the desks
    import random; k = random.Random(sx)
    for y in (217.4, 221.6, 225.8):
        q = V((xc+k.uniform(-.15, .15), y+.62, z+.835)); cyl(s, q, q+UP*.095, .036, .04, 12, PAINT, k.choice((OCH, WHT, (.10, .28, .32)))); cyl(s, q+UP*.0955, q+UP*.0965, .033, None, 12, PAINT, (.06, .035, .02))

def gallery(s, col, sx):
    """seats at the window consoles down each side"""
    e = 1 if sx > 0 else 5; k = bays(e); out = -inward(e); ang = math.atan2(-out.x, out.y)
    for m in range(8, 14, 2):
        q = P(e, (m+.5)/k if sx > 0 else 1-(m+.5)/k, 0, 1.75); chair(s, col, q.x, q.y, 0, ang+(.35 if m == 10 else 0))
    e = 2 if sx > 0 else 4; q = P(e, .5, 0, 1.8); out = -inward(e); chair(s, col, q.x, q.y, 0, math.atan2(-out.x, out.y))

def tables(s, col):
    x, y = 15.2, 208.6                             # plotting table with a hologram of the ship, starboard aft
    cyl(s, (x, y, 0), (x, y, .82), 1.0, 1.25, 28, HULL, NAVY); cyl(s, (x, y, .82), (x, y, .88), 1.38, None, 32, PAINT, BLK); cyl(s, (x, y, .88), (x, y, .895), 1.08, None, 32, STRIP); cyl(s, (x, y, .88), (x, y, .905), 1.0, None, 32, PAINT, BLK); screen(s, 'radar', (x, y, .912), SB, FWD, 1.36, 1.36); box(col, (x, y, .5), (2.2, 2.2, 1.)); hologram(s, (x, y, 1.62), 2.3)
    for i in range(10): a = math.pi*(i+.5)/5; keys(s, V((x+1.22*math.cos(a), y+1.22*math.sin(a), .88)), V((-math.sin(a), math.cos(a), 0)), (-math.cos(a), -math.sin(a), 0), .36, .13, 6, 2, .4)
    x, y = -15.2, 208.8                            # chart table, port aft
    solid(s, col, (x-.9, y-.5, 0), (x+.9, y+.5, .80), HULL, NAVY); box(s, (x, y, .83), (2.9, 1.6, .07), PAINT, (.46, .47, .48), .015); display(s, 'nav', (x, y+.05, .866), SB, FWD, 2.3, 1.15, 0, .04, GUN)
    for q, a in (((-1.0, -1.35), 0), ((1.0, -1.35), .3), ((-1.0, 1.4), math.pi), ((1.0, 1.4), math.pi)): chair(s, col, x+q[0], y+q[1], 0, a, (.16, .19, .25))
    for q, c in (((-1.32, -.6), OCH), ((1.3, .55), WHT)): o = V((x+q[0], y+q[1], .866)); cyl(s, o, o+UP*.095, .036, .04, 12, PAINT, c); cyl(s, o+UP*.0955, o+UP*.0965, .033, None, 12, PAINT, (.06, .035, .02))
LAMPS = [((0, 209, 3.3), 1.6, 13, 'w'), ((-7.6, 217, 3.9), 1.7, 13, 'w'), ((7.6, 217, 3.9), 1.7, 13, 'w'), ((-7.6, 226, 3.9), 1.7, 13, 'w'), ((7.6, 226, 3.9), 1.7, 13, 'w'), ((0, 221.5, 3.6), 1.1, 12, 'w'), ((0, 235.6, 3.0), .9, 11, 'c'), ((-15.3, 208.5, 3.1), 1.0, 11, 'w'), ((15.3, 208.5, 3.1), .8, 11, 'c'), ((-15.2, 222, 3.1), .9, 11, 'c'), ((15.2, 222, 3.1), .9, 11, 'c')]
def inside(p):
    """is a room-space point clear of the shell's glass?"""
    q = V(p)+FWD*YC; z = max(0, q.z)
    for i in EDGES:
        a, b = P(i, 0, z, 0), P(i, 1, z, 0); e = (b-a).normalized()
        if (q-a).dot(V((-e.y, e.x, 0))) < .02: return False
    return True
