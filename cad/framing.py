"""Where every frame, beam and pillar stands: worked out from the plan, so it follows the rooms. frame(z) -> one deck's steel. Used by steel.py for the sheets, the schedule and the 3D lines."""
import functools; from sheet import *; import struct_calc as Q; from shapely.strtree import STRtree
def hits(p, o, g, far):
    """distance from p along o to the first edge of g, or None"""
    x = LineString([p, np.add(p, np.multiply(o, far))]).intersection(g.boundary); return None if x.is_empty else Point(p).distance(x)
def chord(p, o, g):
    """the part of the line through p along o that lies in g and holds p"""
    L = LineString([np.subtract(p, np.multiply(o, 200)), np.add(p, np.multiply(o, 200))]).intersection(g); L = [q for q in getattr(L, 'geoms', [L]) if q.geom_type == 'LineString']; q = min(L, key=lambda q: q.distance(Point(p)), default=None); return None if q is None or q.distance(Point(p)) > .02 else [np.array(c) for c in (q.coords[0], q.coords[-1])]
TANKS = {'Tank room': 30., 'Water plant': Q.TANK_EQ['Water plant'], 'Recycling plant': Q.TANK_EQ['Recycling plant']}      # kPa. Tank rooms: 3 m of water over the whole floor. Plants: one tank in the middle of the span, 12 kPa beside it, as an even load with the same moment
def live(r): return TANKS.get(r.type) or (TYPES[r.type]['live'] if r.type in TYPES else 5.)
from basis import TYPES
@functools.lru_cache(None)
def frame(z):
    """dict(frames=[(kind, point on the hull, inward direction, room)], beams=[(mark, a, b, room, span)], girders, pillars, edge=[(a, b)] outer wall lines, short=[rooms no beam can span])"""
    d = DK[z]; H = G.hull(z); hull = unary_union([Polygon(p.exterior) for p in polys(H)]); out = dict(frames=[], beams=[], girders=[], pillars=[], edge=[], odd=[], cut={})
    for r in d.rooms:
        if r.area in ('Hangar', 'Bridge') and r.h > 5: out['odd'].append(r.id); continue
        ext = []
        for a, b in r.edges:
            n = math.dist(a, b)
            if n < .9: continue
            t = (b-a)/n; o = np.array((-t[1], t[0])); m = (a+b)/2; o = -o if r.fp.contains(Point(m+o*.05)) else o; g = hits(m+o*.02, o, hull, 3.2)
            if g is None or d.hall.distance(Point(m+o*.4)) < .15 or any(q is not r and q.fp.contains(Point(m+o*.7)) for q in d.rooms): continue
            ext.append((a, b, t, o, n))
        lv = live(r)
        for a, b, t, o, n in ext:
            W = sorted(float(np.dot(np.array(w)-a, t)) for w in r.wins if LineString([a, b]).distance(Point(w)) < 1.9 and -.1 < np.dot(np.array(w)-a, t) < n+.1); ph = (W[0]-.8) % 1.6 if W else (n/2) % 1.6; ks = [ph+1.6*i for i in range(int((n-ph)/1.6)+1) if .25 < ph+1.6*i < n-.25]; end = [-.15, n+.15]
            for i, u in enumerate([end[0], *ks, end[1]]):
                p = a+t*u+o*.02; g = hits(p, o, hull, 3.6)
                if g is not None: out['frames'].append(('WF1' if u in end or (n > 6.5 and i % 3 == 0) else 'F1', p+o*g, -o, r.id))
            out['edge'].append((a+o*.3, b+o*.3))
    # The floor rests on the walls of the deck BELOW: beams span its rooms. Where nothing is designed below, the walls of this deck are repeated underneath
    side = lambda q: q[1] > 0; lo_ = DK.get(z-4); has = {k: lo_ is not None and any(side(r.fp.centroid.coords[0]) == k for r in lo_.rooms) for k in (True, False)}      # forward (True) and aft are two buildings: each asks for itself whether there are rooms below
    own = {k for k in (True, False) if not has[k] and any(side(r.fp.centroid.coords[0]) == k for r in d.rooms)}; pl = unary_union([d.plate, *[r.fp for r in d.rooms if r.h < 5]]); T_ = STRtree([r.fp for r in d.rooms]); room_ = hull.buffer(-.12).difference(unary_union([*[b for _, _, b in d.shaft], *[g.buffer(.1) for g in d.ducts], Polygon()]))
    for r in [r for k in (True, False) for r in (lo_.rooms if has[k] else d.rooms) if side(r.fp.centroid.coords[0]) == k]:
        if r.area in ('Hangar', 'Bridge') and r.h > 5: continue
        if r.fp.intersection(pl).area < .5: continue
        lv = max([live(d.rooms[i]) for i in T_.query(r.fp) if d.rooms[i].fp.intersection(r.fp).area > .1*r.fp.area] or [5.])
        W = r.wins; L_ = [(a, b) for a, b in r.edges if math.dist(a, b) > .9]
        if W: e = min(L_, key=lambda e: LineString(e).distance(Point(W[0])))
        else: q = r.fp.minimum_rotated_rectangle.exterior.coords; k = max(range(2), key=lambda i: math.dist(q[i], q[i+1])); e = (np.array(q[k]), np.array(q[k+1]))
        t = (e[1]-e[0])/math.dist(*e); o = np.array((-t[1], t[0])); c = np.array(r.fp.centroid.coords[0]); us = [float(np.dot(np.array(q)-c, t)) for q in r.fp.exterior.coords]; lo, hi = min(us), max(us); ph = float(np.dot(np.array(W[0])-c, t))-.8 if W else (lo+hi)/2
        for half, u in [(k % 2, ph+.8*k) for k in range(-120, 121) if lo+.25 < ph+.8*k < hi-.25]:
            L = LineString([c+t*u-o*80, c+t*u+o*80]).intersection(r.fp.buffer(.15, join_style=2)).intersection(room_)
            for q in getattr(L, 'geoms', [L]):
                if q.geom_type != 'LineString' or q.length < .9 or q.intersection(pl).length < .4: continue
                a, b = (np.array(x) for x in (q.coords[0], q.coords[-1])); s = q.length; B = Q.pick_beam(s, lv); n = 1
                while B is None: n += 1; B = Q.pick_beam(s/n, lv)
                if half and B[1] > 1: continue                         # only the long spans get a beam every 0.80 m
                out['beams'].append((B[0].name, a, b, r.id, s/n)); half or [out['pillars'].append((a+(b-a)*k/n, r.id, n)) for k in range(1, n)]; n > 1 and out['cut'].__setitem__(r.id, max(out['cut'].get(r.id, (0, 0, 0)), (s, n, lv)))
    out['own'] = own; hw = hull.exterior if hull.geom_type == 'Polygon' else unary_union([p.exterior for p in polys(hull)]); fr_ = unary_union([Point(f_[1]) for f_ in out['frames']] or [Point(1e4, 1e4)]).buffer(1.9)
    out['bare'] = {k: (round(w_.difference(fr_).length), round(w_.length)) for k in (True, False) if (w_ := hw.intersection(box(-400, 0 if k else -900, 400, 900 if k else 0))).length > 1 and any(side(q.fp.centroid.coords[0]) == k for q in d.rooms)}      # hull line without a frame, and all of it
    # one frame where two rooms meet; pillars only at every second beam, girders between them
    F = []; pts = {}
    for f in sorted(out['frames'], key=lambda f: f[0] != 'WF1'):
        k = (round(f[1][0]/.5), round(f[1][1]/.5))
        if any(math.dist(f[1], q[1]) < .55 for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for q in pts.get((k[0]+i, k[1]+j), [])): continue
        pts.setdefault(k, []).append(f); F.append(f)
    out['frames'] = F; by = {}
    for p, r, n in out['pillars']: by.setdefault(r, []).append(p)
    out['pillars'] = []
    for r, P in by.items():
        P = np.array(P); used = np.zeros(len(P), bool)
        for i in range(len(P)):                                       # follow each line of points 1.6 m apart
            if used[i]: continue
            ln_ = [i]; used[i] = True
            while True:
                d_ = np.linalg.norm(P-P[ln_[-1]], axis=1); d_[used] = 9; j = int(d_.argmin())
                if d_[j] > 2.3: break
                ln_.append(j); used[j] = True
            a_ = min(range(len(ln_)), key=lambda i: sum((P[ln_[i]]-P[ln_].mean(0))**2)*-1); ln_ = sorted(ln_, key=lambda j: float(np.dot(P[j]-P[ln_[a_]], P[ln_].mean(0)-P[ln_[a_]]))); k_ = ln_[::2]+([ln_[-1]] if len(ln_) % 2 == 0 else []); out['pillars'] += [(P[j], r) for j in k_]; out['girders'] += [('PG1', P[i], P[j], r) for i, j in zip(k_, k_[1:])]
    # beams under corridors, across them
    for lower, p, w, c in [(True, *q) for q in (lo_.paths if lo_ else [])]+[(False, *q) for q in d.paths]:
        q = list(p)+(p[:1] if c else [])
        for a, b in zip(q, q[1:]):
            a, b = np.array(a, float), np.array(b, float); n = np.linalg.norm(b-a)
            if n < 1 or has[side((a+b)/2)] != lower: continue
            t = (b-a)/n; o = np.array((-t[1], t[0]))
            for i in range(int(n/1.6)): u = a+t*(1.6*i+.8+(n % 1.6)/2); pl.contains(Point(u)) and room_.contains(LineString([u-o*w/2, u+o*w/2])) and out['beams'].append(('DB1', u-o*(w/2+.15), u+o*(w/2+.15), '', w+.3))
    return out
def slab(z):
    """the deck plate where it runs on under walls and ducts: decks 23 and 24 are one plate from ring to ring, with the garden's floor in it, less the cargo wells and the freight lift"""
    d = DK[z]; pl = unary_union([d.plate, *[r.fp for r in d.rooms if r.h < 5]])
    if z not in (0, -4): return pl
    import halls as HA; h = HA.HOLD; ring = [Polygon(q.exterior) for q in polys(d.hall) if q.centroid.y > 100]; f = next(q for q in HA.SPACES if q['name'] == 'Freight lift')
    cut = [box(*sorted((s*h['wx0'], s*h['wx1']))[:1], h['wy'][0], sorted((s*h['wx0'], s*h['wx1']))[1], h['wy'][3]) for s in (1, -1)] if z == 0 else []
    return unary_union([pl, *ring]).difference(unary_union([*cut, box(f['x'][0], f['y'][0], f['x'][1], f['y'][1])]))
def tie(z):
    """of the lines square to the hull at the frames, the part that runs through deck steel to the other side without a break"""
    d = DK[z]; pl = slab(z).difference(unary_union([b for _, _, b in d.shaft] or [Polygon()])).buffer(.02); n = ok = 0; hull = unary_union([Polygon(p.exterior) for p in polys(G.hull(z))])
    for k, p, o, r in frame(z)['frames'][::3]:
        a = np.array(p)+o*1.9; q = LineString([a, a+o*400]).intersection(hull); q = min(getattr(q, 'geoms', [q]), key=lambda g: g.distance(Point(a)), default=None)
        if q is None or q.length < 4: continue
        n += 1; e = np.array(q.coords[-1]); full = LineString([a, a+o*max(1, q.length-4)]); ok += full.difference(pl).length < .5
    return ok/max(1, n)
def aligned(z):
    """part of the web frames that stand within 0.4 m of a web frame one deck down, measured along the wall"""
    if z-4 not in DK: return None
    lo = [(np.array(p), o) for k, p, o, r in frame(z-4)['frames'] if k == 'WF1']; up = [(np.array(p), o) for k, p, o, r in frame(z)['frames'] if k == 'WF1']; g = lambda p, o: min((abs(float(np.dot(q-p, (-o[1], o[0])))) for q, o2 in lo if np.linalg.norm(q-p) < 3 and np.dot(o, o2) > .95), default=9); return sum(g(p, o) < .4 for p, o in up)/max(1, len(up))
def lean(p, o, ups):
    """(height, way inwards) to which a frame follows the hull over its storey: it ends where the hull steps back, under the roof there"""
    way = []
    for h, g in ups: way.append((h, 0. if g.contains(Point(*(p-o*.02))) else hits(p-o*.02, o, g, 60)))          # 0: upright, or the hull gets wider
    for h, d in way:
        if d is not None and d <= 1.3*h+.05 and all(e is None or e > 3 or e-d*k/h < .3 for k, e in way if k < h): return h, d          # e over 3 m: that cut through the model has a gap
    return (4., 0.) if not ups else (.5, 0.)
def lines():
    """the steel as straight lengths in 3D for the website, in the form of route.run"""
    import route; out = []; H_ = {b.name: (b.h/1000, max(.1, getattr(b, 'bf', 150)/1000)) for b in Q.DB}
    for z in DK:
        f = frame(z); ups = [(h, unary_union([Polygon(p.exterior) for p in polys(G.hull(z+h))])) for h in (4., 3.9, 3., 2., 1., .5)] if z < 88 else []
        for k, p, o, r in f['frames']:
            p, o = np.array(p), np.array(o); h, d = lean(p, o, ups)
            if h < 1: continue          # the hull steps back at this floor: no frame above it
            a = p+o*.285; b = a+o*d; out.append(route.run('Hull frame '+k, r, [(*a, z), (*b, z+h)], .25 if k == 'WF1' else .15, .32, n=[round(float(v), 3) for v in o]))
        for m, a, b, r, s in f['beams']: out.append(route.run('Deck beam '+m, r, [(*a, z-Q.FINISH-H_[m][0]/2), (*b, z-Q.FINISH-H_[m][0]/2)], H_[m][1], H_[m][0]))
        for m, a, b, r in f['girders']: out.append(route.run('Girder under pillars', r, [(*a, z-Q.FINISH-.2), (*b, z-Q.FINISH-.2)], .28, .4))
        for p, r in f['pillars']: out.append(route.run('Pillar', r, [(*p, z-4), (*p, z-.6)], dia=.22))
    import struct_out as SO
    for z0, z1 in (SO.O['low'], SO.O['up']):
        for x, k in SO.frames(): g = SO.OW1 if k == 'OW1' else SO.OW2; y = SO.YW+g.h/2e3; out.append(route.run('Wall frame '+k, 'OXY', [(x, y, z0), (x, y, z1)], g.bf/1e3, g.h/1e3, n=[0., 1.]))
    return route.write('S', out)
if __name__ == '__main__':
    load()
    for z in sorted(DK, reverse=True): f = frame(z); print(DK[z].no, 'frames', len(f['frames']), 'WF1', sum(q[0] == 'WF1' for q in f['frames']), 'beams', {m: sum(b[0] == m for b in f['beams']) for m in ('DB1', 'DB2', 'DB3', 'DB4', 'DB5', 'DB6')}, 'pillars', len(f['pillars']), 'girders', len(f['girders']), 'edge', round(sum(math.dist(*e) for e in f['edge'])), 'odd', f['odd'], 'own', f['own'], 'cut', f['cut'], 'bare', f['bare'], 'tie', round(tie(z), 2))
