"""Step 32, sheet S-157: walls of the big halls. Two plates with webs, in the space behind the walls, so no hall shows a rib.   run: python struct_hw.py"""
import math, numpy as np, struct_big as B, struct_floor as C, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); H = B._H; g, h, f, e, x, p, o, l = H.GARDEN, H.HOLD, H.FAB, H.ENGINE, H.HEAT, H.PROP, H.OXY, H.PLANT
#  mark, wall, axis of the wall, face in the hall, side it lies on (+1 up the axis), along from, to, z from, to, depth m, free behind m, how many (2 = port and starboard), shared with
W_ = [('GW1', 'Garden, port and starboard, over deck 23', 'x', g['hx'], 1, g['y0'], g['y1'], 4., g['z1'], 2.4, 3.0, 2, 'water tank'),
      ('GW2', 'Garden to cargo hold', 'y', g['y1'], 1, -g['hx'], g['hx'], 4., g['z1'], .8, .8, 1, 'cargo hold'),
      ('GW3', 'Garden, stern, over deck 21', 'y', g['y0'], -1, -g['hx'], g['hx'], 8., g['z1'], 2.4, 4.8, 1, ''),
      ('HW1', 'Cargo hold, bow', 'y', h['y1'], 1, -h['hx'], h['hx'], h['z0'], h['z1'], 2.4, 19.2, 1, ''), ('HW2', 'Cargo hold, port and starboard', 'x', h['hx'], 1, h['y0'], h['y1'], h['z0'], h['z1'], 2.4, 4.0, 2, ''),
      ('AW2', 'Fabrication, bow, over deck 22', 'y', f['y1'], 1, -f['hx'], f['hx'], 8., f['z1'], 2.4, 3.9, 1, ''), ('AW3', 'Fabrication, stern', 'y', f['y0'], -1, -f['hx'], f['hx'], f['z0'], f['z1'], 2.4, 3.9, 1, ''), ('AW4', 'Fabrication, port and starboard', 'x', f['hx'], 1, f['y0'], f['y1'], f['z0'], f['z1'], 2.4, 3.0, 2, 'water tank'),
      ('EW1', 'Engine halls to reactor and heat exchangers', 'y', e['y1'], 1, e['x0'], e['x1'], e['z0'], e['z1'], 3.9, 3.9, 2, 'halls ahead'), ('EW2', 'Engine halls, stern', 'y', e['y0'], -1, e['x0'], e['x1'], e['z0'], e['z1'], 3.0, 30., 2, ''), ('EW3', 'Engine halls, outer side', 'x', e['x1'], 1, e['y0'], e['y1'], e['z0'], e['z1'], 2.4, 13.6, 2, ''), ('EW4', 'Engine halls, inner side', 'x', e['x0'], -1, e['y0'], e['y1'], e['z0'], e['z1'], 2.4, 12., 2, ''),
      ('XW1', 'Heat exchangers to hydrogen halls', 'y', x['fore'][1], 1, x['x0'], x['x1'], x['z0'], x['z1'], 3.9, 3.9, 2, 'hydrogen halls'), ('XW2', 'Heat exchangers, fore, outer side', 'x', x['x1'], 1, *x['fore'], x['z0'], x['z1'], 2.4, 8.4, 2, ''), ('XW3', 'Heat exchangers, aft, outer side', 'x', x['x1'], 1, *x['aft'], x['z0'], x['z1'], 2.4, 10., 2, ''),
      ('OW1', 'Upper oxygen room to reactor hall', 'y', o['y0'], -1, -o['hx'], o['hx'], *o['up'], 3.9, 3.9, 1, 'reactor hall'), ('OW2', 'Lower oxygen room to reactor hall', 'y', o['y0'], -1, -o['hx'], o['hx'], *o['low'], 3.9, 3.9, 1, 'reactor hall'), ('OW3', 'Upper oxygen room to hydrogen halls', 'x', o['hx'], 1, o['y0'], o['y1'], *o['up'], 3.0, 3.0, 2, 'hydrogen halls'), ('OW4', 'Lower oxygen room to hydrogen halls', 'x', o['hx'], 1, o['y0'], o['y1'], *o['low'], 3.0, 3.0, 2, 'hydrogen halls'),
      ('LW1', 'Upper plant to shield tank', 'y', l['y1'], 1, -l['hx'], l['hx'], *l['up'], 3.9, 3.9, 1, 'shield tank'), ('LW2', 'Lower plant to cistern', 'y', l['y1'], 1, -l['hx'], l['hx'], *l['low'], 3.9, 3.9, 1, 'cistern'), ('LW3', 'Upper plant, stern', 'y', l['y0'], -1, -l['hx'], l['hx'], *l['up'], 2.4, 30., 1, ''), ('LW4', 'Lower plant, stern', 'y', l['y0'], -1, -l['hx'], l['hx'], *l['low'], 2.4, 30., 1, ''), ('LW5', 'Upper plant, port and starboard', 'x', l['hx'], 1, l['y0'], l['y1'], *l['up'], 2.4, 26., 2, ''), ('LW6', 'Lower plant, port and starboard', 'x', l['hx'], 1, l['y0'], l['y1'], *l['low'], 2.4, 27., 2, '')]
SP, RIB = 3., 600.; OUT = []
for m, nm, ax, at, sd, a0, a1, z0, z1, d, free, k, sh in W_:
    LA, LB = a1-a0, z1-z0; q = PD+(1.35*9.81*1.1*20/2/1e3 if sh == 'shield tank' else 0.); r = C.plate(LA, LB, [], q, 41, 41); M = float(np.sqrt(r[0]**2-r[0]*r[1]+r[1]**2).max()); V = float(r[2].max())
    for t in (12., 14., 16., 20., 25., 30., 35.):
        cap = min(FH, 4*math.pi**2*E/12/.91*(t/RIB)**2/1.1); sg = M/d/t*1e3; loc = q*RIB**2/12/(t*t/6); u = max(sg/cap, math.sqrt(sg*sg+loc*loc)/FH)
        if u <= .8: break
    for tw in (10., 12., 14., 16., 20., 25., 30.):
        vc = min(FH/math.sqrt(3), 5.34*math.pi**2*E/12/.91*(tw/1000.)**2/1.1); tau = V*SP/(d*tw)*1e3
        if tau/vc <= .8: break
    A = k*LA*LB; OUT.append(dict(m=m, n=nm, ax=ax, at=at, sd=sd, a0=a0, a1=a1, z0=z0, z1=z1, d=d, free=free, k=k, sh=sh, t=t, tw=tw, u=u, v=tau/vc, W=A*(2*t+tw*d*2/SP)*7.85/1e3*1.2, A=A)); check(f'{m} {nm}'[:44], f'{LA:.0f} x {LB:.0f} m, {d:.1f} deep, plates {t:.0f}, webs {tw:.0f}', max(u, tau/vc)*100, 100., '%')
# a door: 1.83 x 2.40 up to gates; the frame of a hole b wide that cuts one web
BO, RO = 3.0, 1.5; _q = max(OUT, key=lambda q: q['u']); check('Frame FO round an opening', f'up to {BO} m wide, both plates twice as thick for {RO} m beside', _q['u']*(1+BO/2/RO)/2*100, 100., '%'); _q = max(OUT, key=lambda q: q['v']); check('Webs beside an opening', 'twice as thick, take up to two webs that are cut', _q['v']*(1+1.)/2*100, 100., '%')
# a refuge inside a wall: 6.2 m along, 2.5 high, two webs cut, only its door cuts the face in the hall; webs across lie at its floor and 3.0 m over it and span 9 m
_h = [(PD*SP*(3*SP)**2/8/(q['d']*.8*q['t']/1e3), q) for q in OUT if q['d'] >= 2.4]; _w = max(_h, key=lambda c: c[0]); check('Refuge in a wall, webs across, 9 m free', f'{_w[1]["m"]}, 0.8 m of the plates {_w[1]["t"]:.0f} as flange', _w[0]+max(q['u'] for q in OUT)*FH*.5, FH, 'MPa'); _w = max(OUT, key=lambda q: 1.5*SP*PD/(q['d']*q['tw']/1e3)); check('Refuge in a wall, webs across', f'{_w["m"]}, shear beside the refuge', 1.5*SP*PD/(_w['d']*_w['tw']/1e3), FH/math.sqrt(3), 'MPa')
WT = sum(q['W'] for q in OUT); AT = sum(q['A'] for q in OUT)
head('32  Walls of the big halls (S-157)')
say('A hall that loses its air is pressed in by the halls and rooms round it: 152 kPa with the factor, on the whole wall, from either side. Uprights in the halls would need 0.8 to 1.2 m every 1.6 m, and every door would meet one. Set A has now measured what lies behind each wall (A_hall_walls.csv): nearly everywhere at least 3 m that nobody uses.')
say(f'So the walls are made like the roofs of S-155: two plates with webs every {SP:.0f} m both ways and ribs every {RIB/1e3:.1f} m inside, 0.8 to 3.9 m deep, all of it behind the wall. The side a person sees stays flat. Where two halls stand back to back, one such wall serves both and fills the space between them.')
say(f'Openings: doors, and refuges that stand inside a wall, may cut up to two webs. Frame FO: both plates are twice as thick over {RO} m on each side of the opening and above it, the webs next to it are twice as thick from floor to roof, and plates of web thickness close the opening at its sides and top. The next opening stands at least {2*RO:.1f} m away. List: A_web_openings.csv of set A.')
say('A refuge is 6.20 m long and may stand in a wall if three rules hold: it cuts two webs, not three; only its door, 1.10 m, cuts the plate in the hall, and the plate behind it stays whole; webs across lie at its floor and 3.0 m above it, from uncut web to uncut web, 9 m. Its own box, 20 mm, is welded to all of them. A door may stand 2.4 m beside a refuge, since both holes are narrower than 3.0 m.')
say('The garden shows no rib. On port and starboard the wall stands between garden and water tank, 2.4 of 3.0 m. To the cargo hold there are only 0.8 m, so that wall has the thickest plates. The help of the hold roof at +20 is not counted. At the stern it starts over deck 21. Below, where decks touch the garden, bulkhead PB1 holds the pressure from deck to deck: deck 22 on the line y 205, decks 23 and 24 on y 202.85. The strip of floor +4 between the two lines, 2.15 m, carries air from above or below on beams PF1 and is tight. The other walls need none under them: their feet push into the box S-158, whose plates take it.')
say('Not on this sheet, since they have steel already: reactor hall to heat exchangers (double wall, S-132), oxygen rooms to jump hall (S-143), the walls at the pylon spar (S-147), the wall behind the jump hall. Spine bays and sensor bays: S-159.')
say('Doors and gates go through both plates in a tunnel with walls of 25 mm between two webs: free width up to 2.9 m without cutting a web. A wider gate cuts webs and gets a frame of 50 mm. Things that hang on these walls, cranes and galleries, sit on the webs, every 3.0 m.')
say('Pipes and ducts may cross these walls between two webs. Risers that already stand in the space may stay, between two webs, through round holes with a ring in the webs they meet, up to 0.6 m; larger ones need a place of their own. The sodium risers have a shaft of their own in EW1, x 33 to 38, S-161.')
FB_ = 13*9.81*1.1*1.35*1.25; LB_, HH_, BB_, TB_, TW_ = 4.8, 700., 300., 20., 16.; ZB_ = BB_*TB_*HH_+2*TW_*HH_**2/6; IB_ = ZB_*HH_/2; DB_ = 13*9.81*1.1e3*(LB_*1e3)**3/3/210e3/IB_
check('Bracket HB1, hoist of an oxygen pump', f'13 t, {LB_} m from wall OW2, box 700 x 300', FB_*LB_*1e6/ZB_, FH, 'MPa'); check('Bracket HB1, foot in the wall', f'pull {FB_*LB_/HH_*1e3:,.0f} kN on a plate of 300 x 20', FB_*LB_/HH_*1e6/(BB_*TB_), FH, 'MPa'); check('Bracket HB1, sag at the pump', 'span / 250', DB_, LB_*4, 'mm')
TS_, DS_, SS_, WS_, LS_ = 5., 90., 300., 5., 2470.          # refuge box: two plates, whole depth, distance and thickness of the webs, height, mm
def cabin(p): D = DS_-TS_; m = p*LS_**2/8; return m/D/TS_, p*SS_**2/12/(TS_**2/6), .5*p*LS_*SS_/(D*WS_), 5*p*LS_**4/384/E/(TS_*D*D/2)
CB_ = cabin(PD); CO_ = cabin(.025*1.35); check('Refuge box RB1, two plates 5, 90 deep', 'hall empty, 152 kPa from inside', math.hypot(CB_[0], CB_[1]), FH, 'MPa'); check('Refuge box RB1, webs 5 every 300', 'hall empty', CB_[2], FH/math.sqrt(3), 'MPa'); check('Refuge box RB1, plates', '25 kPa from outside, with 1.35', CO_[0]+CO_[1], FH, 'MPa'); check('Refuge box RB1, wall bulges', 'hall empty, with factor, span / 100', CB_[3], LS_/100, 'mm')
MB_ = [2*(a*2.04+a*2.47+2.04*2.47)*(2*TS_+(DS_-2*TS_)*WS_/SS_)/1e3*7.85*1.08 for a in (5.94, 3.14)]
say(f'Box of a refuge that stands free, RB1: the wall may be 130 mm thick (6.20 m outside, 5.94 m inside). It is two plates of 5 mm, 90 mm deep in all, with webs of 5 mm every 0.3 m, S690QL, and inside it 40 mm of aerogel mat (0.018 W/mK, as good as 90 mm of stone wool) with a lining of 1 mm. The cold store of M-265 hangs on studs through the mat. It holds its air when the hall is empty and stands 25 kPa from outside. Steel {MB_[0]:.1f} t for 8 people and {MB_[1]:.1f} t for 4, with 1.8 and 1.15 t of cold store, bottles and cabinet (M); load on the floor under it at most {(MB_[0]+1.8+.8)*9.81/6.2/2.3:.0f} kPa. The wall may bulge by 1/100 in this one accident; the door has a frame of its own, 90 x 90 x 10, so that its seal does not follow. Flames heat the steel, which then loses strength; but where there are flames there is air, so the box has no pressure to hold.')
say('Hoist of the oxygen pumps OP-32: one bracket HB1 over each, at x ±24.6, y -300 to -294.4, underside z -29.2, box 700 x 300 (flanges 20, webs 16), S690QL. It grows out of wall OW2, where a web and two ribs behind it take the pull. A trolley for 13 t runs under it: up, back to the wall, down on a cart. Under -20 °C steel S690QL1; no oil or grease at the trolley, because of the oxygen.')
say(f'Together {AT:,.0f} m² and about {round(WT, -2):,.0f} t.')
MYH = CHECKS[N0:]; bad = [c for c in MYH if c[2] > c[3]]
if __name__ == '__main__':
    import json, collections
    print('\n'.join(LINES[next(i for i, q in enumerate(LINES) if q.startswith('#32')):])); [print(f'{a:46s} {b:46s} {d:5.0f}', '<<<' if d > c else '') for a, b, d, c, u in MYH]; [print(q['m'], round(q['W']), end='; ') for q in OUT]; print()
    for q in OUT:
        if q['d'] > q['free']: print('TOO DEEP', q['m'])
        c = collections.Counter(); i = 0 if q['ax'] == 'x' else 1; j = 1-i
        for L in 'MPFET':
            for r in json.load(open(f'routes/{L}.json')):
                for a, b in zip(r['pts'], r['pts'][1:]):
                    for k in ((1, -1) if q['k'] > 1 else (1,)):
                        if i == 0: n0, n1 = sorted((k*q['at'], k*(q['at']+q['sd']*q['d']))); m0, m1 = q['a0'], q['a1']
                        else: n0, n1 = sorted((q['at'], q['at']+q['sd']*q['d'])); m0, m1 = sorted((k*q['a0'], k*q['a1']))
                        if max(a[i], b[i]) > n0+.05 and min(a[i], b[i]) < n1-.05 and max(a[j], b[j]) > m0 and min(a[j], b[j]) < m1 and max(a[2], b[2]) > q['z0'] and min(a[2], b[2]) < q['z1']: c[L+(' through' if abs(a[i]-b[i]) > .4*q['d'] else ' ALONG')] += 1; break
        if c: print(q['m'], q['n'], dict(c))
