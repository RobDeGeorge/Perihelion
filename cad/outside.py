"""Outside views of the ship as true line drawings: every edge of the hull model that can be seen from one side, with hidden lines removed.
lines(axis, sign) -> array of segments (n, 2, 2) in view metres. The result is kept in outside_<view>.npz, rebuilt when the hull changes."""
import os, hashlib, numpy as np, trimesh, geom as G
HERE = os.path.dirname(os.path.abspath(__file__)); STEP = .16           # depth grid, m
PROJ = {(0, 1): lambda p: np.stack([p[..., 1], p[..., 2]], -1), (2, 1): lambda p: np.stack([p[..., 1], -p[..., 0]], -1), (2, -1): lambda p: np.stack([p[..., 1], p[..., 0]], -1), (1, 1): lambda p: np.stack([-p[..., 0], p[..., 2]], -1), (1, -1): lambda p: np.stack([p[..., 0], p[..., 2]], -1)}
def lines(axis, sg, least=.55):
    src = f'{G.SRC}/perihelion_lod1.glb'; key = hashlib.sha1(open(src, 'rb').read()+open(__file__, 'rb').read()).hexdigest()[:12]; f = f'{HERE}/outside_{axis}{"p" if sg > 0 else "n"}.npz'
    if os.path.exists(f):
        q = np.load(f)
        if str(q['key']) == key: return q['s'].astype(float)
    s = trimesh.load(src, process=False); T = []
    for n in s.graph.nodes_geometry:
        if 'Dressing' in n: continue
        m, g = s.graph[n]; q = s.geometry[g]; T.append(trimesh.transform_points(q.vertices, m)[q.faces])
    T = np.concatenate(T); T = np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(N, axis=1); T, N = T[A > 1e-6], N[A > 1e-6]/A[A > 1e-6, None]
    P = PROJ[axis, sg](T); D = T[..., axis]*sg; o = P.reshape(-1, 2).min(0)-1; W, H = (np.ceil((P.reshape(-1, 2).max(0)+1-o)/STEP)).astype(int); Z = np.full((H, W), -1e9, 'f4'); front = N[:, axis]*sg > 1e-4
    for p, d in zip(((P-o)/STEP)[front], D[front]):                      # depth of the nearest surface at every grid point
        x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)+1; X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); (ax, ay), (bx, by), (cx, cy) = p; k = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(k) < 1e-9: continue
        u = ((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/k; v = ((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/k; w = 1-u-v; i = (u >= -.02) & (v >= -.02) & (w >= -.02); z = np.where(i, u*d[0]+v*d[1]+w*d[2], -1e9); Z[y0:y1, x0:x1] = np.maximum(Z[y0:y1, x0:x1], z)
    ids = np.unique((T.reshape(-1, 3)*50).round().astype(np.int64), axis=0, return_inverse=True); V = ids[0]/50.; F = ids[1].reshape(-1, 3); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); fi = np.tile(np.arange(len(F)), 3); r = np.lexsort((E[:, 1], E[:, 0])); E, fi = E[r], fi[r]; first = np.r_[True, (E[1:] != E[:-1]).any(1)]; st = np.flatnonzero(first); cnt = np.diff(np.r_[st, len(E)])
    a, b = E[st].T; n0 = N[fi[st]]; n1 = N[fi[np.minimum(st+1, len(E)-1)]]; two = cnt == 2; dot = (n0*n1).sum(1); f0, f1 = n0[:, axis]*sg > 1e-4, n1[:, axis]*sg > 1e-4; keep = np.where(two, ((dot < .93) & (f0 | f1)) | (f0 != f1), f0 | (cnt > 2)); a, b = a[keep], b[keep]
    p, q = PROJ[axis, sg](V[a]), PROJ[axis, sg](V[b]); dp, dq = V[a][:, axis]*sg, V[b][:, axis]*sg; L = np.linalg.norm(q-p, axis=1); ok = (L > least) & (a != b); out = []
    for p, q, dp, dq, L in zip(p[ok], q[ok], dp[ok], dq[ok], L[ok]):
        n = max(3, int(L/.4)); t = (np.arange(n)+.5)/n; c = p+(q-p)*t[:, None]; z = dp+(dq-dp)*t; nr = np.array((-(q-p)[1], (q-p)[0]))/L*STEP*1.5; vis = np.zeros(n, bool)
        for k in (0, 1, -1): g = ((c+nr*k-o)/STEP).astype(int); vis |= Z[g[:, 1].clip(0, H-1), g[:, 0].clip(0, W-1)] < z+.30
        e = np.flatnonzero(np.diff(np.r_[False, vis, False].astype(int)))
        for i, j in zip(e[::2], e[1::2]):
            if (j-i)/n*L > least*.7: out.append((p+(q-p)*i/n, p+(q-p)*j/n))
    S = np.unique(np.sort(np.array(out).round(2), axis=1) if False else np.array(out).round(2), axis=0); np.savez_compressed(f, s=S.astype('f4'), key=key); print('outside view', axis, sg, len(S), 'lines', flush=True); return S
