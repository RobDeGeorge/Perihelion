"""Clash list of plumbing and fire protection.
own(): pipes of both sets against each other with their insulation, risers and level pipes. rows(): clash.py over all sets, only lines with P or F, each with its reason -> schedules/clash_PF.csv
usage: python plumb_clash.py          run it after plumb.py and fire.py"""
import collections, csv, json, math, os, subprocess, sys
import numpy as np
from shapely import STRtree
from shapely.geometry import LineString, Point
HERE = os.path.dirname(os.path.abspath(__file__))
INS = {'domestic cold water': .013, 'domestic hot water': .030, 'hot water return': .020, 'condensate': .009}         # m around the pipe, as on P-501 and P-210
def load(s): f = f'{HERE}/routes/{s}.json'; return __import__('plumb_route').load_routes(f) if os.path.exists(f) else []
def own(gap=0.):
    """-> (riser pairs closer than their insulation + 25 mm, level pairs whose insulation overlaps more than 10 mm). A pipe and its own system do not count"""
    G, Z, W = [], [], []
    for s in 'PF':
        for k, r in enumerate(load(s)):
            q = r['d']/2+INS.get(r['sys'], 0.)
            for a, b in zip(r['pts'], r['pts'][1:]):
                up = math.dist(a[:2], b[:2]) < .02; G.append(Point(a[:2]).buffer(q, 8) if up else LineString([a[:2], b[:2]]).buffer(q, cap_style=2)); h = 0 if up else q; Z.append((min(a[2], b[2])-h, max(a[2], b[2])+h)); W.append((s, k, r['sys'], r['tag'], up and abs(a[2]-b[2]) > 3., a, b, q))
    T = STRtree(G); I, J = T.query(G, predicate='dwithin', distance=.025) if len(G) else ([], []); riser, level = {}, {}
    for i, j in zip(I, J):
        a, b = W[i], W[j]
        if i >= j or a[2] == b[2]: continue
        ov = min(Z[i][1], Z[j][1])-max(Z[i][0], Z[j][0])
        if a[4] and b[4]:
            if ov > .5: d = math.dist(a[5][:2], b[5][:2])-a[7]-b[7]; d < .0249 and riser.setdefault((a[3], b[3]), round(d*1000))
        elif ov > .010:
            g = G[i].intersection(G[j])
            if g.is_empty or g.area < 1e-4: continue
            z0, z1 = max(Z[i][0], Z[j][0]), min(Z[i][1], Z[j][1]); c = g.minimum_rotated_rectangle.exterior.coords; t = min(math.dist(c[0], c[1]), math.dist(c[1], c[2]), ov)
            if t > .010: k = (a[0], a[1], b[0], b[1]); level[k] = max(level.get(k, (0,)), (round(t*1000), a[3], b[3], round(g.centroid.x, 2), round(g.centroid.y, 2), round(z0, 2)))
    return riser, sorted(level.values(), reverse=True)
def rows():
    """runs clash.py, returns the lines with plumbing or fire protection"""
    D_ = os.environ.get('PF_DIR', HERE); subprocess.run([sys.executable, f'{D_}/clash.py'], check=True, stdout=subprocess.DEVNULL, cwd=D_); return [r for r in csv.DictReader(open(f'{D_}/schedules/clash.csv')) if {r['set 1'], r['set 2']} & {'P', 'F'}]
def reason(r):
    """-> (why an overlap is left, who has to move)"""
    P = r['set 1'] in 'PF'; me, it = (('1', '2') if P else ('2', '1')); a, b = r['system '+me], r['system '+it]; s = r['set '+it]; h = (float(r['z'])+80) % 4
    if {r['tag 1'], r['tag 2']} == {'FP riser', 'Refill riser'}: return 'the refill pipe starts here from the fire riser: a tee, no overlap', 'nobody'
    pipe = 'water' in b or 'condens' in b or 'refrig' in b; ab = (a, b)
    if s == 'S': return 'pipe through a deep beam near its end, or through a girder or wall frame: no hole after rule 4 fits there', 'Structure, sleeve'
    if s == 'M' and not pipe: return ('duct in the duct layer where a pipe rises to the top layer or dips under a beam', 'Mechanical, or the pipe on site')
    if s == 'M' and h >= 3.50: return 'two pipes cross in the top layer, which holds only one: one dips 50 mm beside the ducts', set_(r, me)
    if s == 'M' and h >= 3.08: return 'the upright of a branch passes the inner pipe of Mechanical in the lane', set_(r, me)
    if s == 'M': return ('at a crossing or corner the pipe of Mechanical stands at 2.92, across both halves, or goes down through the row of plumbing and fire', 'Mechanical')
    if s in 'ET': return 'cable or data ladder at pipe height beside a crossing: it must rise to the top layer earlier', {'E': 'Electrical', 'T': 'Telecom'}[s]
    if 'vacuum drain' in ab and h < 3.08: return 'the drain keeps its fall: the other pipe is offset on site', set_(r, it if a == 'vacuum drain' else me)
    if h >= 3.50: return 'two pipes cross in the top layer, which holds only one: one dips 50 mm beside the ducts', 'on site'
    if 'sprinkler' in ab or 'fire refill' in ab: return 'pipe of DN 100 or more beside the row at a crossing or corner: thicker than its half, offset on site', 'on site'
    return 'at a crossing or corner the row changes its height: offset on site', 'on site'
def set_(r, k): return {'P': 'Plumbing', 'F': 'Fire', 'M': 'Mechanical', 'E': 'Electrical', 'T': 'Telecom'}[r['set '+k]]
def write():
    """-> {(set, set): number}; writes schedules/clash_PF.csv"""
    R = rows(); F_ = ['deck', 'set 1', 'system 1', 'tag 1', 'set 2', 'system 2', 'tag 2', 'overlap mm', 'x', 'y', 'z']
    with open(f'{HERE}/schedules/clash_PF.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow([*F_, 'reason', 'who moves']); [w.writerow([*[r[k] for k in F_], *reason(r)]) for r in R]
    return dict(collections.Counter('-'.join(sorted((r['set 1'], r['set 2']))) for r in R))
def drains():
    """places where another pipe has to give way to a drain in a corridor, for open_P.csv"""
    f = f'{HERE}/schedules/clash_PF.csv'; out = []
    for r in csv.DictReader(open(f)) if os.path.exists(f) else []:
        me = '1' if r['system 1'] == 'vacuum drain' and r['tag 1'][:3] == 'VD-' else '2' if r['system 2'] == 'vacuum drain' and r['tag 2'][:3] == 'VD-' else None
        if me and (float(r['z'])+80) % 4 < 3.08: it = '12'[me == '1']; out.append((f"Drain keeps its fall, deck {r['deck']}, x {r['x']}, y {r['y']}", f"{r['tag '+it]}, {r['system '+it]}, gives way to {r['tag '+me]} by {r['overlap mm']} mm", set_(r, it)))
    return sorted(out)
def count():
    f = f'{HERE}/schedules/clash_PF.csv'; return collections.Counter('-'.join(sorted((r['set 1'], r['set 2']))) for r in csv.DictReader(open(f))) if os.path.exists(f) else collections.Counter()
if __name__ == '__main__':
    r, l = own(); print('risers too close:', r); print('level pipes, insulation overlaps:', len(l), collections.Counter((a[1].split('-')[0], a[2].split('-')[0]) for a in l).most_common(12), l[:12])
