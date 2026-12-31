"""Furnished rooms whose door is not in the middle of the wall. The strip of wall with the door slides to the new place; what stood in between slides the width of the strip the other way.
So a wall is cut only once, and that place is chosen in a gap between the furniture. build_room.py uses it with DOOR=<room id>, corridors.py for the doors, build_rooms.py for the models.
Written for the escape routes: these rooms lie at the aft end of the tower, and the door now faces the stairs."""
MOVES = {   # room id: (model or None, metres along the room's own x axis, setting)
    '09TA01': ('hydro', 5.4, 'C'), '09TC02': ('shelter', 5.6, 'B'), '08TC03': ('power', 3.4, 'A'), '07TC03': ('power', .45, 'C'), '07TA02': ('officer', -.5, 'B'),
    '06TC02': ('shelter', 0., 'B'), '07TC02': ('shelter', 0., 'A'), '08TC02': ('shelter', 0., 'C'), '09TC03': ('tankroom', 0., 'A'),      # door in the middle, but stairs T take a corner (notch.py)
    '08TA02': (None, .75, None), '08TA03': (None, -.75, None)}       # crew cabins: their own door panel slides that far
def moved(at, hy, dx, w=.8):
    """the place of a moving part that hangs on that wall"""
    from hall_kit import M, V
    m = at.copy() if isinstance(at, M) else M.Translation(at); x = m.translation.x*(1 if dx > 0 else -1)
    if m.translation.y < -hy+.84 and -w < x < w+abs(dx): m = M.Translation((dx if x < w else -2*w if dx > 0 else 2*w, 0, 0)) @ m
    return m
def shift(secs, hy, dx, w=.8):
    from hall_kit import M, V
    import escape
    k = 1 if dx > 0 else -1; d = abs(dx); spans = [((a, b) if k > 0 else (-b, -a), by) for (a, b), by in (((-w, w), dx), ((w, w+d), -2*w*k))]
    boxes = [((a, y0, -.05), (b, y1, z1), V((by, 0, 0))) for (a, b), by in spans for y0, y1, z1 in ((-hy-.6, -hy+.1013, 3.3), (-hy+.1013, -hy+.8413, 3.3))]
    def stays(P):                        # the floor inside the room with its paint, and the ceiling with its lamps
        c = sum(P, V((0, 0, 0)))/len(P); n = (P[1]-P[0]).cross(P[2]-P[1]); return c.y > -hy+.01 and (max(p.z for p in P) < .02 and n.z >= 0 or c.y > -hy+.1013 and max(p.z for p in P) > 2.76)
    for s in secs:
        lost = set()
        for i, f in enumerate(s.f):
            P = [s.v[j] for j in f]
            if any(all(min(p[q] for p in P) < hi[q]-1e-4 and max(p[q] for p in P) > lo[q]+1e-4 for q in range(3)) for lo, hi, _ in boxes) and not stays(P): lost.add(i)
        out = []; todo = {i: [[s.v[j].copy() for j in s.f[i]]] for i in lost}
        for lo, hi, by in boxes:
            for i in todo:
                rest = []
                for P in todo[i]:
                    if i in s.uvs:       # screens and pictures stay whole
                        c = sum(P, V((0, 0, 0)))/len(P); (out.append(([p+by for p in P], i, s.uvs[i])) if all(lo[q] <= c[q] <= hi[q] for q in range(3)) else rest.append(P)); continue
                    if all(lo[q]-1e-4 <= p[q] <= hi[q]+1e-4 for p in P for q in range(3)): out.append(([p+by for p in P], i, None)); continue
                    parts, q = escape.carve(P, lo, hi); rest += parts
                    if q: out.append(([p+by for p in q], i, None))
                todo[i] = rest
        out += [(P, i, s.uvs.get(i)) for i, r in todo.items() for P in r]
        keep = [i for i in range(len(s.f)) if i not in lost]; new = {j: n for n, j in enumerate(keep)}; f, m, c, sm = ([z[i] for i in keep] for z in (s.f, s.m, s.c, s.s)); uv = {new[i]: u for i, u in s.uvs.items() if i in new}
        for P, i, u in out:
            if u: uv[len(f)] = u
            n = len(s.v); s.v += P; f.append(list(range(n, n+len(P)))); m.append(s.m[i]); c.append(s.c[i]); sm.append(False)
        s.f, s.m, s.c, s.s, s.uvs = f, m, c, sm, uv
