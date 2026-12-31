"""Hydrogen and oxygen from the ends of the feed lines at y -389 to the 18 rear engines, and the drive gas of the feed pumps. Sheets: plumb_rear_draw.py, P-229, P-230, P-707.
Places of the engines: 3D CAD set e489a8a, cad/equipment/engine_places.csv; needs of an engine: README there, "Rear engines". Starboard and port are the same: each side feeds one main group of six, two lower engines and one upper one.   run: python plumb_rear.py  prints the numbers"""
import functools, math, types
import plumb_types
import plumb_cryo as CR
from plumb_kit import check
N = types.SimpleNamespace; SAT = CR.SAT
# ---------------------------------------------------------------- basis
ENG = {**{f'M{m}-{i+1}': (s*(36+9*math.cos(a)), -489.08, 5+9*math.sin(a)) for m, s in ((1, -1), (2, 1)) for i, a in enumerate(math.radians(q) for q in (0, 60, 120, 180, 240, 300))}, 'L1-1': (-13., -495.28, -33.), 'L1-2': (-21., -495.28, -33.), 'L2-1': (21., -495.28, -33.), 'L2-2': (13., -495.28, -33.), 'U1-1': (4., -495.28, 38.), 'U1-2': (-4., -495.28, 38.)}
# M1 in the table runs from the inside to the outside, as the mirror image: the angles above give the same places
NEED = dict(H2=(16.1, 150., 200), O2=(96.9, 20., 150)); OFF = dict(H2=(.64, -.17), O2=(-.60, -.32)); RUN = .8          # kg/s at full push, m of liquid over the boiling pressure at the pump of the engine, DN of its flange; flange from the swing point: x, y; push at which the ship runs
SWING = 6.; PLATE = dict(M=-487.4, L=-488., U=-488.); AFT = -468.          # degrees; heat plate; aft face of the block
JK = {('H2', 600): 1.0, ('H2', 500): .90, ('H2', 400): .75, ('H2', 300): .50, ('H2', 200): .40, ('O2', 400): .60, ('O2', 300): .50, ('O2', 250): .45, ('O2', 200): .40, ('O2', 150): .35}          # outside of the vacuum jacket, m
IDN = {600: .590, 500: .490, 400: .389, 300: .306, 250: .255, 200: .2073, 150: .1583}
MU_R = 5e-5
XH, ZH, XO, ZO = CR.XH, CR.ZH, CR.XO, CR.ZO; YH, YO, YL = -460., -462., -456.; RH, RO = 6.8, 5.2; YRH, YRO = -474., -478.          # planes in the aft end of the block; rings inside the frame drum of the main group, its engines stand on 9 m
ZGAP = -30.                    # oxygen runs in the gap between engine hall (floor -28) and lower plant (roof -32)
def side(e): return 1 if e[0] == 'M' and e[1] == '2' or e[:2] == 'L2' or e == 'U1-1' else -1
def grp(e): return e[0]
# ---------------------------------------------------------------- pipes
@functools.lru_cache(None)
def pipes():
    """[(fluid, group, tag, DN, points, engines behind it)]"""
    o = []
    for k, S in ((1, 'S'), (-1, 'P')):
        c, hx = 36.*k, 17.*k; v = lambda r, a, y: (c+r*math.cos(math.radians(a))*k, y, 5+r*math.sin(math.radians(a))); E = [e for e in ENG if side(e) == k]; M = [e for e in E if e[0] == 'M']; L = [e for e in E if e[0] == 'L']; U = [e for e in E if e[0] == 'U'][0]
        a = lambda g, q, t, dn, p, n: o.append((g, q, t, dn, p, n)); fh, fo = v(RH, 300, YRH), v(RO, 240, YRO)
        a('H2', '-', f'LH-49-{S} to the rear engines', 600, [(k*XH, -389., ZH), (k*XH, YL, ZH), (k*XH, YH, ZH)], 9)
        a('H2', 'M', f'LH-49-{S}M main group', 500, [(k*XH, YH, ZH), (k*XH, YH, fh[2]), (fh[0], YH, fh[2]), fh], 6)
        a('H2', 'U', f'LH-49-{S}U upper engine', 200, [(k*XH, YH, fh[2]), (k*XH, YH, 30.), (ENG[U][0]+.64, YH, 30.), (ENG[U][0]+.64, YH, 38.), (ENG[U][0]+.64, -474., 38.)], 1)
        a('H2', 'L', f'LH-49-{S}L lower engines', 300, [(k*XH, YL, ZH), (k*XH, YL, -35.5), (hx+.64, YL, -35.5), (hx+.64, -472., -35.5)], 2)
        a('H2', 'L', f'LH-49-{S}L header', 300, [(ENG[L[0]][0]+.64, -472., -35.5), (hx+.64, -472., -35.5), (ENG[L[1]][0]+.64, -472., -35.5)], 1)
        a('O2', '-', f'LO-49-{S} to the rear engines', 400, [(k*XO, -389., ZO), (k*XO, -389.8, ZO), (k*XO, -389.8, ZGAP), (k*XO, YO, ZGAP)], 9)
        a('O2', 'M', f'LO-49-{S}M main group', 400, [(k*XO, YO, ZGAP), (k*XO, YO, fo[2]), (fo[0], YO, fo[2]), fo], 6)
        a('O2', 'U', f'LO-49-{S}U upper engine', 200, [(k*XO, YO, fo[2]), (k*XO, YO, 25.), (ENG[U][0]-.60, YO, 25.), (ENG[U][0]-.60, YO, 38.), (ENG[U][0]-.60, -474., 38.)], 1)
        a('O2', 'L', f'LO-49-{S}L lower engines', 250, [(k*XO, YO, ZGAP), (hx-.60, YO, ZGAP), (hx-.60, -476., ZGAP)], 2)
        a('O2', 'L', f'LO-49-{S}L header', 250, [(ENG[L[0]][0]-.60, -476., ZGAP), (hx-.60, -476., ZGAP), (ENG[L[1]][0]-.60, -476., ZGAP)], 1)
        a('H2', 'M', f'LH-49-{S}M ring', 400, [v(RH, q, YRH) for q in range(0, 361, 60)], 3); a('O2', 'M', f'LO-49-{S}M ring', 300, [v(RO, q, YRO) for q in range(0, 361, 60)], 3)
        for e in E:
            x, y, z = ENG[e]
            for g, r, yr in (('H2', RH, YRH), ('O2', RO, YRO)):
                dx, dy = OFF[g]; f = (x+dx, y+dy, z); dn = NEED[g][2]; j = f'{"LH" if g == "H2" else "LO"}-49-{e}'; ye = PLATE[e[0]]+1.2
                if e[0] == 'M':
                    q = min(range(0, 360, 60), key=lambda q: math.dist(v(9., q, 0), (x, 0, z))); p = [v(r, q, yr)]
                    hd = (x+.64, z); w = p[0]; far = lambda a, b: abs((b[0]-a[0])*(a[1]-hd[1])-(a[0]-hd[0])*(b[1]-a[1]))/max(math.dist(a, b), 1e-6)
                    if g == 'O2' and min(w[0], f[0]) < hd[0] < max(w[0], f[0]) and far((w[0], w[2]), (f[0], z)) < .75: p += [(x+1.6, yr, z), (x+1.6, yr, z-1.2), (f[0], yr, z-1.2)]          # round the hydrogen branch
                    p += [(f[0], yr, z), (f[0], ye, z)]
                elif e[0] == 'L': yy, zz = (-472., -35.5) if g == 'H2' else (-476., ZGAP); p = [(f[0], yy, zz), (f[0], yy, z), (f[0], ye, z)]
                else: p = [(f[0], -474., z), (f[0], ye, z)]
                o.append((g, e[0], f'{j} branch', dn, p, 1)); o.append((g, e[0], f'{j} last piece', dn, [(f[0], ye, z), f], 1))
    return o
SYS = dict(H2='liquid hydrogen', O2='liquid oxygen')
def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
# ---------------------------------------------------------------- numbers
def chain(k, e, g):
    """pieces from y -389 to the flange of one engine: [(DN, m, engines, resistance of the fittings)]"""
    S = 'S' if k > 0 else 'P'; P = {t: (dn, plen(p), n) for q, gr, t, dn, p, n in pipes() if q == g}; h = 'LH' if g == 'H2' else 'LO'; o = [(*P[f'{h}-49-{S} to the rear engines'], 1.5)]
    if e[0] == 'M': o += [(*P[f'{h}-49-{S}M main group'], 2.0)]+[(P[f'{h}-49-{S}M ring'][0], P[f'{h}-49-{S}M ring'][1]/2, 3 if i == 0 else 2, 1.5) for i in (0,)]
    elif e[0] == 'L': o += [(*P[f'{h}-49-{S}L lower engines'], 2.0), (P[f'{h}-49-{S}L header'][0], 4., 1, 1.)]
    else: d, l, n = P[f'{h}-49-{S}M main group']; o += [(*P[f'{h}-49-{S}U upper engine'], 2.6)]
    return o+[(*P[f'{h}-49-{e} branch'], 1.6), (*P[f'{h}-49-{e} last piece'], 1.2)]
def sat_p(g, T):
    """kPa where the liquid boils, from the two nearest rows of the table"""
    (p1, a), (p2, b) = [(p, SAT[g][p][0]) for p in (101, 376)]; B = math.log(p2/p1)/(1/a-1/b); return p1*math.exp(B*(1/a-1/T))
GAS = dict(H2=N(T=219., eff=.6, cp=14.3, R=4124., v=60., back=400.), O2=N(T=300., eff=.6, cp=.918, R=259.8, v=30.)); PIN = dict(H2=4000., O2=10000.)          # gas in front of the turbines: hydrogen straight from the cooling jacket of an engine, let down; oxygen made in the vaporiser. With oxygen at 4,000 kPa the gas warms the line so much that the pump never catches up at full push
HP = 14000.                    # kPa behind the cooling jacket, the least the CAD set names
@functools.lru_cache(None)
def calc():
    c = CR.calc(); o = N(rows=[], g={})
    for g in ('H2', 'O2'):
        rho = SAT[g][101][2]; line = c.feed[g]; f1 = NEED[g][0]*9; best = {}
        for run in (RUN, 1.):
            m = f1*run; dp0, v0 = CR.loss(g, m, line.d, line.L, 8.); 
            for e in ('M', 'L', 'U'):
                w = max((q for q in ENG if side(q) > 0 and q[0] == e), key=lambda q: sum(CR.loss(g, NEED[g][0]*n*run, IDN[dn], L, K)[0] for dn, L, n, K in chain(1, q, g))+rho*9.81*ENG[q][2]/1000)
                dp = sum(CR.loss(g, NEED[g][0]*n*run, IDN[dn], L, K)[0] for dn, L, n, K in chain(1, w, g)); vm = max(CR.loss(g, NEED[g][0]*n*run, IDN[dn], 1., 0.)[1] for dn, L, n, K in chain(1, w, g)[1:]); zp = -34.5 if g == 'H2' else -35.2
                best[run, e] = N(e=w, m=m, v0=v0, dp0=dp0, dp=dp, head=rho*9.81*(ENG[w][2]-zp)/1000, npsh=NEED[g][1]*9.81*rho/1000, vm=vm)
        # pump: rise so that the worst engine still has its height over the boiling pressure; the liquid is warmed by the pump and, for oxygen, by the gas of the turbine that joins it
        p0 = 110. if g == 'H2' else CR.PGAS0; q = GAS[g]; T0 = SAT[g][101][0]; cpl = 9.7 if g == 'H2' else 1.7; R_ = {}
        for run in (RUN, 1.):
            rise = line.pump
            for _ in range(60):
                m = f1*run; kw = m/rho*rise/.7; back = q.back if g == 'H2' else rise+200.+p0; w = q.cp*q.T*(1-(back/PIN[g])**(2/7))*q.eff; mg = kw/w; T2 = q.T-w/q.cp
                dT = kw*.3/m/cpl+(mg*(SAT['O2'][101][1]+.92*(T2-T0))/(m*cpl) if g == 'O2' else 0.); ps = sat_p(g, T0+dT); new = max(b.dp0+b.dp+b.head+b.npsh for (r, e), b in best.items() if r == run)+ps-p0
                if abs(new-rise) < .01: break
                rise = (rise+new)/2
            R_[run] = N(m=m, rise=rise, kw=kw, back=back, w=w, mg=mg, T2=T2, dT=dT, ps=ps, d=math.sqrt(mg/(PIN[g]*1000/q.R/q.T)/q.v*4/math.pi)*1000, v0=best[run, 'M'].v0)
        o.g[g] = N(best=best, r=R_, old=line.pump, oldkw=line.kw, p0=p0)
        check(R_[RUN].v0 <= CR.V_LIM[g], f'Rear engines, {g}: speed in the feed line of one side at {RUN*100:.0f} % push, m/s at most {CR.V_LIM[g]:.0f}', f'{R_[RUN].v0:.1f}; at full push {R_[1.].v0:.1f}'); check(R_[1.].back < .6*PIN[g] and math.isfinite(rise), f'Rear engines, {g}: pressure the feed pump has to add, kPa', f'{R_[RUN].rise:.0f} at {RUN*100:.0f} %, {R_[1.].rise:.0f} at full push')
        o.g[g].full = min(1., CR.V_LIM[g]/R_[1.].v0)
    h, x = o.g['H2'].r, o.g['O2'].r; TV = 200.; o.vap = {r: N(cold=x[r].mg*(SAT['O2'][101][1]+.92*(TV-SAT['O2'][101][0]))/1000, warm=x[r].mg*.92*(GAS['O2'].T-TV)/1000) for r in x}          # MW to make the gas of one side: to 200 K with hydrogen from the jackets over a helium loop, then with cooling water of the ship
    for r in x: o.vap[r].dT = o.vap[r].cold*1000/(NEED['H2'][0]*6*r*14.3)          # K off the hydrogen of six main engines
    b_ = o.g['O2'].best; o.el = {}
    for run in x:          # the same pump with an electric motor: no gas in the line
        m = x[run].m; rise = 1300.
        for _ in range(40): rise = max(b.dp0+b.dp+b.head+b.npsh for (r, e), b in b_.items() if r == run)+sat_p('O2', SAT['O2'][101][0]+rise/1141.2/.7*.3/1.7)-CR.PGAS0
        o.el[run] = N(rise=rise, kw=m/1141.2*rise/.7)
    o.bad = 4000.          # what the CAD set and the old basis give for the gas
    o.hpv = lambda m, d: m/(HP*1000/4124/219)/(math.pi/4*d*d)
    v = lambda k, l: math.pi/4*IDN[k]**2*l; o.vol = {g: {q: sum(v(dn, plen(p)) for a, b, t, dn, p, n in pipes() if a == g and b == q)/2 for q in ('-', 'M', 'L', 'U')} for g in ('H2', 'O2')}; o.len = {g: sum(plen(p) for a, b, t, dn, p, n in pipes() if a == g) for g in ('H2', 'O2')}
    o.inv = {g: {q: V*SAT[g][101][2] for q, V in o.vol[g].items()} for g in o.vol}; cyc = c.cyc; o.cyc = cyc; o.purge = {g: sum(V for q, V in o.vol[g].items() if q != '-')*2*cyc*110e3/CR.R_GAS[k]/293 for g, k in (('H2', 'He'), ('O2', 'N2'))}
    # joints: the flange moves with the swing
    a = math.radians(SWING); o.move = {g: math.hypot(*OFF[g])*2*math.sin(a/2)*1000 for g in OFF}; o.arm = .55; o.bend = {g: math.degrees(o.move[g]/1000/o.arm) for g in OFF}
    # nearest hydrogen to oxygen among these pipes, jacket to jacket
    S_ = [(g, t, JK[g, dn], a_, b_) for g, q, t, dn, p, n in pipes() for a_, b_ in zip(p, p[1:])]; pt = lambda a_, b_, i, n: [a_[j]+(b_[j]-a_[j])*i/n for j in range(3)]
    def gap(p, q): return min(math.dist(pt(p[3], p[4], i, 24), pt(q[3], q[4], j, 24)) for i in range(25) for j in range(25))-(p[2]+q[2])/2
    near = lambda p, q: all(min(p[3][i], p[4][i])-3 < max(q[3][i], q[4][i]) and min(q[3][i], q[4][i])-3 < max(p[3][i], p[4][i]) for i in range(3)); G = [(gap(p, q), p[1], q[1]) for p in S_ if p[0] == 'H2' for q in S_ if q[0] == 'O2' and near(p, q)]; o.apart = min(G); o.block = min([v_ for v_ in G if not any('branch' in t or 'last' in t for t in v_[1:])] or [(3., '', '')])
    check(o.apart[0] > .3, 'Rear engines: hydrogen and oxygen pipes, jacket to jacket, m over 0.3', f'{o.apart[0]:.2f}, {o.apart[1]}, {o.apart[2]}'); return o
# ---------------------------------------------------------------- drive gas
LPF = {1: ((47.57, -281.5, -33.40), (46.78, -281.5, -34.50), .2191), 2: ((47.57, -252.5, -33.40), (46.78, -252.5, -34.50), .2191), 3: ((46.349, -231.0, -34.18), (45.796, -231.0, -34.95), .1683)}          # flanges of LP-32-1 to -3, 3D CAD set: gas in, gas out, outside of the outlet; -4 to -6 are the mirror image
OPF = {1: ((24.6, -294.5, -33.59), 1, (24.6, -295.2, -33.10)), -1: ((-24.6, -295.9, -33.59), -1, (-24.6, -295.2, -33.10))}
XG, ZG, XV, YR_ = 41.6, -28.5, 42.8, -458.          # hydrogen gas: beside the feed line in the gap; over the manifold in the hall; reducing station
@functools.lru_cache(None)
def gas():
    """[(system, tag, outside m, points)]"""
    o = []; T_ = CR.PR['tanks']
    for k, S in ((1, 'S'), (-1, 'P')):
        q = lambda *P: [(k*x, y, z) for x, y, z in P]; a = lambda s, t, d, p: o.append((s, t, d, p)); H = 'hydrogen gas'; O = 'oxygen gas'
        a(H, f'GH-49-{S} from the jackets, 14 MPa', .0603, q((37.6, -486., -4.4), (37.6, -464., -4.4), (XG, -464., -4.4), (XG, -464., ZH), (XG, YR_, ZH)))
        a(H, f'GH-32-{S} drive gas', .1143, q((XG, YR_, ZH), (XG, -301.8, ZH), (XG, -301.8, ZG), (XV, -301.8, ZG), (XV, -231., ZG)))
        for i in (1, 2, 3):
            f, g_, d = LPF[i]; n = i+3*(k < 0); x, y, r, t = T_[i-1]; xt = x-3.*(1 if i < 3 else .55); zt = -t-r/2*math.sqrt(1-((x-xt)**2+1.69)/r/r)-.55; xe = g_[0]-.33; zl = -32.9 if i < 3 else -33.3
            a(H, f'GH-32-{n} drive gas to LP-32-{n}', .0889, q((XV, y, ZG), (f[0], y, ZG), f)); a(H, f'GH-32-{n} gas from LP-32-{n} to HT-32-{n}', d, q(g_, (xe, y, g_[2]), (xe, y+1.3, g_[2]), (xe, y+1.3, zl), (xt, y+1.3, zl), (xt, y+1.3, zt)))
        f, dy, u = OPF[k]; n = 1 if k > 0 else 2; yy = f[1]+dy*.9
        a(O, f'GO-49-{S} drive gas from the vaporiser', .1683, [(k*23.3, YR_, -31.), (k*23.3, -387.4, -31.), (k*14.2, -387.4, -31.), (k*14.2, -387.4, CR.ZL), (k*14.2, yy, CR.ZL), (k*14.2, yy, f[2]), (f[0], yy, f[2]), f])
        a(O, f'GO-32-{S} back into the line', .2730, [(u[0], u[1], u[2]+.4), (k*CR.XL, u[1], u[2]+.4), (k*CR.XL, u[1], -35.2)])
    return o
def runs(): return [(SYS[g], t, JK[g, dn], p) for g, q, t, dn, p, n in pipes()]+gas()
if __name__ == '__main__':
    o = calc()
    for g, q in o.g.items():
        print(g, 'pump before', round(q.old), 'kPa', round(q.oldkw), 'kW; full push', round(q.full, 2)); [print('  ', r, e, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in vars(b).items()}) for (r, e), b in q.best.items()]; [print('  run', r, {k: round(v, 2) for k, v in vars(b).items()}) for r, b in q.r.items()]
    print('vap', o.vap, 'electric', o.el, 'vol', o.vol, 'purge', o.purge, 'move', o.move, o.bend, 'apart', o.apart, o.block, o.len)
