"""Telecom systems that hang on the devices of telecom_model.py: fire zones and speaker loops, emergency telephones, stairs, lifts and halls, backbone cables, cores, racks unit by unit, wireless channels, what is lost when one thing fails."""
import functools, json, math, os, subprocess, sys, collections, numpy as np
from geom import *; import geom as G_; import basis as B, route as R, elec_light as L, halls as HL; from sheet import DK
import telecom_model as TM
P, Z, room = TM.P, TM.Z, TM.room; HERE = os.path.dirname(os.path.abspath(__file__))
# ---------------------------------------------------------------- values of this design
LINE_DB = 3.                               # speaker level kept in hand for the loss of the line
MODULE, PER_AMP = 250., 2                  # W of an amplifier channel; channels in an amplifier of 500 W
RHO = 17.5/1000*1.2                        # ohm mm2/m of warm copper
SIZES = (2.5, 4., 6., 10., 16.)            # mm2
QUIET_CTL, QUIET_AMP, AMP_EFF = 30., 6., .85   # W of a loop controller, of a sleeping amplifier; efficiency
HORN, HORN_W = 107., 30.                   # dB at 1 W and 1 m, W: horn speaker of a hall
HALL_NOISE = 85.                           # dBA, first value for every hall
CH_N, AP_COR = 12, 14.                     # channels of 40 MHz; dBm radiated in corridors
DOORS_CTL = 16                             # doors on one controller
PHONE_T = {'Air handling room', 'Plant room', 'Pump room', 'Machinery room', 'Air plant', 'Water plant', 'Recycling plant', 'Chiller room', 'Electrical room', 'Telecom room', 'Power room', 'Switchgear room', 'Battery room', 'Tank room', 'Vault', 'Reactor control', 'Bridge', 'Flight control', 'Storm shelter', 'Computer room', 'Hangar workshop', 'Operations room'}
CORES = L.CORES
# ---------------------------------------------------------------- from the fire set
_ASK = r'''
import sys, json, io, contextlib
Q = json.loads(sys.stdin.read())
with contextlib.redirect_stdout(io.StringIO()):
    import fire_calc as FC, fire_plan as FP; X = FC.run(); FP.X = X; err = ''
    try: import fire; fire.X = X; pan = {t: [v['room'], v['bat']] for t, v in fire.by_panel().items()}
    except Exception as e: pan = {}; err = repr(e)
    PC = FC.PC; out = dict(room={}, pt=[], pan=pan, err=err); memo = {}
    for n, q in X['dk'].items():
        for i, m in q['rooms'].items(): out['room'][i] = m.get('zone')
    def tap(n, b):
        if (n, b) not in memo: q = X['dk'][n]; s = q['src'].get(b); t = FC.R.net(q['z']).graph['tap']; memo[n, b] = (t[s][0] if s in t else 0., q['zones'].get(b, 1) > 1)
        return memo[n, b]
    for n, b, x, y in Q: out['pt'].append(FC.cell(n, (x, y), *tap(n, b)))
print('@@'+json.dumps(out, default=str))
'''
@functools.lru_cache(None)
def _fire(q):
    """the answer is kept until a file of the fire or plumbing model or the plan changes: that model needs minutes"""
    import glob, hashlib, pickle; d = os.environ.get('FIRE_TREE', HERE); h = hashlib.sha1(q.encode()); [h.update(open(f, 'rb').read()) for f in sorted(glob.glob(f'{d}/fire*.py')+glob.glob(f'{d}/plumb*.py'))+[f'{G_.SRC}/deck_plan.json']]; f = f'{HERE}/schedules/.zones_T.pkl'
    try: o = pickle.load(open(f, 'rb'))
    except Exception: o = {}
    if o.get('key') != h.hexdigest(): o = dict(key=h.hexdigest(), v=_fire_run(q)); pickle.dump(o, open(f, 'wb'))
    return o['v']
def _fire_run(q):
    r = subprocess.run([sys.executable, '-c', _ASK], input=q, capture_output=True, text=True, cwd=os.environ.get('FIRE_TREE', HERE)); k = r.stdout.find('@@')      # its own process: the plumbing part changes the corridor nets while it runs
    if k < 0: raise RuntimeError('fire model: '+r.stderr[-1500:])
    return json.loads(r.stdout[k+2:])
def fire(pts=()): return _fire(json.dumps([list(p) for p in pts]))
# ---------------------------------------------------------------- stairs, lifts, refuges
def stair_list(): return [P(name=n, label=c.get('label', 'STAIRS AFT'), x=c['stair'], y=c['y'], stops=sorted(c['stops'], reverse=True), turn=c.get('turn', 0)) for n, c in CORES.items()]
def lift_list(): return [P(tag=f"{'F' if n == 'Fore' else 'A' if n == 'Aft' else n}{i+1}", core=n, x=x, y=c['y'], stops=c['stops']) for n, c in CORES.items() for i, x in enumerate(c['lifts'])]
def refuges(): return [P(hall=q['hall'], p=q['p'], n=q['n'], room=q['room'], tag=f'R{i+1}') for i, q in refuge_list()]
from elec_refuges import refuge_list
# ---------------------------------------------------------------- halls
@functools.lru_cache(None)
def halls():
    """[P(code, name, z floor, [rect], height of the horns, noise, telecom room)] of every big hall that has people in it"""
    V, C, F, H, G, D, E, W, A = HL.VEH, HL.COLD, HL.FORE, HL.HEAT, HL.GARDEN, HL.HOLD, HL.ENGINE, HL.HALL, HL.FAB; o = []; add = lambda c, n, z, r, nz=HALL_NOISE, tr='TR-24': o.append(P(code=c, name=n, z=z, rects=r, h=6., noise=nz, tr=tr))
    add('VEHS', 'Vehicle hold, starboard', V['z0'], [(V['x0'], V['y0'], V['x1'], V['y1'])]); add('VEHP', 'Vehicle hold, port', V['z0'], [(-V['x1'], V['y0'], -V['x0'], V['y1'])])
    add('CLD', 'Cold store and dock', C['z0'], [(-C['dock'], C['y0'], C['dock'], C['yd']), (-C['x'], C['yd'], C['x'], C['y1'])]); add('SDV', 'Seed vault', C['vz'], [(C['vault'][0], C['vault'][2], C['vault'][1], C['vault'][3])]); add('FST', 'Fore stores', F['z0'], [(-F['x'], F['y0'], F['x'], F['y1'])])
    add('GDN', 'Garden', G['z0'], [(-G['hx'], G['y0'], G['hx'], G['y1'])], nz=65., tr='TR-23'); add('HLD', 'Main cargo hold', D['z0'], [(-D['hx'], D['y0'], D['hx'], D['y1'])], tr='TR-23'); add('FAB', 'Fabrication hall', A['z0'], [(-A['hx'], A['y0'], A['hx'], A['y1'])], tr='TR-23')
    for q, n in ((1, 'starboard'), (-1, 'port')):
        m = lambda a, b: tuple(sorted((q*a, q*b))); x = m(E['x0'], E['x1']); add('ENG'+('S' if q > 0 else 'P'), 'Engine hall, '+n, 0., [(x[0], E['y0'], x[1], E['y1'])], tr='TR-06R'); x = m(H['x0'], H['x1']); add('HX'+('S' if q > 0 else 'P'), 'Heat exchanger hall, '+n, 0., [(x[0], H['aft'][0], x[1], H['aft'][1]), (x[0], H['fore'][0], x[1], H['fore'][1])], tr='TR-06R')
    add('RCT', 'Reactor hall', 0., [(-W['hx'], W['y0'], W['hx'], W['y1'])], tr='TR-06R')
    if hasattr(HL, 'PLANT'):
        Q = HL.PLANT; [add(c, n, z[0], [(-Q['hx'], Q['y0'], Q['hx'], Q['y1'])], tr=t) for c, n, z, t in (('PLU', 'Upper engine plant', Q['up'], 'TR-03R'), ('PLL', 'Lower engine plant', Q['low'], 'TR-06R'))]
    if hasattr(HL, 'NAC'):
        Q, W_ = HL.NAC, HL.SPINE
        for s, n, k in (('S', 'starboard', 1), ('P', 'port', -1)):
            add('NAC'+s, f'Nacelle drive, {n}', Q['floor'], [(k*Q['x']-Q['half'], Q['y0'], k*Q['x']+Q['half'], Q['y1'])], tr='TR-06R')
            add('SPB'+s, f'Spine cargo bays, {n}', W_['z0'], [(min(k*W_['x0'], k*W_['x1']), W_['y0'], max(k*W_['x0'], k*W_['x1']), W_['y1'])], tr='TR-23')
    if hasattr(HL, 'TANK'):
        Q = HL.TANK; [add('TNK'+s, f'Water tank gallery, {n}', Q['z0'], [tuple(sorted((k*Q['x0'], k*(Q['xg']))))[:1]+(Q['y0'],)+tuple(sorted((k*Q['x0'], k*(Q['xg']))))[1:]+(Q['yg'],)], nz=70., tr='TR-23') for s, n, k in (('S', 'starboard', 1), ('P', 'port', -1))]
    return o
@functools.lru_cache(None)
def horns(code):
    """horn speakers of a hall, 6 m over the floor on walls, columns and galleries, so close that every point has its level -> (places, level at the worst point, need with the line loss)"""
    h = next(q for q in halls() if q.code == code); need = max(65., h.noise+15)+LINE_DB; best = None
    for st in (30., 27., 24., 21., 18., 16., 14., 12., 10., 8.):
        pts = []
        for x0, y0, x1, y1 in h.rects: nx_, ny_ = max(1, math.ceil((x1-x0)/st)), max(1, math.ceil((y1-y0)/st)); pts += [(x0+(i+.5)*(x1-x0)/nx_, y0+(j+.5)*(y1-y0)/ny_) for i in range(nx_) for j in range(ny_)]
        if len(pts) < 2: x0, y0, x1, y1 = h.rects[0]; pts = [(x0+(x1-x0)*f, (y0+y1)/2) if x1-x0 > y1-y0 else ((x0+x1)/2, y0+(y1-y0)*f) for f in (.25, .75)]
        q = np.array(pts); lv = 999.; w_ = HORN_W if h.noise > 75 else 4.
        for x0, y0, x1, y1 in h.rects: g = np.array([(x, y) for x in np.arange(x0+.5, x1, 2.) for y in np.arange(y0+.5, y1, 2.)]); d2 = ((g[:, None]-q[None])**2).sum(2)+(h.h-1.5)**2; lv = min(lv, float((HORN+10*math.log10(w_)-4+10*np.log10((1/d2).sum(1))).min()))      # 4 dB: beside the axis of the horn
        best = (pts, lv, need, w_)
        if lv >= need: break
    return best
# ---------------------------------------------------------------- devices that are not on the data network
def extra(M):
    """stairs, lift cars, halls, refuges, emergency telephones"""
    dev = M['dev']; near = lambda z: min(DK, key=lambda k: abs(k-z)); add = lambda k, z, p, **q: dev.append(P(kind=k, z=near(z), room=q.pop('room', None), p=(float(p[0]), float(p[1])), hold=True, m=q.pop('m', (0., -1.)), **q))
    for s in stair_list():
        t = s.label.split()[-1].title() if len(s.label.split()[-1]) > 2 else s.label.split()[-1]
        for i, z in enumerate(s.stops): n = f'{round((92-z)/4):02d}'; lo = (s.x-.5, s.y-(.9 if not s.turn else -.9)); add('sp', z, lo, net='pa', w=4, side='AB'[i % 2], tag=f'SP-ST{t}-{n}', level=93., need=75., zone=f'stairs {t}', stair=s.name); add('etel', z, (lo[0]+1., lo[1]), net='fire', tag=f'ET-ST{t}-{n}', stair=s.name)
    for l in lift_list(): add('sp', max(l.stops), (l.x, l.y-1.), net='pa', w=2, side='A', tag=f'SP-LIFT-{l.tag}', level=90., need=75., zone=f'lift cars {l.core}', lift=l.tag); add('etel', max(l.stops), (l.x+.4, l.y-1.4), net='fire', tag=f'ET-LIFT-{l.tag}', lift=l.tag)
    M['horn'] = {}
    for h in halls():
        pts, lv, need, w_ = horns(h.code); M['horn'][h.code] = (len(pts), lv, need, w_)
        for i, p in enumerate(pts): add('sp', h.z, p, net='pa', w=w_, side='AB'[i % 2], tag=f'SP-{h.code}-{i+1}', level=lv, need=need-LINE_DB, zone=h.name, horn=h.code)
    import telecom_prop; telecom_prop.add(M, P)
    for r in refuges(): add('etel', r.p[2], r.p, m=r.n, net='fire', tag=f'ET-RFG-{r.tag}', refuge=r.hall)
    for z, d in list(DK.items()):
        for r in d.rooms:
            if r.type in PHONE_T or B.room(r)['power'] == 1 and 'riser' not in r.type: (p, m), = L.wall_points(r, 1, .2); add('etel', z, p, room=r.id, m=m, net='fire', tag=f'ET-{r.id}'); dev[-1]['hold'] = False
blk = lambda y: 'fwd' if y > 100 else 'aft'
FREE = (1, 14, 15, 22, 25, 29, 30, 35.5, 38)                         # decks that the fire set does not cut by the corridor net
def zones(M):
    """a zone of the fire set for every speaker; loops, amplifiers and the room that feeds them"""
    D = [q for q in M['dev'] if q.kind == 'sp']; cor = [q for q in D if q.room is None and not q.get('zone') and DK[q.z].no not in FREE and not (q.p[1] < 100 and q.z < 68)]; F = fire([(DK[q.z].no, blk(q.p[1]), *q.p) for q in cor]); M['facp'] = F['pan']; nm = lambda z: str(z[1]) if isinstance(z, (list, tuple)) else z or 'all'
    for q, n in zip(cor, F['pt']): q.zone = n
    own = lambda q: 'bridge' if q.z == 88 else 'engine plant way' if q.p[1] < -350 and q.z < 64 else 'reactor housing deck 7' if q.p[1] < 100 and q.z == 64 else 'way to the crop core' if q.z == 36 else 'way to the water tanks' if q.z == 4 else 'way to the seed vault' if q.z == -8 else ('bay 1' if q.p[0] >= 0 else 'bay 2') if q.z == -60 else 'lift lobby' if q.z == -24 else 'spine' if q.z == 0 and q.p[1] < 100 else None
    ZN = collections.defaultdict(list)
    for q in D:
        if not q.get('zone'): q.zone = own(q) or nm(F['room'].get(q.room))
        ZN[('-', 'all', q.zone) if q.get('stair') or q.get('lift') or q.get('horn') else (DK[q.z].no, blk(q.p[1]), q.zone)].append(q)
    S = M['S']; T = [s for s in S.values() if s.kind == 'TR']; H = {h.name: h.tr for h in halls()}; import telecom_prop; H.update({v[0]: 'TR-06R' for v in telecom_prop.H.values()}); out = []
    for (n, b, z), q in ZN.items():
        c = np.mean([x.p for x in q], axis=0); dz = q[0].z
        if n == '-': t = H.get(z) or min((t for t in T if t.part == blk(c[1])), key=lambda t: (min(abs(t.z-x.z) for x in q), math.dist(room(t.room).c.coords[0], c))).tag
        else: C = [t for t in T if t.part == b]; zn = -52 if dz == -60 else min({t.z for t in C}, key=lambda v: abs(v-dz)); C = [t for t in C if t.z == zn]; t = min(C, key=lambda t: math.dist(room(t.room).c.coords[0], c)).tag
        tag = (f"PZ-{n:02d}{'R' if b == 'aft' and dz > 0 else ''}-" if n != '-' else 'PZ-')+z.upper().replace('STARBOARD', 'S').replace('PORT', 'P').replace(',', '').replace('FORWARD', 'FWD').replace('MIDDLE', 'MID').replace(' ', '-'); k = P(tag=tag, deck=n, part=b, zone=z, tr=t, dev=q, loop={})
        for sd in 'AB':
            l = [x for x in q if x.side == sd]; w = sum(x.w for x in l); ch = math.ceil(w*(1+B.SPARE)/MODULE) if w else 0; m = loop_m(S[t], l) if l else 0.; br = max(1, ch); I = w/100/br; mm = next((a for a in SIZES if drop_db(I, m/br, a) <= LINE_DB), SIZES[-1]); k.loop[sd] = P(n=len(l), w=w, ch=ch, m=m, mm2=mm, db=drop_db(I, m/br, mm) if l else 0.)
        for x in q: x.site = t; x.L = 0.; x.pz = tag
        out.append(k)
    M['zones'] = sorted(out, key=lambda k: (99 if k.deck == '-' else k.deck, k.part != 'fwd', k.zone)); by = collections.defaultdict(list); [by[k.tr].append(k) for k in out]; M['by_tr'] = by
def drop_db(I, m, mm2):
    """loss at the far end of a loop that is cut at one side and fed from the other: speakers evenly spread, so half the full drop"""
    return -20*math.log10(max(1-I*2*m*RHO/mm2/2/100, .01))
def loop_m(s, D):
    """m of cable of one loop: out along the corridors and back another way, and in and out of every room"""
    E = set(); m = 0.; seen = set(); c0 = room(s.room).c.coords[0]
    if D[0].get('horn'): h = np.array([x.p for x in D]); return 2*float(np.ptp(h[:, 0])+np.ptp(h[:, 1]))+2*sum(abs(a-b) for a, b in zip(c0, h.mean(0)))+4*len(D)
    if D[0].get('stair') or D[0].get('lift'): z = [x.z for x in D]; return 2*(max(z)-min(z))+2*sum(abs(a-b) for a, b in zip(c0, D[0].p))+(150. if D[0].get('lift') else 20.)
    if s.z != D[0].z: return 2*(abs(s.z-D[0].z)+40)+2*float(np.ptp([x.p[0] for x in D])+np.ptp([x.p[1] for x in D]))+4*len(D)
    if (room(s.room).c.y > 100) != (D[0].p[1] > 100): return 2*(68+float(np.ptp([x.p[1] for x in D])))+4*len(D)
    a = L.tap(s.z, s.room)
    for x in D:
        w = L.path_between(s.z, a, L.tap(s.z, x.room) if x.room else L.near(s.z, x.p)); E |= {tuple(sorted(e)) for e in zip(w, w[1:])}
        if x.room and x.room not in seen: seen.add(x.room); m += 2*(L.stub(s.z, room(x.room))+math.sqrt(room(x.room).fp.area))
        elif x.room: m += math.sqrt(26.)
    return m+1.5*sum(math.dist(*e) for e in E)+10.                          # 1.5 and not 2: where a loop goes round a block it does not run twice in one corridor
def pa_battery(M, tr, sd):
    """P(quiet W, alarm W, kWh, Ah at 48 V, amplifiers with the spare one) of one side of a telecom room: 24 h of standby, then 15 min of alarm"""
    l = [k.loop[sd] for k in M['by_tr'].get(tr, [])]; amps = math.ceil(sum(q.ch for q in l)/PER_AMP)+1; w = sum(q.w for q in l); q0 = QUIET_CTL+amps*QUIET_AMP; q1 = QUIET_CTL+w/AMP_EFF; e = (q0*24+q1*.25)/1000; ah = e*1000/48*1.2/.8; return P(q0=q0, q1=q1, kwh=e, ah=next(a for a in (50, 100, 150, 200, 300, 400, 600) if a >= ah), amps=amps, w=w)
# ---------------------------------------------------------------- backbone
RIS = {'A': ('Data riser', -2., 217.), 'B': ('Data riser', -2., 258.), 'C': ('Data riser', -2., 237.), 'R': ('Aft riser', -5.4, -272.)}
def riser_tap(z, k):
    t, x, y = RIS[k]; r = [r for r in DK[z].rooms if r.type == t and math.dist(r.c.coords[0], (x, y)) < 12]; return (r[0].id, L.tap(z, r[0].id), L.stub(z, r[0])) if r else None
def to_riser(z, rid, k):
    q = riser_tap(z, k) or (riser_tap(z, 'A') if k == 'B' else None); return None if q is None else L.dist(z, L.tap(z, rid), q[1])+q[2]+L.stub(z, room(rid))
def way(a, b, side='A'):
    """m of cable between two rooms, through a riser when they are on two decks -> (m, name of the way)"""
    ra, rb = room(a), room(b); za, zb = ra.deck.z, rb.deck.z; ya, yb = ra.c.y > 100, rb.c.y > 100
    if a == b: return 6., 'inside the room'
    if za == zb and ya == yb: return TM.base(za, ra, rb)+8., 'data ladder'
    if ya != yb:                                                                # through the spine on deck 23
        aft, fwd = (b, a) if ya else (a, b); zf = room(fwd).deck.z; e = L.near(0, (0., 158.)); q = to_riser(room(aft).deck.z, aft, 'R')+room(aft).deck.z; g = riser_tap(0, side) or riser_tap(0, 'A'); f = L.dist(0, e, L.tap(0, fwd))+L.stub(0, room(fwd)) if zf == 0 else L.dist(0, e, g[1])+g[2]+abs(zf)+to_riser(zf, fwd, side); return q+430.+(10. if side == 'B' else 0.)+f+8., f'Aft riser, spine side {side}, '+('data ladder of deck 23' if zf == 0 else f'Data riser {side}')
    m = []
    if ya and min(za, zb) < -4 < max(za, zb):                                   # down riser A or B to deck 24, along its ladder, down riser C
        (hi, zh), (lo, zl) = ((a, za), (b, zb)) if za > zb else ((b, zb), (a, za)); g = riser_tap(-4, side) or riser_tap(-4, 'A'); c = riser_tap(-4, 'C'); u, v = to_riser(zh, hi, side), to_riser(zl, lo, 'C')
        if g and c and u is not None and v is not None: return u+zh+4+g[2]+L.dist(-4, g[1], c[1])+c[2]-4-zl+v+8., f'Data riser {side}, deck 24, Data riser C'
    for q in ('R',) if not ya else ('C',) if min(za, zb) < -4 else ('B', 'A') if side == 'B' else ('A',):
        u, v = to_riser(za, a, q), to_riser(zb, b, q)
        if u is not None and v is not None: m.append((u+v+abs(za-zb)+8., f"{'Aft riser' if q == 'R' else 'Data riser '+q}"))
    return m[0] if m else (999., 'no way found')
def star(M):
    """the links of the ship and safety networks: every telecom room to a distribution switch on each side, those to the cores"""
    T = [s for s in M['S'].values() if s.kind == 'TR']; core = TM.CORE; at = lambda t: next(s.room for s in T if s.tag == t); dist = dict(UA=core['A'], LA=at('TR-12'), UB=at('TR-13'), LB=at('TR-13'), RA=TM.DIST_R['A'], RB=TM.DIST_R['B']); M['dist'] = dist; out = []
    def add(name, sd, a, b, n): m, h = way(a, b, sd); out.append(P(name=name, side=sd, a=a, b=b, n=n, m=m, how=h, z=sorted((room(a).deck.z, room(b).deck.z)), aft=[room(q).c.y < 100 for q in (a, b)]))
    for t in T: [add(t.tag, sd, t.room, dist[('R' if t.part == 'aft' else 'U' if t.z >= 68 else 'L')+sd], 2) for sd in 'AB']
    for g in 'LR': [add(f"Distribution {'U and L' if g+sd == 'LB' else g}, {sd}", sd, dist[g+sd], core[sd], 8) for sd in 'AB']
    add('Core A to core B, 1', 'A', core['A'], core['B'], 4); add('Core A to core B, 2', 'B', core['A'], core['B'], 4); M['star'] = out; ring = 4; seg = {}
    for part in ('fwd', 'aft'):
        lev = sorted({t.z for t in T if t.part == part}, reverse=True); seg[part] = {}
        for sd in 'AB':
            seg[part][sd] = l = []
            for a, b in zip(lev, lev[1:]):
                n = ring
                for q in out:
                    if q.side != sd or q.a == q.b: continue
                    if all(q.aft) and part == 'aft' or not any(q.aft) and part == 'fwd': n += q.n if q.z[0] <= b and q.z[1] >= a else 0
                    elif any(q.aft) and not all(q.aft): z_ = room(q.a if q.aft[0] == (part == 'aft') else q.b).deck.z; n += q.n if z_ >= a and b >= 0 else 0
                l.append((a, b, n))
    M['seg'] = seg; M['spine'] = {sd: ring+sum(q.n for q in out if q.side == sd and any(q.aft) and not all(q.aft)) for sd in 'AB'}
def to_way(u): return L.stub(u.z, room(u.room))+L._dist(u.z, L.tap(u.z, u.room))[0].get(L.near(u.z, (0., -420.)), 150.)      # m from a telecom room to the head of the duct beside stairs L
def backbone(M):
    """every fibre cable: [P(tag, fr, to, strands, used, m, how, kind)]. fr and to are rooms, enclosures, cores or risers"""
    star(M); S = M['S']; T = [s for s in S.values() if s.kind == 'TR']; out = []; main = {t.code: t for t in T if t.main}; seg = M['seg']; mx = lambda q: max(n for *_, n in q); core, dist = TM.CORE, M['dist']; add = lambda tag, a, b, st, us, m, how, kind: out.append(P(tag=tag, fr=a, to=b, strands=st, used=us, m=m, how=how, kind=kind)); two = lambda rid, sd: sum(q.n for q in M['star'] if q.side == sd and (q.a == rid) != (q.b == rid))
    for sd in 'AB':
        add(f'BB-F-{sd}', 'TR-03', 'TR-24', 96, mx([q for q in seg['fwd'][sd] if q[1] >= -4]), 105., 'Data riser A, middle core' if sd == 'A' else 'Data riser B, bow core; on decks 3 to 6 riser A in a 2 h duct', 'riser'); add(f'BB-H-{sd}', 'TR-24', 'TR-36', 48, mx([q for q in seg['fwd'][sd] if q[0] <= -4]), 90., 'Data riser C, decks 24 to 36'+(', 2 h duct' if sd == 'B' else ''), 'riser'); add(f'BB-R-{sd}', 'TR-03R', 'TR-06R', 48, mx(seg['aft'][sd]), 40., 'Aft riser'+(', 2 h duct' if sd == 'B' else ''), 'riser')
        add(f'BB-S-{sd}', f'BB-R-{sd}', f'BB-F-{sd}', 48, M['spine'][sd], 540., 'Data lane of the spine' if sd == 'A' else 'Port cargo bay beside the spine; under the corridor floor in the jump drive hall', 'spine'); g = room(core[sd]); add(f'BB-CORE-{sd}', f'CORE-{sd}', f'BB-F-{sd}', 96, two(g.id, sd), to_riser(g.deck.z, g.id, sd)+8., f'Data ladder to Data riser {sd}, splice', 'core'); g = room(dist['R'+sd]); add(f'BB-DIST-{sd}', f'DIST-R-{sd}', f'BB-R-{sd}', 48, two(g.id, sd), to_riser(g.deck.z, g.id, 'R')+8., 'Data ladder to the Aft riser, splice', 'core')
    add('BB-CORE-X', 'CORE-A', 'BB-F-B', 48, 4, to_riser(room(core['A']).deck.z, core['A'], 'B')+8., 'Second link between the cores, side B', 'core'); add('BB-CORE-Y', 'CORE-B', 'BB-F-A', 48, 4, to_riser(0, core['B'], 'A')+8., 'First link between the cores, side A', 'core')
    for t in T:
        if t.main: t.ups = []; continue
        o = sorted((*way(t.room, u.room), u.tag) for u in T if u is not t and u.part == t.part and (u.main or u.z == t.z)); a = next(q for q in o if q[2] == main[t.code].tag); b = next((q for q in o if q[2] != a[2] and S[q[2]].main), a); t.ups = [a[2], b[2]]; [add(f'BB-{t.tag[3:]}-{sd}', q[2], t.tag, 24, 8, q[0], q[1], 'room') for sd, q in zip('AB', (a, b))]
    two_ = {'TR-24': 'TR-35', 'TR-23': 'TR-24', 'TR-06R': 'TR-05R'}
    for s in (s for s in S.values() if s.kind != 'TR'):
        o = []; hall = s.kind in ('HALL', 'HOLD')
        if s.kind == 'SPINE' and '-S' in s.tag: o = [(L.dist(0, L.near(0, s.pt), L.tap(0, S['TR-23'].room))+12, 'data ladder, from the bow end', 'TR-23'), (L.dist(0, L.near(0, s.pt), riser_tap(0, 'R')[1])+68+to_riser(68, S['TR-06R'].room, 'R')+12, 'data ladder, from the aft end, Aft riser', 'TR-06R')]
        elif s.tag in ('ZC-PLU', 'ZC-PLL'): o = sorted((to_way(u)+abs(u.z-s.z)+40., 'duct beside stairs L', u.tag) for u in T if u.main and u.part == 'aft' and u.z in (68, 72))
        elif hall: p = s.pt or HALL_P.get(s.tag) or ((0., 230.) if s.part == 'fwd' else (0., -400.)); o = [(abs(room(S[u].room).c.x-p[0])+abs(room(S[u].room).c.y-p[1])+abs(S[u].z-s.z)+25., 'riser, wall of the hall', u) for u in (s.up, two_[s.up])]
        else:
            for u in T:
                if u.part != s.part: continue
                if s.z == -60: u.z == -52 and o.append((abs(room(u.room).c.y-182.5)+(math.dist(room(s.room).c.coords[0], (0., 182.5)) if s.room else 40.)+30., 'stairs F, wall of the hangar', u.tag))
                elif s.pt and s.pt[1] < -350 and s.z < 64: u.z in (68, 72) and u.main and o.append((to_way(u)+abs(u.z-s.z)+14., 'duct beside stairs L', u.tag))
                elif abs(u.z-s.z) > 4: continue
                elif s.room: o.append((*way(s.room, u.room), u.tag))
                elif u.z == s.z: o.append((L.dist(s.z, L.near(s.z, s.pt), L.tap(s.z, u.room))+12., 'data ladder', u.tag))
                else:
                    for k in 'AB' if s.part == 'fwd' else 'R': q, v = riser_tap(s.z, k), to_riser(u.z, u.room, k) if riser_tap(u.z, k) else None; q and v is not None and o.append((L.dist(s.z, L.near(s.z, s.pt), q[1])+q[2]+v+16., 'Aft riser' if k == 'R' else 'Data riser '+k, u.tag))
            o.sort()
        o = o or [(60., 'data ladder', s.up)]; a = o[0]; b = next((q for q in o if q[2] != a[2] and (hall or s.kind == 'SPINE' or q[0] <= B.CABLE_MAX)), None); s.up = a[2]; s.ups = [a[2]]+([b[2]] if b else []); add(f'BB-{s.tag[3:]}-A', a[2], s.tag, 12, 6, a[0], a[1], 'encl'); b and add(f'BB-{s.tag[3:]}-B', b[2], s.tag, 12, 6, b[0], b[1], 'encl')
    M['bb'] = out; end = collections.Counter({t.tag: 0 for t in T})
    for q in out:
        for e in {q.fr, q.to} & set(S): end[e] += q.strands
    for t in T:
        if t.main and t.tag not in ('TR-03', 'TR-24', 'TR-36', 'TR-03R', 'TR-06R'): end[t.tag] += 96                # its splice trays on the two riser cables
    M['ends'] = end; return out
HALL_P = {f'ZC-{t}-{s}{i+1}': (k*x, y) for t, x, ys in (('NAC', 141.9, (-222., -360.)), ('SPB', 2.7, (52., -98.))) for i, y in enumerate(ys) for s, k in (('S', 1), ('P', -1))}      # two enclosures in each of the long halls, each in the middle of its half: no place is over 75 m along the hall from one
JOINTS, SPLICES = 6, 4                      # connector pairs and splices of a link: a panel at each end and at the main room, splice trays at risers
def fibre_loss(m): return m/1000*.4+JOINTS*.5+SPLICES*.1
# ---------------------------------------------------------------- racks, unit by unit
CORE_ITEMS = [('Fibre and copper', [('Fibre panel, 144 strands', 3, 'fib', 0.)]*2+[('Patch panel, 48 ports', 1, 'pan', 0.), ('Cable manager', 1, 'man', 0.)]*3+[('Time server, rubidium clock', 2, 'core', .1)]), ('Network', [('Core switch, ship network', 8, 'core', 1.2), ('Core switch, safety network', 4, 'core', .5), ('Firewall, ship to safety', 1, 'core', .1), ('Firewall, automation', 1, 'core', .1)]), ('Servers', [(m, 2, 'core', .45) for m in ('Telephone server', 'Access server', 'Directory and names', 'Mail and messages', 'Files', 'Network monitor', 'Spare server')]), ('Recorder', [('Recorder, control unit', 2, 'core', .4), ('60 disks of 24 TB', 4, 'core', .8), ('Store for mail and files', 4, 'core', .7)]), ('Voice and radio', [('Voice alarm message source', 2, 'amp', .1), ('Radio controller', 2, 'core', .3), ('Modems, deep space', 4, 'core', .5), ('Modems, ship to ship', 3, 'core', .4)])]
DIST_ITEMS = [('Fibre panel, 144 strands', 3, 'fib', 0.), ('Distribution switch', 8, 'core', .6), ('Automation server', 2, 'core', .22), ('Firewall to safety network', 1, 'core', .08)]
RF = [('RF-DISH2', 'Amplifier of dish 2 at its foot, 1,000 W radiated', 2.9), ('RF-DISH1', 'Amplifiers of dish 1 at its foot, 400 W and 20 W radiated', 1.4), ('RF-UHF1', 'UHF radio of the third mast', .2), ('RF-RADAR', 'Traffic radar on the main mast, allowance', 2.0)]
MAX_Z = 18; MAX_U = int(TM.RACK_U*TM.RACK_USE)
def racks(M, s):
    """[(rack, [(item, units, kind)])] of a telecom room or an enclosure. A rack holds at most three quarters of its 42 units, an enclosure of its 24"""
    I = lambda m, u, k, n=1: [(m, u, k)]*n; sw = s.sw; pan = sum([[(f'Patch panel {i+1}, 48 ports', 1, 'pan')]+([('Cable manager', 1, 'man')] if i % 2 else []) for i in range(s.panels)], []); dc = math.ceil(s.count.get('read', 0)*(1+B.SPARE)/DOORS_CTL); sws = lambda k, nm: [(f'{nm} switch, {p} ports', 1, 'sw') for p, q in ((48, 'n48'), (24, 'n24')) for _ in range(sw[k][q])]; door = I('Door controller, 16 doors', 2, 'dc', dc)+(I('Lock supply 24 V, battery 4 h', 2, 'dc') if dc else [])
    if s.kind != 'TR': return [('ZC', I('Fibre panel, cables A and B', 1, 'fib')+pan+sws('ship', 'Ship')+sws('safety', 'Safety')+sws('bas', 'Automation')+door+(sws('control', 'Control') if s.n['control'] else [])+I('Power strips A and B', 2, 'pdu'))] if 0 else split([*I('Fibre panel, cables A and B', 1, 'fib'), *pan, *sws('ship', 'Ship'), *sws('safety', 'Safety'), *sws('bas', 'Automation'), *door], sws('control', 'Control'))
    def side(sd):
        if not M['by_tr'].get(s.tag): return []
        q = pa_battery(M, s.tag, sd); return I(f'Loop controller {sd}, message store', 2, 'amp')+[(f'Amplifier {sd}{i+1}, 2 x 250 W', 2, 'amp') for i in range(q.amps-1)]+I(f'Spare amplifier {sd}, 2 x 250 W', 2, 'amp')+I(f'Battery {sd}, 48 V {q.ah} Ah', 4*math.ceil(q.ah/100), 'bat')
    A = I('Fibre panel, 48 strands', 1, 'fib', max(2, math.ceil(M['ends'][s.tag]/48)))+I('Fibre slack', 1, 'man')+pan+sws('ship', 'Ship'); Bk = sws('safety', 'Safety')+sws('bas', 'Automation')+door+side('A'); C = ([q[:3] for q in DIST_ITEMS] if s.core else [])+side('B'); out = []
    for l in (A, Bk, C):
        if not l: continue
        cur = []
        for q in l:
            if sum(x[1] for x in cur)+q[1] > MAX_U-2: out.append(cur); cur = []
            cur.append(q)
        out.append(cur)
    return [(f'R{i+1}', l) for i, l in enumerate(out)]
def split(l, ctl):
    """the items of an enclosure in cabinets of 24 units, at most 18 filled; the ship control network has a locked cabinet of its own"""
    out = [[]]; strip = ('Power strips A and B', 2, 'pdu')
    for q in l:
        if units(out[-1])+q[1] > MAX_Z-2: out.append([])
        out[-1].append(q)
    return [(f'Z{i+1}', [*q, strip]) for i, q in enumerate(out)]+([('SC', [('Fibre panel, cables A and B', 1, 'fib'), ('Patch panel, 48 ports', 1, 'pan'), *ctl, strip])] if ctl else [])
units = lambda l: sum(q[1] for q in l)
def core_racks():
    """{room: [(rack, title, items)]} of the cores and the distribution rooms of the reactor housing"""
    o = {TM.CORE[k]: [(f'C{i+1}', t, l) for i, (t, l) in enumerate(CORE_ITEMS)] for k in 'AB'}; o.update({TM.DIST_R[k]: [('D1', 'Distribution', DIST_ITEMS)] for k in 'AB'}); return o
core_name = lambda: {**{v: f'CORE-{k}' for k, v in TM.CORE.items()}, **{v: f'DIST-R-{k}' for k, v in TM.DIST_R.items()}}
def core_kw(rid): return sum(q[3] for _, _, l in core_racks()[rid] for q in l)
# ---------------------------------------------------------------- wireless channels
def channels(M):
    """gives every access point one of the channels so that the strongest neighbour on the same channel is as weak as it can be; M['chan'] = {deck: (points, worst level of such a neighbour, most neighbours over -82 dBm)}"""
    M['chan'] = {}
    for z in DK:
        A = [q for q in M['dev'] if q.kind == 'ap' and q.z == z and not q.get('hall') and not q.get('hold')]
        if not A: continue
        X = np.array([q.p for q in A]); cor = np.array([q.room is None for q in A]); D = X[:, None]-X[None]; d = np.maximum(1., np.hypot(D[..., 0], D[..., 1])); same = np.array([[a.room is not None and a.room == b.room for b in A] for a in A]); los = cor[:, None] & cor[None] & ((np.abs(D[..., 0]) < 2.5) | (np.abs(D[..., 1]) < 2.5)); lv = np.where(cor, AP_COR, TM.AP_EIRP)[None]-TM.AP_1M-10*TM.AP_EXP*np.log10(d)-np.where(same | los, 0., np.where(cor[:, None] | cor[None], TM.WALL_DB, 2*TM.WALL_DB)); np.fill_diagonal(lv, -200.); lv = np.maximum(lv, lv.T); ch = -np.ones(len(A), int)
        def pick(i): m = np.array([max(lv[i][(ch == c) & (np.arange(len(A)) != i)], default=-200.) for c in range(CH_N)]); return m
        for i in np.argsort(-np.sort(lv, axis=1)[:, -CH_N:].sum(1)): ch[i] = int(np.argmin(pick(i)))
        for _ in range(3):
            for i in range(len(A)): m = pick(i); ch[i] = int(np.argmin(m)) if m.min() < m[ch[i]]-1 else ch[i]
        M['chan'][z] = (len(A), max(float(pick(i)[ch[i]]) for i in range(len(A))), int((lv > -82).sum(1).max()))
        for q, c in zip(A, ch): q.ch = int(c)+1
# ---------------------------------------------------------------- what goes silent
def lost(M):
    """[(lost item, data ports silent, speakers silent, what still works)]"""
    S = M['S']; T = [s for s in S.values() if s.kind == 'TR']; E = [s for s in S.values() if s.kind != 'TR']; sp = lambda t: sum(k.loop[a].n for k in M['by_tr'].get(t, []) for a in 'AB'); f = lambda v: f'{v:,.0f}'; one = [s for s in E if len(s.ups) < 2]; zc = max(E, key=lambda s: s.ports); pz = max(T, key=lambda s: sp(s.tag)); full = lambda t: t.ports+sum(x.ports for x in one if x.up == t.tag); w = max(T, key=full)
    return [['Core A or core B', '0', '0', 'The other core. Recording, telephones, time and doors have a server in each'], ['One distribution switch', '0', '0', 'Every room has a link to the other side'], ['One fibre cable of a telecom room', '0', '0', 'The second cable: another riser or another room'], ['One cable of an enclosure', f(max((s.ports for s in one), default=0)), '0', f'{len(E)-len(one)} of {len(E)} enclosures have a second cable from another room. The {len(one)} others are listed on T-401'], ['One supply board or one UPS unit', '0', '0', 'Every rack has two circuits from boards on two UPS units'], [f'One telecom room, worst for data: {w.tag}', f(full(w)), f(sp(w.tag)), 'Its outlets, doors, cameras and the speakers of its zones are lost. Enclosures live on their second cable. Emergency telephones and strobes hang on the fire alarm'], [f'One telecom room, worst for speech: {pz.tag}', f(full(pz)), f(sp(pz.tag)), 'As above'], [f'One enclosure, the worst: {zc.tag}', f(zc.ports), '0', 'Wireless of the corridor'], ['The rack with amplifiers A or B', 'safety ports, if it is R2', 'half', 'The other loop in every zone'], ['One corridor burnt', 'the rooms along it', 'those in the fire', 'Loop A in the ladder, loop B on the other wall, both 2 h cable; isolators cut out the burnt piece'], ['Data riser A or B', '0', '0', 'Except on decks 3 to 6: there both cables share riser A, B in a 2 h duct'], ['Data riser C, or the Aft riser', 'decks 35 to 38, or the reactor housing', '0', 'Both cables share it, B in a 2 h duct: open point. Recorded speech goes on from the message stores in the rooms']]
# ---------------------------------------------------------------- what the ship hides from the dishes
DISH = {1: ((-26., 176., 82.), 7.), 2: ((36., 176., 67.), 9.)}      # centre and radius, from source/build_ship.py
AZ, EL = tuple(range(-180, 180, 6)), tuple(range(-30, 91, 6))
def blocked():
    """{dish: rows of 0 and 1, one for each height angle, across the bearing}: 1 where the hull stands in the axis or at the rim of the beam. Bearing 0 ahead, + to starboard. Kept until the hull model changes"""
    G = G_; f = f'{HERE}/schedules/.blocked_T.json'; k = [os.path.getsize(f'{G.SRC}/perihelion_lod0.glb'), str(DISH), len(AZ), len(EL), 'rim']
    if os.path.exists(f):
        o = json.load(open(f))
        if o['key'] == k: return {int(a): b for a, b in o['v'].items()}
    T, _ = G.shell(); T = T.astype(float); e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; big = np.linalg.norm(np.cross(e1, e2), axis=1) > 2.; T, e1, e2 = T[big], e1[big], e2[big]; out = {}
    def hit(o, d):
        p = np.cross(d, e2); q = (e1*p).sum(1); ok = np.abs(q) > 1e-9; i = np.where(ok, 1/np.where(ok, q, 1), 0); s = o-T[:, 0]; u = (s*p).sum(1)*i; w = np.cross(s, e1); v = (w @ d)*i; t = (e2*w).sum(1)*i; return bool((ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0)).any())
    def seen(c, r, az, el):
        a, e = math.radians(az), math.radians(el); d = np.array((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))); x = np.array((math.cos(a), -math.sin(a), 0.)); y = np.cross(x, d); o = np.array(c)+d*(r+2); return int(any(hit(o+q, d) for q in (0*x, .9*r*x, -.9*r*x, .9*r*y, -.9*r*y)))
    for n, (c, r) in DISH.items(): out[n] = [[seen(c, r, az, el) for az in AZ] for el in EL]
    out[9] = [[seen(*DISH[1], az, el) & seen(*DISH[2], az, el) for az in range(168, 193, 2)] for el in range(0, 13)]      # straight aft, finer: hidden from both
    json.dump(dict(key=k, v=out), open(f, 'w')); return out
