"""Coolers RCX-N and RCX-S of the reactor in the shield tank: four upright bundles each, water at 15 MPa inside, tank water outside. Numbers from set M, cad/schedules/M_rcl_cad.csv, commit 1c4aa9d; heads, tube plates, nozzles, seats and screens are an own first design.
Axes: x, y from the middle of the cooler, z of the ship.   usage: python rcx.py   (NOSTEP=1: checks only)   writes step/reactor_cooler.step (both in place)"""
from kit import *
from generators import overlaps, extent
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge
from OCP.gp import gp_Circ, gp_Ax2, gp_Pln
A6, HD_ = 'alloy 690', 'steel SA-508'; MAT.update({A6: (8190., (.80, .78, .72)), HD_: (7850., (.55, .57, .60)), 'steel P22': (7850., (.75, .30, .22)), 'screen': (3200., (.45, .60, .62))})
PLACE = {'RCX-N': (-14.25, -330.0), 'RCX-S': (22.9, -360.0)}; Q = .65; P, SM, SA = 17.5, 184., 160.; BAD = []                 # middle of a bundle from the middle; MPa design; MPa allowed: SA-508 and alloy 690 at 350 degC, from memory of the ASME tables
D, T, PT, NMAX = .025, .002, .034, .432; RI, TP, TC, TE = .445, .135, .065, .045; Z0, Z1 = 36.90, 39.56; ZC = Z1+TP; HC = .275; DP = RI/2; ZN = ZC+HC/2; PD, PW = .1937, .016; HOT = .537; F = 36.; RB = PD                      # tube plate below Z0 and above Z1; cylinder of the top head; elliptic heads; nozzle; hot riser stands at the outer corner of its bundle
LAT = [(i*PT+(j % 2)*PT/2, j*PT*3**.5/2) for j in range(-16, 17) for i in range(-16, 17) if math.hypot(i*PT+(j % 2)*PT/2, j*PT*3**.5/2) <= NMAX-D/2]; NT = len(LAT); SG = [(a, b) for b in (-1, 1) for a in (-1, 1)]
def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or BAD.append(what)
def plate(r, z0, z1, holes, d):
    """round plate with many holes, as one face pulled up"""
    w = lambda x, y, q: BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt((x, y, z0)), gp_Dir(0, 0, 1)), q*K)).Edge()).Wire(); f = BRepBuilderAPI_MakeFace(gp_Pln(pt((0, 0, z0)), gp_Dir(0, 0, 1)), w(0, 0, r))
    for x, y in holes: f.Add(w(x, y, d/2).Reversed() if hasattr(w(x, y, d/2), 'Reversed') and False else __import__('OCP.TopoDS', fromlist=['x']).TopoDS.Wire(w(x, y, d/2).Reversed()))
    return BRepPrimAPI_MakePrism(f.Face(), vec((0, 0, z1-z0))).Shape()
def dome(r, dp, z, s, n=14): return revolve([(0, 0, z)]+[(r*math.cos(pi/2*i/n), 0, z+s*dp*math.sin(pi/2*i/n)) for i in range(n+1)], (0, 0, 0), (0, 0, 1))
def bend(p, a, b, ro, ri):
    """elbow from direction a to b round, middle line radius RB, starts at p"""
    a, b = [tuple(q) for q in (a, b)]; c = tuple(p[i]+RB*b[i] for i in range(3)); n = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); ring = lambda r: BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(p), gp_Dir(*a)), r*K)).Edge()).Wire()).Face(), gp_Ax1(pt(c), gp_Dir(*n)), pi/2).Shape(); return cut(ring(ro), ring(ri))
def bundle(k):
    """bundle at corner k, its middle at x = y = 0"""
    a, b = SG[k]; L = []; add = lambda *q, **w: L.append(Part(*q, **w)); u = (a/2**.5, b/2**.5, 0); h = (a*HOT, b*HOT); ro, ri = PD/2, PD/2-PW; far = math.hypot(*h)
    add('Tube 25 x 2', tube((0, 0, Z0-TP), (0, 0, Z1+TP), D/2, T), A6, [move((x, y, 0)) for x, y in LAT]); hp = D+.0002
    ro_ = RI+TC; add('Tube plate at the foot', plate(ro_, Z0-TP, Z0, LAT, hp), HD_); add('Tube plate at the top', plate(ro_, Z1, ZC, LAT, hp), HD_)
    nz = lambda r, x0, x1: cyl((u[0]*x0, u[1]*x0, ZN), (u[0]*x1, u[1]*x1, ZN), r); end = far-RB
    top = cut(fuse(cyl((0, 0, ZC), (0, 0, ZC+HC), ro_), nz(.128, .30, ro_+.02), nz(ro, .30, end)), cyl((0, 0, ZC-1), (0, 0, ZC+HC+1), RI), nz(ri, 0, end+.1)); add('Head at the top, ring with nozzle', top, HD_); cap = lambda r, dp, z, s: dome(r, dp, z, s)
    add('Head at the top, cap', cut(dome(ro_, DP+TE, ZC+HC, 1), dome(RI, DP, ZC+HC, 1)), HD_); zb = Z0-TP; zl = zb-DP-TE-.05
    add('Head at the foot', cut(fuse(dome(ro_, DP+TE, zb, -1), cyl((0, 0, zl), (0, 0, zb-.10), ro)), dome(RI, DP, zb, -1), cyl((0, 0, zl-1), (0, 0, zb-.05), ri)), HD_)
    add('Cold pipe to the floor', tube((0, 0, F), (0, 0, zl), ro, PW), 'steel P22', None, (.30, .45, .75)); add('Hot riser', tube((*h, F), (*h, ZN-RB), ro, PW), 'steel P22'); add('Hot elbow', bend((*h, ZN-RB), (0, 0, 1), (-u[0], -u[1], 0), ro, ri), 'steel P22')
    for i, z in enumerate((37.85, 38.80)):
        s = PT*3**.5/2; st = compound([common(box((-.6, (j+.5)*s-.0009, z), (.6, (j+.5)*s+.0009, z+.03)), cyl((0, 0, z-1), (0, 0, z+1), .4425)) for j in range(-15, 15)]); st = fuse(tube((0, 0, z), (0, 0, z+.03), .4525, .010), *[st]) if False else compound([st, tube((0, 0, z), (0, 0, z+.03), .4525, .010)]); add(f'Grid {i+1} that holds the tubes', st if i == 0 else moved(st, rot((0, 0, 0), (0, 0, 1), pi/3)), A6)
    add('Lug on the lower tube plate', cut(box((ro_-.02, -.05, Z0-TP), (ro_+.09, .05, Z0)), cyl((0, 0, 30), (0, 0, 40), ro_+.0005)), HD_, [rot((0, 0, 0), (0, 0, 1), i*pi/2) for i in range(4)]); return L
def seat():
    """what the bundles stand in, and the screen"""
    L = []; add = lambda *q, **w: L.append(Part(*q, **w)); S6 = 'steel 304L'; t = Z0-TP-.004; hb = t-.12
    add('Seat, cross beams', cut(fuse(box((-.06, -1.27, hb), (.06, 1.27, t)), box((-1.27, -.06, hb), (1.27, .06, t))), box((-.05, -2, hb+.01), (.05, 2, t-.01)), box((-2, -.05, hb+.01), (2, .05, t-.01))), S6); add('Seat, post under the cross', tube((0, 0, F), (0, 0, hb), .05, .008), S6, [move(p) for p in ((0, 0, 0), (0, 1.20, 0), (0, -1.20, 0), (1.20, 0, 0), (-1.20, 0, 0))])
    add('Seat, post at the outer lugs', boxed((-.05, -.05, F), (.05, .05, t), .008, (1, 1), 2), S6, [move((x, y, 0)) for x, y in [(e*1.215, g*Q) for e in (-1, 1) for g in (-1, 1)]+[(g*Q, e*1.215) for e in (-1, 1) for g in (-1, 1)]])
    s = box((-.98, 1.285, 37.0), (.98, 1.299, 39.5)); add('Screen against dirt, taken off with four hooks', s, 'screen', [rot((0, 0, 0), (0, 0, 1), i*pi/2) for i in range(4)]); return L
def cooler():
    L = seat()
    for k, (a, b) in enumerate(SG):
        for p in bundle(k): p.at = [move((a*Q, b*Q, 0)).Multiplied(t) for t in p.at]; p.name = f'Bundle {k+1}: {p.name}'; L.append(p)
    return L
def shared(L):
    """bundles are alike but for the side of the nozzle: round parts are one solid at four places, which keeps the file small"""
    o, d = [], {}
    for p in L:
        n = p.name.split(': ', 1)[-1]
        if n.startswith(('Tube', 'Head at the foot', 'Head at the top, cap', 'Cold pipe', 'Grid')):
            if n in d: d[n].at = [*d[n].at, *p.at]; continue
            p = d[n] = Part(n, p.shape, p.mat, p.at, p.col)
        o.append(p)
    return o
def main():
    L = cooler(); one = [p for p in L if p.name.startswith('Bundle 1: ')]; lift = sum(p.m*len(p.at) for p in one if not any(q in p.name for q in ('riser', 'Cold pipe', 'elbow'))); m, c = schedule('reactor_cooler', L)
    A_ = 4*NT*pi*D*(Z1-Z0); check('surface', f'{NT} tubes a bundle, {A_:.0f} m2 in all, set M counts 452', A_ > 445)
    R = RI*1e3; tube_ = P*(D/2-T/2)*1e3/(T*1e3); check('tube 25 x 2', f'{tube_:.0f} MPa of {SA:.0f} at 17.5 MPa', tube_ < SA); et = 1-.907*(D/PT)**2; tp = 2*R/3*math.sqrt(P/et/SM); check('tube plate', f'needs {tp:.0f} mm, has {TP*1e3:.0f}', TP*1e3 > tp)
    tc = P*R/(SM-.6*P); te = P*2*R/(2*SM-.2*P); check('heads', f'ring needs {tc:.0f} mm, has {TC*1e3:.0f}; caps {te:.0f}, have {TE*1e3:.0f}', TC*1e3 > tc and TE*1e3 > te); need = 162*tc; have = (TC*1e3-tc)*162+2*((.128-PD/2+PW)*1e3-10)*min(2.5*TC*1e3, 85); check('hole of the nozzle', f'needs {need:,.0f} mm2 of metal round it, has {have:,.0f}', have > need); tp_ = P*PD*500/(138+.4*P); check('pipe 193.7 x 16', f'needs {tp_:.1f} mm', tp_ < 14)
    b = extent([p for p in L if 'Tube 25' not in p.name]); check('within 2.6 x 2.6, top below 40.4', f'x {b[0]:.3f}..{b[3]:.3f}, y {b[1]:.3f}..{b[4]:.3f}, z {b[2]:.3f}..{b[5]:.3f}', max(map(abs, (b[0], b[1], b[3], b[4]))) <= 1.3+1e-4 and b[5] <= 40.4)
    # a bundle goes out: cut hot riser under the elbow and cold pipe under the head, pull straight up
    k = 1; mine = [p for p in L if p.name.startswith(f'Bundle {k}: ')]; rest_ = [p for p in L if p not in mine]; cx, cy = SG[k-1][0]*Q, SG[k-1][1]*Q; hx, hy = cx+SG[k-1][0]*HOT, cy+SG[k-1][1]*HOT; zl = Z0-TP-DP-TE-.05
    for n, x, y, z0, z1, cr in (('hot riser, z 39.4', hx, hy, 39.30, 39.50, .10), ('cold pipe under the head', cx, cy, 36.10, 36.45, .10)):
        ring = cut(cyl((x, y, z0), (x, y, z1), PD/2+cr), cyl((x, y, z0-1), (x, y, z1+1), PD/2+.001)); hit = sorted({p.name for p in L if 'Screen' not in p.name and gap(ring, p.all()) < 1e-4 and not any(q in p.name for q in ('riser', 'Cold pipe', 'elbow'))}); check(f'cutter and welding head, 100 mm round the pipe: {n}', hit or 'free', not hit)
    up = cyl((cx, cy, Z0-TP), (cx, cy, 45), RI+TC+.001); hit = sorted({p.name for p in rest_ if 'Screen' not in p.name and gap(up, p.all()) < 1e-4}); check('bundle goes straight up between its neighbours', hit or f'free by {1e3*min(gap(up, p.all()) for p in rest_ if "Tube 25" not in p.name and "Seat" not in p.name and "Screen" not in p.name):.0f} mm', not hit); print(f'      a bundle weighs {lift:.1f} t in air, {lift*(1-1/8.):.1f} t in water')
    for n, (x, y) in PLACE.items(): T_ = [q for q in (-381, -375, -369, -363, -357, -333, -327, -321)]; g = min([abs(y-q)-.45-1.3 for q in T_]+[abs(y-q)-.60-1.3 for q in (-354, -336, -315)]); check(f'{n}: free way up between the trusses', f'{g:.2f} m beside the cooler, up to the roof at 56', g > .2)
    o = overlaps([Part(p.name, p.shape, p.mat, p.at[:1]+p.at[-1:] if 'Tube 25' in p.name else p.at) for p in L]); [print('     ', *q[:2], f'{q[2]*1e6:,.1f} cm3') for q in o[:12]]; check('no two parts in the same place', len(o), not o)
    if not os.environ.get('NOSTEP'): print(write('reactor_cooler', shared(L), [(n, move((x, y, 0))) for n, (x, y) in PLACE.items()]))
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
