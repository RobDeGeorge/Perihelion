"""Halls that came last: spine cargo bays, nacelle drives, water tank galleries, engine plants, and the corridors without rooms. Heat, units, places, pipes and smoke. The drawings are in mech_bigs.
The lights and motors come from schedules/loads_E.csv. Places are tested against the collision model of the ship, so nothing stands in a machine or in a door."""
import csv, os, math, functools, collections, numpy as np, basis as B, mech_model as MM, mech_cold as CO
from mech_model import N, DK, HERE, Point, LineString, box, size_pipe, KW_CHW, Q_CO2, HFG, RC
H = CO.H_; SP, NA, TK, PT = H.SPINE, H.NAC, H.TANK, H.PLANT; HX = CO.HX; SHIP = os.path.join(HERE, '../bevy_demo/assets/ships')
RING_KW, RINGS = 10., [-401.5+25*i for i in range(10)]                     # assumed: heat that one ring coil of a nacelle drive gives to the air; y of the ring coils, from the ship model
WET_OPEN = .02                                                            # assumed: part of the drinking water that still gives vapour to the gallery, with covers over the cells
T_WATER, AIR_V = 18., .10                                                 # degC of the drinking water; m/s of air over it
WALK, SEE = 1.0, 60.                                                      # m/s of walking in thin smoke; s from the fire to the alarm and the first step
def loads_E(pre):
    """[(tag, kW)] of the electrical list; the program stops when it has none"""
    f = f'{HERE}/schedules/loads_E.csv'; o = [(r['tag'], float(r['kw'])) for r in csv.DictReader(open(f)) if r['tag'].startswith(pre)] if os.path.exists(f) else []
    if not o: raise ValueError(f'loads_E.csv has no lines {pre}')
    return o
kw_ = lambda *p: sum(k for q in p for _, k in loads_E(q))
def evap():
    """kg/h from the open water of one tank if nothing covered it: ASHRAE, w = A (0.089 + 0.0782 v)(pw - pa)/Y, one side"""
    y, x = zip(*TK['outer']); yy = np.linspace(TK['y0'], TK['y1'], 400); A = float(np.trapezoid([v-(TK['xg'] if u < TK['yg'] else TK['x0']) for u, v in zip(yy, np.interp(yy, y, x))], yy)); ps = lambda t: .61094*math.exp(17.625*t/(t+243.04)); pw, pa = ps(T_WATER), ps(B.T_DB[1])*B.RH/100; Y = 2454.
    return N(A=A, pw=pw, pa=pa, kg=max(0., A*(.089+.0782*AIR_V)*(pw-pa)/Y*3600), dew=MM.dew(MM.W_ROOM))
def halls():
    """entries of the hall list, one of two equal sides each"""
    a = (SP['x1']-SP['x0'])*(SP['y1']-SP['y0']); an = (2*NA['half'])*(NA['y1']-NA['y0']); at = (TK['xg']-TK['x0'])*(TK['yg']-TK['y0']); e = evap(); L = lambda k, ar: kw_(k)/2*1000/ar
    return [dict(k='SPB', no=26, name='Spine cargo bays', rooms='Cargo bays beside the spine, starboard and port, floor on deck 26', part='fwd', tapkey='SPINEBAYS', at=(0, 160), z=0, n=2, area=a, vol=a*(SP['z1']-SP['z0']), light=L('SPB-26-LT', a), heat=kw_('SPB-26-TR')/2*.3, people=6, u=2000., dmin=len(SP['slots'])-1, big=1, prim0=1),
      dict(k='NAC', no=32, name='Nacelle drives', rooms='Nacelle drive halls, starboard and port', part='aft', tapkey='NACELLE', at=(0, -1000), z=0, n=2, area=an, vol=1690.*(NA['y1']-NA['y0']), light=L('NAC-32-LT', an), heat=RING_KW*len(RINGS), people=2, u=4000., big=1, prim0=1, own=1),
      dict(k='TNK', no=22, name='Tank galleries', rooms='Dry galleries beside the drinking water tanks', part='fwd', tapkey='TANKGAL', at=(49, 201.4), z=0, n=2, area=at, vol=at*(TK['z1']-TK['z0']), light=0., heat=kw_('DWT-22-')/2*.6, people=2, u=3000., lat=e.kg*WET_OPEN*HFG/3600, qc=500., big=1)]
def taps(h):
    """the two tank galleries hang on the two short risers PS, so they are two takers"""
    if h.k != 'TNK': return [h]
    return [N(h, n=1, name=f'{h.name}, {w}', tapkey=h.tapkey+w[0].upper(), at=(sx*49, 201.4), cool=h.cool/2, chw=h.chw/2, cond=h.cond/2, prim=h.prim/2) for sx, w in ((1, 'starboard'), (-1, 'port'))]
def nac_plant(h):
    """two chillers for each nacelle hall, one of them standby, in the cold bay of the heat exchanger hall; their heat goes through the pipes of the second way out into the aft condenser water"""
    import mech_plant as MP
    c = N(); te, tc = 277.15, 320.15; c.cop = .60*te/(tc-te); c.L = way_len(); load = h.cool1; q = load/KW_CHW; c.sc = size_pipe(q); c.dp = 5*math.ceil((2*c.L*1.4*c.sc[2]/1000+30+30+40)*1.1/5); c.kwp = q*c.dp/1000/MP.PUMP_EFF; c.load = load+c.kwp; c.kw = 10*math.ceil(c.load*1.1/10); c.comp = c.load/c.cop; c.rej = c.load+c.comp; c.q = q; c.cw = c.rej/MP.KW_CW; c.cwp = c.cw*120/1000/MP.PUMP_EFF; c.scw = size_pipe(c.cw); c.motor = MP.motor(c.kwp); c.cmotor = MP.motor(c.comp); c.wmotor = MP.motor(c.cwp); return c
def sens(D):
    """what other heats of a ring coil would ask for: [(kW a ring, kW a hall, units on duty, chiller kW, pipe, heat to the aft radiators kW, part of today's)]"""
    import mech_plant as MP; h0 = next(h for h in MP.HALLS if h['k'] == 'NAC'); o = []; base = D.plant['aft'].rej-D.plant['aft'].own
    for k in (5., RING_KW, 20., 40.): g = MP.big_halls([dict(h0, heat=k*len(RINGS))])[0]; c = nac_plant(g); o.append((k, k*len(RINGS), g.cool1, g.duty, c.kw, c.sc[0], 2*c.rej, 2*c.rej/base))
    return o
# ---------------------------------------------------------------- collision model
@functools.lru_cache(None)
def mesh(n):
    import trimesh; m = trimesh.load(f'{SHIP}/{'' if n[:3] in ('cor', 'she') else 'interior_'}{n}_collider.glb', force='mesh'); v = m.vertices; return trimesh.Trimesh(np.c_[v[:, 0], -v[:, 2], v[:, 1]], m.faces, process=False)
@functools.lru_cache(None)
def cut(n, axis, at):
    """lines of the model in a plane across x, y or z, in the two other axes"""
    import trimesh; s = trimesh.intersections.mesh_plane(mesh(n), np.eye(3)[axis], np.eye(3)[axis]*at); k = [i for i in range(3) if i != axis]; return [LineString(np.round(q[:, k], 2)) for q in s if math.dist(*q) > .02]
def hits(n, a, b, w, h):
    """triangles of the model inside the box w wide and h high round the line a-b"""
    t = mesh(n).triangles; a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); d = d/L; up = np.array((1., 0, 0)) if abs(d[2]) > .9 else np.array((0, 0, 1.)); s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); R_ = np.stack((d, s, u)); lo, hi = np.array((0, -w/2, -h/2)), np.array((L, w/2, h/2)); A0, A1 = np.minimum(a, b)-max(w, h), np.maximum(a, b)+max(w, h); t = t[((t.max(1) > A0) & (t.min(1) < A1)).all(1)]; q = (t-a)@R_.T; q = q[((q.max(1) > lo) & (q.min(1) < hi)).all(1)]; c = 0
    for p in q:
        P = list(p)
        for i in range(3):
            for sg, v in ((1, hi[i]), (-1, -lo[i])):
                o = []
                for j in range(len(P)):
                    e, f = P[j], P[(j+1) % len(P)]; x, y = v-sg*e[i], v-sg*f[i]
                    if x >= 0: o.append(e)
                    if x*y < 0: o.append(e+(f-e)*x/(x-y))
                P = o
                if not P: break
            if not P: break
        c += len(P) > 2
    return c
def spot(n, x, y, z, dx, dy, h, step=(0, .5), k=24, gap=.12):
    """nearest free place for a box dx by dy by h that stands at z: tries y, then y +- step"""
    for i in range(k):
        for s in (1, -1) if i else (1,):
            X, Y = x+s*i*step[0], y+s*i*step[1]
            if not hits(n, (X-dx/2-gap, Y, z+.12+h/2), (X+dx/2+gap, Y, z+.12+h/2), dy+2*gap, h-.1): return X, Y
    raise AssertionError(('no free place', n, x, y, z))
# ---------------------------------------------------------------- places and pipes. One side is worked out on the starboard model; port is its mirror, tested on the port model
SIZE = dict(SPB=(1.2, 3.0, 2.2), NAC=(1.2, 3.6, 2.3), TNK=(1.1, 3.0, 2.2), PLT=(4.8, 2.5, 2.5)); FAN_D, SMK_D = 1.6, 1.0      # m: length across the ship, along it, height of a unit; smoke fan; smoke main of the spine bays
SMK_X, SMK_Z = 3.6, 9.2                                                   # the 1,000 mm pipe that the ship model already shows on the inboard wall of the spine bays
SHAFT = (-3.4, -422.95)                                                    # pipes and small air ducts beside stairs L, from deck 6 down to the lower engine plant
def pyl(x, v): return (x, NA['way_y']+v+NA['k']*(x-NA['u1']))
def way():
    """the pipe way from the cold bay to the nacelle, starboard: [(x, y, z)]"""
    v = 1.65; o = [(42.8, -381., -20.4), (42.8, -381., -17.6), (42.8, -380., -17.6), (81.4, -380., -17.6), (81.4, -356., -17.6), (81.4, -356., 3.6), (81.4, NA['way_y']+v, 3.6), (*pyl(NA['ceil'][0][0]+.3, v), 3.6)]
    for (a, b, t), (_, _, t2_) in zip(NA['ceil'], (*NA['ceil'][1:], (0, 0, None))):
        if t2_ is not None: o += [(*pyl(b-.6, v), t-.55), (*pyl(b-.6, v), t2_-.55)]
    return o+[(*pyl(143.05, v), NA['ceil'][-1][2]-.55), (143.05, -426., NA['ceil'][-1][2]-.55)]
def way_len(): W = way(); return sum(math.dist(a, b) for a, b in zip(W, W[1:]))+NA['y1']-NA['y0']
@functools.lru_cache(None)
def places():
    """{k: N(units=[(x, y)], fans=[(x, y, z)])} of the starboard side; for the plants PLU and PLL"""
    o = {}; dx, dy, h = SIZE['SPB']; o['SPB'] = N(z=SP['z0'], units=[spot('spine_s', 3.65, y-8, SP['z0'], dx, dy, h) for y in SP['slots']], fans=[(SMK_X+.2, y, SMK_Z) for y in (SP['y0']+1.6, SP['y1']-1.6)])
    dx, dy, h = SIZE['NAC']; o['NAC'] = N(z=NA['walk'], units=[spot('nacelle_s', 143.15, y, NA['walk'], dx, dy, h) for y in (-407., -358., -308., -258., -208.)], fans=[(NA['x']+s, y, -1.) for s, y in ((-7., NA['y0']+2.), (-7., NA['y1']-2.))])
    dx, dy, h = SIZE['TNK']; o['TNK'] = N(z=TK['z0'], units=[spot('water_s', 51.0, y, TK['z0'], dx, dy, h, (0, .25)) for y in (234.4, 238.6)], fans=[(54., y, TK['z1']-1.3) for y in (178., 187.)])
    dx, dy, h = SIZE['PLT']
    for k, n, z, t in (('PLU', 'plant_u', PT['up'][0], PT['up'][1]), ('PLL', 'plant_l', PT['low'][0], PT['low'][1])): o[k] = N(z=z, units=[spot(n, sx*x, y, z, dx, dy, h, (sx*.5, 0)) for sx, x, y in ((1, 11.5, -423.), (-1, 11.5, -423.), (-1, 14.5, -393.2))], fans=[(sx*14., -424., t-1.5) for sx in (1, -1)])
    return o
def cw_at(): return dict(ch=[(38.6, -381.8), (40.7, -381.8)], size=(1.3, 3.2, 2.0), pump=[(42.8, -382.2), (42.8, -380.2)])      # chillers and pump sets on the floor of the cold bay, at its aft wall: the lead pipes to the reactor pass over y -364 to -356
def pipes(D):
    """[(tag, system, points, diameter, through walls)] of the new mains, both sides"""
    g = {h.k: h for h in D.halls}; o = []; od = lambda s: MM.PIPE_OD[s[0]]+.05; P = places(); pair = ('chilled water flow', 'chilled water return')
    s = size_pipe(g['SPB'].chw); d0 = od(s); d = od(size_pipe(g['SPB'].chw/2)); za = -.85; ye = 124.4; yb = 158.5      # in the spine corridor under the return duct; to starboard over the ducts, to port beside them
    for i, nm in enumerate(pair): xt = -.72+.18*i; o.append(('CHW SPB', nm, [(-1.17+.2*i, 159.3, 3.21), (-1.17+.2*i, yb-.2*i, 3.21), (xt, yb-.2*i, 3.21), (xt, yb-.2*i, 2.97), (xt, ye-.8-.25*i, 2.97)], d0, 1))
    for sx in (1, -1):
        for i, nm in enumerate(pair):
            xt = -.72+.18*i; y = ye-.25*i-(.8 if sx < 0 else 0); zc = 3.66 if sx > 0 else 3.21; xd = sx*3.0; xm = sx*(3.85+.22*i); o.append(('CHW SPB', nm, [(xt, y, 2.97), (xt, y, zc), (xd, y, zc)], d, 1)); o.append(('CHW SPB', nm, [(xd, y, zc), (xd, y, za)], d, 1)); o.append(('CHW SPB', nm, [(xd, y, za), (xm, y, za), (xm, P['SPB'].units[0][1]-.5, za)], d, 0))
            for x, yu in P['SPB'].units: s1 = size_pipe(g['SPB'].chw/2/g['SPB'].duty); o.append(('CHW SPB', nm, [(xm, yu+.3*i, za), (xm, yu+.3*i, SP['z0']+SIZE['SPB'][2]+.15)], od(s1), 0))
        o.append(('SMK SPB', 'exhaust air', [(sx*SMK_X, SP['y0']+1.6, SMK_Z), (sx*SMK_X, SP['y1']-1.6, SMK_Z)], SMK_D, 2))
    c = D.nac; d = od(c.sc); W = way()
    for sx in (1, -1):
        for i, nm in enumerate(pair):
            q = [(sx*(x+(-.24*i if x < 82 else 0)), y+(.24*i if y == -380. else 0 if y < -380. else -.24*i if x < 142 else 0) if x < 143 or j < len(W)-1 else y, z) for j, (x, y, z) in enumerate(W)]; q[-2] = (sx*(143.05+.24*i), pyl(143.05+.24*i, 1.65)[1]-.24*i, W[-2][2]); q[-1] = (sx*(143.05+.24*i), P['NAC'].units[0][1], W[-1][2])
            o.append(('CHW NAC', nm, q, d, 1)); o.append(('CHW NAC', nm, [q[-2], (sx*(143.05+.24*i), P['NAC'].units[-1][1], W[-1][2])], d, 0))
            for x, yu in P['NAC'].units: o.append(('CHW NAC', nm, [(sx*(143.05+.24*i), yu, W[-1][2]), (sx*(143.05+.24*i), yu, NA['walk']+SIZE['NAC'][2]+.15)], od(size_pipe(c.q/g['NAC'].duty)), 0))
    s = size_pipe(g['TNK'].chw/2); d = od(s)
    for sx in (1, -1):
        for i, nm in enumerate(pair):
            y = 201.97 if sx > 0 else 200.78; z = 9.95-.14*i; xg = 50.75+.14*i; xc = (49.28 if sx > 0 else 49.0)+.14*i; o.append(('CHW TNK', nm, [(sx*xc, 201.4, 3.0), (sx*xc, y, 3.0), (sx*xc, y, z)], d, 1)); o.append(('CHW TNK', nm, [(sx*xc, y, z), (sx*xg, y, z)], d, 1)); zl = 6.78-.14*i; xo = 52.85+.14*i; ys = 223.+.3*i; o.append(('CHW TNK', nm, [(sx*xg, y, z), (sx*xg, ys, z), (sx*xo, ys, z), (sx*xo, ys, zl), (sx*xo, P['TNK'].units[-1][1]+.3*i, zl)], d, 0)); [o.append(('CHW TNK', nm, [(sx*xo, yu+.3*i, zl), (sx*(xo-1.1), yu+.3*i, zl), (sx*(xo-1.1), yu+.3*i, TK['z0']+SIZE['TNK'][2]+.15)], od(s), 0)) for _, yu in P['TNK'].units]      # over the pump room of set F, then under the stair to the units forward of it
    qe, qp = g['ENH'].chw, g['PLT'].chw; tz = lambda z: z+3.35; X, Y = SHAFT; st = [(68+3.21, 32, qe+qp), (tz(32), 0, qe+qp/2), (tz(0), -28, qe/2+qp/2), (tz(-28), -48, qp/2)]
    for i, nm in enumerate(pair):
        o.append(('CHW aft plants', nm, [(X+.32*i, -421.1, 71.21), (X+.32*i, Y, 71.21)], od(size_pipe(qe+qp)), 1))
        for a, b, q in st: o.append(('CHW aft plants', nm, [(X+.32*i, Y, a), (X+.32*i, Y, tz(b))], od(size_pipe(q)), 1))
        for k, z in (('PLU', PT['up'][0]), ('PLL', PT['low'][0])):
            d2 = od(size_pipe(qp/2)); d1 = od(size_pipe(qp/2/max(1, g['PLT'].duty))); zz = tz(z)-.02-.0*i; U = P[k].units; yy = Y+.55+.22*i
            o.append((f'CHW {k}', nm, [(X+.32*i, Y, zz), (X+.32*i, yy, zz)], d2, 1)); o.append((f'CHW {k}', nm, [(X+.32*i, yy, zz), (U[1][0]+1., yy, zz)], d2, 1)); ys = -420.75+.22*i; o.append((f'CHW {k}', nm, [(X+.32*i, yy, zz), (X+.32*i, ys, zz), (U[0][0]-1.6-.22*i, ys, zz), (U[0][0]-1.6-.22*i, yy, zz), (U[0][0]-1., yy, zz)], d1, 1)); xa = -(8.2+.22*i); o.append((f'CHW {k}', nm, [(xa, yy, zz), (xa, U[2][1]-.12+.24*i, zz), (U[2][0]+1., U[2][1]-.12+.24*i, zz)], d1, 0))
    da = D.shaft_d
    for i, nm in enumerate(('supply air', 'return air')): o.append(('S aft plants' if i == 0 else 'R aft plants', nm, [(X+1.0+.42*i, Y, 68+3.40), (X+1.0+.42*i, Y, tz(PT['low'][0]))], da, 1))
    return o
def corr_runs(D):
    """[(tag, system, points, w, h, diameter)] of the corridors without rooms"""
    o = []
    for c in D.corr:
        w, h = c.duct[:2]; zz = c.z+3.40
        for m in c.main: o.append((f'S corridor {c.no}', 'supply air', [(*p, zz) for p in m], w+.026, h+.026, None))
        for (x, y), (xc, yc) in zip(c.fcu, c.chase):
            for i, (nm, s_, k) in enumerate((('chilled water flow', '', .05), ('chilled water return', '', .05), ('supply air', 'S', 0), ('return air', 'R', 0))):
                d = MM.PIPE_OD[c.sc[0]]+k if k else c.d+.026*(s_ == 'S'); q = (xc+(0, .12, .38, .75)[i], yc); o.append((f'{s_ or "CHW"} corridor {c.no}', nm, [(*q, c.src+3.05), (*q, c.z+3.25), (q[0], y+(.35 if yc > y else -.35), c.z+3.25)], None, None, d))
    return o
def runs(D, run): return [run(nm, tag, pts, dia=d) for tag, nm, pts, d, _ in pipes(D)]+[run(nm, tag, pts, w, h, dia=d) for tag, nm, pts, w, h, d in corr_runs(D)]
def model_of(p):
    x, y, z = p; s = 's' if x > 0 else 'p'
    if y > 150 and z > 3.9 and 50 <= abs(x) < 58: return 'water_'+s
    if -170 <= y <= 128 and 2.7 < abs(x) < 22.4: return 'spine_'+s
    if abs(x) > 83: return 'nacelle_'+s
    if -386 < y < -300 and abs(x) > 37: return 'heat_'+s
    if y < -388 and z > 31: return 'plant_u'
    if y < -388 and z < -31: return 'plant_l'
def check(D):
    """[(name, ok, text)]"""
    P = places(); bad = []; n = 0
    for k, m in (('SPB', 'spine'), ('NAC', 'nacelle'), ('TNK', 'water')):
        dx, dy, h = SIZE[k]
        for sx, s in ((1, 's'), (-1, 'p')):
            for x, y in P[k].units: n += 1; hits(f'{m}_{s}', (sx*x-dx/2, y, P[k].z+.12+h/2), (sx*x+dx/2, y, P[k].z+.12+h/2), dy, h-.1) and bad.append((k, s, x, y))
            for x, y, z in P[k].fans if k != 'SPB' else []: n += 1; hits(f'{m}_{s}', (sx*x, y-.8, z), (sx*x, y+.8, z), FAN_D, FAN_D) and bad.append((k, 'fan', s, x, y, z))
    for k, m in (('PLU', 'plant_u'), ('PLL', 'plant_l')):
        for x, y, z in P[k].fans: n += 1; hits(m, (x, y-.8, z), (x, y+.8, z), FAN_D, FAN_D) and bad.append((k, 'fan', x, y, z))
    c = cw_at()
    for sx, s in ((1, 's'), (-1, 'p')):
        for x, y in c['ch']: n += 1; w, d, h = c['size']; hits(f'heat_{s}', (sx*x-w/2, y, HX['z0']+.12+h/2), (sx*x+w/2, y, HX['z0']+.12+h/2), d, h-.1) and bad.append(('chiller', s, x, y))
        for x, y in c['pump']: n += 1; hits(f'heat_{s}', (sx*x-.7, y, HX['z0']+.8), (sx*x+.7, y, HX['z0']+.8), 1.2, 1.2) and bad.append(('pumps', s, x, y))
    r = 0; pb = []
    for tag, nm, pts, d, th in pipes(D):
        for a, b in zip(pts, pts[1:]):
            m = model_of(np.add(a, b)/2)
            if m is None or th or math.dist(a, b) < .05: continue
            r += 1; e = np.subtract(b, a)/math.dist(a, b)*min(.03, math.dist(a, b)/3); q = hits(m, np.add(a, e), np.subtract(b, e), d, d); q and pb.append((tag, m, [round(float(v), 1) for v in (*a, *b)], q))
    st = []
    for tag, nm, pts, d, th in pipes(D):
        for a, b in zip(pts, pts[1:]):
            f = LineString([a[:2], b[:2]]).buffer(d/2) if math.dist(a[:2], b[:2]) > .01 else Point(a[:2]).buffer(d/2)
            st += [(tag, DK[z].no) for z in DK if min(a[2], b[2]) < z+3.9 and max(a[2], b[2]) > z+.1 for nm_, k, p in DK[z].shaft if k in ('stair', 'lift') and f.intersects(p)]
    S_ = [smoke_time(h) for h in D.halls if h.k == 'SPB'][0]; g = {h.k: h for h in D.halls}; e = kw_('ENP-15-LT', 'ENP-35-LT', )+.6*kw_('ENP-15-AX', 'ENP-35-AX'); pl = g['PLT']
    return [('Units, fans and chillers of the spine bays, nacelles, tank galleries and engine plants stand clear of the ship model', not bad, f'{n} items'+(f' {bad[:5]}' if bad else '')), ('Pipes in these halls clear the machines and walkways of the ship model', not pb, f'{r} pieces'+(f' {pb[:6]}' if pb else '')),
      ('No main of these halls passes a stair or a lift', not st, f'{len(pipes(D))} runs'+(f' {sorted(set(st))}' if st else '')), ('Spine cargo bays: people leave the gallery before the smoke comes down to 2.5 m over it', S_.t > S_.walk, f'{S_.t:.0f} s of smoke against {S_.walk:.0f} s'), ('Engine plants: heat of this set covers the list of the electrical set', pl.n*(pl.area*pl.light/1000+pl.heat) >= e, f'{pl.n*(pl.area*pl.light/1000+pl.heat):.0f} kW for {e:.0f} kW'), ('Nacelle chillers: one of two carries a hall', D.nac.kw >= D.nac.load, f'{D.nac.kw} kW for {D.nac.load:.0f} kW')]
GROW = .047                                                               # kW/s2, a "fast" fire: heat = GROW t2 up to the design fire
def smoke_time(h):
    """how long one bay between two ring frames holds the smoke over the gallery at height 0, with no fan at work; and the longest way out: a door every 50 m on the inboard gallery, the refuge cabins on the outboard walkway"""
    y = SP['slots']; A = (SP['x1']-SP['x0'])*(y[1]-y[0]); z = SP['z1']-SP['z0']; zg = -SP['z0']+2.5; t = 0.
    while z > zg: t += .5; q = min(h.sm_qc, GROW*t*t); m = .071*q**(1/3)*z**(5/3)+.0018*q; z -= m*(297+q/m)/353./A*.5
    q = h.sm_qc; m = .071*q**(1/3)*zg**(5/3)+.0018*q; w = lambda P: max(P[0]-SP['y0'], SP['y1']-P[-1], *((b-a)/2 for a, b in zip(P, P[1:]))); far = max(w(sorted(y)), w(sorted(SP['cabins']))); return N(t=t, far=far, walk=SEE+far/WALK, m=m, q=m*(297+q/m)/353.)
# ---------------------------------------------------------------- corridors without rooms
_L = [[(7.2, -420.25), (7.2, -269.)], [(7.2, -349.2), (-10., -349.2)]]; _K = lambda s: [(s*44.5, 363.), (s*40.76, 363.), (s*40.76, 334.5), (s*31., 334.5)]
CORR = [dict(no=14, z=36, src=40, at=(-5.6, 201.4), way='chase at the corridor wall', fcu=[(-5.6, 201.4)], chase=[(-8.4, 201.92)], main=[[(-5.0, 201.16), (3., 201.16)], [(-6.2, 201.16), (-10.16, 201.16), (-10.16, 172.21), (-13.5, 172.21)]]), dict(no=22, z=4, src=0, at=(-5.6, 201.4), way='chase at the corridor wall', fcu=[(-5.6, 201.4)], chase=[(-9.75, 201.9)], main=[[(-5.0, 201.4), (44., 201.4)], [(-6.2, 201.4), (-44., 201.4)]]),
  dict(no=25, z=-8, src=-4, at=(44.5, 363.), way='chase at the corridor wall', n=2, fcu=[(44.5, 363.), (-44.5, 363.)], chase=[(43.6, 363.95), (-44.7, 363.95)], main=[_K(1), _K(-1)]), dict(no=7, z=64, src=68, at=(5.5, -420.), way='chase at the corridor wall', part='aft', fcu=[(6., -420.25)], chase=[(5.4, -419.48)], main=_L),
  *[dict(no=n, z=z, src=68, at=(-3.4, -420.), way='pipe way beside stairs L', part='aft', fcu=[(-3.4, -420.)], chase=[], main=[[(-2.8, -420.), (4.5, -420.)]]) for n, z in ((15, 32), (30, -28))]]      # deck, floor, deck its air and water come from, where they come in, fan coils, supply ducts along the corridor
CORR_W = 15.                                                              # W/m2: lamps, screens and fans of a corridor
def corridors():
    o = []
    for c in CORR:
        g = N(c); g.setdefault('part', 'fwd'); g.setdefault('n', 1); a = DK[g.z].hall; a = a.intersection(box(-99, -999, 99, -100)) if g.part == 'aft' else a.intersection(box(-199, -100, 199, 999)); g.poly = a; g.area = a.area; g.q = 5*math.ceil((g.area*B.OA_AREA+2*B.OA_PERSON)/5); g.cool = (g.area*CORR_W+2*(B.PERSON_S+B.PERSON_L))/1000*1.1; g.fan = 50*math.ceil(g.cool*1000/(1.23*10.)/50); g.duct = MM.size_duct(max(g.fan/g.n, 100), 4.5, hs=(.15, .2)); g.chw = max(g.cool/KW_CHW, MM.Q_MIN_W if hasattr(MM, 'Q_MIN_W') else .03); g.sc = size_pipe(g.chw); g.tapkey = f'CORR{g.no:02d}'; g.tags = [f'FCU-{g.no:02d}-{i+1}' for i in range(g.n)]; g.d = next(d for d in (.1, .125, .16, .2, .25, .315, .4) if g.q/g.n/1000/(math.pi/4*d*d) <= 4.); g.fan_kw = .35*g.fan/1000; o.append(g)
    return o
# ---------------------------------------------------------------- second inlets of the stair fans
def inlets(D):
    """[N] one second inlet for each stair fan: an opening in the slab of the fan room, up or down one storey, that ends in a corridor or room there with a grille to the corridor"""
    import mech_plant as MP; o = []
    for x in MP.stair_fans(D):
        r = D.byid[x.room]; w = max(.4, .05*math.ceil(math.sqrt(x.q/1000/6./1.4)/.05)); l = .05*math.ceil(x.q/1000/6./w/.05); best = None
        for z in sorted((z for z in DK if z != x.z and abs(z-x.z) <= 8 and not DK[z].hall.is_empty), key=lambda z: (abs(z-x.z), -z)):
            for nm, p in [('corridor', DK[z].hall)]+([('garden hall', box(MP.GARDEN['x'][0], MP.GARDEN['y'][0], MP.GARDEN['x'][1], MP.GARDEN['y'][1]).difference(DK[0].hall.buffer(.3)).difference(MM.box(*MM.POND)))] if z == 0 else [])+[(q.id, q.fp) for q in DK[z].rooms if q.fp.intersects(r.fp)]:
                for a, b in ((w, l), (l, w)):
                    f = p.intersection(r.fp).buffer(-.05); m = f.buffer(-min(a, b)/2-.05)
                    for g in getattr(m, 'geoms', [m]):
                        if g.is_empty: continue
                        c = min((Point(v) for v in g.exterior.coords), key=lambda v: v.distance(DK[z].hall)); e = g.representative_point()
                        for v in (c, e):
                            q = box(v.x-a/2, v.y-b/2, v.x+a/2, v.y+b/2)
                            if f.contains(q): k = (abs(z-x.z), nm != 'corridor', nm != 'garden hall', v.distance(DK[z].hall)); best = min(best, (k, z, nm, q, v), key=lambda t: t[0]) if best else (k, z, nm, q, v)
            if best: break
        if best is None: raise AssertionError(('no second inlet for', x.tag, x.room))
        _, z, nm, q, v = best; b_ = q.bounds; L = abs(z-x.z)+(v.distance(DK[z].hall) if nm != 'garden hall' else 0.)+2.; u = x.q/1000/(w*l); dh = 2*w*l/(w+l); dp = .018*L/dh*.6*u*u+(.5+.3*2+2*.5+1.)*.6*u*u; o.append(N(x, z2=z, deck2=DK[z].no, room2=nm, w=b_[2]-b_[0], l=b_[3]-b_[1], at2=(v.x, v.y), L2=L, v=u, dp=dp, need=45.+60.+40.+dp))
    return o
def damper_rows(D):
    import mech_guard as GU; o = GU.damper_rows(); R_ = 'Fire 2 h and airtight'; S5 = 'Spring shut 5 s'
    for x in D.inlets: o += [(f'SID-{x.stair}-1', x.tag, f'Inlet 1 of the stair fan, corridor of deck {x.deck}', f'{x.w*1000:.0f}x{x.l*1000:.0f}', 'Smoke and fire damper, leakage class I', 'Motor 15 s, stays', 'As it is'), (f'SID-{x.stair}-2', x.tag, f'Inlet 2, slab to deck {x.deck2}, {x.room2}', f'{x.w*1000:.0f}x{x.l*1000:.0f}', 'Smoke and fire damper 2 h, leakage class I', 'Motor 15 s, stays', 'As it is')]
    for c in D.corr: o += [(f'SD-{c.no:02d}-{k}'+(str(i+1) if c.n > 1 else ''), '-', f'{c.way[0].upper()+c.way[1:]}, to deck {c.no}', f'round {c.d*1000:.0f}', R_, S5, 'Shut') for i in range(c.n) for k in 'SR']
    for sx in 'SP': o += [(f'SMD-26-{sx}{i+1}', f'SXF-26-SPB{"1" if sx == "S" else "2"}', f'Smoke main of the spine bays, bay {i+1}, {"starboard" if sx == "S" else "port"}', '1000x800', 'Smoke damper 250 degC, opens in the bay on fire only', 'Motor 15 s, stays', 'As it is') for i in range(len(SP['slots']))]
    for i, sx in enumerate('SP'):
        for h, where in (('SPB', 'Wall between the spine corridor and the bays'), ('NAC', 'Wall between heat exchanger hall and nacelle way'), ('TNK', 'Wall of the tank gallery, deck 22')): o += [(f'TRA-{h}-{sx}{k}', '-', f'{where}, {"starboard" if sx == "S" else "port"}, {"in" if k == 1 else "out"}', '400x300' if h != 'NAC' else '300x200', R_, S5, 'Shut') for k in (1, 2)]
    return o
