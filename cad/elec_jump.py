"""Halls V14 to V16, electrical: leads from the wheels to the ring, fields where people walk, forces, quench, charging, the 0.6 MW net. Numbers only; the sheets follow.
All of the drive is assumed (round 3 basis): 145 GJ a wheel, 8 wheels a side, empty in 60 s, 100 kV, 190 kA, 950 MW of charging.   run: python elec_jump.py"""
import math, sheet, halls as HL
from types import SimpleNamespace as N
J, E = HL.JUMP, HL.ENERGY; MU0 = 4e-7*math.pi
WHEELS, GJ, T_OUT, KV, KA, P_CHG, Q_CHG = 8, 145., 60., 100., 190., 950., 48.
LIMIT = .5e-3                                                    # T for people
TWO, OFF, COAX = .50, .002, (.10, .16)                           # m between the two leads of the ship model; how far a coaxial lead may be out of centre; radii of its inner and outer conductor
FACE = -193.5                                                    # inner face of the front wall FW1 of the jump drive hall (S-150); the 3D model still has -190
READY, TX_KVA, PF = {'JMP': 370., 'ENS': 140., 'ENP': 140.}, 1000., .95
HAND = {'JMP': 17., 'ENS': 8., 'ENP': 8.}                        # kW of normal lights and sockets, inside READY
SHIP = {'emergency lights and signs': {'JMP': 2.6, 'ENS': .9, 'ENP': .9}, 'lock, warning lights, count of people': {'JMP': .3, 'ENS': .15, 'ENP': .15}, 'fire alarm, set F: DPS-32, PA-23-J': {'JMP': .75, 'ENS': .15, 'ENP': .15}, 'cameras, radio, network': {'JMP': .5, 'ENS': .25, 'ENP': .25}, 'switch rooms: control, light': {'JMP': .4, 'ENS': .2, 'ENP': .2}, 'switch rooms: fire alarm, DPS-32-SW': {'JMP': .1, 'ENS': .05, 'ENP': .05}}      # kW on the ship's own net; refuges come from the refuge list
BEND = 3.
def lead():
    """[(piece, in the ship model, corners)] of the starboard lead: the way of set A, sheet A-299C; port is its mirror image"""
    import arch_jump; return [(n, bool(m), p) for n, m, p, r in arch_jump.LEGS]
RES_R, RES_T, CAP_V = .25, .214, 10e3                              # ohm and t of the resistor fixed across a lead switch, V to which its capacitor of 1 mF is charged (switch room JSW of the 3D CAD set)
def way():
    """(corners of the whole way, length m with the bends, [(corner, radius that fits)] where BEND does not fit)"""
    P = []; [P.append(q) for l in lead() for q in l[2] if not P or math.dist(P[-1], q) > .01]; n = len(P); T_ = [0.]*n; L = sum(math.dist(a, b) for a, b in zip(P, P[1:])); bad = []; tan = [0.]*n
    for i in range(1, n-1): u, w = ([(P[j][k]-P[i][k])/math.dist(P[j], P[i]) for k in range(3)] for j in (i-1, i+1)); t = math.pi-math.acos(max(-1, min(1, sum(a*b for a, b in zip(u, w))))); tan[i] = math.tan(t/2); T_[i] = BEND*tan[i]; L -= 2*T_[i]-BEND*t
    for i in range(n-1):
        d = math.dist(P[i], P[i+1])
        if T_[i]+T_[i+1] > d+.01: bad.append((P[i], P[i+1], d, d/(tan[i]+tan[i+1])))
    return P, L, bad
def ellip(m):
    """complete elliptic integrals K and E of the parameter m"""
    a, b, c, s, p = 1., math.sqrt(1-m), math.sqrt(m), 0., .5
    while abs(c) > 1e-15: s += p*c*c; a, b, c = (a+b)/2, math.sqrt(a*b), (a-b)/2; p *= 2
    K = math.pi/2/a; return K, K*(1-s)
RUN, BUILT, R_OUT, TURN, R_IN, R_2, WIND_T = .17e12, .28e12, 34., .654, 1.2, .57, 2700.      # COORDINATION, round 5: J in the ring in a jump and J it is built for; middle radius of the outer winding, its ampere-turns to those of the inner one, in series and the other way round; radii of the two windings as they act, m (1.2 gives the 121 and 107 m of the lead); t of winding in both
def loop_c(rho, z, at, R):
    """(along the axis, away from it) in T of one ring current"""
    rho = max(rho, 1e-6); q = (R+rho)**2+z*z; K, E_ = ellip(4*R*rho/q); d = (R-rho)**2+z*z; c = MU0*at/(2*math.pi*math.sqrt(q)); return c*(K+(R*R-rho*rho-z*z)/d*E_), c*z/rho*(-K+(R*R+rho*rho+z*z)/d*E_)
def ring_b(rho, z, at):
    """field in T of the two windings, at = ampere-turns of the inner one"""
    a, b = loop_c(rho, z, at, J['R']), loop_c(rho, z, TURN*at, R_OUT); return math.hypot(a[0]-b[0], a[1]-b[1])
def pair_l():
    """H of both windings in series for one turn of the inner one"""
    a, b = J['R'], R_OUT; m = 4*a*b/(a+b)**2; K, E_ = ellip(m); k = math.sqrt(m); return MU0*a*(math.log(8*a/R_IN)-1.75)+TURN**2*MU0*b*(math.log(8*b/R_2)-1.75)-2*TURN*MU0*math.sqrt(a*b)*((2/k-k)*K-2/k*E_)
PLACES = [('Corridor, middle of the ring', (0., J['y'], 1.5)), ('Corridor, aft gate', (0., J['gates'][0], 1.5)), ('Corridor, bow gate', (0., J['gates'][1], 1.5)), ('Control cab over the corridor', (0., -257., 6.5)), ('Reactor hall, aft cross corridor', (0., -267., 1.5)), ('Middle of the propellant halls', (60., -280., 0.)), ('Energy hall', (E['x'], (E['y0']+E['y1'])/2, -24.)), ('Cargo bays of the spine, middle', (0., -20., 1.5)), ('Command tower and bow decks', (0., 300., 60.))]
def size():
    d = N(); d.E = 2*WHEELS*GJ*1e9; d.P1 = d.E/2/T_OUT; d.I1 = d.P1/(KV*1e3); R, r = J['R'], J['r']
    d.L1 = pair_l(); at = lambda e: math.sqrt(2*e/d.L1)                  # both windings, one turn of the inner one; its ampere-turns with the energy e in the ring
    d.Emax, d.E2 = RUN, BUILT; d.at_max, d.at_all = at(RUN), at(BUILT); d.field = [(n, math.dist((p[0], p[2]), (0., J['z'])), p[1]-J['y'], *(ring_b(math.dist((p[0], p[2]), (0., J['z'])), p[1]-J['y'], a) for a in (d.at_max, d.at_all))) for n, p in PLACES]
    d.turns = d.at_max/d.I1; d.t_fill = 2*RUN/(2*d.P1); d.t_full = (d.E-RUN)/(2*d.P1); d.t_jump = d.t_fill+d.t_full; d.t_half = (.75*d.E-RUN)/(2*d.P1); d.t_tail = .25*d.E/d.P1; d.t_lim = d.t_fill+d.t_half+d.t_tail      # s: the ring fills at 100 kV, then full power to a standstill; or full power to half speed and then a torque of twice the mean one
    def side(a):
        lo, hi = 45., 3000.
        for _ in range(60): m = (lo+hi)/2; lo, hi = (m, hi) if ring_b(m, 0., a) > LIMIT else (lo, m)
        return lo
    def reach(a):
        lo, hi = 30., 5000.
        for _ in range(60): m = (lo+hi)/2; lo, hi = (m, hi) if ring_b(0, m, a) > LIMIT else (lo, m)
        return lo
    d.r5, d.r5_all, d.s5, d.s5_all = reach(d.at_max), reach(d.at_all), side(d.at_max), side(d.at_all); I = KA*1e3; k = MU0*I/2/math.pi
    d.two5, d.one5, d.co5 = math.sqrt(k*TWO/LIMIT), k/LIMIT, math.sqrt(k*OFF/LIMIT); d.two_f, d.co_p = MU0*I*I/2/math.pi/TWO/1e3, (k/COAX[0])**2/2/MU0/1e3; d.co_B = k/COAX[0]
    d.gap_kv = KV/(COAX[0]*math.log(COAX[1]/COAX[0]))/1e3; d.L_co = MU0/2/math.pi*(math.log(COAX[1]/COAX[0])+.25)
    d.L_half, d.half_TJ = RUN/d.I1**2, RUN/2e12      # H of one half of the ring, both windings; TJ that it holds
    d.len = way()[1]; d.E_lead = .5*d.L_co*d.len*d.I1**2; d.res_t = RES_T; d.res_J = d.E_lead+.5*1e-3*CAP_V**2; d.res_K = d.res_J/(RES_T*1e3*500)      # J in the field of one lead; t of a resistor, J it takes, K it warms
    d.R_dump = KV*1e3/I; d.tau = 2*d.Emax/I**2/d.R_dump; d.dump_t = d.Emax/(500.*450.)/1e3      # ohm; s; t of steel resistor that warms by 450 K
    d.chg_i = P_CHG*1e6/2/(KV*1e3)/1e3; d.net = P_CHG-Q_CHG; d.t_chg = d.E/1e6/d.net/60; d.tx = sum(READY.values())/PF; return d
def usable():
    """torque of one wheel in Nm: the mean one, power GJ/T_OUT at full speed. At half speed the same power asks twice of it"""
    return N(T0=GJ*1e9/T_OUT/(2*math.pi*RPM/60))
# ---------------------------------------------------------------- net of the transformer on the reactor turbines
WHEEL_T, MU_MAG, R_BEAR, RPM, COILS = 300., 2e-5, .5, 2653., 2.0   # t; drag of magnetic bearings as a friction number, and the radius it acts at, m, both assumed; turns a minute when full (S-142); kW of coils and sensors a wheel
CONV, CTRL, CAB = 20., 2., 14.                                    # kW: helpers of the converters of one energy hall, controls there; control cab, valves, vacuum gauges of the jump hall. Assumed
TX_SIZES, TX_MAX = (1000., 1250., 1600.), .80
JHC_KW = {'JHC-32-1': 109.0, 'JHC-32-2': 209.3, 'JHC-32-3': 209.3}   # with the outer coil, branch mech5 of set M; loads_M.csv of this branch still has 95, 170, 170
def jd_rows():
    """rows of loads_M.csv and loads_P.csv on side JD: [(tag, name, kW, state, standby)]"""
    import csv, os; return [(q['tag'], q['name'], max(float(q['kw']), JHC_KW.get(q['tag'], 0.)), q['essential'].split(',')[-1].strip(), 'standby' in q['name'].lower()) for f in 'MP' for q in csv.DictReader(open(os.path.join(sheet.HERE, f'schedules/loads_{f}.csv'))) if (q.get('side') or '').strip() == 'JD']
def balance():
    """kW of the drive's own transformer: d.rows = [(load, jump hall, starboard, port, state)]"""
    d = N(); R = jd_rows(); s = lambda f, w: sum(k for t, n, k, st, sb in R if f(t) and st == w and not sb); plb = sum(k for t, n, k, st, sb in R if t[:3] not in ('JHC', 'JAU', 'EAU', 'JCP', 'JSP', 'EVP', 'JVP') and t[:2] != 'XV' and st != 'service' and not sb); d.bear = WHEEL_T*9810*MU_MAG*2*math.pi*RPM/60*R_BEAR/1e3+COILS
    d.rows = [('Helium compressors', s(lambda t: t[:3] == 'JHC', 'ready'), 0, 0, 'ready'), ('Water pump of the helium compressors, JHWP-32-1, 2', 3.5, 0, 0, 'ready'), ('Air units', s(lambda t: t[:3] == 'JAU', 'ready'), s(lambda t: t[:8] == 'EAU-32-S', 'ready'), s(lambda t: t[:8] == 'EAU-32-P', 'ready'), 'ready'), ('Small water pumps, stand in the heat halls', s(lambda t: t[:3] == 'JCP' and t[7] == 'S', 'ready'), 0, s(lambda t: t[:3] == 'JCP' and t[7] == 'P', 'ready'), 'ready'),
              ('Sump pumps SU-32-5 to 8, set P', plb or 4.4, 0, 0, 'ready'), ('Normal lights and sockets', HAND['JMP'], HAND['ENS'], HAND['ENP'], 'ready'), ('Control cab, valves, gauges, assumed', CAB, 0, 0, 'ready'), ('Round screens, 8 x 3 kW, and 8 cameras', 0, SCREENS, SCREENS, 'ready'), ('Converters: helpers; controls, assumed', 0, CONV+CTRL, CONV+CTRL, 'ready'), (f'Magnetic bearings, {WHEELS} x {d.bear:.1f} kW, assumed', 0, WHEELS*d.bear, WHEELS*d.bear, 'wheels turn'), ('Cooling and shield water pumps, in the heat halls', 0, *[s(lambda t: t[:3] in ('JCP', 'JSP') and t[7] == q, 'charging') for q in 'SP'], 'charging')]
    t = lambda *w: [sum(r[i] for r in d.rows if r[4] in w) for i in (1, 2, 3)]; d.rest, d.hold, d.chg = t('ready'), t('ready', 'wheels turn'), t('ready', 'wheels turn', 'charging'); d.kw = [sum(q) for q in (d.rest, d.hold, d.chg)]; d.cool = d.kw[0]+COOL+S3; d.vac = sum(k for t_, n, k, st, sb in R if st == 'service'); d.tx = next(x for x in TX_SIZES if d.kw[2]/PF/x <= TX_MAX); d.pct = [100*k/PF/d.tx for k in d.kw]; d.pct1 = 100*d.kw[2]/PF/TX_SIZES[0]; sm = next(r for r in d.rows if r[0].startswith('Small')); d.aux = (WHEELS*COILS, CONV+CTRL, sm[1]); d.drag = WHEELS*(d.bear-COILS); d.selfd = (1-.1**2)*WHEELS*GJ*1e9/((sum(d.aux)+d.drag)*1e3)/86400; d.idle = GJ*1e9/(d.bear*1e3)/86400; return d      # aux: kW of an energy hall that its wheels feed when the turbines are off; drag: kW of the bearings that brake the wheels, which nobody feeds then; selfd: days until a tenth of the speed
S3 = 15.      # kW, water pump JCP-29-S3 in the starboard cold bay, only while the coils cool down after a quench; set M, decided by the Captain
COOL = 210.3                                                    # kW more while the coils cool down after a quench, set M: 209.3 of JHC-32-3, 1 for the controls of JCB-32-3, assumed; decided by the Captain, 31 December
SCREENS = 8*(3.+.02)                                            # kW a hall: eight round screens of 6.6 m, 3 kW mean, a first figure, one camera of 20 W each. Off when only the wheels feed the hall
AUX, BAT = 75., 10.                                             # kW and kWh of an energy hall: converter from the 100 kV bars to 480 V, battery; assumed
# ---------------------------------------------------------------- lamps of the three halls, same method as elec_prop
AREA = {'JMF': ('JMP', J['z0'], 'Jump drive hall, floor', 32, 'jump', 100., 5.5, 'C1', 'T2'), 'JMG': ('JMP', 0., 'Jump drive hall, galleries', 23, 'jump', 100., 3.6, 'C1', 'T2'), 'ENF': ('ENS', E['z0'], 'Energy hall, floor', 32, 'energy_s', 100., 4.5, 'C1', 'T2'), 'ENG': ('ENS', E['levels'][0], 'Energy hall, middle gallery', 29, 'energy_s', 100., 3.2, 'C2', 'T2'), 'ENT': ('ENS', E['levels'][1], 'Energy hall, top gallery', 26, 'energy_s', 100., 3.2, 'C2', 'T2')}
_L = {}
def setting():
    """(names that elec_prop needs to work in these halls instead of its own, {area: its hall is on}, refuges)"""
    if _S: return _S
    import elec_prop as Q, arch_tanks as TK, arch_routes as RT; from shapely.geometry import box, Point; from shapely.ops import unary_union, polygonize, linemerge; from elec_refuges import refuge_list
    XC, HF = E['x'], E['half']; ROOM = {'JMP': box(-J['hx'], J['y0'], J['hx'], FACE).difference(box(-J['tube'][0], J['y0'], J['tube'][0], FACE)), 'ENS': unary_union([box(XC-HF, E['y0'], XC+E['front'], E['y1']), box(XC+E['corner'][0], E['y0'], XC-HF, E['corner'][1])])}
    R_ = [(i+1, q) for i, q in refuge_list() if q['hall'] in ('jump', 'energy_s')]; refs = lambda z: [(i, q) for i, q in R_ if abs(q['p'][2]-z) < 1.5 and (q['hall'] == 'jump') == hall[0]]; hall = [True]
    DJ = [(k*J['tube'][0], y, 0., (k, 0)) for k in (1, -1) for y in J['ways']]; DE = [(XC+r, E['y0'], z, (0, 1)) for r, z in E['ways']]
    def exits(a):
        h, z = AREA[a][:2]; o = [(q['p'][0], q['p'][1], f'R{i}') for i, q in refs(z)]+[(x+.3*n[0], y+.3*n[1], 'door') for x, y, z_, n in (DJ if h == 'JMP' else DE) if abs(z_-z) < 1]
        for g, lo, hi in TK.flights(AREA[a][4]):
            if abs(lo-z) < .6 or abs(hi-z) < .6: c = g.centroid; p = min(polys_(floor(a)), key=lambda q: q.distance(c)); v = p.boundary.interpolate(p.boundary.project(c)); o.append((v.x, v.y, 'stair'))
        return o
    polys_ = lambda g: list(getattr(g, 'geoms', [g])); mem = {}
    def floor(a):
        if a not in mem:
            h, z, _, _, n = AREA[a][:5]; g = TK.level(n, z).intersection(ROOM[h]).buffer(.01).buffer(-.01); hit = []
            for u in (.35, .9, 1.5, 2.): L = TK.cut(n, 2, z+u); hit += [l.buffer(.04) for l in L]+[l.convex_hull for l in polys_(linemerge(unary_union(L))) if 0 < l.convex_hull.area < 6]+[p for p in polygonize(unary_union(L)) if .02 < p.area < 200]
            mem[a] = g.difference(unary_union(hit)).buffer(-.02).buffer(.02)
        return mem[a]
    _S.update(new=dict(AREA=AREA, ground=floor, refs=refs, exits=exits), hall=hall, DJ=DJ, DE=DE, R=R_); return _S
_S = {}
import contextlib
@contextlib.contextmanager
def inside():
    """elec_prop works in the jump hall and the energy halls; call the result with an area first"""
    import elec_prop as Q; S = setting(); old = {n: getattr(Q, n) for n in (*S['new'], 'DOORS', 'lamps')}
    def go(a): S['hall'][0] = AREA[a][0] == 'JMP'; Q.DOORS = S['DJ'] if S['hall'][0] else S['DE']
    try: [setattr(Q, n, v) for n, v in S['new'].items()]; Q.lamps = lamps; yield go
    finally: [setattr(Q, n, v) for n, v in old.items()]
def lamps():
    if _L: return _L
    import os, pickle, hashlib, elec_prop as Q, arch_tanks as TK; R_ = setting()['R']
    k = hashlib.sha1(open(__file__, 'rb').read()); [k.update(open(f'{TK.SHIP}/interior_{n}_collider.glb', 'rb').read()) for n in ('jump', 'energy_s')]; k.update(repr(R_).encode()); f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'elec_jump_{k.hexdigest()[:12]}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    with inside() as go:
        for a in AREA: go(a); _L[a] = Q.solve(a)
    pickle.dump(dict(_L), open(f, 'wb')); return _L
def lamp_kw(h, em):
    import elec_prop as Q; return sum(Q.LAMP[l[3]][2] for a, q in lamps().items() if AREA[a][0] == h for l in q.lamps if l[4] == em)/1e3+(.004*sum(len(q.signs[0]) for a, q in lamps().items() if AREA[a][0] == h) if em else 0)
def open_points():
    """[(item, why, who decides)] for the open points of set E"""
    d = size(); a, b = d.field[0][3:]; g = [q[3:] for q in d.field if 'gate' in q[0]]
    return [(f'Field of the jump ring with the second winding: 0.5 mT, the limit for people, is reached {d.r5:.0f} m away on its axis and {d.s5:.0f} m to the side', f'With {RUN/1e12:.2f} TJ in the ring {a:.1f} T in the corridor inside the ring and {min(q[0] for q in g):.2f} T at the gates; built for {BUILT/1e12:.2f} TJ, then {d.r5_all:.0f} and {d.s5_all:.0f} m. Two round windings; hoops, hull and steel are left out. The closed hall and corridor do not protect the halls beside it and decks 3 to 6 aft', 'Owner: everybody leaves this part before a jump, as proposed in round 5'),
            (f'Leads to the outer winding: 2 coaxial leads, {d.I1/1e3:.0f} kA each', f'One for each half of the ring, out and back in one lead of the same kind as the main lead: superconductors on radii 100 and 160 mm, pipe 600 mm outside, 100 kV, 20 K. About 8 m long, between the clamps at y -229 and -223, with a bend that takes 103 mm of growth. The gap for a pipe of 600 mm is not proved', '3D set: the gap between the clamps; maker of the ring; mechanical: helium'),
            (f'{a:.1f} T or more in the corridor also pulls loose steel, trolleys and door magnets, and disturbs electronics', 'Nothing loose of steel between the gates; no magnets, relays or motors there that the lock depends on during a jump', 'Architecture, controls, fire protection'),
            ('No resistor of sensible weight takes the energy of the ring', f'The resistor of a switch room takes {d.res_J/1e6:.1f} MJ, what is in a lead. The ring holds {d.Emax/1e9:.0f} GJ in a jump and {d.E2/1e9:.0f} at most; its windings take it themselves. The bypass has to shut before a switch opens. Its copper bars of 200 x 200 mm warm by 8 to 10 K in a jump, so no superconducting one is needed; after a trip they carry the ring for about 6 min (50 K)', 'Maker of the ring: test of a segment. Heaters that spread a quench: E-199F, first count'),
            (f'After a quench: {COOL+S3:.0f} kW more for about 85 days, decided by the Captain', f'JHC-32-3 runs as third compressor with cold box JCB-32-3 and water pump JCP-29-S3, drive off. {balance().cool:.0f} kW on TX-JD, {100*balance().cool/PF/balance().tx:.0f} %: less than charging. Feeder and breaker of the jump hall are sized for all three, E-199. Only with main turbines on, coils without current, wheels empty. If they stand it stops: the net of the ship has no tie to TX-JD and no room for it', 'Mechanical: place of the cold box and its real power, 1 kW assumed'),
            ('Quench heaters, E-199F: both sides must fire together', 'Each side feeds one half of the ring, 193 kA and 0.085 TJ. If only one side fires, the winding reaches about 400 K, over the limit of 353. So each of the two detectors opens all eight switches and shuts both bypasses, by hard wire', 'Maker of the ring: opening 193 kA by a charge; test of a segment'),
            (f'The eight round screens of an energy hall are counted with {SCREENS:.0f} kW', 'Screens of 6.6 m, 3 kW each as a mean, a first figure. They hang on the transformer of the drive and are off when only the wheels feed the hall. Their heat goes into the air of the hall', 'Maker of the screens; mechanical: the heat'),
            ('A lead behind an open switch is without current but not isolated', 'The resistor bridges the open switch. Work on a lead: both bypasses shut, both ends earthed, voltage tested. On E-199C and on a sign at each door of a switch room', 'Owner: rules for the work'),
            (f'The jump takes about {d.t_jump:.0f} s only if the wheels give full power down to a standstill', f'The ring fills in {d.t_fill:.0f} s, then the wheels push the rest through it in {d.t_full:.0f} s at {d.I1/1e3:.0f} kA a side. Below half speed that asks for more than twice the mean torque. With twice the torque as the limit the last quarter of the energy takes {d.t_tail:.0f} s and the jump {d.t_lim:.0f} s, or that quarter stays in the wheels. Whether the drive takes the power while the ring stands full is not known', 'Makers of the wheels and of the drive'),
            *maker_points()]
def maker_points():
    d = size(); u = usable(); p = GJ/T_OUT; return [
            ('The motor and generator of a wheel is designed by nobody yet', f'At full power a wheel gives {p:.1f} GW: {u.T0/1e6:.0f} MNm at full speed and {2*u.T0/1e6:.0f} MNm at half speed. The 3D model keeps room for a stator disc of 0.20 m at each face of the rim, 27 t each, a guess', 'Maker of the wheels'),
            ('The superconductor of the ring has to bear 0.20 % of stretch', 'With 0.17 TJ the bands of the outer winding carry 330 MPa. At the 0.28 TJ it is built for they would carry 543 MPa, over the 500 allowed: figures of the lead, COORDINATION round 5', 'Maker of the ring; structure'),
            ('Heat at the ends of the two leads and its cooling are not worked out', 'At four places 193 kA go from 20 K to copper at room temperature', 'Mechanical; maker of the leads')]
def files(write_csv):
    d = size(); write_csv('E_jump_field', ['place', 'm from the axis', 'm along the axis', f'mT with {d.Emax/1e12:.2f} TJ in the field', f'mT with {d.E2/1e12:.2f} TJ in the field'], [[n, round(r_, 1), round(z, 1), round(a*1e3, 2), round(b*1e3, 2)] for n, r_, z, a, b in d.field])
if __name__ == '__main__':
    d = size(); f = lambda q: f'{q*1e3:,.2f} mT'
    print(f'wheels {d.E/1e12:.2f} TJ, a side {d.P1/1e9:.1f} GW, {d.I1/1e3:.0f} kA; charging {d.t_chg:.0f} min at {d.net:.0f} MW net, {d.chg_i:.2f} kA a side at {KV:.0f} kV')
    print(f'ring: one turn {d.L1*1e6:.0f} uH, {d.turns:.0f} turns inside; fills {d.t_fill:.1f} s, full {d.t_full:.1f} s, jump {d.t_jump:.0f} s, with the torque limit {d.t_lim:.0f} s')
    [print(f'  {n:36s} {rho:5.0f} {z:6.0f}  {f(a):>14s}  {f(b):>14s}') for n, rho, z, a, b in d.field]
    print(f'0.5 mT on the axis at {d.r5:.0f} m, {d.s5:.0f} to the side; {d.r5_all:.0f}, {d.s5_all:.0f} m with the energy it is built for; two leads {d.two5:.1f} m, one conductor alone {d.one5:.0f} m, coaxial {d.co5:.2f} m')
    print(f'force: two leads {d.two_f:.1f} kN/m apart; coaxial {d.co_B:.2f} T, {d.co_p:.0f} kPa, {d.gap_kv:.2f} kV/mm; dump {d.R_dump:.2f} ohm, {d.tau:.0f} s, {d.dump_t:,.0f} t of resistor')
    print(f'0.6 MW net: {d.tx:.0f} of {TX_KVA:.0f} kVA; on the ship\'s net {sum(sum(q.values()) for q in SHIP.values()):.1f} kW without refuges')
