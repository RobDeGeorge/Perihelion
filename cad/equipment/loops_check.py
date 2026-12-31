"""Pipes of condenser water and ammonia as loops.py lays them, against everything solid: the machines of this folder (STEP files in ship axes) and the steel of the drawings. Each pipe counts with its insulation, as straight pieces.
Writes loops_hits.csv: 'hit' = both in one place, 'near' = gap under 50 mm.   usage: ROUTES=folder of the routes  python loops_check.py [files]"""
from kit import *
import json, glob, ship, multiprocessing as mp
D_ = os.environ.get('ROUTES') or f'{HERE}/../routes'; NEAR = .05
def runs():
    import loops; return [dict(sys=n, tag='', pts=P, d=d) for n, t, P, d in loops.ways()]
def pieces():
    o = []
    for r in runs():
        for a, b in zip(r['pts'], r['pts'][1:]):
            if math.dist(a, b) > 1e-3: e = r['d']/2; o.append((r['sys'], a, b, e, [min(u, v)-e-NEAR for u, v in zip(a, b)]+[max(u, v)+e+NEAR for u, v in zip(a, b)]))
    return o
def look(f):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; from OCP.STEPCAFControl import STEPCAFControl_Reader
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); P = pieces(); o = {}; n = 0; lo, hi = [1e9]*3, [-1e9]*3; nm = os.path.basename(f)[:-5]
    while e.More():
        x = e.Current(); e.Next(); n += 1; q = ship.bb(x); lo = [min(a, b) for a, b in zip(lo, q[:3])]; hi = [max(a, b) for a, b in zip(hi, q[3:])]
        for t, a, b, rad, w in P:
            if any(w[k] > q[k+3] or w[k+3] < q[k] for k in range(3)): continue
            g = gap(cyl(a, b, rad), x)
            if g < NEAR: c = [round((max(w[k], q[k])+min(w[k+3], q[k+3]))/2, 2) for k in range(3)]; k = (t, nm); o[k] = min(o.get(k, (9., 0, 0)), (round(g, 3), [round(v, 2) for v in (*a, *b)], [round(v, 2) for v in q]))
    return nm, n, [round(v, 1) for v in (*lo, *hi)], o
def steel():
    from pipes_check import steel as st; P = pieces(); o = {}
    for nm, q, x in st([p[4] for p in P]):
        for t, a, b, rad, w in P:
            if any(w[k] > q[k+3] or w[k+3] < q[k] for k in range(3)): continue
            g = gap(cyl(a, b, rad), x)
            if g < NEAR: k = (t, 'steel '+nm); o[k] = min(o.get(k, (9., 0, 0)), (round(g, 3), [round(v, 2) for v in (*a, *b)], [round(v, 2) for v in q]))
    return o
if __name__ == '__main__':
    F = sys.argv[1:] or sorted((f for f in glob.glob(f'{HERE}/step/*.step') if '/loops_' not in f), key=lambda f: -os.path.getsize(f)); A = {}
    with mp.get_context('fork').Pool(4) as p:
        s = p.apply_async(steel)
        for nm, n, b, o in p.imap_unordered(look, F): print(f'{nm}: {n} solids, {b}, {len(o)} hits or near', flush=True); A.update(o)
        A.update(s.get())
    with open(f'{HERE}/loops_hits.csv', 'w', newline='') as f:
        c = csv.writer(f); c.writerow(['pipe', 'meets', 'what', 'gap m', 'piece of the pipe', 'box of the solid'])
        for (t, m), (g, a, q) in sorted(A.items()): c.writerow([t, m, 'hit' if g < 1e-4 else 'near', g, a, q]); print('hit ' if g < 1e-4 else 'near', t, '|', m, g, a, q)
    print('done')
