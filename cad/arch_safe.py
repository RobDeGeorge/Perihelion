"""A-841: storm shelters by dose and people, two battery rooms, first aid and suit store. The dose is a first order: straight lines out of the shelter through what the deck plans show, protons stopped by mass only."""
import functools, arch_data as A, arch_plan as P, arch_life as AL, basis as B; from sheet import *; from arch_plan import adim, Tags
from shapely import STRtree, points
# mass in the way, assumed: kg/m2 of a deck and of the hull, kg/m3 of a room over the full height of its deck
DECK, HULL_, PE = 220., 350., 188*1.0+8*7.85+12          # deck with plates and finish; hull as in COORDINATION.md; wall W4: polyethylene, steel, linings
FILL = {'water, always full': 4*19.74*1000/(169*4), 'water, half full': .5*4*19.74*1000/(169*4), 'store': 60., 'plant': 50., 'other': 20.}
FIRE_ = ('12TC03', '12TC04', '11TC03', '11TC04', '10TC03', '10TC04', '10TC10')          # plumb_calc.FIRE_ROOMS: never used, so always full
def fill(r): return FILL['water, always full' if r.id in FIRE_ else 'water, half full' if r.type == 'Tank room' else 'store' if 'tore' in r.type or r.type == 'Warehouse' else 'plant' if B.TYPES[r.type]['live'] >= 10 else 'other'] if r.type != 'Storm shelter' else 8.
RANGE = lambda E: .0022*E**1.77          # cm of water that stop a proton of E MeV (Bragg and Kleeman)
# protons over E MeV on each cm2 from all sides, whole storm: the soft one of August 1972 (King), the hard one of February 1956 (Webber)
STORM = {'August 1972': lambda E: 7.9e9*np.exp((30-E)/26.5), 'February 1956': lambda E: 1.5e9*np.exp(-(E-10)/25)+3e8*np.exp(-(E-100)/320)}
BODY, QF, DAYS, LIMIT = 5., 1.5, 3., 150.          # g/cm2 over the marrow, mSv for one mGy, days in the shelter, mSv for one storm (assumed: NASA plans with 150 to 250)
@functools.lru_cache(None)
def table(k):
    """dose in mSv behind g/cm2 on all sides, 0 to 600. No loss by nuclear reactions, no gain by neutrons: they go against each other"""
    t = np.linspace(0, 600, 601); D = np.zeros(len(t)); E = np.geomspace(10, 5000, 4000); N = STORM[k](E); n = N[:-1]-N[1:]; Em = (E[:-1]+E[1:])/2; R = RANGE(Em)
    for i, s in enumerate(t): left = R-(s+BODY); m = left > 0; e = (left[m]/.0022)**(1/1.77); S = 1/(.0022*1.77*np.maximum(e, 8.)**.77); D[i] = (n[m]*S).sum()*1.602e-10*1000*QF
    return t, D
def rays(n=400): i = np.arange(n)+.5; ph = np.pi*(1+5**.5)*i; c = 1-2*i/n; s = np.sqrt(1-c*c); return np.c_[s*np.cos(ph), s*np.sin(ph), c]
@functools.lru_cache(None)
def field():
    Z = sorted(DK); G_ = []
    for z in Z: d = DK[z]; q = list(d.rooms); G_.append((STRtree([r.fp for r in q]), np.array([fill(r) for r in q]+[0.]), np.array([r.type == 'Storm shelter' for r in q]+[False]), d.plate))
    return np.array(Z), G_
@functools.lru_cache(None)
def mass(rid, n=400, step=.5):
    """g/cm2 on every ray out of the middle of a shelter. Big halls count as empty, their floors are not counted: on the safe side"""
    r = next(q for q in A.ROOMS() if q.id == rid); Z, G_ = field(); c = r.fp.centroid; z0 = DK_z(r)+1.2; U = rays(n); s = np.arange(step/2, 160, step); X = np.array([c.x, c.y, z0])+U[:, None, :]*s[None, :, None]; lv = np.searchsorted(Z, X[..., 2], 'right')-1; kg = np.zeros(X.shape[:2]); plate = np.zeros(X.shape[:2], bool); sh = np.zeros(X.shape[:2], bool)
    for k in np.unique(lv):
        if k < 0: continue
        m = lv == k; pt = points(X[m][:, :2]); T, F_, S_, pl = G_[k]; near = X[m][:, 2]-Z[k] < 5; a, b = T.query(pt, 'within'); v = np.full(len(pt), -1); v[a] = b; kg[m] = np.where(near, F_[v], 0)*step; sh[m] = S_[v] & near; plate[m] = shapely.contains_xy(pl, X[m][:, 0], X[m][:, 1]) & near
    lv2 = np.diff(np.c_[np.full(n, lv[0, 0]), lv], axis=1) != 0; h = np.abs(U[:, 2:]); kg += np.where(lv2 & (plate | np.roll(plate, 1, 1)), DECK/np.maximum(h, .05), 0); g = kg.sum(1)
    o = X[0, 0]; fp = r.fp; w = np.hypot(U[:, 0], U[:, 1]); out = np.argmin(plate, 1); out = np.where(plate.all(1), len(s)-1, out); g += HULL_/np.maximum(np.where(h[:, 0] > .7, h[:, 0], w), .3)          # the hull once
    # the wall W4 of the shelter itself, where the ray leaves through a wall and not through floor or roof
    side = np.array([(lambda e: (z0+u[2]*e))(first(fp, c, u)) for u in U]); wall = (side > DK_z(r)) & (side < DK_z(r)+3.4); g += np.where(wall, PE if r.type == 'Storm shelter' else 60., 0)/np.maximum(w, .3); return g/10
def DK_z(r): return next(z for z in DK if r in DK[z].rooms)
def first(fp, c, u):
    w = math.hypot(u[0], u[1])
    if w < 1e-3: return 1e3
    l = LineString([c, (c.x+u[0]/w*60, c.y+u[1]/w*60)]).intersection(fp); return l.length/w
import shapely
@functools.lru_cache(None)
def dose(rid):
    """({storm: mSv}, thinnest tenth of the sky in g/cm2, middle g/cm2)"""
    g = mass(rid); return {k: float(np.interp(g, *table(k)).mean()) for k in STORM}, float(np.quantile(g, .1)), float(np.median(g))
def ranked(): return sorted(((dose(r.id), r) for r in AL.shelters()[0]), key=lambda q: q[0][0]['February 1956'])
HARD, SOFT_ = 'February 1956', 'August 1972'; ABOARD = 360
def chosen():
    """the best rooms, not more than two a deck, until 360 have a place, and the one after them for the rest of the most people aboard"""
    o = []; n = 0
    for d, r in ranked():
        if n >= B.PEAK_ABOARD: break
        o.append((d, r)); n += A.people(r)
    return o
def cabin(): r = [q for q in A.ROOMS() if q.type == 'Crew cabin' and 30 < DK_z(q) < 60]; return max(((dose(q.id)[0][HARD], dose(q.id)[0][SOFT_], q.id) for q in r[::4]))
VOL = lambda r: r.fp.area*2.7
CO2_H = lambda r: VOL(r)*(.01-.001)/(A.people(r)*.020)          # hours until the air holds 1 % CO2 with no fan: 20 L an hour from each person at rest, 0.1 % at the start
BAT = ('24EK07', '24EK08'); RACK = (.70, 1.20, 100., 1000.); NRACK = 12          # m wide, m deep, kWh, kg: assumed, iron phosphate cells
NEEDB = 1050.          # kWh of one group of the reactor cooling, M-249, M-251
AID, SUIT = '06RS08', '06RP08'
def room(i): return next(r for r in A.ROOMS() if r.id == i)
def frame(r):
    """local axes of a room at an angle: origin at the end of the door wall that lies aft, u along that wall, v into the room"""
    e = next(e for e in DK[DK_z(r)].doors if e['room'] == r.id) if DK[DK_z(r)].doors and 'room' in DK[DK_z(r)].doors[0] else None; g = r.fp; c = list(g.minimum_rotated_rectangle.exterior.coords)[:-1]; ed = [(c[i], c[(i+1) % 4]) for i in range(4)]; lo = [q for q in ed if math.dist(*q) > g.area**.5]; dp = Point(DOOR_[r.id]); a, b = min(lo, key=lambda q: LineString(q).distance(dp)); a, b = (a, b) if a[1] < b[1] else (b, a); L = math.dist(a, b); u = ((b[0]-a[0])/L, (b[1]-a[1])/L); v = (-u[1], u[0]); ce = g.centroid; v = v if (ce.x-a[0])*v[0]+(ce.y-a[1])*v[1] > 0 else (-v[0], -v[1]); dd = (dp.x-a[0])*u[0]+(dp.y-a[1])*u[1]; return L, 2*((ce.x-a[0])*v[0]+(ce.y-a[1])*v[1]), dd
import json
DOOR_ = {r['id']: (r['door'][0], -r['door'][2]) for r in json.load(open(os.path.join(HERE, '../bevy_demo/assets/ships/deck_plan.json')))['rooms'] if r['id'] in (*BAT, AID, SUIT)}
# (x along the room from its aft end, y from the wall with the door, w, d, what, colour)
LAY = {AID: ('First aid', [(.2, 3.6, 2.3, 2.2, 'Washing down|shower, drain', '#dcebf7'), (2.7, 3.6, 1.6, 2.2, 'WC', '#dcebf7'), (4.6, 4.9, 2.3, .9, 'Bed 1', '#f7e3e3'), (7.3, 4.9, 2.3, .9, 'Bed 2', '#f7e3e3'), (10.0, 4.9, 2.3, .9, 'Bed 3', '#f7e3e3'), (12.7, 4.9, 2.3, .9, 'Bed 4', '#f7e3e3'), (16.0, 2.6, 2.1, .9, 'Treatment table', '#f3cfcf'), (19.2, 2.6, 2.1, .9, 'Treatment table', '#f3cfcf'), (15.6, 5.2, 6.4, .6, 'Medicines, dressings, oxygen in 4 small bottles', '#e9ecee'), (22.6, 1.4, .8, 3.6, 'Stores', '#e9ecee'), (.2, .2, 3.4, 1.0, '3 stretchers on wheels', '#e9ecee'), (4.6, .2, 3.6, .7, 'Bench, sorting', '#e9ecee'), (15.2, .2, 2.8, .7, 'Desk, telephone', '#e9ecee')]),
       SUIT: ('Suit store and suit repair', [(.3, 5.0, 10.8, .8, '12 suits on stands, 0.90 each', '#e4dff3'), (.3, .2, 9.9, .8, '11 suits on stands', '#e4dff3'), (.3, 2.5, 7.0, .9, 'Bench to put on and to clean', '#e9ecee'), (12.2, 4.7, 3.6, 1.1, 'Leak test stand', '#f3e6c4'), (16.6, 4.9, 5.6, .9, 'Repair bench', '#f3e6c4'), (14.2, .2, 4.6, .7, 'Gloves, joints, seals', '#e9ecee'), (19.4, .2, 3.9, .7, 'Batteries of the suits, charging', '#f3e6c4'), (22.6, 1.4, .8, 3.0, 'Filters', '#e9ecee')])}
def layout(s, x, y, i):
    r = room(i); L, D, dd = frame(r); sc = 125; k = 8.; ax = s.view(x, y, (L+1)*k, (D+1)*k, -.5, -.5, sc); T = Tags(ax); nm, it = LAY[i]; s.t(x, y+(D+1)*k+1.5, f'{i}  {nm}, deck 6, 1:125, {r.fp.area:.0f} m²', 10, w='bold'); draw(ax, box(-.3, -.3, L+.3, D+.3), '#59656f', INK, .2, 1); draw(ax, box(0, 0, L, D), 'w', INK, .3, 2); draw(ax, box(dd-.55, -.3, dd+.55, 0), 'w', OKC, .5, 3)
    al = [box(a, b, a+c, b+d) for a, b, c, d, _, _ in it]
    for g, (*_, w, f) in zip(al, it): assert box(0, 0, L, D).buffer(.01).contains(g) and all(g is h or g.intersection(h).area < 1e-6 for h in al) and not g.intersects(box(dd-.8, 0, dd+.8, 1.2)), (i, w, L, D, dd); draw(ax, g, f, INK, .25, 4); c = g.centroid; T.put(c.x, c.y, w.split('|'), 6 if g.bounds[2]-g.bounds[0] > 1.5 else 5.4, 90 if g.bounds[3]-g.bounds[1] > 2*(g.bounds[2]-g.bounds[0]) else 0, INK, None)
    s.t(x+(dd+.5)*k, y-3.5, 'Door to the corridor', 6.5, OKC, ha='center')
def battery(s, x, y, i):
    r = room(i); L, D, dd = frame(r); sc = 125; k = 8.; ax = s.view(x, y, (L+1)*k, (D+1)*k, -.5, -.5, sc); s.t(x, y+(D+1)*k+1.5, f'{i}  Battery room {"A" if i == BAT[0] else "B"}, deck 24, 1:125, {r.fp.area:.0f} m²', 10, w='bold'); draw(ax, box(-.3, -.3, L+.3, D+.3), '#c0392b', INK, .2, 1); draw(ax, box(0, 0, L, D), 'w', INK, .3, 2); draw(ax, box(dd-.55, -.3, dd+.55, 0), 'w', OKC, .5, 3)
    x0 = .5; [draw(ax, box(x0+j*RACK[0], y0, x0+(j+1)*RACK[0], y0+RACK[1]), '#f3e6c4', INK, .25, 4) for y0 in (D-RACK[1]-.6,) for j in range(NRACK)]; label(ax, x0+NRACK*RACK[0]/2, D-.6-RACK[1]/2, f'{NRACK} cabinets of {RACK[2]:.0f} kWh', 2.); draw(ax, box(9.6, D-1.5, 11.2, D-.4), '#e4dff3', INK, .25, 4); label(ax, 10.4, D-.95, 'Charger', 1.8); draw(ax, box(9.6, .3, 11.2, 1.2), '#dfe9f5', INK, .25, 4); label(ax, 10.4, .75, 'Fan', 1.8); line(ax, [(10.0, 1.2), (9.3, 1.2), (9.3, D+.4)], '#2f5d8a', 1.2, 5); label(ax, 6.6, D-2.6, 'Extract to the outside, through the hull', 1.8, '#2f5d8a')
    s.t(x+(dd+.5)*k, y-3.5, 'Door', 6.5, OKC, ha='center')
OKC = '#1f8a4c'; SHC_ = ['#1b7f5c', '#7cc8a4', '#d5eddf']
def sheet_(no, pdf):
    s = Sheet(no, 'Shelters, battery rooms, first aid', 1500, 'Study. Dose by room, places for people, three uses for rooms that are free', where=[(0, box(-40, 170, 40, 300)), (0, box(-106, 224, 106, 239)), (0, box(-23, -290, 23, -265))]); ch = [r.id for _, r in chosen()]; n9 = [r.id for _, r in chosen()][:9]; D = {r.id: d for d, r in ranked()}; sc = 1500; k = 1000/sc; s.t(28, 552, 'A  Storm shelters on decks 6 to 13, 1:1500. Bow to the right. Number: mSv in the hard storm', 10, w='bold')
    for j, no_ in enumerate(range(6, 14)):
        z = next(q for q in DK if DK[q].no == no_); w, h = 104, 62; x, y = 28+(j % 4)*(w+2), 482-(j//4)*(h+9); ax = s.view(x, y, w, h, 154, -46.5, sc, z=z); clip = box(-46, 154, 46, 310); draw(ax, T2(DK[z].plate.intersection(clip)), '#fbfaf6', SOFT, .2, 1); s.t(x+1, y+h-3, f'Deck {no_}', 8, w='bold')
        for r in DK[z].rooms:
            if r.type == 'Tank room': draw(ax, T2(r.fp), '#bcd9ef' if r.id in FIRE_ else '#dfeefa', SOFT, .12, 2)
            elif r.type == 'Storm shelter': f = SHC_[0] if r.id in n9 else SHC_[1] if r.id in ch else SHC_[2]; draw(ax, T2(r.fp), f, INK, .3, 3); c = r.fp.centroid; ax.text(*t2((c.x, c.y)), f'{D[r.id][0][HARD]:.0f}', fontsize=8, ha='center', va='center', color='w' if r.id in n9 else INK, zorder=9, weight='bold')
            else: r.fp.intersects(clip) and draw(ax, T2(r.fp), 'w', '#c9ced2', .1, 1.5)
    [battery(s, 28+i*112, 328, b) for i, b in enumerate(BAT)]; layout(s, 28, 260, AID); layout(s, 28, 188, SUIT)
    R_ = [[i+1, r.id, f'{d[0][HARD]:.0f}', f'{d[1]:.0f}', f'{d[2]:.0f}', A.people(r), sum(A.people(q) for _, q in ranked()[:i+1])] for i, (d, r) in enumerate(ranked())]; s.table(462, 548, [('', 9, 'r'), ('Room', 20, 'l'), ('mSv', 14, 'r'), ('Thin tenth', 22, 'r'), ('Middle', 17, 'r'), ('Places', 16, 'r'), ('Sum', 15, 'r')], R_, 7, head='Shelters, best first. Mass in g/cm²')
    wm, c = D[ranked()[-1][1].id][0], cabin(); r0 = ranked()[0][1]; full = [sum(A.people(r) for _, r in ranked())][0]
    s.notes(['#Storm shelters', f'All {len(R_)} rooms hold: {wm[HARD]:.0f} mSv in the worst of them for a whole storm like February 1956, the hardest one measured, under 1 mSv for August 1972. Limit taken: {LIMIT:.0f} mSv a storm, to be fixed by the Lead. In a crew cabin on the skin it would be about {c[0]:.0f} mSv, and {c[1]:.0f} in August 1972: against the hard one mass helps little, against the common ones a shelter helps a lot.', f'So the dose does not limit the time. The best nine rooms take {ABOARD} people, ten take the {B.PEAK_ABOARD} aboard at most, all {full} places. We propose to fill them in this order.', f'Time: {DAYS:.0f} days, longer than the storms on record. Each room needs {A.people(r0)*DAYS*3.5:.0f} L of drinking water and food for {A.people(r0)*DAYS:.0f} person days, and its air: with no fan the CO2 reaches 1 % after {CO2_H(r0):.1f} h. So the fans of these rooms belong on the emergency supply.', 'They stand among tank rooms and stores in the core of the tower, over 400 m from the reactor. Drinking tanks are counted half full, fire tanks full.', 'None is aft. From the reactor hall it is 9 min to the tower at 1 m/s. We propose none there: call everybody forward at the first warning.', '#How it was reckoned', f'400 straight lines out of the middle of each room through the plans. Assumed: deck {DECK:.0f}, hull {HULL_:.0f} kg/m², stores 60, plant 50, other rooms 20 kg/m³. Big halls empty. Protons stopped by mass, {BODY:.0f} g/cm² of body, quality {QF}. Neutrons and nuclear loss left out. Good to a factor of two. To be checked by a radiation code.',
        '#Battery rooms', f'{BAT[0]} starboard and {BAT[1]} port, long stores on deck 24. {abs(room(BAT[0]).fp.centroid.x)*2:.0f} m apart, so two fire zones. No stair within 25 m, no cabin, pod, hydrogen or oxygen beside, above or below. They stand on the hull: a fan of their own blows straight outside. Walls 2 h; the corner lounge next door gets the same wall.', f'{NRACK} cabinets, {NRACK*RACK[2]:,.0f} kWh and {NRACK*RACK[3]/1000:.0f} t each: enough for one group of the reactor cooling, {NEEDB:,.0f} kWh (M-249). The cable is about 600 m long. Aft no store meets the rules: 06RS06 and 06RP06 stand beside pod rooms.', '#First aid and suit store', f'{AID}: 4 beds, 2 treatment tables, washing down. {SUIT}: 23 suits, leak test, repair. Bottles are changed here, never filled. No oxygen store.'], size=7.6, width=54)
    z = -4.; clip = box(-116, 160, 116, 300); ax = s.view(462, 176, 140, 230, 160, -115, 1000, z=z); s.t(462, 409, 'B  Deck 24, 1:1000: the two battery rooms', 10, w='bold'); draw(ax, T2(DK[z].plate.intersection(clip)), '#fbfaf6', SOFT, .2, 1); draw(ax, T2(DK[z].hall.intersection(clip)), HALLC, 'none', 0, 1.2); T = Tags(ax)
    for r in DK[z].rooms:
        if clip.contains(r.fp): draw(ax, T2(r.fp), '#c0392b' if r.id in BAT else '#bfe5cf' if r.type == 'Escape pods' else '#f3e6c4' if r.type == 'Battery room' else 'w', '#c9ced2' if r.id not in BAT else INK, .1, 2); r.id in BAT and P.side_label(T, t2(r.fp.centroid.coords[0]), [r.id], 7, '#c0392b', reach=(7, 10, 14))
    [draw(ax, T2(g), '#dff1e6', OKC, .4, 3) for _, k_, g in DK[z].shaft if k_ == 'stair' and clip.contains(g)]
    s.key([('#c0392b', INK, None, 'Battery room, proposed'), ('#f3e6c4', SOFT, None, 'Battery room that exists'), ('#bfe5cf', SOFT, None, 'Escape pods'), ('#dff1e6', OKC, None, 'Stair'), (SHC_[0], INK, None, 'First nine rooms, 360 people'), (SHC_[1], INK, None, f'The tenth, up to {B.PEAK_ABOARD}'), (SHC_[2], INK, None, 'In reserve'), ('#bcd9ef', SOFT, None, 'Fire water, always full'), ('#dfeefa', SOFT, None, 'Other water, counted half')], 262); s.save(pdf)
def jobs(): return [('A-841', sheet_, ('A-841',))]
def check():
    bad = []; max(d[0][HARD] for d, _ in ranked()) < LIMIT or bad.append('a storm shelter over the dose'); sum(A.people(r) for _, r in ranked()[:9]) == ABOARD or bad.append('nine shelters do not hold 360'); NRACK*RACK[2] >= NEEDB or bad.append('battery room too small')
    for i in BAT:
        r = room(i); z = DK_z(r); nb = [q for q in DK[z].rooms if q is not r and q.fp.distance(r.fp) < .6]+[q for h in (4, -4) if z+h in DK for q in DK[z+h].rooms if q.fp.intersection(r.fp).area > 1]; any(any(w in q.type for w in ('cabin', 'pods', 'attery', 'xygen', 'ydrogen', 'shelter')) for q in nb) and bad.append(f'{i} beside {[q.type for q in nb]}'); min(g.distance(r.fp) for *_, g in DK[z].shaft) > 5 or bad.append(f'{i} beside a stair')
    return bad
def open_points():
    w = max(d[0][HARD] for d, _ in ranked()); return [('Storm shelters: dose limit for a storm is not in the basis', f'A-841. First order: {w:.0f} mSv in the worst shelter for a storm like February 1956. We took {LIMIT:.0f} mSv as the limit. All 20 rooms hold, nine are enough for {ABOARD} people. To be checked with a radiation code', 'Lead, radiation protection'), ('Fans of the storm shelters on the emergency supply', f'A-841. With no fan the CO2 reaches 1 % after {min(CO2_H(r) for _, r in ranked()):.1f} h, a storm lasts up to {DAYS:.0f} days', 'Mechanical, electrical'), ('Two battery rooms on deck 24, first aid and suit store on deck 6', 'A-841: 24EK07 and 24EK08; 06RS08 and 06RP08. Uses and fittings are not in the 3D model', 'Lead, electrical, fire, modeller')]
