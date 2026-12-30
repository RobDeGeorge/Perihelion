"""Last feeds: corridors of deck 38, dry hose pipes of the hangar bays, corridor of deck 1, three heads on deck 24. All hang on mains that are there. lay(X): size, pressure, valves; pipes(s, X): 3D; draw(): on the plans"""
import math
import fire_calc as FC
from plumb_kit import *
from plumb_draw import *
BAR = .0979; HOSE_Q, HOSE_P, BD = 379., 4.5, 100; NM = 'sprinkler'
AX, FX, S1, X1, Y1 = -4.8, -7.2, (5.85, 200.22), 5.4, 200.78          # x of the drops aft and forward, between two deck beams; corner of the corridor of deck 1
BX, BY_, FHZ = 40.0, 186.15, 1.2                 # hose pipe of a bay: x where it leaves the main of deck 36, y behind the end wall, height of a hose valve
def _runs(X):
    """(tag, DN, points)"""
    q = X['dk'][38]; top = -60+3.66; z36 = -49.08; H = sorted(X['dk'][38]['hall']); aft = [h for h in H if h[1] < 200]; fwd = [h for h in H if h[1] > 200]; fh = q['hose'][0]; o = []
    ya, yf = aft[0][1], fwd[0][1]
    o.append(('SP-38 aft corridor', 65, [(AX, 182.6, z36), (AX, 182.545, z36), (AX, 182.545, top), (AX, ya, top)])); o.append(('SP-38 aft corridor', 65, [(aft[0][0], ya, top), (aft[-1][0], ya, top)])); o.append(('SP-38 aft corridor', 40, [(fh[0], ya, top), (fh[0], 182.67, top), (fh[0], 182.67, -60+FHZ)]))
    o.append(('SP-38 forward corridor', 65, [(FX, 247.95, z36), (FX, 247.95, -49.2), (FX, 248.15, -49.2), (FX, 248.15, -52.6), (FX, 248.82, -52.6), (FX, 248.82, top), (FX, yf, top)])); o.append(('SP-38 forward corridor', 65, [(fwd[0][0], yf, top), (fwd[-1][0], yf, top)]))
    for sg, b in ((1, 'A'), (-1, 'B')):
        P = sorted((p for p in q['hose'][1:] if p[0]*sg > 0), key=lambda p: p[1]); w = sg*41.5; t = f'SP-38 hoses of bay {b}'; o.append((t, BD, [(sg*BX, 182.6, z36), (sg*BX, 182.6, -49.2), (sg*BX, BY_, -49.2), (w, BY_, -49.2), (w, float(P[-1][1]), -49.2)])); o += [(t, 40, [(w, float(p[1]), -49.2), (w, float(p[1]), -60+FHZ)]) for p in P]
    x, y = S1; h = 88+3.66; E1 = sorted(X['dk'][1]['hall']); y1 = E1[0][1]
    o.append(('SP-01 corridor', 65, [(X1, 200.19, 82.92), (X1, 200.19, 83.13), (X1, Y1, 83.13), (X1, Y1, 85.), (x, Y1, 85.), (x, y, 85.), (x, y, h), (x, y1, h)])); o.append(('SP-01 corridor', 65, [(E1[0][0], y1, h), (x, y1, h)]))
    o.append(('SP-24', 65, [(28.83, 232.23, -1.06), (28.70, 232.23, -1.06), (28.70, 232.23, -1.56), (28.70, 246.054, -1.56)])); return o
def mend(runs):
    """the pipes that ran through stairs M and Q: ties of the fire tanks, LV-12-3 and LV-12-4 (also moved out of the way of two tank room doors) as in plumb_route.py, SP-13TC03 with its cross main behind the stair, SP-04RC15 round it. Same result when done twice"""
    import plumb_route as RT
    out = []; z_ = lambda L: [(float(x), float(y), 92.-4*n+h) for x, y, n, h in L]; W = {t: z_(L) for t, dn, L in RT.FTANK if t.startswith('Tie')}; lv = z_(next(b for t, n, a, b in RT.FLONG if t == 'LV-12-4'))[::-1]; up = {t: z_(a) for t, n, a, b in RT.FLONG}
    for r in runs:
        t, P = r['tag'], [tuple(p) for p in r['pts']]
        if t in W: P = W[t]
        elif t == 'LV-12-4' and P[0][2] < 47.: P = lv+[p for p in P if p[1] < 171.]
        elif t in up and P[0][2] > 50.: P = up[t]+P[-2:]
        elif t == 'SP-13TC03':
            P = [(x, CROSS13 if abs(y-177.82) < .01 else y, z) for x, y, z in P]
            if P[0][0] < -12.1 and P[-1][0] < -15.6 and P[0][1] == P[-1][1]: P = [P[0], (P[-1][0], P[0][1], P[0][2])]
        elif t == 'SP-04RC15':
            if abs(P[-1][0]+12.751) < .01 and abs(P[0][1]+353.438) < .01: P = P if P[0][1] < -356 else None
            elif abs(P[0][0]+8.572) < .01 and abs(P[0][1]+356.962) < .01: r = {**r, 'd': od('spr', 32)}
        if P is None: r = {**r, 'd': od('spr', 25)}; y = -356.962; P = [(-11.94, y, 79.678), (-12.4, y, 79.678), (-12.4, y, 79.494), (-12.751, y, 79.494), (-12.751, -353.438, 79.494)]
        out.append({**r, 'pts': [[round(float(v), 3) for v in p] for p in P]})
    return out
CROSS13 = 178.3
def mend_rooms(X):
    """the same in the pipes of the calculation, from which the plans are drawn"""
    m = X['dk'][13]['rooms']['13TC03']; f = lambda p: (p[0], CROSS13 if abs(p[1]-177.82) < .01 else p[1]); m['pipes'] = [(f(a), f(b), n) for a, b, n in m['pipes']]
    m = X['dk'][4]['rooms']['04RC15']; o = []; c = (-12.750592948717948, -356.9625)
    for a, b, n in m['pipes']:
        if b[0] < -12.7 and abs(a[1]+353.4375) < .01: o += [((-11.940372596153846, -356.9625), c, 1), (c, b, 1)]; continue
        n += abs(b[1]+356.9625) < .01 and b[0] < -8.; n += abs(a[1]+356.398) < .01 and abs(b[1]+356.9625) < .01; n -= abs(b[1]+353.4375) < .01 and (abs(a[1]+356.398) < .01 or b[0] < -7.); o.append((a, b, int(n)))
    if not m.get('mended'): m['pipes'] = o; m['mended'] = True
    h = next(h for h in m['heads'] if h[0] < -12.7); qh = max(FC.HZ['OH2'].density*h[2], FC.KF['OH2']*.5**.5)*1.1; dp = FC.hazen(qh, FC.pid(25))*4.4*1.4; FC.check(dp <= .25, 'Room 04RC15: longer way of the last head round stairs M, bar at most 0.25', f'{dp:.2f}')
def in_stairs(runs):
    """[(tag, stairs or lift, least height over a landing or flight)] pipes of plumbing and fire protection inside a shaft of a stair or lift; a pipe that stands in the corner of its stair is no fault (STAIR in fire_lobby.py)"""
    import fire_lobby as FL_, geom; ok = [Point(sg*x, y).buffer(.15) for x, y in FL_.STAIR.values() for sg in (1, -1)]; SH = [(n, k, b, sorted(st)) for n, k, b, lo, hi, st in geom.shafts()]; bad = {}; own = {}
    for r in runs:
        d = r.get('d') or max(r['w'], r['h'])
        for a, b in zip(r['pts'], r['pts'][1:]):
            l = LineString([a[:2], b[:2]]) if math.dist(a[:2], b[:2]) > .001 else Point(a[:2]); g = l.buffer(d/2)
            for n, k, bx, st in SH:
                h = g.intersection(bx.buffer(-.005)); lo = min(a[2], b[2])-d/2; hi = max(a[2], b[2])+d/2
                if h.is_empty or hi < st[0] or lo > st[-1]+(2.2 if k == 'stair' else 3.6): continue
                if any(h.distance(o) < .001 and h.difference(o.buffer(.45)).area < 1e-4 for o in ok): own[r['tag']] = n; continue
                y0, y1 = bx.bounds[1], bx.bounds[3]; end = h.bounds[3] <= y0+1. if n in geom.TURN else h.bounds[1] >= y1-1.          # at the door end the landings are the floors, 4 m apart; elsewhere flights and half landings, 2 m apart
                v = lo-st[-1] if lo >= st[-1] else (lo-st[0]) % (4. if end else 2.)
                if k != 'stair' or v < 2.2: bad[r['tag'], n, k] = min(bad.get((r['tag'], n, k), 9.), max(v, 0.))
    return bad, own
def at_doors(runs):
    """[(tag, deck, door)] upright pipes within the width of a door opening plus 0.1 m, up to 1 m in front of it"""
    bad = set(); from shapely.geometry import Polygon
    U = [(r['tag'], r.get('d') or max(r['w'], r['h']), a, b) for r in runs for a, b in zip(r['pts'], r['pts'][1:]) if abs(a[2]-b[2]) > .3 and math.dist(a[:2], b[:2]) < .001]
    for z, d in DK.items():
        V = [u for u in U if max(u[2][2], u[3][2]) > z+.3 and min(u[2][2], u[3][2]) < z+2.]
        for q in d.doors:
            p = q['p']; e = q['poly'].bounds if q.get('poly') is not None else None; n = q.get('n'); n = (float(n[0]), float(n[1])) if n is not None else ((1., 0.) if d.hall.contains(Point(p[0]+.3, p[1])) != d.hall.contains(Point(p[0]-.3, p[1])) else (0., 1.)); w = q['w']/2+.1
            g = Polygon([(p[0]-n[1]*i*w+n[0]*j, p[1]+n[0]*i*w+n[1]*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); [bad.add((t, d.no, q.get('label', '')[:20], round(float(p[0]), 1), round(float(p[1]), 1))) for t, dd, a, b in V if math.dist(a[:2], p[:2]) < 3 and Point(a[:2]).buffer(dd/2).intersects(g)]
    return sorted(bad)
def safe_ways():
    """the check of both sets, from the files"""
    import json; from plumb_kit import HERE; R = [r for s in 'PF' for r in json.load(open(f'{HERE}/routes/{s}.json'))]; bad, own = in_stairs(R); D = at_doors(R); X['own'] = own
    FC.check(not bad, 'No pipe of plumbing or fire protection crosses a stair or lift shaft below 2.2 m over a landing or flight', 'yes' if not bad else str(bad)); FC.check(not D, 'No upright pipe stands within a door opening and 0.1 m beside it', 'yes' if not D else str(D[:12]))
def pipes(s, X):
    for t, dn, P in _runs(X): s.put('F', NM, t, P, od('spr', dn))
def lay(X):
    """pressure at the last head and hose, valves, devices"""
    hz = FC.hazen; pid = FC.pid; S = X['sup']; v = S['prv2']; q38 = X['dk'][38]; H = sorted(q38['hall']); R = X['late'] = {}
    q38['zv'] = [z for z in q38['zv'] if 'late' not in z]; X['dk'][1]['zv'] = []; k = len(q38['zv'])
    def corridor(p0, z, hs, L100, Lf, y, x0, hose, area):
        """p0 bar in the main at the height of the pipe, L100 m of DN 100 or 200 before, Lf m of DN 65 to the corridor, heads left and right of x0"""
        n = len(hs); qh = max(FC.HZ['LH'].density*area/n, FC.KF['LH']*.5**.5)*1.1; Q = n*qh; far = 0.
        for side in ([h for h in hs if h[0] <= x0], [h for h in hs if h[0] > x0]):
            side = sorted(side, key=lambda h: abs(h[0]-x0)); x, d = x0, 0.
            for i, h in enumerate(side): d += hz((len(side)-i)*qh+hose, pid(65))*abs(h[0]-x)*1.4; x = h[0]
            far = max(far, d)
        return Q, (max(FC.HZ['LH'].density*area/n, FC.KF['LH']*.5**.5)/FC.KF['LH'])**2, p0-hz(Q+hose, pid(100))*L100*1.3-hz(Q+hose, pid(65))*Lf*1.3-.35-far
    A = DK[-60].hall.area; aft, fwd = [h for h in H if h[1] < 200], [h for h in H if h[1] > 200]; Aa = 42.6*2.6+2*1.9*2.6-10; pz = v['out']+(v['z']-(-60+3.66))*BAR; g = [g_.area for g_ in sorted(getattr(DK[-60].hall, 'geoms', [DK[-60].hall]), key=lambda g_: g_.bounds[1])]
    for key, tag, p, hs, L1, Lf, x0, hose, a, nm in (('aft', f'ZV-38-{k+1}', (AX, 182.545), aft, 45, 12, AX, HOSE_Q, g[0], 'aft corridor'), ('fwd', f'ZV-38-{k+2}', (FX, 248.15), fwd, 80, 13, FX, 0., g[-1], 'forward corridor')):
        Q, need, left = corridor(pz, 0, hs, L1, Lf, 0, x0, hose, a); R[key] = dict(tag=tag, p=p, dn=65, Q=Q, need=need, left=left, n=len(hs), name=nm, area=a, dry=False); q38['Z'][nm] = dict(area=a, eh=0., rooms=[], block='fwd', cut=[])
        FC.check(left >= need, f'Deck 38, {nm}: bar at the last sprinkler'+(' with a hose open' if hose else '')+f', at least {need:.1f}', f'{left:.1f}, DN 65, {Q:.0f} L/min')
    ph = v['out']+(v['z']-(-60+FHZ))*BAR; h1 = ph-hz(HOSE_Q, pid(100))*45*1.3-hz(HOSE_Q, pid(65))*12*1.3-hz(HOSE_Q, pid(40))*9*1.4-.35; R['aft']['hose'] = h1; FC.check(h1 >= HOSE_P, 'FH-38-1: bar at the hose, at least 4.5', f'{h1:.1f}')
    for i, (sg, b) in enumerate(((1, 'A'), (-1, 'B'))):
        L = BY_-182.6+1.5+236-BY_; Q = 2*HOSE_Q; lp = ph-hz(Q, pid(100))*75*1.3-hz(Q, pid(BD))*(L-38)*1.3-hz(HOSE_Q, pid(BD))*38*1.3-hz(HOSE_Q, pid(40))*9.6*1.4-.45; V = (L*math.pi*(pid(BD)/2)**2+2*9.6*math.pi*(pid(40)/2)**2)/1000; t = f'ZV-38-{k+3+i}'
        R['bay '+b] = dict(tag=t, p=(sg*BX, 184.0), dn=BD, Q=Q, left=lp, V=V, t=V/HOSE_Q*60, name=f'hoses of bay {b}', dry=True); FC.check(lp >= HOSE_P, f'Bay {b}: bar at the last hose with both open, at least 4.5', f'{lp:.1f}, DN {BD}')
    z1 = 88+3.66; f = S['fwd']; pt = f['p']-(z1-S['z0'])*BAR; H1 = sorted(X['dk'][1]['hall']); a1 = DK[88].hall.area; Q, need, left = corridor(pt-hz(1000, pid(200))*60, 0, H1, 15, 14, 0, S1[0], HOSE_Q, a1); h1 = f['p']-(88+FHZ-S['z0'])*BAR-hz(HOSE_Q*2, pid(200))*60-hz(2*HOSE_Q, pid(100))*15*1.3-hz(2*HOSE_Q, pid(65))*14*1.3-hz(HOSE_Q, pid(65))*7*1.3-hz(HOSE_Q, pid(40))*4*1.4-.35
    R['d1'] = dict(tag='ZV-01-1', p=S1, dn=65, Q=Q, need=need, left=left, hose=h1, n=len(H1), name='corridor', area=a1, dry=False); FC.check(left >= need, f'Deck 1, corridor: bar at the last sprinkler with a hose open, at least {need:.1f}', f'{left:.1f}, DN 65, {Q:.0f} L/min')          # hose: what FH-01-1 and 4 would have; they get no pipe here, open point
    p24 = S['prv']['out']+(S['prv']['z']+1.06)*BAR; Q3 = 3*62.; R['d24'] = dict(left=p24-hz(2000, pid(150))*120*1.3-hz(Q3, pid(65))*15*1.4-1., Q=Q3); FC.check(R['d24']['left'] >= .6, 'Deck 24, x 30: bar at the last of the three heads, at least 0.6', f"{R['d24']['left']:.1f}")
    for key, r in R.items():
        if key == 'd24': continue
        no = 1 if key == 'd1' else 38; z = dict(p=r['p'], edge=(r['p'], r['p']), a='main of deck 3' if no == 1 else 'main of deck 36', b=r['name'], room='corridor' if no == 1 else 'corridor, deck 36', dn=r['dn'], block='fwd', late=key, tag=r['tag']); X['dk'][no]['zv'].append(z); P = X['panel'][no, 'fwd']
        for kd, o_, m in (('WF', -.4, 'flow switch'), ('TS', .4, 'position'), ('CM', 0., 'motor')): P['n'] += 1; X['dev'].append(d_ := dict(tag=f'FA-{no:02d}-1-{P["n"]:03d}', kind=kd, x=float(r['p'][0]+(o_ if key != 'd1' else o_-.8)), y=float(r['p'][1]+(.0 if abs(r['p'][0]) > 30 or key == 'd1' else .3)), room=z['room'], deck=no, block='fwd', extra=f'{m} of {r["tag"]}')); X['dk'][no]['dev'].append(d_)
def loads():
    """rows of loads_F.csv for concepts without a pump of their own in the schedule: spray booster of the upper engine plant, air compressors of the dry pipes of the hangar. The hall fire pumps stand in Electrical as DLP-24-1 and 2, so they are not repeated"""
    import halls, fire_halls as FH_; u = FH_.Q5['up']; pl = halls.PLANT['up'][0]; r = X['late']; V = (X['dry']['V']+r['bay A']['V'])/1000; p = 1.4; ratio = 1+p/1.013; q = V*p/1.013/30/60          # m3 of the largest grid and its hoses, bar held in it, m3/s of free air to fill it in 30 min
    kw = q*101300*3.5*(ratio**.2857-1)/.45/1000; k = next(m for m in (.55, .75, 1.1, 1.5, 2.2, 3., 4.) if m >= kw*1.15); X['air'] = dict(V=V, p=p, q=q*60000, kw=k, need=kw); FC.check(k <= 4, 'Hangar: motor that fills the largest dry grid with air in 30 min, kW', f'{k} for {V:.1f} m3')
    n15 = int(round((92-pl)/4)); w = u['kw']; return [('SBP-15-1', 'Spray booster, upper engine plant (concept)', '', n15, round(w), 480, 3, 'life safety', 'A', 'yes'), ('SBP-15-2', 'Spray booster, upper engine plant (concept) (standby)', '', n15, round(w), 480, 3, 'life safety', 'B', 'yes'), ('DPC-36-1', 'Air compressor, dry pipes of the hangar', '36HV01', 36, k, 480, 3, 'life safety', 'A', 'yes'), ('DPC-36-2', 'Air compressor, dry pipes of the hangar (standby)', '36HV01', 36, k, 480, 3, 'life safety', 'B', 'yes')]
def points():
    """open points of these pipes"""
    r = X['late']; ST = {'Engine': 'L', 'Prow_P': 'HP', 'Prow_S': 'HS', 'Store_P': 'KP', 'Store_S': 'KS', 'Side_P': 'EP', 'Side_S': 'ES'}; names = ', '.join(sorted({ST.get(v, v) for v in X['own'].values()}))
    return [('Hangar: main pipe to the bay grids', 'The grids of bays A and B have no pipe from the riser in 36HV01 in the 3D model. The calculation takes 35 m of DN 150; the way to the outer end of bay A is about 75 m.', 'Fire'), ('Fire pipes in stairs feed other rooms', f'Stairs {names}. NFPA 101 lets a stair hold only what serves the stair: to be checked against NFPA 101, or a shaft of their own.', 'Fire, Architect, lead'),
        ('Hose stations FH-01-1 to 4', f"No pipe in the model. FH-01-1 and 4 could hang on SP-01, but with both open only {r['d1']['hose']:.1f} bar are left, 4.5 needed.", 'Fire'), ('Hoses in the hangar bays', f"Dry pipe DN 100, {r['bay A']['V']:,.0f} L in each bay, full after about {r['bay A']['t']:.0f} s with one hose. With both open {r['bay A']['left']:.2f} bar are left, 4.5 needed: no reserve.", 'Fire')]
def draw(s, ax, pl, no, t2, k):
    from fire_plan import RED
    pre = {1: ('SP-01',), 38: ('SP-38',)}.get(no, ()); lost = 0
    for t, dn, P in _runs(X):
        if t.startswith(pre) if pre else (no == 24 and t == 'SP-24'):
            G = [p[:2] for i, p in enumerate(P) if i == 0 or math.dist(p[:2], P[i-1][:2]) > .02]; len(G) > 1 and line(ax, [t2(p) for p in G], RED, .4 if dn > 50 else .25, 6, (0, (5, 2.5)) if 'hoses' in t else '-')
    if no == 24: [line(ax, [t2((28.70, h[1])), t2(h)], RED, .13, 6) for h in X['dk'][24]['hall'] if abs(h[0]-30) < .1 and 236 < h[1] < 247]
    if no not in (1, 38): return
    for key, r in X['late'].items():
        if no == 1 or key in ('d1', 'd24'): continue
        ax.plot(*t2(r['p']), marker='D', ms=4.6, c='#ffd23f', mec=RED, mew=.9, zorder=9.7); pl.mark(t2(r['p']), 1.2); pl.put(pl.around(t2(r['p']), (3, 4.5, 6, 8, 11, 14, 18, 23)), r['tag'], 2.0, INK, lead=t2(r['p'])) or print('NO ROOM FOR', no, r['tag'])
X = {}
