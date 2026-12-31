"""Control thrusters: the bells of the 3D model at low pressure, pumps in the oxygen room and the propellant halls, two separate ways between the panels and the plate of the hull to the bow and to the stern, igniters that hold the axis. Decided by the Captain on 31 December. Sheets P-244 and P-245 (plumb_turn_draw.py).   run: python plumb_turn.py  prints the numbers"""
import functools, math, numpy as np, plumb_types
import plumb_cryo as CR, plumb_feed as PF
from plumb_cryo import check, plen
from plumb_jump import q_, DNS
from types import SimpleNamespace as N
G9, CM, WIRE = 9.81, (0., -158., 0.), 8.08e13          # middle of the mass; kg m2 round the upright axis (set S, struct_turn.py: 8.47e11 Nm s for 0.6 degrees/s)
H0 = 8.47e11          # Nm s of the turn
MAX, FLOW, PDEL, PC, PPOD, ETAP, VEI = 15., {'O2': 3.0, 'H2': .5}, 1.2e6, .25e6, .60e6, .5, 3500.          # kN of a bell at most; kg/s of a pump; Pa behind the pump; Pa in the chamber at most; Pa wanted at the pod: chamber, injector and cooling channels; pump; m/s of an igniter with gas
DUCT = {'O2': (.273, .002, 100., 260., 62.), 'H2': (.324, .002, 40., 4124., 112.)}          # m, round duct where a line runs through a closed space: outer width, wall; gas K, J/kg K; longest way to the open end m
COVER = {'O2': (.35, .25), 'H2': (.40, .28)}          # m, half pipe of 3 mm aluminium where the line stands free, wide and high
LOCK = 1500          # t, kept for one turn and one stop; the Captain: raise the reserve, not the risk
PW = {'O2': 7.5, 'H2': 18.5}; DNL = {'O2': 50, 'H2': 65}; ID = {50: .0525, 65: .0627}; JK = {50: .141, 65: .168}; TUBE = {50: 3.93, 65: 5.26}; COLD = {'O2': 79., 'H2': 83.}; SOAK = {'O2': 270., 'H2': 1450.}; CHILL = {'O2': .5, 'H2': .15}          # motor kW; kg/m of the inner tube; kJ/kg out of the steel; kJ/kg that 1 kg takes up on the way; kg/s while the line gets cold, assumed
C20, S20 = math.cos(math.radians(20)), math.sin(math.radians(20))
PODS = [(f'{e}{"S" if sx > 0 else "P"}{"U" if sz > 0 else "L"}', (sx*x, y, z), sx, sz) for e, x, y, Z in (('B', 29., 462., (13.4, -13.4)), ('S', 85.3, -442., (36.8, -37.9))) for sx in (1, -1) for sz, z in ((1, Z[0]), (-1, Z[1]))]          # as source/build_ship.py
BIG = ((.4, 2, 1.6), (S20, 0, C20)), ((.4, -2, 1.6), (S20, 0, C20)), ((1.8, 0, 0), (C20, 0, S20)), ((.9, 3.9, .9), (S20, C20, S20)), ((.9, -3.9, .9), (S20, -C20, S20))
KIND = ('up1', 'up2', 'out', 'fwd', 'aft')          # the five bells of a pod
def jets():
    """[(pod, bell, middle of the mouth, direction of the gas)] of the bells in use; the bells of the bow that blow aft stay locked"""
    o = []
    for n, m, sx, sz in PODS:
        for k, (p, d) in zip(KIND, BIG):
            if k == 'aft' and n[0] == 'B': continue          # 25 degrees off its axis stands the bridge
            d = np.array([d[0]*sx, d[1], d[2]*sz]); d /= np.linalg.norm(d); o.append((n, k, np.array([m[0]+p[0]*sx, m[1]+p[1], m[2]+p[2]*sz])+2.3*d, d))
    return o
def solve(J, want, lost=(), mx=MAX, most=None):
    """least sum of the thrusts, kN, that gives force and moment `want` (kN, kNm); with `most` the largest moment round this axis without any push and other moment"""
    from scipy.optimize import linprog
    A = np.array([np.r_[-d, np.cross(p-np.array(CM), -d)] for _, _, p, d in J]).T; ub = [(0, 0. if j[0] in lost else mx) for j in J]; S_ = np.r_[1, 1, 1, 1e-2, 1e-2, 1e-2][:, None]
    if most is not None:
        ax, sg = most; keep = [i for i in range(6) if i != 3+ax]; r = linprog(-sg*A[3+ax], A_eq=(A*S_)[keep], b_eq=np.zeros(5), bounds=ub, method='highs'); return -r.fun if r.status == 0 else 0.
    r = linprog(np.ones(len(J)), A_eq=A*S_, b_eq=np.array(want)*S_[:, 0], bounds=ub, method='highs'); return (r.fun, r.x) if r.status == 0 else None
# ------------------------------------------------ routes, starboard; port is the mirror image. Fore ship and stern block: plumb_turn_way.py, between the panels and the plate
OB = [(12.5, -279.6, -45.3), (12.5, -277., -45.3), (12.5, -276.5, -44.8), (12.5, -224.8, -44.8), (12.5, -214.5, -41.75), (12.5, -212., -42.7), (12.5, -187.4, -42.7), (7., -187.4, -42.7), (7., -187.4, -31.9), (7., -186.35, -31.9), (7., -176.41, -29.25), (7., -176.41, -33.35), (7., -169.45, -33.35), (7., -169.45, -25.35), (7., 123.5, -25.35), (7., 123.5, -33.35), (7., 130.4, -33.35), (7., 130.4, -25.35), (7., 131.5, -25.35), (7., 131.5, -27.2), (7., 152.4, -40.7), (7., 152.4, -31.14), (7., 161., -33.63), (7., 161.5, -34.55), (7., 165.5, -34.95)]
HB = [(41., -245.2, -41.), (41., -221.5, -41.), (41., -216., -40.), (41., -187.4, -40.), (26.3, -187.4, -40.), (26.3, -187.4, -22.08), (26.3, -186.2, -22.08), (26.3, -176.41, -15.55), (26.3, -176.41, -23.64), (26.3, -169.45, -23.64), (19., -169.45, -16.95), (19., 123.5, -16.95), (19., 123.5, -30.42), (19., 130.4, -30.42), (19., 130.4, -16.95), (19., 131.5, -16.95), (19., 131.5, -19.42), (19., 142.5, -31.32), (19., 152., -37.6), (19., 152., -31.6)]
@functools.lru_cache(None)
def runs():
    from plumb_turn_way import WAY as Y; o = []
    for k, s in ((1, 'S'), (-1, 'P')):
        q = lambda P: q_(k, *P); a = lambda sy, t, d, P: o.append((sy, t, d, q(P))); O_, H_, jo, jh = 'liquid oxygen', 'liquid hydrogen', JK[50], JK[65]
        a(O_, f'TO-32-{s} suction of the pumps', jo, [(30.4, -282.6, -35.1), (35.6, -282.6, -35.1), (35.6, -281.0, -35.1)]); a(O_, f'TO-32-{s} suction, pump 2', jo, [(34.2, -282.6, -35.1), (34.2, -281.0, -35.1)])
        a(O_, f'TO-32-{s} from the pumps', jo, [(34.2, -280.2, -34.8), (34.2, -279.6, -34.8), (35.6, -279.6, -34.8), (35.6, -279.6, -45.3)]); a(O_, f'TO-32-{s} from pump 1', jo, [(35.6, -280.2, -34.8), (35.6, -279.6, -34.8)])
        a(O_, f'TO-32-{s} to the bow', jo, [(35.6, -279.6, -45.3)]+OB+Y['TO'][1:]); a(O_, f'TO-32-{s} to the stern', jo, [(35.6, -279.6, -45.3), (52., -279.6, -45.3)]+Y['SO'])
        a(H_, f'TH-32-{s} suction of the pumps', jh, [(56.4, -248.5, -33.4), (56.4, -246.8, -33.4), (56.4, -246.8, -34.6)]); a(H_, f'TH-32-{s} suction, pump 1', jh, [(55., -248.5, -33.4), (55., -246.8, -33.4), (55., -246.8, -34.6)])
        a(H_, f'TH-32-{s} from the pumps', jh, [(55., -245.8, -34.7), (55., -245.2, -34.7), (60., -245.2, -34.7)]); a(H_, f'TH-32-{s} from pump 2', jh, [(56.4, -245.8, -34.7), (56.4, -245.2, -34.7)])
        a(H_, f'TH-32-{s} to the bow', jh, [(60., -245.2, -41.)]+HB+Y['TH'][1:]); a(H_, f'TH-32-{s} to the stern', jh, [(60., -245.2, -34.7)]+Y['SH'])
        a(O_, f'TO-49-{s} to the upper pod, bow', jo, Y['TOU']); a(H_, f'TH-49-{s} to the upper pod, bow', jh, Y['THU']); a(O_, f'TO-32-{s}U to the upper pod, stern', jo, Y['SOU']); a(H_, f'TH-32-{s}U to the upper pod, stern', jh, Y['SHU'])
    return o+[('liquid oxygen', 'TO-49 cross line at the bow', JK[50], Y['XO']), ('liquid hydrogen', 'TH-49 cross line at the bow', JK[65], Y['XH']), ('liquid oxygen', 'TO-32 cross line at the stern', JK[50], Y['XSO']), ('liquid hydrogen', 'TH-32 cross line at the stern', JK[65], Y['XSH'])]
SIDE = (('S', 'starboard'), ('P', 'port')); GAS = (('O2', 'oxygen', 'O'), ('H2', 'hydrogen', 'H'))
VALVES = [(f'XV-32-{72+i}', f'Thrusters, {g}, {n}: {w}', f'liquid {g}', DNL[k], 'motor, battery', 'stays') for i, (n, k, g, w) in enumerate((n, k, g, w) for _, n in SIDE for k, g, _ in GAS for w in ('suction of the pumps', 'to the bow', 'to the stern'))]
VALVES += [(f'XV-49-{1+i}', f'Cross line at the {w}, {g}, {n} end', f'liquid {g}', DNL[k], 'motor, battery', 'shuts') for i, (w, k, g, n) in enumerate((w, k, g, n) for w in ('bow', 'stern') for k, g, _ in GAS for _, n in SIDE)]
PV = [(f'XV-49-{11+2*i+j}', f'Thruster pod {p[0]}, {g}', f'liquid {g}', DNL[k], 'spring, own gauges', 'shuts') for i, p in enumerate(PODS) for j, (k, g, _) in enumerate(GAS)]; VALVES += PV
VALVES += [(f'HV-49-{1+i}', f'Hand valve, locked: bell of pod {p} that blows at the bridge, {g}', f'liquid {g}', 25, 'hand, locked', 'shut') for i, (p, g) in enumerate((p[0], g) for p in PODS if p[0][0] == 'B' for _, g, _ in GAS)]
VALVES += [(f'RV-49-{1+i}', f'Relief of a shut piece of line, {n}, {g}, {w}', f'liquid {g}', 15, 'spring, 1.8 MPa', 'shut') for i, (n, g, w) in enumerate((n, g, w) for _, n in SIDE for _, g, _ in GAS for w in ('to the bow', 'to the stern'))]
def equip(): return [(f'JP{g_}-32-{s}{i}', f'Pump of the thrusters, {g}, {n}, {FLOW[k]:.1f} kg/s, 1.2 MPa, {PW[k]:.0f} kW, {u}', 'Oxygen, lower' if k == 'O2' else 'Propellant hall', '0.6 x 0.6 x 1.0') for s, n in SIDE for k, g, g_ in GAS for i, u in ((1, 'duty'), (2, 'spare'))]
def loads(): return [(t, n.split(',')[0]+', '+n.split(',')[1].strip()+', '+n.split(',')[2].strip(), '', 32, PW['O2' if t[2] == 'O' else 'H2'], 480, 3, 'life safety', 'A' if t[7] == 'S' else 'B', 'yes' if t[-1] == '1' else 'no') for t, n, *_ in equip()]
@functools.lru_cache(None)
def calc():
    o = N(); J = jets(); T = H0/86400/1000; o.T = T; names = [p[0] for p in PODS]; o.sum = sum(FLOW.values())*2*PF.VE/1000; o.rows = []
    for nm, w in (('Turn or brake in 24 h', [0, 0, 0, 0, 0, T]), ('Push of 0.00001 m/s²', [0, PF.SHIP*1e-5/1000, 0, 0, 0, 0])):
        r = [(l, solve(J, w, l)) for l in [()]+[(n,) for n in names]]; r0 = r[0][1]; ok = [x for x in r[1:] if x[1]]; check(r0 is not None and len(ok) == 8, f'Thrusters: {nm.lower()} works with every single pod lost', f'{len(ok)} of 8')
        wst = max(ok, key=lambda x: x[1][0]); o.rows.append(N(n=nm, s0=r0[0], x0=r0[1], m0=max(r0[1]), lost=wst[0][0], s1=wst[1][0], m1=max(max(x[1][1]) for x in ok), x1=wst[1][1], h1=max(1., wst[1][0]/o.sum)))
    b = solve(J, [0, 0, 0, 0, 0, -T], ()); check(b is not None and abs(b[0]-o.rows[0].s0) < .5, 'Thrusters: braking takes the same thrust as starting, kN', f'{b[0]:.1f}')
    t = o.rows[0]; check(t.s0 < o.sum, 'Thrusters: the pumps give more than the turn in 24 h takes, kN', f'{o.sum:.1f} of {t.s0:.1f}'); o.used = t.s0*1000/PF.VE*86400/1000; o.used1 = o.used*t.s1/t.s0; o.h1 = 24*t.h1
    # axis: igniters of 100 N, worst axis with one pod lost, Nm
    I = [j for j in J]; o.hold = {ax: (min(solve(I, None, (), .1, (k, g)) for g in (1, -1))*1000, min(solve(I, None, (n,), .1, (k, g)) for n in names for g in (1, -1))*1000) for k, ax in enumerate(('pitch', 'roll', 'yaw'))}
    o.sun = 1.5e5*4.56e-6*1.5; o.arm = 50.; o.load = o.sun*o.arm; o.days = 180; lever = 904.; o.gas = o.load*o.days*86400/lever/VEI; o.each = o.gas/8*2; o.vol = {'O2': o.each*6/7/270., 'H2': o.each/7/14.4}          # kg for all, kg in a pod with 100 % more; m3 at 200 bar
    check(min(v[1] for v in o.hold.values()) > 3*o.load, 'Igniters hold the axis against sunlight with one pod lost, Nm', f'{min(v[1] for v in o.hold.values()):,.0f} of {o.load:.0f}')
    # the bells of the 3D model at low pressure
    o.cf = 1.85; o.dt = math.sqrt(4*MAX*1000/o.cf/PC/math.pi); o.eps = (2.3/o.dt)**2; o.bell = {}
    for nm, F in (('all', t.m0), ('lost', t.m1), ('most', MAX)):
        p = PC*F/MAX; h = .026/o.dt**.2*(1e-4**.2*4000/.736)*(p/2300.)**.8; g = lambda D, A, k=1.: h*(o.dt/D)**1.8*2500*A*k/1e6          # Bartz; gas 1e-4 Pa s, 4,000 J/kg K, c* 2,300 m/s, gas 3,300 K, wall 800 K
        q = g(.45, math.pi*.45*.6)+g(o.dt*1.1, math.pi*o.dt*.3)+g(.55, math.pi*.6*.7); mh = F*1000/PF.VE/7; e = q*1000/mh; o.bell[nm] = N(F=F, p=p, flux=h*2500/1e6, q=q, mh=mh, mo=mh*6, lift=e, T=25+max(0., e-450)/14.5)
    check(o.bell['lost'].T < 600 and o.bell['all'].T < 600, 'Thrusters: hydrogen that cooled a bell, K, under 600', f"{o.bell['all'].T:.0f}, {o.bell['lost'].T:.0f}")
    o.other = solve(J, [0, 0, 0, 0, 0, T], ('BSL', 'SPL'))[0]; o.best = o.used+o.used1; o.slow = 2*o.used1*2/3; o.poor = max(o.best, o.slow)/.9; check(o.poor < LOCK, 'Thrusters: propellant with one pod lost and gas 10 % slower than assumed, t of the locked reserve', f'{o.poor:,.0f} of {LOCK:,}')
    # lines
    o.L = {}; R = {t: (d, p) for _, t, d, p in runs()}
    for g, a in (('O2', 'TO'), ('H2', 'TH')):
        rho, mu = CR.SAT[g][101][2], PF.MU[g]; d = ID[DNL[g]]
        for w, e, sh in (('bow', 'to the bow', t.s1/2/t.s0*t.s0), ('stern', 'to the stern', t.s1/2)):
            L = plen(R[f'{a}-32-S {e}'][1])+(plen(R[f'{a}-49-S to the upper pod, bow'][1]) if w == 'bow' else plen(R[f'{a}-32-SU to the upper pod, stern'][1])); m = min(FLOW[g], sh*1000/PF.VE*(6/7 if g == 'O2' else 1/7)); v = m/rho/(math.pi/4*d*d); Re = rho*v*d/mu; fr = (-1.8*math.log10((5e-5/d/3.7)**1.11+6.9/Re))**-2; dp = (fr*L/d+25)*rho*v*v/2
            st = TUBE[DNL[g]]*L; kg = st*COLD[g]/SOAK[g]; o.L[g, w] = N(L=L, m=m, v=v, dp=dp, steel=st, chill=kg, mins=kg/CHILL[g]/60, fill=rho*math.pi/4*d*d*L/1000); check(PDEL-dp > PPOD, f'Thrusters, {g} to the {w}: pressure left at the pod, MPa, over 0.60', f'{(PDEL-dp)/1e6:.2f}')
    o.kw = {g: FLOW[g]*PDEL/CR.SAT[g][101][2]/ETAP/1000 for g in FLOW}; check(all(o.kw[g] <= PW[g] for g in PW), 'Thruster pumps: power at the shaft, kW, under the motor', ', '.join(f'{o.kw[g]:.1f} of {PW[g]:.0f}' for g in PW)); o.all = 2*sum(o.kw.values())
    o.mins = max(v.mins for (g, w), v in o.L.items() if w == 'bow'); o.kwc = 2*sum(CHILL[g]*PDEL/CR.SAT[g][101][2]/ETAP/1000 for g in CHILL); o.set = PF.calc().t1; o.kwh = o.kwc*(o.mins+10)/60+o.all*o.set/60; check(o.kwh < 200*.8, 'Battery of set E for the start, kWh of two times 100, one fifth kept', f'{o.kwh:.0f}'); o.start = (o.mins+10+o.set)/60; check(o.start < 3.4, 'Turn: liquid stands at the aft wall before the header is empty, h of 3.4', f'{o.start:.1f}'); o.chill = 2*sum(v.chill for v in o.L.values())/1000
    q = PF.calc().g; o.mesh = {g: (FLOW[g]+q[g].cell, q[g].most) for g in FLOW}; check(all(a <= b*1.02 for a, b in o.mesh.values()), 'Mesh channel feeds one side of the thrusters and one fuel cell unit, kg/s', ', '.join(f'{a:.2f} of {b:.2f}' for a, b in o.mesh.values()))
    o.duct = {}
    for g, (D, w, TK, Rg, L) in DUCT.items(): A = math.pi/4*((D-2*w)**2-JK[DNL[g]]**2); dh = D-2*w-JK[DNL[g]]; pd = FLOW[g]*math.sqrt(Rg*TK)/(.685*A)*math.sqrt(1+.02*L/dh); o.duct[g] = N(p=pd, s=pd*D/2/w/1e6); check(pd < 100e3 and o.duct[g].s < 100, f'Duct of the {g} line: the whole flow of a pump leaks into it, kPa under 100', f'{pd/1000:.0f}')
    o.press = lambda F, r: F*1000*4.6/r**2; o.burn = 48.; return o
def write():
    """schedules/P_thrusters.csv: places of jets, pumps and holes, for the sets CAD, S and E"""
    import csv, os; r = lambda v: [round(float(q), 3) for q in v]; R = [('what', 'name', 'x', 'y', 'z', 'direction of the gas x', 'y', 'z', 'thrust kN', 'size', 'state')]
    R += [('bell', f'{n} {k}', *r(p), *r(d), MAX, 'mouth 2.30 m, 0.1 m behind the point', 'in the 3D model') for n, k, p, d in jets()]+[('hand valve', f'pod {n}, both gases, bell aft', *r(m), '', '', '', '', '', 'locked shut') for n, m, *_ in PODS if n[0] == 'B']
    for k, s in ((1, 'S'), (-1, 'P')): R += [('pump', f'JP{g}-32-{s}{i}', k*x, y, z, '', '', '', '', '0.6 x 0.6 x 1.0', f'{PW[f]:.0f} kW') for g, f, i, x, y, z in (('O', 'O2', 1, 35.6, -280.6, -35.2), ('O', 'O2', 2, 34.2, -280.6, -35.2), ('H', 'H2', 1, 55., -246.3, -35.2), ('H', 'H2', 2, 56.4, -246.3, -35.2))]+[('hole', 'every hole: P_thruster_holes.csv', '', '', '', '', '', '', '', '', 'for set S')]
    from plumb_turn_show import SHOW, HIDDEN, HOLES; h = f'{os.path.dirname(os.path.abspath(__file__))}/schedules/'; nm = lambda t, k: t if k > 0 else t.replace('-S', '-P').replace(' S', ' P'); fl = lambda k, a: (k*a[0], *a[1:])
    with open(h+'P_thruster_shows.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(('seen from outside', 'line', 'm', 'from x', 'y', 'z', 'to x', 'y', 'z', 'cover wide m', 'high m', 'space it runs through', 'open to space by', 'state')); w.writerows(('yes', nm(t, k), n, *fl(k, a), *fl(k, b), *COVER['O2' if t[0] == 'O' else 'H2'], 'outside, under a cover', 'cover with open ends', 'chosen by the Captain, not modelled') for k in (1, -1) for t, n, a, b in SHOW); w.writerows(('no', nm(t, k), n, *fl(k, a), *fl(k, b), '', '', s_, v, 'chosen by the Captain') for k in (1, -1) for t, n, a, b, s_, v in HIDDEN)
    with open(h+'P_thruster_holes.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(('line', 'x', 'y', 'z', 'hole m', 'what', 'kind', 'found in')); w.writerows((nm(t, k), k*x, y, z, d, a, b, c) for k in (1, -1) for t, x, y, z, d, a, b, c in HOLES)
    with open(f'{os.path.dirname(os.path.abspath(__file__))}/schedules/P_thrusters.csv', 'w', newline='', encoding='utf-8-sig') as f: csv.writer(f).writerows(R)
def points():
    P = []; a = lambda *r: P.append(r)
    for t, *_ in equip(): [a(t, *q) for q in (('run', 'DO', '', 'turn, push; from the battery'), ('cold', 'AI', 'K', 'pump starts only when it is cold'), ('pressure', 'AI', 'MPa', '1.2'))]
    for v in VALVES:
        if v[0][:2] == 'XV': a(v[0], 'order', 'DO', '', f'{v[5]} without power'); a(v[0], 'open and shut', 'DI', '', '')
    for p, *_ in PODS: [a(f'pod {p}', *q) for q in (('oxygen pressure', 'AI', 'MPa', 'under 0.4 at two of three: both valves of the pod shut, own box'), ('hydrogen pressure', 'AI', 'MPa', 'the same'), ('chamber pressure, each bell', 'AI', 'MPa', 'no flame in 0.5 s: valves of the jet shut'), ('bell temperature, each bell', 'AI', 'degC', 'high: thrust down, the turn takes longer'), ('igniter, each bell', 'DO', '', 'two sparks each, 24 V'), ('gas bottles', 'AI', 'MPa', '20 full, 3 empty'), ('vacuum of the jackets', 'AI', 'Pa', 'rises: leak'))]
    return P
def open_points():
    o = calc(); return [('Thruster bells', f'P-245: a bell has to burn {o.burn:.0f} h in two rounds, at 0.1 MPa in the chamber. No engine known to us has shown that. The maker has to prove 60 h, and lighting, mixing and exhaust speed at that pressure.', 'Maker of the bells'), ('Push of the thrusters into the hull', f'P-245: {MAX:.0f} kN at most for a bell.', 'Structure'), ('Shield of the thruster lines', 'P-244: proposed. What shows outside goes to the owner as a picture first.', 'Lead, Owner'), ('Axis for months', f'P-245: only sunlight is counted, {o.load:.0f} Nm. Moving people, water and leaks are not.', 'Lead')]
if __name__ == '__main__':
    import sheet; sheet.load(); o = calc(); print({k: v for k, v in vars(o).items() if k not in ('rows', 'L', 'press')})
    for r in o.rows: print(r.n, round(r.s0, 1), round(r.m0, 1), r.lost, round(r.s1, 1), round(r.m1, 1), round(r.h1, 2), [(J_[0]+J_[1], round(float(x), 1)) for J_, x in zip(jets(), r.x0) if x > .05], [(J_[0]+J_[1], round(float(x), 1)) for J_, x in zip(jets(), r.x1) if x > .05])
    for k, v in o.L.items(): print(k, {a: round(b, 2) for a, b in vars(v).items()})
