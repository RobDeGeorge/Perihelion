# Drawing set: rules for every discipline

The reader is an engineer who will check every detail. A number on a sheet must be calculated in code from the basis, never typed in to look right. If something does not work (a duct that does not fit, a stair too far away), show it and list it as an open point; never hide it.

## Files
| File | What it is |
|---|---|
| `basis.py` | Design basis. Every shared number: gravity, pressure, room loads (`TYPES`, `loads(r)`), lanes in the corridor void (`LANES`), voltages, hazard classes. Read all of it first. Do not repeat or override its values. If one is wrong, say so in your report; do not edit it. |
| `geom.py` | The ship: decks `DK[z]` with `rooms` (`id, type, area, side, fp` polygon, `h, c, door, wins, out, along, shaped`), `hall`, `doors`, `shaft`, `wall_cut`, `glaz` |
| `sheet.py` | Drawing kit: `Sheet`, `deck_view`, `deck_sheets`, `table`, `notes`, `key`, `leader`, `dim`, `label`, `line`, `draw`, `write_csv`, `run` |
| `route.py` | Corridors as a network: `net`, `tree`, `accumulate`, `runs_of`, `lane_line`, `lane_poly`, `run`, `write` |
| `areas.py` | Floor areas and walking distances |
| `arch.py` | A worked example of plan sheets |

Deck n has its floor at 92 - 4n m; the finished floor is z, the slab under it is 0.30 thick. Ship axes in `geom.py`: x starboard, y bow, z up. Sheets put the bow to the right: use `t2((x, y))` and `T2(polygon)`.

## Sheets
- A1, true to scale, vector only. Lettering at least 1.8 mm on paper (`label(..., mm=1.8)` or `s.t(..., size >= 6)`).
- Nothing may overlap: no text on text, no text on heavy linework, nothing outside the frame or under the key plan. Notes and legend sit in the right-hand column above y = 200 mm.
- Every plan has a legend of the symbols it uses, and tags that match the schedules. Every schedule is also written with `write_csv`.
- Numbers: 000 legend, notes and basis of design; 100 plans (`deck_sheets`: M-108 is deck 8); 200 enlarged plans; 300 sections and elevations; 400 risers; 500 details; 600 schedules; 700 diagrams (flow, one-line, controls).
- Plain, short English in notes. No jokes, no story text. American engineering terms and SI units. Code names only as "after NFPA 13" and so on: nothing is certified.
- `where=` on every sheet that belongs to a place, so the key plan marks it.
- Tags: `<TYPE>-<deck>-<number>`, for example `AHU-08-1`, `FCU-08TP05` (one per room: use the room id), `P-08-1`, `DB-08-A` (panel, side A), `TR-08` (telecom room).

## Working together
- Edit only your own files, named in your task. Others are working in the same folder right now. Never run git commands that change anything (no add, commit, stash, checkout, restore).
- Ductwork, pipes and trays stay in their `LANES` along corridors and rise only in the riser rooms. At junctions of corridors, lanes cross as in a typical detail; elsewhere nothing leaves its lane.
- Write your 3D routes with `route.write('<letter>', runs)`; they are checked for clashes and shown on the website. `sys` is one short name per system (for example `supply air`, `chilled water flow`). Mains and branches down to the room; no final flexible connections.
- Electrical loads of your equipment: `write_csv('loads_<letter>', [...])` with the columns tag, name, room, deck, kw, volts, phases, essential (life safety, critical, essential, normal), side (A, B, A+B), motor (yes, no). The electrical sheets read all `loads_*.csv`.
- Control points of your equipment: `write_csv('points_<letter>', ...)` with tag, point, kind (AI, AO, DI, DO, network), unit, note. The BAS sheets read all `points_*.csv`. M writes its own; P, F, E and T list what the BAS should watch.
- Open points: `write_csv('open_<letter>', ...)` with item, why, decision needed from.
- Read the other disciplines' csv files when they exist, and work without them (with a printed warning) when they do not.

## Running
Python: `/tmp/claude-0/s/857960279667/scratchpad/cadenv/bin/python`. `python mech.py M-108 M-601` draws only those sheets into `pdf/M_part.pdf`; without arguments it draws the set into `pdf/M.pdf`. The computer has 4 cores shared by several workers: give `K.run(..., procs=1)` a `procs` of 1 or 2, and draw single sheets while you work.
`python /tmp/claude-0/s/857960279667/scratchpad/shot.py file.pdf outprefix dpi [page[:x0,y0,x1,y1]]` makes pictures (crop in mm from the top left). Pages are A1, so look at a whole sheet at about 75 dpi and at crops of 200 x 150 mm at 200 dpi. Look at every kind of sheet you make, and at every sheet at least once, before you report.

## Done means
1. The full set runs without warnings (`NOTES TOO LONG`, `TABLE TEXT TOO WIDE`, `TABLE OFF THE SHEET`, `PICTURES ON SHEETS`).
2. Totals agree across plans, schedules, risers and diagrams, with an automatic check at the end of your script that raises if they do not: every room served, no tag twice, every tag on a plan is in a schedule and the other way round, flow and load sums match, velocities, pressure drops, voltage drops, slopes and lengths within the basis.
3. You have looked at the sheets as the critical engineer would and fixed what you found.
4. Your report (under 400 words) gives: sheets made, main design decisions with their numbers, checks and their results, open points, and anything in `basis.py`, `route.py` or `sheet.py` you think is wrong.
