"""Fuel cell units EPU-A (24ES07) and EPU-B (24EP07) as solids: 24 modules of 200 kW each, headers over the rows, trunk to the corridor wall, cooling pumps FCP-24 and buffer tank.
Places and outline of the modules (1.21 x 0.74 x 2.20 m), boards, inverter: electrical set (places.json). Heat, flow, 70/55 degC, buffer: set M, sheet M-228. Gas flow: E_gas.csv. The inside of a module, all headers and the place of pumps and buffer are an own first design.
usage: python places.py, then python fuel_cells.py   (NOSTEP=1: check only). Axes of a unit: a along the room to the bow, b from the corridor wall outward, z = 0 on the floor."""
from generators import *
MAT.update({'cell stack': (2200., (.20, .32, .45)), 'electronics': (750., (.25, .45, .35)), 'steel sheet': (7850., (.86, .90, .87)), 'pumps, filters': (1800., (.55, .57, .60))})
HEAT, H2, FLOW, DT, BUF = 3586., 262., 61.5, 15., 3.5; NM = 24                             # kW and kg/h of one unit at full power, L/s, K, m3
OD = {20: (.0269, .002), 25: (.0337, .0026), 40: (.0483, .0026), 50: (.0603, .0029), 65: (.0761, .0029), 80: (.0889, .0032), 100: (.1143, .0036), 125: (.1397, .004), 150: (.1683, .0045), 200: (.2191, .0063)}
# service: place on the module (x, y), DN module, DN header, DN trunk, colour, station of the trunk, name
SV = {'pw': (-.50, -.335, 20, 40, 40, (.35, .60, .75), 0., 'Product water'), 'cs': (-.36, -.215, 50, 125, 200, (.25, .50, .85), 0., 'Cooling water in, 55 degC'), 'cr': (-.12, -.030, 50, 125, 200, (.80, .30, .20), 0., 'Cooling water out, 70 degC'),
      'h2': (.10, .12, 25, 50, 100, (.85, .75, .15), 0., 'Hydrogen, 5 bar'), 'o2': (.25, .21, 20, 40, 65, (.30, .70, .85), 0., 'Oxygen, 5 bar'), 'vt': (.42, .30, 20, 50, 65, (.55, .55, .55), 0., 'Vent of hydrogen side')}
ZH, ZT_ = 2.62, 2.90                                                                       # headers and trunk over the floor
def area(d): o, t = OD[d]; return pi*(o/2-t)**2
def module():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); X_, Y_ = .605, .37; e = .0015
    post = cut(box((-.02, -.02, 0), (.02, .02, 2.198)), box((-.017, -.017, -.1), (.017, .017, 2.3))); add('Module, post', post, 'steel sheet', [move((sx*(X_-e-.02), sy*(Y_-e-.02), 0)) for sx in (-1, 1) for sy in (-1, 1)])
    add('Module, front and back', box((-X_, Y_-e, 0), (X_, Y_, 2.198)), 'steel sheet', [gp_Trsf(), move((0, -2*Y_+e, 0))]); add('Module, side', box((X_-e, -Y_+e, 0), (X_, Y_-e, 2.198)), 'steel sheet', [gp_Trsf(), move((-2*X_+e, 0, 0))])
    add('Module, roof', cut(box((-X_, -Y_, 2.198), (X_, Y_, 2.2)), *[cyl((v[0], v[1], 2.1), (v[0], v[1], 2.3), OD[v[2]][0]/2) for v in SV.values()]), 'steel sheet')
    sh = box((-.56, -.325, 0), (.56, .325, .003)); add('Module, shelf', sh, 'steel sheet', [move((0, 0, z)) for z in (.10, .95, 1.50)])
    add('Cell stack, 184 cells', box((-.129, -.10, 0), (.129, .10, .30)), 'cell stack', [move((sx*.18, sy*.115, 1.00)) for sx in (-1, 1) for sy in (-1, 1)]); add('Stack, end plate', box((-.01, -.105, 0), (.01, .105, .31)), 'aluminium 2219', [move((sx*.18+k*.1392, sy*.115, .995)) for sx in (-1, 1) for sy in (-1, 1) for k in (-1, 1)])
    add('Converter to the DC bus', box((-.45, -.27, 1.52), (.45, .27, 1.98)), 'electronics'); add('Gas blowers, separators, cell pump, ion filter', box((-.45, -.25, .11), (.45, .25, .62)), 'pumps, filters')
    for v in SV.values(): o, t = OD[v[2]]; add(f'Module, pipe end, {v[7]}', tube((v[0], v[1], 2.05), (v[0], v[1], 2.20), o/2, t), 'steel 304L', col=v[5])
    return L
class Net:
    """pipes of one service: straight tubes between nodes, a hollow block of plate at each corner and branch. Everything runs along a, b or z"""
    def __init__(s): s.E = []
    def add(s, dn, *p): s.E += [(dn, a, b) for a, b in zip(p, p[1:])]
    def build(s, h):
        k_ = lambda p: tuple(round(c, 4) for c in p); on = lambda p, a, b: abs(math.dist(a, p)+math.dist(p, b)-math.dist(a, b)) < 1e-6 and math.dist(a, p) > 1e-6 and math.dist(b, p) > 1e-6
        pts = {k_(p) for _, a, b in s.E for p in (a, b)}; E = []
        for dn, a, b in s.E: q = sorted([a, *[p for p in pts if on(p, k_(a), k_(b))], b], key=lambda p: math.dist(p, a)); E += [(dn, k_(x), k_(y)) for x, y in zip(q, q[1:])]
        deg = {}; [deg.setdefault(p, []).append((dn, q)) for dn, a, b in E for p, q in ((a, b), (b, a))]; size = {}; out = {}; put = lambda key, make, c: out.setdefault(key, [None, []])[1].append(c) or out[key].__setitem__(0, out[key][0] or make()); P_ = lambda p: (p[0], h*p[1], p[2])
        for p, n in deg.items():
            if len(n) == 1: continue
            m = max(d for d, _ in n); r = OD[m][0]/2*1.12; t = OD[m][1]*1.3; size[p] = r; c = P_(p); W = sorted((d, tuple(round((v-u)/math.dist(c, P_(q)))+0 for u, v in zip(c, P_(q)))) for d, q in n)
            def block():
                B = cut(box([-r]*3, [r]*3), box([-r+t]*3, [r-t]*3))
                for d, w in W: rr = (OD[d][0]/2-OD[d][1])*.85; B = cut(B, box([min(0, x*2*r) if x else -rr for x in w], [max(0, x*2*r) if x else rr for x in w]))
                return B
            put((m, *W), block, c)
        s.len = {}
        for dn, a, b in E:
            L = math.dist(a, b); w = [(v-u)/L for u, v in zip(a, b)]; i, j = size.get(a, 0), size.get(b, 0); assert L-i-j > .005, f'no room for a pipe between {a} and {b}'
            p, q = P_([u+x*i for u, x in zip(a, w)]), P_([v-x*j for v, x in zip(b, w)]); p, q = sorted((p, q)); d = tuple(round(y-x, 4) for x, y in zip(p, q)); put((dn, d), lambda: tube((0, 0, 0), d, OD[dn][0]/2, OD[dn][1]), p); s.len[dn] = s.len.get(dn, 0)+L
        return [(x, [move(c) for c in cs]) for x, cs in out.values()]
flat = lambda L: [x.Moved(TopLoc_Location(t)) for x, ts in L for t in ts]
def unit(tag, r):
    it = r['items']; M = {int(k.split('/')[1]): v for k, v in it.items() if v['kind'] == 'fc'}; assert len(M) == NM; v = M[4]['n']; u = (-v[1], v[0]); u = u if u[1] > 0 else (-u[0], -u[1]); h = 1 if u[0]*v[1]-u[1]*v[0] > 0 else -1
    O = min(r['fp'], key=lambda p: p[0]*u[0]+p[1]*u[1]+3*(p[0]*v[0]+p[1]*v[1])); dot = lambda p, q: p[0]*q[0]+p[1]*q[1]; ab = lambda p: (dot((p[0]-O[0], p[1]-O[1]), u), dot((p[0]-O[0], p[1]-O[1]), v)); fl = r['z']
    R1 = rot((0, 0, 0), (0, 0, 1), math.atan2(u[1], u[0])); T = move((*O, fl)).Multiplied(R1); toship = lambda p: (O[0]+u[0]*p[0]+v[0]*p[1], O[1]+u[1]*p[0]+v[1]*p[1], fl+p[2])
    at, con = {}, {}
    for k, q in M.items():
        n = q['n']; x = (n[1], -n[0]); at[k] = move((*q['c'], fl)).Multiplied(rot((0, 0, 0), (0, 0, 1), math.atan2(x[1], x[0]))); con[k] = {s: ab((q['c'][0]+x[0]*w[0]+n[0]*w[1], q['c'][1]+x[1]*w[0]+n[1]*w[1])) for s, w in SV.items()}
    face_ = {k: (dot(q['n'], u), dot(q['n'], v)) for k, q in M.items()}; row2 = sorted((k for k in M if face_[k][1] > .9), key=lambda k: ab(M[k]['c'])[0]); row1 = sorted((k for k in M if face_[k][1] < -.9), key=lambda k: ab(M[k]['c'])[0]); end = sorted((k for k in M if face_[k][0] > .9), key=lambda k: ab(M[k]['c'])[1]); assert len(row1)+len(row2)+len(end) == NM
    return dict(tag=tag, r=r, M=M, at=at, con=con, row1=row1, row2=row2, end=end, ab=ab, T=T, h=h, toship=toship, u=u, v=v, O=O, fl=fl, door=ab(r['door'][0]))
GAS = .90                                                                                  # b where hydrogen and oxygen come up through the floor, straight under their trunks; vents: HYV-24 of set M, from the module ends
RISER = 1.20                                                                               # b where the cooling water comes down, in front of the extract unit that hangs over b 0.2 to 0.9
def pipes(U, ST, PA, PB, TA):
    """ST: {service: station a of the trunk}; PA, PB: pumps; TA: buffer, along a"""
    c = U['con']; N = {}
    for s, w in SV.items():
        if s == 'vt': continue
        n = N[s] = Net(); dh, dt = w[3], w[4]; zh = ZH-(.20 if s == 'pw' else 0); A = ST[s]; r1 = [c[k][s] for k in U['row1']]; r2 = [c[k][s] for k in U['row2']]; e = [c[k][s] for k in U['end']]; b1, b2, ae = r1[0][1], r2[0][1], e[0][0]
        for p in r1+r2+e: n.add(w[2], (*p, 2.20), (*p, zh))
        n.add(dh, (r1[0][0], b1, zh), (A, b1, zh)); n.add(dh, (A, b1, zh), (r1[-1][0], b1, zh)); n.add(dh, (A, b2, zh), (r2[0][0], b2, zh), (r2[0][0], b2, ZT_), (ae, b2, ZT_), (ae, (e[0][1]+e[-1][1])/2, ZT_), (ae, (e[0][1]+e[-1][1])/2, zh)); n.add(dh, (ae, e[0][1], zh), (ae, e[-1][1], zh)); du = {200: 150, 100: 80}.get(dt, dt); bt = RISER if s in ('cs', 'cr') else b2; n.add(du, (A, b1, zh), (A, b1, ZT_), (A, bt, ZT_)); n.add(200 if s in ('cs', 'cr') else du, (A, bt, ZT_), (A, bt, zh))
        if s == 'cr': n.add(150, (A, b2, zh), (A, RISER, zh)); n.add(200, (A, RISER, zh), (A, RISER, 0.))                                  # down to the sleeve
        elif s == 'cs': n.add(150, (A, b2, zh), (A, RISER, zh)); n.add(200, (A, RISER, zh), (A, RISER, .45), (PB, RISER, .45)); [n.add(150, (p, RISER, .45), (p, .95, .45)) for p in (PA, PB)]
        elif s == 'pw': n.add(dt, (A, b2, ZT_), (A, 0., ZT_))
        else: n.add(dt, (A, GAS, ZT_), (A, GAS, 0.))
    q = N['suction'] = Net(); q.add(200, (PA, .30, .45), (TA-1.05, .30, .45), (TA-1.05, 1.20, .45), (TA-.75, 1.20, .45)); [q.add(150, (p, .55, .45), (p, .30, .45)) for p in (PA, PB)]; q = N['from FCX'] = Net(); q.add(200, (TA+1.0, 1.20, 0.), (TA+1.0, 1.20, 1.85), (TA+.75, 1.20, 1.85)); return N
def bb(s):
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); p, q = b.CornerMin(), b.CornerMax(); return [v/K_ for v in (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())]
K_ = 1000.
def close(A, B, lim):
    """smallest gap between two lists of (box, shape); lim if none is nearer. Boxes first, so that only neighbours are measured"""
    g = lim
    for p, x in A:
        for q, y in B:
            if all(p[i]-g < q[i+3] and q[i]-g < p[i+3] for i in range(3)): g = min(g, gap(x, y))
    return g
boxes = lambda L: [(bb(x), x) for x in L]
def near(U):
    """pieces of the routes of all sets in this room, in full size"""
    from shapely.geometry import Polygon; box_ = Polygon([U['toship'](p+(0,))[:2] for p in ((-.2, -.3), (24.5, -.3), (24.5, 6.4), (-.2, 6.4))]).buffer(.1); from shapely.geometry import LineString; o = []
    for s in 'PMEFT':
        for q in json.load(open(f'{HERE}/../routes/{s}.json')):
            for a_, b_ in zip(q['pts'], q['pts'][1:]):
                if math.dist(a_, b_) < .01 or max(a_[2], b_[2]) < U['fl']-.05 or min(a_[2], b_[2]) > U['fl']+3.7 or not LineString([a_[:2], (b_[0]+1e-6, b_[1])]).intersects(box_): continue
                d = [y-x for x, y in zip(a_, b_)]; l2 = math.hypot(d[0], d[1])
                if 'd' in q: rt = cyl(a_, b_, q['d']/2)
                elif l2 < 1e-3: w, e = q['w']/2, q['h']/2; rt = prism([(a_[0]+(U['u'][0]*i*w+U['v'][0]*j*e), a_[1]+(U['u'][1]*i*w+U['v'][1]*j*e), min(a_[2], b_[2])) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, abs(d[2])))
                else: n_ = (-d[1]/l2*q['w']/2, d[0]/l2*q['w']/2); rt = prism([(a_[0]+n_[0], a_[1]+n_[1], a_[2]-q['h']/2), (a_[0]-n_[0], a_[1]-n_[1], a_[2]-q['h']/2), (a_[0]-n_[0], a_[1]-n_[1], a_[2]+q['h']/2), (a_[0]+n_[0], a_[1]+n_[1], a_[2]+q['h']/2)], d)
                rt = moved(rt, U['T'].Inverted()); o.append(((s, q['tag'], q['sys']), [(bb(rt), rt)]))
    return o
def plant(U, PA, PB, TA):
    h = U['h']; B = lambda a, b: box([min(a[0], b[0]), min(h*a[1], h*b[1]), a[2]], [max(a[0], b[0]), max(h*a[1], h*b[1]), b[2]]); c = (TA, h*1.20, 0); L = []
    pump = fuse(B((-.13, .62, .25), (.13, .88, .75)), B((-.12, .55, .35), (.12, .95, .55))); mot = cyl((0, h*.75, .76), (0, h*.75, 1.40), .17); base = B((-.25, .55, 0), (.25, .95, .245))
    L += [Part('Pump FCP-24, casing', pump, 'steel, cast', [move((p, 0, 0)) for p in (PA, PB)]), Part('Pump, motor 22 kW', mot, 'pumps, filters', [move((p, 0, 0)) for p in (PA, PB)], (.16, .30, .33)), Part('Pump, block', base, 'glass fibre G10', [move((p, 0, 0)) for p in (PA, PB)], (.5, .5, .5))]
    R = .75; hd = .375; z0 = .20; H = 1.56; an = [i*pi/12 for i in range(1, 7)]; arc = lambda R, hd, zb, top: [(R*math.sin(a), zb+(hd if top else -hd)*math.cos(a)) for a in an]      # heads as short cones; a round tip does not survive STEP
    prof = lambda e: arc(R-e, hd-e, z0+hd, False)+arc(R-e, hd-e, z0+hd+H, True)[::-1]; sol = lambda p: revolve([(c[0]+x, c[1], z) for x, z in [(0, p[0][1]), *p, (0, p[-1][1])]], c, (0, 0, 1)); out, inn = sol(prof(0.)), sol(prof(.006))
    L.append(Part('Buffer tank', cut(out, inn), 'steel 304L')); L.append(Part('Buffer tank, skirt', tube((c[0], c[1], 0), (c[0], c[1], z0+hd), R+.008, .0078), 'steel 304L')); U['buf'] = vol(inn); U['tank'] = (R, z0+2*hd+H); return L
if __name__ == '__main__':
    from shapely.geometry import Polygon; O2 = H2*8; PW = H2*9; rh = 100*(5.0)/(4.124*293); ro = rh*16
    M = module(); m, c = schedule('fuel_cell_module', M); o = overlaps(M); [print('     ', *q) for q in o]; check('no two parts of a module in the same place', f'{len(o)}', not o); e = extent(M); check('module inside 1.21 x 0.74 x 2.20 m', '', max(e[3]-e[0]-1.21, e[4]-e[1]-.74, e[5]-2.2) < 1e-3)
    print(f'   One module: {HEAT/NM:.0f} kW heat, {FLOW/NM:.2f} L/s water, {H2/NM:.1f} kg/h hydrogen, {O2/NM:.0f} kg/h oxygen, {PW/NM:.0f} kg/h water made')
    for nm, q, dn in (('cooling water, module', FLOW/NM/1e3, 50), ('cooling water, header of 8', FLOW/3e3, 125), ('cooling water, trunk', FLOW/1e3, 200), ('hydrogen, module', H2/NM/3600/rh, 25), ('hydrogen, header of 8', H2/3/3600/rh, 50), ('hydrogen, trunk', H2/3600/rh, 100), ('oxygen, module', O2/NM/3600/ro, 20), ('oxygen, header of 8', O2/3/3600/ro, 40), ('oxygen, trunk', O2/3600/ro, 65)): w = q/area(dn); lim = 3. if 'cool' in nm else 30.; check(f'{nm}, DN{dn}', f'{w:.1f} m/s', w < lim)
    MASS, FEET, CONN, HIT, ENV = [], [], [], [], []; jobs = []; SH = 0; OLD = ('HG-24', 'OG-24'); KNOWN = {('EPU-B', 'HXF-24-5')}      # the extract duct stands on module 9 of 24EP07: no header can pass; the duct has to move, see README
    for tag in ('EPU-A', 'EPU-B'):
        r = P['rooms'][tag]; U = unit(tag, r); h = U['h']; a9 = U['con'][U['row2'][-1]]; top2 = max(q[0] for q in a9.values()); dr = U['door'][0]; print(f"{tag}, room {r['room']}: rows of {len(U['row1'])}, {len(U['row2'])} and {len(U['end'])} modules; row 2 ends at a = {top2:.2f}, door at {dr:.2f}")
        b1 = {s: [U['con'][k][s][0] for k in U['row1']] for s in SV}; CL = lambda s, a: min(abs(a-q) for q in b1[s]); ST = {}; a = top2+.35
        for s in ('pw', 'h2', 'o2', 'vt'):
            while CL(s, a) < .14: a += .02
            ST[s] = a; a += .28
        RT = near(U); a0 = max(a, dr+.55+.50)
        for sh in range(SH, 20):                                                                   # the cooling pipes move to the bow until they pass the ducts
            a = a0+.25*sh
            for s in ('cr', 'cs'):
                while CL(s, a) < .24: a += .02
                ST[s] = a; a += .55
            PA = ST['cs']+.75; PB = PA+.95; TA = PB+1.6; N = pipes(U, ST, PA, PB, TA); K = plant(U, PA, PB, TA); q = boxes([x for s in ('cr', 'cs', 'suction', 'from FCX') for x in flat(N[s].build(h))]+[p.all() for p in K])
            if min(close(q, x, .06) for y, x in RT if (tag, y[1]) not in KNOWN and y[1][:5] not in OLD) >= .05: break
        SH = sh                                                                                # the second room uses the same places, so that its extract unit can move to where the first has it
        nm = {**{s: SV[s][7] for s in SV}, 'suction': 'Cooling water, buffer to pumps', 'from FCX': 'Cooling water from the exchanger, 55 degC'}; col = {**{s: SV[s][5] for s in SV}, 'suction': SV['cs'][5], 'from FCX': SV['cs'][5]}
        PP = [Part(f'{nm[s]}, {i+1}', q, 'steel 304L', t, col[s]) for s, n in N.items() for i, (q, t) in enumerate(n.build(h))]; pm = sum(p.m*len(p.at) for p in PP); water = sum(L*area(dn) for s, n in N.items() if s in ('cs', 'cr', 'suction', 'from FCX') for dn, L in n.len.items())
        net = {s: compound([p.all() for p in PP if p.name.startswith(nm[s]+', ')]) for s in N}; pc = {s: boxes(flat([(p.shape, p.at) for p in PP if p.name.startswith(nm[s]+', ')])) for s in N}; pc['pumps and buffer'] = boxes([p.all() for p in K]); ks = list(N); g = min((close(pc[x], pc[y], .2), x, y) for i, x in enumerate(ks) for y in ks[i+1:] if {x, y} != {'cs', 'suction'}); check('pipes of different services clear of each other', f'{g[0]*1e3:.0f} mm, {g[1]} and {g[2]}', g[0] > .015)
        inv = U['T'].Inverted(); loc = lambda q, z0=0., gr=0.: prism([(x, h*y, z0) for x, y in [U['ab'](p) for p in q]], (0, 0, 1.)); rect = lambda q: [(q['c'][0]+s*q['w']/2*q['n'][1]+t*q['d']/2*q['n'][0], q['c'][1]-s*q['w']/2*q['n'][0]+t*q['d']/2*q['n'][1]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        SL = {k: prism([(x, h*y, 0) for x, y in map(U['ab'], rect(q))], (0, 0, q['h'])) for k, q in r['items'].items()}; allp = compound([*net.values(), *[p.all() for p in K]]); bd = {k: gap(s, allp) for k, s in SL.items() if '/' not in k}; k_ = min(bd, key=bd.get); check('pipes and pumps clear of transformer, inverter and boards', f'{bd[k_]:.2f} m, {k_}', bd[k_] > .1)
        kp = compound([p.all() for p in K]); g = min(gap(s, kp) for k, s in SL.items() if '/' in k); check('pumps and buffer more than 1.0 m from the modules', f'{g:.2f} m', g > 1.); g = gap(net['h2'], compound([p.all() for p in K if 'motor' in p.name])); check('and motors from the hydrogen pipes', f'{g:.2f} m', g > 1.)
        over = {k: s for k, s in SL.items() if '/' not in k}; wet = compound([net[s] for s in ('cs', 'cr', 'pw')]); w = [k for k, s in over.items() for x in [gap(prism([(x, h*y, 0) for x, y in map(U['ab'], rect(r['items'][k]))], (0, 0, 3.4)), wet)] if x < .05]; check('no water pipe over transformer, inverter or boards', f'{w or "none"}', not w)
        fp = Polygon([U['ab'](p) for p in r['fp']]); R_, Ht = U['tank']; foot = [(TA-R_, 1.2-R_, TA+R_, 1.2+R_), (PA-.25, .18, PB+.25, 1.33), (ST['cr']-.13, RISER-.13, ST['cr']+.13, RISER+.13), (ST['cs']-.13, RISER-.13, ST['cs']+.13, RISER+.13), (TA+.87, 1.07, TA+1.13, 1.33)]; check('pumps, buffer, risers in the room', '', all(fp.buffer(-.05).contains(Polygon([(a0, b0), (a2, b0), (a2, b2), (a0, b2)])) for a0, b0, a2, b2 in foot)); check('buffer holds 3.5 m3', f"{U['buf']:.2f} m3", U['buf'] >= BUF); check('risers clear of the door opening', f"{ST['cr']-.13-dr-.55:.2f} m", ST['cr']-.13-dr-.55 > .3)
        km = sum(p.m*len(p.at) for p in K); print(f'   modules {NM*m:.1f} t, pipes {pm:.2f} t, pumps and tank {km:.2f} t, water {water+U["buf"]:.1f} m3')
        ship_ = {}
        for y, rt in RT:
            g, k = min((close(q, rt, .06), nm.get(s_, s_)) for s_, q in pc.items())
            if g < (.03 if y[1][:3] == 'HYV' else .001 if y[1][:5] == 'PW-24' else .05) and not (y[1][:5] == 'PW-24' and k == nm['pw']): y = (tag, k, *y); ship_[y] = min(ship_.get(y, 9), g)
        HIT += [[*k, f'{g:.3f}'] for k, g in ship_.items()]; [print('      touches', *k, f'{g*1e3:.0f} mm') for k, g in ship_.items()]; new = [k for k in ship_ if (k[0], k[3]) not in KNOWN and k[3][:5] not in OLD]; check('pipes clear of the ducts, pipes and cables of the ship', f'{len(new)} nearer than 50 mm of {len(RT)} pieces in the room, and {len(ship_)-len(new)} known', not new)
        cg = U['toship']((*[sum(U['ab'](q['c'])[i] for q in U['M'].values())/NM for i in (0, 1)], c[2])); MASS += [[f'{tag}/1 to {NM}', f'{NM*m:.2f}', '0', *(f'{x:.2f}' for x in cg), f'{m*1e3:.0f} kg each'], [f'{tag} pipes', f'{pm:.2f}', f'{water:.2f}', '', '', '', 'hang from the deck above'], [f"FCP-24-{'2' if tag == 'EPU-A' else '1'}A, B", f'{sum(p.m*2 for p in K if p.name.startswith("Pump")):.2f}', '0', *(f'{x:.2f}' for x in U['toship'](((PA+PB)/2, .75, .6))), 'two pumps'], [f'{tag} buffer', f'{sum(p.m for p in K if p.name.startswith("Buffer")):.2f}', f"{U['buf']:.2f}", *(f'{x:.2f}' for x in U['toship']((TA, 1.2, Ht/2))), 'on a skirt']]
        for k, q in sorted(U['M'].items()):
            x = (q['n'][1], -q['n'][0]); FEET.append([f'{tag}/{k}', *(f'{q["c"][i]:.3f}' for i in (0, 1)), f"{U['fl']:.2f}", 4, '0.90 x 0.50', f'{m*G9/4:.1f}', f'{m*.5*c[2]/.5/2:.2f}'])
            for s, w in SV.items(): CONN.append([f'{tag}/{k}', w[7], *(f'{v:.3f}' for v in U['toship']((*U['con'][k][s], 2.2))), 0, 0, 1, w[2]])
        FEET.append([f'{tag} buffer', *(f'{v:.3f}' for v in U['toship']((TA, 1.2, 0))), 'skirt', 'ring 1.48', f"{(sum(p.m for p in K if p.name.startswith('Buffer'))+U['buf'])*G9:.0f}", '']); [FEET.append([f'{tag} pump {n}', *(f'{v:.3f}' for v in U['toship']((p, .75, 0))), 1, '0.50 x 0.40', f'{sum(q.m for q in K if q.name.startswith("Pump"))*G9:.1f}', '']) for n, p in (('A', PA), ('B', PB))]
        d3 = lambda a, b: (f"{U['u'][0]*a+U['v'][0]*b:.3f}", f"{U['u'][1]*a+U['v'][1]*b:.3f}")
        CONN.append([f'{tag} room', SV['pw'][7]+', at the corridor wall', *(f'{v:.3f}' for v in U['toship']((ST['pw'], 0., ZT_))), *d3(0, -1), 0, SV['pw'][4]]); [CONN.append([f'{tag} room', SV[s][7]+', sleeve in the floor', *(f'{v:.3f}' for v in U['toship']((ST[s], GAS, 0.))), 0, 0, -1, SV[s][4]]) for s in ('h2', 'o2')]
        CONN.append([f'{tag} room', 'Cooling water to FCX, sleeve in the floor', *(f'{v:.3f}' for v in U['toship']((ST['cr'], RISER, 0.))), 0, 0, -1, 200]); CONN.append([f'{tag} room', 'Cooling water from FCX, sleeve in the floor', *(f'{v:.3f}' for v in U['toship']((TA+1., 1.2, 0.))), 0, 0, -1, 200]); ENV.append([tag, r['room'], 'module 1.21 x 0.74 x 2.20, 1.0 m free in front', f'headers {ZH-.23:.2f} to {ZH+.08:.2f}, trunk to {ZT_+.11:.2f} over the floor', f'lift out of a module: headers stay, module rolls forward'])
        def again(U=U, a=(ST, PA, PB, TA), nm=nm, col=col):                                  # built anew for the file: the checks loosen the tolerances of the solids
            L = [Part(p.name, p.shape, p.mat, [U['at'][k].Multiplied(t) for k in sorted(U['M']) for t in p.at], p.col) for p in module()]; L += [Part(p.name, p.shape, p.mat, [U['T'].Multiplied(t) for t in p.at], p.col) for p in plant(U, *a[1:])]; return L+[Part(f'{nm[s]}, {i+1}', q, 'steel 304L', [U['T'].Multiplied(x) for x in t], col[s]) for s, n in pipes(U, *a).items() for i, (q, t) in enumerate(n.build(U['h']))]
        jobs.append((f'fuel_cells_{tag}', again))
    table('fuel_cells_mass', ['tag', 't', 't water', 'cog x', 'cog y', 'cog z', 'note'], MASS); table('fuel_cells_feet', ['tag', 'x', 'y', 'z', 'feet', 'spacing m', 'kN each, 1 g', 'kN up and down more at 0.5 m/s2'], FEET); table('fuel_cells_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN'], CONN); table('fuel_cells_routes', ['unit', 'pipe of mine', 'set', 'run', 'system', 'gap m'], HIT); table('fuel_cells_envelope', ['unit', 'room', 'module', 'overhead', 'note'], ENV)
    if not os.environ.get('NOSTEP'):
        import multiprocessing as mp; ctx = mp.get_context('fork'); run = [ctx.Process(target=lambda j=j: print(write(j[0], j[1]()), flush=True)) for j in jobs]; [p.start() for p in run]; [p.join() for p in run]; [BAD.append('a STEP file') for p in run if p.exitcode]
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
