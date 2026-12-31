"""The stands, masts and brackets under the cooling loops (set S, S_pipe_steel.csv, sheet S-165) against machines, pipes of all sets, the loops themselves and the steel of the halls.
Writes loops_steel_hits.csv: 'hit' = both in one place, 'near' = gap under 50 mm. Each piece counts as a full square box from end to end.
usage: ROUTES=folder of the routes  STEEL=S_pipe_steel.csv  python loops_steel_check.py"""
import csv, glob, json, math, multiprocessing as mp, os, sys
import numpy as np
from kit import cyl, gap, prism
import ship
from loops_check import runs, HERE
D_ = os.environ.get('ROUTES') or f'{HERE}/../routes'; NEAR = .05
def bar(a, b, w, h):
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.linalg.norm(b-a); v = np.array((1., 0, 0)) if np.hypot(*u[:2]) < .01 else np.array((-u[1], u[0], 0))/np.hypot(*u[:2]); n = np.cross(u, v); return prism([tuple(a+s*v*w/2+t*n*h/2) for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))], tuple(b-a))
def steel():
    o = []
    for q in csv.DictReader(open(os.environ.get('STEEL') or f'{HERE}/../schedules/S_pipe_steel.csv', encoding='utf-8-sig')):
        a, b, w = [float(q[k]) for k in ('x0', 'y0', 'z0')], [float(q[k]) for k in ('x1', 'y1', 'z1')], float(q['width m']); o.append((f"{q['mark']} {q['for']} at {a[0]:.2f} {a[1]:.2f}", a, b, w, [min(u, v)-w/2-NEAR for u, v in zip(a, b)]+[max(u, v)+w/2+NEAR for u, v in zip(a, b)]))
    return o
def apart(w, q): return any(w[k] > q[k+3] or w[k+3] < q[k] for k in range(3))
def look(f):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); o = {}; nm = os.path.basename(f)[:-5]; P = steel()
    while e.More():
        x = e.Current(); e.Next(); q = ship.bb(x)
        for t, a, b, w, bx in P:
            if apart(bx, q): continue
            g = gap(bar(a, b, w, w), x)
            if g < NEAR: o[t, nm] = min(o.get((t, nm), (9., 0)), (round(g, 3), [round(v, 2) for v in q]))
    return o
def lines(_):
    o = {}; P = steel()
    def test(nm, a, b, w, h, rnd):
        m = max(w, h)/2; q = [min(u, v)-m for u, v in zip(a, b)]+[max(u, v)+m for u, v in zip(a, b)]
        for t, c, d, s, bx in P:
            if apart(bx, q): continue
            g = gap(bar(c, d, s, s), cyl(a, b, m) if rnd else bar(a, b, w, h))
            if g < NEAR: o[t, nm] = min(o.get((t, nm), (9., 0)), (round(g, 3), [round(v, 2) for v in (*a, *b)]))
    for r in runs():
        for a, b in zip(r['pts'], r['pts'][1:]): math.dist(a, b) > 1e-3 and test('loop '+r['sys'], a, b, r['d'], r['d'], True)
    for f in ('P', 'M', 'E', 'F', 'T', 'S', 'S_halls'):
        for r in json.load(open(f'{D_}/{f}.json')):
            for a, b in zip(r['pts'], r['pts'][1:]):
                if math.dist(a, b) > 1e-3: test(f"set {f} {r.get('tag') or ''} {r.get('sys') or ''}", a, b, r.get('d') or r['w'], r.get('d') or r['h'], bool(r.get('d')))
    return o
if __name__ == '__main__':
    F = sorted((f for f in glob.glob(f'{HERE}/step/*.step') if '/loops_' not in f), key=lambda f: -os.path.getsize(f)); A = {}
    with mp.get_context('fork').Pool(4) as p:
        l = p.apply_async(lines, (0,)); [A.update(o) for o in p.imap_unordered(look, F)]; A.update(l.get())
    with open(f'{HERE}/loops_steel_hits.csv', 'w', newline='') as f:
        c = csv.writer(f); c.writerow(['steel', 'meets', 'what', 'gap m', 'box or piece of the other'])
        for (t, m), (g, q) in sorted(A.items()): c.writerow([t, m, 'hit' if g < 1e-4 else 'near', g, q]); print('hit ' if g < 1e-4 else 'near', t, '|', m, g, q)
    print(len(steel()), 'pieces of steel,', len(F), 'files, done')
