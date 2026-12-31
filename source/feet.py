"""Where one block of the ship stands on another. Nobody would run a wall into a field of panels and leave whatever shapes that cuts: the panels of the lower block stop
at a border course that runs parallel to the foot of the wall, with its joints in line with the joints of the wall, and a fairing covers the corner, as at the root of a wing.
flight.plate() records every shield panel in FIELDS; stand() cuts them back, puts scraps with the panel beside them, and builds border and fairing."""
import math
from kit import V, M, HULL, OFF, DARK, Skin, Sec, shade, lerp
from mathutils import Matrix
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
WEBF = 4.8; GAP = .09; COURSE = 2.4          # m: web frames, half a joint, width of the border course
FIELDS = []                                  # one per plate: section, corners, height of the panels over them, panels [(first face, one past the last, corners, tint)]
def plan(P): return Polygon([(p[0], p[1]) for p in P])
UP = ((1, 0, 0), (0, 1, 0), (0, 0, 1)); DOWN = ((1, 0, 0), (0, 1, 0), (0, 0, -1)); STAR = ((0, 1, 0), (0, 0, 1), (1, 0, 0)); PORT = ((0, 0, 1), (0, 1, 0), (-1, 0, 0))      # rows: the axes a joint is worked out in, the last one points away from the lower block
def newell(P): return sum(((P[i]-P[0]).cross(P[i+1]-P[0]) for i in range(1, len(P)-1)), V())
class Field:
    """a flat (or slightly twisted) piece of the lower block, in ship space. panels: drawn, by face number; raw: not drawn yet, by outline"""
    def __init__(f, s, P, hh, panels, n=None):
        f.s, f.hh, f.panels, f.P, f.raw, f.views = s, hh, panels, [V(p) for p in P], [], {}; f.n = (newell(f.P) if n is None else V(n)).normalized()
    def view(f, T):
        if T not in f.views: f.views[T] = View(f, T)
        return f.views[T]
class View:
    """a field seen along the third axis of T"""
    def __init__(g, f, T):
        from flight import bilinear
        A = Matrix(T); g.f = f; g.A = A; g.B = A.transposed(); g.n = A @ f.n; g.P = P = [A @ p for p in f.P]; g.c = c = sum(P, V())/len(P); g.ok = g.n.z > .3
        if not g.ok: return
        g.poly = plan(P).buffer(0); g.box = g.poly.bounds
        if len(P) == 4: b = bilinear([V((p.x, p.y, 0)) for p in P], 0, 0, 24, 24); g.z = lambda x, y: (lambda u, v: lerp(lerp(P[0].z, P[1].z, u), lerp(P[3].z, P[2].z, u), v))(*b(V((x, y, 0))))
        else: g.z = lambda x, y: c.z-(g.n.x*(x-c.x)+g.n.y*(y-c.y))/g.n.z
    def top(g, x, y): return g.z(x, y)+g.f.hh/g.n.z
    def lift(g, poly): return [g.B @ V((x, y, g.z(x, y))) for x, y in list(poly.simplify(.01).exterior.coords)[:-1]]
def pieces(p):
    p = p.buffer(0); return [q for q in (p.geoms if hasattr(p, 'geoms') else [p]) if q.geom_type == 'Polygon' and q.area > .05]
def slab(f, a, col, at):
    """one panel of any outline on a field, given by its foot in ship space: top and edges"""
    s = f.s
    if len(a) < 3: return
    if newell(a).dot(f.n) < 0: a = a[::-1]
    t = [p+f.n*f.hh for p in a]; c = Skin(col, at); u = (a[1]-a[0]).normalized(); v = f.n.cross(u); flat = Polygon([((p-a[0]).dot(u), (p-a[0]).dot(v)) for p in a])
    if flat.convex_hull.area-flat.area < .02: s.face(t, HULL, c)
    else:
        from mathutils.geometry import tessellate_polygon
        for tri in tessellate_polygon([[V((x, y, 0)) for x, y in list(flat.exterior.coords)[:-1]]]):
            q = [t[i] for i in tri]; s.face(q if newell(q).dot(f.n) > 0 else q[::-1], HULL, c)
    for i in range(len(a)): j = (i+1) % len(a); s.face([a[i], a[j], t[j], t[i]], HULL, shade(col, .7))
def drop(cut):
    """take faces out of sections: {section: set of face numbers}"""
    for s, gone in cut.items():
        keep = [i for i in range(len(s.f)) if i not in gone]; new = {j: k for k, j in enumerate(keep)}; s.f, s.m, s.c, s.s = ([a[i] for i in keep] for a in (s.f, s.m, s.c, s.s)); s.uvs = {new[i]: u for i, u in s.uvs.items() if i in new}
JOBS = []
HOLES = []                                   # (point on the skin, radius, sections, axes): round openings in the panels, where a mast stands on the skin itself
def whole(q):
    """texture of a panel from its corners: whole frame bays"""
    from flight import bilinear
    return bilinear(q, 0, 0, *(max(1, round((V(q[b])-V(q[a])).length/WEBF)) for a, b in ((0, 1), (0, 3))))
def stand(sec, walls, fields, fair=.8, axes=UP, out=0., bays=None, border=True):
    """walls: rings of four corners, bottom left, bottom right, top right, top left as seen from outside, one after the other round the block; bottom is where it stands. fields: the sections it stands on.
    border: False for a collar on the floor of a recess, with no panels to cut. fair: height of the fairing on the wall, 0 for none. out: how far outside the walls the border begins if there is no fairing. bays: panels across a wall of a given width"""
    JOBS.append((sec, [[sec.M @ V(p) for p in w] for w in walls], fields, fair, axes, out, bays or (lambda w: max(1, round(w/WEBF))), border))
def build():
    from flight import bilinear
    cut = {}; n_cut = n_border = n_scrap = 0; new = []
    for o, r, on, T in HOLES:
        n0 = n_cut; q = Matrix(T) @ V(o); ring = Polygon([(q.x+r*math.cos(math.pi*i/16), q.y+r*math.sin(math.pi*i/16)) for i in range(32)])
        for g in (f.view(T) for f in FIELDS if f.s in on and f.hh):
            if not g.ok or not g.poly.intersects(ring) or abs(g.z(q.x, q.y)-q.z) > 1: continue
            for x in list(g.f.panels):
                i0, i1, a, c = x; p = plan([g.A @ k for k in a]).buffer(0)
                if p.intersects(ring): cut.setdefault(g.f.s, set()).update(range(i0, i1)); g.f.panels.remove(x); n_cut += 1; g.f.raw += [(g.lift(k), c, whole(a)) for k in pieces(p.difference(ring))]
        assert n_cut > n0, 'no panels round this mast'
    for sec, walls, on, fair, T, out, bays, border in JOBS:
        A = Matrix(T); B = A.transposed(); walls = [[A @ p for p in w] for w in walls]; roof = min(p.z for w in walls for p in w[2:]); F = [g for g in (f.view(T) for f in FIELDS if f.s in on) if g.ok and g.c.z < roof-2]      # not the roof of the block itself
        def surf(x, y):
            z = [g.top(x, y) for g in F if g.box[0]-.02 <= x <= g.box[2]+.02 and g.box[1]-.02 <= y <= g.box[3]+.02 and g.poly.distance(Point(x, y)) < .02]; return max(z) if z else None
        ring = []; K = len(walls); nor = []
        for w in walls: e = (w[1]-w[0]+w[2]-w[3]); e.z = 0; e.normalize(); nor.append(V((e.y, -e.x, 0)))
        cen = sum((w[0] for w in walls), V())/K; nor = [n if n.dot((w[0]+w[1])/2-cen) > 0 else -n for n, w in zip(nor, walls)]
        for i, w in enumerate(walls):
            z0, z1 = max(w[0].z, w[1].z), min(w[2].z, w[3].z); L = lambda h: w[0].lerp(w[3], (h-w[0].z)/(w[3].z-w[0].z)); R = lambda h: w[1].lerp(w[2], (h-w[1].z)/(w[2].z-w[1].z)); zm = (z0+z1)/2
            n = bays((R(zm)-L(zm)).length); m = max(1, round((R(z0)-L(z0)).length/n/.4)); g = lambda t, h: L(h).lerp(R(h), t); nw = (w[1]-w[0]).cross(w[3]-w[0]).normalized(); nw = nw if nw.dot(nor[i]) > 0 else -nw
            flat_ = lambda a, b: not border and nor[a].dot(nor[b % K]) < .5; end = flat_(i, i+1)      # a collar is cut flat across a sharp corner: one more point at the end of the wall
            for k in range(n*m+end):
                t = k/n/m; h = z1; d = None
                while h > z0-6:              # down the wall to the first thing it meets
                    q = g(t, h); s_ = surf(q.x, q.y)
                    if s_ is not None and s_ >= h:
                        a, b = h, h+.5
                        for _ in range(12): c = (a+b)/2; q = g(t, c); s_ = surf(q.x, q.y); a, b = (c, b) if s_ is not None and s_ >= c else (a, c)
                        d = b; break
                    h -= .5
                if d is None: continue
                p = g(t, d); j = nor[i-1]; o = nor[i] if k or flat_(i-1, i) else (nor[i]+j)/max(.55, 1+nor[i].dot(j)); o = o if o.length < 1.5 else o*(1.5/o.length)      # corners sharper than a right angle are cut short
                ring.append(dict(p=p, o=o, u=i*1000+k/m, joint=k % m == 0 and k < n*m, wall=i, up=g(t, d+fair) if fair else p, nw=nw, floor=any(v.n.z > .95 and abs(v.top(p.x, p.y)-d) < .05 for v in F if v.box[0] <= p.x <= v.box[2] and v.box[1] <= p.y <= v.box[3] and v.poly.covers(Point(p.x, p.y)))))
        assert len(ring) > 8, 'the block does not stand on anything'; N = len(ring)
        at = lambda r, d: (r['p'].x+r['o'].x*d, r['p'].y+r['o'].y*d); d1 = fair*.6 if fair else out; d2 = d1+COURSE; J = [i for i, r in enumerate(ring) if r['joint']]
        zone = Polygon([at(r, d2+GAP) for r in ring]).buffer(0); zone = max(pieces(zone), key=lambda q: q.area); zone = Polygon(zone.exterior)
        # panels of the lower block: cut back to the border; scraps go with the panel next to them
        for g in F if border else ():
            f = g.f
            if not f.hh or not g.poly.intersects(zone): continue
            P = [[plan([g.A @ p for p in q]).buffer(0), i0, i1, q, c, None] for i0, i1, q, c in f.panels]+[[plan([g.A @ p for p in a]).buffer(0), None, None, a, c, at] for a, c, at in f.raw]; scraps = []; f.panels = []; f.raw = []
            for x in list(P):
                if not x[0].intersects(zone): continue
                if x[1] is not None: cut.setdefault(f.s, set()).update(range(x[1], x[2])); x[5] = whole(x[3])
                parts = pieces(x[0].difference(zone)); P.remove(x); n_cut += 1
                for q in parts: (scraps if q.area < 9 or q.buffer(-.75).is_empty else P).append([q, None, None, None, x[4], x[5]])
            for x in sorted(scraps, key=lambda x: -x[0].area):
                near = max(P, key=lambda y: x[0].buffer(.3).intersection(y[0]).area, default=None)
                if near is None or x[0].buffer(.3).intersection(near[0]).area < .3:
                    if x[0].area > .5: P.append(x)
                    continue
                u = pieces(unary_union([x[0].buffer(.12, join_style=2), near[0].buffer(.12, join_style=2)]).buffer(-.12, join_style=2).difference(zone)); n_scrap += 1
                if len(u) != 1: P.append(x); continue
                if near[1] is not None: cut.setdefault(f.s, set()).update(range(near[1], near[2])); near[5] = whole(near[3])
                near[0] = u[0]; near[1] = near[2] = near[3] = None
            for x in P:
                if x[1] is not None: f.panels.append((x[1], x[2], x[3], x[4]))
                else: f.raw.append((x[3] or g.lift(x[0]), x[4], x[5]))
        # border course: a panel from joint to joint, bent over every edge of the hull below it
        for a, b in zip(J, J[1:]+[J[0]+N]) if border else ():
            r = [ring[i % N] for i in range(a, b+1)]; q = Polygon([at(x, d1-.35) for x in r]+[at(x, d2) for x in r[::-1]]).buffer(0).buffer(-GAP, join_style=2); n_border += 1
            c4 = [V((*at(x, d), 0)) for x, d in ((r[0], d1), (r[-1], d1), (r[-1], d2), (r[0], d2))]; skin = bilinear(c4, 3, 3.2, 1, .6); sk = lambda p, skin=skin, A=A: (lambda q: skin(V((q.x, q.y, 0))))(A @ p)
            for g in F:
                if g.f.hh:
                    for k in pieces(q.intersection(g.poly)): new.append((g.f, g.lift(k), shade(OFF, .93), sk))
        if fair:                             # fairing: from the wall, hollow, down to the border
            keep = []; Z = lambda r: surf(*at(r, d1+.35))
            for r in ring: z = Z(r); r['lo'] = V((*at(r, d1+.35), (z if z is not None else r['p'].z)+.05)); r['hi'] = r['up']+r['nw']*.05; r['mid'] = (r['lo']+r['hi'])/2+(r['p']-(r['lo']+r['hi'])/2)*.3
            for i, r in enumerate(ring):     # leave out points that lie on a straight line
                if r['joint'] or not keep: keep.append(i); continue
                a, b = ring[keep[-1]], ring[(i+1) % N]; t = 1/(i+1-keep[-1])
                if max((a[k].lerp(b[k], t)-r[k]).length for k in ('lo', 'hi')) > .015: keep.append(i)
            sec.mat(M()); C = B @ (sum((r['p'] for r in ring), V())/N)
            def quad(q, away, col):          # wound so that it faces away from the block
                q = [B @ p for p in q]; q = q if newell(q).dot(B @ away) > 0 else q[::-1]; sec.face(q, HULL, col(q) if callable(col) else col)
            for a, b in zip(keep, keep[1:]+[keep[0]]):
                x, y = ring[a], ring[b]
                if not border and not (x['floor'] and y['floor']): continue      # a collar stops where the wall passes under a lip
                ju = [j for j in J if j <= a][-1]; jn = next((j for j in J if j > a), N); u0 = (a-ju)/(jn-ju); u1 = ((b if b > a else N)-ju)/(jn-ju); o = x['nw']; o = V((o.x, o.y, 0)).normalized(); Z_ = V((0, 0, 1))
                for k0, k1, v in (('lo', 'mid', .25), ('mid', 'hi', .5)): q0 = [B @ p for p in (x[k0], y[k0], y[k1], x[k1])]; quad([x[k0], y[k0], y[k1], x[k1]], o+Z_, Skin(OFF, bilinear(q0, 5+u0, 5+v, u1-u0, .25)))
                dn = V((0, 0, .3)); quad([x['lo']-dn, y['lo']-dn, y['lo'], x['lo']], o, shade(OFF, .7)); quad([x['hi'], y['hi'], y['hi']-y['nw']*.1, x['hi']-x['nw']*.1], Z_, shade(OFF, .7))
    for f in FIELDS: new += [(f, a, c, at) for a, c, at in f.raw]
    old = {f.s: f.s.M for f, *_ in new}; [s.mat(M()) for s in old]; drop(cut)
    for x in new: slab(*x)
    [s.mat(m) for s, m in old.items()]; print('PLAN feet', len(JOBS), 'panels cut back', n_cut, 'scraps joined to the next panel', n_scrap, 'border panels', n_border)
