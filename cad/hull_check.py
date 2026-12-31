"""Every pipe, duct and cable against the hull of the 3D model (perihelion_collider.glb).   run: python hull_check.py [M P F E T C]
A point is outside if nothing of the hull lies above it, or nothing below it, within 1 m round it. The open mouth of a hangar counts as inside: roof above, floor below. Writes schedules/hull_check.csv."""
import sys, json, csv, collections, os, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); C_ = 1.0
def grid():
    m = trimesh.load(HERE+'/../bevy_demo/assets/ships/perihelion_collider.glb').to_geometry(); t = m.triangles; T = np.stack([t[:, :, 0], -t[:, :, 2], t[:, :, 1]], 2); out = {}
    def lay(a, b, c):
        """highest and lowest c of the hull in each cell of a, b"""
        hi, lo = {}, {}
        for tr in T:
            P = tr[:, (a, b, c)]; i0, j0 = np.floor(P[:, :2].min(0)/C_).astype(int); i1, j1 = np.floor(P[:, :2].max(0)/C_).astype(int); X = (np.arange(i0, i1+1)+.5)*C_; Y = (np.arange(j0, j1+1)+.5)*C_
            gx, gy = np.meshgrid(X, Y, indexing='ij'); A, B, D = P; den = (B[1]-D[1])*(A[0]-D[0])+(D[0]-B[0])*(A[1]-D[1])
            if abs(den) < 1e-9: pts = P
            else:
                u = ((B[1]-D[1])*(gx-D[0])+(D[0]-B[0])*(gy-D[1]))/den; v = ((D[1]-A[1])*(gx-D[0])+(A[0]-D[0])*(gy-D[1]))/den; w = 1-u-v; k = (u >= -.02) & (v >= -.02) & (w >= -.02); pts = np.vstack([P, np.stack([gx[k], gy[k], (u*A[2]+v*B[2]+w*D[2])[k]], 1)])
            for x, y, z in pts:
                q = (int(np.floor(x/C_)), int(np.floor(y/C_)))
                if z > hi.get(q, -1e9): hi[q] = z
                if z < lo.get(q, 1e9): lo[q] = z
        return hi, lo
    return lay(0, 1, 2), None
def out(p, G, tol=.25):
    (h, l), _ = G; i, j = int(np.floor(p[0]/C_)), int(np.floor(p[1]/C_)); q = [(i+a, j+b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (i+a, j+b) in h]
    if not q: return 99.
    d = max(p[2]-max(h[k] for k in q), min(l[k] for k in q)-p[2]); return d if d > tol else 0.
if __name__ == '__main__':
    G = grid(); rows = []; n = collections.Counter(); bad = collections.Counter()
    for L in (sys.argv[1:] or 'MPFETC'):
        f = f'{HERE}/routes/{L}.json'
        for r in json.load(open(f)) if os.path.exists(f) else []:
            n[L] += 1; w = (0., None); m = 0.; R = (r.get('d') or r.get('h') or 0.)/2
            for a, b in zip(r['pts'], r['pts'][1:]):
                a, b = np.array(a[:3], float), np.array(b[:3], float); k = max(1, int(np.ceil(np.abs(b-a).max()/2)))
                for i in range(k):
                    p = a+(b-a)*(i+.5)/k; d = out(p, G)
                    if d: m += np.linalg.norm(b-a)/k
                    if d > w[0]: w = (d, p)
            if w[0]: bad[L] += 1; rows.append((L, r.get('tag', ''), r.get('sys', ''), round(m, 1), 'no hull there' if w[0] == 99 else round(w[0], 2), *[round(float(q), 2) for q in w[1]]))
    rows.sort(key=lambda r: (r[0], -r[3])); csv.writer(open(HERE+'/schedules/hull_check.csv', 'w', newline='')).writerows([('set', 'tag', 'system', 'metres outside', 'most, m', 'x', 'y', 'z')]+rows); print({L: (bad[L], n[L]) for L in n}); g = collections.defaultdict(lambda: [0, 0.])
    for r in rows: g[r[0], r[2]][0] += 1; g[r[0], r[2]][1] += r[3]
    [print(k, v[0], 'runs', round(v[1]), 'm') for k, v in sorted(g.items(), key=lambda q: -q[1][1])[:40]]
