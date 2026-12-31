"""One check over all sets with water: no water pipe of sets M, P and F over a generator cell or an open sodium gutter, and none within 3 m of a sodium pipe, without a written reason.
python water_sodium.py   writes schedules/water_sodium.csv and schedules/F_sodium_open.csv and prints the counts. The search is fire_feed.near_sodium(); what stands between comes from routes/S_halls.json, from the outlines of the decks of the reactor housing and from the 3D model"""
import csv, glob, json, math, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SH = f'{HERE}/../bevy_demo/assets/ships'
def steel():
    """plates and walls of the big halls as boxes: [(tag, name, low corner, high corner)]"""
    o = []
    for r in json.load(open(f'{HERE}/routes/S_halls.json')):
        if len(r['pts']) != 2 or not r.get('w') or r['sys'].startswith(('Web', 'Truss', 'Column', 'Leg', 'Rack', 'Tie')): continue
        a, b = np.array(r['pts'][0], float), np.array(r['pts'][1], float); d = b-a; e = np.array([abs(d[1]), abs(d[0]), 0.]); e = e/(np.linalg.norm(e) or 1.)*r['w']/2+np.array([0, 0, r['h']/2]); o.append((r['tag'], r['sys'], np.minimum(a, b)-e, np.maximum(a, b)+e))
    return o
def cuts(a, b, lo, hi):
    """does the line a to b pass through the box, or end in it"""
    t0, t1 = 0., 1.
    for i in range(3):
        d = b[i]-a[i]
        if abs(d) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]: return False
            continue
        u, v = sorted(((lo[i]-a[i])/d, (hi[i]-a[i])/d)); t0, t1 = max(t0, u), min(t1, v)
        if t0 > t1: return False
    return True
def mesh():
    import trimesh; M = []
    for f in glob.glob(SH+'/interior_*_collider.glb')+glob.glob(SH+'/corridors_*_collider.glb'): m = trimesh.load(f, force='mesh'); v = m.vertices; M.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][m.faces])
    return np.concatenate(M)
def faces(M, a, b):
    """plates of the 3D model that the line a to b goes through"""
    lo, hi = np.minimum(a, b)-.1, np.maximum(a, b)+.1; Q = M[np.all((M.min(1) <= hi) & (M.max(1) >= lo), 1)]
    if not len(Q): return 0
    e1, e2 = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; D = b-a; h = np.cross(D, e2); det = (e1*h).sum(1); ok = abs(det) > 1e-9; det = np.where(ok, det, 1.); s = a-Q[:, 0]; u = (s*h).sum(1)/det; q = np.cross(s, e1); v = (D*q).sum(1)/det; t = (e2*q).sum(1)/det; g = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > .002) & (t < .998); return len(set(np.round(t[g]*np.linalg.norm(D)/.4).astype(int)))
def decks():
    """outline of the decks of the reactor housing, from the deck plan: {height of the floor: outline}"""
    import sheet as K; from shapely.ops import unary_union; K.load(); return {z: unary_union([r.fp for r in d.rooms if r.fp.centroid.y < -280]).convex_hull for z, d in K.DK.items() if z >= 64 and any(r.fp.centroid.y < -280 for r in d.rooms)}
def inside(D, p):
    """number of the deck of the reactor housing a point is in, or 0"""
    from shapely.geometry import Point; z = 4*math.floor(p[2]/4); return round((92-z)/4) if z in D and D[z].buffer(.3).contains(Point(p[0], p[1])) else 0
def run():
    import fire_feed as FF; R = FF.near_sodium(); S, _ = FF._sodium(); B = steel(); M = mesh(); D = decks(); rows = []; op = []
    for r in R:
        a = np.array(r.at, float); where = f'x {r.at[0]:.1f}, y {r.at[1]:.1f}, z {r.at[2]:.1f}'
        if r.na == 'cells': rows.append((r.set, r.tag, r.sys, where+', over a cell or its gutter', f'{r.m:.1f} over the gutter', 'OPEN: over a cell or an open gutter, to be moved')); op.append((r, 'cells', r.m, 'move it: no water pipe may pass over a cell or an open gutter')); continue
        m = min((u+(v-u)*min(1., max(0., float((a-u)@(v-u))/float((v-u)@(v-u)))) for u, v in S), key=lambda p: float(np.linalg.norm(a-p))); W = [(t, n) for t, n, lo, hi in B if cuts(a, m, lo, hi)]; n = faces(M, a, m)
        ia, im = inside(D, a), inside(D, m); top = max(D)+4
        why = f'stays: the sodium runs inside wall {W[0][0]} of set S; the plate of that wall stands between' if W else f'stays: the roof plate of the reactor housing, z +{top}, stands between; it must be tight against sodium' if ia and not im and m[2] >= top else f'stays: the sloped outer wall of the reactor housing at deck {ia} stands between; the sodium runs outside it' if ia and not im else f'stays: {n} steel plate{"s"[:n > 1]} of the 3D model stand{"s"[:n == 1]} between, not named by set S' if n else 'OPEN'
        if why != 'OPEN' and any(w in r.sys for w in FF.DRY): why += '; no pressure in this pipe'
        rows.append((r.set, r.tag, r.sys, where, f'{r.m:.2f} from {r.na}', why))
        if why == 'OPEN': op.append((r, r.na, r.m, 'a tight steel plate between them, or move the pipe 3 m away' if r.set == 'F' else f'set {r.set}: a tight steel plate between them, or move the pipe 3 m away'))
    w = lambda n, h, L: csv.writer(open(f'{HERE}/schedules/{n}.csv', 'w', newline='', encoding='utf-8-sig')).writerows([h, *L])
    w('water_sodium', ['set', 'tag', 'system', 'where', 'metres', 'reason or OPEN'], rows); w('F_sodium_open', ['tag', 'x', 'y', 'z', 'nearest sodium pipe', 'metres', 'what is needed'], [(r.tag, *r.at, na, f'{m:.2f}', need) for r, na, m, need in op if r.set == 'F'])
    c = collections.Counter((q[0], 'OPEN' if q[5].startswith('OPEN') else 'reason') for q in rows); print('water near sodium:', {s: (c[s, 'reason'], c[s, 'OPEN']) for s in 'FPM'}, '(with a reason, OPEN)'); return rows
if __name__ == '__main__': [print(*q, sep=' | ') for q in run()]
