"""C-719 to C-723: halls V08 to V13 (propellant halls, oxygen rooms, cooling machines of the tanks, shield tank tunnel, cistern): diagrams, sequences, points; the one trip table; which chain does what; places of the panels"""
import csv, functools, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PHX_T = '''AT-2|Hydrogen behind the catalyst|AI|4-20 mA, Ex ia IIC|0-4 %|P2 over 0.1 %, 5 min|1 min|catalyst poisoned or wet
TT-1|Air before the catalyst|AI|Pt1000|0-200 degC||1 min|
TT-2|Air behind the catalyst|AI|Pt1000|0-300 degC|P2 over {tc1:.0f}, P1 over {tc2:.0f}|1 s|1 % of hydrogen warms it by {tcp:.0f} K
TT-3|Supply air behind the coil|AI|Pt1000|0-100 degC|P3 over 35, 30 min|15 min|
TT-4|Hall temperature, 4 levels|AI|Pt1000, Ex ia IIC|-20-80 degC|P2 over 35, P1 over 40|5 min|4 inputs
FT-1|Exhaust flow|AI|4-20 mA|0-120 %|P1 under 90 % of the order, 30 s|1 min|
DPS-1|Flow proof of each fan|DI|differential switch, Ex ia|closed = flow|P2 no flow, 10 s|change|3 inputs; also hardwired: starts the standby fan
DPT-1|Filter pressure drop|AI|4-20 mA|0-500 Pa|P4 at the limit|1 h|
PDT-1|Pressure of the hall against the heat exchanger hall|AI|4-20 mA|-100-+100 Pa|P2 over -10, 5 min|1 min|normal {dp:.0f} Pa
TV-1|Cooling valve, PICV|AO|0-10 V|0-100 %||15 min|shuts without power
SC-1|Speed of the fans|AO|4-20 mA|0-100 %||1 min|a hardwired relay overrides it: full speed
HS-1|Fan, duty order|DO|24 V relay|on = run||change|3 outputs; the fans run on without the BAS
YS-1|Fan runs|DI|current switch at the starter|closed = run|P2|change|3 inputs
ZD-1|Damper past the catalyst, open|DO|24 V, safety relay|on = open||change|also hardwired at 2.0 %
ZS-1|Damper past the catalyst is open|DI|end switch, Ex ia|closed = open|P2 not as ordered 20 s|change|
ZD-2|Valve in the pipe to the heat exchanger hall, open|DO|24 V relay|on = open||change|spring shut
ZS-2|Valve in the pipe to the heat exchanger hall is shut|DI|end switch, Ex ia|closed = shut|P1 not shut 15 s after 0.1 %|change|
LSH-1|Water under the coil|DI|float switch, Ex ia|open = wet|P3|change|
NW-1|Three drives: kW, speed, fault|network|BACnet MS/TP||P3 fault|15 min|'''
OHX_T = '''AT-2|Oxygen in the pipe to deck 23|AI|4-20 mA, zirconia|0-30 %|P2 over 23.0 %|1 min|over 23.0 %: exchange valves shut
TT-1|Supply air|AI|Pt1000|0-50 degC||15 min|
TT-2|Room temperature, 2 levels|AI|Pt1000|-50-50 degC|P2 under 12, 1 h; P1 under 0|1 min|2 inputs; a fast fall is cold gas
FT-1|Exhaust flow|AI|4-20 mA|0-120 %|P1 under 90 % of the order, 30 s|1 min|
DPS-1|Flow proof of each fan|DI|differential switch|closed = flow|P2 no flow, 10 s|change|3 inputs; also hardwired: starts the standby fan
DPT-1|Filter pressure drop|AI|4-20 mA|0-500 Pa|P4 at the limit|1 h|glass fibre in a steel frame
PDT-1|Pressure of the room against deck 23|AI|4-20 mA|-100-+100 Pa|P2 over -5, 5 min|1 min|normal {dp:.0f} Pa; set P has three more for the relief
SC-1|Speed of the fans|AO|4-20 mA|0-100 %||1 min|a hardwired relay overrides it: full speed
HS-1|Fan, duty order|DO|24 V relay|on = run||change|3 outputs; the fans run on without the BAS
YS-1|Fan runs|DI|current switch|closed = run|P2|change|3 inputs
XS-1|Fans stopped by liquid on the floor|DI|safety relay contact|open = stopped|P1|change|from CP-32-3
ZD-1|Two valves to and from deck 23, open|DO|24 V, safety relay|on = open||change|2 outputs; spring shut, also hardwired at {hi:.1f} %
ZS-1|Valve to or from deck 23 is shut|DI|end switch|closed = shut|P1 not shut 15 s after the order|change|2 inputs
NW-1|Three drives: kW, speed, fault|network|BACnet MS/TP||P3 fault|15 min|'''
OHU_X = '''
TV-1|Cooling valve, PICV|AO|0-10 V|0-100 %||15 min|shuts without power
LSH-1|Water under the coil|DI|float switch|open = wet|P3|change|'''
LCK_T = '''PDT-1|Pressure of the lock over the heat exchanger hall|AI|4-20 mA|0-50 Pa|P2 under 5, 1 min|1 min|normal +{dp:.0f} Pa
YS-1|Fan of the lock runs|DI|current switch|closed = run|P2|change|the fan has no order: it always runs
ZS-1|Door on the hydrogen side is shut|DI|end switch, Ex ia|closed = shut|P2 open 60 s|change|
ZS-2|Door on the oxygen side is shut|DI|end switch|closed = shut|P1 both doors open|change|this door is not in the ship model yet; hardwired: one door locks the other'''
HCL_T = '''PT-1|Helium behind the compressor|AI|4-20 mA|0-3000 kPa|P2 off by 10 %|1 min|
PT-2|Helium before the compressor|AI|4-20 mA|0-500 kPa|P2 under 105, P1 under 101.3|1 min|under the ship pressure air can be drawn in
TT-1|Helium into the first coil of the tanks|AI|silicon diode, 4-20 mA|0-300 K|P2 under {tl:.1f}, over {t2:.0f} K, 1 h|10 s|normal {t1:.1f} K; the liquid freezes at {tf:.1f} K
TT-4|Helium into the second coil of the tanks|AI|silicon diode, 4-20 mA|0-300 K|P2 under {tl:.1f}, over {t2:.0f} K, 1 h|10 s|normal {t4:.1f} K
TT-2|Helium coming back|AI|silicon diode, 4-20 mA|0-300 K||1 min|
TT-3|Cooling water leaving the compressors|AI|Pt1000|0-100 degC|P2 over 48|1 min|
FT-1|Cooling water flow|AI|4-20 mA|0-120 %|P2 under 85 %, 30 s|1 min|also hardwired: compressor off
AT-1|Oxygen of the air at the machine|AI|4-20 mA|0-25 %|P1 under 19.5 %|1 s|a helium leak takes the place of air; horn and lamp at the machine
VT-1|Vacuum of the helium jackets|AI|4-20 mA|0-100 Pa|P2 over 1 Pa|1 h|
TV-1|Helium to the tanks of the loop|AO|4-20 mA|0-100 %||1 min|shuts without power
HS-1|Compressor, start|DO|24 V relay|on = run||change|{n} outputs
YS-1|Compressor runs|DI|contact of the starter|closed = run|P3|change|{n} inputs
XA-1|Compressor fault|DI|dry contact|open = fault|P3|change|{n} inputs
HS-2|Cooling water pump, start|DO|24 V relay|on = run||change|
YS-2|Cooling water pump runs|DI|current switch|closed = run|P3|change|
HS-3|Request to run, to interlock IL-23-1|DO|24 V relay|on = request||change|to the DI of set E
XS-1|Free to run, from interlock IL-23-1|DI|contact of the breaker 52-HC|closed = free||change|the breaker itself is held open by hard wire
NW-1|Package: 30 values, fault code|network|BACnet/IP|||15 min|'''
TUN_T = '''TT-1|Supply air of the tunnel|AI|Pt1000|0-50 degC||15 min|
MT-1|Humidity of the supply air|AI|4-20 mA|0-100 %|P2 dew point within 2 K of TT-2|5 min|
TT-2|Water of the shield tank beside the glass|AI|Pt1000, well|0-50 degC|P2 under {tw:.0f} or over 25|15 min|set P has no temperature point in this tank
AT-1|CO2 in the end room|AI|4-20 mA, infrared|0-5000 ppm|P2 over 1000|5 min|
FT-1|Supply flow|AI|4-20 mA|0-120 %|P2 under 80 %, 1 min|1 min|normal {q:.0f} L/s
HS-1|Fan, duty order|DO|24 V relay|on = run||change|2 outputs
YS-1|Fan runs|DI|current switch|closed = run|P2|change|2 inputs
ZS-1|Watertight valves of the two air pipes are shut|DI|end switches in series|closed = shut|P1 not shut 5 s after the flood signal|change|ordered by SL-13-1, not by the BAS
ZS-2|Tunnel door HD-13-1 is fully open|DI|end switch|closed = open||change|
ZS-3|Tunnel door HD-13-1 is shut|DI|end switch|closed = shut|P1 not shut 30 s after the flood signal|change|
QT-1|People inside, counted at the door|network|light barriers, two in line|0-20|P2 over {n}|change|the lamp at the door turns red at {n}'''
CIS_T = '''HS-1|Entry fan, start|DO|24 V relay|on = run||change|4 outputs; only with the permit key
YS-1|Entry fan runs|DI|current switch|closed = run|P1 stops with people inside|change|4 inputs
ZS-1|Tight valve in the wall of each fan is shut|DI|end switch|closed = shut|P1 not shut without a permit|change|4 inputs
FT-1|Air flow, supply and exhaust|AI|4-20 mA|0-120 %|P1 under 80 %, 1 min|1 min|2 inputs; normal {q:.0f} m3/s
AT-1|Oxygen at floor, middle and roof|AI|4-20 mA|0-25 %|P1 under 19.5 or over 23.5 %|1 min|3 inputs
MT-1|Humidity of the hall|AI|4-20 mA|0-100 %|P3 over 70, 1 day|1 h|water where none should be
ZS-2|Dump valve of the reactor is shut|DI|second contact of the safety chain|closed = shut|P1 leaves the stop with a permit out|change|4 inputs; the reactor maker gives the contacts
XS-1|Permit key is out|DI|contact in the key box|closed = out||change|key box at Reactor control
QT-1|People inside, tags hung at the door|network|key box|0-{n}|P1 not 0 when the permit ends|change|'''
SAF_T = '''XA-1|Safety controller healthy|DI|safety relay contact|open = fault|P1|change|
XS-1|Safety controller has tripped|DI|safety relay contact|open = tripped|P1|change|
HS-1|A bypass key is turned|DI|safety relay contact|open = bypass|P2, repeats every hour|change|at most one input of a vote at a time
NW-1|First cause, inputs, votes, end switches, days to the next test|network|BACnet/IP, read only||P3 test due|change|'''
NAMES = {'PHX': 'Exhaust and catalyst of the propellant halls', 'OHX': 'Exhaust of the oxygen rooms', 'LCK': 'Locks between hydrogen and oxygen', 'HCL': 'Helium cooling machines of the tanks', 'TUN': 'Shield tank tunnel, air', 'CIS': 'Cistern, entry', 'SAF': 'Safety controllers of halls V08 to V13'}
KIND = tuple(NAMES)
# chain controllers: tag, what, place in words, hall of the ship model, x, y, z of the floor, along x or y. GA-06 are of set F, CP-32 of set P; the places are a proposal of this set
SAFE = [('CP-32-1', 'Valves of the starboard propellant hall', 'starboard heat exchanger hall', 'heat_s', 39.2, -316., -24.), ('CP-32-2', 'Valves of the port propellant hall', 'port heat exchanger hall', 'heat_p', -39.2, -316., -24.), ('CP-32-3', 'Valves, dump and relief of the oxygen rooms', 'starboard heat exchanger hall', 'heat_s', 39.2, -338., -24.),
        ('SL-13-1', 'Flood in the tunnel, level of the shield tank', 'upper engine plant, beside the tunnel door', 'plant_u', 11.6, -389.6, 39.), ('SL-35-1', 'Cistern: dump valves, permit, pumps', 'lower engine plant, beside the cistern door', 'plant_l', 24.4, -389., -48.)]
TREX = 5.                                                                 # K over the normal helium temperature: alarm
@functools.lru_cache(None)
def others():
    o = {}
    for d in 'PFE': o[d] = {(r['tag'], r['point']): r for r in csv.DictReader(open(f'{HERE}/schedules/points_{d}.csv'))}
    return o
USED = {}
def x(d, tag, end=''):
    """tag of set d, which must have a point in the list of that set; end: words for more numbers of the same kind"""
    n = [t for t, _ in others()[d] if t == tag]; USED[d, tag] = len(n); return tag+end
@functools.lru_cache(None)
def num():
    from types import SimpleNamespace as N; import mech_prop as PP, mech_cryo as CY, plumb_cryo as PC, elec_prop as EP
    D = PP.size(); h = D.H2; k = N(D=D, h=h, u=D.O2U, l=D.O2L, t=D.tun, c=D.cis, cy=CY.total(), pc=PC.calc(), cr=PP.cryo(), PP=PP, EP=EP); k.pc_leak = h.leak_v/h.q*100; k.tcp = h.tcat/k.pc_leak; k.tc = [math.floor((PP.T_IN+k.tcp*v*100)/10)*10 for v in (PP.PRE, PP.TRIP)]; k.inside = PP.refuge_n('shield'); return k
def add_all(D, add, pan, T):
    """points of this set for halls V08 to V13: on the panel of the unit that serves the heat exchanger halls, deck 6"""
    k = num(); PP = k.PP; g = next(h for h in D.halls if h.k == 'HEH'); u = next(u for u in D.units if u.tag == g.unit); p = pan['CP-'+u.tag[5:]]; r, d = u.room, u.deck; P = lambda txt, **q: T(txt, **q)
    for s in 'SP': add(f'HXU-17-{s}', 'PHX', r, d, p, P(PHX_T, pre=PP.PRE*100, tc1=k.tc[0], tc2=k.tc[1], tcp=k.tcp, dp=k.h.dp_room))
    for t, q in (('OXU-21', k.u), ('OXL-32', k.l)): add(t, 'OHX', r, d, p, P(OHX_T+(OHU_X if t[2] == 'U' else ''), hi=PP.O2_HI*100, lo=PP.O2_LO*100, dp=q.dp_room))
    for dk in (17, 32):
        for s in 'SP': add(f'LCK-{dk}-{s}', 'LCK', r, d, p, P(LCK_T, dp=PP.DP['lock']))
    for t, n, z in (('HCL-29-S', 2, 'H2'), ('HCL-29-P', 2, 'H2'), ('HCL-29-U', 1, 'O2'), ('HCL-29-L', 1, 'O2')): c = COLD_T(z); add(t, 'HCL', r, d, p, P(HCL_T, n=n, t1=c.T1, t4=c.T2, t2=c.T1+TREX, tl=c.low, tf=c.fr))
    add('TUN-13', 'TUN', r, d, p, P(TUN_T, tw=k.t.dew+2, q=k.t.q, n=k.inside)); add('CIS-35', 'CIS', r, d, p, P(CIS_T, q=k.c.q, n=k.c.people))
    for t, *_ in SAFE: add(t, 'SAF', r, d, p, P(SAF_T))
def valves(picv):
    k = num(); v = lambda t, h: (f'{t}.TV-1', 'Cooling coil', 'PICV', picv(h.chw), f'{h.chw:.2f}', '2-10 V', 'spring', 'shut'); return [v('HXU-17-S', k.h), v('HXU-17-P', k.h), v('OXU-21', k.u)]
def COLD_T(g):
    """helium cycle of set M with the low alarm half way between the normal value and the freezing point, at most 5 K under the normal value"""
    import mech_cryo as CY; c = CY.cycle(g); c.fr = CY.FREEZE[g]; m = min(c.T1, c.T2); c.low = max(m-5., (m+c.fr)/2); return c
def places():
    """[(tag, triangles in the box, runs of all sets in the box, in front of a hall door)]"""
    import json, numpy as np, mech_big as BG, mech_prop as PP; o = []; R = [r for s in 'SMPFET' for r in json.load(open(f'{HERE}/routes/{s}.json'))]
    for t, _, _, m, X, Y, z in SAFE:
        ax = m[:4] == 'heat'; dx, dy = (.6, 1.4) if ax else (1.4, .6); lo, hi = np.array((X-dx/2, Y-dy/2, z+.12)), np.array((X+dx/2, Y+dy/2, z+2.1)); n = 0; c = BG.hits(m, (X-dx/2, Y, z+1.1), (X+dx/2, Y, z+1.1), dy, 1.9)
        for r in R:
            w = (r.get('d') or max(r['w'], r['h']))/2; P = np.array(r['pts'], float)
            if (P.min(0)-w > hi).any() or (P.max(0)+w < lo).any(): continue
            n += any((np.minimum(a, b)-w < hi).all() and (np.maximum(a, b)+w > lo).all() for a, b in zip(P, P[1:]))
        o.append((t, c, n, [h for h, a, b in PP.keepouts() if (a < hi+.6).all() and (b > lo-.6).all()]))
    return o
def check(S):
    """[(name, ok, text)]"""
    k = num(); PP = k.PP; o = []; q = others()['P']; w = q['OD-21-LT-1', 'level of liquid in the basin']['note']+q['RV-21-PT-1', 'pressure in the room over the ship']['note']; o.append(('Set P: levels of the dump and pressures of the relief are the same', all(v in w for v in (f'{PP.LIQ[0]:.2f}', f'{PP.LIQ[1]:.2f}', f'at {PP.ROOM_P[0]:.0f}', f'{PP.ROOM_P[1]:.0f}')), f'{PP.LIQ[0]:.2f}, {PP.LIQ[1]:.2f} m, {PP.ROOM_P[0]:.0f}, {PP.ROOM_P[1]:.0f} kPa')); [seq_h(), seq_o(), seq_c(), seq_t()]; chains(); bad = [t for t, n in USED.items() if not n]; o.append(('Tags of sets P, F and E named on C-719 to C-723 are in their point lists', not bad, f'{len(USED)} tags {bad or ""}'))
    G = PP.steps(); lim = {g: [r[1] for r in G[g]] for g in G}; o.append(('Trip table: limits as in the calculation of set M', lim['H2'][1] == f'{PP.PRE*100:.1f} %' and lim['H2'][4] == f'{PP.TRIP*100:.1f} %' and lim['O2'][0] == f'{PP.O2_HI*100:.1f} %', ', '.join(dict.fromkeys(lim['H2']+lim['O2']))))
    n = {t for t, _ in others()['F'] if t[:5] == 'GA-06'}; w = [t+p+r['note'] for (t, p), r in others()['F'].items() if t in n]; o.append(('Set F: gas panels give 0.1, 0.4, 0.4 for 5 min, 1.0, 23.5, 19.5 % and the 15 min', all(any(v in q for q in w) for v in ('0.1 %', '0.4 %', f'{PP.HELD:.0f} min', '1.0 %', '23.5', '19.5', '15 min')), f'{len(n)} panels'))
    n = [f_count(('GH',), 'Propellant', True), f_count(('GO',), 'Upper oxygen', True), f_count(('GO',), 'Lower oxygen', True)]; q = [sum(f'in {u}, sensor' in p for _, p in others()['F']) for u in ('HXU-17-S', 'HXU-17-P', 'OXU-21', 'OXL-32')]; d = sum(p[0] == 'AT-1' for e in S.E if e.kind in ('PHX', 'OHX') for p in e.pts); o.append(('Gas sensors in the exhaust units: in set F, three each, not counted here again', n == [6, 3, 3] and q == [3]*4 and not d, f'{sum(q)} points'))
    b = [q for q in places() if q[1] or q[2] or q[3]]; o.append(('Places of the five safety cabinets: free in the ship model and of all runs, not at a hall door', not b, f'{len(SAFE)} places {b or ""}'))
    fans = {'PHX': 3, 'OHX': 3, 'TUN': 2, 'CIS': 4}; f = f'{HERE}/schedules/loads_M.csv'; L = [r['tag'] for r in csv.DictReader(open(f))]; m = sum(t[:6] == 'HXF-17' or t[:3] in ('OXF', 'TUF', 'CVF') for t in L); q = sum(fans[e.kind] for e in S.E if e.kind in fans); o.append(('Fans of halls V08 to V13 on loads_M = orders of the BAS', m == q, f'{q}'))
    m = sum(t[:3] in ('HHC', 'OHC') for t in L); q = sum(int(p[7].split()[0]) for e in S.E if e.kind == 'HCL' for p in e.pts if p[0] == 'HS-1'); o.append(('Helium compressors on loads_M = orders of the BAS', m == q, f'{q}')); return o
# ---------------------------------------------------------------- sequences
def seq_h():
    k = num(); PP = k.PP; h = k.h; f = lambda g: [r for r in PP.steps()['H2'] if r[0] == g][0]
    return ['#1  Normal', f'Two of three fans run at {PP.IDLE*100:.0f} %, {h.q*PP.IDLE:.1f} m3/s. They take the air at the roof, where hydrogen collects, burn traces of it on the catalyst and blow the air to the floor. TV-1 holds the hall at {PP.T_IN:.0f} degC; the coil takes at most {h.cool:.0f} kW. PDT-1 holds {h.dp_room:.0f} Pa with the flow through ZD-2. The duty changes every week. The BAS does all this, and nothing below.',
      '#2  Who measures', f'The detectors of set F in the hall and three in the air unit end at gas alarm panel GA-06-1. It votes and acts by hard wire. AT-1 here is a copy of the three in the unit; the points are in the list of set F and counted there.',
      '#3  0.1 %, one detector', 'ZD-2 shuts, so that no gas goes to the heat exchanger hall. Notice with the name of the detector. This step alone is done by the BAS.',
      '#4  0.4 %, one detector', f'{f("Alarm")[3]}. A relay by-passes SC-1 and starts all fans that are ready. GA-06-1 does it; if the BAS is dead it works just the same.',
      f'#5  0.4 % for {PP.HELD:.0f} minutes, two of three', f'{f("Alarm lasts")[3]}. Reason: the leak that sets the flow gives only {k.pc_leak:.2f} % while the fans run full. It would never reach {PP.TRIP*100:.1f} %, and would feed the catalyst with {h.burn:.0f} kW.',
      '#6  1.0 %, two of three', f'{f("Trip")[3]}. Valves: {x("P", "XV-32-1")} to {x("P", "XV-32-18")[-2:]} of that side; vent: {x("P", "XV-32-19")} and {x("P", "XV-32-20")[-2:]}. Power: {x("E", "EPO-32-S")} and {x("E", "EPO-32-P")[-1]} of set E. {PP.NEVER} One detector alone gives the alarm only; the officer can trip by the button.',
      '#7  2.0 %', 'ZD-1 opens: the air goes past the catalyst, which could light the gas. The fans run on and mix.',
      '#8  Catalyst', f'TT-2 shows gas before the sensors do: 1 % warms the air by {k.tcp:.0f} K. Over {k.tc[0]:.0f} degC P2, over {k.tc[1]:.0f} degC P1. No trip from it. AT-2 over 0.1 %: bed is wet or poisoned, change it.',
      '#9  Fan fault', f'DPS-1 open for 10 s starts the standby fan by hard wire. One fan alone gives {h.fan_q:.2f} m3/s, less than the {h.need:.1f} that the leak needs: then the valves of the hall are shut by hand.',
      '#10  Entry again', 'GA-06-1 is reset by hand with a key, never by the BAS. Before that: leak found, every detector under 0.1 %, three air changes, gas test by hand. Set E gives power back only under 0.4 %.',
      '#11  Tanks', f'The BAS shows level, pressure and vacuum of the tanks ({x("P", "HT-32-1")} to 6). Filling stops at 95 % by order; at 97 % the own switch of the tank shuts the fill valves by hard wire. A bond over 10 ohm ({x("E", "BM-32-S")}, {x("E", "BM-32-P")[-1]}) keeps them shut.']
def seq_o():
    k = num(); PP = k.PP; u, l = k.u, k.l; G = {r[0]: r for r in PP.steps()['O2']}; q = k.cr
    return ['#1  Normal', f'Two of three fans run at {PP.IDLE*100:.0f} %, {u.q*PP.IDLE:.2f} m3/s, from the floor to the roof. {u.xfer} L/s go to deck 23 and come back; the room stays at {u.dp_room:.0f} Pa. The upper room has a coil: TV-1 holds {PP.T_IN:.0f} degC. The lower room has none, the cold tanks cool it.',
      '#2  23.5 %, one detector', f'{G["Alarm"][3]}. By GA-06-2, hard wire.', '#3  23.5 %, two of three', f'{G["Trip"][3]}. Valves {x("P", "XV-21-1")} to 4 and those of the drums, vent {x("P", "XV-32-35")}, power {x("E", "EPO-21-O")} and {x("E", "EPO-32-O")}. {PP.NEVER}',
      '#4  Under 19.5 %', f'{G["Low"][3]}.',
      '#5  Liquid on the floor', f'Level sensors {x("P", "OD-21-LT-1")} to 3 and {x("P", "OD-32-LT-1")} to 3. Two of three over {PP.LIQ[0]:.2f} m, a faulty one counts as tripped: tank valves shut and fans stop, which would only move the gas round.', '#6  Dump', f'{PP.DUMP_VOTE.replace("(*) ", "")} Both dump valves in line open: {x("P", "XV-21-5")} and 6 in the upper room, {x("P", "XV-32-44")} and 45 in the lower one. They shut under {PP.LIQ[1]:.2f} m, so that no air is lost. A full basin is empty in {q.dump["up"].mins:.0f} and {q.dump["lo"].mins:.0f} minutes; the ship feels {q.dump["up"].push:.0f} and {q.dump["lo"].push:.0f} kN and flight control gets a signal.',
      '#7  Dump is locked', 'By hard wire, when one of these is missing: two outside pressure switches say "space"; dock latch open; no tanker coupled. In a dock or in air the liquid stays in the basin and the relief pipes carry the gas. Two keys at Main control can unlock it. The BAS shows why it is locked.',
      '#8  Relief', f'{x("P", "RV-21-1")}, 2 and {x("P", "RV-32-1")}, 2 open by themselves at {PP.SPL.gap:.0f} kPa over the ship. No signal is needed. {x("P", "RV-21-PT-1")} to 3 and {x("P", "RV-32-PT-1")} to 3: one at {PP.ROOM_P[0]:.0f} kPa gives P1. Two of three at {-PP.ROOM_P[1]:.0f} kPa under the ship, or one healthy sensor when the others are faulty: a relief valve has stuck open, and the valves behind ({x("P", "XV-21-7")}, 8, {x("P", "XV-32-46")}, 47) shut. Faulty sensors alone never shut them, for that would block the relief. Two of three over {PP.ROOM_P[0]:.0f} kPa open them again. Without power they are open.',
      '#9  One relief stuck shut', f'The room then goes to {q.stuck["up"]:.0f} kPa (upper) and {q.stuck["lo"]:.0f} kPa (lower) at the first minutes of a full spill. No control can help. Open point of set P: a third pipe.',
      '#10  Entry again', f'Every detector {G["Entry again"][1]} for 15 min. Then {G["Entry again"][3].lower()}. Exchange with deck 23 opens; AT-2 shuts it at 23 %.',
      '#11  Locks', f'The lock fans always run and hold +{PP.DP["lock"]:.0f} Pa. PDT-1 under 5 Pa for 1 min: both doors stay shut, P2. One door locks the other by hard wire. The door on the oxygen side is not in the ship model yet.',
      '#12  Tanks', f'As the hydrogen tanks: {x("P", "OT-21-1")} to 3 and {x("P", "OT-32-1")} to 9.']
def seq_c():
    import controls_text as CT; from controls_diag import bay
    k = num(); cy = k.cy; C_ = k.EP.charge(); import controls_model as C; b = bay(C.system().D); hp = load_kw('HPD-38-1'); ch = load_kw('VEH-29-CH1')+load_kw('VEH-29-CH2')
    return ['#1  Four loops', f'Two compressors for each hydrogen hall, one for each oxygen room. {cy.H2.q:.1f} kW and {cy.O2.q:.1f} kW of cold are needed. Together the machines draw {k.D.run:,.0f} kW on average.',
      '#2  Tank pressure rules', f'The tanks of set P give the pressure. Two circuits a loop, each with its own turbine and its own tanks, M-238. Set point 150 kPa in hydrogen tanks, 180 kPa in oxygen tanks. TV-1 gives cold to the tank with the highest pressure first. All tanks 5 kPa under the set point: the loop stops. No tank may fall under 110 kPa: air could be drawn in. The helium must not freeze the tank: TT-1 or TT-4 under {COLD_T("H2").low:.1f} K in a hydrogen loop or {COLD_T("O2").low:.0f} K in an oxygen loop slows the cold turbines, and the package stops them if it goes on for 1 min.',
      '#3  Start and stop', 'HS-3 asks interlock IL-23-1. XS-1 says free. Then: water pump, 30 s flow, oil pump, compressor one, 5 min, compressor two, cold box in 4 h. Stop: cold box warm end shut, compressor off, water 10 min more. At most two starts a day.',
      '#4  Interlock IL-23-1', f'Tank cooling, arc furnace and hangar pumps are three large loads. Only one group may be on. Set E holds the breakers {x("E", "52-HC-A")}, {x("E", "52-HC-B")[-1]}, {x("E", "52-AF")} and {x("E", "52-HP")} by relays, two wires on two ways. A broken wire opens the cooling breakers. The BAS sends the request of the cooling, shows whose turn it is and asks for the change in good time. It cannot close a breaker.',
      '#5  Whose turn', f'Cooling runs when nobody else asks. Hangar pumps or furnace ask: cooling stops in the right order within 10 min, then the turn goes over. A melt or a pump-down that has begun is never stopped by a request. The turn comes back by itself. A closed hydrogen tank holds {cy.H2.hold:.0f} days without cooling, an oxygen tank {cy.O2.hold:.0f} days, so waiting does no harm. Alarm P3 after 3 days without a turn, P2 after 7 days.',
      '#6  Hangar pumps', f'52-HP carries {hp:,.0f} kW. The pump-down of C-712 needs {b.W:,.0f} kWh, so it takes {b.t/60:.1f} h. The speed of the pumps is held so that 52-HP is not overloaded.',
      '#7  Vehicle charging', f'The load manager {x("E", "LMV-29")} holds all chargers together at 40 % of {ch:.0f} kW, {ch*.4:.0f} kW. In step 0 of load shedding the limit is 0, and if it is not obeyed in 2 s set E opens the feeders. The BAS shows sum and limit and lists the vehicles that will not be ready. With all on charge the crawler takes {max(q[5] for q in C_):.0f} h in place of {max(q[4] for q in C_):.1f}.',
      '#8  Helium leak', 'AT-1 under 19.5 %: horn and lamp at the machine, compressors of this loop off, P1. Helium goes to the roof of the hall; the doors stay free.',
      '#9  Loss of water', 'FT-1 under 85 % for 30 s: compressor off by hard wire. The other loops run on.', '#10  Trip of a propellant hall', 'Power off takes the loop of that hall too (set E). The oxygen loops share breaker 52-HC-A with the starboard loop and stop with it.']
def seq_t():
    k = num(); t, c, sh, ci = k.t, k.c, k.pc.shield, k.pc.cist
    return ['#1  Tunnel, normal', f'One of two fans gives {t.q:.0f} L/s. Dew point of the supply air (TT-1, MT-1) at least 2 K under the water TT-2, else the glass sweats: P2, tunnel shut to visitors. At most {k.inside} people inside, guide included, because the refuge has {k.inside} places. QT-1 counts them; at {k.inside} the lamp turns red. The door never shuts because of the count.',
      '#2  Flood', f'Water signals {x("P", "LS-15-2")}, 3 and 4 stand on the floor of tunnel, dome and end room. One wet: alarm, voice "leave the tunnel", fan runs on. Two of three wet: door HD-13-1 shuts, {x("P", "XV-15-24")} and the two air dampers shut, fan off, pump {x("P", "SU-15-3A")} runs. SL-13-1 does this by hard wire.',
      '#3  Door', f'It has to hold {sh.door:.0f} kN of water. A person in the light curtain holds it for 3 s, once. A broken pane gives {sh.q_pane:.0f} m3/s: 1 m deep after {sh.t1:.0f} s, while the walk out takes {sh.t_walk:.0f} s. Who is behind the door goes to the refuge. Set P has {sh.pump:.0f} L/s of pump: enough for a hole of {sh.hole_d:.0f} mm, not for a pane.',
      '#4  Shield tank', f'Two halves, each with its own sensors: C-729. {x("P", "LT-15-1")} to 3 stand in the aft half, 4 to 6 in the forward half. More than 50 mm apart in one half: P2. 1 mm is 3.2 m3 aft and 5.7 m3 forward, {sh.mm:.1f} m3 together. 10 mm lost in 1 h: P1, look for the leak. {x("P", "LS-15-1")} high shuts {x("P", "XV-15-21")} and {x("P", "XV-15-22")[-2:]} by hard wire. The level moves by {sh.swell_mm:.0f} mm between the coldest and warmest water; the alarm follows TT-2.',
      '#5  Treatment', f'One of two pumps {x("P", "SH-06-1A")}, B runs all the time, {sh.q:.0f} m3/h: the whole tank in {sh.turn:.0f} days. {x("P", "QT-06-2")} radioactivity high: pump on, exchanger bed watched, nobody near the filters, P2.',
      '#6  Cistern, normal', f'Empty and dry, nobody inside. Fans off, wall valves shut, dump valves of the reactor free. {x("P", "LT-35-1")} counts what drips in. Pump {x("P", "SU-35-2A")}, B runs only when {x("P", "QT-35-1")} is clean, all four dump valves are shut and the key is at Reactor control.',
      '#7  Entry with a permit', f'0) The lock IL-CIS of C-738 must be free: reactor cold, no lead above. 1) Two people sign at Reactor control. The reactor must be able to do without its dump: decision of the reactor engineer. 2) Dump valves shut and locked; the key goes into the permit box. 3) {x("E", "PTW-35")}: lights and fans live. 4) Fans {c.t1:.0f} h, one air change, {c.q:.0f} m3/s. 5) AT-1 between 19.5 and 23.5 % at all three heights, QT clean, gas test by hand. 6) Doors free. Each person hangs a tag. The fans run until the last tag is back.',
      '#8  A dump valve moves', f'One contact off its stop, no vote: voice "leave now", power of tools and fans off, {x("P", "XV-35-1")} shut, pump off, doors free to open from inside. SL-35-1 does it by hard wire. Then 25,000 t of lead at up to 1,560 K run out in 10 min and stand {25000/9.65/ci.a:.2f} m deep: that is why the valves are locked and not only watched.',
      '#9  End of the permit', 'QT-1 is 0 and both doors are shut: wall valves shut, power off, key back, dump valves free. Only then may the reactor go over its low limit.',
      '#10  What the BAS may not do', 'It cannot open the tunnel door, a dump valve, or unlock the pumps. It shows, records and counts.']
@functools.lru_cache(None)
def loads_e(): return {r['tag']: float(r['kw']) for r in csv.DictReader(open(f'{HERE}/schedules/loads_E.csv'))}
def load_kw(t): return loads_e()[t]
def chains():
    """[(no., chain, measures, decides, acts, BAS)]"""
    return [('1', 'Gas alarm and trip', 'Detectors of set F, three neighbours vote; three more in each air unit', 'GA-06-1 hydrogen, GA-06-2 oxygen', f'CP-32-1 to 3: valves, vent. {x("E", "EPO-32-S")}, P, {x("E", "EPO-21-O")}, {x("E", "EPO-32-O")}: power. Starters of the exhaust fans. Voice, strobes', 'shows, records'),
      ('2', 'Dump of oxygen', f'{x("P", "OD-21-LT-1")} to 3, {x("P", "OD-32-LT-1")} to 3. Faulty sensors alone never open it. Outside pressure, dock latch, coupling', 'CP-32-3', f'Tank valves shut; {x("P", "XV-21-5")}, 6 or {x("P", "XV-32-44")}, 45 open; fans of the room off', 'shows, records'),
      ('3', 'Room relief', 'None: the valve opens by its own spring. Three pressure sensors in each room for one that sticks open', 'the valve itself; CP-32-3', f'{x("P", "RV-21-1")}, 2, {x("P", "RV-32-1")}, 2; behind them {x("P", "XV-21-7")}, 8, {x("P", "XV-32-46")}, 47', 'alarm at 2 kPa'),
      ('4', 'Overfill, bond', f'Own switch of each tank at 97 %; {x("E", "BM-32-S")}, P, O over 10 ohm', 'CP-32-1 to 3', 'Fill valves shut', 'stops filling at 95 %'),
      ('5', 'Flood in the tunnel', f'{x("P", "LS-15-2")}, 3, 4: two of three. {x("P", "LS-15-1")}', 'SL-13-1', f'Door HD-13-1, {x("P", "XV-15-24")}, two air dampers, pump; {x("P", "XV-15-21")}, 22', 'shows, counts people'),
      ('6', 'Cistern', 'Four end contacts, any one; permit key; radioactivity', 'SL-35-1', f'Power off, {x("P", "XV-35-1")}, pumps, voice', 'shows, counts tags'),
      ('7', 'One of three large loads', f'Contacts of {x("E", "52-HC-A")}, B, {x("E", "52-AF")}, {x("E", "52-HP")}', f'{x("E", "IL-23-1")} of set E', 'Frees one breaker group', 'asks for the turn'),
      ('8', 'Vehicle charging', 'Meters of the chargers', f'{x("E", "LMV-29")} of set E', 'At most 40 % in all; 0 in step 0, feeders opened after 2 s', 'shows sum and limit'),
      ('-', 'BAS', 'Panel CP-06-4', 'its own program', 'Fan speed, cooling, exchange pipe at 0.1 %, treatment, tank cooling', 'runs it')]
# ---------------------------------------------------------------- sheets
def _start(no, title, sub, wh=None):
    from sheet import Sheet; from mech_draw import Dia; s = Sheet(no, title, 'No scale', sub, where=wh or where()); d = Dia(s); return s, d, d.bub
def where():
    import mech_props as PS; from shapely.geometry import box; return [(0, PS.prop_poly()), (22, box(-39, -300, 39, -278)), (-20, box(-39, -300, 39, -278))]
def HEAT(): from shapely.geometry import box; from shapely.ops import unary_union; return [(-24, unary_union([box(34, -384, 83.3, -304), box(-83.3, -384, -34, -304)]))]
def WET(): import mech_prop as PP; from shapely.geometry import box; a, b = PP.SH, PP.CI; return [(39, box(-a['hx'], a['y0'], a['hx'], a['y1'])), (-48, box(-b['hx'], b['y0'], b['hx'], b['y1']))]
def ptable(s, x0, y, kinds, size=8):
    import controls_model as C; S = C.system(); return s.table(x0, y, [('Kind', 18, 'c'), ('System', 132, 'l'), ('Number', 24, 'r'), ('Points each', 30, 'r'), ('Points', 24, 'r')], [(k, C.CTRL_NAMES[k], sum(e.kind == k for e in S.E), f'{sum(S.count[k].values())/max(1, sum(e.kind == k for e in S.E)):.0f}', sum(S.count[k].values())) for k in kinds], size=size, head='Points of this sheet')
def chain(s, d, y, inp, dec, outs, bas='shows and records, no order'):
    """hardwired chain: inputs, decision, outputs. y = middle"""
    from mech_draw import FIRE, INK; from controls_diag import IPC; n = len(outs); h = 12; st = 15; top = y+(n-1)*st/2
    d.box(28, y-19, 76, 38, inp, FIRE, 'w', .5, 6.6); d.line([(104, y), (124, y)], FIRE, .8, arrow=.8); d.box(124, y-19, 72, 38, dec, FIRE, '#fdeeee', .7, 6.8); d.line([(196, y), (208, y)], FIRE, .8); d.line([(208, top), (208, top-(n-1)*st)], FIRE, .8)
    for i, m in enumerate(outs): yy = top-i*st; d.line([(208, yy), (218, yy)], FIRE, .6, arrow=.8); d.box(218, yy-h/2, 132, h, m, FIRE, 'w', .3, 6.4)
    d.line([(160, y-19), (160, y-30)], IPC, .4, '--', arrow=.8); d.text(160, y-34, 'BAS: '+bas, 6.4, IPC); return y-38
def hall_ctl(no, pdf):
    from controls_diag import kinds_key; from mech_draw import wrap_text, INK, SUP, EXH, CHW, FIRE
    k = num(); h = k.h; PP = k.PP; s, d, b = _start(no, 'Propellant halls: diagrams and sequence', 'Halls V10 and V11: exhaust, catalyst, gas chain, locks'); y = 500
    s.t(24, 566, '1  Exhaust unit HXU-17, one for each hall', 11, w='bold'); d.box(28, y-10, 30, 20, 'inlets at\nthe roof', EXH, '#cfe3c8', size=6.2); d.line([(58, y), (300, y)], EXH, 1.1, arrow=(.06,)); d.filt(72, y-12, 8, 24, ''); d.box(108, y-12, 34, 24, 'Catalyst', INK, '#fdeccd', .5, 6.8); d.coil(166, y-12, 13, 24, ''); d.valve(172, y-20, CHW, act='M')
    d.line([(96, y), (96, y+24), (154, y+24), (154, y)], EXH, .8); d.damp(124, y+24, 9, FIRE)
    for i in range(3): yy = y+20-i*20; d.line([(204, y), (204, yy), (250, yy), (250, y)], EXH, .7); d.fan(227, yy, 7)
    d.text(227, y-31, f'3 fans, 2 on duty, {h.fan_q:.2f} m3/s each', 6.4); d.box(300, y-10, 46, 20, 'to the floor\nof the hall', SUP, '#d5e6f5', size=6.2); d.line([(270, y), (270, y-34), (300, y-34)], EXH, .6, arrow=.9); d.damp(284, y-34, 7, FIRE); d.box(300, y-42, 46, 16, f'heat exch. hall\n{h.xfer} L/s', INK, '#f7f4ee', size=6)
    for X, Y, m, n, to, t in ((66, y+22, 'AT', '1', (66, y), 'AI'), (76, y-24, 'DPT', '1', (76, y-12), 'AI'), (90, y-24, 'TT', '1', (90, y), 'AI'), (150, y-24, 'TT', '2', (150, y), 'AI'), (160, y+38, 'AT', '2', (160, y), 'AI'), (112, y+40, 'ZD', '1', (122, y+27), 'DO'), (134, y+40, 'ZS', '1', (127, y+27), 'DI'), (172, y-36, 'TV', '1', (172, y-26), 'AO'), (188, y-24, 'TT', '3', (188, y), 'AI'), (184, y+22, 'LSH', '1', None, 'DI'), (214, y+40, 'HS', '1', (222, y+26), 'DO'), (228, y+40, 'YS', '1', (228, y+27), 'DI'), (242, y+40, 'SC', '1', (232, y+26), 'AO'), (260, y+22, 'DPS', '1', (250, y+18), 'DI'), (276, y+22, 'FT', '1', (276, y), 'AI'), (262, y-46, 'ZD', '2', (282, y-37), 'DO'), (276, y-50, 'ZS', '2', (285, y-37), 'DI'), (322, y+22, 'TT', '4', (322, y+10), 'AI'), (338, y+22, 'PDT', '1', (338, y+10), 'AI')): b(X, Y, m, n, to, t)
    s.t(24, 434, '2  Gas chain, hardwired, one for each hall', 11, w='bold'); n = f_count(('GH',), 'Propellant')//2; e = chain(s, d, 384, f'{n} detectors in the hall,\n3 more in the air unit,\n2 of 3 neighbours', f'GA-06-1\nfault = tripped\ncabinet in 06RC01', [f'{x("P", "XV-32-1")} ff.: valves shut in 5 s, by CP-32-1, 2', f'Manifold to the vent, {x("P", "XV-32-19")} or 20', f'Pumps {x("P", "LP-32-1")} to 6 stop', f'{x("E", "EPO-32-S")} or P: power off in 1 s', 'Exhaust fans: full speed', 'Voice and strobes'])
    s.t(24, e-14, '3  Lock in the 3 m wall, four of them', 11, w='bold'); y = e-62; d.box(28, y-16, 70, 34, 'Propellant hall\n%.0f Pa' % h.dp_room, INK, '#cfe3c8', .5, 6.8); d.box(134, y-16, 80, 34, f'Lock  +{PP.DP["lock"]:.0f} Pa', INK, '#d5e6f5', .5, 7); d.box(250, y-16, 70, 34, 'Oxygen room\n%.0f Pa' % k.u.dp_room, INK, '#fbe3e1', .5, 6.8); [(d.box(xx, y-12, 6, 26, '', FIRE, '#f6b0aa')) for xx in (113, 229)]; d.line([(134, y), (100, y)], SUP, .6, arrow=.9); d.line([(214, y), (248, y)], SUP, .6, arrow=.9); d.fan(174, y+31, 6); d.line([(174, y+25), (174, y+18)], SUP, .6); s.t(184, y+29, 'LKF, from the heat exchanger hall', 6.4)
    b(116, y-26, 'ZS', '1', (116, y-12), 'DI'); b(232, y-26, 'ZS', '2', (232, y-12), 'DI'); b(174, y-28, 'PDT', '1', (174, y-16), 'AI'); b(156, y+31, 'YS', '1', (168, y+31), 'DI'); d.line([(121, y-26), (164, y-38), (227, y-26)], FIRE, .4); d.text(174, y-41, 'one door locks the other', 6.2, FIRE)
    ptable(s, 24, y-60, ('PHX', 'LCK', 'SAF')); wrap_text(s, 372, 566, ['#SEQUENCE']+seq_h(), 306, 10, low=20); q = kinds_key(s); s.notes(['#Gas numbers', 'One table for all sets: C-723, M-236.', '#Explosion', 'Whole hall: class I, division 2; top 3 m and round flanges division 1 (set E). Sensors are Ex ia IIC; their barriers stand in the panels outside.', '#Panels', 'BAS: CP-06-4 in 06RC07. Safety cabinets: C-723.', '#Set P', 'Tanks, valves, pumps: P-222, P-608, P-704.', '#Not designed', 'The two roof valves that let a hall go empty have no tag in set P and no points here.'], q-4); s.save(pdf)
def f_count(kinds, hall, unit=False):
    """detectors of set F in a hall; unit: those in its exhaust units"""
    return sum(r['kind'] in kinds and r['room'].startswith(hall) and ('inlet of' in ' '.join(map(str, r.values()))) == unit for r in csv.DictReader(open(f'{HERE}/schedules/F_devices.csv')))
def oxy_ctl(no, pdf):
    from controls_diag import kinds_key; from mech_draw import wrap_text, INK, SUP, EXH, CHW, FIRE, RET
    k = num(); u, l = k.u, k.l; PP = k.PP; q = k.cr; s, d, b = _start(no, 'Oxygen rooms: diagrams and sequence', 'Rooms V12 and V13: exhaust, gas chain, relief and dump'); y = 508
    s.t(24, 566, '1  Exhaust unit OXU-21, OXL-32', 11, w='bold'); d.box(28, y-10, 30, 20, 'inlets at\nthe floor', EXH, '#cfe3c8', size=6.2); d.line([(58, y), (300, y)], EXH, 1.1); d.filt(84, y-12, 8, 24, ''); d.coil(122, y-12, 13, 24, ''); d.valve(128, y-20, CHW, act='M'); d.text(150, y-20, 'coil: upper\nroom only', 6)
    for i in range(3): yy = y+20-i*20; d.line([(184, y), (184, yy), (230, yy), (230, y)], EXH, .7); d.fan(207, yy, 7)
    d.text(207, y-31, f'3 fans, 2 on duty, {u.fan_q:.1f} m3/s each', 6.4); d.box(300, y-10, 46, 20, 'under the roof', SUP, '#d5e6f5', size=6.4); [(d.line(P, c, .6, arrow=a), d.damp(284, P[0][1], 7, FIRE)) for P, c, a in (([(262, y-26), (300, y-26)], RET, .95), ([(300, y-42), (262, y-42)], SUP, .95))]; d.box(300, y-48, 46, 28, f'corridor deck 23\n{u.xfer} L/s each way', INK, '#f7f4ee', size=6)
    for X, Y, m, n, to, t in ((72, y+22, 'AT', '1', (72, y), 'AI'), (88, y-24, 'DPT', '1', (88, y-12), 'AI'), (128, y-36, 'TV', '1', (128, y-26), 'AO'), (146, y+22, 'TT', '1', (146, y), 'AI'), (110, y+22, 'LSH', '1', None, 'DI'), (194, y+40, 'HS', '1', (202, y+26), 'DO'), (208, y+40, 'YS', '1', (208, y+27), 'DI'), (222, y+40, 'SC', '1', (212, y+26), 'AO'), (180, y+40, 'XS', '1', None, 'DI'), (242, y+22, 'DPS', '1', (230, y+18), 'DI'), (258, y+22, 'FT', '1', (258, y), 'AI'), (250, y-26, 'AT', '2', (262, y-26), 'AI'), (274, y-58, 'ZD', '1', (283, y-45), 'DO'), (290, y-58, 'ZS', '1', (286, y-45), 'DI'), (322, y+22, 'TT', '2', (322, y+10), 'AI'), (338, y+22, 'PDT', '1', (338, y+10), 'AI')): b(X, Y, m, n, to, t)
    s.t(24, 434, '2  Gas chain, hardwired', 11, w='bold'); e = chain(s, d, 394, f'Detectors: {f_count(("GO",), "Upper oxygen")} upper room,\n{f_count(("GO",), "Lower oxygen")} lower, 3 more in each unit,\n2 of 3 neighbours', 'GA-06-2\nfault = tripped\ncabinet in 06RC01', [f'{x("P", "XV-21-1")} ff.: valves shut in 5 s, by CP-32-3', f'Header to the vent, {x("P", "XV-32-35")}', f'Pumps {x("P", "OP-32-1")}, 2 stop', f'{x("E", "EPO-21-O")}, {x("E", "EPO-32-O")}: power off in 1 s'])
    s.t(24, e-8, '3  Liquid, dump and relief, hardwired in CP-32-3', 11, w='bold'); Y = e-104; d.box(28, Y, 130, 72, '', INK, '#fdf4f3', .6, z=1); d.box(28, Y, 130, 16, '', INK, '#cfe6f6', .4, z=2); d.line([(28, Y+10), (158, Y+10)], CHW, .5, '--'); s.t(96, Y+5, f'liquid, trip at {PP.LIQ[0]:.2f} m', 6.2); s.t(32, Y+64, 'Oxygen room', 7, w='bold')
    for i in range(3): b(40+i*13, Y+30, 'LT', str(i+1), (40+i*13, Y+12), 'HW'); b(40+i*13, Y+50, 'PT', str(i+1), None, 'HW')
    s.t(82, Y+28, '2 of 3', 6.6); s.t(82, Y+48, '2 of 3', 6.6)
    d.line([(158, Y+56), (300, Y+56)], EXH, .9, arrow=.96); d.valve(186, Y+56, FIRE, act=''); d.valve(236, Y+56, FIRE, act='M'); d.text(186, Y+48, f'RV: opens by itself at {PP.SPL.gap:.0f} kPa', 6.2); d.text(242, Y+66, 'XV-21-7, 8 / XV-32-46, 47', 6.2); s.t(304, Y+54, f'2 x DN {q.rr["up"].dn} to the belly', 6.4)
    d.line([(158, Y+6), (300, Y+6)], CHW, .9, arrow=.96); d.valve(190, Y+6, FIRE, act='M'); d.valve(236, Y+6, FIRE, act='M'); d.text(212, Y+17, 'XV-21-5, 6 / XV-32-44, 45', 6.2); s.t(304, Y+4, 'dump DN 400, two in line', 6.4)
    d.box(182, Y-30, 100, 24, '2 level sensors read 0.10 m, or 1 and\nthe others faulty; AND space outside,\ndock latch open, no tanker coupled', FIRE, '#fdeeee', .6, 6.2); d.line([(213, Y-6), (213, Y+1), (190, Y+1), (190, Y+4)], FIRE, .5); d.line([(213, Y+1), (236, Y+1), (236, Y+4)], FIRE, .5); d.box(296, Y-28, 54, 20, 'two keys at\nMain control', FIRE, 'w', .4, 6.2); d.line([(296, Y-18), (282, Y-18)], FIRE, .5, arrow=.8); d.line([(40, Y), (40, Y-18), (182, Y-18)], FIRE, .5, arrow=.9)
    ptable(s, 24, Y-46, ('OHX', 'LCK', 'SAF')); wrap_text(s, 372, 566, ['#SEQUENCE']+seq_o(), 306, 9.6, low=20); w = kinds_key(s); s.notes(['#Gas numbers', 'One table for all sets: C-723, M-236.', '#AT-1', 'Copy of the three sensors in the unit. Points of set F, counted there.', '#Two of three', 'Faulty counts as tripped for the alarm and for shutting tank valves, not for the dump and not for the valves behind the relief.', '#Oxygen', 'Sensors and valves cleaned for oxygen. No division for explosion (set E), but nothing that burns.', '#Set P', 'Valves, relief, dump: P-222, P-607, P-705.'], w-4); s.save(pdf)
def cool_ctl(no, pdf):
    from controls_diag import kinds_key; from mech_draw import wrap_text, INK, SUP, HHW, CHW, FIRE, EXH
    k = num(); D = k.D; s, d, b = _start(no, 'Cooling machines of the tanks, interlock of large loads', 'Loops HCL-29, interlock IL-23-1, vehicle charging', HEAT()); y = 500; COLD = '#7a5bc0'
    s.t(24, 566, '1  Helium loop, typical of four', 11, w='bold'); d.box(30, y-22, 66, 44, f'Compressor\n{D.M[0].kw:.0f} kW, two at\neach hydrogen loop', INK, '#cfd8e0', .5, 6.6); d.box(158, y-22, 56, 44, 'Cold box,\ntwo turbines', INK, '#e2daf3', .5, 6.8); d.box(280, y-24, 66, 48, 'Tank\n(set P)', INK, '#fdf4e3', .5, 7); d.line([(96, y+12), (158, y+12)], EXH, .9, arrow=.5); d.line([(158, y-12), (96, y-12)], EXH, .9, '--', arrow=.5); d.line([(214, y+12), (280, y+12)], COLD, .9, arrow=.35); d.line([(280, y-12), (214, y-12)], COLD, .9, '--', arrow=.4); d.valve(256, y+12, COLD, act='M')
    d.line([(48, y-22), (48, y-46), (150, y-46)], HHW, .7, arrow=.8); d.line([(150, y-56), (72, y-56), (72, y-22)], HHW, .7, '--', arrow=.4); d.pump(110, y-56, 4.5, HHW, right=False); s.t(154, y-48, 'condenser water, aft plant', 6.4, c=HHW)
    for X, Y, m, n, to, t in ((40, y+38, 'HS', '1', (40, y+22), 'DO'), (54, y+38, 'YS', '1', (54, y+22), 'DI'), (68, y+38, 'XA', '1', (68, y+22), 'DI'), (82, y+38, 'NW', '1', (82, y+22), 'network'), (112, y+28, 'PT', '1', (112, y+12), 'AI'), (112, y-28, 'PT', '2', (112, y-12), 'AI'), (228, y+28, 'TT', '1', (228, y+12), 'AI'), (214, y+42, 'TT', '4', None, 'AI'), (228, y-28, 'TT', '2', (228, y-12), 'AI'), (256, y+30, 'TV', '1', (256, y+18), 'AO'), (244, y-28, 'VT', '1', (244, y-12), 'AI'), (34, y-40, 'TT', '3', (48, y-40), 'AI'), (92, y-68, 'FT', '1', (92, y-56), 'AI'), (110, y-70, 'HS', '2', (110, y-61), 'DO'), (124, y-70, 'YS', '2', None, 'DI'), (140, y+38, 'AT', '1', None, 'AI'), (182, y+38, 'HS', '3', (182, y+22), 'DO'), (198, y+38, 'XS', '1', (198, y+22), 'DI')): b(X, Y, m, n, to, t)
    s.t(24, 418, '2  Interlock IL-23-1 of set E: one group at a time', 11, w='bold'); Y = 374
    G = [('Tank cooling', f'52-HC-A, 52-HC-B\n{D.run:,.0f} kW mean', 'waits for days'), ('Arc furnace', f'52-AF\n{load_kw("FAB-23-AF1"):,.0f} kW', 'a melt is not stopped'), ('Hangar pumps', f'52-HP\n{load_kw("HPD-38-1"):,.0f} kW', 'a pump-down is not stopped')]
    for i, (a, m, w) in enumerate(G): X = 30+i*110; d.box(X, Y-4, 92, 34, a+'\n'+m, FIRE, 'w', .5, 6.8); d.text(X+46, Y-9, w, 6.2); d.line([(X+46, Y-14), (X+46, Y-28)], FIRE, .7, arrow=(.9,))
    d.box(30, Y-46, 312, 18, 'IL-23-1: relays in TSG-B and in both cooling switches, two wires on two ways. No signal = breaker open', FIRE, '#fdeeee', .7, 6.8); d.line([(186, Y-46), (186, Y-56)], '#7a3e9d', .4, '--', arrow=.8); d.text(186, Y-60, 'BAS: asks for the turn of the cooling (HS-3), shows whose turn it is', 6.4, '#7a3e9d')
    n = s.table(24, Y-74, [('Asks', 56, 'l'), ('Cooling on', 88, 'l'), ('Furnace on', 88, 'l'), ('Hangar pumps on', 88, 'l')], [('Cooling', '-', 'waits for the end of the melt', 'waits for the end'), ('Furnace', 'cooling stops, 10 min, then on', '-', 'waits for the end'), ('Hangar pumps', 'cooling stops, 10 min, then on', 'waits for the end of the melt', '-'), ('Emergency launch', 'needs no pumps: vents open', 'as before', 'pumps stop, vents open')], size=7, head='Who waits for whom')
    ch = load_kw('VEH-29-CH1')+load_kw('VEH-29-CH2'); s.t(24, n-14, '3  Vehicle charging, load manager LMV-29 of set E', 11, w='bold'); Y = n-52
    d.box(30, Y, 72, 24, f'Chargers\n{ch:.0f} kW connected', INK, '#f3f5f7', .5, 6.8); d.line([(102, Y+12), (128, Y+12)], FIRE, .6, arrow=(.9,)); d.box(128, Y, 84, 24, f'LMV-29\nlimit {ch*.4:.0f} kW = 40 %', FIRE, '#fdeeee', .6, 6.8); d.line([(212, Y+12), (238, Y+12)], FIRE, .6, arrow=.9); d.box(238, Y, 104, 24, 'Step 0: limit 0. Not obeyed in 2 s:\nfeeders CH1, CH2 open', FIRE, 'w', .5, 6.4)
    n = s.table(24, Y-14, [('Vehicle', 60, 'l'), ('Number', 28, 'r'), ('Charger kW', 36, 'r'), ('Battery kWh', 38, 'r'), ('Alone, h', 32, 'r'), ('All on charge, h', 46, 'r')], [(a[0].capitalize(), a[1], f'{a[2]:.0f}', f'{a[3]:.0f}', f'{a[4]:.1f}', f'{a[5]:.1f}') for a in k.EP.charge()], size=7)
    ptable(s, 24, n-16, ('HCL',)); wrap_text(s, 372, 566, ['#SEQUENCE']+seq_c(), 306, 10, low=20); w = kinds_key(s); s.notes(['#Where', 'Compressors in the cold bays of the heat exchanger halls, M-238. Breakers: set E.', '#Assumed', f'Set points of the tank pressures, order of the start, times of the interlock: this set. The makers and set P must agree.', '#Units', 'kW in the boxes: connected power of one machine; "mean" is the average of all machines.'], w-4); s.save(pdf)
def water_ctl(no, pdf):
    from controls_diag import kinds_key; from mech_draw import wrap_text, INK, SUP, EXH, CHW, FIRE
    k = num(); t, c = k.t, k.c; s, d, b = _start(no, 'Shield tank tunnel and cistern: diagrams and sequence', 'V08 and V09: level, flood door, treatment, permit to enter', WET()); W = '#0a5c9e'
    s.t(24, 566, '1  Shield tank and tunnel', 11, w='bold'); Y = 446; d.box(30, Y, 250, 98, '', INK, '#dbeaf4', .6, z=1); d.line([(30, Y+90), (280, Y+90)], W, .5, '--', z=2); d.box(60, Y+14, 200, 26, '', INK, 'w', .5, z=3); d.box(130, Y+8, 60, 44, '', INK, 'w', .5, z=3); d.box(131, Y+14.5, 58, 25, '', 'w', 'w', .1, z=3.2); d.text(160, Y+46, 'dome', 6.4); d.box(262, Y+10, 7, 34, '', FIRE, '#f6b0aa', .5, z=5); d.box(280, Y, 8, 98, '', INK, '#cfd3d6', .4, z=2); d.line([(260, Y+14), (300, Y+14)], INK, .4, z=3); d.line([(260, Y+40), (300, Y+40)], INK, .4, z=3); d.text(238, Y+5, 'door HD-13-1', 6.2, FIRE); d.text(72, Y+34, 'end room, refuge', 6.2)
    [b(X, Y+22, 'LS', n, (X, Y+15), 'HW') for X, n in ((216, '15-2'), (160, '15-3'), (72, '15-4'))]; b(110, Y+34, 'AT', '1', None, 'AI'); b(44, Y+78, 'LT', '15-1', (44, Y+90), 'AI'); b(60, Y+78, 'LT', '15-2', (60, Y+90), 'AI'); b(76, Y+78, 'LS', '15-1', (76, Y+90), 'HW'); b(100, Y+66, 'TT', '2', None, 'AI')
    d.fan(322, Y+58, 7); d.line([(315, Y+58), (296, Y+58), (296, Y+32), (240, Y+32)], SUP, .8, arrow=.95, z=6); d.valve(292, Y+32, FIRE, act=''); d.text(322, Y+68, 'TUF-13-A, B', 6.2); [b(X, Yy, m, n, to, q) for X, Yy, m, n, to, q in ((308, Y+42, 'HS', '1', (318, Y+52), 'DO'), (322, Y+40, 'YS', '1', (322, Y+51), 'DI'), (338, Y+44, 'FT', '1', (328, Y+54), 'AI'), (300, Y+80, 'TT', '1', (296, Y+58), 'AI'), (314, Y+82, 'MT', '1', None, 'AI'), (300, Y+22, 'ZS', '1', (294, Y+30), 'DI'), (272, Y-10, 'ZS', '2', (267, Y+10), 'DI'), (286, Y-10, 'ZS', '3', None, 'DI'), (300, Y-10, 'QT', '1', None, 'network'))]
    e = chain(s, d, 400, 'LS-15-2, 3, 4: two of three\nLS-15-1: one', 'SL-13-1', ['Door HD-13-1 and two air dampers shut', f'{x("P", "XV-15-24")} shut, pump {x("P", "SU-15-3A")}, B on', f'{x("P", "XV-15-21")}, 22 shut at high level'], 'shows, records, counts people')
    s.t(24, e-8, '2  Cistern', 11, w='bold'); Y = e-106; d.box(30, Y, 220, 70, '', INK, '#f3f1ea', .6, z=1); d.text(140, Y+40, f'Cistern, {c.area:,.0f} m2', 7.4); [(d.line([(60+i*40, Y+86), (60+i*40, Y+62)], W, 1.2, arrow=.95), d.valve(60+i*40, Y+78, FIRE, v=True, act='')) for i in range(4)]; s.t(204, Y+80, 'four dump inlets of the reactor', 6.4); [b(74+i*40, Y+78, 'ZS', f'2.{i+1}', (63+i*40, Y+78), 'HW') for i in range(3)]; b(192, Y+70, 'ZS', '2.4', (183, Y+78), 'HW')
    d.box(36, Y-10, 26, 10, 'sump', INK, '#cfe6f6', .4, 6); d.pump(90, Y-14, 5, W); d.line([(62, Y-5), (76, Y-5), (76, Y-14), (190, Y-14)], W, .8, arrow=.95); d.valve(140, Y-14, FIRE, act=''); d.text(140, Y-20, 'XV-35-1', 6.2); s.t(194, Y-16, 'to the filters in 06RC19', 6.4); b(46, Y-20, 'LT', '35-1', (46, Y-10), 'AI'); b(66, Y-22, 'QT', '35-1', (66, Y-5), 'AI'); b(104, Y-26, 'SU', '35-2', (94, Y-18), 'DI')
    d.fan(280, Y+52, 7); d.line([(273, Y+52), (232, Y+52)], SUP, .9, arrow=.95); d.fan(280, Y+20, 7); d.line([(232, Y+20), (273, Y+20)], EXH, .9, arrow=.8); [d.damp(256, Y+h, 9, FIRE) for h in (52, 20)]; s.t(292, Y+34, f'CVF-35-1 to 4\n{c.q:.0f} m3/s', 6.4); [b(X, Yy, m, n, to, q) for X, Yy, m, n, to, q in ((300, Y+58, 'HS', '1', (286, Y+54), 'DO'), (316, Y+58, 'YS', '1', None, 'DI'), (262, Y+36, 'ZS', '1', (256, Y+46), 'DI'), (262, Y+68, 'FT', '1', (262, Y+52), 'AI'), (50, Y+16, 'AT', '1', None, 'AI'), (66, Y+16, 'MT', '1', None, 'AI'), (232, Y+8, 'QT', '1', None, 'network'), (300, Y+12, 'XS', '1', None, 'DI'))]
    e = chain(s, d, Y-62, '4 end contacts: any one\nPermit key, QT-35-1', 'SL-35-1', [f'Power off, by {x("E", "PTW-35")}', f'{x("P", "XV-35-1")} shut, pumps {x("P", "SU-35-2A")}, B stop', 'Voice "leave now", doors free from inside'], 'shows, records, counts tags')
    ptable(s, 24, e-6, ('TUN', 'CIS', 'SAF')); wrap_text(s, 372, 566, ['#SEQUENCE']+seq_t(), 306, 9.8, low=20); w = kinds_key(s); s.notes(['#Black bubbles', 'Numbers such as 15-2 are the tags of set P, for example LS-15-2.', '#Missing', 'The reactor maker has to give four end contacts and a lock for the dump valves. The coolant is lead: the test at the door is for lead dust, argon and oxygen.', '#Doors', 'HD-35-1 and 2 are locked while the reactor is hot or lead stands above: C-738.', '#Set P', 'P-224, P-225, P-706.', '#Reactor', 'With the permit out the reactor has no dump. How long that may last: reactor maker.'], w-4); s.save(pdf)
def trip_ctl(no, pdf):
    from sheet import Sheet, draw, label; from mech_draw import Dia, wrap_text, INK, FIRE; import mech_props as PS; from shapely.geometry import box; import controls_model as C
    k = num(); PP = k.PP; s = Sheet(no, 'Gas steps, safety chains, places of the panels', 'As shown', 'One table for the sets C, M, F, P and E; what is hardwired and what the BAS does', where=[*where(), *HEAT()]); G = PP.steps(); c = [('Step', 38, 'l'), ('Limit', 50, 'l'), ('Vote', 46, 'l'), ('What happens', 268, 'l'), ('Within', 28, 'r'), ('By', 34, 'c')]
    y = s.table(24, 552, c, G['H2'], size=8, head='1  Hydrogen, halls V10 and V11'); y = s.table(24, y-16, c, G['O2'], size=8, head='2  Oxygen, rooms V12 and V13')
    wrap_text(s, 508, 556, ['#Power off', PP.NEVER, '#Two of three', 'Three detectors that are neighbours. Any two over the limit trip. For alarm and for shutting valves a faulty detector or a cut wire counts as tripped, so one fault leaves "one of two". A bypass key takes out one detector at a time and is shown at the BAS.', '#Dump', PP.DUMP_VOTE, '#One detector alone', 'Gives the alarm only. A person looks and trips by the button.', '#Why not the BAS', 'It is not built or tested for safety, its network may be busy or down, and its program can be changed. The chains below work with the BAS switched off.', '#Reset', 'By hand with a key at the panel, never by the BAS.'], 168, 8.2, low=330)
    y = s.table(24, y-18, [('No.', 12, 'c'), ('Chain', 62, 'l'), ('What it measures', 172, 'l'), ('Who decides', 88, 'l'), ('What it moves', 246, 'l'), ('BAS', 66, 'l')], chains(), size=7.4, head='3  Which chain does what. 1 to 8 are hardwired or stand-alone, the last line is the BAS')
    sc = 1000; h = 186; Y0 = y-24-h; a = s.view(24, Y0, 190, h, -398., -h/2, sc, z=-24); s.t(24, y-16, f'4  Places of the panels, floor at -24 m, 1:{sc}', 11, w='bold'); q = PS.prop_poly(); t2 = lambda p: (p[1], -p[0]); draw(a, PS.T2(q), '#fbe9d2', INK, .3, 1); draw(a, PS.T2(box(-39, -300, 39, -278)), '#e4eefb', INK, .3, 1); [draw(a, PS.T2(box(*(sorted((e*34, e*83.3))[0], -384, sorted((e*34, e*83.3))[1], -304))), '#eef4ea', INK, .3, 1) for e in (1, -1)]
    P_ = {}
    for t, w, pl, m, X, Yy, z in SAFE:
        if m[:4] == 'heat': a.plot(*t2((X, Yy)), marker='s', ms=5, color=FIRE, zorder=6); label(a, *t2((X+(-9 if X > 0 else 9), Yy-6)), t, 2.1, FIRE)
    [label(a, *t2((e*66, -344)), 'heat exchanger hall\nno division', 2.) for e in (1, -1)]; [label(a, *t2((e*62, -262)), 'propellant hall\ndivision 1 and 2', 2.) for e in (1, -1)]; label(a, *t2((0, -289)), 'oxygen\nrooms', 2.); s.bar(30, Y0-14, sc)
    S = C.system(); p = next(p for p in S.pan.values() if any(e.kind == 'PHX' for e in p.eq)); s.table(236, y-24, [('Panel', 28, 'l'), ('Set', 14, 'c'), ('For', 128, 'l'), ('Place, all outside the classified areas', 142, 'l'), ('x', 22, 'r'), ('y', 24, 'r'), ('z', 20, 'r')], [(p.tag, 'C', 'BAS points of these halls', f'{p.room}, deck {p.deck}', '-', '-', '-'), ('GA-06-1, 2', 'F', 'Gas alarm, hydrogen and oxygen', '06RC01, beside board DU-06R (proposal)', '-', '-', '-')]+[(t, 'P' if t[:2] == 'CP' else 'C', w, pl+(' (proposal)' if t[:2] == 'CP' else ''), f'{X:.1f}', f'{Yy:.1f}', f'{z:.0f}') for t, w, pl, m, X, Yy, z in SAFE], size=7.4, head='Panels')
    s.notes(['#The table', 'Agreed for all sets. M-236 has the same words. Also on F-222, F-223 and P-608.', '#Within', 'Time from the signal to the last valve shut or breaker open.', '#The 5 minutes', f'A named leak gives {k.pc_leak:.2f} % while the fans run full. So the 1.0 % step never comes and the 0.4 % step has to end it.', '#Safety level', 'Target SIL 2 for chains 1, 2, 5, 6. Not worked out: failure rates come with the makes.', '#Wires', 'Red conduit, two ways. Hydrogen and oxygen chains in different conduits. Barriers for Ex ia in the panels outside.', '#Checked', 'Places of the five cabinets against the ship model, all runs and the hall doors.', '#Plan', 'Red squares: cabinets on the floor at -24 m. The other panels are on other decks, see the list.', '#Test', 'Each detector every 3 months with test gas, each chain once a year to the valve.'], 566); s.save(pdf)
SHEETS = (hall_ctl, oxy_ctl, cool_ctl, water_ctl, trip_ctl)
