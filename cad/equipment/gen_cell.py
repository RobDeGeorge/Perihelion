"""Closed cell round one turbine generator in the reactor hall: steel walls with posts, roof of panels that can be lifted, light flaps that open when a hot duct breaks, over the whole roof a closed hood with a top of wire mesh that cools the gas (study of set M), two doors with sills, sleeves for the hot ducts, openings for sodium, relief panels. Asked by the drawings session: sodium may not stand in the open hall, argon has to stay in.
Same axes as the set (gas_loop.py). Own first design, first order figures. generators.py uses it."""
from kit import *
import gas_loop as GL
MAT.update({'steel S690QL': (7850., (.16, .30, .33)), 'wire mesh': (388., (.80, .80, .76)), 'plate, 40 % open': (4740., (.60, .62, .64)), 'fan coil': (380., (.70, .80, .72)), 'cable': (3500., (.85, .35, .10)), 'steel 304L': (7930., (.72, .74, .76)), 'relief flap': (350., (.93, .80, .30)), 'cell panel': (500., (.80, .82, .84)), 'steel S355': (7850., (.16, .30, .33))})  # two steel sheets with mineral wool, 75 kg/m2 at 0.15 m
A, B, T, H, SILL = (-3.75, -2.70), (10.55, 3.15), .15, 3.80, .10                            # inside corners, wall, inside height, sill
DOORS, DW, DH = ((-2.55, 'door 1'), (9.60, 'door 2')), 1.10, 2.10                            # in the wall away from the reactor
POST, PW, PITCH = .15, .0125, 1.00                                                         # posts 150 x 150 x 12.5, largest spacing
HB, BF, NB = .26, .13, 9; BP = (B[0]-A[0]+2*T-2*BF)/NB; BX_ = [A[0]-T+BF+i*BP for i in range(NB+1)]      # roof beams HEB 260
RELIEF, LEAF, HOOD, SPREAD, MESH = (0, 2, 4, 6, 8), 8, 1.90, 1.15, .085                                                    # bays of the roof with flaps, flaps in each, clear height of the hood, height of the plate that spreads the gas, thickness of the mesh (wire 0.5 mm, 5 % steel)
WALLO = [*[(x, GL.NAE[1], .24, .24, f'sodium, {k}') for k, (x, _) in GL.NAF.items()], (1.95, 2.95, .26, .26, 'argon out, DN400'), (5.60, 3.20, .25, .15, 'oil in and out, DN125'), (7.30, 3.20, .15, .15, '13.8 kV cables and neutral'), (8.40, 3.20, .25, .15, 'oil of the fan coils, DN65')]      # x, z, half width, half height
OPEN = [(x-DW/2-.02, x+DW/2+.02) for x, _ in DOORS]+[(x-w, x+w) for x, _, w, _, _ in WALLO]; HOLE = [(GL.XT-.40, GL.XT+.40), (GL.XR-.37, GL.XR+.37)]
def line(a, b, holes):
    """posts from a to b, one on each side of every opening, the others at most PITCH apart"""
    ed = sorted({round(v, 4) for v in [a, b-POST]+[v for p, q in holes for v in (p-POST, q)] if a <= v <= b-POST}); out = []
    ed = [v for i, v in enumerate(ed) if i == 0 or v-ed[i-1] >= POST]
    for p, q in zip(ed, ed[1:]):
        n = 1 if any(abs(p+POST-h[0]) < 1e-3 and abs(q-h[1]) < 1e-3 for h in holes) else max(1, math.ceil((q-p)/PITCH-1e-6)); out += [p+(q-p)*i/n for i in range(n)]
    return out+[ed[-1]]
def posts():
    X0, Y0, X1, Y1 = A[0]-T, A[1]-T, B[0]+T, B[1]+T; return [(x, Y0) for x in line(X0, X1, HOLE)]+[(x, Y1-POST) for x in line(X0, X1, OPEN)]+[(x, y) for x in (X0, X1-POST) for y in line(Y0, Y1, [])[1:-1]]
def build():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); X0, Y0, X1, Y1 = A[0]-T, A[1]-T, B[0]+T, B[1]+T; P = posts(); w = cut(box((X0, Y0, 0), (X1, Y1, H)), box((*A, -1), (*B, H+1)))
    w = cut(w, *[box((x-DW/2, B[1]-.1, SILL), (x+DW/2, Y1+.1, SILL+DH)) for x, _ in DOORS], *[box((x-r, Y0-.1, GL.ZT-r), (x+r, A[1]+.1, GL.ZT+r)) for x, r in ((GL.XT, .40), (GL.XR, .37))], *[box((x-w_, B[1]-.1, z-h_), (x+w_, Y1+.1, z+h_)) for x, z, w_, h_, _ in WALLO], *[box((x, y, -1), (x+POST, y+POST, H+1)) for x, y in P]); add('Cell, walls', w, 'cell panel')
    s = cut(box((0, 0, 0), (POST, POST, H)), box((PW, PW, -1), (POST-PW, POST-PW, H+1))); add('Cell, post 150 x 150 x 12.5', s, 'steel S690QL', [move((x, y, 0)) for x, y in P])
    for x, n in DOORS: add(f'Cell, {n}', box((x-DW/2+.005, Y1, SILL-.03), (x+DW/2+.03, Y1+.08, SILL+DH+.03)), 'cell panel')
    for x, r, ro, n in ((GL.XT, .40, .331, 'turbine'), (GL.XR, .37, .301, 'heat source')): add(f'Cell, sleeve with bellows, {n}', cut(box((x-r+.001, Y0, GL.ZT-r+.001), (x+r-.001, Y0+.03, GL.ZT+r-.001)), cyl((x, Y0-1, GL.ZT), (x, Y0+1, GL.ZT), ro)), 'steel S355')
    for k, x, ro in (('turbine', GL.XT, .33), ('source', GL.XR, .30)): e = GL.HOT[k][-1]; add(f'Second wall of the hot duct, {k}', GL.pipe([(x, Y0-.001, GL.ZT), *GL.HOT[k][:-1], (e[0], e[1]+.10, GL.ZT)], ro+.03, ro+.04, GL.RJ), 'steel S355')      # a leak runs back into the cell
    b = cut(box((-BF, Y0, H), (BF, Y1, H+HB)), box((-.005, -9, H+.0175), (-BF-1, 9, H+HB-.0175)), box((.005, -9, H+.0175), (BF+1, 9, H+HB-.0175))); add('Cell, roof beam HEB 260', b, 'steel S690QL', [move((x, 0, 0)) for x in BX_])
    add('Cell, roof panel, to lift off', box((.10, A[1]+.01, H+HB), (BP-.10, B[1]-.01, H+HB+.10)), 'cell panel', [move((BX_[i], 0, 0)) for i in range(NB) if i not in RELIEF])
    e = (B[1]-A[1])/LEAF; add('Cell, relief flap, hinged on one long side', box((.02, .005, H+HB), (BP-.02, e-.005, H+HB+.02)), 'relief flap', [move((BX_[i], A[1]+j*e, 0)) for i in RELIEF for j in range(LEAF)])
    zt, w = H+HB, BP-.01; C = lambda x, d, y0, y1, z0, z1, t=.012: cut(box((min(x, x+d*.09), y0, z0), (max(x, x+d*.09), y1, z1)), box((min(x+d*t, x+d), y0-1, z0+.016), (max(x+d*t, x+d), y1+1, z1-.016)))      # channel 280 x 90
    leg = lambda x, d, y: cut(box((min(x, x+d*.09), y, zt), (max(x, x+d*.09), y+.145, zt+HOOD)), box((min(x+d*.012, x+d), y+.012, zt-1), (max(x+d*.012, x+d*.078), y+.133, zt+HOOD+1)))
    g_ = lambda z: compound([box((.10+k*.1375-.0025, A[1]+.01, z), (.10+k*.1375+.0025, B[1]-.01, z+.04)) for k in range(int((w-.17)/.1375)+1)])      # flat bars 40 x 5 that hold the mesh
    fr = [fuse(C(x, d, Y0, Y1, zt+HOOD, zt+HOOD+.28), leg(x, d, Y0), leg(x, d, Y1-.145)) for x, d in ((.005, 1), (.005+w, -1))]; wl = [box((.005, y, zt+.02), (.005+w, y+.012, zt+HOOD+.28)) for y in (Y0-.012, Y1)]; at = [move((x, 0, 0)) for x in BX_[:-1]]
    add('Hood, one section, frame and side plates', fuse(*fr, *wl), 'steel S690QL', at); add('Hood, bars over and under the mesh', compound([g_(zt+HOOD+.02), g_(zt+HOOD+.062+MESH)]), 'steel S355', at); add('Hood, wire mesh', box((.098, A[1]+.01, zt+HOOD+.061), (w-.088, B[1]-.01, zt+HOOD+.061+MESH)), 'wire mesh', at)
    add('Hood, plate that spreads the gas', box((.098, A[1]+.01, zt+SPREAD), (w-.088, B[1]-.01, zt+SPREAD+.006)), 'plate, 40 % open', at); add('Hood, end plate 12 mm', box((0, Y0, zt+.02), (.012, Y1, zt+HOOD+.28)), 'steel S355', [move((BX_[0]-.012, 0, 0)), move((BX_[-1], 0, 0))])
    two = [move((x, 0, 0)) for x in COILS]; add('Fan coil', box((0, -2.65, 2.25), (1.45, -1.70, 3.30)), 'fan coil', two); add('Fan coil, bracket', compound([box((q, -2.70, 2.17), (q+.08, -1.72, 2.249)) for q in (.1, 1.27)]), 'steel S355', two)
    add('Fan coils, outlet box', cut(box((COILS[0], -2.65, 3.301), (COILS[1]+1.45, -1.70, 3.75)), box((COILS[0]+.003, -2.647, 3.29), (COILS[1]+1.447, -1.703, 3.747)), *[box((COILS[0]+.2+k*.55, -1.8, 3.42), (COILS[0]+.6+k*.55, -1.6, 3.64)) for k in range(5)]), 'steel 304L')
    for n, o in lines().items(): add(n, o, 'cable' if 'able' in n else 'steel 304L')
    return L
COILS = (7.45, 9.00)                                                                       # two, one runs; place from set M
def lines():
    """oil pipes and cables from the set to the openings in the wall, no insulation; in the way of a lift are those over the generator: they are taken off first"""
    z, y, P = 3.20, B[1]+T+.10, GL.pipe; run = lambda pts, r, t, R: P(pts, r-t, r, R); D125, D100, D80, D65 = (.0698, .004), (.057, .0036), (.0445, .0032), (.038, .0029)
    def net(main, *subs):                                                                   # pipes that join: outsides together, bores through
        out = [GL.sweep(p, d[0], R) for p, d, R in (main, *subs)]; far = lambda a, b: tuple(p+(p-q)/math.dist(a, b)*.01 for p, q in zip(a, b)); inn = [GL.sweep([far(p[0], p[1]) if i == 0 else p[0], *p[1:-1], far(p[-1], p[-2])], d[0]-d[1], R) for i, (p, d, R) in enumerate((main, *subs))]; return cut(fuse(*out), *inn)
    i, o = 5.47, 5.73
    return {'Oil to the set DN125': net(([(i, y, z), (i, 1.30, z), (7.35, 1.30, z), (7.35, 1.30, 2.25), (7.35, 1.05, 2.25)], D125, .19), ([(i, 1.62, z), (i, 1.62, .25), (i, .95, .25)], D80, .12)),
            'Oil from the set DN125': net(([(o, y, z), (o, 1.60, z), (7.85, 1.60, z), (7.85, 1.30, z), (7.85, 1.30, 2.25), (7.85, 1.05, 2.25)], D125, .11), ([(6.12, 1.60, z), (6.12, 1.60, .25), (6.12, .95, .25)], D80, .12)),
            'Oil to the fan coils DN65': net(([(8.28, y, z), (8.28, 2.50, z), (8.28, 2.50, 3.62), (8.28, -1.55, 3.62), (8.28, -1.55, 2.90), (9.30, -1.55, 2.90), (9.30, -1.70, 2.90)], D65, .07), ([(8.60, -1.55, 2.90), (8.60, -1.70, 2.90)], D65, .07)),
            'Oil from the fan coils DN65': net(([(8.52, y, z), (8.52, 2.70, z), (8.52, 2.70, 3.62), (8.52, -1.40, 3.62), (8.52, -1.40, 2.60), (9.60, -1.40, 2.60), (9.60, -1.70, 2.60)], D65, .07), ([(8.80, -1.40, 2.60), (8.80, -1.70, 2.60)], D65, .07)),
            'Cable ladder 200 x 80 with 3 x 1C 500 kcmil': fuse(box((8.72, -.04, 2.56), (8.92, .04, 3.23)), box((8.72, -.04, 3.15), (8.92, 2.0, 3.23)), box((7.20, 1.80, 3.15), (8.92, 2.0, 3.23)), box((7.20, 1.80, 3.15), (7.40, y, 3.23))),
            'Neutral cable': GL.sweep([(8.30, -1.10, 1.10), (8.30, -1.30, 1.10), (7.30, -1.30, 1.10), (7.30, -1.30, 3.33), (7.30, y, 3.33)], .014, .08)}
TOP = H+HB+HOOD+.292
def burst(ends=2, out=None):
    """a hot duct breaks right through and the gas comes out of both ends: pressure in the cell against time, kPa at the peak. The whole loop is taken as hot as the hot duct and all mixes at once, both on the safe side. Flaps start at 5 kPa, stop at 80 degrees so that they fall shut again and keep the argon in, and turn by their own weight of 7 kg/m2; behind them the plate and the mesh, as if the gas was not cooled in them."""
    Rg, g = 8.314/.040, 5/3; F = figures(); V, ml, m0 = F['vol'], F['mass'], F['mass']; T_, p = 330., 101325.; M = p*V/Rg/T_; x = v = t = pk = 0.; dt, b = 2e-5, (B[1]-A[1])/LEAF; op = False
    while t < (.6 if out is None else .4):
        f = ml/m0; q, Th = F['mdot']*ends*f**1.33, GL.T3*f**.667; dp = p-101325; op = op or dp > 5e3
        if op: v += 1.5*dp*math.cos(min(x, 1.5))/(7*b)*dt; x = min(x+v*dt, 1.40)
        a = 1/math.sqrt(1/max(F['area']*(1-math.cos(x)), 1e-6)**2+1/F['hood']**2); r = min(1, max(101325/p, (2/(g+1))**(g/(g-1)))); o = .62*a*p*math.sqrt(2*g/(g-1)/(Rg*T_)*max(0, r**(2/g)-r**((g+1)/g)))
        U = p*V/(g-1)+dt*g/(g-1)*Rg*(q*Th-o*T_); p = U*(g-1)/V; M += dt*(q-o); T_ = p*V/Rg/M; ml = max(ml-q*dt, 1e-3); t += dt; pk = max(pk, p-101325); out is None or out.append(p-101325)
    return pk/1e3
def hood_area():
    """opening with factor .62 that loses as much pressure as mesh and plate: wires crossed by the gas with a drag of 2.0 on 4 e/pi/d of front in each m, plate 40 % open, bars"""
    e, d, f = .049, .0005, .40; z = 2.0*4*e/math.pi/d*MESH/(1-e)**2+((.707*math.sqrt(1-f)+1-f)/f)**2+.6; return NB*(BP-.196)*(B[1]-A[1]-.02)/math.sqrt(z)/.62
def respond(ends=2):
    """post, roof beam and one panel as single masses on springs under the pressure against time, no damping: how much more they bend than under the peak at rest"""
    P = []; burst(ends, P); dt = 2e-5; pk = max(P); o = {}; b, h = POST, POST-2*PW
    for n, EI, m, L in (('post', 2.1e11*(b**4-h**4)/12, 75*PITCH+7850*(b*b-h*h), H), ('beam', 2.1e11*1.492e-4, 93+BP*60, B[1]-A[1]+T)):
        w = math.pi**2/L**2*math.sqrt(EI/m); x = v = mx = 0.
        for p in P: v += (p/pk-x)*w*w*dt; x += v*dt; mx = max(mx, x)
        o[n] = (w/2/math.pi, mx)
    return o
def figures():
    """gas of a loop and flow out of one end of a broken hot duct, areas"""
    R = 8.314/.040; S = math.pi*GL.BORE['from_source']**2; md = .727*GL.STATE['from_source'][0]*1e6*S/math.sqrt(R*GL.T3); k = 1e6/R
    mass = k*(2.0/1100*2.1*.56*1.2+2.06/950*3.02*.3+4/900*3.02*.3+2.04/700*6.5+2/480*4.5+4/660*.6+3.9/1500*1.3+3.95/1157*1.6); return dict(area=len(RELIEF)*(BP-2*BF)*(B[1]-A[1]), hood=hood_area(), mdot=md, mass=mass, vol=(B[0]-A[0])*(B[1]-A[1])*H)
def strength(p):
    """MPa at p kPa inside: posts (hinged at both ends), roof beams, frames of the hood; kN that pull each post up; the hood gets the part of the pressure that is lost behind the flaps"""
    b, h = POST*1e3, (POST-2*PW)*1e3; ps = posts(); rows = [sorted(x for x, y in ps if abs(y-Y) < 1e-6) for Y in (A[1]-T, B[1]+T-POST)]; w = max((z[i+1]-z[i-1])/2 for z in rows for i in range(1, len(z)-1)); F = figures(); ph = p*F['area']**2/(F['area']**2+F['hood']**2); s = B[1]-A[1]; W = (b**4-h**4)/6/b
    return dict(post=p*w*H*H/8*1e6/W, spacing=w, beam=p*BP*s*s/8*1e6/1.148e6, hood=ph*BP*(s+.15)**2/8*1e6/.896e6, leg=ph*BP*HOOD*HOOD/8*1e6/(2*.181e6), up=(B[0]-A[0])*s*(p*(1-len(RELIEF)/NB)+ph*len(RELIEF)/NB))
def seal(gap_, dp):
    """argon in m3/h through the seams round all flaps when the seal leaves a gap of so many m"""
    e, w = (B[1]-A[1])/LEAF, BP-.04; return .62*len(RELIEF)*LEAF*2*(e+w)*gap_*math.sqrt(2*dp/1.62)*3600
def walk(h=.10):
    """longest walk from any place in the cell to the nearer door, over a net of 0.1 m with 8 directions, at least 0.25 m from the machine"""
    import heapq; ob = [(-2.96, 1.90, -1.34, 1.34), (.98, 4.0, 1.3, 2.02), (1.8, 4.75, -.8, .8), (2.4, 9.78, -1.1, 1.1), (-2.55, 4.72, -1.90, -1.34), (5.38, 6.21, .9, 1.67), (GL.XT-.33, GL.XT+.33, -3, -.5), (GL.XR-.30, GL.XR+.30, -3, -1.)]
    ok = lambda x, y: A[0]+.25 <= x <= B[0]-.25 and A[1]+.25 <= y <= B[1]-.2 and not any(a-.25 < x < b+.25 and c-.25 < y < d+.25 for a, b, c, d in ob); D = {}; Q = []
    for x, _ in DOORS: k = (round(x/h), round((B[1]-.25)/h)); Q.append((.25, k)); D[k] = .25
    heapq.heapify(Q)
    while Q:
        d, (i, j) = heapq.heappop(Q)
        if d > D[i, j]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k = (i+a, j+b); e = d+h*math.hypot(a, b)
                if (a or b) and ok(k[0]*h, k[1]*h) and e < D.get(k, 1e9)-1e-9: D[k] = e; heapq.heappush(Q, (e, k))
    al = [(i, j) for i in range(-40, 110) for j in range(-30, 35) if ok(i*h, j*h)]; no = [(round(i*h, 1), round(j*h, 1)) for i, j in al if (i, j) not in D]; return max(D.values()), no
if __name__ == '__main__': p = [burst(e) for e in (1, 2)]; print(respond(), figures(), 'peak kPa, one end, both ends', p, strength(p[1])); L = build(); schedule('generator_cell', L)
