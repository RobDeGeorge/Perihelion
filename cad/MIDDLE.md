# The middle of decks 23, 24, 35 and 36

In the assets folder since 29 Dec 2026, 23:27 UTC: 1,230 rooms (965 before). Ids of older rooms are unchanged, except the service rooms `23EM..`, `24EM..`, `35HM..`, `36HM..`, which were laid out again. Look rooms up by type and place.

- **Rooms**: `23EN..` and `24EN..`, side `middle`. New types are in `basis.TYPES`: Crop hall, Harvest room, Cold room, Water plant, Recycling plant, Chiller room, Switchgear room, Battery room, Warehouse, Parts store, Freight lobby, Quarantine room, Muster hall, Market hall, Sports hall, Club room, Music room, Training room, Repair shop, Pilot mess, Simulator room, Suit room, Fitness room.
- **Decks 35 and 36**: the hangar bays (|x| 8 to 42, y 186 to 248) are 18 m high and take these decks too. Only the island |x| < 7.6 is free, and it is laid out now.
- **Stairs** (source/corridors.py CORES): D at x 3.2, y 240, decks 24, 35, 36. E, G, H, J port and starboard join decks 23 and 24. The longest walk to a stair on these four decks is about 60 m.
- **Risers**: `Power riser C` and `Data riser C` beside stairs D, deck 24 to 36.
- **Second doors**: rooms with many people or a hazard have two. In layout.json the second has `second: true`.
- **Pressure bulkheads** (source/shaping.py BULKHEAD, decks 23 and 24): across the ship at y 202.85, 280.85, 346.55; along it at x 66.65 to each side, from y 202.85 to the ring. A pressure door stands where a corridor crosses one.
- **Freight lift** shaft x 16 to 30, y 268.9 to 278.9, decks 23 and 24 down to -24. Reserved, not built.
- **Use the real rooms**: main boards in Switchgear rooms, batteries in Battery rooms, chillers in Chiller rooms, water treatment in Water plant and Recycling plant. Rooms borrowed for these jobs before (stores, plant and machinery rooms) go back to their own use.
- **Crop halls**: 42 on deck 24, three planted levels, 300 W/m2 of lights 16 hours a day, all of it heat to remove, plus the water the plants give off. Lights are Normal power and can be shed.

## Added 23:45 UTC: the vehicle hold on deck 29

The other modelling session built the vehicle hold and the freight lift. All rooms, doors, stairs and corridors above are unchanged.

- **Deck 29** (z -24) has a lift lobby now, a corridor x -6.7 to 6.7 at y 201.4. Stairs A and both lifts stop there. It is in layout.json (section `core_fore`), and `CORES['Fore']` in cad/geom.py has the stop -24. There are no ordinary rooms on this deck.
- **Vehicle hold** (source/halls.py VEH): two halls, |x| 7 to 70, y 176 to 262, z -24 to -8, joined by a road at y 222 to 234. Occupied and built, like the garden and the cargo hold.
- **Freight lift** is built: x 16 to 30, y 268.9 to 278.9, stops at z -24 and 4.

## Added 30 Dec, 00:15 UTC: the garden's pond

The basin of the pond hangs 1.25 m below the floor of deck 23, at x 20.5 to 38.7 (starboard), y 233.4 to 245.5. Under it the four crop halls 24EN61, 24EN62, 24EN77 and 24EN78 have a ceiling at 2.60 m instead of 3.40 (`height` in deck_plan.json, `r.h` in cad/geom.py), with two planted levels instead of three. The corridor at x 30 passes under it too, at its usual 2.60 m. There is no ceiling void in that rectangle: only 170 mm of structure. Ducts, pipes and trays must go round it.

## Added 30 Dec, 00:50 UTC: the fabrication hall

The other modelling session built the fabrication hall over deck 23 (|x| up to 47, y 154 to 191, z 4 to 24). It is entered from deck 23 through two pits, x 4 to 20 and -20 to -4, y 162.5 to 181.3, z 0 to 4, with short passages from the main corridor at y 170.

- **Gone**: the parts stores 23EN110, 23EN111, 23EN112 and 23EN113. The numbers are not used again.
- **0.7 m less at one wall**: 23EN89 to 23EN91, 23EN93 to 23EN95, 23EN109, 23EN114.
- Every other room, door, stair and riser is as before. 1,226 rooms now.

The same session is about to add two heat exchanger halls: |x| 37 to 83, y -384 to -304, z -24 to 24, entered from the reactor hall on deck 23 by passages at y -369 and -329.

**Wet riser**: beside the vehicle hold (z -24 to -8) the shaft is 2.2 m wide, x -6.7 to -4.5, not 2.7. `python source/check_halls.py <assets folder>` tests rooms, corridors, stairs and risers against every hall.

## Added 30 Dec, 01:25 UTC: four more halls, no change to any room

Built by the other modelling session; sizes in source/halls.py (HEAT, COLD, FORE). Rooms, doors, corridors and stairs are exactly as before.

- **Heat exchanger halls** (2): |x| 37 to 83, y -384 to -304, z -24 to 24. Doors from the reactor hall on deck 23 at y -369 and -329.
- **Cold store** (deck 29): x -50 to 50, y 266 to 284, then x -42 to 42, y 284 to 326, z -24 to -8. Ways in from the vehicle hold at x 44.5 and -44.5. The freight lift shaft stands inside it.
- **Seed vault**: x -20 to 20, y 328 to 352, z -20 to -8, behind the cold store.
- **Fore stores** (deck 29): x -46 to 46, y 156 to 172, z -24 to -8, upper floor at z -18.5 for x 12 to 46, y 156 to 162.5. Ways in from the vehicle hold at x 38.5 and -38.5.

## For the next issue, not this one: sensor bays

On main since 30 Dec, 02:10 UTC, not in the working folder yet. Sizes in source/halls.py (SENSOR). |x| 16 to 45, y 394.7 to 470, z -8 to 12; one passage each at x 26 and -26 from deck 23, pressure door at y 392, refuge for 8 near the nose. Do not draw them in this issue; name them as a known gap in the general notes.
