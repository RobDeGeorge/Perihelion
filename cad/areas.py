"""Floor areas and walking distances of every deck, shared by the disciplines."""
import os, math, pickle, hashlib, numpy as np, networkx as nx, geom as G; from geom import *
from sheet import DK
def walk(d):
    """[(furthest walk from any room door to the nearest stair, that room, stairs)] for each block of the deck"""
    if d.hall.is_empty: return None
    from shapely.prepared import prep; g = nx.Graph(); st = .5; pr = prep(d.hall.buffer(-.35)); x0, y0, x1, y1 = d.hall.bounds; I = {(i, j) for i in range(int((x1-x0)/st)+1) for j in range(int((y1-y0)/st)+1) if pr.contains(Point(x0+i*st, y0+j*st))}
    for i, j in I:
        for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if (i+a, j+b) in I: g.add_edge((i, j), (i+a, j+b), weight=st*math.hypot(a, b))
    A = np.array(list(I)); near = lambda p: tuple(A[np.argmin(((A*st+(x0, y0)-np.array(p))**2).sum(1))]); src = {near(q['p']) for q in d.doors if q['kind'] == 'stair'}
    if not src: return None
    D = nx.multi_source_dijkstra_path_length(g, src); out = []
    for c in nx.connected_components(g):                                            # one entry per block that can be walked round without leaving the deck
        v = [(D[k], q['room']) for q in d.doors if q['kind'] == 'room' for k in [near(q['p'])] if k in c and k in D]; n = sum(q['kind'] == 'stair' and near(q['p']) in c for q in d.doors)
        if v and n: out.append((*max(v), n))
    return sorted(out, reverse=True) or None
STATS = {}
def stats():
    """fills and returns STATS: floor areas and the walk to the stairs, by level"""
    if STATS: return STATS
    key = hashlib.sha1(open(f'{G.SRC}/deck_plan.json', 'rb').read()+open(__file__, 'rb').read()+open(G.__file__, 'rb').read()).hexdigest()[:12]; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'.areas_{key}.pkl')
    if os.path.exists(f): STATS.update(pickle.load(open(f, 'rb'))); return STATS
    for z in range(-72, 132, 4):
        h = G.hull(z); d = DK.get(z); u = d.plate if d else Polygon(); zs = {}
        if z == -60: h = unary_union([h, *[r.fp for r in d.rooms]]); u = unary_union([u, *[r.fp for r in d.rooms]])
        fr = h.difference(u) if not u.is_empty else h
        for n, b in G.zone_boxes(z): a = fr.intersection(b).area; a > 1 and zs.__setitem__(n, a)
        STATS[z] = dict(hull=h.area, rooms=sum(r.fp.area for r in d.rooms) if d else 0, halls=d.hall.area if d else 0, cores=sum(b.area for _, _, b in d.shaft) if d else 0, free=fr.area, duct=d.duct.area if d else 0, zones=zs, walk=walk(d) if d else None)
    pickle.dump(STATS, open(f, 'wb')); return STATS
