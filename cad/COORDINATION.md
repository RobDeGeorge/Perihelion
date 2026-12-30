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
| Pipe, power and data lanes | 2.86 to 3.34 | As in LANES |
| Lights | 2.60 to 2.80 | As in LANES |

## Rules

1. **Into a room**: a pipe or cable rises inside its own lane to the top layer, crosses over all ducts and goes through the wall in its slot. Nothing crosses a lane at the height of the lane.
2. **Return branch**: leaves the return main upwards in the shoe (0.47 to 0.65 from the centre line), beside the supply main, and goes over the lane in the duct layer.
3. **Slots**: every service goes through the corridor wall at its own distance from the middle of the door (SLOT). If the wall is too short on one side, mirror all slots of that room.
4. **In a room**: ducts stay in the duct layer, pipes in the top layer. Under deep beams (DB5, underside 3.53) and girders pipes run between the beams; where they must cross one, they go down to 3.42 to 3.52 for that crossing only, clear of ducts.
5. **Where corridors cross**: ducts go straight on at their own height and join only their own system. Cables rise to the top layer. Pipes go down to 2.80 to 3.04: runs along the ship in the upper half, runs across the ship in the lower half. No light stands in that square. Pipes too large for this need a drawn detail.
6. **Too large for the layer**: a pipe over 95 mm with insulation that must enter a room (plant rooms, riser rooms) gets its own drawn route, and no other service uses that stretch.
7. **Distance**: 25 mm between insulated surfaces, 300 mm between power and data that run side by side, 150 mm where they cross at a right angle unless one is in metal conduit.

## Passed when

`python clash.py` shows no overlap over 10 mm between two trades, or each one left is listed with its reason. Every set checks its own routes against the current routes of the others.
