"""Step 34, sheet S-159: core of the spine between its two rows of cargo bays, end walls of the spine bays and of the sensor bays.   run: python struct_spw.py"""
import math, numpy as np, struct_big as B, struct_floor as C, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); H = B._H; s, n = H.SPINE, H.SENSOR; X = s['x0']; D = 2*X; HT = s['z1']-s['z0']; L = s['y1']-s['y0']
SP, WI = 3., 3.8; TP, TW = 12., 14.; q = PD
Mm = q*HT**2/8; M4 = q*(12.**2-4.**2)/2; loc = q*.6**2/12/(TP*TP/6)*1e6; cap = lambda t: min(FH, 4*math.pi**2*E/12/.91*(t/600)**2/1.1)
gl = M4/D/TP*1e3; check('Core plates 12, ribs every 0.6 m', 'one row of bays empty, box and plate', math.hypot(gl, loc/1e0 if loc < 1e3 else loc/1e3), FH, 'MPa'); check('Core plates 12', 'pressed, against buckling', gl, cap(TP), 'MPa')
check(f'Core webs {TW:.0f}, every {SP:.0f} m', 'shear at roof and floor, stiffener every 1.0 m', q*12*WI/(D*TW)*1e3, min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(TW/1000)**2/1.1), 'MPa')
UB, UH, UT = 300., 450., 50.; WU = (UB*UH**3-(UB-2*UT)*(UH-2*UT)**3)/6/UH; AU = UB*UH-(UB-2*UT)*(UH-2*UT); V4 = q*4*WI; MU = V4/2*2+q*WI*16/12
check('Uprights UP1 beside the corridor', f'frame round the corridor, {V4:.1f} MN across, {MU:.1f} MNm', MU/WU*1e9+M4/D*WI/(AU+TP*SP*1e3)*1e6, FH, 'MPa'); check('Uprights UP1, corridor empty', 'air of a bay on 4 m', q*WI*16/8/WU*1e9, FH, 'MPa')
RZ, RH_, PH = 12., 2.7, 16.; VR = q*SP*(HT/2-RH_); check('Core, plate over a pair of refuges', f'two cut webs bring {VR:.1f} MN each, 9 m free, flange 0.8 m', VR*SP/D/(.8*TP/1e3), FH, 'MPa'); check(f'Core, plate {PH:.0f} over a pair of refuges', 'shear, stiffener every 1.0 m', VR/(D*PH)*1e3, min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(PH/1000)**2/1.1), 'MPa')
check(f'Core webs beside a pair of refuges, {2*TW:.0f}', 'carry two cut webs too, foot of the core', 2*q*12*WI/(D*2*TW)*1e3, min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(TW/500)**2/1.1), 'MPa')
def end(m, nm, LA, LB, d, k):
    r = C.plate(LA, LB, [], q, 41, 41); M = float(np.sqrt(r[0]**2-r[0]*r[1]+r[1]**2).max()); V = float(r[2].max())
    for t in (12., 14., 16., 20., 25.):
        u = math.hypot(M/d/t*1e3, q*.36/12/(t*t/6)*1e6)
        if max(M/d/t*1e3/cap(t), u/FH) <= .8: break
    for tw in (10., 12., 14., 16., 20.):
        v = V*SP/(d*tw)*1e3; vc = min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(tw/1000)**2/1.1)
        if v/vc <= .8: break
    check(f'{m} {nm}', f'{LA:.0f} x {LB:.0f} m, {d:.1f} deep, plates {t:.0f}, webs {tw:.0f}', max(M/d/t*1e3/cap(t), u/FH, v/vc)*100, 100., '%'); return dict(m=m, n=nm, LA=LA, LB=LB, d=d, t=t, tw=tw, k=k, W=k*LA*LB*(2*t+tw*d*2/SP)*7.85e-3*1.2)
EN = [end('SW1', 'End walls of the spine bays', s['x1']-s['x0'], HT, 1.2, 4), end('NW1', 'Stern walls of the sensor bays', n['xo'][0]-n['xi'][0], n['z1'][0]-n['z0'], 2.4, 2)]
WC = (2*L*HT*TP*1.35+L/SP*D*(HT-4)*TW*1.15)*7.85e-3+2*(L/SP+1)*4*AU*7.85e-6; WT = WC+sum(e['W'] for e in EN)
head('34  Core of the spine and end walls (S-159)')
say('The two rows of cargo bays in the spine are 24 m high and 298 m long, with 5.4 m between them. The main corridor runs through this space on deck 23; above and below it is empty. If one row loses its air, the other pushes the wall between them over with 152 kPa.')
say(f'So the two inner walls work together: plates of {TP:.0f} mm on both sides, 5.4 m apart, with a web of {TW:.0f} mm across every 3.0 m, above and below the corridor. No upright shows in the bays.')
say(f'The corridor cuts the webs. There, uprights UP1 take over, box 450 x 300 x {UT:.0f}, in line with the webs. They stand inside the corridor walls, between x 2.25 and 2.70, where 0.5 m is free. At the six pairs of windows they stand 3.8 m apart, so that the window of 3.2 m keeps its size. Doors D-23-207 to 218 lie between two uprights.')
say(f'Four pairs of refuges stand in the core on its floor, -12, back to back: x 0.40 to 2.70 on each side, 6.20 m long, y -135 to -129, -35 to -29, 15 to 21 and 115 to 121. Each pair cuts two webs from the floor up to {RH_} m, at the foot, where the webs carry most. So a level plate of {PH:.0f} mm, from core plate to core plate and 9 m long, lies over each pair and leads the force of the two webs to the next whole webs; those are {2*TW:.0f} mm thick up to the corridor. In the core plates only the doors are cut, 1.10 m.')
say('Roof and floor SR1 run through the core from bay to bay and hold the walls at top and bottom. The outer walls of the bays need no steel of their own: the hull stands 2.6 m behind them and holds the air always. The space between belongs to the bay: openings let the air out with it, at least 0.5 m² for every 100 m³.')
say('The same for the sensor bays: hull behind both side walls and the bow end. Only the stern wall has rooms behind it; it is a wall like those of S-157.')
say(f'Doors on this line stand between webs. Together about {round(WT, -2):,.0f} t.')
MYP = CHECKS[N0:]; bad = [c for c in MYP if c[2] > c[3]]
if __name__ == '__main__':
    for a, b, d, c, u in MYP: print(f'{a:46s} {b:62s} {d:7.0f} {c:7.0f} {d/c*100:4.0f}%', '<<<' if d > c else '')
    print(round(loc), round(WT), [(e['m'], round(e['W']), e['t'], e['tw']) for e in EN])
