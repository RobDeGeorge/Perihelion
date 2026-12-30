"""Option for the owner to decide, not part of the design: a stair for decks 6 to 9 at the aft end of the tower. Stairs Q (decks 10 to 14) cannot go up, because the aft corridors of decks 7 to 9 run over their shaft.
So this one stands forward of those corridors, comes down to deck 10 and leaves there through a passage that ends beside stairs Q. The place is searched: least room lost, no door of a room taken if possible."""
import math, functools, numpy as np, basis as B, arch_data as A
from sheet import *
NAME = 'T'; IN_W, IN_L, W3, PW = 2.60, 4.55, .30, 1.50; DECKS = (68, 64, 60, 56); FOOT = 52          # clear stair, wall, clear width of a passage; decks 6 to 9, the foot on deck 10
WEIGH = {'Small store': 1, 'Quiet room': 1.5, 'Pump room': 2, 'Tank room': 1.5, 'Storm shelter': 2, 'Power room': 3}
aft = lambda z, x: min((g for g in polys(DK[z].hall.intersection(box(x-PW/2, 160, x+PW/2, 199))) if g.bounds[3]-g.bounds[1] < 3), key=lambda g: g.bounds[1], default=None)          # the corridor at the aft end of the ring
def fits(x):
    """the option with its middle at x, or None: dict(x, box, decks = {z: dict(way, wall, at, loss)}, cost)"""
    y0 = max((aft(z, x).bounds[3] for z in DECKS if aft(z, x)), default=0)+W3; b = box(x-IN_W/2, y0, x+IN_W/2, y0+IN_L); out = b.buffer(W3, join_style=2); r = dict(x=x, box=b, out=out, decks={}, cost=0.)
    for z in (*DECKS, FOOT):
        c = aft(z, x); d = DK[z]
        if c is None or any(s.buffer(W3).intersects(out.buffer(-.01)) for n, k, s in d.shaft): return None
        y = c.bounds[3]; way = box(x-PW/2, y, x+PW/2, y0+.01); all_ = unary_union([out, way.buffer(W3, join_style=2)]).difference(d.hall); L = []
        if any(s.intersects(way.buffer(W3)) for n, k, s in d.shaft) or not G.hull(z).buffer(-SKIN).covers(out) or out.intersection(d.hall).area > .01 or any(g.intersection(all_).area > .05 for g in d.ducts): return None
        for q in d.rooms:
            a = q.fp.intersection(all_).area
            if a < .05: continue
            if q.type not in WEIGH: return None
            door = any(e['poly'].buffer(.1).intersects(all_) for e in d.doors if e.get('room') == q.id); L.append((q.id, q.type, a, q.fp.area, door)); r['cost'] += a*WEIGH[q.type]+60*door
        r['decks'][z] = dict(way=way, wall=all_.difference(b).difference(way), at=(x, y-.6), loss=L)
    return r
@functools.lru_cache(None)
def option():
    c = [q for x in np.arange(-24, 24.01, .1) for q in [fits(round(float(x), 2))] if q]; o = min(c, key=lambda q: (round(q['cost']), abs(q['x']+12.8))); o['walk'] = {}
    for z in DECKS:
        w = A.Walk(z, [o['decks'][z]['at']]); q = w.out(True); c_ = A.corners(z, w, True); n = A.life()[z]; o['walk'][z] = tuple((max(v[0] for v in s.values()), sum(v[0] > B.WALK_MAX for v in s.values())) for s in (n['now'], n['corner'], q, c_))
    w = A.Walk(FOOT, [o['decks'][FOOT]['at']]); import networkx as nx; dq = nx.single_source_dijkstra_path_length(w.g, next(iter(w.new))); o['on'] = min(v for k, v in dq.items() if w.stair.get(k) == 'Stairs Q')
    o['loss'] = [(z, *l) for z in o['decks'] for l in o['decks'][z]['loss']]; return o
if __name__ == '__main__':
    import sheet as K; K.load(); A.trim(); o = option(); print(o['x'], [round(v, 2) for v in o['box'].bounds], round(o['cost']), 'on to Q', round(o['on'], 1)); [print(DK[z].no, l) for z, *l in o['loss']]; [print(DK[z].no, [(round(a, 1), n) for a, n in v]) for z, v in o['walk'].items()]
