"""Cold vent of an oxygen drum: the little oxygen that has to be blown off boils in tubes on the inner shell first and takes the heat away before it reaches the liquid.
From set P (P_oxygen_drum_fittings.csv, d68dd4c): two nozzles DN25 on top, 8 tubes DN15 side by side, 574 m on the whole, in the vacuum. Own design: the way of winding, headers, aluminium in place of 316L, because steel cannot be welded to the shell of 2219 and shrinks less.
Every tube is a few plain rings one after the other; all begin and end on top beside two headers. Axes of the drum: x starboard, s = y from its middle, z up.   used by tanks.py"""
from kit import *
import numpy as np
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
MAT.setdefault('aluminium 5083', (2660., (.86, .74, .42)))
OD, WT, HO, HW, DN = .0213, .0025, .0337, .0032, 25; L0, LH, LX = OD/2+.0005, .100, .165; XH, XT, XR = .42, .49, .56      # tube, header; heights over the shell: tube, header, bridge over a header; x of the headers, of links and stubs, of the ends of the rings
SIN, SOUT, ZTOP = 3.8, 2.4, 6.35; TOTAL, NT = 574., 8; KEEP = ((1.80, 3.45), (-3.45, -2.55), (3.70, 3.90))      # nozzles (s), their upper end; places without rings: pads that carry the shell, outlet of the upper drums, nozzle
def meridian(prof, A0, RK, RC, HS, HD, inside):
    """p(m, l): radius and s at the way m along the shell from its middle, l over its surface"""
    n = [k*HS/2 for k in range(3)]; q = [prof(s)-inside for s in n]; lc = [0., math.dist((n[0], q[0]), (n[1], q[1]))]; lc.append(lc[1]+math.dist((n[1], q[1]), (n[2], q[2]))); z0 = HS+HD-RC; th = math.atan2(A0-RK, HS-z0); rk, rc = RK-inside, RC-inside; lk = rk*(pi/2-th)
    def p(m, l=0.):
        a = abs(m); sg = 1 if m >= 0 else -1
        if a <= lc[2]: k = 0 if a <= lc[1] else 1; t = (a-lc[k])/(lc[k+1]-lc[k]); r, s = q[k]+t*(q[k+1]-q[k])+l, n[k]+t*(n[k+1]-n[k])
        elif a <= lc[2]+lk: w = (a-lc[2])/rk; r, s = A0-RK+(rk+l)*math.cos(w), HS+(rk+l)*math.sin(w)
        else: w = th-(a-lc[2]-lk)/rc; r, s = (rc+l)*math.sin(w), z0+(rc+l)*math.cos(w)
        return r, sg*s
    return p, lc[2]+lk+rc*th
def places(p, M):
    """rings: way along the shell of each, so that all are 574 m; none where something stands"""
    lim = max(m for m in np.arange(0, M, .01) if p(m)[0] > 1.25)
    def rings(d):
        o = []; n = round(2*lim/d)
        for m in np.linspace(-lim, lim, n+1):
            for a, b in KEEP:
                s = p(m)[1]
                if a-.05 < s < b+.05: t = a-.05 if s-a < b-s else b+.05; m = min(np.arange(m-1.2, m+1.2, .005), key=lambda v: abs(p(v)[1]-t)); break
            if any(a-.04 < p(m)[1] < b+.04 for a, b in KEEP) or (o and m-o[-1] < .6): continue
            o.append(float(m))
        return o
    leng = lambda R: sum(2*pi*p(m, L0)[0]-2*XR for m in R)
    R = min((rings(d) for d in np.arange(.5, 1.6, .005)), key=lambda R: abs(leng(R)-TOTAL)); return R, leng(R)
def share(R, p):
    """neighbours to one tube, 8 tubes as even as possible"""
    l = [2*pi*p(m, L0)[0]-2*XR for m in R]; n = len(R); best = (9e9, None)
    c = np.concatenate([[0], np.cumsum(l)]); T = c[-1]/NT; f = {(0, 0): (0., [])}
    for k in range(1, NT+1):
        for j in range(k, n+1):
            o = [(max(f[k-1, i][0], abs(c[j]-c[i]-T)), f[k-1, i][1]+[(i, j)]) for i in range(k-1, j) if (k-1, i) in f]
            if o: f[k, j] = min(o, key=lambda q: q[0])
    return [R[i:j] for i, j in f[NT, n][1]]
def build(prof, A0, RK, RC, HS, HD, inside, jacket):
    """parts of one drum in its own axes; jacket: how far the inside of the jacket is from the shell"""
    import pipes as PI; p, M = meridian(prof, A0, RK, RC, HS, HD, inside); R, tot = places(p, M); G = share(R, p); P = lambda m, x, l: (lambda q: np.array((x, q[1], math.sqrt(q[0]**2-x*x))))(p(m, l)); tubes = []; stub = {1: [], -1: []}; info = []; MR_ = max(m for m in np.arange(0, M, .01) if p(m)[0] > .9)
    hol = lambda W: PI.hollow(W, OD/2, WT, OD)
    def ring(m):
        r, s = p(m, L0); from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus; T = lambda c: BRepPrimAPI_MakeTorus(gp_Ax2(pt((0, s, 0)), gp_Dir(0, 1, 0), gp_Dir(XR/r, 0, math.sqrt(1-(XR/r)**2))), r*K, c*K, 2*pi-2*math.asin(XR/r)).Shape()
        return T(OD/2), T(OD/2-WT), r, s
    def end(m, e): r, s = p(m, L0); q = np.array((e*XR, s, math.sqrt(r*r-XR*XR))); t = np.array((-e*q[2], 0, e*q[0]))/r; return q, t if t[0]*e < 0 else -t
    for g in G:
        T = []; e = 1; ln = 0.
        for k, m in enumerate(g):
            a, b, r, s = ring(m); T.append(cut(a, b)); ln += 2*pi*r-2*XR
            q, t = end(m, e); c = q+t*(XR-XT)
            if k == 0: up = P(m, c[0], LH); W = [q, c, up, P(m, e*XH, LH)]; T.append(hol(W)); stub[1].append(W)
            e = -e; q, t = end(m, e); c = q+t*(XR-XT)
            if k == len(g)-1:
                if e < 0: W = [q, c, P(m, c[0], LH), P(m, -XH, LH)]
                else: W = [q, c, P(m, c[0], LX), P(m, -XH, LX), P(m, -XH, LH)]
                T.append(hol(W)); stub[-1].append(W); ln += sum(math.dist(x, y) for x, y in zip(W, W[1:]))
            else:
                q2, t2 = end(g[k+1], e); c2 = q2+t2*(XR-XT); n_ = max(1, math.ceil((g[k+1]-m)/.1)); W = [q, c]+[P(v, c[0]+(c2[0]-c[0])*j/n_, L0+.002) for j, v in ((j, m+(g[k+1]-m)*j/n_) for j in range(1, n_))]+[c2, q2]; T.append(hol(W)); ln += sum(math.dist(x, y) for x, y in zip(W, W[1:]))
        tubes.append(T); info.append(ln)
    heads = []
    for e, sn in ((1, SIN), (-1, SOUT)):                                       # header along the shell, closed at both ends; the nozzle comes down between the headers
        mm = [min(np.arange(-MR_, MR_, .002), key=lambda v: abs(P(v, e*XH, LH)[1]-W[-1][1])) for W in stub[e]]; a, b = min(mm)-.12, max(mm)+.12; mn = min(np.arange(0, MR_, .002), key=lambda v: abs(P(v, e*XH, LH)[1]-sn)); b = max(b, mn+.12); n_ = math.ceil((b-a)/.6); W = [P(a+(b-a)*k/n_, e*XH, LH) for k in range(n_+1)]; h = PI.hollow(W, HO/2, HW, HO)
        J = P(mn, e*XH, LH); N = [np.array((0, sn, ZTOP)), np.array((0, sn, J[2])), J]; nz = PI.hollow(N, HO/2, HW, HO); solid = lambda W_, r: PI.bar(W_, r); body = [x for a_, b_ in zip(W, W[1:]) for x in (cyl(tuple(a_), tuple(b_), HO/2), BRepPrimAPI_MakeSphere(pt(tuple(b_)), HO/2*K).Shape())]      # piece by piece, the kernel loses parts of a long one
        h = cut(h, cyl(tuple(J), tuple(J+np.array((-e, 0, 0))*(HO/2+.02)), HO/2-HW-.001), *[cyl(tuple(Q[-1]), tuple(Q[-1]+(Q[-2]-Q[-1])/np.linalg.norm(Q[-2]-Q[-1])*(HO/2+.012)), OD/2-WT) for Q in stub[e]]); u = lambda i, j: (W[j]-W[i])/np.linalg.norm(W[j]-W[i]); caps = [cyl(tuple(W[0]), tuple(W[0]+u(0, 1)*.005), HO/2-HW), cyl(tuple(W[-1]), tuple(W[-1]+u(-1, -2)*.005), HO/2-HW)]
        heads.append(dict(h=h, caps=caps, nz=cut(nz, *body), body=body, W=W, N=N))
    for g, T in zip(G, tubes): T[:] = [cut(t, *[x for h in heads for x in h['body']]) if i in (1, len(T)-1) else t for i, t in enumerate(T)]
    holes = [cyl((0, sn, 5.), (0, sn, 8.), .0445) for sn in (SIN, SOUT)]; sl = []; rj = lambda s: p(min(np.arange(0, MR_, .002), key=lambda v: abs(p(v)[1]-s)))[0]+jacket
    for sn in (SIN, SOUT): sl += [tube((0, sn, rj(sn)-.004), (0, sn, ZTOP-.02), .0445, .003), tube((0, sn, ZTOP-.02), (0, sn, ZTOP-.014), .0445, .0445-HO/2)]
    parts = [Part(f'Cold vent, {NT} tubes DN15 on the inner shell', compound([t for T in tubes for t in T]), 'aluminium 5083'), Part('Cold vent, two headers DN25', compound([x for h in heads for x in (h['h'], *h['caps'])]), 'aluminium 5083'), Part('Cold vent, two nozzles DN25', compound([h['nz'] for h in heads]), 'steel 304L', None, (.80, .35, .25)), Part('Cold vent, sleeves in the jacket', compound(sl), 'steel 304L')]
    return parts, holes, dict(G=G, len=info, R=R, tot=tot, p=p, tubes=tubes, heads=heads, stub=stub)
def overlaps(I):
    """m3 that a tube, header or nozzle shares with another"""
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
    def bx(s): b = Bnd_Box(); BRepBndLib.Add_s(s, b); return b
    A = [(s, bx(s)) for T in I['tubes'] for s in T]+[(s, bx(s)) for h in I['heads'] for s in (h['h'], h['nz'])]; return sum(vol(common(a, b)) for i, (a, p) in enumerate(A) for b, q in A[i+1:] if not p.IsOut(q))
def closed(I):
    """ways from the nozzles to the tubes that a wall stands in: a thin rod through each nozzle, each hole of a header and each header from end to end"""
    B = [x for h in I['heads'] for x in (h['h'], h['nz'])]+[T[k] for T in I['tubes'] for k in (1, len(T)-1)]; un = lambda v: v/np.linalg.norm(v); e_ = lambda W, k, i: W[k] if k in (0, len(W)-1) else W[k]+un(W[i]-W[k])*.052      # not through the corners, the pipe is round there
    rods = [(a, b, .006) for h in I['heads'] for a, b in zip(h['W'], h['W'][1:])]+[(e_(h['N'], k, k+1), e_(h['N'], k+1, k), .006) for h in I['heads'] for k in (0, 1)]+[(W[-1], (W[-1]+W[-2])/2, .004) for e in (1, -1) for W in I['stub'][e]]; n = 0
    for a, b, r in rods: R_ = cyl(tuple(a), tuple(b), r); n += any(vol(common(R_, s)) > 1e-10 for s in B)
    return n, len(rods)
