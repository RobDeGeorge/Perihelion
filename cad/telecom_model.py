"""The telecom systems as data: telecom rooms and enclosures, outlets, wireless, cameras, readers, public address, intercom, clocks, cable lengths, racks, switches, fibre, trays. telecom.py draws it.
    M = telecom_model.model()"""
import math, csv, os, functools, collections, numpy as np, networkx as nx
from geom import *; import basis as B, route as R, elec_light as L, halls as HL; from sheet import DK, load
from elec_model import at, Z, room, REMOTE_R, up, centres, HR
class P(dict): __getattr__ = dict.__getitem__; __setattr__ = dict.__setitem__
load()
# ---------------------------------------------------------------- my values: basis.py has none
CLIMB, DROP, ROW_, END_OUT, LIM = .8, 1.6, 1.6, 3.6, 85.; END_TR = CLIMB+DROP   # m of cable at a source: up to the ladder, down into the rack, along the row to the last rack; at the outlet: drop from the ceiling and slack; the length aimed at when a cable is given to a room
VERT = {88: 8., -60: 8.}; RISER_C = (-2., 237.); ZC_W = {68: 1.15, 0: 1.4, -4: 1.4}; ZC_MORE = {68: ('Computer room', 19, 225), -4: ('Workshop', -80, 161)}      # an enclosure is taken only when it is so much nearer than the telecom room; less on deck 6, where the ladder at the telecom room is full                   # decks without a telecom room: climb to the room of the deck above or below, m
WALL_DB = 30.                              # loss through one steel-faced wall at 5 GHz, dB
AP_EIRP, AP_NEED, AP_EXP, AP_1M = 20., -67., 2.4, 46.9   # dBm radiated, dBm needed, distance exponent, dB lost in the first metre at 5.25 GHz
AP_R, AP_PEOPLE = 11., 30                  # m in the plan and people for one access point
SENS, Q_SP, ABS = 90., 5., .20             # speaker: dB at 1 W and 1 m, directivity; mean absorption of a furnished room
TAPS = (.5, 1, 2, 4, 6, 10, 15, 30); OVER, BED = 15., 75.   # W of the 100 V taps; dB above noise (NFPA 72 pattern), dBA at a pillow
POE = dict(ap=(20., 25.5), cam=(11., 13.), icom=(9., 13.), clock=(5., 7.), phone=(5., 7.))   # W in use, W reserved at the switch
CABLE_D = 7.5; TRAY = (.46, .08); TRAY_CU = .36; TRAY_N = int(TRAY_CU*1000*75*.4/(math.pi/4*CABLE_D**2))   # mm of a Category 6A cable; ladder; its part for copper; cables at 40 % fill
RACK_U, RACK_USE = 42, .75
PHONE = {'Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin', 'Office', 'Study', 'Medbay', 'Laboratory', 'Galley', 'Workshop', 'Operations room', 'Bridge', 'Reactor control', 'Flight control', 'Briefing room', 'Hangar workshop', 'Machinery room', 'Power room', 'Ready room', 'Storm shelter', 'Laundry', 'Air plant', 'Harvest room', 'Water plant', 'Recycling plant', 'Chiller room', 'Switchgear room', 'Warehouse', 'Freight lobby', 'Quarantine room', 'Market hall', 'Training room', 'Repair shop', 'Pilot mess', 'Simulator room'}
CONTROL = {'Bridge': .5, 'Operations room': .4, 'Reactor control': .5, 'Flight control': .5}     # part of the outlets that belong to the ship control network
CAM = {'Mess hall', 'Lounge', 'Gym', 'Observation room', 'Vault', 'Hangar bay A', 'Hangar bay B', 'Drive-through', 'Machinery room', 'Reactor control', 'EVA prep', 'Escape pods', 'Computer room', 'Power room', 'Hangar workshop', 'Storm shelter', 'Switchgear room', 'Battery room', 'Warehouse', 'Freight lobby', 'Muster hall', 'Market hall', 'Sports hall', 'Pilot mess', 'Water plant'}   # never in cabins, medbay, changing rooms or washrooms
READ = {'First aid', 'Suit store', 'Vault', 'Laboratory', 'Workshop', 'Hangar workshop', 'EVA prep', 'Medbay', 'Repair shop', 'Warehouse', 'Parts store', 'Quarantine room'}; OPEN_ = {'Storm shelter', 'Escape pods', 'Ready room', 'Muster hall'}
ICOM = {'First aid', 'Bridge', 'Operations room', 'Reactor control', 'Flight control', 'Machinery room', 'Medbay', 'EVA prep', 'Escape pods', 'Storm shelter', 'Ready room', 'Hangar workshop', 'Galley', 'Power room', 'Air plant', 'Water plant', 'Recycling plant', 'Chiller room', 'Switchgear room', 'Freight lobby', 'Quarantine room', 'Muster hall', 'Cold room'}
CLOCK = {'Mess hall', 'Lounge', 'Gym', 'Briefing room', 'Medbay', 'Operations room', 'Bridge', 'Reactor control', 'Flight control', 'Galley', 'Ready room', 'Hangar workshop', 'Laboratory', 'Workshop', 'EVA prep', 'Harvest room', 'Muster hall', 'Market hall', 'Sports hall', 'Training room', 'Repair shop', 'Pilot mess', 'Fitness room', 'Suit room'}
BASP = {**dict.fromkeys(('Air handling room', 'Pump room', 'Plant room', 'Machinery room', 'Air plant', 'Tank room', 'Electrical room', 'Power room', 'Water plant', 'Recycling plant', 'Chiller room', 'Switchgear room', 'Battery room'), 2), **dict.fromkeys(('Telecom room', 'Galley', 'Laboratory', 'Medbay', 'Hydroponics', 'Laundry', 'Hangar workshop', 'Hangar bay A', 'Hangar bay B', 'Drive-through', 'Winter garden', 'Computer room', 'Crop hall', 'Harvest room', 'Cold room', 'Quarantine room', 'Muster hall', 'Market hall', 'Sports hall', 'Warehouse', 'Repair shop'), 1)}
bas_n = lambda t: BASP.get(t, 0) if t in L.KNOWN else 2 if B.TYPES[t]['equip'] >= 50 and B.TYPES[t]['people'] <= 3 else int(B.TYPES[t]['exhaust'] > 0)   # types without a rule of mine
NO_AP = {'Power riser', 'Data riser', 'Wet riser', 'Aft riser', 'Small store', 'Cleaners room', 'Vault'}
NOISE_C = 45.                              # NC of a corridor
HALLS = [('GDN', 'Garden', 24, 'fwd', 0.), ('HLD', 'Cargo hold', 24, 'fwd', 0.), ('FAB', 'Fabrication hall', 24, 'fwd', 0.), ('ENG-S', 'Engine hall, starboard', 12, 'aft', 1.), ('ENG-P', 'Engine hall, port', 12, 'aft', -1.), ('PLU', 'Upper engine plant', 12, 'aft', 0.), ('PLL', 'Lower engine plant', 12, 'aft', 0.), *[(f'{t}-{s}{i}', f'{n}, {m}, {e}', 12, pt, k) for t, n, pt in (('NAC', 'Nacelle drive', 'aft'), ('SPB', 'Spine cargo bays', 'fwd')) for s, m, k in (('S', 'starboard', 1.), ('P', 'port', -1.)) for i, e in ((1, 'forward half'), (2, 'aft half'))]]   # allowance of outlets
VEH = dict(ap=3, cam=2, data=1)            # vehicle hold on deck 29: devices on each of its four enclosures, two in each hall, on the aft and the forward wall
def _new():
    """(tag, name, deck height, part, place of the enclosure, m of climb and drop, devices (kind, x, y, m further down)) of the cold store, the seed vault, the fore stores and the heat exchanger halls"""
    C, F, H = HL.COLD, HL.FORE, HL.HEAT; v = C['vault']; z = int(C['z0']); out = []
    for i, q in enumerate((1, -1)): out.append((f'CLD{i+1}', 'Cold store, '+('port' if q < 0 else 'starboard'), z, 'fwd', (q*(C['x']-.2), 295.), 16., [('ap', q*36, C['y0']+9, 0), ('ap', q*14.6, 294, 0), ('ap', q*14.6, 316, 0), ('ap', q*33, 307, 0), ('cam', q*(C['dock']-1), C['yd']-1, 0), ('cam', q*1.5, C['yd']+5, 0), ('data', q*(C['x']-.1), 291, 0), ('data', q*(C['dock']-.1), 277, 0), ('icom', q*(C['way_x']-2.5), C['y0']+.3, 0), ('bas', q*31, C['y1']-.2, 0), ('bas', q*37, C['y0']+.2, 0)]))
    out.append(('SDV', 'Seed vault', z, 'fwd', (v[1]-.3, v[2]+3), 16., [('ap', 0, (v[2]+v[3])/2, 0), ('cam', v[0]+1, v[3]-1, 0), ('data', v[1]-5, v[2]+.1, 0), ('icom', 3.5, v[2]+.3, 0), ('bas', 10, v[3]-.2, 0)]))
    out.append(('FST', 'Fore stores', z, 'fwd', (0., F['y1']-.2), 16., [*[('ap', x, (F['y0']+F['y1'])/2, 0) for x in (-30, 0, 30)], ('cam', F['x']-1, F['y0']+1, 0), ('cam', 1-F['x'], F['y0']+1, 0), ('data', 20, F['y1']-.1, 0), ('data', -20, F['y1']-.1, 0), ('icom', F['way_x']-2.5, F['y1']-.3, 0), ('icom', 2.5-F['way_x'], F['y1']-.3, 0)]))
    h = -H['z0']; x0, x1 = H['x0'], H['x1']; (ca, cb), (ha, hb) = H['aft'], H['fore']; dc, dh = H['way_y']
    for i, q in enumerate((1, -1)):
        n = 'port' if q < 0 else 'starboard'
        out.append((f'HX{i+1}H', f'Heat exchanger hall, {n}, hot bay', 0, 'aft', (q*(x0+.2), dh-4), 8., [('ap', q*(x0+4), dh+12, 0), ('ap', q*60, dh+4, h), ('ap', q*75, dh-6, h), ('cam', q*(x1-1), hb-1, 0), ('cam', q*(x0+1), ha+1, 0), ('ctl', q*68, hb-4.6, 0), ('ctl', q*72, hb-4.6, 0), ('icom', q*(x0+.3), dh+2.5, 0), ('bas', q*51, hb-.2, 0), ('bas', q*69, hb-.2, 0)]))
        out.append((f'HX{i+1}C', f'Heat exchanger hall, {n}, cold bay', 0, 'aft', (q*(x0+.2), dc-4), 8., [('ap', q*(x0+4), dc+8, 0), ('ap', q*58, dc, h), ('ap', q*75, dc+3, h), ('cam', q*(x1-1), cb-1, 0), ('data', q*(x0+.1), dc+6, 0), ('icom', q*(x0+.3), dc+2.5, 0), ('bas', q*54, ca+.2, 0), ('bas', q*71, ca+.2, 0)]))
    return out
NEW = _new()
def hall_level(t):
    """weakest wireless level in the middle of the floor squares of a part of a hall, dBm, line of sight"""
    n = next(q for q in NEW if q[0] == t); f = [d for d in n[6] if d[0] == 'ap']; r = {'CLD1': HR['store'], 'CLD2': HR['store'], 'SDV': HR['vault'], 'FST': HR['fore']}.get(t) or HR['hot' if t[-1] == 'H' else 'cold']; q = -1 if t in ('CLD2', 'HX2H', 'HX2C') else 1; f = [d for d in f if not t.startswith('HX') or d[3] > 0]
    d = max(min(math.hypot(q*x-a[1], y-a[2], 8.) for a in f) for x in np.arange(max(r[0], 0 if t.startswith('CLD') else -99)+1, r[2], 2.) for y in np.arange(r[1]+1, r[3], 2.)); return d, AP_EIRP-AP_1M-10*AP_EXP*math.log10(d)
def tr_tags():
    """{telecom room: (tag, True if it is the main one of its deck)}. The main one is the nearest to a data riser; the others take the letter of the electrical room beside them"""
    out = {}
    for z, d in DK.items():
        for pt_ in ('fwd', 'aft'):
            T = [r for r in d.rooms if r.type == 'Telecom room' and part(r.c.y) == pt_]; V = [r for r in d.rooms if r.type in ('Data riser', 'Aft riser')]
            if not T: continue
            no = f'{d.no:02d}'+('R' if pt_ == 'aft' and z > 0 else 'S' if pt_ == 'aft' else ''); m = min(T, key=lambda r: min((r.c.distance(v.c) for v in V), default=abs(r.c.x))); out[m.id] = (f'TR-{no}', True); C = [c for c in centres() if c['z'] == z and not c['main'] and c['part'] == pt_]; free = iter('TUVWXY')
            for r in sorted((r for r in T if r is not m), key=lambda r: r.id): c = min(C, key=lambda c: room(c['elec']['A']).fp.distance(r.fp), default=None); near = c is not None and room(c['elec']['A']).fp.distance(r.fp) < 14 and f"TR-{c['code']}" not in [t for t, _ in out.values()]; out[r.id] = (f"TR-{c['code'] if near else no+next(free)}", False)
    return out
CORE = {'A': at(68, 'Computer room', 19., 225.), 'B': at(0, 'Telecom room', 11., 275.)}; DIST_R = {'A': at(72, 'Computer room', 20., -317.), 'B': at(72, 'Computer room', -20., -317.)}
@functools.lru_cache(None)
def to_rack(rid):
    """m from the door of a source room to its last rack or its enclosure, square to the walls"""
    r = room(rid); return inside(r, r.c.coords[0])+(ROW_ if r.type == 'Telecom room' else 0.)
@functools.lru_cache(None)
def panels_c():
    """{room: [control panels]} of the controls set"""
    out = collections.defaultdict(list); f = f'{R.HERE}/schedules/C_panels.csv'
    if os.path.exists(f): [out['38HC01' if q['Room'] == '38PLAT' else q['Room']].append(q['Panel']) for q in csv.DictReader(open(f))]
    return out
part = lambda y: 'fwd' if y > 100 else 'aft'
# ---------------------------------------------------------------- lengths
def base(z, s, r):
    """m along the corridor from the door of source s to the door of room r"""
    if s.id == r.id: return 0.
    return L._dist(z, L.tap(z, s.id))[0].get(L.tap(z, r.id), 999.)+L.stub(z, s)+L.stub(z, r)
def inside(r, p): a, b = L.frame(r); o = R.door_point(r); q = np.subtract(p, o); return abs(q @ a)+abs(q @ b)
def length(s, z, r=None, p=None):
    """m of cable from a source (dict with room or pt) to a point in room r, or in a corridor when r is None; ends included"""
    e = END_TR+END_OUT
    if s.get('pt') is not None:
        if r is None and s.get('kind') == 'SPINE' and (lambda a, b: b not in L._dist(z, a)[0])(L.near(z, s.pt), L.near(z, p)): return 999.
        return e+abs(s.pt[0]-p[0])+abs(s.pt[1]-p[1])
    q = room(s.room); e += to_rack(s.room)
    if z == 88: return e+VERT[88]+abs(q.c.x-p[0])+abs(q.c.y-p[1])
    if z == -60:
        if q.deck.z == -60: a = R.door_point(q); return e+abs(a[0]-p[0])+abs(a[1]-p[1])+6.
        return e+VERT[-60]+abs(q.c.x)+abs(q.c.y-182.5)+abs(p[0])+abs(p[1]-182.5)+6.
    if r is not None: return e+base(z, q, r)+inside(r, p)
    n = L.near(z, p); return e+L._dist(z, L.tap(z, q.id))[0].get(n, 999.)+L.stub(z, q)+math.dist(n, p)
# ---------------------------------------------------------------- places on ceilings
@L.disk
def ceiling(z, rid, n, tag):
    """n points on the ceiling, evenly spread, clear of the lights"""
    r = room(rid); a, b = L.frame(r); C = np.array(r.fp.exterior.coords); Lu, Lv = np.ptp(C @ a), np.ptp(C @ b); best = min(((abs(math.log((Lu/u)/(Lv/v)))+(u*v-n)*.25, u, v) for u in range(1, n+1) for v in range(1, n+1) if u*v >= n)); pts = L._grid(r, best[1], best[2], .5, r.fp.area < .93*Lu*Lv); lights = L.room_lights(z, rid)['pts']; out = []; I = r.fp.buffer(-.35)
    for p in pts:
        off = dict(ap=(.5, .5), cam=(-1.0, .7), sp=(-.45, -.55))[tag]; c = [np.add(p, a*(i*.3+off[0])+b*(j*.3+off[1])) for i in range(-3, 4) for j in range(-3, 4)]; c = [q for q in c if I.contains(Point(q))] or [np.array(p)]; out.append(tuple(max(c, key=lambda q: min(.75, min(math.dist(q, l) for l in lights))-.04*math.dist(p, q))))
    return out
def dba(q, w, n, hgt, A, spacing):
    """dBA at the worst point of a room from n speakers with w watts each: direct sound of the nearest, 4 dB down at the edge of its cone, plus the reverberant field"""
    lw = SENS+11-10*math.log10(Q_SP)+10*math.log10(w); d = math.hypot(hgt-1.5, spacing/1.41); S = 2*A+4*math.sqrt(A)*hgt; Rc = S*ABS/(1-ABS); return lw+10*math.log10(Q_SP*.4/(4*math.pi*d*d)+4*n/Rc)
# ---------------------------------------------------------------- the model
@functools.lru_cache(None)
def model():
    S = []; dev = []; add = lambda k, z, r, p, **q: (dev.append(P(kind=k, z=z, room=r.id if r is not None else None, p=(float(p[0]), float(p[1])), **q)), dev[-1])[1]
    for z in sorted(DK, reverse=True):
        d = DK[z]; k = 0
        for r in d.rooms:                                                  # ---- rooms
            q = B.room(r); A = r.fp.area; h = L.height(r) if r.h < 8 else r.h-1.; n = int(q['data']); plates = math.ceil(n/2); nc = round(n*CONTROL.get(r.type, 0)/2)
            for i, (p, m) in enumerate(L.wall_points(r, plates, .25) if n else []): add('data', z, r, p, m=m, ports=2 if 2*i+2 <= n else 1, net='control' if i >= plates-nc else 'ship', tag=f'D-{r.id}-{i+1}')
            for i, (p, m) in enumerate(L.wall_points(r, 2*len(panels_c().get(r.id, [])), .75) if panels_c().get(r.id) else []): add('bas', z, r, p, m=m, ports=1, net='bas', tag=f'BAS-{r.id}-{i+1}', panel=panels_c()[r.id][i//2])
            if L.value(r.type, PHONE, lambda q: q['people'] >= 1 and q['data'] >= 4): add('phone', z, r, R.door_point(r), net='ship', tag=f'TEL-{r.id}', on_outlet=True)
            if r.type not in NO_AP:
                m = max(1, math.ceil(A/(AP_R**2*2)), math.ceil(q['people']/AP_PEOPLE))
                for i, p in enumerate(ceiling(z, r.id, m, 'ap')): add('ap', z, r, p, net='ship', ports=1, tag=f'AP-{r.id}'+(f'-{i+1}' if m > 1 else ''))
            if L.value(r.type, CAM, lambda q: q['people'] >= 30 or q['power'] == 1) or q['power'] == 1 and r.type in ('Telecom room', 'Electrical room'):
                m = max(1, math.ceil(A/350))
                for i, p in enumerate(ceiling(z, r.id, m, 'cam')): add('cam', z, r, p, net='safety', ports=1, tag=f'CAM-{r.id}'+(f'-{i+1}' if m > 1 else ''))
            if r.door is not None and ((q['power'] == 1 or r.type in READ or r.type == 'Machinery room') and r.type not in OPEN_):
                p = np.array(r.door[0]); t = r.along if not r.shaped else L.frame(r)[0]; e = min(r.edges, key=lambda e: LineString(e).distance(Point(p))); t = np.subtract(e[1], e[0]); t = t/np.linalg.norm(t); o = np.array((-t[1], t[0])); o = o if not r.fp.contains(Point(p+o*.6)) else -o; g = LineString(e).distance(Point(p)); add('read', z, r, p+t*(r.door[1]/2+.25)-o*0., m=tuple(o), net='door', ports=1, tag=f'CR-{r.id}')
            if r.door is None and r.type == 'Flight control':      # its two doors stand free in the wall of the corridor, D-36-22 and 23
                for i, o_ in enumerate(o_ for o_ in DK[z].doors if r.fp.distance(Point(o_['p'][:2])) < 1.):
                    p = np.array(o_['p'][:2], float); e = min(r.edges, key=lambda e: LineString(e).distance(Point(p))); t = np.subtract(e[1], e[0]); t = t/np.linalg.norm(t); o = np.array((-t[1], t[0])); o = o if not r.fp.contains(Point(p+o*1.2)) else -o; add('read', z, r, p-t*(o_['w']/2+.25), m=tuple(o), net='door', ports=1, tag=f'CR-{r.id}-{i+1}')
            for kd, T, ru in (('icom', ICOM, lambda q: q['power'] == 1), ('clock', CLOCK, lambda q: q['people'] >= 8)):
                if L.value(r.type, T, ru): (p, m), = L.wall_points(r, 1, .08 if kd == 'icom' else .5); add(kd, z, r, p, m=m, net='safety', ports=1, tag=f"{'IC' if kd == 'icom' else 'CL'}-{r.id}")
            if 'riser' in r.type: continue
            need = max(65., q['nc']+7+OVER, BED if 'cabin' in r.type else 0); m = max(1, math.ceil(A/26)) if r.h < 8 else math.ceil(A/420); sp = math.sqrt(A/m); w = next((t for t in TAPS if dba(q, t, m, h, A, sp) >= need+3.), TAPS[-1]); lv = dba(q, w, m, h, A, sp)
            for i, p in enumerate(ceiling(z, r.id, m, 'sp')[:max(m, 1)]): add('sp', z, r, p, net='pa', w=w, side='AB'[(i+k) % 2], tag=f'SP-{r.id}'+(f'-{i+1}' if m > 1 else ''), level=lv, need=need)
            k += 1
        run = L.corridor(z)[1]; c = collections.Counter()                 # ---- corridors
        for a, b, w in run:
            a, b = np.array(a), np.array(b); Lg = math.dist(a, b); t = (b-a)/Lg; nn = np.array((-t[1], t[0]))
            for kd, step, off in (('ap', 20., .35), ('sp', 6., -.35), ('cam', 30., .7), ('icom', 60., w/2)):
                if Lg < dict(ap=5., sp=2.5, cam=8., icom=25.)[kd]: continue
                m = max(1, math.ceil(Lg/step))
                for i in range(m):
                    if kd == 'sp': c['s'] += 1; h = 2.6; wt = next(x for x in TAPS if SENS+10*math.log10(x)-20*math.log10(math.hypot(h-1.5, Lg/m/2))-4 >= NOISE_C+7+OVER+3.); lv = SENS+10*math.log10(wt)-20*math.log10(math.hypot(h-1.5, Lg/m/2))-4
                    c[kd] += 1; f = i/m if kd == 'cam' else (i+.5)/m; add(kd, z, None, a+t*max(.6, Lg*f)+nn*off, m=tuple(-nn) if kd == 'icom' else tuple(t), net='ship' if kd == 'ap' else 'pa' if kd == 'sp' else 'safety', ports=0 if kd == 'sp' else 1, tag=f"{dict(ap='AP', sp='SP', cam='CAM', icom='IC')[kd]}-{d.no:02d}-{c[kd]}", **(dict(w=wt, side='AB'[c['s'] % 2], level=lv, need=NOISE_C+7+OVER) if kd == 'sp' else {}))
    alone = collections.Counter(q.room for q in dev if q.kind == 'sp'); cs_ = collections.defaultdict(list); [cs_[q.z].append(q) for q in dev if q.kind == 'sp' and q.room is None]
    for q in dev:                                                          # a room with one speaker hangs on the other loop than the corridor speaker outside its door
        if q.kind == 'sp' and q.room and alone[q.room] == 1 and cs_[q.z]: o = R.door_point(room(q.room)); q.side = 'BA'['AB'.index(min(cs_[q.z], key=lambda x: math.dist(x.p, o)).side)]
    by = collections.defaultdict(list)
    for q in dev: by[q.z, part(q.p[1])].append(q)
    # ---------------------------------------------------------------- telecom rooms and enclosures
    TG = tr_tags()
    for z in sorted(DK, key=lambda z: (z in VERT, -z)):
        d = DK[z]
        for pt_ in ('fwd', 'aft'):
            D = [q for q in by[z, pt_] if q.kind not in ('sp', 'phone')]
            if not D: continue
            T = [r for r in d.rooms if r.type == 'Telecom room' and part(r.c.y) == pt_]; no = f'{d.no:02d}'+('R' if pt_ == 'aft' and z > 0 else 'S' if pt_ == 'aft' else ''); src = []
            if T: src += [P(tag=TG[r.id][0], kind='TR', room=r.id, z=z, pt=None, code=no, part=pt_, main=TG[r.id][1]) for r in sorted(T, key=lambda r: (not TG[r.id][1], TG[r.id][0]))]; S += src
            elif z in VERT: src.append(next(s for s in S if s.kind == 'TR' and s.z == 80 and s.part == 'fwd') if z == 88 else min((s for s in S if s.kind == 'TR' and s.z == -52), key=lambda s: abs(room(s.room).c.y-182.5)))
            tiers = [('Plant room',), ('Stores', 'Long store', 'Small store', 'Electrical room', 'Computer room', 'Hangar workshop', 'Parts store', 'Warehouse', 'Repair shop'), ('Freight lobby', 'Harvest room', 'Training room', 'Fitness room', 'Office', 'Study', 'Workshop', 'Laundry', 'Reactor control'), ('Data riser', 'Aft riser')]     # where an enclosure may hang, best first
            far = lambda q, s: length(s, z, room(q.room) if q.room else None, q.p); left = [q for q in D if not src or min(far(q, s) for s in src) > LIM]; k = 0
            if z == 0 and pt_ == 'aft':                                       # the spine: hybrid fibre and power cable to small enclosures in the corridor
                ys = sorted(q.p[1] for q in left if q.p[1] > -350); n = math.ceil((ys[-1]-ys[0])/130); S += [P(tag=f'ZC-23-S{i+1}', kind='SPINE', room=None, z=z, pt=(1.75, ys[0]+(ys[-1]-ys[0])*(i+.5)/n), code=no, part=pt_) for i in range(n)]; src += S[-n:]; left = [q for q in left if min(far(q, s) for s in src) > LIM]
            for n_, ty in enumerate(tiers):
                C = [P(tag='', kind='ZC', room=r.id, z=z, pt=None, code=no, part=pt_) for r in d.rooms if part(r.c.y) == pt_ and r.type in ty and (r.type != 'Plant room' or r.id == REMOTE_R.get(z))]
                while left and C:
                    hit = lambda s: [q for q in left if far(q, s) <= LIM]; s = max(C, key=lambda s: (len(hit(s)), -sum(far(q, s) for q in left))); g = hit(s)
                    if not g or n_ < 2 and len(g) < 3 < len(left): break
                    k += 1; s.tag = f'ZC-{no}-{k}'; S.append(s); src.append(s); left = [q for q in left if q not in g]; C.remove(s)
            j = 0
            while left:                                                       # what is left lies along far corridors: a small enclosure in the corridor itself
                p = max((q.p for q in left), key=lambda p: sum(abs(p[0]-q.p[0])+abs(p[1]-q.p[1]) < 60 for q in left)); j += 1; g_ = min((LineString(e) for e in L.net(z).edges), key=lambda e: e.distance(Point(p))); u0 = g_.project(Point(p)); p = max((g_.interpolate(min(max(u0+k_, 0), g_.length)).coords[0] for k_ in (0, 3, -3, 6, -6)), key=lambda c: min(3, min((math.dist(c, q.p) for q in D if not q.room), default=3))); p = to_wall(z, p, D); s = P(tag=f'ZC-{no}-C{j}', kind='SPINE', room=None, z=z, pt=p, code=no, part=pt_); S.append(s); src.append(s); left = [q for q in left if far(q, s) > LIM]
            for s in sorted((s for s in src if s.kind == 'ZC' or s.kind == 'SPINE' and '-C' in s.tag), key=lambda s: sum(far(q, s) <= LIM for q in D)):      # drop an enclosure when the others reach everything
                o = [x for x in src if x is not s]
                if o and all(min(far(q, x) for x in o) <= LIM for q in D): src = o; S = [x for x in S if x is not s]
            if z in ZC_MORE and pt_ == 'fwd':                                    # one more enclosure where the ladder at the telecom room would be over 75 % full
                s = P(tag=f'ZC-{no}-{k+1}', kind='ZC', room=ZC_MORE[z] if isinstance(ZC_MORE[z], str) else at(z, *ZC_MORE[z]), z=z, pt=None, code=no, part=pt_); S.append(s); src.append(s)
            for q in by[z, pt_]:
                if q.kind == 'sp': q.L = 0.; continue      # speakers get their telecom room from their fire zone, telecom_sys.zones
                if q.kind == 'phone': continue
                l = [(far(q, s), s) for s in src]; ok = [t for t in l if t[0] <= LIM] or l; q.L, s = min(ok, key=lambda t: t[0]*(1 if t[1].kind == 'TR' else ZC_W.get(z, 1.8) if pt_ == 'fwd' else 1.8)); q.site = s.tag
    for t, nm, n, pt_, sd in HALLS: s = P(tag=f'ZC-{t}', kind='HALL', room=None, z={'PLU': 32, 'PLL': -48}.get(t, 0), pt=None, code='23' if pt_ == 'fwd' else '23S', part=pt_, name=nm, n=n); S.append(s)
    import telecom_prop; telecom_prop.sites(S, P)
    V = HL.VEH; zv = int(V['z0']); xm, yv = (V['x0']+V['x1'])/2, (V['y0'], V['y1']); i = 0
    for sx in (1, -1):                                                      # the vehicle hold: every enclosure serves its half of a hall
        for y0, inn in ((yv[0], 1), (yv[1], -1)):
            i += 1; s = P(tag=f'ZC-VEH{i}', kind='HOLD', room=None, z=zv, pt=(sx*xm, y0+inn*.3), code='24', part='fwd'); S.append(s); far_ = lambda p: END_TR+END_OUT+abs(p[0]-s.pt[0])+abs(p[1]-s.pt[1])+2*(V['z1']-V['z0']-2)
            for kd, P_ in (('ap', [(sx*(V['x0']+(V['x1']-V['x0'])*(k+.5)/3), y0+inn*(yv[1]-yv[0])/4) for k in range(3)]), ('cam', [(sx*(V['x0']+1), y0+inn*1.), (sx*(V['x1']-1), y0+inn*1.)]), ('data', [(sx*(xm+1.5), y0+inn*.1)])):
                assert len(P_) == VEH[kd]
                for k, p in enumerate(P_): add(kd, zv, None, p, m=(0., float(inn)), net='safety' if kd == 'cam' else 'ship', ports=2 if kd == 'data' else 1, tag=f"{dict(ap='AP', cam='CAM', data='D')[kd]}-VEH-{i}{k+1}", hold=True, site=s.tag, L=far_(p) if kd != 'data' else END_TR+END_OUT+2.)
    for t, nm, z, pt_, pt, drop, dv in NEW:                                 # the halls with a layout of their own: one enclosure each part, every cable from it
        s = P(tag=f'ZC-{t}', kind='HOLD', room=None, z=z, pt=pt, code='24' if pt_ == 'fwd' else '23S', part=pt_, name=nm, hall=True); S.append(s); k = collections.Counter()
        for kd, x, y, dz in dv:
            c_ = kd == 'ctl'; kd = 'data' if c_ else kd; k[kd] += 1; add(kd, z, None, (x, y), m=(0., 1.), net={'cam': 'safety', 'icom': 'safety', 'bas': 'bas'}.get(kd, 'control' if c_ else 'ship'), ports=2 if kd == 'data' else 1, tag=f"{dict(ap='AP', cam='CAM', data='D', icom='IC', bas='BAS')[kd]}-{t}-{k[kd]}", hold=True, hall=True, dz=dz, site=s.tag, L=END_TR+END_OUT+abs(x-pt[0])+abs(y-pt[1])+drop+dz)
    used = {q.get('site') for q in dev}; S = [s for s in S if s.tag in used or s.kind in ('TR', 'HALL')]; n = collections.Counter(); new = {}
    for s in S:                                                             # numbers without gaps
        if s.kind in ('ZC', 'SPINE'): a, b = s.tag.rsplit('-', 1); k = f"{a}-{b.rstrip('0123456789')}"; n[k] += 1; new[s.tag] = f'{k}{n[k]}'
    for s in S: s.tag = new.get(s.tag, s.tag)
    for s in S:                                                             # the telecom room an enclosure hangs on: the nearest of its deck
        if s.kind == 'TR': continue
        T = [t for t in S if t.kind == 'TR' and t.z == s.z and t.part == s.part] or [next(t for t in S if t.tag == ('TR-24' if s.z == -24 else TG[min((r for r in TG if Z(r) == -52), key=lambda r: abs(room(r).c.y-182.5))][0] if s.z == -60 else 'TR-06R' if s.part == 'aft' else 'TR-23'))]; p = s.pt or (room(s.room).c.coords[0] if s.room else None); s.up = (min(T, key=lambda t: math.dist(room(t.room).c.coords[0], p)) if p else T[0]).tag
    for q in dev: 'site' in q and q.__setitem__('site', new.get(q.site, q.site))
    M = dict(S={s.tag: s for s in S}, dev=dev); import telecom_sys as TS; TS.extra(M); TS.zones(M); size(M); TS.backbone(M); power(M); TS.channels(M); trays(M); L.keep(); return M
def to_wall(z, p, D):
    """the place of an enclosure at the wall of a corridor: 0.32 in front of it, clear of doors and of devices on the wall"""
    hall = DK[z].hall; doors = [q['p'] for q in DK[z].doors]; best = None
    for a, b in L.net(z).edges:
        s = LineString([a, b])
        if s.distance(Point(p)) > 8 or s.length < 2: continue
        t = np.subtract(b, a)/s.length; n = np.array((-t[1], t[0]))
        for k in np.arange(.8, s.length-.7, .4):
            c = np.array(s.interpolate(k).coords[0])
            for e in (1, -1):
                w = next((x for x in np.arange(.7, 3.2, .05) if not hall.contains(Point(c+n*e*x))), None)
                if w is None or any(not hall.contains(Point(c+n*e*(w-.1)+t*g)) or hall.contains(Point(c+n*e*(w+.1)+t*g)) for g in (-.35, .35)): continue
                q = c+n*e*(w-.32); d = min([math.dist(q, x) for x in doors] or [9]); m = min([math.dist(q, x.p) for x in D if x.room is None and x.kind == 'icom'] or [9])
                if d < 1.3 or m < 1.: continue
                sc = math.dist(q, p)
                if best is None or sc < best[0]: best = (sc, (round(float(q[0]), 2), round(float(q[1]), 2)))
    return best[1] if best else tuple(p)
def size(M):
    """switches, patch panels, amplifiers, racks, power and heat of every room and enclosure"""
    S = M['S']; G = collections.defaultdict(list); [G[q.site].append(q) for q in M['dev'] if q.get('site')]
    phones = collections.Counter(q.room for q in M['dev'] if q.kind == 'phone'); site = {q.room: q.site for q in M['dev'] if q.kind == 'data'}; ph = collections.Counter(site[r] for r in phones if r in site)
    for t, s in S.items():
        D = G[t]; s.n = {k: 0 for k in ('ship', 'safety', 'bas', 'control')}; hall = next((h[2] for h in HALLS if t == 'ZC-'+h[0]), 0); s.count = collections.Counter(q.kind for q in D); s.dev = D
        for q in D:
            if q.kind not in ('sp', 'etel') and q.net in s.n: s.n[q.net] += q.ports
        s.doors = s.count['read']; s.dc = math.ceil(s.doors*(1+B.SPARE)/16); s.n['safety'] += s.dc                # one port for each door controller
        if hall: s.n.update(ship=round(hall*.5), safety=round(hall*.25)+s.n['safety'], bas=hall-round(hall*.5)-round(hall*.25)); s.count['data'] = hall
        s.sw = {}
        for k, n in s.n.items():
            m = n*(1+B.SPARE); big, r_ = divmod(m, 48); big = int(big); s.sw[k] = dict(n48=big+(1 if r_ > 24 else 0), n24=1 if 0 < r_ <= 24 else 0)
        s.poe = sum(POE[q.kind][0] for q in D if q.kind in POE and not q.get('own'))+ph[t]*POE['phone'][0]+hall*3.; s.poe_max = sum(POE[q.kind][1] for q in D if q.kind in POE and not q.get('own'))+ph[t]*POE['phone'][1]+hall*4.; s.phones = ph[t]; n48 = sum(v['n48'] for v in s.sw.values()); n24 = sum(v['n24'] for v in s.sw.values()); s.budget = n48*1440+n24*740
        s.ports = sum(s.n.values()); s.panels = math.ceil((s.ports-s.dc)*(1+B.SPARE)/48); s.core = [a for a in 'AB' if t == {'A': 'TR-12', 'B': 'TR-13'}[a]]
        s.elec = n48*.16+n24*.07+(.35 if s.kind == 'TR' else .04)+.9*len(s.core)+.05*s.dc
def power(M):
    """racks, power and heat: after the zones and the backbone are known"""
    import telecom_sys as TS
    for t, s in M['S'].items():
        s.rk = TS.racks(M, s); s.racks = len(s.rk) if s.kind == 'TR' else 0; s.cab = 0 if s.kind == 'TR' else len(s.rk); s.pa = {a: TS.pa_battery(M, t, a) for a in 'AB'} if s.kind == 'TR' and M['by_tr'].get(t) else {}; q0 = sum(q.q0 for q in s.pa.values())/1000; ch = sum(q.ah*48*.1 for q in s.pa.values())/1000      # charger at a tenth of the ampere hours
        s.kw = s.elec+s.poe/.9/1000+q0+ch+.012*s.doors; s.heat = s.elec+s.poe*.111/1000+q0+.15*ch
def trays(M):
    """copper cables on every piece of corridor, {z: {(a, b): number}}"""
    E = collections.defaultdict(collections.Counter)
    for q in M['dev']:
        if q.kind in ('sp', 'phone', 'etel') or q.z in (88, -60) or q.get('hold'): continue
        s = M['S'][q.site]; z = q.z
        if s.pt is not None: a, b = L.near(z, s.pt), L.near(z, q.p)
        else: a = L.tap(z, s.room); b = L.tap(z, q.room) if q.room else L.near(z, q.p)
        w = L.path_between(z, a, b)
        for e in zip(w, w[1:]): E[z][tuple(sorted(e))] += q.ports
    M['ftray'] = FT = collections.defaultdict(collections.Counter); at_ = lambda e: M['S'][e].room if e in M['S'] else None
    for q in M['bb']:                                                       # fibre in the other compartment: telecom rooms to risers, to each other and to enclosures. Ladder, no copper
        for e in (q.fr, q.to):
            r_ = at_(e) or {'CORE-A': CORE['A'], 'CORE-B': CORE['B'], 'DIST-R-A': DIST_R['A'], 'DIST-R-B': DIST_R['B']}.get(e); s = M['S'].get(e); z = Z(r_) if r_ else s.z if s else None
            if z in (None, 88, -60) or s and s.kind in ('HALL', 'HOLD'): continue
            a = L.tap(z, r_) if r_ else L.near(z, s.pt); o = q.to if e == q.fr else q.fr; b_ = M['S'].get(o); same = b_ and b_.z == z and b_.kind not in ('HALL', 'HOLD') and part(room(b_.room).c.y if b_.room else b_.pt[1]) == part(a[1])
            if same and e == q.to: continue
            if same: b = L.tap(z, b_.room) if b_.room else L.near(z, b_.pt)
            else: V = [r for r in DK[z].rooms if r.type in ('Data riser', 'Aft riser') and part(r.c.y) == part(a[1])]; b = L.tap(z, min(V, key=lambda r: abs(L._dist(z, a)[0].get(L.tap(z, r.id), 999.)-(0 if q.tag[-1] == 'A' else 0))).id) if V else None
            if b is None or b not in L._dist(z, a)[0]: continue
            w = L.path_between(z, a, b)
            for e_ in zip(w, w[1:]): k = tuple(sorted(e_)); E[z][k] = E[z][k]; FT[z][k] += 1
    w = sorted((n for n in L.net(0) if n[1] < 150 and abs(n[0]) < 3), key=lambda n: n[1]); w = L.path_between(0, w[0], w[-1]); [E[0].__setitem__(tuple(sorted(e)), E[0][tuple(sorted(e))]) for e in zip(w, w[1:])]
    M['tray'] = E
if __name__ == '__main__':
    import telecom_model as T_, telecom_sys as TS; M = T_.model(); c = collections.Counter(q.kind for q in M['dev']); print(c, 'ports', sum(q.get('ports', 0) for q in M['dev'] if q.kind == 'data'))
    for t, s in M['S'].items():
        l = [q.L for q in s.dev if q.kind not in ('sp', 'etel')]; print(t, s.room and room(s.room).type, s.room or s.pt, dict(s.count), s.n, 'max %.0f' % max(l or [0]), 'racks', [TS.units(x[1]) for x in s.rk], 'kW %.1f heat %.1f' % (s.kw, s.heat), 'poe %.0f/%.0f' % (s.poe_max, s.budget), s.ups, {a: (q.amps, round(q.w), q.ah) for a, q in s.pa.items()})
    bad = [q for q in M['dev'] if q.get('L', 0) > LIM]; print('over', LIM, len(bad), [(q.tag, round(q.L)) for q in bad][:40]); print({DK[z].no: max(E.values()) for z, E in M['tray'].items() if E}, TRAY_N); print({DK[z].no: max(E.values()) for z, E in M['ftray'].items() if E}); print(M['seg'], M['spine'])
    sp = [q for q in M['dev'] if q.kind == 'sp']; low = {q.room or q.tag: (round(q.level), q.need, q.w) for q in sp if q.level < q.need+3}; print('quiet', len(low), list(low.items())[:9], collections.Counter(q.w for q in sp))
    for k in M['zones']: print(k.tag, k.tr, {a: (q.n, round(q.w), q.ch, round(q.m), q.mm2, round(q.db, 2)) for a, q in k.loop.items()})
    for q in M['bb']: print(q.tag, q.fr, q.to, q.strands, q.used, round(q.m), q.how)
    print(M['horn']); print(M['chan']); print(M['dist'], TM_CORE if 0 else CORE); [print(q) for q in TS.lost(M)]
