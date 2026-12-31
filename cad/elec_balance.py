"""Power balance of the ship after 31 December: cases, order of shedding, full push of the rear engines with the oxygen pumps OP-32, 72 h without any generator set, own supply of the two reactor cooling groups. Numbers only; the sheets are in elec_balance_draw.py.   run: python elec_balance.py prints the numbers and the checks"""
import math, functools, csv, os, elec_model as EM, elec_safety as SF, elec_diag as ED; from types import SimpleNamespace as N; from elec_model import SQ3
SCH = EM.SCH; f0 = lambda v: f'{v:,.0f}'
FULL = .95                       # a live generator set is loaded to this share at most when the shedding has ended, as in the table of E-712
# ---------------------------------------------------------------- oxygen pumps
OP = EM.OP; OP_KW = EM.OP_KW
def shaft(push):
    """kW at the shaft of one pump when it feeds its side at this part of full push: through 0, the 80 % point and the full point of set P"""
    r = OP['at80']/OP['shaft']/.8; b = (1-r)/.2; return OP['shaft']*push*(1-b+b*push)
def op_kw(push): return EM.op_kw(shaft(push))
def push_for(kw):
    """largest part of full push for kW that both pumps together may take, in steps of 5 %"""
    return max([p/100 for p in range(0, 101, 5) if 2*op_kw(p/100) <= kw] or [0])
GASM = 62.                       # kW, only at a push: water pump WP-35 5.5 and nitrogen fan NB-35 25 for the gas maker EV-35 of each side, list of set P
OPF = N(kva=OP_KW/OP['pf'], v2=4160., mpf=.88)      # drive: transformer inside, 13.8 kV to its cells; motor 4.16 kV, assumed power factor .88
OPF.amps = OPF.kva*1000/(EM.B.V_GEN*SQ3); OPF.mamps = OP['motor']/OP['eff']/OPF.mpf*1000/(OPF.v2*SQ3); OPF.cable = next(q for q in (('4/0', 260, .22), ('350', 345, .13), ('500', 420, .095)) if q[1] >= 1.25*OPF.mamps); OPF.heat = OP_KW-OP['motor']/OP['eff']; OPF.pick51 = 5*math.ceil(1.25*OPF.amps/5); OPF.inrush = 10*OPF.amps
OPW = {'A': [(22.5, -316., 67.9), (22.5, -316., 66.2), (22.5, -304.2, 66.2), (22.5, -304.2, -31.), (22.5, -296.6, -31.), (22.5, -296.6, -33.), (23.2, -296.6, -33.)], 'B': [(-23., -375., 67.9), (-23., -375., 65.4), (-25.5, -375., 65.4), (-25.5, -304.2, 65.4), (-25.5, -304.2, -31.), (-25.5, -296.6, -31.), (-25.5, -296.6, -33.)]}      # motor cables: under deck 6, down the void in front of the shield tank and through the wall into the lower oxygen room to the box of the motor
TRIP = [('Helium flow to the shaft seal low, 2 of 3 switches', 'OP-32-{k}M, flow A, B, C', 'low', 'by wire; suction valve shuts too, bottle holds the seal'), ('Helium pressure over the oxygen', 'OP-32-{k}M, pressure switch', 'under 100 kPa', 'the same'), ('Oxygen in the drain space', 'OP-32-{k}M, oxygen', 'over 23.5 %', 'by wire'), ('Flow in the drain space: inner seal leaks', 'OP-32-{k}M, flow switch', 'any', 'by wire'), ('Drain space cold', 'OP-32-{k}M, temperature', 'limit of set P', 'by wire'), ('Nitrogen in the motor casing', 'OP-32-{k}M, pressure', 'alarm under 50 Pa, lost: trip', 'by wire'), ('Bearing hot', 'OP-32-{k}M, bearings', 'alarm 85, trip 95 °C *', 'by wire'), ('Vibration', 'OP-32-{k}M, vibration', 'alarm 4.5, trip 7.1 mm/s *', 'by wire'), ('Winding hot', 'OP-32-{k}M, windings', 'alarm 130, trip 145 °C *', 'in the drive'), ('Lead of the reactor is dumped', 'IL-LD, set C, C-738', 'order to dump', 'by wire; ten days no start'), ('Speed', 'OP-32-{k}M, speed', 'over 110 %', 'in the drive, own channel'), ('Suction pressure low', 'PT at the pump', 'limit of set P', 'by wire'), ('Dump or fire signal of the oxygen room', 'GA-06-2, FACP', 'any', 'by wire, both pumps')]
NOSTART = [('Seal bottle', 'under 150 bar'), ('Helium bottles HB-32-1, -2', 'under 200 bar'), ('Cross line XV-32-42, -43', 'not shut, or their battery is low')]
# ---------------------------------------------------------------- field plates of the whole ship, crop lamps in turns
PLATE = N(w=5., cool=5.)               # W/m2 for all floors, mean of the ship: decided by the Captain on 31 December, our demand to the maker, a wish and not a finding. PUT THE MAKER'S NUMBER HERE. cool: most that the cooling carries, set M
PLATE_ROWS = (5., 10., 15., 20., 40.); LAMP_ON = 2/3; H_SET, T_SET, F_TRIP, F_REL = 3., 1., 57., 58.5      # share of the crop lamps that may burn at once, locked by wire; s of turning mass, s for a turbine to full load, Hz: trip of the sets, relay that sheds if the wire fails. All assumed
@functools.lru_cache(None)
def plate_area():
    """m2 of floor with field plates: rooms, corridors, stairs and halls of set A; the shield tank with its whole floor, not only the tunnel"""
    f = lambda v: float((v or '0').replace(',', '')); r = lambda n: list(csv.DictReader(open(f'{SCH}/{n}.csv', encoding='utf-8-sig'))); a = r('A_areas'); h = r('A_halls'); o = N(rooms=sum(f(q['All rooms']) for q in a), ways=sum(f(q['Corridors'])+f(q['Stairs, lifts']) for q in a), halls=sum(f(q['m²']) for q in h), tank=8904.-next(f(q['m²']) for q in h if q['Hall'].startswith('Shield'))); o.all = o.rooms+o.ways+o.halls+o.tank; return o
def plates_kw(w=None): return (PLATE.w if w is None else w)*plate_area().all/1000
def lamps(): return sum(l.kw*l.df for l in EM.model()['loads'] if (l.tag or '').startswith('GL-') and l.cls == 4)*EM.DIV
@functools.lru_cache(None)
def turns():
    """crop halls in three groups of nearly the same kW: [[hall, ...], ...], kW of each"""
    g = [[], [], []]; k = [0., 0., 0.]
    for l in sorted((l for l in EM.model()['loads'] if (l.tag or '').startswith('GL-') and l.cls == 4), key=lambda l: (-l.kw, l.tag)): i = k.index(min(k)); g[i].append(l.room); k[i] += l.kw*l.df*EM.DIV
    return g, k
def curve(kw, shed, wire=.3, dt=.01, end=4.):
    """one set of four lost: (s, Hz) when `shed` kW go off after `wire` s; the other sets rise from their share to full load in T_SET s"""
    cap = 3*base().g; p = 3*kw/4; r = (cap-p)/T_SET; f = 60.; X, Y = [0.], [60.]
    for i in range(int(end/dt)):
        t = i*dt; load = kw-(shed if t >= wire else 0.); want = load+(60.-f)*cap*.10; p = p+min(r*dt, max(-3*r*dt, min(cap, want)-p)); f = min(60., f+(p-load)/cap*60/(2*H_SET)*dt); X.append(t+dt); Y.append(f)
    return X, Y
def lost(kw, shed, wire=.3): return min(curve(kw, shed, wire)[1])
def push_kw(b, w=None): return b.raw-b.furn+b.op+b.gasm+plates_kw(w)-b.third
def limits():
    """W/m2 at which three sets pass 90 % after the shedding by wire: normal case with step 0, full push with steps 0 and 1"""
    b = base(); s = b.shed; k = plate_area().all/1000; return N(normal=(3*b.g*.9-(b.raw-b.third-s['0']))/k, push=(3*b.g*.9-(b.raw-b.furn+b.op+b.gasm-b.third-b.grow-s['1']))/k)
def hours_():
    """[(case, kW, step by wire, kW it takes)] with furnace and lamps on or off: the worst hour for the loss of a set"""
    b = base(); on = b.lamp*LAMP_ON; o = []
    for n, f_, l_ in (('furnace on, lamps two thirds', 1, 1), ('furnace on, no lamps', 1, 0), ('furnace off, lamps two thirds', 0, 1), ('furnace off, no lamps', 0, 0)): o.append(('Normal, '+n, b.normal-(1-f_)*b.furn-(1-l_)*on, '0', b.shed['0']-(1-f_)*b.furn-(1-l_)*on))
    for n, l_ in (('lamps two thirds', 1), ('no lamps', 0)): o.append(('Full push, '+n, push_kw(b)-(1-l_)*on, '0, 1', b.grow-(1-l_)*on+b.shed['1']))
    return o
# ---------------------------------------------------------------- cases
@functools.lru_cache(None)
def base():
    M = EM.model(); MV = M['MV']; F = {c: ED.flow(c) for c in ED.CASES}; s = {k: SF.shed_kw(k) for k in '01234'}; o = N(MV=MV, F=F, shed=s, normal=F['normal']['total'], furn=MV.furn, cool=sum(v.run for v in MV.cool.values()), hpd=EM.HPD['kw'], g=MV.gen_kw)
    o.raw = o.normal; o.lamp = lamps(); o.third = o.lamp*(1-LAMP_ON); o.pl = plates_kw(); o.normal += o.pl-o.third; s['0'] -= o.third; o.grow = s['0']-MV.furn; o.op = 2*OP_KW; o.gasm = GASM; o.op_real = 2*op_kw(1.); o.op80 = 2*op_kw(.8); o.smoke = 2*18.3/EM.DF_MOTOR*EM.DF_MOTOR; o.fvalve = 8*.75; o.fp = 2*EM.HALL_FP['kw']; o.jd = 600.
    o.counted = sum(l.kw*l.df for l in M['loads'] if l.cls == 1 and l.tag and l.tag.startswith(('FP-', 'MP-', 'SBP-')))*EM.DIV
    return o
STEPS = [('0', 'Arc furnace, tank cooling or hangar pumps; crop lamps, two groups of three;  fabrication, vehicle charging', '0.3 s', 'hard wire'), ('1', 'All other normal loads: sockets, lights of empty rooms, fore stores, cold bays. In a push together with step 0', '1 s; push 0.3 s', 'push: wire'), ('P', 'Push limiter: engines stop in pairs, port and starboard; both pumps slow down with them', '3 s', 'by itself'), ('2', 'Kitchens and laundries', '5 s', 'by itself'), ('3', 'Three of four chillers with their pumps', '15 s', 'by itself'), ('4', 'Rest of the essential loads, deck by deck', 'minutes', 'by hand')]
def run_case(kw, sets, parts, limit=FULL):
    """sheds in the order given until the live sets are under the limit: (kW left, [(step, kW)], % of the live sets)"""
    cap = sets*base().g; out = []
    for k, v in parts:
        if kw <= cap*limit+.5: break
        if k == 'P':
            free = cap*limit-(kw-base().op); p = push_for(max(0., free)); p = p if p >= .25 else 0.; new = 2*op_kw(p) if p < 1 else base().op; out.append(('P', base().op-new, p)); kw += new-base().op
        else: out.append((k, v, None)); kw -= v
    return kw, out, 100*kw/cap if cap else 0
@functools.lru_cache(None)
def cases():
    """[(case, what is on, kW asked, {sets lost: (kW, steps, %)}, % of three sets before anything is shed)]"""
    b = base(); s = b.shed; full = [('0', s['0']), ('1', s['1']), ('2', s['2']), ('3', s['3'])]; rest = [('0', b.grow), ('1', s['1']), ('2', s['2']), ('3', s['3'])]; push = [('0', b.grow+s['1']), ('P', 0), ('2', s['2']), ('3', s['3'])]
    L_ = [('Normal', f'everything, arc furnace {f0(b.furn)}', b.normal, full), ('Full push of the rear engines', f'both pumps {f0(b.op)}, pumps and fans of the gas makers {f0(b.gasm)}; furnace, tank cooling and hangar pumps locked out', b.normal-b.furn+b.op+b.gasm, push),
          ('Jump preparation', f'jump hall and energy halls: one fan each here, {f0(b.jd)} from TX-JD of the main turbines; furnace locked out', b.normal-b.furn, rest),
          ('Fire in a big hall', f'pumps are in the normal sum ({f0(b.counted)}); smoke fans {b.smoke:.0f} and valves {b.fvalve:.0f} added', b.normal+b.smoke+b.fvalve, full)]
    return [(n, w, kw, {i: run_case(kw, 4-i, p) for i in (0, 1, 2)}, 100*kw/(3*b.g)) for n, w, kw, p in L_]
def side_push():
    """side B lost as a whole at full push: its pump is dead with its board. All engines stop; then the other pump feeds nine of 18 over the cross line, sheet P-232"""
    b = base(); a = b.F['B lost']['total']+b.pl; return N(kw=a+OP_KW, pct=100*(a+OP_KW)/(2*b.g), kwA=a)
def dip(share, t=.3, h=3., f=60.): return max(0., share-1)*f/(2*h)*t          # Hz that the frequency falls in t seconds; h: seconds of energy in the turning mass at full load, assumed
# ---------------------------------------------------------------- 72 h without any set
LIFE = N(o2=2*(1541.6-642.9-81.1), h2=2*(953.7-107.1-76.7), old_h=45., old_o=360.)      # t in the two life drums OT-32-1, -5 and the two life tanks HT-32-2, -5, set P plumb_feed.py, P-241 to P-243: drums locked full; tanks at their lock of 62 %; less one round of the turn (1,500 t: one pod may be lost) and less the 5 % that cannot be drawn. Older: a marked reserve of 45 and 360 t
RES = N(h2=LIFE.o2/8, o2=LIFE.o2, keep_h2=0., keep_o2=0.)                       # t that the fuel cells can burn: oxygen is the limit; keep: nothing for the reactor cooling groups here, their 2.5 t and 20 t lie in other tanks: P-234
JET = 2*(7.5+18.5)      # kW, one oxygen and one hydrogen pump a side of the thrusters, motors of set P, P-244
BLOW = N(fore=83., aft=52., mf=90., ma=90., good=87., pumps=16.); BLOW.bad = 2*(BLOW.fore+BLOW.aft); BLOW.free = (1-.7**3)*BLOW.bad; BLOW.free1 = (1-.7**3)*(BLOW.bad-BLOW.fore); BLOW.all = 4*(BLOW.mf+BLOW.ma)      # set M, 31 December: kW running at 35 and 30 kg/s, motors, and four at 25 and 20 kg/s with a good board, CAD model 3412002; pumps of their closed water loops, one of two a side, 8 kW each; what 70 % speed frees in four bays, and in three with one fore bay at full
NCF_ON, DUMP = 20., [('Emergency blowers of the lead exchangers, one a bay, full speed', BLOW.bad), ('Their water pumps, one of two on each side', BLOW.pumps), ('Nitrogen fan under the cistern', 33.), ('Lead pump for the cooler RCL, one of two', 13.), ('Floor fan OXF-32-L', 3.75), ('Feed pumps and boilers of the fuel cells', 10.), ('Turn: watch over the axis, for months *', 2.)]      # kW after a dump with lost plates; the first 20 kW of the nitrogen fan are in the load list already
@functools.lru_cache(None)
def after_dump():
    """hour by hour on ONE fuel cell unit after a dump with lost plates: rows (name, kW in each span), sums, tonnes"""
    d, M, D = dark(), EM.model(), EM.DIV; c1 = lambda f: sum(l.kw*l.df for l in M['loads'] if l.cls == 1 and f(l))*D; T_ = lambda *t: (lambda l: bool(l.tag) and l.tag.startswith(t)); o = N(span=[(0, 1), (1, 2), (2, 4), (4, 26), (26, 72), (72, 120), (120, None)])
    data, fp = c1(T_('EQ-', 'RK-')), c1(T_('FP-', 'MP-', 'SBP-')); lamp = c1(lambda l: l.kind in ('em', 'light', 'clight', 'slight', 'exit', 'socket', 'csocket')); all6 = lambda v: [v]*7
    o.rows = [('Air for people: scrubbers, supply and return fans', all6(d.air-d.fcp+d.keep_f)), ('Heating water', all6(d.keep_h)), ('Lamps, signs, sockets', all6(lamp)), ('Data, bridge, control', all6(data)), ('Doors, valves, alarms, gas, stairs, heaters of thruster pods and relief valves', all6(d.c1-fp-lamp-data-NCF_ON*D-22.*D)), ('Heaters of the four dump valves, until the lead is out', [22.*D]+[0.]*6), ('Cooling of the fuel cells', all6(d.fcp)), ('Critical: medbay, food, water, telecom', all6(d.c2-d.air)), ('Reactor and generator auxiliaries', [d.aux]*5+[0., 0.])]+[(n, [0. if n.startswith(('Emerg', 'Their')) and i in (0, 6) else kw for i in range(7)]) for n, kw in DUMP]+[('Pumps of the thrusters, start of the turn, 24 h', [0., 0., JET, JET, 0., 0., 0.])]
    o.sum = [sum(r[1][i] for r in o.rows) for i in range(7)]; F = EM.FC_EFF*SF.H2_KWH; o.t = [kw*(b-a)/F/1000 for kw, (a, b) in zip(o.sum, o.span[:6])]; o.day = o.sum[6]*24/F/1000; o.h2 = min(RES.h2-RES.keep_h2, (RES.o2-RES.keep_o2)/8); o.days = 5+(o.h2-sum(o.t))/o.day
    o.two = 5+(o.h2-LIFE_ROUND/8-sum(o.t))/o.day; o.old = 5+(min(LIFE.old_h-2.5, (LIFE.old_o-20.)/8)-sum(o.t))/o.day; return o
def alone():
    """days on both fuel cells if nobody acts, until the oxygen for the cells is used up: nothing off; step 1 h only; and step 4 at 24 h or 72 h; latest day for step 4 that still gives 30 days"""
    d = dark(); E = min(d.free_h, d.free_o/8)*EM.FC_EFF*SF.H2_KWH*1000; f = lambda x: (x+(E-d.all-(x-1)*d.mid)/d.hold)/24
    return N(all=E/d.all/24, one=(1+(E-d.all)/d.mid)/24, h24=f(24), h72=f(72), last=(E-d.all+d.mid-720*d.hold)/(d.mid-d.hold)/24)
LIFE_ROUND = 2*642.9      # t of oxygen for one more start and stop of the turn, set P
LIFE2 = ('AC-', 'CF-', 'CTO', 'CVP', 'CMP', 'AD-', 'GAN', 'FCP', 'NH3P', 'BP-', 'PDP', 'H2C', 'FAN', 'RT', 'CRAH', 'FCU')      # class 2 machines that keep people alive: air, cooling of the fuel cells and of the data rooms, water, doors
@functools.lru_cache(None)
def dark():
    b = base(); M = EM.model(); D = EM.DIV; o = N(); by = lambda c, f=lambda l: True: sum(l.kw*l.df for l in M['loads'] if l.cls == c and f(l))*D; o.c1 = by(1); o.c2 = by(2); o.air = by(2, lambda l: bool(l.tag) and l.tag.startswith(LIFE2)); o.fcp = by(2, lambda l: bool(l.tag) and l.tag.startswith(('FCP', 'NH3P-E'))); o.aux = 2*b.MV.aux; o.all = b.F['both lost']['total']; o.ups = sum(u.kw for u in M['U'].values()); o.min = min(min(u.smins.values()) for u in M['U'].values()); o.max = max(max(u.smins.values()) for u in M['U'].values()); o.inst = sum(2*u.installed for u in M['U'].values()) if False else sum(2*u.cabinets*110 for u in M['U'].values()); o.fire = b.counted
    s = b.shed; o.chill = s['2']+s['3']; o.life = o.c1-o.fire+o.air; o.core = o.c1-o.fire+o.c2+o.aux; o.mid = o.all-o.chill; o.keep_f = by(3, lambda l: bool(l.tag) and l.tag.startswith(('SF', 'RF'))); o.keep_h = by(3, lambda l: bool(l.tag) and l.tag.startswith('HHWP')); o.keep = o.keep_f+o.keep_h; o.hold = o.core+o.keep; o.late = o.hold-o.aux+sum(k for _, k in DUMP)-NCF_ON*D-22.*D      # fans and heating water stay on when step 4 goes off; after a dump the auxiliaries of reactor and sets go off at 72 h
    # stages: (from h, to h, kW, name, what is off)
    o.st = [(0., 1., o.all, 'All that is essential', 'Class 4 is off. The crew starts a set again'), (1., 24., o.mid, 'Chillers down', 'Steps 2 and 3: kitchens, laundries, three of four chillers'), (24., 72., o.hold, 'Life safety, critical, fans', 'Step 4 but for fans and heating water. No fire pump runs')]
    F = EM.FC_EFF*SF.H2_KWH; o.st = [(a, e, kw, n, w, kw*(e-a)/F/1000) for a, e, kw, n, w in o.st]; o.h72 = sum(q[-1] for q in o.st); o.o72 = 8*o.h72; o.free_h = RES.h2-RES.keep_h2; o.free_o = RES.o2-RES.keep_o2
    left = min(o.free_h-o.h72, (o.free_o-o.o72)/8); o.left = left; o.after = {k: left*1000*F/kw/24 for k, kw in (('core', o.core), ('life', o.life))}; o.hours = {k: min(o.free_h, o.free_o/8)*1000*F/kw for k, kw in (('all', o.all), ('core', o.core), ('life', o.life))}; o.all72 = o.all*72/F/1000; return o
# ---------------------------------------------------------------- supply of the two reactor cooling groups
RG = {'N': N(room='06RP06', side='B', way=[(-21.6, -317.6, 67.9), (-21.6, -317.6, 66.2), (-20.8, -317.6, 66.2), (-20.8, -304.8, 66.2), (-20.8, -304.8, 34.0), (-20.8, -328.0, 34.0), (-15.9, -328.0, 34.0), (-15.9, -331., 34.0)], hx=(-14.25, -330.), sh=(-14.25, -332.35), word='port'), 'S': N(room='06RS03', side='A', way=[(21., -376., 67.9), (21., -376., 66.2), (21., -388.35, 66.2), (21., -388.35, 34.0), (21., -362.6, 34.0), (14.2, -362.6, 34.0), (14.2, -361.6, 34.0)], hx=(22.9, -360.), sh=(12.5, -361.), word='starboard')}
RGP = N(loop=(4, 11.0/4, 3.7), stir=(2, 16.1/2, 11.), fc=25., cab=10, kwh=110., need72=250., bus=650., charger=60., inv=.96, h2=1.08, o2=8.58)      # pumps of one group (number, kW at the motor, motor): set M, mech_decay.py, sheet M-249; 72 h of energy at the speed that follows the heat; fuel for 30 days at 50 %
RGP.kw = RGP.loop[0]*RGP.loop[1]+RGP.stir[0]*RGP.stir[1]; RGP.bat = RGP.cab*RGP.kwh; RGP.aux = 2.25; RGP.need72 += 72*RGP.aux      # blower BL-15 0.25 kW, heaters of EV-15 2 kW on each battery bus: set P, P-234
def passages():
    """lamps of the passages through the deep walls, list of set A: [(tag, doors, m, x, y, z, side, class)]. A lock with a door at each end has one lamp"""
    H = 'Class I, Div. 2, Group B, T1'; P = [('D-23-203', 2.4, 6., -420., 0., ''), ('D-30-02', 2.4, 6., -420., -28., ''), ('HD-23-1', 2.4, 83., -369.2, 0., ''), ('HD-13-1', 3.9, 16.97, -388., 40., ''), ('HD-23-3', 3.9, 60., -304., 0., H), ('HD-23-12', 3.9, 17., -388., 0., ''), ('HD-35-2', 3.9, 19.96, -388., -48., '')]; TW = {'D-23-203': 'D-23-204', 'D-30-02': 'D-30-03', 'HD-23-1': 'HD-23-2', 'HD-23-3': 'HD-23-4', 'HD-23-12': 'HD-23-13', 'HD-35-2': 'HD-35-1'}
    o = [(t, m, x, y, z, 'A', c) for t, m, x, y, z, c in P]+[(TW[t], m, -x if t != 'HD-35-2' else -19.6, y, z, 'B', c) for t, m, x, y, z, c in P if t in TW]+[(n, 3., k*39., -297.3, z, 'AB'[k < 0], H+'; clean for oxygen') for z, a in ((24., (('HD-17-1, 4', 1), ('HD-17-2, 5', -1))), (-36., (('HD-32-1, 6', 1), ('HD-32-2, 7', -1)))) for n, k in a]
    return [(f'LP-PSG-{i+1}', *q) for i, q in enumerate(o)]
PSG = N(w=15., lm=1500., h=2.2)      # one lamp: W, lumen, m from the lamp to the floor, assumed
def psg_lux(m): I = PSG.lm/math.pi; return I/PSG.h**2, I*PSG.h**2/(PSG.h**2+(m/2)**2)**2      # under the lamp and at the end of the passage, direct light only
def visit():
    """a visit to the reactor hall: no set runs, fuel cells carry the ship. Half of what is left beside the 72 h and the reactor cooling: Captain"""
    d = dark(); F = EM.FC_EFF*SF.H2_KWH; q = min(LIFE.old_h-2.5-d.h72, (LIFE.old_o-20.-d.o72)/8); o = N(set_h=q, use=q/2); o.h = {k: o.use*1000*F/kw for k, kw in (('all', d.all), ('mid', d.mid), ('core', d.core))}; return o
def rg():
    """{group: length of the way, drop, hours}"""
    o = {}
    for g, q in RG.items():
        L_ = sum(math.dist(a, b) for a, b in zip(q.way, q.way[1:]))+12.; r = {'12': 5.31, '10': 3.34}; ia = lambda kw: kw*1000/.88/(480*SQ3*.82); o[g] = N(m=L_, i1=ia(RGP.loop[1]), i2=ia(RGP.stir[1]), vd1=100*SQ3*ia(RGP.loop[1])*L_/1000*r['12']*.82/480, vd2=100*SQ3*ia(RGP.stir[1])*L_/1000*r['10']*.82/480, full=RGP.bat*.8/(RGP.kw/RGP.inv+RGP.aux), both=RGP.bat*.8/(RGP.kw/RGP.inv+RGP.aux-RGP.fc), charge=RGP.bat*.8/(RGP.charger*.94))
    return o
def apart():
    """least distance between the two ways and between their rooms, m"""
    from shapely.geometry import LineString; import numpy as np; P = {g: np.array([np.array(a)+(np.array(b)-np.array(a))*t for a, b in zip(q.way, q.way[1:]) for t in np.linspace(0, 1, 60)]) for g, q in RG.items()}; d = np.linalg.norm(P['N'][:, None]-P['S'][None], axis=2).min(); return float(d), EM.room(RG['N'].room).fp.distance(EM.room(RG['S'].room).fp)
def runs():
    import route as R; return [R.run(f'reactor cooling {g}', f'RCW-{g}', q.way, w=.2, h=.2) for g, q in RG.items()]+[R.run('motor cable of the oxygen pumps', f'MV-OP-{s}', p, w=.2, h=.2) for s, p in OPW.items()]+[R.run('field plates of the lead halls '+t[4], t, p, w=.36, h=.12) for t, p in __import__('elec_strings').ways().items()]+[R.run('small thrusters '+w.side, t, w.pts, dia=.06) for t, w in __import__('elec_thrust').WAY.items()]
def points():
    o = []; a = lambda *r: o.append(r)
    for s, k in (('A', 1), ('B', 2)):
        t = f'OP-32-{k}'; a(f'52-OP-{s}', f'{t}: breaker on MSG-{s} closed', 'DI', '', 'two contacts: interlock IL-23-1 and power management'); a(f'52-OP-{s}', f'{t}: free to close', 'DO', '', 'only with four sets on, tie closed, furnace, tank cooling and hangar pumps open'); a(f'VSD-{t}', f'{t}: speed asked', 'network', '%', 'from the engine controls, limited by the power management'); a(f'VSD-{t}', f'{t}: kW, speed, fault', 'network', '', ''); a(f'VSD-{t}', f'{t}: safe stop', 'BI', '', 'hard wire of the trips, E-715'); a(f'VSD-{t}', f'{t}: runs', 'BI', '', 'to the start permit of the engines of its side')
    a('SHP-29-1', 'Heat pump of the shield tank may run', 'DO', '', 'only while arc furnace, hangar pumps and oxygen pumps stand: IL-23-1, and four sets on or three with the sets under 85 %')
    a('PMS-F', 'Only fuel cells run: steps 2 and 3 go off in', 'network', 'min', 'by itself 60 min after the last set, own clock and contacts at both units; P1 10 min before; a person at the panel can hold it for 60 min, once; not while the blowers of the lead exchangers run fast'); a('PMS-F', 'Step 4 goes off in', 'network', 'h', 'by order, or by itself after 72 h; P1 10 min before; a person at the panel can hold it for 24 h *, once'); a('PMS-1', 'ONE fuel cell unit alone carries the ship', 'DI', '', 'by wire from the breakers of both units'); a('PMS-1', 'One unit alone and a fire: supply and return fans, lifts F2 and A2, compressor AC-13-2, sockets of the machine rooms and cold rooms off', 'DO', '', 'PMS-1 and FAX-FP-2 in one line of relays, for 1 h; blowers by bay, rule on C-740; not with two units or with a generator set'); a('PMS-1', 'One unit alone, no fire: supply and return fans 90 %, compressor AC-13-2 off', 'DO', '', 'supply and return alike; a fan unit goes back to full over 1,000 ppm in its return air; AC-13-2 starts under 600 kPa')
    a('PMS-P', 'Push permit', 'DO', '', 'four sets on, tie closed, load under 85 % without the pumps'); a('PMS-P', 'Push limit', 'network', '%', 'step P of the shedding'); a('PMS-P', 'A generator set lost during a push', 'BI', '', 'by wire from the four generator breakers: steps 0 and 1 in 0.3 s'); a('PMS-P', 'Safe stop of the push: wire failed and under 58.5 Hz', 'DO', '', 'second way only; both pumps alike')
    a('CLK-CROP', 'Crop lamps: groups 1, 2, 3 on', 'BI', '', 'contacts of the feeders GL on four substations; two groups on hold the third one open, by wire'); a('CLK-CROP', 'Crop lamps: order of the groups', 'DO', '', 'from the clock of set C, 16 h on and 8 h off')
    for g in RG: r = f'RCB-{g}'; a(r, f'Reactor cooling group {g}: battery charge', 'network', '%', 'under 90 %: no start of the reactor'); a(r, f'Reactor cooling group {g}: ready', 'BI', '', 'battery, fuel cell, all drives and cables tested: start permit of the reactor, by wire'); a(f'FCR-{g}', f'Fuel cell 25 kW of group {g}: ready, runs', 'BI', '', ''); a(f'FCR-{g}', f'Hydrogen in room {RG[g].room}, 3 sensors', 'AI', '% LEL', 'alarm 10, valves shut 25'); a(f'RCP-{g}', f'Loop pumps {g}1 to 4 and stirrers: run, speed, amps', 'network', '', 'start by themselves when the reactor has stopped and there is no gravity or a loop flows under 5 kg/s')
    return o
LOCKP = [('52-OP-A', 'Oxygen pump OP-32-1, starboard', 'MSG-A, deck 6 aft'), ('52-OP-B', 'Oxygen pump OP-32-2, port', 'MSG-B, deck 6 aft')]
def files(write_csv):
    b = base(); d = dark(); r = []
    for n, w, kw, q, p3 in cases():
        for i in (0, 1, 2): k, st, pc = q[i]; r.append([n, 4-i, round(kw), ' '.join(x[0] for x in st) or 'none', round(k), round(pc, 1), next((f'{100*x[2]:.0f}' for x in st if x[0] == 'P'), '100' if 'push' in n else '')])
    write_csv('E_balance', ['case', 'generator sets on', 'kW asked', 'steps shed', 'kW after', '% of the live sets', 'push %'], r); write_csv('E_passage_lamps', ['tag', 'door', 'passage m', 'x', 'y', 'z floor', 'side', 'W', 'lux under', 'lux end', 'hazard'], [[t, n, m, x, y, z, sd, PSG.w, *map(round, psg_lux(m)), c] for t, n, m, x, y, z, sd, c in passages()]); write_csv('E_dark72', ['from h', 'to h', 'kW', 'state', 'what is off', 't hydrogen'], [[a, e, round(kw), n, w, round(t, 2)] for a, e, kw, n, w, t in d.st]); write_csv('E_op32', ['trip', 'sensor', 'limit', 'how'], [[t, s_.replace('{k}', '1')+'; '+s_.replace('{k}', '2'), l, h] for t, s_, l, h in TRIP]); write_csv('E_reactor_cooling', ['group', 'room', 'way m', 'x', 'y', 'z'], [[g, q.room, round(rg()[g].m), *p] for g, q in RG.items() for p in q.way])
def checks(ok):
    b = base(); C = {q[0]: q for q in cases()}; p = C['Full push of the rear engines'][3]; ok(p[0][2] < 100*FULL and not p[0][1], 'full push with four sets'); ok(not any(x[0] == 'P' for x in p[1][1]) and p[1][2] <= 100*FULL, 'full push with one set lost'); ok(all(100*(k-v)/3/b.g <= 90. for _, k, _, v in hours_()), 'one set lost: over 90 % after the shedding by wire'); ok(all(lost(k, v) > F_REL for _, k, _, v in hours_()), 'frequency under the relay'); ok(max(turns()[1])-min(turns()[1]) < .02*sum(turns()[1]), 'groups of crop halls are not alike'); ok(all(q[3][i][2] <= 100*FULL+.1 for q in C.values() for i in (0, 1, 2)), 'a case is over the limit of the sets'); d = dark(); ok(d.h72 < d.free_h and d.o72 < d.free_o, 'fuel for 72 h'); ok(all(v.vd2 < 5 and v.vd1 < 5 for v in rg().values()), 'drop of the reactor cooling cables'); ok(apart()[0] > 20., 'ways of the two reactor cooling groups'); ok(all(EM.room(q.room).type == 'Stores' for q in RG.values()) and all(EM.room(r).type == 'Stores' for r in OP['rooms'].values()), 'rooms of the drives and of the cooling groups'); ok(EM.model()['MV'].cable['OP A'].amp > 1.25*OPF.amps, 'cable of the oxygen pumps')
def open_points():
    b = base(); d = dark(); C = cases()[1]; return [
        (f'Oxygen pumps OP-32-1 and 2: {OP["motor"]:,.0f} kW each on 13.8 kV, {f0(b.op)} kW from the boards', f'With one generator set lost full push stays: steps 0 and 1 take {f0(b.grow+b.shed["1"])} kW off in 0.3 s and three sets carry {f0(C[3][1][0])} kW, {C[3][1][2]:.0f} %. With two sets lost the push falls to {100*next(x[2] for x in C[3][2][1] if x[0] == "P"):.0f} %. Furnace, tank cooling and hangar pumps are locked out during a push of about {OP["run_h"]:.0f} h. Efficiencies of motor, drive and transformer are assumed', 'Engine designer: may the engines run at part push, or must they stop in pairs? Maker of the pump: shaft seal with helium at 7.7 kNm and 1,790 turns a minute'),
        ('The aft tie must be closed for a push', f'Side B with its pump takes {f0(b.F["normal"]["MSG-B"].kw-b.furn+OP_KW)} kW and has one set of {f0(b.g)} kW left when the other is lost. With the tie closed the four sets help each other. A fault on one board then pulls the voltage of both down until the tie opens in 0.1 s. The boards stand the fault current with four sets and the tie closed', 'Lead: agree'),
        (f'Rooms of the drives and of the reactor cooling: {OP["rooms"]["A"]}, {OP["rooms"]["B"]}, {RG["N"].room}, {RG["S"].room}', 'All four are Stores on deck 6 aft. 2 h walls round each; in the two rooms of the reactor cooling also a wall between battery and fuel cell', 'Architecture: change the four rooms. Mechanical: '+f'{OPF.heat:.0f} kW of heat of each drive during a push, about 25 kW of each fuel cell. Plumbing: hydrogen and oxygen lines DN 25 to the two fuel cells. Structure: sleeves 0.30 x 0.30 in deck 6 and in the hull under it at z 62 to 63'),
        ('Loop pumps of the reactor cooling: no place in set M', 'This set takes them in the cold pipes between the roof of the reactor hall and the shield tank, z 33 to 35, beside the head of each shaft, where the pipe is coldest and the hall below may be full of steam', 'Mechanical: agree, or give the places'),
        (f'All four sets lost: {d.h72:.1f} t of hydrogen and {d.o72:.0f} t of oxygen in 72 h', f'The life drums and tanks of set P give {RES.h2:.0f} t and {RES.o2:.0f} t. The reactor cooling has its own 2.5 t and 20 t in other tanks, P-234. {d.left:.0f} t of hydrogen is left after 72 h: {d.after["core"]:.0f} days of life safety and critical loads, or {d.after["life"]:.0f} days of life safety with air alone', 'Owner: the rule that the engines never take the life drums. Set P: lock drawn, P-243')]
if __name__ == '__main__':
    import sheet as K; K.load(); b = base(); print({k: (round(v) if isinstance(v, float) else v) for k, v in vars(b).items() if isinstance(v, (int, float, dict)) and k != 'F'}); print('OP', round(OP_KW), round(op_kw(1)), round(op_kw(.8)), vars(OPF), EM.model()['MV'].cable['OP A'], EM.model()['MV'].cable['OP B'], {s: round(sum(math.dist(a, c) for a, c in zip(p, p[1:]))) for s, p in OPW.items()})
    for q in cases(): print(q[0], round(q[2]), f'{q[4]:.1f}', {i: (round(v[0]), [(x[0], round(x[1]), x[2]) for x in v[1]], round(v[2], 1)) for i, v in q[3].items()})
    print(vars(side_push())); d = dark(); print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in vars(d).items()}); print({g: vars(v) for g, v in rg().items()}, RGP.kw, apart()); bad = []; checks(lambda c, m: c or bad.append(m)); print('BAD', bad)
