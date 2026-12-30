"""Proposed furniture and equipment for the shaped rooms, which have no 3D model. Items stand against walls or free in the room; nothing may overlap, clear space in front stays clear,
and from every clear space there is a way 0.80 wide to the door. layout(r) -> [dict(kind, poly, clear, w, d)]; missing(r) -> what did not fit."""
import math, os, pickle, hashlib, functools, numpy as np, basis as B, geom as G
from collections import Counter
from shapely.prepared import prep
from geom import *
from sheet import DK, HERE, load
SPEC = {  # kind: (text, width along the wall, depth, clear in front, clear each side, low = may stand under a window)
 'WC': ('Toilet cubicle, partitions included', .95, 1.55, .90, 0, 0), 'LAV': ('Wash basin', .70, .50, .90, 0, 1), 'SH': ('Shower cubicle', .95, .95, .90, 0, 0), 'BENCH': ('Bench', 1.50, .40, .70, 0, 1), 'LOCK': ('Lockers, two people', .90, .55, .90, 0, 0),
 'DESK': ('Desk and chair', 1.40, .75, 1.00, 0, 1), 'SHELF': ('Shelves', 1.00, .35, .90, 0, 0), 'TABLE6': ('Table for six', 1.80, .90, .95, 0, 1), 'TABLE4': ('Table for four', 1.20, .90, .95, 0, 1), 'LOUNGER': ('Lounger', .80, 1.90, .80, 0, 1), 'LOWT': ('Low table', .60, .60, .50, 0, 1), 'SOFA': ('Sofa for three', 2.00, .90, .90, 0, 1), 'CHAIR': ('Easy chair', .80, .80, .70, 0, 1), 'COUNTER': ('Counter with sink', 1.80, .60, 1.00, 0, 0),
 'RACK': ('Shelving, 2.10 high', 1.20, .60, .90, 0, 0), 'LRACK': ('Long goods rack', 2.40, .90, 1.20, 0, 0), 'IRACK': ('Long goods rack, double, free standing', 3.60, 1.80, 1.20, 0, 0), 'MS': ('Mop sink', .70, .60, .80, 0, 0), 'TROLLEY': ('Cleaning trolley', .60, .90, .60, 0, 1),
 'PLANTER': ('Planter, low', 2.00, .60, .80, 0, 1), 'BED': ('Planter, free standing', 2.40, 1.20, .90, 0, 1), 'WBENCH': ('Window bench', 1.80, .50, .80, 0, 1),
 'AHU': ('Fresh air unit, coil pull in front', 5.50, 1.60, 1.60, 0, 0), 'FAN': ('Exhaust fan and filter', 1.40, .90, .90, 0, 0), 'PANEL': ('Control panel', .80, .35, 1.07, 0, 0),
 'SWBD': ('Switchboard section', .90, .90, 1.07, 0, 0), 'TR': ('Dry transformer', 1.20, .90, 1.07, .15, 0), 'PB': ('Panelboard', .60, .25, 1.07, 0, 0),
 'TRACK': ('Racks side by side, end against the wall', 1.20, 1.60, .10, 1.00, 0), 'CRAH': ('In-room cooler', .90, .90, .90, 0, 0), 'BACKB': ('Backboard for terminations', 1.20, .15, .90, 0, 0),
 'PUMPS': ('Duty and standby pump on one skid', 1.60, 1.00, .90, 0, 0), 'HX': ('Plate heat exchanger', 1.20, .60, .90, 0, 0), 'VESSEL': ('Expansion vessel', .70, .70, .60, 0, 0), 'SKID': ('Plant skid, to be named by its trade', 3.00, 1.40, 1.20, 0, 0),  'TANK': ('Vessel', 1.50, 1.50, .90, 0, 0),
 'CROP': ('Planted rack, three levels', 6.00, 1.50, .90, 0, 0), 'PRACK': ('Pallet rack along a wall', 5.40, 1.10, 2.40, 0, 0), 'PISL': ('Pallet rack, double, free standing', 5.40, 2.40, 2.40, 0, 0), 'CHILL': ('Chiller', 4.20, 1.90, 1.20, 0, 0), 'LINE': ('Switchboard, six sections', 5.40, .90, 1.50, 0, 0), 'BATT': ('Battery rack', 2.40, .80, 1.10, 0, 0), 'EW': ('Emergency shower and eyewash', .90, .90, .90, 0, 0),
 'STALL': ('Market stall with sink', 2.80, .90, 1.20, 0, 0), 'STAGE': ('Low stage', 4.80, 2.40, 1.20, 0, 0), 'SEATS': ('Row of five seats', 2.75, .60, .60, 0, 1), 'WB': ('Workbench', 2.40, .80, 1.10, 0, 0), 'MACH': ('Machine tool', 2.20, 1.80, 1.10, 0, 0), 'CAGE': ('Trolley cage, parking place', 1.20, .80, 1.20, 0, 1), 'HBED': ('Hospital bed', 1.00, 2.10, .90, .60, 0), 'SIM': ('Simulator cabin', 3.00, 2.40, 1.20, 0, 0), 'SUIT': ('Suit stand', .80, .80, 1.10, 0, 0), 'GYMM': ('Training machine', 1.00, 1.90, .60, 0, 1), 'TREAT': ('Vessel with pumps, on a skid', 2.40, 1.80, 1.10, 0, 0)}
LEFT_EMPTY = {'Wet riser', 'Power riser', 'Data riser', 'Aft riser'}
ISLAND = {'TABLE6', 'TABLE4', 'LOWT', 'IRACK', 'BED', 'CROP', 'PISL', 'CHILL', 'SEATS', 'SIM'}
def program(r):
    """what a room should hold: fixtures from basis.TYPES, the rest by area"""
    t, a = r.type, r.fp.area; f = B.TYPES[t]['fixtures']; n = lambda lo, k, hi: max(lo, min(hi, int(a/k)))
    if t == 'Washroom': return ['WC']*f['WC']+['SH']*f['SH']+['LAV']*f['LAV']
    if t == 'Locker room': return ['SH']*f['SH']+['LAV']*f['LAV']+['LOCK']*n(3, 4.5, 10)+['BENCH']*n(1, 16, 3)
    if t == 'Study': return ['DESK']*4+['SHELF']*n(1, 14, 3)+(['TABLE4'] if a > 38 else [])
    if t == 'Quiet room': return ['LOUNGER']*(6 if a > 22 else 4)+['LOWT']*(1 if a > 26 else 0)+['CHAIR']*(6-(6 if a > 22 else 4))
    if t == 'Small store': return ['RACK']*n(3, 3.6, 16)
    if t == 'Long store': return ['LRACK']*n(3, 9, 12)+['IRACK']*(int(a/45) if a > 60 else 0)
    if t == 'Cleaners room': return ['MS', 'TROLLEY', 'SHELF']
    if t == 'Air handling room': return ['AHU']*(1 if a < 75 else 2)+['FAN', 'PANEL']
    if t == 'Electrical room': return ['SWBD']*n(2, 14, 4)+['TR']*(1 if a < 25 else 2)+['PB']*n(2, 12, 4)
    if t == 'Telecom room': return ['TRACK']*(1 if a < 28 else 2)+['CRAH']*2+['BACKB', 'PB']
    if t == 'Pump room': return ['PUMPS']*n(1, 12, 4)+['HX']*(1 if a < 28 else 2)+['VESSEL', 'PANEL']
    if t == 'Plant room': return ['SKID']*n(2, 26, 7)+['TANK']*n(1, 60, 3)+['PANEL']
    if t == 'Corner lounge': return ['COUNTER']+['SOFA']*3+['TABLE4']*(1 if a > 50 else 0)+['CHAIR']*4
    if t == 'Winter garden': return ['COUNTER']+['PLANTER']*n(3, 14, 7)+['BED']*(1 if a > 70 else 0)+['WBENCH']*3+['TABLE4']*(1 if a > 60 else 0)
    if t == 'Reading room': return ['TABLE6']+(['TABLE4'] if a > 80 else [])+['SHELF']*n(4, 9, 9)+['CHAIR']*4
    if t == 'Lookout': return ['WBENCH', 'CHAIR', 'LOWT']
    if t in LEFT_EMPTY: return []
    if t == 'Crop hall': return ['CROP']*n(1, 16, 16)
    if t == 'Harvest room': return ['COUNTER']*4+['WB']*n(2, 30, 4)+['RACK']*n(3, 14, 10)
    if t == 'Cold room': return ['RACK']*n(4, 7, 20)+['IRACK']*n(0, 45, 3)
    if t == 'Warehouse': return ['PISL']*n(0, 45, 5)+['PRACK']*n(1, 28, 6)
    if t == 'Parts store': return ['IRACK']*n(0, 32, 6)+['RACK']*n(3, 9, 16)
    if t == 'Water plant': return ['TREAT']*n(1, 24, 9)+['TANK']*n(1, 60, 4)+['PANEL', 'COUNTER', 'EW']
    if t == 'Recycling plant': return ['TREAT']*n(2, 30, 6)+['TANK']*2+['PANEL', 'COUNTER', 'EW']
    if t == 'Chiller room': return ['CHILL']*n(1, 70, 3)+['PUMPS']*4+['PANEL']
    if t == 'Switchgear room': return ['LINE']*n(1, 55, 4)+['TR']*2+['PB']*2
    if t == 'Battery room': return ['BATT']*n(2, 9, 12)+['PANEL', 'EW']
    if t == 'Freight lobby': return ['CAGE']*n(2, 15, 8)
    if t == 'Quarantine room': return ['HBED']*int(B.TYPES[t]['people'])+['WC', 'LAV', 'LAV', 'COUNTER', 'EW']
    if t == 'Muster hall': return ['BENCH']*n(4, 12, 14)+['LOCK']*4
    if t == 'Market hall': return ['STALL']*4+['TABLE4']*n(2, 20, 8)
    if t == 'Sports hall': return ['BENCH']*3+['RACK']*2
    if t == 'Club room': return ['COUNTER']+['SOFA']*n(2, 45, 5)+['TABLE4']*n(2, 38, 6)+['CHAIR']*4+['SHELF']*2
    if t == 'Music room': return ['STAGE']+['SEATS']*4+['SHELF']*3
    if t == 'Training room': return ['TABLE6']*min(4, n(1, 26, 4))+['SHELF']*3
    if t == 'Repair shop': return ['WB']*4+['MACH']*n(1, 45, 4)+['RACK']*4+['COUNTER', 'EW']
    if t == 'Pilot mess': return ['COUNTER']*2+['TABLE6']*3
    if t == 'Simulator room': return ['SIM']+['DESK']*2
    if t == 'Suit room': return ['SUIT']*12+['LAV']*2+['COUNTER', 'BENCH', 'BENCH']
    if t == 'Fitness room': return ['GYMM']*6+['BENCH', 'LOCK']
    q = B.TYPES[t]; k = next(k for k, v in B.LIVE.items() if v == q['live']); ppl = int(q['people']); w = [i for f_, m in f.items() for i in [dict(SK='COUNTER').get(f_, f_)]*m if i in SPEC]      # a type this file does not know: its fixtures, and furniture by its live load class
    return w+(['RACK']*n(2, 6, 12) if k == 'store' else ['SKID']*n(1, 30, 5)+['PANEL'] if k in ('plant', 'hangar') else ['DESK']*max(1, min(ppl, int(a/8)))+['SHELF'] if k == 'office' else ['TABLE4']*max(1, min(math.ceil(ppl/4), int(a/14)))+['SOFA']+['SHELF'])
NEAR = {'COUNTER', 'PANEL', 'MS', 'LAV', 'TROLLEY', 'PB'}       # start near the door; everything else starts away from it
OPTION = {'IRACK', 'LRACK', 'RACK', 'LOCK', 'BENCH', 'CROP', 'PISL', 'PRACK', 'BATT', 'CAGE', 'MACH', 'TREAT', 'SHELF', 'CHAIR'}           # as many as fit; leaving one out is no shortage
def _layout(r):
    w = program(r); best = None; key = lambda q: (sum(k not in OPTION for k in q[1]), len(q[1]))
    for i in range(6):
        g = list(dict.fromkeys(w)); g = g[i % len(g):]+g[:i % len(g)] if i < 3 else (g[::-1][i-3:]+g[::-1][:i-3]) if g else g; q = _place(r, sorted(w, key=g.index))
        if best is None or key(q) < key(best): best = q
        if not best[1] or not w: break
    return best[0], [k for k in best[1] if k not in OPTION]
ROWS = {'CROP', 'PISL'}                          # stand in straight rows with even aisles
def _rows(P, al, iw, idp, front, rect, good):
    """the even grid of racks, along or across the room, that holds the most"""
    best = []; al = np.array(al, float)
    for u in (al, np.array((-al[1], al[0]))):
        v = np.array((-u[1], u[0])); q = np.array(P.exterior.coords); a, b = q @ u, q @ v; pu, pv = iw+front, idp+front; nu, nv = int((np.ptp(a)-front)/pu+1e-6), int((np.ptp(b)-front)/pv+1e-6); su, sv = np.ptp(a)-front-nu*pu, np.ptp(b)-front-nv*pv
        for fu in (.5, 0, 1):
            for fv in (.5, 0, 1):
                C = []
                for j in range(nv):
                    for i in range(nu):
                        o = u*(a.min()+front+su*fu+pu*i+iw/2)+v*(b.min()+front+sv*fv+pv*j+idp/2); p = rect(o, u, v, -iw/2, iw/2, -idp/2, idp/2); c = rect(o, u, v, -iw/2-front, iw/2+front, -idp/2-front, idp/2+front)
                        if good(p, c.difference(p)): C.append((len(C), p, c))
                if len(C) > len(best): best = C
    return best
def _place(r, want):
    if not want or not r.door: return [], []
    P = r.fp; P = P if P.exterior.is_ccw else Polygon(list(P.exterior.coords)[::-1]); Q_ = [q for q in r.deck.doors if q.get('room') == r.id]; q = min(Q_, key=lambda q: bool(q.get('second'))); n, t = q['n'], q['t']; e = np.array(q['p'])+n*(q['dep']-.06); w = q['w']; from shapely.ops import nearest_points; e = np.array(nearest_points(P, Point(e))[0].coords[0])
    door = Polygon([e-t*(w/2+.1)-n*.3, e+t*(w/2+.1)-n*.3, e+t*(w/2+.1)+n*1.1, e-t*(w/2+.1)+n*1.1]).intersection(P); inside = prep(P.buffer(.012)); clr_in = prep(P.buffer(.05)); ed = [(np.array(a), np.array(b)) for a, b in zip(P.exterior.coords, list(P.exterior.coords)[1:]) if math.dist(a, b) > .6]; win = [Point(p) for p in r.wins]; dp = Point(e+n*.5); out, miss = [], []; import arch_props as PR; shut_ = PR.keep(r.id); bars = [door, *shut_]; more = []; from shapely.ops import nearest_points as _np
    for q2 in Q_:
        if q2 is not q: n2, t2_, w2 = q2['n'], q2['t'], q2['w']; e2 = np.array(_np(P, Point(np.array(q2['p'])+n2*(q2['dep']-.06)))[0].coords[0]); bars.append(Polygon([e2-t2_*(w2/2+.1)-n2*.3, e2+t2_*(w2/2+.1)-n2*.3, e2+t2_*(w2/2+.1)+n2*1.1, e2-t2_*(w2/2+.1)+n2*1.1]).intersection(P)); more.append(Point(e2+n2*.5))      # the second door stays free too, and there is a way between the two
    clear = []; last = {}; grid = {}; maxd = P.hausdorff_distance(dp)
    winedge = [min((LineString([a, b]).distance(p) for p in win), default=9) < .9 for a, b in ed]
    rect = lambda o, u, v, x0, x1, y0, y1: Polygon([o+u*x0+v*y0, o+u*x1+v*y0, o+u*x1+v*y1, o+u*x0+v*y1])
    def good(p, c):
        return inside.covers(p) and clr_in.covers(c) and not any(p.intersection(b).area > 1e-3 for b in bars) and not any(p.intersection(b).area > 2e-3 for b in clear) and not any(c.intersection(o['poly']).area > 2e-3 for o in out) and not any(c.intersection(k).area > 2e-3 for k in shut_)
    def reach(items, clears):
        f = P.difference(unary_union([o.buffer(-.001) for o in [*items, *shut_]])).buffer(-.395); c = [g for g in polys(f) if g.distance(dp) < .15]; c = unary_union(c) if c else Polygon(); return not c.is_empty and all(c.distance(k) < .15 for k in more) and all(c.distance(k) < .02 for k in clears)
    for kind in want:
        _, iw, idp, front, side, low = SPEC[kind]; C = []; prev = last.get(kind)
        if kind in ROWS:
            if kind not in grid: grid[kind] = _rows(P, r.along, iw, idp, front, rect, good)
            C = list(grid[kind])
        elif kind in ISLAND:
            st = .3 if P.area < 110 else .6; b = P.bounds; al = r.along; ac = np.array((-al[1], al[0]))
            for u, v in ((al, ac), (ac, al)):
                for x in np.arange(b[0]+.05, b[2], st):
                    for y in np.arange(b[1]+.05, b[3], st):
                        o = np.array((x, y))
                        if not P.contains(Point(x, y)): continue
                        p = rect(o, u, v, -iw/2, iw/2, -idp/2, idp/2); c = rect(o, u, v, -iw/2-front, iw/2+front, -idp/2-front, idp/2+front); C.append((Point(x, y).distance(P.representative_point() if P.area < 1 else P.centroid)+(0 if prev is None else 0), p, c))
        else:
            for (a, b), isw in zip(ed, winedge):
                if isw and not low: continue
                L = math.dist(a, b); u = (b-a)/L; v = np.array((-u[1], u[0]))
                for s in np.arange(.02, L-iw-.01, .1 if L < 12 else .2):
                    o = a+u*s+v*.01; m = o+u*iw/2; p = rect(o, u, v, 0, iw, 0, idp); c = rect(o, u, v, -side+.0, iw+side, 0 if side else idp, idp+front); d = Point(m).distance(dp); sc = (d if kind in NEAR else -d) if prev is None else math.dist(m, prev)*2-(0 if kind in NEAR else .1*d); sc += -4 if kind in ('PLANTER', 'WBENCH', 'SOFA', 'CHAIR') and isw and prev is None else 0; sc -= .3*(s < .1 or s > L-iw-.15); C.append((sc, p, c))
        C.sort(key=lambda q: q[0]); done = False; tries = 0
        for sc, p, c in C:
            if not good(p, c.difference(p) if side or kind in ISLAND else c): continue
            tries += 1
            if reach([o['poly'] for o in out]+[p], [o['clear'] for o in out]+[c]): done = True; break
            if tries > 25: break
        if not done: miss.append(kind); continue
        out.append(dict(kind=kind, poly=p, clear=c.difference(p), w=iw, d=idp)); bars.append(p); clear.append(c.difference(p)); last[kind] = tuple(p.centroid.coords[0])
    return out, miss
ALL = {}
def _one(i): r = _R[i]; return r.id, _layout(r)
def everything(procs=2):
    """layouts of all shaped rooms, kept in a file"""
    global _R
    if ALL: return ALL
    import multiprocessing as mp; f = os.path.join(HERE, '.archlayout_rooms.pkl'); old = pickle.load(open(f, 'rb')) if os.path.exists(f) else {}; R = [r for d in DK.values() for r in d.rooms if r.shaped and program(r)]; K_ = {r.id: _key(r) for r in R}; _R = [r for r in R if K_[r.id] not in old]
    if _R:
        with mp.get_context('fork').Pool(procs) as p: old.update({K_[i]: v for i, v in p.imap_unordered(_one, range(len(_R)), chunksize=2)})
        pickle.dump({k: old[k] for k in K_.values()}, open(f, 'wb'))
    ALL.update({i: old[k] for i, k in K_.items()}); return ALL
def _key(r):
    """changes when the room, its doors or windows, its list of items or the way of placing them change"""
    import inspect; w = program(r); D = [(np.round(q['p'], 3).tolist(), np.round(q['n'], 3).tolist(), round(q['w'], 3), round(q['dep'], 3), bool(q.get('second'))) for q in r.deck.doors if q.get('room') == r.id]; import arch_props as PR; return hashlib.sha1(repr((np.round(r.fp.exterior.coords, 3).tolist(), [np.round(g.exterior.coords, 3).tolist() for g in PR.keep(r.id)], D, np.round([tuple(p) for p in r.wins], 3).tolist(), w, sorted((k, SPEC[k]) for k in set(w)), sorted(set(w) & ISLAND), sorted(set(w) & OPTION), sorted(set(w) & set(NEAR)), inspect.getsource(_layout), inspect.getsource(_place))).encode()).hexdigest()
def check():
    """raises if an item leaves its room or two items overlap"""
    for d in DK.values():
        for r in d.rooms:
            L = everything().get(r.id, ([], []))[0]
            for i, a in enumerate(L):
                assert r.fp.buffer(.02).covers(a['poly']), (r.id, a['kind'])
                for b in L[i+1:]: assert a['poly'].intersection(b['poly']).area < .003, (r.id, a['kind'], b['kind'])
if __name__ == '__main__':
    load(); A = everything(); check(); T = {r.id: r for d in DK.values() for r in d.rooms}; k = Counter(T[i].type for i in A); m = {}
    for i, (o, x) in A.items():
        if x: m.setdefault(T[i].type, []).append((i, round(T[i].fp.area), dict(Counter(x))))
    for t in k: print(t, k[t], 'short in', len(m.get(t, [])), m.get(t, [])[:7])
