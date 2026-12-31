"""Audit of all sets: which machine has a duty but no pipe, cable or duct at one of its connections, and which pipe, cable or duct ends nowhere. Reads the sets, changes none of them.
    python audit_ends.py            run from cad/. The 3D CAD lists come from `git show FETCH_HEAD:cad/equipment/...` (git fetch origin claude/lucid-bardeen-x7mk3j)
Writes studies/audit_machines.csv (one line for each connection of each machine) and studies/audit_ends.csv (open ends of routes).

How a connection is judged. The body of the machine is a box at the place the drawing code gives it; the route is a line in routes/*.json of a system that can serve this connection.
  at the machine    line within TOL_F of the flange (3D CAD flange lists) or within TOL_B of the body
  gap               the nearest line of the system ends near the machine, but further off than that; the distance is in the column
  in the room       a line of the system comes into the room, or ends in its wall pointing in (WALL), but not to the body. In rooms the sets stop every service just inside the corridor wall: their rule, not a gap
  in the hall, machine has no place    a line comes into the hall, but no set gives the machine coordinates
  list only         no line; a circuit list, points list, schedule or the text of a drawn sheet names the machine and this connection
  nowhere           no line and no list
Power and signals are looked up in the lists first (E_circuits, E_motors, E_fire_pumps, E_jump_feeders; C_points, points_*), then in the text of the sheets. No set draws control cables, so a signal can never be better than `list only`.

Ends of routes. An end is good if it meets a line of its own or a sister system, a machine, room, riser room, sleeve, outlet, nozzle or sprinkler head. The rest is listed by kind:
  open end                          nothing there
  piece without a source            a net of lines that hangs on no main, riser or machine
  main not joined to its riser      the main of a deck stops in the corridor, the riser stands in its room
  main without a riser              no riser of the system in this part of the ship
  end at a thing without a place    the drawing code says what stands there, no list gives it coordinates (KNOWN)
  short by a little                 beside its own system, up to 1.2 m short"""
import collections, csv, functools, glob, io, json, math, os, pickle, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../source')]; sys.dont_write_bytecode = True
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import Polygon, Point, box
TOL_F, TOL_B, FAR, STEP, HALL_R = .10, .60, 30., .25, 3.0      # m: line to flange; line to body; how far a gap is called a gap; spacing of points on a line; line beside a machine in a hall
SCH, OUT = f'{HERE}/schedules', f'{HERE}/studies'
rows = lambda f: list(csv.DictReader(open(f'{SCH}/{f}.csv', encoding='utf-8')))
num = lambda s: float(str(s or 0).replace(',', '') or 0) if re.fullmatch(r'-?[\d.,]+', str(s or '0')) else 0.
def cad(f):
    try: return list(csv.reader(io.StringIO(subprocess.run(['git', 'show', f'FETCH_HEAD:cad/equipment/{f}'], capture_output=True, text=True, check=True, cwd=HERE).stdout)))[1:]
    except Exception as e: print('no 3D CAD list', f, e); return []
# ================================================================ routes
@functools.lru_cache(None)
def routes():
    R = []
    for s in 'MPFET':
        for i, r in enumerate(json.load(open(f'{HERE}/routes/{s}.json'))): r['set'] = s; r['size'] = max(r.get('d', 0) or 0, r.get('w', 0) or 0, r.get('h', 0) or 0); R.append(r)
    return R
def sample(p, step=STEP):
    o = [np.array(p[:1], float)]
    for a, b in zip(p, p[1:]): n = max(1, math.ceil(math.dist(a, b)/step)); o.append(np.linspace(a, b, n+1)[1:])
    return np.concatenate(o)
@functools.lru_cache(None)
def cloud(key):
    """points every STEP m on all lines of the systems (set, name) in key -> xyz, index of the route, sorted by y"""
    P, I = [], []
    for i, r in enumerate(routes()):
        if any(k[0] == r['set'] and k[1] == r['sys'] and r['size'] >= (k[2] if len(k) > 2 else 0) for k in key): q = sample(r['pts']); P.append(q); I.append(np.full(len(q), i))
    if not P: return np.zeros((0, 3)), np.zeros(0, int)
    P, I = np.concatenate(P), np.concatenate(I); o = np.argsort(P[:, 1]); return P[o], I[o]
def window(key, y0, y1):
    P, I = cloud(key); a, b = np.searchsorted(P[:, 1], (y0, y1)); return P[a:b], I[a:b]
def to_body(key, poly, z0, z1, R=FAR):
    """nearest line to a body -> m, route"""
    x0, y0, x1, y1 = poly.bounds; P, I = window(key, y0-R, y1+R); m = (P[:, 0] > x0-R) & (P[:, 0] < x1+R) & (P[:, 2] > z0-R) & (P[:, 2] < z1+R); P, I = P[m], I[m]
    if not len(P): return None, None
    d = np.hypot(shapely.distance(poly, shapely.points(P[:, :2])), np.maximum(0, np.maximum(z0-P[:, 2], P[:, 2]-z1))); k = int(d.argmin()); return float(d[k]), int(I[k])
def to_point(key, p, R=FAR):
    P, I = window(key, p[1]-R, p[1]+R)
    if not len(P): return None, None
    d = np.linalg.norm(P-np.array(p), axis=1); k = int(d.argmin()); return (float(d[k]), int(I[k])) if d[k] <= R else (None, None)
def in_room(key, poly, z0, z1):
    """a line inside the room -> route"""
    x0, y0, x1, y1 = poly.bounds; lo = .35 if any(k[0] == 'P' for k in key) else 0.; P, I = window(key, y0-.2, y1+.2)      # only plumbing runs under the floor of its room; every other line there belongs to the deck below
    m = (P[:, 0] > x0-.2) & (P[:, 0] < x1+.2) & (P[:, 2] > z0-lo) & (P[:, 2] < z1); P, I = P[m], I[m]
    if len(P):
        k = np.flatnonzero(shapely.contains(poly.buffer(-.05), shapely.points(P[:, :2])))
        if len(k): return int(I[k[0]])
    return at_wall(key, poly, z0, z1)
WALL = .60      # m: a branch may stop in the wall of its room, if it points into the room
@functools.lru_cache(None)
def tips(key):
    """level ends of the lines of some systems: points, points WALL further on, numbers of the routes"""
    A, B, I = [], [], []
    for i, r in enumerate(routes()):
        if not any(k[0] == r['set'] and k[1] == r['sys'] and (len(k) < 3 or r['size'] >= k[2]) for k in key): continue
        q = r['pts']
        for a, b in ((q[-1], q[-2]), (q[0], q[1])) if len(q) > 1 else ():
            v = np.subtract(a, b); L = math.hypot(v[0], v[1])
            if L > .05 and abs(v[2]) < .5*L: A.append(a); B.append((a[0]+v[0]/L*WALL, a[1]+v[1]/L*WALL)); I.append(i)
    return np.array(A).reshape(-1, 3), np.array(B).reshape(-1, 2), np.array(I, int)
def at_wall(key, poly, z0, z1):
    """a line that ends in the wall of the room and points into it -> route. Only small lines: a main that ends before a wall is no branch"""
    A, B, I = tips(key)
    if not len(A): return None
    x0, y0, x1, y1 = poly.bounds; m = np.flatnonzero((A[:, 0] > x0-WALL) & (A[:, 0] < x1+WALL) & (A[:, 1] > y0-WALL) & (A[:, 1] < y1+WALL) & (A[:, 2] > z0) & (A[:, 2] < z1))
    for j in m:
        if (shapely.contains_xy(poly, *B[j]) or poly.distance(Point(A[j][:2])) <= .30 or poly.distance(Point(B[j])) <= .10) and not re.match(r'main|riser|DOAS', routes()[I[j]]['tag']): return int(I[j])
    return None
# ================================================================ places
class M(dict):
    __getattr__ = dict.get
@functools.lru_cache(None)
def gather():
    """places of machines from the drawing code -> bodies {tag: (polygon, z0, z1, source)}, rooms {id: (polygon, floor, type)}, facts of the rooms. Kept in a file of the temporary folder"""
    f = os.path.join(tempfile.gettempdir(), 'audit_ends_places_'+subprocess.run(['git', 'rev-parse', '--short', 'HEAD:cad'], capture_output=True, text=True, cwd=HERE).stdout.strip()+'.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    import mech_plant as MP, mech_rooms as MR, mech_plan as PL, mech_sheets as MS, mech_ext as XT, mech_big as BG, mech_prop as PR, mech_jump as JP, mech_lines as LN, plumb_calc as PC, fire_calc as FC, arch_fuel as FU
    D = MP.design(); B = {}; bad = []
    def put(t, g, z0, z1, src):
        if g is not None and not g.is_empty: B[t] = (g, float(z0), float(z1), src)
    def safe(n, fn):
        try: return fn()
        except Exception as e: bad.append((n, repr(e)[:160])); return None
    for u in D.units:
        if u.room in D.byid:
            for q in (safe(u.room, lambda: PL.equip_places(D, u.room)) or ([],))[0]: put(q['tag'], q['body'], u.z, u.z+q['H'], 'mech_plan.equip_places')
    for p in D.plant.values():
        for rm in {*p.rooms, *p.hp_rooms}:
            for q in (safe(rm, lambda: PL.equip_places(D, rm)) or ([],))[0]: put(q['tag'], q['body'], D.byid[rm].deck.z, D.byid[rm].deck.z+q['H'], 'mech_plan.equip_places')
    for rm, k in D.ap.items():
        if k != 'RES':
            for q in (safe(rm, lambda: MS.ap_place(D, rm)) or ([],))[0]: put(q['tag'], q['body'], D.byid[rm].deck.z, D.byid[rm].deck.z+q['H'], 'mech_sheets.ap_place')
    for x in D.h2:
        q = safe(x.tag, lambda: XT.place(D, x))
        if q: put(x.tag, q['body'], D.byid[x.room].deck.z+2.6, D.byid[x.room].deck.z+q['top'], 'mech_ext.place')
    bx = lambda x, y, dx, dy: box(x-dx/2, y-dy/2, x+dx/2, y+dy/2)
    n = {k: 0 for k in ('SPB', 'NAC', 'TNK', 'PLT', 'S')}; pre = dict(SPB='SPB-26-', NAC='NAC-32-', TNK='TNK-22-')
    for k, h in BG.places().items():
        s = BG.SIZE.get(k, BG.SIZE['PLT']); two = k in pre; a = pre.get(k, 'PLT-15-'); c = n.get(k, 0) if two else n['PLT']
        for sx in ((1, -1) if two else (1,)):
            for x, y in h.units: c += 1; put(f'{a}{c}', bx(sx*x, y, s[0], s[1]), h.z, h.z+s[2], 'mech_big.places')
        if not two: n['PLT'] = c
        w = dict(SPB='SXF-26-SPB', NAC='SXF-32-NAC', TNK='SXF-22-TNK', PLU='SXF-15-PLT1', PLL='SXF-15-PLT2')[k]
        for j, sx in enumerate((1, -1) if two else (1,)):
            for i, (x, y, z) in enumerate(h.fans): put(f"{w}{j+1 if two else ''}{'AB'[i]}", bx(sx*x, y, 1.6, 1.6), z-.8, z+.8, 'mech_big.places')
    cw = BG.cw_at(); j = 0
    for sx in (1, -1):
        for a, p in zip(cw['ch'], cw['pump']): j += 1; put(f'NCH-32-{j}', bx(sx*a[0], a[1], *cw['size'][:2]), -24, -22, 'mech_big.cw_at'); [put(f'{t}-32-{j}', bx(sx*p[0], p[1], 1.2, 1.2), -24, -22.5, 'mech_big.cw_at') for t in ('NCHP', 'NCWP')]
    for i, g in enumerate(PL.ghu_places(D.garden)): put(f'GHU-23-{i+1}', g, 0, 2.4, 'mech_plan.ghu_places')
    for rm in ('38HS01', '38HP01'):
        for i, g in enumerate(PL.hru_places(D, rm)): put(f'HRU-{rm}-{i+1}', g, D.byid[rm].deck.z, D.byid[rm].deck.z+2.4, 'mech_plan.hru_places')
    U = PR.UNIT; J = {**JP.UNIT, **JP.JU}; c6 = lambda t, q, sx, src: put(t, bx(sx*q[0], q[1], q[3], q[4]), q[2], q[2]+q[5], src)
    for sd, sx in (('S', 1), ('P', -1)):
        c6(f'HXU-17-{sd}', U['HXU'], sx, 'mech_prop.UNIT')
        for i in (0, 1): c6(f'HCB-23-{sd}{i+1}', U['HCB'][i], sx, 'mech_prop.UNIT'); c6(f'HHC-29-{sd}{i+1}', U['HHC'][i], sx, 'mech_prop.UNIT'); c6(f'JHX-29-{sd}{i+1}', J['JHX'][i], sx, 'mech_jump.UNIT'); c6(f'JCP-29-{sd}{i+1}', J['JCP'][i], sx, 'mech_jump.UNIT'); c6(f'EVP-32-{sd}{i+1}', J['EVP'][i], sx, 'mech_jump.UNIT')
        c6(f'JSP-29-{sd}1', J['JCP'][2], sx, 'mech_jump.UNIT')
        for i in range(3): c6(f'EAU-32-{sd}{i+1}', J['EAU'][i], sx, 'mech_jump.UNIT')
    for i, u in enumerate('UL'): c6(f'OHC-29-{u}', U['OHC'][i], 1, 'mech_prop.UNIT'); c6(f"OCB-{'21' if u == 'U' else '32'}-{u}", U['OCB_'+u], 1, 'mech_prop.UNIT'); c6('OXU-21' if u == 'U' else 'OXL-32', U['OX'+u], 1, 'mech_prop.UNIT')
    for i in range(3): c6(f'JAU-32-{i+1}', J['JAU'][i], 1, 'mech_jump.UNIT'); c6(f'JHC-32-{i+1}', J['JHC'][i], 1, 'mech_jump.UNIT'); c6(f'JCB-32-{i+1}', J['JCB'][i], 1, 'mech_jump.UNIT')
    [c6(t, U['TUF'], 1, 'mech_prop.UNIT') for t in ('TUF-13-A', 'TUF-13-B')]
    for t, q in PR.fans().items(): put(t, bx(q[0], q[1], q[3], q[4]), q[2], q[2]+q[5], 'mech_prop.fans')      # set M: places of HXF-17, OXF, LKF, CVF
    for r in rows('M_smoke_fans'): x, y, z = (float(r[k]) for k in ('x', 'y', 'z middle of the fan')); put(r['fan'], bx(x, y, 1.6, 1.6), z-.8, z+.8, 'M_smoke_fans.csv')      # set M: 22 smoke fans SXF of the halls, body as for mech_big.places
    for t, g, z0, z1 in LN.solids(): put(t, g, z0, z1, 'mech_lines.solids')
    X = safe('plumb_calc', PC.run)
    for rm, F in (X or {}).get('fit', {}).items():
        z = D.byid[rm].deck.z if rm in D.byid else None
        for t, (g, h, nm) in F.items(): z is not None and put(t, g, z, z+h, 'plumb_calc.run fit')
    rid = D.byid
    try:                                                                          # the pump rooms of the fire set, packed as in fire_calc.run
        f1 = FC.pack(rid['12TC03'], [('FP-12-1', 2.6, 1.2, 1.5), ('FP-12-2', 2.6, 1.2, 1.5), ('JP-12-1', .6, .5, 1.2), ('MP-12-1', 2.6, 1.2, 2.0), ('FC-12-1', 1.0, .6, 2.0), ('FC-12-2', 1.0, .6, 2.0)], PC.tank_plan('12TC03'), .9)
        for t, q in f1.items(): put(t, q[0], rid['12TC03'].deck.z, rid['12TC03'].deck.z+1.5, 'fire_calc.pack')
    except Exception as e: bad.append(('12TC03', repr(e)[:160]))
    for r in rows('F_places'):                                                   # valves, boosters and wet filters of set F: place and size as in its list
        if not r['tag'].startswith(('SN-', 'Cell')): sx, sy, sz = (float(r['size '+c]) for c in 'xyz'); put(r['tag'], bx(float(r['x']), float(r['y']), sx, sy), float(r['z']), float(r['z'])+sz, 'F_places.csv')
    import plumb_big as BIG_
    for t_, (g, z0, z1) in BIG_.bodies().items(): put(t_, g, z0, z1, 'plumb_big.bodies, P-238')
    for i in range(4): s = 1 if i < 2 else -1; put(f'FP-22-{i+1}', box(*sorted((s*50.5, s*52.1))[:1], 204+3.75*(i % 2), max(s*50.5, s*52.1), 207.4+3.75*(i % 2)), 4., 5.6, 'fire set, tank galleries')
    for r in rows('mech_stair_inlets'):
        z = D.byid[r['In room']].deck.z if r['In room'] in D.byid else 0; x, y = float(r['x m']), float(r['y m']); put(r['Fan'], bx(x, y, 1.2, 1.2), z+2.2, z+3.6, 'mech_stair_inlets.csv')
    RM = {r.id: (r.fp, float(r.deck.z), r.type, r.deck.no) for r in D.byid.values() if hasattr(r, 'fp')}
    it = D.rooms.values() if isinstance(D.rooms, dict) else D.rooms; W = {}
    for q in it: q = dict(q); W[q['id']] = {k: q.get(k) for k in ('type', 'unit', 'n', 'tags', 'chw', 'hhw', 'cond', 'unit_air', 'sup', 'ret', 'exh', 'exh_all', 'clean', 'tin', 'tout', 's')}
    o = (B, RM, W, bad); pickle.dump(o, open(f, 'wb')); return o
@functools.lru_cache(None)
def halls():
    """outlines of the big halls from the ship model"""
    J = json.load(open(f'{HERE}/../bevy_demo/assets/ships/space_plan.json')); return [(q['id'], q['name'], q['side'], Polygon(q['outline']), float(q['floor']), float(q['top'])) for q in J]
# ================================================================ what a machine needs
_m, _p, _f, _e, _t = (lambda *n, s=s: tuple((s, q) for q in n) for s in 'MPFET')
SYS = dict(CF=_m('chilled water flow'), CR=_m('chilled water return'), HF=_m('heating water flow'), HR=_m('heating water return'), SA=_m('supply air'), RA=_m('return air'), EA=_m('exhaust air'), REA=_m('return air', 'exhaust air'), CO=_p('condensate'), CA=_p('compressed air'), N2=_p('nitrogen'), O2=_p('oxygen'), PW=_p('product water'), TW=_p('tested water'),
           CW=_p('domestic cold water', 'cold feed to the reactor housing'), HW=_p('domestic hot water'), HWR=_p('hot water return'), VD=_p('vacuum drain'), SD=_p('soil, pumped'), DR=_p('vacuum drain', 'soil, pumped', 'garden and crop drain, pumped', 'condensate'), MV=_p('medical vacuum'), MA=_p('medical air'), GD=_p('garden and crop drain, pumped'), IR=_p('irrigation water'), RW=_p('filtered water and brine between the plants'), WA=_p('domestic cold water', 'tested water', 'product water', 'fire reserve transfer', 'cold feed to the reactor housing', 'filtered water and brine between the plants', 'irrigation water', 'soil, pumped'),
           FW=_f('fire main', 'sprinkler', 'fire tank pipe', 'fire tanks', 'fire refill', 'fire reserve transfer', 'water mist')+_p('fire reserve transfer'), SP=_f('sprinkler', 'water mist', 'fire main'), FT=_f('fire tank pipe', 'fire tanks', 'fire refill', 'fire reserve transfer', 'fire main')+_p('fire reserve transfer'), AG=_f('argon'), SW=_p('shield water')+_m('shield water flow', 'shield water return')+_f('fire main'), SU=_p('fire water, pumped', 'cistern drain', 'shield water')+_f('cistern drain'),
           JF=_m('cooling water flow'), JR=_m('cooling water return'), JW=_m('cooling water flow', 'cooling water return'), SF=_m('shield water flow'), SR=_m('shield water return'), HH=_m('helium high pressure'), HL=_m('helium return'), HC=_m('helium cold'), VA=_m('vacuum'), VS=_m('vent to space'), NH=_m('sodium hot'), NC=_m('sodium cold'), AO=_m('argon outlet'), OF=_m('oil flow'), OR=_m('oil return'), KF=_m('cold oil flow'), KR=_m('cold oil return'), HV=_m('hydrogen vent'),
           LH=_p('liquid hydrogen'), LO=_p('liquid oxygen'), HG=_p('hydrogen gas'), OG=_p('oxygen gas'), PV=_p('hydrogen vent'), OV=_p('oxygen vent'), OD=_p('oxygen dump'), TV=_p('tank vent'))
SYS['PWR'] = tuple({('E', r['sys']) for r in routes() if r['set'] == 'E'}); SYS['DAT'] = _t('data ladder', 'data cables', 'fibre duct', 'fibre riser'); SYS['-'] = (); SYS['SPM'] = (('F', 'sprinkler', .10), ('F', 'fire main', .05)); SYS['FTM'] = (*((x, y, .08) for x, y in SYS['FT']),); SYS['CFM'], SYS['CRM'] = (('M', 'chilled water flow', .12),), (('M', 'chilled water return', .12),)      # mains only: a sprinkler branch near a pump is not its discharge
# label : systems : group : where it is listed if no line serves it. Power and signal are added for every machine that has a motor or a load
NOC = 'mech_feeds.csv, M-703, M-704'
SPEC = [
 (r'DOAS-', 'Air unit, two decks', 'supply duct:SA:AIR; return duct:RA:AIR; exhaust duct:EA:AIR; chilled water in:CF:CHWU; chilled water out:CR:CHWU; heating water in:HF:HHWU; heating water out:HR:HHWU; condensate drain:CO:DRN; hot water 90 degC to the scrubber:-:SCR:mech_feeds.csv, M-702; CO2 vacuum from the scrubber:-:SCR:mech_feeds.csv, M-702; oxygen feed:-:SCR:mech_feeds.csv, M-702'),
 (r'CH-\d', 'Chiller', 'chilled water in:CR:CHW10; chilled water out:CF:CHW10; condenser water in:-:CW:'+NOC+'; condenser water out:-:CW:'+NOC+'; refrigerant relief to the outside:-:REF:'),
 (r'NCH-', 'Chiller of the nacelle units', 'chilled water in:CR:CWA; chilled water out:CF:CWA; condenser water in:-:CWA:mech_feeds.csv, M-227; condenser water out:-:CWA:mech_feeds.csv, M-227; refrigerant relief to the outside:-:REF:'),
 (r'(PCHP|SCHP)-', 'Chilled water pump', 'suction:CF CR:CHW10; discharge:CF CR:CHW10'),
 (r'NCHP-', 'Chilled water pump, nacelle units', 'suction:CF CR:CWA; discharge:CF CR:CWA'),
 (r'(CWP|NCWP|FWP|BCWP)-', 'Condenser water pump', 'suction:-:CW:'+NOC+'; discharge:-:CW:'+NOC),
 (r'BSWP-', 'Shield water pump, second way out', 'suction:SF SR:CWA:M-227; discharge:SF SR:CWA:M-227'), (r'BHX-', 'Exchanger, second way out', 'condenser water in:-:CWA:M-227; condenser water out:-:CWA:M-227; shield water in:SF:CWA:M-227; shield water out:SR:CWA:M-227'),
 (r'HP-\d', 'Heat pump', 'chilled water in:CF CR:HPU:M-401, M-402; chilled water out:CF CR:HPU:M-401, M-402; heating water in:HR:HPU; heating water out:HF:HPU; refrigerant relief to the outside:-:REF:'), (r'HHWP-', 'Heating water pump', 'suction:HR:HPU; discharge:HF:HPU'),
 (r'IFHX-', 'Exchanger water to ammonia, outside', 'condenser water in:-:CW:'+NOC+'; condenser water out:-:CW:'+NOC+'; ammonia in:-:NH3:'+NOC+'; ammonia out:-:NH3:'+NOC), (r'FCX-', 'Exchanger of the fuel cell loop, outside', 'cell water in:-:FCC:mech_feeds.csv, M-228; cell water out:-:FCC:mech_feeds.csv, M-228; ammonia in:-:NH3:M-228; ammonia out:-:NH3:M-228'),
 (r'NH3P-', 'Ammonia pump, outside', 'suction:-:NH3:'+NOC+'; discharge:-:NH3:'+NOC), (r'RAD-[AF]', 'Radiator bank', 'ammonia in:-:NH3:'+NOC+'; ammonia out:-:NH3:'+NOC), (r'FCP-', 'Fuel cell cooling pump', 'suction:-:FCC:M-228; discharge:-:FCC:M-228'),
 (r'(BT|ET)-(03|04|05|06|13|24)', 'Buffer or expansion vessel', 'chilled or heating water:CF CR HF HR:CHW10'),
 (r'HWG-', 'Hot water set 90 degC', 'hot water out:-:SCR:mech_feeds.csv, M-702; hot water back:-:SCR:mech_feeds.csv, M-702'), (r'CVP-', 'CO2 vacuum pump', 'suction from the air units:-:SCR:mech_feeds.csv, M-702; discharge to the reactor:-:APL:mech_feeds.csv, M-702'),
 (r'(ELY|RT|OGA|H2C|DI|DR)-', 'Oxygen maker and its parts', 'feed water:TW PW CW:APL:M-702; oxygen out:O2:APL:M-702; hydrogen out, double pipe:-:APL:mech_feeds.csv, M-702; hydrogen vent:HV PV:APL:M-702'),
 (r'(SAB|CMP|CCB|CND|CAR)-', 'CO2 reduction and its parts', 'carbon dioxide:-:APL:mech_feeds.csv, M-702; hydrogen:-:APL:mech_feeds.csv, M-702; water out:PW CO:APL:M-702'), (r'(O2B|N2B|PRS|GAN|CTO|FAN)-', 'Gas store, analyser, oxidiser', 'gas or air pipe:O2 N2 SA RA EA:APL:M-702'),
 (r'HXF-(06|12|24)', 'Extract fan of a battery or fuel cell room', 'duct from the room:EA:BAT; duct to the outlet:EA:BAT'), (r'HXF-17', 'Roof exhaust fan, propellant hall', 'duct:EA:H2F; relief way to space with burst disc and hand valve:RLS:H2F'), (r'OXF-', 'Floor exhaust fan, oxygen room', 'duct from the floor:EA:H2F; duct out:SA EA:H2F; relief way to space with burst disc and hand valve:RLS:H2F'), (r'HXU-', 'Air unit, propellant hall', 'chilled water in:CF:HALL; chilled water out:CR:HALL; supply duct:SA:H2F; return duct:EA RA SA:H2F'),
 (r'OX[UL]-', 'Air unit, oxygen room', 'chilled water in:CF:HALL; chilled water out:CR:HALL; supply duct:SA:H2F; return duct:EA:H2F'), (r'LKF-', 'Fan of a lock', 'duct:SA:H2F'), (r'TUF-', 'Fan of the shield tank tunnel', 'supply duct:SA:H2F'), (r'CVF-', 'Entry fan of the cistern', 'duct:SA EA:H2F'),
 (r'(GHU|HLD|ENH|VEH|FAB|HEH|FST|PLT|SPB|NAC|TNK)-\d\d-\d+$', 'Unit of a big hall', 'chilled water in:CF:HALL; chilled water out:CR:HALL; condensate drain:CO DR:DRNH'), (r'HRU-', 'Hangar unit', 'chilled water in:CF:HALL; chilled water out:CR:HALL; heating water in:HF:HALL; heating water out:HR:HALL; condensate drain:CO:DRNH'), (r'(EVS|EVD|EVV)-', 'Air cooler, cold store', 'refrigerant CO2 in:-:COLD:M-226; refrigerant CO2 out:-:COLD:M-226; defrost drain:CO DR:COLD:P, sheet of the cold store: DN 50, 281 m'), (r'REF-', 'Refrigeration rack, CO2', 'refrigerant to the coolers:-:COLD:M-226; refrigerant back:-:COLD:M-226; chilled water in:CF:COLD:M-226; chilled water out:CR:COLD:M-226; relief to the outside:-:REF:'),
 (r'SXF-', 'Smoke fan', 'water and drain of the wet filter the smoke is blown through:-:SMK:'), (r'CXF-', 'Carbon dioxide extract fan, cold store', 'duct:EA:SMK:'), (r'SPF-', 'Pressure fan of a stair', 'first inlet:-:SPF:mech_stair_inlets.csv; second inlet, other deck:-:SPF:mech_stair_inlets.csv; outlet into the stair:-:SPF:mech_stair_inlets.csv'), (r'KXU-', 'Kitchen unit', 'exhaust duct:EA:AIR; supply duct:SA:AIR; chilled water in:CF:CHWU'),
 (r'(HHC|OHC)-', 'Helium compressor', 'helium out, 1,600 kPa:HH:HEL; helium back:HL:HEL; cooling water in:-:CWA:M-238; cooling water out:-:CWA:M-238'), (r'(HCB|OCB)-', 'Helium cold box', 'helium in:HH:HEL; helium back:HL:HEL; cold helium to the coils:HC:HEL; cold helium back:HC:HEL; cooling water in:-:CWA:M-238; cooling water out:-:CWA:M-238'), (r'(HWP|OWP)-', 'Cooling water pump of the helium machines', 'suction:-:CWA:M-238; discharge:-:CWA:M-238'),
 (r'JHC-', 'Helium compressor, jump hall', 'helium out:HH:HEL; helium back:HH HL HC:HEL; cooling water in:JF:JMP; cooling water out:JR:JMP'), (r'JCB-', 'Helium cold box, jump hall', 'helium in:HH:HEL; cold helium:HC:HEL; cooling water in:JF:JMP; cooling water out:JR:JMP'), (r'JAU-', 'Air unit, jump hall', 'cooling water in:JF CF:JMP; cooling water out:JR CR:JMP; supply duct:SA:JMP; return duct:RA:JMP'), (r'EAU-', 'Air unit, energy hall', 'cooling water in:JF CF:JMP; cooling water out:JR CR:JMP; supply duct:SA:JMP; return duct:RA:JMP'), (r'EVP-', 'Vacuum pump, wheel bays', 'suction:VA:JMP; outlet to space:VS VA:JMP'), (r'JHX-', 'Exchanger, charging', 'cooling water in:JF JR:JMP; cooling water out:JR JF:JMP; shield water in:SF SR:JMP; shield water out:SR SF:JMP'), (r'JCP-', 'Cooling water pump, charging', 'suction:JF JR:JMP; discharge:JF JR:JMP'), (r'JSP-', 'Shield water pump, charging', 'suction:SF SR:JMP; discharge:SF SR:JMP'), (r'JSF-', 'Fan of a switch room', 'duct:SA RA EA:JMP:'),
 (r'(GOP|OCS)-', 'Oil pumps and cooler of a generator', 'oil from the cell:OR:GEN; oil to the cell:OF:GEN; condenser water in:-:CWA:mech_feeds.csv, M-246; condenser water out:-:CWA:mech_feeds.csv, M-246'), (r'(CCP|CCS)-', 'Cold oil pumps and cooler of a cell', 'cold oil out:KF:GEN; cold oil back:KR:GEN; chilled water in:CF:CWA:M-246; chilled water out:CR:CWA:M-246'), (r'GCP-', 'Condenser water pump, oil cooler', 'suction:-:CWA:mech_feeds.csv, M-246; discharge:-:CWA:mech_feeds.csv, M-246'), (r'HAU-', 'Air unit, reactor hall', 'cold oil in:KF:GEN; cold oil out:KR:GEN'), (r'SNP-', 'Sodium pump', 'in the cold pipe:NC:GEN'), (r'NCT-', 'Catch tank for sodium', 'drain from the double wall:-:GEN:M-245'),
 (r'BP-', 'Domestic water booster', 'suction:CW:PLM:P-207, P-211; discharge:CW:PLM:P-207, P-211'), (r'HCP-', 'Hot water circulation pump', 'hot water return in:HWR:PLM:P-207, P-702; to the heater:HWR HW:PLM:P-207, P-702'), (r'WH-', 'Storage heater', 'cold water in:CW:PLM:P-207, P-702; hot water out:HW:PLM:P-207, P-702; relief drain:DR:PLM:'), (r'(DP|VP|VS)-', 'Vacuum drain station', 'vacuum drain in:VD:PLM; discharge:SD VD:PLM; vent through carbon filter:EA:VENT:P sheet, blows through a carbon filter into the return air of the deck'), (r'TP-', 'Transfer pump', 'suction:CW:PLM; discharge:CW:PLM'),
 (r'(MB|MP|EQ|EP|RO|RP|PP|UX|KF|KP|SC|EV|SD|MR|SI|BL)-24(-|[AB]-)[0-9]', 'Water treatment, deck 24', 'process pipe in:WA CO VD:TRT:P-701; process pipe out:WA CO VD:TRT:P-701'), (r'(TT|MU|RC|PT)-', 'Tank room pump or filter', 'suction:WA:PLM:P-209, P-701; discharge:WA:PLM:P-209, P-701'), (r'(IP|NP|GP|NT|DT|ND|NF)-', 'Irrigation plant', 'water in:IR CW TW GD PW:IRR:P-212, P-213, P-215; water out:IR GD:IRR:P-212, P-213, P-215'), (r'(AC|AD|AF|AR)-', 'Compressed air plant', 'compressed air:CA:PLM'), (r'(NX|NM)-', 'Nitrogen store', 'nitrogen:N2:PLM:P-208, P-703'), (r'(OX|OM)-13', 'Oxygen store', 'oxygen:O2:PLM:P-208, P-703'), (r'MA-', 'Medical air plant', 'medical air:MA:PLM:P-209, P-703'), (r'MV-10-', 'Medical vacuum plant', 'medical vacuum:MV:PLM:P-209, P-703; outlet to the outside:EA:VENT:'),
 (r'SH-06', 'Shield water pump', 'suction:SW:PLM; discharge:SW:PLM'), (r'(UVS|FL-06|IX)-', 'Shield water treatment', 'shield water in:SW:PLM; shield water out:SW:PLM'), (r'SU-', 'Sump pump', 'discharge:SU DR:SUMP:P-219'), (r'(FP2|FPO)-', 'Pump of the fuel cell line', 'suction:LH LO:FCL:P-228; discharge:LH LO:FCL:P-228'), (r'LP-32', 'Hydrogen feed pump', 'liquid hydrogen in:LH:ENG; liquid hydrogen out:LH:ENG; drive gas in:HG:DRV:P-704, P-705; drive gas out:HG PV:DRV:P-704, P-705'), (r'OP-32', 'Oxygen feed pump', 'liquid oxygen in:LO:ENG; liquid oxygen out:LO:ENG; drive gas in:OG:DRV:P-704, P-705; drive gas out:OG:DRV:P-704, P-705'), (r'PW-24', 'Product water pump', 'product water:PW:FCL'), (r'EVF-', 'Evaporator of the fuel cell line, outside', 'liquid in:LH LO:FCL; gas out:HG OG:FCL; heat, cell water:-:FCC:P-228'), (r'(KP-23|KX|KT|KV|KF-23|OS)', 'Water of the fabrication hall', 'pipes:-:FAB:P-217'), (r'XV-15-', 'Motor valve, shield water', 'pipe:SW:PLM'), (r'DWT-', 'Pumps of the big drinking water tank', 'fill:CW PW TW:DWT:P-238; outlet:CW PW TW:DWT:P-238; drain:DR:DWT:P-238; vent:TV:DWT:P-238, on the tank wall, not on the pump set'),
 (r'(FP-|JP-)', 'Fire pump', 'suction:FTM:FPU:F-201, F-202, F-213; discharge:SPM:FPU:F-201, F-202, F-213; test return:FTM:FPU:F-201, F-202, F-213'), (r'MP-12', 'Water mist pump', 'suction:FTM:FPU:F-201; discharge:SPM:FPU:F-201'), (r'(SBP|EHB)-', 'Spray booster', 'suction:FW:FHL; discharge:FW:FHL'), (r'(DV-|PA-23)', 'Deluge or pre-action valve', 'fire water in:FW:FHL; spray pipe out:FW:FHL'), (r'GR-[AB]', 'Argon release panel', 'argon pipe to the cell:AG:ARG'), (r'DPC-', 'Air compressor, dry pipes', 'compressed air to the valves:-:FHL:F-203'),
]
# group : consequence 1 life safety, 2 stops the ship or a system, 3 the rest : what is missing : who draws it : size of the work : in work by
G = dict(
 FPU=(1, 'Fire pumps: suction, discharge and test pipe', 'F', 'about 30 pipes DN65 to DN250 in 4 places, 1 sheet each', 'P/F agent'), FHL=(1, 'Water sprays of the big halls: boosters, deluge valves, compressor', 'F', 'connections to pipes that exist; places of 12 valves', 'P/F agent'), ARG=(1, 'Argon to the generator cells', 'F', 'small', ''),
 SMK=(1, 'Smoke fans of the big halls: water and drain of the wet filter, place of the fans', 'M, P', '16 pairs of fans, 9 of them without a place', ''), SPF=(1, 'Pressure fans of the stairs: inlets and outlet are holes in a list, no duct', 'M, A', '21 fans, each 6 to 17 m of duct and 2 dampers', ''), H2F=(1, 'Air of the hydrogen and oxygen halls', 'M', 'a few ducts', ''), BAT=(1, 'Extract of the battery and fuel cell rooms', 'M', 'small', ''),
 SCR=(1, 'Carbon dioxide, hot water and oxygen between the 56 air units and the air plant', 'M', '3 mains of about 635 m and 56 branches each', ''), APL=(1, 'Pipes inside and between the air plant rooms', 'M', '15 rooms, about 60 pipes', ''), FCC=(1, 'Cooling loop of the fuel cells (emergency power)', 'M', '2 loops DN150 to DN200, 2 rooms, 4 sleeves, exchangers outside', ''), FCL=(1, 'Hydrogen, oxygen and water of the fuel cells (emergency power)', 'P', 'manifolds in 2 rooms', ''),
 POD=(1, 'Escape pods: rooms still served as workshops and machinery rooms', 'E, T, C, M', '16 new pod rooms: power, light, alarm, door signals; 6 older rooms to check', ''), DOOR=(1, 'Pressure doors and hall doors: power and signal', 'E, T, C', 'circuits by door', ''), REFU=(1, 'Refuges: power, telephone', 'E, T', 'last cables', ''), ROOM=(1, 'Rooms without air, sprinkler or detector', 'M, F', 'by hand', ''), AGN=(1, 'Agent rooms: pipe from the cylinder to the nozzles', 'F', '163 rooms, 1 typical detail and 10 m of pipe each', ''), HFW=(1, 'Big halls without any fire water line', 'F', 'ring main and branches', 'P/F agent'), RCL=(1, 'Reactor cooling loops RCL-N and RCL-S', 'M', '8 loops DN200, 2 shafts', 'M agent'),
 GAS=(1, 'Gas detection of battery rooms', 'C, M', 'small', ''), CW=(2, 'Condenser water of the chillers and of the fabrication hall', 'M', 'mains DN150 to DN250 from 10 chiller rooms to the hull', 'M agent'), NH3=(2, 'Ammonia between hull and radiators', 'M', 'headers DN450 along the spine, 20 machines outside', ''), CHW10=(2, 'Chilled water between main, pumps and chillers', 'M', '10 rooms, about 6 pipes each', 'M agent'), CWA=(2, 'Condenser, cooling and chilled water of the aft machine halls', 'M', 'one main from deck 6 to the cold bays and about 40 branches', 'M agent'), HEL=(2, 'Helium between compressors, cold boxes and coils', 'M', 'last metres', 'M agent'), JMP=(2, 'Jump drive and energy halls: water, air, vacuum', 'M', 'last metres', ''), GEN=(2, 'Generator cells: sodium, oil', 'M', 'last metres', 'M agent'),
 ENG=(2, 'Feed of the engines and feed pumps', 'P', '18 rear engines, 36 flanges', 'P/F agent'), DRV=(2, 'Drive gas of the feed pumps', 'P', '8 pumps, 16 flanges', 'P/F agent'), TNK=(2, 'Tanks', 'P', '', 'P/F agent'), HPU=(2, 'Heat pumps and heating water pumps', 'M', '3 rooms', ''), HALL=(2, 'Cooling water to the units of the big halls', 'M', '8 halls have no line at all: about 1,500 m of pipe pairs', ''), PLM=(3, 'Pumps, heaters and tanks of the plumbing set: pipes inside the plant room', 'P', 'pipework inside about 20 rooms', ''), TRT=(3, 'Water treatment plant: pipes between the machines', 'P', '4 rooms', ''), IRR=(3, 'Irrigation and garden water', 'P', '3 rooms', ''), DWT=(2, 'Big drinking water tanks', 'P', '2 tanks: fill, outlet, drain, vent and level each', 'P/F agent'), FAB=(3, 'Machine cooling water of the fabrication hall', 'P, M', 'one hall', ''), COLD=(3, 'Refrigerant of the cold store and vault', 'M', 'racks and 9 coolers without a place', ''), REF=(2, 'Refrigerant relief and purge to the outside', 'M', '20 machines', ''), VENT=(3, 'Vents and outlets of vacuum plants', 'P, M', '7 pipes', ''), SUMP=(3, 'Sump pumps of the halls', 'P', 'discharge pipes', ''),
 AIR=(2, 'Air units: ducts', 'M', 'last metres', ''), CHWU=(3, 'Air units and room units: chilled water', 'M', '', ''), HHWU=(3, 'Air units and room units: heating water', 'M', '', ''), DRN=(3, 'Condensate of air units and room units', 'P', '', ''), DRNH=(3, 'Condensate of the units of the big halls', 'P', '60 units', ''), PWR=(2, 'Power', 'E', '', ''), PWR1=(1, 'Power of life safety machines', 'E', '', ''), SIG=(3, 'Control points', 'C', '', ''), SIG1=(1, 'Control points of life safety machines', 'C', '', ''), LVL=(3, 'Level, vent and overflow of water tanks', 'P, C', '', ''))
HALLOF = dict(GHU='V27 V28', HLD='V21', ENH='V02 V03', VEH='V30 V31', FAB='V29', HEH='V06 V07', FST='V34', PLT='V04 V05', SPB='V19 V20', NAC='V17 V18', TNK='V25 V26', EVS='V32', EVD='V32', EVV='V33', REF='V32', CXF='V32', DWT='V25 V26', LP='V13 V14', OP='V16', FP2='V13 V14', FPO='V16', LKF='V15 V16 V13 V14', CVF='V12', GR='V01', OXF='V15 V16', KP='V29', KX='V29', KT='V29', KV='V29', KF='V29', OS='V29', BCWP='V06 V07', BSWP='V06 V07', BHX='V06 V07', HWP='V06 V07', OWP='V06 V07', NCWP='V06', GOP='V06 V07', GCP='V06 V07', CCP='V06 V07', SNP='V01', JSF='V08 V09 V10', EHB='V02 V03', SBP='V04', PA='V08', GP='V27 V28', XV='V11')
def hall_of(t, room=''):
    k = t.split('-')[0]; n = {'DV-32-1': 'V13', 'DV-32-2': 'V13', 'DV-32-3': 'V13', 'DV-32-4': 'V14', 'DV-32-5': 'V14', 'DV-32-6': 'V14', 'DV-30-1': 'V02', 'DV-30-2': 'V03', 'DV-15-1': 'V04', 'DV-15-2': 'V04', 'DV-35-1': 'V05', 'DV-35-2': 'V05'}.get(t)
    if t.startswith('HXF-17'): n = 'V13' if '-S' in t else 'V14'
    if t.startswith('KP-24'): return []
    if k == 'SXF': n = {'HLD': 'V21', 'ENH': 'V02 V03', 'VEH': 'V30 V31', 'FAB': 'V29', 'HEH': 'V06 V07', 'FST': 'V34', 'CST': 'V32'}.get(t[7:10])
    if k == 'SU': n = {'29': 'V06 V07', '23': 'V29', '15': 'V04', '22': 'V25 V26', '26': 'V19 V20', '32': 'V17 V18', '35': 'V05 V12'}.get(t[3:5]); n = {'SU-29-1': 'V30', 'SU-29-2': 'V31', 'SU-32-3': 'V13', 'SU-32-4': 'V14', 'SU-32-5': 'V08', 'SU-32-6': 'V08', 'SU-32-7': 'V09', 'SU-32-8': 'V10'}.get(t, n)
    n = n or HALLOF.get(k); return [h for h in halls() if n and h[0] in n.split()]
# ================================================================ lists
@functools.lru_cache(None)
def lists():
    """tags that a circuit, a motor list or a feeder names; tags that a points list names"""
    P, S = {}, {}
    for r in rows('E_circuits'):
        for w in re.findall(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:/[A-Z0-9]+)?', r['description']): P.setdefault(w, f"{r['board']} circuit {r['circuit']}")
        m = re.match(r'(Lights|Fan coils|Small fans and motors|Emergency lights) (\d\d[A-Z]\S*)(.*)', r['description'])
        if m: [P.setdefault(f"{'Fan coils' if m[1][0] == 'S' else m[1]} {w}", f"{r['board']} circuit {r['circuit']}") for w in (m[2], *(m[2][:2]+q for q in re.findall(r'\b[A-Z]{2}\d+', m[3])))]
    for f, c in (('E_motors', 'Tag'), ('E_fire_pumps', 'Tag')):
        for r in rows(f): P.setdefault(r[c], f"{f}.csv {r.get('Circuit') or r.get('From')}")
    for r in rows('E_jump_feeders'):
        for w in re.findall(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+', r['feeds']): P.setdefault(w, f"{r['board']}, E_jump_feeders.csv")
    for f, c in (('C_points', 'equipment'), *((f'points_{s}', None) for s in 'MPFET')):
        for r in rows(f): t = r[c] if c else next(iter(r.values())); t and S.setdefault(t.strip(), f'{f}.csv')
    for t in list(S):                                                             # "VNT-01-1, 2" or "FP-22-1 to 4"
        for q in re.split(r',\s*| to ', t)[1:]: re.fullmatch(r'\w{1,3}', q) and S.setdefault(re.sub(r'\w+$', q, re.split(r',| to ', t)[0]), S[t])
    return P, S
def named(L, t):
    """entry of a list for a tag: the tag itself, one of its A/B parts, or the machine it is a part of"""
    if t in L: return L[t]
    b = re.sub(r'(?<=\d)[A-D]$', '', t)
    if b in L: return L[b]
    q = [k for k in L if k.startswith(t) and re.fullmatch(r'[-./]?[A-Z]?\d*|[-./].*', k[len(t):])]; return L[q[0]] if q else None
# ================================================================ forward: machines and their connections
HEAD = ['consequence', 'group', 'state', 'tag', 'kind', 'set', 'deck', 'place', 'x', 'y', 'z', 'duty', 'connection', 'gap m', 'nearest line', 'evidence', 'set to act', 'in work by', 'place from']
FL = [(r'Chilled water in', 'CRM', 'CHW10', ''), (r'Chilled water out', 'CFM', 'CHW10', ''), (r'Condenser water', '-', 'CW', NOC), (r'Cooling water (in|out), (38|45)', '-', 'CWA', 'M-238'), (r'Helium, 1,600', 'HH', 'HEL', ''), (r'Helium return', 'HL', 'HEL', ''), (r'(Cold helium|Helium from)', 'HC', 'HEL', ''), (r'Suction', 'FTM', 'FPU', 'F-201, F-202, F-213'), (r'Discharge', 'SPM', 'FPU', 'F-201, F-202, F-213'),
      (r'Liquid hydrogen', 'LH', 'ENG', ''), (r'Liquid oxygen', 'LO', 'ENG', ''), (r'Drive gas in, hydrogen', 'HG', 'DRV', 'P-704, P-705'), (r'Drive gas in, oxygen', 'OG', 'DRV', 'P-704, P-705'), (r'Gas out, 400', 'HG PV', 'DRV', 'P-704, P-705'), (r'Gas out, 1343', 'OG', 'DRV', 'P-704, P-705'), (r'vent and relief', 'PV OV', 'TNK', ''), (r'liquid outlet', 'LH LO', 'TNK', ''),
      (r'Sodium hot', 'NH', 'GEN', ''), (r'Sodium cold', 'NC', 'GEN', ''), (r'Generator cooler, oil in', 'OF', 'GEN', ''), (r'Generator cooler, oil out', 'OR', 'GEN', ''), (r'Lubricating oil', 'OF OR', 'GEN', ''), (r'Gas (to|from) the heat source', '-', 'HEAT', ''), (r'13.8 kV', 'PWR', 'PWR', 'E_mv_cables.csv'), (r'Neutral', '-', 'PWR', 'E one-line diagram'),
      (r'Hydrogen, 5 bar', 'HG', 'FCL', 'P-228'), (r'Oxygen, 5 bar', 'OG', 'FCL', 'P-228'), (r'Product water', 'PW', 'FCL', 'P-228'), (r'Cooling water', '-', 'FCC', 'mech_feeds.csv, M-228'), (r'Vent of hydrogen', 'HV', 'FCL', '')]
G['HEAT'] = (2, 'Hot gas between the generators and their source of heat', 'M, reactor designer', '4 sets, 2 ducts each; the source of 19 MW a set is itself open', ''); G['CABH'] = (2, 'Cables to the machines of the big halls', 'E', 'circuits are listed, the last cable is not drawn', ''); G['CABH1'] = (1, 'Cables to life safety machines of the big halls and outside', 'E', 'circuits are listed, the last cable is not drawn', '')
G['TKH'] = (1, 'Shield tank in two halves: fill, drain, overflow, level, steam to space', 'P, C, M', '1 sheet: 2 fills, 2 drains, 2 overflows, 2 steam pipes, 2 sets of sensors', 'P/F agent'); G['BID'] = (1, 'Compressed air to the airtight dampers of the air units', 'P', 'one branch DN15 to each unit room', '')
class Out(list):
    def put(o, m, conn, state, grp, gap=None, line=None, ev=''):
        g = G[grp]; b = m.get('at'); o.append(dict(zip(HEAD, (g[0], g[1], state, m['tag'], m['kind'], m.get('set', ''), m.get('deck', ''), m.get('place', ''), *(b or ('', '', '')), m.get('duty', ''), conn, '' if gap is None else round(gap, 2), '' if line is None else routes()[line]['tag'], ev, g[2], g[4], m.get('src', '')), strict=True))); o[-1]['_g'] = grp
def key_of(a): return tuple(sorted({q for w in a.split() for q in SYS[w]}, key=str))
def judge(o, m, conn, alias, grp, note=''):
    k = key_of(alias); d = i = None
    if m.get('body'):
        g, z0, z1 = m['body']; d, i = to_body(k, g, z0, z1) if k else (None, None)
        if d is not None and d <= TOL_B: return o.put(m, conn, 'at the machine', grp, d, i)
    if m.get('fp') and k:
        q = in_room(k, *m['fp'])
        if q is not None: return o.put(m, conn, 'in the room', grp, d, q)
    if d is not None and d <= HALL_R: return o.put(m, conn, 'gap', grp, d, i, note)
    if m.get('halls') and k and not m.get('body'):
        for h in m['halls']:
            q = in_room(k, h[3], h[4], h[5])
            if q is not None: return o.put(m, conn, 'in the hall, machine has no place', grp, None, q)
    if m.get('halls') and k and m.get('body') and d is not None and d <= 15: return o.put(m, conn, 'gap', grp, d, i, note)
    if grp == 'DRN' and m.get('fp') and in_room(SYS['VD'], *m['fp']) is not None: note = ''; return o.put(m, conn, 'nowhere', grp, d, i, 'only a floor drain in the room')
    o.put(m, conn, 'list only' if note else 'nowhere', grp, d, i, note)
def flange(o, m, conn, p, alias, grp, note=''):
    k = key_of(alias); d, i = to_point(k, p) if k else (None, None); m = {**m, 'at': tuple(round(v, 2) for v in p)}
    o.put(m, conn, 'at the machine' if d is not None and d <= TOL_F else 'gap' if d is not None else 'list only' if note else 'nowhere', grp, d, i, note)
@functools.lru_cache(None)
def sheets(st):
    """text of the drawn sheets of a set, one string for each page"""
    try: return subprocess.run(['pdftotext', '-layout', f'{HERE}/pdf/{st}.pdf', '-'], capture_output=True, text=True, check=True).stdout.split('\f')
    except Exception: return []
def on_sheet(st, t):
    t_ = re.escape(re.sub(r'(?<=\d)[A-D]$', '', t)); a = re.sub(r'(\d)$', '', t); f = lambda rx: next((i+1 for i, x in enumerate(sheets(st)) if re.search(rx, x)), None)
    n = f(r'\b'+t_+r'(?!\d)') or (f(re.escape(a)+r'\d(,| to| and)') if a != t and st != 'F' else None); return f'only on a drawn sheet, page {n} of {st}.pdf' if n else ''
def power(o, m, t, life, why=''):
    P, _ = lists(); n = named(P, t) or why or on_sheet('E', t); k = SYS['PWR']; d = i = q = None
    if m.get('body'): d, i = to_body(k, *m['body'])
    if m.get('fp'): q = in_room(k, *m['fp'])
    big = not m.get('fp'); g = ('CABH1' if life else 'CABH') if big else ('PWR1' if life else 'PWR')
    if not n: return o.put(m, 'power', 'nowhere', 'PWR1' if life else 'PWR', d, i if q is None else q, 'no circuit names it'+('; a cable comes into the room' if q is not None else ''))
    st = 'at the machine' if d is not None and d <= TOL_B else 'in the room' if q is not None else 'list only'; o.put(m, 'power', st, g, d, i if q is None else q, n)
ALSO = {'CWP': 'CH', 'PCHP': 'CH', 'SCHP': 'CHW', 'PGF': 'CH', 'HHWP': 'HP', 'CF': 'DOAS', 'NCHP': 'NCH', 'NCWP': 'NCH', 'CVP': 'CPR', 'HWG': 'CPR', 'BCWP': 'BHX', 'BSWP': 'BHX', 'JSF': 'JSR', 'EVP': 'BAY', 'HWP': 'HCL', 'OWP': 'HCL', 'GOP': 'NAR', 'GCP': 'NAR', 'CCP': 'NAR', 'SNP': 'NAR', 'HAU': 'NAR', 'LKF': 'LCK', 'OXF': 'OXU', 'JHC': 'JHC', 'JAU': 'JAU', 'EAU': 'EAU', 'HHC': 'HCL', 'OHC': 'HCL', 'HCB': 'HCL', 'OCB': 'HCL', 'JCB': 'JHC', 'JCP': 'JCW', 'JSP': 'JCW', 'JHX': 'JCW', 'FCP': 'FCL', 'CXF': 'CZ', 'IFHX': 'RAD', 'NH3P': 'RAD', 'RAD': 'RAD', 'FCX': 'FCL', 'H2C': 'OGA', 'RT': 'OGA', 'ELY': 'OGA', 'CMP': 'SAB', 'CTO': 'TCC', 'FAN': 'TCC', 'GAN': 'TCC', 'CCP': 'NAR', 'CVF': 'CIS', 'TUF': 'TUN', 'OCS': 'NAR', 'CCS': 'NAR'}
def signal(o, m, t, life):
    _, S = lists(); n = named(S, t); a = t.split('-'); g = 'SIG1' if life else 'SIG'
    f = {'HXF-17': 'HXU-17', 'SXF-29-L': 'LOB-29', 'SXF-29-C': 'CZ-29'}.get(t[:6] if t[:6] == 'HXF-17' else t[:8]) or (t.startswith('OXF-32') and 'OXL-32') or (t.startswith('SXF') and (dict(HLD='HLD-23', ENH='ENH-23A', VEH='VEH-29A', FAB='FAB-23', PLT='PLT-15A', HEH='HEH-23A', FST='FST-29', SPB='SPB-26A', NAC='NAC-32A', TNK='TNK-22A').get(t[7:10])))
    if not n and f: n = next((f'points of {k}, {S[k]}' for k in S if k.startswith(f)), None)
    if not n and a[0] in ALSO: q = [k for k in S if k.startswith(ALSO[a[0]]+'-') and (len(a) < 3 or any(x in k for x in ('-'.join(a[1:3]), a[1])))] or [k for k in S if k.startswith(ALSO[a[0]]+'-')]; n = f'points of {q[0]}, {S[q[0]]}' if q else None
    if not n and len(t) > 5: n = on_sheet('C', t)
    if not n: n = ROOMP().get(m.get('place')) or next((f'points of {k}, {S[k]}' for k in S if len(a) > 2 and k.startswith('-'.join(a[:2]))), None)
    if not n and (re.match(r'(BT|ET|EQ|FL|IX|DR|DI|KF|KT|KV|KX|OS|MR|SC|SD|CND|CCB|IP|FAB-23-|N2B|O2B|HRB)', t) or re.search(r'-(LT|TR|CR|CH)\d$', t)): return      # vessels, filters, lamps, cranes and tools with their own control
    o.put(m, 'control signal', 'list only' if n else 'nowhere', g, None, None, n or 'no points list names it')
@functools.lru_cache(None)
def ROOMP():
    P = {}
    for r in rows('C_points'):
        if not re.match(r'(RC|BV|ZV|PZ|SZ|PD|TBV)-', r['equipment']) and r['room']: P.setdefault(r['room'], f"points of {r['equipment']} in the same room, C_points.csv")
    return P
def base(t): return re.sub(r'(?<=\d)-?[A-D]$', '', t) if not re.match(r'(NCT|HAU|CCS|OCS|SNP|OHC|OWP|GR-|TUF)', t) else t
def forward():
    B, RM, W, bad = gather(); o = Out(); seen = {}; Hs = halls()
    L = [dict(r, set=s) for s in 'MPFE' for r in rows(f'loads_{s}')]
    extra = [dict(tag=r['Tag'], name=r['What'], room=r['Room'], set='M', essential='', kw=r['Input kW'], noload=1) for r in rows('mech_plant')]
    for r in rows('P_equipment'):
        t = r['tag']; q = [t]
        if ' to ' in t: a, b = t.split(' to '); st = re.sub(r'\d+$', '', a); q = [f'{st}{i}' for i in range(int(a[len(st):]), int(b)+1)]
        elif ', ' in t: q = [t.split(', ')[0]]
        extra += [dict(tag=u, name=r['name'], room=r['room'], set='P', essential='', noload=1) for u in q]
    extra += [dict(tag=t, name='', room='', set='M' if 'mech' in B[t][3] else 'P', essential='', noload=1) for t in B]
    for u in rows('mech_doas'): extra.append(dict(tag=u['Tag'], name='Dedicated air unit', room=u['Room'], set='M', essential='', noload=1))
    F = collections.defaultdict(list); src = {}
    for f, st in (('chillers', 'M'), ('helium', 'M'), ('pumps', 'P'), ('tanks', 'P')):
        for q in cad(f'{f}_connections.csv'): F[q[0]].append((q[1], tuple(map(float, q[2:5])))); src[q[0]] = (f, st)
    def room_of(r, t):
        rm = r.get('room') or ''
        if rm in RM: return rm
        b = B.get(t) or B.get(base(t))
        if b:
            for i, (fp, z, ty, dk) in RM.items():
                if abs(z-b[1]) < 3.6 and z-.1 <= b[1] < z+3.6 and fp.contains(b[0].centroid): return i
        return ''
    def mach(r):
        t = r['tag']; b0 = base(t); b = B.get(t) or B.get(b0); rm = room_of(r, t); m = dict(tag=b0, kind='', set=r['set'], duty=(r.get('name') or '').split(',')[0]); m['src'] = b[3] if b else 'no place in any set'
        if b and rm == '' and r.get('room') and False: pass
        inh = hall_of(b0); two = rm in RM and not (inh and not b) and not (b and not RM[rm][0].buffer(2).contains(b[0].centroid))
        if b: c = b[0].centroid; m['body'] = b[:3]; m['at'] = (round(c.x, 2), round(c.y, 2), round(b[1], 2)); m['deck'] = max(1, round((92-b[1])/4))
        if two: m['fp'] = (RM[rm][0], RM[rm][1], RM[rm][1]+3.7); m['place'] = rm; m['deck'] = RM[rm][3]
        elif inh or b:
            if not inh: c = b[0].centroid; inh = [h for h in Hs if h[3].buffer(.5).contains(c) and h[4]-.5 <= b[1] <= h[5]+.5]
            m['halls'] = inh; m['place'] = ', '.join(sorted({h[1]+(' '+h[2] if len(inh) == 1 and h[2] else '') for h in inh})) or r.get('room') or 'outside'
        else: m['place'] = r.get('room') or 'outside or no place'
        return m
    NOEX = {r['Tag'] for r in rows('mech_doas') if num(r['Exhaust L/s']) == 0}
    for r in L+extra:                                                             # machines of the four trades
        t = r['tag']; sp = next((q for q in SPEC if re.match(q[0], t)), None)
        if not sp: continue
        m = mach(r); b0 = m['tag'] = m['tag'] if t not in F else t
        if b0 in seen: continue
        seen[b0] = 1; m['kind'] = sp[1]; life = r.get('essential') == 'life safety' or bool(re.match(r'(FP-|JP-|MP-12|SXF|SPF|HXF|OXF|GR-)', b0)); had = set()
        if b0 in F: m['src'] = f'3D CAD, {src[b0][0]}_connections.csv'; p = F[b0][0][1]; m['at'] = p
        for c, p in F.get(b0, []):
            for rx, al, g, note in FL:
                if re.match(rx, c, re.I): had.add(g); flange(o, m, c, p, al, g, note); break
        for q in sp[2].split('; '):
            a = q.split(':'); lab, al, g, note = a[0], a[1], a[2], ':'.join(a[3:]).strip()
            if b0 in F and g in had and lab != 'test return' or b0 in F and lab.startswith('cooling water'): continue
            if b0 in NOEX and lab.startswith('exhaust'): continue
            if g == 'SMK' and 'wet filter' in lab:                                 # the filter stands at the fan: both its pipes have to end within the size of the filter from the fan
                e = [(r, min(math.dist(p, r['pts'][-1]) if 'water' in r['tag'] else math.dist(p, r['pts'][0]) for p in [(m['at'][0], m['at'][1], m['at'][2])])) for r in routes() if r['tag'] in (f"WF{b0[3:]} water", f"WF{b0[3:]} drain")] if m.get('body') and m.get('at') else []
                if len(e) == 2: d_ = max(q for _, q in e); o.put(m, lab, 'at the machine' if d_ <= 2.5 else 'gap', g, d_, None, 'F-236'); continue
            judge(o, m, lab, al, g, note)
        if not r.get('noload') or re.match(r'(DOAS|HXU|OXU|OXL|HCB|OCB|JCB)', b0):
            fan = {'DOAS': 'SF'}.get(b0[:4]); power(o, m, b0.replace('DOAS', 'SF')+'A' if fan else b0, life)
        if not re.match(r'(NX|OX-13|NCT|RAD|LB|CS|BR|NT|DT|ND)', b0): signal(o, m, b0, life)
    tank = [(t, F[t]) for t in F if t[:3] in ('HT-', 'OT-')]                       # propellant tanks
    PV_ = [r['what'] for r in rows('P_cryo_valves')]
    for t, fl in tank:
        m = dict(tag=t, kind='Tank for liquid hydrogen' if t[0] == 'H' else 'Tank for liquid oxygen', set='P', deck=t[3:5], place='Propellant halls' if t[0] == 'H' else 'Oxygen rooms', duty='propellant', src='3D CAD, tanks_connections.csv'); p = fl[0][1]
        for c, q in fl: flange(o, m, c, q, 'PV OV' if 'vent' in c else 'LH' if t[0] == 'H' else 'LO', 'TNK')
        n = any(t in w for w in PV_); m['at'] = p; o.put(m, 'relief valve', 'list only' if n else 'nowhere', 'TNK', None, None, 'P_cryo_valves.csv'); signal(o, m, t, False)
    for f, st, n in (('generators', 'E', 'Generator set, sodium cooled'), ('fuel_cells', 'E', 'Fuel cell module')):
        for q in cad(f'{f}_connections.csv'):
            m = dict(tag=q[0], kind=n, set='E', deck=24 if 'EPU' in q[0] else 32, place={'EPU-A': '24ES07', 'EPU-B': '24EP07'}.get(q[0][:5], f'cell {q[0][5:]}'), duty=n, src=f'3D CAD, {f}_connections.csv')
            for rx, al, g, note in FL:
                if re.match(rx, q[1], re.I): flange(o, m, q[1], tuple(map(float, q[2:5])), al, g, note); break
            else: print('flange without a rule', q[:2])
    for t in ('EPU-A', 'EPU-B', *(f'SSTG-{c}' for c in ('A1', 'A2', 'B1', 'B2'))): m = dict(tag=t, kind='Fuel cell unit' if t[0] == 'E' else 'Generator set, sodium cooled', set='E', deck=24 if t[0] == 'E' else 32, place={'EPU-A': '24ES07', 'EPU-B': '24EP07'}.get(t, f'cell {t[5:]}'), duty='emergency power' if t[0] == 'E' else 'ship power'); signal(o, m, t, t[0] == 'E')
    for r in rows('E_fuel_cells'):
        fp, z, ty, dk = RM[r['room']]; m = dict(tag=r['unit'], kind='Fuel cell unit', set='E', deck=dk, place=r['room'], duty='emergency power', fp=(fp, z, z+3.7)); q = in_room(SYS['PWR'], *m['fp']); o.put(m, 'power out', 'in the room' if q is not None else 'list only', 'PWR1', None, q, 'E_mv_cables.csv'); judge(o, m, 'extract duct', 'EA', 'BAT')
    for n, x, y in (('RCL-N', -14.25, -332.35), ('RCL-S', -12.5, -361.)): m = dict(tag=n, kind='Reactor cooling after a stop, 4 loops', set='M', deck=32, place='Reactor hall', at=(x, y, -20.), duty='decay heat to the shield tank', src='M-249, M-251, COORDINATION.md'); [o.put(m, c, 'list only', 'RCL', None, None, 'M-249, M-251') for c in ('water out of the reactor to the exchanger', 'water back to the reactor', 'relief', 'fill and drain')]; o.put(m, 'steam outlet of the tank half', 'nowhere', 'RCL', None, None, 'asked for in COORDINATION.md'); signal(o, m, n, True)
    # rooms
    heads = collections.Counter(r['room'] for r in rows('F_heads')); ag = {r['room'] for r in rows('F_agent')}; agp = {r['tag'][3:] for r in routes() if r['sys'] == 'gas suppression'}; det = collections.Counter(r['room'] for r in rows('F_devices') if r['kind'] in ('S', 'H', 'AS', 'MS', 'VF', 'MR', 'BD')); D_ = collections.Counter(r['room'] for r in rows('T_devices')); P, S = lists(); old = {r['Room']: r['Type'] for r in rows('A_rooms')}; ru = {}
    for r in rows('mech_room_units'): ru[re.sub(r'^[A-Z]+-(\d\d[A-Z]{2}\d+).*', r'\1', r['Tag'])] = r
    for i, (fp, z, ty, dk) in RM.items():
        w = W.get(i, {}); fr = (fp, z-.05, z+3.95); c = fp.centroid; m = dict(tag=i, kind='Room', set='A', deck=dk, place=ty, at=(round(c.x, 2), round(c.y, 2), z), duty=ty, fp=fr, src='ship model'); pod = ty == 'Escape pods'
        need = [('supply air', 'SA', 'ROOM'), ('return or exhaust air', 'REA', 'ROOM')]
        if w.get('unit') in ('FCU', 'CRAH', 'CAU'):
            q = ru.get(i, {}); m2 = dict(m, tag=q.get('Tag') or f"{w['unit']}-{i}", kind=dict(FCU='Fan coil units of a room', CRAH='Precision coolers of a room', CAU='Crop air units of a room')[w['unit']], set='M', place=i, duty=ty)
            if (w.get('chw') or 0) > 0: judge(o, m2, 'chilled water in', 'CF', 'CHWU', ''); judge(o, m2, 'chilled water out', 'CR', 'CHWU', '')
            if (w.get('hhw') or 0) > 0: judge(o, m2, 'heating water in', 'HF', 'HHWU', ''); judge(o, m2, 'heating water out', 'HR', 'HHWU', '')
            if (w.get('cond') or 0) > 0: judge(o, m2, 'condensate drain', 'CO', 'DRN', '')
            power(o, m2, f"{w['unit']}-{i}", False, P.get(f'Fan coils {i}', '')); n = named(S, f'RC-{i}') or named(S, f"{w['unit']}-{i}"); o.put(m2, 'control signal', 'list only' if n else 'nowhere', 'SIG', None, None, n or 'no room controller in the points lists')
        for lab, al, g in need: judge(o, m, lab, al, g)
        q = in_room(SYS['SP'], *fr); hz = heads[i]; o.put(m, 'fire: sprinkler or gas', 'at the machine' if q is not None and hz or i in agp else 'list only' if i in ag or hz else 'in the room' if q is not None else 'nowhere', 'AGN' if i in ag else 'ROOM', None, q, f'{hz} heads, F_heads.csv' if hz else 'F_agent.csv, pipe drawn' if i in agp else 'F_agent.csv, no pipe between cylinder and nozzles is drawn' if i in ag else '')
        o.put(m, 'fire detector', 'list only' if det[i] else 'nowhere', 'ROOM', None, None, f'{det[i]} in F_devices.csv' if det[i] else ''); n = P.get(f'Lights {i}'); q = in_room(SYS['PWR'], *fr); o.put(m, 'power and light', 'in the room' if n and q is not None else 'list only' if n else 'nowhere', 'PWR', None, q, n or '')
        q = in_room(SYS['DAT'], *fr); (q is not None or D_[i] or old.get(i) != ty) and o.put(m, 'data cable', 'in the room' if q is not None else 'list only' if D_[i] else 'nowhere', 'SIG', None, q, f'{D_[i]} devices in T_devices.csv' if D_[i] else '')
        if pod: m3 = dict(m, kind='Escape pods, 4 of six', tag='POD-'+i, place=i, duty='escape'); same = old.get(i) == ty; nm = [k for k in {**P, **S} if 'POD' in k and i in k]; [o.put(m3, lab, 'list only' if nm else 'nowhere', 'POD', None, None, 'the lists still serve it as '+(old.get(i) or '-') if not same else 'no list names the pods') for lab in ('power and charging', 'launch and door signal', 'alarm and voice', 'air of the pods')]
    for i in ('06RS08', '06RP08', '10TC47'):
        if i in RM and old.get(i) != RM[i][2]: m = dict(tag=i, kind='Room with a new use', set='A', deck=RM[i][3], place=RM[i][2], duty=RM[i][2], src='ship model'); o.put(m, 'all services', 'nowhere', 'ROOM', None, None, f"the sets still serve it as {old.get(i) or 'nothing'}")
    for r in rows('E_gas'):
        i = r['room']; 
        if i not in RM: continue
        fp, z, ty, dk = RM[i]; c = fp.centroid; m = dict(tag='GD-'+i, kind='Gas detection', set='E', deck=dk, place=i, at=(round(c.x, 2), round(c.y, 2), z), duty=r['type']+': '+r['gas source'][:40], fp=(fp, z, z+3.9)); n = named(S, 'GD-'+i) or named(S, 'GAS-'+i) or next((f"C_points.csv {x['equipment']}" for x in rows('C_points') if x['equipment'].startswith('HXF') and x['room'] == i and re.search('hydrogen|gas', x['what'], re.I)), None) or next((f'{f}.csv' for f in ('points_M', 'points_F', 'points_E') if any(i in ' '.join(x.values()) and re.search('gas|hydrogen', ' '.join(x.values()), re.I) for x in rows(f))), None); o.put(m, 'signal of the detectors', 'list only' if n else 'nowhere', 'GAS', None, None, n or 'E_gas.csv names them, no points list does')
    # boards
    known = {r['Board'] for r in rows('E_boards')} | {r['Tag'] for r in rows('E_transformers')} | {r['Tag'] for r in rows('E_switchgear')}
    for r in rows('E_boards')+[dict(Board=q['Tag'], Room=q['Room'], **{'Fed from': 'a panel'}) for q in rows('E_transformers')]:
        i = r['Room']; m = dict(tag=r['Board'], kind='Distribution board' if r['Fed from'] != 'a panel' else 'Transformer', set='E', place=i, duty='feeds circuits'); f = r['Fed from']; ok = f == 'a panel' and named(P, r['Board']) or f in known or re.match(r'(UO|USS)-', f)
        if i in RM: m['deck'] = RM[i][3]; m['fp'] = (RM[i][0], RM[i][1], RM[i][1]+3.95); c = RM[i][0].centroid; m['at'] = (round(c.x, 2), round(c.y, 2), RM[i][1])
        q = in_room(SYS['PWR'], *m['fp']) if i in RM else None; o.put(m, 'feeder', 'in the room' if ok and q is not None else 'list only' if ok else 'nowhere', 'PWR', None, q, f'from {f}' if ok else f'fed from {f}, which is in no list')
    # doors, refuges, halls
    PD = [k for k in P if k.startswith('PDP-')]
    for r in rows('A_pressure_doors')+[dict(Door=x['Door'], Deck=x['Deck'], x=x['x'], y=x['y'], Status=x['Hall']) for x in rows('A_hall_doors') if x['Door'].startswith('HD-')]:
        t = r['Door']; m = dict(tag=t, kind='Pressure door' if t[0] == 'P' else 'Pressure door of a big hall', set='A', deck=r['Deck'], place=r['Status'], at=(float(r['x']), float(r['y']), ''), duty='holds pressure and fire', src='A lists'); dk = int(r['Deck']); n = named(P, t) or next((P[k]+', allowance '+k for k in PD if re.match(rf'PDP-{dk:02d}(R|$|\D)', k)), None)
        (t[0] == 'P' or t in ('HD-23-5', 'HD-23-6') or t[:5] == 'HD-29') and o.put(m, 'power', 'list only' if n else 'nowhere', 'DOOR', None, None, n or 'no circuit for this door or its deck'); n = named(S, t) or named(S, 'PC-'+t) or on_sheet('C', t); o.put(m, 'control signal', 'list only' if n else 'nowhere', 'DOOR', None, None, n or 'no points list names it')
    txt = ' '.join(r['name'] for r in rows('loads_E') if r['tag'].startswith('RFG')); tel = {r['tag'] for r in rows('T_devices')}
    for r in rows('A_refuges'): m = dict(tag=r['Refuge'], kind='Refuge', set='A', deck=r['Deck'], place=r['Hall'], at=(float(r['x']), float(r['y']), float(r['Floor'])), duty=f"{r['People']} people", src='A_refuges.csv'); ok = re.search(rf"\b{r['Refuge']}\b", txt); o.put(m, 'power', 'list only' if ok else 'nowhere', 'REFU', None, None, 'loads_E.csv RFG' if ok else ''); ok = 'ET-RFG-'+r['Refuge'] in tel; o.put(m, 'telephone', 'list only' if ok else 'nowhere', 'REFU', None, None, 'T_devices.csv' if ok else '')
    code = {'Garden': 'V27 V28', 'Main cargo hold': 'V21', 'Engine halls, two': 'V02 V03', 'Vehicle hold, two halves': 'V30 V31', 'Fabrication hall': 'V29', 'Heat exchanger halls, two': 'V06 V07', 'Cold store': 'V32', 'Fore stores': 'V34', 'Upper engine plant': 'V04', 'Lower engine plant': 'V05', 'Spine cargo bays, two': 'V19 V20', 'Nacelle drives, two': 'V17 V18', 'Water tank galleries, two': 'V25 V26', 'Propellant halls, two': 'V13 V14', 'Upper oxygen room': 'V15', 'Lower oxygen room': 'V16', 'Jump drive hall': 'V08', 'Energy hall, starboard': 'V09', 'Energy hall, port': 'V10'}
    for r in rows('F_halls'):
        for v in code.get(r['hall'], '').split():
            h = next(h for h in Hs if h[0] == v); g = h[3].buffer(-1.); P_, I_ = window(SYS['SP'], g.bounds[1], g.bounds[3]); k = (P_[:, 2] > h[4]) & (P_[:, 2] < h[5]); I_ = I_[k][shapely.contains(g, shapely.points(P_[k][:, :2]))] if k.any() else I_[:0]; c = g.centroid; m = dict(tag=f"{r['code']}{h[2]}", kind='Fire water of a big hall', set='F', deck='', place=h[1]+' '+h[2], at=(round(c.x, 1), round(c.y, 1), h[4]), duty=f"{r['means']}, {r['L/min']} L/min", src='ship model')
            o.put(m, 'fire water main', 'in the room' if len(set(I_)) > 1 else 'list only', 'HFW', None, int(I_[0]) if len(I_) else None, f"F_halls.csv: from {r['water from']}, {r['state']}; {len(set(I_))} lines in the hall")
    # the 18 rear engines, the two halves of the shield tank, air of the airtight dampers
    H_ = cad('engine_places.csv')
    for q in H_:
        for f, al, x in (('hydrogen inlet DN200', 'LH', q[6]), ('oxygen inlet DN150', 'LO', q[7])):
            pt = (float(x), float(q[3])+3, float(q[4])); m = dict(tag=q[0], kind='Rear engine, '+q[1], set='P', place='outside, aft', deck='', at=(float(q[2]), float(q[3]), float(q[4])), duty='thrust', src='3D CAD, engine_places.csv'); d, i = to_point(key_of(al), pt, 200.); o.put(m, f, 'nowhere', 'ENG', d, i, 'mains end at y -389 to -391 in the engine plants')
    for h, y0, y1 in (('forward', -356., -306.), ('aft', -386., -357.)):
        m = dict(tag=f'Shield tank, {h} half', kind='Tank half', set='P', place='Shield tank', deck=15, duty='105,000 to 110,000 t of water' if h == 'forward' else '62,000 to 64,000 t of water', src='COORDINATION.md, S-151')
        for c, rx in (('fill', 'fill'), ('drain', 'drain'), ('overflow', 'overflow')):
            i = next((k for k, r in enumerate(routes()) if r['set'] == 'P' and r['tag'].startswith('SW-15') and rx in r['tag'] and any(y0 <= a[1] <= y1 for a in r['pts'])), None); o.put(m, c, 'at the machine' if i is not None else 'nowhere', 'TKH', None, i)
        o.put(m, 'level sensors', 'list only' if h == 'aft' and any('SHT-15' == x['equipment'] for x in rows('C_points')) else 'nowhere', 'TKH', None, None, 'C_points.csv SHT-15 knows one tank, not two halves'); o.put(m, 'steam outlet to space', 'nowhere', 'TKH', None, None, 'asked for by the Captain 06:34, 5 kg/s')
    BI = collections.Counter(r['Unit'] for r in rows('mech_dampers') if r['Tag'].startswith('BID'))
    for u, n in sorted(BI.items()):
        i = next((r['room'] for r in rows('C_points') if r['equipment'] == u and r['room']), '')
        if i in RM: fp, z, ty, dk = RM[i]; c = fp.centroid; m = dict(tag=u, kind='Air unit, airtight dampers', set='M', place=i, deck=dk, at=(round(c.x, 2), round(c.y, 2), z), duty=f'{n} dampers with an air valve', src='mech_dampers.csv, C_points.csv'); q = in_room(SYS['CA'], fp, z, z+3.95); o.put(m, 'compressed air', 'in the room' if q is not None else 'nowhere', 'BID', None, q, 'C_points.csv: 24 V relay to the air valve')
    return o, bad
# ================================================================ the reverse: ends of routes
FAM = [('shield', 'shield water'), ('oxygen', 'oxygen'), ('hydrogen', 'hydrogen'), ('bilge', 'cistern|fire water, pumped|soil'), ('air', r'(supply|return|exhaust) air'), ('fire', r'fire |sprinkler|water mist'), ('power', r'kV|busway|ladder [ABC]|conduit|power'), ('data', r'data|fibre|speaker')]      # systems that go over into each other; elsewhere a line of another system beside an end is no connection
fam = functools.lru_cache(None)(lambda sy: next((n for n, rx in FAM if re.search(rx, sy)), sy))
def touch(A, B, own, sz, P, ek, es, R=1.2):
    """nearest other line for each end -> m between the axes, and whether they touch: axes closer than half the larger size + 0.15 m"""
    T = STRtree(shapely.linestrings(np.stack([A[:, :2], B[:, :2]+1e-6], 1))); n = np.full(len(P), 9.); m = np.zeros(len(P), bool); w = np.full(len(P), -1); pr = set()
    for i in range(0, len(P), 500):
        q, h = T.query(shapely.points(P[i:i+500, :2]), predicate='dwithin', distance=R); q = q+i; ok = own[h] != ek[q]; q, h = q[ok], h[ok]
        a, b, p = A[h], B[h], P[q]; ab = b-a; t = np.clip(((p-a)*ab).sum(1)/np.maximum((ab**2).sum(1), 1e-12), 0, 1); d = np.linalg.norm(a+t[:, None]*ab-p, axis=1); pr |= set(zip(ek[q[d <= R]].tolist(), own[h[d <= R]].tolist())); m[q[d <= .5*np.maximum(sz[h], es[q])+.15]] = True
        for k in np.argsort(-d): n[q[k]], w[q[k]] = (d[k], own[h[k]]) if d[k] < n[q[k]] else (n[q[k]], w[q[k]])
    return n, m, w, pr
def meet(ends, groups):
    """ends: (route, point, size), judged against the lines of the same group -> list of (m, touches, other route)"""
    R = routes(); G_ = collections.defaultdict(list); E_ = collections.defaultdict(list); out = [None]*len(ends)
    for i, r in enumerate(R): G_[groups(r)].append(i)
    for k, e in enumerate(ends): E_[groups(R[e[0]])].append(k)
    for g, ks in E_.items():
        A, B, o, z = [], [], [], []
        for i in G_[g]:
            p = R[i]['pts']
            for a, b in zip(p, p[1:]): A.append(a); B.append(b); o.append(i); z.append(R[i]['size'])
        n, m, w, pr = touch(*map(np.array, (A, B, o, z)), np.array([ends[k][1] for k in ks], float), np.array([ends[k][0] for k in ks]), np.array([ends[k][2] for k in ks]))
        for k, *v in zip(ks, n, m, w): out[k] = v
        PAIR.update(pr)
    return out
PAIR = set()
def holes():
    """points of all sleeve and opening lists"""
    P = []
    for f in sorted(os.listdir(SCH)):
        if not re.search(r'sleeve|holes|openings|pb1', f): continue
        for r in rows(f[:-4]):
            x, y = num(r.get('x')), num(r.get('y')); h = next((r[k] for k in r if k.startswith('height over')), None); dk = r.get('deck') or r.get('Deck') or ''
            if r.get('z'): P.append((x, y, num(r['z']), f, .9))
            elif r.get('x') and dk.isdigit(): P.append((x, y, 92-4*int(dk)+(num(h) if h else 2.), f, .9 if h else 2.6))
    return P
OUTL = r'vent|dump|overboard|relief|outlet|blow|EVS|HYV|ARO|purge|exhaust'
def reverse():
    """every end of every route -> list of (class, route, point, m to the nearest line of the same system, its route, note)"""
    from scipy.spatial import cKDTree
    R = routes(); B, RM, W, _ = gather(); ends = [(i, tuple(map(float, r['pts'][e])), r['size']) for i, r in enumerate(R) for e in (0, -1)]
    m1 = meet(ends, lambda r: (r['set'], r['sys'])); left = [k for k, v in enumerate(m1) if not v[1]]; m2 = dict(zip(left, meet([ends[k] for k in left], lambda r: fam(r['sys']))))
    tips = collections.defaultdict(list)
    for i, r in enumerate(R):
        for e in (0, -1): tips[r['set'], r['sys']].append((*r['pts'][e], i))
    tips = {g: (cKDTree(np.array(v)[:, :3]), np.array(v)[:, 3]) for g, v in tips.items()}
    H = holes(); HT = cKDTree(np.array([h[:3] for h in H])); HD = rows('F_heads'); HT2 = cKDTree(np.array([(num(h['x']), num(h['y']), 94.8-4*num(h['room'][:2]) if h['room'][:2].isdigit() else -999) for h in HD])); hr = [h['room'] for h in HD]
    FLG = [(tuple(map(float, q[2:5])), q[0]) for f in ('pumps', 'chillers', 'helium', 'tanks', 'generators', 'fuel_cells') for q in cad(f'{f}_connections.csv')]; FT_ = cKDTree(np.array([f[0] for f in FLG])) if FLG else None
    bd = [(t, b) for t, b in B.items()]; BT_ = STRtree([b[0] for _, b in bd]); rm = [(i, *v) for i, v in RM.items()]; RT_ = STRtree([v[1] for v in rm]); hl = halls(); out = []
    for k in range(len(ends)):
        i, p, sz = ends[k]; r = R[i]; d, ok, w = m1[k]; pt = Point(p[:2])
        if ok: out.append(('same system', i, p, d, w, '')); continue
        d2, ok2, w2 = m2[k]
        if ok2: out.append(('sister system', i, p, d2, w2, '')); continue
        b = next((bd[j][0] for j in BT_.query(pt, predicate='dwithin', distance=.8) if bd[j][1][1]-1. <= p[2] <= bd[j][1][2]+1.), None)
        if not b and FT_ is not None: q = FT_.query(p); b = FLG[q[1]][1] if q[0] <= .5 else None
        if b: out.append(('machine', i, p, d, w, b)); continue
        room = next((rm[j] for j in RT_.query(pt, predicate='dwithin', distance=.6) if rm[j][2]-.35 <= p[2] < rm[j][2]+4.), None)
        if r['sys'] == 'sprinkler' and sz < .08: q = HT2.query(p); room_ = hr[q[1]]; near_ = q[0]
        else: near_ = 9
        if near_ <= 2.2: out.append(('sprinkler head', i, p, d, w, room_)); continue
        if room: out.append(('riser room' if 'iser' in room[3] else 'room', i, p, d, w, room[0])); continue
        q, j = HT.query(p, k=5); s_ = next((H[b_][3] for a_, b_ in zip(q, j) if a_ <= H[b_][4]), None)
        if s_: out.append(('sleeve or opening in a list', i, p, d, w, s_)); continue
        if re.search(OUTL, r['tag']+' '+r['sys'], re.I): out.append(('outlet, vent or relief', i, p, d, w, '')); continue
        if d <= 1.2 and min(Point(p[:2]).distance(shapely.geometry.LineString([a_[:2], (b_[0]+1e-6, b_[1])])) for a_, b_ in zip(R[w]['pts'], R[w]['pts'][1:])) <= .5*max(sz, R[w]['size'])+.05: out.append(('over or under a line of its system', i, p, d, w, '')); continue
        if d <= 1.2: out.append(('beside a line of its system', i, p, d, w, '')); continue
        T, o = tips[r['set'], r['sys']]; t = next(((float(a_), int(o[b_])) for a_, b_ in zip(*T.query(p, k=min(6, len(o)))) if int(o[b_]) != i), (None, None))
        h = next((h for h in hl if h[4]-1 <= p[2] <= h[5]+1 and h[3].buffer(.5).contains(pt)), None); hn = f'{h[1]} {h[2]}'.strip() if h else ''
        if r['set'] == 'F' and re.search(r'hose|drop|shower|cab$|spray|room$', r['tag']): cl = 'hose, shower or nozzle'
        elif fam(r['sys']) == 'air': cl = 'mouth of a duct'
        elif re.match(DECKM, r['tag']) and fam(r['sys']) != 'data' and r['sys'] != 'speaker loop B' or fam(r['sys']) == 'data' and t[0] and t[0] < 12 or fam(r['sys']) == 'power' and '/' in r['tag'] and t[0] and t[0] < 40 or r['sys'] == 'sprinkler': cl = 'end of a main after its last branch'
        elif r['sys'] == 'speaker loop B': cl = 'speaker loop, last speaker'
        else: cl = 'open'
        out.append((cl, i, p, *t, hn))
    # pieces: routes of one kind joined by ends that come within 1.2 m of each other; a piece that reaches no machine, riser, sleeve or outlet hangs on nothing
    up = list(range(len(R)))
    def f(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for a, b in PAIR: up[f(a)] = f(b)
    # what may carry a piece: a machine, a riser room, a hole, an outlet, a tank; or, for ladders, ducts and room mains, a room with a machine, a board or telecom equipment in it
    MR = {i for t, b in B.items() for i in RM if abs(b[1]-RM[i][1]) < 1 and RM[i][0].contains(b[0].centroid)}
    MR |= {r['Room'] for r in rows('E_boards')}
    for i, v in RM.items():
        if re.search(r'lectric|elecom|witch|attery|UPS|ower|erver|lant|iser', v[2]): MR.add(i)
    tk = lambda r: r['set'] != 'M' and re.search(r'tank|room|engine|nacelle|header|spray|fuel|hose|suction|return|JSW|SW-|fill', r['tag'])
    ok = {f(q[1]) for q in out if q[0] in ('machine', 'riser room', 'sleeve or opening in a list', 'outlet, vent or relief') or q[0] == 'room' and q[5] in MR and not re.match(r'(IV|SP)-', R[q[1]]['tag'])} | {f(i) for i, r in enumerate(R) if tk(r)}; P_ = collections.defaultdict(list)
    for q in range(len(R)):
        if f(q) not in ok: P_[f(q)].append(q)
    return out, sorted(P_.values(), key=len, reverse=True), runouts()
dk_ = lambda r: (int(re.search(r'\d\d', r['tag'])[0]) if re.search(r'-\d\d', r['tag']) else round((92-r['pts'][0][2])/4), 'fwd' if r['pts'][0][1] > 0 else 'aft')
def runouts():
    """deck mains against the riser of their own system: a main that comes within 8 m of its riser and does not reach it -> (set, system, main, deck height, m, riser, two points)"""
    R = routes(); V, D = collections.defaultdict(list), collections.defaultdict(list); o = []
    for i, r in enumerate(R):
        k = (r['set'], r['sys'])
        if re.search(r'riser|^(BW|CL)-[RU]', r['tag']): V[k].append(i)
        elif re.match(r'(CHW|HHW|SP|HW|HWR|CW|VD|CD|CA|N2|O2|TW|SD|GD|IR|PW|IV|BD|main|CF)(-\d|$)', r['tag']): D[k+dk_(r)].append(i)
    from scipy.spatial import cKDTree
    for (st, sy, dk, bl), ix in sorted(D.items()):
        Q = np.concatenate([sample(R[i]['pts']) for i in ix]); T = cKDTree(Q); best = None
        for i in V[st, sy]:
            P = sample(R[i]['pts'], .1); d, j = T.query(P); k = int(d.argmin())
            if best is None or d[k] < best[0]: best = (float(d[k]), R[i]['tag'], P[k], Q[j[k]])
        o.append((st, sy, dk, bl, len(ix), *(best or (None, 'no riser', None, Q[0]))))
    return o
DECKM = r'(CHW|HHW|SP|HW|HWR|CW|VD|CD|CA|N2|O2|MA|MV|TW|SD|GD|IR|IV|PW)-\d\d(?!-)'
if __name__ == '__main__' and sys.argv[1:] == ['reverse']:
    o, pc, ro = reverse(); pickle.dump((o, pc, ro), open(os.path.join(tempfile.gettempdir(), 'audit_rev.pkl'), 'wb')); R = routes(); print(len(o), collections.Counter(q[0] for q in o)); print(len(pc)); [print('run', q[:5], q[5] and round(q[5], 2), q[6], q[8].round(1).tolist()) for q in ro if not q[5] or q[5] > .4]; [print('piece', len(v), R[v[0]]['set'], R[v[0]]['sys'], sorted({R[k]['tag'] for k in v})[:5], [round(a, 1) for a in R[v[0]]['pts'][0]], round(sum(math.dist(a, b) for k in v for a, b in zip(R[k]['pts'], R[k]['pts'][1:])))) for v in pc]
    for cl in ('open', 'mouth of a duct', 'hose, shower or nozzle', 'over or under a line of its system'):
        c = collections.defaultdict(list)
        for q in o:
            if q[0] == cl: r = R[q[1]]; c[r['set'], r['sys'], re.sub(r'\d+', '#', r['tag'])[:26]].append(q)
        print('##', cl); [print('  ', *k, len(v), R[v[0][1]]['tag'], [round(a, 1) for a in v[0][2]], v[0][3] and round(v[0][3], 2), v[0][4] is not None and R[v[0][4]]['tag'], v[0][5]) for k, v in sorted(c.items(), key=lambda t: -len(t[1]))[:45]]
if __name__ == '__main__' and sys.argv[1:] == ['forward']:
    o, bad = forward(); pickle.dump(list(o), open(os.path.join(tempfile.gettempdir(), 'audit_fwd.pkl'), 'wb')); print(len(o), bad); c = collections.defaultdict(collections.Counter)
    for r in o: c[r['_g'], r['connection'] if len(r['connection']) < 40 else r['connection'][:40]][r['state']] += 1
    for (g, k), v in sorted(c.items()): print(G[g][0], g, '|', k, dict(v))
if __name__ == '__main__' and sys.argv[1:] == ['places']:
    B, RM, W, bad = gather(); print(len(B), len(RM), len(W), bad); print(collections.Counter(re.sub(r'-.*', '', t) for t in B)); print(list(W.items())[:2]); print([(h[0], h[1], h[2], h[4], h[5]) for h in halls()])

# ================================================================ output
EHEAD = ['consequence', 'group', 'kind', 'set', 'system', 'tag', 'x', 'y', 'z', 'size m', 'm to the next line of its system', 'next line', 'place', 'note', 'set to act', 'in work by']
def tier(st, sy): return 1 if st == 'F' or re.search(r'argon|exhaust', sy) else 3 if st == 'T' or re.search(r'domestic|condensate|drain|soil|irrig|garden|compressed|medical|tested|filtered|hot water|product', sy) else 2
WORK = lambda st, sy, t: 'M agent' if st == 'M' and re.search(r'^(JSW|JH|JCB|HE )|sodium|helium', t+' '+sy) else 'P/F agent' if re.search(r'^(LH|LO|GO|GH|LF|FW-22|SW-15|SP-22)', t) else ''
# things that a line may end at although no list gives them a body; read from the drawing code. (tag, test of the point, what stands there)
IN_TANK = lambda p: abs(p[0]) < 57.5 and -386.5 < p[1] < -305.9 and 34. < p[2] < 57.5
KNOWN = [(r'(SW-|JSW-|SU-15|FW-|JSW )', IN_TANK, 'in the water of the shield tank'), (r'GO-32 to OT', lambda p: p[1] > -287, 'inlet of the oxygen tank'), (r'JCW [SP]', lambda p: p[2] < -33, 'cooler of a wheel bay'), (r'JCW J', lambda p: True, 'row of the units of the jump hall'), (r'JHE', lambda p: p[1] > -232, 'coil of the jump ring'), (r'EVA', lambda p: True, 'wheel housings'),
         (r'N2-(23|32)-', lambda p: True, 'nitrogen bottles or duct of the bars'), (r'(LF|OF|HG|OG)-24', lambda p: p[1] > 299, 'evaporator outside, EVF-24'), (r'(LF|OF)-32.* fill|SW-15 fill', lambda p: abs(p[0]) > 80 or p[2] < -60, 'filling point in the hull'), (r'AR-', lambda p: p[1] in (-306., -379.6), 'argon bottles'), (r'AR-|GCO|CCO|HAU', lambda p: True, 'wall of the generator cell; the pipe in the cell is in the machine list'),
         (r'(CHW|R) corridor', lambda p: True, 'fan coil of a corridor'), (r'SU-(15|35).*(drain|suction)', lambda p: True, 'pit or gully of the hall'), (r'SU-32', lambda p: p[2] < -35, 'pit of the hall'), (r'JSW [SP]', lambda p: p[2] < -20, 'exchanger JHX-29, gap in the machine list'), (r'CHW NAC', lambda p: True, 'pumps NCHP-32, gap in the machine list'), (r'LH-32-. manifold', lambda p: True, 'closed end of a manifold')]
known = lambda t, p: next((w for rx, f, w in KNOWN if re.match(rx, t) and f(p)), '')
def ends_table(o, pc, ro):
    R = routes(); T = []; add = lambda *a: T.append(dict(zip(EHEAD, a, strict=True))); r1 = lambda v: '' if v is None else round(float(v), 2); isl = {k for v in pc for k in v}; f2 = lambda q: [round(float(v), 2) for v in q]; near_r = set()
    for st, sy, dk, bl, n, d, t, a, b in ro:
        if d is not None and .5 < d <= 8: near_r.add((st, sy, dk, bl)); add(tier(st, sy), 'Deck mains stop in the corridor, the riser stands in its room', 'main not joined to its riser', st, sy, f'main of deck {dk} {bl}', *f2(b), '', r1(d), t, f'deck {dk}', f'{n} routes hang on this joint', st, '')
        elif d is not None and d > 8 and sy == 'condensate' and bl == 'aft': add(3, 'Systems without a riser', 'main without a riser', st, sy, f'main of deck {dk} aft', *f2(b), '', '', '', f'deck {dk}', 'the only condensate riser is forward; the drain sheets say it goes to the tank of VS-06', st, '')
    for v in pc:
        L = sum(math.dist(a, b) for k in v for a, b in zip(R[k]['pts'], R[k]['pts'][1:])); r = R[v[0]]; tags = sorted({R[k]['tag'] for k in v}); p0 = r['pts'][0]
        if L < 3 or r['sys'] in ('speaker loop B', 'data ladder') or any(known(R[k]['tag'], q) for k in v for q in (R[k]['pts'][0], R[k]['pts'][-1])) and len(v) < 6 or L < 10 and len(v) < 3 and re.match(DECKM, r['tag']) or any((R[k]['set'], R[k]['sys'], *dk_(R[k])) in near_r for k in v) or r['sys'] == 'condensate' and p0[1] < 0: continue
        add(tier(r['set'], r['sys']), 'Pieces that hang on nothing', 'piece without a source', r['set'], r['sys'], ', '.join(tags[:4])+(' ...' if len(tags) > 4 else ''), *f2(p0), r['size'], '', '', '', f'{len(v)} routes, {L:.0f} m', r['set'], WORK(r['set'], r['sys'], tags[0]))
    for cl, i, p, d, w, nt in o:
        r = R[i]; t = r['tag']; st, sy = r['set'], r['sys']
        if cl == 'open' and sy == 'data ladder' or cl[:6] == 'beside' and sy == 'supply air' and t.endswith('-S'): continue      # an enclosure on fibre hangs on the ladder; the sheets draw these branches up to the main (looked at)
        if cl == 'open' and known(t, p): add(3, 'Ends at a thing that no list places', 'end at a thing without a place', st, sy, t, *f2(p), r['size'], r1(d), '' if w is None else R[w]['tag'], known(t, p), '', st, WORK(st, sy, t))
        elif cl == 'open': add(tier(st, sy), 'Open ends', 'open end', st, sy, t, *f2(p), r['size'], r1(d), '' if w is None else R[w]['tag'], nt, '', st, WORK(st, sy, t))
        elif cl == 'beside a line of its system': add(3, 'Ends that stop short of their main by less than 1.2 m', 'short by a little', st, sy, t, *f2(p), r['size'], r1(d), R[w]['tag'], '', '', st, '')
    return sorted(T, key=lambda r: (r['consequence'], r['group'], r['set'], r['system'], r['tag']))
def write(name, head, T):
    os.makedirs(OUT, exist_ok=True)
    with open(f'{OUT}/{name}.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, head, extrasaction='ignore'); w.writeheader(); w.writerows(T)
if __name__ == '__main__' and not sys.argv[1:]:
    o, bad = forward(); assert not bad, bad; write('audit_machines', HEAD, sorted(o, key=lambda r: (r['consequence'], r['group'], str(r['tag']), r['connection']))); print(len(o), 'connections of', len({(r['tag'], r['place']) for r in o}), 'machines, boards, doors and rooms')
    c = collections.defaultdict(collections.Counter)
    for r in o: c[r['consequence'], r['group'], r['set to act']][r['state']] += 1
    S_ = ['at the machine', 'in the room', 'in the hall, machine has no place', 'gap', 'list only', 'nowhere']; [print(k[0], k[1], '|', k[2], '|', *[f'{s} {v[s]}' for s in S_ if v[s]]) for k, v in sorted(c.items())]; print('all', *[f'{s} {sum(v[s] for v in c.values())}' for s in S_])
    e, pc, ro = reverse(); T = ends_table(e, pc, ro); write('audit_ends', EHEAD, T); print(len(e), 'ends of', len(routes()), 'routes;', dict(collections.Counter(q[0] for q in e))); c = collections.Counter((r['consequence'], r['kind'], r['set'], r['system'], r['in work by']) for r in T); [print(*k, v) for k, v in sorted(c.items())]
