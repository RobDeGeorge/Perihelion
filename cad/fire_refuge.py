"""Water over the refuges: two open nozzles, one valve and one pipe for each refuge, where water is allowed; a list of the others with another way. Sheets F-237 and F-238.
The ways of the pipes are looked for by   python fire_refuge.py   among the routes of all sets and the 3D model of the halls (schedules/F_refuge_ways.json); again when mains or refuges move"""
import csv, json, math, os, sys, functools, collections
import numpy as np
from types import SimpleNamespace as N
HERE = os.path.dirname(os.path.abspath(__file__)); WAYS = f'{HERE}/schedules/F_refuge_ways.json'
WET = {'Energy store, starboard', 'Energy store, port', 'Main cargo hold', 'Fabrication hall', 'Cold store', 'Vehicle hold', 'Fore stores', 'Spine cargo bays', 'Nacelle drives', 'Water tanks', 'Garden', 'Sensor bays', 'Way to the nacelle'}
LEN, DEEP, HIGH = {8: 6.2, 4: 3.4}, 2.3, 2.5          # m outside, S-157 and A-608
Q_M2, P_N, HRS, TWO = 10.2, 2.0, 24., 2          # L/min on each m2 of a steel wall in flames, after NFPA 15; bar at a nozzle; h M-265 gives a refuge; refuges that may stand in flames at one time, assumed
KN = (43., 57., 80., 115., 160., 200., 242.); DNS = {40: (.0483, .0419), 50: (.0603, .0533), 65: (.0730, .0689), 80: (.0889, .0809), 100: (.1143, .1053)}          # K of open nozzles on the market; outside and inside, m
def refuges():
    """[(tag, hall, refuge)] with the names of set A"""
    import plumb_halls as PH; A = {r['Refuge']: r['Hall'] for r in csv.DictReader(open(f'{HERE}/schedules/A_refuges.csv', encoding='utf-8-sig'))}; return [(t, A[t], r) for t, r in PH.refuge_list()]
def spray(r):
    """what a refuge needs: area that gets wet, L/min, K, places of the two nozzles, point where the pipe parts, facing"""
    W = LEN[r['room']]; (x, y, z), (a, b) = r['p'], r['n']; t = (-b, a); wall = r.get('wall', False); A = W*HIGH if wall else W*DEEP+2*(W+DEEP)*HIGH; q = max(A*Q_M2/2, 60.); K = next((k for k in KN if k*math.sqrt(P_N) >= q), None); assert K, (r, q)
    e, h = (.6, HIGH+.35) if wall else (-DEEP/2, HIGH+.75); c = (x+a*e, y+b*e, z+h); return N(A=A, q=q, K=K, Q=2*K*math.sqrt(P_N), c=tuple(round(v, 3) for v in c), at=[tuple(round(v, 3) for v in (c[0]+s*t[0]*W/4, c[1]+s*t[1]*W/4, c[2])) for s in (1, -1)], face=(-a, -b, 0) if wall else (0, 0, -1), wall=wall)
def loss(Q, d, L): return 6.05e5*Q**1.85/(140**1.85*(d*1000)**4.87)*L*1.4
def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
PRV = (43., 5.5)          # height and bar of the reducing valve over the deck mains, F-601
def have(r, z, Q):
    """bar in the main at the branch with Q L/min drawn by two refuges: FW-32 by the height of the shield tank alone, deck mains behind the reducing valve. 400 m of DN 150 as the longest way"""
    f = 6.05e5*Q**1.85/(120**1.85*154.**4.87)*400*1.3; return (38.-z)*.0979-f if r.startswith('FW') else PRV[1]+(PRV[0]-z)*.0979-f
@functools.lru_cache(None)
def calc():
    """[row] for each refuge with water: way, size, bar needed at the main, bar there, h of water"""
    from plumb_kit import check; import plumb_calc as PC; W = json.load(open(WAYS)); o = []; miss = []; vol = len(PC.FIRE_ROOMS)*4*PC.TANK_V
    for t, h, r in refuges():
        if h not in WET: continue
        if t not in W: miss.append(t); continue
        s = spray(r); w = W[t]; p = [tuple(q) for q in w['pts']]; L = plen(p); real = have(w['main'], p[0][2], TWO*s.Q); lim = min(4.5, real-.5); f = lambda dn: P_N+.4+loss(s.Q, DNS[dn][1], L)-(p[0][2]-s.c[2])*.0979          # .4 bar: valve and branch to the nozzles; .5 bar spare
        dn = next((d for d in DNS if s.Q/60000/(math.pi/4*DNS[d][1]**2) <= 4.5 and f(d) <= lim), None); o.append(N(tag=t, hall=h, r=r, s=s, main=w['main'], sys=w['sys'], p=p, L=L, dn=dn, need=max(0., f(dn)) if dn else 99., have=real, clash=w['clash'], thru=w['through'], hrs=None if w['main'].startswith('FW') else vol/(TWO*s.Q*.06)))
    check(not miss, 'Refuges: each one that may get water has a pipe', ', '.join(miss) or f'{len(o)}'); check(all(q.dn for q in o), 'Refuges: 2 bar at both nozzles with 0.5 bar spare in the main', ', '.join(q.tag for q in o if not q.dn) or f'{len(o)} refuges'); check(min(q.hrs for q in o if q.hrs) >= 1.5, 'Refuges: water in the tower for two of them, h at least 1.5, the time of a hall fire', f'{min(q.hrs for q in o if q.hrs):.1f}'); return o
def runs():
    """[(system, tag, points, outside m)]"""
    o = []
    for q in calc(): o += [('fire main', f'RW-{q.tag}', q.p, DNS[q.dn][0]), ('fire main', f'RW-{q.tag} nozzles', [q.s.at[0], q.s.at[1]], DNS[40][0])]
    return o
# ------------------------------------------------ halls without water
def allowed():
    """kW/m2 that the steel of a refuge takes up in a hall of 150 degC: M-265 shows 24 h for it"""
    return (.8*5.67e-8*(423.**4-293.**4)+8*130)/1000
def far(mw, plates=0): return math.sqrt(.35*mw*1000/(4*math.pi*allowed()*(plates+1)))          # m from a fire of mw: 35 % of the heat goes out as radiation; each steel plate with air behind it halves, thirds
FIRE = 10.          # MW of the fire assumed beside a refuge
WHY = {'Seed vault': ('none', 'Air with 14.5 % oxygen: card and paper do not burn'), 'Shield tank, tunnel': ('none', 'Nothing in it that burns'), 'Coolant cistern': ('lead', 'Lead of 1,200 K over the whole floor after a dump'), 'Reactor hall': ('sodium', 'Sodium'), 'Heat exchanger halls': ('sodium', 'Sodium at the coolers'), 'Engine halls': ('gas', 'Liquid hydrogen and oxygen'), 'Upper engine plant': ('gas', 'Liquid hydrogen and oxygen'), 'Lower engine plant': ('gas', 'Liquid hydrogen and oxygen'), 'Propellant halls': ('gas', 'Liquid hydrogen'), 'Upper oxygen room': ('gas', 'Liquid oxygen'), 'Jump drive hall': ('power', 'Coils and leads with current')}
FUEL = {'sodium': ('sodium hot', 'sodium cold'), 'oil': ('oil flow', 'oil return', 'cold oil flow', 'cold oil return'), 'hydrogen': ('liquid hydrogen', 'hydrogen gas'), 'oxygen': ('liquid oxygen', 'oxygen gas')}
@functools.lru_cache(None)
def dry():
    """[(tag, hall, people, kind, reason, nearest pipe with fuel, m, what to do)]; the distance is to the box, in the same hall height"""
    R = [(k, r) for s in 'MP' for r in json.load(open(f'{HERE}/routes/{s}.json')) for k, v in FUEL.items() if r['sys'] in v]; o = []
    for t, h, r in refuges():
        if h in WET: continue
        k, why = WHY[h]; (x, y, z), (a, b) = r['p'], r['n']; best = (999., '-', '')
        for f, q in R:
            for u, v in zip(q['pts'], q['pts'][1:]):
                u, v = np.array(u[:3], float), np.array(v[:3], float); g = np.array((x, y, z+1.25)); d = v-u; L = float(d@d); s = 0. if L < 1e-9 else min(1., max(0., float((g-u)@d)/L)); m = u+s*d
                if r.get('wall') and (m[0]-x)*a+(m[1]-y)*b < 0: continue          # behind the wall
                e = float(np.linalg.norm(m-g))-(0. if r.get('wall') else 1.)
                if e < best[0]: best = (e, f, q['tag'])
        n = next((n for n in (0, 1, 2) if best[0] >= far(FIRE, n)), 3)
        do = 'nothing' if k == 'none' else 'nobody in the cistern while the lead is hot' if k == 'lead' else ('no fuel or cable within %.0f m' % far(FIRE)) if n == 0 else f'{n} steel plate{"s" if n > 1 else ""} with 0.1 m of air' if n < 3 else 'wall between, or move the refuge or the pipe'; o.append((t, h, r['room'], k, why, f'{best[1]}, {best[2]}' if best[0] < 60 else 'none within 60 m', best[0], do))
    return o
def rows():
    f = lambda q: [q.tag, q.hall, q.r['room'], 'water', 2, round(q.s.K), round(q.s.Q), q.dn, round(q.L, 1), q.main, *q.p[0], round(q.need, 1), round(q.have, 1), 'no limit' if q.hrs is None else round(q.hrs, 1), '']
    return ['refuge', 'hall', 'people', 'kind', 'nozzles', 'K', 'L/min', 'DN', 'm', 'main', 'x branch', 'y branch', 'z branch', 'bar needed', 'bar there', 'h of water, two refuges', 'other way'], [f(q) for q in calc()]+[[t, h, n, 'no water: '+why]+['']*12+[f'{near} at {m:.1f} m; {do}' if m < 60 else do] for t, h, n, k, why, near, m, do in dry()]
def bodies(): return [(f'RN-{q.tag[1:]}-{i+1}', f'spray nozzle over refuge {q.tag}', q.hall, *q.s.at[i], .2, .2, .2) for q in calc() for i in (0, 1)]
def points_c(): return [(f'RV-{q.tag[1:]}', a, k, '', w) for q in calc() for a, k, w in (('spray valve open', 'DO', f'both heat sensors of refuge {q.tag}, or the handle inside it'), ('heat sensors 1 and 2 on front and roof', 'DI', 'close at 68 degC, open at 50 degC'), ('water flows', 'DI', 'flow switch'))]
def open_points():
    D = dry(); near = [d for d in D if d[7].startswith('wall')]; plates = [d for d in D if 'steel plate' in d[7]]
    return [('Refuges close to pipes with fuel, no water allowed', f"{', '.join(d[0] for d in near)}: fuel pipe nearer than {far(FIRE, 2):.1f} m. Recommended: move the refuge along its hall, F-238. {', '.join(d[0] for d in plates)}: steel plates in front.", 'Architect, Structure'), ('Water and refuges of the propellant, engine and heat exchanger halls', 'No water over these refuges, as decided. The same halls have water sprays on the steel, F-205, F-208, F-211, F-221. Both should follow one rule.', 'Captain'), ('Refuges in the coolant cistern', 'After a dump the floor is covered with lead of about 1,200 K. No spray and no plate helps for 24 h. Recommended: nobody goes in while the reactor is hot, and no refuge there.', 'Captain')]
# ------------------------------------------------ looking for the ways
MAINS = ('FM-', 'FW-30-S', 'FW-30-P', 'FW-32-ES main', 'FW-32-EP main', 'SP-22', 'SP-23', 'SP-24')
M_FANS = dict(HLD1=[(-41.2, 267.7, 18.7), (41.2, 358.3, 18.7)], ENH1=[(54.3, -423.3, 26.7), (9.3, -389.7, 26.7)], ENH2=[(-54.3, -423.3, 26.7), (-9.3, -389.7, 26.7)], VEH1=[(22.3, 177.7, -9.3), (52.3, 260.3, -9.3)], VEH2=[(-22.3, 177.7, -9.3), (-52.3, 260.3, -9.3)], FAB1=[(-45.2, 169., 22.7), (45.2, 169., 22.7)], FST1=[(-44.2, 164., -9.3), (44.2, 164., -9.3)], CST=[(-19.2, 324.3, -9.3), (19.2, 324.3, -9.3)], CST_=[(-19.4, 267.7, -9.3), (19.4, 267.7, -9.3)])          # middle of the smoke fans of set M, M-266, that have a wet filter now; the filter hangs under the fan
def fans(): return [(f'WF-{k.rstrip("_")}{"ABCD"[i+2*(k == "CST_")]}', k[:3], (x, y, z-1.5)) for k, L in M_FANS.items() for i, (x, y, z) in enumerate(L)]
def _look(only=None):
    import itertools, trimesh, glob, shapely; from shapely import STRtree; from shapely.geometry import LineString, Point, Polygon, box
    J = {s: json.load(open(f'{HERE}/routes/{s}.json')) for s in 'SMETPF'}; G, A, B, T = [], [], [], []
    def pcs(p, w, h):
        for a, b in zip(p, p[1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < .02: yield box(a[0]-w/2, a[1]-w/2, a[0]+w/2, a[1]+w/2), min(a[2], b[2]), max(a[2], b[2]); continue
            n = min(60, max(1, math.ceil(abs(b[2]-a[2])/.05)))
            for i in range(n): u, v = [[a[k]+(b[k]-a[k])*(i+j)/n for k in range(3)] for j in (0, 1)]; yield LineString([u[:2], v[:2]]).buffer(w/2, cap_style=2), min(u[2], v[2])-h/2, max(u[2], v[2])+h/2
    for s, R in J.items():
        for r in R:
            if r['tag'].startswith(('RW-', *('WF-'+k.rstrip('_') for k in M_FANS))): continue
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for g, a, b in pcs(r['pts'], w, h): G.append(g); A.append(a); B.append(b); T.append(r['tag'])
    TR = STRtree(G); SH = f'{HERE}/../bevy_demo/assets/ships'; M = []
    for f in glob.glob(SH+'/interior_*_collider.glb')+glob.glob(SH+'/corridors_*_collider.glb'): m = trimesh.load(f, force='mesh'); v = m.vertices; M.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][m.faces])
    M = np.concatenate(M); LO, HI = M.min(1), M.max(1); HS = [(Polygon(q['outline']), float(q['floor']), float(q['top'])) for q in json.load(open(SH+'/space_plan.json'))]
    def through(p, d=.1):
        """times the line goes through steel, floors, machines of the 3D model"""
        n = 0
        for a, b in zip(p, p[1:]):
            a, b = np.array(a, float), np.array(b, float)
            if np.linalg.norm(b-a) < .05: continue
            lo, hi = np.minimum(a, b)-d, np.maximum(a, b)+d; k = np.all((LO <= hi) & (HI >= lo), 1); Q = M[k]
            if not len(Q): continue
            e1, e2 = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; D = b-a; h = np.cross(D, e2); det = (e1*h).sum(1); ok = abs(det) > 1e-9; det = np.where(ok, det, 1.); s = a-Q[:, 0]; u = (s*h).sum(1)/det; q = np.cross(s, e1); v = (D*q).sum(1)/det; t = (e2*q).sum(1)/det; g = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > .002) & (t < .998); n += len(set(np.round(t[g]*np.linalg.norm(D)/.4).astype(int)))
        return n
    def low(p):
        """m of the line that cross a hall more than 2.5 m from its walls and more than 3 m under its roof: cranes and loads"""
        n = 0.
        for a, b in zip(p, p[1:]):
            L = math.dist(a[:2], b[:2])
            if L < .05: continue
            for g, z0, z1 in HS:
                if z0 < a[2] < z1-3: c = g.buffer(-2.5).intersection(LineString([a[:2], b[:2]])).length; n += c
        return n
    def clash(p, d, own):
        w = {}
        for g, a, b in pcs(p, d, d):
            for j in TR.query(g, predicate='intersects'):
                v = min(b, B[j])-max(a, A[j])
                if v <= .01 or T[j] == own: continue
                c = g.intersection(G[j])
                if c.area < 1e-4: continue
                e = list(c.minimum_rotated_rectangle.exterior.coords) if c.minimum_rotated_rectangle.geom_type == 'Polygon' else None
                if e: m = min(math.dist(e[0], e[1]), math.dist(e[1], e[2]), v); w[T[j]] = max(w.get(T[j], 0), m) if m > .01 else w.get(T[j], 0)
        return {k: round(v, 3) for k, v in w.items() if v}
    MN = [(r['tag'], r['sys'], u, v) for r in J['F'] if r['tag'].startswith(MAINS) and (r.get('d') or 0) > .1 and not any(x in r['tag'] for x in ('EN', 'EM', 'suction', 'test', 'discharge', 'zone', 'collector')) for u, v in zip(r['pts'], r['pts'][1:])]; out = json.load(open(WAYS)) if os.path.exists(WAYS) and only else {}
    for t, w in out.items():
        if t not in only:
            for g, a, b in pcs(w['pts'], .0603, .0603): G.append(g); A.append(a); B.append(b); T.append(t if t[0] == 'W' else 'RW-'+t)
    TR = STRtree(G)
    for t, h, c in [(t, h, spray(r).c) for t, h, r in refuges() if h in WET]+fans():
        if only and t not in only: continue
        c = np.array(c); C = []
        for tag, sy, u, v in MN:
            u, v = np.array(u), np.array(v); d = v-u; L = np.linalg.norm(d)
            if tag[:5] == 'FW-30' and (h != 'ENH' or tag[-4:] != 'main' and tag[-5:] != 'hoses') or L < .3 or np.minimum(u, v)[1] > c[1]+75 or np.maximum(u, v)[1] < c[1]-75: continue
            s0 = min(1., max(0., float((c-u)@d)/L**2))
            for ds in (0, -1, 1, -2.5, 2.5, -5, 5, -9, 9):
                s = s0+ds/L
                if .1/L < s < 1-.1/L or ds == 0:
                    m = u+d*min(1., max(0., s))
                    if abs(m-c).sum() < 90: C.append((abs(m-c).sum(), tag, sy, tuple(np.round(m, 3))))
        C.sort(key=lambda q: q[0]); C = C[:70]; best = None; P = []
        for L0, tag, sy, m in C:
            for o in itertools.permutations(range(3)):
                p, q = [m], list(m)
                for k in o: q = list(q); q[k] = float(c[k]); p.append(tuple(q))
                P.append((tag, sy, p))
            for lv in (*(z1-.6 for g, z0, z1 in HS if g.buffer(2).contains(Point(c[:2])) and z0-1 <= c[2] <= z1), c[2]+1.5, m[2]-.5, m[2]+.5, m[2]-1., 3.3, -.7):
                for o in ((0, 1), (1, 0)):
                    p, q = [m], list(m); q[2] = float(lv); p.append(tuple(q))
                    for k in o: q = list(q); q[k] = float(c[k]); p.append(tuple(q))
                    p.append(tuple(map(float, c))); P.append((tag, sy, p))
        P = [(plen(p), a, b, [p[0]]+[q for w, q in zip(p, p[1:]) if math.dist(w, q) > .01]) for a, b, p in P]; P.sort(key=lambda q: q[0]); seen = set()
        for L, tag, sy, p in P[:900]:
            if best and L >= best[0]: break
            if str(p) in seen: continue
            seen.add(str(p)); n = through(p); co = L+6*n
            if best and co >= best[0]: continue
            co += 1.5*low(p)
            if best and co >= best[0]: continue
            w = clash(p, .0603, tag); co += 8*len(w)+60*sum(max(0, v-.02) for v in w.values())
            if not best or co < best[0]: best = (co, tag, sy, p, w, n)
        if best:
            out[t] = dict(main=best[1], sys=best[2], pts=best[3], clash=best[4], through=best[5]); print(t, h, round(best[0]), best[1], round(plen(best[3]), 1), 'm, through', best[5], best[4], flush=True)
            for g, a, b in pcs(best[3], .0603, .0603): G.append(g); A.append(a); B.append(b); T.append(t if t[0] == 'W' else 'RW-'+t)
            TR = STRtree(G)
        else: print(t, h, 'NO WAY')
    json.dump(out, open(WAYS, 'w'), indent=0, default=float)
if __name__ == '__main__': import sheet; sheet.load(); import plumb_types; _look(sys.argv[1:] or None)
