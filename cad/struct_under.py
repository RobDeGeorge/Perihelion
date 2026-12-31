"""Step 35, sheet S-160: hull and floor -24 under the vehicle hold and the cold store as one box; heads of the columns CC1.   run: python struct_under.py"""
import json, math, numpy as np, struct_big as B, struct_box as X, struct_calc as Q
from scipy.interpolate import RegularGridInterpolator
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, FD, PD
N0 = len(CHECKS); U = json.load(open('schedules/S_under.json')); ZF = -24.; DMIN = 1.5; WS = 8.
def panel(nm, key, t):
    u = U[key]; x, y = np.array(u['X']), np.array(u['Y']); d = np.array([[max(DMIN, ZF-v) if v is not None else DMIN for v in r] for r in u['Z']]); f = RegularGridInterpolator((x, y), d); m, h = (x[0]+x[-1])/2, (x[-1]-x[0])/2
    dep = lambda a, b: float(f((min(max(a+m, x[0]), x[-1]), min(max(b, y[0]), y[-1])))); r = X.grid(nm, h, y[0], y[-1], 0., [], 0., t, t, dep=dep); r.update(m=m, dep=dep, key=key, k=2 if key == 'vehicle' else 1); return r
BX = [panel('Under the vehicle hold', 'vehicle', 20.), panel('Under the cold store', 'cold', 20.)]; 
for q in BX:
    p = q['s'][20.]; cap = min(FH, 4*math.pi**2*E/12/.91*(20./400.)**2/1.1); check(f'{q["n"]}, floor 20 and hull 25', f'{p[3]:.1f} m deep there, x {p[4]+q["m"]:.0f}, y {p[5]:.0f}', p[0], cap, 'MPa')
    g = q['grid']; lim = min(FH/math.sqrt(3), 1e9); q['tw'] = {}
    for nm, sel in (('deep', [p for p in g if p[3] >= 6]), ('shallow', [p for p in g if p[3] < 6])):
        v = max(sel, key=lambda p: p[1]); vc = lambda t: min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(t/1000)**2/1.1); tw = next(t for t in (16., 20., 25., 30., 40., 50.) if v[1]*WS/t*1e3 <= .85*vc(t)); q['tw'][nm] = tw
        check(f'{q["n"]}, webs {tw:.0f}', f'{"6 m deep and more" if nm == "deep" else "less than 6 m deep"}, every {WS:.0f} m, x {v[4]+q["m"]:.0f}, y {v[5]:.0f}', v[1]*WS/tw*1e3, vc(tw), 'MPa')
    ed = [p[1]*p[3] for p in g if (p[6] == 1 and abs(abs(p[4])-q['hx']) < 1.6) or (p[6] == 2 and min(abs(p[5]-q['y0']), abs(p[5]-q['y1'])) < 1.6)]; q['R'] = max(ed); check(f'{q["n"]}, wall PB2 at its edges', f'plate 20, pulled with {q["R"]:.1f} MN/m', q['R']/20*1e3, FH, 'MPa')
    A = 2*q['hx']*(q['y1']-q['y0']); dm = float(np.mean([p[3] for p in g])); q['dm'] = dm; web = float(np.mean([p[3]*q['tw']['deep' if p[3] >= 6 else 'shallow'] for p in g])); q['W'] = q['k']*A*(20*1.35+2*web/WS*1.15)*7.85e-3
u = PD*.8*WS**2/10; I = 800*12**3/12+800*12*0  # frames of the hull between two webs: beam PF2 of S-158
pf2 = X.PFS[1][1]; check('Frames of the hull between webs', f'as beam PF2, every 0.8 m, over {WS:.0f} m', X.pf(WS)['s'], FH/1.1, 'MPa'); s_ = X.pf(WS)['s']; p = BX[0]['s'][20.]; check('Frame with the box', 'box along the frame, a half of the most, and its own bending', s_+p[0]*20/25/2, FH, 'MPa')
SAG = [q['w'] for q in X.BX]; GAP = 250.
SH = SAG[0]; check('Column CC1, if its head were fixed', f'the box above comes {SH:.0f} mm nearer, 16 m tall', SH/16000*E, FD, 'MPa (must slide)'); CHECKS.pop()
JW, MW = 3.0, .43*1.35; PAD = 1.35*(60.*9.81)/1e3
HG = 450*3*9.81*1.35/1e3; check('Hanger of fire mains, two rods M16 8.8', '450 kg/m, every 3.0 m', HG/2, 157*.9*800/1.25/1e3, 'kN'); check('Hanger, rods at 600 °C', '20 % of the strength is left', HG/2, .2*157*800/1e3, 'kN'); check('Hanger, cross piece UPN 120', '2.2 m long', HG*2.2/8*1e3/60.7, 235., 'MPa')
WT = sum(q['W'] for q in BX)
head('35  Hull and floor under the vehicle hold and the cold store (S-160)')
say('Under the floor of these two halls at -24 there is a space with nothing in it, 1.5 to 14 m high, down to the hull. The frames of the hull were made to rest on decks 4 m apart. Here no deck helps them over 63 by 86 m, and the cabin air pushes the hull outwards with 152 kPa every day, not only in an accident.')
say(f'So hull and floor work together: hull 25 mm as it is, floor {20} mm, and between them webs every {WS:.0f} m both ways, {BX[0]["tw"]["deep"]:.0f} mm, and {BX[0]["tw"]["shallow"]:.0f} mm (vehicle hold) and {BX[1]["tw"]["shallow"]:.0f} mm (cold store) where the box is less than 6 m deep. The depth follows the hull: {max(p[3] for p in BX[0]["grid"]):.0f} m in the middle, {DMIN} m at the outer edge. Over the hangar bays the skin over them at -36 is the lower plate.')
say(f'Calculated as S-158, with the true shape of the hull every 3 to 4 m, thinner plate on both sides. It moves by {BX[0]["w"]:.0f} and {BX[1]["w"]:.0f} mm.')
say(f'The edges pull with up to {max(q["R"] for q in BX):.1f} MN on a metre. The walls PB2 of S-158 run on down to the hull and tie it to the box over the hall; from there walls of garden and hold lead the pull up to the hull above. So hull below and hull above hold each other.')
say('The space shares its air with the hall over it: openings with 0.5 m² for every 100 m³, with a grating. If the hall loses its air, the hull there carries nothing and the floor neither. In the webs a hole of 0.8 x 1.2 m in each field, where the box is 6 m deep or more, lets people in to look at the welds.')
say(f'Columns CC1 of S-130: when a hall loses its air, the box above moves by up to {max(SAG):.0f} mm. A fixed column would be crushed or torn. So the head of each column slides in a sleeve, {GAP:.0f} mm up and down, with a guide on four sides. Decks 23 to 25 no longer need the columns: the box S-158 carries them and the field plates hold the weight. They stay where they are, as posts for lamps, hoses and guard rails.')
say(f'Hangers for the big fire mains, in all halls: cross piece UPN 120 on two rods M16 under every web, every 3.0 m, at most 450 kg/m; a brace both ways every 12 m and at every bend.')
say(f'Together about {round(WT, -2):,.0f} t, without the hull plate that is there.')
MYU = CHECKS[N0:]; bad = [c for c in MYU if c[2] > c[3]]
if __name__ == '__main__':
    for a, b, d, c, uu in MYU: print(f'{a:46s} {b:62s} {d:7.0f} {c:7.0f} {d/c*100:4.0f}%', '<<<' if d > c else '')
    print(round(WT), [(round(q['w']), round(q['R'], 1), q['tw'], round(q['dm'], 1)) for q in BX])
