"""Room in the lead halls: a map of cells of 0.2 m, for each the distance to the nearest solid (machines from their STEP files, blower sets, bottles, pipes of all sets, cooling loops, stands, steel of the halls). For lead_gas_pipes.py.
usage: ROUTES=folder STEEL=S_pipe_steel.csv python lead_gas_space.py folder   writes space_fore.npy and space_aft.npy into the folder"""
import glob, json, math, multiprocessing as mp, os, sys, numpy as np
from kit import *
import ship, lead_gas
from loops_steel_check import bar, steel, runs, D_
C_ = .2; BOX = dict(fore=((37.4, -345.5, -23.9), (82.9, -304.2, 23.9)), aft=((37.4, -383.9, -23.9), (82.9, -354.5, 23.9)))
def shape_(b): lo, hi = BOX[b]; return tuple(int(math.ceil((h-l)/C_)) for l, h in zip(lo, hi))
def cells(s):
    """cells that the surface of a body touches, by bay"""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh; from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_FACE; from OCP.TopoDS import TopoDS; from OCP.BRep import BRep_Tool; from OCP.TopLoc import TopLoc_Location as TL
    BRepMesh_IncrementalMesh(s, 30., False, .3); e = TopExp_Explorer(s, TopAbs_FACE); o = {b: set() for b in BOX}; F = getattr(TopoDS, 'Face_s', None) or TopoDS.Face
    while e.More():
        l = TL(); t = BRep_Tool.Triangulation_s(F(e.Current()), l); e.Next()
        if t is None: continue
        T = l.Transformation(); V = np.array([[(q := t.Node(i).Transformed(T)).X(), q.Y(), q.Z()] for i in range(1, t.NbNodes()+1)])/K; I = np.array([t.Triangle(i).Get() for i in range(1, t.NbTriangles()+1)])-1
        for a, b, c in V[I]:
            n = max(1, int(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/.1)+1); u, v = np.meshgrid(np.arange(n+1)/n, np.arange(n+1)/n); m = u+v <= 1+1e-9; P = a+np.outer(u[m], b-a)+np.outer(v[m], c-a)
            for k, (lo, hi) in BOX.items(): J = np.floor((P-lo)/C_).astype(int); J = J[((J >= 0) & (J < shape_(k))).all(1)]; o[k].update(map(tuple, np.unique(J, axis=0)))
    return o
def out(q): return all(any(q[k+3] < lo[k] or q[k] > hi[k] for k in range(3)) for lo, hi in BOX.values())
def join(L): return {b: np.array(sorted(set().union(*[o[b] for o in L])), int).reshape(-1, 3) for b in BOX}
def file(f):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); L = []
    while e.More():
        x = e.Current(); e.Next()
        if not out(ship.bb(x)): L.append(cells(x))
    return join(L)
def lines(_):
    L = []; R = [(r['pts'], r['d'], r['d'], True) for r in runs()]+[([a, b], w, w, False) for _, a, b, w, _ in steel()]
    for f in ('P', 'M', 'E', 'F', 'T', 'S', 'S_halls'): R += [(r['pts'], r.get('d') or r['w'], r.get('d') or r['h'], bool(r.get('d'))) for r in json.load(open(f'{D_}/{f}.json')) if not str(r['sys']).startswith(('CWH', 'JHW')) and not (r.get('tag') or '').startswith(('CWH', 'JHW'))]
    for P, w, h, rnd in R:
        for a, b in zip(P, P[1:]):
            if math.dist(a, b) < 1e-3: continue
            x = cyl(a, b, w/2) if rnd else bar(a, b, w, h)
            if not out(ship.bb(x)): L.append(cells(x))
    return join(L)
if __name__ == '__main__':
    from scipy.ndimage import distance_transform_edt as edt
    F = sorted((f for f in glob.glob(f'{HERE}/step/*.step') if '/loops_' not in f and 'lead_gas_pipes' not in f), key=lambda f: -os.path.getsize(f))
    with mp.get_context('fork').Pool(4) as p: l = p.apply_async(lines, (0,)); L = list(p.imap_unordered(file, F))+[l.get()]
    for b in BOX:
        g = np.zeros(shape_(b), bool)
        for o in L: J = o[b]; g[J[:, 0], J[:, 1], J[:, 2]] = True
        d = edt(~g)*C_; np.save(f'{sys.argv[1]}/space_{b}.npy', d.astype(np.float32)); print(b, g.shape, f'{g.mean():.3f} touched')
        lo = BOX[b][0]; z0, z1 = [int((z-lo[2])/C_) for z in (-20., 13.)]; m = d[:, :, z0:z1].min(2); print('   free all the way from z -20 to 13, at least 0.5 m round:'); k = np.argwhere(m >= .5); print('   ', sorted({(round(lo[0]+i*C_, 0), round(lo[1]+j*C_, 0), ) for i, j in k})[:120])
