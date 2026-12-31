"""Do the gas pipes of lead_gas_route.py bear the way the lead loop moves when it warms up? Exchangers and column slide 0.25 to 0.4 m away from the reactor and grow upwards; blowers and wall stand still.
Each bay as one frame of beams (solver of lead_growth.py). The two risers are tied to exchanger 1 and move with it. JOINTS: places of bellows with a gimbal ring, which bend freely.
First order, formulas of the B31.3 kind from memory; an engineer has to check it.   usage: python lead_gas_flex.py   writes lead_gas_flex.csv"""
import csv, math, numpy as np
import lead_growth as LG, lead_exchangers as X, lead_gas as G, lead_gas_route as RT
from kit import HERE
pi = math.pi; YC = -344.; AL = LG.AL; SA = 200.; ANG = 4.0; JL = .30                               # MPa allowed for the range of growth; degrees a joint may bend
SIZE = RT.SIZES
def sect(sz): ro, t = SIZE[sz]; r = ro-t/2; h = t*3*ro/r**2; return dict(A=pi*(ro**2-(ro-t)**2), I=pi/4*(ro**4-(ro-t)**4), ro=ro, k=1.65/h, i=max(1., .9/h**(2/3)), R=3*ro)
def lines(bay):
    L = {}
    for q in csv.DictReader(open(f'{HERE}/lead_gas_lines.csv')):
        if q['bay'] == bay: L.setdefault((q['line'], q['net'], q['size']), []).append(np.array([float(q[k]) for k in 'xyz']))
    return L
def moves(bay, name, p):
    """way of a connection from cold to hot, m"""
    M = X.MOVE[bay]; sy = 1. if X.BAYS[bay]['col'][1] > YC else -1.; g = AL*(750.-293.); z = p[2]
    if name.startswith('exchanger'): k = int(name[10])-1; return np.array((M[k][0], sy*M[k][1], g*(z-X.ZS0)))
    if name.startswith('column'): t = (z+24.)/38.; m = [M[2][i]+(M[3][i]-M[2][i])*t for i in (0, 1)]; return np.array((m[0], sy*m[1], g*(z+24.)))
    if name.startswith('cold pipe to the reactor'): return np.array((M[2][0], sy*M[2][1], g*(z+24.)))
    m = [(M[0][i]+M[1][i])/2 for i in (0, 1)]; return np.array((m[0], sy*m[1], g*(z-X.ZS0)))      # hot pipe and cold pipe to the column hang between the two exchangers
def frame(bay, joints=None):
    L = lines(bay); joints = joints or {}; S = {k: [np.array(p) for p in P] for k, P in L.items()}; N, idx, El, tag = [], {}, [], []; fix, disp, hinge = set(), {}, []
    def node(p):
        k = tuple(round(float(c), 3) for c in p)
        if k not in idx: idx[k] = len(N); N.append(k)
        return idx[k]
    ends = [(k, P[e]) for k, P in S.items() for e in (0, -1)]; cuts = {k: [[] for _ in P[1:]] for k, P in S.items()}
    for k, P in S.items():                                                              # where another line ends on this one, it gets a node
        for i, (a, b) in enumerate(zip(P, P[1:])):
            u = b-a; l = np.linalg.norm(u)
            for k2, e in ends:
                if k2 == k: continue
                t = (e-a)@u/l/l
                if 1e-4 < t < 1-1e-4 and np.linalg.norm(a+u*t-e) < 2e-3: cuts[k][i].append(t*l)
    for k, P in S.items():
        s = sect(k[2]); dT = (663. if k[1] == 'supply' else 713.)-293.; J = sorted(joints.get(k[0], [])); run = 0.
        for i, (a, b) in enumerate(zip(P, P[1:])):
            l = np.linalg.norm(b-a); u = (b-a)/l; ca = min(s['R'], .45*l) if i > 0 else 0.; cb = min(s['R'], .45*l) if i < len(P)-2 else 0.; T = sorted({0., l, *cuts[k][i], *[v for j in J for v in (j-run, j-run+JL) if 0 <= j-run < l-JL+1e-6], *([ca] if ca else []), *([l-cb] if cb else [])}); T2 = [T[0]]
            for t in T[1:]:
                n = max(1, math.ceil((t-T2[-1])/1.0)); T2 += [T2[-1]+(t-T2[-1])*(m+1)/n for m in range(n)]
            for t0, t1 in zip(T2, T2[1:]):
                elb = (ca and t1 <= ca+1e-6) or (cb and t0 >= l-cb-1e-6); jn = any(abs(j-run-t0) < 1e-6 for j in J)
                El.append((node(a+u*t0), node(a+u*t1), dT, s, 1e5 if jn else s['k'] if elb else 1.)); tag.append((k, bool(elb), jn, run+t0))
            run += l
    for k, P in S.items():
        n = k[0]; i = node(P[0])
        if n.startswith(('blower', 'opening')): fix |= {(i, d) for d in range(6)}
        elif n.startswith('both blowers') and 'up to' not in n: fix |= {(node(p), d) for p in (P[0], P[-1]) for d in range(6)}
        elif n.startswith('main from'): pass                                             # goes on from a stub of the set
        elif n.startswith('riser'):                                                     # tied to exchanger 1: sideways at two heights, carried at the lower one
            m = moves(bay, 'exchanger 1', P[0])
            for z in (-8., 8.):
                j = node((P[0][0], P[0][1], min((q[2] for q in N if abs(q[0]-P[0][0]) < 1e-3 and abs(q[1]-P[0][1]) < 1e-3), key=lambda v: abs(v-z)))); fix |= {(j, 0), (j, 1)}; disp |= {(j, 0): m[0], (j, 1): m[1]}
                if z < 0: fix.add((j, 2)); disp[(j, 2)] = AL*457.*(N[j][2]-X.ZS0)
        elif 'up to' not in n: m = moves(bay, n, P[0]); fix |= {(i, d) for d in range(6)}; disp |= {(i, d): m[d] for d in range(3)}
    return N, El, tag, fix, disp
def solve(bay, joints=None):
    N, El, tag, fix, disp = frame(bay, joints); u, o, F = LG.beam(N, El, fix, disp, {}); R = {}
    for (k, elb, jn, at), e, (_, _, q) in zip(tag, El, o):
        s = e[3]; Zm = s['I']/s['ro']; st = (max(math.hypot((s['i'] if elb else 1.)*math.hypot(q[a+1], q[a+2]), q[a])/Zm for a in (3, 9))+abs(q[0])/s['A'])/1e6; r = R.setdefault(k, dict(s=0., at=0., ang=0., F=0.))
        if st > r['s'] and not jn: r['s'], r['at'] = st, at
        if jn: d = u[e[1]][3:]-u[e[0]][3:]; ax = (np.array(N[e[1]])-N[e[0]]); ax /= np.linalg.norm(ax); r['ang'] = max(r['ang'], math.degrees(np.linalg.norm(d-(d@ax)*ax)))
    for k, P in lines(bay).items(): i = N.index(tuple(round(float(c), 3) for c in P[0])); R[k]['F'] = np.linalg.norm(F[i][:3])/1e3; R[k]['L'] = sum(np.linalg.norm(b-a) for a, b in zip(P, P[1:]))
    return R
def spots(k, P):
    """places for joints on a line, m along it, in the order they are used: near the connection, near the main, then the longest piece between"""
    R = sect(k[2])['R']; run = 0.; Lg = []
    for i, (a, b) in enumerate(zip(P, P[1:])): l = np.linalg.norm(b-a); ca = min(R, .45*l) if i > 0 else .25; cb = min(R, .45*l) if i < len(P)-2 else .45; f = l-ca-cb; f >= JL+.1 and Lg.append((run+ca, f)); run += l
    if not Lg: return []
    if k[2] in RT.MAINS:                                                                 # a tall leg takes the sideways movement in a joint at each of its ends
        run = 0.; best = None
        for i, (a, b) in enumerate(zip(P, P[1:])):
            l = np.linalg.norm(b-a)
            if abs(b[2]-a[2]) > 4. and (best is None or l > best[1]): best = (run, l)
            run += l
        if best: return [best[0]+R+.05, best[0]+best[1]-R-JL-.05]+[v for v in (Lg[0][0]+.05,) if abs(v-best[0]-R-.05) > 1.]
    o = [Lg[0][0]+.05, Lg[-1][0]+Lg[-1][1]-JL-.05]; o = o[:1] if abs(o[1]-o[0]) < JL+.2 else o
    for a, f in sorted(Lg, key=lambda v: -v[1]):
        for c in (a+f/2-JL/2, a+.05, a+f-JL-.05):
            if all(abs(c-v) > JL+.6 for v in o): o.append(c); break
    return o
def spots2(k, P):
    """the other way to place joints: a line grows most along the direction it mostly runs in, so one joint at each end of the longest piece that stands across that direction (it swings like a link); a third in the middle of the longest piece of all"""
    R = sect(k[2])['R']; run = 0.; Lg = []; tot = np.zeros(3)
    for i, (a, b) in enumerate(zip(P, P[1:])): l = np.linalg.norm(b-a); ca = min(R, .45*l) if i > 0 else .25; cb = min(R, .45*l) if i < len(P)-2 else .45; Lg.append((l-ca-cb, run+ca, int(np.argmax(np.abs(b-a))))); tot += np.abs(b-a); run += l
    ax = int(np.argmax(tot)); A = sorted((v for v in Lg if v[2] != ax and v[0] > 2*JL+.5), reverse=True) or sorted((v for v in Lg if v[0] > 2*JL+.5), reverse=True)
    if not A: return []
    f, a, _ = A[0]; o = [a+.05, a+f-JL-.05]; B = sorted((v for v in Lg if v[:2] != A[0][:2] and v[0] > JL+.3), reverse=True)
    return o+([B[0][1]+B[0][0]/2-JL/2] if B else [])
def design(bay, log=print):
    """joints added line by line until every line bears the movement; where the first way of placing them does not do it, the other way"""
    L = lines(bay); C = {k[0]: spots(k, P) for k, P in L.items() if not k[0].startswith('riser')}; C2 = {k[0]: spots2(k, P) for k, P in L.items() if not k[0].startswith('riser')}; J = {}; other = set()
    for rnd in range(9):
        R = solve(bay, J); bad = [k for k, r in R.items() if (r['s'] > SA or r['ang'] > ANG) and not k[0].startswith('riser')]; log(f'   {bay}, round {rnd}: {sum(map(len, J.values()))} joints, {len(bad)} lines over {SA:.0f} MPa or {ANG:.0f} degrees, worst {max(r["s"] for r in R.values()):.0f} MPa')
        if not bad: break
        moved_ = False
        for k in bad:
            n = k[0]; cur = C2 if n in other else C
            if n not in other and (R[k]['ang'] > ANG or len(J.get(n, [])) >= len(C[n])) and len(C2[n]) >= 2: other.add(n); J[n] = list(C2[n][:2]); moved_ = True
            elif len(J.get(n, [])) < len(cur[n]): J.setdefault(n, []).append(cur[n][len(J[n])]); moved_ = True
        if not moved_: break
    for k in [k for k, r in R.items() if (r['s'] > SA or r['ang'] > ANG) and not k[0].startswith('riser')]:      # still not: try every pair of places on that line and keep the best
        P = L[k]; Rb = sect(k[2])['R']; run = 0.; c = []
        for i, (a, b) in enumerate(zip(P, P[1:])):
            l = np.linalg.norm(b-a); ca = min(Rb, .45*l) if i > 0 else .25; cb = min(Rb, .45*l) if i < len(P)-2 else .45; f = l-ca-cb
            if f > JL+.3: c.append(run+ca+f/2-JL/2)
            if f > 2*JL+1.: c += [run+ca+.05, run+ca+f-JL-.05]
            run += l
        best = None
        for i in range(len(c)):
            for j in range(i):
                if abs(c[i]-c[j]) < JL+.6: continue
                r = solve(bay, {**J, k[0]: [c[j], c[i]]})[k]; v = max(r['s']/SA, r['ang']/ANG)
                if best is None or v < best[0]: best = (v, [c[j], c[i]])
        if best: J[k[0]] = best[1]; log(f'   {bay}: {k[0]}: best pair of joints out of {len(c)} places: {best[0]:.2f} of what is allowed')
        R = solve(bay, J)
    return J, R
if __name__ == '__main__':
    W = []
    for bay in ('fore', 'aft'):
        J, R = design(bay)
        for k, r in R.items(): W.append([bay, k[0], k[1], k[2], f"{r['L']:.1f}", f"{r['s']:.0f}", f"{r['F']:.1f}", len(J.get(k[0], [])), ' '.join(f'{v:.2f}' for v in sorted(J.get(k[0], []))), f"{r['ang']:.1f}"]); (r['s'] > SA or r['ang'] > ANG) and print(f"      STILL: {k[0]}, {k[1]} {k[2]} {r['L']:.1f} m: {r['s']:.0f} MPa, joint bends {r['ang']:.1f} degrees, joints {len(J.get(k[0], []))}")
    with open(f'{HERE}/lead_gas_flex.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'line', 'net', 'size', 'm', f'MPa from the movement, {SA:.0f} allowed', 'kN on its connection', 'joints', 'joints at m along the line', 'a joint bends by degrees at most']); c.writerows(W)
