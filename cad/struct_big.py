"""What carries the shield tank, the coolant cistern and the propellant tanks (S-132, S-133). Same rules as struct_calc.py: first-order, line by line, and it stops if a member is overloaded.   run: python struct_big.py"""
import math, struct_calc as Q
from struct_calc import E, FH, FD, PD, Sec, Deep, STEEL_HULL, STEEL_DECK, _H, G_K
LINES, CHECKS = [], []
def head(m): LINES.append('#'+m)
def say(m): LINES.append(m)
def check(who, what, dem, cap, unit): CHECKS.append((who, what, dem, cap, unit)); return dem/cap
def box(b, t, L):
    """square box of S690QL b x t, L m long: area mm2, tension kN, compression kN (buckling curve b); the plates are held by ribs inside"""
    A = b*b-(b-2*t)**2; fy = (690. if t <= 50 else 650.)/1.1; i = math.sqrt((b*b+(b-2*t)**2)/12); l = L*1e3/i/93.9*math.sqrt(fy*1.1/235); p = .5*(1+.34*(l-.2)+l*l); return A, A*fy/1e3, A*fy/1e3/max(1., p+math.sqrt(max(0, p*p-l*l)))
# ------------------------------------------------ 13 shield tank
S = _H.SHIELD; HX, Y0, Y1, F, C, TX = (S[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'x')); DY, DR = S['dome']; WL = 55.5; HW = WL-F; NDK = 4
XS = 35.5; XN = (0., XS/3, 2*XS/3, XS, (XS+HX)/2, HX)                                       # the double wall between reactor hall and heat exchanger halls, x 34 to 37; posts of the trusses
WA = 9.81*HW; QF = 1.35*(WA+12.); QR = NDK*(1.35*G_K+1.5*5*.7)+1.35*4.; TONS = 2*HX*(Y1-Y0)*HW
head('13  Shield tank, floor at +36 (S-132)')
say(f'{TONS:,.0f} t of water, {HW:.1f} m deep, over a reactor hall 68 m wide. Floor: {WA:.0f} kPa and 12 kPa of steel, times 1.35 = {QF:.0f} kPa. Roof: {NDK} decks with rooms and its own steel, {QR:.0f} kPa.')
HT = C-F-1.; TY = [-381., -375., -369., -363., -357., -333., -327., -321.]; GAP = (-354., -336.); YR = -315.; TT2Y = (*GAP, YR)      # YR: the truss behind the end room of the tunnel (y -314 to -306)
# the gap round the dome is carried by a double truss at each end: 9 m of it each, plus 1.5 m to its neighbour
TRUSS = {'TT1': 6., 'TT2': 10.5}; D = {}
say(f'Trusses across the ship stand in the water, as deep as the tank ({HT:.0f} m between the middles of their chords), so the water passes and the view from the tunnel stays open. They rest on the double wall at x {XS} on both sides (x 34 to 37, between the reactor hall and the heat exchanger halls) and reach {HX-XS:.1f} m past it to the side of the tank.')
SIZES = {'TT1': dict(ch=(900, 35), dg=(900, 48), po=(900, 62)), 'TT2': dict(ch=(1200, 50), dg=(1200, 56), po=(1200, 65))}
for n, b in TRUSS.items():
    w = (QF+QR)*b; a, c = XS, HX-XS; Mn = w*c*c/2; Mm = w*a*a/2-Mn; z = SIZES[n]; ld = lambda i: math.hypot(XN[i+1]-XN[i], HT)
    N = max(Mn, Mm)/HT; A, T, _ = box(*z['ch'], XN[1]-XN[0]); K = box(*z['ch'], XN[1]-XN[0])[2]; check(f'{n} chord', f'{z["ch"][0]} box, {N/1e3:.0f} MN', N, K, 'kN')
    V = {i: w*(XN[i]+XN[i+1])/2 if i < 3 else w*(HX-(XN[i]+XN[i+1])/2) for i in range(5)}; dg = {i: V[i]*ld(i)/HT for i in V}
    At, Tt, _ = box(*z['dg'], 1.); mx = max(dg[i] for i in dg if i != 1); check(f'{n} diagonal', 'pulled', mx, Tt, 'kN'); check(f'{n} diagonal at the tunnel', f'pushed, {ld(1):.1f} m', dg[1], box(*z['dg'], ld(1))[2], 'kN')
    P = V[2]; check(f'{n} post', f'pushed, {HT:.0f} m', P, box(*z['po'], HT)[2], 'kN'); R = w*HX
    D[n] = dict(b=b, w=w, Mn=Mn, Mm=Mm, N=N, V=V, dg=dg, post=P, R=R)
    I = 2*A*(HT*500)**2; sag = 5*w*(2*a*1e3)**4/(384*E*I)-Mn*1e6*(2*a*1e3)**2/(8*E*I); D[n]['sag'] = 1.25*sag/1.35; check(f'{n} truss', 'sag in the middle, span/500, full tank', D[n]['sag'], 2*a*1e3/500, 'mm')
    say(f'{n} carries {b:.1f} m of tank: {w:,.0f} kN per metre of length. Moment in the middle {Mm/1e3:,.0f} MNm, over the wall {Mn/1e3:,.0f} MNm, so {N/1e3:.0f} MN in the chords. Shear by the wall {max(V.values())/1e3:.0f} MN. It hands {R/1e3:.0f} MN to the wall on each side.')
say(f'Between y {GAP[0]:.0f} and {GAP[1]:.0f} there is no truss, for the glass dome of the tunnel ({DR:.0f} m radius at y {DY:.0f}). One TT2 stands at each end of this gap. The other eight are TT1, every 6 m.')
b_ = (Y1-YR)/2; we = (QF+QR)*b_; Me = we*(HX-XS)**2/2; Ve = we*max(XS, HX-XS); A_e, T_e, _ = box(900, 35, 6.); K_e = box(900, 35, 6.)[2]
check('End wall as a girder', 'shear in the 25 mm plate', Ve*1e3/(HT*1e3*25), FH/math.sqrt(3), 'MPa'); check('End wall as a girder', 'chord EC, 900 x 35 box', Me/HT, K_e, 'kN')
say(f'The end room of the tunnel (y -314 to -306, 9.2 m wide) has no space for a truss. So a TT2 stands behind it at y {YR:.0f}, and between it and the forward wall there is none for {Y1-YR:.0f} m. The TT2 carries {(Y1-YR)/2+3:.1f} m of tank. The forward wall takes the last {b_:.1f} m: as a girder {HT:.0f} m deep it sees {Ve/1e3:.0f} MN of shear, {Ve*1e3/(HT*1e3*25):.0f} MPa, and needs a chord EC at floor and roof, a box 900 x 35, for {Me/HT/1e3:.0f} MN.')
g = Deep('TG3', 3000, 25, 700, 40); lg = GAP[1]-GAP[0]; wg = QF*4; mg = wg*lg*lg/8; check('TG3 girder under the dome', f'{lg:.0f} m, every 4.0 m', mg*1e6/g.Z, g.fy, 'MPa'); check('TG3 girder under the dome', 'shear', wg*lg/2*1e3/g.Av, g.fy/math.sqrt(3), 'MPa'); TG3 = g
TS2 = Sec('TS2', 600, 25, 380, 18, 280, 32, STEEL_HULL); ws = QF*.6; ms = ws*36/10; check('TS2 floor stiffener', '6.0 m, every 0.60 m', ms*1e6/TS2.Zf, TS2.fy, 'MPa'); me_ = ws*(Y1-YR)**2/8; check('TS2 under the end room', f'{Y1-YR:.0f} m, every 0.60 m', me_*1e6/TS2.Zf, TS2.fy, 'MPa'); check('TP25 tank floor', 'bending between stiffeners', QF/1e3*600**2/(2*25**2), FH, 'MPa')
say(f'Floor: 25 mm S690QL, stiffeners T 380 x 18 + 280 x 32 every 0.60 m from truss to truss, {ms*1e6/TS2.Zf:.0f} MPa. In the gap girders TG3, {g.h:.0f} deep, hang under the floor every 4.0 m in the {F-32:.0f} m between the tank and the reactor hall: {mg:,.0f} kNm.')
qs = 1.35*WA; f3 = Deep('TF3', 2200, 25, 600, 45); mf = qs*6*HW**2/(9*math.sqrt(3)); check('TF3 frame on the sides', f'{HW:.0f} m of water, every 6.0 m', mf*1e6/f3.Z, f3.fy, 'MPa'); m2 = qs*.6*36/10; check('TS2 on the sides', '6.0 m between frames', m2*1e6/TS2.Zf, TS2.fy, 'MPa'); TF3 = f3
say(f'Sides and ends: 25 mm plate with TS2 lying every 0.60 m, frames TF3, {f3.h:.0f} deep, every 6.0 m from floor to roof: {mf:,.0f} kNm, {mf*1e6/f3.Z:.0f} MPa.')
nw = (QF+QR)*HX; tw = 25.; SW = Sec('SW2', 800, tw, 290, 14, 220, 30, STEEL_HULL); i_ = math.sqrt(SW.I/SW.A); l_ = 4000/i_/93.9*math.sqrt(690/235); p_ = .5*(1+.49*(l_-.2)+l_*l_); cap = 2*SW.A/.8*FH/1e3/(p_+math.sqrt(p_*p_-l_*l_)); gap_l = (GAP[1]-GAP[0])/2+3
check('SW2 double wall', 'load per metre, 4.0 m between levels', nw, cap, 'kN/m'); R2 = D['TT2']['R']; check('SW2 under a TT2', 'spread over 10.5 m by the wall', R2/10.5, cap, 'kN/m')
NWALL = nw; WCAP = cap
say(f'The wall takes {nw:,.0f} kN per metre on each side. It is a box: two plates of 25 mm S690QL at x 34 and x 37, each with ribs F1, T 290 x 14 + 220 x 30, every 0.80 m and tied together at every level, 4.0 m. It holds {cap:,.0f} kN per metre. The doors to the heat exchanger halls (3.2 m wide, y -369 and -329) need a frame that leads {nw*3.2/1e3:.0f} MN round them.')
A_ = 2*(3.2*nw/2)*1e3/FH; say(f'Door frame: {3.2*nw/2/1e3:.0f} MN more on each side of a door, so {A_/2/1e3:.0f},000 mm² of extra plate on each side: a post 600 x 70 in each of the two plates.'); check('Post beside a door', 'steel put back, each side', 3.2*nw/2*1e3/FH, 2*600*70, 'mm²')
DH = 2.7; check('Post beside a hole for a lead loop', f'hole {DH} m round, 600 x 70 in each plate, 6 m high', DH*nw/2*1e3/FH, 2*600*70, 'mm²'); check('Ring in a hole for a lead loop, 40 x 3,000', 'air of one hall on it', .152*DH*1e3/2/40, FH, 'MPa')
say(f'Lead loops of the reactor (M-260): eight round holes of {DH} m, at y -341 and -360 on both sides, z 13.15 (hot) and -17.45 (cold). Each gets the posts of a door, from 1.7 m under to 1.7 m over the hole, and a ring of 40 mm from plate to plate that closes the wall. The tie at level +12 ends at the ring. A bellows between pipe and ring keeps the halls apart. The pipes hang from the halls and do not rest on the wall. A slot of 450 x 250 for argon and oil goes through at y -370, z -20.1, both sides, midway between two ribs, with a sleeve of 12 mm. One round hole of 250 for argon at y -344, z 23.75, both sides, sleeve 12 mm.')
# ------------------------------------------------ 14 cistern
K = _H.CIST; CH = K['z1']-K['z0']; TR = 10.; VC = 2*K['hx']*(K['y1']-K['y0'])*CH
head('14  Coolant cistern, floor at -48 (S-133)')
cw = 1.35*(9.81*CH+6); say(f'Empty in service. If the reactor is drained into it and it fills up, {VC:,.0f} m³ stand {CH:.0f} m deep: {9.81*CH:.0f} kPa on the floor. Its 96 columns stand 10 x 10 m.')
QH = 1.35*(6+25)+1.5*5; NC = QH*TR*TR; A, Tc, Pc = box(500, 25, CH); check('CC4 column in the cistern', f'10 x 10 m of reactor hall floor, {CH:.0f} m', NC, Pc, 'kN'); say(f'The columns carry the floor of the reactor hall, taken as 25 kPa for machines: {QH:.0f} kPa, {NC:,.0f} kN each. A box 500 x 25 holds {Pc:,.0f}. The weight of the reactor itself is not known.')
NS = nw*TR; A5, T5, P5 = box(1500, 85, CH); check('CC5 column in line with the double wall', 'every 10 m', NS, P5, 'kN')
_DT, _HC = 90., CH*1e3; _d5, _d4 = XS*1e3*1.2e-5*_DT, HX*1e3*1.2e-5*_DT; _s5, _s4 = 1.5*E*_d5*1500/_HC**2, 3*E*_d4*500/_HC**2
check('CC5 after a dump of lead', f'floor {_DT:.0f} K warmer, grows {_d5:.0f} mm there, foot on a rocker', (NS/P5+_s5/(650/1.1))*100, 100., '%'); check('CC4 after a dump of lead', f'floor grows {_d4:.0f} mm at the outer row', (NC/Pc+_s4/(690/1.1))*100, 100., '%')
say(f'After a dump up to 25,000 t of lead lie on the floor. Between lead and steel lie 100 mm of magnesia brick and under it 300 mm of insulating brick (0.3 W/mK, 50 kPa); the hull under the cistern has no insulation inside, so that the heat gets out (set M). The steel then gets about 110 °C. The floor grows by up to {_d4:.0f} mm at the sides. The big columns CC5 stand on rockers, because a fixed foot would bend them by twice as much. All feet get the same brick round them, 0.6 m high.')
say(f'The double wall ends on the roof of the cistern at x {XS}. The model has columns at x 35 there, so these two rows (16 columns) take {NS/1e3:.0f} MN each and become boxes 1,500 x 85 in S690QL: {P5/1e3:.0f} MN. The other way is to run the wall on through the cistern with arches in it.')
# ------------------------------------------------ 15 propellant
H = _H.PROP; head('15  Liquid hydrogen and oxygen (S-133)'); PT = []; PG = .30                          # MPa: filling pressure of the tanks over cabin pressure
for x, y, r, t in H['tanks']:
    ri = r-.35; vol = math.pi*ri*ri*2*t+2/3*math.pi*ri**3; m = vol*.07083*.95; leg = 2*round(r*.55); me = {14.5: 2624., 11.5: 1964., 6.5: 1092.}[r]; N = 1.35*((m+me)*9.81)/leg*1.25; sh = 1.35*(PG+.0708*9.81*2*(t+r/2)/1e3)*r*1e3/40; Lf = abs(H['floor'])-t-1.4; A, T, Pl = box(500, 25, max(4., Lf))
    PT.append(dict(x=x, y=y, r=r, t=t, vol=vol, m=m, me=me, legs=leg, N=N, sh=sh, cap=Pl)); 
FAL = 290/1.25; w_ = max(PT, key=lambda q: q['sh']); check('Hydrogen tank shell', f'hoop, radius {w_["r"]} m, 40 mm', w_['sh'], FAL, 'MPa'); w2 = max(PT, key=lambda q: q['N']); check('Leg LG1 of a hydrogen tank', 'with 25 % for uneven legs', w2['N'], w2['cap'], 'kN'); LH = 2*sum(q['m'] for q in PT)-PT[2]['m']
PCR = lambda t, R, L: .92*E*(t/R)**2.5/(L/R)*1e3          # kPa, a thin cylinder between rings under pressure from outside
check('Hydrogen tank jacket', 'air of the hall against the vacuum, 22 mm, ring every 0.75 m, factor 2', 2*101.3, PCR(22, 14500, 750), 'kPa')
say(f'Six hydrogen tanks, {LH:,.0f} t in five of them (the smallest one to port is empty and open to visitors), at 95 % full and 71 kg/m³. Aluminium alloy 2219, 40 mm: {w_["sh"]:.0f} MPa at {PG*1000:.0f} kPa over the hall and full depth, limit {FAL:.0f} (0.2 % proof 290 when welded and aged, factor 1.25, to be checked with the maker). Largest tank {w2["m"]:,.0f} t on {w2["legs"]} legs, {w2["N"]:,.0f} kN a leg. Outside the insulation is a vacuum, so the outer jacket must stand the air of the hall: 304L, 22 mm, with rings 30 x 300 every 0.75 m on the outside. A plain jacket of 10 mm with rings every 6 m would give way at {PCR(10, 14500, 6000):.0f} kPa. With this jacket the largest tank weighs {w2["me"]:,.0f} t empty, more than its hydrogen (solids in cad/equipment).')
RB = 8.5; mb = 4/3*math.pi*(RB-.3)**3*1.1412*.95; Nb = 1.35*mb*9.81*1.15/10*1.25; Pb = box(840, 30, 12.5)[2]; md = (math.pi*6.1**2*(14.2-6.1)+4/3*math.pi*6.1**2*3.05)*1.1412*.95;          # dished heads 2 : 1
MD_ = 1.17          # drum with its shells and saddle
LO = 3*mb+9*md; check('Leg of an oxygen ball', '10 legs, 25 % for uneven legs', Nb, Pb, 'kN'); check('Oxygen ball shell', 'hoop, 40 mm', 1.35*(PG+1.141*9.81*2*RB/1e3)*RB*1e3/2/40, FAL, 'MPa')
MR = LO/LH; say(f'Oxygen: three balls of {mb:,.0f} t and nine drums with dished heads of {md:,.0f} t, {LO:,.0f} t in all, at 95 % full. That is {MR:.1f} t of oxygen for each tonne of hydrogen; engines that burn the two want about 6. '+(f'All the hydrogen would need {6*LH:,.0f} t. So most of the hydrogen is not burnt but heated by the reactor, or there is too little oxygen: for the owner.' if MR < 4 else 'That fits.'))
# forward leg of each ball: the outlet pipe (0.80 m over its jacket, axis +9.1) goes through it
NST = Nb/2; AST = 4*40*(400-40); ZCH = (840*800**3-780*740**3)/(6*800); MCH = Nb*1.5/4; UP_ = (1141*math.pi/4*.6**2-100)*9.81/1e3
check('Ball, crosshead over the outlet pipe', 'box 840 x 800 x 30, posts 1.50 m apart', MCH*1e6/ZCH, 355/1.1, 'MPa'); check('Ball, short post beside the pipe', 'box 400 x 40', NST*1e3/AST, 355/1.1, 'MPa'); check('Header LO-21, strap', 'uplift of the empty pipe in a spill, every 4 m, x 1.5', UP_*4*1.5, 40., 'kN')
say(f'The outlet pipe of each ball, 0.80 m thick, would cut through its forward leg, 0.84 m wide. So that leg stands on a crosshead, box 840 x 800 x 30, underside at +9.80 and top at +10.60, 0.30 m over the pipe. It rests on two short posts, box 400 x 40, at 0.75 m on either side of the pipe, each on its own block of G10. In a spill the liquid lifts the header LO-21 with {UP_:.1f} kN/m if it is empty (jacket 0.60 m, 100 kg/m assumed): a strap every 4 m, at least 1 m from the valve at x 30, holds it down.')
# rack of the upper drums: posts OP1 fixed in the floor, in the gaps of the lower row, right under the upper drums
ZR = 12.2; NR = 1.35*md*9.81*MD_/2*1.25; HR = 1.35*md*MD_/2*.5; Ar, _, Pr = box(800, 50, 2*ZR); Zr = (800**4-700**4)/4800; fr = HR*ZR*1e6/Zr; RACKX = (-21.75, -7.25, 7.25, 21.75); RACKY = (-291.7, -283.7)
check('Rack post OP1', 'weight, buckling, 0.5 m/s² sideways, as a sum', (NR/Pr+fr/FH)*100, 100., '%')
say(f'Drums of the lower oxygen room: five lie on the floor, four over the gaps between them, 0.37 m clear of the lower ones. The upper four stand on a rack: under each drum two posts OP1, box 800 x 50, S690QL, {ZR:.1f} m high, at x ±7.25 and ±21.75, y {RACKY[0]} and {RACKY[1]}, with a saddle on top. A post carries {NR/1e3:.1f} MN with 25 % for uneven saddles, and {HR:,.0f} kN sideways ({fr:.0f} MPa at the foot). They stand 4.0 m from the middle of the drum, where its shell is still round. The five lower drums sit on cradles at the same two places, y {RACKY[0]} and {RACKY[1]}; the model still has them 5.0 m from the middle, under the heads. The two posts of a drum are braced along the ship; across it they stand free, fixed in the floor. What carries the feet below -36 is open.')
# the cold floor of the oxygen rooms: what one tank leaves when it empties, and what keeps the ship steel warm
DO = dict(up=1.29, low=.96); HB = dict(up=1.5, low=1.2); TI = .20; KI = .036; TC_ = 90.; TW_ = 293.; SHR = .0028; WP = 8.          # m of liquid (set M); height of the basin; foam glass, m and W/mK between 90 and 293 K; K; shrinking of 304L; W/m2K under the floor
qi = (TW_-TC_)/(TI/KI+1/WP); tf = TW_-273-qi/WP; po = 1.141*9.81*DO['up']; SIG = 200e3*SHR
check('Basin, foam glass', f'{DO["up"]} m of liquid oxygen', po, 270., 'kPa'); check('Basin, steel floor under it', 'colder than the air below by', qi/WP, 40., 'K'); check('Basin, G10 block under a leg', '300 x 300, 100 MPa', Nb, 300*300*100/1e3, 'kN')
say(f'A tank that empties leaves {DO["up"]} m of liquid oxygen on the floor of the upper room and {DO["low"]} m in the lower one, at -183 °C, for days (set M). Ship steel S355 and S690 is brittle there. So both floors get a basin: a corrugated sheet of 304L, 2 mm, on {TI*1000:.0f} mm of foam glass, turned up {HB["up"]} and {HB["low"]} m at the walls. A flat sheet held at its edges would see {SIG:.0f} MPa from shrinking {SHR*100:.2f} %; the folds take it up, as in the tanks of gas ships.')
say(f'Through the foam glass come {qi:.0f} W/m², so the steel floor stays at {tf:.0f} °C. The liquid presses with {po:.0f} kPa, foam glass takes 270 with a factor of 3. Legs and cradles of the tanks do not stand on foam glass but on blocks of glass fibre G10, 300 x 300 and 200 high, through a welded collar in the sheet. Values of the makers to be checked.')
KT = {n: (2*2*HX*box(*z['ch'], 1.)[0]+2*(sum(math.hypot(XN[i+1]-XN[i], HT) for i in range(5))*box(*z['dg'], 1.)[0]+5.5*HT*box(*z['po'], 1.)[0]))*Q.RHO/1e9 for n, z in SIZES.items()}; KTOT = len(TY)*KT['TT1']+len(TT2Y)*KT['TT2']+(2*(HX*2+Y1-Y0)*(C-F)+2*HX*(Y1-Y0))*(25*7.85+TS2.kg/.6)/1e3+2*(Y1-Y0)*68*2*(25*7.85+Q.F1.kg/.8)/1e3
LINES.insert(next(i for i, l in enumerate(LINES) if l.startswith('#14')), f'Steel: {KT["TT1"]:,.0f} t for a TT1, {KT["TT2"]:,.0f} t for a TT2; with floor, sides and the double wall about {round(KTOT, -2):,.0f} t.')
bad = [c for c in CHECKS if c[2] > c[3]]
say('Fire: no water may fall within 6.6 m of a pipe with liquid hydrogen. The legs of the hydrogen tanks near such pipes, and the steel round the six hydrogen pumps and the hydrogen valves of the engine halls, get a coat that keeps them under 500 °C for 90 minutes (set F gives the places). It has to stand a splash of liquid hydrogen without falling off.')
OWN = list(CHECKS)      # only the checks of this module; others add theirs to CHECKS later

if __name__ == '__main__':
    print('\n'.join(LINES)); [print(f'{a:36s} {b:42s} {d:10.0f} {c:10.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in CHECKS]
