"""Solids for machinery: small layer over OpenCASCADE. Lengths in metres here, millimetres in the STEP files. Ship axes: x starboard, y bow, z up.
A Part is one shape with a material and the places where it stands; an assembly is a list of Parts, written with instances so that the file stays small."""
import sys, os, math, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import halls                                                                               # every size of the ship comes from here
from OCP.gp import gp_Pnt, gp_Vec, gp_Dir, gp_Ax1, gp_Ax2, gp_Trsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeRevol, BRepPrimAPI_MakeCylinder
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp; from OCP.GProp import GProp_GProps
from OCP.BRep import BRep_Builder; from OCP.TopoDS import TopoDS_Compound; from OCP.TopLoc import TopLoc_Location
from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString as XS; from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf; from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
K = 1000.; pi = math.pi
MAT = {'steel S690QL': (7850., (.45, .48, .52)), 'carbon fibre': (1600., (.10, .10, .12)), 'copper': (8960., (.72, .36, .18)), 'aluminium 2219': (2840., (.80, .82, .85)), 'steel 304L': (7900., (.88, .89, .88)), 'glass fibre G10': (1900., (.55, .68, .42)), 'glass spheres': (65., (.93, .90, .75)), 'winding pack': (7000., (.80, .55, .15))}      # kg/m3; winding pack: superconductor, copper and steel jacket with its helium, assumed
pt = lambda p: gp_Pnt(*(c*K for c in p)); vec = lambda v: gp_Vec(*(c*K for c in v))
def face(p):
    m = BRepBuilderAPI_MakePolygon(); [m.Add(pt(q)) for q in p]; m.Close(); return BRepBuilderAPI_MakeFace(m.Wire(), True).Face()
def prism(p, v): return BRepPrimAPI_MakePrism(face(p), vec(v)).Shape()
def box(a, b): (x0, y0, z0), (x1, y1, z1) = a, b; return prism([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, z1-z0))
def revolve(p, o, d, a=2*pi): return BRepPrimAPI_MakeRevol(face(p), gp_Ax1(pt(o), gp_Dir(*d)), a).Shape()
def cyl(a, b, r):
    d = [q-p for p, q in zip(a, b)]; return BRepPrimAPI_MakeCylinder(gp_Ax2(pt(a), gp_Dir(*d)), r*K, math.dist(a, b)*K).Shape()
def boxed(a, b, t, n, axis):
    """closed box of plate t with n rooms each way; the ribs run along the axis (0, 1 or 2)"""
    s = box(a, b); u, v = [i for i in range(3) if i != axis]
    for i in range(n[0]):
        for j in range(n[1]):
            p, q = list(a), list(b); p[axis] += t; q[axis] -= t
            for k, m, c in ((u, n[0], i), (v, n[1], j)): w = (b[k]-a[k]-t)/m; p[k] = a[k]+w*c+t; q[k] = a[k]+w*(c+1)
            s = cut(s, box(p, q))
    return s
def tube(a, b, r, t): return cut(cyl(a, b, r), cyl(a, b, r-t))
def cut(a, *b):
    for s in b: a = BRepAlgoAPI_Cut(a, s).Shape()
    return a
def fuse(a, *b):
    for s in b: a = BRepAlgoAPI_Fuse(a, s).Shape()
    return a
def common(a, b): return BRepAlgoAPI_Common(a, b).Shape()
def props(s): p = GProp_GProps(); BRepGProp.VolumeProperties_s(s, p); return p
def vol(s): return props(s).Mass()/K**3
def cog(s): c = props(s).CentreOfMass(); return c.X()/K, c.Y()/K, c.Z()/K
def gap(a, b): return BRepExtrema_DistShapeShape(a, b).Value()/K
def rot(o, d, a): t = gp_Trsf(); t.SetRotation(gp_Ax1(pt(o), gp_Dir(*d)), a); return t
def move(v): t = gp_Trsf(); t.SetTranslation(vec(v)); return t
def moved(s, t): return BRepBuilderAPI_Transform(s, t, True).Shape()
def compound(L):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c); [b.Add(c, s) for s in L]; return c
class Part:
    def __init__(s, name, shape, mat, at=None, col=None):
        s.name, s.shape, s.mat, s.at = name, shape, mat, at or [gp_Trsf()]; s.rho, c = MAT[mat]; s.col = col or c
        assert BRepCheck_Analyzer(shape).IsValid(), f'{name}: solid is not valid'
        s.v = vol(shape); assert s.v > 0, f'{name}: no volume'; s.m = s.v*s.rho/1e3; s.c = cog(shape)
    def points(s):
        for t in s.at: p = pt(s.c).Transformed(t); yield p.X()/K, p.Y()/K, p.Z()/K
    def all(s): return compound([s.shape.Moved(TopLoc_Location(t)) for t in s.at])
def total(parts):
    m = sum(p.m*len(p.at) for p in parts); return m, [sum(p.m*q[i] for p in parts for q in p.points())/m for i in range(3)]
def invalid(s):
    """volumes of the solids in s that are not valid"""
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; e = TopExp_Explorer(s, TopAbs_SOLID)
    while e.More():
        q = e.Current(); e.Next()
        if not BRepCheck_Analyzer(q).IsValid(): yield vol(q)
def vols(s):
    """volume, added up solid by solid: thousands of thin pipes far from zero in one integral are off by more than the check allows"""
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; e = TopExp_Explorer(s, TopAbs_SOLID); o = []
    while e.More(): o.append(vol(e.Current())); e.Next()
    return sum(o) if o else vol(s)
def write(name, parts, places=None):
    """STEP file; places: several copies of the whole machine"""
    d = TDocStd_Document(XS('XCAF')); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(d.Main()); st.SetAutoNaming_s(False); top = st.NewShape(); TDataStd_Name.Set_s(top, XS(name))
    for p in parts:
        l = st.AddShape(p.shape, False); TDataStd_Name.Set_s(l, XS(p.name)); ct.SetColor(l, Quantity_Color(*p.col, Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
        for i, t in enumerate(p.at): q = st.AddComponent(top, l, TopLoc_Location(t)); TDataStd_Name.Set_s(q, XS(f'{p.name} {i+1}' if len(p.at) > 1 else p.name))
    if places:
        a = st.NewShape(); TDataStd_Name.Set_s(a, XS(name+', all')); [TDataStd_Name.Set_s(st.AddComponent(a, top, TopLoc_Location(t)), XS(n)) for n, t in places]
    st.UpdateAssemblies(); path = f'{HERE}/step/{name}.step'; w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True); w.Transfer(d, STEPControl_AsIs); w.Write(path); want = sum(vols(p.shape)*len(p.at) for p in parts)*(len(places) if places else 1)
    r = STEPControl_Reader(); r.ReadFile(path); r.TransferRoots(); s = r.OneShape(); got = vols(s); bad = [] if BRepCheck_Analyzer(s).IsValid() else [f'{v:.6f}' for v in invalid(s)]; bad and print('   not valid after reading, m3 each:', sorted(set(bad)), {p.name for p in parts for v in bad if abs(p.v-float(v)) < 2e-6}, flush=True)
    if bad: from OCP.ShapeFix import ShapeFix_Shape; f = ShapeFix_Shape(s); f.Perform(); s = f.Shape(); got = vols(s)      # the usual repair of a CAD reader; curves where two cylinders meet can need it when a part stands far from zero
    assert BRepCheck_Analyzer(s).IsValid() and abs(got/want-1) < 1e-4, f'{path} does not read back: {got:.2f} m3 for {want:.2f}'      # the file is read again and compared
    return f'{path} read back, {got:,.1f} m3, valid'+(' after the usual repair on reading' if bad else '')
def schedule(name, parts):
    with open(f'{HERE}/{name}_mass.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['part', 'count', 'material', 'kg/m3', 'm3 each', 't each', 't total', 'cog x', 'cog y', 'cog z'])
        for p in parts: c = [sum(q[i] for q in p.points())/len(p.at) for i in range(3)]; w.writerow([p.name, len(p.at), p.mat, p.rho, f'{p.v:.3f}', f'{p.m:.2f}', f'{p.m*len(p.at):.1f}', *(f'{q:.3f}' for q in c)])
        m, c = total(parts); w.writerow(['TOTAL', '', '', '', '', '', f'{m:.1f}', *(f'{q:.3f}' for q in c)])
    for p in parts: print(f'  {p.name:34s} {len(p.at):3d} x {p.m:9.2f} t = {p.m*len(p.at):9.1f} t  {p.mat}')
    print(f'  TOTAL {m:,.0f} t, centre of gravity', ' '.join(f'{q:.2f}' for q in c)); return m, c
def outline(p, o):
    """body turned about the z axis at o from a half outline in (radius, height); an entry ('E', a, b, cz, top) is a quarter of an ellipse from or to the axis, ('A', r, z, r2, z2) an arc through a point to a point"""
    from OCP.gp import gp_Elips; from OCP.GC import GC_MakeArcOfCircle; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge
    P3 = lambda r, z: pt((o[0]+r, o[1], o[2]+z)); m = BRepBuilderAPI_MakeWire(); cur = p[0]
    for q in p[1:]:
        if q[0] == 'E':
            _, a, b, cz, top = q; h = abs(b); big = a >= h; e = gp_Elips(gp_Ax2(P3(0, cz), gp_Dir(0, -1, 0), gp_Dir(*((1, 0, 0) if big else (0, 0, 1)))), max(a, h)*K, min(a, h)*K); end = (0., cz+b) if top else (a, cz); m.Add(quarter(e, P3(*cur), P3(*end))); cur = end
        elif q[0] == 'A': m.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(P3(*cur), P3(*q[1:3]), P3(*q[3:5])).Value()).Edge()); cur = q[3:5]
        else: m.Add(BRepBuilderAPI_MakeEdge(P3(*cur), P3(*q)).Edge()); cur = q
    m.Add(BRepBuilderAPI_MakeEdge(P3(*cur), P3(*p[0])).Edge()); return BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(m.Wire(), True).Face(), gp_Ax1(pt(o), gp_Dir(0, 0, 1))).Shape()
def quarter(e, a, b):
    """the shorter piece of the ellipse between two points"""
    from OCP.BRepAdaptor import BRepAdaptor_Curve; from OCP.GCPnts import GCPnts_AbscissaPoint; L = [BRepBuilderAPI_MakeEdge(e, p, q).Edge() for p, q in ((a, b), (b, a))]; return min(L, key=lambda s: GCPnts_AbscissaPoint.Length_s(BRepAdaptor_Curve(s)))
