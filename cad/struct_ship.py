"""Structural sums for the push of the nacelle drives: pylons, their roots in the hull, and the ship as one beam (steps 22 and 23, sheets S-147 and S-148). First-order hand calculation with a small frame program.   run: python struct_ship.py"""
import math, os, numpy as np
import struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import FH, E
N0 = len(CHECKS); G9 = 9.81; ACC = .5; F0 = 200e6; DAF = 2.; GF = 1.35; NU = .3
# ---- masses along the ship: name, t light, t heavy, y aft, y fore. Light and heavy are the two ways of guessing the shells (0.35 t/m2 of surface)
XN = 166.; MN = (51.8e6, 60.8e6)
import json
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schedules/ship_mass.json'); MASS = json.load(open(_f)); Y = np.array(MASS['y']); W = [np.array(MASS['light'])*1e3, np.array(MASS['heavy'])*1e3]      # kg in each slice of 2 m, without nacelles
# steel added since the masses were counted, t from y to y (S-144 to S-154); its places stay
ADD = [(14800, -418, -246, 'pylons'), (10800, -185, 130, 'spine, 55 and 38 mm'), (1300, -185, 130, 'hatches'), (11400, -302, -170, 'hull aft of the spine, joints'), (12500, -384, -304, 'lining of the cistern'), (800, -301, -300, 'screen SC1'), (5500, -384, -304, 'floor FL8 and posts under the cistern'), (150, -384, -170, 'posts and stands of the cooling pipes'), (4600, -193.5, -190, 'front wall FW1 of the jump drive hall'), (3300, -412, -302, 'stiffeners aft'), (1700, -468, -412, 'stiffeners to the rear engines'), (1212, -267, -264, 'tie TB1'), (10100, -262, -190, 'jump hall, floor and roof'), (970, -357, -354, 'wall of the shield tank'), (25800, -386, -302, 'lead loops: exchangers, pump columns, pipes, 14,100 t of lead in them'), (7700, -350, -338, 'lead in the reactor'), (2800, -468, -462, 'behind the rear engines'), (4860, -300, -213, 'floors, hydrogen'), (2740, -300, -278, 'floors, oxygen'), (6150, -384, -304, 'floor FL7 under the reactor'), (1600, -176, -73, 'aft radiators, wide banks'), (90, -264, -200, 'belly panels, ammonia'), (1000, -460, 470, 'refuges: boxes, cold store, bottles'), (1100, -386, -302, 'shield tank, stronger trusses'), (650, 130, 395, 'beams, party walls and pillars of the decks, stronger'), (350, 176, 326, 'columns and trusses of the holds, stronger')]
_R = [(5153, 205, 265), (9776, 266, 360), (2359, 154, 191), (3614*2, -425, -388), (2077+2884, -346, -304), (1368+1881, -386, -356), (4544, -300, -213), (1656, -300, -278), (2208, -425, -388), (10618, -170, 128), (5431, 395, 470), (1197, 205, 265), (1829, 266, 360), (735, 154, 191)]          # S-155; in the light ship a third is taken as already in the allowance for the halls (Captain)
for _t, _a, _b in _R:
    _k = (Y >= _a) & (Y <= _b)
    for _w, _f in zip(W, (39.4/59.4, 1.)): _w[_k] += _f*_t*1e3/_k.sum()
_H = [(3700, 205, 265), (1960, 266, 360), (2200, 154, 191), (21280, -425, -384), (8100, -386, -300), (4130, -304, -278), (10410, 176, 262), (6000, 266, 326), (4310, -170, 128), (510, 390, 395), (12150, 176, 326)]          # walls of the big halls, S-157; boxes S-158; core of the spine S-159; under the holds S-160
for _t, _a, _b in _H: _i = (Y >= _a) & (Y <= _b); [_w.__setitem__(_i, _w[_i]+_t*1e3/_i.sum()) for _w in W]
_k, _c = (Y >= -470) & (Y <= -300), (Y >= -356) & (Y <= -332)          # the reactor stands at y -344, not spread over the allowance
for _w, _t in zip(W, (7700., 27200.)): _w[_k] -= _t*1e3/_k.sum(); _w[_c] += _t*1e3/_c.sum(); assert _w.min() >= 0
for _t, _a, _b, _n in ADD: _k = (Y >= _a) & (Y <= _b); [_w.__setitem__(_k, _w[_k]+_t*1e3/_k.sum()) for _w in W]
# ---- frame program: straight beams in space with bending, shear, torsion
def frame(nodes, beams, loads, fixed):
    """nodes {n: (x, y, z)}; beams [(a, b, A, Iy, Iz, J, Ay, Az, ref)], local x from a to b, local y in the plane of ref; returns displacements and end forces (local) at a and b"""
    ix = {n: i for i, n in enumerate(nodes)}; K_ = np.zeros((6*len(ix),)*2); GG = E*1e6/2/(1+NU); EE = E*1e6; out = {}; ke = {}
    for a, b, A, Iy, Iz, J, Ay, Az, ref in beams:
        p, q = np.array(nodes[a], float), np.array(nodes[b], float); L = np.linalg.norm(q-p); ex = (q-p)/L; ez = np.cross(ex, ref); ez /= np.linalg.norm(ez); ey = np.cross(ez, ex); R = np.array([ex, ey, ez]); k = np.zeros((12, 12)); fy, fz = 12*EE*Iz/(GG*Ay*L*L), 12*EE*Iy/(GG*Az*L*L)
        for i, v in ((0, EE*A/L), (3, GG*J/L)): k[i, i] += v; k[i+6, i+6] += v; k[i, i+6] -= v; k[i+6, i] -= v
        for u, r, I, f, s in ((1, 5, Iz, fy, 1), (2, 4, Iy, fz, -1)):
            c = EE*I/(L**3*(1+f)); d = [u, r, u+6, r+6]; m = c*np.array([[12, 6*L*s, -12, 6*L*s], [6*L*s, (4+f)*L*L, -6*L*s, (2-f)*L*L], [-12, -6*L*s, 12, -6*L*s], [6*L*s, (2-f)*L*L, -6*L*s, (4+f)*L*L]]); k[np.ix_(d, d)] += m
        T = np.zeros((12, 12)); [T.__setitem__((slice(3*i, 3*i+3),)*2, R) for i in range(4)]; d = [6*ix[a]+i for i in range(6)]+[6*ix[b]+i for i in range(6)]; K_[np.ix_(d, d)] += T.T@k@T; ke[a, b] = (k@T, d)
    F = np.zeros(6*len(ix)); [F.__setitem__(slice(6*ix[n], 6*ix[n]+6), F[6*ix[n]:6*ix[n]+6]+np.array(v, float)) for n, v in loads]; fr = [6*ix[n]+i for n in ix if n not in fixed for i in range(6)]; U = np.zeros(len(F)); U[fr] = np.linalg.solve(K_[np.ix_(fr, fr)], F[fr]); return {n: U[6*ix[n]:6*ix[n]+6] for n in ix}, {k_: m@U[d] for k_, (m, d) in ke.items()}
# ---- section of a pylon: six flat sides, as in source/build_ship.py
PYL = {'aft': (-412., -356.), 'fore': (-300., -246.)}; XR, XT, ZR, ZT_ = 84., 146., 6., -10.; TPY = 40.; TSM = 1.35       # wall, mm; share of the stringers in the section
def hexa(c, t): return [(0, 0), (.3*c, t), (.8*c, t), (c, 0), (.8*c, -t), (.3*c, -t)]
def sec(c, t, tw=TPY):
    P = hexa(c, t); n = len(P); T = tw/1e3*TSM; L = [math.dist(P[i], P[(i+1) % n]) for i in range(n)]; A = sum(L)*T; cx = sum(l*(P[i][0]+P[(i+1) % n][0])/2 for i, l in enumerate(L))*T/A
    I = lambda j, o: sum(l*T*(((P[i][j]-o)**2+(P[(i+1) % n][j]-o)**2+(P[i][j]-o)*(P[(i+1) % n][j]-o))/3) for i, l in enumerate(L)); am = abs(sum(P[i][0]*P[(i+1) % n][1]-P[(i+1) % n][0]*P[i][1] for i in range(n)))/2
    sh = lambda j: sum(tw/1e3*abs(P[(i+1) % n][j]-P[i][j])**2/l for i, l in enumerate(L)); return dict(A=A, I1=I(0, cx), I2=I(1, 0), J=4*am**2/sum(l/(tw/1e3) for l in L), am=am, cx=cx, c=c, t=t, A1=sh(0), A2=sh(1), per=sum(L), ex=max(cx, c-cx))
ROOT = {k: sec(b-a, 9.) for k, (a, b) in PYL.items()}; TIP = {k: sec(b-a-14, 6.) for k, (a, b) in PYL.items()}
NACP, NACR, TNAC = 160., 25., 25.       # shell of a nacelle: round, radius, mm
NS = dict(A=NACP*.025, I=math.pi*NACR**3*.025, J=2*math.pi*NACR**3*.025)
def pylons(F, ax=0., mn=MN[1]):
    """forces in both pylons from a push F along the ship on the axis of the drive and a sideways acceleration of the ship, on starboard"""
    nd, bm = {}, []; mid = {}; k = 8
    for n, (a, b) in PYL.items():
        yr, yt = (a+b)/2, (a+8+b-6)/2-14
        for i in range(k+1): f = i/k; nd[n, i] = (XR+(XT-XR)*f, yr+(yt-yr)*f, ZR+(ZT_-ZR)*f)
        for i in range(k): f = (i+.5)/k; c, t = (b-a)*(1-f)+(b-a-14)*f, 9*(1-f)+6*f; s = sec(c, t); bm.append(((n, i), (n, i+1), s['A'], s['I2'], s['I1'], s['J'], s['A1'], s['A2'], (0, 1, 0)))
        nd['n'+n] = (XN, yt, -20.); bm.append(((n, k), 'n'+n, 2., 400., 1500., 800., 1., 1., (0, 1, 0))); mid[n] = yt
    nd['nose'] = (XN, -125., -20.); nd['tail'] = (XN, -440., -20.)
    for a, b in (('tail', 'naft'), ('naft', 'nfore'), ('nfore', 'nose')): bm.append((a, b, NS['A'], NS['I'], NS['I'], NS['J'], NS['A']/2, NS['A']/2, (1, 0, 0)))
    m = {'nose': .42, 'nfore': .25, 'naft': .23, 'tail': .10}; ld = [(n, (-mn*v*ax, F*(.5 if n in ('naft', 'nfore') else 0), 0, 0, 0, 0)) for n, v in m.items()]
    U, R = frame(nd, bm, ld, {('aft', 0), ('fore', 0)}); res = {}
    for n in PYL:
        r = []
        for i in range(k):
            for e, q in ((0, R[(n, i), (n, i+1)][:6]), (1, R[(n, i), (n, i+1)][6:])):
                f = (i+e)/k; a, b = PYL[n]; c, t = (b-a)*(1-f)+(b-a-14)*f, 9*(1-f)+6*f; s = sec(c, t); N, V1, V2, Tq, M2, M1 = q; sig = (abs(N)/s['A']+abs(M1)*s['ex']/s['I1']+abs(M2)*s['t']/s['I2'])/1e6; tau = (abs(V1)/s['A1']+abs(V2)/s['A2']+abs(Tq)/(2*s['am']*TPY/1e3))/1e6; r.append(dict(f=f, N=N, V=V1, Vz=V2, T=Tq, M=M1, Mz=M2, sig=sig, tau=tau, vm=math.sqrt(sig**2+3*tau**2)))
        res[n] = r
    return U, res
# ---- 22 pylons
head('22  Pylons of the nacelles (S-147)')
MT = [W[i].sum()+2*MN[i] for i in (0, 1)]; A1 = [2*F0/m for m in MT]
say(f'Each drive pushes with {F0/1e6:.0f} MN on the axis of its nacelle. How it does that is a fiction of the setting; the push itself is carried by real steel. The ship weighs {MT[0]/1e6:.0f},000 to {MT[1]/1e6:.0f},000 t by estimate and gains {A1[1]:.2f} to {A1[0]:.2f} m/s². A nacelle of {MN[0]/1e6:.0f},000 t keeps {MN[0]*A1[0]/1e6:.0f} MN for itself, {(F0-MN[0]*A1[0])/1e6:.0f} MN go through its two pylons into the hull.')
# one drive alone: straight push and turn of the whole ship
def rigid(i):
    m = W[i]; M = m.sum()+2*MN[i]; yn = -300.; cg = ((m*Y).sum()+2*MN[i]*yn)/M; J = (m*(Y-cg)**2).sum()+2*MN[i]*(XN**2+(yn-cg)**2+90**2)+m.sum()*45**2; return M, cg, J, F0*XN/J
M_, CG, JZ, AL = rigid(1); A_ONE = F0/M_
FN = GF*(F0-MN[0]*A1[0]); FA = DAF*(F0-MN[0]*(A_ONE+AL*XN))
Uc, C1 = pylons(FN); Ua, C2 = pylons(FA); Us, C3 = pylons(0, ACC*GF)
SW = {n: [max(r['vm'] for r in c[n]) for c in (C1, C2, C3)] for n in PYL}; WORST = max(SW, key=lambda n: max(SW[n]))
say(f'Checked cases: 1. Both drives push, factor 1.35: {FN/1e6:.0f} MN for each pair of pylons. 2. One drive fails, the other pushes for up to 2.5 s until it is off: {FA/1e6:.0f} MN with 2.0 for the sudden change. 3. The ship moves sideways with 0.5 m/s², factor 1.35. The two pylons, the nacelle between them and the hull make a frame, calculated as beams with bending, shear and twist.')
b_ = 800.; SCR = 4*math.pi**2*E/12/(1-NU**2)*(TPY/b_)**2; lp = math.sqrt(690/SCR); RHOB = min(1., (lp-.22)/lp**2) if lp > .673 else 1.
Asw, Asf = 290*14., 220*30.; At = b_*TPY+Asw+Asf; cy = (b_*TPY*20+Asw*(40+145)+Asf*(40+290+15))/At; It = b_*TPY**3/12+b_*TPY*(cy-20)**2+14*290**3/12+Asw*(cy-185)**2+Asf*(cy-345)**2; is_ = math.sqrt(It/At); RIB = 3200.; ls = RIB/is_/93.9*math.sqrt(690/235); ph = .5*(1+.49*(ls-.2)+ls**2); CHI = 1/(ph+math.sqrt(ph**2-ls**2)); SC = min(RHOB, CHI)*690/1.1
TSR = 1+(Asw+Asf)/(b_*TPY)
for n in PYL:
    for c, m, kk in ((C1, 'both drives', 0), (C2, 'one drive fails', 1), (C3, '0.5 m/s² across the ship', 2)): check(f'Pylon {n}', m+', worst place', max(r['vm'] for r in c[n]), SC, 'MPa')
r1 = C2['aft'][0]; r2 = C2['fore'][0]
say(f'Walls {TPY:.0f} mm S690QL on all six sides, stiffeners T 290 x 14 + 220 x 30 every {b_/1e3:.1f} m along the pylon, inside, {(TSR-1)*100:.0f} % more section ({(TSM-1)*100:.0f} % counted), a rib every {RIB/1e3:.1f} m. Under pressure a field between stiffeners holds {RHOB*627:.0f} MPa and a stiffener between two ribs {CHI*627:.0f} MPa; the lower value is the limit, {SC:.0f} MPa.')
say(f'At the hull, one drive alone: aft pylon {abs(r1["V"])/1e6:.0f} MN across, {abs(r1["M"])/1e9:.1f} GNm; fore pylon {abs(r2["V"])/1e6:.0f} MN, {abs(r2["M"])/1e9:.1f} GNm. The drive lies 10 to 26 m under the pylons, that twists them with up to {max(abs(r["T"]) for n in PYL for r in C2[n])/1e9:.2f} GNm. The nacelle moves {abs(Uc["naft"][1])*1e3/GF:.0f} mm forward in normal flight, {abs(Ua["naft"][1])*1e3:.0f} mm in the failure.')
MP = sum(s['per'] for s in ROOT.values())*62.7*TPY/1e3*7.85*TSR; say(f'One side needs about {MP*1.25*.93/1:,.0f} t of steel for both pylons, 25 % for ribs and welds included.')
# root: the bending becomes pairs of forces across the ship, in walls that are there; one new tie between two hydrogen tanks
YW = dict(W1=-386., W2=-350., W3=-302., W4=-265.5)          # wall behind the reactor hall, spar between the heat exchanger bays, wall in front of them, new tie TB1
MA, MF = (max(abs(c[n][0]['M']) for c in (C1, C2)) for n in ('aft', 'fore')); FA_, FF_ = MA/(YW['W2']-YW['W1']), MF/(YW['W4']-YW['W3']); BY_ = FA_*(YW['W2']-YW['W1'])/(YW['W3']-YW['W1']); V1_ = FA_-BY_; VH = max(V1_, FA_-V1_)
TBZ = ((-6., -1.), (2.8, 18.)); TBT, TBW, TBL = 40., 1.2, 36.; TBH = sum(b-a for a, b in TBZ); TBC = sum((b*b-a*a)/2 for a, b in TBZ)/TBH; ECC = TBC-6.; TBI = 2*TBT/1e3*sum((b-a)**3/12+(b-a)*((a+b)/2-TBC)**2 for a, b in TBZ)          # new tie in two boxes, under and over the walkway of deck 23: heights, two plates mm, their distance m, free length m; its middle, its offset to the middle of the pylon m, inertia m4
sg = (FF_/(2*TBT/1e3*TBH)+FF_*abs(ECC)*max(TBC-TBZ[0][0], TBZ[1][1]-TBC)/TBI)/1e6; it = TBW/2; lt = TBL/it/93.9*math.sqrt(690/235); pt = .5*(1+.49*(lt-.2)+lt**2); XT_ = 1/(pt+math.sqrt(pt**2-lt**2)); STB = min(XT_, RHOB)*627
check('Tie TB1 between two tanks', 'pressed, buckling over 36 m', sg, STB, 'MPa'); check('Pylon spar in the hull, y -350', 'two plates of 30 mm, 18 m high counted', FA_/(2*.030*18)/1e6, FH, 'MPa'); check('Floor and roof of the heat exchanger halls', 'shear, plates of 25 mm, 46 m wide', VH/(2*46*.025)/1e6, FH/math.sqrt(3), 'MPa')
say(f'At the hull the bending becomes pairs of forces across the ship: aft pylon {FA_/1e6:.0f} MN in the walls at y {YW["W1"]:.0f} and {YW["W2"]:.0f}, fore pylon {FF_/1e6:.0f} MN at y {YW["W3"]:.0f} and {YW["W4"]:.1f}. Three of these walls are there. The spar at y {YW["W2"]:.0f} ends at the reactor hall: floor and roof of the heat exchanger halls take its force to the walls before and behind, as deep flat beams. With both drives the forces of the two sides meet in the walls and cancel; with one drive they turn the ship.')
say(f'New: tie TB1 through each propellant hall, between the first and the second tank, where 3.0 m are free. Two closed boxes {TBW} m thick, plates of {TBT:.0f} mm: one under the walkway of deck 23, z -6 to -1, one over it, z 2.8 to 18. People walk between them. The boxes run from the hull to the double wall behind the jump hall and leave 0.9 m to each tank. The stairs of the hall have moved 6.2 m aft for it, S-147B.')
VS = max(sum(abs(c[n][0]['V']) for n in PYL) for c in (C1, C2)); tq = VS/(2*.025*111+0)/1e6; check('Hull side at the pylons', 'push along the ship, shear in the plate over 111 m', tq/2, FH/math.sqrt(3), 'MPa')
# ---- 23 ship as one beam
head('23  The ship as one beam (S-148)')
SR = 25.; OCT = [(k*x, z) for k, L_ in ((1, 1), (-1, -1)) for x, z in [(.42*SR, SR), (SR, .42*SR), (SR, -.42*SR), (.42*SR, -SR)][::L_]]; YCH = -60.          # outline of the spine as in source/build_ship.py
PER = sum(math.dist(OCT[i], OCT[(i+1) % 8]) for i in range(8)); IU = sum(math.dist(p, q)*(p[0]**2+q[0]**2+p[0]*q[0])/3 for p, q in zip(OCT, OCT[1:]+OCT[:1]))          # round, m; second moment for 1 m of plate
TA_, TF_, T0_ = 55., 38., 25.          # plate aft of YCH, ahead of it, plate of the rest of the hull
tsp = lambda y: TA_ if y < YCH else TF_
ASP = lambda y: PER*tsp(y)/1e3; ZSP = lambda y: IU*tsp(y)/1e3/SR
def cut(i, case, y):
    """force along the ship and bending round the upright axis in the section at y, from everything ahead of it"""
    m = W[i]; k = Y >= y; M, cg, J, al = rigid(i)
    if case == 'both': return A1[i]*m[k].sum(), 0., 0.
    a = F0/M; return a*m[k].sum(), (m[k]*al*(Y[k]-cg)*(Y[k]-y)).sum(), (m[k]*al*(Y[k]-cg)).sum()
YSP = [130., 60., 0., -60., -60.01, -120., -185.]; TAB = []
for y in YSP:
    n1 = max(cut(i, 'both', y)[0] for i in (0, 1)); q = [cut(i, 'one', y) for i in (0, 1)]; n2, m2, v2 = (max(abs(v[j]) for v in q) for j in range(3)); TAB.append((y, n1, n2*DAF, m2*DAF, v2*DAF, n1*GF/ASP(y)/1e6, n2*DAF/ASP(y)/1e6+m2*DAF/ZSP(y)/1e6))
S1 = max(t[5] for t in TAB); S2 = max(t[6] for t in TAB)
RING = 1600.; SCR0 = math.pi**2*E/12/(1-NU**2)*(T0_/RING)**2; S25 = max(t[5]*tsp(t[0])/T0_ for t in TAB); S25B = max(t[6]*tsp(t[0])/T0_ for t in TAB)
def ls1(tp, hw=180., tw=12., bf=140., tf=20.):
    As = hw*tw+bf*tf; A = b_*tp+As; c = (b_*tp*tp/2+hw*tw*(tp+hw/2)+bf*tf*(tp+hw+tf/2))/A; I = b_*tp**3/12+b_*tp*(c-tp/2)**2+tw*hw**3/12+hw*tw*(c-tp-hw/2)**2+bf*tf*(c-tp-hw-tf/2)**2; l = RING/math.sqrt(I/A)/93.9*math.sqrt(690/235); p = .5*(1+.49*(l-.2)+l**2); lp = math.sqrt(690/(4*math.pi**2*E/12/(1-NU**2)*(tp/b_)**2)); return As, min(1/(p+math.sqrt(p*p-l*l)), (lp-.22)/lp**2 if lp > .673 else 1.)*FH
say(f'Weight does not bend the ship: each deck and its field plates pull on what stands between them, so the pull closes in place. What bends the ship is the push of the drives. The narrow part is the spine, y -185 to 130, a tube with eight sides, 50 m across and {PER:.0f} m round. The beams outside it at x 83, which hold the containers, have no diagonals to the spine and are not counted.')
say(f'Both drives push the hull ahead of them with up to {max(t[1] for t in TAB)/1e6:.0f} MN. One drive alone turns the ship with {AL*1e4:.1f} x 10⁻⁴ rad/s² and bends the spine with up to {max(t[3] for t in TAB)/1e9:.1f} GNm, factor 2.0 included. At the bow that is {AL*(500-CG):.2f} m/s² sideways, under the 0.5 m/s² all equipment is made for.')
say(f'The usual hull plate of 25 mm is not enough here: {S25B:.0f} MPa of {FH:.0f}. So the plate is {TA_:.0f} mm from the reactor to y {YCH:.0f} and {TF_:.0f} mm from there to the tower. Pushed along the ship, 25 mm between ring frames 1.60 m apart gives way at {SCR0:.0f} MPa. Stiffeners LS1 along the ship, T 180 x 12 + 140 x 20 every {b_/1e3:.1f} m, run through the ring frames and prevent that: {ls1(TA_)[1]:.0f} and {ls1(TF_)[1]:.0f} MPa.')
for nm, tp, f in ((f'Spine aft, plate {TA_:.0f}', TA_, lambda y: y < YCH), (f'Spine fore, plate {TF_:.0f}', TF_, lambda y: y >= YCH)):
    for m, k in (('one drive fails', 6), ('both drives, with 1.35', 5)): check(nm, m, max(t[k] for t in TAB if f(t[0])), ls1(tp)[1], 'MPa')
VQ = max(t[4]/ (ASP(t[0])/2) for t in TAB)/1e6; check('Spine', 'shear, one drive fails', VQ, FH/math.sqrt(3), 'MPa')
WM = [(m.sum()/1e3) for m in W]
def side(i, yb, ya):
    """sideways push shared by thrusters at bow yb and stern ya: bending along the spine for 1 m/s2, over its section modulus"""
    m = W[i]; mm = m.copy(); k = (Y >= -420) & (Y <= -250); mm[k] += 2*MN[i]/k.sum(); M = mm.sum(); cg = (mm*Y).sum()/M; Fb = M*(cg-ya)/(yb-ya); return [(y, abs(Fb*max(yb-y, 0)-(mm[Y >= y]*(Y[Y >= y]-y)).sum())) for y in np.arange(-185, 131, 5.)]
SD = side(0, 400., -440.)+side(1, 400., -440.); MS1 = max(m for _, m in SD); ALIM = min(ls1(tsp(y))[1]*1e6*ZSP(y)/(m*GF) for y, m in SD); say(f'Sideways push from thrusters at the bow (y 400) and stern (y -440): 1 m/s² bends the spine with {MS1/1e9:.0f} GNm. The spine allows {ALIM:.2f} m/s² with 1.35. Basis: 0.05 m/s², with a lock that holds all thrusters together well under the limit, also with a stuck valve.')
MST = 7.85*(PER*((TA_-T0_)*(185+YCH)+(TF_-T0_)*(130-YCH))/1e3+ls1(TA_)[0]/1e6*PER/.8*315); say(f'Thicker plate and LS1 add about {round(MST, -2):,.0f} t, about 1 % of the ship. The frames of the 24 container hatches are on S-149, about 1,300 t more. The ends of the spine, twist and docking are on S-150, about 11,400 t more. All weights are estimates.')
MYP = [c for c in CHECKS[N0:] if c[0].startswith(('Pylon', 'Tie TB1', 'Floor and roof of the heat', 'Hull side'))]; MYS = [c for c in CHECKS[N0:] if c[0].startswith('Spine')]; bad = [c for c in CHECKS[N0:] if c[2] > c[3]]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(LINES) if l.startswith('#22')); print('\n'.join(LINES[i:])); [print(f'{a:30s} {b:50s} {d:9.1f} {c:9.1f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in CHECKS[N0:]]
    for n in PYL: print(n, [f"{r['f']:.2f} V{r['V']/1e6:.0f} M{r['M']/1e9:.2f} T{r['T']/1e9:.2f} vm{r['vm']:.0f}" for r in C2[n][::4]])
    [print(f'y {t[0]:6.0f}  N {t[1]/1e6:5.0f}  one drive N {t[2]/1e6:5.0f} M {t[3]/1e9:5.1f} V {t[4]/1e6:5.0f}  {t[5]:4.0f} {t[6]:4.0f} MPa') for t in TAB]
