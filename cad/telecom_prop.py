"""Telecom of the halls V08 to V13: propellant halls, oxygen rooms, shield tank tunnel, cistern. Horns, emergency telephones, cameras, radio antennas and repeaters of the gas alarm, each at a free place of wall, post or walkway edge, clear of doors, lamps and the devices of the fire set.
Floors and shadows come from elec_prop.py (the cut through the collision model 2 m over the floor)."""
import os, math, pickle, hashlib, collections, numpy as np, shapely, arch_routes as RT, elec_prop as Q, arch_fuel as FU, halls as HL; from types import SimpleNamespace as N; from shapely.geometry import Point; from shapely.ops import unary_union
PR, OX, SH, CI = Q.PR, Q.OX, Q.SH, Q.CI
# hall: name, areas of elec_prop with the side to draw them, voice noise dBA, watts and dB at 1 W 1 m of a horn, height of the horns, kind of the equipment
H = {'PRS': ('Propellant hall, starboard', (('PRF', 1), ('PRL', 1), ('PRU', 1)), 70., 15., 107., 4.5, 'Class I, Division 1, Group B'), 'PRP': ('Propellant hall, port', (('PRF', -1), ('PRV', 1), ('PRU', -1)), 70., 15., 107., 4.5, 'Class I, Division 1, Group B'),
     'OXU': ('Oxygen room, upper', (('OUF', 1), ('OUG', 1)), 70., 15., 107., 4.5, 'stainless steel, clean for oxygen'), 'OXL': ('Oxygen room, lower', (('OLF', 1),), 70., 15., 107., 4.5, 'stainless steel, clean for oxygen'),
     'SHD': ('Shield tank tunnel', (('SHT', 1), ('SHM', 1)), 55., 4., 95., 2.4, 'IP67'), 'CST': ('Cistern', (('CIS', 1),), 65., 15., 107., 4.5, 'IP67, power only with a permit')}
NEAR = ('JMP', 'ENS', 'ENP', 'RCF')      # halls with a layout in a file of their own
OVER, LINE, SEE, WALK, SOUND = 15., 3., 45., 40., 107.       # dB over the noise, dB for the line, m a camera sees a person, m to an emergency telephone in a straight line
SITE = {'PRS': 'ZC-PRS', 'PRP': 'ZC-PRP', 'OXU': 'ZC-OXY', 'OXL': 'ZC-OXY', 'SHD': 'ZC-SHT', 'CST': 'ZC-CIS'}
ENC = {'ZC-PRS': ('Heat exchanger hall starboard, at the door of the propellant hall', (66., HL.HEAT['fore'][1]-.35), 0), 'ZC-PRP': ('Heat exchanger hall port, at the door of the propellant hall', (-66., HL.HEAT['fore'][1]-.35), 0), 'ZC-OXY': ('Reactor hall, forward wall', (15., HL.HALL['y1']-.35), 0), 'ZC-SHT': ('Upper engine plant, at the door of the tunnel', (SH['x']+4., SH['y0']-.5), 32), 'ZC-CIS': ('Lower engine plant, at a door of the cistern', (CI['ways'][0]+4., CI['y0']-.5), -48)}
def fire(h, z):
    """places of the fire set in a hall at one height"""
    import fire_prop as FP; D = FP.places()[{'PRS': 'PRP', 'PRP': 'PRP'}.get(h, h)]; k = {'PRS': 1, 'PRP': -1}.get(h, 0); return [(p[0], p[1], t) for t in ('ST', 'MS', 'IR', 'GO', 'AS') for p in D.get(t, []) if z-.5 < p[2] < z+8 and p[0]*k >= 0]
def lay(h, a, k):
    """devices of one area. Greedy: each new one goes where it helps most points of the free floor"""
    hh, z, nm, dk = Q.AREA[a][:4]; g = Q.ground(a); g = g.difference(unary_union([q.buffer(.05) for q in shapely.ops.polygonize(unary_union(Q.block(a))) if q.area < 30.])) if h == 'CST' else g; g = unary_union([q for q in getattr(g, 'geoms', [g]) if q.area > 3.]).difference(unary_union([RT.shape(q).buffer(.05) for _, q in Q.refs(z)])); st = 2. if g.area > 250 else 1.; x0, y0, x1, y1 = g.bounds; P = np.array([(x, y) for x in np.arange(x0+st/2, x1, st) for y in np.arange(y0+st/2, y1, st) if g.contains(Point(x, y))]); R = Q.block(a); R is None or shapely.prepare(R)
    _, _, noise, W, S1, up, _ = H[h]; need = max(65., noise+OVER)+LINE; m_ = -1 if a == 'PRV' else k; keep = unary_union([Point(d[0]*(-1 if a == 'PRV' else 1), d[1]).buffer(.95+1.62) for d in Q.doors_at(z)]+[Point(d[0], d[1]).buffer(.95+1.62) for d in Q.doors_at(z)]+[Point(q['p'][0]+q['n'][0]*.5, q['p'][1]+q['n'][1]*.5).buffer(1.) for _, q in Q.refs(z)]+[Point(x, y).buffer(.8) for x, y, t in Q.exits(a) if t == 'stair']+[Point(l[0], l[1]).buffer(.45) for l in Q.lamps()[a].lamps]+[Point(k*x, y).buffer(.6) for x, y, t in fire(h, z)]+[Point(s[0], s[1]).buffer(.5) for s in Q.lamps()[a].signs[0]])
    if h[:2] == 'PR' and z == Q.F0: keep = keep.union(FU.d1(z).buffer(.3))
    if h == 'CST': C = [(x, y+q*(w+.12)) for x, y, w in Q.cist_cols() for q in (1, -1)]
    else:
        C = []
        for q in getattr(g, 'geoms', [g]):
            e = q.buffer(-.15); [C.extend(tuple(r.interpolate(t).coords[0]) for t in np.arange(.4, r.length, 1.2)) for p in getattr(e, 'geoms', [e]) if not p.is_empty for r in (p.exterior, *p.interiors) if r.length > 2]
    C = np.array([c for c in C if not keep.contains(Point(c))]); d = np.sqrt(((C[:, None]-P[None])**2).sum(2)); see = np.zeros(d.shape, bool); i_, j_ = np.nonzero(d < 60.); see[i_, j_] = Q.clear(R, C[i_], P[j_]); used = np.zeros(len(C), bool); out = []
    def take(i, kd, zz): used[np.hypot(*(C-C[i]).T) < 1.] = True; out.append((kd, round(float(k*C[i][0]), 2), round(float(C[i][1]), 2), z+zz))
    L = np.where(see, 10**((S1+10*math.log10(W)-4+10*np.log10(1/(d**2+(up-1.5)**2)))/10), 0.); E = np.full(len(P), 1e-9); goal = 10**(need/10)      # horns: only where one looks at the other
    while E.min() < goal: gain = (np.minimum(E+L, goal*1.02)-np.minimum(E, goal*1.02)).sum(1); gain[used] = -1; i = int(gain.argmax()); assert gain[i] > 1e-6, (h, a, 'horns'); E = E+L[i]; take(i, 'sp', up)
    lv = 10*math.log10(E.min()); T = [e for e in Q.exits(a) if e[2][0] != 'R']; ok = np.zeros(len(P), bool)                                                       # telephones: one at each door and stair, then nobody further than WALK from one
    for x, y, t in T: dd = np.hypot(*(C-(x, y)).T)+99*used; i = int(dd.argmin()); take(i, 'etel', 1.4); ok |= d[i] < WALK
    while not ok.all(): gain = (~ok & (d < WALK)).sum(1); gain[used] = -1; i = int(gain.argmax()); take(i, 'etel', 1.4); ok |= d[i] < WALK
    s_ = np.zeros(len(P), bool); v = see & (d < SEE)
    while s_.mean() < .95: gain = (v & ~s_).sum(1); gain[used] = -1; i = int(gain.argmax()); take(i, 'cam', min(up+.6, 5.)); s_ |= v[i]
    r = np.zeros(len(P), bool)
    while r.mean() < .7: gain = (see & ~r).sum(1); gain[used] = -1; i = int(gain.argmax()); take(i, 'ant', up); r |= see[i]
    dm = np.min([np.hypot(P[:, 0]-k*o[1], P[:, 1]-o[2]) for o in out if o[0] == 'ant'], axis=0).max(); db = 20-(20*math.log10(dm)+20*math.log10(450)-27.55)-25-15                 # dBm: 0.1 W radiated, 450 MHz, 25 dB behind a tank, 15 dB for the body
    for x, y, t in T: dd = np.hypot(*(C-(x, y)).T)+99*used; i = int(dd.argmin()); take(i, 'rep', 2.6)
    return N(dev=out, level=lv, need=need, seen=float(s_.mean()), radio=db, area=float(g.area), h=h, a=a, k=k, z=z, name=nm, deck=dk)
OUT = [('PRS', PR['way_x']-3.6, HL.HEAT['fore'][1]-.35, 0.), ('PRP', -PR['way_x']+3.6, HL.HEAT['fore'][1]-.35, 0.), *[(h, k*(OX['hx']+1.5), OX['way_y']+2.2, z) for h, z in (('OXU', OX['walk']), ('OXL', OX['low'][0])) for k in (1, -1)]]      # repeaters outside a door: seen before it is opened
_L = {}
def layout():
    """{(hall, area): devices and results}"""
    if _L: return _L
    s = hashlib.sha1(open(__file__, 'rb').read().split(b'# ==== end of the layout')[0]); s.update(open(f'{Q.HERE}/fire_prop.py', 'rb').read()); s.update(Q.key().encode()); f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'telecom_prop_{s.hexdigest()[:12]}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    for h, v in H.items():
        for a, k in v[1] if h not in NEAR else (): _L[h, a] = lay(h, a, k)
    pickle.dump(dict(_L), open(f, 'wb')); return _L
# ==== end of the layout
def everything():
    """layout() of these halls and of the jump drive and energy halls, telecom_jump.py"""
    import telecom_jump as TJ, telecom_cells as TC; H.update(TJ.H); SITE.update(TJ.SITE); ENC2.update(TJ.ENC); a = layout(); H.update(TC.H); SITE.update(TC.SITE); return {**a, **TJ.layout(), **TC.everything()}
ENC2 = {}
def near_dk(z): from sheet import DK; return min(DK, key=lambda k: abs(k-z))
def fibre_m(site, p):
    """m of cable from the enclosure along the walls"""
    e = {**ENC2, **ENC}[site]; x, y = e[1]; return abs(p[0]-x)+abs(p[1]-y)+abs(p[2]-e[2])+18.
def ways():
    """conduits from the aft riser on deck 23 to the propellant halls and oxygen rooms, sides A and B: fibre, speaker loops and telephone lines, beside those of set E: [(system, tag, points, w, h)]"""
    o = []; E = HL.HEAT; Y = HL.HALL['y1']; D = .06
    for i, s, z in ((2, 'A', 3.30), (3, 'B', 3.20)):
        for h, q, x in (('S', 1, 8.45), ('P', -1, -7.55)):
            yw = Y-.58-.16*i; yo = Y-1.26; xr = HL.HALL['hx']-.40-.16*i; yd = E['way_y'][1]+2.3+.16*i; xh = E['x0']+.40+.16*i; yh = E['fore'][1]-.40-.16*i; xp = PR['way_x']+3.2+.3*i; zh = 5.2
            o.append(('data cables', f'CF-PR{h}-{s}', [(x, -270.5, z), (x, yw, z), (q*xr, yw, z), (q*xr, yd, z), (q*xh, yd, z), (q*xh, yd, zh), (q*xh, yh, zh), (q*xp, yh, zh), (q*xp, PR['y0']+.35, zh)], D, D)); o.append(('data cables', f'CF-PR{h}-{s}/riser', [(q*xp, PR['y0']+.35, 30.), (q*xp, PR['y0']+.35, Q.F0+2.6)], D, D))
            xo = q*(12.+.3*i); k = 'U' if h == 'S' else 'L'; zo, ze = (20., OX['walk']+2.9) if k == 'U' else (-6.5, OX['low'][0]+2.6); o.append(('data cables', f'CF-OX{k}-{s}', [(xo, yw, z), (xo, yo, z), (xo, yo, zo), (xo, OX['y0']+.35, zo), (xo, OX['y0']+.35, ze)], D, D))
    return o
PRE = dict(sp='SP', etel='ET', cam='CAM', ant='RA', rep='GR', ap='AP', data='DO')
def devices():
    """[(kind, tag, hall, x, y, z, area)] with one number series for each hall"""
    o = []; c = collections.Counter()
    for (h, a), q in everything().items():
        for kd, x, y, z in q.dev: c[h, kd] += 1; o.append((kd, f'{PRE[kd]}-{h}-{c[h, kd]}', h, x, y, z, a))
    for h, x, y, z in OUT: c[h, 'rep'] += 1; o.append(('rep', f'GR-{h}-{c[h, "rep"]}', h, x, y, z+2.6, None))
    return o
def sites(S, P):
    """the five enclosures, all outside the halls"""
    for t, (nm, pt, z) in ENC.items(): S.append(P(tag=t, kind='HALL', room=None, z=z, pt=pt, code='23S', part='aft', name=nm, prop=True, n=0))
def add(M, P):
    """horns, telephones, cameras, antennas and repeaters into the device list. They stay off the deck plans: T-194 to T-196 show them"""
    import telecom_cells as TC; n = collections.Counter()
    for kd, t, h, x, y, z, a in devices():
        q = dict(kind=kd, z=near_dk(z-2.), room=None, p=(x, y), hold=True, m=(0., -1.), tag=t, zp=z)
        if kd == 'sp': n[h] += 1; W = TC.watt(x, y) if h == 'RCF' else H[h][3]; q.update(net='pa', w=W, side='AB'[n[h] % 2], level=min(v.level for (g, _), v in everything().items() if g == h), need=next(v.need for (g, _), v in everything().items() if g == h)-LINE, zone=H[h][0], horn=h)
        elif kd == 'etel': q.update(net='fire', hall='prop')
        else: q.update(net={'ap': 'ship', 'data': 'control'}.get(kd, 'safety'), hall='prop', ports=1, site=SITE[h], L=0., fibre=round(fibre_m(SITE[h], (x, y, z)), 1), own=h in NEAR)      # own: power from the circuits JMP-, ENS-, ENP-, RCH- of set E, not over the network cable
        M['dev'].append(P(**q))
    for h in H: v = [q for (g, _), q in everything().items() if g == h]; M['horn'][h] = (n[h], min(q.level for q in v), v[0].need, H[h][3])
def files(write_csv):
    write_csv('T_prop_conduits', ['conduit', 'hall', 'size', 'fibre', 'speaker loops', 'telephone lines', 'fire loop', '24 V pair', 'cables mm2', 'fill %'], [[t, H[h][0], '2 in. rigid steel', *n.values(), round(a), round(100*f)] for t, h, n, a, f in conduits()])
    write_csv('T_prop_devices', ['tag', 'kind', 'hall', 'made for', 'x', 'y', 'z', 'fibre m'], [[t, dict(sp='horn speaker', etel='emergency telephone', cam='camera', ant='radio antenna', rep='gas alarm repeater', ap='wireless access point', data='outlet of the ship control network')[kd], H[h][0], H[h][6], x, y, round(z, 2), round(fibre_m(SITE[h], (x, y, z))) if kd not in ('sp', 'etel') else ''] for kd, t, h, x, y, z, a in devices()]); write_csv('T_prop_check', ['hall', 'area', 'deck', 'free floor m2', 'horns', 'sound at the worst point dBA', 'needed dBA', 'telephones', 'cameras', 'floor that a camera sees %', 'antennas', 'radio at the worst point dBm'], [[H[h][0], q.name, q.deck, round(q.area), sum(d[0] == 'sp' for d in q.dev), round(q.level, 1), q.need, sum(d[0] == 'etel' for d in q.dev), sum(d[0] == 'cam' for d in q.dev), round(100*q.seen, 1), sum(d[0] == 'ant' for d in q.dev), round(q.radio)] for (h, a), q in everything().items()])
def points():
    """points for the controls set"""
    return [[t, 'Gas alarm repeater: healthy', 'network', '', H[h][0]+': shows the level and the words of '+('GA-06-1' if h[:2] == 'PR' else 'GA-06-2' if h not in NEAR else 'the oxygen detectors of set F' if h != 'RCF' else 'the panels GR and IL-NA of the four cells')] for kd, t, h, *_ in devices() if kd == 'rep']+[[f'RR-{t[3:]}', 'Radio repeater: fault', 'BI', '', nm] for t, (nm, *_) in ENC.items()]
# ---- what lies in the conduits of ways(), with the fire loops of set F
CID, FILL_ = 52.5, .40                                 # inside of a 2 in. rigid conduit, mm; NEC fill for three cables and more
CAB = dict(fibre=('Fibre to the enclosure', 10.), sp=('Speaker loop 2 x 2.5', 10.), tel=('Telephone line', 7.), loop=('Fire loop 2 x 2.5, screened', 10.), v24=('24 V for detectors 2 x 4', 11.))
LOOP_MAX = 200                                         # addresses on one loop, as in set F
def fire_loop(h, i=1):
    """(addresses on the loop that serves this hall, oxygen detectors) from the list of set F"""
    import csv; R = list(csv.DictReader(open(f'{Q.HERE}/schedules/F_devices.csv'))); m = [r for r in R if r['address'].startswith(f'FA-{h}-{i}-')]; return len(m), sum(r['kind'] == 'GO' for r in m)
def loops(h):
    """fire loops with an address in this hall. The two loops of the propellant halls serve both of them"""
    if h[:2] != 'PR': return 1
    import csv; q = 1 if h == 'PRS' else -1; return len({r['address'].rsplit('-', 1)[0] for r in csv.DictReader(open(f'{Q.HERE}/schedules/F_devices.csv')) if r['address'].startswith('FA-PRP-') and float(r['x'] or 0)*q > 0})
def conduits():
    """[(tag, hall, cables, area mm2, fill)]: loop out on side A, back on side B"""
    o = []; T = collections.Counter(d[2] for d in devices() if d[0] == 'etel')
    for h in ('PRS', 'PRP', 'OXU', 'OXL'):
        for i, s in enumerate('AB'):
            n = dict(fibre=1, sp=2 if h == 'PRP' and s == 'B' else 1, tel=(T[h]+1-i)//2, loop=loops(h), v24=1); a = sum(k*math.pi/4*CAB[c][1]**2 for c, k in n.items()); o.append((f'CF-{h}-{s}', h, n, a, a/(math.pi/4*CID**2)))
    return o
def checks(ok):
    import telecom_cells as TC; TC.checks(ok)
    for t, h, n, a, f in conduits(): ok(f <= FILL_, f'{t}: conduit {100*f:.0f} % full')
    for h in ('OXU', 'OXL'): n, g = fire_loop(h); ok(n <= LOOP_MAX/(1+Q.B.SPARE), f'{h}: {n} addresses on the fire loop'); ok(g >= 27, f'{h}: {g} oxygen detectors in the list of set F')
    for (h, a), q in everything().items(): ok(q.level >= q.need, f'{h} {a}: sound {q.level:.1f}'); ok(q.seen >= .95, f'{h} {a}: cameras'); ok(q.radio >= -95, f'{h} {a}: radio {q.radio:.0f}')
    for kd, t, h, x, y, z, a in devices(): ok(h[:2] != 'PR' or z < Q.ZTOP, f'{t} in the roof zone'); a and h not in NEAR and ok(all(math.dist((x, y), d[:2]) >= .95+1.61 for d in Q.doors_at(Q.AREA[a][1])), f'{t} beside a door')
if __name__ == '__main__':
    print(collections.Counter((h, kd) for kd, t, h, *_ in devices()))
    for k, q in everything().items(): print(k, f'level {q.level:.1f}/{q.need} seen {q.seen:.3f} radio {q.radio:.0f}', dict(collections.Counter(d[0] for d in q.dev)))
    print({h: round(max(fibre_m(SITE[h], d[3:6]) for d in devices() if d[2] == h)) for h in H}); b = []; checks(lambda c, m: c or b.append(m)); print('bad', b)
