"""The big spaces of the ship: what fills the hull apart from the ordinary rooms. Plain data, no imports, used by the models and by cad/space.py.
x0..x1 is starboard; pair=True puts the same space to port as well. z0 is the floor and z1 the top, both on the 4 m deck grid. cad/space.py trims each one to
the hull and round everything already there, in this order, so the sizes here are the most a space may take.
kind: 'hall' people work in it, 'tank' sealed, 'plant' machinery with crawlways only. built: a model exists."""
HALL = dict(hx=34., y0=-384., y1=-304., z0=-32., z1=32., gallery=0., way=8., way_y=-268.)      # reactor hall: half width, aft and forward wall, floor, ceiling, entrance deck, x of the two ways in
GARDEN = dict(hx=47., y0=205., y1=265.2, z0=0., z1=28., way_x=30., tunnel_y=232., mouth=9., pond=(20.5, 233.4, 38.7, 245.5))      # the garden: half width, aft and forward wall, floor, ceiling, x of the aft doors, y and x of the tunnels under the ridge, x0, y0, x1, y1 of the pond, 1.25 m deep: it hangs into deck 24
HOLD = dict(hx=46., y0=266., y1=360., z0=4., z1=20., well=-4., wx0=4., wx1=40.5, wy=(281., 309.5, 317.5, 346.), way_y=313.5, mouth=4.)      # main cargo hold: half width, aft and forward wall, floor, ceiling, floor of the wells, x and y of the wells, y and x of the two ways in from the main corridor on deck 23
ENGINE = dict(x0=6., x1=78., y0=-425., y1=-388., z0=-28., z1=28., way_x=17., cross_y=-390.5, axis=(36., 5.))      # engine halls: inboard and outboard wall, aft and forward wall, floor, ceiling, x of the door from the reactor hall, y of the passage between the two halls, x and z of the thruster's axis
VEH = dict(x0=7., x1=70., y0=176., y1=262., z0=-24., z1=-8., way_y=201.4, cross=(222., 234.), cross_h=8., lift=(16., 30., 268.9, 278.9), gate_y=265.6, gate_h=7., top=4.)      # vehicle hold: inboard and outboard wall, aft and forward wall, floor, ceiling, y of the way in from the lift lobby on deck 29, y and height of the road between the halves; freight lift: x0, x1, y0, y1 of the shaft, y and height of its lower gate, upper floor
FAB = dict(hx=47., y0=154., y1=191., z0=4., z1=24., pit=0., px0=4., px1=20., py=(162.5, 181.3), way_y=170., mouth=4.)      # fabrication hall: half width, aft and forward wall, floor, ceiling, floor of the two entry pits, their x and y, y and x of the ways in from the main corridor on deck 23
HEAT = dict(x0=37., x1=83., z0=-24., z1=24., aft=(-384., -354.4), fore=(-345.6, -304.), way_y=(-369., -329.), mouth=34.)      # heat exchanger halls: inboard and outboard wall, floor, ceiling, y of the aft (cold) and forward (hot) bay either side of the pylon spar, y of their doors from the reactor gallery, x of the reactor hall's wall
FORE = dict(x=46., y0=156., y1=172., z0=-24., z1=-8., way_x=38.5, way=1.6, way_h=3.6, up=5.5)      # fore stores: half width, aft and forward wall, floor, ceiling, x, half width and height of the ways in from the vehicle hold, height of the upper floor
SENSOR = dict(y0=394.7, y1=470., xi=(16., 19.6), xo=(45., 30.), z0=-8., z1=(12., 8.5), knee=430., way_x=26.)      # sensor bays in the bow prongs: aft and forward wall, x of the inner and outer wall at both, floor, ceiling at the aft and the forward wall, y where the ceiling starts to come down, x of the way in from the forward corridor on deck 23
COLD = dict(x=42., dock=50., y0=266., yd=284., y1=326., z0=-24., z1=-8., way_x=44.5, way=1.6, way_h=3.6, vault=(-20., 20., 328., 352.), vz=-20.)      # cold store: half width, half width of the loading dock, aft wall, end of the dock, forward wall, floor, ceiling, x, half width and height of the ways in from the vehicle hold; seed vault: x0, x1, y0, y1, and its floor
def h(name, x0, x1, y0, y1, z0, z1, kind, use, pair=False, built=False): return dict(name=name, x=(x0, x1), y=(y0, y1), z=(z0, z1), kind=kind, use=use, pair=pair, built=built)
SPACES = [
    h('Reactor hall', -34, 34, -384, -304, -32, 32, 'hall', 'The main reactor, four turbines and the crane. Reached from the aft lift lobby on deck 23.', built=True),
    h('Engine hall', 6, 78, -425, -388, -28, 28, 'hall', 'The front end of one main thruster with its pumps and mounts. Reached from the reactor hall on deck 23.', True, True),
    h('Upper engine plant', -50, 50, -442, -388, 32, 52, 'plant', 'Feed pumps for the upper thruster.'),
    h('Lower engine plant', -50, 50, -442, -388, -48, -32, 'plant', 'Feed pumps for the two lower thrusters.'),
    h('Heat exchanger hall', 37, 83, -384, -304, -24, 24, 'hall', 'Takes heat from the reactor out to the fins and pylons. The spar of the aft pylon parts it into a hot and a cold bay, each reached from the reactor gallery on deck 23.', True, True),
    h('Shield tank', -60, 60, -384, -304, 36, 56, 'tank', 'Water between the reactor and the crew rooms above it.'),
    h('Coolant tank', -60, 60, -384, -304, -48, -36, 'tank', 'Reserve coolant, drained to here in an emergency.'),
    h('Propellant tank', 42, 88, -300, -212, -36, 36, 'tank', 'Main propellant.', True),
    h('Upper oxidiser tank', -39, 39, -300, -278, 8, 36, 'tank', 'Oxidiser, forward of the reactor.'),
    h('Lower oxidiser tank', -39, 39, -300, -278, -36, -4, 'tank', 'Oxidiser, forward of the reactor.'),
    h('Nacelle drive', 134, 192, -440, -90, -36, 4, 'plant', 'Coils and power for one nacelle. No air inside.', True),
    h('Spine cargo bay', 4, 24, -180, 140, -12, 12, 'plant', 'Pipes, cables and container clamps beside the main walkway.', True),
    h('Main cargo hold', -46, 46, 266, 360, 4, 20, 'hall', 'Containers, heavy cargo and spare hull plates under two travelling cranes.', built=True),
    h('Cargo wells', 4, 41, 281, 346, -4, 4, 'hall', 'Sunken container bays of the main cargo hold, with the way in from the main corridor.', True, True),
    h('Freight lift', 16, 30, 268.9, 278.9, -24, 4, 'plant', 'An open platform, 14 x 10 m, between the vehicle hold and the main cargo hold.', built=True),
    h('Water tank', 50, 100, 172, 306, 4, 18, 'tank', 'Drinking water. It also shields the crew decks from the side.', True),
    h('Garden', 0, 47, 205, 265.2, 0, 28, 'hall', 'One valley across the ship: a park with a pond to starboard, food crops to port, and the main corridor under the ridge between them.', True, True),
    h('Fabrication hall', -47, 47, 154, 191, 4, 24, 'hall', 'Machine tools big enough to make a hull plate: furnace, rolling mill, press, gantry mill and welding robots. Reached from the main corridor on deck 23.', built=True),
    h('Vehicle hold', 7, 70, 176, 262, -24, -8, 'hall', 'Ground vehicles to starboard, fighter spares to port, above the hangar. Reached from the lift lobby on deck 29.', True, True),
    h('Cold store', -50, 50, 266, 326, -24, -8, 'hall', 'Frozen food in high racks with stacker cranes. Reached from both halves of the vehicle hold on deck 29.', built=True),
    h('Seed vault', -20, 20, 328, 352, -20, -8, 'hall', 'Seeds of everything the crew may ever want to plant again, behind a round door at the forward end of the cold store.', built=True),
    h('Fore stores', -FORE['x'], FORE['x'], FORE['y0'], FORE['y1'], int(FORE['z0']), int(FORE['z1']), 'hall', 'Spare parts for the hangar and the spine, and a spare fighter still on its frame. Reached from both halves of the vehicle hold on deck 29.', built=True),
    h('Sensor bay', 16, 45, 394.7, 470, -8, 12, 'plant', 'Starboard listens: a horn 53 m long, radar and radio. Port looks: the big telescope and its workshop. Each is reached from the forward corridor on deck 23 through a pressure door, and has a refuge for 8 near the nose.', True, True)]
