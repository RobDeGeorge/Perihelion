"""Step 27, sheet S-152: what stands under the three big dishes. Grillage of beams in the roof, dish 3 by hand.   run: python struct_dish.py"""
import math, numpy as np, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
from scipy.linalg import lu_factor, lu_solve
from shapely.geometry import Point, Polygon, LineString
N0 = len(CHECKS); MPT = 1.35
#       foot x, y, roof, r of the mast, MNm, MN at the foot (3D CAD set), t, m to the pivot, swings of the mast alone, room under it, corners of the room, corners that are hull
DISH = {1: dict(x=-27.5, y=176., z=72., r=1.4, M=.45, N=.406, m=38., L=11.7, f=9.5, room='06TK04', use='corner lounge', P=[(-24.31, 176.91), (-19.35, 176.91), (-19.35, 170.91), (-23.9, 170.91), (-30.5, 177.51), (-29.55, 182.68), (-23.43, 181.69)], ang=45.),
        2: dict(x=38.5, y=176., z=56., r=1.8, M=.75, N=.568, m=53., L=12.8, f=10.5, room='10TS01', use='medbay', P=[(40.38, 174.79), (36.33, 198.14), (30.42, 197.12), (34.47, 173.76)], ang=9.84)}
HW = 6.; FT = dict(d=520., t=30., b=300., tf=30.)          # foot beam: web, flange; the roof plate is the upper flange
def sec(d, t, b, tf, bp=640., tp=25.):
    a = [(bp*tp, tp/2), (d*t, tp+d/2), (b*tf, tp+d+tf/2)]; A = sum(q for q, _ in a); c = sum(q*y for q, y in a)/A; I = bp*tp**3/12+t*d**3/12+b*tf**3/12+sum(q*(y-c)**2 for q, y in a); return I/1e12, I/max(c, tp+d+tf-c)/1e9
IF, ZF = sec(**FT); IR = Q.RB.I/1e12
def grillage(D, foot=True, h=.4):
    """roof over one room: beams both ways, walls as springs, the tube of the mast as a stiff ring. Gives turning stiffness (MNm/rad, weakest way) and the worst moment and shear"""
    P = Polygon(D['P']); c0 = Point(D['x'], D['y']); a = math.radians(D['ang']); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([D['x'], D['y']]); K_ = {}; n = 40; idx = {}
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            p = o+u*i*h+v*j*h
            if math.hypot(i*h, j*h) < 9 and P.buffer(.25).contains(Point(p)) or math.hypot(i*h, j*h) <= D['r']+.01: idx[i, j] = len(idx)
    N = len(idx); m0 = 3*N; K = np.zeros((3*N+3,)*2)
    def beam(p, q, I, ax):
        L = h; k = 210e3*I; k = k*np.array([[12/L**3, 6/L**2, -12/L**3, 6/L**2], [6/L**2, 4/L, -6/L**2, 2/L], [-12/L**3, -6/L**2, 12/L**3, -6/L**2], [6/L**2, 2/L, -6/L**2, 4/L]]); d = [3*p, 3*p+1+ax, 3*q, 3*q+1+ax]; K[np.ix_(d, d)] += k; return d, k
    els = []; heavy = lambda k: foot and abs(k)*h <= D['r']+.45 and k % 2 == 0
    for (i, j), p in idx.items():
        for ax, (nb, line) in enumerate((((i+1, j), j), ((i, j+1), i))):
            if nb in idx:
                hv = heavy(line); I = IF if hv else (IR if ax == 0 and line % 4 == 0 else 1.*h*(.025**3)/12/.91); els.append((*beam(p, idx[nb], I, ax), hv, I))
    B_ = P.exterior
    for (i, j), p in idx.items():
        K[3*p+1, 3*p+1] += 1e-3; K[3*p+2, 3*p+2] += 1e-3
        if B_.distance(Point(o+u*i*h+v*j*h)) <= h*.72: K[3*p, 3*p] += 210e3*.008/HW*h        # MN/m: 8 mm of wall; the couple of a foot balances within a storey and a half
        rr = math.hypot(i*h, j*h)
        if D['r']-.3 < rr <= D['r']+.21 or not foot and False:
            g = np.zeros(3*N+3); g[3*p] = 1; g[m0] = -1; g[m0+1] = -i*h; g[m0+2] = -j*h; K[:] += 1e6*np.outer(g, g)
    LU = lu_factor(K); area = np.zeros(3*N+3); area[0:3*N:3] = h*h
    def solve(Mu, Mv, N_, q=0.):
        F = np.zeros(3*N+3); F[m0:] = N_, Mu, Mv
        F += q*area
        w = lu_solve(LU, F); mm = max(abs((k@w[d])[1::2]).max() for d, k, hv, I in els if hv); ss = max(abs((k@w[d])[0::2]).max() for d, k, hv, I in els if hv); return w, mm, ss
    w1, w2 = solve(1, 0, 0)[0], solve(0, 1, 0)[0]; A = np.array([[w1[m0+1], w2[m0+1]], [w1[m0+2], w2[m0+2]]]); kt = 1/np.linalg.eigvalsh((A+A.T)/2).max(); worst = [0, 0]
    for t in np.arange(0, 2*math.pi, math.pi/8):
        for q in (0., -PD): _, mm, ss = solve(MPT*D['M']*math.cos(t), MPT*D['M']*math.sin(t), MPT*D['N'], q) if q == 0 else solve(MPT*D['M']*math.cos(t), MPT*D['M']*math.sin(t), -.3*D['N'], q); worst = [max(worst[0], mm), max(worst[1], ss)]
    return kt, *worst
head('27  Feet of the big dishes (S-152)')
say('Two dishes stand on roofs of the tower, the third hangs under the jump hall. Loads at the foot come from the 3D CAD set, at 1.10 g with 1.0 m/s² sideways, here with 1.35. Strength is easy. Stiffness decides: a beam of the dish is 0.036° wide and has to stay on its target.')
RES = {}
for n, D in DISH.items():
    k0 = None; kt, mm, ss = grillage(D); inert = D['m']*D['L']**2/1e3; ff = math.sqrt(kt/inert)/2/math.pi; ft = 1/math.sqrt(1/D['f']**2+1/ff**2); ax = D['M']/1.0*.5; tilt = math.degrees(ax/kt); RES[n] = dict(k=kt, f=ft, tilt=tilt, M=mm, V=ss)
    check(f'Foot of dish {n}, beam DF1', f'bending, {mm*1e3:,.0f} kNm, with or without cabin air', mm/ZF, FH, 'MPa'); check(f'Foot of dish {n}, beam DF1', 'shear', ss/(FT['d']*FT['t'])*1e6, FH/math.sqrt(3), 'MPa'); check(f'Dish {n}, slowness', f'time of one swing, foot and mast ({ft:.1f} a second)', 1e3/ft, 500., 'ms')
# dish 3: cross of webs between the outer skin and floor FL3 of the jump hall
H3, A3, T3, R3 = 3.2, 6., 20., 1.494; M3, N3 = 1.67*MPT, .933*MPT; F3 = M3/(2*R3)+N3/4; check('Foot of dish 3, web DW1', f'shear, {F3*1e3:,.0f} kN on one of four', F3/(H3*T3)*1e3, FH/math.sqrt(3), 'MPa'); check('Foot of dish 3, tube to the webs', 'four welds, each 2 x 3.0 m x 8 mm', F3/(2*3.0*8)*1e3, 760/math.sqrt(3)/1.25/.9*.9, 'MPa')
check('Floor FL3 of the jump hall, lower plate', 'pull of one web on 1.0 m of a floor web 16', F3/(1.0*16)*1e3, FH, 'MPa')
kw = 210e3/2.6*H3*T3/1e3/(A3/2-R3)*2*R3**2*2; I3 = (20*28.**2+66*25.**2/3)/1e3; f3f = math.sqrt(kw/I3)/2/math.pi; f3 = 1/math.sqrt(1/2.7**2+1/f3f**2)
check('Dish 3, slowness', f'time of one swing, foot and mast ({f3:.1f} a second)', 1e3/f3, 500., 'ms')
a, b = RES[1], RES[2]
say(f'Foot of dishes 1 and 2: the tube of the mast is welded to the roof plate from outside. Under the roof it goes on as a ring, {FT["d"]:.0f} mm deep, and stands on beams DF1 in both directions, every 0.80 m, web {FT["d"]:.0f} x {FT["t"]:.0f} with flange {FT["b"]:.0f} x {FT["tf"]:.0f}. They run to the walls of the room below and take the place of the roof beams RB1 there. They hang {25+FT["d"]+FT["tf"]:.0f} mm under the top of the roof and fit into the ceiling void of 600 mm.')
say('Cabin air is the hard case, not the dish: the stiff ring draws the lift of the whole roof round it.')
say(f'Stiffness of the foot: {a["k"]:,.0f} and {b["k"]:,.0f} MNm per radian. The CAD set found 9.5 and 10.5 swings a second for masts on a rigid foot. With the real roof it is {a["f"]:.1f} and {b["f"]:.1f}, for dish 3 {f3:.1f} in place of 2.7. Limit taken here: 2 a second, so that the drives can hold the beam with a slower correction. At 0.5 m/s² of thrust the feet tilt {a["tilt"]:.4f}° and {b["tilt"]:.4f}°, a tenth of the beam. That tilt is steady, the dish corrects it once.')
say(f'The mast has to end on the roof, +72 and +56, not 1 m lower as in the CAD set: there it would stand in the ceiling of a lounge and of the medbay. Dish 1 stands 1.59 m from the slanting edge of the roof, its tube has r 1.40. A foot flange outside (r 1.62) would hang over the edge, so the tube is welded without one.')
say(f'Dish 3 hangs. Between the outer skin at -43.0 and the lower plate of floor FL3 at -39.8 a cross of four webs DW1, 3.2 m high and 20 mm thick, joins the tube to the webs of the floor. The most loaded web carries {F3*1e3:,.0f} kN. Nothing goes through the floor.')
say('Estimated: walls as springs, 8 mm of plate, 6 m of effective height. Not checked: the drives shaking the roof over the medbay, wear, a hit by grit, leaks round the cables.')
MYD = CHECKS[N0:]; bad = [c for c in MYD if c[2] > c[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#27')):])); [print(f'{a:40s} {b:58s} {d:8.0f} {c:8.0f} {u:4s} {d/c:5.2f}') for a, b, d, c, u in MYD]
