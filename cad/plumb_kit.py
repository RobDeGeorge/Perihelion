"""Shared by plumb.py and fire.py: pipe data, hydraulics, positions in the wet lane, room entries, equipment packing, text that keeps clear of other text.
All pipe sizes are in mm, flows in L/s, pressures in kPa, lengths in m unless said otherwise."""
import math, functools, collections, numpy as np, networkx as nx
import sheet as K, route as R, basis as B, geom as G
from sheet import *
from shapely.strtree import STRtree
# ---- pipe: DN -> (outside, wall). Stainless press pipe EN 10312 to DN 100, above that EN 10217-7
SS = {10: (12, 1.), 15: (15, 1.), 18: (18, 1.), 20: (22, 1.2), 25: (28, 1.2), 32: (35, 1.5), 40: (42, 1.5), 50: (54, 1.5), 65: (76.1, 2.), 80: (88.9, 2.), 100: (108., 2.), 125: (139.7, 2.6), 150: (168.3, 2.6)}
ST = {25: (33.7, 3.4), 32: (42.4, 3.6), 40: (48.3, 3.7), 50: (60.3, 3.9), 65: (73., 5.2), 80: (88.9, 5.5), 100: (114.3, 6.), 125: (139.7, 6.6), 150: (168.3, 7.1), 200: (219.1, 8.2)}   # steel, schedule 40 pattern, for sprinklers
ID = lambda dn, t=SS: t[dn][0]-2*t[dn][1]
NU, RHO = 1.0e-6, 998.
def vel(q, dn, t=SS): return q/1000/(math.pi*(ID(dn, t)/1000)**2/4)
def grad(q, dn, t=SS, nu=NU):
    """friction, kPa/m, Darcy-Weisbach with Swamee-Jain"""
    if q <= 0: return 0.
    d = ID(dn, t)/1000; v = vel(q, dn, t); re = v*d/nu; f = 64/re if re < 2300 else .25/math.log10(1.5e-6/3.7/d+5.74/re**.9)**2; return f*RHO*v*v/2/d/1000
def size(q, dns=(15, 18, 20, 25, 32, 40, 50, 65, 80, 100, 125, 150), vmax=None, gmax=.6, least=15):
    """smallest size inside the speed limit of the basis and gmax kPa/m"""
    vmax = vmax or B.PIPE_V[1]
    for dn in dns:
        if dn >= least and vel(q, dn) <= vmax and grad(q, dn) <= gmax*(3 if dn <= 20 else 1.5 if dn <= 25 else 1): return dn
    raise ValueError(f'no pipe for {q} L/s')
def hazen(q_lpm, d_mm, c=120.):
    """Hazen-Williams, bar/m, q in L/min, d in mm (NFPA 13 metric form)"""
    return 6.05e5*abs(q_lpm)**1.85/(c**1.85*d_mm**4.87)
# ---- the wet lane, shared by height with M: M 3.08 to 3.34, P and F 2.86 to 3.06
LANE = B.LANES['wet']; PF_Z, M_Z = (2.86, 3.06), (3.08, 3.34)
M_FLOW = -.828                # M's branches of the chilled water flow come up from under the return main at u -.79: where the row is narrow enough it ends before them
INSUL = dict(cw=13, hw=30, hwr=20, spr=0, vac=0, cond=9, air=0, o2=0, n2=0, mist=0)
NAME = dict(cw='domestic cold water', hw='domestic hot water', hwr='hot water return', vac='vacuum drain', cond='condensate', air='compressed air', o2='oxygen', n2='nitrogen', ma='medical air', mv='medical vacuum', feed='cold feed to the reactor housing', soil='soil, pumped', raw='filtered water and brine between the plants', prod='product water', tst='tested water', vent='vent to the air plant', irr='irrigation water', fil='fire reserve transfer', gd='garden and crop drain, pumped', spr='sprinkler', mist='water mist')
COL = dict(cw='#1f6fd0', hw='#d0301c', hwr='#e07b18', vac='#6a3d9a', cond='#1b9aa5', air='#3f7f2f', o2='#c2188b', n2='#5b5b5b', ma='#8a6d00', mv='#a0522d', feed='#1f6fd0', soil='#7a4a1e', raw='#7a4a1e', prod='#0b8f6a', tst='#5b8f0b', vent='#8b8b3a', irr='#2a9d8f', fil='#c01818', gd='#7a4a1e', spr='#c01818', mist='#b0208f')
ABB = dict(cw='CW', hw='HW', hwr='HWR', vac='VD', cond='CD', air='CA', o2='O2 ', n2='N2 ', ma='MA', mv='MV', feed='CF', soil='SD', raw='RW', prod='PW', tst='TW', vent='VT', irr='IR', fil='FR', gd='GD', spr='SP', mist='WM')
def od(sy, dn): return ((ST if sy == 'spr' else SS)[dn][0]+2*INSUL.get(sy, 0))/1000
RIDERS = ('fil', 'gd', 'vent', 'soil', 'raw', 'raw2', 'prod', 'tst', 'cond', 'irr', 'feed', 'air', 'mist', 'mv', 'ma', 'o2', 'n2')
def slots(sz):
    """sz = {system: DN}: where each pipe runs in its half of the wet lane -> {system: (u, z of the middle above the deck)}. Outermost: sprinkler. Small pipes lie beside the row, or ride above it on the same hangers, never above the vacuum main, which needs its height for the lifts.
    A pipe with its rider is at most 0.145 m high where it can be, so that the pair keeps its order when it goes to its half of a crossing. The strip next to the return main stays free: where the row is too wide for that, the hot return rides too. Raises if they do not fit"""
    ROW = [s for s in ('spr', 'vac', 'cw', 'hw', 'hwr', 'fil') if s in sz and (s != 'fil' or sz[s] >= 100)]; W = LANE[1]-LANE[0]; why = None; W1 = M_FLOW-LANE[0]; w = sum(od(s, sz[s]) for s in ROW); most = min((W-w)/(len(ROW)+1), .03)
    if most < .009: raise ValueError(f'wet lane is full: {sz} needs {w+.009*(len(ROW)+1):.3f} m of {W:.2f}')
    for high, caps, u1, up in ((.145, (.03, .02, .012, .009), M_FLOW, False), (.2005, (.02, .009), M_FLOW, False), (.2005, (.02, .012, .009), M_FLOW, True), (.145, (.03, .02, .012, .009), LANE[1], False), (.2005, (.03, .02, .009), LANE[1], False)):
        row = [s for s in ROW if s != 'hwr' or not up]; w = sum(od(s, sz[s]) for s in row); most = min((W-w)/(len(row)+1), .03)
        for gap in [c for c in caps if c <= min(most, (u1-LANE[0]-w)/(len(row)+1))] or ([most] if u1 == LANE[1] else []):
            u = LANE[0]+gap; out = {}; free = []
            for s in row:
                d = od(s, sz[s]); out[s] = (u+d/2, PF_Z[0]+d/2); u += d+gap
                if s != 'vac': free.append([out[s][0]-d/2-gap/2, out[s][0]+d/2+gap/2, PF_Z[0]+d+.008])
            if u1-u > .02: free.append([u, u1-.005, PF_Z[0]])
            for s in sorted((s for s in (*RIDERS, 'hwr') if s in sz and s not in out), key=lambda s: -od(s[:3] if s == 'raw2' else s, sz[s])):
                d = od(s[:3] if s == 'raw2' else s, sz[s]); F = sorted((f for f in free if f[1]-f[0] >= d+.004 and f[2]+d <= PF_Z[0]+high), key=lambda f: (f[2]+d, f[0]))
                if not F: why = f'no place in the wet lane for {s} DN {sz[s]} with {sz}'; break
                f = F[0]; out[s] = (f[0]+.002+d/2, f[2]+d/2); f[0] += d+.008
            else: return out
    raise ValueError(why)
# ---- lines along corridors
def _isect(p, d, q, e):
    c = d[0]*e[1]-d[1]*e[0]
    if abs(c) < .02: return None
    t = ((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/c; return (p[0]+d[0]*t, p[1]+d[1]*t)
def lane_ends(T, uf, weight='q'):
    """{(a, b): (P, Q)} the line at distance u (a number, or a function of the edge) for every edge, mitred with its neighbours so that pipes meet at the corners"""
    U = T.to_undirected() if T.is_directed() else T; out = {}
    for a, b in T.edges:
        ux = uf if not callable(uf) else uf(a, b); L = list(R.lane_line(a, b, ux)); d = np.subtract(b, a)/math.dist(a, b)
        for i, (n, o) in enumerate(((a, b), (b, a))):
            best = None
            for m in U.neighbors(n):
                if m == o: continue
                e = np.subtract(m, n)/math.dist(m, n); s = abs(d[0]*e[1]-d[1]*e[0])
                if s < .02: best = None; break
                q = U[n][m].get(weight, 0) or 0
                if best is None or q > best[0]: best = (q, m, e)
            if best: p = _isect(L[i], d, R.lane_line(n, best[1], ux if not callable(uf) else uf(n, best[1]))[0], best[2]); L[i] = p if p and math.dist(p, L[i]) < 3 else L[i]
        out[a, b] = (tuple(map(float, L[0])), tuple(map(float, L[1])))
    return out
def on_line(p, a, b):
    a, b, p = map(np.array, (a, b, p)); d = b-a; t = max(0, min(1, np.dot(p-a, d)/max(1e-9, np.dot(d, d)))); return tuple(a+d*t)
def entry(r):
    """(point on the corridor wall over the door, unit vector into the room, unit vector along the wall)"""
    p = R.door_point(r).astype(float)
    if r.door is None: v = np.array(r.c.coords[0])-p; n = np.linalg.norm(v); return p, (v/n if n > .5 else np.array((1., 0))), np.array((0, 1.))
    e = min(r.edges, key=lambda e: LineString(e).distance(Point(p))); t = (e[1]-e[0])/np.linalg.norm(e[1]-e[0]); n = np.array((-t[1], t[0])); q = np.array(on_line(p, *e)); n = n if r.fp.buffer(.01).contains(Point(q+n*.3)) else -n; return p, n, t
def axes(r):
    """(origin, u along the longest wall, v across it, size u, size v) of the smallest box round a room"""
    c = np.array(r.fp.minimum_rotated_rectangle.exterior.coords[:4]); a, b = c[1]-c[0], c[3]-c[0]
    if np.linalg.norm(a) < np.linalg.norm(b): a, b = b, a
    return c[0], a/np.linalg.norm(a), b/np.linalg.norm(b), float(np.linalg.norm(a)), float(np.linalg.norm(b))
def rect(c, u, w, d):
    """box centred on c, w along u and d across"""
    u = np.array(u, float); v = np.array((-u[1], u[0])); c = np.array(c, float); return Polygon([c-u*w/2-v*d/2, c+u*w/2-v*d/2, c+u*w/2+v*d/2, c-u*w/2+v*d/2])
def door_zone(r, d=1.1):
    if r.door is None: return Polygon()
    p, n, t = entry(r); return Polygon([p-t*(r.door[1]/2+.1)-n*.5, p+t*(r.door[1]/2+.1)-n*.5, p+t*(r.door[1]/2+.1)+n*(d+.4), p-t*(r.door[1]/2+.1)+n*(d+.4)])
def pack(r, items, taken=(), aisle=.9, step=.15, zone=None):
    """puts equipment in a room: items = [(tag, w, d, height)], biggest first along the walls; every item keeps `aisle` free in front of it (aisles may share). -> {tag: (polygon, height)}; raises if it does not fit"""
    fp = (zone or r.fp).buffer(-.10); used = list(taken); keep = [door_zone(r)]; out = {}; rings = [np.array(p.exterior.coords) for p in polys(fp)]; dp = Point(R.door_point(r))
    for tag, w, d, h in sorted(items, key=lambda q: -q[1]*q[2]):
        best = None; busy = unary_union(used+keep); hard = unary_union(used)
        def test(c, u, inn):
            nonlocal best
            g = rect(c, u, w, d)
            if not fp.buffer(.02).contains(g) or g.intersection(busy).area > 1e-4: return
            f = affinity.translate(g, *(inn*(d/2+aisle/2))); front = rect(np.array(c)+inn*(d/2+aisle/2), u, w, aisle)
            if hard.intersection(front).area > .02 or front.difference(r.fp.buffer(.12)).area > .05: return
            s = -Point(c).distance(dp)*.05+(0 if not used else min(g.distance(q) for q in used)*.6)
            if best is None or s < best[0]: best = (s, g, front)
        for ring in rings:
            for a, b in zip(ring, ring[1:]):
                L = math.dist(a, b)
                if L < w: continue
                u = (b-a)/L; n = np.array((-u[1], u[0])); n = n if fp.contains(Point((a+b)/2+n*.2)) else -n
                for s in np.arange(w/2, L-w/2+1e-6, step): test(a+u*s+n*d/2, u, n)
        if best is None:                                            # free standing rows
            o, u, v, lu, lv = axes(r)
            for i in np.arange(w/2+.1, lu-w/2, step*1.5):
                for j in np.arange(d/2+.1, lv-d/2, step*1.5): test(o+u*i+v*j, u, v); test(o+u*i+v*j, u, -v)
        if best is None: raise ValueError(f'{tag} ({w} x {d}) does not fit in {r.id} {r.type}')
        used.append(best[1]); keep.append(best[2]); out[tag] = (best[1], h)
    return out
def parts(r):
    """a room divided by its full-height partitions, door gaps closed: [polygon], biggest first"""
    W, _ = G.items(r)
    if not W: return [r.fp]
    w = unary_union(W).buffer(.02).intersection(r.fp.buffer(-.25)); w = unary_union([w, *[p for p in W if p.buffer(.3).intersects(w)]]); w = w.buffer(.75, join_style=2).buffer(-.72, join_style=2) if not w.is_empty else w; q = [p for p in polys(r.fp.difference(w.buffer(0), grid_size=1e-3)) if p.area > 1.5]; return sorted(q, key=lambda p: -p.area) or [r.fp]
# ---- text that keeps clear
class Placer:
    """keeps labels off each other: collects the text already in a view, then finds the first free place out of several"""
    def __init__(s, sh, ax):
        s.sh, s.ax = sh, ax; s.used = []; s.x, s.y = ax.get_position().x0*sh.W, ax.get_position().y0*sh.H; s.ox, s.oy = ax.get_xlim()[0], ax.get_ylim()[0]; s.rn = sh.f.canvas.get_renderer(); s.lost = []
        p = ax.get_position(); s.lim = box(p.x0*sh.W, p.y0*sh.H, p.x1*sh.W, p.y1*sh.H)
        for t in ax.texts: s.used.append(s.ext(t))
    def ext(s, t):
        b = t.get_window_extent(s.rn); k = 25.4/s.sh.f.dpi; return box(b.x0*k-.15, b.y0*k-.15, b.x1*k+.15, b.y1*k+.15)
    def mm(s, p): return (s.x+(p[0]-s.ox)/s.ax.mm, s.y+(p[1]-s.oy)/s.ax.mm)
    def mark(s, p, r):
        """a symbol at p (view metres) of radius r mm that text must keep off"""
        x, y = s.mm(p); s.used.append(box(x-r, y-r, x+r, y+r))
    def free(s, g): return s.lim.contains(g) and not any(g.intersects(q) for q in s.used)
    def _box(s, p, m, mm, rot):
        L = m.split('\n'); w = max(map(len, L))*mm*.86; h = mm*1.45*len(L); x, y = s.mm(p); g = box(x-w/2, y-h/2, x+w/2, y+h/2); return affinity.rotate(g, rot, origin=(x, y)) if rot else g
    def put(s, spots, m, mm=1.8, c=INK, rot=0, lead=None, must=False, **k):
        """spots = view points to try in turn. lead = point to join to with a thin line when the text is away from it"""
        for i, p in enumerate(spots):
            q, a = (p, rot) if len(p) == 2 else (p[:2], p[2]); g = s._box(q, m, mm, a)
            if s.free(g):
                s.used.append(g.buffer(.15)); label(s.ax, *q, m, mm, c, z=12, rotation=a, rotation_mode='anchor', **k); 
                if lead is not None: s.ax.plot([lead[0], q[0]], [lead[1], q[1]], c=c, lw=.35, zorder=11)
                return True
        s.lost.append(m); return False
    def around(s, p, rs=(3, 5, 7, 10, 14, 18), n=12):
        """view points on circles of rs mm round p"""
        return [(p[0]+r*s.ax.mm*math.cos(t), p[1]+r*s.ax.mm*math.sin(t)) for r in rs for t in [2*math.pi*i/n for i in range(n)]]
def text_angle(a, b):
    v = np.subtract(b, a); an = math.degrees(math.atan2(v[1], v[0])); return (an+90) % 180-90
def riser_ids(z):
    d = DK[z]; return [r.id for r in d.rooms if r.type in ('Wet riser', 'Aft riser')]
def by_id():
    return {r.id: r for d in DK.values() for r in d.rooms}
def ordered(): return sorted((z for z in DK if DK[z].rooms), reverse=True)      # deck 29 has only the lift lobby of the vehicle hold: P-216 and F-206
CHECKS = []
def check(ok, what, value=''):
    """every rule that is tested is kept, so the check sheets can print it; a failed one stops the script"""
    CHECKS.append((what, str(value), 'yes' if ok else 'NO'))
    if not ok: raise AssertionError(f'{what}: {value}')
def overlaps(s):
    """text on text on a finished sheet, for my own checking"""
    s.f.canvas.draw(); rn = s.f.canvas.get_renderer(); T = [(t, t.get_window_extent(rn)) for a in s.f.axes for t in a.texts if t.get_text().strip()]; B_ = [box(b.x0+1, b.y0+1, b.x1-1, b.y1-1) if b.width > 2 and b.height > 2 else Point(b.x0, b.y0) for _, b in T]; tr = STRtree(B_); bad = []
    for i, g in enumerate(B_):
        for j in tr.query(g):
            if j > i and g.intersection(B_[j]).area > .15*min(g.area, B_[j].area)+1e-9 and T[i][0].get_rotation() % 90 == 0 and T[j][0].get_rotation() % 90 == 0: bad.append((T[i][0].get_text()[:24], T[j][0].get_text()[:24]))
    return bad
def finish(s, pdf):
    if __debug__ and K.sys.argv[1:]:
        o = overlaps(s); o and print('TEXT OVER TEXT', s.no, len(o), o[:6])
    s.save(pdf)
