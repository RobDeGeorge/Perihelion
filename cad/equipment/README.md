# Machinery as solids

STEP files in millimetres, ship axes (x starboard, y bow, z up), one named and coloured body per part. Sizes come from `source/halls.py`; change them there and run the script again.

| Script | Writes | What |
|---|---|---|
| `jump_ring.py` | `step/jump_ring.step`, `jump_ring_mass.csv` | Ring of the jump drive, clamps, hoops, cage, saddles, wall arms, at its place in the ship |
| `flywheel.py` | `step/flywheel.step`, `flywheel_mass.csv` | One flywheel with bearings and frame FW1, and all sixteen in place. The csv is for one, at the origin, axis along x, inboard to -x |
| `tanks.py` | `step/tank_*.step`, `tanks_mass.csv`, `tanks_feet.csv`, `tanks_connections.csv`, `tanks_envelope.csv`, `tanks_routes.csv` | Six hydrogen tanks, three oxygen balls, nine oxygen drums with legs, cradles and the rack OP1. The STEP files of the balls and drums hold one tank at the origin and all of them in place |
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

## Not covered
Shaking and weight pulling unevenly on the tanks, shrinking of the inner tanks when they get cold, the door into HENRY III, ladders, instruments. For the machines: bolts, welds, cooling pipes, leads, the motor of each wheel, and how the spokes follow the rim when it grows at speed.
