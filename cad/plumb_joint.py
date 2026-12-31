"""The pipe between each deck main and its riser: from the main in the corridor through the wall over the door into the riser room, there under the ceiling to the riser. One function for all systems of both sets, forward and aft.
The way of each pipe is searched on a grid so that it clears the runs of all sets. The grid holds the axes of main and riser, so both ends meet exactly"""
import json, math, itertools, collections, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from sheet import HERE
from plumb_kit import NAME, ABB
FREE, NEAR, STEP, BEND, LOW, HIGH = .02, .003, .06, .30, 2.20, 3.69          # m: between two outsides, and between a pipe and the rows of mains it leaves, where they lie closer together, grid, extra length that a bend counts, lowest underside in the room (door 2.10), highest top (slab 3.70)
LOWC = 2.70          # m, lowest underside in the corridor
FWD = dict(cw=('HC', 'LC', 'GC'), hw=('HH', 'LH', 'GH'), hwr=('HR', 'LR', 'GR'), vac=('VS',), cond=('CD',), air=('CA',), o2=('O2',), n2=('N2',), irr=('IR',), prod=('PF',), spr=('FP',))
AFT = dict(cond=('AD',), cw=('AC',), hw=('AH',), hwr=('AR',), vac=('AV',), feed=('AF',), soil=('AS',), air=('AA',), spr=('FP aft',))
SETF = ('spr',)
ZONE = lambda no: 0 if no <= 7 else 1 if no <= 13 else 2          # tower high, tower low, main decks and hangar
DECK38 = [(-7.42, 223.4, -58.1), (-7.42, 223.4, -56.80), (-7.42, 196.45, -56.80), (-6.34, 196.45, -56.80), (-6.34, 196.07, -56.80)]          # soil from VS-38 to the riser SD, DN 40
AD = (-5.05, -273.30)          # condensate riser of the reactor housing, decks 3 to 6, DN 25
ROOMS = {'fwd': (-7.2, -4.5, 195.25, 199.8), 'aft': (-6.3, -4.5, -274.15, -269.6)}
def riser_of(sy, no, end):
    if end == 'aft': return AFT.get(sy, (None,))[0]
    r = FWD.get(sy); return None if r is None or (sy == 'vac' and no == 38) else r[ZONE(no)] if len(r) == 3 else r[0]          # the vacuum main of deck 38 ends in its own station VS-38; the pump there sends the soil up SD: DECK38
def seg_boxes(r):
    """the straight pieces of a run: axis of a round one, box of a flat one, m, and its radius (0 for a box): 7 numbers"""
    rd = r.get('d'); w = 0. if rd else r.get('w', .1); h = 0. if rd else r.get('h', w)
    for a, b in zip(r['pts'], r['pts'][1:]):
        a, b = np.array(a, float), np.array(b, float); v = np.abs(b-a); n = 1 if (v > .03).sum() < 2 else max(1, math.ceil(math.dist(a, b)/.12)); up = v[2] > max(v[0], v[1])
        e = np.array([w/2, (h if up else w)/2, 0. if up else h/2]); k = int(np.argmax(v)); e[k] = .0
        for i in range(n): p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; yield np.r_[np.minimum(p, q)-e, np.maximum(p, q)+e, (rd or 0.)/2]
def axis(lo, hi, marks):
    """grid between lo and hi that holds the marks"""
    K = sorted({round(m, 4) for m in marks if lo <= m <= hi}); o = [lo] if not K or K[0]-lo > .012 else [K[0]]
    for m in K:
        if m-o[-1] < 1e-6: continue
        n = max(1, round((m-o[-1])/STEP)); o += list(np.linspace(o[-1], m, n+1)[1:])
    if hi-o[-1] > .012: o += list(np.linspace(o[-1], hi, max(1, round((hi-o[-1])/STEP))+1)[1:])
    return np.array(o)
def way(z, room, mains, goal, d, O, high=HIGH, side=1.4):
    """cheapest way from any point of the mains [(a, b)] to the riser goal (x, y, z low, z high); O pieces after seg_boxes; side: how far left and right of the room the pipe may leave the main. -> points or None"""
    x0, x1, y0, y1 = room; r = d/2; yd = y1+.30; mk = lambda i: [float(p[i]) for s in mains for p in s]
    X = axis(x0-side, x1+side, [goal[0], *mk(0)]); Y = axis(y0+min(r+.02, goal[1]-y0), y1+1.3, [goal[1], y1, yd, *mk(1)]); Z = axis(z+LOW+r, z+high-r, mk(2)); n = (len(X), len(Y), len(Z)); G = np.ones(n, bool); H = np.zeros(n, bool)
    xi = (X >= x0+min(r+.02, goal[0]-x0)-1e-6) & (X <= x1-min(r+.02, x1-goal[0])+1e-6); inn = Y <= yd-1e-6; G[np.ix_(~xi, inn)] = False; G[np.ix_(np.ones(n[0], bool), ~inn, Z < z+LOWC+r-1e-6)] = False
    for b in O:
        g = r+FREE+b[6]; s_ = [np.flatnonzero((C > b[k]-g) & (C < b[k+3]+g)) for k, C in enumerate((X, Y, Z))]
        if not all(map(len, s_)): continue
        q = [np.maximum(np.maximum(b[k]-C[i], C[i]-b[k+3]), 0.)**2 for k, (C, i) in enumerate(zip((X, Y, Z), s_))]; q = q[0][:, None, None]+q[1][None, :, None]+q[2][None, None, :]; s_ = np.ix_(*s_)
        H[s_] |= q < (g-1e-4)**2; G[s_] &= q >= (g-FREE+NEAR-1e-4)**2
    wall = (Y >= y1-1e-6) & (Y <= yd+1e-6); idx = -np.ones(n, int); S = np.zeros(n, bool)
    for a, b in mains:
        lo, hi = np.minimum(a, b)-1e-3, np.maximum(a, b)+1e-3; S |= ((X >= lo[0]) & (X <= hi[0]))[:, None, None] & ((Y >= lo[1]) & (Y <= hi[1]))[None, :, None] & ((Z >= lo[2]) & (Z <= hi[2]))[None, None, :]
    G |= S & (Y > yd)[None, :, None]; T = np.zeros(n, bool); T[np.argmin(abs(X-goal[0])), np.argmin(abs(Y-goal[1])), (Z >= goal[2]) & (Z <= goal[3])] = True; T &= G; S &= G; idx[G] = np.arange(G.sum()); N = int(G.sum()); I, J, V = [], [], []
    if not S.any() or not T.any(): return None
    for ax, C in enumerate((X, Y, Z)):
        L = np.diff(C); sh = [1, 1, 1]; sh[ax] = -1; a = [slice(None)]*3; b = [slice(None)]*3; a[ax] = slice(None, -1); b[ax] = slice(1, None); ok = G[tuple(a)] & G[tuple(b)]
        if ax != 1: ok = ok & ~wall[None, :, None]          # through the wall only straight
        l = np.where((H[tuple(a)] | H[tuple(b)])[ok], 6., 1.)*np.broadcast_to(L.reshape(sh), ok.shape)[ok]; p, q = idx[tuple(a)][ok], idx[tuple(b)][ok]; I += [ax*N+p, ax*N+q]; J += [ax*N+q, ax*N+p]; V += [l, l]
    k = np.arange(N)
    for a, b in itertools.permutations(range(3), 2): I.append(a*N+k); J.append(b*N+k); V.append(np.full(N, BEND))
    s_ = idx[S]; src = 3*N
    for a in range(3): I.append(np.full(len(s_), src)); J.append(a*N+s_); V.append(np.full(len(s_), 1e-3))
    D, P = dijkstra(coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(3*N+1,)*2).tocsr(), indices=src, return_predecessors=True); t = np.concatenate([idx[T]+a*N for a in range(3)]); e = t[np.argmin(D[t])]
    if not np.isfinite(D[e]): return None
    c = np.argwhere(G); W_ = []
    while e != src and e >= 0: W_.append(e % N); e = P[e]
    pts = [tuple(float(C[i]) for C, i in zip((X, Y, Z), c[q])) for q in W_[::-1]]; pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i-1]]; o = pts[:1]
    for i in range(1, len(pts)-1):
        if np.linalg.norm(np.cross(np.subtract(pts[i], o[-1]), np.subtract(pts[i+1], pts[i]))) > 1e-9: o.append(pts[i])
    return [*o, pts[-1]] if len(pts) > 1 else None
def riser_line(R, name, z):
    """(x, y, z low, z high) where the riser may be joined on the deck with its floor at z"""
    for r in R:
        if r['tag'] == name+' riser':
            for a, b in zip(r['pts'], r['pts'][1:]):
                lo, hi = sorted((a[2], b[2]))
                if abs(a[0]-b[0])+abs(a[1]-b[1]) < .01 and lo < z+2.95 and hi > z+2.4: return a[0], a[1], max(lo, z+LOW), min(hi, z+HIGH)
def other(sets='ME'): return [r for s in sets for r in json.load(open(f'{HERE}/routes/{s}.json'))]
def joints(P, F, decks, R3=None, log=None):
    """P, F: runs of the two sets; decks {number: floor height}. -> ([(set, system, tag, points, outside size)], [(deck, end, system, why)] that found no way)"""
    out, bad = [], []; every = [*P, *F, *(R3 if R3 is not None else other())]
    for (end, room), (no, z) in itertools.product(ROOMS.items(), decks.items()):
        best = None
        for side in (1.4, 5.):          # a longer way along the corridor only where the short one is blocked
            reach = (room[0]-side-.2, room[1]+side+.2, room[2]-.3, room[3]+1.5); by = lambda a, b: max(a[0], b[0]) > reach[0] and min(a[0], b[0]) < reach[1] and max(a[1], b[1]) > reach[2] and min(a[1], b[1]) < reach[3] and max(a[2], b[2]) > z+1.8 and min(a[2], b[2]) < z+4.; near = [r for r in every if any(by(a, b) for a, b in zip(r['pts'], r['pts'][1:]))]; job = []; miss = []
            B = [(r['sys'], r['tag'], b) for r in near for b in seg_boxes(r) if b[5] > z+1.8 and b[2] < z+4. and b[0] < reach[1]+.2 and b[3] > reach[0]-.2 and b[1] < reach[3]+.2 and b[4] > reach[2]-.2]
            for sy in (AFT if end == 'aft' else FWD):
                rn = riser_of(sy, no, end); pre = f'{ABB[sy].strip()}-{no:02d}'; M = [r for r in near if r['tag'] == pre and r['sys'] == NAME[sy]]; segs = [tuple(np.clip(p, (reach[0]+.1, reach[2], -999), (reach[1]-.1, reach[3], 999)) for p in (a, b)) for r in M for a, b in zip(r['pts'], r['pts'][1:]) if by(a, b)]
                if not segs or rn is None: continue
                g = riser_line([*P, *F], rn, z)
                if g is None: miss.append((sy, f'riser {rn} does not reach this deck')); continue
                job.append((sy, rn, pre, segs, g, max(r['d'] for r in M)))
            job.sort(key=lambda j: -j[5]); first = []
            for turn in range(5 if job else 0):
                done, lost = [], []; J_ = sorted((j for j in job if j[0] in first), key=lambda j: first.index(j[0]))+[j for j in job if j[0] not in first]
                for sy, rn, pre, segs, g, d in J_:
                    O = [b for s, t, b in B if not (s == NAME[sy] and t in (pre, rn+' riser'))]+[b for q in done for b in seg_boxes(dict(pts=q[3], d=q[4]))]; w = way(z, room, segs, g, d, O, side=side)
                    if w is None: lost.append(sy)
                    else: done.append(('F' if sy in SETF else 'P', NAME[sy], f'{pre} joint to {rn}', w, d))
                if best is None or len(lost) < len(best[1]): best = (done, lost)
                if not lost: break
                first = lost+[s for s in first if s not in lost]
            if best is None or not best[1]: break
        if best: out += best[0]; bad += [(no, end, s, 'no free way') for s in best[1]]
        bad += [(no, end, *m) for m in miss]; log and job and log(no, end, len(best[0]), best[1], turn, side)
    return out, bad
