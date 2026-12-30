# Machinery as solids

STEP files in millimetres, ship axes (x starboard, y bow, z up), one named and coloured body per part. Sizes come from `source/halls.py`; change them there and run the script again.

| Script | Writes | What |
|---|---|---|
| `jump_ring.py` | `step/jump_ring.step`, `jump_ring_mass.csv` | Ring of the jump drive, clamps, hoops, cage, saddles, wall arms, at its place in the ship |
| `flywheel.py` | `step/flywheel.step`, `flywheel_mass.csv` | One flywheel with bearings and frame FW1, and all sixteen in place. The csv is for one, at the origin, axis along x, inboard to -x |
| `kit.py` | | The tools: shapes, masses, STEP |

Run: `pip install cadquery-ocp`, then `python jump_ring.py`. Each script checks clearances, stops with an error code if one fails, and reads its STEP file back to compare the volume.

## Assumed
- Section of the coil: 2,475 t of carbon fibre (the least the field needs, S-141), a winding pack of 7,000 kg/m³ in the middle, a steel case of 40 mm, copper cooling bands. The maker of the coil has to confirm all of it.
- Plates of hoops (12 mm), cage (16 and 20 mm), magnet housings (25 mm), feet and wall plates (60 and 40 mm) are chosen so that the parts can be built. Their strength is not calculated.
- Flywheel: shaft 1,200 x 50, spokes of carbon fibre, four rims of equal mass.

## Not covered
Bolts, welds, cooling pipes, leads, the motor of each wheel, and how the spokes follow the rim when it grows at speed.
