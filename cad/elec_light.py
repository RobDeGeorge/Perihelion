"""Lighting and small power laid out in the real rooms: lumen method, corridor and emergency lighting, exit signs, sockets. Used by elec_model.py and telecom.py. No drawing here."""
import math, functools, collections, numpy as np, networkx as nx
import basis as B, geom as G, route as R; from geom import *; from sheet import DK, LOBBIES, load; import halls as HL
for _n, _like, _pp in (('First aid', 'Medbay', 6.), ('Suit store', 'Workshop', 6.)): B.TYPES.setdefault(_n, {**B.TYPES[_like], 'people': _pp})          # rooms of 31 December, not yet in basis.py; the same values as in arch_data.py
def _cores():
    """CORES of source/corridors.py: stairs and lifts with the floors they serve. Read as text, because that file needs the modeller's own modules"""
    import ast, os; ns = {}
    for n in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source/corridors.py')).read()).body:
        if isinstance(n, ast.Assign):
            try: exec(compile(ast.Module([n], []), 'corridors.py', 'exec'), ns)
            except Exception: continue
            if 'CORES' in ns: return ns['CORES']
CORES = _cores()                                                       # cad/geom.py still has the stairs of before 30 December: brought up to date here in memory, before the decks are read, as arch_data.py does
if set(G.CORES) != set(CORES) or any(sorted(G.CORES[n][3]) != sorted(c['stops']) for n, c in CORES.items()):
    G.CORES.clear(); G.CORES.update({n: (c['stair'], c['lifts'], c['y'], c['stops']) for n, c in CORES.items()}); _shafts0 = G.shafts
    def _shafts():
        for n, k, b, *q in _shafts0(): yield n, k, (affinity.translate(b, 0, 2*G.CORES[n][2]-b.bounds[1]-b.bounds[3]) if CORES[n].get('turn') else b), *q      # stairs Q face aft
    G.shafts = _shafts
def disk(f):
    """keeps the answers in schedules/.light.pkl until this file, the basis or the plan changes: laying out 960 rooms takes a minute"""
    n = f.__name__
    @functools.wraps(f)
    def g(*a):
        if not _D: _open()
        k = (n, *a)
        if k not in _D: _D[k] = f(*a); _D['new'] = True
        return _D[k]
    return g
_D = {}
def _open():
    import hashlib, pickle, os; h = hashlib.sha1()
    for f in (__file__, B.__file__, G.__file__, R.__file__, f'{G.SRC}/deck_plan.json', f'{G.SRC}/layout.json', f'{R.HERE}/../source/corridors.py'): h.update(open(f, 'rb').read())
    k = h.hexdigest(); f = f'{R.HERE}/schedules/.light.pkl'
    try: q = pickle.load(open(f, 'rb')); _D.update(q if q.get('key') == k else {})
    except Exception: pass
    _D['key'] = k; _D['new'] = False
def keep():
    import pickle, os
    if _D.get('new'): os.makedirs(f'{R.HERE}/schedules', exist_ok=True); f = f'{R.HERE}/schedules/.light.pkl'; pickle.dump({**_D, 'new': False}, open(f'{f}.{os.getpid()}', 'wb')); os.replace(f'{f}.{os.getpid()}', f); _D['new'] = False
# ---- luminaires: tag: (description, lumens, watts, (length, width) or diameter m, family)
LUM = {'L1': ('Recessed LED panel 600 x 600', 2400, 18, (.6, .6), 'panel'), 'L2': ('Recessed LED panel 600 x 600', 3600, 27, (.6, .6), 'panel'), 'L3': ('Recessed LED panel 600 x 600', 5000, 38, (.6, .6), 'panel'), 'L4': ('Recessed LED panel 1200 x 600', 7200, 54, (1.2, .6), 'panel'),
       'D1': ('Recessed LED downlight 150 dia', 900, 8, .15, 'down'), 'D2': ('Recessed LED downlight 200 dia', 1500, 13, .20, 'down'), 'D3': ('Recessed LED downlight 250 dia', 2400, 20, .25, 'down'),
       'S1': ('Sealed LED linear 1200, IP65', 2800, 20, (1.2, .11), 'linear'), 'S2': ('Sealed LED linear 1200, IP65', 4500, 32, (1.2, .11), 'linear'), 'S3': ('Sealed LED linear 1500, IP65', 7500, 53, (1.5, .11), 'linear'),
       'H1': ('LED high bay, IP65', 24000, 160, .45, 'bay'), 'H2': ('LED high bay, IP65', 36000, 240, .45, 'bay'),
       'C1': ('Corridor LED linear 1200 x 100, recessed', 1700, 13, (1.2, .10), 'corr'), 'C2': ('Corridor LED linear 1200 x 200, recessed', 3000, 23, (1.2, .20), 'corr'),
       'W1': ('Stair LED wall light, IP65', 2100, 16, (.6, .10), 'stair'), 'X1': ('Exit sign, LED, green, pictogram 200 high', 0, 4, (.35, .05), 'exit')}
LLF = .81                          # lamp ageing .90 at 50,000 h x dirt .90
_CU = [1.19, 1.08, .98, .88, .79, .72, .66, .60, .56, .52, .48]   # diffuse LED luminaire, ceiling 80 %, walls 50 %, floor 20 %; room cavity ratio 0 to 10
DARK = .87                         # factor for plant, stores and hangar: walls 30 %, ceiling 50 %
WORK, SHR = .80, 1.5               # height of the working plane; largest spacing / height above it
LUX_CORR, LUX_STAIR, LUX_LOBBY = (B.LUX_OTHER[k] for k in ('corridor', 'stair', 'lobby')); LOBBY = 2.4      # a lift lobby: the corridor to 2.4 m each side of a lift door
EM_AVG, EM_MIN, SIGN = 10.8, 1.1, 30.   # NFPA 101 pattern: emergency light along the way out, average and least, lux; furthest view of an exit sign, m
def cu(rcr): return _CU[-1]*10/rcr if rcr >= 10 else float(np.interp(rcr, range(11), _CU))
_down = {'Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin', 'Lounge', 'Observation room', 'Corner lounge', 'Winter garden', 'Lookout', 'Quiet room', 'Mess hall', 'Bridge', 'Reading room', 'Club room', 'Music room'}
_lin = {'Galley', 'Hydroponics', 'Stores', 'Workshop', 'Escape pods', 'Machinery room', 'Laundry', 'Vault', 'Power room', 'Air plant', 'Tank room', 'Deep store', 'Small store', 'Long store', 'Cleaners room', 'Suit store', 'Air handling room', 'Electrical room', 'Telecom room', 'Pump room', 'Plant room', 'Wet riser', 'Power riser', 'Data riser', 'Aft riser', 'Hangar workshop', 'Drive-through', 'Crop hall', 'Harvest room', 'Cold room', 'Water plant', 'Recycling plant', 'Chiller room', 'Switchgear room', 'Battery room', 'Warehouse', 'Parts store', 'Freight lobby', 'Repair shop', 'Suit room'}
KNOWN = set('Crew cabin|Officer cabin|Senior cabin|Pilot cabin|Mess hall|Galley|Lounge|Gym|Medbay|Laboratory|Hydroponics|Office|Briefing room|Operations room|Computer room|Stores|Workshop|EVA prep|Escape pods|Reactor control|Machinery room|Observation room|Bridge|Laundry|Vault|Power room|Air plant|Tank room|Deep store|Storm shelter|Corner lounge|Winter garden|Reading room|Lookout|Study|Quiet room|Locker room|Washroom|Small store|Long store|Cleaners room|Air handling room|Electrical room|Telecom room|Pump room|Plant room|Wet riser|Power riser|Data riser|Aft riser|Ready room|Flight control|Hangar workshop|Drive-through|Hangar bay A|Hangar bay B|Crop hall|Harvest room|Cold room|Water plant|Recycling plant|Chiller room|Switchgear room|Battery room|Warehouse|Parts store|Freight lobby|Quarantine room|Muster hall|Market hall|Sports hall|Club room|Music room|Training room|Repair shop|Pilot mess|Simulator room|Suit room|Fitness room|First aid|Suit store'.split('|'))   # types this set has its own rules for; any other type of basis.TYPES gets rules from its basis values
def value(t, table, rule): """True if the type is in my table; for a type I do not know the rule decides from its basis values"""; return t in table if t in KNOWN else bool(rule(B.TYPES[t]))
def family(r): return 'bay' if r.h > 8 else 'down' if r.type in _down else 'linear' if value(r.type, _lin, lambda q: q['people'] < 1 or q['hazard'] not in ('LH', 'OH1') or q['equip'] >= 50) else 'panel'
def height(r): return min(r.h, 3.4) if r.h < 5 else r.h-.6
def frame(r):
    """unit vectors along the corridor wall and into the room"""
    e = r.fp.minimum_rotated_rectangle.exterior.coords; a = r.along
    if r.shaped or r.area in ('Hangar', 'Bridge'): i = max(range(2), key=lambda i: math.dist(e[i], e[i+1])); a = np.subtract(e[i+1], e[i])/math.dist(e[i], e[i+1])
    a = np.array(a, float); return a, np.array((-a[1], a[0]))
def _grid(r, nu, nv, inset, k):
    """nu x nv points spread over the room; in a room with slanted walls each row is spread over its own width"""
    a, b = frame(r); P = np.array(r.fp.exterior.coords); u, v = P @ a, P @ b; out = []; v0, v1 = v.min(), v.max(); big = 1e3
    for j in range(nv):
        y = v0+(j+.5)*(v1-v0)/nv; s = r.fp.intersection(LineString([a*(u.min()-1)+b*y, a*(u.max()+1)+b*y])); L = [g for g in getattr(s, 'geoms', [s]) if g.geom_type == 'LineString' and g.length > .3]; T = sum(g.length for g in L)
        if not L: continue
        m = max(1, round(nu*T/(u.max()-u.min()))) if k else nu
        for q in range(m):
            t = (q+.5)*T/m
            for g in L:
                if t <= g.length: out.append(np.array(g.interpolate(t).coords[0])); break
                t -= g.length
    I = r.fp.buffer(-inset); I = r.fp if I.is_empty else I; return [np.array(I.exterior.interpolate(I.exterior.project(Point(p))).coords[0]) if I.geom_type == 'Polygon' and not I.contains(Point(p)) else p for p in out]
def _off_walls(r, P, gap=.45):
    W, _ = G.items(r)
    if not W: return P
    out = []
    for p in P:
        for _ in range(3):
            w = min(W, key=lambda w: w.distance(Point(p))); d = w.distance(Point(p))
            if d >= gap: break
            c = np.array(w.exterior.interpolate(w.exterior.project(Point(p))).coords[0]); n = p-c; n = n/np.linalg.norm(n) if d > 1e-6 else np.subtract(p, w.centroid.coords[0]); n = n/(np.linalg.norm(n)+1e-9); q = c+n*gap if d > 1e-6 else p+n*gap
            if not r.fp.buffer(-.2).contains(Point(q)): break
            p = q
        out.append(p)
    return out
EM_ROOMS = {'Machinery room': 2, 'Plant room': 2, 'Pump room': 2, 'Air handling room': 2, 'Chiller room': 2, 'Water plant': 2, 'Recycling plant': 2, 'Air plant': 2, 'Tank room': 1, 'Washroom': 1, 'Locker room': 1, 'Laundry': 1, 'Galley': 1, 'Freight lobby': 1}      # rooms with few people that still get lights on battery: emergency source, fire pump and smoke fan rooms (NFPA 110, NFPA 20), washrooms, lockers, pumps
@disk
def room_lights(z, rid):
    r = next(q for q in DK[z].rooms if q.id == rid); q = B.room(r); A = r.fp.area; a, b = frame(r); P = np.array(r.fp.exterior.coords); Lu, Lv = np.ptp(P @ a), np.ptp(P @ b); h = height(r)-WORK; rcr = 2.5*h*r.fp.length/A; fam = family(r); c = cu(rcr)*(DARK if fam in ('linear', 'bay') else 1); best = None
    for t, (_, lm, w, sz, f) in LUM.items():
        if f != fam: continue
        need = q['lux']*A/(lm*c*LLF)
        for nv in range(1, 40):
            for nu in range(1, 40):
                if nu*nv < need*.9 or nu*nv > need*1.9+4: continue
                su, sv = Lu/nu, Lv/nv; lim = SHR*h
                if su > lim*1.02 and Lu > 2 or sv > lim*1.02 and Lv > 2: continue
                sc = nu*nv*w*(1+.25*abs(math.log(su/sv)))+nu*nv*2.
                if best is None or sc < best[0]*1.25: 
                    pts = _grid(r, nu, nv, min(.35, .2*min(Lu, Lv)), r.fp.area < .93*Lu*Lv); E = len(pts)*lm*c*LLF/A
                    if E >= q['lux'] and (best is None or len(pts)*w*(1+.25*abs(math.log(su/sv)))+len(pts)*2. < best[0]): best = (len(pts)*w*(1+.25*abs(math.log(su/sv)))+len(pts)*2., t, pts, E, su, sv, nu, nv)
    if not best: raise ValueError(f'no lighting layout {rid}')
    _, t, pts, E, su, sv, nu, nv = best; pts = _off_walls(r, pts); an = math.degrees(math.atan2(a[1], a[0]))
    if LUM[t][3].__class__ is tuple and LUM[t][4] == 'linear' and Lv/nv > Lu/nu*1.3: an += 90
    ppl = q['people']; n_em = max(1, math.ceil(len(pts)/6)) if ppl >= 8 or (q['power'] == 1 and r.type not in ('Power riser', 'Data riser')) or A > 150 else min(EM_ROOMS.get(r.type, 0), len(pts)); order = sorted(range(len(pts)), key=lambda i: math.dist(pts[i], R.door_point(r))); em = set(order[:1]) | set(order[::max(1, len(pts)//n_em)][:n_em]) if n_em else set(); em = set(sorted(em, key=order.index)[:n_em])
    ns = 0 if r.type in ('Power riser', 'Data riser', 'Wet riser', 'Aft riser') else max(1, math.ceil(A/90)) if r.h < 8 else 0
    return dict(type=t, pts=[tuple(p) for p in pts], em=em, lux=E, need=q['lux'], rcr=rcr, cu=c, w=len(pts)*LUM[t][2], wm2=len(pts)*LUM[t][2]/A, su=su, sv=sv, shr=max(su, sv)/h, angle=an, nu=nu, nv=nv, sensors=[tuple(p) for p in _sensors(r, ns, pts)], h=height(r))
def _sensors(r, n, lights):
    if not n: return []
    P = _grid(r, n, 1, .5, False); out = []
    for p in P:                                               # clear of the luminaires
        a, b = frame(r); c = [p+a*i*.4+b*j*.4 for i in range(-4, 5) for j in range(-4, 5)]; I = r.fp.buffer(-.4); c = [q for q in c if I.contains(Point(q))] or [p]; out.append(max(c, key=lambda q: min(1.0, min(math.dist(q, l) for l in lights))-.05*math.dist(p, q)))
    return out
def occupancy(r): return 'manual on, off after 20 min' if 'cabin' in r.type else 'always on, dimmed by hand' if B.room(r)['power'] == 1 and B.room(r)['people'] > 1 else 'manual' if r.type in ('Power riser', 'Data riser', 'Wet riser', 'Aft riser') or r.h > 8 else 'on and off by sensor, 15 min'
# ---- corridors
# lights and exit signs that would hang under low pipes of set M on deck 24: (place on the centre line, shift), 0.15 m clear of the pipe afterwards
ASIDE = {-4: [((-67.6, 321.1), (-.3, 0.)), ((-68.9, 317.5), (-.28, .1)), ((-70.1, 314.), (-.15, .26)), ((90.2, 179.3), (-.35, -.31)), ((94., 179.3), (.3, 0.)), ((-68.1, 319.8), (-.28, .1)), ((0., 363.), (0., -.3))]}
def aside(z, p):
    """the point p, moved off a low pipe where one runs there"""
    v = next((v for q, v in ASIDE.get(z, ()) if math.dist(p, q) < .12), None); return p if v is None else (float(p[0])+v[0], float(p[1])+v[1])
@disk
def corridor(z):
    """as _corridor, with more luminaires on the life safety circuits where a third of them is not enough for EM_MIN"""
    L, runs = _corridor(z); L = list(L)
    for _ in range(80):
        a, m, p = _em(z, L, runs)
        if p is None or m >= EM_MIN*1.05: break
        hall = DK[z].hall.buffer(.05); c = [i for i, q in enumerate(L) if q[3] != 'LS'] ; c = [i for i in c if hall.contains(LineString([p, L[i][0]]))] or c
        if not c: break
        i = min(c, key=lambda i: math.dist(L[i][0], p)); L[i] = (*L[i][:3], 'LS', L[i][4])
    return L, runs
SQUARE = 1.42
@functools.lru_cache(None)
def crossings(z):
    """the points where three or four corridors meet"""
    g = R.net(z); return [n for n in g if g.degree(n) > 2 and any(abs(np.dot(_unit(n, p), _unit(n, q))) < .5 for p in g[n] for q in g[n])]
def _unit(a, b): return np.subtract(b, a)/max(math.dist(a, b), 1e-9)
def _lobby(g, w, n, t): return n*LUM[t][1]*cu(5*2.6/w)*LLF/g.area
@functools.lru_cache(None)
def lobbies(z):
    """the lift lobbies of a deck: the corridor to LOBBY each side of the lift doors: [(area, width of the corridor)]"""
    out = []; G_ = collections.defaultdict(list)
    for q in DK[z].doors:
        if q['kind'] != 'lift': continue
        p = np.array(q['p']); e = min(((LineString([a, b]).distance(Point(p)), a, b, w) for P, w, c in DK[z].paths for a, b in zip([*P, P[0]] if c else P, ([*P, P[0]] if c else P)[1:]) if abs(_unit(a, b)[1]) < .3), key=lambda q: q[0]); G_[round(e[1][1], 1)].append((p[0], e[3]))
    for y, q in G_.items(): out.append((box(min(x for x, _ in q)-LOBBY, y-q[0][1]/2, max(x for x, _ in q)+LOBBY, y+q[0][1]/2).intersection(DK[z].hall.buffer(.02)), q[0][1]))
    return out
@functools.lru_cache(None)
def _corridor(z):
    """[(point, direction, type, 'LS' | 'A' | 'B', run number)], straight runs [(a, b, width)]"""
    d = DK[z]; runs = []; done = Polygon()
    for p, w, c in sorted(d.paths, key=lambda q: -LineString(q[0]).length):
        for a, b in zip([*p, p[0]] if c else p, ([*p, p[0]] if c else p)[1:]):
            s = LineString([a, b]).difference(done)
            for g in getattr(s, 'geoms', [s]):
                if g.length > 1.6: runs.append((np.array(g.coords[0]), np.array(g.coords[-1]), w))
        done = unary_union([done, (LinearRing(p) if c else LineString(p)).buffer(w/2, cap_style=2, join_style=2)])
    out = []; k = 0
    for i, (a, b, w) in enumerate(runs):
        L = math.dist(a, b); t = 'C1' if w < 3 else 'C2'; h = 2.6; c = cu(5*h/w); u = (b-a)/L; cr = [float(np.dot(np.subtract(p, a), u)) for p in crossings(z) if abs(np.dot(np.subtract(p, a), (-u[1], u[0]))) < .8]
        s = min(LUM[t][1]*c*LLF/(LUX_CORR*w), SHR*h); n = max(1, math.ceil(L/s))
        for j in range(n):
            x = L*(j+.5)/n; m = next((m for m in cr if abs(x-m) < SQUARE), None)
            if m is not None: x = min((v for v in (m-SQUARE, m+SQUARE) if .1 < v < L-.1), key=lambda v: abs(v-x), default=x)      # no light where corridors cross: cables and pipes need the square
            out.append((tuple(a+u*x), tuple(u), t, ('LS', 'A', 'B')[k % 3], i)); k += 1
    for g, w in lobbies(z):                                                                             # more light in front of the lifts
        P = [q[0] for q in out if g.contains(Point(q[0]))]; t = 'C1' if w < 3 else 'C2'; c0, c1 = map(np.array, g.minimum_rotated_rectangle.exterior.coords[:2]); hall = d.hall.buffer(-.6)
        while _lobby(g, w, len(P), t) < LUX_LOBBY*1.02:
            C = [(np.add(a, np.subtract(b, a)*k_/40), i, _unit(a, b)) for i, (a, b, w_) in enumerate(runs) for k_ in range(41)]; C = [q for q in C if g.contains(Point(q[0])) and hall.contains(Point(q[0])) and all(math.dist(q[0], m) >= SQUARE for m in crossings(z))]
            q = max(C, key=lambda q: min([math.dist(q[0], p) for p in P] or [9])); P.append(tuple(q[0])); out.append((tuple(q[0]), tuple(q[2]), t, ('LS', 'A', 'B')[k % 3], q[1])); k += 1
    return [(aside(z, q[0]), *q[1:]) for q in out], [(tuple(a), tuple(b), w) for a, b, w in runs]
def lobby_lux(z):
    """least average lux of the lift lobbies of a deck, None where there is no lift"""
    L = corridor(z)[0]; return min((_lobby(g, w, sum(LUM[q[2]][1] for q in L if g.contains(Point(q[0])))/LUM['C1'][1], 'C1') for g, w in lobbies(z)), default=None)
def corridor_lux(z): L, runs = corridor(z); A = sum(math.dist(a, b)*w for a, b, w in runs); return sum(LUM[t][1]*cu(5*2.6/w_)*LLF for (_, _, t, _, i) in L for w_ in [runs[i][2]])/A if A else 0
@disk
def emergency_lux(z): return _em(z, *corridor(z))
def _em(z, L, runs):
    """direct light on the corridor centre line from the life safety luminaires alone, at the end of life: (average, least, where)"""
    S = [(np.array(p), LUM[t][1]) for p, _, t, s, _ in L if s == 'LS'] + [(np.array(p), LUM['W1'][1]*.5) for p, _ in stairs(z)]
    if not S: return 0, 0, None
    X = np.array([s[0] for s in S]); F = np.array([s[1] for s in S]); hall = DK[z].hall.buffer(.05); E = []
    for a, b, w in runs:
        a, b = np.array(a), np.array(b); n = max(2, int(math.dist(a, b)/.5))
        for i in range(n):
            p = a+(b-a)*(i+.5)/n; d2 = ((X-p)**2).sum(1); j = np.where(d2 < 400)[0]; e = 0
            for q in j:
                if d2[q] > 9 and not hall.contains(LineString([p, X[q]])): continue
                e += F[q]/math.pi*2.6**2/(2.6**2+d2[q])**2*LLF
            E.append((e, tuple(p)))
    return sum(e for e, _ in E)/len(E), *min(E)
def stairs(z):
    d = DK[z]; out = []
    for n, k, b in d.shaft:
        if k == 'stair' and n in d.stops: out += [(((b.bounds[0]+b.bounds[2])/2, y), n) for y in (b.bounds[3]-.6, b.bounds[1]+.6)]      # one over the landing at the door, one over the landing between the decks
    return out
def stair_lux():
    """the least average of all stairs, two W1 per deck"""
    q = [b.bounds for d in DK.values() for n, k, b in d.shaft if k == 'stair' and n in d.stops]; return min(2*LUM['W1'][1]*cu(5*2.6*(x1-x0+y1-y0)/((x1-x0)*(y1-y0)))*LLF/((x1-x0)*(y1-y0)) for x0, y0, x1, y1 in q)
@disk
def exits(z):
    """exit signs: one over every stair door, then along the corridors so that one is always within SIGN metres: [(point, way out direction or None)]"""
    d = DK[z]; g = net(z); S = [tuple(q['p']) for q in d.doors if q['kind'] == 'stair']; out = [(p, None) for p in S]; src = []
    for p in S: src.append(min(g, key=lambda n: math.dist(n, p)))
    if not src: src = [min(g, key=lambda n: n[1] if z != -60 else abs(n[0])+n[1])] if len(g) else []
    if not src: return []
    D, P = nx.multi_source_dijkstra(g, set(src), weight='length'); have = set(src); cover = lambda n: nx.multi_source_dijkstra_path_length(g, have, weight='length').get(n, 1e9)
    f = nx.Graph()                                                     # finer points so that long straight runs get signs too
    for a, b, q in g.edges(data=True):
        n = max(1, math.ceil(q['length']/4)); pr = a
        for i in range(1, n+1): c = b if i == n else (round(a[0]+(b[0]-a[0])*i/n, 2), round(a[1]+(b[1]-a[1])*i/n, 2)); f.add_edge(pr, c, length=math.dist(pr, c)); pr = c
    D, P = nx.multi_source_dijkstra(f, set(src), weight='length'); have = set(src)
    while True:
        C = nx.multi_source_dijkstra_path_length(f, have, weight='length'); far = [n for n in f if C.get(n, 0) > SIGN*.98]
        if not far: break
        n = min(far, key=lambda n: D.get(n, 1e9)); q = P[n]; k = next((m for m in reversed(q) if g.has_node(m) and g.degree(m) > 2 and C.get(m, 0) > 8 and D[n]-D[m] < SIGN*.9), n); have.add(k); i = P[k][-2] if len(P[k]) > 1 else None; out.append((k, None if i is None else tuple(np.subtract(i, k)/math.dist(i, k))))
    return [(aside(z, p), v) for p, v in out]
# ---- network with the few gaps closed
@functools.lru_cache(None)
def net(z):
    """route.net with the separate parts of one end of the ship joined by the shortest link (marked link=True); far rooms are walked to in a straight line"""
    g = R.net(z).copy(); fwd = lambda c: np.mean([n[1] for n in c]) > 100
    if z == -4 and 'pond' in HL.GARDEN: x0, y0, x1, y1 = HL.GARDEN['pond']; g.remove_edges_from([e for e in g.edges if LineString(e).intersection(box(x0, y0, x1, y1)).length > .05])      # the pond hangs into deck 24: no ceiling void there, every tray and cable goes round it
    while True:
        C = list(nx.connected_components(g)); best = None
        for i, a in enumerate(C):
            for b in C[i+1:]:
                if fwd(a) != fwd(b): continue
                m = min(((math.dist(p, q), p, q) for p in a for q in b)); best = min(best, m) if best else m
        if not best: break
        g.add_edge(best[1], best[2], length=best[0], link=True)
    return g
@functools.lru_cache(None)
def _dist(z, src): return nx.single_source_dijkstra(net(z), src, weight='length')
def tap(z, rid): return net(z).graph['tap'][rid]
def near(z, p): return min(net(z), key=lambda n: math.dist(n, p))
def dist(z, a, b): return _dist(z, a)[0][b]
def path_between(z, a, b): return _dist(z, a)[1][b]
def stub(z, r): return math.dist(tap(z, r.id), R.door_point(r))
def hangar(z, p): return -20.5 if p[0] < 0 else 20.5
def reach(z, src_room, r, p=None):
    """length of cable in plan from the door of a source room to a point in room r (or its furthest corner), along the corridor and square to the walls inside"""
    s = next(q for q in DK[z].rooms if q.id == src_room)
    if z == -60: o = (6.6, 224.) if s.deck.z == -60 else (0., 182.5); f = lambda q: abs(q[0]-o[0])+abs(q[1]-o[1])+6.; return f(p) if p is not None else max(f(q) for q in r.fp.exterior.coords)        # open hangar: trays run round the island and along the bay walls, 6 m of climb
    d = dist(z, tap(z, s.id), tap(z, r.id)) if s.id != r.id else 0; a, b = frame(r); o = R.door_point(r); f = lambda q: abs(np.dot(np.subtract(q, o), a))+abs(np.dot(np.subtract(q, o), b)); return d+(stub(z, s)+stub(z, r) if s.id != r.id else 0)+(f(p) if p is not None else max(f(q) for q in r.fp.exterior.coords))
# ---- things on walls
def wall_points(r, n, phase=.5, keep=.35):
    """n points spread along the walls, clear of the door: [(point, normal into the room)]"""
    I = r.fp.exterior; L = I.length; bl = []
    if r.door is not None: k = I.project(Point(r.door[0])); w = r.door[1]/2+keep; bl.append((k-w, k+w))
    if not bl: bl = [(-.1, .1)]
    a, b = bl[0]; free = L-(b-a); out = []; ccw = I.is_ccw
    for i in range(n):
        t = (b+(i+phase)*free/n) % L; c = I.project(Point(I.interpolate(t))); p = np.array(I.interpolate(c).coords[0])
        for v in I.coords:                                              # not in a corner
            if math.dist(v, p) < .3: c = (c+.35) % L; p = np.array(I.interpolate(c).coords[0]); break
        q = np.array(I.interpolate((c+.02) % L).coords[0]); t_ = q-p; t_ = t_/np.linalg.norm(t_); m = np.array((-t_[1], t_[0]))*(1 if ccw else -1); out.append((tuple(p), tuple(m)))
    return out
_sp = {**dict.fromkeys(('Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin', 'Office', 'Study', 'Operations room', 'Briefing room', 'Reactor control', 'Bridge', 'Flight control', 'Reading room', 'Quarantine room', 'Training room', 'Simulator room'), 3.6), **dict.fromkeys(('Medbay', 'First aid', 'Laboratory', 'Workshop', 'Suit store', 'Galley', 'Hangar workshop', 'Repair shop', 'Harvest room'), 2.4), **dict.fromkeys(('Mess hall', 'Lounge', 'Gym', 'Observation room', 'Corner lounge', 'Winter garden', 'Quiet room', 'Lookout', 'Ready room', 'EVA prep', 'Storm shelter', 'Locker room', 'Washroom', 'Laundry', 'Hydroponics', 'Escape pods', 'Muster hall', 'Market hall', 'Sports hall', 'Club room', 'Music room', 'Pilot mess', 'Suit room', 'Fitness room'), 6.), **dict.fromkeys(('Hangar bay A', 'Hangar bay B'), 15.)}
@disk
def sockets(z, rid): r = next(q for q in DK[z].rooms if q.id == rid); return wall_points(r, max(1 if 'riser' in r.type else 2, math.ceil(r.fp.length/_sp.get(r.type, 9.))))
@disk
def corridor_sockets(z):
    """for cleaning machines, one every 15 m on the corridor wall"""
    out = []
    for a, b, w in corridor(z)[1]:
        a, b = np.array(a), np.array(b); L = math.dist(a, b)
        if L < 8: continue
        n = math.ceil(L/15); t = (b-a)/L; m = np.array((-t[1], t[0])); out += [(tuple(a+t*L*(i+.5)/n+m*w/2), tuple(-m)) for i in range(n)]
    if not out and z in LOBBIES and corridor(z)[1]:      # decks 17, 21 and 32: the lobby is shorter than 8 m and still gets one socket
        a, b, w = max(corridor(z)[1], key=lambda q: math.dist(q[0], q[1])); a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b-a)/L; m = np.array((-t[1], t[0])); out.append((tuple(a+t*L/2+m*w/2), tuple(-m)))
    return out
