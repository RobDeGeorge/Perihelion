"""Step 42: what holds the safety lines of sets P and F. Distance of every such pipe to steel that can carry it, and the holder that follows from it.   run: python steel_lines.py
Steel counted: deck beams and hull frames of routes/S.json, hall steel of routes/S_halls.json, the plate of the deck above (all three as pipe_steel.py of set P does), and two things that program leaves out:
the hull plate everywhere (frames F1 or WF1 stand on it every 0.80 m, also where no deck with rooms meets it) and floor, roof and walls of every hall of space_plan.json (plates with stiffeners, S-155, S-157, S-158).
Writes schedules/S_line_holders.csv (one row for each line) and schedules/S_line_holders_sum.csv."""
import collections, csv, json, math, os
import numpy as np, shapely, trimesh
from scipy.spatial import cKDTree
import pipe_steel as PS
HERE = os.path.dirname(os.path.abspath(__file__)); G = PS.G; LIM = (.5, 2., 4.)
SPAN = lambda d: 2.0 if d < .04 else 3.0 if d < .11 else 4.5 if d < .26 else 6.0          # m between holders by outside diameter
RHO = lambda s: 71. if 'liquid hydrogen' in s else 1141. if 'liquid oxygen' in s else 60. if ('gas' in s or 'vent' in s or 'argon' in s or 'air' in s or 'relief' in s) else 1000.          # kg/m3 of what is in the pipe; gas at its highest pressure, rounded up
def kgm(d, sys_):
    """kg a metre: steel pipe 5 % of the diameter thick, 3 to 12.5 mm, full; cold lines carry 20 kg a metre and metre of diameter of insulation and vacuum jacket more"""
    t = min(max(.003, .05*d), .0125); return math.pi*(d-t)*t*7850*(2. if 'liquid' in sys_ else 1.)+math.pi/4*(d-2*t)**2*RHO(sys_)
def strut(L, F):
    """smallest round tube of S355 for a strut L m long under F kN, push or pull: Euler with 3 against buckling, 215 MPa on the section"""
    for D, s in ((48.3, 4.), (60.3, 5.), (88.9, 5.), (114.3, 6.3), (168.3, 8.), (219.1, 10.), (273., 12.5), (323.9, 16.)):
        A = math.pi*(D-s)*s; I = math.pi/64*(D**4-(D-2*s)**4)
        if F*1e3 <= min(math.pi**2*210e3*I/(L*1e3)**2/3, 215*A): return f'{D:g} x {s:g}'
    return 'own frame'
def hull_tree():
    m = trimesh.load(HERE+'/../bevy_demo/assets/ships/perihelion_collider.glb').to_geometry(); p, _ = trimesh.sample.sample_surface(m, 3_000_000, seed=1); return cKDTree(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1))
def hall_faces(P):
    """m to floor, roof or wall of the hall a point stands in (0 outside all halls is not used: FAR)"""
    out = np.full(len(P), PS.FAR)
    for h in json.load(open(HERE+'/../bevy_demo/assets/ships/space_plan.json')):
        if h.get('kind') not in ('hall', 'tank') or not h.get('outline'): continue
        g = shapely.Polygon(h['outline'], h.get('holes') or []); k = np.flatnonzero((P[:, 2] > h['floor']-.1) & (P[:, 2] < h['top']+.1)); k = k[shapely.contains_xy(g.buffer(.1), P[k, 0], P[k, 1])]
        if not len(k): continue
        d = np.minimum(np.minimum(P[k, 2]-h['floor'], h['top']-P[k, 2]), shapely.distance(g.boundary, shapely.points(P[k, 0], P[k, 1]))); out[k] = np.minimum(out[k], np.maximum(d, 0.))
    return out
def main():
    S = []; T = []
    for f in 'PF':
        for r in json.load(open(f'{HERE}/routes/{f}.json')):
            s = PS.SAFE.get(r['sys'])
            if not s: continue
            d = r.get('d') or .05; p = [np.array(q[:3], float) for q in r['pts']]; T.append((f, r['sys'], r['tag'], d, s))
            for a, b in zip(p, p[1:]):
                L = np.linalg.norm(b-a); n = max(1, math.ceil(L/PS.STEP)); S += [(*(a+(b-a)*(i+.5)/n), L/n, len(T)-1) for i in range(n)]
    S = np.array(S); P, L, I = S[:, :3], S[:, 3], S[:, 4].astype(int); r_ = np.array([t[3]/2 for t in T])[I]
    d_old = np.minimum(PS.near(P), PS.deck(P)); far = d_old-r_ > LIM[0]; d_new = d_old.copy(); kd = hull_tree(); d_new[far] = np.minimum(d_new[far], np.minimum(kd.query(P[far])[0], hall_faces(P[far])))
    D0, D = np.maximum(d_old-r_, 0.), np.maximum(d_new-r_, 0.); cls = lambda d: 'H1' if d <= LIM[0] else 'H2' if d <= LIM[1] else 'H3' if d <= LIM[2] else 'OWN'
    by = collections.defaultdict(lambda: collections.Counter()); tot = collections.Counter(); old = collections.Counter(); worst = {}
    for l, i, d, d0, p in zip(L, I, D, D0, P):
        t = T[i]; c = cls(d); by[t[0], t[2], t[1], t[3]][c] += l; tot[c, t[4]] += l; old[cls(d0)] += l
        if c == 'OWN' and d > worst.get((t[0], t[2]), (0,))[0]: worst[t[0], t[2]] = (d, *np.round(p, 1))
    rows = []; n_h = collections.Counter(); w_max = collections.defaultdict(float)
    for (f, tag, sy, d), c in by.items():
        sp = SPAN(d); w = kgm(d, sy)
        for k, m in c.items(): n_h[k] += math.ceil(m/sp); w_max[k] = max(w_max[k], 1.5*w*sp*9.81/1e3)
        rows.append((f, tag, sy, round(d*1e3), round(w, 1), sp, *[round(c[k], 1) for k in ('H1', 'H2', 'H3', 'OWN')], *(worst.get((f, tag), ('', '', '', ''))[1:] if c['OWN'] else ('', '', ''))))
    rows.sort(key=lambda r: -r[9])
    with open(f'{HERE}/schedules/S_line_holders.csv', 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows([('set', 'tag', 'net', 'mm', 'kg a metre, full', 'm between holders', 'm on H1', 'm on H2', 'm on H3', 'm with no steel within 4 m', 'x', 'y', 'z of the place furthest from steel')]+rows)
    kinds = sorted({k[1] for k in tot}); sm = [('holder', 'steel within, m', *kinds, 'all, m', 'holders', 'largest load on one, kN (1.5 g, any direction)', 'tube for it, mm', 'by the count of set P, m')]+[(k, {'H1': 'up to 0.5', 'H2': '0.5 to 2', 'H3': '2 to 4', 'OWN': 'over 4'}[k], *[round(tot[k, s]) for s in kinds], round(sum(tot[k, s] for s in kinds)), n_h[k], round(w_max[k], 1), strut({'H1': .5, 'H2': 2., 'H3': 4., 'OWN': 6.}[k], w_max[k]), round(old[k])) for k in ('H1', 'H2', 'H3', 'OWN')]
    with open(f'{HERE}/schedules/S_line_holders_sum.csv', 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows(sm)
    for r in sm: print(r)
    print('lines', len(rows), 'with OWN', sum(r[9] > 0 for r in rows)); [print(r) for r in rows[:25]]
if __name__ == '__main__': main()
