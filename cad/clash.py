"""Clash check over all routes of all sets: cad/routes/*.json. Every straight piece is a box or a tube with its real size, without insulation or hangers.
usage: python clash.py [SMPFET] [least overlap in mm, default 10]     writes schedules/clash.csv: worst first, one line for each pair of runs. Penetrations: a pipe through a beam web, a wall frame or a floor is no clash if it fits a hole of a third of the web."""
import os, sys, json, math, csv, collections, numpy as np
from shapely import STRtree, box as sbox
from shapely.geometry import LineString, Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = (sys.argv[1:] or ['SMPFET'])[0]; TOL = float((sys.argv[2:] or [10])[0])/1000
geo, z0, z1, who = [], [], [], []
def piece(a, b, w, h, me):
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = math.hypot(d[0], d[1])
    if L < .02:                                                                  # upright
        geo.append(Point(a[:2]).buffer(w/2, 6) if me[4] else sbox(a[0]-w/2, a[1]-(h if h else w)/2, a[0]+w/2, a[1]+(h if h else w)/2)); z0.append(min(a[2], b[2])); z1.append(max(a[2], b[2])); who.append(me); return
    n = max(1, math.ceil(abs(d[2])/.03)) if abs(d[2]) > .03 else 1; n = min(n, 60)
    for i in range(n):
        p, q = a+d*i/n, a+d*(i+1)/n; geo.append(LineString([p[:2], q[:2]]).buffer(w/2, cap_style=2)); z0.append(min(p[2], q[2])-h/2); z1.append(max(p[2], q[2])+h/2); who.append(me)
for s in SETS:
    f = f'{HERE}/routes/{s}.json'
    if not os.path.exists(f): print('no routes for', s); continue
    for k, r in enumerate(json.load(open(f))):
        D = r.get('d'); w, h = (D, D) if D else (r['w'], r['h']); me = (s, k, r['sys'], r['tag'], bool(D), max(w, h), min(w, h))
        for a, b in zip(r['pts'], r['pts'][1:]): piece(a, b, w, h, me)
z0, z1 = np.array(z0), np.array(z1); T = STRtree(geo); I, J = T.query(geo, predicate='intersects'); m = I < J; I, J = I[m], J[m]; ov = np.minimum(z1[I], z1[J])-np.maximum(z0[I], z0[J]); m = ov > TOL; I, J, ov = I[m], J[m], ov[m]
worst = {}
for i, j, v in zip(I, J, ov):
    a, b = who[i], who[j]
    if a[0] == b[0] and (a[0] == 'S' or a[2] == b[2] or a[3] == b[3]): continue        # the same system joins itself; steel is welded together
    g = geo[i].intersection(geo[j])
    if g.is_empty or g.area < TOL*TOL: continue
    e = g.minimum_rotated_rectangle; c = list(e.exterior.coords) if e.geom_type == 'Polygon' else []; t = min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) if c else 0; dep = min(t, v)
    if dep < TOL: continue
    st, o = (a, b) if a[0] == 'S' else (b, a) if b[0] == 'S' else (None, None)
    if st and ('stiffener' in st[2].lower() or o[4] and 'pillar' not in st[2].lower() and 'girder' not in st[2].lower() and o[5] <= .11): continue
    k = (a[0], a[1], b[0], b[1]); p = g.centroid
    if k not in worst or dep > worst[k][0]: worst[k] = (dep, a, b, p.x, p.y, max(z0[i], z0[j]))
rows = sorted(worst.values(), key=lambda q: -q[0]); by = collections.Counter(); ex = {}
for d, a, b, x, y, z in rows: k = (a[0]+' '+a[2], b[0]+' '+b[2]); by[k] += 1; ex.setdefault(k, (round(d*1000), a[3], b[3], round(x, 2), round(y, 2), round(z, 2)))
with open(f'{HERE}/schedules/clash.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['deck', 'set 1', 'system 1', 'tag 1', 'set 2', 'system 2', 'tag 2', 'overlap mm', 'x', 'y', 'z']); [w.writerow([math.ceil((92-z)/4-1e-6), a[0], a[2], a[3], b[0], b[2], b[3], round(d*1000), round(x, 2), round(y, 2), round(z, 2)]) for d, a, b, x, y, z in rows]
print('pieces', len(geo), 'clashes', len(rows))
for k, n in by.most_common(45): print(f'{n:6d}  {k[0]} / {k[1]}   worst mm, tags, x y z: {ex[k]}')
