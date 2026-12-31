"""Furnished rooms of the tower that give up a corner to stairs T. The furniture that stood there moves along with the wall; the shaft gets a wall of its own, lead-quilted in the shelters.
build_room.py uses it with DOOR=<room id>, corridors.py for what the room loses, build_rooms.py for the lamps."""
SHAFT = (-9.6, -6.4, 184.96)            # port and starboard face and forward face of the walls round the shaft; aft it reaches to the corridor
NOTCH = {                               # room id: in room space x of both sides and y of the end of what is lost
    '06TC02': (1.58, 4.78, -1.19), '07TC02': (2.72, 5.92, -.59), '08TC02': (4.16, 8., .01), '09TC03': (5.14, 8., .61), '09TC02': (-8., -6.74, 7.)}
LAMPS = {'06TC02': {1: (.6, -4.2, 2.6)}, '07TC02': {1: (1.3, -3.2, 2.6)}, '08TC02': {1: (2.6, -3.2, 2.6)}, '09TC03': {3: (4.4, -4.7, 2.6)}}      # lamps that would hang in the shaft
SPOTS = {'06TC02': {'desk': (3.88, .15, 0)}, '07TC02': {'desk': (1.38, -3.46, 0), 'storm clock': (1.98, -1.46, 0)}, '08TC02': {'desk': (2.82, -3.16, 0), 'storm clock': (3.42, -1.16, 0)}}      # where to stand at the desk and the clock, for placing.py
def lamps(i, L):
    """the lamp list of build_rooms.py, in Bevy's axes, with those moved"""
    return [{**q, 'at': [p[0], p[2], -p[1]]} if (p := LAMPS.get(i, {}).get(k)) else q for k, q in enumerate(L)]
def carve_out(i, model, secs, s, col):
    from coreroom import M, V, UP, PAINT, SKIN, BLK, CEIL, box, cbox
    import carve
    x0, x1, y1 = NOTCH[i]; HX, HY = model.HX, model.HY; n = sum(carve.cut(q, M(), (x0, -HY-1, -.8), (x1, y1, 4.2)) for q in secs); shelter = hasattr(model, 'quilt')
    c, dado, trim = (model.CREAMY, model.NAVYS, model.TANG_) if shelter else ((.62, .68, .67), model.DEEP, model.CORAL); z = .46 if shelter else 1.04; e = .08
    for lo, hi, f in (((x0, -HY), (x0+e, min(y1, HY)), (-1, 0)), ((x1-e, -HY), (x1, min(y1, HY)), (1, 0)), ((max(x0+e, -HX), y1-e), (min(x1-e, HX), y1), (0, 1))):
        if f[1] == 0 and not -HX < (lo[0] if f[0] < 0 else hi[0]) < HX or f[1] and y1 > HY: continue
        cx, cy, w, d = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2, hi[0]-lo[0], hi[1]-lo[1]; g = lambda t: (cx+f[0]*(e/2+t/2), cy+f[1]*(e/2+t/2)); k = lambda t: (t, d) if f[0] else (w, t)
        box(s, (cx, cy, 1.68), (w, d, 3.36), SKIN, c); cbox(col, (*lo, 0), (*hi, 3.36))
        for t, za, zb, cc in ((.024, 0, z, dado), (.044, z-.005, z+.045, trim), (.04, 0, .10, BLK)): box(s, (*g(t), (za+zb)/2), (*k(t), zb-za), PAINT, cc)
    print('notch', i, 'faces cut', n)
