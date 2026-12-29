"""One DXF per deck, layers by discipline.   usage: python dxf.py"""
import ezdxf; from sheet import *
def dxf(z):
    d = DK[z]; doc = ezdxf.new('R2010', setup=True); doc.units = ezdxf.units.M; ms = doc.modelspace(); [doc.layers.add(n, color=c) for n, c in (('S-HULL', 8), ('A-WALL', 7), ('A-DOOR', 1), ('A-GLAZ', 4), ('A-FURN', 9), ('A-ROOM', 5), ('A-CORR', 3), ('A-DUCT', 33), ('A-STAIR', 6), ('A-ANNO', 2), ('A-ZONE', 30))]
    def put(g, l):
        for p in polys(g): [ms.add_lwpolyline([(x, y) for x, y in list(r.coords)[:-1]], close=True, dxfattribs=dict(layer=l)) for r in [p.exterior, *p.interiors]]
    txt = lambda p, m, h, l, a=0: ms.add_text(m, height=h, rotation=a, dxfattribs=dict(layer=l)).set_placement(p, align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    put(T2(G.hull(z)), 'S-HULL'); put(T2(d.wall_cut), 'A-WALL'); put(T2(d.hall), 'A-CORR'); put(T2(d.duct), 'A-DUCT'); [put(T2(g), 'A-GLAZ') for g in d.glaz]; [put(T2(q['poly']), 'A-DOOR') for q in d.doors if q['poly'] is not None]; [put(T2(b), 'A-STAIR') for _, _, b in d.shaft]
    for r in d.rooms:
        put(T2(r.fp), 'A-ROOM'); W_, F = G.items(r); [put(T2(p), 'A-WALL') for p in W_]; [put(T2(p), 'A-FURN') for p in F]; c = t2(r.fp.centroid.coords[0]); v = t2(r.along); an = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90; txt(c, f'{r.id} {r.type}', .35, 'A-ANNO', an)
    for n, b in G.zone_boxes(z): g = G.hull(z).intersection(b).difference(d.plate); [(put(T2(p), 'A-ZONE'), txt(t2(p.representative_point().coords[0]), 'PROPOSED: '+G.ZONES[n][0].upper(), 1.2, 'A-ZONE')) for p in polys(g) if p.area > 300]
    doc.saveas(f'{HERE}/dxf/deck_{d.no:02d}.dxf'); a = doc.audit(); return len(ms), len(a.errors)
if __name__ == '__main__':
    import multiprocessing as mp; load(); os.makedirs(f'{HERE}/dxf', exist_ok=True)
    with mp.get_context('fork').Pool(3) as p: r = p.map(dxf, sorted(DK), chunksize=1)
    print('dxf files', len(r), 'entities', sum(q[0] for q in r), 'errors', sum(q[1] for q in r))
