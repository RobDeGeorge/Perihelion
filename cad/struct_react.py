"""Step 31, sheet S-156: floor FL7 under the reactor. Field plates pull it up as the reactor presses it down.   run: python struct_react.py"""
import math, numpy as np, struct_big as B, struct_floor as C, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); H = B._H.HALL; X0, X1, Y0, Y1 = -34., 34., H['y0'], H['y1']; LA, LB = X1-X0, Y1-Y0
LEAD = 7700.; RW = tuple(q+LEAD for q in (7700., 15800., 27200.)); RF, YC = 11.3, -344.; NF = 60.3; D7 = 3.9          # weight, t: least, middle, most (CAD, reactor_weight.py); circle of the feet; MN a foot at most, drives pushing
FT = [(RF*math.cos(a), YC+RF*math.sin(a)) for a in (math.pi*k/4+math.pi/8 for k in range(8))]; MID = (-22., 22., -366., -322.)          # thick field
G_ = 1.35; Hh = 13.5          # m, height of the centre of mass over the floor is in NF already
head('31  Floor FL7 under the reactor (S-156)')
say(f'The 3D CAD set estimates the reactor at {RW[0]-LEAD:,.0f} to {RW[2]-LEAD:,.0f} t, middle {RW[1]-LEAD:,.0f}, most of it in nine magnet rings. The lead in it, {LEAD:,.0f} t (M-260), is added in full here: {RW[2]:,.0f} t at most. The floor of 25 kPa cannot carry that. The first idea was eight legs through the cistern down into the frames of the hull. But the field plates under the reactor are in the hall floor: they pull the reactor down and are pulled up themselves. Legs to the hull would leave that upward pull in the hall floor, {RW[2]*9.81/1e3:.0f} MN, and it would have to come back to the hull through the columns of the cistern.')
say(f'So the floor itself takes both. Between the hall floor at -32 and the roof of the cistern at -36 there are 4 m, free of pipes. One piece fills them: plate, webs, plate, {D7} m deep over the whole hall. The reactor stands on it with eight feet on a circle of {2*RF:.1f} m. Nothing stands in the cistern, so hot coolant drained into it finds no leg of the reactor.')
res = {}
def solve(F, tot_all, q):
    """F MN a foot with the factor; uplift over the whole hall (even), or only within the thick field (near)"""
    P = [(f, x-X0, y-Y0) for f, (x, y) in zip(F, FT)]; return C.plate(LA, LB, [(f, x, y, 2.4) for f, x, y in P], -sum(F)/LA/LB+q, 69, 81)
nv = lambda x, y: math.sqrt(x*x-x*y+y*y)
gx, gy = np.linspace(X0, X1, 69), np.linspace(Y0, Y1, 81); inn = (abs(gx[:, None]) <= 22) & (abs(gy[None, :]-YC) <= 22)
Nv = RW[2]*9.81/8/1e3; dN = NF-Nv; lean = [G_*(Nv-dN*(y-YC)/(RF*math.cos(math.pi/8))) for _, y in FT]; even = [G_*Nv]*8
Ms = Vs = Mo = Vo = 0.; WM = np.zeros((69, 81))
for F in (even, lean):
    for q in (0., PD, -PD): a, b, v = solve(F, 0, q); m = np.sqrt(a*a-a*b+b*b); WM = np.maximum(WM, m); Ms, Mo, Vs, Vo = max(Ms, m[inn].max()), max(Mo, m[~inn].max()), max(Vs, v[inn].max()), max(Vo, v[~inn].max())
TM, TO, WMx, WOx, SPM, SPO = 45., 25., 30., 22., 2.5, 5.; DMP = [(0., YC+5), (0., YC-5), (5., YC), (-5., YC)]; DD = 2.7
cap = lambda t, b: min(FH, 4*math.pi**2*E/12/.91*(t/b)**2/1.1); vc = lambda tw, b=1000.: min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(tw/b)**2/1.1)
check('Floor FL7, middle 44 x 44 m, plates 45', f'{Ms:.0f} MNm/m, feet and air on one side', Ms/D7/TM*1e3, cap(TM, 625), 'MPa'); check('Floor FL7, outside, plates 25', f'{Mo:.0f} MNm/m', Mo/D7/TO*1e3, cap(TO, 625), 'MPa')
check('Webs in the middle, 30', f'every {SPM} m both ways, stiffener every 1.0 m', Vs*SPM/(D7*WMx)*1e3, vc(WMx), 'MPa'); check('Webs outside, 22', f'every {SPO:.0f} m both ways, stiffener every 1.0 m', Vo*SPO/(D7*WOx)*1e3, vc(WOx), 'MPa')
FM = G_*NF; LW = 4*2.4; TRG = 50.; check('Foot of the reactor', f'{FM:.0f} MN on cross and ring webs of {TRG:.0f}, foot 2.4 x 2.4 m', FM/(LW*TRG)*1e3, FH, 'MPa'); check('Cross and ring webs, shear', '4 faces, 3.9 m', FM/(4*D7*TRG)*1e3, FH/math.sqrt(3), 'MPa')
NB, FB_ = 16, .9*1000*2676/1.25/1e6; UL = G_*dN; check('Bolts of a foot', f'{UL:.0f} MN up: field plates off while the drives push, {NB} x M64 10.9', UL/NB*1e3, FB_*1e3, 'kN')
check('Frame round a cooling shaft', 'webs 50 beside the hole take the two webs that are cut', Vs*SPM/(D7*50.)*1e3*1.5, vc(50.), 'MPa'); check('Frame round a dump pipe', 'webs 50, field of 5 x 5 m without webs', Vs*SPM/(D7*50.)*1e3*2, vc(50.), 'MPa')
HP, HB, JET = .60, 1.9, 1.8; check('Wall of a shaft hole, 50', f'steam of {HP:.2f} MPa for hours, rings every 1.0 m, factor 1.5', 1.5*HP*1000**2/(2*50**2), .9*FH, 'MPa')
check('Ring round a shaft hole, 300 x 40', f'{HB} m between corners', 1.5*HP*1.*HB**2/12*1e9/(40*300**2/6), .9*FH, 'MPa'); check('Foot of a cooling shaft', f'119 t and a jet of {JET} MN on webs 50, 4 x 1.9 m', (1.35*119*9.81/1e3+1.5*JET)*1e6/(4*1900*50), FH, 'MPa')
_t = B.TG3; check('Beam TG4 under the tank floor, as TG3', 'cooler, head box and vessels, 262 t (S), beside 6.0 m of water', (1.35*262*9.81/2*6/4+B.QF*2*36/8)*1e6/_t.Z, _t.fy, 'MPa')
SH_ = 1.35*RW[2]*.5/1e3; check('Keys of the feet', f'{SH_:.0f} MN along the ship from the drives, 8 keys 300 x 1,000', SH_/8/(.3*1.)*1.5, FH/math.sqrt(3), 'MPa')
W7 = ((44*44)*(2*TM+WMx*D7*2/SPM)+(LA*LB-44*44)*(2*TO+WOx*D7*2/SPO))*7.85/1e3*1.18+8*2.4*4*D7*TRG*7.85/1e3
say(f'The reactor presses with {G_*RW[2]*9.81/1e3:.0f} MN, factor {G_}. The drives push the ship with 0.5 m/s²: the aft feet get up to {NF:.0f} MN each, the fore feet {2*Nv-NF:.0f}. No foot lifts. Taken: the plates pull evenly over the hall. If they pull mostly right under the reactor, the floor has less to do.')
say(f'If the field plates fail while the drives push, nothing holds the reactor down and it would tip to the stern: {UL:.0f} MN up on the fore feet, with factor. So each foot has {NB} bolts M64 of class 10.9 through the pad into the cross webs. If only one drive pushes, the ship gains half as much speed, so both drives count.')
say(f'Holes: the two cooling shafts, 1.90 m, cut two webs each; a frame of webs 50 round them takes over. The four dump pipes of the coolant, 2.6 m wide, stood in the 3D model at x ±10, y -329.2 and -348.8, two of them right under feet of the reactor. The Captain moved all four under the middle of the reactor, to (0, -339), (0, -349), (5, -344) and (-5, -344), between the columns of the cistern, straight down without a bend. A field of 5 x 5 m then has no web, with webs 50 round it and a second plate of 45, 1.4 m wide, round each hole.')
say(f'The beams FB1 and FG1 of S-144 and S-154 become a part of this floor: FB1 stiffens the upper plate every 2.5 m, the webs stand on the lines of FG1 and between. The shafts of the reactor cooling and the sleeves of the cells go through between two webs. Four outlets of the hall, RHV-1 to 4 (M-252), need holes of 1.70 m at x ±31, y -375 and -312: they pass between the webs with 0.15 m to spare; each hole in a plate of 25 gets a ring 300 x 75, which puts back the 42,500 mm² that the hole takes away. The columns CC4 below stay: they prop the floor and hold its lower plate if the cistern is under pressure.')
say(f'Shafts of the reactor cooling (3D CAD set, 31 December): they stand on this floor, foot plate 2.4 x 2.4 m, 40 mm, 111 t (N) and 119 t (S). A torn pipe blows down through the hole into the cistern: 1.8 MN, and steam of 0.60 MPa and 159 °C for hours. The hole has walls of 50 mm with rings, and inside them a liner of 10 mm with 50 mm of insulation, so that the floor stays under 60 °C; clear 1.78 m. The coolers, head boxes and vessels, at most 262 t each, hang from the floor of the shield tank on two beams TG4 between two trusses. When the shaft is hot it grows 106 mm: the bellows under the head box takes it.')
say(f'Heat: when hot coolant lies in the cistern, the lower plate is the ceiling over it. It needs the lining of the cistern on its underside, 0.3 m of brick on anchors, and air through the webs. Lead of 1,200 to 1,560 K, decided: with insulating brick (0.3 W/mK) about 0.9 kW/m² come through, the air in the floor takes them. The cistern gets four discs of 1.1 m to space that open at 130 kPa, because hot lead heats its air (M-260).')
say(f'Steel about {round(W7, -2):,.0f} t in place of 750 t of beams. With the lead half gone all numbers are smaller, except the bolts, which are checked with the full weight. Not checked: the base of the reactor above its feet, holes near a foot. The weight is an estimate with a wide range; the floor is made for its top.')
MYF = CHECKS[N0:]; bad = [c for c in MYF if c[2] > c[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#31')):])); [print(f'{a:44s} {b:62s} {d:8.0f} {c:8.0f} {u:4s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYF]; print(W7)
