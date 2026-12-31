"""Is every pipe really open? Five straight lines through each connection into the machine: how far until the first wall. Finds a pipe that ends at a closed shell or beside its vessel.
usage: python open_pipes.py      tanks and generator sets; the lead exchangers and the dump valves check themselves in their own scripts. Not for pumps, chillers, fuel cells and helium machines: bought machines, drawn as outsides only, their inside is not in the model"""
from kit import *
import sys
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector; from OCP.gp import gp_Lin
from OCP.STEPControl import STEPControl_Reader
BAD = []
def free(shape, p, d, r, L):
    """metres from p along d until the first wall, the shortest of five lines, L if none"""
    d = tuple(float(v) for v in d); m = math.hypot(*d); d = tuple(v/m for v in d); a = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); u = (d[1]*a[2]-d[2]*a[1], d[2]*a[0]-d[0]*a[2], d[0]*a[1]-d[1]*a[0]); m = math.hypot(*u); u = tuple(v/m for v in u); w = (d[1]*u[2]-d[2]*u[1], d[2]*u[0]-d[0]*u[2], d[0]*u[1]-d[1]*u[0]); X = IntCurvesFace_ShapeIntersector(); X.Load(shape, 1e-6); o = []
    for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        q = tuple(p[k]+r*(i*u[k]+j*w[k]) for k in range(3)); X.Perform(gp_Lin(pt(q), gp_Dir(*d)), 0., L*K); o.append(min([X.WParameter(n+1)/K for n in range(X.NbPnt())]+[L]))
    return min(o)
def look(what, shape, p, d, dn, need, L=40.): f = free(shape, p, d, .3*dn, L); ok = f > need; print('  ', 'ok  ' if ok else 'FAIL', f'{what}: open for {f:.2f} m, has to be over {need:.2f}', flush=True); ok or BAD.append(what)
def main():
    import csv, os
    R = list(csv.DictReader(open(f'{HERE}/tanks_connections.csv'))); files = {t: f'tank_{t}' for t in {r['tag'] for r in R}}; got = {}
    for r in R:
        t = r['tag']; f = f'{HERE}/step/tank_{t}.step'
        if not os.path.exists(f): f = next((f'{HERE}/step/{n}' for n in ('tank_OT-32_lower.step', 'tank_OT-32_upper.step', 'tank_OT-21.step') if n[5:10] == t[:5] and ('OT-21' in n or True)), None)
        fs = [f] if f and t in f else [f'{HERE}/step/{n}' for n in os.listdir(f'{HERE}/step') if n.startswith('tank_'+t[:5])]
        for g in fs:
            if g not in got: q = STEPControl_Reader(); q.ReadFile(g); q.TransferRoots(); got[g] = q.OneShape()
        s = compound([got[g] for g in fs]); p = [float(r[k]) for k in 'xyz']; d = [-float(r['dir '+k]) for k in 'xyz']; look(f"{t} {r['connection']} DN{r['DN']}", s, [a+b*.002 for a, b in zip(p, d)], d, float(r['DN'])/1e3, .15 if 'cold vent' in r['connection'] else 3.)
    import gas_loop as G; L = []
    add = lambda n, s, m, at=None, c=None: L.append((n, compound([s.Moved(TopLoc_Location(t)) for t in at]) if at else s)); G.vessel(add); G.ducts(add); S = compound([s for _, s in L])
    for k, x, y in (('turbine', G.XT, 0.), ('source', G.XR, 0.)):
        P = G.HOT[k]; e = P[-1]; look(f'generator set, hot duct {k}, from the flange to its bend', S, (e[0], e[1]-.001 if e[1] < P[1][1] else e[1]+.001, e[2]), [a-b for a, b in zip(P[1], e)], .40, math.dist(P[1], e)*.92); look(f'generator set, hot duct {k}, from its bend into the vessel', S, (P[0][0], -1.6, P[0][2]), (0, 1, 0), .40, .10)
    print('failed:', BAD or 'none'); sys.exit(len(BAD))
if __name__ == '__main__': main()
