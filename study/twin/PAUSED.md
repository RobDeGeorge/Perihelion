# Twin ships: paused on 31 December 2026
Rob: "lets finish perhelion first then we will figure out the sister ship cable portion". Nothing of this goes into Perihelion until then.

Where it stands (all first estimates):
- Chosen by Rob: twin ships for gravity, bridge between them. The look of the bridge is not chosen.
- One turn a minute at 1.8 km, start and stop at 3.6 km or farther. Side weights 19,000 t each, 2.7 km out (`margin.py`).
- 18 cables: x +-52 at y 330, 215, -290, -410; x +-30 at y 90, -21.4, -150; nacelles x +-166 at y -130, -370. All clear in the model (`clear.py`, run at y -30).
- Spine core 40 mm instead of 25 mm, about 7,000 t more a ship. Needed only for the cables.
- Bridge at x 0, y -21.4, free zone x -10 to 10, y -31.4 to -11.4. The CAD session recommends a folded fabric tube that hangs from the hub, 1,700 t a half: `cad/equipment/README.md`, last section, and `bridge_options.py`, commit bd729e8 on claude/lucid-bardeen-x7mk3j. It fits at y -21.4: opening 10.8 m, frame 14 x 14 m, steel ring every 6 m, 143 folds a half. Rigid 24 m lengths do not stow.
- Flywheels at rest at full spin, charged at 3.6 km. Heavy coil repairs only at 3.6 km. Before a jump the bridge needs about 2 h.
- Not solved: sideways pull of the side weights on the hull, broken cable, weightless hours for water, drains and fuel, swinging while the bridge is hauled, letting go of the bridge with people inside.
- Changed on Perihelion since: the nacelle drives are the main drive (200 MN each, about 0.5 m/s2); the five hydrogen and oxygen engines give only about 0.01 m/s2. The study starts the spin with the five engines at 0.5 m/s2. When it is picked up again, the start of the spin, its fuel and its time have to be worked out anew.
