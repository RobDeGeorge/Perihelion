"""Routing kit: the corridors as a network that ducts, pipes and trays follow, in the lanes of basis.LANES.
    N = net(z)                       networkx graph of the corridor centre lines of a deck. Nodes are (x, y) in ship metres, edges carry `length`
    N.graph['tap'][room id]          the node where a room's branch leaves the corridor (opposite its door)
    T = tree(z, sources, targets)    shortest routes from the sources (room ids) to the targets: a directed graph; T.graph['serves'][node] = nearest source;
                                     accumulate(T, {room id: value}) puts on every edge the sum of what is downstream: T[a][b]['q']
    u_side(a, b), lane_line(a, b, u), lane_poly(a, b, lane)    where a lane lies in plan
    run(system, tag, pts, w=, h= or dia=, **more), write(discipline, runs)    3D routes -> cad/routes/<discipline>.json (clash check, website)
A distance u across a corridor is positive to starboard, or towards the bow in corridors that run across the ship."""
import os, json, math, functools, collections, numpy as np, networkx as nx, basis as B, geom as G; from geom import *; from sheet import DK, HERE, load
AREA_OF = lambda r: 'fwd' if r.fp.centroid.y > 100 else 'aft'      # the two ends of the ship are separate systems on every deck; the spine joins them
_r = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2))
def u_side(a, b):
    """unit vector of +u for a corridor segment a-b"""
    d = np.subtract(b, a)/math.dist(a, b); n = np.array((d[1], -d[0])); return n if n[0]*1.0+n[1]*.577 > 0 else -n
def lane_line(a, b, u): n = u_side(a, b)*u; return tuple(np.add(a, n)), tuple(np.add(b, n))
def lane_poly(a, b, lane, w=None):
    """footprint of a lane, or of something w wide in the middle of it"""
    u0, u1, _, _ = B.LANES[lane]; m = (u0+u1)/2; w = w or u1-u0; n = u_side(a, b); return Polygon([np.add(a, n*(m-w/2)), np.add(b, n*(m-w/2)), np.add(b, n*(m+w/2)), np.add(a, n*(m+w/2))])
def door_point(r):
    """where a room's services come in: over its door, or the middle of a room without one"""
    return np.array(r.door[0]) if r.door else np.array(r.fp.exterior.interpolate(r.fp.exterior.project(r.c)).coords[0]) if r.area == 'Hangar' else np.array(r.c.coords[0])
@functools.lru_cache(None)
def net(z):
    load(); d = DK[z]; L = []
    for p, w, c in d.paths: L.append(LineString([*p, p[0]] if c else p))
    U = unary_union(L); segs = [s for s in getattr(U, 'geoms', [U])]; tap = {}; cut = collections.defaultdict(list)
    for r in d.rooms:
        if not segs: break
        p = Point(door_point(r)); i = min(range(len(segs)), key=lambda i: segs[i].distance(p)); s = segs[i]; k = s.project(p); tap[r.id] = _r(s.interpolate(k).coords[0]); cut[i].append(k)
    g = nx.Graph(z=z)
    for i, s in enumerate(segs):
        ks = sorted({0., s.length, *cut[i], *[s.project(Point(c)) for c in s.coords]}); P = [_r(s.interpolate(k).coords[0]) for k in ks]
        for a, b in zip(P, P[1:]): a != b and g.add_edge(a, b, length=math.dist(a, b))
    ends = [n for n in g if g.degree(n) == 1]                      # paths that stop short of the one they meet are joined up
    for n in ends:
        for a, b in list(g.edges):
            if n in (a, b): continue
            s = LineString([a, b])
            if s.distance(Point(n)) < 1.4 and not nx.has_path(g, n, a) or 0 < s.distance(Point(n)) < .06: m = _r(s.interpolate(s.project(Point(n))).coords[0]); g.remove_edge(a, b); [g.add_edge(p, q, length=math.dist(p, q)) for p, q in ((a, m), (m, b), (n, m)) if p != q]; break
    g.graph['tap'] = tap; return g
def tree(z, sources, targets):
    g = net(z); tap = g.graph['tap']; S = {tap[s]: s for s in sources if s in tap}; T = nx.DiGraph(z=z, serves={}, tap=tap, targets=[]); D, P = nx.multi_source_dijkstra(g, set(S), weight='length')
    for t in targets:
        n = tap.get(t)
        if n not in P: T.graph.setdefault('unreached', []).append(t); continue
        T.graph['serves'][t] = S[P[n][0]]; T.graph['targets'].append(t); T.add_node(n)
        for a, b in zip(P[n], P[n][1:]): T.add_edge(a, b, length=math.dist(a, b))
    T.graph['dist'] = {t: D[tap[t]] for t in T.graph['targets']}; return T
def accumulate(T, value, key='q'):
    """sum of value[room id] downstream, on every edge; at a source node T.nodes[n][key] is the total"""
    here = collections.Counter()
    for t in T.graph['targets']: here[T.graph['tap'][t]] += value.get(t, 0)
    for n in reversed(list(nx.topological_sort(T))): here[n] += 0; tot = here[n]+sum(T[n][m][key] for m in T.successors(n)); T.nodes[n][key] = tot; [T[p][n].__setitem__(key, tot) for p in T.predecessors(n)]
    return T
def runs_of(T):
    """edges joined into straight runs with the same key values: [(points, edge data)]; handy for drawing one tag per run"""
    out = []; seen = set()
    for a, b in nx.topological_sort(nx.line_graph(T)) if T.number_of_edges() else []:
        if (a, b) in seen: continue
        pts = [a, b]; seen.add((a, b)); q = T[a][b]
        while True:
            n = pts[-1]; s = [m for m in T.successors(n) if (n, m) not in seen]
            if len(s) != 1 or T.out_degree(n) != 1 or T[n][s[0]] and any(T[n][s[0]].get(k) != q.get(k) for k in q if k != 'length'): break
            seen.add((n, s[0])); pts.append(s[0])
        out.append((pts, q))
    return out
def run(system, tag, pts, w=None, h=None, dia=None, **more):
    """one straight or bent length in 3D: pts = [(x, y, z of its middle, absolute)], sizes in metres outside, insulation included"""
    return dict(sys=system, tag=tag, pts=[[round(float(v), 3) for v in p] for p in pts], **({'d': round(dia, 3)} if dia else {'w': round(w, 3), 'h': round(h, 3)}), **more)
def write(disc, runs):
    os.makedirs(f'{HERE}/routes', exist_ok=True); json.dump(runs, open(f'{HERE}/routes/{disc}.json', 'w'), separators=(',', ':')); return len(runs)
if __name__ == '__main__':
    load()
    for z in sorted(DK, reverse=True):
        g = net(z); c = [len(q) for q in nx.connected_components(g)]; tap = g.graph['tap']; ahu = [r.id for r in DK[z].rooms if r.type == 'Air handling room']; T = tree(z, ahu, [r.id for r in DK[z].rooms if r.id not in ahu]) if ahu else None
        far = [r.id for r in DK[z].rooms if r.id in tap and Point(tap[r.id]).distance(Point(door_point(r))) > 2.2]; print(DK[z].no, 'nodes', len(g), 'parts', c, 'far taps', far[:6], 'AHR', len(ahu), 'unreached', T and T.graph.get('unreached'), 'worst run', T and T.graph['dist'] and round(max(T.graph['dist'].values())))
