"""Step 30, sheet S-155: roofs and floors of the big halls that had none yet. Two plates with webs, sized by the pressure of cabin air on one side.   run: python struct_roof.py"""
import math, numpy as np, struct_big as B, struct_floor as C, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); H = B._H; g, h, f, e, x, p, o, l, s, n = H.GARDEN, H.HOLD, H.FAB, H.ENGINE, H.HEAT, H.PROP, H.OXY, H.PLANT, H.SPINE, H.SENSOR
#       mark, name, x0, x1, y0, y1, face of the hall z, +1 roof or -1 floor, depth m, how many
PARTS = [('GR1', 'Garden, roof', -g['hx'], g['hx'], g['y0'], g['y1'], g['z1'], 1, 3.5, 1),
         ('HR1', 'Main cargo hold, roof', -h['hx'], h['hx'], h['y0'], h['y1'], h['z1'], 1, 4.5, 1),
         ('AR2', 'Fabrication hall, roof', -f['hx'], f['hx'], f['y0'], f['y1'], f['z1'], 1, 2.4, 1),
         ('ER1', 'Engine halls, roof = floor of the upper plant', e['x0'], e['x1'], e['y0'], e['y1'], e['z1'], 1, 4.0, 2), ('EF1', 'Engine halls, floor = roof of the lower plant', e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], -1, 4.0, 2),
         ('XR1', 'Heat exchanger halls, fore, roof', x['x0'], x['x1'], *x['fore'], x['z1'], 1, 2.4, 2), ('XF1', 'Heat exchanger halls, fore, floor', x['x0'], x['x1'], *x['fore'], x['z0'], -1, 2.4, 2),
         ('XR2', 'Heat exchanger halls, aft, roof', x['x0'], x['x1'], *x['aft'], x['z1'], 1, 2.0, 2), ('XF2', 'Heat exchanger halls, aft, floor', x['x0'], x['x1'], *x['aft'], x['z0'], -1, 2.0, 2),
         ('PR1', 'Hydrogen halls, roof', p['x0'], 80.5, p['outer'][1][1], p['outer'][-1][1], p['top'], 1, 2.4, 2), ('OR1', 'Upper oxygen room, roof', -o['hx'], o['hx'], o['y0'], o['y1'], o['up'][1], 1, 1.8, 1), ('OR2', 'Lower oxygen room, roof', -o['hx'], o['hx'], o['y0'], o['y1'], o['low'][1], 1, 1.8, 1),
         ('LR1', 'Upper engine plant, roof', -l['hx'], l['hx'], l['y0'], l['y1'], l['up'][1], 1, 2.4, 1),
         ('SR1', 'Spine cargo bays, roof and floor', s['x0'], s['x1'], s['y0'], s['y1'], s['z1'], 1, 1.2, 4), ('NR1', 'Sensor bays, roof and floor', n['xi'][0], n['xo'][0], n['y0'], n['y1'], n['z1'][0], 1, 1.2, 4)]
SP, RIB = 3., 600.; OUT = []; XLD = {}      # XLD: lead exchangers and pump columns (3D CAD set, 31 December), t and places of one side
LX = dict(XF1=[(5.798, x, y, .9) for x in (47.6, 54.4, 65.6, 72.4) for y in (-328.2, -321.4)]+[(18.881, 47., -341., 3.1)], XF2=[(5.443, x, y, .9) for x in (51.6, 55.4, 67.6, 71.4) for y in (-364.1, -358.3)]+[(17.965, 47., -360., 3.1)])      # MN at 1.1 g, place, side of the foot: lead_exchangers_feet.csv, 3D CAD set 9890c8c
def lead(m, x0, x1, y0, y1, d, t, tw):
    P = [(1.35*w, x-x0, y-y0, max(l, d)) for w, x, y, l in LX[m]]; W = sum(q[0] for q in P); s = v = 0.
    for field in (1, 0):
        for q in (0., PD, -PD): a, b, c = C.plate(x1-x0, y1-y0, P, q-field*W/(x1-x0)/(y1-y0), 93, 85); a, b = a/d/t*1e3, b/d/t*1e3; s = max(s, float(np.sqrt(a*a-a*b+b*b).max())); v = max(v, float(c.max())*SP/(d*tw)*1e3)
    return W, s, v
for m, nm, x0, x1, y0, y1, z, up, d, k in PARTS:
    LA, LB = x1-x0, y1-y0; r = C.plate(LA, LB, [], PD, 41, 41); M = max(float(np.sqrt(a*a-a*b+b*b).max()) for a, b in [r[:2]]); V = float(r[2].max())
    for t in (12., 14., 16., 20., 25., 30., 35., 40., 50.):
        cap = min(FH, 4*math.pi**2*E/12/.91*(t/RIB)**2/1.1); sg = M/d/t*1e3; loc = PD*RIB**2/12/(t*t/6); u = max(sg/cap, math.sqrt(sg*sg+loc*loc)/FH)
        if u <= .8 and not (m in LX and t < 20.): break
    for tw in (8., 10., 12., 14., 16., 20., 25., 30.):
        vc = min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(tw/1000.)**2/1.1); tau = V*SP/(d*tw)*1e3
        if tau/vc <= .8 and not (m in ('XF1', 'XF2') and tw < 25.): break
    if m in LX: W, s_, v_ = lead(m, x0, x1, y0, y1, d, t, tw); XLD[m] = W; check(f'{m} with lead exchangers', f'{W:.0f} MN on one side, plates', s_, cap, 'MPa'); check(f'{m} with lead exchangers', f'webs {tw:.0f}, with or without field plates', v_, vc, 'MPa'); check(f'{m} leg', '12.7 MN with 1 m/s² sideways, factor in it, two webs 30 of 0.9 m', 1.35*9.432e6/(2*900*30.), FH, 'MPa'); check(f'{m} pump column', '26 MN on a ring web 25, 3.2 m across, in the floor', 1.35*LX[m][-1][0]*1e6/(math.pi*3200*25), FH/math.sqrt(3), 'MPa')
    W_ = k*LA*LB*(2*t+tw*d*2/SP)*7.85/1e3*1.2; OUT.append(dict(m=m, n=nm, x0=x0, x1=x1, y0=y0, y1=y1, z=z, up=up, d=d, k=k, t=t, tw=tw, u=u, v=tau/vc, W=W_, M=M, V=V)); check(f'{m} {nm}', f'{LA:.0f} x {LB:.0f} m, {d:.1f} deep, plates {t:.0f}, webs {tw:.0f}, {M:.0f} MNm/m', max(u, tau/vc)*100, 100., '%')
# floors that stand on decks with rooms (garden 0, hold and fabrication hall +4): no height for two plates, so beams held by the walls of the deck below
LOW = [('GF1', 'Garden, floor', 0., 2*g['hx']*(g['y1']-g['y0'])), ('HF1', 'Main cargo hold, floor', 4., 2*h['hx']*(h['y1']-h['y0'])), ('AF1', 'Fabrication hall, floor', 4., 2*f['hx']*(f['y1']-f['y0']))]; SL, LS = .8, 6.
def low():
    h_, tw, bf, tf, tp = 400., 12., 220., 22., 12.; bp = SL*1e3; a = [(bp*tp, tp/2), (h_*tw, tp+h_/2), (bf*tf, tp+h_+tf/2)]; A = sum(q for q, _ in a); c = sum(q*y for q, y in a)/A; I = bp*tp**3/12+tw*h_**3/12+bf*tf**3/12+sum(q*(y-c)**2 for q, y in a); q = PD*SL
    return dict(t=tp, h=h_, tw=tw, bf=bf, tf=tf, s=q*LS*LS/10*1e9/(I/max(c, tp+h_+tf-c)), v=.6*q*LS/(h_*tw)*1e6, loc=PD*266.7**2/12/(tp*tp/6), W=(tp+(h_*tw+bf*tf)/bp)*7.85/1e3*1.12, hold=PD*LS*1e3)
LO = low(); check('Beams PF1 in floors over decks with rooms', f'air on one side, {LS:.0f} m, every {SL:.1f} m', LO['s'], FH/1.1, 'MPa'); check('Beams PF1', 'shear', LO['v'], FH/math.sqrt(3), 'MPa'); check('Walls of the deck below', f'held down with {LO["hold"]:.0f} kN/m, plate 8', LO['hold']/8., Q.FD, 'MPa'); WL = [LO['W']*q[3] for q in LOW]
WT = sum(q['W'] for q in OUT)+sum(WL)
head('30  Roofs and floors of the big halls (S-155)')
say('The big halls had walls and a hull round them, but no steel over and under them on any sheet. The weight on a floor stays between the floor and its field plates. What sizes them is cabin air: if a hall loses its air, or the space beside it does, 152 kPa with the factor push on the whole surface, from either side.')
say(f'All are built alike: two plates with webs every {SP:.0f} m both ways and ribs every {RIB/1e3:.1f} m between, so that a surface has no columns and people can crawl inside to look at the welds. The hull is far enough away everywhere except over the forward corners of the cargo hold, the sensor bays and the bow end of the hydrogen halls: there the depth goes down with the hull.')
_MH = 1.5*10*9.81*1.1*5/4; check('Hoist beam HM1 over a lead pump motor, HEB 300', '10 t, 5.0 m between two frames of the tank floor', _MH*1e6/1.68e6, 355/1.1, 'MPa')
say('Motor rooms over the heat exchanger halls, z 26.4 to 36: a hoist beam HM1, HEB 300, for 10 t over each pump motor at (±47, -341) and (±47, -360), 5.0 m long, on the floor stiffeners TS2 of the shield tank, reach of the hook up to z 34. Kerbs 100 mm high round every shaft hole. The heat exchanger of the motor water, 2.6 t, stands on roof XR2 at (±51.5, -374).')
say(f'The floors of the heat exchanger halls carry the lead exchangers and pump columns (3D CAD set, lead_exchangers_feet.csv): on each side {XLD["XF1"]/1.35:.0f} MN in the fore bay and {XLD["XF2"]/1.35:.0f} in the aft bay at 1.10 g, {XLD["XF1"]:.0f} and {XLD["XF2"]:.0f} with 1.35. That is no more than cabin air over the whole floor, but it stands on few feet. Plates 20 and webs 25 every 3 m carry both at once, with the field plates and without; no post is needed below. Under a column stands a ring web of 25.')
say('The exchangers and columns SLIDE on PTFE plates: with fixed feet the hot lead pipes would see about 2,000 MPa and push 108 MN on the reactor (3D CAD set, lead_growth.py). Each foot goes 0.25 to 0.4 m away from the reactor when it gets hot. So under every leg two webs of 30, 1.6 m long, run along its way, 0.5 m apart, tied to the webs every 3 m: they carry the leg cold, on its way and hot. The plates of the floor see 1 % more or less by it. Friction must stay under 7 %. The floor is polished steel, 50 mm, up to 1.35 m long, there; it stays under 60 °C. Quick pushes go through dampers, 1,370 kN each with factor: four posts beside each fore exchanger, welded to the floor over a web.')
_x = [q for q in OUT if q['m'] in ('XR1', 'XR2')]; _w = max(_x, key=lambda q: 1.13*.35/(q['d']*q['t']/1e3)); check('Argon bottle full of lead, under XR1, XR2', 'once: 1.13 MN on four bars, beside a full pressure of the roof', (max(q['u'] for q in _x)*FH+1.13*.35/(_w['d']*_w['t']/1e3)), FH, 'MPa')
say('Over each lead column hangs an argon bottle of 10 m³ on four bars at the webs of XR1 and XR2, x ±43.5, y -340.4 and -359.4: 17 kN a bar every day, 282 kN once, if it fills with 104 t of lead. Where a bar is not under a crossing of two webs, a short beam HEB 300 between two webs takes it. Two stays to the double wall SW2 at x 37.3, z 18, on a rib: 2 kN, 118 kN once. Eight blower sets of 9.8 t stand on floors XF1 and XF2, six feet each, 27 kN a foot at the most: no part of their strength. Places: lead_gas_feet.csv of the 3D CAD set.')
say('Water and gas of the emergency blowers (M-271, M_lead_holes.csv) go up through roofs XR1 and XR2 in round sleeves of 100 to 228 mm, wall 10 mm, welded to both plates, ten on each side. Rule: a sleeve stands at least 150 mm clear of every web and rib; where the place of set M meets one, the sleeve moves up to 0.3 m and the pipe gets an offset. A sleeve that size takes no strength from plates used to 76 %, since ribs every 0.6 m stay whole; no two sleeves between the same pair of ribs.')
say('Sideways: the aft exchangers lean on the pylon spar at y -350 with 2.29 MN each at 1 m/s² (S-147), through rails at z -4.9, two arms each. That bends the spar by 7 % of what cabin air on one side does. Behind each arm a plate of 25 stands between the two plates of the spar, 0.6 m high, 103 MPa. The columns are held under the ceiling at z 22.4 with 0.9 MN each. Their dampers sit on webs of XR1 and XR2. The shafts of the pumps need holes of 0.6 m in the ceiling at (±47, -341) and (±47, -360). Catch pans drain through six holes for DN300 a side.')
say('Loads of the redrawn vessels, 3D CAD set 9890c8c. If the cooling of their shells stops, the steel over the feet passes 550 °C after 9 hours and gets soft, also after a dump of the lead: emergency blowers, two in each bay, are needed before the reactor may start (set M).')
say('Between the engine halls and the engine plants there are 4.0 m. One piece fills them: roof of one hall and floor of the other. Between the two engine halls it runs on, port to starboard, under the plant.')
say(f'The floors of garden, cargo hold and fabrication hall lie on decks with rooms and pipes: no height for two plates. There, beams PF1, 400 deep, every {SL:.1f} m, S690QL, take the place of the deck beams. The walls below, at most {LS:.0f} m apart, hold them down. Rooms that are wider get beams PF2 or PF3, S-158, where also stands what holds these decks as a whole.')
say(f'Together about {round(WT, -2):,.0f} t. Whether a part of this stands in the first estimate of the mass (hull and decks by area) has to be settled in the mass list.')
say('Not checked: holes in these surfaces (wells and freight lift of the hold, stairs, ducts), hard points of cranes, walls (S-157) together with roofs as one frame. Edges are taken as hinges, which is on the safe side in the middle.')
MYR = CHECKS[N0:]; bad = [c for c in MYR if c[2] > c[3]]
if __name__ == '__main__':
    import json, collections, os
    print('\n'.join(LINES[next(i for i, q in enumerate(LINES) if l_ in q):]) if (l_ := '#30') else ''); [print(f'{a:46s} {b:60s} {d:5.0f}', '<<<' if d > c else '') for a, b, d, c, u in MYR]; [print(q['m'], round(q['W'])) for q in OUT]
    for q in OUT:
        z0, z1 = sorted((q['z'], q['z']+q['up']*q['d'])); c = collections.Counter()
        for L in 'MPFET':
            for r in json.load(open(f'routes/{L}.json')):
                for a, b in zip(r['pts'], r['pts'][1:]):
                    lo, hi = min(a[2], b[2]), max(a[2], b[2])
                    if hi < z0+.1 or lo > z1-.1: continue
                    for k in ((1, -1) if q['k'] > 1 else (1,)):
                        X0, X1 = sorted((k*q['x0'], k*q['x1']))
                        if max(a[0], b[0]) > X0 and min(a[0], b[0]) < X1 and max(a[1], b[1]) > q['y0'] and min(a[1], b[1]) < q['y1']: c[L+(' across' if hi-lo > .5*q['d'] else ' lies inside')] += 1; break
        print(q['m'], q['n'], dict(c))
