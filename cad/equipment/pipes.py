"""Pipes from the flanges of the machines along the drawn routes (cad/routes), 5 m each: only where a route meets the flange (flange_gaps.py)."""
from kit import *
import flange_gaps as F, numpy as np
LEN = 5.                                                                                    # m of each pipe
MOVES = [(-1e9, 1e9, -190., -170., -1e9, 1e9), (-10.3, -6.3, -278., -274., -40., -20.)]       # x, y, z of places where the drawings session still moves lines: no pipe there
# flange size -> inner pipe: outer radius, wall; jacket wall. None: no jacket, the pipe has the size of the route
INNER = {'HE cold 220': (.030, .002, .003), 'HE cold 150': (.022, .002, .003), '1000': (.508, .008, .008), '700': (.356, .006, .006), '600': (.305, .006, .006), '450': (.2286, .006, .005), '400': (.203, .005, .005), '300': (.162, .005, .005), '250': (.137, .005, .005), '200': (.110, .004, .004)}
C = {r[0]+r[1]: r for f in ('helium', 'pumps', 'tanks') for r in list(csv.reader(open(f'{HERE}/{f}_connections.csv')))[1:]}
un = lambda v: v/np.linalg.norm(v)
def meets(): return [t for t in F.table() if t[5] == 'meets' and t[0]+t[1] in C]
def paths(t):
    """from the flange along the route, both ways if the flange sits on a line that runs on; [(points, diameter)]"""
    c = C[t[0]+t[1]]; p = np.array(c[2:5], float); dr = un(np.array(c[5:8], float)); o = []
    L = [r for r in F.R if r[1] == t[7] and r[2] == t[8] and F.near(p, [r])[0] < max(.02, .5*r[4] if 'into the riser' in t[1] else 0)]
    for r in L:
        P = r[3]; P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-3]]; d = P[1:]-P[:-1]; u = np.clip(((p-P[:-1])*d).sum(1)/(d*d).sum(1), 0, 1); q = P[:-1]+d*u[:, None]; k = int(np.linalg.norm(q-p, axis=1).argmin()); q = q[k]
        for S in ([q, *P[k+1:]], [q, *P[k::-1]]):
            S = [S[0]]+[b for a, b in zip(S, S[1:]) if np.linalg.norm(b-a) > 1e-3]
            if len(S) > 1: o.append((S, r[4], float(np.dot(un(S[1]-S[0]), dr))))
    return o
def clip(S, l):
    o = [S[0]]
    for b in S[1:]:
        a = o[-1]; m = np.linalg.norm(b-a)
        if m >= l: o.append(a+(b-a)*l/m); break
        o.append(b); l -= m
    return o
def bar(S, r, over=0.):
    """round bar along any line; elbows of 1.5 diameters, tighter where the pieces are short, a mitre with a ball where there is no room"""
    from gas_loop import disc; from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol as MR, BRepPrimAPI_MakeSphere as MS
    S = [np.array(q, float) for q in S]; S[0] = S[0]-un(S[1]-S[0])*over; S[-1] = S[-1]+un(S[-1]-S[-2])*over; a = S[0]; L = []
    for i in range(1, len(S)-1):
        u, v = un(S[i]-S[i-1]), un(S[i+1]-S[i]); th = math.acos(np.clip(u@v, -1, 1))
        if th < 1e-3: continue
        T = min(ELB*math.tan(th/2), .48*min(np.linalg.norm(S[i]-S[i-1]), np.linalg.norm(S[i+1]-S[i]))); R = T/math.tan(th/2)
        if R < RO*1.03: L += [cyl(tuple(a), tuple(S[i]), r), MS(pt(tuple(S[i])), r*K).Shape()]; a = S[i]; continue
        b, c = S[i]-u*T, S[i]+v*T; m = b+un(v-u*(u@v))*R; ax = un(np.cross(u, v)); L += [cyl(tuple(a), tuple(b), r), MR(disc(tuple(b), tuple(u), r), gp_Ax1(pt(tuple(m)), gp_Dir(*ax)), th).Shape()]; a = c
    L.append(cyl(tuple(a), tuple(S[-1]), r)); return fuse(*L) if len(L) > 1 else L[0]
def swept(S, ro, t, D, e):
    """ring drawn along a line with rounded corners; None where a corner has no room"""
    from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe as MP; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire as MW, BRepBuilderAPI_MakeEdge as ME, BRepBuilderAPI_MakeFace as MF; from OCP.GC import GC_MakeArcOfCircle as AC; from OCP.gp import gp_Circ
    P = lambda q: pt(tuple(float(v) for v in q)); w = MW(); a = S[0]
    for i in range(1, len(S)-1):
        u, v = un(S[i]-S[i-1]), un(S[i+1]-S[i]); th = math.acos(np.clip(u@v, -1, 1))
        if th < 1e-3: continue
        T = min(e*D*math.tan(th/2), .48*min(np.linalg.norm(S[i]-S[i-1]), np.linalg.norm(S[i+1]-S[i]))); R = T/math.tan(th/2)
        if R < ro*1.03: return None
        b, c = S[i]-u*T, S[i]+v*T; m = S[i]+un(v-u)*(R/math.cos(th/2)-R); w.Add(ME(P(a), P(b)).Edge()); w.Add(ME(AC(P(b), P(m), P(c)).Value()).Edge()); a = c
    w.Add(ME(P(a), P(S[-1])).Edge()); d = un(S[1]-S[0]); ax = gp_Ax2(P(S[0]), gp_Dir(*map(float, d))); ring = lambda r: MW(ME(gp_Circ(ax, r*K)).Edge()).Wire(); f = MF(ring(ro)); f.Add(TopoDS_W(ring(ro-t).Reversed())); return MP(w.Wire(), f.Face()).Shape()
def TopoDS_W(q):
    from OCP.TopoDS import TopoDS; return getattr(TopoDS, 'Wire_s', None) and TopoDS.Wire_s(q) or TopoDS.Wire(q)
def hollow(S, ro, t, D):
    """checked against length times section; the kernel now and then loses a piece, then another elbow"""
    global ELB, RO; S = [np.array(q, float) for q in S]; A = math.pi*(ro**2-(ro-t)**2); l = sum(float(np.linalg.norm(b-a)) for a, b in zip(S, S[1:])); bad = []
    for e in (1.5, 1.45, 1.4, 1.3):
        ELB, RO = e*D, ro; q = swept(S, ro, t, D, e); q = cut(bar(S, ro), bar(S, ro-t, .01)) if q is None else q; v = vol(q)/A/l
        if .70 < v < 1.04 and BRepCheck_Analyzer(q).IsValid(): return q
        bad.append(round(v, 3))
    raise SystemExit(f'pipe fails: {S} {ro} {D} {bad}')
def make():
    out, left = [], []
    for t in meets():
        c = C[t[0]+t[1]]; Q = [q for q in paths(t) if q[2] > .5 or 'into the riser' in t[1]]; nm = f'{t[0]} {t[1].split(",")[0]}'
        if not Q: left.append((nm, 'the route leaves the flange sideways')); continue
        S, d, _ = max(Q, key=lambda q: q[2]); S = clip(S, LEN); S[0] = S[0]+un(S[1]-S[0])*(0. if t[0][:5] != 'OT-32' else .265 if 'outlet' in t[1] and int(t[0][-1]) > 5 else .20); S[-1] = S[-1]-un(S[-1]-S[-2])*(.15 if t[0] in ('LP-32-3', 'LP-32-6') and ' in' in t[1] else 0.)
        if any(x0 < q[0] < x1 and y0 < q[1] < y1 and z0 < q[2] < z1 for q in S for x0, x1, y0, y1, z0, z1 in MOVES): left.append((nm, 'line still moves')); continue
        cold = 'cold' in t[7]; k = f'HE cold {c[8]}' if cold else c[8]
        if t[7].startswith('helium') and not cold:
            w = max(.003, d/2*.03) if 'return' in t[7] else max(.004, d/2*.08); f = float(c[8])/2e3; e = un(S[1]-S[0]); g = min(.25, .5*float(np.linalg.norm(S[1]-S[0]))) if abs(f-d/2) > .002 else 0.
            if g: a = S[0]; out.append((f'{nm}, reducer', cut(cone(a, a+e*g, f, d/2), cone(a-e*.001, a+e*(g+.001), f-w, d/2-w)), 'steel 304L', t[0])); S[0] = a+e*g
            out.append((f'{nm}, pipe', hollow(S, d/2, w, d), 'steel 304L', t[0])); continue
        ri, wi, wj = INNER[k]; out.append((f'{nm}, inner pipe', hollow(S, ri, wi, d), 'steel 304L', t[0])); out.append((f'{nm}, vacuum jacket', hollow(S, d/2, wj, d), 'steel 304L', t[0]))
    return out, left
def cone(a, b, r0, r1):
    """solid cone along +z or -z"""
    s = 1 if b[2] > a[2] else -1; h = abs(b[2]-a[2]); assert abs(b[0]-a[0])+abs(b[1]-a[1]) < 1e-6
    return revolve([(a[0], a[1], a[2]), (a[0]+r0, a[1], a[2]), (a[0]+r1, a[1], a[2]+s*h), (a[0], a[1], a[2]+s*h)], tuple(a), (0, 0, 1))
if __name__ == '__main__':
    import ship; L, left = make(); fail = []
    print(len(L), 'solids at', len({(q[0].split(",")[0]) for q in L}), 'flanges'); [print('   not drawn:', *q) for q in left]
    B = [(ship.bb(s), s, n, tag) for n, s, _, tag in L]
    for n, s, _, _ in L:
        if not BRepCheck_Analyzer(s).IsValid() or vol(s) <= 0: fail.append('invalid '+n)
    J = [b for b in B if not b[2].endswith(('inner pipe',))]
    for i, (p, x, n, a) in enumerate(J):
        for q, y, m, b in J[i+1:]:
            if n.split(',')[0] != m.split(',')[0] and all(p[j] < q[j+3] and q[j] < p[j+3] for j in range(3)) and (v := vol(common(x, y))) > 1e-6: print(f'   in the same place: {n} / {m}  {v*1e3:.2f} L')
    P = [Part(n, s, m, col=(.62, .66, .70) if 'jacket' in n or 'inner' in n else (.55, .60, .66)) for n, s, m, _ in L]; schedule('flange_pipes', P)
    if not os.environ.get('NOSTEP'): print(write('flange_pipes', P))
    print('failed:', fail or 'none')
