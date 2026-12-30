"""No room, corridor, stair, lift or riser may stand inside a big hall, and no two built halls may share space. Quick: run it before every push that moves anything.
usage: python check_halls.py <outdir>"""
import bpy, sys, json, halls as H
from shapely.geometry import Polygon, LineString, LinearRing, box
OUT = sys.argv[1]; P = json.load(open(f'{OUT}/deck_plan.json')); L = json.load(open(f'{OUT}/layout.json')); V = []
def add(name, x0, x1, y0, y1, z0, z1, pair=False):
    for k in ((1, -1) if pair else (1,)): V.append((name+(' SP'[k] if pair else ''), box(min(k*x0, k*x1), y0, max(k*x0, k*x1), y1), z0, z1))
g, h, e, v, f, r = H.GARDEN, H.HOLD, H.ENGINE, H.VEH, H.FAB, H.HALL
add('garden', -g['hx'], g['hx'], g['y0'], g['y1'], g['z0'], g['z1']); p = g['pond']; add('garden pond', p[0], p[2], p[1], p[3], -1.35, 0)
add('cargo hold', -h['hx'], h['hx'], h['y0'], h['y1'], h['z0'], h['z1']); [add('cargo well', h['wx0'], h['wx1'], h['wy'][a], h['wy'][a+1], h['well'], h['z0'], True) for a in (0, 2)]
add('engine hall', e['x0'], e['x1'], e['y0'], e['y1'], e['z0'], e['z1'], True); add('reactor hall', -r['hx'], r['hx'], r['y0'], r['y1'], r['z0'], r['z1'])
add('vehicle hold', v['x0'], v['x1'], v['y0'], v['y1'], v['z0'], v['z1'], True); add('vehicle hold road', -v['x0'], v['x0'], *v['cross'], v['z0'], v['z0']+v['cross_h']); q = v['lift']; add('freight lift', *q, v['z0'], v['top']); add('freight lift, way in', q[0], q[1], v['y1'], q[2], v['z0'], v['z0']+v['gate_h'])
add('fabrication hall', -f['hx'], f['hx'], f['y0'], f['y1'], f['z0'], f['z1']); add('fabrication pit', f['px0'], f['px1'], *f['py'], f['pit'], f['z0'], True)
t = H.HEAT; [add('heat exchanger hall', t['x0'], t['x1'], *t[k], t['z0'], t['z1'], True) for k in ('aft', 'fore')]; [add('heat exchanger hall, way in', t['mouth'], t['x0'], y-1.6, y+1.6, 0, 3, True) for y in t['way_y']]
c = H.COLD; s_ = (q[0]-1.2, q[1]+1.2, q[3]+1.6); add('cold store dock P', -c['dock'], s_[0], c['y0'], c['yd'], c['z0'], c['z1']); add('cold store dock S', s_[1], c['dock'], c['y0'], c['yd'], c['z0'], c['z1']); add('cold store', -c['x'], c['x'], s_[2], c['y1'], c['z0'], c['z1']); u = c['vault']; add('cold store seed vault', *u, c['vz'], c['z1']); add('cold store, way in', c['way_x']-c['way'], c['way_x']+c['way'], v['y1'], c['y0'], c['z0'], c['z0']+c['way_h'], True)
o = H.FORE; add('fore stores', -o['x'], o['x'], o['y0'], o['y1'], o['z0'], o['z1']); add('fore stores, way in', o['way_x']-o['way'], o['way_x']+o['way'], o['y1'], v['y0'], o['z0'], o['z0']+o['way_h'], True)
RL = {8: 3.1, 4: 1.7}
for i, q in enumerate(H.REFUGES):        # refuges built into the walls: 2.3 m deep behind the wall
    (x, y, z), (nx, ny), l_ = q['p'], q['n'], RL[q['room']]; b = (x-2.3*max(nx, 0)-l_*abs(ny), y-2.3*max(ny, 0)-l_*abs(nx), x+2.3*max(-nx, 0)+l_*abs(ny), y+2.3*max(-ny, 0)+l_*abs(nx))
    if q['wall']: V.append((f"refuge{i+1} {q['hall']}", box(*b), z, z+2.7))
p_ = H.PLANT; [V.append((f'{n} engine plant', Polygon([(-p_['hx'], p_['y0']), (p_['hx'], p_['y0']), (p_['hx'], p_['y1']), (-p_['hx'], p_['y1'])]).difference(Polygon([(-p_['block_x'], p_['y0']), (p_['block_x'], p_['y0']), (p_['block_x'], p_['block_y']), (-p_['block_x'], p_['block_y'])])), *p_[k])) for n, k in (('upper', 'up'), ('lower', 'low'))]
s_ = H.SPINE; [V.append((f"spine cargo bays {'SP'[k < 0]}", Polygon([(k*s_['x0'], s_['y0']), (k*s_['x1'], s_['y0']), (k*s_['x1'], s_['y1']), (k*s_['x0'], s_['y1'])]), s_['z0'], s_['z1'])) for k in (1, -1)]
n_ = H.NAC; yc = lambda u: n_['way_y']+n_['k']*(max(u, n_['u1'])-n_['u1'])
for k in (1, -1):
    V.append((f"nacelle drive {'SP'[k < 0]}", Polygon([(k*(n_['x']+e*n_['half']), y) for e, y in ((-1, n_['y0']), (1, n_['y0']), (1, n_['y1']), (-1, n_['y1']))]), n_['floor'], n_['top']))
    for a, b, z0, z1 in ((83.05, 84.4, 0, 2.6), (84.4, 90, 0, 4.2), (90, 95, -4, 4.2), (95, 109, -4, .9), (109, 114, -8, .9), (114, 131, -8, -3.2), (131, 136, -12, -3.2), (136, 141.85, -12, -7.4)): V.append((f"way to the nacelle {'SP'[k < 0]} {a}", Polygon([(k*a, yc(a)+(n_['v'][0] if a > 84 else -.95)), (k*b, yc(b)+(n_['v'][0] if a > 84 else -.95)), (k*b, yc(b)+(n_['v'][1] if a > 84 else .95)), (k*a, yc(a)+(n_['v'][1] if a > 84 else .95))]).buffer(-.06), z0, z1))
w_ = H.TANK; [V.append((f"water tank {'SP'[k < 0]}", Polygon([(k*w_['x0'], w_['y0'])]+[(k*x, y) for y, x in w_['outer']]+[(k*w_['x0'], w_['y1'])]), w_['z0'], w_['z1'])) for k in (1, -1)]
b_ = H.SENSOR; add('sensor bay', b_['xi'][0], b_['xo'][0], b_['y0'], b_['y1'], b_['z0'], b_['z1'][0], True)
bad = []
meet = lambda a0, a1, b0, b1: min(a1, b1)-max(a0, b0)
def test(what, poly, z0, z1):
    for n, b, a0, a1 in V:
        a = b.buffer(-.25 if 'Stairs_Side' in what else -.05)      # stairs E lean 0.2 m into the wall of the vehicle hold
        a = a.intersection(poly).area
        if a > .05 and meet(z0, z1, a0, a1) > .05: bad.append((n, what, round(a, 1)))
for r in P['rooms']:
    if 'riser' in r['type'] and r['floor_y'] == 0: continue                       # the closed riser shafts of the garden (build_garden.py)
    test(f"{r['id']} {r['type']}", Polygon([(q[0], -q[2]) for q in r['footprint']]), r['floor_y'], r['floor_y']+r['height'])
for d in L:
    for q, w, loop in d['paths']:
        c = (LinearRing(q) if loop else LineString(q)).buffer(w/2, cap_style=2)
        if d['floor'] == 0: c = c.difference(box(-9, g['y0'], 9, g['y1']))         # the main corridor and its tunnels under the garden's ridge
        test(f"corridor deck {round((92-d['floor'])/4)} {[[round(k) for k in p] for p in q[:2]]}", c, d['floor'], d['floor']+2.6)
import corridors as K, shaping
for n, b, z0, z1 in K.core_boxes(): V_ = [q for q in V if q[0] == 'garden']; V[:] = [q for q in V if q[0] != 'garden']; test(n, box(*b), z0, z1+2.6); V[:] = V+V_      # stairs stand in the ridge of the garden
for n, (x0, x1, y1, top, low) in shaping.RISERS.items():
    for a, b in ((low, min(top+3.4, -.1)), (28.1, top+3.4)):                       # z 0 to 28 runs in the closed shafts of the garden's ridge
        for c, d, x in (((a, v['z0']-.1, x0), (v['z0'], v['z1'], max(x0, -6.7)), (v['z1']+.1, b, x0)) if a < v['z0'] else ((a, b, x0),)):      # the wet riser narrows to 2.2 m beside the vehicle hold
            if min(b, d) > c: test(n, box(x, y1-shaping.RISER_L, x1, y1), c, min(b, d))
for i, (n, a, z0, z1) in enumerate(V):
    for m, b, c0, c1 in V[i+1:]:
        s = a.intersection(b).area
        if s > .5 and meet(z0, z1, c0, c1) > .05 and n.split()[0] != m.split()[0]: bad.append((n, m, round(s, 1)))
print('halls', len(V), 'rooms', len(P['rooms']), 'clashes', len(bad)); [print('  ', q) for q in bad]; sys.exit(bool(bad))
