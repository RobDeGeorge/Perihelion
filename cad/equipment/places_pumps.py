"""Duties and places of the fire pumps and the feed pumps for hydrogen and oxygen, from the sets F and P -> places_pumps.json. Run again when they change."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source')); import halls as HL; HL.WAYS = [w for w in HL.WAYS if w[0] != 'jump']                       # fire_halls.py does not know the way 'jump' of the ship model yet and stops
import fire_calc as FC, plumb_cryo as PC, plumb_calc as PL, arch_fuel as FU
X = FC.run(); C = PC.calc(); R = FC.by_id(); o = dict(fire={}, room={}, feed={}); ring = lambda g: [[round(float(x), 3) for x in p[:2]] for p in g.exterior.coords[:-1]]
SHIFT = {'FP-03-1': (0, .55)}                                                             # as fire.py moves it after packing
for room in ('12TC03', '03RC03'):
    r = R[room]; tp = PL.tank_plan(room) if room == '12TC03' else []; o['room'][room] = dict(z=float(r.deck.z), fp=ring(r.fp), tanks=[ring(getattr(t, 'body', t[0] if isinstance(t, tuple) else t)) for t in tp] if tp else [], others={})
    for tag, (g, h) in X['fit'][room].items():
        s = SHIFT.get(tag, (0, 0)); q = [[a+s[0], b+s[1]] for a, b in ring(g)]
        if tag.startswith('FP'): u = X['sup']['fwd' if tag[3:5] == '12' else 'aft']; o['fire'][tag] = dict(room=room, body=q, h=h, z=float(r.deck.z), Q=u['rated'], p=u['p'], kw=u['kw'])
        o['room'][room]['others'][tag] = q
h = X['halls']['hold']; T = HL.TANK; GAL = [[T['x0'], T['y0']], [T['xg'], T['y0']], [T['xg'], T['yg']], [T['x0'], T['yg']]]
for sx, n0 in ((1, 1), (-1, 3)):
    for i in range(2): a, b = sorted((sx*50.5, sx*52.1)); o['fire'][f'FP-22-{n0+i}'] = dict(room='gallery '+('starboard' if sx > 0 else 'port'), body=[[a, 204+3.75*i], [b, 204+3.75*i], [b, 207.4+3.75*i], [a, 207.4+3.75*i]], h=2.2, z=float(T['z0']), Q=h['Q']/h['npump'], p=h['head'], kw=75.)
    o['room']['gallery '+('starboard' if sx > 0 else 'port')] = dict(z=float(T['z0']), fp=[[sx*x, y] for x, y in GAL], tanks=[], others={})
o['water'] = dict(top=float(T['z1']), z0=float(T['z0']))
for g in ('H2', 'O2'): f = C.feed[g]; d = C.drive[g]; o['feed'][g] = dict(m=f.m, head=f.pump, kw=f.kw, gas=d.m, back=d.back, T2=d.T2, dn=d.dn, rho=PC.SAT[g][101][2], drive=PC.DRIVE, chill=d.kw)
o['PUMP'] = [list(map(float, p)) for p in FU.PUMP]; o['suc'] = {k: float(v) for k, v in vars(C.suc).items()}
json.dump(o, open(f'{HERE}/places_pumps.json', 'w'), indent=1, default=float); print('DONE', {k: (v['Q'], v['p'], v['z'], v['body'][:3]) for k, v in o['fire'].items()}, o['feed'], o['room']['12TC03'], o['water'])
