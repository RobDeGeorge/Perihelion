"""Pipes that start at the flanges of the fire pumps, and the fire main of the big halls.
FP-22-1 to -4 in the galleries of the ship water tanks: suction, test line, main DN 300 on both sides with ties, branches to cargo hold, fabrication hall, vehicle hold, cold store, fore stores and both spine cargo bays. FP-12 (12TC03) and FP-03 (03RC03): suction, discharge, test line.
Flanges and their directions: 3D CAD set, pumps_connections.csv. Pressures are solved as a network with real lengths: one piece shut off and one pump out. fire_feed_draw.py draws F-230 to F-233.   run: python fire_feed.py prints the numbers"""
import functools, itertools, math, types
import numpy as np
import plumb_types
from plumb_kit import check, ST
import fire_calc as FC, halls as HL
N = types.SimpleNamespace; BAR = .0979; OD = {80: .0889, 100: .1143, 150: .1683, 200: .2191, 250: .2730, 300: .3239}; WALL = {250: .0093, 300: .0103}
idn = lambda d: FC.pid(d) if d in ST else {250: 254.5, 300: 303.2}[d]
FLANGE = {'FP-22-1': ((51.300, 204.580, 4.558), (51.300, 205.070, 5.076)), 'FP-22-2': ((51.300, 210.570, 4.558), (51.300, 210.080, 5.076)), 'FP-12-1': ((-7.310, 183.630, 44.621), (-7.800, 183.630, 45.201)), 'FP-12-2': ((-10.540, 172.910, 44.621), (-10.540, 173.400, 45.201)), 'FP-03-1': ((.850, -280.420, 80.588), (.850, -279.930, 81.135)), 'FP-03-2': ((2.670, -276.850, 80.588), (2.180, -276.850, 81.135))}          # suction, discharge; FP-22-3 and -4 are the mirror image of -1 and -2
XM, ZM = 48.5, 8.0; YA, YF = 157.3, 358.6; XD, ZL = 50.8, -9.0; YP = (205.07, 210.08); ZS = 6.90; YO = (211., 213.); XT = 58.4          # main; its aft and forward end; way down behind the fabrication hall; pumps; outlets of tank cells 1 and 2
ZH, ZFB, ZV, ZB = 19.4, 23.3, -8.6, 10.0; YV0, YV1 = 177.0, 261.4; XB, YB = 21.5, 152.2          # height of the pipes under the roofs of hold, fabrication hall, vehicle hold, spine bay
P0 = dict(q=5343., p=5.6)          # L/min and bar of one pump, F-204
@functools.lru_cache(None)
def sides():
    """[(tag, DN, points)] for starboard with x plus, then port; every tee is a point"""
    o = []
    for k, s, a, b in ((1, 'S', 1, 2), (-1, 'P', 3, 4)):
        f = lambda *P: [(k*x, y, z) for x, y, z in P]; p1, p2 = YP
        o += [(f'FS-22-{s}1 suction FP-22-{a}', 300, f(FLANGE['FP-22-1'][0], (51.3, 203.9, 4.558), (51.3, 203.9, ZS), (53.6, 203.9, ZS), (53.6, YO[0], ZS), (XT, YO[0], ZS))),
              (f'FS-22-{s}2 suction FP-22-{b}', 300, f(FLANGE['FP-22-2'][0], (51.3, 211.25, 4.558), (51.3, 211.25, ZS), (51.3, YO[1], ZS), (XT, YO[1], ZS))),
              (f'FS-22-{s}3 joins the suctions', 300, f((53.6, YO[0], ZS), (53.6, YO[1], ZS))),
              (f'FM-22-{s}1 discharge FP-22-{a}', 200, f(FLANGE['FP-22-1'][1], (51.3, p1, ZM))), (f'FM-22-{s}2 discharge FP-22-{b}', 200, f(FLANGE['FP-22-2'][1], (51.3, p2, ZM))),
              (f'FM-22-{s}3 collector', 300, f((51.3, p1, ZM), (51.3, 207.6, ZM), (51.3, p2, ZM))), (f'FM-22-{s}4 to the main', 300, f((51.3, p1, ZM), (XM, p1, ZM))), (f'FM-22-{s}5 to the main', 300, f((51.3, p2, ZM), (XM, p2, ZM))),
              (f'FT-22-{s} test line', 200, f((51.3, 207.6, ZM), (XT, 207.6, ZM))),
              (f'FM-22-{s} main', 300, f((XM, YA, ZM), (XM, p1, ZM), (XM, p2, ZM), (XM, 267.2, ZM), (XM, YF, ZM))),
              (f'FM-29-{s}1 down', 300, f((XM, YA, ZM), (XD, YA, ZM), (XD, YA, ZL))),
              (f'FM-29-{s}2 vehicle hold', 250, f((XD, YA, ZL), (XD, YV0, ZL), (XD, YV0, ZV), (69.4, YV0, ZV), (69.4, YV1, ZV), (49., YV1, ZV), (7.6, YV1, ZV), (7.6, 233., ZV))),
              (f'FM-29-{s}3 cold store', 150, f((49., YV1, ZV), (49., 260., ZV), (49., 260., -21.))),
              (f'FM-23-{s}1 cargo hold, aft', 250, f((XM, 267.2, ZM), (XM, 267.2, ZH), (45.5, 267.2, ZH), (45.5, 313., ZH), (45.5, YF, ZH))), (f'FM-23-{s}2 cargo hold, forward', 250, f((XM, YF, ZM), (XM, YF, ZH), (45.5, YF, ZH))),
              (f'FM-23-{s}3 fabrication hall', 250, f((XM, YA, ZM), (XM, 154.9, ZM), (XM, 154.9, ZFB), (46.2, 154.9, ZFB))), (f'FM-23-{s}4 fabrication hall, side', 200, f((46.2, 154.9, ZFB), (46.2, 190., ZFB))),
              (f'FM-23-{s}5 to the spine', 300, f((XM, 154.9, ZM), (XM, YB, ZM), (XB, YB, ZM))), (f'FM-26-{s} spine cargo bay', 300, f((XB, YB, ZM), (XB, 127., ZM), (XB, 127., ZB), (XB, -21., ZB), (XB, -169., ZB)))]
    X = lambda x, y, z: [(x, y, z), (0., y, z), (-x, y, z)]; o += [('FM-29-T1 tie, vehicle hold', 250, X(7.6, 233., ZV)), ('FM-29-T2 tie, fore stores', 250, X(XD, YA, ZL)), ('FM-23-T1 tie, cargo hold', 250, X(45.5, YF, ZH)), ('FM-23-T2 tie, fabrication hall', 250, X(46.2, 154.9, ZFB)), ('FM-23-T4 tie, fabrication hall, forward', 200, X(46.2, 190., ZFB)), ('FM-23-T3 tie, spine', 300, X(XB, YB, ZM)), ('FM-26-T1 tie, aft end of the spine', 300, X(XB, -169., ZB))]
    return o
# tower and aft pump rooms
SPR12 = 47.25; Z03 = 83.15
@functools.lru_cache(None)
def small():
    F = FLANGE; o = [('FS-12-1 suction FP-12-1', 250, [F['FP-12-1'][0], (-3.70, 183.63, 44.621), (-3.70, 183.63, 44.42), (-3.70, 179.13, 44.42), (-7.78, 179.13, 44.42), (-12.70, 179.13, 44.42)]), ('FS-12-2 suction FP-12-2', 250, [F['FP-12-2'][0], (-10.54, 172.60, 44.621), (-7.78, 172.60, 44.621), (-7.78, 172.60, 44.42), (-7.78, 179.13, 44.42)])]
    o += [(f'FS-12-{t} tank T-12-03{t}', 200, [(x, 179.13, 44.42), (x, y, 44.42)]) for t, x, y in (('A', -9.58, 178.5), ('B', -12.70, 179.76), ('C', -5.98, 178.5), ('D', -5.98, 179.76))]
    o += [('FM-12-1 discharge FP-12-1', 200, [F['FP-12-1'][1], (-7.80, 183.63, SPR12), (-6.98, 183.63, SPR12), (-6.98, 195.53, SPR12)]), ('FM-12-2 discharge FP-12-2', 200, [F['FP-12-2'][1], (-10.54, 173.40, SPR12), (-10.54, 183.63, SPR12), (-7.80, 183.63, SPR12)]), ('FT-12 test line', 150, [(-6.98, 183.63, SPR12), (-6.0, 183.63, SPR12), (-6.0, 182.3, SPR12), (-6.0, 182.3, 46.95)])]
    return o+aft()
def aft():
    F = FLANGE; return [('FS-03-1 suction FP-03-1', 250, [F['FP-03-1'][0], (.85, -281.15, 80.588)]), ('FS-03-2 suction FP-03-2', 250, [F['FP-03-2'][0], (3.40, -276.85, 80.588), (3.40, -281.15, 80.588)]), ('FM-03-1 discharge FP-03-1', 150, [F['FP-03-1'][1], (.85, -279.93, Z03), (.85, -276.85, Z03), (.85, -275.10, Z03), (-5.95, -275.10, Z03), (-5.95, -273.30, Z03)]), ('FM-03-2 discharge FP-03-2', 150, [F['FP-03-2'][1], (2.18, -276.85, Z03), (.85, -276.85, Z03)]), ('FT-03 test line', 150, [(.85, -279.93, Z03), (.85, -281.60, Z03), (.85, -281.60, 82.80)])]
def SYS(t): return 'fire tanks' if t[:2] == 'FS' else 'fire main'
def pipes(): return sides()+small()
def runs(): return [(SYS(t), t, p, OD[d]) for t, d, p in pipes()]
# ------------------------------------------------ the network
R3 = lambda p: tuple(round(v, 2) for v in p)
HALLS = [('hold', 'Main cargo hold', 10685., (45.5, 313., ZH), ('FM-23-S1', 'FM-23-P1', 'FM-23-T1')), ('fab', 'Fabrication hall', 7197., (-46.2, 190., ZFB), ('FM-23-S4', 'FM-23-P4')), ('veh', 'Vehicle hold', 10706., (69.4, YV1, ZV), ('FM-29-S2', 'FM-29-P2')), ('cold', 'Cold store, at the valves', 6433., (49., 260., -21.), ('FM-29-S3', 'FM-29-P3')), ('fore', 'Fore stores', 10575., (0., YA, ZL), ('FM-29-T2',)), ('spine', 'Spine cargo bay, last zone', 9851., (XB, -169., ZB), ('FM-26-S', 'FM-26-P'))]          # L/min from F-204 to F-212; the far end; pipes in the hall itself
NEED = 2.8          # bar at the pipe under the roof: 2.0 at the nozzle, 0.8 in zone valve and branch, as on F-204; cold store: see cold_need
COLD = 4.3          # bar at the dry valves: 2.0 at a head, 1.3 for 13 m of height, 1.0 for the dry pipes, assumed
ZLOW = 7.25         # water in the tank when the fire is over, F-213
FIT = 1.3           # length for bends and valves
CURVE = FC.CURVE
def edges():
    """[(a, b, dn, m, tag)] between all points"""
    P = {R3(p) for t, d, q in sides() if t[:2] == 'FM' for p in q}; o = []
    for t, d, q in sides():
        if t[:2] == 'FM':
            for a, b in zip(q, q[1:]): o.append((R3(a), R3(b), d, math.dist(a, b), t))
    return o
def curve(q, n):
    """bar of n pumps in parallel at q L/min, less the loss in the suction"""
    x = q/n/P0['q']; return P0['p']*(CURVE[0]-CURVE[1]*x*x)-.15*x*x
def solve(E_, src, sink, Q):
    """src {node: n pumps}; sink takes Q. Pressure (bar, at the height of the node) of the sink: Newton on the flows, Hazen-Williams 120"""
    import networkx as nx; G = nx.Graph()
    for a, b, d, L, t in E_: G.add_edge(a, b, k=6.05e5/(120**1.85*idn(d)**4.87)*L*FIT)
    s = [n for n in src if n in G and sink in G and nx.has_path(G, n, sink)]
    if not s: return None
    G = G.subgraph(nx.node_connected_component(G, sink)).copy(); V = list(G); ix = {v: i for i, v in enumerate(V)}; Ed = [(ix[a], ix[b], q['k']) for a, b, q in G.edges(data=True)]; n = len(V); H = None          # total head in bar
    I, J, Kk = (np.array(v) for v in zip(*Ed)); si = np.array([ix[v] for v in s]); ns = np.array([src[v] for v in s], float); c0, c1 = P0['p']*CURVE[0]+ZLOW*BAR, (P0['p']*CURVE[1]+.15)/(ns*P0['q'])**2; q = np.full(len(I), Q/4.); qs = np.full(len(si), Q/len(si))
    for it in range(600):          # linear theory: each pipe as a resistance for its last flow, flows averaged from step to step
        g = 1/(Kk*np.maximum(abs(q), 1.)**.85); gp = 1/(c1*np.maximum(qs, 1.)); A = np.zeros((n, n)); r = np.zeros(n); np.add.at(A, (I, I), g); np.add.at(A, (J, J), g); np.add.at(A, (I, J), -g); np.add.at(A, (J, I), -g); A[si, si] += gp; r[si] += gp*c0; r[ix[sink]] -= Q
        H = np.linalg.solve(A, r); q2 = g*(H[I]-H[J]); p2 = np.maximum(gp*(c0-H[si]), 0); e = max(abs(q2-q).max(), abs(p2-qs).max()); q, qs = (q+q2)/2, (qs+p2)/2
        if e < 1.: break
    else: raise ValueError(f'network does not settle, {e:.0f} L/min')
    return N(p=float(H[ix[sink]]-sink[2]*BAR), q={v: float(x) for v, x in zip(s, qs)}, H={v: float(H[i]) for v, i in ix.items()})
PUMP = {'FP-22-1': (51.3, YP[0], ZM), 'FP-22-2': (51.3, YP[1], ZM), 'FP-22-3': (-51.3, YP[0], ZM), 'FP-22-4': (-51.3, YP[1], ZM)}
def sections():
    """pieces of main between two tees: [(name, [edge numbers])]; a valve stands on every arm of every tee"""
    import networkx as nx; E_ = edges(); deg = {}
    for i, (a, b, *r) in enumerate(E_): deg.setdefault(a, []).append(i); deg.setdefault(b, []).append(i)
    seen, o = set(), []
    for i in range(len(E_)):
        if i in seen: continue
        S, todo = [], [i]
        while todo:
            j = todo.pop()
            if j in seen: continue
            seen.add(j); S.append(j); [todo.extend(deg[v]) for v in E_[j][:2] if len(deg[v]) == 2 and v not in DIV]
        o.append((E_[i][4], S))
    return o, E_, deg
DIV = {R3((k*x, y, z)) for k in (1, -1) for x, y, z in ((45.5, 313., ZH), (69.4, YV1, ZV), (XB, -21., ZB), (46.2, 190., ZFB), (XB, -169., ZB))}|{R3((0., YB, ZM)), R3((0., 233., ZV)), R3((0., YF, ZH)), R3((0., 154.9, ZFB)), R3((0., 190., ZFB)), R3((0., YA, ZL)), R3((0., -169., ZB))}          # valves in the middle of long pieces
def _at(P, u):
    """point at the length u along a line"""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        if u <= L+1e-6: return tuple(round(p+(q-p)*u/L, 2) for p, q in zip(a, b))
        u -= L
    return P[-1]
BR = N(dn=150, valve=.35, budget=.8)          # branch to a zone; bar in the zone valve, assumed; bar allowed for both
@functools.lru_cache(None)
def zones():
    """which zone hangs on which piece of main: {hall: N(n zones, m2 of one, feeds [(zone, point on the main, piece)], cut [(DN, point)] valves between the pieces, per zones on a piece at most, lost m2, far m of the longest branch, dp bar)}. Zones i across the ship from port, j to the bow"""
    from scipy.optimize import linear_sum_assignment
    H, V, F, S, FO = HL.HOLD, HL.VEH, HL.FAB, HL.SPINE, HL.FORE; o = {}; U = {t.split(' ')[0]: (d, q) for t, d, q in sides()}
    def grid(x0, x1, y0, y1, nx, ny): return {(i, j): (x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny) for i in range(nx) for j in range(ny)}, (x1-x0)/nx, (y1-y0)/ny
    near = lambda a, b: a != b and a[0] == b[0] and max(abs(a[1][0]-b[1][0]), abs(a[1][1]-b[1][1])) == 1
    def put(name, dn, lines, area, dx, dy):
        """lines: [(points of the main, [[zones of one piece], ...] in their order along it, {zone: middle})]"""
        feeds, cut, k = [], [], 0; far = 0.
        for P, G, C in lines:
            L = plen(P); n = sum(len(g) for g in G); w = L/n; i = 0
            for g in G:
                for z in g: p = _at(P, (i+.5)*w); i += 1; feeds.append((z, p, k)); far = max(far, abs(p[0]-C[z][0])+abs(p[1]-C[z][1])+6.)
                k += 1
                if i < n: cut.append((dn, _at(P, i*w)))
        per = {}; [per.setdefault(k_, []).append(z) for z, p, k_ in feeds]; bad = [(a, b) for q in per.values() for a in q for b in q if near(a, b)]; m = max(len(q) for q in per.values()); q = area*FC.HZ['EH1'].density; dp = FC.hazen(q, idn(BR.dn))*far*FIT+BR.valve
        o[name] = N(n=len(feeds), area=area, feeds=feeds, cut=cut, per=m, pieces=len(per), lost=m*area, far=far, dp=dp, q=q)
        check(not bad, f'{name}: no two zones side by side hang on the same piece of main', 'none'); check(dp <= BR.budget, f'{name}: loss in the longest branch DN {BR.dn} and its zone valve, bar at most {BR.budget}', f'{dp:.2f}, {far:.0f} m')
    C, dx, dy = grid(-H['hx'], H['hx'], H['y0'], H['y1'], 6, 8); L_ = []
    for k, sd in ((1, 'S'), (-1, 'P')): zz = [(sd, (i, j)) for j in range(8) for i in range(6) if (i+j) % 2 == (k > 0)]; L_.append(([(k*45.5, H['y0']+dy*0+1.2, ZH), (k*45.5, 358.6, ZH)], [[('h', z[1])] for z in zz], {('h', z[1]): C[z[1]] for z in zz}))
    put('Main cargo hold', 250, L_, dx*dy, dx, dy); L_ = []
    for k in (1, -1):
        C, dx, dy = grid(*sorted((k*V['x0'], k*V['x1'])), V['y0'], V['y1'], 5, 6); P = [(k*x, y, ZV) for x, y in ((69.4, YV0), (69.4, YV1), (7.6, YV1), (7.6, 233.))]; Z = list(C); B = [_at(P, (i+.5)*plen(P)/30) for i in range(30)]; r, c = linear_sum_assignment([[abs(b[0]-C[z][0])+abs(b[1]-C[z][1]) for z in Z] for b in B]); L_.append((P, [[(k, Z[i])] for i in c], {(k, z): v for z, v in C.items()}))
    put('Vehicle hold', 250, L_, dx*dy, dx, dy); L_ = []; C, dx, dy = grid(-F['hx'], F['hx'], F['y0'], F['y1'], 8, 4)
    for k in (1, -1):
        zz = [[i for i in range(8) if (i+j) % 2 == (k > 0)] for j in range(4)]; L_.append(([(k*46.2, 154.9, ZFB), (k*46.2, 190., ZFB)], [[('f', (i, j)) for i in g] for j, q in enumerate(zz) for g in (q[:2], q[2:])], {('f', z): v for z, v in C.items()}))
    put('Fabrication hall', 200, L_, dx*dy, dx, dy); C, dx, dy = grid(-FO['x'], FO['x'], FO['y0'], FO['y1'], 6, 2); put('Fore stores', 250, [([(-XD, YA, ZL), (XD, YA, ZL)], [[('s', (i, j))] for i in range(6) for j in (0, 1)], {('s', z): v for z, v in C.items()})], dx*dy, dx, dy); L_ = []
    for k in (1, -1):
        C, dx, dy = grid(*sorted((k*S['x0'], k*S['x1'])), S['y0'], S['y1'], 2, 18); G = [[(i, 4*m+a), (i, 4*m+a+2)] for m in range(4) for a in (0, 1) for i in (0, 1)]+[[(i, j)] for j in (16, 17) for i in (0, 1)]; L_.append(([(k*XB, -169., ZB), (k*XB, 127., ZB)], [[(k, z) for z in g] for g in G], {(k, z): v for z, v in C.items()}))
    put('Spine cargo bays', 300, L_, dx*dy, dx, dy); return o
def valves():
    """[(tag, DN, x, y, z, place)]: 0.8 m from the tee on each arm of 200 mm and more; one in the middle of each long piece"""
    S, E_, deg = sections(); o = []
    for v in sorted(deg, key=lambda v: (-(v[0] > 0), v[1], v[2])):
        A = deg[v]
        if len(A) >= 3:
            for i in A:
                a, b, d, L, t = E_[i]; w = b if a == v else a; u = [(q-p)/L for p, q in zip(v, w)]; e = min(.8, L*.4); o.append((d, *[round(p+e*q, 2) for p, q in zip(v, u)], t))
        elif v in DIV: o.append((E_[A[0]][2], *v, E_[A[0]][4]))
    o += [(d, *v, f'x zone valve {h}') for h, q in zones().items() for d, v in q.cut]
    m = {}; out = []
    for d, x, y, z, t in o: s = 'S' if x > .01 else 'P' if x < -.01 else 'M'; m[s] = m.get(s, 0)+1; out.append((f'FV-22-{s}{m[s]:03d}', d, x, y, z, t.split(' ', 1)[1]))
    return out
def limit(k): return COLD if k == 'cold' else NEED
@functools.lru_cache(None)
def calc():
    S, E_, deg = sections(); o = N(rows=[]); allp = list(PUMP)
    for k, nm, Q, far, own in HALLS:
        far = R3(far); go = lambda E2, P, at=None: solve(E2, {n: sum(1 for p in P if PUMP[p] == n) for n in {PUMP[p] for p in P}}, at or far, Q); two = go(E_, allp[:2]); port = go(E_, allp[2:]); w = None
        for nm_, sec in S:
            E2 = [e for i, e in enumerate(E_) if i not in sec]; cut = {v for i in sec for v in E_[i][:2]}
            for out in allp:
                r = go(E2, [p for p in allp if p != out]) or (go(E2, [p for p in allp if p != out], (-far[0], *far[1:])) if k == 'cold' else None)          # the cold store has its dry valves at both downs
                if r is None: w = N(p=-9, sec=nm_, out=out); break
                if w is None or r.p < w.p: w = N(p=r.p, sec=nm_, at=E_[sec[0]][:2], out=out)
        o.rows.append(N(k=k, name=nm, Q=Q, far=far, need=limit(k), two=two.p, port=port.p, worst=w))
        check(min(two.p, port.p) >= limit(k), f'Hall fire main, {nm}: pressure at the far end with the two pumps of one side, bar at least {limit(k)}', f'{two.p:.1f} / {port.p:.1f}'); check(w.p >= limit(k), f'Hall fire main, {nm}: any one piece of the main shut off and any one pump out, bar at least {limit(k)}', f'{w.p:.1f}, without {w.sec}, {w.out}')
    v = math.pi/4; o.vol = sum(v*(idn(d)/1000)**2*L for a, b, d, L, t in E_); o.len = {d: sum(e[3] for e in E_ if e[2] == d) for d in (150, 200, 250, 300)}; o.kgm = {d: (math.pi*(OD[d]-(OD[d]-idn(d)/1000)/2)*(OD[d]-idn(d)/1000)/2*7850, 998*v*(idn(d)/1000)**2) for d in OD}; o.t = sum(o.len[d]*sum(o.kgm[d]) for d in o.len)/1000
    o.v = P0['q']*2/60000/(v*.3032**2); o.vs = P0['q']/60000/(v*.3032**2); o.churn = P0['p']*CURVE[0]+(13.9-4.6)*BAR; o.grow = 12e-3*30.; check(o.churn < 16, 'Hall fire main: highest pressure, pumps against shut valves, tank full, bar under PN 16', f'{o.churn:.1f}')
    # suction: water over the pump, ship air 101 kPa
    L = plen(next(p for t, d, p in sides() if t.startswith('FS-22-S1'))); o.npsh = {}
    for n, q, need, z, lvl, dn, L_ in (('FP-22, 100 %', 5343., 5.0, 4.558, ZLOW, 300, L), ('FP-22, 150 %', 8015., 6.5, 4.558, ZLOW, 300, L), ('FP-12, 100 %', 4700., 4.6, 44.621, 44.60, 250, 14.), ('FP-12, 150 %', 7050., 6.0, 44.621, 44.60, 250, 14.), ('FP-03, 100 %', 4700., 4.6, 80.588, 80.60, 250, 6.), ('FP-03, 150 %', 7050., 6.0, 80.588, 80.60, 250, 6.)):
        w = q/60000/(v*(idn(dn)/1000)**2); los = FC.hazen(q, idn(dn))*L_/BAR+w*w/19.62*2.5; have = 101.3/9.79-.24+lvl-z-los; o.npsh[n] = (q, w, lvl-z, los, have, need); check(have >= need+.5, f'{n}: suction head at the pump with the tank at its lowest, m, at least {need}+0.5', f'{have:.1f}')
    return o
def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def loads(): return [(t, f'Motor valve DN {d}, hall fire main: {n}', '', 22 if z > 4 else 29, .75 if d < 300 else 1.1, 480, 3, 'life safety', 'A' if t[6] != 'P' else 'B', 'yes') for t, d, x, y, z, n in valves()]
def points_c():
    o = [r for t, *_ in valves() for r in ((t, 'order', 'DO', '', 'open, shut; stays where it is without power'), (t, 'open and shut', 'DI', '', 'not where it should be: trouble signal'))]
    for i in (1, 2, 3, 4): o += [(f'FP-22-{i}', 'suction valve not open', 'DI', '', 'trouble signal'), (f'FP-22-{i}', 'suction pressure', 'AI', 'kPa', '')]
    return o+[(f'PT-22-{s}', 'pressure in the hall fire main', 'AI', 'bar', 'under 5.5: jockey pump runs; under 4.5: next fire pump starts') for s in 'SP']+[(f'FQ-22-{s}', 'flow in the test line', 'AI', 'L/min', '') for s in 'SP']
# ------------------------------------------------ water near sodium
WET = ('heating', 'chilled', 'cooling', 'shield water', 'domestic', 'hot water return', 'irrigation', 'cold feed', 'fire', 'sprinkler', 'water mist', 'product', 'tested', 'soil', 'garden', 'filtered', 'condensate', 'vacuum drain', 'cistern')
DRY = ('condensate', 'vacuum drain', 'cistern')          # no pressure over the room
REACH = 3.0          # m between the axes: nearer than this a leak can spray a pipe
@functools.lru_cache(None)
def near_sodium():
    """every water pipe of M, P and F within REACH of a sodium pipe, or over a generator cell or its gutters: [N(set, sys, tag, d, m, at, na, how)]"""
    import json, os; import pf_free as PF; import fire_sodium as FS; from shapely.geometry import LineString, box; from shapely.ops import unary_union
    H = os.path.dirname(os.path.abspath(__file__)); R_ = [(s, r) for s in 'MPF' for r in json.load(open(f'{H}/routes/{s}.json'))]; W = [(s, r) for s, r in R_ if any(r['sys'].startswith(w) or w in r['sys'] for w in WET)]; NA = [r for s, r in R_ if r['sys'].startswith('sodium')]; A, B, I = [], [], []
    for i, (s, r) in enumerate(W):
        for a, b in zip(r['pts'], r['pts'][1:]): A.append(a); B.append(b); I.append(i)
    A, B, I = np.array(A), np.array(B), np.array(I); lo, hi = np.minimum(A, B), np.maximum(A, B); o = {}
    def put(i, m, at, na, how):
        s, r = W[i]; k = (s, r['sys'], r['tag'])
        if k not in o or m < o[k].m: o[k] = N(set=s, sys=r['sys'], tag=r['tag'], d=r.get('d') or max(r['w'], r['h']), m=float(m), at=tuple(round(float(v), 1) for v in at), na=na, how=how)
    for n in NA:
        for a, b in zip(n['pts'], n['pts'][1:]):
            l, h = np.minimum(a, b)-REACH, np.maximum(a, b)+REACH; k = np.where((lo <= h).all(1) & (hi >= l).all(1))[0]
            if len(k):
                d, at, v = PF.ss(a, b, A[k], B[k])
                for j, q in enumerate(k): d[j] <= REACH and put(I[q], d[j], at[j]+v[j], n['tag'], 'above' if v[j][2] > .05 else 'below')
    C = unary_union([box(*q) for q in FS.CELLS.values()]+[FS.gutter(c) for c in FS.NAMES]).buffer(1.); b = C.bounds; k = np.where((lo[:, 0] <= b[2]) & (hi[:, 0] >= b[0]) & (lo[:, 1] <= b[3]) & (hi[:, 1] >= b[1]) & (hi[:, 2] > -32) & (lo[:, 2] < 36.))[0]
    for q in k:
        g = LineString([tuple(A[q]), tuple(B[q]+1e-6)])
        if g.intersects(C): p = g.intersection(C).centroid if g.length > .01 else None; put(I[q], max(0., (lo[q][2])-(-24.5)), (p.x if p else A[q][0], p.y if p else A[q][1], (A[q][2]+B[q][2])/2), 'cells', 'over a cell or its gutter')
    check(not [r for r in o.values() if r.na == 'cells' and r.set == 'F'], 'No fire pipe passes over a generator cell or its gutters', 'none'); check(not [r for r in o.values() if r.how == 'above'], 'No water pipe within 3 m above a sodium pipe', 'none')
    return sorted(o.values(), key=lambda r: (r.set, r.how, r.m))
if __name__ == '__main__':
    o = calc(); [print(r.k, r.Q, round(r.two, 2), round(r.port, 2), round(r.worst.p, 2), r.worst.sec, r.worst.out, 'need', r.need) for r in o.rows]; print({k: v for k, v in vars(o).items() if k != 'rows'}); print(len(valves()), 'valves', len(sections()[0]), 'sections'); [print(v) for v in valves()[:6]]; print(len(near_sodium())); [print(vars(r)) for r in near_sodium()]
