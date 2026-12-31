"""Stairs T of decks 6 to 10, as built in the 3D model: what the shaft costs the rooms beside it and what it brings. For A-839, A-800 and the life safety plans."""
import functools, arch_data as A
from sheet import *
CORE = 'Port'; DECKS = tuple(sorted(A.MODEL[CORE]['stops'], reverse=True)); FOOT = DECKS[-1]
def shaft(): return next(b for n, k, b in DK[DECKS[0]].shaft if n == CORE)
@functools.lru_cache(None)
def built():
    """dict(box, x, on = metres from its door on deck 10 to stairs Q, loss = [(deck height, room, type, m2 lost with the wall, m2 left)], walk = {deck height: (longest from a door now, from a corner now, rooms over from a corner, longest from a door with T closed, rooms over then)})"""
    import networkx as nx, json; b = shaft(); full = {r['id']: G_poly(r).area for r in json.load(open(f'{G.SRC}/deck_plan.json'))['rooms'] if r.get('cut')}; o = dict(box=b, x=b.centroid.x, loss=[(z, r.id, r.type, full[r.id]-r.fp.area, r.fp.area) for z in DECKS for r in DK[z].rooms if r.id in full], walk={}); L = A.life()
    for z in DECKS: now, c = L[z]['now'], L[z]['corner']; s = next(q for q in L[z]['shut'] if q[0] == 'Stairs T'); o['walk'][z] = (max(v[0] for v in now.values()), max(v[0] for v in c.values()), sum(v[0] > 60 for v in c.values()), s[1], s[3])
    w = A.Walk(FOOT); t = next(k for k, v in w.stair.items() if v == 'Stairs T'); dq = nx.single_source_dijkstra_path_length(w.g, t); o['on'] = min(v for k, v in dq.items() if w.stair.get(k) == 'Stairs Q'); return o
def G_poly(r): return Polygon([(p[0], -p[2]) for p in r['footprint']])
if __name__ == '__main__':
    import sheet as K; K.load(); A.trim(); o = built(); print(o['box'].bounds, 'on to Q', round(o['on'], 1)); [print(DK[z].no, *l) for z, *l in o['loss']]; [print(DK[z].no, v) for z, v in o['walk'].items()]
