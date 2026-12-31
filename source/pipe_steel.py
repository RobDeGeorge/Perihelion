"""Water pipes of the cooling loops and the steel that carries them, drawn inside one hall from the tables of the drawings:
cad/routes/M.json (the pipes) and cad/schedules/S_pipe_steel.csv (stands, masts, struts and brackets, sheet S-165).
fit(s, col, box, tags, W) draws what lies inside box = (x0, y0, z0, x1, y1, z1) in ship axes; W turns a ship point into the section's own."""
import json, csv, os
from hall_kit import *
HERE = os.path.dirname(os.path.abspath(__file__)); FLOW, BACK, BEAM = (.10, .30, .50), (.30, .46, .56), (.40, .48, .62)
def clip(a, b, box):
    """the part of a to b inside the box, or None"""
    a, b = V(a), V(b); t0, t1 = 0., 1.; d = b-a
    for i in range(3):
        lo, hi = box[i], box[i+3]
        if abs(d[i]) < 1e-9:
            if not lo <= a[i] <= hi: return None
        else:
            u, w = sorted(((lo-a[i])/d[i], (hi-a[i])/d[i])); t0, t1 = max(t0, u), min(t1, w)
    return (a+d*t0, a+d*t1) if t1-t0 > 1e-6 else None
def bar(s, a, b, w, c=BEAM):
    """square tube from a to b"""
    a, b = V(a), V(b); n = (b-a).normalized(); u = (UP if abs(n.z) < .9 else V((1, 0, 0))).cross(n).normalized(); obox(s, a, u, n.cross(u), n, w/2, w/2, (b-a).length, PAINT, c, 0, True)
def fit(s, col, box, tags, W=lambda p: V(p), walk=2.2):
    n = [0, 0]
    for r in json.load(open(f'{HERE}/../cad/routes/M.json')):
        if not r['tag'].startswith(tags) or 'd' not in r: continue
        run = []; c = BACK if 'return' in r['sys'] else FLOW
        for a, b in zip(r['pts'], r['pts'][1:]):
            q = clip(a, b, box) if (V(a)-V(b)).length > 1e-4 else 0
            if q == 0: continue
            if q and (not run or (run[-1]-q[0]).length < 1e-4): run += [q[1]] if run else list(q)
            else: len(run) > 1 and pipe(s, [W(p) for p in run], r['d']/2, c, HULL, 10, 6., STEEL); run = list(q) if q else []
        len(run) > 1 and pipe(s, [W(p) for p in run], r['d']/2, c, HULL, 10, 6., STEEL); n[0] += 1
    for row in list(csv.reader(open(f'{HERE}/../cad/schedules/S_pipe_steel.csv', encoding='utf-8-sig')))[1:]:
        a, b, w = [float(v) for v in row[2:5]], [float(v) for v in row[5:8]], float(row[8]); q = clip(a, b, box)
        if not q or (q[1]-q[0]).length < .3: continue
        bar(s, W(q[0]), W(q[1]), w); n[1] += 1
        if abs(a[2]-box[2]) < .01 and abs(a[0]-b[0])+abs(a[1]-b[1]) < .01:                  # a post on the floor: foot plate, and people cannot walk through it
            p = W(a); box_ = (w+.25, w+.25, .03); globals()['box'](s, p+UP*.015, box_, PAINT, shade(BEAM, .7)); col is not None and globals()['box'](col, p+UP*min(walk, b[2]-a[2])/2, (w, w, min(walk, b[2]-a[2])))
    return n
