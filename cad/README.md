# Drawings of the ISV Perihelion

One PDF for each set in `pdf/`: G general, A architecture, S structure, M mechanical, P plumbing, F fire, E electrical, T telecom, C controls. Lists are in `schedules/`, the pipes and cables with coordinates in `routes/`, the 3D parts in `equipment/`. What all sets have agreed on, with the reasons, is in `COORDINATION.md`. Everything is a concept, checked by hand formulas, not by a maker or a second engineer.

## No start of the main reactor before

The one place for this list. A point goes only when it is drawn, counted and seen by the captain. "Drawn" here means on a sheet, not built.

| No. | Point | Who | State, 31 December |
|---|---|---|---|
| 1 | Field plates of reactor hall, cistern and the four heat exchanger halls on the same batteries and the same switch, half of the rows on A, half on B: weight in reactor and loops is always the same. Else the lead runs backwards into the loops | E, C | decided, being drawn |
| 2 | Five battery cabinets in each room, about 23 minutes at the end of life and in the cold; fuel cells take over in about 4 minutes, tested every month | E, C | decided, fits in both rooms (E), 864 kW in six floors; being drawn |
| 3 | One hall loses its weight and the others keep it: the lead flow would turn. Solved on paper by plates in 20 strings through all five halls (a fault takes the weight everywhere alike), volts watched for each hall, 100 force sensors: 3 % alarm, 5 % reactor off, 10 % dump | E, C | being drawn (E-724, C-740) |
| 4 | Shock when the flow turns: with point 3 at most 1 MPa. Argon over the pump columns 47 kPa higher and a bottle of 10 m³ each, so the disc of 1 MPa stays shut up to 10 % of unevenness | M, CAD | counted, places of the bottles open |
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
| 15 | Heat of the lead vessels: 510 to 536 kW a side came into the exchanger halls, the cooling counts with 200. Insulation outside and inside: 178 kW a side, blowers 23 and 19 kg/s | CAD, M | decided, being built |
| 16 | Lead pump stands: spring brake at the flywheel (drawn, 1.3 to spare), gas to seal and bearing for 6 hours; the column bears 1,400 K. 200 K in an hour is bearable for the exchanger, 200 K in ten minutes is not: lining in separate staves | CAD, M, E | brake drawn, gas open |
| 17 | Engineer has checked the creep life of the hot pipe, grade 91, and the stress at its bends. If it fails: blowers of 310 kW and a new power sum on E-720 | engineer, CAD, M, E | open |
| 18 | Both emergency blowers of each bay ready; hours over 823 K under 14 days | M, E | on the drawings M-271, C-740 |
| 19 | Less than 1 m³ of lead in each argon bottle (two thermometers show it), else empty it in a port first | M, C | in work |
| 20 | Gas for the shells of the lead vessels in service: from the generator sets between compressor and recuperator, one pair of mains a side; valves, throttle and holes in SW2 to be drawn | M, CAD, S | decided, in work |
| 21 | Emergency blowers push their flow through pipes, cooler and shells: the 3D CAD set finds 35 kPa in the pipes alone of 48 kPa that the wheel gives; larger mains and connections or more head | M, CAD | open, fails today |
| 22 | Power sum of the fuel cells closes on the newest loads with 5 % reserve (E-713, E-720) | E, M, P, F | counted on the merged loads and on the sheets: two units 8,124 of 8,800 kW, 6.7 % left on the fuller unit, because chillers CH-24-2 and CH-24-3 wait for a generator set; one unit with plates and blowers 5.8 %, in the hour of a fire 6.5 %, because 116 kW more wait for that hour. No third unit, no load made smaller. Open: M agrees to the waiting chillers, P confirms that the gas makers EV-35 run only in a push, final kW of the blowers with mains DN450 (66 kW over the 5 % are left for them) |

Points the crew meets every day (blades open, doors locked, bottles full) are not here but in the start lock of set C.

## Questions to makers that decide whether the ship works

These are our own demands, not findings.

1. **Field plates: at most 5 W/m² of heat in the rooms, as a mean of the 291,500 m² in the ship.** Over 5 the cooling fails, from 20 on four generator sets no longer carry it. The batteries of the plates in the reactor halls are counted with 40, to be on the safe side.
2. **Generator sets: turning mass H of 3 s or more, full load from 88 % within about 1 s.** Else the second way to shed load (relay at 58.5 Hz) comes too late.
3. **Field plates in strings:** may they run in series on direct current; volts and amperes of a plate; does the pull follow the current; how fast does it die; means of the five lead halls within 1 % of each other. Way out: one inverter and transformer for each string.
4. **Reactor:** from full power to 5 % in 30 s and steady there, for the case that one half of the plates is dead.
5. **Thrusters:** exhaust speed 4,000 m/s at 0.10 MPa, and 60 hours of burning.
6. **Lead exchangers:** a change of about 200 K within an hour in tubes and lining.
7. **Inner board of the lead vessels:** 0.20 W/mK as a mean and 4 MPa for years behind brick.
8. **Hot pipe of the lead loops, grade 91 (9Cr-1Mo-V-Nb), an engineer has to check before a reactor start:** creep strength 94 MPa at 873 K and 166 MPa at 823 K for 100,000 h, and twice the stress at the bends (assumed, not calculated). On it rests that the pipe may be between 823 and 841 K for 14 days in all, if an inner board is badly damaged. If not accepted: blowers of 38 and 33 kg/s, 310 kW in place of 242.
