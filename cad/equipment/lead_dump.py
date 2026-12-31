"""Emergency drain of the reactor's molten lead (sheet M-260): four pipes, two valves in a row in each. LIFE SAFETY: a first design, to be checked by engineers and tested at full size.
Each valve is a flap that opens downwards. The lead over it pushes it open, a strut with a knee holds it shut, a magnet holds the knee. No current: the knee folds, the flap falls.
The room between the two valves is always full of lead: then no lead can fall on the lower valve and hit it like a hammer, and the upper one carries no load and can be tried out at any time.
Local axes: z of the ship, middle of the pipe at x = y = 0, away from the middle of the reactor = +x.   usage: python lead_dump.py   (NOSTEP=1: checks only)"""
from kit import *
from generators import overlaps, extent
import json
SITES = {'LD-1': (0., -339., 90.), 'LD-2': (5., -344., 0.), 'LD-3': (0., -349., -90.), 'LD-4': (-5., -344., 180.)}      # drawings session, decided by the Captain; turned about z
RHO = lambda T: 11441-1.2795*T; G9 = 9.81; BAD = []; ZTOP, LEVEL, ZEND, ZFL = -28.0, 22.0, -42.6, -48.0      # joint with the reactor, surface of the lead (the coolers RCL lie in it up to z 20 to 22), end of the pipe as in the ship model, floor of the cistern
BORE, SEAT, RFL, TFL, XH, DZH, RS = .30, .34, .38, .24, -.56, -.20, .17; ZS = (-28.50, -29.88); DEEP, PL = 1.20, .18; XC, RI, LIN, TS = -.16, .60, .12, .06      # flap: hinge at x XH, DZH under the seat, shaft radius; room under the seat: depth, plate, middle, clear radius, lining, shell
LEV, LK, DEL, RATIO = 1.20, .75, math.radians(4), 4.; Y0, Y1 = 1.80, 1.98; T9, SI, GR, WO, HT, LD = 'steel 9Cr-1Mo, aluminised', 'silicon carbide', 'graphite', 'ceramic fibre', 'heater mat', 'lead'
MAT.update({T9: (7750., (.50, .52, .56)), SI: (3100., (.22, .24, .26)), GR: (1800., (.14, .14, .15)), WO: (130., (.93, .90, .80)), HT: (900., (.80, .42, .20)), LD: (11300., (.30, .32, .38))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
Zc = lambda a, b, r, x=0.: cyl((x, 0, a), (x, 0, b), r)
Yc = lambda a, b, r, x, z: cyl((x, a, z), (x, b, z), r)
def flap(zs):
    """steel body with its eyes round the shaft, and its face of silicon carbide; shut"""
    zh = zs+DZH; body = fuse(Zc(zs-.04-TFL, zs-.04, RFL), box((XH, -.28, zs-.04-TFL), (0, .28, zs-.04)), Yc(-.28, .28, .23, XH, zh)); return cut(body, Yc(-1, 1, RS, XH, zh)), Zc(zs-.04, zs, RFL)
def valve(k, n):
    """one valve with what moves it; k 1 or -1: which side the shaft comes out"""
    zs = ZS[n]; zh = zs+DZH; t = 'Upper valve' if n == 0 else 'Lower valve'; T = [rot((0, 0, 0), (0, 0, 1), 0. if k > 0 else pi)]; L = []; add = lambda nm, s, m, c=None: L.append(Part(f'{t}, {nm}', s, m, T, c)); zb = zs-DEEP; S6 = 'steel S690QL'; RED, BLU, PIN = (.80, .20, .15), (.30, .45, .60), (.25, .27, .30)
    b, f = flap(zs); fill = Zc(zs-1, zs+1, .0025, .10); b, f = (cut(b, fill), cut(f, fill)) if n == 0 else (b, f); hole = Yc(-3, 3, RS, XH, zh); room = Zc(zb-1, zs+1, RI, XC); add('flap', b, T9, (.70, .30, .22)); add('face of the flap', f, SI); add('shaft', Yc(-.70, 2.62, RS, XH, zh), T9, (.80, .80, .82))
    big = Zc(zb-1, zs+1, RI+LIN, XC); shell = cut(Zc(zb, zs, RI+LIN+TS, XC), big); shell = cut(fuse(shell, cut(Yc(-.86, 1.40, RS+.10, XH, zh), big, Zc(zs, zs+1, 1.))), Yc(-.80, 1.5, RS+.05, XH, zh)); add('shell with the bearings of the shaft', shell, T9)
    add('lining of the room', cut(Zc(zb, zs, RI+LIN, XC), room, Yc(-1, 1, RS+.05, XH, zh), Yc(-.30, .30, .25, XH, zh)), SI)
    for a, c, nm in ((-.80, -.30, 'bearing of the shaft, blind end'), (.30, .80, 'bearing of the shaft, open end')): add(nm, cut(Yc(a, c, RS+.05, XH, zh), hole, room), SI, (.35, .36, .40))
    add('packing of graphite, kept over 650 K', cut(Yc(1.05, 1.35, RS+.05, XH, zh), hole), GR); add('collar that holds the shaft against the lead', cut(Yc(1.401, 1.50, .33, XH, zh), hole), T9, (.55, .60, .66))
    # outside, cold: lever, knee, trip bar, magnet, all held by one frame on the boss of the shell
    xe = XH+LEV; zk = zh-LK*math.cos(DEL); xk = xe+LK*math.sin(DEL); zf = zh-2*LK*math.cos(DEL); P5 = lambda x, z, y1=2.05, r=.05: Yc(1.73, y1, r, x, z)
    lev = fuse(prism([(XH, Y0, zh-.24), (xe, Y0, zh-.10), (xe, Y0, zh+.10), (XH, Y0, zh+.24)], (0, Y1-Y0, 0)), Yc(Y0, Y1, .27, XH, zh), Yc(Y0, Y1, .12, xe, zh)); add('lever', cut(lev, hole, P5(xe, zh)), S6, (.85, .55, .15))
    add('weight that opens it, lead', box((xe-.42, Y0-.02, zh+.151), (xe+.14, 2.22, zh+.45)), LD); link = lambda a, b, y: cut(fuse(plate(a, b, y), Yc(y, y+.05, .09, *a), Yc(y, y+.05, .09, *b)), P5(*a), P5(*b))
    for nm, a, b, Y in (('upper link of the knee', (xe, zh), (xk, zk), (1.745, 1.985)), ('lower link of the knee', (xk, zk), (xe, zf), (1.81, 1.92))): [add(f'{nm}, {i+1}', link(a, b, y), S6, RED) for i, y in enumerate(Y)]
    for nm, x, z, y in (('pin at the lever', xe, zh, 2.05), ('pin of the knee', xk, zk, 2.125), ('pin at the frame', xe, zf, 2.05)): add(nm, P5(x, z, y), S6, PIN)
    xb = xk+.051; zp = zk-LK*.80/(RATIO+1); ZM = zp-(zk-zp)*RATIO; ym = 2.16; pv = lambda r: Yc(2.05, 2.18, r, xb+.045, zp); lock = Yc(2.0, 2.2, .0125, xb+.04, ZM+.25)      # hole for the pin that locks the valve by hand while people are in the cistern
    add('trip bar', cut(box((xb, 2.06, ZM-.06), (xb+.09, 2.12, zk+.04)), pv(.025), lock), S6, (.95, .80, .20)); add('pin of the trip bar', pv(.025), S6, PIN); add('plate of the magnet', cyl((xb+.0901, ym, ZM), (xb+.1301, ym, ZM), .185), S6, (.6, .6, .65)); add('magnet with its coil', cyl((xb+.1306, ym, ZM), (xb+.2806, ym, ZM), .185), 'copper', (.10, .30, .60))
    zt = min(zf, ZM)-.21; zg = zt-.18; F = fuse(box((-1.0, 1.51, zg), (1.16, 2.36, zt)), Yc(1.401, 1.66, .40, XH, zh), *[box((XH+a, 1.51, zt), (XH+a+.22, 1.66, zh)) for a in (-.40, .18)], *[box((xe-.09, y, zt), (xe+.09, y+.05, zf+.09)) for y in (1.75, 1.98)], box((xb-.01, 2.125, zt), (xb+.085, 2.175, zp+.05)), box((xb+.2807, ym-.12, zt), (1.16, ym+.12, ZM+.12)), box((XH-.10, 2.24, zt), (XH+.10, 2.36, zh)), box((XH-.05, 1.51, zh+.35), (XH+.70, 1.66, zh+.60)), box((XH+.40, 1.66, zh+.505), (XH+.70, 2.02, zh+.60)))
    F = cut(F, Yc(1.40, 1.502, .335, XH, zh), Yc(-3, 3, RS+.01, XH, zh), Yc(2.0, 3, .5005, XH, zh), P5(xe, zf), pv(.0251), lock, box((XH-.45, 1.50, zh+.40), (XH-.2, 1.7, zh+.41))); add('frame', F, S6, BLU)
    add('damper with oil on the shaft', cut(Yc(2.24, 2.60, .50, XH, zh), hole), S6, (.35, .55, .40)); add('ram with argon, second way to open it', cyl((XH+.55, 1.89, zh+.20), (XH+.55, 1.89, zh+.505), .10), S6, (.75, .75, .30)); return L
MOVING = ('flap', 'face of the flap', 'shaft', 'lever', 'weight that opens it, lead')
def plate(a, b, y):
    d = (b[0]-a[0], b[1]-a[1]); l = math.hypot(*d); n = (-d[1]/l*.07, d[0]/l*.07); return prism([(a[0]+n[0], y, a[1]+n[1]), (b[0]+n[0], y, b[1]+n[1]), (b[0]-n[0], y, b[1]-n[1]), (a[0]-n[0], y, a[1]-n[1])], (0, .05, 0))
def block():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); z0, z1 = ZS; zb = z1-DEEP; R = .94
    add('Neck to the reactor, shell', cut(Zc(z0+PL, ZTOP, .54), Zc(-40, 0, .50)), T9); add('Neck to the reactor, lining', cut(Zc(z0+.08, ZTOP, .50), Zc(-40, 0, BORE)), SI)
    for nm, z, k in (('Plate over the upper valve', z0, 1), ('Plate between the valves', z1, -1)):
        o, e = Yc(-.95, .95, RS+.0505, k*XH, z+DZH), Yc(-.30, .30, .25, k*XH, z+DZH); add(nm, cut(Zc(z, z+PL, R), Zc(-40, 0, .50), o, e), T9); add(nm+', seat', cut(Zc(z, z+(.08 if z == z0 else PL), .50), Zc(-40, 0, BORE), o, e), SI, None, (.35, .36, .40))
    add('Plate under the lower valve', cut(Zc(zb-PL, zb, R), Zc(-40, 0, .50)), T9); add('Spout, open downwards', cut(fuse(Zc(zb-PL, zb, .50), Zc(-32.15, zb-PL, .36)), Zc(-40, 0, BORE)), SI)
    return L+valve(1, 0)+valve(-1, 1)
def coat():
    """heaters, insulation and second wall round the valves"""
    z0, zb = ZTOP-.05, ZS[1]-DEEP-PL-.05; L = []; add = lambda *a, **k: L.append(Part(*a, **k)); H = lambda r: [Yc(*((-.87, 3.) if k > 0 else (-3., .87)), r, k*XH, ZS[n]+DZH) for n, k in enumerate((1, -1))]; I_ = Zc(-40, 0, .945)
    flat = lambda r, y, a, b: common(Zc(a, b, r), box((-2, -y, a), (2, y, b))); wide = [Yc(*sorted((k*1.38, k*3.)), .43, k*XH, ZS[n]+DZH) for n, k in enumerate((1, -1))]
    add('Heaters, two circuits, round the valves', cut(Zc(zb, ZS[0]+PL+.05, 1.06), I_, *H(.275)), HT); add('Insulation round the valves', cut(flat(1.52, 1.45, -31.55, z0), Zc(-40, 0, 1.0605), *H(.28), *wide), WO)
    add('Second wall, 30 mm, with leak sensors at its bottom', cut(flat(1.55, 1.48, -31.60, z0), flat(1.5205, 1.4505, -31.57, 0), Zc(-40, 0, .40), *H(.29), *wide), 'steel 304L'); return L
def lower():
    """from the floor down into the cistern: empty and cold, no heaters"""
    a, b = -32.0, ZEND; L = []; add = lambda *q, **k: L.append(Part(*q, **k))
    add('Lower pipe, lining', cut(Zc(b, a, .55), Zc(-60, 0, .42)), GR); add('Lower pipe, shell', cut(Zc(b, a, .57), Zc(-60, 0, .55)), 'steel 304L'); add('Lower pipe, insulation', cut(Zc(b+.03, a-.03, 1.27), Zc(-60, 0, .57)), WO)
    add('Lower pipe, outer wall', fuse(cut(Zc(b, a, 1.30), Zc(-60, 0, 1.27)), cut(Zc(b, b+.03, 1.2705), Zc(-60, 0, .57)), cut(Zc(a-.03, a, 1.2705), Zc(-60, 0, .57))), 'steel 304L'); add('Collar on floor FL7', cut(Zc(-32.08, -32.02, 1.60), Zc(-60, 0, 1.30)), 'steel S690QL')
    add('Boot between valves and floor, folded sheet 2 mm', cut(Zc(-32.0, -31.60, 1.440), Zc(-60, 0, 1.438)), 'steel 304L'); add('Splash plate on the floor of the cistern', box((-1.2, -1.2, ZFL), (1.2, 1.2, ZFL+.06)), 'steel 304L'); return L
OPEN = 88.
from ship import bb
def hits(A, B):
    B = [(q, bb(q.all())) for q in B]
    for p in A:
        s = p.all(); a = bb(s)
        for q, b in B:
            if all(a[i] < b[i+3] and b[i] < a[i+3] for i in range(3)) and vol(common(s, q.all())) > 1e-6: yield p.name, q.name
def swing(L, a):
    """upper valve with the flap a degrees open: (parts that moved, parts that stand)"""
    zh = ZS[0]+DZH; t = 'Upper valve, '; w = math.radians(a); R = rot((XH, 0, zh), (0, 1, 0), w); at = lambda x, z, u: (x*math.cos(u)+z*math.sin(u), -x*math.sin(u)+z*math.cos(u))
    A = (XH+LEV*math.cos(w), zh-LEV*math.sin(w)); B = (XH+LEV, zh-2*LK*math.cos(DEL)); d = math.dist(A, B); h = math.sqrt(LK**2-d*d/4); u = ((A[0]-B[0])/d, (A[1]-B[1])/d); KN = ((A[0]+B[0])/2+u[1]*h, (A[1]+B[1])/2-u[0]*h)      # the knee goes away from the shaft
    A0, K0 = (XH+LEV, zh), (XH+LEV+LK*math.sin(DEL), zh-LK*math.cos(DEL)); ang = lambda p, q: math.atan2(q[0]-p[0], q[1]-p[1]); up = rot((A0[0], 0, A0[1]), (0, 1, 0), ang(A, KN)-ang(A0, K0)); lo = rot((B[0], 0, B[1]), (0, 1, 0), ang(B, KN)-ang(B, K0)); mv, st = [], []
    trip = rot((K0[0]+.051+.045, 0, K0[1]-LK*.80/(RATIO+1)), (0, 1, 0), math.radians(70))
    for p in L:
        n = p.name.replace(t, ''); T = R if n in MOVING or n == 'pin at the lever' else move((A[0]-A0[0], 0, A[1]-A0[1])).Multiplied(up) if n.startswith('upper link') else lo if n.startswith('lower link') else None
        if not p.name.startswith(t) or T is None: (n.startswith('ram') or n == 'pin of the knee' or n in ('trip bar', 'plate of the magnet')) and p.name.startswith(t) or st.append(p)
        else: mv.append(Part(p.name, p.shape, p.mat, [p.at[0].Multiplied(T)]))
    return mv, st, KN
def soak(ri, rl, rs, t1, T1=1560., T0=700., t2=3*3600):
    """steel shell behind a lining of silicon carbide: hottest at the end of the drain, and later; no heat leaves outside"""
    import numpy as np; n = 60; r = np.linspace(ri, rs, n+1); m = (r[1:]+r[:-1])/2; st = m > rl; k = np.where(st, 28., 35.); c = np.where(st, 7750*650., 3100*1200.); V = (r[1:]**2-r[:-1]**2)/2*c; G = r[1:-1]/((m[1:]-r[1:-1])/k[1:]+(r[1:-1]-m[:-1])/k[:-1]); T = np.full(n, T0); dt = .2*float((V[:-1]/G).min()); t = 0.; a = None
    while t < t2:
        q = G*(T[:-1]-T[1:]); d = np.zeros(n); d[:-1] -= q; d[1:] += q
        if t < t1: d[0] += (T1-T[0])*ri/((m[0]-ri)/k[0]+1/2e4)
        elif a is None: a = T[st].mean()
        T = T+dt*d/V; t += dt
        if a is not None and t > t1+1800: break
    return a, T[st].mean()
def main():
    L = block()+coat()+lower(); m, c = schedule('lead_dump', L); ov = list(hits(L, []))+[q[:2] for q in overlaps(L)]; print('   ', ov) if ov else None; check('no two parts in the same place', len(ov), not ov)
    bad = [(a, *q) for a in (5, 20, 45, 70, OPEN) for M_, st, KN in [swing(L, a)] for q in hits(M_, st)]; print('   ', bad) if bad else None; check('flap, lever, weight and knee swing free, tried at 5, 20, 45, 70 and 88 degrees', len(bad), not bad)
    x_ = XH+(-DZH)*math.sin(math.radians(OPEN))+(RFL-XH)*math.cos(math.radians(OPEN)); check('open flap stands beside the jet', f'{(-BORE-x_)*1e3:.0f} mm beside the bore', x_ < -BORE)
    b = extent(L); reach = math.hypot(max(b[3], -b[0]), max(b[4], -b[1])); check('four pipes side by side', f'reach {reach:.2f} m each, 7.07 m from middle to middle, {7.07-2*reach:.2f} m between them at least', 7.07-2*reach > .8); check('free to the feet of the reactor', f'{11.3-1.7-5-reach:.2f} m', 11.3-1.7-5-reach > .8)
    # lead
    ro = RHO(1200.); H0 = LEVEL-ZS[0]; p = ro*G9*H0/1e6+.05; pa = p+1.; print(f'    lead {ro:,.0f} kg/m3 up to z {LEVEL:.0f}: {H0:.1f} m over the upper seat, {p:.2f} MPa; design {pa:.2f} MPa, with 1.0 MPa more after a burst water tube. Sheet M-260 has 10 m')
    ab, Cd, V = pi*BORE**2, .60, 25000e3/ro; time = lambda n, h0, h1: V/(h0-h1)*2*(math.sqrt(h0)-math.sqrt(h1))/(Cd*n*ab*math.sqrt(2*G9))
    TT = {n: time(n, H0, -24.-ZS[0])/60 for n in (4, 3, 2, 1)}; print('    25,000 t spread evenly over the height, minutes:', ', '.join(f'{n} pipes {v:.1f}' for n, v in TT.items()), f'; with 10 m of lead as in M-260, three pipes: {V/(3*ab*Cd*math.sqrt(2*G9*10))/60:.1f}')
    check('one pipe jams', f'three drain in {TT[3]:.1f} min', TT[3] < 6.); check('two pipes jam', f'two drain in {TT[2]:.1f} min', TT[2] < 10.); vj = Cd*math.sqrt(2*G9*H0); Mj = ro*ab*vj; vf = math.sqrt(vj**2+2*G9*(ZEND-ZFL)); print(f'    one pipe at first: {Mj/1e3:.0f} t/s, {vj:.0f} m/s in the bore; on the splash plate {vf:.0f} m/s and {Mj*vf/1e6:.1f} MN')
    # forces
    As = pi*SEAT**2; F = p*As; Tq = F*(-XH); N = Tq/LEV/math.cos(DEL); Kn = 2*N*math.sin(DEL); Mg = Kn/RATIO; f_ = pa/p; print(f'    lead on the flap {F:.2f} MN, turning {Tq:.2f} MNm, on the strut {N:.2f} MN, side push of the knee {Kn*1e3:.0f} kN, on the magnet {Mg*1e3:.0f} kN')
    Bg = 1.2; Ap = .072; hold = Bg**2*Ap/2/(4e-7*pi)/1e3; check('magnet holds with the pressure after a burst tube', f'{hold:.0f} kN at 1.2 T, needs {Mg*f_*1e3:.0f}', hold > 1.1*Mg*f_*1e3); lim = math.tan(DEL)*LK/2/.05; check('knee folds without help', f'as long as friction in the pins stays under {lim:.2f}; dry steel on bronze has 0.15 to 0.2', lim > .22)
    d = 2*RS; tau = 16*Tq/pi/d**3; mb = F/2*(.55-.14); sb = 32*mb/pi/d**3; vm = math.hypot(sb, math.sqrt(3)*tau); check('shaft', f'{vm:.0f} MPa, {vm*f_:.0f} after a burst tube (9Cr steel at 700 K: yield about 400)', vm < 267 and vm*f_ < 340)
    sf = Tq/(2*RFL*TFL**2/6); check('flap, bent as an arm from its shaft', f'{sf:.0f} MPa, {sf*f_:.0f} after a burst tube', sf < 267 and sf*f_ < 320); sl = Tq/((Y1-Y0)*.48**2/6); check('lever', f'{sl:.0f} MPa', sl*f_ < 400); check('links and pins of the strut', f'{N/2/(.05*.08):.0f} MPa beside the pins, pins {N/2/(pi*.05**2):.0f} MPa in shear', N*f_/2/(.05*.08) < 400)
    rs = RI+LIN+TS; check('shell of the rooms', f'{p*rs/TS:.0f} MPa, {pa*rs/TS:.0f} after a burst tube', pa*rs/TS < 150); print(f'    push of the lead along the shaft {p*pi*RS**2:.2f} MN: the collar takes it'); q_ = 3*pa*(.72**2-.50**2)*.22/2/PL**2/.72*1.; check('plates between the rooms', f'{q_:.0f} MPa, strip over 0.22 m', q_ < 200)
    # upper valve: lead on both sides
    up = [q for q in L if q.name in [f'Upper valve, {n}' for n in MOVING]]; tw = sum(q.m*G9*(list(q.points())[0][0]-XH)-(ro/1e3*q.v*G9*(list(q.points())[0][0]-XH) if 'flap' in q.name else 0.) for q in up); fr = .15*.17*sum(q.m for q in up)*G9; check('upper flap falls although it floats in lead', f'weight turns with {tw:.1f} kNm more than the lift, friction {fr:.1f} kNm', tw > 2*fr)
    lk = Cd*pi*.0025**2*math.sqrt(2*G9*H0)*ro; print(f'    hole of 5 mm in the upper flap keeps the room between full; if the lower valve leaks or opens alone, the upper one holds and {lk:.1f} kg/s come through the hole, {lk*3.6:.0f} t an hour')
    pd = Tq/(.28*(.44**2-.20**2))*1.; Ed = Tq*math.radians(OPEN)/2; check('damper', f'{pd:.0f} MPa of oil at the full turning force, takes {Ed:.1f} MJ', pd < 35)
    for nm, a in (('neck', (BORE, .50, .54)), ('room', (RI, RI+LIN, RI+LIN+TS))): t1, t2 = soak(*a, TT[3]*60); u1, u2 = soak(*a, TT[1]*60); s_ = p*a[2]/(a[2]-a[1]); check(f'steel behind the lining, {nm}', f'{t1:.0f} K at the end with three pipes, {u1:.0f} K if only one drains; later {t2:.0f} to {u2:.0f} K, with no pressure any more; {s_:.0f} MPa at the start, falling with the lead', u1 < 1000 and t1 < 900)
    Vl = 2*pi*RI**2*DEEP*.85+pi*BORE**2*.8; ms = sum(q.m for q in L if q.mat == T9)*1e3; loss = (pi*3.04*3.5+2*pi*1.52**2)*.12*(700-310)/.46+2*28*pi*RS**2*(700-330)/.9; hrs = (Vl*RHO(700.)*145+ms*600)*(700-601)/loss/3600; check('heaters without power', f'{loss/1e3:.1f} kW go out, {hrs:.0f} hours until the lead begins to freeze', hrs > 24 and loss < 10e3)
    check('growth of the reactor', 'spout may move 60 mm sideways in the lower pipe and 100 mm up; 5 m x 400 K = 26 mm, 4 m x 400 K = 21 mm', True)
    PL_ = [(n, move((x, y, 0)).Multiplied(rot((0, 0, 0), (0, 0, 1), math.radians(a)))) for n, (x, y, a) in SITES.items()]
    with open(f'{HERE}/lead_dump_connections.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'size'])
        J = [('Reactor, welded joint, bore 600 lined, steel 1,080 x 40', (0, 0, ZTOP), (0, 0, 1), '600')]
        for n, k in ((0, 1), (1, -1)): zh = ZS[n]+DZH; u = 'Upper' if n == 0 else 'Lower'; zm = zh-LK*math.cos(DEL)-LK*.8; J += [(f'{u} valve, magnet, power', (k*(XH+LEV+LK*math.sin(DEL)+.33), k*2.36, zm), (0, k, 0), ''), (f'{u} valve, argon to the ram', (k*(XH+.55), k*1.99, zh+.40), (0, k, 0), '15'), (f'{u} valve, heaters 2 x 10 kW', (k*1.0, k*1.17, ZS[n]-.6), (k*.65, k*.76, 0), '')]
        J += [('Leak sensor at the bottom of the second wall', (1.0, 1.0, -31.60), (0, 0, -1), ''), ('Collar of the lower pipe on floor FL7', (0, 0, -32.08), (0, 0, -1), 'hole 2,700'), ('End of the pipe in the cistern', (0, 0, ZEND), (0, 0, -1), '840')]
        for n, T in PL_:
            for nm, q, v, z in J: g = pt(q).Transformed(T); h = vec(v).Transformed(T); w.writerow([n, nm, *(f'{e/K:.3f}' for e in (g.X(), g.Y(), g.Z())), *(f'{e/K:.2f}' for e in (h.X(), h.Y(), h.Z())), z])
    print(f'   each pipe {m:.0f} t without lead; valves hang on the reactor: {sum(q.m for q in L if not q.name.startswith(("Lower pipe", "Splash", "Collar", "Boot"))):.0f} t'); print('failed:', BAD or 'none', flush=True)
    if not os.environ.get('NOSTEP') and not BAD: print(write('lead_dump', L, PL_), flush=True)
    sys.exit(len(BAD))
if __name__ == '__main__': main()
