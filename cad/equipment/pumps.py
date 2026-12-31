"""Fire pumps FP-12, FP-03, FP-22 and the feed pumps for hydrogen (LP-32) and oxygen (OP-32) as solids.
Duty, places, outlines: sets F and P (places_pumps.json, run places_pumps.py first). The inside is an own first design from pump similarity.
usage: python pumps.py   (NOSTEP=1: check only)
Fire pump: x from the suction flange to the motor, discharge upwards, control side +y, z = 0 on the floor.
Hydrogen pump: x towards the suction pipe, turbine at -x, discharge pipe under the shaft. Oxygen pump: upright, in line, x towards the suction, electric motor on top."""
from generators import *
from ship import *
D = json.load(open(f'{HERE}/places_pumps.json')); G = 9.81; P0 = 101.3; ETA_M = .95
MAT.update({'motor, mean': (3900., (.25, .45, .30)), 'pump casing, cast steel, with water': (6300., (.80, .20, .15)), 'pump casing with liquid hydrogen, mean': (5200., (.55, .70, .85)), 'pump casing with liquid oxygen, mean': (6200., (.90, .75, .45)), 'gear, mean': (6000., (.45, .47, .50)), 'gas turbine, mean': (5500., (.70, .35, .30)), 'liquid oxygen': (1141., (.55, .75, .95)), 'bronze for oxygen': (8800., (.80, .55, .25)), 'electronics': (750., (.80, .82, .80)), 'steel, shell': (7850., (.35, .50, .60))})
SHORT = {'FP-03-2': 'the panels FC-03-1, -2 and the pump JP-03-1 of set F must move 0.5 m to starboard'}   # reported to set F

def duty(Q, gH, rpm, psi):
    """m3/s, J/kg -> specific speed, impeller m, tip m/s"""
    w = rpm*pi/30; u = math.sqrt(gH/psi); return dict(ws=w*math.sqrt(Q)/gH**.75, D=2*u/w, u=u, w=w)
def npsh(Q, w, nss): return (w*math.sqrt(Q)/nss)**(4/3)                                  # J/kg that the pump needs over the vapour pressure
FL = {150: (.1683, .285), 200: (.2191, .340), 250: (.273, .405), 300: (.3239, .460)}      # pipe, flange PN 16
def fire(p, tag):
    Q, gH = p['Q']/60000, p['p']*100.; S = duty(Q, gH, 1775, .48); s, d = (300, 200) if p['room'][0] == 'g' else (250, 200); Do = S['D']; ro = Do/2+.075; P_ = []; add = lambda n, sh, m, **k: P_.append(Part(n, sh, m, **k)); L = .5*abs(p['Lo']); za = .30+ro; xs = -1.12
    xv = xs+.36; add('Volute', cyl((xv, 0, za), (xv+.26, 0, za), ro), 'pump casing, cast steel, with water'); add('Suction nozzle', cut(tube((xs+.028, 0, za), (xv, 0, za), FL[s][0]/2, .012)), 'steel, cast'); fl = lambda a, b, k: cut(cyl(a, b, FL[k][1]/2), cyl([2*u-v for u, v in zip(a, b)], [2*v-u for u, v in zip(a, b)], FL[k][0]/2-.011)); add('Suction flange', fl((xs, 0, za), (xs+.028, 0, za), s), 'steel, cast')
    zt = za+ro+.26; k = FL[d][0]*.95; add('Discharge neck', cut(box((xv+.13-k/2, -k/2, za), (xv+.13+k/2, k/2, zt-.028)), cyl((xv-1, 0, za), (xv+2, 0, za), ro+.0005), cyl((xv+.13, 0, za), (xv+.13, 0, 3), FL[d][0]/2-.03)), 'steel, cast'); add('Discharge flange', fl((xv+.13, 0, zt-.028), (xv+.13, 0, zt), d), 'steel, cast')
    x = xv+.26; add('Bearing bracket', cyl((x, 0, za), (x+.42, 0, za), .13), 'steel, cast'); add('Shaft', cyl((x+.42, 0, za), (x+.68, 0, za), .032), 'steel S355'); add('Coupling guard', tube((x+.425, 0, za), (x+.675, 0, za), .14, .004), 'steel S355'); x += .68; m_kw = p['kw']; lm, rm = (1.10, .33) if m_kw > 120 else (1.02, .31) if m_kw > 90 else (.86, .275); add(f'Motor {m_kw:.0f} kW, 1,775 rpm', cyl((x, 0, za), (x+lm, 0, za), rm), 'motor, mean'); xe = x+lm; add('Terminal box', cut(box((x+.25, rm*.6, za-.02), (x+.60, .53, za+.30)), cyl((x-1, 0, za), (x+3, 0, za), rm+.0005)), 'steel S355')
    xb = xv-.08; add('Base frame, side', cut(box((xb, .30, .03), (xe, .42, .20)), box((xb-1, .29, .042), (xe+1, .408, .188))), 'steel S355', at=[gp_Trsf(), rot(((xb+xe)/2, 0, 0), (0, 0, 1), pi)]); add('Base frame, cross piece', box((-.05, -.2995, .03), (.05, .2995, .20)), 'steel S355', at=[move((q, 0, 0)) for q in (xb+.05, x-.30, xe-.05)]); add('Base frame, plate', box((xb, -.42, .20), (xe, .42, .22)), 'steel S355')
    for nm, a, b, r, w in (('Pump foot', xv+.05, xv+.21, ro, .27), ('Bracket foot', xv+.40, xv+.45, .13, .10), ('Motor foot', x+.10, x+lm-.10, rm, .27)): add(nm, cut(box((a, -w, .22), (b, w, za)), cyl((-9, 0, za), (9, 0, za), r+.0005), box((a-1, -w+.018, 0), (b+1, w-.018, za+1)) if b-a > .3 else box((9, 9, 9), (9.1, 9.1, 9.1))), 'steel S355')
    FP = [(q, y) for q in (xb+.15, (xb+xe)/2, xe-.15) for y in (-.36, .36)]; add('Foot, rubber and steel', box((-.09, -.055, 0), (.09, .055, .03)), 'steel S355', at=[move((*f, 0)) for f in FP])
    C = [('Suction', (xs, 0, za), (-1, 0, 0), s), ('Discharge', (xv+.13, 0, zt), (0, 0, 1), d), ('Power 480 V', (x+.42, .53, za+.14), (0, 1, 0), '')]; S.update(Q=Q, za=za, need=[npsh(Q*f, S['w'], 3.0)/G for f in (1, 1.5)], shaft=Q*gH/.72, ends=(xs, xe), kpa=p['kw']); return P_, FP, C, S
def hydrogen(k=1.):
    f = D['feed']['H2']; Q, gH = f['m']/f['rho'], f['head']*1e3/f['rho']; S = duty(Q, gH, 1800, .50); P_ = []; add = lambda n, sh, m, **q: P_.append(Part(n, sh, m, **q)); za = 1.5; Do = S['D']; rj = .42; ri = .295; X = lambda a, b, r, z=za: cyl((a, 0, z), (b, 0, z), r); T = lambda a, b, r, t, z=za: tube((a, 0, z), (b, 0, z), r, t)
    xv0, xv1, rv = .62, 1.18, Do/2+.24; add('Volute with impeller, inducer', X(xv0, xv1, rv), 'pump casing with liquid hydrogen, mean'); add('Suction pipe, inner', T(xv1, 2.20, .500, .006), 'steel 304L'); add('Suction pipe, vacuum jacket', T(xv1, 2.20, .58, .006), 'steel 304L'); add('Suction, end ring', cut(X(2.20, 2.24, .62), X(2, 3, .494)), 'steel 304L')
    zd = .45; rd = .295; add('Discharge box', cut(box((.68, -.30, zd-.30), (1.12, .30, za)), X(-9, 9, rv+.0005), box((.60, -.285, zd-.285), (1.105, .285, za))), 'steel 304L'); add('Discharge pipe, inner', T(-1.88, .68, rd, .005, zd), 'steel 304L'); add('Discharge pipe, vacuum jacket', T(-1.88, .60, .345, .005, zd), 'steel 304L')
    add('Distance piece, glass fibre, with helium seal', T(.22, xv0, .28, .035), 'glass fibre G10'); add('Shaft', X(.02, xv0, .055), 'steel S690QL'); add('Gear 24,000 to 1,800 rpm', cut(box((-.62, -.42, .98), (.02, .42, 2.02))), 'gear, mean'); add('Gas turbine, 734 kW', X(-1.20, -.62, .27), 'gas turbine, mean'); rg, rb = .057, .11
    add('Drive gas in, box', cut(box((-1.02, -.09, za), (-.84, .09, za+.42)), X(-9, 9, .2705)), 'steel, cast'); add('Drive gas in', tube((-.93, 0, za+.42), (-.93, 0, 2.60), .0445, .0055), 'steel, shell'); add('Gas out', T(-1.72, -1.20, rb, .006), 'steel, shell')
    y = .84; add('Frame, side beam', cut(box((-1.80, y-.10, .04), (1.95, y+.10, .28)), box((-9, y-.10+.012, .052), (9, y+.11, .268))), 'steel S355', at=[gp_Trsf(), rot((.075, 0, 0), (0, 0, 1), pi)]); FP = [(a, s*y) for a in (-1.65, -.45, .85, 1.80) for s in (-1, 1)]; add('Foot, glass fibre and steel', box((-.10, -.08, 0), (.10, .08, .04)), 'glass fibre G10', at=[move((*q, 0)) for q in FP])
    add('Frame, post', box((-.05, -.05, .2805), (.05, .05, .90)), 'steel S355', at=[move((a, s*y, 0)) for a in (-.55, -.05, .85) for s in (-1, 1)]); add('Frame, cross beam', box((-.06, -.89, .90), (.06, .89, .98)), 'steel S355', at=[move((a, 0, 0)) for a in (-.55, -.05)]); add('Volute, side bracket', cut(box((.79, .55, .90), (.91, .89, .98)), X(-9, 9, rv+.0005)), 'steel S355', at=[gp_Trsf(), rot((.85, 0, 0), (0, 0, 1), pi)])
    for s in (-1, 1): sb = cut(box((.79, min(s*.35, s*.60), .94), (.91, max(s*.35, s*.60), 1.3)), X(-9, 9, rv+.0005), box((.78, min(s*.55, s*.9), .8), (.92, max(s*.55, s*.9), .9805))); vol(sb) > 1e-5 and add('Volute, side block '+('port' if s < 0 else 'starboard'), sb, 'steel S355')
    add('Chill-down and bearing pump, 4 kW', cyl((-1.45, .45, .98), (-.90, .45, .98), .12), 'motor, mean'); add('Chill-down pump, bracket', box((-1.40, .33, .28), (-.95, .94, .30)), 'steel S355'); add('Chill-down pump, foot', cut(box((-1.30, .38, .30), (-1.05, .52, .98)), cyl((-9, .45, .98), (9, .45, .98), .1205)), 'steel S355')
    S.update(Q=Q, need=[npsh(Q, S['w'], n)/G for n in (4., 8.)], v=Q/(pi*.494**2), vd=Q/(pi*.290**2)); C = [('Liquid hydrogen in', (2.24, 0, za), (1, 0, 0), 1000), ('Liquid hydrogen out, into the riser', (-1.88, 0, zd), (-1, 0, 0), 600), ('Drive gas in, hydrogen 4,000 kPa 300 K', (-.93, 0, 2.60), (0, 0, 1), f['dn']), (f'Gas out, {f["back"]:.0f} kPa {f["T2"]:.0f} K', (-1.72, 0, za), (-1, 0, 0), 200)]; return P_, FP, C, S
def small(k=.7):
    """pump of the smallest tank: the same machine at 0.7 of the size, as the ship model has it; same tip speed, so 0.49 of the flow and power"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform; L, FP, C, S = hydrogen(); t = gp_Trsf(); t.SetScale(pt((0, 0, 0)), k); P_ = [Part(p.name.replace('734', '360').replace('24,000 to 1,800', '34,000 to 2,570'), BRepBuilderAPI_Transform(p.all(), t, True).Shape(), p.mat) for p in L]; z = lambda v: tuple(k*c for c in v)
    return P_, [z(f) for f in FP], [(n, z(p), d, round(dn*k/50)*50 if dn > 100 else dn) for n, p, d, dn in C], dict(S, Q=S['Q']*k*k, D=S['D']*k)
def oxygen():
    """electric motor instead of the gas turbine (Captain); duty of set P: 872 kg/s, 1,330 kPa, one stage at 1,790 rpm. A solid wall parts pump and motor; the double seal with gas between sits on a warm length of shaft"""
    m, rho, dp, kW = 872., 1141.2, 1330e3, 1452.; Q, gH = m/rho, dp/rho; S = duty(Q, gH, 1790, .44); P_ = []; add = lambda n, sh, mt, **q: P_.append(Part(n, sh, mt, **q)); zs, zv, rc = .80, 1.52, .42; rv = S['D']/2+.20; Z = lambda a, b, r: cyl((0, 0, a), (0, 0, b), r); T = lambda a, b, r, t: tube((0, 0, a), (0, 0, b), r, t); no = 'steel 304L'; rs = .05
    add('Volute with impeller', Z(zv-.24, zv+.24, rv), 'pump casing with liquid oxygen, mean')
    for nm, s, e, zs, rv in (('Suction', 1, 1.21, .80, rc), ('Discharge', -1, .86, zv, rv)):
        a = rv-.12; n = lambda x0, x1, r, t: tube((min(s*x0, s*x1), 0, zs), (max(s*x0, s*x1), 0, zs), r, t); add(nm+' box', cut(box((min(s*a, s*(rv+.06)), -.238, zs-.238), (max(s*a, s*(rv+.06)), .238, zs+.238)), Z(0, 3, rv+.0005), n(0, 2, .2226, .2225)), no); add(nm+' pipe, inner', n(rv+.06, e, .2286, .006), no); add(nm+' pipe, vacuum jacket', n(rv+.06, e, .32, .005), no)
    # inducer: a screw on the same shaft, below the impeller; it drinks from a chamber of its own
    zs, rv = .80, S['D']/2+.20; zi, hi, phi, bt = 1.09, .17, .12, math.radians(10.); Di = (Q/(phi*S['w']/2*pi/4*(1-.31**2)))**(1/3); lead = pi*Di*math.tan(bt); wrap = 2*pi*hi/lead; rt = Di/2+.004; rh = .31*Di/2
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
    def blade(a0):
        m_ = BRepOffsetAPI_ThruSections(True, False); k_ = max(8, int(wrap/.2))
        for i_ in range(k_+1):
            a_, z_ = a0+wrap*i_/k_, zi+hi*i_/k_; w_ = BRepBuilderAPI_MakePolygon(); [w_.Add(pt((q_*math.cos(a_), q_*math.sin(a_), z_+h_))) for q_, h_ in ((rh-.012, -.004), (Di/2, -.002), (Di/2, .002), (rh-.012, .004))]; w_.Close(); m_.AddWire(w_.Wire())
        m_.Build(); return m_.Shape()
    hub = revolve([(0, 0, zi-.09), (rh*.6, 0, zi-.06), (rh, 0, zi-.01), (rh, 0, zv-.2405), (0, 0, zv-.2405)], (0, 0, 0), (0, 0, 1)); add('Inducer, three blades, on the shaft under the impeller', fuse(hub, *[blade(2*pi*k/3) for k in range(3)]), 'bronze for oxygen')
    add('Suction chamber', cut(Z(.52, 1.10, rc), Z(.54, 1.08, rc-.02), Z(1., 2, rt), cyl((0, 0, zs), (1, 0, zs), .2226)), no); add('Throat round the inducer', T(1.1005, zv-.2405, rt+.012, .012), no); add('Ring between chamber and volute', T(1.1005, zv-.2405, .40, .02), no); add('Liquid oxygen in the chamber', cut(Z(.5405, 1.0795, rc-.0205), Z(zi-.10, 2, rt)), 'liquid oxygen')
    ui = S['w']*Di/2; check('OP-32: inducer', f"{Di*1e3:.0f} mm, tip {ui:.0f} m/s, blades 10 degrees at the tip, wrap {math.degrees(wrap):.0f} degrees; needs {npsh(Q, S['w'], 8.)*rho/1e3:.0f} kPa over the vapour pressure, there are 91 at the end of a tank", npsh(Q, S['w'], 8.)*rho/1e3 < 84)
    z1, zw, zm = zv+.24, 2.58, 3.18; add('Shaft, long enough to be warm at the seal', Z(z1, zw+.22, rs), 'steel S690QL')
    port = [cyl((0, 0, zw-.10), (0, 1, zw-.10), .0135), cyl((0, 0, zw-.24), (0, -1, zw-.24), .0170)]; add('Stool, thin and long against the cold', cut(T(z1, zw, .30, .010), *port), no); add('Wall between pump and motor, 40 thick, no opening but the shaft', cut(Z(zw, zw+.04, .56), Z(0, 5, rs+.002)), no, col=(.75, .30, .22))
    add('Double seal with gas between', cut(Z(zw-.34, zw-.0005, .15), Z(0, 5, rs+.0005), *port), no, col=(.85, .65, .20)); add('Seal gas in, DN20', tube((0, .1505, zw-.10), (0, .60, zw-.10), .01335, .0028), no); add('Drain of the seal to the open, DN25, with oxygen and flow sensor', tube((0, -.60, zw-.24), (0, -.1505, zw-.24), .0168, .0028), no)
    win = [moved(box((.2, -.17, zw+.12), (.7, .17, zm-.10)), rot((0, 0, 0), (0, 0, 1), k*pi/2)) for k in range(4)]; add('Lantern of the motor', cut(fuse(T(zw+.0405, zm-.0005, .36, .014), cut(Z(zm-.0405, zm-.0005, .56), Z(0, 5, .30))), *win), 'steel S355'); add('Coupling, all metal, no oil or grease', cut(Z(zw+.10, zm-.05, .15), Z(0, zw+.2205, rs+.0005)), 'steel S690QL')
    add('Motor 1,700 kW, 1,790 rpm, stands on its flange', Z(zm, zm+1.85, .50), 'motor, mean'); add('Terminal box', cut(box((-.30, .30, zm+.60), (.30, .74, zm+1.20)), Z(0, 6, .5005)), 'steel S355')
    add('Foot ring', T(.06, .52, .40, .02), 'steel S355'); add('Foot plate', box((-.72, -.72, .03), (.72, .72, .06)), 'steel S355'); FP = [(a, c) for a in (-.61, .61) for c in (-.61, .61)]; add('Foot, glass fibre and steel', box((-.10, -.10, 0), (.10, .10, .03)), 'glass fibre G10', at=[move((*q, 0)) for q in FP]); add('Rib of the foot', cut(box((.4005, -.01, .0605), (.70, .01, .40)), prism([(.44, -1, .41), (.71, -1, .41), (.71, -1, .10)], (0, 2, 0))), 'steel S355', at=[rot((0, 0, 0), (0, 0, 1), pi/4+k*pi/2) for k in range(4)])
    add('Chill-down and bearing pump, 1.1 kW', cyl((-.20, -.57, .22), (.20, -.57, .22), .08), 'motor, mean'); add('Chill-down pump, foot', cut(box((-.13, -.62, .0605), (.13, -.52, .22)), cyl((-9, -.57, .22), (9, -.57, .22), .0805)), 'steel S355')
    add('Bottle of seal gas, 20 l, keeps the seal under pressure until the pump is drained', cyl((.10, .59, .0605), (.10, .59, .55), .10), 'steel S355', col=(.20, .45, .70))
    tau = 16*kW*1e3/S['w']/(pi*(2*rs)**3); S.update(Q=Q, need=[npsh(Q, S['w'], n)/G for n in (3.2, 8.)], v=Q/(pi*.2226**2)); check('OP-32: shaft in torsion', f"{kW*1e3/S['w']/1e3:.1f} kNm, {tau/1e6:.0f} MPa", tau < 60e6); check('OP-32: speed in the pipes DN 450', f"{S['v']:.1f} m/s", S['v'] < 6)
    q = 15.*(pi*rs**2+pi*(.30**2-.29**2)*1.)/(zw-.34-z1)*(300-94); print(f'      heat that comes down shaft and stool: {q:.0f} W; the seal stays warm by itself only with the gas flowing or a heater; trip on its temperature')
    C = [('Liquid oxygen in', (1.21, 0, zs), (1, 0, 0), 450), ('Liquid oxygen out', (-.86, 0, zv), (-1, 0, 0), 450), ('Power of the motor, 1,700 kW', (0, .74, zm+.90), (0, 1, 0), ''), ('Seal gas in, nitrogen or helium', (0, .60, zw-.10), (0, 1, 0), 20), ('Drain of the seal, to the open', (0, -.60, zw-.24), (0, -1, 0), 25)]; return P_, FP, C, S
_T = {}
def tank_solids(*names):
    """[(box, solid)] of the tanks from their STEP files (run tanks.py first)"""
    from OCP.STEPControl import STEPControl_Reader; from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; o = []
    for n in filter(None, names):
        if n not in _T:
            r = STEPControl_Reader(); r.ReadFile(f'{HERE}/step/tank_{n}.step'); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); L = []
            while e.More(): x = moved(e.Current(), gp_Trsf()); b = bb(x); b[2] < -31 and L.append((b, x)); e.Next()
            _T[n] = L
        o += _T[n]
    return o
def jobs():
    """[(kind, tag, build, place, x axis, outline (x0, x1, half width, height))]"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union; o = []
    for tag, p in D['fire'].items():
        b = Polygon(p['body']); c = b.centroid.coords[0]; e = [(p['body'][i], p['body'][(i+1) % 4]) for i in range(4)]; a, q = max(e, key=lambda v: math.dist(*v)); Lo = math.dist(a, q); u = ((q[0]-a[0])/Lo, (q[1]-a[1])/Lo); r = D['room'][p['room']]; fp = Polygon(r['fp']); oth = unary_union([Polygon(x) for t, x in r['others'].items() if t != tag]+[Polygon(x) for x in r['tanks']]+[Polygon(x['body']) for t, x in D['fire'].items() if t != tag and x['room'] == p['room']]); p['Lo'] = Lo
        def free(s, d0, w=.45):
            for k in range(1, 61):
                t = Polygon([(c[0]+s*u[0]*x-u[1]*y, c[1]+s*u[1]*x+u[0]*y) for x, y in ((d0, -w), (d0+.05*k, -w), (d0+.05*k, w), (d0, w))])
                if not fp.buffer(.01).contains(t) or t.intersects(oth): return .05*(k-1)
            return 3.
        F = {s: free(s, Lo/2) for s in (1, -1)}; s = max(F, key=F.get); p['free'] = F[s]+Lo/2; p['back'] = F[-s]; k = 'FP-22' if tag[3:5] == '22' else tag[:5]; o.append((k, tag, (lambda p=p, t=tag: fire(p, t)), (*c, p['z']), math.atan2(-s*u[1], -s*u[0]), (-Lo/2, Lo/2, math.dist(p['body'][0], p['body'][1])*0+b.area/Lo/2, p['h'])))
    for sx, n in ((1, 0), (-1, 3)):
        for i, (x, y, k) in enumerate(D['PUMP']): o.append(('LP-32' if k == 1 else 'LP-32_small', f'LP-32-{n+i+1}', hydrogen if k == 1 else small, (sx*x, y, -36.), 0 if sx > 0 else pi, (-2.3*k, 2.3*k, 1.1*k, 2.6*k)))
    for sx, n in ((1, 1), (-1, 2)): o.append(('OP-32', f'OP-32-{n}', oxygen, (sx*24.6, -295.2, -36.), 0 if sx > 0 else pi, (-.9, 1.25, .8, 9.)))
    return o
if __name__ == '__main__':
    KEEP, wr = {}, {}; FEET, CONN, ENV, MASS, HIT = [], [], [], [], []
    for k, tag, bd, c, a, O_ in jobs():
        if k not in KEEP:
            L, FP, C, S = bd(); t, cg = total(L); o = overlaps(L); [print('     ', *x) for x in o]; check(f'{k}: no two parts in the same place', len(o), not o); e = extent(L); KEEP[k] = (L, FP, C, S, t, cg, e); print(f"   {k}: {S['Q']*1000:.0f} L/s, specific speed {S['ws']:.2f}, impeller {S['D']:.2f} m, tip {S['u']:.0f} m/s, needs {S['need'][0]:.1f} / {S['need'][1]:.1f} m over the vapour pressure; {t:.2f} t; box", ' '.join(f'{v:.2f}' for v in e))
        L, FP, C, S, t, cg, e = KEEP[k]; T = move(c).Multiplied(rot((0, 0, 0), (0, 0, 1), a)); ca, sa = math.cos(a), math.sin(a); g = lambda p: (c[0]+ca*p[0]-sa*p[1], c[1]+sa*p[0]+ca*p[1], c[2]+p[2]); check(f'{tag}: inside its outline', f'{O_[1]-O_[0]:.1f} x {2*O_[2]:.1f} x {O_[3]:.1f}', e[0] >= O_[0]-.001 and e[3] <= O_[1]+.001 and max(-e[1], e[4]) <= O_[2]+.001 and e[5] <= O_[3]+.001)
        from shapely.geometry import Polygon; fp = Polygon([g((x, y, 0))[:2] for x, y in ((e[0], e[1]), (e[3], e[1]), (e[3], e[4]), (e[0], e[4]))]); sh = moved(compound([p.all() for p in L]), T); A = [(bb(sh), sh)]; n = {}
        for y, r in routes(fp.buffer(1.2), c[2]-.05, c[2]+e[5]+.6): d = close(A, r, .60); d < .599 and n.__setitem__(y, min(d, n.get(y, 9)))
        if tag[0] != 'F':                                                                 # against legs, posts, drums and heads of the tanks
            tk = tank_solids('HT-32-'+tag[-1] if tag[0] == 'L' else 'OT-32_lower', 'OT-32_upper' if tag[0] == 'O' else None); d = close([(bb(x), x) for x in [sh]], tk, 1.5); check(f'{tag}: clear of the tank, its legs and posts', f'{d:.2f} m' if d < 1.5 else 'over 1.5 m', d > .15)
        HIT += [[tag, *y, f'{d:.3f}'] for y, d in sorted(n.items(), key=lambda v: v[1])]; W4 = share(FP, t, cg); print(f'   {tag}: feet {min(W4):.1f} to {max(W4):.1f} kN; nearest', [(*y, round(d, 2)) for y, d in sorted(n.items(), key=lambda v: v[1])][:4]); check(f'{tag}: no foot lifts', '', min(W4) > 0); note = ''
        if tag in D['fire']: q = D['fire'][tag]; fr = q['free']+S['ends'][0]; note = f"{fr:.2f} free before the suction flange, {q['back']+q['Lo']/2-S['ends'][1]:.2f} behind the motor"; (check if tag not in SHORT else lambda *q: print('   SHORT', *q[:2], '-', SHORT[tag]))(f'{tag}: straight pipe before the suction, 0.5 m at least', f'{fr:.2f} m', fr >= .5)
        MASS.append([tag, f'{t:.2f}', *(f'{v:.2f}' for v in g(cg))]); ENV.append([tag, *(f'{v:.3f}' for v in c), f'{math.degrees(a):.1f}', *(f'{v:.2f}' for v in (e[3]-e[0], e[4]-e[1], e[5])), note, f"{S['Q']*1000:.1f}", f"{S['D']:.2f}", *(f'{v:.1f}' for v in S['need'])])
        for i, ((x, y), v) in enumerate(zip(FP, W4)): FEET.append([tag, i+1, *(f'{z:.3f}' for z in g((x, y, 0))), f'{v:.1f}', f'{v*.5/G9:.2f}'])
        for nm, p, d, dn in C: CONN.append([tag, nm, *(f'{z:.3f}' for z in g(p)), *(f'{z:.2f}' for z in (ca*d[0]-sa*d[1], sa*d[0]+ca*d[1], d[2])), dn])
        wr.setdefault(k, (bd, []))[1].append((tag, T))
    table('pumps_mass', ['tag', 't', 'cog x', 'cog y', 'cog z'], MASS); table('pumps_feet', ['tag', 'foot', 'x', 'y', 'z', 'kN, 1 g', 'kN sideways at 0.5 m/s2'], FEET); table('pumps_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN'], CONN); table('pumps_envelope', ['tag', 'x', 'y', 'z floor', 'x axis, deg', 'length', 'width', 'height', 'note', 'L/s', 'impeller m', 'needs m of liquid over the vapour pressure', 'same at 150 % (fire) or with inducer (feed)'], ENV); table('pumps_routes', ['pump', 'set', 'run', 'system', 'gap m, under 0.6'], HIT)
    if not os.environ.get('NOSTEP') and not BAD:
        import multiprocessing as mp; ctx = mp.get_context('fork')
        def out(k, b, pl): print(write('pump_'+k, b()[0], pl), flush=True)
        run = [ctx.Process(target=out, args=(k, *v)) for k, v in wr.items()]; [p.start() for p in run]; [p.join() for p in run]; [BAD.append('a STEP file') for p in run if p.exitcode]
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
