"""Ways of the gas pipes from the emergency blowers to the steel of the lead loops: in each bay a riser DN450 for supply and one for return, on them the two blower sets, the opening in wall SW2 to the generator sets, and a branch DN125 for each of the 12 parts. Shortest way with few bends through the map of lead_gas_space.py.
usage: python lead_gas_route.py folder-of-the-map [new] [redo 'bay:line;bay:line']   writes lead_gas_lines.csv"""
import csv, heapq, math, sys, numpy as np, numba as nb
import lead_gas as G
from lead_gas_space import BOX, C_, HERE
HOLE = dict(fore=dict(supply=(37.35, -341.2, -14.), ret=(37.35, -338.0, -14.)), aft=dict(supply=(37.35, -362.8, -14.), ret=(37.35, -359.6, -14.)))      # set M, not final
SIZES = {'DN450': (.2285, .016), 'DN350': (G.OD/2, G.WT), 'DN200': (.10955, .008), 'DN150': (.08415, .0071), 'DN125': (.0699, .0063)}; INS = {'DN450': .10, 'DN350': .10, 'DN200': .08, 'DN150': .08, 'DN125': .08}      # outer radius and wall; insulation
RAD = {k: SIZES[k][0]+INS[k] for k in SIZES}; NAME = lambda r: next(k for k in RAD if abs(RAD[k]-r) < 1e-6)
TALL = {('aft', 'blower at x 61.5, gas out'), ('aft', 'blower at x 77.5, gas out')}      # these mains join the riser FARM higher than they start: the tall leg takes the movement in two joints
def served(bay, part):
    """what a pair of connections on the shell serves: length of header, its longest arm, radius of the shell there (as lead_exchangers.py lays the headers)"""
    import lead_exchangers as X; q = X.BAYS[bay]; ln = lambda P: sum(math.dist(a, b) for a, b in zip(P, P[1:])); cx, cy = q['col']; R = X.RV[3]; e0, e1 = X.ZGC-1.-(R-X.RV[0]), X.ZGH+1.+(R-X.RV[0])
    if part.startswith('hot pipe'): hp = q['hot'][::-1]; L = ln(hp); s1 = 8.75-hp[0][2]; s2 = ln(hp[:3])+math.dist(hp[2], hp[3])/2; m = (s1+s2)/2; return (m, max(s1, m-s1), X.RP[3]) if 'second' in part else (L-m, max(s2-m, L-s2), X.RP[3])
    if part == 'cold pipe to the column': cp = q['cold']; L = ln(cp); s1 = ln(cp[:2])+math.dist(cp[1], cp[2])/2; return L, max(s1, L-s1), X.RP[3]
    if part == 'cold pipe to the reactor': L = cx-X.RC[3]-.2-39.; return L, max(L-4+X.RC[3]+.2, 4.), X.RP[3]
    if part == 'column': return 41.4, 34.5, X.RC[3]
    if 'lower part' in part: return X.ZS0-.10-e0-.05, -10.6-e0-.05, R
    if 'upper part' in part: return e1-.05-X.ZS1-.10, e1-.05+2., R
    y = q['v'][0][1]; L = abs((-345.6 if q['gas'] < 0 else -354.4)-y)-R-.2; return L, L-.7, 1.05
def tidy(R):
    """a short step sideways just before the end of a line (the search works in cells of 0.2 m, the pipe it meets stands between them) cannot be bent in a wide pipe: the leg before it runs a little askew to the end instead"""
    from itertools import groupby
    o = []
    for key, g in groupby(R, key=lambda q: tuple(q[:4])):
        P = [np.array([float(v) for v in q[5:8]]) for q in g]
        if len(P) >= 5:
            j, a, e = (np.linalg.norm(P[i+1]-P[i]) for i in (-3, -4, -2)); D = 2*SIZES[key[3]][0]
            if j < 1.2*D and a+e > 8*j: print(f'   {key[0]} {key[1]}: step of {j:.2f} m before the end taken out, the leg runs {math.degrees(math.atan2(j, a+e)):.1f} degrees askew'); P = P[:-3]+P[-1:]
        o += [[*key, i, *(round(float(v), 3) for v in p)] for i, p in enumerate(P)]
    return o
def flows(bay):
    """kg/s of gas for each pair of connections: the heat its part takes with a good board, gas 50 K warmer on the way (lead_insulation.py), shared by the length each pair serves"""
    import lead_insulation as LI, lead_shell_cooling as SC, lead_exchangers as X; i = ('fore', 'aft').index(bay); q = {}
    for n, r, c, T, *Ln in LI.LEN: w = SC.W(r, c, SC.KF if n[:3] == 'gas' else None); q[n] = LI.hot(w, T, 663., 50., .20)[1]*Ln[i]/SC.CP/50.
    h1, h2 = served(bay, 'hot pipe')[0], served(bay, 'hot pipe, second')[0]; f = {'hot pipe': q['hot lead pipe']*h1/(h1+h2), 'hot pipe, second': q['hot lead pipe']*h2/(h1+h2), 'cold pipe to the column': .6*q['cold lead pipe'], 'cold pipe to the reactor': .4*q['cold lead pipe'], 'column': q['column']+q['column, wide top']}
    R = X.RV[3]; e0, e1 = X.ZGC-1.-(R-X.RV[0]), X.ZGH+1.+(R-X.RV[0]); zm = (e0+e1)/2; ru, rl = q['vessel, upper half'], q['vessel, lower half']; lo = rl*served(bay, 'exchanger 1, lower part')[0]; up = rl*(zm-X.ZS1-.10)+ru*(e1-.05-zm); k = (ru+rl)/2/(lo+up)      # the lower header serves 4 m under the support ring, the upper one all the rest
    for e in (1, 2): f |= {f'exchanger {e}, upper part': up*k, f'exchanger {e}, lower part': lo*k, f'exchanger {e}, hot gas out': q['gas pipe, hot gas']/2, f'exchanger {e}, gas back': q['gas pipe, gas back']/2}
    return f
RHOG = 4.0e6*.040/8.314/688.
def loss(sz, m, L, bends): ro, t = SIZES[sz]; d = 2*(ro-t); v = m/RHOG/(pi_*d*d/4); return v, (.016*L/d+.3*bends+1.8)*RHOG*v*v/2
pi_ = math.pi
def size(m): return next(k for k in ('DN125', 'DN150', 'DN200') if loss(k, m, 15., 4)[1] < 3e3 or k == 'DN200')
MAIN = 'DN450'; MAINS = ('DN450', 'DN350'); RM, RB = RAD[MAIN], RAD['DN125']; R350 = RAD['DN350']; BIG = ('hot pipe', 'hot pipe, second', 'exchanger 1, upper part', 'exchanger 2, upper part')      # mains; the two short inlets of the fore sets stay DN350. BIG: parts whose connection on the shell is DN200
def stub(n): return 'DN200' if n.rsplit(', ', 1)[0] in BIG or n in BIG else 'DN125'
SLACK = .05+.866*C_                                     # radius with insulation of mains and branches; free space
DIRS = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
@nb.njit(cache=True)
def search(d, need, goal, start, sdir, nmin, turn, soft):
    """cheapest way from a cell to any goal cell; after each bend at least nmin cells straight; sdir: first direction or -1"""
    nx, ny, nz = d.shape; D = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); cost = np.full((nx*ny*nz, 6), np.inf, np.float32); par = np.full((nx*ny*nz, 6), -1, np.int64); h = [(0., np.int64(0))]; h.pop(); s = start[0]*ny*nz+start[1]*nz+start[2]
    for k in range(6):
        if sdir < 0 or k == sdir: cost[s, k] = 0.; heapq.heappush(h, (0., np.int64(s*6+k)))
    while h:
        c, q = heapq.heappop(h); i, k = q//6, q % 6
        if c > cost[i, k]+1e-4: continue
        x, y, z = i//(ny*nz), i//nz % ny, i % nz
        if goal[x, y, z]: return c, q, par
        for t in range(6):
            if t//2 == k//2 and t != k: continue
            n = 1 if t == k and i != s else nmin; e = c+(0. if t == k else turn); a, b, g = x, y, z; ok = True
            for _ in range(n):
                a += D[t, 0]; b += D[t, 1]; g += D[t, 2]
                if a < 0 or b < 0 or g < 0 or a >= nx or b >= ny or g >= nz or d[a, b, g] < need: ok = False; break
                e += .2*(1.+soft*max(0., .9-d[a, b, g]))
                if goal[a, b, g]: break
            if not ok: continue
            j = a*ny*nz+b*nz+g
            if e < cost[j, t]-1e-4: cost[j, t] = e; par[j, t] = q; heapq.heappush(h, (e, np.int64(j*6+t)))
    return np.inf, np.int64(-1), par
class Bay:
    def __init__(s, b, folder): s.b = b; s.lo = np.array(BOX[b][0]); s.d = np.load(f'{folder}/space_{b}.npy'); s.g = [np.arange(n)*C_+l+C_/2 for n, l in zip(s.d.shape, s.lo)]; s.L = []; s.tree = dict(supply=[], ret=[])
    def cell(s, p): return tuple(int(v) for v in np.floor((np.array(p)-s.lo)/C_))
    def mid(s, c): return s.lo+(np.array(c)+.5)*C_
    def dist(s, a, b):
        a, b = np.array(a, float), np.array(b, float); u = b-a; X, Y, Z = np.ix_(*s.g); t = np.clip(((X-a[0])*u[0]+(Y-a[1])*u[1]+(Z-a[2])*u[2])/(u@u), 0, 1); return np.sqrt((X-a[0]-t*u[0])**2+(Y-a[1]-t*u[1])**2+(Z-a[2]-t*u[2])**2)
    def take(s, name, net, P, r): s.L.append((name, net, [tuple(round(float(v), 3) for v in p) for p in P], r))
    def lines_room(s, skip=None):
        d = np.full(s.d.shape, 9., np.float32)
        for n, k, P, r in s.L:
            if n == skip: continue
            for a, b in zip(P, P[1:]):
                if math.dist(a, b) > 1e-6: d = np.minimum(d, s.dist(a, b)-r+.17)
        return d
    def goal(s, T, r):
        """cells beside a main of the net from which a short piece goes square into it"""
        g = np.zeros(s.d.shape, bool); o1 = math.ceil((RM+r+.06)/C_-1e-9)*C_; offs = (o1, o1+C_) if r < R350 else (o1, o1+C_, o1+2*C_)
        for a, b in T:
            a, b = np.array(a, float), np.array(b, float); n = max(1, round(math.dist(a, b)/C_*2)); m = int(np.argmax(np.abs(b-a)))
            for i in range(n+1):
                q = a+(b-a)*i/n
                if min(np.linalg.norm(q-a), np.linalg.norm(q-b)) < 1.2: continue                    # not in a bend of the main, not at its end
                for e in DIRS:
                    if e[m]: continue
                    for o in offs:
                        c = s.cell(q+e*o)
                        if all(0 <= v < w for v, w in zip(c, g.shape)): g[c] = True
        return g
    def link(s, name, net, p, dr, r, nmin, turn, keep=(), tree=None, lead=.2):
        """from a flange at p, looking along dr, to the mains of the net"""
        far = FAR if r < R350 else FARM if (s.b, name) in TALL else 0.; T = tree or s.tree[net]
        if (s.b, name) in OLD: return [np.array(v) for v in OLD[s.b, name][2]]
        dl = s.lines_room(); need = r+SLACK; p, dr = np.array(p, float), np.array(dr, float); best = None; ax = int(np.argmax(np.abs(dr)))
        for q_, q__ in keep:
            if np.linalg.norm(np.array(q_)-p) > .01: dl = np.minimum(dl, s.dist(q_, q__)-.35)
        d = np.minimum(s.d, dl); pre = []; inside = lambda c: all(0 <= i < n for i, n in zip(c, d.shape))
        for m in np.arange(lead, 3.0, .1):                                            # leave the shell first; never through another line
            q = p+dr*m; c = s.cell(q)
            if not inside(c) or dl[c] < need: break
            if d[c] >= need and abs(s.mid(c)[ax]-q[ax]) < .06: best = (c, q); break
        if best is None:                                                              # tight beside its own vessel: a short piece along the flange, then sideways into the open
            for m in (.35, .55, .75):
                for e in DIRS:
                    if abs(e[ax]): continue
                    for l in np.arange(.4, 1.8, .2):
                        q = p+dr*m+e*l; c = s.cell(q)
                        if not inside(c) or d[s.cell(p+dr*m+e*(l-.2))] < r+.09 or dl[c] < need: break
                        if d[c] >= need and (best is None or m+l < best[2]): best = (c, q, m+l); pre = [p+dr*m]; break
            if best: best = best[:2]
        if best is None: print('   NO ROOM at', name, p, dr); return None
        c, q = best; gl = s.goal(T, r); gl &= (np.abs(s.g[2]-p[2]) >= far)[None, None, :]; w, e, par = search(d, need, gl, np.array(c), -1, nmin, turn, .8)
        if e < 0: print('   NO WAY for', name); return None
        W = []
        while e >= 0: i = e//6; W.append(np.array((i//(d.shape[1]*d.shape[2]), i//d.shape[2] % d.shape[1], i % d.shape[2]))); e = par[i, e % 6]
        W = [s.mid(c) for c in W[::-1]]; V = [np.array(v, float) for v in W]
        for k in range(3):                                                           # first pieces go exactly through the flange
            for i in range(len(V)):
                if abs(W[i][k]-W[0][k]) > 1e-6: break
                V[i][k] = q[k]
        end = W[-1]; t = np.array(min(((np.linalg.norm(end-(m := a+(b-a)*np.clip((end-a)@(b-a)/((b-a)@(b-a)), 0, 1))), tuple(m)) for a, b in ((np.array(a, float), np.array(b, float)) for a, b in T)), key=lambda v: v[0])[1]); ke = int(np.argmax(np.abs(end-t)))
        for k in range(3):                                                           # last pieces go exactly at the main; then square into it
            if k == ke: continue
            for i in range(len(V)-1, -1, -1):
                if abs(W[i][k]-end[k]) > 1e-6: break
                V[i][k] = t[k]
        P = [p]+pre+[q]+V+[t]; O = [P[0]]
        for v in P[1:]:
            if np.linalg.norm(v-O[-1]) > 1e-3: O.append(v)
        P = [O[0]]+[b for a, b, c_ in zip(O, O[1:], O[2:]) if np.linalg.norm(np.cross((b-a)/np.linalg.norm(b-a), (c_-b)/np.linalg.norm(c_-b))) > 1e-3]+[O[-1]]; s.take(name, net, P, r); l = sum(math.dist(a, b) for a, b in zip(P, P[1:])); print(f'   {s.b} {name}: {l:.1f} m, {len(P)-2} bends', flush=True); return P
def stubs(b):
    from kit import csv as _; import lead_exchangers as X; o = []; cen = {f'exchanger {k+1}': v for k, v in enumerate(X.BAYS[b]['v'])}
    for r in csv.reader(open(f'{HERE}/lead_exchangers_connections.csv')):
        if r[0] != b or not r[1].startswith('Gas for the steel'): continue
        n = r[1][len('Gas for the steel, '):]; p = np.array([float(v) for v in r[2:5]]); w = n.rsplit(', ', 1)[1]
        if 'lower part' in n or 'upper part' in n: c = cen[n[:11]]; u = np.array((p[0]-c[0], p[1]-c[1], 0.)); u /= np.linalg.norm(u)
        elif n.startswith('hot pipe, second'): u = np.array((0, np.sign(p[1]-X.BAYS[b]['hot'][-1][1]), 0.))
        elif n.startswith('column'): u = np.array((1., 0, 0)) if w == 'in' else np.array((0, np.sign(p[1]-X.BAYS[b]['col'][1]), 0.))
        else: u = np.array((0, 0, 1. if w == 'in' else -1.))
        o.append((n.rsplit(', ', 1)[0], 'supply' if w == 'in' else 'ret', p, u))
    return o
OLD = {}; REDO = set(); FARM = 6.5; FAR = 2.6      # branches meet a main at least FAR m higher or lower than they start: a straight line between two points that keep their distance cannot grow. Lines named after 'redo' are found again
def main(folder):
    import os; R = []
    if os.path.exists(f'{HERE}/lead_gas_lines.csv') and 'new' not in sys.argv:                  # ways found before stay; 'new' finds all again
        REDO.update(tuple(v.split(':')) for v in sys.argv[sys.argv.index('redo')+1].split(';')) if 'redo' in sys.argv else None
        for q in csv.DictReader(open(f'{HERE}/lead_gas_lines.csv')):
            if (q['bay'], q['line']) not in REDO and not q['line'].startswith('riser'): OLD.setdefault((q['bay'], q['line']), (q['net'], q['size'], []))[2].append(tuple(float(q[k]) for k in 'xyz'))
    for b in ('fore', 'aft'):
        s = Bay(b, folder); st = stubs(b); E = [(n, q, np.array(p), np.array(d, float)) for n, q, p, d in G.ends() if n.startswith(b) and q.startswith('gas')]; lo = s.lo; ZR = (-20.5, 12.6); fl = flows(b)
        z0, z1 = (int((z-lo[2])/C_) for z in ZR)
        for net in ('supply', 'ret'):
            m = np.minimum(s.d, s.lines_room()-.4)[:, :, z0:z1].min(2); m[m < RM+SLACK+.25] = -1; I = np.argwhere(m > 0); T = [p for _, n, p, _ in st if n == net]+[p for _, q, p, _ in E if q == ('gas out' if net == 'supply' else 'gas in')]*2+[np.array(HOLE[b][net])]; xy = lo[:2]+(I+.5)*C_; w = sum(np.abs(xy-p[:2]).sum(1) for p in T); k = int(w.argmin()); x, y = xy[k]; P = [(x, y, ZR[0]), (x, y, ZR[1])]; s.tree[net].append(P); s.take(f'riser, {net}', net, P, RM); print(f'   {b} riser {net} at {x:.2f} {y:.2f}')
        riser = {n: list(s.tree[n]) for n in s.tree}; guard = [(p, p+u*.8) for _, _, p, u in st]+[(p, p+d*1.2) for _, _, p, d in E]+[(np.array(HOLE[b][n]), np.array(HOLE[b][n])+(1.6, 0, 0)) for n in HOLE[b]]      # keep the room before every flange
        for (b_, n), (net, sz, P) in OLD.items():
            if b_ == b: s.take(n, net, P, RAD[sz])
        if b == 'fore':                                                              # the two inlets look at each other, 1.6 m apart: each leaves its set DN350 with a short elbow, turns up and becomes DN450 after 1.3 m; from there a main of its own
            for (n, q, p, d) in [e for e in E if e[1] == 'gas in']:
                nm = f'{n.split(" ", 1)[1]}, gas in'; up = np.array((0, 0, 1.) if p[0] < 57. else (0, 1., 0)); top = p+d*.4+up*(1.3 if up[2] else 1.0); (b, nm) in OLD or s.take(nm, 'ret', [p, p+d*.4, top], R350); P = s.link('main from the '+nm, 'ret', top, up, RM, 7, 1.5, guard)      # the first turns up, the second to the side: no room for two wide pipes 0.8 m apart; P and s.tree['ret'].extend(zip(P, P[1:]))
            E = [e for e in E if e[1] != 'gas in']
        for n, q, p, d in E: net = 'supply' if q == 'gas out' else 'ret'; nm = f'{n.split(" ", 1)[1]}, {q}'; tall = (b, nm) in TALL; P = s.link(nm, net, p, d, RM, 7, 1.5, guard, riser[net] if tall else None); P and not tall and s.tree[net].extend(zip(P, P[1:]))
        for net in ('supply', 'ret'): s.link(f'opening in wall SW2, {net}', net, HOLE[b][net], (1., 0, 0), RM, 7, 1.5, guard, riser[net], 1.5)      # joins the riser itself; its valve shuts the hall off
        left = sorted(st, key=lambda q: (-fl[q[0]], min(math.dist(q[2], (a[0], a[1], q[2][2])) for a, _ in riser[q[1]])))               # the large ones first
        for n, net, p, u in left:
            for sz in ('DN200', 'DN150', 'DN125')[min(('DN200', 'DN150', 'DN125').index(v) for v in (size(fl[n]), stub(n))):]:              # where the wide pipe finds no way, the next size down
                if s.link(f'{n}, {net}', net, p, u, RAD[sz], 4 if sz == 'DN200' else 3, .5, [g for g in guard if np.linalg.norm(g[0]-p) > .01 and not any(np.linalg.norm(g[0]-np.array(l[2][0])) < .01 for l in s.L)]): break
        R += [(b, n, net, NAME(r), i, *q) for n, net, P, r in s.L for i, q in enumerate(P)]
    R = tidy(R)
    with open(f'{HERE}/lead_gas_lines.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'line', 'net', 'size', 'point', 'x', 'y', 'z']); c.writerows(R)
if __name__ == '__main__': main(sys.argv[1])
