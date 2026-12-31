"""Telecom of the jump drive hall V14 and the energy halls V15, V16: horns, emergency telephones, cameras, antennas, repeaters, counters of people, and what the field of the ring does to them. Placed as in telecom_prop.py; numbers of the field from elec_jump.py."""
import os, math, pickle, hashlib, elec_jump as EJ, telecom_prop as TP, elec_prop as Q; J, E = EJ.J, EJ.E
H = {'JMP': ('Jump drive hall', (('JMF', 1), ('JMG', 1)), 72., 15., 107., 4.5, 'no iron, power off before the jump'), 'ENS': ('Energy hall, starboard', (('ENF', 1), ('ENG', 1), ('ENT', 1)), 72., 15., 107., 3.4, 'IP65'), 'ENP': ('Energy hall, port', (('ENF', -1), ('ENG', -1), ('ENT', -1)), 72., 15., 107., 3.4, 'IP65')}
SITE = {'JMP': 'TR-06R', 'ENS': 'ZC-NAC-S1', 'ENP': 'ZC-NAC-P1'}
ENC = {'TR-06R': ('Telecom room of deck 6 aft', (8.45, -270.5), 68), 'ZC-NAC-S1': ('Nacelle drive starboard, wall', (141.9, -222.), 0), 'ZC-NAC-P1': ('Nacelle drive port, wall', (-141.9, -222.), 0)}
LIM_E = 5.                                                       # mT that switches, power supplies and cameras bear, assumed
def fire(h, z):
    """call points, strobes and detectors of set F at one height, as telecom_prop.fire. For the port hall as seen on the starboard side"""
    import fire_jump as FJ; k = -1 if h == 'ENP' else 1; return [(k*p[0], p[1], t) for c, t, *p in FJ.last() if c == h and t in ('MS', 'VF', 'GO', 'S', 'AS', 'BD') and z-.5 < p[2] < z+8]
_L = {}
def layout():
    if _L: return _L
    s = hashlib.sha1(open(__file__, 'rb').read().split(b'# ==== end of the layout')[0]); [s.update(open(f'{Q.HERE}/{n}.py', 'rb').read()) for n in ('fire_jump', 'elec_jump')]; s.update(repr(sorted((a, len(q.lamps)) for a, q in EJ.lamps().items())).encode()); f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'telecom_jump_{s.hexdigest()[:12]}.pkl')
    if os.path.exists(f): _L.update(pickle.load(open(f, 'rb'))); return _L
    old, oh = TP.fire, dict(TP.H)
    try:
        TP.fire = fire; TP.H.update(H)
        with EJ.inside() as go:
            for h, v in H.items():
                for a, k in v[1]: go(a); _L[h, a] = TP.lay(h, a, 1); _L[h, a].k = k; _L[h, a].dev = [(kd, k*x, y, z) for kd, x, y, z in _L[h, a].dev]
    finally: TP.fire = old; TP.H.clear(); TP.H.update(oh)
    pickle.dump(dict(_L), open(f, 'wb')); return _L
# ==== end of the layout
def field(p):
    """mT at a place (x, y, z) with the energy that steel holds, and with all of it"""
    d = EJ.size(); return [1e3*EJ.ring_b(math.hypot(p[0], p[2]-J['z']), p[1]-J['y'], a) for a in (d.at_max, d.at_all)]
def doors():
    """[(tag, zone it leads into, x, y, z)] of the ten doors with counters"""
    import elec_jump_draw as D; Z = {'HD-23-5': 'Corridor between the gates', 'HD-23-6': 'Corridor between the gates', 'HD-26-1': 'Energy hall, starboard', 'HD-32-3': 'Energy hall, starboard', 'HD-26-2': 'Energy hall, port', 'HD-32-4': 'Energy hall, port'}; o = []
    for r in D.doors(): v = list(r.values()); o.append((v[0], Z.get(v[0], 'Jump drive hall'), float(v[4]), float(v[5]), {'23': 0., '26': -12., '32': -36.}[v[3]]))
    return o
def files(write_csv):
    write_csv('T_jump_counters', ['door', 'zone', 'x', 'y', 'z', 'counter 1', 'counter 2', 'mT, steel ring', 'mT, all the energy'], [[t, zn, x, y, z, f'PC-1 {t}, light curtains', f'PC-2 {t}, camera', *[round(v, 1) for v in field((x, y, z))]] for t, zn, x, y, z in doors()])
def points():
    return [[f'PC-{t}', p, k, '', n] for t, *_ in doors() for p, k, n in (('People inside, counter 1', 'AI', 'hard wire to IL-J-1'), ('People inside, counter 2', 'network', 'compared with counter 1'), ('Counters differ or fault', 'BI', 'no permit to charge'))]
if __name__ == '__main__':
    import collections
    for k, q in layout().items(): print(k, f'level {q.level:.1f}/{q.need} seen {q.seen:.3f} radio {q.radio:.0f}', dict(collections.Counter(d[0] for d in q.dev)))
    print([(d, [round(v, 1) for v in field(d[2:])]) for d in doors()])
