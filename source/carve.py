"""Cuts boxes out of finished sections: doorways in the halls (escape.py) and openings in the hull (build_ship.py)."""
from mathutils import Matrix as M, Vector as V
UP = V((0, 0, 1))
def frame(p, n): n = V((*n, 0)); r = UP.cross(n); return M(((r.x, -n.x, 0, p[0]), (r.y, -n.y, 0, p[1]), (0, 0, 1, p[2]), (0, 0, 0, 1)))
def split(P, ax, v, sg):
    """parts of the polygon outside and inside the plane; inside is sg*(x-v) <= 0"""
    d = [sg*(p[ax]-v) for p in P]
    if max(d) <= 1e-6: return None, P
    if min(d) >= -1e-6: return P, None
    a, b = [], []
    for i, p in enumerate(P):
        q, e, f = P[(i+1) % len(P)], d[i], d[(i+1) % len(P)]
        if e >= 0: a.append(p)
        if e <= 0: b.append(p)
        if e*f < 0: m = p.lerp(q, e/(e-f)); a.append(m); b.append(m)
    return a, b
def carve(P, lo, hi):
    """polygon less a box: what is left, and the piece inside"""
    out = []
    for ax in range(3):
        for v, sg in ((lo[ax], -1), (hi[ax], 1)):
            a, P = split(P, ax, v, sg)
            if a and len(a) > 2: out.append(a)
            if not P or len(P) < 3: return out, None
    return out, P
def inside(s, T, lo, hi):
    """faces of a section that reach into a box: {index: (parts outside, part inside)}"""
    I = T.inverted(); r = {}; c = T @ ((V(lo)+V(hi))/2); far = (V(hi)-V(lo)).length/2
    for i, f in enumerate(s.f):
        w = [s.v[j] for j in f]
        if any(min(p[k] for p in w) > c[k]+far or max(p[k] for p in w) < c[k]-far for k in range(3)): continue
        P = [I @ p for p in w]
        if any(min(p[k] for p in P) >= hi[k] or max(p[k] for p in P) <= lo[k] for k in range(3)): continue
        o, q = carve(P, lo, hi)
        if q and (sum(((q[j]-q[0]).cross(q[j+1]-q[0]) for j in range(1, len(q)-1)), V()).length > 1e-4): r[i] = o, q
    return r
def cut(s, T, lo, hi):
    hit = inside(s, T, lo, hi)
    if not hit: return 0
    assert not any(i in s.uvs for i in hit), 'a screen stands in the doorway'
    keep = [i for i in range(len(s.f)) if i not in hit]; new = {j: k for k, j in enumerate(keep)}; f, m, c, sm = ([a[i] for i in keep] for a in (s.f, s.m, s.c, s.s)); s.uvs = {new[i]: u for i, u in s.uvs.items() if i in new}
    for i, (parts, _) in hit.items():
        for p in parts: b = len(s.v); s.v += [T @ q for q in p]; f.append(list(range(b, b+len(p)))); m.append(s.m[i]); c.append(s.c[i]); sm.append(False)
    s.f, s.m, s.c, s.s = f, m, c, sm; return len(hit)
