# Machinery as solids

STEP files in millimetres, ship axes (x starboard, y bow, z up), one named and coloured body per part. Sizes come from `source/halls.py`; change them there and run the script again.

| Script | Writes | What |
|---|---|---|
| `jump_ring.py` | `step/jump_ring.step`, `jump_ring_mass.csv` | Ring of the jump drive, clamps, hoops, cage, saddles, wall arms, at its place in the ship |
| `jump_switch.py` | `step/jump_switch_{right,left}.step`, `jump_switch_{mass,connections,places}.csv` | Switch room of a jump lead with end of the lead, main contact, vacuum interrupters, bypass, capacitor, resistor; origin on the floor, front to -y. Places of the four rooms in the csv |
| `flywheel.py` | `step/flywheel.step`, `flywheel_mass.csv` | One flywheel with bearings and frame FW1, and all sixteen in place. The csv is for one, at the origin, axis along x, inboard to -x |
| `tanks.py` | `step/tank_*.step`, `tanks_mass.csv`, `tanks_feet.csv`, `tanks_connections.csv`, `tanks_envelope.csv`, `tanks_routes.csv` | Six hydrogen tanks, three oxygen balls, nine oxygen drums with legs, cradles and the rack OP1. The STEP files of the balls and drums hold one tank at the origin and all of them in place |
| `places.py` | `places.json` | Where the electrical set packs generators and fuel cell modules (40 s). Run it first when rooms or ratings change |
| `generators.py` | `step/turbine_generator.step`, `generators_{mass,place,feet,connections,envelope}.csv` | Steam turbine, gear, generator of 5,500 kW on a base frame, 34 t; one at the origin and SSTG-A1, B1, A2, B2 in place |
| `fuel_cells.py` | `step/fuel_cells_EPU-A.step`, `_EPU-B.step`, `fuel_cells_{mass,feet,connections,envelope,routes}.csv`, `fuel_cell_module_mass.csv` | 2 x 24 modules of 200 kW, headers, trunks, pumps FCP-24, buffer tanks, in place in 24ES07 and 24EP07 |
| `places_mech.py` | `places_mech.json` | Where set M puts chillers and helium machines, and their ratings (90 s). Run it first when set M changes |
| `chillers.py` | `step/chiller_*.step`, `chillers_{mass,feet,connections,envelope,routes}.csv` | Six chillers CH-24 of 1,550 kW and CH-03 to -06 of 1,000 kW, each for the right and the left hand, one at the origin and all in place |
| `helium_cycle.py` | | Flow, power and exchangers of the helium machines, first order |
| `helium_machines.py` | `step/helium_compressor_*.step`, `step/cold_box_*.step`, `helium_{mass,feet,connections,envelope,routes}.csv` | Compressor sets HHC-29 (4) and OHC-29 (2), cold boxes HCB-23 (4) and OCB (2), starboard and port |
| `places_pumps.py` | `places_pumps.json` | Duties and places of the pumps from the sets F and P (90 s) |
| `pumps.py` | `step/pump_*.step`, `pumps_{mass,feet,connections,envelope,routes}.csv` | Fire pumps FP-12, FP-03 (2 each) and FP-22 (4), feed pumps LP-32 for hydrogen (6) and OP-32 for oxygen (2), one at the origin and all in place. Needs the STEP files of the tanks for the check of distances |
| `ship.py` | | Finds the routes of all sets round a machine |
| `kit.py` | | The tools: shapes, masses, STEP |

Run: `pip install cadquery-ocp`, then `python jump_ring.py`. `NOSTEP=1 python tanks.py` checks without writing the big files. Each script checks clearances, stops with an error code if one fails, and reads its STEP file back to compare the volume.

## Assumed
- Section of the coil: 2,475 t of carbon fibre (the least the field needs, S-141), a winding pack of 7,000 kg/m³ in the middle, a steel case of 40 mm, copper cooling bands. The maker of the coil has to confirm all of it.
- Plates of hoops (12 mm), cage (16 and 20 mm), magnet housings (25 mm), feet and wall plates (60 and 40 mm) are chosen so that the parts can be built. Their strength is not calculated.
- Flywheel: shaft 1,200 x 50, spokes of carbon fibre, four rims of equal mass.
- Frame FW1: a cage in each bay, laid in the steel lining: two ring beams 600 x 400 x 30, four corner beams 450 x 450 x 20, four struts 406 x 30 to each bearing. No bolts and no ties through the armour: a bay takes the forces of its own wheel and passes them as pressure through the lining (60 mm) into the ceramic felt, 235 kPa at most; the limit of 300 kPa for the felt is assumed. The two wheels of a pair cancel in the armour block, not in a steel frame. A tie through the armour would need a hole in the wall that has to stop a burst wheel.
- Motor of a flywheel: 2.4 GW on average, 17 MNm at half speed; no set shows it. Space is kept for a disc of 0.20 m beside each face of the rim. Its mass (27 t a disc) is a guess.
- Assembly of a flywheel: the wheel goes in from the outboard side through the ring beam, 55 mm free all round; outboard struts, bearing and stator disc afterwards.
- Switch room (193 kA, 100 kV): the main contact carries the current and hands it to four vacuum interrupters; a charged capacitor (1 mF, 10 kV) makes a zero of the current; a resistor of 0.25 ohm beside the capacitor takes the energy of the lead and keeps the capacitor under its 45 kV (55 kV without it). Assumed: 0.50 m of air for 100 kV, 1.2 MJ/m3 in the capacitor, 48 kA per vacuum switch for some minutes (no maker asked).
- Lead as in set E: 539 m, core 100 and sleeve 160 mm radius, 1.45 MJ. The resistor bridges the open switch: the lead is free of current but not isolated from the bars; the closed bypass keeps the voltage near zero.
- The bypass (four vacuum switches from the bars to the return) must close before the interrupters open: otherwise the ring sends 1.16 TJ into the room. The bars warm 8 K a minute, so the ring needs its own superconducting bypass for a jump; not designed.
- The resistor stands inside the room; none is needed on the roof. One drawing serves all four rooms if the lead comes through the roof in the jump drive hall too (the model brings it in from the side) and the bars leave at the far side. Nobody may be inside with current on; 0.5 mT at about 6 m.
- With 100 kV at most the ring fills in 120 s, not 60 s.
- Saddles SD1: level shoes on jacks. Seats square to the ring would push the saddles outward with 27 MN each, past the edge of the foot. Each of the four lower clamps sits in a shoe with a flat underside, a slide plate and six jacks (piston 420, stroke 300); the twelve jacks of a saddle are joined, so both clamps carry the same. Middle of the saddle at x 15.0 (was 14), boxes 9.6 m long with a step.
- Growth of the ring: up to 250 mm in radius at full charge (1,500 MPa, 165 GPa, all fibre round the ring). The jacks let the bottom down by 231 mm so that the middle stays; the shoes slide 96 and 152 mm; the wall arms have a sleeve and a jack for 231 mm. Not solved: the case of a segment must get 65 mm longer but its joints are 20 mm, and the arms of the cage are fixed to the clamps.

## Tanks: where the numbers come from
- **Taken from the model and the sheets:** places, outside radii, number and size of the legs, crosshead of the balls, posts OP1 and their places, inner shell of 40 mm in 2219 and vacuum space of 0.30 and 0.25 m, ends of the outlet and vent pipes.
- **Own calculation:** the outer jacket, 22 mm of 304L. It must stand the air of the hall against the vacuum. Hydrogen tanks get a ring 30 x 300 every 0.75 m outside (none at the height of a walkway), drums four rings 20 x 120, balls none. Factor at least 3 by first-order formulas; the ribs of the heads are drawn as a layer of the same weight. The filling of glass spheres is not counted on.
- **Assumed:** skirts, pads and blocks of glass fibre, girder ring, cradles, plates under the feet, 65 kg/m³ for the glass spheres, DN of the vents, two manways of 0.70 m in each drum.
- **Loads in `tanks_feet.csv`:** weight at 1 g without factors, shared equally by the feet; sideways push at 0.5 m/s².
- **Drums:** dished heads replace the flat ends of the model, which cannot hold 300 kPa. Outside length and radius stay.
- **Pipes:** `tanks_routes.csv` lists every run of `cad/routes` that cuts the steel of a tank. Rectangular ducts are tested as a round bar of their smaller side. Outlets, vents and gas lines of the drums end in their jackets, as they should. The forward cradle of a lower drum has an opening of 0.54 m for the outlet, the pads inside one of 0.48 m. Still a clash: the outlets of the upper drums OT-32-6 to -9 cut the forward saddle at z -24.2; at -24.45 they pass.

## Turbine generators
- **From the sets:** 5,500 kW, 6,875 kVA, 13.8 kV, 288 A, xd 0.15, places and the outline 6.8 x 2.2 x 2.6 m (electrical); cooler 148.5 kW (mechanical); steam as working fluid (`source/mach.py`).
- **Own first design:** 4 poles, 1,800 rpm, gear to 8,000 rpm, live steam 100 bar 540 degC, exhaust 3 bar, all inner parts. Fields, current, gear and steam speeds are checked by hand formulas. The guide vanes of the turbine are left out.
- **Open, steam against sodium:** set E takes 30 % efficiency and carries the heat away with sodium that gets 150 K warmer. Steam with 3 bar at the exhaust gives 22 %, 18.8 MW of heat from each set at 133 degC, and sodium is solid below 98 degC. Either the sets run on a hot gas, or this heat needs a loop of water or ammonia. No steam, exhaust or cooler pipe is in `cad/routes` yet.
- **Checked, gas instead of steam (`gas_cycle.py`):** a closed loop of helium and xenon with 1,100 K at the turbine and 480 K at the compressor gives about 14 %, not 30 %, and 33 MW of heat from each set. 30 % needs about 1,470 K at the turbine, or 1,230 K with the best machines one could hope for. The recuperator does not fit into the 6.8 x 2.2 x 2.6 m. First-order figures with assumed gas values. The solid stays a steam set until the lead decides.
- **Feet:** four pairs at -1.97, -0.36, 1.24 and 2.84 m along the shaft, over the beams DB4 of the drawings session in all four rooms; 78 to 87 kN on each beam.
- **Open, floor:** 26 kPa on the area of the frame; the plant load of the decks is 12 kPa. A short circuit pulls 66 kN up and down at the feet under gear and generator, more than the weight there: they need anchors.
- **Open, way in:** the doors are 1.10 m wide, the generator is 1.9 m wide and 18 t. It goes in before the walls, or the walls need an opening. The rotor can be drawn inside the room.
- **Coolers:** the generator cooler runs on oil, 8.6 L/s from GCO of set M, because no water may enter the sodium rooms; both flanges DN100 meet its pipes. Lubricating oil, about 94 kW for each set, still needs a cooler outside the room.

## Fuel cells
- **From the sets:** places and outline of the modules, 3,586 kW of heat (at 4,383 kW, the load with both sides lost; the panels of M-228 hold 4,400 of the 4,800 kW), 61.5 L/s, 70/55 degC, buffer 3.5 m3, 262 kg/h of hydrogen at 5 bar.
- **Own first design:** the inside of the modules (945 kg each), all pipes in the room, places of pumps, buffer and the two floor sleeves DN200. Branches and corners are drawn as square blocks. No supports, valves or insulation.
- **Final routes, round 3:** the vents come from set M (HYV-24) and end at the modules, so none are drawn here. Set M has moved the extract duct HXF-24-5; it clears module 9 now. Hydrogen and oxygen should come up through the floor straight under their trunks (sleeves in `fuel_cells_connections.csv`): as routed in set P, HG-24 and OG-24 rise inside module 9 and cross trunks of other services (`fuel_cells_routes.csv`).
- Each unit makes 2,360 kg/h of water at 4,800 kW, 2,160 at 4,400; it leaves at the corridor wall into PW-24 of set P.

## Chillers
- **From set M:** 1,550 and 1,000 kW, compressor power, flows, 38/45 degC, places, outline 5.0 x 2.1 x 2.2 and 4.4 x 1.8 x 2.2 m.
- **Assumed:** 3,800 and 3,300 W/m2K for the tubes of evaporator and condenser, a quarter of a kg of refrigerant per kW, all inner parts.
- **Result:** they fit the outline and the weight of set M (10.2 and 7.4 t working with water, feet 11 to 34 kN). Tubes are drawn out at the end away from the pipes: 3.6 m and 3.1 m are needed from the tube sheet with the cover off, every room has at least 3.77 m. Set M keeps 2.6 m free, which is enough only because the shells end 1.1 m inside the outline: keep the machine at the pipe end of its outline.
- **Open:** no water pipe in `cad/routes` reaches the flanges. The machines are 1.8 to 2.1 m wide and the doors 1.10 m.

## Helium machines
- **From set M:** number, cold (7.5 kW at 19 K; 5 and 12.5 kW at 87 K), 200 to 1,600 kPa, places, outlines.
- **Checked (`helium_cycle.py`):** with the flow of set M all in one pass, helium would enter the hydrogen coils at 11 K and the oxygen coils at 33 K. Hydrogen freezes at 13.8 K, oxygen at 54.4 K. The machines are therefore drawn with two cold turbines and a coil after each; helium enters at 14.6 K or more, and 65 K or more. The hydrogen machines then keep their 472 kW. The oxygen machines need 55 and 136 kW instead of 44 and 111. First order: ideal gas, turbines 75 %, no loss of pressure, no heat leak, so the true power is higher.
- **Follows from it:** four cold pipes leave each cold box, not two, and each tank hangs on one of the two circuits or on both. The coils in the tanks are not drawn.
- **Own first design:** all inner parts, three stages to take the oil out of the helium, 48 kW/K for a m3 of exchanger.
- **Open:** the inside of a cold box is lifted out upwards, 2.3 m (hydrogen) or 1.9 m (oxygen) over the top plate. Helium lines cross over HCB-23-S2, -P2 and both OCB (`helium_envelope.csv`); a piece of them must be removable. No route ends at the flanges yet.

## Pumps
- **From the sets:** flow, pressure, power, places and outlines (F, P); drive gas of the feed pumps, 4,000 kPa and 300 K (P).
- **Own first design:** end suction fire pumps at 1,775 rpm with the discharge upwards; hydrogen pump at 1,800 rpm with gear and gas turbine over its discharge pipe; oxygen pump upright and in line. Sizes from pump similarity (head number 0.48 to 0.50), masses from mean densities.
- **Smallest hydrogen tank (HT-32-3, -6):** the ship model keeps 0.7 of the space, so its pump is drawn at 0.7 of the size and gives 0.49 of the flow, 95 kg/s. The pipes of set P there are drawn for the big pump.
- **Pressure at the suction:** with an inducer the hydrogen pump needs 13.5 m (9 kPa), the oxygen pump 4.3 m (48 kPa) over the vapour pressure. A nearly empty tank of boiling liquid gives less than 1 kPa at the hydrogen pump, so the tanks must be held under gas pressure while they feed.
- **Clash:** FP-03-2 has 0.28 m before its suction flange. FC-03-1, FC-03-2 and JP-03-1 have to move 0.5 m to starboard; there is room.
- **Not drawn:** water mist pumps, jockey pumps, valves, and any suction or discharge pipe of the fire pumps (none in `cad/routes`).

## Not covered
Shaking and weight pulling unevenly on the tanks, shrinking of the inner tanks when they get cold, the door into HENRY III, ladders, instruments. For the machines: bolts, welds, cooling pipes, leads, the motor of each wheel, and how the spokes follow the rim when it grows at speed.
