# ISV Perihelion

1000 m deep-space vessel for Bevy. Exterior shell, a walkable bridge and hangar, 77 furnished crew cabins, five mess halls, the main galley, eight observation rooms, six lounges, 14 machinery rooms, two gyms, 54 store rooms, 22 escape pod rooms, eight EVA prep rooms, five laboratories, six computer rooms, 12 pilot cabins, 10 officer cabins, two briefing rooms, two operations rooms, three senior cabins, 13 laundries, 25 vaults, 21 power rooms, 22 air plants, 21 tank rooms, 27 deep stores, 20 storm shelters, 36 offices, ten workshops, five medbays, three hydroponics bays, four reactor control rooms, and 9 km of walkable corridors with stairs and lifts. Every window on the shell belongs to a room in the deck plan.

| File (`bevy_demo/assets/ships/`) | Triangles | Use |
|---|---|---|
| `perihelion_lod0.glb` | 331k | under 2.5 km |
| `perihelion_lod1.glb` | 112k | 2.5 to 7 km |
| `perihelion_lod2.glb` | 22k | beyond 7 km |
| `perihelion_collider.glb` | 17k | static trimesh collision, no textures |
| `interior_hangar.glb` | 186k | hangar interior with four fighters, load when the player is near |
| `interior_hangar_collider.glb` | 2k | hangar floors, ramps and walls for collision |
| `corridors_<section>.glb` | 10k to 330k | tower, equator, spine, reactor, hangar, core_fore, core_mid, core_bow, core_aft: load near the player |
| `corridors_<section>_collider.glb` | under 5k each | corridor, stair and shaft collision |
| `room_crew_cabin.glb` | 21k shown | the crew cabin, used for all 77 (collider: `room_crew_cabin_collider.glb`) |
| `room_bridge.glb` | 115k | the bridge (collider: `room_bridge_collider.glb`) |
| `room_mess_hall.glb` | 81k to 88k shown | the mess hall, used for all five (collider: `room_mess_hall_collider.glb`) |
| `room_reactor_control.glb` | 82k to 84k shown | reactor control, used for all four (collider: `room_reactor_control_collider.glb`) |
| `room_medbay.glb` | 64k to 67k shown | the medbay, used for all five (collider: `room_medbay_collider.glb`) |
| `room_hydroponics.glb` | 151k to 166k shown | hydroponics, used for all three (collider: `room_hydroponics_collider.glb`) |
| `room_lounge.glb` | 79k to 89k shown | crew lounge, used for all six (collider: `room_lounge_collider.glb`) |
| `room_machinery.glb` | 73k to 75k shown | machinery room, used for all 14 (collider: `room_machinery_collider.glb`) |
| `room_generator.glb` | 48k to 50k shown | old generator room, not used now (collider: `room_generator_collider.glb`) |
| `room_gym.glb` | 57k to 63k shown | gym, used for both (collider: `room_gym_collider.glb`) |
| `room_office.glb` | 48k to 51k shown | office, used for all 36 (collider: `room_office_collider.glb`) |
| `room_laboratory.glb` | 95k to 110k shown | laboratory, used for all 5 (collider: `room_laboratory_collider.glb`) |
| `room_computer.glb` | 116k to 134k shown | computer room, used for all 6 (collider: `room_computer_collider.glb`) |
| `room_pilot_cabin.glb` | 52k to 55k shown | pilot cabin, used for all 12 (collider: `room_pilot_cabin_collider.glb`) |
| `room_officer_cabin.glb` | 70k to 83k shown | officer cabin, used for all 10 (collider: `room_officer_cabin_collider.glb`) |
| `room_briefing.glb` | 59k to 74k shown | briefing room, used for both (collider: `room_briefing_collider.glb`) |
| `room_operations.glb` | 95k to 103k shown | operations room, used for both (collider: `room_operations_collider.glb`) |
| `room_senior_cabin.glb` | 83k to 99k shown | senior cabin, used for all three (collider: `room_senior_cabin_collider.glb`) |
| `room_eva_prep.glb` | 95k to 101k shown | EVA prep room, used for all 8 (collider: `room_eva_prep_collider.glb`) |
| `room_escape_pods.glb` | 61k to 68k shown | escape pod room, used for all 22 (collider: `room_escape_pods_collider.glb`) |
| `room_stores.glb` | 85k to 101k shown | store room, used for all 54 (collider: `room_stores_collider.glb`) |
| `room_observation.glb` | 82k to 94k shown | observation room, used for all 8 (collider: `room_observation_collider.glb`) |
| `room_galley.glb` | 130k to 131k shown | main galley, there is one (collider: `room_galley_collider.glb`) |
| `room_workshop.glb` | 69k to 74k shown | workshop, used for all ten (collider: `room_workshop_collider.glb`) |
| `room_<laundry, vault, power_room, air_plant, tank_room, deep_store, storm_shelter>.glb` | 25k to 77k shown | the rooms without windows inside the command tower (each has a `_collider.glb`) |
| `textures/` | | 14 pictures shared by all interior models. Keep the folder beside them |
| `rooms.json` | | where each furnished room stands and how it is dressed |
| `interiors.json` | | each section's files, bounds and lamp positions |
| `deck_plan.json`, `.csv` | | every room: type, deck, size, footprint, window positions |

1 unit = 1 m. The bow faces -Z (Bevy forward), +Y is up, and the origin is amidships.

Run the demo: `cd bevy_demo && cargo run` (drag to orbit, wheel to zoom, W/S for throttle, F to walk inside with WASD, mouse and Shift; in a lift, E goes up and Q goes down). Tested on Bevy 0.20.1.

## Things to know in Bevy
- **Far plane**: Bevy's default is 1000 m, which clips the ship. Set `far` on the camera's `PerspectiveProjection`.
- **Bloom**: engines, windows and lights are emissive. Add `Bloom::NATURAL` to the camera to make them glow.
- **Mipmaps**: Bevy doesn't generate them for PNG textures. Copy `src/mipmaps.rs`, or the hull shimmers at range.
- **Collider**: the shape is concave, so use a trimesh for a static or kinematic ship. For a dynamic body, use convex decomposition.

## Outside of the hull
`source/flight.py` builds what sits on the hull, after the practice of real spacecraft. The outline of the hull, the rooms and node names are the same as before.

- **Skin**: debris shield panels on standoffs, 9.6 m long, with every joint on a web frame of the structure (4.8 m). White, because white paint takes in little sun and gives off heat well.
- **Panel joints**: every line on the outside is a joint between two parts. Along a hull each strip keeps the same number of panel rows from end to end, so joints run on through the bends and the panels taper. The walls of the decks are divided like the gores of a nose cone, with a joint on every bend, one at every deck, and a strip over the bend to close it. Joints keep at least 12 cm from a window frame and step aside for the windows; `build_ship.py` stops if one does not. Small parts are one piece, cylinders have whole panels round them, bare bulkheads show the frames and ribs of an orthogrid.
- **Feet**: where one block stands on another (command tower and its tiers, reactor housing, hangar) and where the arms meet the engine pods, `source/feet.py` stops the panels of the lower block at a border course parallel to the wall. Its joints are in line with those of the wall, and a fairing covers the corner, as at the root of a wing. Scraps under 9 m2 become part of the panel beside them. At the hull end the arms go into the recess of the pipes, where they get a collar on its floor and no border. LOD0 only.
- **Windows at bends**: none nearer than 50 cm to a bend, so that the closing strip has room.
- **Radiators on the spine**: the two banks of sheet M-224 on top and underneath, 24 panels a side, for the 42 degC ammonia loops. They face opposite ways, so the sun can only be on one. The forward half is 90 m wide, the aft half 126 m, because it also cools the tank machines and the generators (sheets M-256, S-163). Its strips run right across, with cover plates over the joints. The ammonia comes in two pipes down the front of the engine block (M-261), LOD0 only.
- **Radiators under the belly**: 31 x 64 m on each side in front of the oxygen tanks, part of the aft loop. Their joints follow the panels of the hull, and the black and white checks run on across them.
- **Channel of the sodium pipes**, one on each side of the reactor housing at Z 381 to 384 (sheet M-259). It covers two windows on each side of deck 3.
- **Relief covers** under the reactor: four round ones for the cistern (six petals) and four square ones for the hall (two leaves), flush, with an orange edge. Keep the space below them clear.
- **Shield of the fuel cell lines** under the bow (node `FuelLines`, sheet P-237), LOD0 only.
- **Covers of the thruster lines** (node `FuelLines`, sheets P-244 and P-245), 19 on each side, LOD0 only. The rest of these lines runs behind the panels.
- **Radiators on the reactor housing**: one flat white wall on the centre line, 144 m long and 54 m high, for the 37.3 MW of waste heat of the generators (sodium, 662 to 442 K). White takes in 20 % of the sunlight; black would lose about 40 % in full sun. It sees 77 % of space; hull and nacelles pass on most of what they catch, so 91 % of the heat gets away. The roof beside it runs at about 150 degC.
- **Engines**: flared nozzles with hoops, turbopumps and gimbal actuators. All five on the block end at Y -500, so that none blows on its neighbour. In them stand 18 fixed engines on their lattice frames of tubes and balls, with a dark plate against the heat behind them (`source/engines.py`; places and exits from `cad/equipment/engine_places.csv`, frames as `net()` in `cad/equipment/engine.py`). Six stand in each big bell on a circle of 9 m, their exits at Y -492.3, half a metre before an iris that can close behind them. Two stand in each small bell near the lip, exits at Y -498.5; their frame goes through where an iris would be, so the small bells have none.
- **Light of the engines**: node `EngineGlow` with the materials `JetCore` and `EngineGlow` (see-through, picture `jets.png`): cores, gas that fills the bell 1 m before the exits, so that the nozzles stand out against it, light on the liner and on the leaves of the iris, and jets 26 m long. The lip of the small bells glows dull red. It is no part of the solid ship: checks and shading leave it out. The website makes it weaker near by and stronger far off, and widens its halo near the stern instead of making the gas brighter, which would hide the engines (`burn()` in `web/src/viewer.js`).
- **Control thrusters**: eight pods of five jets at the ends of the ship, leaning 20 degrees outwards. They turn it either way about every axis without pushing it, and still turn it with one pod dead.
- **Dishes**: two on the command tower, one under the front of the engineering block, each on a mast with a turning table and fork. The two on the tower stand clear of it, so that they can turn (`cad/equipment/dishes_limits.csv`). They must not send where the beam meets the tower and its windows: low down, dish 1 (port) is free from bearing 120 to 330 and dish 2 (starboard) from 15 to 195. All three together reach 99.9 % of the sky.
- **Thrust collar** (Z 187 to 213): takes the push of the engines into the spine and closes the hull over the corners of the jump drive hall.
- **Checks round the bow, engineering block and nacelles**: marks to measure distance and roll by, as on Saturn V.
- **Test**: `python check_outside.py out` follows rays from every nozzle, port, dish and radiator, looks for holes in the skin, and stops with an error if something is wrong. It needs the `outside.json` that the LOD 0 build writes.
- **Not worked out**: mass, centre of mass, and strength of the new parts. The turrets, coil strips, the irises and the gas glowing in the bells are fiction.

## Iris thrusters
The two nacelle thrusters and the two main bells each have 14 leaves (`Iris_<thruster>_<00-13>`) that work like a camera diaphragm (LOD0 and LOD1).
Copy `src/thrusters.rs`, add `ThrusterPlugin`, and set the `Throttle` resource from 0 (shut) to 1 (open).
It moves the leaves and scales the core glow, the jets in the five bells and the engine lights. The irises of the nacelles follow the throttle. Those of the main bells stay open, so with the engines off one sees them, as in the small bells. At 0 all bells are dark. Remove `throttle_keys` once your own controls set it.
Without the script the irises stay fully open.

## Turrets
14 turrets: `Turret_<name>_Yaw` > `Turret_<name>_Guns` > `Turret_<name>_Muzzle_A/B` (local -Z is forward).
Copy `src/turrets.rs`, add `TurretPlugin`, and put `TurretTarget` on enemies (needs `serde_json`).
Each turret tracks the nearest target it can hit. Spawn shots from the muzzles when `Turret::aligned` is true.
The yaw nodes carry an `arc` list: the lowest safe elevation for every 10 degrees, measured against the hull.
It ignores the other turrets, moving objects, and target lead.

## Hangar
Spawn `interior_hangar.glb` as a child of the ship with no offset: it shares the ship's origin.
Copy `src/hangar.rs`: it swaps the shell's stand-in (`HangarDressing`) for the interior, adds lights at the `Socket_Light_*` nodes, opens doors and moves the cranes.
`src/walk.rs` is a small ray-cast walker for testing. Replace it with your own character controller.

- Two bays (A starboard, B port), pads 1 to 6, four fighters as separate nodes (`Fighter_1` to `4`), pads 2 and 6 empty.
- Between the bays: ready room, drive-through and workshop at Y -60; flight control at Y -52, reached by the stairs and galleries.
- Moving nodes: `Door_*` (slide 0.76 m along local +Z), `Crane_A/B`, `CraneTrolley_A/B`, `ContainmentField_A/B`.
- `Link_*` sockets mark the four doors to the corridors. Flight control has two more.
- The collider also blocks the bay openings. Fighter collision is separate (`FighterCollider_1` to `4`), so remove it when one takes off.

**Ways out of deck 38**: stairs F behind the aft ends of the bays, stairs A in the middle of the ready room behind a small lobby, and stairs D in a passage of their own through the workshop, which joins the corridor behind the forward ends of the bays. All have pressure doors.

## Fighter
12.6 m long, 10.6 m across the wings, 8 m tall, built by `source/fighter.py`. All four share one mesh (about 22k triangles) and one material set.
A ball cockpit and hexagonal solar wings on a rocket body: orange tank, strapped-on boosters, main engine, landing legs.
The legs, guns and engines are part of the mesh, so nothing on it moves yet.

## Corridors, stairs and lifts
Spawn each section with no offset, like the hangar. Copy `src/interior.rs` and `src/walk.rs`: they load sections within 60 m of the walker, drop them beyond 120 m, light the 14 nearest lamps and run the lifts.

- **Size**: 2.6 m wide and 2.6 m high; the spine is 4.2 m wide. Doors are 2.15 m high.
- **Route**: every deck in the plan has a corridor past all its rooms. The spine on deck 23 joins the bow half to the reactor.
- **Fore core** (y 200): stairs and two lifts from the bridge to flight control. **Middle and bow cores** (y 220 and 260): one stair each, from deck 3 and deck 7 down to deck 13. **Aft core**: stairs and two lifts from deck 23 to the reactor decks. **Hangar stairs** (F): decks 29, 35, 36 and 38.
- **Ways out of the big halls**: stairs E go down to the vehicle hold, F and A serve the fore stores, A the fabrication hall and, along the corridor on deck 22, both water tanks. Stairs K climb from the cold store to an escape gallery on deck 25, which leads to stairs H. Stairs L join both engine halls and both engine plants with decks 3 to 7.
- **Extra stairs**: M and N serve the engine house on decks 3 to 7, P goes from deck 7 down to the aft lobby on deck 23, and Q stands at the aft end of the command tower on decks 10 to 14. Seven rooms at that end have their door nearer to the stairs; `source/door_move.py` lists them and slides the wall, and five of them have a model of their own (`DOOR=09TA01 python build_room.py tex out 0 hydro`).
- **Columns**: 20 in the vehicle hold and 12 in the cold store, 0.90 m square, carry the decks above. `COLS` in `halls.py` lists them. The cranes run between the two rows.
- **The count** (deck 23, y -73, `halls.COUNT`): a gate across the main corridor with a desk on the bow side. Before a jump everybody aft of it comes forward and is counted; it opens by hand from the aft side at any time. The twelve doors of the spine cargo bays have the same red light.
- **Pressure doors**: every doorway from a big hall to the stairs, the main corridor or the next hall has two sliding leaves. The ways to the cold store and the fore stores have insulated ones, 3.2 m wide and 28 cm thick. They open as you walk up and shut behind you. The four ways between the propellant halls and the oxygen rooms have a door at each end of the wall, never both open. All are in one file, `interior_gates.glb`, with a node `Gate_<number>_<A|B>` per leaf that slides along its own X, or, with the extra `swing`, turns about its origin by that angle: the doors of the generator cells (`build_gates.py`, `gates.rs`).
- **Refuges**: 138 small safe rooms with air for 24 hours, 78 of them built into the walls of the halls. Nobody in a hall has to walk more than 60 m to a stair or a refuge. `halls.py` lists them (`WAYS`, `REFUGES`) and `escape.py` builds them.
- **Lifts**: `Lift_<core>_<n>` with its `stops` heights, and `LiftDoor_*` leaves. Waiting at a door calls the car.
- **Room doors**: `RoomDoor_<room id>`, one per room (two leaves on wide ones), shut and solid while the room is not built. Doors to built rooms have a green light, no collision of their own, and a `slide` distance along their local X; `src/rooms.rs` moves them.
- **Lamps**: positions are in `interiors.json`. They cast no shadows.
- **Moving ship**: `interior.rs` assumes the ship stands still while someone walks inside. Parent the walker and the sections to the ship before you fly it.
- **Plans**: `plans/*.png` show every deck.

## Bridge
Deck 1, through the double doors opposite the fore core's lifts and stairs. 40 m wide, 36 m long, 5 m to the raised roof.

- **Windows**: the frames stand behind the mullions of the shell's glazing band, so inside and outside match. The view is the real one.
- **Layout**: the captain's chair on a dais; helm and navigation at the bow, with a throttle pedestal between them; two crew pits 1.1 m down, starboard for gunnery and sensors, port for engineering and flight; consoles and seats along the side windows; a hologram table and a chart table aft.
- **Code**: `src/rooms.rs` loads and lights it like a cabin. `rooms.json` holds its position and 11 lamps.
- **Change it**: `source/bridge.py` is the model. `python build_bridge.py tex out 0 renders door,helm` also draws pictures of it, and it stops if any part would poke through the glass.

## Crew cabins
Four berths, a washroom, galley counter, lockers, table and window bench, in the plan's 9.3 x 6 m with real windows that look out past the hull.
Copy `src/rooms.rs` as well as the corridor files. It loads each room about 20 m before you reach it and drops it about 30 m after you leave, slides the corridor and washroom doors, and lights a cabin only while you are in it or its door is open.

- **One model, 77 cabins**: `rooms.json` gives each one's position, yaw, corridor-door offset (`DoorPanel` moves with it), and one of three sets of belongings (`Belongings_A/B/C`, hide the other two).
- **Blinds**: `Shutter_1` to `4` cover windows the hull blocks. Four cabins use one; hide the rest.
- **Another room type**: model it in the same room space, add it to `source/build_rooms.py` and to `MODELLED` in `source/deckplan.py`, then rebuild. Its doors open by themselves.

## Mess halls
Five on deck 12, each 33 m long with 19 windows: a servery and open kitchen at one end, window booths and long tables in the middle, a round table and big screen at the other end.

- **Seats**: 68 in each hall: 5 booths for six, 3 long tables for ten, and 8 at the round table.
- **Settings**: `Setting_A` supper, `Setting_B` a birthday, `Setting_C` between meals. `rooms.json` picks one per hall as `variant`; hide the other two.
- **Change it**: `source/mess.py` is the model. `python build_room.py tex out 0 mess renders hall,serve` also draws pictures of it.

## Reactor control
Four on deck 5 in the reactor housing, each 28.5 m long with 14 windows.

- **Layout**: status boards either side of the door (core map to port, coolant loops to starboard), six operators' desks facing them, a raised supervisor's desk under the windows, the glowing core sight at one end, and rod switchgear, relay cabinets, valves, hot suits and the SCRAM lever at the other.
- **Settings**: `Setting_A` steady running (green beacons), `Setting_B` a drill (red), `Setting_C` maintenance (amber). `rooms.json` picks one per room as `variant`; hide the other two.
- **Change it**: `source/reactor.py` is the model. `python build_room.py tex out 0 reactor renders left,core` also draws pictures of it. Its walls, windows and ceiling come from `source/mess.py`, which can shell any room on the hull.

## Medbays
Five on deck 10, each 23.7 m long with 8 windows.

- **Layout**: a ward of three curtained beds with a pharmacy and blood store at one end, triage desk and autodoc pod by the door, and a glass-walled operating theatre with robot arms at the other. Blue and red floor lines lead to each.
- **Settings**: `Setting_A` a quiet watch, `Setting_B` an emergency (autodoc open, patient trolley, theatre in use), `Setting_C` quarantine (sealed tent, specimen jar). `rooms.json` picks one per room as `variant`; hide the other two. The autodoc's glass lid is part of the setting.
- **Change it**: `source/medbay.py` is the model. `python build_room.py tex out 0 medbay renders ward,theatre` also draws pictures of it.

## Hydroponics
Three on deck 9, each 28.5 m long with 16 windows. The heaviest rooms aboard, because of the leaves.

- **Layout**: two lit racks of leaf crops, tomatoes along the windows and nutrient tanks at one end; an orange tree with a bench round it opposite the door; and wheat, maize and vegetable beds, berry pipes, algae columns, a potting bench, seed drawers, a fish tank and a beehive at the other.
- **Settings**: `Setting_A` harvest, `Setting_B` overgrown, `Setting_C` trials (pollinating drones, a plant under a dome). `rooms.json` picks one per room as `variant`; hide the other two.
- **Materials**: `LightGrow` is the pink grow light and `Water` the surface of the fish tank.
- **Change it**: `source/hydro.py` is the model. `python build_room.py tex out 0 hydro renders racks,beds` also draws pictures of it. Each crop is its own small function, so they can be reused elsewhere.

## Lounges
Six: two each on decks 8 and 12 and on deck 36 by the hangar. Each is 23.7 m long with 13 windows.

- **Layout**: a film corner with a big screen and a library wall at one end; a glass hearth with curved sofas opposite the door; piano, chess table, jukebox and three arcade machines; a pool table and dartboard; and a bar at the other end. A padded seat runs under the windows and there is a telescope at the middle one.
- **Settings**: `Setting_A` quiet evening, `Setting_B` the morning after a party, `Setting_C` film night with a blanket fort. `rooms.json` picks one per room as `variant`; hide the other two.
- **Materials**: `LightFlame` and `LightEmber` are the fire; vary their emission to make it flicker.
- **Change it**: `source/lounge.py` is the model. `python build_room.py tex out 0 lounge renders bar,films` also draws pictures of it.

## Machinery rooms
Fourteen: 12 in the reactor housing and two in the equator gallery. Each is 23.7 m long with three windows; the equator ones have only one that sees out, so the other two are shuttered (`Shutter_1` to `Shutter_3`, listed per room as `shut`).

- **Layout**: a turbine and generator behind a rail, with a pipe wall, control panel and switch cabinets facing it; four pumps, two coolers and parts shelves at the other end, and a 2.3 m air fan in the end wall. A workbench sits under the windows.
- **Moving parts**: `Spin_<axis>_<speed>_<name>` nodes turn about their own axis (X, Y or Z in Bevy's axes), speed in tenths of a radian per second: `Spin_X_22_Fan` is 2.2 rad/s about X. The fan, the turbine shaft and the four pump couplings use it. `rooms.rs` turns any node named this way, so other rooms can use it too.
- **Settings**: `Setting_A` all well, `Setting_B` a rotor stripped down for repair, `Setting_C` a leaking cooler and a hidden hammock.
- **Change it**: `source/mach.py` is the model. `python build_room.py tex out 0 mach renders turbine,fan` also draws pictures of it.

## Generators
Four turbine generators of 5,500 kW stand round the foot of the reactor, on floor -32 of the reactor hall: A1 starboard, A2 bow, B1 port, B2 stern. `source/gencell.py` models one cell with its machine; `PLACES` turns it round the core in steps of 90 degrees. The numbers come from `cad/COORDINATION.md`, round 4, and the CAD solids of the machine.

- **Cell**: closed steel room, 14.6 x 6.15 m outside and 3.8 m high inside, with two hinged doors over a sill of 0.10 m on the side away from the reactor. Roof panels lift off; every second bay has eight light flaps that a burst duct pushes open. The hood over the roof is closed at the sides and has a top of wire mesh that cools the gas.
- **Machine**: vessel with cooler and recuperator, turbine, compressor, gear, generator and exciter in one line, 12.7 x 4.0 x 2.9 m. Two hot ducts with a bend each lead to the foot of the reactor and close the strip between its step and the cell.
- **Roof**: the open bays hold 25 steel blades each, tilted, so air passes and fragments do not.
- **Pipes**: sodium in white jackets over a steel gutter, argon outlet, oil and cables. A1 and A2 go to the starboard side wall, B1 and B2 to port; those of A2 and B2 cross over the big turbines. The sodium of A1 bends aft, so that it does not pass over the door of refuge 29.
- **In the hall**: two banks of 75 argon bottles, four red release panels, closed sides 2 m high on the bridges and the ring walkway of deck 23. The crane is parked at the bow end, because its middle travels only from y -329 to -308.
- **Old rooms**: 06RS04, 06RS07, 06RP04 and 06RP07 on deck 6 are escape pod rooms now; `source/genroom.py` still has the empty room with its marks and cactus. The argon stores 06RS06 and 06RP06 have ordinary doors, and the four outlets through the hull are gone.
- In the game a `RoomDoor_` node with the extra `swing` turns about its origin by that angle instead of sliding. No room door uses it now.

## Gyms
Two, port and starboard on deck 7. Each is 23.7 m long with ten windows.

- **Layout**: climbing wall and boxing ring at one end, punch bags, a pull-up frame opposite the door, running machines, bikes and a rower facing the windows, then dumbbells, a squat rack and a bench press.
- **Moving parts**: `Swing_<axis>_<speed>_<reach>_<name>` nodes sway about the point they hang from, speed in tenths and reach in hundredths of a radian: `Swing_X_17_7_Bag1` goes 0.07 rad each way at 1.7 rad/s. The bags, rings and speed ball use it. Two ceiling fans and one exercise bike use `Spin_` (see Machinery rooms). `rooms.rs` moves any node named either way.
- **Settings**: `Setting_A` training day (starboard), `Setting_B` fight night (port). There is no third, as there are only two gyms.
- **Change it**: `source/gym.py` is the model. `python build_room.py tex out 0 gym renders ring,fight` also draws pictures of it.

## Offices
Thirty-six, in the command tower, reactor housing, hangar block and equator gallery. Each is 14.1 m long with five windows; the two on the equator have three that see out, and the other two are shuttered.

- **Layout**: four desks, files, copier and coffee at one end, a meeting table under the windows, and the head of section's office behind glass at the other end. A post tube runs along the corridor wall between the two.
- **Door**: the `DoorPanel` node holds the doorway and slides along the corridor wall to meet doors that are off centre (`door` in `rooms.json`), as in the crew cabins.
- **Moving parts**: the clock's second hand, a desk fan and a model of the planets (`Spin_`), and a drinking bird (`Swing_`).
- **Settings**: `Setting_A` working day, `Setting_B` deadline night, `Setting_C` leaving party.
- **Change it**: `source/office.py` is the model. `python build_room.py tex out 0 office renders desks,boss` also draws pictures of it.

## First aid and suit store
Two former workshops aft on deck 6, 23.7 m long, six windows each, so that nobody in the reactor housing has to go to the tower for a bandage or a spacesuit.

- **First aid (06RS08)**: two beds behind curtains, 36 places for first aid kits by the way out, treatment couch, stretchers on the wall, emergency shower and two chairs for giving blood. Settings: quiet day, first aid class, blood day. Model: `source/firstaid.py`.
- **Suit store (06RP08)**: suits from XS to XXL, sewing table, visor and lens bench, a machine that bends an elbow all day, a tank to find leaks, and a corner for bicycles and musical instruments. Settings: fitting day, leak hunt, band practice. Model: `source/suitstore.py`.

## Studies, quiet rooms, washrooms, locker rooms, lounges, reading rooms and crop halls
These are shaped rooms: each has its own outline, is built in place and streams with the `shells_*` files. The studies, quiet rooms and washrooms keep their free floor wide enough to walk round everything.

- **Studies** (30) and **quiet rooms** (25) in the core of the command tower: ten kinds of study (charts, school, writer, library, model ships, botany, languages, clocks, a thesis, chess) and nine kinds of quiet room (fish, pillows, sand garden, every belief, fireside, rain on the window, naps, tea, cats), each in up to three colours with its own signs. `source/snug.py` is the model; `deal()` decides which room gets what. Files `shells_tower_snug_*`.
- **Washrooms** (38): cubicles, basins, urinals, and showers and benches where there is space. The eight on top of the reactor are bath houses with a hot tub, a cold barrel, a sauna and a juice bar. `source/wash.py`, files `shells_wash_*`.
- **Locker rooms** (33): each belongs to one of eleven crews (reactor, cargo, garden, ball team, galley, spacewalkers, night watch, pilots, medics, band, fire brigade) with their own coats, hats, boots and corner piece. `source/changing.py`, file `shells_lockers_tower`.
- **Corner lounges** (24): films, pool, music, beach, arcade, wool, stars and cards, three of each, with a seat under every window. **Reading rooms** (20): book stacks, comics, newspapers, maps and poetry, four of each. `source/commons.py`, files `shells_commons_*`.
- **Winter gardens** (20): jungle, desert, pond, orchard and flowers, four of each, with stone flags and mossy joints. `source/wintergarden.py`.
- **Club rooms** (10): theatre, model railway, giant chess, art and dancing, two of each. **Training rooms** (10): four class rooms, two each for first aid, emergencies and repairs. `source/clubs.py`.
- **Single rooms** (20): indoor pitch, table tennis with a climbing wall, bowling lanes, orchestra and band rooms, two muster halls, two quarantine rooms, the market, six lookouts, and the pilots' mess, simulators, suit room and fitness room. `source/singles.py`.
- **Crop halls** (42) and **harvest rooms** (6) on deck 24: fourteen crops with three halls each, from salad and rice to coffee and vines. `source/crops.py`, files `shells_crops_*`. One unit of a row is stored a few times and placed often: the nodes `Shell_<room>_<n>` share their meshes, so an engine can draw them as instances.

## Workshops
Eight, in the equator gallery, command tower and reactor housing. Each is 23.7 m long. The hull gives them four to six windows out of seven places; the rest are shuttered.

- **Layout**: a welding bay behind orange curtains, then lathe, milling machine, drill and band saw along the corridor wall, with a fighter engine on its stand opposite. Past the door are the tool wall, part drawers, bar stock and a large printer. Work benches run under the windows.
- **Lift table**: the project on it belongs to the setting. `Setting_A` hover bike, `Setting_B` robot league, `Setting_C` a boat that is wider than the door.
- **Moving parts**: lathe chuck, drill, milling cutter, bench grinder and print bed (`Spin_`); welding arm and hanging engine bell (`Swing_`).
- **Change it**: `source/shop.py` is the model. `python build_room.py tex out 0 shop renders bike,boat` also draws pictures of it.

## Galley
One, on command tower deck 12 (`12TA02`), beside the mess hall. It is 14.1 m long with three windows. The five mess halls also have their own small serving kitchens.

- **Layout**: a cooking island under a copper hood in the middle, with gas rings, a hot plate and the serving counter. Cold room, glass fridge and wash-up at one end; brick bread oven, pastry table and herb rack at the other. Prep benches run under the windows, and a food lift goes down to the mess halls.
- **Settings**: `Setting_A` dinner rush, `Setting_B` baking night, `Setting_C` an experiment that got out of its pot. With one galley, `rooms.json` starts it on A (`variant` 0); change `variant` to 1 or 2 in the game for the others. `SETTING=B cargo run` shows B in every room of the demo.
- **Moving parts**: stew spoon, mixer whisk and clock hand (`Spin_`); chef arm and ladles (`Swing_`).
- **Change it**: `source/galley.py` is the model. `python build_room.py tex out 0 galley renders island,bake,colin` also draws pictures of it.

## Senior cabins
Three on deck 5 of the command tower (starboard, port and aft), 18.9 m wide with nine windows each, for the most senior officers.

- **Rooms**: a bed built like a boat behind a round doorway, a sitting room with a 2 m screen, a lemon tree with a bench round it, a fish tank from floor to ceiling, a dinner table for five, a desk, a hat shelf, a parrot on a swing, and a tiled bathroom with a shower. The openings have no doors.
- **Settings**: `Setting_A` the jigsaw, `Setting_B` the kittens, `Setting_C` pirates. Each cabin has a different one, picked in `rooms.json` as `variant`; hide the other two. Kittens, the cannon and the biscuit chest have no collision.
- **Moving parts**: three rings of fish, the hanging planets and a clock hand (`Spin_`); the parrot's swing (`Swing_`).
- **Change it**: `source/senior.py` is the model. `kitten()` and `phat()` in it make kittens and pirate hats for any room. `python build_room.py tex out 0 senior renders door,boat,tank` also draws pictures of it.

## Operations rooms
Two rooms on deck 3, one each side of the ship, 23.7 m wide with eleven windows each.

- **Rooms**: two rows of three consoles face a wall of screens, with a raised desk behind them for whoever is in charge. By the door are a table with the ship floating over it in light, a switchboard with patch leads and a message tube station. At the far end are an alarm panel, look-out consoles, a tea counter, a sofa and a 5 m map of the ship in lights.
- **Settings**: `Setting_A` a quiet watch (starboard), `Setting_C` crazy golf (port), `Setting_B` the smoke was toast. There are only two rooms, so nothing uses `Setting_B` until you change a `variant` in `rooms.json`. Golf greens, extinguishers and paper have no collision.
- **Moving parts**: the ship over the table, the radar sweep, the alarm beacon, a desk fan and a clock hand (`Spin_`); a nodding dog (`Swing_`). The beacon turns all the time; hide it when nothing is wrong.
- **Change it**: `source/ops.py` is the model. `console()` in it makes a console for any room. `python build_room.py tex out 0 ops renders door,map,golf2` also draws pictures of it.

## Briefing rooms
One on deck 6 and one on deck 36 beside the hangar, 18.9 m wide with eight windows each.

- **Rooms**: 24 folding seats on four levels face a stage with curtains, a lectern and a 4 m screen. Behind the seats are a film projector, a planning table with a landscape on it, a coffee counter, chart drawers, prizes and a pin board. Each level is 0.18 m higher than the one in front, and there are steps beside the door.
- **Settings**: `Setting_A` about to start, `Setting_B` plan B to plan Z, `Setting_C` the captain practises a speech on the toys. `rooms.json` picks one per room as `variant`; hide the other two. Toys, flip charts and paper have no collision.
- **Moving parts**: the hanging planet, its moon, two film reels and a clock hand (`Spin_`); the drinking bird on the chart drawers (`Swing_`).
- **Change it**: `source/brief.py` is the model. `hgt()` in it is the shape of the landscape. `python build_room.py tex out 0 brief renders door,plan,toys` also draws pictures of it.

## Officer cabins
Ten suites on decks 5 and 7, 14.1 m wide, one officer each: bedroom, sitting room, dressing room and bathroom.

- **Windows**: every cabin has six windows. The model has places for seven, because the row of six sits further left in some cabins and further right in others. `rooms.json` lists the unused place in `shut`; show that `Shutter_n` and hide the rest.
- **Rooms**: a bed with a shell-shaped headboard, a wall of books, a sofa and dining table, a desk with a big screen, a drinks cabinet, a wardrobe, and a copper bath under the window. The openings between them have no doors. `cap()`, `garment()` and `shoe()` in `source/officer.py` make officers' clothes for any room.
- **Settings**: `Setting_A` evening off, `Setting_B` model railway, `Setting_C` the bath ran over. `rooms.json` picks one per room as `variant`; hide the other two. The railway, the foam and the ducks have no collision. The trains stand still.
- **Moving parts**: the ceiling fan, record, clock hand and goldfish (`Spin_`); the clock's pendulum and an empty rocking chair (`Swing_`).
- **Change it**: `source/officer.py` is the model. `python build_room.py tex out 0 officer renders door,rail,foam` also draws pictures of it.

## Pilot cabins
Twelve rooms on deck 35, above the hangar, 9.3 m wide with four windows each. Two pilots share: Magpie and Biscuit.

- **Room**: rocket-shaped bunk beds, a washroom (the one from the crew cabins), lockers with flying suits, a model desk, a runway painted on the floor. `mini()`, `plane()` and `suit()` in `source/pilot.py` make toy fighters, paper planes and flying suits for any room.
- **Pole**: a pole in the floor marks the quick way down to the hangar. The hatch is modelled shut and has no way through yet; a game can move the player to the hangar floor from there.
- **Simulator**: `Swing_X_7_7_Sim` is a cockpit that rocks from side to side in front of a big screen. Its pivot is in the middle of the ball, looking along the room's +X.
- **Settings**: `Setting_A` model night, `Setting_B` paper plane championships, `Setting_C` a fighter made of cardboard. `rooms.json` picks one per room as `variant`; hide the other two. The planes and the cardboard have no collision.
- **Moving parts**: the ships hanging over the table, a model on a stand and a clock hand (`Spin_`); the simulator and a nodding dog (`Swing_`).
- **Change it**: `source/pilot.py` is the model. `python build_room.py tex out 0 pilot renders door,sim,card` also draws pictures of it.

## Computer rooms
Six rooms: two in the command tower (deck 6) and four beside the reactor (deck 5), 18.9 m long with two windows each.

- **Computer**: 14 cabinets of lights and cables either side of an aisle, six tape machines, an operator's desk under a wall of screens, a big cooler, a printer and a window seat. `rack()` and `drive()` in `source/comp.py` make cabinets and tape machines for any room.
- **NORA**: behind a round doorway is a chamber lined with lamps where the ship's computer looks back at you. The eye is one node, `Swing_Y_4_32_Eye`, with its pivot in the middle and looking along the room's +X, so a game can turn it to follow the player (remove the `Swing` component first).
- **Settings**: `Setting_A` night shift, `Setting_B` one cabinet is far too hot, `Setting_C` NORA has learned to knit. `rooms.json` picks one per room as `variant`; hide the other two. The ice, the scarf and the wool have no collision.
- **Moving parts**: tape reels, cooler fan, the ring of lamps round the eye and a clock hand (`Spin_`); the eye (`Swing_`).
- **Change it**: `source/comp.py` is the model. `python build_room.py tex out 0 comp renders door,nora,knit` also draws pictures of it.

## Laboratories
Five rooms in the command tower (decks 9 and 10), 18.9 m long with seven windows each.

- **Lab**: chemistry island with a working-looking still, long bench under the windows (sink, microscopes, dishes, spinner, robot arm), fume cupboard, backlit sample jars, two fridges, whiteboard, electron microscope, emergency shower, and a rock on a scanner. `flask()`, `beaker()`, `bulb()`, `tubes()` and `scope()` in `source/lab.py` make glassware and microscopes for any room.
- **Gerald**: behind a glass wall at one end is a tall tank with somebody in it. You can walk in and all the way round.
- **Settings**: `Setting_A` a normal day (Gerald is winning at noughts and crosses), `Setting_B` the foam got out of the sink, `Setting_C` somebody left the gravity off. `rooms.json` picks one per room as `variant`; hide the other two. The foam and the floating things have no collision.
- **Moving parts**: rock, DNA ladder, spinner, stirrer and a clock hand (`Spin_`); Gerald, the scanner hoop and the robot arm (`Swing_`).
- **Change it**: `source/lab.py` is the model. `python build_room.py tex out 0 lab renders door,gerald,foam` also draws pictures of it.

## EVA prep
Eight rooms on the main deck (deck 23), four each side, 18.9 m long with two to four of six windows. This is where people get into spacesuits and go outside.

- **Suits**: five on stands, a sixth half on in the dressing frame with its top on a hoist, nine helmets, glove dryer. `legs()`, `torso()`, `helm()` and `suit()` in `source/eva.py` build them, so other rooms can use them too.
- **Airlock**: a real chamber at the end of the room. The inner hatch is folded back and you can walk in; two jet packs, tether reels, padded walls. The outer hatch is shut, with a porthole you can see out of. It does not open yet.
- **On the hull**: each airlock shows as an orange hatch with a striped frame, a ledge, rails, a pair of lamps and its number (AIRLOCK 1 to 8). `HA` in `source/eva.py` and `air_port()` in `source/deckplan.py` must agree.
- **Settings**: `Setting_A` two people about to go out, `Setting_B` mending day, `Setting_C` a small visitor has come in and parked. `rooms.json` picks one per room as `variant`; hide the other two.
- **Moving parts**: beacon, polishing wheel, dryer fan and a clock hand (`Spin_`); the hanging suit top (`Swing_`).
- **Change it**: `source/eva.py` is the model. `python build_room.py tex out 0 eva renders door,lock,guest` also draws pictures of it.

## Escape pods
Twenty-two rooms, 18.9 m long with one to four windows. Four pods in each, six seats a pod: 528 seats aboard.

- **Forward** (17 rooms, 408 seats): six on deck 23 and eight on deck 24 in the equator trench, two on deck 6 of the command tower, one on deck 36 above the hangar. Before a jump everybody is forward.
- **Aft** (5 rooms, 120 seats): four on deck 6 of the reactor housing and one on deck 3, above the aft cabins.
- **Way out**: a pod leaves level. The floor of the trench is 0.6 m deeper than its roof is high (`DIG` in `source/kit.py`), so that the pods of deck 24 clear it. In the leaning walls the caps sit on level tubes. `check_outside.py` follows all 88 pods out, up to 3 degrees off line past the ribs and 6 degrees after that.
- **More or fewer**: `SWAP` in `source/deckplan.py` lists the 16 rooms that were something else before. No other room moved or changed its number.

- **Pods**: 2.3 m across, two each side of the windows, with their noses through the hull. On the shell each one shows as an orange cap with a porthole, a hazard ring and its number, exactly outside the pod it belongs to. The trench ribs there are slimmer and stand clear of the caps, airlocks and windows of both decks (`bay_rib()` in `source/build_ship.py`). `PODX` and `AX` in `source/pods.py` and `pod_port()` in `source/deckplan.py` must agree.
- **Pod 2 is open** and can be walked into: step up, seats, console, porthole with a view out. The other hatches are shut and do not open yet; no pod launches yet.
- **Along the corridor wall**: survival suits in three sizes and one for the cat, launch desk, roll-call board, instructions in three pictures, ration shelf, spare air and a cutaway model.
- **Settings**: `Setting_A` a practice drill with test dummies, `Setting_B` somebody has moved into pod 2, `Setting_C` pod 4 came back. `rooms.json` picks one per room as `variant`; hide the other two.
- **Moving parts**: two beacons, the model and a clock hand (`Spin_`); dice in pod 2 (`Swing_`).
- **Change it**: `source/pods.py` is the model. `python build_room.py tex out 0 pods renders door,inside,back` also draws pictures of it.

## Stores
Fifty-four, spread over the command tower, equator gallery, hangar block and reactor housing. Each is 9.3 x 6 m with one window; the hull puts it in one of two places and the other is shuttered.

- **Layout**: a pallet rack with a rolling ladder across the port end; two rolling stacks on floor rails and a fixed one to starboard, with one aisle wound open; a storekeeper's counter with stock screen and key board by the door; a packing table; a low shelf under the windows; and Tally, a stock robot that has been counting for some time.
- **Settings**: four here. `Setting_A` spare parts, `Setting_B` food, `Setting_C` linen and kit, `Setting_D` lost property. The shelves are part of the room and what stands on them is the setting. `rooms.json` picks one per room as `variant`; hide the other three.
- **Moving parts**: ceiling fan and clock hand (`Spin_`); Tally's head and the two hand wheels (`Swing_`). The stacks themselves do not roll.
- **Change it**: `source/stores.py` is the model; `fill()` lists what goes on each shelf. `python build_room.py tex out 0 stores renders door,doorB,doorD` also draws pictures of it.

## Observation rooms
Eight: two in the command tower on deck 4 and six in the reactor housing on deck 3. Each is 28.5 m long with 17 windows out of 18 places; the last is shuttered.

- **Layout**: an orrery in the middle, loungers and pier binoculars along the glass, stargazing steps at the port end, a great telescope and a window seat to starboard. On the corridor wall: the sightings board and chart cabinet, star finder, meteorite cases and cocoa bar. Five constellations on the ceiling.
- **Settings**: `Setting_A` quiet watch, `Setting_B` meteor night, `Setting_C` something looked back. `rooms.json` picks one per room as `variant`; hide the other two. In C the visitor is modelled just outside the glass, about 5 cm thick, inside the hull wall.
- **Moving parts**: five planets (`Spin_`) and the telescope (`Swing_`).
- **Change it**: `source/observe.py` is the model. `python build_room.py tex out 0 observe renders orrery,scope,eye` also draws pictures of it.

The displays now need two pictures. `screens_emissive.png` is 2048 x 8192, the largest size most graphics cards take, and is full. `screens2_emissive.png` holds rows 16 and up; raise `MORE` in `source/screens.py` to add rows.

## Displays
`source/screens.py` draws 91 displays (helm, gunnery, core map, alarms, vital signs, body scan, crops, turbine, a film, arcade games, menu, ship status, star chart, radar and so on) into two pictures, the first 2048 x 8192 texture shared by every screen aboard. Edit the text there and run `python screens.py tex`.
`display`, `screen` and `keys` in `source/interior_kit.py` place a housed display, a bare one, or a block of keys. The pictures are still images.

## Deck plan: rooms and windows
`source/deckplan.py` is the single source for rooms and windows. It lists the rooms on each deck, and the shell build places the windows from it.
The current plan has 1,227 rooms of 81 types and 1,907 windows. Rooms of one type can share an interior.

- **Deck grid**: a floor at every multiple of 4 m. Deck n is at Y = 92 - 4n, so deck 1 is the bridge and deck 38 the hangar.
- **Rooms**: a multiple of 4.8 m wide (less 0.3 m for the wall between), 6 m deep, 3.4 m high, starting 0.6 m inside the hull.
- **Windows**: 0.9 m wide, 1.6 m apart, sill 1.25 m and head 2.6 m above the floor. The room type sets how many.
- **Inside the ring of rooms**: corridors, lifts and services, laid out by `source/corridors.py`. These have no windows.
- **Stairs T** (decks 6 to 10, X -8, Y 179.8): on the port side at the aft end of the upper tower decks. Four furnished rooms (06TC02, 07TC02, 08TC02 and 09TC03) give up a corner to their shaft; `source/notch.py` holds what each one loses and where its furniture went.
- **Second doors**: rooms from which a stair was more than 60 m away have a door at the other end too (`SECOND` in `source/corridors.py`).
- **Doors between rooms**: six lead straight from one room into the next (`source/links.py`, built by `build_shells.py`). Four of them pass a pressure bulkhead and are pressure doors, PD-23-R1, R2 and PD-24-R1, R2.
- **Pressure doors**: 46 stand where the corridors of decks 23 and 24 cross a pressure bulkhead (`Bulkhead_PD-<deck>-<number>_1` to `_4`). They are drawn open, 1.60 x 2.25 m clear, with four leaves that slide into the frame; the extra `shuts` on each leaf says how far it moves to close.
- **Shaped rooms**: 797 rooms fill what the standard rooms leave over, right up to the hull and the corridor corners (`source/shaping.py`). They have `shaped: true` and a footprint of any number of corners. `source/build_shells.py` builds them in place, many to a file (`shells_*.glb`), with simple furniture. `shells.json` lists them and `interiors.json` streams them.
- **Middle of decks 23, 24, 35 and 36**: 272 of the shaped rooms, laid out on a grid by `middle()` in `source/shaping.py`: crop halls, water and recycling plant, chillers, switchgear and batteries on deck 24; workshops, clubs, sports and a market round the garden on deck 23; warehouses beside the cargo wells on both. The longest walk from a door to a stair is about 60 m. `BULKHEAD` there holds the lines of the pressure bulkheads. The hangar bays take the middle of decks 35 and 36, so only the island between them has rooms. `cad/MIDDLE.md` has the details.
- **Bridge**: its glazing is one continuous band, so it is listed with a single window. Its footprint has six corners, not four, and follows the glass.
- **When you model a room**: use its `footprint` and `windows` from `deck_plan.json`, then add its type to `MODELLED`. `door` is the middle of its doorway on the room side.
- **Glass**: each room has its own glass in the hull model, `Pane_<room id>`, a lit picture for the far view. Hide it once the room behind is loaded and you see straight in; `rooms.rs` and the website do that.

`python check_plan.py out` confirms every window has a pane and a clear view, and that no hull part cuts through a room or corridor or pokes up through a floor. It also looks out of every furnished room's windows.
`python check_halls.py out` takes seconds and confirms that no room, corridor, stair or riser stands inside a big hall. Run it before you push a change to `halls.py`, `corridors.py` or `shaping.py`. `python check_hull.py out` does the same for the plates inside the hull model: none may stand in a hall.
`python check_walk.py out` confirms a 1.8 m person can reach every part of the hangar and all 1,220 room doors using only the stairs, and can walk into every furnished room.

`python check_walk.py out walk.pkl` also saves the walk. `python check_routes.py out walk.pkl` then measures how far it is from every place in every hall to the nearest stair or refuge, and fails above 60 m. It also lists the rooms that are farther than that from a stair.
`python check_lamps.py out rooms` does the same check for the lamps of the furnished rooms in `rooms.json`. `python check_lamps.py out` finds lamps in the big halls that hang too close to a floor, wall or tank and burn it white. With `--fix` it gives them a weaker kind by renaming the lamp nodes in the built models. Run it with `--fix` after every hall you build. `--dark` lists places where people walk that get little light. Kinds from strong to weak: `Hall`, `Sun`, `Bay`, `Soft`, `Work`, `Room`, `Niche`; the website (`SOCKET` in `web/src/viewer.js`) and the game (`bevy_demo/src/hangar.rs`) hold their strengths.
`python check_faces.py out` confirms no surface shows its invisible back to someone inside. Add `collision` or `visible` to run one half; the two can run side by side.

## Big halls
Reactor hall, garden, cargo hold, two engine halls, two heat exchanger halls, sensor bays, cold store, fore stores, vehicle hold, freight lift, fabrication hall, two water tanks, two engine plants, the spine cargo bays, the nacelle drives, two propellant halls, two oxygen rooms, the shield tank, the jump drive, its two energy stores, the cistern and the cold space under it: one file each (`interior_<hall>.glb` and its collider), streamed from `interiors.json` like the corridors. `source/halls.py` holds their sizes, `source/hall_kit.py` the shared parts. `Light_*` sockets carry the lamps.

- **Vehicle hold** (deck 29, Y -24 to -8): two halls, 63 x 86 m each, either side of the fore core's lift lobby, joined by a 12 m road. Ground vehicles to starboard, fighter spares to port. The vehicles are separate nodes from `source/vehicles.py`; none of them drives yet.
- **Freight lift**: `Lift_Freight_1`, a 14 x 10 m platform between the vehicle hold and the cargo hold on deck 22. It works like the other lifts (E up, Q down). Its node carries `half` and `depth`, the size of the platform; lifts without them are ordinary cars.
- **Fabrication hall** (deck 22, Y 4 to 24): 94 x 37 m above the main corridor. Two sunken pits on deck 23 are the way in, with stairs up to the shop floor. Plates go from the furnace through the rolling mill, press, gantry mill and welding robots; a control room stands over the middle.
- **Sensor bays** (deck 23, Y 394.7 to 470): one in each bow prong, 75 m long and narrowing from 29 to 10 m, with a floor two decks below the gallery. Starboard is the listening bay with a horn 53 m long, port is the observatory with the big telescope. A short corridor leads to each through a pressure door in the front plate of the main hull, and each has a refuge for 8 people near its nose, as the nearest stairs are more than 100 m away. One file, `interior_sensors.glb`.
- **Fore stores** (deck 29, Y -24 to -8): 92 x 16 m of spare parts aft of the vehicle hold, one way in from each half of it, with an upper floor at the starboard end. One file, `interior_stores.glb`.
- **Cold store and seed vault** (deck 29, Y -24 to -8): 100 x 60 m of frozen food forward of the vehicle hold, one way in from each half of it. Three stacker cranes run between six racks. Stairs at the forward end lead to a round door and the seed vault, 40 x 24 m, on deck 28. One file, `interior_cold.glb`.
- **Water tanks** (deck 22, Y 4 to 18): one each side, 134 m long, between the garden and the hull, about 36,000 tonnes of drinking water each in four cells. A corridor from stairs A on deck 22 leads to a dry gallery with pumps, filters and windows into the water; stairs go up to walkways over the surface and a diving platform. To starboard cell 2 is drained for cleaning and you can walk in; to port every cell is full. The steel that carries the water is modelled: every 4 m a floor girder 2.48 m deep (3.52 m in cell 3), a frame 2.0 m deep up the hull side, one 0.98 m deep on the inner wall, and 27 columns in each side wall of the vehicle hold below. In the drained cell a walkway crosses the girders. `TANK_FRAMES`, `TANK_FRAME`, `TANK_COLS` and `tank_girder()` in `halls.py` hold the sizes. The hull side of the cells is the `outer` line in `halls.TANK`. Water depth is drawn with see-through sheets (`WaterDepth`), so nothing needs a special shader. `SIDE=S python build_water_tank.py tex out 0`; `interior_water_s.glb` and `interior_water_p.glb`.
- **Cooling after a stop** (sheet M-251): two shafts 2.1 m square go through the whole reactor hall, from two flaps in the roof of the cistern to the coolers in the shield tank. Each has an arm for hot and one for cold water into the reactor. The water moves by itself, without a pump. `RCL` in `halls.py`
- **Shield tank** (Z 36 to 56, Y -384 to -306): 114 x 78 m of water, 20 m deep, between the reactor and the crew rooms above it. A dry glass tunnel leads from the gallery of the upper engine plant (deck 13) through a glass dome to an end room with a refuge. Eleven steel trusses carry the water. Between them: a wreck, a bus stop, six shoals and Gerald. A steel wall aft of the dome (sheet S-151) splits the water in two, so a leak empties one half only: 117 uprights on the stern side, and on the bow side a painting of the deep sea by people who were born on a ship. There the glass tunnel becomes 5.5 m of steel tube, with a bellows ring in the wall and a pressure door at each end. Two coolers of four bundles each (M-251) take the heat of the reactor after a stop; one stands beside the bus stop and is called the kettle. `build_shield_tank.py`
- **Jump drive** (Z -36 to 40, Y -262 to -190): a hall 76 x 72 x 76 m ahead of the reactor with a ring 59 m across that stands upright round the main corridor and a second coil 72 m across round it, so everybody who walks aft walks through the middle of it. Six hoops turn inside it on magnets. Four doors on deck 23, galleries, a control cab over the corridor, stairs to the floor on deck 32, and a pressure door across the corridor on either side of the ring. One of the 24 segments is a doughnut. A second coil, 72 m across, runs round the ring against its field, so that the magnetism outside the hall nearly cancels (sizes in `halls.JUMP['outer']`, solids in `cad/equipment/jump_ring.py`). It stands on two saddles with twelve jacks each and is held by four arms to the side walls, and 24 links carry the ring inside it. It passes through the side galleries on deck 23, where a way along the wall stays, and leaves 1.46 m to the floor in the middle: people go round it beside the saddles. One of its segments is a candy cane. Two cranes of 375 t, one on each side. The coil is held together by bands of carbon fibre inside its case: 9,000 t for the whole ring, where steel would need 29,000 t (sheet S-141). Two leads 600 mm thick join ring and coil at the foot, and a line of cold helium runs round the coil on its aft side, fed at both feet; its vent leaves at the top and ends for now on the port side at Z 21.5. `build_jump_drive.py`
- **Energy stores** (Z -36 to -8, Y -150 to -100): one in the nose of each nacelle, 28 x 50 x 28 m, more than 80 m from the hydrogen. Together they hold the energy for one jump in 16 flywheels of 300 t, each in a bay with 2.2 m of armour all round (PBO fibre between steel skins, sheet S-142; `halls.ENERGY['wall_']`), turning in pairs against each other. The armour has no window: a round screen of 5.2 m in front of each bay shows the wheel by a camera that looks through a bent hole of 0.30 m. Nobody may be in the hall while a wheel turns faster than a tenth of its speed, so in the game the wheels stand still and the screens show a replay. Under each screen is the way into the bay: a stepped plug of 9.5 t, 1.30 x 2.40 m outside and 1.00 x 2.10 m inside, held by six bolts and drawn out on a carriage (sheet A-299B, `halls.ENERGY['plug']`). Behind each bay a blow-out panel in the hull lets a failure go out to space. Galleries on decks 26 and 29, floor on deck 32, two ways in from the nacelle drive hall, three refuges each. `source/leads.py` models the jump leads, one round coaxial lead a side with bends of 3 m radius: under the inboard walkway of the nacelle hall, through the heat exchanger hall and between the oxygen rooms to the ring. A switch room stands at each end of a lead, laid out like the solids of `cad/equipment/jump_switch.py`; the toaster on the roof is a joke. Each wheel has a bearing cage of its own, and the ring of the jump drive lies in shoes on slide plates and jacks, because it grows by up to 0.25 m when it is charged (sheets S-141 and S-142). The leads run the whole way, also through the aft pylons (up through a caged opening of 0.9 x 1.7 m in the inboard walkway) and inside the walls past the oxygen rooms. The energy (2.3 TJ), the weight of the wheels and the discharge in 60 s are assumptions. `halls.ENERGY` holds the sizes. `build_energy.py`
- **Coolant cistern** (deck 35, Y -384 to -304): 120 x 80 m and 12 m high under the reactor, with 96 columns (16 thicker ones carry the double walls beside the reactor). Walls, roof and columns are lined with 0.4 m of brick, floor top z -47.8 (S-133, A-296). It stands empty and dry, so that the reactor can be drained into it: the coolant is 25,000 t of molten lead (1,200 K into the core, 1,560 K out), which would come down four pipes under the middle of the reactor (`halls.CIST['dump']`) in seven minutes and stand 0.3 m deep, at the yellow line round the foot of every column. No water may lie where hot lead or sodium comes down. The floor is black stainless steel in plates of 2 x 4 m, polished like a mirror, which everybody takes for a puddle. The gondola is bolted down at its landing. People may go in only while the reactor is off and the four dump valves are locked by hand; the lights at the doors say so. Two ways in from the lower engine plant. `build_cistern.py` The two ways in end in plug doors over a sill (z -47.4), the five refuges have the same lining and a cover, and a matt strip with arrows on the mirror floor leads to the doors.
- **Cold space under the cistern** (A-296B, `build_under.py`, `halls.UNDER`): 120 x 85 m between the cistern's floor and the hull plate, full of nitrogen at -44 to -84 degrees. Two hatches at (±10, -393.4) in the floor of the lower engine plant, stairs in a casing, a tight door in the bulkhead at Y -386 on each side, 300 m of grating walks at z -52.6 with bridges over the oxygen pipes, and at the bow end, starboard, a closed shaft with ten flights up to a cabin on the floor of the heat exchanger hall. The cabin's door is on its port side: to starboard stands the footing of a heat exchanger. The shape of the hull plate is written down in `UNDER['plate']`; measure it again if the hull changes there. Not a place to stay, so `check_routes.py` leaves it out.
- **Airlocks, blowers and pipe steel** (A-845, S-165): each of the eight EVA prep rooms has a real airlock, a pressure wall 0.25 m thick with one porthole and a hinged pressure door, and the lock is lined 0.25 m all round (`eva.py`). The heat exchanger halls have the four emergency blower sets and the two argon bottles of the lead loops, the exchangers stand on four legs, and the cooling water pipes with their stands, masts and brackets are drawn from `cad/routes/M.json` and `cad/schedules/S_pipe_steel.csv` (`pipe_steel.py`, also in the jump drive hall).
- **Hangar gate, aft lead exchangers, pump columns** (A-845 row A195, rows A152 to A155): a pressure gate of two leaves 5 x 6 m stands shut in the passage between the hangar bays, with a small door for people in one leaf (`build_hangar.py`). Each heat exchanger hall has two more lead exchangers on long legs in the aft bay and the columns of the two lead pumps. Refuges R116 and R117 stand clear of the hydrogen pipes, and the bow door of the garden says that it shuts first.
- **Pressure doors on every deck**: 101 more pressure doors stand in the corridors where they pass a bulkhead (`corridors.MORE`, from `cad/schedules/A_pressure_doors.csv`), held open with their leaves in the pockets; all share one frame and one leaf. PD-06-9 and PD-06-10 are left out, they would stand in a crossing. The small door in the hangar gate is a sliding pressure leaf of 1.10 x 2.10 m (`build_gates.py`).
- **Pressure doors, decks 23 and 24** (`SINGLE`, `PRESS`, `HELD` in `corridors.py`): beside the older pairs, eight with one leaf in the corridors that run across the ship (PD-23-51 to -54, PD-24-51 to -54), drawn open, leaf in its pocket; `shuts` is how far it runs to close. Fifteen rooms with doors into two pressure parts have one of them as a pressure door; those of the market and the muster hall carry `held` and stand open by day.
- **Propellant halls** (deck 23 walkway, floor on deck 32, Y -300 to -213): a hall 72 m high on each side of the engineering block with three tanks of liquid hydrogen on legs, up to 29 m across and 62 m tall. Walkways on decks 23 and 17 and a stair tower of 15 flights join floor, middle and top. Two steel boxes, 1.2 m thick, cross the hall between the first and second tank and carry the push of the drives inward (sheet S-147B); the deck 23 walkway passes between them with 2.80 m of height. The way in is a door at Y -304 from the heat exchanger halls. One tank is empty for repairs, HENRY III to port, and can be entered. `build_prop_hall.py`
- **Oxygen rooms** (Y -300 to -278, X -39 to 39): two rooms of 78 x 22 m between the propellant halls. The upper one (deck 21, gallery on deck 17) holds three round tanks 17 m across, painted like pool balls, the lower one (deck 32) nine tanks stacked like barrels in a cellar. Both are reached from both propellant halls, on decks 17 and 32. `build_oxy_room.py` Ways out besides the propellant halls: a lock in the bow wall on each of the three floors leads to stairs P, which go on 36 m below deck 23 (sheet A-297). The doors on the two lower floors stand 1.8 and 1.4 m over the floor, above the liquid of a burst tank. The walk of 60 m is counted to the lock, where the protected way begins; from the farthest corner of the upper room it is 12 m more to the door of the stairs. Of the two doors of a lock only one opens at a time: `lock` and `door` in the extras of the leaves, `halls.OXY_OUT` holds the sizes. The three refuges that would have stood in liquid oxygen are gone (`gone` in `halls.REFUGES`; the others keep their numbers).
- **Nacelle drives** (deck 26 walkways, floor on deck 32, Y -36 to 4): a hall 275 m long and 48 m wide in each nacelle. Ten coil rings, one behind each clamp on the outside, stand round a core of plasma, with a spinning rotor in each ring. The way in is a door in the cold bay of the heat exchanger hall and three flights of steps down inside the aft pylon, through real openings in the hull and in the nacelle. Four bridges cross over the core, three long stairs go down to the floor, and there are 12 refuges in each. `halls.NAC` holds the sizes. `SIDE=S python build_nacelle.py tex out 0`; `interior_nacelle_s.glb` and `interior_nacelle_p.glb`.
- **Spine cargo bays** (deck 23 gallery, floor on deck 26, Y -12 to 12): a canyon 298 m long, 20 m wide and 24 m high on each side of the main walkway. Six bays a side, one for each pair of container berths outside, with a clamp and hatch per berth; the three free berths are the three gaps in the containers on the hull. Each bay has a door and two windows on the main corridor, a catwalk across and its own theme on the floor; four of the six have stairs down and a refuge, and four refuge cabins stand on the outboard walkway. A cargo tram runs the length of each side under the ceiling. The ring frames of the hull are open rings, so the bays pass through them. `halls.SPINE` holds the sizes. `SIDE=S python build_spine_bay.py tex out 0`; `interior_spine_s.glb` and `interior_spine_p.glb`. Outside, every berth has a round hatch 4.40 m clear with a ring in the plating (sheet S-149): a docking tunnel with bellows leads to each box, two filling pipes to each tank, and the three free berths have red lids.
- **Engine plants** (decks 15 and 35): the pump rooms of the three small thrusters, 88 x 37 m, above and below the engine halls, reached from stairs L. The upper one, 20 m high, holds one turbopump 22 m long, an oxidiser and a fuel tank, preheaters and a crane; the lower one, 16 m high, two smaller pumps, the front of both lower thrusters, flywheels and the bilge. Each has a gallery with the driver's desk. `halls.PLANT` holds the sizes. `PLANT=U python build_engine_plant.py tex out 0`; `interior_plant_u.glb` and `interior_plant_l.glb`.
- **Heat exchanger halls** (deck 23 galleries, floor on deck 29, Y -24 to 24): one each side of the reactor, 46 x 80 m, reached through doors on the reactor gallery. The spar of the aft pylon parts each into a hot bay, with two cut-away tube exchangers, and a cold bay, with four plate exchangers under a cold drum. `interior_heat_s.glb` and `interior_heat_p.glb`.
- **Moving parts**: halls use `Spin_` and `Swing_` nodes like the rooms, and `Slide_<axis>_<speed>_<reach>_<name>`, which travels to and fro: speed in tenths of a radian per second, reach in centimetres. `Slide_Z_2_560_Gantry` goes 5.6 m each way. `rooms.rs` moves them all. They have no collision of their own.
- **Change them**: `python build_vehicle_hold.py tex out 0 renders enter,rovers` also draws pictures. Build the halls before `build_corridors.py`, which lists them in `interiors.json`.

## Rooms inside the command tower
127 furnished rooms fill the middle of decks 3 to 13, inside the ring corridor. They have no windows. `source/inner.py` sets their sizes and packs them; what is left over is closed duct shaft.

| Room | Number | Inside size | Settings A, B, C | Source |
|---|---|---|---|---|
| Laundry | 10 | 9.3 x 6 m | wash day, foam flood, everything went pink | `laundry.py` |
| Vault | 15 | 9.3 x 6 m | shut, door open, poker night | `vault.py` |
| Power room | 16 | 9.3 x 9 m | normal, repairs, picnic in a power cut | `power.py` |
| Air plant | 23 | 14.1 x 9 m | normal, dusty filters, kites | `air.py` |
| Tank room | 18 | 14.1 x 12 m | normal, a leak, goldfish in the drinking water | `tankroom.py` |
| Deep store | 25 | 14.1 x 12 m | quiet, an avalanche of rubber ducks, the opened crate | `deep.py` |
| Storm shelter | 20 | 14.1 x 12 m | ready, storm, party | `shelter.py` |

`rooms.json` picks one setting per room as `variant`. `python build_room.py tex out 0 <source name> renders door` draws one. Moving parts are `Spin_` as elsewhere; a minus sign (`Spin_Z_-31_AirFan2`) turns the other way.

## Drawings and CAD
`cad/` holds the drawing set. Every sheet is A1, true vector, and made from the same plan as the models. A small key plan above the title block marks in red where on the ship a sheet is.

- **Sets** in `cad/pdf/`, one PDF per discipline: G general, A architectural, S structural, M mechanical, P plumbing, F fire, E electrical, T telecom, C building automation. 935 sheets. The jump drive is on A-298 to A-299D, S-141, S-142, M-240 to M-244, P-226, P-227, F-225 to F-227, E-199 to E-199E, T-197 to T-197C and C-721 on.
- **One basis**: `cad/basis.py` holds the numbers every set works from (pressure, loads, air, water, power, clear heights, service lanes). It is printed on G-002. `cad/BRIEF.md` has the rules for a new sheet. `cad/schedules/` has the tables as csv, and `open_*.csv` the open points shown on G-003.
- **Structure**: `cad/struct_calc.py` is the written calculation and stops if a member is overloaded. `cad/framing.py` places every frame and beam from the plan. `cad/steel.py` draws the sheets. Cabin pressure against vacuum sizes the hull: 25 mm plate, frames every 1.60 m between the windows, a deck tie every 4 m.
- **DXF** `cad/dxf/deck_NN.dxf`: one per deck, in metres, bow along +X.
- **STEP** `cad/step/deck_NN.step`: floor plates, walls, glazing and doors as solids, in millimetres, x starboard, y bow, z up. All decks share one origin. `hull_massing.step` is the hull as 4 m steps, not its real surface.
- **What is missing** is on G-003. This is a concept set, not one to build from.
- **Rebuild**: `pip install -r cad/requirements.txt`, then in `cad/`: `python arch.py`, `python steel.py`, then the services `mech.py`, `controls.py`, `plumb.py`, `fire.py`, `elec.py`, `telecom.py`, then `python clash.py MPFETS` (overlaps between the sets, worst first, in `cad/schedules/clash.csv`), `python general.py` (last, it lists the others), `python dxf.py`, `python solids.py ../bevy_demo/assets/ships .`. A sheet number after a script draws only that sheet.

## Website
`web/` is the ship viewer and drawing browser at https://robdegeorge.com/Perihelion/. Every push to `main` that touches the models, the drawings or `web/` rebuilds it (`.github/workflows/website.yml`, published from the `gh-pages` branch).

- **It reads** `deck_plan.json`, `rooms.json`, `interiors.json`, `space_plan.json` (big spaces: amber outline while planned, green once `built`), every `.glb` that is not a collider, `cad/pdf`, `cad/dxf` and `cad/step`. New rooms and new room types appear by themselves. A new model that is not listed in those files needs a line in `web/src/viewer.js`.
- **It relies on** the node names described here (`Setting_*`, `Shutter_*`, `DoorPanel`, `Spin_*`, `Swing_*`, `RoomDoor_*`, `Socket_Light_*`), `Pane_<room id>` for the glass that goes once a room is loaded, and `shells.json`.
- **Behind the walls**: `cad/routes/<letter>.json` holds steel, ducts, pipes and cables as straight lengths; each file becomes a layer in the viewer.
- **Speed**: `web/src/pack.js` joins the parts of the hull and of each section into one draw per material. Doors, fans and panes are still separate nodes in `userData.tree`; after moving one call `sync`, to hide one call `show`. The scene does not update places by itself, and the picture is drawn only when something changes: call `stir()` after any change that should be seen. Sections more than 130 m away are dropped.
- **Loading indoors**: rooms load from 26 m, halls from 60 m, further the faster you go, and height counts for more than distance on a deck (`REACH`, `HALL` in `web/src/viewer.js`). A door stays shut until its room is there. Outside and in the cut and see-through views everything that can be seen loads. The website build splits `shells_*` and the corridors of the tower, equator and reactor into one file per deck, by the deck number in the node names (`Shell_12…`, `RoomDoor_12…`, `Deck12`): keep the number there.
- **Cistern floor**: `web/src/mirror.js` draws the hall a second time from under the floor, at 45 % of the size, and mixes it into the material `MirrorSteel` of `interior_cistern.glb`. Only while the camera is in the cistern of a whole ship and the floor can be in view; never on touch screens or once the viewer has lowered its quality. It needs the floor to be flat at the bottom of the hall's box.
- **Phones**: the two sheets of screens (`screens*_emissive`, up to 2048 x 8192) come at half size, `textures/half/`, on touch devices and where a device cannot take 8192. They were most of the picture memory: 303 MB became 173 MB in the market hall. On a small screen the view tools are one row per choice and cover about a third of the ship; on a wide, low screen they stand at the side.
- **Engine light on phones**: phones draw no bloom. `halo()` in `web/src/viewer.js` finds the bells and the nacelle engines from the parts with the materials `EngineGlow` and `EngineCore` and puts one soft patch of light on each, seen from astern only, not indoors and not with the ship opened. Keep these two material names. Picture: `screenshots/web_phone_engine_glow.jpg` (before, after, desktop).
- **Drawings page**: `build.mjs` also writes every sheet as a file of its own, `cad/<set>/<number>.pdf`, and the page opens only that: one sheet is 0.1 to 0.2 MB, where a set is up to 23 MB. The whole sets stay for download. The box over the list finds sheets by number, title, deck or discipline; `/` goes to it, Enter opens the first.
- **Size**: `web/models.mjs` shrinks the models about eightfold and leaves the originals alone.
- **Build it here**: `cd web && npm ci && node build.mjs`, then serve `web/dist` (`python3 -m http.server -d dist`). `SKIP_MODELS=1 node build.mjs` redoes only the pages and data.

## Nodes
Meshes: CommandHull, Bridge, Spine, CargoModules, Hangar, HangarDressing, Engineering, Nacelle_L, Nacelle_R, Details.
Empties for attaching gameplay: `Socket_Thruster_*`, `Socket_Turret_*`, `Socket_Dock_L/R`, `Socket_Hangar_L/R`, `Socket_Hangar_Deck`, `Socket_Bridge_View`.

## Rebuild
Needs Python 3.13 with `bpy numpy scipy pillow shapely`.

    cd source
    python textures.py tex
    python build_ship.py tex out 0      # or 1, 2, hull. 0 also writes the deck plan
    python check_outside.py out         # after LOD 0
    python build_hangar.py tex out 0
    python garden_textures.py tex
    python build_reactor_hall.py tex out 0
    python build_garden.py tex out 0
    python build_cargo_hold.py tex out 0
    SIDE=S python build_engine_hall.py tex out 0    # and SIDE=P
    python build_vehicle_hold.py tex out 0
    python build_freight_lift.py tex out 0
    python build_fab_hall.py tex out 0
    python build_sensor_bays.py tex out 0
    python build_fore_stores.py tex out 0
    python build_cold_hall.py tex out 0
    SIDE=S python build_heat_hall.py tex out 0    # and SIDE=P
    SIDE=S python build_prop_hall.py tex out 0    # and SIDE=P
    SIDE=U python build_oxy_room.py tex out 0    # and SIDE=L
    python build_shield_tank.py tex out 0
    python build_cistern.py tex out 0
    SIDE=S python build_under.py tex out 0    # and SIDE=P, the shaft
    python build_jump_drive.py tex out 0
    SIDE=S python build_energy.py tex out 0    # and SIDE=P
    python build_corridors.py tex out 0
    python build_gates.py tex out 0
    python build_shells.py tex out 0    # rooms that take the shape of the hull
    python build_rooms.py tex out 0
    python build_bridge.py tex out 0
    python build_room.py tex out 0 mess
    python build_room.py tex out 0 reactor
    python build_room.py tex out 0 medbay
    python build_room.py tex out 0 hydro
    python build_room.py tex out 0 lounge
    python build_room.py tex out 0 mach
    python build_room.py tex out 0 gym
    python build_room.py tex out 0 office
    python build_room.py tex out 0 shop
    python build_room.py tex out 0 galley
    python build_room.py tex out 0 observe
    python build_room.py tex out 0 stores
    python build_room.py tex out 0 pods
    python build_room.py tex out 0 eva
    python build_room.py tex out 0 lab
    python build_room.py tex out 0 comp
    python build_room.py tex out 0 pilot
    python build_room.py tex out 0 officer
    python build_room.py tex out 0 brief
    python build_room.py tex out 0 ops
    python build_room.py tex out 0 senior
    python build_room.py tex out 0 laundry
    python build_room.py tex out 0 vault
    python build_room.py tex out 0 power
    python build_room.py tex out 0 air
    python build_room.py tex out 0 tankroom
    python build_room.py tex out 0 deep
    python build_room.py tex out 0 shelter
    DOOR=09TA01 python build_room.py tex out 0 hydro        # the rooms with a moved door, see door_move.py
    DOOR=09TC02 python build_room.py tex out 0 shelter
    DOOR=08TC03 python build_room.py tex out 0 power
    DOOR=07TC03 python build_room.py tex out 0 power
    DOOR=07TA02 python build_room.py tex out 0 officer
    python share_textures.py out ../bevy_demo/assets/ships   # last: copies interiors, pictures shared
    python plot_plan.py out             # deck plan pictures

The shipped LOD1 uses the textures at half size; LOD2 and the collider build use quarter size.
