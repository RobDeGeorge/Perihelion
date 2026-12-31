"""The jump drive as solids: ring in 24 segments, clamps, turning hoops, cage, saddles, arms. Sizes from halls.JUMP; sections from S-141 (cad/struct_jump.py) and source/build_jump_drive.py.
usage: python jump_ring.py      writes step/jump_ring.step and jump_ring_mass.csv"""
from kit import *
MAT.setdefault('PTFE on steel', (6500., (.80, .80, .72)))
H = halls.JUMP; Y, Z, R, F, HX = (H[k] for k in ('y', 'z', 'R', 'z0', 'hx')); S_BAND = 500e6; J_FIELD = 2.32e12      # owner, 31 December: more fibre instead of less energy, so that the ring stretches 0.30 % and not 0.91
O = (0, Y, Z); AX = (0, 1, 0); N = 24; ST = 2*pi/N
P = lambda a, r, d=0.: (r*math.cos(a), Y+d, Z+r*math.sin(a))                              # angle from starboard upwards, distance from the axis, distance forward
spin = lambda k, n: [rot(O, AX, -2*pi*i/n) for i in range(k)]
# ---- section of the coil, radii from its middle. The winding pack stays as it was for 2,475 t of fibre at 1,500 MPa inside 2.0 m; the bands grow outwards (virial law in struct_jump.py)
BORE, CASE_T, R_W = .30, .04, .727; FIBRE = J_FIELD/S_BAND/(1-24*.02/(2*pi*R)); R_F = math.sqrt(R_W**2+FIBRE/(2*pi*R*pi)); T_CU = .062; RC = math.ceil((R_F+CASE_T+T_CU+.02)*50)/50; CASE, BAND = RC-.02-T_CU, RC-.02; R_F = CASE-CASE_T      # m3 of fibre the field needs; outside radius of the coil, 20 mm steps; copper bands as heavy as on the thinner coil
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
def way(stepped=True): return [(RC+.45, R-(RC+.56)*math.sqrt(2)+RC+.45-.58)]+[(y+e, r+1.75) for y, r in HO for e in ((-STEP, STEP) if stepped and y != HO[-1][0] else (-STEP, 0) if stepped else (0,))]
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
ARM_Z = 10.; AP = RC+.56; SX = 15.5; L0 = 4.8; GROW = S_BAND/165e9*R; ROWS, BW, SY = (-3.2, -1.6, 0, 1.6, 3.2), .72, 3.65; PJ, HJ, JH, STROKE = .23, .295, 1.0, .30      # middle of a saddle and half its boxes; growth of the ring at full charge if all fibre runs round the ring; jacks: piston and housing radius, height at rest, stroke
QS = [1.5*ST, 2.5*ST]; XC = [(R+AP)*math.sin(q) for q in QS]; ZT = [Z-(R+AP+.02)*math.cos(q)-.62*math.sin(q)-.35 for q in QS]; ZB = [z-.06-JH for z in ZT]; OFF = [GROW*math.sin(q)/2 for q in QS]      # the two clamps over a saddle: middle, underside of the shoe, top of the saddle, half the way of the slide
JACKS = [(k, XC[k]+OFF[k]+a, y+b) for k in (0, 1) for a in (-.3, .3) for y in ROWS for b in (0,)]
def solids(s):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; e = TopExp_Explorer(s, TopAbs_SOLID); out = []
    while e.More(): out.append(e.Current()); e.Next()
    return out
def carry():
    ap = AP+.02; whole = revolve(octagon(ap, 0), O, AX); more = revolve(octagon(ap+.10, 0), O, AX); L = []; t = .04; mirror = rot(O, (0, 0, 1), pi); two = [gp_Trsf(), mirror]; S6 = 'steel S690QL'
    a, b = SX-L0, SX+L0; xs = (XC[0]+OFF[0]+XC[1]+OFF[1])/2; f = F+1.
    poly = lambda y, g, h: prism([(a+g, y, f-h), (b-g, y, f-h), (b-g, y, ZB[1]-g), (xs+g, y, ZB[1]-g), (xs+g, y, ZB[0]-g), (a+g, y, ZB[0]-g)], (0, 2*BW-2*g, 0)); body = []
    for yy in ROWS:                                                              # box with a step, plates across it under each row of jacks and at the step
        body.append(cut(poly(Y+yy-BW, 0, 0), poly(Y+yy-BW+t, t, .5)))
        for k in (0, 1):
            for e in (-.3, .3): x = XC[k]+OFF[k]+e; body.append(box((x-.02, Y+yy-BW+t, f), (x+.02, Y+yy+BW-t, ZB[k]-t)))
            x = XC[k]+OFF[k]; body += [box((x-.28, Y+yy-.02, ZB[k]-1.5), (x+.28, Y+yy+.02, ZB[k]-t)), box((x-.65, Y+yy-BW, ZB[k]), (x+.65, Y+yy+BW, ZB[k]+.10))]
        body.append(box((xs+.0, Y+yy-BW+t, f), (xs+t, Y+yy+BW-t, ZB[0]-t)))
    L += [Part('Saddle, foot', boxed((SX-6.2, Y-SY-1.55, F), (SX+6.2, Y+SY+1.55, f), .06, (10, 9), 2), S6, two), Part('Saddle, five boxes', compound(body), S6, two)]
    for k in (0, 1):
        x, z = XC[k], ZT[k]; o = cut(box((x-.62, Y-SY, z), (x+.62, Y+SY, z+3.4)), whole); w = 2*SY/16
        for n in range(16): o = cut(o, cut(box((x-.57, Y-SY+w*n+.02, z+.12), (x+.57, Y-SY+w*(n+1)-.02, z+3.5)), more))
        big = lambda s: max(solids(s), key=vol); cl = revolve(octagon(AP+.02+1.9, 0), O, AX); o = common(o, cl); L.append(Part(f'Shoe {k+1} under a clamp', big(o), S6, two)); L.append(Part(f'Slide plate {k+1}', box((x-.62, Y-SY, z-.06), (x+.62, Y+SY, z)), 'PTFE on steel', two, (.80, .80, .72)))
    at = [move((x, Y+y, ZB[k]+.10)) for k, x, y in JACKS]; at = at+[mirror.Multiplied(m) for m in at]; h = JH-.10
    L.append(Part('Jack, housing', cut(cyl((0, 0, 0), (0, 0, h-.12), HJ), cyl((0, 0, .10), (0, 0, h), PJ+.001)), S6, at, (.30, .45, .60))); L.append(Part('Jack, piston', cyl((0, 0, .10+STROKE), (0, 0, h), PJ), S6, at, (.70, .74, .78)))
    x = lambda z: math.sqrt((R+AP+.02)**2-z*z); four = [m.Multiplied(q) for m in two for q in (gp_Trsf(), rot(O, (1, 0, 0), pi))]; xa = x(ARM_Z+.35)+.5
    L.append(Part('Arm to the side wall', compound([bar((xa+.40, Y, Z+ARM_Z), (HX-.7, Y, Z+ARM_Z), .7, 1., (0, 0, 1), .04), box((xa+1.6, Y-.46, Z+ARM_Z-.31), (xa+1.68, Y+.46, Z+ARM_Z+.31))]), 'steel S690QL', four))
    zz = Z+ARM_Z; sl = cut(box((xa, Y-.57, zz-.52), (xa+1.4, Y+.57, zz+.52)), box((xa+.06, Y-.52, zz-.47), (xa+2, Y+.52, zz+.47))); L.append(Part('Sleeve of a shoe, slides on the arm', sl, 'steel S690QL', four, (.55, .35, .60)))
    L.append(Part('Jack in an arm', compound([cut(cyl((xa+.06, Y, zz), (xa+.90, Y, zz), .25), cyl((xa+.14, Y, zz), (xa+1, Y, zz), .201)), cyl((xa+.14+.30, Y, zz), (xa+1.6, Y, zz), .20)]), 'steel S690QL', four, (.30, .45, .60)))
    a0, a1 = math.asin((ARM_Z-.55)/(R+AP)), 1.5*ST+.62/R; w = [P(a0, R+AP+.02), P(a1, R+AP+.02)]; shoe = cut(prism([(q[0]-1, Y-1.0, q[2]) for q in w]+[(x(ARM_Z+.35)+.5, Y-1.0, w[1][2]), (x(ARM_Z+.35)+.5, Y-1.0, w[0][2])], (0, 2., 0)), revolve(octagon(AP+.02, 0), O, AX)); 
    S = solids(shoe)
    L.append(Part('Shoe between arm and clamp', max(S, key=lambda s: cog(s)[0]), 'steel S690QL', four)); L.append(Part('Wall plate of an arm', boxed((HX-.7, Y-2.3, Z+ARM_Z-1.7), (HX, Y+2.3, Z+ARM_Z+1.7), .04, (5, 4), 0), 'steel S690QL', four)); return L
def build(): return ring(), machine(), carry()
if __name__ == '__main__':
    A, B, C = build(); ALL = A+B+C; print('Jump drive'); m, c = schedule('jump_ring', ALL); mr, mb, mc = (total(q)[0] for q in (A, B, C)); print(f'  ring {mr:,.0f} t (9,000 before), hoops and cage {mb:,.0f} t (basis 600), saddles and arms {mc:,.0f} t')
    fib = next(p for p in A if 'fibre' in p.name); print(f'  fibre {fib.m*N:,.0f} t (least by virial law {J_FIELD/S_BAND*1.6:,.0f}); radius of the winding pack {R_W:.3f} m, of the coil {RC:.2f}, over the clamps {AP:.2f} m'); bad = []
    def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or bad.append(what)
    top, fl = H['z1']-Z-R-AP, Z-R-AP-F; sd = HX-R-AP; aw = min(H['y1']-Y, Y-H['y0'])-HO[-1][0]-1; check('ring in the hall', f'{top:.2f} m to the ceiling, {fl:.2f} to the floor, {sd:.2f} to the side walls, {H["walk"]-R-AP-GROW:.2f} to x {H["walk"]} of the walkways', min(top, fl, sd) > .5 and H['walk']-R-AP-GROW > .3)
    by = lambda n, L=ALL: [p for p in L if p.name.startswith(n)]
    cage = compound([p.all() for p in by('Cage')+by('Magnet')+by('Tie')])
    for j, (y, r) in enumerate(HO):
        for d in (-1, 1): g = gap(swept(r, d*y, j), cage); check(f'hoop {j+1} {"aft" if d < 0 else "fore"} turns free of the cage', f'{g:.3f} m', g > .1)
    tx, ta, tb = H['tube']; tb_ = box((-tx, H['y0'], ta), (tx, H['y1'], tb)); g = min(gap(tb_, p.all()) for p in B); check('corridor box clear of hoops and cage', f'{g:.2f} m', g > .5)
    clamps = by('Clamp')[0].all(); g = gap(clamps, compound([p.all() for p in by('Shoe 1')+by('Shoe 2')])); check('clamps rest on the shoes', f'gap {g*1e3:.0f} mm', .001 < g < .03)
    g = gap(clamps, by('Shoe between')[0].all()); check('arm shoes reach the clamps', f'gap {g*1e3:.0f} mm', .001 < g < .03); g = gap(clamps, cage); check('cage arms start clear of the clamps', f'{g:.3f} m', g >= 0)
    g = min(gap(p.all(), cage) for p in by('Saddle')+by('Shoe')+by('Sleeve')+by('Jack')); check('saddles clear of the cage', f'{g:.2f} m', g > .1); g = min(gap(p.all(), swept(r, d*y, j)) for p in by('Saddle')+by('Shoe')+by('Sleeve') for j, (y, r) in enumerate(HO) for d in (-1, 1)); check('saddles clear of the turning hoops', f'{g:.2f} m', g > .1)
    print('As in source/build_jump_drive.py (straight arms, no steps):')
    for j, (y, r) in enumerate(HO[:2]): s = compound(arm(1, False, None)); v = vol(common(s, swept(r, y, j))); print(f'   straight arm and the sweep of hoop {j+1} share {v:.3f} m3')
    clear = [abs(math.degrees(math.asin(ARM_Z/(R+RC)))-22.5)*pi/180*(R+RC)-.62-.5]; print(f'   arm at z +-10 misses the clamp at 22.5 degrees by {clear[0]:.2f} m')
    W = (mr+mb)*9.81/2/1e3; NJ = W*1.35*1.25/(4*len(ROWS)); pj = NJ/(pi*PJ**2); sn = [math.sin(q) for q in QS]; cs = [math.cos(q) for q in QS]; print(f'   a saddle carries {W:.0f} MN. On seats square to the ring the two clamps would push it outward with {W*sum(sn)/sum(cs):.0f} MN; all of it points at the middle of the ring and meets the floor at x {(Z-F)*sum(sn)/sum(cs):.1f}, outside the old foot (7.8 to 20.2). Level shoes: no push but friction, {.05*W:.1f} MN at 5 %')
    check(f'jacks, {4*len(ROWS)} to a saddle, joined', f'{NJ:.1f} MN each with 1.35 and 1.25, {pj:.0f} MPa oil, wall {pj*PJ/(HJ-PJ):.0f} MPa', pj < 50 and pj*PJ/(HJ-PJ) < 300); cr = NJ/(2*(2*HJ)*.04+.0); check('plates of the box under a jack', f'{cr:.0f} MPa', cr < 300)
    print(f'   the ring grows by up to {GROW*1e3:.0f} mm in radius at full charge ({S_BAND/1e6:.0f} MPa, 165 GPa, all fibre round the ring); {2*pi*GROW/N*1e3:.0f} mm in the length of a segment, the joints of the case are 20 mm'); check('stroke of the jacks', f'{GROW*cs[0]*1e3:.0f} of {STROKE*1e3:.0f} mm down, the middle of the ring stays', GROW*cs[0] < STROKE)
    for k in (0, 1): e = PJ+.3+OFF[k]; check(f'shoe {k+1} slides {GROW*sn[k]*1e3:.0f} mm and stays over its pistons', f'{(.62-e)*1e3:.0f} mm to spare', e < .62)
    HA = 1.35*(mr+mb)*.5; ph = HA/2/(pi*.20**2)/1e3; ux, uz = GROW*math.cos(1.5*ST), GROW*math.sin(1.5*ST); check('jacks in the arms, 0.5 m/s2 across', f'{HA/2:,.0f} kN, {ph:.0f} MPa; way {ux*1e3:.0f} of 300 mm, up {uz*1e3:.0f} of 120 mm', ph < 50 and ux < .3 and uz < .12)
    xl = sum(XC[k]+OFF[k] for k in (0, 1))/2; check('load near the middle of the foot', f'load x {xl:.2f}, foot {SX-6.2:.1f} to {SX+6.2:.1f}', abs(xl-SX) < .3)
    from generators import overlaps; from OCP.gp import gp_Trsf as _T; one = lambda p: Part(p.name, p.shape, p.rho if isinstance(p.rho, str) else 'steel S690QL', p.at[:max(1, len(p.at)//2)]); D = [one(p) for p in C]; o_ = overlaps(D); [print('     ', *q) for q in o_]; check('no two parts of the saddles and arms in the same place', len(o_), not o_)
    print(write('jump_ring', ALL)) if not os.environ.get('NOSTEP') and not bad else None; sys.exit(bool(bad))
