"""Emergency drain of the reactor's molten lead (sheet M-260): four pipes of 0.40 m bore (Captain, 31 December), two valves in a row in each. LIFE SAFETY: a first design, to be checked by engineers and tested at full size.
Each valve is a flap that opens downwards. The lead over it pushes it open, a strut with a knee holds it shut, a magnet holds the knee. No current: the knee folds, the flap falls.
The room between the two valves is always full of lead: then no lead can fall on the lower valve and hit it like a hammer, and the upper one carries no load and can be tried out at any time.
Two more ways: a ram with argon, and argon in a tube with a plug of nickel in the hot lead; when the plug melts at 1,728 K the magnet loses its hold without any electricity.
The drive that shuts a flap is oil at low pressure in the damper: far too weak to hold a flap against the lead, and nothing in it can lock.
Local axes: z of the ship, middle of the pipe at x = y = 0, away from the middle of the reactor = +x.   usage: python lead_dump.py   (NOSTEP=1: checks only)"""
from kit import *
from generators import overlaps, extent
import json
SITES = {'LD-1': (0., -339., 90.), 'LD-2': (5., -344., 0.), 'LD-3': (0., -349., -90.), 'LD-4': (-5., -344., 180.)}      # drawings session, decided by the Captain; turned about z
RHO = lambda T: 11441-1.2795*T; G9 = 9.81; BAD = []; ZTOP, LEVEL, ZEND, ZFL = -28.0, 22.0, -42.6, -48.0      # joint with the reactor, surface of the lead (the coolers RCL lie in it up to z 20 to 22), end of the pipe as in the ship model, floor of the cistern
BORE, SEAT, RFL, TFL, XH, DZH, RS = .20, .24, .28, .18, -.40, -.155, .125; ZS = (-28.45, -29.52); DEEP, PL = .92, .15; XC, RI, LIN, TS = -.12, .46, .14, .05; ES, RN = .22, .40      # flap: hinge at x XH, DZH under the seat, shaft radius; room under the seat: depth, plate, middle, clear radius, lining, shell; half width of the eyes; lining of the neck
LEV, LK, DEL, RATIO = .90, .60, math.radians(4), 4.; Y0, Y1 = 1.68, 1.86; RM, RD, WD = .14, .36, .26; R, RH, RW, FL_, LS, TK = .78, .90, 1.45, 1.32, .06, 750.      # lever, link, angle of the knee, trip bar; magnet, damper; plates, heaters, second wall, its flat sides; hard part of the lining, the rest is brick; heat at which the valves are kept, K
RAM, GIVE = .066, .27                                                                                   # radius of the piston of the ram; way of the magnet when its argon is gone
T9, SI, GR, WO, HT, LD, S6, BR = 'steel 9Cr-1Mo, aluminised', 'silicon carbide', 'graphite', 'ceramic fibre', 'heater mat', 'lead', 'steel S690QL', 'insulating brick, dense'
MAT.update({T9: (7750., (.50, .52, .56)), SI: (3100., (.22, .24, .26)), GR: (1800., (.14, .14, .15)), WO: (130., (.93, .90, .80)), HT: (900., (.80, .42, .20)), LD: (11300., (.30, .32, .38)), BR: (2300., (.82, .70, .52))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
Zc = lambda a, b, r, x=0.: cyl((x, 0, a), (x, 0, b), r)
Yc = lambda a, b, r, x, z: cyl((x, a, z), (x, b, z), r)
def flap(zs):
    """steel body with its eyes round the shaft, and its face of silicon carbide; shut"""
    zh = zs+DZH; body = fuse(Zc(zs-.04-TFL, zs-.04, RFL), box((XH, -ES, zs-.04-TFL), (0, ES, zs-.04)), Yc(-ES, ES, .17, XH, zh)); return cut(body, Yc(-1, 1, RS, XH, zh)), Zc(zs-.04, zs, RFL)
def valve(k, n):
    """one valve with what moves it; k 1 or -1: which side the shaft comes out"""
    zs = ZS[n]; zh = zs+DZH; t = 'Upper valve' if n == 0 else 'Lower valve'; T = [rot((0, 0, 0), (0, 0, 1), 0. if k > 0 else pi)]; L = []; add = lambda nm, s, m, c=None: L.append(Part(f'{t}, {nm}', s, m, T, c)); zb = zs-DEEP; RED, BLU, PIN = (.80, .20, .15), (.30, .45, .60), (.25, .27, .30); e = Y0-.40; blind = -.68      # e: end of the boss
    b, f = flap(zs); fill = Zc(zs-1, zs+1, .0025, .08); b, f = (cut(b, fill), cut(f, fill)) if n == 0 else (b, f); hole = Yc(-3, 3, RS, XH, zh); room = Zc(zb-1, zs+1, RI, XC); add('flap', b, T9, (.70, .30, .22)); add('face of the flap', f, SI); add('shaft', Yc(-.56, Y1+.56, RS, XH, zh), T9, (.80, .80, .82))
    big = Zc(zb-1, zs+1, RI+LIN, XC); shell = cut(Zc(zb, zs, RI+LIN+TS, XC), big); shell = cut(fuse(shell, cut(Yc(blind, e, RS+.10, XH, zh), big, Zc(zs, zs+1, 1.))), Yc(blind+.05, 2.5, RS+.05, XH, zh)); add('shell with the bearings of the shaft', shell, T9)
    eye = (Yc(-1, 1, RS+.05, XH, zh), Yc(-ES-.02, ES+.02, .19, XH, zh)); add('lining of the room', cut(Zc(zb, zs, RI+LS, XC), room, *eye), SI); add('brick behind the lining of the room', cut(Zc(zb, zs, RI+LIN, XC), Zc(zb-1, zs+1, RI+LS, XC), *eye), BR)
    for a, c, nm in ((blind+.05, -ES-.02, 'bearing of the shaft, blind end'), (ES+.02, .62, 'bearing of the shaft, open end')): add(nm, cut(Yc(a, c, RS+.05, XH, zh), hole, room), SI, (.35, .36, .40))
    add('packing of graphite, kept over 650 K', cut(Yc(e-.33, e-.05, RS+.05, XH, zh), hole), GR); add('collar that holds the shaft against the lead', cut(Yc(e+.001, e+.08, .26, XH, zh), hole), T9, (.55, .60, .66))
    # outside, cold: lever, knee, trip bar, magnet, all held by one frame on the boss of the shell
    xe = XH+LEV; zk = zh-LK*math.cos(DEL); xk = xe+LK*math.sin(DEL); zf = zh-2*LK*math.cos(DEL); YP = Y1+.07; P5 = lambda x, z, y1=YP, r=.05: Yc(Y0-.07, y1, r, x, z)
    lev = fuse(prism([(XH, Y0, zh-.20), (xe, Y0, zh-.10), (xe, Y0, zh+.10), (XH, Y0, zh+.20)], (0, Y1-Y0, 0)), Yc(Y0, Y1, .22, XH, zh), Yc(Y0, Y1, .12, xe, zh)); add('lever', cut(lev, hole, P5(xe, zh)), S6, (.85, .55, .15))
    add('weight that opens it, lead', box((xe-.36, Y0-.02, zh+.145), (xe+.16, Y1+.22, zh+.44)), LD); link = lambda a, b, y: cut(fuse(plate(a, b, y), Yc(y, y+.05, .09, *a), Yc(y, y+.05, .09, *b)), P5(*a), P5(*b))
    for nm, a, b, Y in (('upper link of the knee', (xe, zh), (xk, zk), (Y0-.055, Y1+.005)), ('lower link of the knee', (xk, zk), (xe, zf), (Y0+.01, Y1-.06))): [add(f'{nm}, {i+1}', link(a, b, y), S6, RED) for i, y in enumerate(Y)]
    for nm, x, z, y in (('pin at the lever', xe, zh, YP), ('pin of the knee', xk, zk, Y1+.145), ('pin at the frame', xe, zf, YP)): add(nm, P5(x, z, y), S6, PIN)
    xb = xk+.051; sh = LK*.80/(RATIO+1); zp = zk-sh; ZM = zp-sh*RATIO; yb = Y1+.08; ym = yb+.13; pv = lambda r: Yc(yb-.01, yb+.12, r, xb+.045, zp); lock = Yc(yb-.1, yb+.2, .0125, xb+.04, ZM+.20)      # hole for the pin that locks the valve by hand while people are in the cistern
    add('trip bar', cut(box((xb, yb, ZM-.29), (xb+.09, yb+.06, zk+.04)), pv(.025), lock), S6, (.95, .80, .20)); add('pin of the trip bar', pv(.025), S6, PIN); Xc = lambda a, b, r: cyl((xb+a, ym, ZM), (xb+b, ym, ZM), r)
    add('plate of the magnet', Xc(.0901, .1301, RM), S6, (.6, .6, .65)); add('magnet with its coil', Xc(.1306, .2706, RM), 'copper', (.10, .30, .60)); add('rod and piston behind the magnet', fuse(Xc(.2706, .615, .035), Xc(.573, .613, .1395)), S6, (.75, .75, .30)); add('cylinder with argon that carries the magnet', cut(Xc(.28, .64, .165), Xc(.30, .62, .14), Xc(.2, .31, .0355)), S6, (.20, .55, .60))
    add('small motor with a slipping clutch that swings the trip bar back', Yc(yb+.1201, yb+.30, .06, xb+.045, zp), S6, (.35, .55, .40))
    zt = min(zf, ZM)-.36; zr, yr = ZM-.24, yb+.03; zg = zt-.16; x1 = xb+.62; F = fuse(box((-.80, e+.11, zg), (x1, Y1+.52, zt)), Yc(e+.001, e+.20, .33, XH, zh), *[box((XH+a, e+.11, zt), (XH+a+.18, e+.20, zh)) for a in (-.33, .15)], *[box((xe-.09, y, zt), (xe+.09, y+.05, zf+.09)) for y in (Y0-.05, Y1)], *[box((xb-.01, yb+a, za), (xb+.085, yb+b, zb)) for a, b, za, zb in ((.275, .335, zt, zp-.07), (.065, .335, ZM+RM+.02, zp-.07), (.065, .115, ZM+RM+.02, zp+.05))], box((xb+.40, ym-.10, zt), (xb+.60, ym+.10, ZM)), box((XH-.10, Y1+.22, zt), (XH+.10, Y1+.22+WD*.4, zh)), box((xb+.19, yr-.09, zt), (xb+.31, yr+.09, zr)))
    F = cut(F, Yc(e, e+.082, .265, XH, zh), Yc(-3, 3, RS+.01, XH, zh), Yc(Y1+.1, 3, RD+.0005, XH, zh), P5(xe, zf), pv(.0251), lock, Xc(.27, .641, .1652), cyl((xb, yr, zr), (xb+1, yr, zr), .0855)); add('frame', F, S6, BLU)
    add('damper with oil on the shaft, also shuts the flap', cut(Yc(Y1+.24, Y1+.24+WD, RD, XH, zh), hole), S6, (.35, .55, .40)); add('ram with argon, pushes the trip bar off the magnet', fuse(cyl((xb+.0901, yr, zr), (xb+.13, yr, zr), .02), cyl((xb+.12, yr, zr), (xb+.37, yr, zr), .085)), S6, (.75, .75, .30)); return L
def plate(a, b, y):
    d = (b[0]-a[0], b[1]-a[1]); l = math.hypot(*d); n = (-d[1]/l*.07, d[0]/l*.07); return prism([(a[0]+n[0], y, a[1]+n[1]), (b[0]+n[0], y, b[1]+n[1]), (b[0]-n[0], y, b[1]-n[1]), (a[0]-n[0], y, a[1]-n[1])], (0, .05, 0))
MOVING = ('flap', 'face of the flap', 'shaft', 'lever', 'weight that opens it, lead')
def block():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); z0, z1 = ZS; zb = z1-DEEP; G_ = (.35, .36, .40)
    add('Neck to the reactor, shell', cut(Zc(z0+PL, ZTOP, RN+.04), Zc(-40, 0, RN)), T9); add('Neck to the reactor, lining', cut(Zc(z0+.08, ZTOP, RN), Zc(-40, 0, BORE)), SI)
    for nm, z, k in (('Plate over the upper valve', z0, 1), ('Plate between the valves', z1, -1)):
        o, e = Yc(-.95, .95, RS+.0505, k*XH, z+DZH), Yc(-ES-.02, ES+.02, .19, k*XH, z+DZH); add(nm, cut(Zc(z, z+PL, R), Zc(-40, 0, RN), o, e), T9); add(nm+', seat', cut(Zc(z, z+(.08 if z == z0 else PL), RN), Zc(-40, 0, BORE), o, e), SI, None, G_)
    add('Plate under the lower valve', cut(Zc(zb-PL, zb, R), Zc(-40, 0, RN)), T9); add('Spout, open downwards', cut(fuse(Zc(zb-PL, zb, RN), Zc(-32.15, zb-PL, BORE+.06)), Zc(-40, 0, BORE)), SI); return L+valve(1, 0)+valve(-1, 1)
ZW = ZS[1]-DEEP-PL-.35      # bottom of the second wall
def coat():
    """heaters, insulation and second wall round the valves"""
    z0, zb = ZTOP-.05, ZS[1]-DEEP-PL-.05; L = []; add = lambda *a, **k: L.append(Part(*a, **k)); H = lambda r: [Yc(*((-.69, 3.) if k > 0 else (-3., .69)), r, k*XH, ZS[n]+DZH) for n, k in enumerate((1, -1))]
    flat = lambda r, y, a, b: common(Zc(a, b, r), box((-2, -y, a), (2, y, b))); wide = [Yc(*sorted((k*(Y0-.42), k*3.)), .36, k*XH, ZS[n]+DZH) for n, k in enumerate((1, -1))]
    # two circuits, each strong enough alone, each round both valves: eight upright strips, every second one belongs to the same circuit; between the strips 40 mm, there the pockets of the thermometers reach the steel
    mat_ = cut(Zc(zb, ZS[0]+PL+.05, RH), Zc(-40, 0, R+.005), *H(RS+.105)); far = 3.; cs = lambda a: (math.cos(a), math.sin(a)); wedge = lambda j: (lambda a, b, o: prism([(o[0], o[1], -40), (o[0]+far*a[0], o[1]+far*a[1], -40), (o[0]+far*b[0], o[1]+far*b[1], -40)], (0, 0, 40)))(cs(j*pi/4), cs((j+1)*pi/4), [.02/math.sin(pi/8)*v for v in cs((j+.5)*pi/4)])
    for n, c_ in (('A', (.85, .35, .15)), ('B', (.95, .70, .20))): add(f'Heaters round the valves, circuit {n}, 10 kW, supply of its own', compound([common(mat_, wedge(j)) for j in range(n == 'B', 8, 2)]), HT, None, c_)
    pock = [(k, z) for z in (ZS[0]+PL/2, ZS[1]+PL/2) for k in (1, -1)]; PK = lambda q, a, b, r_: cyl((q[0]*a, 0, q[1]), (q[0]*b, 0, q[1]), r_); add('Pockets of the thermometers, two at each valve', compound([cut(PK(q, R+.001, RW+.12, .011), PK(q, R+.004, RW+.13, .008)) for q in pock]), T9); holes = [PK(q, R, RW+.2, .0115) for q in pock]
    add('Insulation round the valves', cut(flat(RW-.03, FL_-.03, ZW+.05, z0), Zc(-40, 0, RH+.0005), *H(RS+.11), *wide, *holes), WO)
    add('Second wall, 30 mm, with leak sensors at its bottom', cut(flat(RW, FL_, ZW, z0), flat(RW-.0295, FL_-.0295, ZW+.03, 0), Zc(-40, 0, BORE+.10), *H(RS+.12), *wide, *holes), 'steel 304L'); return L
def lower():
    """from the floor down into the cistern: empty and cold, no heaters"""
    a, b = -32.0, ZEND; L = []; add = lambda *q, **k: L.append(Part(*q, **k)); r0, r1, r2 = .32, .45, .47
    add('Lower pipe, lining', cut(Zc(b, a, r1), Zc(-60, 0, r0)), GR); add('Lower pipe, shell', cut(Zc(b, a, r2), Zc(-60, 0, r1)), 'steel 304L'); add('Lower pipe, insulation', cut(Zc(b+.03, a-.03, 1.27), Zc(-60, 0, r2)), WO)
    add('Lower pipe, outer wall', fuse(cut(Zc(b, a, 1.30), Zc(-60, 0, 1.27)), cut(Zc(b, b+.03, 1.2705), Zc(-60, 0, r2)), cut(Zc(a-.03, a, 1.2705), Zc(-60, 0, r2))), 'steel 304L'); add('Collar on floor FL7', cut(Zc(-32.08, -32.02, 1.60), Zc(-60, 0, 1.30)), S6)
    add('Boot between valves and floor, folded sheet 2 mm', cut(Zc(-32.0, ZW, 1.100), Zc(-60, 0, 1.098)), 'steel 304L'); add('Splash plate on the floor of the cistern', box((-1.2, -1.2, ZFL), (1.2, 1.2, ZFL+.06)), 'steel 304L'); return L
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
def soak(ri, rl, rs, t1, rb=None, T1=1560., T0=TK):
    """steel shell behind a lining of silicon carbide, from rb on with brick behind it: mean heat at the end of the drain, and hottest later; no heat leaves outside"""
    import numpy as np; n = 80; rb = rb or rl; r = np.linspace(ri, rs, n+1); m = (r[1:]+r[:-1])/2; st = m > rl; br = (m > rb) & ~st; k = np.where(st, 28., np.where(br, 1.5, 35.)); c = np.where(st, 7750*650., np.where(br, 2300*1050., 3100*1200.)); V = (r[1:]**2-r[:-1]**2)/2*c; G = r[1:-1]/((m[1:]-r[1:-1])/k[1:]+(r[1:-1]-m[:-1])/k[:-1]); T = np.full(n, T0); dt = .2*float((V[:-1]/G).min()); t = 0.; a = None; top = 0.
    while t < t1+3*3600:
        q = G*(T[:-1]-T[1:]); d = np.zeros(n); d[:-1] -= q; d[1:] += q
        if t < t1: d[0] += (T1-T[0])*ri/((m[0]-ri)/k[0]+1/2e4)
        elif a is None: a = T[st].mean()
        T = T+dt*d/V; t += dt; top = max(top, T[st].mean())
    return a, top
def main():
    L = block()+coat()+lower(); m, c = schedule('lead_dump', L); ov = list(hits(L, []))+[q[:2] for q in overlaps(L)]; print('   ', ov) if ov else None; check('no two parts in the same place', len(ov), not ov)
    bad = [(a, *q) for a in (5, 20, 45, 70, OPEN) for M_, st, KN in [swing(L, a)] for q in hits(M_, st)]; print('   ', bad) if bad else None; check('flap, lever, weight and knee swing free, tried at 5, 20, 45, 70 and 88 degrees', len(bad), not bad)
    mv = compound([p.all() for p in L if p.name in ('Upper valve, magnet with its coil', 'Upper valve, rod and piston behind the magnet')]); st2 = compound([p.all() for p in L if p.name in ('Upper valve, frame', 'Upper valve, cylinder with argon that carries the magnet', 'Upper valve, damper with oil on the shaft, also shuts the flap', 'Second wall')]); fr_ = vol(common(moved(mv, move((-GIVE, 0, 0))), st2)); check(f'magnet has room to give way {GIVE:.2f} m when the plug melts', f'{fr_*1e6:.0f} cm3 in the way', fr_ < 1e-6)
    bar, rest = next(p for p in L if p.name == 'Upper valve, trip bar').all(), compound([p.all() for p in L if p.name in ('Upper valve, frame', 'Upper valve, magnet with its coil', 'Upper valve, damper with oil on the shaft, also shuts the flap', 'Second wall')]); zp_ = ZS[0]+DZH-LK*math.cos(DEL)-LK*.8/(RATIO+1); tb = [vol(common(moved(bar, rot((XH+LEV+LK*math.sin(DEL)+.096, 0, zp_), (0, 1, 0), math.radians(a))), rest)) for a in (5, 20, 45, 70)]; check('trip bar swings free, tried to 70 degrees', ' '.join(f'{v*1e6:.0f}' for v in tb)+' cm3', max(tb) < 1e-6)
    x_ = XH+(-DZH)*math.sin(math.radians(OPEN))+(RFL-XH)*math.cos(math.radians(OPEN)); check('open flap stands beside the jet', f'{(-BORE-x_)*1e3:.0f} mm beside the bore', x_ < -BORE)
    b = extent(L); reach = math.hypot(max(b[3], -b[0]), max(b[4], -b[1])); check('four pipes side by side', f'reach {reach:.2f} m each, 7.07 m from middle to middle, {7.07-2*reach:.2f} m between them at least', 7.07-2*reach > .8); check('free to the feet of the reactor', f'{11.3-1.7-5-reach:.2f} m', 11.3-1.7-5-reach > .8)
    # lead
    ro = RHO(1200.); H0 = LEVEL-ZS[0]; p = ro*G9*H0/1e6+.05; pa = p+1.; print(f'    lead {ro:,.0f} kg/m3 up to z {LEVEL:.0f}: {H0:.1f} m over the upper seat, {p:.2f} MPa; design {pa:.2f} MPa, with 1.0 MPa more after a burst water tube. Sheet M-260 has 10 m')
    ab, Cd, V = pi*BORE**2, .60, 25000e3/ro; time = lambda n, h0, h1: V/(h0-h1)*2*(math.sqrt(h0)-math.sqrt(h1))/(Cd*n*ab*math.sqrt(2*G9))
    TT = {n: time(n, H0, -24.-ZS[0])/60 for n in (4, 3, 2, 1)}; print('    25,000 t spread evenly over the height, minutes:', ', '.join(f'{n} pipes {v:.1f}' for n, v in TT.items()), f'; with four pipes {25000/TT[4]:,.0f} t a minute on the whole')
    check('one pipe jams', f'three drain in {TT[3]:.1f} min', TT[3] < 12.); check('two pipes jam', f'two drain in {TT[2]:.1f} min', TT[2] < 20.); vj = Cd*math.sqrt(2*G9*H0); Mj = ro*ab*vj; vf = math.sqrt(vj**2+2*G9*(ZEND-ZFL)); print(f'    one pipe at first: {Mj/1e3:.0f} t/s, {vj:.0f} m/s in the bore; on the splash plate {vf:.0f} m/s and {Mj*vf/1e6:.2f} MN')
    # forces
    As = pi*SEAT**2; F = p*As; Tq = F*(-XH); N = Tq/LEV/math.cos(DEL); Kn = 2*N*math.sin(DEL); Mg = Kn/RATIO; f_ = pa/p; print(f'    lead on the flap {F:.2f} MN, turning {Tq:.2f} MNm, on the strut {N:.2f} MN, side push of the knee {Kn*1e3:.0f} kN, on the magnet {Mg*1e3:.0f} kN')
    Bg = 1.2; Ap = .036; hold = Bg**2*Ap/2/(4e-7*pi)/1e3; check('magnet holds with the pressure after a burst tube', f'{hold:.0f} kN at 1.2 T, needs {Mg*f_*1e3:.0f}', hold > 1.1*Mg*f_*1e3); lim = math.tan(DEL)*LK/2/.05; check('knee folds without help', f'as long as friction in the pins stays under {lim:.2f}; dry steel on bronze has 0.15 to 0.2', lim > .22)
    d = 2*RS; tau = 16*Tq/pi/d**3; mb = F/2*(.42-.11); sb = 32*mb/pi/d**3; vm = math.hypot(sb, math.sqrt(3)*tau); check('shaft', f'{vm:.0f} MPa, {vm*f_:.0f} after a burst tube (9Cr steel at 750 K: yield about 370)', vm < 247 and vm*f_ < 315)
    arm = LK*.8*RATIO/(RATIO+1); Fr = 2.0*pi*RAM**2*1e3; atm = Fr*(arm+.24)/arm; check('ram tears the trip bar off although the magnet keeps its current', f'2.0 MPa on {2e3*RAM:.0f} mm: {Fr:.0f} kN, {atm:.0f} at the magnet, it holds {hold:.0f}; no help from the lead counted', atm > 1.3*hold); check('the same at 1.7 MPa, where the alarm of the argon comes', f'{atm*.85:.0f} kN at the magnet against {hold:.0f}; the two are equal at {2.*hold/atm:.2f} MPa', atm*.85 > 1.2*hold)
    sf = Tq/(2*RFL*TFL**2/6); check('flap, bent as an arm from its shaft', f'{sf:.0f} MPa, {sf*f_:.0f} after a burst tube', sf < 267 and sf*f_ < 320); sl = Tq/((Y1-Y0)*.40**2/6); check('lever', f'{sl:.0f} MPa', sl*f_ < 400); check('links and pins of the strut', f'{N/2/(.05*.08):.0f} MPa beside the pins, pins {N/2/(pi*.05**2):.0f} MPa in shear', N*f_/2/(.05*.08) < 400)
    rs = RI+LIN+TS; check('shell of the rooms', f'{p*rs/TS:.0f} MPa, {pa*rs/TS:.0f} after a burst tube', pa*rs/TS < 150); print(f'    push of the lead along the shaft {p*pi*RS**2:.2f} MN: the collar takes it'); q_ = 3*pa*((RI+LIN)**2-RN**2)*(RI+LIN-RN)/2/PL**2/(RI+LIN); check('plates between the rooms', f'{q_:.0f} MPa, strip over {RI+LIN-RN:.2f} m', q_ < 200)
    # upper valve: lead on both sides
    up = [q for q in L if q.name in [f'Upper valve, {n}' for n in MOVING]]; tw = sum(q.m*G9*(list(q.points())[0][0]-XH)-(ro/1e3*q.v*G9*(list(q.points())[0][0]-XH) if 'flap' in q.name else 0.) for q in up); fr = .15*RS*sum(q.m for q in up)*G9; check('upper flap falls although it floats in lead', f'weight turns with {tw:.1f} kNm more than the lift, friction {fr:.1f} kNm', tw > 2*fr)
    lk = Cd*pi*.0025**2*math.sqrt(2*G9*H0)*ro; print(f'    hole of 5 mm in the upper flap keeps the room between full; if the lower valve leaks or opens alone, the upper one holds and {lk:.1f} kg/s come through the hole, {lk*3.6:.0f} t an hour')
    Kv = 2*(WD-.06)*((RD-.04)**2-(RS+.015)**2)/2; pd = Tq/Kv/1e0; Ed = Tq*math.radians(OPEN)/2; check('damper', f'{pd:.0f} MPa of oil at the full turning force, takes {Ed:.2f} MJ', pd < 35)
    # shutting: thin oil pump on one side of the damper; its passages are plain holes that nothing can close
    pw, pm = 1.2, 3.0; lift = Kv*pw*1e3; hv = tw+fr; Qd = Kv*math.radians(OPEN)/1.; Ql = Qd*math.sqrt(pw/pd); check('drive that shuts the flap lifts lever, weight and flap', f'{lift:.0f} kNm at {pw} MPa, needs {hv:.1f} at most', lift > 1.4*hv); check('it cannot hold the flap shut against the lead', f'the lead turns with {Tq*1e3:.0f} kNm, the drive with {Kv*pm*1e3:.0f} at most, its motor stalling at {pm:.0f} MPa: {Tq/Kv/pm:.0f} times less', Tq/Kv/pm > 5); print(f'    its pump: {Ql*1e3:.1f} l/s through the holes of the damper, {Ql*pw*1e3/.7:.1f} kW while it shuts and until the knee is hooked')
    # heat of the reactor: argon in a tube with a plug of nickel in the hot lead carries the magnet
    pg = .5; Fg = pg*pi*(.14**2-.035**2)*1e3; check('argon at 0.5 MPa carries the magnet', f'{Fg:.0f} kN, needs {Mg*f_*1e3:.0f}', Fg > 1.3*Mg*f_*1e3); st_ = .60-.55; off = LK*math.sin(DEL)+GIVE/RATIO; M2 = 2*N*off/LK/RATIO*1e3; check(f'plug melted, argon gone: the magnet gives way {GIVE:.2f} m, the knee tears the plate off it', f'{M2:.0f} kN against {hold:.0f} kN', M2 > 1.25*hold)
    Pc = 2.0e-8*(1.7e6)**2*(.0009*.60); print(f'    coil about {Pc:.0f} W; eight magnets for 48 h, 100 W each counted: {8*.1*48:.0f} kWh of batteries')
    # each way ALONE has to open EVERY valve: worst case of all at once (Captain, 31 December). Friction of the pins 0.10, seal of the ram eats 10 %: both doubled; lead 10 m lower than it should be; argon at the pressure of the alarm; magnet at full current, or 5 % of it left when it is switched off
    MU2, SEAL2, P_LOW, LOW, LEFT = 2*.10, 2*.10, 1.7, 10., .05; o1 = LK*math.sin(DEL); o3 = o1+GIVE/RATIO
    for n, z in zip(('upper', 'lower'), ZS):
        pl_ = ro*G9*(LEVEL-LOW-z)/1e6; N_ = pl_*As*(-XH)/LEV/math.cos(DEL)*1e3; push = lambda o: 2*N_*o/LK/RATIO*(1-MU2*2*.05/o)
        w = {'current off': (push(o1), LEFT*hold), 'ram with argon': (Fr*P_LOW/2.0*(1-SEAL2)*(arm+.24)/arm, hold), 'plug melted': (push(o3), hold)}
        for k, (a_, b_) in w.items(): check(f'{n} valve opens by "{k}" alone, everything at its worst', f'{a_:.0f} kN against {b_:.0f}, {a_/b_:.2f} times', a_ > 1.1*b_)
    for nm, a in (('neck', (BORE, .50, .54)), ('room', (RI, RI+LIN, RI+LIN+TS))): rb = RI+LS if nm == 'room' else None; t1, t2 = soak(*a, TT[3]*60, rb); u1, u2 = soak(*a, TT[1]*60, rb); s_ = p*a[2]/(a[2]-a[1]); check(f'steel behind the lining, {nm}', f'{t1:.0f} K at the end with three pipes, {u1:.0f} K if only one drains; later {t2:.0f} to {u2:.0f} K, with no pressure any more; {s_:.0f} MPa at the start, falling with the lead', u1 < 1000 and t1 < 900)
    Vl = 2*pi*RI**2*DEEP*.85+pi*BORE**2*.6; ms = sum(q.m for q in L if q.mat == T9)*1e3; loss = (2*pi*(RW+RH)/2*2.9+2*pi*RH**2)*.13*(TK-310)/(FL_-.03-RH)+2*28*pi*RS**2*(TK-330)/.7; hrs = (Vl*RHO(700.)*145+ms*600)*(TK-601)/loss/3600; check('heaters without power', f'{loss/1e3:.1f} kW go out, {hrs:.0f} hours until the lead begins to freeze', hrs > 58 and loss < 10e3); check('one circuit alone keeps both valves warm', f'10 kW against {loss/1e3:.1f}', loss < .6*10e3); print(f'    that is {hrs-48:.0f} hours after the batteries let the dump open')
    qw = math.sqrt(60*1800*1200/pi)*(601-300)*2*pi*.32*10.6; qh = Mj*145*40; check('skin of frozen lead in the cold lower pipe melts again', f'lead only 40 K over freezing brings {qh/1e6:.0f} MW, the cold wall takes {qw/1e6:.0f} MW after one second', qh > 3*qw)
    check('growth of the reactor', 'spout may move 60 mm sideways in the lower pipe and 100 mm up; 5 m x 400 K = 26 mm, 4 m x 400 K = 21 mm', True)
    PL_ = [(n, move((x, y, 0)).Multiplied(rot((0, 0, 0), (0, 0, 1), math.radians(a)))) for n, (x, y, a) in SITES.items()]
    with open(f'{HERE}/lead_dump_connections.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'size'])
        J = [('Reactor, welded joint, bore 400 lined, steel 880 x 40', (0, 0, ZTOP), (0, 0, 1), '400')]
        for n, k in ((0, 1), (1, -1)): zh = ZS[n]+DZH; u = 'Upper' if n == 0 else 'Lower'; zm = zh-LK*math.cos(DEL)-LK*.8; J += [(f'{u} valve, magnet, power', (k*(XH+LEV+LK*math.sin(DEL)+.25), k*(Y1+.35), zm), (0, k, 0), ''), (f'{u} valve, argon to the ram, 2 MPa', (k*(XH+LEV+LK*math.sin(DEL)+.051+.37), k*(Y1+.11), zm-.24), (k, 0, 0), '15'), (f'{u} valve, argon of the melting plug, 0.5 MPa', (k*(XH+LEV+.42), k*(Y1+.38), zm), (0, k, 0), '10'), (f'{u} valve, oil of the drive that shuts it', (k*XH, k*(Y1+.24+WD), zh+.25), (0, k, 0), '40'), (f'Heaters of both valves, circuit {"AB"[n]}, 10 kW, on its own supply', (k*.45, k*FL_, ZS[n]-.6), (0, k, 0), ''), *[(f'{u} valve, thermometer {j+1}', (e*(RW+.12), 0, ZS[n]+PL/2), (e, 0, 0), '') for j, e in enumerate((1, -1))]]
        J += [('Leak sensor at the bottom of the second wall', (0, .9, ZW), (0, 0, -1), ''), ('Collar of the lower pipe on floor FL7', (0, 0, -32.08), (0, 0, -1), 'hole 2,700'), ('End of the pipe in the cistern', (0, 0, ZEND), (0, 0, -1), '640')]
        for n, T in PL_:
            for nm, q, v, z in J: g = pt(q).Transformed(T); h = vec(v).Transformed(T); w.writerow([n, nm, *(f'{e/K:.3f}' for e in (g.X(), g.Y(), g.Z())), *(f'{e/K:.2f}' for e in (h.X(), h.Y(), h.Z())), z])
    print(f'   each pipe {m:.0f} t without lead; valves hang on the reactor: {sum(q.m for q in L if not q.name.startswith(("Lower pipe", "Splash", "Collar", "Boot"))):.0f} t'); print('failed:', BAD or 'none', flush=True)
    if not os.environ.get('NOSTEP') and not BAD: print(write('lead_dump', L, PL_), flush=True)
    sys.exit(len(BAD))
if __name__ == '__main__': main()
