"""Helpers shared by the big halls: solids with collision, turned shapes, stairs, rails, pipes and signs. `col` collects the collision mesh."""
from interior_kit import *
col = Sec('Collision'); UP = V((0, 0, 1)); TEAL = (.06, .30, .32)
def solid(s, lo, hi, mat=HULL, c=OFF, ch=0., coll=True):
    lo, hi = V(map(min, lo, hi)), V(map(max, lo, hi)); box(s, (lo+hi)/2, hi-lo, mat, c, ch)
    if coll: old = col.M; col.mat(s.M); box(col, (lo+hi)/2, hi-lo); col.mat(old)
def lathe(s, o, prof, n=32, mat=HULL, c=OFF, smooth=True, coll=False):
    """turns a profile [(radius, height)], bottom to top, about a vertical axis; seen from outside. Reverse the list to see it from inside"""
    o = V(o)
    for t in ([s, col] if coll else [s]):
        k = n if t is s else 12
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            a = [o+V((r*math.cos(2*math.pi*i/k), r*math.sin(2*math.pi*i/k), z)) for r, z in ((r0, z0), (r1, z1)) for i in range(k)]
            fs = [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
            if r0 < 1e-4: fs = [(i, k+(i+1) % k, k+i) for i in range(k)]
            if r1 < 1e-4: fs = [(i, (i+1) % k, k+i) for i in range(k)]
            t.shared(a, fs, mat, c, smooth)
def ring(s, o, r0, r1, z0, z1, n=32, mat=HULL, c=OFF, ch=.15, top=None):
    """square-section ring with bevelled outer edges"""
    lathe(s, o, [(r0, z0), (r1-ch, z0)], n, mat, shade(c, .7), False); lathe(s, o, [(r1-ch, z0), (r1, z0+ch), (r1, z1-ch), (r1-ch, z1)], n, mat, c, False); lathe(s, o, [(r1-ch, z1), (r0, z1)], n, mat, top or shade(c, 1.1), False); lathe(s, o, [(r0, z1), (r0, z0)], n, mat, shade(c, .8), False)
def rail(s, a, b, coll=True, c=YEL):
    a, b = V(a), V(b); L = (b-a).length; n = max(1, round(L/2)); d = (b-a)/L; m = V((-d.y, d.x, 0))*.02; k = V((0, 0, .12))
    for i in range(n+1): p = a.lerp(b, i/n); cyl(s, p, p+UP*1.1, .035, None, 5, PAINT, c, False)
    for h in (1.1, .6): cyl(s, a+UP*h, b+UP*h, .035 if h > 1 else .022, None, 5, PAINT, c, False)
    s.face([a-m, b-m, b-m+k, a-m+k], PAINT, c); s.face([a+m+k, b+m+k, b+m, a+m], PAINT, c); s.face([a-m+k, b-m+k, b+m+k, a+m+k], PAINT, c)
    if coll: u = UP*1.15; col.face([a, b, b+u, a+u]); col.face([a+u, b+u, b, a])
def flight(s, x0, x1, ya, yb, za, zb):
    """straight stair between x0 and x1, from (ya, za) to (yb, zb); collision is a ramp"""
    n = round(abs(zb-za)/.2); dy, dz = (yb-ya)/n, (zb-za)/n; lo = min(za, zb)
    for i in range(n): z = za+dz*(i+(1 if dz > 0 else 0)); box(s, ((x0+x1)/2, ya+dy*(i+.5), z-.03), (x1-x0, abs(dy)+.03, .06), FLOOR, STEEL)
    p, q = V((0, ya, za)), V((0, yb, zb)); d = UP*.32
    for x in (x0, x1):
        t = V((.04, 0, 0)); o = V((x, 0, 0)); P, Q = o+p, o+q
        for sg in (1, -1): f = [P+t*sg-d*.7, Q+t*sg-d*.7, Q+t*sg+d*.35, P+t*sg+d*.35]; s.face(f if (sg > 0) == (yb > ya) else f[::-1], PAINT, YEL)
        f = [P-t+d*.35, P+t+d*.35, Q+t+d*.35, Q-t+d*.35]; s.face(f if yb > ya else f[::-1], PAINT, YEL)
        for e, w in ((P, 1), (Q, -1)): f = [e-t-d*.7, e+t-d*.7, e+t+d*.35, e-t+d*.35]; s.face(f if (w > 0) == (yb > ya) else f[::-1], PAINT, YEL)
        f = [P-t-d*.7, P+t-d*.7, Q+t-d*.7, Q-t-d*.7]; s.face(f[::-1] if yb > ya else f, PAINT, YEL)
        for h in (1.0, .55): cyl(s, P+UP*h, Q+UP*h, .035, None, 5, PAINT, YEL, False)
        for i in range(0, n+1, 6): e = P.lerp(Q, i/n); cyl(s, e, e+UP, .03, None, 5, PAINT, YEL, False)
        u = UP*1.2; col.face([P, Q, Q+u, P+u]); col.face([P+u, Q+u, Q, P])
    r = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]; r = r if yb > ya else r[::-1]; col.face(r); col.face([V(e)-UP*.1 for e in r[::-1]])
def pipe(s, pts, r, c=GUN, mat=HULL, n=12, flange=9., fc=None):
    """pipe through the points with elbows and bolted flanges"""
    P = [V(p) for p in pts]; path = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]):
        u, w = (a-b).normalized(), (d-b).normalized(); k = min(r*1.7, (a-b).length*.45, (d-b).length*.45); p, q = b+u*k, b+w*k; path += [((1-t)**2)*p+2*t*(1-t)*b+t*t*q for t in (0, .33, .67, 1)]
    path.append(P[-1]); fr = None; rings = []
    for i, p in enumerate(path):
        d = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); u = (fr-d*fr.dot(d)).normalized() if fr else d.orthogonal().normalized(); fr = u; w = d.cross(u); rings += [p+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r for j in range(n)]
    s.shared(rings, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(path)-1) for j in range(n)], mat, c)
    for a, b in zip(P, P[1:]):
        L = (b-a).length; d = (b-a)/L; m = int((L-4*r)//flange) if L > 5*r else -1
        for i in range(m+1): e = a+d*(L/2+(i-m/2)*flange); cyl(s, e-d*.09, e+d*.09, r*1.22, None, n, MECH, fc or c)
def column(s, x, y, z0, z1, c, k, words, d=1):
    """steel column with a yellow and black guard and a number; words on the face towards d along x"""
    solid(s, (x-.36, y-.36, z0), (x+.36, y+.36, z1-.3), HULL, c, .06); solid(s, (x-.45, y-.45, z0), (x+.45, y+.45, z1-1.5), HULL, c, .08)
    for e in (-1, 1): box(s, (x+e*.42, y, z1-.55), (.08, .92, 1.1), MECH, STEEL); box(s, (x, y+e*.42, z1-.55), (.76, .08, 1.1), MECH, STEEL)      # the head slides in a sleeve, 0.76 m clear and 1.1 m long (S-160): it holds the column upright and carries nothing
    box(s, (x, y, z1-1.13), (.94, .94, .05), PAINT, YEL); box(s, (x, y, z0+1.05), (.98, .98, 2.1), PAINT, YEL); [box(s, (x, y, z0+.3+.5*q), (1.0, 1.0, .22), PAINT, BLK) for q in range(4)]; box(s, (x, y, z0+.06), (1.24, 1.24, .12), MECH, GUN)
    n = V((d, 0, 0)); r = UP.cross(n); f = V((x, y, z0))+n*.49; box(s, f+UP*2.75, (.05, .8, .95), PAINT, WHT); text(s, str(k), .42, f+n*.03+UP*2.96, r, UP, PAINT, BLK, 2)
    for i, w in enumerate(words): text(s, w, min(.13, .74/len(w)*1.45), f+n*.03+UP*(2.62-.15*i), r, UP, PAINT, (.6, .05, .03), 2)
def label(s, t, size, o, right, c=WHT, mat=PAINT): text(s, t, size, o, right, (0, 0, 1), mat, c, 2)
def handwheel(s, o, n, r, c=RED): 
    o, n = V(o), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); P = [o+n*.18+(u*math.cos(math.pi*i/6)+w*math.sin(math.pi*i/6))*r for i in range(12)]; cyl(s, o, o+n*.2, .03, None, 6, MECH, STEEL)
    for i in range(12): cyl(s, P[i], P[(i+1) % 12], .022, None, 5, PAINT, (.6, .05, .03), False)
    for i in (0, 4, 8): cyl(s, o+n*.18, P[i], .016, None, 4, PAINT, (.6, .05, .03), False)
def place(s, m, fn):
    """fn(sec, collision) models a prop round its own origin; m puts it, collision and screens included, into section s"""
    p, c = proto('p'), proto('c'); fn(p, c)
    for q, t in ((p, s), (c, col)):
        b, n = len(t.v), len(t.f); t.v += [m @ v for v in q.v]; t.f += [[b+i for i in f] for f in q.f]; t.m += q.m; t.c += q.c; t.s += q.s; t.uvs.update({n+k: u for k, u in q.uvs.items()})

def masts(s, sock, places, aim, h=6., name=lambda p: V(p), tag='Mast'):
    """standing floodlights in dark corners: a foot, a pole and two heads that look towards aim (a point, or what gives one for a place). places: feet; name: where the lamp's socket goes when the section mirrors"""
    for i, p in enumerate(places):
        p = V(p); d = V(aim(p) if callable(aim) else aim)-p; d.z = 0; d.normalize(); t = V((-d.y, d.x, 0))
        for e in (d, t): obox(s, p, e, UP.cross(e), UP, .42, .05, .06, PAINT, YEL, 0, True)
        cyl(s, p, p+UP*h, .045, .035, 10, PAINT, STEEL); obox(s, p+UP*(h-.06), t, d, UP, .62, .04, .07, PAINT, YEL, 0, True); obox(s, p+UP*.9+d*.06, t, d, UP, .13, .05, .30, PAINT, BLK, 0, True)
        for e in (-1, 1): q = p+t*.40*e+UP*(h+.05); n = (d-UP*.55).normalized(); u = t.cross(n); obox(s, q, t, u, n, .19, .15, .14, PAINT, BLK, 0, True); obox(s, q+n*.14, t, u, n, .16, .12, .012, BAY, OFF, 0, True)
        box(col, p+UP*1.0, (.3, .3, 2.)); sock.append((f'Light_Soft_{tag}{i}', name(p+d*.7+UP*(h-.1))))
