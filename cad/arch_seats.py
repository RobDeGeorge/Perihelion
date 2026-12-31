"""A-844: a seat for everybody when one side is lost. What can take pod rooms at all (leak, fire, hit, scrape), counted on the pressure compartments of A-8xx, and what else takes people: craft, more seats in a pod, the other side, staying aboard, more rooms."""
from sheet import *; import arch_plan as P, arch_data as A, arch_life as LF
import basis as B
SEAT, CAP = 6, 4*6; RED, OK = '#d0301c', '#1f8a4c'
POD = dict(r=1.06, axis=1.30, floor=.42, y0=.73, y1=2.80, pitch=.57)          # source/pods.py: inner radius, height of the axis, floor, bulkhead and bow end, one seat to the next
NEED = (.75, 1.0)                                                             # m2 and m3 a person, set by the lead
AIR = dict(co2=.53, limit=.02, h=3.0)                                         # m3 of CO2 a person a day (1.0 kg), 2 % by volume, height counted
HOURS = dict(cells=72, refuge=26)                                             # fuel cells with both sides of the reactor plant lost: E_dark72.csv of set E; shortest refuge without flames: M-265 of set M
MUST = ('13TC02', '13TC18')                                                    # storm shelters for the last ones, 40 places each, deck 13: the first takes them, the second if one more pod room is barred
WALKS = f'{HERE}/schedules/A_seats_walks.json'; CRAFT = 4
@functools.lru_cache(None)
def rooms(): return {r.id: (z, r) for z in DK for r in DK[z].rooms if r.type == 'Escape pods'}
def side(i): x = rooms()[i][1].fp.centroid.x; return 'bow' if i == '36HF01' else 'port' if x < 0 else 'starboard'
@functools.lru_cache(None)
def comps(): return [(z, frozenset(ids), a) for z in DK for _, ids, a in LF.pressure(z)[1]]
def dist(c, r, z):
    v = max(z-c[2], c[2]-z-3.5, 0.); return math.hypot(r.fp.distance(Point(c[:2])), v)
@functools.lru_cache(None)
def comps2():
    """the same with the eight doors PD-23-51 to 54 and PD-24-51 to 54: no room has a door on each side of them"""
    port = lambda z, i: (lambda x, y: x < (-45.5 if y < 210 else -11.8 if y < 372 else -4.5))(*next(d['p'] for d in DK[z].doors if d.get('room') == i)); o = []
    for z, ids, a in comps():
        k = {side(i) for i in ids & set(rooms())}
        if z in (0, -4) and len(k) == 2: q = frozenset(i for i in ids if port(z, i)); o += [(z, q, 0), (z, ids-q, 0)]
        else: o.append((z, ids, a))
    return o
def lost(shape, C=None):
    """rooms opened by something that touches everything for which shape(room, z) holds -> (pod rooms torn open, pod rooms without air behind the corridor of a torn compartment too). Room doors hold no pressure"""
    hit = {r.id for z in DK for r in DK[z].rooms if r.door and shape(r, z)}; torn = {i for i in hit if i in rooms()}; ids = set().union(*[k for _, k, _ in (C or comps()) if k & hit], set()); return torn, torn | {i for i in ids if i in rooms()}
@functools.lru_cache(None)
def hits(R):
    """worst place of the middle of a hole of radius R, on the outer wall of a pod room or between two: most pod rooms gone"""
    P_ = [(*r.fp.centroid.coords[0], z+1.7) for z, r in rooms().values()]; C = P_+[tuple((np.array(a)+b)/2) for i, a in enumerate(P_) for b in P_[i+1:] if math.dist(a, b) < 2*R+40]; best = max(((lost(lambda r, z: dist(c, r, z) <= R), c) for c in C), key=lambda q: (len(q[0][1]), len(q[0][0]))); return best
@functools.lru_cache(None)
def scrape(s, two=False):
    """a long scrape along one side of the trench, decks 23 and 24, bow to y 150: it opens every room that stands on the hull there"""
    k = 1 if s == 'starboard' else -1; return lost(lambda r, z: z in (0, -4) and r.fp.centroid.x*k > 40 and r.fp.centroid.y > 150 and G.hull(z).boundary.distance(r.fp) < 1.5, comps2() if two else None)
def pod_size():
    p = POD; L = p['y1']-p['y0']; h = p['axis']-p['floor']; R = p['r']; seg = R*R*math.acos(h/R)-h*math.sqrt(R*R-h*h); return 2*R*L, (math.pi*R*R-seg)*L, L
def volume(): return sum(sum(r.fp.area for r in DK[z].rooms)+DK[z].hall.area for z in DK if z != -60)*AIR['h']
def left(n): return (len(rooms())-n)*CAP
def rows():
    n = B.PEAK_ABOARD; res = lambda k: f'{k-n} to spare' if k >= n else f'{n-k} SHORT'; o = []; f = lambda w, t, g, g2=None: o.append([w, len(t), len(g), left(len(g)), res(left(len(g))), left(len(g if g2 is None else g2)), res(left(len(g if g2 is None else g2))), res(left(len(g if g2 is None else g2))-CAP)])
    m = max((c for c in comps()), key=lambda c: len(c[1] & set(rooms()))); g = m[1] & set(rooms()); f(f'Fire or leak in one compartment, deck {DK[m[0]].no}', set(), g, set(list(g)[:1]))
    for R in (10, 20, 30): (t, g), c = hits(R); f(f'One hit, hole {2*R} m across, at x {c[0]:.0f}, y {c[1]:.0f}', t, g, lost(lambda r, z: dist(c, r, z) <= R, comps2())[1])
    for s in ('port', 'starboard'): t, g = scrape(s); f(f'Scrape along the {s} side, decks 23 and 24', t, g, scrape(s, True)[1])
    aft = {i for i, (z, r) in rooms().items() if r.fp.centroid.y < 0}; f('Everything aft of the gate', aft, aft)
    for s in ('port', 'starboard'): q = {i for i in rooms() if side(i) == s}; f(f'All of {s}: only from outside', set(), q)
    return o
def walks():
    return json.load(open(WALKS)) if os.path.exists(WALKS) else None
def split(s):
    """the same scrape with the corridors of decks 23 and 24 parted between port and starboard: seats left"""
    return left(len(scrape(s, True)[1]))
def sheet_(no, pdf):
    n = B.PEAK_ABOARD; R_ = rows(); (a_, v_, L_) = pod_size(); w = walks(); V = volume(); sc = 1500; k = 1000/sc; Y0, Y1 = -478., 498.; W_ = (Y1-Y0)*k
    s = Sheet(no, 'Seats with one side lost', sc, 'What can take pod rooms, and what else takes people', where=[(0, unary_union([r.fp.buffer(3) for _, r in rooms().values()]))]); s.t(34, 551, 'A  From above, 1:1500. Bow to the right, starboard below. Pod rooms of all decks and what one accident opens', 10, w='bold'); ax = s.view(30, 398, W_, 150, Y0, -112., sc, z=0); T = P.Tags(ax)
    draw(ax, P.T2(G.hull(0)), '#f3f4f5', INK, .3, 1); m = [(z, ids) for z, ids, _ in comps() if z in (0, -4) and len(ids & set(rooms())) == 2 and len({side(i) for i in ids & set(rooms())}) == 2]
    for z, ids, g in [(z, ids, g) for z in (0,) for g, ids, _ in LF.pressure(z)[1] if (z, frozenset(ids)) in m]: draw(ax, P.T2(g), '#f6d9a8', '#c98a1b', .3, 2); c = g.representative_point(); P.side_label(T, P.t2((0, g.bounds[1]+3)), ['One compartment from', 'port to starboard'], 6.5, '#9a6508', reach=(30, 40, 50, 60))
    by = {}; [by.setdefault((round(r.fp.centroid.x), round(r.fp.centroid.y)), []).append(i) for i, (z, r) in rooms().items()]; C_ = dict(port='#bcd3ea', starboard='#bfe5cf', bow='#e4dff3')
    for (x, y), L in by.items(): r = rooms()[L[0]][1]; draw(ax, P.T2(r.fp), C_[side(L[0])], INK, .3, 5); P.side_label(T, P.t2((x, y)), sorted(L), 6, INK, reach=(6, 9, 13, 18, 24, 31, 38))
    for R in (10, 30): c = hits(R)[1]; q = Point(c[:2]).buffer(R); draw(ax, P.T2(q), 'none', RED, .5, 7)
    t, _ = scrape('starboard'); ys = [v for i in t for v in rooms()[i][1].fp.bounds[1::2]]; xm = max(rooms()[i][1].fp.bounds[2] for i in t); P.line(ax, [P.t2((xm+4, min(ys))), P.t2((xm+4, max(ys)))], RED, 1.6, 7); s.t(30+((min(ys)+max(ys))/2-Y0)*k, 398+(-(xm+4)+112)*k-4.5, f'Scrape, {max(ys)-min(ys):.0f} m', 7, RED, ha='center')
    import arch_q as Q_; [draw(ax, P.T2(box(x-.8, y_-1.3, x+.8, y_+1.3)), RED, RED, .8, 9) for z, x, y_ in Q_.PART if z == 0]
    y = s.table(30, 388, [('What happens', 104, 'l'), ('Torn open', 20, 'r'), ('Out of use', 21, 'r'), ('Seats today', 23, 'r'), (f'For {n} people', 28, 'l'), ('With the 8 doors', 30, 'r'), (f'For {n} people', 28, 'l'), ('One more barred', 32, 'l')], R_, 7.2, head='B  Which accident takes pod rooms')
    s.t(30, y-5, 'Out of use: the room is torn open, or the corridor before it belongs to a compartment that is torn open. Then only people in suits get there. Doors of rooms do not hold pressure.', 6.6, SOFT)
    mm = lambda q: f'{q[0]:.0f}, carried {q[1]:.0f}' if w else 'not measured'; mw = max(w['rows'], key=lambda q: q['min']) if w else None; tm = f"{mw['min']:.0f}, carried {mw['carried']:.0f}" if w else 'open'
    Q = [['a', 'Craft in the hangar', CRAFT, 'not known', 'Four fighters, one seat each, two in each bay. No boat or shuttle in the 3D model. Pilot needed. The bays are open to space, so suits'],
         ['b', 'Eight in a pod', '0 now', '-', f'Does not fit: {a_:.1f} m² and {v_:.1f} m³ a pod, so {a_/8:.2f} m² and {v_/8:.2f} m³ each. Asked: {NEED[0]:.2f} and {NEED[1]:.1f}. A pod {8*NEED[0]/(2*POD["r"])-L_:.2f} m longer takes eight'],
         ['c', 'Over to the other side', '0 more', tm, 'Fills the seats there, brings no new ones. Corridors pass from side to side on decks 3 to 6, 23 and 24'],
         ['d', 'Stay aboard', f'{sum(A.people(r) for z in DK for r in DK[z].rooms if r.type == "Storm shelter")} + 880', 'below', f'Shelters and refuges. The last 20 go to storm shelter {MUST[0]}, deck 13; with one more pod room barred also {MUST[1]}. 72 hours on fuel cells'],
         ['e', 'More pod rooms', f'{CAP} a room', '-', f'{-(-(n-left(11))//CAP)} more to port and {-(-(n-left(10))//CAP)} to starboard for a whole side, one more on each with another room barred. No place shown: the outside would change']]
    s.table(30, y-20, [('', 7, 'l'), ('Way', 40, 'l'), ('Seats', 24, 'r'), ('Minutes', 30, 'l'), ('', 262, 'l')], Q, 7.2, head='C  What else takes people')
    if w: s.table(340, 388, [('To the other side, longest walk', 70, 'l'), ('m', 14, 'r'), ('Min', 14, 'r'), ('Carried', 18, 'r'), ('From', 22, 'l'), ('To', 20, 'l')], [[q['what'], f"{q['m']:.0f}", f"{q['min']:.1f}", f"{q['carried']:.1f}", q['from'], q['to']] for q in w['rows']], 7.2, head='D  Walks in the 3D model, no crowd')
    p_, s_ = split('port'), split('starboard'); d_ = n*AIR['co2']; s.notes(['#Answer', f'No single leak or fire takes a side: at most two rooms, 48 seats, are lost. A hole 20 m across still leaves a seat for everybody. A hole of 40 m leaves {left(6)}, and {n-left(6)+CAP} seats are short if one more room is barred.',
        f'A long scrape along the trench takes seven rooms, and today four more on the other side: {left(11)} seats are left, {n-left(11)} short. This is the worst case inside the ship.', 'All rooms of one side are lost only if something outside is in the way of the pods: a wreck, debris, another ship. Then the ship itself is whole.',
        '#Why four more', 'Today, at the bow and at y 159 to 203, one corridor compartment on each of decks 23 and 24 reaches from port to starboard. If one side is torn open, the corridor of the other side loses its air too.',
        '#Eight doors, decided', f'Eight pressure doors part these four compartments, red bars on the plan: {", ".join(f"PD-23-{51+k}" for k in range(4))}, the same on deck 24. Then {min(p_, s_)} seats are left after the scrape. Open in daily use, they shut by themselves without power. With all of them shut every room has a stair within 56 m. They have a hatch for a leaf that is stuck.',
        f'The last {n-min(p_, s_)}: storm shelter {MUST[0]}, 40 places, by name in the muster list. If one more pod room is barred, 24 more go to {MUST[1]}. No boats: the 3D model has none with seats.',
        '#Rooms at a bulkhead', f'15 rooms of decks 23 and 24 have doors on both sides of a bulkhead: one door of each becomes a pressure door, A_model_changes.csv. {sum(len(v) for v in __import__("arch_drive").at_line().values())} more rooms stand at a bulkhead line with doors on one side only: that wall has to be tight, with tight sleeves for ducts, pipes and cables.',
        '#Is the ship habitable after it?', 'Yes, as far as this set can say: the other compartments keep their air. Not checked: strength of the hull after a scrape, and lines and cables in the trench.',
        '#Staying aboard', f'Air is not the limit. All decks but the hangar hold about {V:,.0f} m³. {n} people give {d_:.0f} m³ of CO2 a day: without any filter {AIR["co2"] and V*AIR["limit"]/d_:.0f} days to 2 %, in a quarter of the ship {V/4*AIR["limit"]/d_:.0f} days, if fans move the air.',
        'Heat and power are the limit: with both sides of the reactor plant lost the fuel cells carry life safety for 72 hours (set E). After that nothing is proven.', f'Refuges: 144 with 880 places, {HOURS["refuge"]} hours on paper, no box tested. They stand in the halls. Storm shelters: water for 3 days at 3.5 L a person a day, but without a fan CO2 passes 1 % after 5 hours.',
        '#Recommendation', 'Pods first for the injured and for those with no post. Those with a post aboard take the shelter places.',
        '#The maker of the pods must show', 'Hours of air for six at full load. For eight: a longer pod, seats, straps, air, weight and the push of 5 m/s.', '#Not checked', 'Crowds at doors, panic, smoke in the corridors.'], size=7.2, width=62)
    s.key([(C_['port'], INK, None, 'Pod room, port'), (C_['starboard'], INK, None, 'Pod room, starboard'), (C_['bow'], INK, None, 'Pod room in the hangar block'), ('#f6d9a8', '#c98a1b', None, 'Compartment across the ship, deck 23'), ('line', RED, '-', 'Hole 20 and 60 m across, scrape', .8), (RED, RED, None, 'New pressure door, deck 23')], 247); s.save(pdf)
def jobs(): return [('A-844', sheet_, ('A-844',))]
def points(): return [('Pods: after a scrape along one side 360 seats for 380 people', f'A-844. With the eight new doors on decks 23 and 24, today 264. The last 20 go to storm shelter {MUST[0]}. The pod rooms of the other side have to be free to leave', 'Lead')]
