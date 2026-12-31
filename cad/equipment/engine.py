"""Rear engines: one chamber of 0.5 MN with pumps, preburner and swing, the frames that carry six of them (main bells) or two (small bells). Asked by the drawings session; figures from engine_calc.py.
Engine: gimbal at the origin, jet towards -y. Frames: ship direction, y 0 at the aft face of the engineering block (y -468), axis of the bell on x 0, z 0.   usage: python engine.py      writes step/engine.step, step/engine_frame_{main,small}.step, tables"""
from kit import *; import engine_calc as Q, gas_loop as GL, numpy as np; from generators import overlaps
MAT.update({'nickel alloy': (8200., (.62, .58, .50)), 'copper alloy, channels': (6500., (.78, .45, .25)), 'nickel tubes': (5200., (.55, .50, .46)), 'titanium': (4430., (.62, .64, .68)), 'steel 304L': (7930., (.72, .74, .76))})
BAD = []; Y = (0, 1, 0); X_, Z_ = (1, 0, 0), (0, 0, 1); T_ = Q.contour(); YE = Q.YE
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
turn = lambda p, o=(0, 0, 0): revolve([(o[0]+r, y+o[1], o[2]) for y, r in p], o, Y)                                              # outline (y, radius) round a line along the engine
def band(c, a, b): return turn([(y, r+a) for y, r in c]+[(y, r+b) for y, r in reversed(c)])      # wall that follows the contour between a and b outside of it
rad = lambda y: float(np.interp(-y, [-q[0] for q in T_], [q[1] for q in T_])); PB, HX, OX = (0., .52), (.64, 0.), (-.60, 0.)      # preburner (x, z), axes of the two pumps
YS = -1.45                                                                                   # seam between chamber and nozzle, cooling enters here
def engine():
    L = []; add = lambda n, s, m, at=None, col=None: L.append(Part(n, s, m, at, col)); P = GL.pipe; ch = [q for q in T_ if q[0] > YS]+[(YS, rad(YS))]; nz = [(YS, rad(YS))]+[q for q in T_ if q[0] < YS]
    add('Chamber, liner with channels', band(ch, 0, .009), 'copper alloy, channels'); add('Chamber, jacket', band(ch, .0095, .019), 'nickel alloy'); add('Nozzle, wall of tubes', band(nz, .0, .005), 'nickel tubes')
    hats = [y for y in (-1.75, -2.05, -2.35, -2.65, -2.95)]; add('Nozzle, bands', compound([turn([(y+.02, rad(y+.02)+.0055), (y-.02, rad(y-.02)+.0055), (y-.02, rad(y)+.035), (y+.02, rad(y)+.035)]) for y in hats]), 'nickel alloy'); add('Nozzle, ring where the tubes turn', turn([(YE+.03, Q.RE+.0055), (YE, Q.RE+.0055), (YE, Q.RE+.035), (YE+.03, Q.RE+.035)]), 'nickel alloy')
    r_ = rad(YS)+.02; add('Ring for cooling in', cut(turn([(YS-.055, r_), (YS+.055, r_), (YS+.055, r_+.10), (YS-.055, r_+.10)]), turn([(YS-.050, r_+.005), (YS+.050, r_+.005), (YS+.050, r_+.095), (YS-.050, r_+.095)]), turn([(YS+.2, 0), (YS+.2, rad(YS+.2)+.0195), (YS-.0005, rad(YS)+.0195), (YS-.0005, rad(YS)+.0055), (YS-.06, rad(YS-.06)+.0055), (YS-.06, 0)])), 'nickel alloy')
    add('Ring for cooling out', cut(turn([(-.44, Q.RC+.02), (-.34, Q.RC+.02), (-.34, Q.RC+.10), (-.44, Q.RC+.10)]), turn([(-.435, Q.RC+.025), (-.345, Q.RC+.025), (-.345, Q.RC+.095), (-.435, Q.RC+.095)])), 'nickel alloy')
    add('Injector, plate with 240 elements', turn([(-.319, 0), (-.319, .177), (-.285, .177), (-.285, 0)]), 'copper alloy, channels')
    add('Injector, dome', cut(turn([(-.284, 0), (-.284, .177), (-.140, .177), (-.120, .15), (-.120, 0)]), turn([(-.30, 0), (-.30, .162), (-.148, .162), (-.135, .14), (-.135, 0)])), 'nickel alloy')
    add('Swing, lower block', cut(fuse(box((-.10, -.119, -.10), (.10, -.045, .10)), box((-.10, -.05, -.045), (-.055, .045, .045)), box((.055, -.05, -.045), (.10, .045, .045))), cyl((-1, 0, 0), (1, 0, 0), .0255)), 'titanium')
    add('Swing, cross', fuse(cyl((-.10, 0, 0), (.10, 0, 0), .025), cyl((0, 0, -.10), (0, 0, .10), .025), box((-.05, -.04, -.05), (.05, .04, .05))), 'steel S690QL'); add('Swing, upper block', cut(fuse(box((-.10, .045, -.10), (.10, .12, .10)), box((-.045, -.04, -.10), (.045, .05, -.055)), box((-.045, -.04, .055), (.045, .05, .10))), cyl((0, 0, -1), (0, 0, 1), .0255)), 'titanium')
    # pumps: wheels at the top, turbine at the bottom, shafts beside the engine axis
    for n, (x, z), rw, st, rt, y0 in (('hydrogen', HX, .159, 2, .15, -.20), ('oxygen', OX, .135, 1, .17, -.35)):
        o = (x, 0, z); yb = y0-.10-.12*st; yt = yb-.22; tr = lambda *p: turn(p, o)
        add(f'Pump for {n}, casing', cut(tr((y0, 0), (y0, .115), (y0-.10, .115), (y0-.10, rw+.05), (yb, rw+.05), (yb, 0)), tr((y0+.01, 0), (y0+.01, .098), (y0-.10, .098), (y0-.10, .099), (y0-.112, .099), (y0-.112, rw+.02), (yb+.012, rw+.02), (yb+.012, .06), (yb-.01, .06), (yb-.01, 0))), 'titanium' if st == 2 else 'nickel alloy')
        add(f'Pump for {n}, bearing housing', cut(tr((yb-.0005, 0), (yb-.0005, .085), (yt+.0005, .085), (yt+.0005, 0)), tr((yb+1, 0), (yb+1, .045), (yt-1, .045), (yt-1, 0))), 'nickel alloy')
        add(f'Pump for {n}, turbine casing', cut(tr((yt, 0), (yt, rt+.05), (yt-.20, rt+.05), (yt-.20, 0)), tr((yt+.01, 0), (yt+.01, .06), (yt-.015, .06), (yt-.015, rt+.035), (yt-.185, rt+.035), (yt-.185, 0))), 'nickel alloy')
        wh = [((y0-.10-.12*i-.030), (y0-.10-.12*i-.090)) for i in range(st)]; add(f'Pump for {n}, shaft with wheels and turbine', fuse(tr((y0-.02, 0), (y0-.02, .035), (yt-.15, .035), (yt-.15, 0)), tr((y0-.03, .03), (y0-.03, .092), (y0-.095, .092), (y0-.095, .03)), *[tr((a, .03), (a, .09), (b+.02, rw), (b, rw), (b, .03)) for a, b in wh], *[tr((yt-.03-.06*i, .03), (yt-.03-.06*i, rt+.02), (yt-.06-.06*i, rt+.02), (yt-.06-.06*i, .03)) for i in range(2)]), 'titanium' if st == 2 else 'nickel alloy')
        add(f'Pump for {n}, two brackets', compound([cut(box((min(x*.30, x*.80), y-.012, -.04), (max(x*.30, x*.80), y+.012, .04)), cyl((x, y-1, 0), (x, y+1, 0), .0855), cyl((0, y-1, 0), (0, y+1, 0), Q.RC+.0205)) for y in (yb-.05, yt+.05)]), 'nickel alloy')
    x, z = PB; add('Preburner', cut(turn([(-.30, 0), (-.30, .10), (-.34, .125), (-.66, .125), (-.70, .10), (-.70, 0)], (x, 0, z)), turn([(-.315, 0), (-.315, .09), (-.345, .112), (-.655, .112), (-.685, .09), (-.685, 0)], (x, 0, z)), cyl((x, -.71, z), (x, -.60, z), .060)), 'nickel alloy')
    # pipes, ends butt against the casings
    yh, yo = -.20-.34-.22-.10, -.35-.22-.22-.10; BORE = {}
    def g(n, p, r, t, R, m='nickel alloy'): add(n, P(p, r-t, r, R), m); BORE[n] = GL.sweep(p, r-t, R)
    rs = lambda rt: rt+.05
    g('Hot gas to the hydrogen turbine', [(0, -.7005, z), (0, yh, z), (HX[0], yh, z), (HX[0], yh, rs(.15)-.012)], .070, .007, .11); g('Hot gas to the oxygen turbine', [(-.0705, yh, z), (OX[0], yh, z), (OX[0], yh, rs(.17)-.012)], .050, .005, .09)
    g('Gas from the hydrogen turbine to the injector', [(HX[0], yh, -rs(.15)+.012), (HX[0], yh, -.42), (.30, yh, -.42), (.30, -.212, -.42), (.09, -.212, -.42), (.09, -.212, -.125)], .066, .005, .115); g('Gas from the oxygen turbine to the injector', [(OX[0], yo, -rs(.17)+.012), (OX[0], yo, -.38), (-.30, yo, -.38), (-.30, -.212, -.38), (-.09, -.212, -.38), (-.09, -.212, -.125)], .055, .005, .09)
    yp = -.20-.10-.18; g('Hydrogen, pump to cooling', [(HX[0]+.196, yp, .0), (HX[0]+.32, yp, 0), (HX[0]+.32, YS, 0), (rad(YS)+.1195, YS, 0)], .045, .005, .07); yq = -.35-.10-.06; g('Oxygen, pump to injector', [(OX[0], yq, .172), (OX[0], yq, .30), (OX[0], -.24, .30), (-.10, -.24, .30), (-.10, -.24, .120)], .050, .005, .075)
    g('Hydrogen, cooling to preburner', [(.0, -.39, Q.RC+.0995), (0, -.39, z-.124)], .045, .005, .05); g('Oxygen to preburner', [(OX[0]-.05, yq, -.170), (OX[0]-.05, yq, -.30), (OX[0]-.35, yq, -.30), (OX[0]-.35, yq, .52), (OX[0]-.35, -.40, .52), (-.124, -.40, .52)], .022, .003, .045, 'steel 304L')
    vb = lambda c, r, h: fuse(tube((c[0], c[1]-h, c[2]), (c[0], c[1]+h, c[2]), r+.03, .0295), cyl((c[0]+(r+.025), c[1], c[2]), (c[0]+(r+.16), c[1], c[2]), .045)); add('Main valve, hydrogen', vb((HX[0]+.32, -.95, 0), .046, .07), 'nickel alloy'); add('Main valve, oxygen', cut(fuse(cyl((-.42, -.24, .30), (-.30, -.24, .30), .078), cyl((-.36, -.24, .375), (-.36, -.24, .50), .045)), cyl((-1, -.24, .30), (1, -.24, .30), .0505)), 'nickel alloy')
    for n, x, y0, r in (('hydrogen DN200', HX[0], -.20, .1095), ('oxygen DN150', OX[0], -.35, .0841)): add(f'Inlet for {n}, flange', cut(turn([(y0+.0005, 0), (y0+.0005, r+.045), (y0+.03, r+.045), (y0+.03, 0)], (x, 0, 0)), cyl((x, -1, 0), (x, 1, 0), r-.004)), 'steel 304L')
    # two drives for the swing, 45 degrees from the pumps, from arms of the fixed block to a ring on the chamber
    add('Ring for the drives', cut(fuse(turn([(-.56, .178), (-.50, .178), (-.50, .215), (-.56, .215)]), *[cyl((0, -.53, 0), (.292*math.cos(math.radians(a)), -.53, .292*math.sin(math.radians(a))), .022) for a in (-45, -135)]), cyl((0, -1, 0), (0, 1, 0), .1775)), 'nickel alloy')
    for i, a in enumerate((-45, -135)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); A_, B_ = (.46*c, .085, .46*s), (.315*c, -.53, .315*s); u = np.array(B_)-A_; u = u/np.linalg.norm(u); m = tuple(np.array(A_)+u*.44); add(f'Drive for the swing {i+1}', fuse(cyl(tuple(np.array(A_)), m, .045), cyl(m, tuple(np.array(B_)-u*.012), .022)), 'steel S690QL')
    arms = [prism([(r*math.cos(math.radians(a))-w*math.sin(math.radians(a)), .121, r*math.sin(math.radians(a))+w*math.cos(math.radians(a))) for r, w in ((0, -.05), (.52, -.05), (.52, .05), (0, .05))], (0, .06, 0)) for a in (-45, -135)]; add('Fixed plate with two arms', fuse(box((-.16, .121, -.16), (.16, .181, .16)), *arms, *[cyl((.46*math.cos(math.radians(a)), .10, .46*math.sin(math.radians(a))), (.46*math.cos(math.radians(a)), .13, .46*math.sin(math.radians(a))), .03) for a in (-45, -135)]), 'steel S690QL')
    # weld the pipes in: the casing gets the opening, the pipe ends at its wall
    D = {p.name: p for p in L}
    for n, h in (('Hot gas to the hydrogen turbine', ('Pump for hydrogen, turbine casing',)), ('Hot gas to the oxygen turbine', ('Pump for oxygen, turbine casing', 'Hot gas to the hydrogen turbine')), ('Gas from the hydrogen turbine to the injector', ('Pump for hydrogen, turbine casing', 'Injector, dome', 'Injector, plate with 240 elements')), ('Gas from the oxygen turbine to the injector', ('Pump for oxygen, turbine casing', 'Injector, dome')),
                 ('Hydrogen, pump to cooling', ('Pump for hydrogen, casing', 'Ring for cooling in')), ('Oxygen, pump to injector', ('Pump for oxygen, casing', 'Injector, dome', 'Injector, plate with 240 elements')), ('Oxygen to preburner', ('Pump for oxygen, casing', 'Preburner')), ('Hydrogen, cooling to preburner', ('Ring for cooling out', 'Preburner'))):
        for q in h:
            if 'plate' not in q: put(D[q], one(cut(D[q].shape, BORE[n])))
            put(D[n], one(cut(D[n].shape, D[q].shape)))
    return L
from jump_ring import solids
def one(s): return max(solids(s), key=vol)
def put(p, s): p.__init__(p.name, s, p.mat, p.at, p.col)
# ---- frames: a lattice drum of tubes and hollow balls from the engineering block to the swings, 25 m behind it
EXIT = dict(main=-492.3, small=-498.5); SPOT = {k: v-Q.YE+468. for k, v in EXIT.items()}       # exits, ship y; gimbal from the face of the block at y -468. Main bells: behind the iris at y -492.8, on 9 m, or the jets burn its edge. Small bells: near the lip, or they burn the liner (engine_lip.py)
FR = dict(main=dict(spot=SPOT['main'], n=12, R=9., eng=range(0, 12, 2), col=(.1365, .0125), ring=(.1095, .010), dia=(.1095, .010), spoke=(.0841, .008), ball=(.36, .035), a0=0., bells=2),
          small=dict(spot=SPOT['small'], lv=(0, .263, .526, .79, 1), n=6, R=4., eng=(0, 3), col=(.1095, .016), ring=(.1095, .010), dia=(.1095, .010), spoke=(.0572, .0063), ball=(.42, .035), a0=0., bells=3))
FT = .30                                                                                     # middle of the half balls at the feet, behind the face of the block
def net(f):
    """points and tubes: (a, b, kind); balls at level 0 stand on the block"""
    n, R = f['n'], f['R']; H_ = f['spot']+.281+f['ball'][0]; nb = 4; lv = f.get('lv', (0, .25, .5, .75, 1)); N, E = [], []; at = lambda l, i: l*n+i % n
    for l in range(nb+1): N += [(R*math.cos(f['a0']+2*pi*i/n), -FT+(H_+FT)*lv[l], R*math.sin(f['a0']+2*pi*i/n)) for i in range(n)]
    for l in range(nb):
        for i in range(n): E.append((at(l, i), at(l+1, i), 'col')); E.append((at(l+1, i), at(l+1, i+1), 'ring')); E.append((at(l, i), at(l+1, i+1), 'dia') if (l+i) % 2 == 0 else (at(l, i+1), at(l+1, i), 'dia'))
    for l in (nb-1, nb): N.append((0., -FT+(H_+FT)*lv[l], 0.)); E += [(len(N)-1, at(l, i), 'spoke') for i in range(n)]
    E.append((len(N)-2, len(N)-1, 'spoke')); return N, E, [at(nb, i) for i in f['eng']]
def solve(f, load):
    """beam frame, feet clamped; load: node -> (Fx, Fy, Fz, Mx, My, Mz) in N; returns highest stress in MPa, highest share of the buckling load, sway of the engines in mm, feet"""
    N, E, en = net(f); P = np.array(N); nn = len(P); K_ = np.zeros((6*nn, 6*nn)); q = np.zeros(6*nn); Es, Gs = 2.1e11, 8.1e10; M = []
    for i, v in load.items(): q[6*i:6*i+6] += v
    for a, b, k in E:
        r_, t = f[k]; d = P[b]-P[a]; l = np.linalg.norm(d); x = d/l; h = np.array((0, 0, 1.)) if abs(x[2]) < .9 else np.array((1., 0, 0)); y = np.cross(h, x); y /= np.linalg.norm(y); Rm = np.array([x, y, np.cross(x, y)]); A = pi*(r_**2-(r_-t)**2); I = pi/4*(r_**4-(r_-t)**4); T = np.kron(np.eye(4), Rm); k_ = np.zeros((12, 12))
        k_[0, 0] = k_[6, 6] = Es*A/l; k_[0, 6] = k_[6, 0] = -Es*A/l; k_[3, 3] = k_[9, 9] = 2*Gs*I/l; k_[3, 9] = k_[9, 3] = -2*Gs*I/l; c = Es*I/l**3
        for u, w, s_ in ((1, 5, 1), (2, 4, -1)):
            ix = [u, w, u+6, w+6]; k_[np.ix_(ix, ix)] += c*np.array([[12, 6*l*s_, -12, 6*l*s_], [6*l*s_, 4*l*l, -6*l*s_, 2*l*l], [-12, -6*l*s_, 12, -6*l*s_], [6*l*s_, 2*l*l, -6*l*s_, 4*l*l]])
        ix = [6*a+j for j in range(6)]+[6*b+j for j in range(6)]; K_[np.ix_(ix, ix)] += T.T@k_@T; M.append((ix, T, k_, A, I, r_, l, k)); w = A*l*7850*G9*1.1*1.35/2; q[6*a+2] -= w; q[6*b+2] -= w; balls = 0
    mb = 4/3*pi*(f['ball'][0]**3-(f['ball'][0]-f['ball'][1])**3)*7850*G9*1.1*1.35; q[2::6] -= mb; n0 = 6*f['n']; u = np.zeros(6*nn); u[n0:] = np.linalg.solve(K_[n0:, n0:], q[n0:]); so = bu = 0.; top = {}
    for ix, T, k_, A, I, r_, l, k in M:
        g = k_@T@u[ix]; m = max(math.hypot(g[4], g[5]), math.hypot(g[10], g[11]))+A*7850*G9*1.1*1.35*l*l/12; s_ = (abs(g[0])/A+m*r_/I)/1e6; b_ = g[0]/(pi**2*Es*I/l**2); top[k] = max(top.get(k, 0), round(b_, 2)); bu = max(bu, b_); so = max(so, s_)
    fe = (K_@u-q)[:n0].reshape(-1, 6); return so, bu, max(np.linalg.norm(u[6*i:6*i+3]) for i in en)*1e3, fe, top
G9 = 9.81
def cases(f, me):
    N, E, en = net(f); F = Q.F*1.35; arm = .281+f['ball'][0]; o = {}; w = me*1e3*1.1*G9*1.35
    def load(on, swing=(0, 0)):
        L = {}
        for i in en: fx, fz = (F*math.sin(math.radians(s_)) if i in on else 0. for s_ in swing); fy = F if i in on else 0.; Fz = fz-w-(me*1e3*.5*1.35); L[i] = (fx+me*1e3*.5*1.35, fy, Fz, -arm*Fz, 0., arm*(fx+me*1e3*.5*1.35))
        return L
    o['all, straight'] = load(en); o['one out'] = load(en[1:]); o['all swung 6 degrees across'] = load(en, (6, 0)); o['all swung 6 degrees down'] = load(en, (0, -6)); o['one out, others swung down'] = load([i for i in en if N[i][2] < 11 and i != en[-1]] if len(en) > 2 else en[1:], (0, -6)); o['engines off'] = load([]); return o
def frame(nm):
    f = FR[nm]; N, E, en = net(f); rb, tb = f['ball']; L = []; from collections import defaultdict; S_ = defaultdict(list); G = 'steel S690QL'
    for a, b, k in E:
        A_, B_ = np.array(N[a]), np.array(N[b]); l = float(np.linalg.norm(B_-A_)); u = (B_-A_)/l; r_, t = f[k]; d = math.sqrt(rb**2-(r_-t)**2)+.0005; tr = gp_Trsf(); x = np.array((0, 0, 1.)) if abs(u[2]) < .9 else np.array((1., 0, 0)); x = np.cross(x, u); x /= np.linalg.norm(x); from OCP.gp import gp_Ax3; tr.SetTransformation(gp_Ax3(pt(tuple(A_)), gp_Dir(*u), gp_Dir(*x)), gp_Ax3()); S_[k, round(l, 4), r_, t, d].append(tr)
    for (k, l, r_, t, d), at in S_.items(): L.append(Part(f"Tube {dict(col='along', ring='ring', dia='diagonal', spoke='spoke')[k]} {r_*2e3:.0f} x {t*1e3:.1f}, {l-2*d:.2f} m", tube((0, 0, d), (0, 0, l-d), r_, t), G, at))
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere as Sp; sp = lambda r_: Sp(pt((0, 0, 0)), r_*K).Shape(); L.append(Part('Ball, hollow', cut(sp(rb), sp(rb-tb)), G, [move(p) for p in N[f['n']:]]))
    foot = cut(fuse(common(cut(sp(rb), sp(rb-tb)), box((-1, -1, -1), (1, .26, 1))), box((-.40, .26, -.40), (.40, .30, .40)))); L.append(Part('Foot, half ball on a plate 0.80 x 0.80', foot, G, [move(p) for p in N[:f['n']]]))
    ped = cut(cyl((0, -rb-.0995, 0), (0, -.1, 0), .10), sp(rb+.0003)); L.append(Part('Pedestal of an engine', ped, G, [move(N[i]) for i in en])); return L
if __name__ == '__main__':
    if 'frames' in sys.argv:
        for nm in FR:
            for k, q in cases(FR[nm], 1.71*1.25).items(): so, bu, sw, fe, top = solve(FR[nm], q); print(nm, k, round(so), round(bu, 2), round(sw), top)
        sys.exit()
    print('One engine'); L = engine(); m, c = schedule('engine', L); o = overlaps(L); [print('  hit', *q[:2], f'{q[2]*1e6:.1f} cm3') for q in o]; check('engine, no two parts in the same place', len(o), not o); check('weight of an engine without what is in it', f'{m:.2f} t, centre {c[1]:.2f} m behind the swing', m < 3)
    fix = ('Fixed plate with two arms', 'Swing, upper block', 'Swing, cross'); mv, fx = [p for p in L if p.name not in fix and 'Drive' not in p.name], compound([p.shape for p in L if p.name in fix[:2]]); g = []
    for ax in (X_, Z_):
        for a in (-6, 6): t = gp_Trsf(); t.SetRotation(gp_Ax1(pt((0, 0, 0)), gp_Dir(*ax)), math.radians(a)); g += [(gap(p.shape.Moved(TopLoc_Location(t)), fx), p.name) for p in mv if p.name.startswith(('Inlet', 'Injector, dome', 'Pump for hydrogen, casing', 'Pump for oxygen, casing'))]
    check('swing of 6 degrees both ways', f'{min(g)[0]*1e3:.0f} mm between {min(g)[1]} and the fixed plate', min(g)[0] > .01)
    pk, q1, q2 = Q.heat(); P = Q.pumps(); check('hydrogen carries the heat of the wall', f'{pk/1e6:.0f} MW/m2 at the throat, {q1+q2:.0f} MW in all, hydrogen {30+(q1+q2)*1e3/Q.MH/15:.0f} K after it', (q1+q2) < 60); check('pumps', f"hydrogen {P['Wh']/1e6:.1f} MW to {P['ph2']/1e6:.0f} MPa, rim {P['uh']:.0f} m/s; oxygen {P['Wo']/1e6:.1f} MW to {P['po2']/1e6:.1f} MPa, {P['uo']:.0f} m/s; turbines {P['PR']:.2f} in pressure", P['uh'] < 550 and P['PR'] < 1.6)
    ME = m*1.25
    for nm in FR:
        print('Frame,', nm); f = FR[nm]; FL = frame(nm); mf, cf = schedule(f'engine_frame_{nm}', FL); w = {}
        for k, q in cases(f, ME).items(): so, bu, sw, fe, top = solve(f, q); w[k] = (so, bu, sw); check(f'{nm}, {k}', f'{so:.0f} MPa, {bu*100:.0f} % of the buckling load, engines move {sw:.0f} mm; feet up to {np.abs(fe[:, 1]).max()/1e3:.0f} kN along, {np.hypot(fe[:, 0], fe[:, 2]).max()/1e3:.0f} across {top}', so < 627*.8 and bu < .5)
        oo = overlaps(FL); [print('  hit', *z[:2], f'{z[2]*1e6:.1f} cm3') for z in oo[:8]]; check(f'{nm}, no two parts in the same place', len(oo), not oo)
    print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP'): print(write('engine', L)); [print(write(f'engine_frame_{nm}', frame(nm))) for nm in FR]
    sys.exit(len(BAD))
