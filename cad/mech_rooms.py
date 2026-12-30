"""Puts plant into the real room polygons with its service space, and finds the place of every room unit.   pack(polygon, door, items) -> places or a list of what does not fit"""
import math, functools, numpy as np, basis as B, route as R, mech_model as MM; from shapely.geometry import Polygon, Point, LineString, box; from shapely import affinity; from shapely.ops import unary_union; from shapely.prepared import prep; from sheet import DK
def item(tag, name, L, W, H, front=.9, end=0., back=0., wall=False, kg=0): return dict(tag=tag, name=name, L=L, W=W, H=H, front=front, end=end, back=back, wall=wall, kg=kg)
def shape(it, x, y, an, flip):
    """(body, service space): the front is along the length L, the end space at one end"""
    L, W = it['L'], it['W']; s = -1 if flip & 1 else 1; e = -1 if flip & 2 else 1; f = box(-L/2, min(s*W/2, s*(W/2+it['front'])), L/2, max(s*W/2, s*(W/2+it['front']))); parts = [f] if it['front'] else []
    if it['end']: parts.append(box(min(e*L/2, e*(L/2+it['end'])), -W/2, max(e*L/2, e*(L/2+it['end'])), W/2))
    if it['back']: parts.append(box(-L/2, min(-s*W/2, -s*(W/2+it['back'])), L/2, max(-s*W/2, -s*(W/2+it['back']))))
    g = lambda q: affinity.translate(affinity.rotate(q, an, origin=(0, 0)), x, y); return g(box(-L/2, -W/2, L/2, W/2)), g(unary_union(parts)) if parts else Polygon()
def pack(fp, door, items, step=.25, tries=6, seed=0, margin=.12, sidewall=True):
    """greedy with several orders; bodies keep margin to walls, service space stays inside the room and free of bodies (service spaces may share floor)"""
    room = fp.buffer(-margin); pr, pf = prep(room), prep(fp.buffer(.02)); rnd = np.random.default_rng(seed); e = list(fp.exterior.coords); ang = []
    for a, b in zip(e, e[1:]):
        if math.dist(a, b) > 1.6: k = round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180, 1); [ang.append(q) for q in (k, (k+90) % 180) if all(min(abs(q-o), 180-abs(q-o)) > 2 for o in ang)]
    keep = Polygon()
    if door is not None: keep = Point(door).buffer(1.25)
    x0, y0, x1, y1 = fp.bounds; best = None; order = list(range(len(items)))
    pts = [(x, y) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step) if fp.contains(Point(x, y))]; edge = fp.exterior
    cache = {}
    import shapely as sh; PT = np.array(pts); proom, pfull = room, fp.buffer(.02); sh.prepare(proom); sh.prepare(pfull)
    def cand(it):
        k = (it['L'], it['W'], it['front'], it['end'], it['back'])
        if k in cache: return cache[k]
        BB, SS, AN, FL = [], [], [], []
        for an in ang:
            for fl in ((0, 1, 2, 3) if it['end'] else (0, 1)):
                b, s = shape(it, 0., 0., an, fl); bc = sh.get_coordinates(b); sc_ = sh.get_coordinates(s) if not s.is_empty else None; m = np.ones(len(PT), bool); B_ = sh.polygons(bc[None]+PT[:, None]); m = sh.contains_properly(proom, B_) if False else sh.covers(proom, B_)
                if sc_ is not None and s.geom_type == 'Polygon': S_ = sh.polygons(sc_[None]+PT[:, None])
                elif sc_ is not None: S_ = np.array([affinity.translate(s, *q) for q in PT])
                else: S_ = np.array([Polygon()]*len(PT))
                if sc_ is not None: m &= sh.covers(pfull, S_)
                BB.append(B_[m]); SS.append(S_[m]); AN += [an]*int(m.sum()); FL += [fl]*int(m.sum())
        B_ = np.concatenate(BB) if BB else np.array([]); S_ = np.concatenate(SS) if SS else np.array([])
        if len(B_): d = sh.distance(B_, edge)+sh.distance(sh.centroid(B_), edge)*.25; o = np.argsort(d, kind='stable'); r = (d[o], B_[o], S_[o], np.array(AN)[o], np.array(FL)[o])
        else: r = (np.array([]),)*5
        cache[k] = r; return r
    for t in range(tries):
        done = {}; bodies = keep; serv = Polygon(); fail = []
        for i in order:
            hit = None; d_, B_, S_, A_, F_ = cand(items[i])
            if len(d_):
                bb = bodies.difference(keep) if not keep.is_empty else bodies; ok = ~sh.intersects(B_, bodies)
                if not serv.is_empty: j = np.flatnonzero(ok); ok[j] = sh.area(sh.intersection(B_[j], serv)) <= 1e-6
                j = np.flatnonzero(ok); ok[j] = sh.area(sh.intersection(S_[j], bb)) <= 1e-6; j = np.flatnonzero(ok)
                if len(j): q = j[np.argmin(d_[j]+(rnd.uniform(0, .5*t, len(j)) if t else 0))]; hit = (B_[q], S_[q], float(A_[q]), int(F_[q]))
            if hit: done[i] = hit; bodies = unary_union([bodies, hit[0].buffer(.12)]); serv = unary_union([serv, hit[1]])
            else: fail.append(i)
        if best is None or len(fail) < len(best[1]): best = (done, fail)
        if not fail: break
        order = fail+[i for i in order if i not in fail]
    done, fail = best; return [dict(items[i], body=done[i][0], serv=done[i][1], an=done[i][2], flip=done[i][3]) for i in sorted(done)], [items[i] for i in fail]
def ahr_items(u):
    """what stands in the room of one air unit"""
    p = u.tag[5:]; out = [item(u.tag, 'Dedicated air unit, two decks', u.L, u.W, u.H, front=.8 if u.narrow else round(max(1.0, u.W/2+.15), 2), kg=round(u.mass)), item('SCR-'+p, 'CO2 scrubber, two beds', u.scr[0], u.scr[1], u.scr[2], front=.8 if u.narrow else .9, kg=round(u.sorb*2*1.6+250)), item('CP-'+p, 'Control panel', 1.2, .4, 2.0, front=1.07, kg=180)]; return out
def plant_items(D, room):
    q = next((q for q in D.plant.values() if room in q.rooms+q.hp_rooms), None); out = []
    if not q: return out
    big = q.ch_kw
    for c in q.chs:
        if c.room == room: out.append(item(c.tag, f'Chiller {c.kw:.0f} kW', round((3.4+big/1000)/.1)*.1, round((1.3+big/2000)/.1)*.1, 2.2, front=1.07, end=2.6, kg=round(3000+big*4)))
    for c in q.hps:
        if c.room == room: out.append(item(c.tag, f'Heat pump {c.kw:.0f} kW', 2.6, 1.2, 1.9, front=1.07, kg=round(900+c.kw*4)))
    for p in q.pumps_:
        if p.room == room: out.append(item(p.tag, p.name, 1.5 if p.motor > 15 else 1.2, .7 if p.motor > 15 else .55, 1.0, front=.75, kg=round(120+p.motor*18)))
    i = q.rooms.index(room) if room in q.rooms else 9
    if room == q.hp_rooms[0]: out += [item(f'BT-{room[:2]}-1', 'Heating water buffer', 1.2, 1.2, 2.4, front=.6, kg=2300)]
    if room == q.rooms[-1]: out += [item(f'ET-{room[:2]}-1', 'Expansion tank and make-up, chilled water', .9, .9, 2.0, front=.7, kg=700), item(f'ET-{room[:2]}-2', 'Expansion tank and make-up, heating water', .8, .8, 1.8, front=.7, kg=450), item(f'ET-{room[:2]}-3', 'Expansion tank, condenser water', .8, .8, 1.8, front=.7, kg=450)]
    out.append(item(f'CP-{room[:2]}-P{i+1 if i < 9 else len(q.rooms)+1}', 'Control panel', 1.2, .4, 2.0, front=1.07, kg=180)); out.append(item(f'VFD-{room[:2]}-P{i+1 if i < 9 else len(q.rooms)+1}', 'Drives of the pumps', 1.6, .4, 2.0, front=1.07, kg=260)); return out
# ------------------------------------------------ the unit of every room
def frame(r):
    """(point on the corridor centre line, door point, unit vector into the room, unit vector along the wall, distance from the door point to the room)"""
    g = R.net(r.deck.z); t = g.graph['tap'].get(r.id); p = np.array(R.door_point(r), float)
    if t is None: t = tuple(p)
    v = p-np.array(t); n = v/np.linalg.norm(v) if .5 < np.linalg.norm(v) < 2.6 else np.array(r.out, float)
    if r.fp.distance(Point(p+n*.8)) > r.fp.distance(Point(p-n*.8)): n = -n
    return np.array(t, float), p, n, np.array((-n[1], n[0])), r.fp.distance(Point(p))
def big_room(r): return r.type in ('Bridge', 'Flight control') or r.area == 'Hangar'
HALF_B = {'DB5': .130, 'DB6': .230}                   # m, half of the bottom flange of the deep deck beams (struct_calc); their underside is at 3.53
@functools.lru_cache(None)
def _beams(z):
    import framing, collections; o = collections.defaultdict(list)
    for m in framing.frame(z)['beams']: m[0] in HALF_B and o[m[3]].append((LineString([m[1], m[2]]), HALF_B[m[0]]))
    return dict(o)
@functools.lru_cache(None)
def beams(rid):
    """deep deck beams (DB5, DB6, 170 mm below the slab) that hang into the ceiling void of this room: [(line, half width)]. framing.frame(z) names the room below"""
    return [b for z in DK for b in _beams(z).get(rid, [])]
IN0, IN1, IN_B = 3.43, 3.58, 3.52                     # layer of ducts inside a room (COORDINATION.md rule 4): over the ceiling tiles, under the pipes; IN_B = top where a duct crosses under a deep beam
BR_H = dict(s=(.10, .12), r=(.10, .145), e=(.10, .145))   # clear heights of room branches: 146 and 145 outside at most
WALL = .45                                            # m, the ends of the deep beams lie on the corridor wall: a flat piece may begin inside it
FLAT_H = dict(s=IN_B-IN0-2*MM.INS_S-.001, r=IN_B-IN0-.001, e=IN_B-IN0-.001)     # clear height of the flat piece under a deep beam
HANG = (3.42, 3.27)                                   # underside of a room unit: normal, and under deep beams where no place between two of them is wide enough
def room_layout(r, q):
    """places of the room units and lines of the branches -> dict(units=[polygon], s, r, e = (corridor point, room point, width) , diff=[(x, y)], an)"""
    t, p, n, a, y0 = frame(r); an = math.degrees(math.atan2(a[1], a[0])); inn = r.fp.buffer(-.12); out = dict(units=[], diff=[], an=an, n=n, a=a, s=None, r=None, e=None, clash=0, lac=None)
    if q.unit == 'HRU': out['lac'] = None; return out
    if q.unit == 'CRAH': W, H_ = MM.CRAH_SIZES[q.size][2:]
    elif q.unit == 'CAU': W, H_ = MM.CROP_SIZES[q.size][1:]
    else: W, H_ = MM.FCU_SIZES[q.size][1], .65
    pos = []; span = max(3., math.sqrt(r.fp.area)*1.3); far = max(np.dot(np.subtract(c, p), n) for c in r.fp.exterior.coords)
    xm = .35*plus(a) if q.unit == 'FCU' else 0.; xs = sorted(np.arange(-span*2, span*2+.01, .25)+xm, key=lambda v: abs(v-xm)); ys = np.arange(y0+.5+H_/2, far, .5) if q.unit == 'FCU' else np.arange(far-H_/2-.2, y0, -.5); bm = unary_union([l.buffer(w_+.02) for l, w_ in beams(r.id)]) if q.unit == 'FCU' and beams(r.id) else None; out['clash'] = 0; gap = .4 if q.unit == 'FCU' else .15
    def find(turn, avoid):
        for y in ys+(W/2-H_/2 if turn else 0):
            for x in xs:
                c = p+a*x+n*y
                if abs(x) < .2 and q.unit in ('CRAH', 'CAU'): continue
                g = affinity.translate(affinity.rotate(box(-W/2, -H_/2, W/2, H_/2), an+(90 if turn else 0), origin=(0, 0)), *c)
                if inn.contains(g) and all(g.distance(o) > gap for o, *_ in pos) and not (avoid and bm is not None and g.intersects(bm)): return g, x, y
    for k in range(q.n):
        hit = find(0, 1) or (find(1, 1) if bm is not None else None)
        if hit is None and bm is not None: hit = find(0, 0); out['clash'] += hit is not None
        if hit is None: hit = find(1, 0)
        if hit: pos.append(hit)
    out['lac'] = None
    if q.clean:                                                                 # local air cleaner, floor standing, on a wall away from the door
        for y in np.arange(far-.65, y0+.6, -.25):
            for x in xs[::-1]:
                g = affinity.translate(affinity.rotate(box(-.7, -.45, .7, .45), an, origin=(0, 0)), *(p+a*x+n*y))
                if inn.contains(g) and all(g.distance(o) > .2 for o, *_ in pos): out['lac'] = g; break
            if out['lac'] is not None: break
    out['units'] = [g for g, *_ in pos]; out['at'] = [(x, y) for _, x, y in pos]; return out
PREF = dict(s=(.35, 1.32, 1.94, 2.56, 3.18, -1.40, -2.05, -2.70), r=(-.35, -1.40, -2.05, -2.70, -3.35, 1.40, 2.05, 2.70), e=(-.85, -1.28, -1.65, -2.02, -2.40, 1.20, 1.55, 1.90))      # centre of the first, second ... branch, m from the middle of the door (basis.SLOT; the others lie beyond the slots)
def plus(a): return 1 if a[0]+.577*a[1] > 0 else -1     # +1 if the wall vector points to starboard or to the bow
def branches(r, q, lay, br):
    """br = {'s': (n, w, h, v, dp), ..}. Puts every branch into its slot in the corridor wall -> lay['ducts'] = [(kind, number, of, outside width, outside height, m from the door towards starboard or bow, m past the wall)], lay['mir'] = -1 if the row of slots is turned round; returns {'s': [(corridor point, end point, width, damper point)], ..} for the plans"""
    t, p, n, a, y0 = frame(r); reach = abs(np.dot(p-t, n)); g = plus(a); d = a*g; inn = r.fp.buffer(-.05); X = [x for x in np.arange(-12, 12.01, .05) if inn.contains(Point(p+d*x+n*(y0+.3))) and not MM.pond(r.deck.z, Point(p+d*x), .1)] or [0.]; i0 = min(range(len(X)), key=lambda i: abs(X[i])); lo = hi = i0
    while lo > 0 and X[lo]-X[lo-1] < .08: lo -= 1
    while hi < len(X)-1 and X[hi+1]-X[hi] < .08: hi += 1
    xa, xb = X[lo]-.04, X[hi]+.04; best = None; ins = {'s': 2*MM.INS_S}; at = lay.get('at') or []; order = [k for k in 'sre' if br.get(k)]
    for m in (1, -1):
        out = []; bad = 0.
        for k in order:
            n_, w = br[k][0], br[k][1]+ins.get(k, 0.)
            for i in range(n_):
                P = [m*v for v in PREF[k]]; P += sorted(np.arange(xa+w/2, xb-w/2+.001, .05), key=lambda v: abs(v-P[0])); fits = lambda v: xa+w/2-.001 <= v <= xb-w/2+.001 and all(abs(v-o[5]) > (w+o[3])/2+.04 for o in out); s = next((v for v in P if fits(v)), None)
                if s is None: s = min(max(P[0], xa+w/2), xb-w/2) if xb-xa > w else (xa+xb)/2; bad += 3.
                bad += 0 if abs(s-P[i]) < .01 else min(1., abs(s-P[i])); out.append((k, i, n_, round(w, 3), round(br[k][2]+ins.get(k, 0.), 3), round(float(s), 3), round({'s': max(at[0][1]-.33, y0+.2) if at and q.unit == 'FCU' else y0+.6, 'r': y0+.45, 'e': y0+(1.6 if q.unit == 'FCU' else .9)}[k], 3)))
        if best is None or bad < best[0]-.01: best = (bad, m, out)
    lay['flat'] = {}                                                            # {(kind, number): [(from, to)]}: flat pieces under deep beams, m past the wall line
    for k, i, n_, w, h, s, y1 in best[2]:
        q_ = p+d*s; yw = y0-WALL; ln = LineString([q_+n*yw, q_+n*y1]).buffer(w/2, cap_style=2); ys = []
        for b, hw in beams(r.id):
            x = ln.intersection(b.buffer(hw+.02, cap_style=2))
            if x.area > 1e-4: v = [float(np.dot(np.subtract(c, q_), n)) for g_ in getattr(x, 'geoms', [x]) for c in g_.exterior.coords]; ys.append((max(yw, min(v)-.03), min(y1, max(v)+.03)))
        o_ = []
        for u, v in sorted(ys):
            if o_ and u < o_[-1][1]+.15: o_[-1] = (o_[-1][0], max(v, o_[-1][1]))
            else: o_.append((u, v))
        if o_: lay['flat'][(k, i)] = o_
    lay['ducts'] = best[2]; lay['mir'] = best[1]; lay['off'] = best[0]; o = {}
    for k, i, n_, w, h, s, y1 in best[2]: q_ = p+d*s; o.setdefault(k, []).append((q_-n*reach, q_+n*y1, w, q_+n*(y0*.5)))
    return o
def diffusers(r, q, lay):
    """a regular grid of ceiling diffusers over the room, clear of the units"""
    if not q.diff: return []
    e = r.fp.minimum_rotated_rectangle; an = lay['an']; c = e.centroid; g = affinity.rotate(r.fp.buffer(-.55), -an, origin=c); busy = unary_union([affinity.rotate(b.buffer(.35), -an, origin=c) for b in lay['units']]) if lay['units'] else Polygon()
    if g.is_empty: g = affinity.rotate(r.fp.buffer(-.3), -an, origin=c)
    if g.is_empty: return []
    x0, y0, x1, y1 = g.bounds; best = None; n = q.diff
    for nx_ in range(1, n+1):
        for ny in range(1, n+1):
            if nx_*ny < n or nx_*ny > n*2.2+2: continue
            P = [Point(x0+(x1-x0)*(i+.5)/nx_, y0+(y1-y0)*(j+.5)/ny) for i in range(nx_) for j in range(ny)]; P = [p for p in P if g.contains(p) and p.distance(busy) > .02]
            if len(P) < n: continue
            sq = abs(math.log(((x1-x0)/nx_+.1)/((y1-y0)/ny+.1))); s = (sq+.4*(nx_*ny-n), len(P), nx_, P)
            if best is None or s[:3] < best[:3]: best = s
    P = best[3] if best else [g.representative_point()]
    P = sorted(P, key=lambda p: p.distance(g.centroid))[:n] if len(P) > n else P
    out = [affinity.rotate(p, an, origin=c) for p in P]; return [(p.x, p.y) for p in out]
