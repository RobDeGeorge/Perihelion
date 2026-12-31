"""Is a way free? Compares lines that are to be drawn with the routes of all sets, the collision models of the halls, the rooms and the hull.
    hits(pts, d)     -> [(what, m of free space, x, y, z)], negative or small values first; routes, models and rooms within `gap` m
Used while a line is laid out; nothing of it runs in plumb.py or fire.py.   python pf_free.py x,y,z x,y,z ... d"""
import functools, glob, json, math, os, sys
import numpy as np
import sheet as K; from sheet import *
HALLS = [os.path.basename(f)[9:-13] for f in glob.glob(f'{K.PLAN_DIR}/interior_*_collider.glb')]
CORR = [os.path.basename(f)[:-13] for f in glob.glob(f'{K.PLAN_DIR}/corridors_*_collider.glb')]
@functools.lru_cache(None)
def tris():
    import trimesh; T, W = [], []
    for n in HALLS: 
        try: import arch_tanks as TK; m = TK.mesh(n)
        except Exception as e: print('no mesh', n, e); continue
        T.append(np.asarray(m.triangles, np.float32)); W += [n]*len(T[-1])
    T = np.concatenate(T); W = np.array(W); return T, T.min(1), T.max(1), W
@functools.lru_cache(None)
def segs():
    A, B, H, W = [], [], [], []
    for s in 'SMPFET':
        for r in json.load(open(f'{HERE}/routes/{s}.json')):
            q = r.get('d'); w, h = (q, q) if q else (r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]): A.append(a); B.append(b); H.append((w/2, h/2)); W.append((s, r['sys'], r['tag'], w, h))
    return np.array(A), np.array(B), np.array(H), W
def ptri(P, t):
    """distance of points P (n,3) from triangles t (m,3,3): least over the points for each triangle"""
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; ab, ac = b-a, c-a; out = np.full(len(t), 1e9); n = np.cross(ab, ac); L = np.linalg.norm(n, axis=1); ok = L > 1e-9; nn = n/np.maximum(L, 1e-9)[:, None]
    for p in P:
        d = np.full(len(t), 1e9)
        for u, v in ((a, b), (b, c), (c, a)): e = v-u; k = np.clip(((p-u)*e).sum(1)/np.maximum((e*e).sum(1), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(u+e*k[:, None]-p, axis=1))
        h = ((p-a)*nn).sum(1); q = p-nn*h[:, None]; s = [(np.cross(v-u, q-u)*nn).sum(1) >= 0 for u, v in ((a, b), (b, c), (c, a))]; ins = ok & s[0] & s[1] & s[2]; d[ins] = np.minimum(d[ins], abs(h[ins])); out = np.minimum(out, d)
    return out
def ss(a, b, c, d):
    """distance of segment a-b from many segments c-d, and the place on a-b"""
    k = np.linspace(0, 1, max(2, int(math.dist(a, b)/.05)+1)); P = np.array(a)+np.outer(k, np.subtract(b, a)); e = d-c; L = np.maximum((e*e).sum(1), 1e-12); best = np.full(len(c), 1e9); at = np.zeros((len(c), 3)); vec = np.zeros((len(c), 3))
    for p in P: t = np.clip(((p-c)*e).sum(1)/L, 0, 1); q = c+e*t[:, None]-p; r = np.linalg.norm(q, axis=1); m = r < best; best[m] = r[m]; at[m] = p; vec[m] = q[m]
    return best, at, vec
def hits(pts, d, gap=.05, skip=(), mesh=True, rooms=True, routes=True):
    load(); o = {}
    def add(k, f, p): (k not in o or f < o[k][0]) and o.__setitem__(k, (round(float(f), 3), *[round(float(v), 2) for v in p]))
    A, B, H, W = segs(); lo, hi = np.minimum(A, B)-H.max(1)[:, None], np.maximum(A, B)+H.max(1)[:, None]
    for a, b in zip(pts, pts[1:]):
        l, h = np.minimum(a, b)-d/2-gap, np.maximum(a, b)+d/2+gap
        if routes:
            i = np.where((lo <= h).all(1) & (hi >= l).all(1))[0]
            if len(i):
                r, at, v = ss(a, b, A[i], B[i])
                for j, k in enumerate(i):
                    w, h_ = W[k][3], W[k][4]; vz = abs(v[j][2]); vh = math.hypot(*v[j][:2]); f = (r[j]-w/2 if w == h_ else max(vh-w/2, vz-h_/2))-d/2
                    if f < gap and W[k][2] not in skip and W[k][1] not in skip: add(W[k][:3], f, at[j])
        if mesh:
            T, t0, t1, N = tris(); i = np.where((t0 <= h).all(1) & (t1 >= l).all(1))[0]
            if len(i):
                n = max(2, int(math.dist(a, b)/max(.1, d/3))+1); P = np.array(a)+np.outer(np.linspace(0, 1, n), np.subtract(b, a)); D_ = np.concatenate([ptri(P, T[j].astype(float)) for j in np.array_split(i, max(1, len(i)//4000))])
                for m in set(N[i]): q = np.where(N[i] == m)[0]; j = q[D_[q].argmin()]; f = D_[j]-d/2; f < gap and add(('model', m), f, T[i[j]].mean(0))
        if rooms:
            n = max(2, int(math.dist(a, b)/.25)+1)
            for k in np.linspace(0, 1, n):
                p = np.array(a)+(np.array(b)-a)*k; z = math.floor(p[2]/4+1e-6)*4.; dk = DK.get(z)
                if dk is None: continue
                q = Point(p[:2])
                for r in dk.rooms:
                    if r.fp.distance(q) < d/2 and p[2] < z+max(getattr(r, 'h', 3.) or 3., 3.): add(('room', r.id, r.type), r.fp.distance(q)-d/2, p)
                if dk.space.intersects(q): add(('corridor', dk.no), 0, p)
    return sorted([(k, *v) for k, v in o.items()], key=lambda q: q[1])
def show(pts, d, **k): [print(f'{q[1]:7.3f}', *q[0], '@', *q[2:]) for q in hits(pts, d, **k)] or print('free')
if __name__ == '__main__': show([tuple(map(float, a.split(','))) for a in sys.argv[1:-1]], float(sys.argv[-1]))
