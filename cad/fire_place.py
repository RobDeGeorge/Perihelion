"""Water sprays and wet smoke filters of the big halls: where valves, boosters and compressors stand, the pipe of each tank zone of the propellant halls, the nozzles, water and drain of the wet filters.
places() gives schedules/F_places.csv, which the audit and the other sets read; runs() the pipes; sheet F-236."""
import functools, math
from types import SimpleNamespace as N
from plumb_kit import check
import fire_calc as FC, fire_jump as FJ, fire_prop as FP, fire_engine as FE
IDN, OD = FP.IDN, FP.OD
# ------------------------------------------------ tank zones of the propellant halls: one deluge valve for the legs of a tank and its pump
DY = (4.2, 4.2, 3.2)          # m from the middle of the tank to the tee in the main, to the bow
def zone(i):
    """starboard, tank i = 0, 1, 2: (feed, ring): tee in the main FW-15-S, down to the valve at hand height, up again, over the pump, ring on the legs"""
    x, y, r, t = FP.PR['tanks'][i]; F = FP.PR['floor']; rr = .62*r; zr = -t-r/2*math.sqrt(1-.62**2)-.55-.75; ya = y+DY[i]; zv = F+1.3
    feed = [(46., ya, -26.5), (46., ya, zv-.5), (46.9, ya, zv-.5), (46.9, ya, zr), (48.9, ya, zr), (48.9, y, zr), (x-rr, y, zr)]
    ring = [(x+rr*math.cos(2*math.pi*k/24+math.pi), y+rr*math.sin(2*math.pi*k/24+math.pi), zr) for k in range(25)]; return feed, ring, (46., ya, zv)
def clear(i):
    """m between the ring pipe DN 80 and the shell of the tank with its dished bottom r/2 deep"""
    x, y, r, t = FP.PR['tanks'][i]; p = zone(i)[1][0]; d = math.hypot(p[0]-x, p[1]-y)
    return min(math.hypot(r*math.cos(u)-d, -t-r/2*math.sin(u)-p[2]) for u in [math.pi/2*k/2000 for k in range(2001)])-.0445
def zones():
    o = []
    for k, S in ((1, 'S'), (-1, 'P')):
        for i in range(1):          # the legs of the smaller tanks and all pumps stand within 6.6 m of liquid hydrogen: no water there, fire_water.py
            a, b, v = zone(i); n = i+1+3*(k < 0); q = lambda P: [(k*x, y, z) for x, y, z in P]; o += [(f'FW-32-{S} zone DV-32-{n}', q(a), 100), (f'FW-32-{S} ring DV-32-{n}', q(b), 80)]
    return o
# ------------------------------------------------ nozzles
STEP, KN = 3., (17., 24., 28., 35., 43., 50., 62., 80., 115.)          # m between two nozzles at most; K of nozzles that makers sell, L/min at 1 bar
def along(P, step=STEP, ends=True):
    from shapely.geometry import LineString
    seg = [math.dist(a, b) for a, b in zip(P, P[1:])]; L = sum(seg); n = max(1, math.ceil(L/step)); o = []; closed = math.dist(P[0], P[-1]) < .01
    for k in range(n if closed else n+1):
        s = L*k/n
        for (a, b), l in zip(zip(P, P[1:]), seg):
            if s <= l+1e-9: o.append(tuple(a[j]+(b[j]-a[j])*s/max(l, 1e-9) for j in range(3))); break
            s -= l
    return o
@functools.lru_cache(None)
def spray():
    """[N(tag, what, L/min, nozzles [(x, y, z, direction)])] of one valve each"""
    J = {}; [J.setdefault(t, []).append(p) for t, p, d in FJ.pipes()]; u = FE.calc(); e, up = u.eng, u.up; c = FP.calc(); o = []; dn = (0, 0, -1)
    def add(tag, what, q, L): o.append(N(tag=tag, what=what, q=q, at=L, one=q/len(L), k=next((k for k in KN if k*math.sqrt(FE.NEED) >= q/len(L)), None)))
    for k, S, n in ((1, 'S', 1), (-1, 'P', 2)):
        ax, az = k*FJ.EN['axis'][0], FJ.EN['axis'][1]; R = [(*p, ((ax-p[0])/11., 0, (az-p[2])/11.)) for p in along(J[f'FW-30-{S} ring'][0])];
        add(f'DV-30-{n}', 'thruster', e.q1, R)
    T = [(*p, ((k*23.-p[0])/6.6, (-405.-p[1])/6.6, 0)) for k, S in ((1, 'S'), (-1, 'P')) for p in along(J[f'FW-15-{S} tank ring'][-1])]; add('DV-15-1', 'legs of both ball tanks', up.q1, T)
    add('DV-15-2', 'pump, upper plant', up.q2, [(*p, dn) for p in along([(0., -399., 43.), (0., -415., 43.)], 1.)])
    for n, P in ((1, J['FW-35 main'][0]), (2, J['FW-35 main'][1])): add(f'DV-35-{n}', 'pump, lower plant', u.low.q2/2 if hasattr(u, 'low') else up.q2/2, [(*p, dn) for p in along([(P[-1][0], -399., P[-1][2]), P[-1]], 2.)])
    for t, P, d in zones():
        n = t[-1]; _, _, r_, t_ = FP.PR['tanks'][(int(n)-1) % 3]; ql = 2*round(r_*.55)*4*.5*(abs(FP.PR['floor'])-t_-.9)*FP.Q_LEG          # legs as in F-221, for this tank
        if 'ring' in t: x0, y0 = sum(p[0] for p in P[:-1])/24, sum(p[1] for p in P[:-1])/24; r = math.dist(P[0][:2], (x0, y0)); add(f'DV-32-{n}', 'legs of the tank', ql, [(*p, (0, 0, -1)) for p in along(P, 1.5)])
    import fire_water as FWA          # the rule: nozzles too near to sodium or liquid hydrogen go, the others keep their water
    def leg(s, p):
        """does the leg this nozzle wets stand 6.6 m from liquid hydrogen as well"""
        if s.tag[:5] != 'DV-32': return True
        n = int(s.tag[-1]); x, y, r, t = FP.PR['tanks'][(n-1) % 3]; x = x if n < 4 else -x; a = math.atan2(p[1]-y, p[0]-x); q = (x+(r-.2)*math.cos(a), y+(r-.2)*math.sin(a)); return min(FWA.near((*q, z))[0] for z in (FP.PR['floor']+.5, FP.PR['floor']+4.5, -t-1.5))-.62 >= FWA.DRY
    for s in o: n = len(s.at); s.at = [p for p in s.at if FWA.near(p[:3])[0] >= FWA.DRY and leg(s, p)]; s.n0 = n; s.q = s.one*len(s.at)
    check(all(s.at for s in o), 'Water sprays: every valve still has nozzles after the rule of 6.6 m to sodium and liquid hydrogen', ', '.join(f'{s.tag} {len(s.at)} of {s.n0}' for s in o)); check(all(abs(len(s.at)/s.n0-FP.WET_LEGS) < .03 for s in o if s.tag[:5] == 'DV-32'), 'Water sprays: part of the leg spray that stays, as on F-221', f'{FP.WET_LEGS:.2f}')
    check(all(s.k for s in o), 'Water sprays: a nozzle on the market gives the water at 3.5 bar', f"K up to {max((s.k or 999) for s in o):.0f}, {sum(len(s.at) for s in o)} nozzles"); return o
# ------------------------------------------------ wet filters
FLOOR = dict(HLD=4., ENH=-28., VEH=-24., FAB=4., FST=-24., CST=-24., SPB=-12., NAC=-36., TNK=4., PLU=32., PLL=-48., HEH=-24.); NAMES = dict(HLD='Main cargo hold', ENH='Engine halls', VEH='Vehicle hold', FAB='Fabrication hall', FST='Fore stores', CST='Cold store', SPB='Spine cargo bays', NAC='Nacelle drives', TNK='Tank galleries', PLU='Upper engine plant', PLL='Lower engine plant', HEH='Heat exchanger halls'); FAN = dict(SPB='SXF-26-SPB', NAC='SXF-32-NAC', TNK='SXF-22-TNK', PLU='SXF-15-PLT', PLL='SXF-15-PLT')
WAY = dict(SPB=[[(2.05, -169.0, 10.0), (2.05, -169.0, 9.2), (2.2, -169.0, 9.2), (2.2, -168.4, 9.2)], [(21.5, 127.0, 9.0), (21.5, 127.0, 9.2), (5.4, 127.0, 9.2), (5.4, 126.4, 9.2)]],
           NAC=[[(146.2, -385.6, -3.6), (146.2, -385.6, -1.0), (159.0, -385.6, -1.0), (159.0, -424.4, -1.0)], [(152.6, -158.2, -3.6), (152.6, -158.2, -1.0), (159.0, -158.2, -1.0), (159.0, -156.6, -1.0)]],
           TNK=[[(46.2, 177.97, 23.3), (46.2, 177.97, 16.7), (52.4, 177.97, 16.7)], [(46.2, 186.99, 23.3), (46.2, 186.99, 16.7), (52.4, 186.99, 16.7)]],
           PLU=[[(10.5, -386.5, 36.), (10.5, -389.2, 36.), (14., -389.2, 36.), (14., -389.2, 50.5), (14., -422.4, 50.5)]], PLL=[[(10.5, -390.4, -26.6), (10.5, -390.4, -33.5), (14., -390.4, -33.5), (14., -422.4, -33.5)]])
NEW = dict(HLD=23, ENH=23, VEH=29, FAB=23, FST=29, CST=29, HEH=23)          # halls whose fans got a place in set M, M-266, with the deck in the tag of the fan; ways of the water from fire_refuge.py
SRC = dict(SPB='fire main of the bays', NAC='FW-32-E main', TNK='FM-23, side of the fabrication hall', PLU='FW-30 main', PLL='FW-30 main')
T_OUT, H_EV, L_G, FACE = 60., 2400., 1.0, 3.          # degC of the smoke behind the filter; kJ/kg; L of water sprayed on a m3 of smoke, in a loop; m/s through the filter
@functools.lru_cache(None)
def wet():
    """[N]: one filter at each smoke fan whose place set M gives. Smoke as in set M: plume to 4 m over the floor"""
    o = []
    for k in [*WAY, *NEW]:
        qc = 500. if k == 'TNK' else 3500.; m = .071*qc**(1/3)*4**(5/3)+.0018*qc; T = 24+qc/m; v = m*(273+T)/353./2; ev = qc/2*(T-T_OUT)/(T-24)/H_EV if T > T_OUT else 0.; bl = .3*ev+.2
        o.append(N(k=k, qc=qc, m=m/2, T=T, v=v, ev=ev, bl=bl, q=ev+bl, loop=v*L_G, area=v/FACE, kw=v*L_G/1000*250/.6*1.2, vol=(ev+bl)*5.4, tank=(ev+bl)*120/1000))
    check(max(w.q for w in o)/1000/(math.pi/4*(IDN[40]/1000)**2) <= 3., 'Wet smoke filters: speed in the water pipe DN 40, m/s at most 3', round(max(w.q for w in o)/1000/(math.pi/4*(IDN[40]/1000)**2), 1)); return o
def filters():
    """[(fan pair, letter of the fan, way of the water, end of the drain)]"""
    o = []
    for k, L in WAY.items():
        for n, sx in enumerate((1, -1)):
            for j, P in enumerate(L):
                pair = f'{FAN[k]}{1 if k == "PLU" else 2}' if k[:2] == 'PL' else f'{FAN[k]}{n+1}'; f = 'AB'[n] if k[:2] == 'PL' else 'AB'[j]; Q = [(sx*x, y, z) for x, y, z in P]; e = Q[-1]; o.append((k, pair, f, Q, [(e[0], e[1], e[2]-1.2), (e[0], e[1], FLOOR[k]+.15)]))
    import json, os; W = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/schedules/F_refuge_ways.json'))
    for t, k, c in __import__('fire_refuge').fans(): e = tuple(c); P = [tuple(q) for q in W[t]['pts']]; xd = e[0]-(math.copysign(.2, e[0]) if len(P) > 1 and math.dist(P[-2][:2], e[:2]) < .02 and P[-2][2] < e[2] else 0.); o.append((k, f'SXF-{NEW[k]}-{t[3:-1]}', t[-1], P, [(xd, e[1], e[2]-1.2), (xd, e[1], FLOOR[k]+.15)]))          # water that comes from below: the drain goes down 0.2 m beside it
    return o
# ------------------------------------------------ places
def places():
    """[(tag, what, hall, x, y, floor of the machine z, size x, y, z)]"""
    F = FP.PR['floor']; o = []; a = lambda t, w, h, x, y, z, *d: o.append((t, w, h, round(x, 2), round(y, 2), round(z, 2), *d))
    for i, (x, y) in enumerate(FP.PUMP15): a(f'SBP-15-{i+1}', 'spray and hose booster', 'Upper engine plant', x, y, 32., .9, 1.6, 1.2)
    for i, k in enumerate((1, -1)): a(f'EHB-30-{i+1}', 'spray booster', 'Engine hall '+'SP'[i], k*9.2, -391., -28., 1.2, .6, .8); a(f'DV-30-{i+1}', 'deluge valve DN 150', 'Engine hall '+'SP'[i], k*10.5, -390.4, -25.5, .6, .6, .8)
    for t, x, z, y in (('DV-15-1', -2.6, 33.9, -390.), ('DV-15-2', -1.3, 33.9, -390.)): a(t, 'deluge valve', 'Upper engine plant', x, y, z, .6, .6, .8)
    for t, y in (('DV-35-1', -390.4), ('DV-35-2', -389.2)): a(t, 'deluge valve DN 150, over the plant it serves', 'Engine hall P', -10.5, y, -27.7, .6, .6, .8)
    for k, S in ((1, 'S'), (-1, 'P')):
        for i in range(1): v = zone(i)[2]; a(f'DV-32-{i+1+3*(k < 0)}', 'deluge valve DN 100', f'Propellant hall {S}', k*v[0], v[1], v[2]-.4, .6, .6, .8)
    a('PA-23-J', 'pre-action valve of the cab', 'Jump drive', 9., -259.6, FJ.ZJ-.4, .6, .6, .8); a('DPC-36-1', 'air compressor, dry pipes', '36HV01', -6.3, 197., -52., .6, .8, .7); a('DPC-36-2', 'air compressor, dry pipes, standby', '36HV01', -6.3, 198.3, -52., .6, .8, .7)
    import fire_sodium as FNA
    for c, (x, y) in FNA.GR.items(): a(f'GR-{c}', 'release panel of the argon and valve on the pipe', 'Reactor hall', x, y, -32., .6, .3, 2.)
    for c, b in FNA.CELLS.items(): a(f'Cell {c}', 'generator cell', 'Reactor hall', (b[0]+b[2])/2, (b[1]+b[3])/2, FNA.ZF, abs(b[2]-b[0]), abs(b[3]-b[1]), FNA.ZHOOD-FNA.ZF)
    for k, pair, f, P, D in filters(): w = next(q for q in wet() if q.k == k); s = round(math.sqrt(w.area), 1); a(f'WF{pair[3:]}{f}', f'wet smoke filter at {pair}{f}', NAMES[k], *P[-1][:2], P[-1][2]-1.2, s, s, 1.8)
    for k, pair, f, P, D in filters(): a(f'WFD{pair[3:]}{f}', f'open end of the drain of wet filter WF{pair[3:]}{f}, 0.15 m over the floor of the hall, F-236', NAMES[k], *D[-1][:2], FLOOR[k], .2, .2, .3)
    for k, S in ((1, 'S'), (-1, 'P')): a(f'DAV-29-{S}', 'dry valves of the five zones DA-29 of the cold store at the foot of the down, F-204; size assumed', 'Cold store', k*49., 260., -22.5, .6, 2.4, 1.5)
    import fire_refuge as FRF
    for t, w, h, x, y, z, *d in FRF.bodies(): a(t, w, h, x, y, z-.1, *d)          # the two nozzles over each refuge, at the ends of its spray pipe
    n = 0
    for s in spray():
        for x, y, z, d in s.at: n += 1; a(f'SN-{s.tag[3:]}-{n}', 'spray nozzle, '+s.what, '', x+.3*d[0], y+.3*d[1], z+.3*d[2]-.05, .1, .1, .1)
    return o
def runs():
    """[(system, tag, points, outside m)]"""
    o = [('fire main', t, p, OD[dn]) for t, p, dn in zones()]
    for s in spray(): o += [('fire main', f'{s.tag} nozzles', [(x, y, z), (x+.3*d[0], y+.3*d[1], z+.3*d[2])], OD[25]) for x, y, z, d in s.at]
    for k, pair, f, P, D in filters(): o += [('fire main', f'WF{pair[3:]}{f} water', P, OD[40]), ('smoke filter drain', f'WF{pair[3:]}{f} drain', D, OD[50])]
    import fire_late as FL
    x, a, b, z = FL.XH, FL.YA, FL.YB, FL.ZH+.8; o += [('sprinkler', 'DPC-36-1 air', [(-6.3, 197., -51.3), (-6.3, 197., z), (x, 197., z), (x, b, z)], .0269), ('sprinkler', 'DPC-36-2 air', [(-6.3, 198.3, -51.3), (-6.3, 198.3, z), (x, 198.3, z), (x, a, z)], .0269)]
    return o
def rows(): return [('tag', 'what', 'hall', 'x', 'y', 'z', 'size x', 'size y', 'size z')]+places()
def loads(): return [(f'WFP{pair[6:]}{f}', f'Pump of the wet smoke filter at {pair}{f}, runs with the fan', '', {**NEW, 'SPB': 26, 'NAC': 32, 'TNK': 22, 'PLU': 15, 'PLL': 15}[k], next(p for p in (.75, 1.5, 2.2, 4., 5.5, 7.5, 11., 15.) if p >= next(w.kw for w in wet() if w.k == k)), 480, 3, 'life safety', f, 'yes') for k, pair, f, P, D in filters()]
def points_c(): return [(f'WF{pair[3:]}{f}', a, k, '', w) for k, pair, f, P, D in filters() for a, k, w in (('water valve open', 'DO', 'with the fan'), ('level in the filter low', 'DI', 'fan runs on, alarm'))]
@functools.lru_cache(None)
def coat():
    """steel within 6.6 m of liquid hydrogen or out of reach of a spray: [(tag, what, hall, x, y, z from, z to, m2, why)]; coat for 90 min, S-133. Legs as in the 3D model: pipes of 1.24 m, 2 x round(0.55 r) round a tank"""
    import fire_water as FWA; Z = {q.tag: q.at for q in spray()}; F = FP.PR['floor']; o = []; hall = 'Propellant hall, starboard', 'Propellant hall, port'
    for n in range(1, 7):
        x, y, r, t = FP.PR['tanks'][(n-1) % 3]; k = 1 if n < 4 else -1; K = 2*round(r*.55); N_ = Z.get(f'DV-32-{n}', [])
        for j in range(K):
            a = 2*math.pi*(j+.5)/K; p = (k*(x+(r-.2)*math.cos(a)), y+(r-.2)*math.sin(a)); d = min(FWA.near((*p, z))[0] for z in (F+.5, F+2.5, F+4.5, -t-1.5))-.62; c = (k*(x+.62*r*math.cos(a)), y+.62*r*math.sin(a)); wet = d >= FWA.DRY and sum(math.dist(c, q[:2]) < 1.6 for q in N_) >= 1
            if not wet: o.append((f'HT-32-{n} leg {j+1}', 'leg of the tank, steel pipe 1.24 m', hall[k < 0], *(round(v, 2) for v in p), F, round(-t-.9, 2), round(math.pi*1.24*(-t-.9-F), 1), f'{d:.1f} m from liquid hydrogen' if d < FWA.DRY else 'no nozzle left over it'))
    for n in range(1, 7): x, y, r, t = FP.PR['tanks'][(n-1) % 3]; k = 1 if n < 4 else -1; px = (48.8, 48.8, 47.2)[(n-1) % 3]; o.append((f'LP-32-{n}', 'frame of the hydrogen pump and hangers of its two outlet valves', hall[k < 0], k*px, y, F, -30., '', 'hydrogen in it'))
    for k, h in ((1, 'starboard'), (-1, 'port')): o.append((f'XV-31-{1 if k > 0 else 2}', 'hanger and floor frame of the hydrogen valve', f'Engine hall, {h}', k*FE.CR.XHE, FE.CR.YEH, -28., -24., '', 'hydrogen in it'))
    return o
def coat_rows(): return ['tag', 'what', 'hall', 'x', 'y', 'z from', 'z to', 'm2', 'why no water'], coat()
def open_points(): return [('Smoke fans of the heat exchanger halls', 'SXF-23-HEH1 and HEH2 have wet filters now, as set M lists them in M_fan_places.csv: water and drain WF-23-HEH1A, 1B, 2A and 2B, F-236. The water pipes keep 3 m from every sodium pipe. Sodium of a leak runs into these halls and the drains end over their floor, as in the other halls. Before this set the fans had no water for that reason. To decide: wet filter with a closed drain out of the hall, or the dry filter of M-266.', 'Lead, Mechanical'), ('Sprinkler mains of decks 8, 9 and 35: a piece beside the main', 'SP-08 and SP-09 at x -5.2, y 260.3 and SP-35 at x -5.2, y 240.0: on each of these decks three short pieces of the main, 10 m together, start 1.35 m beside the next piece of the same main. The audit of open ends lists them as pieces that hang on nothing. The deck router lays them: only a full run of sets P and F moves them.', 'Lead'), ('Wet smoke filters', 'The wet filter is a line of the 3D model and of set M. Kind, soot it holds back and pressure loss are not known. Assumed: spray tower with 1 L of water on a m³ of smoke in a loop.', 'Mechanical, filter maker')]
