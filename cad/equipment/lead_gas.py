"""Emergency blowers that keep the steel of the lead loops cool when the turbine sets stand, and the argon bottles of the pump columns. Starboard; port is the mirror image. Own first design; LIFE SAFETY, an engineer has to check it.
Blower set: blower with canned motor, cooler, bypass, valves, on one frame; two in each bay, one runs, one is the reserve. The gas pipes from the sets to the shells are in lead_gas_pipes.py.
Bottle: 10 m3 of argon over each column, on a hanger under the roof, with a stop that also bears it full of lead.
usage: python lead_gas.py   (NOSTEP=1: checks only)   writes lead_gas_{connections,feet,mass}.csv, step/lead_gas.step"""
from kit import *
import pipes as PI, numpy as np, lead_insulation as LI
from OCP.gp import gp_Trsf
MAT.setdefault('microporous board', (130., (.93, .90, .80))); BLB = 'board that bears the lead, 0.20 W/mK assumed'; CC = 'carbon fibre in carbon, sealed with silicon carbide'; FIB = 'ceramic fibre'; MAT.setdefault(BLB, (1000., (.86, .74, .58))); MAT.setdefault(CC, (1700., (.20, .20, .22))); MAT.setdefault(FIB, (128., (.95, .85, .60))); MAT.setdefault('electric motor, mean', (6500., (.25, .45, .40))); G9 = 9.81; BAD = []
MG, RGAS, CP = .040, 8.314, 2.5*8.314/.040; PG = 4.0e6; RO = lambda T, p=PG: p*MG/RGAS/T
FLOW = dict(fore=35., aft=30.); HEAT = dict(fore=1.5e6, aft=1.25e6)
AT = [('fore', 54., -343., 0.), ('fore', 60., -343., pi), ('aft', 61.5, -360.5, pi/2), ('aft', 77.5, -359., pi/2)]      # middle of each set, turn about z; places of set M
ZF = -24.; UC, UB, ZT = 1.0, -.85, 2.57                                                                # cooler, blower along the set; axis of the pipe over both
OD, WT, IN = .3556, .0125, .10; OB, WB, YB = .3239, .010, 1.15                                        # DN350, wall, insulation; bypass DN300 (three quarters of the gas go this way when the board is good) and how far it stands to the side
NT_, TO, TI = 850, .016, .012; ZP = (1.13, 1.18, 1.78, 1.83); RS_, TS_ = .38, .020                     # tubes of the cooler, tube plates, shell inside, wall
ZV = 1.40; RV_ = .41                                                                                    # middle and inner radius of the collector of the blower
VAL = [('stop valve before the cooler, DN350', 1.86, .91), ('flap against back flow, DN350', -1.55, ZV), ('stop valve behind the blower, DN350', -1.92, ZV)]
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}", flush=True); ok or BAD.append(n)
def hollow(W, od, wt): return PI.hollow([np.array(p, float) for p in W], od/2, wt, od)
def solid(W, r, D, over=0.): PI.ELB, PI.RO = 1.5*D, r; return PI.bar([np.array(p, float) for p in W], r, over)
def valve(u, z):
    """butterfly valve on a pipe along u: ring with two flanges, disc shut to a quarter, shaft, drive"""
    a = lambda x: (u+x, 0, z); body = cut(fuse(cyl(a(-.095), a(.095), .225), cyl(a(-.095), a(-.055), .285), cyl(a(.055), a(.095), .285)), cyl(a(-.1), a(.1), OD/2-WT), cyl((u, 0, z), (u, 0, z+.5), .026)); d = moved(cyl(a(-.012), a(.012), OD/2-WT-.004), rot((u, 0, z), (0, 0, 1), pi/2)); sh = cyl((u, 0, z), (u, 0, z+.46), .025)
    return body, fuse(d, sh), box((u-.14, -.17, z+.46), (u+.14, .17, z+.78))
def blower_set():
    L = []; add = lambda n, s, m, c=None: L.append(Part(n, s, m, None, c)); r = OD/2; ri = r-WT; P9, SS, BL_, PIP = 'steel P91', 'steel S355', (.30, .45, .60), (.62, .66, .70)
    add('frame', fuse(*[box((-2.10, v-.08, 0.), (2.10, v+.08, .1595)) for v in (-.95, .95)], *[box((u-.10, -.95, 0.), (u+.10, .95, .1595)) for u in (-2.0, UB-.30, UB+.30, UC-.35, UC+.35, 2.0)]), SS)
    add('six feet on the floor, bolted', compound([box((u-.15, s*.95-.15, -.0095), (u+.15, s*.95+.15, -.0005)) for u in (-1.9, 0., 1.9) for s in (-1, 1)]), SS)
    # cooler: gas goes up through the tubes, water round them
    o = (UC, 0, 0); ro = RS_+TS_; h = RS_/2; zb, zt = .69, ZP[3]+.03
    shell = lambda R, e: outline([(0, zb-h-e), ('E', R, -(h+e), zb, False), (R, zt), ('E', R, h+e, zt, True)], o)
    IN_ = [cyl((UC, 0, .91), (2.2, 0, .91), ri), cyl((UC, 0, zt), (UC, 0, 2.3), ri)]; wn = [(UC, -.30, 1.28), (UC, -.30, 1.68)]
    s = cut(shell(ro, TS_), shell(RS_, 0.), *IN_, *[cyl(w, (UC, -.6, w[2]), .0495) for w in wn]); add('cooler, shell with both heads', cut(s, cyl((UC, 0, .91), (2.2, 0, .91), r), cyl((UC, 0, zt+.1), (UC, 0, 2.3), r)), P9, PIP)
    pl = lambda a, b: cyl((UC, 0, a), (UC, 0, b), RS_-.0005); nr = 17; pitch = .0215; pos = sorted(((math.hypot(x, y), x, y) for i in range(-nr, nr+1) for j in range(-nr-2, nr+3) for x, y in [((i+.5*(j % 2))*pitch, j*pitch*.866)]))[:NT_]; check('cooler, tubes fit in the shell', f'{NT_} in a circle of {2*pos[-1][0]+TO:.2f} m, shell {2*RS_:.2f}', pos[-1][0]+TO/2 < RS_-.008)
    av = pos[-1][0]+TO/2; mean = lambda a, b, fr: tube((UC, 0, a), (UC, 0, b), av, av*(1-math.sqrt(1-fr)))
    add(f'cooler, two tube plates, {NT_} holes not drawn', compound([pl(ZP[0], ZP[1]), pl(ZP[2], ZP[3])]), P9, PIP)
    t1 = tube((0, 0, ZP[1]+.0005), (0, 0, ZP[2]-.0005), TO/2, (TO-TI)/2); L.append(Part(f'cooler, tubes {TO*1e3:.0f} x {(TO-TI)*500:.0f}', t1, 'steel 304L', [move((UC+x, y, 0)) for _, x, y in pos]))
    add('cooler, two water pipes DN100', compound([cut(cyl(w, (UC, -1.25, w[2]), .057), cyl(w, (UC, -1.3, w[2]), .0495), shell(ro, TS_)) for w in wn]), 'steel 304L', (.20, .50, .75)); add('cooler, skirt', cut(tube((UC, 0, .16), (UC, 0, zb), ro, .012), shell(ro+.0003, TS_)), SS)
    # blower: gas from above, motor below in the same pressure
    c = (UB, 0, 0); eye = cyl((UB, 0, 1.3), (UB, 0, 2.2), ri); vo = lambda R, a, b: cyl((UB, 0, a), (UB, 0, b), R)
    add('blower, collector', cut(vo(RV_+.03, ZV-.24, ZV+.24), vo(RV_, ZV-.20, ZV+.20), vo(.10, ZV-.3, ZV), vo(r, ZV+.1, ZV+.5), cyl((UB, 0, ZV), (UB-1, 0, ZV), r)), P9, BL_)
    hub = cut(vo(.18, ZV-.075, ZV-.055), vo(.035, 0, 3)); bl = [moved(box((UB+.06, -.004, ZV-.0555), (UB+.175, .004, ZV+.0205)), rot(c, (0, 0, 1), 2*pi*k/11)) for k in range(11)]; add('blower, wheel of 360 mm, 3,000 rpm', fuse(hub, *bl, cut(vo(.18, ZV+.02, ZV+.03), vo(.12, 0, 3))), 'steel S690QL', (.85, .65, .15))
    add('blower, guide ring from the pipe to the wheel', cut(fuse(vo(ri-.001, ZV+.045, ZV+.055), vo(.125, ZV+.035, ZV+.055)), vo(.115, 0, 3)), P9); add('blower, ring of 13 guide vanes', compound([moved(box((UB+.21, -.004, ZV-.1995), (UB+.33, .004, ZV+.1995)), rot(c, (0, 0, 1), 2*pi*k/13)) for k in range(13)]), P9)
    add('motor, pressure shell', cut(vo(.30, .1605, ZV-.2405), vo(.272, .2005, 1.02), vo(.0605, .9, 2)), P9, BL_); add('motor, 90 kW, stator', cut(vo(.268, .32, .90), vo(.125, 0, 2)), 'electric motor, mean'); add('motor, rotor and shaft', fuse(vo(.120, .36, .86), vo(.0345, .24, ZV+.02)), 'steel S690QL', (.75, .75, .78)); add('heat stop between blower and motor, cooled by water', cut(vo(.0600, 1.02, ZV-.2005), vo(.038, 0, 3)), 'steel 304L')
    add('motor, two water pipes DN25', compound([cut(cyl((UB, -.29, z), (UB, -1.25, z), .017), cyl((UB, 0, z), (UB, -1.3, z), .0145), vo(.3002, 0, 2)) for z in (.5, 1.05)]), 'steel 304L', (.20, .50, .75))
    # pipes
    top = [(UC, 0, 1.0), (UC, 0, ZT), (UB, 0, ZT), (UB, 0, .9)]; by = [(1.56, 0, .91), (1.56, YB, .91), (1.56, YB, ZT), (.08, YB, ZT), (.08, 0, ZT)]; vv = {n: (u, z) for n, u, z in VAL}; ends = [(2.2, .91), (-2.2, ZV)]      # the first line is longer than the pipe, so that the bends have room; cut off below
    dome = shell(ro+.0003, TS_); inl = [(UC+.36, 1.86-.0955), (1.86+.0955, 2.2)]; out = [(-2.2, -1.92-.0955), (-1.92+.0955, -1.55-.0955), (-1.55+.0955, UB-.395)]
    bh = solid(by, OB/2-WB, OB); th = solid(top, ri, OD, .02); inb = cyl((1.4, 0, .91), (1.7, 0, .91), ri)
    add('pipe from the cooler to the blower, DN350', cut(hollow(top, OD, WT), dome, bh, cyl((UC, 0, .8), (UC, 0, zt+.12), .39), vo(.40, .8, ZV+.105)), P9, PIP)
    add('pipes at both ends, DN350', compound([cut(tube((a, 0, .91), (b, 0, .91), r, WT), dome, bh) for a, b in inl]+[cut(tube((a, 0, ZV), (b, 0, ZV), r, WT), vo(RV_-.002, 0, 3)) for a, b in out]), P9, PIP)
    add('bypass round the cooler, DN300', cut(hollow(by, OB, WB), cyl((1.3, 0, .91), (1.8, 0, .91), r+.0002), solid(top, r+.0002, OD, .02)), P9, (.80, .55, .30))
    for n, u, z in VAL: b, d, a = valve(u, z); add(n+', body', b, P9, (.35, .55, .40)); add(n+', disc and shaft', d, 'steel 304L') ; add(n+', '+('drive' if 'flap' not in n else 'damper and position switch'), a, 'aluminium 2219', (.90, .75, .20))
    zc = 1.75; rv = OB/2+.06; add('control valve in the bypass, DN300', cut(tube((1.56, YB, zc-.15), (1.56, YB, zc+.15), rv, rv-OB/2-.0003), cyl((1.56, YB, zc), (1.56, YB+.5, zc), .021)), P9, (.35, .55, .40)); add('control valve in the bypass, drive', fuse(box((1.45, YB+rv+.10, zc-.12), (1.67, YB+rv+.32, zc+.12)), cyl((1.56, YB+rv+.0005, zc), (1.56, YB+rv+.101, zc), .02)), 'aluminium 2219', (.90, .75, .20))
    # insulation, in halves that come off; valves stay free
    body = [solid(top, r+.0005, OD, .02), cyl((UC, 0, .2), (UC, 0, 2.2), ro+.0005), solid(by, OB/2+.0005, OB, .02), cyl((1.3, 0, .91), (2.3, 0, .91), r+.0005)]; free = [cyl((1.56, YB, zc-.16), (1.56, YB, zc+.16), .5), cyl((1.755, 0, .91), (2.3, 0, .91), .4), vo(RV_+.0305, 0, ZV+.2405), box((UC-.7, -.7, 0), (UC+.7, .7, zb-.10))]+[cyl((UC, -.2, w[2]), (UC, -1, w[2]), .0575) for w in wn]
    byc = common(cut(solid(by, OB/2+.08, OB), solid(by, OB/2+.0005, OB, .02), free[0]), box((-1, .32, 0), (2, 2, 3))); byc = cut(byc, cyl((UC, 0, zb-.1), (UC, 0, zt+.22), ro+IN+.0005), cyl((UC, 0, .91), (2.3, 0, .91), r+IN+.0005), solid(top, r+IN+.0005, OD))
    coat = fuse(solid(top, r+IN, OD), cyl((UC, 0, zb-.1), (UC, 0, zt+.22), ro+IN), cyl((UC, 0, .91), (1.755, 0, .91), r+IN)); add('insulation, 100 mm', cut(coat, *body, *free), 'microporous board'); add('insulation of the bypass, 80 mm', byc, 'microporous board')
    gas = [('from the inlet into the cooler', cyl((UC, 0, .91), (2.2, 0, .91), ri*.97)), ('from the cooler to the wheel', cut(solid(top, ri*.97, OD), cyl((UC, 0, .8), (UC, 0, ZP[3]+.02), .39), vo(.40, .8, ZV+.06))), ('from the collector to the outlet', cyl((UB-.36, 0, ZV), (-2.2, 0, ZV), ri*.97)), ('bypass', solid([(1.56, .05, .91), *by[1:4], (.08, .05, ZT)], (OB/2-WB)*.96, OB))]
    return L, gas
def bottle_parts():
    """bottle at x 0, y 0 with the ship's z; T: middle of the tee on the neck of the air valve, from the bottle"""
    L = []; add = lambda n, s, m, c=None: L.append(Part(n, s, m, None, c)); SS = 'steel S355'; o = (0, 0, 0); h = RB_/2; e = TB_
    sh = lambda R, k: outline([(0, Z0+e-k), ('E', R, -(h+k), Z0+e+h, False), (R, Z1-e-h), ('E', R, h+k, Z1-e-h, True)], o); n = np.array(NZ); up = [(n[0], n[1], Z1-.35), (n[0], n[1], 21.2), (T_[0], T_[1], 21.6), (T_[0], T_[1], 22.62)]; r, w = .1619, .010
    hole = cyl((n[0], n[1], 19.6), (n[0], n[1], 21), r); wells = [cyl((k*.22, .12, Z0-.08), (k*.22, .12, Z0+e+TLB-.01), .0107) for k in (-1, 1)]      # not in the plane y 0: there the turned faces have their seam, and the file would not read back
    tl = TLB+TLC
    add('bottle, 2 MPa', cut(sh(RB_+e, e), sh(RB_, 0.), hole, *wells), SS, (.55, .75, .55)); add('skirt under the bottle', cut(tube((0, 0, 15.081), (0, 0, 15.45), .56, .015), sh(RB_+e+.0003, e)), SS)
    # inside: a liner that the lead may touch, a board behind it that bears the lead and keeps the heat from the steel
    add('bottle, board behind the liner, 88 mm', cut(sh(RB_-.0003, -.0003), sh(RB_-TLB, -TLB), hole, *wells), BLB); add('bottle, liner, 12 mm, stands on the board at the bottom', cut(sh(RB_-TLB-.0003, -TLB-.0003), sh(RB_-tl, -tl), hole), CC)
    add('bottle, sleeve of the liner in the neck, slides in it', tube((n[0], n[1], 19.85), (n[0], n[1], 20.60), RTU+.022, .010), CC); add('bottle, two thermometers in wells under the liner', compound(wells), 'steel 304L', (.85, .30, .25))
    add('ring of board under the skirt, 60 mm', tube((0, 0, 15.0005), (0, 0, 15.0605), .66, .20), BLB); add('ring plate under the skirt', tube((0, 0, 15.061), (0, 0, 15.0805), .66, .20), SS)
    # line DN300 from the tee down into the bottle, no low point: lead that comes over runs into the bottle
    B = [((n[0], n[1], 20.62), (n[0], n[1], 20.86)), None, ((T_[0], T_[1], 22.00), (T_[0], T_[1], 22.24))]; a, b = map(np.array, (up[1], up[2])); m, u = (a+b)/2, (b-a)/np.linalg.norm(b-a); B[1] = (tuple(m-u*.12), tuple(m+u*.12))
    tn = .4445/2; d = np.array(DN_); q = lambda k, z=22.62: (T_[0]+d[0]*k, T_[1]+d[1]*k, z); R5 = .37; tee_o, tee_i = cyl(q(-.4495), q(.45), R5), cyl(q(-.46), q(.46), R5-.012)
    pipe = cut(PI.hollow([np.array(p) for p in up], r, w, 2*r), *[cyl(*p, .3) for p in B], tee_o, sh(RB_+e-.0002, e-.0002)); add('gas line DN300 to the bottle', pipe, 'steel 304L')
    for i, (p, s) in enumerate(B): add(f'joint {i+1} of the gas line, bellows with a hinge ring', bellows(p, s, r), 'steel 304L', (.85, .70, .35))
    upl = up; ends_ = [cyl((n[0], n[1], 19.), (n[0], n[1], 20.603), .4), cyl((T_[0], T_[1], 22.28), (T_[0], T_[1], 23.2), .4)]; gaps = ends_+ [cyl(tuple(np.array(p)+(np.array(s_)-p)*.42), tuple(np.array(p)+(np.array(s_)-p)*.58), .3) for p, s_ in B]
    add('gas line, liner tube inside, in pieces that slide in each other at the joints', cut(PI.hollow([np.array(p) for p in upl], RTU+.008, .008, 2*r), *gaps), CC); add('gas line, fibre between liner tube and pipe', cut(PI.hollow([np.array(p) for p in upl], r-w-.001, r-w-.001-RTU-.009, 2*r), *gaps), FIB)
    add('tee on the neck of the air valve, DN500 with a branch DN300', cut(fuse(cut(tee_o, tee_i), cyl(q(.41), q(.45), .45), cyl(q(-.4495), q(-.41), .45)), tee_i, cyl(q(0), q(0, 22.0), r-w)), 'steel 304L')
    # hanger and stop: cross of two beams under the bottle on four bars from the roof
    H = .26; def_ = lambda s: prism([(x, -1.40, 14.74+z) for x, z in ((-.13, 0), (.13, 0), (.13, .0175), (.005, .0175), (.005, H-.0175), (.13, H-.0175), (.13, H), (-.13, H), (-.13, H-.0175), (-.005, H-.0175), (-.005, .0175), (-.13, .0175))], (0, 2.80, 0)); X = [moved(def_(0), rot(o, (0, 0, 1), s*math.atan2(AR[0], AR[1]))) for s in (1, -1)]; bar_ = [(sx*AR[0], sy*AR[1]) for sx in (1, -1) for sy in (1, -1)]
    add('cross of two beams HEB 260 under the bottle, the stop', cut(fuse(*X, tube((0, 0, 14.985), (0, 0, 15.), .66, .20)), *[cyl((x, y, 14), (x, y, 16), .0325) for x, y in bar_]), SS, (.45, .55, .75))
    add('four hanger bars of 60 mm to the roof', compound([fuse(cyl((x, y, 14.66), (x, y, 23.96), .03), cyl((x, y, 14.68), (x, y, 14.7395), .055)) for x, y in bar_]), 'steel S690QL'); add('four plates under the roof', compound([cut(box((x-.2, y-.2, 23.9605), (x+.2, y+.2, 23.9995))) for x, y in bar_]), SS)
    # sideways: ring round the bottle and two stays to wall SW2
    ZS, XW = 18.0, WALL-(COL['fore'][0]+BOT[0]); st = []
    for k in (1, -1): p, q = np.array((-.80, k*.60, ZS)), np.array((XW+.02, k*3.2, ZS)); u = (q-p)/np.linalg.norm(q-p); f = lambda t: tuple(float(v) for v in p+u*t); l = np.linalg.norm(q-p); st.append(fuse(cut(cyl(f(.25), f(l-.25), .0699), cyl(f(.27), f(l-.27), .0636)), cyl(f(.01), f(.26), .03), cyl(f(l-.26), f(l), .03)))
    pl_ = [box((XW+.0005, k*3.2-.2, ZS-.2), (XW+.025, k*3.2+.2, ZS+.2)) for k in (1, -1)]; lug = [cyl((-.69, k*.49, ZS), (-.80, k*.60, ZS), .06) for k in (1, -1)]
    add('ring round the bottle for the stays', cut(fuse(cyl((0, 0, ZS-.10), (0, 0, ZS+.10), RB_+TB_+.02), *lug), cyl((0, 0, ZS-.3), (0, 0, ZS+.3), RB_+TB_+.0005), *st), SS); add('two stays 140 x 6.3 to wall SW2', compound([cut(s_, *pl_) for s_ in st]), SS, (.45, .55, .75)); add('two plates on wall SW2', compound(pl_), SS)
    # under the bottle: a tray that keeps splashes and drops off the blowers and cables below; 70 mm over the jacket of the hot lead pipe, more room there is not
    tr = cut(fuse(cyl((0, 0, 14.52), (0, 0, 14.526), 1.50), tube((0, 0, 14.526), (0, 0, 14.68), 1.50, .006)), *[cyl((x, y, 14), (x, y, 15), .034) for x, y in bar_]); add('catch tray under the bottle, 3.0 m, rim 160 mm', tr, 'steel 304L', (.55, .60, .70)); add('four clamps of the tray on the hanger bars', compound([cut(cyl((x, y, 14.5265), (x, y, 14.58), .07), cyl((x, y, 14), (x, y, 15), .0305)) for x, y in bar_]), SS)
    return L, up, sh
WALL = 37.3; RB_, TB_, Z0, Z1, AR = .900, .016, 15.1, 20.6, (.72, 1.10); TLB, TLC = .088, .012; RTU = .104      # steel shell inside; board and liner in it; bore of the liner tube in the gas line
DN_ = (-math.sqrt(.5), math.sqrt(.5)); COL = dict(fore=(47., -341.), aft=(47., -360.)); BOT = (-3.5, .6)      # bottle from the axis of its column: 0.6 m to the bow of M's place, clear of the damper bracket
T_ = (2.90*DN_[0]-BOT[0], 2.90*DN_[1]-BOT[1]); NZ = tuple(.50*v/math.hypot(*T_) for v in T_)
def bellows(a, b, r):
    a, b = map(np.array, (a, b)); l = np.linalg.norm(b-a); n = 6; e = .06; w = (l-2*e)/n; P = [(r+.0005, -l/2), (r+.0125, -l/2), (r+.0125, -l/2+e)]
    for k in range(n): z = -l/2+e+k*w; P += [(r+.045, z+.15*w), (r+.045, z+.5*w), (r+.0125, z+.65*w), (r+.0125, z+w)]
    P += [(r+.0125, l/2), (r+.0005, l/2)]; Q = [(R-(.0025 if R > r+.02 else 0), z) for R, z in P[2:-2]]
    s = revolve([(R, 0, z) for R, z in P]+[(r+.0005, 0, l/2-e*.5), (r+.0085, 0, l/2-e*.5)]+[(R-.004 if R < r+.02 else R-.0035, 0, z) for R, z in P[-4:2:-1]]+[(r+.0085, 0, -l/2+e*.5), (r+.0005, 0, -l/2+e*.5)], (0, 0, 0), (0, 0, 1)); u = (b-a)/l; ax = np.cross((0, 0, 1), u); an = math.acos(np.clip(u[2], -1, 1))
    if np.linalg.norm(ax) > 1e-6: s = moved(s, rot((0, 0, 0), tuple(float(v) for v in ax/np.linalg.norm(ax)), an))
    return moved(s, move(tuple(float(v) for v in (a+b)/2)))
def places():
    o = []
    for b, x, y, a in AT: t = move((x, y, ZF+.01)); t.Multiply(rot((0, 0, 0), (0, 0, 1), a)); o.append(t)
    return o
def ends():
    """(set, name, place, direction) of the flanges, ship axes"""
    o = []
    for (b, x, y, a), t in zip(AT, places()):
        for n, p, d in (('gas in', (2.2, 0, .91), (1, 0, 0)), ('gas out', (-2.2, 0, ZV), (-1, 0, 0)), ('cooling water of the cooler, in', (UC, -1.25, 1.28), (0, -1, 0)), ('cooling water of the cooler, out', (UC, -1.25, 1.68), (0, -1, 0)), ('cooling water of the motor, in', (UB, -1.25, .5), (0, -1, 0)), ('cooling water of the motor, out', (UB, -1.25, 1.05), (0, -1, 0))):
            q = pt(p).Transformed(t); g = gp_Dir(*d).Transformed(t); o.append((f'{b} blower at x {x:.1f}', n, (q.X()/K, q.Y()/K, q.Z()/K), (round(g.X()), round(g.Y()), round(g.Z()))))
    return o
def clash(L, name):
    bb = [__import__('ship').bb(p.all()) for p in L]; bad = []
    for i in range(len(L)):
        for j in range(i):
            if all(bb[i][k] < bb[j][k+3] and bb[j][k] < bb[i][k+3] for k in range(3)):
                if 'tubes' in L[i].name+L[j].name and 'cooler' in L[i].name and 'cooler' in L[j].name: continue
                v = vol(common(L[i].all(), L[j].all()))
                if v > 2e-6: bad.append((L[i].name, L[j].name, round(v*1e3, 3)))
    [print('     ', *b, 'litres') for b in bad]; check(f'{name}: no two parts in one place', len(bad), not bad)
def main():
    A, gas = blower_set(); clash(A, 'blower set'); m, c = total(A); ab = pi*(OD/2-WT)**2
    for n, g in gas: b = [(p.name, round(vol(common(p.all(), g))*1e3, 2)) for p in A if not any(k in p.name for k in ('disc', 'wheel', 'tubes', 'rotor', 'vanes', 'guide ring')) and vol(common(p.all(), g)) > 1e-6]; check(f'blower set: way of the gas is open, {n}', b, not b)
    for b in FLOW:
        Q = FLOW[b]/RO(680.); dT = HEAT[b]/FLOW[b]/CP; v = FLOW[b]/RO(681.)/(NT_*pi*TI**2/4); mu, k = 5.5e-5, .10; Re = RO(681.)*v*TI/mu; h = .023*Re**.8*(mu*CP/k)**.4*k/TI; U = 1/(1/h*TO/TI+.002/17+1/3500.); A_ = NT_*pi*TO*(ZP[2]-ZP[1]); lm = 640+dT/2-315.; q = U*A_*lm; tw = 315+U*lm/3500.; dp = (.02*(ZP[3]-ZP[0])/TI+1.5)*RO(681.)*v*v/2
        check(f'{b}: cooler', f'{HEAT[b]/1e6:.2f} MW wanted, {q/1e6:.1f} MW with all gas through it; the rest goes round by the bypass; gas {640+dT:.0f} to 640 K, {v:.0f} m/s in the tubes, {dp/1e3:.1f} kPa', q > 1.5*HEAT[b]); check(f'{b}: wall of the tubes on the water side', f'{tw:.0f} K, water of 1.0 MPa boils at 453 K', tw < 440); vp = Q/ab; print(f'      gas {Q:.2f} m3/s, {vp:.0f} m/s in DN350; water {HEAT[b]/4186/20:.0f} kg/s with 20 K')
    u2 = pi*.36*50; dh = .5*u2**2; check('wheel', f'{u2:.0f} m/s at the rim, {dh*RO(640.)/1e3:.0f} kPa at most, {FLOW["fore"]*dh/.72/1e3:.0f} kW on the motor of 90', FLOW['fore']*dh/.72 < 90e3)
    check('pressure', f'4.4 MPa: pipe {4.4*(OD/2)/WT:.0f} MPa, cooler {4.4*(RS_+.01)/TS_:.0f}, motor shell {4.4*.286/.028:.0f}', 4.4*(RS_+.01)/TS_ < 95)
    B, up, sh = bottle_parts(); clash(B, 'bottle'); tl = TLB+TLC; V = vol(sh(RB_-tl, -tl)); mb = sum(p.m for p in B if p.name.startswith(('bottle', 'skirt', 'ring'))); ma = V*2e6*.03995/8.314/300; full = mb+V*10.3
    check('bottle holds', f'{V:.1f} m3 inside the liner; {ma/1e3:.2f} t of argon at 2 MPa; {2.0*(RB_+TB_/2)/TB_:.0f} MPa in its steel', V > 10 and 2.0*(RB_+TB_/2)/TB_ < 120); W_ = (full+1.)*G9*1.1*1.35*1e3; check('board under the skirt', f'{W_/(pi*(.66**2-.46**2))/1e6:.1f} MPa with the bottle full of lead, it bears 4', W_/(pi*(.66**2-.46**2)) < 4e6); W = (full+1.)*G9*1.1*1.35; bar_ = W/4/(pi*30**2)*1e3; AD = math.hypot(*AR); Mb = W/2*2*AD/4*(1-.56*.64/AD); check('hanger with the bottle full of lead', f'{full:.0f} t, {W:.0f} kN with factor; bars {bar_:.0f} MPa, beams {Mb/1.150:.0f} MPa', bar_ < 400 and Mb/1.150 < 355)
    sw = full*1.0*1.35; I = pi*.06**4/64; ls = math.hypot(5.5, 2.68); Fs = sw/2*ls/2.68+.0; Ie = pi*(.0699**4-.0636**4)/4; Nk = pi**2*210e9*Ie/ls**2/1e3; check('stays, 1 m/s2 sideways with the bottle full of lead', f'{sw:.0f} kN; {Fs:.0f} kN in a stay, buckles at {Nk:.0f}', Fs*1.2 < Nk)
    g = solid(up, RTU*.85, .3238); b = [(p.name, round(vol(common(p.all(), g))*1e3, 2)) for p in B if vol(common(p.all(), g)) > 1e-6 and 'tee' not in p.name]; check('gas line to the bottle is open', b, not b); dz = [p[2]-q[2] for p, q in zip(up[1:], up)]; check('gas line falls to the bottle all the way', [round(v, 2) for v in dz], min(dz) > 0)
    return A, B, m, mb, full
def ship_parts():
    """all sets and bottles of the starboard side as bodies in ship axes: [(name, body)]"""
    A, _ = blower_set(); B, _, _ = bottle_parts(); o = [(f'{b} blower at x {x:.1f}', p.shape.Moved(TopLoc_Location(t)) if len(p.at) == 1 else None) for (b, x, y, _), t in zip(AT, places()) for p in A]
    return [q for q in o if q[1] is not None]+[(f'{b} bottle', p.shape.Moved(TopLoc_Location(move((c[0]+BOT[0], c[1]+BOT[1], 0))))) for b, c in COL.items() for p in B]
if __name__ == '__main__':
    A, B, m, mb, full = main(); hb = sum(p.m for p in B if not p.name.startswith(('tee', 'joint'))); print(f'blower set {m:.1f} t, bottle with hanger {hb:.1f} t'); L = [Part('blower set, '+p.name, p.shape, p.mat, [t.Multiplied(q) for t in places() for q in p.at], p.col) for p in A]+[Part('argon bottle, '+p.name, p.shape, p.mat, [move((c[0]+BOT[0], c[1]+BOT[1], 0)) for c in COL.values()], p.col) for p in B]; schedule('lead_gas', L)
    J = [(n, q, *(f'{v:.3f}' for v in p), *d, 'DN350, 4 MPa, '+('720 K' if q == 'gas in' else '640 K') if q.startswith('gas') else 'DN100, 1 MPa' if 'cooler' in q else 'DN25, 1 MPa') for n, q, p, d in ends()]+[(f'{b} bottle', 'flange for the air valve, DN500', f'{c[0]+3.35*DN_[0]:.3f}', f'{c[1]+3.35*DN_[1]:.3f}', '22.620', f'{DN_[0]:.3f}', f'{DN_[1]:.3f}', 0, 'bore 716') for b, c in COL.items()]
    F = [(f'{b} blower at x {x:.1f}', 'foot on the floor', *(f'{v:.3f}' for v in (lambda q: (q.X()/K, q.Y()/K))(pt((u, w*.95, 0)).Transformed(t))), '-24.000', '300 x 300, 4 bolts M24', f'{m*G9*1.1/6:.0f} down', f'{m/6:.1f} sideways') for (b, x, y, a), t in zip(AT, places()) for u in (-1.9, 0., 1.9) for w in (-1, 1)]
    for b, c in COL.items():
        x, y = c[0]+BOT[0], c[1]+BOT[1]; F += [(f'{b} bottle', 'hanger under the roof', f'{x+sx*AR[0]:.3f}', f'{y+sy*AR[1]:.3f}', '24.000', '400 x 400 x 39', f'{(hb+.32)*G9*1.1/4:.0f} pull; {(full+1)*G9*1.1/4:.0f} once, bottle full of lead', '') for sx in (1, -1) for sy in (1, -1)]+[(f'{b} bottle', 'stay at wall SW2', f'{WALL:.3f}', f'{y+k*3.2:.3f}', '18.000', '400 x 400 x 25', '', f'{mb*1.15/2:.0f} along the stay; {full*.5*math.hypot(5.5, 2.68)/2.68:.0f} once, bottle full of lead') for k in (1, -1)]
    for n, h, R in (('connections', ['machine', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'size'], J), ('feet', ['machine', 'what', 'x', 'y', 'z', 'plate', 'kN', 'kN sideways at 1 m/s2'], F)):
        with open(f'{HERE}/lead_gas_{n}.csv', 'w', newline='') as f: csv.writer(f).writerows([h]+R)
    os.environ.get('NOSTEP') or print(write('lead_gas', L)); print('failed:', BAD or 'none')
