"""Gas turbine, compressor, recuperator and cooler of the turbine generators: a closed loop of helium and xenon, 40 g/mol, 1,500 K at the turbine (choice of the owner of the ship). generators.py puts these parts together with gear and generator.
Figures: gas_cycle.py. Own first design; stresses, flow and heat transfer by hand formulas. Axes: x along the shaft of the set, measured from the old middle of the machine (of the electrical set), y away from the reactor, z = 0 on the floor."""
from kit import *
import gas_cycle as GC
from gas_values import *
from OCP.gp import gp_Circ
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge as ME, BRepBuilderAPI_MakeWire as MW, BRepBuilderAPI_MakeFace as MF
MAT.update({'steel P91': (7770., (.50, .52, .56)), 'nickel alloy 617': (8360., (.62, .55, .42)), 'titanium alloy': (4450., (.70, .72, .76)), 'SiC fibre composite': (2800., (.22, .24, .27)), 'ceramic fibre': (200., (.94, .92, .86)), 'recuperator core': (3360., (.72, .50, .34)), 'cooler core with sodium': (2600., (.45, .60, .72)), 'steel, forged': (7850., (.50, .52, .54)), 'steel, cast': (7850., (.62, .56, .42)), 'steel S355': (7850., (.16, .30, .33))})
P2, R_, T1, T3, BLEED = P_GAS/1e6, 2.0, 480., T_HOT, .02; C = GC.cycle(R_, T1=T1, T3=T3, bleed=BLEED); P1 = P2/R_; RPT = 10000.; OM = RPT*pi/30; X = (1, 0, 0); ZT = 1.55; SHIFT = 6.4
rho = lambda p, T: p*1e6*.040/8.314/T
STATE = dict(comp_out=(P2, C['T2']), to_source=(P2*.985, C['T5']), from_source=(P2*.97, T3), turb_out=(P1*1.03, C['T4']), comp_in=(P1, T1)); QV = {k: C['m']/rho(*v) for k, v in STATE.items()}
BORE = dict(comp_out=.170, to_source=.200, from_source=.210, comp_in=.205)                 # m, inside radius of the four ducts
SPEED = {k: QV[k]/(pi*r*r) for k, r in BORE.items()}
# ---- machines
RC, RM, CA = .345, .239, 130.; HB = [QV['from_source']/CA/2/pi/RM*(1+(QV['turb_out']/QV['from_source']-1)*k/3) for k in range(4)]; HUB = RM-HB[3]/2-.004      # compressor wheel; mean radius of the turbine, speed along the shaft, height of the blades
DHC, DHT = C['cp']*1e3*(C['T2']-T1), C['cp']*1e3*(T3-C['TB']); UC, UT = OM*RC, OM*RM; PSI = DHC/UC**2; LOAD = DHT/4/UT**2; ACH = UC/math.sqrt(5/3*8.314/.040*T1)
S_WHEEL = .35*4450*UC**2/1e6; S_BLADE = .6*2800*OM**2*2*pi*RM*HB[3]/2/pi/1e6; S_SHAFT = 16*C['m']*DHT/OM/(pi*.17**3)/1e6
# ---- heat exchangers
CORE = dict(x=(-1.0, 1.10), y=(.28, .88), z=.60, d=.00095, sigma=.60); VC = 2*(CORE['x'][1]-CORE['x'][0])*(CORE['y'][1]-CORE['y'][0])*2*CORE['z']; UA_R = C['ntu']*C['m']*C['cp']; A_R = CORE['sigma']*VC/2*4/CORE['d']; UA_HAVE = A_R*4.1*GC.LAM/CORE['d']/2*.95/1e3
QC = C['qout']; NA = dict(cp=1.27, rho=.850, cold=452., hot=672., bar=28.); NA['q'] = QC/((NA['hot']-NA['cold'])*NA['rho']*NA['cp']); d1, d2 = C['T6']-NA['hot'], T1-NA['cold']; UA_C = QC/((d1+d2)/2)/.95      # hot sodium for the radiator (set M); it must cross the gas in eight passes, back to front, factor .95
COOL = dict(x=(-2.02, -1.52), r=1.10); VK = pi*COOL['r']**2*(COOL['x'][1]-COOL['x'][0]); 
FIN = dict(gas=.0035, sheet=.0004, na=.0017, p=.0011, t=.00015, pna=.003, passes=8); PIT = FIN['gas']+2*FIN['sheet']+FIN['na']; w_ = FIN['p']-FIN['t']; DH_G = 2*FIN['gas']*w_/(FIN['gas']+w_)      # layers of the cooler: gas between folded fins, sheet, sodium between ribs, sheet
UA_K = VK*2*(FIN['gas']+w_)/FIN['p']/PIT*4.1*GC.LAM/DH_G*.85/1e3; wn = FIN['pna']-.0002; DH_N = 2*FIN['na']*wn/(FIN['na']+wn); LN = COOL['r']*pi/2; V_NA = NA['q']/1e3/((COOL['x'][1]-COOL['x'][0])/FIN['passes']*LN*FIN['na']/PIT*wn/FIN['pna']); DP_NA = (FIN['passes']*LN/DH_N*.029+FIN['passes']*1.5)*.5*850*V_NA**2/1e3; S_NA = .5*2.*(wn/FIN['sheet'])**2      # sodium: m/s, kPa; sheet with the gas at 2 MPa and no sodium, MPa
RV, TV, INS = 1.20, .025, .10; HOOP = lambda p, r, t: p*r/t
KI = .30                                                                                   # W/mK, fibre blanket full of the gas, assumed
WALL = lambda T, ri, ro, L, Ts=400.: 2*pi*KI*(T-Ts)*L/math.log(ro/ri)/1e3                       # kW through an insulated duct
def disc(o, d, r): return MF(MW(ME(gp_Circ(gp_Ax2(pt(o), gp_Dir(*d)), r*K)).Edge()).Wire()).Face()
def sweep(P, r, R):
    """round bar along a line with elbows of radius R"""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol as MR; o = None; a = P[0]; un = lambda a, b: [(q-p)/math.dist(a, b) for p, q in zip(a, b)]; L = []
    for i in range(1, len(P)):
        if i == len(P)-1: L.append(cyl(a, P[i], r)); break
        u, v = un(P[i-1], P[i]), un(P[i], P[i+1]); b = [p-R*q for p, q in zip(P[i], u)]; c = [p+R*q for p, q in zip(P[i], v)]; ax = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); m = [p+R*q for p, q in zip(b, v)]
        L.append(cyl(a, b, r)); L.append(MR(disc(b, u, r), gp_Ax1(pt(m), gp_Dir(*ax)), pi/2).Shape()); a = c
    return fuse(*L)
def pipe(P, r, ro, R):                                                                     # hollow; the bore runs a little past both ends
    e = lambda a, b: tuple(p+(p-q)/math.dist(a, b)*.01 for p, q in zip(a, b)); return cut(sweep(P, ro, R), sweep([e(P[0], P[1]), *P[1:-1], e(P[-1], P[-2])], r, R))
def turn(p, z=ZT): return revolve([(x, 0, z-r) for x, r in p], (0, 0, z), X)
def ring(a, b, ri, ro, z=ZT): return turn([(a, ri), (b, ri), (b, ro), (a, ro)], z)
def rod(p, z=ZT): return turn([(p[0][0], 0), *p, (p[-1][0], 0)], z)
spin = lambda n, a0=0.: [rot((0, 0, ZT), X, a0+2*pi*i/n) for i in range(n)]
XC, XS, XR, XO, XT = 4.425, 3.965, -1.27, 1.33, 3.41; XB = -2.26                             # middle of: compressor intake and scroll, hot outlet, cold inlet ring of the recuperator, turbine inlet, outlet of the cooler
D1 = [(XS, .80, ZT), (XS, 1.75, ZT), (XO, 1.75, ZT), (XO, 1.158, ZT)]; D6 = [(XB, -1.23, ZT), (XB, -1.62, ZT), (XB, -1.62, .45), (XC, -1.62, .45), (XC, -1.62, ZT), (XC, -.80, ZT)]; YT, YR = -6.65, -7.15          # ends of the hot ducts, just in front of the ring on the base of the reactor
JOG, YJ, RJ = 1.20, -3.60, .55; HOT = {'turbine': [(XT, YJ, ZT), (XT+JOG, YJ, ZT), (XT+JOG, YT, ZT)], 'source': [(XR, YJ, ZT), (XR+JOG, YJ, ZT), (XR+JOG, YR, ZT)]}      # both step aside by more than their bore, so that nothing shines straight out of the reactor
NCUT = 1.65; NAE = (1.90, 3.15)                                                                    # y and height of the sodium joints, welded (Captain, 31 December); a set that comes out is drained and cut at NCUT; on the side away from the reactor
NAR = -.35                                                                                     # relief DN80, between the two sodium pipes
NAF = dict(hot=(.45, -.35), cold=(-1.15, .35))                                             # where the sodium pipes leave the top of the vessel
SAD = (-1.96, -.36, 1.24)                                                                  # saddles over the floor beams DB4
def slab(x, a, b, h, z=ZT): return box((x-h, min(a, b), z-h), (x+h, max(a, b), z+h))                # square bar along y: ports and bosses are square, because round pipes that run into round shells do not survive STEP in every position
def turbo(add):
    disc_ = []
    for k in range(4): a = 2.60+.13*k; disc_ += [(a, .085), (a, HUB), (a+.07, HUB), (a+.07, .085)]
    add('Turbine, rotor with four discs', rod([(2.56, .085), *disc_, (4.80, .085), (4.80, .060), (4.87, .060), (4.87, .10), (4.92, .10)]), 'nickel alloy 617')
    for k in range(4):                                                                     # stage 1 lies nearest to the inlet, k = 3 here
        h = HB[3-k]; a = 2.60+.13*k; ro = RM+h/2; w = .0035
        add(f'Turbine, blade of stage {4-k}', prism([(a+.010, -.016-w, ZT+HUB+.001), (a+.010, -.016+w, ZT+HUB+.001), (a+.060, .016+w, ZT+HUB+.001), (a+.060, .016-w, ZT+HUB+.001)], (0, 0, ro-HUB-.001)), 'SiC fibre composite', spin(44))
        add(f'Turbine, guide vane of stage {4-k}', prism([(a+.078, .014-w, ZT+HUB+.002), (a+.078, .014+w, ZT+HUB+.002), (a+.122, -.014+w, ZT+HUB+.002), (a+.122, -.014-w, ZT+HUB+.002)], (0, 0, ro+.0025-HUB-.002)), 'SiC fibre composite', spin(40))
    lin = [(2.0, .47), (2.0, .36), (2.56, RM+HB[3]/2+.003)]
    for k in range(4): a = 2.60+.13*k; q = RM+HB[3-k]/2+.003; lin += [(a-.004, q), (a+.126, q)] 
    lin += [(3.126, .37), (3.68, .37), (3.68, .175), (3.735, .175), (3.735, .47)]; add('Turbine, insulation inside the casing', cut(turn(lin), cyl((XT, -.6, ZT), (XT, 0, ZT), .2105)), 'ceramic fibre')
    fl = ring(3.70, 3.74, .47, .58); sh = cut(fuse(ring(2.0, 3.74, .47, .50), ring(2.0, 2.035, .47, .58), fl, *[ring(2.12+.07*i, 2.15+.07*i, .47, .54) for i in range(4)], slab(XT, -.60, 0, .328)), cyl((2.0, 0, ZT), (3.74, 0, ZT), .47), slab(XT, -.7, 0, .3155)); add('Turbine, casing with bellows', sh, 'steel P91')
    add('Turbine, shield round the shaft', ring(3.13, 3.66, .105, .150), 'SiC fibre composite')
    wheel = turn([(3.950, .0855), (3.950, RC), (3.954, RC), (3.97, .24), (4.03, .16), (4.20, .10), (4.20, .0855)]); add('Compressor, wheel', wheel, 'titanium alloy')
    bl = prism([(x, -.003, ZT+r) for x, r in ((3.955, RC-.002), (3.9715, .24), (4.0315, .16), (4.195, .103), (4.195, .153), (4.075, .183), (3.998, .258), (3.972, RC-.002))], (0, .006, 0)); add('Compressor, blade', bl, 'titanium alloy', spin(22))
    cas = turn([(3.74, 0), (3.74, .58), (3.78, .58), (3.78, .50), (3.84, .50), (3.84, .70), (4.09, .70), (4.09, .56), (4.20, .50), (4.66, .50), (4.66, 0)])
    cav = turn([(3.946, 0), (3.946, .50), (3.87, .50), (3.87, .67), (4.06, .67), (4.06, .50), (3.976, .50), (3.976, .347), (4.002, .262), (4.078, .187), (4.20, .157), (4.26, .157), (4.26, .47), (4.62, .47), (4.62, 0)])
    hd = fuse(box((3.85, .30, ZT-.26), (4.08, .76, ZT+.26)), box((XS-.21, .74, ZT-.27), (XS+.21, .80, ZT+.27))); hi = box((XC-.195, -.76, ZT-.24), (XC+.205, -.30, ZT+.24)); hi = fuse(hi, box((XC-.235, -.80, ZT-.27), (XC+.235, -.74, ZT+.27)))
    cas = cut(fuse(cas, hd, hi), cav, box((3.87, .40, ZT-.24), (4.06, .751, ZT+.24)), box((XC-.165, -.751, ZT-.21), (XC+.175, -.35, ZT+.21)), cyl((XS, .75, ZT), (XS, .9, ZT), .170), cyl((XC, -.9, ZT), (XC, -.75, ZT), .205), cyl((3.7, 0, ZT), (4.8, 0, ZT), .0865), cyl((3.70, 0, ZT), (3.85, 0, ZT), .16)); add('Compressor, casing', cas, 'steel, cast')
    add('Bearing between compressor and turbine, magnetic', ring(3.69, 3.85, .0855, .159), 'steel, forged'); add('Bearing at the gear side, magnetic', ring(4.66, 4.76, .0855, .20), 'steel, forged'); add('Shaft seal, dry gas, with recovery', ring(4.76, 4.86, .0865, .16), 'steel, forged')
    add('Turbine, spacer of the coupling', ring(4.92, 5.02, .06, .10), 'steel, forged'); F1 = .35
    add('Compressor, foot', cut(box((3.88, -.60, F1), (4.04, .60, 1.20)), cyl((3, 0, ZT), (5, 0, ZT), .7005), box((3.90, -.58, F1+.02), (4.02, .58, .80))), 'steel S355'); add('Turbine, bending plate', cut(box((2.72, -.42, F1), (2.74, .42, 1.40)), cyl((2, 0, ZT), (3, 0, ZT), .5005)), 'steel S355')
X0, X1, DP = -2.50, 1.50, .36                                                              # straight part of the vessel, depth of its heads
def full(g, n=9):
    ell = lambda x0, s, a, b, r0: [(x0+s*b*math.sqrt(max(0, 1-(r/a)**2)), r) for r in [r0+(a-r0)*math.sin(pi/2*i/n) for i in range(n+1)]]; o = ell(X0, -1, RV+g, DP+g, 0)+ell(X1, 1, RV+g, DP+g, .47)[::-1]; return turn(o+[(o[-1][0], 0)])
def vessel(add):
    shell = cut(full(TV), full(0.)); shell = cut(fuse(shell, ring(1.76, 2.0, .47, .50), ring(1.965, 2.0, .47, .58)), cyl((1.6, 0, ZT), (2.1, 0, ZT), .47))
    zt = 2.90; na = {k: ((x, y, ZT+.95), (x, y, zt)) for k, (x, y) in NAF.items()}; PORT = [(XO, .9, 1.27, .1825, .20), (XB, -.9, -1.23, .2055, .23), (XR, -.9, -1.30, .2855, .31)]      # x, from y, to y, half opening, half boss
    shell = cut(fuse(shell, *[slab(x, a, b, h) for x, a, b, _, h in PORT], *[box((x-.135, y-.135, 2.55), (x+.135, y+.135, 2.80)) for x, y in NAF.values()]), full(0.)); shell = cut(shell, *[slab(x, a, b*1.1, o) for x, a, b, o, _ in PORT], *[box((x-.1097, y-.1097, 2.4), (x+.1097, y+.1097, 3)) for x, y in NAF.values()]); add('Vessel, shell', shell, 'steel P91')
    sad = [box((x-.13, -.95, 0), (x+.13, .95, 1.05)) for x in SAD]; ins = cut(full(TV+INS), full(TV), cyl((1.7, 0, ZT), (2.2, 0, ZT), .505), *sad, slab(XO, .9, 1.6, .263), slab(XB, -.9, -1.6, .231), slab(XR, -.9, -1.6, .311), *[box((x-.136, y-.136, 2.4), (x+.136, y+.136, 3)) for x, y in NAF.values()]); add('Vessel, insulation', ins, 'ceramic fibre')
    s = cut(box((-.12, -.94, .05), (.12, .94, 1.04)), cyl((-1, 0, ZT), (1, 0, ZT), RV+TV+.0005), box((-.10, -.92, .07), (.10, .92, .27)), *[box((-.10, min(q*.60, q*.92), .29), (.10, max(q*.60, q*.92), .90)) for q in (-1, 1)]); add('Vessel, saddle', s, 'steel S355', [move((x, 0, 0)) for x in SAD]); add('Vessel, foot plate', box((-.15, -.15, 0), (.15, .15, .05)), 'steel S355', [move((x, q*.75, 0)) for x in SAD for q in (-1, 1)])
    (a, b), (y0, y1), z = CORE['x'], CORE['y'], CORE['z']; add('Recuperator, core', box((a, y0, ZT-z), (b, y1, ZT+z)), 'recuperator core', [gp_Trsf(), rot((0, 0, ZT), X, pi)])
    add('Hot chamber, top and bottom', box((a, -y0, ZT+z), (b, y0, ZT+z+.04)), 'ceramic fibre', [gp_Trsf(), rot((0, 0, ZT), X, pi)]); 
    add('Hot chamber, back wall', box((a-.04, -y0, ZT-z), (a, y0, ZT+z)), 'ceramic fibre'); add('Hot chamber, front wall', ring(1.11, 1.15, .36, .90), 'ceramic fibre'); add('Inlet cone from the turbine, insulation', ring(1.15, 2.0, .36, .465), 'ceramic fibre')
    hs = lambda x, r: [cyl((XR, 0, ZT+q*.80), (x, 0, ZT+q*.80), r) for q in (-1, 1)]; o = fuse(box((XR-.215, -.155, ZT-.96), (XR+.215, .155, ZT+.96)), *hs(1.05, .150), cyl((XR, -1.50, ZT), (XR, 0, ZT), .208)); i = fuse(box((XR-.207, -.147, ZT-.952), (XR+.207, .147, ZT+.952)), *hs(1.04, .142), cyl((XR, -1.56, ZT), (XR, 0, ZT), .200)); add('Recuperator, hot headers and outlet', cut(o, i), 'nickel alloy 617')
    r_ = ring(XO-.20, XO+.20, .93, 1.17); r_ = cut(r_, ring(XO-.188, XO+.188, .942, 1.158)); yk, zk = .72, .77; r_ = cut(r_, slab(XO, 1.1, 1.3, .1825), *[cyl((XO-.23, e*yk, ZT+f*zk), (XO-.1, e*yk, ZT+f*zk), .105) for e in (-1, 1) for f in (-1, 1)]); add('Recuperator, cold inlet ring', r_, 'steel P91')
    hc = cut(cyl((-.95, yk, ZT+zk), (XO-.20, yk, ZT+zk), .115), cyl((-.94, yk, ZT+zk), (2, yk, ZT+zk), .105)); add('Recuperator, cold header', hc, 'steel P91', [gp_Trsf(), rot((0, 0, ZT), X, pi), move((0, -2*yk, 0)), rot((0, 0, ZT), X, pi).Multiplied(move((0, -2*yk, 0)))])
    add('Cooler, core', cyl((COOL['x'][0], 0, ZT), (COOL['x'][1], 0, ZT), COOL['r']), 'cooler core with sodium'); add('Cooler, seal ring', ring(COOL['x'][0], COOL['x'][0]+.02, COOL['r']+.001, RV-.001), 'steel 304L')
    for k, (x, y) in NAF.items(): P = [(COOL['x'][1], y, ZT+.95), (x, y, ZT+.95), (x, y, NAE[1]), (x, NAE[0], NAE[1])]; add(f'Sodium pipe DN200, {k}', cut(pipe(P, .1032, .1095, .15), cyl((x-.3, 1.15, NAE[1]), (x, 1.15, NAE[1]), .0405)) if k == 'hot' else pipe(P, .1032, .1095, .15), 'steel 304L'); add(f'Cutting mark, sodium {k}', cut(cyl((x, NCUT-.005, NAE[1]), (x, NCUT+.005, NAE[1]), .1100), cyl((x, NCUT-.1, NAE[1]), (x, NCUT+.1, NAE[1]), .1096)), 'steel 304L', None, (.95, .75, .10))
    h = NAE[1]
    add('Relief DN80 from the hot sodium pipe', cut(pipe([(NAF['hot'][0]-.1097, 1.15, h), (NAR, 1.15, h), (NAR, 1.3495, h)], .0405, .04445, .12), cyl((NAF['hot'][0], 0, h), (NAF['hot'][0], 2, h), .1096)), 'steel 304L'); add('Relief, holder of the burst disc, 26 bar', tube((NAR, 1.35, h), (NAR, 1.45, h), .0955, .055), 'steel 304L', None, (.85, .25, .15)); add('Relief DN80 to the wall of the cell', tube((NAR, 1.4505, h), (NAR, NAE[0], h), .04445, .00395), 'steel 304L')
def ducts(add):
    add('Duct, compressor to recuperator DN350', pipe(D1, .170, .182, .36), 'steel P91'); q = [(XS, .85, ZT), *D1[1:-1], (XO, 1.275, ZT)]; add('Duct, compressor to recuperator, insulation', cut(sweep(q, .262, .36), sweep([(XS, .7, ZT), *D1[1:-1], (XO, .9, ZT)], .182, .36)), 'ceramic fibre')
    add('Duct, cooler to compressor DN400', pipe(D6, .205, .215, .28), 'steel P91'); q = [(XB, -1.20, ZT), *D6[1:-1], (XC, -.85, ZT)]; add('Duct, cooler to compressor, insulation', cut(sweep(q, .265, .28), sweep([(XB, -1.0, ZT), *D6[1:-1], (XC, -.7, ZT)], .215, .28), cyl((-3, 0, ZT), (3, 0, ZT), RV+TV+INS+.001)), 'ceramic fibre')
    for k, x, ys, yi, r, rl, ri, ro, fl, nm in (('turbine', XT, -.60, -.47, .210, .2145, .315, .33, .42, 'Hot duct to the turbine'), ('source', XR, -1.30, -1.12, .200, .2085, .285, .30, .39, 'Hot duct to the heat source')):
        P = HOT[k]; ye = P[-1][1]; q = lambda y: [(x, y, ZT), *P]; z = P[-1]; add(f'{nm}, pipe', cut(fuse(pipe(q(ys), ri, ro, RJ), cut(cyl((z[0], ye, ZT), (z[0], ye+.05, ZT), fl), cyl((z[0], ye-.1, ZT), (z[0], ye+.1, ZT), ro))), cyl((z[0], ye-.1, ZT), (z[0], ye+.1, ZT), ri)), 'steel P91'); add(f'{nm}, insulation', pipe(q(yi), rl, ri, RJ), 'ceramic fibre'); add(f'{nm}, liner', pipe(q(yi if k == 'turbine' else -1.505), r, rl, RJ), 'SiC fibre composite')
        a = x+JOG/2; add(f'Post of the hot duct, {k}', cut(box((a-.10, YJ-.20, 0), (a+.10, YJ+.20, ZT-.12)), cyl((a-1, YJ, ZT), (a+1, YJ, ZT), ro+.041), box((a-.085, YJ-.185, .015), (a+.085, YJ+.185, ZT-ro-.07))), 'steel S355')
CONN = [('Gas from the heat source, 1,500 K', HOT['turbine'][-1], (0, -1, 0), 650, 'from_source'), ('Gas to the heat source', HOT['source'][-1], (0, -1, 0), 600, 'to_source')]
def cooler_detail():
    """a piece of the core of the cooler: five layers, one of the eight passes deep; gas along x, sodium along y, turning into the next pass at the ends"""
    F = FIN; X_, n = (COOL['x'][1]-COOL['x'][0])/F['passes'], 24; Y_ = n*F['p']+F['t']; b = box((0, 0, 0), (X_, Y_, 5*PIT)); m = int((X_-.004)/F['pna']); x0 = (X_-m*F['pna'])/2; tool = []
    for k in range(5): z = k*PIT+F['sheet']/2; tool += [box((-1, F['t']+i*F['p'], z), (1, (i+1)*F['p'], z+F['gas'])) for i in range(n)]+[box((x0+.0001+i*F['pna'], -1, z+F['gas']+F['sheet']), (x0-.0001+(i+1)*F['pna'], 1, z+F['gas']+F['sheet']+F['na'])) for i in range(m)]
    return [Part('Piece of the cooler core, one pass deep', cut(b, *tool), 'steel 304L')]
if __name__ == '__main__': L = cooler_detail(); schedule('cooler_detail', L); print(write('cooler_detail', L))
