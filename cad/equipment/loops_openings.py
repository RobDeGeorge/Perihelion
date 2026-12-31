"""One table of what the pipes of the cooling loops need from the steel (set S): holes in the hull, in roof XR2 and in the front wall of the jump hall; the holders themselves are in loops_holders.csv.
usage: ROUTES=folder of the routes  python loops_openings.py   writes loops_openings.csv"""
import csv, math, numpy as np, loops as LP
from kit import HERE
from hull_line import tri
WELD = .05                                                                              # m all round for the insulation and the sealing
def cross(a, b, T):
    """points where a piece of pipe goes through the hull, and the angle to the plate"""
    o = np.array(a, float)+(.0013, .0017, .0011); d = np.array(b, float)-np.array(a, float); e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; h = np.cross(d, e2); q = (e1*h).sum(1); ok = np.abs(q) > 1e-9; q = np.where(ok, q, 1); s = o-T[:, 0]; u = (s*h).sum(1)/q; k = np.cross(s, e1); v = (k*d).sum(1)/q; t = (k*e2).sum(1)/q; m = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t >= 0) & (t <= 1); n = np.cross(e1, e2)[m]; n /= np.linalg.norm(n, axis=1)[:, None]; return [(o+d*ti, math.degrees(math.asin(min(1, abs(ni@d)/np.linalg.norm(d))))) for ti, ni in zip(t[m], n)]
R, T, seen = [], tri(), []
for net, tag, P, d in LP.ways():
    kd = LP.kind(net)
    for a, b in zip(P, P[1:]):
        if math.dist(a, b) < 1e-3: continue
        L = [('hull', p, w) for p, w in cross(a, b, T)]
        for nm, ax, v, box in (('roof XR2, z 24 to 26', 2, 25., ((37, 83), (-384, -354.4))), ('front wall of the jump hall, 3.5 m thick', 1, -191.75, None)):
            if (a[ax]-v)*(b[ax]-v) < 0:
                p = np.array(a)+(np.array(b)-a)*(v-a[ax])/(b[ax]-a[ax])
                if box and not (box[0][0] < abs(p[0]) < box[0][1] and box[1][0] < p[1] < box[1][1]): continue
                if not box and (abs(p[0]) > 40 or not -42 < p[2] < 42): continue
                L.append((nm, p, math.degrees(math.asin(abs(b[ax]-a[ax])/math.dist(a, b)))))
        for nm, p, w in L:
            old = next((r for r, n, m, q in seen if n == net and m == nm and np.linalg.norm(q-p) < 2.3), None)      # both sides of one wall: one hole
            if old: old[5:8] = [f'{v:.2f}' for v in p]; continue
            hole = d+2*WELD; R.append([nm, net, *(f'{v:.2f}' for v in p), '', '', '', f'{d*1e3:.0f}', f'{hole*1e3:.0f}', f'{w:.0f}', 'sleeve with a sliding seal' if 'wall' in nm else 'collar round the hole; bellows or a fixed point of the pipe here']); seen.append((R[-1], net, nm, p))
R.sort(key=lambda r: (r[0], r[1], float(r[3])))
with open(f'{HERE}/loops_openings.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['through', 'pipe', 'x', 'y', 'z', 'x other side', 'y other side', 'z other side', 'pipe with insulation mm', 'hole at least mm (pipe + 50 all round, without its movement)', 'degrees to the plate', 'note']); c.writerows(R)
import collections; print(collections.Counter(r[0] for r in R)); [print(*r[:11]) for r in R]
