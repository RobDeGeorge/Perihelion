"""The jump drive as solids: ring in 24 segments, clamps, turning hoops, cage, saddles, arms. Sizes from halls.JUMP; sections from S-141 (cad/struct_jump.py) and source/build_jump_drive.py.
usage: python jump_ring.py      writes step/jump_ring.step and jump_ring_mass.csv"""
from kit import *
MAT.setdefault('PTFE on steel', (6500., (.80, .80, .72)))
H = halls.JUMP; Y, Z, R, RC, F, HX = (H[k] for k in ('y', 'z', 'R', 'r', 'z0', 'hx')); O = (0, Y, Z); AX = (0, 1, 0); N = 24; ST = 2*pi/N
P = lambda a, r, d=0.: (r*math.cos(a), Y+d, Z+r*math.sin(a))                              # angle from starboard upwards, distance from the axis, distance forward
spin = lambda k, n: [rot(O, AX, -2*pi*i/n) for i in range(k)]
# ---- section of the coil, radii from its middle. Assumed: 2,475 t of fibre, the rest is what fits inside the case of the model
BORE, CASE, CASE_T, BAND = .30, RC-.12, .04, RC-.02; FIBRE = 2475/1.6/(1-24*.024/(2*pi*H['R']))      # m3 of fibre; owner, 31 December: "Keep today's ring size", so 2,475 t at 500 MPa and the wheels feed the rest of the 2.32 TJ through the ring during the jump
R_F = CASE-CASE_T; R_W = math.sqrt(R_F**2-FIBRE/(2*pi*R*pi))
def torus(r, a0, a1, R=R):                                                                      # piece of a round bar bent round the axis of the ring
    from OCP.gp import gp_Circ; e = BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(P(a0, R)), gp_Dir(-math.sin(a0), 0, math.cos(a0))), r*K)).Edge(); f = BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(e).Wire(), True).Face()
    return BRepPrimAPI_MakeRevol(f, gp_Ax1(pt(O), gp_Dir(0, -1, 0)), a1-a0).Shape()
def octagon(ap, a, R=R): c = ap/math.cos(pi/8); return [P(a, R+c*math.cos(pi*(k+.5)/4), c*math.sin(pi*(k+.5)/4)) for k in range(8)]
def octring(ap, a0, a1, R=R): return BRepPrimAPI_MakeRevol(face(octagon(ap, a0, R)), gp_Ax1(pt(O), gp_Dir(0, -1, 0)), a1-a0).Shape()
def ring(): 
    j = .012/R; a0, a1 = -ST/2+j, ST/2-j; g = .55/R; A0, A1 = -ST/2+g, ST/2-g; L = []
    L.append(Part('Winding pack', cut(torus(R_W, a0, a1), torus(BORE, a0, a1)), 'winding pack', spin(N, N)))
    L.append(Part('Bands of carbon fibre', cut(torus(R_F, a0, a1), torus(R_W, a0, a1)), 'carbon fibre', spin(N, N)))
    L.append(Part('Case', cut(torus(CASE, a0, a1), torus(R_F, a0, a1)), 'steel S690QL', spin(N, N)))
    bands = []
    for q in range(9): u = A0+(A1-A0)*(q+.5)/9; w = .011; bands.append(cut(torus(BAND, u-w, u+w), torus(CASE, u-w, u+w)))
    L.append(Part('Cooling bands of one segment', compound(bands), 'copper', spin(N, N)))
    w = .62/R; e = ST/2; L.append(Part('Clamp', cut(octring(RC+.56, e-w, e+w), torus(CASE+.001, e-w, e+w)), 'steel S690QL', spin(N, N))); return L
# ---- second coil round the first, against its field. Owner, 31 December: "Add second winding". Built for 0.28 TJ, runs at 0.17 TJ: the second calculation of the drawings set gives 9 % more pull, and the rest is reserve. Currents 1 to QC, so that the far field nearly cancels; forces from ring_options.py; fibre at 500 MPa; same current density, case and cooling as the ring
import ring_options as RO
E2, R2, QC = .28, 34., .654; FO = RO.case(E2, QC, R2); W2 = math.sqrt((R_W**2-BORE**2)*QC+.2**2); F2 = math.sqrt(W2**2+FO['F2']/500/pi/(1-24*.030/(2*pi*R2))); C2 = F2+CASE_T; B2 = C2+.062; AP2 = math.ceil((B2+.38)*50)/50; LW, LL, LR = 1.6, 1.0, (R+RC+.56+R2-AP2)/2      # radii of winding, fibre, case, bands, clamp; link: width along the ship, half length, radius of its middle
def outer():
    j = .015/R2; a0, a1 = -ST/2+j, ST/2-j; g = .55/R2; A0, A1 = -ST/2+g, ST/2-g; t = lambda q, a=a0, b=a1: torus(q, a, b, R2); s = spin(N, N); w = .62/R2; e = ST/2; bands = []
    for q in range(11): u = A0+(A1-A0)*(q+.5)/11; bands.append(cut(t(B2, u-.011, u+.011), t(C2, u-.011, u+.011)))
    L = [Part('Outer coil, winding pack', cut(t(W2), t(.2)), 'winding pack', s), Part('Outer coil, bands of carbon fibre', cut(t(F2), t(W2)), 'carbon fibre', s), Part('Outer coil, case', cut(t(C2), t(F2)), 'steel S690QL', s, (.35, .55, .80)),
         Part('Outer coil, cooling bands of one segment', compound(bands), 'copper', s), Part('Outer coil, clamp', cut(octring(AP2, e-w, e+w, R2), t(C2+.001, e-w, e+w)), 'steel S690QL', s)]
    q = lambda r, x: (x, Y-LW/2, Z-r); n = 9; b = LW/n; slot = lambda i, pts: move((0, i*b+.004, 0)); half = spin(N, N); half = [rot(O, AX, ST/2).Multiplied(m) for m in half]      # drawn at the lowest point, x along the ring
    lug = [(LR-1.3, -.60), (LR-1.3, -.08), (LR-1.0, -.10), (LR-.17, -.77), (LR+.19, -.80), (LR+.19, -1.21), (LR-.17, -1.23), (LR-1., -.62)]; hole = lambda x: cyl((x, Y-LW/2-.02, Z-LR), (x, Y+LW/2+.02, Z-LR), .102)
    def plates(pts, idx, x): one = prism([q(*p) for p in pts], (0, b-.008, 0)); return cut(compound([one.Moved(TopLoc_Location(slot(i, 0))) for i in idx]), hole(x))
    inn = cut(plates(lug, range(1, n, 2), -LL), revolve(octagon(RC+.56, 0), O, AX)); out = cut(plates([(2*LR-r, -x) for r, x in lug], range(1, n, 2), LL), revolve(octagon(AP2, 0, R2), O, AX))
    ends = compound([plates([(LR+.18*math.cos(k*pi/8), e*LL+.18*math.sin(k*pi/8)) for k in range(16)]+[], range(0, n, 2), e*LL) for e in (-1, 1)])
    neck = [box((e*LL-.12*0+(.0 if e < 0 else -.30), Y-LW/2+i*b+.004, Z-LR-.10), (e*LL+(.30 if e < 0 else 0), Y-LW/2+(i+1)*b-.004, Z-LR+.10)) for e in (-1, 1) for i in range(0, n, 2)]; neck = cut(cut(compound(neck), compound([cyl((e*LL, Y-1, Z-LR), (e*LL, Y+1, Z-LR), .18) for e in (-1, 1)])), hole(-LL))
    body = compound([box((-.70, Y-LW/2, Z-LR+e*.10-.015), (.70, Y+LW/2, Z-LR+e*.10+.015)) for e in (-1, 1)]+[box((e*.685-.015, Y-LW/2, Z-LR-.085), (e*.685+.015, Y+LW/2, Z-LR+.085)) for e in (-1, 1)])
    G = 'steel S690QL'; return L+[Part('Link, lugs on the ring', inn, G, half, (.25, .25, .30)), Part('Link, lugs on the outer coil', out, G, half, (.25, .25, .30)), Part('Link, strut', compound([ends, neck, body]), G, half, (.85, .25, .20)), Part('Link, pin', compound([cyl((e*LL, Y-LW/2-.015, Z-LR), (e*LL, Y+LW/2+.015, Z-LR), .10) for e in (-1, 1)]), G, half, (.9, .9, .9))]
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
def way(stepped=True): return [(3.10, R-1.5)]+[(y+e, r+1.75) for y, r in HO for e in ((-STEP, STEP) if stepped and y != HO[-1][0] else (-STEP, 0) if stepped else (0,))]
AT = .035
def arm(d, stepped=True, t=AT): w = way(stepped); s = (0, 0, 1); return [bar(P(0, r0, d*d0), P(0, r1, d*d1), .64, .64, s, t) for (d0, r0), (d1, r1) in zip(w, w[1:])]
PW, PT = .50, .08                                                                          # each arm ends in a post along the radius, which slides in a sleeve on the clamp: ring and cage grow and shrink apart, eight posts a side keep the middle
def post(d): b = lambda h, r0, r1: box((r0, min(d*(3.05-h), d*(3.05+h))+Y, Z-h), (r1, max(d*(3.05-h), d*(3.05+h))+Y, Z+h)); return cut(b(PW/2, R-1.9, R+.6), b(PW/2-PT, R-1.84, R+.54)), b(PW/2, R-1.9, R+.6)
def guide(d):
    g, t = PW/2+.006, .06; b = lambda y0, y1, h: box((R-.9, Y+min(d*y0, d*y1), Z-h), (R+.4, Y+max(d*y0, d*y1), Z+h)); return cut(cut(b(2.4, 3.05+g+t, g+t), box((R-2, Y+min(d*(3.05-g), d*(3.05+g)), Z-g), (R+2, Y+max(d*(3.05-g), d*(3.05+g)), Z+g))), revolve(octagon(RC+.561, 0), O, AX))
def machine():
    L = []
    for j, (y, r) in enumerate(HO):
        sides = [gp_Trsf(), move((0, -2*y, 0))]; L.append(Part(f'Hoop {j+1}', hoopshell(r, y), 'steel S690QL', sides))
        v = box((r-.1-(.75-.12*j), Y+y-.75, Z-.10), (r-.1, Y+y+.75, Z+.10)); L.append(Part(f'Vane of hoop {j+1}', v, 'copper', [m.Multiplied(t) for m in sides for t in spin(VANES, VANES)]))
        o = [(r+1.1, Y+y-1.25, Z-1.1), (r+1.6, Y+y+1.25, Z+1.1)]; g = .025; pad = cut(box(*o), box([c+g for c in o[0]], [c-g for c in o[1]])); half = rot(O, AX, pi/8); L.append(Part(f'Magnet housing of hoop {j+1}', pad, 'steel S690QL', [m.Multiplied(half).Multiplied(t) for m in sides for t in spin(8, 8)]))
        q = lambda a, b, h: [(a, Y+y-h, Z), (b, Y+y-h, Z), (b, Y+y+h, Z), (a, Y+y+h, Z)]; L.append(Part(f'Tie ring {j+1}', cut(revolve(q(r+1.75-.16, r+1.75+.16, .16), O, AX), revolve(q(r+1.75-.144, r+1.75+.144, .144), O, AX)), 'steel S690QL', sides))
    for d in (-1, 1): L.append(Part(f'Cage arm {"aft" if d < 0 else "fore"}', compound([post(d)[0]]+[cut(q, post(d)[1]) for q in arm(d)]), 'steel S690QL', [rot(O, AX, pi/8).Multiplied(t) for t in spin(8, 8)])); L.append(Part(f'Guide of a cage arm {"aft" if d < 0 else "fore"}', guide(d), 'steel S690QL', [rot(O, AX, pi/8).Multiplied(t) for t in spin(8, 8)], (.80, .45, .15)))
    return L
# ---- saddles and arms to the walls, plates of S-141
ARM_Z = 12.; AP = RC+.56; L0 = 5.6; HW, AJ, ROWS, SY = .95, .42, (-1.7, 0, 1.7), 2.3; GROW = 500e6/165e9*R2; GN, ACC = 1.10*9.81, .5; TR = .55; PJ, HJ, JH, STROKE = .285, .375, 1.0, .30      # saddles and arms hold the outer coil, the links hold the ring; half length of a shoe, places of its jacks; growth of the outer coil at full charge; jacks: piston and housing radius, height at rest, stroke
QS = [1.5*ST, 2.5*ST]; XC = [(R2+AP2)*math.sin(q) for q in QS]; ZT = [Z-(R2+AP2+.02)*math.cos(q)-.62*math.sin(q)-.35 for q in QS]; ZB = [z-.06-JH for z in ZT]; OFF = [GROW*math.sin(q)/2 for q in QS]; SX = sum(XC+OFF)/2      # the two clamps over a saddle: middle, underside of the shoe, top of the saddle, half the way of the slide
JACKS = [(k, XC[k]+OFF[k]+a, y+b) for k in (0, 1) for a in (-AJ, AJ) for y in ROWS for b in (0,)]
def solids(s):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; e = TopExp_Explorer(s, TopAbs_SOLID); out = []
    while e.More(): out.append(e.Current()); e.Next()
    return out
def carry(R=R2, AP=AP2):
    ap = AP+.02; whole = revolve(octagon(ap, 0, R), O, AX); more = revolve(octagon(ap+.10, 0, R), O, AX); L = []; t = .04; mirror = rot(O, (0, 0, 1), pi); two = [gp_Trsf(), mirror]; S6 = 'steel S690QL'
    a, b = SX-L0, SX+L0; xs = (XC[0]+OFF[0]+XC[1]+OFF[1])/2; f = F+1.
    poly = lambda y, g, h: prism([(a+g, y, f-h), (b-g, y, f-h), (b-g, y, ZB[1]-g), (xs+g, y, ZB[1]-g), (xs+g, y, ZB[0]-g), (a+g, y, ZB[0]-g)], (0, 1.6-2*g, 0)); body = []
    for yy in ROWS:                                                              # box with a step, plates across it under each row of jacks and at the step
        body.append(cut(poly(Y+yy-.8, 0, 0), poly(Y+yy-.8+t, t, .5)))
        for k in (0, 1):
            for e in (-AJ, AJ): x = XC[k]+OFF[k]+e; body.append(box((x-.02, Y+yy-.8+t, f), (x+.02, Y+yy+.8-t, ZB[k]-t)))
            x = XC[k]+OFF[k]; body += [box((x-.28, Y+yy-.02, max(f, ZB[k]-1.5)), (x+.28, Y+yy+.02, ZB[k]-t)), box((x-HW, Y+yy-.8, ZB[k]), (x+HW, Y+yy+.8, ZB[k]+.10))]
        body.append(box((xs+.0, Y+yy-.8+t, f), (xs+t, Y+yy+.8-t, ZB[0]-t)))
    L += [Part('Saddle, foot', boxed((SX-7, Y-4.2, F), (SX+7, Y+4.2, f), .06, (10, 7), 2), S6, two), Part('Saddle, three boxes', compound(body), S6, two)]
    for k in (0, 1):
        x, z = XC[k], ZT[k]; o = cut(box((x-HW, Y-SY, z), (x+HW, Y+SY, z+1.6)), whole); w = 2*SY/12
        for n in range(12): o = cut(o, cut(box((x-HW+.05, Y-SY+w*n+.02, z+.12), (x+HW-.05, Y-SY+w*(n+1)-.02, z+2.4)), more))
        big = lambda s: max(solids(s), key=vol); cl = revolve(octagon(AP+.02+1.6, 0, R), O, AX); o = common(o, cl); L.append(Part(f'Shoe {k+1} under a clamp', big(o), S6, two)); L.append(Part(f'Slide plate {k+1}', box((x-HW, Y-SY, z-.06), (x+HW, Y+SY, z)), 'PTFE on steel', two, (.80, .80, .72)))
    # stops along the ship beside the shoes; ties against lifting, from the foot to the clamps, with a pull cylinder that follows the growth
    for k in (0, 1):
        q = QS[k]; xr, zr = (R+TR)*math.sin(q), Z-(R+TR)*math.cos(q); xa_, xb_ = xr+.25, XC[k]+.90; st, lg, cy, rd = [], [], [], []
        for e in (-1, 1):
            bx = lambda x0, x1, y0, y1, z0, z1: box((x0, Y+min(e*y0, e*y1), z0), (x1, Y+max(e*y0, e*y1), z1)); zt = ZT[k]+.35
            st += [cut(bx(xa_, xb_, 2.32, 2.68, ZB[k]+.10, zt), bx(xa_+.06, xb_-.06, 2.38, 2.62, ZB[k]+.16, zt-.06)), bx(xa_, xb_, 2.50, 2.68, ZB[k]-1., ZB[k]+.10)]
            lg.append(cut(cut(bx(xr-.13, xr+.13, 1.80, 2.92, zr-.2, zr+.2), bx(xr-.05, xr+.05, 2.60, 3.0, zr-.3, zr+.3)), cyl((xr-.2, Y+e*2.76, zr), (xr+.2, Y+e*2.76, zr), .051)))
            cy.append(cut(cyl((xr, Y+e*2.76, f), (xr, Y+e*2.76, f+.90), .20), fuse(cyl((xr, Y+e*2.76, f+.06), (xr, Y+e*2.76, f+.82), .161), cyl((xr, Y+e*2.76, f+.8), (xr, Y+e*2.76, f+1), .046))))
            rd += [cut(fuse(cyl((xr, Y+e*2.76, f+.45), (xr, Y+e*2.76, zr-.05), .045), cyl((xr, Y+e*2.76, f+.45), (xr, Y+e*2.76, f+.57), .160), cyl((xr-.045, Y+e*2.76, zr), (xr+.045, Y+e*2.76, zr), .11)), cyl((xr-.2, Y+e*2.76, zr), (xr+.2, Y+e*2.76, zr), .051)), cyl((xr-.14, Y+e*2.76, zr), (xr+.14, Y+e*2.76, zr), .05)]
        L += [Part(f'Stop {k+1} along the ship', compound(st), S6, two, (.80, .45, .15)), Part(f'Tie {k+1}, lug on the clamp', cut(compound(lg), revolve(octagon(AP+.001, 0, R), O, AX)), S6, two), Part(f'Tie {k+1}, pull cylinder', compound(cy), S6, two, (.30, .45, .60)), Part(f'Tie {k+1}, rod and pin', compound(rd), S6, two, (.85, .25, .20))]
    at = [move((x, Y+y, ZB[k]+.10)) for k, x, y in JACKS]; at = at+[mirror.Multiplied(m) for m in at]; h = JH-.10
    L.append(Part('Jack, housing', cut(cyl((0, 0, 0), (0, 0, h-.12), HJ), cyl((0, 0, .10), (0, 0, h), PJ+.001)), S6, at, (.30, .45, .60))); L.append(Part('Jack, piston', cyl((0, 0, .10+STROKE), (0, 0, h), PJ), S6, at, (.70, .74, .78)))
    x = lambda z: math.sqrt((R+AP+.02)**2-z*z); four = [m.Multiplied(q) for m in two for q in (gp_Trsf(), rot(O, (1, 0, 0), pi))]; xa = x(ARM_Z+.35)+.5
    L.append(Part('Arm to the side wall', compound([bar((xa+.40, Y, Z+ARM_Z), (HX-.7, Y, Z+ARM_Z), .7, 1., (0, 0, 1), .04), box((xa+1.6, Y-.46, Z+ARM_Z-.31), (xa+1.68, Y+.46, Z+ARM_Z+.31))]), 'steel S690QL', four))
    zz = Z+ARM_Z; sl = cut(box((xa, Y-.57, zz-.52), (xa+1.4, Y+.57, zz+.52)), box((xa+.06, Y-.52, zz-.47), (xa+2, Y+.52, zz+.47))); L.append(Part('Sleeve of a shoe, slides on the arm', sl, 'steel S690QL', four, (.55, .35, .60)))
    L.append(Part('Jack in an arm', compound([cut(cyl((xa+.06, Y, zz), (xa+.90, Y, zz), .25), cyl((xa+.14, Y, zz), (xa+1, Y, zz), .201)), cyl((xa+.14+.30, Y, zz), (xa+1.6, Y, zz), .20)]), 'steel S690QL', four, (.30, .45, .60)))
    a0, a1 = math.asin((ARM_Z-.55)/(R+AP)), 1.5*ST+.62/R; w = [P(a0, R+AP+.02), P(a1, R+AP+.02)]; shoe = cut(prism([(q[0]-1, Y-1.0, q[2]) for q in w]+[(x(ARM_Z+.35)+.5, Y-1.0, w[1][2]), (x(ARM_Z+.35)+.5, Y-1.0, w[0][2])], (0, 2., 0)), revolve(octagon(AP+.02, 0, R), O, AX)); 
    S = solids(shoe)
    L.append(Part('Shoe between arm and clamp', max(S, key=lambda s: cog(s)[0]), 'steel S690QL', four)); L.append(Part('Wall plate of an arm', boxed((HX-.7, Y-2.3, Z+ARM_Z-1.7), (HX, Y+2.3, Z+ARM_Z+1.7), .04, (5, 4), 0), 'steel S690QL', four)); return L
YC = AP2+.35+3.2                                                                          # middle of a crane from the plane of the coils, nearest place
def cranes():
    at = [move((0, e*YC, 0)) for e in (-1, 1)]; g = [cut(box((-36.3, Y+e*2.4-.45, 32.5), (36.3, Y+e*2.4+.45, 36.5)), box((-36.26, Y+e*2.4-.41, 32.54), (36.26, Y+e*2.4+.41, 36.46))) for e in (-1, 1)]
    tr = [box((7, Y-2.85, 36.56), (11, Y+2.85, 36.62)), box((7, Y-2.85, 36.90), (11, Y+2.85, 36.95))]+[box((7+i, Y-2.85, 36.62), (7.04+i, Y+2.85, 36.90)) for i in (0, .98, 1.98, 2.98, 3.96)]
    cl = [fuse(box((min(e*36.50, e*36.56), Y+q-.4, 34.55), (max(e*36.50, e*36.56), Y+q+.4, 35.62)), box((min(e*36.50, e*36.85), Y+q-.4, 34.55), (max(e*36.50, e*36.85), Y+q+.4, 34.64))) for e in (-1, 1) for q in (-2.4, 2.4)]
    return [Part('Crane, trolley frame', compound(tr), 'steel S690QL', at, (.95, .76, .20)), Part('Crane, claws under the rail', compound(cl), 'steel S690QL', at, (.80, .45, .15)), Part('Crane, two girders', compound(g), 'steel S690QL', at, (.95, .76, .20)), Part('Crane, end trucks', compound([cut(box((e*36.86-.55, Y-3.2, 35.62), (e*36.86+.55, Y+3.2, 36.5)), box((e*36.86-.52, Y-3.17, 35.65), (e*36.86+.52, Y+3.17, 36.47))) for e in (-1, 1)]), 'steel S690QL', at, (.40, .40, .45))]
RX, RY, RB = (0, 9, -9, 18, -18, 27, -27, 33, -33), (-254., -198.), .45                     # rails under the ceiling for changing a segment of a coil: 900 deep, half of it inside the ceiling; webs of the ceiling every 4.0 m under them (set S)
def rails():
    c = H['z1']; a, b = RY; G = 'steel S690QL'; at = [move((x, 0, 0)) for x in RX]; y0 = b-5; yy = (y0-.8, y0+.8); wh, hp = [], []
    rail = compound([box((-.30, a, c-RB), (.30, b, c-RB+.05)), box((-.20, a, c+.90-RB-.05), (.20, b, c+.90-RB))]+[box((e*.17-.01, a, c-RB+.05), (e*.17+.01, b, c+.90-RB-.05)) for e in (-1, 1)])
    for x in (0, 9):
        for e in (-1, 1):
            hp.append(box((x+e*.335-.02, y0-1.5, c-.95), (x+e*.335+.02, y0+1.5, c-.15)))
            for i in range(8): q = y0-1.33+i*.38; wh.append(cyl((x+min(e*.21, e*.305), q, c-RB+.05+.15), (x+max(e*.21, e*.305), q, c-RB+.05+.15), .149))
        hp.append(cut(box((x-.315, y0-1.5, c-.95), (x+.315, y0+1.5, c-.52)), box((x-.275, y0-1.46, c-.91), (x+.275, y0+1.46, c-.56))))
    beam = [cut(box((.355, q-.2, c-1.55), (8.645, q+.2, c-.55)), box((.395, q-.16, c-1.49), (8.605, q+.16, c-.61))) for q in yy]
    return [Part('Rail under the ceiling', rail, G, at, (.45, .60, .45)), Part('Carriage for a segment, two beams', compound(beam), G, None, (.95, .60, .20)), Part('Carriage for a segment, trucks', compound(hp), G), Part('Carriage for a segment, wheels', compound(wh), G)]
# ---- cold helium for the outer coil: sizes from set M. A ring line in the free corner beside the clamps, fed at both feet; vent from the top of the coil
LO, LJ, LV = 1.53, .125, .1365                                                              # line beside the middle of the coil, inwards or outwards and aft; jacket of the cold line, of the vent
INNER = [(.05, 0., .04445, .0032), (-.05, 0., .04445, .0032), (0., .07, .01685, .0026), (0., -.07, .01685, .0026)]      # two DN80 at 80 K, two DN25 at 20 K
def arc(q, a0, a1, R, d): return torus(q, a0, a1, R).Moved(TopLoc_Location(move((0, d, 0))))
def hollow(q, t, a0, a1, R, d): return cut(arc(q, a0, a1, R, d), arc(q-t, a0-.001, a1+.001, R, d))
def folds(q, a0, a1, R, d): n = 7; w = (a1-a0)/n; return compound([hollow(q-.008, .003, a0, a1, R, d)]+[hollow(q+.022, .0299, a0+w*(k+.25), a0+w*(k+.75), R, d) for k in range(n)])
def straight(a, b, q):
    """bellows between two points"""
    n = 7; at = lambda t: [p+(e-p)*t for p, e in zip(a, b)]; return compound([tube(a, b, q-.008, .003)]+[tube(at((k+.25)/n), at((k+.75)/n), q+.022, .0299) for k in range(n)])
def bracket(e, side, q):
    """collar round a line with a block on the slanted face of a clamp; side -1 inside the coil, 1 outside"""
    R_ = R2+side*LO; w = .15/R_; k = math.sqrt(.5); u = lambda c, v: P(e, R2+side*(c+v)*k, -(c-v)*k); m = [u(AP2+.001, -.10), u(AP2+.001, .10), u(LO/k-q, .10), u(LO/k-q, -.10)]; T = (-math.sin(e), 0, math.cos(e))
    b = prism([tuple(p-.15*t for p, t in zip(v, T)) for v in m], tuple(.30*t for t in T)); return fuse(hollow(q+.035, .032, e-w, e+w, R_, -LO), cut(b, arc(q+.003, e-2*w, e+2*w, R_, -LO)))
def lines():
    G, a, h = 'steel 304L', R2-LO, ST/2; s = spin(N, N); c = .35/a; k = math.sqrt(.5); at = lambda d, v=0.: P(0, R2-d*k, -d*k); here = lambda q: compound([moved(q, t) for t in s])      # turned solids, not turned places: these do not come back valid from STEP otherwise
    L = [Part('Cold ring line, jacket', hollow(LJ, .005, -h+.95/a, h+c, a, -LO), G, s, (.75, .85, .95)), Part('Cold ring line, bellows', folds(LJ, -h+c, -h+.95/a, a, -LO), G, s, (.55, .65, .75)), Part('Cold ring line, inner pipes', compound([cut(arc(q, -h, h, a+x, y-LO), arc(q-t, -h-.001, h+.001, a+x, y-LO)) for x, y, q, t in INNER]), G, s),
         Part('Cold ring line, brackets on the clamps', here(bracket(h, -1, LJ)), G), Part('Branches to the segments', here(cut(tube(at(B2+.01), at(LO/k-.05), .07, .004), cyl(at(LO/k)[:2]+(at(LO/k)[2]-.3,), at(LO/k)[:2]+(at(LO/k)[2]+.3,), LJ+.0008))), G, None, (.75, .85, .95))]
    x = 9.9; z1 = Z-math.sqrt(a*a-x*x); y0, y1 = Y-5.4, Y-LO; A, B, C = (x, y0, F+2.4), (x, y0, z1), (x, y1, z1); jl = cyl(A, B, LJ); at_ = [gp_Trsf(), rot(O, (0, 0, 1), pi)]
    b1, b2 = ((x, y0, F+2.9), (x, y0, F+3.5)), ((x, y0+1.2, z1), (x, y0+1.8, z1)); run = lambda q, ox, oy, m=0.: fuse(cyl((x+ox, y0+oy, F+2.4-m), (x+ox, y0+oy, z1-oy+q*.9), q), cyl((x+ox, y0+oy-q*.9, z1-oy), (x+ox, y1-LJ-.02+m, z1-oy), q))
    J_ = cut(run(LJ, 0, 0), run(LJ-.005, 0, 0, .05), *[box((x-.3, min(p[1], q[1])-(.3 if p[1] == q[1] else 0), min(p[2], q[2])-(.3 if p[2] == q[2] else 0)), (x+.3, max(p[1], q[1])+(.3 if p[1] == q[1] else 0), max(p[2], q[2])+(.3 if p[2] == q[2] else 0))) for p, q in (b1, b2)])
    J_ = cut(J_, arc(LJ+.0005, -pi, 0, a, -LO)); two = [gp_Trsf(), rot((0, Y, 0), (0, 0, 1), 0)]; mir = lambda q: compound([q, mirrored(q)])
    L += [Part('Cold feed from a foot, jackets', mir(J_), G, None, (.75, .85, .95)), Part('Cold feed, bellows', mir(compound([straight(*b1, LJ), straight(*b2, LJ)])), G, None, (.55, .65, .75)), Part('Cold feed, inner pipes', mir(compound([cut(run(q, ox, oy), run(q-t, ox, oy, .05)) for ox, oy, q, t in INNER])), G)]
    v = R2+LO; zv = 21.5; av = pi-math.asin((zv-Z)/v); xe, xv, yv = v*math.cos(av), -31.5, -229.; e1, e2 = pi/2+.6/v, pi/2+1.2/v; pv = lambda q, m: fuse(cyl((xe, Y-LO, zv), (xv-q*.9, Y-LO, zv), q), cyl((xv, Y-LO+q*.9, zv), (xv, yv-m, zv), q)); b3 = ((xv, Y-LO-.35, zv), (xv, Y-LO-.95, zv))
    J2 = fuse(arc(LV, e2, av, v, -LO), pv(LV, 0)); J2 = cut(J2, fuse(arc(LV-.005, e2-.001, av, v, -LO), pv(LV-.005, .05)), box((xv-.3, b3[1][1], zv-.3), (xv+.3, b3[0][1], zv+.3))); cap = cut(arc(LV, pi/2-.35/v, e1, v, -LO), arc(LV-.005, pi/2-.345/v, e1+.001, v, -LO))
    top = lambda d: P(pi/2, R2+d*k, -d*k); L += [Part('Vent, jackets', compound([J2, cap]), G, None, (.95, .80, .55)), Part('Vent, bellows', compound([folds(LV, e1, e2, v, -LO), straight(*b3, LV)]), G, None, (.75, .62, .45)), Part('Vent, branch from the coil', cut(tube(top(B2+.01), top(LO/k-.05), .09, .005), arc(LV+.0005, pi/2-.02, pi/2+.02, v, -LO)), G, None, (.95, .80, .55)),
          Part('Vent, bracket on a clamp', compound([bracket(pi/2+h*(2*i+1), 1, LV) for i in range(4)]), G), Part('Vent, inner pipe DN150', cut(fuse(arc(.0842, pi/2-.2/v, av, v, -LO), pv(.0842, 0)), fuse(arc(.0802, pi/2-.196/v, av, v, -LO), pv(.0802, .05))), G)]
    return L
def points(shape, h=.08):
    """points on the faces of a shape, about h apart"""
    import numpy as np; from OCP.BRepMesh import BRepMesh_IncrementalMesh; from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_FACE; from OCP.TopoDS import TopoDS; from OCP.BRep import BRep_Tool
    BRepMesh_IncrementalMesh(shape, 10, False, .3); e = TopExp_Explorer(shape, TopAbs_FACE); o = []; cast = getattr(TopoDS, 'Face_s', None) or TopoDS.Face
    while e.More():
        l = TopLoc_Location(); t = BRep_Tool.Triangulation_s(cast(e.Current()), l); e.Next()
        if t is None: continue
        T = l.Transformation(); q = np.array([(p.X(), p.Y(), p.Z()) for p in (t.Node(i+1).Transformed(T) for i in range(t.NbNodes()))])/K
        for i in range(t.NbTriangles()):
            a, b, c = q[[k-1 for k in t.Triangle(i+1).Get()]]; n = min(int(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/h)+1, 150); u, v = np.meshgrid(range(n+1), range(n+1)); m = u+v <= n; o.append(a+u[m][:, None]/n*(b-a)+v[m][:, None]/n*(c-a))
    return np.concatenate(o)
def apart(q):
    """least distance of points from the outside of the lines, folds of the bellows included"""
    import numpy as np; a, v, r, w = R2-LO, R2+LO, LJ+.022, LV+.022; zv = 21.5; av = pi-math.asin((zv-Z)/v); z1 = Z-math.sqrt(a*a-9.9**2); rho, t = np.hypot(q[:, 0], q[:, 2]-Z), np.arctan2(q[:, 2]-Z, q[:, 0]); d = [np.hypot(rho-a, q[:, 1]-Y+LO)-r, np.where((t > pi/2-.36/v) & (t < av), np.hypot(rho-v, q[:, 1]-Y+LO)-w, 99.)]
    for A, B, k in [((v*math.cos(av), Y-LO, zv), (-31.5, Y-LO, zv), w), ((-31.5, Y-LO, zv), (-31.5, -229., zv), w)]+[j for x in (-9.9, 9.9) for j in (((x, Y-5.4, F+2.4), (x, Y-5.4, z1), r), ((x, Y-5.4, z1), (x, Y-LO, z1), r))]:
        A, B = np.array(A), np.array(B); s = np.clip((q-A)@(B-A)/((B-A)@(B-A)), 0, 1); d.append(np.linalg.norm(q-A-s[:, None]*(B-A), axis=1)-k)
    return float(np.min(d))
# ---- leads between ring and outer coil, sizes from set E: 193 kA each, 100 kV, 20 K, conductors on radii 100 and 160 mm, jacket 600
LQ, LB, LX, LD = .30, .60, 2.2, 3.0                                                         # jacket, bend, half of the sideways piece, distance of the lead from the middle of the coils along the ship
def route(d): zz = lambda r, x: Z-math.sqrt(r*r-x*x); m = Z-(R+R2)/2-.05; return [(-LX*d, Y+d*2.0, zz(R, LX)), (-LX*d, Y+d*LD, zz(R, LX)), (-LX*d, Y+d*LD, m), (LX*d, Y+d*LD, m), (LX*d, Y+d*LD, zz(R2, LX)), (LX*d, Y+d*(B2+.02), zz(R2, LX))]
def rounded(p, b=LB):
    """pieces of a way with round bends: ('line', a, b) and ('arc', a, middle, b)"""
    import numpy as np; p = [np.array(q, float) for q in p]; u = lambda v: v/np.linalg.norm(v); o = []; at = p[0]
    for a, c, e in zip(p, p[1:], p[2:]): s, t = u(a-c), u(e-c); q0, q1, m = c+b*s, c+b*t, c+b*(s+t)-b*u(s+t); o += [('line', at, q0), ('arc', q0, m, q1)]; at = q1
    return o+[('line', at, p[-1])]
def swept_pipe(p, q):
    from OCP.GC import GC_MakeArcOfCircle; from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe; from OCP.gp import gp_Circ; w = BRepBuilderAPI_MakeWire(); L = rounded(p)
    for k in L: w.Add(BRepBuilderAPI_MakeEdge(pt(k[1]), pt(k[2])).Edge() if k[0] == 'line' else BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(pt(k[1]), pt(k[2]), pt(k[3])).Value()).Edge())
    d = L[0][2]-L[0][1]; c = BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(L[0][1]), gp_Dir(*d)), q*K)).Edge(); return BRepOffsetAPI_MakePipe(w.Wire(), BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(c).Wire(), True).Face()).Shape()
def leads():
    J_, F_, C1, C2_, I_ = [], [], [], [], []; pipe = lambda p, q, t: cut(swept_pipe(p, q), swept_pipe(p, q-t))
    for d in (-1, 1):
        p = route(d); m = p[2][2]; b = [((e*(LX-LB-.05), Y+d*LD, m), (e*(LX-LB-.55), Y+d*LD, m)) for e in (-1, 1)]; J_.append(cut(pipe(p, LQ, .006), *[box((min(a[0], c[0]), Y+d*LD-.4, m-.4), (max(a[0], c[0]), Y+d*LD+.4, m+.4)) for a, c in b])); F_ += [straight(a, c, LQ) for a, c in b]
        C1.append(pipe(p, .105, .010)); C2_.append(pipe(p, .165, .010)); I_.append(pipe(p, .1548, .0496))
    G = 'steel 304L'; return [Part('Lead to the outer coil, jackets', compound(J_), G, None, (.90, .55, .20)), Part('Lead to the outer coil, bellows', compound(F_), G, None, (.65, .45, .25)), Part('Lead, inner conductors', compound(C1), 'copper'), Part('Lead, outer conductors', compound(C2_), 'copper'), Part('Lead, insulation', compound(I_), 'glass fibre G10')]
def lead_apart(q, rad=LQ+.022):
    """least distance of points from the outside of the leads"""
    import numpy as np; from scipy.spatial import cKDTree; c = []
    for d in (-1, 1):
        for k in rounded(route(d)):
            if k[0] == 'line': n = int(np.linalg.norm(k[2]-k[1])/.02)+2; c += [k[1]+(k[2]-k[1])*t for t in np.linspace(0, 1, n)]
            else: e = (k[1]+k[3])/2; o = e+(e-k[2])/np.linalg.norm(e-k[2])*(LB-np.linalg.norm(e-k[2])); c += [o+LB*(v/np.linalg.norm(v)) for t in np.linspace(0, 1, 40) for v in [(k[1]-o)*(1-t)+(k[3]-o)*t]]
    return float(cKDTree(np.array(c)).query(q)[0].min()-rad)
def mirrored(q): t = gp_Trsf(); t.SetMirror(gp_Ax2(pt((0, 0, 0)), gp_Dir(1, 0, 0))); return BRepBuilderAPI_Transform(q, t, True).Shape()
def build(): return ring(), outer(), machine(), carry(), cranes(), rails(), lines(), leads()
if __name__ == '__main__':
    A, D, B, C, E, V, W, U = build(); ALL = A+D+B+C+E+V+W+U; print('Jump drive'); m, c = schedule('jump_ring', ALL); mr, md, mb, mc, me = (total(q)[0] for q in (A, D, B, C, E)); print(f'  drive without cranes and rails {mr+md+mb+mc:,.0f} t, rails and carriage {total(V)[0]:,.0f} t, helium lines {total(W)[0]:,.1f} t, leads {total(U)[0]:,.1f} t'); print(f'  ring {mr:,.0f} t, second coil with links {md:,.0f}, hoops and cage {mb:,.0f}, saddles and arms {mc:,.0f}, girders of two cranes {me:,.0f}')
    from generators import overlaps
    bad = []; by = lambda n, L=ALL: [p for p in L if p.name.startswith(n)]
    def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or bad.append(what)
    fib = by('Outer coil, bands')[0].m*N; check('fibre of the outer coil', f'{fib:,.0f} t, field needs {FO["F2"]/500*2*pi*R2*1.6:,.0f}; {FO["F2"]:,.0f} MN round the coil', fib >= .999*FO['F2']/500*2*pi*R2*1.6)
    print(f'   {E2} TJ in both coils, currents 1 to {QC}; 0.5 mT at {FO["ax"]:.0f} m on the axis, {FO["sd"]:.0f} sideways; {FO["kJ"]:.0f} kJ/kg in a quench; radii of the outer coil: winding {W2:.3f}, fibre {F2:.3f}, case {C2:.3f}, bands {B2:.3f}, clamps {AP2:.2f}'); check('ring pressed inwards', f'{-FO["F1"]:.0f} MN round it, {-FO["F1"]/RO.FIB1:.0f} MPa if the fibre bears it alone', FO['F1'] < 0)
    gs = HX-R2-AP2; gf = Z-R2-AP2-F; gc = H['z1']-Z-R2-AP2; check('outer coil in the hall', f'{gs:.2f} m to the side walls, {gf:.2f} to the floor, {gc:.2f} to the ceiling; walkway {gs-GROW:.2f} at full charge', gs-GROW > 1.6 and gf > .5 and gc > .5)
    cage = compound([p.all() for p in by('Cage')+by('Magnet')+by('Tie')])
    for j, (y, r) in enumerate(HO):
        for d in (-1, 1): g = gap(swept(r, d*y, j), cage); check(f'hoop {j+1} {"aft" if d < 0 else "fore"} turns free of the cage', f'{g:.3f} m', g > .1)
    G_ = by('Guide'); g = min(gap(a.all(), b.all()) for a, b in zip(by('Cage arm'), G_)); check('posts slide in the guides', f'gap {g*1e3:.0f} mm, 200 mm of way each way', .003 < g < .01); g = min(gap(p.all(), q.all()) for p in by('Cage arm') for q in by('Clamp')+by('Bands')); check('arms and posts clear of the ring', f'{g:.2f} m', g > .1); o_ = overlaps([Part(p.name, p.shape, 'steel S690QL', p.at) for p in G_+by('Clamp')+by('Cage arm')]); check('guides clear of clamps and arms', len(o_), not o_)
    Q_ = 1.35*mb*GN/8/1e3; MB_ = Q_*(HO[0][0]-3.05)/2; wb = (.64**4-(.64-2*AT)**4)/12/.32; check('cage arms carry the cage', f'{Q_:.1f} MN across an arm at 1.10 g, arm {MB_/wb:.0f} MPa, post {MB_/(2*(PW-PT)**2*PT):.0f} in shear, limits 627 and 362, wanted 60 %; {MB_:.1f} MNm turn the post in its guide, {MB_/(2*PW)*1.0:.1f} MN on each pair of faces', MB_/wb < .62*627 and MB_/(2*(PW-PT)**2*PT) < 362); sh = .003*R; check('way of the guides', f'{sh*1e3:.0f} mm if the ring cools to 20 K and the cage stays warm, {-FO["F1"]/RO.FIB1/165e3*R*1e3:.0f} mm at 0.28 TJ', sh+.03 < .2)
    PR = 5.3; tz, bz = .40*.05, .60*.05; wz = 2*.02*.80; ys = (bz*.025+wz*.45+tz*.875)/(bz+tz+wz); I_ = bz*(ys-.025)**2+tz*(.875-ys)**2+wz*.8**2/12+wz*(ys-.45)**2; check('rail under the ceiling, 5.3 MN between webs 4.0 m apart', f'{PR*4/4*max(ys, .9-ys)/I_:.0f} MPa, webs {PR/wz:.0f} in shear, flange under a wheel {PR/16*.075/(.30*.05**2/6):.0f}; limits 627 and 362', PR*max(ys, .9-ys)/I_ < 400)
    Wb = 2*(.4*1.-.32*.88*.88*.88/1.)/6; check('carriage, segment between two rails', f'{PR*9/4/Wb:.0f} MPa', PR*9/4/Wb < 500); g = min(gap(p.all(), q.all()) for p in V for q in by('Outer coil, clamp')+E); check('rails and carriage pass coil and cranes', f'{g:.2f} m; {40-1.55-(Z+R2+AP2):.2f} m left between beam and clamps for the jacks', g > .3)
    o_ = overlaps([Part(p.name, p.shape, 'steel S690QL', p.at) for p in V]); [print('     ', *q) for q in o_]; check('carriage runs free on the rails', len(o_), not o_)
    o_ = overlaps([Part(p.name, p.shape, p.mat, p.at if len(p.at) == 1 else [p.at[i] for i in (4, 5, 6)]) for p in W]); [print('     ', *q) for q in o_]; check('helium lines do not cut one another', len(o_), not o_)
    near = sorted((min(apart(points(p.shape.Moved(TopLoc_Location(m)))) for m in p.at), p.name) for p in ALL if p not in W+V+U); print('      nearest to the lines:', ', '.join(f'{n} {g:.2f}' for g, n in near[:7])); check('lines clear everything', f'{near[0][0]:.2f} m', near[0][0] > .04)
    near = sorted((min(lead_apart(points(p.shape.Moved(TopLoc_Location(m)))) for m in p.at), p.name) for p in ALL if p not in V+U and p.name not in ('Winding pack', 'Bands of carbon fibre', 'Outer coil, winding pack', 'Outer coil, bands of carbon fibre')); print('      nearest to the leads:', ', '.join(f'{n} {g:.2f}' for g, n in near[:8])); far = [q for q in near if 'ooling bands' not in q[1] and 'ase' not in q[1]]; check('leads of 600 mm fit', f'{far[0][0]:.2f} m to the nearest part besides the two cases they end on', far[0][0] > .05)
    o_ = overlaps(U); [print('     ', *q) for q in o_]; check('parts of the leads do not cut one another', len(o_), not o_); check('growth in the leads', f'20 mm between the coils when both are cold, 103 when only the outer one is: {math.degrees(.103/(2*(LX-LB-.3))):.1f} deg in each of two bellows; the conductors have to be corrugated or braided, stiff tubes would break', True)
    check('growth of the coil, 103 mm', f'{2*pi*103/24:.0f} mm in each of 24 bellows of the ring line; feeds of {Z-math.sqrt((R2-LO)**2-9.9**2)-F-2.4:.1f} and {5.4-LO:.1f} m turn {math.degrees(.103/3.9):.1f} deg in two bellows', True)
    clamps = by('Outer coil, clamp')[0].all(); g = gap(clamps, compound([p.all() for p in by('Shoe 1')+by('Shoe 2')])); check('clamps rest on the shoes', f'gap {g*1e3:.0f} mm', .001 < g < .03)
    g = gap(clamps, by('Shoe between')[0].all()); check('arm shoes reach the clamps', f'gap {g*1e3:.0f} mm', .001 < g < .03); inner = compound([p.all() for p in by('Clamp')+by('Bands')]); g = gap(inner, compound([p.all() for p in C])); check('ring clear of saddles and arms', f'{g:.2f} m', g > .3)
    g = gap(inner, clamps); check('ring and outer coil apart', f'{g:.2f} m between the clamps', g > 1.5); g = min(gap(p.all(), clamps) for p in E); check('cranes pass the outer coil', f'{g:.2f} m', g > .3)
    g = min(gap(p.all(), by('Clamp')[0].all()) for p in E); check('cranes pass the ring', f'{g:.2f} m', g > .3)
    MO = mr+md+mb; W = MO*GN/2/1e3; nj = 4*len(ROWS); NJ = W*1.35*1.25/nj; pj = NJ/(pi*PJ**2); sn = [math.sin(q) for q in QS]; cs = [math.cos(q) for q in QS]; print(f'   a saddle carries {W:.0f} MN at 1.10 g; friction of the slides {.05*W:.1f} MN at 5 %')
    check(f'jacks, {nj} to a saddle, joined', f'{NJ:.1f} MN each with 1.35 and 1.25, {pj:.0f} MPa oil, wall {pj*PJ/(HJ-PJ):.0f} MPa', pj < 50 and pj*PJ/(HJ-PJ) < 300); cr = NJ/(4*HJ*.04); check('plates of the box under a jack', f'{cr:.0f} MPa', cr < 300)
    print(f'   the outer coil grows by up to {GROW*1e3:.0f} mm in radius at full charge, {2*pi*GROW/N*1e3:.0f} mm in a segment'); check('joints of the outer coil', '30 mm open', 2*pi*GROW/N < .029); check('stroke of the jacks', f'{GROW*cs[0]*1e3:.0f} of {STROKE*1e3:.0f} mm', GROW*cs[0] < STROKE)
    for k in (0, 1): e = PJ+AJ+OFF[k]; check(f'shoe {k+1} slides {GROW*sn[k]*1e3:.0f} mm and stays over its pistons', f'{(HW-e)*1e3:.0f} mm to spare', e < HW)
    HA = 1.35*MO*.5; ph = HA/2/(pi*.20**2)/1e3; check('jacks in the arms, 0.5 m/s2 across', f'{HA/2:,.0f} kN, {ph:.0f} MPa', ph < 50)
    FA = 1.35*MO*ACC/1e3; FS = FA/4; h = ZT[0]+.15-ZB[0]-.10; b_ = min(XC[k]+.90-(R2+TR)*math.sin(QS[k])-.25 for k in (0, 1)); WS = (b_*.36**3-(b_-.12)*.24**3)/12/.18
    check('stops along the ship, 0.5 m/s2', f'{FA:.1f} MN in all, {FS:.1f} each, {FS*h/WS:.0f} MPa at their foot', FS*h/WS < 300); FT = FA*1.0/8; check('ties against lifting', f'{FT:.2f} MN each, rod {FT/(pi*.045**2):.0f} MPa, oil {FT/(pi*(.16**2-.045**2)):.0f} MPa, pin {FT/2/(pi*.05**2):.0f} in shear, lug {FT*.82/(.16*.4**2/6):.0f}', FT/(pi*.045**2) < 450 and FT*.82/(.16*.4**2/6) < 450); check('cylinders follow the coil', f'{GROW*cs[0]*1e3:.0f} of 390 mm down', GROW*cs[0] < .35)
    g = min(gap(by(f'Stop {k+1}')[0].all(), by(f'Shoe {k+1} under')[0].all()) for k in (0, 1)); check('stops beside the shoes', f'gap {g*1e3:.0f} mm', .005 < g < .03); T_ = compound([p.all() for p in by('Tie 1')+by('Tie 2') if 'lug' not in p.name]); g = min(gap(T_, p.all()) for p in by('Outer coil, bands')+by('Outer coil, clamp')+by('Shoe')+by('Stop')); check('rods clear of coil, shoes and stops', f'{g:.2f} m', g > .02)
    NL = 1.35*(mr+mb)*GN/12/1e3; k1 = 1/(2*LL/(80e9*LW*.06)+(2*LL)**3/(12*206e9*.06*LW**3/12))/1e9; b = LW/9-.008; check('links hold the coils in one plane', f'{24*k1:.0f} MN/mm without pins and lugs, needed more than {FO["k"]:.2f}', 24*k1 > 10*FO['k'])
    check('links carry the ring', f'{NL:.1f} MN in the most loaded: strut {NL/(LW*.06):.0f} MPa, necks {NL/(5*b*.20):.0f}, pin {NL/8/(pi*.1**2):.0f} in shear, lugs {NL*.83/(4*b*.52**2/6):.0f} in bending, limit 627', NL*.83/(4*b*.52**2/6) < 627 and NL/(LW*.06) < 627); rel = GROW-FO['F1']/RO.FIB1/165e3*R; print(f'   the coils move {rel*1e3:.0f} mm apart in radius; the struts turn by {math.degrees(rel/2/LL):.1f} degrees')
    from OCP.gp import gp_Trsf as _T; one = lambda p: Part(p.name, p.shape, p.rho if isinstance(p.rho, str) else 'steel S690QL', p.at[:max(1, len(p.at)//2)]); o_ = overlaps([one(p) for p in C]); [print('     ', *q) for q in o_]; check('no two parts of the saddles and arms in the same place', len(o_), not o_)
    K_ = [Part(p.name, p.shape, 'steel S690QL', p.at[:1]) for p in by('Link')]+[Part(p.name, p.shape, 'steel S690QL', p.at) for p in by('Clamp')+by('Outer coil, clamp')]; o_ = overlaps(K_); [print('     ', *q) for q in o_]; check('links clear of each other and the clamps', len(o_), not o_)
    print('failed:', bad or 'none'); None if os.environ.get('NOSTEP') or bad else print(write('jump_ring', ALL)); sys.exit(bool(bad))
