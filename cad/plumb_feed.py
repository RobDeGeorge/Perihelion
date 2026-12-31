"""Oxygen and hydrogen without gravity, as decided by the Captain on 31 December: life drums and life tanks with mesh channels, a feed of its own for each fuel cell unit, boilers for pressure, cold vents, the slow flat turn and its propellant. Sheets P-241 to P-243 (plumb_feed_draw.py)"""
import functools, math, plumb_types
import plumb_cryo as CR, plumb_jump as PJ, plumb_nograv as NG
from plumb_cryo import check, plen
from types import SimpleNamespace as N
OXT, HYT = {'S': 'OT-32-5', 'P': 'OT-32-1'}, {'S': 'HT-32-2', 'P': 'HT-32-5'}          # life drum and life tank of unit A (starboard) and unit B (port); HT-32-3 and -6 belong to the reactor cooling cells, HT-32-6 stands empty
SIG = {'O2': (38.06e-3, 154.58, 1.2255), 'H2': (5.369e-3, 33.19, 1.0646)}; PORE = 14.3e-6          # surface tension s0(1-T/Tc)^n, N/m; m, pore of the mesh 325 x 2300 as its bubble point gives it
MESH = N(a=128900., eps=.245, D=1e-5, Q=1.3, B=8.9e-5, al=8.61, be=.52)          # flow through the mesh after Armour and Cannon, values of the literature for 325 x 2300
CH = {'O2': (.16, .06, 13.0), 'H2': (.25, .10, 37.4)}; CHL = dict(aft=13.0, forward=6.8, starboard=8.7, port=8.7); SUMP = {'O2': .12, 'H2': .47}; NCH, SAFE = 4, 2.          # inside width and depth of a channel, longest way in it, m; channels in a drum; factor to the bubble point
LOW = {'O2': .35, 'H2': .50}; LAST = .05          # part of the drum that must stay full so that the mesh is surely wet without weight; the same with the turn
FCF = {'O2': PJ.FC_DAY['O2']*1000/86400/2, 'H2': PJ.FC_DAY['H2']*1000/86400/2}          # kg/s to one unit at 4,400 kW
SHIP, VE, ARM, WT, T24, MR = 1.22e9, 4000., 904., math.radians(.6), 86400., 6.          # kg; m/s of the gas, assumed; m between the pods at bow (y 462) and stern (y -442); turn; s; oxygen to hydrogen by mass, assumed
JET = N(bow=462., stern=-442., n=8, each=5, tilt=20.)
CV = N(p=30., n={'O2': 8, 'H2': 40}, id={'O2': .0158, 'H2': .0209}, dn={'O2': 15, 'H2': 20}, pitch=1.5, set=180.); T30 = {'O2': 80.1, 'H2': 16.8}; TRIP = {'O2': (54.4, .15), 'H2': (13.8, 7.0)}          # cold vent: kPa in the tubes, tubes side by side, m bore, m between tubes on the shell, kPa it opens at; K at 30 kPa; freezing point K and kPa
CP = {'O2': 1.70, 'H2': 10.}; MU = {'O2': 1.95e-4, 'H2': 1.33e-5}
V_ = [(f'XV-32-{60+i}', f'{g} from the life {w} {t}, {s}, {n}', '', 40) for i, (g, w, t, s, n, k) in enumerate((g, w, T[k], s, n, k) for k, s in (('S', 'starboard'), ('P', 'port')) for g, w, T in (('Hydrogen', 'tank', HYT), ('Oxygen', 'drum', OXT)) for n in ('on the outlet', 'second'))]
SLOTV = [(f'RV-35-{3+i}', f'Flap of the slot behind SC1, {s}', 'nitrogen, oxygen', 500, 'pressure, 10 kPa', 'shut') for i, s in enumerate(('starboard', 'port'))]
VALVES = SLOTV+[(t, f'{m[0].upper()+m[1:]}', 'liquid '+m.split()[0].lower(), dn, 'nitrogen, spring', 'stays') for t, m, _, dn in V_]+[(f'XV-32-{68+i}', f'Cross line {g}, {s}', f'liquid {g}', 25, 'motor, battery', 'shuts') for i, (g, s) in enumerate((g, s) for g in ('hydrogen', 'oxygen') for s in ('starboard end', 'port end'))]
SLOT = N(dn=500, id=.495, od=.508, a=280., q=20., L=28., x=39.3, z=-42., K=.5+.3+.4+.25+1.5+1.)          # relief of the nitrogen slot behind SC1: DN, m, m2 of steel that oxygen can wet and kW/m2 (given by the lead), t of the spill; resistance of mouth, bellows, pipe, bend, flap, end
def slot():
    o = N(s=SLOT); o.m = SLOT.a*SLOT.q/CR.SAT['O2'][101][1]; A = lambda d: math.pi/4*d*d; o.can = {(dn, T): CR.flux(SLOT.K, 111.3, T)*A(d) for dn, d in ((400, .389), (500, .495)) for T in (120., 189., 300.)}; o.p = {(dn, T): o.m/(CR.flux(SLOT.K, 1., T)*A(d)) for dn, d in ((400, .389), (500, .495)) for T in (120., 189.)}; o.t = SLOT.L*1000/o.m/60; o.E = .02*7850*380*(189-90)/1e6; o.first = o.E*1e3*SLOT.a/CR.SAT['O2'][101][1]/1000; o.peak = 150*SLOT.a/CR.SAT['O2'][101][1]
    check(o.can[500, 189.] >= o.m, 'Relief of the slot behind SC1: one pipe DN 500 at 10 kPa, kg/s', f'{o.can[500, 189.]:.1f} of {o.m:.1f}'); return o
def runs():
    """[(system, tag, outside m, points)]: own feeds of the fuel cells, cross lines"""
    o = []
    for k, s in ((1, 'S'), (-1, 'P')):
        q = lambda *P: [(k*x, y, z) for x, y, z in P]; xo = 30. if k > 0 else 29.; xt = 29.
        o += [('liquid oxygen', f'FE-32-{s} life drum {OXT[s]} to pump', .1016, q((xt, -283.9, -35.1), (30.4, -283.9, -35.1), (30.4, -280.3, -35.1), (30.4, -280.3, -35.72), (xo, -280.3, -35.72), (xo, -279.0, -35.72))),
              ('liquid hydrogen', f'FE-32-{s} life tank {HYT[s]} to pump', .1016, q((58.5, -251.75, -33.4), (58.5, -248.5, -33.4), (44.3, -248.5, -33.4), (44.3, -214., -33.4), (44.3, -214., -30.2))),
              ('liquid oxygen', f'BK-32-{s}1 boiler, oxygen in', .0424, q((xo, -279.6, -35.72), (32., -279.6, -35.72), (32., -280.4, -35.72), (32., -280.4, -35.5))), ('oxygen gas', f'BK-32-{s}1 boiler, gas back to {OXT[s]}', .0424, q((32., -280.4, -35.3), (32., -279.75, -35.3), (32., -279.75, -21.6), (29., -279.75, -21.6))),
              ('liquid hydrogen', f'BK-32-{s}3 boiler, hydrogen in', .0424, q((52., -248.5, -33.4), (52., -247.3, -33.4), (52., -247.3, -35.2))), ('hydrogen gas', f'BK-32-{s}3 boiler, gas back to {HYT[s]}', .0424, q((53., -247.3, -35.2), (53., -247.3, -32.9), (58.5, -247.3, -32.9), (58.5, -251.75, -32.9)))]
        o.append(('oxygen vent', f'RS-35-{s} relief of the slot', SLOT.od, q((39.3, -302., -42.), (39.3, -288.5, -42.), (38.6, -288.5, -42.))))
    return o+[('liquid oxygen', 'CX-32 cross line, oxygen', .089, [(1.2, -186.65, -43.35), (-1.2, -186.65, -43.35)]), ('liquid hydrogen', 'CX-32 cross line, hydrogen', .089, [(44.6, -192., -30.2), (44.6, -192., -50.), (-44.6, -192., -50.), (-44.6, -192., -30.2)])]
def bubble(g, T, d=PORE): s0, tc, n = SIG[g]; return 4*s0*(1-T/tc)**n/d          # Pa
def mesh_loss(g, m, area, rho):
    v = m/rho/area; M = MESH; Re = rho*v/(MU[g]*M.a**2*M.D); return (M.al/Re+M.be)*M.Q*M.B*rho*v*v/(M.eps**2*M.D)
def chan(g, m, wet=1.):
    """Pa lost between liquid and pump suction of the channel if one channel carries all and only `wet` m of its mesh touch liquid"""
    w, d, L = CH[g]; rho = CR.SAT[g][101][2]; v = m/rho/(w*d); D = 2*w*d/(w+d); Re = rho*v*D/MU[g]; f = .316/Re**.25 if Re < 1e5 else .018; return mesh_loss(g, m, w*wet, rho)+f*L/D*rho*v*v/2+rho*v*v/2
def omega(g, orf): h, vfg, T = CR.SAT[g][401][1], 1/CR.SAT[g][401][3]-1/CR.SAT[g][401][2], CR.SAT[g][401][0]; return .9*h*1000/vfg/math.sqrt({'O2': 1.70, 'H2': 14.}[g]*1000*T)*NG.KD2*orf*1e-6
def tube(g, m, p1, T1=None):
    """kPa at the end of one tube of the cold vent, gas all the way"""
    d, L = CV.id[g], calc_len(g); R = {'O2': .2598, 'H2': 4.124}[g]; T = T30[g]+15; G = m/(math.pi/4*d*d); x = (p1*1000)**2-.025*L/d*G*G*R*1000*T; return math.sqrt(x)/1000 if x > 0 else 0.
AREA = {'O2': 861., 'H2': 6196.}
def calc_len(g): return AREA[g]/CV.pitch/CV.n[g]
@functools.lru_cache(None)
def calc():
    c = CR.calc(); T = {t.tag: t for t in c.T}; o = N(T=T); S = CR.SAT; o.g = {}
    # propellant of the turn, set S struct_turn.py gives 504 t with 840 m between the forces; round number of the lead: 500 t to start, 500 t to stop
    o.round, o.rate = 1000., 500e3/T24; o.jet = {'O2': o.rate*MR/(MR+1), 'H2': o.rate/(MR+1)}; o.force = o.rate*VE/2/1000
    for g, tk in (('O2', OXT), ('H2', HYT)):
        t = T[tk['S']]; rho = S[g][101][2]; q = o.g[g] = N(V=t.V, rho=rho, full=t.V*.95*rho/1000, cell=FCF[g], jet=o.jet[g]/2); q.one, q.two, q.top = q.cell, 2*q.cell, 2*q.cell+q.jet
        q.bp = {p: bubble(g, S[g][p][0]) for p in (101, 376)}; q.lim = min(q.bp.values())/SAFE; q.loss = {n: chan(g, m) for n, m in (('one', q.one), ('two', q.two), ('top', q.top))}
        a, b = .001, 50.
        for _ in range(60): m = (a+b)/2; a, b = (m, b) if chan(g, m) < q.lim else (a, m)
        q.most = a; q.up = q.bp[101]/rho/9.81; q.wick = q.bp[376]
        q.low, q.last = t.V*LOW[g]*rho/1000, t.V*LAST*rho/1000; q.turn = o.round*1000*(MR if g == 'O2' else 1)/(MR+1)/1000/2          # t of one drum: least with no weight, last with the turn, one round
        q.day = q.cell*86.4; q.days0 = (q.full-q.low)/q.day; q.days1 = (q.full-q.turn-q.last)/q.day; q.days2 = (q.full-2*q.turn-q.last)/q.day
        q.lock1, q.lock2 = (max(q.low+q.turn/2, q.last+q.turn)+q.day*14)/(t.V*rho/1000), (max(q.low+1.5*q.turn, q.last+2*q.turn)+q.day*14)/(t.V*rho/1000)
        q.boil = {'O2': (FCF['O2']/rho*S[g][101][3]*1.2, 213.), 'H2': (FCF['H2']/rho*S[g][101][3]*1.2, 446.)}[g]; q.kw = q.boil[0]*q.boil[1]
        q.dpdT = (S[g][101][0]-T30[g]); q.sub = 2. if g == 'O2' else .7; q.npsh = {'O2': 10.8, 'H2': 30.}[g]*q.sub; q.cool = q.cell*CP[g]*q.sub; q.vent = q.cool/S[g][101][1]*1000; q.first = .5*t.V*S[g][101][3]*.2*S[g][101][1]/2./3600          # g/s; h that a boiler of 2 kW takes to lift half a drum of gas by 20 kPa
        q.under = (13.8*4/3*SUMP[g]*math.sqrt(2*5.9*SUMP[g]) if g == 'O2' else math.pi*SUMP[g]**2*(1.9*11.7-SUMP[g]/3))*rho/1000; check(q.under < .1*q.last, f'{"Oxygen" if g == "O2" else "Hydrogen"}: t that can stand under the sump, less than a tenth of what stays at the lowest level with the turn', f'{q.under:.1f} of {q.last:.0f}')          # strip at the lowest line of a drum, cap of a dished end with a radius of 1.9 r
        w, d, L = CH[g]; q.vch = (sum(CHL.values()) if g == 'O2' else NCH*L)*w*d; q.gasch = q.vch*S[g][101][3]*1.2; check(max(q.loss['two'], chan(g, q.one+q.jet)) <= q.lim, f'{"Oxygen" if g == "O2" else "Hydrogen"}: one mesh channel feeds both fuel cell units, or one unit and the pumps of the turn, Pa', f"{max(q.loss['two'], chan(g, q.one+q.jet)):.0f} of {q.lim:.0f}")
        r = c.R[tk['S'] if g == 'O2' else 'HT-32-1']; q.r = r; q.pass_ = omega(g, r.orf[1]); q.vr = S[g][401][2]/S[g][401][3]-1
    # cold vent: worst drum and the largest hydrogen tank
    o.cv = {}
    for g, tag, q0 in (('O2', 'OT-32-5', NG.calc().qd), ('H2', 'HT-32-1', c.R['HT-32-1'].cases[0][1])):
        t = T[tag]; h = S[g][101][1]; L = calc_len(g); v = o.cv[g] = N(tag=tag, L=L, all=L*CV.n[g], q={'sound': q0, 'lost': t.q_vac}); v.m = {k: q/h for k, q in v.q.items()}; k_ = 9. if g == 'O2' else 2.2; v.dT = {k: q*1000/t.A*(CV.pitch/2)**2/(2*k_*(.012 if g == 'O2' else .02)) for k, q in v.q.items()}
        a, b = 1e-6, 1.
        for _ in range(60): m = (a+b)/2; a, b = (m, b) if tube(g, m, 130.) > CV.p else (a, m)
        v.most = a*CV.n[g]; v.end = tube(g, v.m['sound']/CV.n[g], 40.)
    v = o.cv; check(all(v[g].most >= v[g].m['lost'] for g in v), 'Cold vent passes the vapour of a drum or tank that lost its vacuum, g/s', ', '.join(f"{v[g].m['lost']*1000:.0f} of {v[g].most*1000:.0f}" for g in v))
    # hydrogen tank, relief with liquid before the valve
    r = c.R['HT-32-1']; h, vr = S['H2'][401][1], o.g['H2'].vr; o.h2 = [(n, q, q/h, q/h*vr) for n, q, *_ in r.cases if q]+[('Fire, insulation gone', r.bare, r.bare/h, r.bare/h*vr)]; o.h2v = omega('H2', r.orf[1]); A5 = math.pi/4*.489**2*1e6; o.h2d = A5, omega('H2', A5)/NG.KD2*.62; o.big = [(n, math.sqrt(4*l/(omega('H2', 1.)/NG.KD2*.62)/math.pi)) for n, q, g_, l in o.h2]
    t = T['HT-32-1']; o.warm = t.V*.95*70.8*10.*(S['H2'][376][0]-20.27)/1000          # MJ
    # the turn
    o.a = lambda y: WT**2*abs(y+158.); al = WT/T24; o.t1 = 1/math.sqrt(al)/60; o.first = o.rate*o.t1*60/1000
    o.push = [(a, SHIP*a/1000, SHIP*a/VE, 3*math.sqrt(2*14/a)/60, SHIP*a/VE*3*math.sqrt(2*14/a)/1000, 1141*a*6.1**2/.0132, 70.8*a*11.5**2/.00195) for a in (.04, .001, .0002, .0001)]
    b, r_, hd = CR.DRUM.half, CR.DRUM.r, 0.; cyl = math.pi*r_**2*2*b; hd = (T['OT-32-5'].V-cyl)/2; o.lvl = (hd+cyl*(b+(CR.DRUM.y+284.6)*-1)/(2*b))/T['OT-32-5'].V if abs(CR.DRUM.y+284.6) < b else 1.          # part of a drum aft of its nozzles
    o.pumpkw = {g: o.jet[g]*2e6/S[g][101][2]/.5/1000 for g in o.jet}; return o
NOZ = [('Outlet, all nine, from P-222: as CAD has them', 'x of the drum', '-284.6; upper -285.6', '-34.5; -23.5', 'jacket 450'), ('Vent and relief, all nine: as CAD has them', 'x of the drum', '-284.6', '-22.3; -11.3', 'jacket 560'), ('New: cold vent in, all nine', 'x of the drum', '-283.9', 'top of the jacket', 'DN 25 in 60'), ('New: cold vent out, all nine', 'x of the drum', '-285.3', 'top of the jacket', 'DN 25 in 60'), ('New: branch of the mesh channel, OT-32-1 and -5', '29.2 to starboard; -29.2 to port', '-283.9', '-35.1', 'DN 40 in 102, on the outlet pipe'), ('New: gas back from the boilers, OT-32-1 and -5', '±29.0', '-279.75', '-21.6', 'DN 32, on the vent pipe')]          # places on the drums OT-32 for the 3D CAD set
def fittings():
    """rows of schedules/P_oxygen_drum_fittings.csv for the 3D CAD set"""
    o = calc(); R = [('tank', 'fitting', 'x', 'y', 'z', 'DN', 'length m', 'material', 'flow', 'where', 'state', 'note')]; a = lambda *r: R.append(r); FIN, PRO = 'final for CAD, concept', 'proposed, not decided'
    D = [(f'OT-32-{i+1}', x, -28.4) for i, x in enumerate((-29., -14.5, 0., 14.5, 29.))]+[(f'OT-32-{i+6}', x, -17.4) for i, x in enumerate((-21.75, -7.25, 7.25, 21.75))]; v, h = o.cv['O2'], o.cv['H2']; n = CV.n['O2']
    for t, x, z in D:
        top = round(z+CR.DRUM.rj, 2)
        a(t, 'cold vent, inlet from the vent pipe before the relief valve', x, -283.9, top, 25, .5, '316L', f"{v.m['sound']*1000:.1f} g/s, up to {v.m['lost']*1000:.0f} with the vacuum lost", 'nozzle through the jacket', FIN, 'throttle, filter and stop valve stand outside, over the drum'); a(t, 'cold vent, outlet to the vent pipe behind the relief valve', x, -285.3, top, 25, .5, '316L', 'the same', 'nozzle through the jacket', FIN, 'hole plate outside, holds 30 kPa')
        a(t, f'cold vent, {n} tubes side by side, wound round, {CV.pitch} m apart', x, CR.DRUM.y, z, CV.dn['O2'], round(v.all), '316L', f"{v.m['sound']*1000/n:.2f} g/s a tube", 'on the inner shell, in the vacuum', 'final: number and length; way of winding by CAD', 'welded along the shell so that heat gets in; no joint in the vacuum but welds')
    for t in ('OT-21-1', 'OT-21-2', 'OT-21-3'): a(t, 'cold vent, as on the drums', {'1': -26., '2': 0., '3': 26.}[t[-1]], -288.6, 28.9, 25, '', '316L', 'not calculated for the balls', 'nozzles beside the vent; tubes on the inner shell', 'not final', 'every oxygen tank gets one; sizes follow')
    for s, k in (('S', 1), ('P', -1)):
        t, x = OXT[s], 29.*k; w, d, _ = CH['O2']
        for nm, e in (('aft', (x, -294.6, -29.85)), ('forward', (x, -280.8, -29.85)), ('starboard', (x+5.9, -284.6, -29.85)), ('port', (x-5.9, -284.6, -29.85))): a(t, f'mesh channel, {nm}, upper end', *map(lambda q: round(q, 2), e), '', CHL[nm], '304L, mesh 325 x 2300 of 304L', f"{o.g['O2'].two:.2f} kg/s for the cells, {o.g['O2'].one+o.g['O2'].jet:.1f} with the thrusters", 'inside the drum, 20 mm off the shell', FIN, f'inside {w*1000:.0f} x {d*1000:.0f} mm, mesh toward the shell; all four end in the sump at the outlet')
        a(t, 'mesh channel, sump and tube through the outlet', x, -284.6, -34.5, 40, 1., '304L', f"{o.g['O2'].two:.2f} to {o.g['O2'].one+o.g['O2'].jet:.1f} kg/s", 'inside the outlet pipe', FIN, f'no new hole in the drum; sump {SUMP["O2"]:.2f} m over the outlet so that the main flow stays free, CAD 9df908e'); a(t, 'mesh channel outlet, branch of the outlet pipe before the tank valve', x+.225*k, -283.9, -35.1, 40, '', '304L in jacket 102 mm', 'the same', 'on the outlet pipe, under the drum', FIN, 'route FE-32-'+s+' starts here')
        for i in (1, 2): a(t, f'heating coil BK-32-{s}{i}', round((31.4+.6*i)*k, 1), -280.7, -35.7, 25, 2., 'tube nickel 200 in a copper block', f"{o.g['O2'].boil[0]*1000:.1f} g/s oxygen boils, 2 kW", 'in the room beside the drum, not on it', FIN+(', duty' if i == 1 else ', spare'), 'heat gets in with the gas: liquid from the pump boils in the block, the gas goes back into the drum. Stop valve on both sides: changed in the room, drum stays full')
        a(t, 'gas back from the coils, on the vent pipe before the relief valve', x, -279.75, -21.6, 32, '', '316L', f"{o.g['O2'].boil[0]*1000:.1f} g/s", 'on the vent pipe', FIN, '')
    for i, (x, y, r, L) in enumerate(((q[0], q[1], q[2], 0) for q in CR.PR['tanks'])):
        for k, j in ((1, i+1), (-1, i+4)):
            t = f'HT-32-{j}'; z = {0: 31.75, 1: 30.25, 2: 30.75}[i]; a(t, 'cold vent, inlet and outlet beside the vent', x*k, f'{y+.8} and {y-.8}', z, 40, .5, '316L', f"{o.T[t].q_vac/446.1*1000:.0f} g/s with the vacuum lost"+(f", {h.m['sound']*1000:.0f} with it good" if i == 0 else ''), 'nozzles through the jacket', PRO, 'HT-32-6 stands empty, gets it too'); a(t, 'cold vent, tubes 1.5 m apart', x*k, y, 0., CV.dn['H2'], round(o.T[t].A/CV.pitch), '316L', '', 'on the inner shell, in the vacuum', PRO, f'about {round(o.T[t].A/CV.pitch/100)} tubes of 100 m side by side')
    for s, k in (('S', 1), ('P', -1)):
        t = HYT[s]; w, d, _ = CH['H2']; a(t, 'mesh channels, four, upper ends at the middle of the tank', 58.5*k, '-252.5 +-11.3', 0., '', CH['H2'][2], '304L, mesh 325 x 2300 of 304L', f"{o.g['H2'].two:.2f} kg/s for the cells, {o.g['H2'].one+o.g['H2'].jet:.2f} with the thrusters", 'inside the tank, 20 mm off the shell', FIN, f'inside {w*1000:.0f} x {d*1000:.0f} mm; to the aft, forward, port and starboard wall; end in the sump, {SUMP["H2"]:.2f} m over the outlet')
        a(t, 'mesh channel outlet, branch of the outlet pipe before the tank valve', 58.5*k, -251.75, -33.4, 40, '', '304L in jacket 102 mm', 'the same', 'on the outlet pipe, under the tank', FIN, 'route FE-32-'+s)
        for i in (3, 4): a(t, f'heating coil BK-32-{s}{i}', round((50.7+.6*i)*k, 1), -247.3, -35.5, 25, 2., 'tube 316L in a copper block', f"{o.g['H2'].boil[0]*1000:.1f} g/s hydrogen boils, 2 kW", 'on the floor beside the tank, not on it', FIN+(', duty' if i == 3 else ', spare'), 'as for oxygen; explosion-proof; gas goes back by a tube through the outlet that ends 3 m inside the tank')
        a(t, 'gas back from the coils, branch of the outlet pipe', 58.5*k, -251.75, -32.9, 32, 5., '316L', f"{o.g['H2'].boil[0]*1000:.1f} g/s", 'on the outlet pipe', FIN, 'tube ends 3 m over the bottom of the tank, away from the mesh')
    return R
def write():
    import csv, os
    with open(f'{os.path.dirname(os.path.abspath(__file__))}/schedules/P_oxygen_drum_fittings.csv', 'w', newline='', encoding='utf-8-sig') as f: csv.writer(f).writerows(fittings())
def places():
    """where the pumps and evaporators of the fuel cell line stand: [(tag, what, hall, x, y, z underside, size x, y, z)]. A pump sits where the pipe from its life tank or drum ends and the line LF-24 or OF-24 begins; an evaporator at the four pipe ends under the hull, y 300"""
    o = []
    for k, s, u in ((1, 'S', 'A'), (-1, 'P', 'B')):
        o += [(f'FP2-32-{s}', f'Hydrogen pump of the line to fuel cell {u}, on a bracket at the manifold LH-32', 'Propellant hall', k*44.3, -214., -30.65, .8, .6, .9), (f'FPO-32-{s}', f'Oxygen pump of the line to fuel cell {u}, under the header LO-32', 'Lower oxygen room', 30. if k > 0 else -29., -279., -36.05, .8, .6, .9),
              (f'EVF-24-{s}', f'Evaporator for hydrogen and oxygen of fuel cell {u}, under the hull', 'Outside', k*75.3, 300.6, -16.7, 1.6, 1.2, 1.8)]
    return o
def equip(): return [(f'BK-32-{s}{i}', f'Boiler of the life drum, {n}, oxygen, 2 kW, {u}', 'Oxygen, lower', '0.5 x 0.4 x 0.6') for s, n in (('S', 'starboard'), ('P', 'port')) for i, u in ((1, 'duty'), (2, 'spare'))]+[(f'BK-32-{s}{i}', f'Boiler of the life tank, {n}, hydrogen, 2 kW, {u}', 'Propellant hall', '0.5 x 0.4 x 0.6') for s, n in (('S', 'starboard'), ('P', 'port')) for i, u in ((3, 'duty'), (4, 'spare'))]
def loads(): return [(t, n, '', 32, 2., 480, 3, 'life safety', 'A' if t[6] == 'S' else 'B', 'no') for t, n, *_ in equip()]
def points():
    P = []; a = lambda *r: P.append(r)
    for t, *_ in equip(): [a(t, *q) for q in (('on', 'DO', '', 'with the fuel cell pump, from the battery'), ('block temperature', 'AI', 'degC', 'over 60: off, hand reset'), ('second limiter', 'DI', '', 'own contact, no computer'), ('flow', 'DI', '', 'no flow for 2 s: off'))]
    for v in VALVES: a(v[0], 'order', 'DO', '', f'{v[5]} without power'); a(v[0], 'open and shut', 'DI', '', '')
    for s in 'SP':
        for g, T in (('oxygen', OXT), ('hydrogen', HYT)): [a(T[s], *q) for q in ((f'gas in the mesh channel, {g}', 'AI', '%', 'capacitance in the outlet; over 5: other unit takes over by the cross line, channel is wetted again'), ('mass in the drum', 'AI', 't', 'two of three; under the lock: tank valve to the engines shuts and stays shut'), ('pressure over boiling', 'AI', 'kPa', 'under 10: boiler on'))]
    return P
def open_points():
    o = calc(); return [('Mesh channels of four life tanks', 'P-241: by hand formulas. Mesh, seams and dirt need a test on the ground with liquid oxygen and hydrogen, and a test without weight.', 'Maker of the drums'), ('Cold vents', 'P-242: tubes on the shell inside the vacuum jacket of every drum and tank: the drums cannot get them later. Weight and the effect of real flow are not checked.', 'Maker of the drums')]
if __name__ == '__main__':
    import sheet; sheet.load(); o = calc(); write()
    for g, q in o.g.items(): print(g, {k: (v if not isinstance(v, float) else round(v, 4)) for k, v in vars(q).items() if k != 'r'})
    for g, q in o.cv.items(): print(g, vars(q))
    print({k: v for k, v in vars(o).items() if k not in ('T', 'g', 'cv')}); print(VALVES[:2])
