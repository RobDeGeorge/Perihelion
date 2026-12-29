"""Architectural sheets.   usage: python arch.py [sheet numbers...]   -> pdf/A.pdf"""
import sheet as K; from sheet import *
import basis as B, areas; from areas import STATS
from collections import Counter
def deck_sheet(no, z, nm, c, pdf):
    d = DK[z]; s, ax, sc = deck_view(no, f'Floor plan, deck {d.no}', z, nm, c, back=False); con = s.con
    b2 = T2(con).bounds; dim(ax, (b2[0], b2[1]), (b2[2], b2[1]), -9, 7); dim(ax, (b2[2], b2[1]), (b2[2], b2[3]), -9, 7)
    for q in ('S', 'A', 'F', 'P'):                                                    # room widths along each wall
        for r in d.rooms:
            if r.shaped or r.area in ('Hangar', 'Bridge') or r.id[3] != q or not c.contains(r.fp.centroid) or sc > 250: continue
            f = [np.array(p)+r.out*SKIN for p in list(r.fp.exterior.coords)[:2]]; a, e = map(t2, f); o = t2(r.out); v = np.subtract(e, a); off = 3.5 if (-v[1]*o[0]+v[0]*o[1]) > 0 else -3.5; dim(ax, a, e, off, 5)
    n = [r for r in d.rooms if c.contains(r.fp.centroid)]; k = Counter(r.type for r in n); q = STATS[z]; wk = q['walk']
    y = s.notes([f'#Deck {d.no} rooms']+[f'{b_} x {a}' for a, b_ in k.most_common()]+[f'{sum(r.fp.area for r in n):,.0f} m² in {len(n)} rooms on this sheet']); y = s.key([(WALLC, WALLC, None, 'Wall'), ('#cfe8f7', GLAZ, None, 'Window, 0.90 wide, sill 1.25, head 2.60'), ('w', '#c0392b', None, 'Sliding door, shown shut'), (HALLC, '#b9b39f', None, 'Corridor, 2.60 high'), (FURN, '#8d979f', None, 'Furniture (scales to 1:250)'), *([(DUCTC, '#8a8175', None, 'Closed duct shaft, empty for now')] if d.duct.area > 1 else []), ('#f4f0ea', '#c9bfae', '////', 'Inside the hull, nothing designed yet')], y-4)
    L_ = ['#Whole deck', f"Hull {q['hull']:,.0f} m²", f"Rooms {q['rooms']:,.0f} m², corridors {q['halls']:,.0f} m²", f"Nothing designed yet {q['free']:,.0f} m² ({100*q['free']/q['hull']:.0f}%)"]
    by = {r.id: r for r in d.rooms}; wk = [w for w in wk or [] if c.contains(by[w[1]].fp.centroid)]
    if q['duct'] > 1: L_.append(f"Of that, closed duct shafts {q['duct']:,.0f} m²")
    if wk: L_ += ['#Way out', f'Furthest walk from a room door to the nearest stair: {wk[0][0]:.0f} m, from {wk[0][1]}', f'Stairs: {wk[0][2]}'+(' (a building would need at least two)' if wk[0][2] < 2 else '')]
    s.notes(L_, y-4); s.save(pdf)
def room_kinds():
    """one furnished example of every room type that has a 3D model"""
    seen = {}
    for z in sorted(DK, reverse=True):
        for r in DK[z].rooms: r.at and r.area != 'Hangar' and seen.setdefault(r.type, r)
    return sorted(seen.items(), key=lambda q: q[0])
def room_sheet(no, kind, pdf):
    r = dict(room_kinds())[kind]; n = sum(q['type'] == kind for q in G.D['rooms'])
    if 1:
        a = r.at; inv = lambda g: affinity.rotate(affinity.translate(g, -a['at'][0], a['at'][2]), -math.degrees(a['yaw']), origin=(0, 0)); d = r.deck; fp = inv(r.fp); b = fp.bounds; w, h = b[2]-b[0], b[3]-b[1]; sc = next(k for k in (20, 25, 50, 75, 100) if (w+2.2)*1000/k < 628 and (h+3)*1000/k < 440); s = Sheet(no, kind, sc, f'Typical of {n}. Drawn from {r.id}' if n > 1 else r.id, where=(r.deck.z, r.fp))
        ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc); near = r.fp.buffer(1.7, join_style=2); draw(ax, inv(d.hall.intersection(near)), HALLC, 'none', 0, 1); draw(ax, inv(d.wall_cut.intersection(near)), WALLC, 'none', 0, 4); [draw(ax, inv(g), '#cfe8f7', GLAZ, .18, 4.1) for g in d.glaz if g.intersects(r.fp.buffer(.3))]; draw(ax, inv(r.fp), 'w', 'none', 0, 1.2)
        low = b[1]; W_, F = G.items(r); [draw(ax, inv(p), FURN, '#66727c', .18, 3) for p in sorted(F, key=lambda p: -p.area)]; [draw(ax, inv(p), WALLC, 'none', 0, 3.5) for p in W_]
        for q in d.doors:
            if q.get('poly') is not None and q.get('room') == r.id: g = inv(q['poly']); draw(ax, g, 'w', '#c0392b', .25, 4.2); gb = g.bounds; low = min(low, gb[1]); dim(ax, (gb[0], gb[1]), (gb[2], gb[1]), -8, 7)
        dim(ax, (b[0], low), (b[2], low), -19, 9); dim(ax, (b[2], b[1]), (b[2], b[3]), -16, 9)
        if kind != 'Bridge':
            xs = sorted(inv(Point(p)).x for p in r.wins); xs = [b[0], *xs, b[2]]; [dim(ax, (p, b[3]+SKIN), (q, b[3]+SKIN), 6, 6.5) for p, q in zip(xs, xs[1:]) if r.wins and q-p > .15]
        s.t(VX, 572, 'Windows are dimensioned to their centres', 7, c='#5d6a75') if kind != 'Bridge' and r.wins else None; s.bar(36, 22, sc)
        s.notes([f'#{kind}', f'Floor area {r.fp.area:.1f} m²', f'Clear size {w:.2f} x {h:.2f} m', f'Room height {r.h:.2f} m' if kind != 'Bridge' else f'Ceiling height {r.h:.2f} m', f'Windows {len(r.wins)}, each 0.90 x 1.35 m, sill at 1.25 m' if r.wins else 'No windows: this room is inside the ship' if kind != 'Bridge' else 'Glazing is one continuous band', f'Door {r.door[1]:.2f} m wide, {DOOR_H} m high' if r.door else '', 'Furniture is drawn from the shapes players bump into, so rounded items look square.', 'Loose items with no collision are left out.', 'Rooms: '+', '.join(q['id'] for q in G.D['rooms'] if q['type'] == kind)], size=8.6, width=44); s.save(pdf)

if __name__ == '__main__':
    K.load(); areas.stats(); J = [(no, deck_sheet, (no, z, nm, c)) for no, z, nm, c in deck_sheets('A', 100)]
    J += [(f'A-2{i+1:02d}', room_sheet, (f'A-2{i+1:02d}', kind)) for i, (kind, r) in enumerate(room_kinds())]
    K.run('A', 'Architectural', J)
