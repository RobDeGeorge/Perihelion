"""Floor and roof of the jump drive hall (S-146), for the ring with its second coil. Same rules as struct_big.py.   run: python struct_jfloor.py"""
import math, numpy as np, struct_jump as W, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS
from struct_calc import E, FH, PD
N0 = len(CHECKS); J = W.J; LA, LB = 2*J['hx'], J['y1']-J['y0']; NU = .3; YR = J['y']
F_SAD, XS, FX, FY, RAIL = 120.2, 17.84, 14., 8.4, 5.3          # MN a saddle at 1.10 g with 1.35, its middle, foot across and along (3D CAD set, 8245f5c); MN on a rail
DEP, TF, TR, TW, TWF, DB_, TRB = 3.8, 40., 25., 16., 25., 2.9, 40.      # m between the plates, mm floor, roof, webs, webs under the feet, depth of the roof toward the bow, its plates there
RX = (0, 9, -9, 18, -18, 27, -27, 33, -33); YB = -212.
def plate(loads, X, Y, uni=0., n_=61):
    """plate on four hinged sides (Navier), 76 across and 72 along the ship: moments and shear per metre in MN. loads [(MN, x, y, lx, ly)], x and y from the corner"""
    Mx = My = Qx = Qy = 0
    for m in range(1, n_):
        for n in range(1, n_):
            q = 16*uni/(math.pi**2*m*n) if m % 2 and n % 2 else 0
            for F, x, y, lx, ly in loads: q += 16*F/lx/ly/(math.pi**2*m*n)*math.sin(m*math.pi*x/LA)*math.sin(n*math.pi*y/LB)*math.sin(m*math.pi*lx/2/LA)*math.sin(n*math.pi*ly/2/LB)
            a, b = m*math.pi/LA, n*math.pi/LB; k = q/(a*a+b*b); w = k/(a*a+b*b); s = np.sin(a*X)*np.sin(b*Y); Mx = Mx+w*(a*a+NU*b*b)*s; My = My+w*(b*b+NU*a*a)*s; Qx = Qx+k*a*np.cos(a*X)*np.sin(b*Y); Qy = Qy+k*b*np.sin(a*X)*np.cos(b*Y)
    return Mx, My, np.hypot(Qx, Qy)
X, Y = np.meshgrid(np.linspace(0, LA, 77), np.linspace(0, LB, 73)); yf = YR-J['y0']; FEET = [(F_SAD, LA/2+k*XS, yf, FX, FY) for k in (1, -1)]; UP_ = 2*F_SAD/LA/LB
def vm(Mx, My, d, t): a, b = Mx/d/t*1e3, My/d/t*1e3; return float(np.sqrt(a*a-a*b+b*b).max())
C1, C2, C3 = plate(FEET, X, Y, PD-UP_), plate(FEET, X, Y, -PD-UP_), plate([(RAIL, LA/2, yf, .6, 3.)], X, Y, 0.); CP = plate([], X, Y, PD)
head('21  Floor and roof of the jump drive hall (S-146)')
say(f'The drive with its second coil stands on two saddles, {F_SAD:.0f} MN each at 1.10 g with 1.35. The field plates in the floor pull the weight down and are pulled up by the same force, so nothing goes below the hall: the floor spreads the load from two feet to all of its plates, {UP_*1e3:.0f} kPa upwards. On top comes {PD*1e3:.0f} kPa of air pressure, from the hall or from below. The floor is {LA:.0f} x {LB:.0f} m, held at its four walls.')
say(f'Floor FL3: two plates {TF:.0f} mm, {DEP} m apart, with webs of {TW:.0f} mm every 3.0 m across and every 4.0 m along the ship, {TWF:.0f} mm under the feet and one bay round them. Worst with air in the hall: {C1[0].max():.0f} and {C1[1].max():.0f} MNm per metre. Hinged edges are assumed; the walls hold them in part, which is on the safe side in the middle.')
check('Floor FL3, plates', 'air in the hall and both feet, both ways', vm(*C1[:2], DEP, TF), FH, 'MPa'); check('Floor FL3, plates', 'hall empty, air below, both feet', vm(*C2[:2], DEP, TF), FH, 'MPa')
SW = 3.0; sh = lambda q, t, s=SW, d=DEP: q*s/(d*t)*1e3; check('Floor FL3, webs', f'shear, plate {TW:.0f}', sh(C1[2].max(), TW), FH/math.sqrt(3), 'MPa')
LW_ = math.ceil(FX/3.)*FY+math.ceil(FY/4.)*FX; check('Webs under a saddle', f'pressed, {LW_:.0f} m of plate {TWF:.0f}, 1.4 for uneven', 1.4*F_SAD/(LW_*TWF)*1e3, FH, 'MPa')
sq = 4*math.pi**2*E/(12*(1-NU**2))*(TWF/800)**2; check('Webs under a saddle', 'buckling, ribs every 0.80 m', 1.4*F_SAD/(LW_*TWF)*1e3, min(sq, FH), 'MPa')
CR = [CP[0]+C3[0], CP[1]+C3[1]]; fr = Y > (YB-J['y0']); check('Roof RF3, plates', f'plates {TR:.0f}, {DEP} m apart, with a rail pressing up', vm(CR[0]*~fr, CR[1]*~fr, DEP, TR), FH, 'MPa'); check('Roof RF3, toward the bow', f'plates {TRB:.0f}, {DB_} m apart', vm(CR[0]*fr, CR[1]*fr, DB_, TRB), FH, 'MPa'); check('Roof RF3, webs', f'shear, plate {TW:.0f}, {DB_} m deep', sh(CP[2].max(), TW, d=DB_), FH/math.sqrt(3), 'MPa')
say(f'Roof RF3: two plates {TR:.0f} mm, {DEP} m apart. The hull over the hall is at +50 at the ring, but only at +43.0 to +43.6 from y -205 to the bow wall. From y {YB:.0f} on the roof is therefore {DB_} m deep with plates of {TRB:.0f} mm. Under the floor the hull is at -42.4 or lower, so {DEP} m have room everywhere.')
Mr = RAIL*4/4; h, b1, b2, tf, tw = 900., 400., 600., 50., 40.; AF, hw = (b1+b2)*tf, h-2*tf; e_ = (b1*tf*(h-tf/2)+b2*tf*tf/2+tw*hw*h/2)/(AF+tw*hw); I_ = b1*tf*(h-tf/2-e_)**2+b2*tf*(e_-tf/2)**2+tw*hw**3/12+tw*hw*(h/2-e_)**2; check('Rail beam JR1', f'{RAIL} MN in the middle of 4.0 m', Mr*1e9*max(e_, h-e_)/I_, FH, 'MPa'); check('Rail beam JR1', 'shear in its web', RAIL*1e6/((h-2*tf)*tw), FH/math.sqrt(3), 'MPa'); check('Web over a rail', f'shear, plate {TW:.0f}, 3.8 m', RAIL*1e6/(DEP*1e3*TW), FH/math.sqrt(3), 'MPa')
say(f'Nine rail beams JR1 lie under the ceiling from y -254 to -198, for changing segments of the coils: 361 t and a carriage, {RAIL} MN on one rail. Over each stands a web along the ship. Half of the rail lies inside the roof: the lower plate has a slot of 0.45 m, closed again by a plate between the two webs of the rail, 40 mm, welded through, so that the pull across the ship passes. When air presses the roof up, the weight of a segment only helps. A segment comes down flat, 9.4 x 3.9 x 4.2 m, with its middle at y -203.25 and x 13.5, -13.5 or 22.5: 0.56 m free toward the stern, 0.81 m toward the bow (A-298). There the roof is {DB_} m deep.')
q_ = 361*9.81*1.1/9.4/3.9; check('Floor FL3 under a segment', f'{q_:.0f} kPa on 9.4 x 3.9 m, shear in 3 webs', q_*9.4*3.9*1e3/2/(3*DEP*1e3*TW), FH/math.sqrt(3), 'MPa'); check('Roof RF3 over a rail near the bow', f'shear in one web, plate {TW:.0f}, {DB_} m', RAIL*1e6/(DB_*1e3*TW), FH/math.sqrt(3), 'MPa')
AS_ = 11.; check('Holding the saddles along the ship', f'{AS_:.0f} MN, welds round both feet, 2 x 12 mm', AS_/2*1e6/(2*(FX+FY)*1e3*2*12*.7), FH/math.sqrt(3), 'MPa')
WF_ = (2*TF+TW*DEP*(1/3.+1/4.))*7.85*LA*LB/1e3*1.; WF_ = (2*TF*7.85/1e3+TW*7.85/1e3*DEP*(1/3.+1/4.))*LA*LB*1.15; WR_ = (2*TR*7.85/1e3+TW*7.85/1e3*DEP*(1/3.+1/4.))*LA*LB*1.2
say(f'With ribs about {round(WF_, -2):,.0f} t of steel for the floor and {round(WR_, -2):,.0f} t for the roof. Not checked: the corners, where the walls meet, shocks from docking or a jump, and the cut-outs for pipes.')
MYF = CHECKS[N0:]; bad = [c for c in MYF if c[2] > c[3]]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(B.LINES) if l.startswith('#21')); print('\n'.join(B.LINES[i:])); [print(f'{a:36s} {b:62s} {d:8.0f} {c:8.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYF]
