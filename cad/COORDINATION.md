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
