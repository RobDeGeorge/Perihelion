"""Where one block of the ship stands on another. Nobody would run a wall into a field of panels and leave whatever shapes that cuts: the panels of the lower block stop
at a border course that runs parallel to the foot of the wall, with its joints in line with the joints of the wall, and a fairing covers the corner, as at the root of a wing.
flight.plate() records every shield panel in FIELDS; stand() cuts them back, puts scraps with the panel beside them, and builds border and fairing."""
import math
from kit import V, M, HULL, OFF, DARK, Skin, Sec, shade, lerp
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
WEBF = 4.8; GAP = .09; COURSE = 2.4          # m: web frames, half a joint, width of the border course
FIELDS = []                                  # one per plate: section, corners, height of the panels over them, panels [(first face, one past the last, corners, tint)]
def plan(P): return Polygon([(p[0], p[1]) for p in P])
class Field:
    def __init__(f, s, P, hh, panels, up):
        f.s, f.hh, f.panels, f.up = s, hh, panels, up; f.raw = []     # raw: panels that are not drawn yet, with an outline of their own
        f.P = P = [V((p.x, p.y, p.z*up)) for p in P]      # up = -1: seen from below, everything upside down
        n = V(); [n.__iadd__((P[i]-P[0]).cross(P[i+1]-P[0])) for i in range(1, len(P)-1)]; f.n = n.normalized(); f.n = f.n if f.n.z > 0 else -f.n
        c = sum(P, V())/len(P); f.c = c; f.poly = plan(P).buffer(0); f.box = f.poly.bounds
        if len(P) == 4:                      # twisted quads: height by the corners
            from flight import bilinear
            g = bilinear([V((p.x, p.y, 0)) for p in P], 0, 0, 24, 24); f.z = lambda x, y: (lambda u, v: lerp(lerp(P[0].z, P[1].z, u), lerp(P[3].z, P[2].z, u), v))(*g(V((x, y, 0))))
        else: f.z = lambda x, y: c.z-(f.n.x*(x-c.x)+f.n.y*(y-c.y))/f.n.z
    def top(f, x, y): return f.z(x, y)+f.hh/f.n.z
def pieces(p):
    p = p.buffer(0); return [q for q in (p.geoms if hasattr(p, 'geoms') else [p]) if q.geom_type == 'Polygon' and q.area > .05]
def slab(f, poly, col, at):
    """one panel of any outline on a field: top and edges"""
    s = f.s; poly = poly.simplify(.01); xy = list(poly.exterior.coords)[:-1]
    if len(xy) < 3: return
    if not poly.exterior.is_ccw: xy = xy[::-1]
    a = [V((x, y, f.z(x, y))) for x, y in xy]; t = [p+f.n*f.hh for p in a]; W = lambda q: [V((p.x, p.y, p.z*f.up)) for p in (q if f.up > 0 else q[::-1])]
    c = Skin(col, lambda q: at(V((q.x, q.y, 0))))
    if poly.convex_hull.area-poly.area < .02: s.face(W(t), HULL, c)
    else:
        from mathutils.geometry import tessellate_polygon
        for tri in tessellate_polygon([[V((x, y, 0)) for x, y in xy]]):
            q = [t[i] for i in tri]; s.face(W(q if (q[1]-q[0]).cross(q[2]-q[0]).z > 0 else q[::-1]), HULL, c)
    for i in range(len(a)): j = (i+1) % len(a); s.face(W([a[i], a[j], t[j], t[i]]), HULL, shade(col, .7))
def drop(cut):
    """take faces out of sections: {section: set of face numbers}"""
    for s, gone in cut.items():
        keep = [i for i in range(len(s.f)) if i not in gone]; new = {j: k for k, j in enumerate(keep)}; s.f, s.m, s.c, s.s = ([a[i] for i in keep] for a in (s.f, s.m, s.c, s.s)); s.uvs = {new[i]: u for i, u in s.uvs.items() if i in new}
JOBS = []
def stand(sec, walls, fields, fair=.8, up=1, out=0.):
    """walls: rings of four corners, bottom left, bottom right, top right, top left as seen from outside, one after the other round the block. fields: the sections it stands on.
    fair: height of the fairing on the wall, 0 for none. out: how far outside the walls the border begins if there is no fairing"""
    JOBS.append((sec, walls, fields, fair, up, out))
def build():
    from flight import bilinear
    cut = {}; new = []; n_cut = n_border = n_scrap = 0
    for sec, walls, on, fair, up, out in JOBS:
        walls = [[V((p[0], p[1], p[2]*up)) for p in w] for w in walls]; roof = min(p.z for w in walls for p in w[2:]); F = [f for f in FIELDS if f.s in on and f.up == up and f.n.z > .3 and f.c.z < roof-2]      # not the roof of the block itself
        def surf(x, y):
            z = [f.top(x, y) for f in F if f.box[0]-.02 <= x <= f.box[2]+.02 and f.box[1]-.02 <= y <= f.box[3]+.02 and f.poly.distance(Point(x, y)) < .02]; return max(z) if z else None
        ring = []; K = len(walls); nor = []
        for w in walls: e = (w[1]-w[0]+w[2]-w[3]); e.z = 0; e.normalize(); nor.append(V((e.y, -e.x, 0))*(1 if up > 0 else 1))
        cen = sum((w[0] for w in walls), V())/K; nor = [n if n.dot((w[0]+w[1])/2-cen) > 0 else -n for n, w in zip(nor, walls)]
        for i, w in enumerate(walls):
            z0, z1 = max(w[0].z, w[1].z), min(w[2].z, w[3].z); L = lambda h: w[0].lerp(w[3], (h-w[0].z)/(w[3].z-w[0].z)); R = lambda h: w[1].lerp(w[2], (h-w[1].z)/(w[2].z-w[1].z)); zm = (z0+z1)/2
            n = max(1, round((R(zm)-L(zm)).length/WEBF)); m = max(1, round((R(z0)-L(z0)).length/n/.4)); g = lambda t, h: L(h).lerp(R(h), t); nw = (w[1]-w[0]).cross(w[3]-w[0]).normalized(); nw = nw if nw.dot(nor[i]) > 0 else -nw
            for k in range(n*m):
                t = k/n/m; h = z1; d = None
                while h > z0-6:              # down the wall to the first thing it meets
                    q = g(t, h); s_ = surf(q.x, q.y)
                    if s_ is not None and s_ >= h:
                        a, b = h, h+.5
                        for _ in range(12): c = (a+b)/2; q = g(t, c); s_ = surf(q.x, q.y); a, b = (c, b) if s_ is not None and s_ >= c else (a, c)
                        d = b; break
                    h -= .5
                if d is None: continue
                p = g(t, d); j = nor[i-1]; o = nor[i] if k else (nor[i]+j)/(1+nor[i].dot(j)); ring.append(dict(p=p, o=o, u=i*1000+k/m, joint=k % m == 0, wall=i, up=g(t, d+fair) if fair else p, nw=nw))
        assert len(ring) > 8, 'the block does not stand on anything'; N = len(ring)
        at = lambda r, d: (r['p'].x+r['o'].x*d, r['p'].y+r['o'].y*d); d1 = fair*.6 if fair else out; d2 = d1+COURSE; J = [i for i, r in enumerate(ring) if r['joint']]
        zone = Polygon([at(r, d2+GAP) for r in ring]).buffer(0); zone = max(pieces(zone), key=lambda q: q.area); zone = Polygon(zone.exterior)
        # panels of the lower block: cut back to the border; scraps go with the panel next to them
        for f in F:
            if not f.poly.intersects(zone): continue
            P = [[plan(q).buffer(0), i0, i1, q, c, False] for i0, i1, q, c in f.panels]+[[p, 0, 0, q, c, True] for p, q, c in f.raw]; scraps = []; f.panels = []; f.raw = []
            for x in list(P):
                if not x[0].intersects(zone): continue
                cut.setdefault(f.s, set()).update(range(x[1], x[2])); parts = pieces(x[0].difference(zone)); P.remove(x); n_cut += 1
                for q in parts: (scraps if q.area < 9 or q.buffer(-.75).is_empty else P).append([q, None, None, x[3], x[4], True])
            for x in sorted(scraps, key=lambda x: -x[0].area):
                near = max(P, key=lambda y: x[0].buffer(.3).intersection(y[0]).area, default=None)
                if near is None or x[0].buffer(.3).intersection(near[0]).area < .3:
                    if x[0].area > .5: P.append(x)
                    continue
                u = pieces(unary_union([x[0].buffer(.12, join_style=2), near[0].buffer(.12, join_style=2)]).buffer(-.12, join_style=2).difference(zone)); n_scrap += 1
                if len(u) != 1: P.append(x); continue
                if near[1] is not None: cut.setdefault(f.s, set()).update(range(near[1], near[2]))
                near[0] = u[0]; near[1] = near[2] = None; near[5] = True
            for x in P:
                if x[5]: new.append((f, x[0], x[4], bilinear([V((p[0], p[1], 0)) for p in x[3]], 0, 0, *(max(1, round((V(x[3][b])-V(x[3][a])).length/WEBF)) for a, b in ((0, 1), (0, 3))))))
                else: f.panels.append((x[1], x[2], x[3], x[4]))
        # border course: a panel from joint to joint, bent over every edge of the hull below it
        for a, b in zip(J, J[1:]+[J[0]+N]):
            r = [ring[i % N] for i in range(a, b+1)]; q = Polygon([at(x, d1-.35) for x in r]+[at(x, d2) for x in r[::-1]]).buffer(0).buffer(-GAP, join_style=2); n_border += 1
            c4 = [V((*at(x, d), 0)) for x, d in ((r[0], d1), (r[-1], d1), (r[-1], d2), (r[0], d2))]; skin = bilinear(c4, 3, 3.2, 1, .6)
            for f in F:
                for k in pieces(q.intersection(f.poly)): new.append((f, k, shade(OFF, .93), skin))
        if fair:                             # fairing: from the wall, hollow, down to the border
            keep = []; Z = lambda r: surf(*at(r, d1+.35))
            for r in ring: z = Z(r); r['lo'] = V((*at(r, d1+.35), (z if z is not None else r['p'].z)+.05)); r['hi'] = r['up']+r['nw']*.05; r['mid'] = (r['lo']+r['hi'])/2+(r['p']-(r['lo']+r['hi'])/2)*.3
            for i, r in enumerate(ring):     # leave out points that lie on a straight line
                if r['joint'] or not keep: keep.append(i); continue
                a, b = ring[keep[-1]], ring[(i+1) % N]; t = 1/(i+1-keep[-1])
                if max((a[k].lerp(b[k], t)-r[k]).length for k in ('lo', 'hi')) > .015: keep.append(i)
            W = lambda q: [V((p.x, p.y, p.z*up)) for p in (q if up > 0 else q[::-1])]; sec.mat(M())
            for a, b in zip(keep, keep[1:]+[keep[0]]):
                x, y = ring[a], ring[b]; ju = [j for j in J if j <= a][-1]; jn = next((j for j in J if j > a), N); u0 = (a-ju)/(jn-ju); u1 = ((b if b > a else N)-ju)/(jn-ju)
                for k0, k1, v in (('lo', 'mid', .25), ('mid', 'hi', .5)): q = W([x[k0], y[k0], y[k1], x[k1]]); sec.face(q, HULL, Skin(OFF, bilinear(q if up > 0 else q[::-1], 5+u0, 5+v, u1-u0, .25)))
                dn = V((0, 0, .3)); sec.face(W([x['lo']-dn, y['lo']-dn, y['lo'], x['lo']]), HULL, shade(OFF, .7)); sec.face(W([x['hi'], y['hi'], y['hi']-y['nw']*.1, x['hi']-x['nw']*.1]), HULL, shade(OFF, .7))
    for f in FIELDS: new += [(f, p, c, bilinear([V((k[0], k[1], 0)) for k in q], 0, 0, 2, 2)) for p, q, c in f.raw]      # roofs with nothing on them
    old = {f.s: f.s.M for f, *_ in new}; [s.mat(M()) for s in old]; drop(cut)
    for f, q, c, at in new: slab(f, q, c, at)
    [s.mat(m) for s, m in old.items()]; print('PLAN feet', len(JOBS), 'panels cut back', n_cut, 'scraps joined to the next panel', n_scrap, 'border panels', n_border)
