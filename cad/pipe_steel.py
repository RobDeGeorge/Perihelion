"""How far is every pipe of sets P and F from steel that can hold it: deck beams and hull frames (routes/S.json), steel of the big halls (routes/S_halls.json), underside of the deck above. Pipes from DN 50 up; fire water, breathing air, oxygen, hydrogen and relief lines in all sizes. Asked by the lead on 31 December. Steel only: no hanger is designed here.
run: python pipe_steel.py [folder with S.json and S_halls.json]   -> schedules/P_no_steel.csv"""
import collections, csv, json, math, os, sys
import numpy as np
import shapely
import plumb_types, sheet as K; K.load()
import geom as G, fire_water as FW
HERE = os.path.dirname(os.path.abspath(__file__)); SDIR = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/routes'
STEP, FAR, LIM = .5, 12., (.5, 1., 2., 4.); PLATE = .02          # m between two points; m of search; m of a deck plate
SAFE = {'sprinkler': 'fire water', 'fire main': 'fire water', 'fire refill': 'fire water', 'fire tanks': 'fire water', 'fire tank pipe': 'fire water', 'fire reserve transfer': 'fire water', 'water mist': 'fire water', 'fire water, pumped': 'fire water', 'gas suppression': 'fire gas', 'argon': 'fire gas', 'relief of the cistern': 'relief', 'tank vent': 'relief', 'oxygen vent': 'relief', 'hydrogen vent': 'relief', 'oxygen dump': 'relief', 'liquid hydrogen': 'hydrogen', 'hydrogen gas': 'hydrogen', 'liquid oxygen': 'oxygen', 'oxygen gas': 'oxygen', 'oxygen': 'oxygen', 'oxygen, suits': 'oxygen', 'medical air': 'breathing air', 'lock air': 'breathing air', 'air of the shield tank': 'breathing air'}
def boxes():
    """middle, three axes, half sizes of every piece of steel"""
    o = []
    for f in ('S', 'S_halls'):
        for r in json.load(open(f'{SDIR}/{f}.json')):
            if 'pipe of the' in r['sys']: continue
            w, h = r.get('w') or r['d'], r.get('h') or r['d']
            for a, b in zip(r['pts'], r['pts'][1:]):
                a, b = np.array(a[:3], float), np.array(b[:3], float); L = np.linalg.norm(b-a)
                if L < .02: continue
                u = (b-a)/L; n = np.array([*r['n'], 0.]) if 'n' in r else np.array([0, 0, 1.]) if abs(u[2]) < .9 else np.array([0, 1., 0]); n = n-u*(n@u); n /= max(np.linalg.norm(n), 1e-9); v = np.cross(u, n); o.append(((a+b)/2, np.stack([u, v, n]), np.array([L/2, w/2, h/2]), r['sys']))
    return np.array([q[0] for q in o]), np.array([q[1] for q in o]), np.array([q[2] for q in o]), [q[3] for q in o]
def near(P):
    """m from each point to the nearest steel surface"""
    C, A, H, _ = boxes(); E = (np.abs(A)*H[:, :, None]).sum(1); out = np.full(len(P), FAR); cell = np.floor(P/8.).astype(int); idx = collections.defaultdict(list); [idx[tuple(c)].append(i) for i, c in enumerate(cell)]
    for c, I in idx.items():
        m = np.array(c)*8.+4.; k = np.flatnonzero((np.abs(C-m) <= E+4.+FAR).all(1)); p = P[I]
        for j in range(0, len(k), 400):
            q = k[j:j+400]; d = np.einsum('ijk,pik->pij', A[q], p[:, None]-C[q][None]); e = np.maximum(np.abs(d)-H[q][None], 0.); out[I] = np.minimum(out[I], np.sqrt((e**2).sum(2)).min(1))
    return out
def deck(P):
    """m from each point up to the plate of the next deck over it"""
    out = np.full(len(P), FAR)
    for z, d in G.DECKS.items(): g = z-PLATE-P[:, 2]; k = np.flatnonzero((g > -.02) & (g < out)); k = k[shapely.contains_xy(d.plate, P[k, 0], P[k, 1])]; out[k] = np.maximum(g[k], 0.)
    return out
def main():
    S = []; T = []
    for f in 'PF':
        for r in json.load(open(f'{HERE}/routes/{f}.json')):
            s = SAFE.get(r['sys']); d = r.get('d') or 0
            if not s and d < .060: continue
            p = [np.array(q[:3], float) for q in r['pts']]; T.append((f, r['sys'], r['tag'], d, s, p[0], p[-1]))
            for a, b in zip(p, p[1:]):
                L = np.linalg.norm(b-a); n = max(1, math.ceil(L/STEP)); S += [(*(a+(b-a)*(i+.5)/n), L/n, len(T)-1) for i in range(n)]
    S = np.array(S); P, L, I = S[:, :3], S[:, 3], S[:, 4].astype(int); r_ = np.array([t[3]/2 for t in T])[I]; d0 = near(P); d1 = deck(P); D = np.maximum(np.minimum(d0, d1)-r_, 0.)
    Hn = [h[0] for h in FW.halls()]; Z = sorted(G.DECKS); place = []; far = D > LIM[0]; memo = {}
    for p, k in zip(P, far):
        if not k: place.append(None); continue
        c = tuple(np.round(p/2).astype(int))
        if c not in memo: i = FW.hall_of(*p); z = max((z for z in Z if z <= p[2]+.1 and shapely.contains_xy(G.DECKS[z].plate, p[0], p[1])), default=None); roof = z is not None and p[2]-z < 4.2 and not any(z < q <= z+4.5 and shapely.contains_xy(G.DECKS[q].plate, p[0], p[1]) for q in Z); memo[c] = Hn[i] if i is not None else f'deck {G.DECKS[z].no}'+(', under a pressure roof' if roof else '') if z is not None and p[2]-z < 4.2 else 'outside the rooms'
        place.append(memo[c])
    tot = collections.Counter(); C = collections.defaultdict(lambda: [0.]*4); B = collections.defaultdict(lambda: [0.]*4+[0., None])
    for p, l, i, d, w in zip(P, L, I, D, place):
        t = T[i]; tot[t[0], t[1]] += l
        if w is None: continue
        for j, m in enumerate(LIM):
            if d > m: C[w, t[0], t[1]][j] += l
        if t[4] and d > LIM[0]:
            q = B[i]; q[4] = max(q[4], d)
            for j, m in enumerate(LIM): q[j] += l*(d > m)
            q[5] = q[5] or w
    f1 = lambda v: [round(float(x), 1) for x in v]; R = [('0 NOTE', 'Measured from the outside of the pipe to the steel in S.json and S_halls.json and to the plate of the deck above. The beams RB1 of the pressure roofs, every 1.60 m by set S, are in neither file: lines marked "under a pressure roof" probably have steel. Wall SW3 of the jump drive hall is counted only when S_halls.json has it')]+[('1 METRES OF PIPE WITH NO STEEL WITHIN', '', '', '0.5 m', '1 m', '2 m', '4 m')]+[('all', s, n, *f1([sum(v[j] for k, v in C.items() if k[1:] == (s, n)) for j in range(4)]), f'of {tot[s, n]:.0f} m') for s, n in sorted(tot, key=lambda k: -tot[k])]
    R += [('2 BY HALL AND NET', 'set', 'net', '0.5 m', '1 m', '2 m', '4 m')]+[(*k, *f1(v)) for k, v in sorted(C.items(), key=lambda q: (q[0][0], -q[1][0]))]
    Gp = collections.defaultdict(list); [Gp[v[5], T[i][0], T[i][2], T[i][1]].append((i, v)) for i, v in B.items()]; row = []
    for (w, f, tag, net), vs in Gp.items():
        E = [p for i, _ in vs for p in T[i][5:7]]; e = max(((p, q) for p in E for q in E), key=lambda q: math.dist(*q)) if len(E) < 400 else (min(E, key=lambda p: tuple(p[[1, 0, 2]])), max(E, key=lambda p: tuple(p[[1, 0, 2]]))); m = max(v[4] for _, v in vs); dd = [round(T[i][3]*1000) for i, _ in vs]
        row.append((w, f, tag, *f1([sum(v[j] for _, v in vs) for j in range(4)]), T[vs[0][0]][4], net, len(vs), f'{min(dd)} to {max(dd)}' if min(dd) < max(dd) else min(dd), f'{m:.1f}' if m < FAR-1 else 'over 11', *f1(e[0]), *f1(e[1])))
    R += [('3 SAFETY LINES, by name; the ends are the two points furthest apart', 'set', 'tag', '0.5 m', '1 m', '2 m', '4 m', 'kind', 'net', 'pieces', 'mm outside', 'most free, m', 'from x', 'y', 'z', 'to x', 'y', 'z')]+sorted(row, key=lambda q: -q[5])
    with open(f'{HERE}/schedules/P_no_steel.csv', 'w', newline='', encoding='utf-8-sig') as f: csv.writer(f).writerows(R)
    A = [sum(v[j] for v in C.values()) for j in range(4)]; print('pipe', round(L.sum()), 'm; no steel within 0.5/1/2/4 m:', f1(A)); print('safety lines', f1([sum(v[j] for v in B.values()) for j in range(4)]), len(B))
    H_ = collections.defaultdict(lambda: [0.]*4)
    for (w, _, _), v in C.items(): w = ('decks under a pressure roof' if 'roof' in w else 'decks') if w.startswith('deck ') else w; H_[w] = [a+b for a, b in zip(H_[w], v)]
    for w, v in sorted(H_.items(), key=lambda q: -q[1][2]): print(f'{w:40}', f1(v))
if __name__ == '__main__': main()
