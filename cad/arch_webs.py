"""Walls of decks 23 and 24 that work as webs of the steel box S-158. Which rooms' walls they are, their openings, the doors near the wells. -> schedules/A_webs.csv, A_web_doors.csv"""
import collections, csv, arch_data as A; from sheet import *
import struct_box as SX, struct_big as SB
STEP, OPEN, CORNER, GAP, MINL = SX.WS+.1, .4, 8., 3.4, 9.          # most between two webs, 0.1 m of it because our walls stand 11.75 apart; most open length; no door this near to a well corner; a corridor or lobby up to this width counts as an opening; shorter walls do not count
V, C = SX.BX; WELLS = [box(min(a, b), y0, max(a, b), y1) for a, b, y0, y1 in SX.wells]; CORN = [(x, y) for w in WELLS for x in w.bounds[::2] for y in w.bounds[1::2] if y <= C['y1']+CORNER]; STREET = abs(SX.wells[0][0])
BOX = dict(VS=box(V['m']-V['hx'], V['y0'], V['m']+V['hx'], V['y1']), VP=box(-V['m']-V['hx'], V['y0'], -V['m']+V['hx'], V['y1']), C=box(-C['hx'], C['y0'], C['hx'], C['y1'])); NAME = dict(VS='vehicle hold, starboard', VP='vehicle hold, port', C='cold store')
USE = dict(VS=(-4.,), VP=(-4.,), C=(0., -4.))          # storeys inside the box that have rooms: over the vehicle hold the box ends at z 0, the floor of deck 23
WB4 = (200., 203., 220., 223., 242.)          # over the vehicle hold, across the ship: 60 mm, because the walls stand up to 19 m apart
MM = dict(WB2=35, WB3=50, WB4=60); HOLE, HX_ = (.8, .6), 22.25          # crawl hole, wide and high; x of the holes under the wells: middle of a well, far from its corners
def under():
    """y of the walls WB3 in deck 25 under the wells of the cold store, across the ship, at most 8 m apart. The box ends at the bow wall of the cold store"""
    o = []
    for a, b in sorted({(w[2], w[3]) for w in SX.wells}): b = min(b, C['y1']); n = math.ceil((b-a)/8-1e-6); o += [a+(b-a)*i/n for i in range(n+1) if a+(b-a)*i/n < C['y1']-.1]
    return o
GALY, HATCH = 333.2, 34.          # aft wall of the escape gallery of deck 25, x of the way from it into the box
def crawl():
    """[(x, y)] starboard: from the gallery at stairs K through the box to a ladder at its aft end. Port the same: the walls between the halves have no hole"""
    u = under(); m = (C['y1']+u[-1])/2; return ([(HATCH, GALY), (HATCH, m), (HX_, m), (HX_, UPH[1]), UPH],)
UPH = (36., 273.)          # the other way out: ladder and hatch up into the crop halls of deck 24
CORR, CROSS = 1.5, 280.55          # corridor walls in place of the street walls from y 266 to 281; wall across, without a hole between x 1.5 and 4
CORR0 = {0.: 268.7, -4.: 266., -8.: 266.}          # where these walls begin in the plans: on deck 23 a corridor crosses before y 268.7
_L = {}
def lines(z):
    """[dict(axis = coordinate that stays, at, parts = [(from, to)])]: middle lines of all straight walls beside rooms and shafts"""
    if z in _L: return _L[z]
    E = {0: [], 1: []}
    for g in [r.fp for r in DK[z].rooms]+[b for _, _, b in DK[z].shaft]:
        g = g.buffer(0); c = Polygon(g.exterior) if g.geom_type == 'Polygon' else g.convex_hull; P = list(c.exterior.coords)
        for a, b in zip(P, P[1:]):
            for i in (0, 1):
                if abs(a[i]-b[i]) < .02 and abs(a[1-i]-b[1-i]) > .4:
                    m = [(a[0]+b[0])/2, (a[1]+b[1])/2]; m[i] += .05; s = -1 if c.contains(Point(m)) else 1; E[i].append((a[i]+s*.15, *sorted((a[1-i], b[1-i]))))
    o = []
    for i, L in E.items():
        L.sort(); k = []
        for e in L:
            if k and e[0]-k[0][0] < .32: k.append(e)
            else: k and o.append((i, k)); k = [e]
        k and o.append((i, k))
    _L[z] = [dict(axis=i, at=sum((b-a)*c for c, a, b in k)/sum(b-a for _, a, b in k), parts=merge([(a, b) for _, a, b in k], .45)) for i, k in o]; return _L[z]
def merge(P, gap):
    o = []
    for a, b in sorted(P):
        if o and a-o[-1][1] <= gap: o[-1][1] = max(o[-1][1], b)
        else: o.append([a, b])
    return [tuple(q) for q in o]
def doors_on(z, i, at, a, b): return [e for e in A.doors(z) if abs(e['q']['p'][i]-at) < .45 and a-.1 < e['q']['p'][1-i] < b+.1 and e['q'].get('kind') != 'sealed']
def chains(k):
    """walls inside box k that run through: joined over openings, the same line on every storey of the box"""
    x0, y0, x1, y1 = BOX[k].bounds; o = []; Z = USE[k]
    for l in lines(Z[0]):
        i, at = l['axis'], l['at']; lo, hi = (x0, x1) if i == 0 else (y0, y1); a0, a1 = (y0, y1) if i == 0 else (x0, x1)
        if not lo+1 < at < hi-1: continue
        P = l['parts']
        for z in Z[1:]:
            Q = [p for m in lines(z) if m['axis'] == i and abs(m['at']-at) < .35 for p in m['parts']]; P = merge([(max(a, c), min(b, d)) for a, b in P for c, d in Q if min(b, d)-max(a, c) > .3], .01)
        P = [(max(a, a0), min(b, a1)) for a, b in P if min(b, a1)-max(a, a0) > .3]
        for a, b in merge(P, GAP):
            if b-a < MINL: continue
            steel = sum(min(b, d)-max(a, c) for c, d in P if min(b, d) > max(a, c)); D = [(z, e) for z in Z for e in doors_on(z, i, at, a, b)]; op = max((b-a-steel+sum(e['w'] for q, e in D if q == z))/(b-a) for z in Z)
            o.append(dict(box=k, axis=i, at=at, a=a, b=b, open=op, doors=D))
    return o
def holes(k, i, sel, dead=1.):
    """[(station, from, to)]: strips along which two webs of direction i stand more than STEP apart. Edges of the box and of the wells count as webs"""
    x0, y0, x1, y1 = BOX[k].bounds; lo, hi, a0, a1 = (x0, x1, y0, y1) if i == 0 else (y0, y1, x0, x1); o = []
    for t in np.arange(a0+dead/2, a1, dead):
        if min(t-a0, a1-t) < 3.4: continue          # the strip between the last wall and the edge
        P = [lo, hi]; W_ = []
        for w in (WELLS if k == 'C' else []):
            b = w.bounds; u, v, c, d = (b[0], b[2], b[1], b[3]) if i == 0 else (b[1], b[3], b[0], b[2])
            if c <= t <= d: P += [u, v]; W_.append((u, v))
        P = sorted(P+[c['at'] for c in sel if c['axis'] == i and c['a']-.3 <= t <= c['b']+.3]); o += [(t, p, q) for p, q in zip(P, P[1:]) if q-p > STEP+.01 and not any(u-.1 <= p and q <= v+.1 for u, v in W_)]
    return o
_W = []
def webs():
    """the walls we take: the longest first, as few as reach STEP; then the thick ones"""
    if _W: return _W
    for k in BOX:
        X = [c for c in chains(k) if c['open'] <= OPEN]; S_ = []
        for i in (0, 1):
            while True:
                now = sum(q-p-STEP for _, p, q in holes(k, i, S_)); best = max(((now-sum(q-p-STEP for _, p, q in holes(k, i, S_+[c])), c['b']-c['a'], n) for n, c in enumerate(X) if c['axis'] == i and c not in S_), default=(0, 0, 0))
                if best[0] < 1.: break
                S_.append(X[best[2]])
        _W.extend(dict(c, mark='WB4' if k != 'C' and c['axis'] == 1 and any(abs(c['at']-y) < 1 for y in WB4) else 'WB2') for c in S_)
    return _W
def thick(z):
    """[(axis, at, from, to)]: WB3 on a deck: both walls of the street, and every wall within 8 m of a well corner"""
    o = []; x0, y0, x1, y1 = BOX['C'].bounds
    for l in lines(z):
        i, at = l['axis'], l['at']
        for a, b in l['parts']:
            for c in CORN:
                if abs(c[i]-at) < CORNER and not (i == 0 and abs(abs(at)-CORR) < .2): h = math.sqrt(CORNER**2-(c[i]-at)**2); o.append((i, at, max(a, c[1-i]-h, (y0, x0)[i]), min(b, c[1-i]+h, (y1, x1)[i])))
    o += [(0, s_*STREET, SX.wells[0][2], y1) for s_ in (1, -1)]          # the street between the wells: walls of the cargo hold, not of rooms. Aft of the wells no wall stands at x 4: four rooms lie across it
    o += [(0, s_*CORR, CORR0[z], SX.wells[0][2]) for s_ in (1, -1)]+[(1, CROSS, -STREET, STREET)]          # there the corridor walls take over, and a wall across leads the load to them, S-158
    d = collections.defaultdict(list); lim = (x0, x1, y0, y1); [d[i, round(at, 2)].append((a, b)) for i, at, a, b in o if b-a > .4 and lim[2*i] <= at <= lim[2*i+1]]
    return [(i, at, a, b) for (i, at), P in sorted(d.items()) for a, b in merge(P, .1)]
def bad_doors():
    """doors in thick walls nearer than 8 m to a well corner -> [(door, deck, room, x, y, width, metres to the corner)]"""
    o = {}
    for z in USE['C']:
        for i, at, a, b in thick(z):
            for e in doors_on(z, i, at, a, b):
                p = e['q']['p']; r = min(math.dist(p, c) for c in CORN)
                if r < CORNER: o[e['tag']] = [e['tag'], DK[z].no, e['to'], f'{p[0]:.2f}', f'{p[1]:.2f}', f"{e['w']:.2f}", f'{r:.1f}']
    return sorted(o.values(), key=lambda q: (q[1], q[0]))
def gaps():
    """[(box, direction, station from, to, gap from, to)] joined"""
    o = []
    for k in BOX:
        for i in (0, 1):
            by = collections.defaultdict(list); [by[round(p, 1), round(q, 1)].append(t) for t, p, q in holes(k, i, [w for w in webs() if w['box'] == k])]
            for (p, q), T_ in sorted(by.items()): o += [(k, i, a-.5, b+.5, p, q) for a, b in merge([(t, t) for t in T_], 1.01)]
    return o
def extent(k, i, a, b, p, q):
    """[(from, to)]: where rooms really stand in a gap, along the missing web, on the storeys of the box. Direction i, gap p to q, stations a to b"""
    P = []; g = box(p+.5, a, q-.5, b) if i == 0 else box(a, p+.5, b, q-.5)
    for z in USE[k]:
        for r in DK[z].rooms:
            c = r.fp.intersection(g)
            if c.area > 2: u = c.bounds; P.append((u[1], u[3]) if i == 0 else (u[0], u[2]))
    return merge(P, 1.)
def frames():
    """[[box, direction and gap, metres, where rooms stand along it]]: where set S has to put frames"""
    w = {0: 'x', 1: 'y'}; return [[NAME[k], f'{w[i]} {p:.1f} to {q:.1f}', f'{q-p:.1f}', f'{w[1-i]} '+(' and '.join(f'{u:.1f} to {v:.1f}' for u, v in extent(k, i, a, b, p, q)) or f'{a:.0f} to {b:.0f}, no room, corridor or hall')] for k, i, a, b, p, q in gaps() if b-a > 2. and not (b-a <= 8.1 and not extent(k, i, a, b, p, q))]          # a strip of 8 m between two walls that run the other way holds itself
RED, DARK, W4 = '#d1495b', '#7b1026', '#e07a00'; COL = dict(WB2=RED, WB4=W4); CR_ = '#0f7a4a'
def draw_deck(ax, z, c):
    """the webs on the floor plans of decks 23 and 24"""
    if z not in (0, -4, -8) or not c.contains(Point(0, 300)): return
    if z == -8: return deck25(ax)
    for w in webs():
        if z in USE[w['box']]: P = [(w['at'], w['a']), (w['at'], w['b'])] if w['axis'] == 0 else [(w['a'], w['at']), (w['b'], w['at'])]; line(ax, [t2(p) for p in P], COL[w['mark']], .9 if w['mark'] == 'WB2' else 1.5, 4.7)
    for i, at, a, b in thick(z): P = [(at, a), (at, b)] if i == 0 else [(a, at), (b, at)]; line(ax, [t2(p) for p in P], DARK, 1.5, 4.72)
def deck25(ax):
    """deck 25: nobody lives there. The webs of deck 24 go on down to -8, and walls WB3 stand under the wells"""
    for k, b in BOX.items(): draw(ax, T2(b), '#f3f0ea', SOFT, .25, 1.2, ls=(0, (5, 3)))
    for w in WELLS: g = w.intersection(BOX['C']); draw(ax, T2(g), '#e9e2d2', SOFT, .2, 1.3)
    for w in webs(): P = [(w['at'], w['a']), (w['at'], w['b'])] if w['axis'] == 0 else [(w['a'], w['at']), (w['b'], w['at'])]; line(ax, [t2(p) for p in P], COL[w['mark']], .9 if w['mark'] == 'WB2' else 1.5, 4.7)
    for y in under(): [line(ax, [t2((s*SX.wells[0][0], y)), t2((s*SX.wells[0][1], y))], DARK, 1.5, 4.72) for s in (1, -1)]
    [line(ax, [t2((s*STREET, SX.wells[0][2])), t2((s*STREET, C['y1']))], DARK, 1.5, 4.72) for s in (1, -1)]
    [line(ax, [t2((s*CORR, C['y0'])), t2((s*CORR, CROSS))], DARK, 1.5, 4.72) for s in (1, -1)]; line(ax, [t2((-STREET, CROSS)), t2((STREET, CROSS))], DARK, 1.5, 4.72)
    for s in (1, -1):
        for L in crawl(): line(ax, [t2((s*x, y)) for x, y in L], CR_, 1., 5.5, ls=(0, (4, 1.5)))
        [draw(ax, T2(box(s*HX_-HOLE[0]/2, y-.35, s*HX_+HOLE[0]/2, y+.35)), 'w', CR_, .4, 5.6) for y in under()]; draw(ax, T2(box(s*UPH[0]-.4, UPH[1]-.4, s*UPH[0]+.4, UPH[1]+.4)), 'w', '#c0392b', .5, 5.6); [draw(ax, T2(box(s*HATCH-.45, y-.35, s*HATCH+.45, y+.35)), 'w', '#c0392b', .5, 5.6) for y in (GALY, C['y1'])]
    for k, t in (('VS', ['Box over the vehicle hold,', 'roof trusses HT1']), ('VP', ['Box over the vehicle hold,', 'roof trusses HT1'])): ax.tags.put(*t2(BOX[k].centroid.coords[0]), t, 6.5, 0, INK, 'w')
    ax.tags.put(*t2((0, (C['y0']+SX.wells[0][2])/2)), ['Box over the cold store'], 6.5, 0, INK, 'w')
def keys(z, c):
    if z not in (0, -4, -8) or not c.contains(Point(0, 300)): return []
    return [('line', RED, '-', 'Web wall WB2, 35 mm, S-158', .9), ('line', DARK, '-', 'Web wall WB3, 50 mm, S-158', 1.5), *([('line', W4, '-', 'Web wall WB4, 60 mm, S-158', 1.5)] if z else []), *([('#f3f0ea', SOFT, None, 'Closed space of the box, no people'), ('#e9e2d2', SOFT, None, 'Under a cargo well'), ('line', CR_, (0, (4, 1.5)), 'Way for inspection, crawl holes', 1.)] if z == -8 else [])]
def note(z, c):
    if not keys(z, c): return []
    if z == -8: u = under(); return ['#Box of decks 23 to 25, S-158', f"This deck is closed space between the roof of the halls below and deck 24. Nobody lives or works here. The webs of deck 24 go on down to its floor. Under the wells of the cargo hold walls WB3, 50 mm, stand across the ship at y {', '.join(f'{y:.1f}' for y in u)}, at most {max(b-a for a, b in zip(u, u[1:]) if b-a <= 8.01):.1f} m apart.", f'The walls of the street, x +-4, and from y {C['y0']:.0f} to 281 the walls at x +-{CORR} go down to this floor, 50 mm, with the wall across at y {CROSS} between them. No hole in them.', f'Way through, proposed: a hatch 0.90 x 1.80 in the aft wall of the gallery at stairs K, x +-{HATCH:.0f}, a second at the box wall y {C["y1"]:.0f}, then crawl holes {HOLE[0]:.2f} x {HOLE[1]:.2f} m at x +-{HX_:.1f}, in the middle of each wall. At the other end a ladder and a hatch 0.80 x 0.80 at x +-{UPH[0]:.0f}, y {UPH[1]:.0f}, up into crop halls 24EN41 and 24EN47. So each half has two ways out, and the walls of the street stay whole. Shut and locked, entry with permit and an air test.', 'Over the vehicle hold: a hatch from each lobby of stairs E, x +-70, y 217, and a crawl hole in each web. The place between the bars of the trusses comes from set S.']
    b = [d for d in bad_doors() if d[1] == DK[z].no]; return ['#Web walls, S-158', ('Over the vehicle hold the box ends at the floor of this deck, so no wall here is a web of it: its webs, WB4 among them, are on A-124. ' if z == 0 else '')+f"Both walls of the street between the wells, x +-4, are WB3. From y {CORR0[float(z)]:.0f} to 281 the corridor walls at x +-{CORR} take over. {'The corridor that crosses before y 268.7 is an opening with a frame of the web steel, 50 mm. ' if z == 0 else ''}The wall across at y {CROSS} leads the load to them: no door and no hole in it between x {CORR} and 4. Doors in a web at most 40 % of its length, 15 mm of play. Nearer than 8 m to a well corner: {', '.join(d[0] for d in b) or 'none'}. {'' if z == 0 else 'Over the vehicle hold the walls across the ship at y '+', '.join(f'{y:.0f}' for y in WB4)+' are WB4, 60 mm. '}List: schedules/A_webs.csv."]
def write():
    with open(f'{HERE}/schedules/A_webs.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['mark', 'box', 'decks', 'axis', 'at', 'from', 'to', 'open_share', 'doors', 'mm']); w.writerows([[q['mark'], NAME[q['box']], ' and '.join(str(DK[z].no) for z in USE[q['box']]), 'xy'[q['axis']], f"{q['at']:.2f}", f"{q['a']:.1f}", f"{q['b']:.1f}", f"{q['open']:.2f}", ' '.join(e['tag'] for _, e in q['doors']), MM[q['mark']]] for q in webs()])
        w.writerows([['WB3', NAME['C'], DK[z].no, 'xy'[i], f'{at:.2f}', f'{a:.1f}', f'{b:.1f}', f"{sum(e['w'] for e in doors_on(z, i, at, a, b))/(b-a):.2f}", ' '.join(e['tag'] for e in doors_on(z, i, at, a, b)), MM['WB3']] for z in USE['C'] for i, at, a, b in thick(z)])
        w.writerows([['WB3', NAME['C']+', under the wells', 25, 'y', f'{y:.2f}', f'{s*SX.wells[0][0]:.1f}', f'{s*SX.wells[0][1]:.1f}', f'{HOLE[0]/(SX.wells[0][1]-SX.wells[0][0]):.2f}', f'crawl hole at x {s*HX_:.2f}', MM['WB3']] for y in under() for s in (1, -1)])
    with open(f'{HERE}/schedules/A_web_gaps.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['box', 'gap', 'metres', 'rooms_stand_along']); w.writerows(frames())
    with open(f'{HERE}/schedules/A_web_doors.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['door', 'deck', 'to', 'x', 'y', 'clear_w', 'm_to_well_corner']); w.writerows(bad_doors())
def points():
    b = bad_doors(); return [('Deck 25: the box needs a way in for inspection', f'A-125. Hatches from the gallery at stairs K, up into two crop halls and from the lobbies of stairs E, crawl holes {HOLE[0]:.1f} x {HOLE[1]:.1f} m in every web. The 3D model has none, and the bars of the roof trusses are not checked against them', 'Structural, modeller'), (f'Box of decks 23 to 25: {len(b)} doors nearer than 8 m to a corner of a well', f"{', '.join(f'{d[0]} ({d[6]} m)' for d in b)}. Proposed: they stay, with a frame of the web steel all round", 'Structural, modeller')]
def cross_doors(): return [e['tag'] for z in USE['C'] for e in doors_on(z, 1, CROSS, -STREET, STREET) if abs(e['q']['p'][0])+e['w']/2 > CORR]
def check(): return ([f'door {cross_doors()} in the wall across at y {CROSS}'] if cross_doors() else [])+[f"web {w['at']:.1f} open {w['open']:.2f}" for w in webs() if w['open'] > OPEN]+[f'no wall WB4 at y {y:.0f} {k}' for k in ('VS', 'VP') for y in WB4 if not any(w['box'] == k and w['mark'] == 'WB4' and abs(w['at']-y) < 1 for w in webs())]+(['walls under the wells over 8 m apart'] if any(8.01 < b-a and (a, b) not in ((q[2], q[3]) for q in SX.wells) for a, b in zip(under(), under()[1:])) else [])
def jobs(): write(); return []
