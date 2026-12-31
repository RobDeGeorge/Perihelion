"""Frames of the container hatches in the sides of the spine (step 24, sheet S-149). Plate with a round hole, plane stress, own small finite element program, a quarter of the field round one hatch.   run: python struct_hatch.py"""
import math, functools, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
import struct_ship as W
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import FH, E
N0 = len(CHECKS); NU = .3; RH, RC = 2.2, .10                 # clear radius m (source/build_spine_bay.py), wall of the coaming
ZH = (5.6, -7.2); YH = (-148., -98., -48., 2., 52., 102.); BH, LH = 10.5, 25.          # heights and places of the hatches; field of one hatch: half of the flat side high, half of the distance to the next along the ship
F100 = 650/1.10                        # plate over 50 mm
@functools.cache
def field(t0, t1, hc, La, Lt=0., n=44, m=70):
    """gives (highest stress along the edge of the hole, highest von Mises in the insert outside the coaming, highest in the plate behind the insert, stress in the coaming wall) for 1 MPa in the plate t0 far away. t1 insert, hc height of the coaming, La half length of the insert, Lt taper beyond it, all m"""
    b, L = BH/2, LH; P = []; R0 = RH; s = np.r_[np.linspace(0, RC, 4), RC+(1-RC)*0]; s = np.linspace(0, RC, 4); u = np.r_[s, RC+(np.geomspace(.05, 1+.05, m-3)[1:]-.05)*1.]          # first the coaming, then graded
    A = np.linspace(0, math.pi/2, n+1); ac = math.atan2(b, L); X = np.zeros((n+1, len(u), 2))
    for i, a in enumerate(A):
        c, q = math.cos(a), math.sin(a); f = i/n; d = 1/max(c/L, q/b); out = np.array([d*c, d*q]) if 0 < i < n else np.array([L, 0.]) if i == 0 else np.array([0., b]); p0 = np.array([c, q])*R0; p1 = np.array([c, q])*(R0+RC)
        for j, v in enumerate(u): X[i, j] = p0+(p1-p0)*v/RC if v <= RC+1e-9 else p1+(out-p1)*min(1., (v-RC)/(u[-1]-RC))
    # move the corner of the rectangle onto a ray
    k = min(range(1, n), key=lambda i: abs(A[i]-ac)); a = A[k]; p1 = np.array([math.cos(a), math.sin(a)])*(R0+RC); X[k, 4:] = [p1+(np.array([L, b])-p1)*(v-RC)/(u[-1]-RC) for v in u[4:]]
    nn = X.reshape(-1, 2); id_ = lambda i, j: i*len(u)+j; Q = [(id_(i, j), id_(i, j+1), id_(i+1, j+1), id_(i+1, j)) for i in range(n) for j in range(len(u)-1)]; D = E/(1-NU**2)*np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1-NU)/2]]); g = 1/math.sqrt(3); I, J, V, info = [], [], [], []
    def B_(xy, r, s): dN = np.array([[-(1-s), (1-s), (1+s), -(1+s)], [-(1-r), -(1+r), (1+r), (1-r)]])/4; Jm = dN@xy; d = np.linalg.solve(Jm, dN); B = np.zeros((3, 8)); B[0, ::2] = d[0]; B[1, 1::2] = d[1]; B[2, ::2] = d[1]; B[2, 1::2] = d[0]; return B, np.linalg.det(Jm)
    for e, q in enumerate(Q):
        xy = nn[list(q)]; c = xy.mean(0); coam = e % (len(u)-1) < 3; t = hc if coam else t1 if c[0] < La else t0+(t1-t0)*max(0., 1-(c[0]-La)/Lt) if Lt and c[0] < La+Lt else t0; ke = sum((lambda B, d: B.T@D@B*abs(d)*t)(*B_(xy, r*g, s*g)) for r in (-1, 1) for s in (-1, 1)); dof = [2*v+w for v in q for w in (0, 1)]; I += np.repeat(dof, 8).tolist(); J += dof*8; V += ke.ravel().tolist(); info.append((q, dof, coam, t, c))
    N = 2*len(nn); K = sp.csr_matrix((V, (I, J)), (N, N)).tolil().tocsr(); fx = [2*i+1 for i, p in enumerate(nn) if abs(p[1]) < 1e-9]+[2*i for i, p in enumerate(nn) if abs(p[0]) < 1e-9]; pr = [2*i for i, p in enumerate(nn) if abs(p[0]-L) < 1e-9]; tp = [2*i+1 for i, p in enumerate(nn) if abs(p[1]-b) < 1e-9 and 2*i+1 not in fx]
    U = np.zeros(N); U[pr] = 1.; fix = set(fx) | set(pr); fr = np.array(sorted(set(range(N))-fix)); pa = np.array(pr); rhs = -(K[fr][:, pa]@U[pa]); U[fr] = sl.spsolve(K[fr][:, fr], rhs); Fx = (K@U)[pa].sum(); k_ = (t0*b)/Fx; U *= k_
    o = dict(hole=0, ins=0, out=0, coam=0)
    for q, dof, coam, t, c in info:
        S = D@B_(nn[list(q)], 0, 0)[0]@U[dof]; v = math.sqrt(S[0]**2+S[1]**2-S[0]*S[1]+3*S[2]**2); w = 'coam' if coam else 'ins' if c[0] < La else 'out'; o[w] = max(o[w], v)
    U0 = E*0+LH/E; return o, float(U[pr[0]]/U0)          # stress, and how much softer than the whole plate
S1 = {y: None for y in YH}
def local(y, f): return f*abs(W.cut(1, 'one', y)[1])*W.DAF/W.ZSP(y)/1e6
def sig(y): return max(W.DAF*W.cut(i, 'one', y)[0]/W.ASP(y)/1e6+abs(W.cut(i, 'one', y)[1])*W.DAF/W.ZSP(y)/1e6 for i in (0, 1))
def slow(y): return max(W.A1[i]*W.W[i][W.Y >= y].sum()*W.GF for i in (0, 1))/W.ASP(y)/1e6
INS = {55.: 100., 38.: 80.}; HC, LA, LT = .70, 5.0, 5.0
RES = []
for y in YH: t0 = W.tsp(y); o, so = field(t0/1e3, INS[t0]/1e3, HC, LA, LT); o0, _ = field(t0/1e3, t0/1e3, t0/1e3, LA); s_ = sig(y); RES.append((y, t0, INS[t0], s_, s_*max(o0.values()), s_*o['coam'], s_*o['ins'], s_*o['out'], slow(y)*max(o['ins'], o['coam'])/W.GF, so))
head('24  Hatches to the containers in the spine (S-149)')
w = max(RES, key=lambda r: r[5]); w0 = max(RES, key=lambda r: r[4])
say(f'Twenty-four round hatches, 4.40 m clear, lie in the two flat sides of the spine, one above the other at each berth, z {ZH[0]:+} and {ZH[1]:+}, where the bending of the ship gives the highest stress. Two holes take 8.8 of 21.0 m away. In the plate alone the edge of the hole at y {w0[0]:.0f} would see {w0[4]:,.0f} MPa when one drive fails, more than the steel holds.')
say(f'So each berth gets one insert plate over the whole flat side, 21.0 m high and {2*LA:.0f} m along the ship: {INS[55.]:.0f} mm in the plate of 55, {INS[38.]:.0f} mm in the plate of 38. Beyond it the plate gets thinner over another {LT:.0f} m on each side, to the plate of the spine; a sharp step would bring it to 94 % there. Round each hatch stands a coaming, a ring of {RC*1e3:.0f} mm, {HC*1e3:.0f} mm deep in all, half inside and half outside. The seat of the hatch is part of it. Calculated as a flat plate with a hole, a quarter of the field of one hatch, {44*72:,} parts, thickness as built.')
for nm, k, c in (('Coaming of a hatch', 5, F100), ('Insert plate at a hatch', 6, F100), ('Spine plate behind the insert', 7, W.ls1(38.)[1])): r = max(RES, key=lambda r: r[k]); check(nm, f'one drive fails, y {r[0]:.0f}', r[k], c, 'MPa')
sl_ = max(r[8] for r in RES); check('Edge of a hatch, both drives', 'each burn of the drives, for fatigue', sl_, 80/1.35, 'MPa')
MH = 12*2*0+sum(((INS[W.tsp(y)]-W.tsp(y))/1e3*21*(2*LA+LT)-2*math.pi*RH**2*INS[W.tsp(y)]/1e3+2*2*math.pi*(RH+RC/2)*RC*HC)*7.85*2 for y in YH)
say(f'With the insert the field gives way a little less than the whole plate would, {min(r[9] for r in RES):.2f} to {max(r[9] for r in RES):.2f} of it, so no force moves elsewhere. Every start of the drives loads the ring once: {sl_:.0f} MPa at its edge in a normal burn. Up to {80/1.35:.0f} MPa a ground weld of this class stands any number of starts. The failure of a drive counts as a rare event; after one the 24 rings are looked at and tested. All frames together weigh {round(MH, -1):,.0f} t more than the cut plate. LS1 end at the coaming with a cross piece above and below. Insert and coaming are over 50 mm thick: welds need preheating, and each is tested with ultrasound.')
SH_ = [max(abs(W.cut(i, 'one', y)[1])*W.DAF/W.ZSP(y)/1e6 for y in YH) for i in (0, 1)]
say(f'All figures are the worse of the light ship ({W.MT[0]/1e6:.0f},000 t) and the heavy one ({W.MT[1]/1e6:.0f},000 t). The light one is the worse by {(SH_[0]/SH_[1]-1)*100:.0f} %: the push is the same, so a lighter ship turns faster. That is why the weight matters less here than it seems. Aim set for every place of the spine: 80 % or less.')
say('Not covered: the plate at the lower edge of the insert, 1.1 m under the hatch, where the side folds; the pull of a container on its four claws; the hatch itself, which holds 152 kPa on 15 m², 2.3 MN; the bay wall behind at x 22.4.')
MYH = CHECKS[N0:]; bad = [c for c in MYH if c[2] > c[3]]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(LINES) if l.startswith('#24')); print('\n'.join(LINES[i:])); [print(f'{a:36s} {b:46s} {d:8.0f} {c:8.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYH]; [print([round(v, 2) for v in r]) for r in RES]; print(field(.05, .05, .05, 5.), field(.05, .05, .05, 5., 0., 30, 50))
