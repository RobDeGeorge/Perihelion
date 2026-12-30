"""What carries the jump drive (S-141) and the flywheels in the nacelle noses (S-142). Same rules as struct_big.py.   run: python struct_jump.py"""
import math, struct_big as B, struct_calc as Q
from struct_big import head, say, check, box, LINES, CHECKS
from struct_calc import E, FH, PD, Deep, _H
N0 = len(CHECKS); J = _H.JUMP; EN = _H.ENERGY; G = 9.81; ACC = .5
# ------------------------------------------------ 16 jump drive hall
head('16  Jump drive hall (S-141)')
MR, MH = 9000., 600.; MT = MR+MH; TJ = 2.32e12; R, RC, ZR, YR = J['R'], J['r'], J['z'], J['y']
NS_ = 1.35*MT*G/2*1.25; AS = 3*2*(9100+1600)*40-3*4*40*40; check('Saddle SD1', 'three boxes 9.1 x 1.6 m, plate 40', NS_*1e3/AS, FH, 'MPa'); PF = NS_/(12.4*8.8)
say(f'The fixed ring weighs {MR:,.0f} t, the turning hoops and their cage {MH:,.0f} t. Both saddles together carry {MT*G/1e3:.0f} MN; with 1.35 and 25 % for uneven bearing {NS_/1e3:.0f} MN each, {PF:.0f} kPa under a foot of 12.4 x 8.8 m. What carries that below the floor at -36 is open: about {NS_/1e3:.0f} MN each on two frames of the belly.')
HA = 1.35*MT*ACC; XA = math.sqrt((R+RC)**2-100); LA = J['hx']-XA; ZA = (700*1000**3-620*920**3)/6000; MA = HA/4*LA; NA = HA/2; AA, TA, PA = box(700, 40, LA)
check('Arm AR1, thrust along the ship', f'{LA:.1f} m from the wall, box 1000 x 700 x 40', MA*1e6/ZA, FH, 'MPa'); check('Arm AR1, push across the ship', 'two arms on one side', NA, PA, 'kN')
say(f'Four arms to the side walls at z {ZR-10:.1f} and {ZR+10:.1f} hold the ring against 0.5 m/s² in any direction, {HA:,.0f} kN in all. Along the ship they bend like brackets {LA:.1f} m long, {MA:,.0f} kNm each. The saddles alone would tip: the ring hangs {ZR-J["z0"]:.1f} m over a foot of 8.8 m.')
RHOC, SC = 1600., 1500e6; MV = RHOC*TJ/SC/1e3; MVS = Q.RHO*TJ/(FH*1e6)/1e3; check('Bands of the ring, carbon fibre', 'least mass by the virial law, 1,500 MPa', MV, MR, 't')
say(f'If the ring holds the {TJ/1e12:.1f} TJ as a magnetic field, the field pushes it apart. The virial law gives the least mass that can hold it: {MV:,.0f} t of carbon fibre at 1,500 MPa, but {MVS:,.0f} t of steel at {FH:.0f} MPa. So the bands have to be fibre; {MR:,.0f} t of steel would tear. The makers of the coil have to say how much of the energy stays in the ring.')
# the box of the main corridor
TX, TA_, TB_ = J['tube']; TH = TB_-TA_; tb = .025; It = 2*(2*TX*tb*(TH/2)**2)+2*tb*TH**3/12; Zt = It/(TH/2); LG = (J['y0'], *J['legs'], J['y1']); SP = max(b-a for a, b in zip(LG, LG[1:]))
gt = (4*(TX+TH/2)*tb*7.85*1.45)*G; qt = 1.35*(gt+10.)+1.5*5*3.4; Mt = qt*SP*SP/8; check('Tube TU1 between its legs', f'{SP:.0f} m, box 5.4 x {TH:.1f} m, plate 25', Mt*1e3/Zt/1e6*1., FH, 'MPa')
FR_ = Deep('TU2', 420, 16, 260, 30); mf = PD*1e3*1.6*TH**2/12; check('Tube frame TU2', 'every 1.6 m, hall empty or tube empty', mf*1e6/FR_.Z, FH, 'MPa')
RL = qt*(SP+12)/2/2; AL, TL, PL = box(900, 20, J['tube'][1]-J['z0']); check('Tube leg TU3', f'box 900 x 20, {J["tube"][1]-J["z0"]:.1f} m', RL*1.25, PL, 'kN')
say(f'The main corridor goes through the ring in a box of its own, {2*TX:.1f} x {TH:.1f} m, that touches neither ring nor hoops. It spans {SP:.0f} m between its legs at y {J["legs"][0]:.0f} and {J["legs"][1]:.0f}: {qt:.0f} kN per metre, {Mt:,.0f} kNm. Plate 25 mm, frames TU2 every 1.6 m ({FR_.h:.0f} deep, inside the 0.6 m of the wall) for {PD*1e3:.0f} kPa from either side: the hall may be empty while there is air in the corridor, or the other way round. The windows between the frames need glass for the same pressure.')
LW, HW_ = J['y1']-J['y0'], J['z1']-J['z0']; mw = .044*PD*1e3*min(LW, HW_)**2; nw = mw/3.8; check('Side wall SW3, hall empty', 'two plates 25, 3.8 m apart, across 72 m', nw*1e3/25/1e3, FH, 'MPa')
VW3 = .42*PD*1e3*min(LW, HW_); check('Side wall SW3, webs WB1', 'shear, plate 16 every 3.2 m both ways', VW3*3.2*1e3/(3800*16), FH/math.sqrt(3), 'MPa')
say(f'Side walls, floor and roof are {LW:.0f} x {HW_:.0f} m without a deck behind them that could help. If the hall loses its air they must hold {PD*1e3:.0f} kPa on their own: a double wall SW3 like SW2, two plates of 25 mm 3.8 m apart (x 38 to 42), ribs every 0.80 m, joined by webs WB1, plate 16, every 3.2 m upright and every 4.0 m level. The webs carry {VW3:,.0f} kN per metre at the edges. Bent both ways it takes {mw:,.0f} kNm per metre. The floor and the roof need the same depth; the model has no space marked for it.')
Zc = 2*(700*1300**3-620*1220**3)/7800; Ic = Zc*650; Lc = 2*J['hx']-2; PC = 48*E*Ic*(Lc*1e3/500)/(Lc*1e3)**3/1e3/G; PSEG = MR/24
hc = 4000; Ic4 = 2*(900*hc**3-820*(hc-80)**3)/12; sg4 = PSEG*G*1e3*(Lc*1e3)**3/(48*E*Ic4); check('Crane, girders 4.0 m deep', f'a segment of {PSEG:.0f} t, sag span/500', sg4, Lc*1e3/500, 'mm')
say(f'Crane: the girders of the model, 1.3 m deep over {Lc:.0f} m, sag span/500 under {PC:.0f} t already. A segment of the ring weighs {PSEG:.0f} t. To change one, the crane needs two girders 4.0 m deep, 900 wide, plate 40.')
FL = 2e-7*190e3**2/.5/1e3; BL = 2e-7*190e3*.5/2**2*1e3
say(f'Jump leads, if they are two side by side 0.5 m apart as in the model: they push each other apart with {FL:.1f} kN per metre and make {BL:.1f} mT at 2 m, limit for people 0.5 mT. We ask for one round lead with the current going back in its sleeve: almost no field outside, no push. Supports every 3 m.')
# ------------------------------------------------ 17 energy stores
head('17  Energy stores in the nacelle noses (S-142)')
MW, EW, ro, ri, hw = 300e3, 145e9, EN['R'], 2.6, 4.5; IW = MW*(ro*ro+ri*ri)/2; OM = math.sqrt(2*EW/IW); VR = OM*ro; SM = RHOC*OM**2*(ro**3-ri**3)/(3*(ro-ri))/1e6; SI = RHOC*OM**2/4*((3+.3)*ro**2+(1-.3)*ri**2)/1e6
check('Flywheel, ring of carbon fibre', 'mean pull round the ring, half of 3,500 MPa', SM, 1750., 'MPa')
say(f'Eight wheels a side, {MW/1e3:.0f} t and {EW/1e9:.0f} GJ each, a ring of carbon fibre from {ri} to {ro} m radius, {hw} m wide. For that energy it turns {OM*30/math.pi:,.0f} times a minute, {VR:,.0f} m/s at the rim. The mean pull round the ring is {SM:,.0f} MPa. Made in one piece it would be {SI:,.0f} MPa at the inner edge, over the limit: so the ring is wound of several rims pressed over each other.')
TQ = EW/60/OM/1e6; ga = .01; MG = IW*OM*ga/1e6; BR = (1.35*MW*G/2/1e3+1.35*MG*1e3/7.3); check('Bearing of a wheel', 'weight, and ship turning 0.01 rad/s', BR, 6000., 'kN')
say(f'When the store empties in 60 s each wheel brakes with {TQ:.1f} MNm on average, twice that at half speed. When the ship turns with 0.01 rad/s (0.6 degrees a second) the wheel answers with {MG:.1f} MNm across its axis. Two wheels that turn against each other sit on one frame, so both cancel inside the frame FW1. The magnetic bearings are assumed to hold 6,000 kN; for the maker.')
bw = 2*EN['bay']; dp = 9.8; AP = 4*bw*dp; v_ = math.sqrt(2*EW/MW); p_ = MW*v_/AP; ta = 1.2; ms = Q.RHO*ta; vk = p_/(ms+MW/AP); KE = .5*(ms+MW/AP)*vk**2/1e6; CP = FH*.10*ta; tm = p_/math.sqrt(2*Q.RHO*FH*1e6*.10)
check('Armour AP1, a wheel bursts', 'debris spread evenly, steel stretched 10 %', KE, CP, 'MJ/m²')
SPR = math.sqrt(CP/KE)
say(f'A wheel that bursts throws {MW/1e3:.0f} t at {v_:,.0f} m/s on average against {AP:.0f} m² of armour. If the fibre is crushed and stays with the plate, {1-KE/(EW/AP/1e6):.0%} of the energy turns into heat in the debris and {KE:.0f} MJ/m² stay as speed of the plate. Steel of {ta} m takes {CP:.0f} MJ/m² when it stretches 10 %. So it holds as long as no place gets more than {SPR:.1f} times the mean. That is a first estimate; it needs a test. The heat makes hot gas: the outboard panel must open to space at once.')
VOL = 1.2*(5*(EN['half']-EN['front'])*24+3*(EN['y1']-EN['y0'])*(EN['half']-EN['front'])+(EN['y1']-EN['y0'])*24); MA_ = VOL*7.85; MSIDE = MA_+8*MW/1e3
say(f'The armour of one side, 1.2 m of solid steel, is {VOL:,.0f} m³ and weighs {round(MA_, -2):,.0f} t: {MA_/(8*MW/1e3):.0f} times the wheels. With the wheels {round(MSIDE, -2):,.0f} t sit in each nacelle nose. {tm:.2f} m would be enough for debris that is spread evenly, {round(MA_*tm/ta, -2):,.0f} t, with nothing to spare. Smaller wheels do not save weight: at the same speed the armour gets thinner with the size of the wheel, but the bays get more in the same measure. Armour of tough fibre (1,000 MPa, 3 % stretch, assumed) would weigh about half of steel, if it stands the heat.')
LN = 270-125.; In = math.pi*25**3*.025; sn = 1.35*MSIDE*1e3*ACC*LN*25/In/1e6; sl = 1.35*MSIDE*1e3*G*LN*25/In/1e6; check('Nacelle as a beam', f'0.5 m/s² across, {LN:.0f} m ahead of the forward pylon', sn, FH, 'MPa')
say(f'The nose stands {LN:.0f} m ahead of the forward pylon. With 0.5 m/s² across the ship the shell of the nacelle (25 m radius, 25 mm) sees {sn:.0f} MPa. In flight the weight itself closes between each deck and its field plates, so it does not bend the nacelle. If the ship ever stood on its pylons under a real gravity of 1 g, it would be {sl:,.0f} MPa: far too much. The pylons themselves are not calculated.')
MYC = CHECKS[N0:]; bad = [c for c in CHECKS if c[2] > c[3]]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(LINES) if l.startswith('#16')); print('\n'.join(LINES[i:])); [print(f'{a:36s} {b:46s} {d:10.0f} {c:10.0f} {u:6s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in CHECKS]
