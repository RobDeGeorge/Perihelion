"""One STEP file per deck: floor plates, walls with door and window openings, stair and lift shafts.
usage: python solids.py <plan dir> <out dir>      units: mm in the file, ship axes x starboard, y bow, z up"""
import sys, os, math, geom as G; from geom import *
from OCP.gp import gp_Pnt, gp_Vec; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace; from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism; from OCP.TopoDS import TopoDS_Compound, TopoDS; from OCP.BRep import BRep_Builder
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString as XS; from OCP.TDataStd import TDataStd_Name; from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.STEPControl import STEPControl_AsIs; from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.GProp import GProp_GProps; from OCP.BRepGProp import BRepGProp; from OCP.BRepCheck import BRepCheck_Analyzer; from OCP.ShapeFix import ShapeFix_Face
def wire(r, z):
    m = BRepBuilderAPI_MakePolygon(); [m.Add(gp_Pnt(x*1000, y*1000, z*1000)) for x, y in list(r.coords)[:-1]]; m.Close(); return m.Wire()
def prism(g, z0, z1):
    out = []
    for p in polys(g):
        p = G.Polygon(p.exterior, p.interiors).simplify(.001); 
        if p.area < 1e-3: continue
        from shapely.geometry.polygon import orient; p = orient(p, 1.); f = BRepBuilderAPI_MakeFace(wire(p.exterior, z0), True); [f.Add(wire(h, z0)) for h in p.interiors]; out.append(BRepPrimAPI_MakePrism(f.Face(), gp_Vec(0, 0, (z1-z0)*1000)).Shape())
    return out
def comp(L):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c); [b.Add(c, s) for s in L]; return c
def vol(s): p = GProp_GProps(); BRepGProp.VolumeProperties_s(s, p); return p.Mass()/1e9
def deck_parts(d):
    """[(name, colour, [solids], expected volume)]"""
    cuts, gl = unary_union(d.cut), unary_union(d.glaz) if d.glaz else Polygon(); bays = [r for r in d.rooms if r.area == 'Hangar' and r.h > 7]; P = []
    sh = unary_union([b for n, k, b in d.shaft if any(n == m and k == q and d.z > lo+.1 for m, q, _, lo, _, _ in G.shafts())] or [Polygon()]); fl = unary_union([d.plate, *[r.fp for r in bays]]).difference(sh); P.append(('Floor plate', (.62, .64, .66), [(fl, d.z-SLAB, d.z)]))
    zs = sorted({0., ROOM_H, *[min(ROOM_H, z) for _, a, b in d.holes for z in (a, b)]}); W = [(d.wall.difference(unary_union([g for g, p, q in d.holes if p < b-.01 and q > a+.01] or [Polygon()])), a, b) for a, b in zip(zs, zs[1:])]; P.append(('Walls', (.86, .85, .82), [(g, d.z+a, d.z+b) for g, a, b in W]))
    P.append(('Glazing', (.45, .70, .85), [(g.buffer(-.02).intersection(d.plate), d.z+a+.02, d.z+b-.02) for g, a, b in d.holes if a > 0]))
    P.append(('Doors', (.80, .30, .22), [(affinity.scale(q['poly'], 1, 1).intersection(LineString([np.array(q['p'])+q['n']*.05-q['t']*q['w']/2, np.array(q['p'])+q['n']*.05+q['t']*q['w']/2]).buffer(.03, cap_style=2)), d.z, d.z+DOOR_H) for q in d.doors if q['poly'] is not None]))
    return P
def model(name, decks, path):
    doc = TDocStd_Document(XS('XCAF')); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main()); st.SetAutoNaming_s(False); bad = 0; n = 0; err = 0.
    for d in decks:
        for nm, col, L in deck_parts(d):
            S = [s for g, a, b in L for s in prism(g, a, b)]
            if not S: continue
            c = comp(S); want = sum(g.area*(b-a) for g, a, b in L); got = vol(c); err = max(err, abs(got/want-1)); n += len(S); bad += not BRepCheck_Analyzer(c).IsValid(); l = st.AddShape(c, False); TDataStd_Name.Set_s(l, XS(f'Deck {d.no:02d} {nm}')); ct.SetColor(l, Quantity_Color(*col, Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
    w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); w.Transfer(doc, STEPControl_AsIs); w.Write(path); print(name, 'solids', n, 'invalid groups', bad, f'worst volume error {100*err:.3f}%', f'{os.path.getsize(path)/1e6:.1f} MB', flush=True); return bad
def one(z): d = G.DECKS[z]; return model(f'Deck {d.no}', [d], f'{sys.argv[2]}/step/deck_{d.no:02d}.step')
if __name__ == '__main__':
    DK = G.load(sys.argv[1]); o = sys.argv[2]+'/step'; os.makedirs(o, exist_ok=True)
    import multiprocessing as mp
    r = []; only = [int(a) for a in sys.argv[3:] if a.isdigit()]             # deck numbers, or 'massing' for the hull block alone
    if 'massing' not in sys.argv:
        with mp.get_context('fork').Pool(3) as pool: r = pool.map(one, [z for z in sorted(DK) if not only or DK[z].no in only], chunksize=1)
    if only: sys.exit()
    def massing():
        S = [(unary_union([Polygon(p.exterior) for p in polys(G.hull(z).buffer(1.5, join_style=2).buffer(-1.5, join_style=2).simplify(1.5).buffer(0)) if p.area > 200]), z, z+4) for z in range(-72, 100, 4)]; doc = [s for g, a, b in S for s in prism(g, a, b)]; return doc
    doc = TDocStd_Document(XS('XCAF')); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); c = comp(massing()); l = st.AddShape(c, False); TDataStd_Name.Set_s(l, XS('Hull massing, 4 m steps')); w = STEPCAFControl_Writer(); w.SetNameMode(True); w.Transfer(doc, STEPControl_AsIs); w.Write(f'{o}/hull_massing.step'); print('massing valid', BRepCheck_Analyzer(c).IsValid(), 'volume m3', round(vol(c))); print('bad groups', sum(r))
