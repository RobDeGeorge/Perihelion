"""Fire contacts for the lead dump, asked for by sets E and C (E-720, C-740): seven rooms, each contact closes when two detectors of the room see fire. Detectors for the hot halls, their places and what they see; the contact of the fire pumps that stops the fans. Sheet F-240.
places() gives the detectors that are new in the list of the ship; fire_halls.devices() puts them last, so no address moves."""
import functools, itertools
import plumb_types
from plumb_draw import *
from plumb_stores import words, HOT, COLDB, SPAR, VESS, HPUMP, PLATE, DRUM, heat_on, sb
import halls as HL
W, HE = HL.HALL, HL.HEAT; HALLB = (-W['hx'], W['y0'], W['hx'], W['y1'])
ROOMS = [('FAX-PL-1', 'Reactor hall', 'RCT', HALLB), ('FAX-PL-2', 'Heat exchanger hall forward, starboard', 'HX', HOT), ('FAX-PL-3', 'Heat exchanger hall forward, port', 'HX', (-HOT[2], HOT[1], -HOT[0], HOT[3])), ('FAX-PL-4', 'Heat exchanger hall aft, starboard', 'HX', COLDB), ('FAX-PL-5', 'Heat exchanger hall aft, port', 'HX', (-COLDB[2], COLDB[1], -COLDB[0], COLDB[3])), ('FAX-PL-6', 'Battery room 06RC09', '06RC09', None), ('FAX-PL-7', 'Battery room 06RC08', '06RC08', None)]
CAB = ('IL-PL-U', 'IL-PL-L'); PANEL = 'FACP-06R'; TA, TC, RATE = 60., 105., 11.          # degC of the air at most, of the heat cable; K the cable must be over the air, NFPA 72
RED = '#c01818'
RNG, CONE = 40., 45.          # m and half angle of a flame detector for a pan fire of 0.1 m2: makers give up to 60 m on the axis, less at the edge; assumed
ZIR, SEE = dict(RCT=-14., HX=-13.), 1.          # height of the flame detectors; m over the floor of the fire they must see
@functools.lru_cache(None)
def blocks(k):
    """what stands in the way of the view: [(shape, z from, z to)]"""
    if k == 'HX': o = [(Point(x, y).buffer(5.4), -20.4, 14.4) for x, y in VESS]+[(Point(x, y).buffer(1.9), -24., -16.2) for x, y in HPUMP]+[(box(*b), -24., -17.4) for b in PLATE]; return o
    import arch_tanks as TK, fire_sodium as FNA; from shapely.ops import polygonize
    o = [(box(*b), W['z0'], FNA.ZHOOD) for b in FNA.CELLS.values()]+[(Point(0, -344).buffer(13.6), W['z0'], 14.)]; Z = (-31., -29.5, -27., -23., -19., -15.)
    for a, z, b in zip((W['z0'],)+tuple((p+q)/2 for p, q in zip(Z, Z[1:])), Z, tuple((p+q)/2 for p, q in zip(Z, Z[1:]))+(-13.,)): o += [(g, a, b) for g in polygonize(unary_union(TK.cut('reactor', 2, z))) if .5 < g.area < 900]
    return o
def sees(p, aims, F, B):
    """which fires of F a detector at p sees, for each of its aims (deg in plan from +x, deg down)"""
    import shapely
    d = F-np.array(p); L = np.linalg.norm(d, axis=1); free = L <= RNG
    for g, z0, z1 in B:
        s0, s1 = (z0-p[2])/d[:, 2], (z1-p[2])/d[:, 2]; s0, s1 = np.clip(np.minimum(s0, s1), 0, 1), np.clip(np.maximum(s0, s1), 0, 1); k = free & (s1 > s0)
        if k.any(): a = np.array(p[:2])+d[k, :2]*s0[k, None]; b = np.array(p[:2])+d[k, :2]*s1[k, None]; free[k] = ~shapely.intersects(g, shapely.linestrings(np.stack([a, b], 1)))
    o = []
    for a, t in aims: a, t = math.radians(a), math.radians(t); u = np.array([math.cos(a)*math.cos(t), math.sin(a)*math.cos(t), -math.sin(t)]); o.append(free & (d@u >= L*math.cos(math.radians(CONE))))
    return o
@functools.lru_cache(None)
def eyes(k, b, n):
    """n flame detectors on the walls of a room, chosen one after the other so that as much floor as possible lies in the view of two: ([(x, y, z, aim)], part of the floor seen by two, by one)"""
    z = W['z0'] if k == 'RCT' else HE['z0']; B = blocks(k); solid = unary_union([g for g, a, _ in B if a < z+SEE]); x0, y0, x1, y1 = b
    F = [(x, y, z+SEE) for x in np.arange(x0+1, x1, 2.) for y in np.arange(y0+1, y1, 2.) if solid.distance(Point(x, y)) > .3]
    C = [((x, y, ZIR[k]), (a, t)) for x, y, w in [(x, yy, 90 if yy == y0+.4 else -90) for x in np.linspace(x0+.4, x1-.4, 9 if k == 'HX' else 13) for yy in (y0+.4, y1-.4)]+[(xx, y, 0 if xx == x0+.4 else 180) for y in np.linspace(y0+.4, y1-.4, 7 if k == 'HX' else 13) for xx in (x0+.4, x1-.4)] for a in (w-45, w, w+45) for t in (25., 40.) if not any(a_ < ZIR[k] < b_ and g.distance(Point(x, y)) < .3 for g, a_, b_ in B)]
    FF_ = np.array(F); Z_ = {}; [Z_.setdefault(b_[1:], []).append(b_[0]) for b_ in B]; BU = [(unary_union(v), *q) for q, v in Z_.items()]; P_ = {}; [P_.setdefault(p, []).append(a) for p, a in C]; M = np.array([m for p, a in P_.items() for m in sees(p, a, FF_, BU)]); c = np.zeros(len(F), int); o = []
    for _ in range(n):
        g = [(np.minimum(c+m, 2).sum()*1e4+m.sum(), -i) for i, m in enumerate(M) if all(math.dist(C[i][0], p) > 1. for p, _ in o)]; i = -max(g)[1]; c += M[i]; o.append(C[i])
    return o, float((c >= 2).mean()), float((c >= 1).mean())
TRAY = [('FPC-A', 12., -304.2, 18.), ('FPC-B', -12., -304.2, 18.), ('FPC-A-S', 33.6, -332., -34.8), ('FPC-A-P', -33.6, -332., -34.8), ('FPC-B-S', 33.3, -344., -34.8), ('FPC-B-P', -33.3, -344., -34.8)]          # ways of the plate cables of set E, routes/E.json: middle of each piece with a heat cable of its own
TRAY2 = [(f'FPC-{h}-{s}{i}', k*37.4, y, -34.8) for h, i, y in (('A', 1, -308.4), ('B', 1, -342.8), ('A', 2, -357.2), ('B', 2, -381.2)) for s, k in (('S', 1), ('P', -1))]          # branches through the double wall into the four halls
N_IR = dict(RCT=24, HX=8)
@functools.lru_cache(None)
def rooms():
    o = []
    for t, nm, k, b in ROOMS:
        if b is None: o.append((t, nm, k, b, [], [], None)); continue
        sg = -1 if k == 'HX' and b[0] < 0 else 1; b_ = b if sg > 0 else (-b[2], b[1], -b[0], b[3]); E_, two, one = eyes(k, b_, N_IR[k]); E_ = [((sg*p[0], p[1], p[2]), a if sg > 0 else (180-a[0], a[1])) for p, a in E_]
        if k == 'RCT': import fire_sodium as FNA; H = [(*FNA.over(c), -24.4, f'heat cable {TC:.0f} degC over the sodium pipes of {c}') for c in FNA.NAMES]+[(x, y, z, f'heat cable {TC:.0f} degC along the plate cables {q}') for q, x, y, z in TRAY]
        elif b_ == HOT: H = [(sg*x, y, -15.8, f'heat cable {TC:.0f} degC round pump {i+1}') for i, (x, y) in enumerate(HPUMP)]+[(sg*38., -325., -2., f'heat cable {TC:.0f} degC in the cable ladders')]
        else: H = [(sg*(DRUM[0]-1.), (DRUM[1]+DRUM[3])/2, 7.6, f'heat cable {TC:.0f} degC under the cold drum'), (sg*38., -369., -2., f'heat cable {TC:.0f} degC in the cable ladders')]
        if k == 'HX': H += [(x, y, z, f'heat cable {TC:.0f} degC along the plate cables {q}') for q, x, y, z in TRAY2 if x*sg > 0 and b[1] <= y <= b[3]]
        o.append((t, nm, k, b, E_, H, (two, one)))
    return o
def last(): return [(k, 'IR', *p, f'flame, {t}') for t, _, k, _, E_, _, _ in rooms() for p, _ in E_]+[(k, 'H', *h[:3], f'{h[3]}, {t}') for t, _, k, _, _, H, _ in rooms() for h in H]
FAN = 'FAX-FP'; PUMPS = 'FP-03, FP-12, FP-22'
def points_c():
    V = [(PANEL, f'{t}: fire in the {nm[0].lower()+nm[1:]}, contact {j+1}', 'DO', '', f'hard wire to {c}: closes when two detectors of the room see fire; open on a fault') for t, nm, *_ in ROOMS for j, c in enumerate(CAB)]
    return V+[(PANEL, f'{t}: fault of a contact or its wire', 'DI', '', 'fire command panel and set C') for t, *_ in ROOMS]+[(PANEL, f'{FAN}-{j}: start order of a fire pump', 'DO', '', f'hard wire to {w}: supply and return fans stop while the ship hangs on one fuel cell unit; smoke fans stay') for j, w in ((1, 'set C, C-740'), (2, 'set E, E-720'))]
def rows():
    n = lambda t, k: next(len(E_ if k == 'IR' else H) for q, _, _, _, E_, H, _ in rooms() if q == t)
    return [(t, nm, '2 of '+(f"{n(t, 'IR')+4*(k == 'RCT')} flame + {n(t, 'H')} heat cable" if b else '4 smoke, in the list since the start')+(' + 4 smoke by pipe' if k == 'RCT' else ''), f'{v[0]*100:.0f} %' if v else '', f'{v[1]*100:.0f} %' if v else '') for t, nm, k, b, _, _, v in rooms()]
def cause(): return [('Two detectors in a room with field plates or their batteries, F-240', '1 2 4 5 19'), ('Fire pump runs and only one fuel cell unit feeds the ship, F-240', '7 19')]
def open_points(): return [('Fire contacts for the lead dump: radiation', 'The dose at the detectors in the reactor hall and in the heat exchanger halls is not known. Electronics of a flame detector last to about 100 Gy (assumed). If there is more, the heads stand behind the wall and look through a tube.', 'Reactor designer, set F'), ('Fire contacts for the lead dump: cables of the plates', 'A fire inside a closed cabinet or tray is seen late by a flame detector. A heat cable lies along every way FPC of set E in the shafts, in the hollow floor and through the double walls. Beyond them, in the heat exchanger halls, set E has not drawn the cables to the plates.', 'Set E')]
def sheet_240(pdf):
    from fire_plan import KIND, marks; from plumb import keys; import fire_sodium as FNA; dot = FNA.dot
    R = {q[0]: q for q in rooms()}; k = 400; s = Sheet('F-240', 'Fire contacts for the lead dump', k, 'Seven rooms, two detectors each, wires to IL-PL-U and IL-PL-L', where=[(0, box(*HALLB)), *[(0, box(*q[3])) for q in ROOMS[1:5]]]); IRC, HC = KIND['IR'][1], KIND['H'][1]
    s.t(26, 562, 'A  Detectors at the floors, bow to the right, 1:400', 10, w='bold'); ax = s.view(26, 134, 214, 424, -386.6, -84.6, k, z=W['z0']); draw(ax, T2(box(*HALLB)), '#fbf9f5', INK, .5, 1)
    for g, _, _ in blocks('RCT')[5:]: draw(ax, T2(g.intersection(box(*HALLB))), '#e6e9ec', '#8a959f', .15, 1.4)
    draw(ax, T2(Point(0, -344).buffer(13.6)), '#e9ecef', '#8a959f', .3, 1.7); label(ax, *t2((0, -344)), 'reactor', 2.4, SOFT)
    for c, b in FNA.CELLS.items(): draw(ax, T2(box(*b)), '#fff0e6', FNA.NAC, .5, 3); label(ax, *t2(FNA.at(c, 0, 0)), c, 2.2, INK)
    [heat_on(ax, q, False) for q in (1, -1)]; pl = Placer(s, ax); i = 0
    for t, nm, kk, b, E_, H, v in rooms():
        if not b: continue
        for (x, y, z), (a, dn) in E_:
            w = [(x+math.cos(math.radians(a+d))*9, y+math.sin(math.radians(a+d))*9) for d in (-45, -22, 0, 22, 45)]; draw(ax, T2(Polygon([(x, y)]+w).intersection(box(*b))), IRC, 'none', 0, 3.4, alpha=.16); dot(ax, t2((x, y)), *KIND['IR'][:2], 4.6)
        for h in H: dot(ax, t2(h[:2]), *KIND['H'][:2], 4.2)
    for t, x, y in (('FAX-PL-1', 12, -316), ('FAX-PL-2', 60, -340), ('FAX-PL-3', -60, -340), ('FAX-PL-4', 60, -358.6), ('FAX-PL-5', -60, -358.6)): label(ax, *t2((x, y)), t, 2.3, RED, weight='bold', rotation=90)
    label(ax, *t2((80.6, -350)), 'spar', 1.9, SOFT)
    y = s.table(262, 556, [('Contact', 24, 'l'), ('Room', 82, 'l'), ('Closes when', 82, 'l'), ('Two see', 20, 'r'), ('One sees', 20, 'r')], rows(), 7.4, row=6.6, head='B  The contacts. Part of the free floor where two or one flame detectors see a fire 1 m high')
    # line
    s.t(262, y-14, 'C  One contact, no scale', 10, w='bold'); yb = y-52; F_ = '#fdeeee'
    flow_box(s, 262, yb+14, 54, 14, 'Detector 1', 'loop 1', '#fff7dd', size=7.5); flow_box(s, 262, yb-10, 54, 14, 'Detector 2', 'loop 2', '#fff7dd', size=7.5); flow_box(s, 344, yb+2, 62, 16, PANEL, 'two agree within 60 s', '#fbe9e7', size=7.5)
    for q, dy, w in ((CAB[0], 14, 'way 1'), (CAB[1], -10, 'way 2')): flow_box(s, 446, yb+dy, 58, 14, q, 'room 06RC07' if dy > 0 else 'room 05RS01', '#eef4fb', size=7.5); s.p.plot([406, 426, 426, 446], [yb+10, yb+10, yb+dy+7, yb+dy+7], c=RED, lw=1.3); s.t(475, yb+dy-3.6 if dy < 0 else yb+dy+16., w, 6.4, ha='center')
    [s.p.plot([316, 330, 330, 344], [yb+dy+7, yb+dy+7, yb+10, yb+10], c=INK, lw=1.) for dy in (14, -10)]
    words(s, 262, yb-22, ['What it is for', 'Set C counts the strings of the field plates that work. Under 60 % of them and a fire in one of these rooms: the lead goes down at once. A fire alone never dumps the lead.', 'Wire', f'Fixed wire that burns for 2 h, one contact for each cabinet, two different ways, drawn by set E: IL-PL-F-U on deck 6, IL-PL-F-L up to deck 5. The contact is open at rest and closes at a fire. A broken wire, a dead panel or a lost loop leaves it open and rings as a fault. Then set C still has its other limit, under 50 % of the strings, without fire.', 'One panel', f'All seven come from {PANEL}. It needs a second processor; it has its own battery. If the whole panel is lost, no contact closes.'], 78)
    words(s, 424, yb-22, ['Kind of detector', f'The air near the machines may reach {TA:.0f} °C (set E). A heat detector of 57 °C would ring all day. The heat cable rings at {TC:.0f} °C, {TC-TA:.0f} K over the air; {RATE:.0f} K is the least of NFPA 72. It lies 1 m or more from hot shells.', 'Triple infrared sees burning oil, cable and plastic. It does not see burning sodium well, because sodium makes no CO2. For sodium the 4 sampling units over the pipes and the heat cable count.', 'Smoke detectors on the ceiling do not count: warm air holds the smoke down, and they stand near the radiators. The beams of F-208 ring, but do not close the contact.', 'Two agree', 'Any two of the room, of any kind. One detector rings and brings a person. A detector with a fault does not count.'], 78)
    words(s, 586, yb-22, ['Fire pumps and fans', f'The first start order of {PUMPS} closes {FAN}-1 and -2, before the pump runs; 2 s later the pump starts. While one fuel cell unit alone feeds the ship, they stop the supply and return fans, so the pump gets its power. Smoke fans and the air of refuges stay.', 'How much is seen', f'Rays from each detector to a fire 1 m over the floor, every 2 m. Big machines are in the way, pipes are not. The rest lies between machines. In the reactor hall 4 more look along the sodium gutters, F-229. Range {RNG:.0f} m, {CONE:.0f}° to each side.'], 60)
    y = s.notes(['#State', 'A concept. Detectors are in F_devices.csv, points in points_F.csv.', '#Height', f'Flame detectors at {ZIR["RCT"]:.0f} m in the reactor hall and {ZIR["HX"]:.0f} m in the heat exchanger halls, on brackets on the wall, turned down 25 or 40°.', '#Assumed', f'Range {RNG:.0f} m for a pan of 0.1 m². 60 s for two to agree.', '#Not known', 'Radiation at the detectors. The reactor designer has to give the dose.', 'Ways of the plate cables beyond the double wall, in the heat exchanger halls: not drawn by set E.', '#Plate cables', 'Ways FPC-A and FPC-B of set E: 2 shafts, 4 trunks in the hollow floor, 8 branches through the double walls. Each has its own heat cable.', '#Not checked', 'Pipes and ducts in the view. Upper half of the halls, over 0 m: only heat cable and sampling pipes there.', '#Test', 'Once a year with a lamp; the contact to the cabinets is blocked with a key while people test, and rings.', '#See also', 'C-740, E-720, F-208, F-229, F-702'], size=8.2)
    marks(s, [(*KIND['IR'][:2], f"Flame detector, {sum(len(q[4]) for q in rooms())}"), (*KIND['H'][:2], f'Heat cable {TC:.0f} °C, {sum(len(q[5]) for q in rooms())}')], y-3); s.bar(26, 120, k); finish(s, pdf)
def jobs(): return [('F-240', sheet_240, ())]
def checks():
    for t, nm, k, b, E_, H, v in rooms():
        if v: check(v[1] >= .95 and v[0] >= .85, f'{t}: part of the floor in the view of two flame detectors at least 0.85, of one at least 0.95', f'{v[0]:.2f}, {v[1]:.2f}')
    check(TC-TA >= RATE, 'Heat cable: K over the hottest air', TC-TA)
