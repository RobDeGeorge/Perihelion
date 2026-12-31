"""Heat of the electrical plant. Turbine generators: water coolers on the condenser water of the aft chillers. Fuel cells: a loop of their own to a part of the forward radiators, on emergency power.
heat_list() = the only input from the electrical set: schedules/E_heat.csv, the full load loss of a generator from schedules/open_E.csv, the heat of the fuel cells from schedules/E_fuel_cells.csv and the extract of battery rooms from schedules/E_extract.csv. If one of them is missing the program stops."""
import csv, math, os, re, collections, basis as B
HERE = os.path.dirname(os.path.abspath(__file__)); SCH = os.path.join(HERE, 'schedules')
GEN_ROOMS = ('06RP04', '06RP07', '06RS04', '06RS07'); FC_ROOMS = ('24EP07', '24ES07')
HOST = {'06RP04': '06RP03', '06RP07': '06RP06', '06RS04': '06RS03', '06RS07': '06RS06'}      # generator rooms with sodium: no water in them, their fan coils stand in this store, M-246
FC_EFF, TO_WATER, FC_AIR = .55, .90, .01              # efficiency as in the electrical set; share of the generator loss that its water cooler takes; share of the fuel cell heat that reaches the room, the housings are cooled by the loop
FC_T, FC_NH3 = (70., 55.), (65., 50.)                 # degC, flow and return: cell loop, ammonia
LEAK_A, LEAK_CD, LEAK_P, H2_LIM, H2_MIX = 1.0, .8, 500., .04, 1.25      # hydrogen leak for the extract: hole in mm2, flow factor, kPa over the room; lower limit 4 %; factor for uneven mixing
CELL_KWH, GAS_WH = .9, .5                               # lithium iron phosphate: one battery cell, litres of gas it sets free per Wh when it fails (assumed)
T_HOLD, BUF_DT = 60., 15.                             # s until the panels have changed over; K the buffer may rise meanwhile
SEEN = {'06RC09': 11.3, '24EN119': 20.9, 'fuel cell': 3551.0}      # kW that the ducts were laid out with; a newer value within SAME keeps them, so that no run moves for a few per cent (rooms: closer())
SAME = .08
def keep(k, v):
    o = SEEN.get(k); return o if o and abs(v/o-1) <= SAME else v
def closer():
    """[(room, kW used here, kW the electrical set gives now)] where they differ"""
    v = {}
    for r in csv.reader(open(os.path.join(SCH, 'E_heat.csv'))):
        if r and r[0] in SEEN: v[r[0]] = round(float(r[1]), 1)
    v['fuel cell'] = max(float(r['heat kW']) for r in read_('E_fuel_cells.csv')); return [(k, SEEN[k], n) for k, n in v.items() if SEEN[k] and keep(k, n) != n]
def heat_list():
    o = {}; f = os.path.join(SCH, 'E_heat.csv')
    if os.path.exists(f):
        for r in csv.reader(open(f)):
            try: o[r[0]] = (keep(r[0], round(float(r[1]), 1)), float(r[2]))
            except (ValueError, IndexError): pass
    f = os.path.join(SCH, 'open_E.csv'); t = open(f).read() if os.path.exists(f) else ''; m = re.search(r'([\d,.]+) kW at full power', t)
    if not m or not o: raise ValueError('open_E.csv does not give the heat of a generator at full power, or E_heat.csv is missing')
    return dict(rooms=o, gen_full=float(m.group(1).replace(',', '')), fc=fc_heat(), ext=extracts())
def read_(name):
    """rows of a file of the electrical set; the program stops if it is missing or empty"""
    f = os.path.join(SCH, name); R_ = list(csv.DictReader(open(f))) if os.path.exists(f) else []
    if not R_: raise ValueError(f'{name} of the electrical set is missing or empty')
    return R_
def fc_heat():
    """kW of heat of the larger fuel cell unit with both sides of the plant lost"""
    v = {r['room']: float(r['heat kW']) for r in read_('E_fuel_cells.csv')}
    if set(v) != set(FC_ROOMS) or min(v.values()) <= 0: raise ValueError('E_fuel_cells.csv does not give the heat of both units')
    return max(v.values())
def extracts():
    """{room: L/s} that the electrical set asks for where batteries stand"""
    return {r['room']: float(r['L/s']) for r in read_('E_extract.csv') if 'atteries' in r['for']}
def leak():
    """m3/s of hydrogen at 20 degC from the hole, sound speed in the hole"""
    g, r, T, p = 1.41, 4124., 293., (LEAK_P+101.3)*1000; return LEAK_CD*LEAK_A*1e-6*p*math.sqrt(g/(r*T))*(2/(g+1))**((g+1)/(2*(g-1)))/(101300/(r*T))
def size(M, D):
    """corrects the room units where the electrical set gives more heat than the basis, and gives the heat of generators and fuel cells"""
    from mech_plant import N, finish_room, RC; H = heat_list(); f = N(gen_full=H['gen_full'], fc=H['fc'], more=[])
    f.gen_n = 3; f.gen_all = max(sum(H['rooms'].get(r, (105.4,))[0] for r in GEN_ROOMS), f.gen_n*f.gen_full); f.gen_water = TO_WATER*f.gen_all; f.fc_air = FC_AIR*keep('fuel cell', f.fc)
    for i, q in M.rooms.items():
        have = q.area*B.TYPES[q.type]['equip']/1000; e = (1-TO_WATER)*f.gen_full if i in GEN_ROOMS else f.fc_air if i in FC_ROOMS else H['rooms'].get(i, (0., 0.))[0]
        if e > have+.05: d = (e-have)*1000; q.sens += d; q.total += 10*math.ceil(d*1.1/(RC*(B.T_DB[1]-B.T_SUPPLY))/10); finish_room(q); f.more.append((i, have, e))
    return f
def finish(D):
    """fuel cell loops, their exchangers outside the hull and the panels they take over"""
    from mech_plant import N, size_pipe, pipe_dp, motor, PUMP_EFF, KW_CW, SIG, NH3_CP; f = D.fuel; q = D.plant['fwd']; f.out = f.fc*FC_EFF/(1-FC_EFF); f.q = f.fc/(KW_CW/7*(FC_T[0]-FC_T[1])); f.sc = size_pipe(f.q); f.L = 30.; f.head = [(f'{f.sc[0]}, 2 x {f.L:.0f} m, fittings 40 %', 2*f.L*1.4*f.sc[2]*1.15/1000), ('Cell stacks and their housings', 80.), ('Exchanger FCX', 50.), ('Valves, strainer, ion filter branch', 30.)]; f.dp = 5*math.ceil(sum(v for _, v in f.head)*1.1/5); f.kw = f.q*f.dp/1000/PUMP_EFF; f.motor = motor(f.kw)
    f.n3 = f.fc/(5.2*.545*(FC_NH3[0]-FC_NH3[1])); r = D.byid[FC_ROOMS[0]]; f.n_L = abs(r.c.y-q.y1)+abs(r.c.x)+36.; f.n_sz = ('DN250', *map(float, pipe_dp(f.n3, 260.4, nu=1.9e-7))); f.n_head = [(f'DN250, 2 x {f.n_L:.0f} m, fittings 40 %', 2*f.n_L*1.4*f.n_sz[2]*.545/1000), ('Panels', 60.), ('Exchanger FCX', 50.), ('Changeover valves', 30.)]; f.n_dp = 5*math.ceil(sum(v for _, v in f.n_head)*1.1/5); f.n_kw = f.n3*f.n_dp/1000/PUMP_EFF; f.n_motor = motor(f.n_kw)
    f.dt = 5.; f.A = f.fc*1000/3000/f.dt; f.buf = .5*math.ceil(f.fc*T_HOLD/(KW_CW/7*BUF_DT)/1000/.5)
    T = 273.15+sum(FC_NH3)/2-1.5; f.t_rad = T-273.15; f.emit = q.eps*q.eta*SIG*T**4*q.view; f.dark = f.emit-q.back; f.sun = f.dark-q.absorb; pan = q.bank_w*q.pan_l; f.pair = pan*(f.dark+f.sun)/1000; f.need = 2*f.fc; f.n = math.ceil(f.need*1.10/f.pair); f.cap = f.n*f.pair; f.left = q.pan_n-f.n; f.rest = f.left*pan*(q.dark+q.sun)/1000; f.cool = f.rest/(1+1/q.cop); f.chill = int(f.cool//q.ch_kw); f.max_out = q.pan_n*f.pair/1.10/2*FC_EFF/(1-FC_EFF)
    f.max_with = f.cap/1.10/2*FC_EFF/(1-FC_EFF)       # kW of current from each unit that the panels taken over can cool
    f.pumps = [N(tag=f'FCP-24-{i+1}{k}', room=rm, side='AB'[i], kw=f.kw, stand=k == 'B') for i, rm in enumerate(FC_ROOMS) for k in 'AB']+[N(tag=f'NH3P-E-{i+1}{k}', room='OUTSIDE', side='AB'[i], kw=f.n_kw, stand=k == 'B') for i in range(2) for k in 'AB']
    # the other way: warm the tanks that nobody drinks from
    f.tank_m3 = 0.; f.tank_h = 0.
    try:
        import ast; t = ast.parse(open(os.path.join(HERE, 'plumb_calc.py')).read()); v = {}
        for n in t.body:
            if isinstance(n, ast.Assign):
                for a, b in (zip(n.targets[0].elts, n.value.elts) if isinstance(n.targets[0], ast.Tuple) and isinstance(n.value, ast.Tuple) else [(n.targets[0], n.value)]):
                    try: v[getattr(a, 'id', '')] = ast.literal_eval(b)
                    except ValueError: pass
        rooms = [*v.get('RES_ROOMS', ()), *v.get('IRR_ROOMS', ())]; f.tank_rooms = rooms; f.tank_m3 = len(rooms)*4*math.pi*(3.08/2)**2*2.65; f.tank_h = f.tank_m3*1000*4.18*(45-22)/(2*f.fc)/3600
    except OSError: f.tank_rooms = []
def emergency_load(D):
    """heat that the forward chillers must still take while the fuel cells carry the ship: the running loads of the classes life safety, critical and essential of all sets, 0.8 of them at the same time. Machines that give their heat straight to the radiators or outside, standby sets, fire pumps and cranes at rest do not count"""
    o = collections.Counter(); skip = re.compile(r'^(CH-|HP-|CWP|FWP|GWP|NH3P|FCP|BCWP|CLD|HXP|FP-|MP-|SXF|SPF|PGF|CXF|.*-CR\d|FL-|EF-)')
    for d in 'EFMPT':
        fn = os.path.join(SCH, f'loads_{d}.csv')
        for r in csv.DictReader(open(fn)) if os.path.exists(fn) else []:
            rm = r['room']
            if r['essential'] == 'normal' or 'standby' in r['name'].lower() or skip.match(r['tag']) or rm[2:4] in ('RC', 'RP', 'RS', 'RK', 'RV'): continue
            o[d] += .8*float(r['kw'])
    p = B.PEAK_ABOARD*(B.PERSON_S+B.PERSON_L)/1000; s = D.plant['fwd'].glass*.5; f = 2*D.fuel.fc_air; o['people'] = p; o['sun through windows'] = s; o['fuel cell rooms, air'] = f; return o
def shed(D):
    """one order of load shedding for mechanical, controls and electrical sheets: [(step, what, stage on the electrical sheets, kW of heat taken off the chilled water, kW still to reject)], and the capacities to compare with"""
    q = D.plant['fwd']; R_ = dict((a.split(',')[0].split(':')[0], b) for a, b in q.rows); g = lambda k: sum(v for a, v in R_.items() if a.startswith(k)); n = t = 0.
    for d in 'EPT':
        fn = os.path.join(SCH, f'loads_{d}.csv')
        for r in csv.DictReader(open(fn)) if os.path.exists(fn) else []:
            if not r['room'] or r['room'][2:3] == 'R' or re.match(r'^(GL|FAB|HLD|GDN|CLD|HXP|FL)-', r['tag']): continue
            t += float(r['kw']); n += float(r['kw'])*(r['essential'] == 'normal')
    sh = n/t if t else .25; eq = g('Equipment and lights'); st = [('1', f'Lamps of the {q.crop_n} crop halls, group by group in 5 min', '0', g('Crop halls'), 0.), ('2', 'Arc furnace and big machines of the fabrication hall', '0', g('Fabrication hall'), q.ext), ('3', f'All other normal loads: garden lamps, cold store racks, lights and machines of the holds, {sh*100:.0f} % of the room loads. Shutters on the sun side shut', '1', g('Garden')+g('Cold store')+g('Cargo hold')+g('Vehicle hold')+g('Fore stores')+g('Spine cargo bays')+g('Sun')+sh*eq, 0.), ('4', 'By hand: rooms to 27 degC, gyms, lounges and workshops off. Control rooms, computers and the muster halls are never shed', '-', .10*eq, 0.)]
    b, x, o = q.block, q.ext, []
    for no, m, e, k, dx in st: k *= 1.035; b -= k; x -= dx; o.append((no, m, e, k+dx, b*(1+1/q.cop)+x))
    return N_(steps=o, start=q.rej, caps=[('Both banks, one in full sun', q.a_bank*(q.dark+q.sun)/1000), ('One bank lost, the other in the shade', q.a_bank*q.dark/1000), ('One bank lost, the other in full sun', q.a_bank*q.sun/1000), ('Emergency: the panels that the fuel cells leave', D.fuel.rest)])
def need_step(s, cap): return next((a[0] for a in [('none', 0, 0, 0, s.start), *s.steps] if a[4] <= cap), 'not enough')
class N_(dict): __getattr__ = dict.__getitem__
