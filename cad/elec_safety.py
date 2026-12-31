"""Electrical safety cases: one table of load shedding by tag, an electrical room lost, faults on fuel cell current, earthing of the 13.8 kV net, fuel of the fuel cells, gas and hazardous areas. Numbers only; the sheets are in elec_diag.py"""
import math, csv, os, collections, functools, elec_model as EM, elec_light as L
from elec_model import SQ3, Z, room; from sheet import DK, HERE
SCH = f'{HERE}/schedules'; KD = {'light': 'LT', 'em': 'LE', 'socket': 'SO', 'clight': 'LC', 'slight': 'LW', 'exit': 'LX', 'csocket': 'SC'}
def tag_of(l): return l.tag or f"{KD[l.kind]}-{l.room or l.code}"
# ================================================================ shedding
STEP = [('0', 'One generator of a side stops, or only two run in the ship', 'Arc furnace or cooling machines of the propellant tanks, lights of the crop halls, big machines of the fabrication hall, vehicle charging: on the side that is short of power'), ('1', 'A side is lost, with the tie; or a generator still over 100 % after step 0', 'All other class 4 loads'), ('2', 'Still over 105 % for 5 s', 'Kitchens and laundries (class 3)'), ('3', 'Still over 105 % for 15 s', 'Chillers and their pumps, three of every four (class 3)'), ('4', 'By hand', 'Rest of class 3, deck by deck from deck 13 up')]
@functools.lru_cache(None)
def shed():
    """every load that may be switched off: [(step, side in normal operation, tag, name, board or feeder, class, demand kW at the generators)]. Used by E-712, schedules/E_shed.csv, and by the mechanical set"""
    M = EM.model(); MV = M['MV']; o = []; hvac = ('CH-', 'CHWP', 'CWP', 'SCHP', 'PCHP', 'CHP-', 'CTP')
    at = lambda l: l.get('ckt') or next(((t, c.no) for t, p in Q.items() for c in p.circuits for x in c.loads if x.kind == l.kind and x.room == l.room and x.desc == l.desc), (l.board, '?')); side = lambda l: nside(at(l)[0])
    Q = M['Q']
    def nside(t):
        if t in Q: p = Q[t]; return p.side if p.side in ('A', 'B') else p.normal if p.kind in ('UB', 'LS') and 'normal' in p else nside(p.parent)
        return t[-1] if t[-1] in 'AB' else 'A'
    ch = sorted({l.tag for l in M['loads'] if l.tag and l.tag.startswith('CH-') and not l.standby}); keep = set(ch[::4])
    for l in M['loads']:
        if l.cls < 3 or not l.kw*l.df: continue
        cool = l.tag and l.tag.startswith(hvac); st = '0' if l.desc == 'Grow lights' or l.tag and l.tag.startswith(('GL-', 'VEH-29-CH')) else '1' if l.cls == 4 else '2' if l.room and room(l.room).type in ('Galley', 'Laundry') else '3' if cool and l.tag not in keep else '4'
        o.append((st, side(l), tag_of(l), l.desc, '{}/{}'.format(*at(l)), l.cls, l.kw*l.df*EM.DIV))
    F = EM.FURNACE; o.append(('0', F['side'], F['tag'], 'Arc furnace', f"TSG-{F['side']}", 4, MV.furn))
    o.append(('0', 'B', 'SHP-29-1', 'Heat pump of the shield tank, 136 kW, and its pump: only while the arc furnace and the hangar pumps stand, on their share', 'USS-R-B', 4, 0.))
    o.append(('0', 'B', EM.HPD['tag'], f"Pumps that empty a hangar bay, {EM.HPD['kw']:,.0f} kW: only while the arc furnace is off, on its share", 'TSG-B', 4, 0.))
    o += [('1', s, f"OP-32-{'AB'.index(s)+1}", f"Oxygen pump, {EM.OP_KW:,.0f} kW: only during a push of the rear engines. Step P, after step 1, slows it down: E-713", f'MSG-{s}', 4, 0.) for s in 'AB']
    o += [('0', s, q['tag'], q['name']+': only while the arc furnace is off, on its share', f'TX-HC-{s}', 4, 0.) for s in 'AB' for q in MV.cool[s].rows]
    for q, st4, nm in ((EM.FAB, '0', 'FAB'), (EM.HEX, '1', 'HX')): o += [(st4 if c == 4 else '4', s, t, n, f'TX-{nm}-{s}', c, kw*df) for t, n, s, kw, df, c, at in q if c >= 3 and kw*df]
    return sorted(o, key=lambda q: (q[0], q[1], q[4], q[2]))
def shed_kw(step, side='AB', cls=None): return sum(q[6] for q in shed() if q[0] == step and q[1] in side and (cls is None or q[5] == cls))
def one_generator(flow):
    """[(side, normal kW, kW after step 0, after step 1, % of one generator)]: the sides run apart, so each must live with one of its two generators"""
    f = flow('normal'); g = EM.model()['MV'].gen_kw; o = []
    for s in 'AB': n = f[f'MSG-{s}'].kw; a = n-shed_kw('0', s); b = a-shed_kw('1', s); o.append((s, n, a, b, 100*n/g, 100*a/g))
    return o
# ================================================================ an electrical room lost
def dark(dead):
    """boards without supply when the boards `dead` are lost. HB: the tie feeds the other half. CB and LM: two supplies. UB and LS: UPS or the board above"""
    Q = EM.model()['Q']; st = {}
    def ok(t):
        if t not in Q: return True                                                                     # substation, UPS output, busway
        if t in st: return st[t]
        p = Q[t]; st[t] = False
        if t in dead: return False
        if p.kind == 'HB': r = not p.parent.startswith('HB') or ok(p.parent) or f"{t[:-1]}{'BA'['AB'.index(t[-1])]}" not in dead and ok(p.parent[:-1]+'BA'['AB'.index(p.parent[-1])])
        elif p.kind in ('CB', 'LM'): r = any(ok(p.parent[:-1]+s) for s in 'AB')
        else: r = ok(p.parent)
        st[t] = r; return r
    return {t for t in Q if not ok(t)}
def lost(dead):
    """(kW dark by class, tags of class 1 and 2 with neither duty nor standby left)"""
    M = EM.model(); rm = lambda l: '' if l.tag.startswith(('THR-', 'SRV-36', 'BK-32')) else l.room      # these stand in two rooms, half on each side: one group
    d = dark(dead); kw = collections.Counter(); off = collections.defaultdict(list); seen = set()
    for t in d:
        for c in M['Q'][t].circuits:
            for l in c.loads:
                if l is None or id(l) in seen: continue
                seen.add(id(l)); kw[l.cls] += l.kw*(l.df or (EM.DF_MOTOR if l.standby else 0)); l.tag and l.cls < 3 and l.motor and not l.tag.startswith(('FCU', 'BV-')) and off[EM.base_tag(l.tag), rm(l)].append(l)
    tw = collections.Counter((EM.base_tag(l.tag), rm(l)) for l in M['loads'] if l.tag and l.motor and l.cls < 3); return kw, sorted(k[0] for k, v in off.items() if len(v) == tw[k] and tw[k] > 1)
@functools.lru_cache(None)
def room_cases():
    """[(centre, rooms, wall?, {case: (kW by class, functions lost)})] for every load centre: cases 'A' and 'B' (half or room), 'all' where both halves are one fire area"""
    import elec_sheets as ES; M = EM.model(); Q = M['Q']; o = []
    for c in M['C']:
        k = c['code']; e = c['elec']; same = e['A'] == e['B']; sp = ES.split(e['A']) if same else None; wall = not same or bool(sp and not sp['left']); half = lambda p: 'A' if p.side == 'A' or p.kind in ('CB', 'DC') and (same or p.room == e['A']) else 'B'; bd = {t: p for t, p in Q.items() if p.room in e.values() and not p.get('loc') and p.code == k}
        cs = {s: lost({t for t, p in bd.items() if (half(p) if same else 'A' if p.room == e['A'] else 'B') == s}) for s in 'AB'} if wall else {'all': lost(set(bd))}; o.append((k, e['A'] if same else f"{e['A']}, {e['B']}", 'two rooms' if not same else f"{sp['apart']:.0f} m apart" if sp and sp.get('apart') and wall else 'wall' if wall else 'ONE ROOM', cs))
    return o
# ================================================================ fuel cells: fuel, fault current, earth
H2_KWH = 33.3; HOURS = 24.
def fuel(kw):
    """hydrogen and oxygen of the fuel cells at a steady load: kg/h, and t for 24 h"""
    h = kw/(EM.FC_EFF*H2_KWH); return dict(h2=h, o2=8*h, H2=h*HOURS/1000, O2=8*h*HOURS/1000, h2_m3=h*HOURS/71., o2_m3=8*h*HOURS/1141.)
INV = 1.5            # an inverter gives this many times its rated current into a fault, assumed until the maker is known
def fc_fault():
    """fault current of one fuel cell unit: at 13.8 kV, and seen at 480 V behind a substation, A"""
    MV = EM.model()['MV']; i = MV.epu/.9*1000/(13800*SQ3); return dict(rated=i, mv=INV*i, lv=INV*i*13800/480)
def fault_rows():
    """[(breaker, setting group 1: fast trip above, A; smallest fault A on generators; on one fuel cell unit; opens fast?; setting group 2; margin over the load on fuel cells)]"""
    M = EM.model(); S, W, CW = M['S'], M['W'], M['CW']; f = fc_fault(); o = []; r = lambda v: 50*round(v/50)
    for g in EM.GROUPS:
        u = max((S[f'USS-{g}-{s}'] for s in 'AB'), key=lambda u: u.rating); ir = math.ceil(u.rating*1000/(480*SQ3)*1.06/100)*100; ld = sum(v for k, v in u.normal.items() if k != 4)*EM.DIV/.9*1000/(480*SQ3); i2 = min(f['lv'], u.isc*1000)
        g2 = min(4*ir, r(.6*f['lv'])); o.append((f'{u.tag[:-2]} main', 4*ir, .87*u.isc*1000*.8, f['lv'], g2, ld))
        w = W.get(f'BW-{g}-A') or CW.get(f'BW-{g}-A'); g1 = 5*w.frame; o.append((f'{w.tag[:-2]} feeder', g1, .87*u.isc*1000*.6, f['lv'], min(g1, r(.5*f['lv'])), ld))
    g_ = lambda p: min(8*p.main, 4000); hb = min((p for p in M['Q'].values() if p.kind == 'HB'), key=lambda p: p.isc/g_(p)); g1 = g_(hb); o.append((f'HB mains, least margin: {hb.tag}', g1, .87*hb.isc*1000*.7, f['lv'], g1, hb.amps))
    um = max(S.values(), key=lambda u: u.rating); ifl = um.rating/13.8/SQ3; o.append(('13.8 kV relay of the largest transformer (51)', 1.5*ifl*4, .87*min(M['SC'].values())*1000*.8, f['mv'], r(1.15*ifl) if 1.15*ifl*1.15 < f['mv'] else r(.8*f['mv']), sum(v for k, v in um.normal.items() if k != 4)*EM.DIV/.9/13.8/SQ3)); return o
C_UF = .30           # microfarad per km and phase of a 15 kV EPR cable
def earth():
    """earthing transformer at each bow board, used only while no generator runs"""
    MV = EM.model()['MV']; km = sum(c.L for k, c in MV.cable.items() if 'tie' not in k)/1000; ic = 3*2*math.pi*60*C_UF*1e-6*km*13800/SQ3; ir = max(10., 5*math.ceil(ic*1.1/5)); v = 13800/SQ3; return dict(km=km, ic=ic, ir=ir, r=v/ir, kva=ir*v/1000)
# ================================================================ gas and hazardous areas
CELL = .9; GAS = .5; T_GAS = 60.; LFL = .08            # kWh of one battery cell; litres of gas per Wh when it fails; seconds in which it comes out; lower limit of that gas in air. All assumed until the maker is known
def bat_flow(rid):
    """L/s of extract for a battery room when gas is found: six air changes, or the gas of one cell kept under a quarter of its lower limit"""
    r = room(rid); return 10*math.ceil(max(6*r.fp.area*3./3.6, CELL*1000*GAS/T_GAS/(.25*LFL))/10)
def gas():
    """one table for all trades: [(room, type, gas source, amount, extract, L/s, sensors, action, zone)]"""
    M = EM.model(); o = []; have = collections.defaultdict(list); f = f'{SCH}/loads_M.csv'; rows = list(csv.DictReader(open(f))) if os.path.exists(f) else []
    for q in rows: q['tag'].startswith('HXF') and have[q['room']].append(q['tag'])
    fans = lambda r: ' '.join(have[r]) or 'NEEDED'
    for g, u in sorted(M['U'].items()):
        for s, r in u.rooms.items(): o.append((r, room(r).type, 'Batteries, lithium iron phosphate: gas of a failed cell (hydrogen, CO, solvent)', f'{u.cabinets*110} kWh in {u.cabinets} cabinets', fans(r), bat_flow(r), f'GD-{r}-1, 2: hydrogen and CO, in the extract and at the ceiling', 'Hardwired: 10 % fans fast, alarm. 25 % charger and battery breaker open. Heat in a cabinet: water into it', 'None while the extract runs; inside a cabinet zone 2'))
    for i, (s, r) in enumerate(EM.EPU.items()): o.append((r, room(r).type, 'Hydrogen at 5 bar to the fuel cells; oxygen', f"{fuel(EM.model()['MV'].epu)['h2']:.0f} kg/h at full power", fans(r), '', f'GD-{r}-1 to 4: hydrogen, at the ceiling and in the fan duct. O2-{r}-1: oxygen', f'Hardwired: 10 % fans fast, alarm. 25 % shut XV-H2-{s} and XV-O2-{s} in the corridor, outside the room, and stop the unit', 'Zone 2 within 1.0 of valves, flanges and vents, and 0.5 under the ceiling; the rest none'))
    for r in dict.fromkeys(q['room'] for q in rows if 'Hydrogen compressor' in q['name']): o.append((r, room(r).type, 'Hydrogen from the oxygen maker', 'under 1 m³ held', fans(r) if have[r] else 'cabinet to the exhaust duct', '', f'GD-{r}-1, 2: hydrogen, in the cabinet and at the ceiling', '10 % alarm. 25 % rectifier off, nitrogen into the cabinet', 'Inside the gastight cabinet zone 2; the rest none'))
    o += [(r.id, r.type, 'None: no batteries stand here on the electrical sheets', '-', fans(r.id), '', '-', 'The fans may be taken out, or moved to a room of this table', 'None') for d in DK.values() for r in d.rooms if r.type == 'Battery room' and r.id not in [q[0] for q in o]]; return o
def extracts():
    """what the electrical set needs from the mechanical set"""
    return [(r, t, src, fl or 'as on M-228', 'there: '+e if e != 'NEEDED' else 'NEW: two spark-proof fans, 2 x 100 %, one on each side') for r, t, src, n, e, fl, *_ in gas() if e != '-' and not src.startswith('None') and (fl or 'fuel cells' in src)]
def files(write_csv):
    write_csv('E_shed', ['step', 'side', 'tag', 'name', 'circuit', 'class', 'kW at the generators'], [[*q[:6], round(q[6], 2)] for q in shed()]); write_csv('E_gas', ['room', 'type', 'gas source', 'amount', 'extract', 'L/s', 'sensors', 'action', 'zone'], gas()); write_csv('E_extract', ['room', 'type', 'for', 'L/s', 'fans'], extracts())
    import elec_diag as ED; f = ED.flow('both lost'); write_csv('E_fuel_cells', ['unit', 'room', 'kW with both sides lost', 'kW rated', 'heat kW'], [[f'EPU-{s}', EM.EPU[s], round(f[f'MSG-{s}'].kw), EM.model()['MV'].epu, round(f[f'MSG-{s}'].kw*(1/EM.FC_EFF-1))] for s in 'AB'])
