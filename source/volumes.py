"""Plan outline, floor and ceiling of every big hall and the ways into it: V = [(name, polygon, z0, z1)]. Used by check_halls.py, check_hull.py and build_ship.py."""
import halls as H
from shapely.geometry import Polygon, box
V = []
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
    if q['wall'] and not q.get('gone'): V.append((f"refuge{i+1} {q['hall']}", box(*b), z, z+2.7))
p_ = H.PLANT; [V.append((f'{n} engine plant', Polygon([(-p_['hx'], p_['y0']), (p_['hx'], p_['y0']), (p_['hx'], p_['y1']), (-p_['hx'], p_['y1'])]).difference(Polygon([(-p_['block_x'], p_['y0']), (p_['block_x'], p_['y0']), (p_['block_x'], p_['block_y']), (-p_['block_x'], p_['block_y'])])), *p_[k])) for n, k in (('upper', 'up'), ('lower', 'low'))]
s_ = H.SPINE; [V.append((f"spine cargo bays {'SP'[k < 0]}", Polygon([(k*s_['x0'], s_['y0']), (k*s_['x1'], s_['y0']), (k*s_['x1'], s_['y1']), (k*s_['x0'], s_['y1'])]), s_['z0'], s_['z1'])) for k in (1, -1)]
n_ = H.NAC; yc = lambda u: n_['way_y']+n_['k']*(max(u, n_['u1'])-n_['u1'])
for k in (1, -1):
    V.append((f"nacelle drive {'SP'[k < 0]}", Polygon([(k*(n_['x']+e*n_['half']), y) for e, y in ((-1, n_['y0']), (1, n_['y0']), (1, n_['y1']), (-1, n_['y1']))]), n_['floor'], n_['top']))
    for a, b, z0, z1 in ((83.05, 84.4, 0, 2.6), (84.4, 90, 0, 4.2), (90, 95, -4, 4.2), (95, 109, -4, .9), (109, 114, -8, .9), (114, 131, -8, -3.2), (131, 136, -12, -3.2), (136, 141.85, -12, -7.4)): V.append((f"way to the nacelle {'SP'[k < 0]} {a}", Polygon([(k*a, yc(a)+(n_['v'][0] if a > 84 else -.95)), (k*b, yc(b)+(n_['v'][0] if a > 84 else -.95)), (k*b, yc(b)+(n_['v'][1] if a > 84 else .95)), (k*a, yc(a)+(n_['v'][1] if a > 84 else .95))]).buffer(-.06), z0, z1))
p_ = H.PROP; [V.extend([(f"propellant hall {'SP'[k < 0]}", Polygon([(k*x, y) for x, y in p_['outer']]), p_['floor'], p_['top']), (f"propellant hall, way in {'SP'[k < 0]}", Polygon([(k*(p_['way_x']-.95), -303.95), (k*(p_['way_x']+.95), -303.95), (k*(p_['way_x']+.95), -300.05), (k*(p_['way_x']-.95), -300.05)]), 0, 2.6)]) for k in (1, -1)]
o_ = H.OXY; V.extend([(f'oxygen room, {n}', box(-o_['hx'], o_['y0'], o_['hx'], o_['y1']), *o_[k]) for n, k in (('upper', 'up'), ('lower', 'low'))]+[(f"oxygen room, way in {'SP'[k < 0]} {z:.0f}", box(*sorted((k*(o_['hx']+.05), k*(o_['wall']-.05)))[:1], o_['way_y']-.95, sorted((k*(o_['hx']+.05), k*(o_['wall']-.05)))[1], o_['way_y']+.95), z, z+2.6) for k in (1, -1) for z in (o_['walk'], o_['low'][0])])
o_ = H.OXY_OUT; V.extend((f'oxygen room, way out {z:.0f}', box(o_['x']-.85, H.OXY['y1']+.05, o_['x']+.85, o_['end']-.02), z, z+u+2.45) for z, u, _ in o_['levels'])
t_ = H.SHIELD; V.extend([('shield tank', box(-t_['hx'], t_['y0'], t_['hx'], t_['y1']), t_['z0'], t_['z1']), ('shield tank, way in', box(t_['x']-.95, t_['wall']+.05, t_['x']+.95, t_['y0']-.05), t_['deck'], t_['deck']+2.6)])
t_ = H.CIST; V.append(('cistern', box(-t_['hx'], t_['y0'], t_['hx'], t_['y1']), t_['z0'], t_['z1'])); V.extend((f'cistern, way in {x:.0f}', box(x-.95, t_['wall']+.05, x+.95, t_['y0']-.05), t_['z0'], t_['mouth']) for x in t_['ways'])
t_ = H.UNDER; x0, x1, y0, y1 = t_['shaft']; V.append(('space under the cistern', box(-54.5, t_['wall'], 54.5, t_['bow']), -53.4, t_['top'])); V.append(('shaft from under the cistern', box(x0, y0, x1, y1), t_['bridge'], H.HEAT['z0']-.05)); V.extend((f"stairs under the plant {'SP'[k < 0]}", box(k*t_['x']-t_['case'], t_['hatch'][0], k*t_['x']+t_['case'], t_['wall']-.3), t_['walk'], H.PLANT['low'][0]-.05) for k in (1, -1))      # the space: not the 60 m of the cistern, outboard of x 54.5 the hull plate has risen above this floor (UNDER['knee'], 'rise')
w_ = H.TANK; [V.append((f"water tank {'SP'[k < 0]}", Polygon([(k*w_['x0'], w_['y0'])]+[(k*x, y) for y, x in w_['outer']]+[(k*w_['x0'], w_['y1'])]), w_['z0'], w_['z1'])) for k in (1, -1)]
b_ = H.SENSOR; add('sensor bay', b_['xi'][0], b_['xo'][0], b_['y0'], b_['y1'], b_['z0'], b_['z1'][0], True)
j_ = H.JUMP; u_, a_, b_1 = j_['tube']; V.append(('jump drive, below the corridor', box(-j_['hx'], j_['y0'], j_['hx'], j_['front']), j_['z0'], a_)); V.append(('jump drive, above the corridor', box(-j_['hx'], j_['y0'], j_['hx'], j_['front']), b_1, j_['z1'])); V.extend((f"jump drive {'SP'[k < 0]}", box(min(k*u_, k*j_['hx']), j_['y0'], max(k*u_, k*j_['hx']), j_['front']), a_, b_1) for k in (1, -1))
n_ = H.ENERGY; at_ = lambda k, r0, y0, r1, y1: box(min(k*(n_['x']+r0), k*(n_['x']+r1)), y0, max(k*(n_['x']+r0), k*(n_['x']+r1)), y1)
for k in (1, -1): s_ = 'SP'[k < 0]; V.append((f'energy store {s_}', at_(k, -n_['half'], n_['y0'], n_['half'], n_['y1']), n_['z0'], n_['z1'])); V.append((f'energy store, corner {s_}', at_(k, n_['corner'][0], n_['y0'], -n_['half']-.05, n_['corner'][1]), n_['corner'][2], n_['z1'])); V.extend((f'energy store, way in {s_} {z:.0f}', at_(k, r-.95, n_['wall']+.05, r+.95, n_['y0']-.05), z, z+2.6) for r, z in n_['ways'])
