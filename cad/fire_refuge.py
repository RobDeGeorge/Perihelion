"""Water over the refuges: two open nozzles, one valve and one pipe for each refuge, where water is allowed; a list of the others with another way. Sheets F-237 and F-238.
The ways of the pipes are looked for by   python fire_refuge.py   among the routes of all sets and the 3D model of the halls (schedules/F_refuge_ways.json); again when mains or refuges move"""
import csv, json, math, os, sys, functools, collections
import numpy as np
from types import SimpleNamespace as N
HERE = os.path.dirname(os.path.abspath(__file__)); WAYS = f'{HERE}/schedules/F_refuge_ways.json'
OLD = {'Energy store, starboard', 'Energy store, port', 'Main cargo hold', 'Fabrication hall', 'Cold store', 'Vehicle hold', 'Fore stores', 'Spine cargo bays', 'Nacelle drives', 'Water tanks', 'Garden', 'Sensor bays', 'Way to the nacelle'}          # halls whose refuges drink from the mains named first in MAINS
@functools.lru_cache(None)
def state():
    """{refuge: (water yes or no, kind, reason, m to the nearest pipe with sodium or liquid hydrogen in the same hall, its tag)}: the rule of fire_water.py, by place and not by hall"""
    import fire_water as W; o = {}
    for t, h, r in refuges():
        (x, y, z), (a, b) = r['p'], r['n']; i = W.hall_of(x+a, y+b, z+1.25); c = 0. if r.get('wall') else DEEP/2; d, tag = W.near((x-a*c, y-b*c, z+1.25), hall=i) if i is not None else (999., ''); d -= 0. if r.get('wall') else 1.
        o[t] = (False, *NO_AT[t], d, tag) if t in NO_AT else (False, *NO[h], d, tag) if h in NO else (False, 'near', f'Less than {W.DRY} m from sodium or liquid hydrogen', d, tag) if d < W.DRY else (True, '', '', d, tag)
    return o
NO = {'Seed vault': ('none', 'Air with 14.5 % oxygen: card and paper do not burn'), 'Shield tank, tunnel': ('none', 'Nothing in it that burns'), 'Coolant cistern': ('lead', 'Lead of 1,200 K over the whole floor after a dump')}
NO_AT = {'R36': ('gutter', 'Its spray would run 28 m down the hall wall, 2.7 m beside the open sodium gutter of cell B1'), 'R37': ('gutter', 'Its nozzles would stand over the open sodium gutter of cell A1, 27 m up')}          # refuges on deck 23 in the wall of the reactor hall: no water, by place
BOX = 'fire rated box, 2 h, with its own air and powder for metal fires'
DRYM = 6.6          # m, the rule of fire_water.py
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
    """bar in the main at the branch with Q L/min drawn by two refuges: FW-32 by the height of the shield tank alone, deck mains behind the reducing valve, FW-15 and FW-17 of the plants with the booster SBP-15, which starts with the valve. 400 m of DN 150 as the longest way"""
    f = 6.05e5*Q**1.85/(120**1.85*154.**4.87)*400*1.3; return (38.-z)*.0979-f+(boost() if r.startswith(('FW-17', 'FW-15 p', 'FW-15 h')) or 'hose riser' in r else 0.) if r.startswith('FW') else PRV[1]+(PRV[0]-z)*.0979-f
def boost(): import fire_engine as FE; return FE.calc().up.boost
@functools.lru_cache(None)
def calc():
    """[row] for each refuge with water: way, size, bar needed at the main, bar there, h of water"""
    from plumb_kit import check; import plumb_calc as PC; W = json.load(open(WAYS)); o = []; miss = []; vol = len(PC.FIRE_ROOMS)*4*PC.TANK_V
    for t, h, r in refuges():
        if not state()[t][0]: continue
        if t not in W: miss.append(t); continue
        s = spray(r); w = W[t]; p = [tuple(q) for q in w['pts']]; L = plen(p); real = have(w['main'], p[0][2], TWO*s.Q); lim = real-.5 if w['main'].startswith('FW') else min(4.5, real-.5); f = lambda dn: P_N+.4+loss(s.Q, DNS[dn][1], L)-(p[0][2]-s.c[2])*.0979          # .4 bar: valve and branch to the nozzles; .5 bar spare
        dn = next((d for d in DNS if s.Q/60000/(math.pi/4*DNS[d][1]**2) <= 4.5 and f(d) <= lim), None); o.append(N(tag=t, hall=h, r=r, s=s, main=w['main'], sys=w['sys'], p=p, L=L, dn=dn, need=max(0., f(dn)) if dn else 99., have=real, clash=w['clash'], thru=w['through'], hrs=None if w['main'].startswith('FW') else vol/(TWO*s.Q*.06)))
    check(not miss, 'Refuges: each one that may get water has a pipe', ', '.join(miss) or f'{len(o)}'); check(all(q.dn for q in o), 'Refuges: 2 bar at both nozzles with 0.5 bar spare in the main', ', '.join(q.tag for q in o if not q.dn) or f'{len(o)} refuges'); check(min(q.hrs for q in o if q.hrs) >= 1.5, 'Refuges: water in the tower for two of them, h at least 1.5, the time of a hall fire', f'{min(q.hrs for q in o if q.hrs):.1f}'); return o
def runs():
    """[(system, tag, points, outside m)]"""
    o = []
    for q in calc(): o += [('fire main', f'RW-{q.tag}', q.p, DNS[q.dn][0]), ('fire main', f'RW-{q.tag} nozzles', [q.s.at[0], q.s.at[1]], DNS[40][0])]
    return o
@functools.lru_cache(None)
def close():
    """refuges whose spray pipe itself passes within 6.6 m of sodium or liquid hydrogen in the same hall"""
    import fire_water as W; return [q.tag for q in calc() if any(W.near(tuple(a[i]+(b[i]-a[i])*k/n for i in range(3)))[0] < W.DRY for a, b in zip(q.p, q.p[1:]) for n in (max(1, round(math.dist(a, b))),) for k in range(n+1))]
# ------------------------------------------------ halls without water
def allowed():
    """kW/m2 that the steel of a refuge takes up in a hall of 150 degC: M-265 shows 24 h for it"""
    return (.8*5.67e-8*(423.**4-293.**4)+8*130)/1000
def far(mw, plates=0): return math.sqrt(.35*mw*1000/(4*math.pi*allowed()*(plates+1)))          # m from a fire of mw: 35 % of the heat goes out as radiation; each steel plate with air behind it halves, thirds
FIRE = 10.          # MW of the fire assumed beside a refuge
FUEL = {'sodium': ('sodium hot', 'sodium cold'), 'oil': ('oil flow', 'oil return', 'cold oil flow', 'cold oil return'), 'hydrogen': ('liquid hydrogen', 'hydrogen gas'), 'oxygen': ('liquid oxygen', 'oxygen gas')}
@functools.lru_cache(None)
def dry():
    """[(tag, hall, people, kind, reason, nearest pipe with sodium or liquid hydrogen in the same hall, m, what to do, move to)]"""
    o = []
    for t, h, r in refuges():
        ok, k, why, d, tag = state()[t]
        if ok: continue
        n = next((n for n in (0, 1, 2) if d >= far(FIRE, n)), 3); m = move(r, t) if k == 'near' else None
        do = 'nothing' if k == 'none' else BOX if k == 'gutter' else 'use only when the reactor is cold, asked to the Captain' if k == 'lead' else f'move to x {m[0]:.1f}, y {m[1]:.1f}, {math.dist(m[:2], r["p"][:2]):.1f} m away, then water' if m else 'wall between, or move the refuge'; o.append((t, h, r['room'], k, why, tag or 'none in this hall', d, do, m))
    return o
@functools.lru_cache(None)
def spots(i):
    """places with the back to a wall of hall i, cabin for 4 or 8 on the floor, 6.8 m and more from sodium and liquid hydrogen, outside the tanks with their legs: [(x, y front middle, n, room)]"""
    import fire_water as W, fire_prop as FP; from shapely.geometry import Polygon, Point; nm, g, z0, z1 = W.halls()[i]; c = list(g.exterior.coords); o = []; T = [Point(e*t[0], t[1]).buffer(t[2]+1.) for t in FP.PR['tanks'] for e in (1, -1)]
    if not g.exterior.is_ccw: c = c[::-1]
    for (x0, y0), (x1, y1) in zip(c, c[1:]):
        L = math.dist((x0, y0), (x1, y1)); d = ((x1-x0)/L, (y1-y0)/L) if L else (0, 0); n = (-d[1], d[0])
        for m in (4, 8):
            w = LEN[m]/2; k = w+.5
            while k < L-w-.5:
                q = (x0+d[0]*k+n[0]*(DEEP+.15), y0+d[1]*k+n[1]*(DEEP+.15)); k += .5; b = Polygon([(q[0]+d[0]*u*w+n[0]*v, q[1]+d[1]*u*w+n[1]*v) for u, v in ((-1, 1.2), (1, 1.2), (1, -DEEP), (-1, -DEEP))])          # 1.2 m free before the door
                if g.contains(b) and not any(t.intersects(b) for t in T) and W.near((q[0]-n[0]*DEEP/2, q[1]-n[1]*DEEP/2, z0+1.25), hall=i)[0]-w >= W.DRY: o.append((round(q[0], 1), round(q[1], 1), n, m))
    return o
NEW = {}          # places of set A for refuges that have to move; none left: the four of the propellant halls stand in A_refuges.csv
def move(r, t=None):
    """place of set A for a refuge that moves, else the nearest of spots(): (x, y, way of the front, people); machines, stairs and doors there are not looked at"""
    import fire_water as W; (x, y, z), (a, b) = r['p'], r['n']; i = W.hall_of(x+a, y+b, z+1.25); L = [q for q in spots(i) if q[3] == r['room']]; q = min(L, key=lambda q: math.dist(q[:2], NEW.get(t, (x, y)))) if L else None
    if t in NEW: return (*NEW[t], q[2] if math.dist(q[:2], NEW[t]) < 4 else (a, b), r['room'])
    return q
def rows():
    f = lambda q: [q.tag, q.hall, q.r['room'], 'water', 2, round(q.s.K), round(q.s.Q), q.dn, round(q.L, 1), q.main, *q.p[0], round(q.need, 1), round(q.have, 1), 'no limit' if q.hrs is None else round(q.hrs, 1), '']
    return ['refuge', 'hall', 'people', 'kind', 'nozzles', 'K', 'L/min', 'DN', 'm', 'main', 'x branch', 'y branch', 'z branch', 'bar needed', 'bar there', 'h of water, two refuges', 'other way'], [f(q) for q in calc()]+[[t, h, n, 'no water: '+why]+['']*12+[f'{near} at {m:.1f} m; {do}' if m < 60 else do] for t, h, n, k, why, near, m, do, _ in dry()]
def bodies(): return [(f'RN-{q.tag[1:]}-{i+1}', f'spray nozzle over refuge {q.tag}', q.hall, *q.s.at[i], .2, .2, .2) for q in calc() for i in (0, 1)]
def points_c(): return [(f'RV-{q.tag[1:]}', a, k, '', w) for q in calc() for a, k, w in (('spray valve open', 'DO', f'both heat sensors of refuge {q.tag}, or the handle inside it'), ('heat sensors 1 and 2 on front and roof', 'DI', 'close at 68 degC, open at 50 degC'), ('water flows', 'DI', 'flow switch'))]
def open_points():
    D = dry(); near = [d for d in D if d[3] == 'near']; lead = [d for d in D if d[3] == 'lead']
    gut = [d for d in D if d[3] == 'gutter']
    return [('Refuges over sodium gutters: fire rated box', f"{' and '.join(d[0] for d in gut)} stand on deck 23 in the wall of the reactor hall, over or beside the open gutters of cells B1 and A1. They get no water. Proposed in its place: front and door rated 2 h with 60 mm of ceramic felt behind a steel sheet, own air for 24 h, powder for metal fires inside. The felt needs 80 mm in front of the wall and a fire test of the door.", 'Architect, Structure')]*bool(gut)+[('Refuges near liquid hydrogen or sodium', '; '.join(f"{d[0]} {d[6]:.1f} m from {d[5]}" for d in near)+': no water there. Recommended: move them, places on F-238.', 'Architect')]*bool(near)+[('Refuges in the coolant cistern', f"{', '.join(d[0] for d in lead)}: after a dump the floor is covered with lead of about 1,200 K. No spray and no plate helps for 24 h. Asked: use them only when the reactor is cold.", 'Captain'), ('Water in the jump drive hall', 'The spray over a refuge there opens only after the drive has no current. The handle inside the refuge stops the drive first.', 'Electrical, Controls')]
# ------------------------------------------------ looking for the ways
MAINS = ('FM-', 'FW-30-S', 'FW-30-P', 'FW-32-ES main', 'FW-32-EP main', 'SP-22', 'SP-23', 'SP-24')
M_FANS = dict(HLD1=[(-40.74, 267.7, 18.7), (40.74, 358.3, 18.7)], ENH1=[(54.3, -423.3, 26.7), (9.3, -389.7, 26.7)], ENH2=[(-54.3, -423.3, 26.7), (-9.3, -389.7, 26.7)], VEH1=[(22.3, 177.7, -9.3), (52.3, 260.3, -9.3)], VEH2=[(-22.3, 177.7, -9.3), (-52.3, 260.3, -9.3)], FAB1=[(-45.2, 169., 22.7), (45.2, 169., 22.7)], FST1=[(-44.2, 164., -9.3), (44.2, 164., -9.3)], CST=[(-19.2, 324.3, -9.3), (19.2, 324.3, -9.3)], CST_=[(-19.4, 267.7, -9.3), (19.4, 267.7, -9.3)], HEH1=[(70.3, -382.3, 22.7), (50.8, -305.7, 22.7)], HEH2=[(-70.3, -382.3, 22.7), (-50.8, -305.7, 22.7)])          # middle of the smoke fans of set M, M-266, that have a wet filter now; the filter hangs under the fan
def fans(): return [(f'WF-{k.rstrip("_")}{"ABCD"[i+2*(k == "CST_")]}', k[:3], (x, y, z-1.5)) for k, L in M_FANS.items() for i, (x, y, z) in enumerate(L)]
MORE = {'Reactor hall': ('FW-30-S main', 'FW-30-P main', 'FW-15 hose main', 'FW-15-S hose riser', 'FW-15-P hose riser', 'FW-32-J', 'FW-30-S hoses', 'FW-30-P hoses'), 'Heat exchanger halls': ('FW-30-S hose', 'FW-30-P hose', 'FW-32-ES main', 'FW-32-EP main', 'FW-15-S main', 'FW-15-P main', 'FW-32-J'), 'Engine halls': ('FW-30-S main', 'FW-30-P main', 'FW-30-S hose', 'FW-30-P hose'), 'Upper engine plant': ('FW-15 plant main', 'FW-15 pump header'), 'Lower engine plant': ('FW-30-S main', 'FW-30-P main', 'FW-30-S hose', 'FW-30-P hose'), 'Propellant halls': ('FW-15-S main', 'FW-15-P main', 'FW-17'), 'Upper oxygen room': ('FW-17', 'FW-15-S hose riser', 'FW-15-P hose riser'), 'Lower oxygen room': ('FW-15-S main', 'FW-15-P main', 'FW-32-S oxygen', 'FW-32-P oxygen'), 'Jump drive hall': ('FW-32-J',)}          # mains with water in them up to the valve, for the refuges of the other halls
FAN_MAINS = {'HEH': ('FW-32-ES main', 'FW-32-EP main', 'FW-15-S main', 'FW-15-P main')}          # wet filters of the heat exchanger halls: from the gravity mains that pass the hall, never along inside the double wall y -304 to -300 (S-143), where the deck main SP-23 runs
FIXED = {'R29': ('FW-15-P hose riser', [(-39., -328.5, 34.8), (32.85, -328.5, 34.8), (32.85, -329.5, 34.8), (32.85, -329.5, -28.75)]), 'R30': ('FW-15-P hose riser', [(-39., -336., 34.8), (-33., -336., 34.8), (-33., -336., -29.15), (-33.4, -336., -29.15)]), 'R142': ('FW-15-P hose riser', [(-39., -333., 34.8), (-13., -333., 34.8), (-13., -358.5, 34.8), (-32.85, -358.5, 34.8), (-32.85, -358.5, -28.75)])}
# ways set by hand in the reactor hall: from the hose riser at x -39 over the roof plate of the hall, z +34.8, between the cells and their gutters, then one hole in the roof and down the wall to the refuge. The roof plate stands between the water and the hall; nothing runs over a cell, an open gutter or a sodium pipe, nothing within 3 m of sodium. The search alone would cross the open hall at z -21.6 or pass under the sodium in the double wall
OWN = __import__('re').compile(r'WF-\d\d-(%s)[A-D]? (water|drain)' % '|'.join(sorted({k.rstrip('_') for k in M_FANS})))
def _look(only=None):
    import fire_water as FWA, fire_feed as FF, itertools, trimesh, glob, shapely; from shapely import STRtree; from shapely.geometry import LineString, Point, Polygon, box
    J = {s: json.load(open(f'{HERE}/routes/{s}.json')) for s in 'SMETPF'}; G, A, B, T = [], [], [], []
    def pcs(p, w, h):
        for a, b in zip(p, p[1:]):
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < .02: yield box(a[0]-w/2, a[1]-w/2, a[0]+w/2, a[1]+w/2), min(a[2], b[2]), max(a[2], b[2]); continue
            n = min(60, max(1, math.ceil(abs(b[2]-a[2])/.05)))
            for i in range(n): u, v = [[a[k]+(b[k]-a[k])*(i+j)/n for k in range(3)] for j in (0, 1)]; yield LineString([u[:2], v[:2]]).buffer(w/2, cap_style=2), min(u[2], v[2])-h/2, max(u[2], v[2])+h/2
    for s, R in J.items():
        for r in R:
            if r['tag'].startswith('RW-') or OWN.fullmatch(r['tag']): continue          # the pipes that are looked for here are no obstacles for themselves
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for g, a, b in pcs(r['pts'], w, h): G.append(g); A.append(a); B.append(b); T.append(r['tag'])
    TR = STRtree(G); SH = f'{HERE}/../bevy_demo/assets/ships'; M = []; TANK = next((Polygon(q['outline']).buffer(.5), float(q['floor'])-.5, float(q['top'])+.5) for q in json.load(open(SH+'/space_plan.json')) if q['name'] == 'Shield tank'); wet = lambda p: any(TANK[1] < q[2] < TANK[2] and TANK[0].contains(Point(q[:2])) for a, b in zip(p, p[1:]) for q in (a, b, tuple((u+v)/2 for u, v in zip(a, b))))          # no branch starts in the shield tank and none goes through it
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
    import hull_check as HK; HG = HK.grid()
    def beyond(p):
        """m of the line outside the skin of the 3D hull"""
        n = 0.
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b); k = max(1, math.ceil(L)); n += sum(bool(HK.out([u+(v-u)*(i+.5)/k for u, v in zip(a, b)], HG)) for i in range(k))*L/k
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
    MN = [(r['tag'], r['sys'], u, v) for r in J['F'] if r['tag'].startswith((*MAINS, *(m for M_ in MORE.values() for m in M_))) and (r.get('d') or 0) > .07 and not any(x in r['tag'] for x in ('EN', 'EM', 'suction', 'test', 'discharge', 'zone', 'collector')) for u, v in zip(r['pts'], r['pts'][1:])]; out = json.load(open(WAYS)) if os.path.exists(WAYS) and only else {}
    for t, w in out.items():
        if t not in only:
            for g, a, b in pcs(w['pts'], .0603, .0603): G.append(g); A.append(a); B.append(b); T.append(t if t[0] == 'W' else 'RW-'+t)
    TR = STRtree(G)
    for t, h, c in [(t, h, spray(r).c) for t, h, r in refuges() if state()[t][0]]+fans():
        if only and t not in only: continue
        if t in FIXED:
            tag, p = FIXED[t]; p = [tuple(map(float, q)) for q in p]; why = FF.bad_way(p); assert not why, (t, why); out[t] = dict(main=tag, sys='fire main', pts=p, clash=clash(p, .0603, tag), through=through(p)); print(t, h, 'fixed way', tag, round(plen(p), 1), 'm, through', out[t]['through'], out[t]['clash'], flush=True)
            for g, a, b in pcs(p, .0603, .0603): G.append(g); A.append(a); B.append(b); T.append('RW-'+t)
            TR = STRtree(G); continue
        c = np.array(c); C = []
        for tag, sy, u, v in MN:
            u, v = np.array(u), np.array(v); d = v-u; L = np.linalg.norm(d)
            if h in MORE and c[2] > 12. and not (tag.startswith(('FW-17', 'FW-15 p', 'FW-15 h')) or 'hose riser' in tag): continue          # too high for the shield tank alone: behind the booster
            if not (tag.startswith(MORE[h]) if h in MORE else tag.startswith(FAN_MAINS.get(h, MAINS))) or tag[:5] == 'FW-30' and h not in MORE and (h != 'ENH' or tag[-4:] != 'main' and tag[-5:] != 'hoses') or L < .3 or np.minimum(u, v)[1] > c[1]+75 or np.maximum(u, v)[1] < c[1]-75: continue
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
            for lv in (*(z1-.6 for g, z0, z1 in HS if g.buffer(2).contains(Point(c[:2])) and z0-1 <= c[2] <= z1), c[2]+1.5, m[2]-.5, m[2]+.5, m[2]-1., m[2]-2., m[2]-3., m[2]-5., 3.3, -.7):
                for o in ((0, 1), (1, 0)):
                    p, q = [m], list(m); q[2] = float(lv); p.append(tuple(q))
                    for k in o: q = list(q); q[k] = float(c[k]); p.append(tuple(q))
                    p.append(tuple(map(float, c))); P.append((tag, sy, p))
        P = [(plen(p), a, b, [p[0]]+[q for w, q in zip(p, p[1:]) if math.dist(w, q) > .01]) for a, b, p in P]; P.sort(key=lambda q: q[0]); seen = set()
        for L, tag, sy, p in P[:900]:
            if best and L >= best[0]: break
            if str(p) in seen: continue
            seen.add(str(p))
            if wet(p): continue
            if FF.bad_way(p): continue          # never over a cell, an open gutter or a sodium pipe, never within 3 m of sodium
            n = through(p); co = L+6*n
            if best and co >= best[0]: continue
            co += 50*beyond(p)
            if best and co >= best[0]: continue
            co += 1.5*low(p)
            if best and co >= best[0]: continue
            if h in MORE: co += 2*sum(FWA.near(q)[0] < FWA.DRY for u, v in zip(p, p[1:]) for q in (tuple(u[i]+(v[i]-u[i])*k/max(1, round(math.dist(u, v)/2)) for i in range(3)) for k in range(max(1, round(math.dist(u, v)/2)))))          # rather not near sodium and liquid hydrogen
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
