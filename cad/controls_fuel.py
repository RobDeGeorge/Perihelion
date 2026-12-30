"""C-717: cooling loops of the fuel cells, and the points of this system"""
FCL_T = '''TT-1|Water from the fuel cells|AI|Pt1000, well|0-120 degC|P2 over 74; P1 over 80|10 s|
TT-2|Water to the fuel cells|AI|Pt1000, well|0-120 degC|P2 over 60 or under 45|10 s|
FT-1|Flow of the cell loop|AI|4-20 mA, magnetic|0-120 %|P1 under 85 %, 10 s|10 s|
PT-1|Pressure at the pump inlet|AI|4-20 mA|0-600 kPa|P2 under 80|1 min|
LT-1|Level in the buffer|AI|4-20 mA|0-100 %|P2 under 40|1 min|
CT-1|Conductivity of the cell water|AI|4-20 mA|0-50 uS/cm|P2 over 5|15 min|ion filter used up
TT-3|Ammonia to the panels|AI|Pt1000, well|-80-+100 degC||10 s|
TT-4|Ammonia from the panels|AI|Pt1000, well|-80-+100 degC|P2 under 0 or over 55|10 s|
FT-2|Ammonia flow|AI|4-20 mA, ultrasonic|0-120 %|P1 under 85 %, 10 s|10 s|
SC-1|Speed of the cell water pump|AO|4-20 mA|0-100 %||10 s|100 % without signal
SC-2|Speed of the ammonia pump|AO|4-20 mA|0-100 %||10 s|100 % without signal
TV-1|Bypass of the exchanger|AO|4-20 mA|0-100 %||10 s|shuts without power: all water through the exchanger
XS-1|Fuel cell ordered to start|DI|dry contact, electrical plant|closed = start|P2|change|also hardwired: pumps and panel valves
HS-1|Pump A of the cell loop, start|DO|24 V relay|on = run||change|also hardwired
HS-2|Pump B of the cell loop, start|DO|24 V relay|on = run||change|also hardwired
HS-3|Ammonia pump A, start|DO|24 V relay|on = run||change|also hardwired
HS-4|Ammonia pump B, start|DO|24 V relay|on = run||change|also hardwired
YS-1|Cell loop pump runs|DI|current switches|closed = run|P1|change|
YS-2|Ammonia pump runs|DI|current switches|closed = run|P1|change|
XV-1|Panel pairs over to the fuel cell loop|DO|28 V latching|on = fuel cells||change|{n} outputs; stay where they are
ZSO-1|Panel pairs stand at the fuel cell loop|DI|end switches in series|closed|P1 not over 60 s after the order|change|{n} inputs
PDS-1|Leak in the double wall of the exchanger|DI|pressure switch|open = leak|P1|change|also hardwired: both valves of the exchanger shut
LSH-1|Leak on the floor|DI|leak cable relay|open = wet|P2|change|
AO-1|Highest output the cooling can take|AO|4-20 mA to the electrical plant|0-100 %||10 s|100 % = both pumps and all panels ready
XA-1|Cooling lost: fuel cell must stop|DI|safety relay contact|open = trip|P1|change|repeats the hardwired stop at 85 degC or no flow for 20 s'''
def fuel_ctl(no, pdf):
    from sheet import Sheet, DK; import controls_model as C, controls_text as CT, mech_plant as MP, mech_fuel as FU; from controls_diag import kinds_key, bay, IPC; from mech_draw import Dia, wrap_text, HHW, CHW, INK, EXH, FIRE; from mech_plan import fmt
    S = C.system(); D = S.D; f = D.fuel; q = D.plant['fwd']; Q = CT.seq(D, bay(D)); rm = D.byid[FU.FC_ROOMS[0]]; s = Sheet(no, 'Fuel cell cooling: control diagram and sequence', 'No scale', 'Two equal loops, one for each fuel cell unit', where=[(D.byid[r].deck.z, D.byid[r].fp) for r in FU.FC_ROOMS]); d = Dia(s); bb = d.bub
    s.t(24, 566, 'One loop of two', 11, w='bold'); y1, y2 = 505, 440
    d.box(34, y2-14, 70, y1-y2+28, f'Fuel cell unit\n{fmt(f.out)} kW current\n{fmt(f.fc)} kW heat', INK, '#fffdf4', .6, 7); d.box(150, y2-10, 26, 24, f'{f.buf:g} m3', HHW, 'w', size=6); d.text(163, y2-14, 'buffer', 6, va='top')
    d.line([(104, y1), (300, y1)], HHW, .9, arrow=.9); d.line([(300, y2), (176, y2)], HHW, .9, '--', arrow=.4); d.line([(150, y2), (104, y2)], HHW, .9, '--', arrow=.8); [d.pump(232, y2+k, 5, HHW, right=False) for k in (0, 14)]; d.line([(248, y2), (248, y2+14), (216, y2+14), (216, y2)], HHW, .5); d.hx(300, y2-10, 36, y1-y2+20, '', INK); d.text(318, y1+14, f'FCX, {f.A:.0f} m2, double wall', 6.6)
    d.valve(262, (y1+y2)/2+8, HHW, v=True, act='M'); d.line([(262, y1), (262, (y1+y2)/2+10)], HHW, .5); d.line([(262, (y1+y2)/2+6), (262, y2)], HHW, .5); d.line([(285, 420), (285, 545)], FIRE, .8, '-.'); d.text(281, 541, 'cabin', 6.6, FIRE, ha='right'); d.text(289, 541, 'outside', 6.6, FIRE, ha='left')
    d.line([(336, y1), (520, y1)], EXH, .9, arrow=.5); d.line([(520, y2), (336, y2)], EXH, .9, '--', arrow=.4); [d.pump(385, y2+k, 5, EXH, right=False) for k in (0, 14)]; d.line([(401, y2), (401, y2+14), (369, y2+14), (369, y2)], EXH, .5)
    for i in range(f.n//2): x = 470+i*52; d.box(x, y2+16, 40, y1-y2-32, f'pair {i+1}\n{f.pair:,.0f} kW', CHW, '#d9ecf7', .4, 6.6); d.line([(x+10, y1), (x+10, y1-16)], EXH, .6); d.line([(x+10, y2), (x+10, y2+16)], EXH, .6); d.valve(x+10, y1-8, EXH, v=True, act=''); d.valve(x+10, y2+8, EXH, v=True, act='')
    d.line([(520, y1), (470+(f.n//2-1)*52+10, y1)], EXH, .9); d.line([(520, y2), (470+(f.n//2-1)*52+10, y2)], EXH, .9, '--'); d.text(545, y1+20, 'From the forward banks. Three-way valves: chillers or fuel cells', 6.4)
    for x, y, a, b, to, k in ((124, y1+16, 'TT', '1', (124, y1), 'AI'), (204, y1+16, 'YS', '1', (232, y2+19), 'DI'), (190, y1+16, 'FT', '1', (190, y1), 'AI'), (138, y1+16, 'CT', '1', (138, y1), 'AI'), (124, y2-16, 'TT', '2', (124, y2), 'AI'), (163, y2+30, 'LT', '1', (163, y2+14), 'AI'), (204, y2-16, 'PT', '1', (212, y2), 'AI'), (222, y2-16, 'HS', '1, 2', (230, y2-5), 'DO'), (238, y2-16, 'SC', '1', (234, y2-5), 'AO'), (248, (y1+y2)/2+8, 'TV', '1', (260, (y1+y2)/2+8), 'AO'), (318, y2-26, 'PDS', '1', (318, y2-10), 'HW'), (350, y1+16, 'TT', '3', (350, y1), 'AI'), (430, y1+16, 'FT', '2', (430, y1), 'AI'), (425, y2-16, 'TT', '4', (425, y2), 'AI'), (376, y2-16, 'HS', '3, 4', (383, y2-5), 'DO'), (392, y2-16, 'SC', '2', (387, y2-5), 'AO'), (360, y2+34, 'YS', '2', (383, y2+19), 'DI'), (606, y1-8, 'XV', '1', (470+(f.n//2-1)*52+12, y1-8), 'DO'), (620, y1-8, 'ZSO', '1', None, 'DI'), (40, y1+30, 'XS', '1', (48, y1+14), 'HW'), (56, y1+30, 'AO', '1', (60, y1+14), 'AO'), (72, y1+30, 'XA', '1', (72, y1+14), 'HW'), (90, y2-26, 'LSH', '1', None, 'DI')): bb(x, y, a, b, to, k)
    wrap_text(s, 24, 398, ['#SEQUENCE']+Q['FCL'], 320, 9.6, low=16, col=(336, 398))
    fx = [x for x in D.h2 if x.use == 'fuel cell'][0]; s.t(372, 398, f'Hydrogen and extract of the room, {fx.tag} (the other room is the same)', 11, w='bold'); y = 300; d.box(430, y-40, 110, 76, '', INK, '#fffdf4', .6); d.box(455, y-34, 60, 30, 'Fuel cell unit', INK, 'w', .5, 6.6); d.text(485, y+6, f'room {fx.room}, {fmt(fx.vol)} m3', 6.4)
    d.line([(380, y-19), (455, y-19)], '#b07d00', .8, arrow=.4); d.valve(404, y-19, '#b07d00', act='S'); d.text(382, y-28, 'hydrogen', 6, ha='left'); bb(404, y+2, 'XV', '1', (404, y-14), 'HW'); bb(390, y-42, 'ZSC', '1', (402, y-22), 'DI'); bb(420, y-42, 'PT', '1', (420, y-19), 'AI')
    bb(450, y+26, 'AT', '1', None, 'HW'); bb(466, y+26, 'AT', '2', None, 'HW'); bb(560, y-19, 'XA', '1', (515, y-19), 'HW'); d.line([(525, y+36), (525, y+56), (545, y+56)], EXH, .8, arrow=.6); d.box(545, y+48, 24, 16, 'catalyst', FIRE, 'w', size=5.6); d.line([(569, y+56), (584, y+56)], EXH, .8)
    [d.line([(584, y+56), (584, y+56+k), (597, y+56+k)], EXH, .6) for k in (9, -9)]; [d.fan(603, y+56+k, 6) for k in (9, -9)]; [d.line([(609, y+56+k), (620, y+56+k), (620, y+56)], EXH, .6) for k in (9, -9)]; d.line([(620, y+56), (660, y+56)], EXH, .8, arrow=.8); d.text(640, y+46, 'corridor, X', 6)
    bb(576, y+32, 'TT', '1', (576, y+56), 'AI'); bb(603, y+80, 'HS', '1', (603, y+71), 'DO'); bb(617, y+80, 'YS', '1', (607, y+70), 'DI'); bb(603, y+32, 'HS', '2', (603, y+41), 'DO'); bb(617, y+32, 'YS', '2', (607, y+42), 'DI'); bb(634, y+70, 'FT', '1', (634, y+56), 'AI'); bb(648, y+70, 'DPS', '1', (648, y+56), 'HW'); bb(655, y+32, 'AT', '3', (655, y+56), 'AI')
    s.table(372, 236, [('Extract of each fuel cell room', 160, 'l'), ('', 60, 'r')], [('Leak assumed: hole, mm2', f'{FU.LEAK_A:g}'), ('Pressure over the room, kPa', f'{FU.LEAK_P:g}'), ('Hydrogen set free, L/s', f'{D.leak*1000:.1f}'), ('Factor for uneven mixing', f'{FU.H2_MIX:g}'), ('Limit, 25 % of the lower limit of 4 %', f'{25*FU.H2_LIM:g} %'), ('One fan, L/s', fmt(fx.q)), ('Air changes an hour', f'{fx.ach:.1f}'), ('Input of one fan, kW', f'{fx.kw:.2f}'), ('Fans', '1 + 1'), ('Power', 'life safety, A and B')], size=7.6)
    y = kinds_key(s); s.notes(['#Numbers', f'Cell loop {FU.FC_T[0]:.0f}/{FU.FC_T[1]:.0f} degC, {f.q:.1f} L/s, pump {f.dp:.0f} kPa, {f.kw:.1f} kW. Ammonia {FU.FC_NH3[0]:.0f}/{FU.FC_NH3[1]:.0f} degC, {f.n3:.1f} L/s, pump {f.n_dp:.0f} kPa, {f.n_kw:.1f} kW.', '#When something fails', f'Pump A stops: pump B by hard wire. One panel pair does not open: AO-1 goes to {(f.n//2-1)/(f.n//2)*100:.0f} %. No BAS: pumps at 100 %, TV-1 shut, panels stay, the loop runs on. One unit off: its {f.n//2} pairs go back to the chillers after 10 min.', '#Power', 'Pumps, valves and controller hang on the critical boards, unit 1 on side A, unit 2 on side B.', '#Sizing', 'Sheet M-228.', '#Points', 'Lists FCL and H2X on the point sheets.'], y-4); s.save(pdf)
