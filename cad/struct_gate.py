"""Step 43: shutters of the two hangar mouths, first sizes only (Captain, 31 December). 54 m clear between fixed wall pieces of 3.5 m, 18 panels of 3.0 m, 0.9 m deep, 18.3 m high. Each panel spans from sill to head rail and holds the cabin air alone."""
import math
from struct_big import head, say, check, CHECKS, LINES
N0 = len(CHECKS); FH, E = 627., 210e3; DAY = .8*FH          # shut with space outside is the everyday state
P, Hh, Wp, Dp, T, N, FIX, CLEAR, MOUTH = 101.3, 18.3, 3.0, .9, .014, 18, 3.5, 54., 61.
TW, NW, SB_, V = .012, 4, .30, .30          # webs mm and count in one panel, stiffeners apart m, speed of travel m/s
w = P*Wp; M = w*Hh**2/8; d = Dp-T; Z = Wp*T*d; I = Wp*T*d*d/2; sig = M/Z/1e3; sag = 5*w*1e3*Hh**4/(384*E*1e6*I); R = w*Hh/2; tau = R/(NW*d*TW)/1e3
kg = (2*Wp*Hh*T+NW*d*Hh*TW+2*Wp*Hh*.006*.12/SB_*2)*7850*1.15; local = P/1e3*(SB_*1e3)**2/(2*(T*1e3)**2); line = R/Wp; FRAME = line*.8
t_close = (10*Wp)/V; park = 10*kg*9.81/1e3/(10*Dp*Wp)
head('Shutters of the hangar mouths, first sizes')
say(f'Mouth {MOUTH:.0f} x {Hh} m. Fixed pressure wall {FIX} m at each end, {CLEAR:.0f} m clear, {N} panels {Wp} m wide and {Dp} m deep: two plates {T*1e3:.0f} mm with {NW} webs {TW*1e3:.0f} mm and stiffeners every {SB_} m. A panel carries {w:.0f} kN/m from sill to head rail: moment {M:,.0f} kNm, {sig:.0f} MPa, sag {sag*1e3:.0f} mm. It weighs {kg/1e3:.0f} t, all of a mouth {N*kg/1e3:.0f} t.')
check('Hangar shutter panel', 'bending, cabin air on one side', sig, DAY, 'MPa'); check('Hangar shutter panel', 'shear in the webs at sill and rail', tau, .58*DAY, 'MPa'); check('Hangar shutter panel', 'plate between stiffeners', local, DAY, 'MPa'); check('Hangar shutter panel', 'sag against 1/120 of the height', sag*1e3, Hh*1e3/120, 'mm')
check('Fixed wall piece at a mouth', 'bending, built like a panel, 3.5 m wide', sig, DAY, 'MPa')
TD, FDK, FAC, TIE = 10., 355., 1.5, 60.8          # deck plate mm, S355 with the load factor of step 4, MPa of its own storey there
pull = FAC*line/TD
say(f'Head rail and sill take {line:.0f} kN on every metre while the bay is shut. This load does not go into the hull frames: a frame F1 is a rib of the skin and cannot carry {FRAME:.0f} kN at its end. Rail and sill are welded along the edge of the roof plate and of the floor plate of the bay, in the line of the plate. The plates carry the load as pull across the bay to the inner wall, where the same air pushes the other way. With the factor {FAC} of step 4: {pull:.0f} MPa in {TD:.0f} mm plate, and {TIE} MPa that the plate already holds for its own storey.')
check('Roof and floor plate of a hangar bay', 'pull from rail or sill, with its own storey, 10 mm', pull+TIE, FDK, 'MPa')
say(f'So no opening may cut these two plates within the bay without a frame round it, and the plates run unbroken from the mouth to the inner wall. The panels run {V} m/s, the longest way is {10*Wp:.0f} m: shut in {t_close:.0f} s after the release. Ten parked panels stand with {park:.0f} kPa on the floor under weight.')
# ---- openings in the two plates today, and the inner walls (Captain, 31 December 21:02)
ISL, BAND, LEN = 8., 2*4.6, 62.          # half width of the island between the bays m, length along the ship that stairs and risers cut out of the island plates m, length of a bay m
pull_i = FAC*line/TD*LEN/(LEN-BAND)
say(f'Openings today. Floor plates of both bays (z -60): none, no route of any set and no shaft goes through. Roof plates of the bays (z -42): four pipes of set P on each side (TO-38, OV-38, TH-38, HV-38, at x 8.5 to 9.2, y 188 to 193.5): each gets a sleeve with a collar 12 mm, no frame, since each is under 150 mm. No lift, hatch or pit stands in a bay. In the island between the bays (x -8 to 8) stairs A and D and the risers cut two bands, y 195.2 to 199.8 and y 235.0 to 239.6, {BAND:.1f} m of {LEN:.0f} m: they stay where they are, each band gets a frame of flat 300 x 30 round it, and the plate beside carries {pull_i+TIE:.0f} MPa.')
check('Floor and roof plate through the island', 'pull with one bay open, beside stairs and risers', pull_i+TIE, FDK, 'MPa')
Hw = 18.; Mw = P*Hw**2/8; sw = Mw/(T*d)/1e3; GW, GH = 10., 6.; Mp = P*(GW/2+1.)*Hw**2/8; TF = .080; Zp = .9*TF*(.9-TF)+.02*(.9-2*TF)**2/3; sp = Mp/Zp/1e3
say(f'Inner walls. With one bay open, the air of the island and of the other bay pushes on the wall between island and open bay, so this wall pulls on the plates against the shutter of the shut bay: the plates must run unbroken through the island too. The decks 36 and 35 inside the island cannot hold this wall, since nothing takes their pull at the other side. So each of the two inner walls is built like the shutter panels, two plates {T*1e3:.0f} mm, {Dp} m deep, from floor to roof: {Mw:,.0f} kNm on a metre, {sw:.0f} MPa. Today they are light walls: the island loses {Dp} m on each side or the bays do (set A). The gate of the passage ({GW:.0f} x {GH:.0f} m) holds the pressure itself; beside it stands a post on each side, box 900 x 900 with flanges {TF*1e3:.0f} mm, that takes the wall over half the gate: {Mp:,.0f} kNm, {sp:.0f} MPa.')
check('Inner wall of a hangar bay', 'bending floor to roof, other bay open', sw, DAY, 'MPa'); check('Post beside the passage gate', 'bending floor to roof, box 900 x 900 x 80', sp, DAY, 'MPa')
GATE = dict(sig=sig, sag=sag, R=R, line=line, frame=FRAME, kg=kg, t=t_close, park=park, M=M); MY = CHECKS[N0:]; bad = [c for c in MY if c[2] > c[3]]
if __name__ == '__main__': [print(c[0], '|', c[1], f'{c[2]/c[3]:.0%}') for c in MY]; print(GATE)
