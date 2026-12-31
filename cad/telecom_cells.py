"""Telecom of the floor of the reactor hall and of the four generator cells: horns, emergency telephones, cameras, antennas, wireless network, outlets, repeaters of the cell alarm. Placed as in telecom_prop.py on the floor of elec_cells.py."""
import os, re, math, pickle, hashlib, numpy as np, elec_cells as CE, telecom_prop as TP, elec_prop as Q
H = {'RCF': ('Reactor hall, floor', (('RCF', 1),), 85., 30., 107., 4.5, 'IP65, 50 °C; in the cells 60 °C')}; SITE = {'RCF': 'TR-06R'}; AP_R = 30.; CELL_W = 8.      # W of the speaker in a cell
def fire(h, z):
    """call points and strobes of set F on this floor, as soon as its list has them"""
    import csv; o = []; f = f'{Q.HERE}/schedules/F_devices.csv'
    for r in csv.DictReader(open(f)) if os.path.exists(f) else ():
        try: x, y = float(r['x']), float(r['y'])
        except ValueError: continue
        m = re.search(r'at ([-+]?[\d.]+) m', r['note']) if '-RCT-' in r['address'] else None      # the note has the height
        if m and -33. < float(m[1]) < -25. and r['kind'] in ('MS', 'ST', 'VF'): o.append((x, y, 'ST' if r['kind'] != 'MS' else 'MS'))
    return o
_L = {}
def in_cells():
    """[(kind, x, y, z, cell)]: camera, antenna, telephone and speaker inside each cell, on the long wall without the machine; the repeater hangs outside beside a door"""
    o = []
    for k in CE.SETS:
        c = CE.CELL[k]; n = CE.WALL[k]; cx, cy = (c[0]+c[2])/2, (c[1]+c[3])/2; t = (-n[1], n[0]); hw = (c[2]-c[0])/2 if n[0] else (c[3]-c[1])/2; hl = (c[3]-c[1])/2 if n[0] else (c[2]-c[0])/2; p = lambda a, b: (round(cx+n[0]*a+t[0]*b, 2), round(cy+n[1]*a+t[1]*b, 2))
        o += [('cam', *p(hw-.35, hl-.35), CE.Z+3.4, k), ('ant', *p(hw-.35, 1.2), CE.Z+3.3, k), ('etel', *p(hw-.3, hl-2.6), CE.Z+1.4, k), ('sp', *p(hw-.35, -2.2), CE.Z+3.2, k)]
    return o
def hot():
    """points beside the hot gas ducts and in the gaps at the reactor: nothing of this set hangs there"""
    o = [(r*math.cos(t), -344.+r*math.sin(t), 'hot') for r in np.arange(11., 15.6, .7) for t in np.arange(0., 2*math.pi, .7/r)]
    for d in (.2, .8, 1.4): b = CE.setting()['core'].buffer(d).boundary; o += [(*b.interpolate(t).coords[0], 'hot') for t in np.arange(0., b.length, .7)]
    return o
def outside():
    """a point 1 m in front of each of the eight doors"""
    return [(d[0]+n[0], d[1]+n[1]) for k in CE.SETS for d in CE.DOOR[k] for n in [CE.WALL[k]]]
def seen_doors(q, R):
    """number of cameras that see each door"""
    W = np.array(outside()); C = np.array([d[1:3] for d in q.dev if d[0] == 'cam']); return [sum(math.dist(c, w) < TP.SEE and bool(Q.clear(R, c[None], w[None])[0]) for c in C) for w in W]
def layout():
    if _L: return _L
    s = hashlib.sha1(open(__file__, 'rb').read().split(b'# ==== end of the layout')[0]); s.update(open(f'{Q.HERE}/elec_cells.py', 'rb').read().split(b'def open_points')[0]); s.update(repr(fire('RCF', CE.Z)).encode()); f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'telecom_cells_{s.hexdigest()[:12]}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    old, oh = TP.fire, dict(TP.H)
    try:
        TP.fire = lambda h, z: fire(h, z)+hot(); TP.H.update(H)
        with CE.inside(): q = TP.lay('RCF', 'RCF', 1); g = Q.ground('RCF'); R = Q.block('RCF')
    finally: TP.fire = old; TP.H.clear(); TP.H.update(oh)
    from shapely.geometry import Point; x0, y0, x1, y1 = g.bounds; P = np.array([(x, y) for x in np.arange(x0+1, x1, 2.) for y in np.arange(y0+1, y1, 2.) if g.contains(Point(x, y))]); C = np.array([b for b in ((sx*(CE.RH['hx']-1.8), y) for sx in (1, -1) for y in range(-380, -304, 5))]+[(x, y) for x in range(-30, 31, 5) for y in (CE.RH['y0']+1.9, CE.RH['y1']-1.9)]); q.dev += [('data', round(CE.GR[k][0]+(1.2 if k[1] == '2' else 0.), 2), round(CE.GR[k][1]+(1.2 if k[1] == '1' else 0.), 2), CE.Z+1.2) for k in CE.SETS]; q.doors = seen_doors(q, R); taken = np.array([d[1:3] for d in q.dev]); C = np.array([c for c in C if np.hypot(*(taken-c).T).min() > 1.])
    d = np.sqrt(((C[:, None]-P[None])**2).sum(2)); v = np.zeros(d.shape, bool); i, j = np.nonzero(d < AP_R); v[i, j] = Q.clear(R, C[i], P[j]); s_ = np.zeros(len(P), bool)
    while s_.mean() < .95: gain = (v & ~s_).sum(1); i = int(gain.argmax()); assert gain[i] > 0, s_.mean(); s_ |= v[i]; q.dev.append(('ap', round(float(C[i][0]), 2), round(float(C[i][1]), 2), CE.Z+5.))      # wireless access points in sight
    q.net = float(s_.mean())
    _L['RCF', 'RCF'] = q; pickle.dump(dict(_L), open(f, 'wb')); return _L
# ==== end of the layout
def everything():
    """the floor with the devices in the cells"""
    import copy; q = copy.copy(layout()['RCF', 'RCF']); q.dev = q.dev+[d[:4] for d in in_cells()]; return {('RCF', 'RCF'): q}
def watt(x, y):
    """W of the horn at this place"""
    return CELL_W if any(c[0] < x < c[2] and c[1] < y < c[3] for c in CE.CELL.values()) else H['RCF'][3]
def level_cell():
    """dBA in a cell that stands, speaker of 95 dB at 1 W 1 m, 12 m away, without the echo; needed over 65 dBA of fans"""
    return 95+10*math.log10(CELL_W)-20*math.log10(12.)
def checks(ok):
    q = layout()['RCF', 'RCF']; ok(min(q.doors) > 0, f'a cell door that no camera sees {q.doors}'); ok(q.net >= .95, 'wireless on the floor of the reactor hall'); ok(level_cell() >= 65+15, 'speaker in a cell'); g = CE.setting()['cells']
    from shapely.geometry import Point; ok(all(g.contains(Point(d[1], d[2])) for d in in_cells()), 'devices of the cells'); ok(not any(g.contains(Point(d[1], d[2])) for d in q.dev), 'a device of the hall stands in a cell')
if __name__ == '__main__':
    import sheet, collections; from sheet import load; load(); q = everything()['RCF', 'RCF']; print(q.doors, f'level {q.level:.1f}/{q.need} seen {q.seen:.3f} radio {q.radio:.0f} net {q.net:.2f}', collections.Counter(d[0] for d in q.dev), level_cell()); b = []; checks(lambda c, m: c or b.append(m)); print(b)
