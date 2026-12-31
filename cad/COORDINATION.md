# Coordination of services above the ceilings

Issue of 30 December. The first clash check over all sets (`python clash.py`) found 24,741 overlaps. Most had one cause: the design basis gave ducts, pipes and cables the same strip, 3.42 to 3.66, on their way into rooms, and return air could only leave the corridor through the pipe and cable lanes. These rules replace that. Numbers are in `basis.py` (LAYER, SHOE, SLOT). Heights are above the finished floor of the deck.

## Heights in a corridor, from the top

| Layer | Height | What |
|---|---|---|
| Steel | 3.70 up | Deck beams |
| Top | 3.60 to 3.695 | Pipes, sprinkler branches, conduit and cables that cross the corridor or enter a room. Largest outside size with insulation 95 mm |
| Supply main | 3.28 to 3.58 | Middle of the corridor, at most 1.30 wide; at most 0.90 where a return branch leaves |
| Duct branches | 3.38 to 3.58 | Supply, return and exhaust into the rooms, over the lanes |
| Return main | 3.06 to 3.26 | Under the supply main, at most 1.30 wide |
| Second conduit row | 3.17, inside the power lane | Steel conduits under the ladders, where the top layer is taken |
| Pipe, power and data lanes | 2.86 to 3.34 | As in LANES |
| Lights | 2.60 to 2.80 | As in LANES |

## Rules

1. **Into a room**: a pipe or cable rises inside its own lane to the top layer, crosses over all ducts and goes through the wall in its slot. Nothing crosses a lane at the height of the lane.
   The wet lane is shared: chilled and heating water at 3.08 to 3.34 between u -1.28 and -0.90; plumbing and fire at 2.86 to 3.06. The strip u -0.88 to -0.70 stays free of mains over the whole length, for the uprights of plumbing and fire. Uprights stand beside the branch ducts (more than 0.65 from the middle of the door); the pipe then runs along the corridor in the top layer to its slot.
2. **Return branch**: leaves the return main upwards in the shoe (0.47 to 0.65 from the centre line), beside the supply main, and goes over the lane in the duct layer.
   Exhaust mains share the return layer (3.06 to 3.26, u -0.65 to 0.65 for both together, 50 mm between them) and leave upwards in the same way.
3. **Slots**: every service goes through the corridor wall at its own distance from the middle of the door (SLOT). If the wall is too short on one side, mirror all slots of that room.
4. **In a room**: the ceiling tiles end at 3.42, so ducts are at most 150 mm high, 3.43 to 3.58 (3.43 to 3.52 where they cross under a deep beam). Larger ducts end at the wall or split. Pipes stay in the top layer. Under deep beams (DB5, underside 3.53) and girders pipes run between the beams; where they must cross one, they go through a hole in its web, up to 110 mm, at least 0.50 m from the end of the beam and 0.30 m from the next hole (under a tank room only in the middle half of the beam), or down to 3.42 to 3.52 for that crossing only, clear of ducts.
   Ducts that cross under a deep beam stay below 3.52 at the beam.
   Deep beams are DB5 and DB6, the same depth. They stand 1.60 m apart, or 0.80 m over the longest spans: read them from `framing.frame(z)['beams']`. No room has a pillar. A ring girder runs along the hull at 3.42 to 3.70 inside the hull zone, so nothing passes up or down there between deck and frame.
5. **Where corridors cross**: ducts go straight on at their own height and join only their own system. Power cables rise to the top layer. All pipes cross at 2.80 to 3.04: runs along the ship in the upper half (2.92 to 3.04), runs across the ship in the lower half (2.80 to 2.91). This holds for plumbing and fire too: they keep their place in the lane sideways, but inside the square of a crossing runs along the ship are at 2.92 to 3.04 and runs across the ship at 2.80 to 2.91. Drains are the one exception: they keep their fall, and the other pipes give way to them. Data ladders cannot rise, because the power lane is over them: they cross in the same two halves, middle at 2.975 along the ship and 2.845 across it. Chilled and heating water shift sideways under the return main (u -0.62 to 0.62) for the crossing and come back into their lane after it; they keep to the same halves. No light stands in that square. A pipe over 110 mm with insulation does not fit a half and needs a drawn detail: there the return main of the other corridor steps, or the pipe splits into two.
6. **Too large for the layer**: a pipe over 95 mm with insulation that must enter a room (plant rooms, riser rooms) gets its own drawn route, and no other service uses that stretch.
7. **Distance**: 25 mm between insulated surfaces, 300 mm between power and data that run side by side, 150 mm where they cross at a right angle unless one is in metal conduit.

8. **Power along a corridor**: plug-in busway A and B carry the load; ladders carry only what busway cannot. A tap-off feeds a local board for a group of rooms, and final circuits go only from there to those rooms, across the corridor or through the ceiling of the group. No ladder over 75 % full.
9. **Busway at a crossing**: it is too high for the top layer. The supply main of the other corridor steps down to 3.28 to 3.50 over 1.50 m, and the busway passes over it at 3.55 to 3.69. Busway A and B side by side, 300 between them.
10. **At the wall**: rule 7 does not hold within 1.0 m of the point where cables enter a room, if power is in metal conduit there.

## Passed when

`python clash.py` shows no overlap over 10 mm between two trades, or each one left is listed with its reason. Every set checks its own routes against the current routes of the others.

## Round 2: halls V08 to V13
The ship model is now frozen at commit 6e10656. Rooms, corridors and stairs did not change (`deck_plan.json` is the same); new are the halls V08 to V13 and doors in every hall opening. Sizes: `source/halls.py` (PROP, OXY, SHIELD, CIST, the door list, the refuges), `space_plan.json`, README "Halls". Steel and weights: S-132, S-133.

| Hall | What | Condition everyone designs for |
|---|---|---|
| V10, V11 propellant halls | 3 tanks of liquid hydrogen each at 20 K, 72 m high; in all 8,240 t at 95 % full, one tank empty and open to visitors | Hydrogen is lighter than air: leaks gather under the roof at z +36. Tanks and lines have a vacuum jacket; nothing colder than 90 K is bare, or air turns liquid on it. Normal air for people. Alarm at 10 % of the lower limit (0.4 % by volume), all not explosion-proof power off at 25 % (1.0 %). Class I, Division 2, Group B in the whole hall, Division 1 within 1.5 m of flanges, valves and vents and in the top 3 m. No ignition source, bonded and earthed. |
| V12, V13 oxygen rooms | 23,708 t of liquid oxygen (95 % full) at 90 K in 3 balls and 9 drums | Oxygen is heavier than air when cold: gathers at the floor. Alarm at 23.5 % and at 19.5 %. No oil, no asphalt, no plain sprinkler on a spill of liquid. Hydrogen and oxygen air systems, drains and pipe ways never meet. |
| V08 shield tank | 167,170 t of water, dry glass tunnel and dome | Tunnel and dome are one way in and out with a refuge at the end; flood alarm and closed door at a leak. |
| V09 cistern | Empty, takes the coolant of the reactor in an emergency, 115,200 m3 | Empty and dry in service; entry only with a permit. What the coolant is, and how much, is an open point: do not invent it, state what the hall can take. |

Who owns what:
- **S** done. **A** hall sheets, doors, ways out, refuges, zones on plan, places for the equipment of the others.
- **M** boil-off (heat into each tank with vacuum jacket, kg/day), what happens to it (used by the fuel cells, made liquid again, or vented), air, exhaust at the roof for hydrogen and at the floor for oxygen, cooling, smoke. **M gives the boil-off number; P, F, E and C use it.**
- **P** process pipes on diagram and plan: fill, feed to the engines, vent and relief overboard, purge; water of the shield tank (treatment, make-up, drain); sumps and drain pump of the cistern.
- **F** detection, what puts out or cools what, and why; hydrogen fire is let burn until the feed is shut. Water on tanks only if it helps.
- **E** classified areas on plan, light, power, earthing, loads. **T** phones, voice alarm, cameras fit for the area. **C** gas alarms, trips, valve logic, point lists.

Loads go to `loads_<letter>.csv` before E draws. All sheets state what is assumed. Codes to look at, always "to be checked against the code": NFPA 2, NFPA 55, NFPA 70 article 500, NFPA 13, NFPA 72, CGA G-4.4, ASME B31.12.

**Order**: wave 1 is A, M, P, F at the same time (A last run waits for the routes); wave 2 is E, T, C; G last. Title block captions are larger now (`sheet.py`), so every set is drawn again in full.

Boil-off, from M (`schedules/mech_boiloff.csv`): 4,108 kg hydrogen and 5,093 kg oxygen a day without cooling, 21.2 and 12.6 kW of heat. Way chosen for the drawings: helium cooling machines keep the tanks from boiling, compressors outside the halls; with the cooling off a closed tank holds at least 22 days, so no standby and no emergency power. Vent overboard only for relief and purge. The aft radiators lack about 900 kW for it (1,480 needed, 584 spare): open point for the owner, more panels or a second cold screen.

The modelling session builds the steel of S-132 and S-133 into the model now, and after that a jump drive hall, about |x| 40, y -274 to -186, one half above (z 4 to 40) and one below (z -36 to -4) the main decks. That is round 3: keep new routes out of it; the aft riser shaft (x -8.5 to -4, y -276 to -269) stays.
Outline fixed: one hall x -38 to 38, y -262 to -190, z -36 to 40; the main corridor goes through it in a tube |x| 2.7, z -1.6 to 4.4. For round 3: E and T move cable 13.8 kV B (x -4.6, z 2.0) and fibre BB-S-B (x -5.2, z 2.3) under the corridor floor inside the tube, z about -1.0, x -1.5. Machine about 12,000 t. Ready 0.6 MW, charging 950 MW for 40 min from the reactor turbines (not from the ship's generators), 48 MW of heat while charging, 60 kW to the air when ready. For the owner: 2.3 TJ beside the hydrogen halls, and the only corridor to the stern goes through the ring.
As built by the modelling session (halls.JUMP in source/halls.py, comes with its next push): tube walls 0.6 m, legs 0.9 m at y -250 and -202, x +-2.25; saddle feet 12.4 x 8.8 m; doors in the corridor at y -259.7 and -191.6; refuges in the side walls at (38, -205) and (-38, -247), z 0 and -36: keep x 38 to 40.3 free there; 16 energy cells at x +-6.5, 12.5, 18.5, 24.5, y -256.5 and -251; coolant tanks at y -193.6; cab x -7 to 7, y -261.7 to -254, z 4.6 to 8.9; crane at z 35.
Correction: the two refuges on the floor (z -36) are at (38, -243) and (-38, -210); those on the gallery stay.
Final: refuges on the gallery (38, -205) and (-38, -232), on the floor (38, -243) and (-38, -210); source/halls.py holds the final values.
Round 3 for F: route the fire mains of the engine halls and engine plants (F-205 says they are not routed).
Starboard refuge on the gallery is now (38, -217). Take all four from source/halls.py, not from here.
Pushed at 18:13 (93c414b). Rob has agreed (told by the modelling session) to move the energy store out of the jump hall into two new halls in the noses of the nacelles, starboard about x 150 to 182, y -150 to -100, z -36 to -8, port mirrored, 8 flywheels each. Leads proposed by us: aft pylon, heat exchanger hall, inside the wall y -304 to -300 to |x| 25, forward between the oxygen rooms (z -4 to 8), aft wall of the jump hall at (+-25, -262, 2). Not final.
Second outline (values from source/halls.py once pushed): x 152 to 180, y -150 to -100, z -36 to -8; 8 wheels of 300 t a side; store empties in 60 s, 19 GW a side, 100 kV, 190 kA; one coaxial superconducting lead a side, 0.60 m round, z 3.6 between the oxygen rooms, switch chamber at each end.
Round 3, left over from round 2: P draws the fuel line from the tanks to the fuel cells (or a gas store beside them) and moves the motors LP-32 1.5 m off the flanges or takes purged ones; F sets a 24 V supply for the oxygen detectors at the forward wall of the reactor hall and routes the 12 sensors of the exhaust units; M and E agree on CHW-24 and ladder CL-24-Aa (lift both 15 mm); A gives lockers for telephones and a rack for radios at the doors of the propellant halls; S checks the longer R124, the holes for stairs P and the shield tank with water to 55.5.

# ROUND 3: jump drive hall (V14), energy stores (V15 starboard, V16 port). This part replaces the round 3 notes above where they differ
The working tree now holds the ship model of f75c945. Take every size from source/halls.py (JUMP, ENERGY, SHIELD, REFUGES, WAYS) and source/build_jump_drive.py, build_nacelle.py, leads.py, never from this text. source/ and bevy_demo/ are read only for us. Refuges: only the numbers in A_refuges.csv plus the new ones; A writes the list first.
Basis, all of it assumed until the owner says otherwise:
- Ring and hoops 9,600 t in the jump hall. 8 flywheels of 300 t and 145 GJ a side, 2.3 TJ in all, empty in 60 s: 19 GW a side at 100 kV and 190 kA.
- Leads: we ask for one coaxial superconducting lead a side; the model shows two leads in a duct. Closed steel duct with nitrogen between the oxygen rooms.
- Charging: 950 MW for 40 min from the reactor turbines with the main engines off, never from the ship's generators. Heat then 48 MW, to the coolant of the heat exchanger halls. How often a jump may follow the last one is not known.
- Ready: 0.6 MW from the reactor turbines over a transformer of its own (jump hall 300 kW, each energy hall 150 kW). To the air: jump hall 60 kW, each energy hall 30 kW.
- Emergency lights, fire alarm, voice, smoke fans stay on the ship's own net: few kW, the generators have 16 kW a unit left. Name the kW you need before you add it.
- While it charges or holds charge: nobody in the three halls and in the corridor between the two gates; sign, light, count of people, interlock by hard wire. Limit of the field for people 0.5 mT.
- Energy halls: nobody in while charged; blow-out panels outboard; a burst wheel is 145 GJ.
Tags: jump hall JMP, energy halls ENS and ENP. Sheet numbers follow the last hall sheets of each set.
Leftovers of round 2: see the lists above (fuel line to the fuel cells, LP-32, 24 V supply, sensor cables, CHW-24, fire mains of the engine halls, lockers and radios).
Order: A refuges, ways and plans; then M, P, F with routes; then E, T with routes (13.8 kV B and fibre BB-S-B go under the corridor floor in the tube); then C; last run of A; S by the lead (S-141 jump hall, S-142 energy halls).

# ROUND 4: the four turbine generators move from deck 6 to the reactor hall
Decided by the owner on 31 December: hot gas (helium and xenon) instead of steam; the sets stand beside the reactor, only 13.8 kV cables go up; the reactor gives the gas 1,500 K at the turbine. This part goes before rounds 1 to 3 where they differ.
- **Machine** (solids of the 3D CAD set, cad/equipment, generators_*.csv): 5,500 kW each, efficiency 29 %, 19.0 MW of heat in and 12.4 MW out into sodium for each set, 37.3 MW for three. Loop 109 kg/s, 2 to 4 MPa. 12.7 x 4.0 x 2.9 m, 64 t. 37 kW of heat to the air of its cell through the insulation, besides generator and gear.
- **Place**: floor -32 of the reactor hall, A1 and A2 starboard, B1 and B2 port, each in a closed gas-tight steel cell. The places come from the 3D CAD set; nobody draws before they are fixed and written here.
- **Cells**: sodium and argon rules of F-228 and M-246 stay (no water in or over a cell, tray, argon, overpressure outlet, interlock IL-NA). The outlet cannot blow into the hall while people are in it.
- **Hot gas ducts**: from the reactor to the cell, 1,500 K out and 1,157 K back, insulated inside, second wall, at least one bend. A burst duct at 4 MPa counts for the outlet of the cell.
- **Sodium**: to the heat exchanger halls next door through the double wall, proposed. NAL up to the flat radiator goes. How the heat gets from those halls to space is the first thing M checks; until it does, 38.5 MW of radiator is not proven.
- **Deck 6**: 06RP04, 06RP07, 06RS04, 06RS07 and the argon stores 06RP06, 06RS06 become free. Hull sleeves NAL and OPV, DB4 beams, panels WP-06, hull hatches, doors GD1 there go.
- **E**: main switchgear MSG stays on deck 6 unless E finds a better place; new 13.8 kV cables by two separate ways, A and B.

**Places, fixed 31 December** by the 3D CAD set (commit 7aefb49; cad/equipment/generator_cell_place.csv, generators_connections.csv, generators_feet.csv on its branch claude/lucid-bardeen-x7mk3j). They replace the first cells of the lead. One set on each side of the reactor, middle of the core (0, -344), floor z -32.00: SSTG-A1 starboard, A2 bow, B1 port, B2 stern.
- Cell A1, outside: x 18.15 to 24.30, y -351.30 to -336.70; the others are the same turned round the core: A2 x -7.30 to 7.30, y -325.85 to -319.70; B1 x -24.30 to -18.15, y -351.30 to -336.70; B2 x -7.30 to 7.30, y -368.30 to -362.15. 3.80 m high inside, top of the roof -27.90, 318 m3, 38 t with its hood. 1.09 m to the bases of the big turbines. Two doors 1.10 x 2.10 with a sill of 0.10 on the side away from the reactor, longest walk 11.2 m.
- Roof in panels that lift off: the way out for every part. The hall crane reaches only A2 (its middle travels from y -329.25 to -307.75 only). A1, B1 and B2 need a lifting frame of their own, 20 t at least, that sets the parts down on the side away from the reactor. The floor hatch at (0, -324) moves to (-11, -321).
- Set 70 t, 20 kPa under it, 12 kPa over the area of the cell. Heat: 46 kW a set into the cell besides gear and generator, 52 kW from the hot ducts into the hall.
- Burst hot duct: about 280 kg of gas and 90 MJ, 700 kg/s out of each open end at first; the cell stands 46 kPa. The gas goes through 23 m2 of flaps in the roof into the hall: hall pressure +0.15 kPa, +0.3 K, 0.05 % of its air. But the bridges to the reactor on deck 23 (z 0) pass right over the cells: first estimate there is a gust of about 12 m/s and 50 K for a second. So: a hood over the panels that turns the gas away from bridges, doors and refuges, and nobody beside a cell while its set runs without a permit. M checks the figures, C and E the lock.
- To check by A: pull space of the big turbines, fronts of the refuges, walks of 60 m, reach of the crane hook. By M: way of the heat to space.
**Heat to space, study of set M, 31 December (first order; recalculated by the lead with the same outcome).** The heat exchanger halls have no radiating surface behind them: not used. The flat radiator (15 panels, 42 m high, 11,655 m2 both faces) is too small for 37.3 MW as modelled. It works with sodium 52 L/s a set at 442 to 662 K, a white coating that takes in 20 % of the sun, and 54 m of height instead of 42 (about 10 % to spare in full sun). Height and colour: decided by the owner on 31 December, "Taller and white".
- Way of the sodium, four separate loops, A1 and A2 starboard, B1 and B2 port: from the cell overhead to the double wall, aft in it, up behind the shield tank at y -386, x 35.5 and -35.5, outside the housing to the radiator. DN200, jacket 600, 191 to 249 m one way, valves at the cell and at the roof, up to 15 bar at the cell.
- Oil, one loop a set, 303 kW, DN125: coolers in the cold bays of the heat exchanger halls. No water in a cell.
- Burst, as the 3D CAD set built it (commits 74467c8 and edf864f): 24 light flaps in the roof, 23 m2, 7 kg/m2, start at 5 kPa; peak 27 kPa from one end of a broken duct, 46 kPa from both; cell made for 46 kPa; the flaps fall shut, how tight for argon is open. Hood 4.8 x 6.2 m, open at its two ends (z -27.94 to -25.84; A1 and B1 to bow and stern, A2 and B2 to port and starboard). Cell with hood 38 t, 12 kPa on its area; 2.8 MN of pull on the anchors along the walls at the peak: S checks. Openings for sodium, argon DN400, oil DN125 and cables: generator_cell_place.csv. Distance of people from the open ends: open. Nobody on the bridge over a running set or beside its cell without a permit. Argon outlet DN400 of its own. The cistern is not used for it. It is dry in service.
- Oxygen lines LO-31-S and LO-31-P at x +-21.75, z -34, run under cells A1 and B1: P moves them.

**Space in the hall, study of set A, 31 December.** Longest walk on floor -32 to a refuge 44.0 m, whole hall 50.5 m: as before the cells. No refuge and no hall door is blocked; cell doors open freely. The strip between the reactor step and the cells is closed by the hot ducts (about 24 m2). The way round the reactor runs through four gaps of 1.10 m between cells A1, B1 and the bases of the big turbines.
- If the bridges over three running sets were shut, the walk from the ring round the reactor would be 71 m, and with four there is no way out. So the bridges must stay open: they get a closed floor and closed sides against the gas, set M checks it. This replaces the rule "nobody on the bridge".
- If the gaps at A1 or B1 are shut, the side of the hall behind that cell has only R29 or R30 (8 places each). So the hood must not blow over the gaps; direction to be settled by the 3D CAD set and M.
- The 16.8 x 8.4 m between the big turbines on each side is lost as space to set parts down. Big turbines 3 and 4 were out of the crane's reach before.

**Floor under the cells, S, 31 December (hand calculation; to go on S-133 with its own table).** Set 70 t and cell 38 t: 11.8 kPa over the cell, 20 kPa under the set; the floor and the columns CC4 are sized for 25 kPa, so they carry it (32 % of a column).
- Burst: 46 kPa push up on the roof and down on the floor of the cell at the same time, so the columns see no pull. The 2.8 MN go from the walls into the floor beams: 67 kN/m along 41.5 m of wall. Bolts M24, 8.8, every 0.60 m, 69 a cell: 41 kN each, 81 with a factor of 2 for the sudden load, limit 203.
- The floor beams under a cell have to take 69 kPa for that moment. Between the columns, 10 m: HEB 700 in S355 every 2.50 m, 294 MPa of 355 without a factor for the sudden load. With a factor of 1.5: 440 MPa, so S690 or HEB 1000. The beams of the hall floor are not drawn in any set yet: S draws them under the four cells.
- Outside views and window count: the views build themselves from the hull model on every run; only the generator outlets of deck 6 (60ef404), which go again, are missing. Windows 1,925 in set A, 1,926 in README.md: one to find.

**Pipes and fire, study of sets P and F, 31 December; decided by the lead.**
- LO-31-S and LO-31-P go under the cistern: x 13 and -13, z -52, then y -386 up to z -34 and to the risers they have today. 149 m, 18.4 m from the nearest cell. Drain, vent and relief at the low point.
- Starboard gap at y -386: DM-15 starts at x 6.6; SU-35-2 goes up at x 6.6; SW-15 overflow goes to x 26. The sodium pipes stand in a closed steel shaft from z -26 to 61, with a second plate and a leak sensor on the side of the shield tank.
- The cistern is dry in service. Drained coolant is its only use. The puddle in the 3D model goes. The floor under and round each cell is tight.
- Water over A2 and B2, FW-15 at z 34.8 and SW-06 at z 54.1: tray under them, with a drain clear of the cells.
- Argon of a cell: 526 m3, 25 bottles of 80 L at 300 bar, 120 s, outlet DN400 to space. 25 for each cell and 25 in reserve for each side. Bottles A at x 21 to 26, y -307.3 to -305.9; bottles B at x -4.5 to 5.1, y -382.7 to -380.3; barrels and crates of the model go.
- One loop holds up to 16 m3 of sodium; the cell floor with its sill holds 8.4. So every loop has valves at the cell and at the roof that shut within 5 s without power. Outside the cells: all welded, nitrogen in the jacket with a pressure alarm that stops the pump and shuts the valves, steel gutter to a covered catch tank under every overhead run.
- Sodium burning in the open hall cannot be put out with argon, and 0.4 m3 already makes the hall deadly. The hall is cleared at the first alarm. No sprinklers, no hose station within 15 m of a cell or of a sodium pipe.
- A cell trips only on its own signals. One event in the hall, in the riser way of one side or at the reactor can still take two or all four sets: fuel cells on deck 24 and batteries carry life safety alone.
- GR panels: GR-A1, -A2, -B1, -B2 in the hall, not on a cell wall. IL-NA-1 to -4 stay, one a cell.
- Rooms on deck 6 that become free: drawn as reserve stores, with normal sprinklers and detection, until the owner gives them a use.

**Hood, bridges and cell coolers, study of set M, 31 December; decided by the lead. Goes before the hood of the 3D CAD set where they differ.**
- The hood with two open ends goes: its gas needs 25 m to people, and the hall does not have it. New for all four cells: a closed hood over the whole roof, about 90 m2, with a top of stainless wire mesh (0.5 mm wire, 85 mm thick, 33 kg/m2, about 3 t) that takes the heat out of the gas, and a plate over the flaps that spreads it. Gas behind it about 110 degC and 22 m/s upwards, both ends open; peak in the cell about 48 kPa. Lifts off with the roof. To be calculated by the 3D CAD set, to be confirmed by a maker.
- The gaps beside the cells stay open. Nobody on the roof of a cell while its set runs.
- Bridges and the ring walkway over the cells: tight steel floor, closed sides 2.0 m high, 1 kPa from below. No lock, they stay open. Up there about 20 K more and 7 m/s for some seconds.
- Two fan coils in every cell, one runs, 60 kW, 3.3 m3/s: 1.45 x 0.95 x 1.05 m, 550 kg each. In A1 at x 18.35 to 19.30, y -351.05 to -348.05, z -29.75 to -28.25; the other cells turned. An oil loop of their own, DN65, 12 to 22 degC, cooled by chilled water in the cold bay; opening 0.50 x 0.30 at (24.30, -349.00, -28.80). So the DN125 loop carries 243 kW, not 303.
- Load of the whole change: about +20 kW, plus or minus 40. The aft radiators are short by about 1,540 kW.
- Open: what cools the four big generators of the hall. If it is hydrogen, a burst beside them is a serious risk.

**Radiator of the generators, final outside sizes (lead, 31 December). Owner: 54 m high and white.** In source/flight.py: FIN z1 136 becomes 148, nothing else in FIN changes.
- 15 panels in one wall on the centre line, x 0, y -428 to -284, z 94 to 148. Each 9.25 wide, 54.0 high, 0.40 thick, pitch 9.60. Both faces 14,985 m2.
- Six masts, box 1.00 (across) x 0.70, 20 mm plate, at y -428, -399.2, -370.4, -341.6, -312.8, -284, from z 92 to 148.4. Two stays each, 0.64 m thick, from (16 and -16, y, 84) to z 122 instead of 116. Headers at z 94.1 and pump housing (7 x 147 x 9.4 m at z 88.6) stay.
- Coating: white, takes in 20 % of the sunlight at most, gives off 0.88, for 660 K; the maker has to confirm the life at that temperature. Masts and stays may be any colour.
- Heat: 37.3 MW with sodium 662 to 442 K. To spare 11 % in full sun on one face, 18 % edge-on. If the white ages from 20 to 30 % of the sun, about 7 % are left. Not included: heat from other hot parts of the ship beyond the view factor of 83.5 %, which was measured for 42 m and must be measured again.
- Masts, first check at 1.0 m/s2 across with a factor of 1.5 and 60 to 100 kg/m2 (assumed, sodium included): 26 m free above the stays, 45 to 75 MPa, top moves 50 to 80 mm, 135 to 225 kN across at the stays. Weight 90 to 155 t a mast bay; what the feet stand on in the housing roof: S checks.

**Cells as built by the 3D CAD set, commit 79129f9; goes before all earlier values.** Mesh hood over the whole roof, top at z -25.75, nine sections of 2.2 t; peak 42 kPa with both ends open, 25 with one. Posts, roof beams and hood frames S690QL. Cell with hood 53 t, 13 kPa over its area. 4.9 MN of pull on the anchors of a cell with the factor for the sudden load, nothing sideways: 69 bolts M24, 8.8, 71 kN each of 203. Cooler 290 kPa on the sodium side. Argon after a burst under 69 Pa, or the flaps lift; seams lose 40 m3/h latched, 400 after a burst. Lifting frame 30 t for A1, B1 and B2 (gen_lift.py), outer rail 6.0 m in front of the cell over a floor beam.

# ROUND 5: jump ring, size of today
**Decided by the owner on 31 December, asked again with the right figures: "Keep today's ring size".** Section 4.0 m, 2,475 t of fibre, about 9,600 t with hoops and cage. At 500 MPa and 0.30 % of stretch it holds 0.61 TJ as a plain coil. The wheels keep 2.32 TJ and feed the rest through the ring during the jump. What follows about more fibre is how it came to this; it is not built.
- Second winding, 0.28 TJ in the ring (Captain, for the owner, may be changed), on condition that it fits at 34.5 m; the 3D CAD set checks the room. Open for the maker: superconductor for 0.30 % of stretch; the drive takes the power at 100 kV while the ring stands full.
- **Quench, first answer (lead), LIFE SAFETY, open until the maker confirms it.** Nothing outside can take 280 GJ, so the windings take it themselves. About 2,700 t of winding in both coils (1,661 t in the inner one, the outer one with the same current density): 103 kJ/kg, from 20 K to about 355 K (80 degC) if it spreads evenly. Heaters all round have to make both windings normal within about 3 s. Then the current falls with a time of about 30 s, 48 kV in all, under the 100 kV of the leads. Not covered: a coil that quenches in one place only, helium that boils off (vent DN 250 to be checked), eddy currents in the steel, cooling down again. Without the second winding it would be 607 GJ in 1,661 t, over 900 K: the plain coil would burn. That is a second reason for the second winding.
- **People, for the owner to approve.** Inside 0.5 mT with the second winding (128 m on the axis, 111 m sideways, middle at y -226): 34 refuges in the halls round the drive; stairs P (doors on 7 and 23) and R (3 to 6 and 23) whole; the main corridor from about y -354 to -98; and **73 rooms: decks 3 to 6 aft (72) and one on deck 23**, among them 6 crew cabins, 6 offices, 4 lounges, 2 reading rooms, 2 workshops, the rest plant, stores and washrooms. Steel of the ship not counted.
- Proposed rule: before a jump everybody leaves these halls, the corridor and decks 3 to 6 aft; doors count people out and lock inwards only; the charge of the ring starts when all report empty. The wheels may be charged before. The field stands for about 1 to 2 minutes. To check by A, C and T: counting at the doors, places for those who leave, and who runs the plant on these decks meanwhile.
- To correct: S-141, set E (field, charging, 120 s), A-299D, M-244, C-724 and the open points that name 7,400 t.

Decided by the owner on 31 December: "More carbon fibre", all 2.32 TJ stay in the ring. Fibre at 500 MPa: 7,424 t (was 2,475), stretch 0.30 %, 83 mm in radius. Open: superconductor that bears 0.30 %, field outside (second winding), 60 or 120 s.
- **Correction (lead).** S-141, set E and the open points say the 7,400 t are "of the 9,000 t of the ring". That is wrong. The fibre comes on top of winding, case, cooling and clamps. With the section of the CAD set (winding pack 1,661 t in the middle, unchanged) the ring grows from 4.0 to about 6.4 m across its section (RC 2.00 to 3.18 m) and from 8,700 to about 16,400 t if case, copper and clamps grow with it; with hoops and cage about 17,000 t instead of 9,600 t.
- Fits the hall by size: outer edge of the clamps 31.2 m from the middle (hall 38 m to the side; z -29.8 to 32.6 of -36 to 40), inner edge 23.8 m, outside the largest hoop with its magnets (22.6 m) by 1.2 m. The arms of the cage have to be made anew.
- To be made anew for 17,000 t: saddles (140 MN each, was 79; the boxes carry it easily), jacks (85 MPa of oil with today's size, so nearly twice the piston area), arms to the walls (11.4 MN, was 6.5), crane (a segment weighs 680 t, was 360), and what carries the saddles under the floor at -36, open before and now nearly twice as heavy.
- Nobody draws this before the owner has seen the size and the mass and the 3D CAD set has the solids. Round 4 goes first.
- **Second correction (lead): 7,424 t is only the lowest limit of physics.** For a plain round coil the pull round the ring is 1.27 times that, so 500 MPa need about 9,500 t of fibre: section 7.1 m, 0.8 m to the largest hoop, ring and hoops about 20,000 t. With 7,424 t the stretch would be 0.39 %, not 0.30 %.
- **Second winding against the field** (asked for by Captain for the owner, withdrawn by Captain on 31 December, because it does not fit with all the energy). First calculation with two round coils in one plane, winding at 27.5 m and the other way at 31.5 to 34.5 m, all 2.32 TJ, 500 MPa: 0.5 mT falls from 567 to about 145 to 162 m on the axis and from 451 to about 125 to 138 m sideways, field in the corridor from 4.4 to about 2 T. But it takes 20,700 to 53,800 t of fibre, and the inner coil is pressed inwards, which fibre bears badly. With all the energy it does not fit. Refuges and stairs aft up to 160 m away stay inside the line.
- **What would fit**: a ring of today's size (2,475 t of fibre) holds at 500 MPa about 0.6 TJ as a plain coil, a quarter. The flywheels keep all 2.32 TJ and feed the rest through the ring during the jump. With a second winding at 34.5 m the same fibre holds about 0.28 TJ. The lead recommends this way; the owner is asked.

**Second calculation, by another way (many filaments, field by Biot-Savart, energy from the flux, no formula in common with S-141):** all figures hold within 12 %.
| Case | Fibre at 500 MPa | Corridor | 0.5 mT on the axis | sideways |
|---|---|---|---|---|
| 2.32 TJ, plain | 8,400 to 9,500 t | 4.2 T | 559 m | 444 m |
| 0.61 TJ, plain | 2,200 to 2,475 t | 2.2 T | 446 m | 356 m |
| 0.28 TJ, second winding at 34.5 m | about 2,300 t in both, inner one pressed | 0.7 T | 128 m | 111 m |
- Inside the line of 0.5 mT, floors of deck and hull not counted: with 0.61 TJ plain 110 of 138 refuges; with 0.28 TJ and a second winding 34 of 138, all in the halls round the jump drive.
- Wheels, leads, switches: 100 kV and 193 kA a side stay. The ring fills first (31 s for 0.61 TJ, 14 s for 0.28 TJ), then the wheels push the rest through at full power (44 or 53 s): the jump takes about 76 or 67 s, not 120 s. This assumes that the drive takes the power at 100 kV while the ring stands full: for the maker. Leads are sized for the same current; the copper bars warm 8 K a minute, so about 10 K. The resistor (1.5 MJ) never took the energy of the ring and still does not: 280 to 610 GJ in a quench stay open.

## Second winding: decided and settled (31 December)
**Decided by the owner, typed in the Captain session: "Add second winding".** These values go before all earlier ones of this round.
- Solids: 3D CAD set, 559b6de (jump_ring.py, step/jump_ring.step). Outer coil at 34.0 m, currents 1 to 0.654 in series, winding 0.57, fibre 1.45, clamps 1.94 m in radius, 1,897 t of fibre. Ring 8,656 t, second coil with links 6,400, hoops and cage 974, saddles and arms 1,106: 17,100 t. Two cranes, one on each side, hook 5.49 m from the plane of the ring.
- **Built for 0.28 TJ, run at 0.17 TJ** (Captain chose 0.17 for the owner, may be changed; lead: keep the strong solids). By the lead's own calculation the outer coil would see 543 MPa at 0.28 TJ, over the 500; at 0.17 TJ it is 330 MPa and the stretch 0.20 % instead of 0.30, which more superconductors bear. A quench stays below about 60 kJ/kg.
- 0.5 mT at 121 m on the axis and 107 m to the side, 0.6 T in the corridor. Two calculations agree within 2 m.
- Time: the ring fills in 9 s, the wheels push the rest through in 56 s: the jump takes about 65 s. Leads and switches as before, 100 kV and 193 kA a side. Whether the jump works with 0.17 TJ in the ring is for the maker of the drive.
- Saddles 79 MN each, middle at x +-17.84, foot 14.0 x 8.4 m. Arms at z 13.4 and -10.6, plates 4.6 x 3.4 m at y -226, 5.4 MN each. Walkways at 0 about 1.9 m past the coil, less a guard (F, A). Leads and helium lines to the outer coil (E, M) and the way to change a coil segment are open.
- Solids now 1d5fcaf (same values). Change of a coil segment, idea of the 3D CAD set: rails under the ceiling with strand jacks, cranes parked at the ends, heaviest piece 361 t, about 5 MN on the ceiling: to be taken by the roof of the hall, whose depth of 3.8 m is open (S).
- Leads and helium to the outer coil: both coils in series, way between the clamps at y -229 or -223, 103 mm of growth to follow. Number and size: E (leads), M (helium).
- **Holding the ring**: 0.5 m/s2 with 1.35, 11 MN, along y, across x and up; full in one direction with 30 % in the other two. Ties against lifting, stops along the ship at the four lower shoes (5.5 MN a saddle, 2.5 m above the floor). Open: shocks from docking, a broken cable or a jump.
- Solids now 8245f5c: stops, ties and pistons 570 added. **For the floor (S): a saddle carries 86 MN at 1.10 g, 116 MN with 1.35** (the 79 MN above are at 1 g without a factor).
- Coil segments: nine rails along the ship under the ceiling, x 0, +-9, +-18, +-27, +-33, y -252 to -199, 5.3 MN on one rail over 3 m (361 t at 1 g with 1.35, and the carriage). The roof can take it: it is built like SW3, two plates 3.8 m apart, webs plate 16 every 3.2 m; under each rail stands a web along the ship. One web takes the 5.3 MN with 87 MPa of shear, a rail beam 900 deep spans the 4.0 m between cross webs with 5.3 MNm. The pressure of the hall pushes the roof up with 150 kPa and helps. S draws this with floor and roof of the hall.
- 138 refuges are built; 141 is the count of numbers, three oxygen refuges were taken out (e4ee526).

# ROUND 6: aft radiators, once and for all
- Cooling of the hydrogen and oxygen tanks: B of M-238, second screen at 90 K in the hydrogen tanks (Captain, for the owner, may be changed).
- Set M sizes the aft panels once for: helium machines after the screen, oil and cells of the generators (Round 4, about 560 kW more), jump drive standing by (M-243). Then outside sizes and an outline for the owner, before anything is built: it changes the look.

# FINISHING PERIHELION (lead, 31 December, after "finish perihelion first")
In this order. 1 to 3 first, all else after.
1. **Round 4**, generators beside the reactor: six sets being drawn, clash check, publish.
2. **Round 5**, jump ring: floor and roof of the hall with saddles, rails and arms (S), leads (E), helium lines (M), hall sheets after the model has the coil (A, F, T). Rule for people to the owner.
3. **Round 6**, aft radiators: size once, outline to the owner.
4. **Round 8, structure of the hull and halls (S)**, the biggest gap: the ship as one beam and its thrusters, frames of the halls 16 to 64 m high, hangar bays that cut decks 35 and 36, what stands under decks 6 aft, 13, 24, 36 and under the big columns, pressure floors and roofs of the compartments on 23 and 24, pylons, bays A and B outside the hull.
5. **Round 9, ways out and life support (A, F, C)**: escape pods with 144 seats for 380 people, hangar deck 168 m to a stair, dead ends, single doors, second ways out, crew numbers of the halls, smoke, pressure doors in the model.
6. **Round 10, last pass of all sets**: rooms for boards, air units and telecom, holes and shafts agreed between A, S and the model, pipes up to every machine, overlaps, one count of windows.

**Decided by the Captain for the owner, 31 December:** escape pods for everybody, 384 seats (we give number, size and directions; the owner sees a picture before the outside changes). Free rooms of deck 6: storm shelter, first aid, workshop, suit store, two battery rooms, these not beside the shelter, with own fire walls and exhaust; list of rooms to agree with the modeller. Stair T as in A-839. Point 5 goes before point 4 where they do not depend on each other; point 4 begins with the ship as one beam and what stands under the big columns. Outside views and count of windows new: the model has 1,926.

**Drives, decided by the Captain for the owner, 31 December.**
- Main drive: the two nacelle drives, 200 MN each, 0.42 to 0.53 m/s² at 760,000 to 960,000 t. Design value for all structure 0.5 m/s². How they make this push is a fiction of the setting, like the jump: 950 MW would not do it with any known exhaust. What carries, cools and feeds them is real.
- If one fails the other shuts down at once. Load case for pylons and hull: one side alone, full push for 0.5 s, then down to zero in 2 s (assumed by the lead), dynamic factor 2.
- The five engines behind: hydrogen and oxygen 1:6, about 1,900 kg/s in all (limit of the oxygen lines of P), 4,420 m/s, 8.4 MN, about 4 h with 23,700 t of oxygen, 0.01 m/s². For leaving, arriving and as reserve. 18 chambers of one type, 0.5 MN, 10 MPa, throat 0.183 m, exit 1.83 m, swing 6 degrees: six in each main bell on a circle of 12 m radius, two in each small bell, run at 80 %; exits at y -497. The big bells are fixed shrouds, the outline stays (lower and main bells are only about 0.5 m apart).
- Before the outline changes for the pylons: tell the Captain.

**Rule for people before a jump, LIFE SAFETY, decided by the Captain for the owner, 31 December. Drawn as A-299D by A, with C and T, right after round 4.**
- Place: everything aft of the count line is empty before the wheels charge, no volunteers. Refuges are for fire and loss of air only, never the plan. Inside 0.5 mT at 0.17 TJ, calculated through empty space: corridor y -346 to -106, 71 rooms (70 on decks 3 to 6 aft, load about 290 people), 32 refuges.
- **Count line (lead): y -73, a new gate HD-23-7 across the main corridor**, between the berths at y -98 and -48. The gates that exist, HD-23-5 and 6, stand at y -259.7 and -191.6 and are inside the field, so they cannot be the line. The spine cargo bays are one open hall from y -170 to 128, past the line: they are emptied whole and their twelve doors to the corridor locked and wired like the gate. The gate has to be built by the modeller, with structure (152 kPa), fire rating and air on both sides.
- Times: T-120 min call (the lead's 90 was too short for people who cannot walk); red lights aft. T-60 gate and doors shut, count at the line complete by badge and by eye, search team has walked every deck and hall aft and signed for people and for loose steel. T-55 to T-14 wheels charge. T-10 second count, every person on board by name. T-5 last call, says that the jump cannot be stopped once it has begun. T: coils fill 9 s, jump 56 s. Gate opens when the field is measured at zero. A gives the walks to y -73 for a healthy person (1.0 m/s, stairs 0.5), on wheels with lift (0.8), and carried (0.4, stairs 0.25); the longest must fit into 60 min with 15 to spare.
- No jump with fire, solar storm or a sick person aft.
- **Lock in hardware (C, not only by program):** coils cannot fill unless both counts are full, gate, doors and hall gates are shut, stop line healthy, quench heaters ready. Broken stop line = stop. Two people on the bridge give the release together.
- **Stop:** button at every fire alarm point and by voice; opening a door or the gate from inside does the same. Works until the 56 s begin. After that it counts as not stoppable until the maker proves otherwise; signs and last call say so.
- Field meters at the gate. At every jump people with a pacemaker or metal in the body stay forward of y 0 until measured fields say less is enough.
- Loose steel: carts, tools and extinguishers in the zone fixed or not magnetic (F: extinguishers).
- **Conditions, no jump before both are met:** C shows that reactor and plant run from the tower; the quench heaters are designed and shown to act in time.
- Practice run with count, without charge, before the first jump and after every change of crew.

**Helium of the outer coil (M):** two cold lines 250 mm outside at x +-9.9, y -231.4, z -33.6 to the coil at y -229; vent 273 mm to the pipe at x -31.5, y -229, z 21.5. The vent pipe of the ring is at x -31.5 now.

**Open points, 476 rows.** 80 rows of set P are notes on drains that keep their fall, not open: they go into a schedule of their own. Of the other 396 must be closed before the ship counts as finished: those on life safety, on structure that is missing, and on places where two sets or the model do not agree. Points that only a maker or a test can answer (coil, reactor, thrusters, wheels, armour, sodium) stay open for good and are marked "maker". Each row gets one of four marks in round 10: must, agree, maker, accepted.

# ROUND 7: gravity from twin ships. PARKED
**Parked by the owner on 31 December, typed in the Captain session: "if this is going to be a sister ship anyway lets finish perhelion first then we will figure out the sister ship cable portion".** No set changes for it: no 40 mm spine, no cable holds, no bridge, no weightless hours, no rule for the flywheels. The field plates stay the gravity of the sets, 1 g also during a jump. What follows is kept for later.

**Decided by the owner, typed in the Captain session on 31 December: "Go with twin ships".** The field plates go. Perihelion turns with an identical ship, Aphelion, on cables: one turn a minute, 894.6 m from the middle. 1 g at the centre of mass, about 0.87 g at the top of the tower, 1.10 g at the keel. The floor feels tilted by atan(x / 895 m). No weight while docking, jumping, starting and stopping the turn. Study of Captain: study/twin/ on branch claude/relaxed-allen-zaxhav.
Starts after rounds 4 and 5 are published. First: mass of the ship, the way of the cable pull into the hull, a list per set. No sheets before that.
- **Flywheels at rest while the pair turns** (3D CAD set, taken over by the lead). All 16 axles lie across the ship and feel the whole turn: at full speed 20,300 kN fore and aft in each bearing (6,000 assumed possible), struts 571 MPa of 300. So they stay at rest, or under 28 % of speed, at 1.8 km. They are charged after reeling out to 3.6 km (5,060 kN, 142 MPa) or after unhooking: 41 minutes at 950 MW. So no jump is possible sooner than reeling out, unhooking and this charge. To check by E: that nothing else counts on energy in the wheels.

### First answers (lead, first order, 31 December). To be worked out with the round itself
- **Mass: 760,000 to 960,000 t**, Captain's estimate holds (730,000 to 930,000). Missing there: armour of the flywheels (16,100 t in each nacelle nose), steel of the shield tank (22,700 t), the jump drive at 17,100 t. Hull at 350 kg/m2 is still an assumption and the largest part.
- **Can today's hull hang from cables? Not from the eight cables of the study; yes, with more and better placed ones, by this first calculation.** The ship was taken as one beam, loads as in twin.py plus the missing parts; the best split of the pull was looked for.

| Holding | Greatest bending | Core of the spine, plate 25 mm, with factor 1.35 |
|---|---|---|
| y 300, 215, -60, -330, nacelles on their pylons | 134 to 172 GNm (spine 59 to 150) | 1,400 MPa and more, fails |
| the same, nacelles on cables of their own | 109 to 144 GNm (spine 62 to 144) | fails |
| five or six places along the hull | 52 to 53 GNm | 1,250 MPa, fails; 50 mm of plate would do (about 11,000 t more) |
| **seven places: y 330, 215, 90, -30, -150, -290, -410** | **20 to 25 GNm** | **480 to 590 of 627 MPa** |
- Core of the spine: outline about 60 m wide and 55 to 60 m high, its frames at x 82 to 84 not counted; modulus about 57 m3 at 25 mm. Doors, holes and the shear at the holding points (up to 1.3 GN) are not checked.
- **The nacelles need cables of their own.** 52,000 to 61,000 t each. The nose with the energy stores stands 145 m ahead of the pylon: 629 MPa at 1 g from the stores alone (S-142), with the shell more than the steel bears. Two places on each, about y -130 and -370, about 0.3 GN each. They also pull outward with 0.155 g: about 80 to 90 MN of tension in the pylons of one side.
- So 14 cables on the hull and 4 on the nacelles, thinner than the 8 of the study. 0.2 to 1.05 GN a cable on the hull: 0.7 to 1.65 m of carbon fibre. Whether they pass tower, radiator and each other is not checked. The places are a proposal: the outside is not built before the pull is followed into the hull at each of them.
- **Spare in the spine**: core plate 40 mm instead of 25 over 335 m, about 7,000 t more, gives about 370 of 627 MPa. Recommended.
- Captain checked in the outside model: all 18 cables clear at x +-52 (hull) and +-166 (nacelles), at least 7.8 m. Over the spine (y 90, -30, -150) the lead asks for x +-30, over the walls of the core; to be checked for clearance and steadiness. The end places stay at y 330 and -410.
- Settled with Captain (technical, for the owner, may be changed): spine core 40 mm; cables at x +-30 for y 90, -30, -150, 37 m clear; x +-52 for the other four, where x 30 would be only 2.5 to 5 m clear.
- Places on the spine moved to the middle of a panel of the hotel radiators (M-224), which cover its whole top: **y 88.4, -21.4, -150.6** instead of 90, -30, -150, x +-30. One panel is left out at each: 4 of 216 forward (1.9 %, 10 % to spare there), 2 of 216 aft, to be added to Round 6. Loops of the panels go round the gaps (M). At y 330, x +-52 the hold clears the name (checked by the exterior set).
- Side weights are needed: 19,000 t each, 2.7 km out, each pulls about 560 MN, shared by cables to bow and stern of both ships (about y 350 fore and aft of the centre of mass, x 62): roughly 140 MN at each point, sideways and up. To be carried by the hull (S). Captain needs the three moments of inertia from the mass list.
- **Bridge between the ships, decided by the owner in the Captain session: "Add the bridge".** Tube 10 m wide at x 0, **y -21.4** (Captain, was -30), one half on each ship, weightless hub in the middle, lift about 5 m/s, power and data, about 20 MN on each ship. Kept free on the spine: x -10 to 10, y -31.4 to -11.4, between the cable holds at x +-30. The foot costs 3 panels of the forward hotel radiator; with the 4 of the holds 7 of 216, 3.2 %, of 10 % to spare. Comes after mass and cable pull. The 3D CAD set works out how it slides and where the half of 859 m is stowed; that decides the foot. For the sets: foot and way down to the main corridor (S, A), airlock with its own doors, break-away joint, fire and pressure doors (F), panels of the hotel radiator left out (M), lift, power, data (E, T). LIFE SAFETY, for the owner: what happens to people in the bridge if it has to be let go.
- **Tanks**: the shield water (167,170 t, 1.6 GN) stands on the double wall, which stands on the cistern, and with cables nothing stands on anything: the double wall has to pull upwards to the roof. All welds of it carry tension then. The side tanks (0.35 GN each) hang on the hull under the holding point y 215.
- Radiator of the generators: 1 g downwards is in S-145 already (mast foot 2,677 kN, wall 70 %). It stands at x 0, so it feels no slope.
- **For the owner, later**: 18 thinner cables instead of 8 change the look.

## Round 4, radiator: how much of space it sees (lead)
The exterior set measured with rays: 76.9 % of space for the 54 m wall, not 83.5. The rest falls on the housing and hull (11.9), masts, stays and own parts (5.7) and the nacelles (4.9). A blocked direction is not lost, though: the surface behind it gets warm, and gives most of the heat on to space. Estimate: the hull passes on about half, the nacelles nearly all, masts and stays about 40 %: 90 % in effect, 88 % if masts and stays give nothing. The exterior set then followed the rays over several bounces: 91.3 %, with everything that comes back to wall, masts, stays and pump housing counted as lost. Full sun: 37.8 MW with 76.9 %, 41.2 with 83.5, 43.5 with 88; needed 37.3. **54 m stays. M calculates with 83.5 %, on the safe side.**
- The roof beside the wall gets hot, about 150 degC at its foot: insulation and finish for 200 degC there, no plastics, nobody outside on that roof while it runs.

