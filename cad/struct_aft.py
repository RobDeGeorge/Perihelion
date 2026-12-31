"""Step 28, sheet S-153: steel behind the aft face that carries the 18 rear engines and their bells. Grid of deep webs as beams that bend and shear.   run: python struct_aft.py"""
import math, numpy as np, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH
from shapely.geometry import Polygon, LineString, Point
N0 = len(CHECKS); YF, DP = -468., 6.; TW, FB, FT = 14., 500., 30.; TP = 25.
HULL_ = Polygon([(-41, 51), (41, 51), (67, 35), (82, 11), (75, 9), (75, -10), (82, -12), (69, -34), (41, -47), (-41, -47), (-69, -34), (-82, -12), (-75, -10), (-75, 9), (-82, 11), (-67, 35)])
VX, HZ = [s*q for q in (4., 13., 21., 27., 45., 59.) for s in (-1, 1)], [-37., -29., -18., -4., 14., 28., 34., 42.]; VX.sort()
#       name, middle x z, bell: r, t, MN across, MNm (with 1.35, 1.10 g); frame of the engines: feet r, number of engines, t, highest MN of a foot
BELL = [('main', -36., 5., 22.9, 725., 10.6, 190., 9., 6, 91., .878), ('main', 36., 5., 22.9, 725., 10.6, 190., 9., 6, 91., .878), ('lower', -17., -33., 8.7, 205., 3.0, 53., 4., 2, 38., 1.54), ('lower', 17., -33., 8.7, 205., 3.0, 53., 4., 2, 38., 1.54), ('upper', 0., 38., 9.1, 222., 3.2, 59., 4., 2, 38., 1.54)]
LX = [LineString([(x, -90), (x, 90)]).intersection(HULL_) for x in VX]; LZ = [LineString([(-90, z), (90, z)]).intersection(HULL_) for z in HZ]
LX = [g if g.geom_type == 'LineString' else max(g.geoms, key=lambda e: e.length) for g in LX]; LZ = [g if g.geom_type == 'LineString' else max(g.geoms, key=lambda e: e.length) for g in LZ]
bp = 1000.; _a = [(bp*TP, TP/2), (DP*1e3*TW, TP+DP*500), (FB*FT, TP+DP*1e3+FT/2)]; AR = sum(q for q, _ in _a); CG = sum(q*y for q, y in _a)/AR; IW = (sum(q*(y-CG)**2 for q, y in _a)+TW*(DP*1e3)**3/12)/1e12; ZW = IW/(max(CG, TP+DP*1e3+FT-CG)/1e3); AV = DP*TW/1e3
P = {}; ELS = []
def node(x, z): return P.setdefault((round(x, 2), round(z, 2)), len(P))
RINGS = [(b, r) for b in BELL for r in (b[3], b[7])]
def on(line, ax):
    pts = [line.coords[0], line.coords[-1]]+[(VX[i] if ax else line.coords[0][0], line.coords[0][1] if ax else HZ[i]) for i in range(len(VX if ax else HZ))]
    for b, r in RINGS:
        g = line.intersection(Point(b[1], b[2]).buffer(r, quad_segs=32).exterior)
        if not g.is_empty: pts += [tuple(p.coords[0]) for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Point']
    return sorted({(round(a, 2), round(c, 2)) for a, c in pts if line.distance(Point(a, c)) < .02}, key=lambda p: p[ax ^ 1])
SUP = set(); LOADP = {}
for ax, L in ((0, LX), (1, LZ)):
    for g in L:
        q = on(g, ax); SUP |= {node(*q[0]), node(*q[-1])}
        for a, c in zip(q, q[1:]): ELS.append((node(*a), node(*c), ax, math.dist(a, c)))
XY = np.array(list(P)); n = len(P); K = np.zeros((3*n,)*2); KE = []
for a, b, ax, L in ELS:
    ph = 12*E*1.*IW/(E/2.6*AV*L*L); k = E*IW/(L**3*(1+ph))*np.array([[12, 6*L, -12, 6*L], [6*L, (4+ph)*L*L, -6*L, (2-ph)*L*L], [-12, -6*L, 12, -6*L], [6*L, (2-ph)*L*L, -6*L, (4+ph)*L*L]]); d = [3*a, 3*a+1+(1-ax), 3*b, 3*b+1+(1-ax)]; K[np.ix_(d, d)] += k; KE.append((d, k))
K += np.eye(3*n)*1e-2
for s in SUP: K[3*s, 3*s] += 210e3*.025*2./20.          # 2 m of hull plate, 20 m of it, MN/m
for b, r in RINGS: LOADP[b[1], r] = [i for i, (x, z) in enumerate(XY) if abs(math.hypot(x-b[1], z-b[2])-r) < .03]
def ring(F, b, r, N, Mx, Mz):
    """push N (to the bow, MN) and moments on a ring, shared over the webs it meets; the ring itself is stiff"""
    i = LOADP[b[1], r]; x, z = XY[i, 0]-b[1], XY[i, 1]-b[2]; A = np.array([np.ones(len(i)), z, x]); F[np.array(i)*3] += A.T@np.linalg.solve(A@A.T+1e-9*np.eye(3), np.array([N, Mx, Mz]))
KI = np.linalg.inv(K); WORST = dict(M=0., V=0., R=0., w=0.)
def run(cases):
    for c in cases:
        F = np.zeros(3*n)
        for b, (thr, lat) in zip(BELL, c):
            ring(F, b, b[3], .0, b[6]*math.cos(lat), b[6]*math.sin(lat)); nE = b[8]; T_ = .499*1.35*nE*thr; m = (b[10]-T_/(12 if nE == 6 else 6)*(1 if thr else 0)); m = max(m, .3)*(12 if nE == 6 else 6)*b[7]/2; ring(F, b, b[7], T_, m*math.cos(lat), m*math.sin(lat))
        w = KI@F
        for d, k in KE: f = k@w[d]; WORST['M'] = max(WORST['M'], abs(f[1]), abs(f[3])); WORST['V'] = max(WORST['V'], abs(f[0]))
        WORST['R'] = max(WORST['R'], max(abs(w[3*s])*210e3*.025*2/20 for s in SUP)); WORST['w'] = max(WORST['w'], abs(w[0::3]).max()*1e3)
import itertools
run([[(t, a) for t in th] for a in np.arange(0, 2*math.pi, math.pi/4) for th in ((1,)*5, (0,)*5, (1, 0, 1, 1, 1), (0, 1, 1, 0, 1))])
LEN = sum(g.length for g in LX+LZ); WT = 7.85*(LEN*(DP*TW/1e3+FB*FT/1e6)*1.3+sum(2*math.pi*r*DP*.014 for _, r in RINGS)*1.3)
head('28  Steel behind the aft face for the rear engines (S-153)')
THR = 18*.499
say(f'Eighteen rear engines push {THR:.0f} MN together, little beside the 200 MN of one drive. What counts are the five bells: 725 t each for the big ones, hanging {abs(-492.8-YF):.0f} m out behind the ship.')
say(f'Behind the aft face at y {YF:.0f} stands a grid of webs AW1, {DP:.0f} m deep, {TW:.0f} mm thick, inner flange {FB:.0f} x {FT:.0f}. The outer flange is the face itself, 25 mm. {len(VX)} webs run up and down, {len(HZ)} across, each from hull to hull. They are placed so that they touch the rings of the bells and the feet of the engine frames. Each ring goes on inside as a drum AR1 of the same depth, plate 14.')
bk = 5.34*math.pi**2*E/12/.91*(TW/1000.)**2/1.1
check('Web AW1 with face and flange', f'bending, {WORST["M"]:.1f} MNm', WORST['M']/ZW, FH, 'MPa'); check('Web AW1', f'shear, {WORST["V"]:.1f} MN, stiffener every 1.0 m', WORST['V']/AV, min(FH/math.sqrt(3), bk), 'MPa'); lam = 3000/(FB/math.sqrt(12))/93.9*math.sqrt(690/235); ph = .5*(1+.49*(lam-.2)+lam**2); check('Inner flange of AW1', 'pushed, held every 3.0 m', WORST['M']/ZW, FH/(ph+math.sqrt(ph*ph-lam*lam)), 'MPa')
check('Grid', 'way of its softest point, 1/500 of 118 m', WORST['w'], 236., 'mm'); A2 = 10.6/(2*22.9*.025); check('Aft face, plate 25', 'weight of a big bell and side push, in its plane', A2, FH/math.sqrt(3), 'MPa'); check('Foot of a small engine frame', '1.54 MN on two welds 0.5 m x 10 mm', 1.54/(2*.5*.010*.7), 760/1.25/math.sqrt(3), 'MPa'); check('Hull at the end of a web', 'frame every 2 m of plate', WORST['R']/(2*.025), FH, 'MPa')
say(f'Checked with all engines on, all off, and one group of a big bell off while the others push; loads in eight directions, all bells the same way. The most a point of the grid moves is {WORST["w"]:.0f} mm. The bells hang, so the engines point down by up to {math.degrees(WORST["w"]/1e3/30):.1f}°; swinging them by 6° covers it. Weight about {round(WT, -2):,.0f} t, on top of the steel counted so far.')
say('The loads are those of the 3D CAD set, with 1.10 g and 1.35: ring of a big bell 10.6 MN and 190 MNm, of a small one 3.2 MN and 59 MNm; feet of the engine frames 0.88 MN on 9 m radius (12 feet) and 1.54 MN on 4 m (6 feet).')
say('Between the webs there is room for the fuel pipes, and every web has holes of 0.8 x 1.6 m with a frame for people. From the grid the force goes into the hull, which is 25 mm with stiffeners LS1 up to y -412 (S-150). The same stiffeners have to run on to y -468.')
say('Not checked: shaking of the engines, heat of the jets in the face, start with one engine late, the small bells after the change of their iris.')
MYA = CHECKS[N0:]; bad = [c for c in MYA if c[2] > c[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#28')):])); [print(f'{a:36s} {b:62s} {d:8.0f} {c:8.0f} {u:4s} {d/c:5.2f}') for a, b, d, c, u in MYA]; print(n, len(ELS), {k: len(v) for k, v in LOADP.items()}, len(LOADP), WORST)
