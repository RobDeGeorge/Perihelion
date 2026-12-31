"""Step 36, sheet S-161: anchors of the sodium pipes of the generators and their shaft in the wall EW1.   run: python struct_anch.py"""
import csv, math, struct_big as B, struct_calc as Q, struct_hw as W
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, FD, PD
N0 = len(CHECKS); AN = [dict(r, x=float(r['x']), y=float(r['y']), z=float(r['z']), f=[float(r[k]) for k in ('fx kN', 'fy kN', 'fz kN')]) for r in csv.DictReader(open('schedules/M_anchors.csv'))]
P = 57*1.5; KIND = {}
for r in AN:
    p = r['place']; KIND.setdefault('SA1' if p.startswith('frame') else 'SA2' if p.startswith('bracket') else 'SA3' if 'double' in p else 'SA4' if 'riser' in p else 'SA5', []).append(r)
def boxw(b, t): return (b**4-(b-2*t)**4)/6/b
SH = [(s*33., s*38.) for s in (1, -1)]; LS = 5.0; EW = next(q for q in W.OUT if q['m'] == 'EW1')
check('Beam SA4 across the shaft, box 250 x 250 x 12', 'two pipes, one side cold or cut, both ways at once', math.hypot(P*1.9, P*1.9)*1e6/boxw(250, 12), FD, 'MPa')
check('Bracket SA2, box 200 x 200 x 12', 'arm of 1.0 m from the side wall, two pipes', 2*P*1.*1e6/boxw(200, 12), FD, 'MPa')
check('Beam SA5, box 200 x 200 x 12', 'hull shoulder and pump housing, 2.0 m between frames, two pipes', 2*P*2./4*1e6/boxw(200, 12), FD, 'MPa')
check('Frame SA1 in the cell wall', 'channel 200 all round the hole, plate 20', P*.6/4*1e6/(.5*191e3), FD, 'MPa')
check('Weld of a shoe', '6 mm all round, 4 x 200', P*1e3/(4*200*6*.707), 220., 'MPa'); check('Bolts M20 8.8, four a shoe', 'pulled', P/4, 141., 'kN')
hr, tr, bf, tf, tp, sp = 300., 12., 150., 20., EW['t'], 600.; a = [(sp*tp, tp/2), (hr*tr, tp+hr/2), (bf*tf, tp+hr+tf/2)]; A = sum(q for q, _ in a); c = sum(q*y for q, y in a)/A; I = sp*tp**3/12+tr*hr**3/12+bf*tf**3/12+sum(q*(y-c)**2 for q, y in a)
s = PD*.6*LS**2/10*1e9/(I/max(c, tp+hr+tf-c)); g = EW['u']*FH; check('Ribs of the shaft, 300 x 12 + 150 x 20', f'across, every 0.6 m, {LS:.0f} m, air on one side', s, FH/1.1, 'MPa')
check('Rib and wall together', 'wall pressed as a whole, half of its most, and the rib', s+.5*g, FH, 'MPa'); check('Webs beside the shaft, 30', 'take the two webs left out', EW['v']*FH/math.sqrt(3)*EW['tw']*(LS+3)/2/3/30, FH/math.sqrt(3), 'MPa')
head('36  Anchors of the sodium pipes and their shaft (S-161)')
say(f'The four sodium loops of the generators have {len(AN)} anchors (list of set M, M_anchors.csv). Between two anchors a bellows takes the growth of the hot pipe, 452 to 672 K. It pushes with 57 kN; with the factor {P:.0f} kN. At most anchors the pushes from both sides cancel while all is warm; if one side is cold or cut, the full push stays, along the pipe, either way. Every anchor is made for that.')
say(f'All {len(KIND["SA4"])} anchors of the risers stand at x 35 or 36 and y -385.2 or -386.0, between engine halls and heat exchangers. The wall EW1 of S-157 fills this space, with a web at x 36, right in the pipes. So the webs at x 36 are left out. From x 33 to 38, on both sides of the ship, a shaft 5.0 m wide runs up through the wall, z -28 to 28, with webs of 30 mm on its sides and ribs across it.')
say('This is the closed steel shaft that sodium needs: tight, with argon, a tray and a leak sensor at its foot, no other pipe in it (set M). Above and below the wall it goes on as a shaft of 10 mm plate.')
say('Between pipe and steel: shoes of 1.4404 with ceramic pads of 30 mm, so that beams stay under 150 °C. Pads carry pressure only; four bolts M20 with ceramic sleeves hold them.')
MYA = CHECKS[N0:]; bad = [q for q in MYA if q[2] > q[3]]
if __name__ == '__main__':
    for a_, b, d, c_, u in MYA: print(f'{a_:46s} {b:60s} {d:6.0f} {c_:6.0f} {d/c_*100:4.0f}%', '<<<' if d > c_ else '')
    print({k: len(v) for k, v in KIND.items()}, sum(map(len, KIND.values())))
