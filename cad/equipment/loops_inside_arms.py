"""How far each holder inside the ship is from the nearest steel of set S: middle of the pipe to the face of beam, wall or floor, each counted as a full box; and from the plates of the hull model. For the posts of sheet S-164.
usage: ROUTES=folder of the routes  python loops_inside_arms.py   writes loops_inside_arms.csv"""
import csv, json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D_ = os.environ.get('ROUTES') or f'{HERE}/../routes'; C, U, W, N, S, T = [], [], [], [], [], []
for f in ('S', 'S_halls'):
    for r in json.load(open(f'{D_}/{f}.json')):
        w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
        for a, b in zip(r['pts'], r['pts'][1:]):
            a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a)
            if l < 1e-3: continue
            u = (b-a)/l
            if np.hypot(*u[:2]) < .01: k = np.array([*(r.get('n') or [1., 0.]), 0.]); n = k/np.linalg.norm(k); v = np.cross(u, n)      # upright: h along n
            else: v = np.array([-u[1], u[0], 0.]); v /= np.linalg.norm(v); n = np.cross(u, v)
            C.append((a+b)/2); U.append(u); W.append(v); N.append(n); S.append((l/2, w/2, h/2)); T.append(f"{r['tag']} {r['sys']}".strip())
import trimesh; from hull_line import tri; HT = tri(); C, U, W, N, S = map(np.array, (C, U, W, N, S)); R = []
for q in csv.DictReader(open(f'{HERE}/loops_holders.csv')):
    if q['where'] != 'inside' or 'flange' in q['kind']: continue
    e = np.array([float(q[k]) for k in 'xyz'])-C; o = np.stack([np.abs((e*A).sum(1)) for A in (U, W, N)], 1)-S; g = np.linalg.norm(np.maximum(o, 0), axis=1); i = g.argmin(); R.append([q['holder'], q['kind'], q['x'], q['y'], q['z'], f'{g[i]:.2f}', T[i], f'{np.linalg.norm(trimesh.triangles.closest_point(HT, np.repeat([[float(q[k]) for k in "xyz"]], len(HT), 0))-[float(q[k]) for k in "xyz"], axis=1).min():.2f}'])
with open(f'{HERE}/loops_inside_arms.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['holder', 'kind', 'x', 'y', 'z', 'm from the middle of the pipe to the nearest steel', 'steel', 'm to the nearest plate of the hull model']); c.writerows(R)
import collections; g = np.array([min(float(r[5]), float(r[7])) for r in R]); print(len(R), {v: int((g > v).sum()) for v in (0, .5, 1, 2, 4, 8)}, g.max()); print(collections.Counter(r[0].rsplit(' ', 1)[0] for r, v in zip(R, g) if v > 2)); [print(*r) for r in sorted(R, key=lambda r: -min(float(r[5]), float(r[7])))[:12]]; print('in steel', [r for r in R if float(r[5]) == 0][:12])
