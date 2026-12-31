"""Shared modelling kit: sections, boxes, cylinders, plating, clutter. Reads <texdir> <outdir> <lod> from argv."""
import sys, math, random, bpy, os
from mathutils import Vector as V, Matrix as M
TEX, OUT, LOD = sys.argv[1:4]; REN = sys.argv[4] if len(sys.argv) > 4 else None
HULLONLY = LOD == 'hull'; LOD = 2 if HULLONLY else int(LOD)
R = random.Random(42)
HULL, WIN, MECH, GLASS, DRIVE, STRIP, BAY, RED, WHITE, GREEN, IRISM, IRISE = range(12)
SCALE = {HULL: 128., WIN: 64., MECH: 48.}
# vertex-colour tints
OFF = (.70, .71, .70); PALE = (.88, .87, .83); GREY = (.42, .44, .46); DARK = (.20, .215, .23); RUST = (.62, .20, .055); OCH = (.70, .42, .10); GUN = (.5, .52, .55)
def lerp(a, b, t): return a+(b-a)*t
def shade(c, k): return tuple(max(0, min(1, x*k)) for x in c)

class Skin(tuple):
    """a tint that also knows where its face lies on the texture: at(point) -> (u, v). It stays with the face when the hull is cut back from the rooms"""
    def __new__(c, col, at): t = tuple.__new__(c, col); t.at = at; return t
class Sec:
    """one named node: triangle soup by quads/ngons with material, tint, smooth flag"""
    all = []
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.m = []; s.c = []; s.s = []; s.M = M(); s.flip = False; s.uvs = {}; Sec.all.append(s)
    def mat(s, m): s.M = m; s.flip = m.determinant() < 0; return s
    def face(s, pts, mat=HULL, col=OFF, smooth=False):
        b = len(s.v); s.v += [s.M @ V(p) for p in pts]; idx = list(range(b, b+len(pts)))
        s.f.append(idx[::-1] if s.flip else idx); s.m.append(mat); s.c.append(col); s.s.append(smooth)
    def shared(s, pts, faces, mat, col, smooth=True):
        b = len(s.v); s.v += [s.M @ V(p) for p in pts]
        for f in faces:
            f = [b+i for i in f]; s.f.append(f[::-1] if s.flip else f); s.m.append(mat); s.c.append(col); s.s.append(smooth)

def obox(s, o, a, b, n, ha, hb, h, mat, col, ch=0., bottom=False):
    """box standing on o along n; a x b is n, or a is turned round to make it so. ch = chamfer/taper of the top"""
    if V(a).cross(V(b)).dot(V(n)) < 0: a = -V(a)
    p = [o-a*ha-b*hb, o+a*ha-b*hb, o+a*ha+b*hb, o-a*ha+b*hb]; ta, tb = ha-ch, hb-ch; q0 = o+n*h
    q = [q0-a*ta-b*tb, q0+a*ta-b*tb, q0+a*ta+b*tb, q0-a*ta+b*tb]
    s.face(q, mat, col)
    for i in range(4): j = (i+1) % 4; s.face([p[i], p[j], q[j], q[i]], mat, shade(col, .92))
    if bottom: s.face(p[::-1], mat, col)
def box(s, c, d, mat=HULL, col=OFF, ch=0.):
    """axis box by centre and full size, with real chamfered vertical and horizontal edges when ch>0"""
    c = V(c); x, y, z = d[0]/2, d[1]/2, d[2]/2
    if ch <= 0 or LOD == 2:
        obox(s, c-V((0, 0, z)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), x, y, 2*z, mat, col, 0, True); return
    def ring(k, zz): return [c+V(p) for p in ((x-k, -y+ch, zz), (x-k, y-ch, zz), (x-ch, y-k, zz), (-x+ch, y-k, zz), (-x+k, y-ch, zz), (-x+k, -y+ch, zz), (-x+ch, -y+k, zz), (x-ch, -y+k, zz))]
    r = [ring(ch*.98, -z), ring(0, -z+ch), ring(0, z-ch), ring(ch*.98, z)]
    for a, b in zip(r, r[1:]):
        for i in range(8): j = (i+1) % 8; s.face([a[i], a[j], b[j], b[i]], mat, col)
    s.face(r[3], mat, col); s.face(r[0][::-1], mat, col)
def cyl(s, p, q, r0, r1=None, n=12, mat=MECH, col=GUN, cap=True, smooth=True):
    if LOD == 2 and max(r0, r1 or 0) < (4 if HULLONLY else .9): return
    p, q = V(p), V(q); r1 = r0 if r1 is None else r1; w = (q-p).normalized()
    u = w.orthogonal().normalized(); v = w.cross(u); n = max(4, n >> LOD) if n < 16 else max(8, n >> (LOD))
    ang = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)]
    a = [p+(u*x+v*y)*r0 for x, y in ang]; b = [q+(u*x+v*y)*r1 for x, y in ang]
    s.shared(a+b, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], mat, col, smooth)
    if cap: s.face(b, mat, col); s.face(a[::-1], mat, col)

def frame(p):
    """p = quad p00,p10,p11,p01 (CCW from outside) -> bilinear fn, a, b, n, la, lb"""
    P = [V(x) for x in p]; f = lambda u, v: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v)
    a = ((P[1]-P[0])+(P[2]-P[3]))/2; b = ((P[3]-P[0])+(P[2]-P[1]))/2; n = a.cross(b)
    return f, a, b, n, a.length, b.length
def split(u0, v0, u1, v1, la, lb, sz, out):
    w, h = (u1-u0)*la, (v1-v0)*lb
    if (w < sz and h < sz) or (max(w, h) < sz*2.2 and R.random() < .16): out.append((u0, v0, u1, v1)); return
    t = R.choice((.33, .5, .5, .66))
    if w*R.uniform(.7, 1.3) > h: m = lerp(u0, u1, t); split(u0, v0, m, v1, la, lb, sz, out); split(m, v0, u1, v1, la, lb, sz, out)
    else: m = lerp(v0, v1, t); split(u0, v0, u1, m, la, lb, sz, out); split(u0, m, u1, v1, la, lb, sz, out)

def plate(s, p, col=OFF, size=17, h=.9, gre=.10, base=DARK, mat=HULL, var=.10, paint=None):
    """armour-plated surface: dark substrate + raised chamfered plates + small greebles"""
    f, a, b, n, la, lb = frame(p)
    if n.length < 1e-6: return
    if LOD == 2 or min(la, lb) < 3: s.face(p, mat, paint(f(.5, .5), col) if paint else col); return
    n.normalize(); s.face(p, MECH, GREY); cells = []; split(0, 0, 1, 1, la, lb, size*(1.5 if LOD else 1), cells)
    for u0, v0, u1, v1 in cells:
        w, l = (u1-u0)*la, (v1-v0)*lb; c = col; g = .22; r = R.random()
        ctr = f((u0+u1)/2, (v0+v1)/2)
        if paint: c = paint(s.M @ ctr, c)
        k = R.uniform(1-var, 1+var); hh = h*R.choice((.5, .8, 1, 1.5)); m = mat
        if r < .06: continue                                    # missing plate shows machinery
        if r < .15 and mat == HULL: c = R.choice((GREY, shade(col, .62)))
        c = shade(c, k); du, dv = g/la, g/lb; ch = min(.45, w*.1, l*.1); cu, cv = ch/la, ch/lb
        q = [f(u0+du, v0+dv), f(u1-du, v0+dv), f(u1-du, v1-dv), f(u0+du, v1-dv)]
        t = [f(u0+du+cu, v0+dv+cv)+n*hh, f(u1-du-cu, v0+dv+cv)+n*hh, f(u1-du-cu, v1-dv-cv)+n*hh, f(u0+du+cu, v1-dv-cv)+n*hh]
        s.face(t, m, c)
        for i in range(4): j = (i+1) % 4; s.face([q[i], q[j], t[j], t[i]], m, shade(c, .85))
        if LOD == 0 and R.random() < gre*3 and not keepout(s, ctr): clutter(s, t, .010, 1.6, c)

def keepout(s, c):
    """no equipment where the hull lettering goes"""
    if s.name == 'CommandHull' and c.z < -30 and abs(c.x) < 54 and 168 < c.y < 266: return True      # room for the hangar ceiling
    return c.z > 5 and ((s.name == 'CommandHull' and 225 < c.y < 375 and abs(c.x) > 26) or (s.name == 'Engineering' and -440 < c.y < -340 and abs(c.x) > 70))
def clutter(s, p, dens, hmax, col=GREY, mat=HULL, smin=.8, smax=5):
    """scatter small equipment on a quad"""
    if LOD: return
    f, a, b, n, la, lb = frame(p)
    if min(la, lb) < 2*smin+1: return
    n.normalize(); a.normalize(); bb = n.cross(a)
    for _ in range(int(la*lb*dens+R.random())):
        sa, sb = R.uniform(smin, smax)/2, R.uniform(smin, smax)/2
        if R.random() < .3: sa *= 2.6; sb *= .5
        if sa*2 > la*.9 or sb*2 > lb*.9: continue
        u = R.uniform(sa/la, 1-sa/la); v = R.uniform(sb/lb, 1-sb/lb); o = f(u, v)-n*.1; hh = R.uniform(.3, 1)*hmax; k = R.uniform(.6, 1.1)
        if R.random() < .12: cyl(s, o, o+n*hh*1.1, min(sa, sb), None, 8, MECH, shade(GUN, k)); continue
        obox(s, o, a, bb, n, sa, sb, hh, mat if R.random() < .6 else MECH, shade(col, k), min(sa, sb)*.25)
        if R.random() < .35: obox(s, o+n*hh, a, bb, n, sa*.5, sb*.4, hh*.6, MECH, shade(GUN, k), .1)

def machinery(s, p, dens=.03, hmax=3., col=GUN):
    """recess full of pipes and equipment"""
    s.face(p, MECH, shade(col, .8)); clutter(s, p, dens, hmax, col, MECH, 1, 7)
    if LOD < 2:
        f, a, b, n, la, lb = frame(p); n.normalize()
        for i in range(max(1, int(lb/5))):
            v = R.uniform(.1, .9); r = R.uniform(.25, .7); cyl(s, f(.01, v)+n*r, f(.99, v)+n*r, r, None, 6, MECH, R.choice((GUN, GREY, RUST)), False)

def loft(s, st, kinds, col=OFF, size=17, paint=None, caps=(MECH, MECH), wall=None, rows=None):
    """st: [(y, half profile top->bottom [(x,z)..])]; kinds per half segment: P plate, M machinery, W = call wall(s, quad, side)"""
    k = len(st[0][1])
    for x_sign in (1, -1):
        old = s.M; s.mat(old @ M.Diagonal((x_sign, 1, 1, 1)))
        for (y0, a), (y1, b) in zip(st, st[1:]):
            for i in range(k-1):
                # starboard, top->bottom: reversed profile order keeps normals outward
                p = [(a[i+1][0], y0, a[i+1][1]), (b[i+1][0], y1, b[i+1][1]), (b[i][0], y1, b[i][1]), (a[i][0], y0, a[i][1])]
                kd = kinds[i]
                if kd == 'P': plate(s, p, col, size, paint=paint, **({'rows': rows[i]} if rows else {}))
                elif kd == 'M': machinery(s, p)
                elif kd == 'W': wall(s, p, x_sign)
                else: s.face(p, HULL, col)
        for (y, a), m, end in ((st[0], caps[0], 0), (st[-1], caps[1], 1)):
            if m is None: continue
            zc = (a[0][1]+a[-1][1])/2
            for i in range(k-1):
                t = [(0, y, zc), (a[i][0], y, a[i][1]), (a[i+1][0], y, a[i+1][1])]
                # +y end is CCW looking from +y towards -y
                s.face(t[::-1] if end == 0 else t, m, GUN)
        s.mat(old)

def wedge_prof(w, t, b, rec=7, slot=4.5):
    """command hull section: flat back, armoured shoulder, recessed equator trench, keel. The trench is DIG deeper below, so that the escape pods of the lower deck clear its floor"""
    return [(0, t), (.34*w, t), (.72*w, .62*t), (w, slot), (w-rec, slot*.8), (w-rec, -slot*.8-DIG), (w, -slot-DIG), (.74*w, -.55*b), (.36*w, -b), (0, -b)]
WK = 'PPPFWFPPP'; DIG = .6


def drop_slivers(bm, least=.002, long=None):
    """remove triangles too thin to have a tangent (left over from cutting and triangulating); none is wider than `least`, m. long: (length, width) of the long strips a cut leaves beside a joint, which go too"""
    import bmesh
    uv = bm.loops.layers.uv.active; bad = []
    for f in bm.faces:
        L = max(e.calc_length() for e in f.edges); a, b, c = (l[uv].uv for l in f.loops)
        if f.calc_area() < L*least/2 or (long and L > long[0] and f.calc_area() < L*long[1]/2): bad.append(f)
        elif abs((b-a).cross(c-a)) < 1e-9:       # a real face whose texture coordinates collapsed: give it valid ones
            for l, q in zip(f.loops, ((0, 0), (.1, 0), (0, .1))): l[uv].uv = a+type(a)(q)
    bmesh.ops.delete(bm, geom=bad, context='FACES')
