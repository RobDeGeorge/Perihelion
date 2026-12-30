"""Detail of the pipe DN 150 that fills the aft fire tanks: how it leaves the two riser rooms, with every pipe, duct and cable around it, from the 3D routes of all sets: sheet F-503"""
import csv, os
import plumb_types
from plumb_draw import *
import plumb_calc as PC, fire_calc as FC, plumb_route as RT
from plumb_stores import words
from fire_plan import RED
from plumb import keys
X = None; COLS = {'M': '#d99a4e', 'P': '#4f9bd6', 'F': '#e27a74', 'E': '#8d7cc3', 'T': '#5fae86'}; WHO = dict(M='Mechanical', P='Plumbing', F='Fire, other pipes', E='Power', T='Data'); OWN = '#7a0f0f'
@functools.lru_cache(None)
def near():
    """pieces of all runs beside the two places: [(set, system, tag, a, b, w, h, own)], heights absolute"""
    out = []
    for k in 'MPFET':
        for r in RT.load_routes(f'{HERE}/routes/{k}.json'):
            w, h = (r['d'], r['d']) if r.get('d') else (r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]):
                if any(min(a[0], b[0]) < x+4 and max(a[0], b[0]) > x-4 and min(a[1], b[1]) < y+4 and max(a[1], b[1]) > y-4 and min(a[2], b[2]) < z+4 and max(a[2], b[2]) > z for x, y, z in PLACES.values()): out.append((k, r['sys'], r['tag'], a, b, w, h, r['sys'] == 'fire refill'))
    return out
PLACES = {}
def shape(a, b, w, h): return Point(a[:2]).buffer(w/2) if math.dist(a[:2], b[:2]) < .02 else LineString([a[:2], b[:2]]).buffer(w/2, cap_style=2)
def plan_(s, x, y, w, h, k, c, z):
    """plan of all services from 2.55 m over the floor up to the deck above"""
    ax = s.view(x, y, w, h, c[1]-w*k/2000, -c[0]-h*k/2000, k, z=z); fr = box(c[0]-h*k/2000, c[1]-w*k/2000, c[0]+h*k/2000, c[1]+w*k/2000); draw(ax, T2(DK[z].hall.intersection(fr)), '#f7f2e6', 'none', 0, .5); [draw(ax, T2(r.fp.intersection(fr)), '#f1f3f5', INK, .35, 1) for r in DK[z].rooms if r.fp.intersects(fr)]; pl = Placer(s, ax)
    for q in sorted(near(), key=lambda q: max(q[3][2], q[4][2])):
        if max(q[3][2], q[4][2]) < z+2.55 or min(q[3][2], q[4][2]) > z+3.75: continue
        g = shape(q[3], q[4], q[5], q[6]).intersection(fr); g.is_empty or draw(ax, T2(g), OWN if q[7] else COLS[q[0]], INK, .13, 9 if q[7] else 3+max(q[3][2], q[4][2])-z, alpha=1 if q[7] else .75)
    for r in DK[z].rooms:
        v = r.fp.intersection(fr); v.area > 1.2 and (pl.put([t2(p) for p in (v.representative_point().coords[0], v.centroid.coords[0])]+pl.around(t2(v.representative_point().coords[0]), (8, 14, 20)), r.id, 2., INK) or print('NO ROOM FOR', s.no, r.id))
    draw(ax, T2(fr), 'none', INK, .3, 12); return ax
def cut_(s, x, y, w, h, k, x0, yc, z):
    """cut along the ship at x0, seen from starboard: bow to the right"""
    a = s.view(x, y, w, h, yc-w*k/2000, 2.5, k, kind='section'); fr = box(yc-w*k/2000, 2.5, yc+w*k/2000, 2.5+h*k/1000); draw(a, fr, '#fbfaf6', 'none', 0, .5); draw(a, box(fr.bounds[0], 3.70, fr.bounds[2], fr.bounds[3]), '#c9d0d6', INK, .3, 1); lab = []
    for q in near():
        p, r, w_, h_ = q[3], q[4], q[5], q[6]; c = OWN if q[7] else COLS[q[0]]; o = 9 if q[7] else 4
        if math.dist(p[:2], r[:2]) < .02:
            if abs(p[0]-x0) < w_/2+.02: g = box(p[1]-w_/2, min(p[2], r[2])-z, p[1]+w_/2, max(p[2], r[2])-z)
            else: continue
        elif (p[0]-x0)*(r[0]-x0) < 0 and abs(p[0]-r[0]) > .3*abs(p[1]-r[1]):
            t = (x0-p[0])/(r[0]-p[0]); y_, z_ = p[1]+t*(r[1]-p[1]), p[2]+t*(r[2]-p[2])-z; g = Point(y_, z_).buffer(w_/2) if w_ == h_ else box(y_-w_/2, z_-h_/2, y_+w_/2, z_+h_/2); fr.contains(g) and not q[7] and lab.append((y_, z_, q[2]))
        elif abs(p[0]-x0) < w_/2+.02 and abs(r[0]-x0) < w_/2+.02: g = LineString([(p[1], p[2]-z), (r[1], r[2]-z)]).buffer(h_/2, cap_style=2)
        else: continue
        g = g.intersection(fr); g.is_empty or draw(a, g, c, INK, .15, o)
    seen = set(); row = 0
    for y_, z_, t in sorted(lab):
        if t in seen: continue
        seen.add(t); row += 1
    for h_ in (2.80, 2.92, 3.04, 3.60): line(a, [(fr.bounds[0], h_), (fr.bounds[0]+.12, h_)], INK, .3, 12); label(a, fr.bounds[0]+.25, h_, f'{h_:.2f}', 1.8)
    draw(a, fr, 'none', INK, .3, 12); return a, seen
def left():
    """places where the refill pipe still overlaps something: from schedules/clash_PF.csv"""
    f = f'{HERE}/schedules/clash_PF.csv'; out = {}
    for r in csv.DictReader(open(f)) if os.path.exists(f) else []:
        if 'fire refill' not in (r['system 1'], r['system 2']): continue
        o = '2' if r['system 1'] == 'fire refill' else '1'; k = (r['deck'], WHO[r['set '+o]].split(',')[0], r['tag '+o], round(float(r['x'])), round(float(r['y']))); v = (int(r['deck']), f"{float(r['x']):.2f}", f"{float(r['y']):.2f}", f"{(float(r['z'])+80)%4:.2f}", r['tag '+o], WHO[r['set '+o]].split(',')[0], int(r['overlap mm'])); out[k] = max(out.get(k, v), v, key=lambda q: q[6])
    return sorted(out.values(), key=lambda q: -q[6])
def sheet_(pdf):
    a_ = X['sup']['aft']; runs = {r['tag']: r['pts'] for r in RT.load_routes(f'{HERE}/routes/F.json') if r['sys'] == 'fire refill'}; z3, z23 = RT.at_deck(3), RT.at_deck(23); fx, fy = PC.rpos('FR', 23); W = runs['Refill, deck 23 and spine'][0]; U = runs['Refill, deck 3'][0]; near.cache_clear(); PLACES.clear(); PLACES.update(a=(fx, 199.9, z23), b=(-3.9, -268.7, z3)); k = 20
    s = Sheet('F-503', 'Refill of the aft fire tanks: how the pipe leaves the riser rooms', k, f'DN {FC.SPINE_DN}, {a_["refill"]:,.0f} L/min', where=[(z23, Point(fx, 199.9).buffer(4)), (z3, Point(-3.9, -268.7).buffer(4))])
    s.t(26, 556, '1  Wet riser room 23EV01 to the corridor, deck 23, plan 1:20', 9.5, w='bold'); plan_(s, 26, 318, 230, 232, k, (fx+.8, 199.4), z23); s.t(270, 556, '2  Aft riser room to the corridor, deck 3, plan 1:20', 9.5, w='bold'); plan_(s, 270, 318, 230, 232, k, (-3.9, -268.7), z3)
    s.t(26, 306, f'3  Cut at x {RT.FWD_OUT[1]:.2f}, deck 23, seen from starboard, 1:20', 9.5, w='bold'); cut_(s, 26, 230, 230, 70, k, RT.FWD_OUT[1], 199.4, z23); s.t(270, 306, f'4  Cut at x {RT.AFT_OUT:.2f}, deck 3, seen from starboard, 1:20', 9.5, w='bold'); cut_(s, 270, 230, 230, 70, k, RT.AFT_OUT, -268.7, z3)
    L_ = left(); m = min(len(L_), 40); y = s.table(516, 548, [('Deck', 11, 'c'), ('x', 15, 'r'), ('y', 17, 'r'), ('Height', 14, 'r'), ('Touches', 30, 'l'), ('Set', 21, 'l'), ('mm', 11, 'r')], L_[:m] or [('-', '-', '-', '-', 'nothing', '-', 0)], 6.6, row=5., head=f'Overlaps left: {len(L_)}'+(f', the {m} largest shown' if len(L_) > m else ''))
    pts = [(t, *p) for t, P in runs.items() for p in P]; tot = sum(math.dist(p, q) for P in runs.values() for p, q in zip(P, P[1:])); b = sum(1 for P in runs.values() for p, q, r in zip(P, P[1:], P[2:]) if min(math.dist(p, q), math.dist(q, r)) > .02); st = (od('spr', FC.SPINE_DN), FC.pid(FC.SPINE_DN)/1000); kg = math.pi/4*((st[0]**2-st[1]**2)*7850+st[1]**2*1000); v = a_['refill']/60000/(math.pi/4*st[1]**2)
    s.table(26, 214, [('Refill pipe', 52, 'l'), ('', 128, 'l')], [('Size', f"DN {FC.SPINE_DN}, outside {st[0]*1000:.0f} mm, steel, grooved joints"), ('Length and bends in the 3D routes', f'{tot:.0f} m, {b} bends'), ('Flow', f"{a_['refill']:,.0f} L/min, {v:.1f} m/s"), ('Pressure', f"{a_['refill_p']:.1f} bar needed at the riser, {a_['refill_have']:.1f} there"), ('Weight full of water', f'{kg:.0f} kg/m, {kg*4.5:.0f} kg on a hanger every 4.5 m'), ('Thrust in a bend', f"{a_['refill_have']*1e5*math.pi/4*st[0]**2/1000*1.41:.0f} kN: held by a clamp at every bend"), ('Test', 'water at 13.8 bar for 2 h'), ('Way out of the riser room', f'under the rows of the lane, middle {RT.UNDER:.3f} m over the floor')], 7.2, row=5.8, head='Design figures')
    words(s, 270, 220, ['How it leaves', f'The pipe is {st[0]*1000:.0f} mm thick. The half of a crossing is 110 to 120 mm high, so it cannot cross the rows of the lane there. It goes down in the riser room to {RT.UNDER:.2f} m, leaves through the wall under all rows, which end at 2.80, and rises again in the middle of the corridor, below the return main. Its lower edge is {RT.UNDER-st[0]/2:.2f} m over the floor. Set E has to keep lights out of its way.', 'Who moves', 'The refill pipe and the drains stay, because they are the least able to bend. The table lists what still touches it. A cable moves 0.1 m; a pipe steps up or down with two elbows, made in the shop as one piece.', 'Stop valve', 'FV-03 at the aft tanks opens when FP-03 runs. The pipe stays full. A valve on each side of the spine, open and watched, lets one part be drained.'], 130, 100)
    y = s.notes(['#Reading', 'All services from 2.55 m over the floor up to the deck, as they lie in the 3D routes. Higher ones are drawn over lower ones. The refill pipe is drawn on top.', '#Open points', f'{len(L_)} places still overlap in the routes. They are solved by the steps described here, not yet drawn pipe by pipe', 'The frame of pipes for the riser room: with Mechanical', 'Movement of the pipe in the spine: two loops or slides at the bulkheads'], size=8.2); keys(s, [(OWN, INK, None, f'Refill pipe DN {FC.SPINE_DN}'), *[(COLS[q], INK, None, WHO[q]) for q in 'PFMET'], ('#f7f2e6', INK, None, 'Corridor'), ('#f1f3f5', INK, None, 'Room')], y-3); s.bar(36, 40, k); finish(s, pdf)
def jobs(): return [('F-503', sheet_, ())]
