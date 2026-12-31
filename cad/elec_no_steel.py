"""metres of trays, busways and conduits of sets E and T in the halls with no steel near them, and the pieces that need a bracket; writes schedules/E_no_steel.csv. Set C has no routes of its own
usage, from cad/: python elec_no_steel.py [folder with S.json and S_halls.json]"""
import json, sys, csv, math, os, re, collections, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f'{HERE}/../source']
STEP = .5; LIM = (.5, 1., 2., 4.); SAFE = [('^FPC', 'field plates of the lead halls'), ('^RCW|^CL-RC', 'reactor cooling after a stop'), ('^TW-', 'small thrusters'), ('^IL-', 'fire contacts to the dump cabinets'), (r'^CD-(FP|MP|SBP)', 'fire pumps'), ('^DV-', 'doors, airlocks, outside'), ('^PB-', 'speaker loops, voice alarm'), ('^BB-', 'fibre between the main rooms'), ('^MV-', '13.8 kV, also from the fuel cells')]
NET = [('MV-', '13.8 kV cables', 40.), ('CL-', 'cable ladder 480 V', 60.), ('BW-', 'busway', 20.), ('BD-', 'busway', 15.), ('FPC', 'cables of the field plates', 40.), ('RCW', 'cables of the reactor cooling', 8.), ('TW-', 'cable of the thrusters', 5.), ('DT-', 'data ladder', 30.), ('BB-', 'fibre duct', 3.), ('PB-', 'speaker loop', 1.), ('DC-', 'data cables', 5.), ('', 'conduit', 3.)]      # kg a metre with cables, assumed by kind
def boxes(src):
    """steel as boxes: middle, three axes, half sizes"""
    o = []
    for f in ('S', 'S_halls'):
        for q in json.load(open(f'{src}/{f}.json')):
            for a, b in zip(q['pts'], q['pts'][1:]):
                a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a)
                if L < 1e-6: continue
                u = (b-a)/L; w = q.get('w', q.get('d', .2)); h = q.get('h', q.get('d', .2))
                if abs(u[2]) > .9: n = np.array([*q['n'][:2], 0.]) if 'n' in q else np.array([0., 1., 0.]); n = n/np.linalg.norm(n); ax = (u, np.cross(u, n), n)      # upright: h is its depth, along n
                else: v = np.cross([0, 0, 1.], u); v /= np.linalg.norm(v); ax = (u, v, np.cross(u, v))
                o.append(((a+b)/2, np.array(ax), np.array((L/2, w/2, h/2))))
    return tuple(np.array([q[i] for q in o]) for i in range(3))
def near(P, B):
    """distance of each point to the nearest box"""
    C, A, Z = B; R = np.einsum('kij,ki->kj', np.abs(A), Z); out = np.full(len(P), 99.)
    for i in range(0, len(P), 200):
        p = P[i:i+200]; k = ((C+R > p.min(0)-12) & (C-R < p.max(0)+12)).all(1)
        if k.any(): e = np.abs(np.einsum('kij,pkj->pki', A[k], p[:, None]-C[k][None]))-Z[k][None]; out[i:i+200] = np.linalg.norm(np.maximum(e, 0), axis=2).min(1)
    return out
name = lambda n: re.sub(r'(?<=[a-z ])[SP]( [\d.-]+)?$', '', n.split(',')[0]).strip()
def main(src, runs):
    """totals by hall, totals of the safety circuits, pieces without steel, wall, roof or floor within 0.5 m"""
    import volumes, shapely; V = [v for v in volumes.V if 'refuge' not in v[0]]; B = boxes(src); T = collections.defaultdict(lambda: np.zeros(6)); W = {}; SP = []; far = []
    for set_, f in runs:
        for q in json.load(open(f)):
            w_ = q.get('w') or q.get('d') or .03; d_ = min(w_, q.get('h') or q.get('d') or .03)/2
            for a, b in zip(q['pts'], q['pts'][1:]):
                a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a)
                if L < .05: continue
                n = max(1, math.ceil(L/STEP)); far.append((set_, q['tag'], d_, L/n, a+(b-a)*((np.arange(n)+.5)/n)[:, None], w_))
    P = np.concatenate([f[4] for f in far]); hall = np.full(len(P), -1); roof = np.full(len(P), 99.); floor = roof.copy(); wall = roof.copy(); x, y, z = P.T
    for i, (nm, g, z0, z1) in enumerate(V):
        top = z1-np.clip(y-430, 0, None)*.0875 if nm.startswith('sensor') else np.full(len(P), z1)                                     # the roof of the sensor bays falls from +12 to +8.5 toward the bow
        k = (z >= z0-.05) & (z <= z1+.05) & shapely.contains_xy(g.buffer(.05), x, y) & (hall < 0)
        if nm == 'garden': k &= ~(((abs(x) < 3.6) & (z < 4.3)) | ((abs(y-232) < 2.6) & (abs(x) < 9.2) & (z < 4.3)) | ((abs(x) < 3.2) & ((abs(y-220) < 3.6) | (abs(y-260.3) < 3.6))))      # not the hall: tunnels under the ridge and the cores 23EV01 to 05 with their risers
        hall[k] = i; roof[k] = np.abs(top[k]-z[k]); floor[k] = z[k]-z0
        if k.any(): wall[k] = shapely.distance(g.boundary, shapely.points(x[k], y[k]))
    k = hall >= 0; pk = P[k]; o = np.argsort(np.round(pk/8).astype(int)@np.array([10**6, 10**3, 1])); s = np.empty(len(pk)); s[o] = near(pk[o], B); st = np.full(len(P), 99.); st[k] = s; st = np.minimum(st, roof); i = 0
    for set_, tag, half, l, p, w_ in far:
        j = slice(i, i+len(p)); i += len(p); kk = hall[j] >= 0
        if not kk.any(): continue
        d = np.maximum(st[j][kk]-half, 0); side = np.maximum(np.minimum(wall[j][kk], floor[j][kk])-half, 0); hs = np.array([name(V[h][0]) for h in hall[j][kk]]); q = p[kk]; sf = next((t for r, t in SAFE if re.search(r, tag)), None)
        for h in dict.fromkeys(map(str, hs)):
            m = hs == h; free = (d > LIM[0]) & m; v = l*np.array([m.sum(), *[((d > c) & m).sum() for c in LIM], (free & (side > .5)).sum()]); T[(set_, h)] += v; r = np.nonzero(free & (side > .5))[0]
            for c in np.split(r, np.nonzero(np.diff(r) > 1)[0]+1) if len(r) else ():
                u = q[c[-1]]-q[c[0]]; u = u/(np.linalg.norm(u) or 1)*l/2; a, b, m_ = q[c[0]]-u, q[c[-1]]+u, float(np.minimum(d, side)[c].max())
                if SP and SP[-1][:3] == [set_, tag, h] and np.linalg.norm(SP[-1][6]-a) < .75: SP[-1][3] += l*len(c); SP[-1][4] = max(SP[-1][4], m_); SP[-1][6] = b
                else: SP.append([set_, tag, h, l*len(c), m_, a, b, w_, sf])
            if sf: w = W.setdefault((set_, sf, tag, h), [np.zeros(6), 0., []]); w[0] += v; w[1] = max(w[1], d[m].max()); w[2] += list(q[free])
    return T, W, SP
def write(T, W, SP, out):
    f = lambda v: f'{v:.0f}'; q = lambda p: '('+', '.join(f'{v:.1f}' for v in p)+')'
    with open(out, 'w', newline='', encoding='utf-8-sig') as h:
        w = csv.writer(h); w.writerow(['part', 'set', 'hall', 'circuit', 'tag', 'm in the hall', *[f'm, no steel or roof within {v:g} m' for v in LIM], 'm, also no wall or floor within 0.5 m', 'largest distance m', 'from', 'to', 'kg a metre, assumed', 'tray width m', 'safety'])
        for s in 'ET': w.writerow(['sum', s, 'all halls', '', '', *map(f, sum(v for (a, _), v in T.items() if a == s)), '', '', '', '', '', ''])
        for (s, n), t in sorted(T.items(), key=lambda r: (r[0][0], -r[1][5])): w.writerow(['hall', s, n, '', '', *map(f, t), '', '', '', '', '', ''])
        for s, tag, n, l, m, a, b, w_, sf in sorted(SP, key=lambda r: (r[0], -r[3])):
            if l >= .5: kd, kg = next((k, g) for p, k, g in NET if tag.startswith(p)); w.writerow(['needs a bracket', s, n, sf or kd, tag, '', '', '', '', '', f'{l:.1f}', f'{m:.1f}', q(a), q(b), f'{kg:.0f}', f'{w_:.2f}', 'yes' if sf else 'no'])
        for (s, c, tag, n), (t, m, p) in sorted(W.items(), key=lambda r: (r[0][0], r[0][1], -r[1][0][1])):
            if t[1] >= .5: p = np.array(p); w.writerow(['safety', s, n, c, tag, *map(f, t), f'{m:.1f}', q(p[0]), q(p[np.argmax(np.linalg.norm(p-p[0], axis=1))]), '', '', 'yes'])
if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/routes'; T, W, SP = main(src, [(s, f'{HERE}/routes/{s}.json') for s in 'ET']); write(T, W, SP, f'{HERE}/schedules/E_no_steel.csv')
    for s in 'ET': print(s, 'm in halls, no steel within 0.5, 1, 2, 4 m, of 0.5 also no wall or floor:', *[f'{v:.0f}' for v in sum(v for (a, _), v in T.items() if a == s)])
