"""Openings of the M set in the pressure bulkhead plate PB1 beside the water tanks (decks 23 and 24, x = +-66.65), as round sleeves, and the DN200 crossing of the chilled water grid on deck 24: sheet M-504"""
import json, math, os, collections
from shapely.geometry import LineString, Point, box
from sheet import DK, HERE
import mech_model as MM, mech_lanes as LN, mech_plant as MP
X_, Y_ = MM.BULK_X, (MP.CO.H_.TANK['y0'], MP.CO.H_.TANK['y1']); GAP = .15; D_MAX, D_MIN = .35, .10; HIGH = (2.78, 3.70)     # m: clear steel between two sleeves, largest and smallest sleeve, height of the plate that is free for them
F0, STEP, FLANGE, Z_S = 172.00, 1.60, .22, 3.30; INSERT = (246., 276., 2.82, 3.72)     # frames F1 of this wall on sheet S-131: y of the first, distance, width of the flange; middle of the sleeves over the floor; insert plate of 40 mm: y from, to, lower and upper edge, under the deck
AIR = {'supply air': 'S', 'return air': 'R', 'exhaust air': 'E'}
def runs_(sys_='M'):
    p = f'{HERE}/routes/{sys_}.json'; return json.load(open(p)) if os.path.exists(p) else []
def cuts(o=None):
    """every place where a duct or pipe of this set goes through the plate: (side, deck floor, y, height over the floor, system, tag, w, h, diameter)"""
    out = []
    for r in o or runs_():
        for a, b in zip(r['pts'], r['pts'][1:]):
            for sx in (-1, 1):
                X = sx*X_
                if (a[0]-X)*(b[0]-X) >= 0: continue
                t = (X-a[0])/(b[0]-a[0]); y = a[1]+t*(b[1]-a[1]); z = a[2]+t*(b[2]-a[2]); f = 0 if z > 0 else -4
                if Y_[0] < y < Y_[1] and -4 < z < 4: out.append((sx, f, y, z-f, r['sys'], r['tag'], r.get('w'), r.get('h'), r.get('d')))
    return out
def round_(A):
    """(number, diameter) of round sleeves with the clear area A"""
    n = math.ceil(A/(math.pi/4*D_MAX**2)); return n, max(D_MIN, math.ceil(math.sqrt(4*A/math.pi/n)*100-1e-6)/100)
def places(o=None):
    """the crossings side by side in the wall, one entry for each room or corridor"""
    C = sorted(cuts(o), key=lambda c: (-c[1], c[0], c[2])); G = []
    for c in C:
        if G and G[-1][-1][:2] == c[:2] and c[2]-G[-1][-1][2] < 1.7: G[-1].append(c)
        else: G.append([c])
    out = []
    for g in G:
        air = collections.defaultdict(float); pp = []; own = set()
        for sx, f, y, z, nm, tag, w, h, d in g:
            if d: pp.append(d); continue
            ins = 2*LN.T_IN if nm[0] == 's' else 0.; air[AIR[nm]] += (w-ins)*(h-ins); own.add(tag[:-2] if tag[-2] == '-' and tag[-1] in 'SRE' and tag[0].isdigit() else tag)
        q = {k: round_(a) for k, a in air.items()}; rooms = sorted(t for t in own if t[0].isdigit()); units = sorted(t for t in own if not t[0].isdigit()); n = sum(a for a, _ in q.values())+len(pp); need = sum(a*(d+GAP) for a, d in q.values())
        out.append(MP.N(sx=g[0][0], z=g[0][1], y0=min(c[2]-(c[6] or c[8])/2 for c in g), y1=max(c[2]+(c[6] or c[8])/2 for c in g), rooms=rooms, units=units, air=q, area=sum(air.values()), pipes=pp, n=n, was=len(g), need=need, cuts=g))
    return arrange(out)
def put(hs, y):
    """the holes hs = [(kind, diameter)] in one row from y on, GAP between them and between the flanges of two frames F1 -> [middle, ...]"""
    o = []; e = y-GAP
    for _, d in hs:
        a = max(e+GAP, y); n = math.floor((a-F0)/STEP); lo, hi = F0+n*STEP+FLANGE/2, F0+(n+1)*STEP-FLANGE/2
        if a < lo: a = lo
        if a+d > hi+1e-9: a = hi+FLANGE
        o.append(a+d/2); e = a+d
    return o
def arrange(P):
    """gives every place its sleeves as p.row = [(kind, diameter, y, bay)], as near as it can to the ducts it replaces; bay n lies between the frames at F0+n*STEP and F0+(n+1)*STEP"""
    end = {}
    for p in sorted(P, key=lambda p: (p.sx, p.z, p.y0)):
        hs = [(k, p.air[k][1]) for k in 'ERS' if k in p.air for _ in range(p.air[k][0])]+[(nm, d) for nm, d in sorted((c[4], c[8]) for c in p.cuts if c[8])]; m = (p.y0+p.y1)/2; k_ = (p.sx, p.z); lo = max(end.get(k_, Y_[0])+GAP, Y_[0]+FLANGE/2); best = None
        for y in [lo]+[lo+i*.05 for i in range(1, int(max(0, m-lo)/.05)+2)]:
            q = put(hs, y); c = (abs((q[0]+q[-1])/2-m), q[-1]-q[0])
            if best is None or c < best[0]: best = (c, q)
        p.row = [(k, d, y, math.floor((y-F0)/STEP)) for (k, d), y in zip(hs, best[1])]; p.s0, p.s1 = p.row[0][2]-p.row[0][1]/2, p.row[-1][2]+p.row[-1][1]/2; p.off = best[0][0]; end[k_] = p.s1
    return P
def frames(a, b): return [F0+n*STEP for n in range(math.ceil((a-F0)/STEP-1e-9), math.floor((b-F0)/STEP+1e-9)+1)]
def tight(P):
    """{room: {kind: (number, diameter)}} of the rooms whose branches pass the wall: airtight dampers there instead of FSD"""
    return {r: p.air for p in P for r in p.rooms if not p.units}
COLS = [('Side, deck', 24, 'l'), ('Sleeves y', 17, 'r'), ('to', 14, 'r'), ('What passes', 58, 'l'), ('S', 22, 'l'), ('R', 22, 'l'), ('E', 22, 'l'), ('Pipes, outside', 36, 'l'), ('Holes', 14, 'r'), ('Bays F1', 18, 'c')]
def rows(P):
    f = lambda p, k: f'{p.air[k][0]} x {p.air[k][1]*1000:.0f}' if k in p.air else '-'
    def pi(p):
        if not p.pipes: return '-'
        lo, hi = min(p.pipes)*1000, max(p.pipes)*1000; return f'{len(p.pipes)} x {lo:.0f}'+(f' to {hi:.0f}' if hi-lo > 1 else '')
    return [(('Port' if p.sx < 0 else 'Starb.')+f', {DK[p.z].no}', f'{p.s0:.2f}', f'{p.s1:.2f}', ', '.join((p.rooms if p.rooms and not p.units else [])+p.units) or 'water mains', f(p, 'S'), f(p, 'R'), f(p, 'E'), pi(p), p.n, '%d' % p.row[0][3]+(f'-{p.row[-1][3]}' if p.row[-1][3] > p.row[0][3] else '')) for p in P]
def check():
    """[(name, ok, text)]"""
    P = places(); big = max(q[1] for p in P for q in p.row); L = {}; H = {}; f_ = lambda y: min(abs(y-F0-n*STEP) for n in range(-1, 90)); cnt = collections.Counter()
    for p in P:
        for k, d, y, n in p.row: L.setdefault((p.sx, p.z), []).append((y, d)); cnt[(p.sx, p.z, n)] += k in 'ERS' and d > .345
    free = min(f_(y)-d/2-FLANGE/2 for v in L.values() for y, d in v); gap = min(b[0]-a[0]-(a[1]+b[1])/2 for v in L.values() for a, b in zip(sorted(v), sorted(v)[1:])); inside = all(Y_[0] < y-d/2 and y+d/2 < Y_[1] for v in L.values() for y, d in v); high = min(Z_S-D_MAX/2-INSERT[2], INSERT[3]-Z_S-D_MAX/2)-GAP
    return [('Tank wall PB1: round sleeves up to 350 mm, 150 mm of plate between two, none in the flange of a frame F1', big <= D_MAX+1e-9 and gap > GAP-1e-6 and free > -1e-6 and inside and max(cnt.values()) <= 3 and high >= 0, f'{sum(p.n for p in P)} holes at {len(P)} places, largest {big*1000:.0f} mm, {gap*1000:.0f} mm between two and {abs(free)*1000:.0f} mm to a flange at least, {max(cnt.values())} of 350 mm in one bay at most; a group sits up to {max(p.off for p in P):.1f} m beside the ducts it replaces')]
def sleeve_rows(P): return [(f'{"P" if p.sx < 0 else "S"}{DK[p.z].no}-{i+1:03d}', DK[p.z].no, f'{p.sx*X_:.2f}', f'{y:.3f}', f'{Z_S:.2f}', f'{d*1000:.0f}', {'S': 'supply', 'R': 'return', 'E': 'exhaust'}.get(k, k), ', '.join(p.rooms if not p.units else p.units) or 'water mains', n, '40 insert' if INSERT[0] < y < INSERT[1] else '25') for (sx, z) in ((1, 0), (-1, 0), (1, -4), (-1, -4)) for i, (p, (k, d, y, n)) in enumerate((p, q) for p in P if (p.sx, p.z) == (sx, z) for q in p.row)]
def cross_view(s, X, Y, w, h, sc, c0):
    """plan of the pipes that cross on deck 24, from the 3D routes"""
    from mech_draw import draw, line, label, dim, SOFT, INK; from sheet import leader; a = s.view(X, Y, w, h, c0[0]-w*sc/2000, c0[1]-h*sc/2000, sc, kind='detail'); fr = box(c0[0]-w*sc/2000, c0[1]-h*sc/2000, c0[0]+w*sc/2000, c0[1]+h*sc/2000); col = {'chilled water flow': '#1f77b4', 'chilled water return': '#7fb2d9', 'heating water flow': '#c0392b', 'heating water return': '#e59a90'}
    draw(a, DK[-4].hall.intersection(fr), '#fbf7ec', 'none', 0, .5); [draw(a, r.fp.intersection(fr), '#e9edf0', INK, .3, 1) for r in DK[-4].rooms if r.fp.intersects(fr)]
    for r in runs_():
        if r['sys'] not in col or not r.get('d'): continue
        for p, q in zip(r['pts'], r['pts'][1:]):
            if not (-4 < p[2] < 0): continue
            up = math.dist(p[:2], q[:2]) < .02; g = Point(p[:2]).buffer(r['d']/2) if up else LineString([p[:2], q[:2]]).buffer(r['d']/2, cap_style=2)
            if g.intersects(fr) and max(p[2], q[2])+4 < 3.5: draw(a, g.intersection(fr), 'w' if up else col[r['sys']], INK, .13, 3+(max(p[2], q[2])+4)*2+.1*up)
    return a
def cross_section(s, X, Y, w, h, sc, x0, yc):
    """cut across the corridor along y at x0, looking forward"""
    from mech_draw import draw, line, label, dim, SOFT, INK; a = s.view(X, Y, w, h, yc-w*sc/2000, 2.60, sc, kind='section'); col = {'chilled water flow': '#1f77b4', 'chilled water return': '#7fb2d9', 'heating water flow': '#c0392b', 'heating water return': '#e59a90'}; n = 0
    for r in runs_():
        if r['sys'] not in col or not r.get('d'): continue
        for p, q in zip(r['pts'], r['pts'][1:]):
            if not (-4 < p[2] < 0) or max(p[2], q[2])+4 > 3.42: continue
            if (p[0]-x0)*(q[0]-x0) < 0:
                t = (x0-p[0])/(q[0]-p[0]); y = p[1]+t*(q[1]-p[1]); z = p[2]+t*(q[2]-p[2])+4
                if abs(y-yc) < w*sc/2000-.1: draw(a, Point(y, z).buffer(r['d']/2), col[r['sys']], INK, .25, 4); n += 1
            elif abs(p[0]-x0) < .75 and abs(q[0]-x0) < .75 and abs(p[2]-q[2]) < .02:
                g = box(min(p[1], q[1]), p[2]+4-r['d']/2, max(p[1], q[1]), p[2]+4+r['d']/2).intersection(box(yc-w*sc/2000+.05, 2.6, yc+w*sc/2000-.05, 3.4)); g.is_empty or draw(a, g, col[r['sys']], INK, .13, 2)
    return a
def wall_view(s, p, X, Y, w, h, sc):
    """elevation of the plate at one place: the round sleeves between the frames, drawn over the ducts they replace"""
    from mech_draw import draw, line, label, dim, SOFT, INK, SUP, RET, EXH; from sheet import leader; m = (p.s0+p.s1)/2; e = w*sc/2000; a = s.view(X, Y, w, h, m-e, 2.45, sc, kind='section'); draw(a, box(m-e, 2.45, m+e, 3.72), '#dfe4e8', 'none', 0, 1); draw(a, box(m-e, 3.72, m+e, 4.02), '#9aa4ac', INK, .35, 1); q = box(max(m-e, INSERT[0]), INSERT[2], min(m+e, INSERT[1]), INSERT[3]) if m+e > INSERT[0] and m-e < INSERT[1] else None
    if q is not None: draw(a, q, '#c3cfda', INK, .3, 2)
    for y in frames(m-e, m+e): draw(a, box(y-FLANGE/2, 2.45, y+FLANGE/2, 3.72).intersection(box(m-e, 0, m+e, 9)), '#b9c0c6', INK, .3, 3); draw(a, box(y-.007, 2.45, y+.007, 3.72), INK, 'none', 0, 3.1)
    for sx, f, y, z, nm, tag, w_, h_, d in p.cuts: draw(a, (Point(y, z).buffer(d/2) if d else box(y-w_/2, z-h_/2, y+w_/2, z+h_/2)).intersection(box(m-e, 2.45, m+e, 4)), 'none', SOFT, .18, 5, ls=(0, (4, 2)))
    for k, d, y, n in p.row:
        if k in 'ERS': draw(a, Point(y, Z_S).buffer(d/2), 'w', {'E': EXH, 'R': RET, 'S': SUP}[k], .6, 6); label(a, y, Z_S, f'{k} {d*1000:.0f}', 1.8, {'E': EXH, 'R': RET, 'S': SUP}[k], box_=False)
        else: draw(a, Point(y, Z_S).buffer(d/2), '#1f77b4' if k[0] == 'c' else '#c0392b', INK, .25, 6)
    return a, m
def OWN_TEXT(P):
    n = len(tight(P)); m = sum(MM.tight_room(r) and r.door[0][1] > Y_[1] for z in (0, -4) for r in DK[z].rooms); return f'The rooms beside this wall lie inboard of it, their doors open to the corridor outboard of it. {len(MM.OWN)} of them also touch a corridor on their own side, along y 221.2 or 261.5: {", ".join(sorted(MM.OWN))}. They get air and water from there and no longer pass the wall. The other {n} rooms have no second corridor. Their branches pass the wall with airtight dampers BHD-room-S, -R, -E in the sleeves instead of FSD. {m} more rooms forward of the tanks, y over {Y_[1]:.0f}, have the same dampers in the same wall.'
def sheet_(no, pdf):
    from mech_draw import INK, FIRE, SUP, RET, EXH, SOFT, blocks; from sheet import Sheet, write_csv, dim, label, leader; P = places(); D = MP.design(); q = D.plant['fwd']; R_ = rows(P)
    s = Sheet(no, 'Openings in the tank walls; DN200 crossing on deck 24', 25, 'Round sleeves in the plate PB1, x 66.65 port and starboard', where=[(z, box(sx*X_-1.5, Y_[0], sx*X_+1.5, Y_[1])) for z in (0, -4) for sx in (1, -1)])
    left = blocks(s, 22, 268, COLS, R_, size=5.6, gap=10, head='Openings, one line for each room or corridor; sleeve diameters in mm'); assert not left, left
    write_csv('mech_pb1', [c[0] for c in COLS], R_); write_csv('mech_pb1_sleeves', ['sleeve', 'deck', 'x', 'y', 'height over floor', 'diameter mm', 'what', 'for', 'bay of F1', 'plate mm'], sleeve_rows(P)); a = cross_view(s, 22, 306, 250, 240, 22, (-30., 201.4)); s.t(24, 550, '1  Crossing of the chilled water grid, deck 24, x -30, y 201.4. Plan 1:22', 10, w='bold'); label(a, -32.3, 200.75, 'corridor along y 201.4', 1.9, SOFT); label(a, -30.0, 199.1, 'corridor along x -30', 1.9, SOFT)
    c = cross_section(s, 292, 452, 260, 80, 10, -30.02, 201.4); s.t(294, 536, '2  Cut at x -30, looking to port. 1:10', 10, w='bold')
    for z, m in ((2.855, 'lower half, 2.80 to 2.91: along y 201.4'), (2.98, 'upper half, 2.93 to 3.04: along x -30')): label(c, 201.4-1.27, z+(.10 if z > 2.9 else -.10), m, 1.9, SOFT, ha='left')
    g = max((p for p in P if INSERT[0] < p.s0 and p.s1 < INSERT[1]), key=lambda p: (len(p.air), p.n)); w, m = wall_view(s, g, 292, 316, 380, 60, 25); y_ = frames(m-2, m+2)[0]; s.t(294, 390, f'3  Wall at {", ".join(g.units or g.rooms)}, {"port" if g.sx < 0 else "starboard"}, deck {DK[g.z].no}, y {g.s0:.1f} to {g.s1:.1f}: {g.was} ducts and pipes, {g.n} sleeves. Elevation 1:25', 10, w='bold'); fl = max((e.q for e in q.main_edges if e.sc and e.sc[0] == 'DN200'), default=0.); v5 = fl/1000/(5*math.pi/4*.0825**2); v1 = MM.pipe_dp(fl, 207.3)[0] if fl else 0.
    dim(c, (201.4+.72, 2.80), (201.4+.72, 2.91), 0, 7); dim(c, (201.4+.98, 2.925), (201.4+.98, 3.035), 0, 7); dim(c, (201.4-.66, 2.72), (201.4+.67, 2.72), 0, 7); dim(w, (y_, 2.56), (y_+STEP, 2.56), 0, 7); dim(w, (m+4.4, INSERT[2]), (m+4.4, INSERT[3]), 0, 7) if m+4.4 < INSERT[1] else None; label(w, m-4.1, 2.62, 'F1, flange 220', 1.9, SOFT)
    y = s.key([('w', SUP, None, 'Sleeve for supply air'), ('w', RET, None, 'Sleeve for return air'), ('w', EXH, None, 'Sleeve for exhaust air'), ('#1f77b4', INK, None, 'Chilled water; return lighter'), ('#c0392b', INK, None, 'Hot water; return lighter'), ('#b9c0c6', INK, None, 'Frame F1 of the wall, S-131'), ('#c3cfda', INK, None, 'Insert plate 40 mm, y 246 to 276'), ('line', SOFT, (0, (4, 2)), 'Duct of the plans in front of the wall')], 566)
    s.notes(['#Why round', 'The wall carries the water tanks and holds one atmosphere. Each corner of a square hole would start a crack. So the ducts of a room join in front of the wall, one group for each kind of air, and pass in round sleeves.', '#Rule', f'Sleeve as large in area as the ducts it replaces, at most {D_MAX*1000:.0f} mm. {GAP*1000:.0f} mm of plate between two sleeves. All sleeves in one row, middle {Z_S:.2f} m over the floor.', '#Frames', f'Frames F1 stand at y {F0:.2f} + n x {STEP:.2f}, flange {FLANGE*1000:.0f}. The sleeves lie between the flanges, at most three of 350 in one bay. No frame is cut. From y {INSERT[0]:.0f} to {INSERT[1]:.0f} the insert plate of 40 mm, {INSERT[3]-INSERT[2]:.2f} m high under the deck, takes the row. Structure accepts the holes: 65 % used in the net section, S-131.', '#Count', f'{sum(p.was for p in P)} ducts and pipes pass the wall. As round sleeves: {sum(p.n for p in P)} holes at {len(P)} places, {sum(p.n-len(p.pipes) for p in P)} of them for air.', '#How they are closed', 'Air: sleeve welded all round, 10 mm wall, with a bulkhead damper on the side of the corridor, airtight to 101 kPa, shut in 5 s. Pipes: welded into the plate, with a shut-off valve on the side of the corridor.', '#Rooms and corridors', OWN_TEXT(P), '#In the plans', f'The plans and the 3D model show the flat ducts up to the wall. In front of it they join and turn into the sleeves, at most {max(p.off for p in P):.1f} m beside the ducts drawn.', '#The crossing', f'A DN200 pair needs the full 240 mm of the crossing layer, so nothing could pass over it. For 3 m each pipe splits into five DN80 between two headers. Both directions then have one half of the layer. At the largest flow of {fl:.0f} L/s the water runs {v5:.1f} m/s there, {v1:.1f} m/s in the main.', '#Lists', 'Openings: mech_pb1.csv. Every sleeve with its y: mech_pb1_sleeves.csv.'], y-4, size=8); s.save(pdf)
