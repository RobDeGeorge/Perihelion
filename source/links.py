"""Doors straight from one shaped room into the next, for rooms from which a stair was further than 60 m (check_routes.py). 1.10 x 2.15 m clear, no lock.
PD: the wall stands on a fixed bulkhead, so it is a pressure door, a leaf that slides into the wall. build_shells.py cuts the walls and builds them; drawn open."""
LINKS = [                               # rooms, about where (x, y), number of the pressure door or None
    ('23EN40', '23EN32', (53.4, 281.), 'PD-23-R1'), ('23EN46', '23EN33', (-53.4, 281.), 'PD-23-R2'), ('24EN40', '24EN32', (53.4, 281.), 'PD-24-R1'), ('24EN48', '24EN33', (-53.4, 281.), 'PD-24-R2'),
    ('23EN97', '23EN98', (-54.9, 182.4), None), ('13TK15', '13TK13', (36., 181.), None)]
def places(rooms):
    """[(room a, room b, middle of the wall, way from a to b, distance between the two walls, number)]; rooms: id -> corners in plan"""
    from mathutils import Vector as V; out = []
    for a, b, at, no in LINKS:
        best = None; at = V(at)
        for p, q in zip(rooms[a], rooms[a][1:]+rooms[a][:1]):
            for u, w in zip(rooms[b], rooms[b][1:]+rooms[b][:1]):
                t = (q-p).normalized(); n = V((-t.y, t.x)); g = (u-p).dot(n)
                if (q-p).length < 1.8 or abs(n.dot((w-u).normalized())) > .01 or not .05 < abs(g) < .6: continue
                k = [sorted(((x-p).dot(t), (y-p).dot(t))) for x, y in ((p, q), (u, w))]; lo, hi = max(k[0][0], k[1][0])+.95, min(k[0][1], k[1][1])-.95
                if lo > hi: continue
                m = p+t*min(hi, max(lo, (at-p).dot(t))); d = (m-at).length
                if best is None or d < best[0]: best = (d, m+n*g/2, n*(1 if g > 0 else -1), abs(g))
        assert best and best[0] < 4, f'no common wall: {a} {b}'; out.append((a, b, *best[1:], no))
    return out
