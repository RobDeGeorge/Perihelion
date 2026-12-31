"""Pipes inside the two rooms of the fuel cells: hydrogen, oxygen and product water from the sleeves and the corridor wall to each of the 48 modules. They follow the solids of the 3D CAD set (equipment/fuel_cells.py) and end in the middle of its flanges (fuel_cells_connections.csv)"""
import csv, functools, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); FL = -4.; ZH, ZT = FL+2.62, FL+2.90; GAS = .90          # headers and trunk over the floor, m; distance of the gas risers from the corridor wall
OD = {20: .0269, 25: .0337, 40: .0483, 50: .0603, 65: .0761, 80: .0889, 100: .1143}
SV = {'H2': ('Hydrogen, 5 bar', 'hydrogen gas', 'HG-24', 25, 50, 100), 'O2': ('Oxygen, 5 bar', 'oxygen gas', 'OG-24', 20, 40, 65), 'water': ('Product water', 'product water', 'PW-24', 20, 40, 40)}          # name in the CAD list, system, tag, DN at a module, of a header, of the trunk
@functools.lru_cache(None)
def units():
    R = list(csv.DictReader(open(f'{HERE}/equipment/fuel_cells_connections.csv', encoding='utf-8-sig'))); o = {}
    for e, s in (('EPU-A', 'S'), ('EPU-B', 'P')):
        room = {r['connection'].split(',')[0]: (float(r['x']), float(r['y'])) for r in R if r['tag'] == e+' room'}; w = next(r for r in R if r['tag'] == e+' room' and r['connection'].startswith('Product')); v = (-float(w['dir x']), -float(w['dir y'])); u = (-v[1], v[0]); u = u if u[1] > 0 else (-u[0], -u[1])
        o[s] = dict(tag=e, u=u, v=v, O=room['Product water'], room=room, M={c: {int(r['tag'].split('/')[1]): (float(r['x']), float(r['y'])) for r in R if r['tag'].startswith(e+'/') and r['connection'] == SV[c][0]} for c in SV})
    return o
def runs():
    """[(system, tag, outside m, points)]"""
    o = []
    for s, U in units().items():
        u, v, O = U['u'], U['v'], U['O']; ab = lambda p: ((p[0]-O[0])*u[0]+(p[1]-O[1])*u[1], (p[0]-O[0])*v[0]+(p[1]-O[1])*v[1]); ship = lambda a, b, z: (O[0]+u[0]*a+v[0]*b, O[1]+u[1]*a+v[1]*b, z); K = {k: ab(p) for k, p in U['M']['H2'].items()}; W = {k: ab(p) for k, p in U['M']['water'].items()}
        face = {k: 'end' if abs(K[k][1]-W[k][1]) > abs(K[k][0]-W[k][0]) else 'row' for k in K}; bm = (min(K[k][1] for k in K if face[k] == 'row')+max(K[k][1] for k in K if face[k] == 'row'))/2; G = {'1': [k for k in K if face[k] == 'row' and K[k][1] > bm], '2': [k for k in K if face[k] == 'row' and K[k][1] < bm], 'e': [k for k in K if face[k] == 'end']}; assert sum(map(len, G.values())) == 24 and all(len(g) >= 2 for g in G.values()), G
        for c, (n, sy, tg, dm, dh, dt) in SV.items():
            P = {k: ab(p) for k, p in U['M'][c].items()}; r1, r2 = (sorted(P[k] for k in G[i]) for i in '12'); e = sorted((P[k] for k in G['e']), key=lambda p: p[1]); zh = ZH-(.20 if c == 'water' else 0); A = 0. if c == 'water' else ab(U['room']['Hydrogen' if c == 'H2' else 'Oxygen'])[0]; b1, b2, ae = r1[0][1], r2[0][1], e[0][0]; mid = (e[0][1]+e[-1][1])/2; t = f'{tg}-{s} in the room'; du = {100: 80}.get(dt, dt)
            add = lambda dn, *q: o.append((sy, t, OD[dn], [ship(*p) for p in q]))
            for p in r1+r2+e: add(dm, (*p, FL+2.20), (*p, zh))
            add(dh, (min(A, r1[0][0]), b1, zh), (max(A, r1[-1][0]), b1, zh)); add(dh, (max(A, r2[-1][0]), b2, zh), (r2[0][0], b2, zh), (r2[0][0], b2, ZT), (ae, b2, ZT), (ae, mid, ZT), (ae, mid, zh)); add(dh, (ae, e[0][1], zh), (ae, e[-1][1], zh)); add(du, (A, b1, zh), (A, b1, ZT), (A, b2, ZT), (A, b2, zh))
            add(dt, *(((A, b2, ZT), (A, 0., ZT)) if c == 'water' else ((A, GAS, ZT), (A, GAS, FL))))
    return o
def missing():
    """points of the CAD list for these three services that no end of a pipe meets within 5 mm"""
    E = [p for q in runs() for p in (q[3][0], q[3][-1])]; return [(U['tag'], c, k) for U in units().values() for c in SV for k, p in U['M'][c].items() if min(math.dist((*p, FL+2.2), e) for e in E) > .005]
