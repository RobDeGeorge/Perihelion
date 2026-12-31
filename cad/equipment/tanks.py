"""Tanks of the ship as solids: six for liquid hydrogen (V10, V11), three balls (V12) and nine drums (V13) for liquid oxygen, with legs, saddles and the rack OP1.
Places and outside sizes: halls.PROP, halls.OXY, source/build_oxy_room.py. Shells, legs, posts: S-133 (cad/struct_big.py). Vacuum space: set M. Pipe ends: cad/plumb_cryo.py.
usage: python tanks.py      writes step/tank_*.step, tanks_mass.csv, tanks_feet.csv, tanks_connections.csv, tanks_envelope.csv"""
from kit import *
import json
PR, OX = halls.PROP, halls.OXY; G9 = 9.81; ACC = .5; FILL = .95; LH, LO_ = 70.83, 1141.2      # sideways push m/s2; how full; kg/m3
WALL, GH, GO, SKIN = .040, .30, .25, .022                                                  # inner shell and vacuum space from S-133 and set M; outer jacket: own calculation below
E_ = 200e3; PV = .1013
# ---- outer jacket against the air of the hall. Stiffened cylinder, first order; the shell between two rings after von Mises, all of it as a shell with smeared rings
def bay(R, t, L): return .855*E_/(1-.09)**.75/((L/R)*(R/t)**2.5)                          # MPa at which the skin between two rings gives way
def whole(R, t, L, s, b, h):                                                               # rings b x h every s on the outside, free length L
    w = min(s, 1.56*math.sqrt(R*t)); A1, A2 = w*t, b*h; e = (h+t)/2; I = A1*A2/(A1+A2)*e*e+w*t**3/12+b*h**3/12; return 5.513/(L*R**1.5)*((E_*I/s)**3*E_*t)**.25
def sphere(R, t): return .2*1.21*E_*(t/R)**2                                              # smooth ball, with the usual knock-down of 0.2
MASS, FEET, CONN, ENV, BAD = [], [], [], [], []
def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or BAD.append(what)
def book(tag, name, parts, content, note=''):
    m, c = total(parts); by = {}; [by.__setitem__(p.mat, by.get(p.mat, 0)+p.m*len(p.at)) for p in parts]; MASS.append([tag, name, f'{m:.0f}', f'{content:.0f}', f'{m+content:.0f}', *(f'{q:.2f}' for q in c), '; '.join(f'{k} {v:.0f}' for k, v in by.items()), note]); return m
def feet(tag, pts, hang, content, size, note=''):
    """hang: t that stand on the feet without the liquid; equal share"""
    n = sum(w for *_, w in pts); [FEET.append([tag, i+1, f'{x:.3f}', f'{y:.3f}', f'{z:.3f}', size, f'{hang*G9*w/n:.0f}', f'{(hang+content)*G9*w/n:.0f}', f'{(hang+content)*ACC*w/n:.0f}', note]) for i, (x, y, z, w) in enumerate(pts)]
def conn(tag, what, p, d, dn, jacket, src): CONN.append([tag, what, *(f'{q:.3f}' for q in p), *(f'{q:.0f}' for q in d), dn, jacket, src])
# ================================================================== HYDROGEN
def capsule(x, y, r, h, t): return outline([(0., -t-h), ('E', r, -h, -t, False), (r, t), ('E', r, h, t, True)], (x, y, 0))
RS_, RB_, RH_ = .75, .030, .300                                                            # rings of the jacket: every 0.75 m, 30 x 300, between the walkways
def hydrogen(i, port=False):
    x, y, r, t = PR['tanks'][i]; F = PR['floor']; ri = r-.35; h = ri/2; tag = f'HT-32-{i+1+3*port}'; name = (('BIG JOAN', 'MIDDLE JOAN', 'LITTLE JOAN'), ('HENRY I', 'HENRY II', 'HENRY III'))[port][i]
    a, b, c, d = [capsule(x, y, ri+g, h+g, t) for g in (0, WALL, WALL+GH, WALL+GH+SKIN)]; ro = ri+WALL+GH+SKIN; hd = h+WALL+GH+SKIN; liq = vol(a)*FILL*LH/1e3; O = (x, y, 0)
    ringz = lambda r0, r1, z0, z1: revolve([(x+r0, y, z0), (x+r1, y, z0), (x+r1, y, z1), (x+r0, y, z1)], O, (0, 0, 1))
    zs = -t-hd; zt = t+hd; ob, ot = -t-r*.5-.7, t+r*.5+.5; bore, bor2 = cyl((x, y, ob), (x, y, -t), .494), cyl((x, y, t), (x, y, ot), .153); bj, tj = cyl((x, y, ob), (x, y, -t), .75), cyl((x, y, t), (x, y, ot), .40)
    inner = cut(b, a, bore, bor2); jack = cut(d, c, bj, tj); L = [Part('Inner shell', inner, 'aluminium 2219'), Part('Jacket, skin', jack, 'steel 304L')]
    rib = 2*200*15/700e3                                                                   # ribs of the heads, both ways, as a layer of the same weight
    band = cut(capsule(x, y, ro+1e-4+rib, hd+rib, t), d, box((x-20, y-20, -t), (x+20, y+20, t)), cyl((x, y, -60), (x, y, 60), 1.6)); L.append(Part('Jacket, ribs of the heads (as a layer)', band, 'steel 304L'))
    n = int((t-.375)//RS_); zz = [s*(.375+RS_*k) for k in range(n+1) for s in (-1, 1)]; zz = [z for z in zz if z > -t+.3]; L.append(Part('Jacket, ring', ringz(ro+1e-3, ro+RH_, zz[0]-RB_/2, zz[0]+RB_/2), 'steel 304L', [move((0, 0, z-zz[0])) for z in zz]))
    L.append(Part('Skirt that carries the inner tank', cut(common(ringz(ri+WALL, ri+2*WALL, -t-h, -t+.0), c), b), 'glass fibre G10'))
    fill = cut(c, b, bj, tj, ringz(ri+WALL, ri+2*WALL, -t-h, -t)); L.append(Part('Filling of the vacuum space', fill, 'glass spheres'))
    for nm, z0, z1, rp, wl, rj in (('Outlet neck', ob, -t, .494, .012, .75), ('Vent neck', t, ot, .153, .009, .40)): L.append(Part(nm, compound([cut(cyl((x, y, z0), (x, y, z1), rp+wl), cyl((x, y, z0), (x, y, z1), rp), a), cut(cyl((x, y, z0), (x, y, z1), rj), cyl((x, y, z0), (x, y, z1), rj-SKIN), c)]), 'steel 304L'))
    rl = r-.2; w0, w1 = rl-.25, rl+.25; dip = lambda q: hd*math.sqrt(max(0, 1-(q/ro)**2)); zg = -t-dip(w0-.02)-.35; hull = capsule(x, y, ro+rib+.002, hd+rib+.002, t); gird = [cut(ringz(w-.02, w+.02, zg, -t-.2), hull) for w in (w0, w1)]+[ringz(r-.9, r+.45, zg-.06, zg), ringz(ro+rib+.004, r+.45, -t-.2, -t-.16)]; L.append(Part('Girder ring', compound(gird), 'steel S690QL'))
    K_ = 2*round(r*.55); p = lambda k, z, q=rl: (x+q*math.cos(2*pi*(k+.5)/K_), y+q*math.sin(2*pi*(k+.5)/K_), z); a0 = pi/K_; tn = lambda k: rot(O, (0, 0, 1), 2*pi*k/K_); at0 = rot(O, (0, 0, 1), a0); q = (x+rl, y)
    leg = cut(box((q[0]-.25, y-.25, F+.06), (q[0]+.25, y+.25, zg-.06)), box((q[0]-.225, y-.225, F+.06), (q[0]+.225, y+.225, zg-.06))); base = box((q[0]-.6, y-.6, F), (q[0]+.6, y+.6, F+.06)); legs = [tn(k).Multiplied(at0) for k in range(K_)]
    L += [Part('Leg LG1', leg, 'steel S690QL', legs), Part('Base plate', base, 'steel S690QL', legs)]
    br = cut(tube(p(0, F+4.2), p(1, zg-.3), .14, .012), *[moved(box((q[0]-.251, y-.251, F), (q[0]+.251, y+.251, zg)), legs[k]) for k in (0, 1)]); L.append(Part('Brace', br, 'steel S690QL', [tn(k) for k in range(0, K_, 2)]))
    sg = -1 if port else 1
    if port: m = gp_Trsf(); m.SetMirror(gp_Ax2(pt((0, 0, 0)), gp_Dir(1, 0, 0))); L = [Part(q_.name, moved(q_.shape, m), q_.mat, [m.Multiplied(t_).Multiplied(m) for t_ in q_.at], q_.col) for q_ in L]
    full = 0. if (port and i == 2) else liq; dry = book(tag, name, L, full, 'stays empty, open to visitors; the door of the model is not cut' if port and i == 2 else ''); feet(tag, [(sg*p(k, F)[0], p(k, F)[1], F, 1) for k in range(K_)], dry, full, '1.2 x 1.2 plate, box 500 x 25', f'if filled {(dry+liq)*G9/K_:.0f} kN' if port and i == 2 else '')
    conn(tag, 'liquid outlet, fill and feed', (sg*x, y, ob), (0, 0, -1), 1000, 1.5, 'P: plumb_cryo'); conn(tag, 'vent and relief', (sg*x, y, ot), (0, 0, 1), 300, .8, 'P: jacket; DN assumed'); ENV.append([tag, f'{sg*x:.3f}', f'{y:.3f}', f'{r+.45:.3f}', f'{F:.2f}', f'{ot:.2f}', 'jacket without rings '+f'{ro:.3f}', 'outside radius from the model; widest at the girder ring, rings of the jacket '+f'{ro+RH_:.3f}'])
    return tag, L, dict(R=ro, t=t, liq=liq, x=x, y=y, dry=dry, port=port, solid=None)
# ================================================================== OXYGEN BALLS
def balls():
    F = OX['up'][0]; Y, Z, R0 = -288.6, F+12.5, 8.5; ri = R0-.3; out = []
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere; ball = lambda r: BRepPrimAPI_MakeSphere(gp_Ax2(pt((0, Y, Z)), gp_Dir(0, 0, 1)), r*K).Shape(); a, b, c, d = [ball(ri+g) for g in (0, WALL, WALL+GO, WALL+GO+SKIN)]; ro = ri+WALL+GO+SKIN; O = (0, Y, 0); liq = vol(a)*FILL*LO_/1e3
    ringz = lambda r0, r1, z0, z1: revolve([(r0, Y, z0), (r1, Y, z0), (r1, Y, z1), (r0, Y, z1)], O, (0, 0, 1)); ob, ot = F+4.2, F+20.9; ob = min(ob, Z-ro); ot = max(ot, Z+ro+.3)
    sk = ringz(ri-.25, ri-.20, Z-5, Z); ends = [('Outlet neck', ob-.3, Z-ri+.2, .1945, .007, .40), ('Vent neck', Z+ri-.2, ot, .108, .006, .30)]; holes = [cyl((0, Y, z0), (0, Y, z1), rj) for _, z0, z1, _, _, rj in ends]; bores = [cyl((0, Y, z0), (0, Y, z1), rp) for _, z0, z1, rp, _, _ in ends]
    L = [Part('Inner shell', cut(b, a, *bores), 'aluminium 2219'), Part('Jacket', cut(d, c, *holes), 'steel 304L'), Part('Skirt that carries the inner tank', cut(common(sk, c), b), 'glass fibre G10'), Part('Filling of the vacuum space', cut(c, b, sk, *holes), 'glass spheres')]
    for (nm, z0, z1, rp, wl, rj) in ends: L.append(Part(nm, compound([cut(cyl((0, Y, z0), (0, Y, z1), rp+wl), cyl((0, Y, z0), (0, Y, z1), rp), a), cut(cyl((0, Y, z0), (0, Y, z1), rj), cyl((0, Y, z0), (0, Y, z1), rj-SKIN), c)]), 'steel 304L'))
    n = 10; rl = R0+.12; s = .42; al = [2*pi*(k+.5)/n for k in range(n)]; turn = lambda k: rot(O, (0, 0, 1), al[k]); far = prism([(0, Y-1, Z-ro*1.1), (0, Y-1, Z+ro)]+[((ro+.003)/math.cos(pi/48)*math.cos(q), Y-1, Z+(ro+.003)/math.cos(pi/48)*math.sin(q)) for q in [pi/2-pi*k/24 for k in range(25)]][1:-1], (0, 2, 0)); clear = lambda q: cut(q, far)
    leg = lambda z0: clear(cut(box((rl-s, Y-s, z0), (rl+s, Y+s, Z+.6)), box((rl-s+.03, Y-s+.03, z0), (rl+s-.03, Y+s-.03, Z+.57)))); fw = 2; rest = [turn(k) for k in range(n) if k != fw]; B = .2
    L += [Part('Leg', leg(F+B+.1), 'steel S690QL', rest), Part('Foot plate', box((rl-.5, Y-.5, F+B), (rl+.5, Y+.5, F+B+.1)), 'steel S690QL', rest), Part('Block under a leg', box((rl-.15, Y-.15, F), (rl+.15, Y+.15, F+B)), 'glass fibre G10', rest)]
    L += [Part('Forward leg, over the crosshead', leg(F+2.6), 'steel S690QL', [turn(fw)]), Part('Crosshead', cut(box((rl-s, Y-.95, F+1.8), (rl+s, Y+.95, F+2.6)), box((rl-s+.03, Y-.92, F+1.83), (rl+s-.03, Y+.92, F+2.57))), 'steel S690QL', [turn(fw)])]
    pst = [cut(box((rl-.2, Y+e*.75-.2, F+B), (rl+.2, Y+e*.75+.2, F+1.8)), box((rl-.16, Y+e*.75-.16, F+B), (rl+.16, Y+e*.75+.16, F+1.8))) for e in (-1, 1)]; L += [Part('Short post beside the pipe', compound(pst), 'steel S690QL', [turn(fw)]), Part('Block under a short post', compound([box((rl-.15, Y+e*.75-.15, F), (rl+.15, Y+e*.75+.15, F+B)) for e in (-1, 1)]), 'glass fibre G10', [turn(fw)])]
    q = lambda k, z: (rl*math.cos(al[k % n]), Y+rl*math.sin(al[k % n]), z); full = [moved(box((rl-s-.001, Y-s-.001, F), (rl+s+.001, Y+s+.001, Z+.6)), turn(k)) for k in range(n)]; cross = moved(box((rl-s-.001, Y-.951, F), (rl+s+.001, Y+.951, F+2.61)), turn(fw)); br = []
    for k in range(n): lo, hi = F+.8, F+8.5; z0, z1 = (hi, lo) if k % 2 else (lo, hi); z0, z1 = (max(z0, F+3.) if k == fw else z0), (max(z1, F+3.) if (k+1) % n == fw else z1); br.append(cut(tube(q(k, z0), q(k+1, z1), .09, .012), full[k], full[(k+1) % n], cross))
    L.append(Part('Braces', compound(br), 'steel S690QL')); xs = (-26., 0., 26.); pts = [(*q(k, F)[:2], F, 1) for k in range(n) if k != fw]+[(e*.75, Y+rl, F, .5) for e in (-1, 1)]
    for i, x in enumerate(xs): tag = f'OT-21-{i+1}'; P_ = [Part(p.name, p.shape, p.mat, [move((x, 0, 0)).Multiplied(t) for t in p.at], p.col) for p in L]; dry = book(tag, f'Ball {(1, 8, 9)[i]}', P_, liq); feet(tag, [(x+a_, b_, c_, w) for a_, b_, c_, w in pts], dry, liq, 'block 0.3 x 0.3, G10'); conn(tag, 'liquid outlet and fill', (x, Y, ob-.3), (0, 0, -1), 400, .8, 'P: place, jacket; end moved to the jacket'); conn(tag, 'vent and relief', (x, Y, ot), (0, 0, 1), 200, .6, 'P: place, jacket; DN assumed'); ENV.append([tag, f'{x:.3f}', f'{Y:.3f}', f'{rl+.5:.3f}', f'{F:.2f}', f'{ot:.2f}', f'jacket {ro:.3f}', 'radius from the model'])
    return L, [(f'OT-21-{i+1}', move((x, 0, 0))) for i, x in enumerate(xs)], dict(R=ro, liq=liq, dry=dry, n=n)
# ================================================================== OXYGEN DRUMS
HS, HD = 4.6, 2.9                                                                          # half length of the round part, depth of the heads outside
def bisect(f, a, b):
    s = f(a) > 0
    for _ in range(60): m = (a+b)/2; a, b = (m, b) if (f(m) > 0) == s else (a, m)
    return a
RY = 4.0                                                                                   # posts OP1 and outer floor cradles this far from the middle of the drum: RACKY of cad/struct_big.py, S-133
HO_ = .27                                                                                  # opening for the outlet, jacket 0.45 m, in the forward cradle of a lower drum
def drums():
    F = OX['low'][0]; YC = -287.7; R0 = 6.4; prof = lambda s: R0*(1-.10*(s/7.5)**2); low = [(14.5*i, F+7.6) for i in range(-2, 3)]; up = [(14.5*(i+.5), F+18.6) for i in range(-2, 2)]
    lay = rot((0, 0, 0), (1, 0, 0), -pi/2)                                                # the axis z of the drawing goes to y: up (z) becomes -y first, so bow is +
    A0 = prof(HS); RC_ = 1.8*A0; RK = bisect(lambda k: RC_-math.sqrt((RC_-k)**2-(A0-k)**2)-HD, .5, 4.)      # dished heads: crown of 1.8 radii, knuckle so that the depth is HD
    def barrel(g):                                                                         # four cones and two dished heads, as such a shell is made; g: this much inside the outline
        a, k, c = A0-g, RK-g, RC_-g; z0 = HS+HD-RC_; th = math.atan2(A0-RK, HS-z0); J = (c*math.sin(th), z0+c*math.cos(th)); km = (pi/2-th)/2; K1 = (A0-RK+k*math.cos(km), HS+k*math.sin(km)); C1 = (c*math.sin(th/2), z0+c*math.cos(th/2)); n = lambda q: (q[0], -q[1])
        return moved(outline([(0., -(z0+c)), ('A', *n(C1), *n(J)), ('A', *n(K1), a, -HS), *[(prof(s)-g, s) for s in (-HS/2, 0., HS/2, HS)], ('A', *K1, *J), ('A', *C1, 0., z0+c)], (0, 0, 0)), lay)
    T_ = .3+.012; a, b, c, d = [barrel(g) for g in (T_-0.012, T_-.012-WALL, T_-.012-WALL-GO, T_-.012-WALL-GO-SKIN)]; liq = vol(a)*FILL*LO_/1e3
    yr = lambda s, r0, r1, w: revolve([(r0, s-w/2, 0), (r1, s-w/2, 0), (r1, s+w/2, 0), (r0, s+w/2, 0)], (0, 0, 0), (0, 1, 0)); rings = [cut(yr(s, 5.8, prof(s)+.132, .02), d) for s in (-3.45, -1.15, 1.15, 3.45)]
    sk = compound([box((-4.6, s-.4, -7), (4.6, s+.4, 0)) for s in (-3.0, 3.0)]); pads = cut(common(sk, c), b)
    pads = cut(pads, cyl((0, 3.1, -8), (0, 3.1, -5), .24))                                   # the outlet passes here in a lower drum
    e_ = HS+HD; man = [cyl((0, k*(e_-1.), 0), (0, k*(e_+1.), 0), .35) for k in (-1, 1)]; disc = lambda y0, y1, r1=.35: [cyl((0, k*y0, 0), (0, k*y1, 0), r1) for k in (-1, 1)]      # a manway of 0.70 m in each head; it also keeps the tip of the head out of the STEP file, where readers fail on it
    L = [Part('Inner shell', cut(b, a, *man), 'aluminium 2219'), Part('Jacket', cut(d, c, *man), 'steel 304L'), Part('Manway covers, inner', compound(disc(e_-T_+.012, e_-T_+.012+WALL)), 'aluminium 2219'), Part('Manway covers, outer', compound(disc(e_-.03, e_+.03)), 'steel 304L'), Part('Jacket, rings', compound(rings), 'steel 304L'), Part('Pads that carry the inner tank', pads, 'glass fibre G10'), Part('Filling of the vacuum space', cut(c, b, pads, *man), 'glass spheres')]
    def ports(yo):                                                                            # outlet at the bottom, vent at the top: hole and stub in the inner shell, hole with a rim in the jacket for the vacuum pipe round the line
        N = ((yo, -1, .1365, .45), (3.1, 1, .1095, .56)); z = lambda y, e, h: (0, y, e*h); o = []
        for p in L:
            q = p.shape
            for y, e, ro, jk in N:
                if p.name in ('Inner shell', 'Jacket', 'Filling of the vacuum space'): q = cut(q, cyl(z(y, e, 5.), z(y, e, 7.), ro if p.name == 'Inner shell' else jk/2+(.016 if p.name == 'Jacket' else 0.)))
            o.append(Part(p.name, q, p.mat, None, p.col))
        return o+[Part('Stubs of outlet and vent', compound([tube(z(y, e, 5.90), z(y, e, 6.10), ro, .006) for y, e, ro, _ in N]), 'aluminium 2219'), Part('Jacket, rims of the two holes', compound([tube(z(y, e, 6.20), z(y, e, 6.42), jk/2+.016, .014) for y, e, _, jk in N]), 'steel 304L')]
    import cold_vent as CV; cv, holes, CI = CV.build(prof, A0, RK, RC_, HS, HD, T_-.012-WALL, GO); v_ = CV.overlaps(CI); check('drum, cold vent', f"{len(CI['R'])} rings, {sum(CI['len']):.0f} m in 8 tubes of {min(CI['len']):.0f} to {max(CI['len']):.0f} m, shared with one another {v_*1e6:.2f} cm3", v_ < 1e-8 and sum(CI['len']) >= CV.TOTAL)
    n_, m_ = CV.closed(CI); check('drum, cold vent open from the nozzles into every tube', f'{m_} pieces looked through, {n_} shut', n_ == 0)
    q_ = compound([p.all() for p in cv[:3]]); s_ = cut(b, a, *man, cyl((0, 3.1, 5.), (0, 3.1, 7.), .1155)); g_ = gap(q_, s_); check('drum, cold vent on the inner shell, not in it', f'{g_*1e3:.1f} mm', 1e-6 < g_ < .002); s_ = cut(d, c, *man, *holes, cyl((0, 3.1, 5.), (0, 3.1, 7.), .296)); g_ = gap(q_, s_); check('drum, cold vent off the warm jacket', f'{g_*1e3:.0f} mm', g_ > .02)
    v_ = cyl((0, 3.1, 5.9), (0, 3.1, 6.4), .28); g_ = gap(q_, v_); check('drum, cold vent beside the vent pipe', f'{g_*1e3:.0f} mm', g_ > .01)
    L = [Part(p.name, cut(p.shape, *holes) if p.name in ('Jacket', 'Filling of the vacuum space') else p.shape, p.mat, None, p.col) for p in L]+cv
    body, body_up = ports(3.1), ports(2.1); wide = lambda s: prof(max(0., min(abs(s)-.4, HS)))+.03; round_ = lambda s, g: cyl((0, s-1, 0), (0, s+1, 0), wide(s)+g)      # a saddle has a plain round seat, 30 mm off the widest place of the drum over it
    def seat(s, half, w, zb, nx, hole=None):                                                          # saddle of plate with a bearing plate that follows the drum
        o = ((-half, s-w/2, zb), (half, s+w/2, -2.0 if half > 2 else zb+1.2)); top = box((-half, s-w/2, zb), (half, s+w/2, 0)); solid_ = box(*o); inn = box((-half+.04, s-w/2+.04, zb+.04), (half-.04, s+w/2-.04, 1)); ribs = [box((-half+2*half*k/nx-.02, s-w/2, zb), (-half+2*half*k/nx+.02, s+w/2, 1)) for k in range(1, nx) if not (hole and k == nx//2)]+([box((e*(HO_+.055)-.02, s-w/2, zb), (e*(HO_+.055)+.02, s+w/2, 1)) for e in (-1, 1)] if hole else [])
        shell = cut(solid_, inn); shell = fuse(shell, *[common(r, solid_) for r in ribs]); shell = fuse(cut(shell, cyl((0, s-1, hole), (0, s+1, hole), HO_)), common(tube((0, s-w/2, hole), (0, s+w/2, hole), HO_+.02, .02), solid_)) if hole else shell; wh = cut(shell, round_(s, .06)); cap = cut(common(solid_, round_(s, .06)), round_(s, 0)); return wh, cap
    S1 = [seat(s, 5.0, .8, -7.6+.2, 8, -6.7 if s > 0 else None) for s in (-RY, 0., RY)]; wh = [q[0] for q in S1]; cp = [q[1] for q in S1]; blocks = [box((x-.15, s-.15, -7.6), (x+.15, s+.15, -7.4)) for s in (-RY, 0., RY) for x in (-4.4, -2.2, 0, 2.2, 4.4)]
    cradle = [Part('Cradle', compound(wh), 'steel S690QL'), Part('Cradle, bearing plates', compound(cp), 'steel S690QL'), Part('Blocks under the cradles', compound(blocks), 'glass fibre G10')]
    zs = -(wide(RY)+.45); S2 = [seat(s, 1.9, .8, zs, 4) for s in (-RY, RY)]; H0 = -18.6; zp = H0+.3; post = [cut(box((-.4, s-.4, zp), (.4, s+.4, zs)), box((-.35, s-.35, zp), (.35, s+.35, zs))) for s in (-RY, RY)]; ft = [box((-.62, s-.85, H0+.2), (.62, s+.85, zp)) for s in (-RY, RY)]; bl = [box((e*.4-.15, s+g*.6-.15, H0), (e*.4+.15, s+g*.6+.15, H0+.2)) for s in (-RY, RY) for e in (-1, 1) for g in (-1, 1)]
    br = [cut(tube((e*.13, (.4-RY)*e, H0+.5), (e*.13, (RY-.4)*e, H0+10.6), .10, .012), *[box((-.401, s-.401, H0), (.401, s+.401, 0)) for s in (-RY, RY)]) for e in (-1, 1)]
    rack = [Part('Saddle of the rack', compound([q[0] for q in S2]), 'steel S690QL'), Part('Saddle of the rack, bearing plates', compound([q[1] for q in S2]), 'steel S690QL'), Part('Post OP1', compound(post), 'steel S690QL'), Part('Foot of OP1', compound(ft), 'steel S690QL'), Part('Blocks under OP1', compound(bl), 'glass fibre G10'), Part('Braces of the rack', compound(br), 'steel S690QL')]
    P = []
    for i, (x, z) in enumerate(low+up):
        tag = f'OT-32-{i+1}'; m = move((x, YC, z)); Q = body+cradle if i < 5 else body_up+rack; dry = book(tag, f'Drum {i+1}', [Part(p.name, p.shape, p.mat, [m], p.col) for p in Q], liq)
        if i < 5: feet(tag, [(x+u, YC+s, F, 1) for s in (-RY, 0., RY) for u in (-4.4, -2.2, 0, 2.2, 4.4)], dry, liq, 'block 0.3 x 0.3, G10', 'three cradles, equal share assumed')
        else: feet(tag, [(x+e*.4, YC+s+g*.6, F, 1) for s in (-RY, RY) for e in (-1, 1) for g in (-1, 1)], dry, liq, 'block 0.3 x 0.3, G10', 'post OP1; the foot also takes a moment, S-133')
        for what, w_, d_, dn, jk in (('liquid outlet and fill', 'outlet', -1, 250, .45), ('vent and relief', 'vent', 1, 200, .56)): conn(tag, what, next(q['pts'][0] for q in PIPES if q['tag'] == f'{tag} {w_}'), (0, 0, d_), dn, jk, 'P: first point of its route')
        for what, s in (('cold vent, inlet', CV.SIN), ('cold vent, outlet', CV.SOUT)): conn(tag, what, (x, YC+s, z+CV.ZTOP), (0, 0, 1), 25, 0, 'P: P_oxygen_drum_fittings')
        ENV.append([tag, f'{x:.3f}', f'{YC:.3f}', f'{R0+.132:.3f}', f'{F:.2f}', f'{z+R0+.132:.2f}', f'y {YC-HS-HD:.2f} to {YC+HS+HD:.2f}', 'envelope from the model, heads round'])
    return body, cradle, rack, low, up, YC, a, dict(liq=liq, R=R0, dry=dry, up=body_up)
PIPES = json.load(open(f'{HERE}/../routes/P.json'))
def table(name, head, rows):
    with open(f'{HERE}/{name}.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
if __name__ == '__main__':
    print('Jackets against 0.101 MPa, factor wanted 2.5')
    for r, t in ((14.5, 48.), (11.5, 48.), (6.5, 54.)):
        R = r*1e3; f1, f2 = bay(R, SKIN*1e3, RS_*1e3)/PV, whole(R, SKIN*1e3, t*1e3, RS_*1e3, RB_*1e3, RH_*1e3)/PV; f0 = bay(R, 10., 6000.)/PV; check(f'hydrogen jacket, radius {r}', f'skin {f1:.1f}, whole {f2:.1f}   (10 mm with a hoop every 6 m, what fits in the outline of the model: {f0:.2f})', min(f1, f2) > 2.5)
    f1, f2 = bay(6400., SKIN*1e3, 2300.)/PV, whole(6400., SKIN*1e3, 9200., 2300., 20., 120.)/PV; check('drum jacket', f'skin {f1:.1f}, whole {f2:.1f}', min(f1, f2) > 2.5); check('ball jacket', f'{sphere(8512., SKIN*1e3)/PV:.1f}', sphere(8512., SKIN*1e3)/PV > 2.5)
    HT = [hydrogen(i, p) for p in (False, True) for i in range(3)]; B, BP, bi = balls(); body, cradle, rack, low, up, YC, inner, di = drums()
    print('Liquid at 95 %, t'); P_ = {r['tag']: r for r in csv.DictReader(open(f'{HERE}/../schedules/P_cryo_tanks.csv'))}
    for tag, liq in [(t, i['liq']) for t, _, i in HT]+[('OT-21-1', bi['liq']), ('OT-32-1', di['liq'])]: print(f"   {tag}: {liq:,.0f}, schedule P {float(P_[tag]['t at 95 %']):,.0f} ({100*(liq/float(P_[tag]['t at 95 %'])-1):+.1f} %)")
    for nm, dz in (('lower drums, outlet 5.0 m under the middle', -5.), ('upper drums, 5.6 m', -5.6)): v = vol(common(inner, box((-9, -9, -9), (9, 9, dz)))); print(f'   {nm}: {v*LO_/1e3:.0f} t stay in each below it')
    outer_ = lambda b: [p for p in b if p.name.startswith(('Jacket', 'Manway covers, outer'))]; skin = outer_(body); skin_up = outer_(di['up']); assert len(skin) == 4
    print('Clearances'); d1 = compound([moved(p.all(), move((*[low[2][0]], YC, low[2][1]))) for p in skin]); d2 = compound([moved(p.all(), move((up[2][0], YC, up[2][1]))) for p in skin]); check('upper drum over the lower ones', f'{gap(d1, d2):.2f} m', gap(d1, d2) > .1)
    lowc = compound([moved(p.all(), move((x, YC, z))) for x, z in low[2:4] for p in skin+cradle]); rk = compound([moved(p.all(), move((up[2][0], YC, up[2][1]))) for p in rack]); check('rack between the lower drums and cradles', f'{gap(lowc, rk):.2f} m', gap(lowc, rk) > .1)
    for t, L, i in HT[:3]: s = compound([p.all() for p in L if p.name in ('Leg LG1', 'Base plate', 'Girder ring', 'Jacket, ring')]); i['solid'] = s
    ev = [cyl((i['x'], i['y'], -36.), (i['x'], i['y'], 36.), PR['tanks'][k][2]+.45) for k, (*_, i) in enumerate(HT[:3])]      # widest place of each tank: the girder ring
    g = min(gap(ev[a], ev[b]) for a, b in ((0, 1), (1, 2))); check('hydrogen tanks clear of each other', f'{g:.2f} m', g > .3); o_ = PR['outer']; g = min(gap(q, prism([(*o_[k], -36.), (*o_[(k+1) % len(o_)], -36.), (*o_[(k+1) % len(o_)], 36.), (*o_[k], 36.)], (1e-4, 1e-4, 0))) for q in ev for k in range(len(o_))); check('hydrogen tanks clear of the walls of the hall', f'{g:.2f} m', g > .8)
    l0, l1, m0, m1, sa, sb = PR['stair']; st_ = box((PR['x0'], sa-1.6, -36), (m1+.2, sb+1.6, 36)); g = min(gap(q, st_) for q in ev); check('and of the stair tower', f'{g:.2f} m', g > .3)
    # ---- routes of all sets against the steel of the tanks
    steel = [(t, i['solid'], (i['x']-i['R']-1, i['y']-i['R']-1, -36, i['x']+i['R']+1, i['y']+i['R']+1, 36)) for t, _, i in HT[:3]]; bs = [p for p in B if p.name.startswith(('Jacket', 'Leg', 'Forward', 'Cross', 'Short', 'Braces', 'Foot'))]
    steel += [(n, compound([moved(p.all(), t) for p in bs]), (t.TranslationPart().X()/K-9.7, -298.3, 8, t.TranslationPart().X()/K+9.7, -279, 30)) for n, t in BP]+[(f'OT-32-{i+1}', compound([moved(p.all(), move((x, YC, z))) for p in (skin+cradle if i < 5 else skin_up+rack)]), (x-6.6, YC-7.6, -36, x+6.6, YC+7.6, z+6.6)) for i, (x, z) in enumerate(low+up)]
    hits = {}; near = 0
    for s in 'PMEFT':
        for r in json.load(open(f'{HERE}/../routes/{s}.json')):
            D = r.get('d') or max(r['w'], r['h'])
            for a, b in zip(r['pts'], r['pts'][1:]):
                if math.dist(a, b) < .02: continue
                for n, S, q in steel:
                    if r['tag'].startswith(n+' ') and ('outlet' in r['tag'] or r['tag'].endswith('vent')) and s == 'P' and n[:5] != 'OT-32' and not ('OT-21' in n and 'outlet' in r['tag'] and a[2] == b[2]): continue      # joins the tank on purpose
                    if any(max(a[k], b[k])+D/2 < q[k] or min(a[k], b[k])-D/2 > q[k+3] for k in range(3)): continue
                    near += 1; pipe_ = cyl(a, b, D/2) if 'd' in r else None
                    if pipe_ is None: pipe_ = cyl(a, b, min(r['w'], r['h'])/2)
                    v = vol(common(pipe_, S))
                    if v > 1e-4: k = (n, s, r['tag'], r['sys']); hits[k] = hits.get(k, 0)+v
    print(f'   {near} pieces of routes near a tank; {len(hits)} runs cut its steel'); [print('     ', *k, f'{v:.3f} m3') for k, v in sorted(hits.items(), key=lambda q: -q[1])[:40]]
    table('tanks_routes', ['tank', 'set', 'run', 'system', 'm3 shared'], [[*k, f'{v:.4f}'] for k, v in sorted(hits.items())])
    table('tanks_mass', ['tag', 'name', 't empty', 't liquid', 't full', 'cog x', 'cog y', 'cog z (empty)', 'by material, t', 'note'], MASS); table('tanks_feet', ['tag', 'foot', 'x', 'y', 'z', 'foot size m', 'kN empty, 1 g', 'kN full, 1 g', 'kN sideways at 0.5 m/s2, full', 'note'], FEET); table('tanks_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN', 'jacket m', 'source'], CONN); table('tanks_envelope', ['tag', 'x', 'y', 'radius', 'bottom', 'top', 'body', 'source'], ENV)
    [print('  ', *r[:5]) for r in MASS]
    jobs = [(f'tank_{t}', L, None) for t, L, _ in HT]+[('tank_OT-21', B, BP), ('tank_OT-32_lower', body+cradle, [(f'OT-32-{i+1}', move((x, YC, z))) for i, (x, z) in enumerate(low)]), ('tank_OT-32_upper', di['up']+rack, [(f'OT-32-{i+6}', move((x, YC, z))) for i, (x, z) in enumerate(up)])]
    import multiprocessing as mp; ctx = mp.get_context('fork'); run = []; ONLY = os.environ.get('NOSTEP')
    for k in range(0 if ONLY else 4): p = ctx.Process(target=lambda k=k: [print(write(*q), flush=True) for q in jobs[k::4]]); p.start(); run.append(p)
    for p in run: p.join(); p.exitcode and BAD.append('a STEP file')
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
