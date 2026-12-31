"""Inside of the windings of the jump drive (strips that spread a quench, E-199F; steel tubes for the helium, 26 MPa) and the helium lines of both coils: cold ring line of the ring, vent DN250 of each coil with a way out of every segment (M-241), relief plates of cases and jackets. Used by jump_ring.py.
usage: python jump_cold.py   checks, writes jump_cold_connections.csv"""
from kit import *
pi = math.pi; I0, VH, RHO_S = 193e3, 25e3, 5e-7                       # A of a lead, V over a circuit, ohm m of stainless steel in the cold (assumed 5e-7, warm 7e-7)
ASTRIP, INS, SLIT = 4400e-6, .001, .010                               # m2 of a strip; insulation on each face; gap between strips side by side
TO, TI = .006, .00475                                                 # tube 12 x 1.25
LAYERS = {'ring': (2, 2, 2, 2, 3, 3), 'outer': (1, 1, 2, 2, 2, 2)}    # strips side by side in the six layers from inside; circuits A and B by turns: 7 and 5 ways through a segment
TUBES = {'ring': 132, 'outer': 84}
MAT.update({'heater strip, stainless': (7900., (.85, .25, .15)), 'winding insulation': (1900., (.55, .68, .42)), 'helium tube, 316L': (7950.+(TI/TO)**2*(145-7950.), (.55, .75, .95))})
def layout(k, bore, rw):
    """new bore and the layers (radius, half thickness of steel, strips), so that the winding keeps its own area"""
    keep = pi*(rw**2-bore**2); n = len(LAYERS[k]); rb = bore
    for _ in range(60):
        L = [(rb+(rw-rb)*(i+1)/(n+1), m) for i, m in enumerate(LAYERS[k])]; L = [(r, ASTRIP/((2*pi*r-m*SLIT)/m)/2, m) for r, m in L]
        lost = sum(2*pi*r*(2*h+2*INS) for r, h, _ in L)+TUBES[k]*pi*TO**2; rb = math.sqrt(max(rw**2-(keep+lost)/pi, 1e-4))
    return rb, L
def tubes_at(k, rb, rw, L):
    """places of the tubes in the section: round rows in the middle of the winding layers, as many as fits the area"""
    e = [rb]+[v for r, h, _ in L for v in (r-h-INS, r+h+INS)]+[rw]; rows = [((a+b)/2, b*b-a*a) for a, b in zip(e[::2], e[1::2])]; s = sum(a for _, a in rows); n = [round(TUBES[k]*a/s) for _, a in rows]; n[-1] += TUBES[k]-sum(n)
    return [(r, 2*pi*(i+.5)/m) for (r, _), m in zip(rows, n) for i in range(m)]
def winding(J, k, R, bore, rw, a0, a1, at):
    """parts of one segment; J: module jump_ring"""
    rb, L = layout(k, bore, rw); T = lambda r: J.torus(r, a0, a1, R); ring_ = lambda r0, r1: cut(T(r1), T(r0)); nm = 'Winding of the ring' if k == 'ring' else 'Winding of the outer coil'
    P = tubes_at(k, rb, rw, L); from OCP.gp import gp_Circ
    def bar(r, t, q): 
        c = R+r*math.cos(t); f = BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(J.P(a0, c, r*math.sin(t))), gp_Dir(-math.sin(a0), 0, math.cos(a0))), q*K)).Edge()).Wire(), True).Face(); return BRepPrimAPI_MakeRevol(f, gp_Ax1(pt(J.O), gp_Dir(0, -1, 0)), a1-a0).Shape()
    def slit(r, h, t):
        u = lambda c, v: J.P(a0-.001, R+c*math.cos(t)-v*math.sin(t), c*math.sin(t)+v*math.cos(t)); g = SLIT/2; return BRepPrimAPI_MakeRevol(face([u(r-h-.01, -g), u(r+h+.01, -g), u(r+h+.01, g), u(r-h-.01, g)]), gp_Ax1(pt(J.O), gp_Dir(0, -1, 0)), a1-a0+.002).Shape()
    e = [rb]+[v for r, h, _ in L for v in (r-h-INS, r+h+INS)]+[rw]; bars = [bar(r, t, TO) for r, t in P]; pack = []
    for a, b in zip(e[::2], e[1::2]): pack.append(cut(ring_(a, b), *[q for q, (r, _) in zip(bars, P) if a < r < b]))
    st = {0: [], 1: []}; ins = []
    for i, (r, h, m) in enumerate(L): S = cut(ring_(r-h, r+h), *[slit(r, h, 2*pi*(j+.5)/m+.3*i) for j in range(m)]); st[i % 2].append(S); ins.append(cut(ring_(r-h-INS, r+h+INS), S))
    return [Part(nm, compound(pack), 'winding pack', at), Part(nm+', strips of circuit A (port C)', compound(st[0]), 'heater strip, stainless', at), Part(nm+', strips of circuit B (port D)', compound(st[1]), 'heater strip, stainless', at, (.95, .60, .15)), Part(nm+', insulation of the strips', compound(ins), 'winding insulation', at), Part(nm+', steel tubes with helium', compound(bars), 'helium tube, 316L', at)]
# ---- helium lines. A line is a list of pieces: arcs round the axis of the coils and straight pieces; q half size of the jacket
LVJ, LVI, TV = .178, .1365, .0093                                    # vent: jacket 356, pipe DN250 273 x 9.3 for 6 MPa
def geo(J):
    k = math.sqrt(2); g = .10; o = {}; loc = (J.AP+J_LJ(J)+g)/k; lov = (J.AP+LVJ+g)/k; l2 = (J.AP2+LVJ+g)/k
    o['cold'] = (J.R-loc, -loc, J.R, J.AP, J.BAND, -1, -1); o['vent1'] = (J.R+lov, -lov, J.R, J.AP, J.BAND, 1, -1); o['vent2'] = (J.R2-l2, l2, J.R2, J.AP2, J.B2, -1, 1); return o
def J_LJ(J): return J.LJ
ZV, YV, RX_, XF = 21.5, -229., 30.7, 6.2                                       # pipe of set M; radius on which the vent of the outer coil passes between the coils
def lines(J):
    G = 'steel 304L'; H = J.ST/2; s = J.spin(24, 24); g = geo(J); out = []; here = lambda q: compound([moved(q, t) for t in s]); C1, C2, C3 = (.75, .85, .95), (.55, .65, .75), (.95, .80, .55)
    def bracket(e, key, q):
        r, d, R0, ap, _, sr, sy = g[key]; k = math.sqrt(.5); c0 = abs(d)/k; u = lambda c, v: J.P(e, R0+sr*(c+v)*k, sy*(c-v)*k); T = (-math.sin(e), 0, math.cos(e)); w = .15/r
        b = prism([tuple(p-.15*t for p, t in zip(v, T)) for v in (u(ap+.001, -.10), u(ap+.001, .10), u(c0-q, .10), u(c0-q, -.10))], tuple(.30*t for t in T)); c = J.P(e, r, d); return compound([J.hollow(q+.035, .032, e-w, e+w, r, d), cut(b, cyl(tuple(p-t for p, t in zip(c, T)), tuple(p+t for p, t in zip(c, T)), q+.0355))])
    def branch(key, q, qi, ti, line, own):
        r, d, R0, ap, band, sr, sy = g[key]; k = math.sqrt(.5); at = lambda c: J.P(0, R0+sr*c*k, sy*c*k); c0 = abs(d)/k; o = [cut(tube(at(band+.01), at(c0-line*.6), q, .004), J.arc(line+.0008, -.03, .03, r, d))]
        return o+([cut(tube(at(band+.01), at(c0-own*.6), qi, ti), J.arc(own+.0004, -.03, .03, r, d))] if qi else [])
    # cold ring line of the ring, as that of the outer coil
    r, d = g['cold'][:2]; q = J.LJ; c = .35/r; x = XF; z1 = J.Z-math.sqrt(r*r-x*x); y0 = J.Y-5.4; ze = -25.0
    jk = J.hollow(q, .005, -H+.95/r, H+c, r, d); fb = J.folds(q, -H+c, -H+.95/r, r, d)
    out += [Part('Cold ring line of the ring, jacket', jk, G, s, C1), Part('Cold ring line of the ring, bellows', fb, G, s, C2), Part('Cold ring line of the ring, inner pipes', compound([cut(J.arc(v, -H, H, r+a, d+b), J.arc(v-t, -H-.001, H+.001, r+a, d+b)) for a, b, v, t in J.INNER]), G, s), Part('Cold ring line of the ring, brackets on the clamps', here(bracket(H, 'cold', q)), G), Part('Cold branches to the segments of the ring', here(compound(branch('cold', .07, 0, 0, q, 0))), G, None, C1)]
    b1, b2 = ((x, y0, ze+.5), (x, y0, ze+1.1)), ((x, y0+1.2, z1), (x, y0+1.8, z1)); run = lambda v, a, b, m=0.: fuse(cyl((x+a, y0+b, ze-m), (x+a, y0+b, z1-b+v*.9), v), cyl((x+a, y0+b-v*.9, z1-b), (x+a, J.Y+d-q-.02+m, z1-b), v))
    jf = cut(run(q, 0, 0), run(q-.005, 0, 0, .05), box((x-.3, y0-.3, b1[0][2]), (x+.3, y0+.3, b1[1][2])), box((x-.3, b2[0][1], z1-.3), (x+.3, b2[1][1], z1+.3)), J.arc(q+.0005, -pi, 0, r, d)); mir = lambda v: compound([v, J.mirrored(v)])
    out += [Part('Cold feed of the ring, jackets', mir(jf), G, None, C1), Part('Cold feed of the ring, bellows', mir(compound([J.straight(*b1, q), J.straight(*b2, q)])), G, None, C2), Part('Cold feed of the ring, inner pipes', mir(compound([cut(run(v, a, b), run(v-t, a, b, .05)) for a, b, v, t in J.INNER])), G)]
    # vents
    for key, nm in (('vent1', 'ring'), ('vent2', 'outer coil')):
        r, d = g[key][:2]; c = .35/r; br = branch(key, .055, .03015, .0039, LVJ, LVI)
        R0, sr, sy = g[key][2], *g[key][5:]; way = lambda q: cyl(J.P(0, R0+sr*1.2, sy*1.2), J.P(0, r, d), q)
        out += [Part(f'Vent of the {nm}, jacket', cut(J.hollow(LVJ, .005, -H+.95/r, H+c, r, d), way(.0545)), G, s, C3), Part(f'Vent of the {nm}, bellows', J.folds(LVJ, -H+c, -H+.95/r, r, d), G, s, (.75, .62, .45)), Part(f'Vent of the {nm}, pipe DN250', cut(J.arc(LVI, -H, H, r, d), J.arc(LVI-TV, -H-.001, H+.001, r, d), way(.0262)), G, s), Part(f'Vent of the {nm}, brackets on the clamps', here(bracket(H, key, LVJ)), G), Part(f'Vent of the {nm}, way out of each segment DN50, jacket', here(br[0]), G, None, C3), Part(f'Vent of the {nm}, way out of each segment DN50', here(br[1]), G)]
    p1, p2 = ways(J)
    for nm, W, key in (('ring', p1, 'vent1'), ('outer coil', p2, 'vent2')):
        r, d = g[key][:2]; f = lambda v, e: run_(W, v, e)
        own = J.arc(LVJ+.0008, 0, 2*pi, r, d); own_i = J.arc(LVI+.0006, 0, 2*pi, r, d); jac = cut(f(LVJ, 0), f(LVJ-.005, .05), own); pip = cut(f(LVI, 0), f(LVI-TV, .05), own_i)
        if key == 'vent2': jac, pip = [cut(v, cyl((W[-1][0], YV, ZV-1), (W[-1][0], YV, ZV+1), 1e-3)) for v in (jac, pip)]
        out += [Part(f'Vent of the {nm}, to the pipe of set M, jacket', jac, G, None, C3), Part(f'Vent of the {nm}, to the pipe of set M, DN250', pip, G)]
    return out+plates(J)
def run_(W, v, e):
    u = lambda a, b: [(q-p)/math.dist(a, b) for p, q in zip(a, b)]; o = []
    for i, (a, b) in enumerate(zip(W, W[1:])):
        n = u(a, b); a_ = [p-t*(e if i == 0 else v*.9) for p, t in zip(a, n)]; b_ = [p+t*(e if i == len(W)-2 else v*.9) for p, t in zip(b, n)]; o.append(cyl(a_, b_, v))
    return fuse(*o)
def ways(J):
    g = geo(J); r, d = g['vent1'][:2]; x = -math.sqrt(r*r-(ZV-J.Z)**2); a = math.asin((ZV-J.Z)/RX_); r2, d2 = g['vent2'][:2]; e = pi-a
    return [(x, J.Y+d-LVI*.5, ZV), (x, YV+.0, ZV)], [J.P(e, r2-LVI*.5, d2), J.P(e, RX_, d2), J.P(e, RX_, YV-J.Y)]
def plates(J):
    """relief plates: neck, flange, spring plate under a hood with the flange for the pipe"""
    g = geo(J); o = []; PL.clear(); G = 'steel 304L'; st = 9*J.ST/9
    def one(nm, p, q, ln, reach):
        x, y, z = p; s = reach; f = lambda a, b, r: cyl((x, y+s*a, z), (x, y+s*b, z), r); neck = cut(f(0, ln, q), f(-.1, ln+.1, q-.004)); fl = cut(f(ln-.02, ln, q+.05), f(ln-.1, ln+.1, q-.004)); pl = f(ln+.001, ln+.016, q+.02); hood = cut(f(ln+.001, ln+.26, q+.05), f(ln, ln+.25, q+.044)); hood = cut(hood, cyl((x, y+s*(ln+.13), z), (x, y+s*(ln+.13), z+q+.3), .0841)); stem = tube((x, y+s*(ln+.13), z+q+.03), (x, y+s*(ln+.13), z+q+.25), .0841, .003); stem = cut(stem, f(ln, ln+.25, q+.0501)); sp = tube((x, y+s*(ln+.017), z), (x, y+s*(ln+.249), z), .05, .008)
        PL.append((nm, x, y+s*(ln+.13), z+q+.25, 2*q)); return [neck, fl, pl, hood, stem, sp]
    A = []
    a1 = J.ST*8+(J.ST-1.1/J.R)/9; a2 = J.ST*9+(J.ST-1.1/J.R2)/11              # through the hole in a cooling band
    for nm, R0, cs, aa in (('case of the ring', J.R, J.CASE, (a1, a1+J.ST)), ('case of the outer coil', J.R2, J.C2, (a2+J.ST, a2+2*J.ST))):
        for i, a in enumerate(aa): A += one(f'{nm}, {i+1} of 2', J.P(a, R0, -cs+.002), .1095, .32 if R0 == J.R else .35, -1)
    for nm, key, q, a, sy in (('jacket of the cold line of the ring', 'cold', J.LJ, J.ST*8+.12, -1), ('jacket of the vent of the ring', 'vent1', LVJ, J.ST*8+.12, -1), ('jacket of the vent of the outer coil', 'vent2', LVJ, J.ST*9+.10, 1), ('jacket of the cold line of the outer coil', None, J.LJ, J.ST*9+.10, -1)):
        r, d = g[key][:2] if key else (J.R2-J.LO, -J.LO); A += one(nm, J.P(a, r, d+sy*(q-.004)), .0445, .20, sy)
    o.append(Part('Relief plates of cases and jackets, eight', compound([cut(v, *[J.arc(q_+.0006, 0, 2*pi, *t) for t, q_ in ((g['cold'][:2], J.LJ), (g['vent1'][:2], LVJ), (g['vent2'][:2], LVJ), ((J.R2-J.LO, -J.LO), J.LJ))]) if i % 6 == 0 else v for i, v in enumerate(A)]), G, None, (.95, .45, .15))); return o
PL = []
def tree(J):
    """middle lines of all the lines with their half sizes, for the least distance: rings (radius, place along the ship, size) and straight pieces"""
    g = geo(J); o = [(*g['cold'][:2], J.LJ+.022), (*g['vent1'][:2], LVJ+.022), (*g['vent2'][:2], LVJ+.022), (J.R2-J.LO, -J.LO, J.LJ+.022)]; w = []
    for x, r, d, z0 in ((XF, *g['cold'][:2], -25.), (9.9, J.R2-J.LO, -J.LO, J.F+2.4)): z1 = J.Z-math.sqrt(r*r-x*x); w += [(a, b, J.LJ+.022) for s in (-1, 1) for a, b in (((s*x, J.Y-5.4, z0), (s*x, J.Y-5.4, z1)), ((s*x, J.Y-5.4, z1), (s*x, J.Y+d, z1)))]
    return o, w+[(a, b, LVJ) for W in ways(J) for a, b in zip(W, W[1:])], J.Y, J.Z
def apart(T, q):
    import numpy as np; o, w, Y, Z = T; rho = np.hypot(q[:, 0], q[:, 2]-Z); d = [float(np.hypot(rho-r, q[:, 1]-Y-y).min()-k) for r, y, k in o]
    for A, B, k in w: A, B = np.array(A), np.array(B); s = np.clip((q-A)@(B-A)/((B-A)@(B-A)), 0, 1); d.append(float(np.linalg.norm(q-A-s[:, None]*(B-A), axis=1).min()-k))
    return min(d)
HEL = []
def numbers(J, check):
    lr, lo = J.ST*J.R, J.ST*J.R2; n1, n2 = sum(LAYERS['ring'][::2]), sum(LAYERS['outer'][::2]); L = 12*(lr*n1+lo*n2); Rk = RHO_S*L/ASTRIP; m = L*ASTRIP*7900; r1, L1 = layout('ring', J.BORE, J.R_W); r2, L2 = layout('outer', .2, J.W2)
    print(f'   strips: a circuit goes {n1} times through each segment of the ring, {n2} times through each of the outer coil, {L:,.0f} m of {ASTRIP*1e6:,.0f} mm2, {m/1e3:.0f} t, four {4*m/1e3:.0f} t; {Rk:.3f} ohm cold, {Rk*I0/1e3:.0f} kV at 193 kA, wanted {VH/1e3:.0f}')
    print(f'   bore of the ring {2*r1*1e3:.0f} mm (was {2*J.BORE*1e3:.0f}), of the outer coil {2*r2*1e3:.0f} (was 400); strips {min(2*h for _, h, _ in L1+L2)*1e3:.1f} to {max(2*h for _, h, _ in L1+L2)*1e3:.1f} mm thick; winding between two strips {(L1[1][0]-L1[0][0])*1e3:.0f} and {(L2[1][0]-L2[0][0])*1e3:.0f} mm')
    check('strips and tubes fit inside the old windings', f'bores of {2*r1*1e3:.0f} and {2*r2*1e3:.0f} mm left', min(r1, r2) > .05); check('volts of a circuit', f'{Rk*I0/1e3:.0f} kV', .75 < Rk*I0/VH < 1.25)
    V = pi*TI**2*24*(TUBES['ring']*lr+TUBES['outer']*lo); s = 26*TI/(TO-TI); check('steel tubes 12 x 1.25', f'{TUBES["ring"]} and {TUBES["outer"]} in a section, {V:.2f} m3 of helium, {V*145:.0f} kg at 145 kg/m3; {s:.0f} MPa at 26 MPa', s < 115)
    # cooling: the helium runs in the steel tubes, never in the bore; the bore is empty and may be as small as the maker likes
    for T_, Pk in ((300., 100.), (80., 60.), (22., 6.)):
        mu = {300.: 2.0e-5, 80.: 8.5e-6, 22.: 3.7e-6}[T_]; k_ = {300.: .152, 80.: .064, 22.: .028}[T_]; ro_ = 2.0e6/2077/T_*(1.0 if T_ > 30 else 1.05); mt = Pk*1e3/5250/max(5., .15*T_); o_ = []; dq = Pk*1e3/48
        for nm, l in (('ring', lr), ('outer', lo)): n = TUBES[nm]; m1 = mt/48/n; v = m1/ro_/(pi*TI**2); Re = 2*ro_*v*TI/mu; f = 64/Re if Re < 2300 else .316/Re**.25; Nu = 4. if Re < 2300 else .023*Re**.8*.7**.4; o_.append((f*l/2/TI*ro_*v*v/2, dq/(Nu*k_/2/TI*n*2*pi*TI*l), v))
        vl = mt/4/ro_/(pi*(.0412)**2); dl = .018*(pi*34/2)/.0825*ro_*vl*vl/2; print(f'   cooling at {T_:.0f} K with {Pk:.0f} kW: {mt:.2f} kg/s for both coils; in the tubes {max(q[2] for q in o_):.2f} m/s, {max(q[0] for q in o_):.0f} Pa, winding {max(q[1] for q in o_):.2f} K warmer than the gas; ring line DN80, a quarter of the way round {vl:.1f} m/s, {dl/1e3:.1f} kPa'); HEL.append((max(q[0] for q in o_), max(q[1] for q in o_), dl))
    check('helium cools every segment, little pressure lost', f'{max(q[0] for q in HEL)/1e3:.2f} kPa in the tubes, {max(q[2] for q in HEL)/1e3:.1f} in the ring line, of 2,000; the lines share evenly only if every segment has a throttle, {max(q[2] for q in HEL)/1e3*3:.0f} kPa', max(q[2] for q in HEL) < 6e4)
    f = 163/48; v = f/(35*pi*(.03015-.0039)**2); check('way out of a segment, DN50', f'{f:.1f} kg/s, {v:.0f} m/s at 60 K and 4.8 MPa', v < 150); s = 6*(LVI-TV)/TV; check('vent DN250 at 6 MPa', f'{s:.0f} MPa', s < 115)
    need = 2*.7*26e6/math.sqrt(2077*60)*pi*TI**2; have = .7*1.5e5/math.sqrt(2077*60)*pi*.1055**2; check('relief plate DN200 of a case', f'one broken tube, both ends, 26 MPa: {need:.1f} kg/s; one plate passes {have:.1f} at 150 kPa', have > need); s = 2.0*J.LJ/.005; check('jackets of the cold lines bear the 2 MPa of a broken pipe', f'{s:.0f} MPa; their bellows have to be made for it', s < 115)
def table(J):
    """connections for set M"""
    if not PL: plates(J)
    x2 = ways(J)[1][-1][0]; w = [(f'Cold feed of the ring, {n}', s*XF, J.Y-5.4, -25., 'jacket 250, inside 2 x DN80 at 80 K and 2 x DN25 at 20 K', 'from below; each feed is good for the whole coil') for s, n in ((1, 'starboard'), (-1, 'port'))]+[(f'Cold feed of the outer coil, {n}', s*9.9, J.Y-5.4, J.F+2.4, 'the same', 'from below, unchanged') for s, n in ((1, 'starboard'), (-1, 'port'))]
    w += [('Vent of the ring', ways(J)[0][-1][0], YV, ZV, 'DN250, 273 x 9.3, jacket 356', '24 ways DN50; pipe of set M goes on from here to port'), ('Vent of the outer coil', x2, YV, ZV, 'DN250, 273 x 9.3, jacket 356', '24 ways DN50; joins the same pipe')]+[(f'Relief plate, {n}', x, y, z, 'DN150', f'opens at 0.05 MPa over the vacuum side; neck {q*1e3:.0f}; upwards') for n, x, y, z, q in PL]
    with open(f'{HERE}/jump_cold_connections.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['connection', 'x', 'y', 'z', 'size', 'note']); [c.writerow([q[0], *(f'{v:.3f}' for v in q[1:4]), *q[4:]]) for q in w]
def files(J, ALL):
    """STEP: the drive with whole windings; the inside of the windings in a file of its own, one segment of each coil, the other 23 are alike (one file would be over 100 MB)"""
    W = [p for p in ALL if p.name.startswith('Winding of')]; o = [p for p in ALL if p not in W]
    for nm, R, bore, rw, j in (('Winding of the ring', J.R, layout('ring', J.BORE, J.R_W)[0], J.R_W, .012), ('Winding of the outer coil', J.R2, layout('outer', .2, J.W2)[0], J.W2, .015)):
        L = [p for p in W if p.name.split(',')[0] == nm]; a = J.ST/2-j/R; v = cut(J.torus(rw, -a, a, R), J.torus(bore, -a, a, R)); m = sum(p.m for p in L); MAT[nm+', mean'] = (m*1e3/vol(v), MAT['winding pack'][1]); o.append(Part(nm+' with strips and tubes, inside in jump_winding.step', v, nm+', mean', L[0].at))
    from OCP.Interface import Interface_Static as IS; from OCP.STEPCAFControl import STEPCAFControl_Writer; STEPCAFControl_Writer(); IS.SetIVal_s('write.surfacecurve.mode', 0)      # without the curves on the surfaces: a reader makes them again, the file is much smaller
    print(write('jump_ring', o)); IS.SetIVal_s('write.surfacecurve.mode', 1); print(write('jump_winding', [Part(p.name, p.shape, p.mat, p.at[:1], p.col) for p in W]))
if __name__ == '__main__':
    import jump_ring as J; table(J); numbers(J, lambda n, v, ok: print("   ", "ok  " if ok else "FAIL", n, v))
