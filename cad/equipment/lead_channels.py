"""Gas channels on the steel shells of the lead loops: U of 12 mm welded on, 60 x 12 mm inside, every half metre round the shell, fed and drained by two headers DN125. Shapes only; heat in lead_shell_cooling.py"""
from kit import *
pi = math.pi; WI, WO_, HI, HO = .030, .042, .012, .024; GAP = .04      # half widths and heights of the channel; room under the insulation
HR, HT = .070, .010; HC = HO+HR+.0004; PITCH = .48                      # header 140 x 10 lies on the channels
E3 = lambda p, d, k: tuple(p[i]+d[i]*k for i in range(3))
def ring(c, d, r, s=0.):
    """outer body and room of one channel round axis d at c"""
    return cut(cyl(E3(c, d, -WO_), E3(c, d, WO_), r+HO), cyl(E3(c, d, -1), E3(c, d, 1), r+.0002)), cut(cyl(E3(c, d, -WI), E3(c, d, WI), r+HI), cyl(E3(c, d, -1), E3(c, d, 1), r))
def collar(c, n, q, r_axis, r, a):
    """round a nozzle of radius q along n, on the shell with axis a and radius r"""
    f = lambda q0, q1, r1, r0: common(cut(cyl(c, E3(c, n, r+1.), q1), cyl(c, E3(c, n, r+2.), q0)), cut(cyl(E3(c, a, -q-.5), E3(c, a, q+.5), r1), cyl(E3(c, a, -q-1), E3(c, a, q+1), r0)))
    return f(q+.004, q+.088, r+HO, r+.0002), f(q+.016, q+.076, r+HI, r)
def link(p, d, side, L0, L1, r):
    """along the shell from L0 to L1, at the angle of the unit vector side"""
    t = (d[1]*side[2]-d[2]*side[1], d[2]*side[0]-d[0]*side[2], d[0]*side[1]-d[1]*side[0])
    def b(w, h, l0, l1, r0): return cut(prism([E3(E3(E3(p, d, l), t, k*w), side, r*.8) for l, k in ((l0, -1), (l1, -1), (l1, 1), (l0, 1))], tuple(v*(r*.2+h) for v in side)), cyl(E3(p, d, l0-1), E3(p, d, l1+1), r0))
    return b(WO_, HO, L0, L1, r+.0002), b(WI, HI, L0, L1, r)
def many(a, b, add=False, fuzzy=0.):
    from OCP.collections import List_TopoDS_Shape; from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
    a = a if isinstance(a, list) else [a]; A, B = List_TopoDS_Shape(), List_TopoDS_Shape(); [A.Append(q) for q in a]; [B.Append(q) for q in b]; f = BRepAlgoAPI_Fuse() if add else BRepAlgoAPI_Cut(); f.SetArguments(A); f.SetTools(B); f.SetRunParallel(True); f.SetFuzzyValue(fuzzy); f.Build(); assert f.IsDone(); return f.Shape()
def join(P, clear=()):
    """all outer bodies less all rooms: one net"""
    P = [p for p in P if vol(p[0]) > 1e-7]; o, i = [q[0] for q in P], [q[1] for q in P if vol(q[1]) > 1e-8]; good = lambda s: not s.IsNull() and BRepCheck_Analyzer(s).IsValid()
    for f in (0., 1e-4, 1e-3, 5e-3):                                                              # mm; a little play helps where faces nearly meet
        s = many(many(o[:1], o[1:], True, f), i+list(clear), False, f)
        if good(s): return s
        if not s.IsNull():
            from OCP.ShapeFix import ShapeFix_Shape; x = ShapeFix_Shape(s); x.Perform()
            if good(x.Shape()) and abs(vol(x.Shape())/vol(s)-1) < 1e-4: return x.Shape()
    return s
def spread(a, b, first=.24):
    """places from a to b, the same distances from both ends"""
    n = max(1, math.ceil((b-a-2*first)/PITCH)) if b-a > 2*first else 0; return [a+first+(b-a-2*first)*i/n for i in range(n+1)] if n else [(a+b)/2]
def legs(path, r, start=0., stop=0., tee=None, up=(0, 0, 1)):
    """channels of a pipe along path; start, stop: steel of the vessel or column there. Rings of two legs meet at the mitre; behind the outer corner two more loops with links at 45 degrees"""
    U = lambda a, b: tuple((q-p)/math.dist(a, b) for p, q in zip(a, b)); out = []; A = [(a, b) for a, b in zip(path, path[1:])]; D = [U(*q) for q in A]; X = (1., 0., 0.)
    def clip(pq, pl):
        for p, n in pl: m = math.hypot(*n); n = tuple(v/m for v in n); k = cyl(p, E3(p, n, 9.), 9.); pq = tuple(cut(v, k) for v in pq)
        return pq
    def corner(p, din, dout, pl, k):                                                              # din: direction of the leg towards the corner
        o = tuple(-(v) for v in dout) if k > 0 else din; ax = din if k > 0 else tuple(-v for v in dout); outward = tuple(-v for v in dout) if k > 0 else din; R = []
        for s in (-.30, -.60): R.append(clip(ring(E3(p, ax, -s), ax, r), pl))
        t = (ax[1]*outward[2]-ax[2]*outward[1], ax[2]*outward[0]-ax[0]*outward[2], ax[0]*outward[1]-ax[1]*outward[0])
        for g in (1, -1): R.append(clip(link(p, ax, tuple((outward[i]+g*t[i])/math.sqrt(2) for i in range(3)), -.24, r+.1, r), pl))
        return R
    for i, (a, b) in enumerate(A):
        L = math.dist(a, b); pl = []
        if i: pl.append((a, tuple(-(p+q) for p, q in zip(D[i-1], D[i]))))
        elif tee: pl += [(a, tuple(k*e-v for e, v in zip(X, D[0]))) for k in (1, -1)]
        if i < len(A)-1: pl.append((b, tuple(p+q for p, q in zip(D[i], D[i+1]))))
        for s in spread(0. if i or tee else start, L-(0. if i < len(A)-1 else stop)): out.append(clip(ring(E3(a, D[i], s), D[i], r), pl) if min(s if pl else 9, L-s if pl else 9) < r+.1 else ring(E3(a, D[i], s), D[i], r))
        if i < len(A)-1: out += corner(b, D[i], D[i+1], [pl[-1]], 1)
        if i: out += corner(a, D[i-1], D[i], [pl[0]], -1)
    if tee:
        for k, l, st in zip((1, -1), tee[0], (tee[1], tee[1])):
            a = path[0]; d = (float(k), 0., 0.); pl = [(a, (-k+D[0][0], D[0][1], D[0][2])), (a, (-k, 0, 0))]
            for s in spread(0., l-st): out.append(clip(ring(E3(a, d, s), d, r), pl) if s < r+.1 else ring(E3(a, d, s), d, r))
    return out
def clashes(L, say=False, tol=1e-6):
    """pairs of parts that share more than tol m3, solid by solid on all processors; the same answer as generators.overlaps, faster for nets of many bodies"""
    import multiprocessing as mp, time; from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
    S = []
    for p in L:
        for q in solids(p.all()): b = Bnd_Box(); BRepBndLib.AddOptimal_s(q, b, False, False); S.append((p.name, q, b))
    J = [(i, j) for i in range(len(S)) for j in range(i+1, len(S)) if S[i][0] != S[j][0] and not S[i][2].IsOut(S[j][2])]; say and print(f'   {len(S)} solids, {len(J)} pairs', flush=True)
    global _S; _S = S
    with mp.get_context('fork').Pool(min(8, mp.cpu_count())) as P:
        o = {}
        for i, j, v, t in P.imap_unordered(_pair, J, 4):
            if say and t > 20: print(f'   {t:.0f} s: {S[i][0]} | {S[j][0]}', flush=True)
            if v > tol: k = (S[i][0], S[j][0]); o[k] = o.get(k, 0.)+v
    return [(a, '|', b, f'{v*1e6:,.0f} cm3') for (a, b), v in sorted(o.items(), key=lambda q: -q[1])]
def _pair(q):
    import time; t = time.time(); c = common(_S[q[0]][1], _S[q[1]][1]); return q[0], q[1], 0. if c.IsNull() else vol(c), time.time()-t
def solids(s):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; e = TopExp_Explorer(s, TopAbs_SOLID)
    while e.More(): yield e.Current(); e.Next()
def carve(s, tools):
    """cut solid by solid and look at every cut: with many tools at once it can miss one without saying so"""
    o = []; tl = [q for w in tools for q in solids(w)]
    for v in solids(s):
        for w in tl:
            if bbout(v, w): continue
            h = common(v, w); c = 0. if h.IsNull() else vol(h)
            if c < 1e-9: continue
            for f in (0., 1e-3, 1e-2, .05):
                k = many(v, [w], False, f); m = 0. if k.IsNull() else vol(k); r = common(k, w) if m else None
                if m and BRepCheck_Analyzer(k).IsValid() and (r.IsNull() or vol(r) < 1e-7) and abs(vol(v)-m-c) < 1e-5+.01*c+2e-5*m: v = k; break
            else: print('   a cut failed', f'{c:.5f} {m:.4f}', flush=True); v = k if m else v
        o.append(v)
    return compound(o)
def bbout(a, b):
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; A, B = Bnd_Box(), Bnd_Box(); BRepBndLib.Add_s(a, A); BRepBndLib.Add_s(b, B); return A.IsOut(B)
def groove(path, r, tee=None):
    """room for a header in the insulation: square grooves along x, y or z, a little longer than the legs, so that no face of them lies in a mitre"""
    o = []; A = list(zip(path, path[1:]))+([(path[0], (path[0][0]+k*l, *path[0][1:])) for k, l in zip((1, -1), tee)] if tee else [])
    for i, (a, b) in enumerate(A): d = tuple((q-p)/math.dist(a, b) for p, q in zip(a, b)); inner = i < len(path)-2; p, q = E3(a, d, -(r+.0031) if i or tee else -.0031), E3(b, d, r+.0043 if inner else .0043); w = [0. if abs(v) > .5 else r for v in d]; o.append(box(tuple(min(p[k], q[k])-w[k] for k in range(3)), tuple(max(p[k], q[k])+w[k] for k in range(3))))
    return o
