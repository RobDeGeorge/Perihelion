# Machinery as solids

STEP files in millimetres, ship axes (x starboard, y bow, z up), one named and coloured body per part. Sizes come from `source/halls.py`; change them there and run the script again.

| Script | Writes | What |
|---|---|---|
| `jump_ring.py` | `step/jump_ring.step`, `jump_ring_mass.csv` | Ring of the jump drive, clamps, hoops, cage, saddles, wall arms, at its place in the ship |
| `jump_switch.py` | `step/jump_switch_{right,left}.step`, `jump_switch_{mass,connections,places}.csv` | Switch room of a jump lead with end of the lead, main contact, vacuum interrupters, bypass, capacitor, resistor; origin on the floor, front to -y. Places of the four rooms in the csv |
| `flywheel.py` | `step/flywheel.step`, `flywheel_mass.csv` | One flywheel with bearings and frame FW1, and all sixteen in place. The csv is for one, at the origin, axis along x, inboard to -x |
| `tanks.py` | `step/tank_*.step`, `tanks_mass.csv`, `tanks_feet.csv`, `tanks_connections.csv`, `tanks_envelope.csv`, `tanks_routes.csv` | Six hydrogen tanks, three oxygen balls, nine oxygen drums with legs, cradles and the rack OP1. The STEP files of the balls and drums hold one tank at the origin and all of them in place |
| `places.py` | `places.json` | Where the electrical set packs generators and fuel cell modules (40 s). Run it first when rooms or ratings change |
| `generators.py`, `gas_loop.py`, `gen_cell.py`, `gen_lift.py`, `gas_cycle.py` | `step/{turbine_generator,generator_cell,generator_lift}.step`, `generator_cell_{mass,place}.csv`, `generators_{mass,place,feet,connections,envelope}.csv` | Gas turbine for helium and xenon at 1,500 K, compressor, gear, generator of 5,500 kW, recuperator, cooler and ducts, 70 t, and the cell round it; one at the origin and SSTG-A1, B1, A2, B2 in the reactor hall |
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
- Section of the coil: 2,475 t of carbon fibre at 500 MPa. Decision of the owner: "Keep today's ring size"; the ring holds a part of the 2.32 TJ, the wheels feed the rest through it during the jump (cad/COORDINATION.md, Round 5). The section is, a winding pack of 7,000 kg/m³ in the middle, a steel case of 40 mm, copper cooling bands. The maker of the coil has to confirm all of it.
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
- Second coil, decision of the owner ("Add second winding"): 34.0 m to its middle, 0.28 TJ in both coils, currents 1 to 0.654 the other way. 1,897 t of fibre at 500 MPa, case 2.98 m across, 3.88 over the clamps, 6,400 t with links. The inner ring is pressed inwards, 130 MPa if its fibre bears it alone. 2.0 m stay to the side walls, 1.4 to the floor, 2.7 to the ceiling. Whole drive 17,100 t (10,900 before) and two cranes with about 450 t of girders each.
- Links: 24 struts between the coils, 10.6 MN in the most loaded, hinged on pins of 200 mm, two plates of 30 mm; lugs 288 MPa. 57 MN/mm against 2.4 that push the coils out of one plane, before the give of pins, lugs and clamps.
- Saddles SD1: they hold the outer coil, the links hold the ring. A saddle carries 79 MN. Each of the four lower clamps sits in a shoe with a flat underside, a slide plate and six jacks (piston 540, stroke 300, 48 MPa); the twelve jacks of a saddle are joined. Middle at x 18, foot 14 x 8.4 m, three boxes with a step. Arms to the walls at 12 m above and below the middle.
- Growth: up to 103 mm in radius for the outer coil, joints of its segments 30 mm open. The coils move up to 125 mm apart; the struts turn by 3.6 degrees. Not solved: the arms of the cage are fixed to the clamps.
- Open: the walkways have to be cut at the outer coil and led along the wall; leads and helium lines; hoists and trolleys of the cranes; how a segment of a coil is changed.

## Tanks: where the numbers come from
- **Taken from the model and the sheets:** places, outside radii, number and size of the legs, crosshead of the balls, posts OP1 and their places, inner shell of 40 mm in 2219 and vacuum space of 0.30 and 0.25 m, ends of the outlet and vent pipes.
- **Own calculation:** the outer jacket, 22 mm of 304L. It must stand the air of the hall against the vacuum. Hydrogen tanks get a ring 30 x 300 every 0.75 m outside (none at the height of a walkway), drums four rings 20 x 120, balls none. Factor at least 3 by first-order formulas; the ribs of the heads are drawn as a layer of the same weight. The filling of glass spheres is not counted on.
- **Assumed:** skirts, pads and blocks of glass fibre, girder ring, cradles, plates under the feet, 65 kg/m³ for the glass spheres, DN of the vents, two manways of 0.70 m in each drum.
- **Loads in `tanks_feet.csv`:** weight at 1 g without factors, shared equally by the feet; sideways push at 0.5 m/s².
- **Drums:** dished heads replace the flat ends of the model, which cannot hold 300 kPa. Outside length and radius stay.
- **Pipes:** `tanks_routes.csv` lists every run of `cad/routes` that cuts the steel of a tank. Rectangular ducts are tested as a round bar of their smaller side. Outlets, vents and gas lines of the drums end in their jackets, as they should. The forward cradle of a lower drum has an opening of 0.54 m for the outlet, the pads inside one of 0.48 m. The outlets of the upper drums pass under the forward saddle at z -24.45.

## Turbine generators
Hot gas instead of steam, 1,500 K at the turbine, and beside the reactor instead of on deck 6: decisions of the owner of the ship. The steam set and the places on deck 6 are in the history of `generators.py`.
- **Cycle (`gas_cycle.py`):** closed loop of helium and xenon, 40 g/mol, 109 kg/s. 480 K and 2 MPa into the compressor, 663 K out, 1,157 K behind the recuperator, 1,500 K into the turbine, 1,205 K out, 700 K into the cooler. 2 % of the gas cools the turbine. Efficiency 29 %: 19.0 MW of heat in, 12.4 MW into the sodium for each set.
- **Fits:** gear and pipes as below; three sets give off 37.3 MW, which needs the taller, white radiator (see Sodium).
- **From the sets:** 5,500 kW, 6,875 kVA, 13.8 kV, 288 A, xd 0.15, rooms (electrical); cooler 148.5 kW, sodium loop, radiator (mechanical).
- **Own first design (`gas_loop.py`):** one radial compressor wheel, four turbine stages with blades of SiC fibre composite, 10,000 rpm, gear to 1,800 rpm, 4 poles, recuperator and sodium cooler in one vessel of 2.45 m, ducts insulated inside. Efficiencies, pressure losses, gas values and strengths are assumed; stresses, flow and heat transfer are hand formulas. Magnetic bearings are drawn as rings; no valves, filling system or controls.
- **Place:** floor of the reactor hall, z -32, one set in its own cell on each side of the reactor: SSTG-A1 starboard, A2 bow, B1 port, B2 stern. The shaft runs 21.0 m from the middle of the core. Checked against every surface of the hall in the model of the game: 1.09 m or more round the cells, 2.15 m between cell and step of the reactor (crossed by the two hot ducts), nothing of the hall moves but the floor hatch at x 0, y -324.
- **Hot ducts:** each steps 1.20 m aside, more than its bore, so that nothing shines straight out of the reactor. A second wall outside the cell leads a leak back into it. They end 0.2 to 0.3 m in front of the ring on the base of the reactor.
- **Cell (`gen_cell.py`, `step/generator_cell.step`, `generator_cell_place.csv`):** 14.6 x 6.15 m outside, 3.80 m high inside, 318 m3, 53 t with hood. Steel panels between posts 150 x 150 x 12.5, roof beams HEB 260, roof panels to lift off, two doors of 1.10 m with a sill, longest walk 11 m. Own first design. Lining of the floor, tray and gas-tight seals of the openings are not drawn. The rotor cannot be drawn inside: the generator (18.2 t) is lifted out through the roof first.
- **Broken hot duct:** about 700 kg/s out of each end at first, about 280 kg in the loop. 40 light flaps in every second bay of the roof (39 m2, 7 kg/m2) open under a closed hood over the whole roof, 1.9 m high inside, and fall shut again. A plate, 40 % open, spreads the gas; 85 mm of wire mesh (0.5 mm wire, 33 kg/m2) on top cool it and let it out upwards (study of set M). Mesh and plate lose as much pressure as an opening of 21 m2. Peak in the cell, calculated against time: 25 kPa from one end, 42 kPa from both. The blow is sudden: posts and roof beams swing at 21 and 18 Hz and bend 1.7 to 1.8 times as far as at rest, up to 461 MPa. So posts, beams and frames of the hood are S690QL. **Open:** 4.9 MN of lift for the anchors in the floor, set S; whether the gas spreads evenly over the mesh and how hot it leaves, a maker; panels between the posts under the blow; gas on the side of the reactor, which is not counted.
- **Argon:** latched, the seams of the flaps lose about 40 m3/h at 20 Pa if the seal leaves 0.02 mm; after a burst, shut by their weight alone, about 400 m3/h with 0.2 mm (both gaps assumed). More than 69 Pa lifts a flap without its latch. Argon is heavier than air, so at rest it stays in the cell.
- **Cooler core (`step/cooler_detail.step`):** gas between folded fins of 3.5 mm, sodium between ribs of 1.7 mm, sheets of 0.4 mm. Eight passes of sodium, 1.8 m/s, about 290 kPa for the pumps of set M. 598 kW/K against 345 needed. The chambers where the sodium turns are not drawn.
- **Open, source of the heat:** each set needs 19 MW. The heat exchanger behind the base of the reactor is not designed. With 1,400 K the loop would give 26 % and three sets 44 MW, more than the radiator takes.
- **Open, material:** the recuperator meets gas of 1,195 K and 2 MPa pressure difference, close to the limit of nickel alloys. Turning blades of SiC composite at 1,500 K are not proven for years of service.
- **Floor:** 70 t for a set and 53 t for its cell: 20 kPa on the area under the set, 13 on the area of the cell; set S takes 25 kPa for machines in this hall. A short circuit pulls 66 kN up and down at the feet under gear and generator: they need anchors.
- **Heat:** 46 kW from each set into its cell through the insulation, besides gear and generator, and 52 kW from the ducts outside into the hall.
- **Sodium:** 52 L/s a set, 442 to 662 K, up to 15 bar, on the side away from the reactor; set M takes it up to the flat radiator. The hotter sodium needs less radiator; the cooler has a core of 1.9 m3 for it, in which the sodium must cross the gas in eight passes. The radiator becomes 54 m high and white for it, decision of the owner.
- **Openings in the cell wall:** sodium, argon DN400, oil DN125, oil DN65 of the two fan coils, 13.8 kV cables with the neutral. The oil pipes and cables from the set to the wall are in `step/generator_cell.step`, without insulation and holders; those over the generator come off before a lift.
- **Coolers:** no water may enter the cells. Two oil loops for each set by set M: DN125, 243 kW, for generator and lubricating oil; DN65 for two fan coils over the way behind the generator, 60 kW, one runs.
- **Way in and out (`gen_lift.py`, `step/generator_lift.step`):** the crane of the hall reaches only SSTG-A2. One lifting frame of 30 t, bolted together where it is needed, serves A1, B1 and B2 (drawn at all three). It runs along the cell on a rail on brackets at the cell wall and on a rail on the floor; girders up to 9.1 m, hoist above. Heaviest parts: vessel with recuperator and cooler in one piece 27.6 t, generator with exciter 18.2 t, section of the hood 2.2 t; set down between the cell and the posts of the stairs, sections of the hood turned by 90 degrees; the first and the last one are slid into the place of their neighbour before, because of the posts of the stairs. For A2 the hall crane lifts beside the gallery bridge, 2.9 m from the middle of the generator to its edge. Checked against the hall with the parts on their way. Open: how the frame itself is put up without a crane; 103 kPa under the plate of the outer rail with full load, set S; inner rail sideways while roof beams are out. The rotor is drawn after the generator has been lifted out.

## Fuel cells
- **From the sets:** places and outline of the modules, 3,586 kW of heat (at 4,383 kW, the load with both sides lost; the panels of M-228 hold 4,400 of the 4,800 kW), 61.5 L/s, 70/55 degC, buffer 3.5 m3, 262 kg/h of hydrogen at 5 bar.
- **Own first design:** the inside of the modules (945 kg each), all pipes in the room, places of pumps, buffer and the two floor sleeves DN200. Branches and corners are drawn as square blocks. No supports, valves or insulation.
- **Final routes, round 3:** the vents come from set M (HYV-24) and end at the modules, so none are drawn here. Set M has moved the extract duct HXF-24-5; it clears module 9 now. Hydrogen and oxygen (HG-24, OG-24 of set P) come up through the floor straight under their trunks and touch nothing else.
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

## Second coil round the jump ring: study before the decision, at 34.5 m
`ring_options.py` calculates it and writes `ring_options.png`. Round coils on their middle line, steel of the ship not counted. The masses of case, copper and clamps are scaled from today's ring. The maker of the coil has to confirm everything.

| | energy in the ring | winding in a quench | 0.5 mT, axis / sideways | refuges inside, of 141 | extra coil |
|---|---|---|---|---|---|
| ring alone | 0.61 TJ | 366 kJ/kg, burns | 446 / 356 m | 113 | none |
| ring alone, fallback | 0.17 TJ | 102 kJ/kg, about 80 °C | 360 / 288 m | 105 | none |
| two coils | 0.28 TJ | 94 kJ/kg | 128 / 111 m | 37 | 6,200 t, 3.0 m thick |
| two coils, less energy: lighter, for the maker to say if the jump works with it | 0.17 TJ | 57 kJ/kg | 121 / 106 m | 35 | 5,000 t, 2.5 m thick |

- **Cranes:** one on each side of the ring, about 440 t of girders each. Each hook stays 5.4 m from the plane of the ring, so it reaches hoops, magnets and cabinets on its side, but no coil, link or saddle. A segment of a coil first has to be moved about 6 m along the ship on a carriage. The top segments cannot be lifted by today's crane either: it clears the clamps by 0.14 m. They need the ring turned in its shoes or hoists in the ceiling. Not designed. A ring crane under the ceiling does not fit: 2.2 m are left there.
- **Walkways:** the coil cuts both at x 32.6 to 36.4. About 1.5 m stay along the wall (1.8 with 0.17 TJ), less a guard. The refuges at y -211 and -232 on this level and the two on the floor keep their doors free. The new way is only a few metres longer.
- **Links:** 24 struts of 2.0 m, set along the ring, hinged on pins, 3.2 m wide along the ship, two plates of 30 mm. Together about 160 MN/mm against 2.0 that push the coils out of line, before the give of pins and brackets. They turn on their pins when the coils move apart by up to 121 mm, and carry the weight of the inner ring to the outer coil.
- **Supports:** the outer coil stands on the saddles: about 16,100 t, 79 MN each, was about 48. Twenty jacks a saddle would do. Wall arms made anew.
- With a ratio of 0.635 between the currents the far field nearly cancels. At 0.5 the line of 0.5 mT is at about 240 m again, so both coils have to be in series.
