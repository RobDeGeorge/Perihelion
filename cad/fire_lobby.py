"""Fire protection of the corridors that have no rooms or no riser of their own: heads, detectors, hose and manual stations, feeds through the stairs, pressures, 3D pipes and sheet F-215."""
import types
import plumb_types
from plumb_draw import *
import plumb_calc as PC, plumb_route as RT, fire_calc as FC, halls as HL
import route as R, networkx as nx
class _By:
    def __getitem__(s, i): return by_id()[i]
BY = _By()
X = None; BAR = .0979
STAIR = dict(H=(43.95, 361.15), K=(29.95, 332.65), E=(70.05, 219.35), L=(.50, -421.80), D=(9.90, -269.85))          # feed pipe in the corner of a stair, beside the door: |x|, y
Z_ = lambda no: 92.-4*no
def corner_node(d, g): return [(float(x), float(y)) for p, w, c in d.paths for x, y in p if g.buffer(-.2).contains(Point(x, y))]
def pieces():
    """[(deck no, polygon, way of feed, name, new?)]; new = the deck lists do not have it. Found by position"""
    out = []
    for z in sorted(DK, reverse=True):
        d = DK[z]
        if d.hall.is_empty: continue
        for g in sorted(getattr(d.hall, 'geoms', [d.hall]), key=lambda g: (round(abs(g.centroid.x)), g.centroid.x)):
            L_ = d.no > 6 and g.distance(Point(STAIR['L'])) < 1.
            if d.rooms and not L_: continue
            c = g.centroid; near = lambda k: any(g.distance(Point(s*STAIR[k][0], STAIR[k][1])) < 1.2 for s in (1, -1)); sd = 'starboard' if c.x > 0 else 'port'
            if L_: w, nm = 'L', 'corridor at stairs L' if d.no != 7 else 'aft corridor'
            elif near('E'): w, nm = 'E', f'end of stairs E, {sd}'
            elif near('H'): w, nm = 'H', f'corridor H to K, {sd}'
            elif near('K'): w, nm = 'K', f'corridor to the cold store, {sd}'
            elif near('D'): w, nm = 'D', 'landing of stairs Down'          # aft, beside the lifts; decks 17, 21, 32
            elif g.distance(Point(PC.rpos('FP', d.no))) < 6: w, nm = 'riser', 'lift lobby'
            else: w, nm = '', f'corridor at {c.x:.0f}, {c.y:.0f}'
            out.append((d.no, g, w, nm, not d.rooms))
    return out
def walk(g, step=.5):
    """grid of walking points in a corridor"""
    x0, y0, x1, y1 = g.bounds; N = {(i, j): (x0+.3+i*step, y0+.3+j*step) for i in range(int((x1-x0)/step)+1) for j in range(int((y1-y0)/step)+1)}; h = g.buffer(-.15); N = {k: p for k, p in N.items() if h.contains(Point(p))}; G = nx.Graph(); G.add_nodes_from(N)
    for (i, j) in N:
        for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if (i+a, j+b) in N: G.add_edge((i, j), (i+a, j+b), length=step*math.hypot(a, b))
    c = max(nx.connected_components(G), key=len); return G.subgraph(c).copy(), {k: N[k] for k in c}
def reach(G, N, S): I = {min(N, key=lambda k: math.dist(N[k], p)) for p in S}; D = nx.multi_source_dijkstra_path_length(G, I, weight='length'); return {k: D.get(k, 999.) for k in N}
def cover(G, N, S, lim, g):
    """adds places at the wall until every point is within lim m of one"""
    S = list(S)
    for _ in range(20):
        D = reach(G, N, S) if S else {k: 999. for k in N}; far = max(D, key=D.get)
        if D[far] <= lim: return S, D[far]
        if not S: F = nx.single_source_dijkstra_path_length(G, far, weight='length')
        else: F = nx.single_source_dijkstra_path_length(G, far, cutoff=lim-3, weight='length')
        k = min((k for k in F if g.exterior.distance(Point(N[k])) < .8), key=lambda k: abs(F[k]-(lim-3)) if S else F[k]); e = g.exterior; q = e.interpolate(e.project(Point(N[k]))); n = np.array(N[k])-(q.x, q.y); S.append((float(q.x+n[0]*.3), float(q.y+n[1]*.3)))
    return S, max(reach(G, N, S).values())
def off(g, p, B, m=.9):
    """moves a device along the corridor until it stands m clear of the points B"""
    if all(math.dist(p, b) >= m for b in B): return p
    C = [(p[0]+r*math.cos(a), p[1]+r*math.sin(a)) for r in (.6, .9, 1.2, 1.5, 1.8) for a in np.arange(8)*math.pi/4]; C = [q for q in C if g.buffer(-.3).contains(Point(q)) and all(math.dist(q, b) >= m for b in B)]
    return min(C, key=lambda q: math.dist(p, q)) if C else p
def lay(X):
    """equipment of every piece, with its feed and the pressure left -> X['lobbies']; X['lobby'] = the lift lobby of deck 29"""
    out = []; n_ = collections.Counter(); hs = collections.Counter(); K_ = FC.KF['LH']*1.2; LIM = FC.HZ['LH']
    for no, g, w, nm, new in pieces():
        d = DK[Z_(no)]; z = d.floor_z if hasattr(d, 'floor_z') else Z_(no); sh = types.SimpleNamespace(hall=g, paths=d.paths); heads = [tuple(map(float, h)) for h in FC.along_halls(sh, 4.5, 3.3)] or [(g.centroid.x, g.centroid.y)]; s, _ = FC.samples(g, .25); far = float(np.sqrt(((s[:, None]-np.array(heads)[None])**2).sum(2)).min(1).max())
        L = dict(no=no, z=z, hall=g, way=w, name=nm, new=new, heads=heads, area=g.area, far=far, block='aft' if w == 'L' and no != 7 else 'fwd'); n_[no] += 1; L['k'] = n_[no]; L['zv'] = f"ZV-{no:02d}{'R' if not new else ''}-{n_[no]}" if no != 7 else 'ZV-07R-1'
        L['tap'] = (-4.72, 200.75) if w == 'riser' else (STAIR['L'][0], -420.95) if w == 'L' and no != 7 else (-4.852, -269.0) if no == 7 else (STAIR['D'][0]+.35, -268.95) if w == 'D' else ((1 if g.centroid.x > 0 else -1)*(70.42 if w == 'E' else STAIR[w][0]), STAIR[w][1]+(1.35 if w == 'H' else .9)) if w else heads[0]
        if new:
            G, N = walk(g); B = list(heads); det = [off(g, p, B) for p in (FC.along_halls(sh, 11.8, 6.4) or [(g.centroid.x, g.centroid.y)])]; B += det; st = [off(g, p, B) for p in (FC.along_halls(sh, 29., 15.5) or [(g.centroid.x, g.centroid.y)])]; pull, hose, door = [], [], []
            for o in d.doors:
                if o['kind'] == 'stair' and g.distance(Point(o['p'])) < .6: p = np.array(o['p'], float); n = np.array(o.get('n', (0, -1.)), float); t = np.array((-n[1], n[0])); side = lambda u, e: next((q for q in (p+t*u+n*e, p-t*u+n*e, p+t*u-n*e, p-t*u-n*e) if g.buffer(-.02).contains(Point(q))), p-n*e); pull.append(tuple(map(float, side(o['w']/2+.35, .10)))); q = [q for q in (p-t*(o['w']/2+.8)+n*.14, p+t*(o['w']/2+1.0)+n*.14, p-t*(o['w']/2+.8)-n*.14, p+t*(o['w']/2+1.0)-n*.14) if g.buffer(-.02).contains(Point(q))]; hose += [tuple(map(float, q[0]))] if q else []; door.append(tuple(map(float, side(o['w']/2+.1, .4))))
            hose, wh = cover(G, N, hose, 39., g); ext, we = cover(G, N, [], 23., g); wp = max(reach(G, N, pull).values()) if pull else 999.
            L.update(det=det, strobe=st, pull=pull, hose=[(f"FH-{no:02d}-{hs['h', no]+i+1}", p) for i, p in enumerate(hose)], ext=[(f"FE-{no:02d}-{hs['e', no]+i+1}", p) for i, p in enumerate(ext)], door=door, walk=(wh, we, wp)); hs['h', no] += len(hose); hs['e', no] += len(ext)
        else: q = X['dk'][no]; I = lambda P: [p for p in P if g.buffer(.4).contains(Point(p))]; L.update(det=[], strobe=[], pull=[], hose=[], ext=[], door=[], walk=(0, 0, 0))
        L['rooms'] = [r.id for r in d.rooms if r.fp.distance(g) < .6]; L['Q'] = min(len(heads), math.ceil(139/(g.area/len(heads))))*K_; out.append(L)
    X['lobbies'] = out; X['lobby'] = max((L for L in out if L['no'] == 29 and L['way'] == 'riser'), key=lambda L: L['area'])
    if any(L['no'] == 7 for L in out):
        L = next(L for L in out if L['no'] == 7); Q = max([FC.HZ[h].density*min(139., sum(RSM(X, i)['area'] for i in L['rooms'] if RSM(X, i)['haz'] == h)) for h in {RSM(X, i)['haz'] for i in L['rooms']} if h in FC.HZ] or [0])*1.2; L['Q'] = max(L['Q'], Q)
    FC.check(all(L['way'] for L in out), 'Corridors without a riser: each has a feed, pieces', len(out)); FC.check(max(L['far'] for L in out) <= 3.46, 'Corridors without a riser: furthest point from a sprinkler, m at most 3.45', round(max(L['far'] for L in out), 2)); N = [L for L in out if L['new']]
    FC.check(all(L['walk'][0] <= 39 and L['walk'][1] <= 23 and L['walk'][2] <= 61 for L in N), 'Corridors without rooms: walk to a hose station 39, extinguisher 23, manual station 61 m', ', '.join(f"{max(L['walk'][i] for L in N):.0f}" for i in range(3)))
def RSM(X, i): return X['dk'][int(i[:2])]['rooms'][i]
def feeds(X):
    """pressure and pipe size of each feed; runs after the pumps are known. PRV F-15R and F-35R stand in the stairs L"""
    S = X['sup']; hz = FC.hazen; pid = FC.pid; hq = 379.; out = X['lobbies']; get = lambda no, w, sg=0: next(L for L in out if L['no'] == no and L['way'] == w and (not sg or L['hall'].centroid.x*sg > 0)); prv = S['prv']; aft = S['aft']; C_ = FC.CURVE; zt = Z_(3)+.5
    def src(L, Q, tot):
        """bar at the valve of the piece with Q L/min flowing"""
        z = L['z']+3.5; w = L['way']; d = pid(L['dn'])
        if w in ('riser', 'H', 'E', 'K', 'D'):
            p = prv['out']+(prv['z']-z)*BAR-hz(tot, pid(200))*abs(prv['z']-z)*1.3
            if w != 'riser': p -= hz(tot, pid(150))*{'H': 230., 'K': 230., 'E': 95., 'D': 480.}[w]*1.3
            p -= hz(Q, d)*{'riser': 8., 'H': 6., 'E': 24., 'K': 6+34+18, 'D': 2+abs(z-3.5)}[w]*1.3+.35; return min(p, 5.) if w == 'D' and L['no'] == 32 else p          # PRV-F-32R
        x = tot/aft['rated']; p = aft['p']*(C_[0]-C_[1]*x*x)+(zt-(Z_(7)+2.8))*BAR-hz(tot, pid(150))*(zt-Z_(7))*1.3-.35
        if L['no'] == 7: return p-hz(Q, d)*14*1.3
        p -= hz(Q, pid(100))*165*1.3; v15 = 5.5-hz(Q, d)*5; p15 = min(p+(Z_(7)-Z_(15))*BAR-hz(Q, d)*33*1.3, v15) if L['no'] != 7 else p; p = p15+(Z_(15)-Z_(L['no']))*BAR-hz(Q, d)*(Z_(15)-Z_(L['no']))*1.3
        return min(p, 5.) if L['no'] == 35 else p
    for L in out:
        G, N = walk(L['hall']); L['len'] = max(reach(G, N, [L['tap']]).values()) if L['no'] != 7 else 250.
        for dn in (65, 80, 100):
            L['dn'] = dn; Q = L['Q']; L['left'] = src(L, Q, Q+hq)-hz(Q, pid(dn))*L['len']*1.3; L['hbar'] = src(L, hq, hq)-hz(hq, pid(dn))*L['len']*1.3+.22; L['need'] = 1.5; L['still'] = 5.25 if L['way'] == 'D' and L['no'] == 32 else (prv['out']+(prv['z']-L['z']-1.2)*BAR) if L['way'] != 'L' else aft['churn']+(zt-L['z']-1.2)*BAR if L['no'] == 7 else 5.5+(Z_(15)+2.2-(L['z']+1.2)+1)*BAR if L['no'] != 35 else 5.+.25
            if L['left'] >= L['need'] and L['hbar'] >= 4.5: break
        if L['no'] == 7 or L['way'] == 'L': L['dn'] = 100
        S['pstat'][L['no']] = max(S['pstat'].get(L['no'], 0), L['still']) if L['new'] else S['pstat'].get(L['no'], L['still'])
    for w in ('H', 'K'): m = max(L['dn'] for L in out if L['way'] in ('H', 'K')); [L.update(dn=m) for L in out if L['way'] in ('H', 'K')]
    hangar_rooms(X)
    lo = min(out, key=lambda L: L['left']); hb = min((L for L in out if L['hose']), key=lambda L: L['hbar']); hi = max(out, key=lambda L: L['still'])
    FC.check(lo['left'] >= 1.5, 'Corridors without a riser: bar left at the last sprinkler, at least 1.5', f"{lo['left']:.1f}, deck {lo['no']}"); FC.check(hb['hbar'] >= 4.5, 'Corridors without rooms: bar at the last hose station, at least 4.5', f"{hb['hbar']:.1f}, deck {hb['no']}"); FC.check(hi['still'] <= 12.1, 'Corridors without a riser: standing pressure, bar at most 12.1', f"{hi['still']:.1f}, deck {hi['no']}")
def valve_devices(g, t, B):
    """flow switch, tamper switch and motor module in a row beside the valve, in the direction where all three stay inside the corridor"""
    ok = g.buffer(-.1); best = None
    for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P = [off(g, (t[0]+ux*o, t[1]+uy*o), B, .35) for o in (0., .4, .8)]; n = sum(ok.contains(Point(p)) for p in P)
        if best is None or n > best[0]: best = (n, P)
    FC.check(best[0] >= 2 and all(g.buffer(.02).contains(Point(p)) for p in best[1]), 'Corridors: devices of the zone valve stand inside the corridor', 'yes'); return best[1]
def devices(X):
    n = collections.Counter()
    for L in X['lobbies']:
        if not L['new']: continue
        no = L['no']; tx, ty = L['tap']; g = L['hall']; B = L['heads']+L['det']+L['strobe']; at = valve_devices(g, (tx, ty), B); lift = L['way'] == 'riser'
        rows = [('S', *p, 'corridor', 'recalls the lifts' if lift else 'closes the doors of this corridor') for p in L['det']]+[('ST', *p, 'corridor', '15 cd, corridor') for p in L['strobe']]+[('MS', *p, 'exit', '') for p in L['pull']]+[('DH', *p, 'stair', 'door holder') for p in L['door']]+[(k, *p, 'corridor', f"{m} of {L['zv']}") for (k, m), p in zip((('WF', 'flow switch'), ('TS', 'position'), ('CM', 'motor')), at)]; L['dev'] = []
        for k, x, y, r, e in rows: n[no] += 1; L['dev'].append(dict(tag=f'FA-{no:02d}-1-{n[no]:03d}', kind=k, x=float(x), y=float(y), room=r, deck=no, block='fwd', extra=e))
        X['dev'] += L['dev']; X['panel'][no, 'fwd'] = dict(tag=f'FAP-{no:02d}', room='nearest telecom room', n=n[no], loops=1)
# ------------------------------------------------------------------ pipes in 3D
def tree(L, d):
    """pipes of a corridor from its tap: [(a, b, heads behind, a hose station or another corridor hangs behind it?)]"""
    g = L['hall']; H_ = [tuple(h) for h in L['heads']]; t = L['tap']; q_ = [LineString([a, b]) for p, w, c in d.paths for a, b in zip(p, p[1:]) if g.buffer(.3).contains(LineString([a, b]))]; q_ = [l.interpolate(l.project(Point(t))) for l in q_]; V = list(dict.fromkeys([t, *H_, *corner_node(d, g), *[(float(q.x), float(q.y)) for q in q_ if g.buffer(-.2).contains(q) and min(abs(q.x-t[0]), abs(q.y-t[1])) < .01]])); ok = g.buffer(.02); G = nx.Graph(); G.add_nodes_from(V)
    for i, a in enumerate(V):
        for b in V[i+1:]:
            sq = min(abs(a[0]-b[0]), abs(a[1]-b[1])) < .02
            if ok.contains(LineString([a, b])): G.add_edge(a, b, w=math.dist(a, b)*(1 if sq else 3))
    T = nx.minimum_spanning_tree(G, weight='w'); keep = {t, *H_}
    while True:
        out = [n for n in T if T.degree(n) == 1 and n not in keep]
        if not out: break
        T.remove_nodes_from(out)
    D = nx.bfs_tree(T, t); ends = [p for _, p in L['hose']]+[(sg*STAIR['K'][0], STAIR['K'][1]) for sg in ([1 if g.centroid.x > 0 else -1] if L['way'] == 'H' else [])]; big = {min(T, key=lambda n: math.dist(n, p)) for p in ends}; assert set(H_) <= set(D), ('heads without a pipe', L['no'], L['name']); return [(a, b, sum(n in keep and n != t for n in nx.descendants(D, b))+(b in keep), b in big or bool(big & nx.descendants(D, b))) for a, b in nx.bfs_edges(D, t)]
def narrow(s):
    """the router puts the main 1.21 m beside the middle of a corridor, for 2.6 m of width. Where a corridor is 2.1 m wide that is inside the wall: there the main moves in, with the first points of its branches. -> m of main moved"""
    n = 0.
    for z, d in DK.items():
        A = [(np.array(a, float), np.array(b, float), w) for p, w, c in d.paths if w < 2.3 for a, b in zip(p, p[1:])]
        if not A: continue
        for d_, r in s.runs:
            if d_ != 'F' or r['sys'] != R_NAME or not r['tag'].startswith(f'SP-{d.no:02d}'): continue
            P = [list(p) for p in r['pts']]; k = 0
            for p in P:
                for a, b, w in A:
                    L = math.dist(a, b); t = (b-a)/L; nn = np.array((-t[1], t[0])); v = np.array(p[:2])-a; x, u = v@t, v@nn
                    if -1.4 < x < L+1.4 and 1.17 < abs(u) < 1.25 and abs(abs(u)-1.211) < .03: q = np.array(p[:2])-nn*np.sign(u)*(abs(u)-(w/2-.10)); p[0], p[1] = round(float(q[0]), 3), round(float(q[1]), 3); k += 1
            if k: r['pts'] = [tuple(p) if isinstance(r['pts'][0], tuple) else p for p in P]; n += sum(math.dist(a, b) for a, b in zip(P, P[1:])) if len(r['tag']) == 5 else 0
    return n
def routes(s, X):
    """feeds and pipes, laid after all other sets, so they make way for them"""
    s.moved = narrow(s); hangar_pipes(s, X)
    nm = R_NAME; F = lambda tag, P, dn: s.put('F', nm, tag, P, od('spr', dn)); done = {}
    get = lambda no, w, sg=0: next(L for L in X['lobbies'] if L['no'] == no and L['way'] == w and (not sg or L['hall'].centroid.x*sg > 0)); run = [r for d_, r in s.runs if d_ == 'F']
    def main(tag, x, y, r=.6):
        """height of the main that passes a point"""
        c = [(LineString([a[:2], b[:2]]).distance(Point(x, y)), a[2]) for q in run if q['tag'] == tag for a, b in zip(q['pts'], q['pts'][1:]) if math.dist(a[:2], b[:2]) > .1]; c = [v for v in c if v[0] < r]; assert c, ('no main', tag, x, y); return min(c)[1]
    X1, X2, Y1 = RT.FWD_OUT; top = lambda L: L['z']+RT.TOPZ[1]-od('spr', L['dn'])/2
    for L in X['lobbies']:
        no, w, z = L['no'], L['way'], L['z']; tag = f"SP-{no:02d} {L['name']}"; tx, ty = L['tap']; h = z+(2.90 if L['new'] else RT.UNDER); sg = 1 if L['hall'].centroid.x > 0 else -1
        if w == 'riser': fx, fy = PC.rpos('FP', no); F(tag, [(fx, fy, h), (X1, fy, h) if abs(X1-fx) > .05 else (fx, fy, h), (X1, Y1, h), (X2, Y1, h), (X2, ty, h), (X2, ty, top(L))], L['dn'])
        elif w == 'H': x, y = sg*STAIR['H'][0], STAIR['H'][1]; m = main('SP-24', x, 361.83); F(tag, [(x, 361.83, m), (x, y, m), (x, y, h), (tx, ty, h), (tx, ty, top(L))], L['dn'])
        elif w == 'E': x, y = sg*STAIR['E'][0], STAIR['E'][1]; m = main('SP-24', x, 220.03); F(tag, [(x, 220.03, m), (x, y, m), (x, y, h), (tx, y, h), (tx, ty, h), (tx, ty, top(L))], L['dn'])
        elif w == 'D': x, y = STAIR['D']; m = main('SP-23', x+.3, -269.21); F(tag, [(x, -269.21, m), (x, y, m), (x, y, h), (tx, y, h), (tx, ty, h), (tx, ty, top(L))], L['dn'])
        elif w == 'K': U = get(25, 'H', sg); x, y = sg*STAIR['K'][0], STAIR['K'][1]; e = min((b for a, b, n, _ in tree(U, DK[U['z']])), key=lambda p: math.dist(p, (x, y))); hu = top(U); F(tag, [(*e, hu), (x, e[1], hu), (x, e[1], U['z']+RT.UNDER), (x, y, U['z']+RT.UNDER), (x, y, h), (tx, ty, h), (tx, ty, top(L))], L['dn'])
        elif no == 7:
            fx, fy = PC.rpos('AFT', 7) if False else next((q['pts'][0][0], q['pts'][0][1]) for q in run if q['tag'] == 'FP aft riser'); v = RT.AFT_OUT; ye = -269.211; ex = 5.95; m = main('SP-07', ex, ye); F(tag, [(fx, fy, h), (fx, fy+.5, h), (v, fy+.5, h), (v, ye, h), (ex, ye, h), (ex, ye, m)], 100)
            x, y = STAIR['L']; m = main('SP-07', x, y+.35); D_ = [L_ for L_ in X['lobbies'] if L_['way'] == 'L' and L_['no'] != 7]; ym = next(a[1] for q in run if q['tag'] == 'SP-07' for a in q['pts'] if a[1] < -421.); F('SP-07 pipe in stairs L', [(x, ym, m), (x, y, m), (x, y, min(Z_(L_['no'])+2.9 for L_ in D_))], 100)
        elif w == 'L':
            x, y = STAIR['L']
            if L['new']: F(tag, [(x, y, h), (tx, ty, h), (tx, ty, top(L))], 65)
            else: tg = f'SP-{no:02d}'; m = main(tg, x, -421.2, .3); F(tag, [(x, y, m), (x, -421.21, m)], 65)
        if not L['new']: continue
        at = {L['tap']: top(L)}
        for a, b, n, thick in tree(L, DK[z]):
            dn = max(FC.pipe_dn('LH', n), min(L['dn'], 65) if thick else 0); dd = od('spr', dn); P = RT.in_room(s, a, b, dd, 'spr', z, start=at[a]); P = [(*P[0][:2], at[a]), *P] if abs(P[0][2]-at[a]) > .002 else P; s.put('F', nm, tag, P, dd); at[b] = P[-1][2]
    return links(s)
R_NAME = 'sprinkler'
# ------------------------------------------------------------------ rooms between the hangar bays
HC_ = {'38HC01': (5.00, 197.4), '38HC03': (5.14, 234.9), '38HC02': (5.00, 234.6)}          # feed pipes from the main of deck 36, beside the corridor wall and between two deck beams
def hangar_rooms(X):
    """feed of the three rooms between the bays: size, pressure, zone valve. The drive-through is open to space with the bays, so its pipe is dry"""
    q = X['dk'][38]; S = X['sup']; v2 = S['prv2']; q['zv'] = [v for v in q['zv'] if 'hc' not in v]; k = len(q['zv']); X['hc'] = {}
    for n, (i, (x, y)) in enumerate(HC_.items()):
        m = q['rooms'][i]; h = m['haz']; H = FC.HZ[h]; N = len(m['heads']); dry = i == '38HC02'; fd = 1.  # the dry pipe is stainless: NFPA 13 allows C 150, 120 is taken. Plain steel with C 100 would not do at DN 80
        act = min(N, math.ceil(H.area*(FC.MORE if dry else 1.)/(m['area']/N))); qh = max(H.density*m['max'], FC.KF[h]*.5**.5); need = (qh/FC.KF[h])**2; Q = act*qh*1.1; G = nx.DiGraph(); f2 = lambda p: (round(p[0], 2), round(p[1], 2)); [G.add_edge(f2(a), f2(b), n=c, l=math.dist(a, b)) for a, b, c in m['pipes']]
        root = f2(m['start']); loss = {root: 0.}
        for a, b in nx.bfs_edges(G, root): e = G[a][b]; loss[b] = loss[a]+FC.hazen(min(e['n'], act)*qh*1.1, FC.pid(FC.pipe_dn(h, e['n'])))*e['l']*1.4*fd
        zh = -60.+BY[i].h; top = -49.; L = abs(y-200.)+12; run = 6.+abs(top-zh)+(24. if i == '38HC02' else 12. if i == '38HC03' else 9.); hq = FC.HOSE[h][0]
        for dn in (65, 80):
            left = v2['out']+(v2['z']-zh)*BAR-FC.hazen(Q+hq, FC.pid(200))*8-FC.hazen(Q+hq, FC.pid(100))*L*1.3-FC.hazen(Q, FC.pid(dn))*run*1.3*fd-max(loss.values())-.35-(.3 if i == '38HC02' else 0.)
            if left >= need: break
        X['hc'][i] = dict(p=(x, y), dn=dn, run=run, area=m['area'], Q=Q, need=need, left=left, act=act, N=N, dry=dry, haz=h); q['zv'].append(dict(p=(x, y), edge=((x, y), (x, y)), a='main of deck 36', b=BY[i].type.lower(), room='corridor, deck 36', dn=dn, block='fwd', hc=i, tag=f'ZV-38-{k+n+1}')); FC.check(left >= need, f'{i}: bar at the last sprinkler, at least {need:.1f}', f'{left:.1f}, DN {dn}, {Q:.0f} L/min')
    B_ = [i for i in q['rooms'] if i[2:4] in ('HS', 'HP')]
    for j, i in enumerate(sorted(B_, reverse=True)): q['Z'][f'bay {j+1}'].update(area=q['rooms'][i]['area'], eh=q['rooms'][i]['area'])
    for i in HC_: q['Z'][BY[i].type.lower()] = dict(area=q['rooms'][i]['area'], eh=0. if q['rooms'][i]['haz'] != 'EH1' else q['rooms'][i]['area'], rooms=[i], block='fwd', cut=[])
def hangar_pipes(s, X):
    """from the main of deck 36 down through its floor and the void to the first head of each room"""
    for i, v in X['hc'].items():
        x, y = v['p']; dd = od('spr', v['dn']); m = [(a[0], a[2]) for d_, r in s.runs if d_ == 'F' and r['tag'] == 'SP-36' for a, b in zip(r['pts'], r['pts'][1:]) if abs(a[0]-b[0]) < .01 and min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(a[0]-x) < .4]; assert m, ('no main over', i); xm, zm = m[0]
        q0 = min((r['pts'][0] for d_, r in s.runs if d_ == 'F' and r['tag'] == f'SP-{i}'), key=lambda p: math.dist(p[:2], X['dk'][38]['rooms'][i]['start'])); zt = q0[2]+(.18 if v['dry'] else .22); s.put('F', R_NAME, f'SP-{i}', [(xm, y, zm), (xm, y, zm-.122), (x, y, zm-.122), (x, y, zt), (x, q0[1], zt), (q0[0], q0[1], zt), q0], dd)
# ------------------------------------------------------------------ sheet
def plan(s, ax, L, tags=True):
    """one corridor with its pipes and devices; tags with leaders"""
    from fire_plan import RED, KIND
    d = DK[L['z']]; g = L['hall']; draw(ax, T2(g), 'w', INK, .35, 1); [draw(ax, T2(p), '#dfe5e9', INK, .25, 2) for _, _, p in d.shaft if p.distance(g) < 1.2]; pl = Placer(s, ax); t = L['tap']
    for a, b, n, thick in tree(L, d) if L['no'] != 7 else (): line(ax, [t2(a), t2(b)], RED, .25+max(FC.pipe_dn('LH', n), 65 if thick else 0)*.006, 5)
    ax.plot(*t2(t), marker='D', ms=5.5, c=RED, mec=INK, mew=.5, zorder=9); [ax.plot(*t2(p), marker='o', ms=4, c=RED, mec='w', mew=.3, zorder=8) for p in L['heads']]
    dev = L.get('dev') or [r for r in X['dev'] if r['deck'] == L['no'] and 'hall' not in r and g.buffer(.4).contains(Point(r['x'], r['y']))]; q = X['dk'].get(L['no'])
    if L['new']: hose, ext = L['hose'], L['ext']
    else: from fire_plan import stations; hose, ext = ([(t_, p) for t_, p in M if g.buffer(.4).contains(Point(p))] for M in stations(q))
    A_ = [(L['zv'], t, RED), *[(t_, p, RED) for t_, p in hose], *[(t_, p, '#a4540a') for t_, p in ext], *[(r['tag'], (r['x'], r['y']), KIND[r['kind']][1]) for r in dev]]
    for _, p in hose: ax.plot(*t2(p), marker='s', ms=6, c=RED, mec=INK, mew=.5, zorder=9)
    for _, p in ext: ax.plot(*t2(p), marker='^', ms=5.5, c='#e07b18', mec=INK, mew=.5, zorder=9)
    for r in dev: ax.plot(*t2((r['x'], r['y'])), marker=KIND[r['kind']][0], ms=5, c=KIND[r['kind']][1], mec='w', mew=.3, zorder=8)
    [pl.mark(t2(p), .9) for p in L['heads']]; [pl.mark(t2(p), 1.2) for _, p, _ in A_]
    for t_, p, c in A_: pl.put(pl.around(t2(p), (2.6, 4, 6, 8.5, 11, 14, 18, 23, 29, 36)), t_, 1.8, c, lead=t2(p)) or print('NO ROOM FOR', s.no, t_)
    return {r['kind'] for r in dev}
def sheet(pdf):
    from fire_plan import RED, KIND, marks
    from plumb import keys
    P = [L for L in X['lobbies'] if L['no'] != 7 and L is not X['lobby']]; pk = lambda no, sg=0, w='': next(L for L in P if L['no'] == no and (not w or L['way'] == w) and (not sg or L['hall'].centroid.x*sg > 0)); s = Sheet('F-215', 'Corridors without rooms: fire protection', 150, 'Decks 14, 15, 17, 21, 22, 23, 25, 29, 30, 32, 35', where=[(L['z'], L['hall']) for L in P]); K_ = set()
    def view(L, x, y, w, h, k, name):
        nonlocal K_
        b = unary_union([L['hall'], *[p for _, _, p in DK[L['z']].shaft if p.distance(L['hall']) < .6]]).bounds; ax = s.view(x, y, w, h, (b[1]+b[3])/2-w*k/2000, -(b[0]+b[2])/2-h*k/2000, k, z=L['z']); s.t(x, y+h+2.5, name, 9, w='bold'); K_ |= plan(s, ax, L)
    view(pk(22), 26, 40, 92, 502, 200, 'Deck 22, 1:200')
    view(pk(14), 130, 418, 236, 124, 150, 'Deck 14, lift lobby to stairs Q'); view(pk(25, 1), 130, 282, 246, 124, 150, 'Deck 25, starboard, stairs K to H'); view(pk(25, -1), 130, 146, 246, 124, 150, 'Deck 25, port')
    x = 380
    for no in (15, 23, 30, 35): view(pk(no, 0, 'L'), x, 60, 74, 110, 125, f'Deck {no}, stairs L, 1:125'); x += 77
    view(pk(29, 1, 'K'), 378, 456, 92, 86, 150, 'Deck 29, to the cold store, stbd'); view(pk(29, -1, 'K'), 480, 456, 92, 86, 150, 'The same, port'); view(pk(29, 1, 'E'), 130, 44, 118, 86, 75, 'Deck 29, end of stairs E, stbd, 1:75'); view(pk(29, -1, 'E'), 254, 44, 118, 86, 75, 'The same, port, 1:75')
    for i, no in enumerate((17, 21, 32)): view(pk(no, 0, 'D'), 380+100*i, 186, 92, 88, 100, f'Deck {no}, stairs Down, 1:100')
    f = lambda v, n=1: f'{v:.{n}f}'; W_ = {'riser': 'wet riser, forward', 'H': 'SP-24 through stairs H', 'K': 'deck 25 through stairs K', 'E': 'SP-24 through stairs E', 'L': 'SP-07 through stairs L', 'D': 'SP-23 through stairs Down'}
    rows = [(L['no'], L['name'], W_[L['way']] if L['no'] != 7 else 'aft riser', L['zv'], L['dn'], f(L['area'], 0), len(L['heads']), f(L['Q'], 0), f(L['left']), f(L['hbar']) if L['hose'] else '', f(L['still'])) for L in X['lobbies']]
    y = s.table(378, 440, [('Deck', 10, 'c'), ('Corridor', 58, 'l'), ('Feed', 50, 'l'), ('Valve', 21, 'l'), ('DN', 10, 'c'), ('m²', 11, 'r'), ('Heads', 12, 'r'), ('L/min', 13, 'r'), ('Left, bar', 16, 'r'), ('Hose, bar', 17, 'r'), ('At rest, bar', 20, 'r')], rows, 6.6, row=5.4, head='Feeds. Left: at the last sprinkler with a hose open, needs 1.5. Hose: at the last station, needs 4.5'); y = 440-5.4*(len(rows)+1)-22
    N = [L for L in X['lobbies'] if L['new']]
    T_ = ['#How it is fed', 'No riser room here. Lift lobbies take water from the wet riser behind them. The others take it from the nearest main, by a pipe in the corner of a stair beside the door.', '#Stairs L', 'The pipe hangs on the main of deck 7 aft, and that main on the aft riser with the pumps FP-03. PRV-F-15R and PRV-F-35R hold the pressure under 12.1 bar.', '#Stairs Down', 'Aft, beside the lifts: decks 17, 21 and 32 hang on the main of deck 23. PRV-F-32R brings deck 32 to 5 bar.', '#Alarm', 'The devices hang on the panel of the nearest deck with a panel. Smoke in a lift lobby recalls the lifts.', '#Walking distance', f"To a hose station {max(L['walk'][0] for L in N):.0f} m (limit 39), extinguisher {max(L['walk'][1] for L in N):.0f} m (23), manual station {max(L['walk'][2] for L in N):.0f} m (61).", '#Open points', 'Stairs: Architect confirms that the corner beside the door stays free. Floor holes there: Structure', 'The deck 29 lobby and its corridor to the fore stores: F-206']
    y = s.notes(T_, size=8.2); keys(s, [('line', RED, '-', 'Sprinkler pipe'), ('#dfe5e9', INK, None, 'Stair or lift')], y-3); marks(s, [('s', RED, 'FH  Hose station 38 mm'), ('^', '#e07b18', 'FE  Extinguisher'), ('D', RED, 'ZV  Zone valve'), ('o', RED, 'Sprinkler')]+[(KIND[q][0], KIND[q][1], f'{q}  {KIND[q][2]}') for q in sorted(K_)], y-18); s.bar(130, 26, 150); finish(s, pdf)
def jobs(): return [('F-215', sheet, ())]
LINKS = 2.2
BESIDE = {'SP-03RK01': -.40}          # m along y: this link leaves its main beside the data ladder of Telecom, which lies on the straight line
def links(s):
    """closes short gaps between the end of a main and the branch of the last room beside it. -> number"""
    F = [r for d_, r in s.runs if d_ == 'F' and r['sys'] == R_NAME]; G = nx.Graph(); G.add_nodes_from(range(len(F))); S = [(LineString([p[:2] for p in r['pts']]) if math.dist(r['pts'][0][:2], r['pts'][-1][:2]) > .01 or len(r['pts']) > 2 else Point(r['pts'][0][:2]).buffer(.01), r) for r in F]; from_ = collections.defaultdict(list)
    for i, r in enumerate(F): from_[r['tag'].split()[0]].append(i)
    def seg(r): return [(np.array(a), np.array(b)) for a, b in zip(r['pts'], r['pts'][1:])]
    def dist(a, b, c, d_):
        u = np.linspace(0, 1, max(2, int(math.dist(a, b)/.05)+1))[:, None]*(b-a)+a; w = d_-c; t = np.clip(((u-c)@w)/max(w@w, 1e-9), 0, 1)[:, None]; q = c+t*w; e = np.sqrt(((u-q)**2).sum(1)); k = e.argmin(); return e[k], u[k], q[k]
    n = 0
    for tag, I in from_.items():
        if len(tag) != 9 or tag[5:7] == 'HS' or tag[5:7] == 'HP': continue
        mine = [x for i in I for x in seg(F[i])]; best = (9e9,); lo = np.min([np.minimum(a, b) for a, b in mine], 0)-2.5; hi = np.max([np.maximum(a, b) for a, b in mine], 0)+2.5
        for i, r in enumerate(F):
            if r['tag'].split()[0] == tag: continue
            for c, d_ in seg(r):
                if (np.minimum(c, d_) > hi).any() or (np.maximum(c, d_) < lo).any(): continue
                for a, b in mine:
                    if (np.minimum(a, b)-best[0] > np.maximum(c, d_)).any() or (np.maximum(a, b)+best[0] < np.minimum(c, d_)).any(): continue
                    v = dist(a, b, c, d_)
                    if v[0] < best[0]: best = v
                if best[0] < .15: break
            if best[0] < .15: break
        if .15 <= best[0] <= LINKS:
            p, q = best[2], best[1]; dd = max(F[i]['d'] for i in I); zf = 92-4*int(tag[3:5]); W_ = [w for i, w in enumerate([tuple(p[:2]), (q[0], p[1]), tuple(q[:2])])]; W_ = [w for i, w in enumerate(W_) if i == 0 or math.dist(w, W_[i-1]) > .05]
            if len(W_) > 1 and p[2] < zf+3.3: L_ = [zf+v for v in (2.72, 2.75, 2.78)]; v = np.array(W_[1])-W_[0]; m = max(math.dist(W_[0], W_[1])-.17, .1); e = np.array(W_[0])+v/np.linalg.norm(v)*m; T = [*s.level_path([W_[0], tuple(e)], dd, R_NAME, lambda x: p[2], lambda x: [p[2], *L_], start=p[2], end=q[2]), (*W_[1], q[2])]
            else: T = [(q[0], p[1], p[2]), (q[0], q[1], p[2])]
            o = BESIDE.get(tag, 0.)
            if o: T = [(t[0], t[1]+o, t[2]) for t in T]; p = np.array(p)+(0, o, 0)
            s.put('F', R_NAME, tag, [tuple(p), *T, tuple(q)], dd); n += 1
        elif best[0] > LINKS: s.bad.append(('no pipe to the main', tag, round(float(best[0]), 1)))
    return n
