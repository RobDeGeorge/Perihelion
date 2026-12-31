"""Points, controllers, panels, networks, alarms and set points of the building automation system. Everything follows from the equipment of mech_plant; other trades come from their points_*.csv.   S = system()"""
import numpy as np, csv, glob, math, collections, functools, os, basis as B, mech_model as MM, mech_plant as MP, mech_sheets as SH; from sheet import DK, HERE; from mech_model import N
KINDS = ('AI', 'AO', 'DI', 'DO', 'network', 'HW')
# tag | what | kind | signal or device | range | alarm: priority and limit, delay | trend | note
DOAS_T = '''TT-1|Supply air temperature|AI|10k thermistor, averaging|0-50 degC|P3 +-2 K, 10 min|5 min|
TT-2|Mixed air temperature|AI|10k thermistor, averaging|0-50 degC||5 min|
TT-3|Air leaving the cooling coil|AI|10k thermistor, averaging|0-50 degC|P3 over 13.5, 15 min|5 min|holds the dew point
TT-4|Return air temperature|AI|10k thermistor|0-50 degC||5 min|
MT-1|Supply dew point|AI|4-20 mA, chilled mirror or capacitive|0-30 degC|P3 over 13.0, 30 min|5 min|
MT-2|Return relative humidity|AI|4-20 mA, 2 %|0-100 %|P3 over 60, 30 min|5 min|
TT-5|Chilled water leaving the coil|AI|10k thermistor, well|0-50 degC||15 min|
TT-6|Heating water leaving the coil|AI|10k thermistor, well|0-100 degC||15 min|
PT-1|Supply static pressure, 2/3 of the longest main|AI|4-20 mA|0-500 Pa|P3 +-50 Pa, 5 min|1 min|the lower of two sensors where the unit feeds two mains
PT-2|Return static pressure before the fan|AI|4-20 mA|-1000-0 Pa||5 min|
PT-3|Exhaust static pressure before the fan|AI|4-20 mA|-1000-0 Pa|P3 +-50 Pa, 5 min|5 min|
PT-4|Pressure of the duct zone to the reference tube|AI|4-20 mA|-50-+50 Pa|P2 +-15 Pa, 1 min|1 min|corridor sensor
FT-1|Supply air flow, fan inlet rings|AI|4-20 mA, 2 %|0-110 % of peak|P2 under 70 %, 5 min|1 min|
FT-2|Return air flow, fan inlet ring|AI|4-20 mA, 2 %|0-110 %||1 min|
FT-3|Exhaust air flow, fan inlet ring|AI|4-20 mA, 2 %|0-110 %|P3 under 80 %, 5 min|1 min|
DPT-1|Pressure drop, return filter MERV 8|AI|4-20 mA|0-500 Pa|P4 over 150|1 h|
DPT-2|Pressure drop, supply filter MERV 14|AI|4-20 mA|0-500 Pa|P4 over 250|1 h|
DPT-3|Pressure drop, grease and lint filter|AI|4-20 mA|0-500 Pa|P4 over 80|1 h|
DPT-4|Pressure drop, exhaust filter MERV 15|AI|4-20 mA|0-500 Pa|P4 over 300|1 h|
AT-1|CO2 in the supply air|AI|4-20 mA, infrared|0-2000 ppm|P2 over 600, 10 min|1 min|
AT-2|CO2 in the return air|AI|4-20 mA, infrared|0-5000 ppm|P2 over 1200, 10 min|1 min|
AT-3|Oxygen in the return air|AI|4-20 mA, zirconia|0-25 %|P1 under 19.5 or over 23.0|1 min|
AT-4|Organic vapours after the carbon bed|AI|4-20 mA, photoionisation|0-20 ppm|P3 over 2|15 min|
TT-7|Scrubber bed A temperature|AI|10k thermistor|0-120 degC|P2 over 95|1 min|
TT-8|Scrubber bed B temperature|AI|10k thermistor|0-120 degC|P2 over 95|1 min|
PT-5|Pressure of the scrubber bed under vacuum|AI|4-20 mA|0-120 kPa abs|P3 over 12 kPa while the bed is heated, 10 min|1 min|normal: 5 to 10 kPa
FT-4|Oxygen feed, mass flow|AI|4-20 mA|0-1 g/s||1 min|
TV-1|Cooling coil valve, two-way PICV|AO|2-10 V|0-100 %||5 min|spring return, opens without power
TV-2|Reheat coil valve, two-way PICV|AO|2-10 V|0-100 %||5 min|spring return, shuts without power
SC-1|Supply fan speed, one signal to all four|AO|0-10 V|0-100 %||1 min|
SC-2|Return fan speed|AO|0-10 V|0-100 %||1 min|
SC-3|Exhaust fan speed|AO|0-10 V|0-100 %||1 min|
SC-4|Scrubber blower speed|AO|0-10 V|0-100 %||5 min|
FV-1|Oxygen feed valve|AO|2-10 V|0-100 %||1 min|spring return, shuts
DPS-1|Air flow proof, supply|DI|differential switch|closed = flow|P2 no flow while on, 30 s|change|
DPS-2|Air flow proof, return|DI|differential switch|closed = flow|P2 no flow while on, 30 s|change|
DPS-3|Air flow proof, exhaust|DI|differential switch|closed = flow|P1 no flow in smoke mode, 60 s|change|also to the fire command panel
XS-1|Smoke detector tripped, supply duct|DI|dry contact, fire alarm panel|open = trip|P1|change|repeats the hardwired stop
XS-2|Smoke detector tripped, return duct|DI|dry contact, fire alarm panel|open = trip|P1|change|repeats the hardwired stop
PSH-1|High static trip, supply duct|DI|auxiliary contact|open = trip|P2|change|repeats the hardwired stop, reset by hand
PSL-1|Low static trip, return duct|DI|auxiliary contact|open = trip|P2|change|repeats the hardwired stop, reset by hand
LSH-1|Water in the drain pan|DI|float switch|open = wet|P2|change|
LSH-2|Leak on the floor under the unit|DI|leak cable relay|open = wet|P2|change|
HS-1|Selector HAND-OFF-AUTO not in AUTO|DI|dry contact|open = not auto|P4|change|
ZS-9|Access door open|DI|dry contact|open|P4|change|puts the UV lamps out by hard wire
HS-2|Supply fans, enable|DO|24 V relay|on = run||change|
HS-3|Return fans, enable|DO|24 V relay|on = run||change|
HS-4|Exhaust fans, enable|DO|24 V relay|on = run||change|
HS-5|UV-C lamps, enable|DO|24 V relay|on||change|
XV-1|Oxygen feed, stop valve|DO|24 V solenoid|on = open||change|shuts without power
XV-2|Scrubber: air to bed A, else to bed B|DO|24 V relay|on = A||change|
XV-3|Scrubber: vacuum on bed A|DO|24 V solenoid|on = open||change|shuts without power
XV-4|Scrubber: vacuum on bed B|DO|24 V solenoid|on = open||change|shuts without power
XV-5|Scrubber: hot water on bed A|DO|24 V solenoid|on = open||change|shuts without power
XV-6|Scrubber: hot water on bed B|DO|24 V solenoid|on = open||change|shuts without power
VFD-1|Supply fans A to D: speed, power, fault (12 values)|network|Modbus RTU||P2 fault|15 min|
VFD-2|Return and exhaust fans A, B: speed, power, fault (12 values)|network|Modbus RTU||P3 fault|15 min|
QT-1|Heat meters of both coils: flow, temperatures, energy|network|BACnet MS/TP|||15 min|'''
BID_T = '''ZSO-{n}|Isolation damper {n} open|DI|end switch|closed = open|P2 not open 30 s after the order|change|
ZSC-{n}|Isolation damper {n} shut|DI|end switch|closed = shut|P1 not shut 8 s after the order|change|
XY-{n}|Isolation damper {n}, open|DO|24 V relay to the electric drive with a spring|on = open||change|held open by current, spring shut: shuts on loss of power, on signal and on smoke; in series with the pressure and fire relays'''
STD_T = '''ZSO-S|Smoke transfer damper STD open|DI|end switch|closed = open|P1 not open 30 s after the order|change|also to the fire command panel
ZSC-S|Smoke transfer damper STD shut|DI|end switch|closed = shut|P1 not shut while no smoke mode|change|
XY-S|Smoke transfer damper STD, open|DO|24 V relay|on = open||change|also hardwired from the fire command panel; shuts without power'''
ROOM_T = '''TT-1|Room temperature|AI|wall sensor, room bus|0-50 degC|P4 +-3 K, 30 min|15 min|in the wall unit
MT-1|Room humidity|AI|wall sensor, room bus|0-100 %|P4 over 65, 1 h|15 min|in the wall unit
TT-2|Air leaving the unit|AI|10k thermistor|0-50 degC||15 min|
FT-1|Treated air flow, flow controller|AI|0-10 V|0-Vmax|P4 under 70 %, 10 min|15 min|
FCV-1|Treated air damper of the flow controller|AO|2-10 V|0-100 %||15 min|stays where it is without power
TV-1|Cooling valve, PICV|AO|0-10 V|0-100 %||15 min|{fail}
SC-1|Fan speed|AO|0-10 V|0-100 %||15 min|
OS-1|Room in use|DI|from the lighting sensor by network, dry contact as spare|closed||change|
LSH-1|Water in the drain pan|DI|float switch|open = wet|P3|change|also stops the pump-less units by hard wire
ZS-1|All fire and smoke dampers of the room open|DI|end switches in series|closed = open|P3 not open, 30 s|change|
ZS-2|All fire and smoke dampers of the room shut|DI|end switches in series|closed = shut|P1 not shut 20 s after the order|change|
XY-1|Fire and smoke dampers of the room, hold open|DO|24 V relay|on = open||change|in series with the relay of the fire alarm panel; shuts without power
SP-1|Set point, mode and lights from the wall unit (6 values)|network|room bus|||change|'''
CROP_X = [('AT-1', 'CO2 in the hall', 'AI', '0-10 V, infrared', '0-2000 ppm', 'P2 over 1000 or under 250, 10 min', '5 min', 'plants take CO2 up while the lamps are on'), ('TT-3', 'Air at the lowest plant level', 'AI', '10k thermistor', '0-50 degC', 'P3 over 29, 15 min', '15 min', ''), ('MT-2', 'Humidity between the plants', 'AI', '0-10 V', '0-100 %', 'P3 over 85, 1 h', '15 min', ''), ('LC-1', 'Lamps: level, energy, order to dim or shed (4 values)', 'network', 'BACnet/IP', '', 'P3 no answer', '15 min', 'to the lighting panel of the hall')]
from controls_fuel import FCL_T
import controls_big as BIG, controls_prop as PRO, controls_jump as JMP, controls_late as LAT
def T(txt, **k):
    o = []
    for l in txt.strip().split('\n'):
        q = [v.strip() for v in l.format(**k).split('|')]; assert len(q) == 8 and q[2] in KINDS, l; o.append(tuple(q))
    return o
def room_points(D, q):
    ty = B.TYPES[q.type]; crit = q.type in ('Electrical room', 'Telecom room', 'Computer room', 'Power room', 'Switchgear room', 'Battery room'); P = T(ROOM_T, fail='opens without power' if crit else 'shuts without power')
    if q.unit == 'CRAH' or q.unit == 'HRU': P = [p for p in P if p[0] not in ('SC-1', 'TV-1', 'TT-2')]
    if q.hhw > 0: P.append(('TV-2', 'Heating valve, PICV', 'AO', '0-10 V', '0-100 %', '', '15 min', 'shuts without power'))
    if q.clean: P += [('HS-1', 'Local air cleaner, enable', 'DO', '24 V relay', 'on = run', '', 'change', 'runs with the room or the machines'), ('YS-1', 'Local air cleaner runs', 'DI', 'current switch', 'closed = run', 'P3', 'change', ''), ('DPT-1', 'Local air cleaner, filters', 'AI', '0-10 V', '0-1000 Pa', 'P4 over 600', '1 h', '')]
    if q.unit == 'CAU': P = [tuple(v if j != 5 else {'MT-1': 'P3 over 80, 1 h', 'TT-1': 'P4 +-3 K, 30 min; P2 over 32'}[p[0]] for j, v in enumerate(p)) if p[0] in ('MT-1', 'TT-1') else p for p in P]+CROP_X
    elif q.people >= 6: P.append(('AT-1', 'CO2 in the room', 'AI', '0-10 V, infrared', '0-2000 ppm', 'P3 over 1000, 10 min', '5 min', 'opens the flow controller'))
    if q.type == 'Laboratory': P += [('ZS-3', 'Sash of the fume hood open', 'DI', 'switch at the sash', 'closed = open', '', 'change', 'exhaust to 100 %'), ('HS-3', 'Emergency button of the laboratory', 'DI', 'push button, lit', 'open = pressed', 'P1', 'change', 'exhaust to 100 % for 30 min'), ('XL-1', 'Lamp at the door, red', 'DO', '24 V', 'on', '', 'change', '')]
    if q.exh > .5: P += [('FT-2', 'Exhaust air flow, flow controller', 'AI', '0-10 V', '0-Vmax', 'P4 under 70 %, 10 min', '15 min', ''), ('FCV-2', 'Exhaust damper of the flow controller', 'AO', '2-10 V', '0-100 %', '', '15 min', 'stays where it is without power')]
    if q.press in ('+', '-') or str(q.press) in ('1', '-1', '5', '-5'): P.append(('PT-1', 'Pressure to the corridor', 'AI', '0-10 V', '-25-+25 Pa', 'P3 wrong sign, 5 min', '5 min', ''))
    if crit: P.append(('LSH-2', 'Leak under the unit and its pipes', 'DI', 'leak cable relay', 'open = wet', 'P2', 'change', 'shuts both water valves'))
    if q.n > 1 and q.unit in ('FCU', 'CAU'): P += [(f'TT-2.{i+1}', f'Air leaving unit {i+1}', 'AI', '10k thermistor', '0-50 degC', '', '15 min', '') for i in range(1, q.n)]+[(f'LSH-1.{i+1}', f'Water in the drain pan, unit {i+1}', 'DI', 'float switch', 'open = wet', 'P3', 'change', '') for i in range(1, q.n)]
    if MM.tight_room(D.byid[q.id]): X_ = {'ZS-1': ('ZS-1', 'Airtight dampers BHD of the room, all open', *[p for p in P if p[0] == 'ZS-1'][0][2:]), 'ZS-2': ('ZS-2', 'Airtight dampers BHD of the room, all shut', 'DI', 'end switches in series', 'closed = shut', 'P1 not shut 8 s after the order', 'change', 'spring, 5 s'), 'XY-1': ('XY-1', 'Airtight dampers BHD of the room, hold open', 'DO', '24 V relay', 'on = open', '', 'change', 'in series with the fire alarm panel and the pressure controllers of both zones; shuts without power')}; P = [X_.get(p[0], p) for p in P]
    return P
CRAH_T = '''TT-1|Air to the racks, cold aisle|AI|10k thermistor, 3 in average|0-50 degC|P2 over 27, 5 min; P1 over 32|1 min|
TT-2|Return air|AI|10k thermistor|0-50 degC||5 min|
TT-3|Supply air of the unit|AI|10k thermistor|0-50 degC|P2 over 22, 5 min|1 min|
MT-1|Dew point at the racks|AI|4-20 mA|0-30 degC|P3 over 15, 15 min|5 min|
PT-1|Pressure under the raised floor or cold aisle|AI|4-20 mA|0-50 Pa|P3 under 5|5 min|
TV-1|Chilled water valve, PICV|AO|2-10 V|0-100 %||1 min|spring return, opens without power
SC-1|Fan speed|AO|0-10 V|0-100 %||1 min|
DPS-1|Air flow proof|DI|differential switch|closed = flow|P2 no flow while on, 30 s|change|
LSH-1|Water in the drain pan or on the floor|DI|leak cable relay|open = wet|P2|change|
HS-1|Fan enable|DO|24 V relay|on = run||change|
VFD-1|Fan: speed, power, fault|network|Modbus RTU||P2 fault|15 min|'''
CH_T = '''TT-1|Chilled water leaving the chiller|AI|Pt1000, well|0-50 degC|P2 over 8, 10 min|1 min|
TT-2|Chilled water entering the chiller|AI|Pt1000, well|0-50 degC||1 min|
TT-3|Condenser water leaving|AI|Pt1000, well|0-100 degC|P2 over 48|1 min|
TT-4|Condenser water entering|AI|Pt1000, well|0-100 degC||1 min|
FT-1|Evaporator flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|
FT-2|Condenser flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|
FT-3|Flow in the bypass, both directions|AI|4-20 mA, magnetic|-100-+100 %||1 min|+ is flow to return
TV-1|Condenser water mixing valve|AO|2-10 V|0-100 %||5 min|keeps 28 degC at least; opens to the exchanger without power
SC-1|Secondary pump speed|AO|0-10 V|0-100 %||1 min|
SC-2|Condenser pump speed|AO|0-10 V|0-100 %||5 min|
FS-1|Flow proof, evaporator|DI|paddle or thermal switch|closed = flow|P2|change|also hardwired to the chiller
FS-2|Flow proof, condenser|DI|paddle or thermal switch|closed = flow|P2|change|also hardwired to the chiller
XA-1|Chiller fault|DI|dry contact|open = fault|P2|change|
AT-1|Refrigerant in the room|AI|4-20 mA, infrared|0-1000 ppm|P1 over 200|1 min|purge fan on at 200 ppm
AS-1|Refrigerant over 300 ppm|DI|second contact of the gas sensor|open = trip|P1|change|repeats the hardwired stop of chiller and pumps
LSH-1|Leak on the floor|DI|leak cable relay|open = wet|P2|change|
ZSO-1|Evaporator valve open|DI|end switch|closed||change|
ZSC-1|Evaporator valve shut|DI|end switch|closed||change|
HS-1|Chiller enable|DO|24 V relay|on = run||change|
HS-2|Primary pump, start|DO|24 V relay|on = run||change|
HS-3|Condenser pump, start|DO|24 V relay|on = run||change|
HS-4|Secondary pump, start|DO|24 V relay|on = run||change|
XV-1|Evaporator valve, open|DO|24 V relay|on = open||change|stays where it is without power
HS-5|Purge fan with carbon bed|DO|24 V relay|on = run||change|also hardwired from the gas sensor
DPS-5|Purge fan, air flow proof|DI|differential switch|closed = flow|P2 no flow while on, 30 s|change|
CH-1|Chiller controller: 24 values|network|BACnet/IP||P3 as listed by the maker|5 min|
VFD-1|Three pumps: speed, power, fault (9 values)|network|Modbus RTU||P2 fault|15 min|
QT-1|Heat meter of the evaporator|network|Modbus RTU|||15 min|'''
CH2_T = '''XV-3|Two three-way valves to the second way out|DO|24 V relay|on = second way||change|spring return to the radiators; aft modules only
ZSO-3|Three-way valves stand at the second way out|DI|end switches in series|closed|P2 not as ordered, 60 s|change|'''
CHW_T = '''TT-1|Common supply to the riser|AI|Pt1000, well|0-50 degC|P2 over 8, 10 min|1 min|
TT-2|Common return from the riser|AI|Pt1000, well|0-50 degC||1 min|
FT-1|Secondary flow to the riser|AI|4-20 mA, magnetic|0-120 %||1 min|
DPT-1|Pressure difference, end of the worst deck|AI|4-20 mA|0-200 kPa|P2 under 40, 5 min|1 min|
DPT-2|Pressure difference, end of the second worst deck|AI|4-20 mA|0-200 kPa|P2 under 40, 5 min|1 min|
PT-1|System pressure at the highest point|AI|4-20 mA|0-1000 kPa|P2 under 80 or over 350|5 min|
FT-2|Make-up water|AI|pulse|litres|P3 over 50 L a day|15 min|
XV-1|Make-up valve|DO|24 V solenoid|on = open||change|shuts without power'''
DECKV_T = '''XV-1|Deck valves, chilled and heating water, open|DO|24 V relay|on = open||change|stay open without power; shut on a leak
ZSC-1|Deck valves shut|DI|end switches in series|closed = shut|P2 not shut 60 s after the order|change|
TT-1|Chilled water return of the deck|AI|Pt1000, well|0-50 degC||5 min|
PT-1|Chilled water pressure at the riser|AI|4-20 mA|0-2500 kPa|P3 +-15 %|5 min|
LSH-1|Water on the floor of the riser room|DI|leak cable relay|open = wet|P2|change|
LSH-2|Water in the corridor void, leak cable|DI|leak cable relay|open = wet|P2|change|
QT-1|Heat meters of the deck, chilled and heating water|network|BACnet MS/TP|||15 min|'''
HHW_T = '''TT-1|Heating water supply|AI|Pt1000, well|0-100 degC|P3 under 35, 15 min|5 min|
TT-2|Heating water return|AI|Pt1000, well|0-100 degC||5 min|
TT-3|Buffer tank, top|AI|Pt1000, well|0-100 degC||5 min|
TT-4|Buffer tank, bottom|AI|Pt1000, well|0-100 degC||5 min|
FT-1|Heating water flow|AI|4-20 mA, magnetic|0-120 %||5 min|
DPT-1|Pressure difference, end of the worst deck|AI|4-20 mA|0-200 kPa|P3 under 25, 5 min|1 min|
PT-1|System pressure at the highest point|AI|4-20 mA|0-1000 kPa|P3 under 80 or over 350|5 min|
SC-1|Pump speed, one signal|AO|0-10 V|0-100 %||1 min|
FS-1|Flow proof|DI|thermal switch|closed = flow|P2|change|
LSH-1|Leak on the floor|DI|leak cable relay|open = wet|P2|change|
HS-1|Pump 1, start|DO|24 V relay|on = run||change|
HS-2|Pump 2, start|DO|24 V relay|on = run||change|
HS-3|Heat pump 1, enable|DO|24 V relay|on = run||change|
HS-4|Heat pump 2, enable|DO|24 V relay|on = run||change|
HP-1|Heat pump controllers: 2 x 20 values|network|BACnet/IP||P3 as listed by the maker|5 min|
VFD-1|Pumps: speed, power, fault (6 values)|network|Modbus RTU||P3 fault|15 min|'''
RAD_T = '''TT-1|Ammonia to the radiators|AI|Pt1000, well|-80-+80 degC||1 min|
TT-2|Ammonia from the radiators|AI|Pt1000, well|-80-+80 degC|P2 under -55 or over 40|1 min|
TT-3|Condenser water to the exchangers|AI|Pt1000, well|0-100 degC|P2 over 48|1 min|
TT-4|Condenser water from the exchangers|AI|Pt1000, well|0-100 degC|P2 under 5|1 min|
TT-5|Ammonia into the exchangers|AI|Pt1000, well|-80-+80 degC|P2 under 0, 2 min|1 min|the glycol water freezes at -13
TS-5|Ammonia into the exchangers under -5|DI|second sensor, trip relay|open = trip|P1|change|repeats the hardwired stop: ammonia valves of the exchangers shut, condenser pumps run on
PDS-1|Leak in a double wall: pressure in the gap|DI|pressure switches in series|open = leak|P1|change|also hardwired: both valves of that exchanger shut
FT-1|Ammonia flow|AI|4-20 mA, ultrasonic|0-120 %|P2 under 50 %, 1 min|1 min|
PT-1|Ammonia pressure, pump inlet|AI|4-20 mA|0-4 MPa|P1 falls 50 kPa in 1 min|1 min|leak
TT-A|Panel temperatures, bank A (12)|AI|Pt1000 on the pipe|-150-+80 degC|P3 under -60|5 min|12 inputs
TT-B|Panel temperatures, bank B (12)|AI|Pt1000 on the pipe|-150-+80 degC|P3 under -60|5 min|12 inputs
AT-1|Sun on bank A|AI|4-20 mA|0-1500 W/m2||5 min|
AT-2|Sun on bank B|AI|4-20 mA|0-1500 W/m2||5 min|
SC-1|Ammonia pump speed|AO|0-10 V|0-100 %||1 min|
TV-1|Bypass round the radiators|AO|4-20 mA|0-100 %||1 min|shuts without power: all flow through the radiators
XV-A|Panel valves, bank A (12)|DO|28 V latching|on = open||change|stay where they are; 12 outputs
XV-B|Panel valves, bank B (12)|DO|28 V latching|on = open||change|stay where they are; 12 outputs
HS-1|Ammonia pumps, start (3)|DO|24 V relay|on = run||change|3 outputs
FS-1|Ammonia pump runs (3)|DI|current switch|closed = run|P2|change|3 inputs'''
MULT = {'TT-A': 12, 'TT-B': 12, 'XV-A': 12, 'XV-B': 12, ('RAD', 'HS-1'): 3, ('RAD', 'FS-1'): 3}
OGA_T = '''AT-1|Hydrogen in the room, two sensors at the ceiling|AI|4-20 mA, catalytic|0-4 % (100 % LEL)|P1 over 0.4 %|1 min|2 inputs; also hardwired trip
AT-2|Hydrogen in the oxygen line|AI|4-20 mA|0-4 %|P1 over 0.5 %|1 min|
FT-1|Oxygen made|AI|4-20 mA, Coriolis|0-200 kg/day||1 min|
TT-1|Stack temperature|AI|Pt1000|0-120 degC|P2 over 85|1 min|
SC-1|Stack current|AO|4-20 mA|0-100 %||1 min|
HS-1|Oxygen maker, enable|DO|24 V relay|on = run||change|
XA-1|Oxygen maker fault|DI|dry contact|open = fault|P2|change|
ZS-1|Exhaust air flow proof|DI|differential switch|closed = flow|P1|change|hardwired permit
OGA-1|Package controller: 30 values|network|BACnet/IP||P2 as listed by the maker|1 min|'''
SAB_T = '''TT-1|Reactor temperature|AI|thermocouple transmitter|0-600 degC|P2 over 450|1 min|
FT-1|CO2 to the reactor|AI|4-20 mA, mass flow|0-300 kg/day||1 min|
FT-2|Hydrogen to the reactor|AI|4-20 mA, mass flow|0-60 kg/day||1 min|
PT-1|CO2 buffer pressure|AI|4-20 mA|0-1000 kPa|P3 over 900|1 min|
PT-2|CO2 vacuum main|AI|4-20 mA|0-120 kPa abs|P2 over 10|1 min|
AT-1|Hydrogen in the room|AI|4-20 mA, catalytic|0-4 %|P1 over 0.4 %|1 min|also hardwired trip
FCV-1|Hydrogen control valve|AO|4-20 mA|0-100 %||1 min|shuts without power
HS-1|Reactor, enable|DO|24 V relay|on = run||change|
HS-2|Vacuum pump 1, start|DO|24 V relay|on = run||change|
HS-3|Vacuum pump 2, start|DO|24 V relay|on = run||change|
YS-1|Vacuum pump 1 runs|DI|current switch|closed = run|P2|change|
YS-2|Vacuum pump 2 runs|DI|current switch|closed = run|P2|change|
SAB-1|Package controller: 20 values|network|BACnet/IP||P2|1 min|'''
GAS_T = '''PT-1|Nitrogen store|AI|4-20 mA|0-25 MPa|P2 under 5|15 min|
PT-2|Oxygen store|AI|4-20 mA|0-25 MPa|P2 under 5|15 min|
PT-3|Nitrogen main, after the reducer|AI|4-20 mA|0-1000 kPa|P2 +-20 %|1 min|
FT-1|Nitrogen to the cabin|AI|4-20 mA, mass flow|0-0.6 kg/s||1 min|
AT-1|Oxygen in the room|AI|4-20 mA, electrochemical|0-25 %|P1 under 19.5 or over 23.0|1 min|also hardwired horn
XV-1|Nitrogen make-up valve|DO|24 V solenoid|on = open||change|shuts without power
XV-2|Nitrogen main, stop valve|DO|24 V solenoid|on = open||change|shuts without power; in series with the high pressure switch'''
TCC_T = '''TT-1|Oxidiser temperature|AI|thermocouple transmitter|0-600 degC|P3 under 380 or over 450|1 min|
FT-1|Air flow|AI|4-20 mA|0-120 %||5 min|
AT-1|Gas analyser: 12 gases of the cabin air|network|BACnet/IP||P2 by gas limit|15 min|samples every deck in turn
HS-1|Oxidiser 1, enable|DO|24 V relay|on = run||change|
HS-2|Oxidiser 2, enable|DO|24 V relay|on = run||change|
XA-1|Oxidiser fault|DI|dry contact|open = fault|P3|change|'''
CPR_T = '''TT-1|Hot water to the scrubber beds|AI|Pt1000, well|0-120 degC|P3 under 82, 15 min|1 min|
PT-1|Vacuum main|AI|4-20 mA|0-120 kPa abs|P2 over 10|1 min|
HS-1|Vacuum pump 3, start|DO|24 V relay|on = run||change|
HS-2|Vacuum pump 4, start|DO|24 V relay|on = run||change|
HS-3|Hot water set 1, enable|DO|24 V relay|on = run||change|
HS-4|Hot water set 2, enable|DO|24 V relay|on = run||change|
YS-1|Vacuum pump 3 runs|DI|current switch|closed = run|P2|change|
YS-2|Vacuum pump 4 runs|DI|current switch|closed = run|P2|change|
XA-1|Hot water set fault|DI|dry contact|open = fault|P3|change|'''
PDR_T = '''ZSC-1|Pressure door shut and latched|DI|safety switch|closed = shut|P1 not shut 10 s after the order|change|also to the safety controller
ZSO-1|Pressure door held open|DI|contact of the door magnet|closed = held||change|
XA-1|Door fault, light curtain or closer|DI|dry contact|open = fault|P2|change|
'''+__import__('controls_dev').DVX_T
VNT_T = '''ZSC-V|Vent valves to space, both shut|DI|end switches in series|closed = shut|P1 not shut without order|change|2 valves VNT
ZSO-V|Vent valves to space, both open|DI|end switches in series|closed = open||change|
HS-V|Two keys for the vent valves turned|DI|key switches in series|closed|P1|change|the keys open the valves by hard wire; the BAS cannot'''
CAB_T = '''PT-1|Cabin pressure, sensor A|AI|4-20 mA, 0.05 %|0-120 kPa abs|P1 under 99.5 or over 104|1 s|middle of three
PT-2|Cabin pressure, sensor B|AI|4-20 mA, 0.05 %|0-120 kPa abs|P1 as above|1 s|
PT-3|Cabin pressure, sensor C|AI|4-20 mA, 0.05 %|0-120 kPa abs|P1 as above|1 s|
PDT-1|Pressure to the next deck above|AI|4-20 mA|-10-+10 kPa|P1 over 1.0 kPa|1 s|
AT-1|Oxygen partial pressure|AI|4-20 mA, zirconia|0-30 kPa|P1 under 19.5 or over 23.1|1 min|
PSL-1|Loss of pressure: rate over the limit of the zone, or under 98.0 kPa|DI|safety relay contact|open = trip|P1|change|repeats the hardwired chain
ZS-1|Pressure doors of the deck all shut|DI|end switches in series|closed = shut|P1 not shut 10 s after the order|change|
ZS-2|Relief valve open|DI|end switch|closed = open|P1|change|
XV-1|Close pressure doors and isolation dampers, by hand from the control room|DO|24 V relay to the safety relay|off = close||change|fail safe'''
SMK_T = '''XS-1|Fire alarm of the zone, first stage|DI|fire alarm panel, supervised|closed = alarm|P1|change|
XS-2|Fire alarm of the zone, second stage|DI|fire alarm panel, supervised|closed = alarm|P1|change|
HS-1|Fire command panel: smoke mode, by hand|DI|key switch|closed|P1|change|
HS-2|Fire command panel: zone off, by hand|DI|key switch|closed|P1|change|
PT-1|Pressure of the deck to the stair|AI|4-20 mA|-60-+60 Pa|P1 wrong sign in smoke mode, 60 s|1 s|
XL-1|Lamp: smoke mode proved|DO|24 V|on||change|flow proof, dampers and pressure all right
XL-2|Lamp: smoke mode fault|DO|24 V|on||change|'''
SPF_T = '''PT-1|Pressure of the stair, upper third|AI|4-20 mA|0-100 Pa|P1 under 12 or over 45, 30 s|1 s|
PT-2|Pressure of the stair, lower third|AI|4-20 mA|0-100 Pa|P1 as above|1 s|
SC-1|Fan speed|AO|4-20 mA|0-100 %||1 s|
YS-1|Fan runs|DI|current switch|closed = run|P1|change|
HS-1|Fan, start|DO|24 V relay|on = run||change|also hardwired from the fire command panel'''
BAY_T = '''PT-1|Bay pressure, sensor A|AI|4-20 mA|0-120 kPa abs|P1 over 107 or falls when not ordered|1 s|middle of three
PT-2|Bay pressure, sensor B|AI|4-20 mA|0-120 kPa abs||1 s|
PT-3|Bay pressure, sensor C|AI|4-20 mA|0-120 kPa abs||1 s|
PT-4|Bay vacuum|AI|4-20 mA, Pirani|0.001-10 kPa||1 s|
PDT-1|Pressure over the bay door seals|AI|4-20 mA|0-120 kPa|P1 loss of seal|1 s|
PT-5|Air store|AI|4-20 mA|0-4 MPa|P2 over 3.2|1 min|
TT-1|Bay air temperature|AI|Pt1000|-50-+80 degC|P2 under 5 on filling|10 s|
TT-2|Store temperature|AI|Pt1000|0-150 degC|P2 over 110|10 s|
ZS-1|Bay doors shut and locked|DI|safety switches|closed|P1|change|also hardwired
ZS-2|Personnel doors shut and locked|DI|safety switches|closed|P1|change|also hardwired
HS-1|Bay empty, key 1, bay master|DI|key switch|closed||change|also hardwired
HS-2|Bay empty, key 2, flight control|DI|key switch|closed||change|also hardwired
OS-1|Person found in the bay (radar)|DI|safety relay|open = person|P1|change|also hardwired
SC-1|Vacuum pumps, speed|AO|4-20 mA|0-100 %||10 s|
FCV-1|Fill valve|AO|4-20 mA|0-100 %||1 s|shuts without power
XV-1|Pump inlet valves|DO|24 V solenoid|on = open||change|shut without power
XV-2|Vent to space, two valves in series|DO|24 V solenoid|on = open||change|shut without power
HS-3|Vacuum pumps, start (4)|DO|24 V relay|on = run||change|4 outputs
YS-1|Vacuum pumps run (4)|DI|current switch|closed = run|P2|change|4 inputs
XL-1|Lights and horn of the bay|DO|24 V relay|on||change|
XV-3|Bay doors, permit to open|DO|24 V relay|on = permit||change|under 0.05 kPa only'''
HRU_T = '''TT-1|Air leaving the unit|AI|10k thermistor|0-50 degC||15 min|
TV-1|Cooling valve, PICV|AO|2-10 V|0-100 %||15 min|shuts without power
SC-1|Fan speed|AO|0-10 V|0-100 %||15 min|
YS-1|Fan runs|DI|current switch|closed = run|P3|change|
LSH-1|Water in the drain pan|DI|float switch|open = wet|P3|change|
HS-1|Fan, start|DO|24 V relay|on = run||change|'''
KXU_T = '''TT-1|Hood air|AI|10k thermistor|0-100 degC|P2 over 70|1 min|
TT-2|Air given back|AI|10k thermistor|0-50 degC|P3 +-3 K|5 min|
FT-1|Hood air flow|AI|4-20 mA|0-120 %|P3 under 80 %|1 min|
DPT-1|Pressure drop, filters|AI|4-20 mA|0-800 Pa|P4 over 600|1 h|
TV-1|Cooling valve, PICV|AO|2-10 V|0-100 %||5 min|opens without power
SC-1|Fan speed|AO|0-10 V|0-100 %||1 min|
YS-1|Fan runs|DI|current switch|closed = run|P2|change|
XS-1|Hood fire system tripped|DI|dry contact|open = trip|P1|change|also hardwired: gas and cookers off, fan stays on
HS-1|Fan, start|DO|24 V relay|on = run||change|'''
HALL_T = '''TT-1|Hall temperature (4 in average)|AI|10k thermistor|0-50 degC|P3 +-4 K, 30 min|15 min|
MT-1|Hall humidity|AI|4-20 mA|0-100 %|P3 over 75, 1 h|15 min|
AT-1|CO2 in the hall|AI|4-20 mA, infrared|0-5000 ppm|P2 over 1000 or, garden, under 300|5 min|
PT-1|Pressure of the hall to the corridor|AI|4-20 mA|-50-+50 Pa||5 min|
XS-1|Smoke detected by the beam detectors|DI|fire alarm panel|closed = alarm|P1|change|
HS-1|Smoke fans, start|DO|24 V relay|on = run||change|also hardwired from the fire command panel
YS-1|Smoke fans run|DI|current switch|closed = run|P1|change|'''
RFG_T = '''PT-1|Suction pressure, store and vault|AI|4-20 mA|0-4 MPa|P2 over 1.7, 30 min|1 min|1.33 MPa = -32 degC
PT-2|Suction pressure, loading dock|AI|4-20 mA|0-6 MPa|P3 over 3.4, 30 min|1 min|2.96 MPa = -6 degC
PT-3|Condensing pressure|AI|4-20 mA|0-10 MPa|P2 over 5.8|1 min|4.97 MPa = 14 degC
TT-1|Hot gas leaving the compressors|AI|Pt1000 on the pipe|0-150 degC|P2 over 120|1 min|
TT-2|Chilled water leaving the condenser|AI|Pt1000, well|0-50 degC|P3 over 14|1 min|
LT-1|Liquid CO2 in the receiver|AI|4-20 mA|0-100 %|P2 under 15|5 min|slow fall = leak
TV-1|Chilled water valve, PICV|AO|2-10 V|0-100 %||5 min|keeps the condensing pressure; opens without power
SC-1|Compressor speed, set value|AO|0-10 V|0-100 %||1 min|the rack controller keeps the suction pressure
HS-1|Rack, enable|DO|24 V relay|on = may run||change|
XA-1|Rack fault|DI|dry contact|open = fault|P2|change|
PS-1|High pressure cut-out|DI|switch, 7.2 MPa|open = tripped|P1|change|hardwired in the compressor circuit; reset by hand
JT-1|Power|network|BACnet MS/TP|||15 min|'''
RFC_T = '''TT-1|Air leaving the cooler|AI|Pt1000|-50-+30 degC||5 min|
TT-2|Coil, end of defrost|AI|Pt1000 on the pipe|-50-+30 degC|P3 under +8 at the end of defrost|1 min|
XV-1|Liquid valve, cooling on|DO|24 V solenoid|on = open||change|shuts without power
XV-2|Hot gas valve, defrost|DO|24 V solenoid|on = open||change|shuts without power
YS-1|Fan runs|DI|current switch|closed = run|P3|change|
HS-1|Fan, start|DO|24 V relay|on = run||change|'''
RFZ_T = '''TT-1|Zone temperature (4 in average)|AI|Pt1000|-50-+30 degC|{a1}|5 min|the vault also has a recorder with a battery
AT-1|CO2 near the floor, sensor 1|AI|4-20 mA, infrared|0-5 %|P2 over 0.5 %, P1 over 1.5 %|1 min|also hardwired: extract fan, horn and lamps at the doors
AT-2|CO2 near the floor, sensor 2|AI|4-20 mA, infrared|0-5 %|P2 over 0.5 %, P1 over 1.5 %|1 min|also hardwired: extract fan, horn and lamps at the doors
XS-1|Person locked in: button by the door|DI|push button, lit, battery|open = pressed|P1|change|horn on the bridge
ZSC-1|Cold doors shut|DI|end switches in series|closed = shut|P3 open 5 min|change|
XV-1|Liquid shut-off of the zone|DO|24 V solenoid|on = open||change|shuts without power, on a leak or on fire
XS-2|Smoke detected|DI|fire alarm panel|closed = alarm|P1|change|
ZD-1|Smoke damper of the zone, open|DO|24 V relay|on = open||change|insulated; also hardwired from the fire command panel
HS-1|CO2 extract and smoke fans, start|DO|24 V relay|on = run||change|also hardwired
YS-1|Fans run|DI|current switch|closed = run|P1|change|'''
FWP_T = '''TT-1|Condenser water to the exchangers|AI|Pt1000, well|0-100 degC|P2 over 40, 5 min|1 min|
TT-2|Condenser water from the exchangers|AI|Pt1000, well|0-100 degC|P2 over 48|1 min|
FT-1|Condenser water flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|
SC-1|Speed of the running pump|AO|0-10 V|0-100 %||1 min|holds 7 K
HS-1|Pump 1, start|DO|24 V relay|on = run||change|
HS-2|Pump 2, start|DO|24 V relay|on = run||change|starts when pump 1 fails
YS-1|Pump 1 runs|DI|current switch|closed = run|P2|change|
YS-2|Pump 2 runs|DI|current switch|closed = run|P2|change|'''
BHX_T = '''TT-1|Condenser water to the exchanger|AI|Pt1000, well|0-100 degC|P2 over 48|1 min|
TT-2|Condenser water from the exchanger|AI|Pt1000, well|0-100 degC|P2 over 40, 10 min|1 min|
TT-3|Shield water to the exchanger|AI|Pt1000, well|0-50 degC|P3 over 22, P2 over 24 while in use|1 min|the tank is full of heat at 24; the jump drive uses it too
FT-1|Condenser water flow|AI|4-20 mA, magnetic|0-120 %|P2 under 85 %, 30 s|1 min|
DPT-1|Condenser water over shield water pressure|AI|4-20 mA|-300-+300 kPa|P1 under 30|1 min|a leak must run towards the shield tank
RT-1|Gamma radiation at the condenser water pipe|AI|4-20 mA|0.1-1000 uSv/h|P1 over 2 x background|1 min|also hardwired: shuts XV-1
XV-1|Two shut-off valves, condenser water|DO|24 V relay|on = open||change|spring return; shut without power
ZSC-1|Shut-off valves shut|DI|end switches in series|closed = shut|P2 not as ordered, 60 s|change|
SC-1|Pump speed|AO|0-10 V|0-100 %||1 min|
HS-1|Condenser water pump, start|DO|24 V relay|on = run||change|
YS-1|Condenser water pump runs|DI|current switch|closed = run|P2|change|
HS-2|Shield water pump BSWP, start|DO|24 V relay|on = run||change|IL-BS-1 of set E, hard wire: never with the ammonia pumps NH3P
YS-2|Shield water pump BSWP runs|DI|current switch|closed = run|P2|change|'''
H2X_T = '''AT-1|Hydrogen at the ceiling, sensor 1|AI|4-20 mA, catalytic|0-4 %|P2 over 0.4 %, P1 over 1.0 %|1 min|also hardwired: battery off line at 1.0 %
AT-2|Hydrogen at the ceiling, sensor 2|AI|4-20 mA, catalytic|0-4 %|P2 over 0.4 %, P1 over 1.0 %|1 min|also hardwired: battery off line at 1.0 %
TT-1|Air leaving the hydrogen catalyst|AI|Pt1000|0-300 degC|P2 over 120|1 min|warmer than the room = hydrogen is burned
FT-1|Extract air flow|AI|4-20 mA|0-120 %|P2 under 80 %, 1 min|1 min|
DPS-1|Air flow proof|DI|differential switch|closed = flow|P1 no flow, 30 s|change|also hardwired: starts fan B
YS-1|Fan A runs|DI|current switch|closed = run|P2|change|
YS-2|Fan B runs|DI|current switch|closed = run|P2|change|
AT-3|CO in the cleaned air, behind the carbon|AI|4-20 mA, electrochemical|0-300 ppm|P2 over 9 ppm, P1 over 35 ppm|1 min|carbon used up, or more gas than it holds
HS-3|Damper X to the corridor|DO|24 V, safety relay|on = open||change|spring shut by AT-3 over 35 ppm or by the clean agent; the flap to the room opens with it
HS-4|Damper M, make-up air|DO|24 V, safety relay|on = open||change|spring shut, only while the clean agent is released
ZSO-1|Both dampers in the wall are open|DI|end switches in line|closed = open|P1 not open while a fan runs|change|
HS-1|Fan A, stop for service|DO|24 V relay|on = stop||change|runs when the relay or the BAS fails
HS-2|Fan B, start|DO|24 V relay|on = run||change|also started by the lost flow proof, hard wire
XA-1|Battery taken off line by gas|DI|dry contact|open = off line|P1|change|repeats the hardwired stop'''
HFX_T = '''AT-1|Hydrogen at the ceiling, sensor 1|AI|4-20 mA, catalytic|0-4 %|P2 over 0.4 %, P1 over 1.0 %|1 min|also hardwired: XV-1 shut at 1.0 %
AT-2|Hydrogen at the ceiling, sensor 2|AI|4-20 mA, catalytic|0-4 %|P2 over 0.4 %, P1 over 1.0 %|1 min|also hardwired: XV-1 shut at 1.0 %
TT-1|Air leaving the hydrogen catalyst|AI|Pt1000|0-300 degC|P2 over 120|1 min|warmer than the room = hydrogen is burned
FT-1|Extract air flow|AI|4-20 mA|0-120 %|P2 under 80 %, 1 min|1 min|
DPS-1|Air flow proof|DI|differential switch|closed = flow|P1 no flow, 10 s|change|also hardwired: XV-1 opens only with flow
YS-1|Fan A runs|DI|current switch|closed = run|P2|change|
YS-2|Fan B runs|DI|current switch|closed = run|P2|change|
AT-3|CO in the cleaned air, behind the carbon|AI|4-20 mA, electrochemical|0-300 ppm|P2 over 9 ppm, P1 over 35 ppm|1 min|carbon used up, or more gas than it holds
HS-3|Damper X to the corridor|DO|24 V, safety relay|on = open||change|spring shut by AT-3 over 35 ppm or by the clean agent; the flap to the room opens with it
HS-4|Damper M, make-up air|DO|24 V, safety relay|on = open||change|spring shut, only while the clean agent is released
ZSO-1|Both dampers in the wall are open|DI|end switches in line|closed = open|P1 not open while a fan runs|change|
HS-1|Fan A, start|DO|24 V relay|on = run||change|also hardwired with the start order
HS-2|Fan B, start|DO|24 V relay|on = run||change|also started by the lost flow proof, hard wire
PT-1|Hydrogen pressure after the shut-off valve|AI|4-20 mA|0-1000 kPa|P2 falls with the valve shut|10 s|outside the room
XV-1|Hydrogen shut-off valve outside the room|DO|24 V, safety relay|on = open||change|spring return; shut without power, and by excess flow
ZSC-1|Hydrogen valve is shut|DI|end switch|closed = shut|P1 not shut 5 s after the order|change|
XA-1|Fuel cell stopped by gas or flow|DI|safety relay contact|open = stopped|P1|change|repeats the hardwired stop'''
VP_ALARM = {'P1': ('Danger to life', 'Horn, all control rooms, wall panels of the deck, pager', '10 s', 'Must be accepted and cleared by hand'), 'P2': ('Loss of a system or of its standby', 'Control room, pager of the duty engineer', '1 min', 'Accept; clears itself'), 'P3': ('Comfort or efficiency suffers', 'Work list of the shift', '1 h', 'Clears itself'), 'P4': ('Maintenance', 'Work order, no sound', '1 day', 'Clears itself')}
def expand(P, sys=''):
    """rows that stand for several inputs"""
    n = lambda p: MULT.get((sys, p[0]), MULT.get(p[0], 0)) or next((int(w) for w in [p[7].split(' ')[0]] if w.isdigit() and ('inputs' in p[7] or 'outputs' in p[7])), 1); return [(p, n(p)) for p in P]
CTRL_K = ('OGA', 'SAB', 'GAS', 'TCC', 'CPR')
class Panel:
    def __init__(s, tag, room, deck, what): s.tag, s.room, s.deck, s.what = tag, room, deck, what; s.eq = []; s.trunk = 0
@functools.lru_cache(None)
def system():
    D = MP.design(); S = N(D=D); E = []; pan = {}; byid = D.byid                     # E = [(equipment tag, system, room, deck, panel, points)]
    def panel(tag, room, deck, what): return pan.setdefault(tag, Panel(tag, room, deck, what))
    def add(tag, kind, room, deck, p, P): E.append(N(tag=tag, kind=kind, room=room, deck=deck, panel=p.tag, pts=P)); p.eq.append(E[-1])
    of = {i: u for u in D.units for i in u.served}; std = {r[1] for r in SH.std_rows(D)}; vz = SH.zones(D)
    for u in D.units:
        p = panel('CP-'+u.tag[5:], u.room, u.deck, 'Air unit '+u.tag); n = max(1, len(u.outs)); P = T(DOAS_T); 
        for i in range(n):
            for k in 'SRE':
                if k != 'E' or u.exh: P += T(BID_T, n=f'{i+1}{k}')
        if u.tag in std: P += T(STD_T)
        add(u.tag, 'DOAS', u.room, u.deck, p, P)
    for t in D.ties: u = next(u for u in D.units if u.tag == t.u[0]); add(t.tag, 'TIE', u.room, u.deck, pan['CP-'+u.tag[5:]], T('''ZSO-1|Tie dampers open|DI|end switches in series|closed = open|P1 open in fire or pressure alarm|change|
ZSC-1|Tie dampers shut|DI|end switches in series|closed = shut||change|
XY-1|Tie dampers, open|DO|24 V relay|on = open||change|stay where they are without power'''))
    for q in sorted(D.rooms.values(), key=lambda q: q.id):
        u = of[q.id]; p = pan['CP-'+u.tag[5:]]; add('RC-'+q.id, 'ROOM', q.id, q.deck, p, room_points(D, q)); p.trunk += 1
        if q.unit == 'CRAH':
            for t in q.tags: add(t, 'CRAH', q.id, q.deck, p, T(CRAH_T)); p.trunk += 1
        if q.unit == 'HRU':
            for t in q.tags: add(t, 'HRU', q.id, q.deck, p, T(HRU_T))
    add(D.kxu.tag, 'KXU', D.kxu.room, 12, pan['CP-'+of[D.kxu.room].tag[5:]], T(KXU_T))
    for x in D.h2: add(x.tag, 'H2X', x.room, x.deck, pan['CP-'+of[x.room].tag[5:]], T(H2X_T if x.use == 'battery' else HFX_T))
    bh = collections.defaultdict(list); [bh[t.tag[:-1]].append(t) for t in D.bhd]
    for t, L in bh.items(): u = next(u for u in D.units if u.tag == L[0].unit); add(t, 'BHD', u.room, u.deck, pan['CP-'+u.tag[5:]], [p for d in L for p in T(BID_T.replace('Isolation', 'Bulkhead'), n=d.tag[-1])])
    p1 = {}
    for q in D.plant.values():
        for i, rm in enumerate(q.rooms): d = byid[rm].deck.no; p = panel(f'CP-{rm[:2]}-P{i+1}', rm, d, 'Plant module '+q.chs[i].tag); p1[(q.part, i)] = p; add(q.chs[i].tag, 'CH', rm, d, p, T(CH_T)+(T(CH2_T) if q.part == 'aft' else []))
        rm = q.hp_rooms[0]; d = byid[rm].deck.no; ph = panel(f'CP-{rm[:2]}-P{len(q.rooms)+1}', rm, d, 'Heat pumps and heating pumps') if rm not in q.rooms else p1[(q.part, 0)]; add('HHW-'+q.k, 'HHW', rm, d, ph, T(HHW_T)); add('CHW-'+q.k, 'CHW', rm, d, ph, T(CHW_T)); add('RAD-'+q.k, 'RAD', q.rooms[-1], byid[q.rooms[-1]].deck.no, p1[(q.part, len(q.rooms)-1)], T(RAD_T) if q.part == 'fwd' else [p for p in T(RAD_T) if p[0] not in ('TT-A', 'TT-B', 'XV-A', 'XV-B', 'HS-1', 'FS-1')]+T(LAT.PUMP4_T))
    for (z, part), H in sorted(D.hyd.items(), reverse=True):
        us = [u for u in D.units if u.z == z and u.part == part]
        if us: add(f'DV-{DK[z].no:02d}{"" if part == "fwd" else "A"}', 'DECKV', us[0].room, DK[z].no, pan['CP-'+us[0].tag[5:]], T(DECKV_T))
    AP = {'OGA': OGA_T, 'SAB': SAB_T, 'GAS': GAS_T, 'TCC': TCC_T, 'CPR': CPR_T}
    for rm, k in sorted(D.ap.items()):
        if k == 'RES': continue
        it = SH.ap_items(D, rm); p = panel(it[-1]['tag'], rm, byid[rm].deck.no, SH.AP_ITEMS[k][0]); add(k+'-'+rm, k, rm, byid[rm].deck.no, p, T(AP[k]))
    zones = []
    for z in sorted(DK, reverse=True):
        for part in ('fwd', 'aft'):
            us = [u for u in D.units if u.z == z and u.part == part]
            if us and z in (0, -4) and part == 'fwd':                                 # decks 23 and 24: one zone per compartment between the pressure bulkheads
                for k in 'AMPSDB': c = [r for r in DK[z].rooms if MM.comp_of(z, r.c.coords[0]) == k]; m = np.mean([r.c.coords[0] for r in c], 0); u = min(us, key=lambda u: (MM.comp_of(z, byid[u.room].c.coords[0]) != k, math.dist(byid[u.room].c.coords[0], m))); p = pan['CP-'+u.tag[5:]]; tag = f'{DK[z].no}-{k}'; zones.append((tag, z, part)); add('PZ-'+tag, 'CAB', u.room, DK[z].no, p, T(CAB_T)); add('SZ-'+tag, 'SMK', u.room, DK[z].no, p, T(SMK_T))
                continue
            if us: tag = f'{DK[z].no:02d}{"" if part == "fwd" else "A"}'; p = pan['CP-'+us[0].tag[5:]]; zones.append((tag, z, part)); add('PZ-'+tag, 'CAB', us[0].room, DK[z].no, p, T(CAB_T)); add('SZ-'+tag, 'SMK', us[0].room, DK[z].no, p, T(SMK_T))
    u = of['01BF01']; p = pan['CP-'+u.tag[5:]]; zones.insert(0, ('01', 88, 'fwd')); add('PZ-01', 'CAB', u.room, 1, p, T(CAB_T)); add('SZ-01', 'SMK', u.room, 1, p, T(SMK_T))
    for x in MP.stair_fans(D): us = [u for u in D.units if u.z == x.z and u.room in byid]; u = min(us, key=lambda u: byid[u.room].c.distance(byid[x.room].c)); add(x.tag, 'SPF', x.room, x.deck, pan['CP-'+u.tag[5:]], T(SPF_T+BIG.SPF_X))
    hu = next(u for u in D.units if u.room == '38PLAT')
    for r in ('38HS01', '38HP01'): add('BAY-'+r, 'BAY', r, 38, pan['CP-'+hu.tag[5:]], T(BAY_T))
    u23 = next(u for u in D.units if u.tag == D.garden.unit); add('GHU-23', 'HALL', u23.room, 23, pan['CP-'+u23.tag[5:]], T(HALL_T)); [add(f'GHU-23-{i+1}', 'HRU', u23.room, 23, pan['CP-'+u23.tag[5:]], T(HRU_T)) for i in range(D.garden.units)]
    for h in D.halls:
        u = next(u for u in D.units if u.tag == h.unit)
        for k in range(h.n): add(f'{h.k}-{h.no}{"" if h.n == 1 else "AB"[k]}', 'HALL', u.room, u.deck, pan['CP-'+u.tag[5:]], T(HALL_T))
        for i in range(h.n*h.units): add(f'{h.k}-{h.no}-{i+1}', 'HRU', u.room, u.deck, pan['CP-'+u.tag[5:]], T(HRU_T))
    c = D.cold; u = next(u for u in D.units if u.tag == c.unit); p = pan['CP-'+u.tag[5:]]
    for i in range(c.racks): add(f'REF-29-{i+1}', 'RFG', u.room, u.deck, p, T(RFG_T))
    for k, z in c.Z.items(): add(f'CZ-29-{z.pre}', 'RFZ', u.room, u.deck, p, T(RFZ_T, a1='P2 over %.0f, 1 h; P1 over %.0f' % (z.t+3, z.t+6) if k != 'dock' else 'P3 over 6, 1 h; P2 under -1')); [add(f'{z.pre}-29-{i+1}', 'RFC', u.room, u.deck, p, T(RFC_T)) for i in range(z.units)]
    fr = D.plant['fwd'].rooms[-1]; add('FWP-24', 'FWP', fr, byid[fr].deck.no, next(v for v in pan.values() if v.room == fr and v.tag[-3:-1] == '-P'), T(FWP_T)); he = next(h for h in D.halls if h.k == 'HEH'); u = next(u for u in D.units if u.tag == he.unit); [add(f'BHX-23-{i+1}', 'BHX', u.room, u.deck, pan['CP-'+u.tag[5:]], T(BHX_T)) for i in range(2)]
    import mech_fuel as FU
    for i, rm in enumerate(FU.FC_ROOMS): u = of[rm]; add(f'FCL-24-{i+1}', 'FCL', rm, 24, pan['CP-'+u.tag[5:]], T(FCL_T, n=f'{D.fuel.n//2}'))
    BIG.add_all(D, add, pan, T); PRO.add_all(D, add, pan, T); JMP.add_all(D, add, pan, T); LAT.add_all(D, add, pan, T)
    if D.lobby: u = next(u for u in D.units if u.tag == D.lobby.unit); p = pan['CP-'+u.tag[5:]]; add('LOB-29', 'HALL', u.room, 29, p, T(HALL_T)); add(D.lobby.tag, 'HRU', u.room, 29, p, T(HRU_T)); zones.append(('29', -24, 'fwd')); add('PZ-29', 'CAB', u.room, 29, p, T(CAB_T)); add('SZ-29', 'SMK', u.room, 29, p, T(SMK_T))
    for e in E:
        if e.kind == 'SMK' and e.tag[3:] in vz: e.pts += T(VNT_T)
    f = f'{HERE}/schedules/A_pressure_doors.csv'; S.doors = list(csv.DictReader(open(f))) if os.path.exists(f) else []
    for r in S.doors:
        z = 92-4*int(r['Deck']); m = (float(r['x']), float(r['y'])); part = 'aft' if m[1] < 0 and z > 4 else 'fwd'; us = [u for u in D.units if u.z == z and u.room in byid] or [of['01BF01']]; u = min(us, key=lambda u: (u.part != part, math.dist(byid[u.room].c.coords[0], m))); add(r['Door'], 'PDR', u.room, int(r['Deck']), pan['CP-'+u.tag[5:]], T(PDR_T))
    S.E = E; S.pan = pan; S.zones = zones
    # ---- inputs and outputs, controllers
    S.count = collections.defaultdict(collections.Counter); S.bypan = collections.defaultdict(collections.Counter)
    for e in E:
        for p, n in expand(e.pts, e.kind): S.count[e.kind][p[2]] += n; (e.kind != 'ROOM') and S.bypan[e.panel].__setitem__(p[2], S.bypan[e.panel][p[2]]+n)
    # panels: one controller 16 UI, 8 AO, 8 DO; modules 16 UI (AI or DI), 8 AO, 16 DO; 20 % spare; MS/TP trunks of 30 devices at most
    for p in pan.values():
        c = S.bypan[p.tag]; f = 1.2; ui = math.ceil((c['AI']+c['DI'])*f); ao = math.ceil(c['AO']*f); do = math.ceil(c['DO']*f); p.io = (c['AI'], c['DI'], c['AO'], c['DO'], c['network']); p.mod = (max(0, math.ceil((ui-16)/16)), max(0, math.ceil((ao-8)/8)), max(0, math.ceil((do-8)/16))); p.trunks = math.ceil(p.trunk/30)
    # ---- the other trades
    S.other = {}
    for d in 'PFET':
        f = f'{HERE}/schedules/points_{d}.csv'
        try: S.other[d] = [dict(r, kind={'BI': 'DI', 'BO': 'DO'}.get(r['kind'], r['kind'])) for r in csv.DictReader(open(f))]
        except OSError: S.other[d] = None
    return S
def points_rows(S):
    o = []
    for e in S.E:
        for p, n in expand(e.pts, e.kind):
            for i in range(n): o.append((e.tag, (p[0]+(f'.{i+1}' if n > 1 else ''))+' '+p[1], p[2], unit(p[4]) if p[2] in ('AI', 'AO') else '', '; '.join(v for v in ('alarm '+p[5] if p[5] else '', p[7]) if v)))
    return o
def unit(r):
    q = r.split(' '); return ' '.join(q[1:]) if len(q) > 1 else r if r in ('litres',) else ''
CTRL_NAMES = {'DOAS': 'Air units (DOAS)', 'TIE': 'Tie dampers between duct zones', 'ROOM': 'Rooms: fan coil, flow controllers, fire dampers', 'CRAH': 'Precision coolers', 'HRU': 'Hangar, garden and hall units', 'KXU': 'Kitchen unit', 'CH': 'Chiller modules', 'CHW': 'Chilled water distribution', 'HHW': 'Heating water', 'RAD': 'Ammonia loop and radiators', 'DECKV': 'Deck valves, meters and leak detection', 'OGA': 'Oxygen makers', 'SAB': 'CO2 reduction', 'GAS': 'Gas store and make-up', 'TCC': 'Trace gas cleaning', 'CPR': 'Scrubber regeneration', 'CAB': 'Cabin pressure, per zone', 'SMK': 'Smoke control, per zone', 'BHD': 'Bulkhead dampers', 'H2X': 'Extract of battery and fuel cell rooms', 'SPF': 'Stair pressurisation', 'BAY': 'Hangar bays', 'HALL': 'Garden, holds and machine halls', 'RFG': 'Refrigeration racks of the cold store', 'RFC': 'Air coolers of the cold store', 'RFZ': 'Zones of the cold store and seed vault', 'FWP': 'Condenser water of the fabrication hall', 'FCL': 'Fuel cell cooling loops', 'PDR': 'Pressure doors', 'BHX': 'Second way out through the heat exchanger halls', **BIG.NAMES, **PRO.NAMES, **LAT.NAMES, **JMP.NAMES}
