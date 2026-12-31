"""New places for the stands of S_pipe_steel.csv that stand in something: the nearest free place up to 1.5 m away, 60 mm clear of all else over the whole height; a stand that is no longer under its pipe gets an arm at its head.
The masts beside the risers move in front of them, the brackets of the jump hall pair go beside the risers on a rib of wall SW3 and to the common places of the holders (number 10 is 0.1 m lower, clear of the fire main).
First step, for the list of 372dad7; the list there now is of loops_steel_frames.py. Writes loops_steel_new.csv: the whole list with the new places, same columns.   usage: as loops_steel_check.py, after it (reads loops_steel_hits.csv)"""
import csv, glob, json, math, multiprocessing as mp, os
from loops_steel_check import HERE, D_, bar, steel, runs, apart
from kit import cyl, gap
import ship
CL = .06; STEP = .2; REACH = 1.5
OK = ('set S_halls XF2', 'set S_halls XR2', 'set S_halls XW3', 'set M CWH', 'set M JHW')      # floor, roof with its hole, wall of the struts, and the old lines of set M that loops.py replaced
def bad():
    H = {}
    for q in csv.DictReader(open(f'{HERE}/loops_steel_hits.csv')):
        if q['steel'][:2] == 'SD' and not q['meets'].startswith(OK): H.setdefault(q['steel'], []).append(q['meets'])
    return [p for p in steel() if p[0] in H]
def places(p):
    t, a, b, w, _ = p; o = []; n = round(REACH/STEP)
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            if math.hypot(i, j)*STEP <= REACH: x, y = a[0]+i*STEP, a[1]+j*STEP; o.append((x, y, [x-w/2-CL, y-w/2-CL, -23.99, x+w/2+CL, y+w/2+CL, -16.5+CL]))
    return o
B = None; K = {}
def shut(shapes):
    """places that something fills: {(stand, place)}; shapes: (box, function that gives the body)"""
    s = set()
    for q, f in shapes:
        x = None
        for k, (p, L) in enumerate(B):
            for n, (u, v, bx) in enumerate(L):
                if (k, n) in s or apart(bx, q): continue
                x = x or f()
                if gap(K.setdefault((k, n), K.get((k, n)) or bar((u, v, -23.99), (u, v, -16.5), p[3], p[3])), x) < CL: s.add((k, n))
    return s
def file(f):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader(); r.ReadFile(f); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); L = []
    while e.More(): x = e.Current(); e.Next(); L.append((ship.bb(x), lambda x=x: x))
    return shut(L)
def lines(_):
    L = []; R = [('', r['pts'], r['d'], r['d'], True) for r in runs()]
    for f in ('P', 'M', 'E', 'F', 'T', 'S', 'S_halls'): R += [(f"set {f} {r.get('tag') or ''} {r.get('sys') or ''}", r['pts'], r.get('d') or r['w'], r.get('d') or r['h'], bool(r.get('d'))) for r in json.load(open(f'{D_}/{f}.json'))]
    for nm, P, w, h, rnd in R:
        if nm.startswith(OK): continue
        for a, b in zip(P, P[1:]):
            if math.dist(a, b) > 1e-3: m = max(w, h)/2; L.append(([min(u, v)-m for u, v in zip(a, b)]+[max(u, v)+m for u, v in zip(a, b)], (lambda a=a, b=b, w=w, h=h, m=m, rnd=rnd: cyl(a, b, m) if rnd else bar(a, b, w, h))))
    return shut(L)
if __name__ == '__main__':
    B = [(p, places(p)) for p in bad()]; F = sorted((f for f in glob.glob(f'{HERE}/step/*.step') if '/loops_' not in f), key=lambda f: -os.path.getsize(f)); X = set()
    with mp.get_context('fork').Pool(4) as p: l = p.apply_async(lines, (0,)); [X.update(s) for s in p.imap_unordered(file, F)]; X |= l.get()
    new = {}; names = {p[0] for p, _ in B}; taken = [(q[1], q[3]) for q in steel() if q[0] not in names and abs(q[1][2]+24) < .01 and q[0][:2] == 'SD']+[((s*76.4, -362.7), .35) for s in (1, -1)]
    for k, (p, L) in enumerate(B):
        C = [(math.hypot(u-p[1][0], v-p[1][1]), u, v) for n, (u, v, _) in enumerate(L) if (k, n) not in X and all(max(abs(u-c[0]), abs(v-c[1])) > (w+p[3])/2+CL for c, w in taken)]
        if not C: print('NO PLACE', p[0]); continue
        g, u, v = min(C); new[p[0]] = (u, v); taken.append(((u, v), p[3])); print(f'{p[0]} -> {u:.2f} {v:.2f}, {g:.2f} m away')
    H = {q['holder']: q for q in csv.DictReader(open(f'{HERE}/loops_holders.csv'))}; out = []
    src = list(csv.DictReader(open(os.environ.get('STEEL') or f'{HERE}/../schedules/S_pipe_steel.csv', encoding='utf-8-sig')))
    for q, p in zip(src, steel()):
        q = dict(q)
        if p[0] in new:
            for e in '01': q['x'+e], q['y'+e] = (f'{v:.2f}' for v in new[p[0]])
        elif q['mark'].startswith('MA1'):
            s = 1 if float(q['x0']) > 0 else -1; q['x0'] = f'{s*76.4:.2f}'; q['y0'] = q['y1'] = '-362.70'
            if q['mark'] == 'MA1': q['x1'] = q['x0']
        elif q['mark'][:2] == 'BK':
            n = q['for'].split()[-1]; h = H.get('JHW-P flow '+n)
            if h is None: print('no holder', q); continue
            up = float(h['z']) < 38; y = -260.4 if up else float(h['y']); z = float(h['z'])-.1*(n == '10') if up else 37.75; q.update(y0=f'{y:.2f}', y1=f'{y:.2f}', z0=f'{z:.2f}', z1=f'{z:.2f}')
        out.append(q)
    with open(f'{HERE}/loops_steel_new.csv', 'w', newline='') as f: c = csv.DictWriter(f, list(src[0])); c.writeheader(); c.writerows(out)
    print(len(out), 'lines written')
