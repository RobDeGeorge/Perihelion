"""Hangar check for the new inner pressure walls (Captain, 31 December; S-167): each wall at x ±8 becomes 0.9 m deep from floor to roof and the bays give the room, so the wall face in a bay is at |x| 8.9. Counted from that face: reach of the crane, places of craft and pads, the way past the parked panels, the ways out, and the lists of what goes through the two walls. Table N of A-845, schedules/A_hangar_check.csv, A_hangar_wall_openings.csv; rows for A_model_changes.csv."""
import os, csv, json, math, heapq, functools
import arch_locks as L, arch_data as A, basis as B
from sheet import *
HERE = os.path.dirname(os.path.abspath(__file__))
I0, DEEP = L.I, .9; FACE = I0+DEEP; MID = I0+DEEP/2          # old face of the island wall, depth of the new wall, its face in the bay, its middle
F0, DK_, TOP_, YA, YB = L.F0, L.DK_, L.CEIL_, L.YA, L.YB
PASS_ = (212., 222.); POSTS = [(PASS_[0]-DEEP, PASS_[0]), (PASS_[1], PASS_[1]+DEEP)]          # y of the passage; y of the two box posts 900 x 900 beside it, inside the depth of the wall
# crane of the 3D model, source/build_hangar.py: rails at x 13 and 38, end carriages 0.8 wide and 2.4 long, crab 1.6 wide
RAIL_X, RAIL_Y, TRUCK, CRAB = (13., 38.), (191.2, 242.8), (.8, 2.4), 1.6
HOOK_X = (RAIL_X[0]+TRUCK[0]/2+CRAB/2, RAIL_X[1]-TRUCK[0]/2-CRAB/2); HOOK_Y = (RAIL_Y[0]+TRUCK[1]/2, RAIL_Y[1]-TRUCK[1]/2); HOOK_OLD = (YA+.5+TRUCK[1]/2, YB-.5-TRUCK[1]/2)
PADS, PX, PAD_R = (199., 217., 235.), 26., 7.6; CRAFT = (PX-6.05, PX+5.43, 5.35)          # pads; a fighter on its pad: x from, x to, half length in y
PYLON = (10.6, 11.8); GALLERY = 10.6; LANE = (12., 15.)          # fuel and power pylons, edge of the gallery at z -52, painted walk lane
ALCOVE = {'stern': ((29., 38.), YA+.5), 'bow': ((23., 32.), YB-.5)}          # goods alcoves: x of the mouth, y of the face of the cross wall
SETDOWN = {'stern': (32., HOOK_Y[0], HOOK_X[1], HOOK_Y[0]+2.6), 'bow': (32., HOOK_Y[1]-3., 34.6, HOOK_Y[1])}          # proposed set down fields under the hook, clear of the fighters
LIMIT = B.WALK_MAX
def park(pitch):
    """parked panels of the starboard bay with a given floor width each: [(box, True at the stern)]"""
    o = []
    for st, y, n in ((True, L.OPEN[0], 10), (False, L.OPEN[1], 8)): x = L.edge(y)-.3; o += [(box(x-(k+1)*pitch, *((y, x-k*pitch, y+L.PT_) if st else (y-L.PT_, x-k*pitch, y))), st) for k in range(n)]
    return o
def free_way(pitch):
    """(stern, bow): free way between the new wall face and the inner end of the parked panels"""
    return tuple(min(g.bounds[0] for g, s in park(pitch) if s == st)-FACE for st in (True, False))
STAIRS = {'A': ((FACE, 200.), [(FACE, 200.), (4.1, 202.6), (2.5, 202.6), (2.5, 200.1)]), 'D': ((FACE, 233.), [(FACE, 233.), (1.7, 234.9), (1.7, 242.5), (3.2, 242.5), (3.2, 239.9)])}          # door of the bay, then the walk inside the island to the door of the stair: straight legs round the shafts
leg = lambda P_: sum(math.dist(a, b) for a, b in zip(P_, P_[1:]))
def walk(seeds, extra=(), step=.5):
    """walk over the floor of the starboard bay from the new wall face, round fighters, pylons and extra -> {(x, y): m}. seeds = [((x, y), m already walked behind that door)]"""
    O = [box(PYLON[0]-.2, y-5.4, PYLON[1]+.2, y-3.8) for y in PADS]+[box(CRAFT[0]-.5, y-5.4, CRAFT[1]+.5, y+5.4) for y in (PADS[0], PADS[2])]+list(extra); g = {}
    for i in range(int(math.ceil((FACE+.4)/step)), 84):
        for j in range(int((YA+.75)/step), int((YB-.75)/step)+1):
            x, y = i*step, j*step
            if x < L.edge(y)-.5 and not any(o.contains(Point(x, y)) for o in O): g[i, j] = 9e9
    H_ = []
    for (x, y), m in seeds: k = min(g, key=lambda k: math.dist((k[0]*step, k[1]*step), (x, y))); d = m+math.dist((k[0]*step, k[1]*step), (x, y)); g[k] = min(g[k], d); H_.append((g[k], k))
    heapq.heapify(H_)
    while H_:
        d, (i, j) = heapq.heappop(H_)
        if d > g[i, j]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k = (i+a, j+b)
                if k in g and d+step*math.hypot(a, b) < g[k]-1e-9: g[k] = d+step*math.hypot(a, b); heapq.heappush(H_, (g[k], k))
    return g
@functools.lru_cache(None)
def ways():
    """{case: (farthest place to a tight door of the bay, to stairs A, to stairs D, to the nearer of the two, m2 of floor cut off)}"""
    D = [((FACE, 200.), 0.), ((FACE, 233.), 0.), ((20., YA+.5), 0.), ((18., YB-.5), 0.)]; o = {}
    for n, ex in (('panels shut', []), ('panels open, 3.19 m each', [g.buffer(.3) for g, _ in park(L.PITCH)]), ('panels open, upright, 3.00 m each', [g.buffer(.3) for g, _ in park(L.PW_)])):
        f = lambda S: walk(S, ex); d = f(D); a = f([(STAIRS['A'][0], leg(STAIRS['A'][1]))]); dd = f([(STAIRS['D'][0], leg(STAIRS['D'][1]))]); ok = lambda g: [v for v in g.values() if v < 9e8]
        o[n] = (max(ok(d)), max(ok(a)), max(ok(dd)), max(min(a[k], dd[k]) for k in a if min(a[k], dd[k]) < 9e8), sum(v > 9e8 for v in a.values())*.25)
    return o
# ---- openings of set A in the two walls, each side the same. (name, deck, y from, y to, z from, z to, kind)
OPEN_A = [('Door of the Ready room, D-38-06 starboard, D-38-07 port', 38, 199.2, 200.8, F0, F0+2.4, 'door'), ('Window of the Ready room, stern', 38, 190.2, 197.2, F0+1, F0+2.6, 'window'), ('Window of the Ready room, bow', 38, 202.8, 209.8, F0+1, F0+2.6, 'window'),
          ('Mouth of the passage, D-38-08 starboard, D-38-09 port', 38, PASS_[0], PASS_[1], F0, F0+6, 'gate'), ('Gate of the Hangar workshop, D-38-10 starboard, D-38-11 port', 38, 230., 236., F0, F0+4.2, 'gate'),
          ('Door of Flight control from the gallery, no number', 36, 205.2, 206.8, DK_, DK_+2.4, 'door'), ('Window of Flight control', 36, 208.5, 229.5, DK_+.95, DK_+2.9, 'window')]
def becomes(n, k, y0, y1):
    if 'passage' in n: return 'open: one gate in the middle of the passage (A195) leaves the mouth without a leaf, so the side walls and the ceiling of the passage would have to hold the pressure and the posts carry no gate. Proposed: a pressure gate in a tight frame between the two posts of each wall, 10.00 x 6.00, two in all. For the Captain'
    if k == 'door': return 'pressure door in a tight frame, 0.9 m deep, clear size kept, leaf on the island side'
    if k == 'gate': return 'pressure gate in a tight frame, 0.9 m deep, clear size kept'
    if 'Flight' in n: a, b = POSTS; return f'three fixed pressure windows in tight frames, since the two posts run through it: y {y0:.1f} to {a[0]:.1f}, {a[1]:.1f} to {b[0]:.1f}, {b[1]:.1f} to {y1:.1f}. Glass {y1-y0-2*DEEP:.1f} m long of {y1-y0:.1f}'
    return 'fixed pressure window in a tight frame, panes between the webs of the wall: set S says how wide a pane may be'
def openings():
    """rows of A_hangar_wall_openings.csv, set A: the model source/build_hangar.py and our door list"""
    tags = {e['tag'] for z in (-60, -52, -48) for e in A.doors(z)}; assert {'D-38-06', 'D-38-07', 'D-38-08', 'D-38-09', 'D-38-10', 'D-38-11'} <= tags; o = []
    for sx, side in ((1, 'starboard, x 8.0 to 8.9'), (-1, 'port, x -8.9 to -8.0')):
        for n, dk, y0, y1, z0, z1, k in OPEN_A: o.append(['A', k, n, dk, side, f'{sx*MID:.2f}', f'{(y0+y1)/2:.2f}', f'{z0:.2f} to {z1:.2f}', f'{y1-y0:.2f} x {z1-z0:.2f}', becomes(n, k, y0, y1)])
        o.append(['A', 'none', 'Deck 35, rooms 35HM01 to 35HM06 behind the wall', 35, side, f'{sx*MID:.2f}', '203.00 to 234.50', '-48.00 to -42.00', 'none', 'no opening of set A: the wall stays shut from z -48 to the roof'])
    return o
TRADE = 'MPFET'
@functools.lru_cache(None)
def crossings():
    """every run of routes/M, P, F, E, T.json that goes through a wall, 8.0 to 8.9 from the middle, between y 186 and 248, z -60 to -42: [(set, tag, system, size mm, side, y, z, how)]"""
    o = {}
    for k in TRADE:
        for q in json.load(open(f'{HERE}/routes/{k}.json')):
            sz = f"{q['w']*1e3:.0f} x {q['h']*1e3:.0f}" if 'w' in q else f"{q['d']*1e3:.0f}"
            for a, b in zip(q['pts'], q['pts'][1:]):
                for sx in (1, -1):
                    xa, xb = sx*a[0], sx*b[0]
                    if max(xa, xb) <= I0 or min(xa, xb) >= FACE or min(xa, xb) < 0: continue
                    thru = (xa-MID)*(xb-MID) < 0; t = (MID-xa)/(xb-xa) if thru else .5; y, z = a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])          # through: the run passes the middle of the wall; else it lies in its depth
                    if YA <= y <= YB and F0 <= z <= TOP_+.01: o.setdefault((k, q['tag'], q['sys'], sz, sx, round(y, 1), round(z, 1), thru), 0)
    return sorted((k, t, s, sz, 'starboard' if sx > 0 else 'port', y, z, 'goes through the wall' if th else 'runs inside the depth of the new wall') for k, t, s, sz, sx, y, z, th in o)
def crossing_rows(): return [[k, 'duct' if k == 'M' else 'pipe' if k in 'PF' else 'cable', f'{t}, {s}', 38 if z < DK_ else 36 if z < DK_+4 else 35, ('starboard, x 8.0 to 8.9' if sd[0] == 's' else 'port, x -8.9 to -8.0'), f'{(MID if sd[0] == "s" else -MID):.2f}', f'{y:.1f}', f'{z:.1f}', sz+' mm', f'{how}: tight sleeve, by set {k}' if 'through' in how else f'{how}: moves out of it or gets a tight casing, by set {k}'] for k, t, s, sz, sd, y, z, how in crossings()]
def count():
    c = crossings(); return {k: (sum(q[0] == k and 'through' in q[7] for q in c), sum(q[0] == k and 'inside' in q[7] for q in c)) for k in TRADE}
@functools.lru_cache(None)
def results():
    """[(item, result, fits: yes | no | open, proposed)] for A_hangar_check.csv and table N of A-845"""
    w = ways(); s3, b3 = free_way(L.PITCH); s0, b0 = free_way(L.PW_); c = count(); thru = sum(v[0] for v in c.values()); ins = sum(v[1] for v in c.values()); ws, wo, wu = (w[k] for k in w); nA = sum(r[1] != 'none' for r in openings())
    return [('1 Crane rails at x 13 and 38', f'{RAIL_X[0]-.25-FACE:.2f} m from the new wall, {RAIL_X[0]-.25-I0:.2f} before. Reach across the bay as before', 'yes', ''),
        ('1 Hook, rails 5 m shorter', f'x {HOOK_X[0]:.1f} to {HOOK_X[1]:.1f}, y {HOOK_Y[0]:.1f} to {HOOK_Y[1]:.1f}; y {HOOK_OLD[0]:.1f} to {HOOK_OLD[1]:.1f} before', 'yes', ''),
        ('1 Three pads with fighters', f'under the hook, {CRAFT[0]-HOOK_X[0]:.2f} m spare in x, {PADS[0]-CRAFT[2]-HOOK_Y[0]:.2f} m in y. Outer {HOOK_Y[0]-(PADS[0]-PAD_R):.1f} m of the end rings not', 'yes', ''),
        ('1 Goods in front of the alcoves', f'hook ends {HOOK_Y[0]-ALCOVE["stern"][1]:.1f} m before the cross walls, {HOOK_OLD[0]-ALCOVE["stern"][1]:.1f} m before', 'no', f'set down fields under the hook, x 32.0 to {SETDOWN["stern"][2]:.1f} at y {SETDOWN["stern"][1]:.1f} to {SETDOWN["stern"][3]:.1f} and x 32.0 to 34.6 at y {SETDOWN["bow"][1]:.1f} to {SETDOWN["bow"][3]:.1f}; the loader takes the goods on'),
        ('2 Pads, fighters, pylons, walk lane', f'all stay. From the new wall: pylons {PYLON[0]-FACE:.2f} m, lane {LANE[0]-FACE:.2f} m, pad rings {PX-PAD_R-FACE:.2f} m, fighters {CRAFT[0]-FACE:.2f} m', 'yes', ''),
        ('2 Posts 0.9 x 0.9 beside the passage', f'y {POSTS[0][0]:.1f} to {POSTS[0][1]:.1f} and {POSTS[1][0]:.1f} to {POSTS[1][1]:.1f}, inside the wall: nothing in the bay is touched', 'yes', ''),
        ('2 At the old wall, each bay', f'three desks, four mask boxes, signs, lamps move {DEEP} m. Gallery at z -52: {GALLERY-FACE:.2f} m wide, {GALLERY-I0:.2f} before', 'yes', ''),
        ('2 Fighters to the parked panels', f'{PADS[0]-CRAFT[2]-L.OPEN[0]-L.PT_:.2f} m at stern and bow, as before', 'yes', ''),
        ('3 Free way past the panels, stern, bow', f'{s3:.2f} and {b3:.2f} m with {L.PITCH:.2f} m of floor a panel; 1.20 asked, {s3+DEEP:.2f} and {b3+DEEP:.2f} before', 'no', f'park the panels upright, 3.00 m each as S-167 counts them: {s0:.2f} and {b0:.2f} m. Set S: head rail over the floor rail there'),
        ('3 Stern strip behind the panels', f'{wo[4]:.0f} m² with door D-38-03, gallery stair and stern alcove are cut off while the mouth is open', 'no', 'the same fix; goods to the alcoves only with the mouth shut'),
        ('4 Farthest place to a tight door', f'{ws[0]:.0f} m panels shut, {wo[0]:.0f} m open, {wu[0]:.0f} m open and upright; limit {LIMIT:.0f} m', 'yes' if max(ws[0], wo[0], wu[0]) <= LIMIT else 'no', ''),
        ('4 Farthest place to stairs A or D', f'{ws[3]:.0f} m panels shut, {wo[3]:.0f} m open, {wu[3]:.0f} m open and upright. A alone {ws[1]:.0f}, D alone {ws[2]:.0f} m', 'yes' if max(ws[3], wo[3], wu[3]) <= LIMIT else 'no', ''),
        ('5 Openings of set A in the two walls', f'{nA}: {sum(r[1] == "door" for r in openings())} doors, {sum(r[1] == "gate" for r in openings())} gates, {sum(r[1] == "window" for r in openings())} windows; none on deck 35', 'open', 'A_hangar_wall_openings.csv'),
        ('5 Flight control window, 21.0 m', f'both posts run through it: three windows, {21.-2*DEEP:.1f} m of glass', 'open', 'three fixed pressure windows'),
        ('5 Mouth of the passage, 10 x 6', 'the gate stands in the middle of the passage, the new walls have no leaf there', 'open', 'a pressure gate between the posts of each wall. For the Captain'),
        ('5 Ducts, pipes, cables of other sets', f'{thru} go through: '+', '.join(f'{k} {c[k][0]}' for k in TRADE)+f'. {ins} more run inside the new depth: '+', '.join(f'{k} {c[k][1]}' for k in TRADE if c[k][1]), 'open', 'tight sleeves, each set its own')]
def table(s, x, y):
    """table N of A-845"""
    R = [[a[2:], b, f] for a, b, f, p in results() if a[0] in '1234']+[['Way past, panels parked upright', results()[8][3].split(': ', 1)[1].split('. ')[0]+': proposed, set S to confirm', ''], ['Through the two walls', 'doors, gates, windows, pipes, ducts, cables: schedules/A_hangar_wall_openings.csv', 'open']]
    return s.table(x, y, [('Counted from the new wall face at x ±8.9', 47, 'l'), ('', 103, 'l'), ('Fits', 8, 'l')], R, 6, head='N  Inner pressure walls 0.9 m deep: what it does to the bays')
def rows():
    """[(where, deck, what, x, y, size, why)] for A_model_changes.csv, state: not before the Captain says so"""
    why = 'Captain, 31 December; S-167. A-845 table N'; o = []
    for sx, n, nm in ((1, 'A', '38HS01'), (-1, 'B', '38HP01')):
        o.append((f'Hangar bay {n}, inner wall', 38, f'pressure wall {DEEP} m deep from floor z {F0:.0f} to roof z {TOP_:.0f} in the place of the light wall of the island: x {sx*I0:.1f} to {sx*FACE:.1f}, y {YA:.0f} to {YB:.0f}. The bay gives the {DEEP} m, room {nm} ends at x {sx*FACE:.1f}; the island keeps its rooms. Doors, gates and windows in tight frames {DEEP} m deep: A_hangar_wall_openings.csv', f'{sx*MID:.2f}', f'{(YA+YB)/2:.2f}', f'{DEEP:.2f} x {YB-YA:.2f} x {TOP_-F0:.2f}', why))
        for a, b in POSTS: o.append((f'Hangar bay {n}, post beside the passage', 38, f'box post 900 x 900 from floor to roof inside the depth of the wall, x {sx*I0:.1f} to {sx*FACE:.1f}, y {a:.1f} to {b:.1f}. The window of Flight control ends at the post', f'{sx*MID:.2f}', f'{(a+b)/2:.2f}', f'0.90 x 0.90 x {TOP_-F0:.2f}', why))
        o.append((f'Hangar bay {n}, things at the old wall', 38, f'move {DEEP} m into the bay with the wall face: three desks y 225.0 to 229.5 (x {sx*FACE:.1f} to {sx*(FACE+.55):.2f}), mask boxes at y 195.0, 210.5, 225.0, 240.0 (x {sx*(FACE+.3):.1f}), signs, lamps over the doors, the four pipes that stand at x {sx*(I0+.25):.2f}. Pads, pylons, walk lane and crane stay. Gallery at z {DK_:.0f}: x {sx*FACE:.1f} to {sx*GALLERY:.1f}, {GALLERY-FACE:.2f} m wide', f'{sx*FACE:.2f}', f'{(YA+YB)/2:.2f}', f'{DEEP:.2f} m', why))
        for k, (x0, y0, x1, y1) in SETDOWN.items(): o.append((f'Hangar bay {n}, set down field, {k}', 38, f'painted field on the floor under the hook of the crane, for goods on the way to the alcove. No pad moves', f'{sx*(x0+x1)/2:.2f}', f'{(y0+y1)/2:.2f}', f'{x1-x0:.2f} x {y1-y0:.2f}', 'the crane rail is 5 m shorter at each end and no longer reaches the cross walls. A-845 table N'))
    return o
STATE = 'not before the Captain says so'
def write():
    for f, h, R in (('A_hangar_check.csv', ['Item', 'Result', 'Fits', 'Proposed'], results()), ('A_hangar_wall_openings.csv', ['Set', 'Kind', 'What', 'Deck', 'Wall', 'x', 'y', 'z', 'Size', 'What it becomes'], openings()+crossing_rows())):
        with open(f'{HERE}/schedules/{f}', 'w', newline='') as o: w = csv.writer(o); w.writerow(h); w.writerows(R)
if __name__ == '__main__':
    load(); write(); [print(*r, sep=' | ') for r in results()]; print(ways()); print(count()); print(len(openings()), len(crossing_rows()))
