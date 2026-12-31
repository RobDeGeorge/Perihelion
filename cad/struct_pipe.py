"""Step 40, sheet S-164: feet of the pipe holders and holes for pipes, for the cooling loops of the 3D CAD set (cad/equipment/loops_holders.csv, loops_openings.csv).   run: python struct_pipe.py"""
import csv, math, os, collections, struct_big as B, struct_calc as Q
from struct_big import head, say, check, CHECKS
from struct_calc import FH, PD
N0 = len(CHECKS); HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: list(csv.DictReader(open(f'{HERE}/equipment/{f}', encoding='utf-8-sig')))
HOLD = [q for q in rd('loops_holders.csv') if not q['kind'].startswith('flange')]; OPEN_ = rd('loops_openings.csv'); G_ = 1.35; F304, F355 = 200/1.1, 355/1.1
def force(q):
    """kN: weight at 1.1 g, the larger growth and a push of 1 m/s2, all at once"""
    v = lambda n: [abs(float(q[f'{n} {a} kN'] or 0)) for a in 'xyz']; w, d, c, p = map(v, ('weight 1.1 g', 'growth every day', 'growth empty and cold', 'push 1 m/s2 any way')); return math.dist((0, 0, 0), [w[i]+max(d[i], c[i])+p[i] for i in range(3)])
TUBES = [('PF1', 114.3, 6.3), ('PF2', 168.3, 8.), ('PF3', 219.1, 10.), ('PF4', 323.9, 12.5), ('PF5', 406.4, 12.5), ('PF6', 508., 16.)]          # outside 304L, inside S355
def W_(d, t): return math.pi/32*(d**4-(d-2*t)**4)/d/1e3          # cm3
NEAR = {q['holder']: min(float(q['m from the middle of the pipe to the nearest steel']), float(q['m to the nearest plate of the hull model'])) for q in rd('loops_inside_arms.csv')}; J_ = B._H.JUMP      # measured by the 3D CAD set; side wall SW3 of the jump hall was not on its list
ROW, RK = [], []; FAR = 2.6
for q in HOLD:
    out = q['where'] == 'outside'; F = force(q); x, y, z = (float(q[a]) for a in 'xyz'); arm = float(q['m from the hull']) if out and q['m from the hull'] else max(.3, NEAR.get(q['holder'], .5)); r = dict(holder=q['holder'], kind=q['kind'], x=q['x'], y=q['y'], z=q['z'], where=q['where'], F=F, stay='stop' in q['kind'], q=q); hall = q['holder'].startswith('JHW') and J_['y0'] < y < J_['front']
    if not out and hall and z > -32.5: r.update(arm=J_['hx']-abs(x), M=G_*F*(J_['hx']-abs(x)), tube='bracket'); RK.append(r); ROW.append(r); continue
    if not out and q['holder'].startswith('CWH') and arm > FAR: r.update(arm=arm, M=0., tube='mast' if abs(abs(x)-76.4) < .1 and z > -14 else 'stand'); RK.append(r); ROW.append(r); continue
    M = G_*F*arm; f = F304 if out else F355
    k = next(i for i, (n, d, t) in enumerate(TUBES) if M*1e3/W_(d, t) <= .77*f); r.update(arm=arm, M=M, tube=TUBES[k][0], use=M*1e3/W_(*TUBES[k][1:])/f); ROW.append(r)
CNT = collections.Counter((r['tube'], r['where']) for r in ROW)
head('40  Holders of the cooling pipes and holes for them (S-164)')
POST = [r for r in ROW if 'use' in r]; NIN = sum(r['where'] != 'outside' for r in POST); BIG = max((r for r in ROW if r['where'] == 'outside'), key=lambda r: r['M']); NOUT = sum(r['where'] == 'outside' for r in ROW)
say(f'The pipes of condenser water and ammonia hang on {len(ROW)} holders, {NOUT} of them outside. The 3D CAD set gives place, force and movement of each. Here weight at 1.1 g, growth from heat and cold and a push of 1 m/s² come together, with {G_} on top. Outside a holder stands up to {max(r["arm"] for r in ROW if r["where"] == "outside"):.1f} m off the hull, so its arm decides the foot, not its force. The worst is {BIG["holder"]}: {BIG["F"]:.0f} kN at {BIG["arm"]:.2f} m.')
say('Six sizes of post are enough: '+', '.join(f'{n} {d:g} x {t:g}' for n, d, t in TUBES)+' mm. Outside they are stainless 304L, because hull steel gets brittle in the cold; inside S355. Inside, the 3D CAD set measured the way from every pipe to the nearest steel.')
check('Posts of the pipe holders, outside', f'worst of {NOUT}, 304L', max(r['use'] for r in POST if r['where'] == 'outside')*F304, F304, 'MPa'); check('Posts of the pipe holders, inside', f'worst of {NIN}, S355, on steel up to {max(r["arm"] for r in POST if r["where"] != "outside"):.1f} m away', max(r['use'] for r in POST if r['where'] != 'outside')*F355, F355, 'MPa')
FB = 1.6; Fc = BIG['M']/FB; sF = Fc*4./4*1e6/Q.F1.Zf; air = next(c[2] for c in Q.CHECKS if c[0] == 'F1 frame' and c[1].startswith('bending'))
RB = (200., 200., 16.); _Zr = (200**4-(200-32)**4)/6/200; check('Rail RL1 under the big posts, 200 x 200 x 16, 304L', f'{BIG["M"]:.0f} kNm in the middle of 1.6 m, two rails', BIG['M']/2/2*1e6/_Zr, F304, 'MPa')
check('Frame F1 behind a big post', f'air {air:.0f} MPa and {Fc:.0f} kN in the middle of 4.0 m', air+sF, FH, 'MPa')
m2 = max(r['M'] for r in ROW if r['tube'] == 'PF2'); hp = next(c[2] for c in Q.CHECKS if c[0] == 'HP25 hull plate' and c[1].startswith('bending')); check('Hull plate beside a pad', f'air {hp:.0f} MPa and {m2:.0f} kNm from a PF2', hp+m2/2*1e6/(1000*25**2/6), FH, 'MPa')
say(f'No post stands on bare plate. PF1 and PF2 stand over a frame on a pad of 750 x 750 x 20 with four gussets. PF3 to PF6 stand on two rails RL1 of 1.6 m that lie across two neighbouring frames, so the frames take the turning force as a pull and a push of {Fc:.0f} kN. A holder may move up to 0.8 m along its pipe to reach a frame. Stops, and the first holder beside a machine, stay where they are: there the rail is made longer.')
DM = max(float(next(v for k, v in q.items() if k.startswith('hole'))) for q in OPEN_ if q['through'] == 'hull'); NH = sum(q['through'] == 'hull' for q in OPEN_); CO = (40., 300.)
eff = min(CO[1], 2*(.78*math.sqrt((DM/2+CO[0]/2)*CO[0])+12.5)); check('Collar CO2 round a pipe hole in the hull', f'steel put back, hole {DM:.0f}, ring {CO[0]:.0f} x {CO[1]:.0f}, near the plate', DM*25/2, CO[0]*eff+4*0, 'mm²')
p_ = PD; check('Lid between pipe and collar, 304L, 12 mm', f'cabin air on a ring {(DM-100)/2:.0f} to {DM/2:.0f}', .75*p_*(50./12)**2*1., F304, 'MPa')
say(f'{NH} pipes go through the hull, with holes up to {DM:.0f} mm. Between two frames such a hole takes {DM*25:,.0f} mm² of plate away; a collar CO2, ring {CO[0]:.0f} x {CO[1]:.0f} mm, half inside and half outside, puts it back. A hole stands midway between frames; where a pair does not fit between two frames, the frame ends at a cross piece F1 above and one below. The pipe itself goes through a flat lid of 304L, 12 mm, welded to a bellows that takes its movement.')
say('Two sleeves of 340 mm go through the front wall of the jump hall, FW1, at x -34.25 and -34.70, z 38.20, with a sliding seal. Four holes go through roof XR2. Not covered: shaking by pumps and engines, fatigue of the posts, the panels in front of them, the holes of the thruster lines (round after the count).')
MYP = CHECKS[N0:]; N1 = len(CHECKS); head('41  Steel for the cooling pipes inside (S-165)')
zb = lambda b, t: (b**4-(b-2*t)**4)/6/b; ib = lambda b, t: (b**4-(b-2*t)**4)/12; fs = [r for r in RK]
BR = [r for r in RK if r['tube'] == 'bracket']; pair = {}
for r in BR: k_ = r['holder'].split()[0]+r['holder'].split()[-1]; pair.setdefault(k_, []).append(r)
Mg = max(sum(r['M'] for r in v) for v in pair.values() if not v[0]['stay']); Ms = max(sum(r['M'] for r in v) for v in pair.values() if v[0]['stay'])
check('Bracket BK1, 150 x 150 x 8, jump hall', f'{Mg:.0f} kNm, both pipes, {max(r["arm"] for r in BR):.2f} m from wall SW3', Mg*1e6/zb(150, 8), F355, 'MPa'); check('Bracket BK2, 300 x 300 x 12.5, at the stops', f'{Ms:.0f} kNm', Ms*1e6/zb(300, 12.5), F355, 'MPa')
ST = [r for r in RK if r['tube'] == 'stand']; GRP = []                       # stands: holders closer than 1.6 m share a post
for r in sorted(ST, key=lambda r: (float(r['x']), float(r['y']))):
    g = next((g for g in GRP if all(math.dist((float(r['x']), float(r['y'])), (float(o['x']), float(o['y']))) < 1.6 for o in g)), None); g.append(r) if g else GRP.append([r])
FLR = -24.
def side(r): q = r['q']; v = lambda a: max(abs(float(q[f'growth every day {a} kN'] or 0)), abs(float(q[f'growth empty and cold {a} kN'] or 0)))+abs(float(q[f'push 1 m/s2 any way {a} kN'] or 0)); return math.hypot(v('x'), v('y'))
_j = [g for g in GRP if any(r['holder'] in ('CWH-S return 62', 'CWH-S flow 64', 'CWH-S flow 67') for r in g)]; assert len(_j) == 3; GRP = [g for g in GRP if g not in _j]+[sum(_j, [])]; ONE = (40.55, -373.90)      # three stands close together are one, place from the 3D CAD set
STAND = [dict(x=sum(float(r['x']) for r in g)/len(g), y=sum(float(r['y']) for r in g)/len(g), top=max(float(r['z']) for r in g), H=G_*sum(side(r) for r in g), V=G_*sum(r['F'] for r in g), stop=any(r['stay'] for r in g), n=len(g), g=g) for g in GRP]
NEW_ = {(r['mark'], r['for']): r for r in rd('loops_steel_new.csv')}      # places the 3D CAD set found free of machines and pipes
for s in STAND: s['stop'] = s['stop'] or s['H'] > 3.; s['h'] = s['top']-FLR; s['M'] = s['H']*s['h']+s['V']*.8
for s in STAND:
    x, y = s['x'], s['y']; r = NEW_.get(('SD6' if s['stop'] else 'SD5', s['g'][0]['holder'])); s['ok'] = bool(r)
    if r: s['x'], s['y'] = float(r['x0']), float(r['y0'])
    if len(s['g']) and any(o['holder'] == 'CWH-S flow 64' for o in s['g']): s['x'], s['y'] = ONE
    s['arm'] = max(math.hypot(s['x']-float(o['x']), s['y']-float(o['y'])) for o in s['g'])
for s in STAND:
    if not s['stop']: continue
    fx, fy = (sum(max(abs(float(o['q'][f'growth {n} {a} kN'] or 0)) for n in ('every day', 'empty and cold'))+abs(float(o['q'][f'push 1 m/s2 any way {a} kN'] or 0)) for o in s['g']) for a in 'xy'); best = None      # second post 2 m on, along the larger push, on the side with more room
    for d in ((1, 0), (-1, 0)) if fx > fy else ((0, 1), (0, -1)):
        q = (s['x']+2*d[0], s['y']+2*d[1])
        if 38.6 < abs(q[0]) < 82.6 and -381.6 < q[1] < -354.8:
            m = min([math.dist(q, (float(o['x']), float(o['y']))) for o in ROW if o['holder'].startswith('CWH') and float(o['z']) < -13]+[math.dist(q, (o['x'], o['y'])) for o in STAND])
            if best is None or m > best[0]: best = (m, q)
    r = NEW_.get(('SD6 second post', s['g'][0]['holder'])); s['two'] = (float(r['x0']), float(r['y0'])) if r else best[1]
    if s['g'][0]['holder'] == 'CWH-S return 89': s['two'] = (62.51, -370.61)      # across, free too: its push is along x
    a = math.atan2(s['two'][1]-s['y'], s['two'][0]-s['x']); s['Hx'], s['Hp'] = abs(G_*(fx*math.cos(a)))+abs(G_*fy*math.sin(a)), abs(G_*fx*math.sin(a))+abs(G_*fy*math.cos(a))
a_ = max((s for s in STAND if not s['stop']), key=lambda s: s['M']); c_ = max((s for s in STAND if s['stop']), key=lambda s: s['H']); check('Stand SD5, 250 x 250 x 10, cooler halls', f'{a_["h"]:.1f} m, {a_["H"]:.1f} kN aside, {a_["V"]:.0f} kN down', a_['M']*1e6/zb(250, 10), F355, 'MPa'); check('Stand SD5, top moves aside', 'same, foot held fast', a_['H']/G_*1e3*(a_['h']*1e3)**3/3/2.1e5/ib(250, 10), a_['h']*1e3/200, 'mm')
check('Stand SD6 at a stop or a hard push, two posts and a slope', f'{c_["H"]:.0f} kN aside, slope 150 x 150 x 8, 60°', (c_['H']*2.*1e3+c_['V']*1e3)/(4*142*8), .5*F355, 'MPa')
q_ = max((s for s in STAND if s['stop']), key=lambda s: s['Hp']*s['h']); check('Stand SD6 across its slope', f'{q_["g"][0]["holder"]}: {q_["Hp"]:.1f} kN at {q_["h"]:.1f} m, two posts bent', q_['Hp']*q_['h']/2*1e6/zb(250, 10), F355, 'MPa'); check('Stand SD6 across, moves aside', 'same', q_['Hp']/G_/2*1e3*(q_['h']*1e3)**3/3/2.1e5/ib(250, 10), q_['h']*1e3/200, 'mm')
w_ = max(STAND, key=lambda s: s['arm']*(s['V']+s['H'])); check('Head arm of a stand, 150 x 150 x 8', f'{w_["g"][0]["holder"]}: {w_["V"]+w_["H"]:.0f} kN at {w_["arm"]:.2f} m', (w_['V']+w_['H'])*w_['arm']*1e6/zb(150, 8), F355, 'MPa')
MA_ = [r for r in RK if r['tube'] == 'mast']; NS_ = sum(r['F'] for r in MA_ if r['stay'] and float(r['x']) > 0)*G_; check('Mast MA1, 350 x 350 x 12.5', f'stops of both pipes, {NS_:.0f} kN at 1.2 m, half up, half down', NS_*1.2/2*1e6/zb(350, 12.5)+NS_*1e3/(4*337.5*12.5), F355, 'MPa'); check('Mast MA1, struts 150 x 150 x 8 to wall XW3', '6.6 m, slenderness 114', NS_*1.2/8*1e3/(4*142*8), .38*F355, 'MPa')
say(f'{len(RK)} holders inside are too far from any steel for a post, or press on one bracket together. In the jump hall {len(BR)} hang on brackets on the side wall SW3, whose inner plate is at x 38: BK1 with both pipes, BK2 at the stops. Each foot spans two ribs, 0.80 m. In the aft cooler halls {len(ST)} holders stand on {len(STAND)} stands SD5 on floor XF2, {sum(s["stop"] for s in STAND)} of them as SD6 with a second post 2 m on and a slope, where a stop is or growth pushes with more than 3 kN. The risers at x 76.4 get a mast MA1 on each side, x 76.4, y -362.7, in front of the pipes. It is in two pieces, so roof XR2 needs no hole for it: the lower one stands on floor XF2, has struts to wall XW3 every 8 m and ends in a sliding shoe under the roof; the upper one stands on the roof over a web and ends in a sliding shoe at the hull. So roof and hull can move without pressing on it. The 3D CAD set checked the pieces against machines, pipes and routes; 14 stands and both masts moved for that. Where a stand is beside its pipe, an arm at its head reaches over.')
for k_, v in pair.items(): v[0]['line'] = NEW_.get((f'BK{2 if v[0]["stay"] else 1}', f'JHW {k_[5:]}'))
LINES_ = [(f'BK{2 if v[0]["stay"] else 1}', f'JHW {k_[5:]}', (-J_['hx'], float(v[0]['y']), min(float(r['z']) for r in v)-.45), (max(float(r['x']) for r in v)+.2, float(v[0]['y']), min(float(r['z']) for r in v)-.45), .3 if v[0]['stay'] else .15) for k_, v in pair.items()]
for s in STAND: LINES_.append(('SD6' if s['stop'] else 'SD5', s['g'][0]['holder'], (s['x'], s['y'], FLR), (s['x'], s['y'], min(float(r['z']) for r in s['g'])-.3), .25))
LINES_ = [(m, n, *([tuple(float(NEW_[m, n][f'{a}{i}']) for a in 'xyz') for i in (0, 1)] if m[:2] == 'BK' and (m, n) in NEW_ else [a, b]), d) for m, n, a, b, d in LINES_]
for s in STAND:
    if s['stop']: n, z, q = s['g'][0]['holder'], min(float(r['z']) for r in s['g'])-.3, s['two']; LINES_ += [('SD6 second post', n, (*q, FLR), (*q, z), .25), ('SD6 head', n, (s['x'], s['y'], z-.12), (*q, z-.12), .25), ('SD6 slope', n, (s['x'], s['y'], max(FLR+.3, z-3.8)), (*q, z-.3), .15)]
for k in (1, -1):
    LINES_ += [('MA1 lower', 'riser', (k*76.4, -362.7, FLR), (k*76.4, -362.7, 23.9), .35), ('MA1 upper', 'riser', (k*76.4, -362.7, 26.), (k*76.4, -362.7, 46.), .35)]; [LINES_.append(('MA1 strut', 'riser', (k*76.4, -362.7, z), (k*83., -362.7, z), .15)) for z in (-16., -8., 0., 8., 16.)]
MYR_ = CHECKS[N1:]; bad = [c for c in MYP+MYR_ if c[2] > c[3]]
def out():
    with open(f'{HERE}/schedules/S_pipe_feet.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['holder', 'kind', 'x', 'y', 'z', 'where', 'm to the steel', 'force kN', 'moment at the foot with 1.35 kNm', 'post', 'may move along the pipe m']); [w.writerow([r['holder'], r['kind'], r['x'], r['y'], r['z'], r['where'], f"{r['arm']:.2f}", f"{r['F']:.1f}", f"{r['M']:.1f}", r['tube'], '0' if r['stay'] else '0.8, not the first beside a machine']) for r in ROW]
    with open(f'{HERE}/schedules/S_pipe_steel.csv', 'w', newline='', encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['mark', 'for', 'x0', 'y0', 'z0', 'x1', 'y1', 'z1', 'width m']); [w.writerow([m, n, *[f'{q:.2f}' for q in (*a, *b)], d]) for m, n, a, b, d in LINES_]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(B.LINES) if l.startswith('#40')); print('\n'.join(B.LINES[i:])); [print(f'{a:46s} {b:62s} {d:8.0f} {c:8.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYP+MYR_]; print(sorted(CNT.items()))
