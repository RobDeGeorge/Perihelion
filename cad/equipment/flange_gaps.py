"""Compares the flanges of the machines (*_connections.csv) with the drawn routes (cad/routes/*.json) of the matching system.
Writes flange_gaps.csv: state "meets" (a pipe ends at the flange, within 20 mm, or runs through it; a flange "into the riser" may lie on its shell), "gap" (nearest pipe of that system within 30 m) or "no line" (none within 30 m)."""
import csv, json, numpy as np
R = []
for s in 'PMF':
    for q in json.load(open(f'../routes/{s}.json')): R.append((s, q['sys'], q['tag'], np.array(q['pts'], float), q.get('d') or max(q['w'], q['h'])))
CHW = {n: [r for r in R if r[1] == 'chilled water '+n and r[4] >= .13] for n in ('flow', 'return')}
def lines(f, tag, n):
    """the routes that may serve this flange"""
    pick = lambda *names: [r for r in R if r[1] in names]
    if n.startswith('Power') or f == 'fuel_cells': return None
    if n.startswith('Chilled'): return CHW['return' if ' in' in n else 'flow']                  # the return main feeds the chiller
    if n.startswith(('Condenser', 'Cooling')): return pick('cooling water flow' if ' in' in n else 'cooling water return', 'condenser water')
    if tag.startswith('FP'): return pick('fire main', 'fire tank pipe', 'fire tanks', 'fire water, pumped')
    if f == 'helium': return pick('helium return') if 'return' in n else pick('helium high pressure') if '1,600' in n else pick('helium cold')
    if f == 'tanks': return pick('hydrogen vent', 'oxygen vent') if 'vent' in n else pick('liquid hydrogen', 'liquid oxygen')
    if 'iquid hydrogen' in n: return pick('liquid hydrogen')
    if 'iquid oxygen' in n: return pick('liquid oxygen')
    return pick('oxygen gas') if tag.startswith('O') else pick('hydrogen gas')
def near(p, L):
    b = None
    for r in L:
        a = r[3][:-1]; d = r[3][1:]-a; t = np.clip(((p-a)*d).sum(1)/np.maximum((d*d).sum(1), 1e-9), 0, 1); q = a+d*t[:, None]; e = np.linalg.norm(q-p, axis=1); k = e.argmin()
        if b is None or e[k] < b[0]: b = (float(e[k]), r, q[k])
    return b
def table():
    out = []
    for f in ('chillers', 'helium', 'pumps', 'tanks'):
        for r in list(csv.reader(open(f'{f}_connections.csv')))[1:]:
            L = lines(f, r[0], r[1])
            if L is None: continue
            p = np.array([float(v) for v in r[2:5]]); b = near(p, L)
            if b is None or b[0] > 30: out.append([r[0], r[1], *r[2:5], 'no line', '', '', '', '', '', '']); continue
            out.append([r[0], r[1], *r[2:5], 'meets' if b[0] < (b[1][4]/2 if 'into the riser' in r[1] else .02) else 'gap', f'{b[0]:.2f}', b[1][1], b[1][2], *(f'{v:.2f}' for v in b[2])])
    return out
if __name__ == '__main__':
    T = table(); csv.writer(open('flange_gaps.csv', 'w'), lineterminator='\n').writerows([['tag', 'connection', 'x', 'y', 'z', 'state', 'gap m', 'nearest line', 'its tag', 'x there', 'y there', 'z there'], *T])
    from collections import Counter
    for k, v in sorted(Counter((t[1][:34], t[5]) for t in T).items()): print(*k, v)
    print(Counter(t[5] for t in T))
    for t in T:
        if t[5] == 'gap' and float(t[6]) < 2.2: print(*t)
