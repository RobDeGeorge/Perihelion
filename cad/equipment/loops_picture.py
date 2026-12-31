"""usage: python loops_picture.py   writes pictures/loops_aft.png and pictures/loops_outside.png from the STEP files"""
import engine_picture as EP
from kit import *
import vtk
def hull(ren):
    from hull_line import tri; from vtk.util.numpy_support import numpy_to_vtk
    T = tri(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(T.reshape(-1, 3).astype(float), deep=1)); c = vtk.vtkCellArray()
    for i in range(len(T)): c.InsertNextCell(3); [c.InsertCellPoint(3*i+j) for j in range(3)]
    d = vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c); m = vtk.vtkPolyDataMapper(); m.SetInputData(d); a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(.34, .36, .40); a.GetProperty().SetOpacity(1.); a.GetProperty().SetRoughness(.8); ren.AddActor(a)
def parts(name):
    """parts by the names in the STEP file; flow warm, return cold"""
    from OCP.STEPCAFControl import STEPCAFControl_Reader; from OCP.TDF import TDF_ChildIterator
    r = STEPCAFControl_Reader(); r.SetNameMode(True); d = TDocStd_Document(XS('XCAF')); assert r.ReadFile(f'{HERE}/step/{name}.step'); r.Transfer(d); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); it = TDF_ChildIterator(st.Label()); o = []
    while it.More():
        l = it.Value(); it.Next()
        if not st.IsShape_s(l) or st.IsAssembly_s(l): continue
        a = TDataStd_Name(); assert l.FindAttribute(TDataStd_Name.GetID_s(), a); n = a.Get().ToExtString(); o.append(Part(n, st.GetShape_s(l), 'steel 304L', None, (.6, .6, .6) if 'holders' in n or 'flanges' in n else (.95, .42, .22) if 'flow' in n else (.25, .55, .95)))
    return o
W, A = EP.cached(parts('loops_water_aft'), .01, .3), EP.cached(parts('loops_ammonia'), .01, .3)
def ship(M):
    def f(r): hull(r); EP.put(r, M, EP.at(0, 0, 0))
    return f
EP.shot('loops_aft', lambda r: EP.put(r, W+A, EP.at(0, 0, 0)), (235, -470, 130), (0, -262, 6), 38)
EP.shot('loops_outside', ship(W+A), (190, -420, 175), (18, -270, 55), 34)
