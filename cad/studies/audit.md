# Machines without a connection, lines without an end

State: branch `audit5`, sets as of 3e0a230. The agents for M (`mech5`) and P, F (`pipe5`) have drawn on since then; what they have in hand is marked "in work". Run `python audit_ends.py` in `cad/` again after a merge (about 50 s). Every line of the lists: `audit_machines.csv` (one row for each connection), `audit_ends.csv` (one row for each open end).

## Second count, 31 December, merged state of all sets (branch `claude/drawings-round4`)

Same program, run after the round that drew the missing pipes, ducts and cables. **This count is not complete, and some numbers went up.** Read it with these points in mind:

- **Not done:** 40 samples checked by eye, the second state of `schedules/devices.csv` with tests of the line ends of its safety rows, and the class "list only" taken apart. The tables below this section are still the first count.
- **65 safety connections still lead nowhere**, and 4 stop short of the machine: 23 smoke fans, 12 refuges, 11 rooms, 6 roof exhaust fans of the propellant halls, 4 argon release panels, 4 evaporators of the fuel cells, 3 tank halves, 2 valves of the shield water, 2 of the reactor cooling after a stop, 2 single fans.
- **Open ends of lines went up, from 2,740 to 3,778** (safety 35 to 277). The round drew many new pipes, and nearly all of the new rows are ends that stop 0.15 to 1.2 m short (fire main 574, condensate 241, heating water 208, chilled water 201). New pipes have not been told apart from a change in counting.
- **Clashes between the sets went up, from 912 to 1,387**, most of them on decks 24, 23, 10 and 6. They have not been brought down.
- **The program does not know** the emergency blowers of the lead vessels, their water pumps and the racks of refill gas. They are in no number.
- **Some things on the sheets are not in the 3D model yet:** the eight airlocks, gate and panels of the hangar, the doors of A-843, the second oxygen lock, refuges R29 and R142, four moved refuges, the hatches, shaft and walks of the cistern.
- Pipes without steel within 4 m: 24 km of 125 km (`schedules/P_no_steel.csv`; part of it is steel that the steel files do not hold). Cable trays: E 287 m, T 7 m (`schedules/E_no_steel.csv`). No holders are drawn for them.
- **Set E has been run again on the merged loads (31 December, commit 892c296).** All cases of E-713 and the fire hour on one fuel cell unit (E-720) close with 5.8 to 10.7 % reserve, by loads that wait or are shed, with no third unit and no load made smaller. All fire alarm panels have two supplies. Open: one check fails (phase balance of boards LM-03-A and LM-23F-A); the plans of decks 17, 21 and 32 are gone from the set, since those decks have only corridor lobbies now; set C is not redrawn and lacks the new points; not confirmed or counted: that the gas makers EV-35, WP-35 and NB-35 run only in a push (set P), the deck temperatures with three of five chillers (set M), the ways of the steel tubes on deck 6. The reserve of the power sum hangs on the first two.
- **Water and sodium:** no water pipe of any set runs over an open sodium gutter. 24 water pipes pass within 3 m of a sodium pipe, each with a wall, floor or plate between that is named in `schedules/water_sodium.csv` (F 13, P 7, M 4); that these plates are tight is assumed, not proven. Refuges R36 and R37 in the reactor hall have no water: fire rated box and own air, F-238.
- **Added after the second count, set M (commit 2481ba1):** 36 of its 59 open safety rows are closed, 23 are left (19 wet filters of smoke fans, 15 of them only because sets F and M name the filter differently; 2 steam outlets; 1 fan without a circuit; 1 extract fan without its duct). **Read with care:** the six rows "outlet to space" of the exhaust fans of the propellant and oxygen halls count as closed because a duct now ends at the fan. No outlet through the hull is drawn: sheets M-235 to M-237 lead this air in a circle through the hall units. Decided by the Captain, 31 December 20:40: these rows are open again, "outlet to space missing". Each hydrogen hall gets its own relief way to space with a burst disc and a valve that can be opened by hand from outside the hall; the oxygen rooms get their own, never joined to the hydrogen ones. It opens by itself only on pressure; on a gas alarm only when the doors are shut and the hall is counted empty, or when the gas reaches the level where it can burn. Outlets away from thrusters, windows, air intakes, docking places and each other. The audit program now asks for a line of the system RLS at each of these fans. The fans of the locks are in the list only, on no plan.

| Connections of machines | First count | Second count | Safety rows, first | Safety rows, second |
|---|---|---|---|---|
| at the machine | 1,442 | 1,838 | | |
| in the room | 12,852 | 12,950 | | |
| in the hall, machine has no place | 188 | 162 | 78 | 34 |
| gap | 390 | 230 | 158 | 4 |
| list only | 5,114 | 5,075 | 2,658 | 2,597 |
| nowhere | 592 | 379 | 226 | 65 |

Next round, in this order: the 65 safety rows, supports for safety lines, clashes on decks 24, 23, 10 and 6.

## Numbers

| 20,553 connections of 4,619 machines, boards, doors and rooms | |
|---|---|
| at the machine (line within 0.10 m of a flange, or 0.60 m of the body) | 1,433 |
| in the room (sets stop just inside the corridor wall, their rule) | 12,858 |
| in the hall, but the machine has no place in any set | 184 |
| **gap**: a line of the system ends near, not at the machine | **376** |
| **list only**: named in a circuit list, points list, schedule or sheet text, no line drawn | **5,107** |
| **nowhere**: no line, no list | **595** |

The 971 gaps and "nowhere" belong to 476 machines, doors and rooms. 127 of them are in work. Of the "list only", 1,794 are control signals and data cables (no set draws control cables) and 1,228 are detectors or heads that stand in a list; these are not real gaps by themselves.

146,820 ends of 73,410 routes: 2,079 rows in the list. 241 deck mains do not reach their riser, 35 open ends, 14 nets without a source, 4 mains without a riser, 125 ends at a thing that no list places, 1,660 ends short by 0.15 to 1.2 m (half of them under 0.42 m).

## 1. Life safety

| | What is missing | How many | Set | Size of work |
|---|---|---|---|---|
| 1.1 | Fire water: pumps FP-03, FP-12, FP-22 have no suction, discharge or test pipe at the flange. FP-22 also has no signal | 12 gaps, 11 list only, 4 signals | F, C | medium, **in work** (not the signals) |
| 1.2 | Big halls with no fire water line | 18 of 27 halls | F | large, **in work** (ring main DN 300) |
| 1.3 | Sprinkler mains of 20 decks stop 0.7 to 1.6 m before the riser. Mains FW-15 and FW-35 have 4 open ends | 24 | F | small, one rule in the code |
| 1.4 | Agent rooms: no pipe between cylinder and nozzles | 163 rooms | F | medium, one rule |
| 1.5 | Escape pods: 22 pod rooms have no power or charging, launch and door signal, alarm and voice, or air for the pods. 16 of them are still served as workshops, briefing rooms and the like. Three more rooms have a new use the sets do not know: 06RS08, 06RP08, 10TC47 (nothing at all in it) | 88 | E, C, T, M | medium; first run all sets on the new rooms |
| 1.6 | Rooms without air: bridge 01BF01, hangar deck 38HS01, 38HP01, 38HC01 to 03, and 10TC47. DOAS-38-1 has no place and no duct | 7 rooms | M | medium |
| 1.7 | Fuel cells (emergency power): hydrogen, oxygen and product water stop short of the 48 modules, up to 14 m; the cooling loop is only a diagram; evaporators EVF-24 have no pipe | 146 gaps, 110 list only, 4 nowhere | P, M | medium |
| 1.8 | Reactor cooling RCL-N, -S: loops only on M-249 and M-251, no way out for the steam, no points | 8 list only, 2 nowhere, 2 signals | M, C | large, **in work** (pipes) |
| 1.9 | Shield tank in two halves: the forward half has no fill, drain or overflow, neither half has its own level or steam outlet | 6 | P, C, M | medium, **in work** in P |
| 1.10 | Doors: HD-29-1 to 4 have no power; 18 hall and pressure doors have no signal (HD-17, 21, 29, 31, 35) | 22 | E, C | small, lists |
| 1.11 | Airtight dampers of 55 air units: set C switches an "air valve", no set brings compressed air. The damper list of M says "spring shut", so it may be only a word | 55 | M and C decide, then P | small to medium |
| 1.12 | Smoke fans: wet filters have no water and no drain; most fans have no place | 22 | M, P | medium |
| 1.13 | Air plant: CO2, hot water and oxygen to 56 scrubbers, and pipes inside the plant, exist only as numbers | 262 list only | M | large |
| 1.14 | Stair pressure fans: inlets and outlet are only holes in the opening list | 63 list only | M | small |
| 1.15 | Argon to the four generator cells: AR-A1 to B2 have no bottles or panel in any list | 4 | F | small |

All 50 fans, pumps and gas machines for life safety have a power circuit. Pods and the HD-29 doors do not (1.5, 1.10).

## 2. What stops the ship

| | What is missing | How many | Set | Size of work |
|---|---|---|---|---|
| 2.1 | **Deck mains stop in the corridor, the riser stands in its room**: M chilled and heating water 78 (0.8 to 1.8 m), E busways 9 (3.5 to 7.4 m), P oxygen and nitrogen 18, reactor feed 2 (4 to 5 m). With 1.3 and the domestic lines below: 241 mains. On paper no riser feeds a deck | 107 here | M, E, P | small for each set: one joint for each system, but it needs room in the riser room |
| 2.2 | Rear engines: feeds end at y -389 to -391, the flanges are about 100 m further aft; feed pumps 0.3 to 0.4 m short | 36 nowhere, 6 gaps | P | large, **in work** |
| 2.3 | Drive gas of the pumps. OP-32 has electric motors now, so its part falls away and E needs 3.4 MW instead | 12 list only, 2 gaps | P, E | **in work** in P, not in E |
| 2.4 | Jump and energy halls: cooling water up to 14 m short of EAU, JAU, JCB, JHC, JHX; pumps JSP, JCP not joined; ducts of EAU, JAU short; the fourth bay of JCW is 5.7 m from its main on both sides | 68 gaps, 4 nowhere, 8 open ends | M | medium |
| 2.5 | Power: no circuit for JAU-32-2/3, four of six EAU-32, EVP, JHC, JCP-29-P1/-S1, JSP, JSF, JCB, HCB-23, OCB, OXU, OXL, HXU-17, SC-24-2 to 4, XV-15-25 to 32, 10TC47 | 46 | E | medium, circuits first |
| 2.6 | Condenser water of the chillers, ammonia to the radiators, aft condensers | 196 list only, 24 gaps | M | large, **in work**, but I saw no sign of the ammonia there |
| 2.7 | Chilled water branches at ten chillers, 2.4 to 13.5 m short | 20 gaps | M | small, **in work** |
| 2.8 | Helium at compressors and cold boxes, up to 5.3 m short | 7 gaps | M | small, **in work** |
| 2.9 | Generators: oil 2.8 to 3.7 m short; hot gas has no pipe to its source | 12 gaps, 8 nowhere | M, maker of the reactor | medium, cells **in work** |
| 2.10 | Units of the big halls: no chilled water at ENH-23, VEH-29, FAB-23, HLD-23, FST-29, HRU-38 (31 units), no heating water at HRU-38 (8); GHU-23 and PLT-15 short | 78 nowhere, 20 gaps | M | medium |
| 2.11 | Refrigerant relief of chillers, heat pumps and cold store to the outside | 21 | M | medium |
| 2.12 | Nets that hang on nothing: cable ladders of decks 4 and 5 (perhaps fed straight from the boards), power to the oxygen halls CH-OXU, CH-OXL and propellant hall CH-PRP, ducts of the aft plants (2.9 m apart), corridor ducts 14, 15, 22, 30, CVS | 9 nets | E, M | small |

## 3. The rest

| | What is missing | How many | Set | Size of work |
|---|---|---|---|---|
| 3.1 | Domestic water, drains, condensate, compressed air: mains stop 1.9 to 5.7 m before the riser | 114 | P | as 2.1 |
| 3.2 | Condensate of aft decks 3 to 6 has no riser; the sheet says it goes to VS-06 | 4 | P | small |
| 3.3 | Condensate: 41 crop units have only the floor drain of the room; 12 air units have none, 23 are short | 53 nowhere, 23 gaps | P | medium |
| 3.4 | Condensate of the units of the big halls | 34 nowhere, 20 gaps | P | medium |
| 3.5 | Room units with no branch: 14 chilled water, 18 heating water (bridge and hangar deck among them) | 65 | M | small |
| 3.6 | Control points: no list names 19 machines (SU-22, SU-26, AC-13, DWT-22, NF-24 and others) | 19 | C | small, lists |
| 3.7 | Pipes inside plumbing plant rooms and irrigation | 55 list only, 14 gaps | P | medium |
| 3.8 | Small nets without a source: RW-24, GD-23, SD-29, TW-13, tie 11TC09 to 11TC10 | 5 | P | small |
| 3.9 | Ends 0.15 to 1.2 m short of their own system | 1,660 | M, P, T | small, one rule for each set |
| 3.10 | Ends at a thing that no list places: the things need a place, not the pipes | 125 | all | small |

## Four causes behind most of it

1. A deck main and its riser are drawn by different functions and nobody draws the piece between (241 mains).
2. Machines of the big halls came late: they have a schedule, but no place, no circuit and no branch (2.4, 2.5, 2.10, 3.4).
3. Some systems were only calculated or drawn as a diagram, never as a route (1.4, 1.7, 1.13, 2.6).
4. Rooms changed their use after the sets were drawn (1.5).

## How far to trust it

I checked 94 findings in three rounds against the drawing code, the routes and the text of the sheets; a few on the rendered sheet. After each round I corrected the rule for the whole class.

| Round | Checked | Wrong | Why |
|---|---|---|---|
| 1 | 22 | 8 | grouped circuit names; machines named only on a sheet; an exhaust duct with no flow; a data ladder with a fibre enclosure on it; a duct that the sheet draws up to its main; a branch that ends in the wall of its room. The last I first took for right |
| 2 | 32 | 3 | the same wall case. The new rule moved about 730 connections, 54 of them out of "gap" or "nowhere" |
| 3 | 40 | 1 | vacuum stations blow through a filter into the room, they need no pipe outside (9 rows) |

Round 3 stands for the list as it was before its last correction: 1 of 40. With so few samples up to about one in eight could still be wrong. One wrong row is known and left: heating water out of FCU-23EK09. The check also found the opposite fault: 45 agent rooms and 8 room units passed because of a line on the deck below; they are in the list now. Not sampled: "list only", and of the 1,660 short ends I looked at only six.

What the test cannot see:

- Whether a line in the room really reaches the machine. 12,858 connections stand on the rule "stops inside the wall".
- Control cables: no set draws them. A signal is judged by the lists only.
- Boards: `elec_model.py` does not run on the present rooms, so they are judged by room, not by place.
- Hall machines without coordinates: 184 connections, and most of the 1.12 fans.
- Size, pressure, direction and slope: a line of the right system counts, even if it is too small.
- Machines that no schedule, list or 3D CAD file names.
- Anything drawn on a sheet but not in `routes/*.json`. It counts as "list only".
