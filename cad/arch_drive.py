"""How the pressure doors shut without power. One rule, the Captain's of 31 December: without power a pressure door shuts by itself, and people can open it by hand when the pressure on both sides is equal. schedules/A_door_drive.csv, for sets E and C.   run: python arch_drive.py"""
import csv, math, re, collections, arch_data as A, arch_gates as GA, arch_life as LF; from sheet import *
KG = {.11: 250., .28: 400., .10: 230., .12: 230.}          # kg/m2 of a leaf by its thickness, on the safe side for motors and springs. Hand count of set S: 200 to 350, two skins with ribs, 120 to 300 deep, with fire protection
EMAX, VMAX, SOFT_, PUSH = 8., .15, 3., 150.          # assumed: J of a moving leaf at most, m/s, s to start and for the last 50 mm, N on a person at most. To be checked against a door code
GARDEN = ('PD-23-7', 'PD-23-8', 'PD-23-9')
HELD = ('23EN78', '23EN79')          # market hall and muster hall: nobody waits for a motor there
COLS = ['Door', 'Group', 'From', 'To', 'Deck', 'x', 'y', 'z of the floor', 'Type', 'Leaves', 'Clear w x h, m', 'Weight of a leaf, kg', 'Shuts by', 'Seconds', 'Person in the way', 'Lets go when', 'Normal state', 'Power from set E', 'Signals for set C', 'State in the 3D model']
def drive(w, h, t, n, hinge=False):
    """-> (kg of a leaf, seconds)"""
    m = (w/n+.10)*h*KG[t]
    if hinge: return m, 5.
    v = min(VMAX, math.sqrt(2*EMAX/m)); return m, w/n/v+SOFT_
def row(tag, grp, a, b, dk, p, ty, n, w, h, t, state='open', extra='', built='built'):
    hg = ty == 'CD1'; m, s = drive(w, h, t, n, hg); kw = 1.5 if ty == 'HG2' else .37 if m*n > 900 else .25
    return [tag, grp, a, b, dk, f'{p[0]:.2f}', f'{p[1]:.2f}', f'{p[2]:.1f}', ty, n, f'{w:.2f} x {h:.2f}', f'{m:.0f}', 'spring in the hinges, oil damper' if hg else 'spring on each leaf, wound when the door opens, oil damper', f'{s:.0f}',
            'the damper keeps the leaf slow, push it back by hand' if hg else f'bar on the edge of the leaf: the leaf stops while something pushes on it, without power; at most {PUSH:.0f} N and {EMAX:.0f} J',
            extra or 'no power, or alarm of set C: the magnet that holds the leaf lets go', state, 'magnet 24 V, 20 W; '+('no motor' if hg else f'motor {kw:.2f} kW, opens the door and winds the spring'), 'shut and open contact on each leaf, pressure on both sides, magnet, bar', built]
@functools.lru_cache(None)
def rows():
    import arch_q as Q; o = []
    for e in sorted(A.gates()+A.more_gates(), key=lambda e: (not e['tag'].startswith('HD'), e['deck'], int(e['tag'].split('-')[2]))):
        t = e['tag']; n = 1 if e.get('one') or e['type'] == 'CD1' else 2; x = ''; sg = e.get('sign')
        st = 'shut' if e['type'] in ('LK1', 'CD1') or sg in ('CISTERN', 'OXYGEN', 'SHIELD TANK') else 'open, shut before a jump' if sg == 'CORRIDOR GATE' else 'open'
        if t == 'HD-13-1': x = 'no power, or water: two floats in the tunnel, 0.10 m over its floor. Each of them cuts the current of the magnet by itself, without set C'
        o.append(row(t, 'hall, HD' if t.startswith('HD') else 'hall, D', GA.hall_of(e) if e['type'] != 'CD1' else 'Reactor hall', e['to'], e['deck'], (e['p'][0], e['p'][1], e['z']), e['type'], n, e['w'], e['h'], e['leaf'][2], st, x))
    for z in sorted(DK, reverse=True):
        for i, (p, nn, w) in enumerate(LF.pressure(z)[0]):
            t = A.bulk_tag(z, i); f = LF.fixed(z, p); new = t in ('PD-23-2', 'PD-23-3', 'PD-23-4')
            if f or new: o.append(row(t, 'corridor bulkhead', 'corridor', 'next part of the corridor', DK[z].no, (p[0], p[1], z), f or 'PB1', 2, 1.60, 2.40, .11, 'open', 'alarm of set C, or no power; a battery of its own holds the magnet for 160 s, so that the garden can empty. Battery dead: at once' if t in GARDEN else '', 'built' if f else 'to build' if t == 'PD-23-4' else 'proposed'))
    for r in Q.parting(): o.append(row(r[0].split(', ')[1], 'corridor, port from starboard', 'corridor, port part', 'corridor, starboard part', r[1], (float(r[3]), float(r[4]), 92.-r[1]*4), 'new', 1, 1.20, 2.40, .11, 'open', '', 'decided, to build'))
    for r in Q.tight_rooms(): o.append(row(r[0].split('door ')[1], 'room at a bulkhead', r[0].split(', door')[0], 'corridor', r[1], (float(r[3]), float(r[4]), 92.-r[1]*4), 'new', 1, 1.10, 2.13, .11, 'open by day, held by the magnet' if any(k in r[0] for k in HELD) else 'shut', 'no power, fire, or loss of pressure on one side: the magnet lets go' if any(k in r[0] for k in HELD) else '', 'decided, to build'))
    return o
@functools.lru_cache(None)
def at_line():
    """rooms of decks 23 and 24 with doors on one side of a bulkhead only, whose wall stands in the line of it: a neighbour or a corridor of the other pressure part lies behind that wall. -> number a deck"""
    import arch_q as Q; o = {}
    for z in (0, -4):
        cm = LF.pressure(z)[1]; part = {}
        for d in DK[z].doors:
            if d.get('room'):
                k = min(range(len(cm)), key=lambda i: cm[i][0].distance(Point(d['p'])))
                if cm[k][0].distance(Point(d['p'])) < .8: part.setdefault(d['room'], set()).add(k)
        R = {r.id: r.fp.buffer(.45, join_style=2) for r in DK[z].rooms if len(part.get(r.id, ())) == 1}; tight = {i for i, *_ in Q.TIGHT[z]}; near = lambda a, b: a.intersection(b).area > .3
        o[z] = sorted(i for i, g in R.items() if i not in tight and (any(k not in part[i] and near(g, q[0]) for k, q in enumerate(cm)) or any(j != i and part[j] != part[i] and near(g, h.buffer(-.25)) for j, h in R.items())))
    return o
@functools.lru_cache(None)
def beside():
    """[(door, deck, part to one side, its other doors, part to the other side, its other doors)] of all corridor bulkheads, built and proposed. If the door is blocked the two parts are one: to hold the air of the rest all the other doors of the part on the sound side have to shut, not only the nearest"""
    import arch_q as Q; o = []
    for z in sorted(DK, reverse=True):
        D_ = [(A.bulk_tag(z, i), (float(p[0]), float(p[1]))) for i, (p, nn, w) in enumerate(LF.pressure(z)[0])]; new = [(r[0].split(', ')[1], (float(r[3]), float(r[4]))) for r in Q.parting() if r[1] == DK[z].no]; cut = unary_union([box(x-.25, y-2.5, x+.25, y+2.5) for _, (x, y) in new]) if new else None; g = [q for part in LF.pressure(z)[1] for q in polys(part[0].difference(cut) if new else part[0]) if q.area > 2]; D_ += new
        of = {t: [k for _, k in sorted((q.distance(Point(p)), k) for k, q in enumerate(g))[:2] if g[k].distance(Point(p)) < 1.2] for t, p in D_}; by = {k: sorted(t for t in of if k in of[t]) for k in range(len(g))}
        for t, p in D_: k = (of[t]+[None, None])[:2]; o.append([t, DK[z].no, *[v for i in k for v in ('' if i is None else f'{DK[z].no}-{i+1}', '' if i is None else ' '.join(q for q in by[i] if q != t))]])
    return o
def write():
    with open(f'{HERE}/schedules/A_door_beside.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['Door', 'Deck', 'Part on one side', 'Its other doors', 'Part on the other side', 'Its other doors ']); w.writerows(beside())
    with open(f'{HERE}/schedules/A_door_drive.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(COLS); w.writerows(rows())
def check():
    r = rows(); c = collections.Counter(q[1] for q in r); return ([] if len({q[0] for q in r}) == len(r) else ['a door twice in A_door_drive.csv'])+([] if c['corridor, port from starboard'] == 8 and c['room at a bulkhead'] == 15 else ['doors missing in A_door_drive.csv'])
def note():
    r = rows(); s = [int(q[13]) for q in r]; return [f'Without power all {len(r)} pressure doors shut by themselves: a spring on each leaf, wound when the door opens. No weight, because the floor fields may fail, no gas, because a bottle may be empty. {min(s)} to {max(s)} s. A bar on the edge stops the leaf while something pushes on it, at most {PUSH:.0f} N and {EMAX:.0f} J: to be shown by the maker.', 'If a thing lies in the doorway the contact reports it, and set C shuts the next door on both sides.', 'By hand: a valve beside the door makes the pressure equal, then a crank opens it, from both sides. The valve has a lead seal and is too small to empty a corridor.', f'Weight: {min(KG.values()):.0f} to {max(KG.values()):.0f} kg/m² taken for motors and springs, hand count of set S 200 to 350. Its leaves are 120, 200 and 300 mm deep, those of the 3D model 100 to 280. All doors: schedules/A_door_drive.csv.']
if __name__ == '__main__':
    load(); A.trim(); write(); r = rows(); print(check(), len(r), collections.Counter(q[1] for q in r)); print({e.get('sign') for e in A.gates()}); [print(k, v) for k, v in collections.Counter((q[8], q[9], q[11], q[13], q[16]) for q in r).items()]; print({z: (len(v), v[:60]) for z, v in at_line().items()}); [print(q) for q in r if q[0] in ('HD-13-1', 'D-23-117', 'HD-29-1')]
