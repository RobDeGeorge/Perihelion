"""Design basis: the numbers every discipline works from. One source, so that the drawings cannot disagree. SI units.
Where a value follows an Earth code, that code is named; nothing here is certified, it is how a competent concept designer would start.
A discipline may ADD values it needs in its own file, but must not repeat or override one that is here."""
import math
# ---- the ship
GRAVITY = 9.81            # m/s2, normal to the decks, from field plates in the floors (given by the setting; the plates are 20 mm thick in the finish zone)
THRUST = 0.5              # m/s2 towards the bow at full power, so "sideways" to someone on a deck; 1.0 m/s2 for fixings
P_IN, P_OUT = 101.3, 0.   # kPa absolute, cabin and space
P_RELIEF, P_DESIGN = 106., 152.   # relief valves open; structural design = 1.5 x working pressure
CREW = 345                # berths: 77 crew cabins x 4, 12 pilot x 2, 10 officer x 1, 3 senior x 1
PEAK_ABOARD = 380         # with guests, used for life support and escape
# ---- height of one deck, metres above its own finished floor
PITCH, FINISH, SLAB, ROOM_H, HALL_H = 4.0, .02, .30, 3.40, 2.60
VOID_ROOM = (3.40, 3.70)  # 300 clear above a room ceiling: branch ducts to 200 deep, cables, sprinkler pipes
VOID_HALL = (2.60, 3.70)  # 1100 clear above a corridor ceiling: ALL mains run here. Lanes, looking along the corridor (u = distance from its centre line, corridor 2.60 wide):
LANES = dict(             # name: (u0, u1, z0, z1). Nothing may leave its lane except a branch, and branches cross at the height given
    supply=(-.65, .65, 3.38, 3.66),       # supply air main, max 1300 x 280 outside; branches leave at 3.42 to 3.62, straight into the room voids
    ret=(-.65, .65, 3.06, 3.34),          # return air main under it; high-level wall grilles in the rooms connect at 3.08 to 3.32
    wet=(-1.28, -.70, 2.86, 3.34),        # port or aft side: chilled water, heating, domestic water, drains, sprinkler main (lowest: drains)
    power=(.70, 1.28, 3.12, 3.34),        # starboard or forward side, upper: power trays, A over B kept 300 apart horizontally
    data=(.70, 1.28, 2.86, 3.04),         # below: data and controls tray, 80 under power with an earthed steel divider
    lights=(-1.28, 1.28, 2.60, 2.80))     # lights, sprinkler heads, detectors, speakers and the lift-out ceiling
BRANCH_CROSS = 3.42       # pipes and cables cross into rooms at 3.42 to 3.66 between the branch ducts
# ---- layers and slots, 30 December: they go before the heights in LANES and BRANCH_CROSS where the two differ. Rules and reasons: cad/COORDINATION.md. Check: python clash.py
LAYER = dict(top=(3.60, 3.695),           # pipes, sprinkler branches, conduit and cable ladders on their way into rooms, and cables where corridors cross. Outside size with insulation at most 95
             duct=(3.38, 3.58),           # supply and return branches, exhaust. Nothing else
             supply=(3.28, 3.58), ret=(3.06, 3.26),      # the two mains in the middle, u -.65 to .65; the supply main at most .90 wide where a return branch leaves
             dive=(2.80, 3.04))           # pipes under the ducts where corridors cross: runs along the ship at 2.92 to 3.04, across the ship at 2.80 to 2.91
SHOE = (.47, .65)                         # u of the upright piece that takes the return branch from its main past the side of the supply main, up to the duct layer
SLOT = {                                  # m from the middle of the room's door along its corridor wall, positive to starboard, or to the bow (route.u_side of the wall). Centre of the service where it goes through the wall
    'supply': .35, 'return': -.35, 'exhaust': -.85,      # duct layer: widest .60, .60, .30
    'chw flow': -.15, 'chw return': -.27, 'hhw flow': -.39, 'hhw return': -.51, 'sprinkler': 0., 'cw': .13, 'hw': .25, 'hwr': .36, 'drain': .47, 'gas': -.62, 'power a': .60, 'power b': .70, 'data': .82, 'controls': .92}      # top layer
# ---- risers: rooms of type Wet riser, Power riser, Data riser and Aft riser (source/shaping.py gives their boxes and the decks they reach)
RISER_USE = {'Wet riser': 'chilled water, heating, domestic hot and cold, drains, vents, sprinkler and mist mains, make-up oxygen and nitrogen', 'Power riser': 'A side in the middle core, B side in the bow core: 480 V busway, essential feeders', 'Data riser': 'A side in the middle core, B side in the bow core: fibre and copper backbone, controls trunk, public address, fire alarm loop', 'Aft riser': 'all services for the reactor housing, steel divider between wet and electrical halves'}
# ---- structure
STEEL_HULL = dict(name='S690QL', fy=690., E=210e3, rho=7850., gamma=1.10)   # EN 10025-6, plate and frames of the pressure hull. fy in MPa up to 50 mm
STEEL_DECK = dict(name='S355J2', fy=355., E=210e3, rho=7850., gamma=1.00)
FRAME, WEB = 1.6, 4.8     # m: ordinary frames stand between the windows (0.90 wide on a 1.60 grid); a web frame at every room module, behind the party walls
SKIN = .60                # m from the outside of the plating to the inside face of the lining, all structure and insulation included
LIVE = dict(cabin=2.5, office=3., corridor=5., public=5., store=10., plant=12., hangar=25.)     # kPa
# ---- air
AIR_SYSTEM = """Dedicated fresh air units (type DOAS) in the Air handling rooms give every room only the treated air its people and exhausts need. Fan coil units (FCU) in the ceiling of each room, on chilled and heating water, do the cooling,
heating and recirculation. Reason: cooling with air alone would need up to 30 m3/s on a tower deck; the corridor void takes mains of 1300 x 280, 2.5 m3/s at 7 m/s each way. Hangar bays have their own recirculating units.
Rooms of 300 W/m2 and more (computer, telecom) have in-room precision coolers (CRAH) in N+1. Treated air is recirculated ship air: scrubbed of CO2 and trace gases and topped up with oxygen in the Air plant rooms."""
T_DB, RH = (22., 24.), 50.   # heating and cooling set points, %
T_SUPPLY = 13.            # degC off the cooling coil
OA_PERSON, OA_AREA = 5.0, 0.6   # L/s per person and per m2 of treated air (scrubbed and with oxygen added; ASHRAE 62.1 office values, there is no outside air)
O2_PERSON, CO2_PERSON = 0.84, 1.00   # kg per person per day (NASA life support baseline)
CO2_MAX = 1000            # ppm
DUCT_V = dict(riser=9., main=7., branch=4.5, final=2.5)   # m/s at most
DUCT_DP = 0.8             # Pa/m
WALL_U, GLASS_U = .12, .9 # W/m2K for lining and triple window: the hull loses heat to space, or gains it from the sun on one side
SUN = 150.                # W/m2 through sunlit glass with the blind half down
PERSON_S, PERSON_L = 75., 55.   # W sensible and latent, seated
CHW, HHW = (6., 12.), (50., 40.)   # degC flow and return: chilled water, heating water
# ---- water
WATER_PERSON, HOT_PERSON = 110., 40.   # L per person per day in total, and of that hot at 60 degC
PIPE_V = (.6, 2.0)        # m/s, least and most
DRAIN_SLOPE = dict(small=.02, large=.01)   # pipes to 75 mm, over 75 mm. Decks have gravity, so drains fall as on Earth; soil goes to vacuum on decks 23 and 24
# ---- power: American practice (NEC), 60 Hz
V_GEN, V_DIST, V_SMALL = 13800, (480, 277), (208, 120)   # generators and spine ring; motors and lighting; sockets
SIDES = ('A', 'B')        # two complete sides from the turbines to the deck switchboards; every essential load can take either
EMERGENCY = ('Life safety: 10 s, 90 min battery', 'Critical: 10 s', 'Essential: 60 s', 'Normal: can be shed')
SPARE = .25               # spare capacity in every panel, tray and riser
SOCKET_VA = 180
# ---- telecom (TIA-568/569) and controls
CABLE_MAX = 90.           # m of horizontal copper, outlet to telecom room
CAT, FIBRE = 'Category 6A', 'OS2 single mode, 48 strands per riser and side, 96 in the tower'
BAS = 'BACnet/SC on the ship network, BACnet MS/TP to unit controllers'
# ---- fire (NFPA 13, 72, 101 as the pattern)
FIRE_WALL = dict(corridor=1., riser=2., stair=2., plant=1., electrical=2., deck=2.)   # hours
WALK_MAX, DEAD_END = 60., 15.   # m to a stair, m of dead end
DOOR_CLEAR = 1.10
# hazard: sprinkler design (mm/min, m2 worked, m2 per head at most), or a clean agent
HAZARD = {'LH': (4.1, 139, 20.9), 'OH1': (6.1, 139, 12.1), 'OH2': (8.1, 139, 12.1), 'EH1': (12.2, 232, 9.3), 'AGENT': 'FK-5-1-12, 4.5 %, 10 s', 'MIST': 'high pressure water mist'}

LUX_OTHER = dict(corridor=100., stair=150., lobby=150., emergency_mean=10., emergency_min=1.)      # lux on the floor of ways out, normal and emergency
# ---- rooms: people, setC cooling, air changes at least, exhaust?, equipment W/m2, lighting W/m2, lux, NC (noise), pressure, hazard, power class, live load, fixtures, data outlets
_C = ('people', 'ach', 'exhaust', 'equip', 'light', 'lux', 'nc', 'press', 'hazard', 'power', 'live', 'fixtures', 'data')
_T = '''Crew cabin|4|2|50|8|6|150|25|0|LH|3|cabin|WC1 LAV1 SH1 SK1|4
Officer cabin|1|2|50|8|7|200|25|0|LH|3|cabin|WC1 LAV1 SH1 SK1|4
Senior cabin|1|2|50|8|7|200|25|0|LH|3|cabin|WC1 LAV1 SH1 SK1|6
Pilot cabin|2|2|50|10|6|150|25|0|LH|3|cabin|WC1 LAV1 SH1|4
Mess hall|68|6|0|20|9|200|40|0|LH|3|public|SK2|6
Galley|6|20|1400|120|12|500|45|-|OH1|3|plant|SK4 GT1 DW1|4
Lounge|24|4|0|10|8|200|30|0|LH|4|public|SK1|6
Gym|20|6|0|10|9|300|40|-|LH|4|public|DF1|4
Medbay|8|6|100|30|14|500|30|+|LH|2|public|LAV2 SK2 WC1|12
First aid|6|6|100|30|14|500|30|+|LH|2|public|SK1 EW1|12
Laboratory|8|10|700|60|14|500|40|-|OH1|2|office|SK4 EW1|16
Hydroponics|3|6|0|180|4|300|45|0|LH|2|plant|SK2 HB4|4
Office|6|4|0|15|9|500|30|0|LH|3|office||12
Briefing room|28|6|0|15|10|300|25|0|LH|3|public||8
Operations room|14|6|0|60|8|300|30|0|AGENT|1|office||40
Computer room|2|4|0|500|8|300|50|+|AGENT|1|plant||48
Stores|1|1|0|2|5|200|45|0|OH2|4|store||2
Workshop|6|6|300|40|12|500|50|-|OH2|3|plant|SK1 EW1|6
Suit store|6|6|300|40|12|500|50|-|OH2|3|plant|SK1|6
EVA prep|8|6|0|25|10|300|45|0|OH1|2|public|SK1 DF1|8
Escape pods|0|2|0|10|7|200|45|0|LH|1|public||4
Reactor control|8|6|0|60|9|300|30|+|AGENT|1|office||40
Machinery room|2|6|0|80|8|300|65|0|OH2|2|plant|FD2|4
Observation room|30|4|0|8|5|100|25|0|LH|4|public||4
Bridge|18|8|0|70|8|300|30|+|MIST|1|office||48
Laundry|4|15|500|120|9|300|50|-|OH1|3|plant|SK2 WM6 FD2|2
Vault|1|1|0|5|7|200|40|0|AGENT|2|store||4
Power room|1|4|0|150|7|300|65|0|AGENT|1|plant||4
Air plant|2|6|0|100|7|300|60|0|OH1|1|plant|SK1 FD2|6
Tank room|1|4|0|15|7|200|60|0|LH|2|plant|FD3|4
Deep store|1|1|0|2|5|150|45|0|EH1|4|store||2
Storm shelter|40|4|0|10|7|200|35|+|LH|1|public|WC2 LAV2 SK1|6
Corner lounge|12|4|0|8|7|200|30|0|LH|4|public|SK1|4
Winter garden|10|4|0|60|6|300|30|0|LH|4|public|SK1 HB2|2
Reading room|10|3|0|6|8|300|25|0|LH|4|office||4
Lookout|3|2|0|5|5|100|30|0|LH|4|public||2
Study|4|3|0|15|9|500|25|0|LH|3|office||8
Quiet room|6|3|0|5|6|150|20|0|LH|4|public||2
Locker room|6|8|250|5|7|200|45|-|LH|3|public|LAV2 SH2|2
Washroom|6|12|500|5|8|200|45|-|LH|3|public|WC4 LAV4 SH2 FD1|0
Small store|0|1|0|2|5|150|45|0|OH2|4|store||1
Long store|1|1|0|2|5|200|45|0|EH1|4|store||2
Cleaners room|0|10|60|5|5|150|45|-|LH|4|store|MS1 FD1|0
Air handling room|0|4|0|40|6|200|65|0|OH1|2|plant|FD1|4
Electrical room|0|4|0|60|6|300|60|0|AGENT|1|plant||4
Telecom room|0|4|0|400|6|500|50|+|AGENT|1|plant||8
Pump room|0|6|0|40|6|300|65|0|OH1|2|plant|FD2|4
Plant room|1|6|0|60|7|300|65|0|OH2|2|plant|FD2|4
Wet riser|0|2|0|0|4|150|50|0|OH1|2|plant|FD1|0
Power riser|0|4|0|40|4|200|50|0|AGENT|1|plant||0
Data riser|0|4|0|40|4|200|50|0|AGENT|1|plant||0
Aft riser|0|4|0|20|4|200|50|0|OH1|1|plant|FD1|0
Ready room|12|6|0|15|9|300|35|+|LH|2|public|SK1 WC2 LAV2|8
Flight control|8|6|0|70|8|300|30|+|MIST|1|office||40
Hangar workshop|8|8|1500|50|12|500|55|-|OH2|2|plant|SK1 EW1 FD4|8
Drive-through|2|8|1200|10|10|300|60|-|OH2|3|hangar|FD4|2
Hangar bay A|20|4|0|20|12|300|60|-|EH1|2|hangar|FD12|12
Hangar bay B|20|4|0|20|12|300|60|-|EH1|2|hangar|FD12|12
Crop hall|2|4|0|300|4|300|55|0|OH1|2|store|HB4 FD2|6
Harvest room|8|8|400|60|12|500|50|-|OH1|3|plant|SK4 FD2|6
Cold room|1|2|0|40|5|200|60|0|OH2|2|store|FD1|2
Water plant|2|6|200|50|7|300|65|-|OH1|1|plant|SK1 FD3 EW1|8
Recycling plant|3|10|800|70|7|300|65|-|OH2|2|plant|SK1 FD3 EW1|8
Chiller room|1|6|0|60|7|300|70|-|OH1|1|plant|FD2|6
Switchgear room|0|4|0|80|6|300|60|0|AGENT|1|plant||6
Battery room|0|8|300|30|6|300|50|-|AGENT|1|plant|EW1|4
Warehouse|2|1|0|2|5|200|50|0|EH1|4|store||4
Parts store|1|1|0|2|5|200|45|0|OH2|4|store||2
Freight lobby|4|4|0|10|7|200|60|0|OH2|3|plant||4
Quarantine room|6|12|600|15|9|300|40|-|LH|2|office|WC1 LAV2 SK1 EW1|8
Muster hall|190|8|0|8|9|300|35|+|LH|1|public|DF1|8
Market hall|60|6|0|20|10|300|40|0|OH1|3|public|SK4|10
Sports hall|30|6|0|5|10|300|45|-|LH|4|public|DF1|4
Club room|24|5|0|10|8|200|35|0|LH|4|public|SK1|6
Music room|20|5|0|10|8|300|20|0|LH|4|public||8
Training room|24|6|0|20|9|500|30|0|LH|3|office||16
Repair shop|6|8|600|40|12|500|55|-|OH2|3|plant|SK1 EW1 FD1|6
Pilot mess|16|8|0|20|9|200|40|0|LH|3|public|SK2|4
Simulator room|4|6|0|200|6|200|40|0|LH|3|office||16
Suit room|12|8|200|15|8|300|45|-|LH|2|public|LAV2 SK1|6
Fitness room|8|8|0|10|9|300|45|-|LH|4|public|DF1|4'''
TYPES = {}
for _l in _T.splitlines():
    _v = _l.split('|'); _q = dict(zip(_C, _v[1:])); [_q.__setitem__(k, float(_q[k])) for k in ('people', 'ach', 'exhaust', 'equip', 'light', 'lux', 'nc', 'data')]; _q['power'] = int(_q['power']); _q['live'] = LIVE[_q['live']]
    import re as _re; _q['fixtures'] = {a: int(b) for a, b in _re.findall(r'([A-Z]+)(\d+)', _q['fixtures'])}; TYPES[_v[0]] = _q
FIXTURES = {'WC': 'vacuum toilet', 'LAV': 'wash basin', 'SH': 'shower', 'SK': 'sink', 'GT': 'grease trap', 'DW': 'dishwasher', 'DF': 'drinking fountain', 'EW': 'emergency eyewash and shower', 'HB': 'hose tap', 'FD': 'floor drain', 'WM': 'washing machine', 'MS': 'mop sink'}
def room(r):
    """design values of one room: geom.Room (or anything with .type)"""
    return TYPES[r.type]
def loads(r):
    """first pass at one room's air, every discipline that needs it calls this -> dict. Area m2, W, L/s.
    supply = treated air from the DOAS duct; coil = air the fan coil unit moves round the room; exhaust = to the exhaust duct; ret = back to the DOAS through the return duct"""
    q = TYPES[r.type]; a = r.fp.area; v = a*min(r.h, 3.4 if r.h < 7 else r.h); glass = len(r.wins)*.9*1.35 if r.type != 'Bridge' else 150.; people = q['people']
    sens = people*PERSON_S+a*(q['equip']+q['light'])+glass*SUN; cool = sens*1.1/(1.2*1.006*(T_DB[1]-T_SUPPLY)); least = v*q['ach']/3.6; fresh = people*OA_PERSON+a*OA_AREA; prim = max(fresh, q['exhaust']*.9); s = max(cool, least, prim)
    return dict(area=a, volume=v, people=people, sensible=sens, latent=people*PERSON_L, supply=5*math.ceil(prim/5-1e-6), coil=10*math.ceil(max(0., s-prim)/10-1e-6), fresh=fresh, exhaust=q['exhaust'], ret=max(0., prim-q['exhaust']), governs=max((cool, 'cooling'), (least, 'air changes'), (prim, 'fresh air or exhaust'))[1], loss=glass*GLASS_U*150+a*(WALL_U*60 if r.side in ('starboard', 'port', 'forward', 'aft', 'corner') else 0))
if __name__ == '__main__':
    import geom as G, os, sys; DK = G.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../bevy_demo/assets/ships')); miss = {r.type for d in DK.values() for r in d.rooms}-set(TYPES); assert not miss, miss
    for z in sorted(DK, reverse=True): L = [loads(r) for r in DK[z].rooms]; print(DK[z].no, 'rooms', len(L), 'supply %.1f m3/s' % (sum(q['supply'] for q in L)/1000), 'fresh %.2f' % (sum(q['fresh'] for q in L)/1000), 'cooling %.0f kW' % (sum(q['sensible']+q['latent'] for q in L)/1000), 'people', int(sum(q['people'] for q in L)))
# ---- columns under decks 23 and 24 in the two widest halls: (x, y), 0.90 m square outside; each stands on both sides of the ship (x and -x)
HALL_COL = .90
HALL_COLS = {'Vehicle hold': dict(x=(29., 43.6), y=(190.33, 204.67, 219., 235.2, 247.67)), 'Cold store': dict(x=(8.5,), y=(275., 284., 292.4, 300.8, 309.2, 317.6))}
