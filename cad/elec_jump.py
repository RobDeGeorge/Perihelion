"""Halls V14 to V16, electrical: leads from the wheels to the ring, fields where people walk, forces, quench, charging, the 0.6 MW net. Numbers only; the sheets follow.
All of the drive is assumed (round 3 basis): 145 GJ a wheel, 8 wheels a side, empty in 60 s, 100 kV, 190 kA, 950 MW of charging.   run: python elec_jump.py"""
import math, sheet, halls as HL
from types import SimpleNamespace as N
J, E = HL.JUMP, HL.ENERGY; MU0 = 4e-7*math.pi
WHEELS, GJ, T_OUT, KV, KA, P_CHG, Q_CHG = 8, 145., 60., 100., 190., 950., 48.
MASS, STEEL_PART, SIGMA, RHO = 9600., .60, 500., 7800.          # t of ring and hoops; part of it that is steel for strength; MPa it may carry; kg/m3
SIGMA_F, RHO_F = 1500., 1600.                                    # MPa and kg/m3 of the bands of carbon fibre (S-141)
LIMIT = .5e-3                                                    # T for people
TWO, OFF, COAX = .50, .002, (.10, .16)                           # m between the two leads of the ship model; how far a coaxial lead may be out of centre; radii of its inner and outer conductor
READY, TX_KVA, PF = {'JMP': 320., 'ENS': 140., 'ENP': 140.}, 1000., .95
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
def loop_b(rho, z, at, R=J['R']):
    """field in T of a ring current of `at` ampere-turns, rho from its axis and z along it"""
    rho = max(rho, 1e-6); q = (R+rho)**2+z*z; K, E_ = ellip(4*R*rho/q); d = (R-rho)**2+z*z; c = MU0*at/(2*math.pi*math.sqrt(q)); return math.hypot(c*(K+(R*R-rho*rho-z*z)/d*E_), c*z/rho*(-K+(R*R+rho*rho+z*z)/d*E_))
PLACES = [('Corridor, middle of the ring', (0., J['y'], 1.5)), ('Corridor, aft gate', (0., J['gates'][0], 1.5)), ('Corridor, bow gate', (0., J['gates'][1], 1.5)), ('Control cab over the corridor', (0., -257., 6.5)), ('Reactor hall, aft cross corridor', (0., -267., 1.5)), ('Middle of the propellant halls', (60., -280., 0.)), ('Energy hall', (E['x'], (E['y0']+E['y1'])/2, -24.)), ('Cargo bays of the spine, middle', (0., -20., 1.5)), ('Command tower and bow decks', (0., 300., 60.))]
def size():
    d = N(); d.E = 2*WHEELS*GJ*1e9; d.P1 = d.E/2/T_OUT; d.I1 = d.P1/(KV*1e3); R, r = J['R'], J['r']
    d.L1 = MU0*R*(math.log(8*R/r)-1.75); at = lambda e: math.sqrt(2*e/d.L1)                  # one turn; ampere-turns that hold the energy e in the field of the ring
    d.Emax = MASS*1e3*STEEL_PART*SIGMA*1e6/RHO; d.need_t = d.E*RHO/(SIGMA*1e6)/1e3                    # virial rule: a coil can hold no more energy than volume of steel times its stress
    d.at_all, d.at_max = at(d.E), at(d.Emax); d.field = [(n, math.dist((p[0], p[2]), (0., J['z'])), p[1]-J['y'], *(loop_b(math.dist((p[0], p[2]), (0., J['z'])), p[1]-J['y'], a) for a in (d.at_max, d.at_all))) for n, p in PLACES]
    def reach(a):
        lo, hi = 30., 5000.
        for _ in range(60): m = (lo+hi)/2; lo, hi = (m, hi) if loop_b(0, m, a) > LIMIT else (lo, m)
        return lo
    d.r5, d.r5_all, d.fibre_t = reach(d.at_max), reach(d.at_all), d.E*RHO_F/(SIGMA_F*1e6)/1e3; I = KA*1e3; k = MU0*I/2/math.pi
    d.two5, d.one5, d.co5 = math.sqrt(k*TWO/LIMIT), k/LIMIT, math.sqrt(k*OFF/LIMIT); d.two_f, d.co_p = MU0*I*I/2/math.pi/TWO/1e3, (k/COAX[0])**2/2/MU0/1e3; d.co_B = k/COAX[0]
    d.gap_kv = KV/(COAX[0]*math.log(COAX[1]/COAX[0]))/1e3; d.L_co = MU0/2/math.pi*(math.log(COAX[1]/COAX[0])+.25)
    d.L_half, d.half_TJ = KV*1e3*T_OUT/d.I1, KV*1e3*d.I1*T_OUT/1e12      # a coil on 100 kV: H of one half so that the current reaches its peak in T_OUT, and TJ in both halves then
    d.len = way()[1]; d.E_lead = .5*d.L_co*d.len*d.I1**2; d.res_t = RES_T; d.res_J = d.E_lead+.5*1e-3*CAP_V**2; d.res_K = d.res_J/(RES_T*1e3*500)      # J in the field of one lead; t of a resistor, J it takes, K it warms
    d.R_dump = KV*1e3/I; d.tau = 2*d.Emax/I**2/d.R_dump; d.dump_t = d.Emax/(500.*450.)/1e3      # ohm; s; t of steel resistor that warms by 450 K
    d.chg_i = P_CHG*1e6/2/(KV*1e3)/1e3; d.net = P_CHG-Q_CHG; d.t_chg = d.E/1e6/d.net/60; d.tx = sum(READY.values())/PF; return d
def usable():
    """one wheel giving a current that grows evenly for 2 x T_OUT at KV, torque at most twice the mean one of T_OUT. T0 Nm; to t1 s the power grows: E1 GJ given, part f1, speed left w1; then t2 s at full torque to a stop"""
    u = N(); w0 = 2*math.pi*RPM/60; P = GJ*1e9/T_OUT; T = 2*T_OUT; u.T0 = P/w0; x2 = .8; u.t1, u.f1, u.E1, u.w1 = math.sqrt(x2)*T, x2, x2*GJ, math.sqrt(1-x2); u.t2 = u.w1*w0*(2*GJ*1e9/w0**2)/(2*u.T0); return u      # P x/(w0 sqrt(1-x2)) = 2 P/w0 gives x2 = 4/5, x = t/T
# ---------------------------------------------------------------- net of the transformer on the reactor turbines
WHEEL_T, MU_MAG, R_BEAR, RPM, COILS = 300., 2e-5, .5, 2653., 2.0   # t; drag of magnetic bearings as a friction number, and the radius it acts at, m, both assumed; turns a minute when full (S-142); kW of coils and sensors a wheel
CONV, CTRL, CAB = 20., 2., 14.                                    # kW: helpers of the converters of one energy hall, controls there; control cab, valves, vacuum gauges of the jump hall. Assumed
TX_SIZES, TX_MAX = (1000., 1250., 1600.), .80
def jd_rows():
    """rows of loads_M.csv and loads_P.csv on side JD: [(tag, name, kW, state, standby)]"""
    import csv, os; return [(q['tag'], q['name'], float(q['kw']), q['essential'].split(',')[-1].strip(), 'standby' in q['name'].lower()) for f in 'MP' for q in csv.DictReader(open(os.path.join(sheet.HERE, f'schedules/loads_{f}.csv'))) if (q.get('side') or '').strip() == 'JD']
def balance():
    """kW of the drive's own transformer: d.rows = [(load, jump hall, starboard, port, state)]"""
    d = N(); R = jd_rows(); s = lambda f, w: sum(k for t, n, k, st, sb in R if f(t) and st == w and not sb); plb = sum(k for t, n, k, st, sb in R if t[:3] not in ('JHC', 'JAU', 'EAU', 'JCP', 'JSP', 'EVP', 'JVP') and t[:2] != 'XV' and st != 'service' and not sb); d.bear = WHEEL_T*9810*MU_MAG*2*math.pi*RPM/60*R_BEAR/1e3+COILS
    d.rows = [('Helium compressors', s(lambda t: t[:3] == 'JHC', 'ready'), 0, 0, 'ready'), ('Air units', s(lambda t: t[:3] == 'JAU', 'ready'), s(lambda t: t[:8] == 'EAU-32-S', 'ready'), s(lambda t: t[:8] == 'EAU-32-P', 'ready'), 'ready'), ('Small water pumps, stand in the heat halls', s(lambda t: t[:3] == 'JCP' and t[7] == 'S', 'ready'), 0, s(lambda t: t[:3] == 'JCP' and t[7] == 'P', 'ready'), 'ready'),
              ('Sump pumps SU-32-5 to 8, set P', plb or 4.4, 0, 0, 'ready'), ('Normal lights and sockets', HAND['JMP'], HAND['ENS'], HAND['ENP'], 'ready'), ('Control cab, valves, gauges, assumed', CAB, 0, 0, 'ready'), ('Round screens, 8 x 3 kW, and 8 cameras', 0, SCREENS, SCREENS, 'ready'), ('Converters: helpers; controls, assumed', 0, CONV+CTRL, CONV+CTRL, 'ready'), (f'Magnetic bearings, {WHEELS} x {d.bear:.1f} kW, assumed', 0, WHEELS*d.bear, WHEELS*d.bear, 'wheels turn'), ('Cooling and shield water pumps, in the heat halls', 0, *[s(lambda t: t[:3] in ('JCP', 'JSP') and t[7] == q, 'charging') for q in 'SP'], 'charging')]
    t = lambda *w: [sum(r[i] for r in d.rows if r[4] in w) for i in (1, 2, 3)]; d.rest, d.hold, d.chg = t('ready'), t('ready', 'wheels turn'), t('ready', 'wheels turn', 'charging'); d.kw = [sum(q) for q in (d.rest, d.hold, d.chg)]; d.vac = sum(k for t_, n, k, st, sb in R if st == 'service'); d.tx = next(x for x in TX_SIZES if d.kw[2]/PF/x <= TX_MAX); d.pct = [100*k/PF/d.tx for k in d.kw]; d.pct1 = 100*d.kw[2]/PF/TX_SIZES[0]; sm = next(r for r in d.rows if r[0].startswith('Small')); d.aux = (WHEELS*COILS, CONV+CTRL, sm[1]); d.drag = WHEELS*(d.bear-COILS); d.selfd = (1-.1**2)*WHEELS*GJ*1e9/((sum(d.aux)+d.drag)*1e3)/86400; d.idle = GJ*1e9/(d.bear*1e3)/86400; return d      # aux: kW of an energy hall that its wheels feed when the turbines are off; drag: kW of the bearings that brake the wheels, which nobody feeds then; selfd: days until a tenth of the speed
SCREENS = 8*(3.+.02)                                            # kW a hall: eight round screens of 6.6 m, 3 kW mean, a first figure, one camera of 20 W each. Off when only the wheels feed the hall
AUX, BAT = 75., 10.                                             # kW and kWh of an energy hall: converter from the 100 kV bars to 480 V, battery; assumed
# ---------------------------------------------------------------- lamps of the three halls, same method as elec_prop
AREA = {'JMF': ('JMP', J['z0'], 'Jump drive hall, floor', 32, 'jump', 100., 5.5, 'C1', 'T2'), 'JMG': ('JMP', 0., 'Jump drive hall, galleries', 23, 'jump', 100., 3.6, 'C1', 'T2'), 'ENF': ('ENS', E['z0'], 'Energy hall, floor', 32, 'energy_s', 100., 4.5, 'C1', 'T2'), 'ENG': ('ENS', E['levels'][0], 'Energy hall, middle gallery', 29, 'energy_s', 100., 3.2, 'C2', 'T2'), 'ENT': ('ENS', E['levels'][1], 'Energy hall, top gallery', 26, 'energy_s', 100., 3.2, 'C2', 'T2')}
_L = {}
def setting():
    """(names that elec_prop needs to work in these halls instead of its own, {area: its hall is on}, refuges)"""
    if _S: return _S
    import elec_prop as Q, arch_tanks as TK, arch_routes as RT; from shapely.geometry import box, Point; from shapely.ops import unary_union, polygonize, linemerge; from elec_refuges import refuge_list
    XC, HF = E['x'], E['half']; ROOM = {'JMP': box(-J['hx'], J['y0'], J['hx'], J['y1']).difference(box(-J['tube'][0], J['y0'], J['tube'][0], J['y1'])), 'ENS': unary_union([box(XC-HF, E['y0'], XC+E['front'], E['y1']), box(XC+E['corner'][0], E['y0'], XC-HF, E['corner'][1])])}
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
    return [(f'Field of the jump ring: 0.5 mT, the limit for people, is reached only {d.r5:.0f} to {d.r5_all:.0f} m from the ring on its axis', f'With {d.Emax/1e12:.2f} TJ in the field (what steel bands can hold) {a:.1f} T in the corridor inside the ring and {min(q[0] for q in g):.2f} T at the gates; with all {d.E/1e12:.2f} TJ (bands of carbon fibre, S-141) {b:.1f} T and {min(q[1] for q in g):.1f} T. How much stays in the ring is for its maker. Plain round coil; hoops, hull and steel are left out. The closed hall and corridor do not protect the rest of the ship', 'Owner: a counter-wound ring (our proposal), or people far forward during the jump, or a higher limit for a short time'),
            ('A counter-winding is proposed, not calculated', 'It lowers the energy that a given current stores, and it pushes on the first winding', 'Maker of the ring; structure'),
            (f'{a:.1f} T or more in the corridor also pulls loose steel, trolleys and door magnets, and disturbs electronics', 'Nothing loose of steel between the gates; no magnets, relays or motors there that the lock depends on during a jump', 'Architecture, controls, fire protection'),
            ('No resistor of sensible weight takes the energy of the ring', f'The resistor of a switch room takes {d.res_J/1e6:.1f} MJ, what is in a lead. The ring holds {d.Emax/1e9:.0f} to {d.E/1e9:,.0f} GJ. The bypass has to shut before a switch opens', 'Maker of the ring: how it takes a quench at full current'),
            (f'The eight round screens of an energy hall are counted with {SCREENS:.0f} kW', 'Screens of 6.6 m, 3 kW each as a mean, a first figure. They hang on the transformer of the drive and are off when only the wheels feed the hall. Their heat goes into the air of the hall', 'Maker of the screens; mechanical: the heat'),
            ('A lead behind an open switch is without current but not isolated', 'The resistor bridges the open switch. Work on a lead: both bypasses shut, both ends earthed, voltage tested. On E-199C and on a sign at each door of a switch room', 'Owner: rules for the work'),
            (f'A ring coil that starts from zero takes {d.half_TJ:.2f} TJ in {T_OUT:.0f} s at {KV:.0f} kV, half of what the wheels give', f'The current grows with time, so {KV:.0f} kV and {d.I1/1e3:.0f} kA meet only at the end. All of it needs {2*T_OUT:.0f} s, or {2*KV:.0f} kV, or twice the current. We propose {2*T_OUT:.0f} s: nothing else has to grow. The power at the end stays the same, so the last fifth of the energy needs about half a minute more or stays in the wheels', 'Owner'),
            *maker_points()]
def maker_points():
    u = usable(); p = GJ/T_OUT; return [
            ('The motor and generator of a wheel is designed by nobody yet', f'{GJ:.0f} GJ in {T_OUT:.0f} s is {p:.1f} GW mean and {2*u.T0/1e6:.0f} MNm at half speed. When the power grows for {2*T_OUT:.0f} s, our proposal, the {2*u.T0/1e6:.0f} MNm come only at {u.t1:.0f} s, with {100*u.f1:.0f} % given; before that it is less. The 3D model keeps room for a stator disc of 0.20 m at each face of the rim, 27 t each, a guess', 'Maker of the wheels'),
            ('The ring stretches more than its superconductor can bear', 'Bands of carbon fibre at 1,500 MPa stretch 0.9 %. Most superconductors break at 0.3 to 0.5 %. S-141 proposes 500 MPa: 0.30 %, 83 mm in radius, 7,400 t of fibre; or less energy in the ring. The fields of this set for all the energy do not change with it', 'Owner; maker of the ring; structure'),
            ('The ring needs a superconducting bypass of its own to stay charged', 'The bypass in a switch room is of copper: its bars of 200 x 200 mm warm by 8 K a minute at 193 kA. That is enough to switch, not to hold the ring through a jump', 'Maker of the ring'),
            ('Heat at the ends of the two leads and its cooling are not worked out', 'At four places 193 kA go from 20 K to copper at room temperature', 'Mechanical; maker of the leads')]
def files(write_csv):
    d = size(); write_csv('E_jump_field', ['place', 'm from the axis', 'm along the axis', f'mT with {d.Emax/1e12:.2f} TJ in the field', f'mT with {d.E/1e12:.2f} TJ in the field'], [[n, round(r_, 1), round(z, 1), round(a*1e3, 2), round(b*1e3, 2)] for n, r_, z, a, b in d.field])
if __name__ == '__main__':
    d = size(); f = lambda q: f'{q*1e3:,.2f} mT'
    print(f'wheels {d.E/1e12:.2f} TJ, a side {d.P1/1e9:.1f} GW, {d.I1/1e3:.0f} kA; charging {d.t_chg:.0f} min at {d.net:.0f} MW net, {d.chg_i:.2f} kA a side at {KV:.0f} kV')
    print(f'ring: one turn {d.L1*1e6:.0f} uH; the steel can hold {d.Emax/1e9:.0f} GJ of field = {100*d.Emax/d.E:.0f} % of the wheels; all of it needs {d.need_t:,.0f} t of steel; ampere-turns {d.at_max/1e6:.0f} M ({d.at_all/1e6:.0f} M for all)')
    [print(f'  {n:36s} {rho:5.0f} {z:6.0f}  {f(a):>14s}  {f(b):>14s}') for n, rho, z, a, b in d.field]
    print(f'0.5 mT on the axis at {d.r5:.0f} m from the ring, {d.r5_all:.0f} m with all the energy ({d.fibre_t:,.0f} t of fibre); two leads {d.two5:.1f} m, one conductor alone {d.one5:.0f} m, coaxial {d.co5:.2f} m')
    print(f'force: two leads {d.two_f:.1f} kN/m apart; coaxial {d.co_B:.2f} T, {d.co_p:.0f} kPa, {d.gap_kv:.2f} kV/mm; dump {d.R_dump:.2f} ohm, {d.tau:.0f} s, {d.dump_t:,.0f} t of resistor')
    print(f'0.6 MW net: {d.tx:.0f} of {TX_KVA:.0f} kVA; on the ship\'s net {sum(sum(q.values()) for q in SHIP.values()):.1f} kW without refuges')
