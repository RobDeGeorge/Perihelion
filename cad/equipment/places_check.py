"""Emergency blowers and argon bottles (lead_gas.py), and the pylon spar, against the machines of this folder, pipes of all sets, cooling loops, their stands and the hall steel.
Boxes and cylinders; prints hits and gaps under 50 mm.   usage: ROUTES=folder  STEEL=S_pipe_steel.csv  python places_check.py [spar | pipes | fittings]   (pipes: the gas pipes of lead_gas_pipes.py, each leg as a cylinder with its insulation; fittings: rods, posts, argon valves and drains of lead_gas_fittings.py)"""
import glob, json, math, multiprocessing as mp, os, sys
from kit import cyl, gap
from loops_steel_check import HERE, D_, bar, steel, runs, apart
import ship
NEAR = .05
import lead_gas
B = [] if 'spar' in sys.argv else __import__('lead_gas_pipes').simple_parts() if 'pipes' in sys.argv else __import__('lead_gas_fittings').simple_parts() if 'fittings' in sys.argv else lead_gas.ship_parts()
SP = [(f"spar {r['tag']} {r['sys']}", bar(a, b, r['w'], r['h'])) for r in json.load(open(f'{D_}/S_halls.json')) if 'spar' in r['sys'].lower() for a, b in zip(r['pts'], r['pts'][1:])]
if 'spar' in sys.argv: B = SP; NEAR = .05
Q = [[v-NEAR if k < 3 else v+NEAR for k, v in enumerate(ship.bb(x))] for _, x in B]
def test(o, nm, q, f):
    x = None
    for (t, b), w in zip(B, Q):
        if apart(w, q): continue
        x = x or f(); g = gap(b, x)
        if g < NEAR: o[t, nm] = min(o.get((t, nm), (9., 0)), (round(g, 3), [round(v, 2) for v in q]))
def look(f):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); o = {}
    while e.More(): x = e.Current(); e.Next(); test(o, os.path.basename(f)[:-5], ship.bb(x), lambda: x)
    return o
def lines(_):
    o = {}; L = [('loop '+r['sys'], r['pts'], r['d'], r['d'], True) for r in runs()]+[('stand '+t, [a, b], w, w, False) for t, a, b, w, _ in steel()]
    for f in ('P', 'M', 'E', 'F', 'T', 'S', 'S_halls'): L += [(f"set {f} {r.get('tag') or ''} {r.get('sys') or ''}", r['pts'], r.get('d') or r['w'], r.get('d') or r['h'], bool(r.get('d'))) for r in json.load(open(f'{D_}/{f}.json'))]
    for nm, P, w, h, rnd in L:
        for a, b in zip(P, P[1:]):
            if math.dist(a, b) < 1e-3 or ('spar' in sys.argv and nm.startswith('set')): continue
            x = cyl(a, b, w/2) if rnd else bar(a, b, w, h); test(o, nm, ship.bb(x), lambda: x)
    return o
if __name__ == '__main__':
    F = sorted((f for f in glob.glob(f'{HERE}/step/*.step') if '/loops_' not in f and '/lead_gas_pipes' not in f and '/lead_gas_fittings' not in f and ('pipes' in sys.argv or 'fittings' in sys.argv or '/lead_gas' not in f)), key=lambda f: -os.path.getsize(f)); A = {}
    with mp.get_context('fork').Pool(4) as p: l = p.apply_async(lines, (0,)); [A.update(o) for o in p.imap_unordered(look, F)]; A.update(l.get())
    for (t, m), (g, q) in sorted(A.items()): print('hit ' if g < 1e-4 else 'near', t, '|', m, g, q)
    print(len(B), 'bodies,', len(F), 'files, done')
