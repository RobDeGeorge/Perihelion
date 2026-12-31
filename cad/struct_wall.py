"""Step 26, sheet S-151: steel wall across the shield tank, so that each group of the reactor cooling has its own water. First order, by hand.   run: python struct_wall.py"""
import math, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, _H
N0 = len(CHECKS); S = _H.SHIELD; HX, Y0, Y1, F, C, X, G = (S[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'x', 'deck')); DY, DR = S['dome']
YW = -355.30          # bow face of the plate: between the trusses at y -354 (box 1,200) and -357 (box 900), 1.95 m free
T, SP = 20., 1.0; UP = dict(h=1000., tw=14., bf=350., tf=35.); WL = B.WL; H = WL-F; L = C-F; TRM = dict(h=1000., tw=50., bf=650., tf=70.); ZT, RT, RO = G+1., 2.4, 2.75          # tunnel: middle z, radius; radius of the hole
AFT, FORE = [B.TONS*q/(Y1-Y0) for q in (YW-Y0, Y1-YW)]
head('26  Wall across the shield tank (S-151)')
say(f'Both groups of the reactor cooling give their heat to the shield water. If the floor of the tank tears, both would stand dry. A tight wall at y {YW:.1f} gives each its own water: {round(FORE, -3):,.0f} t ahead, {round(AFT, -3):,.0f} t behind. It stands between two trusses, {abs(YW-(DY-DR)):.1f} m behind the glass dome. In the plane of the truss itself there is no room, its posts and diagonals fill it.')
def sect(u):
    """upright with the plate between two of them"""
    bp = min(SP*1e3, 60*T*.8); a = [(bp*T, T/2), (u['h']*u['tw'], T+u['h']/2), (u['bf']*u['tf'], T+u['h']+u['tf']/2)]; A = sum(q for q, _ in a); c = sum(q*y for q, y in a)/A; I = bp*T**3/12+u['tw']*u['h']**3/12+u['bf']*u['tf']**3/12+sum(q*(y-c)**2 for q, y in a); return A, I, I/max(c, T+u['h']+u['tf']-c), T+u['h']+u['tf']-c
q0 = 9.81*1.10*H; RT_ = q0*H*H/6/L; RB = q0*H/2-RT_; MM = max(RT_*x-q0/H*max(0, x-(L-H))**3/6 for x in [i*.02 for i in range(int(L*50)+1)])
A, I, Z, _ = sect(UP); check('Upright of the wall', f'one half empty, {MM*SP:,.0f} kNm, every {SP:.1f} m', MM*SP*1e6/Z, FH, 'MPa'); check('Upright of the wall', 'shear at the floor', RB*SP*1e3/(UP['h']*UP['tw']), FH/math.sqrt(3), 'MPa'); check('Plate of the wall', f'{T:.0f} mm between uprights', q0/1e3*(SP*1e3)**2/12/(T*T/6), FH, 'MPa')
DEF = 5*q0/2*SP*L**4*1e12/384/(E*I); LT = 3000.; ifl = UP['bf']/math.sqrt(12); lam = LT/ifl/93.9*math.sqrt(690/235)*.94; ph = .5*(1+.49*(lam-.2)+lam**2); check('Free flange of an upright', f'pushed when the bow half is empty, held every {LT/1e3:.0f} m', MM*SP*1e6/Z, FH*min(1, 1/(ph+math.sqrt(ph*ph-lam*lam))), 'MPa')
say(f'Load: water {H:.1f} m deep on one side, nothing on the other, 1.10 g. That is {q0:.0f} kPa at the floor. The uprights stand from floor to roof, {L:.0f} m. Day by day both sides press alike and the wall feels nothing.')
say(f'The bow face is smooth, uprights stand on the stern side. With one half empty the wall bows {DEF:.0f} mm. Each metre pushes the floor with {RB:,.0f} kN and the roof with {RT_:,.0f} kN; whole wall {RB*2*HX/1e3:.0f} and {RT_*2*HX/1e3:.0f} MN.')
SH = RB*2*HX/2*1e3/((Y1-Y0)*1e3*25); check('Floor of the tank, plate 25', 'push of the wall to the sides, in its plane', SH, FH/math.sqrt(3), 'MPa')
# hole for the tunnel
nc = 2*RO/SP; pz = q0*(WL-ZT)/H; PH = pz*2*RO*SP; a1 = ZT+RO-F; a2 = ZT-RO-F; NT = pz*2*RO*2*RO/2; b_ = 1.35; At, It, Zt, _ = sect(TRM); PT = NT+q0*.95*RO*(a2)/2; Mt = MM*(SP/2+.5)+pz*2*RO*RO*(ZT-F)*(C-ZT)/L*1.0
check('Uprights beside the tunnel', f'{Mt:,.0f} kNm', Mt*1e6/Zt, FH, 'MPa')
say(f'The tunnel goes through a hole of {2*RO:.1f} m. It cuts {nc:.0f} uprights; a stronger one, 50 mm web and flange 650 x 70, stands on each side with a beam over and under the hole. A bellows ring between hole and tunnel follows the {DEF:.0f} mm and holds {pz:.0f} kPa from either side. The uprights at x 13 and 20 stand at 12.65 and 20.35, clear of these wide flanges.')
FT5 = 5.2; SF5 = 1.35*FT5/2; ZF5 = 1000.*25*1000/6+400*40*1000; check('Girders under the steel tunnel', f'{FT5} MN up and down, 3.3 m apart, two of 1,000 x 25 + 400 x 40', SF5*1.2*1e9/ZF5, FH, 'MPa'); check('Girders under the steel tunnel', 'shear', SF5*1e6/25e3, FH/math.sqrt(3), 'MPa')
say(f'Glass cannot meet a wall that moves. So 5.5 m of the tunnel, y -358.95 to -353.45, are a steel tube 4.80 m wide with both pressure doors in it, 1.40 x 2.10 m, at y -354.3 and -358.3 (3D CAD, tank_wall.step). With water ahead and air behind, water and ring push this tube with 4.3 MN along the ship. Its feet press with {FT5} MN on one end and pull with as much on the other, and the water lifts it with 1.1 MN. Two girders in the floor of the tank take that, at x 14.5 and 18.5 from truss TT2 to the second truss behind, bolted and welded to the feet.')
# the wall as a girder: it is stiffer than the trusses and draws load
bw = 3.; w = (B.QF+B.QR)*bw; Mg = max(w*B.XS**2/2-w*(HX-B.XS)**2/2, w*(HX-B.XS)**2/2); Vg = w*max(B.XS, HX-B.XS); tau = Vg*1e3/((L-1)*1e3*T); check('Wall as a girder across the ship', f'shear, takes {bw:.0f} m of tank, floor and roof', tau, min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(T/(SP*1e3))**2/1.1), 'MPa'); Ac = 2*600*25+300*80; check('Wall as a girder across the ship', 'strip along floor and roof, 300 x 80 with the plates', Mg*1e3/(L-.5)*1e0/Ac, FH, 'MPa')
say(f'The wall is stiffer than the trusses beside it, so it takes a part of the tank: counted {bw:.0f} m, half the way to each neighbour, {w:,.0f} kN per metre. For that it has a strip 300 x 80 along floor and roof.')
WT = 7.85/1e9*1e0*(2*HX*1e3*L*1e3*T+2*HX/SP*L*1e3*(UP['h']*UP['tw']+UP['bf']*UP['tf'])+2*2*HX*1e3*300*80+2*L*1e3*(TRM['h']*TRM['tw']+TRM['bf']*TRM['tf']))*1.08; say(f'Weight about {round(WT, -1):,.0f} t with flange holders and welds. {WT*9.81/2/HX:.0f} kN on each metre of floor.')
import sys as _s; _s.path.insert(0, 'studies')
def boil(t, margin=1.06, t0=30., hot=1200.):          # hot: heat in the lead and steel of the reactor when it stops, GJ (set M)
    from decay_heat_check import A as a_, L as l_
    P = 3276.*margin/200; R, l1, l2, e1, e2 = .62, 4.91e-4, 3.41e-6, .474, .419; f = lambda s: P*(sum(p/q*math.exp(-q*s) for p, q in zip(a_, l_))+e1*R*math.exp(-l1*s)+e2*R*(l1/(l1-l2)*math.exp(-l2*s)-l2/(l1-l2)*math.exp(-l1*s))); need = t*.95*4.19*(100-t0)/1e3; e, s = hot, 0.
    while e < need: e += f(s)*600/1e3; s += 600          # GJ
    return s/86400, f(s), f(s)/2.257*86.4
BD, BQ, BT = boil(AFT); say(f'With only the aft half left its water starts to boil after about {BD:.1f} days (set M: 14.6, with the heat that lies in the hot lead) and then gives off about {round(BT, -1):,.0f} t of steam a day ({BQ:.1f} MW). It needs a steam outlet to space that opens by pressure and a refill connection from other tanks, sets M and P.')
say('One opening joins the halves, decided by the Captain: DN200 at x 30.5, z 50.6, 4.2 m under the water, hole 300 mm in the plate, sleeve welded in, a ring 100 x 20 round it on both faces. It lies between two uprights and cuts none. If one half boils dry, water of the other flows over. If one half tears, the other loses at most these 4.2 m. A rod through the tank roof (hole 100 mm at x 30.5, y -354.95) shuts it. Steam at 15 kPa over one half adds less than a tenth to the push of the water.')
say('Three openings 0.8 x 0.6 m near the roof, z 55.30 to 55.90, at x -1.5, -0.5 and 0.5, each between two uprights, rim 100 x 20, over the highest water (55.21): both halves have one space for steam (M-270). So water of one half feeds the other when the reactor heats the tank, also while the ship turns. If one half tears, the other keeps its water.')
say('Not checked: waves, the shock when a half empties fast, holes for sensors, rust in the narrow gaps to the trusses (0.35 m ahead, 0.20 m behind the uprights: paint and weld before the trusses close), the joint to the sides of the tank.')
MYW = CHECKS[N0:]; bad = [c for c in MYW if c[2] > c[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#26')):])); [print(f'{a:36s} {b:62s} {d:8.0f} {c:8.0f} {u:4s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYW]
