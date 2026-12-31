"""Last feeds: corridors of deck 38, dry hose pipes of the hangar bays, corridor of deck 1, three heads on deck 24. All hang on mains that are there. lay(X): size, pressure, valves; pipes(s, X): 3D; draw(): on the plans"""
import math
import fire_calc as FC
from plumb_kit import *
from plumb_draw import *
BAR = .0979; HOSE_Q, HOSE_P, BD, HD, D1, HD1 = 379., 4.5, 100, 50, 100, 50; NM = 'sprinkler'
AX, FX, S1, X1, Y1 = -4.8, -7.2, (5.85, 200.22), 5.4, 200.78          # x of the drops aft and forward, between two deck beams; corner of the corridor of deck 1
BX, BY_, FHZ, BW, BH2 = 30.0, 186.15, 1.2, 8.25, 230.                 # hose pipe of a bay: x where it leaves the main of deck 36, y at the end wall, height of a hose valve; x along the inner wall and y of the second hose there. No pipe at the outer side: it is the open mouth of the bay
MOUTH = ((186., 41.6), (205., 39.7), (215., 38.7), (230., 37.2), (246., 35.6), (248., 35.4))          # y and |x| of the edge of the hull at the mouth (3D model, set A)
def edge(y):
    for (a, u), (b, v) in zip(MOUTH, MOUTH[1:]):
        if y <= b: return u+(v-u)*(y-a)/(b-a)
    return MOUTH[-1][1]
LAST = 1.          # m from the edge to the last sprinkler of a branch
def trim(m):
    """branches of a bay end 1.0 m inside the slanted edge; heads outside of the cross pipe stand evenly, at most 2.85 m apart, the last one at most 1.45 m from the edge"""
    sg = 1 if m['heads'][0][0] > 0 else -1; H = m['heads']; key = lambda p: (round(p[0], 2), round(p[1], 2)); move, gone = {}, set(); rows = {}
    for h in H: rows.setdefault(round(h[1], 2), []).append(h)
    for y, L in rows.items():
        c = abs(m['pipes'][0][1][0]); L = sorted((h for h in L if abs(h[0]) > c+.05), key=lambda h: abs(h[0])); a, lim = abs(L[0][0]), edge(y)-LAST; n = min(len(L)-1, math.ceil((lim-.3-a)/2.85)); st = min(2.85, (lim-a)/n); drop = L[n+1:]
        for k, h in enumerate(L[:n+1]): move[key(h)] = a+st*k
        gone |= {key(h) for h in drop}
    f = lambda p: (sg*move[key(p)], *p[1:]) if key(p) in move else tuple(p); up = {key(q): k for k, (p, q, n) in enumerate(m['pipes'])}; P = [list(e) for e in m['pipes']]
    for h in gone:
        k = up[h]
        while k is not None: P[k][2] -= 1; k = up.get(key(P[k][0]))
    m['pipes'] = [(f(p), f(q), n) for p, q, n in P if n > 0 and key(q) not in gone]; rows = {}
    for h in H:
        if key(h) not in gone: rows.setdefault(round(h[1], 2), []).append(f(h))
    pitch = sorted(rows)[1]-sorted(rows)[0]; m['heads'] = []
    for y, L in rows.items():
        L = sorted(L, key=lambda h: abs(h[0])); X_ = [abs(h[0]) for h in L]; b = [8.]+[(u+v)/2 for u, v in zip(X_, X_[1:])]+[edge(y)]; m['heads'] += [(h[0], h[1], (v-u)*pitch) for h, u, v in zip(L, b, b[1:])]
    gap = max(edge(y)-max(abs(h[0]) for h in L) for y, L in rows.items()); FC.check(max(h[2] for h in m['heads']) <= 9.36 and gap <= 1.5, 'Hangar bay: floor per sprinkler, m2 at most 9.3, and m from the last one to the edge, at most 1.5', f"{max(h[2] for h in m['heads']):.1f}, {gap:.2f}")
XH, YA, YB, ZH, YG = -7.0, 197.975, 197.075, -50.9, 218.823          # header in 36HV01 behind the wall: x, y of the valves of bays A and B, height; y where a main meets the cross pipe of its grid, between two branches
ZG = {'A': -42.6, 'B': -42.15}; GX = {'A': 8.4, 'B': -8.4}; GR = {'A': '38HS01', 'B': '38HP01'}          # height of a grid, x of its main at the bay wall, room
FE = (.85, 200.30), (-3.2, 202.6)          # FH-01-1 and FH-01-4: pipe of the first clear of the speaker cable, the second at the wall beside the door of the Bridge, not in the middle of the corridor
ELB = {40: 1.2, 50: 1.5, 65: 1.8, 80: 2.1, 100: 3.0, 125: 3.7, 150: 4.3, 200: 5.5}; TEE = {40: 2.4, 50: 3.0, 65: 3.7, 80: 4.6, 100: 6.1, 125: 7.6, 150: 9.1, 200: 10.7}; PRE = 9.          # m of pipe that lose as much as an elbow, a tee, a preaction valve
plen = lambda P: sum(math.dist(a, b) for a, b in zip(P, P[1:])); bends = lambda P: len(P)-2
def grid_ways():
    """header in 36HV01 and the mains of the two bay grids. Bay B: up in the riser rooms, through the bay wall, along it. Bay A: over the ceiling of deck 35 to the other side"""
    h = [(-6.42, 195.53, ZH), (XH, 195.53, ZH), (XH, YA, ZH)]; a, b = ZG['A'], ZG['B']
    return dict(head=h, A=[(XH, YA, ZH), (XH, YA, a), (XH, 200.15, a), (GX['A'], 200.15, a), (GX['A'], YG, a)], B=[(XH, YB, ZH), (XH, YB, b), (GX['B'], YB, b), (GX['B'], YG, b)])
def grids(X):
    """the mains enter each grid on the inner side of its bay, half way between two branches"""
    for b, i in GR.items():
        m = X['dk'][38]['rooms'][i]
        if m.get('late'): continue
        trim(m)
        c = m['pipes'][0][1]; n = m['pipes'][0][2]; st = (GX[b], YG); k = next(j for j, (p, q, _) in enumerate(m['pipes']) if p == c and abs(q[0]-c[0]) < .01 and q[1] > c[1]); p, q, nk = m['pipes'][k]; j = (c[0], YG); m['pipes'] = [(st, j, n), (j, p, n-nk), (j, q, nk)]+[e for e in m['pipes'][1:] if e != (p, q, nk)]; m['start'] = st; m['late'] = True
def way_loss(b, Q, dn=150):
    """bar from the riser to the grid at Q L/min: rough dry pipe (C 100), fittings one by one"""
    W = grid_ways(); f = lambda P, d, e: FC.hazen(Q, FC.pid(d))*(plen(P)*FC.DRY+e); return f(W['head'], 200, TEE[200]+2*ELB[200])+f(W[b], dn, TEE[dn]+bends(W[b])*ELB[dn]+ELB[dn]+PRE)
def hangar(X, more=1.):
    """the bay of fire_calc.hangar() with the real way from the riser in place of 35 m"""
    w = FC.hangar(X, more); W = grid_ways(); old = 35*1.4*FC.DRY; L = plen(W['A']); w['way'] = way_loss('A', w['tot']); w['wayL'] = plen(W['head']), L, plen(W['B']); w['P'] += w['way']-FC.hazen(w['tot'], FC.pid(150))*old; e = w['E'][0]; w['E'][0] = (*e[:3], w['way']/FC.hazen(w['tot'], FC.pid(150))); return w
def recalc(X):
    """puts the bay with its real pipes into the list of design areas"""
    S = X['sup']; v = S['prv2']; f = S['fwd']; o = next(q for q in X['hyd'] if q['deck'] == 38); w = hangar(X); w['Qt'] = w['Q']+w['hose']; w['vol'] = w['Qt']*w['mins']/1000; w['riser'], w['elev'] = FC.hazen(w['Qt'], FC.pid(200))*(abs(w['z']+3.-S['z0'])+30)*1.3+.35, (w['z']+3.-S['z0'])*BAR; w['pump'] = w['P']+w['riser']+w['elev']; w['have'] = f['p']*(FC.CURVE[0]-FC.CURVE[1]*(w['Qt']/f['rated'])**2); w['ok'] = w['have']-w['pump']; w['behind'] = v['out']+(v['z']-w['z']-3.2)*BAR-FC.hazen(w['Qt'], FC.pid(200))*abs(v['z']-w['z']-3.2)*1.3-.1
    FC.check(w['ok'] >= 0, 'Hangar bay A with its real pipe: fire pump, bar', f"{w['have']:.1f} of {w['pump']:.1f}"); FC.check(w['behind'] >= w['P'], f"Hangar bay A with its real pipe, {w['wayL'][1]:.0f} m DN 150 to the grid: bar behind PRV-F-35, at least {w['P']:.2f}", f"{w['behind']:.2f}"); FC.check(way_loss('B', w['tot']) <= w['way'], 'The way to bay B loses less than the one to bay A, bar', f"{way_loss('B', w['tot']):.2f} <= {w['way']:.2f}")
    X['hyd'][next(i for i, q in enumerate(X['hyd']) if q is o)] = X['hangar'] = w
    for b in ('fwd',):
        for k in ('worst', 'big'):
            if S[b][k] is o: S[b][k] = w
def _runs(X):
    """(tag, DN, points)"""
    q = X['dk'][38]; top = -60+3.66; z36 = -49.08; H = sorted(X['dk'][38]['hall']); aft = [h for h in H if h[1] < 200]; fwd = [h for h in H if h[1] > 200]; fh = q['hose'][0]; o = []
    ya, yf = aft[0][1], fwd[0][1]
    o.append(('SP-38 aft corridor', 65, [(AX, 182.6, z36), (AX, 182.545, z36), (AX, 182.545, top), (AX, ya, top)])); o.append(('SP-38 aft corridor', 65, [(aft[0][0], ya, top), (aft[-1][0], ya, top)])); o.append(('SP-38 aft corridor', 40, [(fh[0], ya, top), (fh[0], 182.67, top), (fh[0], 182.67, -60+FHZ)]))
    o.append(('SP-38 forward corridor', 65, [(FX, 247.95, z36), (FX, 247.95, -49.2), (FX, 248.15, -49.2), (FX, 248.15, -52.6), (FX, 248.82, -52.6), (FX, 248.82, top), (FX, yf, top)])); o.append(('SP-38 forward corridor', 65, [(fwd[0][0], yf, top), (fwd[-1][0], yf, top)]))
    for sg, b in ((1, 'A'), (-1, 'B')):
        P = sorted((p for p in q['hose'][1:] if p[0]*sg > 0), key=lambda p: p[1]); w = sg*BW; t = f'SP-38 hoses of bay {b}'; o.append((t, BD, [(sg*BX, 182.6, z36), (sg*BX, 182.6, -49.2), (sg*BX, BY_, -49.2), (w, BY_, -49.2), (w, BH2, -49.2)])); o += [(t, HD, [(float(p[0]), float(p[1]), -49.2), (float(p[0]), float(p[1]), -60+FHZ)]) for p in P]
    x, y = S1; h = 88+3.66; E1 = sorted(X['dk'][1]['hall']); y1 = E1[0][1]
    W = grid_ways(); o.append(('SP-38 header', 200, W['head'])); o += [(f'SP-38 main of bay {b}', 150, W[b]) for b in 'AB']
    zt, zh, yh, xb = 88.6, 91.5, y+.24, 17.1; f2, f3 = (tuple(map(float, p)) for p in sorted(X['dk'][1]['hose'][1:3], key=lambda p: p[1])); e1, e4 = FE; t = 'SP-01 hoses'          # hose pipe: leaves the feed below ZV-01-1
    o.append(('SP-01 corridor', 100, [(X1, 200.19, 82.92), (X1, 200.19, 83.13), (X1, Y1, 83.13), (X1, Y1, 85.), (x, Y1, 85.), (x, y, 85.), (x, y, zt)])); o.append(('SP-01 corridor', 65, [(x, y, zt), (x, y, h), (x, y1, h)])); o.append(('SP-01 corridor', 65, [(E1[0][0], y1, h), (x, y1, h)]))
    o.append((t, D1, [(x, y, zt), (x, yh, zt), (x, yh, zh), (x, 204., zh), (xb, 204., zh), (xb, f3[1], zh)])); o.append((t, HD1, [(xb, f3[1], zh), (f3[0], f3[1], zh), (*f3, 88+FHZ)] if abs(f3[0]-xb) > .02 else [(xb, f3[1], zh), (xb, f3[1], 88+FHZ)])); o.append((t, HD1, [(xb, f2[1], zh), (*f2, zh), (*f2, 88+FHZ)]))
    o.append((t, D1, [(x, yh, zh), (e4[0], yh, zh)])); o.append((t, HD1, [(e4[0], yh, zh), (*e4, zh), (*e4, 88+FHZ)])); o.append((t, HD1, [(e1[0], yh, zh), (*e1, zh), (*e1, 88+FHZ)]))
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
        elif t == 'SP-13TC06':                                 # straight on into the room between two deck beams, not aside to x -14.756 through the beam there
            if P[0][:2] == P[1][:2] == (X06, 199.98) and P[-1][0] < -14.7: continue
            if P[0][:2] == P[1][:2] == (-14.756, 199.85): P = [(X06, 199.98, 43.538), (X06, 199.98, 43.47), (X06, 193.76, 43.47)]
            elif abs(P[0][1]-193.76) < .01 and abs(P[0][0]+14.756) < .01: P = [(X06 if abs(p[0]+14.756) < .01 else p[0], *p[1:]) for p in P]
        elif t == 'SP-04RC15':
            if abs(P[-1][0]+12.751) < .01 and abs(P[0][1]+353.438) < .01: P = P if P[0][1] < -356 else None
            elif abs(P[0][0]+8.572) < .01 and abs(P[0][1]+356.962) < .01: r = {**r, 'd': od('spr', 32)}
        if P is None: r = {**r, 'd': od('spr', 25)}; y = -356.962; P = [(-11.94, y, 79.678), (-12.4, y, 79.678), (-12.4, y, 79.494), (-12.751, y, 79.494), (-12.751, -353.438, 79.494)]
        out.append({**r, 'pts': [[round(float(v), 3) for v in p] for p in P]})
    return out
CROSS13, X06 = 178.3, -13.956
def mend_rooms(X):
    """the same in the pipes of the calculation, from which the plans are drawn"""
    m = X['dk'][13]['rooms']['13TC03']; f = lambda p: (p[0], CROSS13 if abs(p[1]-177.82) < .01 else p[1]); m['pipes'] = [(f(a), f(b), n) for a, b, n in m['pipes']]
    for h in m['heads']:                                       # three heads that hung on the cross main hang on the branch below it now
        k = next((k for k, (a, b, n) in enumerate(m['pipes']) if abs(a[0]-b[0]) < .01 and abs(h[0]-a[0]) < .01 and b[1]+.01 < h[1] < a[1]-.01 and a[1] == CROSS13), None)
        if k is not None: a, b, n = m['pipes'][k]; m['pipes'][k:k+1] = [(a, (a[0], h[1]), n+1), ((a[0], h[1]), b, n)]
    m = X['dk'][13]['rooms']['13TC06']; f = lambda p: (X06 if abs(p[0]+14.756) < .01 else p[0], p[1]); m['pipes'] = [(f(a), f(b), n) for a, b, n in m['pipes']]; m['start'] = f(m['start'])
    m = X['dk'][4]['rooms']['04RC15']; o = []; c = (-12.750592948717948, -356.9625)
    for a, b, n in m['pipes']:
        if b[0] < -12.7 and abs(a[1]+353.4375) < .01: o += [((-11.940372596153846, -356.9625), c, 1), (c, b, 1)]; continue
        n += abs(b[1]+356.9625) < .01 and b[0] < -8.; n += abs(a[1]+356.398) < .01 and abs(b[1]+356.9625) < .01; n -= abs(b[1]+353.4375) < .01 and (abs(a[1]+356.398) < .01 or b[0] < -7.); o.append((a, b, int(n)))
    if not m.get('mended'): m['pipes'] = o; m['mended'] = True
    for no, i in ((13, '13TC03'), (13, '13TC06'), (4, '04RC15')): again(X, no, i)
def again(X, no, i):
    """network calculation of a design area that starts in this room, with its pipes as they are now"""
    from sheet import DK as D; import plumb_calc as PC; FC.DECK_Z.update({D[z].no: z for z in D}); q = X['dk'][no]; all_ = q['rooms']; h = all_[i]['haz']; b = PC.blk(i); o = next(w for w in X['hyd'] if w['deck'] == no and w['block'] == b and w['haz'] == h); k = len(CHECKS)
    R.net(q['z']); old = R.door_point; r_ = by_id()[i]; d0 = old(r_); H = max(all_[i]['heads'], key=lambda p: math.dist(p[:2], d0)); far = (d0[0]+(d0[0]-H[0])*500, d0[1]+(d0[1]-H[1])*500)
    R.door_point = lambda r: far if r.id == i else old(r)                       # makes remote() start at the last head of this room and not of the farthest one
    try: w = FC.remote(X, no, b, h)
    finally: R.door_point = old
    del CHECKS[k:]; f = X['sup'][b]; Qt = w['Q']+w['hose']; w['pump'] = w['P']+(o['riser']-.35)*(Qt/o['Qt'])**1.85+.35+o['elev']; w['have'] = f['p']*(FC.CURVE[0]-FC.CURVE[1]*(Qt/f['rated'])**2); w['vol'] = Qt*w['mins']/1000; X.setdefault('again', {})[i] = w
    FC.check(w['pump'] <= w['have'] and Qt <= 1.5*f['rated'], f'Room {i}, whose pipes were moved, calculated again: bar at the pump, at most {w["have"]:.1f}', f"{w['pump']:.1f}, {Qt:,.0f} L/min")
BEAMS = {'10TS01': 55.425, '06TK04': 71.425}          # rooms under the dishes, S-152: lower edge of the beams 550 deep under the 25 mm roof
def under_beams(runs):
    """sprinkler pipes of the rooms under the dishes go under the new roof beams: 20 mm of air"""
    n = 0
    for r in runs:
        i = r['tag'][3:]; e = BEAMS.get(i) if r['tag'].startswith('SP-') else None
        if not e: continue
        top = round(e-.02-r['d']/2, 3); r['pts'] = [tuple([*p[:2], min(p[2], top)]) for p in r['pts']]; r['pts'] = [p for k, p in enumerate(r['pts']) if k == 0 or math.dist(p, r['pts'][k-1]) > .001]; n += 1
    FC.check(all(max(p[2] for p in r['pts'])+r['d']/2 <= BEAMS[r['tag'][3:]]-.015 for r in runs if r['tag'][3:] in BEAMS and r['tag'].startswith('SP-')), 'Rooms under the dishes: sprinkler pipes hang under the new roof beams of S-152', n)
def in_stairs(runs):
    """[(tag, stairs or lift, least height over a landing or flight)] pipes of plumbing and fire protection inside a shaft of a stair or lift; a pipe that stands in the corner of its stair is no fault (STAIR in fire_lobby.py)"""
    import fire_lobby as FL_, geom; ok = [Point(sg*x, y).buffer(.15) for x, y in FL_.STAIR.values() for sg in (1, -1)]; SH = [(n, k, b, sorted(z for z in st if k == 'stair' or z > -60)) for n, k, b, lo, hi, st in geom.shafts()]          # the lifts end at deck 36
    bad = {}; own = {}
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
    grids(X); recalc(X); hz = FC.hazen; pid = FC.pid; S = X['sup']; v = S['prv2']; h_ = X['dk'][1]['hose']; h_[0], h_[3] = (.85, float(h_[0][1])), FE[1]
    q38 = X['dk'][38]; H = sorted(q38['hall']); R = X['late'] = {}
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
        L = BY_-182.6+BX-BW+BH2-BY_; Q = 2*HOSE_Q; lp = ph-hz(Q, pid(100))*75*1.3-hz(Q, pid(BD))*(BY_-182.6)*1.3-hz(HOSE_Q, pid(BD))*(L-BY_+182.6)*1.3-hz(HOSE_Q, pid(HD))*9.6*1.4-.45; V = (L*math.pi*(pid(BD)/2)**2+2*9.6*math.pi*(pid(HD)/2)**2)/1000; t = f'ZV-38-{k+3+i}'
        R['bay '+b] = dict(tag=t, p=(sg*BX, 184.0), dn=BD, Q=Q, left=lp, V=V, t=V/HOSE_Q*60, name=f'hoses of bay {b}', dry=True); FC.check(lp >= HOSE_P, f'Bay {b}: bar at the last hose with both open, at least 4.5', f'{lp:.2f}, DN {BD}, drops DN {HD}')
    z1 = 88+3.66; f = S['fwd']; pt = f['p']-(z1-S['z0'])*BAR; H1 = sorted(X['dk'][1]['hall']); a1 = DK[88].hall.area; Q, need, left = corridor(pt-hz(1000, pid(200))*60, 0, H1, 22, 6, 0, S1[0], HOSE_Q, a1)
    J = [(dn, P) for t, dn, P in _runs(X) if t == 'SP-01 hoses']; up = next(P for t, dn, P in _runs(X) if t == 'SP-01 corridor' and dn == 100); los = lambda q, dn, L, e=0.: hz(q, pid(dn))*(L+e); two = 2*HOSE_Q; mP = J[0][1]; at = plen(mP)-abs(mP[-1][1]-J[2][1][0][1])          # two hoses open: the two of the Bridge, or the two of the corridor
    base = f['p']-(88+FHZ-S['z0'])*BAR-los(two, 200, 60, 20)-los(two, 100, 15+plen(up), 2*TEE[100]+bends(up)*ELB[100])-.35; far = base-los(two, D1, at, TEE[D1]+4*ELB[D1])-los(HOSE_Q, D1, plen(mP)-at, TEE[D1])-los(HOSE_Q, HD1, plen(J[1][1]), 2*ELB[HD1]); mid = base-los(two, D1, at, TEE[D1]+4*ELB[D1])-los(HOSE_Q, HD1, plen(J[2][1]), TEE[HD1]+2*ELB[HD1]); w4 = base-los(two, D1, 3.2, TEE[D1]+3*ELB[D1])-los(two, D1, plen(J[3][1]), TEE[D1])-los(HOSE_Q, HD1, plen(J[4][1]), 3*ELB[HD1]); h1 = min(far, mid, w4); real = h1+f['p']*(FC.CURVE[0]-FC.CURVE[1]*(two/f['rated'])**2-1)          # real: the pump gives more than its rated pressure at this small flow
    FC.check(h1 >= HOSE_P+.2, 'Deck 1: bar at the hoses FH-01-1 to 4 with two open and the pump at its rated pressure, at least 4.5 and 0.2 in reserve', f'{h1:.2f}, DN {D1}; {real:.1f} on the pump curve')
    R['d1'] = dict(tag='ZV-01-1', p=S1, dn=65, Q=Q, need=need, left=left, hose=h1, real=real, n=len(H1), name='corridor', area=a1, dry=False); FC.check(left >= need, f'Deck 1, corridor: bar at the last sprinkler with a hose open, at least {need:.1f}', f'{left:.1f}, DN 65, {Q:.0f} L/min')
    p24 = S['prv']['out']+(S['prv']['z']+1.06)*BAR; Q3 = 3*62.; R['d24'] = dict(left=p24-hz(2000, pid(150))*120*1.3-hz(Q3, pid(65))*15*1.4-1., Q=Q3); FC.check(R['d24']['left'] >= .6, 'Deck 24, x 30: bar at the last of the three heads, at least 0.6', f"{R['d24']['left']:.1f}")
    for z in q38['zv']:
        if z.get('tag') in ('ZV-38-1', 'ZV-38-2'):
            o = z['p']; z['p'] = (XH, YA if z['tag'] == 'ZV-38-1' else YB); z['edge'] = (z['p'], z['p'])
            for d_ in X['dev']:
                if d_['extra'].endswith(' of '+z['tag']): d_['x'] += z['p'][0]-o[0]; d_['y'] += z['p'][1]-o[1]
    for key, r in R.items():
        if key == 'd24': continue
        no = 1 if key == 'd1' else 38; z = dict(p=r['p'], edge=(r['p'], r['p']), a='main of deck 3' if no == 1 else 'main of deck 36', b=r['name'], room='corridor' if no == 1 else 'corridor, deck 36', dn=r['dn'], block='fwd', late=key, tag=r['tag']); X['dk'][no]['zv'].append(z); P = X['panel'][no, 'fwd']
        for kd, o_, m in (('WF', -.4, 'flow switch'), ('TS', .4, 'position'), ('CM', 0., 'motor')): P['n'] += 1; X['dev'].append(d_ := dict(tag=f'FA-{no:02d}-1-{P["n"]:03d}', kind=kd, x=float(r['p'][0]+(o_ if key != 'd1' else o_-.8)), y=float(r['p'][1]+(.0 if abs(r['p'][0]) > 30 or key == 'd1' else .3)), room=z['room'], deck=no, block='fwd', extra=f'{m} of {r["tag"]}')); X['dk'][no]['dev'].append(d_)
def loads():
    """rows of loads_F.csv for concepts without a pump of their own in the schedule: air compressors of the dry pipes of the hangar. The booster SBP-15 of the upper engine plant is in fire_engine.py. The hall fire pumps FP-22-1 to 4 are fed by Electrical straight from the main switchgear and stand in loads_E.csv, so they are not repeated."""
    r = X['late']; V = (X['dry']['V']+r['bay A']['V'])/1000; p = 1.4; ratio = 1+p/1.013; q = V*p/1.013/30/60          # m3 of the largest grid and its hoses, bar held in it, m3/s of free air to fill it in 30 min
    kw = q*101300*3.5*(ratio**.2857-1)/.45/1000; k = next(m for m in (.55, .75, 1.1, 1.5, 2.2, 3., 4.) if m >= kw*1.15); X['air'] = dict(V=V, p=p, q=q*60000, kw=k, need=kw); FC.check(k <= 4, 'Hangar: motor that fills the largest dry grid with air in 30 min, kW', f'{k} for {V:.1f} m3')
    return [('DPC-36-1', 'Air compressor, dry pipes of the hangar', '36HV01', 36, k, 480, 3, 'life safety', 'A', 'yes'), ('DPC-36-2', 'Air compressor, dry pipes of the hangar (standby)', '36HV01', 36, k, 480, 3, 'life safety', 'B', 'yes')]
def points():
    """open points of these pipes"""
    r = X['late']; ST = {'Engine': 'L', 'Prow_P': 'HP', 'Prow_S': 'HS', 'Store_P': 'KP', 'Store_S': 'KS', 'Side_P': 'EP', 'Side_S': 'ES'}; names = ', '.join(sorted({ST.get(v, v) for v in X['own'].values()}))
    return [('Hangar: supports of the main to bay A', 'It crosses the closed space over the ceiling of deck 35. No steel is drawn there to hang it on, and no hatch to reach it.', 'Structural, Architect'), ('Fire pipes in stairs feed other rooms', f'Stairs {names}. NFPA 101 lets a stair hold only what serves the stair: to be checked against NFPA 101, or a shaft of their own.', 'Fire, Architect, lead'),
        ('Hoses in the hangar bays', f"Dry pipe DN 100, {r['bay A']['V']:,.0f} L in each bay, full after about {r['bay A']['t']:.0f} s with one hose. Two hoses open leave {r['bay A']['left']:.1f} bar, 4.5 needed.", 'Fire')]
def draw(s, ax, pl, no, t2, k):
    from fire_plan import RED
    pre = {1: ('SP-01',), 38: ('SP-38',), 36: ('SP-38 header',)}.get(no, ()); lost = 0
    for t, dn, P in _runs(X):
        if t.startswith(pre) if pre else (no == 24 and t == 'SP-24'):
            G = [p[:2] for i, p in enumerate(P) if i == 0 or math.dist(p[:2], P[i-1][:2]) > .02]; len(G) > 1 and line(ax, [t2(p) for p in G], RED, .4 if dn > 50 else .25, 6, (0, (5, 2.5)) if t.startswith(('SP-38 hoses', 'SP-38 main')) else '-')
    if no == 24: [line(ax, [t2((28.70, h[1])), t2(h)], RED, .13, 6) for h in X['dk'][24]['hall'] if abs(h[0]-30) < .1 and 236 < h[1] < 247]
    if no not in (1, 38): return
    for key, r in X['late'].items():
        if no == 1 or key in ('d1', 'd24'): continue
        ax.plot(*t2(r['p']), marker='D', ms=4.6, c='#ffd23f', mec=RED, mew=.9, zorder=9.7); pl.mark(t2(r['p']), 1.2); pl.put(pl.around(t2(r['p']), (3, 4.5, 6, 8, 11, 14, 18, 23)), r['tag'], 2.0, INK, lead=t2(r['p'])) or print('NO ROOM FOR', no, r['tag'])
X = {}
