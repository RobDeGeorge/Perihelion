"""What stands behind the walls of the big halls, for the uprights of S-155: writes schedules/A_hall_walls.csv.   python arch_walls.py
Every wall is felt every 2 m along and every 4 m up: a line goes out at a right angle until it meets a deck with rooms or corridors, a stair or lift, another hall or the hull. Stretches with the same thing behind become one row."""
import csv, json, math, os, functools, collections, numpy as np, geom as G, arch_data as A, halls, arch_routes as RT, arch_tanks as TK
from sheet import *; from shapely.geometry import box, LineString, Point, Polygon; from shapely.ops import unary_union
H, C, F, P, O, X, E_ = halls.GARDEN, halls.HOLD, halls.FAB, halls.PLANT, halls.OXY, halls.HEAT, halls.ENGINE; FAR = 1200.; DEEP = 30.
HALLS = [('Garden', (-H['hx'], H['y0'], H['hx'], H['y1']), H['z0'], H['z1'], ('garden',), ()),
    ('Main cargo hold', (-C['hx'], C['y0'], C['hx'], C['y1']), C['z0'], C['z1'], ('cargo',), (('port', 'rail of crane 2 at x -44.0, z 15.2, 2.0 m from the wall, brackets to the wall'), ('starboard', 'rail of crane 1 at x 44.0, z 15.2, 2.0 m from the wall, brackets to the wall'))),
    ('Fabrication hall', (-F['hx'], F['y0'], F['hx'], F['y1']), F['z0'], F['z1'], ('fab',), (('bow', 'rail of both cranes at y 189.9, z 18.6, 1.1 m from the wall'), ('stern', 'rail of both cranes at y 155.1, z 18.6, 1.1 m from the wall'))),
    ('Engine hall, starboard', (E_['x0'], E_['y0'], E_['x1'], E_['y1']), E_['z0'], E_['z1'], ('engine_s',), ()), ('Engine hall, port', (-E_['x1'], E_['y0'], -E_['x0'], E_['y1']), E_['z0'], E_['z1'], ('engine_p',), ()),
    *[(f'Heat exchanger hall, {n}, {s}', (min(k*X['x0'], k*X['x1']), X[n][0], max(k*X['x0'], k*X['x1']), X[n][1]), X['z0'], X['z1'], (f'heat_{s[0]}',), ()) for k, s in ((1, 'starboard'), (-1, 'port')) for n in ('fore', 'aft')],
    ('Engine plant, upper', (-P['hx'], P['y0'], P['hx'], P['y1']), *P['up'], ('plant_u',), (('bow', 'crane beam at y -393.3, x -18 to 18, z 46.3, hangs from the roof'), ('stern', 'crane beam at y -416.7, x -18 to 18, z 46.3, hangs from the roof'))), ('Engine plant, lower', (-P['hx'], P['y0'], P['hx'], P['y1']), *P['low'], ('plant_l',), ()),
    ('Oxygen room, upper', (-O['hx'], O['y0'], O['hx'], O['y1']), *O['up'], ('oxy_u',), ()), ('Oxygen room, lower', (-O['hx'], O['y0'], O['hx'], O['y1']), *O['low'], ('oxy_l',), ())]
def sides(b): x0, y0, x1, y1 = b; return (('bow', 1, y1, 1, x0, x1), ('stern', 1, y0, -1, x0, x1), ('port', 0, x0, -1, y0, y1), ('starboard', 0, x1, 1, y0, y1))          # name, axis across the wall, place, way out, along from and to
@functools.lru_cache(None)
def spaces(): return [(q['name'].lower()+(', '+dict(S='starboard', P='port')[q['side']] if q['side'] else ''), q['floor'], q['top'], Polygon(q['outline'])) for q in json.load(open(os.path.join(TK.SHIP, 'space_plan.json')))]
@functools.lru_cache(None)
def solid(z, me):
    """[(name, outline)] of all that is behind walls at one level"""
    o = [(n, g) for n, a, b, g in spaces() if a <= z+2 < b and n != me]; d = DK.get(z, None)
    if me.startswith('heat'): o += [('spar of the aft pylon, S-147, 8.8 m, fills the gap to the other bay', box(min(k*X['x0'], k*X['x1']), X['aft'][1], max(k*X['x0'], k*X['x1']), X['fore'][0])) for k in (1, -1)]
    if d is not None: o.append((f'deck {d.no}, rooms and corridors', unary_union([d.plate, *[r.fp for r in d.rooms]])))
    return o+[(f'{k.split()[0]} {n}'.replace('stair', 'stairs'), b) for n, k, b, a, e, st in G.shafts() if a <= z <= e]
@functools.lru_cache(None)
def hull(z): return unary_union([Polygon(q.exterior) for q in polys(G.hull(z))])
def feel(z, me, ax, at, out, t):
    """first thing on a line out from a point of the wall at one level, and its distance: closer than 1.4 m counts as touching, that is the wall itself"""
    p, q = ((at+out*.05, t), (at+out*FAR, t)) if ax == 0 else ((t, at+out*.05), (t, at+out*FAR)); l = LineString([p, q]); a = Point(p); r = []
    for n, g in solid(z, me):
        i = g.intersection(l)
        if not i.is_empty and i.length > .3: r.append((a.distance(i), n))
    h = hull(z); i = h.boundary.intersection(l); r.append((a.distance(i) if h.contains(a) and not i.is_empty else 0., "hull")); r.sort(); return r[0] if r[0][0] <= DEEP else (DEEP, f'empty space, more than {DEEP:.0f} m')
def runs(b, z0, z1, me):
    out = []
    for s, ax, at, o, a0, a1 in sides(b):
        T = np.arange(a0+1, a1, 2.); lev = [z for z in range(int(math.floor(z0/4)*4), int(z1), 4) if z+4 > z0]; cells = []
        for z in lev:
            k = 0; f = [feel(z, me, ax, at, o, t) for t in T]; key = [q[1] for q in f]
            while k < len(T):
                j = k
                while j+1 < len(T) and key[j+1] == key[k]: j += 1
                cells.append([max(z, z0), min(z+4, z1), T[k]-1, min(T[j]+1, a1), key[k], [q[0] for q in f[k:j+1]]]); k = j+1
        done = []; same = lambda n: n.split(' ')[0] if n.startswith('deck') else n
        for c in cells:          # the same thing one deck lower: one row
            m = next((d for d in done if d[1] == c[0] and same(d[4][-1]) == same(c[4]) and abs(d[2]-c[2]) < 4.1 and abs(d[3]-c[3]) < 4.1 and abs(np.median(d[5])-np.median(c[5])) < 2.5), None)
            if m: m[1] = c[1]; m[2] = min(m[2], c[2]); m[3] = max(m[3], c[3]); m[4].append(c[4]); m[5] += c[5]
            else: done.append([*c[:4], [c[4]], list(c[5])])
        out += [(s, ax, at, *d) for d in done]
    return out
def gates_():
    o = []
    for q in A.gates()+A.more_gates(): any(math.dist(q['p'], s['p']) < .8 for s in o) or o.append(q)
    L = [(q['tag'], q['p'], q['w'], q['h'], q['hall']) for q in o]
    for z in DK:
        for q in A.doors(z):
            p = (*q['q']['p'], z)
            if q['q']['kind'] == 'open' and not any(math.dist(p, s[1]) < 1.6 for s in L): L.append((q.get('tag') or 'opening', p, q['w'], q['h'], ''))
    return L
def names(L):
    d = sorted({int(n.split(',')[0][5:]) for n in L if n.startswith('deck')}); return f'decks {d[0]} to {d[-1]}, rooms and corridors' if len(d) > 1 else L[0]
def rows():
    out = []; GT = gates_()
    for nm, b, z0, z1, mesh, cr in HALLS:
        q = nm.lower().split(', '); me = {'engine plant': f'{q[-1]} engine plant', 'oxygen room': f'{q[-1]} oxygen room', 'heat exchanger hall': f'{q[0]}, {q[-1]}'}.get(q[0], nm.lower())
        if me == 'garden': me = ''
        for s, ax, at, a, c, u, v, what, dist in runs(b, z0, z1, me):
            o = {'bow': 1, 'starboard': 1}.get(s, -1); ax_ = ax
            face = box(at-1.4, u, at+1.4, v) if ax == 0 else box(u, at-1.4, v, at+1.4); T = lambda p: p[1] if ax == 0 else p[0]; lb = 'y' if ax == 0 else 'x'
            g = [f'{t} {w:.2f} x {h:.2f} at {lb} {T(p):.1f}, z {p[2]:.1f}' for t, p, w, h, k in GT if (face.contains(Point(p[:2])) or (k and any(n.split('_')[0] == k.split('_')[0] for n in mesh) and 0 < o*(p[ax_]-at) < 4.5 and u <= T(p) <= v)) and a-.5 <= p[2] < c]
            r = [f'refuge R{i} at {lb} {T(q["p"]):.1f}, z {q["p"][2]:.1f}, {"in the wall, "+("6.2" if q["room"] == 8 else "3.4")+" x 2.3 behind it" if q["wall"] else "cabin"}' for i, q in RT.refuges() if face.contains(Point(q['p'][:2])) and a-.5 <= q['p'][2] < c]
            g = [v for k, v in {v.split(' at ')[1]: v for v in reversed(g)}.items()][::-1]
            out.append([nm, s, 'x' if ax == 0 else 'y', f'{at:.2f}', f'{a:.1f}', f'{c:.1f}', lb, f'{u:.1f}', f'{v:.1f}', names(what), f'{0. if min(dist) < 1.4 else min(dist):.1f}', f'{0. if np.median(dist) < 1.4 else np.median(dist):.1f}', '; '.join(g+r), galleries(mesh, z0, ax, at, a, c, u, v), '; '.join(t for w, t in cr if w == s)])
    return out
@functools.lru_cache(None)
def floors(n):
    """[(height, outline)] of all level places of a hall over 15 m²"""
    m = TK.mesh(n); t = m.triangles; N = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); L = np.maximum(np.linalg.norm(N, axis=1), 1e-9); z = t[:, :, 2]; by = collections.defaultdict(list)
    for q in t[(N[:, 2] > .95*L) & (np.ptp(z, axis=1) < .05)]: g = Polygon(q[:, :2]); g.area > .005 and by[round(float(q[0, 2]), 1)].append(g.buffer(.02))
    return [(z, g) for z, v in by.items() for g in polys(unary_union(v)) if g.area > 15]
def galleries(mesh, zf, ax, at, a, c, u, v):
    """walkways of the hall within 1.2 m of this piece of wall, not its floor: height and length on the wall"""
    l_ = LineString([(at, u), (at, v)]) if ax == 0 else LineString([(u, at), (v, at)]); s = collections.defaultdict(list)
    for n in mesh:
        for z, g in floors(n):
            if max(a, zf+1.9) <= z < c-1.9 or (z == a and z > zf+1.9): s[z].append(g.buffer(1.2))
    return '; '.join(f'z {z:.1f}: {k:.0f} m of {abs(v-u):.0f}' for z, k in ((z, l_.intersection(unary_union(q)).length) for z, q in sorted(s.items())) if k > 4)
HEAD = ['hall', 'wall', 'axis', 'at_m', 'z_from', 'z_to', 'along', 'from_m', 'to_m', 'behind', 'free_depth_min_m', 'free_depth_middle_m', 'doors_openings_refuges', 'galleries', 'cranes']
def write():
    R = rows()
    with open(os.path.join(HERE, 'schedules/A_hall_walls.csv'), 'w', newline='') as f: w = csv.writer(f); w.writerow(HEAD); w.writerows(R)
    return R
if __name__ == '__main__':
    load(); R = write(); print(len(R)); [print(' | '.join(map(str, r))) for r in R]
