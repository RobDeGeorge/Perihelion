# Drawings of the ISV Perihelion

One PDF for each set in `pdf/`: G general, A architecture, S structure, M mechanical, P plumbing, F fire, E electrical, T telecom, C controls. Lists are in `schedules/`, the pipes and cables with coordinates in `routes/`, the 3D parts in `equipment/`. What all sets have agreed on, with the reasons, is in `COORDINATION.md`. Everything is a concept, checked by hand formulas, not by a maker or a second engineer.

## No start of the main reactor before

The one place for this list. A point goes only when it is drawn, counted and seen by the captain. "Drawn" here means on a sheet, not built.

| No. | Point | Who | State, 31 December |
|---|---|---|---|
| 1 | Field plates of reactor hall, cistern and the four heat exchanger halls on the same batteries and the same switch, half of the rows on A, half on B: weight in reactor and loops is always the same. Else the lead runs backwards into the loops | E, C | decided, being drawn |
| 2 | Five battery cabinets in each room, about 23 minutes at the end of life and in the cold; fuel cells take over in about 4 minutes, tested every month | E, C | decided, fits in both rooms (E), 864 kW in six floors; being drawn |
| 3 | One hall loses its weight and the others keep it: the lead flow turns after 0.3 s, a disc breaks at 0.8 s (set M, first count). Remedy: all floors over lead have the same weight at any time, within 0.3 s by wire, or plates in strings through every hall | E, C | way known, E checks which |
| 4 | Shock when the flow turns: up to 6 MPa in the disc pipe made for 4; with point 3 solved at most 1 MPa. Disc pressure, disc pipe and bellows to be checked | M, CAD | open |
| 5 | Flap in the cold pipe: looked at and dropped. It does not stop the blow of the first second and would have to move in lead of 1,200 K after years | - | closed |
| 6 | Emergency blowers of the lead exchangers, two a bay, gas not under 640 K, bypass, a valve for each part | CAD, M, E | decided, size from M, CAD draws |
| 7 | Shells of the lead exchangers cooled over their whole life, thermometers, trip by two of three | CAD, M, C | in the 3D parts, check with 640 K and with lead that stays inside open |
| 8 | Dump: valves open in 10 s, two heaters and a thermometer in each valve, by itself on two of three signals, hold switch with spring return | CAD, M, E, C | logic decided, 10 s not confirmed |
| 9 | Cistern: floor on its new brick, lining all round, columns 1.30 and 2.30 m with nitrogen inside, plug doors | S, M, A, ship model | drawn, not in the ship model |
| 10 | Screen SC1 between cistern and oxygen room, with its relief | S, P | drawn |
| 11 | Shield tank: wall between the halves with steam openings, two steam outlets and two relief valves a half, refill ready by day 10 | S, M, P | wall drawn, valves in work |
| 12 | Cooling after a stop (RCL): both groups and two lead pumps proven, tank at 30 degC or less | M, E, C | drawn |
| 13 | Fuel cells fed from the main tanks without weight: mesh channels, cross lines, heaters | P, E | drawn, a test on the ground and one without weight are needed |
| 14 | Flat turn: thrusters with tanks, pumps, lines and power, 1,000 t of propellant locked away | P, E, C, S | in work |
| 15 | Heat of the lead vessels: 536 kW a side come into the exchanger halls, the cooling there counts with 200. Better insulation, on the inside; shells counted again with gas of 640 K | CAD, M | open |

Points the crew meets every day (blades open, doors locked, bottles full) are not here but in the start lock of set C.

## Questions to makers that decide whether the ship works

These are our own demands, not findings.

1. **Field plates: at most 5 W/m² of heat in the rooms, as a mean of the 291,500 m² in the ship.** Over 5 the cooling fails, from 20 on four generator sets no longer carry it. The batteries of the plates in the reactor halls are counted with 40, to be on the safe side.
2. **Generator sets: turning mass H of 3 s or more, full load from 88 % within about 1 s.** Else the second way to shed load (relay at 58.5 Hz) comes too late.
