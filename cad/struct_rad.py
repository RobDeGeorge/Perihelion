"""Step 38, sheet S-163: what carries the wide aft radiators and the belly panels.   run: python struct_rad.py"""
import math, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH
N0 = len(CHECKS); GF = 1.35; FS = 355/1.1; LB = 50.; YF = (-173., -123., -73.)           # S355; m between ring frames of the spine
PNL = {15.: 6.1, 44.: 4.8, 59.: 1.7}; RAIL = (700., 900., 16.); RAIL2 = (700., 900., 26.); _g = lambda q: 2*q[2]*(q[0]+q[1]-2*q[2])*7.85e-6*9.81*1.1          # kN a metre of rail at 1.1 g: panels of 18.6 kg/m2 (3D CAD set, 149a9fe); rail RR1 at x 59, RR2 at x 15 and 44, with their own weight
PR_ = {x: (p+_g(RAIL if x > 50 else RAIL2))*LB for x, p in PNL.items()}          # kN on a ring frame
XP, XS, XE = 15., 43., 60.; FOOT = (31., 19.); ZB_ = 34.1; HB, BB, TB = 1100., 1200., 35.; STR = (1000., 16.); PST = (1200., 12.); KY = .15; POST = (168.3, 8.); PF, PL = 4.7, 4.
def boxs(b, h, t): i = (b*h**3-(b-2*t)*(h-2*t)**3)/12; return i, i/(h/2), 2*t*(b+h-2*t)
def tube(d, t): i = math.pi/64*(d**4-(d-2*t)**4); return i, i/(d/2), math.pi*(d-t)*t
head('39  Wide aft radiators and belly panels (S-163)')
M43 = PR_[59.]*(59-XS)+PR_[44.]*(44-XS); M15 = -M43*28/(3*30+2*28); R43 = PR_[59.]+PR_[44.]+(M43-M15)/28; R15 = PR_[15.]-(M43-M15)/28; dz, dx = ZB_-FOOT[1], XS-FOOT[0]; NS = R43*math.hypot(dx, dz)/dz; HS = R43*dx/dz
Ib, Wb, Ab = boxs(BB, HB, TB); check('Beam RB2 at a ring frame, over the strut', f'box 1,200 x 1,100 x {TB:.0f}, free end {XE-XS:.0f} m', GF*M43*1e6/Wb+GF*HS*1e3/Ab, FS, 'MPa'); EI = E*Ib/1e9; SAG = ((M43*28/3+M15*28/6)*16+PR_[59.]*16**3/3)/EI*1e3; check('Beam RB2, free end', 'goes down at x 59 without the rise it is built with', SAG, (XE-XS)*1e3/75, 'mm')
Is, Ws, As = tube(*STR); L = math.hypot(dx, dz)*1e3; NK = math.pi**2*E*Is/L**2; HY = KY*sum(PR_.values()); check('Strut RS1, tube 1,000 x 16', f'{NS:,.0f} kN along it, {KY} g along the ship', GF*NS*1e3/As/(1-GF*NS*1e3/NK)+GF*HY/2*dz*1e6/Ws, FS, 'MPa')
Ir, Wr, Ar = boxs(*RAIL); w = PR_[59.]/LB; check('Rail RR1 at x 59, box 700 x 900 x 16', 'two spans of 50 m, one piece over the frame at -123', GF*w*LB**2/8*1e6/Wr, FS, 'MPa'); DR = w*(LB*1e3)**4/(185*E*Ir); d13 = DR*.72; I2, W2, A2 = boxs(*RAIL2); w2 = PR_[15.]/LB; D2 = w2*(LB*1e3)**4/(185*E*I2); check('Rails RR2 at x 15 and 44, 700 x 900 x 26', 'two spans of 50 m', GF*w2*LB**2/8*1e6/W2, FS, 'MPa'); check('Rail RR1 over the container at y -160', 'gap 150; put up with rise, a quarter of the sag is counted', (d13+SAG*.74)*.25, 150., 'mm')
Ip, Wp, Ap = tube(*POST); check('Post RP1 of the belly field, tube 168 x 8', f'{PF} kN, {PL:.0f} m long, {KY} g sideways', GF*PF*1e3/Ap+GF*PF*KY*PL*1e6/Wp, FS, 'MPa'); check('Hull plate 35 under a post', 'between two frames, pad 300 x 300 x 15', GF*PF*1e3*1600/8/(600*35**2/6), FH, 'MPa')
WN = (4*3*(XE-15)*Ab*7.85e-3+4*88*Ar*7.85e-3+8*88*A2*7.85e-3)/1e3*1.15; say('Both banks grow from x 45 to x 63. The beams on the three ring frames at y -173, -123 and -73 get longer, from x 45 to x 60, over and under. The strut that stands at x 43 today stays the last support, so the new end is free over 17 m: nothing stands beside the cargo blocks, and they come out sideways.')
say(f'Loads at 1.1 g on a ring frame, panels of 18.6 kg/m² with ammonia (3D CAD set) and the rails themselves: {PR_[15.]:.0f} kN from the rail at x 15, {PR_[44.]:.0f} from x 44, {PR_[59.]:.0f} from the new rail RR1 at x 59. The strut carries {R43:,.0f} kN, {NS:,.0f} along its axis, and stands on the ring frame at x 31, z 19. The post at x 15 has {R15:,.0f} kN left. The free end goes down by {SAG:.0f} mm, the new rail between two frames by {DR:.0f} mm more. Put the beams up with {SAG:.0f} mm of rise.')
say(f'The rail is one piece over the frame at y -123 and slides on the other two: over 88 m it grows by 70 mm when the sun comes round. A container frame at y -160 stands 150 mm under it. The weight would press the rail {d13+SAG*.74:.0f} mm down there, but rails and beams are built with just this rise, so in service they lie level. The rails at x 15 and 44 get 24 mm of plate, RR2, because the joint of a panel at x 31.5 hangs between them and has to carry bending.')
say('Belly panels stand on posts RP1, 7.75 m by 3.85 m apart, 0.5 m long and up to 4 m behind the step of the hull. Each post has a pad on the hull plate, welded all round, and a foot with a slot, so panel and hull may grow apart. No hole goes through the hull.')
say(f'New steel about {WN:.0f} t: the old beam from x 15 outwards is changed for the thicker one. Push along the ship is taken as {KY} g: main drive, docking and a sudden stop of the engines are all below it. Swinging of the free ends has not been counted.')
MYR = CHECKS[N0:]; bad = [c for c in MYR if c[2] > c[3]]
if __name__ == '__main__':
    for a, b, d, c, u in MYR: print(f'{a:44s} {b:58s} {d:7.1f} {c:7.1f} {u} {d/c*100:3.0f}%', '<<<' if d > c else '')
    print(M43, M15, R43, R15, NS, SAG, DR, WN)
