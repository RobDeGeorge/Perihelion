"""The jump drive as solids: ring in 24 segments, clamps, turning hoops, cage, saddles, arms. Sizes from halls.JUMP; sections from S-141 (cad/struct_jump.py) and source/build_jump_drive.py.
usage: python jump_ring.py      writes step/jump_ring.step and jump_ring_mass.csv"""
from kit import *
H = halls.JUMP; Y, Z, R, RC, F, HX = (H[k] for k in ('y', 'z', 'R', 'r', 'z0', 'hx')); O = (0, Y, Z); AX = (0, 1, 0); N = 24; ST = 2*pi/N
P = lambda a, r, d=0.: (r*math.cos(a), Y+d, Z+r*math.sin(a))                              # angle from starboard upwards, distance from the axis, distance forward
spin = lambda k, n: [rot(O, AX, -2*pi*i/n) for i in range(k)]
# ---- section of the coil, radii from its middle. Assumed: fibre for 2,475 t (virial law in struct_jump.py), the rest is what fits inside the case of the model
BORE, CASE, CASE_T, BAND = .30, RC-.12, .04, RC-.02; FIBRE = 2.32e12/1500e6/(1-24*.02/(2*pi*H['R']))      # m3 of fibre the field needs
R_F = CASE-CASE_T; R_W = math.sqrt(R_F**2-FIBRE/(2*pi*R*pi))
def torus(r, a0, a1):                                                                      # piece of a round bar bent round the axis of the ring
    from OCP.gp import gp_Circ; e = BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(P(a0, R)), gp_Dir(-math.sin(a0), 0, math.cos(a0))), r*K)).Edge(); f = BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(e).Wire(), True).Face()
    return BRepPrimAPI_MakeRevol(f, gp_Ax1(pt(O), gp_Dir(0, -1, 0)), a1-a0).Shape()
def octagon(ap, a): c = ap/math.cos(pi/8); return [P(a, R+c*math.cos(pi*(k+.5)/4), c*math.sin(pi*(k+.5)/4)) for k in range(8)]
def octring(ap, a0, a1): return BRepPrimAPI_MakeRevol(face(octagon(ap, a0)), gp_Ax1(pt(O), gp_Dir(0, -1, 0)), a1-a0).Shape()
def ring(): 
    j = .01/R; a0, a1 = -ST/2+j, ST/2-j; g = .55/R; A0, A1 = -ST/2+g, ST/2-g; L = []
    L.append(Part('Winding pack', cut(torus(R_W, a0, a1), torus(BORE, a0, a1)), 'winding pack', spin(N, N)))
    L.append(Part('Bands of carbon fibre', cut(torus(R_F, a0, a1), torus(R_W, a0, a1)), 'carbon fibre', spin(N, N)))
    L.append(Part('Case', cut(torus(CASE, a0, a1), torus(R_F, a0, a1)), 'steel S690QL', spin(N, N)))
    bands = []
    for q in range(9): u = A0+(A1-A0)*(q+.5)/9; w = .011; bands.append(cut(torus(BAND, u-w, u+w), torus(CASE, u-w, u+w)))
    L.append(Part('Cooling bands of one segment', compound(bands), 'copper', spin(N, N)))
    w = .62/R; e = ST/2; L.append(Part('Clamp', cut(octring(RC+.56, e-w, e+w), torus(CASE+.001, e-w, e+w)), 'steel S690QL', spin(N, N))); return L
# ---- hoops and cage
HO = H['hoops']; VANES = 24
def hoopshell(r, y, t=.012):
    q = lambda a, b, c, d: [(a, Y+y+c, Z), (b, Y+y+c, Z), (b, Y+y+d, Z), (a, Y+y+d, Z)]; return cut(revolve(q(r-.1, r+.8, -1, 1), O, AX), revolve(q(r-.1+t, r+.8-t, -1+t, 1-t), O, AX))
def swept(r, y, j): return revolve([(r-.1-(.75-.12*j), Y+y-.75, Z), (r-.1, Y+y-1, Z), (r+.8, Y+y-1, Z), (r+.8, Y+y+1, Z), (r-.1, Y+y+1, Z), (r-.1-(.75-.12*j), Y+y+.75, Z)], O, AX)      # all the room a hoop takes when it turns
def bar(a, b, w, h, side, t=None):
    """square bar or box from a to b; w across (along side), h the other way"""
    n = lambda v: [c/math.sqrt(sum(q*q for q in v)) for c in v]; x = lambda p, q: [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]]
    u = n([q-p for p, q in zip(a, b)]); s = n(side); v = x(u, s)
    f = lambda w, h: prism([[a[i]+s[i]*w/2*i0+v[i]*h/2*i1 for i in range(3)] for i0, i1 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [q-p for p, q in zip(a, b)]); return cut(f(w, h), f(w-2*t, h-2*t)) if t else f(w, h)
STEP = 1.5                                                                                 # the arms run level this far before and behind a hoop, so that it clears them
def way(stepped=True): return [(2.45, R-RC+.25)]+[(y+e, r+1.75) for y, r in HO for e in ((-STEP, STEP) if stepped and y != HO[-1][0] else (-STEP, 0) if stepped else (0,))]
def arm(d, stepped=True, t=.02): w = way(stepped); s = (0, 0, 1); return [bar(P(0, r0, d*d0), P(0, r1, d*d1), .64, .64, s, t) for (d0, r0), (d1, r1) in zip(w, w[1:])]
def machine():
    L = []
    for j, (y, r) in enumerate(HO):
        sides = [gp_Trsf(), move((0, -2*y, 0))]; L.append(Part(f'Hoop {j+1}', hoopshell(r, y), 'steel S690QL', sides))
        v = box((r-.1-(.75-.12*j), Y+y-.75, Z-.10), (r-.1, Y+y+.75, Z+.10)); L.append(Part(f'Vane of hoop {j+1}', v, 'copper', [m.Multiplied(t) for m in sides for t in spin(VANES, VANES)]))
        o = [(r+1.1, Y+y-1.25, Z-1.1), (r+1.6, Y+y+1.25, Z+1.1)]; g = .025; pad = cut(box(*o), box([c+g for c in o[0]], [c-g for c in o[1]])); half = rot(O, AX, pi/8); L.append(Part(f'Magnet housing of hoop {j+1}', pad, 'steel S690QL', [m.Multiplied(half).Multiplied(t) for m in sides for t in spin(8, 8)]))
        q = lambda a, b, h: [(a, Y+y-h, Z), (b, Y+y-h, Z), (b, Y+y+h, Z), (a, Y+y+h, Z)]; L.append(Part(f'Tie ring {j+1}', cut(revolve(q(r+1.75-.16, r+1.75+.16, .16), O, AX), revolve(q(r+1.75-.144, r+1.75+.144, .144), O, AX)), 'steel S690QL', sides))
    for d in (-1, 1): L.append(Part(f'Cage arm {"aft" if d < 0 else "fore"}', compound(arm(d)), 'steel S690QL', [rot(O, AX, pi/8).Multiplied(t) for t in spin(8, 8)]))
    return L
# ---- saddles and arms to the walls, plates of S-141
ARM_Z = 10.; AP = RC+.56
def carry(sad=14.):
    ap = AP+.02; whole = revolve(octagon(ap, 0), O, AX); more = revolve(octagon(ap+.10, 0), O, AX); L = []; t = .04; L0 = 4.55
    webs, caps = [], []
    for yy in (-2.2, 0, 2.2):
        a, b = (sad-L0, Y+yy-.8, F+1), (sad+L0, Y+yy+.8, Z-12); o = box(a, b); inside = box((a[0]+t, a[1]+t, a[2]-.0), (b[0]-t, b[1]-t, b[2]+.0)); far = revolve([(R, Y-5, Z), (R, Y+5, Z), (.5, Y+5, Z), (.5, Y-5, Z)], O, AX)      # the saddle ends at the middle of the coil
        webs.append(cut(o, inside, more, far)); caps.append(cut(common(o, more), whole, far))
    mirror = rot(O, (0, 0, 1), pi); two = [gp_Trsf(), mirror]
    L += [Part('Saddle, foot', boxed((sad-6.2, Y-4.4, F), (sad+6.2, Y+4.4, F+1.), .06, (10, 7), 2), 'steel S690QL', two), Part('Saddle, three boxes', compound(webs), 'steel S690QL', two), Part('Saddle, bearing plates', compound(caps), 'steel S690QL', two)]
    x = lambda z: math.sqrt((R+AP+.02)**2-z*z); four = [m.Multiplied(q) for m in two for q in (gp_Trsf(), rot(O, (1, 0, 0), pi))]
    L.append(Part('Arm to the side wall', bar((x(ARM_Z+.35)+.5, Y, Z+ARM_Z), (HX-.7, Y, Z+ARM_Z), .7, 1., (0, 0, 1), .04), 'steel S690QL', four))
    a0, a1 = math.asin((ARM_Z-.55)/(R+AP)), 1.5*ST+.62/R; w = [P(a0, R+AP+.02), P(a1, R+AP+.02)]; shoe = cut(prism([(q[0]-1, Y-1.0, q[2]) for q in w]+[(x(ARM_Z+.35)+.5, Y-1.0, w[1][2]), (x(ARM_Z+.35)+.5, Y-1.0, w[0][2])], (0, 2., 0)), revolve(octagon(AP+.02, 0), O, AX)); from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID
    e = TopExp_Explorer(shoe, TopAbs_SOLID); S = []
    while e.More(): S.append(e.Current()); e.Next()
    L.append(Part('Shoe between arm and clamp', max(S, key=lambda s: cog(s)[0]), 'steel S690QL', four)); L.append(Part('Wall plate of an arm', boxed((HX-.7, Y-2.3, Z+ARM_Z-1.7), (HX, Y+2.3, Z+ARM_Z+1.7), .04, (5, 4), 0), 'steel S690QL', four)); return L
def build(): return ring(), machine(), carry()
if __name__ == '__main__':
    A, B, C = build(); ALL = A+B+C; print('Jump drive'); m, c = schedule('jump_ring', ALL); mr, mb, mc = (total(q)[0] for q in (A, B, C)); print(f'  ring {mr:,.0f} t (basis 9,000), hoops and cage {mb:,.0f} t (basis 600), saddles and arms {mc:,.0f} t')
    fib = next(p for p in A if 'fibre' in p.name); print(f'  fibre {fib.m*N:,.0f} t (least by virial law 2,475); winding pack radius {R_W:.3f} m'); bad = []
    def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value); ok or bad.append(what)
    by = lambda n, L=ALL: [p for p in L if p.name.startswith(n)]
    cage = compound([p.all() for p in by('Cage')+by('Magnet')+by('Tie')])
    for j, (y, r) in enumerate(HO):
        for d in (-1, 1): g = gap(swept(r, d*y, j), cage); check(f'hoop {j+1} {"aft" if d < 0 else "fore"} turns free of the cage', f'{g:.3f} m', g > .1)
    tx, ta, tb = H['tube']; tb_ = box((-tx, H['y0'], ta), (tx, H['y1'], tb)); g = min(gap(tb_, p.all()) for p in B); check('corridor box clear of hoops and cage', f'{g:.2f} m', g > .5)
    clamps = by('Clamp')[0].all(); g = gap(clamps, by('Saddle, bearing')[0].all()); check('clamps rest on the bearing plates', f'gap {g*1e3:.0f} mm', .001 < g < .03)
    g = gap(clamps, by('Shoe')[0].all()); check('shoes reach the clamps', f'gap {g*1e3:.0f} mm', .001 < g < .03); g = gap(clamps, cage); check('cage arms start clear of the clamps', f'{g:.3f} m', g >= 0)
    g = min(gap(p.all(), cage) for p in by('Saddle')); check('saddles clear of the cage', f'{g:.2f} m', g > .1); g = min(gap(p.all(), swept(r, d*y, j)) for p in by('Saddle') for j, (y, r) in enumerate(HO) for d in (-1, 1)); check('saddles clear of the turning hoops', f'{g:.2f} m', g > .1)
    print('As in source/build_jump_drive.py (straight arms, no steps):')
    for j, (y, r) in enumerate(HO[:2]): s = compound(arm(1, False, None)); v = vol(common(s, swept(r, y, j))); print(f'   straight arm and the sweep of hoop {j+1} share {v:.3f} m3')
    clear = [abs(math.degrees(math.asin(ARM_Z/(R+RC)))-22.5)*pi/180*(R+RC)-.62-.5]; print(f'   arm at z +-10 misses the clamp at 22.5 degrees by {clear[0]:.2f} m'); print('   clamps over a saddle at x', [round((R+AP)*math.sin(math.radians(q)), 2) for q in (22.5, 37.5)], 'saddle x', 14-4.55, 'to', 14+4.55)
    print(write('jump_ring', ALL)); sys.exit(bool(bad))
