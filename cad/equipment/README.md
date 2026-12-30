# Machinery as solids

STEP files in millimetres, ship axes (x starboard, y bow, z up), one named and coloured body per part. Sizes come from `source/halls.py`; change them there and run the script again.

| Script | Writes | What |
|---|---|---|
| `jump_ring.py` | `step/jump_ring.step`, `jump_ring_mass.csv` | Ring of the jump drive, clamps, hoops, cage, saddles, wall arms, at its place in the ship |
| `flywheel.py` | `step/flywheel.step`, `flywheel_mass.csv` | One flywheel with bearings and frame FW1, and all sixteen in place. The csv is for one, at the origin, axis along x, inboard to -x |
| `tanks.py` | `step/tank_*.step`, `tanks_mass.csv`, `tanks_feet.csv`, `tanks_connections.csv`, `tanks_envelope.csv`, `tanks_routes.csv` | Six hydrogen tanks, three oxygen balls, nine oxygen drums with legs, cradles and the rack OP1. The STEP files of the balls and drums hold one tank at the origin and all of them in place |
| `places.py` | `places.json` | Where the electrical set packs generators and fuel cell modules (40 s). Run it first when rooms or ratings change |
| `generators.py` | `step/turbine_generator.step`, `generators_{mass,place,feet,connections,envelope}.csv` | Steam turbine, gear, generator of 5,500 kW on a base frame, 34 t; one at the origin and SSTG-A1, B1, A2, B2 in place |
| `fuel_cells.py` | `step/fuel_cells_EPU-A.step`, `_EPU-B.step`, `fuel_cells_{mass,feet,connections,envelope,routes}.csv`, `fuel_cell_module_mass.csv` | 2 x 24 modules of 200 kW, headers, trunks, pumps FCP-24, buffer tanks, in place in 24ES07 and 24EP07 |
| `kit.py` | | The tools: shapes, masses, STEP |

Run: `pip install cadquery-ocp`, then `python jump_ring.py`. `NOSTEP=1 python tanks.py` checks without writing the big files. Each script checks clearances, stops with an error code if one fails, and reads its STEP file back to compare the volume.

## Assumed
- Section of the coil: 2,475 t of carbon fibre (the least the field needs, S-141), a winding pack of 7,000 kg/m³ in the middle, a steel case of 40 mm, copper cooling bands. The maker of the coil has to confirm all of it.
- Plates of hoops (12 mm), cage (16 and 20 mm), magnet housings (25 mm), feet and wall plates (60 and 40 mm) are chosen so that the parts can be built. Their strength is not calculated.
- Flywheel: shaft 1,200 x 50, spokes of carbon fibre, four rims of equal mass.

## Tanks: where the numbers come from
- **Taken from the model and the sheets:** places, outside radii, number and size of the legs, crosshead of the balls, posts OP1 and their places, inner shell of 40 mm in 2219 and vacuum space of 0.30 and 0.25 m, ends of the outlet and vent pipes.
- **Own calculation:** the outer jacket, 22 mm of 304L. It must stand the air of the hall against the vacuum. Hydrogen tanks get a ring 30 x 300 every 0.75 m outside (none at the height of a walkway), drums four rings 20 x 120, balls none. Factor at least 3 by first-order formulas; the ribs of the heads are drawn as a layer of the same weight. The filling of glass spheres is not counted on.
- **Assumed:** skirts, pads and blocks of glass fibre, girder ring, cradles, plates under the feet, 65 kg/m³ for the glass spheres, DN of the vents, two manways of 0.70 m in each drum.
- **Loads in `tanks_feet.csv`:** weight at 1 g without factors, shared equally by the feet; sideways push at 0.5 m/s².
- **Drums:** dished heads replace the flat ends of the model, which cannot hold 300 kPa. Outside length and radius stay.
- **Clash with pipes:** `tanks_routes.csv` lists every run of `cad/routes` that cuts the steel of a tank. Rectangular ducts are tested as a round bar of their smaller side.

## Turbine generators
- **From the sets:** 5,500 kW, 6,875 kVA, 13.8 kV, 288 A, xd 0.15, places and the outline 6.8 x 2.2 x 2.6 m (electrical); cooler 5.5 L/s, 38/45 degC (mechanical); steam as working fluid (`source/mach.py`).
- **Own first design:** 4 poles, 1,800 rpm, gear to 8,000 rpm, live steam 100 bar 540 degC, exhaust 3 bar, all inner parts. Fields, current, gear and steam speeds are checked by hand formulas. The guide vanes of the turbine are left out.
- **Open, steam against sodium:** set E takes 30 % efficiency and carries the heat away with sodium that gets 150 K warmer. Steam with 3 bar at the exhaust gives 22 %, 18.8 MW of heat from each set at 133 degC, and sodium is solid below 98 degC. Either the sets run on a hot gas, or this heat needs a loop of water or ammonia. No steam, exhaust or cooler pipe is in `cad/routes` yet.
- **Checked, gas instead of steam (`gas_cycle.py`):** a closed loop of helium and xenon with 1,100 K at the turbine and 480 K at the compressor gives about 14 %, not 30 %, and 33 MW of heat from each set. 30 % needs about 1,470 K at the turbine, or 1,230 K with the best machines one could hope for. The recuperator does not fit into the 6.8 x 2.2 x 2.6 m. First-order figures with assumed gas values. The solid stays a steam set until the lead decides.
- **Open, floor:** 26 kPa on the area of the frame; the plant load of the decks is 12 kPa. A short circuit pulls 66 kN up and down at the feet under gear and generator, more than the weight there: they need anchors.
- **Open, way in:** the doors are 1.10 m wide, the generator is 1.9 m wide and 18 t. It goes in before the walls, or the walls need an opening. The rotor can be drawn inside the room.
- **Oil cooler:** about 94 kW for each set, not in set M.

## Fuel cells
- **From the sets:** places and outline of the modules, 3,586 kW of heat (at 4,383 kW, the load with both sides lost; the panels of M-228 hold 4,400 of the 4,800 kW), 61.5 L/s, 70/55 degC, buffer 3.5 m3, 262 kg/h of hydrogen at 5 bar.
- **Own first design:** the inside of the modules (945 kg each), all pipes in the room, places of pumps, buffer and the two floor sleeves DN200. Branches and corners are drawn as square blocks. No supports, valves or insulation.
- **Clash:** in 24EP07 the extract duct HXF-24-5 comes down on module 9 and blocks every header to it (`fuel_cells_routes.csv`). In 24ES07 the same unit hangs beside the door and leaves room. With HXF-24-5 at the mirrored place both rooms work.
- **Open:** each unit makes 2,360 kg/h of water at 4,800 kW, 2,160 at 4,400, and has a vent of the hydrogen side. Neither has a line in the ship. Hydrogen and oxygen lines to the rooms are missing as well (open list of set E).

## Not covered
Shaking and weight pulling unevenly on the tanks, shrinking of the inner tanks when they get cold, the door into HENRY III, ladders, instruments. For the machines: bolts, welds, cooling pipes, leads, the motor of each wheel, and how the spokes follow the rim when it grows at speed.
