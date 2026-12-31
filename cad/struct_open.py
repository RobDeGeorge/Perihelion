"""Step 37, sheet S-162: openings in the hull for the escape pods, and the way of the cistern's relief to space.   run: python struct_open.py"""
import math, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); D = 2.84; PX = (-7.7, -4.7, 4.7, 7.7); H = 4.0; ROOMS = 22; DP = .50; TM_ = 40.; TI = 50.; EB = (500., 300., 25.); POD = 6.; PUSH = 3.; JH = 700.; TC = 30.
head('37  Openings for the escape pods (S-162)')
gap = 3.-D; wm = 3.; M = PD*wm*H*H/8; Z = 2*TM_*(DP*1e3)**2/6; check('Post UM between two pods, 2 plates 40 x 500', f'{H:.0f} m from deck to deck, {wm:.1f} m of hull', M*1e9/Z, FH, 'MPa')
b, h, t = EB[1], EB[0], EB[2]; Zb = (b*h**3-(b-2*t)*(h-2*t)**3)/6/h; w = 1.5+1.42+.35; check('Post UE beside a pair, box 500 x 300 x 25', f'{H:.0f} m, {w:.2f} m of hull', PD*w*H*H/8*1e9/Zb, FH, 'MPa')
F = PD*math.pi*D*D/4*1e3; check('Collar of a pod, 30 x 500', f'lid shut, air on it: {F:.0f} kN into the ring', F*1e3/(math.pi*D*1e3*TC)*2, FH/math.sqrt(3), 'MPa')
SG = 63.; Kt = 3.; check('Insert plate 50 at the edge of an opening', f'{SG:.0f} MPa in the hull, 25 mm, 3 times that beside a hole, one drive fails', SG*25/TI*Kt*1.35, FH, 'MPa')
P = POD*PUSH*9.81*1.5; check('Rails of a pod on UM and UE', f'pod of {POD:.0f} t leaves with {PUSH:.0f} g (assumed)', P/4*H/4*1e6/Z, FH, 'MPa')
W1 = (4*math.pi*D*(DP*TC+.75*(TI-25))*7.85/1e0/1e3*1. + 2*2*TM_*DP*H*7.85/1e3 + 4*(2*(b+h)*t/1e6)*H*7.85); WT = W1*ROOMS
say(f'Each of the {ROOMS} pod rooms has four pods, 2.30 m wide, in round openings of {D} m, axes at {", ".join(f"{q:+.1f}" for q in PX)} m from the middle of the room, 1.3 m over the floor. The openings of a pair stand {gap*1e3:.0f} mm apart. No frame of the hull fits there, and the frames every 1.60 m are cut.')
say(f'So the opening gets its own frame: an insert plate of {TI:.0f} mm flush outside, a collar {TC:.0f} x 500 round each opening, post UM of two plates 40 x 500 between the pods of a pair, one weldment with the two collars, box posts UE on both sides. Posts go from deck to deck; the two decks take their push. Beside the window of the room the post stands 1.65 m from the axis of the pod, elsewhere 1.72 m. Steel per room {W1:.0f} t, in all {WT:,.0f} t.')
say('A lid in the collar holds the air of the room; the pod itself is outside of it and may be missing. The lid opens inwards, so air holds it shut. Fore and aft the room walls are tight.')
say('Before a pod leaves, its outer cap must be off. The cap carries no load of the ship. Force and way of launching are the maker\'s: the 3 g are assumed.')
head('38  Relief of the cistern to space')
RP = [(s*47., y) for y in (-376., -312.) for s in (1, -1)]; tw = 20.; check('Relief pipe 1,100 x 20', 'air of the holds outside, empty inside', .152*1100/2/tw, FH/1.5, 'MPa')
pc = 2.6*E*(tw/1120.)**2.5/(1.5)/2.; check('Relief pipe, pushed in from outside', 'rings every 1.5 m', .152, pc, 'MPa'); check('Jet of the relief', '4 pipes at 130 kPa, straight down', 4*.95*.13*1.27, 5., 'MN')
say(f'Molten lead heats the air of the shut cistern (M-260). Four pipes with 1.1 m clear, of which three are enough, lead it to space, at {", ".join(f"({x:+.0f}, {y:.0f})" for x, y in RP)}: mouth 4.0 m over the floor of the cistern under a hood, so that lead does not get in, then down through floor and hull, z -44 to about -57. A disc bursts at 130 kPa, a second one behind it at the hull; between them a pressure sensor. At the hull a thin flush cover of 1.3 m that flies off on a line. The four jets push the ship upwards with 0.6 MN: nothing for a ship of this mass. Decided by the Captain on 31 December. The places are clear of dishes, hangar, locks and pods, all of which lie elsewhere: the nearest pod rooms aft are on decks 3 and 6, over the reactor.')
say('Four ducts of the reactor hall (RHV, M-252) cross the cistern too: slanted from x 31 to 42 under its roof, then straight down at (±42, -375) and (±42, -312). The floor of the cistern gets four holes of 1.70 m there, each with a ring 300 x 40 and a rim of 0.5 m against lead. Shutters lie 3.7 m beside the three empty reserve tanks under the belly.')
say('What else feels the 130 kPa (absolute) in the cistern: floor FL7, 29 kPa upwards while the hall has its air, made for 152 with factor; the flaps under the cooling shafts, which open towards the cistern, so this pressure shuts them, each leaf 14 kN; doors of the cistern, 29 kPa, they open inwards; drains and pipes need a valve at the wall that shuts by itself (set F).')
LF = 1.7*.85/2; check('Leaf of a shaft flap, 25 mm', '130 kPa from below, shaft without air', .13*1.5*850**2/(2*25**2), FH/1.1, 'MPa')
MYO = CHECKS[N0:]; bad = [q for q in MYO if q[2] > q[3]]
if __name__ == '__main__':
    for a_, b_, d, c_, u in MYO: print(f'{a_:46s} {b_:66s} {d:7.2f} {c_:7.1f} {d/c_*100:4.0f}%', '<<<' if d > c_ else '')
    print(W1, WT)
