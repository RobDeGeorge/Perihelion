"""The outside of the ship, built the way flight hardware is: everything has a job and a size that follows from it. Import before `from kit import *`: it replaces kit's random armour plates and clutter for the hull build only.
Sources of the numbers: radiator banks from cad/mech_plant.py (sheet M-224), panel pitch from the web frames in cad/basis.py, waste heat of the generators from cad/elec_model.py.
check_outside.py measures the result."""
import math, kit, feet
from kit import V, M, HULL, MECH, GLASS, WHITE, OFF, PALE, GREY, DARK, GUN, Skin, Sec, lerp, shade, frame, box, cyl, obox, LOD
WEBF = 4.8                                   # m, web frames of the hull (basis.WEB): every shield panel ends on one, because that is where its standoffs are bolted
PANEL = 2*WEBF*(2 if LOD else 1)
RAD, METAL = 17, 18                          # materials: radiator coating, bare engine metal (vertex coloured)
WHITE_PAINT = (.86, .87, .87); BLACK = (.06, .06, .065); NICKEL = (.46, .44, .41); BELL = (.30, .27, .25)
CHECK = (0, 0, 0)                            # stands for `black and white checks`, plate() picks
kit.SCALE[HULL] = 24*WEBF                    # the `skin` texture holds 24 x 24 frame bays

# ------------------------------------------------------------------ SKIN
def bilinear(P, u0, v0, nu, nv):
    """texture place of a point on the quad P: its corners fall on whole frame bays, so the lines meet the joints whatever the shape of the panel"""
    P = [V(p) for p in P]; f = lambda u, v: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v)
    ends = [((u0+u*nu)/24, (v0+v*nv)/24) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
    def at(q):
        for p, e in zip(P, ends):
            if (q-p).length_squared < 1e-8: return e
        u = v = .5
        for _ in range(8):
            r = q-f(u, v); a = f(u+.5, v)-f(u-.5, v); b = f(u, v+.5)-f(u, v-.5); aa, bb, ab = a.dot(a), b.dot(b), a.dot(b); d = max(1e-12, aa*bb-ab*ab); u += (r.dot(a)*bb-r.dot(b)*ab)/d; v += (r.dot(b)*aa-r.dot(a)*ab)/d
        return (u0+u*nu)/24, (v0+v*nv)/24
    return at
def fit(x): return (0, max(1, round(x/WEBF))) if x > .75*WEBF else (.15+.7*(.5-min(.5, x/WEBF/1.4)), 2*.7*min(.5, x/WEBF/1.4))      # first bay and number of bays along a side of a part. A part shorter than a bay is one piece: it lies inside a bay, clear of the lines
def tag(pts, col, k=24):
    """the skin of a part: whole panels from edge to edge, so that lines end at corners and meet the lines of the next side"""
    P = [V(p) for p in pts]
    if len(P) == 4: (u, nu), (v, nv) = fit(max((P[1]-P[0]).length, (P[2]-P[3]).length)), fit(max((P[3]-P[0]).length, (P[2]-P[1]).length)); g = bilinear(P, u, v, nu, nv)
    else:
        c = sum(P, V())/len(P)
        if max((p-c).length for p in P) > .5*WEBF: return Skin(col, None) if k == 24 else Skin(col, flat(P, k))      # big plates of other shapes: the frames of the ship (build_ship.py)
        n = (P[1]-P[0]).cross(P[2]-P[0]); a = n.orthogonal().normalized(); b = n.normalized().cross(a); g = lambda q: ((.5+(q-c).dot(a)/WEBF*.6)/24, (.5+(q-c).dot(b)/WEBF*.6)/24)
    return Skin(col, g if k == 24 else lambda q: tuple(x*24/k for x in g(q)))
def flat(P, k):
    n = (P[1]-P[0]).cross(P[2]-P[0]).normalized(); u = V((0, 1, 0)) if abs(n.z) > .93 else V((0, 0, 1)).cross(n).normalized(); w = n.cross(u); return lambda q: (q.dot(u)/WEBF/k, q.dot(w)/WEBF/k)
GRID = 8                                     # the `bulkhead` texture holds 8 x 8 frame bays
_face, _shared, _cyl = Sec.face, Sec.shared, cyl
def face(s, pts, mat=HULL, col=OFF, smooth=False):
    if mat in (HULL, MECH) and not isinstance(col, Skin) and len(pts) > 2: col = tag([s.M @ V(p) for p in pts], col, 24 if mat == HULL else GRID)
    _face(s, pts, mat, col, smooth)
def shared(s, pts, faces, mat, col, smooth=True):
    i = len(s.f); _shared(s, pts, faces, mat, col, smooth)
    if mat in (HULL, MECH): s.c[i:] = [Skin(col, bilinear([s.v[j] for j in f], .4, .4, .2, .2) if len(f) == 4 else (lambda q: (.5/24, .5/24))) for f in s.f[i:]]
def cyl(s, p, q, r0, r1=None, n=12, mat=MECH, col=GUN, cap=True, smooth=True):
    """kit's cylinder with whole panels round it and along it; pipes and struts under 1.5 m radius are one piece"""
    i = len(s.f); _cyl(s, p, q, r0, r1, n, mat, col, cap, smooth); p, q = s.M @ V(p), s.M @ V(q); r = max(r0, r1 or 0); k = 24 if mat == HULL else GRID
    if mat not in (HULL, MECH) or r < 1.5 or len(s.f) == i: return
    w = q-p; L = w.length; w.normalize(); a = w.orthogonal().normalized(); b = w.cross(a); nb = max(4, round(2*math.pi*r/WEBF)); v0, nv = fit(L)
    ang = lambda x: math.atan2((x-p).dot(b), (x-p).dot(a))/2/math.pi
    for j in range(i, len(s.f)-(2 if cap else 0)):
        c = ang(sum((s.v[m] for m in s.f[j]), V())/len(s.f[j])); s.c[j] = Skin(col, lambda x, c=c: ((c+(ang(x)-c+.5) % 1-.5)*nb/k, (v0+(x-p).dot(w)/L*nv)/k))
Sec.face, Sec.shared, kit.cyl = face, shared, cyl
def loft(s, st, kinds, *a, **k):
    """kit's loft, but a strip of the hull has the same number of panel rows from end to end: the joints run on through every bend and the panels taper with the hull, as stringers do"""
    P = lambda j, i: V((st[j][1][i][0], 0, st[j][1][i][1])); rows = [max(1, round(max((P(j, i+1)-P(j, i)).length for j in range(len(st)))/PANEL)) for i in range(len(kinds))]
    _loft(s, st, kinds, *a, rows=rows, **k)
    for (y0, p), (y1, q) in zip(st, st[1:]):                                              # the bare lips beside a trough: something may stand on them
        for i, kd in enumerate(kinds):
            for sx in (1, -1) if kd == 'F' else ():
                w = [V((sx*x, y, z)) for x, y, z in ((p[i+1][0], y0, p[i+1][1]), (q[i+1][0], y1, q[i+1][1]), (q[i][0], y1, q[i][1]), (p[i][0], y0, p[i][1]))]; n = (w[1]-w[0]).cross(w[3]-w[0])*sx; feet.FIELDS.append(feet.Field(s, [s.M @ k for k in w], 0, [], outward(s, n)))
_loft = kit.loft; _count = [0]
def cuts(p, q):
    """where a run from p to q is divided: on the web frames if it goes along the ship, else into equal parts"""
    d = q-p; L = d.length
    if abs(d.y) > .8*L:
        lo, hi = sorted((p.y, q.y)); t = [(k*PANEL-p.y)/d.y for k in range(math.ceil(lo/PANEL-1e-6), math.floor(hi/PANEL+1e-6)+1)]
        return [0.]+sorted(k for k in t if 3.2/L < k < 1-3.2/L)+[1.]
    n = max(1, round(L/PANEL)); return [i/n for i in range(n+1)]
def outward(s, n): return (s.M.to_3x3().inverted().transposed() @ n)
def plate(s, p, col=OFF, size=17, h=.9, gre=0, base=DARK, mat=HULL, var=0, paint=None, rows=None):
    """debris shield: thin panels on standoffs over the pressure hull, all alike, with a gap at every frame"""
    f, a, b, n, la, lb = frame(p)
    if n.length < 1e-6: return
    if LOD == 2 or min(la, lb) < 1.5: c = paint(s.M @ f(.5, .5), col) if paint else col; s.face(p, mat, col if c is CHECK else c); return
    n.normalize(); s.face(p, HULL, DARK); P = [V(x) for x in p]; U = cuts((P[0]+P[3])/2, (P[1]+P[2])/2); W = cuts((P[0]+P[1])/2, (P[3]+P[2])/2); W = W if rows is None else [i/rows for i in range(rows+1)]; hh = min(h, .6); g = .09; done = []
    for u0, u1 in zip(U, U[1:]):
        for iv, (v0, v1) in enumerate(zip(W, W[1:])):
            du, dv = min(g/la, (u1-u0)*.2), min(g/lb, (v1-v0)*.2); c = paint(s.M @ f((u0+u1)/2, (v0+v1)/2), col) if paint else col
            if c is CHECK: c = BLACK if (iv+int((s.M @ f((u0+u1)/2, .5)).y//PANEL)) % 2 else WHITE_PAINT
            q = [f(u0+du, v0+dv), f(u1-du, v0+dv), f(u1-du, v1-dv), f(u0+du, v1-dv)]; t = [k+n*hh for k in q]; _count[0] += 7; i0 = len(s.f); bays = lambda x: max(1, round(x/WEBF)); s.face(t, mat, Skin(c, bilinear([s.M @ k for k in t], _count[0] % 24, _count[0]//24 % 24, bays((u1-u0)*la), bays((v1-v0)*lb))) if mat == HULL else c)
            for i in range(4): j = (i+1) % 4; s.face([q[i], q[j], t[j], t[i]], mat, shade(c, .7))
            done.append((i0, len(s.f), [s.M @ k for k in q], c))
    if mat == HULL: feet.FIELDS.append(feet.Field(s, [s.M @ k for k in P], hh, done, outward(s, n)))
def roof(s, B, col):
    """flat roof: panels on the web frames, cut to the outline of the roof, clear of the parapet"""
    if LOD: return
    z = B[0][2]; edge = feet.plan(B).buffer(-1.3, join_style=2); x0, y0, x1, y1 = edge.bounds; f = feet.Field(s, [V((x, y, z)) for x, y in list(edge.exterior.coords)[:-1]], .5, [], (0, 0, 1)); feet.FIELDS.append(f); a = 2*WEBF; s_ = []
    for i in range(math.floor(x0/a), math.ceil(x1/a)):
        for j in range(math.floor(y0/a), math.ceil(y1/a)):
            q = [V((i*a+.09, j*a+.09, z)), V((i*a+a-.09, j*a+.09, z)), V((i*a+a-.09, j*a+a-.09, z)), V((i*a+.09, j*a+a-.09, z))]
            for p in feet.pieces(feet.plan(q).intersection(edge)): s_.append((p, q))
    f.raw = [([V((x, y, z)) for x, y in list(p.exterior.coords)[:-1]], col, bilinear(q, 0, 0, 2, 2)) for p, q in s_]
def clutter(*a, **k): return
def machinery(s, p, dens=0, hmax=0, col=GUN):
    """service trough: straight runs of pipe and cable tray, clamped at every second web frame, open for repair from outside"""
    s.face(p, HULL, GREY); f, a, b, n, la, lb = frame(p)
    if n.length > 1e-6: feet.FIELDS.append(feet.Field(s, [s.M @ V(k) for k in p], 0, [], outward(s, n)))
    if LOD: return
    n.normalize(); k = max(1, min(4, int(lb/2.4)))
    if min(la, lb) < 1.5: return
    along = la >= lb; g = f if along else (lambda u, v: f(v, u))
    k = max(1, min(4, int(min(la, lb)/2.4)))
    for i in range(k): v = (i+.5)/k; r = (.45, .3)[i % 2]; cyl(s, g(.01, v)+n*(r+.15), g(.99, v)+n*(r+.15), r, None, 8, METAL, WHITE_PAINT if i % 2 else NICKEL, False)
    U = cuts(g(0, .5), g(1, .5))
    for u in U[1:-1]: c = g(u, .5); d = (g(1, .5)-g(0, .5)).normalized(); obox(s, c, d, n.cross(d), n, .2, min(la, lb)*.42, 1.15, HULL, GREY)
kit.plate, kit.clutter, kit.machinery, kit.loft = plate, clutter, machinery, loft
def marks(*rows):
    """two rows of black and white checks round the hull, for cameras and approaching craft to measure distance and roll by, as on Saturn V. rows: y of the aft edge, a multiple of 9.6"""
    return lambda p, c: CHECK if any(y <= p.y < y+4*WEBF for y in rows) else c

# ------------------------------------------------------------------ RADIATORS
BANK_Z = 35.72                               # surface, from mech_sheets.bank_levels: 1.5 m clear of spine and cargo
BANKS = (('F', 134., -1, 18., 45.), ('A', -176., 1, 7., 63.))      # loop, first edge, direction, panel length, half width; 12 panels each, top and bottom. The aft one is 18 m wider on each side (sheet M-256): it also cools the tank machines and the generators
def spine_radiators(s, frames):
    """hotel heat, 42 degC ammonia: two banks that face opposite ways, so the sun can only ever be on one. White: gives off heat, takes in little sun"""
    for sz in (1, -1):
        for k, y, d, L, W in BANKS:
            aft = k == 'A' and LOD < 2; e = [-W, -31.5, 0., 31.5, W] if aft else [-45+10*j for j in range(10)] if LOD < 2 else [-W, W]; gx, gy = (.04, 0.) if aft else (.5, .5) if LOD < 2 else (0, 0)      # aft: strips right across, four panels long (cad/equipment/rad_outside.py)
            for i in range(12):
                a = y+d*i*(L+(.275 if k == 'A' else .3)); y0, y1 = sorted((a, a+d*L))
                for x0, x1 in zip(e, e[1:]): box(s, ((x0+x1)/2, (y0+y1)/2, sz*(BANK_Z-.12)), (x1-x0-gx, L-gy, .24), RAD, WHITE_PAINT)
                if aft and not LOD:
                    for x in e[1:-1]: box(s, (x, (y0+y1)/2, sz*(BANK_Z+.01)), (.3, L-.1, .05), HULL, GREY)      # cover plates over the joints
        if LOD == 2: continue
        for x in (-44, -15, 15, 44): box(s, (x, -21, sz*(BANK_Z-.72)), (.7, 310, .9), HULL, GREY)                      # rails the panels slide on
        for sx in (1, -1):
            for k in (0, 1): cyl(s, (sx*(45.7+k*.8), -86, sz*(BANK_Z-.3)), (sx*(45.7+k*.8), 134, sz*(BANK_Z-.3)), .31, None, 8, METAL, (WHITE_PAINT, NICKEL)[k], True)      # flow and return headers of the forward bank
            box(s, (sx*59, -124.5, sz*35), (.7, 103, .9), HULL, GREY)      # rail under the wide strips (RR1, sheet S-163)
        for yf in frames:                    # carried by the ring frames, in the gaps between the containers
            box(s, (0, yf, sz*34.1), (120 if yf < -70 else 90, 1.2, 1.1), HULL, GREY)      # RB2 where the bank is wide
            for sx in (1, -1): cyl(s, (sx*31, yf, sz*19), (sx*43, yf, sz*33.7), .5, None, 8, HULL, GREY); cyl(s, (sx*15, yf, sz*32.5), (sx*15, yf, sz*34), .6, None, 8, HULL, GREY)
def slab(s, q, up, h, mat, col, back=True):
    """flat plate: q = outer face, up = the way it looks, h = thickness"""
    q = [V(p) for p in q]; q = q if (q[1]-q[0]).cross(q[2]-q[0]).dot(up) > 0 else q[::-1]; b = [p-up*h for p in q]; s.face(q, mat, col); n = len(q)
    if back: s.face(b[::-1], mat, col)
    for i in range(n): j = (i+1) % n; s.face([b[i], b[j], q[j], q[i]], mat, shade(col, .85))
AMMONIA = ((WHITE_PAINT, 34., -184.6, 35., 31., 30.), (NICKEL, 35., -183.4, 37., 32., 29.))      # flow and return of the aft bank and the belly panels (M-261, cad/equipment/loops_holders.csv): colour, x of the riser, y of the branches, z of the way over the spine, x of the bank header, x of the belly header
def ammonia_pipes(s):
    """from side to side over the spine, down in front of the engine block, a header under each half of the two banks and one behind the belly panels. Below y -203 the panels hide them"""
    if LOD: return
    for c, x, yb, zt, xh, xb in AMMONIA:
        P = lambda *p: V((sx*p[0], *p[1:])); y = -184.6; r = .1865; zb = -43.79; run = lambda *q: [cyl(s, a, b, r, None, 8, METAL, c, True) for a, b in zip(q, q[1:]) if (b-a).length > .01]
        for sx in (1, -1):
            run(P(0, y, zt), P(x, y, zt), P(x, y, zb), P(x, yb, zb), P(xb, yb, zb), P(xb, -203., zb))
            for z in (35., -35.): run(P(x, y, z), P(x, yb, z), P(xh, yb, z), P(xh, -89.2, z)) if yb != y else run(P(x, y, z), P(xh, y, z), P(xh, -89.2, z))
FIELD = dict(x0=14., x1=45., y=(-264., -259.2, -249.6, -240., -230., -220., -210., -200.), z=(-54.17, -53.82, -53.05, -50.18, -47.19, -45.15, -45.15, -45.15))      # sheet M-256: hotel heat again, flat under the belly in front of the oxygen tanks. z = outer face, from cad/equipment/rad_outside_belly.csv: .5 m clear of the hull panels, more ahead of y -220, where the oxygen line of the fuel cells runs behind them (z -44.8)
def low(rows, y):
    """rows: (y, height) along a line of the hull, straight between them"""
    for (a, p), (b, q) in zip(rows, rows[1:]):
        if a <= y <= b: return lerp(p, q, (y-a)/(b-a))
    return 1e9
def belly_radiators(s, es):
    """the joints follow the panels of the hull above, so that the black and white checks run on across them"""
    field_z = lambda y: low(list(zip(FIELD['y'], FIELD['z'])), y); Y = FIELD['y'] if LOD < 2 else FIELD['y'][::3]+FIELD['y'][-1:]; X0, X1 = FIELD['x0'], FIELD['x1']; g = .12; wid = lambda y: .1*low([(a, 2*p[-2][0]) for a, p in es], min(y, -240.))
    for sx in (1, -1):
        for ya, yb in zip(Y, Y[1:]):
            za, zb = field_z(ya), field_z(yb); up = V((0, zb-za, -(yb-ya))).normalized(); X = lambda k, y: {1: X0, 5: X1}.get(k, wid(y)*k); K = range(1, 5) if LOD < 2 else (0,)
            for k in K:
                a0, a1, b0, b1 = (X(k, ya), X(k+1, ya), X(k, yb), X(k+1, yb)) if LOD < 2 else (X0, X1, X0, X1)
                slab(s, [(sx*(a0+g), ya+g, za), (sx*(a1-g), ya+g, za), (sx*(b1-g), yb-g, zb), (sx*(b0+g), yb-g, zb)], up, .24, RAD, BLACK if marks(-259.2)(V((0, (ya+yb)/2, 0)), 0) is CHECK and LOD < 2 and (k+int((ya+yb)/2//9.6)) % 2 else WHITE_PAINT)
            if LOD: continue
            d = V((0, yb-ya, zb-za)); obox(s, V((sx*29.5, (ya+yb)/2, (za+zb)/2)), V((1, 0, 0)), d.normalized(), up, .03, d.length/2-g-.02, .012, HULL, GREY)      # the joint in the middle of each strip
            for x in (16, 29.5, 43): obox(s, V((sx*x, (ya+yb)/2, (za+zb)/2))-up*.24, V((1, 0, 0)), V((0, yb-ya, zb-za)).normalized(), -up, .25, (yb-ya)/2, .35, HULL, GREY)      # rails
        for y in Y[1:-1] if not LOD else ():
            for x in (16, 29.5, 43): cyl(s, (sx*x, y, field_z(y)+.3), (sx*x, y, field_z(y)+4.), .084, None, 6, HULL, GREY, False)      # posts RP1
CHANNEL = dict(y0=-384.1, y1=-380.7, foot=-387.8, h=1.2, x=37.2)      # sheet M-259: four sodium pipes a side from the shoulder of the hull over the reactor housing to the pumps of the radiator
def sodium_channel(s, wall, es):
    """a lid of hull plates over the pipes, bolted down along both edges; wider on the shoulder, where the pipes come up. wall(y, z): x of the side of the housing"""
    c = CHANNEL; h, r = c['h'], .15 if not LOD else 0.; zs = low([(a, p[0][1]) for a, p in es], c['y0']); zr = 84.
    for sx in (1, -1):
        def run(y, x):                       # foot and lid of one edge: x = where it begins on the shoulder
            xa, xb = wall(y, zs), wall(y, zr); w = V((zr-zs, 0, xa-xb)).normalized(); o = lambda k: [V((sx*p, y, z)) for p, z in ((x, zs+k), (xa+(k/w.x-(xa-xb)*k/(zr-zs) if k else 0), zs+k), (xb+(k/w.x-(xa-xb)*k/(zr-zs) if k else 0), zr+k), (3.5, zr+k))]; return o
        def f(q, out):      # out: about where the plate looks
            n = (q[1]-q[0]).cross(q[2]-q[0]); s.face(q if n.dot(out) > 0 else q[::-1], HULL, OFF)
        y0, y1 = c['y0'], c['y1']; A, B = run(y0, c['x']), run(y1, c['x']); lines = [A(0), A(h-r), [p+V((0, r, 0)) for p in A(h)], [p-V((0, r, 0)) for p in B(h)], B(h-r), B(0)]
        for j, (l, m) in enumerate(zip(lines, lines[1:])):
            if (l[1]-m[1]).length > .01: [f([m[i+1], m[i], l[i], l[i+1]], V(((0, sx, 0)[i], 0, (1, 0, 1)[i]))*(j not in (0, 4))+V((0, (-3, -.5, 0, .5, 3)[j], 0))) for i in range(3)]
        end = V((sx, 0, 0)); up_ = V((0, 0, 1)); aft = V((0, -1, 0)); f([l[0] for l in lines], end)
        yf = c['foot']; xw = wall(yf, zs)-.3; T = lambda x, y, z: V((sx*x, y, z)); X = c['x']      # the wide part of the foot
        f([T(X, yf+r, zs+h), T(X, y0, zs+h), T(xw, y0, zs+h), T(xw, yf+r, zs+h)], up_); r and f([T(X, yf, zs+h-r), T(X, yf+r, zs+h), T(xw, yf+r, zs+h), T(xw, yf, zs+h-r)], up_+aft); f([T(X, yf, zs), T(X, yf, zs+h-r), T(xw, yf, zs+h-r), T(xw, yf, zs)], aft); f([T(X, y0, zs), T(X, y0, zs+h), T(X, yf+r, zs+h), T(X, yf, zs+h-r)], end)
        if LOD: continue
        for i in (1, 2):                     # joints of the lids, about every 3 m, the seam along the middle where the two halves meet, and the bolted edges
            p0, p1 = (lines[2][i]+lines[3][i])/2, (lines[2][i+1]+lines[3][i+1])/2; d = p1-p0; n = max(1, round(d.length/3)); u = d.normalized(); up = V((0, 1, 0)).cross(u); up = up if up.dot(V((sx, 0, 1))) > 0 else -up
            for k in range(1, n): obox(s, p0+d*k/n, u, V((0, 1, 0)), up, .08, 1.56, .04, HULL, GREY)
            obox(s, (p0+p1)/2, u, V((0, 1, 0)), up, d.length/2-.1, .06, .05, HULL, GREY)
            for l, k in ((lines[0], -1), (lines[5], 1)): q0, q1 = [l[j]+up*(.62 if i == 2 else 0.) for j in (i, i+1)]; obox(s, (q0+q1)/2+V((0, k*.17, 0)), u, V((0, 1, 0)), up, d.length/2-.7, .17, .07, HULL, GREY)
        for y0_, y1_, x0, x1 in ((yf-.34, yf, xw+1.4, X+.34), (y1, y1+.34, xw+1.4, X+.34), (yf, y1, X, X+.34)): obox(s, T((x0+x1)/2, (y0_+y1_)/2, zs+.6), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), (x1-x0)/2, (y1_-y0_)/2, .07, HULL, GREY)
        for x in (35., 36.): cyl(s, (sx*x, -388.4, zs+.6), (sx*x, -388.4, 64.65), .215, None, 12, METAL, NICKEL, True); cyl(s, (sx*x, -388.4, zs+.6), (sx*x, -388.4, zs+.7), .33, None, 12, HULL, GREY)      # outlets of the argon that fills the channel
RELIEF = dict(round_=[(sx*47., y) for sx in (1, -1) for y in (-376., -312.)], square=[(sx*42., y) for sx in (1, -1) for y in (-375., -312.)])      # relief of the coolant cistern (S-162) and of the reactor hall (M-252)
MARK = (.80, .36, .06)
def relief(s, es):
    """covers that a fault pushes open, shut in normal times: flush in the belly, a seam round them and an orange mark so that nobody parks a craft there"""
    if LOD: return
    b = [(a, p[-1][1]) for a, p in es]
    for kind, places in RELIEF.items():
        for x, y in places:
            z = low(b, y); dz = (low(b, y+.5)-low(b, y-.5)); n = V((0, dz, -1)).normalized(); o = V((x, y, z))+n*(.6/-n.z); u, v = V((1, 0, 0)), V((0, 1, dz)).normalized()
            ring = lambda r: [o+(u*math.cos(math.pi*(i+.5)/10)+v*math.sin(math.pi*(i+.5)/10))*r for i in range(20)] if kind == 'round_' else [o+u*a*r+v*c*r for a, c in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            R = .65 if kind == 'round_' else .95
            for r, h, c in ((R+.16, .015, MARK), (R+.08, .03, DARK)): slab(s, [p+n*h for p in ring(r)], n, h, HULL, c, False)
            if kind == 'round_':             # six petals that stay fixed at the rim
                for i in range(6): e = [(u*math.cos(math.pi/3*(i+k/3))+v*math.sin(math.pi/3*(i+k/3)))*R for k in range(4)]; m = (e[0]+e[3]).normalized()*.03; slab(s, [o+n*.06+m+q*.96 for q in [V()]+e], n, .03, HULL, WHITE_PAINT, False)
            else:
                for k in (-1, 1): slab(s, [o+u*a*.93+v*(k*.485+c*.465)+n*.06 for a, c in ((1, 1), (-1, 1), (-1, -1), (1, -1))], n, .03, HULL, WHITE_PAINT, False)
SHIELD = dict(lines=((76., 152.4, 16.), (66., 163., 1.2)), y1=300., w=.6, h=.5)      # sheet P-237: hydrogen and oxygen of the fuel cells, x, y where the line crosses over, x where it leaves the spine
def fuel_shield(s, under, breaks):
    """half pipe against stones over lines that run outside, .35 m from the hull. under(x, y): height of the panels of the bow over it. breaks(y): x of its bends"""
    if LOD: return
    c = SHIELD; a, b, h = c['w']/2, c['w']/3, c['h']
    for sx in (1, -1):
        for x, y0, x0 in c['lines']:
            way = [(k, y0) for k in sorted({x0, *(q for q in breaks(y0) if x0+1 < q < x-1)})]+[(x, y0)]; Q = []; y = y0
            while y < c['y1']:               # the longest straight piece that stays within 5 cm of the hull
                e = next(e for e in [min(c['y1'], y+k*1.2) for k in range(40, 0, -1)] if e-y <= 1.2 or all(abs(under(x, lerp(y, e, k/12))-lerp(under(x, y), under(x, e), k/12)) < .05 for k in range(1, 12))); way.append((x, e)); y = e
            for i, (px, py) in enumerate(way):
                p = V((px, py, under(px, py)+.02)); u = V((1, 0, 0)) if py > y0 else V((0, -1, 0)); u = (V((1, -1, 0)) if (px, py) == (x, y0) else u); Q.append([V((sx*(p+u*k).x, (p+u*k).y, p.z-z)) for k, z in ((-a, 0), (-b, h), (b, h), (a, 0))])
            for q, r in zip(Q, Q[1:]):
                for i in range(3): f = [q[i], q[i+1], r[i+1], r[i]]; s.face(f if sx < 0 else f[::-1], HULL, WHITE_PAINT)
            for q, d in ((Q[0], V((-sx, 0, 0))), (Q[-1], V((0, 1, 0)))): s.face(q if (q[1]-q[0]).cross(q[2]-q[0]).dot(d) > 0 else q[::-1], HULL, GREY)
COVERS = (      # sheets P-244, P-245 (cad/schedules/P_thruster_shows.csv): the pieces of the thruster lines that lie outside, starboard; the rest runs behind the panels. width, height, middle of the line
    (0.35, 0.25, (
        ((12.5, -214.13, -41.89), (12.5, -213.19, -42.25)),
        ((7.0, -176.41, -31.8), (7.0, -176.41, -33.35), (7.0, -175.9, -33.35)),
        ((7.0, 151.98, -40.43), (7.0, 152.4, -40.7), (7.0, 152.4, -31.6)),
        ((7.0, 161.24, -34.08), (7.0, 161.5, -34.55), (7.0, 165.0, -34.9)),
        ((62.65, -354.34, -53.13), (62.72, -354.82, -52.25)),
        ((72.79, -425.54, -46.79), (72.84, -425.88, -47.81)),
        ((43.03, 446.5, -3.6), (43.03, 446.5, 3.6)),
    )),
    (0.4, 0.28, (
        ((41.0, -215.0, -40.0), (41.0, -214.0, -40.0)),
        ((26.3, -176.41, -21.1), (26.3, -176.41, -23.64), (26.3, -175.9, -23.64)),
        ((19.0, 130.4, -29.9), (19.0, 130.4, -18.5)),
        ((19.0, 152.0, -37.1), (19.0, 152.0, -31.6), (19.0, 153.4, -31.58)),
        ((41.7, 387.21, -15.9), (41.58, 387.93, -20.9)),
        ((70.8, -345.54, -48.17), (70.86, -346.13, -48.95)),
        ((71.72, -354.07, -48.54), (71.77, -354.57, -47.68)),
        ((79.4, -425.5, -43.3), (79.44, -425.83, -44.29)),
        ((85.9, -434.7, -36.52), (85.9, -436.9, -36.58)),
        ((43.94, 443.0, -3.6), (43.94, 443.0, 3.6)),
        ((30.6, 451.19, 14.66), (30.6, 455.0, 14.1)),
        ((85.7, -434.7, 35.68), (85.7, -436.9, 35.62)),
    )),
)
def thruster_covers(s):
    """half pipes against stones, open at the ends so that gas gets out. In the colour of the hull; across the trench at the bow like the brackets beside them"""
    if LOD: return
    for sx in (1, -1):
        for w, h, lines in COVERS:
            for pts in lines:
                P = [V((sx*x, y, z)) for x, y, z in pts]; col = GREY if len(P) == 2 and abs(P[0].z+P[1].z) < .1 and P[0].y > 440 else WHITE_PAINT
                for i, (a, b) in enumerate(zip(P, P[1:])):
                    u = (b-a).normalized(); a, b = a-u*(w/2 if i else 0), b+u*(w/2 if i < len(P)-2 else 0); up = V((0, 0, 1)) if abs(u.z) < .8 else V((1, 0, 0)); x = u.cross(up).normalized(); z = x.cross(u); n = max(1, round((b-a).length/4))
                    for k in range(n):       # lengths of 4 m with an open joint
                        p, q = a.lerp(b, k/n)+u*(.02 if k else 0), a.lerp(b, (k+1)/n)-u*(.02 if k < n-1 else 0); c = [[e+x*(i_*w/2)+z*(j*h/2) for i_, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e in (p, q)]
                        for m in range(4): f = [c[0][m], c[0][(m+1) % 4], c[1][(m+1) % 4], c[1][m]]; out = (f[0]+f[1])/2-p; s.face(f if (f[1]-f[0]).cross(f[2]-f[0]).dot(out) > 0 else f[::-1], HULL, col)
                        for e, d in ((c[0], -u), (c[1], u)): s.face(e if (e[1]-e[0]).cross(e[2]-e[0]).dot(d) > 0 else e[::-1], HULL, DARK)
FIN = dict(y0=-428., y1=-284., z0=94., z1=148., n=15)
def reactor_radiators(s):
    """generator heat: 37.3 MW, sodium from 662 down to 442 K (cad/COORDINATION.md, round 4). One flat wall on the centre line, both faces see only space; the old louvres faced, and heated, each other. White, because black would lose about 40 % in full sun"""
    w = (FIN['y1']-FIN['y0'])/FIN['n']; z0, z1 = FIN['z0'], FIN['z1']
    box(s, (0, (FIN['y0']+FIN['y1'])/2, 88.6), (7, FIN['y1']-FIN['y0']+3, 9.4), HULL, OFF, 1.)      # pump and valve housing; hot and cold headers on top
    for i in range(FIN['n']): y = FIN['y0']+w*(i+.5); box(s, (0, y, (z0+z1)/2), (.4, w-.35, z1-z0), RAD, (.88, .88, .86))
    if LOD == 2: return
    for x in (-1.2, 1.2): cyl(s, (x, FIN['y0']-1, 94.1), (x, FIN['y1']+1, 94.1), .75, None, 10, METAL, NICKEL)
    for i in range(0, FIN['n']+1, 3):        # masts and stays carry the 0.5 m/s2 of the main engines and the turns
        y = FIN['y0']+w*i; box(s, (0, y, (92+z1)/2), (1., .7, z1-92+.8), HULL, GREY)
        for sx in (1, -1): cyl(s, (sx*16, y, 84), (sx*.4, y, 122), .32, None, 6, HULL, GREY)

# ------------------------------------------------------------------ ENGINES
def bell(s, x, y, z, r, L):
    """outside of a regeneratively cooled nozzle: powerhead, chamber, flared bell with hoops, two gimbal actuators. The iris inside is the variable throat"""
    P = lambda k, t: (x, y-L*t, z); prof = [(.30, .96), (.45, .90), (.62, .89), (.80, .945), (.92, 1.0), (1., 1.05)]
    cyl(s, (x, y+4, z), P(0, .24), r*.78, r*.80, 32, METAL, GUN); cyl(s, P(0, .24), P(0, .30), r*.80, r*.96, 32, METAL, NICKEL, False)
    for (t0, a), (t1, b) in zip(prof, prof[1:]): cyl(s, P(0, t0), P(0, t1), r*a, r*b, 32, METAL, BELL, False)
    if LOD == 2: return
    for t, a, h in ((.45, .90, 1.025), (.62, .89, 1.025), (.80, .945, 1.025), (.985, 1.045, 1.008)): cyl(s, P(0, t-.008), P(0, t+.008), r*a*h,      # the last hoop is thin: the main and lower bells pass each other by half a metre
            None, 32, METAL, NICKEL, False)
    for i in range(3):                       # turbopumps round the powerhead
        a = 2*math.pi*(i+.25)/3; c, q = math.cos(a)*r*.86, math.sin(a)*r*.86; cyl(s, (x+c, y+1, z+q), (x+c, y-L*.2, z+q), r*.13, None, 12, METAL, NICKEL)
    for a in (math.pi*.25, math.pi*.75): c, q = math.cos(a), math.sin(a); cyl(s, (x+c*r*1.04, y+3, z+q*r*1.04), (x+c*r*.92, y-L*.45, z+q*r*.92), r*.035, None, 8, METAL, WHITE_PAINT)

# ------------------------------------------------------------------ CONTROL THRUSTERS
JETS = []                                    # (position, direction): check_outside.py follows their plumes
TILT = math.radians(20)
def pod(s, x, y, z, sx, sz):
    """five jets: two away from the deck side, one outboard, one forward, one aft. All lean outwards so that no plume touches the ship. Four pods above and four below, at the ends of the ship, so any pair turns it without pushing it"""
    o = V((x, y, z)); box(s, o, (4.4, 9, 4), HULL, WHITE_PAINT, .6 if LOD < 2 else 0); c, q = math.cos(TILT), math.sin(TILT)
    for off, d in (((.4, 2, 1.6), (q, 0, c)), ((.4, -2, 1.6), (q, 0, c)), ((1.8, 0, 0), (c, 0, q)), ((.9, 3.9, .9), (q, c, q)), ((.9, -3.9, .9), (q, -c, q))):
        at = o+V((off[0]*sx, off[1], off[2]*sz)); d = V((d[0]*sx, d[1], d[2]*sz)).normalized(); cyl(s, at, at+d*2.2, .45, 1.15, 12, METAL, BELL); JETS.append((at+d*2.3, d))

# ------------------------------------------------------------------ MASTS, DOCKING
def mast(s, x, y, z, h, r=.9, col=GREY):
    """plain tapered pole with two yards of whip antennas and a beacon"""
    cyl(s, (x, y, z), (x, y, z+h), r, r*.35, 10, HULL, WHITE_PAINT); box(s, (x, y, z+h+.3), (.9, .9, .9), kit.RED)
    for k in (.6, .85):
        box(s, (x, y, z+h*k), (h*.2, .3, .3), HULL, GREY)
        for e in (-1, 1): cyl(s, (x+e*h*.095, y, z+h*k), (x+e*h*.095, y, z+h*k+h*.11), .09, None, 5, HULL, GREY)
def dock(s, x, y, z, sx):
    """guide petals and a cross-shaped sighting target round the hatch, as on the International Docking System Standard"""
    if LOD == 2: return
    for i in range(3): a = 2*math.pi*i/3+math.pi/2; cyl(s, (x, y+math.cos(a)*4.4, z+math.sin(a)*4.4), (x+sx*1.6, y+math.cos(a)*3.7, z+math.sin(a)*3.7), .5, .25, 8, METAL, NICKEL)
    box(s, (x+sx*.35, y, z+4.9), (.3, 1.6, .25), HULL, BLACK); box(s, (x+sx*.35, y, z+4.9), (.32, .25, 1.6), HULL, BLACK)
