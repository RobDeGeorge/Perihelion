"""C-718: spine cargo bays, nacelle drives, tank galleries, engine plants, corridors without rooms, inlets of the stair fans, airtight dampers behind the tank wall; and the points of these systems"""
import math
COR_T = '''TT-1|Corridor temperature|AI|10k thermistor|0-50 degC|P4 +-4 K, 30 min|15 min|
MT-1|Corridor humidity|AI|0-10 V|0-100 %|P4 over 70, 1 h|15 min|
TV-1|Cooling valve of the fan coil, PICV|AO|0-10 V|0-100 %||15 min|shuts without power
HS-1|Fan of the fan coil, start|DO|24 V relay|on = run||change|
YS-1|Fan runs|DI|current switch|closed = run|P3|change|
LSH-1|Water in the drain pan|DI|float switch|open = wet|P3|change|
PT-1|Pressure of the corridor|AI|4-20 mA, 0.05 %|0-120 kPa abs|P1 under 99.5 or over 104|1 s|
XS-1|Smoke in the corridor|DI|fire alarm panel|closed = alarm|P1|change|
XY-1|Dampers SD in the slab, hold open|DO|24 V relay|on = open||change|in series with the fire alarm panel and the pressure controller of both decks; shuts without power
ZS-1|Dampers SD in the slab, both shut|DI|end switches in series|closed = shut|P1 not shut 8 s after the order|change|'''
NCH_T = '''TT-1|Chilled water leaving|AI|Pt1000, well|0-50 degC|P2 over 8, 10 min|1 min|
TT-2|Chilled water entering|AI|Pt1000, well|0-50 degC||1 min|
TT-3|Condenser water leaving|AI|Pt1000, well|0-100 degC|P2 over 48|1 min|
FT-1|Evaporator flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|also hardwired to the chiller
FT-2|Condenser flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|also hardwired to the chiller
HS-1|Chiller, enable|DO|24 V relay|on = run||change|
HS-2|Chilled water pump NCHP, start|DO|24 V relay|on = run||change|
HS-3|Condenser water pump NCWP, start|DO|24 V relay|on = run||change|
YS-1|Both pumps run|DI|current switches in series|closed = run|P2|change|
SC-1|Chilled water pump speed|AO|0-10 V|0-100 %||1 min|holds the difference at the last unit
XA-1|Chiller fault|DI|dry contact|open = fault|P2|change|
NW-1|Chiller: load, kW, pressures, fault code|network|BACnet MS/TP|||15 min|'''
SMD_T = '''ZD-1|Smoke dampers SMD of the bays, open|DO|24 V relay|on = open||change|{n} outputs; also hardwired from the fire command panel
ZS-1|Smoke dampers SMD, open|DI|end switch|closed = open|P1 not as ordered 20 s after the order|change|{n} inputs
XS-1|Smoke in a bay, beam detector|DI|fire alarm panel|closed = alarm|P1|change|{n} inputs'''
TRA_T = '''XY-1|Openings TRA, in and out, hold open|DO|24 V relay|on = open||change|in series with the relays of the fire alarm panel and of the pressure controller; shuts without power
ZS-1|Openings TRA, both shut|DI|end switches in series|closed = shut|P1 not shut 8 s after the order|change|'''
NAMES = {'COR': 'Corridors without rooms', 'NCH': 'Chillers of the nacelle units', 'SMD': 'Smoke dampers of the spine cargo bays', 'TRA': 'Openings between halls and corridors'}
SPF_X = '''
XS-1|Smoke in the air of inlet 1|DI|fire alarm panel, duct detector|closed = smoke|P1|change|
XS-2|Smoke in the air of inlet 2|DI|fire alarm panel, duct detector|closed = smoke|P1|change|
ZD-1|Damper of inlet 1, order to open|DO|24 V relay|on = open||change|motor both ways, stays without power; the fire alarm panel has the last word
ZD-2|Damper of inlet 2, order to open|DO|24 V relay|on = open||change|as ZD-1
ZS-1|Damper of inlet 1 open|DI|end switch|closed = open|P1 both inlets shut, 5 s|change|
ZS-2|Damper of inlet 2 open|DI|end switch|closed = open|P1 both inlets shut, 5 s|change|'''
def add_all(D, add, pan, T):
    """equipment of this sheet: called by controls_model.system"""
    import mech_big as BG
    U = {u.tag: u for u in D.units}; g = {h.k: h for h in D.halls}; P = lambda t: (U[t].room, U[t].deck, pan['CP-'+t[5:]])
    for c in D.corr:
        r, d, p = P(c.unit)
        for i in range(c.n): add(f'COR-{c.no:02d}'+(str(i+1) if c.n > 1 else ''), 'COR', r, d, p, T(COR_T))
    r, d, p = P(g['NAC'].unit); [add(f'NCH-32-{i+1}', 'NCH', r, d, p, T(NCH_T)) for i in range(4)]
    r, d, p = P(g['SPB'].unit); [add(f'SMD-26-{s}', 'SMD', r, d, p, T(SMD_T, n=len(BG.SP['slots']))) for s in 'SP']
    for k in ('SPB', 'NAC', 'TNK'): r, d, p = P(g[k].unit); [add(f'TRA-{k}-{s}', 'TRA', r, d, p, T(TRA_T)) for s in 'SP']
def valves(D, picv, cwsz):
    o = []
    for c in D.corr: o.append((', '.join(f'{t}.TV-1' for t in c.tags), 'Cooling coil', 'PICV', picv(c.chw/c.n), f'{c.chw/c.n:.2f}', '0-10 V', 'spring', 'shut'))
    c = D.nac; return o+[('NCH-32-1 to 4.XV-1', 'Shut-off, evaporator and condenser, 4 each', 'Butterfly', c.sc[0], f'{c.q:.1f}', 'by hand', 'none', 'stays')]
def check(S, D, damp):
    """[(name, ok, text)]: dampers of the M schedule against the points"""
    import mech_model as MM; T = [r[0] for r in damp]; n = lambda k, t: sum(p[0].split('.')[0] == t for e in S.E if e.kind == k for p in e.pts); tg = {t.split('-')[1] for t in T if t[:3] == 'BHD' and t.count('-') == 2 and t[-2:] in ('-S', '-R', '-E') and t.split('-')[1] in D.rooms}
    air = {e.room for e in S.E if e.kind == 'ROOM' and any('Airtight' in p[1] for p in e.pts)}; m = {(p[0], int(p[7].split()[0])) for e in S.E if e.kind == 'SMD' for p in e.pts if 'outputs' in p[7]}
    return [('Stair inlets of the M schedule = orders ZD', sum(t[:4] == 'SID-' for t in T) == n('SPF', 'ZD-1')+n('SPF', 'ZD-2'), f'{sum(t[:4] == "SID-" for t in T)}'), ('Rooms with airtight dampers on the M schedule = rooms with such points', tg == air, f'{len(tg)} rooms'), ('Smoke dampers of the spine bays = outputs', sum(t[:4] == 'SMD-' for t in T) == 2*sum(q for _, q in m), f'{sum(t[:4] == "SMD-" for t in T)}'), ('Dampers of the corridors without rooms and of the openings: one order for two', sum(t[:3] == 'SD-' and t[-1:] != '6' and t.count('-') == 2 for t in T)+sum(t[:4] == 'TRA-' for t in T) == 2*(n('COR', 'XY-1')+n('TRA', 'XY-1')), f'{n("COR", "XY-1")+n("TRA", "XY-1")} orders')]
def seq(D):
    import mech_big as BG, mech_plant as MP; g = {h.k: h for h in D.halls}; S_ = BG.smoke_time(g['SPB']); e = BG.evap(); c = D.nac
    return ['#1  Units in the halls', f'TT-1 of the hall gives one load signal. Units on duty start and stop one after the other, least hours first, and share the load; TV-1 of each opens first, then the fan SC-1 rises from 30 %. Set point 26 degC when people are there, 30 degC when the hall is empty. Alarm P3 at 4 K over. A unit that stops is replaced by the standby unit within 30 s.',
      '#2  Tank galleries', f'The dew point is held, not the temperature: MT-1 and TT-1 give it, set point {e.dew:.0f} degC. TV-1 holds the leaving air at 12 degC. Dew point within 2 K of the water in the tank (TT of the plumbing set): alarm P2, both units run.',
      '#3  Nacelle chillers', f'One of two on each side runs when a unit asks for cooling for 10 min. Order: condenser pump, chilled water pump, 30 s flow, chiller. It stops the other way round. Water leaves at 6 degC. SC-1 holds the pressure difference at the last unit. Fault: the other chiller starts within 3 min; the hall has {g["NAC"].vol:,.0f} m3 of air and warms by less than {max(.1, math.ceil(10*(c.load*180/(g["NAC"].vol*1.23)))/10):.1f} K in that time. Changeover of duty every week. Second way out in use (C-716): nothing changes here, the condenser pump keeps to its two pipes.',
      '#4  Smoke in a spine bay', f'First beam detector: units of the side stop, openings TRA of the side shut in 5 s, voice. Second detector or flow switch: SMD of this bay opens; when ZS-1 proves it, both smoke fans of the side start. Only one bay of a side is open at a time, the first one. The gallery stays clear for {S_.t:.0f} s without a fan; people need {S_.walk:.0f} s. Not proved in 20 s: alarm P1, the fire officer opens the next damper by hand.',
      '#5  Smoke in the other halls', 'Units stop, openings TRA shut, both smoke fans start. In the engine plants the stairs L are put under pressure at the same time.',
      '#6  Corridors without rooms', 'HS-1 and TV-1 hold 24 degC, the fan runs at one speed. The two dampers SD stay open. Smoke or loss of pressure on this deck or on the deck the air comes from: SD shut in 5 s, fan off.',
      '#7  Inlets of the stair fans', 'ZD-1 is open and ZD-2 shut. Fire on any deck starts the fan. XS-1: ZD-2 opens, and when ZS-2 proves it, ZD-1 shuts. Both take 15 s, the fan runs on. Never both shut while the fan runs: the fire alarm panel holds this by hard wire, the BAS only shows it. Smoke at both: the inlet with the later alarm stays open, alarm P1. Test: every half year with the fan.',
      '#8  Rooms behind the tank wall', f'{sum(MP.MM.tight_room(D.byid[r]) for r in D.rooms)} rooms have airtight dampers BHD-room-S, -R, -E in place of FSD. XY-1 holds them open, in series with the relays of the fire alarm panel and of the pressure controllers on both sides of the wall. Any relay off: shut in 5 s. ZS-2 must close within 8 s, or alarm P1. Damper test as in the other rooms.',
      '#9  Loss of power', 'SD, TRA and BHD shut by spring. SID and SMD stay where they are. Pumps and chillers of the nacelles are normal loads and start again after the plant.']
def big_ctl(no, pdf):
    from sheet import Sheet; import controls_model as C; from controls_diag import kinds_key; from mech_draw import Dia, wrap_text, HHW, CHW, INK, SUP, RET, FIRE; import mech_big as BG
    S = C.system(); D = S.D; s = Sheet(no, 'Large halls, corridors, stair inlets: diagrams and sequence', 'No scale', 'Spine bays, nacelle drives, tank galleries, engine plants'); d = Dia(s); b = d.bub; n = len(BG.SP['slots']); c = D.nac
    s.t(24, 566, '1  Spine cargo bay, one side: units and smoke main', 11, w='bold'); d.box(30, 452, 320, 96, '', INK, '#fbfcfd', .5, z=1); d.line([(48, 530), (332, 530)], FIRE, 2.2); [d.fan(x, 530, 6, FIRE) for x in (40, 340)]
    for i in range(n): x = 72+i*48; d.line([(x, 527), (x, 512)], FIRE, .8); d.damp(x, 519, 8, FIRE, vert=False); s.t(x+7, 517, f'S{i+1}', 6.4); i and d.line([(x-24, 548), (x-24, 536)], INK, .3, '--')
    b(100, 498, 'ZD', '1', (74, 516), 'DO'); b(124, 498, 'ZS', '1', None, 'DI'); b(148, 498, 'XS', '1', None, 'DI'); b(330, 508, 'HS', '1', (340, 524), 'DO'); b(312, 508, 'YS', '1', None, 'DI'); s.t(160, 497, f'for each of {n} bays', 6.6)
    d.box(60, 458, 34, 22, 'SPB-26-1', INK, '#cfd8e0', size=6.2); d.line([(94, 469), (120, 469)], SUP, .8, arrow=.95); d.valve(52, 469, CHW, act='M'); b(108, 482, 'TT', '1', (104, 470), 'AI'); s.t(126, 467, 'air leaving; unit points as list HRU', 6.6); d.box(236, 458, 12, 14, 'TRA', FIRE, '#f6b0aa', size=5.4); d.line([(256, 465), (276, 465)], SUP, .7, arrow=.9); b(262, 480, 'XY', '1', (244, 472), 'DO'); b(280, 480, 'ZS', '1', None, 'DI'); s.t(280, 463, 'air of the spine corridor', 6.6); b(336, 482, 'TT, MT', '1', None, 'AI')
    s.t(24, 438, '2  Chillers of one nacelle', 11, w='bold'); y = 398
    for i in (0, 1): yy = y-i*46; d.box(150, yy-14, 70, 28, f'NCH-32-{i+1}'+('\nstandby' if i else '')+f'\n{c.kw} kW', INK, '#eaf3fb' if i == 0 else 'w', .5, 6.6); d.line([(220, yy+7), (300, yy+7)], CHW, .8, arrow=.6); d.line([(300, yy-7), (220, yy-7)], CHW, .8, '--', arrow=.3); d.pump(244, yy-7, 4.5, CHW, right=False); d.line([(150, yy+7), (70, yy+7)], HHW, .8, arrow=.6); d.line([(70, yy-7), (150, yy-7)], HHW, .8, '--', arrow=.4); d.pump(122, yy-7, 4.5, HHW)
    [d.line([(300, y+7), (300, y-39)], CHW, .8), d.line([(290, y-7), (290, y-53)], CHW, .8, '--'), d.line([(70, y+7), (70, y-39)], HHW, .8), d.line([(80, y-7), (80, y-53)], HHW, .8, '--')]; s.t(306, y+5, f'to NAC units, {c.q:.1f} L/s', 6.6, c=CHW); s.t(24, y+9, '45 degC pipe', 6.6, c=HHW); s.t(24, y-10, '38 degC pipe', 6.6, c=HHW); s.t(24, y-20, 'M-227', 6.6)
    for x, y_, a, m, to, k in ((236, y+22, 'TT', '1', (236, y+7), 'AI'), (264, y+22, 'FT', '1', (264, y+7), 'AI'), (270, y-22, 'TT', '2', (270, y-7), 'AI'), (244, y-22, 'HS', '2', (244, y-12), 'DO'), (257, y-22, 'SC', '1', None, 'AO'), (185, y+26, 'HS', '1', (185, y+14), 'DO'), (199, y+26, 'XA', '1', None, 'DI'), (136, y+22, 'TT', '3', (136, y+7), 'AI'), (108, y+22, 'FT', '2', (108, y+7), 'AI'), (122, y-22, 'HS', '3', (122, y-12), 'DO')): b(x, y_, a, m, to, k)
    s.t(24, 316, '3  Corridor without rooms', 11, w='bold'); y = 268; d.box(120, y-26, 230, 62, '', INK, '#fbfcfd', .5, z=1); d.box(118, y-36, 232, 10, 'Slab', INK, '#dfe3e6', .4, size=6.2); [(d.line([(x, y-52), (x, y+(10 if j == 0 else 22))], c_, .9, arrow=.3 if j == 0 else None), d.damp(x, y-31, 9, FIRE, vert=False)) for j, (x, c_) in enumerate(((140, SUP), (160, RET)))]
    d.box(196, y-4, 40, 20, 'FCU', INK, '#cfd8e0', size=7); d.line([(140, y+10), (196, y+10)], SUP, .9, arrow=.8); d.line([(236, y+6), (340, y+6)], SUP, .9, arrow=.95); d.valve(216, y-14, CHW, v=True, act='M'); d.text(140, y-56, 'S', 7, SUP); d.text(160, y-56, 'R', 7, RET); s.t(170, y-52, 'from the next deck with an air unit', 6.6)
    for x, y_, a, m, to, k in ((100, y-31, 'XY', '1', (136, y-31), 'DO'), (84, y-31, 'ZS', '1', None, 'DI'), (234, y-14, 'TV', '1', (221, y-14), 'AO'), (206, y+28, 'HS', '1', (206, y+16), 'DO'), (222, y+28, 'YS', '1', (222, y+16), 'DI'), (252, y-14, 'LSH', '1', None, 'DI'), (276, y-14, 'TT', '1', None, 'AI'), (292, y-14, 'MT', '1', None, 'AI'), (308, y-14, 'PT', '1', None, 'AI'), (324, y-14, 'XS', '1', None, 'DI')): b(x, y_, a, m, to, k)
    s.table(24, 192, [('Kind', 18, 'c'), ('System', 120, 'l'), ('Number', 24, 'r'), ('Points each', 30, 'r'), ('Points', 24, 'r')], [(k, C.CTRL_NAMES[k], sum(e.kind == k for e in S.E), f'{sum(S.count[k].values())/max(1, sum(e.kind == k for e in S.E)):.0f}', sum(S.count[k].values())) for k in ('COR', 'NCH', 'SMD', 'TRA', 'SPF')], size=8, head='Points of this sheet')
    wrap_text(s, 372, 566, ['#SEQUENCE']+seq(D), 306, 8.6, low=20); y = kinds_key(s); s.notes(['#Where', 'The points hang on the panel of the air unit that serves the hall or corridor. Remote modules in a box IP54 stand in the hall, on the panel trunk.', '#Points', 'Lists COR, NCH, SMD, TRA, SPF, HALL and HRU on the point sheets.', '#M sheets', 'M-230 to M-234 and M-708.', '#Stray field', 'Nothing with a relay or a disk stands on the nacelle walkway: valves are hydraulic and sensors passive, if the maker names a strong field.'], y-4); s.save(pdf)
