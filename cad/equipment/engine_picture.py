"""Pictures of the rear engines in their shrouds, from the same solids as the STEP files. usage: python engine_picture.py      writes pictures/engines_{behind,main,small}.png"""
import vtk, math, numpy as np, engine as EN, bells as BE; from kit import *; from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from OCP.BRepMesh import BRepMesh_IncrementalMesh; from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED; from OCP.TopoDS import TopoDS; from OCP.BRep import BRep_Tool
def mesh(s, tol, ang):
    BRepMesh_IncrementalMesh(s, tol*K, False, ang, True); V, F, n = [], [], 0; e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current()) if hasattr(TopoDS, 'Face_s') else TopoDS.Face(e.Current()); e.Next(); l = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, l)
        if t is None: continue
        q = l.Transformation(); P = [t.Node(i+1).Transformed(q) for i in range(t.NbNodes())]; V += [(p.X()/K, p.Y()/K, p.Z()/K) for p in P]; r = f.Orientation() == TopAbs_REVERSED
        for i in range(t.NbTriangles()): a, b, c = t.Triangle(i+1).Get(); F.append((a+n-1, c+n-1, b+n-1) if r else (a+n-1, b+n-1, c+n-1))
        n += len(P)
    V, F = np.array(V, float), np.array(F, np.int64); pd = vtk.vtkPolyData(); vp = vtk.vtkPoints(); vp.SetData(numpy_to_vtk(V, deep=1)); pd.SetPoints(vp); ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel(), deep=1)); pd.SetPolys(ca); nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(30); nf.ConsistencyOff(); nf.Update(); return nf.GetOutput()
MET = {'nickel': (.9, .35), 'steel': (.6, .5), 'titanium': (.8, .4), 'copper': (.9, .3), 'heat': (0., .9)}
def cached(L, tol, ang=.25): return [(mesh(p.shape, tol, ang), p) for p in L]
def put(ren, M, T0, tint=None):
    for pd, p in M:
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff(); me, ro = next((v for k, v in MET.items() if k in p.mat), (.3, .6))
        for t in p.at:
            c = vtk.vtkTransform(); q = [[t.Value(i, j)/(K if j == 4 else 1) for j in range(1, 5)] for i in range(1, 4)]+[[0, 0, 0, 1]]; c.SetMatrix([v for r in T0 for v in r]); c.Concatenate([v for r in q for v in r]); a = vtk.vtkActor(); a.SetMapper(m); a.SetUserTransform(c); r = a.GetProperty(); r.SetInterpolationToPBR(); r.SetMetallic(me); r.SetRoughness(ro); r.SetColor(*(tint or {}).get(p.name.split(',')[0], p.col)); ren.AddActor(a)
def at(x, y, z): return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]
def shot(name, build, cam, to, ang, size=(2400, 1500)):
    ren = vtk.vtkRenderer(); ren.SetBackground(.015, .017, .025); build(ren); im = vtk.vtkFloatArray(); n = 64; img = vtk.vtkImageData(); img.SetDimensions(2*n, n, 1); img.AllocateScalars(vtk.VTK_FLOAT, 3)      # soft room of light for the metal
    for j in range(n):
        for i in range(2*n): s = .10+.55*(j/n)**2+(1.6 if abs(j-.72*n) < 3 and (i//10) % 3 else 0); [img.SetScalarComponentFromFloat(i, j, 0, k, s*w) for k, w in enumerate((1., .98, .95))]
    tx = vtk.vtkTexture(); tx.SetInputData(img); tx.SetColorModeToDirectScalars(); tx.MipmapOn(); tx.InterpolateOn(); ren.UseImageBasedLightingOn(); ren.UseSphericalHarmonicsOff(); ren.SetEnvironmentTexture(tx, False); ren.SetEnvironmentUp(0, 0, 1); ren.SetEnvironmentRight(1, 0, 0)
    for p, i, c in (((-90, -620, 120), 1.5, (1., .96, .9)), ((120, -600, 10), .8, (.7, .8, 1.))): l = vtk.vtkLight(); l.SetPosition(*p); l.SetFocalPoint(*to); l.SetIntensity(i); l.SetColor(*c); l.SetLightTypeToSceneLight(); ren.AddLight(l)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(0); w.AddRenderer(ren); ren.UseFXAAOn(); so = vtk.vtkSSAOPass(); so.SetRadius(3.); so.SetKernelSize(96); so.SetBias(.15); so.BlurOn(); so.SetDelegatePass(vtk.vtkRenderStepsPass()); c = ren.GetActiveCamera(); c.SetPosition(*cam); c.SetFocalPoint(*to); c.SetViewUp(0, 0, 1); c.SetViewAngle(ang); ren.ResetCameraClippingRange(); 
    ren.SetPass(so); w.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); o = vtk.vtkPNGWriter(); o.SetFileName(f'{HERE}/pictures/{name}.png'); o.SetInputConnection(g.GetOutputPort()); o.Write(); print(name, flush=True)
if __name__ == '__main__':
    E_ = cached(EN.engine(), .004); FR = {k: cached(EN.frame(k), .02) for k in EN.FR}; B = {k: cached(BE.bell(k), .02, .05) for k in BE.BELLS}
    def one(ren, nm, x, z):
        put(ren, B[nm], at(x, BE.Y0, z)); f = BE.BELLS[nm]['frame']; put(ren, FR[f], at(x, BE.Y0, z)); N, E, en = EN.net(EN.FR[f])
        for i in en: put(ren, E_, at(x+N[i][0], BE.Y0+EN.SPOT[f], z+N[i][2]))
    def all_(ren): [one(ren, nm, x, z) for nm, b in BE.BELLS.items() for x, z in b['at']]
    for M in FR.values():
        for _, p in M: p.col = (.50, .52, .55)
    todo = sys.argv[1:] or ['behind', 'main', 'small']
    if 'behind' in todo: shot('engines_behind', all_, (14, -640, 24), (0, -497, 3), 41)
    if 'main' in todo: shot('engines_main', lambda r: one(r, 'main', 36, 5), (50, -560, 18), (36, -495, 5), 56)
    if 'small' in todo: shot('engines_small', lambda r: one(r, 'upper', 0, 38), (8, -521, 44), (0, -495, 38), 52)
